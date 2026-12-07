"""카테고리 AI 분석 시트 화면 만들기 — analysis/<ITEM>.json + packs/<ITEM>.json → site/<ITEM>.html, site/index.html

사용: python -X utf8 build_site.py [DJ TR]
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
ITEMS = {  # 12/7: 이름은 Category Analysis 대시보드(pilgu/Category_analysis_detail ITEM_META ko)와 같게 — 묶은 페이지는 하위 이름을 · 로. 예외(사용자 12/7): TS 티셔츠, RS 반팔 맨투맨
    "DJ": "다운점퍼", "DV": "다운베스트", "PD": "패딩점퍼", "FD": "플리스점퍼", "JP": "점퍼", "WJ": "바람막이", "DK": "진자켓",
    "HD": "후드티", "MT": "맨투맨", "RS": "반팔 맨투맨", "SWT": "스웨터풀오버·가디건", "TS": "티셔츠", "TO": "TOP", "PQ": "피케셔츠",
    "WS": "우븐셔츠", "DR": "데님셔츠", "TR": "트레이닝 집업", "OP": "원피스",
    "PT": "팬츠", "WP": "우븐팬츠", "DP": "진바지", "SP": "반바지", "SM": "우븐반바지", "DS": "데님스커트", "SK": "스커트",
    "UBC": "언스트럭처 볼캡", "SBC": "스트럭처 볼캡", "HAT": "햇·썬캡·매쉬캡·비니", "BNE": "비니·동절 모자",
    "HOB": "호보백", "CRB": "크로스백", "TOB": "토트백·버킷백", "BGX": "버킷백·백팩",
    "SNK": "스니커즈", "LNR": "라이너", "RUN": "러너·아웃도어", "CHK": "청키", "SMS": "썸머 슈즈",
    "SOX": "양말", "POU": "파우치", "ETC": "기타 ACC"}


def web_sources(item):
    f = ROOT / f"research/{item}_web.md"
    if not f.exists():
        return {}
    txt = f.read_text(encoding="utf-8")
    part = txt.split("## 출처 목록", 1)[-1]
    out = {}
    for m in re.finditer(r"^\s*-?\s*\[(\d+)\]\s*(.+)$", part, re.M):
        line = m.group(2).strip()
        url = re.search(r"https?://\S+", line)
        u = url.group(0).rstrip(").,") if url else ""
        km = re.search(r"(mlb_ax/key_meeting_notes/[^,\n]+?\.(?:html|pdf))", line)   # 사내 회의 자료 → S3 공개 주소
        if not u and km:
            from urllib.parse import quote
            u = "https://static-dashff.fnf.co.kr/" + quote(km.group(1))
        t = re.sub(r"https?://\S+", "", line)
        t = re.sub(r"(?:S3\s*)?mlb_ax/key_meeting_notes/[^,\n]+?\.(?:html|pdf)\s*", "", t)   # 화면에는 회의 자료 이름만
        out[m.group(1)] = {"t": re.sub(r"\s{2,}", " ", t).strip(" ,·-"), "u": u}
    return out


def cited_market(pack, a):
    """분석이 인용한 market_items 만 골라 화면용으로 줄인다."""
    mi = pack.get("market_items") or {}
    ids = set()
    def w(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("cites", "ref_market") and isinstance(v, list):
                    ids.update(x for x in v if isinstance(x, str))
                elif k == "modify_ref" and isinstance(v, dict):
                    for l in v.values():
                        ids.update(l or [])
                else:
                    w(v)
        elif isinstance(o, list):
            for v in o:
                w(v)
    w(a)
    return {i: {"s": mi[i]["src"], "n": mi[i].get("name"), "b": mi[i].get("brand"), "i": mi[i].get("img"), "u": mi[i].get("url"), "p": mi[i].get("price"), "q": mi[i].get("qty"), "t": (mi[i].get("labels") or {}).get("tags")} for i in ids if i in mi}


BANDS = [("나노", 0, 1e4), ("마이크로", 1e4, 1e5), ("매크로", 1e5, 3e5), ("대형", 3e5, 1e6), ("메가", 1e6, 1e12)]


def sns_diverse(pack, n=24, stem=None):
    """인스타 게시물: 계정당 1개(반응 가장 큰 것), 팔로워 규모 묶음을 돌아가며 — 반응률(반응 ÷ 팔로워) 순.
    R19: 사진 확인표(review/<STEM>_photo_check.json)에서 ok=false 인 게시물과 디자인 라벨이 없는 게시물(상품이 안 보임)은 뺀다."""
    bad = set()
    pc = ROOT / f"review/{stem}_photo_check.json" if stem else None
    if pc and pc.exists():
        bad = {x["id"] for x in json.loads(pc.read_text(encoding="utf-8")).get("items", []) if x.get("ok") is False}
    best = {}
    for v in (pack.get("market_items") or {}).values():
        if v.get("src") != "인스타" or not v.get("brand") or v.get("id") in bad or not ((v.get("labels") or {}).get("design")):
            continue
        if v["brand"] not in best or (v.get("eng") or 0) > (best[v["brand"]].get("eng") or 0):
            best[v["brand"]] = v
    by = {b[0]: [] for b in BANDS}
    for v in best.values():
        fo = v.get("followers") or 0
        band = next(b[0] for b in BANDS if b[1] <= fo < b[2])
        rate = (v.get("eng") or 0) / fo * 100 if fo else None
        by[band].append(dict(id=v["id"], user=v["brand"], img=v.get("img"), url=v.get("url"), date=v.get("date"), followers=fo, eng=v.get("eng"),
                             rate=round(rate, 2) if rate else None, band=band))
    for k in by:
        by[k].sort(key=lambda x: -(x["rate"] or 0))
    out, order = [], ["마이크로", "매크로", "나노", "대형", "메가"]
    while len(out) < n and any(by[k] for k in order):
        for k in order:
            if by[k] and len(out) < n:
                out.append(by[k].pop(0))
    counts = {b[0]: sum(1 for v in best.values() if b[1] <= (v.get("followers") or 0) < b[2]) for b in BANDS}
    return dict(posts=out, accounts=len(best), band_counts=counts)


def resolve_refs(pack, an):
    """화면용(메모리에서만): 근거 ref 의 목록 번호를 값 이름으로 바꾼다 — '기장 0'·'상위 상품 0' 같은 번호 라벨이 화면에 나오지 않게.
      internal.label_cuts.….inner.KEY/0/field → KEY/<value>/field · market.musinsa.top_goods/0/field → top_goods/<상품 번호>/field"""
    import copy
    an = copy.deepcopy(an)
    LC = (pack.get("internal") or {}).get("label_cuts") or {}
    TG = ((pack.get("market") or {}).get("musinsa") or {}).get("top_goods") or []
    MB = ((pack.get("market") or {}).get("musinsa") or {}).get("brands") or []
    AX = (pack.get("internal") or {}).get("axes") or []

    def fix(r):
        m = re.match(r"^(internal\.label_cuts[./](\w+)[./]([^./]+)[./]inner[./]([A-Za-z0-9_]+))[./](\d+)[./]([a-z0-9_]+)$", r)
        if m:
            lst = ((((LC.get(m.group(2)) or {}).get(m.group(3)) or {}).get("inner") or {}).get(m.group(4)))
            i = int(m.group(5))
            if isinstance(lst, list) and i < len(lst) and isinstance(lst[i], dict) and lst[i].get("value") is not None:
                return f"{m.group(1)}/{lst[i]['value']}/{m.group(6)}"
        m = re.match(r"^market\.musinsa\.top_goods[./](\d{1,3})[./](\w+)$", r)
        if m and int(m.group(1)) < len(TG) and (TG[int(m.group(1))] or {}).get("goods"):
            return f"market.musinsa.top_goods/{TG[int(m.group(1))]['goods']}/{m.group(2)}"
        # 12/6: 축·브랜드 목록 번호 → 이름 ('9 · 판매 비중', '브랜드 0' 방지)
        m = re.match(r"^internal\.axes[./](\d{1,2})[./]rows[./](\d{1,3})[./]([a-z0-9_]+)$", r)
        if m and int(m.group(1)) < len(AX):
            a = AX[int(m.group(1))] or {}
            rows = a.get("rows") or []
            if a.get("key") and int(m.group(2)) < len(rows) and (rows[int(m.group(2))] or {}).get("value") is not None:
                return f"internal.axes.{a['key']}/{rows[int(m.group(2))]['value']}/{m.group(3)}"
        m = re.match(r"^market\.musinsa\.brands[./](\d{1,2})[./](\w+)$", r)
        if m and int(m.group(1)) < len(MB) and (MB[int(m.group(1))] or {}).get("brand"):
            return f"market.musinsa.brands/{MB[int(m.group(1))]['brand']}/{m.group(2)}"
        return r

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("ref"), str):
                o["ref"] = fix(o["ref"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(an)
    return an


def plan_alloc(pack, an):
    """scale.alloc 으로 라이프스타일·칸별 권장 물량(계산식)을 화면에 넘긴다. plan_top.cells 가 없으면 라이프스타일 단위만."""
    import importlib.util as ilu
    sp_ = ilu.spec_from_file_location("scale_mod", ROOT / "scripts" / "scale.py"); sm = ilu.module_from_spec(sp_); sp_.loader.exec_module(sm)
    sc = (pack.get("internal") or {}).get("scale")
    pt = an.get("plan_top") or {}
    if not sc or not pt or not (sc.get("category") or {}).get("plan"):
        return None
    LS = pt.get("lifestyles") or []
    mt = {x.get("value"): x.get("models_to") or 0 for x in LS}
    rm = {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}
    base = sm.alloc(sc, mt, rm, pt.get("cells"))
    dec = {}
    if pt.get("cells"):
        for d in an.get("decisions") or []:
            for od in d.get("options_detail") or []:
                ov = od.get("cells")
                if not ov:
                    continue
                cells = [dict(c) for c in pt["cells"]]
                for o in ov:
                    hit = [c for c in cells if c.get("lifestyle") == o.get("lifestyle") and c.get("fit") == o.get("fit")]
                    if hit:
                        hit[0].update(o)
                    else:
                        cells.append(dict(o))
                mt2 = dict(mt)
                for v in {c.get("lifestyle") for c in cells}:
                    mt2[v] = sum(c.get("models_to") or 0 for c in cells if c.get("lifestyle") == v)
                rm2 = {}
                for v in mt2:
                    cs = [c for c in cells if c.get("lifestyle") == v]
                    rm2[v] = {r: (sum(((c.get("regions") or {}).get(r) or 0) for c in cs) if any(c.get("regions") for c in cs) else (rm.get(v) or {}).get(r)) for r in ("KOR", "CHN")}
                p = (sm.alloc(sc, mt2, rm2, cells).get("_plan") or {})
                dec.setdefault(d.get("id"), {})[od.get("label")] = {k: p.get(k) for k in ("KOR", "CHN", "ETC", "total")}
    # '기준 발주 유지·그대로' 선택지: 칸이 지정되지 않았으면 — 이름의 수량이 어느 칸의 기준 발주와 같으면 그 칸만 기준 발주로 되돌린 계산,
    # 수량이 없으면 카테고리 전체 기준 발주(scale.category.base_order). 그 밖에는 화면에 '계산식 물량 없음'.
    bp = (base or {}).get("_plan") or {}
    bo = ((sc.get("category") or {}).get("base_order") or {})
    for d in an.get("decisions") or []:
        for o in d.get("options") or []:
            o = str(o)
            if o in (dec.get(d.get("id")) or {}) or o == d.get("recommend") or not re.search(r"발주\s*(유지|그대로)|발주대로", o) or re.search(r"계산", o):
                continue
            nums = [float(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+|\d{4,}", o)]
            regs = [r for r, w in (("KOR", "한국"), ("CHN", "중국")) if w in o] or ["KOR", "CHN"]
            got = None
            if nums and bp:
                for v, lo in base.items():
                    if v.startswith("_") or not isinstance(lo, dict):
                        continue
                    for fit, cc in (lo.get("cells") or {}).items():
                        for r in regs:
                            k = ((cc.get("calc") or {}).get(r) or {})
                            if k.get("ord27") is not None and any(abs(k["ord27"] - x) <= 1 for x in nums) and cc.get(r) is not None:
                                got = (r, cc[r], k["ord27"])
                if got:
                    r, was, now = got
                    e = {k: bp.get(k) for k in ("KOR", "CHN", "ETC", "total")}
                    e[r] = (e.get(r) or 0) - was + now
                    kc_old = (bp.get("KOR") or 0) + (bp.get("CHN") or 0)
                    kc_new = (e.get("KOR") or 0) + (e.get("CHN") or 0)
                    eb = ((sc.get("category") or {}).get("etc") or {}).get("vol_base") or 0
                    if bp.get("ETC") and kc_old and abs((bp.get("ETC") or 0) - eb) > 1:   # 동남아 등이 한국+중국 비율로 늘어난 경우만 같은 비율로
                        e["ETC"] = round(bp["ETC"] * kc_new / kc_old)
                    e["total"] = (e.get("KOR") or 0) + (e.get("CHN") or 0) + (e.get("ETC") or 0)
                    e["keep"] = "cell"
                    dec.setdefault(d.get("id"), {})[o] = e
            elif not nums and bo.get("ready") and bo.get("total"):
                dec.setdefault(d.get("id"), {})[o] = {"KOR": bo.get("KOR"), "CHN": bo.get("CHN"), "ETC": bo.get("ETC"), "total": bo.get("total"), "keep": "all"}
    # 12/6 DR 독립 검토: 선택지 cells 에서 빠지는 칸을 모델 0 으로 적지 않으면 계산식 물량이 문장(effect)과 달라진다.
    # effect 의 '중국/한국/전체 … n pcs'가 계산식의 그 값과 ±1% 넘게 다르면 기록 → check_page 가 ✗
    issues = []
    for d in an.get("decisions") or []:
        for od in d.get("options_detail") or []:
            e = (dec.get(d.get("id")) or {}).get(od.get("label")) or {}
            tot, eff = e.get("total"), str(od.get("effect") or "")
            if not tot or not eff:
                continue
            want = {}   # 엄격한 꼴만: '중국/한국/전체 (계산식) 물량(은/이/는) n pcs' — 칸 단위·증감 숫자는 보지 않는다
            for mm in re.finditer(r"(중국|한국|전체)\s*(?:계산식\s*)?물량(?:은|이|는)?\s*(?:약\s*)?(\d{1,3}(?:,\d{3})+|\d{4,})\s*(?:pcs|장)(?!\s*(?:→|줄|늘|적|많|차이|빠))", eff):
                if re.search(r"칸\s*$|이 칸", eff[max(0, mm.start() - 6):mm.start()]):
                    continue
                if re.match(r"(?:(?!, |다\.).){0,45}?(늘어|줄어|늘고|줄고|늘린|줄인|많아|적어)", eff[mm.end():mm.end() + 50]):
                    continue   # 증감량(…장 늘어난다)
                want.setdefault({"중국": "CHN", "한국": "KOR", "전체": "total"}[mm.group(1)], []).append(float(mm.group(2).replace(",", "")))
            for key, xs in want.items():
                got = e.get(key)
                if got and not any(abs(x - got) <= max(2, got * 0.01) for x in xs):
                    issues.append({"decision": d.get("id"), "option": od.get("label"), "effect": eff[:120], "calc_total": got, "key": key})
    try:
        f = ROOT / "review/_decision_check.json"
        allc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        allc[(pack.get("meta") or {}).get("stem") or an.get("stem") or an.get("item") or "?"] = issues
        f.write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    return dict(life=base, cells_to=pt.get("cells"), dec=dec)


def _common_axes(pack):
    """12/6: 스커트·원피스처럼 RAW 기장이 Mini·Midi·Micro 인 아이템은 상의 기장 묶음(크롭~롱)에 안 맞아
    Mini 가 빠지고 Long 만 남아 '롱 100%'로 보인다 → 기장 비교 행의 MLB 칸을 비우고 note 로 이유를 남긴다(외부 칸은 유지)."""
    ax = list(pack.get("common_axes") or [])
    vals = {str(r.get("value") or "").strip().lower() for a in (pack["internal"].get("axes") or []) if a.get("key") == "LENGTH_NM" for r in a.get("rows") or []}
    if vals & {"mini", "midi", "micro", "maxi"}:
        ax = [dict(a, mlb_26f_sale={}, mlb_26f_models={}, mlb_26f_st={}, mlb_27f_models={},
                   note=(a.get("note") or "") + " · MLB 칸 비움: RAW 기장(Mini·Midi·Long)이 상의 기장 묶음과 달라 Mini 가 빠지고 Long 만 남는다 — MLB 기장은 본문 라벨 표 기준")
              if a.get("axis") == "기장" else a for a in ax]
    return ax


def fit_glossary(pack, an):
    """R18: 페이지 상품의 핏 코드(FIT_INFO1)가 plan/fit_guide.json 에 있으면 용어 사전(glossary)에 공식몰 뜻을 더한다(이미 있는 값은 그대로)."""
    f = ROOT / "plan/fit_guide.json"
    if not f.exists():
        return an
    G = json.loads(f.read_text(encoding="utf-8")).get("ballcap") or {}
    st = (pack.get("internal") or {}).get("styles") or {}
    fits = {((s.get("labels") or {}).get("FIT_INFO1")) for k in ("cy_all", "ny_all") for s in st.get(k) or []}
    have = {(g.get("axis"), g.get("value")) for g in an.get("glossary") or []}
    bar = lambda n: "●" * n + "○" * (4 - n)
    add = [dict(axis="볼캡 핏", value=k, ko=v["name"] + f"({v['type']})",
                means=f"{v['means']} — 깊이 {bar(v['depth'])} · 챙 너비 {bar(v['brim_width'])} · 챙 길이 {bar(v['brim_length'])} (MLB 공식몰 핏 가이드)")
           for k, v in G.items() if k in fits and ("볼캡 핏", k) not in have]
    if add:
        an = dict(an)
        an["glossary"] = (an.get("glossary") or []) + add
    return an


def core_fill(pack, an):
    """core 모드(analysis["mode"]=="core"): pack 에서 바로 알 수 있는 plan_top 필드(모델 수·기준·이동)를 코드가 채운다. 이미 적힌 값은 건드리지 않는다.
    분석가가 쓰는 필드(물량·이유·인사이트·결정 …)는 채우지 않는다. 원본 analysis 는 바꾸지 않고 사본을 돌려준다."""
    import copy
    if (an or {}).get("mode") != "core":
        return an
    a = copy.deepcopy(an)
    sc = (pack.get("internal") or {}).get("scale") or {}
    pt = a.get("plan_top")
    if not sc or not isinstance(pt, dict):
        return a
    cat = sc.get("category") or {}
    ca = pt.setdefault("category", {})
    LS = pt.get("lifestyles") or []
    MV = lambda v: "키운다" if v >= 5 else ("줄인다" if v <= -5 else "유지")
    def sd(o, k, v):
        if o.get(k) is None and v is not None:
            o[k] = v
    sd(ca, "models_from", cat.get("styles_cy"))
    sd(ca, "models_base", cat.get("styles_base"))
    if LS:
        sd(ca, "models_to", sum(x.get("models_to") or 0 for x in LS))
    sd(ca, "volume_from", cat.get("stor_cy"))
    sd(ca, "volume_base", cat.get("vol_base"))
    mb, mt = ca.get("models_base"), ca.get("models_to")
    if mb and mt is not None:
        pct = (mt / mb - 1) * 100
        sd(ca, "models_pct", round(pct, 1)); sd(ca, "models_vs_base", mt - mb); sd(ca, "move", MV(pct))
    for rg in ("KOR", "CHN"):
        r = ca.setdefault("regions", {}).setdefault(rg, {})
        sd(r, "models_base", ((cat.get("regions") or {}).get(rg) or {}).get("models_base"))
        ms = [((x.get("regions") or {}).get(rg) or {}).get("models_to") for x in LS]
        if ms and all(m is not None for m in ms):
            sd(r, "models_to", sum(ms))
    SX = {x["value"]: x for x in sc.get("lifestyles") or []}
    al = None
    try:
        import importlib.util as ilu
        sp_ = ilu.spec_from_file_location("scale_mod", ROOT / "scripts" / "scale.py"); sm = ilu.module_from_spec(sp_); sp_.loader.exec_module(sm)
        if pt.get("cells") and (cat.get("plan")):
            al = sm.alloc(sc, {x.get("value"): x.get("models_to") or 0 for x in LS},
                          {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}, pt["cells"])
    except Exception:  # noqa: BLE001
        al = None
    for x in LS:
        sx = SX.get(x.get("value")) or {}
        sd(x, "models_from", sx.get("styles_cy")); sd(x, "models_base", sx.get("styles_base")); sd(x, "share_from", sx.get("vol_base_share"))
        if x.get("models_base") and x.get("models_to") is not None:
            sd(x, "move", MV((x["models_to"] / x["models_base"] - 1) * 100))
        elif x.get("models_to") and not x.get("models_base"):
            sd(x, "move", "키운다")
        if al and (al.get(x.get("value")) or {}).get("share_kc") is not None:
            sd(x, "share_to", al[x["value"]]["share_kc"])
    if pt.get("core") and not pt.get("hero"):   # core: 주력 품번 목록 → hero 카드
        lab = {s["part_cd"]: (s.get("labels") or {}) for s in (pack.get("internal") or {}).get("styles", {}).get("cy_all", []) + (pack.get("internal") or {}).get("styles", {}).get("ny_all", [])}
        pt["hero"] = [dict(h) if isinstance(h, dict) else {"part_cd": h} for h in pt["core"]]
        for h in pt["hero"]:
            if not h.get("lifestyle"):
                v = (lab.get(h.get("part_cd")) or {}).get("lifestyle")
                if v and v != "TBA":
                    h["lifestyle"] = v
    return a


def slim(pack, item):
    st = pack["internal"]["styles"]
    imgs = {s["part_cd"]: {"img": s.get("img"), "nm": s.get("prdt_nm"), "st": s.get("st"), "sale": s.get("sale"), "stor": s.get("stor"),
                           "wk": s.get("wk"), "kst": s.get("kor_st"), "cst": s.get("chn_st"), "csh": s.get("chn_sale_share"),
                           "tp": s.get("tag_price"), "tpc": s.get("tag_price_chn"), "nc": s.get("n_colors"), "fab": s.get("fabric")} for s in st["cy_all"]}
    for s in st["ny_all"]:
        imgs.setdefault(s["part_cd"], {"img": s.get("img"), "nm": s.get("prdt_nm"), "ny": True, "tp": s.get("tag_price"),
                                       "sim": (s.get("similar_ref") or {}).get("part_cd") if isinstance(s.get("similar_ref"), dict) else s.get("similar_ref"),
                                       "simi": s.get("similar_ref") if isinstance(s.get("similar_ref"), dict) else None, "ok": s.get("ord_kor"), "oc": s.get("ord_chn"), "fab": s.get("fabric"), "tpc": s.get("tag_price_chn"), "nc": s.get("n_colors")})
    ny_labels = {s["part_cd"]: s.get("labels") or {} for s in st["ny_all"]}
    cy_labels = {s["part_cd"]: s.get("labels") or {} for s in st["cy_all"]}
    for pc_, v_ in imgs.items():   # RAW 유사 스타일이 라이프스타일·핏이 다른 품번이면 '참고(라벨 다름)'로만 보인다
        if v_.get("ny") and v_.get("sim") and v_["sim"] in cy_labels:
            a_, b_ = ny_labels.get(pc_) or {}, cy_labels[v_["sim"]]
            if any(a_.get(k) and b_.get(k) and "TBA" not in (a_.get(k), b_.get(k)) and a_.get(k) != b_.get(k) for k in ("lifestyle", "FIT_INFO1")):
                v_["simx"] = True
    lab_keys = set()
    for v in ny_labels.values():
        lab_keys |= set(v)
    mx_dims = [[a["key"], a["name"], a.get("eta2_cy") or 0] for a in pack["internal"]["axes"] if a["key"] in lab_keys]
    m = pack["market"]["musinsa"]
    c = pack["market"]["competitors"]
    return dict(
        naver=[x.get("kwd") for x in (pack.get("naver_kwd") or {}).get("top", [])],
        meta={**pack["meta"], "limits": [re.sub(rf"(?<![A-Za-z0-9]){re.escape(item)}(?![A-Za-z0-9])", ACC_TYPE1[_pstem(pack, item)], str(x)) for x in pack["meta"].get("limits") or []]} if _pstem(pack, item) in ACC_TYPE1 else pack["meta"], summary=pack["internal"]["summary"], avg=pack["internal"]["avg"], axes=pack["internal"]["axes"],
        color=pack["internal"]["color"], common=_common_axes(pack), styles=imgs,
        cwwk=(pack.get("china_weekly") or {}).get("week"), cwvoc={k: [f"{x.get('label','')}({x.get('brief','')})" for x in (((pack.get("china_weekly") or {}).get("voc") or {}).get("overview") or {}).get(k) or []] for k in ("pos", "neg")},
        ny_codes=[s["part_cd"] for s in st["ny_all"]], ny_labels=ny_labels, cy_labels=cy_labels, mx_dims=mx_dims,
        top=st["top_st"][:8], bottom=st["bottom_st"][:8], best=st["best_qty"][:8], ny_n=len(st["ny_all"]),
        musinsa=dict(period=m["period"], weeks=m["weeks"], goods=m["goods"], mlb_n=m.get("mlb_in_ranking") or 0, mlb_pct=m.get("mlb_share_pct") or 0, brands=m["brands"][:12], top=m["top_goods"][:18],
                     cat=m["category_share"], price_q=m["price_q"], reviews=(m.get("reviews") or {}).get("themes")),
        sns=dict(period=pack["sns"]["period"], posts=pack["sns"]["posts"], season_posts=pack["sns"]["season_posts"], top=pack["sns"]["top_posts"][:12],
                 diverse=sns_diverse(pack, stem=item)),
        comp=dict(products=c["products"], brands=[{k: b[k] for k in ("brand", "lifestyle", "products", "median_krw", "samples")} for b in c["brands"][:14]]),
        voc=(pack.get("voc_chn") or {}).get("dimensions"), strategy=pack.get("strategy"), web=web_sources(item),
        region_compare=pack["internal"].get("region_compare"), region_top=pack["internal"].get("region_top"), scale=pack["internal"].get("scale"),
        acc_sections={k: {**v, "type1": sub_type1(k)} for k, v in ((pack.get("acc") or {}).get("sections") or {}).items()} or None,   # 12/6 묶은 하위 카테고리 절 · 12/7 TYPE1 표기
        change_decomp=pack["internal"].get("change_decomp"), recent_weeks=pack["internal"].get("recent_weeks"),
        cards=(pack.get("style_cards") or {}).get("cards") or {}, cards_src=(pack.get("style_cards") or {}).get("source"),
        dna_sec={c["key"]: c["name"] for c in ((pack.get("brand_dna") or {}).get("sections") or [])},
        brand_region={k: v for k, v in (pack["internal"].get("brand_region") or {}).items() if k != "items"},
    )


ITEM_EN = {"SWT": ("INNER", "Sweater Pullover · Knit Cardigan"), "DJ": ("OUTER", "Down Jumper"), "DV": ("OUTER", "Down Vest"), "WJ": ("OUTER", "Windbreaker"), "JP": ("OUTER", "Jumper"),
           "TR": ("INNER", "Training Top"), "TS": ("INNER", "T-shirt"), "MT": ("INNER", "Sweatshirt"), "HD": ("INNER", "Hoodie"),
           "PT": ("BOTTOM", "Pants"), "DP": ("BOTTOM", "Denim Pants"), "WP": ("BOTTOM", "Woven Pants"), "UBC": ("HEADWEAR", "Unstructured Ball Cap"),
           "SM": ("BOTTOM", "Woven Shorts"), "SP": ("BOTTOM", "Shorts"), "PQ": ("INNER", "Polo Shirt"),
           "OP": ("INNER", "Dress"), "SK": ("BOTTOM", "Skirt"), "TO": ("INNER", "Top"), "DR": ("INNER", "Denim Shirt"),
           "WS": ("INNER", "Woven Shirts"), "DS": ("BOTTOM", "Denim Skirt"),
           "PD": ("OUTER", "Padded Jumper"), "FD": ("OUTER", "Fleece Jumper"), "DK": ("OUTER", "Denim Jacket"), "RS": ("INNER", "Short-sleeve Sweatshirt"),
           "SBC": ("HEADWEAR", "Structured Ball Cap"), "HAT": ("HEADWEAR", "Hat · Sun Cap · Mesh Cap · Beanie"), "BNE": ("HEADWEAR", "Beanie · Winter Cap"), "HOB": ("BAG", "Hobo Bag"),
           "CRB": ("BAG", "Cross Bag"), "TOB": ("BAG", "Tote Bag · Bucket Bag"), "BGX": ("BAG", "Bucket Bag · Backpack"), "SNK": ("SHOES", "Sneakers"), "LNR": ("SHOES", "Liner Shoes"),
           "RUN": ("SHOES", "Runner · Outdoor Shoes"), "CHK": ("SHOES", "Chunky Shoes"), "SMS": ("SHOES", "Summer Shoes"), "SOX": ("ACC_ETC", "Socks"), "POU": ("ACC_ETC", "Pouch"), "ETC": ("ACC_ETC", "ETC Accessories")}

PCS_JS = r"""<script>(function(){const RX=/(\d)\s?장(?=$|[^가-힣]|이|으로|을|은|의|과|와|에|씩|만|도|보다|까지|인|부터|가|뿐|대로|으로|이다|이며|이고|이면|쯤|가량|안팎|내외|정도|에서)/g,RX2=/(?<![가-힣])장수(?!선)/g,PJM={은:'는',을:'를',으로:'로',과:'와'};function PJ(s){return s.replace(/pcs()(으로|은|을|과)/g,(m,b,p)=>'pcs'+b+PJM[p]).replace(/pcs이(?=$|[^가-힣])/g,'pcs가')}function fix(root){const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const v=n.nodeValue;if(v.indexOf('장')<0&&v.indexOf('TBA')<0&&v.indexOf('pcs')<0)continue;const t=PJ(v.replace(/\(장\)/g,'(pcs)').replace(RX2,'pcs').replace(RX,'$1pcs')).replace(/\bTBA\b/g,'미입력');if(t!==v)n.nodeValue=t;}}
fix(document.body);new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1)fix(x);else if(x.nodeType===3&&x.parentNode)fix(x.parentNode)}))).observe(document.body,{childList:true,subtree:true});})();</script>"""  # 12/4 사용자: 장·장수 → pcs (화면 글 전체)

CSS = r"""
:root{--bg:#f5f5f7;--card:#fff;--ink:#1d1d1f;--ink2:#6e6e73;--line:#e5e5ea;--blue:#0071e3;--hero:#000;--heroInk:#f5f5f7;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--pos:#008a17;--neg:#d70015;--warn:#b25000;--chip:#f0f0f3}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0b0b0d;--card:#1c1c1e;--ink:#f5f5f7;--ink2:#a1a1a6;--line:#2c2c2e;--chip:#2c2c2e;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--pos:#30d158;--neg:#ff6961;--warn:#ffb340}}
:root[data-theme="dark"]{--bg:#0b0b0d;--card:#1c1c1e;--ink:#f5f5f7;--ink2:#a1a1a6;--line:#2c2c2e;--chip:#2c2c2e;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--pos:#30d158;--neg:#ff6961;--warn:#ffb340}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 "Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.nav{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:saturate(180%) blur(18px);border-bottom:1px solid var(--line)}
.nav .in{max-width:1180px;margin:auto;padding:10px 16px;display:flex;gap:6px;align-items:center;overflow-x:auto;scrollbar-width:none}
.nav b{margin-right:8px;white-space:nowrap}.nav a.t{white-space:nowrap;padding:5px 11px;border-radius:99px;color:var(--ink2);font-size:13px}
.nav a.t{font-size:14px;padding:6px 14px}.nav a.t:hover{background:var(--chip);color:var(--ink);text-decoration:none}.nav a.t.on{background:var(--ink);color:var(--bg);text-decoration:none}.nav .sp{flex:1}
.hero{background:radial-gradient(1200px 500px at 70% -10%,#0a3d91 0,transparent 60%),radial-gradient(900px 400px at 0% 120%,#3a1c71 0,transparent 55%),var(--hero);color:var(--heroInk)}
.hero .in{max-width:1180px;margin:auto;padding:56px 16px 40px}
.eyebrow{font-size:13px;letter-spacing:.08em;color:#a1a1a6;text-transform:uppercase}
.hl2{display:grid;gap:14px;margin:14px 0 22px;max-width:1080px}.hl2 .r{display:grid;grid-template-columns:92px 1fr;gap:12px;align-items:start}.hl2 .tg{font-size:12.5px;font-weight:600;padding:5px 0;border-radius:99px;text-align:center;background:rgba(255,255,255,.14);color:#fff;margin-top:6px}.why-box{display:grid;gap:8px}.why-box .w{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:14px;padding:10px 14px}.why-box .f{font-size:13px;color:#a1a1a6}.why-box .rs{font-size:16.5px;color:#fff;font-weight:600;margin:2px 0 4px;line-height:1.45}.why-box summary{cursor:pointer;font-size:13px;color:#8ec5ff;list-style:none}.why-box summary::before{content:'▸ '}.why-box details[open] summary::before{content:'▾ '}.why-box ul{margin:6px 0 0;padding-left:18px;font-size:13.5px;color:#d2d2d7;line-height:1.55}
.hl2 h1{margin:0!important;font-size:clamp(20px,2.5vw,28px)!important;font-weight:600!important;color:#d2d2d7}.hl2 .ans .tg{background:#0a84ff}.hl2 .a{font-size:clamp(25px,3.5vw,40px);line-height:1.18;font-weight:700;letter-spacing:-.02em;color:#fff}body:not([data-tab="t1"]) .hl2 .ans,body:not([data-tab="t1"]) #whyR{display:none!important}@media(max-width:640px){.hl2 .r{grid-template-columns:1fr;gap:6px}.hl2 .tg{width:92px}}
.hero h1{font-size:clamp(24px,3.4vw,38px);line-height:1.15;margin:10px 0 14px;font-weight:700;letter-spacing:-.02em;
background:linear-gradient(90deg,#fff,#9ccaff);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p.sub{color:#c7c7cc;margin:0 0 26px;max-width:860px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.kpi{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:16px}
.kpi .l{font-size:12.5px;color:#a1a1a6}.kpi .v{font-size:28px;font-weight:700;letter-spacing:-.02em;margin:2px 0}
.kpi .s{font-size:12.5px;color:#c7c7cc}.kpi.neg .v{color:#ff8a80}.kpi.pos .v{color:#7ee2a0}
main{max-width:1180px;margin:auto;padding:8px 16px 80px}
section{margin-top:44px}h2{font-size:26px;letter-spacing:-.02em;margin:0 0 6px}h2 small{font-size:14px;color:var(--ink2);font-weight:500;margin-left:8px}
.lead{color:var(--ink2);margin:0 0 18px}
h3{font-size:17px;margin:22px 0 10px}
.grid{display:grid;gap:14px}.g2{grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}.g3{grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.card{background:var(--card);border-radius:22px;padding:20px;box-shadow:0 1px 2px rgba(0,0,0,.04);border:1px solid var(--line);min-width:0;overflow-wrap:anywhere}
.chip{display:inline-block;font-size:12px;padding:2px 9px;border-radius:99px;background:var(--chip);color:var(--ink2);margin-right:4px;white-space:nowrap}
.chip.a-확대,.chip.a-신규{background:#e3f2ff;color:#0058b0}.chip.a-축소{background:#ffe9e6;color:#b42318}.chip.a-점검{background:#fff4e0;color:#8a4b00}.chip.a-유지{background:var(--chip)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .chip.a-확대,:root:not([data-theme="light"]) .chip.a-신규{background:#0a3460;color:#9ccaff}:root:not([data-theme="light"]) .chip.a-축소{background:#4a1612;color:#ffb4a9}:root:not([data-theme="light"]) .chip.a-점검{background:#4a3000;color:#ffd08a}}
.chip.st-강{background:var(--blue);color:#fff}.chip.st-중{background:#8e8e93;color:#fff}.chip.st-약{background:transparent;border:1px solid var(--line)}
.chip.sv-상{background:#d70015;color:#fff}.chip.sv-중{background:#b25000;color:#fff}.chip.sv-하{background:var(--chip)}
.sum li{margin:0 0 12px;font-size:16px}.sum{padding-left:20px;margin:0}
.ev{margin-top:10px}.ev summary{cursor:pointer;font-size:12.5px;color:var(--ink2);list-style:none}.ev summary::before{content:"근거 ▸ "}.ev[open] summary::before{content:"근거 ▾ "}
.ev ul{margin:6px 0 0;padding-left:18px;font-size:12.5px;color:var(--ink2)}.ev code{font-size:11.5px;background:var(--chip);padding:1px 5px;border-radius:5px}
.plan{display:flex;flex-direction:column;gap:10px}.plan .tg{font-weight:700;font-size:16.5px;line-height:1.35}
.mbar{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--ink2)}.mbar .tr{flex:1;height:10px;background:var(--chip);border-radius:99px;position:relative;overflow:hidden}
.mbar .now{position:absolute;left:0;top:0;bottom:0;background:#8e8e93;border-radius:99px}.mbar .reco{position:absolute;left:0;top:0;bottom:0;border-radius:99px;background:var(--blue);opacity:.85}
.thumbs{display:flex;flex-wrap:wrap;gap:10px 8px}.thumbs figure{margin:0;flex:0 0 96px;width:96px;font-size:11.5px;color:var(--ink2)}
.thumbs img{width:96px;height:96px;object-fit:contain;border-radius:12px;background:#fff;border:1px solid var(--line);display:block}
.thumbs figcaption{line-height:1.3;margin-top:4px}.thumbs figcaption span,.thumbs figcaption:not(:has(span)){overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.thumbs figcaption i{display:block;font-style:normal;font-size:10.5px;opacity:.75}
.thumbs.lg figure{flex-basis:128px;width:128px;font-size:12px}.thumbs.lg img{width:128px;height:128px}
.thumbs details{flex:0 0 100%}.thumbs details summary,.more>summary{cursor:pointer;font-size:13px;color:var(--blue);list-style:none;padding:4px 0}
.thumbs details .thumbs{margin-top:8px}
.more{border-top:1px solid var(--line);padding-top:8px;margin-top:4px}.more>summary::before{content:"▸ "}.more[open]>summary::before{content:"▾ "}
.more .blk{margin:10px 0}.more .blk b{display:block;font-size:12.5px;color:var(--ink2);font-weight:600;margin-bottom:2px}
.chg{display:inline-flex;gap:6px;align-items:center;font-size:13px;font-weight:700;padding:3px 10px;border-radius:99px;background:var(--chip);color:var(--ink2);white-space:nowrap}
.chg .o{color:var(--neg)}.chg .i{color:var(--blue)}
.pname{font-weight:700;font-size:19px;line-height:1.3;letter-spacing:-.01em}.plain{font-size:16px;line-height:1.6}
.lbl{font-size:12px;color:var(--ink2)}
.tab{display:none}.tab.on{display:block}
.vd3{display:grid;gap:12px;margin:0 0 26px;max-width:1080px}.vd3 div{display:grid;grid-template-columns:92px 1fr;gap:12px;align-items:baseline;font-size:16.5px;line-height:1.5;color:#e8e8ed}
.vd3 strong{font-size:19px;line-height:1.4;color:#fff;display:block}.vd3 em{display:block;font-style:normal;font-size:14px;color:#a1a1a6;margin-top:6px}.vd3 .lg{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:7px;font-size:14.5px;color:#d2d2d7}.vd3 .lg .src{margin-right:8px}
.vd3 .dirh{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:14px 16px 14px 0}
.lg2{list-style:none;margin:6px 0 0;padding:0;display:grid;gap:10px}.lg2 li{display:grid;grid-template-columns:96px 1fr;gap:10px;align-items:start}
.vd3 b{font-size:12.5px;font-weight:600;padding:3px 0;border-radius:99px;text-align:center;background:rgba(255,255,255,.14);color:#fff}
.act{display:flex;align-items:baseline;gap:12px;margin:0 0 4px}.act .no{font-size:13px;font-weight:700;color:var(--bg);background:var(--ink);border-radius:99px;padding:3px 11px;white-space:nowrap}
.step2{position:sticky;top:47px;z-index:15;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(14px);margin:0 -16px;padding:8px 16px;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid var(--line)}
.step2 a{white-space:nowrap;padding:5px 12px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:13px}
.src{display:inline-block;font-size:12px;font-weight:700;padding:2px 10px;border-radius:99px;margin-right:6px;color:#fff;background:#6e6e73}
.src.s-자사,.src.s-지역,.src.s-라벨{background:#257de0}.src.s-한국{background:#00866b}.src.s-중국{background:#b25000}.src.s-경쟁사{background:#c2410c}.src.s-SNS{background:#c0307a}.src.s-VOC{background:#6b4fd8}.src.s-전략{background:#3a3a3c}
.pt{display:flex;flex-direction:column;gap:10px}.pt .tt{font-weight:700;font-size:18px;line-height:1.35}
.nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:8px}.nums .v{font-size:20px}.nums>div{background:var(--chip);border-radius:14px;padding:9px 12px}
.nums .l{font-size:12px;color:var(--ink2)}.nums .v{font-size:22px;font-weight:700;letter-spacing:-.02em;line-height:1.2}.nums .c{font-size:12px;color:var(--ink2)}
.ins{margin:0;display:grid;grid-template-columns:44px 1fr;gap:8px 14px;font-size:14.5px}.ins dt{font-size:12.5px;color:var(--ink2);font-weight:600;padding-top:2px}.ins dd{margin:0}.ins dd.cc{font-weight:700;font-size:15.5px}
.conf{font-size:12px;padding:2px 9px;border-radius:99px;border:1px solid var(--line);color:var(--ink2);white-space:nowrap}.conf.c-높음{background:var(--blue);color:#fff;border-color:var(--blue)}.conf.c-중간{background:#8e8e93;color:#fff;border-color:#8e8e93}
.sup{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin-top:4px}.sup>div{border-radius:14px;padding:10px;font-size:12.5px;line-height:1.45;background:var(--chip);min-width:0}
.sup .h{font-weight:700;font-size:12.5px;display:flex;justify-content:space-between;gap:4px;margin-bottom:4px}
.sup .g-같은{background:color-mix(in srgb,var(--pos) 13%,var(--card));border:1px solid color-mix(in srgb,var(--pos) 45%,transparent)}.sup .g-반대{background:color-mix(in srgb,var(--neg) 11%,var(--card));border:1px solid color-mix(in srgb,var(--neg) 45%,transparent)}
.sup .g-엇갈림{background:color-mix(in srgb,var(--warn) 13%,var(--card));border:1px solid color-mix(in srgb,var(--warn) 45%,transparent)}.sup .g-자료{color:var(--ink2);opacity:.75}
.sg{font-size:11.5px;font-weight:700;white-space:nowrap}.sg.g-같은{color:var(--pos)}.sg.g-반대{color:var(--neg)}.sg.g-엇갈림{color:var(--warn)}.sg.g-자료{color:var(--ink2)}
@media(max-width:1000px){.sup{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:600px){.sup{grid-template-columns:repeat(2,minmax(0,1fr))}}
.dov td,.dov th{text-align:center;white-space:nowrap}.dov td:first-child,.dov th:first-child{text-align:left;white-space:normal}
.role{display:inline-block;font-size:12px;font-weight:700;padding:2px 10px;border-radius:99px;color:#fff;margin-right:6px}.role.r-핵심{background:#1d1d1f}.role.r-성장{background:var(--blue)}.role.r-시험{background:#b25000}.role.r-정리{background:#d70015}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .role.r-핵심{background:#636366}}
.pf{display:grid;grid-template-columns:minmax(0,1.1fr) 150px minmax(0,2fr);gap:8px 18px;padding:14px 0;border-top:1px solid var(--line);align-items:start}.pf:first-of-type{border-top:0}
.pf .cnt{font-size:20px;font-weight:700;white-space:nowrap}.pfbar{display:flex;height:34px;border-radius:12px;overflow:hidden;margin:8px 0 4px}.pfbar div{display:grid;place-items:center;color:#fff;font-size:12.5px;font-weight:700;min-width:28px}
@media(max-width:800px){.pf{grid-template-columns:1fr}}
.kad{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.kad span{font-size:12.5px;padding:3px 10px;border-radius:99px;background:var(--chip)}.kad span.k{border:1px solid var(--line)}.kad span.a{background:#e3f2ff;color:#0058b0}.kad span.d{background:#ffe9e6;color:#b42318}
.scn{border-top:4px solid var(--line)}.scn.rec{border-top-color:var(--blue)}
body:not([data-tab="t1"]) .hero .kpis,body:not([data-tab="t1"]) .hero .vd,body:not([data-tab="t1"]) .hero .eyebrow{display:none}body:not([data-tab="t1"]) .hero .in{padding:22px 16px 16px}body:not([data-tab="t1"]) .hero h1{font-size:22px;margin:12px 0 4px}
.vd{display:grid;gap:10px;margin:0 0 26px;max-width:980px}.vd div{display:grid;grid-template-columns:64px 1fr;gap:12px;align-items:baseline;font-size:16.5px;line-height:1.55;color:#e8e8ed}
.vd b{font-size:12.5px;font-weight:600;padding:3px 0;border-radius:99px;text-align:center;background:rgba(255,255,255,.14);color:#fff}.vd .w b{background:rgba(255,138,128,.25);color:#ffb4a9}
.evt{margin-top:8px}.evt>summary{cursor:pointer;font-size:13px;color:var(--blue);list-style:none}.evt>summary::before{content:"▸ "}.evt[open]>summary::before{content:"▾ "}
.evt table,.axt{font-size:12.5px;margin-top:6px}.evt td,.evt th,.axt td,.axt th{white-space:normal;padding:6px 8px;vertical-align:top}
.evt td:nth-child(1){white-space:nowrap;color:var(--ink2);text-align:left}.evt td:nth-child(2){text-align:left}.evt td:nth-child(3){font-weight:700;text-align:right;white-space:nowrap}
.axt th{white-space:nowrap}.axt td{white-space:nowrap}.axt td.p{color:var(--pos);font-weight:700}.axt td.n{color:var(--neg);font-weight:700}.axt td:first-child{white-space:normal}
.plan2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:10px 28px}.plan2 h4{margin:14px 0 4px;font-size:13px;color:var(--ink2);font-weight:600}.plan2 h4:first-child{margin-top:0}
@media(max-width:900px){.plan2{grid-template-columns:1fr}}
.sum2{display:grid;gap:0;margin:0;padding:0;list-style:none;counter-reset:s}.sum2 li{counter-increment:s;display:grid;grid-template-columns:30px 1fr;gap:10px;padding:14px 0;border-top:1px solid var(--line);font-size:16px}
.sum2 li:first-child{border-top:0;padding-top:0}.sum2 li::before{content:counter(s);width:26px;height:26px;border-radius:99px;background:var(--ink);color:var(--bg);font-size:13px;font-weight:700;display:grid;place-items:center;margin-top:1px}
.mxc{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-bottom:12px;font-size:13px}.mxc select{font:inherit;padding:5px 8px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:99px;overflow:hidden}.seg button{font:inherit;font-size:13px;padding:6px 14px;border:0;background:var(--card);color:var(--ink2);cursor:pointer}.seg button.on{background:var(--ink);color:var(--bg)}
.mxpair{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px;margin-bottom:16px}
.mxn{font-size:13px}.mxn th,.mxn td{text-align:center;padding:7px 8px;white-space:nowrap}.mxn th:first-child,.mxn td:first-child{text-align:left;white-space:normal}.mxn td b{font-size:15px}
.mxn .d{font-size:11.5px;font-weight:700;margin-left:3px}.mxn .d.o{color:var(--neg)}.mxn .d.i{color:var(--blue)}.mxn .tot{color:var(--ink2);font-weight:600}
.mxt{border-collapse:separate;border-spacing:0;font-size:12px;width:100%;table-layout:fixed}.mxw{height:calc(100vh - 170px);min-height:480px;overflow:auto}.mxfull{position:fixed!important;inset:0;z-index:45;border-radius:0!important;overflow:hidden}.mxfull .mxw{height:calc(100vh - 110px)}.mxt th,.mxt td{border-bottom:1px solid var(--line);border-right:1px solid var(--line);padding:5px;vertical-align:top;text-align:left;white-space:normal}
.mxt thead th{position:sticky;top:0;background:var(--card);z-index:2}.mxt th.rh{width:124px;background:var(--card);position:sticky;left:0;z-index:1}
.mxt .ax{font-weight:700;font-size:13.5px;color:var(--ink)}.mxt .cn{color:var(--ink2);font-weight:500;font-size:12px}.mxt .ix{font-size:11.5px;font-weight:600}.mxt .ix.p{color:var(--pos)}.mxt .ix.n{color:var(--neg)}.mxt .ix.z{color:var(--ink2)}
.mxt .ch{font-size:12px;color:var(--ink2);margin-bottom:6px;font-weight:600}.mxi{display:flex;flex-wrap:wrap;gap:6px}
.mxi{gap:4px!important}.mi{position:relative;width:var(--mi,56px)}.mi img{width:var(--mi,56px);height:var(--mi,56px);object-fit:contain;background:#fff;border:1px solid var(--line);border-radius:9px;display:block}
.mi span{position:absolute;left:2px;top:2px;font-size:9px;font-weight:700;padding:1px 5px;border-radius:99px;color:#fff}
.mi.out img{border:2px solid var(--neg);opacity:.38;filter:grayscale(1)}.mi.out span{background:var(--neg)}.mi.out::after{content:"";position:absolute;left:8px;right:8px;top:39px;height:2px;background:var(--neg);transform:rotate(-45deg)}
.mi.new img{border:2px dashed var(--blue)}.mi.new span{background:var(--blue);white-space:nowrap;top:auto;bottom:2px;font-size:8px;padding:0 4px;line-height:13px;max-width:calc(100% - 4px);overflow:hidden}.mi.mod img{border:2px solid var(--warn)}.mi.mod span{background:var(--warn)}
.mxlg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--ink2);margin:0 0 10px}.mxlg i{display:inline-block;width:12px;height:12px;border-radius:4px;vertical-align:-2px;margin-right:5px}
.big{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 18px;margin-bottom:6px}.big .n{font-size:40px;font-weight:700;letter-spacing:-.03em;line-height:1.1}.big .n small{font-size:15px;color:var(--ink2);font-weight:500;margin-left:4px}.big .ar{font-size:28px;color:var(--ink2)}
.step{display:grid;grid-template-columns:230px 1fr;gap:8px 20px;padding:16px 0;border-top:1px solid var(--line)}
.step .t{font-weight:700;font-size:15.5px;line-height:1.35}.step .d{font-size:22px;font-weight:700;margin-top:4px}
.addbox{border:1px dashed var(--blue);border-radius:14px;padding:12px 14px;color:var(--ink);background:color-mix(in srgb,var(--blue) 6%,transparent)}
.rel{border-top:1px solid var(--line);padding:8px 0}.rel>summary{cursor:pointer;list-style:none;display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-weight:600}
.rel>summary::after{content:"펼치기 ▾";font-weight:400;font-size:12px;color:var(--blue);margin-left:auto}.rel[open]>summary::after{content:"접기 ▴"}
.rel .in2{padding:8px 0 4px}
.how{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:6px 22px;font-size:13px;color:var(--ink2)}.how b{color:var(--ink)}
.subnav{display:flex;flex-wrap:wrap;gap:6px;margin:18px 0 0}.subnav a{padding:5px 12px;border-radius:99px;background:var(--card);border:1px solid var(--line);color:var(--ink);font-size:13px}
@media(max-width:700px){.step{grid-template-columns:1fr}.big .n{font-size:30px}}
.dec{border-left:4px solid var(--blue)}.opts{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.opt{border:1px solid var(--line);border-radius:14px;padding:8px 12px;cursor:pointer;font-size:14px;background:var(--card);color:var(--ink)}
.opt.rec{border-color:var(--blue)}.opt.rec::after{content:" · 권고";color:var(--blue);font-size:12px}.opt.sel{background:var(--blue);color:#fff;border-color:var(--blue)}.opt.sel::after{color:#fff}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}th{color:var(--ink2);font-weight:600;font-size:12px}
/* LIGHT_HERO */
.hero{background:linear-gradient(180deg,#eef5ff 0,#f5f5f7 100%)!important;color:var(--ink)!important;border-bottom:1px solid var(--line)}
.eyebrow{color:var(--ink2)!important}.hl2 h1{color:var(--ink)!important}.hl2 .a{color:var(--ink)!important}.hl2 .tg{background:#e5e5ea!important;color:var(--ink)!important}.hl2 .ans .tg{background:var(--blue)!important;color:#fff!important}
#whyR .tg{background:#fff4e0!important;color:#8a4b00!important}
details.whyd>summary{cursor:pointer;font-size:13px;color:var(--blue,#2563eb);margin-top:4px}details.whyd .rs{margin-top:6px}
details.fold3{background:#fff;border-radius:18px;padding:14px 20px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.04)}details.fold3>summary{cursor:pointer;font-weight:700;font-size:15px}details.fold3 #decomp>.card,details.fold3 #eff>.card{box-shadow:none!important;padding:8px 0 0!important;margin-top:6px!important}
.t3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:14px}.t3 .tc{background:#fff;border-radius:16px;padding:14px 16px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.04)}
.t3 .h{display:flex;align-items:center;gap:8px;font-weight:700;font-size:14px}.t3 .v{font-size:26px;font-weight:700;margin:6px 0 2px}.t3 p{margin:0;font-size:13px;color:#5b5b66;line-height:1.55}.t3 .dot{width:10px;height:10px;border-radius:50%}
.g3{display:grid;gap:8px}.g3 .mxh{font-size:13px;color:#5b5b66;font-weight:600;text-align:center;padding:4px}.g3 .cl{border-radius:14px;padding:12px;border:1px solid #e6e6e2;cursor:pointer;min-height:92px}
.g3 .cl .n{font-size:22px;font-weight:700}.g3 .cl .n small{font-size:13px;color:#8d8d96;font-weight:500}.g3 .cl .sc{font-size:12.5px;color:#5b5b66;margin-top:4px;line-height:1.45}.g3 .cl.na{opacity:.55;cursor:default}
@media(max-width:820px){.t3{grid-template-columns:1fr}}
#mx .mxpair{display:none}
.why-box .w{background:#fff!important;border:1px solid var(--line)!important}.why-box .f{color:var(--ink2)!important}.why-box .rs{color:var(--ink)!important}.why-box ul{color:var(--ink)!important}.why-box summary{color:var(--blue)!important}
.rsplit span{background:#fff!important;border:1px solid var(--line)!important;color:var(--ink)!important}.rsplit b{color:var(--blue)!important}.aterms{color:var(--ink2)!important}.aterms b{color:var(--ink)!important}
.vd3 div{color:var(--ink)!important}.vd3 strong{color:var(--ink)!important}.vd3 em{color:var(--ink2)!important}.vd3 .lg{color:var(--ink)!important}.vd3 b{background:#e5e5ea!important;color:var(--ink)!important}
.vd3 .dirh{background:#fff!important;border:1px solid var(--line)!important}.kpi{background:#fff!important;border:1px solid var(--line)!important}.kpi .l{color:var(--ink2)!important}.kpi .s,.kpi .sub,.kpi .c{color:var(--ink2)!important;opacity:1!important}
.sw a{border:1px solid var(--line)!important;color:var(--ink)!important;background:#fff}.sw a.on{background:var(--ink)!important;color:#fff!important}
.vd div{color:var(--ink)!important}.vd b{background:#e5e5ea!important;color:var(--ink)!important}
.lnc{display:flex;flex-direction:column;gap:12px}.lnc .lh{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}.lnc .mn{text-align:right}.lnc .mn b{display:block;font-size:22px}.lnc .k{font-size:12px;color:var(--ink2);font-weight:600;margin-bottom:3px}.lnc .lg2{display:grid;grid-template-columns:1fr 1fr;gap:16px;font-size:14.5px}.lnc .lg3{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;font-size:13.5px;background:var(--chip);border-radius:14px;padding:12px}@media(max-width:900px){.lnc .lg2,.lnc .lg3{grid-template-columns:1fr}}
.ltab{width:100%;border-collapse:collapse;font-size:13.5px}.ltab td,.ltab th{padding:8px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}.ltab th{font-size:12px;color:var(--ink2);font-weight:600}
.vv{display:inline-block;font-size:12px;font-weight:700;padding:2px 9px;border-radius:99px;white-space:nowrap}.vv.늘린다{background:#e3f2ff;color:#0058b0}.vv.지킨다{background:var(--chip);color:var(--ink)}.vv.줄인다{background:#ffe9e6;color:#b42318}.vv.바꾼다{background:#fff4e0;color:#8a4b00}
.keys{display:flex;flex-direction:column;gap:6px}.keys div{display:grid;grid-template-columns:78px 1fr;gap:8px;align-items:baseline;font-size:14px}.keys b{font-size:11.5px;text-align:center;border-radius:99px;padding:2px 0;background:#eef5ff;color:#0058b0}
.dna{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}.dna>div{border:1px solid var(--line);border-radius:16px;padding:12px;background:#fff}.dna .fit{font-size:12px;font-weight:700;padding:2px 9px;border-radius:99px}
.dna .fit.구현{background:#e6f6ea;color:#0a7a2f}.dna .fit.어긋남{background:#ffe9e6;color:#b42318}.dna .fit.보류{background:var(--chip);color:var(--ink2)}
.sc .rt{display:flex;gap:6px;margin:10px 0}.sc .rt button{border:1px solid var(--line);background:#fff;border-radius:99px;padding:4px 12px;cursor:pointer;font:inherit;font-size:13px}.sc .rt button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.sc .tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}@media(max-width:640px){.sc .tiles{grid-template-columns:repeat(2,1fr)}}.sc .tiles div{background:var(--chip);border-radius:12px;padding:8px 10px}.sc .tiles .l{font-size:11.5px;color:var(--ink2)}.sc .tiles .v{font-size:19px;font-weight:700}.sc .tiles .c{font-size:11.5px;color:var(--ink2)}
.sc .meta{display:grid;grid-template-columns:90px 1fr;gap:3px 10px;font-size:12.5px;margin-top:8px}.sc .meta span:nth-child(odd){color:var(--ink2)}
.thumbs figure[data-pc],.mi[data-pc],.mi[data-new]{cursor:pointer}.thumbs figure[data-pc]:hover img,.mi[data-pc]:hover img{outline:2px solid var(--blue)}.mi.nout img{opacity:.5;filter:grayscale(1)}
.mcs{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px}.mc{display:block;background:#fff;border:1px solid rgba(23,23,23,.1);border-radius:14px;overflow:hidden;text-decoration:none!important;color:inherit}
.mc:hover{border-color:#3b5bdb}.mc img{width:100%;aspect-ratio:1;object-fit:cover;display:block;background:#f3f4f7}.mc .t{padding:6px 8px}.mc .sb{font-size:10.5px;font-weight:700;padding:1px 7px;border-radius:99px;background:#eef5ff;color:#3b5bdb}
.mc .sb.브랜드{background:#fff4e0;color:#8a4b00}.mc .sb.인스타{background:#fde8f1;color:#b0306b}.mc .sb.중국{background:#ffe9e6;color:#b42318}.mc .b{font-size:11px;color:#6b6660;margin-top:4px}.mc .n{font-size:12px;font-weight:600;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.mc .p{font-size:11.5px;color:#3a3a3c;margin-top:2px}
.noimg{aspect-ratio:1;display:grid;place-items:center;background:#f3f4f7;color:#8a8580;font-size:11.5px;text-align:center;padding:8px}.mch{font-size:12.5px;color:#6b6660;margin:6px 0 4px}.trc{display:flex;flex-wrap:wrap;gap:6px}.trc span{background:#f3f4f7;border-radius:10px;padding:5px 10px;font-size:13px}.trc b{color:#3b5bdb;margin-right:4px}
.tw{overflow-x:auto}
/* REPORT_LAYOUT — category analysis mood */
body{background:#ededed!important;font-family:'Outfit','Pretendard Variable',Pretendard,-apple-system,'Malgun Gothic',sans-serif!important;color:#171717}
:root{--blue:#3b5bdb!important;--bg:#ededed!important;--line:rgba(23,23,23,.12)!important;--chip:#f3f4f7!important;--ink:#171717!important;--ink2:#6b6660!important}
.card{border:0!important;border-radius:20px!important;box-shadow:0 12px 28px rgba(0,0,0,.05)!important;background:#fff!important}
.nav,.hero{display:none!important}
.stg{position:fixed;left:216px;top:18px;z-index:40;width:28px;height:28px;border-radius:50%;border:0;background:#3b5bdb;color:#fff;font-size:12px;cursor:pointer;box-shadow:0 4px 12px rgba(59,91,219,.35);transition:left .2s}
body.sc .side{display:none}body.sc main{margin-left:0!important}body.sc .stg{left:12px}
.side{position:fixed;left:0;top:0;bottom:0;width:232px;background:#e8f0fd;border-right:1px solid rgba(59,91,219,.12);padding:22px 14px;overflow:auto;z-index:30}
.side .brand{font-size:11px;letter-spacing:.14em;color:#3b5bdb;font-weight:600}.side .brand b{display:block;font-size:17px;letter-spacing:0;color:#171717;margin-top:2px}
.side .grp{font-size:10.5px;letter-spacing:.14em;color:#8a8580;font-weight:700;margin:20px 6px 8px}
.side a.sidei{display:block;padding:8px 12px;border-radius:12px;color:#171717;font-weight:700;font-size:13.5px;text-decoration:none;margin-bottom:3px}.side a.sidei small{display:block;font-weight:500;color:#8a8580;font-size:11.5px}
.side a.sidei.on{background:#171717;color:#fff}.side a.sidei.on small{color:#cfcfd4}.side a.sidei:hover:not(.on){background:#dbe6fb}
.side a.ch{display:block;padding:6px 12px;border-radius:10px;color:#3a3a3c;font-size:13px;text-decoration:none}.side a.ch:hover{background:#dbe6fb;color:#3b5bdb}
.side .tb a{display:inline-block;margin:0 4px 6px 0;padding:5px 11px;border-radius:99px;background:#fff;color:#171717;font-size:12.5px;text-decoration:none;border:1px solid rgba(23,23,23,.1)}.side .tb a.on{background:#3b5bdb;color:#fff;border-color:#3b5bdb}
main{max-width:none!important;margin:0 0 0 232px!important;padding:26px 34px 60px!important}
.rhead .bc{font-size:11.5px;letter-spacing:.16em;color:#3b5bdb;font-weight:600}.rhead h1{font-size:34px;line-height:1.15;margin:6px 0 4px;font-weight:700;letter-spacing:-.01em}.rhead h1 .cd{color:#3b5bdb}.rhead h1 small{font-size:20px;color:#8a8580;font-weight:500;margin-left:8px}
.rhead .mt{font-size:13px;color:#6b6660}
.banner{margin:18px 0 22px;background:#fffbea;border:1px solid #f0d27a;border-radius:18px;padding:16px 20px}
.banner .bh{display:flex;align-items:flex-start;gap:12px;flex-wrap:wrap}.banner .bchip{background:#7a3e0e;color:#fff;font-size:12px;font-weight:700;padding:5px 10px;border-radius:8px;white-space:nowrap}
.banner .ans{font-size:22px;font-weight:700;line-height:1.35;flex:1;min-width:300px}
.banner .rs{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.banner .rs span{background:#fff;border:1px solid #f0d27a;border-radius:10px;padding:6px 12px;font-size:14.5px}.banner .rs b{color:#3b5bdb;margin-right:6px}
.banner details{margin-top:10px}.banner summary{cursor:pointer;font-size:13px;color:#7a3e0e;list-style:none}.banner summary::before{content:'▸ '}.banner details[open] summary::before{content:'▾ '}
.banner .tm{font-size:13.5px;color:#3a3a3c;line-height:1.7;margin-top:6px}
.ov2{display:grid;gap:14px}.ov2 .row{display:grid;grid-template-columns:128px minmax(0,1fr);gap:0;background:#fff;border-radius:20px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.04);overflow:hidden}
.ov2 .lab{background:#f4f6fb;padding:20px 18px;font-size:15px;font-weight:700;color:#1d2a5b;line-height:1.4}.ov2 .lab span{display:block;font-family:Outfit,sans-serif;font-size:13px;letter-spacing:.14em;color:#3b5bdb;margin-bottom:4px}
.ov2 .body{padding:18px 22px 20px}.ov2 .big{font-size:21px;font-weight:700;line-height:1.4;margin:0 0 12px}
.why2{display:grid;gap:10px}.why2 .w,.ov2 .w2{display:grid;grid-template-columns:1fr;gap:12px;background:#f7f7f9;border-radius:16px;padding:14px 16px}.why2 .w.solo{grid-template-columns:1fr}
.why2 .f{font-size:14px;color:#5b5b66;font-weight:600}.why2 .f{font-size:16.5px!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45}.why2 .rs{font-size:14.5px;font-weight:500;margin:8px 0 6px;line-height:1.65;color:#3a3a3c;border-left:3px solid #3b5bdb;padding-left:10px}.why2 .rs::before{content:'왜? ';font-weight:700;color:#3b5bdb}.why2 ul{margin:4px 0 0;padding-left:18px;font-size:13.5px;line-height:1.6;color:#3a3a3c}
.ov2 .im .pcs,.ov2 .im .mcs{grid-template-columns:repeat(auto-fill,minmax(118px,1fr))}.ov2 .im .pc .r3{font-size:10.5px}.ov2 .im .pc .r3 b{font-size:12px}.ln2 .th{grid-template-columns:repeat(auto-fill,minmax(104px,1fr))}.ov2 .mc .t .b~.b{display:none}.ov2 .pc .q{display:none}.ov2 .im .pcs-h,.ov2 .im .mch{font-size:12px;color:#6b6660;margin:0 0 6px}.ov2 .im .mch{margin-top:10px}
.rs2{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 10px}.rs2 span{background:#eef2ff;border-radius:10px;padding:6px 12px;font-size:14.5px}.rs2 b{color:#3b5bdb;margin-right:6px}
.tm2{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13px;color:#5b5b66;margin:0 0 12px}.tm2 b{color:#1d2a5b;margin-right:4px}
.ln2{border-top:1px solid var(--line);padding:12px 0}.ln2 .hd{display:flex;align-items:center;gap:8px;font-size:15px}.ln2 .ct{margin-left:auto;white-space:nowrap}.ln2 .wy{font-size:13.5px;color:#5b5b66;margin:6px 0 8px;line-height:1.55}.ln2 .th{display:grid;gap:8px}
@media(max-width:640px){#grid3 .card{overflow-x:auto}#grid3 .g3{min-width:560px}ul.lg{grid-template-columns:1fr!important}ul.lg li{min-width:0;overflow-wrap:anywhere}.kpis{grid-template-columns:repeat(2,minmax(0,1fr))!important}.kpis>*{min-width:0}.ov2 .im .pcs,.ov2 .im .mcs,.ln2 .th{grid-template-columns:repeat(2,minmax(0,1fr))}.ov2 .body{padding:14px}}
.ov2 .row{grid-template-columns:1fr!important}.ov2 .lab{display:flex;align-items:baseline;gap:10px;padding:12px 22px!important;border-bottom:1px solid #e6e9f3}.ov2 .lab span{margin:0!important}.ov2 .body{padding:16px 22px 20px}.why2 .im,.ov2 .w2 .im{border-top:1px dashed #dcdce3;padding-top:12px;display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:8px}.ov2 .im .pcs,.ov2 .im .mcs{display:contents}.ov2 .im .pcs-h,.ov2 .im .mch{display:none}
.rsec.part{margin:64px 0 0;padding-top:26px;border-top:3px solid #1d2a5b}.part>.ph{margin:0 0 16px}.part .pn{display:inline-block;font-family:Outfit,sans-serif;font-size:12.5px;letter-spacing:.16em;font-weight:800;color:#fff;background:#1d2a5b;border-radius:99px;padding:4px 12px}.part .ph h2{font-size:clamp(22px,2.6vw,30px);margin:10px 0 4px;line-height:1.3}.part .pq{margin:0;font-size:15px;color:#5b5b66}
.pend{margin-top:24px;border-radius:20px;background:#1d2a5b;color:#fff;padding:20px 24px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:24px}.pend .k{font-size:12px;letter-spacing:.12em;color:#a9b8ff;font-weight:800}.pend .c p{font-size:18.5px;font-weight:700;line-height:1.5;margin:8px 0 0;color:#fff}.pend ol{margin:8px 0 0;padding-left:20px}.pend li{font-size:15px;line-height:1.6;margin-bottom:6px;color:#f1f3ff}.pend-ev{margin-top:6px}
details.fold{margin-top:14px;border:1px solid #d9deec;border-radius:16px;background:#fbfcff}details.fold>summary{cursor:pointer;padding:13px 18px;font-weight:700;font-size:14.5px;list-style:none}details.fold>summary::-webkit-details-marker{display:none}details.fold>summary span{display:inline-block;font-size:11.5px;color:#3b5bdb;border:1px solid #c9d3f5;border-radius:99px;padding:2px 9px;margin-right:10px;font-weight:700}details.fold>summary::after{content:"펼치기 ▾";float:right;font-size:12.5px;color:#6e6e73;font-weight:600}details.fold[open]>summary::after{content:"접기 ▴"}details.fold>.fin{padding:4px 18px 18px}
.side .sgrp{color:#3b5bdb}.side .sgrp.on{color:#1d2a5b}.xct td,.xct th{white-space:normal!important;text-align:left!important;vertical-align:top;min-width:150px;font-size:13.5px;line-height:1.55}
@media(max-width:900px){.pend{grid-template-columns:minmax(0,1fr);gap:14px;padding:18px}}.pend>*{min-width:0}.pend p,.pend li{overflow-wrap:anywhere}
.tier{display:grid;grid-template-columns:44px minmax(0,1fr);gap:14px;margin:0 0 16px}.tier .tn{width:40px;height:40px;border-radius:50%;background:#1d2a5b;color:#fff;font:800 18px Outfit,sans-serif;display:flex;align-items:center;justify-content:center}.tier .tb{background:#fff;border-radius:20px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.04);padding:16px 20px 18px;min-width:0}.tier .tt{font-weight:800;font-size:15px;color:#1d2a5b;margin-bottom:10px}.mv{display:inline-block;font-size:12.5px;font-weight:800;border-radius:99px;padding:3px 10px;white-space:nowrap}.mv.up{background:#e6efff;color:#1d4ed8}.mv.dn{background:#ffece6;color:#c2410c}.mv.eq{background:#f0f0f3;color:#4b4b55}.t1{display:grid;grid-template-columns:220px minmax(0,1fr);gap:22px}.t1>*,.t3g>*,.t2 .lr>*{min-width:0}.t1 .big{background:#f4f6fb;border-radius:16px;padding:16px;display:block!important;align-self:start;font-size:inherit!important;font-weight:400!important;line-height:1.5!important;margin:0!important}.t1 .big>b{display:block;font:800 44px/1.1 Outfit,sans-serif;margin:10px 0 2px}.t1 .big b.p{color:#1d4ed8}.t1 .big b.n{color:#c2410c}.t1 .u{font-size:12px;color:#6e6e73;margin-bottom:8px}.t1 .sub{font-size:14px;margin-top:4px}.t1 .hl{font-size:19px;font-weight:800;line-height:1.45;margin:0 0 8px}.t1 .tx p{margin:0 0 8px;line-height:1.65}.t1 .ga{font-size:14px;color:#3a3a3c;background:#f7f7f9;border-radius:10px;padding:8px 12px}.t2 .lh,.t2 .lr{display:grid;grid-template-columns:150px 92px 70px minmax(150px,1fr) minmax(0,2.2fr);gap:12px;align-items:start}.t2 .lh{font-size:12px;color:#6e6e73;font-weight:700;padding:0 0 6px;border-bottom:1px solid var(--line)}.t2 .lh i{display:inline-block;width:10px;height:8px;border-radius:2px;margin:0 3px 0 8px}.t2 .k0,.t2 .b0{background:#c7c9d3}.t2 .k1,.t2 .b1{background:#3b5bdb}.t2 .lr{padding:12px 0;border-bottom:1px solid var(--line)}.t2 .nm b{display:block;font-size:16px;margin-bottom:4px}.t2 .md{font-size:14px}.t2 .vp{font:800 17px Outfit,sans-serif}.t2 .vp.p{color:#1d4ed8}.t2 .vp.n{color:#c2410c}.t2 .br>div{display:flex;align-items:center;gap:6px;height:16px;margin-bottom:4px}.t2 .br i{display:block;height:8px;border-radius:0 4px 4px 0;min-width:2px}.t2 .br span{font-size:12px;color:#3a3a3c;white-space:nowrap}.t2 .wy{font-size:13.5px;line-height:1.6;color:#3a3a3c}.t3g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}.t3g .h3{font-weight:800;font-size:15px;margin-bottom:8px}.nw{background:#f7f7f9;border-radius:14px;padding:12px 14px;margin-bottom:10px}.nw .nh{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.nw .ct{margin-left:auto}.nw p{margin:6px 0;font-size:14px;line-height:1.6}.nw .th,.t3g .hr{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:8px}.t3g .hr{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}.t3g .hi p{font-size:13px;line-height:1.55;margin:6px 2px 0}.t3g .pc .q{display:none}@media(max-width:900px){.t1,.t3g{grid-template-columns:minmax(0,1fr)!important}.t2 .lh{display:none}.t2 .lr{grid-template-columns:1fr 1fr;gap:6px 12px}.t2 .lr{grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important}.t2 .lr .br,.t2 .lr .wy{grid-column:1/-1}.tier{grid-template-columns:minmax(0,1fr)}.tier .tn{display:none}}

.side.side2{position:fixed!important;left:0;top:0;bottom:0;width:232px;background:#e8eef9;border-right:1px solid rgba(59,91,219,.10);padding:18px 10px 0;display:flex!important;flex-direction:column;overflow:auto;z-index:30}
.side2 .brand{padding:0 6px 14px;border-bottom:1px solid rgba(0,0,0,.06);margin-bottom:10px}.side2 .brand b{display:block;font-size:15px;letter-spacing:0;color:#171717;margin-top:2px}
.side2 .sn{flex:1}.side2 .lbl{font:600 10px Outfit,Arial,sans-serif;letter-spacing:.18em;color:#7d776f;padding:10px 8px 6px}
.side2 .l1w{display:grid;gap:6px;padding-bottom:12px;border-bottom:1px solid rgba(0,0,0,.06)}
.side2 button{font-family:inherit;cursor:pointer;width:100%;display:flex;align-items:center;justify-content:space-between;text-align:left}
.side2 .l1{background:transparent;border:1px solid transparent;border-radius:10px;padding:10px 12px;color:#171717}.side2 .l1 b{display:block;font:600 14px Outfit,Arial,sans-serif;letter-spacing:.16em}.side2 .l1 small{display:block;font-size:10.5px;color:#7d776f;margin-top:1px}
.side2 .l1 i,.side2 .l2 i{font-style:normal;font-size:10.5px;font-weight:700;border-radius:99px;padding:1px 8px;background:#3b5bdb;color:#fff}
.side2 .l1.on{background:#171717;border-color:#171717;color:#fff}.side2 .l1.on small{color:#c9c9cf}.side2 .l1.on i{background:#4a4a50}
.side2 .l2w{display:grid;gap:4px;padding-bottom:10px;border-bottom:1px solid rgba(0,0,0,.06)}.side2 .l2{background:transparent;border:1px solid transparent;border-radius:8px;padding:8px 12px;font-size:11px;letter-spacing:.12em;color:#4f4943}
.side2 .l2.on{background:rgba(118,164,234,.15);border-color:rgba(118,164,234,.4);color:#2a5aab;font-weight:700}.side2 .l2.zero i{background:#c9ccd6}.side2 .l2:not(.on):hover,.side2 .l1:not(.on):hover{background:rgba(255,255,255,.6)}
.side2 .l3w .l3{display:none}.side2 .l3w .l3.show{display:block}
.side2 .sitm{display:block;padding:7px 12px;border-radius:7px;border:1px solid transparent;text-decoration:none!important;color:#4f4943;margin-bottom:2px}.side2 .sitm b{display:block;font-size:12px;letter-spacing:.1em;color:#171717}.side2 .sitm small{display:block;font-size:10.5px;color:#7d776f;margin-top:1px}
.side2 .sitm.on{background:rgba(118,164,234,.18);border-color:rgba(118,164,234,.4)}.side2 .sitm.on b{color:#2a5aab}.side2 .sitm:not(.on):hover{background:rgba(255,255,255,.6)}.side2 .none{font-size:11.5px;color:#9a948c;padding:6px 12px}
.side2 .foot{position:sticky;bottom:0;background:#e8eef9;border-top:1px solid rgba(0,0,0,.06);padding:10px 6px 12px;display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}.side2 .foot a{font-size:11px;color:#6e6e73!important;text-decoration:none!important}.side2 .foot a:hover{color:#2a5aab!important}
body.sc .side.side2{display:none!important}@media(max-width:900px){.side.side2{display:none!important}}
.cnav{position:sticky;top:0;z-index:20;display:flex;gap:6px;overflow-x:auto;padding:10px 0;margin:0 0 6px;background:var(--bg);scrollbar-width:none}.cnav::-webkit-scrollbar{display:none}
.cnav a.ch{flex:none;font-size:12.5px;padding:6px 12px;border-radius:99px;background:#fff;border:1px solid #dde2ee;color:#3a3a3c!important;text-decoration:none!important;white-space:nowrap}.cnav a.ch:hover,.cnav a.ch.on{background:#1d2a5b;border-color:#1d2a5b;color:#fff!important}
.t1 .aux{margin-top:12px;padding-top:10px;border-top:1px dashed #d6dae6;font-size:13px}.t1 .aux span{display:block;font-size:11px;color:#6e6e73;font-weight:700;letter-spacing:.06em}.t1 .aux b.p{color:#1d4ed8}.t1 .aux b.n{color:#c2410c}.rgt{font-size:13.5px;margin:6px 0 4px}.rgt{table-layout:fixed;width:100%}.rgt td,.rgt th{padding:6px 10px!important;text-align:left!important;white-space:normal!important;vertical-align:top}.rgt td:first-child,.rgt th:first-child{width:150px}.rgt td.p{color:#1d4ed8;font-weight:700}.rgt td.n{color:#c2410c;font-weight:700}.t2 .lh,.t2 .lr{grid-template-columns:140px 128px 82px 118px minmax(120px,1fr) minmax(0,2fr)!important}.t2 .vp2 span{display:block;font:700 13.5px Outfit,sans-serif}.t2 .vp2 .p{color:#1d4ed8}.t2 .vp2 .n{color:#c2410c}.hitt td,.hitt th{text-align:left!important;white-space:nowrap}.cl .tg{font-size:11px;color:#1d2a5b;font-weight:700;margin:2px 0}a.cite{font-size:.86em;color:#3b5bdb!important;text-decoration:none!important;font-weight:700;padding:0 1px}a.cite:hover{text-decoration:underline!important}.cite0{font-size:.86em;color:#6e6e73}.voct td{vertical-align:top;white-space:normal!important;text-align:left!important;min-width:180px}.voct .vk{margin-bottom:10px;font-size:13px;line-height:1.55}.voct .mcs{grid-template-columns:repeat(3,minmax(90px,1fr))!important;margin-top:6px}@media(max-width:900px){.t2 .lr{grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important}.t2 .lh{display:none!important}.t1{grid-template-columns:minmax(0,1fr)!important}}

.t3s .h3{font-weight:800;font-size:15px;margin-bottom:8px}
.nw2{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.6fr);gap:16px;background:#f7f7f9;border-radius:14px;padding:14px 16px;margin-bottom:10px;align-items:start}
.nw2>*{min-width:0}.nw2 .nh{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.nw2 .ct{margin-left:auto}.nw2 p{margin:6px 0;font-size:14px;line-height:1.6}
.nw2 .nc{display:flex;gap:14px;overflow-x:auto;padding-bottom:4px}.nw2 .sg{flex:none;max-width:100%}.nw2 .sl,.t3s .sl{font-size:11.5px;font-weight:700;color:#6e6e73;margin:0 0 6px}
.srow{display:flex;gap:8px}.srow>*{flex:none;width:132px}
.hrow{display:flex;gap:12px;overflow-x:auto;padding-bottom:6px}.hi2{flex:none;width:210px}.hi2 p{font-size:13px;line-height:1.55;margin:6px 2px 0}.t3s .pc .q{display:none}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]) .nw2{background:#1f2024}}:root[data-theme="dark"] .nw2{background:#1f2024}
@media(max-width:900px){.nw2{grid-template-columns:minmax(0,1fr)}}
.cellt td,.cellt th{white-space:nowrap;font-size:12.5px}.cellt td:first-child{text-align:left}

.r10 .hq{font-size:24px;font-weight:800;line-height:1.35;letter-spacing:-.01em}.r10 .hq b.p{color:#1d4ed8}.r10 .hq b.n{color:#c2410c}
.r10 .hs b.p{color:#1d4ed8}.r10 .hs b.n{color:#c2410c}.r10 .hs{font-size:14.5px;margin:6px 0 14px;color:#3a3a3c}.r10 .h4,.krcn .h4{font-weight:800;font-size:14.5px;margin:0 0 6px}
.r4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:0 0 14px}.r4>div{background:#f4f6fb;border-radius:12px;padding:10px 12px;min-width:0}
.r4 span{display:block;font-size:11.5px;font-weight:800;color:#3b5bdb;margin-bottom:4px}.r4 p{margin:0;font-size:13.5px;line-height:1.55;overflow-wrap:anywhere}
.krcn{margin:0 0 12px}.kct{width:100%;table-layout:auto;font-size:13.5px}.kct td:first-child,.kct th:first-child{min-width:9em}.kct colgroup+tr th,.kct td{vertical-align:top}.kc14,.kct:has(colgroup){table-layout:fixed}.kct td,.kct th{text-align:left!important;white-space:normal!important;vertical-align:top;padding:6px 8px!important;overflow-wrap:anywhere}.kct td:first-child,.kct th:first-child{width:110px}
.cellt b.p{color:#1d4ed8}.cellt b.n{color:#c2410c}
.l10 .lr10{padding:12px 0;border-bottom:1px solid var(--line)}.l10 .top{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}.l10 .nm{font-size:16px}.l10 .kv{font-size:14px}.l10 .kv b.p{color:#1d4ed8}.l10 .kv b.n{color:#c2410c}
.l10 .sh{margin:6px 0 4px;font-size:14.5px;line-height:1.55}.l10 .vp2>div{font-size:13.5px}
@media(max-width:900px){.r4{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.r10 .hq{font-size:20px}}
@media(max-width:520px){.r4{grid-template-columns:minmax(0,1fr)}}

.duo{display:flex;gap:18px;align-items:flex-start;margin:6px 0}.duo>.dc{min-width:0;border-left:1px dashed #dcdce3;padding-left:14px}.duo>.dc:first-child{border-left:0;padding-left:0}
.duo .pcs,.duo .mcs{grid-template-columns:repeat(auto-fill,minmax(124px,1fr))}.duo .mch{margin-top:0}.duo .pcs-h{margin:0 0 6px}
@media(max-width:900px){.duo{flex-direction:column}.duo>.dc{border-left:0;padding-left:0;width:100%}}

#top>.sh .n,#ov>.sh .n{font-size:23px;letter-spacing:.06em;line-height:1.2}#top>.sh,#ov>.sh{align-items:baseline}
#ptH{background:#1d2a5b;color:#fff;border-radius:18px;padding:16px 22px;margin:0 0 16px;font-size:18px;font-weight:700;line-height:1.6}#ptH:empty{display:none}#ptH b.up{color:#9ccaff}#ptH b.dn{color:#ffb4a9}#ptH .k{display:block;font-size:11.5px;letter-spacing:.12em;color:#9fb0e8;font-weight:800;margin-bottom:4px}
@media(max-width:900px){#ptH{font-size:16px;padding:14px 16px}}

.l0{background:#f4f6fb;border-radius:16px;padding:16px 18px;margin:0 0 14px}.l0 .hq{font-size:24px;font-weight:800;line-height:1.35}.l0 .hq b.p{color:#1d4ed8}.l0 .hq b.n{color:#c2410c}
.k13s{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 8px}.k13{background:#fff;border-radius:12px;padding:8px 14px;min-width:110px}.k13 span{display:block;font-size:11.5px;color:#6e6e73;font-weight:700}.k13 b{font:800 19px Outfit,sans-serif}.k13 b.p{color:#1d4ed8}.k13 b.n{color:#c2410c}
.l0s{margin:4px 0 6px;font-size:15px;line-height:1.6}.l0s b.up{color:#1d4ed8}.l0s b.dn{color:#c2410c}
.h13{margin:16px 0 8px!important;font-size:15px!important}
.r4b p.f{font-weight:700;color:#1c1c1e}.r4b p.s{margin-top:4px!important;color:#1d4ed8;font-weight:600}
.i13{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.i13>div{border:1px solid var(--line);border-radius:12px;padding:10px 12px;min-width:0}.i13 b{display:block;font-size:14px;line-height:1.5;margin:4px 0}.i13 p{margin:0;font-size:13.5px;color:#1d4ed8;font-weight:600;line-height:1.5}
.k13t td:not(:first-child){font-size:14px}.rk13 td{font-size:13.5px}
.l13 .lr10{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,2fr);gap:4px 16px;align-items:start}.l13 .lr10 .top{grid-column:1}.l13 .lr10 .sh{grid-column:2;margin:0}.l13 .lr10 details{grid-column:1/-1}
@media(max-width:900px){.i13{grid-template-columns:minmax(0,1fr)}.l13 .lr10{grid-template-columns:minmax(0,1fr)}.l13 .lr10 .sh{grid-column:1}.l0 .hq{font-size:20px}}
.dfx{border:1px solid #c7d2fe;background:#f5f7ff;border-radius:12px;padding:10px 12px;margin:0 0 10px}.dfx-n{font-size:15px;margin:4px 0}.dfx-e{font-size:14px;margin:4px 0}.dfx-a{margin-top:6px;font-size:13.5px}

.i14{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:0 0 14px}.i14>div{display:grid;grid-template-columns:28px minmax(0,1fr);gap:8px;background:#f7f7f9;border-radius:12px;padding:10px 12px;font-size:14.5px;line-height:1.6}.i14 .n{width:24px;height:24px;border-radius:50%;background:#1d2a5b;color:#fff;font:800 13px Outfit,sans-serif;display:flex;align-items:center;justify-content:center}.i14 .so{color:#1d4ed8;font-weight:600;margin-top:2px}
#dec{display:block}#dec .card.dec{margin:0 0 14px}#dec .dq{font-weight:700;font-size:18px;margin-top:2px;line-height:1.4}#dec .dwhy{margin:6px 0 10px;font-size:14px;line-height:1.6}
.doptl{display:flex;flex-direction:column;gap:6px;margin:4px 0 10px}.dopt{display:grid;grid-template-columns:22px minmax(0,1.2fr) 180px minmax(0,2fr);gap:4px 12px;align-items:start;text-align:left;width:100%;border:1px solid var(--line);background:#fff;border-radius:12px;padding:10px 12px;cursor:pointer;font:inherit;color:inherit}
.dopt:hover{border-color:#93a5f5}.dopt.rec{border:2px solid #3b5bdb}.dopt.on{background:#eef2ff;border-color:#3b5bdb;box-shadow:0 0 0 1px #3b5bdb inset}.dopt .rd{width:16px;height:16px;border-radius:50%;border:2px solid #9aa3b5;margin-top:3px}.dopt.on .rd{border-color:#3b5bdb;background:radial-gradient(#3b5bdb 45%,#fff 50%)}
.dopt .ol{font-weight:700;font-size:15px;line-height:1.45}.dopt .ol .chip{margin-left:6px;vertical-align:1px}.dopt .oq{font-size:14px;line-height:1.45}.dopt .oq b{font-size:15.5px}.dopt .oq .note{display:block}.dopt .oe{font-size:14px;line-height:1.55;color:#33384a}
.dopt b.up{color:#1d4ed8}.dopt b.dn{color:#c2410c}
.dopth{display:grid;grid-template-columns:22px minmax(0,1.2fr) 180px minmax(0,2fr);gap:12px;padding:0 13px;font-size:12px;color:#7a8194;font-weight:700}
.dact{border:1px solid #c7d2fe;background:#f5f7ff;border-radius:12px;padding:10px 12px}.dact .kct{margin-top:6px;font-size:13.5px;table-layout:fixed;width:100%}.dact .kct td{white-space:normal!important;overflow-wrap:anywhere;vertical-align:top}.dact .kct th:nth-child(1){width:130px}.dact .kct th:nth-child(2){width:110px}
@media(max-width:900px){.dact .kct th:nth-child(1){width:86px}.dact .kct th:nth-child(2){width:70px}.dopt,.dopth{grid-template-columns:22px minmax(0,1fr)}.dopt .oq,.dopt .oe{grid-column:2}.dopth{display:none}}
.evx,.nwx,.voct,.gl,.cpx,.prx{table-layout:fixed;width:100%}.evx td,.nwx td,.voct td,.gl td,.cpx td,.prx td{white-space:normal!important;overflow-wrap:anywhere;vertical-align:top}.nwx td{min-width:0!important}
@media(max-width:900px){main div,main li,main details,main section{min-width:0;max-width:100%}main .tw{overflow-x:auto}main img{max-width:100%}}
@media(max-width:900px){.ov2 .row{grid-template-columns:1fr}.ov2 .lab{padding:12px 16px}.why2 .w,.ov2 .w2{grid-template-columns:1fr}}
.rsec{margin:34px 0 0}.rsec>.sh{display:flex;align-items:baseline;gap:12px;margin:0 0 12px}.rsec>.sh .n{font-family:Outfit,sans-serif;font-size:13px;letter-spacing:.14em;color:#3b5bdb;font-weight:700}
.rsec>.sh h2{font-size:23px;margin:0;font-weight:700}.rsec>.sh p{margin:0;color:#6b6660;font-size:14px}
.ov{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}@media(max-width:1200px){.ov{grid-template-columns:1fr}}
.ov .card h3{margin:0 0 8px;font-size:12px;letter-spacing:.14em;color:#3b5bdb}.ov .big{font-size:19px;font-weight:700;line-height:1.4;margin:0 0 10px}
.why-box .w{background:#f7f7f9!important;border:0!important}.why-box .rs{font-size:15px!important}
#kpis{margin-top:14px}.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}@media(max-width:1200px){.kpis{grid-template-columns:repeat(3,1fr)}}
.kpi{background:#fff!important;border:0!important;box-shadow:0 12px 28px rgba(0,0,0,.05)}
.dna3 .pcs{grid-template-columns:repeat(auto-fill,minmax(96px,1fr))}.dna3{display:grid;grid-template-columns:200px repeat(3,minmax(0,1fr));gap:0;border-radius:16px;overflow:hidden;background:#fff;box-shadow:0 12px 28px rgba(0,0,0,.05)}
.dna3>div{padding:12px 14px;border-bottom:1px solid rgba(23,23,23,.08);font-size:14px;line-height:1.55}.dna3 .h{background:#f3f4f7;font-size:12px;font-weight:700;color:#6b6660;letter-spacing:.04em}
.dna3 .ax{font-weight:700}.dna3 .q{color:#3a3a3c}.dna3 .q::before{content:'“';color:#3b5bdb;font-weight:700}.dna3 .q::after{content:'”';color:#3b5bdb;font-weight:700}
@media(max-width:1000px){.dna3{grid-template-columns:1fr}.dna3 .h{display:none}}
.apx>details{background:#fff;border-radius:18px;box-shadow:0 12px 28px rgba(0,0,0,.05);padding:14px 18px;margin-bottom:10px}.apx>details>summary{cursor:pointer;font-weight:700;font-size:16px}
.gl td,.gl th{text-align:left}
@media(max-width:1100px){.side{position:static;width:auto;border-right:0}main{margin-left:0!important;padding:16px!important}}
.tw{overflow-x:auto}.card table td,.card table th{overflow-wrap:normal;word-break:keep-all}.tw>table{min-width:560px}
#sit>.grid,#sitA>.grid,#sitB>.grid{grid-template-columns:1fr}#sitA,#sitB,#regv>.card,#news>.card{margin-top:16px}#sitA>.grid,#sitB>.grid{gap:16px}#decomp>.card{margin-top:0}.pt .cols{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:22px;align-items:start}
.pt .cols>div{display:flex;flex-direction:column;gap:10px;min-width:0}@media(max-width:900px){.pt .cols{grid-template-columns:1fr}}
.pcs{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px}.pc{background:var(--chip);border-radius:16px;padding:8px;cursor:pointer;border:1px solid transparent;text-align:left;font:inherit;color:inherit}
.pc:hover{border-color:var(--blue)}.pc img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:10px;display:block}
.pc .n{font-size:12.5px;font-weight:600;line-height:1.3;margin:6px 0 2px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.pc .c{font-size:11px;color:var(--ink2)}.pc .r3{display:grid;grid-template-columns:repeat(3,1fr);gap:2px;margin-top:6px;font-size:11px;color:var(--ink2);text-align:center}
.pc .r3 b{display:block;font-size:12.5px;color:var(--ink);white-space:nowrap}.pc .r3 b.p{color:var(--pos)}.pc .r3 b.n{color:var(--neg)}.pc .q{font-size:11px;color:var(--ink2);margin-top:4px}
.pcs-h{font-size:12.5px;color:var(--ink2);margin:2px 0 -2px}
.mdl{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:50;display:none;align-items:center;justify-content:center;padding:16px}.mdl.on{display:flex}
.mdl .box{background:var(--card);border-radius:22px;max-width:760px;width:100%;max-height:88vh;overflow:auto;padding:22px;position:relative}
.mdl .x{position:absolute;right:14px;top:10px;border:0;background:none;font-size:26px;cursor:pointer;color:var(--ink2)}
.mdl .top{display:grid;grid-template-columns:200px 1fr;gap:18px}.mdl .top img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:14px}
@media(max-width:640px){.mdl .top{grid-template-columns:1fr}}.mdl table{font-size:13px}.mdl td,.mdl th{padding:6px 8px}
.rq{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}@media(max-width:1000px){.rq{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){.rq{grid-template-columns:1fr}}
.rq>div{background:var(--chip);border-radius:16px;padding:12px}.rq h4{margin:0 0 6px;font-size:14px}.rq .t{font-size:13.5px;margin-bottom:8px}
.rq .lv{display:flex;flex-direction:column;gap:5px}.rq .lv span{background:var(--card);border-radius:10px;padding:5px 8px;font-size:12px;line-height:1.35}.rq .lv i{font-style:normal;color:var(--ink2)}
.rq .q1 h4{color:var(--pos)}.rq .q4 h4{color:var(--neg)}.rsplit{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.rsplit span{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:7px 12px;font-size:15.5px;color:#fff}
.rsplit b{color:#8ec5ff;margin-right:6px}.aterms{margin-top:10px;font-size:13px;color:#a1a1a6;line-height:1.6}.aterms b{color:#d2d2d7;font-weight:600}
.vd3 .lg{grid-template-columns:1fr 1fr}@media(max-width:900px){.vd3 .lg{grid-template-columns:1fr}}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12.5px;color:var(--ink2);margin:4px 0 10px}.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.gb{display:grid;grid-template-columns:120px 1fr;gap:4px 10px;align-items:center;font-size:12.5px}
.gb .lab{color:var(--ink);font-weight:600}.bars{display:flex;flex-direction:column;gap:2px}
.bar{height:9px;border-radius:0 4px 4px 0;min-width:2px;position:relative}.bar:hover{outline:2px solid var(--ink)}
.bw{display:flex;align-items:center;gap:6px}.bw span{font-size:11px;color:var(--ink2);min-width:34px}
.idx{display:grid;grid-template-columns:130px 1fr 1fr 70px;gap:6px 10px;align-items:center;font-size:12.5px}
.idx .h{color:var(--ink2);font-size:11.5px}.it{position:relative;height:14px;background:var(--chip);border-radius:4px}
.it .mid{position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:var(--ink2)}
.it .b{position:absolute;top:2px;bottom:2px;border-radius:3px}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px}
.gal a{display:block;color:var(--ink);font-size:12px;line-height:1.35}.gal img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:14px;background:var(--chip);display:block;margin-bottom:5px}
.gal .m{color:var(--ink2);font-size:11.5px}
.note{font-size:12.5px;color:var(--ink2)}
.toc{display:flex;flex-wrap:wrap;gap:8px}.sw a{display:inline-block;padding:4px 12px;border-radius:99px;border:1px solid rgba(255,255,255,.25);color:#fff;margin-right:6px;font-size:13px}
.sw a.on{background:#fff;color:#000}
@media(max-width:600px){.gb{grid-template-columns:90px 1fr}.idx{grid-template-columns:90px 1fr 1fr 52px}.hero .in{padding-top:36px}}
/* UI 12/4 사용자 지시 */
.cnav{justify-content:flex-end}.cnav a.ch{font-size:8.75px!important;padding:4px 8px!important}
.mtr{text-align:right;font-size:10.5px!important;color:#8e8e93;margin:-2px 0 6px}
#top>.sh .sx,#ov>.sh .sx{font-family:Outfit,sans-serif;font-size:23px;letter-spacing:.06em;color:#1d2a5b}
#ptH{line-height:1.75}
.r4 p{font-size:16.2px!important}.r4 span{font-size:13px!important}
.h4.hx,.tier .tt{font-family:Outfit,sans-serif;font-size:21px!important;font-weight:800;letter-spacing:.02em;color:#1d2a5b}
.i14 .it1{font-size:16.5px;font-weight:700;line-height:1.55}
.kc14 td:nth-child(4),.kct td:nth-child(4){font-weight:700}
.l10 .top{display:grid!important;grid-template-columns:130px 34px 84px 34px 84px 120px minmax(0,1fr);gap:8px!important;align-items:center;justify-items:start}
.l10 .nm{font-size:17px}
.t3s .h3{font-size:19px!important}.nw2 .nh b:first-child{font-size:19px}
.ov2,.ov2 .body p,.ov2 .w2{font-size:16px}.ov2 .lab{font-size:17px!important}.ov2 .big{font-size:23px!important}
@media(max-width:900px){.l10 .top{grid-template-columns:repeat(2,auto)}}
.why2,.why2 li,.why2 p,.why2 div{font-size:16px!important;line-height:1.65}


.r4 p .so2{display:block;margin-top:6px;color:#1f5fd1;font-weight:700;font-size:15.5px!important}
.i14 .so,.i14 [class*=arr]{color:#1f5fd1}
.l10 .sh{font-weight:700;font-size:1.1em}
.nw2 p{font-size:15.4px!important}
.hitt tr.hT td{background:#f2f3f5;font-weight:600}.hitt tr.hS td{border-top:3px solid #1d2a5b}
.hitt .mv{font-weight:800}
[id^=sit] .pt .tt{font-size:21px!important;line-height:1.4}
[id^=sit] .pt{font-size:15.5px}
#regv h3{font-size:21px!important}#regv .card>h3+p{font-size:19px!important;font-weight:700}
.pend .c p{font-weight:400!important;font-size:17px}
.pend .k{font-size:14px}
.pend li{font-size:18px!important;font-weight:700;line-height:1.55}
.rq h4{font-size:18.5px!important}.rq .t{font-size:15px!important}
.rtK .pcs-h{color:#1f5fd1;font-size:17px;font-weight:800}
.rtC .pcs-h{color:#c8102e;font-size:17px;font-weight:800}
.rtK{border-right:2px solid #d7dbe6;padding-right:14px}
details.nwd>summary{cursor:pointer;list-style:none}details.nwd>summary::before{content:"▸ ";color:#8e8e93}details.nwd[open]>summary::before{content:"▾ "}
#dirH h2{font-size:24px!important;color:#1d2a5b}#dir .pt .tt{font-size:22px!important;font-weight:800;color:#1d2a5b;border-left:5px solid #1f5fd1;padding-left:12px;margin:8px 0 10px}
"""

JS = r"""
const D=window.__D, A=D.a, P=D.p, $=s=>document.querySelector(s), CORE=A.mode==='core';
const CAX_=(((P.meta||{}).acc_group||{}).order_axis||{}), CAXN='라이프스타일 × '+(CAX_.name?(()=>{const sg=String(CAX_.name).split(' · '), so=(P.meta||{}).item==='SOX'; return (so?sg.find(x=>/양말/.test(x)):sg.find(x=>!/양말/.test(x)))||sg[0];})().split('(')[0].trim()||'핏':'핏');   // 12/7 양말·소품이 한 축 이름을 나눠 씀   // 12/6 ACC: 칸 축 이름(가방 크기·신발 굽 높이)
const ISACC=!!((((P.scale||{}).category||{}).acc)), AGX_=(((P.meta||{}).acc_group||{}).axes||[]), shortAx=nm=>String(nm||'').replace(/\s*[(（].*$/,'')||String(nm||'');   // 12/6 ACC 페이지 판별·축 짧은 이름
const CAXT=()=>{const a=P.axes.find(z=>z.key===(CAX_.key||'FIT_INFO1'))||{}; return a.full?` title="${esc(a.full)}"`:''};   // 12/6 긴 축 설명은 조합 표 머리글 title 에만
const ktag=k=>{const t=String(k.tag||''); if(!ISACC||t!=='핏·기장') return t; const on=shortAx(CAX_.name||''); return on&&on!=='핏'&&String(k.text||'').includes(on)?on:(on==='핏'&&/핏|fit/i.test(String(k.text||''))?'핏':'구성');};   // 12/6 ACC: 시장 핵심 요인 칩 '핏·기장' → 칸 축 짧은 이름 또는 '구성'
const NEWPLAN=!(((P.meta||{}).seasons||{}).plan_has_raw===undefined?true:((P.meta||{}).seasons||{}).plan_has_raw);
const PJM={은:'는',을:'를',으로:'로',과:'와'}, PJ=s=>s.replace(/pcs()(으로|은|을|과)/g,(m,b,p)=>'pcs'+b+PJM[p]).replace(/pcs이(?=$|[^가-힣])/g,'pcs가').replace(/pcs이(고|며|면|다|지만|라)/g,'pcs$1');
const RV=v=>{const t=String(v??''); return /^-?\d+\.\d{3,}$/.test(t)?String(Math.round(Number(t)*10)/10):t}; const esc=s=>PJ(String(s??'').replace(/몇\s?장(?=$|[^가-힣]|이|으로|을|은|씩)/g,'몇 pcs').replace(/\(장\)/g,'(pcs)').replace(/(?<![가-힣])장수(?!선)/g,'pcs').replace(/(\d)\s?장(?=$|[^가-힣]|이|으로|을|은|의|과|와|에|씩|만|도|보다|까지|인|부터|가|뿐|대로|으로|이다|이며|이고|이면|쯤|가량|안팎|내외|정도|에서)/g,'$1pcs')).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fmt=v=>v==null||v===''?'–':(typeof v==='number'?(Math.abs(v)>=1000?Math.round(v).toLocaleString():(+v.toFixed(1)).toString()):esc(RV(v)));
const IGW=(()=>{const w=(((P.meta||{}).seasons||{}).windows||{}).instagram; return w&&w[0]?(+w[0].slice(5,7))+'/'+(+w[0].slice(8,10))+' 이후':'9월 이후'})();
const idName=l=>{const m=String(l).match(/^([A-Z]+)(\d+)$/), N={P:'제안',R:'지역 전략',D:'결정',G:'부족한 점',I:'AI 판단',L:'라인',S:'시나리오',H:'주력'}; return m&&N[m[1]]?N[m[1]]+' '+m[2]:String(l)};
(function(){const RL=[[/^(jacquard|pique|jersey|ribbed|rib|woven|sweater|double knit|tricot|terry|mesh|interlock|seersucker|poplin|twill|slub|oxford|chambray|linen|satin|crepe|chiffon|velvet|double pique|corduroy|denim|knit|fleece|piquet)$/i,'원단 조직'],[/^(early |late |hot )?(spring|summer|fall|winter)$/i,'원단 시즌'],[/^(c\d+|c[\/ ].*|cp|tencel.*|lycra.*)$/i,'혼용률'],[/(indigo|blue|grey|gray|denim|pink|beige|cream|sand|black|white)$/i,'워싱 컬러'],[/^(single|padding|brushed|fleece|fur|mouton|lining)$/i,'안감·충전'],[/^(\d(\.\d)?l|no layer|3 in 1|gore-tex|chong feng yi|padding|brushed)$/i,'원단 레이어'],[/^(brushed|far-infrared|peached|velour)$/i,'원단 가공'],[/(logo|cursive|lettering|graphics|coopers)$/i,'로고 유형'],[/ballcap$/i,'볼캡 라인'],[/^(.*terry|.*double knit|jacquard|ribbed|waffle|pique|jersey|tricot|sweater|seersucker|twill.*|plain.*|dobby|ripstop|double weaved|ottoman|velvet|velour|fleece|knit like|woven|washing|poly span|brushed.*)$/i,'원단 조직'],[/^(nylon\/poly|jacquard|jersey|leather|wool blend|suede|corduroy|cotton)$/i,'겉감 소재']];
 P.axes.forEach(a=>{if(!/아이템별 의미 다름/.test(a.name||'')) return; const k=(String(a.key).match(/\d/)||['?'])[0], vs=(a.rows||[]).map(r=>String(r.value||'').trim()).filter(v=>v&&v!=='TBA'); const h=vs.length?RL.find(([rx])=>vs.every(v=>rx.test(v))):null; a.name=h?h[1]:(vs.length?`기타 구분값 ${k}`:`구분값 ${k}(RAW 미입력)`); if(!vs.length) a.usable=false; const sig=x=>JSON.stringify((x.rows||[]).filter(r=>r.value!=='TBA').map(r=>[r.cy_n||0,r.ny_n||0])), nz=x=>(x.rows||[]).filter(r=>r.value!=='TBA'&&(r.cy_n||r.ny_n)).length; const tw=nz(a)>=2?P.axes.find(z=>z!==a&&!/아이템별 의미 다름/.test(z.name||'')&&sig(z)===sig(a)):null; if(tw){a.name=tw.name; a.dup=tw.key; a.usable=false;}});
 const DUP=new Set(P.axes.filter(a=>a.dup).map(a=>a.key)); if(DUP.size){if(P.region_compare&&P.region_compare.rows) P.region_compare.rows=P.region_compare.rows.filter(r=>!DUP.has(r.axis)); if(P.mx_dims) P.mx_dims=P.mx_dims.filter(d=>!DUP.has(d[0]));}
 if(ISACC){   // 12/6 ACC: 그룹 축 이름 · 긴 축 이름은 화면에서 짧게(괄호 앞) · 모델별 보기 축은 그룹 축(없으면 값 있는 축)만
  const gk=new Set(AGX_.map(x=>x.key)), live=a=>(a.rows||[]).some(r=>r.value!=='TBA'&&(r.cy_n||r.ny_n));
  P.axes.forEach(a=>{const g=AGX_.find(x=>x.key===a.key); if(g&&g.name&&!a.dup) a.name=g.name; if(String(a.name||'').replace(/^[^(（]*/,'').length>=14){a.full=a.name; a.name=shortAx(a.name);}});
  if(P.mx_dims){const keep=new Set(P.axes.filter(a=>a.key==='lifestyle'||((gk.size?gk.has(a.key):live(a))&&a.usable!==false&&!a.dup)).map(a=>a.key)); P.mx_dims=P.mx_dims.filter(d=>keep.has(d[0]));}
 }
 const NM=Object.fromEntries(P.axes.map(a=>[a.key,a.name])); (P.mx_dims||[]).forEach(d=>{if(NM[d[0]]) d[1]=NM[d[0]]}); ((P.region_compare||{}).rows||[]).forEach(r=>{if(NM[r.axis]) r.axis_name=NM[r.axis]});
 if(ISACC&&P.mx_dims){const nn=new Set(); P.mx_dims=P.mx_dims.filter(d=>{if(/^SLOT/.test(d[0])&&P.mx_dims.some(z=>z!==d&&!/^SLOT/.test(z[0])&&z[1]===d[1])) return false; if(nn.has(d[1])) return false; nn.add(d[1]); return true;});}})();
const AXN=Object.fromEntries(P.axes.map(a=>[a.key,a.name])), REG={TTL:'전체',KOR:'한국',CHN:'중국',SEA:'동남아'};
const FLD={cy_idx:'26F 판매율 ÷ 평균(배)',ly_sw_idx:'25F 같은 주 판매율 ÷ 평균(배)',ly_cl_idx:'25F 마감 판매율 ÷ 평균(배)',kor_idx:'한국 26F 판매율 ÷ 평균(배)',chn_idx:'중국 26F 판매율 ÷ 평균(배)',
 cy_st:'26F 판매율(%)',ly_sw_st:'25F 같은 주 판매율(%)',ly_cl_st:'25F 마감 판매율(%)',cy_n:'26F 모델 수',ny_n:'27F RAW 모델 수',ly_n:'25F 모델 수',cy_style_pct:'26F 모델 비중(%)',ny_style_pct:'27F RAW 모델 비중(%)',
 cy_stor_pct:'26F 입고 비중(%)',sale_pct:'26F 판매 비중(%)',stor_pct:'26F 입고 비중(%)',cy_sale_pct:'26F 판매 비중(%)',ly_cl_sale_pct:'25F 마감 판매 비중(%)',d_ny_cy_pp:'모델 비중 변화, 27F RAW − 26F(%p)',ny_vs_strategy_pp:'27F RAW 비중 − 전략서 목표(%p)',strategy_to:'전략서 목표 비중(%)',
 sw_progress_pct:'25F 같은 주 시점의 진행률(%)',tba_ny_pct:'27F RAW 미입력 비율(%)',tba_cy_pct:'26F 미입력 비율(%)',eta2_cy:'이 기준으로 판매율이 갈리는 정도(0~1)',st:'26F 판매율(%)',kor_st:'한국 26F 판매율(%)',chn_st:'중국 26F 판매율(%)',
 stor:'26F 입고 수량',sale:'26F 판매 수량',chn_sale_share:'중국 판매 비중(%)',tag_price:'정가(원)',ord_chn:'중국 선발주 수량',ord_kor:'한국 발주 수량',idx:'판매율 ÷ 평균(배)',bad_rate:'불만 비율(%)',bad:'불만 건수',mention_pct:'후기 언급 비율(%)',avg_grade:'평균 평점',
 'cy.st':'26F 판매율(%)','cy.styles':'26F 모델 수','cy.stor':'26F 입고 수량','cy.sale':'26F 판매 수량','cy.amt_mkrw':'26F 판매액(백만원)','ly_same_week.st':'25F 같은 주 판매율(%)','ly_close.st':'25F 마감 판매율(%)',
 sale_yoy_same_week_pct:'판매량, 작년 같은 주 대비(%)',amt_yoy_same_week_pct:'판매액, 작년 같은 주 대비(%)',share_in:'그 안에서 차지하는 판매 비중(%)',launch_kor:'한국 출시 시점',launch_chn:'중국 출시 시점',products:'상품 수(개)',
 kor_ly_sw_st:'한국 25F 같은 주 판매율(%)',chn_ly_sw_st:'중국 25F 같은 주 판매율(%)',kor_ly_cl_st:'한국 25F 마감 판매율(%)',chn_ly_cl_st:'중국 25F 마감 판매율(%)',kor_n:'한국 26F 모델 수',chn_n:'중국 26F 모델 수',kor_sale:'한국 26F 판매 수량',chn_sale:'중국 26F 판매 수량',
 n_colors:'컬러 수',low_grade_n:'3점 이하 후기 수',kor_sale_pct:'한국 판매 비중(%)',chn_sale_pct:'중국 판매 비중(%)'};
{const _SE=(P.meta&&P.meta.seasons)||{}; if(_SE.sales&&_SE.sales!=='26F'){for(const k in FLD) FLD[k]=String(FLD[k]).replace(/27F RAW/g,(_SE.base_label||_SE.plan)+' RAW').replace(/26F/g,_SE.sales).replace(/25F/g,_SE.ly||'25F').replace(/27F/g,_SE.plan||'27F');}}
const VALK={ribbed_knit:'립 니트',off_the_shoulder:'오프숄더',raglan:'래글런',crew_neck:'크루넥',v_neck:'브이넥',henley:'헨리넥',jersey:'저지',waffle:'와플',pique:'피케'};
const BKD=(ax,b)=>(ax==='핏'&&b==='레귤러')?'레귤러 묶음(Regular·Comfortable)':b;
const FTK={comp_top5:'중국 경쟁 브랜드 상위',products:'상품',price_cny:'가격(위안)',qty:'판매 수량',top_goods:'상위 상품',tag_price_chn:'중국 정가',tag_price:'정가',ly_same_week:'전년 같은 주',ly_cl_st_avg:'전년 마감 평균 판매율',ly_close:'전년 마감',cy_st_avg:'평균 판매율',sale:'판매',stor:'입고',st:'판매율',yoy:'전년 대비',share:'비중',styles:'모델 수',amt_mkrw:'판매액(백만원)',cy:'판매 시즌',ly:'전년',kor:'한국',chn:'중국',avg:'평균',rank:'순위',brand:'브랜드',name:'이름',sales:'판매',market_cat_month:'시장 카테고리 4주',mlb_cat_month:'MLB 카테고리 4주',weeks:'주',points:'점수',eng:'반응',followers:'팔로워',voc:'중국 VOC',overview:'요약',pos:'긍정',neg:'부정',n:'건수',naver_kwd:'네이버 검색어',top:'상위',kwd:'검색어',r4_yoy:'최근 4주 전년 대비',r4_cy:'최근 4주',reg:'',rows:'',cells:'조합',common_axes:'공통 기준 비교',instagram:'인스타',competitors:'경쟁사',musinsa:'무신사',mlb_26f_sale:'MLB 판매 시즌 판매 비중',mlb_26f_models:'MLB 판매 시즌 모델 비중',mlb_27f_models:'MLB RAW 모델 비중',internal:'',label_fix:'RAW 라벨 바로잡기',raw:'RAW 원래 값',value:'계산에 쓴 값',label_cuts:'라벨 나눠 보기',models:'모델',lifestyle:'라이프스타일',brand_rank_month:'티몰 브랜드 순위(최근 4주)',all:'전체',sportive:'스포티브',feminine:'페미닌',share_pct:'점유율(%)',ly_cl_st_avg:'전년 마감 평균 판매율'};
if(ISACC){FLD.ord_chn='중국 이니셜 수량';}
const BRAW=(((P.meta||{}).seasons||{}).base_label||'27F')+' RAW 구성';
const PX={hit_codes:'적중 품번',growth_pct:'증감(%)',share_pct:'점유율(%)',tag_cn:'중국 정가(위안)',tag_kr:'한국 정가',mlb_rank_month:'MLB 티몰 순위(최근 4주)',rank:'순위',tr_type:'트레이닝 유형',tr_mat:'트레이닝 소재',vlm_vfit:'사진 라벨 핏',vlm_color:'사진 라벨 컬러',vlm_mat:'사진 라벨 소재',vlm_design:'사진 라벨 디자인',vlm_vlen:'사진 라벨 기장',vlm_silhouette:'사진 라벨 실루엣',vlm_pattern:'사진 라벨 패턴',vlm_collar:'사진 라벨 칼라',vlm_neckline:'사진 라벨 넥라인',voc_extra:'추가 VOC',comp_top:'경쟁 브랜드 상위',region_compare:'한국·중국 비교',change_decomp:'판매량 변화 나눠 보기',axes:'라벨별',top_posts:'반응 상위 게시물',monthly_posts:'월별 게시물',by_lifestyle:'라이프스타일별',seasons:'시즌',sales_week:'판매 기준 주',base_n:'기준 구성 모델 수',ly_n:'전년 모델 수',cy_n:'모델 수',all_product_weighted:'전체 상품(판매 가중)',tr_type:'트레이닝 유형',region:'지역',meta:'',ITEM_KIND:'아이템 종류',RA_BAND:'터치감 구간',units:'판매 수량',season:'시즌 중',before:'시즌 전',design:'디자인',dist:'분포(%)',mat:'소재',fit:'핏',color:'컬러',labeled_posts:'라벨 붙은 게시물 수',posts:'게시물 수',reviews:'후기',themes:'주제',mentions:'언급 수',mention_pct:'언급 비중(%)',avg_grade:'평균 평점',low_grade_n:'3점 이하 후기 수',brands:'브랜드',category_share:'분류별 점수 비중(%)',price_q:'가격 분포',p25:'25% 지점',p50:'가운데',p75:'75% 지점',goods:'상품 수',best_rank:'최고 순위',median_price:'가운데 가격',kor_idx:'한국 판매율 ÷ 한국 평균',chn_idx:'중국 판매율 ÷ 중국 평균',kor_st:'한국 판매율(%)',chn_st:'중국 판매율(%)',ly_close:'전년 마감',ly_cl_st:'전년 마감 판매율(%)',cy_st:'판매율(%)',kor_avg:'한국 평균 판매율(%)',chn_avg:'중국 평균 판매율(%)',vlm_dist:'사진 라벨',coverage_pct:'라벨 붙은 비중(%)',sales_cny:'매출(위안)',month_category_share:'월별 분류 비중(%)',followers:'팔로워',eng:'반응',permalink:'게시물'};
const KX={mentions:'언급 수',share:'점유율(%)',demand:'수요(pcs)',demand_kc:'수요 한국+중국(pcs)',ord_kc:'기준 발주 한국+중국(pcs)',ini:'이니셜(pcs)',init:'이니셜(pcs)',re:'리오더(pcs)',w8:'첫 8주 판매(pcs)',ev:'구체 의견',ls:'라이프스타일',gap:'평균 대비 평가 차이',resp:'응답 수',val:'평가',body:'본문',title:'제목',insights:'주간 리포트 요점',cross:'라벨별 교차',top_neg:'가장 많은 불만',top_pos:'가장 많은 칭찬',label:'항목',note:'참고값',n_colors:'컬러 수',low_grade_n:'3점 이하 후기 수',user:'계정',tags:'태그',sale_pct:'판매 비중(%)',ord_kor:'한국 발주 수량',ord_chn:'중국 발주 수량',base_order:'기준 발주(pcs)',kw:'검색어',lines:'라인',dna:'MLB DNA',points:'점수',score:'점수',market_items:'시장 상품',ny_all:'기준 구성 모델',cy_all:'판매 시즌 모델',labels:'RAW 라벨',ov:'요약',n:'모델 수',ETC:'동남아 등',SEA:'동남아',KOR:'한국',CHN:'중국',TTL:'전체'};
if(ISACC){KX.ord_chn='중국 이니셜 수량';}
const hseg=x=>/^\d+$/.test(x)?'':(x in PX?PX[x]:(x in FTK?FTK[x]:(x in KX?KX[x]:(FLD[x]?FLD[x]:(AXN[x]?AXN[x]:(/^[a-z]+(_[a-z0-9]+)+$/.test(x)?'':x))))));
const hp=r=>String(r).split(/[./]/).map(hseg).filter(Boolean).join(' · ')||'자료';
const fl=k=>FLD[k]||KX[k]||(/[a-z]_|\.|\//.test(String(k))?String(k).split(/[./]/).map(x=>/^\d+$/.test(x)||x==='reg'?'':(REG[x]||FLD[x]||(x in FTK?FTK[x]:(KX[x]||(/^[a-z][a-z0-9]*(_[a-z0-9]+)*$/.test(x)?'':x))))).filter(Boolean).join(' · ')||'자료':(/^[a-z]+(_[a-z0-9]+)*$/.test(String(k))?'자료':k));
const axv=(k,v)=>{v=String(v).replace(/^rows[./]/,''); if(/^\d+$/.test(v)){const a=P.axes.find(z=>z.key===k), w=a&&(a.rows||[])[+v]; return w?String(w.value):''} return v==='TBA'?'미입력':v};
const VOCK={'版型':'핏','面料与做工':'소재·만듦새','面料':'소재','做工':'만듦새','配色':'배색','设计辨识度':'디자인 개성','保暖':'보온','尺码':'사이즈','价格':'가격','舒适度':'착용감','款式':'스타일','质量':'품질'};
const vocLb=s=>{s=String(s||''); const m=s.match(/^([^(（]+)[(（](.+)[)）]$/); return m&&VOCK[m[1].trim()]?`${VOCK[m[1].trim()]}(${m[2]})`:(VOCK[s]||s)};
function evInfo(e){const _r=evInfo0(e); if(!_r) return _r; return [_r[0],String(_r[1]).replace(/\b([a-z]+(?:_[a-z0-9]+)+)\b/g,(w)=>PX[w]||FTK[w]||KX[w]||({hit_codes:'적중 품번',growth_pct:'증감(%)',share_pct:'점유율(%)'})[w]||w.replace(/_/g,' ')).replace(/TBA/g,'미입력')];}
function evInfo0(e){ {const z=String(e.ref||'').match(/^acc[./]sections[./]([A-Za-z0-9_]+)[./](.+)$/); if(z){const d=(P.acc_sections||{})[z[1]]||{}, nm=esc(d.name_ko||z[1]), f=z[2].split(/[./]/), RG={TTL:'전체',KOR:'한국',CHN:'중국',SEA:'동남아',ETC:'동남아 등'}, SL={stor:'입고(pcs)',sale:'판매(pcs)',st:'판매율(%)',cl_stor:'전년 마감 입고(pcs)',cl_sale:'전년 마감 판매(pcs)',cl_st:'전년 마감 판매율(%)',sw_stor:'전년 같은 주 입고(pcs)',sw_sale:'전년 같은 주 판매(pcs)',sw_st:'전년 같은 주 판매율(%)',init:'이니셜(pcs)',re:'리오더(pcs)',re_share:'리오더 비중(%)'}, MD={sales:`${esc(d.sales||'판매 시즌')} 판매 모델 수`,sales_stocked:`${esc(d.sales||'판매 시즌')} 입고 모델 수`,ly:`${esc(d.ly||'전년')} 모델 수`,base_raw:`${esc(d.base||'기준')} RAW 모델 수`}; let w='자료';
  if((f[0]==='sales_by_region'||f[0]==='ly_by_region')&&f.length>=3) w=`${f[0]==='ly_by_region'?esc(d.ly||'전년')+' ':esc(d.sales||'')+' '}${RG[f[1]]||esc(f[1])} ${String(SL[f[2]]||esc(f[2])).replace(/^전년 /,'')}`;
  else if(f[0]==='models'&&f[1]) w=MD[f[1]]||esc(f[1]);
  else if(f[0]==='orders'&&f.length>=3){const sl=f[2]==='sell'&&f[3]?(f[3]==='last'?'시즌 끝 소진율(이니셜 대비 %)':(/^w\d+$/.test(f[3])?`첫 ${f[3].slice(1)}주 소진율(이니셜 대비 %)`:(/^wk_\d+$/.test(f[3])?`이니셜 ${f[3].slice(3)}% 소진까지 주 수`:esc(f[3])))):(SL[f[2]]||esc(f[2])); w=`${RG[f[1]]||esc(f[1])} ${sl}`;}
  else if(f[0]==='labels'&&f[1]){const L=(d.labels||{})[f[1]]||{}; w=`RAW 라벨 ${esc(shortAx(L.name||f[1]))}${f[2]==='top'&&f[3]!=null&&((L.top||[])[+f[3]])?' '+esc(L.top[+f[3]][0])+' 모델 수':(f[2]?' · '+esc(f.slice(2).join(' ')):'')}`;}
  return ['하위 카테고리',`<b>${nm}</b> · ${w}`];}}
 if(String(e.ref||'').startsWith('brand_dna')){const k=(String(e.ref).match(/D\d+/)||[''])[0];return ['MLB DNA',`${esc(P.dna_sec[k]||k)}`]} if(e.src==='web'){const ids=(e.ref.match(/\d+/g)||[]);return ['웹 기사',ids.map(i=>{const w=P.web[i];return w?`<a href="${esc(w.u)}" target="_blank">${esc(w.t.slice(0,70))}</a>`:`[${i}]`}).join('<br>')||esc(e.ref)]}
  const r=e.ref; let m;
  if(m=r.match(/^internal\.axes\.([^/]+)\/(.+)\/([a-z0-9_]+)$/)) return [/^ny_|d_ny|tba_ny/.test(m[3])?BRAW:'MLB 판매',`${esc(AXN[m[1]]||m[1])} <b>${esc(axv(m[1],m[2]))}</b> · ${fl(m[3])}`];
  if(m=r.match(/^internal\.axes[./]([A-Za-z0-9_]+)[./](.+)[./]([a-z0-9_]+)$/)) return [/^ny_|d_ny|tba_ny/.test(m[3])?BRAW:'MLB 판매',`${esc(AXN[m[1]]||m[1])} <b>${esc(axv(m[1],m[2]))}</b> · ${fl(m[3])}`];
  if(m=r.match(/^internal\.label_cuts[./]lifestyle[./]([^./]+)[./]models[./]([^./]+)[./]([a-z0-9_]+)$/)){const y=P.styles[m[2]]||{}; return ['라벨 나눠 보기',`라이프스타일 ${esc(m[1])} 판매 중 ${esc(y.nm||'')} <span class="lbl">${esc(m[2])}</span> · ${fl(m[3])}`];}
  if(m=r.match(/^internal\.label_cuts[./]lifestyle[./]([^./]+)[./]inner[./]([A-Za-z0-9_]+)[./](.+)[./]([a-z0-9_]+)$/)) return ['라벨 나눠 보기',`라이프스타일 ${esc(m[1])} 안에서 ${esc(AXN[m[2]]||m[2])} <b>${esc(m[3]==='TBA'?'미입력':m[3])}</b> · ${fl(m[4])}`];
  if(m=r.match(/^internal\.axes\.([^/]+)\/([a-z0-9_]+)$/)) return [BRAW,`${esc(AXN[m[1]]||m[1])} · ${fl(m[2])}`];
  if(m=r.match(/^internal\.styles[./](cy_all|ny_all|ly_all|top_st|bottom_st|best_qty)[./]([^./]+)[./](.+)$/)){const s=P.styles[m[2]]||{}, f=m[3].split(/[./]/), LYF={cl_st:'전년 마감 판매율(%)',sw_st:'전년 같은 주 판매율(%)',kor_cl_st:'한국 전년 마감 판매율(%)',chn_cl_st:'중국 전년 마감 판매율(%)',qty:'전년 판매 수량',stor:'전년 입고'}, lab=(m[1]==='ly_all'&&LYF[f[f.length-1]])?LYF[f[f.length-1]]:f[0]==='labels'&&f[1]?('RAW 라벨 '+(AXN[f[1]]||KX[f[1]]||f[1])):(REG[f[f.length-1]]?REG[f[f.length-1]]:fl(f.filter(x=>!/^\d+$/.test(x)).join('.'))); return [m[1]==='ny_all'?BRAW:'MLB 판매',`${esc(s.nm||'')} <span class="lbl">${esc(m[2])}</span> · ${esc(lab)}`]}
  if(m=r.match(/^internal\.summary\.(\w+)\.(.+)$/)) return ['MLB 판매',`${REG[m[1]]||m[1]} · ${fl(m[2])}`];
  if(m=r.match(/^internal\.color\/(.+)\/(\w+)$/)) return ['MLB 판매',`컬러 <b>${esc(m[1])}</b> · ${fl(m[2])}`];
  if(m=r.match(/^internal\.region_top[./](KOR|CHN)[./]([^./]+)[./](\w+)$/)){const s=P.styles[m[2]]||{};return ['MLB 판매',`${REG[m[1]]} 판매량 상위 · ${/^\d+$/.test(m[2])?`${+m[2]+1}위`:`${esc(s.nm||'')} <span class="lbl">${esc(m[2])}</span>`} · ${m[3]==='st'?REG[m[1]]+' 판매율(%)':REG[m[1]]+' 판매 수량'}`]}
  if(m=r.match(/^internal\.brand_region[./](.+)$/)) return ['MLB 전체',`의류 아이템 기준값 · ${esc(m[1].replace(/(^|[./])(items|\d+)(?=[./]|$)/g,'').replace(/^[./]/,'').replace(/[./]/g,' · ').replace('n_items','아이템 수').replace('chn_share','중국 판매 비중(%)').replace('kor_sale_vs_ly','한국 판매량 작년 대비(%)').replace('chn_sale_vs_ly','중국 판매량 작년 대비(%)').replace('this','이 아이템').replace('brand','의류 전체').replace('median','중간값'))}`];
  if(m=r.match(/^internal\.summary\.(KOR|CHN|SEA|TTL)[./](.+)$/)) return ['MLB 판매',`${REG[m[1]]} · ${fl(m[2])}`];
  {const K={diff:'판매 변화(pcs)',stor_effect:'입고를 바꿔서 생긴 변화(pcs)',rate_effect:'판매율이 바뀌어 생긴 변화(pcs)',cy_st:'올해 판매율(%)',ly_st:'작년 같은 주 판매율(%)',cy_sale:'올해 판매(pcs)',ly_sale:'작년 같은 주 판매(pcs)',cy_stor:'올해 입고(pcs)',ly_stor:'작년 입고(pcs)',cy_wk:'이번 주 판매(pcs)',ly_wk:'작년 같은 주 한 주 판매(pcs)',wk_vs_ly:'이번 주 작년 대비(%)',diff_share:'전체 변화 중 비중(%)',wk_share:'이번 주 판매 중 비중(%)',sale_share:'누적 판매 중 비중(%)',wk:'이번 주(pcs)',wk1:'1주 전(pcs)',wk2:'2주 전(pcs)',share_now:'이번 주 비중(%)',share_2wk_ago:'2주 전 비중(%)'};
   let mm;
   if(mm=r.match(/^internal\.change_decomp[./]total[./](TTL|KOR|CHN)[./](\w+)$/)) return ['MLB 판매',`판매량 변화 나눠 보기 · ${REG[mm[1]]} · ${K[mm[2]]||mm[2]}`];
   if(mm=r.match(/^internal\.(change_decomp|recent_weeks)[./]axes[./]([^./]+)[./](?:rows[./])?(.+?)[./](TTL|KOR|CHN)[./](\w+)$/)) return ['MLB 판매',`${mm[1]==='recent_weeks'?'최근 3주':'판매량 변화'} · ${esc(AXN[mm[2]]||mm[2])} <b>${esc(mm[3])}</b> · ${REG[mm[4]]} · ${K[mm[5]]||mm[5]}`];
   {const AV={kor_avg:'한국 평균 판매율(%)',chn_avg:'중국 평균 판매율(%)',cy_st_avg:'판매 시즌 평균 판매율(%)',kor_st_avg:'한국 평균 판매율(%)',chn_st_avg:'중국 평균 판매율(%)',ly_cl_st_avg:'전년 마감 평균 판매율(%)',ly_st_avg:'전년 같은 주 평균 판매율(%)'},RX={kor_idx:'한국 판매율 ÷ 한국 평균',chn_idx:'중국 판매율 ÷ 중국 평균',kor_st:'한국 판매율(%)',chn_st:'중국 판매율(%)',kor_n:'한국 모델 수',chn_n:'중국 모델 수',n:'모델 수'};
    if(mm=r.match(/^internal[./](?:region_compare|avg)[./](\w+)$/)) return ['MLB 판매',AV[mm[1]]||esc(mm[1])];
    if(mm=r.match(/^internal[./]region_compare[./]rows[./](.+)[./](\w+)$/)){let v=mm[1]; if(/^\d+$/.test(v)){const w=((P.region_compare||{}).rows||[])[+v]; v=w?`${AXN[w.axis]||w.axis_name||''} ${w.value}`.trim():''} return ['MLB 판매',`${v?`<b>${esc(v)}</b> · `:''}${RX[mm[2]]||fl(mm[2])}`];}}
   if(r.match(/^meta[./]sales_week$/)) return ['자료','판매 기준 주(일요일)'];
   if(r.match(/^meta[./]limits$/)) return ['자료','자료 한계(팩 요약)'];
   if(mm=r.match(/^sns[./](season|before)[./](\w+)[./]labeled_posts$/)) return ['인스타그램',`${mm[1]==='season'?'시즌 중':'시즌 전'} 게시물 중 라벨이 붙은 게시물 수`];
   if(mm=r.match(/^china_weekly[./]comp_top5[./]([^./]+)[./](\w+)$/)) return ['중국 지사 리포트',`경쟁 브랜드 상위 · ${/^\d+$/.test(mm[1])?`${+mm[1]+1}위`:esc(brName(mm[1]))} · ${({units:'판매 수량',qty:'판매 수량',amt:'판매액',share:'비중(%)'})[mm[2]]||esc(mm[2])}`];
   if(r.match(/^china_weekly[./]voc[./]cat_dim$/)) return ['중국 지사 리포트','고객 의견 분류 항목'];
   if(mm=r.match(/^market[./]musinsa[./]vlm_dist[./]vlm_design_by_cat[./]([^./]+)[./](labeled_pct|design_pct_of_labeled[./](.+))$/)){return ['무신사 사진 라벨(VLM)',mm[2]==='labeled_pct'?`${esc(mm[1])} 분류 점수 중 사진 라벨이 붙은 비중(%)`:`${esc(mm[1])} 분류 중 라벨 붙은 점수의 ${esc(mm[3])} 비중(%)`];}
   if(mm=r.match(/^style_cards[./]cards[./]([^./]+)[./](.+)$/)){const y=P.styles[mm[1]]||{};return ['스타일 카드',`${esc(y.nm||'')} <span class="lbl">${esc(mm[1])}</span> · ${esc(mm[2].replace(/[./]/g,' · ').replace('launch_kor','한국 출시일').replace('launch_chn','중국 출시일').replace('tag_kr','정가').replace('sale_dt_1st','첫 판매일'))}`]}}
  {const SEz=(P.meta&&P.meta.seasons)||{}, S_=SEz.sales||'26F', Y_=SEz.ly||'25F', B_=(SEz.base_label||SEz.plan||'27F')+' RAW';
   const KZ={styles_cy:`${S_} 모델 수`,styles_base:`${B_} 모델 수`,styles_ly:`${Y_} 모델 수`,sku_cy:`${S_} 컬러 수`,sku_base:`${B_} 컬러 수`,stor_cy:`${S_} 입고(pcs)`,sale_cy:`${S_} 판매(pcs)`,st_cy:`${S_} 판매율(%)`,
     ly_close_st:`${Y_} 마감 판매율(%)`,est_close_sale:`${S_} 예상 마감 판매(pcs)`,est_close_st:`${S_} 예상 마감 판매율(%)`,target_st:`목표 판매율(%) = ${Y_} 마감`,vol_g0:'시장이 그대로일 때 적정 물량(pcs)',
     vol_g0_pct:`적정 물량 − ${S_} 입고(%)`,vol_base:'비교 기준 물량(pcs)',base_order:'기준 발주(pcs)',models_with_order:'발주가 있는 모델 수',styles_pct_base_vs_cy:`${B_} 모델 수 ÷ ${S_} 모델 수(%)`,vol_base_share:'비교 기준 물량 비중(%)',stor_share:`${S_} 입고 비중(%)`,sale_share:`${S_} 판매 비중(%)`,progress_pct:'시즌 진도(%)',
     hit_rate:'적중률(%) = 평균 이상 팔린 모델 비율',hit_stor_share:'적중 모델에 실은 입고 비중(%)',hit_sale_share:'적중 모델의 판매 비중(%)',avg_st:'평균 판매율(%)',n:'모델 수',hits:'적중 모델 수',
     hit:'적중 모델 TAG 중앙값',all:'전체 TAG 중앙값',models_base:`${B_} 중 그 지역 발주 모델 수`,share_in:'안에서 차지하는 판매 비중(%)',st:'판매율(%)',yoy:'전년 대비(%)',pct:'%'};
   let z;
   if(z=r.match(/^internal\.scale\.category\.cells\.rows[./](\d+)[./](\w+)$/)){const c=(((P.scale||{}).category||{}).cells||{}).rows||[], q=c[+z[1]]||{}; const CK={ord_vs_demand:'발주 ÷ 수요(배)',demand:'수요(pcs)',demand_kc:'수요 한국+중국(pcs)',n_cy:`${S_} 모델 수`,n_base:`${B_} 모델 수`,ord_base:`${B_} 발주(pcs)`,ord_kc:`${B_} 발주 한국+중국(pcs)`,st_cy:`${S_} 판매율(%)`,est_close_st:`${S_} 예상 마감 판매율(%)`,stor_cy:`${S_} 입고(pcs)`,sale_cy:`${S_} 판매(pcs)`};
     return ['칸 점검',`${esc(q.lifestyle||'')} × ${esc(q.fit||'')} · ${CK[z[2]]||esc(z[2])}`];}
   if(z=r.match(/^internal\.scale\.category\.cells\.rows[./](\d+)[./]reg[./](KOR|CHN|SEA|TTL)[./](\w+)$/)){const c=(((P.scale||{}).category||{}).cells||{}).rows||[], q=c[+z[1]]||{}; const RK={st:`${S_} 판매율(%)`,stor:`${S_} 입고(pcs)`,sale:`${S_} 판매(pcs)`,n:`${S_} 모델 수`,ord:`${B_} 발주(pcs)`,n_base:`${B_} 모델 수`,est_close_st:`${S_} 예상 마감 판매율(%)`};
     return ['조합 점검',`${esc(q.lifestyle||'')} × ${esc(q.fit||'')} · ${REG[z[2]]||z[2]} · ${RK[z[3]]||esc(z[3])}`];}
   if(z=r.match(/^internal\.scale\.category\.acc\.cells[./](\d+)[./]reg[./](KOR|CHN|ETC|SEA)[./](\w+)$/)){const q=((((P.scale||{}).category||{}).acc||{}).cells||[])[+z[1]]||{}; const AK={init:'이니셜(pcs)',ini:'이니셜(pcs)',re:'리오더(pcs)',sale:`${S_} 판매(이월 재고 판매 제외, pcs)`,sale_raw:`${S_} 판매(이월 포함, pcs)`,carry:'이월 재고 판매 몫(pcs)',w8:'첫 8주 판매(이월 재고 판매 제외, pcs)',n:'모델 수'};
     return ['ACC 조합',`${esc(q.lifestyle||'')} × ${esc(q.fit||'')} · ${REG[z[2]]||(z[2]==='ETC'?'동남아 등':z[2])} · ${AK[z[3]]||'자료'}`];}
   if(z=r.match(/^internal\.scale\.category\.acc\.(regions[./](KOR|CHN|ETC|SEA)|plan_init)[./]?(.*)$/)){const k=z[3]||'', AK={init:'이니셜(pcs)',re:'리오더(pcs)',sale:`${S_} 판매(pcs)`,re_share:'리오더 비중(%)',cover:'이니셜 커버율(이니셜 ÷ 이월 뺀 판매)',cover_raw:'이니셜 커버율(이니셜 ÷ 이월 포함 판매)',cover_hit:'평균 이상 칸들의 이니셜 커버율(느린 칸 상한)',st_avg:'판매율(이월 뺀 판매 ÷ 이니셜, %)',sale_adj:`${S_} 판매(이월 재고 판매 제외, pcs)`,carry_cut:'이월 재고 판매 몫(pcs)',carry_pct:'판매 중 이월 재고 몫(%)',w8_st:'첫 8주 소진율(이월 뺀, 이니셜 대비 %)'}; let lab;
     if(z[1]==='plan_init') lab=`${REG[k]||k} · 다음 시즌 이니셜 진행분(pcs)`; else {const m2=k.match(/^sell[./](\w+)$/); lab=`${REG[z[2]]||'동남아 등'} · ${m2?(m2[1]==='last'?(((P.meta||{}).seasons||{}).sales_closed===false?'지금까지 소진율(이니셜 대비 %)':'시즌 끝 소진율(이니셜 대비 %)'):(/^w\d+$/.test(m2[1])?`첫 ${m2[1].slice(1)}주 소진율(이니셜 대비 %)`:(/^wk_\d+$/.test(m2[1])?`이니셜 ${m2[1].slice(3)}% 소진까지 주 수`:(m2[1]==='weeks'?'판매 주 수':'자료')))):(AK[k]||'자료')}`;}
     return ['ACC 규모',lab];}
   if(z=r.match(/^internal\.scale\.category\.depth[./](KOR|CHN|ETC|SEA|TTL)[./](\w+)[./](\w+)$/)){const DK={median:'모델당 입고 가운데값(pcs)',mean:'모델당 평균 입고(pcs)',avg:'모델당 평균 입고(pcs)',n:'모델 수'}; return ['깊이(모델당 입고)',`${REG[z[1]]||z[1]} · ${z[2]==='all'?'전체':esc(z[2])} · ${DK[z[3]]||esc(z[3])}`];}
   if(z=r.match(/^internal\.scale\.(.+)$/)){const ps=z[1].split(/[./]/), out=[]; let i=0;
     for(;i<ps.length;i++){const q=ps[i]; if(q==='category'||q==='regions'||q==='tag') continue; if(q==='lifestyles'){out.push('라이프스타일 '+esc(ps[++i]));continue}
       if(q==='hits'){const se=ps[i+1]; if(se==='cy'||se==='ly'){out.push(se==='cy'?`${S_} 적중`:`${Y_} 마감 적중`);i++;continue} if(se==='lifestyle'){out.push('라이프스타일 '+esc(ps[i+2]));i+=2;continue}}
       if(q==='cy'){out.push(S_);continue} if(q==='ly'){out.push(Y_+' 마감');continue}
       if(/^\d+$/.test(q)) continue; if(q==='kw'){out.push('네이버 검색어');continue} if(q==='ETC'){out.push('동남아 등');continue}
       if(REG[q]){out.push(REG[q]);continue} if(q==='etc'){out.push('동남아 등');continue} if(q==='plan'){out.push('권장 물량');continue} if(q==='growth'){out.push('시장 성장 가정');continue}
       out.push(KZ[q]||KX[q]||(/^[a-z][a-z0-9_]*$/.test(q)?'':esc(q)));}
     return ['규모 계산',out.filter(Boolean).join(' · ')||'자료'];}
   if(z=r.match(/^internal\.label_cuts\.(\w+)\.([^.]+)\.inner\.(\w+)\.([^.]+)\.(\w+)$/)) return ['라벨 안 비교',`${esc(AXN[z[1]]||z[1])} ${esc(z[2])} 안에서 ${esc(AXN[z[3]]||z[3])} ${esc(z[4])} · ${KZ[z[5]]||KX[z[5]]||esc(z[5])}`];
   if(z=r.match(/^china_weekly_trend\.(W\d+)\.(\w+)\.(\w+)$/)){const MZ={market_cat_month:'티몰 카테고리 최근 4주 매출',market_cat_week:'티몰 카테고리 주간 매출',mlb_cat_month:'MLB 이 카테고리 최근 4주 매출',mlb_cat_week:'MLB 이 카테고리 주간 매출'};
     return ['중국 지사 리포트',`${z[1]} · ${MZ[z[2]]||esc(z[2])} · ${KZ[z[3]]||KX[z[3]]||esc(z[3])}`];}}
  if(/^internal\.summary\.\w+\.ly_close/.test(r)||/ly_close[./](sale|stor|st)$/.test(r)){const m2=r.match(/(TTL|KOR|CHN|SEA)/), k2=r.match(/(sale|stor|st)$/)[1]; return ['MLB 판매',`${REG[(m2||[])[1]]||'전체'} · ${(((P.meta||{}).seasons||{}).ly)||'25F'} 마감 ${({sale:'판매(pcs)',stor:'입고(pcs)',st:'판매율(%)'})[k2]}`];}
  {let z2; if(z2=r.match(/^internal\.region_compare[./](?:axes[./])?(?:([A-Za-z_0-9]+)[./])?rows[./](.+?)[./](kor_st|chn_st|kor_sale|chn_sale|kor_share|chn_share|kor_n|chn_n|gap_pp|ttl_st)$/)){const RK={kor_st:'한국 판매율(%)',chn_st:'중국 판매율(%)',kor_sale:'한국 판매(pcs)',chn_sale:'중국 판매(pcs)',kor_share:'한국 판매 비중(%)',chn_share:'중국 판매 비중(%)',kor_n:'한국 모델 수',chn_n:'중국 모델 수',gap_pp:'한국 − 중국 판매율(%p)',ttl_st:'전체 판매율(%)'};
    return ['한국·중국 비교',`${z2[1]?esc(AXN[z2[1]]||z2[1])+' ':''}<b>${esc(z2[2])}</b> · ${RK[z2[3]]}`];}}
  if(z=r.match(/^naver_kwd[./]top[./](\d+)[./](\w+)$/)){const NK={yoy:'판매 시즌 검색량 전년 같은 주 대비(%)',r4_yoy:'최근 4주 전년 대비(%)',cy:'판매 시즌 검색량',ly:'전년 같은 기간 검색량',r4_cy:'최근 4주 검색량',r4_ly:'전년 같은 4주 검색량'}; const kw=(P.naver||[])[+z[1]]; return ['네이버',`검색량 상위 ${+z[1]+1}위 검색어${kw?` <b>${esc(kw)}</b>`:''} · ${NK[z[2]]||esc(z[2])}`];}
  if(z=r.match(/^china_weekly[./]brand_rank_month[./]([^./]+)[./](\d+)[./](\w+)$/)) return ['중국 지사 리포트',`티몰 브랜드 순위(최근 4주) · ${z[1]==='all'?'전체':esc(FTK[z[1]]||z[1])} ${+z[2]+1}위 · ${({share_pct:'점유율(%)',yoy:'전년 대비(%)',sales_cny:'매출(위안)'})[z[3]]||esc(z[3])}`];
  if(z=r.match(/^china_weekly[./]comp_top5[./](.+?)[./]products[./](\d+)[./](\w+)$/)) return ['중국 지사 리포트',`티몰 경쟁 브랜드 ${/^\d+$/.test(z[1])?'':`<b>${esc(brName(z[1]).replace(/[\/]/g,' · '))}</b> `}상위 상품 · ${({price_cny:'가격(위안)',qty:'판매 수량',tags:'태그'})[z[3]]||esc(KX[z[3]]||'자료')}`];
  if(z=r.match(/^china_weekly[./]voc[./]overview[./](best_ls|worst_ls)[./](\w+)$/)) return ['중국 지사 리포트',z[2]==='val'?`매장 VOC 평가가 가장 ${z[1]==='best_ls'?'좋은':'낮은'} 라이프스타일`:`매장 VOC 평가가 가장 ${z[1]==='best_ls'?'좋은':'낮은'} 라이프스타일 · ${({resp:'응답 수',n:'언급 수',gap:'평균 대비 평가 차이',ls:'라이프스타일'})[z[2]]||esc(KX[z[2]]||'자료')}`];
  if(z=r.match(/^china_weekly[./]voc[./]overview[./](pos|neg)[./](\d+)[./]ev[./](\d+)[./](\d+)$/)){const lb=((P.cwvoc||{})[z[1]]||[])[+z[2]]||''; return ['중국 지사 리포트',`매장 VOC ${z[1]==='pos'?'좋은 점':'아쉬운 점'} ${+z[2]+1}위 ${esc(vocLb(lb))} · 구체 의견 ${z[4]==='1'?'언급 수':'내용'}`];}
  if(z=r.match(/^china_weekly[./]voc[./]overview[./](pos|neg)[./](\d+)[./](\w+)$/)){const lb=((P.cwvoc||{})[z[1]]||[])[+z[2]]||''; return ['중국 지사 리포트',`매장 VOC ${z[1]==='pos'?'좋은 점':'아쉬운 점'} ${+z[2]+1}위 ${esc(vocLb(lb))} · ${({n:'언급 수',ls:'해당 라이프스타일',ev:'구체 의견',label:'항목'})[z[3]]||esc(KX[z[3]]||'자료')}`];}
  if(z=r.match(/^china_weekly[./]voc[./](n_resp|n_shops|n_styles)$/)) return ['중국 지사 리포트',`매장 VOC ${({n_resp:'응답 수',n_shops:'응답 매장 수',n_styles:'대상 스타일 수'})[z[1]]}`];
  if(z=r.match(/^china_weekly[./](market_cat_month|market_cat_week|mlb_cat_month|mlb_cat_week)[./](\w+)$/)){const wk=P.cwwk||'최신 주'; const MZ={market_cat_month:'티몰 카테고리 최근 4주 매출',market_cat_week:'티몰 카테고리 주간 매출',mlb_cat_month:'MLB 이 카테고리 최근 4주 매출',mlb_cat_week:'MLB 이 카테고리 주간 매출'}; return ['중국 지사 리포트',`${wk} 한 주 리포트 · ${MZ[z[1]]} · ${({yoy:'전년 대비(%)',share:'티몰 카테고리 안 점유율(%)',share_pct:'티몰 카테고리 안 점유율(%)',amt:'매출',rank:'순위'})[z[2]]||esc(KX[z[2]]||'자료')}`];}
  if(z=r.match(/^china_weekly[./]insights[./]\d+[./](\w+)$/)) return ['중국 지사 리포트',`${esc(P.cwwk||'최신 주')} 주간 리포트 요점${z[1]==='title'?' (제목)':''}`];
  if(/^china_weekly/.test(r)) return ['중국 지사 리포트',esc(hp(r.replace(/^china_weekly[./]/,'')))];
  if(/^strategy\./.test(r)) return ['전략서','27FW 카테고리 전략서'];
  if(/^dna[./]/.test(r)) return ['회의 원문','MLB DNA 회의 기록'];
  if(m=r.match(/^voc_chn\.by_label\.([^/]+)\/(.+)\/(\w+)$/)) return ['중국 VOC',`${esc(AXN[m[1]]||m[1])} <b>${esc(m[2])}</b> · ${fl(m[3])}`];
  if(m=r.match(/^voc_chn\.dimensions\/(.+)\/(\w+)$/)) return ['중국 VOC',`항목 <b>${esc(m[1])}</b> · ${fl(m[2])}`];
  if(m=r.match(/^market\.musinsa\.reviews\.themes\/(.+)\/(\w+)$/)) return ['무신사 후기',`주제 <b>${esc(m[1])}</b> · ${fl(m[2])}`];
  if(m=r.match(/^market\.musinsa\.category_share[./](.+)$/)) return ['무신사',`세부 카테고리 점유(%) · ${esc(m[1].replace(/\//g,' · '))}`];
  {const DM={len:'기장',length2_nm:'기장',length_nm:'기장',fit:'핏',fit_info1:'핏',neck:'넥',neck_type:'넥',pattern:'패턴',design:'디자인',mat:'소재',material:'소재',color:'컬러',sleeve:'소매',tr_type:'트레이닝 유형',tr_mat:'트레이닝 소재',hd_type:'후드 유형',vfit:'핏',vlen:'기장',silhouette:'실루엣',collar:'칼라',neckline:'넥라인'}, dn=k=>DM[String(k).toLowerCase()]||esc(k); let y;
   const igs=(((P.meta||{}).seasons||{}).windows||{}).instagram, IGM=igs&&igs[0]?`${+igs[0].slice(5,7)}월~${+igs[1].slice(5,7)}월`:'판매 시즌';
   if(y=r.match(/^market\.musinsa\.vlm_dist[./](\w+)[./]dist[./](.+)$/)) return ['무신사',`무신사 상위 상품 VLM 라벨 · ${dn(y[1])} <b>${esc(VALK[y[2]]||String(y[2]).replace(/_/g,' '))}</b> 비중(%)`];
   if(y=r.match(/^market\.musinsa\.brands[./](.+?)[./](share_pct|median_price|goods|n|best_rank)$/)) return ['무신사',`브랜드 <b>${esc(y[1])}</b> · ${({share_pct:'판매 점수 점유율(%)',median_price:'가운데 판매가(원)',goods:'상위 상품 수',n:'상위 상품 수',best_rank:'최고 순위'})[y[2]]}`];
   if(y=r.match(/^market\.musinsa\.vlm_dist[./](\w+)[./]coverage_pct$/)) return ['무신사',`무신사 상위 상품 중 ${dn(y[1])} 라벨이 달린 비율(%)`];
   if(y=r.match(/^market\.musinsa\.top_goods[./](\d+)[./](\w+)$/)){const it=(P.market||{})['mu:'+y[1]], tg=(((P.musinsa||{}).top)||[]).find(g=>String(g.goods)===y[1]); return ['무신사',`상위 상품 ${it&&it.n?esc((it.b?it.b+' ':'')+it.n):(tg?esc((tg.brand?tg.brand+' ':'')+String(tg.name||'').split(' - ')[0]):y[1])} · ${({price:'가격(원)',best_rank:'최고 순위',rank:'순위',weeks:'랭킹에 오른 주 수',name:'이름'})[y[2]]||esc(KX[y[2]]||'자료')}`];}
   if(y=r.match(/^market\.musinsa\.month_category_share[./]([^./]+)[./](.+)$/)) return ['무신사',`${esc(y[1])} 월 무신사 카테고리 <b>${esc(y[2])}</b> 판매 점유(%)`];
   if(r==='market.musinsa.reviews.reviews') return ['무신사 후기','후기 수'];
   if(y=r.match(/^sns\.(accounts|season_posts|posts)$/)) return ['인스타그램',({accounts:'분석한 계정 수',season_posts:`인스타 ${IGM} 게시물 수`,posts:'분석한 게시물 수'})[y[1]]];
   if(r==='voc_chn.rows') return ['중국 VOC','VOC 응답 수'];
   if(r==='market.musinsa.goods') return ['무신사','상위 상품 수'];
   if(r==='market.musinsa.weeks'){const pr=(P.musinsa||{}).period||[]; return ['무신사',`랭킹 집계 주 수${pr.length===2?` (${esc(pr[0])} ~ ${esc(pr[1])})`:''}`];}
   if(r==='market.musinsa.mlb_in_ranking') return ['무신사','랭킹 안 MLB 상품 수'];
   if(r==='market.competitors.products') return ['경쟁사 카탈로그','수집 상품 수(개)'];
   if(r==='market.competitors.brands'||r==='market.competitors.n_brands') return ['경쟁사 카탈로그','브랜드 수'];
   if(y=r.match(/^market_items[./](.+)[./](price|qty)$/)){const it=(P.market||{})[y[1]]; return [it&&it.s?esc(it.s):'시장 상품',`${it&&it.n?esc((it.b?brName(it.b)+' ':'')+mName(it)):'상품'} ${y[2]==='price'?'가격(원)':'주간 판매 수량'}`];}
   if(y=r.match(/^market_items[./](.+)[./](best_rank|rank|points|score|weeks)$/)){const it=(P.market||{})[y[1]]; return [it&&it.s?esc(it.s):'시장 상품',`${it&&it.n?esc((it.b?brName(it.b)+' ':'')+mName(it)):'상품'} ${({best_rank:'최고 순위',rank:'순위',points:'판매 점수',score:'판매 점수',weeks:'랭킹에 오른 주 수'})[y[2]]}`];}
   if(y=r.match(/^market\.competitors\.(?:by_lifestyle[./]([^./]+)|all|brands[./](.+?))[./](\w+)[./]dist[./](.+)$/)) return ['경쟁사 카탈로그',`경쟁사 카탈로그 ${y[1]?'라이프스타일 '+esc(y[1])+' 상품':y[2]?'브랜드 '+esc(y[2])+' 상품':'전체 상품'} 중 ${dn(y[3])} <b>${esc(VALK[y[4]]||String(y[4]).replace(/_/g,' '))}</b> 비중(%)`];
   if(y=r.match(/^market\.competitors\.brands[./](.+?)[./]median_krw$/)) return ['경쟁사 카탈로그',`경쟁사 ${esc(y[1])} 가운데 가격(원)`];
   if(y=r.match(/^sns\.season[./](\w+)[./]dist[./](.+)$/)) return ['인스타그램',`인스타 ${IGM} 게시물 중 ${dn(y[1])} <b>${esc(VALK[y[2]]||String(y[2]).replace(/_/g,' '))}</b> 비중(%)`];
   if(y=r.match(/^sns\.before[./](\w+)[./]dist[./](.+)$/)) return ['인스타그램',`인스타 그 이전 게시물 중 ${dn(y[1])} <b>${esc(VALK[y[2]]||String(y[2]).replace(/_/g,' '))}</b> 비중(%)`];
   if(y=r.match(/^sns\.eng_median_season[./](\w+)[./](.+)$/)) return ['인스타그램',`인스타 ${IGW} ${dn(y[1])} <b>${esc(y[2])}</b> 게시물 반응(좋아요·댓글) 중앙값`];}
  if(m=r.match(/^market\.musinsa\.price_q\.p(\d+)$/)) return ['무신사',m[1]==='50'?'상위 상품 가격 중앙값(원)':`상위 상품 가격 ${m[1]}% 지점(원)`];
  if(m=r.match(/^market\.musinsa\.(.+)$/)) return ['무신사',esc(hp(m[1]))];
  if(m=r.match(/^market\.competitors\.(.+)$/)) return ['경쟁사 카탈로그',esc(hp(m[1]))];
  if(m=r.match(/^sns\.(.+)$/)) return ['인스타그램',esc(m[1].replace('eng_median_season',IGW+' 반응 중앙값').replace('share_season',IGW+' 비중(%)').replace('share_base','1~8월 비중(%)').split(/[./]/).map(x=>x.includes(' ')||x.includes('(')?x:hp(x)).join(' · '))];
  if(m=r.match(/^common_axes[./](.+?)[./]note$/)) return ['공통 기준 비교',`${esc(m[1])} 비교 참고값`];
  if(m=r.match(/^common_axes[./](.+?)[./](mlb_\w+|musinsa|instagram|competitors)[./](.+)$/)){const SQ=(P.meta&&P.meta.seasons)||{}, s1=SQ.sales||'26F', b1=(SQ.base_label||SQ.plan||'27F'); const SN={mlb_26f_sale:`MLB ${s1} 판매 비중`,mlb_27f_models:`MLB ${b1} RAW 모델 비중`,mlb_26f_models:`MLB ${s1} 모델 비중`,mlb_26f_st:`MLB ${s1} 판매율`,musinsa:'무신사 비중',instagram:'인스타 비중',competitors:'경쟁사 비중'};return ['공통 기준 비교',`${esc(m[1])} <b>${esc(BKD(m[1],m[3]))}</b> · ${SN[m[2]]||m[2]}(%)`]}
  if(m=r.match(/^md:(.+)$/)) return ['자료 요약표',`요약표 ${esc(m[1])}pcs`];
  if(r==='internal.avg.ly_cl_st_avg'||r==='internal/avg/ly_cl_st_avg') return ['사내 요약','전년 마감 평균 판매율(%)'];
  if(z=r.match(/^internal[./]label_fix[./](\d+)[./](\w+)$/)) return ['RAW 라벨 바로잡기',({raw:'RAW 원래 값',value:'계산에 쓴 값',part_cd:'품번',field:'항목'})[z[2]]||esc(z[2])];
  return ['자료',esc(hp(r))];}
function ev(list,o){ o=o||{}; list=(list||[]).filter(e=>!/eta2_cy$/.test(String(e.ref||''))); if(!list.length) return ''; const rows=list.map(e=>{const [g,w]=e.label&&e.src!=='web'?[esc(e.source||'자료'),esc(e.label)]:evInfo(e);return `<tr><td>${g}</td><td>${w}</td><td>${esc(/^TBA$/i.test(String(e.value))?'미입력':RV(e.value))}</td></tr>`}).join('');
  return `<details class="evt" ${o.open?'open':''}><summary>${o.label||'근거 숫자'} ${list.length}개 보기</summary><div class="tw"><table class="evx"><colgroup><col style="width:16%"><col style="width:56%"><col style="width:28%"></colgroup><tr><th style="text-align:left">출처</th><th style="text-align:left">무엇</th><th>값</th></tr>${rows}</table></div></details>`;}
// 근거에 나온 라벨의 판매 숫자 표(자료 묶음에서 그대로)
const RIX=(st,rg,raw)=>{const RCx=P.region_compare||{}, av=rg==='KOR'?RCx.kor_avg:RCx.chn_avg; return st!=null&&av?Math.round(Math.min(+st,100)/av*100)/100:raw};   // 조합 계산표(scale idx)와 같은 반올림
const AXR={}; P.axes.forEach(a=>a.rows.forEach(r=>AXR[a.key+'/'+r.value]=r));
function axisTable(list){ const seen=[]; (list||[]).forEach(e=>{const m=e.src==='pack'&&e.ref.match(/^internal\.axes\.([^/]+)\/(.+)\/[a-z0-9_]+$/); if(m&&m[2]!=='TBA'&&AXR[m[1]+'/'+m[2]]&&!seen.includes(m[1]+'/'+m[2]))seen.push(m[1]+'/'+m[2])});
  if(!seen.length) return ''; const c=v=>v==null?'':(v>=1.15?'p':(v<=0.85?'n':'')), x=v=>v==null?'–':fmt(v);
  const cell=(st,idx)=>st==null&&idx==null?'–':`<b class="${c(idx)}">${st==null?'–':fmt(st)+'%'}</b>${idx==null?'':`<div class="note">평균의 ${(+idx).toFixed(2)}배</div>`}`;
  const A0=P.avg||{};
  return `<div class="tw"><table class="axt"><tr><th style="text-align:left">라벨</th><th>26F 모델</th><th>26F 판매율<div class="note">전체 평균 ${fmt(A0.cy_st_avg)}%</div></th><th>25F 같은 주<div class="note">평균 ${fmt(A0.ly_sw_st_avg)}%</div></th><th>한국 26F<div class="note">한국 평균 ${fmt(A0.kor_st_avg)}%</div></th><th>중국 26F<div class="note">중국 평균 ${fmt(A0.chn_st_avg)}%</div></th><th>27F RAW 모델</th></tr>
  ${seen.map(k=>{const r=AXR[k],ax=k.split('/')[0];return `<tr><td style="text-align:left;white-space:nowrap"><span class="lbl">${esc(AXN[ax]||ax)}</span><br><b>${esc(RV(r.value))}</b></td><td>${x(r.cy_n)}</td><td>${cell(r.cy_st,r.cy_idx)}</td><td>${cell(r.ly_sw_st,r.ly_sw_idx)}</td><td>${cell(r.kor_st,RIX(r.kor_st,'KOR',r.kor_idx))}${r.kor_n!=null?`<div class="note">${r.kor_n}개 스타일</div>`:''}</td><td>${cell(r.chn_st,RIX(r.chn_st,'CHN',r.chn_idx))}${r.chn_n!=null?`<div class="note">${r.chn_n}개 스타일</div>`:''}</td><td>${x(r.ny_n)}</td></tr>`}).join('')}</table></div>
  <div class="note" style="margin-top:4px">'평균의 n배' = 그 라벨의 판매율 ÷ 같은 칸의 평균. 색은 초록 1.15배 이상, 빨강 0.85배 이하(눈에 띄는 차이만 칠함). 지역 표의 '강함·약함' 글자는 1.10배·0.90배 기준. 한국·중국은 각자 지역 평균과 비교.</div>`;}
// 자사 상품 카드 · 설명 카드
const ZH=[['连衣裙','원피스'],['半身裙','스커트'],['牛仔裙','데님 스커트'],['背心','나시'],['衬衫','셔츠'],['羽绒马甲','다운 베스트'],['马甲','베스트'],['女士','여성'],['女装','여성'],['女款','여성'],['女','여성'],['男士','남성'],['男款','남성'],['男','남성'],['情侣','커플'],['儿童','키즈'],['连帽','후드'],['卫衣','스웨트셔츠'],['夹克','재킷'],['外套','아우터'],['棒球服','야구 점퍼'],['棒球','야구'],['羽绒服','다운'],['羽绒','다운'],['马甲','베스트'],['毛衣','스웨터'],['针织衫','니트'],['针织','니트'],['开衫','카디건'],['冲锋衣','바람막이'],['防风','방풍'],['风衣','트렌치'],['皮衣','가죽 재킷'],['麂皮','스웨이드'],['仿毛绒','인조 퍼'],['摇粒绒','플리스'],['双面','양면'],['运动裤','트레이닝 팬츠'],['卫裤','스웨트 팬츠'],['阔腿','와이드'],['直筒','스트레이트'],['短裤','쇼츠'],['长裤','긴바지'],['裤','팬츠'],['半身裙','스커트'],['裙','스커트'],['T恤','티셔츠'],['短袖','반팔'],['长袖','긴팔'],['POLO衫','폴로 셔츠'],['衬衫','셔츠'],['宽松','루즈핏'],['修身','슬림핏'],['休闲','캐주얼'],['运动','스포츠'],['保暖','보온'],['加绒','기모'],['新品','신상'],['秋冬','가을·겨울'],['春夏','봄·여름'],['夏季','여름'],['冬季','겨울']];
function koName(s){s=String(s||''); if(!/[\u4e00-\u9fff]/.test(s)) return null; const hit=[]; ZH.forEach(([z,k])=>{const i=s.indexOf(z); if(i<0||hit.some(h=>h.z.includes(z))) return; hit.push({z,k,i})}); const ks=[]; hit.sort((a,b)=>a.i-b.i).forEach(h=>{if(!ks.includes(h.k)) ks.push(h.k)}); return ks.length?ks.join(' '):'중국 티몰 상품';}
const brName=b=>String(b||'').replace(/\s*[\/｜|]\s*[^\/｜|]*[\u4e00-\u9fff][^\/｜|]*$/,'');
const mName=m=>{const k=koName(m.n); return k?`${k} (원문 ${String(m.n).slice(0,12)}…)`:String(m.n||'')};
function mcard(id){const m=(P.market||{})[id]; if(!m) return ''; return `<a class="mc" href="${esc(m.u||'#')}" target="_blank" rel="noopener" title="${esc(m.b||'')} ${esc(m.n||'')}"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(m.i||'')}" alt="" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'noimg',textContent:'사진 없음 · 눌러서 원래 페이지'}))"><div class="t"><span class="sb ${esc(String(m.s).split(' ')[0])}">${esc(m.s==='브랜드'?'브랜드 카탈로그':m.s)}</span><div class="b">${esc(brName(m.b))}</div><div class="n">${esc(mName(m))}</div>${m.p?`<div class="p">${Math.round(m.p).toLocaleString()}원${m.q?` · 주간 ${Math.round(m.q).toLocaleString()}pcs`:''}</div>`:''}${(m.t||[]).length?`<div class="b">${esc(m.t.join(' · '))}</div>`:''}</div></a>`;}
function mcards(ids,head){ids=(ids||[]).filter(i=>(P.market||{})[i]); if(!ids.length) return ''; return `${head?`<div class="mch">${head}</div>`:''}<div class="mcs">${ids.map(mcard).join('')}</div>`;}
function traceHtml(tr){return (tr||[]).length?`<div class="mch">이 결정의 근거 — 앞의 분석 어디에서 나왔나</div><div class="trc">${tr.map(t=>`<span><b>${esc(String(t.from||'').replace(/AI 판단 I(\d+)/,(m0,k)=>{const x=(A.insights||[]).find(z=>z.id==='I'+k); return `부록 AI 판단 ${k}${x&&x.title?`(${String(x.title).slice(0,40)})`:''}`}))}</b> · ${esc(t.note||'')}</span>`).join('')}</div>`:'';}
let LAZY=true;
function pcard(c){const s=P.styles[c]; if(!s) return ''; const A0=P.avg||{}, f1=v=>ISACC&&typeof v==='number'&&Math.abs(v)<1000?v.toFixed(1):fmt(v), k=(v,a)=>v==null||!a?'':(v>=a*1.1?'p':(v<=a*0.9?'n':''));
  return `<button type="button" class="pc" data-pc="${esc(c)}"><img loading="${LAZY?'lazy':'eager'}" referrerpolicy="no-referrer" src="${esc(s.img||'')}" alt="" onerror="this.style.visibility='hidden'"><div class="n">${esc(s.nm||c)}</div><div class="c">${esc(c)}${s.tp?` · ${fmt(s.tp)}원`:''}</div>
  ${s.ny?`<div class="q">27F 기획 품번${s.sim&&!s.simx?` · 닮은 품번 ${esc(s.sim)}`:''}</div>`:`<div class="r3"><div>전체<b class="${k(s.st,A0.cy_st_avg)}">${f1(s.st)}%</b></div><div>한국<b class="${k(s.kst,A0.kor_st_avg)}">${s.kst==null?'–':f1(s.kst)+'%'}</b></div><div>중국<b class="${k(s.cst,A0.chn_st_avg)}">${s.cst==null?'–':f1(s.cst)+'%'}</b></div></div><div class="q">판매 ${fmt(s.sale)}pcs · 입고 ${fmt(s.stor)}pcs</div>`}</button>`;}
function pcards(codes,head){codes=(codes||[]).filter(c=>P.styles[c]); if(!codes.length) return ''; return `${head?`<div class="pcs-h">${head}</div>`:''}<div class="pcs">${codes.map(pcard).join('')}</div>`;}
function modelAssignments(plan){
 const rows=plan&&plan.rows;
 if(!rows||!rows.length) return '';
 return `<details class="evt"><summary>권고 모델별 지역 배정 ${rows.length}개 보기</summary>
 <p class="note">${esc(plan.note)}</p>
 <div class="tw"><table class="rgt"><tr><th scope="col">라이프스타일 · 핏</th><th scope="col">모델</th><th scope="col">지역</th><th scope="col">발주 전 확인</th></tr>
 ${rows.map(x=>`<tr><td>${esc(x.lifestyle)} · ${esc(x.fit)}</td>
 <td>${x.code?`<button class="opt" type="button" data-pc="${esc(x.code)}">${esc((P.styles[x.code]||{}).nm||x.code)} (${esc(x.code)})</button>`:`<b>${esc(x.name)}</b>`}</td>
 <td>${esc(x.regions.join(' · '))}</td><td>${esc(x.note||'')}</td></tr>`).join('')}</table></div></details>`;
}
if (A.region_assignments && $('#regionAssignments')) $('#regionAssignments').innerHTML=modelAssignments(A.region_assignments);
function codesFromEv(list){const out=[];(list||[]).forEach(e=>{const m=e.src==='pack'&&String(e.ref).match(/^internal\.styles\.(?:cy_all|top_st|bottom_st|best_qty)[./]([^/]+)/); if(m&&P.styles[m[1]]&&!P.styles[m[1]].ny&&!out.includes(m[1]))out.push(m[1])}); return out.slice(0,6);}
function whereUsed(c){const hits=new Set(); (function w(o,path){if(Array.isArray(o))o.forEach(v=>w(v,path));else if(o&&typeof o==='object'){for(const [kk,v] of Object.entries(o))w(v,path||kk)}else if(typeof o==='string'&&o.includes(c))hits.add(path)})(A,'');
  const NM={situation:'현재 상황',insights:'AI 판단',directions:'방향성',strategy:'전략',next_plan:'제안',bridge:'모델 수 변화표',decisions:'결정할 것',labels:'라벨 효율',sales:'판매'}; return [...hits].map(h=>NM[h]).filter(Boolean);}
let PCREG='ttl';
function scBlock(card,reg){const t={ord:0,inb:0,ac:0,stock:0,wk:0,wk1:0,wk2:0}; (card.colors||[]).forEach(c=>{(reg==='ttl'?['kr','cn','sea']:[reg]).forEach(r=>{const b=c[r]||{};Object.keys(t).forEach(k=>t[k]+=(b[k]||0))})}); t.st=t.inb?t.ac/t.inb:null; t.ws=t.wk>0?t.stock/t.wk:null; return t;}
function scHtml(c){const card=P.cards[c]; if(!card) return ''; const reg=PCREG, b=scBlock(card,reg), RN={ttl:'전체',kr:'한국',cn:'중국'};
  const pc=v=>v==null?'–':(v*100).toFixed(1)+'%', n=v=>v==null?'–':Math.round(v).toLocaleString();
  const rows=(card.colors||[]).map(col=>{const x=scBlock({colors:[col]},reg);return x.inb||x.ac?`<tr><td style="text-align:left"><b>${esc(col.color)}</b></td><td>${n(x.ord)}</td><td>${n(x.inb)}</td><td>${n(x.ac)}</td><td><b>${pc(x.st)}</b></td><td>${n(x.wk2)}</td><td>${n(x.wk1)}</td><td><b>${n(x.wk)}</b></td><td>${n(x.stock)}</td><td>${x.ws==null?'–':x.ws.toFixed(1)+'주'}</td></tr>`:''}).join('');
  return `<div class="sc"><div class="rt">${['ttl','kr','cn'].map(r=>`<button type="button" data-screg="${r}" data-sccode="${esc(c)}" class="${r===reg?'on':''}">${RN[r]}</button>`).join('')}</div>
  <div class="tiles"><div><div class="l">이번 주 판매</div><div class="v">${n(b.wk)}pcs</div><div class="c">1주 전 ${n(b.wk1)} · 2주 전 ${n(b.wk2)}</div></div><div><div class="l">누적 판매 / 입고</div><div class="v">${n(b.ac)}</div><div class="c">입고 ${n(b.inb)}pcs · 발주 ${n(b.ord)}</div></div>
  <div><div class="l">판매율</div><div class="v">${pc(b.st)}</div><div class="c">이번 주 ${b.inb?pc(b.wk/b.inb):'–'}</div></div><div><div class="l">재고</div><div class="v">${n(b.stock)}</div><div class="c">이번 주 속도로 ${b.ws==null?'–':b.ws.toFixed(1)+'주'} 버팀</div></div></div>
  <div class="tw" style="margin-top:10px"><table><tr><th style="text-align:left">컬러</th><th>발주</th><th>입고</th><th>누적 판매</th><th>판매율</th><th>2주 전</th><th>1주 전</th><th>이번 주</th><th>재고</th><th>재고 버팀</th></tr>${rows}</table></div>
  <div class="meta"><span>출시</span><span>한국 ${esc(card.launch_kor||'–')} · 중국 ${esc(card.launch_chn||'–')} · 첫 판매 ${esc(card.sale_dt_1st||'–')}</span><span>정가</span><span>${card.tag_kr?n(card.tag_kr)+'원':'–'}${card.tag_cn?' · 중국 '+n(card.tag_cn)+'위안':''}</span>
  <span>시즌 구분</span><span>${esc(card.sub_sesn||'–')} · ${esc(card.lifestyle||'')} · ${esc(card.fit||'')}</span><span>원단·협력사</span><span>${esc(card.fabric||'–')} · ${esc(card.vendor||'')}</span><span>혼용률</span><span>${esc(card.composition||'–')}</span></div>
  <p class="note" style="margin:6px 0 0">주간 대시보드 Style Description 자료(${esc((P.cards_src||{}).file||'')}, 기준 주 ${esc((P.cards_src||{}).cy_wk||'')}). 재고 버팀 = 재고 ÷ 이번 주 판매.</p></div>`;}
function nearest(c){const a=P.ny_labels[c]||{}; const keys=Object.keys(a).filter(k=>a[k]&&a[k]!=='TBA'&&AXN[k]); if(!keys.length) return [];
  return Object.entries(P.cy_labels).map(([cc,b])=>{const hit=keys.filter(k=>b&&b[k]===a[k]); return {c:cc,n:hit.length,hit}}).filter(x=>x.n>0&&P.styles[x.c]).sort((x,y)=>y.n-x.n||(P.styles[y.c].sale||0)-(P.styles[x.c].sale||0)).slice(0,3).map(x=>({...x,of:keys.length}));}
function openPC(c){const s=P.styles[c]; if(!s) return; const A0=P.avg||{}, lb=P.cy_labels[c]||P.ny_labels[c]||{}, card=P.cards[c];
  const LBN={RA:'터치감(Ra) — Lv1~2 매끈 · Lv4+ 요철',WEAVE:'조직',DENIER_YARN:'원사 굵기',SLOT1_NM:'시즌',SLOT2_NM:'원단',GRAPHIC:'그래픽',LIFESTYLE2_NM:'라이프스타일 2',FUNCTION:'기능',GU:'구김',sub_sesn:'세부 시즌',gender:'성별',lifestyle:'라이프스타일'};
  const rows=Object.entries(lb).filter(([k,v])=>v&&v!=='TBA'&&v!=='X'&&(AXN[k]||LBN[k])).map(([k,v])=>`<tr><td style="text-align:left;color:var(--ink2)">${esc(AXN[k]||LBN[k])}</td><td style="text-align:left"><b>${esc(v)}</b></td></tr>`).join('');
  const used=whereUsed(c); const sim=s.ny&&s.sim&&!s.simx&&P.styles[s.sim]?s.sim:null, simi=s.simx?null:s.simi;
  const aw=AIWHY[c]; const awh=aw?`<div style="background:${aw.k==='빼기'?'#ffe9e6':'#fff4e0'};border-radius:14px;padding:12px 14px;margin-bottom:14px"><b style="color:${aw.k==='빼기'?'#b42318':'#8a4b00'}">AI 판단 · ${aw.k==='빼기'?(NEWPLAN?(((P.meta||{}).seasons||{}).plan||'')+'에 잇지 않는 이유':'27F에서 빼는 이유'):'사양을 이렇게 바꾼다'}</b><div style="margin-top:6px;font-size:15px;line-height:1.55">${esc(aw.t)}</div><div class="note" style="margin-top:4px">변화표 단계: ${esc(aw.step)}</div></div>`:'';
  $('#mdlIn').innerHTML=awh+`<div class="top"><img referrerpolicy="no-referrer" src="${esc(s.img||(card&&card.img)||'')}" alt="" onerror="this.style.visibility='hidden'"><div><div class="note">${s.ny?'27F 기획 품번(RAW)':'26F 판매 품번'} · ${esc(c)}</div><h3 style="margin:4px 0 10px;font-size:20px">${esc(s.nm||c)}</h3>
   ${s.ny?`<p>정가 ${s.tp?fmt(s.tp)+'원':'미입력'} · 발주 한국 ${fmt(s.ok)} · 중국 ${fmt(s.oc)}<br>${sim?`닮은 26F 품번 <a href="#" data-pc="${esc(sim)}">${esc(sim)} ${esc(P.styles[sim].nm||'')} — 판매율 ${fmt(P.styles[sim].st)}% · 누르면 스타일 카드</a>`:(simi?`RAW 유사 스타일 ${esc(simi.part_cd)} ${esc(simi.prdt_nm||'')} (${esc(simi.sesn||'')}) — 판매율 ${fmt(simi.st)}% · 판매 ${fmt(simi.sale)}pcs`:(s.simx?`RAW 유사 스타일 칸의 ${esc(s.sim)}${P.styles[s.sim]?' '+esc(P.styles[s.sim].nm||''):''}은 라이프스타일·핏이 달라 참고(라벨 다름)로만 둡니다. 라벨이 가장 많이 겹치는 26F 품번을 아래에 보여 줍니다.`:'RAW의 유사 스타일 칸이 비어 있어, 라벨이 가장 많이 겹치는 26F 품번을 아래에 보여 줍니다.'))}</p>`
   :`<div class="nums"><div><div class="l">전체 판매율</div><div class="v">${fmt(s.st)}%</div><div class="c">${esc(((P.meta||{}).item_name||'').split(' (')[0]||'아이템')} 전체 평균 ${fmt(A0.cy_st_avg)}%</div></div><div><div class="l">한국 판매율</div><div class="v">${s.kst==null?'–':fmt(s.kst)+'%'}</div><div class="c">한국 평균 ${fmt(A0.kor_st_avg)}%</div></div><div><div class="l">중국 판매율</div><div class="v">${s.cst==null?'–':fmt(s.cst)+'%'}</div><div class="c">중국 평균 ${fmt(A0.chn_st_avg)}%</div></div></div>`}
   ${used.length?`<p class="note">이 상품이 나온 곳: ${used.join(' · ')}</p>`:''}</div></div>
   ${s.ny&&!sim&&!simi?(()=>{const nn=nearest(c);return nn.length?`<h4 style="margin:14px 0 6px">라벨이 가장 닮은 26F 품번 <span class="note" style="font-weight:400">(자동 비교 — 담당자 확인 필요)</span></h4><div class="tw"><table><tr><th style="text-align:left">26F 품번</th><th>겹치는 라벨</th><th>전체 판매율</th><th>한국</th><th>중국</th><th>판매</th></tr>${nn.map(x=>{const y=P.styles[x.c];return `<tr><td style="text-align:left"><a href="#" data-pc="${esc(x.c)}">${esc(y.nm||x.c)} ${esc(x.c)}</a></td><td>${x.n}/${x.of}<div class="note">${x.hit.map(k=>esc(AXN[k])).slice(0,5).join('·')}</div></td><td><b>${fmt(y.st)}%</b></td><td>${y.kst==null?'–':fmt(y.kst)+'%'}</td><td>${y.cst==null?'–':fmt(y.cst)+'%'}</td><td>${fmt(y.sale)}pcs</td></tr>`}).join('')}</table></div>`:''})():''}
   <div id="scBox">${card?scHtml(c):(s.ny?'':`<p class="note">스타일 카드 자료 없음 — 판매 ${fmt(s.sale)}pcs · 입고 ${fmt(s.stor)}pcs · 최근 한 주 ${fmt(s.wk)}pcs</p>`)}</div>
   ${rows?`<h4 style="margin:16px 0 6px">라벨</h4><div class="tw"><table>${rows}</table></div>`:''}`;
  $('#mdl').classList.add('on');}
document.addEventListener('click',e=>{const n=e.target.closest('[data-new]'); if(!n) return; const x=(window.__NEW||[])[+n.dataset.new]; if(!x) return;
  $('#mdlIn').innerHTML=`<div style="background:#e3f2ff;border-radius:14px;padding:12px 14px;margin-bottom:14px"><b style="color:#0058b0">AI 판단 · 27F RAW에 새로 들어간 모델</b><div style="margin-top:6px;font-size:15px;line-height:1.55">${esc(x.why||'—')}</div></div>
   <h3 style="margin:0 0 6px">${esc(x.nm)}</h3><div class="note">닮은 MLB 품번 ${esc(x.like||'—')} · 바뀌는 라벨 ${esc(Object.entries(x.lb||{}).filter(([k,v])=>AXN[k]&&v&&v!=='TBA').slice(0,6).map(([k,v])=>AXN[k]+' '+v).join(' · '))}</div>
   ${mcards(x.refs,'이 모델이 겨냥하는 시장 상품 · 누르면 원래 페이지')}${x.like?`<div style="margin-top:10px">${pcards([x.like],'출발점이 되는 MLB 품번')}</div>`:''}`;
  $('#mdl').classList.add('on');});
document.addEventListener('click',e=>{const r=e.target.closest('[data-screg]'); if(r){PCREG=r.dataset.screg; $('#scBox').innerHTML=scHtml(r.dataset.sccode);}});
document.addEventListener('click',e=>{const b=e.target.closest('[data-pc]'); if(b){e.preventDefault();openPC(b.dataset.pc);return} if(e.target.id==='mdl'||e.target.closest('#mdl .x'))$('#mdl').classList.remove('on')});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#mdl').classList.remove('on')});
function fig(c){const s=P.styles[c]||{};return `<figure data-pc="${esc(c)}" title="${esc(c)} ${esc(s.nm)} · 누르면 스타일 카드"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(s.img||'')}" alt="" onerror="this.style.visibility='hidden'"><figcaption><span>${esc(s.nm||c)}${s.st!=null?` · ${fmt(s.st)}%`:''}</span><i>${esc(c)}</i></figcaption></figure>`}
function thumbs(codes,o){ o=o||{}; if(!codes||!codes.length) return ''; const mx=o.max||12, a=codes.slice(0,mx), b=codes.slice(mx);
  return `<div class="thumbs ${o.lg?'lg':''}">${a.map(fig).join('')}${b.length?`<details><summary>+ ${b.length}개 더 보기</summary><div class="thumbs ${o.lg?'lg':''}">${b.map(fig).join('')}</div></details>`:''}</div>`;}
// 제안별 실제 변화(모델 수 변화표 기준)
const PL=Object.fromEntries((A.next_plan||[]).map(p=>[p.id,p])), B=A.bridge||{start:0,end:0,steps:[]}, REAL={};
(B.steps||[]).forEach(s=>{const r=REAL[s.plan_id]=REAL[s.plan_id]||{out:[],inn:0,adds:[],spec:[]}; (s.remove||[]).forEach(c=>r.out.push(c)); if(s.delta>0){r.inn+=s.delta;r.adds.push(s)} if(!s.delta)r.spec.push(s);});
function chg(id){const r=REAL[id]; if(!r||(!r.out.length&&!r.inn)) return `<span class="chg">모델 수 그대로${r&&r.spec.length?' · 사양만 변경':''}</span>`;
  return `<span class="chg">${r.out.length?`<span class="o">빼기 ${r.out.length}개</span>`:''}${r.inn?`<span class="i">새로 넣기 ${r.inn}개</span>`:''}</span>`;}
const pname=p=>esc(p.name||p.target);
// HERO
$('#kpis').innerHTML=(A.kpis||[]).map(k=>`<div class="kpi ${k.tone||''}" title="${esc((k.evidence||[]).map(e=>e.ref+' = '+e.value).join('\n'))}"><div class="l">${esc(k.label)}</div><div class="v">${esc(k.value)}</div><div class="s">${esc(k.sub||'')}</div></div>`).join('');
if(A.verdict){$('#vd').innerHTML=`<div><b>근거</b><span>${esc(A.verdict.because)}</span></div><div class="w"><b>주의</b><span>${esc(A.verdict.watch)}</span></div>`}
// SUMMARY
$('#sum').innerHTML=`<ol class="sum2">${(A.summary||[]).map(s=>`<li><div>${esc(s.text)} <span class="chip st-${esc(s.strength)}">근거 ${esc(s.strength)}</span>${axisTable(s.evidence)?`<div style="margin-top:8px">${axisTable(s.evidence)}</div>`:''}${ev(s.evidence)}</div></li>`).join('')}</ol>`;
// DECISIONS
const KEY='catai-'+A.item+'-'+A.as_of; let picks={}; try{picks=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
function relRow(id){const p=PL[id]; if(!p) return ''; const r=REAL[id]||{out:[],adds:[],spec:[]};
  return `<details class="rel"><summary><span class="chip a-${esc(p.action)}">${esc(p.action)}</span> ${pname(p)} ${chg(id)}</summary><div class="in2"><div>${esc(p.plain||p.why)}</div>
  ${r.out.length?`<div class="lbl" style="margin:8px 0 4px">빼는 모델</div>${thumbs(r.out,{max:8})}`:''}${r.adds.map(s=>`<div class="addbox" style="margin-top:8px"><b>새로 넣기 ${s.delta}개</b> — ${esc(s.add_note||s.label)}</div>`).join('')}
  <div style="margin-top:8px"><a href="#${esc(id)}">이 제안 자세히 보기 →</a></div></div></details>`;}
function decVol(d,o){const DX=((P.alloc||{}).dec||{})[d.id]||{}, r=((P.alloc||{}).life||{})._plan, od=(d.options_detail||[]).find(z=>z.label===o)||{};
  if(DX[o]) return {e:DX[o],k:'calc'}; if(!(od.cells||[]).length&&o===d.recommend&&r) return {e:r,k:'plan'}; return {e:null,k:'none'};}
function decRows(d){const r=((P.alloc||{}).life||{})._plan, n0=v=>v==null?'–':Math.round(v).toLocaleString(), cur=picks[d.id]||d.recommend, OD=d.options_detail||[];
  const dd=(a,b,o)=>a==null||b==null?'':(Math.round(a-b)===0?(o===d.recommend?'맨 위 계획이 이 안의 물량':'모델 수만 다르고 계산식 물량은 같음'):`맨 위 계획 대비 <b class="${a>b?'up':'dn'}">${(a-b>0?'+':'')}${Math.round(a-b).toLocaleString()}pcs</b>`);
  return `<div class="dopth"><span></span><span>선택지</span><span>${esc(((P.meta||{}).seasons||{}).plan||'')} 물량</span><span>이 안을 고르면 바뀌는 것</span></div><div class="doptl">${(d.options||[]).map(o=>{const od=OD.find(z=>z.label===o)||{}, dv=decVol(d,o), e=dv.e;
    return `<button class="dopt ${o===d.recommend?'rec':''} ${o===cur?'on':''}" data-d="${esc(d.id)}" data-o="${esc(o)}"><span class="rd"></span>
    <span class="ol">${esc(o)}${o===d.recommend?'<span class="chip">권고</span>':''}</span>
    <span class="oq">${e?`<b>${n0(e.total)}pcs</b><span class="note">${dv.k==='plan'?'맨 위 계획이 이 안의 물량':dd(e.total,r&&r.total,o)}</span><span class="note">한국 ${n0(e.KOR)} · 중국 ${n0(e.CHN)}</span>${e.keep?`<span class="note">${e.keep==='all'?'기준 발주 전체 그대로':'그 조합만 기준 발주로 되돌린 물량'}</span>`:''}`:'<span class="note">계산식 물량 없음 — 설명 참고</span>'}</span>
    <span class="oe">${esc(od.effect||'')}</span></button>`}).join('')}</div>`;}
function decAct(d){const cur=picks[d.id]||d.recommend, od=(d.options_detail||[]).find(z=>z.label===cur)||{}; if(!(od.actions||[]).length) return '';
  return `<div class="dact"><div class="lbl">${picks[d.id]?'고른 안':'권고안'}(${esc(cur)})을 고르면 할 일</div><table class="kct"><tr><th>언제</th><th>누가</th><th>무엇을</th></tr>${od.actions.map(a=>`<tr><td>${esc(a.when||'')}</td><td>${esc(a.who||'')}</td><td>${esc(a.what||'')}</td></tr>`).join('')}</table></div>`;}
function renderDec(){ const open=new Set([...document.querySelectorAll('#dec details.rel[open]')].map(d=>d.dataset.k));
  $('#dec').innerHTML=(A.decisions||[]).map((d,i)=>`<div class="card dec"><div class="lbl">결정 ${i+1}</div>
  <div class="dq">${esc(d.question)}</div>
  <div class="dwhy note"><b>권고 이유</b> ${esc(d.why)}</div>
  ${decRows(d)}${decAct(d)}
  ${(d.products||[]).length?`<div style="margin-top:10px">${pcards(d.products,'이 결정에 나온 MLB 상품')}</div>`:''}
  ${(d.plan_ids||[]).length?`<details class="evt" style="margin-top:8px"><summary>이 결정에 걸린 제안 ${(d.plan_ids||[]).length}개</summary>${(d.plan_ids||[]).map(relRow).join('')}</details>`:''}</div>`).join('');
  document.querySelectorAll('#dec .card').forEach((c,i)=>c.querySelectorAll('details.rel').forEach((x,j)=>{x.dataset.k=i+'-'+j;if(open.has(x.dataset.k))x.open=true}));
  document.querySelectorAll('#dec .dopt[data-d]').forEach(b=>b.onclick=()=>{picks[b.dataset.d]=(b.dataset.o===((A.decisions||[]).find(z=>z.id===b.dataset.d)||{}).recommend)?undefined:b.dataset.o;try{localStorage.setItem(KEY,JSON.stringify(picks))}catch(e){};renderDec()});}
renderDec();
$('#copy').onclick=()=>{const t=(A.decisions||[]).map((d,i)=>{const c=picks[d.id]||d.recommend, od=(d.options_detail||[]).find(x=>x.label===c); return `결정 ${i+1}. ${d.question}\n  → 선택: ${picks[d.id]||'(미선택 — 권고안 기준)'} / 권고: ${d.recommend}`+(od&&(od.actions||[]).length?'\n'+od.actions.map(a=>`    · ${a.when||''} ${a.who||''}: ${a.what||''}`).join('\n'):'')}).join('\n');
  navigator.clipboard&&navigator.clipboard.writeText(`[${A.item} 27FW 구성 결정] 기준 ${A.as_of}\n`+t).then(()=>{$('#copy').textContent='복사됨 ✓';setTimeout(()=>$('#copy').textContent='선택 내용 복사',1500)})};
// PLAN
$('#plan').innerHTML=(A.next_plan||[]).map(p=>{const r=REAL[p.id]||{out:[],adds:[],spec:[]}; const at=axisTable(p.evidence);
 return `<div class="card plan" id="${esc(p.id)}"><div><span class="chip a-${esc(p.action)}">${esc(p.action)}</span> ${p.strength?`<span class="chip st-${esc(p.strength)}">근거 ${esc(p.strength)}</span> `:''}${chg(p.id)}</div>
  <div><div class="pname">${pname(p)}</div>${p.name?`<div class="lbl">라벨: ${esc(p.target)}</div>`:''}</div>
  <div class="plan2"><div>
   <div class="plain">${esc(p.plain||p.why)}</div>
   ${r.out.length?`<h4>빼는 모델 ${r.out.length}개</h4>${thumbs(r.out,{max:12})}`:''}
   ${r.adds.map(s=>`<div class="addbox" style="margin-top:12px"><b>새로 넣기 ${s.delta}개</b> — ${esc(s.add_note||s.label)}</div>`).join('')}
   ${r.spec.map(s=>`<div class="note" style="margin-top:10px"><b>수는 그대로</b> — ${esc(s.label.replace(/\(수 변동 없음\)/,''))}${s.add_note?`: ${esc(s.add_note)}`:''}</div>`).join('')}
   ${p.refs&&p.refs.length?`<h4>시장에서 참고한 상품</h4><div class="thumbs">${p.refs.slice(0,6).map(imgFig).join('')}</div>`:''}
  </div><div>
   ${p.why?`<h4>근거</h4><div>${esc(p.why)}</div>`:''}
   ${at?`<h4>근거에 나온 라벨의 판매 숫자</h4>${at}`:''}
   ${p.risk?`<h4>주의할 점</h4><div>${esc(p.risk)}</div>`:''}
   ${p.models_now!=null&&p.models_reco!=null?`<h4>이 라벨에 해당하는 27F RAW 모델 전체</h4><div class="note">지금 ${fmt(p.models_now)}개 → 권고 후 ${fmt(p.models_reco)}개. 다른 제안에서 빠지는 모델도 포함한 숫자라 위의 "빼기·넣기"와 다를 수 있습니다.</div>`:''}
   ${(p.gap_ids||[]).length?`<h4>관련 부족한 점</h4><div>${p.gap_ids.map(g=>{const x=(A.gaps||[]).find(y=>y.id===g);return `<a href="#${g}">${esc(x?x.title:g)}</a>`}).join(' · ')}</div>`:''}
   ${ev(p.evidence,{label:'근거 전체'})}
   ${traceHtml(p.trace)}${mcards(p.cites,'이 제안이 겨냥하는 시장 상품')}
   ${p.styles_27f&&p.styles_27f.length?`<details class="evt"><summary>해당 27F RAW 품번 ${p.styles_27f.length}개 보기</summary><div style="margin-top:8px">${thumbs(p.styles_27f,{max:40})}</div></details>`:''}
  </div></div></div>`}).join('');
// 모델 수 변화표
{ let run=B.start; const mv=(B.steps||[]).filter(s=>s.delta), sp=(B.steps||[]).filter(s=>!s.delta);
 const nOut=mv.filter(s=>s.delta<0).reduce((a,s)=>a-s.delta,0), nIn=mv.filter(s=>s.delta>0).reduce((a,s)=>a+s.delta,0);
 if(NEWPLAN){ const keepN=B.start-nOut, adds=(B.steps||[]).flatMap(s=>s.add||[]);
  $('#bridge').innerHTML=`<div class="card"><h3 style="margin-top:0">제안 구성 내역 <span class="note" style="font-weight:400">${esc(((P.meta||{}).seasons||{}).plan||'')} 기획 RAW가 아직 없어, 가장 최근 같은 계절 구성(${esc(((P.meta||{}).seasons||{}).base_label||'')})을 출발점으로 새로 짠 제안입니다</span></h3>
   <div class="big"><span class="n">${keepN}<small>개 · 출발점에서 이어가는 모델</small></span><span class="ar">+</span><span class="n" style="color:var(--blue)">${adds.length}<small>개 · 신규 제안</small></span><span class="ar">=</span><span class="n">${B.end}<small>개 · 제안 구성</small></span></div>
   <h4 style="margin:12px 0 6px">신규 제안 ${adds.length}개</h4><div class="grid g2">${adds.map(a=>`<div class="card" style="box-shadow:none!important;border:1px solid var(--line)!important"><b>${esc(a.name)}</b><p style="margin:6px 0">${esc(a.why||'')}</p>${mcards(a.ref_market,'겨냥하는 시장 상품')}</div>`).join('')}</div></div>`;
 } else
 $('#bridge').innerHTML=`<div class="card"><div class="big"><span class="n">${B.start}<small>개 · 지금 27F RAW</small></span><span class="ar">→</span><span class="n" style="color:var(--blue)">${B.end}<small>개 · 권고</small></span>
  <span class="chg"><span class="o">빼기 ${nOut}개</span><span class="i">새로 넣기 ${nIn}개</span></span>${P.strategy?`<span class="note">전략서 목표 모델 수 ${esc(String(P.strategy.size).replace(/M$/,'개'))} (${esc(String(P.strategy.size_sub||'').replace(/(\d+)M/g,'$1개'))})</span>`:''}</div>
  <p class="note" style="margin:0 0 6px">한 모델은 한 번만 셉니다. 사진 아래 %는 26F 판매율(26F에 없던 신규 모델은 표시 없음).</p>
  ${mv.map(s=>{run+=s.delta;const p=PL[s.plan_id];return `<div class="step"><div><div class="t">${esc(s.label)}</div>
   <div class="d" style="color:${s.delta<0?'var(--neg)':'var(--blue)'}">${s.delta>0?'+':'−'}${Math.abs(s.delta)}개 <span class="note" style="font-weight:400">→ ${run}개</span></div>
   ${p?`<div class="note" style="margin-top:6px">${esc(p.plain||'')}</div><a class="note" href="#${esc(s.plan_id)}" style="color:var(--blue)">이유 자세히 →</a>`:''}</div>
   <div>${(s.remove||[]).length?thumbs(s.remove,{lg:1,max:16}):''}${s.delta>0?`<div class="addbox"><b>새로 넣는 모델 ${s.delta}개</b><br>${esc(s.add_note||'')}</div>`:''}</div></div>`}).join('')}
  ${sp.length?`<div class="step" style="display:block"><div class="t">모델 수는 그대로, 사양만 바꾸는 것</div><ul style="margin:8px 0 0;padding-left:20px">${sp.map(s=>`<li>${esc(s.label.replace(/\(수 변동 없음\)/,''))}${s.add_note?` <span class="note">— ${esc(s.add_note)}</span>`:''} ${s.plan_id?`<a class="note" href="#${esc(s.plan_id)}" style="color:var(--blue)">자세히 →</a>`:''}</li>`).join('')}</ul></div>`:''}</div>`;}
// 27F 매트릭스: 지금 RAW vs AI 제안
{ const RM=new Set(), MODN={}, NEW=[];
 (B.steps||[]).forEach(s=>{(s.remove||[]).forEach(c=>RM.add(c));(s.modify||[]).forEach(c=>MODN[c]=s.modify_note||'사양 변경');
  (s.add||[]).forEach(a=>{const base=(a.like&&(P.ny_labels[a.like]||P.cy_labels[a.like]))||{};NEW.push({nm:a.name,like:a.like,ref:(a.ref_market||[])[0],refs:a.ref_market||[],why:a.why||'',lb:Object.assign({},base,a.labels||{})})})});
 const IT=P.ny_codes.map(c=>({c,nm:(P.styles[c]||{}).nm||c,img:(P.styles[c]||{}).img,lb:P.ny_labels[c]||{},st:RM.has(c)?'out':(MODN[c]?'mod':'keep'),note:MODN[c]}))
   .concat(NEW.map((n,ix)=>{const imgs=(n.refs||[]).map(r=>((P.market||{})[r]||{}).i).filter(Boolean).concat([(P.styles[n.like]||{}).img].filter(Boolean));return {c:null,nm:n.nm,img:imgs[0],alt:imgs.slice(1),newix:ix,lb:n.lb,st:'new',note:'신규 모델 · 누르면 AI 판단'}}));
 window.__NEW=NEW;
 const dims=P.mx_dims, dn=Object.fromEntries(dims.map(d=>[d[0],d[1]]));
 const nv=d=>new Set(P.ny_codes.map(c=>(P.ny_labels[c]||{})[d]||'TBA')).size, tb=d=>P.ny_codes.filter(c=>!((P.ny_labels[c]||{})[d])||(P.ny_labels[c]||{})[d]==='TBA').length/Math.max(1,P.ny_codes.length);
 const yDef=(dims.find(d=>d[0]===(((P.meta||{}).item==='DJ')?'PRDT_WEIGHT':'FIT_INFO1'))||[])[0]||(dims.filter(d=>d[0]!=='lifestyle'&&nv(d[0])>=2&&nv(d[0])<=7&&tb(d[0])<0.3).sort((a,b)=>b[2]-a[2])[0]||dims.filter(d=>d[0]!=='lifestyle')[0]||dims[0]||[])[0];
 const S={x:dn.lifestyle?'lifestyle':(dims[0]||[])[0],y:yDef,mode:NEWPLAN?'ai':'both'};
 const val=(it,d)=>{const v=it.lb[d];return v==null||v===''?'TBA':String(v)};
 const coll=new Intl.Collator('ko',{numeric:true}), srt=a=>a.sort((p,q)=>(p==='TBA')-(q==='TBA')||coll.compare(p,q));
 const inNow=it=>it.st!=='new', inAi=it=>it.st!=='out';
 const ixc=v=>v==null?'z':(v>=1.15?'p':(v<=0.85?'n':'z'));
 const ixs=(d,v)=>{const r=AXR[d+'/'+v]; return r&&r.cy_idx!=null?`<div class="ix ${ixc(r.cy_idx)}">26F 평균의 ${(+r.cy_idx).toFixed(2)}배</div>`:`<div class="ix z">26F 판매 없음</div>`};
 function draw(){ const xs=srt([...new Set(IT.map(i=>val(i,S.x)))]), ys=srt([...new Set(IT.map(i=>val(i,S.y)))]);
  const cell=(x,y)=>IT.filter(i=>(x==null||val(i,S.x)===x)&&(y==null||val(i,S.y)===y));
  const n=(l,f)=>l.filter(f).length, dd=(a,b)=>b===a?'':`<span class="d ${b<a?'o':'i'}">${b>a?'+':'−'}${Math.abs(b-a)}</span>`;
  const numT=(ai)=>`<div class="card" style="padding:16px"><div style="font-weight:700;margin-bottom:6px">${ai?`${NEWPLAN?'AI 제안 구성':'AI 추천'} <span style="color:var(--blue)">${n(IT,inAi)}개</span>`:`지금 27F RAW ${n(IT,inNow)}개`}</div><div class="tw"><table class="mxn"><tr><th>${esc(dn[S.y])} ＼ ${esc(dn[S.x])}</th>${xs.map(x=>`<th>${esc(x)}</th>`).join('')}<th class="tot">합계</th></tr>
   ${ys.map(y=>`<tr><td><b style="font-size:13px">${esc(y)}</b></td>${xs.map(x=>{const l=cell(x,y),a=n(l,inNow),b=n(l,inAi),v=ai?b:a;return `<td style="background:color-mix(in srgb,${ai?'var(--blue)':'#8e8e93'} ${Math.min(34,v*3.2)}%,transparent)">${v?`<b>${v}</b>`:'<span class="lbl">·</span>'}${ai&&!NEWPLAN?dd(a,b):''}</td>`}).join('')}<td class="tot">${(()=>{const l=cell(null,y),a=n(l,inNow),b=n(l,inAi);return (ai?b:a)+(ai&&!NEWPLAN?dd(a,b):'')})()}</td></tr>`).join('')}
   <tr><td class="tot">합계</td>${xs.map(x=>{const l=cell(x,null),a=n(l,inNow),b=n(l,inAi);return `<td class="tot">${ai?b:a}${ai&&!NEWPLAN?dd(a,b):''}</td>`}).join('')}<td class="tot"><b>${ai?n(IT,inAi):n(IT,inNow)}</b></td></tr></table></div></div>`;
  const TAG=NEWPLAN?(S.mode==='now'?{out:'28S 미반영'}:{new:'신규 제안'}):{out:'빼기',new:'신규',mod:'사양'};
  const mi=i=>(i.url?`<a href="${esc(i.url)}" target="_blank" rel="noopener" style="display:block">`:'')+`<div class="mi ${NEWPLAN?(S.mode==='now'?(i.st==='out'?'nout':''):(i.st==='new'?'new':'')):(S.mode==='now'?'':i.st)}" ${i.newix!=null?`data-new="${i.newix}"`:(!i.url&&i.c?`data-pc="${esc(i.c)}"`:'')} title="${esc(i.nm)}${i.c?' · '+esc(i.c):''}${i.note?' · '+esc(i.note):''}"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(i.img||'')}" data-alt="${esc((i.alt||[]).join('|'))}" alt="" onerror="const a=(this.dataset.alt||'').split('|').filter(Boolean);if(a.length){this.dataset.alt=a.slice(1).join('|');this.src=a[0]}else{this.style.visibility='hidden'}">${(NEWPLAN||S.mode!=='now')&&TAG[i.st]?`<span${i.st==='out'&&NEWPLAN?' style="background:#8e8e93"':''}>${TAG[i.st]}</span>`:''}</div>`+(i.url?'</a>':'');
  const show=i=>S.mode==='now'?inNow(i):(S.mode==='ai'?inAi(i):true);
  const cnt=l=>{const a=n(l,inNow),b=n(l,inAi);return S.mode==='now'?`${a}개`:(S.mode==='ai'?`${b}개`:(a===b?`${a}개`:`${a} → <b style="color:${b<a?'var(--neg)':'var(--blue)'}">${b}개</b>`))};
  const ord={keep:0,mod:1,new:2,out:3};
  $('#mx').innerHTML=`<div class="mxc"><span>가로</span><select id="mxX">${dims.map(d=>`<option value="${d[0]}" ${d[0]===S.x?'selected':''}>${esc(d[1])}</option>`).join('')}</select>
   <span>세로</span><select id="mxY">${dims.map(d=>`<option value="${d[0]}" ${d[0]===S.y?'selected':''}>${esc(d[1])}</option>`).join('')}</select><button class="opt" id="mxSw" style="padding:5px 12px;font-size:13px">⇄ 축 바꾸기</button>
   <span class="note">카테고리 분석의 PLAN 매트릭스와 같은 방식(27F RAW 라벨 기준)입니다.</span></div>
   <div class="mxpair">${NEWPLAN?numT(S.mode!=='now'):numT(false)+numT(true)}</div>
   <div class="card" style="padding:16px"><div class="mxc" style="justify-content:space-between">${NEWPLAN?`<div class="seg">${[['ai',(((P.meta||{}).seasons||{}).plan||'')+' 제안 구성'],['now',(((P.meta||{}).seasons||{}).base||'')+' 구성(참고)']].map(m=>`<button data-m="${m[0]}" class="${S.mode===m[0]?'on':''}">${m[1]}</button>`).join('')}</div>`:`<div class="seg">${[['both','바뀌는 것 표시'],['now','지금 27F RAW'],['ai','AI 제안만']].map(m=>`<button data-m="${m[0]}" class="${S.mode===m[0]?'on':''}">${m[1]}</button>`).join('')}</div>`}
    ${NEWPLAN?(S.mode==='now'?`<div class="mxlg" style="margin:0"><span><i style="border:2px solid #8e8e93"></i>회색 = ${esc(((P.meta||{}).seasons||{}).plan||'')} 제안에 잇지 않는 모델(누르면 이유)</span></div>`:`<div class="mxlg" style="margin:0"><span><i style="border:2px dashed var(--blue)"></i>신규 제안 모델(겨냥 시장 상품 사진 · 누르면 AI 판단)</span></div>`):`<div class="mxlg" style="margin:0"><span><i style="border:2px solid var(--neg)"></i>빼는 모델</span><span><i style="border:2px dashed var(--blue)"></i>새로 넣는 모델(참고 상품 사진)</span><span><i style="border:2px solid var(--warn)"></i>사양만 변경</span></div>`}<div class="seg" id="mxSz">${[['fit','한 판에 맞춤'],['l','크게']].map(m=>`<button data-sz="${m[0]}" class="${(S.sz||'fit')===m[0]?'on':''}">${m[1]}</button>`).join('')}<button id="mxFs">${S.fs?'전체 화면 닫기':'전체 화면'}</button></div></div>
   <div class="tw mxw" id="mxw"><table class="mxt"><thead><tr><th class="rh"><span class="lbl">${esc(dn[S.y])} ↓ · ${esc(dn[S.x])} →</span></th>${xs.map(x=>`<th><div class="ax">${esc(x)} <span class="cn">${cnt(cell(x,null))}</span></div>${ixs(S.x,x)}</th>`).join('')}</tr></thead>
   <tbody>${ys.map(y=>`<tr><th class="rh"><div class="ax">${esc(y)}</div><div class="cn">${cnt(cell(null,y))}</div>${ixs(S.y,y)}</th>${xs.map(x=>{const l=cell(x,y).filter(show).sort((p,q)=>ord[p.st]-ord[q.st]);return `<td>${l.length?`<div class="ch">${cnt(cell(x,y))}</div><div class="mxi">${l.map(mi).join('')}</div>`:''}</td>`}).join('')}</tr>`).join('')}</tbody></table></div>
   <p class="note" style="margin:8px 0 0">사진을 누르면 스타일 카드(판매·라벨·닮은 26F 품번)가 열립니다. 머리글의 "26F 평균의 n배"는 그 라벨의 26F 판매율 ÷ 전체 평균입니다.</p></div>`;
  $('#mxX').onchange=e=>{S.x=e.target.value;if(S.x===S.y)S.y=(dims.find(d=>d[0]!==S.x)||[])[0];draw()}; $('#mxY').onchange=e=>{S.y=e.target.value;if(S.x===S.y)S.x=(dims.find(d=>d[0]!==S.y)||[])[0];draw()};
  $('#mxSw').onclick=()=>{[S.x,S.y]=[S.y,S.x];draw()};
  document.querySelectorAll('#mxSz [data-sz]').forEach(b=>b.onclick=()=>{S.sz=b.dataset.sz;draw()}); $('#mxFs').onclick=()=>{S.fs=!S.fs;draw()};
  const card=$('#mxw').closest('.card'); card.classList.toggle('mxfull',!!S.fs); document.body.style.overflow=S.fs?'hidden':'';
  const fitMx=()=>{const w=$('#mxw'); if(!w) return; if(S.sz==='l'){w.style.setProperty('--mi','80px');return}
    let sz=64; w.style.setProperty('--mi',sz+'px'); const t=w.querySelector('table');
    while(sz>26&&t.scrollHeight>w.clientHeight+2){sz-=2; w.style.setProperty('--mi',sz+'px');}};
  requestAnimationFrame(fitMx); window.onresize=fitMx; document.querySelectorAll('#mx .seg button[data-m]').forEach(b=>b.onclick=()=>{S.mode=b.dataset.m;draw()}); }
 if(dims.length>=2) draw();
 // 구성 효율: 26F 라벨별 판매율(평균 대비)을 모델 수로 가중한 단순 계산
 const ef=dims.filter(d=>d[2]>=0.08).sort((a,b)=>b[2]-a[2]).slice(0,6).map(d=>{const m=f=>{const l=IT.filter(f).map(i=>(AXR[d[0]+'/'+val(i,d[0])]||{}).cy_idx).filter(v=>v!=null);return l.length?l.reduce((a,b)=>a+b,0)/l.length:null};return {n:d[1],a:m(inNow),b:m(inAi)}}).filter(x=>x.a!=null&&x.b!=null);
 if(ef.length&&$('#eff')) $('#eff').innerHTML=`<div class="card"><h3 style="margin-top:0">구성이 잘 팔리는 쪽으로 얼마나 옮겨 가나</h3><p style="margin:0 0 8px">${(()=>{const u=ef.filter(x=>x.b>x.a+0.004).length, d_=ef.filter(x=>x.b<x.a-0.004).length; return `라벨 기준 ${ef.length}개 중 ${u}개에서 구성이 26F에 잘 팔린 라벨 쪽으로 옮겨 가고${d_?`, ${d_}개에서는 덜 팔린 라벨 쪽으로 옮겨 갑니다`:(ef.length-u?`, 나머지 ${ef.length-u}개는 거의 그대로입니다`:'')}.`})()}</p><div class="tw"><table><tr><th>라벨 기준</th><th>${NEWPLAN?'출발점(기준 구성)':'지금 구성'}</th><th>${NEWPLAN?'AI 제안 구성':'AI 추천 구성'}</th><th>뜻</th></tr>
  ${ef.map(x=>`<tr><td><b>${esc(x.n)}</b></td><td>평균의 ${x.a.toFixed(2)}배</td><td><b>평균의 ${x.b.toFixed(2)}배</b></td><td style="font-weight:700;white-space:normal;color:${x.b>x.a+0.004?'var(--pos)':(x.b<x.a-0.004?'var(--neg)':'var(--ink2)')}">${x.b>x.a+0.004?'판매가 좋은 라벨 쪽으로 옮겨 감':(x.b<x.a-0.004?'판매가 약한 라벨 쪽으로 옮겨 감':'거의 그대로')} (${x.b>=x.a?'+':'−'}${Math.abs(x.b-x.a).toFixed(2)})</td></tr>`).join('')}</table></div>
  <p class="note" style="margin:8px 0 0">각 모델에 그 라벨의 26F 판매율이 전체 평균의 몇 배인지를 붙여 평균한 값입니다(1.00배 = 평균). 판매 예측이 아니라, 구성이 26F에 잘 팔린 라벨 쪽으로 얼마나 옮겨 갔는지를 보는 단순 계산입니다. 26F에 없던 라벨은 계산에서 뺐습니다.</p></div>`; }
// GAPS
$('#gaps').innerHTML=(A.gaps||[]).map(g=>`<div class="card" id="${esc(g.id)}"><div><span class="chip sv-${esc(g.severity)}">심각도 ${esc(g.severity)}</span><span class="chip">${esc(g.type)}</span></div>
  <div style="font-weight:700;font-size:16.5px;margin:8px 0 4px">${esc(g.title)}</div><div>${esc(g.text)}</div>${g.styles_27f&&g.styles_27f.length?`<div class="lbl" style="margin:8px 0 4px">해당 27F RAW 품번</div>`:''}${thumbs(g.styles_27f,{max:8})}${ev(g.evidence)}</div>`).join('');
// SALES
const S=P.summary;
$('#salesT').innerHTML=`<div class="tw"><table><tr><th>지역</th><th>26F 스타일</th><th>입고</th><th>판매</th><th>판매율</th><th>25F 같은 주</th><th>판매량 작년 대비</th><th>판매액(백만원)</th><th>25F 마감</th></tr>${
  ['TTL','KOR','CHN','SEA'].map(r=>{const v=S[r];return `<tr><td><b>${REG[r]||r}</b></td><td>${fmt(v.cy.styles)}</td><td>${fmt(v.cy.stor)}</td><td>${fmt(v.cy.sale)}</td><td><b>${fmt(v.cy.st)}%</b></td><td>${fmt(v.ly_same_week.st)}%</td><td style="color:${(v.sale_yoy_same_week_pct||0)<0?'var(--neg)':'var(--pos)'}">${fmt(v.sale_yoy_same_week_pct)}%</td><td>${fmt(v.cy.amt_mkrw)}</td><td>${fmt(v.ly_close.st)}%</td></tr>`}).join('')}</table></div>
  <p class="note">판매율 = 누적 판매 ÷ 입고(수량). 전체 = 한국+중국+동남아. ${(P.meta.seasons||{}).sales_closed?`26F는 마감 시즌(마감 주 ${esc(P.meta.sales_week)}) → 25F 마감과 비교.`:`26F는 시즌 진행 중(기준 ${esc(P.meta.sales_week)}) → 25F 같은 주차와 비교.`}</p>`;
$('#salesX').innerHTML=!A.sales?'':`<p>${esc(A.sales&&A.sales.text)}</p>${(A.sales.by_region||[]).map(r=>`<p><b>${esc(REG[r.region]||r.region)}</b> ${esc(r.text)}${ev(r.evidence)}</p>`).join('')}
 <div class="grid g2">${[['끌고 가는 것',A.sales.drivers],['막는 것',A.sales.drags]].map(([t,l])=>`<div><h3>${t}</h3>${(l||[]).map(x=>`<div style="margin-bottom:12px">${esc(x.text)}${thumbs(x.styles)}${ev(x.evidence)}</div>`).join('')}</div>`).join('')}</div>`;
// LABELS (지수 차트: 26F 진행 vs 25F 같은 주 vs 25F 마감)
const ax=Object.fromEntries(P.axes.map(a=>[a.key,a]));
function idxChart(a){ const rows=a.rows.filter(r=>r.value!=='TBA'&&(r.cy_n>0||r.ny_n>0)), nyT=a.rows.reduce((s,r)=>s+(r.ny_n||0),0), nyIn=a.rows.filter(r=>r.value!=='TBA').reduce((s,r)=>s+(r.ny_n||0),0), NOIN=nyT>0&&nyIn/nyT<0.5;
  const pos=v=>v==null?null:Math.max(0,Math.min(100,v/2*100));
  const bar=(v,c)=>v==null?'':`<div class="b" style="background:${c};left:${Math.min(50,pos(v))}%;width:${Math.abs(pos(v)-50)}%" title="${fmt(v)}"></div>`;
  return `<div class="legend"><span><i style="background:var(--s1)"></i>26F 평균 대비${(P.meta.seasons||{}).sales_closed?'(마감)':'(진행 중)'}</span><span><i style="background:var(--s2)"></i>25F 같은 주 평균 대비</span><span>가운데 선 = 평균(1.0)</span></div>
  <div class="idx"><div class="h">값 (26F n → 27F RAW n)</div><div class="h">판매율(평균의 몇 배)</div><div class="h">모델 비중 26F → 27F RAW</div><div class="h">판정</div>
  ${NOIN?`<div class="note" style="grid-column:1/-1;color:#b25000">27F RAW 미입력(${nyT}개 중 ${nyIn}개만 입력) — 27F RAW 모델 수·비중은 그리지 않습니다.</div>`:''}
  ${rows.map(r=>`<div><b>${esc(RV(r.value))}</b> <span class="note">${r.cy_n}→${NOIN?'미입력':r.ny_n}</span></div>
   <div><div class="it" title="26F ${fmt(r.cy_idx)} / 25F 같은 주 ${fmt(r.ly_sw_idx)} / 25F 마감 ${fmt(r.ly_cl_idx)}"><div class="mid"></div>${bar(r.cy_idx,'var(--s1)')}</div><div class="it" style="margin-top:3px"><div class="mid"></div>${bar(r.ly_sw_idx,'var(--s2)')}</div></div>
   <div><div class="bw"><div class="bar" style="width:${(r.cy_style_pct||0)*0.9}%;background:#8e8e93"></div><span>${fmt(r.cy_style_pct)}%</span></div>${NOIN?'':`<div class="bw"><div class="bar" style="width:${(r.ny_style_pct||0)*0.9}%;background:var(--blue)"></div><span>${fmt(r.ny_style_pct)}%</span></div>`}</div>
   <div class="note" style="white-space:normal">${esc(String(r.signal||'').replace(/^정합:\s*/,'구성이 판매와 맞음 — ').replace(/^점검:\s*/,'다시 볼 것 — '))}</div>`).join('')}</div>`;}
$('#labels').innerHTML=(A.labels||[]).map(l=>{const a=ax[l.axis];return `<div class="card"><div><span class="chip">${esc(({"확실":"근거 강함","조건부":"조건이 붙음","신호":"약한 신호"})[l.certainty]||l.certainty)}</span><b>${esc(l.axis_name||l.axis)}</b> <span class="note">${a?`${(()=>{const u=P.axes.filter(z=>z.usable!==false).sort((p,q)=>(q.eta2_cy||0)-(p.eta2_cy||0));const k=u.findIndex(z=>z.key===a.key);return k>=0?`라벨 기준 ${u.length}개 중 '값에 따라 판매율이 갈리는 정도'가 ${k+1}번째로 큼 · `:''})()}26F 평균 판매율 ${fmt(P.avg.cy_st_avg)}%`:''}</span></div>
  <p>${esc(l.finding)}</p>${a?idxChart(a):''}${ev(l.evidence)}</div>`}).join('');
if(CORE&&!(A.labels||[]).length){const us=P.axes.filter(z=>z.usable!==false&&z.rows.some(r=>r.value!=='TBA'&&(r.cy_n>0||r.ny_n>0))).sort((p,q)=>(q.eta2_cy||0)-(p.eta2_cy||0));
 $('#labels').innerHTML=us.slice(0,8).map((a,k)=>`<div class="card"><div><b>${esc(a.name)}</b> <span class="note">라벨 기준 ${us.length}개 중 '값에 따라 판매율이 갈리는 정도'가 ${k+1}번째로 큼 · 26F 평균 판매율 ${fmt(P.avg.cy_st_avg)}%</span></div>${idxChart(a)}</div>`).join('');}
$('#check').innerHTML=(A.plan_check||[]).map(c=>`<div class="card"><span class="chip ${c.status==='점검'?'a-점검':(c.status==='정합'?'a-유지':'a-축소')}">${esc(({'정합':'구성이 판매와 맞음','점검':'다시 볼 것'})[c.status]||c.status)}</span><b>${esc(AXN[c.axis]||c.axis)} · ${esc(/^TBA$/i.test(String(c.value))?'미입력':c.value)}</b><p style="margin:6px 0 0">${esc(c.text)}</p>${ev(c.evidence)}</div>`).join('');
// 12/6 묶은 하위 카테고리 절 — 분석 sub_sections(없으면 안 그림) · 팩 acc.sections 숫자
(function(){const el=$('#subsec'), SS=A.sub_sections||[]; if(!el||!SS.length) return; const AS=P.acc_sections||{}, RG={TTL:'전체',KOR:'한국',CHN:'중국'}, n0=v=>v==null?'–':Math.round(v).toLocaleString(), p1=v=>v==null?'–':Number(v).toFixed(1)+'%';
 el.innerHTML=`<div class="card" style="margin-top:14px"><h3 style="margin-top:0">묶은 하위 카테고리 — 따로 본 판매 · 모델 · 결론</h3><p class="note" style="margin:0 0 10px">이 페이지는 판매 이력이 적은 하위 카테고리를 함께 묶었습니다. 하위 카테고리마다 판매·모델·결론을 따로 봅니다.</p><div class="grid g2">${SS.map(x=>{const d=AS[x.key]||{}, R=d.sales_by_region||{}, O=d.orders||{}, M=d.models||{}, sn=esc(d.sales||((P.meta||{}).seasons||{}).sales||'');
  const sl=['TTL','KOR','CHN'].filter(k=>R[k]&&(R[k].sale||R[k].stor)).map(k=>`<span>${RG[k]} 판매 <b>${n0(R[k].sale)}pcs</b> · 판매율 <b>${p1(R[k].st)}</b></span>`).join(' · ');
  const ol=['KOR','CHN'].filter(k=>O[k]&&(O[k].init||O[k].re)).map(k=>`<span>${RG[k]} 이니셜 ${n0(O[k].init)}pcs · 리오더 비중 ${p1(O[k].re_share)}</span>`).join(' · ');
  const ml=[M.sales!=null?`${sn} 판매 모델 ${M.sales}개`:'',M.base_raw!=null?`${esc(d.base||'')} RAW ${M.base_raw}개`:''].filter(Boolean).join(' · ');
  return `<div class="card" style="background:#f8f9fc"><h4 style="margin:0 0 6px;font-size:16px">${esc(x.title||d.name_ko||x.key)} <span class="note" style="font-weight:400">${esc(((x.title||'').includes(d.type1||'@@'))?'':(d.type1||''))}${d.closed===false&&(((d.sales_by_region||{}).TTL||{}).sale||0)>0?' · 판매 시즌 진행 중':''}</span></h4>
   ${sl?`<div class="note" style="margin:0 0 4px">${sn} ${sl}</div>`:''}${ml?`<div class="note" style="margin:0 0 4px">모델 ${ml}</div>`:''}${ol?`<div class="note" style="margin:0 0 8px">${ol}</div>`:''}
   ${[['판매',x.sales],['모델·구성',x.models],['결론',x.conclusion]].filter(z=>z[1]).map(([h,t])=>`<p style="margin:4px 0"><b>${h}</b> ${esc(t)}</p>`).join('')}${ev(x.evidence)}</div>`}).join('')}</div></div>`;})();
// COMMON AXES
const SEc=(P.meta&&P.meta.seasons)||{}, IGw=((SEc.windows||{}).instagram)||[], igLb=IGw.length?`인스타(${(+IGw[0].slice(5,7))}월~${(+IGw[1].slice(5,7))}월)`:'인스타';
const SER=[['mlb_26f_sale',`MLB ${SEc.sales||'26F'} 판매 비중`,'var(--s1)'],['mlb_27f_models',`MLB ${(SEc.base_label||SEc.plan||'27F')} RAW 모델 비중`,'var(--s2)'],['musinsa','무신사 비중','var(--s3)'],['instagram',igLb+' 비중','var(--s4)'],['competitors','경쟁사 비중(브랜드 평균)','var(--s5)']];
const PCOM_=ISACC?(P.common||[]).filter(c=>!['핏','기장'].includes(c.axis)):P.common;   // 12/6 ACC: 의류 공통 기준(핏·기장) 묶음은 숨김
$('#common').innerHTML=(ISACC&&!PCOM_.length&&(P.common||[]).length)?'<p class="note">의류 공통 기준(핏·기장) 묶음은 ACC 에 맞지 않아 숨깁니다 — 시장과의 비교는 위 시장·경쟁사 카드와 아래 후기 표를 봅니다.</p>':PCOM_.map(c=>{const txt=(A.common_axes||[]).find(x=>x.axis===c.axis);
  return `<div class="card"><h3 style="margin-top:0">${esc(c.axis)}</h3>${txt?`<p>${esc(txt.text)}</p>`:''}
  <div class="legend">${SER.map(s=>`<span><i style="background:${s[2]}"></i>${s[1]}</span>`).join('')}</div><p class="note" style="margin:2px 0 6px">막대 = 각 출처 안에서 그 묶음이 차지하는 비중(%) · 묶음 이름 아래 = 그 묶음 MLB 모델의 판매율</p>
  ${(()=>{if(c.buckets.every(b=>c.mlb_26f_st[b]==null)) return `<p class="note" style="color:#b25000">MLB ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 모델 중 이 묶음(${c.buckets.map(esc).join('·')})에 해당하는 ${esc(c.axis)} 라벨이 없어 비교 표를 숨깁니다. ${esc(c.note||'')}</p>`; return '';})()}
  ${c.axis==='핏'?(()=>{const fa=P.axes.find(z=>z.key==='FIT_INFO1'); if(!fa) return ''; const OK=/^(SLIM|COMFORTABLE|REGULAR|SEMI OVER|OVER|MEGA OVER|LOOSE)$/i, rs=fa.rows.filter(r=>r.value!=='TBA'), T_=rs.reduce((s,r)=>s+(r.cy_n||0),0), M_=rs.filter(r=>OK.test(String(r.value).trim())).reduce((s,r)=>s+(r.cy_n||0),0); return T_&&M_/T_<0.8?`<p class="note" style="color:#b25000">묶음 아래 MLB 판매율은 ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 모델 ${T_}개 중 슬림·레귤러(Comfortable)·세미오버 이상(Semi Over·Over·Mega Over·Loose) 핏 ${M_}개만으로 계산했습니다(${rs.filter(r=>!OK.test(String(r.value).trim())&&r.cy_n).map(r=>esc(RV(r.value))).slice(0,4).join('·')} 등은 묶음 밖).</p>`:''})():''}
  ${c.buckets.every(b=>c.mlb_26f_st[b]==null)?'<div style="display:none">':''}<div class="gb">${c.buckets.map(b=>`<div class="lab">${esc(BKD(c.axis,b))}<div class="note">${c.mlb_26f_st[b]==null?`MLB ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 판매 없음`:`MLB ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 판매율 ${fmt(c.mlb_26f_st[b])}%`}</div></div><div class="bars">${SER.map(s=>{const v=(c[s[0]]||{})[b];
   return `<div class="bw"><div class="bar" style="width:${v==null?0:Math.max(.5,v)*0.8}%;background:${s[2]}" title="${s[1]} ${fmt(v)}%"></div><span>${v==null?'–':fmt(v)+'%'}</span></div>`}).join('')}</div>`).join('')}</div>${c.buckets.every(b=>c.mlb_26f_st[b]==null)?'</div>':''}
  <p class="note">${esc(c.note)}</p>${txt?ev(txt.evidence):''}</div>`}).join('');
// MARKET
const M=A.market||{};
$('#mkt').innerHTML=`${A.market?`<div class="grid g2"><div class="card"><h3 style="margin-top:0">한국</h3><p>${esc(M.korea&&M.korea.text)}</p>${ev(M.korea&&M.korea.evidence)}</div><div class="card"><h3 style="margin-top:0">중국</h3><p>${esc(M.china&&M.china.text)}</p>${ev(M.china&&M.china.evidence)}</div></div>
 <div class="card" style="margin-top:14px"><h3 style="margin-top:0">경쟁사 움직임</h3><div class="tw"><table class="cpx"><colgroup><col style="width:16%"><col style="width:9%"><col style="width:27%"><col style="width:18%"><col style="width:30%"></colgroup><tr><th>브랜드</th><th>지역</th><th style="text-align:left">무엇을 했나</th><th>수치</th><th style="text-align:left">MLB에 주는 의미</th></tr>${(M.competitors||[]).map(c=>`<tr><td><b>${esc(c.brand)}</b></td><td>${esc(c.region)}</td><td style="text-align:left;white-space:normal;min-width:220px">${esc(c.move)}</td><td style="white-space:normal">${esc(c.number)}</td><td style="text-align:left;white-space:normal;min-width:220px">${esc(c.so_what)}${ev(c.evidence)}</td></tr>`).join('')}</table></div></div>`:''}
 <h3>무신사 랭킹 상위 (${esc(P.musinsa.period&&P.musinsa.period.join(' ~ '))}, ${P.musinsa.weeks}주) — ${P.musinsa.mlb_n?`MLB 상품 ${P.musinsa.mlb_n}개(점수 ${P.musinsa.mlb_pct}%)`:'MLB 상품 없음'}</h3>
 <div class="gal">${P.musinsa.top.map(g=>`<a href="${esc(g.url)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(g.img)}" alt="" onerror="this.parentNode.style.display='none'">${esc(g.brand)}<div class="m">${esc(g.name).slice(0,38)}</div><div class="m">${fmt(g.price)}원 · 최고 ${g.best_rank}위 · ${g.weeks}주</div></a>`).join('')}</div>
 <h3>경쟁 브랜드 카탈로그</h3><div class="gal">${P.comp.brands.flatMap(b=>(b.samples||[]).slice(0,2).map(s=>`<a href="${esc(s.url)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(s.img)}" alt="" onerror="this.parentNode.style.display='none'">${esc(b.brand)}<div class="m">${esc(b.lifestyle)} · ${esc(s.name||'').slice(0,30)}</div></a>`)).join('')}</div>`;
// SNS
const SN=A.sns||{};
$('#sns').innerHTML=`${A.sns?`<div class="card"><p>${esc(SN.text)}</p>${(SN.signals||[]).map(s=>`<p>· ${esc(s.text)}${ev(s.evidence)}</p>`).join('')}</div>`:''}
 ${(()=>{const D=P.sns.diverse||{}; if(!(D.posts||[]).length) return ''; const bc=D.band_counts||{}; return `<h3>게시물 — 계정당 1개, 팔로워 규모별로 고루 <span class="note" style="font-weight:400">계정 ${D.accounts||0}개 · ${Object.entries(bc).map(([k,v])=>`${k} ${v}`).join(' · ')} · 순서 = 팔로워 대비 반응률</span></h3>
 <p class="note" style="margin:-4px 0 8px">나노 1만 미만 · 마이크로 1만~10만 · 매크로 10만~30만 · 대형 30만~100만 · 메가 100만 이상</p>
 <div class="gal">${(D.posts||[]).map(t=>`<a href="${esc(t.url)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(t.img)}" alt="" onerror="this.parentNode.style.display='none'">@${esc(t.user)}<div class="m">${esc(t.band)} · 팔로워 ${fmt(t.followers)} · 반응률 ${t.rate??'–'}% · ${esc(t.date||'')}</div></a>`).join('')}</div>`})()}`;
// VOC
const V=A.voc||{};
const vact=v=>v.action?`<div class="vact" style="margin:4px 0 10px;padding:8px 10px;border-radius:8px;background:${v.action==='개선'?'#fff4ed':'#eef4ff'};font-size:13.5px"><b style="color:${v.action==='개선'?'#c2410c':'#1d4ed8'}">27F ${esc(v.action)}</b> ${esc(v.do||'')}${(v.labels||[]).length?`<div class="note">대상 라벨: ${(v.labels||[]).map(esc).join(' · ')}</div>`:''}${(v.styles||[]).length?`<div class="note">대상 품번: ${(v.styles||[]).map(esc).join(' · ')}</div>`:''}</div>`:'';
$('#voc').innerHTML=`${A.voc?`<div class="grid g2"><div class="card"><h3 style="margin-top:0">중국 매장 VOC</h3>${(V.china||[]).map(v=>`<p><span class="chip">${esc(v.theme)}</span>${esc(v.text)}${ev(v.evidence)}</p>${vact(v)}${pcards(v.products||[],'')}`).join('')}</div>
 <div class="card"><h3 style="margin-top:0">한국 — 무신사 경쟁 상품 후기</h3>${(V.korea||[]).map(v=>`<p><span class="chip">${esc(v.theme)}</span>${esc(v.text)}${ev(v.evidence)}</p>${vact(v)}${mcards(v.cites,'후기를 본 무신사 경쟁 상품')}`).join('')}</div></div>`:''}`;
(function(){const el=$('#voc'); if(!el) return; const KT=((P.musinsa||{}).reviews||[]).filter(x=>!(ISACC&&x.theme==='기장')), CD=(P.voc||[]).filter(d=>!(ISACC&&d.dimension==='衣长')); if(!KT.length&&!CD.length) return;
 const KM={'핏·사이즈':'핏·사이즈','기장':'핏·사이즈','촉감·소재':'소재·촉감','광택·소재':'소재·촉감','보풀':'소재·촉감','보온':'보온·두께','보온·두께':'보온·두께','두께·계절감':'보온·두께','무게':'보온·두께','색상':'디자인·컬러','모자·카라':'디자인·컬러','셋업·코디':'디자인·컬러','가성비·가격':'가격','마감·품질':'품질·마감','세탁·변형':'품질·마감','털빠짐':'품질·마감'};
 const CM={'版型':['핏·사이즈','핏'],'衣长':['핏·사이즈','기장'],'面料科技':['소재·촉감','소재 기술'],'面料/纱线':['소재·촉감','소재·원사'],'柔软度':['소재·촉감','부드러움'],'编织工艺':['소재·촉감','짜임'],'含绒量':['보온·두께','충전량'],'蓬松度':['보온·두께','볼륨감'],'功能':['보온·두께','기능'],'整体颜色':['디자인·컬러','컬러'],'款式/类型':['디자인·컬러','스타일'],'图案主题&logo':['디자인·컬러','그래픽·로고'],'上市时间':['출시·물량','출시 시점'],'入库数量':['출시·물량','입고 수량']};
 const KEYS=['핏·사이즈','소재·촉감','보온·두께','디자인·컬러','가격','품질·마감','출시·물량'];
 const VQK={'핏·사이즈':/핏|사이즈|크[게고다네]|작[게고다네]|정사이즈|오버|타이트|품이|어깨|허리|길이|기장|루즈/,'기장':/기장|길[게고다이]|짧|길이/,'촉감·소재':/촉감|소재|원단|재질|부드|까슬|따가|얇|두께|두꺼|질감|감촉/,'광택·소재':/광택|소재|원단|재질|번들/,'보풀':/보풀/,'보온':/따뜻|보온|춥|두께|두꺼|얇/,'보온·두께':/따뜻|보온|춥|두께|두꺼|얇/,'두께·계절감':/두께|두꺼|얇|계절|여름|겨울|덥|춥/,'무게':/무게|무겁|가볍/,'색상':/색|컬러|톤/,'모자·카라':/모자|후드|카라|넥|목/,'셋업·코디':/셋업|코디|매치|어울/,'가성비·가격':/가격|비싸|가성비|값|저렴|돈/,'마감·품질':/마감|품질|실밥|박음|불량|봉제|하자/,'세탁·변형':/세탁|빨래|줄어|수축|변형|늘어/,'털빠짐':/털|빠짐|날림/};
 const vq=x=>{const L=x.low_samples||[], rx=VQK[x.theme]; if(!L.length) return null; if(!rx) return L[0]; return L.find(s=>rx.test(String(s)))||null;};
 el.insertAdjacentHTML('beforeend',`<div class="card" style="margin-top:14px"><h3 style="margin-top:0">같은 기준으로 나란히 — 한국 무신사 경쟁 상품 후기 vs 중국 MLB 매장 후기</h3>
 <p class="note" style="margin:0 0 8px">한국은 MLB 자사 후기가 Snowflake에 없어 무신사 경쟁 상품 후기로 봅니다(후기가 달린 상품 카드). ${((P.voc||[]).length||((P.cwvoc||{}).pos||[]).length||((P.cwvoc||{}).neg||[]).length)?'중국은 MLB 상품 매장 조사입니다.':'중국 VOC 자료 없음(이 아이템은 지사 매장 조사도 없습니다).'}</p>
 <div class="tw"><table class="voct"><colgroup><col style="width:14%"><col style="width:43%"><col style="width:43%"></colgroup><tr><th>기준</th><th>한국 — 무신사 경쟁 상품 후기</th><th>중국 — MLB 매장 후기</th></tr>${KEYS.map(k=>{const kr=KT.filter(x=>KM[x.theme]===k), cn=CD.filter(d=>(CM[d.dimension]||[])[0]===k); if(!kr.length&&!cn.length) return '';
  return `<tr><td><b>${k}</b></td><td>${kr.map(x=>`<div class="vk"><b>${esc(x.theme)}</b> 후기의 ${x.mention_pct}%가 언급 · 평점 ${x.avg_grade??'–'}${x.low_grade_n?` · 3점 이하 ${x.low_grade_n}건`:''}${(()=>{const q=vq(x); return q?`<div class="note">“${esc(q.slice(0,90))}”</div>`:''})()}${mcards((x.goods||[]).map(g=>g.id).slice(0,3),'')}</div>`).join('')||'<span class="note">자료 없음</span>'}</td>
   <td>${cn.map(d=>`<div class="vk"><b>${esc((CM[d.dimension]||[])[1]||d.dimension)}</b> <span class="note">${esc(d.dimension)}</span> 불만율 ${d.bad_rate??'–'}% · 점수 ${d.avg_score??'–'}${(d.top_bad||[])[0]?`<div class="note">주요 불만: ${esc(String(d.top_bad[0][0]))} (${d.top_bad[0][1]}건)</div>`:''}</div>`).join('')||'<span class="note">자료 없음</span>'}</td></tr>`}).join('')}</table></div></div>`);})();
// LIMITS & SOURCES
$('#lim').innerHTML=`<div class="grid g2"><div class="card">${(!CORE||(A.data_gaps||[]).length)?`<h3 style="margin-top:0">판단을 막은 데이터 공백</h3><ul>${(A.data_gaps||[]).map(x=>`<li>${esc(typeof x==='string'?x:((x||{}).text||''))}</li>`).join('')}</ul><h3>데이터 한계</h3>`:`<h3 style="margin-top:0">데이터 한계</h3>`}<ul class="note">${P.meta.limits.map(x=>((P.voc||[]).length||((P.cwvoc||{}).pos||[]).length||((P.cwvoc||{}).neg||[]).length)?x:String(x).replace(/→\s*중국 고객 의견은 지사 매장 조사 자료만 사용/,'→ 이 아이템은 지사 매장 조사도 없어 중국 VOC 자료 없음')).map(x=>`<li>${esc(String(x).replace(/KOR/g,'한국').replace(/CHN/g,'중국').replace(/TTL/g,'전체').replace(/SEA/g,'동남아'))}</li>`).join('')}</ul></div>
 ${(!CORE||Object.keys(P.web).length)?`<div class="card"><h3 style="margin-top:0">웹 출처</h3><ol class="note" style="padding-left:20px;max-height:420px;overflow:auto">${Object.entries(P.web).map(([i,w])=>`<li value="${i}"><a href="${esc(w.u)}" target="_blank">${esc(w.t)}</a></li>`).join('')}</ol></div>`:''}</div>
 <p class="note">자료 묶음 ${esc(P.meta.built_at)}${A.analyst?` · 분석 ${esc(A.analyst)}`:''} · 판매 기준주 ${esc(P.meta.sales_week)}. 숫자는 자료 묶음에서 계산했고 AI는 인용만 합니다(검증기 통과).</p>`;
// ───── 이야기 순서: 현재 상황 → AI 판단 → 방향성 → 전략 ─────
const SK=s=>String(s||'').split(/[ ·]/)[0];
const srcChip=s=>`<span class="src s-${esc(SK(s))}">${esc(s)}</span>`;
// 사진 하나: 이름·사진 주소에 MLB 품번이 있으면 스타일 카드 팝업, 아니면 원래 페이지 링크
function mlbCodeOf(x){const m=String((x.label||'')+' '+(x.img||'')+' '+(x.url||'')).match(/(?<![A-Za-z0-9])\d[A-Z]{3,4}[A-Z0-9]{4,6}(?![A-Za-z0-9])/g)||[]; return m.find(c=>P.styles[c])||null;}
function imgFig(x){const c=mlbCodeOf(x); if(c) return `<figure data-pc="${esc(c)}" title="${esc(c)} · 누르면 스타일 카드"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img||(P.styles[c]||{}).img||'')}" alt="" style="object-fit:cover" onerror="this.style.visibility='hidden'"><figcaption>${esc(x.label||'')}</figcaption></figure>`;
  return `<figure><a href="${esc(x.url||x.img)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" alt="" style="object-fit:cover" onerror="this.style.visibility='hidden'"></a><figcaption>${esc(x.label||'')}</figcaption></figure>`;}
const imgRow=(l,o)=>l&&l.length?`<div class="thumbs ${o&&o.lg?'lg':''}">${l.slice(0,(o&&o.max)||6).map(imgFig).join('')}</div>`:'';
const FULL={'자사 판매':['salesT','판매 전체 자료'],'지역':['regv','한국·중국 전체'],'라벨':['labels','라벨 효율 전체'],'한국 시장':['market','시장 전체 자료'],'중국 시장':['market','시장 전체 자료'],'경쟁사':['market','경쟁사 전체 자료'],'SNS':['snsS','SNS 전체 자료'],'VOC':['vocS','VOC 전체 자료']};
const CODE_RE=/(?<![A-Za-z0-9])\d[A-Z]{3,4}[A-Z0-9]{4,6}(?![A-Za-z0-9])/g;
function textOf(o){const out=[];(function w(x,k){if(Array.isArray(x))x.forEach(v=>w(v,k));else if(x&&typeof x==='object'){for(const [kk,v] of Object.entries(x)){if(['evidence','products','styles','styles_27f','images','refs','img','url'].includes(kk))continue;w(v,kk)}}else if(typeof x==='string')out.push(x)})(o,'');return out.join(' ');}
function addMentioned(o,key){if(!o)return; const have=new Set([...(o.products||[]),...(o.styles||[]),...(o.styles_27f||[])]); const m=[...new Set((textOf(o).match(CODE_RE)||[]))].filter(c=>P.styles[c]&&!have.has(c)); if(m.length) o[key]=(o[key]||[]).concat(m);}
((A.situation||{}).points||[]).forEach(o=>addMentioned(o,'products')); ((A.directions||{}).items||[]).forEach(o=>addMentioned(o,'products')); ((A.directions||{}).dna_fit||[]).forEach(o=>addMentioned(o,'products'));
((A.strategy||{}).lines||[]).forEach(o=>addMentioned(o,'products')); (A.insights||[]).forEach(o=>addMentioned(o,'styles')); (A.next_plan||[]).forEach(o=>addMentioned(o,'styles_27f')); (A.decisions||[]).forEach(o=>addMentioned(o,'products'));
const AIWHY={};((A.bridge||{}).steps||[]).forEach(st=>{(st.remove||[]).forEach(c=>AIWHY[c]={k:'빼기',t:(st.remove_why||{})[c]||st.label,step:st.label});(st.modify||[]).forEach(c=>AIWHY[c]={k:'사양 변경',t:(st.modify_how||{})[c]||st.modify_note||st.label,step:st.label});});
const SIT=A.situation, DIR=A.directions, STG=A.strategy;
const lgHtml=(DIR&&DIR.logic||[]).map(x=>`<li>${srcChip(x.source)}${esc(x.text)}</li>`).join('');
if(SIT&&(SIT.why||[]).length&&$('#whyBox')){ $('#whyBox').innerHTML=SIT.why.map(w=>{const cd=pcards((w.products||[]).slice(0,4),'MLB 상품 · 누르면 스타일 카드'), mk=mcards((w.cites||[]).slice(0,4),'시장·경쟁사·SNS 참고 상품');
  return `<div class="w ${cd||mk?'':'solo'}"><div class="tx"><div class="f">${esc(w.fact)}</div><div class="rs">${esc(w.reason)}</div>${(w.basis||[]).length?`<ul>${w.basis.map(b=>`<li>${esc(b)}</li>`).join('')}</ul>`:''}</div>${cd||mk?`<div class="im">${cd}${mk}</div>`:''}</div>`}).join(''); }
(function(){const T=P.trust3, PL=P.plan3; if(!T||!PL) return;
 const pct=v=>{if(v==null)return '-';const d=Math.round((v-1)*100);return d===0?'평균 수준':(d>0?`평균보다 ${d}% 더`:`평균보다 ${-d}% 덜`)};
 if($('#trust3')) $('#trust3').innerHTML=`<div class="t3"><div class="tc"><div class="h"><span class="dot" style="background:#15803d"></span>조합 배분 — 어느 조합(라이프스타일 × 핏)에 모델을 더 둘지</div><div class="v">${T.comp_n}번 중 ${T.comp_wins}번</div><p>${(P.meta.seasons||{}).plan||''} 구성은 코드가 라벨 점수로 계산했다. 같은 방법을 과거 두 시즌·MLB 의류 ${T.n_items}개 아이템에 돌렸을 때 실제 MD 구성보다 잘 팔린 칸에 모델을 더 실은 횟수다. 그렇게 했을 때 판매율 차이는 평균 ${T.comp_gain}%p 정도로 크지 않았다.</p></div>
 <div class="tc"><div class="h"><span class="dot" style="background:#d4a017"></span>라벨 강약 — 차이가 큰 것만</div><div class="v">${T.label_hit}%</div><p>평균과 15% 넘게 차이 난 라벨이 다음 시즌에도 같은 방향이었던 비율. 차이가 작은 라벨은 판단에 쓰지 않는다.</p></div>
 <div class="tc"><div class="h"><span class="dot" style="background:#c2410c"></span>모델 하나하나 고르기</div><div class="v">${T.model_hit}%</div><p>동전 던지기(50%) 수준이다. 그래서 빼는 품번은 'MD 확인 후보'다. 이 아이템만 보면 ${T.own.map(o=>`${o.train}→${o.test}는 ${o.ai>o.md+0.005?'점수가 나았다':(o.ai<o.md-0.005?'MD가 나았다':'비겼다')}`).join(', ')}.</p></div></div>`;
 const LS=[...new Set(PL.cells.map(c=>c.lifestyle))], FG0=['슬림','레귤러','여유(세미오버+)','경량','스탠다드','헤비'], FG=FG0.filter(f=>PL.cells.some(c=>c.fit===f));
 const cellOf={}; PL.cells.forEach(c=>cellOf[c.lifestyle+'|'+c.fit]=c);
 const wmed=a=>{a=a.filter(x=>x[0]&&x[1]).sort((p,q)=>p[0]-q[0]); if(!a.length) return null; const h=a.reduce((s,x)=>s+x[1],0)/2; let c=0; for(const x of a){c+=x[1]; if(c>=h) return x[0]} return a[a.length-1][0]};
 const tagOf=r=>{r=(r||[]).map(s=>[P.styles[s.code],s.sale]).filter(x=>x[0]); if(!r.length) return null; const k=wmed(r.map(([s,w])=>[s.tp,w])), c=wmed(r.map(([s,w])=>[s.tpc,w])); if(!k&&!c) return null; return [k?(Math.round(k/1000)/10)+'만원':'–', c?Math.round(c).toLocaleString()+'위안':'–']};
 const col=c=>{const v=c.rel26; if(!c.judged||v==null) return '#fafaf8'; return v>=1?`color-mix(in srgb,#16a34a ${Math.min(30,(v-1)*90)}%,#fff)`:`color-mix(in srgb,#ea580c ${Math.min(30,(1-v)*70)}%,#fff)`;};
 if($('#grid3')) $('#grid3').innerHTML=`<div class="card"><h3 style="margin-top:0">칸별 구성 — 27F RAW → 점수 구성안 <span class="note" style="font-weight:400">라이프스타일 × ${PL.cells.some(c=>c.fit==='경량')?'중량':'핏'} · 칸을 누르면 계산 근거</span></h3>
  <p class="note" style="margin:0 0 10px">27F RAW ${PL.raw_n}개 → 점수 구성안 ${PL.total}개(전략서 규모). 점수 구성안은 판매·시장 점수만으로 코드가 계산한 출발점이고, 최종 권고는 맨 위 큰 전략입니다${PL.total_alt?` · 전략서 2차안 ${PL.total_alt}개는 참고`:''}. 칸 색은 26F 판매율(초록 = 평균보다 잘 팔림, 주황 = 덜 팔림). 점수 구성안 수는 27F RAW에서 점수 목표(판매 비중대로 나눈 모델 수)까지 차이의 절반만 옮긴 값입니다. 적정 TAG = 그 칸에서 잘 팔린 26F 모델의 판매량 가중 중앙 TAG(한국 원 · 중국 위안).</p>
  <div class="g3" style="grid-template-columns:110px repeat(${LS.length},1fr)"><div></div>${LS.map(l=>`<div class="mxh">${esc(l)}</div>`).join('')}
  ${FG.map(f=>`<div class="mxh" style="text-align:left;align-self:center">${f}</div>`+LS.map(l=>{const c=cellOf[l+'|'+f]; if(!c) return '<div class="cl na"><div class="sc">모델·판매 없음</div></div>'; const ch=c.rec-c.now;
   const tg=tagOf(c.ref26); return `<div class="cl" data-c3="${esc(l+'|'+f)}" style="background:${col(c)}"><div class="n">${c.now} → ${c.rec}<small> ${ch?(ch>0?'+'+ch:ch):''}</small></div>${tg?`<div class="tg">적정 TAG 한국 ${tg[0]} · 중국 ${tg[1]}</div>`:''}<div class="sc">${c.judged?(c.n26?`26F 모델 ${c.n26}개가 판매 ${c.share26}% · ${pct(c.rel26)}`:`26F 모델 없음 · 25F 판매 ${c.share25}%`):'판매 이력 없음(MD 구성 그대로)'}</div></div>`}).join('')).join('')}</div></div>`;
 document.addEventListener('click',e=>{const t=e.target.closest('[data-c3]'); if(!t) return; const c=cellOf[t.dataset.c3];
  const h=`<h2 style="margin-top:0">${esc(c.lifestyle)} × ${esc(c.fit)}</h2><p>26F ${c.n26}개 → 27F RAW ${c.now}개 → <b>점수 구성안 ${c.rec}개</b> (점수만 따르면 ${c.target}개)</p>${c.judged?`<table><tr><th>근거</th><th class="n">값</th></tr><tr><td>26F 판매 비중 · 판매율</td><td class="n">${c.share26}% · ${pct(c.rel26)}</td></tr><tr><td>25F 판매 비중 · 판매율</td><td class="n">${c.share25}% · ${pct(c.rel25)}</td></tr><tr><td>26F 모델 1개당 판매 비중</td><td class="n">${c.n26?(c.share26/c.n26).toFixed(1)+'%':'-'}</td></tr><tr><td>시장 배수(핏 시장 수요 ÷ MLB 27F RAW 비중, 0.85~1.15 · 중량 칸은 1.00)</td><td class="n">${c.market!=null?c.market.toFixed(2):'-'}</td></tr><tr><td><b>수요 몫</b> = 판매 비중(26F 60%·25F 40%) × 판매율 × 시장 배수</td><td class="n"><b>${c.demand_share}%</b></td></tr></table>`:'<p>25F·26F에 이 칸 판매가 없어 판단하지 않고 MD 구성 그대로 둔다.</p>'}
  ${(c.ref26||[]).length?`<h3>26F 이 칸에서 잘 팔린 MLB 모델</h3>${c.ref26.map(s=>`<p style="margin:4px 0">${esc(s.name)} <span class="note">${esc(s.code)}</span> — 판매율 ${s.st}% · 판매 ${Number(s.sale).toLocaleString()}pcs</p>`).join('')}`:''}`;
  let m=document.getElementById('m3'); if(!m){m=document.createElement('div');m.id='m3';m.style.cssText='position:fixed;inset:0;background:rgba(20,20,25,.45);display:flex;align-items:center;justify-content:center;z-index:99;padding:16px';document.body.appendChild(m);m.addEventListener('click',ev=>{if(ev.target===m||ev.target.classList.contains('x'))m.style.display='none'});}
  m.style.display='flex'; m.innerHTML=`<div style="background:#fff;border-radius:18px;max-width:720px;width:100%;max-height:86vh;overflow:auto;padding:24px;position:relative"><button class="x" style="position:absolute;right:14px;top:8px;border:0;background:none;font-size:24px;cursor:pointer">×</button>${h}</div>`;
 });
})();

const LNS=(STG&&STG.lines)||[], DFS=(DIR&&DIR.dna_fit)||[];
if($('#vd3')) $('#vd3').innerHTML=(LNS.length?`<div><b>라인별</b><span>${LNS.map(x=>`<span style="display:inline-block;margin:0 14px 4px 0"><span class="vv ${esc(x.verdict)}">${esc(x.line)} ${esc(x.verdict)}</span> ${esc((x.plan||{}).models_now)}→${esc((x.plan||{}).models_reco)}개 · ${esc((x.plan||{}).timing||'')}</span>`).join('')}</span></div>`:'')
 +(DFS.length?`<div><b>MLB DNA</b><span>${DFS.map(x=>`${esc(x.axis)}(${esc(x.fit)})`).join(' · ')}</span></div>`:'')+(DIR&&DIR.headline?`<div class="dirh"><b>어떻게</b><span>${DIR.answer?esc(DIR.headline):''}${lgHtml?`<ul class="lg">${lgHtml}</ul>`:''}${DIR.giveup?`<em>하지 않는 것 · ${esc(DIR.giveup)}</em>`:''}</span></div>`:'')
 +(A.verdict&&A.verdict.do?`<div><b>상품 구성</b><span>${esc(A.verdict.do)}${A.verdict.because?`<em>${esc(A.verdict.because)}</em>`:''}</span></div>`:'');
if(SIT&&SIT.so_what&&$('#sowhat')) $('#sowhat').innerHTML=`<div class="card" style="margin-top:14px;border-left:4px solid var(--blue)"><b>그래서 — 다음 시즌에 뜻하는 것</b><div style="margin-top:6px;font-size:16px">${esc(SIT.so_what)}</div></div>`;
(function(){const nw=A.news||[]; if(!nw.length||!$('#news'))return; const used=new Set(); (function w(o){if(Array.isArray(o))o.forEach(w);else if(o&&typeof o==='object'){if(o.src==='web')(String(o.ref).match(/\d+/g)||[]).forEach(i=>P.web[i]&&used.add(i));Object.values(o).forEach(w)}})(A);
 const lk=e=>(e||[]).filter(x=>x.src==='web').flatMap(x=>String(x.ref).match(/\d+/g)||[]).map(i=>P.web[i]?`<a href="${esc(P.web[i].u)}" target="_blank" title="${esc(P.web[i].t)}">[${i}]</a>`:`[${i}]`).join(' ');
 const RG=['한국','중국','글로벌'];
 $('#news').innerHTML=`<details class="card nwd" style="margin-top:14px"><summary><h3 style="margin:0;display:inline">기사로 본 시장 <span class="note" style="font-weight:400">조사한 기사·자료 ${Object.keys(P.web).length}건 중 ${used.size}건을 분석에 썼습니다 · 아래는 판단을 바꾼 ${nw.length}건</span></h3></summary>
 <div class="tw"><table class="nwx"><colgroup><col style="width:9%"><col style="width:9%"><col style="width:31%"><col style="width:31%"><col style="width:10%"><col style="width:10%"></colgroup><tr><th>지역</th><th>언제</th><th style="text-align:left">무슨 일</th><th style="text-align:left">MLB에 뜻하는 것</th><th>이어지는 곳</th><th>출처</th></tr>${nw.slice().sort((a,b)=>RG.indexOf(a.region)-RG.indexOf(b.region)).map(x=>`<tr><td><b>${esc(x.region)}</b><div class="note">${esc(x.topic||'')}</div></td><td style="white-space:nowrap">${esc(x.date||'')}</td><td style="text-align:left;white-space:normal;min-width:260px">${esc(x.fact)}</td><td style="text-align:left;white-space:normal;min-width:240px"><b>${esc(x.meaning)}</b></td><td>${(x.links||[]).map(l=>`<a href="#${esc(l)}">${esc(idName(l))}</a>`).join('<br>')}</td><td>${lk(x.evidence)}</td></tr>`).join('')}</table></div>
 <div style="margin-top:8px"><a class="note" style="color:var(--blue)" href="#market">경쟁사 움직임·전체 출처 목록 →</a></div></details>`;})();
if(SIT&&$('#sit')) $('#sit').innerHTML=`<div class="grid g2">${(SIT.points||[]).map(p=>{const at=axisTable(p.evidence), fl=FULL[p.source];
  const codes=(p.products&&p.products.length?p.products:(['자사 판매','지역','라벨'].includes(p.source)?codesFromEv(p.evidence):[]));
  const right=(codes.length?pcards(codes,'MLB 상품 · 누르면 스타일 카드'):'')+mcards(p.cites,'문장에 나온 시장 상품 · 누르면 원래 페이지')+((p.cites||[]).length?'':imgRow(p.images,{max:codes.length?4:6,lg:!codes.length}));
  return `<div class="card pt"><div>${srcChip(p.source)}</div><div class="tt">${esc(p.title)}</div>
  <div class="cols"><div>${(p.keys||[]).length?`<div class="keys">${p.keys.map(k=>`<div><b>${esc(ktag(k))}</b><span>${esc(k.text)}</span></div>`).join('')}</div>`:''}<div>${esc(p.text)}</div>${p.why?`<div style="background:var(--chip);border-left:4px solid var(--blue);border-radius:10px;padding:8px 12px;font-size:14.5px;margin-top:10px;line-height:1.6"><b>왜?</b> ${esc(p.why)}</div>`:''}${(p.numbers||[]).length?`<div class="nums">${p.numbers.map(n=>`<div><div class="l">${esc(n.label)}</div><div class="v">${esc(n.value)}</div><div class="c">${esc(n.compare||'')}</div></div>`).join('')}</div>`:''}</div>
  <div>${right}</div></div>
  ${at?`<details class="evt"><summary>라벨별 판매 숫자 보기</summary>${at}</details>`:''}${ev(p.evidence)}
  ${fl?`<div><a class="note" style="color:var(--blue)" href="#${fl[0]}">${fl[1]} →</a></div>`:''}</div>`}).join('')}</div>`;
(function(){const b=$('#sideToggle'); if(!b) return; const set=on=>{document.body.classList.toggle('sc',on); b.textContent=on?'▶':'◀'; try{localStorage.setItem('ca_side',on?'1':'0')}catch(e){}};
  let on=false; try{on=localStorage.getItem('ca_side')==='1'}catch(e){} set(on); b.onclick=()=>set(!document.body.classList.contains('sc'));})();
// 보고서 배치: 판매 쪽 카드(자사 판매·지역·라벨)는 1장, 시장 쪽은 3장으로
(function(){const A1=['자사 판매','지역','라벨']; const a=$('#sitA'), b=$('#sitB'); if(!a||!b) return;
  const ga=document.createElement('div'), gb=document.createElement('div'); ga.className=gb.className='grid g2'; a.appendChild(ga); b.appendChild(gb);
  document.querySelectorAll('#sit .card.pt').forEach(c=>{const t=(c.querySelector('.src')||{}).textContent||''; (A1.includes(t.trim())?ga:gb).appendChild(c);});})();
(function(){ const AR=(DIR&&DIR.answer_refs)||{}; if($('#ovDir')&&DIR) $('#ovDir').innerHTML=`<div class="w2"><div class="tx">${DIR.headline?`<p style="margin:0 0 8px;font-size:15px;line-height:1.65">${esc(DIR.headline)}</p>`:''}${AR.why?`<p style="margin:0 0 8px;font-size:14.5px;line-height:1.6">${esc(AR.why)}</p>`:''}${DIR.giveup?`<p class="note" style="margin:0"><b>하지 않는 것</b> ${esc(DIR.giveup)}</p>`:''}</div><div class="im">${pcards((AR.products||[]).slice(0,4),'MLB 26F — 이 방향을 보여 주는 상품')}${mcards((AR.cites||[]).slice(0,4),'시장·경쟁사·SNS 참고 상품')}</div></div>`;
  const LN=(STG&&STG.lines)||[]; if($('#ovLines')&&LN.length) $('#ovLines').innerHTML=(A.verdict&&A.verdict.because?`<p style="margin:0 0 10px;font-size:14.5px;line-height:1.6;color:var(--ink2)">${esc(A.verdict.because)}</p>`:'')+LN.map(x=>`<div class="ln2"><div class="hd"><span class="vv ${esc(x.verdict)}">${esc(x.verdict)}</span> <b>${esc(x.line)}</b><b class="ct">${esc((x.plan||{}).models_now)} → ${esc((x.plan||{}).models_reco)}개</b></div>${x.why?`<div class="wy">${esc(x.why)}</div>`:''}<div class="th">${(x.products||[]).filter(c=>P.styles[c]).slice(0,4).map(pcard).join('')}${(x.cites||[]).filter(i=>(P.market||{})[i]).slice(0,3).map(mcard).join('')}</div></div>`).join('')+`<p class="note" style="margin:8px 0 0">자세한 전략은 <a href="#c5">5장</a>, 빼고 넣는 모델은 <a href="#c6">6장</a></p>`;
  const GL=A.glossary||[]; if($('#gloss')&&GL.length){const by={}; GL.forEach(g=>{(by[g.axis]=by[g.axis]||[]).push(g)});
   $('#gloss').innerHTML=`<div class="tw"><table class="gl"><colgroup><col style="width:13%"><col style="width:17%"><col style="width:17%"><col style="width:53%"></colgroup><tr><th>분류</th><th>값</th><th>우리말</th><th>뜻</th></tr>${Object.entries(by).map(([ax,l])=>l.map((g,i)=>`<tr>${i===0?`<td rowspan="${l.length}"><b>${esc(ax)}</b></td>`:''}<td>${esc(g.value)}</td><td><b>${esc(g.ko)}</b></td><td>${esc(g.means)}</td></tr>`).join('')).join('')}</table></div>`;}})();
// 판매량 변화 나눠 보기
(function(){const CD=P.change_decomp, RW=P.recent_weeks; if(!CD||!$('#decomp'))return; const LA=(STG&&STG.lines_axis)||'PRDT_WEIGHT';
  const ax=CD.axes.find(a=>a.key===LA)||CD.axes[0], rw=RW&&(RW.axes.find(a=>a.key===ax.key)); const t=CD.total, n=v=>v==null?'–':Math.round(v).toLocaleString(), sg=v=>v==null?'–':(v>0?'+':'')+Math.round(v).toLocaleString();
  const RN={TTL:'전체',KOR:'한국',CHN:'중국'};
  $('#decomp').innerHTML=`<div class="card" style="margin-top:14px"><h3 style="margin-top:0">판매량 변화 나눠 보기 <span class="note" style="font-weight:400">작년 같은 주와 비교 · 물량을 바꿔서 생긴 변화와, 같은 물량에서 더·덜 팔려서 생긴 변화로 나눔</span></h3>
  <div class="tw"><table><tr><th style="text-align:left">지역</th><th>작년 같은 주</th><th>올해</th><th>변화</th><th>물량을 바꿔서<br>생긴 변화</th><th>같은 물량에서<br>더·덜 팔려서</th><th>판매율</th><th>이번 주 한 주<br>(작년 같은 주)</th></tr>
  ${['TTL','KOR','CHN'].map(r=>{const x=t[r];return `<tr><td style="text-align:left"><b>${RN[r]}</b></td><td>${n(x.ly_sale)}</td><td>${n(x.cy_sale)}</td><td><b class="${x.diff<0?'n':'p'}">${sg(x.diff)}</b></td><td>${sg(x.stor_effect)}</td><td>${sg(x.rate_effect)}</td><td>${fmt(x.ly_st)}% → ${fmt(x.cy_st)}%</td><td>${n(x.cy_wk)} (${n(x.ly_wk)})</td></tr>`}).join('')}</table></div>
  <h4 style="margin:14px 0 6px">${esc(ax.name)}별</h4><div class="tw"><table><tr><th style="text-align:left">${esc(ax.name)}</th><th>스타일<br>작년→올해</th><th>판매 변화</th><th>물량을 바꿔서</th><th>같은 물량에서<br>더·덜 팔려서</th><th>판매율</th><th>한국 판매율</th><th>중국 판매율</th><th>누적 판매<br>중 비중</th><th>이번 주 판매<br>중 비중</th>${rw?'<th>최근 3주<br>2주 전→1주 전→이번 주</th>':''}</tr>
  ${ax.rows.map(r=>{const w=rw&&rw.rows.find(z=>z.value===r.value);return `<tr><td style="text-align:left;white-space:nowrap"><b>${esc(RV(r.value))}</b></td><td>${r.ly_n}→${r.cy_n}</td><td><b class="${r.TTL.diff<0?'n':'p'}">${sg(r.TTL.diff)}</b></td><td>${sg(r.TTL.stor_effect)}</td><td>${sg(r.TTL.rate_effect)}</td><td>${r.TTL.ly_st==null?'–':fmt(r.TTL.ly_st)+'%'} → ${fmt(r.TTL.cy_st)}%</td><td>${r.KOR.ly_st==null?'–':fmt(r.KOR.ly_st)+'%'} → ${fmt(r.KOR.cy_st)}%</td><td>${r.CHN.ly_st==null?'–':fmt(r.CHN.ly_st)+'%'} → ${fmt(r.CHN.cy_st)}%</td><td>${fmt(r.TTL.sale_share)}%</td><td><b>${fmt(r.TTL.wk_share)}%</b></td>${rw?`<td>${w?`<span style="white-space:nowrap">${n(w.TTL.wk2)}→${n(w.TTL.wk1)}→<b>${n(w.TTL.wk)}</b></span><div class="note" style="white-space:nowrap">한국 ${n(w.KOR.wk2)}→${n(w.KOR.wk1)}→${n(w.KOR.wk)}</div><div class="note" style="white-space:nowrap">중국 ${n(w.CHN.wk2)}→${n(w.CHN.wk1)}→${n(w.CHN.wk)}</div>`:'–'}</td>`:''}</tr>`}).join('')}</table></div>
  <p class="note" style="margin:6px 0 0">물량을 바꿔서 = (올해 입고 − 작년 입고) × 작년 판매율. 같은 물량에서 더·덜 팔려서 = 올해 입고 × (올해 판매율 − 작년 판매율). 두 값을 더하면 판매 변화.</p></div>`;})();
// 라인별 전략 · DNA
(function(){const LN=STG&&STG.lines; if(LN&&LN.length&&$('#lines')) $('#lines').innerHTML=`<div class="grid" style="gap:14px;margin-bottom:14px">${LN.map(x=>{const p=x.plan||{};return `<div class="card lnc">
  <div class="lh"><div><b style="font-size:19px">${esc(x.line)}</b> <span class="vv ${esc(x.verdict)}">${esc(x.verdict)}</span> <span class="note">27F RAW 대비</span>${x.dna?`<div class="note" style="margin-top:4px">MLB DNA · ${esc(x.dna)}</div>`:''}</div><div class="mn"><span class="note">27F RAW → 권장 모델 수</span><b>${esc(p.models_now)} → ${esc(p.models_reco)}개</b></div></div>
  <div class="lg2"><div><div class="k">지금${(P.meta.seasons||{}).sales_closed?' (마감 기준)':' (최근 3주 포함)'}</div><div>${esc(x.now)}</div></div><div><div class="k">왜</div><div>${esc(x.why)}</div></div></div>
  <div class="lg3"><div><div class="k">사양</div><div>${esc(p.spec)}</div></div><div><div class="k">가격</div><div>${esc(p.price)}</div></div><div><div class="k">물량</div><div>${esc(p.volume||'')}</div></div><div><div class="k">언제</div><div>${esc(p.timing)}</div></div><div><div class="k">한국 · 중국</div><div>${esc(p.region)}</div></div></div>
  ${traceHtml(x.trace)}${mcards(x.cites,'이 라인이 겨냥하는 시장 상품 · 누르면 원래 페이지')}${pcards(x.products,'이 라인에 나온 MLB 상품 · 누르면 스타일 카드')}${ev(x.evidence)}</div>`}).join('')}</div>`;
  const DF=DIR&&DIR.dna_fit; if(DF&&DF.length&&$('#dnafit')) $('#dnafit').innerHTML=`<div class="dna3"><div class="h">DNA 축</div><div class="h">DNA가 말하는 것</div><div class="h">26F 판매·시장이 보여 준 것</div><div class="h">그래서 27F는</div>
  ${DF.map(x=>`<div class="ax">${esc(x.axis)}</div><div class="q">${esc(x.dna_says||'')}</div><div>${esc(x.sales_shows||x.how||'')}</div><div><b>${esc(x.plan_27f||'')}</b>${(x.products||[]).length?`<div style="margin-top:8px">${pcards(x.products,'')}</div>`:''}</div>`).join('')}</div>
  <p class="note" style="margin:8px 0 0">DNA = MLB 브랜드 DNA 큰 방향성(회장님 주간회의 W24~W40 요약). 세 칸을 나란히 두고 판단은 읽는 분께 맡깁니다.</p>${DF.map(x=>ev(x.evidence,{label:esc(x.axis)+' 근거'})).join('')}`;})();
// 한국·중국 대조
(function(){const RV=SIT&&SIT.region_view, RC=P.region_compare, BR=P.brand_region; if(!$('#regv')||(!RV&&!RC))return;
  const Q=[['둘 다 강함','both','q1','한국·중국 둘 다 잘 팔림'],['한국만 강함','korea','q2','한국에서만 잘 팔림'],['중국만 강함','china','q3','중국에서만 잘 팔림'],['둘 다 약함','weak','q4','둘 다 약함']];
  const f2=v=>v==null?'–':(+v).toFixed(2), sm1=x=>{const a=(x.kor_n||0)<=1, b=(x.chn_n||0)<=1; return a&&b?'두 지역 모두 스타일 1개 신호':(a?'한국은 스타일 1개 신호':(b?'중국은 스타일 1개 신호':'스타일 1개 신호'))}; const lv=q=>{const sn=new Set(); return (RC&&RC.rows||[]).filter(x=>{const k=[x.quad,x.kor_st,x.chn_st,x.kor_n,x.chn_n].join('|'); if(x.quad!==q||sn.has(k))return false; sn.add(k); return true}).slice(0,6).map(x=>`<span><b>${esc(x.axis_name)} · ${esc(x.value)}</b><br><i>한국 ${fmt(x.kor_st)}% (한국 평균의 ${f2(RIX(x.kor_st,'KOR',x.kor_idx))}배) · 중국 ${fmt(x.chn_st)}% (중국 평균의 ${f2(RIX(x.chn_st,'CHN',x.chn_idx))}배)${x.small_sample?' · '+sm1(x):''}</i></span>`).join('')};
  const T=BR&&BR.this, B=BR&&BR.brand;
  $('#regv').innerHTML=`<div class="card" style="margin-top:14px"><h3 style="margin-top:0">한국 vs 중국 — 같은 것과 다른 것</h3>${RV&&RV.headline?`<p style="font-size:17px;font-weight:600;margin:0 0 12px">${esc(RV.headline)}</p>`:''}
  <div class="rq">${Q.map(([q,k,cl,h])=>`<div class="${cl}"><h4>${h}</h4>${RV&&RV[k]?`<div class="t">${esc(RV[k])}</div>`:''}<div class="lv">${lv(q)||'<span><i>해당 라벨 없음</i></span>'}</div></div>`).join('')}</div>
  ${RC?`<p class="note" style="margin:10px 0 0">${esc(RC.rule)} · 한국 평균 ${fmt(RC.kor_avg)}% · 중국 평균 ${fmt(RC.chn_avg)}%</p>`:''}
  ${T&&B&&ISACC&&!((BR.n_items||0)>1)?`<p class="note" style="margin:10px 0 0">MLB 전체와 비교: 비교할 ACC 전체 자료 없음. ${RV&&RV.growth?esc(RV.growth):''}</p>`:''}${T&&B&&!(ISACC&&!((BR.n_items||0)>1))?`<div class="tw" style="margin-top:12px"><table><tr><th style="text-align:left">MLB 전체와 비교</th><th>중국 판매 비중</th><th>한국 판매량<br>작년 같은 주 대비</th><th>중국 판매량<br>작년 같은 주 대비</th></tr>
   <tr><td style="text-align:left"><b>${esc(P.meta.item)}</b></td><td>${fmt(T.chn_share)}%</td><td><b class="${(T.kor_sale_vs_ly||0)>=(B.kor_sale_vs_ly||0)?'p':'n'}">${fmt(T.kor_sale_vs_ly)}%</b></td><td><b class="${(T.chn_sale_vs_ly||0)>=(B.chn_sale_vs_ly||0)?'p':'n'}">${fmt(T.chn_sale_vs_ly)}%</b></td></tr>
   <tr><td style="text-align:left">MLB ${ISACC?'ACC':'의류'} 전체</td><td>${fmt(B.chn_share)}% <span class="note">(아이템 중간값 ${fmt(BR.chn_share_median)}%)</span></td><td>${fmt(B.kor_sale_vs_ly)}%</td><td>${fmt(B.chn_sale_vs_ly)}%</td></tr></table></div>
   <p class="note" style="margin:6px 0 0">MLB는 대부분 아이템의 판매가 중국에 몰려 있어, 중국 비중은 ${esc(((P.meta.item_name||'').split(' (')[0])||P.meta.item)}만의 특징이 아닙니다(MLB ${ISACC?'ACC':'의류'} ${BR.n_items}개 아이템 중 중국 판매 비중이 ${BR.chn_share_rank}번째로 높음). ${RV&&RV.growth?esc(RV.growth):''}</p>`:''}
  ${P.region_top?`<div class="grid g2" style="margin-top:14px"><div class="rtK">${pcards((P.region_top.KOR||[]).map(x=>x.part_cd),'한국 판매량 상위')}</div><div class="rtC">${pcards((P.region_top.CHN||[]).map(x=>x.part_cd),'중국 판매량 상위')}</div></div>`:''}
  ${RV?mcards(RV.cites,'지역별로 고객이 산 시장 상품'):''}${RV&&RV.evidence?ev(RV.evidence):''}</div>`;})();
if((A.insights||[]).length&&$('#ins')) $('#ins').innerHTML=`<div class="grid g2">${A.insights.map(x=>`<div class="card pt" id="${esc(x.id)}"><div>${/^I\d+$/.test(String(x.id))?`<span class="chip">AI 판단 ${esc(String(x.id).slice(1))}</span> `:''}<span class="chip">${esc(x.type)}</span> <span class="conf c-${esc(x.confidence)}">확신 ${esc(x.confidence)}</span></div>
  <div class="tt">${esc(x.title)}</div>
  <dl class="ins"><dt>그래서</dt><dd class="cc">${esc(x.conclusion)}</dd><dt>관찰</dt><dd>${esc(x.observe)}</dd></dl>
  <details class="evt"><summary>해석과 반론 보기</summary><dl class="ins" style="margin-top:8px"><dt>해석</dt><dd>${esc(x.interpret)}</dd><dt>반론</dt><dd>${esc(x.counter)}</dd></dl></details>
  <div>${(x.sources||[]).map(srcChip).join('')}${x.confidence_why?`<span class="note">${esc(x.confidence_why)}</span>`:''}</div>
  ${thumbs(x.styles,{max:6})}${mcards(x.cites,'말한 시장 상품')}${(x.cites||[]).length?'':imgRow(x.images,{max:5})}${ev(x.evidence)}</div>`).join('')}</div>`;
const SUPK=['자사 판매','한국 시장','경쟁사','SNS','VOC','전략·회의'], SGI={'같은 방향':'✓ 같은 방향','반대':'✕ 반대','엇갈림':'△ 엇갈림','자료 없음':'– 자료 없음'};
if(DIR&&$('#dir')){ const its=DIR.items||[];
 $('#dir').innerHTML=`<div class="card" style="margin-bottom:14px"><div style="font-weight:700;font-size:20px;line-height:1.4;margin-bottom:10px">${esc(DIR.headline)}</div>
  ${(DIR.logic||[]).length?`<ul class="lg2">${DIR.logic.map(x=>`<li><div>${srcChip(x.source)}</div><div>${esc(x.text)}${ev(x.evidence,{label:'숫자'})}</div></li>`).join('')}</ul>`:''}
  ${DIR.giveup?`<p style="margin:12px 0 14px"><span class="chip a-축소">하지 않는 것</span>${esc(DIR.giveup)}</p>`:''}
  <div class="tw"><table class="dov"><tr><th>방향</th>${SUPK.map(k=>`<th>${k}</th>`).join('')}</tr>${its.map(d=>`<tr><td><a href="#${esc(d.id)}" style="color:var(--ink)"><span class="chip">${esc(d.move)}</span><b>${esc(d.title)}</b></a></td>${SUPK.map(k=>{const v=(d.support||{})[k]||{};const g=SK(v.sign||'자료');return `<td><span class="sg g-${esc(g)}">${esc((SGI[v.sign]||'–').split(' ')[0])}</span></td>`}).join('')}</tr>`).join('')}</table></div>
  <p class="note" style="margin:8px 0 0">✓ 같은 방향 · ✕ 반대 · △ 엇갈림 · – 자료 없음. 방향마다 여섯 가지 자료를 모두 대조했습니다.</p></div>
  <div class="grid">${its.map(d=>`<div class="card pt" id="${esc(d.id)}"><div><span class="chip a-${d.move==='줄인다'?'축소':(d.move==='지킨다'?'유지':(d.move==='나눈다'?'점검':'확대'))}">${esc(d.move)}</span></div>
   <div class="tt">${esc(d.title)}</div><div>${esc(d.text)}</div>
   <div class="sup">${SUPK.map(k=>{const v=(d.support||{})[k]||{sign:'자료 없음'};const g=SK(v.sign);return `<div class="g-${esc(g)}"><div class="h"><span>${k}</span><span class="sg g-${esc(g)}">${esc((SGI[v.sign]||'').split(' ').slice(1).join(' '))}</span></div>${esc(v.text||'')}${ev(v.evidence,{label:'숫자'})}</div>`}).join('')}</div>
   ${pcards(d.products,'이 방향에 나온 MLB 상품')}${mcards(d.cites,'이 방향이 겨냥하는 시장 상품')}${(d.cites||[]).length?'':imgRow(d.images,{max:6})}
   ${(d.plan_ids||[]).length?`<div><div class="lbl">이 방향을 실행하는 제안</div>${d.plan_ids.map(id=>{const p=PL[id];return p?`<div class="rel" style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span class="chip a-${esc(p.action)}">${esc(p.action)}</span><a href="#${esc(id)}" style="color:var(--ink);font-weight:600">${pname(p)}</a>${chg(id)}</div>`:''}).join('')}</div>`:''}</div>`).join('')}</div>`; }
if(STG&&$('#stg')){ const RMS=new Set((B.steps||[]).flatMap(s=>s.remove||[])), RC={핵심:'#1d1d1f',성장:'var(--blue)',시험:'#b25000',정리:'#d70015'}, RO=['핵심','성장','시험','정리'];
 const pf=(STG.portfolio||[]).map(x=>{const st=x.styles||[],keep=st.filter(c=>!RMS.has(c));return Object.assign({},x,{now:st.length,reco:keep.length+(x.add_names||[]).length,out:st.filter(c=>RMS.has(c))})}).sort((a,b)=>RO.indexOf(a.role)-RO.indexOf(b.role));
 const tot=(k,r)=>pf.filter(x=>x.role===r).reduce((a,x)=>a+x[k],0), all=k=>pf.reduce((a,x)=>a+x[k],0);
 const bar=k=>`<div class="pfbar">${RO.map(r=>tot(k,r)?`<div style="background:${RC[r]};flex:${tot(k,r)}">${r} ${tot(k,r)}</div>`:'').join('')}</div>`;
 const R2=STG.region||{}, PR=STG.price||{}, CM=STG.color_material||{};
 $('#stg').innerHTML=`<div class="card"><h3 style="margin-top:0">역할별 구성 <span class="note" style="font-weight:400">모든 모델을 역할 하나에 배정했습니다</span></h3>
  <p class="note" style="margin:0 0 6px">숫자는 '${esc(((P.meta||{}).seasons||{}).base_label||((P.meta||{}).seasons||{}).plan||'')} RAW 모델 수 → 빼는 모델을 빼고 새로 넣는 모델을 더한 추천 모델 수'입니다.</p><div class="lbl">${esc(((P.meta||{}).seasons||{}).base_label||((P.meta||{}).seasons||{}).plan||'')} RAW ${all('now')}개</div>${bar('now')}<div class="lbl">추천 ${all('reco')}개</div>${bar('reco')}
  ${RO.filter(r=>pf.some(x=>x.role===r)).map(r=>`<details class="evt" ${r==='성장'||r==='정리'?'open':''} style="border-top:1px solid var(--line);padding-top:10px;margin-top:10px"><summary style="font-size:15px;color:var(--ink)"><span class="role r-${r}">${r}</span><b>${tot('now',r)} → ${tot('reco',r)}개</b> <span class="note">${pf.filter(x=>x.role===r).map(x=>esc(x.name)).join(' · ')}</span></summary>${pf.filter(x=>x.role===r).map(x=>`<div class="pf"><div><span class="role r-${esc(x.role)}">${esc(x.role)}</span><b>${esc(x.name)}</b><div class="lbl" style="margin-top:4px">${esc(x.labels||'')}${x.region?` · ${esc(x.region)}`:''}</div></div>
   <div class="cnt">${x.now} → <span style="color:${x.reco<x.now?'var(--neg)':(x.reco>x.now?'var(--blue)':'var(--ink)')}">${x.reco}개</span></div>
   <div>${esc(x.why)}${(x.add_names||[]).length?`<div class="note">새로 넣기: ${x.add_names.map(esc).join(', ')}</div>`:''}
   ${(x.styles||[]).length?`<details class="evt"><summary>모델 ${x.now||x.styles.length}개 보기${x.out.length?` (빼는 모델 ${x.out.length}개 포함)`:''}</summary><div style="margin-top:8px">${thumbs(x.styles,{max:60})}</div></details>`:''}${ev(x.evidence)}</div></div>`).join('')}</details>`).join('')}</div>
 <div class="grid g2" style="margin-top:14px">${[['korea','한국','한국'],['china','중국','중국']].map(([k,n,c])=>{const v=R2[k]||{};return `<div class="card"><div>${srcChip(c+' 전략')}</div><p style="margin:8px 0">${esc(v.text)}</p><ol style="margin:0;padding-left:20px">${(v.do||[]).map(d=>`<li style="margin-bottom:4px">${esc(d)}</li>`).join('')}</ol>${ev(v.evidence)}</div>`}).join('')}</div>
 <div class="grid g2" style="margin-top:14px"><div class="card"><h3 style="margin-top:0">가격</h3><p>${esc(PR.text)}</p><div class="tw"><table class="prx"><colgroup><col style="width:18%"><col style="width:26%"><col style="width:30%"><col style="width:26%"></colgroup><tr><th>가격대</th><th style="text-align:left">우리 구성</th><th style="text-align:left">시장</th><th style="text-align:left">판단</th></tr>${(PR.bands||[]).map(b=>`<tr><td><b>${esc(b.band)}</b></td><td style="text-align:left;white-space:normal">${esc(b.mlb)}</td><td style="text-align:left;white-space:normal">${esc(b.market)}</td><td style="text-align:left;white-space:normal">${esc(b.note)}</td></tr>`).join('')}</table></div>${ev(PR.evidence)}</div>
  <div class="card"><h3 style="margin-top:0">출고·리오더 시점</h3><p>${esc((STG.timing||{}).text)}</p>${ev((STG.timing||{}).evidence)}
   <h3>컬러·소재</h3><p>${esc(CM.text)}</p><div class="kad">${(CM.keep||[]).map(x=>`<span class="k">지킴 · ${esc(x)}</span>`).join('')}${(CM.add||[]).map(x=>`<span class="a">넣기 · ${esc(x)}</span>`).join('')}${(CM.drop||[]).map(x=>`<span class="d">빼기 · ${esc(x)}</span>`).join('')}</div>${imgRow(CM.images,{max:5})}${ev(CM.evidence)}</div></div>
 <h3>세 가지 시나리오</h3><div class="grid g3">${['보수안','권고안','공격안'].map(n=>(STG.scenarios||[]).find(x=>x.name===n)).filter(Boolean).map(x=>`<div class="card scn ${x.name==='권고안'?'rec':''}"><div><b style="font-size:17px">${esc(x.name)}</b> <span class="chg">${esc(x.models)}개</span></div><p style="margin:8px 0">${esc(x.what)}</p><div class="note"><b>얻는 것</b> ${esc(x.upside)}</div><div class="note"><b>위험</b> ${esc(x.risk)}</div>${x.drops?`<div class="note" style="margin-top:6px"><b>빼는 것</b> ${esc(x.drops)}</div>`:''}${x.sales_at_risk?`<div class="note"><b>잃을 수 있는 판매</b> ${esc(x.sales_at_risk)}</div>`:''}${x.fallback?`<div class="note"><b>${(f=>{const nil=/^\s*(해당 없음|없음)/.test(f), rc=/(받는다|받고|받지만|받는|이어 간|이어진다|옮겨|보수안과 같|권고안과 같|권장안과 같)/.test(f), cd=/(낮으면|약하면|미만이면|않으면|늦으면|승인되면|보고|다시 계산|조정)/.test(f); return nil?(cd?'빼는 모델 없음 · 점검 조건':'빈자리'):(rc&&cd?'빈자리를 받는 품번 · 점검 조건':(cd?'점검 조건':'빈자리를 받는 품번'))})(String(x.fallback))}</b> ${esc(x.fallback)}</div>`:''}</div>`).join('')}</div>`; }
// 탭: 결정 / 제안 상세 / 근거 자료
// R11: 'MLB 상품' 줄과 '시장 상품' 줄이 위아래로 나뉘면 구역을 나눠 가로로(PART 02 한국|중국과 같은 틀) — 모든 파트 공통
function duoCards(root){(root||document).querySelectorAll('.pcs').forEach(p=>{
  if(p.closest('.ov2,.voct,.dna3,.nw2,.hrow,.duo')) return;
  const h=p.previousElementSibling&&p.previousElementSibling.classList.contains('pcs-h')?p.previousElementSibling:null;
  let m=p.nextElementSibling, mh=null; if(m&&m.classList.contains('mch')){mh=m; m=m.nextElementSibling;}
  if(!m||!m.classList.contains('mcs')){ m=(h||p).previousElementSibling; mh=null; if(!m||!m.classList.contains('mcs')) return; const q=m.previousElementSibling; if(q&&q.classList.contains('mch')) mh=q; }
  const d=document.createElement('div'); d.className='duo'; p.parentElement.insertBefore(d,(mh&&mh.compareDocumentPosition(h||p)&4)?mh:((m.compareDocumentPosition(h||p)&4)?m:(h||p)));
  const a=document.createElement('div'), b=document.createElement('div'); a.className='dc'; b.className='dc';
  if(h) a.appendChild(h); a.appendChild(p); if(mh) b.appendChild(mh); b.appendChild(m); d.appendChild(a); d.appendChild(b);
  const na=p.children.length, nb=m.children.length; a.style.flex=`${Math.max(1,na)} 1 0`; b.style.flex=`${Math.max(1,nb)} 1 0`;});}
addEventListener('load',()=>{duoCards(); new MutationObserver(()=>duoCards()).observe(document.body,{childList:true,subtree:true});});
// 사이드바: 시즌(L1) → 분류(L2) → 아이템(L3)
(function(){const sn=document.querySelector('.side2 .sn'); if(!sn) return; let S=sn.dataset.cs, G=sn.dataset.cg;
 const paint=()=>{sn.querySelectorAll('.l1').forEach(b=>b.classList.toggle('on',b.dataset.s===S)); sn.querySelectorAll('.l2').forEach(b=>{b.style.display=b.dataset.s===S?'':'none'; b.classList.toggle('on',b.dataset.s===S&&b.dataset.g===G)});
  sn.querySelectorAll('.l3').forEach(l=>l.classList.toggle('show',l.dataset.s===S&&l.dataset.g===G)); sn.querySelectorAll('.gsep').forEach(l=>l.style.display=l.dataset.s===S?'':'none');};
 sn.addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; if(b.classList.contains('l1')){S=b.dataset.s; const f=[...sn.querySelectorAll(`.l2[data-s="${S}"]`)].find(x=>!x.classList.contains('zero')); G=f?f.dataset.g:G;} else if(b.classList.contains('l2')) G=b.dataset.g; paint();});
 paint();
 const on=()=>{const L=[...document.querySelectorAll('.cnav a.ch')], T=L.map(a=>document.getElementById(a.getAttribute('href').slice(1))); let k=0; T.forEach((s,i)=>{if(s&&s.getBoundingClientRect().top<120)k=i}); L.forEach((a,i)=>a.classList.toggle('on',i===k));}; addEventListener('scroll',on,{passive:true}); on();})();
// 3단 전략 (3-T) — 비교 기준은 가장 최근 구성(RAW): 모델·SKU = RAW, 물량 = RAW 발주(없으면 판매 시즌 입고). 판매 시즌은 보조
(function(){const T=A.plan_top; if(!T||!$('#pt1')) return; const C=T.category||{}, SC=(P.scale||{}).category||{}, SE=(P.meta&&P.meta.seasons)||{};
 const S=SE.sales||'26F', Y=SE.ly||'25F', PL=SE.plan||'27F', B=(SE.base_label||PL)+' RAW', CP=SC.compare||{}, VB=CP.volume||(S+' 입고');
 const n=v=>v==null||v===''?'–':Math.round(v).toLocaleString(), sg=v=>v==null||isNaN(v)?'–':((v>0?'+':'')+(+v).toFixed(1)+'%');
 const pc=(a,b)=>a&&b!=null?(b/a-1)*100:null;
 const dm=(a,b)=>{const d=(b||0)-(a||0); return d===0?'같은 수':(d>0?`${d}개 늘림`:`${-d}개 줄임`)};
 const cls=v=>v==null?'':(v>=5?'p':(v<=-5?'n':''));
 const won=v=>v==null||v===''?'–':(typeof v==='string'?esc(v):(v>=10000?(Math.round(v/1000)/10).toLocaleString()+'만원':n(v)+'원')), yuan=v=>v==null||v===''?'–':(typeof v==='string'?esc(v):n(v)+'위안');
 const mc=m=>`<span class="mv ${m==='키운다'?'up':(m==='줄인다'?'dn':'eq')}">${m==='키운다'?'▲':(m==='줄인다'?'▼':'■')} ${esc(m||'')}</span>`;
 const R=C.regions||{}, K=R.KOR||{}, Cn=R.CHN||{}, SR=SC.regions||{}, SK=SR.KOR||{}, SCn=SR.CHN||{}, EX=SC.etc||{}, RS=(DIR&&DIR.region_split)||{};
 const vbK=SK.vol_base, vbC=SCn.vol_base, vbE=EX.vol_base, vbT=SC.vol_base!=null?SC.vol_base:C.volume_from;
 const vtT=C.volume_to, vtE=(vtT!=null&&K.volume_to!=null&&Cn.volume_to!=null)?vtT-K.volume_to-Cn.volume_to:null;
 const vol=(a,b)=>b==null?'–':`${n(a)} → <b>${n(b)}</b><div class="${cls(pc(a,b))}">${sg(pc(a,b))}</div>`;
 const mod=(a,b)=>b==null?'–':(a==null?`<b>${b}개</b>`:`${a} → <b>${b}개</b>`);
 const showStor=!/입고$/.test(VB);
 const AL0=(P.alloc||{}), CT0=AL0.cells_to||null, LF0=AL0.life||{}, PLN=LF0._plan||null;
 const R13=T.layout==='R13'; let H13=null;
 if(T.brief_headline&&$('#ptH')){
  $('#ptH').textContent=T.brief_headline;
 } else if(CT0&&PLN&&C.reasons&&$('#ptH')){
  const vp0=PLN.vs_base_pct?PLN.vs_base_pct.total:null, IN0=(Object.keys(P.acc_sections||{}).length&&((P.meta||{}).acc_group||{}).sub_name)?String(P.meta.acc_group.sub_name).split('(')[0]:(((P.meta||{}).item_name||'').split(' (')[0]||((P.meta||{}).item||''));   // 묶은 페이지: 계산식 숫자는 부모 카테고리(햇) 몫
  const jo=w=>{const k=(w||'').charCodeAt((w||'').length-1)-0xAC00; return k>=0&&k<11172?(k%28?'은':'는'):'은'};
  const volp=v=>{const x=(T.lifestyles||[]).find(z=>z.value===v)||{}, R_=x.regions||{}, sl=(((P.scale||{}).lifestyles||[]).find(z=>z.value===v)||{}).regions||{}; const a=((sl.KOR||{}).vol_base||0)+((sl.CHN||{}).vol_base||0), b_=((R_.KOR||{}).volume_to||0)+((R_.CHN||{}).volume_to||0); return {a,b:b_,p:a?pc(a,b_):(b_?999:0),x}};
  const G3={'up':[],'dn':[],'eq':[],'out':[],'gone':[]}; (T.lifestyles||[]).slice().sort((a,b)=>(b.models_to||0)-(a.models_to||0)).forEach(x=>{const q=volp(x.value); if(!q.a&&!q.b) return; G3[(q.a&&!q.b)?((x.models_base===0)?'gone':'out'):(!q.a?'up':(q.p>=5?'up':(q.p<=-5?'dn':'eq')))].push(x.value)});
  const tag=v=>{const q=volp(v), cl=G3.up.includes(v)?'up':(G3.dn.includes(v)?'dn':''); return `<b class="${cl}">${esc(v)}</b> <span style="font-weight:600;opacity:.85">(${(()=>{const x=q.x, to=x.models_to; if(to==null) return ''; if(/입고/.test(VB)){const a=x.models_from, b=x.models_base; if(a==null) return ''; return (b!=null&&b!==a)?`모델 ${esc(S)} ${a}개·${esc(B)} ${b}개 → ${to}개 · `:(a!==to?`모델 ${a}→${to}개 · `:'')} const b=x.models_base; return (b!=null&&b!==to)?`모델 ${b}→${to}개 · `:''})()}${q.a?(q.b?'물량 '+sg(q.p):'모두 뺌'):((q.x.models_base||0)>0?'기준 물량 없이 새로 실음':'새로 넣음')})</span>`};
  const eqk=v=>{const q=volp(v); if(!q.a) return 'eq0'; const p=Math.round(q.p*10)/10; return p===0?'eq0':(p<0?'eqd':'equ')}, G4={eq0:[],eqd:[],equ:[]}; G3.eq.forEach(v=>G4[eqk(v)].push(v));
  const mdir=v=>{const x=(T.lifestyles||[]).find(z=>z.value===v)||{}, f=x.models_base!=null?x.models_base:x.models_from, t=x.models_to; return (f==null||t==null)?0:Math.sign(t-f)};   // 12/6: 물량과 모델 방향이 다르면 따로 쓴다
  const UPm=G3.up.filter(v=>mdir(v)<0), DNm=G3.dn.filter(v=>mdir(v)>0);
  const LSs=[['up','늘리고',G3.up.filter(v=>!UPm.includes(v))],['upm','늘리되 모델은 줄이고',UPm],['equ','소폭 늘리고',G4.equ],['eq0','그대로 두고',G4.eq0],['eqd','소폭 줄이고',G4.eqd],['dn','줄이고',G3.dn.filter(v=>!DNm.includes(v))],['dnm','줄이되 모델은 늘리고',DNm],['out','빼고',G3.out],['gone',`${esc(BRAW.replace(' 구성',''))}에 이미 없고`,G3.gone]].filter(x=>x[2].length).map(([m,v,L])=>`${L.map((m==='out'||m==='gone')?(z=>`<b class="dn">${esc(z)}</b>`):tag).join(', ')}는 ${v}`);
  const lsZero=(T.lifestyles||[]).filter(x=>{const q=volp(x.value); return !q.b&&q.a}).map(x=>x.value);
  const ls=LSs.length?LSs.join(', ').replace(/(늘리고|줄이고|두고|빼고|없고)$/,s=>({'늘리고':'늘립니다','줄이고':'줄입니다','두고':'둡니다','빼고':'뺍니다','없고':'없습니다'})[s]):'';
  const NW0=(T.new||[]).slice().sort((a,b)=>(b.count||0)-(a.count||0)), nn=NW0.reduce((a,x)=>a+(x.count||0),0);
  const nwL=NW0.slice(0,2).map(x=>`<b>${esc(x.name)}</b> ${x.count}개`).join(', ');
  const nwT=NW0.length?(NW0.length===1?`그리고 신규로 ${nwL}를 추천합니다.`:`그리고 신규 ${nn}개를 추천합니다: ${nwL}${NW0.length>2?' 등':''}.`):'';
  $('#ptH').innerHTML=`<span class="k">한 줄 요약 — 카테고리 + 라이프스타일 + 신규 상품</span>${PL} ${esc(IN0)}${jo(IN0)} ${esc(CP.volume||VB)} 대비 물량을 <b class="${vp0>=0?'up':'dn'}">${vp0!=null?Math.abs(vp0).toFixed(1)+'%':'–'}</b> ${vp0>=0.5?'늘립니다':(vp0<=-0.5?'줄입니다':'유지합니다')}.<br>라이프스타일은 ${ls}.${nwT?'<br>'+nwT.replace(/^그리고 /,''):''}<span style="display:block;font-size:12.5px;font-weight:500;opacity:.8;margin-top:4px">전체 %는 동남아 등을 포함한 전체 물량, 라이프스타일 %는 한국+중국 물량 기준 · 모델은 ${/입고/.test(VB)?esc(S)+' 판매 모델·'+esc(B):esc(B)} → 권고</span>`;
 }
 if(CT0&&PLN&&C.reasons){
  const vp=PLN.vs_base_pct?PLN.vs_base_pct.total:pc(vbT,vtT), verb=vp>=0.5?'늘려야 합니다':(vp<=-0.5?'줄여야 합니다':'유지합니다');
  const IN=(Object.keys(P.acc_sections||{}).length&&((P.meta||{}).acc_group||{}).sub_name)?String(P.meta.acc_group.sub_name).split('(')[0]:(((P.meta||{}).item_name||'').split(' (')[0]||((P.meta||{}).item||''));
  const RN=C.reasons||{}, RL=[['sales',`${S} 판매 (${Y} 대비)`],['base',`${B.replace(' RAW','')} 구성·${/입고$/.test(CP.volume||'')?'입고 기준':'발주'}`],['sns','SNS · 검색'],['comp','경쟁사']];
  const KC=C.kr_cn||[];
  const G=(SC.growth||{}), gK=(G.KOR||{}).pct, gC=(G.CHN||{}).pct;
  const kcs=(r,k)=>{const g=r.reg||{}; return ((g.KOR||{})[k]||0)+((g.CHN||{})[k]||0)};
  const RD0=!!(CP.volume&&!/입고$/.test(CP.volume));
  const crow=(SC.cells||{}).rows||[];
  const avgUsed=g=>{for(const L of Object.values(LF0||{})) for(const c of Object.values((L||{}).cells||{})){const k=((c||{}).calc||{})[g]; if(k&&k.avg!=null) return k.avg} return null};   // R30: 판매 칸 1개 지역은 전년 마감과 비교
  const cellRows=CT0.filter(c=>c.models_to||crow.some(r=>r.lifestyle===c.lifestyle&&r.fit===c.fit&&(r.n_base||r.n_cy))).map(c=>c);
  crow.forEach(r=>{if((r.n_base||r.n_cy)&&!cellRows.some(c=>c.lifestyle===r.lifestyle&&c.fit===r.fit)) cellRows.push({lifestyle:r.lifestyle,fit:r.fit,models_to:0})});
  const cr=c=>crow.find(r=>r.lifestyle===c.lifestyle&&r.fit===c.fit)||{reg:{}};
  const cv=c=>((LF0[c.lifestyle]||{}).cells||{})[c.fit]||null;
  const ix=(cc,rg)=>{const k=((cc||{}).calc||{})[rg]; if(!k) return ''; return k.st!=null?`${rg==='KOR'?'한':'중'} ${k.st>100?'100%+':k.st+'%'}${k.idx!=null?` <b class="${k.idx>=1?'p':'n'}">${R13?'평균의 '+k.idx.toFixed(2)+'배':'×'+k.idx.toFixed(2)}</b>`:''}`:''};
  const hitR=(cc)=>{const k=(cc||{}).calc||{}; const h=['KOR','CHN'].filter(r=>k[r]&&k[r].idx!=null&&k[r].st!=null&&k[r].avg!=null&&k[r].st>=k[r].avg); const st_=h.some(r=>k[r].idx>=1.1)?'잘 팔림':'평균 이상'; return h.length?` <span class="chip">${h.length===2?'두 지역':(h[0]==='KOR'?'한국':'중국')} ${st_}</span>`:''};
  const methodName=code=>({"①":"평균 이상 칸 — 출발 물량 × 판매율 배수","②":"평균 아래 칸 — 출발 물량 × 판매율 배수","③":"판매 이력 없음 — 기준 발주 유지","④":"새 칸 — 라이프스타일 모델당 물량 × 모델 수","⑤":"판매·발주 이력 없음 — 0","⑥":"입고 표본 작음 — 배수 없이 출발 물량","⑦":"판매 모델 1개 — 배수 없이 출발 물량"})[code]||String(code||'').replace(/[①-⑦]\s*/g,'');
  const IS_ACC_=!!(((P.scale||{}).category||{}).acc), methodShort=code=>({"①":IS_ACC_?"8주 소진 빠른 칸":"평균 이상 칸","②":IS_ACC_?"8주 소진 느린 칸":"평균 아래 칸","③":"판매 이력 없음(기준 발주 유지)","④":"새 칸","⑤":"이력 없음(0)","⑥":"입고 표본 작음","⑦":"판매 모델 1개"})[code]||String(code||'').replace(/[①-⑦]\s*/g,'');
  const xtra=q=>{const kb=String(q.base_kind||''), bn=/발주/.test(kb)?kb.replace(/\s*발주$/,'')+' 발주 모델':kb.replace(/\s*입고$/,'')+' 판매 모델'; return `${q.nref?`${bn} ${q.nref}개보다 `:''}늘린 모델 ${q.extra_models}개 × 모델당 ${n(q.per_model)}pcs(${q.per_model_median!=null?(q.per_model_next!=null?`같은 라이프스타일 모델당 권고 가운데값 ${n(q.per_model_median)}pcs와 그 칸 다음 시즌 실제 이니셜 모델당 ${n(q.per_model_next)}pcs 중 작은 값`:'같은 라이프스타일 모델당 권고 가운데값'):'라이프스타일 모델당 평균'}${q.depth?` × 깊이 비율 ${Number(q.depth).toFixed(2)}`:''}${q.idx!=null&&q.idx<1?` × 칸 배수 ${Number(q.idx).toFixed(2)}`:''})`};
  const hw=(cc)=>{const k=(cc||{}).calc||{}; return ['KOR','CHN'].filter(r=>k[r]&&k[r].how).map(r=>{const q=k[r]; if(T.brief_headline) return `<span>${r==='KOR'?'한국':'중국'} ${esc(methodShort(q.how.slice(0,1)))}</span>`; return `<span title="${esc(String(q.how).replace(/[①-⑦]\s*/g,''))}">${r==='KOR'?'한국':'중국'} ${esc(methodShort(q.how.slice(0,1)))}${(q.how.slice(0,1)==='①'&&q.idx&&q.base_kind)?(q.idx<1.1?` · 판매율이 평균의 ${Number(q.idx).toFixed(2)}배(1.10배 미만)라 ${esc(q.base_kind)}에서 출발`:` · 판매율이 평균의 ${Number(q.idx).toFixed(2)}배라 발주·입고 중 큰 쪽(${esc(q.base_kind)})에서 출발`):''}${q.extra_models?` · ${esc(xtra(q))}`:''}${q.models_factor&&q.models_factor<1?` · 모델을 줄인 만큼 ${Math.round(q.models_factor*100)}%로`:''}</span>`}).join('<br>')};
  const cellsHtml=`<div class="tw"><table class="cellt"><tr><th${CAXT()}>${CAXN}</th><th>${S} ${SC.closed?'판매율':'예상 마감 판매율'} (지역 평균의 몇 배)</th>${RD0?'':`<th>${S} 모델</th>`}<th>모델 ${B} → ${PL}</th>${RD0?`<th>${CP.volume||VB}</th>`:''}<th>${S} 입고</th><th>${PL} 물량</th><th>${(CP.volume||VB)} 대비</th><th>계산</th></tr>
    ${cellRows.sort((a,b)=>{const va=cv(a),vb_=cv(b); return ((vb_?(vb_.KOR||0)+(vb_.CHN||0):0)-(va?(va.KOR||0)+(va.CHN||0):0))||((cr(b).ord_kc||0)-(cr(a).ord_kc||0))}).map(c=>{const r=cr(c), cc=cv(c), v=cc?(cc.KOR||0)+(cc.CHN||0):0, s=kcs(r,'stor'), o=RD0?(r.ord_kc||0):s;
      return `<tr><td><b>${esc(c.lifestyle)}</b> × ${esc(c.fit)}${hitR(cc)}</td><td>${[ix(cc,'KOR'),ix(cc,'CHN')].filter(Boolean).join(' · ')||(r.n_cy?['KOR','CHN'].map(g=>{const q=(r.reg||{})[g]||{}, av=avgUsed(g)??(SC.closed?(g==='KOR'?SK:SCn).st_cy:((g==='KOR'?SK:SCn).est_close_st||(g==='KOR'?SK:SCn).st_cy)); return q.st!=null&&q.stor?`${g==='KOR'?'한':'중'} ${q.st}% <b class="${q.st>=av?'p':'n'}">${R13?'평균의 '+(q.st/av).toFixed(2)+'배':'×'+(q.st/av).toFixed(2)}</b>`:''}).filter(Boolean).join(' · ')||'–':'판매 이력 없음')}</td>${RD0?'':`<td>${r.n_cy||0}</td>`}<td>${r.n_base||0} → <b>${c.models_to||0}</b></td>${RD0?`<td>${n(o)}</td>`:''}<td>${n(s)}</td><td><b>${n(v)}</b></td><td>${o?`<span class="${cls(pc(o,v))}">${sg(pc(o,v))}</span>`:(v?'새로 넣음':'–')}</td><td>${c.models_to?hw(cc):(r.n_base?`${PL}에서 뺌`:`${B}에 없음`)}</td></tr>`}).join('')}</table></div>
    <p class="note" style="margin:6px 0 0">${(((P.scale||{}).category||{}).acc||{}).formula?esc(String(P.scale.category.acc.formula)):C.calculation_note?esc(String(C.calculation_note).replace(/[①-⑦]\s*/g,'')):`물량은 한국+중국 합계(pcs). 배수 = 그 칸 ${S} ${SC.closed?'':'예상 마감 '}판매율 ÷ 그 지역 ${S} 평균(${['KOR','CHN'].map(g=>{const R_=g==='KOR'?SK:SCn, a0=SC.closed?R_.st_cy:R_.est_close_st, u=avgUsed(g); return (g==='KOR'?'한국 ':'중국 ')+(u!=null&&a0!=null&&Math.abs(u-a0)>0.05?`— 판매 칸이 하나뿐이라 전년 마감 ${u}%와 비교`:`${a0??'–'}%`)}).join(' · ')}). 계산: 평균 이상 칸 = ${RD0?`판매율이 평균의 1.10배 이상이면 ${CP.volume||VB}와 ${S} 입고 중 큰 쪽 × 배수, 1~1.10배면 ${CP.volume||VB} × 배수(그 칸 ${CP.volume||VB}가 0이면 ${S} 입고 × 배수)`:`${S} 입고 × 배수`} · 평균 아래 칸 = ${CP.volume||VB} × 배수 · ${S} 판매 이력 없는 칸 = ${CP.volume||VB} 유지 · 늘린 모델 = 그 지역·라이프스타일 모델당 평균 물량 × 깊이 비율(모델당 입고 가운데 값 ÷ 평균, 최대 1) × 그 칸 배수(최대 1) · 새 칸과 판매 이력 없는 칸에 더한 모델 = 모델당 평균 물량 × 깊이 비율 × 라이프스타일 배수(그 라이프스타일 판매율 ÷ 지역 평균, 최대 1 — 약한 라이프스타일은 덜 실음) · 모델을 줄이면(평균 이상 칸 제외) 그 비율만큼 줄임 · 그 지역에 ${S} 판매도 ${CP.volume||VB}도 없는 칸과 뺀 칸 = 0. 그 지역 ${S} 입고 1,000장 미만인 칸은 표본이 작아 배수를 쓰지 않고 모델 수 비율만 반영합니다. 그 지역 ${S} 판매 모델이 1개뿐인 칸은 배수를 곱하지 않고 신호로만 보아 출발 물량(기준 발주가 있으면 발주, 없으면 입고)으로 둡니다. 시장 성장은 곱하지 않습니다.${SC.closed?'':' 예상 마감 판매율이 100%를 넘는 조합(지금 판매 속도가 전년보다 빨라 생기는 추정값)은 100%로 잘라 계산합니다.'}`}</p>`;
  const R2=C.reasons2||{}, IT=T.insights_top||[], RK=T.risks||[], VBp=PLN.vs_base_pct||{};
  const k13=(l,v,c)=>`<div class="k13"><span>${l}</span><b class="${c||''}">${v}</b></div>`;
  const R13HEAD=()=>`${C.recommend_headline?`<div class="hq">${esc(C.recommend_headline)}</div>`:`<div class="hq">${PL} ${esc(IN)}${(c=>{const k=c.charCodeAt(0)-0xAC00; return k>=0&&k<11172?(k%28?'은':'는'):'은'})((IN||'').slice(-1))} ${esc(CP.volume||VB)} 대비 <b class="${cls(vp)}">${vp<0?Math.abs(vp).toFixed(1)+'%':sg(vp)}</b> ${verb}</div>`}
   <div class="hs">물량 ${esc(CP.volume||VB)} ${n(vbT)}pcs → ${PL} <b>${n(vtT)}pcs</b> <span class="rg">(한국 <b class="${cls(VBp.KOR)}">${sg(VBp.KOR)}</b> · 중국 <b class="${cls(VBp.CHN)}">${sg(VBp.CHN)}</b>)</span> · 모델 ${B} ${C.models_base}개 → <b>${C.models_to}개</b></div>
   ${C.recommend_basis?`<p class="note">${esc(C.recommend_basis)}</p>`:''}
   ${C.order_note?`<p class="note"><b>${esc(C.order_note)}</b></p>`:''}
   <div class="r4">${RL.map(([k,l])=>`<div><span>${l}</span><p>${(t=>{const i=t.indexOf(' — '); return i>0?esc(t.slice(0,i))+`<span class="so2">→ ${esc(t.slice(i+3))}</span>`:esc(t)})(RN[k]||'–')}</p>${ev((C.reasons_evidence||{})[k],{label:'이유의 근거'})}</div>`).join('')}</div>
   ${IT.length?`<div class="h4 hx">Insight</div><div class="i14">${IT.map((x,i)=>`<div><span class="n">${i+1}</span><div>${x.type?`<span class="chip">${esc(x.type)}</span> `:''}<span class="it1">${esc(x.text||x.title)}</span>${x.so?`<div class="so">→ ${esc(x.so)}</div>`:''}${x.show_evidence?ev(x.evidence):''}</div></div>`).join('')}</div>`:''}
   ${(C.decision_evidence||[]).length?`<div class="h4">권고를 바꾼 근거</div><div class="grid g2">${C.decision_evidence.map(x=>`<article class="card" style="padding:15px"><h3 style="margin:0 0 7px">${esc(x.title)}</h3>${(x.paragraphs||[]).map(p=>`<p style="margin:0 0 7px">${esc(p)}</p>`).join('')}<p style="margin:0 0 7px"><b>${esc(x.decision)}</b></p>${pcards(x.products||[],'비교 품번')}${ev(x.evidence,{label:'수치와 출처'})}</article>`).join('')}</div>`:''}
   ${KC.length?`<div class="krcn"><div class="h4">한국과 중국은 이렇게 다르게 팔렸습니다</div><div class="tw"><table class="kct kc14"><colgroup><col style="width:17%"><col style="width:26%"><col style="width:26%"><col style="width:31%"></colgroup><tr><th></th><th>한국</th><th>중국</th><th>그래서 ${PL}</th></tr>${KC.map(x=>`<tr><td><b>${esc(x.topic||x.what)}</b></td><td>${esc(x.kor)}</td><td>${esc(x.chn)}</td><td>${esc(x.so)}</td></tr>`).join('')}</table></div></div>`:''}`;
  const R13RISK=()=>RK.length?`<div class="h4" style="margin-top:12px">언제 다시 보나 — 이 계획이 틀릴 수 있는 곳</div><div class="tw"><table class="kct"><colgroup><col style="width:36%"><col style="width:32%"><col style="width:32%"></colgroup><tr><th>틀릴 수 있는 이유</th><th>언제 · 무엇을 본다</th><th>기준에 못 미치면</th></tr>${RK.map(x=>`<tr><td>${esc(x.what)}</td><td>${esc(x.check)}</td><td>${esc(x.then)}</td></tr>`).join('')}</table></div>`:'';
  $('#pt1').innerHTML=`<div class="r10">
   ${R13?R13HEAD():`   <div class="hq">${PL} ${esc(IN)}${(c=>{const k=c.charCodeAt(0)-0xAC00; return k>=0&&k<11172?(k%28?'은':'는'):'은'})((IN||'').slice(-1))} ${esc(CP.volume||VB)} 대비 <b class="${cls(vp)}">${vp<0?Math.abs(vp).toFixed(1)+'%':sg(vp)}</b> ${verb}</div>
   <div class="hs">물량 ${esc(CP.volume||VB)} ${n(vbT)}pcs → ${PL} <b>${n(vtT)}pcs</b> <span class="rg">(한국 <b class="${cls((PLN.vs_base_pct||{}).KOR)}">${sg((PLN.vs_base_pct||{}).KOR)}</b> · 중국 <b class="${cls((PLN.vs_base_pct||{}).CHN)}">${sg((PLN.vs_base_pct||{}).CHN)}</b>)</span> · 모델 ${B} ${C.models_base}개 → <b>${C.models_to}개</b> <span class="note">(${/입고$/.test(CP.volume||"")?`${S} 판매 시즌 모델 ${C.models_from}개 · ${SC.closed?"":"판매 진행 중 · "}${(P.meta||{}).sales_week||""} 기준`:`${S} 판매 시즌 입고 ${n(SC.stor_cy)}pcs · 모델 ${C.models_from}개`})</span></div>
   ${C.recommend_basis?`<p class="note">${esc(C.recommend_basis)}</p>`:''}
   ${C.order_note?`<p class="note"><b>${esc(C.order_note)}</b></p>`:''}
   <div class="r4">${RL.map(([k,l])=>`<div><span>${l}</span><p>${(t=>{const i=t.indexOf(' — '); return i>0?esc(t.slice(0,i))+`<span class="so2">→ ${esc(t.slice(i+3))}</span>`:esc(t)})(RN[k]||'–')}</p>${ev((C.reasons_evidence||{})[k],{label:'이유의 근거'})}</div>`).join('')}</div>
   ${KC.length?`<div class="krcn"><div class="h4">한국과 중국은 이렇게 다르게 팔렸습니다</div><div class="tw"><table class="kct"><tr><th></th><th>한국</th><th>중국</th><th>그래서 ${PL}</th></tr>${KC.map(x=>`<tr><td><b>${esc(x.topic||x.what)}</b></td><td>${esc(x.kor)}</td><td>${esc(x.chn)}</td><td>${esc(x.so)}</td></tr>`).join('')}</table></div></div>`:''}
`}
   <details class="evt"><summary>${R13?'왜 이 물량인가 — 점검 조건, 지역별 물량·TAG, 조합별 계산, 시장 참고':'왜 이 물량인가 — 지역별 물량·TAG, 칸별 계산'}</summary>${R13?R13RISK():''}
    ${T.headline||!CORE?`<p class="hl" style="margin:10px 0 6px">${esc(T.headline||'')}</p>`:''}${C.why||!CORE?`<p>${esc(C.why||'')}</p>`:''}
    <div class="tw"><table class="rgt"><tr><th></th><th>한국</th><th>중국</th><th>${esc(EX.name||'동남아 등')}</th><th>전체</th></tr>
     <tr><td>모델 수<div class="note">${B} → ${PL}</div></td><td>${mod(K.models_base,K.models_to)}</td><td>${mod(Cn.models_base,Cn.models_to)}</td><td>–</td><td>${mod(C.models_base,C.models_to)}</td></tr>
     <tr><td>물량(pcs)<div class="note">${VB} → ${PL}</div></td><td>${vol(vbK,K.volume_to)}</td><td>${vol(vbC,Cn.volume_to)}</td><td>${vol(vbE,vtE)}</td><td>${vol(vbT,vtT)}</td></tr>
     <tr><td>${S} 입고(pcs)<div class="note">참고</div></td><td>${n(SK.stor_cy)}</td><td>${n(SCn.stor_cy)}</td><td>${n(EX.stor_cy)}</td><td>${n(SC.stor_cy)}</td></tr>
     ${(()=>{const q=o=>(SC.closed?o.st_cy:(o.est_close_st??o.st_cy)); return `<tr><td>${S} ${SC.closed?'판매율':'예상 마감 판매율'}<div class="note">${Y} 마감</div></td><td>${q(SK)??'–'}%<div class="note">${SK.ly_close_st??'–'}%</div></td><td>${q(SCn)??'–'}%<div class="note">${SCn.ly_close_st??'–'}%</div></td><td>${q(EX)??'–'}%<div class="note">${EX.ly_close_st??'–'}%</div></td><td>${q(SC)??'–'}%<div class="note">${SC.ly_close_st??'–'}%</div></td></tr>`})()}
     ${(!CORE||K.tag||Cn.tag)?`<tr><td>TAG 지금<div class="note">${S}에 지역 평균 이상 팔린 모델의 정가 가운데값(판매 수량 기준 — 많이 팔린 정가 쪽)</div></td><td>${won((K.tag||{}).now)}</td><td>${yuan((Cn.tag||{}).now)}</td><td>–</td><td>–</td></tr>
     <tr><td>TAG 권장</td><td><b>${esc((K.tag||{}).to||'–')}</b></td><td><b>${esc((Cn.tag||{}).to||'–')}</b></td><td>–</td><td>–</td></tr>`:''}</table></div>
    <p class="note" style="margin:4px 0 0">${esc(C.region_count_note||'한 모델이 여러 지역에 나가므로 지역별 모델 수의 합은 전체보다 큽니다.')} ${C.other_regions_note?`${esc(C.other_regions_note)} (기준 ${n(vbE)}pcs).`:(()=>{const ru=String((PLN&&PLN.etc_rule)||''); if(!ru) return ''; const m=ru.match(/×\s*1\((.+)\)\s*$/); if(m) return `동남아 등은 ${esc(CP.volume||VB)}와 같은 ${n(vbE)}pcs로 둡니다(${esc(m[1])}).`; return `동남아 등은 ${esc(CP.volume||VB)} ${n(vbE)}pcs에 한국+중국 물량과 같은 증감률을 적용해 ${n(PLN.ETC!=null?PLN.ETC:vtE)}pcs로 잡습니다.`})()}</p>
    <div class="h4" style="margin-top:14px">${R13?'잘 팔린 조합은 더 늘립니다 — 조합('+CAXN+')별 계산':'잘 팔린 칸은 더 늘립니다 — 칸(라이프스타일 × 핏)별 계산'}</div>${cellsHtml}
    ${C.hits_why?`<p style="margin:8px 0 0"><b>그래서</b> ${esc(C.hits_why)}</p>`:''}
    <div class="ga" style="margin-top:10px"><b>시장 참고 (물량에 곱하지 않음)</b>
     <div style="margin-top:4px"><b>한국</b> ${/자료 없음/.test((G.KOR||{}).src||'')?'자료 없음':(gK==null?'네이버 검색량 — '+esc(((G.KOR||{}).src||'').replace(/^[^:]*:\s*/,'')):sg(gK))}${gK==null&&(G.KOR||{}).src?` <span class="note">(${esc(((G.KOR||{}).src.match(/\d{4}-\d\d-\d\d~\d{4}-\d\d-\d\d/)||[''])[0])} · 전년 같은 주 대비 · 키워드별)</span>`:''}</div>
     <div><b>중국</b> ${C.china_market_note?esc(C.china_market_note):`티몰 카테고리 ${/자료 없음|리포트 없음|매출이 없음/.test((G.CHN||{}).src||'')?'자료 없음':sg(gC)} <span class="note">(${esc((G.CHN||{}).src||'')})</span>`}</div>
     ${C.growth_why?`<div style="margin-top:4px">${esc(C.growth_why)}</div>`:''}</div>
    ${[K.why?`<p class="note" style="margin:6px 0 0"><b>한국</b> ${esc(K.why)}</p>`:'',Cn.why?`<p class="note" style="margin:4px 0 0"><b>중국</b> ${esc(Cn.why)}</p>`:'',C.sku_why?`<p class="note" style="margin:4px 0 0"><b>SKU</b> ${esc(C.sku_why)}</p>`:'',
      (K.tag||{}).why?`<p class="note" style="margin:6px 0 0"><b>한국 TAG</b> ${esc(K.tag.why)}</p>`:'',(Cn.tag||{}).why?`<p class="note" style="margin:4px 0 0"><b>중국 TAG</b> ${esc(Cn.tag.why)}</p>`:''].join('')}
   </details></div>`;
 } else
 $('#pt1').innerHTML=`<div class="t1"><div class="big">${mc(C.move)}<b class="${cls(C.models_pct)}">${sg(C.models_pct)}</b><div class="u">모델 수 · ${B} 대비</div>
   <div class="sub">모델 ${B} ${C.models_base}개 → ${PL} <b>${C.models_to}개</b></div><div class="sub note">${dm(C.models_base,C.models_to)} · ${S} 판매 시즌 ${C.models_from}개</div>
   ${C.sku_to?`<div class="sub">컬러 수 ${B} ${C.sku_base} → ${PL} <b>${C.sku_to}</b></div><div class="sub note">${S} 판매 시즌 ${C.sku_from}개</div>`:''}
   <div class="aux"><span>물량</span>${VB} ${n(vbT)}pcs → ${PL} <b>${n(vtT)}pcs</b> <b class="${cls(pc(vbT,vtT))}">${sg(pc(vbT,vtT))}</b>${showStor?`<div class="note">${S} 입고 ${n(SC.stor_cy)}pcs 대비 ${sg(pc(SC.stor_cy,vtT))}</div>`:''}${CP.note?`<div class="note">${esc(CP.note)}</div>`:''}</div></div>
   <div class="tx"><p class="hl">${esc(T.headline)}</p><p>${esc(C.why)}</p>
   <div class="tw"><table class="rgt"><tr><th></th><th>한국</th><th>중국</th><th>${esc(EX.name||'동남아 등')}</th><th>전체</th></tr>
    <tr><td>${S} 판매 비중<div class="note">세 지역 합 100%</div></td><td>${SK.sale_share??'–'}%</td><td>${SCn.sale_share??'–'}%</td><td>${EX.sale_share??'–'}%</td><td>100%</td></tr>
    <tr><td>모델 수<div class="note">${B} → ${PL}</div></td><td>${mod(K.models_base,K.models_to)}</td><td>${mod(Cn.models_base,Cn.models_to)}</td><td>–</td><td>${mod(C.models_base,C.models_to)}</td></tr>
    <tr><td>물량(pcs)<div class="note">${VB} → ${PL}</div></td><td>${vol(vbK,K.volume_to)}</td><td>${vol(vbC,Cn.volume_to)}</td><td>${vol(vbE,vtE)}</td><td>${vol(vbT,vtT)}</td></tr>
    ${showStor?`<tr><td>${S} 입고(pcs)<div class="note">참고</div></td><td>${n(SK.stor_cy)}</td><td>${n(SCn.stor_cy)}</td><td>${n(EX.stor_cy)}</td><td>${n(SC.stor_cy)}</td></tr>`:''}
    <tr><td>TAG 지금<div class="note">${S} 적중 모델(그 지역 평균 판매율 이상)의 TAG 가운데값</div></td><td>${won((K.tag||{}).now)}</td><td>${yuan((Cn.tag||{}).now)}</td><td>–</td><td>–</td></tr>
    <tr><td>TAG 권장</td><td><b>${esc((K.tag||{}).to||'–')}</b></td><td><b>${esc((Cn.tag||{}).to||'–')}</b></td><td>–</td><td>–</td></tr></table></div>
   <p class="note" style="margin:4px 0 0">한 모델이 여러 지역에 나가므로 지역별 모델 수의 합은 전체보다 큽니다.</p>
   ${(()=>{const CL=SC.cells; if(!CL||!(CL.rows||[]).length) return ''; const rd=CP.volume&&!/입고$/.test(CP.volume);
     const AL=(P.alloc||{}), CT=AL.cells_to||null, LF=AL.life||{};
     const rows=CL.rows.filter(r=>r.n_cy||r.n_base||(CT||[]).some(c=>c.lifestyle===r.lifestyle&&c.fit===r.fit&&c.models_to));
     const kc=(r,k)=>{const g=r.reg||{}; return ((g.KOR||{})[k]||0)+((g.CHN||{})[k]||0)};
     const m28=r=>{if(!CT) return null; const c=CT.find(c=>c.lifestyle===r.lifestyle&&c.fit===r.fit); return c?(c.models_to||0):0};
     const v28=r=>{const c=((LF[r.lifestyle]||{}).cells||{})[r.fit]; if(!c) return m28(r)?null:0; const k=c.KOR, h=c.CHN; if(k==null&&h==null) return null; return (k||0)+(h||0)};
     const vc=v=>/늘릴 후보/.test(v)?'up':(/많이 실음/.test(v)?'dn':'eq');
     const ps=(a,b)=>a&&b!=null?`<span class="${cls(pc(a,b))}">${sg(pc(a,b))}</span>`:'–';
     return `<details class="evt" open><summary>잘 팔린 상품은 더 늘리나? — 칸별 ${S} 수요 · ${rd?CP.volume:B} · ${PL} 권장</summary>
     <p class="note" style="margin:6px 0">${esc(CL.rule)}. 물량은 모두 한국+중국 합계(pcs)입니다.${CT?` ${PL} 물량 = 이어 가는 칸은 그 칸의 수요만큼(시장 성장 가정 반영, 모델 수와 무관), 빼는 칸의 몫은 새 칸에 같은 라이프스타일 모델당 수요만큼 주고 남으면 이어 가는 칸에 수요 비례로 더한 계산값.`:''}</p>
     <div class="tw"><table class="cellt"><tr><th${CAXT()}>${CAXN}</th><th>${S} 모델</th><th>${S} ${SC.closed?'판매율':'예상 마감 판매율'}</th><th>${S} 입고</th><th>수요</th><th>${B} 모델</th>${rd?`<th>${CP.volume}</th><th>발주 ÷ 수요</th>`:''}${CT?`<th>${PL} 모델</th><th>${PL} 물량</th><th>${S} 입고 대비</th>${rd?`<th>${CP.volume} 대비</th>`:''}`:''}<th>판정</th></tr>
     ${rows.map(r=>{const v=v28(r), m=m28(r); return `<tr><td><b>${esc(r.lifestyle)}</b> × ${esc(r.fit)}${r.hit?' <span class="chip">잘 팔림</span>':''}</td><td>${r.n_cy}</td><td>${r.n_cy?((SC.closed?r.st_cy:r.est_close_st)??'–')+'%':'–'}</td><td>${n(kc(r,'stor'))}</td><td>${n(kc(r,'demand'))}</td><td>${r.n_base}</td>${rd?`<td>${n(r.ord_kc||0)}</td><td>${r.ord_vs_demand!=null&&r.n_cy&&r.n_base?r.ord_vs_demand.toFixed(2)+'배':'–'}</td>`:''}${CT?`<td><b>${m??'–'}</b></td><td><b>${v==null?(m?'계산 불가':'–'):n(v)}</b></td><td>${v!=null&&kc(r,'stor')?ps(kc(r,'stor'),v):'–'}</td>${rd?`<td>${v!=null&&r.ord_kc?ps(r.ord_kc,v):'–'}</td>`:''}`:''}<td><span class="mv ${vc(r.verdict)}">${esc(r.verdict)}</span></td></tr>`}).join('')}</table></div>
     ${C.hits_why?`<p style="margin:8px 0 0"><b>그래서</b> ${esc(C.hits_why)}</p>`:''}</details>`})()}
   <p class="ga"><b>시장 성장 가정 ${sg(C.growth_assumption_pct)}</b> ${esc(C.growth_why||'')}</p>
   <details class="evt"><summary>한국·중국 설명과 TAG 근거 보기</summary>
   ${[K.why?`<p class="note" style="margin:6px 0 0"><b>한국</b> ${esc(K.why)}</p>`:'',Cn.why?`<p class="note" style="margin:4px 0 0"><b>중국</b> ${esc(Cn.why)}</p>`:'',C.sku_why?`<p class="note" style="margin:4px 0 0"><b>SKU</b> ${esc(C.sku_why)}</p>`:'',
      (K.tag||{}).why?`<p class="note" style="margin:6px 0 0"><b>한국 TAG</b> ${esc(K.tag.why)}</p>`:'',(Cn.tag||{}).why?`<p class="note" style="margin:4px 0 0"><b>중국 TAG</b> ${esc(Cn.tag.why)}</p>`:''].join('')}
   ${Object.keys(RS).length?`<div class="rs2">${Object.entries(RS).map(([k,v])=>`<span><b>${esc(k)}</b>${esc(String(v).replace(new RegExp('^'+k+'\\s*[:：]\\s*'),''))}</span>`).join('')}</div>`:''}</details>
   <details class="evt"><summary>${PL} 물량은 이렇게 정했습니다</summary><div class="tw"><table class="rgt"><tr><th></th><th>한국</th><th>중국</th><th>${esc(EX.name||'동남아 등')}</th><th>전체</th></tr>
    ${SC.closed?`<tr><td>${S} 실제 판매(pcs)</td><td>${n(SK.sale_cy)}</td><td>${n(SCn.sale_cy)}</td><td>${n(EX.sale_cy)}</td><td>${n(SC.sale_cy)}</td></tr>`
      :`<tr><td>${S} 지금까지 판매(pcs)</td><td>${n(SK.sale_cy)}</td><td>${n(SCn.sale_cy)}</td><td>${n(EX.sale_cy)}</td><td>${n(SC.sale_cy)}</td></tr>
        <tr><td>시즌 진도<div class="note">${Y} 같은 주 판매 ÷ ${Y} 마감 판매</div></td><td>${SK.progress_pct??'–'}%</td><td>${SCn.progress_pct??'–'}%</td><td>–</td><td>${SC.progress_pct??'–'}%</td></tr>
        <tr><td>${S} 예상 마감 판매(pcs)</td><td>${n(SK.est_close_sale)}</td><td>${n(SCn.est_close_sale)}</td><td>–</td><td>${n(SC.est_close_sale)}</td></tr>`}
    <tr><td>목표 판매율<div class="note">${Y} 마감 판매율</div></td><td>${SK.target_st??'–'}%</td><td>${SCn.target_st??'–'}%</td><td>–</td><td>${SC.target_st??'–'}%</td></tr>
    <tr><td>시장이 그대로일 때 물량(pcs)<div class="note">판매 ÷ 목표 판매율</div></td><td>${n(SK.vol_g0)}</td><td>${n(SCn.vol_g0)}</td><td>–</td><td>${n(SC.vol_g0)}</td></tr>
    <tr><td>시장 성장 가정</td><td>${sg(K.growth_assumption_pct)}</td><td>${sg(Cn.growth_assumption_pct)}</td><td>–</td><td>${sg(C.growth_assumption_pct)}</td></tr>
    <tr><td><b>${PL} 물량(pcs)</b></td><td><b>${n(K.volume_to)}</b></td><td><b>${n(Cn.volume_to)}</b></td><td><b>${n(vtE)}</b></td><td><b>${n(vtT)}</b></td></tr></table></div><p class="note" style="margin:6px 0 0">${esc(EX.name||'동남아 등')}: ${S} 판매율 ${EX.st_cy??'–'}%(${Y} 마감 ${EX.ly_close_st??'–'}%). 따로 계산하지 않고 전체 물량에서 한국·중국을 뺀 나머지입니다.</p></details></div></div>`;
 const SL={}; ((P.scale||{}).lifestyles||[]).forEach(x=>SL[x.value]=x);
 const LS=(T.lifestyles||[]).slice().sort((a,b)=>(b.models_to||0)-(a.models_to||0)), mx=Math.max(1,...LS.map(x=>Math.max(x.share_from||0,x.share_to||0)));
 const lv=(x,rg,lbl)=>{const xr=(x.regions||{})[rg]||{}, sr=((SL[x.value]||{}).regions||{})[rg]||{}, a=sr.vol_base, b=xr.volume_to;
   if(xr.note&&!b) return `<div><span class="note">${lbl}</span> ${esc(xr.note)}</div>`; const p=pc(a,b);
   return `<div><span class="note">${lbl}</span> ${n(a)} → <b>${n(b)}</b> <span class="${cls(p)}">${a?sg(p):(b?'새로 넣음':'')}</span></div>`};
 if(LS.length&&LS.every(x=>x.short)){
  const kcv=x=>{const R_=x.regions||{}; const a=(((SL[x.value]||{}).regions||{}).KOR||{}).vol_base||0, a2=(((SL[x.value]||{}).regions||{}).CHN||{}).vol_base||0; return [a+a2,(R_.KOR||{}).volume_to||0,(R_.CHN||{}).volume_to||0]};
  $('#pt2').innerHTML=`<div class="l10">${LS.map(x=>{const [vb,k,c]=kcv(x), v=k+c, p=pc(vb,v); return `<div class="lr10">
   <div class="top"><b class="nm">${esc(x.value)}</b><span class="note">모델</span>${mc(x.move)}${vb||v?`<span class="note">물량</span><span class="mv ${p>=5||(!vb&&v)?'up':(p<=-5?'dn':'eq')}">${p>=5||(!vb&&v)?'▲ 늘림':(p<=-5?'▼ 줄임':(Math.round(p*10)/10>0?'■ 소폭 늘림':(Math.round(p*10)/10<0?'■ 소폭 줄임':'■ 그대로')))}</span>`:''}<span class="kv">모델 ${x.models_base} → <b>${x.models_to}</b></span><span class="kv">물량 ${n(vb)} → <b>${n(v)}pcs</b> <b class="${cls(p)}">${vb?sg(p):(v?'새로 넣음':'')}</b></span></div>
   <p class="sh">${esc(x.short)}</p>
   <details class="evt"><summary>자세히</summary>
    <div class="vp2" style="margin:8px 0">${lv(x,'KOR','한국')}${lv(x,'CHN','중국')}</div>
    ${x.sku_to!=null?`<div class="note">컬러 수 ${x.sku_base??'–'} → ${x.sku_to} · ${S} 판매 시즌 모델 ${x.models_from}개 · 한국+중국 물량 비중 ${x.share_from??'–'}% → ${x.share_to??'–'}%</div>`:''}
    <p class="wy" style="margin:8px 0 0">${esc(x.why)}</p></details></div>`}).join('')}</div>
   <p class="note" style="margin:8px 0 0">키운다·줄인다·유지 = ${B} 대비 모델 수 변화(+5% 이상 / −5% 이하 / 그 사이). 물량은 한국+중국 합계, ${VB} 대비.</p>`;
 } else
 $('#pt2').innerHTML=`<div class="t2"><div class="lh"><span>라이프스타일</span><span>모델 수 ${B} → ${PL}</span><span>컬러 수 ${B} → ${PL}</span><span>물량(pcs) ${VB} → ${PL}</span><span>물량 비중 <i class="k0"></i>${VB} <i class="k1"></i>${PL}</span><span>이유</span></div>${LS.map(x=>`<div class="lr">
   <div class="nm"><b>${esc(x.value)}</b>${mc(x.move)}</div>
   <div class="md"><b>${x.models_base} → ${x.models_to}개</b><div class="note">${dm(x.models_base,x.models_to)} · ${S} 판매 시즌 ${x.models_from}개</div></div>
   <div class="md">${x.sku_to!=null?`${x.sku_base??'–'} → <b>${x.sku_to}</b><div class="note">${S} ${x.sku_from??'–'}개</div>`:'–'}</div>
   <div class="vp2">${lv(x,'KOR','한국')}${lv(x,'CHN','중국')}</div>
   <div class="br"><div><i class="b0" style="width:${(x.share_from||0)/mx*100}%"></i><span>${(x.share_from??'–')}%</span></div><div><i class="b1" style="width:${(x.share_to||0)/mx*100}%"></i><span>${(x.share_to??'–')}%</span></div></div>
   <div class="wy">${esc(x.why)}</div></div>`).join('')}</div>
   <p class="note" style="margin:8px 0 0">키운다·줄인다·유지 = ${B} 대비 모델 수 변화(+5% 이상 / −5% 이하 / 그 사이). 물량은 ${VB} 대비이고, ${S} 판매 시즌 숫자는 참고로 함께 적었습니다.</p>`;
 const NW=T.new||[], HR=T.hero||[];
 const strip=(lbl,html)=>html?`<div class="sg"><div class="sl">${lbl}</div><div class="srow">${html}</div></div>`:'';
 $('#pt3').innerHTML=`<div class="t3s">${NW.length||!CORE?`<div class="h3">신규로 넣을 것 <span class="note">${NW.length}묶음 · ${NW.reduce((a,x)=>a+(x.count||0),0)}개</span></div>`:''}
   ${NW.map(x=>{const mlb=[...new Set([...(x.products||[]),...(x.like?[x.like]:[]),...((x.why||'').match(/\b[0-9][A-Z]{4}[A-Z0-9]{4,5}\b/g)||[])])].filter(c=>P.styles[c]).map(pcard).join(''), mk=(x.cites||[]).filter(i=>(P.market||{})[i]).map(mcard).join('');
     return `<div class="nw2"><div class="nt"><div class="nh"><b>${esc(x.name)}</b><span class="chip">${esc(x.lifestyle||'')}</span><b class="ct">${x.count}개</b></div>
     <div class="note">${esc(x.labels||'')}</div><p>${esc(x.why||'')}</p></div><div class="nc">${strip('MLB 닮은 상품 (판매 시즌)',mlb)}${strip('시장 상품',mk)}</div></div>`}).join('')}
   ${HR.length||!CORE?`<div class="h3" style="margin-top:18px">주력으로 밀 것 <span class="note">${HR.length}개</span></div>
   <div class="hrow">${HR.map(h=>`<div class="hi2">${pcard(h.part_cd)}${(h.lifestyle||h.why||!CORE)?`<p><span class="chip">${esc(h.lifestyle||'')}</span> ${esc(h.why||'')}</p>`:''}${pcards((h.products||((h.why||'').match(/\b[0-9][A-Z]{4}[A-Z0-9]{4,5}\b/g)||[])).filter(c=>c!==h.part_cd),'문장에 나온 MLB 품번')}</div>`).join('')}</div>`:''}</div>`;
})();
// 파트 1: 구성 적중률
(function(){const H=(P.scale||{}).hits, el=$('#hits'); if(!H||!el) return; const SE=(P.meta&&P.meta.seasons)||{}, S=SE.sales||'26F', L=(SE.ly||'25F')+' 마감';
 const RN={TTL:'전체',KOR:'한국',CHN:'중국'};
 const row=(ses,lbl,r)=>{const h=(H[ses]||{})[r]; if(!h) return ''; const k=h.hit_rate?h.hit_stor_share/h.hit_rate:null; const vd=k==null?'':(k>=1.1?`<span class="mv up">더 실음</span> <span class="note">적중 스타일에 스타일 수 비중보다 입고를 더 실음 (${k.toFixed(2)}배)</span>`:(k<=0.9?`<span class="mv dn">덜 실음</span> <span class="note">적중 스타일에 스타일 수 비중보다 입고를 덜 실음 (${k.toFixed(2)}배)</span>`:`<span class="mv eq">비슷하게 실음</span> <span class="note">적중 스타일에 스타일 수 비중만큼 입고를 실음 (${k.toFixed(2)}배)</span>`));
  return `<tr class="${r==='TTL'?'hT':''}${r==='TTL'&&ses==='ly'?' hS':''}"><td>${lbl}</td><td>${RN[r]}</td><td>${h.n}개 중 <b>${h.hits}개</b></td><td><b>${h.hit_rate}%</b></td><td>${h.avg_st}%</td><td>${h.hit_stor_share}%</td><td>${h.hit_sale_share}%</td><td>${vd}</td></tr>`};
 el.innerHTML=`<div class="card" style="margin-top:6px"><h3 style="margin-top:0">구성 적중률 — 평균 이상 팔린 상품이 몇 개였고, 거기에 물량을 얼마나 실었나</h3>
  <div class="tw"><table class="hitt"><tr><th>시즌</th><th>지역</th><th>평균 이상 팔린 스타일</th><th>적중률</th><th>평균 판매율</th><th>그 스타일의 입고 비중</th><th>그 스타일의 판매 비중</th><th>판정</th></tr>
  ${['TTL','KOR','CHN'].map(r=>row('cy',S,r)).join('')}${['TTL','KOR','CHN'].map(r=>row('ly',L,r)).join('')}</table></div>
  <p class="note" style="margin:8px 0 0">적중 = 판매율이 그 지역·시즌 평균 이상인 스타일. 판정 = 적중 스타일이 받은 입고 비중 ÷ 적중 스타일 수 비중(적중률). 1배보다 크면 잘 팔린 상품에 물량을 더 실은 것, 작으면 덜 실은 것입니다.</p>
  ${pcards(((H.cy||{}).TTL||{}).hit_codes||[],`${S} 평균 이상 팔린 스타일 (판매량 순)`)}</div>`;})();
// 파트 끝 결론 → 전략 상자 (3-O)
(function(){const PT=A.parts||{}; ['sales','region','market','dna','line','plan'].forEach(k=>{const q=PT[k], el=$('#end_'+k); if(!q||!el) return;
  el.innerHTML=`<div class="pend"><div class="c"><div class="k">이 파트의 결론</div><p>${esc(q.conclusion)}</p></div><div class="s"><div class="k">그래서 전략</div><ol>${(q.strategy||[]).map(s=>`<li>${esc(s)}</li>`).join('')}</ol></div></div>${(q.evidence||[]).length?`<div class="pend-ev">${ev(q.evidence,{label:'결론 근거 숫자'})}</div>`:''}`;});
 const XC=(A.directions||{}).cross_checks||[]; if(XC.length&&$('#xchk')) $('#xchk').innerHTML=`<div class="card" style="margin-top:16px"><h3 style="margin-top:0">사내 다른 분석과 대조 <span class="note" style="font-weight:400">같은 결론인지, 다르면 왜 다른지</span></h3><div class="tw"><table class="xct"><tr><th>자료</th><th>그쪽 결론</th><th>이 보고서</th><th>차이와 이유</th></tr>${XC.map(x=>`<tr><td><b>${esc(x.source)}</b></td><td>${esc(x.they_say)}</td><td>${esc(x.we_say)}</td><td>${esc(x.why_differ)}</td></tr>`).join('')}</table></div></div>`;})();
(function(){const W=P.web||{}, root=document.querySelector('main'); if(!root) return;
 const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>/\[\d+\]/.test(n.nodeValue)&&!n.parentElement.closest('a,script,style')?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_REJECT}); const L=[]; while(tw.nextNode()) L.push(tw.currentNode);
 L.forEach(nd=>{const s=nd.nodeValue, fr=document.createDocumentFragment(); let last=0; s.replace(/\[(\d+)\]/g,(m,i,off)=>{fr.appendChild(document.createTextNode(s.slice(last,off))); const w=W[i]; if(w&&w.u){const a=document.createElement('a'); a.href=w.u; a.target='_blank'; a.rel='noopener'; a.className='cite'; a.title=w.t||''; a.textContent=m; fr.appendChild(a)} else {const sp=document.createElement('span'); sp.className='cite0'; sp.title=(w&&w.t)||''; sp.textContent=m; fr.appendChild(sp)} last=off+m.length; return m}); fr.appendChild(document.createTextNode(s.slice(last))); nd.parentNode.replaceChild(fr,nd);});})();
// core 모드: 분석 글이 없어 비어 있는 블록은 숨긴다(코드가 pack 으로 그린 표·그래프는 그대로)
if(CORE){const empty=el=>!el||getComputedStyle(el).display==='none'||(!el.querySelector('img,canvas,svg')&&!(el.textContent||'').trim());
 const nav=h=>document.querySelectorAll('.cnav a.ch[href="'+h+'"]').forEach(a=>a.remove());
 document.querySelectorAll('main details.fold,main details.apx-in,#apx>details').forEach(d=>{const b=[...d.children].filter(c=>c.tagName!=='SUMMARY'); if(b.every(empty)) d.remove();});
 document.querySelectorAll('#dec .card,#salesX,main .card').forEach(c=>{if(c.id==='sumBox'||c.closest('#dec')) return; if(empty(c)) c.remove();});
 const dh=$('#dirH'); if(dh&&empty($('#dir'))&&empty($('#xchk'))) dh.remove();
 const ov=$('#ov'); if(ov){const wb=$('#whyBox'), bg=ov.querySelector('.ov2 .big'); if(empty(wb)&&bg&&empty(bg)){const r=ov.querySelector('.ov2'); if(r) r.remove();}
  if(![...ov.children].some(c=>!c.classList.contains('sh')&&!empty(c))){ov.remove(); nav('#ov');}}
 document.querySelectorAll('section.part').forEach(s=>{if([...s.children].every(c=>c.classList.contains('ph')||empty(c))){nav('#'+s.id); s.remove();}});
 const ap=$('#apx'); if(ap&&![...ap.children].some(c=>!c.classList.contains('sh')&&!empty(c))){ap.remove(); nav('#apx');}
 window.dispatchEvent(new Event('scroll'));}
const TABS=['t1'];
function show(t){document.body.dataset.tab='t1';}
function route(jump){const h=decodeURIComponent(location.hash.slice(1)); if(!h||TABS.includes(h)){if(jump)scrollTo(0,0);return}
  const el=document.getElementById(h); if(!el) return;
  for(let d=el.closest('details');d;d=d.parentElement&&d.parentElement.closest('details')) d.open=true;
  const d=el.querySelector&&el.querySelector('details.more'); if(d&&el.classList.contains('plan'))d.open=true;
  requestAnimationFrame(()=>{scrollTo(0,el.getBoundingClientRect().top+scrollY-70)});}
addEventListener('hashchange',()=>route(true)); route(false);
"""


def season_text(txt, p):
    """화면 틀(CSS·JS·HTML)에 적힌 26F·25F·27F를 자료 묶음의 시즌으로 바꾼다. 데이터(JSON)에는 손대지 않는다."""
    se = (p.get("meta") or {}).get("seasons") or {}
    sales, ly, plan = se.get("sales", "26F"), se.get("ly", "25F"), se.get("plan", "27F")
    if (sales, ly, plan) == ("26F", "25F", "27F") and se.get("plan_has_raw", True):
        return txt
    if se.get("sales_closed"):
        txt = txt.replace("작년 같은 주", f"{ly} 마감").replace("25F 같은 주", "25F 마감").replace("같은 주와 비교", "마감끼리 비교")
    base = se.get("base", plan)
    base_lbl = f"{plan} RAW" if se.get("plan_has_raw", True) else f"기준 구성({base} {se.get('base_kind', 'RAW')})"
    if not se.get("plan_has_raw", True):
        txt = txt.replace("27F 기획 품번(RAW)", f"기준 구성 품번({base} RAW)").replace("27F 기획 품번", f"기준 구성({base}) 품번")
    txt = txt.replace("지금 27F RAW", "\x00B").replace("27F RAW", "\x00B").replace("27F", "\x00P").replace("26F", "\x00S").replace("25F", "\x00L")
    now_lbl = base_lbl if not se.get("plan_has_raw", True) else "지금 " + base_lbl
    return txt.replace("\x00B", now_lbl).replace("\x00P", plan).replace("\x00S", sales).replace("\x00L", ly)


# 12/7 사용자: ACC 는 임의 세 글자(UBC·CRB …) 대신 PRCS.DB_PRDT.TYPE1 값 그대로 표기. 페이지(시즌)마다 묶은 절까지 ' · ' 로.
TYPE1_FIX = {"SUNGLASSES": "SUNGLASS"}        # PREP CATEGORY 와 DB_PRDT TYPE1 표기가 다른 것


def _acc_type1():
    try:
        g = json.loads((ROOT / "plan/acc_groups.json").read_text(encoding="utf-8"))
    except Exception:
        return {}
    subs, out = g.get("subs", {}), {}
    cats = lambda k: [TYPE1_FIX.get(x["category"], x["category"]) for x in subs.get(k, {}).get("prep", []) if not x.get("item_only")]  # noqa: E731  (ETC ACC 안 품목만 가져온 것은 표기에서 뺌)
    for p in g.get("pages", []):
        seen = []
        for c in cats(p["item"]) + [c for sec in p.get("sections", []) for c in cats(sec.get("sub") or sec["key"])]:
            if c not in seen:
                seen.append(c)
        if seen:
            out[p["stem"]] = " · ".join(seen)
    return out


ACC_TYPE1 = _acc_type1()


def sub_type1(key):
    """하위 카테고리 키(UBC·WTC …) → DB_PRDT TYPE1 표기"""
    try:
        sub = json.loads((ROOT / "plan/acc_groups.json").read_text(encoding="utf-8"))["subs"].get(key) or {}
    except Exception:
        return key
    cs = [TYPE1_FIX.get(x["category"], x["category"]) for x in sub.get("prep", []) if not x.get("item_only")]
    return " · ".join(dict.fromkeys(cs)) or key


def stem_code(stem):
    item = stem.split("_")[0]
    if stem in ACC_TYPE1:
        return ACC_TYPE1[stem]
    return f"{item} (codex)" if stem.endswith("_codex") else item


def _pstem(pack, item):
    """팩 → 페이지 STEM(시즌 꼬리 _28S 는 기획 시즌이 S 일 때)"""
    pl = ((pack.get("meta") or {}).get("seasons") or {}).get("plan") or ""
    return f"{item}_{pl}" if pl.endswith("S") and f"{item}_{pl}" in ACC_TYPE1 else item


def acc_code_js(stem):
    """12/7 ACC 화면 표기: 렌더러·팩 문구에 남은 세 글자 코드(SNK·RUN·TOB …)를 화면 글자에서만 DB_PRDT TYPE1 으로 바꾼다(자료 키·링크는 그대로)."""
    if stem not in ACC_TYPE1:
        return ""
    try:
        subs = json.loads((ROOT / "plan/acc_groups.json").read_text(encoding="utf-8"))["subs"]
    except Exception:
        subs = {}
    m = {k: sub_type1(k) for k in subs}
    m[stem.split("_")[0]] = ACC_TYPE1[stem]
    m = {k: v for k, v in m.items() if v and not v.startswith(k) and k not in ("ETC", "TTL", "KOR", "CHN")}   # ETC = 지역 '동남아 등'·'ETC ACC' 와 겹침
    return ("<script>(function(){const M=" + json.dumps(m, ensure_ascii=False) + ",R=new RegExp('(^|[^A-Za-z0-9_/.#-])(" + "|".join(sorted(m, key=len, reverse=True)) + ")(?![A-Za-z0-9_])','g');"
            "const fx=n=>{if(n.nodeType===3){const t=n.nodeValue;if(R.test(t)){R.lastIndex=0;n.nodeValue=t.replace(R,(a,p,c)=>p+M[c]);}R.lastIndex=0;return;}"
            "if(n.nodeType!==1||/^(SCRIPT|STYLE|CODE|INPUT|TEXTAREA)$/.test(n.nodeName))return;n.childNodes.forEach(fx);};"
            "const go=()=>fx(document.body);document.addEventListener('DOMContentLoaded',go);setTimeout(go,0);"
            "new MutationObserver(ms=>ms.forEach(x=>x.addedNodes.forEach(fx))).observe(document.documentElement,{childList:true,subtree:true});})();</script>")


def stem_en(stem):
    """화면 영문 이름 — ACC 는 TYPE1 이 이미 코드 자리에 있으니 비움"""
    item = stem.split("_")[0]
    return "" if stem in ACC_TYPE1 else ITEM_EN.get(item, ("", item))[1]


def stem_label(stem, pack=None):
    """파일 이름(DJ, TR_28S …) → (아이템 코드, 화면 이름)"""
    item = stem.split("_")[0]
    nm = ITEMS.get(item) or ((pack or {}).get("meta") or {}).get("item_name") or item
    plan = "28S" if stem.endswith("_28S") else ""
    return item, f"{stem_code(stem)} {nm}" + (f" · {plan}" if plan else "")


SEASON_GROUPS = [("FW", "26FW 판매 → 27FW 구성 → 27F 기획", lambda s: not s.endswith("_28S")), ("SS", "26SS 판매 → 27SS 구성 → 28S 기획", lambda s: s.endswith("_28S"))]


GROUPS = ["OUTER", "INNER", "BOTTOM", "HEADWEAR", "SHOES", "BAG", "ACC_ETC"]   # Category Analysis NAV 순서(APPAREL 3 · ACC 4)
ACC_GROUPS = {"HEADWEAR", "SHOES", "BAG", "ACC_ETC"}
GROUP_LBL = {"ACC_ETC": "ACC ETC"}
GROUP_PAGES = {"HEADWEAR": ("GRP_HEADWEAR", "모자 그룹 개요"), "BAG": ("GRP_BAG", "가방 그룹 개요"),
               "SHOES": ("GRP_SHOES", "신발 그룹 개요"), "ACC_ETC": ("GRP_ETC_ACC", "기타 ACC 그룹 개요")}   # 그룹 개요 페이지(있으면 그 그룹 목록 맨 위)


NAV_ORDER = ["DJ", "DV", "PD", "FD", "JP", "WJ", "DK", "HD", "MT", "RS", "SWT", "TS", "TO", "PQ", "WS", "DR", "TR", "OP",
             "PT", "WP", "DP", "SP", "SM", "DS", "SK", "SBC", "UBC", "HAT", "BNE", "CHK", "LNR", "RUN", "SNK", "SMS",
             "BGX", "CRB", "HOB", "TOB", "SOX", "POU", "ETC"]   # Category Analysis NAV 순서


def nav_key(stem):
    it = stem.split("_")[0]
    return (NAV_ORDER.index(it) if it in NAV_ORDER else 99, stem)


def glbl(g):
    return GROUP_LBL.get(g, g)


def side_html(stem, stems):
    """사이드바 (Category Analysis 대시보드 방식): 시즌 버튼(L1) → 대분류 OUTER·INNER·BOTTOM(L2) → 아이템(L3).
    season_text 뒤에 끼워 넣는다(26FW 글자가 바뀌지 않게). 바꾸기는 화면 JS(sideNav)가 한다."""
    cur_s = "SS" if stem.endswith("_28S") else "FW"
    cur_g = ITEM_EN.get(stem.split("_")[0], ("INNER", ""))[0]
    l1, l2, l3 = [], [], []
    for key, lbl, fn in SEASON_GROUPS:
        ss = [s for s in stems if fn(s)]
        short = "F/W" if key == "FW" else "S/S"
        sub = "26FW 판매 → 27FW 구성" if key == "FW" else "26SS 판매 → 27SS 구성 → 28S"
        l1.append(f'<button type="button" class="l1{" on" if key == cur_s else ""}" data-s="{key}"><span><b>{short}</b><small>{sub}</small></span><i>{len(ss)}</i></button>')
        for g in GROUPS:
            gs = sorted((s for s in ss if ITEM_EN.get(s.split("_")[0], ("INNER", ""))[0] == g), key=nav_key)
            if g == "OUTER":
                l2.append(f'<div class="lbl gsep" data-s="{key}">APPAREL</div>')
            if g == "HEADWEAR":
                l2.append(f'<div class="lbl gsep" data-s="{key}">ACC</div>')
            l2.append(f'<button type="button" class="l2{" on" if (key == cur_s and g == cur_g) else ""}{" zero" if not gs else ""}" data-s="{key}" data-g="{g}"><span>{glbl(g)}</span><i>{len(gs)}</i></button>')
            gp = GROUP_PAGES.get(g)
            gpl = (f'<a class="sitm{" on" if gp[0] == stem else ""}" href="{gp[0]}.html"><b>개요</b><small>{gp[1]}</small></a>'
                   if gp and (SITE / f"{gp[0]}.html").exists() else "")
            l3.append(f'<div class="l3" data-s="{key}" data-g="{g}"><div class="lbl">{glbl(g)}</div>' + gpl
                      + ("".join(f'<a class="sitm{" on" if s == stem else ""}" href="{s}.html"><b>{html.escape(stem_code(s))}</b><small>{html.escape(ITEMS.get(s.split("_")[0], s))}</small></a>' for s in gs)
                         or '<div class="none">아직 분석한 아이템이 없습니다</div>') + "</div>")
    return (f'<div class="sn" data-cs="{cur_s}" data-cg="{cur_g}"><div class="l1w">{"".join(l1)}</div>'
            f'<div class="l2w">{"".join(l2)}</div><div class="l3w">{"".join(l3)}</div></div>')



def part(n, pid, title, question, body, end=None, fold=None):
    """보고서 파트 하나: 머리(PART n · 제목 · 질문) → 본문 → 근거 자료(접힘) → 결론·전략 상자."""
    folds = "".join(f'<details class="fold"><summary><span>근거 자료</span>{html.escape(s)}</summary><div class="fin">{inner}</div></details>' for s, inner in (fold or []))
    endbox = f'<div id="end_{end}"></div>' if end else ""
    return (f'<section class="rsec part" id="{pid}"><div class="ph"><span class="pn">PART {n:02d}</span><h2>{title}</h2>'
            f'<p class="pq">{question}</p></div>{body}{folds}{endbox}</section>')


def page(stem, a, p, stems=None):
    item = stem.split("_")[0]
    ITEMS.setdefault(item, stem_label(stem, p)[1].split(" ", 1)[1].split(" · ")[0])
    stems = stems or [stem]
    data = json.dumps({"a": a, "p": p}, ensure_ascii=False).replace("</", "<\\/")
    se = (p.get("meta") or {}).get("seasons") or {}
    has_raw = se.get("plan_has_raw", True)
    PQ = a.get("parts") or {}
    q = lambda k, d: html.escape((PQ.get(k) or {}).get("question") or d)
    c6t = "27F 구성 — 지금 vs AI 추천" if has_raw else "28S 제안 구성"
    sales_fold = ('<div class="card" id="salesT"></div><div class="card" style="margin-top:14px" id="salesX"></div>'
                  '<h3 style="margin:18px 0 6px">라벨 효율</h3><p class="lead">평균 대비 = 그 라벨의 판매율이 전체 평균의 몇 배인지. '
                  + ('26F(마감)' if se.get('sales_closed') else '26F(진행)') + '와 25F 같은 주에서 방향이 같으면 확실한 신호입니다. 오른쪽은 모델 비중 26F(회색) → 27F RAW(파랑).</p><div class="grid" id="labels"></div>')
    body = "".join([
        part(1, "c1", "판매 — 무엇이 늘고 무엇이 줄었나", q("sales", "26F에 어떤 라벨이 잘 팔리고 덜 팔렸나"),
             '<div id="hits"></div><div id="sitA"></div><div id="sowhat"></div><div id="subsec"></div>',
             "sales", [("판매 표 · 라벨별 판매율 전체", sales_fold)]),
        part(2, "c2", "한국과 중국", q("region", "한국과 중국에서 같이 잘 팔린 것과 한쪽만 잘 팔린 것은"), '<div id="regv"></div>', "region"),
        part(3, "c3", "시장 · 경쟁사 · SNS · 고객", q("market", "시장이 찾는 것과 27F RAW 구성은 얼마나 맞나"),
             '<div id="sitB"></div><div id="news"></div>', "market",
             [("시장 vs 우리 — 같은 기준으로 맞춘 비교", '<div class="grid g2" id="common"></div>'),
              ("무신사 · 경쟁사 · 전체 출처", '<div id="market"><div id="mkt"></div></div>'),
              ("SNS(인스타) 트렌드", '<div id="snsS"><div id="sns"></div></div>'),
              ("고객 목소리(VOC) — 한국 무신사 후기 · 중국 매장 후기", '<div id="vocS"><div id="voc"></div></div>')]),
        part(4, "c4", "MLB DNA와 27F 방향", q("dna", "DNA·판매·시장이 함께 가리키는 27F 방향은"),
             '<div id="dnafit"></div><div class="sh" id="dirH" style="margin:22px 0 10px"><h2 style="font-size:18px">27F 방향과 근거 대조</h2><p>방향마다 판매·한국 시장·경쟁사·SNS·VOC·전략/회의가 같은 쪽을 가리키는지</p></div><div id="dir"></div><div id="xchk"></div>', "dna"),
        part(5, "c5", "라인별 27F 전략", "라인마다 무엇을 몇 개, 언제, 어느 가격에",
             '<div id="lines"></div><details class="apx-in" style="margin-top:10px"><summary style="cursor:pointer;font-weight:700">가격 · 출고 시점 · 컬러·소재 · 지역 · 시나리오 자세히</summary><div id="stg" style="margin-top:10px"></div></details>', "line"),
        part(6, "c6", c6t, q("plan", "모델 수를 어디서 빼고 어디에 넣나 · 사진을 누르면 스타일 카드"),
             '<div id="grid3"></div><div id="regionAssignments"></div><details class="apx-in fold3" style="margin:12px 0"><summary>구성이 잘 팔리는 라벨 쪽으로 얼마나 옮겨 가나 (표)</summary><div id="eff"></div></details><h3 style="margin:18px 0 8px">모델별로 보기 <span class="note" style="font-weight:400">사진을 누르면 스타일 카드와 AI 판단</span></h3><div id="mx"></div><div id="bridge" style="margin-top:14px"></div>',
             "plan", [("제안별 이유와 실제 변화", '<div class="grid" id="plan"></div>'),
                      ("27F 기획판의 부족한 점 · 구성 점검", '<div id="gapS"><div class="grid g2" id="gaps"></div></div><div id="chk" style="margin-top:14px"><div class="grid g2" id="check"></div></div>')]),
        part(7, "c7", "결정할 것", '선택지를 누르면 그 안의 할 일이 아래에 나옵니다 · 파란 테두리가 권고안 · 고른 답은 이 기기에만 저장 · <button id="copy" class="opt">선택 내용 복사</button>', ('<p class="note">' + html.escape((a.get('plan_top') or {}).get('decision_scope')) + '</p>' if (a.get('plan_top') or {}).get('decision_scope') else '') + '<div id="dec"></div>'),
    ])
    sit, dr, vd = a.get("situation") or {}, a.get("directions") or {}, a.get("verdict") or {}
    rs = "".join(f'<span><b>{html.escape(k)}</b>{html.escape(rs_strip(k, v))}</span>' for k, v in (dr.get("region_split") or {}).items())
    tm = ('<div class="tm2">' + "".join(f'<span><b>{html.escape(x.get("term", ""))}</b> {html.escape(x.get("means", ""))}</span>' for x in dr.get("answer_terms") or []) + "</div>") if dr.get("answer_terms") else ""
    mobile_css = (
        '@media(max-width:900px){.stg{display:none}.rsec>.sh{flex-wrap:wrap;column-gap:10px;row-gap:2px}'
        '.rsec>.sh h2{white-space:nowrap}.rsec>.sh p{flex-basis:100%}}'
        if (a.get('plan_top') or {}).get('brief_headline') else ''
    )
    if stem.endswith("_codex"):
        mobile_css += '@media(max-width:900px){#top{word-break:keep-all;overflow-wrap:anywhere}}'
    tpl = f"""<!doctype html><html lang="ko" data-theme="light" style="color-scheme:light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(stem_code(stem) + (" " + stem.split("_")[1] if stem in ACC_TYPE1 and "_" in stem else "") if stem.endswith("_codex") or stem in ACC_TYPE1 else stem)} 카테고리 AI 시트</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>{CSS}{mobile_css}.toplk{{display:flex;gap:6px;flex-wrap:wrap;margin:-4px 0 14px}}.toplk a{{font-size:12.5px;padding:5px 10px;border-radius:99px;background:#fff;border:1px solid #d6dcf0;color:#3b5bdb!important;text-decoration:none!important;font-weight:600}}.toplk a:hover{{background:#eef2ff}}
</style></head><body data-tab="t1">
<button type="button" id="sideToggle" class="stg" aria-label="사이드바 접기">◀</button><aside class="side side2"><a class="brand" href="index.html" title="전체 카테고리" style="display:block;text-decoration:none">MLB CATEGORY<b>AI 분석 보고서</b></a>
@@SIDE@@
<div class="foot"><a href="rounds/index.html">라운드별 기록 ↗</a><a href="index.html">전체 카테고리 ↗</a></div>
</aside>
<main>
<nav class="cnav" aria-label="바로가기"><a class="ch" href="#top">27F 큰 전략</a><a class="ch" href="#ov">왜 이 전략인가</a><a class="ch" href="#c1">1 판매</a><a class="ch" href="#c2">2 한국과 중국</a><a class="ch" href="#c3">3 시장 · 경쟁사 · SNS · 고객</a><a class="ch" href="#c4">4 MLB DNA와 27F 방향</a><a class="ch" href="#c5">5 라인별 27F 전략</a><a class="ch" href="#c6">6 {c6t.split(" — ")[0]}</a><a class="ch" href="#c7">7 결정할 것</a><a class="ch" href="#apx">부록</a></nav>
<div class="mt mtr">26F 판매 × 27F RAW 구성 · 기준 {html.escape(a.get('as_of', ''))} · 판매·시장·경쟁사·SNS·VOC·MLB DNA 종합 분석</div>
<div class="mdl" id="mdl"><div class="box"><button class="x" type="button" aria-label="닫기">×</button><div id="mdlIn"></div></div></div>
<div class="rhead"><div class="bc">{"ACC" if ITEM_EN.get(item, ('', ''))[0] in ACC_GROUPS else "APPAREL"} / {html.escape(glbl(ITEM_EN.get(item, ('', ''))[0]))} / {html.escape(stem_code(stem))} · @@SEASON@@</div>
<h1><span class="cd">[{html.escape(stem_code(stem))}]</span> {html.escape(stem_en(stem))}<small>{html.escape(ITEMS.get(item, item))}</small></h1>
{f'<div class="sub"><a href="{item}.html">기존 {item} 분석 보기 ↗</a></div>' if stem.endswith("_codex") else ""}
</div>
<div class="tab on" id="t1">
<section class="rsec" id="top" style="margin-top:0"><div class="sh"><span class="n">STRATEGY</span><h2 class="sx">27F</h2></div><div id="ptH"></div><div class="tier"><div class="tn">1</div><div class="tb"><div class="tt">Category</div><div id="pt1"></div></div></div><div class="tier"><div class="tn">2</div><div class="tb"><div class="tt">Lifestyle</div><div id="pt2"></div></div></div><div class="tier"><div class="tn">3</div><div class="tb"><div class="tt">Product</div><div id="pt3"></div></div></div></section>
<section class="rsec" id="ov"><div class="sh"><span class="n">WHY</span></div>
<div class="ov2">
<div class="row"><div class="lab"><span>01</span>지금 무슨 일이</div><div class="body"><p class="big">{html.escape(sit.get('headline') or '')}</p><div id="whyBox" class="why2"></div></div></div>
</div>
<div class="kpis" id="kpis"></div><div id="trust3"></div><div id="vd3" style="display:none"></div><div id="vd" style="display:none"></div></section>
{body}
<section class="rsec apx" id="apx"><div class="sh"><span class="n">APPENDIX</span><h2>부록</h2></div>
<details><summary>AI 판단 — 자료를 겹쳐야 보이는 것</summary><div id="ins" style="margin-top:10px"></div></details>
<details><summary>숫자로 본 핵심 근거</summary><div class="card" id="sumBox" style="margin-top:8px;box-shadow:none!important"><div id="sum_"></div></div></details>
<details><summary>용어 사전 — 분석에 나온 라벨</summary><div id="gloss" style="margin-top:10px"></div></details>
<details><summary>데이터 한계 · 출처</summary><div id="limS"><div id="lim" style="margin-top:10px"></div></div></details></section>
<div id="sit" style="display:none"></div>
</div>
</main>
<script>window.__D=@@DATA@@;</script><script>{JS.replace("$('#sum')", "$('#sum_')")}</script></body></html>"""
    sea = "26SS 판매 → 27SS 구성 → 28S 기획" if stem.endswith("_28S") else "26FW 판매 → 27FW 구성(RAW) → 27F 기획"
    return season_text(tpl, p).replace("@@SIDE@@", side_html(stem, stems)).replace("@@SEASON@@", sea).replace("@@DATA@@", data)


GRP_NAMES = {"GRP_HEADWEAR": "모자", "GRP_BAG": "가방", "GRP_SHOES": "신발", "GRP_ETC_ACC": "기타 용품"}


def _grp_links():
    """12/6: ACC 그룹 개요 페이지(build_group_site.py) 링크 줄 — site/GRP_*.html 이 있을 때만."""
    have = [k for k in GRP_NAMES if (SITE / f"{k}.html").exists()]
    if not have:
        return ""
    return ('<p class="foot" style="margin:14px 0 0"><b>ACC 그룹 개요</b> · '
            + " · ".join(f'<a href="{k}.html">{GRP_NAMES[k]} 개요 ↗</a>' for k in have) + "</p>")


def index(cards):
    """첫 화면(12/5 개편): 보고서 페이지와 같은 디자인 — 시즌(F/W·S/S) → 대분류(OUTER·INNER·BOTTOM·ACC) → 아이템 표."""
    E = html.escape
    def pct(v):
        if v is None:
            return '<span class="na">–</span>'
        cl = "up" if v > 0 else ("dn" if v < 0 else "")
        return f'<span class="{cl}">{"+" if v > 0 else ""}{v:.1f}%</span>'
    def row(c):
        mv = f'{c["m_now"]} → <b>{c["m_reco"]}</b>' if c.get("m_now") is not None else '<span class="na">–</span>'
        tot = f'{c["total"]:,.0f}' if c.get("total") else "–"
        return (f'<tr onclick="location.href=\'{c["stem"]}.html\'"><td class="cd"><a href="{c["stem"]}.html">{E(c["code"])}</a></td>'
                f'<td class="nm"><b>{E(c["en"])}</b><small>{E(c["ko"])}</small></td>'
                f'<td class="hl">{E(c["do"])}</td><td class="n mo">{mv}</td>'
                f'<td class="n"><b>{tot}</b><small>{pct(c.get("p_tot"))}</small></td><td class="n">{pct(c.get("p_kor"))}</td><td class="n">{pct(c.get("p_chn"))}</td>'
                f'<td class="n dt">{E(c.get("as_of2") or "")}</td><td class="go">›</td></tr>')
    secs, n_sec = [], 0
    for key, lbl, fn in SEASON_GROUPS:
        cs = [c for c in cards if fn(c["stem"])]
        if not cs:
            continue
        n_sec += 1
        base = "26F 입고" if key == "FW" else "27S 발주"
        plan = "27F" if key == "FW" else "28S"
        body = ""
        for g in GROUPS:
            gs = sorted((c for c in cs if c["group"] == g), key=lambda c: nav_key(c["stem"]))
            if gs:
                body += f'<tr class="grp"><td colspan="9">{"ACC · " if g in ACC_GROUPS else ""}{glbl(g)}<i>{len(gs)}</i></td></tr>' + "".join(row(c) for c in gs)
        secs.append(f'''<section class="ss"><div class="num">{n_sec}</div><div class="box">
<div class="sh"><div><div class="ey">{"F/W" if key == "FW" else "S/S"} · {len(cs)} CATEGORIES</div><h2>{E(lbl)}</h2>
<p>{"가을·겨울 — 27F 구성을 27F RAW 대비로 점검합니다. 26FW 판매(진행 중)를 근거로 씁니다." if key == "FW" else "봄·여름 — 28S 구성과 물량을 27S 구성(RAW·발주) 대비로 제안합니다. 26SS 판매(마감)를 근거로 씁니다."}</p></div></div>
<div class="tw"><table><thead><tr><th>코드</th><th>아이템</th><th>결론 한 줄</th><th class="n">모델 수<small>RAW → 권고</small></th><th class="n">{plan} 권고 물량<small>{base} 대비</small></th><th class="n">한국</th><th class="n">중국</th><th class="n dt">기준일</th><th></th></tr></thead>
<tbody>{body}</tbody></table></div></div></section>''')
    n_fw = sum(1 for c in cards if SEASON_GROUPS[0][2](c["stem"]))
    last = max((c.get("as_of2") or "" for c in cards), default="")
    steps = ["숫자 정리<small>Snowflake 판매·RAW·발주</small>", "라벨 맞추기<small>사내 RAW ↔ 무신사·인스타·경쟁사</small>", "웹 조사<small>경쟁사·트렌드 기사</small>",
             "AI 분석<small>규칙서·결과 틀</small>", "검증<small>숫자·근거·품번·사진</small>", "독자 검토<small>처음 보는 담당자 눈</small>"]
    return f"""<!doctype html><html lang="ko" data-theme="light" style="color-scheme:light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>카테고리 AI 시트</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#ededed;color:#171717;font:15px/1.6 'Pretendard Variable',Pretendard,-apple-system,'Malgun Gothic',sans-serif;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}.en{{font-family:Outfit,Arial,sans-serif}}
.topbar{{position:sticky;top:0;z-index:10;background:#e8f0fd;border-bottom:1px solid rgba(59,91,219,.12)}}.topbar .in{{max-width:1320px;margin:auto;display:flex;align-items:center;gap:18px;padding:14px 28px}}
.brand{{font:600 11px Outfit,Arial,sans-serif;letter-spacing:.14em;color:#3b5bdb}}.brand b{{display:block;font:700 16px 'Pretendard Variable',Pretendard,sans-serif;letter-spacing:0;color:#171717}}
.topbar .sp{{flex:1}}.topbar nav a{{font-size:12.5px;font-weight:600;padding:6px 12px;border-radius:99px;background:#fff;border:1px solid #d6dcf0;color:#3b5bdb;margin-left:6px}}.topbar nav a:hover{{background:#eef2ff}}
.wrap{{max-width:1320px;margin:auto;padding:34px 28px 70px}}
.ey{{font:600 12px Outfit,Arial,sans-serif;letter-spacing:.16em;color:#3b5bdb}}
h1{{font:700 40px/1.15 Outfit,'Pretendard Variable',sans-serif;letter-spacing:-.02em;margin:8px 0 4px}}h1 span{{color:#3b5bdb}}h1 small{{font:500 20px 'Pretendard Variable',sans-serif;color:#7d776f;margin-left:10px;letter-spacing:0}}
.sub2{{font:600 22px Outfit,sans-serif;letter-spacing:.06em;color:#3b5bdb;margin:0 0 18px}}
.hero{{background:#1d2a5b;color:#fff;border-radius:18px;padding:26px 30px;display:grid;grid-template-columns:1.6fr 1fr;gap:30px;align-items:center}}
.hero .lb{{font:600 11.5px Outfit,sans-serif;letter-spacing:.14em;color:#9fb4ff}}.hero p{{margin:8px 0 0;font-size:15.5px;line-height:1.75;color:#e6ebff}}.hero p b{{color:#fff}}
.kpi{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.kpi div{{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:12px 14px}}
.kpi small{{display:block;font-size:11.5px;color:#aebbe6}}.kpi b{{font:700 26px Outfit,sans-serif;color:#fff}}.kpi b.s{{font-size:17px}}
.ss{{display:grid;grid-template-columns:40px 1fr;gap:20px;margin-top:26px}}.num{{width:40px;height:40px;border-radius:50%;background:#1d2a5b;color:#fff;font:700 17px Outfit,sans-serif;display:flex;align-items:center;justify-content:center;margin-top:6px}}
.box{{background:#fff;border-radius:18px;padding:24px 26px 14px}}.sh h2{{font:700 22px 'Pretendard Variable',sans-serif;margin:4px 0 2px;letter-spacing:-.01em}}.sh p{{margin:0 0 14px;color:#6b6b70;font-size:13.5px}}
.tw{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:13.5px}}
th{{text-align:left;font-size:11.5px;font-weight:700;color:#7d776f;padding:9px 10px;border-bottom:1px solid #e3e5ec;white-space:nowrap;vertical-align:bottom}}th small{{display:block;font-weight:500;color:#a19c94}}
td{{padding:13px 10px;border-bottom:1px solid #f0f1f5;vertical-align:middle}}tbody tr:not(.grp){{cursor:pointer;transition:background .12s}}tbody tr:not(.grp):hover{{background:#f4f7ff}}
.n{{text-align:right;white-space:nowrap;font-family:Outfit,'Pretendard Variable',sans-serif}}td.n small{{display:block;font-size:12px}}
tr.grp td{{background:#f4f6fb;font:700 11px Outfit,sans-serif;letter-spacing:.16em;color:#2a5aab;padding:7px 10px;border-bottom:0}}tr.grp i{{font-style:normal;font-size:10.5px;background:#3b5bdb;color:#fff;border-radius:99px;padding:0 7px;margin-left:8px;letter-spacing:0}}
.cd a{{font:700 15px Outfit,sans-serif;color:#3b5bdb;white-space:nowrap}}.nm{{min-width:150px}}.nm b{{display:block;font:600 14px Outfit,sans-serif}}.nm small{{color:#7d776f;font-size:12px}}
.hl{{line-height:1.55;color:#26262b;min-width:320px}}.mo b{{color:#1d2a5b}}.up{{color:#3b5bdb;font-weight:700}}.dn{{color:#d6336c;font-weight:700}}.na{{color:#bbb}}.dt{{color:#8a8580;font-size:12.5px}}
.go{{color:#b8bccb;font-size:20px;width:20px}}tbody tr:hover .go{{color:#3b5bdb}}
.foot{{font-size:12px;color:#8a8580;margin:10px 0 0 60px}}
.flow{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;counter-reset:f}}.flow div{{background:#f4f6fb;border-radius:12px;padding:14px;font-weight:700;font-size:14px;position:relative;counter-increment:f}}
.flow div:before{{content:counter(f,decimal-leading-zero);display:block;font:600 11px Outfit,sans-serif;letter-spacing:.12em;color:#3b5bdb;margin-bottom:4px}}.flow small{{display:block;font-weight:500;color:#6b6b70;font-size:12px;margin-top:2px}}
@media (max-width:900px){{.hero{{grid-template-columns:1fr}}.ss{{grid-template-columns:1fr}}.num{{display:none}}.flow{{grid-template-columns:repeat(2,1fr)}}.hl{{min-width:220px}}.dt,.mo{{display:none}}h1{{font-size:30px}}.foot{{margin-left:0}}}}
</style></head><body>
<div class="topbar"><div class="in"><div class="brand">MLB CATEGORY<b>AI 분석 보고서</b></div><div class="sp"></div><nav><a href="rounds/index.html">라운드별 기록 ↗</a></nav></div></div>
<div class="wrap">
<div class="ey">APPAREL · ACC / CATEGORY INDEX</div>
<h1><span>[ALL]</span> Category AI Report<small>카테고리 AI 종합 분석</small></h1>
<div class="sub2">OVERVIEW</div>
<div class="hero"><div><div class="lb">이 보고서가 하는 일</div>
<p><b>지난 시즌 판매</b>와 <b>다음 시즌 기획 구성(RAW)</b>을 시장(무신사·티몰)·인스타·경쟁사·고객 후기·웹 기사·MLB DNA와 같은 라벨 기준으로 맞춰, 기획판에서 모자란 칸과 다음 시즌 구성·물량을 제안합니다. 물량은 계산식 값만 쓰고, 모든 숫자는 검증기를 통과했습니다.</p></div>
<div class="kpi"><div><small>분석 카테고리</small><b>{len(cards)}</b></div><div><small>F/W · S/S</small><b>{n_fw}<span style="opacity:.5"> / </span>{len(cards) - n_fw}</b></div><div><small>최신 기준일</small><b class="s">{E(last)}</b></div></div></div>
{_grp_links()}{''.join(secs)}
<p class="foot">물량은 한국·중국·동남아 등을 더한 전체 권고 물량(계산식 값)이고, %는 기준 물량(F/W는 26F 입고, S/S는 27S 발주) 대비입니다. 모델 수는 다음 시즌 기획 RAW 모델 수 → 권고 모델 수입니다. 행을 누르면 보고서로 갑니다.</p>
<section class="ss"><div class="num">{n_sec + 1}</div><div class="box"><div class="sh"><div class="ey">HOW IT WORKS</div><h2>작업 흐름</h2><p>모든 카테고리가 같은 순서로 만들어집니다.</p></div>
<div class="flow">{''.join(f'<div>{x}</div>' for x in steps)}</div><div style="height:12px"></div></div></section>
</div></body></html>"""


def rs_strip(k, v):
    """지역 칩: 값 앞에 '한국:' 처럼 이름이 또 붙어 있으면 뗀다."""
    return re.sub(r"^" + re.escape(k) + r"\s*[:：]\s*", "", v or "")


def v3_extra(stem):
    """V3: 점수 구성안(v3/plan)과 사후 검증(v2/backtest) — 화면의 신뢰도 칸·칸별 구성 판."""
    import statistics as stt
    pf = ROOT / f"plan/{stem}.json"
    if not pf.exists():
        return None, None
    pl = json.loads(pf.read_text(encoding="utf-8"))
    plan = {k: pl.get(k) for k in ("raw_n", "total", "total_alt", "summary")}
    plan["cells"] = [{k: c.get(k) for k in ("lifestyle", "fit", "now", "rec", "target", "judged", "n26", "share26", "rel26", "share25", "rel25", "market", "demand_share", "ref26")} for c in pl["cells"]]
    V2 = ROOT.parent / "v2/backtest"
    P = json.loads((V2 / "_pooled.json").read_text(encoding="utf-8"))
    xs = [x for r in P.values() for x in r]
    comp = [x for x in xs if x["comp"]["ai_coverage"] >= 0.3]
    lab_n = sum(x["label"]["n"] for x in xs)
    own = json.loads((V2 / f"{stem}.json").read_text(encoding="utf-8")) if (V2 / f"{stem}.json").exists() else []
    trust = dict(n_items=len(P), comp_wins=sum(1 for x in comp if x["comp"]["ai"] > x["comp"]["md"]), comp_n=len(comp),
                 comp_gain=round(stt.mean(x["comp"]["ai"] - x["comp"]["md"] for x in comp) * 100, 1),
                 label_hit=round(sum(x["label"]["hit"] * x["label"]["n"] for x in xs if x["label"]["hit"] is not None) / lab_n * 100) if lab_n else None,
                 model_hit=round(stt.mean(x["model"]["half_hit"] for x in xs) * 100),
                 own=[dict(train="+".join(x["train"]), test=x["test"], ai=x["comp"]["ai"], md=x["comp"]["md"]) for x in own])
    return plan, trust


def main():
    want = sys.argv[1:]
    SITE.mkdir(exist_ok=True)
    stems = [af.stem for af in sorted((ROOT / "analysis").glob("*.json")) if (ROOT / f"packs/{af.stem}.json").exists() and af.stem not in ("HD_A", "HD_B", "TR_codex") and not af.stem.startswith("GRP_")]   # GRP_ = ACC 그룹 개요(build_group_site.py)   # HD_A·HD_B 옛 시험본(12/4), TR_codex 사용자 지시로 제외(12/5)
    stems.sort(key=lambda k: (list(ITEMS).index(k.split("_")[0]) if k.split("_")[0] in ITEMS else 99, k))
    cards = []
    for st in stems:
        a = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
        p = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
        a = core_fill(p, a)
        a = resolve_refs(p, a)   # 근거 ref 의 목록 번호 → 값 이름(화면용)
        a = fit_glossary(p, a)   # R18: 볼캡 핏 코드 → 공식몰 핏 가이드 뜻(plan/fit_guide.json)
        item = st.split("_")[0]
        se = (p.get("meta") or {}).get("seasons") or {}
        if not want or st in want or item in want:
            sp = slim(p, item)
            sp["market"] = cited_market(p, a)
            if (a.get("sns") or {}).get("curated_only"):
                sp["sns"]["diverse"] = {"posts": []}
            if (ROOT / f"research/{st}_web.md").exists():
                sp["web"] = web_sources(st)   # 28S 는 자기 출처 목록(R07 수정)
            sp["plan3"], sp["trust3"] = v3_extra(st)
            sp["alloc"] = plan_alloc(p, a)   # 3-V: 칸별 권장 물량(계산식)
            (SITE / f"{st}.html").write_text(page(st, a, sp, stems).replace("</body>", PCS_JS + acc_code_js(st) + "</body>"), encoding="utf-8")
            print(f"[{st}] site/{st}.html")
        try:
            _pl = (plan_alloc(p, a).get("life") or {}).get("_plan") or {}
        except Exception:
            _pl = {}
        _vp = _pl.get("vs_base_pct") or {}
        _pc = (a.get("plan_top") or {}).get("category") or {}
        _ok = isinstance(_pc.get("models_base"), (int, float)) and isinstance(_pc.get("models_to"), (int, float))
        _mn, _mr = [_pc.get("models_base")], [_pc.get("models_to")]
        _ko = ITEMS.get(item) or (((p.get("meta") or {}).get("item_name") or item).split(" (")[0])
        cards.append(dict(stem=st, item=item, code=stem_code(st), group=ITEM_EN.get(item, ("INNER", ""))[0], en=stem_en(st) or (ITEMS.get(item, item) if st in ACC_TYPE1 else item),
                          ko="" if st in ACC_TYPE1 else _ko, do=(a.get("verdict") or {}).get("do") or (a.get("situation") or {}).get("headline") or a.get("headline", ""),
                          as_of2=a.get("as_of") or (p.get("meta") or {}).get("sales_week", ""), total=_pl.get("total"), p_tot=_vp.get("total"), p_kor=_vp.get("KOR"), p_chn=_vp.get("CHN"),
                          m_now=int(sum(_mn)) if _ok else None, m_reco=int(sum(_mr)) if _ok else None,
                          label=stem_label(st, p)[1], seasons=f"{se.get('sales', '26F')} 판매 → {se.get('plan', '27F')} 기획",
                          headline=(a.get("situation") or {}).get("headline") or a.get("headline", "") or (a.get("verdict") or {}).get("do", ""), kpis=a.get("kpis", []), as_of=a.get("as_of", ""),
                          n_gaps=len(a.get("gaps", [])), n_plan=len(a.get("next_plan", [])), n_dec=len(a.get("decisions", []))))
    (SITE / "index.html").write_text(index(cards), encoding="utf-8")
    print("site/index.html")


if __name__ == "__main__":
    main()
