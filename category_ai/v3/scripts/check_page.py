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
  ✗ 근거 표의 내부 경로·필드(reg.CHN.stor · demand kc · '· share' · '· mentions' · '· stor') · 숫자 인덱스 라벨('기장 0 ·' · '상위 상품 0 ·')
  ✗ 화면 글에 남은 '숫자+장'(단위는 pcs)
  ✗ 라이프스타일 칩 물량 판정어와 맨 위 한 줄 요약 판정어가 다름
  ✗ 같은 지역·같은 판매율인데 '평균의 n배'가 두 값으로 나옴(반올림 기준 다름)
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
DOTPATH = re.compile(r"(?<![A-Za-z0-9])[a-z_]+\.[A-Z]{3}\.[a-z_]+|(?<![A-Za-z])demand kc(?![A-Za-z])")
FIELDTOK = re.compile(r"·\s(share|stor|sale|mentions|demand|ord|init|ini|re|w8|kc|reg|n|st|value|name)(?=\s|	|$|\s\d)")
IDXLAB = re.compile(r"(안에서 [^	·]{1,20}? \d{1,2} ·|상위 상품 \d{1,3} ·|(?<![가-힣])(조직|기장|핏|넥 타입|소재|컬러) \d{1,2} ·)")
JANG = re.compile(r"\d\s?장(?=$|[^가-힣]|[이을은의과와에씩만도보까인부가뿐대쯤정])|(?<![가-힣])장수(?!선)")
REGX = re.compile(r"(한국|중국|한|중)\s*(\d+(?:\.\d+)?)%\s*\(?(?:한국 |중국 )?평균의 (\d+\.\d\d)배")
VERB = {"늘리": "▲ 늘림", "늘립": "▲ 늘림", "소폭 늘리": "■ 소폭 늘림", "그대로 두": "■ 그대로", "그대로 둡": "■ 그대로", "소폭 줄이": "■ 소폭 줄임", "줄이": "▼ 줄임", "줄입": "▼ 줄임"}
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
        if (((sc or {}).get("category") or {}).get("acc_v2") or {}).get("alloc") and pt.get("cells"):   # 12/7 ACC v2 페이지: 물량 출처 = acc_v2.alloc(기존 이니셜 기준 계산은 쓰지 않음)
            sb = ilu.spec_from_file_location("bs_v2", ROOT / "scripts" / "build_site.py"); bs = ilu.module_from_spec(sb); sb.loader.exec_module(bs)
            pa = bs.plan_alloc_v2(pack, an, stem)
            numbers_in(pa, alloc)
            for k0, o in (pa.get("life") or {}).items():
                if isinstance(o, dict) and not k0.startswith("_"):
                    alloc.add(round((o.get("KOR") or 0) + (o.get("CHN") or 0)))
                    for cr in (o.get("cells") or {}).values():
                        alloc.add(round((cr.get("KOR") or 0) + (cr.get("CHN") or 0)))
        elif sc and pt.get("cells"):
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


SITE_DIR, TXT_DIR = ROOT / "site", ROOT / "review"   # 12/9 R54: --site <화면 폴더> --txt <글 폴더> 로 새 라운드 화면을 검사(주간 갱신)


def refresh(stem):
    site, txt = SITE_DIR / f"{stem}.html", TXT_DIR / f"{stem}_page.txt"
    if not site.exists():
        print(f"[{stem}] {site} 없음 — build_site.py {stem} 먼저")
        return False
    if not txt.exists() or txt.stat().st_mtime < site.stat().st_mtime:
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts" / "page_text.py"), stem, "--site", str(SITE_DIR), "--out", str(TXT_DIR)], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout, r.stderr)
            return False
    return True


def check(stem):
    if not refresh(stem):
        return [("✗", 0, "화면 글을 만들지 못함", "")], 1
    lines = (TXT_DIR / f"{stem}_page.txt").read_text(encoding="utf-8").splitlines()
    pt, okn, pack = allowed_pieces(stem)
    labels = label_words(pack) if pack else set()
    ss = stem.endswith("_28S")
    out = []
    _dc = ROOT / ("review/_decision_check_ne.json" if "data-r84" in (SITE_DIR / f"{stem}.html").read_text(encoding="utf-8", errors="ignore") else "review/_decision_check.json")   # 12/21 새 판 페이지는 새 판 빌드의 기록으로   # 12/6: build_site 가 남긴 '선택지 문장 물량 ≠ 계산식 물량'
    if _dc.exists():
        for it in (json.loads(_dc.read_text(encoding="utf-8")).get(stem) or []):
            out.append(("✗", 0, "선택지 문장 물량 ≠ 계산식 물량(빠지는 칸을 cells 에 모델 0 으로 적었나)", f"{it['decision']} '{it['option']}' 계산식 {it.get('key','total')} {it['calc_total']:,.0f}pcs · 문장: {it['effect']}"))
    defined = {m.group(1) for ln in lines for m in DEF_MULT.finditer(ln)}
    labels |= {m.group(1) for ln in lines for m in re.finditer(r"@([A-Za-z0-9_.]+)", ln)}   # 인스타 계정 이름
    labels |= {str(v.get("brand")) for v in ((pack or {}).get("market_items") or {}).values() if isinstance(v, dict) and v.get("brand")}
    web_titles = set()   # 출처 목록(웹 기사 제목) — 제목 속 'n배'는 원문이라 배수 검사에서 뺀다
    for wf in {ROOT / f"research/{stem}_web.md", ROOT / f"research/{stem.split('_')[0]}_web.md"}:   # 12/6: S/S 는 <STEM>_web.md
        if not wf.exists():
            continue
        for wm in re.finditer(r"^\s*-?\s*\[\d+\]\s*(.+)$", wf.read_text(encoding="utf-8").split("## 출처 목록", 1)[-1], re.M):
            wt = re.sub(r"https?://\S+", "", wm.group(1)).strip(" ,·-")
            web_titles.add(wt.replace("\\", "")[:30])
            for part in re.split(r"[\"“”'‘’]", wt):   # 따옴표로 나눈 조각(기사 제목 본문)도 등록 — 화면은 따옴표를 \" 로 바꿔 쓴다
                part = part.replace("\\", "").strip(" ,·-")
                if len(part) >= 12:
                    web_titles.add(part[:30])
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
        src_line = bool(re.match(r"^\s*\[\d+\]", t)) or "http" in ln or any(w in t.replace("\\", "") for w in web_titles)   # 웹 출처 목록·기사 제목은 원문이라 배수 검사에서 뺀다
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
            if "÷" in pre or any("÷ 수요" in x for x in lines[max(0, i - 8):i]):
                continue   # 'A ÷ B: n배'처럼 분모를 밝힌 문구·그 표의 열(코드 표 '27S 발주 ÷ 수요')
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
    # 근거 표의 내부 경로·필드·숫자 인덱스 라벨, 남은 '장', 지역 배수 두 값
    seen_idx = {}
    for i, ln in enumerate(lines, 1):
        t = URL.sub(" ", ln)
        ev_row = "	" in t and not re.match(r"^\s*\[\d+\]", t)
        for mm in DOTPATH.finditer(t):
            out.append(("✗", i, "근거에 내부 경로(필드명)", t[max(0, mm.start() - 25):mm.end() + 15].strip()))
        if ev_row:
            for mm in FIELDTOK.finditer(t.split("	")[1] if t.count("	") >= 1 else t):
                out.append(("✗", i, "근거 라벨에 영문 필드명", t[:90].strip()))
                break
            for mm in IDXLAB.finditer(t):
                out.append(("✗", i, "근거 라벨에 숫자 인덱스", t[max(0, mm.start() - 25):mm.end() + 15].strip()))
        if "http" not in ln:
            for mm in JANG.finditer(t):
                out.append(("✗", i, "'장' 남음(→ pcs)", t[max(0, mm.start() - 25):mm.end() + 10].strip()))
        for mm in REGX.finditer(t):
            k = (mm.group(1)[0], mm.group(2))
            seen_idx.setdefault(k, {}).setdefault(mm.group(3), i)
    for (rg, st), vs in seen_idx.items():
        if len(vs) > 1:
            xs = sorted(vs, key=float)
            if float(xs[-1]) - float(xs[0]) <= 0.011:
                out.append(("✗", min(vs.values()), "같은 지역·판매율의 배수가 두 값", f"{'한국' if rg == '한' else '중국'} {st}% → " + " / ".join(f"평균의 {x}배(L{vs[x]})" for x in xs)))
    # 라이프스타일 칩 판정어 vs 맨 위 요약
    summ = next((ln for ln in lines if ln.startswith("라이프스타일은 ")), None)
    if summ:
        names = [(m.start(), m.group(1)) for m in re.finditer(r"([A-Z][A-Za-z&'\- ]*?) \(", summ)]
        verbs = [(m.start(), VERB[m.group(1)]) for m in re.finditer(r"는 (소폭 늘리|소폭 줄이|그대로 두|그대로 둡|늘리|늘립|줄이|줄입)", summ)]
        want = {}
        for pos, nm in names:
            nx = next((v for p_, v in verbs if p_ > pos), None)
            if nx:
                want[nm.strip()] = nx
        for i in range(3, len(lines) - 1):
            if lines[i].strip() == "물량" and lines[i - 2].strip() == "모델" and re.match(r"^[▲▼■] ", lines[i + 1].strip()):
                nm, got = lines[i - 3].strip(), lines[i + 1].strip()
                if nm in want and want[nm] != got:
                    out.append(("✗", i + 2, "라이프스타일 칩 판정어 ≠ 맨 위 요약", f"{nm}: 칩 '{got}' · 요약 '{want[nm]}'"))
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
    global SITE_DIR, TXT_DIR
    bad = False
    args = sys.argv[1:]
    for flag in ("--site", "--txt"):
        if flag in args:
            j = args.index(flag); v = Path(args[j + 1]); v = v if v.is_absolute() else ROOT / v
            if flag == "--site": SITE_DIR = v
            else: TXT_DIR = v
            del args[j:j + 2]
    TXT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"검사 화면: {SITE_DIR} · 화면 글: {TXT_DIR}")
    for st in args or ["TS_28S"]:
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
