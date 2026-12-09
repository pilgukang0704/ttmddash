"""WJ 기준 구조 검사 — 페이지마다 WJ 틀이 기대는 원본 자료가 있는지 센다(12/9).

왜 필요한가: WJ 틀은 렌더러 코드가 아니라 페이지별 원본 자료(v47.prod·지역 카드·점수 구성안 등)에 기대는데,
자료가 없으면 렌더러가 조용히 옛 구조로 그려 검사기가 잡지 못했다. 이 검사는 '빠진 자료'를 페이지별 건수로 드러낸다.

python -X utf8 scripts/wj_standard_check.py [ST…]        → 표 출력 · review/wj_standard.json
python -X utf8 scripts/wj_standard_check.py --strict ST  → 빠진 항목이 있으면 종료 코드 1 (게시 전 관문)
  12/9 추가 검사: 구성 판 = 페이지 권고(합계·라이프스타일·빼는 품번·신규·최신) · 공식 화면 site_round 있음·WJ 틀·원본보다 최신
  --no-round : 화면 검사 빼고 원본만(작성 중 확인용)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUND = ROOT / "site_round"   # 공식 화면(build_site 기본 = --ui47 --out site_round)
BOARD_SKIP = {"SOX": "v2 자료에 27F RAW 없음(양말 RAW는 용품 자료)"}   # 구성 판 계산 대상 아님


def board_check(st, a):
    """12/9 추가: 구성 판 = 페이지 권고(합계·라이프스타일·빼는 품번·신규)인지, 원본보다 오래되지 않았는지."""
    p = ROOT / f"plan/{st}.json"
    if not p.exists():
        return []
    pl = json.loads(p.read_text(encoding="utf-8"))
    pt = a.get("plan_top") or {}
    pg = {l["value"]: l.get("models_to") or 0 for l in pt.get("lifestyles") or []}
    ls = {}
    for c in pl.get("cells") or []:
        ls[c["lifestyle"]] = ls.get(c["lifestyle"], 0) + (c.get("rec") or 0)
    out = []
    if pl.get("basis") not in ("page", "page_lifestyle"):
        out.append("구성 판이 페이지 권고 기준이 아님(v2 plan.py 다시 계산)")
    if pg and (pl.get("total") != sum(pg.values()) or any(ls.get(k, 0) != v for k, v in pg.items())):
        out.append(f"구성 판 수 ≠ 페이지 권고(판 {pl.get('total')} · 페이지 {sum(pg.values())})")
    rm, na = set(), 0
    for s_ in (a.get("bridge") or {}).get("steps") or []:
        rm |= set(s_.get("remove") or []); na += len(s_.get("add") or [])
    po = {m["code"] for m in pl.get("models") or [] if m.get("action") == "out"}
    if rm and po != rm:
        out.append(f"구성 판 빼는 품번 ≠ 페이지 모델 목록({len(po ^ rm)}개 다름)")
    if (rm or na) and (pl.get("summary") or {}).get("new") != na:
        out.append(f"구성 판 신규 {(pl.get('summary') or {}).get('new')} ≠ 페이지 {na}")
    if p.stat().st_mtime < (ROOT / f"analysis/{st}.json").stat().st_mtime:
        out.append("구성 판이 분석 원본보다 오래됨(작성 뒤 다시 계산)")
    return out


def round_check(st):
    """12/9 추가: 공식 화면(site_round)이 있고, WJ 틀(__U47)이며, 원본 수정보다 늦게 만들어졌는지."""
    h = ROUND / f"{st}.html"
    if not h.exists():
        return ["공식 화면(site_round) 없음"]
    out = []
    if "window.__U47=1" not in h.read_text(encoding="utf-8", errors="ignore"):
        out.append("공식 화면이 WJ 틀이 아님(--ui47 없이 빌드)")
    srcs = [ROOT / f"analysis/{st}.json", ROOT / f"analysis/layout/{st}.json", ROOT / f"plan/{st}.json", ROOT / f"plan/r56/{st}.json", ROOT / f"packs/{st}.json"]
    newest = max((x.stat().st_mtime for x in srcs if x.exists()), default=0)
    if h.stat().st_mtime < newest:
        out.append("공식 화면이 원본보다 오래됨(다시 빌드)")
    return out
ACC_HINT = re.compile(r"^(BGX|BNE|CRB|CHK|ETC|HAT|HOB|LNR|POU|RUN|SBC|SNK|TOB|UBC)(_|$)")   # DS = 데님 스커트(의류) — 12/9 용품에서 뺌
COMBO_RE = re.compile(r"((?:(?<=^)|(?<=[\s(·,]))[A-Za-z0-9&'][A-Za-z0-9&' .×\-]*(?:·[A-Za-z0-9&' .×\-]+)*)\s?(라벨 조합(?!별)|조합(?!별|의 커브)(?=[은는이가을를에의\s)·,.]|$))")


def strings(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("evidence", "ref", "src", "img", "url", "id", "products", "cites"):
                continue
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)
    elif isinstance(o, str):
        yield o


def combo_errors(texts, show=False):
    n = 0
    for t in texts:
        for m in COMBO_RE.finditer(t):
            sp = m.group(1).strip()
            if sp and "×" not in sp and re.search(r"[A-Za-z]", sp) and not re.fullmatch(r"(?:\d{2}[FS](?:\s?RAW)?|RAW|MLB)", sp):
                n += 1
                if show:
                    print("   ×없음:", t[max(0, m.start() - 30):m.end() + 10])
    return n


def acc_v1_initial(st):
    """용품 자료(이니셜·기간 판매 기준) 페이지 — 지역 카드 숫자는 판매율 대신 판매 ÷ 이니셜·기간 판매도 된다(ACC 규칙)."""
    return bool(ACC_HINT.match(st)) or st.split('_')[0] in ('SOX', 'SMS')


def check(st):
    ap = ROOT / f"analysis/{st}.json"
    if not ap.exists():
        return None
    a = json.loads(ap.read_text(encoding="utf-8"))
    lp = ROOT / f"analysis/layout/{st}.json"
    lay = a["layout"] if "layout" in a else (json.loads(lp.read_text(encoding="utf-8")) if lp.exists() else {})   # TR 은 analysis 안에 layout(build_site 와 같은 순서)
    v = (lay.get("ui") or {}).get("v47") or {}
    pts = (a.get("situation") or {}).get("points") or []
    src = [p.get("source") for p in pts]
    acc = bool(ACC_HINT.match(st))
    texts = list(strings(a)) + list(strings(lay))
    for f in ("plan/r55", "plan/r56"):
        p = ROOT / f / f"{st}.json"
        if p.exists():
            texts += list(strings(json.loads(p.read_text(encoding="utf-8"))))
    miss = []
    need = [
        ("PART 01 ①~④ 왜?·그래서(v47.c1 4개)", len(v.get("c1") or []) >= 4),
        ("PART 01 ⑤ 라벨 조합 리뷰(v47.labels)", bool(v.get("labels"))),
        ("PART 02 출처별 왜?·그래서(v47.market)", len(v.get("market") or []) >= 3),
        ("PART 01 ③ 지역 카드(situation source '지역')", "지역" in src),
        ("PART 04 Product 주력·신규(v47.prod)", bool(v.get("prod"))),
    ]
    if not acc and not st.endswith("_28S") and st not in BOARD_SKIP:   # 구성 판(v2/scripts/plan.py)은 F 시즌 의류만 — S/S·용품·SOX 제외
        need.append(("PART 04 ② 라벨 조합별 구성 판(plan/<ST>.json, 페이지 권고 기준)", (ROOT / f"plan/{st}.json").exists()))
    for name, ok in need:
        if not ok:
            miss.append(name)
    miss += board_check(st, a)
    if "--no-round" not in sys.argv:
        miss += round_check(st)
    ce = combo_errors(texts, show="--show" in sys.argv)
    if ce:
        miss.append(f"라벨 조합 이름 × 없음 {ce}곳")
    weekly = sum(len(re.findall(r"(?:주간|한 주)\s?[\d,]+\s?(?:pcs|장|개)", t)) for t in texts if re.search(r"티몰|위안", t))
    if weekly:
        miss.append(f"티몰 판매량을 '주간·한 주'로 적은 곳 {weekly}곳(丰潮 API 4주·1주로)")
    gs = sum(len(re.findall(r'(?:^|(?<=[.!?。]\s)|(?<=\n))그래서\s*,?\s', t)) for t in texts)   # 12/10 WJ_WRITE_BRIEF 23행: '그래서'로 문장을 시작하지 않는다
    if gs:
        miss.append(f"'그래서'로 시작하는 문장 {gs}곳(scripts/fix_geuraeseo.py)")
    if st.endswith("_28S"):   # 12/9 S/S: 판매 26S(마감) → 구성 27S RAW → 기획 28S
        r28 = sum(t.count("28S RAW") for t in texts)
        if r28:
            miss.append(f"S/S RAW는 27S — '28S RAW' 표기 {r28}곳")
        rc = [p for p in pts if p.get("source") == "지역"]
        bad = sum(len(re.findall(r"예상 마감|같은 주", json.dumps(p, ensure_ascii=False))) for p in rc)
        if bad:
            miss.append(f"S/S 지역 카드에 '예상 마감·같은 주' {bad}곳(26S는 마감 시즌 → 26S 마감 vs 25S 마감)")
    rcs = [p for p in pts if p.get("source") == "지역"]
    if rcs and acc_v1_initial(st):
        txt = " ".join(str(n.get(k, "")) for p in rcs for n in (p.get("numbers") or []) for k in ("label", "value", "compare"))
        if not ("한국" in txt and "중국" in txt):
            miss.append("지역 카드 숫자 칸에 한국·중국 값 없음")
    if rcs and not acc_v1_initial(st):
        labs = " ".join(str(n.get("label", "")) for p in rcs for n in (p.get("numbers") or []))
        if not (re.search(r"한국[^ ]* ?판매율|한국 .*판매율", labs) and re.search(r"중국[^ ]* ?판매율|중국 .*판매율", labs)):
            miss.append("지역 카드 숫자 칸에 한국·중국 판매율 없음(WJ 틀: 한국·중국 판매율 + 비교)")
    pr = v.get("prod") or {}
    if pr and not (pr.get("main_why") and pr.get("main") is not None):
        miss.append("Product 주력 이유(main_why)·주력 목록(main) 없음")
    return dict(st=st, acc=acc, missing=miss, n_missing=len(miss))


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    strict = "--strict" in sys.argv
    sts = args or sorted(p.stem for p in (ROOT / "analysis").glob("*.json") if not p.stem.startswith(("_", "GRP_")) and not p.stem.endswith("_codex") and p.stem not in ("HD_A", "HD_B"))   # HD_A·HD_B = 12/4 옛 시험본(build_site·publish 에서도 제외)
    out = [r for r in (check(s) for s in sts) if r]
    for r in out:
        print(f"{r['st']:9} {'용품' if r['acc'] else '의류'} 빠짐 {r['n_missing']}" + ("" if not r["missing"] else " — " + " · ".join(r["missing"])))
    ok = sum(1 for r in out if not r["missing"])
    print(f"\n{len(out)}개 중 WJ 기준 완비 {ok}개")
    if not args:
        (ROOT / "review").mkdir(exist_ok=True)
        (ROOT / "review/wj_standard.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    if strict and any(r["missing"] for r in out):
        sys.exit(1)


if __name__ == "__main__":
    main()
