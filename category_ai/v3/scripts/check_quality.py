"""R19 품질 검사 (사용자 지적 2026-12-04: 인스타 인용 사진이 문장과 안 맞음 · VOC가 행동이 아님 · 상품명 대신 라벨값+품번).

validate_analysis.py 가 불러 쓰고, 단독 실행도 된다: python -X utf8 scripts/check_quality.py WP
검사
 1. VOC: voc.china[]·voc.korea[] 마다 action('개선'|'강화') · do(27F에 무엇을, 30자 이상) · labels 또는 styles.
 2. 상품 언급: MLB 상품명(26F·25F·27F 스타일 목록 prdt_nm)이 글에 나오면 같은 문장 안에 품번(part_cd)이 있어야 한다.
 3. 인용 사진(cites·ref_market·images 의 ig:/mu:/ct:): 문장에 나온 모양 단어(카고·와이드·데님 …)와 그 상품 라벨·이름이 하나 이상 맞아야 한다.
 4. 인스타 인용: 기간 창(meta.seasons.windows.instagram) 안 · 팔로워 30만 이하(경고) · 같은 계정 3회 이상(경고).
 5. 사진 확인표: review/<STEM>_photo_check.json 이 있으면 ok=false 인 인용이 남아 있으면 오류(scripts/photo_check.py 로 만든다).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# 문장 단어 → 맞아야 하는 라벨·이름 조각(소문자 비교)
SHAPE = {
    "카고": ["cargo", "카고"],
    "와이드": ["wide", "relaxed", "palazzo", "barrel", "balloon", "curved", "parachute", "와이드", "커브드", "파라슈트", "벌룬", "배럴"],
    "넓은": ["wide", "relaxed", "palazzo", "barrel", "balloon", "curved", "parachute", "와이드", "커브드", "파라슈트", "벌룬", "배럴"],
    "세미 와이드": ["semi", "wide", "세미"],
    "슬림": ["slim", "skinny", "슬림", "스키니"],
    "스트레이트": ["straight", "스트레이트"],
    "데님": ["denim", "데님", "jean"],
    "나일론": ["nylon", "나일론", "parachute", "파라슈트", "nylon_shell"],
    "파라슈트": ["parachute", "nylon", "파라슈트"],
    "조거": ["jogger", "조거"],
    "슬랙스": ["slacks", "tailored", "trouser", "슬랙스"],
    "테일러드": ["tailored", "trouser", "슬랙스"],
    "플레어": ["flare", "부츠컷", "bootcut", "플레어"],
    "부츠컷": ["flare", "bootcut", "부츠컷"],
    "코듀로이": ["corduroy", "코듀로이"],
    "치노": ["chino", "치노"],
    "트랙": ["track", "트랙"],
    "커브드": ["curved", "barrel", "커브드", "곡선"],
    "곡선": ["curved", "barrel", "커브드", "곡선"],
    "숏": ["short", "숏", "반바지", "hip_length", "waist_length", "cropped"],
    "롱": ["long", "floor", "롱", "maxi"],
}


def _sentences(t):
    return [x for x in re.split(r"(?<=[.!?다])\s+", t or "") if x.strip()]


def _walk(o, path=""):
    """(경로, dict) — text 류 필드와 cites 가 함께 있는 dict 들."""
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items():
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, f"{path}[{i}]")


TEXT_KEYS = ("text", "title", "why", "observe", "interpret", "conclusion", "do", "note", "plain", "short", "summary", "so", "what")


def _text_of(d):
    return " ".join(str(d.get(k)) for k in TEXT_KEYS if isinstance(d.get(k), str))


def quality(item, an, pack):
    errs, warns = [], []
    mi = pack.get("market_items") or {}

    # 1. VOC 행동형
    voc = an.get("voc") or {}
    for side in ("china", "korea"):
        for i, v in enumerate(voc.get(side) or []):
            where = f"voc.{side}[{i}]({v.get('theme', '')})"
            if v.get("action") not in ("개선", "강화"):
                errs.append(f"VOC: {where} action 이 '개선'(불만 → 27F에 고칠 것) 또는 '강화'(칭찬 → 27F에 더 키울 것)가 아니다(R19)")
            if len(v.get("do") or "") < 30:
                errs.append(f"VOC: {where} do — 27F에 무엇을 어떻게 바꾸거나 키우는지 30자 이상 문장으로(R19)")
            if not (v.get("labels") or v.get("styles")):
                errs.append(f"VOC: {where} 적용 대상 labels(라벨값) 또는 styles(27F 품번)가 없다(R19)")

    # 1-1. 신규 묶음: MLB 닮은 상품 카드(products) — 사용자 지적 12/4 '신규·주력에 MLB 상품 언급은 있는데 카드 없음'
    for i, n in enumerate((an.get("plan_top") or {}).get("new") or []):
        if not (n.get("products") or n.get("like")):
            errs.append(f"신규: plan_top.new[{i}]({n.get('name', '')}) products(닮은 MLB 판매 시즌 품번 1~3개)가 없다 — 문장에 나온 MLB 품번은 카드로 붙인다(R19)")

    # 2. 상품명 → 같은 문장에 품번
    st = (pack.get("internal") or {}).get("styles") or {}
    names = {}
    for k in ("cy_all", "ly_all", "ny_all"):
        for s in st.get(k) or []:
            nm = (s.get("prdt_nm") or "").strip()
            if len(nm) >= 8:
                names.setdefault(nm, set()).add(s.get("part_cd"))
    seen = set()
    for path, d in _walk(an):
        for key in TEXT_KEYS:
            t = d.get(key)
            if not isinstance(t, str):
                continue
            for sen in _sentences(t):
                # 긴 이름부터 맞추고, 맞은 구간은 지운다(26S '여성 클래식 … 가디건' 안의 27S '클래식 … 가디건'을 따로 잡지 않게, 12/5)
                rest = sen
                for nm in sorted(names, key=len, reverse=True):
                    cds = names[nm]
                    if nm not in rest:
                        continue
                    hit = nm in rest and not any(c and c in sen for c in cds)
                    rest = rest.replace(nm, " ")
                    if hit and (nm, path) not in seen:
                        seen.add((nm, path))
                        errs.append(f"상품 언급: {path}.{key} '{nm}' — 라벨값을 주어로 쓰고 상품은 '이름(품번)' 예시로(3-M). 품번 {'/'.join(sorted(c for c in cds if c))} 를 같은 문장에(R19)")

    # 3·4. 인용 사진 — 사진 확인표에서 눈으로 ok 판정한 인용은 모양 단어 검사를 건너뛴다(12/5: 중국어 상품명은 키워드가 안 맞음)
    _pc = ROOT / f"review/{item}_photo_check.json"
    seen_ok = {x["id"] for x in json.loads(_pc.read_text(encoding="utf-8")).get("items", []) if x.get("ok") is True} if _pc.exists() else set()
    win = ((pack.get("meta") or {}).get("seasons") or {}).get("windows", {}).get("instagram") or [None, None]
    acc = {}
    for path, d in _walk(an):
        ids = []
        for k in ("cites", "ref_market", "images"):
            v = d.get(k)
            if isinstance(v, list):
                ids += [x for x in v if isinstance(x, str) and re.match(r"^(ig|mu|ct|cn):", x)]
        if not ids:
            continue
        txt = re.sub(r"[^\s()·,]{2,}[^()]{0,40}\(\s*[0-9A-Z]{2}[A-Z0-9]{6,}\s*\)", " ", _text_of(d))   # 'MLB 이름(품번)' 안 글자는 모양 단어로 안 본다(12/5)
        kws = [w for w in SHAPE if w in txt]
        for cid in ids:
            m = mi.get(cid)
            if not m:
                errs.append(f"인용: {path} {cid} 가 pack market_items 에 없다")
                continue
            hay = (json.dumps(m.get("labels") or {}, ensure_ascii=False) + " " + (m.get("name") or "")).lower()
            if kws and cid not in seen_ok and not any(any(t in hay for t in SHAPE[w]) for w in kws):
                errs.append(f"인용 사진: {path} {cid}({m.get('name', '')}) — 문장의 {', '.join(kws)} 와 맞는 라벨·이름이 없다. 문장이 말하는 바로 그 모양의 상품으로 바꾼다(3-I ①, R19)")
            if cid.startswith("ig:"):
                dt_ = m.get("date") or ""
                if win[0] and dt_ and not (win[0] <= dt_ <= (win[1] or "9999")):
                    errs.append(f"인스타: {path} {cid} 날짜 {dt_} 가 시즌 창 {win[0]}~{win[1]} 밖이다(S/S·F/W 창 규칙)")
                if (m.get("followers") or 0) > 300000:
                    warns.append(f"인스타: {path} {cid} 팔로워 {int(m['followers']):,} — 30만 이하 계정 우선(3-K ①)")
                acc[m.get("brand")] = acc.get(m.get("brand"), 0) + 1
    for b, n in acc.items():
        if n >= 3:
            warns.append(f"인스타: 계정 @{b} 인용 {n}회 — 계정을 다양하게(3-S)")

    # 5. 사진 확인표
    pc = ROOT / f"review/{item}_photo_check.json"
    if pc.exists():
        bad = [x for x in json.loads(pc.read_text(encoding="utf-8")).get("items", []) if x.get("ok") is False]
        used = {cid for _, d in _walk(an) for k in ("cites", "ref_market", "images") for cid in (d.get(k) or []) if isinstance(cid, str)}
        for x in bad:
            if x["id"] in used:
                errs.append(f"사진 확인: {x['id']} — {x.get('why', '문장과 맞지 않음')} → 다른 상품으로 바꾼다(R19)")
    return errs, warns


if __name__ == "__main__":
    for it in sys.argv[1:]:
        an = json.loads((ROOT / f"analysis/{it}.json").read_text(encoding="utf-8"))
        pk = json.loads((ROOT / f"packs/{it}.json").read_text(encoding="utf-8"))
        e, w = quality(it, an, pk)
        print(f"[{it}] 품질 오류 {len(e)} · 경고 {len(w)}")
        for x in e:
            print("  ✗", x)
        for x in w:
            print("  !", x)
