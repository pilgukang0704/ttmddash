"""ACC 그룹 개요 검증 — analysis/GRP_<GROUP>.json (지시서 agent/GROUP_OVERVIEW.md).

사용: python -X utf8 scripts/validate_group.py GRP_HEADWEAR [GRP_BAG ...]
 - 필수 섹션 · 개수 · 허용값
 - 근거 경로가 팩(packs/GRP_*.json)에 있고 값이 맞는지 (src page = 완료된 하위 페이지 analysis 인용)
 - 문장 속 숫자가 팩 · derived · 인용 근거 값에 있는지 (validate_analysis 의 숫자 대조 방식 재사용)
 - derived 계산식, 하위 페이지 링크 상태, 문장 규칙(진행 중 시즌 · n배 · 금지어 · S/S 티몰)
종료코드 1 = 오류 있음.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_analysis import all_numbers, known, match_value, nums_in, safe_eval  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ID_FIELDS = ("sub", "key", "name", "rank")
TEXT_KEYS = {"now", "next", "text", "conclusion", "line", "question", "recommend", "why", "title", "page_quote"}
ACTIONS = {"확대", "유지", "축소", "점검"}
VERDICTS = {"구성 > 판매", "구성 < 판매", "비슷", "판매 없음"}
STATUS = {"완료", "시범 작성 중", "준비 중", "이 페이지"}
INS_TYPES = {"숨은 승자", "숨은 위험", "지역 차이", "시점", "자료 간 충돌", "시장 공백"}
BANNED = [(r"할인|마크다운|세일", "할인 제안 금지(MLB 할인 정책 없음)"), (r"장수|\d\s?장(?![가-힣])", "'장수·n장' 대신 pcs"),
          (r"PREP", "화면 글은 PREP 대신 RAW"), (r"η|지수|YoY|TTL|설명력|TBA", "통계·약어 금지"),
          (r"손님은|고객이 골랐|수요를 받", "의인화 금지")]
VAGUE = re.compile(r"보강|강화|최적화|재편|효율화|되돌린다")
SEG = re.compile(r"(?<!\d)\.\s+|;\s|\n")


def resolve(obj, path):
    """점 경로. 목록은 번호 또는 ID 값(sub 등)으로. 키에 점이 들어 있으면 긴 키부터 맞춘다."""
    if path == "":
        return True, obj
    if isinstance(obj, dict):
        for k in sorted(obj, key=lambda x: -len(str(x))):
            ks = str(k)
            if path == ks:
                return True, obj[k]
            if path.startswith(ks + "."):
                ok, v = resolve(obj[k], path[len(ks) + 1:])
                if ok:
                    return ok, v
        return False, None
    if isinstance(obj, list):
        head, _, rest = path.partition(".")
        if head.isdigit() and int(head) < len(obj):
            return resolve(obj[int(head)], rest)
        for el in obj:
            if isinstance(el, dict) and any(str(el.get(f)) == head for f in ID_FIELDS if el.get(f) is not None):
                return resolve(el, rest)
    return False, None


def walk(obj, path=""):
    """(경로, 키, 값) 문자열 잎."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("evidence", "derived", "links"):
                continue
            if isinstance(v, str):
                yield f"{path}.{k}", k, v
            else:
                yield from walk(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, str):
                yield f"{path}[{i}]", "", v
            else:
                yield from walk(v, f"{path}[{i}]")


def walk_ev(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "evidence" and isinstance(v, list):
                for i, e in enumerate(v):
                    yield f"{path}.evidence[{i}]", e
            else:
                yield from walk_ev(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_ev(v, f"{path}[{i}]")


def need_ev(x, where, errs, n=1):
    if len((x or {}).get("evidence") or []) < n:
        errs.append(f"{where}: 근거(evidence) {n}개 이상 필요")


def validate(stem):
    pack = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    af = ROOT / f"analysis/{stem}.json"
    if not af.exists():
        return [f"analysis/{stem}.json 없음"], [], 0
    an = json.loads(af.read_text(encoding="utf-8"))
    errs, warns = [], []
    meta = pack.get("meta") or {}
    subs = list(meta.get("subs") or [])
    always = list(meta.get("always_on") or [])

    # 1) 필수 섹션
    for k in ("top", "share", "shift", "market", "always_on", "cards", "decisions", "limits", "derived"):
        if not an.get(k):
            errs.append(f"필수 섹션 없음: {k}")
    for s in ("SS", "FW"):
        h = (an.get("top") or {}).get(s) or {}
        if not h.get("now") or not h.get("next"):
            errs.append(f"top.{s}: now · next 두 줄 필요")
        need_ev(h, f"top.{s}", errs, 2)
        for k in ("now", "next"):
            if len(h.get(k) or "") > 200:
                warns.append(f"top.{s}.{k}: {len(h[k])}자 — 한 줄(200자 이내)로")
        sh = (an.get("shift") or {}).get(s) or {}
        if not sh.get("conclusion") or not sh.get("rows"):
            errs.append(f"shift.{s}: rows · conclusion 필요")
        for i, r in enumerate(sh.get("rows") or []):
            if r.get("verdict") not in VERDICTS:
                errs.append(f"shift.{s}.rows[{i}].verdict '{r.get('verdict')}' 허용값 아님 {sorted(VERDICTS)}")
            if r.get("sub") not in subs:
                errs.append(f"shift.{s}.rows[{i}].sub '{r.get('sub')}' 팩 하위 카테고리 아님")
            need_ev(r, f"shift.{s}.rows[{i}]", errs)
        mk = (an.get("market") or {}).get(s) or {}
        if not mk.get("conclusion") or not mk.get("text"):
            errs.append(f"market.{s}: text · conclusion 필요")
        for i, t in enumerate(mk.get("text") or []):
            need_ev(t, f"market.{s}.text[{i}]", errs)
    sh_ = an.get("share") or {}
    if not 3 <= len(sh_.get("reading") or []) <= 5 or not sh_.get("conclusion"):
        errs.append("share: reading 3~5개 · conclusion 필요")
    for i, t in enumerate(sh_.get("reading") or []):
        need_ev(t, f"share.reading[{i}]", errs)
    ao = an.get("always_on") or {}
    if sorted(ao.get("subs") or []) != sorted(always):
        errs.append(f"always_on.subs {ao.get('subs')} ≠ 팩 상시 모델 {always}")
    if not ao.get("text") or not ao.get("conclusion"):
        errs.append("always_on: text · conclusion 필요")
    for i, t in enumerate(ao.get("text") or []):
        need_ev(t, f"always_on.text[{i}]", errs)
    # 팩 overview_sections 중 상시 모델 밖 → extra_sections
    ex_ids = " ".join(f"{x.get('id', '')} {x.get('title', '')}" for x in an.get("extra_sections") or [])
    for s in meta.get("overview_sections") or []:
        code = s.split(":")[0].split()[0]
        if code in always:
            continue
        if code not in ex_ids and code.lower() not in ex_ids.lower():
            errs.append(f"extra_sections: 팩 개요 절 '{s[:30]}' 이 없음 (id 나 title 에 {code})")
    for i, x in enumerate(an.get("extra_sections") or []):
        if not x.get("text") or not x.get("conclusion"):
            errs.append(f"extra_sections[{i}]: text · conclusion 필요")
        for j, t in enumerate(x.get("text") or []):
            need_ev(t, f"extra_sections[{i}].text[{j}]", errs)

    # 2) 카드 · 링크
    seen = set()
    for i, c in enumerate(an.get("cards") or []):
        w = f"cards[{i}]({c.get('sub')})"
        seen.add(c.get("sub"))
        if c.get("sub") not in subs:
            errs.append(f"{w}: 팩 하위 카테고리 아님")
        if c.get("action") not in ACTIONS:
            errs.append(f"{w}: action '{c.get('action')}' 허용값 아님 {sorted(ACTIONS)}")
        if not c.get("line"):
            errs.append(f"{w}: line(한 줄 결론) 필요")
        need_ev(c, w, errs)
        if not c.get("links"):
            errs.append(f"{w}: links 필요(하위 페이지 또는 '이 페이지' 절)")
        for lk in c.get("links") or []:
            st, stem_ = lk.get("status"), lk.get("stem")
            if st not in STATUS:
                errs.append(f"{w}: 링크 상태 '{st}' 허용값 아님 {sorted(STATUS)}")
            has = bool(stem_) and (ROOT / f"site/{stem_}.html").exists()
            if st == "완료" and not has:
                errs.append(f"{w}: '{stem_}' 완료라 했는데 site/{stem_}.html 없음")
            if st in ("준비 중", "시범 작성 중") and has:
                warns.append(f"{w}: site/{stem_}.html 이 이미 있음 — 상태를 '완료'로 바꿀지 확인")
        if c.get("page_quote"):
            if not any(e.get("src") == "page" for e in c.get("evidence") or []):
                errs.append(f"{w}: page_quote 는 src 'page' 근거가 필요")
    miss = [s for s in subs if s not in seen]
    if miss:
        errs.append(f"cards: 하위 카테고리 카드 없음 {miss}")

    # 3) 인사이트 · 결정 · 한계
    for i, x in enumerate(an.get("insights") or []):
        if x.get("type") not in INS_TYPES:
            errs.append(f"insights[{i}].type '{x.get('type')}' 허용값 아님 {sorted(INS_TYPES)}")
        need_ev(x, f"insights[{i}]", errs)
        if len(x.get("text") or "") > 220:
            warns.append(f"insights[{i}]: {len(x['text'])}자 — 170자 안팎으로")
    if not 2 <= len(an.get("decisions") or []) <= 5:
        errs.append(f"decisions {len(an.get('decisions') or [])}개 — 2~5개")
    for i, d in enumerate(an.get("decisions") or []):
        if not d.get("question") or len(d.get("options") or []) < 2:
            errs.append(f"decisions[{i}]: question · options 2개 이상 필요")
        if d.get("recommend") not in (d.get("options") or []):
            errs.append(f"decisions[{i}]: recommend 가 options 중 하나와 글자가 같아야 함")
        need_ev(d, f"decisions[{i}]", errs)
    if len(an.get("limits") or []) < 2:
        errs.append("limits 2개 이상 필요")

    # 4) derived
    pack_nums = all_numbers(pack, set())
    pool = set(pack_nums)
    for d in an.get("derived") or []:
        try:
            got = float(safe_eval(d.get("expr", "")))
            val = float(d.get("value"))
            pool |= {got, val}
            if abs(got - val) > max(0.051, abs(got) * 0.005):
                errs.append(f"derived '{d.get('name')}': {d.get('expr')} = {got:.3f} ≠ {val}")
            for n in nums_in(d.get("expr", "")):   # 앞 derived 값(합계 등)을 다시 쓰는 식은 허용
                if not known(n, pool - {got, val}) and n not in (100.0,):
                    errs.append(f"derived '{d.get('name')}': 식의 숫자 {n:g} 팩에 없음")
        except Exception as e:  # noqa: BLE001
            errs.append(f"derived '{d.get('name')}' 계산 실패: {e}")

    # 5) 근거 경로 · 값
    n_ev = 0
    page_cache = {}
    for p, e in walk_ev(an):
        n_ev += 1
        src, ref, val = e.get("src"), str(e.get("ref", "")), e.get("value")
        if src == "pack":
            ok, actual = resolve(pack, ref)
            if not ok:
                errs.append(f"{p}: 팩 경로 못 찾음 '{ref}'")
            elif not match_value(val, actual):
                errs.append(f"{p}: 값 불일치 '{ref}' 적은 값 {val} / 실제 {json.dumps(actual, ensure_ascii=False)[:80]}")
        elif src == "page":
            st_, _, path = ref.partition(":")
            if st_ not in page_cache:
                pf = ROOT / f"analysis/{st_}.json"
                page_cache[st_] = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else None
            if page_cache[st_] is None:
                errs.append(f"{p}: 하위 페이지 analysis/{st_}.json 없음")
                continue
            ok, actual = resolve(page_cache[st_], path)
            if not ok:
                errs.append(f"{p}: 하위 페이지 경로 못 찾음 '{ref}'")
            elif str(val or "") not in json.dumps(actual, ensure_ascii=False):
                errs.append(f"{p}: 하위 페이지 글과 다름 '{ref}'")
            else:
                pool |= set(nums_in(val))
        else:
            errs.append(f"{p}: src 는 pack | page")
    # page_quote 는 인용 근거 글과 같아야 한다
    for i, c in enumerate(an.get("cards") or []):
        q = c.get("page_quote")
        if q and not any(e.get("src") == "page" and q == e.get("value") for e in c.get("evidence") or []):
            errs.append(f"cards[{i}]: page_quote 와 page 근거 value 가 글자 그대로 같아야 함")

    # 6) 문장 속 숫자 · 문장 규칙
    for p, k, t in walk(an):
        if k not in TEXT_KEYS and not re.search(r"\.options\[|\]$", p):
            continue
        for n in nums_in(t):
            if not known(n, pool):
                errs.append(f"숫자 출처 없음 {n:g} ← {p}: {t[:70]}")
        for rx, msg in BANNED:
            if re.search(rx, t):
                errs.append(f"{p}: {msg} — '{re.search(rx, t).group(0)}'")
        for seg in SEG.split(t):
            if "26F" in seg and re.search(r"판매(?!\s?모델)", seg) and nums_in(seg) \
                    and not re.search(r"진행|11/29|같은 주|누적", seg):
                errs.append(f"{p}: 26F 판매 숫자에 '11/29 누적·진행 중·25F 같은 주' 기준이 없음 — '{seg[:60]}'")
            for m in re.finditer(r"\d(?:\.\d+)?\s?배", seg):
                if len(re.findall(r"\d(?:\.\d+)?%", seg)) < 2 or "의 " not in seg:
                    errs.append(f"{p}: 'n배'는 '무엇의 X%가 무엇 Y%의 n배'로 — '{seg[:60]}'")
            if VAGUE.search(seg) and not re.search(r"\d", seg):
                errs.append(f"{p}: 모호한 동사 '{VAGUE.search(seg).group(0)}' 를 숫자 없이 씀")
            if p.startswith(".top.SS") or p.startswith(".shift.SS") or p.startswith(".market.SS"):
                if "티몰" in seg and re.search(r"\d", seg) and not re.search(r"쓰지 않|참고|없", seg):
                    errs.append(f"{p}: S/S 판단에 티몰(26FW) 숫자 — '{seg[:60]}'")
    return list(dict.fromkeys(errs)), warns, n_ev


if __name__ == "__main__":
    bad = False
    for st in sys.argv[1:] or ["GRP_HEADWEAR"]:
        e, w, n = validate(st)
        print(f"[{st}] 근거 {n}개 · 오류 {len(e)} · 경고 {len(w)}")
        for x in e:
            print("  ✗", x)
        for x in w:
            print("  △", x)
        bad |= bool(e)
    sys.exit(1 if bad else 0)
