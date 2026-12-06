"""화면 글 자동 점검 — 사람 검토 전에 돌린다 (RULES_DIGEST §5 5단계).

사용: python -X utf8 scripts/check_page.py TS_28S [TS ...]
  review/<STEM>_page.txt 가 site/<STEM>.html 보다 오래됐으면 page_text.py 를 먼저 돌린다.
  종료코드 1 = 문제(✗) 있음. 경고(△)는 알리기만 한다.

점검
  ✗ 화면에 날것으로 나온 내부 이름(snake_case · internal · cells · rows · cy_st 같은 필드명)
  ✗ 맨 배수(앞 30자에 '의 '·'대비'가 없는 'n배')
  ✗ 'DS LAB' · 'PREP'(→ RAW) · 값으로 나온 'TBA'
  ✗ 첫 화면(top)의 물량 — plan_top.category.volume_to 가 안 보이거나, 계산식(--alloc)·plan_top 에 없는 'N장'
  △ 시즌 글자: S/S 화면의 26F·27F·25F, F/W 화면의 26S·27S·28S
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

URL = re.compile(r"https?://\S+")
SNAKE = re.compile(r"(?<![A-Za-z0-9@_/.])[a-z][a-z0-9]*(?:_[a-z0-9]+)+(?![A-Za-z0-9_])")
RAWKEY = re.compile(r"internal\s*[·.]|cells\s*[·.]\s*rows|(?<![A-Za-z0-9_])(?:cy_st|ny_n|share_in|yoy|cy_idx|ly_cl_idx|ly_cl_st|kor_st|chn_st|eta2_cy|tba_ny_pct|part_cd|models_to|volume_to|vol_base|st_cy)(?![A-Za-z0-9_])")
MULT = re.compile(r"(?<![0-9.])\d+(?:\.\d+)?배")
PCS = re.compile(r"(\d{1,3}(?:,\d{3})+)\s*장")
TBA = re.compile(r"(?<![A-Za-z0-9_])TBA(?![A-Za-z0-9_])")
PREP = re.compile(r"(?<![A-Za-z0-9_])PREP(?![A-Za-z0-9_])")
FW_OK = re.compile(r"중국 지사|26FW|27FW|25FW|FW 리포트|F/W")
SS_OK = re.compile(r"전년|작년|비교|대비|마감|S/S 리포트|S/S")
DEF_MULT = re.compile(r"(?:의|대비|보다)\s*(\d+(?:\.\d+)?)배")   # 앞에 'X의 n배'로 풀어 쓴 배수 — 같은 화면의 짧은 되풀이('중국 1.1배')는 허용


def label_words(pack):
    """pack 안의 라벨 값(분포 키·axes 값·라벨 사전 값) — 영어 snake_case 라벨 값은 화면에 그대로 나와도 된다."""
    ok = set()

    def w(o, k=""):
        if isinstance(o, dict):
            for kk, v in o.items():
                if k == "dist" or kk in ("dist", "labels", "vlm", "by_label"):
                    if kk != "dist" and isinstance(v, dict):
                        ok.update(str(x) for x in v.values() if isinstance(x, str))
                if k == "dist":
                    ok.add(str(kk))
                w(v, kk)
        elif isinstance(o, list):
            for v in o:
                w(v, k)
        elif isinstance(o, str) and k in ("value", "dimension", "theme", "raw", "fabric", "sub_sesn"):
            ok.add(o)
    w(pack)
    return {x for x in ok if SNAKE.fullmatch(x)}


def numbers_in(o, acc):
    if isinstance(o, dict):
        for v in o.values():
            numbers_in(v, acc)
    elif isinstance(o, list):
        for v in o:
            numbers_in(v, acc)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        acc.add(round(o))
    elif isinstance(o, str):
        for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", o):
            try:
                acc.add(round(float(m.group().replace(",", ""))))
            except ValueError:
                pass
    return acc


def allowed_pieces(stem):
    """첫 화면 '장' 숫자의 출처: --alloc 결과 · plan_top · 자료 묶음의 규모 계산(기준 발주·입고)."""
    an_f, pk_f = ROOT / f"analysis/{stem}.json", ROOT / f"packs/{stem}.json"
    if not an_f.exists() or not pk_f.exists():
        return None, None, None
    an = json.loads(an_f.read_text(encoding="utf-8"))
    pack = json.loads(pk_f.read_text(encoding="utf-8"))
    pt = an.get("plan_top") or {}
    alloc = set()
    try:
        import importlib.util as ilu
        sp = ilu.spec_from_file_location("scale_mod", ROOT / "scripts" / "scale.py"); sm = ilu.module_from_spec(sp); sp.loader.exec_module(sm)
        if an.get("mode") == "core":   # 모델 수 등 코드가 채우는 값은 build_site.core_fill 과 같게
            sb = ilu.spec_from_file_location("bs_mod", ROOT / "scripts" / "build_site.py"); bs = ilu.module_from_spec(sb); sb.loader.exec_module(bs)
            an = bs.core_fill(pack, an); pt = an.get("plan_top") or {}
        sc = (pack.get("internal") or {}).get("scale")
        LS = pt.get("lifestyles") or []
        if sc and pt.get("cells"):
            al = sm.alloc(sc, {x.get("value"): x.get("models_to") or 0 for x in LS},
                          {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}, pt["cells"])
            numbers_in(al, alloc)
            for o in al.values():   # 칸별 한국+중국 합, 라이프스타일별 합
                if isinstance(o, dict):
                    k_, c_ = o.get("KOR"), o.get("CHN")
                    if isinstance(k_, (int, float)) and isinstance(c_, (int, float)):
                        alloc.add(round(k_ + c_))
                    for cr in (o.get("cells") or {}).values():
                        alloc.add(round((cr.get("KOR") or 0) + (cr.get("CHN") or 0)))
    except Exception as e:  # noqa: BLE001
        print(f"  (alloc 계산 실패: {e})")
    plan = numbers_in(pt, set())
    scale = numbers_in((pack.get("internal") or {}).get("scale") or {}, set())
    return pt, alloc | plan | scale, pack


def refresh(stem):
    site, txt = ROOT / "site" / f"{stem}.html", ROOT / "review" / f"{stem}_page.txt"
    if not site.exists():
        print(f"[{stem}] site/{stem}.html 없음 — build_site.py {stem} 먼저")
        return False
    if not txt.exists() or txt.stat().st_mtime < site.stat().st_mtime:
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts" / "page_text.py"), stem], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout, r.stderr)
            return False
    return True


def check(stem):
    if not refresh(stem):
        return [("✗", 0, "화면 글을 만들지 못함", "")], 1
    lines = (ROOT / "review" / f"{stem}_page.txt").read_text(encoding="utf-8").splitlines()
    pt, okn, pack = allowed_pieces(stem)
    labels = label_words(pack) if pack else set()
    ss = stem.endswith("_28S")
    out = []
    defined = {m.group(1) for ln in lines for m in DEF_MULT.finditer(ln)}
    labels |= {m.group(1) for ln in lines for m in re.finditer(r"@([A-Za-z0-9_.]+)", ln)}   # 인스타 계정 이름
    labels |= {str(v.get("brand")) for v in ((pack or {}).get("market_items") or {}).values() if isinstance(v, dict) and v.get("brand")}
    web_titles = set()   # 출처 목록(웹 기사 제목) — 제목 속 'n배'는 원문이라 배수 검사에서 뺀다
    wf = ROOT / f"research/{stem.split('_')[0]}_web.md"
    if wf.exists():
        for wm in re.finditer(r"^\s*-?\s*\[\d+\]\s*(.+)$", wf.read_text(encoding="utf-8").split("## 출처 목록", 1)[-1], re.M):
            wt = re.sub(r"https?://\S+", "", wm.group(1)).strip(" ,·-")
            if len(wt) >= 12:
                web_titles.add(wt[:30])
    top_range, cur = None, None
    for i, ln in enumerate(lines, 1):
        m = re.match(r"### \[(.*?)\]", ln)
        if m:
            if cur == "top":
                top_range = (top_range[0], i - 1)
            cur = m.group(1)
            if cur == "top":
                top_range = (i + 1, len(lines))
            continue
        t = URL.sub(" ", ln)
        if not t.strip():
            continue
        for mm in SNAKE.finditer(t):
            if mm.group() in labels or RAWKEY.fullmatch(mm.group()):
                continue
            out.append(("✗", i, "날것 내부 이름", t[max(0, mm.start() - 25):mm.end() + 25].strip()))
        for mm in RAWKEY.finditer(t):
            out.append(("✗", i, "날것 필드명", t[max(0, mm.start() - 25):mm.end() + 25].strip()))
        src_line = bool(re.match(r"^\s*\[\d+\]", t)) or "http" in ln or any(w in t for w in web_titles)   # 웹 출처 목록·기사 제목은 원문이라 배수 검사에서 뺀다
        for mm in ([] if src_line else MULT.finditer(t)):
            pre = t[max(0, mm.start() - 30):mm.start()]
            post = t[mm.end():mm.end() + 8]
            if "의 " in pre or "대비" in pre or pre.rstrip().endswith("보다"):
                continue
            if mm.group()[:-1] in defined:   # 화면 어딘가에서 '…의 n배'로 이미 풀어 쓴 값
                continue
            if pre.rstrip().endswith("실음 (") or pre.rstrip().endswith("실음(") or post.startswith(" 이상)") or post.startswith("보다 크") or post.startswith("보다 작"):
                continue   # 코드가 쓰는 문구(적중률 판정·계산 주석)
            if any("입고 배수" in x for x in lines[max(0, i - 3):i - 1]):
                continue   # 코드 표의 '입고 배수' 열
            out.append(("✗", i, "맨 배수(무엇의 n배인지 없음)", t[max(0, mm.start() - 30):mm.end() + 10].strip()))
        if "DS LAB" in t or "DSLAB" in t:
            out.append(("✗", i, "DS LAB 인용", t[:80]))
        for mm in PREP.finditer(t):
            out.append(("✗", i, "'PREP' 대신 'RAW'", t[max(0, mm.start() - 25):mm.end() + 25].strip()))
        for mm in TBA.finditer(t):
            ctx = t[max(0, mm.start() - 30):mm.end() + 20]
            if "미입력" in t or "/TBA" in ctx:
                continue
            out.append(("✗", i, "TBA 가 값으로 나옴(→ 미입력)", ctx.strip()))
        # 시즌 글자
        if ss and not FW_OK.search(t):
            for mm in re.finditer(r"(?<![0-9A-Za-z])2[5-7]F(?![A-Za-z0-9])", t):
                out.append(("△", i, "S/S 화면에 F/W 시즌 글자", t[max(0, mm.start() - 25):mm.end() + 25].strip()))
                break
        if not ss and not SS_OK.search(t):
            for mm in re.finditer(r"(?<![0-9A-Za-z])2[6-8]S(?![A-Za-z0-9])", t):
                out.append(("△", i, "F/W 화면에 S/S 시즌 글자", t[max(0, mm.start() - 25):mm.end() + 25].strip()))
                break
    # 첫 화면 숫자
    if top_range and pt is not None:
        top = lines[top_range[0] - 1:top_range[1]]
        vt = ((pt.get("category") or {}).get("volume_to"))
        if vt is not None:
            want = f"{round(vt):,}"
            if not any(want in ln for ln in top):
                out.append(("✗", top_range[0], "첫 화면에 plan_top.category.volume_to 가 안 보임", f"{want}장"))
        for j, ln in enumerate(top, top_range[0]):
            ln = re.sub(r"주간\s*[\d,]+\s*장", " ", ln)   # 시장 상품 카드의 주간 판매 수량은 자료 값
            ln = re.sub(r"[\d,]+\s*장\s*미만", " ", ln)   # 화면 틀의 표본 기준 문구('1,000장 미만')
            for mm in PCS.finditer(ln):
                v = int(mm.group(1).replace(",", ""))
                if v < 100000 and not mm.group(1).count(",") >= 2:
                    pass
                if not any(abs(v - a) <= max(1, a * 0.0005) for a in okn if a):
                    out.append(("✗", j, "첫 화면의 장수가 계산식·plan_top 에 없음", ln[max(0, mm.start() - 30):mm.end() + 8].strip()))
    return out, len(lines)


def main():
    bad = False
    for st in sys.argv[1:] or ["TS_28S"]:
        res, n = check(st)
        errs = [r for r in res if r[0] == "✗"]
        warns = [r for r in res if r[0] == "△"]
        by = {}
        for r in res:
            by[(r[0], r[2])] = by.get((r[0], r[2]), 0) + 1
        print(f"[{st}] 문제 {len(errs)} · 경고 {len(warns)}  ({', '.join(f'{k[1]} {v}' for k, v in by.items()) or '없음'})")
        for s, i, kind, ex in res[:60]:
            print(f"  {s} L{i} {kind}: {ex}")
        if len(res) > 60:
            print(f"  … {len(res) - 60}건 더")
        bad |= bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
