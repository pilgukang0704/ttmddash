"""카테고리 AI 분석 시트 화면 만들기 — analysis/<ITEM>.json + packs/<ITEM>.json → site/<ITEM>.html, site/index.html

사용: python -X utf8 build_site.py [DJ TR]  (기본 = 공식 화면 --ui47 --out site_round · 옛 구조 site/ 는 --legacy)
"""
import html, json, os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
NAME_FIX = {"WJ"}   # 12/8 R49: 화면 아이템 이름 = ITEMS(팩 item_name '우븐 재킷' 대신 '바람막이') · VOC 대상 라벨 = 같은 모델 라벨값 ' × ' — WJ 검토 후 아이템을 늘린다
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
    return {i: {"s": mi[i]["src"], "n": mi[i].get("name"), "b": mi[i].get("brand"), "i": mi[i].get("img"), "u": mi[i].get("url"), "p": mi[i].get("price"), "q": mi[i].get("qty"), "ql": mi[i].get("qty_label"), "q1": mi[i].get("qty_1w"), "q1l": mi[i].get("qty_1w_label"), "qb": mi[i].get("qty_by_id") if len(mi[i].get("ids") or []) > 1 else None, "rn": mi[i].get("rank_note"), "ps": mi[i].get("price_src"), "pc": mi[i].get("price_cny"), "t": (mi[i].get("labels") or {}).get("tags")} for i in ids if i in mi}


AUTO_SRC = {"한국 시장": "mu", "중국 시장": "cn", "경쟁사": "ct", "SNS": "ig"}
CODE_RE = re.compile(r"(?<![A-Za-z0-9])\d[A-Z]{3,5}[A-Z0-9]?\d{4}(?![A-Za-z0-9])")


def cn_html_label(pack):
    """중국팀 주간 리포트(HTML)에서 온 티몰 상품 수량의 기간 이름. 丰潮 API 값(qty_label 있음)과 구분한다."""
    hm = (pack.get("china_weekly") or {}).get("comp_html_meta") or {}
    pr, wk = hm.get("period") or {}, hm.get("week") or ""
    try:
        import datetime as _dt
        a_, b_ = _dt.date.fromisoformat(pr["m0"]), _dt.date.fromisoformat(pr["w0"]) + _dt.timedelta(days=6)
        return f"중국팀 {wk} 리포트 최근 4주({a_.month}/{a_.day}~{b_.month}/{b_.day})"
    except Exception:
        return f"중국팀 {wk} 리포트 최근 4주".replace("  ", " ")


def auto_picks(pack, a, stem, n=8):
    """R53: PART 02 대표 사진 = 분석이 그 근거에 인용한 상품(cites·images) → 언급한 MLB 품번 → 같은 출처 상위 상품으로 채움(브랜드 겹치지 않게).
    그 섹션의 '그래서'를 받치는 사례가 앞에 온다 — 분석이 인용한 것이 맨 앞. 매주 다시 빌드할 때 그 주 자료로 다시 고른다."""
    mi = pack.get("market_items") or {}
    S0 = ((pack.get("meta") or {}).get("seasons") or {}).get("sales") or ""
    sty = {s["part_cd"]: s for s in (pack.get("internal") or {}).get("styles", {}).get("cy_all", []) + (pack.get("internal") or {}).get("styles", {}).get("ny_all", [])}
    bad = set()
    pc = ROOT / f"review/{stem}_photo_check.json"
    if pc.exists():
        bad = {x["id"] for x in json.loads(pc.read_text(encoding="utf-8")).get("items", []) if x.get("ok") is False}
    img2id = {v.get("img"): k for k, v in mi.items() if v.get("img")}
    def role(k):
        v = mi[k]; pre = k.split(":")[0]
        if pre == "mu":
            return {"mk": k, "role": f"무신사 랭킹 최고 {int(v['best_rank'])}위" if v.get("best_rank") else "무신사 랭킹", "stat": f"{int(v['price']):,}원" if v.get("price") else ""}
        if pre == "cn":
            t = ((v.get("labels") or {}).get("tags") or [])[:2]
            return {"mk": k, "role": "티몰" + (" · " + " · ".join(t) if t else ""), "stat": " · ".join(x for x in [(f"{int(round(v['price_cny'])):,}위안" if v.get("price_cny") else f"{int(v['price']):,}원") + ("(정가 추정)" if v.get("price_src") == "est" else "") if v.get("price") else "", f"{re.sub(r' 합계$', '', v['qty_label']) if v.get('qty_label') else cn_html_label(pack)} {int(v['qty']):,}pcs" if v.get("qty") is not None else "",
                                                                   f"{v.get('qty_1w_label') or '최신 1주'} {int(v['qty_1w']):,}pcs" if v.get("qty_1w") is not None else "",
                                                                   ("같은 모델 링크 " + " + ".join(f"{a} {int(b):,}" for a, b in (v.get("qty_by_id") or {}).items()) + " 합산") if len(v.get("ids") or []) > 1 else ""] if x)}
        if pre == "ct":
            return {"mk": k, "role": "경쟁사 카탈로그" + (f" · {v['lifestyle']}" if v.get("lifestyle") else ""), "stat": f"{int(v['price']):,}원" if v.get("price") else (v.get("brand") or "")}
        if pre == "ig":
            return {"mk": k, "role": "인스타", "stat": "@" + str(v.get("brand") or "")}
        if pre == "red":
            return {"mk": k, "role": "RED(샤오훙수)", "stat": str(v.get("date") or "")}
        return {"mk": k, "role": v.get("src") or "", "stat": ""}
    def mlb(c):
        s = sty[c]
        if "ord_kor" in s or "ord_chn" in s:   # 12/16 검토: 발주 품번(ny_all, 판매 이력 없음)에 'MLB 26S' 꼬리표가 붙던 오류
            BL = ((pack.get("meta") or {}).get("seasons") or {}).get("base_label") or ((pack.get("meta") or {}).get("seasons") or {}).get("plan") or ""
            o = (s.get("ord_kor") or 0) + (s.get("ord_chn") or 0)
            return {"code": c, "role": f"MLB {BL} 발주", "stat": f"발주 {int(o):,}pcs" if o else ""}
        return {"code": c, "role": f"MLB {S0}", "stat": f"전체 판매율 {s['st']}%" if s.get("st") is not None else ""}
    out = {}
    for i, p in enumerate(((a.get("situation") or {}).get("points") or [])):
        src = p.get("source")
        if src in ("자사 판매", "지역", "라벨"):
            continue
        ids = []
        for k in (p.get("cites") or []) + [img2id.get((im or {}).get("img")) for im in (p.get("images") or [])]:
            if k and k in mi and k not in ids and k not in bad and mi[k].get("img"):
                ids.append(k)
        codes = []
        for c in (p.get("products") or []) + CODE_RE.findall((p.get("title") or "") + (p.get("text") or "") + (p.get("why") or "")):
            if c in sty and sty[c].get("img") and c not in codes:
                codes.append(c)
        L = []
        if ids: L.append(role(ids[0]))
        if codes: L.append(mlb(codes[0]))
        if src == "VOC":   # R53: VOC 는 시장 상품이 없어 분석 VOC 가 가리킨 MLB 품번으로 채운다
            vv = a.get("voc") or {}
            for it in (vv.get("china") or []) + (vv.get("korea") or []) + (vv.get("items") or []):
                for c in (it.get("styles") or []) if isinstance(it, dict) else []:
                    if c in sty and sty[c].get("img") and c not in codes:
                        codes.append(c)
        L += [role(k) for k in ids[1:]] + [mlb(c) for c in codes[1:]]
        pre = AUTO_SRC.get(src)
        # 12/21 SWT 지적: 인용 상품이 묶음에 없거나 장수가 모자라면 문장 내용(반팔 등)과 무관한 같은 출처 판매 상위 상품이 빈 칸을 채워
        # '반팔 상위' 문장 옆에 긴팔 사진이 나갔다. 분석이 시장 상품을 인용한 근거는 인용 상품만 보이고, 인용했는데 묶음에 없는 상품은 빌드 때 알린다.
        _cited = [k for k in (p.get("cites") or []) if isinstance(k, str) and k.split(":")[0] in ("mu", "cn", "ct", "ig", "red")]
        _lost = [k for k in _cited if k not in mi]
        if _lost:
            print(f"  ⚠ [{stem}] PART 02 {i}번 근거 '{(p.get('title') or '')[:30]}' 인용 상품이 자료 묶음에 없음 {len(_lost)}개: {_lost[:4]}")
        if pre and len(L) < n and not _cited:
            have = {x.get("mk") for x in L}; brands = {mi[x["mk"]].get("brand") for x in L if x.get("mk")}
            cand = [k for k, v in mi.items() if k.startswith(pre + ":") and v.get("img") and k not in have and k not in bad]
            if pre == "mu": cand.sort(key=lambda k: (mi[k].get("best_rank") or 999, -(mi[k].get("points") or 0)))
            elif pre == "cn": cand.sort(key=lambda k: -(mi[k].get("qty") or 0))
            elif pre == "ig": cand.sort(key=lambda k: -(mi[k].get("eng") or 0))
            elif pre == "ct":
                lf = [x for x in ("Wellness", "Oldmoney", "Outdoor", "Sportive", "Street") if x in (p.get("title") or "") + (p.get("why") or "")]
                cand.sort(key=lambda k: (0 if mi[k].get("lifestyle") in lf else 1, 0 if str(mi[k].get("season") or "").startswith(S0[:2]) else 1))
            for k in cand:
                b = mi[k].get("brand")
                if b in brands: continue
                L.append(role(k)); brands.add(b)
                if len(L) >= n: break
        if L:
            out[str(i)] = L[:n]
    return out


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


def _ovr(sub, st):
    """R79 로컬 검토용: 환경 변수 CAT_OVERRIDE_DIR 가 있을 때만 그 폴더의 사본을 쓴다(없으면 None → 기존 동작 그대로)."""
    d = os.environ.get("CAT_OVERRIDE_DIR")
    if not d:
        return None
    f = (ROOT / d / sub / f"{st}.json")
    return f if f.exists() else None


def plan_alloc(pack, an):
    """scale.alloc 으로 라이프스타일·라벨 조합별 권장 물량(계산식)을 화면에 넘긴다. plan_top.cells 가 없으면 라이프스타일 단위만."""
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
    # '기준 발주 유지·그대로' 선택지: 라벨 조합이 지정되지 않았으면 — 이름의 수량이 어느 라벨 조합의 기준 발주와 같으면 그 라벨 조합만 기준 발주로 되돌린 계산,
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
    # 12/6 DR 독립 검토: 선택지 cells 에서 빠지는 라벨 조합을 모델 0 으로 적지 않으면 계산식 물량이 문장(effect)과 달라진다.
    # effect 의 '중국/한국/전체 … n pcs'가 계산식의 그 값과 ±1% 넘게 다르면 기록 → check_page 가 ✗
    issues = []
    for d in an.get("decisions") or []:
        for od in d.get("options_detail") or []:
            e = (dec.get(d.get("id")) or {}).get(od.get("label")) or {}
            tot, eff = e.get("total"), str(od.get("effect") or "")
            if not tot or not eff:
                continue
            want = {}   # 엄격한 꼴만: '중국/한국/전체 (계산식) 물량(은/이/는) n pcs' — 라벨 조합 단위·증감 숫자는 보지 않는다
            for mm in re.finditer(r"(중국|한국|전체)\s*(?:계산식\s*)?물량(?:은|이|는)?\s*(?:약\s*)?(\d{1,3}(?:,\d{3})+|\d{4,})\s*(?:pcs|장)(?!\s*(?:→|줄|늘|적|많|차이|빠))", eff):
                if re.search(r"라벨 조합\s*$|이 라벨 조합", eff[max(0, mm.start() - 6):mm.start()]):
                    continue
                if re.match(r"(?:(?!, |다\.).){0,45}?(늘어|줄어|늘고|줄고|늘린|줄인|많아|적어)", eff[mm.end():mm.end() + 50]):
                    continue   # 증감량(…장 늘어난다)
                want.setdefault({"중국": "CHN", "한국": "KOR", "전체": "total"}[mm.group(1)], []).append(float(mm.group(2).replace(",", "")))
            for key, xs in want.items():
                got = e.get(key)
                if got and not any(abs(x - got) <= max(2, got * 0.01) for x in xs):
                    issues.append({"decision": d.get("id"), "option": od.get("label"), "effect": eff[:120], "calc_total": got, "key": key})
    try:
        f = ROOT / ("review/_decision_check_ne.json" if __import__("os").environ.get("CAT_OVERRIDE_DIR") else "review/_decision_check.json")   # 12/21 새 판 빌드(override)와 옛 빌드가 같은 파일을 덮어써 서로의 결과로 검사되던 문제
        allc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        allc[(pack.get("meta") or {}).get("stem") or an.get("stem") or an.get("item") or "?"] = issues
        f.write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    return dict(life=base, cells_to=pt.get("cells"), dec=dec)


def _v2_mod():
    import importlib.util as ilu
    sys.path.insert(0, str(ROOT / "scripts"))
    sp_ = ilu.spec_from_file_location("acc_v2_mod", ROOT / "scripts" / "acc_v2_attach.py"); m = ilu.module_from_spec(sp_); sp_.loader.exec_module(m)
    return m


def acc_v2_of(pack):
    """12/7 ACC v2(기간 판매율·재고 주수·리드타임 목표) 결과가 붙은 팩이면 그 dict, 아니면 None."""
    v = (((pack.get("internal") or {}).get("scale") or {}).get("category") or {}).get("acc_v2")
    return v if v and v.get("alloc") else None


def _merge_cells(base, over):
    cells = [dict(c) for c in base or []]
    for o in over or []:
        hit = [c for c in cells if c.get("lifestyle") == o.get("lifestyle") and c.get("fit") == o.get("fit")]
        if hit:
            hit[0].update(o)
        else:
            cells.append(dict(o))
    return cells


def dec_logic(pack, an, stem, alloc=None):
    """12/8 사용자 지시(R44): PART 05 결정의 선택 조합 검증. 모든 선택지 조합마다 ① 같은 라이프스타일을 서로 다르게 두는지
    ② 선택지 이름의 'n개'(질문이 가리키는 전체·한국·중국·라이프스타일)가 조합 뒤 모델 수와 맞는지를 본다.
    모델 수는 plan_top.cells 에 선택지 cells 를 덮은 결과, 물량은 기존 계산식(scale.alloc / acc v2)으로 다시 계산한 값만 쓴다(개별 안 물량 합산 금지)."""
    import itertools
    D = an.get("decisions") or []
    pt = an.get("plan_top") or {}
    base = pt.get("cells") or []
    if len(D) < 2 or not base:
        return None
    LSV = [x.get("value") for x in pt.get("lifestyles") or [] if x.get("value")]
    def tgt(q):
        q = str(q or "")
        if "중국" in q: return ("CHN", "중국")
        if "한국" in q: return ("KOR", "한국")
        for v in LSV:
            if v in q: return ("LS:" + v, v)
        if re.search(r"몇\s*개|모델 수|모델로", q): return ("total", "전체")
        return None
    T = [tgt(d.get("question")) for d in D]
    first = next((i for i, t in enumerate(T) if t and t[0] == "total"), None)
    def cells_of(d, o):
        return next((od.get("cells") for od in d.get("options_detail") or [] if od.get("label") == o), None) or None
    def cnt(cells):
        live = [c for c in cells if (c.get("models_to") or 0) > 0]
        reg = all(c.get("regions") for c in live)
        r = {"total": sum(c.get("models_to") or 0 for c in cells)}
        for k in ("KOR", "CHN"):
            r[k] = sum(((c.get("regions") or {}).get(k) or 0) for c in cells) if reg else None
        for v in {c.get("lifestyle") for c in cells}:
            r["LS:" + str(v)] = sum(c.get("models_to") or 0 for c in cells if c.get("lifestyle") == v)
        return r
    def desc(c):
        rg = c.get("regions") or {}
        return f"{c.get('models_to') or 0}개" + (f"(한국 {rg.get('KOR', 0)}·중국 {rg.get('CHN', 0)})" if rg else "")
    def ls_state(ov, v):
        return {c.get("fit"): (c.get("models_to") or 0, json.dumps(c.get("regions") or {}, sort_keys=True)) for c in _merge_cells(base, ov) if c.get("lifestyle") == v}
    V2 = _v2_mod() if acc_v2_of(pack) else None
    sm = None
    if not V2:
        import importlib.util as ilu
        sp_ = ilu.spec_from_file_location("scale_mod", ROOT / "scripts" / "scale.py"); sm = ilu.module_from_spec(sp_); sp_.loader.exec_module(sm)
    sc = (pack.get("internal") or {}).get("scale")
    def vol(cells):
        try:
            if V2:
                B = V2.alloc_v2(pack, stem, acc_v2_of(pack), cells=cells, compare=False)["total"]
                return {"KOR": B["KOR"], "CHN": B["CHN"], "ETC": B["SEA"], "total": B["total"]}
            LS = pt.get("lifestyles") or []
            rm = {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}
            mt2 = {x.get("value"): x.get("models_to") or 0 for x in LS}
            for v in {c.get("lifestyle") for c in cells}:
                mt2[v] = sum(c.get("models_to") or 0 for c in cells if c.get("lifestyle") == v)
            rm2 = {}
            for v in mt2:
                cs = [c for c in cells if c.get("lifestyle") == v]
                rm2[v] = {r: (sum(((c.get("regions") or {}).get(r) or 0) for c in cs) if any(c.get("regions") for c in cs) else (rm.get(v) or {}).get(r)) for r in ("KOR", "CHN")}
            pl = (sm.alloc(sc, mt2, rm2, cells).get("_plan") or {})
            return {k: pl.get(k) for k in ("KOR", "CHN", "ETC", "total")}
        except Exception:  # noqa: BLE001
            return None
    dec1 = (alloc or {}).get("dec") or {}
    plan = (((alloc or {}).get("life") or {}).get("_plan")) or None
    out, issues = {}, []
    for combo in itertools.product(*[range(len(d.get("options") or [])) for d in D]):
        ch = [(D[i].get("options") or [])[k] for i, k in enumerate(combo)]
        ovs = [cells_of(D[i], ch[i]) for i in range(len(D))]
        # 전체 구성 결정이 아닌 결정의 권고안(cells 없음)은 '같은 결정의 다른 안이 건드리는 라이프스타일을 권고 구성대로 둔다'는 뜻 → 비교용 상태
        asr = []
        for i in range(len(D)):
            if ovs[i] or i == first or ch[i] != D[i].get("recommend"):
                asr.append(ovs[i]); continue
            sib = {c.get("lifestyle") for o in D[i].get("options") or [] for c in (cells_of(D[i], o) or [])}
            asr.append([dict(c) for c in base if c.get("lifestyle") in sib] or None)
        viol = []
        for i, j in itertools.combinations(range(len(D)), 2):
            X = asr if first in (i, j) else ovs   # 권고안의 '권고 구성 유지' 뜻은 전체 구성 결정과 맞출 때만 본다
            if not X[i] or not X[j]:
                continue
            for v in sorted({c.get("lifestyle") for c in X[i]} & {c.get("lifestyle") for c in X[j]}):
                si, sj = ls_state(X[i], v), ls_state(X[j], v)
                if si != sj:
                    fit = next((f for f in sorted(set(si) | set(sj), key=str) if si.get(f) != sj.get(f)), "")
                    ci = next((c for c in _merge_cells(base, X[i]) if c.get("lifestyle") == v and c.get("fit") == fit), {"models_to": 0})
                    cj = next((c for c in _merge_cells(base, X[j]) if c.get("lifestyle") == v and c.get("fit") == fit), {"models_to": 0})
                    viol.append({"ds": [D[i]["id"], D[j]["id"]], "msg": f"{v} × {fit}을 결정 {i+1} '{ch[i]}'은 {desc(ci)}, 결정 {j+1} '{ch[j]}'은 {desc(cj)}로 둡니다"})
                    break
        merged = base
        for ov in ovs:
            if ov:
                merged = _merge_cells(merged, ov)
        n = cnt(merged)
        for i in range(len(D)):
            if i == first or not T[i] or "몇" not in str(D[i].get("question") or ""):
                continue
            m = re.match(r"\s*(\d+)\s*개", str(ch[i]))
            got = n.get(T[i][0])
            if not m or got is None or int(m.group(1)) == got:
                continue
            others = [D[k]["id"] for k in range(len(D)) if k != i and ovs[k]]
            if not others:
                if combo.count(0) >= len(D) - 1:
                    issues.append(f"결정 {i+1} '{ch[i]}': 이름은 {T[i][1]} {m.group(1)}개, 선택지 cells 로 계산하면 {got}개")
                continue
            viol.append({"ds": [D[i]["id"]] + others, "msg": f"결정 {i+1} '{ch[i]}'은 {T[i][1]} {m.group(1)}개인데, 이 조합이면 {T[i][1]} {got}개입니다"})
        dev = [i for i in range(len(D)) if ch[i] != D[i].get("recommend")]
        if not dev:
            vv = plan
        elif len(dev) == 1:
            vv = (dec1.get(D[dev[0]]["id"]) or {}).get(ch[dev[0]]) or (vol(merged) if ovs[dev[0]] else None)
        elif all(ovs[i] for i in dev) and not viol:
            vv = vol(merged)
        else:
            vv = None
        out["|".join(map(str, combo))] = {"viol": viol, "n": {k: n.get(k) for k in ("total", "KOR", "CHN")}, "vol": vv}
    dep = [d["id"] for i, d in enumerate(D) if i != first and any(od.get("cells") for od in d.get("options_detail") or [])]
    return {"first": D[first]["id"] if first is not None else None, "dep": dep, "ids": [d["id"] for d in D], "combos": out, "issues": issues}


V2_EFF = re.compile(r"(중국|한국|동남아 등|전체)\s*(?:계산식\s*)?물량(?:은|이|는)?\s*(?:약\s*)?(\d{1,3}(?:,\d{3})+|\d{4,})\s*(?:pcs|장)(?!\s*(?:→|줄|늘|적|많|차이|빠))")


def plan_alloc_v2(pack, an, stem):
    """12/7 ACC v2 페이지: 화면 물량 = acc_v2_attach.alloc_v2(지금 plan_top.cells). 비교 기준 = 판매 시즌 실제 입고(시즌 전체).
    기존 plan_alloc 과 같은 모양(life·_plan·cells_to·dec)으로 돌려줘 첫 화면 문구가 그대로 v2 숫자를 쓴다. v2 = 원본 alloc."""
    V2 = _v2_mod()
    pt = an.get("plan_top") or {}
    v2 = acc_v2_of(pack)
    A = V2.alloc_v2(pack, stem, v2, cells=pt.get("cells"))
    life = {}
    for x in A["rows"]:
        L = life.setdefault(x["lifestyle"], {"KOR": 0, "CHN": 0, "SEA": 0, "cells": {}})
        L[x["region"]] += x["vol"] or 0
        c = L["cells"].setdefault(x["cell"], {"KOR": 0, "CHN": 0, "SEA": 0, "calc": {}})
        c[x["region"]] = x["vol"] or 0
        c["calc"][x["region"]] = {"how": x.get("how"), "st": x.get("st"), "vol": x.get("vol"), "stor_cy": x.get("stor_cy")}
    T, VS = A["total"], A.get("vs_stor_pct") or {}
    life["_plan"] = {"KOR": T["KOR"], "CHN": T["CHN"], "ETC": T["SEA"], "total": T["total"], "etc_rule": "",
                     "vs_base_pct": {"KOR": VS.get("KOR"), "CHN": VS.get("CHN"), "ETC": VS.get("SEA"), "total": VS.get("total")}}
    dec, issues = {}, []
    for d in an.get("decisions") or []:
        for od in d.get("options_detail") or []:
            if not od.get("cells"):
                continue
            B = V2.alloc_v2(pack, stem, v2, cells=_merge_cells(pt.get("cells"), od["cells"]), compare=False)["total"]
            dec.setdefault(d.get("id"), {})[od.get("label")] = {"KOR": B["KOR"], "CHN": B["CHN"], "ETC": B["SEA"], "total": B["total"]}
    for d in an.get("decisions") or []:   # 선택지 effect 의 '한국/중국/동남아 등/전체 물량 n pcs' = 그 선택지 v2 계산값(±1%)
        for od in d.get("options_detail") or []:
            e = (dec.get(d.get("id")) or {}).get(od.get("label")) or (life["_plan"] if (od.get("label") == d.get("recommend") and not od.get("cells")) else None)
            eff = str(od.get("effect") or "")
            if not e or not eff:
                continue
            for mm in V2_EFF.finditer(eff):
                if re.match(r"(?:(?!, |다\.).){0,45}?(늘어|줄어|늘고|줄고|늘린|줄인|많아|적어)", eff[mm.end():mm.end() + 50]):
                    continue
                key = {"중국": "CHN", "한국": "KOR", "동남아 등": "ETC", "전체": "total"}[mm.group(1)]
                x, got = float(mm.group(2).replace(",", "")), e.get(key)
                if got and abs(x - got) > max(2, got * 0.01):
                    issues.append({"decision": d.get("id"), "option": od.get("label"), "effect": eff[:120], "calc_total": got, "key": key, "basis": "acc_v2"})
    try:
        f = ROOT / ("review/_decision_check_ne.json" if __import__("os").environ.get("CAT_OVERRIDE_DIR") else "review/_decision_check.json")   # 12/21 새 판 빌드(override)와 옛 빌드가 같은 파일을 덮어써 서로의 결과로 검사되던 문제
        allc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        allc[stem] = issues
        f.write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    return dict(life=life, cells_to=pt.get("cells"), dec=dec, v2=A, issues=issues)


def v2_scale(scale, A, v2):
    """v2 페이지: 첫 화면 비교 기준(vol_base)을 판매 시즌 실제 입고(시즌 전체)로 바꾼 scale 사본. 기존 이니셜 기준은 화면에서 '참고'로만."""
    sc = json.loads(json.dumps(scale or {}))
    cat = sc.setdefault("category", {})
    S = v2.get("season") or cat.get("sales") or ""
    ST = A.get("stor_cy") or {}
    cp = dict(cat.get("compare") or {})
    cp["volume_old"] = cp.get("volume")
    cp["volume"] = f"{S} 실제 입고"
    cp["note"] = (f"비교 기준 = {S} 판매 시즌 실제 입고(시즌 전체 = 이니셜 + 리오더). "
                  + ("" if v2.get("closed") else f"{S}는 진행 중이라 {v2.get('asof')}까지 들어온 입고. ")
                  + "이니셜 오더는 참고 열로만 둡니다.")
    cat["compare"] = cp
    cat["vol_base"] = ST.get("total")
    for r in ("KOR", "CHN"):
        cat.setdefault("regions", {}).setdefault(r, {})["vol_base"] = ST.get(r)
    cat.setdefault("etc", {})["vol_base"] = ST.get("SEA")
    BL = {x["lifestyle"]: x["regions"] for x in A.get("by_life") or []}
    seen = set()
    for x in sc.get("lifestyles") or []:
        seen.add(x.get("value"))
        for r in ("KOR", "CHN"):
            x.setdefault("regions", {}).setdefault(r, {})["vol_base"] = ((BL.get(x.get("value")) or {}).get(r) or {}).get("stor_cy") or 0
    for k, rg in BL.items():
        if k not in seen:
            sc.setdefault("lifestyles", []).append({"value": k, "regions": {r: {"vol_base": (rg.get(r) or {}).get("stor_cy") or 0} for r in ("KOR", "CHN")}})
    kc = sum(((x.get("regions") or {}).get(r) or {}).get("vol_base") or 0 for x in sc.get("lifestyles") or [] for r in ("KOR", "CHN"))
    for x in sc.get("lifestyles") or []:   # 비교 기준 물량 비중(한국+중국 실제 입고)
        v = sum(((x.get("regions") or {}).get(r) or {}).get("vol_base") or 0 for r in ("KOR", "CHN"))
        x["vol_base_share"] = round(v / kc * 100, 1) if kc else None
    if isinstance(cat.get("acc"), dict):
        cat["acc"] = {**cat["acc"], "formula": A.get("formula")}
    return sc


def v2_slim(pack, v2, A):
    """화면용 v2 자료: 라벨 조합·라이프스타일 지표, 호조·부진 스타일(사진), 물량 표, Premium 레퍼런스, 시장 이슈."""
    st = pack["internal"]["styles"]
    img = {}
    for k in ("cy_all", "ly_all", "ny_all"):
        for s in st.get(k) or []:
            img.setdefault(s["part_cd"], {"img": s.get("img"), "nm": s.get("prdt_nm"), "tp": s.get("tag_price")})
    tops = {r: {c: [dict(x, **(img.get(x["part_cd"]) or {})) for x in (v2.get("top") or {}).get(r, {}).get(c, [])] for c in ("호조", "부진")} for r in ("KOR", "CHN", "SEA")}
    keep = ("n", "stor", "sale", "carry_sale", "sale_new", "st", "end_stock", "avg4", "woc", "no_recent_sale", "lost", "class", "open")
    cells = [{"lifestyle": c["lifestyle"], "cell": c["cell"], "regions": {r: {k: g.get(k) for k in keep} for r, g in c["regions"].items() if g}} for c in v2.get("cells") or []]
    lifes = [{"lifestyle": c["lifestyle"], "regions": {r: {k: g.get(k) for k in keep} for r, g in c["regions"].items() if g}} for c in v2.get("lifestyles") or []]
    mk = pack.get("market") or {}
    return dict(season=v2.get("season"), ly=v2.get("ly"), closed=v2.get("closed"), asof=v2.get("asof"), window=v2.get("window"), period=v2.get("period"),
                cell_axis=v2.get("cell_axis"), stock_src=v2.get("stock_src"), medians=v2.get("medians"), target_woc=v2.get("target_woc"),
                progress=v2.get("progress"), counts=v2.get("counts"), cells=cells, lifestyles=lifes, top=tops, limits=v2.get("limits"),
                alloc={k: A.get(k) for k in ("rows", "total", "stor_cy", "vs_stor_pct", "init_cy", "old_init_rule", "models", "target_woc", "formula", "by_life")},
                prem=mk.get("premium_ref"), issue=mk.get("issue"))


def _common_axes(pack):
    """12/6: 스커트·원피스처럼 RAW 기장이 Mini·Midi·Micro 인 아이템은 상의 기장 묶음(크롭~롱)에 안 맞아
    Mini 가 빠지고 Long 만 남아 '롱 100%'로 보인다 → 기장 비교 행의 MLB 칸을 비우고 note 로 이유를 남긴다(외부 칸은 유지)."""
    ax = list(pack.get("common_axes") or [])
    vals = {str(r.get("value") or "").strip().lower() for a in (pack["internal"].get("axes") or []) if a.get("key") == "LENGTH_NM" for r in a.get("rows") or []}
    if vals & {"mini", "midi", "micro", "maxi"}:
        ax = [dict(a, mlb_26f_sale={}, mlb_26f_models={}, mlb_26f_st={}, mlb_27f_models={},
                   note=(a.get("note") or "") + " · MLB 라벨 조합 비움: RAW 기장(Mini·Midi·Long)이 상의 기장 묶음과 달라 Mini 가 빠지고 Long 만 남는다 — MLB 기장은 본문 라벨 표 기준")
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
        inner_combo={k: ([{kk: vv for kk, vv in f.items() if kk not in ('models', 'ny_rest')} for f in v] if k in ('up', 'down') else v) for k, v in (pack["internal"].get("inner_combo") or {}).items()} or None,   # 12/18 R78 이너 라벨 조합 표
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

PCS_JS = r"""<script>(function(){const RX=/(\d)\s?장(?=$|[^가-힣]|이|으로|을|은|의|과|와|에|씩|만|도|보다|까지|인|부터|가|뿐|대로|으로|이다|이며|이고|이면|쯤|가량|안팎|내외|정도|에서)/g,RX2=/(?<![가-힣])장수(?!선)/g,PJM={은:'는',을:'를',으로:'로',과:'와'};function PJ(s){return s.replace(/pcs()(으로|은|을|과)/g,(m,b,p)=>'pcs'+b+PJM[p]).replace(/pcs이(?=$|[^가-힣])/g,'pcs가')}function fix(root){const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.parentElement?.closest('script,style'))continue;const v=n.nodeValue;if(v.indexOf('장')<0&&v.indexOf('TBA')<0&&v.indexOf('pcs')<0)continue;const t=PJ(v.replace(/\(장\)/g,'(pcs)').replace(RX2,'pcs').replace(RX,'$1pcs')).replace(/\bTBA\b/g,'미입력');if(t!==v)n.nodeValue=t;}}
fix(document.body);new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1)fix(x);else if(x.nodeType===3&&x.parentNode)fix(x.parentNode)}))).observe(document.body,{childList:true,subtree:true});})();</script>"""  # 12/4 사용자: 장·장수 → pcs (화면 글 전체)

POLITE_JS = r"""<script>(function(){const MV={'키운다':'늘림','줄인다':'줄임','늘린다':'늘림','지킨다':'유지','나눈다':'나눔','넣는다':'넣기','새로 넣는다':'신규 추가','뺀다':'제외','바꾼다':'구성 변경','넣지 않는다':'넣지 않기'};
const ADJ='이크쁘프싸짜르느쓰하',ND={'과다':1,'최다':1,'바다':1,'보다':1,'마다':1,'뮤다':1};
const jg=c=>{const k=c.charCodeAt(0)-0xAC00;return k>=0&&k<11172?k%28:-1}, cp=(c,j)=>String.fromCharCode(0xAC00+Math.floor((c.charCodeAt(0)-0xAC00)/28)*28+j);
function end(p2,c){ if(c==='니'&&p2&&jg(p2)===17) return null; if(jg(c)<0) return c+'입니다'; if(c==='는'&&p2&&jg(p2)>0) return '\u0001'; const j=jg(c);
 if(j===4||j===8) return cp(c,17)+'니다'; if(j===0){ if(ADJ.indexOf(c)>=0||(c==='니'&&p2==='아')) return cp(c,17)+'니다'; return c+'입니다'; } return c+'습니다'; }
const RX=/([^\s.,()\[\]"“”'’「」·|]?)([^\s.,()\[\]"“”'’「」·|])다(?=\s*$|\.|,|\s*[—·|(\[;)→]|\t|\n|\s*<)/g;
function pol(v){ const t=v.trim(), a=t.replace(/^[▲▼■●◆]\s*/,''); if(MV[a]) return v.replace(a,MV[a]);
 return v.replace(RX,(m,p2,c,o,str)=>{ const nx=str.charAt(o+m.length); if((nx&&'”"\'’」'.indexOf(nx)>=0)||ND[c+'다']||/[A-Za-z]/.test(c)&&!p2) return m; p2=p2||''; const r=end(p2,c); if(r==null) return m; return r==='\u0001'?p2+'습니다':p2+r; }); }
function fix(root){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const e=n.parentNode; return e&&e.closest&&e.closest('script,style,q,blockquote,.quote,.vq,.orig,.cn')?2:1;}}); let n; while(n=w.nextNode()){ const v=n.nodeValue; if(v.indexOf('다')<0) continue; const t=pol(v); if(t!==v) n.nodeValue=t; } }
fix(document.body); new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1)fix(x);else if(x.nodeType===3&&x.parentNode)fix(x.parentNode)}))).observe(document.body,{childList:true,subtree:true});})();</script>"""  # 12/7 사용자: 화면 글 반말(~한다·~줄인다) → 존댓말, 판정 칩은 명사형

INNER_JS = r"""<script>(function(){let k=0;const t=setInterval(()=>{k++;const h=window.__INNER,c=document.querySelector('#c1');if(!h||!c){if(k>60)clearInterval(t);return;}const s2=[...c.querySelectorAll('.sec')].find(x=>/^②/.test(((x.querySelector('h3')||{}).textContent||'').trim()));if(!s2&&k<60)return;clearInterval(t);if(c.querySelector('.u7inner'))return;const d=document.createElement('div');d.innerHTML=h;const ns=[...d.children];if(s2)ns.forEach(n=>s2.before(n));else ns.forEach(n=>c.append(n));},150);})();</script><style>.u7combo .chip.up,.u7inner .chip.up{background:#e6f4ea;color:#1e6b34}.u7combo .chip.dn,.u7inner .chip.dn{background:#fdecea;color:#a1271c}.u7inner .card p,.u7combo .card p{line-height:1.65}</style>"""  # 12/18 R78 사용자: 그래픽·스트레치·후가공·기능·워싱 분석이 보이지 않음 → PART 01 ② 앞(라이프스타일보다 먼저)에 조합 분석 + 컬럼별 판단 블록
OPEN_JS = r"""<script>(function(){const KEEP=/근거 숫자|사진|용어 사전|데이터 한계|출처|개 더 보기|모델 \d+개 보기|품번 \d+|원문|CSV|표 전체/;
// 12/18 사용자: 부록은 전부 접고, 평균 이상 모델 비율표·근거 표·모델 목록·전체 자료처럼 긴 것은 접는다. 짧은 이유 글(왜 팔렸나·선택 근거)만 펼친다.
const OPENC=/(^|\s)(brief-more)(\s|$)/, CLOSEC=/(^|\s)(p3img|rel|u7all|apx-in|sec-ev|u7full|u7vol|u7raw|sitd|fold|fold3|u45sc|nwd|scx|evt)(\s|$)/;
const OPENT=/이유|선정 근거|선택 근거|세부 근거|^판단 근거$|판매 근거/;
function go(root){(root.querySelectorAll?root.querySelectorAll('details'):[]).forEach(d=>{if(d.dataset.ao)return;d.dataset.ao=1;const s=((d.querySelector(':scope>summary')||{}).textContent||'').trim();
if(d.closest('#apx')){d.open=false;return;} if(KEEP.test(s)||CLOSEC.test(d.className)||/비교|표|목록|계산|시나리오|전체 자료/.test(s)){d.open=false;return;} if(OPENC.test(d.className)&&OPENT.test(s))d.open=true;});}
go(document);new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1){if(x.tagName==='DETAILS')x.parentNode&&go(x.parentNode);else go(x);}}))).observe(document.body,{childList:true,subtree:true});})();</script>"""  # 12/14 사용자: 불필요한 숨김은 펼쳐 보이게 — 판단 이유·해석·지역 근거는 펼침, 근거 숫자 목록·사진·용어·출처는 접힘

GAP_JS = r"""<script>(function(){const SEL='span.chip,span.k,span.lb,span.tg,span.mv,span.vb,span.vv,span.role,span.sb,span.ust,span.sg,span.mn,b.ct';
function one(e){ if(e.dataset.gp) return; e.dataset.gp='1'; const t=e.textContent||''; if(!t.trim()||/^[\d.,\s]+$/.test(t)) return; const nx=e.nextSibling; if(!nx) return;
 if(nx.nodeType===3){ if(nx.nodeValue&&!/^[\s·,.:;)\]—–-]/.test(nx.nodeValue)) nx.nodeValue=' '+nx.nodeValue; }
 else if(nx.nodeType===1&&/^(SPAN|B|A|I|EM|STRONG|SMALL)$/.test(nx.tagName)){ e.after(document.createTextNode(' ')); } }
function gap(root){ if(!root||!root.querySelectorAll) return; if(root.matches&&root.matches(SEL)) one(root); root.querySelectorAll(SEL).forEach(one); }
gap(document.body); new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1)gap(x)}))).observe(document.body,{childList:true,subtree:true});})();</script>"""  # 12/16 꼬리표(칩·머리말)와 바로 뒤 글 사이에 공백 — 화면 글을 복사하거나 글로 뽑을 때 '판매 비교판매율'처럼 붙지 않게

SS_RESULT_JS = r"""<script>(function(){const MAP=[['28S 기획 RAW가 아직 없어, 가장 최근 같은 계절 구성(27S)을 출발점으로 새로 짠 제안입니다','27S는 발주까지 끝난 결과입니다. 26S 판매 · 27S 발주 결과 · 트렌드를 합쳐 28S 구성을 새로 짠 가이드입니다'],
['27S RAW 현재 구성','27S 발주 결과'],['현재 구성(27S RAW)','27S 발주 결과'],['현재 구성 27S 발주','27S 발주 결과'],['27S RAW에 새로 추가할 모델','27S 발주에 없던 새 모델'],['27S RAW에 새로 추가','27S 발주에 없던 새 모델'],['27S RAW에 없음','27S 발주에 없음'],
['RAW 모델 사양 변경','28S 유지 · 사양 변경'],['RAW 모델 유지 · 시험','28S 유지 · 시험'],['현재 구성에 부족한 것','27S 발주 모델과 다른 점'],['가장 가까운 RAW 모델','가장 가까운 27S 발주 모델'],['RAW 모델','27S 발주 모델'],['27S RAW','27S 발주'],['현재 구성','27S 발주']];
function rp(v){let t=v;for(const [a,b] of MAP){if(t.indexOf(a)>=0)t=t.split(a).join(b);}return t.replace(/27S 발주 발주/g,'27S 발주').replace(/27S 27S/g,'27S').replace(/27S 발주 (\d+)개 유지/g,'27S 발주 $1개 → 28S $1개').replace(/27S 발주 모델 유지/g,'28S 유지').replace(/27S 발주 유지/g,'27S 발주와 같게').replace(/빼는 모델을 빼고 새로 넣는 모델을 더한 추천 모델 수/g,'27S 발주 모델에서 28S 구성 제외 모델을 빼고 28S 신규 추가 모델을 더한 28S 모델 수');}
function fix(root){const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const e=n.parentNode;return e&&e.closest&&e.closest('script,style,q,blockquote,.quote,.vq,.orig,.cn')?2:1;}});let n;while(n=w.nextNode()){const v=n.nodeValue;if(v.indexOf('RAW')<0&&v.indexOf('현재 구성')<0&&v.indexOf('27S')<0)continue;const t=rp(v);if(t!==v)n.nodeValue=t;}}
fix(document.body);document.title=rp(document.title);new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1)fix(x);else if(x.nodeType===3&&x.parentNode)fix(x.parentNode)}))).observe(document.body,{childList:true,subtree:true});})();</script>"""  # 12/15 사용자: S/S 27S는 발주까지 끝난 결과 — 화면 라벨 '27S RAW 현재 구성' → '27S 발주 결과'(F/W 27F RAW 는 그대로)

# 12/17 사용자: 이미 공개해 둔 발표본(Codex 작성, presentations/ 에 올라가 있음)도 대시보드 맨 위에 다시 보이게 한다.
LEGACY_DECKS = {
    "JP_28S": ("<style>#jpPresent{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px 22px;padding:15px 18px;margin:10px 0 17px;"
               "border:1px solid #d2e3df;border-left:4px solid #19695d;background:#f2f7f6;color:#1b3840;border-radius:5px;word-break:keep-all;line-height:1.5}"
               "#jpPresent strong{font-size:17px;font-weight:720}#jpPresent small{display:block;color:#425a60;font-size:14px;margin-top:3px}"
               "#jpPresent div:first-child{flex:1 1 425px}#jpPresent div:last-child{display:flex;gap:8px;flex-wrap:wrap}"
               "#jpPresent a{display:inline-block;text-decoration:none;padding:9px 14px;border-radius:4px;background:#fff;color:#224852;border:1px solid #b9ceca;white-space:nowrap;font-size:15px;font-weight:640}"
               "#jpPresent a:first-child{background:#164d48;color:#fff;border-color:#164d48}</style>"
               '<section id="jpPresent" aria-label="28S 점퍼 발표 자료"><div><strong>28S 점퍼 발표본</strong>'
               "<small>27S 26개에서 이 페이지 제안은 3개를 제외하고 시장 추가 모델 8개를 더해 31개입니다(12/21 새 판). 별도 발표안(V9)은 2개를 통합하고 다른 신규 2개를 검토해 26개입니다.</small></div>"
               '<div><a href="presentations/JP_28S_v9.html?present=1" target="_blank" rel="noopener">V9 수정 발표본 ↗</a>'
               '<a href="presentations/JP_28S_v8.html?present=1" target="_blank" rel="noopener">V8 원본 ↗</a></div></section>'),
}


_CN = None


def attach_cn(sp, st):
    """12/17 scripts/cn_market.py 결과를 화면 데이터에 붙인다. 페이지 시즌(판매·기획)이 같을 때만."""
    global _CN
    if _CN is None:
        f = ROOT / "plan" / "cn_market.json"
        _CN = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    e = (_CN.get("stems") or {}).get(st)
    se = (sp.get("meta") or {}).get("seasons") or {}
    if not e or (e["sales"], e["plan"]) != (se.get("sales"), se.get("plan")):
        return
    t = dict(e["tmall"] or {})
    fit_amt = t.pop("_fit_amt", None)
    sp["cn"] = dict(window=e["window"], red=e["red"], tmall=t or None, links=_CN.get("links"), pulled=_CN.get("pulled"))
    for c in sp.get("common") or []:
        if c.get("axis") == "핏":
            c["red"] = ((e["red"] or {}).get("fit") or {}).get("dist")
            c["tmall"] = fit_amt
        elif c.get("axis") == "기장":
            c["red"] = ((e["red"] or {}).get("len") or {}).get("dist")


# 12/17 헤드라인 줄바꿈: 큰 글씨(18px 이상) 문장이 길면 "때문에," 뒤에서 줄을 바꾼다(근거 줄 → 결론 줄, 문장은 하나 그대로)
HL_JS = r"""<script>(function(){function brk(){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const hit=[];let n;while(n=w.nextNode()){const m=/때문에,? /.exec(n.data);if(!m)continue;const i=m.index,L=m[0].length-1;const el=n.parentElement;if(!el||el.closest('script,style,textarea'))continue;const blk=el.closest('h1,h2,h3,p,div,span,b,strong')||el;if(parseFloat(getComputedStyle(el).fontSize)<18||(blk.textContent||'').length<45)continue;hit.push([n,i+L]);}hit.forEach(([n,i])=>{const r=n.splitText(i);n.parentNode.insertBefore(document.createElement('br'),r);r.data=r.data.replace(/^ /,'');});}let t=0;const go=()=>{clearTimeout(t);t=setTimeout(brk,60)};document.addEventListener('DOMContentLoaded',go);window.addEventListener('load',go);new MutationObserver(go).observe(document.documentElement,{childList:true,subtree:true});})();</script>"""


def deck_entry(st, OUT):
    """12/16 발표본 진입 버튼: site_deck/<st>.html 이 있으면 OUT/presentations/ 로 복사하고 버튼 HTML 을 돌려준다."""
    src = ROOT / "site_deck" / f"{st}.html"
    if not src.exists():
        return LEGACY_DECKS.get(st, "")
    (OUT / "presentations").mkdir(exist_ok=True)
    shutil.copyfile(src, OUT / "presentations" / f"{st}.html")
    dk = ROOT / "analysis" / "deck" / f"{st}.json"
    d = json.loads(dk.read_text(encoding="utf-8")) if dk.exists() else {}
    ko = ITEMS.get(st.split("_")[0], st.split("_")[0])
    sea = st.split("_")[-1]
    css = ("<style>#deckEntry{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px 22px;padding:15px 18px;margin:10px 0 17px;"
           "border:1px solid #cfe0fb;border-left:4px solid #3182f6;background:#f2f7ff;color:#191f28;border-radius:6px;word-break:keep-all;line-height:1.5}"
           "#deckEntry strong{font-size:17px;font-weight:800}#deckEntry small{display:block;color:#4e5968;font-size:14px;margin-top:3px}"
           "#deckEntry div:first-child{flex:1 1 425px}#deckEntry a{display:inline-block;text-decoration:none;padding:10px 16px;border-radius:6px;background:#191f28;color:#fff;font-size:15px;font-weight:700;white-space:nowrap}"
           "#deckEntry a:hover{background:#3182f6}</style>")
    return (css + f'<section id="deckEntry" aria-label="{html.escape(sea)} 발표본"><div><strong>{html.escape(sea)} {html.escape(ko)} 발표본</strong>'
            f'<small>{html.escape((d.get("s0") or {}).get("insight") or "")}</small></div>'
            f'<div><a href="presentations/{html.escape(st)}.html" target="_blank" rel="noopener">{html.escape(sea)} 발표 보기 ↗</a></div></section>')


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
.src.s-자사,.src.s-지역,.src.s-라벨{background:#257de0}.src.s-한국{background:#00866b}.src.s-중국{background:#b25000}.src.s-경쟁사{background:#c2410c}.src.s-SNS{background:#c0307a}.src.s-VOC{background:#6b4fd8}.src.s-RED{background:#e5484d}.src.s-전략{background:#3a3a3c}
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
.mi.r79grow img{border:3px solid #16a34a}.mi.r79mod img{border:3px solid #d97706}.mi.r79dna img{border:3px solid #b42318}.mi.r79grow span{background:#16a34a}.mi.r79mod span{background:#d97706}.mi.r79dna span{background:#b42318}.mi[class*=r79] span{white-space:nowrap;top:auto;bottom:2px;font-size:8px;padding:0 4px;line-height:13px;max-width:calc(100% - 4px);overflow:hidden}.mi.new img{border:2px dashed var(--blue)}.mi.new span{background:var(--blue);white-space:nowrap;top:auto;bottom:2px;font-size:8px;padding:0 4px;line-height:13px;max-width:calc(100% - 4px);overflow:hidden}.mi.mod img{border:2px solid var(--warn)}.mi.mod span{background:var(--warn)}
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
.opt.rec{border-color:var(--blue)}.opt.rec::after{content:" · 제안";color:var(--blue);font-size:12px}.opt.sel{background:var(--blue);color:#fff;border-color:var(--blue)}.opt.sel::after{color:#fff}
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
.lmRow,.lmHd{display:grid!important;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:24px;align-items:center}.lmHd{padding:0 0 4px}.lmHd .lmT{font-size:13px;font-weight:700;color:#3a3a3c}.lmHd .lmT small{font-weight:400;color:#6b7280}.lmRc{display:grid;grid-template-columns:1fr 1fr 52px;gap:12px;align-items:center}.lmF{margin-top:10px}.lmB em small.lmK0{left:0!important;right:auto!important;transform:none!important}@media(max-width:1100px){.lmRow,.lmHd{grid-template-columns:1fr}.lmHd>span:first-child{display:none}}.lmix{border:1px solid #e6e9f3;border-radius:14px;padding:14px 16px;background:#fff}.lmH{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px}.lmH b{font-size:16px}.lmR{display:grid;grid-template-columns:92px 1fr 1fr 48px;gap:10px;align-items:center;padding:9px 0;border-bottom:1px dashed #edf0f6;font-size:13.5px}.lmT{font-size:11.5px;color:#6b7280;padding:2px 0}.lmT small{font-weight:400}.lmN{display:flex;align-items:center;gap:6px;font-weight:600}.lmN i{width:9px;height:9px;border-radius:50%;display:inline-block}.lmC{display:flex;align-items:center;gap:6px}.lmB{position:relative;flex:1;height:10px;background:#f0f2f7;border-radius:6px}.lmB i{display:block;height:100%;border-radius:6px}.lmB em{position:absolute;top:-6px;height:22px;border-left:1.5px dashed #333}.lmB em small{position:absolute;top:-15px;left:-14px;font-size:10px;font-style:normal;color:#555;white-space:nowrap}.lmV{width:52px;text-align:right;font-size:14.4px;font-weight:800;color:#1f2937}.lmD{text-align:right;font-weight:800;font-size:15.5px}.lmD.p{color:#1a8a4a}.lmD.n{color:#c0392b}.lmE{margin-top:10px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12.5px}.lmQ{padding:2px 8px;border-radius:6px;font-weight:600}.lmQ.p{background:#e6f6ec;color:#1a7a3e}.lmQ.n{background:#fdeaea;color:#b42318}.lmM{margin-top:12px;background:#f5f6fa;border-radius:10px;padding:10px 12px;font-size:14px;font-weight:600;line-height:1.55}.why2 .f{font-size:14px;color:#5b5b66;font-weight:600}.why2 .f{font-size:16.5px!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45}.why2 .rs{font-size:14.5px;font-weight:500;margin:8px 0 6px;line-height:1.65;color:#3a3a3c;border-left:3px solid #3b5bdb;padding-left:10px}.why2 .rs::before{content:'왜? ';font-weight:700;color:#3b5bdb}.why2 ul{margin:4px 0 0;padding-left:18px;font-size:13.5px;line-height:1.6;color:#3a3a3c}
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
.cs{margin:0 0 16px}.cs .csd{font-size:15px;line-height:1.75;margin:6px 0 12px;max-width:1040px}.cs .csd b.ins{display:inline!important;color:#1d2a5b;font-weight:800}.cs .csp b,.cs .csi p b{display:inline!important}.csg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start}.csc{background:#fff;border-radius:16px;padding:14px 16px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.05)}.csc.up{border-top:4px solid #1d4ed8}.csc.fx{border-top:4px solid #c2410c}.csh{font-weight:800;font-size:15.5px;margin:0 0 8px;color:#1d2a5b}.csc.fx .csh{color:#9a3412}.csi{padding:9px 0;border-top:1px dashed #e6e9f3}.csi:first-of-type{border-top:0}.csi>b{font-size:15px;display:block}.csi .f{display:block;font-size:13px;color:#6b7280;margin:2px 0 4px;line-height:1.55}.csi p{margin:3px 0 0!important;font-size:14px!important;line-height:1.6}.cs .lb{display:inline-block;font-size:11.5px;font-weight:800;color:#fff;background:#1d2a5b;border-radius:5px;padding:1px 6px;margin-right:6px}.csc.fx .lb{background:#9a3412}.csp{margin:12px 0 0;background:#eef2fa;border-radius:12px;padding:10px 14px;font-size:14.5px;line-height:1.65}.csv{margin-top:16px}@media(max-width:1000px){.csg{grid-template-columns:1fr}}.krcn{margin:0 0 12px}.kct{width:100%;table-layout:auto;font-size:13.5px}.kct td:first-child,.kct th:first-child{min-width:9em}.kct colgroup+tr th,.kct td{vertical-align:top}.kc14,.kct:has(colgroup){table-layout:fixed}.kct td,.kct th{text-align:left!important;white-space:normal!important;vertical-align:top;padding:6px 8px!important;overflow-wrap:anywhere}.kct td:first-child,.kct th:first-child{width:110px}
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
#ptH .hd3{display:block;font-size:14px;font-weight:500;opacity:.9;margin-top:4px}#ptH .hd2{display:block;font-size:14.5px;font-weight:500;line-height:1.65;opacity:.92;margin:6px 0 4px}.csa{display:inline-flex;flex-wrap:wrap;gap:4px;margin:0 6px 0 0;vertical-align:1px}.csa i{font-style:normal;font-size:11.5px;font-weight:800;color:#1d2a5b;background:#e6ecff;border-radius:6px;padding:1px 7px}
.p3st{display:inline-block;font-size:11.5px;font-weight:800;border-radius:6px;padding:2px 8px;margin-right:6px}.p3st.add{background:#1d2a5b;color:#fff}.p3st.mod{background:#dbe4ff;color:#1d2a5b}.p3st.keep{background:#eef0f4;color:#444}.p3st.try{background:#fff3d6;color:#8a5a00}.p3raw{font-size:12.5px;color:#555;margin:4px 0 6px}.p3l{display:grid;grid-template-columns:118px minmax(0,1fr);gap:8px;padding:5px 0;border-top:1px dashed #e6e9f3;font-size:14px;line-height:1.6}.p3l>span{color:#6b7280;font-weight:700;font-size:12.5px}.sitd{margin-top:8px}.sitd>summary{cursor:pointer;font-size:13px;color:var(--blue);font-weight:700}.sitd>div{font-size:13.5px;line-height:1.65;color:#444;padding:6px 2px}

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
.lgoff{opacity:.55}.lgban{background:#fff4e5;color:#8a4b00;border:1px solid #f3c98b;border-radius:8px;padding:6px 10px;margin:0 0 8px;font-size:13px;opacity:1}#lgNow{margin-bottom:10px;font-size:14px}
#ptK{margin:-6px 0 16px}#ptK .pk-h{font-weight:800;font-size:15px;color:#1d2a5b;margin:0 0 8px}#ptK .pk-h span{font-weight:500;font-size:12.5px;color:#6b7280;margin-left:6px}#ptK .pk-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}#ptK .pk{border:1px solid #d7dcea;border-radius:14px;padding:12px 14px;background:#fff}#ptK .pk-t{display:flex;align-items:center;gap:8px;margin-bottom:6px}#ptK .pk-n{width:22px;height:22px;border-radius:50%;background:#1d2a5b;color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:12px;font-weight:800}#ptK .pk-s{font-size:12px;font-weight:800;border-radius:6px;padding:2px 8px}#ptK .pk-s.now{background:#1d2a5b;color:#fff}#ptK .pk-s.later{background:#fff4e5;color:#9a5b00}#ptK .pk-r{display:grid;grid-template-columns:62px 1fr;gap:6px;font-size:14px;line-height:1.6;margin:2px 0}#ptK .pk-r b{color:#6b7280;font-size:12.5px;padding-top:2px}#ptK .pk-l{margin-top:8px;display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13px}#ptK .pk-l a{color:#3b5bdb;font-weight:700}.flash{outline:3px solid #f59f00;outline-offset:4px;transition:outline .3s}details.p3img>summary{cursor:pointer;font-size:12.5px;color:#3b5bdb;font-weight:700;margin:0 0 6px}
.dopt.dx{opacity:.55;background:#f6f6f6}.dopt .dxw{display:block;margin-top:4px;color:#b42318;font-size:12.5px}.dopt .chip.on{background:#1d2a5b;color:#fff}.dst{display:inline-block;margin-left:8px;font-size:12px;font-weight:700;border-radius:6px;padding:1px 8px}.dst.on{background:#1d2a5b;color:#fff}.dst.no{background:#eef0f4;color:#4b5563}.dst.lk,.dst.wait{background:#fff4e5;color:#9a5b00}.dmsg{margin:8px 0;padding:10px 12px;border-radius:10px;background:#fff4e5;color:#7a4300;font-size:13.5px;line-height:1.6}.dnote p{margin:0 0 4px;color:#7a4300}.dsum .dsg{display:grid;grid-template-columns:1fr 1fr;gap:14px}.dsum .dsg>div:last-child{grid-column:1/-1}.dsum h4{margin:6px 0;font-size:15px}.dsum ul{margin:0;padding-left:18px}.dsum li{margin:0 0 6px}.dsum li span{display:block;font-size:13px;color:#4b5563}.dsum li.off span{color:#9a5b00}@media(max-width:900px){.dsum .dsg{grid-template-columns:1fr}}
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
.v2c{display:inline-block;font-size:12px;font-weight:700;padding:1px 8px;border-radius:99px;background:#eef0f4;color:#4b5563}.v2c.v2-up{background:#e0ebff;color:#1d4ed8}.v2c.v2-dn{background:#ffedd5;color:#c2410c}
.v2t tr.v2l td{background:#f6f7fb}.v2t td.v2how{white-space:normal;min-width:260px;text-align:left;font-size:12px;color:var(--ink2)}.v2two{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:900px){.v2two{grid-template-columns:1fr}}.v2gal a b{display:block;font-size:12px}.v2pc .r3{grid-template-columns:1fr 1fr}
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
.l10 .top{display:grid!important;grid-template-columns:130px 34px max-content 34px max-content 120px minmax(0,1fr);gap:8px!important;align-items:center;justify-items:start}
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

SIDE_TOGGLE_JS = r"""(function(){const b=document.querySelector('#sideToggle'); if(!b) return; const set=on=>{document.body.classList.toggle('sc',on); b.textContent=on?'▶':'◀'; try{localStorage.setItem('ca_side',on?'1':'0')}catch(e){}};
  let on=false; try{on=localStorage.getItem('ca_side')==='1'}catch(e){} set(on); b.onclick=()=>set(!document.body.classList.contains('sc'));})();"""
SIDE_NAV_JS = r"""// 사이드바: 시즌(L1) → 분류(L2) → 아이템(L3)
(function(){const sn=document.querySelector('.side2 .sn'); if(!sn) return; let S=sn.dataset.cs, G=sn.dataset.cg;
 const paint=()=>{sn.querySelectorAll('.l1').forEach(b=>b.classList.toggle('on',b.dataset.s===S)); sn.querySelectorAll('.l2').forEach(b=>{b.style.display=b.dataset.s===S?'':'none'; b.classList.toggle('on',b.dataset.s===S&&b.dataset.g===G)});
  sn.querySelectorAll('.l3').forEach(l=>l.classList.toggle('show',l.dataset.s===S&&l.dataset.g===G)); sn.querySelectorAll('.gsep').forEach(l=>l.style.display=l.dataset.s===S?'':'none');};
 sn.addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; if(b.classList.contains('l1')){S=b.dataset.s; const f=[...sn.querySelectorAll(`.l2[data-s="${S}"]`)].find(x=>!x.classList.contains('zero')); G=f?f.dataset.g:G;} else if(b.classList.contains('l2')) G=b.dataset.g; paint();});
 paint();
 const on=()=>{const L=[...document.querySelectorAll('.cnav a.ch')], T=L.map(a=>document.getElementById(a.getAttribute('href').slice(1))); let k=0; T.forEach((s,i)=>{if(s&&s.getBoundingClientRect().top<120)k=i}); L.forEach((a,i)=>a.classList.toggle('on',i===k));}; addEventListener('scroll',on,{passive:true}); on();})();"""

JS = r"""
const D=window.__D, A=D.a, P=D.p, $=s=>document.querySelector(s), CORE=A.mode==='core';
// 12/7 라이프스타일 태그 공통 계산(맨 위 요약·LS3 Lifestyle 라벨 조합이 함께 씀): 판매 시즌 모델 비중 대비 제안 모델 비중이 +5% 이상 = 키운다, −5% 이하 = 줄인다, 그 사이 = 유지
function lsMoves(vals){const L=((A.plan_top||{}).lifestyles)||[], by={}; L.forEach(x=>by[x.value]=x); vals=vals||L.map(x=>x.value);
 const CYL=P.cy_labels||{}, nC=Object.keys(CYL).length, CC={}; Object.values(CYL).forEach(v=>{const k=(v||{}).lifestyle||'TBA'; CC[k]=(CC[k]||0)+1});
 const R={}; vals.forEach(v=>{const x=by[v]||{}; R[v]={s:nC?(CC[v]||0):(x.models_from||0), t:x.models_to||0}});
 const ts=vals.reduce((a,v)=>a+R[v].s,0), tt=vals.reduce((a,v)=>a+R[v].t,0); if(!ts||!tt) return null;
 vals.forEach(v=>{const o=R[v]; o.sp=Math.round(o.s/ts*1000)/10; o.tp=Math.round(o.t/tt*1000)/10; const q=o.sp?(o.tp/o.sp-1)*100:(o.tp?100:0); o.mv=q>=5?'키운다':(q<=-5?'줄인다':'유지')}); return R}
const CAX_=(((P.meta||{}).acc_group||{}).order_axis||{}), CAXN='라이프스타일 × '+(CAX_.name?(()=>{const sg=String(CAX_.name).split(' · '), so=(P.meta||{}).item==='SOX'; return (so?sg.find(x=>/양말/.test(x)):sg.find(x=>!/양말/.test(x)))||sg[0];})().split('(')[0].trim()||'핏':'핏');   // 12/7 양말·소품이 한 축 이름을 나눠 씀   // 12/6 ACC: 라벨 조합 축 이름(가방 크기·신발 굽 높이)
const ISACC=!!((((P.scale||{}).category||{}).acc)), AGX_=(((P.meta||{}).acc_group||{}).axes||[]), shortAx=nm=>String(nm||'').replace(/\s*[(（].*$/,'')||String(nm||'');   // 12/6 ACC 페이지 판별·축 짧은 이름
const CAXT=()=>{const a=P.axes.find(z=>z.key===(CAX_.key||'FIT_INFO1'))||{}; return a.full?` title="${esc(a.full)}"`:''};   // 12/6 긴 축 설명은 조합 표 머리글 title 에만
const ktag=k=>{const t=String(k.tag||''); if(!ISACC||t!=='핏·기장') return t; const on=shortAx(CAX_.name||''); return on&&on!=='핏'&&String(k.text||'').includes(on)?on:(on==='핏'&&/핏|fit/i.test(String(k.text||''))?'핏':'구성');};   // 12/6 ACC: 시장 핵심 요인 칩 '핏·기장' → 라벨 조합 축 짧은 이름 또는 '구성'
const NEWPLAN=!(((P.meta||{}).seasons||{}).plan_has_raw===undefined?true:((P.meta||{}).seasons||{}).plan_has_raw);
const PJM={은:'는',을:'를',으로:'로',과:'와'}, PJ=s=>s.replace(/pcs()(으로|은|을|과)/g,(m,b,p)=>'pcs'+b+PJM[p]).replace(/pcs이(?=$|[^가-힣])/g,'pcs가').replace(/pcs이(고|며|면|다|지만|라)/g,'pcs$1');
const RV=v=>{const t=String(v??''); return /^-?\d+\.\d{3,}$/.test(t)?String(Math.round(Number(t)*10)/10):t}; const esc=s=>PJ(String(s??'').replace(/몇\s?장(?=$|[^가-힣]|이|으로|을|은|씩)/g,'몇 pcs').replace(/\(장\)/g,'(pcs)').replace(/(?<![가-힣])장수(?!선)/g,'pcs').replace(/(\d)\s?장(?=$|[^가-힣]|이|으로|을|은|의|과|와|에|씩|만|도|보다|까지|인|부터|가|뿐|대로|으로|이다|이며|이고|이면|쯤|가량|안팎|내외|정도|에서)/g,'$1pcs')).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const PKT=s=>String(s==null?'':s).replace(/'수요보다 많이 실음'/g,"'발주가 수요 추정보다 많음'").replace(/'덜 실음 — 늘릴 후보'/g,"'발주가 수요 추정보다 적음'").replace(/수요보다 많이 실음/g,'발주가 수요 추정의 1.2배 이상').replace(/수요보다 덜 실음 — 늘릴 후보/g,'발주가 수요 추정의 0.8배 이하 · 판매율 평균 이상').replace(/수요보다 덜 실음\(판매율 평균 이하 라벨 조합\)/g,'발주가 수요 추정의 0.8배 이하 · 판매율 평균 이하').replace(/수요만큼 실음/g,'발주가 수요 추정의 0.8~1.2배').replace(/잘 팔린 \uCE78/g,'판매율 평균 이상 라벨 조합');   /* 팩 원문(scale.py)의 비유 표현 → 숫자 기준 말(표시만) */
const pc1d=v=>typeof v==='number'&&Math.abs(v)<1000?v.toFixed(1):fmt(v);   /* 판매율·비중(%) 표시는 소수 한 자리 고정(41 → 41.0) */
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
const FTK={comp_top5:'중국 경쟁 브랜드 상위',products:'상품',price_cny:'가격(위안)',qty:'판매 수량',top_goods:'상위 상품',tag_price_chn:'중국 정가',tag_price:'정가',ly_same_week:'전년 같은 주',ly_cl_st_avg:'전년 마감 평균 판매율',ly_close:'전년 마감',cy_st_avg:'평균 판매율',sale:'판매',stor:'입고',st:'판매율',yoy:'전년 대비',share:'비중',styles:'모델 수',amt_mkrw:'판매액(백만원)',cy:'판매 시즌',ly:'전년',kor:'한국',chn:'중국',avg:'평균',rank:'순위',brand:'브랜드',name:'이름',sales:'판매',market_cat_month:'시장 카테고리 4주',mlb_cat_month:'MLB 카테고리 4주',weeks:'주',points:'점수',eng:'반응',followers:'팔로워',voc:'중국 VOC',overview:'요약',pos:'긍정',neg:'부정',n:'건수',naver_kwd:'네이버 검색어',top:'상위',kwd:'검색어',r4_yoy:'최근 4주 전년 대비',r4_cy:'최근 4주',reg:'',rows:'',cells:'조합',common_axes:'공통 기준 비교',instagram:'인스타',competitors:'경쟁사',musinsa:'무신사',mlb_26f_sale:'MLB 판매 시즌 판매 비중',mlb_26f_models:'MLB 판매 시즌 모델 비중',mlb_27f_models:'MLB RAW 모델 비중',internal:'',label_fix:'RAW 라벨 수정',raw:'RAW 원래 값',value:'계산에 쓴 값',label_cuts:'라벨 나눠 보기',models:'모델',lifestyle:'라이프스타일',brand_rank_month:'티몰 브랜드 순위(최근 4주)',all:'전체',sportive:'스포티브',feminine:'페미닌',share_pct:'점유율(%)',ly_cl_st_avg:'전년 마감 평균 판매율'};
if(ISACC){FLD.ord_chn='중국 이니셜 수량';}
const BRAW=(((P.meta||{}).seasons||{}).base_label||'27F')+' RAW 구성';
const PX={hit_codes:'평균 이상 품번',growth_pct:'증감(%)',share_pct:'점유율(%)',tag_cn:'중국 정가(위안)',tag_kr:'한국 정가',mlb_rank_month:'MLB 티몰 순위(최근 4주)',rank:'순위',tr_type:'트레이닝 유형',tr_mat:'트레이닝 소재',vlm_vfit:'사진 라벨 핏',vlm_color:'사진 라벨 컬러',vlm_mat:'사진 라벨 소재',vlm_design:'사진 라벨 디자인',vlm_vlen:'사진 라벨 기장',vlm_silhouette:'사진 라벨 실루엣',vlm_pattern:'사진 라벨 패턴',vlm_collar:'사진 라벨 칼라',vlm_neckline:'사진 라벨 넥라인',voc_extra:'추가 VOC',comp_top:'경쟁 브랜드 상위',region_compare:'한국·중국 비교',change_decomp:'판매량 변화 나눠 보기',axes:'라벨별',top_posts:'반응 상위 게시물',monthly_posts:'월별 게시물',by_lifestyle:'라이프스타일별',seasons:'시즌',sales_week:'판매 기준 주',base_n:'기준 구성 모델 수',ly_n:'전년 모델 수',cy_n:'모델 수',all_product_weighted:'전체 상품(판매 가중)',tr_type:'트레이닝 유형',region:'지역',meta:'',ITEM_KIND:'아이템 종류',RA_BAND:'터치감 구간',units:'판매 수량',season:'시즌 중',before:'시즌 전',design:'디자인',dist:'분포(%)',mat:'소재',fit:'핏',color:'컬러',labeled_posts:'라벨 붙은 게시물 수',posts:'게시물 수',reviews:'후기',themes:'주제',mentions:'언급 수',mention_pct:'언급 비중(%)',avg_grade:'평균 평점',low_grade_n:'3점 이하 후기 수',brands:'브랜드',category_share:'분류별 점수 비중(%)',price_q:'가격 분포',p25:'25% 지점',p50:'가운데',p75:'75% 지점',goods:'상품 수',best_rank:'최고 순위',median_price:'가운데 가격',kor_idx:'한국 판매율 ÷ 한국 평균',chn_idx:'중국 판매율 ÷ 중국 평균',kor_st:'한국 판매율(%)',chn_st:'중국 판매율(%)',ly_close:'전년 마감',ly_cl_st:'전년 마감 판매율(%)',cy_st:'판매율(%)',kor_avg:'한국 평균 판매율(%)',chn_avg:'중국 평균 판매율(%)',vlm_dist:'사진 라벨',coverage_pct:'라벨 붙은 비중(%)',sales_cny:'매출(위안)',month_category_share:'월별 분류 비중(%)',followers:'팔로워',eng:'반응',permalink:'게시물'};
const KX={mentions:'언급 수',share:'점유율(%)',demand:'수요(pcs)',demand_kc:'수요 한국+중국(pcs)',ord_kc:'기준 발주 한국+중국(pcs)',ini:'이니셜(pcs)',init:'이니셜(pcs)',re:'리오더(pcs)',w8:'첫 8주 판매(pcs)',ev:'구체 의견',ls:'라이프스타일',gap:'평균 대비 평가 차이',resp:'응답 수',val:'평가',body:'본문',title:'제목',insights:'주간 리포트 요점',cross:'라벨별 교차',top_neg:'가장 많은 불만',top_pos:'가장 많은 칭찬',label:'항목',note:'참고값',n_colors:'컬러 수',low_grade_n:'3점 이하 후기 수',user:'계정',tags:'태그',sale_pct:'판매 비중(%)',ord_kor:'한국 발주 수량',ord_chn:'중국 발주 수량',base_order:'기준 발주(pcs)',kw:'검색어',lines:'라인',dna:'MLB DNA',points:'점수',score:'점수',market_items:'시장 상품',ny_all:'기준 구성 모델',cy_all:'판매 시즌 모델',labels:'RAW 라벨',ov:'요약',n:'모델 수',ETC:'동남아 등',SEA:'동남아',KOR:'한국',CHN:'중국',TTL:'전체'};
KX.n_links='상품 링크 수';
if(ISACC){KX.ord_chn='중국 이니셜 수량';}
const hseg=x=>/^\d+$/.test(x)?'':(x in PX?PX[x]:(x in FTK?FTK[x]:(x in KX?KX[x]:(FLD[x]?FLD[x]:(AXN[x]?AXN[x]:(/^[a-z]+(_[a-z0-9]+)+$/.test(x)?'':x))))));
const hp=r=>String(r).split(/[./]/).map(hseg).filter(Boolean).join(' · ')||'자료';
const fl=k=>FLD[k]||KX[k]||(/[a-z]_|\.|\//.test(String(k))?String(k).split(/[./]/).map(x=>/^\d+$/.test(x)||x==='reg'?'':(REG[x]||FLD[x]||(x in FTK?FTK[x]:(KX[x]||(/^[a-z][a-z0-9]*(_[a-z0-9]+)*$/.test(x)?'':x))))).filter(Boolean).join(' · ')||'자료':(/^[a-z]+(_[a-z0-9]+)*$/.test(String(k))?'자료':k));
const axv=(k,v)=>{v=String(v).replace(/^rows[./]/,''); if(/^\d+$/.test(v)){const a=P.axes.find(z=>z.key===k), w=a&&(a.rows||[])[+v]; return w?String(w.value):''} return v==='TBA'?'미입력':v};
const VOCK={'版型':'핏','面料与做工':'소재·만듦새','面料':'소재','做工':'만듦새','配色':'배색','设计辨识度':'디자인 개성','保暖':'보온','尺码':'사이즈','价格':'가격','舒适度':'착용감','款式':'스타일','质量':'품질'};
const vocLb=s=>{s=String(s||''); const m=s.match(/^([^(（]+)[(（](.+)[)）]$/); return m&&VOCK[m[1].trim()]?`${VOCK[m[1].trim()]}(${m[2]})`:(VOCK[s]||s)};
function evInfo(e){const _r=evInfo0(e); if(!_r) return _r; return [_r[0],String(_r[1]).replace(/전년 (마감|같은 주) · 26F /g,'25F $1 ').replace(/\b([a-z]+(?:_[a-z0-9]+)+)\b/g,(w)=>PX[w]||FTK[w]||KX[w]||({hit_codes:'평균 이상 품번',growth_pct:'증감(%)',share_pct:'점유율(%)'})[w]||w.replace(/_/g,' ')).replace(/TBA/g,'미입력')];}
function evInfo0(e){ {const r0=String(e.ref||''), V=P.v2; let z;   // 12/7 ACC v2 근거 경로 → 사람이 읽는 이름
 const VK={st:'기간 판매율(이월 판매 뺀, %)',woc:'재고 주수(주)',stor:'기간 입고(pcs)',sale:'기간 판매(pcs)',carry_sale:'이월 판매 몫(추정, pcs)',sale_new:'이월 판매 뺀 판매(pcs)',open:'창 시작 재고(이월, pcs)',end_stock:'끝 주 재고(pcs)',avg4:'최근 4주 평균 판매(pcs)',lost:'품절 손실(pcs)',class:'분류(호조·보통·부진)',cls:'분류(호조·보통·부진)',n:'스타일 수',vol:'다음 시즌 물량(pcs)',sale_proj:'기간 판매 예상(pcs)',end_target:'목표 기말 재고(pcs)',avg4_end:'시즌 말 4주 평균 판매(pcs)',stor_cy:'판매 시즌 실제 입고(시즌 전체, pcs)',sale_cy:'판매 시즌 기간 판매(pcs)',init_cy:'판매 시즌 이니셜(참고, pcs)',old_vol:'기존 이니셜 기준(참고, pcs)',carry_stock:'이어지는 품번 지금 재고(pcs)',m:'다음 시즌 모델 수',n_raw:'RAW 모델 수',models_factor:'판매 상위 모델 몫',per_model_extra:'늘린 모델당 물량(pcs)',per_model:'모델당 물량(pcs)',value:'값',progress:'전년 같은 주 진도',ly_sale_same:'전년 같은 주 판매(pcs)',ly_sale_close:'전년 마감 판매(pcs)',ly_avg4_same:'전년 같은 주 4주 평균 판매(pcs)',ly_avg4_close:'전년 시즌 말 4주 평균 판매(pcs)',end_avg4_ratio:'전년 시즌 말 4주 ÷ 같은 주 4주',woc_median:'전년 시즌 말 재고 주수 가운데값(주)',now_stock:'지금 재고(pcs)',now_avg4:'지금 4주 평균 판매(pcs)',now_woc:'지금 재고 주수(주)',out_weeks:'품절 주 수',prdt_nm:'상품명',part_cd:'품번',total:'합계(pcs)',KOR:'한국(pcs)',CHN:'중국(pcs)',SEA:'동남아 등(pcs)'}, RG2={KOR:'한국',CHN:'중국',SEA:'동남아 등',total:'전체'};
 const vk=k=>VK[k]||'자료';
 if(/^accp\./.test(r0)){const RG3={KOR:'한국',CHN:'중국',SEA:'동남아 등'}, m1=r0.match(/regions\.(KOR|CHN|SEA)/), m2=r0.match(/\[([^\]|]+)\|?([^\]]*)\]/), m3=r0.match(/\.(cy|ly_same)\.(\w+)$/)||r0.match(/\.(\w+)$/);   // 12/22 용품 v2: 기간 판매 계산(review/new/<STEM>_accp.json) 경로
   const VK2=Object.assign({wk_avg:'모델 주평균 기간 판매(pcs)',growth:'전년 같은 기간 대비(%)',models_cy:'판매 모델(개)',models_ly:'전년 판매 모델(개)',last4:'최근 4주 판매(pcs)',last4_ly:'전년 같은 4주 판매(pcs)',share:'기간 판매 비중(%)'},VK);
   const k=m3?(m3[2]||m3[1]):''; return ['용품 기간 판매 계산',`${m1?RG3[m1[1]]+' · ':''}${m2?esc(m2[1])+(m2[2]?' × '+esc(m2[2]):'')+' · ':''}${r0.includes('ly_same')?'전년 같은 기간 ':''}${VK2[k]||'자료'}`];}
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.(cells|lifestyles)[./](\d+)[./]regions[./](KOR|CHN|SEA)[./](\w+)$/)){const q=((V||{})[z[1]]||[])[+z[2]]||{}; return [z[1]==='cells'?'ACC v2 라벨 조합':'ACC v2 라이프스타일',`${esc(q.lifestyle||'')}${q.cell?' × '+esc(q.cell):''} · ${RG2[z[3]]} · ${vk(z[4])}`];}
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.styles[./]([^./]+)[./]regions[./](KOR|CHN|SEA)[./](\w+)$/)){const s=(P.styles||{})[z[1]]||{}; return ['ACC v2 스타일',`${esc(s.nm||'')}(${esc(z[1])}) · ${RG2[z[2]]} · ${vk(z[3])}`];}
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.top[./](KOR|CHN|SEA)[./](호조|부진)[./](\d+)[./](\w+)$/)){const q=((((V||{}).top||{})[z[1]]||{})[z[2]]||[])[+z[3]]||{}; return ['ACC v2 호조·부진',`${RG2[z[1]]} ${z[2]} ${(+z[3])+1}번 ${esc(q.nm||q.prdt_nm||'')}(${esc(q.part_cd||'')}) · ${vk(z[4])}`];}
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.alloc\.rows[./](\d+)[./](\w+)$/)){const q=(((V||{}).alloc||{}).rows||[])[+z[1]]||{}; return ['ACC v2 물량',`${esc(q.lifestyle||'')} × ${esc(q.cell||'')} · ${RG2[q.region]||''} · ${vk(z[2])}`];}
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.alloc\.(total|stor_cy|vs_stor_pct|init_cy|old_init_rule|target_woc)[./](KOR|CHN|SEA|total)$/)){const L={total:'다음 시즌 물량(pcs)',stor_cy:'판매 시즌 실제 입고(시즌 전체, pcs)',vs_stor_pct:'실제 입고 대비(%)',init_cy:'판매 시즌 이니셜(참고, pcs)',old_init_rule:'기존 이니셜 기준(참고, pcs)',target_woc:'목표 재고 주수(주)'}; return ['ACC v2 물량',`${RG2[z[2]]} · ${L[z[1]]}`];}
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.alloc\.models[./](KOR|CHN|SEA)[./](n|m)$/)) return ['ACC v2 물량',`${RG2[z[1]]} · ${z[2]==='n'?'판매 시즌 모델 수':'다음 시즌 모델 수'}`];
 if(z=r0.match(/^internal\.scale\.category\.acc_v2\.(medians|target_woc|progress|ly_season_end|counts)[./](KOR|CHN|SEA)[./]?(.*)$/)){const L={medians:'가운데값',target_woc:'목표 재고 주수',progress:'진행 중 시즌 진도',ly_season_end:'전년 시즌 말',counts:'스타일 수'}, k=z[3].split(/[./]/).pop(); return ['ACC v2 기준',`${RG2[z[2]]} · ${L[z[1]]}${k?' · '+(z[1]==='medians'&&k==='st'?'기간 판매율 가운데값(%)':(z[1]==='medians'&&k==='woc'?'재고 주수 가운데값(주)':(z[1]==='counts'?esc(k):vk(k)))):''}`];}
 if(z=r0.match(/^market\.premium_ref\.items[./](\d+)[./]?(\w*)$/)){const q=(((V||{}).prem||{}).items||[])[+z[1]]||{}; return ['럭셔리 레퍼런스',`${esc(q.brand||'')} ${esc(q.product_name||'')} · ${({price_text:'가격',product_name:'상품명',brand:'브랜드',material:'소재',color:'컬러',design_type_label:'디자인'})[z[2]]||'상품'}`];}
 if(z=r0.match(/^market\.premium_ref\.brands_total[./](.+)$/)) return ['럭셔리 레퍼런스',`${esc(z[1])} 수집 상품 수`];
 if(z=r0.match(/^market\.issue\.musinsa_surge\.items[./](\d+)[./]?(\w*)$/)){const q=((((V||{}).issue||{}).musinsa_surge||{}).items||[])[+z[1]]||{}; return ['무신사 급상승',`${esc(q.brand||'')} ${esc(q.name||'')} · ${({rank_late:'뒤 절반 최고 순위',rank_early:'앞 절반 최고 순위',jump:'오른 순위 라벨 조합 수',price:'가격(원)',name:'상품명'})[z[2]]||'상품'}`];}
 if(z=r0.match(/^market\.issue\.instagram_top\.items[./](\d+)[./]?(\w*)$/)){const q=((((V||{}).issue||{}).instagram_top||{}).items||[])[+z[1]]||{}; return ['인스타 반응 상위',`@${esc(q.user||'')} ${esc(q.date||'')} · ${({eng:'반응 수',like:'좋아요',followers:'팔로워',eng_per_1k_followers:'팔로워 1천 명당 반응',design:'디자인'})[z[2]]||'게시물'}`];}
 if(z=r0.match(/^market\.issue\.tmall_brand_up\.items[./](\d+)[./]?(\w*)$/)){const q=((((V||{}).issue||{}).tmall_brand_up||{}).items||[])[+z[1]]||{}; return ['티몰 브랜드',`${esc(q.name||'')} · ${({yoy:'매출 전년 대비(%)',share_pct:'점유율(%)',rank:'월 순위'})[z[2]]||'자료'}`];}
 if(/^internal\.scale\.category\.acc_v2\./.test(r0)) return ['ACC v2','기간 판매율·재고 주수 계산'];
 if(z=r0.match(/^internal\.style_color\.styles[./](\w+)[./]colors[./]\d+[./]regions[./](KOR|CHN|SEA)[./](\w+)$/)) return ['스타일 × 컬러 판매',`${esc(z[1])} 컬러 · ${({KOR:'한국',CHN:'중국',SEA:'동남아 등'})[z[2]]} ${({sale:'누적 판매(pcs)',stor:'누적 입고(pcs)',st:'판매율(%)'})[z[3]]||esc(z[3])}`];
 if(z=r0.match(/^internal\.style_color\.groups[./]([^./]+)[./]windows[./](\w+)[./](KOR|CHN|SEA)[./](\w+)$/)) return ['상품 운영 기간·추이',`${esc(z[1])} ${esc(z[2])}${/F$/.test(z[2])?'(F/W 판매 창)':''} ${({KOR:'한국',CHN:'중국',SEA:'동남아 등'})[z[3]]} ${({sale:'판매 창 판매(pcs)',st:'판매 창 판매율(%)',n_sku:'컬러 단위 상품 수',per_sku:'상품당 판매(pcs)',ly_same_weeks_sale:'전년 같은 날짜까지 판매(pcs)',stor_in:'판매 창 입고(pcs)',open:'시작 재고(pcs)'})[z[4]]||esc(z[4])}`];
 if(/^internal\.style_color\./.test(r0)) return ['스타일 × 컬러 판매','같은 품번 계열 컬러·지역별 입고·판매'];
 if(z=r0.match(/^market\.china_acc_trend\.(cats|mlb)[./](\w+)[./](W\d+)[./](\w+)$/)) return ['티몰 ACC 흐름(26FW, 방향 참고)',`${z[1]==='mlb'?'MLB ':'시장 '}${esc(z[2])} ${z[3]} 최근 4주 ${({yoy:'매출 전년 대비(%)',share:'비중(%)',sales:'매출(위안)'})[z[4]]||esc(z[4])}`];
 if(z=r0.match(/^market\.china_acc_trend\.brands[./](\w+)[./](W\d+)[./](\d+)[./](\w+)$/)){const q=((((((V||{}).china_acc_trend||P.china_acc_trend||{}).brands)||{})[z[1]]||{})[z[2]]||[])[+z[3]]||{}; return ['티몰 ACC 흐름(26FW, 방향 참고)',`${esc(z[1])} ${z[2]} 브랜드 ${esc(q.name||('순위 '+(+z[3]+1)))} · ${({yoy:'매출 전년 대비(%)',rank:'월 순위',sales_cny:'매출(위안)'})[z[4]]||esc(z[4])}`];}
 if(z=r0.match(/^market\.premium_patterns\.counts[./](\w+)[./](.+)$/)) return ['럭셔리 패턴',`${({design:'디자인',material:'소재',color:'컬러',heel:'굽',toe:'앞코',silhouette:'실루엣'})[z[1]]||esc(z[1])} ${esc(z[2])} 상품 수`];} {const z=String(e.ref||'').match(/^acc[./]sections[./]([A-Za-z0-9_]+)[./](.+)$/); if(z){const d=(P.acc_sections||{})[z[1]]||{}, nm=esc(d.name_ko||z[1]), f=z[2].split(/[./]/), RG={TTL:'전체',KOR:'한국',CHN:'중국',SEA:'동남아',ETC:'동남아 등'}, SL={stor:'입고(pcs)',sale:'판매(pcs)',st:'판매율(%)',cl_stor:'전년 마감 입고(pcs)',cl_sale:'전년 마감 판매(pcs)',cl_st:'전년 마감 판매율(%)',sw_stor:'전년 같은 주 입고(pcs)',sw_sale:'전년 같은 주 판매(pcs)',sw_st:'전년 같은 주 판매율(%)',init:'이니셜(pcs)',re:'리오더(pcs)',re_share:'리오더 비중(%)'}, MD={sales:`${esc(d.sales||'판매 시즌')} 판매 모델 수`,sales_stocked:`${esc(d.sales||'판매 시즌')} 입고 모델 수`,ly:`${esc(d.ly||'전년')} 모델 수`,base_raw:`${esc(d.base||'기준')} RAW 모델 수`}; let w='자료';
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
   if(mm=r.match(/^china_weekly[./]comp_top5[./]([^./]+)[./](\w+)$/)) return ['중국 지사 리포트',`경쟁 브랜드 상위 · ${/^\d+$/.test(mm[1])?`${+mm[1]+1}위`:esc(brName(mm[1]))} · ${({units:'판매 수량',qty:'판매 수량',amt:'판매액',share:'비중(%)',n_links:'상품 링크 수'})[mm[2]]||esc(mm[2])}`];
   if(r.match(/^china_weekly[./]voc[./]cat_dim$/)) return ['중국 지사 리포트','고객 의견 분류 항목'];
   if(mm=r.match(/^market[./]musinsa[./]vlm_dist[./]vlm_design_by_cat[./]([^./]+)[./](labeled_pct|design_pct_of_labeled[./](.+))$/)){return ['무신사 사진 라벨(VLM)',mm[2]==='labeled_pct'?`${esc(mm[1])} 분류 점수 중 사진 라벨이 붙은 비중(%)`:`${esc(mm[1])} 분류 중 라벨 붙은 점수의 ${esc(mm[3])} 비중(%)`];}
   if(mm=r.match(/^style_cards[./]cards[./]([^./]+)[./](.+)$/)){const y=P.styles[mm[1]]||{};return ['스타일 카드',`${esc(y.nm||'')} <span class="lbl">${esc(mm[1])}</span> · ${esc(mm[2].replace(/[./]/g,' · ').replace('launch_kor','한국 출시일').replace('launch_chn','중국 출시일').replace('tag_kr','정가').replace('sale_dt_1st','첫 판매일'))}`]}}
  {const SEz=(P.meta&&P.meta.seasons)||{}, S_=SEz.sales||'26F', Y_=SEz.ly||'25F', B_=(SEz.base_label||SEz.plan||'27F')+' RAW';
   const KZ={styles_cy:`${S_} 모델 수`,styles_base:`${B_} 모델 수`,styles_ly:`${Y_} 모델 수`,sku_cy:`${S_} 컬러 수`,sku_base:`${B_} 컬러 수`,stor_cy:`${S_} 입고(pcs)`,sale_cy:`${S_} 판매(pcs)`,st_cy:`${S_} 판매율(%)`,
     ly_close_st:`${Y_} 마감 판매율(%)`,est_close_sale:`${S_} 예상 마감 판매(pcs)`,est_close_st:`${S_} 예상 마감 판매율(%)`,target_st:`목표 판매율(%) = ${Y_} 마감`,vol_g0:'시장이 그대로일 때 적정 물량(pcs)',
     vol_g0_pct:`적정 물량 − ${S_} 입고(%)`,vol_base:'비교 기준 물량(pcs)',base_order:'기준 발주(pcs)',models_with_order:'발주가 있는 모델 수',styles_pct_base_vs_cy:`${B_} 모델 수 ÷ ${S_} 모델 수(%)`,vol_base_share:'비교 기준 물량 비중(%)',stor_share:`${S_} 입고 비중(%)`,sale_share:`${S_} 판매 비중(%)`,progress_pct:'시즌 진도(%)',
     hit_rate:'평균 이상 팔린 모델 비율(%)',hit_stor_share:'평균 이상 모델에 실은 입고 비중(%)',hit_sale_share:'평균 이상 모델의 판매 비중(%)',avg_st:'평균 판매율(%)',n:'모델 수',hits:'평균 이상 모델 수',
     hit:'평균 이상 모델 TAG 중앙값',all:'전체 TAG 중앙값',models_base:`${B_} 중 그 지역 발주 모델 수`,share_in:'안에서 차지하는 판매 비중(%)',st:'판매율(%)',yoy:'전년 대비(%)',pct:'%'};
   let z;
   if(z=r.match(/^internal\.scale\.category\.cells\.rows[./](\d+)[./](\w+)$/)){const c=(((P.scale||{}).category||{}).cells||{}).rows||[], q=c[+z[1]]||{}; const CK={ord_vs_demand:'발주 ÷ 수요(배)',demand:'수요(pcs)',demand_kc:'수요 한국+중국(pcs)',n_cy:`${S_} 모델 수`,n_base:`${B_} 모델 수`,ord_base:`${B_} 발주(pcs)`,ord_kc:`${B_} 발주 한국+중국(pcs)`,st_cy:`${S_} 판매율(%)`,est_close_st:`${S_} 예상 마감 판매율(%)`,stor_cy:`${S_} 입고(pcs)`,sale_cy:`${S_} 판매(pcs)`};
     return ['라벨 조합 점검',`${esc(q.lifestyle||'')} × ${esc(q.fit||'')} · ${CK[z[2]]||esc(z[2])}`];}
   if(z=r.match(/^internal\.scale\.category\.cells\.rows[./](\d+)[./]reg[./](KOR|CHN|SEA|TTL)[./](\w+)$/)){const c=(((P.scale||{}).category||{}).cells||{}).rows||[], q=c[+z[1]]||{}; const RK={st:`${S_} 판매율(%)`,stor:`${S_} 입고(pcs)`,sale:`${S_} 판매(pcs)`,n:`${S_} 모델 수`,ord:`${B_} 발주(pcs)`,n_base:`${B_} 모델 수`,est_close_st:`${S_} 예상 마감 판매율(%)`};
     return ['조합 점검',`${esc(q.lifestyle||'')} × ${esc(q.fit||'')} · ${REG[z[2]]||z[2]} · ${RK[z[3]]||esc(z[3])}`];}
   if(z=r.match(/^internal\.scale\.category\.acc\.cells[./](\d+)[./]reg[./](KOR|CHN|ETC|SEA)[./](\w+)$/)){const q=((((P.scale||{}).category||{}).acc||{}).cells||[])[+z[1]]||{}; const AK={init:'이니셜(pcs)',ini:'이니셜(pcs)',re:'리오더(pcs)',sale:`${S_} 판매(이월 재고 판매 제외, pcs)`,sale_raw:`${S_} 판매(이월 포함, pcs)`,carry:'이월 재고 판매 몫(pcs)',w8:'첫 8주 판매(이월 재고 판매 제외, pcs)',n:'모델 수'};
     return ['ACC 조합',`${esc(q.lifestyle||'')} × ${esc(q.fit||'')} · ${REG[z[2]]||(z[2]==='ETC'?'동남아 등':z[2])} · ${AK[z[3]]||'자료'}`];}
   if(z=r.match(/^internal\.scale\.category\.acc\.(regions[./](KOR|CHN|ETC|SEA)|plan_init)[./]?(.*)$/)){const k=z[3]||'', AK={init:'이니셜(pcs)',re:'리오더(pcs)',sale:`${S_} 판매(pcs)`,re_share:'리오더 비중(%)',cover:'이니셜 커버율(이니셜 ÷ 이월 뺀 판매)',cover_raw:'이니셜 커버율(이니셜 ÷ 이월 포함 판매)',cover_hit:'평균 이상 라벨 조합들의 이니셜 커버율(느린 라벨 조합 상한)',st_avg:'판매율(이월 뺀 판매 ÷ 이니셜, %)',sale_adj:`${S_} 판매(이월 재고 판매 제외, pcs)`,carry_cut:'이월 재고 판매 몫(pcs)',carry_pct:'판매 중 이월 재고 몫(%)',w8_st:'첫 8주 소진율(이월 뺀, 이니셜 대비 %)'}; let lab;
     if(z[1]==='plan_init') lab=`${REG[k]||k} · 다음 시즌 이니셜 진행분(pcs)`; else {const m2=k.match(/^sell[./](\w+)$/); lab=`${REG[z[2]]||'동남아 등'} · ${m2?(m2[1]==='last'?(((P.meta||{}).seasons||{}).sales_closed===false?'지금까지 소진율(이니셜 대비 %)':'시즌 끝 소진율(이니셜 대비 %)'):(/^w\d+$/.test(m2[1])?`첫 ${m2[1].slice(1)}주 소진율(이니셜 대비 %)`:(/^wk_\d+$/.test(m2[1])?`이니셜 ${m2[1].slice(3)}% 소진까지 주 수`:(m2[1]==='weeks'?'판매 주 수':'자료')))):(AK[k]||'자료')}`;}
     return ['ACC 규모',lab];}
   if(z=r.match(/^internal\.scale\.category\.depth[./](KOR|CHN|ETC|SEA|TTL)[./](\w+)[./](\w+)$/)){const DK={median:'모델당 입고 가운데값(pcs)',mean:'모델당 평균 입고(pcs)',avg:'모델당 평균 입고(pcs)',n:'모델 수'}; return ['깊이(모델당 입고)',`${REG[z[1]]||z[1]} · ${z[2]==='all'?'전체':esc(z[2])} · ${DK[z[3]]||esc(z[3])}`];}
   if(z=r.match(/^internal\.scale\.(.+)$/)){const ps=z[1].split(/[./]/), out=[]; let i=0;
     for(;i<ps.length;i++){const q=ps[i]; if(q==='category'||q==='regions'||q==='tag') continue; if(q==='lifestyles'){out.push('라이프스타일 '+esc(ps[++i]));continue}
       if(q==='hits'){const se=ps[i+1]; if(se==='cy'||se==='ly'){out.push(se==='cy'?`${S_} 평균 이상 모델`:`${Y_} 마감 평균 이상 모델`);i++;continue} if(se==='lifestyle'){out.push('라이프스타일 '+esc(ps[i+2]));i+=2;continue}}
       if(q==='cy'){out.push(S_);continue} if(q==='ly'){out.push(Y_+' 마감');continue}
       if(/^\d+$/.test(q)) continue; if(q==='kw'){out.push('네이버 검색어');continue} if(q==='ETC'){out.push('동남아 등');continue}
       if(REG[q]){out.push(REG[q]);continue} if(q==='etc'){out.push('동남아 등');continue} if(q==='plan'){out.push('제안 물량');continue} if(q==='growth'){out.push('시장 성장 가정');continue}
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
   if(y=r.match(/^red\.(season|latest)\.(posts|authors)$/)) return ['RED(샤오훙수)',`RED ${y[1]==='season'?'시즌 창':'시즌 뒤'} 착장 ${y[2]==='posts'?'게시물 수':'계정 수'}`];   // 12/18 RED
   if(y=r.match(/^red\.(season|latest)\.(\w+)\.dist\.(.+)$/)) return ['RED(샤오훙수)',`RED ${y[1]==='season'?'시즌 창':'시즌 뒤'} 착장 게시물 중 ${({design:'디자인',fit:'핏',len:'기장',sleeve:'소매 길이',neck:'넥',pattern:'무늬',color:'컬러',mat:'소재'})[y[2]]||y[2]} <b>${esc(y[3])}</b> 비중(%)`];
   if(y=r.match(/^red\.(season|latest)\.eng_median\.(.+)$/)) return ['RED(샤오훙수)',`RED ${y[1]==='season'?'시즌 창':'시즌 뒤'} <b>${esc(y[2])}</b> 게시물 반응(좋아요·댓글) 가운데값`];
   if(y=r.match(/^sns\.(accounts|season_posts|posts)$/)) return ['인스타그램',({accounts:'분석한 계정 수',season_posts:`인스타 ${IGM} 게시물 수`,posts:'분석한 게시물 수'})[y[1]]];
   if(r==='voc_chn.rows') return ['중국 VOC','VOC 응답 수'];
   if(r==='market.musinsa.goods') return ['무신사','상위 상품 수'];
   if(r==='market.musinsa.weeks'){const pr=(P.musinsa||{}).period||[]; return ['무신사',`랭킹 집계 주 수${pr.length===2?` (${esc(pr[0])} ~ ${esc(pr[1])})`:''}`];}
   if(r==='market.musinsa.mlb_in_ranking') return ['무신사','랭킹 안 MLB 상품 수'];
   if(r==='market.competitors.products') return ['경쟁사 카탈로그','수집 상품 수(개)'];
   if(r==='market.competitors.brands'||r==='market.competitors.n_brands') return ['경쟁사 카탈로그','브랜드 수'];
   if(y=r.match(/^market_items[./](.+)[./](price|qty)$/)){const it=(P.market||{})[y[1]]; return [it&&it.s?esc(it.s):'시장 상품',`${it&&it.n?esc((it.b?brName(it.b)+' ':'')+mName(it)):'상품'} ${y[2]==='price'?'가격(원)':(it?esc(mQL(it)):'주간')+' 판매 수량'}`];}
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
  if(z=r.match(/^internal[./]label_fix[./](\d+)[./](\w+)$/)) return ['RAW 라벨 수정',({raw:'RAW 원래 값',value:'계산에 쓴 값',part_cd:'품번',field:'항목'})[z[2]]||esc(z[2])];
  return ['자료',esc(hp(r))];}
// 근거 숫자 표 값: 1,000 이상은 쉼표, 정수에 붙은 .0은 뗀다(12/9 '186939.0' 표기)
const EVN=t=>{const m=String(t).match(/^(-?)(\d{4,})(?:\.(\d+))?$/); if(!m) return t; const d=(m[3]||'').replace(/0+$/,''); return m[1]+Number(m[2]).toLocaleString('en-US')+(d?'.'+d:'');};
function ev(list,o){ o=o||{}; list=(list||[]).filter(e=>!/eta2_cy$/.test(String(e.ref||''))); if(!list.length) return ''; const rows=list.map(e=>{const [g,w]=e.label&&e.src!=='web'?[esc(e.source||'자료'),esc(e.label)]:evInfo(e);return `<tr><td>${g}</td><td>${w}</td><td>${esc(/^TBA$/i.test(String(e.value))?'미입력':EVN(RV(e.value)))}</td></tr>`}).join('');
  return `<details class="evt" ${o.open?'open':''}><summary>${o.label||'근거 숫자'} ${list.length}개 보기</summary><div class="tw"><table class="evx"><colgroup><col style="width:16%"><col style="width:56%"><col style="width:28%"></colgroup><tr><th style="text-align:left">출처</th><th style="text-align:left">무엇</th><th>값</th></tr>${rows}</table></div></details>`;}
// 근거에 나온 라벨의 판매 숫자 표(자료 묶음에서 그대로)
const RIX=(st,rg,raw)=>{const RCx=P.region_compare||{}, av=rg==='KOR'?RCx.kor_avg:RCx.chn_avg; return st!=null&&av?Math.round(Math.min(+st,100)/av*100)/100:raw};   // 조합 계산표(scale idx)와 같은 반올림
const AXR={}; P.axes.forEach(a=>a.rows.forEach(r=>AXR[a.key+'/'+r.value]=r));
function axisTable(list){ const seen=[]; (list||[]).forEach(e=>{const m=e.src==='pack'&&e.ref.match(/^internal\.axes\.([^/]+)\/(.+)\/[a-z0-9_]+$/); if(m&&m[2]!=='TBA'&&AXR[m[1]+'/'+m[2]]&&!seen.includes(m[1]+'/'+m[2]))seen.push(m[1]+'/'+m[2])});
  if(!seen.length) return ''; const c=v=>v==null?'':(v>=1.1?'p':(v<=0.9?'n':'')), x=v=>v==null?'–':fmt(v);
  const cell=(st,idx)=>st==null&&idx==null?'–':`<b class="${c(idx)}">${st==null?'–':pc1d(st)+'%'}</b>${idx==null?'':`<div class="note">평균의 ${(+idx).toFixed(2)}배</div>`}`;
  const A0=P.avg||{};
  return `<div class="tw"><table class="axt"><tr><th style="text-align:left">라벨</th><th>26F 모델</th><th>26F 판매율<div class="note">전체 평균 ${pc1d(A0.cy_st_avg)}%</div></th><th>25F 같은 주<div class="note">평균 ${pc1d(A0.ly_sw_st_avg)}%</div></th><th>한국 26F<div class="note">한국 평균 ${pc1d(A0.kor_st_avg)}%</div></th><th>중국 26F<div class="note">중국 평균 ${pc1d(A0.chn_st_avg)}%</div></th><th>27F RAW 모델</th></tr>
  ${seen.map(k=>{const r=AXR[k],ax=k.split('/')[0];return `<tr><td style="text-align:left;white-space:nowrap"><span class="lbl">${esc(AXN[ax]||ax)}</span><br><b>${esc(RV(r.value))}</b></td><td>${x(r.cy_n)}</td><td>${cell(r.cy_st,r.cy_idx)}</td><td>${cell(r.ly_sw_st,r.ly_sw_idx)}</td><td>${cell(r.kor_st,RIX(r.kor_st,'KOR',r.kor_idx))}${r.kor_n!=null?`<div class="note">${r.kor_n}개 모델</div>`:''}</td><td>${cell(r.chn_st,RIX(r.chn_st,'CHN',r.chn_idx))}${r.chn_n!=null?`<div class="note">${r.chn_n}개 모델</div>`:''}</td><td>${x(r.ny_n)}</td></tr>`}).join('')}</table></div>
  <div class="note" style="margin-top:4px">'평균의 n배' = 그 라벨의 판매율 ÷ 아이템 평균 판매율. 전체 열은 26F 전체 평균, 한국·중국 열은 그 지역의 26F 평균으로 나눕니다(평균 값은 표 머리에 있음). 숫자 색은 초록 = 평균의 1.10배 이상, 빨강 = 평균의 0.90배 이하입니다.</div>`;}
// 자사 상품 카드 · 설명 카드
const ZH=[['连衣裙','원피스'],['半身裙','스커트'],['牛仔裙','데님 스커트'],['背心','나시'],['衬衫','셔츠'],['羽绒马甲','다운 베스트'],['马甲','베스트'],['女士','여성'],['女装','여성'],['女款','여성'],['女','여성'],['男士','남성'],['男款','남성'],['男','남성'],['情侣','커플'],['儿童','키즈'],['连帽','후드'],['卫衣','스웨트셔츠'],['夹克','재킷'],['外套','아우터'],['棒球服','야구 점퍼'],['棒球','야구'],['羽绒服','다운'],['羽绒','다운'],['马甲','베스트'],['毛衣','스웨터'],['针织衫','니트'],['针织','니트'],['开衫','카디건'],['冲锋衣','바람막이'],['防风','방풍'],['风衣','트렌치'],['皮衣','가죽 재킷'],['麂皮','스웨이드'],['仿毛绒','인조 퍼'],['摇粒绒','플리스'],['双面','양면'],['运动裤','트레이닝 팬츠'],['卫裤','스웨트 팬츠'],['阔腿','와이드'],['直筒','스트레이트'],['短裤','쇼츠'],['长裤','긴바지'],['裤','팬츠'],['半身裙','스커트'],['裙','스커트'],['T恤','티셔츠'],['短袖','반팔'],['长袖','긴팔'],['POLO衫','폴로 셔츠'],['衬衫','셔츠'],['宽松','루즈핏'],['修身','슬림핏'],['休闲','캐주얼'],['运动','스포츠'],['保暖','보온'],['加绒','기모'],['新品','신상'],['秋冬','가을·겨울'],['春夏','봄·여름'],['夏季','여름'],['冬季','겨울']];
function koName(s){s=String(s||''); if(!/[\u4e00-\u9fff]/.test(s)) return null; const hit=[]; ZH.forEach(([z,k])=>{const i=s.indexOf(z); if(i<0||hit.some(h=>h.z.includes(z))) return; hit.push({z,k,i})}); const ks=[]; hit.sort((a,b)=>a.i-b.i).forEach(h=>{if(!ks.includes(h.k)) ks.push(h.k)}); return ks.length?ks.join(' '):'중국 티몰 상품';}
const brName=b=>String(b||'').replace(/\s*[\/｜|]\s*[^\/｜|]*[\u4e00-\u9fff][^\/｜|]*$/,'');
const mName=m=>{const k=koName(m.n); return k?`${k} (원문 ${String(m.n).slice(0,12)}…)`:String(m.n||'')};
function mQL(m){ return m.ql?String(m.ql).replace(/\s*합계$/,''):(m.s==='중국 티몰'?((P.cn_meta||{}).html_label||'중국팀 주간 리포트 최근 4주'):'주간');}   /* 12/16: qty_label 이 있는 상품만 丰潮 API 기간, 없는 티몰 상품은 중국팀 주간 리포트(HTML)의 최근 4주 값 */
function mPR(m){ return m.s==='중국 티몰'&&m.pc?`${Math.round(m.pc).toLocaleString()}위안`:`${Math.round(m.p).toLocaleString()}원`; }
function mcard(id){const m=(P.market||{})[id]; if(!m?.i) return ''; return `<a class="mc" href="${esc(m.u||'#')}" target="_blank" rel="noopener" title="${esc(m.b||'')} ${esc(m.n||'')}"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(m.i||'')}" alt="" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'noimg',textContent:'사진 없음 · 눌러서 원래 페이지'}))"><div class="t"><span class="sb ${esc(String(m.s).split(' ')[0])}">${esc(m.s==='브랜드'?'브랜드 카탈로그':m.s)}</span><div class="b">${esc(brName(m.b))}</div><div class="n">${esc(mName(m))}</div>${m.p?`<div class="p">${mPR(m)}${m.ps==='est'?'(정가 추정)':''}${m.q!=null&&m.q!==''?` · ${esc(mQL(m))} ${Math.round(m.q).toLocaleString()}pcs`:''}${m.q1!=null?` · ${esc(m.q1l||'최신 1주')} ${Math.round(m.q1).toLocaleString()}pcs`:''}</div>`:''}${m.qb?`<div class="b qb">같은 모델 링크 ${Object.keys(m.qb).length}개 합산: ${Object.entries(m.qb).map(([k,v])=>esc(k)+' '+Number(v).toLocaleString()).join(' + ')}</div>`:''}${(m.t||[]).length?`<div class="b">${esc(m.t.join(' · '))}</div>`:''}</div></a>`;}
function mcards(ids,head){ids=(ids||[]).filter(i=>(P.market||{})[i]); if(!ids.length) return ''; return `${head?`<div class="mch">${head}</div>`:''}<div class="mcs">${ids.map(mcard).join('')}</div>`;}
function traceHtml(tr){return (tr||[]).length?`<div class="mch">이 결정의 근거 — 앞의 분석 어디에서 나왔나</div><div class="trc">${tr.map(t=>`<span><b>${esc(String(t.from||'').replace(/AI 판단 I(\d+)/,(m0,k)=>{const x=(A.insights||[]).find(z=>z.id==='I'+k); return `부록 AI 판단 ${k}${x&&x.title?`(${String(x.title)})`:''}`}).replace(/\(I\d+\s*·\s*/g,'('))}</b> · ${esc(t.note||'')}</span>`).join('')}</div>`:'';}
let LAZY=true;
function pcard(c){const s=P.styles[c]; if(!s?.img) return ''; const A0=P.avg||{}, f1=v=>ISACC&&typeof v==='number'&&Math.abs(v)<1000?v.toFixed(1):fmt(v), k=(v,a)=>v==null||!a?'':(v>=a*1.1?'p':(v<=a*0.9?'n':''));
  return `<button type="button" class="pc" data-pc="${esc(c)}"><img loading="${LAZY?'lazy':'eager'}" referrerpolicy="no-referrer" src="${esc(s.img||'')}" alt="" onerror="this.style.visibility='hidden'"><div class="n">${esc(s.nm||c)}</div><div class="c">${esc(c)}${s.tp?` · ${fmt(s.tp)}원`:''}</div>
  ${s.ny?`<div class="q">27F 기획 품번${s.sim&&!s.simx?` · 닮은 품번 ${esc(s.sim)}`:''}</div>`:`<div class="r3"><div>전체<b class="${k(s.st,A0.cy_st_avg)}">${f1(s.st)}%</b></div><div>한국<b class="${k(s.kst,A0.kor_st_avg)}">${s.kst==null?'–':f1(s.kst)+'%'}</b></div><div>중국<b class="${k(s.cst,A0.chn_st_avg)}">${s.cst==null?'–':f1(s.cst)+'%'}</b></div></div><div class="q">판매 ${fmt(s.sale)}pcs · 입고 ${fmt(s.stor)}pcs</div>`}</button>`;}
function pcards(codes,head){codes=(codes||[]).filter(c=>P.styles[c]); if(!codes.length) return ''; return `${head?`<div class="pcs-h">${head}</div>`:''}<div class="pcs">${codes.map(pcard).join('')}</div>`;}
function modelAssignments(plan){
 const rows=plan&&plan.rows;
 if(!rows||!rows.length) return '';
 return `<details class="evt"><summary>제안 모델별 지역 배정 ${rows.length}개 보기</summary>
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
// 닮은 품번: 디자인을 가르는 라벨(넥·핏·기장·그래픽·조직)에 무게, 공통 라벨(성별·시즌·중량 등)은 가볍게 + 상품명 디자인 키워드(동의어 묶음)
const NW={NECK_TYPE:3,FIT_INFO1:2,LENGTH_NM:2,GRAPHIC:2,WEAVE:2,SLOT2_NM:1,LIFESTYLE2_NM:1,TYPE:2,DOWN_NM:2,FILL_WEIGHT:1};
const NKW=[['오프숄더','원숄더','컷아웃','숄더리스'],['스파클링','글리터','스팽글','펄','반짝','큐빅','라인스톤'],['크롭','세미크롭'],['바시티'],['레이스'],['플라워','꽃'],['리본'],['후드','후디'],['집업','지퍼'],['하프넥','하프집업'],['스트라이프'],['체크'],['데님'],['니트'],['카라','칼라','폴로'],['나시','슬리브리스'],['패딩','퍼퍼'],['플리스','후리스'],['벨벳','벨루어'],['레터링'],['모노그램'],['빈티지','워싱','피그먼트']];
// 상품명 키워드가 라벨 값을 말해 주는 경우(RAW 라벨이 다르게 들어가 있어도 이 값으로 비교)
const NKL={'오프숄더':{NECK_TYPE:'Off Shoulder'},'크롭':{LENGTH_NM:['Crop','Semi Crop']},'후드':{NECK_TYPE:'Hood'}};
function nkw(nm){nm=String(nm||'');return NKW.filter(g=>g.some(w=>nm.includes(w))).map(g=>g[0]);}
function nearest(c){const a=P.ny_labels[c]||{}; const keys=Object.keys(a).filter(k=>a[k]&&a[k]!=='TBA'&&AXN[k]); if(!keys.length) return [];
  const ka=nkw((P.styles[c]||{}).nm), ga=a.gender;
  return Object.entries(P.cy_labels).filter(([cc,b])=>P.styles[cc]&&b&&!(ga&&b.gender&&ga!==b.gender&&ga!=='UNISEX'&&b.gender!=='UNISEX')).map(([cc,b])=>{
    const fx={}; ka.forEach(w=>Object.entries(NKL[w]||{}).forEach(([k,v])=>fx[k]=[].concat(v)));
    const hit=keys.filter(k=>fx[k]?fx[k].includes(b[k]):b[k]===a[k]).concat(Object.keys(fx).filter(k=>!keys.includes(k)&&fx[k].includes(b[k]))), kw=nkw(P.styles[cc].nm).filter(w=>ka.includes(w));
    const sc=hit.reduce((t,k)=>t+(NW[k]||0.5),0)+kw.length*5; return {c:cc,n:hit.length,hit,kw,sc}})
   .filter(x=>x.n>0).sort((x,y)=>y.sc-x.sc||(P.styles[y.c].sale||0)-(P.styles[x.c].sale||0)).slice(0,3).map(x=>({...x,of:keys.length}));}
function openPC(c){const s=P.styles[c]; if(!s) return; const A0=P.avg||{}, lb=P.cy_labels[c]||P.ny_labels[c]||{}, card=P.cards[c];
  const LBN={RA:'터치감(Ra) — Lv1~2 매끈 · Lv4+ 요철',WEAVE:'조직',DENIER_YARN:'원사 굵기',SLOT1_NM:'시즌',SLOT2_NM:'원단',GRAPHIC:'그래픽',LIFESTYLE2_NM:'라이프스타일 2',FUNCTION:'기능',GU:'구김',sub_sesn:'세부 시즌',gender:'성별',lifestyle:'라이프스타일'};
  const rows=Object.entries(lb).filter(([k,v])=>v&&v!=='TBA'&&v!=='X'&&(AXN[k]||LBN[k])).map(([k,v])=>`<tr><td style="text-align:left;color:var(--ink2)">${esc(AXN[k]||LBN[k])}</td><td style="text-align:left"><b>${esc(v)}</b></td></tr>`).join('');
  const used=whereUsed(c); const sim=s.ny&&s.sim&&!s.simx&&P.styles[s.sim]?s.sim:null, simi=s.simx?null:s.simi;
  const aw=AIWHY[c]; const awh=aw?`<div style="background:${aw.k==='빼기'?'#ffe9e6':'#fff4e0'};border-radius:14px;padding:12px 14px;margin-bottom:14px"><b style="color:${aw.k==='빼기'?'#b42318':'#8a4b00'}">AI 판단 · ${aw.k==='빼기'?(NEWPLAN?(((P.meta||{}).seasons||{}).plan||'')+' 구성에서 제외하는 이유':'27F에서 빼는 이유'):'사양을 이렇게 바꾼다'}</b><div style="margin-top:6px;font-size:15px;line-height:1.55">${esc(aw.t)}</div><div class="note" style="margin-top:4px">변화표 단계: ${esc(aw.step)}</div></div>`:'';
  $('#mdlIn').innerHTML=awh+`<div class="top">${(s.img||card?.img)?`<img referrerpolicy="no-referrer" src="${esc(s.img||(card&&card.img)||'')}" alt="" onerror="this.style.visibility='hidden'">`:''}<div><div class="note">${s.ny?'27F 기획 품번(RAW)':'26F 판매 품번'} · ${esc(c)}</div><h3 style="margin:4px 0 10px;font-size:20px">${esc(s.nm||c)}</h3>
   ${s.ny?`<p>정가 ${s.tp?fmt(s.tp)+'원':'미입력'} · 발주 한국 ${fmt(s.ok)} · 중국 ${fmt(s.oc)}<br>${sim?`닮은 26F 품번 <a href="#" data-pc="${esc(sim)}">${esc(sim)} ${esc(P.styles[sim].nm||'')} — 판매율 ${pc1d(P.styles[sim].st)}% · 누르면 스타일 카드</a>`:(simi?`RAW 유사 스타일 ${esc(simi.part_cd)} ${esc(simi.prdt_nm||'')} (${esc(simi.sesn||'')}) — 판매율 ${pc1d(simi.st)}% · 판매 ${fmt(simi.sale)}pcs`:(s.simx?`RAW 유사 스타일 라벨 조합의 ${esc(s.sim)}${P.styles[s.sim]?' '+esc(P.styles[s.sim].nm||''):''}은 라이프스타일·핏이 달라 참고(라벨 다름)로만 둡니다. 라벨이 가장 많이 겹치는 26F 품번을 아래에 보여 줍니다.`:'RAW의 유사 스타일 라벨 조합이 비어 있어, 라벨이 가장 많이 겹치는 26F 품번을 아래에 보여 줍니다.'))}</p>`
   :`<div class="nums"><div><div class="l">전체 판매율</div><div class="v">${pc1d(s.st)}%</div><div class="c">${esc((P.meta||{}).display_name||((P.meta||{}).item_name||'').split(' (')[0]||'아이템')} 전체 평균 ${pc1d(A0.cy_st_avg)}%</div></div><div><div class="l">한국 판매율</div><div class="v">${s.kst==null?'–':pc1d(s.kst)+'%'}</div><div class="c">한국 평균 ${pc1d(A0.kor_st_avg)}%</div></div><div><div class="l">중국 판매율</div><div class="v">${s.cst==null?'–':pc1d(s.cst)+'%'}</div><div class="c">중국 평균 ${pc1d(A0.chn_st_avg)}%</div></div></div>`}
   ${used.length?`<p class="note">이 상품이 나온 곳: ${used.join(' · ')}</p>`:''}</div></div>
   ${s.ny&&!sim&&!simi?(()=>{const nn=nearest(c);return nn.length?`<h4 style="margin:14px 0 6px">라벨이 가장 닮은 26F 품번 <span class="note" style="font-weight:400">(자동 비교 — 넥·핏·기장·그래픽·조직과 상품명 디자인 키워드를 무겁게 봄, 담당자 확인 필요)</span></h4><div class="tw"><table><tr><th style="text-align:left">26F 품번</th><th>겹치는 라벨</th><th>전체 판매율</th><th>한국</th><th>중국</th><th>판매</th></tr>${nn.map(x=>{const y=P.styles[x.c];return `<tr><td style="text-align:left"><a href="#" data-pc="${esc(x.c)}">${esc(y.nm||x.c)} ${esc(x.c)}</a></td><td>${x.n}/${x.of}<div class="note">${x.kw.length?'상품명 '+x.kw.map(esc).join('·')+' · ':''}${x.hit.slice().sort((p,q)=>(NW[q]||0.5)-(NW[p]||0.5)).map(k=>esc(AXN[k])).slice(0,5).join('·')}</div></td><td><b>${pc1d(y.st)}%</b></td><td>${y.kst==null?'–':pc1d(y.kst)+'%'}</td><td>${y.cst==null?'–':pc1d(y.cst)+'%'}</td><td>${fmt(y.sale)}pcs</td></tr>`}).join('')}</table></div>`:''})():''}
   <div id="scBox">${card?scHtml(c):(s.ny?'':`<p class="note">스타일 카드 자료 없음 — 판매 ${fmt(s.sale)}pcs · 입고 ${fmt(s.stor)}pcs · 최근 한 주 ${fmt(s.wk)}pcs</p>`)}</div>
   ${rows?`<h4 style="margin:16px 0 6px">라벨</h4><div class="tw"><table>${rows}</table></div>`:''}`;
  $('#mdl').classList.add('on');}
document.addEventListener('click',e=>{const n=e.target.closest('[data-new]'); if(!n) return; const x=(window.__NEW||[])[+n.dataset.new]; if(!x) return;
  $('#mdlIn').innerHTML=`<div style="background:#e3f2ff;border-radius:14px;padding:12px 14px;margin-bottom:14px"><b style="color:#0058b0">AI 판단 · 27F RAW에 새로 들어간 모델</b><div style="margin-top:6px;font-size:15px;line-height:1.55">${esc(x.why||'—')}</div></div>
   <h3 style="margin:0 0 6px">${esc(x.nm)}</h3><div class="note">닮은 MLB 품번 ${esc(x.like||'—')} · 바뀌는 라벨 ${esc(Object.entries(x.lb||{}).filter(([k,v])=>AXN[k]&&v&&v!=='TBA').slice(0,6).map(([k,v])=>AXN[k]+' '+v).join(' · '))}</div>
   ${mcards(x.refs,'이 모델과 비교한 시장 상품 · 누르면 원래 페이지')}${x.like?`<div style="margin-top:10px">${pcards([x.like],'출발점이 되는 MLB 품번')}</div>`:''}`;
  $('#mdl').classList.add('on');});
document.addEventListener('click',e=>{const r=e.target.closest('[data-screg]'); if(r){PCREG=r.dataset.screg; $('#scBox').innerHTML=scHtml(r.dataset.sccode);}});
document.addEventListener('click',e=>{const b=e.target.closest('[data-pc]'); if(b){e.preventDefault();openPC(b.dataset.pc);return} if(e.target.id==='mdl'||e.target.closest('#mdl .x'))$('#mdl').classList.remove('on')});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#mdl').classList.remove('on')});
function fig(c){const s=P.styles[c]||{};if(!s.img) return '';return `<figure data-pc="${esc(c)}" title="${esc(c)} ${esc(s.nm)} · 누르면 스타일 카드"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(s.img||'')}" alt="" onerror="this.style.visibility='hidden'"><figcaption><span>${esc(s.nm||c)}${s.st!=null?` · ${pc1d(s.st)}%`:''}</span><i>${esc(c)}</i></figcaption></figure>`}
function thumbs(codes,o){ o=o||{}; if(!codes||!codes.length) return ''; const mx=o.max||12, a=codes.slice(0,mx), b=codes.slice(mx);
  return `<div class="thumbs ${o.lg?'lg':''}">${a.map(fig).join('')}${b.length?`<details><summary>+ ${b.length}개 더 보기</summary><div class="thumbs ${o.lg?'lg':''}">${b.map(fig).join('')}</div></details>`:''}</div>`;}
// 제안별 실제 변화(모델 수 변화표 기준)
const PL=Object.fromEntries((A.next_plan||[]).map(p=>[p.id,p])), B=A.bridge||{start:0,end:0,steps:[]}, REAL={};
(B.steps||[]).forEach(s=>{const r=REAL[s.plan_id]=REAL[s.plan_id]||{out:[],inn:0,adds:[],spec:[]}; (s.remove||[]).forEach(c=>r.out.push(c)); if(s.delta>0){r.inn+=s.delta;r.adds.push(s)} if(!s.delta)r.spec.push(s);});
function chg(id){const r=REAL[id]; if(!r||(!r.out.length&&!r.inn)) return `<span class="chg">${(PL[id]&&PL[id].models_now!=null&&PL[id].models_reco!=null&&+PL[id].models_now!==+PL[id].models_reco)?'이 카드에서 제외·신규 추가하는 모델 없음':'모델 수 그대로'}${r&&r.spec.length?' · '+r.spec.map(x=>esc(String(x.label||'').replace(/\(수 변동 없음\)/,''))).join(' · '):''}</span>`;
  return `<span class="chg">${r.out.length?`<span class="o">제외 ${r.out.length}개</span>`:''}${r.inn?`<span class="i">신규 추가 ${r.inn}개</span>`:''}</span>`;}
const pname=p=>esc(p.name||p.target);
// HERO
$('#kpis').innerHTML=(A.kpis||[]).map(k=>`<div class="kpi ${k.tone||''}" title="${esc((k.evidence||[]).map(e=>e.ref+' = '+e.value).join('\n'))}"><div class="l">${esc(k.label)}</div><div class="v">${esc(k.value)}</div><div class="s">${esc(k.sub||'')}</div></div>`).join('');
if(A.verdict){$('#vd').innerHTML=`<div><b>근거</b><span>${esc(A.verdict.because)}</span></div><div class="w"><b>주의</b><span>${esc(A.verdict.watch)}</span></div>`}
// SUMMARY
$('#sum').innerHTML=`<ol class="sum2">${(A.summary||[]).map(s=>`<li><div>${esc(s.text)} <span class="chip st-${esc(s.strength)}">근거 ${(s.evidence||[]).length}건</span>${axisTable(s.evidence)?`<div style="margin-top:8px">${axisTable(s.evidence)}</div>`:''}${ev(s.evidence)}</div></li>`).join('')}</ol>`;
// DECISIONS
const KEY='catai-'+A.item+'-'+A.as_of; let picks={}; try{picks=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){picks={}}
// 12/8 R44(사용자 지시): 선택 조합 검증 — P.decx = 서버가 모든 선택지 조합을 기존 계산식으로 다시 계산한 결과(모델 수·물량·충돌 이유)
const DX=P.decx||(P.ledger?{combos:{}}:null), DD=A.decisions||[], DI=id=>DD.findIndex(z=>z.id===id), DN=id=>'결정 '+(DI(id)+1);
let decNote=[], decMsg={};

// 12/8 기준 기록(ledger, agent/LEDGER_STANDARD.md): P.ledger 가 있으면 선택 결과(품번·모델 수·제외·할 일·확인 항목)를 기록과 품번 연산으로 계산한다.
// 규칙은 scripts/ledger.py evaluate·resolve_picks·prop_state·actions_for 와 같다(review/ledger_test.py 가 대조).
const LG=P.ledger||null, LGD=LG?Object.fromEntries(LG.decisions.map(d=>[d.id,d])):{};
const lgDn=id=>'결정 '+(LG.decisions.findIndex(d=>d.id===id)+1), lgNm=m=>(LG.names||{})[m]||m, LRN={KOR:'한국',CHN:'중국',SEA:'동남아 등'}, LSC={total:'전체',KOR:'한국',CHN:'중국'};
const lgRd=v=>!v?'빼기':(v.includes('*')?'넣기':'넣기('+v.map(r=>LRN[r]||r).join('·')+')');
function lgScN(s){ if(LSC[s]) return LSC[s]; const [b,reg]=s.split('@'); const t=b.includes(':')?b.split(':')[1].replace('|',' × '):b; return (reg?(LSC[reg]||reg)+' ':'')+t; }
function lgIn(m,s){ const A=(LG.attrs||{})[m]||{}, b=s.split('@')[0]; if(['total','KOR','CHN'].includes(b)) return true; if(b.startsWith('LS:')) return A.ls===b.slice(3); if(b.startsWith('CELL:')) return `${A.ls}|${A.cell}`===b.slice(5); return false; }
function lgCount(st,s){ const reg=(s==='KOR'||s==='CHN')?s:(s.split('@')[1]||null); let sel=Object.keys(st).filter(m=>st[m]&&lgIn(m,s)); if(reg){ if(sel.some(m=>st[m].includes('*'))) return null; sel=sel.filter(m=>st[m].includes(reg)); } return sel.length; }
function lgEval(asg){ const st={}, own={}, viol=[]; let co=false; Object.entries(LG.models).forEach(([m,r])=>st[m]=r&&r.length?r.slice().sort():null);
  const setm=(m,v,did,lab)=>{ v=v&&v.length?v.slice().sort():null; const cur=st[m]===undefined?null:st[m];
    if(own[m]&&own[m][0]!==did&&JSON.stringify(cur)!==JSON.stringify(v)){ viol.push({ds:[own[m][0],did],msg:`${lgNm(m)}을 ${lgDn(own[m][0])} '${own[m][1]}'은 ${lgRd(cur)}, ${lgDn(did)} '${lab}'은 ${lgRd(v)}로 둡니다`}); return; }
    st[m]=v; own[m]=[did,lab]; };
  LG.order.forEach(did=>{ const lab=asg[did]; if(!lab) return; const ops=((LGD[did].options.find(x=>x.label===lab)||{}).ops)||{}; if(ops.cells_only) co=true; (ops.remove||[]).forEach(m=>setm(m,null,did,lab)); Object.entries(ops.set||{}).forEach(([m,r])=>setm(m,r,did,lab)); });
  const n={total:lgCount(st,'total'),KOR:lgCount(st,'KOR'),CHN:lgCount(st,'CHN')};
  LG.order.forEach(did=>{ const lab=asg[did]; if(!lab||did===LG.first||LGD[did].start||co) return; const o=LGD[did].options.find(x=>x.label===lab)||{}; if(o.count==null) return; const sc=LGD[did].scope||'total', got=lgCount(st,sc); if(got==null||got===o.count) return;
    const others=[...new Set(Object.keys(own).filter(m=>own[m][0]!==did&&lgIn(m,sc)).map(m=>own[m][0]))].sort((a,b)=>LG.order.indexOf(a)-LG.order.indexOf(b));
    if(others.length) viol.push({ds:[did,...others],msg:`${lgDn(did)} '${lab}'은 ${lgScN(sc)} ${o.count}개인데, 이 조합이면 ${got}개입니다`}); });
  return {state:st,own,viol,n,cells_only:co}; }
function lgResolve(pk){ const eff={}, status={}, why={}; Object.keys(pk).forEach(k=>{ if(pk[k]) eff[k]=pk[k]; });
  LG.order.forEach(did=>{ if(pk[did]){ status[did]='pick'; return; } const d=LGD[did], c=[d.recommend,...d.options.map(o=>o.label).filter(l=>l!==d.recommend)];
    for(const x of c){ const vs=lgEval(Object.assign({},eff,{[did]:x})).viol.filter(v=>v.ds.includes(did)); if(!vs.length){ eff[did]=x; status[did]=x===d.recommend?'rec':'locked'; return; } if(!why[did]) why[did]=vs[0]; }
    eff[did]=null; status[did]='void'; }); return {eff,status,why}; }
function lgProp(Pp,ev,eff){ for(const [did,labs] of Object.entries(Pp.requires||{})) if(!labs.includes(eff[did])) return [false, eff[did]?`${lgDn(did)} '${eff[did]}'`:`${lgDn(did)} 적용 안 됨`];
  const w=Pp.when||'present';
  for(const m of (Pp.models||[])){ const v=ev.state[m]; const bad=(w==='absent'&&v)||(w==='present'&&!v)||(typeof w==='object'&&JSON.stringify(v||[])!==JSON.stringify((w.regions||[]).slice().sort()));
    if(bad){ const o=ev.own[m]; return [false, o?`${lgDn(o[0])} '${o[1]}'`:'지금 선택']; } } return [true,'']; }
function lgNow(){ const R=lgResolve(picks), ev=lgEval(Object.fromEntries(Object.entries(R.eff).filter(([k,v])=>v))), act={}, why={};
  LG.proposals.forEach(p=>{ const [ok,w]=lgProp(p,ev,R.eff); act[p.id]=ok; why[p.id]=w; });
  const acts=[], seen=new Set(); (LG.actions||[]).forEach(a=>{ if(R.status[a.dec]==='void') return; const fol=!!a.follow&&R.eff[a.dec]!==a.option; if(R.eff[a.dec]!==a.option&&!a.follow) return; let what=a.what;
    if(a.items){ const its=a.items.filter(x=>(!x.prop||act[x.prop])&&!(fol&&!x.prop)&&!seen.has(x.text)).map(x=>x.text); its.forEach(x=>seen.add(x)); let gs=''; (a.groups||[]).forEach(g=>{ const gi=g.items.filter(x=>!x.prop||act[x.prop]).map(x=>x.text); if(gi.length) gs+=(g.lead||'')+gi.join(g.join||'·')+(g.tail||''); });
      if(!its.length&&!gs) return; what=(a.lead||'')+its.join(a.join||', ')+gs+(a.tail||''); }
    else if((a.props||[]).length&&!a.props.some(p=>act[p])) return;
    acts.push({dec:a.dec,when:a.when||'',who:a.who||'',what,follow:fol}); });
  return {R,ev,act,why,acts}; }
function lgVol(eff,ev){ if(!DX||!DX.combos) return null; const c=DX.combos[DD.map(d=>Math.max(0,(d.options||[]).indexOf(eff[d.id]||d.recommend))).join('|')]; return c&&c.n&&c.n.total===ev.n.total?c.vol:null; }
function lgComp(N){ const st=N.ev.state, plan=LG.models, out=[], back=[], reg=[];
  Object.keys(plan).forEach(m=>{ if(!st[m]) out.push(m); else if(JSON.stringify(st[m])!==JSON.stringify((plan[m]||[]).slice().sort())&&!(plan[m]||[]).includes('*')) reg.push(m); });
  Object.keys(st).forEach(m=>{ if(st[m]&&!(m in plan)) back.push(m); });
  return {out,back,reg,txt:`${LG.seasons.raw} RAW ${LG.raw_start}개 → ${N.ev.n.total}개${N.ev.n.KOR!=null?`(한국 ${N.ev.n.KOR} · 중국 ${N.ev.n.CHN})`:''}`+(out.length?` · 제안 구성에서 더 제외하는 것: ${out.map(lgNm).join(', ')}`:'')+(back.length?` · 다시 넣는 것: ${back.map(lgNm).join(', ')}`:'')+(reg.length?` · 지역 바뀜: ${reg.map(m=>lgNm(m)+' '+lgRd(st[m]).replace('넣기','')).join(', ')}`:'')}; }
if(LG){ const dx0=DX||{combos:{}}; dx0.first=LG.first; dx0.dep=LG.dep; if(!DX) window.__dx0=dx0; }
const savePicks=()=>{try{localStorage.setItem(KEY,JSON.stringify(picks))}catch(e){}};
function comboOf(pk){ if(!DX) return null; return DX.combos[DD.map(d=>Math.max(0,(d.options||[]).indexOf(pk[d.id]||d.recommend))).join('|')]||null; }
function violsOf(pk){ if(LG) return lgEval(Object.fromEntries(Object.entries(pk).filter(([k,v])=>v))).viol; const c=comboOf(pk); if(!c) return []; const S=new Set(Object.keys(pk).filter(k=>pk[k])); return (c.viol||[]).filter(v=>v.ds.every(x=>S.has(x))); }
const tryPick=(d,o,pk)=>violsOf(Object.assign({},pk,{[d.id]:o}));
const needFirst=d=>!!(DX&&DX.first&&d.id!==DX.first&&!picks[DX.first]&&(DX.dep||[]).includes(d.id));
function lockOf(d){ if(LG){ if(picks[d.id]) return null; const R=lgResolve(picks), st=R.status[d.id]; if(st!=='locked'&&st!=='void') return null; const w=R.why[d.id]||{ds:[d.id],msg:''}; return [{ds:w.ds, msg: st==='void'?`${w.msg} — 지금 선택에서는 이 결정을 적용하지 않습니다`:`${w.msg} — '${R.eff[d.id]}'로 정해집니다`}]; } const pk=Object.assign({},picks); delete pk[d.id]; if(!Object.keys(pk).some(k=>pk[k])) return null; const all=(d.options||[]).map(o=>tryPick(d,o,pk)); return all.every(v=>v.length)?all[0]:null; }
function altsFor(d,o,vs){ const out=[]; const others=[...new Set(vs.flatMap(v=>v.ds))].filter(x=>x!==d.id);
  others.forEach(id=>{const k=DD[DI(id)]; (k.options||[]).forEach(o2=>{ if(o2===picks[id]) return; const pk=Object.assign({},picks,{[id]:o2}); if(!tryPick(d,o,pk).length) out.push(`${DN(id)}을 '${o2}'로 바꾸기`);});});
  (d.options||[]).forEach(o2=>{ if(o2!==o&&!tryPick(d,o2,picks).length) out.push(`이 결정에서 '${o2}' 고르기`);}); return out; }
(function restore(){ const S=Object.assign({},picks); picks={};   // 복원: 저장된 선택도 같은 규칙으로 다시 검사(전체 구성 먼저 → 결정 순서대로)
  const order=DD.slice().sort((a,b)=>(DX&&a.id===DX.first?-1:0)-(DX&&b.id===DX.first?-1:0));
  order.forEach(d=>{const o=S[d.id]; if(!o) return; if(!(d.options||[]).includes(o)){decNote.push(`${DN(d.id)}의 저장된 선택 '${o}'은 지금 선택지에 없어 미선택으로 돌렸습니다.`); return;}
   if(needFirst(d)){decNote.push(`${DN(d.id)}의 저장된 선택 '${o}'은 ${DN(DX.first)}(전체 구성)이 비어 있어 미선택으로 돌렸습니다.`); return;}
   const v=tryPick(d,o,picks); if(v.length){decNote.push(`${DN(d.id)}의 저장된 선택 '${o}'은 함께 고른 안과 맞지 않아 미선택으로 돌렸습니다 — ${v[0].msg}.`); return;} picks[d.id]=o;});
  savePicks(); })();
const n0=v=>v==null?'–':Math.round(v).toLocaleString();
function relRow(id){const p=PL[id]; if(!p) return ''; const r=REAL[id]||{out:[],adds:[],spec:[]};
  return `<details class="rel"><summary><span class="chip a-${esc(p.action)}">${esc(({확대:"모델 수 늘림",축소:"모델 수 줄임",점검:"사양 변경 · 확인",신규:"신규 추가"})[p.action]||p.action)}</span> ${pname(p)} ${chg(id)}</summary><div class="in2"><div>${esc(p.plain||p.why)}</div>
  ${r.out.length?`<div class="lbl" style="margin:8px 0 4px">제외하는 모델</div>${thumbs(r.out,{max:8})}`:''}${r.adds.map(s=>`<div class="addbox" style="margin-top:8px"><b>신규 추가 ${s.delta}개</b> — ${esc(String(s.add_note||s.label||'').replace(/^신규 추가\s*\d+개\s*[—–-]\s*/,''))}</div>`).join('')}
  <div style="margin-top:8px"><a href="#${esc(id)}">이 제안 자세히 보기 →</a></div></div></details>`;}
function decVol(d,o){ if(LG){ const pk=Object.assign({},picks,{[d.id]:o}); if(violsOf(pk).length) return {e:null,n:null,k:'ledger'}; const R=lgResolve(pk), ev=lgEval(Object.fromEntries(Object.entries(R.eff).filter(([k,v])=>v))); return {e:lgVol(R.eff,ev), n:ev.n, k:'ledger'}; } const pk=Object.assign({},picks,{[d.id]:o}), c=comboOf(pk);
  if(c) return {e:violsOf(pk).length?null:c.vol, n:violsOf(pk).length?null:c.n, k:'combo'};
  const DXv=((P.alloc||{}).dec||{})[d.id]||{}, r=((P.alloc||{}).life||{})._plan, od=(d.options_detail||[]).find(z=>z.label===o)||{};
  if(DXv[o]) return {e:DXv[o],k:'calc'}; if(!(od.cells||[]).length&&o===d.recommend&&r) return {e:r,k:'plan'}; return {e:null,k:'none'};}
function decRows(d){const r=((P.alloc||{}).life||{})._plan, cur=picks[d.id], OD=d.options_detail||[], lk=needFirst(d);
  const dd=(a,b,o)=>a==null||b==null?'':(Math.round(a-b)===0?'맨 위 계획과 같은 물량':`맨 위 계획 대비 <b class="${a>b?'up':'dn'}">${(a-b>0?'+':'')}${Math.round(a-b).toLocaleString()}pcs</b>`);
  return `<div class="dopth"><span></span><span>선택지</span><span>${esc(((P.meta||{}).seasons||{}).plan||'')} 모델 · 물량(고른 안과 함께 계산)</span><span>이 안을 고르면 바뀌는 것</span></div><div class="doptl">${(()=>{const NS=(d.options||[]).map(o=>{const v=decVol(d,o).n; return v?v.total:null}); decRows._same=NS.length>1&&NS.every(v=>v===NS[0]); return ''})()}${(d.options||[]).map(o=>{const od=OD.find(z=>z.label===o)||{}, vs=lk?[]:tryPick(d,o,picks), dv=decVol(d,o), e=dv.e, mL=String(o).match(/^\s*(\d+)개/), mE=String(od.effect||'').match(/모델[^.]{0,14}?(\d+)개에서 (\d+)개로|모델(?: 수)?(?:를|은|는)? ?(\d+)개(?:를|로| 유지)/), nE=mE?+(mE[2]||mE[3]):null, nn=(dv.n&&!decRows._same&&!(mL&&+mL[1]!==dv.n.total)&&!(nE!=null&&nE!==dv.n.total))?dv.n:null;   /* 12/16: 선택지별 모델 수가 계산되지 않는 결정(모든 선택지가 같은 수) · 선택지 이름·설명과 다른 수는 표시하지 않음 */
    return `<button class="dopt ${o===d.recommend?'rec':''} ${o===cur?'on':''} ${vs.length||lk?'dx':''}" data-d="${esc(d.id)}" data-o="${esc(o)}"><span class="rd"></span>
    <span class="ol">${esc(o)}${o===d.recommend?'<span class="chip">AI 제안</span>':''}${o===cur?'<span class="chip on">선택함</span>':''}</span>
    <span class="oq">${vs.length?'<span class="note">고를 수 없음 — 아래 이유</span>':(nn?`<span class="note">모델 ${nn.total}개${nn.KOR!=null?` (한국 ${nn.KOR} · 중국 ${nn.CHN})`:''}</span>`:'')}${!vs.length&&e?`<b>${n0(e.total)}pcs</b><span class="note">${dd(e.total,r&&r.total,o)}</span><span class="note">한국 ${n0(e.KOR)} · 중국 ${n0(e.CHN)}</span>`:(!vs.length?'<span class="note">이 조합의 물량은 계산식으로 계산되지 않아 적지 않습니다(안별 물량을 더하지 않음)</span>':'')}</span>
    <span class="oe">${esc(od.effect||'')}${vs.length?`<span class="dxw">${esc(vs[0].msg)}</span>`:''}</span></button>`}).join('')}</div>`;}
function decAct(d){const cur=picks[d.id]||d.recommend; let od=(d.options_detail||[]).find(z=>z.label===cur)||{}; if(LG){ const N=lgNow(); if(N.R.status[d.id]==='void') return ''; od={actions:N.acts.filter(a=>a.dec===d.id)}; } if(!(od.actions||[]).length) return '';
  return `<div class="dact"><div class="lbl">${picks[d.id]?'고른 안':'미선택 — AI 제안'}(${esc(cur)})의 할 일</div><table class="kct"><tr><th>언제</th><th>누가</th><th>무엇을</th></tr>${od.actions.map(a=>`<tr><td>${esc(a.when||'')}</td><td>${esc(a.who||'')}</td><td>${esc(a.what||'')}</td></tr>`).join('')}</table></div>`;}
function decState(d){ if(picks[d.id]) return ['on','선택함: '+picks[d.id]]; const lk=lockOf(d); if(lk) return ['lk','다른 결정에 따라 정해짐']; if(needFirst(d)) return ['wait',`${DN(DX.first)}(전체 구성)을 먼저 고르세요`]; return ['no','미선택 — AI 제안: '+d.recommend]; }
// 확인 후 확정할 것: 첫 화면 핵심 판단(state=확인 후 확정) + Product 카드 시험 제안(card.confirm)
// 12/8 사용자: 확인 후 확정 · 담당자는 지금 선택 조합 기준 — 고른 안(미선택·잠김은 AI 권고안)의 options_detail.drop(빼는 품번·상품명)은 목록에서 뺀다
function effOpt(d){ return picks[d.id]||d.recommend; }
function droppedBy(){ const M={}; DD.forEach((d,i)=>{const od=(d.options_detail||[]).find(z=>z.label===effOpt(d))||{}; (od.drop||[]).forEach(k=>{M[k]=`결정 ${i+1} '${effOpt(d)}'`;});}); return M; }
function dropNames(){ const DR=droppedBy(); return Object.keys(DR).filter(k=>!/^\d[A-Z]{3,4}[A-Z0-9]{4,6}$/.test(k)).map(k=>[k,DR[k]]); }
function actTrim(w,own){ const N=dropNames().filter(([n,src])=>!(own&&src.startsWith(own+' '))); if(!N.length) return w; const P_=String(w).split(', '); const keep=P_.filter(x=>!N.some(([n])=>x.startsWith(n))); if(!keep.length) return '';
  const t=keep.join(', '), hit=N.filter(([n])=>t.includes(n)); return t+(hit.length?` (${hit.map(([n,src])=>`${n}은 ${src} 선택으로 빠짐`).join(' · ')})`:''); }
function confirmItems(){ if(LG) return lgConfirm(); const L=[], DR=droppedBy(), KD=[];
  (((A.layout||{}).keys)||[]).filter(k=>k.state==='확인 후 확정').forEach(k=>{ const d=DD.find(z=>z.id===k.dec), i=DD.indexOf(d);
   const its=(k.items||[]).filter(Boolean), gone=its.length&&its.every(x=>DR[x]);
   if(gone){ KD.push(`${k.propose} — ${DR[its[0]]} 선택으로 빠짐`); return; }
   if(d&&!picks[d.id]&&lockOf(d)){ const by=lockOf(d)[0].ds.filter(x=>x!==d.id).map(x=>`${DN(x)} '${picks[x]}'`).join(' · '); KD.push(`${k.propose} — ${by||'다른 결정'} 선택으로 결정 ${i+1}이 정해져 빠짐`); return; }
   if(d&&picks[d.id]&&picks[d.id]!==d.recommend){ const od=(d.options_detail||[]).find(z=>z.label===picks[d.id])||{}; L.push({what:`결정 ${i+1}에서 고른 안 '${picks[d.id]}' — ${od.effect||''}`, by:k.by||'', hold:'', who:'', when:''}); return; }
   L.push({what:k.propose, by:k.by||'', hold:k.hold||'', who:k.who||'', when:k.when||''}); });
  const T=A.plan_top||{}; L.dropped=KD; [...(T.new||[]),...(T.hero||[])].forEach(x=>{const c=x.card||{}; if(!c.trial) return; const dk=[x.part_cd,x.name].find(k=>k&&DR[k]); if(dk){ L.dropped.push(`${x.name||x.part_cd}${x.part_cd&&x.name?` (${x.part_cd})`:''} — ${DR[dk]}에서 뺌`); return; } const f=c.confirm||{}, short=String(x.name||'').replace(/^(Street|Sportive|Wellness|Outdoor|Oldmoney|Basic|Varsity|Monogram)\s+/,''); if(L.some(z=>z.what&&((short&&z.what.includes(short))||(x.part_cd&&z.what.includes(x.part_cd))))) return; const nm_=x.name||(((P.styles||{})[x.part_cd]||{}).prdt_nm)||''; L.push({what:`${nm_||x.part_cd}${x.part_cd&&nm_?` (${x.part_cd})`:''} — ${c.change||''}`, by:f.by||'', hold:f.hold||'', who:f.who||'', when:f.when||''});}); return L; }
function lgConfirm(){ const N=lgNow(), L=[], KD=[], K=((A.layout||{}).keys)||[], covered=new Set();
  K.forEach((k,i)=>{ const lk=(LG.keys||[]).find(z=>z.i===i)||{}, pr=lk.props||[]; if(k.state!=='확인 후 확정') return; pr.forEach(x=>covered.add(x));
   const d=DD.find(z=>z.id===k.dec), di=DD.indexOf(d);
   if(pr.length&&pr.every(x=>!N.act[x])){ KD.push(`${k.propose} — ${N.why[pr[0]]} 선택으로 빠짐`); return; }
   if(d&&picks[d.id]&&picks[d.id]!==d.recommend){ const od=(d.options_detail||[]).find(z=>z.label===picks[d.id])||{}; L.push({what:`결정 ${di+1}에서 고른 안 '${picks[d.id]}' — ${od.effect||''}`, by:k.by||'', hold:'', who:'', when:''}); return; }
   L.push({what:k.propose, by:k.by||'', hold:k.hold||'', who:k.who||'', when:k.when||''}); });
  LG.proposals.forEach(p=>{ if(!p.confirm||covered.has(p.id)&&N.act[p.id]) return; const t=`${p.title||lgNm((p.models||[])[0])} — ${p.raw_change||''}`;
   if(!N.act[p.id]){ if((p.models||[]).length&&p.models.every(m=>!N.ev.state[m])) KD.push(`${p.title||lgNm(p.models[0])} — ${N.why[p.id]}에서 뺌`); return; }
   if(covered.has(p.id)) return; L.push({what:t, by:p.confirm.by||'', hold:p.confirm.hold||'', who:p.confirm.who||'', when:p.confirm.when||''}); });
  L.dropped=[...new Set(KD)]; return L; }
function decSummary(asText){ const now=[], later=confirmItems(), who=[], LN=LG?lgNow():null;
  DD.forEach((d,i)=>{const st=decState(d), cur=picks[d.id]; now.push({q:`결정 ${i+1}. ${d.question}`, s:cur?`선택: ${cur}${cur===d.recommend?' (AI 제안과 같음)':` (AI 제안: ${d.recommend})`}`:(st[0]==='lk'?`다른 결정에 따라 정해짐 — ${lockOf(d)[0].msg}`:`미선택 (AI 제안: ${d.recommend})`), on:!!cur});
   if(LN){ const sv=LN.R.status[d.id]; LN.acts.filter(a=>a.dec===d.id).forEach(a=>who.push({src:`결정 ${i+1}${a.follow?' · 남는 상품의 할 일':(cur?'':(sv==='locked'?' · 다른 결정에 따라 정해진 안 기준':' · 미선택이라 AI 제안 기준'))}`, who:a.who, when:a.when, what:a.what})); return; }
   const od=(!cur&&lockOf(d))?{}:((d.options_detail||[]).find(z=>z.label===(cur||d.recommend))||{}); (od.actions||[]).forEach(a=>{const w=actTrim(a.what||'',`결정 ${i+1}`); if(w) who.push({src:`결정 ${i+1}${cur?'':' · 미선택이라 AI 제안 기준'}`, who:a.who||'', when:a.when||'', what:w});});});
  later.forEach(x=>{ if(x.who||x.when) who.push({src:'확인 후 확정', who:x.who, when:x.when, what:x.what}); });
  if(LN&&!violsOf(picks).length){ const vv=lgVol(LN.R.eff,LN.ev), cp=lgComp(LN); var res=`모델 ${cp.txt}${vv?` · 물량 ${n0(vv.total)}pcs(한국 ${n0(vv.KOR)} · 중국 ${n0(vv.CHN)})`:' · 이 조합의 물량은 계산식으로 계산되지 않음'}`; }
  const c=comboOf(picks), V=violsOf(picks); if(!LN) var res=(c&&!V.length)?`모델 ${c.n.total}개${c.n.KOR!=null?`(한국 ${c.n.KOR} · 중국 ${c.n.CHN})`:''}${c.vol?` · 물량 ${n0(c.vol.total)}pcs(한국 ${n0(c.vol.KOR)} · 중국 ${n0(c.vol.CHN)})`:' · 이 조합의 물량은 계산식으로 계산되지 않음'}`:'';
  if(asText) return `[${A.item} ${((P.meta||{}).seasons||{}).plan||''} 구성 결정] 기준 ${A.as_of}\n\n■ 결정별 선택 상태\n`+now.map(x=>`- ${x.q}\n  → ${x.s}`).join('\n')+(res?`\n  = 선택 조합 결과(미선택은 AI 제안으로 계산): ${res}`:'')+`\n\n■ 확인 후 확정할 것\n`+(later.length?later.map(x=>`- ${x.what}${x.by?`\n  확인: ${x.by}`:''}${x.hold?`\n  보류 조건: ${x.hold}`:''}`).join('\n'):'- 없음')+((later.dropped||[]).length?`\n  (지금 선택으로 빠진 것: ${later.dropped.join(' · ')})`:'')+`\n\n■ 담당자 · 기한\n`+(who.length?who.map(x=>`- ${x.when||'기한 미정'} · ${x.who||'담당 미정'} — ${x.what} [${x.src}]`).join('\n'):'- 없음');
  return `<div class="card dsum"><div class="lbl">PART 05 정리 — 결정별 선택 상태 · 확인 후 확정할 것 · 담당자·기한</div>
   <div class="dsg"><div><h4>결정별 선택 상태</h4>${now.some(x=>!x.on)?'<p class="note" style="margin:0 0 6px">미선택 = 이 화면에서 아직 선택지를 고르지 않은 결정입니다. 고르기 전에는 AI 제안(파란 테두리 선택지)으로 모델 수와 물량을 계산합니다.</p>':''}<ul>${now.map(x=>`<li class="${x.on?'on':'off'}"><b>${esc(x.q)}</b><span>${esc(x.s)}</span></li>`).join('')}</ul>${res?`<p class="note"><b>선택 조합 결과</b> ${esc(res)} — 미선택 결정은 AI 제안으로 계산합니다.</p>`:''}</div>
   <div><h4>확인 후 확정할 것</h4><ul>${later.length?later.map(x=>`<li><b>${esc(x.what)}</b>${x.by?`<span>확인: ${esc(x.by)}</span>`:''}${x.hold?`<span>보류 조건: ${esc(x.hold)}</span>`:''}</li>`).join(''):'<li>없음</li>'}</ul>${(later.dropped||[]).length?`<p class="note">지금 선택으로 빠진 것: ${later.dropped.map(esc).join(' · ')}</p>`:''}</div>
   <div><h4>담당자 · 기한</h4><table class="kct"><tr><th>언제</th><th>누가</th><th>무엇을</th></tr>${who.map(x=>`<tr><td>${esc(x.when||'기한 미정')}</td><td>${esc(x.who||'담당 미정')}</td><td>${esc(x.what)} <span class="note">${esc(x.src)}</span></td></tr>`).join('')}</table></div></div>
   <button id="copy2" class="opt">이 정리 복사</button> <span id="copyMsg" class="note"></span></div>`; }
function renderDec(){ const open=new Set([...document.querySelectorAll('#dec details.rel[open]')].map(d=>d.dataset.k));
  $('#dec').innerHTML=(decNote.length?`<div class="card dnote">${decNote.map(t=>`<p>${esc(t)}</p>`).join('')}</div>`:'')+DD.map((d,i)=>{const st=decState(d), lk=lockOf(d);
  return `<div class="card dec" id="dec-${esc(d.id)}"><div class="lbl">결정 ${i+1} <span class="dst ${st[0]}">${esc(st[1])}</span></div>
  <div class="dq">${esc(d.question)}</div>
  <div class="dwhy note"><b>제안 이유</b> ${esc(d.why)}</div>
  ${lk&&!picks[d.id]?`<div class="dmsg">이 결정은 따로 고르지 않습니다 — ${esc(lk[0].msg)}.</div>`:''}
  ${decMsg[d.id]?`<div class="dmsg">${decMsg[d.id]}</div>`:''}
  ${decRows(d)}${decAct(d)}
  ${(d.products||[]).length?`<div style="margin-top:10px">${pcards(d.products,'이 결정에 나온 MLB 상품')}</div>`:''}
  ${(d.plan_ids||[]).length?`<details class="evt" style="margin-top:8px"><summary>이 결정에 걸린 제안 ${(d.plan_ids||[]).length}개</summary>${(d.plan_ids||[]).map(relRow).join('')}</details>`:''}</div>`}).join('')+decSummary(false);
  document.querySelectorAll('#dec .card.dec').forEach((c,i)=>c.querySelectorAll('details.rel').forEach((x,j)=>{x.dataset.k=i+'-'+j;if(open.has(x.dataset.k))x.open=true}));
  document.querySelectorAll('#dec .dopt[data-d]').forEach(b=>b.onclick=()=>{const d=DD[DI(b.dataset.d)], o=b.dataset.o; decMsg={}; decNote=[];
    if(picks[d.id]===o){ delete picks[d.id]; }   // 다시 누르면 선택 취소(미선택)
    else if(needFirst(d)){ decMsg[d.id]=`${esc(DN(DX.first))}(전체 구성)을 먼저 고르세요. 전체 모델 수가 지역·라이프스타일 구성을 정합니다.`; renderDec(); document.getElementById('dec-'+d.id).scrollIntoView({block:'nearest'}); return; }
    else { const vs=tryPick(d,o,picks); if(vs.length){ const al=altsFor(d,o,vs); decMsg[d.id]=`<b>'${esc(o)}'은 지금 고른 안과 함께 고를 수 없습니다.</b> ${vs.map(v=>esc(v.msg)).join(' · ')}.${al.length?`<br>바꿀 수 있는 선택: ${al.map(esc).join(' · ')}`:''}`; renderDec(); return; }
      picks[d.id]=o; }
    // 전체 구성을 바꾸면 뒤 결정 중 맞지 않게 된 선택은 미선택으로
    DD.forEach(k=>{ if(k.id===d.id||!picks[k.id]) return; const pk=Object.assign({},picks); delete pk[k.id]; if(needFirst(k)||tryPick(k,picks[k.id],pk).length){ decNote.push(`${DN(k.id)}의 '${picks[k.id]}'은 ${DN(d.id)} 선택과 맞지 않아 미선택으로 돌렸습니다.`); delete picks[k.id]; }});
    savePicks(); renderDec();});
  const cp=$('#copy2'); if(cp) cp.onclick=()=>doCopy('#copyMsg'); if(LG) setTimeout(lgPaint,0); }
function lgPaint(){ if(!LG) return; const N=lgNow();
  LG.proposals.forEach(p=>{ if(!p.card) return; const el=document.getElementById(p.card); if(!el) return; const off=!N.act[p.id]; el.classList.toggle('lgoff',off); let b=el.querySelector(':scope>.lgban'); if(off){ if(!b){ b=document.createElement('div'); b.className='lgban'; el.prepend(b);} b.textContent=`지금 선택(${N.why[p.id]})으로 이 제안은 빠졌습니다`; } else if(b) b.remove(); });
  document.querySelectorAll('#ptK .pk').forEach((el,i)=>{ const pr=((LG.keys||[]).find(z=>z.i===i)||{}).props||[]; const off=pr.length&&pr.every(x=>!N.act[x]); el.classList.toggle('lgoff',!!off); let b=el.querySelector('.lgban'); if(off){ if(!b){ b=document.createElement('div'); b.className='lgban'; el.prepend(b);} b.textContent=`지금 선택(${N.why[pr[0]]})으로 이 판단은 빠졌습니다`; } else if(b) b.remove(); });
  const br=$('#bridge'); if(br){ let b=document.getElementById('lgNow'); if(!b){ b=document.createElement('div'); b.id='lgNow'; b.className='card'; br.prepend(b);} const cp=lgComp(N), V=violsOf(picks); b.innerHTML=`<b>지금 선택 기준 구성</b> ${V.length?'— 서로 맞지 않는 선택이 있어 계산하지 않습니다':esc(cp.txt)} <span class="note">(PART 05 선택이 바뀌면 함께 바뀝니다 · 아래 표는 AI 제안 구성)</span>`; } }
function doCopy(sel){ const V=violsOf(picks); const m=document.querySelector(sel);
  if(V.length){ if(m) m.textContent='서로 맞지 않는 선택이 있어 복사하지 않았습니다 — '+V[0].msg; return; }
  const t=decSummary(true); window.__decCopy=t; const ok=()=>{ if(m) m.textContent='복사됨 ✓'; const b=$('#copy'); if(b){b.textContent='복사됨 ✓';setTimeout(()=>b.textContent='선택 내용 복사',1500);} };
  if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok,()=>{ if(m) m.textContent='브라우저가 복사를 막았습니다'; }); else ok(); }
renderDec();
$('#copy').onclick=()=>doCopy('#copyMsg');
// 12/8 R44: 첫 화면 핵심 판단 2~3개 — 발견 → 제안 → 지금 결정 / 확인 후 확정, 근거·결정으로 바로 이동
(function(){ const K=((A.layout||{}).keys)||[], h=$('#ptH'); if(!K.length||!h) return; const box=document.createElement('div'); box.id='ptK';
 const lk=(id,t)=>id?`<a href="#${esc(id)}" data-go="${esc(id)}">${t}</a>`:'';
 box.innerHTML=`<div class="pk-h">핵심 판단 ${K.length}개 <span>발견 → 제안 → 결정 상태</span></div><div class="pk-g">${K.map((k,i)=>{const di=(A.decisions||[]).findIndex(d=>d.id===k.dec);
  return `<div class="pk"><div class="pk-t"><span class="pk-n">${i+1}</span><span class="pk-s ${k.state==='지금 결정'?'now':'later'}">${esc(k.state||'')}${k.state!=='지금 결정'&&k.by?' · '+esc(k.by):''}</span></div>
  <div class="pk-r"><b>발견</b><span>${esc(k.find||'')}</span></div><div class="pk-r"><b>제안</b><span>${esc(k.propose||'')}</span></div>${k.hold?`<div class="pk-r"><b>보류 조건</b><span>${esc(k.hold)}</span></div>`:''}
  <div class="pk-l">${lk(k.ev,'근거 보기 →')}${(k.ev2||[]).map(e=>lk(e.id,esc(e.t)+' →')).join('')}${di>=0?lk('dec-'+k.dec,`PART 05 결정 ${di+1} →`):''}</div></div>`}).join('')}</div>`;
 h.after(box);
 box.querySelectorAll('a[data-go]').forEach(a=>a.onclick=e=>{const t=document.getElementById(a.dataset.go); if(!t) return; e.preventDefault(); let p=t.parentElement; while(p){ if(p.tagName==='DETAILS') p.open=true; p=p.parentElement; } const sc=()=>t.scrollIntoView({block:'start'}); sc(); [250,700,1400].forEach(ms=>setTimeout(sc,ms)); t.classList.add('flash'); setTimeout(()=>t.classList.remove('flash'),1600);});
})();
// 12/8 R44: 파트마다 답할 질문
(function(){ const Q={c1:'무엇이 팔렸고, 어떤 라벨 조합·품번·지역이 결과를 만들었나?',c3:'시장·경쟁사·SNS·VOC 중 어떤 근거가 실제 상품 사양이나 지역 제안을 바꿨나?',c4:'MLB DNA와 회의 결정에서 무엇을 채택했고, 판매 근거를 보고 무엇을 조정했나?',c5:'어떤 모델을 유지하고, 제외하고, 사양을 바꾸고, 추가하나? 각각 어떤 기준 대비인가?',c7:'지금 결정할 항목과 확인 후 확정할 항목은 무엇인가? 선택하면 무엇이 바뀌고 누가 언제 실행하나?'};
 const go=()=>Object.entries(Q).forEach(([id,t])=>{const s=document.getElementById(id), pq=s&&s.querySelector('.ph .pq'); if(!pq) return; if(id==='c7'){ const b=pq.querySelector('#copy'); pq.textContent=t+' '; if(b) pq.append(b); } else pq.textContent=t;});
 if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',()=>setTimeout(go,0)); else setTimeout(go,0); })();
// PLAN
$('#plan').innerHTML=(A.next_plan||[]).map(p=>{const r=REAL[p.id]||{out:[],adds:[],spec:[]}; const at=axisTable(p.evidence);
 return `<div class="card plan" id="${esc(p.id)}"><div><span class="chip a-${esc(p.action)}">${esc(({확대:"모델 수 늘림",축소:"모델 수 줄임",점검:"사양 변경 · 확인",신규:"신규 추가"})[p.action]||p.action)}</span> ${p.strength?`<span class="chip st-${esc(p.strength)}">근거 ${(p.evidence||[]).length}건</span> `:''}${chg(p.id)}</div>
  <div><div class="pname">${pname(p)}</div>${p.name?`<div class="lbl">라벨: ${esc(p.target)}</div>`:''}</div>
  <div class="plan2"><div>
   <div class="plain">${esc(p.plain||p.why)}</div>
   ${r.out.length?`<h4>구성에서 제외하는 모델 ${r.out.length}개</h4>${thumbs(r.out,{max:12})}`:''}
   ${r.adds.map(s=>`<div class="addbox" style="margin-top:12px"><b>신규 추가 ${s.delta}개</b> — ${esc(String(s.add_note||s.label||'').replace(/^신규 추가\s*\d+개\s*[—–-]\s*/,''))}</div>`).join('')}
   ${r.spec.map(s=>`<div class="note" style="margin-top:10px"><b>수는 그대로</b> — ${esc(s.label.replace(/\(수 변동 없음\)/,''))}${s.add_note?`: ${esc(s.add_note)}`:''}</div>`).join('')}
   ${p.refs&&p.refs.length?`<h4>참고한 상품 — MLB 판매 모델 · 시장 상품</h4><div class="thumbs">${p.refs.slice(0,6).map(imgFig).join('')}</div>`:''}
  </div><div>
   ${p.why?`<h4>근거</h4><div>${esc(p.why)}</div>`:''}
   ${at?`<h4>근거에 나온 라벨의 판매 숫자</h4>${at}`:''}
   ${p.risk?`<h4>주의할 점</h4><div>${esc(p.risk)}</div>`:''}
   ${p.models_now!=null&&p.models_reco!=null?`<h4>이 라벨에 해당하는 ${esc((((P.meta||{}).seasons||{}).base_label)||'27F')} RAW 모델 전체</h4><div class="note">이 라벨에 해당하는 모델은 ${esc((((P.meta||{}).seasons||{}).base_label)||'27F')} RAW ${fmt(p.models_now)}개에서 제안 구성 ${fmt(p.models_reco)}개가 됩니다. 이 숫자는 다른 제안 카드에서 제외·신규 추가하는 모델까지 반영한 라벨 전체 모델 수입니다. 그래서 이 카드에 적힌 제외·신규 추가 개수만 더하고 뺀 값과 다를 수 있습니다.</div>`:''}
   ${(p.gap_ids||[]).length?`<h4>이 제안과 연결된 부족한 점</h4><div>${p.gap_ids.map(g=>{const x=(A.gaps||[]).find(y=>y.id===g);return `<a href="#${g}">${esc(x?x.title:g)}</a>`}).join(' · ')}</div>`:''}
   ${ev(p.evidence,{label:'근거 전체'})}
   ${traceHtml(p.trace)}${mcards(p.cites,'이 제안이 겨냥하는 시장 상품')}
   ${p.styles_27f&&p.styles_27f.length?`<details class="evt"><summary>해당 27F RAW 품번 ${p.styles_27f.length}개 보기</summary><div style="margin-top:8px">${thumbs(p.styles_27f,{max:40})}</div></details>`:''}
  </div></div></div>`}).join('');
// 모델 수 변화표
{ let run=B.start; const mv=(B.steps||[]).filter(s=>s.delta), sp=(B.steps||[]).filter(s=>!s.delta);
 const nOut=mv.filter(s=>s.delta<0).reduce((a,s)=>a-s.delta,0), nIn=mv.filter(s=>s.delta>0).reduce((a,s)=>a+s.delta,0);
 if(NEWPLAN){ const keepN=B.start-nOut, adds=(B.steps||[]).flatMap(s=>s.add||[]);
  $('#bridge').innerHTML=`<div class="card"><h3 style="margin-top:0">제안 구성 내역 <span class="note" style="font-weight:400">${esc(((P.meta||{}).seasons||{}).plan||'')} 기획 RAW가 아직 없어, 가장 최근 같은 계절 구성(${esc(((P.meta||{}).seasons||{}).base_label||'')})을 출발점으로 새로 짠 제안입니다</span></h3>
   <div class="big"><span class="n">${keepN}<small>개 · 발주 모델 중 유지</small></span><span class="ar">+</span><span class="n" style="color:var(--blue)">${adds.length}<small>개 · 신규 제안</small></span><span class="ar">=</span><span class="n">${B.end}<small>개 · 제안 구성</small></span></div>
   <h4 style="margin:12px 0 6px">신규 제안 ${adds.length}개</h4><div class="grid g2">${adds.map(a=>`<div class="card" style="box-shadow:none!important;border:1px solid var(--line)!important"><b>${esc(a.name)}</b><p style="margin:6px 0">${esc(a.why||'')}</p>${mcards(a.ref_market,'비교한 시장 상품')}</div>`).join('')}</div></div>`;
 } else
 $('#bridge').innerHTML=`<div class="card"><div class="big"><span class="n">${B.start}<small>개 · 지금 27F RAW</small></span><span class="ar">→</span><span class="n" style="color:var(--blue)">${B.end}<small>개 · 제안</small></span>
  <span class="chg"><span class="o">제외 ${nOut}개</span><span class="i">신규 추가 ${nIn}개</span></span>${P.strategy?`<span class="note">전략서 목표 모델 수 ${esc(String(P.strategy.size).replace(/M$/,'개'))} (${esc(String(P.strategy.size_sub||'').replace(/(\d+)M/g,'$1개'))})</span>`:''}</div>
  <p class="note" style="margin:0 0 6px">한 모델은 한 번만 셉니다. 사진 아래 %는 26F 판매율(26F에 없던 신규 모델은 표시 없음).</p>
  ${mv.map(s=>{run+=s.delta;const p=PL[s.plan_id];return `<div class="step"><div><div class="t">${esc(s.label)}</div>
   <div class="d" style="color:${s.delta<0?'var(--neg)':'var(--blue)'}">${s.delta>0?'+':'−'}${Math.abs(s.delta)}개 <span class="note" style="font-weight:400">→ ${run}개</span></div>
   ${p?`<div class="note" style="margin-top:6px">${esc(p.plain||'')}</div><a class="note" href="#${esc(s.plan_id)}" style="color:var(--blue)">이유 자세히 →</a>`:''}</div>
   <div>${(s.remove||[]).length?thumbs(s.remove,{lg:1,max:16}):''}${s.delta>0?`<div class="addbox"><b>새로 넣는 모델 ${s.delta}개</b><br>${esc(s.add_note||'')}</div>`:''}</div></div>`}).join('')}
  ${sp.length?`<div class="step" style="display:block"><div class="t">모델 수는 그대로, 사양만 바꾸는 것</div><ul style="margin:8px 0 0;padding-left:20px">${sp.map(s=>`<li>${esc(s.label.replace(/\(수 변동 없음\)/,''))}${s.add_note?` <span class="note">— ${esc(s.add_note)}</span>`:''} ${s.plan_id?`<a class="note" href="#${esc(s.plan_id)}" style="color:var(--blue)">자세히 →</a>`:''}</li>`).join('')}</ul></div>`:''}</div>`;}
// 27F 매트릭스: 지금 RAW vs 제안
{ const RM=new Set(), MODN={}, NEW=[], GROW=new Set((B.grow||[])), R79=!!B.r79;
 (B.steps||[]).forEach(s=>{(s.remove||[]).forEach(c=>RM.add(c));(s.modify||[]).forEach(c=>MODN[c]=(s.modify_how||{})[c]||s.modify_note||'사양 변경');
  (s.add||[]).forEach(a=>{const base=(a.like&&(P.ny_labels[a.like]||P.cy_labels[a.like]))||{};NEW.push({nm:a.name,like:a.like,ref:(a.ref_market||[])[0],refs:a.ref_market||[],why:a.why||'',lb:Object.assign({},base,a.labels||{})})})});
 const IT=P.ny_codes.map(c=>({c,nm:(P.styles[c]||{}).nm||c,img:(P.styles[c]||{}).img,lb:P.ny_labels[c]||{},st:RM.has(c)?'out':(MODN[c]?(R79&&/DNA 사양 변경/.test(MODN[c])?'dna':'mod'):(GROW.has(c)?'grow':'keep')),note:MODN[c]||(GROW.has(c)?'늘림 — 판매율이 두 해 모두 높은 조합':'')}))
   .concat(NEW.map((n,ix)=>{const imgs=(n.refs||[]).map(r=>((P.market||{})[r]||{}).i).filter(Boolean).concat([(P.styles[n.like]||{}).img].filter(Boolean));return {c:null,nm:n.nm,img:imgs[0],alt:imgs.slice(1),newix:ix,lb:n.lb,st:'new',note:'신규 모델 · 누르면 AI 판단'}}));
 window.__NEW=NEW;
 const dims=P.mx_dims, dn=Object.fromEntries(dims.map(d=>[d[0],d[1]]));
 const nv=d=>new Set(P.ny_codes.map(c=>(P.ny_labels[c]||{})[d]||'TBA')).size, tb=d=>P.ny_codes.filter(c=>!((P.ny_labels[c]||{})[d])||(P.ny_labels[c]||{})[d]==='TBA').length/Math.max(1,P.ny_codes.length);
 const yDef=(dims.find(d=>d[0]===(((P.meta||{}).item==='DJ')?'PRDT_WEIGHT':'FIT_INFO1'))||[])[0]||(dims.filter(d=>d[0]!=='lifestyle'&&nv(d[0])>=2&&nv(d[0])<=7&&tb(d[0])<0.3).sort((a,b)=>b[2]-a[2])[0]||dims.filter(d=>d[0]!=='lifestyle')[0]||dims[0]||[])[0];
 const S={x:dn.lifestyle?'lifestyle':(dims[0]||[])[0],y:yDef,mode:NEWPLAN?'ai':'both'};
 const val=(it,d)=>{const v=it.lb[d];return v==null||v===''?'TBA':String(v)};
 const coll=new Intl.Collator('ko',{numeric:true}), srt=a=>a.sort((p,q)=>(p==='TBA')-(q==='TBA')||coll.compare(p,q));
 const inNow=it=>it.st!=='new', inAi=it=>it.st!=='out';
 const ixc=v=>v==null?'z':(v>=1.1?'p':(v<=0.9?'n':'z'));
 const ixs=(d,v)=>{const r=AXR[d+'/'+v]; return r&&r.cy_idx!=null?`<div class="ix ${ixc(r.cy_idx)}">26F 평균의 ${(+r.cy_idx).toFixed(2)}배</div>`:`<div class="ix z">26F 판매 없음</div>`};
 function draw(){ const xs=srt([...new Set(IT.map(i=>val(i,S.x)))]), ys=srt([...new Set(IT.map(i=>val(i,S.y)))]);
  const cell=(x,y)=>IT.filter(i=>(x==null||val(i,S.x)===x)&&(y==null||val(i,S.y)===y));
  const n=(l,f)=>l.filter(f).length, dd=(a,b)=>b===a?'':`<span class="d ${b<a?'o':'i'}">${b>a?'+':'−'}${Math.abs(b-a)}</span>`;
  const numT=(ai)=>`<div class="card" style="padding:16px"><div style="font-weight:700;margin-bottom:6px">${ai?`${NEWPLAN?'제안 구성':'AI 제안'} <span style="color:var(--blue)">${n(IT,inAi)}개</span>`:`지금 27F RAW ${n(IT,inNow)}개`}</div><div class="tw"><table class="mxn"><tr><th>${esc(dn[S.y])} ＼ ${esc(dn[S.x])}</th>${xs.map(x=>`<th>${esc(x)}</th>`).join('')}<th class="tot">합계</th></tr>
   ${ys.map(y=>`<tr><td><b style="font-size:13px">${esc(y)}</b></td>${xs.map(x=>{const l=cell(x,y),a=n(l,inNow),b=n(l,inAi),v=ai?b:a;return `<td style="background:color-mix(in srgb,${ai?'var(--blue)':'#8e8e93'} ${Math.min(34,v*3.2)}%,transparent)">${v?`<b>${v}</b>`:'<span class="lbl">·</span>'}${ai&&!NEWPLAN?dd(a,b):''}</td>`}).join('')}<td class="tot">${(()=>{const l=cell(null,y),a=n(l,inNow),b=n(l,inAi);return (ai?b:a)+(ai&&!NEWPLAN?dd(a,b):'')})()}</td></tr>`).join('')}
   <tr><td class="tot">합계</td>${xs.map(x=>{const l=cell(x,null),a=n(l,inNow),b=n(l,inAi);return `<td class="tot">${ai?b:a}${ai&&!NEWPLAN?dd(a,b):''}</td>`}).join('')}<td class="tot"><b>${ai?n(IT,inAi):n(IT,inNow)}</b></td></tr></table></div></div>`;
  const TAG=NEWPLAN?(S.mode==='now'?{out:'28S 미반영'}:(R79?{new:'시장 추가',grow:'늘림',mod:'사양 변경',dna:'DNA 변경'}:{new:'신규 제안'})):{out:'빼기',new:'신규',mod:'사양'};
  const mi=i=>(i.url?`<a href="${esc(i.url)}" target="_blank" rel="noopener" style="display:block">`:'')+`<div class="mi ${NEWPLAN?(S.mode==='now'?(i.st==='out'?'nout':''):(i.st==='new'?'new':(R79&&i.st!=='keep'?'r79'+i.st:''))):(S.mode==='now'?'':i.st)}" ${i.newix!=null?`data-new="${i.newix}"`:(!i.url&&i.c?`data-pc="${esc(i.c)}"`:'')} title="${esc(i.nm)}${i.c?' · '+esc(i.c):''}${i.note?' · '+esc(i.note):''}">${i.img?`<img loading="lazy" referrerpolicy="no-referrer" src="${esc(i.img||'')}" data-alt="${esc((i.alt||[]).join('|'))}" alt="" onerror="const a=(this.dataset.alt||'').split('|').filter(Boolean);if(a.length){this.dataset.alt=a.slice(1).join('|');this.src=a[0]}else{this.style.visibility='hidden'}">`:`<span class="mi-name">사진<br>없음</span>`}${(NEWPLAN||S.mode!=='now')&&TAG[i.st]?`<span${i.st==='out'&&NEWPLAN?' style="background:#8e8e93"':''}>${TAG[i.st]}</span>`:''}</div>`+(i.url?'</a>':'');
  const show=i=>S.mode==='now'?inNow(i):(S.mode==='ai'?inAi(i):true);
  const cnt=l=>{const a=n(l,inNow),b=n(l,inAi);return S.mode==='now'?`${a}개`:(S.mode==='ai'?`${b}개`:(a===b?`${a}개`:`${a} → <b style="color:${b<a?'var(--neg)':'var(--blue)'}">${b}개</b>`))};
  const ord={grow:0,keep:1,mod:2,dna:3,new:4,out:5};
  $('#mx').innerHTML=`<div class="mxc"><span>가로</span><select id="mxX">${dims.map(d=>`<option value="${d[0]}" ${d[0]===S.x?'selected':''}>${esc(d[1])}</option>`).join('')}</select>
   <span>세로</span><select id="mxY">${dims.map(d=>`<option value="${d[0]}" ${d[0]===S.y?'selected':''}>${esc(d[1])}</option>`).join('')}</select><button class="opt" id="mxSw" style="padding:5px 12px;font-size:13px">⇄ 축 바꾸기</button>
   <span class="note">카테고리 분석의 PLAN 매트릭스와 같은 방식(27F RAW 라벨 기준)입니다.</span></div>
   <div class="mxpair">${NEWPLAN?numT(S.mode!=='now'):numT(false)+numT(true)}</div>
   <div class="card" style="padding:16px"><div class="mxc" style="justify-content:space-between">${NEWPLAN?`<div class="seg">${[['ai',(((P.meta||{}).seasons||{}).plan||'')+' 제안 구성'],['now',(((P.meta||{}).seasons||{}).base||'')+' 구성(참고)']].map(m=>`<button data-m="${m[0]}" class="${S.mode===m[0]?'on':''}">${m[1]}</button>`).join('')}</div>`:`<div class="seg">${[['both','바뀌는 것 표시'],['now','지금 27F RAW'],['ai','제안만']].map(m=>`<button data-m="${m[0]}" class="${S.mode===m[0]?'on':''}">${m[1]}</button>`).join('')}</div>`}
    ${NEWPLAN?(S.mode==='now'?`<div class="mxlg" style="margin:0"><span><i style="border:2px solid #8e8e93"></i>회색 = ${esc(((P.meta||{}).seasons||{}).plan||'')} 구성에서 제외하는 모델(누르면 이유)</span></div>`:(R79?`<div class="mxlg" style="margin:0"><span><i style="border:3px solid #16a34a"></i>늘림(판매율이 두 해 모두 높은 조합)</span><span><i style="border:2px dashed var(--blue)"></i>시장 추가(시장에 많은데 MLB에 없던 구성)</span><span><i style="border:3px solid #d97706"></i>사양 변경(판매 근거)</span><span><i style="border:3px solid #b42318"></i>DNA 사양 변경</span><span><i style="border:1px solid #ccc"></i>테두리 없음 = 27S대로 유지</span></div>`:`<div class="mxlg" style="margin:0"><span><i style="border:2px dashed var(--blue)"></i>신규 제안 모델(겨냥 시장 상품 사진 · 누르면 AI 판단)</span></div>`)):`<div class="mxlg" style="margin:0"><span><i style="border:2px solid var(--neg)"></i>제외하는 모델</span><span><i style="border:2px dashed var(--blue)"></i>새로 넣는 모델(참고 상품 사진)</span><span><i style="border:2px solid var(--warn)"></i>모델은 같고 사양이 다름</span></div>`}<div class="seg" id="mxSz">${[['fit','한 판에 맞춤'],['l','크게']].map(m=>`<button data-sz="${m[0]}" class="${(S.sz||'fit')===m[0]?'on':''}">${m[1]}</button>`).join('')}<button id="mxFs">${S.fs?'전체 화면 닫기':'전체 화면'}</button></div></div>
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
 if(ef.length&&$('#eff')) $('#eff').innerHTML=`<div class="card"><h3 style="margin-top:0">28S 구성 라벨의 26S 판매율 — 27S 발주 대비</h3><p style="margin:0 0 8px">${(()=>{const u=ef.filter(x=>x.b>x.a+0.004).length, d_=ef.filter(x=>x.b<x.a-0.004).length; return `라벨 기준 ${ef.length}개 중 ${u}개에서 판매율이 평균보다 높은 라벨의 모델 비중이 ${d_||ef.length-u?'늘고':'늘었습니다'}${d_?`, ${d_}개에서는 판매율이 평균보다 낮은 라벨의 모델 비중이 늘어납니다`:(ef.length-u?`, 나머지 ${ef.length-u}개는 변화가 0.01배 미만입니다`:'')}.`})()}</p><div class="tw"><table><tr><th>라벨 기준</th><th>${NEWPLAN?'출발점(기준 구성)':'지금 구성'}</th><th>${NEWPLAN?'제안 구성':'AI 제안 구성'}</th><th>뜻</th></tr>
  ${ef.map(x=>`<tr><td><b>${esc(x.n)}</b></td><td>평균의 ${x.a.toFixed(2)}배</td><td><b>평균의 ${x.b.toFixed(2)}배</b></td><td style="font-weight:700;white-space:normal;color:${x.b>x.a+0.004?'var(--pos)':(x.b<x.a-0.004?'var(--neg)':'var(--ink2)')}">${x.b>x.a+0.004?'판매율 높은 라벨의 모델 비중 증가':(x.b<x.a-0.004?'판매율 낮은 라벨의 모델 비중 증가':'변화 0.01배 미만')} (${x.b>=x.a?'+':'−'}${Math.abs(x.b-x.a).toFixed(2)}배)</td></tr>`).join('')}</table></div>
  <p class="note" style="margin:8px 0 0">각 모델에 그 라벨의 26F 판매율이 전체 평균의 몇 배인지를 붙여 평균한 값입니다(1.00배 = 평균). 판매 예측이 아닙니다. 제안 구성에서 26F 판매율이 평균 이상이던 라벨의 모델 비중이 기준 구성보다 얼마나 늘었는지를 보는 계산입니다. 오른쪽 괄호 값은 두 구성의 차이(배)입니다. 26F에 없던 라벨은 계산에서 뺐습니다.</p></div>`; }
// GAPS
$('#gaps').innerHTML=(A.gaps||[]).map(g=>`<div class="card" id="${esc(g.id)}"><div><span class="chip sv-${esc(g.severity)}">심각도 ${esc(g.severity)}</span><span class="chip">${esc(g.type)}</span></div>
  <div style="font-weight:700;font-size:16.5px;margin:8px 0 4px">${esc(g.title)}</div><div>${esc(g.text)}</div>${g.styles_27f&&g.styles_27f.length?`<div class="lbl" style="margin:8px 0 4px">해당 27F RAW 품번</div>`:''}${thumbs(g.styles_27f,{max:8})}${ev(g.evidence)}</div>`).join('');
// SALES
const S=P.summary;
$('#salesT').innerHTML=`<div class="tw"><table><tr><th>지역</th><th>26F 모델 수</th><th>입고</th><th>판매</th><th>판매율</th><th>25F 같은 주</th><th>판매량 작년 대비</th><th>판매액(백만원)</th><th>25F 마감</th></tr>${
  ['TTL','KOR','CHN','SEA'].map(r=>{const v=S[r];return `<tr><td><b>${REG[r]||r}</b></td><td>${fmt(v.cy.styles)}</td><td>${fmt(v.cy.stor)}</td><td>${fmt(v.cy.sale)}</td><td><b>${pc1d(v.cy.st)}%</b></td><td>${pc1d(v.ly_same_week.st)}%</td><td style="color:${(v.sale_yoy_same_week_pct||0)<0?'var(--neg)':'var(--pos)'}">${pc1d(v.sale_yoy_same_week_pct)}%</td><td>${fmt(v.cy.amt_mkrw)}</td><td>${pc1d(v.ly_close.st)}%</td></tr>`}).join('')}</table></div>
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
   <div><div class="bw"><div class="bar" style="width:${(r.cy_style_pct||0)*0.9}%;background:#8e8e93"></div><span>${pc1d(r.cy_style_pct)}%</span></div>${NOIN?'':`<div class="bw"><div class="bar" style="width:${(r.ny_style_pct||0)*0.9}%;background:var(--blue)"></div><span>${pc1d(r.ny_style_pct)}%</span></div>`}</div>
   <div class="note" style="white-space:normal">${esc(String(r.signal||'').replace(/^정합:\s*/,'구성이 판매와 맞음 — ').replace(/^점검:\s*/,'다시 볼 것 — '))}</div>`).join('')}</div>`;}
$('#labels').innerHTML=(A.labels||[]).map(l=>{const a=ax[l.axis];return `<div class="card"><div><span class="chip">${esc(({"확실":"판매·시장 자료 모두 같은 결과","조건부":"조건이 붙음","신호":"판매 근거 적음(모델 3개 미만 또는 입고 비중 3% 미만)"})[l.certainty]||l.certainty)}</span><b>${esc(l.axis_name||l.axis)}</b> <span class="note">${a?`${(()=>{const u=P.axes.filter(z=>z.usable!==false).sort((p,q)=>(q.eta2_cy||0)-(p.eta2_cy||0));const k=u.findIndex(z=>z.key===a.key);return k>=0?`라벨 기준 ${u.length}개 중 '값에 따라 판매율이 갈리는 정도'가 ${k+1}번째로 큼 · `:''})()}26F 평균 판매율 ${pc1d(P.avg.cy_st_avg)}%`:''}</span></div>
  <p>${esc(l.finding)}</p>${a?idxChart(a):''}${ev(l.evidence)}</div>`}).join('');
{const GR={FIT_INFO1:['기본 축','FIT_INFO1'],GRAPHIC_DETAIL:['A 그래픽','GRAPHIC · GRAPHIC_DETAIL · 그래픽 크기·위치'],FINISHING_G:['B 원단 무게·촉감','FINISHING · FB_WEIGHT · PRDT_WEIGHT · SHEER'],WEAVE:['C 조직·신축·혼용','WEAVE · STRECH · FABRIC_BLEND'],FUNCTION_G:['D 기능','FUNCTION'],TYPE:['E 형태','TYPE · NECK_TYPE']};   // 12/18 R78: 이너 라벨 판단을 PART 01 본문에 보이게
 const ls=(A.labels||[]).filter(l=>GR[l.axis]); if(ls.length>=3){ const CT={"확실":"두 해 같은 결과","조건부":"조건이 붙음","신호":"판매 근거 적음"};
  const IC=A.inner_combo, PC=P.inner_combo||(P.internal||{}).inner_combo;
  const crow=f=>`<tr><td><b>${esc(f.name)}</b><div class="note">${esc(f.cols.join(' · '))}</div></td><td>${f.n}</td><td>${pc1d(f.st)}%</td><td>${f.kor_st==null?'-':pc1d(f.kor_st)+'%'}</td><td>${f.chn_st==null?'-':pc1d(f.chn_st)+'%'}</td><td>${pc1d(f.ex_top_st)}%</td><td>${pc1d(f.ly_cl_st)}% <span class="note">(${f.ly_n}개)</span></td><td>${f.ny_n}</td></tr>`;
  const ctab=(L,t)=>`<h4 style="margin:14px 0 6px">${t}</h4><div class="scx"><table class="t"><thead><tr><th>라벨 조합</th><th>26S 모델</th><th>26S 판매율</th><th>한국</th><th>중국</th><th>입고 1위 뺀 판매율</th><th>25S 마감 판매율</th><th>27S 발주 모델</th></tr></thead><tbody>${L.map(crow).join('')}</tbody></table></div>`;
  const combo=IC?`<div class="sec u7combo"><h3>이너 라벨 조합 — O 표시 컬럼을 함께 본 결과</h3><p class="hs"><b>${esc(IC.head)}</b></p><p class="lead">${esc(IC.method)}</p><div class="grid g2">${(IC.lines||[]).map(l=>`<div class="card"><span class="chip ${l.tag==='평균 이상'?'up':'dn'}">${esc(l.tag)}</span><p>${esc(l.text)}</p>${ev(l.evidence)}</div>`).join('')}</div>${PC?`<details class="fold"><summary>두 해 모두 확인된 조합 표 — 평균 이상 ${PC.up.filter(f=>f.both).length}개 · 평균 이하 ${PC.down.filter(f=>f.both).length}개 (TS 전체 26S ${pc1d(PC.avg_st)}% · 25S 마감 ${pc1d(PC.ly_avg_st)}%)</summary>${ctab(PC.up.filter(f=>f.both),'평균 이상')}${ctab(PC.down.filter(f=>f.both),'평균 이하')}</details>`:''}</div>`:'';
  window.__INNER=combo+'<div class="sec u7inner"><h3>이너 라벨 컬럼별 판단 — 그래픽 · 원단 무게·촉감 · 조직·신축·혼용 · 기능 · 형태</h3><p class="lead">26S와 25S 마감 판매율, 한국과 중국, 입고 1위 모델을 뺀 판매율, 라이프스타일·핏 라벨 조합별 결과를 함께 보고 판단했습니다. 워싱(WASHED)은 26S 모델 143개 중 141개가 X여서 판단하지 않았고, 입력 보완 사항은 PART 05 구성 점검에 있습니다.</p><div class="grid g2">'+ls.map(l=>{const g=GR[l.axis];const ch=(v,c)=>(v||[]).map(x=>`<span class="chip ${c}">${esc(x)}</span>`).join(' ');return `<div class="card"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="chip">${esc(g[0])}</span><b>${esc(l.axis_name||l.axis)}</b><span class="note">${esc(CT[l.certainty]||l.certainty||'')}</span></div><div class="note" style="margin:4px 0">컬럼: ${esc(g[1])}</div>${(l.winners||[]).length?`<div style="margin:4px 0">평균 이상 ${ch(l.winners,'up')}</div>`:''}${(l.losers||[]).length?`<div style="margin:4px 0">평균 이하 ${ch(l.losers,'dn')}</div>`:''}<p>${esc(l.finding)}</p>${ev(l.evidence)}</div>`}).join('')+'</div></div>'; } }
if(CORE&&!(A.labels||[]).length){const us=P.axes.filter(z=>z.usable!==false&&z.rows.some(r=>r.value!=='TBA'&&(r.cy_n>0||r.ny_n>0))).sort((p,q)=>(q.eta2_cy||0)-(p.eta2_cy||0));
 $('#labels').innerHTML=us.slice(0,8).map((a,k)=>`<div class="card"><div><b>${esc(a.name)}</b> <span class="note">라벨 기준 ${us.length}개 중 '값에 따라 판매율이 갈리는 정도'가 ${k+1}번째로 큼 · 26F 평균 판매율 ${pc1d(P.avg.cy_st_avg)}%</span></div>${idxChart(a)}</div>`).join('');}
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
const SER=[['mlb_26f_sale',`MLB ${SEc.sales||'26F'} 판매 비중`,'var(--s1)'],['mlb_27f_models',`MLB ${(SEc.base_label||SEc.plan||'27F')} RAW 모델 비중`,'var(--s2)'],['musinsa','무신사 비중','var(--s3)'],['instagram',igLb+' 비중','var(--s4)'],['competitors','경쟁사 비중(브랜드 평균)','var(--s5)'],['red','RED 비중(착장 아이템)','#e5484d'],['tmall','티몰 판매액 비중','#8e4ec6']].filter(s=>!['red','tmall'].includes(s[0])||(P.common||[]).some(c=>c[s[0]]));
const PCOM_=ISACC?(P.common||[]).filter(c=>!['핏','기장'].includes(c.axis)):P.common;   // 12/6 ACC: 의류 공통 기준(핏·기장) 묶음은 숨김
$('#common').innerHTML=(ISACC&&!PCOM_.length&&(P.common||[]).length)?'<p class="note">의류 공통 기준(핏·기장) 묶음은 ACC 에 맞지 않아 숨깁니다 — 시장과의 비교는 위 시장·경쟁사 카드와 아래 후기 표를 봅니다.</p>':PCOM_.map(c=>{const txt=(A.common_axes||[]).find(x=>x.axis===c.axis);
  return `<div class="card"><h3 style="margin-top:0">${esc(c.axis)}</h3>${txt?`<p>${esc(txt.text)}</p>`:''}
  <div class="legend">${SER.map(s=>`<span><i style="background:${s[2]}"></i>${s[1]}</span>`).join('')}</div><p class="note" style="margin:2px 0 6px">막대 = 각 출처 안에서 그 묶음이 차지하는 비중(%) · 묶음 이름 아래 = 그 묶음 MLB 모델의 판매율</p>
  ${(()=>{if(c.buckets.every(b=>c.mlb_26f_st[b]==null)) return `<p class="note" style="color:#b25000">MLB ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 모델 중 이 묶음(${c.buckets.map(esc).join('·')})에 해당하는 ${esc(c.axis)} 라벨이 없어 비교 표를 숨깁니다. ${esc(c.note||'')}</p>`; return '';})()}
  ${c.axis==='핏'?(()=>{const fa=P.axes.find(z=>z.key==='FIT_INFO1'); if(!fa) return ''; const OK=/^(SLIM|COMFORTABLE|REGULAR|SEMI OVER|OVER|MEGA OVER|LOOSE)$/i, rs=fa.rows.filter(r=>r.value!=='TBA'), T_=rs.reduce((s,r)=>s+(r.cy_n||0),0), M_=rs.filter(r=>OK.test(String(r.value).trim())).reduce((s,r)=>s+(r.cy_n||0),0); return T_&&M_/T_<0.8?`<p class="note" style="color:#b25000">묶음 아래 MLB 판매율은 ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 모델 ${T_}개 중 슬림·레귤러(Comfortable)·세미오버 이상(Semi Over·Over·Mega Over·Loose) 핏 ${M_}개만으로 계산했습니다(${rs.filter(r=>!OK.test(String(r.value).trim())&&r.cy_n).map(r=>esc(RV(r.value))).slice(0,4).join('·')} 등은 묶음 밖).</p>`:''})():''}
  ${c.buckets.every(b=>c.mlb_26f_st[b]==null)?'<div style="display:none">':''}<div class="gb">${c.buckets.map(b=>`<div class="lab">${esc(BKD(c.axis,b))}<div class="note">${c.mlb_26f_st[b]==null?`MLB ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 판매 없음`:`MLB ${esc(((P.meta||{}).seasons||{}).sales||'26F')} 판매율 ${pc1d(c.mlb_26f_st[b])}%`}</div></div><div class="bars">${SER.map(s=>{const v=(c[s[0]]||{})[b];
   return `<div class="bw"><div class="bar" style="width:${v==null?0:Math.max(.5,v)*0.8}%;background:${s[2]}" title="${s[1]} ${pc1d(v)}%"></div><span>${v==null?'–':pc1d(v)+'%'}</span></div>`}).join('')}</div>`).join('')}</div>${c.buckets.every(b=>c.mlb_26f_st[b]==null)?'</div>':''}
  <p class="note">${esc(c.note)}</p>${txt?ev(txt.evidence):''}</div>`}).join('');
// MARKET
const M=A.market||{};
$('#mkt').innerHTML=`${A.market?`<div class="grid g2"><div class="card"><h3 style="margin-top:0">한국</h3><p>${esc(M.korea&&M.korea.text)}</p>${ev(M.korea&&M.korea.evidence)}</div><div class="card"><h3 style="margin-top:0">중국</h3><p>${esc(M.china&&M.china.text)}</p>${ev(M.china&&M.china.evidence)}</div></div>
 <div class="card" style="margin-top:14px"><h3 style="margin-top:0">경쟁사 움직임</h3><div class="tw"><table class="cpx"><colgroup><col style="width:16%"><col style="width:9%"><col style="width:27%"><col style="width:18%"><col style="width:30%"></colgroup><tr><th>브랜드</th><th>지역</th><th style="text-align:left">무엇을 했나</th><th>수치</th><th style="text-align:left">MLB에 주는 의미</th></tr>${(M.competitors||[]).map(c=>`<tr><td><b>${esc(c.brand)}</b></td><td>${esc(c.region)}</td><td style="text-align:left;white-space:normal;min-width:220px">${esc(c.move)}</td><td style="white-space:normal">${esc(c.number)}</td><td style="text-align:left;white-space:normal;min-width:220px">${esc(c.so_what)}${ev(c.evidence)}</td></tr>`).join('')}</table></div></div>`:''}
 <h3>무신사 랭킹 상위 (${esc(P.musinsa.period&&P.musinsa.period.join(' ~ '))}, ${P.musinsa.weeks}주) — ${P.musinsa.mlb_n?`MLB 상품 ${P.musinsa.mlb_n}개(점수 ${P.musinsa.mlb_pct}%)`:'MLB 상품 없음'}</h3>
 <div class="gal">${P.musinsa.top.map(g=>`<a href="${esc(g.url)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(g.img)}" alt="" onerror="this.parentNode.style.display='none'">${esc(g.brand)}<div class="m">${esc(g.name).slice(0,38)}</div><div class="m">${fmt(g.price)}원 · 최고 ${g.best_rank}위 · ${g.weeks}주</div></a>`).join('')}</div>
 <h3>경쟁 브랜드 카탈로그</h3><div class="gal">${P.comp.brands.flatMap(b=>(b.samples||[]).slice(0,2).map(s=>`<a href="${esc(s.url)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(s.img)}" alt="" onerror="this.parentNode.style.display='none'">${esc(b.brand)}<div class="m">${esc(b.lifestyle)} · ${esc(s.name||'').slice(0,30)}</div></a>`)).join('')}</div>`;
// SNS
// 12/17 중국 시장 — RED · 티몰 (scripts/cn_market.py)
(()=>{const el=$('#cnm'); if(!el) return; const C=P.cn; if(!C){el.innerHTML='<p class="note">이 페이지는 RED·티몰 자료가 없습니다(티몰에 같은 카테고리 순위가 없거나 시즌 창과 겹치는 기간이 없음).</p>'; return;}
 const d8=x=>String(x||'').slice(5).replace('-','/'), W=C.window||[], R=C.red, T=C.tmall, LK=C.links||{};
 const part=(p)=>p&&W.length&&(p[0]>W[0]||p[1]<W[1])?` <span class="note" style="color:#b25000">(판매 시즌 창 ${d8(W[0])}~${d8(W[1])} 중 자료가 있는 기간만)</span>`:'';
 const bars=(rows)=>`<div class="tw"><table><tr><th style="text-align:left">값</th><th>비중</th></tr>${rows.map(r=>`<tr><td style="text-align:left">${esc(r[0])}</td><td><div class="bw"><div class="bar" style="width:${Math.max(.5,r[1]||0)*0.6}%;background:var(--s1)"></div><span>${pc1d(r[1])}%</span></div></td></tr>`).join('')}</table></div>`;
 let h='<div class="grid g2">';
 h+=`<div class="card"><h3 style="margin-top:0">RED(샤오훙수) 착장 게시물 ${LK.red?`<a class="note" href="${esc(LK.red)}" target="_blank" rel="noopener">RED 대시보드 ↗</a>`:''}</h3>`;
 if(R){h+=`<p>${d8(R.period[0])}~${d8(R.period[1])} 게시물 ${fmt(R.posts)}건(계정 ${fmt(R.authors)}개)${part(R.period)}</p><p class="note">디자인 타입별 게시물 비중(한 게시물에 여러 타입이 있으면 각각 셉니다)</p>${bars(R.terms.map(t=>[t.label+' · '+fmt(t.n)+'건',t.pct]))}`;
   if(R.fit) h+=`<p class="note" style="margin-top:8px">핏 — 착장 아이템 ${fmt(R.fit.n)}개 기준</p>${bars(Object.entries(R.fit.dist))}`;
   if(R.len) h+=`<p class="note" style="margin-top:8px">기장 — 착장 아이템 ${fmt(R.len.n)}개 기준</p>${bars(Object.entries(R.len.dist))}`;
 } else h+='<p class="note">시즌 창 안에 이 카테고리 RED 게시물이 없습니다.</p>';
 h+='</div>';
 h+=`<div class="card"><h3 style="margin-top:0">티몰 월간 판매 순위 ${LK.tmall?`<a class="note" href="${esc(LK.tmall)}" target="_blank" rel="noopener">티몰 순위 대시보드 ↗</a>`:''}</h3>`;
 if(T){h+=`<p>${esc(T.months.map(m=>+m.slice(5)+'월').join('·'))} 카테고리 전체 ${fmt(T.item_qty)}개 판매${part(T.period)}${T.joint_cap?' <span class="note">(티몰은 볼캡 구조를 나누지 않아 볼캡 전체 값)</span>':''}</p>`;
   h+=`<p class="note">MLB: ${T.mlb.n?`상위 20위 안 상품 ${T.mlb.n}개 · 합계 ${fmt(T.mlb.qty)}개 · 최고 ${T.mlb.best}위`:'월간 상위 20위 안에 없음'} · 상위 20위 상품 판매량이 많은 브랜드: ${T.brands.map(b=>esc(b.brand)+' '+fmt(b.qty)+'개').join(', ')}</p>`;
   (T.axes||[]).forEach(a=>{h+=`<p class="note" style="margin-top:8px">${esc(a.axis)} — 판매액 비중(라벨 있는 판매액 ${pc1d(a.coverage)}% 기준)</p>${bars(a.dist.map(x=>[x.label,x.pct]))}`;});
 } else h+='<p class="note">티몰에 이 카테고리 순위가 없거나 시즌 창과 겹치는 달이 없습니다.</p>';
 h+='</div></div>';
 if(T&&T.top.length) h+=`<h3>티몰 판매 상위 ${T.top.length}개 — ${esc(T.months.map(m=>+m.slice(5)+'월').join('·'))} 합계(판매액 순)</h3><div class="gal">${T.top.map(g=>`<a href="${esc(g.url)}" target="_blank" rel="noopener"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(String(g.photo||'').replace(/^http:/,'https:'))}" alt="" onerror="this.parentNode.style.display='none'">${esc(g.brand)}${g.mlb?' <b>(MLB)</b>':''}<div class="m">${fmt(g.qty)}개 · 평균 ${fmt(g.price)}위안 · 최고 ${g.best}위</div><div class="m">${[g.fit,g.len,g.life].filter(v=>v&&v!=='미상').map(esc).join(' · ')}</div></a>`).join('')}</div>`;
 h+=`<p class="note">출처: FNF.ORG_MLB_AX V_XHS_TREND_ITEM(RED, 디자인 신뢰도 0.70 이상 착장) · V_TMALL_RANKING_LABEL·V_TMALL_LABEL_SHARE(월간). 받은 시각 ${esc(String(C.pulled||'').slice(0,16).replace('T',' '))}. RED 사진은 검수분만 위 시장 비교 칸에 보입니다.</p>`;
 el.innerHTML=h;})();
const SN=A.sns||{};
$('#sns').innerHTML=`${A.sns?`<div class="card"><p>${esc(SN.text)}</p>${(SN.signals||[]).map(s=>`<p>· ${esc(s.text)}${ev(s.evidence)}</p>`).join('')}</div>`:''}
 ${(()=>{const D=P.sns.diverse||{}; if(!(D.posts||[]).length) return ''; const bc=D.band_counts||{}; return `<h3>게시물 — 계정당 1개, 팔로워 규모별로 고루 <span class="note" style="font-weight:400">계정 ${D.accounts||0}개 · ${Object.entries(bc).map(([k,v])=>`${k} ${v}`).join(' · ')} · 순서 = 팔로워 대비 반응률</span></h3>
 <p class="note" style="margin:-4px 0 8px">나노 1만 미만 · 마이크로 1만~10만 · 매크로 10만~30만 · 대형 30만~100만 · 메가 100만 이상</p>
 <div class="gal">${(D.posts||[]).map(t=>`<a href="${esc(t.url)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(t.img)}" alt="" onerror="this.parentNode.style.display='none'">@${esc(t.user)}<div class="m">${esc(t.band)} · 팔로워 ${fmt(t.followers)} · 반응률 ${t.rate??'–'}% · ${esc(t.date||'')}</div></a>`).join('')}</div>`})()}`;
// VOC
const V=A.voc||{};
/* R55: 대상 라벨 = 같은 모델 라벨값은 축이 다르면 ' × ', 같은 축 여러 값은 '·' (이미 × 조합이 든 목록은 ' · '로 나열) */
const LJ=L=>{ L=(L||[]).map(String); if(!L.length) return ''; if(L.some(x=>x.includes('×'))) return L.join(' · '); const AX=(P.meta||{}).label_axis||{}; const C=[]; let cur=null, last=null; L.forEach(x=>{ const k=AX[x]||('?'+x); if(cur&&k===last){ cur[cur.length-1].v.push(x); } else if(cur&&!cur.some(y=>y.k===k)){ cur.push({k,v:[x]}); } else { cur=[{k,v:[x]}]; C.push(cur); } last=k; }); return C.map(c=>c.map(y=>y.v.join('·')).join(' × ')).join(' · '); };   /* 순서대로: 축이 바뀌면 ' × ', 같은 축이 이어지면 '·', 이미 쓴 축이 다시 나오면 새 조합(' · ') */
const vact=v=>v.action?`<div class="vact" style="margin:4px 0 10px;padding:8px 10px;border-radius:8px;background:${v.action==='개선'?'#fff4ed':'#eef4ff'};font-size:13.5px"><b style="color:${v.action==='개선'?'#c2410c':'#1d4ed8'}">27F ${esc(v.action)}</b> ${esc(v.do||'')}${(v.labels||[]).length?`<div class="note">대상 라벨: ${esc(LJ(v.labels||[]))}</div>`:''}${(v.styles||[]).length?`<div class="note">대상 품번: ${(v.styles||[]).map(esc).join(' · ')}</div>`:''}</div>`:'';
$('#voc').innerHTML=`${A.voc?`<div class="grid g2"><div class="card"><h3 style="margin-top:0">중국 매장 VOC</h3>${(V.china||[]).length?'':'<p class="note">이 아이템은 중국 매장 VOC 자료가 없습니다.</p>'}${(V.china||[]).map(v=>`<p><span class="chip">${esc(v.theme)}</span>${esc(v.text)}${ev(v.evidence)}</p>${vact(v)}${pcards(v.products||[],'')}`).join('')}</div>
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
$('#lim').innerHTML=`<div class="grid g2"><div class="card">${(!CORE||(A.data_gaps||[]).length)?`<h3 style="margin-top:0">판단을 막은 데이터 공백</h3><ul>${(A.data_gaps||[]).map(x=>`<li>${esc(typeof x==='string'?x:((x||{}).text||''))}</li>`).join('')}</ul><h3>데이터 한계</h3>`:`<h3 style="margin-top:0">데이터 한계</h3>`}<ul class="note">${P.meta.limits.map(x=>((P.voc||[]).length||((P.cwvoc||{}).pos||[]).length||((P.cwvoc||{}).neg||[]).length)?x:String(x).replace(/→\s*중국 고객 의견은 지사 매장 조사 자료만 사용/,'→ 이 아이템은 지사 매장 조사도 없어 중국 VOC 자료 없음')).map(x=>`<li>${esc(String(x).replace(/KOR/g,'한국').replace(/CHN/g,'중국').replace(/TTL/g,'전체').replace(/SEA/g,'동남아').replace(/\['(\d{4}-\d{2}-\d{2})', '(\d{4}-\d{2}-\d{2})'\]/g,'$1~$2').replace(/([가-힣A-Za-z ]+)은\(는\) 전용 분석 축이 아직 없어 공통 축으로 계산\(슬롯1·2는 아이템마다 뜻이 다름, 가격대는 넓은 구간\)/,(m,nm)=>nm+' 전용 라벨 기준이 아직 없어 의류 공통 라벨 기준으로 계산했습니다(RAW의 아이템별 구분 칸 두 개는 아이템마다 뜻이 달라 쓰지 않았고, 가격대는 넓은 구간으로 묶었습니다)'))}</li>`).join('')}</ul></div>
 ${(!CORE||Object.keys(P.web).length)?`<div class="card"><h3 style="margin-top:0">웹 출처</h3><ol class="note" style="padding-left:20px;max-height:420px;overflow:auto">${Object.entries(P.web).map(([i,w])=>`<li value="${i}"><a href="${esc(w.u)}" target="_blank">${esc(w.t)}</a></li>`).join('')}</ol></div>`:''}</div>
 <p class="note">자료 묶음 ${esc(P.meta.built_at)}${A.analyst?` · 분석 ${esc(A.analyst)}`:''} · 판매 기준주 ${esc(P.meta.sales_week)}. 숫자는 자료 묶음에서 계산했고 AI는 인용만 합니다(검증기 통과).</p>`;
// ───── 이야기 순서: 현재 상황 → AI 판단 → 방향성 → 전략 ─────
const SK=s=>String(s||'').split(/[ ·]/)[0];
const ITN=t=>({'숨은 승자':'판매율 높으나 모델 수 적음','숨은 위험':'판매율 낮으나 모델 수 많음','시장 공백':'시장에는 있고 MLB에는 없음'})[t]||t;
const srcChip=s=>`<span class="src s-${esc(SK(s))}">${esc(s)}</span>`;
// 사진 하나: 이름·사진 주소에 MLB 품번이 있으면 스타일 카드 팝업, 아니면 원래 페이지 링크
function mlbCodeOf(x){const m=String((x.label||'')+' '+(x.img||'')+' '+(x.url||'')).match(/(?<![A-Za-z0-9])\d[A-Z]{3,4}[A-Z0-9]{4,6}(?![A-Za-z0-9])/g)||[]; return m.find(c=>P.styles[c])||null;}
function imgFig(x){const c=mlbCodeOf(x);if(!x.img&&!P.styles[c]?.img)return ''; if(c) return `<figure data-pc="${esc(c)}" title="${esc(c)} · 누르면 스타일 카드"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img||(P.styles[c]||{}).img||'')}" alt="" style="object-fit:cover" onerror="this.style.visibility='hidden'"><figcaption>${esc(x.label||'')}</figcaption></figure>`;
  return `<figure><a href="${esc(x.url||x.img)}" target="_blank"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" alt="" style="object-fit:cover" onerror="this.style.visibility='hidden'"></a><figcaption>${esc(x.label||'')}</figcaption></figure>`;}
const imgRow=(l,o)=>l&&l.length?`<div class="thumbs ${o&&o.lg?'lg':''}">${l.slice(0,(o&&o.max)||6).map(imgFig).join('')}</div>`:'';
const FULL={'자사 판매':['salesT','판매 전체 자료'],'지역':['regv','한국·중국 전체'],'라벨':['labels','라벨 효율 전체'],'한국 시장':['market','시장 전체 자료'],'중국 시장':['market','시장 전체 자료'],'경쟁사':['market','경쟁사 전체 자료'],'SNS':['snsS','SNS 전체 자료'],'RED':['cnm','RED·티몰 전체 자료'],'VOC':['vocS','VOC 전체 자료']};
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
 const pct=v=>{if(v==null)return '-';const d=Math.round((v-1)*100);return d===0?'판매율 평균과 같음':(d>0?`판매율 평균 대비 +${d}%`:`판매율 평균 대비 −${-d}%`)};
 if($('#trust3')) $('#trust3').innerHTML=`<div class="t3"><div class="tc"><div class="h"><span class="dot" style="background:#15803d"></span>조합 배분 — 어느 조합(라이프스타일 × 핏)에 모델을 더 둘지</div><div class="v">${T.comp_n}번 중 ${T.comp_wins}번</div><p>${PL.basis==='page'?'라벨 점수 계산(라벨 조합을 누르면 보이는 \'점수만 따르면\' 모델 수)은':(((P.meta.seasons||{}).plan||'')+' 구성은 코드가 라벨 점수로 계산했다.')} 같은 방법을 과거 두 시즌·MLB 의류 ${T.n_items}개 아이템에 돌렸을 때 실제 MD 구성보다 잘 팔린 라벨 조합에 모델을 더 실은 횟수다. 그렇게 했을 때 판매율 차이는 평균 ${T.comp_gain}%p 정도로 크지 않았다.</p></div>
 <div class="tc"><div class="h"><span class="dot" style="background:#d4a017"></span>라벨 강약 — 차이가 큰 것만</div><div class="v">${T.label_hit}%</div><p>평균과 15% 넘게 차이 난 라벨이 다음 시즌에도 평균 대비 높고 낮음이 같았던 비율. 차이가 작은 라벨은 판단에 쓰지 않는다.</p></div>
 <div class="tc"><div class="h"><span class="dot" style="background:#c2410c"></span>모델 하나하나 고르기</div><div class="v">${T.model_hit}%</div><p>동전 던지기(50%) 수준이라 빼는 품번은 'MD 확인 후보'다. 이 아이템만 보면 ${T.own.map(o=>`${o.train}→${o.test}는 ${o.ai>o.md+0.005?'점수가 나았다':(o.ai<o.md-0.005?'MD가 나았다':'비겼다')}`).join(', ')}.</p></div></div>`;
 const LS=[...new Set(PL.cells.map(c=>c.lifestyle))], FG0=['슬림','레귤러','여유(세미오버+)','경량','스탠다드','헤비'], FT=[...new Set(PL.cells.map(c=>c.fit))], FG=FT.every(f=>FG0.includes(f))?FG0.filter(f=>FT.includes(f)):FT.sort((x,y)=>PL.cells.filter(c=>c.fit===y).reduce((s,c)=>s+c.now+c.rec,0)-PL.cells.filter(c=>c.fit===x).reduce((s,c)=>s+c.now+c.rec,0));   /* 12/9 하의·스커트는 RAW 핏(Wide·A Line…) — 묶음 이름만 그리면 판이 빈다 */
 const cellOf={}; PL.cells.forEach(c=>cellOf[c.lifestyle+'|'+c.fit]=c);
 const wmed=a=>{a=a.filter(x=>x[0]&&x[1]).sort((p,q)=>p[0]-q[0]); if(!a.length) return null; const h=a.reduce((s,x)=>s+x[1],0)/2; let c=0; for(const x of a){c+=x[1]; if(c>=h) return x[0]} return a[a.length-1][0]};
 const tagOf=r=>{r=(r||[]).map(s=>[P.styles[s.code],s.sale]).filter(x=>x[0]); if(!r.length) return null; const k=wmed(r.map(([s,w])=>[s.tp,w])), c=wmed(r.map(([s,w])=>[s.tpc,w])); if(!k&&!c) return null; return [k?(Math.round(k/1000)/10)+'만원':'–', c?Math.round(c).toLocaleString()+'위안':'–']};
 const col=c=>{const v=c.rel26; if(!c.judged||v==null) return '#fafaf8'; return v>=1?`color-mix(in srgb,#16a34a ${Math.min(30,(v-1)*90)}%,#fff)`:`color-mix(in srgb,#ea580c ${Math.min(30,(1-v)*70)}%,#fff)`;};
 if($('#grid3')) $('#grid3').innerHTML=`<div class="card"><h3 style="margin-top:0">라벨 조합별 구성 — 27F RAW → ${PL.basis==='page'?'제안 구성':'점수 구성안'} <span class="note" style="font-weight:400">라이프스타일 × ${PL.cells.some(c=>c.fit==='경량')?'중량':'핏'} · 라벨 조합을 누르면 계산 근거</span></h3>
  <p class="note" style="margin:0 0 10px">${PL.basis==='page'?`27F RAW ${PL.raw_n}개 → 제안 ${PL.total}개. 라벨 조합마다 모델 수와 구성에서 제외하는 품번은 맨 위 제안·모델 목록과 같습니다. 라벨 조합을 누르면 판매 비중대로만 나눴을 때의 모델 수도 함께 봅니다. 라벨 조합 색은 26F 판매율(초록 = 판매율 평균 이상, 주황 = 평균 미만). 적정 TAG = 그 라벨 조합에서 잘 팔린 26F 모델의 판매량 가중 중앙 TAG(한국 원 · 중국 위안).</p>`:`27F RAW ${PL.raw_n}개 → 점수 구성안 ${PL.total}개(전략서 규모). 점수 구성안은 판매·시장 점수만으로 코드가 계산한 출발점이고, 최종 제안은 맨 위 큰 전략입니다${PL.total_alt?` · 전략서 2차안 ${PL.total_alt}개는 참고`:''}. 라벨 조합 색은 26F 판매율(초록 = 판매율 평균 이상, 주황 = 평균 미만). 점수 구성안 수는 27F RAW에서 점수 목표(판매 비중대로 나눈 모델 수)까지 차이의 절반만 옮긴 값입니다. 적정 TAG = 그 라벨 조합에서 잘 팔린 26F 모델의 판매량 가중 중앙 TAG(한국 원 · 중국 위안).</p>`}
  <div class="g3" style="grid-template-columns:110px repeat(${LS.length},1fr)"><div></div>${LS.map(l=>`<div class="mxh">${esc(l)}</div>`).join('')}
  ${FG.map(f=>`<div class="mxh" style="text-align:left;align-self:center">${f}</div>`+LS.map(l=>{const c=cellOf[l+'|'+f]; if(!c) return '<div class="cl na"><div class="sc">모델·판매 없음</div></div>'; const ch=c.rec-c.now;
   const tg=tagOf(c.ref26); return `<div class="cl" data-c3="${esc(l+'|'+f)}" style="background:${col(c)}"><div class="n">${c.now} → ${c.rec}<small> ${ch?(ch>0?'+'+ch:ch):''}</small></div>${tg?`<div class="tg">적정 TAG 한국 ${tg[0]} · 중국 ${tg[1]}</div>`:''}<div class="sc">${c.judged?(c.n26?`26F 모델 ${c.n26}개 · 판매 비중 ${c.share26}% · ${pct(c.rel26)}`:`26F 모델 없음 · 25F 판매 ${c.share25}%`):(c.market&&!c.now?'시장 추가 모델 · 판매 이력 없음':PL.basis==='page'?'판매 이력 없음(제안 = 전략서·모델 목록)':'판매 이력 없음(MD 구성 그대로)')}</div></div>`}).join('')).join('')}</div></div>`;
 document.addEventListener('click',e=>{const t=e.target.closest('[data-c3]'); if(!t) return; const c=cellOf[t.dataset.c3];
  const h=`<h2 style="margin-top:0">${esc(c.lifestyle)} × ${esc(c.fit)}</h2><p>26F ${c.n26}개 → 27F RAW ${c.now}개 → <b>${PL.basis==='page'?'제안':'점수 구성안'} ${c.rec}개</b>${c.judged?` (판매 비중대로만 나누면 ${c.target}개)`:''}</p>${c.judged?`<table><tr><th>근거</th><th class="n">값</th></tr><tr><td>26F 판매 비중 · 판매율</td><td class="n">${c.share26}% · ${pct(c.rel26)}</td></tr><tr><td>25F 판매 비중 · 판매율</td><td class="n">${c.share25}% · ${pct(c.rel25)}</td></tr><tr><td>26F 모델 1개당 판매 비중</td><td class="n">${c.n26?(c.share26/c.n26).toFixed(1)+'%':'-'}</td></tr><tr><td>시장 배수(핏 시장 수요 ÷ MLB 27F RAW 비중, 0.85~1.15 · 중량 라벨 조합은 1.00)</td><td class="n">${c.market!=null?c.market.toFixed(2):'-'}</td></tr><tr><td><b>수요 몫</b> = 판매 비중(26F 60%·25F 40%) × 판매율 × 시장 배수</td><td class="n"><b>${c.demand_share}%</b></td></tr></table>`:'<p>'+(PL.basis==='page'?'25F·26F에 이 라벨 조합 판매가 없어 점수로 판단하지 않고, 맨 위 제안(전략서·모델 목록)의 모델 수와 같게 둡니다.':'25F·26F에 이 라벨 조합 판매가 없어 판단하지 않고 MD 구성 그대로 둔다.')+'</p>'}
  ${(c.ref26||[]).length?`<h3>26F 이 라벨 조합에서 잘 팔린 MLB 모델</h3>${c.ref26.map(s=>`<p style="margin:4px 0">${esc(s.name)} <span class="note">${esc(s.code)}</span> — 판매율 ${s.st}% · 판매 ${Number(s.sale).toLocaleString()}pcs</p>`).join('')}`:''}`;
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
 <div class="tw"><table class="nwx"><colgroup><col style="width:9%"><col style="width:9%"><col style="width:31%"><col style="width:31%"><col style="width:10%"><col style="width:10%"></colgroup><tr><th>지역</th><th>언제</th><th style="text-align:left">무슨 일</th><th style="text-align:left">MLB에 뜻하는 것</th><th>반영된 결정</th><th>출처</th></tr>${nw.slice().sort((a,b)=>RG.indexOf(a.region)-RG.indexOf(b.region)).map(x=>`<tr><td><b>${esc(x.region)}</b><div class="note">${esc(x.topic||'')}</div></td><td style="white-space:nowrap">${esc(x.date||'')}</td><td style="text-align:left;white-space:normal;min-width:260px">${esc(x.fact)}</td><td style="text-align:left;white-space:normal;min-width:240px"><b>${esc(x.meaning)}</b></td><td>${(x.links||[]).map(l=>`<a href="#${esc(l)}">${esc(idName(l))}</a>`).join('<br>')}</td><td>${lk(x.evidence)}</td></tr>`).join('')}</table></div>
 <div style="margin-top:8px"><a class="note" style="color:var(--blue)" href="#market">경쟁사 움직임·전체 출처 목록 →</a></div></details>`;})();
if(SIT&&$('#sit')) $('#sit').innerHTML=`<div class="grid g2">${(SIT.points||[]).map((p,i_)=>{const at=axisTable(p.evidence), fl=FULL[p.source];
  const codes=(p.products&&p.products.length?p.products:(['자사 판매','지역','라벨'].includes(p.source)?codesFromEv(p.evidence):[]));
  const right=(codes.length?pcards(codes,'MLB 상품 · 누르면 스타일 카드'):'')+mcards(p.cites,'문장에 나온 시장 상품 · 누르면 원래 페이지')+((p.cites||[]).length?'':imgRow(p.images,{max:codes.length?4:6,lg:!codes.length}));
  return `<div class="card pt" id="sit-${i_}"><div>${srcChip(p.source)}</div><div class="tt">${esc(p.title)}</div>
  <div class="cols"><div>${(p.keys||[]).length?`<div class="keys">${p.keys.map(k=>`<div><b>${esc(ktag(k))}</b><span>${esc(k.text)}</span></div>`).join('')}</div>`:''}<div>${esc(p.text)}</div>${p.why?`<div style="background:var(--chip);border-left:4px solid var(--blue);border-radius:10px;padding:8px 12px;font-size:14.5px;margin-top:10px;line-height:1.6"><b>왜?</b> ${esc(p.why)}</div>`:''}${(p.numbers||[]).length?`<div class="nums">${p.numbers.map(n=>`<div><div class="l">${esc(n.label)}</div><div class="v">${esc(n.value)}</div><div class="c">${esc(n.compare||'')}</div></div>`).join('')}</div>`:''}</div>
  <div>${right}</div></div>
  ${(p.detail||[]).length?`<details class="sitd"><summary>자세한 근거 보기 (${p.detail.length})</summary><div>${p.detail.map(d=>`<p style="margin:0 0 6px">${esc(d)}</p>`).join('')}</div></details>`:''}${at?`<details class="evt"><summary>라벨별 판매 숫자 보기</summary>${at}</details>`:''}${ev(p.evidence)}
  ${fl?`<div><a class="note" style="color:var(--blue)" href="#${fl[0]}">${fl[1]} →</a></div>`:''}</div>`}).join('')}</div>`;
""" + SIDE_TOGGLE_JS + r"""
// 보고서 배치: 판매 쪽 카드(자사 판매·지역·라벨)는 1장, 시장 쪽은 3장으로
(function(){const A1=['자사 판매','지역','라벨']; const a=$('#sitA'), b=$('#sitB'); if(!a||!b) return;
  const ga=document.createElement('div'), gb=document.createElement('div'); ga.className=gb.className='grid g2'; a.appendChild(ga); b.appendChild(gb);
  document.querySelectorAll('#sit .card.pt').forEach(c=>{const t=(c.querySelector('.src')||{}).textContent||''; (A1.includes(t.trim())?ga:gb).appendChild(c);});})();
(function(){ const AR=(DIR&&DIR.answer_refs)||{}; if($('#ovDir')&&DIR) $('#ovDir').innerHTML=`<div class="w2"><div class="tx">${DIR.headline?`<p style="margin:0 0 8px;font-size:15px;line-height:1.65">${esc(DIR.headline)}</p>`:''}${AR.why?`<p style="margin:0 0 8px;font-size:14.5px;line-height:1.6">${esc(AR.why)}</p>`:''}${DIR.giveup?`<p class="note" style="margin:0"><b>하지 않는 것</b> ${esc(DIR.giveup)}</p>`:''}</div><div class="im">${pcards((AR.products||[]).slice(0,4),'MLB 26F — 이 방향을 보여 주는 상품')}${mcards((AR.cites||[]).slice(0,4),'시장·경쟁사·SNS 참고 상품')}</div></div>`;
  const LN=(STG&&STG.lines)||[]; if($('#ovLines')&&LN.length) $('#ovLines').innerHTML=(A.verdict&&A.verdict.because?`<p style="margin:0 0 10px;font-size:14.5px;line-height:1.6;color:var(--ink2)">${esc(A.verdict.because)}</p>`:'')+LN.map(x=>`<div class="ln2"><div class="hd"><span class="vv ${esc(x.verdict)}">${esc(x.verdict)}</span> <b>${esc(x.line)}</b><b class="ct">${esc((x.plan||{}).models_now)} → ${esc((x.plan||{}).models_reco)}개</b></div>${x.why?`<div class="wy">${esc(x.why)}</div>`:''}<div class="th">${(x.products||[]).filter(c=>P.styles[c]).slice(0,4).map(pcard).join('')}${(x.cites||[]).filter(i=>(P.market||{})[i]).slice(0,3).map(mcard).join('')}</div></div>`).join('')+`<p class="note" style="margin:8px 0 0">자세한 전략은 <a href="#c5">5장</a>, 빼고 넣는 모델은 <a href="#c6">6장</a></p>`;
  const GL=A.glossary||[]; if($('#gloss')&&GL.length){const by={}; GL.forEach(g=>{(by[g.axis]=by[g.axis]||[]).push(g)});
   $('#gloss').innerHTML=`<div class="tw"><table class="gl"><colgroup><col style="width:14%"><col style="width:22%"><col style="width:64%"></colgroup><tr><th>분류</th><th>값</th><th>뜻</th></tr>${Object.entries(by).map(([ax,l])=>l.map((g,i)=>`<tr>${i===0?`<td rowspan="${l.length}"><b>${esc(ax)}</b></td>`:''}<td><b>${esc(g.value)}</b></td><td>${esc(g.means)}</td></tr>`).join('')).join('')}</table></div>`;}})();
// 판매량 변화 나눠 보기
(function(){const CD=P.change_decomp, RW=P.recent_weeks; if(!CD||!$('#decomp'))return; const LA=(STG&&STG.lines_axis)||'PRDT_WEIGHT';
  const ax=CD.axes.find(a=>a.key===LA)||CD.axes[0], rw=RW&&(RW.axes.find(a=>a.key===ax.key)); const t=CD.total, n=v=>v==null?'–':Math.round(v).toLocaleString(), sg=v=>v==null?'–':(v>0?'+':'')+Math.round(v).toLocaleString();
  const RN={TTL:'전체',KOR:'한국',CHN:'중국'};
  $('#decomp').innerHTML=`<div class="card" style="margin-top:14px"><h3 style="margin-top:0">판매량 변화 나눠 보기 <span class="note" style="font-weight:400">작년 같은 주와 비교 · 물량을 바꿔서 생긴 변화와, 같은 물량에서 더·덜 팔려서 생긴 변화로 나눔</span></h3>
  <div class="tw"><table><tr><th style="text-align:left">지역</th><th>작년 같은 주</th><th>올해</th><th>변화</th><th>물량을 바꿔서<br>생긴 변화</th><th>같은 물량에서<br>더·덜 팔려서</th><th>판매율</th><th>이번 주 한 주<br>(작년 같은 주)</th></tr>
  ${['TTL','KOR','CHN'].map(r=>{const x=t[r];return `<tr><td style="text-align:left"><b>${RN[r]}</b></td><td>${n(x.ly_sale)}</td><td>${n(x.cy_sale)}</td><td><b class="${x.diff<0?'n':'p'}">${sg(x.diff)}</b></td><td>${sg(x.stor_effect)}</td><td>${sg(x.rate_effect)}</td><td>${pc1d(x.ly_st)}% → ${pc1d(x.cy_st)}%</td><td>${n(x.cy_wk)} (${n(x.ly_wk)})</td></tr>`}).join('')}</table></div>
  <h4 style="margin:14px 0 6px">${esc(ax.name)}별</h4><div class="tw"><table><tr><th style="text-align:left">${esc(ax.name)}</th><th>모델 수<br>작년→올해</th><th>판매 변화</th><th>물량을 바꿔서</th><th>같은 물량에서<br>더·덜 팔려서</th><th>판매율</th><th>한국 판매율</th><th>중국 판매율</th><th>누적 판매<br>중 비중</th><th>이번 주 판매<br>중 비중</th>${rw?'<th>최근 3주<br>2주 전→1주 전→이번 주</th>':''}</tr>
  ${ax.rows.map(r=>{const w=rw&&rw.rows.find(z=>z.value===r.value);return `<tr><td style="text-align:left;white-space:nowrap"><b>${esc(RV(r.value))}</b></td><td>${r.ly_n}→${r.cy_n}</td><td><b class="${r.TTL.diff<0?'n':'p'}">${sg(r.TTL.diff)}</b></td><td>${sg(r.TTL.stor_effect)}</td><td>${sg(r.TTL.rate_effect)}</td><td>${r.TTL.ly_st==null?'–':pc1d(r.TTL.ly_st)+'%'} → ${pc1d(r.TTL.cy_st)}%</td><td>${r.KOR.ly_st==null?'–':pc1d(r.KOR.ly_st)+'%'} → ${pc1d(r.KOR.cy_st)}%</td><td>${r.CHN.ly_st==null?'–':pc1d(r.CHN.ly_st)+'%'} → ${pc1d(r.CHN.cy_st)}%</td><td>${pc1d(r.TTL.sale_share)}%</td><td><b>${pc1d(r.TTL.wk_share)}%</b></td>${rw?`<td>${w?`<span style="white-space:nowrap">${n(w.TTL.wk2)}→${n(w.TTL.wk1)}→<b>${n(w.TTL.wk)}</b></span><div class="note" style="white-space:nowrap">한국 ${n(w.KOR.wk2)}→${n(w.KOR.wk1)}→${n(w.KOR.wk)}</div><div class="note" style="white-space:nowrap">중국 ${n(w.CHN.wk2)}→${n(w.CHN.wk1)}→${n(w.CHN.wk)}</div>`:'–'}</td>`:''}</tr>`}).join('')}</table></div>
  <p class="note" style="margin:6px 0 0">물량을 바꿔서 = (올해 입고 − 작년 입고) × 작년 판매율. 같은 물량에서 더·덜 팔려서 = 올해 입고 × (올해 판매율 − 작년 판매율). 두 값을 더하면 판매 변화.</p></div>`;})();
// 라인별 전략 · DNA
(function(){const LN=STG&&STG.lines; if(LN&&LN.length&&$('#lines')) $('#lines').innerHTML=`<div class="grid" style="gap:14px;margin-bottom:14px">${LN.map(x=>{const p=x.plan||{};return `<div class="card lnc">
  <div class="lh"><div><b style="font-size:19px">${esc(x.line)}</b> <span class="vv ${esc(x.verdict)}">${esc(x.verdict)}</span> <span class="note">27F RAW 대비</span>${x.dna?`<div class="note" style="margin-top:4px">MLB DNA · ${esc(x.dna)}</div>`:''}</div><div class="mn"><span class="note">27F RAW → 제안 모델 수</span><b>${esc(p.models_now)} → ${esc(p.models_reco)}개</b></div></div>
  <div class="lg2"><div><div class="k">지금${(P.meta.seasons||{}).sales_closed?' (마감 기준)':' (최근 3주 포함)'}</div><div>${esc(x.now)}</div></div><div><div class="k">왜</div><div>${esc(x.why)}</div></div></div>
  <div class="lg3"><div><div class="k">사양</div><div>${esc(p.spec)}</div></div><div><div class="k">가격</div><div>${esc(p.price)}</div></div><div><div class="k">물량</div><div>${esc(p.volume||'')}</div></div><div><div class="k">언제</div><div>${esc(p.timing)}</div></div><div><div class="k">한국 · 중국</div><div>${esc(p.region)}</div></div></div>
  ${traceHtml(x.trace)}${mcards(x.cites,'이 라인과 비교한 시장 상품 · 누르면 원래 페이지')}${pcards(x.products,'이 라인에 나온 MLB 상품 · 누르면 스타일 카드')}${ev(x.evidence)}</div>`}).join('')}</div>`;
  const DF=DIR&&DIR.dna_fit; if(DF&&DF.length&&$('#dnafit')) $('#dnafit').innerHTML=`<div class="dna3"><div class="h">DNA 축</div><div class="h">DNA가 말하는 것</div><div class="h">26F 판매·시장이 보여 준 것</div><div class="h">그래서 27F는</div>
  ${DF.map(x=>`<div class="ax">${esc(x.axis)}</div><div class="q">${esc(x.dna_says||'')}</div><div>${esc(x.sales_shows||x.how||'')}</div><div><b>${esc(x.plan_27f||'')}</b>${(x.products||[]).length?`<div style="margin-top:8px">${pcards(x.products,'')}</div>`:''}</div>`).join('')}</div>
  <p class="note" style="margin:8px 0 0">DNA = MLB 브랜드 DNA 큰 방향성(회장님 주간회의 W24~W40 요약). 세 항목을 나란히 보여 줍니다.</p>${DF.map(x=>ev(x.evidence,{label:esc(x.axis)+' 근거'})).join('')}`;})();
// 한국·중국 대조
(function(){const RV=SIT&&SIT.region_view, RC=P.region_compare, BR=P.brand_region; if(!$('#regv')||(!RV&&!RC))return;
  const Q=[['둘 다 강함','both','q1','한국·중국 모두 판매율이 지역 평균의 1.10배 이상'],['한국만 강함','korea','q2','한국만 판매율이 지역 평균의 1.10배 이상'],['중국만 강함','china','q3','중국만 판매율이 지역 평균의 1.10배 이상'],['둘 다 약함','weak','q4','한국·중국 모두 판매율이 지역 평균의 0.90배 이하']];   /* 첫 값 = 팩 region_compare.rows[].quad 키(바꾸지 않는다), 넷째 값 = 화면 표시 */
  const f2=v=>v==null?'–':(+v).toFixed(2), sm1=x=>{const a=(x.kor_n||0)<=1, b=(x.chn_n||0)<=1; return a&&b?'두 지역 모두 판매 모델 1개뿐':(a?'한국은 판매 모델 1개뿐':(b?'중국은 판매 모델 1개뿐':'판매 모델 1개뿐'))}; const lv=q=>{const sn=new Set(); return (RC&&RC.rows||[]).filter(x=>{const k=[x.quad,x.kor_st,x.chn_st,x.kor_n,x.chn_n].join('|'); if(x.quad!==q||sn.has(k))return false; sn.add(k); return true}).slice(0,6).map(x=>`<span><b>${esc(x.axis_name)} · ${esc(x.value)}</b><br><i>한국 ${pc1d(x.kor_st)}% (한국 평균의 ${f2(RIX(x.kor_st,'KOR',x.kor_idx))}배) · 중국 ${pc1d(x.chn_st)}% (중국 평균의 ${f2(RIX(x.chn_st,'CHN',x.chn_idx))}배)${x.small_sample?' · '+sm1(x):''}</i></span>`).join('')};
  const T=BR&&BR.this, B=BR&&BR.brand;
  $('#regv').innerHTML=`<div class="card" style="margin-top:14px"><h3 style="margin-top:0">한국 vs 중국 — 같은 것과 다른 것</h3>${RV&&RV.headline?`<p style="font-size:17px;font-weight:600;margin:0 0 12px">${esc(RV.headline)}</p>`:''}
  <div class="rq">${Q.map(([q,k,cl,h])=>`<div class="${cl}"><h4>${h}</h4>${RV&&RV[k]?`<div class="t">${esc(RV[k])}</div>`:''}<div class="lv">${lv(q)||(RV&&RV[k]?'':'<span><i>이 분류에 해당하는 라벨값 없음</i></span>')}</div></div>`).join('')}</div>
  ${RC?`<p class="note" style="margin:10px 0 0">${esc(String(RC.rule||'').replace(/강함 = /,'분류 기준: 판매율이 ').replace(/, 약함 = /,' 또는 '))} · 한국 평균 ${pc1d(RC.kor_avg)}% · 중국 평균 ${pc1d(RC.chn_avg)}%</p>`:''}
  ${T&&B&&ISACC&&!((BR.n_items||0)>1)?`<p class="note" style="margin:10px 0 0">MLB 전체와 비교: 비교할 ACC 전체 자료 없음. ${RV&&RV.growth?esc(RV.growth):''}</p>`:''}${T&&B&&!(ISACC&&!((BR.n_items||0)>1))?`<div class="tw" style="margin-top:12px"><table><tr><th style="text-align:left">MLB 전체와 비교</th><th>중국 판매 비중</th><th>한국 판매량<br>작년 같은 주 대비</th><th>중국 판매량<br>작년 같은 주 대비</th></tr>
   <tr><td style="text-align:left"><b>${esc(P.meta.item)}</b></td><td>${pc1d(T.chn_share)}%</td><td><b class="${(T.kor_sale_vs_ly||0)>=(B.kor_sale_vs_ly||0)?'p':'n'}">${pc1d(T.kor_sale_vs_ly)}%</b></td><td><b class="${(T.chn_sale_vs_ly||0)>=(B.chn_sale_vs_ly||0)?'p':'n'}">${pc1d(T.chn_sale_vs_ly)}%</b></td></tr>
   <tr><td style="text-align:left">MLB ${ISACC?'ACC':'의류'} 전체</td><td>${pc1d(B.chn_share)}% <span class="note">(아이템 중간값 ${pc1d(BR.chn_share_median)}%)</span></td><td>${pc1d(B.kor_sale_vs_ly)}%</td><td>${pc1d(B.chn_sale_vs_ly)}%</td></tr></table></div>
   <p class="note" style="margin:6px 0 0">MLB는 대부분 아이템의 판매가 중국에 몰려 있어, 중국 비중은 ${esc(P.meta.display_name||((P.meta.item_name||'').split(' (')[0])||P.meta.item)}만의 특징이 아닙니다(MLB ${ISACC?'ACC':'의류'} ${BR.n_items}개 아이템 중 중국 판매 비중이 ${BR.chn_share_rank}번째로 높음). ${RV&&RV.growth?esc(RV.growth):''}</p>`:''}
  ${P.region_top?`<div class="grid g2" style="margin-top:14px"><div class="rtK">${pcards((P.region_top.KOR||[]).map(x=>x.part_cd),'한국 판매량 상위')}</div><div class="rtC">${pcards((P.region_top.CHN||[]).map(x=>x.part_cd),'중국 판매량 상위')}</div></div>`:''}
  ${RV?mcards(RV.cites,'지역별로 고객이 산 시장 상품'):''}${RV&&RV.evidence?ev(RV.evidence):''}</div>`;})();
if((A.insights||[]).length&&$('#ins')) $('#ins').innerHTML=`<div class="grid g2">${A.insights.map(x=>`<div class="card pt" id="${esc(x.id)}"><div>${/^I\d+$/.test(String(x.id))?`<span class="chip">AI 판단 ${esc(String(x.id).slice(1))}</span> `:''}<span class="chip">${esc(ITN(x.type))}</span> <span class="conf c-${esc(x.confidence)}">확신 ${esc(x.confidence)}</span></div>
  <div class="tt">${esc(x.title)}</div>
  <dl class="ins"><dt>그래서</dt><dd class="cc">${esc(x.conclusion)}</dd><dt>관찰</dt><dd>${esc(x.observe)}</dd></dl>
  <details class="evt"><summary>해석과 반론 보기</summary><dl class="ins" style="margin-top:8px"><dt>해석</dt><dd>${esc(x.interpret)}</dd><dt>반론</dt><dd>${esc(x.counter)}</dd></dl></details>
  <div><span class="note">근거 자료 </span>${(x.sources||[]).map(srcChip).join(' ')}${x.confidence_why?`<span class="note"> · 확신 ${esc(x.confidence||'')}인 이유: ${esc(x.confidence_why)}</span>`:''}</div>
  ${thumbs(x.styles,{max:6})}${mcards(x.cites,'말한 시장 상품')}${(x.cites||[]).length?'':imgRow(x.images,{max:5})}${ev(x.evidence)}</div>`).join('')}</div>`;
const SUPK=['자사 판매','한국 시장','경쟁사','SNS','VOC','전략·회의'], SGI={'같은 방향':'✓ 일치','반대':'✕ 반대','엇갈림':'△ 엇갈림','자료 없음':'– 자료 없음'};
if(DIR&&$('#dir')){ const its=DIR.items||[];
 $('#dir').innerHTML=`<div class="card" style="margin-bottom:14px"><div style="font-weight:700;font-size:20px;line-height:1.4;margin-bottom:10px">${esc(DIR.headline)}</div>
  ${(DIR.logic||[]).length?`<ul class="lg2">${DIR.logic.map(x=>`<li><div>${srcChip(x.source)}</div><div>${esc(x.text)}${ev(x.evidence,{label:'숫자'})}</div></li>`).join('')}</ul>`:''}
  ${DIR.giveup?`<p style="margin:12px 0 14px"><span class="chip a-축소">하지 않는 것</span> ${esc(DIR.giveup)}</p>`:''}
  <div class="tw"><table class="dov"><tr><th>DNA·회의 항목</th>${SUPK.map(k=>`<th>${k}</th>`).join('')}</tr>${its.map(d=>`<tr><td><a href="#${esc(d.id)}" style="color:var(--ink)"><span class="chip">${esc(d.move)}</span><b>${esc(d.title)}</b></a></td>${SUPK.map(k=>{const v=(d.support||{})[k]||{};const g=SK(v.sign||'자료');return `<td><span class="sg g-${esc(g)}">${esc((SGI[v.sign]||'–').split(' ')[0])}</span></td>`}).join('')}</tr>`).join('')}</table></div>
  <p class="note" style="margin:8px 0 0">✓ 일치 · ✕ 반대 · △ 엇갈림 · – 자료 없음. DNA·회의 항목마다 여섯 가지 자료를 모두 대조했습니다.</p></div>
  <div class="grid">${its.map(d=>`<div class="card pt" id="${esc(d.id)}"><div><span class="chip a-${d.move==='줄인다'?'축소':(d.move==='지킨다'?'유지':(d.move==='나눈다'?'점검':'확대'))}">${esc(d.move)}</span></div>
   <div class="tt">${esc(d.title)}</div><div>${esc(d.text)}</div>
   <div class="sup">${SUPK.map(k=>{const v=(d.support||{})[k]||{sign:'자료 없음'};const g=SK(v.sign);return `<div class="g-${esc(g)}"><div class="h"><span>${k}</span><span class="sg g-${esc(g)}">${esc((SGI[v.sign]||'').split(' ').slice(1).join(' '))}</span></div>${esc(v.text||'')}${ev(v.evidence,{label:'숫자'})}</div>`}).join('')}</div>
   ${pcards(d.products,'이 항목에 해당하는 MLB 상품')}${mcards(d.cites,'이 항목에 해당하는 시장 상품')}${(d.cites||[]).length?'':imgRow(d.images,{max:6})}
   ${(d.plan_ids||[]).length?`<div><div class="lbl">이 항목을 반영한 제안</div>${d.plan_ids.map(id=>{const p=PL[id];return p?`<div class="rel" style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span class="chip a-${esc(p.action)}">${esc(({확대:"모델 수 늘림",축소:"모델 수 줄임",점검:"사양 변경 · 확인",신규:"신규 추가"})[p.action]||p.action)}</span><a href="#${esc(id)}" style="color:var(--ink);font-weight:600">${pname(p)}</a>${chg(id)}</div>`:''}).join('')}</div>`:''}</div>`).join('')}</div>`; }
if(STG&&$('#stg')){ const RMS=new Set((B.steps||[]).flatMap(s=>s.remove||[])), RC={핵심:'#1d1d1f',성장:'var(--blue)',시험:'#b25000',정리:'#d70015'}, RO=['핵심','성장','시험','정리'];
 const pf=(STG.portfolio||[]).map(x=>{const st=x.styles||[],keep=st.filter(c=>!RMS.has(c));return Object.assign({},x,{now:st.length,reco:keep.length+(x.add_names||[]).length,out:st.filter(c=>RMS.has(c))})}).sort((a,b)=>RO.indexOf(a.role)-RO.indexOf(b.role));
 const tot=(k,r)=>pf.filter(x=>x.role===r).reduce((a,x)=>a+x[k],0), all=k=>pf.reduce((a,x)=>a+x[k],0);
 const bar=k=>`<div class="pfbar">${RO.map(r=>tot(k,r)?`<div style="background:${RC[r]};flex:${tot(k,r)}">${r==="정리"?"제외":r} ${tot(k,r)}</div>`:'').join('')}</div>`;
 const R2=STG.region||{}, PR=STG.price||{}, CM=STG.color_material||{};
 $('#stg').innerHTML=`<div class="card"><h3 style="margin-top:0">역할별 구성 <span class="note" style="font-weight:400">모든 모델을 역할 하나에 배정했습니다</span></h3>
  <p class="note" style="margin:0 0 6px">숫자는 '${esc(((P.meta||{}).seasons||{}).base_label||((P.meta||{}).seasons||{}).plan||'')} RAW 모델 수 → 구성에서 제외하는 모델을 빼고 신규 추가 모델을 더한 제안 모델 수'입니다.</p><div class="lbl">${esc(((P.meta||{}).seasons||{}).base_label||((P.meta||{}).seasons||{}).plan||'')} RAW ${all('now')}개</div>${bar('now')}<div class="lbl">제안 ${all('reco')}개</div>${bar('reco')}
  ${RO.filter(r=>pf.some(x=>x.role===r)).map(r=>`<details class="evt" ${r==='성장'||r==='정리'?'open':''} style="border-top:1px solid var(--line);padding-top:10px;margin-top:10px"><summary style="font-size:15px;color:var(--ink)"><span class="role r-${r}">${r==="정리"?"제외":r}</span><b>${tot('now',r)} → ${tot('reco',r)}개</b> <span class="note">${pf.filter(x=>x.role===r).map(x=>esc(x.name)).join(' · ')}</span></summary>${pf.filter(x=>x.role===r).map(x=>`<div class="pf"><div><span class="role r-${esc(x.role)}">${x.role==="정리"?"제외":esc(x.role)}</span><b>${esc(x.name)}</b><div class="lbl" style="margin-top:4px">${esc(x.labels||'')}${x.region&&!/한국|중국/.test(String(x.labels||''))?` · ${esc(({'중국 우선':'중국 물량 비중 큼','한국 우선':'한국 물량 비중 큼'})[x.region]||x.region)}`:''}</div></div>
   <div class="cnt">${x.now} → <span style="color:${x.reco<x.now?'var(--neg)':(x.reco>x.now?'var(--blue)':'var(--ink)')}">${x.reco}개</span></div>
   <div>${esc(x.why)}${(x.add_names||[]).length?`<div class="note">신규 추가: ${x.add_names.map(esc).join(', ')}</div>`:''}
   ${(x.styles||[]).length?`<details class="evt"><summary>모델 ${x.now||x.styles.length}개 보기${x.out.length?` (제외하는 모델 ${x.out.length}개 포함)`:''}</summary><div style="margin-top:8px">${thumbs(x.styles,{max:60})}</div></details>`:''}${ev(x.evidence)}</div></div>`).join('')}</details>`).join('')}</div>
 <div class="grid g2" style="margin-top:14px">${[['korea','한국','한국'],['china','중국','중국']].map(([k,n,c])=>{const v=R2[k]||{};return `<div class="card"><div>${srcChip(c+' 전략')}</div><p style="margin:8px 0">${esc(v.text)}</p><ol style="margin:0;padding-left:20px">${(v.do||[]).map(d=>`<li style="margin-bottom:4px">${esc(d)}</li>`).join('')}</ol>${ev(v.evidence)}</div>`}).join('')}</div>
 <div class="grid g2" style="margin-top:14px"><div class="card"><h3 style="margin-top:0">가격</h3><p>${esc(PR.text)}</p><div class="tw"><table class="prx"><colgroup><col style="width:18%"><col style="width:26%"><col style="width:30%"><col style="width:26%"></colgroup><tr><th>가격대</th><th style="text-align:left">우리 구성</th><th style="text-align:left">시장</th><th style="text-align:left">판단</th></tr>${(PR.bands||[]).map(b=>`<tr><td><b>${esc(b.band)}</b></td><td style="text-align:left;white-space:normal">${esc(b.mlb)}</td><td style="text-align:left;white-space:normal">${esc(b.market)}</td><td style="text-align:left;white-space:normal">${esc(b.note)}</td></tr>`).join('')}</table></div>${ev(PR.evidence)}</div>
  <div class="card"><h3 style="margin-top:0">출고·리오더 시점</h3><p>${esc((STG.timing||{}).text)}</p>${ev((STG.timing||{}).evidence)}
   <h3>컬러·소재</h3><p>${esc(CM.text)}</p><div class="kad">${(CM.keep||[]).map(x=>`<span class="k">유지 · ${esc(x)}</span>`).join('')}${(CM.add||[]).map(x=>`<span class="a">신규 추가 · ${esc(x)}</span>`).join('')}${(CM.drop||[]).map(x=>`<span class="d">제외 · ${esc(x)}</span>`).join('')}</div>${imgRow(CM.images,{max:5})}${ev(CM.evidence)}</div></div>
 <h3>세 가지 시나리오</h3><div class="grid g3">${['보수안','권고안','공격안'].map(n=>(STG.scenarios||[]).find(x=>x.name===n)).filter(Boolean).map(x=>`<div class="card scn ${x.name==='권고안'?'rec':''}"><div><b style="font-size:17px">${esc(x.name)}</b> <span class="chg">${esc(x.models)}개</span></div><p style="margin:8px 0">${esc(x.what)}</p><div class="note"><b>얻는 것</b> ${esc(x.upside)}</div><div class="note"><b>위험</b> ${esc(x.risk)}</div>${x.drops?`<div class="note" style="margin-top:6px"><b>제외하는 것</b> ${esc(x.drops)}</div>`:''}${x.sales_at_risk?`<div class="note"><b>잃을 수 있는 판매</b> ${esc(x.sales_at_risk)}</div>`:''}${x.fallback?`<div class="note"><b>${(f=>{const nil=/^\s*(해당 없음|없음)/.test(f), rc=/(받는다|받고|받지만|받는|이어 간|이어진다|옮겨|보수안과 같|권고안과 같|권장안과 같)/.test(f), cd=/(낮으면|약하면|미만이면|않으면|늦으면|승인되면|보고|다시 계산|조정)/.test(f); return nil?(cd?'제외하는 모델 없음 · 점검 조건':'제외 모델 대신 늘리는 품번'):(rc&&cd?'제외 모델 대신 늘리는 품번 · 점검 조건':(cd?'점검 조건':(rc?'제외 모델 대신 늘리는 품번':'제외한 뒤의 대안')))})(String(x.fallback))}</b> ${esc(x.fallback)}</div>`:''}</div>`).join('')}</div>`; }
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
""" + SIDE_NAV_JS + r"""
// 3단 전략 (3-T) — 비교 기준은 가장 최근 구성(RAW): 모델·SKU = RAW, 물량 = RAW 발주(없으면 판매 시즌 입고). 판매 시즌은 보조
// 12/7 ACC v2 — 기간 판매율 · 재고 주수 · 리드타임 목표 물량 · Premium 레퍼런스 · 시장 이슈 (P.v2 가 있는 페이지만)
const V2RG=[['KOR','한국'],['CHN','중국'],['SEA','동남아 등']];
function v2n(v){return v==null||v===''?'–':Math.round(v).toLocaleString()}
function v2p(v){return v==null?'–':(+v).toFixed(1)+'%'}
function v2w(g){if(!g) return '–'; if(g.no_recent_sale) return '판매 없음'; if(g.woc==null) return '–'; return (g.woc>=100?Math.round(g.woc):(+g.woc).toFixed(1))+'주'}
function v2c(c){return c?`<span class="v2c v2-${c==='호조'?'up':(c==='부진'?'dn':'eq')}">${esc(c)}</span>`:'–'}
function v2carry(g){if(!g||!g.sale) return '–'; const c=g.carry_sale||0; return c?`${v2n(c)}pcs<div class="note">판매의 ${(c/g.sale*100).toFixed(1)}%</div>`:'0'}
function v2ax(){const V=P.v2||{}; return shortAx((CAX_||{}).name||'')||V.cell_axis||'라벨 조합'}
function v2rgNote(){const V=P.v2||{}, M=V.medians||{}, SS=V.stock_src||{}; return V2RG.map(([r,l])=>{const m=M[r]||{}; return `<b>${l}</b> 가운데값 기간 판매율 ${v2p(m.st)} · 재고 주수 ${m.woc_inf?'판매 없음':(m.woc==null?'–':(+m.woc).toFixed(1)+'주')} (모델 ${m.n||0}개)`}).join(' · ')+`<br>재고: 한국 = 창고+매장 실제 재고 · 중국 = 누적 입고 − 누적 판매(<b>추정</b>, 중국 재고 열 없음) · 동남아 등 = 유통사 실제 재고`}
function v2SalesTable(){const V=P.v2||{}; if(!(V.cells||[]).length) return '<p class="note">자료 없음</p>';
 const td=g=>g&&(g.n||g.sale||g.stor||g.open)?`<td>${v2p(g.st)}</td><td>${v2w(g)}</td><td>${v2c(g.class)}</td><td>${v2carry(g)}</td>`:'<td colspan="4" class="note">판매 없음</td>';
 const LS=(V.lifestyles||[]).slice().sort((a,b)=>V2RG.reduce((s,[r])=>s+(((b.regions||{})[r]||{}).sale||0),0)-V2RG.reduce((s,[r])=>s+(((a.regions||{})[r]||{}).sale||0),0));
 const rows=LS.map(L=>{const cs=(V.cells||[]).filter(c=>c.lifestyle===L.lifestyle); if(cs.length===1){const c=cs[0]; return `<tr class="v2l"><td><b>${esc(c.lifestyle)}</b> × ${esc(c.cell)} <span class="note">모델 ${Math.max(...V2RG.map(([r])=>((c.regions||{})[r]||{}).n||0))}개</span></td>${V2RG.map(([r])=>td((c.regions||{})[r])).join('')}</tr>`} return `<tr class="v2l"><td><b>${esc(L.lifestyle)}</b> <span class="note">라이프스타일 합</span></td>${V2RG.map(([r])=>td((L.regions||{})[r])).join('')}</tr>`+cs.map(c=>`<tr><td>${esc(c.lifestyle)} × ${esc(c.cell)} <span class="note">모델 ${Math.max(...V2RG.map(([r])=>((c.regions||{})[r]||{}).n||0))}개</span></td>${V2RG.map(([r])=>td((c.regions||{})[r])).join('')}</tr>`).join('')}).join('');
 return `<div class="tw"><table class="cellt v2t"><tr><th rowspan="2" style="text-align:left">라이프스타일 × ${esc(v2ax())}</th>${V2RG.map(([,l])=>`<th colspan="4">${l}</th>`).join('')}</tr><tr>${V2RG.map(()=>'<th>기간 판매율</th><th>재고 주수</th><th>분류</th><th>이월 판매 몫</th>').join('')}</tr>${rows}</table></div>
 <p class="note" style="margin:6px 0 0">기간 = ${esc(V.season||'')} 판매 창 ${esc((V.window||[]).join(' ~ '))}${V.period&&V.period.note?` · ${esc(V.period.note)}`:''}. 기간 판매율 = 이월 판매를 뺀 판매 ÷ 기간 입고(= 기간 판매 ÷ (창 시작 재고 + 기간 입고)). 재고 주수 = 끝 주 재고 ÷ 최근 4주 평균 판매. 이월 판매 몫 = 기간 판매 가운데 창 시작 재고(앞 해 품번)에서 팔린 몫(비율 추정). 호조 = 판매율 가운데값 이상 + 재고 주수 가운데값 미만 · 부진 = 판매율 가운데값 미만 + 재고 주수 가운데값 초과 · 그 밖 보통.</p>
 <p class="note" style="margin:4px 0 0">${v2rgNote()}</p>`;}
function v2card(x){if(!x.img&&!P.styles[x.part_cd]?.img)return '';const s=(P.styles||{})[x.part_cd], im=x.img||(s||{}).img||'', nm=x.nm||x.prdt_nm||(s||{}).nm||x.part_cd, tag=s?'button type="button" class="pc v2pc" data-pc="'+esc(x.part_cd)+'"':'div class="pc v2pc"', end=s?'button':'div';
 return `<${tag}><img loading="lazy" referrerpolicy="no-referrer" src="${esc(im)}" alt="" onerror="this.style.visibility='hidden'"><div class="n">${esc(nm)}</div><div class="c">${esc(x.part_cd)} · ${esc(x.lifestyle||'')} × ${esc(x.cell||'')}</div><div class="r3"><div>기간 판매율<b>${v2p(x.st)}</b></div><div>재고 주수<b>${x.no_recent_sale?'판매 없음':(x.woc==null?'–':(x.woc>=100?Math.round(x.woc):(+x.woc).toFixed(1))+'주')}</b></div></div><div class="q">판매 ${v2n(x.sale)}pcs · 입고 ${v2n(x.stor)}pcs${x.open?` · 이월 재고 ${v2n(x.open)}pcs`:''}</div></${end}>`;}
function v2Cards(){const V=P.v2||{}, T=V.top||{}; return V2RG.map(([r,l])=>{const t=T[r]||{}, h=t['호조']||[], d=t['부진']||[], c=(V.counts||{})[r]||{}; if(!h.length&&!d.length) return '';
  return `<div class="v2rg"><div class="h4" style="margin:12px 0 6px">${l} <span class="note" style="font-weight:400">호조 ${c['호조']||0} · 보통 ${c['보통']||0} · 부진 ${c['부진']||0}개</span></div><div class="v2two"><div><div class="pcs-h">${v2c('호조')} 판매율 높고 재고 주수 짧은 모델</div><div class="pcs">${h.map(v2card).join('')||'<p class="note">없음</p>'}</div></div><div><div class="pcs-h">${v2c('부진')} 판매율 낮고 재고 주수 긴 모델</div><div class="pcs">${d.map(v2card).join('')||'<p class="note">없음</p>'}</div></div></div></div>`}).join('')+`<p class="note" style="margin:8px 0 0">${v2rgNote()}</p>`;}
function v2AllocTable(){const V=P.v2||{}, AL=V.alloc||{}, R=AL.rows||[], T=AL.total||{}, ST=AL.stor_cy||{}, VS=AL.vs_stor_pct||{}, IC=AL.init_cy||{}, OL=AL.old_init_rule||{}, S=V.season||'', PL=(((P.meta||{}).seasons||{}).plan)||'', TW=V.target_woc||{};
 if(!R.length) return '<p class="note">자료 없음</p>';
 const sg=v=>v==null||isNaN(v)?'–':((v>0?'+':'')+(+v).toFixed(1)+'%'), pc=(a,b)=>a?(b/a-1)*100:null, cl=v=>v==null?'':(v>=5?'p':(v<=-5?'n':''));
 const body=V2RG.map(([r,l])=>{const rr=R.filter(x=>x.region===r).sort((a,b)=>(b.vol||0)-(a.vol||0)); if(!rr.length) return ''; const p=VS[r];
  return rr.map(x=>`<tr><td>${esc(x.lifestyle)} × ${esc(x.cell)}</td><td>${l}</td><td>${x.n} → <b>${x.m}</b></td><td>${v2c(x.cls)}</td><td>${v2n(x.sale_proj)}</td><td>${v2n(x.end_target)}</td><td>${x.carry_stock?'−'+v2n(x.carry_stock):'–'}</td><td><b>${v2n(x.vol)}</b></td><td>${v2n(x.stor_cy)}</td><td>${x.stor_cy?`<b class="${cl(pc(x.stor_cy,x.vol))}">${sg(pc(x.stor_cy,x.vol))}</b>`:(x.vol?'신규 추가':'–')}</td><td class="note">${v2n(x.init_cy)}</td><td class="note">${x.old_vol==null?'–':v2n(x.old_vol)}</td><td class="v2how">${esc(x.how||'')}</td></tr>`).join('')
   +`<tr class="v2l"><td><b>${l} 합계</b></td><td></td><td>${((AL.models||{})[r]||{}).n??'–'} → <b>${((AL.models||{})[r]||{}).m??'–'}</b></td><td></td><td></td><td></td><td></td><td><b>${v2n(T[r])}</b></td><td>${v2n(ST[r])}</td><td><b class="${cl(p)}">${sg(p)}</b></td><td class="note">${v2n(IC[r])}</td><td class="note">${v2n(OL[r])}</td><td class="note">목표 재고 주수 ${TW[r]&&TW[r].value!=null?TW[r].value:'–'}주</td></tr>`}).join('');
 const tot=`<tr class="v2l"><td><b>전체</b></td><td>세 지역</td><td></td><td></td><td></td><td></td><td></td><td><b>${v2n(T.total)}</b></td><td>${v2n(ST.total)}</td><td><b class="${cl(VS.total)}">${sg(VS.total)}</b></td><td class="note">${v2n(IC.total)}</td><td class="note">${v2n(OL.total)}</td><td></td></tr>`;
 const pg=V.progress||{}, pgN=V.closed?'':`<p class="note" style="margin:4px 0 0">${esc(S)}는 진행 중입니다(${esc(V.asof||'')}까지). 기간 판매 예상 = 지금까지 판매 ÷ 전년 같은 주 진도(${V2RG.map(([r,l])=>(pg[r]&&pg[r].progress!=null)?`${l} ${(pg[r].progress*100).toFixed(1)}%`:'').filter(Boolean).join(' · ')}), 시즌 말 4주 평균 판매 = 지금 4주 평균 × 전년(시즌 말 4주 ÷ 같은 주 4주). 실제 입고도 ${esc(V.asof||'')}까지 들어온 양입니다.</p>`;
 const tws=V2RG.map(([r,l])=>TW[r]?`${l} ${TW[r].value}주`:'').filter(Boolean).join(' · '), twsrc=(V2RG.map(([r])=>TW[r]&&TW[r].src).find(Boolean)||'');
 return `<div class="tw"><table class="cellt v2t"><tr><th style="text-align:left">라이프스타일 × ${esc(v2ax())}</th><th>지역</th><th>모델<br>${esc(S)} → ${esc(PL)}</th><th>분류</th><th>기간 판매 예상</th><th>목표 기말 재고</th><th>이어지는 품번<br>지금 재고</th><th>${esc(PL)} 물량</th><th>${esc(S)} 실제 입고<br><span class="note">시즌 전체</span></th><th>실제 입고 대비</th><th class="note">참고<br>${esc(S)} 이니셜</th><th class="note">참고<br>기존 이니셜 기준</th><th style="text-align:left">계산</th></tr>${body}${tot}</table></div>
 <p class="note" style="margin:6px 0 0"><b>라벨 조합 물량 = 기간 판매 예상 + 목표 재고 주수 × 시즌 말 4주 평균 판매 − 다음 시즌에 같은 품번으로 이어지는 스타일의 지금 재고.</b> 목표 재고 주수 = 생산 리드타임(매주 리오더): ${esc(tws)}${/사용자 값/.test(twsrc)?' (사용자 확정 값)':' (기본값)'}. 이 물량은 시즌 전체 공급량(이니셜 + 리오더)이라 ${esc(S)} 실제 입고(시즌 전체)와 비교합니다. 이니셜 오더와 기존 이니셜 기준 계산은 참고 열입니다.</p>
 <p class="note" style="margin:4px 0 0">모델을 줄인 라벨 조합: 보통·부진 라벨 조합은 판매 상위 모델 몫만 남기고, 호조 라벨 조합은 줄이지 않습니다. 모델을 늘린 라벨 조합: 호조 라벨 조합은 그 라벨 조합 모델당 물량, 그 밖은 같은 라이프스타일 라벨 조합 모델당 물량의 가운데값을 더합니다. 기획 모델 0인 라벨 조합은 0입니다.</p>${pgN}`;}
// 럭셔리 레퍼런스 사진: Brand 쪽 S3 사본(media_url) 먼저, 실패하면 원본 CDN(image_url) 한 번 더, 그래도 실패하면 fail (12/7 CELINE·Prada·Miu Miu 빈칸·LV 403)
function premImg(x,fail){const a=x.media_url||x.image_url||'', b=(x.media_url&&x.image_url&&x.image_url!==x.media_url)?x.image_url:''; return `<img loading="lazy" referrerpolicy="no-referrer" src="${esc(a)}" data-alt="${esc(b)}" alt="" onerror="if(this.dataset.alt){const u=this.dataset.alt;this.dataset.alt='';this.src=u}else{${fail}}">`;}
function v2Prem(){const V=P.v2||{}, Q=V.prem||{}, I=Q.items||[]; if(!I.length) return '<p class="note">자료 없음 — 같은 아이템의 Oldmoney 브랜드 상품이 수집되지 않았습니다.</p>';
 const bt=Object.entries(Q.brands_total||{}).sort((a,b)=>b[1]-a[1]).map(([b,n])=>`${esc(b)} ${n}`).join(' · ');
 return `<p class="lead" style="margin:0 0 8px">Premium(Oldmoney) 라이프스타일 브랜드의 같은 아이템 상품입니다. 브랜드별로 돌아가며 ${I.length}개를 보여 줍니다(수집 상품 수: ${bt}).</p><div class="gal v2gal">${I.map(x=>`<a href="${esc(x.product_url||'#')}" target="_blank" rel="noopener">${premImg(x,"this.style.visibility='hidden'")}<b>${esc(x.brand)}</b><div>${esc(x.product_name_ko||x.product_name||'')}</div><div class="m">${esc(x.price_text||'가격 없음')}${x.material?` · ${esc(String(x.material).replace(/_/g,' '))}`:''}${x.color?` · ${esc(String(x.color).replace(/_/g,' '))}`:''}</div></a>`).join('')}</div><p class="note" style="margin:6px 0 0">출처: 사내 브랜드 상품 수집(Oldmoney 라이프스타일 · ACC) · 사진을 누르면 브랜드 상품 페이지</p>`;}
function v2Issue(){const V=P.v2||{}, Q=V.issue||{}; if(!Object.keys(Q).length) return '<p class="note">자료 없음</p>'; const out=[];
 const mu=Q.musinsa_surge||{}, MI=mu.items||[];
 out.push(`<div class="h4" style="margin:4px 0 6px">무신사 랭킹 급상승 <span class="note" style="font-weight:400">${esc((mu.period||[]).join(' ~ '))} · 앞 절반 대비 뒤 절반 최고 순위가 오른 순</span></div>`+(MI.length?`<div class="gal v2gal">${MI.slice(0,12).map(x=>`<a href="https://www.musinsa.com/products/${esc(x.goods)}" target="_blank" rel="noopener"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img||'')}" alt="" onerror="this.style.visibility='hidden'"><b>${esc(x.brand)}</b><div>${esc(x.name)}</div><div class="m">${x.price?Math.round(x.price).toLocaleString()+'원 · ':''}${x.new_entry?`새로 진입 → ${x.rank_late}위`:`${x.rank_early}위 → ${x.rank_late}위`}</div></a>`).join('')}</div>`:'<p class="note">자료 없음</p>'));
 const ig=Q.instagram_top||{}, GI=(()=>{const c={}; return (ig.items||[]).filter(x=>{c[x.user]=(c[x.user]||0)+1; return c[x.user]<=2})})();
 out.push(`<div class="h4" style="margin:14px 0 6px">인스타 반응 상위 <span class="note" style="font-weight:400">${esc((ig.period||[]).join(' ~ '))} · 게시물 ${v2n(ig.posts)}건 중 반응 수 순 · 같은 계정은 2개까지</span></div>`+(GI.length?`<div class="gal v2gal">${GI.slice(0,12).map(x=>`<a href="${esc(x.url||'#')}" target="_blank" rel="noopener"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img||'')}" alt="" onerror="this.style.visibility='hidden'"><b>@${esc(x.user)}</b><div>${esc(x.design||'')} · ${esc(x.date||'')}</div><div class="m">반응 ${v2n(x.eng)} · 팔로워 1천 명당 ${x.eng_per_1k_followers==null?'–':(+x.eng_per_1k_followers).toFixed(1)}</div></a>`).join('')}</div>`:'<p class="note">자료 없음</p>'));
 const tm=Q.tmall_brand_up||{};
 out.push(`<div class="h4" style="margin:14px 0 6px">티몰 브랜드 매출 급성장</div>`+((tm.items||[]).length?`<div class="tw"><table class="cellt"><tr><th style="text-align:left">브랜드</th><th>월 순위</th><th>점유율</th><th>매출 전년 대비</th></tr>${tm.items.map(x=>`<tr><td>${esc(x.name)}</td><td>${x.rank}위</td><td>${x.share_pct==null?'–':x.share_pct+'%'}</td><td>${x.yoy==null?'–':((x.yoy>0?'+':'')+(+x.yoy).toFixed(1)+'%')}</td></tr>`).join('')}</table></div><p class="note">순위표 안 브랜드 중 매출 증가율 높은 순 · 중국 지사 주간 리포트</p>`:'<p class="note">자료 없음 — 이 아이템의 티몰 브랜드 순위표가 중국 지사 주간 리포트에 없습니다.</p>'));
 if(!P.market_panel){const rn=Q.rednote||{};out.push(`<p class="note"><b>RED</b> ${rn.items?.length||0}건</p>`);}
 return out.join('');}
function v2Ref(){const V=P.v2; if(!V) return ''; const AL=V.alloc||{}, IC=AL.init_cy||{}, OL=AL.old_init_rule||{}, S=V.season||''; return `<p class="note" style="margin:4px 0 0">참고(비교 기준 아님): ${esc(S)} 이니셜 오더 ${v2n(IC.total)}pcs(한국 ${v2n(IC.KOR)} · 중국 ${v2n(IC.CHN)} · 동남아 등 ${v2n(IC.SEA)}) · 기존 이니셜 기준 계산 ${v2n(OL.total)}pcs. 새 물량은 시즌 전체 공급량(이니셜 + 리오더)이라 ${esc(S)} 실제 입고와 비교합니다.</p>`}
(function(){const V=P.v2; if(!V) return;
 const S=V.season||'', PL=(((P.meta||{}).seasons||{}).plan)||'';
 if($('#v2s')) $('#v2s').innerHTML=`<div class="card v2"><h3 style="margin:0 0 4px">${esc(S)} 기간 판매율 · 재고 주수 — 라벨 조합 × 지역</h3><p class="lead" style="margin:0 0 8px">판매 창 안에서 새로 들어온 물량이 얼마나 팔렸고(기간 판매율, 이월 판매 뺀 값), 지금 재고가 몇 주 치 판매인지(재고 주수)를 지역마다 따로 봅니다.</p>${v2SalesTable()}</div>
  <div class="card v2" style="margin-top:14px"><h3 style="margin:0 0 4px">호조 · 부진 모델 — 지역별</h3><p class="lead" style="margin:0">사진을 누르면 스타일 카드가 열립니다.</p>${v2Cards()}</div>`;
 if($('#v2a')) $('#v2a').innerHTML=`<div class="card v2"><h3 style="margin:0 0 4px">${esc(PL)} 물량 계산 — 라벨 조합 × 지역</h3><p class="lead" style="margin:0 0 8px">${esc(PL)} 물량 ${v2n((V.alloc.total||{}).total)}pcs · ${esc(S)} 실제 입고(시즌 전체) ${v2n((V.alloc.stor_cy||{}).total)}pcs 대비 ${(V.alloc.vs_stor_pct||{}).total==null?'–':(((V.alloc.vs_stor_pct.total>0)?'+':'')+V.alloc.vs_stor_pct.total.toFixed(1)+'%')}</p>${v2AllocTable()}</div>`;
 if($('#v2m')) $('#v2m').innerHTML=`<div class="card v2"><h3 style="margin:0 0 4px">럭셔리(Premium) 레퍼런스</h3>${v2Prem()}</div><div class="card v2" style="margin-top:14px"><h3 style="margin:0 0 4px">시장 이슈 상품 — 무신사 급상승 · 인스타 반응 상위</h3>${v2Issue()}</div>`;
})();
// 12/7 차기 시즌 제안(proposals) — 새 컬러 · 마켓 상품 추가 · 업그레이드 (STRATEGY 맨 위, A.proposals 가 있는 페이지만)
function ppPrem(id){const q=((((P.v2||{}).prem||{}).items)||[]).find(x=>x.id===id); if(!q) return ''; return `<a class="mc" href="${esc(q.product_url||'#')}" target="_blank" rel="noopener" title="${esc(q.brand||'')} ${esc(q.product_name||'')}">${premImg(q,"this.replaceWith(Object.assign(document.createElement('div'),{className:'noimg',textContent:'사진 없음 · 눌러서 원래 페이지'}))")}<div class="t"><span class="sb">럭셔리 레퍼런스</span><div class="b">${esc(q.brand||'')}</div><div class="n">${esc(q.product_name_ko||q.product_name||'')}</div>${q.price_text?`<div class="p">${esc(q.price_text)}</div>`:''}<div class="b">${esc([q.design_type_label,q.material,q.color].filter(Boolean).map(v=>String(v).replace(/_/g,' ')).join(' · '))}</div></div></a>`;}
function ppRefs(ids){ids=ids||[]; const h=ids.map(i=>/^pr:/.test(i)?ppPrem(i):((P.market||{})[i]?mcard(i):'')).filter(Boolean); return h.length?`<div class="mch">참고 마켓 · 럭셔리</div><div class="mcs">${h.join('')}</div>`:'';}
(function(){const L=A.proposals; if(!(L||[]).length||!$('#ptP')) return; const PL=(((P.meta||{}).seasons||{}).plan)||'';
 const TY=[['new_color','새 컬러','잘 팔리는 상품에 새 컬러를 더한다'],['market_add','마켓 상품 추가','우리 구성에 없는 마켓 상품을 넣는다'],['upgrade','업그레이드','잘 팔리는 상품의 소재·디테일·기능을 바꾼다']];
 const row=(k,v)=>v==null||v===''||(Array.isArray(v)&&!v.length)?'':`<div class="ppR"><span>${k}</span><div>${Array.isArray(v)?esc(v.join(' · ')):esc(v)}</div></div>`;
 const rowL=(k,v)=>!Array.isArray(v)?row(k,v):(!v.length?'':`<div class="ppR"><span>${k}</span><div>${v.map(x=>`<div>${esc(x)}</div>`).join('')}</div></div>`);   // 12/7 plc: 줄마다 한 문장
 const card=p=>`<div class="ppC"><div class="ppT"><span class="ppPr ppP${p.priority||3}">우선 ${esc(p.priority||'')}</span><b>${esc(p.title||'')}</b></div><div class="ppG">대상 · ${esc(p.target||'')}${p.cell&&p.cell!==p.target?` · ${esc(p.cell)}`:''}</div>
  ${(p.products||[]).length?`<div class="pcs-h">우리 상품</div>${pcards(p.products)}`:''}${ppRefs(p.cites)}
  <div class="ppD">${row('무엇을',p.what)}${row('왜',p.why)}${rowL('운영 기간·추이',p.plc)}${row('럭셔리에서 얻은 것',p.ref_pattern)}${row('새 컬러',p.colors)}${row('지금 컬러',p.color_now)}${row('없는지 확인',p.gap_check)}${row('지역',p.region)}${row('모델',p.models)}${row('컬러·상품 수',p.sku)}${row('물량',p.volume)}${row('가격',p.price)}</div>${ev(p.evidence)}</div>`;
 const cols=TY.map(([t,h,s])=>{const xs=L.filter(p=>p.type===t).sort((a,b)=>(a.priority||9)-(b.priority||9)); return `<div class="ppCol"><div class="ppH"><b>${h}</b><span>${s}</span></div>${xs.map(card).join('')||'<p class="note">제안 없음</p>'}</div>`}).join('');
 $('#ptP').innerHTML=`<style>#ptP{margin:0 0 18px}.ppW{background:#fff;border-radius:20px;padding:18px 20px;box-shadow:0 12px 28px rgba(0,0,0,.05)}.ppW>h3{margin:0 0 2px;font-size:18px}.ppGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:12px;align-items:start}.ppCol{min-width:0}.ppH{border-bottom:2px solid #1d2a5b;padding:0 0 6px;margin-bottom:10px}.ppH b{font-size:15.5px;display:block}.ppH span{font-size:12px;color:#6b7280}.ppC{border:1px solid #e6e9f3;border-radius:14px;padding:12px;margin-bottom:12px;background:#fbfcff}.ppT{display:flex;gap:8px;align-items:flex-start}.ppT b{font-size:15px;line-height:1.4}.ppPr{flex:none;font-size:11px;font-weight:800;border-radius:6px;padding:2px 7px;margin-top:2px}.ppP1{background:#1d2a5b;color:#fff}.ppP2{background:#dbe4ff;color:#1d2a5b}.ppP3{background:#f0f2f7;color:#555}.ppG{font-size:12.5px;color:#6b7280;margin:4px 0 8px}.ppC .pcs,.ppC .mcs{grid-template-columns:repeat(auto-fill,minmax(104px,1fr))}.ppD{margin-top:10px}.ppR{display:grid;grid-template-columns:84px minmax(0,1fr);gap:8px;padding:6px 0;border-top:1px dashed #e6e9f3;font-size:13.5px;line-height:1.55}.ppR span{color:#6b7280;font-weight:700;font-size:12.5px}@media(max-width:1100px){.ppGrid{grid-template-columns:1fr}}</style>
 <div class="ppW"><h3>${esc(PL)} 차기 시즌 제안</h3><p class="lead" style="margin:0">잘 팔리는 상품에 새 컬러 · 우리 구성에 없는 마켓 상품 추가 · 잘 팔리는 상품 업그레이드. 물량은 아래 Category 라벨 조합 물량 안에서 나눕니다(계산 세부는 PART 6 물량 계산 표).</p><div class="ppGrid">${cols}</div></div>`;
})();
(function(){const T=A.plan_top; if(!T||!$('#pt1')) return; const C=T.category||{}, SC=(P.scale||{}).category||{}, SE=(P.meta&&P.meta.seasons)||{};
 const S=SE.sales||'26F', Y=SE.ly||'25F', PL=SE.plan||'27F', B=(SE.base_label||PL)+' RAW', CP=SC.compare||{}, VB=CP.volume||(S+' 입고');
 const n=v=>v==null||v===''?'–':Math.round(v).toLocaleString(), sg=v=>v==null||isNaN(v)?'–':((v>0?'+':'')+(+v).toFixed(1)+'%');
 const pc=(a,b)=>a&&b!=null?(b/a-1)*100:null;
 const dm=(a,b)=>{const d=(b||0)-(a||0); return d===0?'같은 수':(d>0?`${d}개 늘림`:`${-d}개 줄임`)};
 const cls=v=>v==null?'':(v>=5?'p':(v<=-5?'n':''));
 const won=v=>v==null||v===''?'–':(typeof v==='string'?esc(v):(v>=10000?(Math.round(v/1000)/10).toLocaleString()+'만원':n(v)+'원')), yuan=v=>v==null||v===''?'–':(typeof v==='string'?esc(v):n(v)+'위안');
 const mc=m=>`<span class="mv ${m==='키운다'?'up':(m==='줄인다'?'dn':'eq')}">${m==='키운다'?'▲':(m==='줄인다'?'▼':'■')} ${m==='키운다'?'모델 수 늘림':(m==='줄인다'?'모델 수 줄임':'모델 수 유지')}</span>`;   // 12/8 사용자: '키운다' 대신 실제 행동
 const R=C.regions||{}, K=R.KOR||{}, Cn=R.CHN||{}, SR=SC.regions||{}, SK=SR.KOR||{}, SCn=SR.CHN||{}, EX=SC.etc||{}, RS=(DIR&&DIR.region_split)||{};
 const vbK=SK.vol_base, vbC=SCn.vol_base, vbE=EX.vol_base, vbT=SC.vol_base!=null?SC.vol_base:C.volume_from;
 const vtT=C.volume_to, vtE=(vtT!=null&&K.volume_to!=null&&Cn.volume_to!=null)?vtT-K.volume_to-Cn.volume_to:null;
 const vol=(a,b)=>b==null?'–':`${n(a)} → <b>${n(b)}</b><div class="${cls(pc(a,b))}">${sg(pc(a,b))}</div>`;
 const mod=(a,b)=>b==null?'–':(a==null?`<b>${b}개</b>`:`${a} → <b>${b}개</b>`);
 const showStor=!/입고$/.test(VB);
 const AL0=(P.alloc||{}), CT0=AL0.cells_to||null, LF0=AL0.life||{}, PLN=LF0._plan||null;
 const R13=T.layout==='R13'; let H13=null;
 if(T.brief_headline&&!(((A.layout||{}).category)||{}).head&&$('#ptH')){   // 12/8: Category 헤드라인이 있으면 그것 하나만(상단·Category 중복 제거)
  $('#ptH').textContent=T.brief_headline;
 } else if(CT0&&PLN&&C.reasons&&$('#ptH')){
  const vp0=PLN.vs_base_pct?PLN.vs_base_pct.total:null, IN0=(Object.keys(P.acc_sections||{}).length&&((P.meta||{}).acc_group||{}).sub_name)?String(P.meta.acc_group.sub_name).split('(')[0]:((P.meta||{}).display_name||((P.meta||{}).item_name||'').split(' (')[0]||((P.meta||{}).item||''));   // 묶은 페이지: 계산식 숫자는 부모 카테고리(햇) 몫
  const jo=w=>{const k=(w||'').charCodeAt((w||'').length-1)-0xAC00; return k>=0&&k<11172?(k%28?'은':'는'):'은'};
  const volp=v=>{const x=(T.lifestyles||[]).find(z=>z.value===v)||{}, R_=x.regions||{}, sl=(((P.scale||{}).lifestyles||[]).find(z=>z.value===v)||{}).regions||{}; const a=((sl.KOR||{}).vol_base||0)+((sl.CHN||{}).vol_base||0), b_=((R_.KOR||{}).volume_to||0)+((R_.CHN||{}).volume_to||0); return {a,b:b_,p:a?pc(a,b_):(b_?999:0),x}};
  const G3={'up':[],'dn':[],'eq':[],'out':[],'gone':[]}; (T.lifestyles||[]).slice().sort((a,b)=>(b.models_to||0)-(a.models_to||0)).forEach(x=>{const q=volp(x.value); if(!q.a&&!q.b) return; G3[(q.a&&!q.b)?((x.models_base===0)?'gone':'out'):(!q.a?'up':(q.p>=5?'up':(q.p<=-5?'dn':'eq')))].push(x.value)});
  const tag=v=>{const cl=G3.up.includes(v)?'up':(G3.dn.includes(v)?'dn':''); return `<b class="${cl}">${esc(v)}</b>`};   // 12/7: 한 줄 요약은 방향만 — 모델·물량 숫자는 아래 2 Lifestyle에서(중복 제거)
  const eqk=v=>{const q=volp(v); if(!q.a) return 'eq0'; const p=Math.round(q.p*10)/10; return p===0?'eq0':(p<0?'eqd':'equ')}, G4={eq0:[],eqd:[],equ:[]}; G3.eq.forEach(v=>G4[eqk(v)].push(v));
  const mdir=v=>{const x=(T.lifestyles||[]).find(z=>z.value===v)||{}, f=x.models_base!=null?x.models_base:x.models_from, t=x.models_to; return (f==null||t==null)?0:Math.sign(t-f)};   // 12/6: 물량과 모델 방향이 다르면 따로 쓴다
  const UPm=G3.up.filter(v=>mdir(v)<0), DNm=G3.dn.filter(v=>mdir(v)>0);
  const LSs=[['up','늘리고',G3.up.filter(v=>!UPm.includes(v))],['upm','늘리되 모델은 줄이고',UPm],['equ','소폭 늘리고',G4.equ],['eq0','그대로 두고',G4.eq0],['eqd','소폭 줄이고',G4.eqd],['dn','줄이고',G3.dn.filter(v=>!DNm.includes(v))],['dnm','줄이되 모델은 늘리고',DNm],['out','빼고',G3.out],['gone',`${SE.base_kind==='RAW'?'현재 구성':esc(BRAW.replace(' 구성',''))}에 이미 없고`,G3.gone]].filter(x=>x[2].length).map(([m,v,L])=>`${L.map((m==='out'||m==='gone')?(z=>`<b class="dn">${esc(z)}</b>`):tag).join('·')}는 ${v}`);
  const lsZero=(T.lifestyles||[]).filter(x=>{const q=volp(x.value); return !q.b&&q.a}).map(x=>x.value);
  const ls=LSs.length?LSs.join(', ').replace(/(늘리고|줄이고|두고|빼고|없고)$/,s=>({'늘리고':'늘립니다','줄이고':'줄입니다','두고':'둡니다','빼고':'뺍니다','없고':'없습니다'})[s]):'';
  const NW0=(T.new||[]).slice().sort((a,b)=>(b.count||0)-(a.count||0)), nn=NW0.reduce((a,x)=>a+(x.count||0),0);
  const nwL=NW0.slice(0,2).map(x=>`<b>${esc(x.name)}</b> ${x.count}개`).join(', ');
  const ST3=[...(T.new||[]),...(T.hero||[])].filter(x=>(x.card||{}).raw_status), ADD3=ST3.filter(x=>x.card.raw_status==='신규 추가'), MOD3=ST3.filter(x=>x.card.raw_status==='사양 변경');   // 12/8: RAW 대조 결과로
  const nwT=ST3.length?(ADD3.length?`${esc((((P.meta||{}).seasons||{}).base_label)||PL)} RAW에 새로 추가할 모델은 ${ADD3.reduce((a,x)=>a+(x.count||1),0)}개입니다: ${ADD3.slice(0,2).map(x=>`<b>${esc(x.name||x.part_cd)}</b>`).join(', ')}${ADD3.length>2?' 등':''}.`:`${esc((((P.meta||{}).seasons||{}).base_label)||PL)} RAW에 새로 추가할 모델은 없습니다.`)+(()=>{const nm=((A.bridge||{}).steps||[]).reduce((s,x)=>s+((x.modify||[]).length),0)||MOD3.length; return nm?` RAW 모델 ${nm}개는 사양을 바꿉니다(모델 수 변화표 기준).`:''})()+(()=>{const TR3=ST3.filter(x=>x.card.trial); if(!TR3.length) return ''; const by=x=>{const b=((x.card.confirm||{}).by||''); return /^시착/.test(b)?'시착 후보':(/^수주/.test(b)?'수주 확인 후보':(/^판매/.test(b)?'판매 확인 후보':'시험 제안'))}; const nmx=x=>x.name||(((P.styles||{})[x.part_cd]||{}).prdt_nm?`${P.styles[x.part_cd].prdt_nm}(${x.part_cd})`:x.part_cd); return `<span class="hd3">확인 뒤 확정할 상품 ${TR3.length}개 — ${TR3.slice(0,3).map(x=>`${esc(nmx(x))}(${by(x)})`).join(', ')}${TR3.length>3?' 등':''}</span>`})():(NW0.length?(NW0.length===1?`그리고 신규로 ${nwL}를 제안합니다.`:`그리고 신규 ${nn}개를 제안합니다: ${nwL}${NW0.length>2?' 등':''}.`):'');
  // 12/7 문장 원칙: 판매 시즌 사실(전년 마감 대비 판매율 방향) → 차기 시즌 방향 → 라이프스타일 방향. 숫자는 아래 라벨 조합에서(중복 제거), 존댓말.
  const stv=o=>SC.closed?o.st_cy:(o.est_close_st??o.st_cy), STL=SC.closed?'판매율':'예상 마감 판매율', RS_=[['한국',SK],['중국',SCn]];
  const fw=RS_.map(([nm,o])=>{const a=stv(o), b=o.ly_close_st; if(a==null||b==null) return null; return [nm,Math.abs(a-b)<0.5?'비슷':(a>b?'높':'낮')]}).filter(Boolean);
  const FW={'높':['높고','높습니다'],'낮':['낮고','낮습니다'],'비슷':['비슷하고','비슷합니다']};
  const fact=fw.length?(fw.length===2&&fw[0][1]===fw[1][1]?`${esc(S)} ${esc(IN0)}의 ${STL}을 ${esc(Y)} 마감과 비교하면 한국·중국 모두 ${FW[fw[0][1]][1]}.`:`${esc(S)} ${esc(IN0)}의 ${STL}을 ${esc(Y)} 마감과 비교하면 ${fw.map(([nm,w],i)=>`${nm}은 ${FW[w][i===fw.length-1?1:0]}`).join(', ')}.`):'';
  const mb=C.models_from!=null?C.models_from:C.models_base, mt=C.models_to, mbL=C.models_from!=null?esc(S):(SE.base_kind==='RAW'?'현재 구성':esc(B));   // 12/7: 비교 기준은 판매 시즌
  const vk=vp0==null?null:(vp0>=0.5?0:(vp0<=-0.5?1:2)), mdir0=(mb==null||mt==null)?'':(mt>mb?'늘립니다':(mt<mb?'줄입니다':'같은 수로 둡니다'));
  const pln=vk==null?'':`${esc(PL)} 물량은 ${esc(CP.volume||VB)}보다 <b class="${['up','dn',''][vk]}">${mdir0?['늘리고','줄이고','비슷하게 두고'][vk]:['늘립니다','줄입니다','비슷하게 둡니다'][vk]}</b>${mdir0?(mt===mb?`, 모델은 ${mbL}와 같은 수로 둡니다`:`, 모델은 ${mbL}보다 ${mdir0}`):''}.`;
  $('#ptH').innerHTML=`<span class="k">한 줄 요약 — 카테고리 + 라이프스타일 + 신규 상품</span>${(((A.layout||{}).category)||{}).head?esc(A.layout.category.head)+(A.layout.category.desc?`<span class="hd2">${esc(A.layout.category.desc)}</span>`:''):`${fact}${fact?' ':''}${pln}`}${(()=>{const M=lsMoves(); if(!M) return ls?`<br>라이프스타일은 ${ls}.`:'';   // 12/7: 태그와 같은 기준(판매 시즌 모델 비중 대비)
   const vs=(T.lifestyles||[]).slice().sort((a,b)=>(b.models_to||0)-(a.models_to||0)).map(x=>x.value).filter(v=>M[v]&&(M[v].s||M[v].t));
   const gk=v=>{const o=M[v]; return !o.t?'out':(!o.s?'new':o.mv)}, G=[['키운다',0,0,'up'],['new',0,0,'up'],['줄인다',0,0,'dn'],['out',0,0,'dn'],['유지',0,0,'']].map(g=>[g,vs.filter(v=>gk(v)===g[0])]).filter(z=>z[1].length);
   if(!G.length) return '';
   const end=(g,i)=>{const last=i===G.length-1; if(g[0]==='키운다') return last?'를 늘립니다':(i?'를 늘리며':'를 늘리고'); if(g[0]==='new') return last?'를 새로 넣습니다':(i?'를 새로 넣으며':'를 새로 넣고'); if(g[0]==='줄인다') return last?'는 줄입니다':(i?'는 줄이며':'는 줄이고'); if(g[0]==='out') return last?'는 뺍니다':(i?'는 빼며':'는 빼고'); return last?'는 비슷하게 둡니다':(i?'는 비슷하게 두며':'는 비슷하게 두고')};
   return `<br>라이프스타일 모델 비중은 ${esc(S)} 대비 ${G.map(([g,L],i)=>`${L.map(v=>`<b class="${g[3]}">${esc(v)}</b>`).join('·')}${end(g,i)}`).join(', ')}.`})()}${nwT?'<br>'+nwT.replace(/^그리고 /,''):''}<span style="display:block;font-size:12.5px;font-weight:500;opacity:.8;margin-top:4px">숫자는 아래 1 Category(동남아 등을 포함한 전체 물량)와 2 Lifestyle(한국+중국 물량)에 있습니다.</span>`;
 }
 if((A.proposals||[]).length&&$('#ptH')&&!T.brief_headline){   // 12/7 ACC v2: 한 줄 요약도 차기 시즌 제안이 먼저, 물량은 둘째 줄
  const PT={new_color:'새 컬러',market_add:'마켓 상품 추가',upgrade:'업그레이드'}, PS=A.proposals.slice().sort((a,b)=>(a.priority||9)-(b.priority||9));
  const old=$('#ptH').innerHTML.replace(/^<span class="k">[^<]*<\/span>/,'');
  $('#ptH').innerHTML=`<span class="k">한 줄 요약 — 차기 시즌 제안 + 물량</span>${['new_color','market_add','upgrade'].map(t=>PS.filter(p=>p.type===t).map(p=>`<b>${PT[t]}</b> ${esc(p.title||'')}`).join(' · ')).filter(Boolean).join('<br>')}<span style="display:block;font-size:14.5px;font-weight:500;opacity:.85;margin-top:8px">${old}</span>`;
 }
 if(CT0&&PLN&&C.reasons){
  const vp=PLN.vs_base_pct?PLN.vs_base_pct.total:pc(vbT,vtT), verb=vp>=0.5?'늘려야 합니다':(vp<=-0.5?'줄여야 합니다':'유지합니다');
  const IN=(Object.keys(P.acc_sections||{}).length&&((P.meta||{}).acc_group||{}).sub_name)?String(P.meta.acc_group.sub_name).split('(')[0]:((P.meta||{}).display_name||((P.meta||{}).item_name||'').split(' (')[0]||((P.meta||{}).item||''));
  const RN=C.reasons||{}, RL=[['sales',`${S} 판매 (${Y} 대비)`],['base',`${SE.base_kind==='RAW'?PL+' 현재 구성':B.replace(' RAW','')+' 구성'}${/입고$/.test(CP.volume||'')?'':'·발주'}`],['sns','SNS · 검색'],['comp','경쟁사']];
  const KC=C.kr_cn||[];
  const G=(SC.growth||{}), gK=(G.KOR||{}).pct, gC=(G.CHN||{}).pct;
  const kcs=(r,k)=>{const g=r.reg||{}; return ((g.KOR||{})[k]||0)+((g.CHN||{})[k]||0)};
  const RD0=!!(CP.volume&&!/입고$/.test(CP.volume));
  const crow=(SC.cells||{}).rows||[];
  const avgUsed=g=>{for(const L of Object.values(LF0||{})) for(const c of Object.values((L||{}).cells||{})){const k=((c||{}).calc||{})[g]; if(k&&k.avg!=null) return k.avg} return null};   // R30: 판매 라벨 조합 1개 지역은 전년 마감과 비교
  const cellRows=CT0.filter(c=>c.models_to||crow.some(r=>r.lifestyle===c.lifestyle&&r.fit===c.fit&&(r.n_base||r.n_cy))).map(c=>c);
  crow.forEach(r=>{if((r.n_base||r.n_cy)&&!cellRows.some(c=>c.lifestyle===r.lifestyle&&c.fit===r.fit)) cellRows.push({lifestyle:r.lifestyle,fit:r.fit,models_to:0})});
  const cr=c=>crow.find(r=>r.lifestyle===c.lifestyle&&r.fit===c.fit)||{reg:{}};
  const cv=c=>((LF0[c.lifestyle]||{}).cells||{})[c.fit]||null;
  const ix=(cc,rg)=>{const k=((cc||{}).calc||{})[rg]; if(!k) return ''; return k.st!=null?`${rg==='KOR'?'한':'중'} ${k.st>100?'100%+':k.st+'%'}${k.idx!=null?` <b class="${k.idx>=1?'p':'n'}">${R13?'평균의 '+k.idx.toFixed(2)+'배':'×'+k.idx.toFixed(2)}</b>`:''}`:''};
  const hitR=(cc)=>{const k=(cc||{}).calc||{}; const h=['KOR','CHN'].filter(r=>k[r]&&k[r].idx!=null&&k[r].st!=null&&k[r].avg!=null&&k[r].st>=k[r].avg); const st_=h.some(r=>k[r].idx>=1.1)?'잘 팔림':'평균 이상'; return h.length?` <span class="chip">${h.length===2?'두 지역':(h[0]==='KOR'?'한국':'중국')} ${st_}</span>`:''};
  const methodName=code=>({"①":"평균 이상 라벨 조합 — 출발 물량 × 판매율 배수","②":"평균 아래 라벨 조합 — 출발 물량 × 판매율 배수","③":"판매 이력 없음 — 기준 발주 유지","④":"새 라벨 조합 — 라이프스타일 모델당 물량 × 모델 수","⑤":"판매·발주 이력 없음 — 0","⑥":"입고 표본 작음 — 배수 없이 출발 물량","⑦":"판매 모델 1개 — 배수 없이 출발 물량"})[code]||String(code||'').replace(/[①-⑦]\s*/g,'');
  const IS_ACC_=!!(((P.scale||{}).category||{}).acc), methodShort=code=>({"①":IS_ACC_?"8주 소진 빠른 라벨 조합":"평균 이상 라벨 조합","②":IS_ACC_?"8주 소진 느린 라벨 조합":"평균 아래 라벨 조합","③":"판매 이력 없음(기준 발주 유지)","④":"새 라벨 조합","⑤":"이력 없음(0)","⑥":"입고 표본 작음","⑦":"판매 모델 1개"})[code]||String(code||'').replace(/[①-⑦]\s*/g,'');
  const xtra=q=>{const kb=String(q.base_kind||''), bn=/발주/.test(kb)?kb.replace(/\s*발주$/,'')+' 발주 모델':kb.replace(/\s*입고$/,'')+' 판매 모델'; return `${q.nref?`${bn} ${q.nref}개보다 `:''}늘린 모델 ${q.extra_models}개 × 모델당 ${n(q.per_model)}pcs(${q.per_model_median!=null?(q.per_model_next!=null?`같은 라이프스타일 모델당 제안 물량 가운데값 ${n(q.per_model_median)}pcs와 그 라벨 조합 다음 시즌 실제 이니셜 모델당 ${n(q.per_model_next)}pcs 중 작은 값`:'같은 라이프스타일 모델당 제안 물량 가운데값'):'라이프스타일 모델당 평균'}${q.depth?` × 깊이 비율 ${Number(q.depth).toFixed(2)}`:''}${q.idx!=null&&q.idx<1?` × 라벨 조합 배수 ${Number(q.idx).toFixed(2)}`:''})`};
  const hw=(cc)=>{const k=(cc||{}).calc||{}; return ['KOR','CHN'].filter(r=>k[r]&&k[r].how).map(r=>{const q=k[r]; if(T.brief_headline) return `<span>${r==='KOR'?'한국':'중국'} ${esc(methodShort(q.how.slice(0,1)))}</span>`; return `<span title="${esc(String(q.how).replace(/[①-⑦]\s*/g,''))}">${r==='KOR'?'한국':'중국'} ${esc(methodShort(q.how.slice(0,1)))}${(q.how.slice(0,1)==='①'&&q.idx&&q.base_kind)?(q.idx<1.1?` · 판매율이 평균의 ${Number(q.idx).toFixed(2)}배(1.10배 미만)라 ${esc(q.base_kind)}에서 출발`:` · 판매율이 평균의 ${Number(q.idx).toFixed(2)}배라 발주·입고 중 큰 쪽(${esc(q.base_kind)})에서 출발`):''}${q.extra_models?` · ${esc(xtra(q))}`:''}${q.models_factor&&q.models_factor<1?` · 모델 수를 줄인 비율대로 물량을 ${Math.round(q.models_factor*100)}%로 줄임`:''}</span>`}).join('<br>')};
  const cellsHtml=P.v2?v2AllocTable():`<div class="tw"><table class="cellt"><tr><th${CAXT()}>${CAXN}</th><th>${S} ${SC.closed?'판매율':'예상 마감 판매율'} (지역 평균의 몇 배)</th>${RD0?'':`<th>${S} 모델</th>`}<th>모델 ${B} → ${PL}</th>${RD0?`<th>${CP.volume||VB}</th>`:''}<th>${S} 입고</th><th>${PL} 물량</th><th>${(CP.volume||VB)} 대비</th><th>계산</th></tr>
    ${cellRows.sort((a,b)=>{const va=cv(a),vb_=cv(b); return ((vb_?(vb_.KOR||0)+(vb_.CHN||0):0)-(va?(va.KOR||0)+(va.CHN||0):0))||((cr(b).ord_kc||0)-(cr(a).ord_kc||0))}).map(c=>{const r=cr(c), cc=cv(c), v=cc?(cc.KOR||0)+(cc.CHN||0):0, s=kcs(r,'stor'), o=RD0?(r.ord_kc||0):s;
      return `<tr><td><b>${esc(c.lifestyle)}</b> × ${esc(c.fit)}${hitR(cc)}</td><td>${[ix(cc,'KOR'),ix(cc,'CHN')].filter(Boolean).join(' · ')||(r.n_cy?['KOR','CHN'].map(g=>{const q=(r.reg||{})[g]||{}, av=avgUsed(g)??(SC.closed?(g==='KOR'?SK:SCn).st_cy:((g==='KOR'?SK:SCn).est_close_st||(g==='KOR'?SK:SCn).st_cy)); return q.st!=null&&q.stor?`${g==='KOR'?'한':'중'} ${q.st}% <b class="${q.st>=av?'p':'n'}">${R13?'평균의 '+(q.st/av).toFixed(2)+'배':'×'+(q.st/av).toFixed(2)}</b>`:''}).filter(Boolean).join(' · ')||'–':'판매 이력 없음')}</td>${RD0?'':`<td>${r.n_cy||0}</td>`}<td>${r.n_base||0} → <b>${c.models_to||0}</b></td>${RD0?`<td>${n(o)}</td>`:''}<td>${n(s)}</td><td><b>${n(v)}</b></td><td>${o?`<span class="${cls(pc(o,v))}">${sg(pc(o,v))}</span>`:(v?'신규 추가':'–')}</td><td>${c.models_to?hw(cc):(r.n_base?`${PL}에서 뺌`:`${B}에 없음`)}</td></tr>`}).join('')}</table></div>
    <p class="note" style="margin:6px 0 0">${(((P.scale||{}).category||{}).acc||{}).formula?esc(String(P.scale.category.acc.formula)):C.calculation_note?esc(String(C.calculation_note).replace(/[①-⑦]\s*/g,'')):`물량은 한국+중국 합계(pcs). 배수 = 그 라벨 조합 ${S} ${SC.closed?'':'예상 마감 '}판매율 ÷ 그 지역 ${S} 평균(${['KOR','CHN'].map(g=>{const R_=g==='KOR'?SK:SCn, a0=SC.closed?R_.st_cy:R_.est_close_st, u=avgUsed(g); return (g==='KOR'?'한국 ':'중국 ')+(u!=null&&a0!=null&&Math.abs(u-a0)>0.05?`— 판매 라벨 조합이 하나뿐이라 전년 마감 ${pc1d(u)}%와 비교`:`${a0==null?'–':pc1d(a0)}%`)}).join(' · ')}). 계산: 평균 이상 라벨 조합 = ${RD0?`판매율이 평균의 1.10배 이상이면 ${CP.volume||VB}와 ${S} 입고 중 큰 쪽 × 배수, 1~1.10배면 ${CP.volume||VB} × 배수(그 라벨 조합 ${CP.volume||VB}가 0이면 ${S} 입고 × 배수)`:`${S} 입고 × 배수`} · 평균 아래 라벨 조합 = ${CP.volume||VB} × 배수 · ${S} 판매 이력 없는 라벨 조합 = ${CP.volume||VB} 유지 · 늘린 모델 = 그 지역·라이프스타일 모델당 평균 물량 × 깊이 비율(모델당 입고 가운데 값 ÷ 평균, 최대 1) × 그 라벨 조합 배수(최대 1) · 새 라벨 조합과 판매 이력 없는 라벨 조합에 더한 모델 = 모델당 평균 물량 × 깊이 비율 × 라이프스타일 배수(그 라이프스타일 판매율 ÷ 지역 평균, 최대 1 — 판매율이 지역 평균보다 낮은 라이프스타일은 그 비율만큼 줄임) · 모델을 줄이면(평균 이상 라벨 조합 제외) 그 비율만큼 줄임 · 그 지역에 ${S} 판매도 ${CP.volume||VB}도 없는 라벨 조합과 뺀 라벨 조합 = 0. 그 지역 ${S} 입고 1,000장 미만인 라벨 조합은 표본이 작아 배수를 쓰지 않고 모델 수 비율만 반영합니다. 그 지역 ${S} 판매 모델이 1개뿐인 라벨 조합은 배수를 곱하지 않고 신호로만 보아 출발 물량(기준 발주가 있으면 발주, 없으면 입고)으로 둡니다. 시장 성장은 곱하지 않습니다.${SC.closed?'':' 예상 마감 판매율이 100%를 넘는 조합(지금 판매 속도가 전년보다 빨라 생기는 추정값)은 100%로 잘라 계산합니다.'}`}</p>`;
  const R2=C.reasons2||{}, IT=T.insights_top||[], RK=T.risks||[], VBp=PLN.vs_base_pct||{};
  const MH=()=>C.models_from!=null?`모델 ${S} ${C.models_from}개 → ${PL} 제안 <b>${C.models_to}개</b>${C.models_base!=null?`(${SE.base_kind==='RAW'?'현재 구성':esc(B)} ${C.models_base}개)`:''}`:`모델 ${B} ${C.models_base}개 → <b>${C.models_to}개</b>`;   // 12/7: 비교 기준은 판매 시즌
  const k13=(l,v,c)=>`<div class="k13"><span>${l}</span><b class="${c||''}">${v}</b></div>`;
  const LC=(A.layout||{}).category, f2=t=>{const ss=String(t||'').split(/(?<=다\.)\s+/); return ss.length>1?esc(ss.slice(0,-1).join(' '))+` <b class="ins">${esc(ss[ss.length-1])}</b>`:esc(t||'')};
  // 12/8 사용자: Category는 상품 구성 전략부터(잘 팔린 라벨 조합 확대 · 덜 팔린 라벨 조합은 고쳐서 확대 · 점진적 발주 확대) — 물량은 결과로 뒤에
  const ACT=x=>(x.act||[]).length?`<span class="csa">${x.act.map(a=>`<i>${esc(a)}</i>`).join('')}</span>`:'';   // 12/8 사용자: 행동 = 모델 추가·유지·제외, 컬러 추가, 사양 변경, 대상 지역 확대, 발주 증감
  const CSB=()=>`<div class="cs">${$('#ptH')&&$('#ptH').textContent.includes(LC.head||'\u0000')?'':`<div class="hq">${esc(LC.head)}</div>${LC.desc?`<p class="csd">${f2(LC.desc)}</p>`:''}`}
   <div class="csg"><div class="csc up"><div class="csh">▲ 판매율 지역 평균 이상 라벨 조합</div>${(LC.grow||[]).map(x=>`<div class="csi"><b>${esc(x.cell)}</b><span class="f">${esc(x.fact||'')}</span><p><span class="lb">할 일</span>${ACT(x)}${esc(x.how||'')}</p></div>`).join('')}</div>
   <div class="csc fx"><div class="csh">◆ 판매율 지역 평균 미만 · 판매 이력 없는 라벨 조합</div>${(LC.fix||[]).map(x=>`<div class="csi"><b>${esc(x.cell)}</b><span class="f">${esc(x.fact||'')}</span><p><span class="lb">할 일</span>${ACT(x)}${esc(x.fix||'')}</p>${x.then?`<p><span class="lb">다시 판단하는 조건</span> ${esc(x.then)}</p>`:''}</div>`).join('')}</div></div>
   ${LC.path?`<div class="csp"><span class="lb">성장 경로</span>${esc(LC.path)}</div>`:''}</div>`;
  const VOLB=()=>`<div class="h4 hx csv">물량 — 위 구성을 계산식으로 옮긴 결과</div>
   <div class="hs">${PL} ${esc(IN)} 물량 ${esc(CP.volume||VB)} ${n(vbT)}pcs → <b>${n(vtT)}pcs</b> (<b class="${cls(vp)}">${sg(vp)}</b> · 한국 <b class="${cls(VBp.KOR)}">${sg(VBp.KOR)}</b> · 중국 <b class="${cls(VBp.CHN)}">${sg(VBp.CHN)}</b>) · ${MH()}</div>
   ${v2Ref()}${C.recommend_basis?`<p class="note">${esc(C.recommend_basis)}</p>`:''}${C.order_note?`<p class="note"><b>${esc(C.order_note)}</b></p>`:''}
   <div class="r4">${RL.map(([k,l])=>`<div><span>${l}</span><p>${(t=>{const i=t.indexOf(' — '); return i>0?esc(t.slice(0,i))+`<span class="so2">→ ${esc(t.slice(i+3))}</span>`:esc(t)})(RN[k]||'–')}</p>${ev((C.reasons_evidence||{})[k],{label:'이유의 근거'})}</div>`).join('')}</div>`;
  const INS=()=>IT.length?`<div class="h4 hx">Insight</div><div class="i14">${IT.map((x,i)=>`<div><span class="n">${i+1}</span><div>${x.type?`<span class="chip">${esc(ITN(x.type))}</span> `:''}<span class="it1">${esc(x.text||x.title)}</span>${x.so?`<div class="so">→ ${esc(x.so)}</div>`:''}${x.show_evidence?ev(x.evidence):''}</div></div>`).join('')}</div>`:'';
  const KCB=()=>KC.length?`<div class="krcn"><div class="h4">한국과 중국은 이렇게 다르게 팔렸습니다</div><div class="tw"><table class="kct kc14"><colgroup><col style="width:17%"><col style="width:26%"><col style="width:26%"><col style="width:31%"></colgroup><tr><th></th><th>한국</th><th>중국</th><th>그래서 ${PL}</th></tr>${KC.map(x=>`<tr><td><b>${esc(x.topic||x.what)}</b></td><td>${esc(x.kor)}</td><td>${esc(x.chn)}</td><td>${esc(x.so)}</td></tr>`).join('')}</table></div></div>`:'';
  const CSHEAD=()=>`${CSB()}${INS()}${(C.decision_evidence||[]).length?`<div class="h4">제안을 바꾼 근거</div><div class="grid g2">${C.decision_evidence.map(x=>`<article class="card" style="padding:15px"><h3 style="margin:0 0 7px">${esc(x.title)}</h3>${(x.paragraphs||[]).map(p=>`<p style="margin:0 0 7px">${esc(p)}</p>`).join('')}<p style="margin:0 0 7px"><b>${esc(x.decision)}</b></p>${pcards(x.products||[],'비교 품번')}${ev(x.evidence,{label:'수치와 출처'})}</article>`).join('')}</div>`:''}${VOLB()}${KCB()}`;
  const R13HEAD=()=>LC&&LC.head?CSHEAD():`${C.recommend_headline?`<div class="hq">${esc(C.recommend_headline)}</div>`:`<div class="hq">${PL} ${esc(IN)}${(c=>{const k=c.charCodeAt(0)-0xAC00; return k>=0&&k<11172?(k%28?'은':'는'):'은'})((IN||'').slice(-1))} ${esc(CP.volume||VB)} 대비 <b class="${cls(vp)}">${vp<0?Math.abs(vp).toFixed(1)+'%':sg(vp)}</b> ${verb}</div>`}
   <div class="hs">물량 ${esc(CP.volume||VB)} ${n(vbT)}pcs → ${PL} <b>${n(vtT)}pcs</b> <span class="rg">(한국 <b class="${cls(VBp.KOR)}">${sg(VBp.KOR)}</b> · 중국 <b class="${cls(VBp.CHN)}">${sg(VBp.CHN)}</b>)</span> · ${MH()}</div>
   ${v2Ref()}${C.recommend_basis?`<p class="note">${esc(C.recommend_basis)}</p>`:''}
   ${C.order_note?`<p class="note"><b>${esc(C.order_note)}</b></p>`:''}
   <div class="r4">${RL.map(([k,l])=>`<div><span>${l}</span><p>${(t=>{const i=t.indexOf(' — '); return i>0?esc(t.slice(0,i))+`<span class="so2">→ ${esc(t.slice(i+3))}</span>`:esc(t)})(RN[k]||'–')}</p>${ev((C.reasons_evidence||{})[k],{label:'이유의 근거'})}</div>`).join('')}</div>
   ${IT.length?`<div class="h4 hx">Insight</div><div class="i14">${IT.map((x,i)=>`<div><span class="n">${i+1}</span><div>${x.type?`<span class="chip">${esc(ITN(x.type))}</span> `:''}<span class="it1">${esc(x.text||x.title)}</span>${x.so?`<div class="so">→ ${esc(x.so)}</div>`:''}${x.show_evidence?ev(x.evidence):''}</div></div>`).join('')}</div>`:''}
   ${(C.decision_evidence||[]).length?`<div class="h4">제안을 바꾼 근거</div><div class="grid g2">${C.decision_evidence.map(x=>`<article class="card" style="padding:15px"><h3 style="margin:0 0 7px">${esc(x.title)}</h3>${(x.paragraphs||[]).map(p=>`<p style="margin:0 0 7px">${esc(p)}</p>`).join('')}<p style="margin:0 0 7px"><b>${esc(x.decision)}</b></p>${pcards(x.products||[],'비교 품번')}${ev(x.evidence,{label:'수치와 출처'})}</article>`).join('')}</div>`:''}
   ${KC.length?`<div class="krcn"><div class="h4">한국과 중국은 이렇게 다르게 팔렸습니다</div><div class="tw"><table class="kct kc14"><colgroup><col style="width:17%"><col style="width:26%"><col style="width:26%"><col style="width:31%"></colgroup><tr><th></th><th>한국</th><th>중국</th><th>그래서 ${PL}</th></tr>${KC.map(x=>`<tr><td><b>${esc(x.topic||x.what)}</b></td><td>${esc(x.kor)}</td><td>${esc(x.chn)}</td><td>${esc(x.so)}</td></tr>`).join('')}</table></div></div>`:''}`;
  const R13RISK=()=>RK.length?`<div class="h4" style="margin-top:12px">언제 다시 보나 — 점검 대상 · 시점 · 기준</div><div class="tw"><table class="kct"><colgroup><col style="width:36%"><col style="width:32%"><col style="width:32%"></colgroup><tr><th>점검 대상</th><th>언제 · 무엇을 본다</th><th>기준에 못 미치면</th></tr>${RK.map(x=>`<tr><td>${esc(x.what)}</td><td>${esc(x.check)}</td><td>${esc(x.then)}</td></tr>`).join('')}</table></div>`:'';
  $('#pt1').innerHTML=`<div class="r10">
   ${(R13||(LC&&LC.head))?R13HEAD():`   ${C.recommend_headline?`<div class="hq">${esc(C.recommend_headline)}</div>`:`<div class="hq">${PL} ${esc(IN)}${(c=>{const k=c.charCodeAt(0)-0xAC00; return k>=0&&k<11172?(k%28?'은':'는'):'은'})((IN||'').slice(-1))} ${esc(CP.volume||VB)} 대비 <b class="${cls(vp)}">${vp<0?Math.abs(vp).toFixed(1)+'%':sg(vp)}</b> ${verb}</div>`}
   <div class="hs">물량 ${esc(CP.volume||VB)} ${n(vbT)}pcs → ${PL} <b>${n(vtT)}pcs</b> <span class="rg">(한국 <b class="${cls((PLN.vs_base_pct||{}).KOR)}">${sg((PLN.vs_base_pct||{}).KOR)}</b> · 중국 <b class="${cls((PLN.vs_base_pct||{}).CHN)}">${sg((PLN.vs_base_pct||{}).CHN)}</b>)</span> · ${MH()} <span class="note">(${/입고$/.test(CP.volume||"")?`${SC.closed?"":"판매 진행 중 · "}${(P.meta||{}).sales_week||""} 기준`:`${S} 판매 시즌 입고 ${n(SC.stor_cy)}pcs`})</span></div>
   ${v2Ref()}${C.recommend_basis?`<p class="note">${esc(C.recommend_basis)}</p>`:''}
   ${C.order_note?`<p class="note"><b>${esc(C.order_note)}</b></p>`:''}
   <div class="r4">${RL.map(([k,l])=>`<div><span>${l}</span><p>${(t=>{const i=t.indexOf(' — '); return i>0?esc(t.slice(0,i))+`<span class="so2">→ ${esc(t.slice(i+3))}</span>`:esc(t)})(RN[k]||'–')}</p>${ev((C.reasons_evidence||{})[k],{label:'이유의 근거'})}</div>`).join('')}</div>
   ${KC.length?`<div class="krcn"><div class="h4">한국과 중국은 이렇게 다르게 팔렸습니다</div><div class="tw"><table class="kct"><tr><th></th><th>한국</th><th>중국</th><th>그래서 ${PL}</th></tr>${KC.map(x=>`<tr><td><b>${esc(x.topic||x.what)}</b></td><td>${esc(x.kor)}</td><td>${esc(x.chn)}</td><td>${esc(x.so)}</td></tr>`).join('')}</table></div></div>`:''}
`}
   <details class="evt"><summary>${R13?'왜 이 물량인가 — 점검 조건, 지역별 물량·TAG, 조합별 계산, 시장 참고':'왜 이 물량인가 — 지역별 물량·TAG, 라벨 조합별 계산'}</summary>${R13?R13RISK():''}
    ${T.headline||!CORE?`<p class="hl" style="margin:10px 0 6px">${esc(T.headline||'')}</p>`:''}${C.why||!CORE?`<p>${esc(C.why||'')}</p>`:''}
    <div class="tw"><table class="rgt"><tr><th></th><th>한국</th><th>중국</th><th>${esc(EX.name||'동남아 등')}</th><th>전체</th></tr>
     <tr><td>모델 수<div class="note">${B} → ${PL}</div></td><td>${mod(K.models_base,K.models_to)}</td><td>${mod(Cn.models_base,Cn.models_to)}</td><td>–</td><td>${mod(C.models_base,C.models_to)}</td></tr>
     <tr><td>물량(pcs)<div class="note">${VB} → ${PL}</div></td><td>${vol(vbK,K.volume_to)}</td><td>${vol(vbC,Cn.volume_to)}</td><td>${vol(vbE,vtE)}</td><td>${vol(vbT,vtT)}</td></tr>
     <tr><td>${S} 입고(pcs)<div class="note">참고</div></td><td>${n(SK.stor_cy)}</td><td>${n(SCn.stor_cy)}</td><td>${n(EX.stor_cy)}</td><td>${n(SC.stor_cy)}</td></tr>
     ${(()=>{const q=o=>(SC.closed?o.st_cy:(o.est_close_st??o.st_cy)); return `<tr><td>${S} ${SC.closed?'판매율':'예상 마감 판매율'}<div class="note">${Y} 마감${P.v2?' · 판매 요약 기준(입고 전체 대비). 기간 판매율은 PART 1 표':''}</div></td><td>${q(SK)??'–'}%<div class="note">${SK.ly_close_st??'–'}%</div></td><td>${q(SCn)??'–'}%<div class="note">${SCn.ly_close_st??'–'}%</div></td><td>${q(EX)??'–'}%<div class="note">${EX.ly_close_st??'–'}%</div></td><td>${q(SC)??'–'}%<div class="note">${SC.ly_close_st??'–'}%</div></td></tr>`})()}
     ${(!CORE||K.tag||Cn.tag)?`<tr><td>정가(TAG) 기준<div class="note">${S}에 지역 평균 이상 팔린 모델의 정가 가운데값(판매 수량 기준 — 많이 팔린 정가 쪽)</div></td><td>${won((K.tag||{}).now)}</td><td>${yuan((Cn.tag||{}).now)}</td><td>–</td><td>–</td></tr>
     <tr><td>정가(TAG) 제안</td><td><b>${esc((K.tag||{}).to||'–')}</b></td><td><b>${esc((Cn.tag||{}).to||'–')}</b></td><td>–</td><td>–</td></tr>`:''}</table></div>
    <p class="note" style="margin:4px 0 0">${esc(C.region_count_note||'한 모델이 여러 지역에 나가므로 지역별 모델 수의 합은 전체보다 큽니다.')} ${C.other_regions_note?`${esc(C.other_regions_note)} (기준 ${n(vbE)}pcs).`:(()=>{const ru=String((PLN&&PLN.etc_rule)||''); if(!ru) return ''; const m=ru.match(/×\s*1\((.+)\)\s*$/); if(m) return `동남아 등은 ${esc(CP.volume||VB)}와 같은 ${n(vbE)}pcs로 둡니다(${esc(m[1])}).`; return `동남아 등은 ${esc(CP.volume||VB)} ${n(vbE)}pcs에 한국+중국 물량과 같은 증감률을 적용해 ${n(PLN.ETC!=null?PLN.ETC:vtE)}pcs로 잡습니다.`})()}</p>
    <div class="h4" style="margin-top:14px">${P.v2?'호조 라벨 조합은 줄이지 않습니다 — 라벨 조합('+CAXN+') × 지역별 계산':(R13?'판매율이 지역 평균 이상인 라벨 조합의 발주를 늘립니다 — 라벨 조합('+CAXN+')별 계산':'판매율이 지역 평균 이상인 라벨 조합의 발주를 늘립니다 — 라벨 조합(라이프스타일 × 핏)별 계산')}</div>${cellsHtml}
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
    <tr><td>정가(TAG) 기준<div class="note">${S} 평균 이상 모델(그 지역 평균 판매율 이상)의 TAG 가운데값</div></td><td>${won((K.tag||{}).now)}</td><td>${yuan((Cn.tag||{}).now)}</td><td>–</td><td>–</td></tr>
    <tr><td>정가(TAG) 제안</td><td><b>${esc((K.tag||{}).to||'–')}</b></td><td><b>${esc((Cn.tag||{}).to||'–')}</b></td><td>–</td><td>–</td></tr></table></div>
   <p class="note" style="margin:4px 0 0">한 모델이 여러 지역에 나가므로 지역별 모델 수의 합은 전체보다 큽니다.</p>
   ${(()=>{const CL=SC.cells; if(!CL||!(CL.rows||[]).length) return ''; const rd=CP.volume&&!/입고$/.test(CP.volume);
     const AL=(P.alloc||{}), CT=AL.cells_to||null, LF=AL.life||{};
     const rows=CL.rows.filter(r=>r.n_cy||r.n_base||(CT||[]).some(c=>c.lifestyle===r.lifestyle&&c.fit===r.fit&&c.models_to));
     const kc=(r,k)=>{const g=r.reg||{}; return ((g.KOR||{})[k]||0)+((g.CHN||{})[k]||0)};
     const m28=r=>{if(!CT) return null; const c=CT.find(c=>c.lifestyle===r.lifestyle&&c.fit===r.fit); return c?(c.models_to||0):0};
     const v28=r=>{const c=((LF[r.lifestyle]||{}).cells||{})[r.fit]; if(!c) return m28(r)?null:0; const k=c.KOR, h=c.CHN; if(k==null&&h==null) return null; return (k||0)+(h||0)};
     const vc=v=>/늘릴 후보/.test(v)?'up':(/많이 실음/.test(v)?'dn':'eq');
     const ps=(a,b)=>a&&b!=null?`<span class="${cls(pc(a,b))}">${sg(pc(a,b))}</span>`:'–';
     return `<details class="evt"><summary>판매율 평균 이상 라벨 조합의 발주는 수요 추정보다 많은가? — 라벨 조합별 ${S} 수요 · ${rd?CP.volume:B} · ${PL} 제안</summary>
     <p class="note" style="margin:6px 0">${esc(PKT(CL.rule))}. 물량은 모두 한국+중국 합계(pcs)입니다.${CT?` ${PL} 물량 = 유지하는 라벨 조합은 그 라벨 조합의 수요만큼(시장 성장 가정 반영, 모델 수와 무관), 빼는 라벨 조합의 몫은 새 라벨 조합에 같은 라이프스타일 모델당 수요만큼 주고 남으면 유지하는 라벨 조합에 수요 비례로 더한 계산값.`:''}</p>
     <div class="tw"><table class="cellt"><tr><th${CAXT()}>${CAXN}</th><th>${S} 모델</th><th>${S} ${SC.closed?'판매율':'예상 마감 판매율'}</th><th>${S} 입고</th><th>수요</th><th>${B} 모델</th>${rd?`<th>${CP.volume}</th><th>발주 ÷ 수요</th>`:''}${CT?`<th>${PL} 모델</th><th>${PL} 물량</th><th>${S} 입고 대비</th>${rd?`<th>${CP.volume} 대비</th>`:''}`:''}<th>판정</th></tr>
     ${rows.map(r=>{const v=v28(r), m=m28(r); return `<tr><td><b>${esc(r.lifestyle)}</b> × ${esc(r.fit)}${r.hit?' <span class="chip">잘 팔림</span>':''}</td><td>${r.n_cy}</td><td>${r.n_cy?((SC.closed?r.st_cy:r.est_close_st)??'–')+'%':'–'}</td><td>${n(kc(r,'stor'))}</td><td>${n(kc(r,'demand'))}</td><td>${r.n_base}</td>${rd?`<td>${n(r.ord_kc||0)}</td><td>${r.ord_vs_demand!=null&&r.n_cy&&r.n_base?r.ord_vs_demand.toFixed(2)+'배':'–'}</td>`:''}${CT?`<td><b>${m??'–'}</b></td><td><b>${v==null?(m?'계산 불가':'–'):n(v)}</b></td><td>${v!=null&&kc(r,'stor')?ps(kc(r,'stor'),v):'–'}</td>${rd?`<td>${v!=null&&r.ord_kc?ps(r.ord_kc,v):'–'}</td>`:''}`:''}<td><span class="mv ${vc(r.verdict)}">${esc(PKT(r.verdict))}</span></td></tr>`}).join('')}</table></div>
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
   return `<div><span class="note">${lbl}</span> ${n(a)} → <b>${n(b)}</b> <span class="${cls(p)}">${a?sg(p):(b?'신규 추가':'')}</span></div>`};
 if(LS.length&&LS.every(x=>x.short)){
  const kcv=x=>{const R_=x.regions||{}; const a=(((SL[x.value]||{}).regions||{}).KOR||{}).vol_base||0, a2=(((SL[x.value]||{}).regions||{}).CHN||{}).vol_base||0; return [a+a2,(R_.KOR||{}).volume_to||0,(R_.CHN||{}).volume_to||0]};
  $('#pt2').innerHTML=`<div class="l10">${LS.map(x=>{const [vb,k,c]=kcv(x), v=k+c, p=pc(vb,v); return `<div class="lr10">
   <div class="top"><b class="nm">${esc(x.value)}</b><span class="note">모델</span>${mc(x.move)}${vb||v?`<span class="note">물량</span><span class="mv ${p>=5||(!vb&&v)?'up':(p<=-5?'dn':'eq')}">${p>=5||(!vb&&v)?'▲ 늘림':(p<=-5?'▼ 줄임':(Math.round(p*10)/10>0?'■ 소폭 늘림':(Math.round(p*10)/10<0?'■ 소폭 줄임':'■ 그대로')))}</span>`:''}<span class="kv">모델 ${x.models_base} → <b>${x.models_to}</b></span><span class="kv">물량 ${n(vb)} → <b>${n(v)}pcs</b> <b class="${cls(p)}">${vb?sg(p):(v?'신규 추가':'')}</b></span></div>
   <p class="sh">${esc(x.short)}</p>
   <details class="evt"><summary>자세히</summary>
    <div class="vp2" style="margin:8px 0">${lv(x,'KOR','한국')}${lv(x,'CHN','중국')}</div>
    ${x.sku_to!=null?`<div class="note">컬러 수 기준 구성 ${x.sku_base??'–'} → 제안 ${x.sku_to} · ${S} 판매 모델 ${x.models_from}개 · 한국+중국 물량 비중 기준 ${x.share_from??'–'}% → 제안 ${x.share_to??'–'}%</div>`:''}
    <p class="wy" style="margin:8px 0 0">${esc(x.why)}</p></details></div>`}).join('')}</div>
   <p class="note" style="margin:8px 0 0">모델 수 늘림·줄임·유지 = ${B} 대비 모델 수 변화(+5% 이상 / −5% 이하 / 그 사이). 물량은 한국+중국 합계, ${VB} 대비.</p>`;
  // 12/7 사용자: 오른쪽 빈칸에 라이프스타일 모델 비중 변화(이전 시즌 → 차기 시즌, %p) 막대
  const LC={Street:'#e07b39',Oldmoney:'#9aa3ae',Sportive:'#12a5c1',Wellness:'#1aa56b',Outdoor:'#4c9f5a',Premium:'#8b6fd6',Daily:'#6b7a90'};
  const tf=LS.reduce((a,x)=>a+(x.models_from||0),0), tt=LS.reduce((a,x)=>a+(x.models_to||0),0);
  // 12/7 사용자: 눈금은 판매 수량 비중이 아니라 같은 단위(모델 수)인 호조 모델 비중 — 호조 = 판매 시즌 판매율이 아이템 평균 이상(scale.py _hits, 평균 이상 모델 비율과 같은 기준)
  const HC={}; let HT=0; if(window.__ACCHOT){Object.assign(HC,window.__ACCHOT.by||{}); HT=window.__ACCHOT.n||0;} else {const ST_=P.styles||{}, ks=Object.keys(P.cy_labels||{}).filter(k=>((ST_[k]||{}).stor||0)>0), T_=ks.reduce((a,k)=>a+ST_[k].stor,0), S_=ks.reduce((a,k)=>a+(ST_[k].sale||0),0), av=T_?S_/T_*100:null;   // 12/22 용품 v2: 용품 페이지는 새 판정(ne_acc_v2 → window.__ACCHOT)
   if(av!=null) ks.forEach(k=>{if((ST_[k].sale||0)/ST_[k].stor*100>=av){const v=(P.cy_labels[k]||{}).lifestyle||'TBA'; HC[v]=(HC[v]||0)+1; HT++;}});}
  const HAV=((((P.scale||{}).hits||{}).cy||{}).TTL||{}).avg_st;
  if(tf&&tt){ const R1=v=>Math.round(v*10)/10;
   const rows=LS.map(x=>{const a=R1((x.models_from||0)/tf*100), b=R1((x.models_to||0)/tt*100), hn=HC[x.value]||0, hs=HT?R1(hn/HT*100):null, d=R1(b-a), ef=(hs!=null&&a)?Math.round(hs/a*100)/100:null; return {x,a,b,hn,hs,d,ef}});
   const mxs=Math.max(1,...rows.map(r=>Math.max(r.a,r.b,r.hs||0)));
   const bar=(v,c,tick,tl)=>`<div class="lmB"><i style="width:${v/mxs*100}%;background:${c}"></i>${tick!=null?`<em style="left:${tick/mxs*100}%"><small class="${tick/mxs<0.15?'lmK0':''}">${tl} · ${tick}%</small></em>`:''}</div><span class="lmV">${v}%</span>`;
   const ok=rows.filter(r=>r.ef!=null&&(r.x.models_from||0)>0);
   const mv=rows.slice().sort((p,q)=>q.d-p.d), hi=mv[0], lo=mv[mv.length-1];
   const hl=r=>`${esc(r.x.value)}(호조 모델 비중 ${r.hs}% · 모델 비중 ${r.a}%→${r.b}%)`, cut=rows.filter(r=>r.hs!=null&&r.hs>r.a&&r.d<0), add=rows.filter(r=>r.hs!=null&&r.hs<r.a&&r.d>0);
   const msg=(hi&&hi.d>0?`${esc(hi.x.value)} 모델 비중을 ${hi.a}%→${hi.b}%(+${hi.d}%p)로 가장 많이 늘리고`:'')+(lo&&lo.d<0?`${hi&&hi.d>0?', ':''}${esc(lo.x.value)}는 ${lo.a}%→${lo.b}%(${lo.d}%p)로 가장 많이 줄입니다.`:'.')
     +(HT?(cut.length?` ${S} 호조 모델 비중이 모델 비중보다 높은데 ${PL} 모델 비중을 줄인 라이프스타일은 ${cut.map(hl).join(', ')}입니다.`:` ${S} 호조 모델 비중이 모델 비중보다 높은 라이프스타일 가운데 ${PL} 모델 비중을 줄인 곳은 없습니다.`)
        +(add.length?` 호조 모델 비중이 모델 비중보다 낮은데 ${PL} 모델 비중을 늘린 라이프스타일은 ${add.map(hl).join(', ')}입니다.`:` 호조 모델 비중이 모델 비중보다 낮은 라이프스타일 가운데 ${PL} 모델 비중을 늘린 곳은 없습니다.`):'');
   // 12/7 사용자: 왼쪽과 따로 놀지 않게 — 각 라이프스타일 줄 오른쪽에 그 줄의 막대를 붙인다
   const L10=$('#pt2 .l10'); if(L10){
    L10.insertAdjacentHTML('afterbegin',`<div class="lmHd"><span></span><span class="lmRc lmT"><span>${S} 모델 비중<small> (${tf}개${HT?` · 눈금 = 호조 모델 비중, 호조 ${HT}개`:''})</small></span><span>${PL} 모델 비중<small> (${tt}개)</small></span><span>±%p</span></span></div>`);
    L10.querySelectorAll(':scope > .lr10').forEach((el,i)=>{const r=rows[i]; if(!r) return; const c=LC[r.x.value]||'#b8bcc8';
     const L=document.createElement('div'); L.className='lmL'; while(el.firstChild) L.appendChild(el.firstChild); el.appendChild(L); el.classList.add('lmRow'); el.dataset.life=r.x.value;
     el.insertAdjacentHTML('beforeend',`<div class="lmRc"><span class="lmC">${bar(r.a,c+'88',r.hs,'호조 '+r.hn+'개')}</span><span class="lmC">${bar(r.b,c,null)}</span><span class="lmD ${r.d>0?'p':(r.d<0?'n':'')}">${r.d>0?'+':''}${r.d}</span></div>`);});
    L10.insertAdjacentHTML('afterend',`<div class="lmF">${ok.length?`<div class="lmE"><span class="note">${S} 호조 모델 비중이</span> ${ok.slice().sort((p,q)=>q.ef-p.ef).map(r=>r.hn?`<span class="lmQ ${r.ef>=1?'p':'n'}">${esc(r.x.value)} 모델 비중의 ${r.ef.toFixed(2)}배</span>`:`<span class="lmQ n">${esc(r.x.value)} 호조 0개</span>`).join('')}</div>`:''}${HT?`<div class="note" style="margin-top:6px">호조 = ${window.__ACCHOT?window.__ACCHOT.rule:`${S} 판매율이 아이템 평균${HAV!=null?`(${HAV}%)`:''} 이상인 모델(평균 이상 모델 비율과 같은 기준)`}. ${S} 모델 ${Object.keys(P.cy_labels||{}).length}개 중 호조 ${HT}개, 호조 모델 비중 = 그 라이프스타일 호조 모델 수 ÷ 호조 ${HT}개.</div>`:''}<div class="lmM">${msg}</div></div>`);}
  }
 } else
 $('#pt2').innerHTML=`<div class="t2"><div class="lh"><span>라이프스타일</span><span>모델 수 ${B} → ${PL}</span><span>컬러 수 ${B} → ${PL}</span><span>물량(pcs) ${VB} → ${PL}</span><span>물량 비중 <i class="k0"></i>${VB} <i class="k1"></i>${PL}</span><span>이유</span></div>${LS.map(x=>`<div class="lr">
   <div class="nm"><b>${esc(x.value)}</b>${mc(x.move)}</div>
   <div class="md"><b>${x.models_base} → ${x.models_to}개</b><div class="note">${dm(x.models_base,x.models_to)} · ${S} 판매 시즌 ${x.models_from}개</div></div>
   <div class="md">${x.sku_to!=null?`${x.sku_base??'–'} → <b>${x.sku_to}</b><div class="note">${S} ${x.sku_from??'–'}개</div>`:'–'}</div>
   <div class="vp2">${lv(x,'KOR','한국')}${lv(x,'CHN','중국')}</div>
   <div class="br"><div><i class="b0" style="width:${(x.share_from||0)/mx*100}%"></i><span>${(x.share_from??'–')}%</span></div><div><i class="b1" style="width:${(x.share_to||0)/mx*100}%"></i><span>${(x.share_to??'–')}%</span></div></div>
   <div class="wy">${esc(x.why)}</div></div>`).join('')}</div>
   <p class="note" style="margin:8px 0 0">모델 수 늘림·줄임·유지 = ${B} 대비 모델 수 변화(+5% 이상 / −5% 이하 / 그 사이). 물량은 ${VB} 대비이고, ${S} 판매 시즌 숫자는 참고로 함께 적었습니다.</p>`;
 const NW=T.new||[], HR=T.hero||[];
 const strip=(lbl,html)=>html?`<div class="sg"><div class="sl">${lbl}</div><div class="srow">${html}</div></div>`:'';
 $('#pt3').innerHTML=`<div class="t3s">${NW.length||!CORE?`<div class="h3">신규로 넣을 것 <span class="note">${NW.length}묶음 · ${NW.reduce((a,x)=>a+(x.count||0),0)}개</span></div>`:''}
   ${NW.map(x=>{const mlb=[...new Set([...(x.products||[]),...(x.like?[x.like]:[]),...((x.why||'').match(/\b[0-9][A-Z]{4}[A-Z0-9]{4,5}\b/g)||[])])].filter(c=>P.styles[c]).map(pcard).join(''), mk=(x.cites||[]).filter(i=>(P.market||{})[i]).map(mcard).join('');
     return `<div class="nw2"><div class="nt"><div class="nh"><b>${esc(x.name)}</b><span class="chip">${esc(x.lifestyle||'')}</span><b class="ct">${x.count}개</b></div>
     <div class="note">${esc(x.labels||'')}</div><p>${esc(x.why||'')}</p></div><div class="nc">${strip('MLB 닮은 상품 (판매 시즌)',mlb)}${strip('시장 상품',mk)}</div></div>`}).join('')}
   ${HR.length||!CORE?`<div class="h3" style="margin-top:18px">주력으로 밀 것 <span class="note">${HR.length}개</span></div>
   <div class="hrow">${HR.map(h=>`<div class="hi2">${pcard(h.part_cd)}${(h.lifestyle||h.why||!CORE)?`<p><span class="chip">${esc(h.lifestyle||'')}</span> ${esc(h.why||'')}</p>`:''}${pcards((h.products||((h.why||'').match(/\b[0-9][A-Z]{4}[A-Z0-9]{4,5}\b/g)||[])).filter(c=>c!==h.part_cd),'문장에 나온 MLB 품번')}</div>`).join('')}</div>`:''}</div>`;
})();
// 파트 1: 평균 이상 모델 비율
(function(){const H=(P.scale||{}).hits, el=$('#hits'); if(!H||!el) return; const SE=(P.meta&&P.meta.seasons)||{}, S=SE.sales||'26F', L=(SE.ly||'25F')+' 마감';
 const RN={TTL:'전체',KOR:'한국',CHN:'중국'};
 const row=(ses,lbl,r)=>{const h=(H[ses]||{})[r]; if(!h) return ''; const k=h.hit_rate?h.hit_stor_share/h.hit_rate:null; const vd=k==null?'':(k>=1.1?`<span class="mv up">입고 비중이 더 큼</span> <span class="note">입고 비중 ÷ 모델 수 비중 = ${k.toFixed(2)}배(1.10배 이상)</span>`:(k<=0.9?`<span class="mv dn">입고 비중이 더 작음</span> <span class="note">입고 비중 ÷ 모델 수 비중 = ${k.toFixed(2)}배(0.90배 이하)</span>`:`<span class="mv eq">입고 비중과 모델 수 비중이 비슷함</span> <span class="note">입고 비중 ÷ 모델 수 비중 = ${k.toFixed(2)}배</span>`));
  return `<tr class="${r==='TTL'?'hT':''}${r==='TTL'&&ses==='ly'?' hS':''}"><td>${lbl}</td><td>${RN[r]}</td><td>${h.n}개 중 <b>${h.hits}개</b></td><td><b>${pc1d(h.hit_rate)}%</b></td><td>${pc1d(h.avg_st)}%</td><td>${pc1d(h.hit_stor_share)}%</td><td>${pc1d(h.hit_sale_share)}%</td><td>${vd}</td></tr>`};
 el.innerHTML=`<div class="card" style="margin-top:6px"><h3 style="margin-top:0">평균 이상 모델 비율 — 판매율이 지역·시즌 평균 이상인 모델 수와 그 모델의 입고 비중</h3>
  <div class="tw"><table class="hitt"><tr><th>시즌</th><th>지역</th><th>판매율 평균 이상 모델</th><th>평균 이상 모델 비율</th><th>평균 판매율</th><th>그 모델의 입고 비중</th><th>그 모델의 판매 비중</th><th>입고 비중 ÷ 모델 수 비중</th></tr>
  ${['TTL','KOR','CHN'].map(r=>row('cy',S,r)).join('')}${['TTL','KOR','CHN'].map(r=>row('ly',L,r)).join('')}</table></div>
  <p class="note" style="margin:8px 0 0">판매율 평균 이상 모델 = 판매율이 그 지역·시즌 평균 이상인 모델. 마지막 열 = 그 모델들의 입고 비중 ÷ 그 모델들의 모델 수 비중. 1배보다 크면 판매율 평균 이상 모델의 모델당 입고가 나머지 모델보다 많았고, 1배보다 작으면 적었습니다.</p>
  ${pcards(((H.cy||{}).TTL||{}).hit_codes||[],`${S} 판매율 평균 이상 모델 (판매량 순)`)}</div>`;})();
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


# 12/7 사용자: 라이프스타일 막대를 세 단계로 — 판매 현황(호조 눈금) → RAW 현재 구성 → 제안, 단계마다 시즌 이름 + 모델 수 · 비중.
# --ls3 일 때만 페이지 끝에 붙는다(기본 결과 바이트 그대로). 기존 두 막대(.lmRc)·머리글(.lmHd)·아래 칩(.lmF)을 바꿔 그린다.
# 12/7 2차: 막대 라벨 조합 전체 = 100%, 비교 기준 = 판매 시즌(태그·변화·메시지 모두 판매 시즌 대비 먼저, RAW 현재 구성은 다음), 설명은 '기준·설명 보기'로 접음.
LS3_JS = r"""<style>.lmRow.l3,.lmHd.l3{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr)}.l3R{display:grid;grid-template-columns:repeat(3,minmax(0,1fr)) 112px;gap:14px;align-items:start}.l3H{font-size:12.5px;font-weight:700;color:#3a3a3c;line-height:1.35}.l3H small{display:block;font-weight:400;color:#6b7280}.l3H .ar{color:#9aa1ad;font-weight:700;margin-left:4px}.l3C{display:flex;flex-direction:column;gap:5px;min-width:0}.l3V{white-space:nowrap;font-size:12.5px;color:#4b5563}.l3V b{font-size:14.4px;font-weight:800;color:#1f2937}.l3C .lmB{flex:none;width:100%;height:16px;border-radius:8px}.l3C .lmB i{border-radius:8px}.l3R>.l3C:nth-child(3) .l3V,.l3R>.l3C:nth-child(3) .l3V b{color:#1d4ed8}.l3R>.l3C:nth-child(3) .l3V{font-weight:800;font-size:13.5px}.l3R>.l3C:nth-child(3) .l3V b{font-size:16px}.l3K{font-size:11px;color:#555;white-space:nowrap;min-height:14px}.l3D{text-align:right;line-height:1.3;align-self:center}.l3D .lmD{display:block}.l3D small{display:block;font-size:11px;color:#6b7280;white-space:nowrap}.l3W{display:block;font-size:11px;color:#b42318;margin-top:4px}.l3X{margin-top:8px}.lmHd.l3>.l3G{display:block!important;position:absolute;top:-34px;right:0;max-width:560px;text-align:right;font-size:10px;line-height:1.4;color:#8a909b}#pt2{position:relative}.l3S{display:flex;flex-direction:column;gap:2px;margin:4px 0 2px;font-size:13px}.l3S .kv{margin:0}.l3X .lmM{margin-top:8px}@media(max-width:1100px){.lmRow.l3,.lmHd.l3{grid-template-columns:1fr}}</style>
<script>(function(){function run(){
 const L10=document.querySelector('#pt2 .l10'), HD=L10&&L10.querySelector(':scope > .lmHd'); if(!HD||HD.classList.contains('l3')) return;
 const T=A.plan_top||{}, SE=(P.meta&&P.meta.seasons)||{}, S=SE.sales||'26F', PL=SE.plan||'27F', B=(SE.base_label||PL)+' RAW', CP=((P.scale||{}).category||{}).compare||{}, VBS=S+' 입고', VR=CP.volume||VBS;
 const LC={Street:'#e07b39',Oldmoney:'#9aa3ae',Sportive:'#12a5c1',Wellness:'#1aa56b',Outdoor:'#4c9f5a',Premium:'#8b6fd6',Daily:'#6b7a90'};
 const R1=v=>Math.round(v*10)/10, f1=v=>v.toFixed(1), sg=v=>(v>0?'+':'')+v.toFixed(1), n0=v=>Math.round(v||0).toLocaleString('en-US'), by={}; (T.lifestyles||[]).forEach(x=>by[x.value]=x);
 const cnt=o=>{const r={}; Object.values(o||{}).forEach(v=>{const k=(v||{}).lifestyle||'TBA'; r[k]=(r[k]||0)+1}); return r};
 const CYL=P.cy_labels||{}, NYL=P.ny_labels||{}, nC=Object.keys(CYL).length, nN=Object.keys(NYL).length, CC=cnt(CYL), NC=cnt(NYL);
 const CT=(P.alloc||{}).cells_to||null, AT={}; (CT||[]).forEach(c=>AT[c.lifestyle]=(AT[c.lifestyle]||0)+(c.models_to||0));
 const SL={}; ((P.scale||{}).lifestyles||[]).forEach(x=>SL[x.value]=x); const rg=(R,k)=>(((R||{}).KOR||{})[k]||0)+(((R||{}).CHN||{})[k]||0);
 // 호조 = 판매 시즌 판매율이 아이템 평균 이상(scale.py _hits 와 같은 기준)
 const HC={}; let HT=0; if(window.__ACCHOT){Object.assign(HC,window.__ACCHOT.by||{}); HT=window.__ACCHOT.n||0;} else {const ST_=P.styles||{}, ks=Object.keys(CYL).filter(k=>((ST_[k]||{}).stor||0)>0), T_=ks.reduce((a,k)=>a+ST_[k].stor,0), S_=ks.reduce((a,k)=>a+(ST_[k].sale||0),0), av=T_?S_/T_*100:null;   // 12/22 용품 v2
  if(av!=null) ks.forEach(k=>{if((ST_[k].sale||0)/ST_[k].stor*100>=av){const v=(CYL[k]||{}).lifestyle||'TBA'; HC[v]=(HC[v]||0)+1; HT++;}});}
 const HAV=((((P.scale||{}).hits||{}).cy||{}).TTL||{}).avg_st;
 const els=[...L10.querySelectorAll(':scope > .lr10')];
 const rows=els.map(el=>{const v=el.dataset.life||((el.querySelector('.nm')||{}).textContent||'').trim(), x=by[v]||{}, SR=(SL[v]||{}).regions;
   const s=nC?(CC[v]||0):(x.models_from||0), r=nN?(NC[v]||0):(x.models_base||0), t=x.models_to||0, w=[];
   if(x.models_from!=null&&x.models_from!==s) w.push(`${S} 판매 모델 ${s}개 ≠ 분석 ${x.models_from}개`);
   if(x.models_base!=null&&x.models_base!==r) w.push(`${B} ${r}개 ≠ 분석 ${x.models_base}개`);
   if(CT&&(AT[v]||0)!==t) w.push(`라벨 조합별 제안 합 ${AT[v]||0}개 ≠ ${t}개`);
   return {el,v,x,s,r,t,w,hn:HC[v]||0,vs:rg(SR,'stor_cy'),vr:rg(SR,'vol_base'),vt:rg(x.regions,'volume_to')}});
 const ts=rows.reduce((a,o)=>a+o.s,0), tr=rows.reduce((a,o)=>a+o.r,0), tt=rows.reduce((a,o)=>a+o.t,0); if(!ts||!tr||!tt) return;
 const MV_=lsMoves(rows.map(o=>o.v));   // 맨 위 요약과 같은 공통 계산
 rows.forEach(o=>{o.sp=R1(o.s/ts*100); o.rp=R1(o.r/tr*100); o.tp=R1(o.t/tt*100); o.hs=HT?R1(o.hn/HT*100):null; o.dS=R1(o.tp-o.sp); o.dR=R1(o.tp-o.rp); o.ef=(o.hs!=null&&o.sp)?Math.round(o.hs/o.sp*100)/100:null;
   // 12/7 사용자: 기준은 판매 시즌 — 모델 태그 = 제안 모델 비중이 판매 시즌 모델 비중보다 5% 이상 많으면 키운다 / 5% 이상 적으면 줄인다(기존 ±5% 규칙과 같은 성격)
   o.mv=((MV_||{})[o.v]||{}).mv||'유지'; o.pv=o.vs?(o.vt/o.vs-1)*100:null;});
 const mc=m=>`<span class="mv ${m==='키운다'?'up':(m==='줄인다'?'dn':'eq')}">${m==='키운다'?'▲':(m==='줄인다'?'▼':'■')} ${m==='키운다'?'모델 비중 늘림':(m==='줄인다'?'모델 비중 줄임':'모델 비중 유지')}</span>`;
 const vtag=o=>{const p=o.pv; if(p==null) return o.vt?'<span class="mv up">▲ 신규 추가</span>':'<span class="mv eq">■ 그대로</span>'; return p>=5?'<span class="mv up">▲ 늘림</span>':(p<=-5?'<span class="mv dn">▼ 줄임</span>':`<span class="mv eq">■ ${R1(p)>0?'소폭 늘림':(R1(p)<0?'소폭 줄임':'그대로')}</span>`)};
 const bar=(v,n,c,tick,tl)=>`<div class="l3C"><div class="l3V">${n}개 · <b>${f1(v)}%</b></div><div class="lmB"><i style="width:${Math.min(100,v)}%;background:${c}"></i>${tick!=null?`<em style="left:${Math.min(100,tick)}%"></em>`:''}</div><div class="l3K">${tick!=null?tl:'&nbsp;'}</div></div>`;
 HD.classList.add('l3'); HD.innerHTML=`<span></span><span class="note l3G">태그 = ${PL} 제안 모델 비중이 ${S}보다 5% 이상 많으면 모델 비중 늘림 · 5% 이상 적으면 모델 비중 줄임 · 물량은 ${VBS} 대비${HT?(window.__ACCHOT?` · 호조 = ${window.__ACCHOT.rule}`:` · 호조 = ${S} 판매율이 아이템 평균${HAV!=null?`(${HAV}%)`:''} 이상인 모델`):''}</span><span class="l3R"><span class="l3H">${S} 판매 현황<span class="ar">→</span><small>${ts}개${HT?` · 눈금 = 호조 ${HT}개 중 비중`:''}</small></span><span class="l3H">${B} 현재 구성<span class="ar">→</span><small>${tr}개</small></span><span class="l3H">${PL} 제안<small>${tt}개</small></span><span class="l3H" style="text-align:right">변화<small>${S} 대비<br>(${B} 대비)</small></span></span>`;
 rows.forEach(o=>{const c=LC[o.v]||'#b8bcc8', old=o.el.querySelector(':scope > .lmRc'); if(old) old.remove(); o.el.classList.add('l3');
  const nmE=o.el.querySelector('.nm'); if(nmE) nmE.style.fontSize=(parseFloat(getComputedStyle(nmE).fontSize)*1.2).toFixed(1)+'px';   // 12/7 사용자: 라이프스타일 이름 20% 크게
  const tp=o.el.querySelector('.top'); if(tp){const M=tp.querySelectorAll('.mv'), K=tp.querySelectorAll('.kv'), dr=o.t-o.r;
   if(M[0]) M[0].outerHTML=mc(o.mv); if(M[1]) M[1].outerHTML=vtag(o);
   const mt=`<span class="kv">모델 ${S} ${o.s}개(${f1(o.sp)}%) → ${PL} 제안 <b>${o.t}개(${f1(o.tp)}%)</b> <span class="note">· 현재 구성 ${B} ${o.r}개에서 ${dr>0?dr+'개 늘림':(dr<0?(-dr)+'개 줄임':'그대로')}</span></span>`;
   // 12/16 사용자 검토: 첫 숫자는 발주 기준(VR) 대비 — 판매 시즌 입고 대비(+188%)는 참고로만
   const pvR=(VR!==VBS&&o.vr)?(o.vt/o.vr-1)*100:null, pvM=VR!==VBS?pvR:o.pv;
   const vl=VR!==VBS?`<span class="kv">물량 ${VR} ${n0(o.vr)} → ${PL} 제안 <b>${n0(o.vt)}pcs</b> <b class="${pvM==null?'':(pvM>=5?'p':(pvM<=-5?'n':''))}">${pvM==null?(o.vt?'신규 추가':''):sg(R1(pvM))+'%'}</b> <span class="note">· 참고 ${VBS} ${n0(o.vs)}pcs</span></span>`
     :`<span class="kv">물량 ${VBS} ${n0(o.vs)} → ${PL} 제안 <b>${n0(o.vt)}pcs</b> <b class="${o.pv==null?'':(o.pv>=5?'p':(o.pv<=-5?'n':''))}">${o.pv==null?(o.vt?'신규 추가':''):sg(R1(o.pv))+'%'}</b></span>`;
   K.forEach(k=>k.remove()); tp.insertAdjacentHTML('afterend',`<div class="l3S">${mt}${vl}</div>`);}
  o.el.insertAdjacentHTML('beforeend',`<div class="l3R">${bar(o.sp,o.s,c+'55',HT?o.hs:null,`┆ 호조 ${o.hn}개 · ${o.hs!=null?f1(o.hs):''}%`)}${bar(o.rp,o.r,c+'99',null)}${bar(o.tp,o.t,c,null)}<div class="l3D"><span class="lmD ${o.dS>0?'p':(o.dS<0?'n':'')}">${sg(o.dS)}%p</span><small>${S} 대비</small><small>${B} 대비 ${sg(o.dR)}%p</small>${o.w.length?`<span class="l3W">${esc(o.w.join(' · '))}</span>`:''}</div></div>`);});
 const ok=rows.filter(o=>o.ef!=null&&o.s>0);
 const hiLo=k=>{const m=rows.slice().sort((p,q)=>q[k]-p[k]); return [m[0],m[m.length-1]]}, [hS,lS]=hiLo('dS'), [hR,lR]=hiLo('dR');
 const hl=o=>`${esc(o.v)}(${S} 호조 비중 ${f1(o.hs)}% · ${S} 모델 비중 ${f1(o.sp)}% → ${PL} 제안 ${f1(o.tp)}% · ${B} ${f1(o.rp)}%)`, cut=rows.filter(o=>o.hs!=null&&o.hs>o.sp&&o.dS<0), add=rows.filter(o=>o.hs!=null&&o.hs<o.sp&&o.dS>0);
 const mvTxt=(hi,lo,a,ak,bk,k)=>(hi&&hi[k]>0?`${esc(hi.v)} 모델 비중을 ${f1(hi[ak])}%(${hi[bk]}개) → ${f1(hi.tp)}%(${hi.t}개)로 가장 많이 늘리고(${sg(hi[k])}%p)`:'')+(lo&&lo[k]<0?`${hi&&hi[k]>0?', ':''}${esc(lo.v)} 모델 비중을 ${f1(lo[ak])}%(${lo[bk]}개) → ${f1(lo.tp)}%(${lo.t}개)로 가장 많이 줄입니다(${sg(lo[k])}%p).`:'.');
 const msg=`${PL} 제안은 ${S} 판매 현황 대비 `+mvTxt(hS,lS,0,'sp','s','dS')
   +(HT?(cut.length?` ${S} 호조 비중이 모델 비중보다 높은데 ${PL} 제안에서 ${S}보다 줄인 곳은 ${cut.map(hl).join(', ')}입니다.`:` ${S} 호조 비중이 모델 비중보다 높은 라이프스타일 가운데 ${PL} 제안에서 ${S}보다 줄인 곳은 없습니다.`)
      +(add.length?` ${S} 호조 비중이 모델 비중보다 낮은데 ${PL} 제안에서 ${S}보다 늘린 곳은 ${add.map(hl).join(', ')}입니다.`:` ${S} 호조 비중이 모델 비중보다 낮은 라이프스타일 가운데 ${PL} 제안에서 ${S}보다 늘린 곳은 없습니다.`):'')
   +` 현재 구성(${B})과 비교하면 `+mvTxt(hR,lR,0,'rp','r','dR');
 const ex=(nC&&nC!==ts?` ${S} 판매 모델 ${nC}개 중 ${nC-ts}개는 위 라이프스타일 밖입니다.`:'')+(nN&&nN!==tr?` ${B} ${nN}개 중 ${nN-tr}개는 위 라이프스타일 밖입니다.`:'');
 const F=L10.nextElementSibling&&L10.nextElementSibling.classList.contains('lmF')?L10.nextElementSibling:null, LG=(F||L10).nextElementSibling; if(LG&&LG.classList.contains('note')&&/모델 수 늘림/.test(LG.textContent)) LG.remove();
 const html=`<div class="lmF">${ok.length?`<div class="lmE"><span class="note">${S} 호조 비중이 모델 비중의 몇 배 → ${PL} 제안 모델 비중(${S} 대비)</span> ${ok.slice().sort((p,q)=>q.ef-p.ef).map(o=>`<span class="lmQ ${o.ef>=1?'p':'n'}">${esc(o.v)} ${o.hn?'호조 비중 ÷ 모델 비중 = '+o.ef.toFixed(2)+'배':'호조 0개'} → 제안 모델 비중 ${sg(o.dS)}%p</span>`).join('')}</div>`:''}</div>`;
 if(F) F.outerHTML=html; else L10.insertAdjacentHTML('afterend',html);}
 if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',run); else run();})();</script>"""


# 12/7 사용자: 아래쪽 파트 재구성(--restruct STEM 일 때만 페이지 끝에 붙는다 — 기본 결과 바이트 그대로).
# WHY(ov) 해체(지금 무슨 일이 → 1번 파트 도입, 27F RAW 미입력·조합 배분·라벨 강약·모델 하나하나 고르기 블록은 화면에서만 뺌 — analysis 키는 그대로)
# · 판매 + 한국과 중국 → 1번 파트 · 라인별 전략 + 27F 구성(라벨 조합별 매트릭스·모델 목록) → 한 파트 · 파트 번호·바로가기 다시 매김.
RESTRUCT_JS = r"""<style>.rsH{margin:30px 0 12px}.rsH h3{font-size:19px;margin:0;color:#1d2a5b}.rsH p{margin:4px 0 0;color:#6b6660;font-size:14px}.rsH .k{font-family:Outfit,sans-serif;font-size:12px;letter-spacing:.12em;color:#3b5bdb;font-weight:700;margin-right:8px}
.rsW{display:grid;gap:12px}.rsW>.big{font-size:21px;font-weight:700;line-height:1.4;margin:0}.rsW .kpis{margin:0;grid-template-columns:repeat(3,minmax(0,1fr))}.rsA{display:block;position:relative;top:-70px;height:0}.rsW .why2{gap:12px}.r3n{background:#fff;border-radius:18px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.05);padding:18px 20px;margin:0 0 12px}.r3n .nh{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:0 0 10px}.r3n .nh .r3t{font-size:19px;font-weight:800;line-height:1.35}.r3n .nh .ct{margin-left:0;font-size:15px;font-weight:800;color:#1d4ed8}.r3c{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:22px;align-items:start}.r3c>div{min-width:0}.r3c .lb{font-size:13px;color:#6b6660;margin:0 0 8px;line-height:1.5}.r3c .wy{font-size:15px;line-height:1.7;margin:0}.r3g{display:grid;grid-template-columns:repeat(auto-fill,minmax(100px,108px));gap:8px}.r3g .mc,.r3g .pc{width:auto}.r3s{font-size:12px;font-weight:700;color:#6e6e73;margin:0 0 6px}.r3h{display:grid;gap:10px}.r3r{display:grid;grid-template-columns:minmax(80px,100px) minmax(0,3fr) minmax(0,1.6fr);gap:18px;align-items:start;background:#fff;border-radius:18px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.05);padding:14px 16px}.r3r>div{min-width:0}.r3r .pc{width:100%}.r3k .pc .im,.r3k .pc img{max-height:80px;object-fit:contain}.r3r>div:last-child{border-left:1.5px dashed #c9ced8;padding-left:14px}.r3g .pc,.r3k .pc{overflow:hidden}.r3g .pc *,.r3k .pc *{font-size:10px!important;letter-spacing:-.3px}.r3r>div:first-child .pc .im,.r3r>div:first-child .pc img{max-height:90px;object-fit:contain}.r3g .pc .im,.r3g .pc img,.r3g .mc img{max-height:80px;object-fit:contain}.r3r .wy{font-size:15px;line-height:1.7;margin:6px 0 0}.r3k{display:grid;gap:8px}.r3r .pc .q,.r3n .pc .q{display:none}@media(max-width:900px){.r3c,.r3r{grid-template-columns:1fr}.r3r>div:first-child{max-width:100px}}</style>
<style>
/* 공통 틀 — 글자 4단계: 파트 28 · 섹션 헤드라인 20 · 본문 15 · 포인트/근거 14·13 */
main section.rsec.part .ph h2{font-size:28px!important;font-weight:800!important;line-height:1.3}
html body main section.rsec.part h3,html body main section.rsec.part .rsH h3,html body main section.rsec.part h2:not(.ph h2),html body main section.rsec.part div.tt,html body main section.rsec.part h4,html body main section.rsec.part p.big{font-size:20px!important;font-weight:800!important;line-height:1.4}
main section.rsec.part .rsH p,main section.rsec.part h3 .note,main section.rsec.part h3 small{font-size:14px!important;font-weight:400!important}
main section.rsec.part p:not(.note){font-size:15px;line-height:1.7}
main section.rsec.part .note,main section.rsec.part li{font-size:14px}
main section.rsec.part details>summary{font-size:13px}
/* 섹션 틀 부품(②~④ 단계에서 씀) */
.sec{margin:26px 0 0}.sec-h{font-size:20px;font-weight:800;line-height:1.4;margin:0 0 8px;color:#1d1d1f}.sec-d{font-size:15px;line-height:1.75;margin:0 0 10px}.sec-pt{margin:0 0 10px;padding-left:18px}.sec-pt li{font-size:14px;line-height:1.65;margin:0 0 4px}

/* 섹션 틀 */
main section.rsec.part .sec{margin:30px 0 0;padding:22px 0 0;border-top:1px solid #e3e6ee}
main section.rsec.part .ph+.sec,main section.rsec.part .rsA+.sec{border-top:0;padding-top:4px}
.sec-h .sk{font-family:Outfit,sans-serif;color:#3b5bdb;margin-right:8px}
.sec-d{max-width:980px}.dna3.dna5{grid-template-columns:140px minmax(0,1fr) minmax(0,1fr) minmax(0,1.15fr) 418px!important}.dna5>div{font-size:15px!important;line-height:1.65!important;padding:14px 16px!important;align-self:stretch}.dna5 .h{font-size:13px!important;font-weight:800!important;color:#1d2a5b!important;background:#eef2fa!important;letter-spacing:0!important}.dna5 .ax{font-size:15px!important;color:#1d2a5b}.dna5 .dsc{padding:12px!important}.dna5 .dsc .pcs{display:flex!important;flex-wrap:wrap;gap:8px}.dna5 .dsc .pc{width:124px!important;height:214px!important;flex:none;box-sizing:border-box;padding:7px;overflow:hidden}.dna5 .dsc .pc img{width:100%;height:86px!important;object-fit:contain}.dna5 .dsc .pc .n{font-size:11px!important;line-height:1.3!important;height:2.6em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}.dna5 .dsc .pc .c{font-size:10px!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.dna5 .dsc .pc .r3{font-size:9.5px!important}.dna5 .dsc .pc .r3 b{font-size:11px!important}.dna5 .dsc .pc .q{display:block!important;font-size:10px!important;margin-top:6px;color:#3b5bdb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.dna5 .dsc .pc .r3+.q{display:none!important}@media(max-width:1200px){.dna3.dna5{grid-template-columns:1fr!important}.dna5 .h{display:none}}.r3h .r3r{background:#eef2fa!important;box-shadow:none!important;border:1px solid #dbe3f3}.r3h .r3r .pc{background:#fff!important}.r3h .r3r>div:last-child{border-left-color:#b9c6e4!important}#top .tier .tt{font-size:22px!important;font-weight:800!important;color:#1d2a5b}#top .hq{font-size:20px!important;font-weight:800!important;line-height:1.4}#top .nm{font-size:18px!important;font-weight:800!important}#top .t3s>.h3{font-size:18px!important;font-weight:800!important}#top .r3n .nh .r3t{font-size:16px!important}#top .sh{font-size:15px!important}#top .kct th,#top .kct td{font-size:14px!important;line-height:1.6}#top .kct tr>*:first-child{width:210px;font-weight:700}.r3h .r3r>div:first-child .pc{background:#1d2a5b!important;border-color:#1d2a5b!important}.r3h .r3r>div:first-child .pc .n{color:#fff!important}.r3h .r3r>div:first-child .pc .c,.r3h .r3r>div:first-child .pc .q{color:#c9d2ff!important}.r3h .r3r>div:first-child .r3s{color:#1d2a5b!important;font-weight:800!important}table.cellt td:last-child,table.cellt th:last-child{white-space:normal!important;min-width:280px}main table.evx{display:block;max-width:100%;overflow-x:auto;min-width:0!important}.sec-d b.ins{display:inline!important;color:#1d2a5b;font-weight:800}.sec-pt li b{display:inline!important}.sec-pt li b{color:#1d2a5b;margin-right:2px}#top .r4 p{font-size:14px!important;color:#4a4f5c}#top .r4 p .so2{font-size:15.5px!important;color:#1d2a5b!important;font-weight:800!important;margin-top:8px}.r3g .mc .t{padding:6px 7px}.r3g .mc .b{font-size:10px!important;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.r3g .mc .p{font-size:10.5px!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.r3g .mc .sb{font-size:10px!important}/* 12/7 카드 규격 통일 — 보고서 안 모든 상품·시장 카드(근거 접힘 안 포함): 폭 124 · 사진 86 · 이름 11px 2줄 · 품번/가격 10px 한 줄 */main section.rsec .pcs,main section.rsec .mcs{display:flex!important;flex-wrap:wrap;gap:8px;align-items:flex-start;grid-template-columns:none!important}main section.rsec .pc,main section.rsec .mc{width:124px!important;min-width:0!important;max-width:124px!important;flex:none!important;box-sizing:border-box;padding:7px!important;font-size:11px!important;vertical-align:top}main section.rsec .pc img,main section.rsec .mc img{width:100%!important;height:86px!important;max-height:86px!important;object-fit:contain!important;aspect-ratio:auto!important}main section.rsec .pc .n,main section.rsec .mc .n{font-size:11px!important;line-height:1.3!important;font-weight:700;display:-webkit-box!important;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-top:4px}main section.rsec .pc .c,main section.rsec .mc .b,main section.rsec .mc .p{font-size:10px!important;line-height:1.4!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}main section.rsec .mc .t{padding:4px 0 0!important}main section.rsec .mc .sb{font-size:10px!important}main section.rsec .pc .r3{font-size:9.5px!important}main section.rsec .pc .r3 b{font-size:11px!important}main section.rsec .pc>div:not(.n):not(.c):not(.r3),main section.rsec .pc small{font-size:10px!important;line-height:1.4!important}main section.rsec .im{display:flex!important;flex-wrap:wrap;gap:8px;align-items:flex-start}main section.rsec .im>.pcs,main section.rsec .im>.mcs{display:contents!important}details.scx{margin-top:8px}details.scx>summary{cursor:pointer;font-size:12.5px;font-weight:700;color:#3b5bdb}details.scx .note{margin-top:6px}.sec-ev table{display:block;max-width:100%;overflow-x:auto}.r3h{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}.r3h .r3r{grid-template-columns:124px minmax(0,1fr) auto!important;column-gap:14px!important;padding:14px!important}.r3h .r3r .wy{font-size:14px!important;line-height:1.65!important}.r3h .r3r>div:last-child{min-width:0!important;max-width:268px!important;padding-left:12px!important}.r3h .r3k{flex-wrap:nowrap!important}.r3h .r3r>div:last-child{max-width:none!important}@media(max-width:1200px){.r3h{grid-template-columns:1fr!important}}#bridge .step{grid-template-columns:minmax(0,760px) auto!important;justify-content:start;gap:20px;align-items:start}#bridge .step .t{font-size:15px}#bridge .step .note{font-size:13.5px;line-height:1.6}#bridge .thumbs.lg{display:flex;flex-wrap:wrap;gap:8px}#bridge .thumbs.lg figure{width:96px;margin:0}#bridge .thumbs.lg img{width:96px;height:84px;object-fit:contain}#bridge .thumbs.lg figcaption{font-size:10px;line-height:1.3}html body main section.rsec.part .sec-f div.tt{font-size:16px!important}.sec-f{margin:14px 0 0}.sec-f>*{margin-top:0}
details.sec-ev{margin:12px 0 0;background:#f6f7fa;border-radius:12px;padding:8px 14px}details.sec-ev>summary{cursor:pointer;font-size:13px;font-weight:700;color:#3b5bdb}details.sec-ev[open]>summary{margin-bottom:10px}
.sec-dir{list-style:none;padding:0;margin:0 0 6px;display:grid;gap:8px}.sec-dir li{background:#fff;border:1px solid #e6e8ee;border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.6}.sec-dir .mv{display:inline-block;font-size:12px;font-weight:800;color:#fff;background:#1d2a5b;border-radius:6px;padding:1px 7px;margin-right:8px}.sec-dir b{font-size:15px}.sec-dir .t{display:block;color:#4a4f5c;margin-top:2px}
.lnx-g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.lnx{background:#fff;border-radius:16px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 24px rgba(0,0,0,.05);padding:16px 18px}
.lnh{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 8px}.lnh b{font-size:17px}.lnh .vb{font-size:12px;font-weight:800;color:#fff;background:#3b5bdb;border-radius:6px;padding:2px 8px}.lnh .mn{margin-left:auto;font-weight:800;color:#1d4ed8;font-size:15px}
.lnx p{font-size:14px!important;line-height:1.65;margin:0 0 8px;color:#333}.lnx ul{margin:0;padding:0;list-style:none;display:grid;gap:5px}.lnx li{font-size:13.5px!important;line-height:1.55;color:#4a4f5c}.lnx li b{display:inline-block;min-width:52px;color:#1d1d1f;margin-right:4px}
@media(max-width:900px){.lnx-g{grid-template-columns:1fr}}

/* 결론 상자 */
.pend .c p{font-size:16px!important;font-weight:700!important;line-height:1.6}
.pend .s li{font-size:15px!important;font-weight:400!important;line-height:1.55;margin-bottom:10px}
.pend .s li b{display:block;font-weight:800;font-size:15px;color:#fff}
.pend .s li span{display:block;font-size:13.5px;font-weight:400;color:#c9d2ff;margin-top:3px;line-height:1.6}
/* 상품 카드 규격 하나: 폭 124 · 사진 86 · 이름 2줄 고정 · 품번·TAG 1줄 */
.r3g{display:flex!important;flex-wrap:wrap;gap:8px}.r3k{display:flex!important;flex-wrap:wrap;gap:8px}
.r3g .pc,.r3g .mc,.r3k .pc,.r3r>div:first-child .pc{width:124px!important;height:214px!important;flex:none;box-sizing:border-box;padding:7px;overflow:hidden;vertical-align:top}.r3r .pc .q{display:block!important;font-size:10px!important;margin-top:6px;color:#3b5bdb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.r3r .pc .r3+.q{display:none!important}
.r3g .pc img,.r3g .mc img,.r3k .pc img,.r3r>div:first-child .pc img{width:100%;height:86px!important;max-height:86px!important;object-fit:contain}
.r3g .pc .n,.r3k .pc .n,.r3r .pc .n,.r3g .mc .n{font-size:11px!important;line-height:1.3!important;height:2.6em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.r3g .pc .c,.r3k .pc .c,.r3r .pc .c{font-size:10px!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.r3g .pc .r3,.r3k .pc .r3,.r3r .pc .r3{font-size:9.5px!important}.r3g .pc .r3 b,.r3k .pc .r3 b,.r3r .pc .r3 b{font-size:11px!important}
.r3r{grid-template-columns:124px minmax(0,1fr) auto!important;column-gap:20px}.r3r>div:last-child{min-width:140px;max-width:410px}
.r3c{grid-template-columns:minmax(0,1fr) auto!important}.r3c>div:last-child{max-width:530px}
</style><script>(function(){function run(){
 const q=s=>document.querySelector(s), SE=(P.meta&&P.meta.seasons)||{}, S=SE.sales||'26F', PL=SE.plan||'27F';
 const ov=q('#ov'), c1=q('#c1'), c2=q('#c2'), c5=q('#c5'), c6=q('#c6'); if(!ov||!c1||!c2||!c5||!c6||c1.dataset.rs) return; c1.dataset.rs='1';
 const mk=(t,c,h)=>{const e=document.createElement(t); if(c) e.className=c; if(h!=null) e.innerHTML=h; return e;};
 const H=(k,t,p)=>mk('div','rsH',`<h3><span class="k">${k}</span>${esc(t)}</h3>${p?`<p>${esc(p)}</p>`:''}`);
 const anc=id=>{const e=mk('span','rsA'); e.id=id; return e;};
 const after=(ref,...els)=>{let r=ref; els.forEach(e=>{if(!e) return; r.after(e); r=e;}); return r;};
 // ── 맨 위 3 Product: 신규 = 3번 파트(시장) 카드처럼 글 | 사진 격자 · 주력 = 추천마다 한 줄(상품 | 이유 | 문장에 나온 MLB 품번)
 const T3=A.plan_top||{}, NW=T3.new||[], HR=T3.hero||[], p3=q('#pt3'), CD=/\b[0-9][A-Z]{4}[A-Z0-9]{4,5}\b/g;
 // 12/8 사용자: Product = 27F RAW 대조(신규 추가 · 사양 변경 · 유지/시험) + 근거가 된 26S 실적 → 부족한 것 → 바꿀 사양·검증
 const CARD3=[...NW.map(x=>({...x,_k:'new'})),...HR.map(x=>({...x,_k:'hero'}))].filter(x=>(x.card||{}).raw_status);
 if(p3&&CARD3.length){
  const nm=c=>((P.styles||{})[c]||{}).prdt_nm||'';
  const one=(x,ix)=>{const c=x.card, raw=(c.raw||[]).filter(Boolean), cls={'신규 추가':'add','사양 변경':'mod','유지':'keep'}[c.raw_status]||'keep';
   const codes=[...new Set([...(x._k==='hero'&&x.part_cd?[x.part_cd]:[]),...raw,...(x.products||[]),...(x.like?[x.like]:[]),...(((x.why||'')+(c.carry||'')+(c.gap||'')+(c.change||'')).match(CD)||[])])].filter(k=>P.styles[k]);
   const mk=(x.cites||[]).filter(i=>(P.market||{})[i]);
   const rl=c.raw_status==='신규 추가'?`${esc((((P.meta||{}).seasons||{}).base_label)||PL)} RAW에 없음${raw.length?` · 가장 가까운 RAW 모델 ${raw.map(k=>`${k} ${esc(nm(k))}`).join(', ')}${c.raw_diff?` — ${esc(c.raw_diff)}`:''}`:''}`:`${esc((((P.meta||{}).seasons||{}).base_label)||PL)} RAW ${raw.map(k=>`${k} ${esc(nm(k))}`).join(', ')}${c.raw_diff?` — ${esc(c.raw_diff)}`:''}`;
   const row=(l,t)=>t?`<div class="p3l"><span>${l}</span><div>${esc(t)}</div></div>`:'';
   const g=(codes.length?`<div class="r3s">MLB 상품 (${esc(S)} 판매 · ${esc((((P.meta||{}).seasons||{}).base_label)||PL)} RAW)${mk.length?' · 시장 상품':''}</div>`:(mk.length?'<div class="r3s">시장 상품</div>':''))+`<div class="r3g">${codes.map(pcard).join('')}${mk.map(mcard).join('')}</div>`;
   const cf=c.confirm||{}, tl=c.trial?(/^시착/.test(cf.by||'')?'시착 후보':(/^수주/.test(cf.by||'')?'수주 확인 후보':(/^판매/.test(cf.by||'')?'판매 확인 후보':'시험 제안'))):'';
   return `<div class="r3n" id="p3-${esc(x._k==='hero'&&x.part_cd?x.part_cd:'new'+ix)}"><div class="nh"><span class="p3st ${cls}">${c.raw_status==='신규 추가'?'RAW에 새로 추가':(c.raw_status==='사양 변경'?'RAW 모델 사양 변경':(c.raw_status==='판매 확인 후보'?'제안 구성 제외 · 판매 확인 후보':'RAW 모델 유지'))}</span>${tl?`<span class="p3st try">${tl}</span>`:''}<span class="chip">${esc(x.lifestyle||'')}</span><span class="r3t">${esc(x.name||nm(x.part_cd)||x.part_cd||'')}</span>${x.count?`<b class="ct">${x.count}개</b>`:''}</div>
    <div class="r3c"><div><div class="p3raw">${rl}</div>${x.labels?`<div class="lb">${esc(x.labels)}</div>`:''}${row('근거가 된 26S 실적',c.carry)}${row('현재 구성에 부족한 것',c.gap)}${row('바꿀 사양 · 검증',c.change)}${row('시장 자료에 같은 사양이 있는 것',c.market)}${cf.by?row('확인 후 확정',[cf.by,cf.hold?'보류 조건: '+cf.hold:'',(cf.who||cf.when)?`${cf.when||''} ${cf.who||''}`.trim():''].filter(Boolean).join(' · ')):''}</div><details class="p3img"><summary>사진 · 시장 상품 보기</summary>${g}</details></div></div>`;};
  const grp=(t,f,note)=>{const L=CARD3.filter(f); return L.length?`<div class="h3" style="margin-top:14px">${t} <span class="note">${L.length}개${note?' · '+note:''}</span></div>${L.map(x=>one(x,NW.indexOf(NW.find(z=>z.name===x.name)))).join('')}`:''};
  p3.innerHTML=`<div class="t3s">${grp(`${esc((((P.meta||{}).seasons||{}).base_label)||PL)} RAW에 새로 추가`,x=>x.card.raw_status==='신규 추가','모델 수 변화표의 추가와 같음')}${grp('RAW 모델 사양 변경',x=>x.card.raw_status==='사양 변경')}${grp('RAW 모델 유지 · 시험',x=>x.card.raw_status==='유지'||x.card.raw_status==='판매 확인 후보')}</div>`;
 } else if(p3&&(NW.length||HR.length)){
  const nw=NW.map(x=>{const mlb=[...new Set([...(x.products||[]),...(x.like?[x.like]:[]),...((x.why||'').match(CD)||[])])].filter(c=>P.styles[c]), mk=(x.cites||[]).filter(i=>(P.market||{})[i]);
   const g=(mlb.length?`<div class="r3s">MLB 닮은 상품(${esc(S)} 판매)${mk.length?' · 시장 상품':''}</div>`:(mk.length?'<div class="r3s">시장 상품</div>':''))+`<div class="r3g">${mlb.map(pcard).join('')}${mk.map(mcard).join('')}</div>`;
   return `<div class="r3n"><div class="nh"><span class="chip">${esc(x.lifestyle||'')}</span><span class="r3t">${esc(x.name)}</span><b class="ct">${x.count}개</b></div><div class="r3c"><div><div class="lb">${esc(x.labels||'')}</div><p class="wy">${esc(x.why||'')}</p></div><div>${g}</div></div></div>`;}).join('');
  const hr=HR.map(h=>{const cs=[...new Set((h.why||'').match(CD)||[])].filter(c=>c!==h.part_cd&&P.styles[c]), n=cs.length;
   return `<div class="r3r"><div><div class="r3s">주력 상품</div>${pcard(h.part_cd)}</div><div><span class="chip">${esc(h.lifestyle||'')}</span><p class="wy">${esc(h.why||'')}</p></div><div>${n?`<div class="r3s">문장에 나온 MLB 품번</div><div class="r3k">${cs.map(pcard).join('')}</div>`:''}</div></div>`;}).join('');
  p3.innerHTML=`<div class="t3s">${NW.length?`<div class="h3">신규로 넣을 것 <span class="note">${NW.length}묶음 · ${NW.reduce((a,x)=>a+(x.count||0),0)}개</span></div>${nw}`:''}${HR.length?`<div class="h3" style="margin-top:18px">주력으로 밀 것 <span class="note">${HR.length}개</span></div><div class="r3h">${hr}</div>`:''}</div>`;
 }
 // ── 1번 파트: 지금 무슨 일이(도입) → 판매 → 한국과 중국
 const big=ov.querySelector('.ov2 .big'), wb=q('#whyBox'), kp=q('#kpis'), ws=wb?[...wb.children]:[];
 if(kp) [...kp.children].forEach(k=>{const l=((k.querySelector('.l')||{}).textContent||'').trim(); if(!l.startsWith(S)) k.remove();});   // 판매 시즌 판매율만(27F 물량·모델 수는 맨 위·4번 파트, 미입력 라벨 조합은 뺌)
 const w0=mk('div','why2'); if(ws[0]) w0.append(ws[0]);
 const intro=mk('div','ov2 rsW'); [big,kp,w0].forEach(e=>e&&intro.append(e));
 const ph=c1.querySelector(':scope>.ph');
 ph.querySelector('h2').textContent=`${S} 판매 — 무엇이 팔렸고, 한국과 중국은 어떻게 달랐나`;
 ph.querySelector('.pq').textContent=`${S}에 무엇이 팔리고 무엇이 막혔으며, 그것이 한국과 중국에서 어떻게 갈렸나`;
 after(ph, anc('ov'), H('①','지금 무슨 일이'), intro, H('②','무엇이 팔렸고 무엇이 막혔나','평균 이상 팔린 모델 수와 그 모델에 실은 물량 · 판매를 끌고 간 라벨값과 막은 라벨값'));
 const sw=q('#sowhat'); if(sw) sw.remove();   // 27F 결론은 맨 위·4번 파트에 한 번만
 const wr=mk('div','ov2 rsW'), w12=mk('div','why2'); ws.slice(1).forEach(w=>w12.append(w)); wr.append(w12);
 const RQ=((A.parts||{}).region||{}).question||'';
 const reg=[anc('c2'), H('③','한국과 중국',RQ), wr, q('#regv')];
 const fold1=c1.querySelector(':scope>details.fold'); let at=fold1?fold1.previousElementSibling:q('#subsec'); at=after(at,...reg);
 [...c2.children].filter(e=>!e.classList.contains('ph')&&e.id!=='end_region').forEach(e=>{ if(!e.contains(q('#regv'))) c1.insertBefore(e, fold1||q('#end_sales')); });
 // 결론 상자 하나로(판매 + 한국과 중국)
 const PS=(A.parts||{}).sales, PR=(A.parts||{}).region, es=q('#end_sales');
 if(es&&PS&&PR){ const st=[...(PS.strategy||[]),...(PR.strategy||[])], evs=[...(PS.evidence||[]),...(PR.evidence||[])];
  es.innerHTML=`<div class="pend"><div class="c"><div class="k">이 파트의 결론</div><p>${esc(PS.conclusion)}</p><p>${esc(PR.conclusion)}</p></div><div class="s"><div class="k">그래서 전략</div><ol>${st.map(s=>`<li>${esc(s)}</li>`).join('')}</ol></div></div>${evs.length?`<div class="pend-ev">${ev(evs,{label:'결론 근거 숫자'})}</div>`:''}`; }
 c2.remove(); ov.remove();
 // ── 4번 파트: 라인별 전략 + 라벨 조합별 매트릭스 + 모델 목록 + 가격·출고·컬러·시나리오
 const ph5=c5.querySelector(':scope>.ph');
 ph5.querySelector('h2').textContent=`${PL} 라인별 전략과 구성`;
 ph5.querySelector('.pq').textContent='라인마다 무엇을 지키고 줄이는지, 어느 라벨 조합에서 어떤 모델을 빼고 넣는지, 가격·출고·컬러는 어떻게 하는지';
 const L=q('#lines'), stg=c5.querySelector(':scope>details.apx-in'), g3=q('#grid3'), v2a=q('#v2a'), ra=q('#regionAssignments'), eff=c6.querySelector(':scope>details.fold3');
 const mxh=[...c6.children].find(e=>e.tagName==='H3'&&/모델별로 보기/.test(e.textContent)), mx=q('#mx'), br=q('#bridge');
 const folds=[...c6.querySelectorAll(':scope>details.fold')], e6=q('#end_plan'), e5=q('#end_line');
 after(ph5, H('①','라인별 방향','라인마다 지금 판매 · 이유 · 남길 사양 · 가격 · 물량 · 출고 시점'), L, anc('c6'), H('②','라벨 조합별 구성 — 라이프스타일 × 핏','라벨 조합을 누르면 계산 근거 · 라벨 조합 색은 '+S+' 판매'), v2a, g3, ra, eff, mxh, mx,
  H('③','모델 목록 — 무엇을 빼고 무엇을 넣나','줄마다 그 라벨 조합의 이유 · 사진을 누르면 스타일 카드'), br, H('④','가격 · 출고 시점 · 컬러·소재 · 시나리오'), stg, ...folds, e5, e6);
 if(mxh) mxh.style.margin='18px 0 8px';
 if(stg){const si=stg.querySelector('#stg'); if(si){si.style.marginTop='0'; stg.replaceWith(si);}}   // ④ 제목이 있으니 접힘 머리 없이 펼쳐 둔다
 c6.remove();
 // 모델 목록: 줄마다 그 줄의 이유(bridge.steps[].why) — 같은 라인 줄이 같은 글을 되풀이하지 않게
 const MV=((A.bridge||{}).steps||[]).filter(s=>s.delta);
 if(br){ br.querySelectorAll('.step').forEach((d,i)=>{const s=MV[i]; if(!s||!s.why) return; const n=d.querySelector(':scope>div:first-child>.note[style*="margin-top"]'); if(n) n.textContent=s.why;});
  br.querySelectorAll('.big .n small').forEach(e=>{e.textContent=e.textContent.replace('지금 '+PL+' RAW','현재 구성('+PL+' RAW)');}); }
 // ── 파트 번호 · 바로가기
 const parts=[...document.querySelectorAll('main section.rsec.part')];
 parts.forEach((s,i)=>{const pn=s.querySelector('.ph .pn'); if(pn) pn.textContent='PART '+String(i+1).padStart(2,'0');});
 const nav=q('.cnav'); if(nav){ const sh=t=>t.replace(/ — .*/,'').replace(/^(\S+) 판매$/,'$1 판매 · 한국과 중국');
  nav.innerHTML=`<a class="ch" href="#top">${PL} 큰 전략</a>`+parts.map((s,i)=>`<a class="ch" href="#${s.id}">${i+1} ${esc(sh(s.querySelector('.ph h2').textContent))}</a>`).join('')+(q('#apx')?'<a class="ch" href="#apx">부록</a>':''); }
 // ── 27F RAW 미입력 문구·표 열은 화면에서 뺀다(다시 그려지는 표도)
 const clean=root=>{ if(!root||!root.querySelectorAll) return;
  root.querySelectorAll('.note').forEach(n=>{if(/^\s*\S+ RAW 미입력\(/.test(n.textContent)) n.remove();});
  root.querySelectorAll('.idx .note').forEach(n=>{if(/→미입력$/.test(n.textContent)) n.textContent=n.textContent.replace(/→미입력$/,'');});
  root.querySelectorAll('table').forEach(t=>{const hr=t.rows[0]; if(!hr) return; const ix=[...hr.cells].findIndex(c=>/RAW 미입력 비율/.test(c.textContent)); if(ix>=0) [...t.rows].forEach(r=>{if(r.cells[ix]) r.deleteCell(ix);});
   [...t.rows].forEach(r=>{if(r.cells[1]&&/RAW 미입력 비율/.test(r.cells[1].textContent)) r.remove();});}); };
 // ── 12/7 재조립(기획서 2절): 섹션 = 헤드라인 → 설명 → 주요 포인트 → 그림 → 근거(접힘). 글은 A.layout
 const LY=A.layout||{}, f1s=t=>(String(t||'').split(/(?<=다\.)\s+/)[0]||'').replace(/(\d)장/g,'$1pcs');
 const SEC=(x,fig,ev,evl)=>{ if(!x) return null; const d=mk('div','sec');
  const ds=String(x.desc||'').split(/(?<=다\.)\s+/), dh=ds.length>1?esc(ds.slice(0,-1).join(' '))+` <b class="ins">${esc(ds[ds.length-1])}</b>`:esc(x.desc||'');   // 설명의 마지막 문장 = 그래서 무엇인가(인사이트) → 굵게
  d.innerHTML=`<h3 class="sec-h"><span class="sk">${esc(x.k||'')}</span>${esc(x.head)}</h3>${x.desc?`<p class="sec-d">${dh}</p>`:''}${(x.points||[]).length?`<ul class="sec-pt">${x.points.map(t=>{const m=/^([^:：]{1,6}):\s*/.exec(t); return `<li>${m?`<b>${esc(m[1])}</b> `+esc(t.slice(m[0].length)):esc(t)}</li>`;}).join('')}</ul>`:''}`;
  if(typeof fig==='string'){d.insertAdjacentHTML('beforeend',fig); fig=[];}
  const F=(fig||[]).filter(Boolean); if(F.length){const f=mk('div','sec-f'); F.forEach(e=>f.append(e)); d.append(f);}
  const E=(ev||[]).filter(Boolean); if(E.length){const g=mk('details','sec-ev'); g.innerHTML=`<summary>${esc(evl||'근거 보기')}</summary>`; E.forEach(e=>g.append(e)); d.append(g);}
  return d; };
 const kill=(...e)=>e.forEach(x=>x&&x.remove());
 // PART 01 — 26F 리뷰
 if(LY.sales){ const L1=LY.sales, ph1=c1.querySelector(':scope>.ph');
  ph1.querySelector('h2').textContent=`${S} 리뷰 — 무엇이 팔렸고 왜 그랬나`;
  ph1.querySelector('.pq').textContent=`${S}에 무엇이 팔리고 막혔는지, 한국과 중국은 어떻게 달랐는지, 가격·출고·컬러·소재는 어땠는지`;
  const sitA=q('#sitA'), hits=q('#hits'), rg=q('#regv'), rgc=rg&&rg.querySelector('.card'), rq=rgc&&rgc.querySelector('.rq');
  const prc=[...document.querySelectorAll('#stg .card')].find(c=>{const h=c.querySelector('h3'); return h&&h.textContent.trim()==='가격';});
  const ptw=prc&&prc.querySelector(':scope>.tw'), pev=prc&&prc.querySelector(':scope>details.evt');
  if(rgc){kill(rgc.querySelector(':scope>h3'), rgc.querySelector(':scope>p:not(.note)'));}
  const rRest=rgc?[...rgc.children].filter(e=>e!==rq):[];
  w0.querySelectorAll('.tx>.f,.tx>.rs').forEach(e=>e.remove());   // 섹션 헤드라인·설명과 같은 말이라 근거 줄과 사진만 남긴다
  const w0w=mk('div','ov2 rsW'); w0w.append(w0); const s1=SEC(L1[0],[kp],[w0w],`판매·판매율 변화 근거 — 라이프스타일 변화 · ${((P.meta||{}).seasons||{}).sales_closed?'마감 판매':'이번 주 판매'} · 관련 상품`), s2=SEC(L1[1],[sitA],[hits],'평균 이상 모델 비율 표 열기'),
        s3=SEC(L1[2],[rq,q('#pt1 .krcn')],[wr,...rRest],'지역별 자세히 · 판매량 상위 모델 · 고객이 산 시장 상품'), s4=SEC(L1[3],[ptw],[pev],'가격 근거 숫자');
  [...c1.querySelectorAll(':scope>.rsH')].forEach(e=>e.remove()); kill(intro, big, rg);
  after(c1.querySelector(':scope>#ov')||ph1, s1, s2, q('#c2'), s3, s4); }
 // PART 03 — DNA와 27F 방향
 const c4=q('#c4');
 if(LY.dna&&c4){ const L3=LY.dna, df=q('#dnafit'), d3=df&&df.querySelector('.dna3'), dir=q('#dir'), d0=dir&&dir.querySelector(':scope>.card'), dg=dir&&dir.querySelector(':scope>.grid'), xc=q('#xchk');
  const dtw=d0&&d0.querySelector(':scope>.tw'), dnt=dtw&&dtw.nextElementSibling&&dtw.nextElementSibling.classList.contains('note')?dtw.nextElementSibling:null;
  const IT=((A.directions||{}).items||[]);
  const rows=IT.length?`<ul class="sec-dir">${IT.map(it=>`<li><span class="mv">${esc(it.move||'')}</span><b>${esc(it.title)}</b><span class="t">${esc(f1s(it.text))}</span></li>`).join('')}</ul>`:'';
  if(d3){ const cells=[...d3.children]; const hs=cells.filter(e=>e.classList.contains('h')); if(hs[3]) hs[3].insertAdjacentHTML('afterend','<div class="h">'+((((P.meta||{}).seasons||{}).base_label)||'27F')+' 스타일</div>');
   for(let i=4;i<cells.length;i+=4){ const c4=cells[i+3]; if(!c4) break; const cd=c4.querySelector(':scope>div'); const nc=mk('div','dsc'); if(cd){ const pc=cd.querySelector('.pcs'); nc.append(pc||cd); cd.remove(); } c4.after(nc); }
   d3.classList.add('dna5'); }
  const s1=SEC(L3[0],[d3],df?[...df.children].filter(e=>e!==d3):[],'DNA 축별 근거');
  const s2=SEC(L3[1],null,[...(d0?[...d0.children].filter(e=>e!==dtw&&e!==dnt):[]), dg],'항목별 자세히 · 하지 않는 것'); if(s2){ if(!dtw) s2.querySelector('.sec-d').insertAdjacentHTML('afterend',rows); if(dtw){const f=mk('div','sec-f'); f.append(dtw); if(dnt) f.append(dnt); s2.insertBefore(f, s2.querySelector('.sec-ev'));} }
  const s3=SEC(L3[2],null,[xc],'대조 표 열기');
  const ph4=c4.querySelector(':scope>.ph'); kill(q('#dirH')); after(ph4,s1,s2,s3); kill(df,dir); }
 // PART 04 — 27F 구성
 if(LY.plan){ const L4=LY.plan, LN=((A.strategy||{}).lines||[]), stg2=q('#stg');
  ph5.querySelector('h2').textContent=`${PL} 구성 — 유지 · 제외 · 신규 추가 모델`;
  ph5.querySelector('.pq').textContent='라인마다 무엇을 지키고 줄이는지, 어느 라벨 조합에서 어떤 모델을 빼고 넣는지, 가격·출고·컬러·소재는 어떻게 하는지';
  const cards=stg2?[...stg2.querySelectorAll(':scope>.card, :scope>.grid')]:[], role=cards[0], regG=cards[1], pcG=cards[2], scG=stg2&&stg2.querySelector(':scope>.grid.g3');
  const lx=LN.length?`<div class="lnx-g">${LN.map(l=>{const P0=l.plan||{}; return `<div class="lnx"><div class="lnh"><b>${esc(l.line)}</b><span class="vb">${esc(l.verdict||'')}</span>${P0.models_now!=null?`<span class="mn">${P0.models_now} → ${P0.models_reco}개</span>`:''}</div><p>${esc(f1s(l.why))}</p><ul>${[['모델 수 · 사양',String(P0.spec||'').replace(/^남길 것은\s*/,'')],['가격',P0.price],['물량',String(P0.volume||'').replace(/^\S+ 물량\(계산식\):\s*/,'')],['출고',P0.timing]].filter(r=>r[1]).map(r=>`<li><b>${r[0]}</b> ${esc(f1s(r[1]))}</li>`).join('')}</ul></div>`;}).join('')}</div>`:'';
  const s1=SEC(L4[0],lx,[L,regG],'라인별 자세히 · 한국·중국 배정 전략');
  if(g3){kill(g3.querySelector('h3'));}
  const s2=SEC(L4[1],[g3,mxh,mx],[v2a,ra,eff],'모델 수 계산 근거 · 지역 배정 · 라벨별 판매율 표 열기');   // 매트릭스가 이 파트의 핵심이라 펼쳐 둔다
  const s3=SEC(L4[2],[br],[role],'역할별 모델 목록 열기');
  if(pcG) pcG.style.gridTemplateColumns='minmax(0,1fr)'; const s4=SEC(L4[3],null,pcG?[pcG]:[],'가격·출고·컬러·소재 자세히');
  if(scG) scG.querySelectorAll(':scope>.card').forEach(c=>{const ns=[...c.querySelectorAll(':scope>.note')]; if(ns.length>2){const d=mk('details','scx'); d.innerHTML='<summary>빠지는 모델 · 판매 위험 · 대안</summary>'; ns.slice(2).forEach(n=>d.append(n)); c.append(d);}});   // 시나리오 카드는 할 일 · 얻는 것 · 위험만 펼침
  const s5=SEC(L4[4],[scG],null);
  [...c5.querySelectorAll(':scope>.rsH, :scope>h3')].forEach(e=>e.remove());
  after(ph5, s1, q('#c6'), s2, s3, s4, s5); kill(stg2); }
 // ── 공통 틀(12/7 기획서 1절): 결론 상자 '그래서 전략' = 굵은 결론 + 줄바꿈 설명
 const fixPend=root=>(root||document).querySelectorAll('.pend .s li:not([data-fx])').forEach(li=>{li.dataset.fx='1'; const t=li.textContent, i=t.indexOf(' — '); if(i>0) li.innerHTML=`<b>${esc(t.slice(0,i))}</b><span>${esc(t.slice(i+3))}</span>`;});
 document.querySelectorAll('main section.rsec.part h3, main section.rsec.part h2:not(.ph h2), main section.rsec.part div.tt:not(.sec-f div.tt), main section.rsec.part h4, main section.rsec.part p.big').forEach(e=>{e.style.setProperty('font-size','20px','important'); e.style.setProperty('font-weight','800','important');});   // 섹션 헤드라인 20px 하나로(다른 규칙의 !important 보다 앞서게)
 document.querySelectorAll('.sec-f h3,.sec-f h4,.sec-f div.tt,.sec-ev h3,.sec-ev h4,.sec-ev div.tt').forEach(e=>{e.style.setProperty('font-size','16px','important');});   // 섹션 안 카드 제목은 16px
 fixPend(); new MutationObserver(()=>fixPend()).observe(q('main'),{childList:true,subtree:true});
 const M=q('main'); clean(M); new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1) clean(x.parentNode||x);}))).observe(M,{childList:true,subtree:true});
}
 if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',run); else run();})();</script>"""


ALI = re.compile(r"http://g\.search\d?\.alicdn\.com/img/bao/uploaded/i4/")
BRIEF_CSS = r"""
#ptH.u7sum{display:block;padding:20px 28px;margin:0 0 16px;border-radius:18px}#ptH.u7sum p{margin:0;color:#fff;font-size:18px;line-height:1.65;font-weight:600;word-break:keep-all;overflow-wrap:anywhere}#ptH.u7sum p:first-child{font-size:20px;font-weight:800}#ptH.u7sum p+p{margin-top:10px;padding-top:10px;border-top:1px solid rgba(255,255,255,.2)}
/* 같은 비교 수치는 한 곳에만 남기고, 상품 카드는 기존 상세 창을 공유한다. */
#ptH .ss27{margin:10px 0 2px;font-size:14px;line-height:1.6;color:#e4eafe;font-weight:500}#ptH .ss27 b{color:#fff}
.ltrend{margin:16px 0}.ltrend h3{margin:0 0 6px}.ltrend h4{margin:14px 0 6px;font-size:14px}.ltrend .ltn{font-weight:600;margin:6px 0}.ltw{overflow-x:auto}table.lt{border-collapse:collapse;font-size:13px}table.lt td{padding:5px 10px;border-bottom:1px solid var(--line);white-space:nowrap}table.lt td:first-child{color:var(--ink2)}.ltrend .p{color:var(--pos)}.ltrend .n{color:var(--neg)}.ltb{font-size:13px;line-height:1.8;margin:0}
.ltgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px}.ltg{display:flex;flex-direction:column;gap:2px;text-decoration:none;color:var(--ink);font-size:12px}.ltg img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;background:var(--chip)}.ltg small{color:var(--ink2)}
#ptH.u7sum.brief{display:flex;align-items:center;justify-content:space-between;gap:24px}
#ptH .brief-copy{flex:1;min-width:0}
#ptH.u7sum.brief .brief-label{color:#b6caff;letter-spacing:.06em;font-size:13px;margin-bottom:5px}
#ptH.u7sum.brief .brief-lead{font-size:clamp(19px,1.45vw,24px);font-weight:800;line-height:1.46;text-wrap:pretty}
#ptH.u7sum.brief .brief-evidence{font-size:15px;font-weight:500;color:#e4eafe;border:0;padding:0;margin:9px 0 13px}
.brief-metrics{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px 20px;font-size:13px;font-weight:500;color:#cfdbff;border-top:1px solid #ffffff38;padding-top:10px}
.brief-metrics strong{font-size:17px;margin-left:6px;font-weight:800;color:#fff}
.brief-metrics a{font-size:13px;text-decoration:none;color:#dbe6ff;margin-left:auto}
.brief-metrics a+a{margin-left:0}
body.u47 .brief-metrics{margin-top:15px}
body.u47 #ptH details>summary{cursor:pointer;font-size:13px;font-weight:600;color:#cfdbff;margin-top:10px}
body.u47 #ptH.u7sum.brief details .brief-evidence{font-size:14px;margin:5px 0 0}
body.u47 .mk-panel{scroll-margin-top:58px;padding:20px 22px;margin:12px 0 16px;border-top:3px solid #3754a5}
.mk-top{display:flex;align-items:center;gap:24px}
.mk-body{flex:1;min-width:0}
body.u47 .mk-body h3{font-size:20px;line-height:1.45;color:#172955;margin:8px 0 12px;word-break:keep-all;overflow-wrap:anywhere}
.mk-tag{font-size:12px;font-weight:750;color:#3b5bdb}
.mk-row{display:grid;grid-template-columns:96px 1fr;gap:10px;font-size:14px;align-items:baseline;line-height:1.55;padding:8px 0;border-top:1px solid #ebedf4;word-break:keep-all;overflow-wrap:anywhere}
.mk-row a{color:#3151ae;text-decoration:none}.mk-row a:hover{text-decoration:underline}
.mk-row strong{font-size:16px;color:#1d2a5b}.mk-row small{display:block;color:#627086;font-size:12px}.mk-row span{font-size:12px;color:#445a81}
.mk-gallery{width:48%;display:flex;justify-content:flex-end;gap:10px}
.mk-gallery:empty{display:none}
.mk-gallery a{flex:1;min-width:0;max-width:198px;overflow:hidden;display:block;color:#1d2a5b;text-decoration:none;background:#f6f8fc;border-radius:9px}
.mk-gallery a:hover{outline:2px solid #88a5ef}
.mk-gallery img{display:block;width:100%;height:clamp(134px,12vw,210px);object-fit:contain;background:#f2f4f8}
.mk-gallery small,.mk-gallery b{display:block;margin:5px 8px 0;font-size:12px;line-height:1.35}
.mk-gallery b{margin:1px 8px 7px;overflow-wrap:anywhere}.mk-gallery small{color:#526383}
body.u47 .mk-panel .note{font-size:12px;line-height:1.5;margin:10px 0 0}
body.u47 .mk-panel .brief-more{margin-top:8px}
body.u47 .u7g>.brief-more+.brief-more{margin-top:4px}
@media(max-width:1180px){.mk-top{display:block}.mk-gallery{width:100%;justify-content:flex-start;margin-top:10px}.mk-gallery img{height:158px}}
@media(max-width:640px){body.u47 .mk-panel{padding:14px}.mk-gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.mk-row{grid-template-columns:65px 1fr;gap:5px}.mk-row,.mk-row strong{font-size:13px}.mk-gallery img{height:136px}.mk-gallery a{max-width:none}.mk-body h3{font-size:17px!important}.brief-metrics a{margin-left:0}}
.brief-pair{display:flex;gap:10px}
.brief-item{width:clamp(125px,10.5vw,176px);border:0;background:#fff;border-radius:11px;display:flex;flex-direction:column;cursor:pointer;align-items:center;padding:7px;color:#1d2a5b;font:inherit;line-height:1.35}
.brief-item:hover,.brief-item:focus-visible{outline:3px solid #89b0ff;outline-offset:1px}
.brief-item img{width:100%;height:clamp(112px,9.3vw,160px);object-fit:contain;border-radius:6px}
.brief-item b{font-size:13px;margin:6px 0 2px}
.brief-item small{font-size:11px;font-weight:600;color:#56647d}
.brief-item .item-name{max-width:100%;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brief-line{display:flex;align-items:baseline;flex-wrap:wrap;gap:3px 12px}
body.u47 .rsec.part>.ph>:is(.pq,.u45c){margin:6px 0 0;font-size:15px;line-height:1.55;color:#46546a;font-weight:600;max-width:none}
body.u47 #ptH .brief-item .item-name{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;min-height:2.7em;word-break:keep-all;overflow-wrap:anywhere}
body.u47 #ptH .brief-item{min-height:calc(clamp(112px,9.3vw,160px) + 117px)}
body.u47 #ptH .brief-item small{margin-top:auto}
@media(max-width:950px){body.u47 #ptH .brief-item{min-height:244px}}
@media(max-width:900px){body.u47 #sideToggle{display:none}body.u47 nav.cnav{justify-content:flex-start;overflow-x:auto}body.u47 nav.cnav a.ch{font-size:11px!important;padding:6px 10px!important}body.u47 h1 small{white-space:nowrap;display:inline-block;margin-left:0}}
@media(max-width:600px){
 body.u47 h1 small{display:block;margin:4px 0 0;font-size:16px;white-space:normal}
 body.u47 .brief-metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 10px}
 body.u47 .brief-metrics strong{display:block;margin:2px 0 0;font-size:16px;white-space:nowrap}
 body.u47 .brief-metrics a{margin:0}
}
body.u47 details.brief-more{margin-top:9px;clear:both}
body.u47 details.brief-more>summary{font-size:13px;line-height:1.5;color:#3353b4;font-weight:700;cursor:pointer;list-style-position:inside}
body.u47 details.brief-more[open]>summary{margin-bottom:8px}
@media(max-width:950px){#ptH.u7sum.brief{flex-wrap:wrap;padding:18px;gap:14px}#ptH .brief-copy{flex-basis:100%}.brief-pair{width:100%}.brief-item:not(.example){flex:1;min-width:0}.brief-item img{height:130px}}
"""

UI45_JS = r"""<style>
@media(min-width:901px) and (max-width:1100px){body:not(.sc) main{margin-left:232px!important}}
#ptH.u45{padding:18px 26px 20px;margin:0 0 14px}#ptH.u45 .k{display:block;font-size:12px;letter-spacing:.08em;opacity:.75;font-weight:700;margin-bottom:6px}#ptH.u45 .uh{font-size:24px;line-height:1.45;font-weight:800;word-break:keep-all}
#ptK.u45{margin:0 0 18px}#ptK.u45 .pk-h{font-size:14px;color:#6b7280;font-weight:700;margin:0 0 8px}
#ptK.u45 .uk-l{display:flex;flex-direction:column;gap:10px}
#ptK.u45 .pk{display:grid;grid-template-columns:30px minmax(0,1fr) auto;gap:4px 14px;align-items:start;border:1px solid #d7dcea;border-radius:16px;padding:14px 18px;background:#fff}
#ptK.u45 .uk-n{width:26px;height:26px;border-radius:50%;background:#1d2a5b;color:#fff;display:flex;align-items:center;justify-content:center;font:800 13px Outfit,sans-serif;margin-top:2px}
#ptK.u45 .uk-t{font-size:19px;font-weight:800;line-height:1.4;color:#111827;word-break:keep-all}
#ptK.u45 .uk-w{margin:4px 0 0;font-size:14.5px;line-height:1.6;color:#374151;word-break:keep-all}
#ptK.u45 .uk-x{margin:4px 0 0;font-size:14.5px;line-height:1.6;color:#1d2a5b;font-weight:700;word-break:keep-all}#ptK.u45 .uk-x::before{content:'→ ';color:#3b5bdb}
#ptK.u45 .uk-c{margin:4px 0 0;font-size:13.5px;line-height:1.55;color:#374151;background:#f4f6fb;border-radius:8px;padding:6px 10px;word-break:keep-all}
#ptK.u45 .uk-d{margin:5px 0 0;font-size:12.5px;line-height:1.55;color:#6b7280;word-break:keep-all}
#ptK.u45 .pk-l{margin-top:6px;display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px}#ptK.u45 .pk-l a{color:#3b5bdb;font-weight:700}
.ust{display:inline-block;white-space:nowrap;font-size:12px;font-weight:700;border-radius:99px;padding:2px 10px;border:1px solid}.ust.now{color:#1d2a5b;border-color:#9fb0e6;background:#eef2ff}.ust.chk{color:#8a5300;border-color:#f3c77b;background:#fff8ec}
.u45c{margin:6px 0 0;font-size:17px;font-weight:700;line-height:1.6;color:#1d2a5b;word-break:keep-all;max-width:1000px}
.u45mk{margin:14px 0 18px}.u45mk table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.55;table-layout:fixed}.u45mk col.s{width:112px}.u45mk col.g{width:64px}.u45mk th,.u45mk td{text-align:left!important;white-space:normal!important}.u45mk th{font-size:12px;color:#6b7280;text-align:left;font-weight:700;padding:0 10px 6px;border-bottom:1px solid #d7dcea}.u45mk td{padding:9px 10px;border-bottom:1px solid #eceef3;vertical-align:top;word-break:keep-all}.u45mk td.s{}.u45mk td.s b{display:block;font-size:13px}.u45mk td.s span{font-size:12px;color:#6b7280}.u45mk td.c{font-weight:700;color:#1d2a5b}.u45mk td.g{font-size:12.5px}.u45mk td.g a{color:#3b5bdb;font-weight:700}
.u45rep{margin:8px 0 6px;font-size:13px;color:#6b7280;font-weight:700}#sitB.u45 .grid.g2{grid-template-columns:minmax(0,1fr)!important}details.u45more{margin:10px 0 18px;border:1px solid #e3e6ee;border-radius:14px;background:#fafbfd;padding:4px 14px}details.u45more>summary{cursor:pointer;font-weight:700;color:#3b5bdb;padding:8px 0;font-size:14px}
.u45dna{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;margin:14px 0 18px}.u45dna>div{background:#fff;border:1px solid #d7dcea;border-radius:16px;padding:14px 18px}.u45dna h4{margin:0 0 8px;font-size:15px}.u45dna .a h4{color:#1d4ed8}.u45dna .j h4{color:#b45309}.u45dna ul{margin:0;padding-left:18px}.u45dna li{margin:0 0 6px;font-size:14.5px;line-height:1.6;word-break:keep-all}
.u45br{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;background:#fff;border:1px solid #d7dcea;border-radius:16px;padding:14px 20px;margin:14px 0 18px}.u45br .n{font:800 24px Outfit,sans-serif;color:#1d2a5b}.u45br .n small{font:600 13px Pretendard,sans-serif;color:#6b7280;margin-right:6px}.u45br .t{display:inline-flex;gap:6px;flex-wrap:wrap}.u45br .t span{font-size:13.5px;font-weight:700;border-radius:99px;padding:3px 12px;background:#f0f2f7;color:#374151}.u45br .t span.ad{background:#e6efff;color:#1d4ed8}.u45br .t span.rm{background:#ffece6;color:#c2410c}.u45br .t span.md{background:#fff4e5;color:#9a5b00}.u45br a{font-size:13px;color:#3b5bdb;font-weight:700}
details.u45sc>summary{cursor:pointer;font-weight:700;color:#3b5bdb;font-size:14px;margin:6px 0}
.card.dec .udk{display:flex;align-items:center;gap:8px;margin:0 0 6px;font-size:12.5px;color:#6b7280;font-weight:700}.card.dec .dq{font-size:21px!important;line-height:1.45;margin:0 0 6px}.card.dec .lbl.u45{font-size:0;margin:0 0 8px}.card.dec .lbl.u45 .dst{font-size:14.5px;margin:0;padding:5px 12px;border-radius:10px}.card.dec .lbl.u45 .dst.no{background:#eef2ff;color:#1d2a5b}.card.dec .udc{margin:6px 0 8px;font-size:13px;line-height:1.55;color:#8a5300;background:#fff8ec;border-radius:8px;padding:6px 10px}
.u6c{display:grid;grid-template-columns:230px minmax(0,1fr);gap:18px;align-items:start}
.u6ph{display:flex;flex-direction:column;gap:8px}.u6p{margin:0;background:#f6f7fa;border-radius:14px;padding:8px;cursor:pointer}.u6p .u6im{height:210px;display:flex;align-items:center;justify-content:center;background:#fff;border-radius:10px;overflow:hidden}.u6p img{max-width:100%;max-height:100%;object-fit:contain}
.u6p figcaption{margin-top:6px;line-height:1.4}.u6r{display:inline-block;font-size:11.5px;font-weight:800;border-radius:6px;padding:1px 7px;background:#1d2a5b;color:#fff}.u6r.raw{background:#e9ecf3;color:#374151}.u6r.mk{background:#e6f4ea;color:#0a6b2f}.u6p figcaption b{display:block;font-size:15px;color:#1d4ed8;margin-top:3px}#pt3 .u6p figcaption .nm,#ptK .u6p figcaption .nm{display:block;font-size:12.5px!important;font-weight:500!important;line-height:1.4!important;color:#374151;margin-top:2px;word-break:keep-all;overflow-wrap:anywhere}.u6p figcaption small{display:block;font-size:12px;color:#6b7280;margin-top:2px}
.u6cmp{display:grid;grid-template-columns:1fr 1fr;gap:8px}.u6cmp .u6p .u6im{height:110px}.u6cmp .u6p:only-child{grid-column:1/-1}.u6cmp .u6p:only-child .u6im{height:150px}.u6cmp .u6p figcaption b{font-size:13px}
.u6h{font-size:21px;font-weight:800;line-height:1.4;color:#111827;word-break:keep-all}.u6f{margin:6px 0 0;font-size:15px;line-height:1.6;color:#1f2937;word-break:keep-all}.u6k{margin:8px 0 0;font-size:13.5px;line-height:1.55;color:#8a5300;background:#fff8ec;border-radius:8px;padding:6px 10px;word-break:keep-all}.u6k b{margin-right:4px}
.u6m{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:10px 0 0;font-size:12px}.u6m .p3st,.u6m .chip{font-size:11.5px!important}.u6m .ct{font-size:12.5px}
details.u6d{margin-top:8px}details.u6d>summary{cursor:pointer;font-size:13px;color:#3b5bdb;font-weight:700}details.u6d .p3raw,details.u6d .lb{font-size:12.5px}
.u6nop{height:110px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:12px;color:#6b7280;background:#fff;border-radius:10px;padding:8px}
#ptK.u45 .pk.wi{grid-template-columns:30px 96px minmax(0,1fr) auto}#ptK.u45 .uk-i{margin:0;cursor:pointer}#ptK.u45 .uk-i .u6im{width:96px;height:112px;background:#f6f7fa;border-radius:10px;display:flex;align-items:center;justify-content:center;overflow:hidden}#ptK.u45 .uk-i img{max-width:100%;max-height:100%;object-fit:contain}#ptK.u45 .uk-i figcaption{font-size:11px;color:#6b7280;line-height:1.35;margin-top:3px;text-align:center}
.u45mk td.c small{display:block;font-weight:400;color:#6b7280;font-size:12.5px;margin-top:3px}
@media(max-width:1100px){.u6c{grid-template-columns:190px minmax(0,1fr)}.u6p .u6im{height:190px}.u6h{font-size:18.5px}}
@media(max-width:900px){.u6c{grid-template-columns:minmax(0,1fr)}#ptK.u45 .pk.wi{grid-template-columns:26px minmax(0,1fr)}#ptK.u45 .pk.wi .uk-i{display:none}}
""" + BRIEF_CSS + r"""
body.u47 #c1 .nums{grid-template-columns:repeat(auto-fit,minmax(min(100%,154px),1fr))}
body.u47 #c1 .v.unit-value{white-space:nowrap;font-variant-numeric:tabular-nums}
body.u47 #c1 .nums .v{font-size:20px;letter-spacing:-.035em}
body.u47 .mk-body:only-child{flex-basis:100%;width:100%;max-width:none}
body.u47 .mi .mi-name{position:static;display:flex;align-items:center;justify-content:center;box-sizing:border-box;width:var(--mi,56px);height:var(--mi,56px);padding:2px;font-size:8.5px;line-height:1.15;font-weight:600;text-align:center;background:#f4f6fa;border:1px dashed #b8c2d6;border-radius:9px;overflow:hidden;word-break:keep-all;color:#30466b}   /* 12/18: 사진 없는 신규 모델 — 이름 대신 '사진 없음' 상자(이름은 마우스 올리면), 글자가 세로로 쌓여 칸이 깨지던 문제 */
@media(max-width:700px){
 body.u47 #c1 .rq{grid-template-columns:minmax(0,1fr)!important}
 body.u47 .rq .t,body.u47 .u7c,body.u47 .u7c p{overflow-wrap:anywhere!important}
 body.u47 div:has(> table.kct){min-width:0;max-width:100%;overflow-x:auto;overscroll-behavior-inline:contain}
 body.u47 table.kct:not(:has(colgroup)){table-layout:fixed}
 body.u47 table.kct th:first-child,body.u47 table.kct td:first-child{min-width:0;width:auto}
 body.u47 table.kct td,body.u47 table.kct th{padding:6px 4px!important;overflow-wrap:anywhere}
 body.u47 #c1 .kpi .v{font-size:clamp(16px,4.5vw,20px)}
}
body.u47 .u45c{max-width:none}.tier.u7life{display:block!important;grid-template-columns:none!important}.tier.u7life>.tb{width:100%}body.u47 .sec-d{max-width:none}
.brief-line .note{font-weight:600;font-size:13px;color:#51607c}
.brief-line+.l3S{display:block;margin-top:4px}
body.u47 #pt2 .lmRow{padding:14px 0}
body.u47 #pt2 .life-local{display:flex;flex-wrap:wrap;gap:2px 16px;font-size:13px;font-variant-numeric:tabular-nums;color:#51607c}
body.u47 #pt2 .lmL .kv{font-variant-numeric:tabular-nums;word-break:keep-all}
body.u47 #pt2 .lmL details>summary{color:#3353b4;font-size:13px;font-weight:700}
body.u47 #pt2 .lmL .nm{color:#1d2a5b;font-size:18px!important}
body.u47 #pt2 .lmL .note{overflow-wrap:anywhere}

body.u47 #c1 .card.pt .pcs .pc{width:clamp(126px,10vw,164px)}
body.u47 #c1 .card.pt .pcs .pc img{height:clamp(110px,9vw,152px)}
body.u47 #c1 .card.pt .pcs .pc .c{white-space:normal;overflow-wrap:anywhere}
body.u47 #c1 .card.pt .pcs .pc .n{height:auto}
.u7lc .example{float:right;margin:0 0 8px 12px;background:#fafbfd;border:1px solid #e2e7f0;width:110px}
.u7lc .example img{height:86px;background:white}
.u7lc .example b{font-size:11px}
.u7lc .u7y{clear:both}
.u7lc .hd{align-content:start}
.u7lc .wt{display:flow-root}
.u7lc .u7y:empty,.u7pk:has(.u7kg:empty),.brief-pair:empty{display:none}
body.u47 #pt2 .lmL .sh{font-size:15px;font-weight:700;margin:6px 0;line-height:1.5}
body.u47 #pt2 .lmL .sh.life-head{font-size:clamp(17px,1.3vw,20px);font-weight:800;line-height:1.45;color:#14204a;margin:6px 0 8px;padding-left:12px;border-left:4px solid #3b5bdb;word-break:keep-all;overflow-wrap:anywhere;text-wrap:pretty}
body.u47 #c1 .u7y.so-open{margin:8px 0 10px}body.u47 #c1 .u7y.so-open>.s{font-weight:700}
body.u47 #c1 .card.pt .pcs-h{font-size:12px;color:#596681}
body.u47 #c1 .card.pt .pcs .pc img{object-fit:contain;background:#fff}
body.u47 #c1 .u7raw .tt{margin-top:8px}
body.u47 #c5prod,body.u47 .rsec.part{scroll-margin-top:54px}
body.u47 .u7lc .u7y .s{word-break:keep-all;overflow-wrap:anywhere}
body.u47 .brief-item .item-name{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;word-break:keep-all;overflow-wrap:anywhere}
body.u47 .brief-item small{margin-top:auto}
@media(max-width:900px){
 body.u47 #pt2 .lmHd.l3>.l3G{position:static;grid-column:1/-1;max-width:none;text-align:left;font-size:11px;color:#64718a}
 body.u47 #pt2 .lmHd.l3>span:empty{display:none}
 body.u47 #pt2 .lmHd.l3,body.u47 #pt2 .lmRow.l3{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
 body.u47 #pt2 .l3R{grid-template-columns:repeat(3,minmax(0,1fr)) minmax(58px,.9fr);gap:6px}
 body.u47 #pt2 .l3D{min-width:0}
 body.u47 #pt2 .l3D small{white-space:normal;word-break:keep-all;overflow-wrap:anywhere}
 body.u47 #pt2 .l3D .lmD{white-space:normal;font-size:13px}
 body.u47 #pt2 .l3R :is(.l3K,.l3V,.l3H,.l3H small,.l3V b,.l3C small){white-space:normal;overflow-wrap:anywhere;font-size:11px}
}
@media(max-width:600px){body.u47 .u7lc .example{width:92px;margin-left:6px}}
body.u47 #c5prod .u7g .gh{margin-bottom:8px}
body.u47 .u7mb>.u7ev,body.u47 .u7ma>figure.u6p{grid-row:2/span 8}
body.u47 .u7nm4 details.u7all[open]{grid-column:1/-1!important}
body.u47 .u7nm4 .u7ev figure .u6im img,body.u47 .u7nm4 .u7ma figure .u6im img{object-fit:contain}
@media(max-width:760px){body.u47 .u7n .u7c{grid-template-columns:minmax(0,1fr)!important}body.u47 .u7ma,body.u47 .u7mb{grid-template-columns:minmax(0,1fr)!important}body.u47 .u7ma>:not(.u7lbl):not(figure),body.u47 .u7mb>:not(.u7lbl):not(.u7ev){grid-column:1}body.u47 .u7kg{grid-template-columns:repeat(2,minmax(0,1fr))!important}body.u47 .u7k .im{height:175px}body.u47 .u7lc .example{float:none;width:100%;margin:0 0 8px}}
.u7life .u7lh{display:flex;flex-direction:column;gap:3px}.u7lh .nm7{font:800 14px Outfit,sans-serif;letter-spacing:.03em;color:#1d2a5b}.u7lh .hd7{font-size:18px;font-weight:800;line-height:1.45;color:#111827;word-break:keep-all}
.u7ll{margin-top:8px;display:flex;flex-direction:column;gap:4px;font-size:13.5px;line-height:1.55;color:#374151;word-break:keep-all}.u7ll>div{display:grid;grid-template-columns:34px minmax(0,1fr);gap:6px}.u7ll .k{font-weight:800;color:#1d2a5b}
.u7ll>div.tg{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center;margin-top:2px}.u7ll .k2{font-size:12px;color:#6b7280}
.u7y{margin:12px 0 6px;display:flex;flex-direction:column;gap:6px}.u7y>div{display:grid;grid-template-columns:112px minmax(0,1fr);gap:10px;border-radius:10px;padding:9px 14px;font-size:14.5px;line-height:1.6;word-break:keep-all;overflow-wrap:anywhere}
.u7y .w{background:#f1f4fb;color:#374151}.u7yr{gap:10px}.u7yr>.rw{display:flex;flex-direction:column;gap:4px;padding:0;background:none}.u7yr>.rw>div{display:grid;grid-template-columns:112px minmax(0,1fr);gap:10px;border-radius:10px;padding:9px 14px;font-size:14.5px;line-height:1.6;word-break:keep-all;overflow-wrap:anywhere}.u7y .ck{background:#fff7e6;color:#5c3b00;border-left-color:#d97706}.u7y .ck b{color:#7a4a00}.u7y .ck small{display:block;margin-top:3px;font-weight:500;color:#6b5a3a;font-size:13px}.u7y .s{background:#d9e2fb;color:#13204d;font-weight:700;border-left:4px solid #3b5bdb}.u7y b{font-weight:800;color:#1d2a5b}
@media(max-width:900px){.u7y>div,.u7yr>.rw>div{grid-template-columns:minmax(0,1fr);gap:2px}}
.u7lg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:10px}@media(max-width:1100px){.u7lg{grid-template-columns:minmax(0,1fr)}}
.u7lc{border:1px solid #d7dcea;border-radius:14px;padding:14px 16px;background:#fff}.u7lc.up{border-top:4px solid #1aa56b}.u7lc.fx{border-top:4px solid #e8a33a}
.u7lc .hd{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px}.u7lc .hd b{font-size:18px;font-weight:800}.u7lc .tg{font-size:12px;font-weight:700;color:#6b7280;width:100%}
.u7lc .wt{margin:8px 0 0;font-size:14.5px;line-height:1.6;word-break:keep-all}.u7lc .wt .k{font-weight:800;color:#1d2a5b;margin-right:8px}
.u7lc .u7y>div{grid-template-columns:minmax(0,1fr);gap:2px}.u7lc .cd{margin:8px 0 0;font-size:13px;color:#6b7280;line-height:1.55;word-break:keep-all}.u7lc .cd b{color:#374151}
.u7dir{margin:14px 0 0;padding:12px 18px;border-radius:12px;background:#1d2a5b;color:#fff;font-size:16px;font-weight:700;line-height:1.55;display:grid;grid-template-columns:auto minmax(0,1fr);gap:14px;word-break:keep-all}.u7dir b{color:#b9c6f2}
.u7mk{display:flex;flex-direction:column;gap:14px}.u7mk>.card.pt{margin:0}
.u7mk .cols{grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important}.u7mk .duo{display:flex!important;flex-direction:row!important;flex-wrap:wrap;gap:8px;align-items:stretch;margin:0}.u7mk .dc{display:contents!important}.u7mk .pcs,.u7mk .mcs{display:contents!important}.u7mk .pcs-h,.u7mk .mch{display:none!important}.u7mk .duo .pc,.u7mk .duo .mc{width:124px!important;max-width:124px!important;min-width:0!important;flex:none!important;box-sizing:border-box;margin:0!important}.u7mk .u7phh{font-size:12px;color:#6b7280;margin:0 0 6px}@media(max-width:1100px){.u7mk .cols{grid-template-columns:minmax(0,1fr)!important}}
.u7rep{font-size:16px;font-weight:700;line-height:1.6;color:#111827;margin:8px 0 0;word-break:keep-all}
.u7raw{margin-top:10px}.u7raw>summary{cursor:pointer;color:#3b5bdb;font-weight:700;font-size:13.5px}.u7raw.fixed>summary{cursor:default;color:#6b7280;list-style:none;font-size:12.5px}.u7raw.fixed>summary::-webkit-details-marker{display:none}.u7raw .sitm{margin:6px 0 0}/* 12/9 PART 04 스타일 카드: 사진 150px · 분석 글은 사진 오른쪽(여백 줄임) */body.u47 .u7mc{grid-template-columns:minmax(0,1fr) minmax(0,1.25fr)!important;gap:18px!important}body.u47 .u7mb{border-top:0!important;padding-top:0!important;border-left:1px solid #e3e7ef!important;padding-left:18px!important}body.u47 .u7ma,body.u47 .u7mb{display:grid!important;grid-template-columns:150px minmax(0,1fr);column-gap:16px;row-gap:4px;align-content:start}body.u47 .u7ma>.u7lbl,body.u47 .u7mb>.u7lbl{grid-column:1/-1}body.u47 .u7ma>figure.u6p{grid-column:1;grid-row:2/span 40;width:150px!important;align-self:start}body.u47 .u7mb>.u7ev{grid-column:1;grid-row:2/span 40;flex-direction:column;flex-wrap:nowrap;width:150px;margin:0;align-self:start}body.u47 .u7mb>.u7ev figure.u6p{width:150px!important}body.u47 .u7ma>:not(.u7lbl):not(figure),body.u47 .u7mb>:not(.u7lbl):not(.u7ev){grid-column:2;min-width:0}body.u47 .u7ma .u6p .u6im,body.u47 .u7mb .u6p .u6im{height:150px!important}body.u47 main section.rsec .u7ma p.u7fx{font-size:16px!important;margin:0 0 4px}body.u47 .u7n .u7c{grid-template-columns:minmax(0,1fr) minmax(0,520px)!important;gap:18px!important}body.u47 .u7n .u7c .u7ph{gap:10px}@media(max-width:1100px){body.u47 .u7mc{grid-template-columns:minmax(0,1fr)!important}body.u47 .u7mb{border-left:0!important;padding-left:0!important;border-top:1px solid #e3e7ef!important;padding-top:12px!important}}
.u7d3{margin:6px 0 18px}.u7d3 .u7hh{font-size:14px;font-weight:700;color:#6b7280;margin:0 0 8px}.u7d3 .u7gl{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:10px}
.u7d3 .u7it{display:grid;height:auto;align-items:start;grid-template-columns:28px minmax(0,1fr);gap:10px;border:1px solid #d7dcea;border-radius:14px;padding:14px 16px;background:#fff}
.u7d3 .u7no{width:26px;height:26px;border-radius:50%;background:#1d2a5b;color:#fff;display:flex;align-items:center;justify-content:center;font:800 13px Outfit,sans-serif}
.u7d3 .u7tt{font-size:17px;font-weight:800;line-height:1.45;word-break:keep-all}.u7d3 .u7ee{margin:4px 0 0;font-size:13.5px;line-height:1.55;color:#374151;word-break:keep-all}
.u7d3 .u7fr{margin-top:6px;display:flex;flex-wrap:wrap;gap:4px 10px;font-size:12.5px}.u7d3 .u7fr span{color:#6b7280;font-weight:700}.u7d3 .u7fr a{color:#3b5bdb;font-weight:700}
.u7g{margin:14px 0 0}.u7g .gh{font-size:17px;font-weight:800;color:#1d2a5b;margin:0 0 8px}.u7g .gw{margin:0 0 4px;font-size:14.5px;line-height:1.6;word-break:keep-all}.u7g .gr{margin:0 0 10px;font-size:12.5px;color:#6b7280;line-height:1.55;word-break:keep-all}
.u7g.main{background:#f3f6ff;border-radius:16px;padding:14px 16px}
.u7n .u7c{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start}@media(max-width:900px){.u7n .u7c{grid-template-columns:minmax(0,1fr)}}
.u7ph{display:grid;gap:10px;align-items:stretch}.u7ph.n1{grid-template-columns:minmax(0,220px)}.u7ph.n2{grid-template-columns:repeat(2,minmax(0,200px))}.u7ph.n3{grid-template-columns:repeat(3,minmax(0,1fr))}.u7ph.n4{grid-template-columns:repeat(4,minmax(0,1fr))}
@media(max-width:1100px){.u7ph.n4{grid-template-columns:repeat(2,minmax(0,1fr))}}
.u7ph .u6p{display:flex;flex-direction:column;padding:8px}.u7ph .u6p .u6im{height:auto!important;aspect-ratio:1/1}.u7ph .u6p:only-child{grid-column:auto}
.u7ph .u6p figcaption b{font-size:13.5px}.u7ph .u6p figcaption .nm{display:block;font-size:12px;font-weight:500;line-height:1.4;color:#374151;margin-top:2px;word-break:keep-all;overflow-wrap:anywhere}
.p3st.u7main{background:#1aa56b;color:#fff}
.u7ml{margin:0 0 10px;padding:8px 12px;background:#e6f4ea;border-radius:8px;font-size:14px;font-weight:700;color:#0a4b22;line-height:1.5;word-break:keep-all}.u7ml b{margin-right:8px}
.u7all{margin-top:10px}.u7all>summary{cursor:pointer;color:#3b5bdb;font-weight:700;font-size:13px}
.u7vol{margin:6px 0 14px}.u7vol>summary{cursor:pointer;font-weight:700;color:#1d2a5b;font-size:14px;line-height:1.5}
body.u47 .u7mk .cols{grid-template-columns:minmax(0,1fr)!important}body.u47 .u7pk{margin-top:4px}body.u47 .u7tm .u7k .st{white-space:normal!important;overflow:visible!important;text-overflow:clip!important}body.u47 .u7tm .u7k figcaption{grid-template-rows:34px auto auto auto!important}body.u47 .u7kg{display:grid!important;grid-template-columns:repeat(auto-fill,180px);gap:14px;align-items:stretch}body.u47 .u7kg figure.u7k{width:180px;margin:0;border:1px solid #e3e7ef;border-radius:8px;background:#fff;overflow:hidden;cursor:pointer;display:flex;flex-direction:column}body.u47 .u7k .im{height:240px;background:#f5f6f8;display:flex;align-items:center;justify-content:center}body.u47 .u7k .im img{width:100%!important;height:100%!important;max-height:none!important;object-fit:contain!important}body.u47 .u7k figcaption{padding:8px 9px 10px;display:grid;grid-template-rows:34px 22px auto;row-gap:2px}body.u47 .u7k .rl{font-size:11px;line-height:1.35;color:#5b6475;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}body.u47 .u7k.mlb .rl{color:#1d2a5b;font-weight:700}body.u47 .u7k .st{font-size:13.5px;color:#1d2a5b;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}body.u47 .u7k .nm{font-size:12px;line-height:1.4;color:#2b2f38;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}body.u47 details.u7full{margin:14px 0 2px;border:1px solid #cdd7ee;border-radius:8px;background:#f8faff}body.u47 details.u7full>summary{cursor:pointer;list-style:none;padding:10px 14px;font-size:14px;font-weight:800;color:#3b5bdb}body.u47 details.u7full>summary::before{content:'▼ ';font-size:11px}body.u47 details.u7full[open]>summary::before{content:'▲ '}body.u47 details.u7full>summary .x,body.u47 details.u7full[open]>summary .o{display:none}body.u47 details.u7full[open]>summary .x{display:inline}body.u47 .u7fb{padding:4px 14px 6px;background:#fff;border-top:1px solid #e3e7ef}body.u47 .u7fo{margin:12px 0}body.u47 .u7fb h4,body.u47 .u7tm h3{font-size:14px;margin:12px 0 8px;color:#1d2a5b}body.u47 .u7cl{display:block;margin:6px 14px 12px auto;border:1px solid #cdd7ee;background:#fff;color:#3b5bdb;font-weight:700;border-radius:6px;padding:6px 14px;cursor:pointer}body.u47 .u7rw{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}body.u47 .u7rw a{min-width:0;box-sizing:border-box;border:1px solid #d5dbe8;border-radius:8px;padding:6px;background:#fff;text-decoration:none;color:#2b2f38;display:flex;flex-direction:column;gap:3px}body.u47 .u7rw .im{height:120px;display:flex;align-items:center;justify-content:center;background:#f5f6f8;position:relative}body.u47 .u7rw img{max-width:100%;max-height:100%;object-fit:contain}body.u47 .u7rw .rw{position:absolute;left:4px;top:4px;background:#5b6475;color:#fff;font-size:10px;font-weight:700;padding:1px 6px;border-radius:4px}body.u47 .u7rw .cd{font-size:12px;font-weight:800;color:#1d2a5b}body.u47 .u7rw .fx{font-size:11px;line-height:1.35}body.u47 .u7rw .fx b{color:#2f9e44}body.u47 .u7rw .go{font-size:10.5px;color:#3b5bdb}body.u47 #c1s3 .rq{margin-top:20px!important;column-gap:16px!important;row-gap:16px!important;align-items:stretch}body.u47 #c1s3 .rq+.krcn{margin-top:20px!important}body.u47 .u7hd{margin:6px 0 12px}body.u47 main section.rsec .u7hd p.h{font-size:21px!important;font-weight:800;line-height:1.45;color:#1d2a5b;margin:0}body.u47 main section.rsec .u7hd p.sb{font-size:14.5px!important;line-height:1.6;color:#4a4f5c;margin:6px 0 0}body.u47 .u7mc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:22px;align-items:start}body.u47 .u7lbl{font-size:12px;font-weight:800;color:#5b6475;margin-bottom:8px}body.u47 .u7ma figure.u6p,body.u47 .u7mb figure.u6p{width:220px;margin:0}body.u47 .u7ev{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:10px}body.u47 .u7nm{font-size:16px;font-weight:800;color:#1d2a5b;margin:10px 0 4px}body.u47 .u7nm span{font-size:13px;color:#5b6475;font-weight:700;margin-left:4px}body.u47 main section.rsec p.u7fx{font-size:19px!important;font-weight:800;color:#2f9e44;margin:4px 0}body.u47 main section.rsec p.u7kp{font-size:13.5px!important;color:#4a4f5c;margin:2px 0 8px}body.u47 .u7mb{border-left:1px solid #e3e7ef;padding-left:20px}@media(max-width:1100px){body.u47 #c1s3 .rq{grid-template-columns:repeat(2,minmax(0,1fr))!important}body.u47 main section.rsec .u7hd p.h{font-size:19px!important}body.u47 .u7mc{grid-template-columns:minmax(0,1fr)}body.u47 .u7mb{border-left:0;padding-left:0;border-top:1px solid #e3e7ef;padding-top:14px}}body.u47 .u7nh .u7tn{font-size:20px;font-weight:800;color:#1d2a5b;margin-right:2px}body.u47 .u7nh .u7tc{font-size:13px;font-weight:700;color:#5b6475;margin-right:8px}body.u47 .u7ma .u6p figcaption .nm{display:none}body.u47 .u7pk .u7k.x5{display:none!important}body.u47 .u7pk .u7kg figure.u7k{width:auto;min-width:0}body.u47 .u7more[hidden]{display:none!important}body.u47 .keys.u7ky{margin:10px 0 12px;display:grid;gap:6px}body.u47 .keys.u7ky>div{font-size:14.5px;line-height:1.5}body.u47 .keys.u7ky .tg{display:inline-block;min-width:74px;margin-right:10px;padding:1px 8px;border-radius:9px;background:#e8efff;color:#2f4fb8;font-size:12px;font-weight:700;text-align:center}body.u47 .keys.u7ky .cp{color:#6b7280}body.u47 .duo{flex-wrap:wrap;row-gap:10px}body.u47 .duo>.dc{min-width:min(100%,136px)}body.u47 .duo .mcs,body.u47 .duo .pcs{flex-wrap:wrap}body.u47 .keys.u7ky{grid-template-columns:max-content minmax(0,1fr)!important;column-gap:12px;row-gap:6px;align-items:baseline}body.u47 .keys.u7ky>.u7sr{grid-column:1/-1}body.u47 .keys.u7ky .kv{font-size:14.5px;line-height:1.5}body.u47 .keys.u7ky>div:not(.u7sr){display:contents}body.u47 .keys.u7ky .kl{white-space:nowrap;min-width:0;margin:0;justify-self:stretch;text-align:center}body.u47 .keys.u7ky .kv{min-width:0;overflow-wrap:anywhere;word-break:keep-all}body.u47 .u7mk .u7sr{color:#6b7280;font-size:13px!important}body.u47 .u7fo .u7cmp,body.u47 .u7fo.u7cmp{margin-top:12px}body.u47 .u7bor{margin:10px 0 12px;border:1px solid #cdd7ee;border-radius:8px;background:#f8faff;padding:6px 14px 4px}body.u47 .u7bor>.u7bb{background:#fff}body.u47 .u7bor>.u7bb>*{margin-top:10px}body.u47 a.u7on{font-weight:800;text-decoration:underline}body.u47 a[data-u7w]{cursor:pointer}body.u47 tr.u7brow>td{padding:0 0 8px!important;border:0!important;white-space:normal}@media(max-width:1100px){#ptH.u45 .uh{font-size:21px}#ptK.u45 .uk-t{font-size:17.5px}.u45dna{grid-template-columns:minmax(0,1fr)}}
@media(max-width:900px){#ptK.u45 .pk{grid-template-columns:26px minmax(0,1fr)}#ptK.u45 .uk-s{grid-column:2}}
</style><script>(function(){
function run(){ const LY=A.layout||{}, U=LY.ui||(window.__U47?{}:null); if(!U) return; /* R53: --ui47 빌드는 ui 자료가 없는 페이지도 같은 구성 */ const q=s=>document.querySelector(s), mk=(t,c)=>{const e=document.createElement(t); if(c) e.className=c; return e;};
 const PLs=((P.meta||{}).seasons||{}).plan||'27F'; const S0=((P.meta||{}).seasons||{}).sales||'26F';
 const go=a=>a.onclick=e=>{const t=document.getElementById(a.dataset.go); if(!t) return; e.preventDefault(); let p=t.parentElement; while(p){ if(p.tagName==='DETAILS') p.open=true; p=p.parentElement; } const sc=()=>t.scrollIntoView({block:'start'}); sc(); [250,700,1400].forEach(ms=>setTimeout(sc,ms)); t.classList.add('flash'); setTimeout(()=>t.classList.remove('flash'),1600);};
 const lk=(id,t)=>id?`<a href="#${esc(id)}" data-go="${esc(id)}">${t}</a>`:'';
 const K=LY.keys||[], UK=U.keys||[], DI=id=>(A.decisions||[]).findIndex(d=>d.id===id);
 // 1. 상단 = 카테고리 전체 권고 한 문장
 const h=q('#ptH'), LC=LY.category||{};
 if(h&&LC.head){ h.classList.add('u45'); h.innerHTML=`<span class="k">${esc(PLs)} 제안</span><div class="uh">${esc(LC.head)}</div>`;
  const cs=q('#pt1 .cs'); if(cs&&LC.desc&&!cs.querySelector('.csd')){ const ss=String(LC.desc).split(/(?<=다\.)\s+/); const p=mk('p','csd'); p.innerHTML=ss.length>1?esc(ss.slice(0,-1).join(' '))+` <b class="ins">${esc(ss[ss.length-1])}</b>`:esc(LC.desc); cs.prepend(p);} }
 // 2. 핵심 판단 = 제목 → 근거 → 다음 행동 → 상태(작게)
 const box=q('#ptK'); if(box&&UK.length===K.length){ box.classList.add('u45');
  box.innerHTML=`<div class="pk-h">핵심 판단 ${K.length}개</div><div class="uk-l">${K.map((k,i)=>{const u=UK[i]||{}, di=DI(k.dec), now=k.state==='지금 결정';
   const det=!now&&k.by?`<p class="uk-d">확인 방법·담당·기한: ${esc(k.by)}</p>`:'';   // 보류 조건은 다음 행동 줄에 이미 있어 되풀이하지 않는다
   return `<div class="pk"><div class="uk-n">${i+1}</div><div class="uk-b"><div class="uk-t">${esc(u.title||k.propose)}</div><p class="uk-w">${esc(u.why||k.find)}</p><p class="uk-x">${esc(u.next||'')}</p>${u.cond?`<p class="uk-c">${esc(u.cond)}</p>`:''}${det}
    <div class="pk-l">${lk(k.ev,'근거 보기 →')}${(k.ev2||[]).map(e=>lk(e.id,esc(e.t)+' →')).join('')}${di>=0?lk('dec-'+k.dec,`PART 05 결정 ${di+1} →`):''}</div></div>
    <div class="uk-s"><span class="ust ${now?'now':'chk'}">${esc(u.tag||k.state||'')}</span></div></div>`}).join('')}</div>`;
  box.querySelectorAll('a[data-go]').forEach(go); }
 // 3. 파트 제목 아래 = 결론
 const PT=U.parts||{}, setC=(id,t)=>{const s=q('#'+id), ph=s&&s.querySelector(':scope>.ph'); if(!ph||!t) return; const pq=ph.querySelector('.pq'); const c=mk('p','u45c'); c.textContent=t;
  if(pq){ const b=pq.querySelector('#copy'); pq.replaceWith(c); if(b){ const w=mk('div'); w.style.marginTop='8px'; w.append(b); c.after(w);} } else ph.append(c); };
 const ST=d=>{const ks=K.filter(k=>k.dec===d.id); return ((U.dec_state||{})[d.id])||(ks.some(k=>k.state==='지금 결정')||!ks.length?'지금 결정':'확인 후 확정');};
 const DD0=A.decisions||[], nNow=DD0.filter(d=>ST(d)==='지금 결정').length;
 setC('c1',PT.sales); setC('c3',PT.market); setC('c4',PT.dna); setC('c5',PT.plan);
 setC('c7',PT.dec||[nNow?`지금 결정 ${nNow}개`:'',DD0.length-nNow?`확인 후 확정 ${DD0.length-nNow}개`:''].filter(Boolean).join(' · '));
 // 4. PART 02 = 판단을 바꾼 근거 표 → 대표 자료 1개 → 나머지 사례(펼침)
 const MK=U.market||[], sb=q('#sitB'), c3=q('#c3');
 if(MK.length&&sb&&c3){ sb.classList.add('u45');
  const t=mk('div','u45mk'); t.innerHTML=`<table><colgroup><col class="s"><col><col><col class="g"></colgroup><tr><th>근거</th><th>무엇을 봤나</th><th>그래서 바뀐 판단</th><th></th></tr>${MK.map(m=>`<tr><td class="s"><b>${esc(m.src)}</b><span>${esc(m.area)}</span></td><td>${esc(m.ev)}</td><td class="c">${esc(m.change)}${m.look?`<small>사진에서 볼 것: ${esc(m.look)}</small>`:''}</td><td class="g">${lk('sit-'+m.i,'자료 →')}</td></tr>`).join('')}</table>`;
  c3.querySelector(':scope>.ph').after(t); t.querySelectorAll('a[data-go]').forEach(go);
  const rep=document.getElementById('sit-'+MK[0].i), all=[...sb.querySelectorAll('[id^="sit-"]')], rest=all.filter(e=>e!==rep);
  if(rep){ const lb=mk('div','u45rep'); lb.textContent='대표 자료 — '+MK[0].src; rep.before(lb); }
  if(rest.length){ const d=mk('details','u45more'); d.innerHTML=`<summary>추가 사례 ${rest.length}개 — ${[...new Set(rest.map(e=>{const p=(A.situation.points||[])[+e.id.slice(4)]; return p?p.source:'';}).filter(Boolean))].join(' · ')}</summary>`; const g=mk('div','grid g2'); rest.forEach(e=>g.append(e)); d.append(g); sb.append(d); } }
 // 5. PART 03 = 반영한 방향 | 판매 근거를 보고 조정한 방향 (PART 01·02 숫자를 되풀이한 설명은 뺀다)
 const DN=U.dna, c4=q('#c4');
 if(DN&&c4){ const b=mk('div','u45dna'); b.innerHTML=`<div class="a"><h4>반영한 방향 — MLB DNA·회의 방향 그대로</h4><ul>${(DN.adopt||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div><div class="j"><h4>판매 근거를 보고 조정한 방향</h4><ul>${(DN.adjust||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`;
  c4.querySelector(':scope>.ph').after(b); [...c4.querySelectorAll(':scope>.sec')].slice(0,2).forEach(s=>{const d=s.querySelector(':scope>.sec-d'); if(d) d.remove();}); }
 // 6. PART 04 = RAW → 권고 모델 수, 추가·변경·제외부터 · 시나리오는 펼쳐 보기
 const c5=q('#c5'), BR=A.bridge||{};
 if(c5&&BR.steps){ const n=k=>BR.steps.reduce((s,x)=>s+((x[k]||[]).length),0), ad=n('add'), rm=n('remove'), md=n('modify');
  const b=mk('div','u45br'); b.innerHTML=`<span class="n"><small>${esc((((P.meta||{}).seasons||{}).base_label)||PLs)} RAW</small>${esc(BR.start)}개 → <small>제안</small>${esc(BR.end)}개</span><span class="t">${ad?`<span class="ad">추가 ${ad}</span>`:''}${md?`<span class="md">사양 변경 ${md}</span>`:''}${rm?`<span class="rm">제외 ${rm}</span>`:''}</span>${lk('c6','모델 수 변화표 →')}`;
  c5.querySelector(':scope>.ph').after(b); b.querySelectorAll('a[data-go]').forEach(go);
  const sc=[...c5.querySelectorAll(':scope>.sec')].find(s=>/시나리오/.test((s.querySelector('.sec-h')||{}).textContent||''));
  if(sc){ const f=sc.querySelector(':scope>.sec-f'); if(f){ const d=mk('details','u45sc'); d.innerHTML='<summary>시나리오별 모델 수·물량 보기 — PART 05 선택지와 같은 계산</summary>'; f.before(d); d.append(f);} } }
 // 8. Product = 대표 사진(역할·핵심 수치) | 무엇을 바꿀지(가장 크게) → 판단을 바꾼 실적 → 확정 조건 · 배지·라벨·가장 가까운 RAW·근거는 아래로
 const PH=(o,cls)=>{ if(!o) return ''; const s=o.code?(P.styles||{})[o.code]:null, m=o.mk?(P.market||{})[o.mk]:null, src=String(s?s.img||'':(m?m.i||'':'')).replace(/dims\/resize\/200x200$/,'dims/resize/600x600'); const rc=/RAW/.test(o.role||'')?'raw':(o.mk?'mk':'');
   const nm=s?`${esc(s.nm||o.code)} (${esc(o.code)})`:(m?`${esc(brName(m.b))} · ${esc(mName(m))}`:'');
   return `<figure class="u6p ${cls||''}" ${o.code?`data-pc="${esc(o.code)}"`:''} ${o.mk&&m&&m.u?`onclick="window.open('${esc(m.u)}','_blank')"`:''}><div class="u6im">${src?`<img src="${esc(src)}" referrerpolicy="no-referrer" alt="" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'u6nop',textContent:'사진 없음 — 아래 근거 상세에서 확인'}))">`:'<div class="u6nop">사진 없음</div>'}</div><figcaption><span class="u6r ${rc}">${esc(o.role||'')}</span>${o.stat?`<b>${esc(o.stat)}</b>`:''}<span class="nm">${nm}</span>${o.look?`<small>${esc(o.look)}</small>`:''}</figcaption></figure>`; };
 const UC=U.cards||{};
 if(!(U.v47&&window.__U47)) document.querySelectorAll('#pt3 .r3n[id]').forEach(n=>{ const u=UC[n.id]; if(!u) return; const nh=n.querySelector(':scope>.nh'), rc=n.querySelector(':scope>.r3c'); if(!nh||!rc) return;
  const left=rc.firstElementChild, img=rc.querySelector('details.p3img'); const meta=document.createElement('div'); meta.className='u6m'; [...nh.children].filter(e=>!e.classList.contains('r3t')).forEach(e=>meta.append(e));
  const box=mk('div','u6c'); box.innerHTML=`<div class="u6ph">${PH(u.photo)}${(u.cmp||[]).length?`<div class="u6cmp">${u.cmp.map(o=>PH(o,'sm')).join('')}</div>`:''}</div><div class="u6t"><div class="u6h">${esc(u.title)}</div>${u.fact?`<p class="u6f">${esc(u.fact)}</p>`:''}${u.cond?`<p class="u6k"><b>확정 조건</b>${esc(u.cond)}</p>`:''}</div>`;
  const t=box.querySelector('.u6t'); t.append(meta); const d=mk('details','u6d'); d.innerHTML='<summary>근거 상세 — 라벨 · 가장 가까운 RAW · 근거가 된 26S 실적 · 바꿀 사양 · 사진 전체</summary>'; if(left) d.append(left); if(img){ img.open=true; img.querySelector('summary')&&img.querySelector('summary').remove(); d.append(img);} t.append(d);
  nh.remove(); rc.replaceWith(box); });
 // 첫 화면 핵심 판단에 대표 사진(판단 이해에 도움이 되는 항목만)
 if(box){ box.querySelectorAll('.pk').forEach((el,i)=>{ const o=(UK[i]||{}).img; if(!o) return; el.classList.add('wi'); const s=(P.styles||{})[o.code]; if(!s||!s.img) return; const f=mk('figure','uk-i'); f.dataset.pc=o.code; f.innerHTML=`<div class="u6im"><img src="${esc(String(s.img).replace(/dims\/resize\/200x200$/,'dims/resize/600x600'))}" referrerpolicy="no-referrer" alt="" onerror="this.style.visibility='hidden'"></div><figcaption>${esc(o.role||'')}</figcaption>`; el.querySelector('.uk-n').after(f); }); }
 // PART 01 대표 품번 사진의 판매율 = 무엇 대비인지
 const AV=P.avg||{}, pc1=v=>v==null?'':(Math.round(v*10)/10).toFixed(1)+'%';
 if(AV.cy_st_avg!=null) document.querySelectorAll('#c1 .r3s, #c1 .pcs-h, #c1 .note').forEach(e=>{ if(/^MLB 상품 · 누르면 스타일 카드/.test(e.textContent.trim())&&!e.dataset.av){ e.dataset.av='1'; e.insertAdjacentHTML('beforeend',` <span style="color:#6b7280;font-weight:500">· 판매율 비교 기준 = ${esc(S0)} 평균 전체 ${pc1(AV.cy_st_avg)}${AV.kor_st_avg!=null?' · 한국 '+pc1(AV.kor_st_avg):''}${AV.chn_st_avg!=null?' · 중국 '+pc1(AV.chn_st_avg):''} (판매율 색: 초록 = 그 지역 평균의 1.10배 이상, 빨강 = 0.90배 이하)</span>`);} });
 // PART 01 = 판매율과 판매 수량이 다르게 움직이면 나란히(판매 수량 칸 추가)
 const kp0=q('#kpis'); if(kp0&&(U.kpi||[]).length&&!kp0.querySelector('.kpi.u46')) U.kpi.forEach(k=>kp0.insertAdjacentHTML('beforeend',`<div class="kpi u46 ${esc(k.tone||'')}"><div class="l">${esc(k.l)}</div><div class="v">${esc(k.v)}</div><div class="s">${esc(k.s||'')}</div></div>`));
 // 10. R47 WJ 한 페이지 시범 — Summary 3문장 → Lifestyle → PART 01 판매 리뷰(왜→그래서) → PART 02 출처별 근거 → PART 03 27F 방향 → PART 04 Product(신규·주력)
 const V=U.v47||(window.__U47?{}:null);   // R53: 계획 자료가 없는 페이지도 같은 구성 — 분석 자료에서 바로 만든다(매주 재빌드에도 같은 구조)
 if(V&&window.__U47){ document.body.classList.add('u47');
  const PTS=((A||{}).situation||{}).points||[];
  /* R55: '그래서'로 시작하는 문장을 찾아 나누던 방식(SPL)은 뺐다 — 왜?·그래서·확인 사항은 원본 항목(v47.c1·labels·market)에 따로 적는다 */
  const YI=(why,so,ck,k)=>`${why?`<div class="w"><b>판단 근거${k?' · '+esc(k):''}</b><span>${esc(why)}</span></div>`:''}${so?`<div class="s"><b>${esc(PLs)} 제안${k?' · '+esc(k):''}</b><span>${esc(so)}</span></div>`:(ck&&ck.what?`<div class="s ck"><b>확인 조건${k?' · '+esc(k):''}</b><span>${esc(ck.what)}${ck.why?`<small>이유 · ${esc(ck.why)}</small>`:''}</span></div>`:'')}`;
  const Y=(why,so,ck)=>`<div class="u7y">${YI(why,so,ck)}</div>`, YV=v=>v.rows?`<div class="u7y u7yr">${v.rows.map(r=>`<div class="rw">${YI(r.why,r.so,r.check,r.k)}</div>`).join('')}</div>`:Y(v.why,v.so,v.check);   /* R55: rows = 지역처럼 근거·권고를 짝으로(한국 근거 → 한국 권고) */
  const frag=h=>{const t=document.createElement('template'); t.innerHTML=h.trim(); return t.content.firstElementChild;};
  const H=q('#ptH'), season=P.meta.seasons||{}, base=season.base_label||PLs;
  const styles=P.styles||{}, focus=V.focus||{};
  const photo=(code,role,extra='')=>{
    const item=styles[code];
    if(!item?.img) return '';
    const name=[role,item.nm,code].filter(Boolean).join(' · ');
    const cue=!extra&&P.pair_cues?.[code];
    return `<button type="button" class="brief-item ${extra}" data-pc="${esc(code)}" title="${esc(name)}" aria-label="${esc(name)} 상세 보기"><img src="${esc(item.img)}" alt="${esc(item.nm||code)}" referrerpolicy="no-referrer" ${extra?'loading="lazy"':''} onerror="this.closest('button').remove()"><b>${esc(role)}</b>${cue?`<span class="pair-cue">${esc(cue)}</span>`:''}${!extra&&item.nm?`<span class="item-name">${esc(item.nm)}</span>`:''}<small>${esc(code)}</small></button>`;
  };
  const pair=()=>{
    const {sold, raw, current}=P.brief||{};
    const removed=(BR.steps||[]).some(step=>step.remove?.includes(raw));
    return photo(sold,S0+' 판매 상품')+photo(raw,base+(removed?' RAW · 제외 제안':current?' RAW':' 유사 RAW'));
  };
  const more=(title,items)=>{
    const nodes=items.filter(e=>e&&(e.textContent.trim()||e.querySelector('img')));
    if(!nodes.length) return null;
    const d=mk('details','brief-more');
    d.innerHTML=`<summary>${esc(title)}</summary>`;
    d.append(...nodes);
    return d;
  };
  const sum=(V.summary||[]).length?V.summary:(A.summary||[]).map(x=>x?.text).filter(Boolean);
  // 12/15: 맨 위 결론은 항상 '근거 때문에 결론' 헤드라인(layout.category.head) — 옛 짧은 focus.decision은 헤드라인이 없을 때만
  const fresh=!LC.head&&focus.as_of===(A.as_of||P.meta.sales_week)&&focus.decision&&focus.basis;
  const decision=fresh?focus.decision:(LC.head||A.verdict?.do||sum[0]);
  const basis=fresh?focus.basis:sum.find(s=>s!==decision);
  if(H&&decision){
    const qty=P.alloc?.life?._plan?.total;
    const counts=BR.start!=null&&BR.end!=null?`<span>${esc(base)} RAW → ${esc(PLs)} 제안<strong>${esc(BR.start)}개 → ${esc(BR.end)}개</strong></span>`:'';
    const volume=Number.isFinite(qty)?`<span>전체 제안 물량<strong>${qty.toLocaleString('ko-KR')}pcs</strong></span>`:'';
    const S27=P.ss27, o27=(S27||{}).ord||{}, n0_=v=>Math.round(+v||0).toLocaleString('ko-KR'), oT=(+o27.kor||0)+(+o27.chn||0)+(+o27.sea||0);
    const ss27=S27&&oT?`<div class="ss27"><b>${esc(base)} 발주 결과</b> — 발주까지 끝난 결과입니다. 모델 ${esc(S0)} ${n0_(S27.styles_cy)}개 → ${esc(base)} ${n0_(S27.styles_base)}개, 발주 ${n0_(oT)}pcs(한국 ${n0_(o27.kor)} · 중국 ${n0_(o27.chn)}${+o27.sea?` · 동남아 등 ${n0_(o27.sea)}`:''})로 ${esc(S0)} 입고 ${n0_(S27.stor_cy)}pcs 대비 ${((oT/(+S27.stor_cy||1)-1)*100>=0?'+':'')}${((oT/(+S27.stor_cy||1)-1)*100).toFixed(1)}%입니다. ${Number.isFinite(qty)?`${esc(PLs)} 제안 물량은 ${esc(base)} 발주 대비 ${((qty/oT-1)*100>=0?'+':'')}${((qty/oT-1)*100).toFixed(1)}%입니다. `:''}${esc(base)} 판매 자료는 2월 이후부터 붙입니다.</div>`:'';
    H.className='u7sum brief';
    H.innerHTML=`<div class="brief-copy"><div class="brief-label">${esc(PLs)} 상품 제안</div><p class="brief-lead">${esc(decision)}</p>
      <div class="brief-metrics">${counts}${volume}${P.market_panel?lk('market-signals','시장 비교 →'):''}${lk('c5prod','모델별 제안 →')}</div>
      ${ss27}
      ${basis?`<details><summary>판매 근거</summary><p class="brief-evidence">${esc(basis)}</p></details>`:''}</div><div class="brief-pair">${pair()}</div>`;
    H.querySelectorAll('[data-go]').forEach(go);
  }
  const K7=q('#ptK'); if(K7) K7.remove();
  // (2) Lifestyle = Summary 바로 아래, 번호 없이 · 행마다 모델 수 결론 → 모델 → 물량
  const t2=q('#pt2'), tier2=t2&&t2.closest('.tier');
  if(tier2){ const tn=tier2.querySelector(':scope>.tn'); if(tn) tn.remove(); tier2.classList.add('u7life'); if(H) H.after(tier2); }
  {const LT=P.latest; if(LT&&(LT.musinsa||LT.instagram)){   // 12/15 S/S '최근 시장 판매' — F/W 시즌 자료, 26S 판매 근거와 섞지 않는 참고 칸
    const B26=LT.base26||{}, w=[(LT.window||[])[0],(((LT.musinsa||{}).period)||[])[1]||(LT.window||[])[1]], fmtD=d=>String(d||'').slice(5).replace('-','/');
    const KN={design:'디자인',fit:'핏',len:'기장',mat:'소재',collar:'칼라',neck:'넥'};
    const rows=['design','fit','len','mat'].map(k=>{const a=((LT.instagram||{}).dist||{})[k], b=(B26.ig||{})[k]; if(!a||!a.dist) return '';
      const keys=[...new Set([...Object.keys(a.dist).slice(0,3),...Object.keys((b||{}).dist||{}).slice(0,2)])].slice(0,4);
      return `<tr><td>${KN[k]}</td>${keys.map(v=>{const x=(b&&b.dist||{})[v], y=a.dist[v]; const d=(y??0)-(x??0); return `<td><b>${esc(v)}</b> ${x!=null?x+'%':'–'} → <b>${y!=null?y+'%':'–'}</b>${x!=null&&y!=null&&Math.abs(d)>=5?` <span class="${d>0?'p':'n'}">${d>0?'+':''}${d.toFixed(1)}%p</span>`:''}</td>`}).join('')}</tr>`}).join('');
    const mu=LT.musinsa||{}, br=(mu.brands||[]).slice(0,6), b0=new Map((B26.mu_brands||[]).map((x,i)=>[x.brand,i+1]));
    const goods=(mu.top_goods||[]).slice(0,6).map(g=>`<a class="ltg" href="https://www.musinsa.com/products/${esc(g.goods)}" target="_blank" rel="noopener">${g.img?`<img loading="lazy" referrerpolicy="no-referrer" src="${esc(g.img)}" alt="">`:''}<span>${esc(g.brand)}</span><small>${esc(String(g.name||'').slice(0,34))}</small><small>최고 ${esc(g.best_rank)}위 · ${esc(g.weeks)}주</small></a>`).join('');
    const c=document.createElement('section'); c.className='card ltrend'; c.id='latest-trend';
    c.innerHTML=`<h3>최근 시장 판매 <span class="note">${fmtD(w[0])}~${fmtD(w[1])} · F/W 시즌 자료라 참고로만 봅니다. 28S 판단 근거(26S 판매 기간 2~8월 자료)와 섞지 않습니다.</span></h3>
     ${(((A.layout||{}).ui||{}).v47||{}).latest_note?`<p class="ltn">${esc(A.layout.ui.v47.latest_note)}</p>`:''}
     ${rows?`<h4>인스타 게시물 라벨 비중 — 26S 기간(${n0x(B26.ig_posts)}건) → 지금(${n0x((LT.instagram||{}).posts)}건)</h4><div class="ltw"><table class="lt">${rows}</table></div>`:''}
     ${br.length?`<h4>무신사 랭킹 상위 브랜드 — 지금 ${esc(mu.weeks)}주 점수 비중${B26.mu_period?` (괄호 = 26S 기간 ${fmtD(B26.mu_period[0])}~${fmtD(B26.mu_period[1])} 순위)`:''}</h4><p class="ltb">${br.map((x,i)=>`${i+1}. <b>${esc(x.brand)}</b> ${esc(x.share_pct)}%${b0.has(x.brand)?` (${b0.get(x.brand)}위)`:` (26S 상위 ${(B26.mu_brands||[]).length}위 밖)`}`).join(' · ')}</p>`:''}
     ${goods?`<h4>무신사 지금 상위 상품</h4><div class="ltgs">${goods}</div>`:''}
     <p class="note">티몰 최근 주간 판매와 Brand(경쟁사) 카탈로그는 PART 02 시장 칸에 있습니다.</p>`;
    (tier2||H)&&(tier2||H).after(c);}}

  // One row format for authored and generated reports. Join on the untouched raw key.
  function n0x(v){return Math.round(+v||0).toLocaleString('ko-KR')}
  const lifeRows=new Map((A.plan_top?.lifestyles||[]).map(x=>[x.value,x]));
  const rawValues=Object.values(P.ny_labels||{});
  const rawUnknown=rawValues.length>0&&rawValues.every(x=>x.lifestyle==='TBA');
  const qtyText=n=>Number.isFinite(n)?n.toLocaleString('ko-KR')+'pcs':'—';
  document.querySelectorAll('#pt2 .lmRow').forEach(r=>{
    const name=r.dataset.life, entry=lifeRows.get(name), left=r.querySelector('.lmL');
    const top=left?.querySelector(':scope>.top'), label=top?.querySelector('.nm');
    const qty=left?.querySelector('.l3S'), detail=left?.querySelector('.evt');
    if(!entry||!label||!qty||!detail) return;
    const from=entry.models_base,to=entry.models_to;
    const delta=mk('span','note');
    delta.textContent=rawUnknown?(name==='TBA'?base+' RAW의 Lifestyle이 미입력 상태입니다.':PLs+' 제안 '+to+'개'):
      from===to?base+' RAW '+from+'개 유지':base+' RAW '+from+'개 → '+PLs+' 제안 '+to+'개';
    top.className='brief-line';
    top.replaceChildren(label,delta);
    const amount=qty.querySelector('.kv:last-child');
    if(!amount) return;
    const benchmark=amount.querySelector('.note');
    if(benchmark)detail.querySelector('summary').after(benchmark);
    qty.replaceChildren(amount);
    const markets=mk('div','life-local');
    for(const [key,country] of [['KOR','한국'],['CHN','중국']]){
      const field=mk('span','');
      field.textContent=country+' '+qtyText(entry.regions[key].volume_to);
      markets.append(field);
    }
    qty.after(markets);
    const short=left.querySelector(':scope>.sh'),summary=detail.querySelector('summary');
    summary.textContent='지역별 물량과 판단 근거';
    const authored=V.life?.[name]?.head;
    if(short){
      if(authored) short.textContent=authored;
      short.classList.add('life-head');
      top.after(short);
    }
    // An unclassified RAW model cannot be treated as a removal or a new allocation.
    if(rawUnknown){
      const raw=r.querySelector('.l3R .l3C:nth-child(2)');
      if(raw&&name!=='TBA') raw.textContent='—';
      const compare=r.querySelector('.l3D small:last-of-type');
      if(compare) compare.textContent=base+' RAW 대비 —';
    }
  });
  // 같은 수치를 되풀이하는 설명은 해당 표·사진과 함께 확인할 수 있게 한다.
  const baseNote=q('#pt2 .l3G');
  if(baseNote) baseNote.textContent=(rawUnknown?base+' RAW는 Lifestyle이 미입력 상태입니다. ':'')+(()=>{const vr=((((P.scale||{}).category||{}).compare||{}).volume)||'', vb=S0+' 입고'; return (vr&&vr!==vb)?`막대는 모델 비중, 물량은 ${vr} 대비 변화입니다(${vb}는 참고).`:`막대는 모델 비중, 물량은 ${vb} 대비 변화입니다.`;})()+
    (window.__ACCHOT?` 호조는 ${window.__ACCHOT.rule}입니다.`:(AV.cy_st_avg!=null?` 호조는 전체 판매율 ${pc1(AV.cy_st_avg)} 이상입니다.`:''));
  document.querySelectorAll('#pt2 .lmF .lmE').forEach(e=>{
    const host=e.parentElement;
    host.append(more('호조 모델 비중과 구성 변화',[e]));
  });
  // Keep optional category studies with the relevant comparison, not between primary sections.
  {
    const proposals=more('추가 상품 제안',[q('#ptP')]);
    if(proposals) q('#pt2')?.append(proposals);
  }
  const c1=q('#c1'), secs=c1?[...c1.querySelectorAll(':scope>.sec')]:[];
  // 판매 요약은 상단의 판단 근거와 첫 번째 판매 지표에서 확인한다.
  if(fresh&&secs[0]?.querySelector('.sec-h')) c1.querySelectorAll(':scope>.ph>.u45c,:scope>.ph>.pq').forEach(e=>e.remove());
  const nav=q('nav.cnav');
  if(nav&&matchMedia('(max-width:900px)').matches){
    const home=mk('a','ch');
    home.href='index.html'; home.textContent='전체 목록'; nav.prepend(home);
  }
  const C1A=V.c1||[];
  secs.forEach((s,i)=>{
    if(!s.id) s.id='c1s'+(i+1);
    const v=C1A[i]; if(!v) return;
    const desc=s.querySelector(':scope>.sec-d'), points=s.querySelector(':scope>.sec-pt');
    if(desc&&v.what) desc.textContent=v.what;
    const y=frag(YV(v));
    if(!y.children.length) return;
    const so=[...y.querySelectorAll(':scope>.s,:scope>.rw>.s')];
    const d=more(['판매량·입고·판매율 비교','품번별 실적 비교','한국·중국 판매 비교','가격·출고·컬러·소재 해석'][i]||'실적 비교',[y,desc,points]);
    const head=s.querySelector('.sec-h');
    if(d) head?.after(d);
    if(so.length&&head){ const open=mk('div','u7y so-open'); open.append(...so); head.after(open); }
  });
  if(V.kpi_fix) document.querySelectorAll('#kpis .s, #kpis div').forEach(e=>{ if(e.children.length===0&&e.textContent.trim()===V.kpi_fix[0]) e.textContent=V.kpi_fix[1]; });
  c1&&c1.querySelectorAll('li').forEach(li=>{ if(/입고 효과 .*판매율 효과|판매율 효과 .*입고 효과/.test(li.textContent)) li.remove(); });
  const trim=c=>{
    const lc=c?.querySelector('.cols>div:first-child'); if(!lc) return;
    const title=c.querySelector(':scope>.tt');
    const d=more('분석 근거와 추가 비교',[...lc.children].filter(e=>!e.classList.contains('nums')));
    if(title) lc.prepend(title);
    if(d){
      d.classList.add('u7raw');
      const extra=c.querySelector(':scope>details.sitd');
      if(extra){
        const content=extra.querySelector(':scope>div');
        if(content) d.append(content);
        extra.remove();
      }
      lc.append(d);
    }
  };
  ['자사 판매','지역','라벨'].forEach(name=>PTS.forEach((pt,i)=>{
    if(pt.source===name) trim(document.getElementById('sit-'+i));
  }));
  const s1=document.getElementById('sit-'+PTS.findIndex(x=>x.source==='지역'));
  if(s1&&secs[2]){ const f=secs[2].querySelector(':scope>.sec-f'); if(f) f.prepend(s1); }
  const pt1=q('#pt1'), tier1=pt1&&pt1.closest('.tier');
  if(pt1&&secs[3]){ const cards=[...pt1.querySelectorAll('.csc')].flatMap(g=>{ const up=g.classList.contains('up'); return [...g.querySelectorAll(':scope>.csi')].map(ci=>({ci,up})); });
   const box=frag(`<div class="sec u7lab" id="c1lab"><h3 class="sec-h"><span class="sk">⑤</span>라벨 조합별 판매율과 ${esc(PLs)} 제안</h3><p class="sec-d">${esc(V.lab_lead||'')}</p><div class="u7lg"></div>${V.c1_dir?`<p class="u7dir"><b>${esc(PLs)} 구성 방향</b><span>${esc(V.c1_dir)}</span></p>`:''}</div>`);
   const lg=box.querySelector('.u7lg');
   // 한 모델에 모든 라벨이 정확히 일치할 때만 판매 시즌 예시를 쓴다.
   const example=nm=>{
     const labels=nm.replace(/\s*\((한국|중국)\)\s*$/,'').trim().split(/\s*×\s*/);
     if(labels.length<2||labels.includes('TBA')) return '';
     const region=nm.endsWith('(한국)')?'kst':nm.endsWith('(중국)')?'cst':'st';
     const eligible=Object.entries(P.cy_labels||{}).filter(([code,row])=>{
       const values=Object.values(row);
       return styles[code]?.img && Number.isFinite(styles[code][region]) && labels.every(l=>values.includes(l));
     });
     const code=eligible.sort(([a],[b])=>(styles[b].sale||0)-(styles[a].sale||0))[0]?.[0];
     return photo(code,S0+' 판매 예시','example');
   };
   cards.forEach(({ci,up})=>{ const nm=(ci.querySelector(':scope>b')||{}).textContent||'', f=(ci.querySelector(':scope>.f')||{}).textContent||'', ps=[...ci.querySelectorAll(':scope>p')], act=ps[0], cd=ps.find(p=>/늘리는 조건|조건/.test((p.querySelector('.lb')||{}).textContent||'')), csa=act&&act.querySelector('.csa'), lv=(V.labels||{})[nm]||{};
    let so=lv.so; if(!so&&!lv.check&&act){ const a2=act.cloneNode(true); a2.querySelectorAll('.lb,.csa').forEach(x=>x.remove()); so=a2.textContent.trim(); }
    const cdT=cd?(()=>{const c2=cd.cloneNode(true); const lb=c2.querySelector('.lb'); const k=lb?lb.textContent:''; if(lb) lb.remove(); return [k,c2.textContent.trim()];})():null;
    const card=frag(`<div class="u7lc ${up?'up':'fx'}">${example(nm)}<div class="hd"><span class="tg">${up?'▲ 평균 이상':(/판매 이력(이)? ?없|판매 모델(이)? ?없|판매(가)? 없었|모델 0개/.test(f)&&!/평균(보다)? ?(미만|낮)/.test(f)?'◇ 판매 이력 없음':'◆ 평균 미만')}</span><b>${esc(nm)}</b>${csa?csa.outerHTML:''}</div><p class="wt"><span class="k">판매 비교</span> ${esc(f)}</p>${Y(lv.why,so,lv.check)}${cdT?`<p class="cd"><b>${esc(cdT[0])}</b> ${esc(cdT[1])}</p>`:''}</div>`);
    // 비교 실적과 제안을 먼저 보이고, 긴 추가 설명만 접는다.
    const why=card.querySelector('.u7y>.w');
    if(so&&f&&why&&lv.why.length>60){
      const detail=more('판매 차이가 난 이유',[why.querySelector('span')]);
      if(detail){ why.remove();card.append(detail); }
    }
    lg.append(card);
   });
   const comments=more('라벨 조합 해석과 구성 방향',[box.querySelector('.sec-d'),box.querySelector('.u7dir')]);
   box.querySelector('.sec-d:empty')?.remove();
   if(comments) box.append(comments);
   const salesExtra=more('기간 판매율과 재고 주수',[q('#v2s')]); if(salesExtra)box.append(salesExtra);
   secs[3].after(box); }
  // (4) PART 02 = 출처마다 대표 근거 → 왜? → 그래서 · 대표 카드(같은 폭·같은 사진 높이) · 바로 아래 '전체 자료 펼치기'(제자리에서 펼치고 접힘)
  const c3=q('#c3'), sb=q('#sitB');
  const PK=o=>{ const s=o.code?(P.styles||{})[o.code]:null, m=o.mk?(P.market||{})[o.mk]:null; if(!s&&!m) return '';
   const src=String(s?s.img||'':(m.i||'')).replace(/dims\/resize\/200x200$/,'dims/resize/600x600').replace(/^http:\/\/g\.search\d?\.alicdn\.com\/img\/bao\/uploaded\/i4\//,'https:'+'//img.alicdn.com/bao/uploaded/'); if(!src) return '';
   const nm=s?`${esc(s.nm||o.code)} (${esc(o.code)})`:(m.s==='인스타'?esc(m.n||m.b||''):`${esc(brName(m.b))} · ${esc(mName(m))}`);
   return `<figure class="u7k ${o.code?'mlb':'mk'}" ${o.code?`data-pc="${esc(o.code)}"`:''} ${o.mk&&m.u?`onclick="window.open('${esc(m.u)}','_blank')"`:''}><div class="im"><img src="${esc(src)}" referrerpolicy="no-referrer" alt="" onerror="window.__u7rm(this)"></div><figcaption><span class="rl">${esc(o.role||'')}</span><b class="st">${esc(o.stat||'')}</b>${m&&m.qb?`<span class="qb" style="display:block;font-size:11px;line-height:1.35;color:#4a5568;word-break:break-all">같은 모델 링크 합산: ${Object.entries(m.qb).map(([a,b])=>esc(a)+' '+Number(b).toLocaleString()).join(' + ')}</span>`:''}<span class="nm">${nm}</span></figcaption></figure>`; };
  window.__u7rm=im=>{ const f=im.closest('figure'), w=f&&f.closest('.u7tm'), pk=f&&f.closest('.u7pk'); if(f) f.remove(); if(pk&&window.__u7fit) window.__u7fit(); if(w){ const k=w.querySelector('h3 .k'); if(k) k.textContent=w.querySelectorAll('figure.u7k').length; } };
  const FULL={4:()=>{ const mk_=q('#mkt'); if(!mk_) return []; const out=[]; const cd=[...mk_.children].find(e=>e.classList.contains('card')&&/경쟁사 움직임/.test(e.textContent)); if(cd) out.push(cd); const hs=[...mk_.querySelectorAll(':scope>h3')]; const h=hs.find(e=>/카탈로그/.test(e.textContent)); if(h){ const g=h.nextElementSibling; out.push(h); if(g&&g.classList.contains('gal')) out.push(g);} const cm=document.getElementById('common'); if(cm) out.push(cm); return out; },
   2:()=>{ const g=q('#mkt>.grid'); const out=[]; if(g&&g.children[0]) out.push(g.children[0]); const mk_=q('#mkt'); const h=mk_&&[...mk_.querySelectorAll(':scope>h3')].find(e=>/무신사/.test(e.textContent)); if(h){ const gl=h.nextElementSibling; out.push(h); if(gl&&gl.classList.contains('gal')) out.push(gl);} return out; },
   3:()=>{ const g=q('#mkt>.grid'); const out=[]; if(g&&g.children[1]) out.push(g.children[1]); const ids=Object.keys(P.market||{}).filter(k=>(P.market[k].s||'')==='중국 티몰').sort((a,b)=>((P.market[a].o??999)-(P.market[b].o??999))); if(ids.length){ const w=mk('div','u7tm'); const CM=P.cn_meta||{}; const fg=ids.map(k=>{const m=P.market[k]; return PK({mk:k,role:'중국 티몰'+(m.rn?' · '+m.rn:''),stat:[m.p?mPR(m)+(m.ps==='est'?'(추정)':''):'',m.q!=null&&m.q!==''?mQL(m)+' '+Number(m.q).toLocaleString():'',m.q1!=null?'1주 '+Number(m.q1).toLocaleString():'',m.qb?'링크 '+Object.keys(m.qb).length+'개 합산':''].filter(Boolean).join(' · ')});}).filter(Boolean); const NM=((P.meta||{}).display_name||((Object.keys(P.acc_sections||{}).length&&((P.meta||{}).acc_group||{}).sub_name)?String(P.meta.acc_group.sub_name).split('(')[0]:((P.meta||{}).item_name||'').split(' (')[0])||'').trim(); const N=P.cn_total||ids.length;   /* R54: 제목 = 이 페이지 표시명, N = 집계 대상 수, M = 화면에 실제 남은 사진 카드 수 */
      w.innerHTML=`<h3>티몰 ${NM?esc(NM)+' ':''}상위 상품 ${N}개 중 사진 확인 <span class="k">0</span>개</h3>${CM.qty_label?`<p class="note">${esc(CM.source||'')} 상품의 판매량 = ${esc(CM.qty_label)} · 수량 앞에 '${esc(CM.html_label||'중국팀 주간 리포트 최근 4주')}'가 붙은 상품은 중국팀 주간 리포트 값(기간이 다름) · ${CM.qty_1w_label?`1주 = ${esc(CM.qty_1w_label)} · `:''}순위 = 신상·정가 대비 판매가 70% 이상 링크를 같은 모델끼리 합산한 모델 순위 · 경쟁 브랜드 = 중국팀 ${esc(CM.report_week||'')} 리포트 선정 · 가격 = 정가(추정은 판매 기록의 최고가)</p>`:''}<div class="u7kg">${fg.join('')}</div>`; const kk=w.querySelector('h3 .k'); kk.textContent=w.querySelectorAll('figure.u7k').length; out.push(w);} return out; },
   5:()=>{ const x=document.getElementById('sns'); return x?[...x.children]:[]; },
   6:()=>{ const x=document.getElementById('voc'); return x?[...x.children]:[]; },
   7:()=>{ const x=document.getElementById('cnm'); return x?[x]:[]; }};   // 12/18 RED 칸 '전체 자료' = PART 03 중국 시장(RED·티몰) 요약
  // Keep each source's original index for its citations, photos and deep links.
  const sourceOrder=['한국 시장','중국 시장','경쟁사','SNS','RED','VOC'];   // 12/18: RED(샤오훙수)는 인스타 다음
  const rankOf=m=>{const n=sourceOrder.indexOf(PTS[m.i].source);return n<0?sourceOrder.length:n;};
  const VM=PTS.map((x,i)=>({x,i})).filter(o=>!['자사 판매','지역','라벨'].includes(o.x.source)).map(o=>{ const e=(V.market||[]).find(m=>m.i===o.i); return Object.assign({i:o.i,_p:!!e},e||{}); });
  VM.sort((a,b)=>rankOf(a)-rankOf(b));
  if(c3&&sb&&VM.length){ const mt=c3.querySelector(':scope>.u45mk'); if(mt) mt.remove();
   const list=mk('div','u7mk'); const folds=new Set();
   VM.forEach(m=>{ const c=document.getElementById('sit-'+m.i); /* R55: 왜?·그래서는 원본 v47.market 의 why·so 만 쓴다(문장 찾기 없음) */ if(!c) return; const cols=c.querySelector('.cols'), Lc=cols&&cols.querySelector(':scope>div:first-child'), Rc=cols&&cols.querySelector(':scope>div:nth-child(2)'); if(!Lc) return;
    const tt=c.querySelector(':scope>.tt'), nm=(c.querySelector(':scope>div:first-child')||{}).textContent||'';
    const d=mk('details','u7full'); d.innerHTML=`<summary><span class="o">전체 자료 펼치기</span><span class="x">전체 자료 접기</span></summary><div class="u7fb"></div><button type="button" class="u7cl">▲ 접기</button>`; const fb=d.querySelector('.u7fb');
    // R53: 기본 화면 = 관측 제목(상세 제목) → 근거 줄(keys · 없으면 numbers) + 출처 → 왜?(근거와 결론 연결) → 그래서 · 전체 자료 = 기본 화면에 없는 문장·집계·비교·사례·출처 원문만
    const pt=(((A||{}).situation||{}).points||[])[m.i]||{};
    const sl=[...new Set([...c.querySelectorAll(':scope>details.evt tr>td:first-child')].filter(x=>!x.querySelector('.lbl,br')).map(x=>x.textContent.trim()).filter(Boolean))];   // 출처 = 근거 숫자 표의 출처 열
    const raw=mk('div','u7fo'); raw.innerHTML='<h4>비교 자료와 출처</h4>'; if(tt) raw.append(tt); [...Lc.children].forEach(e=>raw.append(e)); const ev=c.querySelector(':scope>details.evt'); if(ev) raw.append(ev); const sd=c.querySelector(':scope>details.sitd'); if(sd) raw.append(sd);
    const head=m.head||pt.title||m.rep||''; Lc.append(frag(`<div class="u7hd"><p class="h">${esc(head)}</p>${m.sub&&!(pt.keys||[]).length&&!(pt.numbers||[]).length?`<p class="sb">${esc(m.sub)}</p>`:''}</div>`));
    const ky=raw.querySelector(':scope>.keys'); let ev0=null;
    if(ky){ ky.classList.add('u7ky'); Lc.append(ky); ev0=ky; }
    else if((pt.numbers||[]).length){ ev0=frag(`<div class="keys u7ky">${pt.numbers.slice(0,4).map(x=>`<div><span class="tg">${esc(x.label||'')}</span>${esc(x.value||'')}${x.compare&&x.compare!=='—'?` <span class="cp">(${esc(x.compare)})</span>`:''}</div>`).join('')}</div>`); Lc.append(ev0); }
    if(ev0) [...ev0.children].forEach(r=>{ const l=r.firstElementChild; if(!l||r.classList.contains('u7sr')) return; l.classList.add('kl'); const v=document.createElement('span'); v.className='kv'; [...r.childNodes].filter(n=>n!==l).forEach(n=>v.append(n)); r.append(v); });   /* R55: 지표명 | 핵심 수치 · 비교 기준 — 지표명은 한 열(줄바꿈 없이), 긴 설명은 오른쪽 열에서 줄바꿈 */
    if(ev0&&sl.length) ev0.insertAdjacentHTML('beforeend',`<div class="u7sr"><span class="tg">출처</span>${sl.map(esc).join(' · ')}</div>`);
    Lc.append(frag(Y(m.why||pt.why,m.so,m.check)));
    raw.querySelectorAll(':scope>.tt').forEach(x=>x.remove()); [...raw.children].filter(e=>e.tagName==='DIV'&&!e.className&&/^\s*왜\?/.test(e.textContent)).forEach(x=>x.remove());
    const picks=(m.pick||(P.u7picks||{})[m.i]||[]).map(PK).filter(Boolean);
    if(Rc){ const du=Rc.querySelector('.duo')||Rc; if(picks.length){ const od=mk('div','u7fo'); od.innerHTML='<h4>이 출처에 있던 상품 사진</h4>'; [...Rc.children].forEach(e=>od.append(e)); Rc.innerHTML=''; Rc.className='u7pk'; Rc.innerHTML=`<p class="u7phh">관련 상품</p><div class="u7kg n${picks.length}">${picks.join('')}</div>`; fb.append(od);
      const mo=mk('div','u7fo u7more'); mo.hidden=true; mo.innerHTML='<h4>다른 상품</h4><div class="u7kg"></div>'; Rc._more=mo; fb.prepend(mo); } }
    fb.prepend(raw);
    { /* R54 중복 정리: 숫자가 기본 화면에 있어도 기간·비교 대상·지역·예외·해석·품번이 더해지면 남긴다. 기본 화면 문장과 같은 사실만 되풀이하는 문장만 뺀다. */
      const SYN=t=>t.replace(/슬림/g,'Slim').replace(/여유\s*\(세미오버\+\)|여유|세미오버(?:\s*이상)?/g,'Semi Over').replace(/숏\s*\(엉덩이\)|숏/g,'엉덩이').replace(/오버(?!\S)/g,'Over');
      const seen=SYN(((Lc.textContent||'')+' '+head).replace(/\s+/g,' ')); const NUMR=/\d[\d,]*(?:\.\d+)?/g;
      const NEXT=/^\s*\d{2}[FS]\s*(?:RAW\s*)?(?:한국|중국)?\s*(?:에는|에서는|는|에)\s/;   /* 다음 시즌 권고 문장 — 기본 화면 '그래서'로 옮겼다 */
      const CTX=/주간|한 주|주 단위|연속|내리|W\d{2}|솽스이|쌍십일|618|초반|후반|시즌|기간|대비|보다|비해|반면|차이|평균|한국|중국|티몰|무신사|다만|예외|제외|빼면|뿐|봅니다|뜻|때문|이유|보입니다|[0-9][A-Z]{2,}[A-Z0-9]{4,}/;
      const toks=t=>(t.replace(NUMR,' ').match(/[가-힣A-Za-z]{2,}/g)||[]);
      const rep=t0=>{ const t=SYN(t0); if(m.so&&NEXT.test(t0)) return true; if(m.so&&/^\s*\d{2}[FS]\s/.test(t0)){ const a=toks(t), b=SYN(m.so); if(a.length&&a.filter(w=>b.includes(w)).length/a.length>=0.5) return true; }   /* R55: 'PL 중국 Heavy는 …' 처럼 기본 화면 '그래서'를 되풀이하는 다음 시즌 권고 문장 */ const ns=(t.match(NUMR)||[]).filter(n=>n.replace(/,/g,'').length>1||/\./.test(n)); if(ns.some(n=>!seen.includes(n))) return false;
        const tk=toks(t); if(!tk.length) return !!ns.length; const nw=tk.filter(w=>!seen.includes(w)); const ctx=nw.filter(w=>CTX.test(w));
        if(ctx.length) return false; return nw.length/tk.length<0.34; };
      const pr=[...raw.children].find(e=>e.tagName==='DIV'&&!e.className); if(pr){ const parts=pr.innerHTML.split(/(?<=다\.|다\)\.)\s+/).filter(Boolean);   /* R55: '(…늘었습니다).' 로 끝난 문장도 나눈다 */ const keep=parts.filter(h=>{ const d=document.createElement('div'); d.innerHTML=h; return !rep(d.textContent); }); if(m.full){ pr.textContent=m.full; } else if(!keep.length) pr.remove(); else if(keep.length<parts.length) pr.innerHTML=keep.join(' '); }   /* m.full = 분석 원본이 정한 펼침 문장(페이지별) */
      raw.querySelectorAll(':scope>.nums>div').forEach(d=>{ if(rep(d.textContent)) d.remove(); }); const nm=raw.querySelector(':scope>.nums'); if(nm&&!nm.children.length) nm.remove();
      const od=[...fb.children].find(e=>e.classList.contains('u7fo')&&/이 출처에 있던 상품 사진/.test(e.textContent)); if(od){ const h=od.querySelector('h4'); if(h) h.textContent='이 출처에 나온 상품 사례'; const at=raw.querySelector(':scope>.nums')||[...raw.children].find(e=>e.tagName==='DIV'&&!e.className)||raw.querySelector('h4'); at.after(od); od.classList.add('u7cmp'); }
      const sd2=raw.querySelector(':scope>details.sitd'), ev2=raw.querySelector(':scope>details.evt'); if(sd2){ sd2.open=true; raw.append(sd2); } if(ev2){ ev2.open=true; raw.append(ev2); }
      }
    (()=>{ const k={'경쟁사':4,'한국 시장':2,'중국 시장':3,'SNS':5,'RED':7,'VOC':6}[(PTS[m.i]||{}).source]; return FULL[k]?FULL[k]():[]; })().forEach(e=>{ const f=e.closest&&e.closest('details.fold'); if(f) folds.add(f); fb.append(e); }); if(Rc&&Rc._more) fb.append(Rc._more);   // 줄에 못 들어간 대표 사진은 맨 끝
    [...c.querySelectorAll('a')].filter(a=>/전체 자료/.test(a.textContent)).forEach(a=>{ const w=a.parentElement; (w&&w!==c&&w.children.length===1?w:a).remove(); });
    cols.after(d);
    d.querySelector('.u7cl').addEventListener('click',()=>{ d.open=false; const r=d.getBoundingClientRect(); if(r.top<0) d.scrollIntoView({block:'start'}); });
    list.append(c); });
   sb.innerHTML=''; sb.append(list);
   const marketExtra=more('시장 추가 자료',[q('#v2m')]); if(marketExtra) sb.append(marketExtra);
   for(const card of list.children){
     const fb=card.querySelector('.u7fb'), summary=card.querySelector('.u7full>summary .o');
     if(!fb) continue;
     const evidence=card.querySelector('.cols .u7y');
     if(evidence&&card.querySelector('.u7hd')){
       fb.prepend(evidence);
       if(summary) summary.textContent='판단 근거와 전체 자료';
     }
   }
   if(P.market_panel){
     c3.querySelectorAll(':scope>.ph>.u45c,:scope>.ph>.pq').forEach(e=>e.remove());
     sb.prepend(frag(P.market_panel));
   }
   // R52: 대표 사진 줄 = 화면 폭에 맞춰 카드 수(최소 4 · 1440 = 5 · 1900 = 7) · 줄을 고르게 채움 · 줄에 못 들어간 카드는 '전체 자료' 안 '대표 사진 더 보기'
   const FIT=()=>document.querySelectorAll('.u7mk .u7pk').forEach(R=>{ const g=R.querySelector('.u7kg'); if(!g) return; const W=g.clientWidth; if(!W) return; const ks=[...g.children]; const n=Math.min(ks.length,Math.max(W<550?2:W<760?3:4,Math.floor((W+14)/214)));
    ks.forEach((k,i)=>k.classList.toggle('x5',i>=n)); g.style.gridTemplateColumns=`repeat(${n},minmax(0,1fr))`; const mo=R._more; if(mo){ const mg=mo.querySelector('.u7kg'); mg.innerHTML=''; ks.slice(n).forEach(k=>mg.append(k.cloneNode(true))); mo.hidden=!mg.children.length; } });
   window.__u7fit=FIT; FIT(); let rz; addEventListener('resize',()=>{ clearTimeout(rz); rz=setTimeout(FIT,120); });
   folds.forEach(f=>{ const t=(f.querySelector('.fin')||f).cloneNode(true); t.querySelectorAll('summary,h2,h3,p.note').forEach(x=>x.remove()); if(!t.querySelector('img,table,.card,.gal,details')&&t.textContent.trim().length<40) f.remove(); }); }
  // (5) PART 03 = PART 01·02에서 나온 27F 방향을 행동 제목으로
  const c4=q('#c4');
  if(c4&&(V.dirs||[]).length){ const b=frag(`<div class="u7d3"><div class="u7hh">${esc(PLs)} 방향 ${V.dirs.length}가지 — 어느 리뷰에서 나왔나</div><div class="u7gl">${V.dirs.map((d,i)=>`<div class="u7it"><span class="u7no">${i+1}</span><div><div class="u7tt">${esc(d.t)}</div><p class="u7ee">${esc(d.ev)}</p><div class="u7fr"><span>나온 곳</span>${(d.from||[]).map(([t,id])=>`<a href="#${esc(id)}" data-go="${esc(id)}">${esc(t)}</a>`).join('')}</div></div></div>`).join('')}</div></div>`);
   c4.querySelector(':scope>.ph').after(b); b.querySelectorAll('a[data-go]').forEach(go); }
  // (5b) PART 03 ① 첫 줄 '27F 스타일' = 제안 대상 27F RAW 모델 · R56: 품번마다 바뀌는 것이 다르면 dna_row.fx[품번]('현재 → 제안' 또는 한 줄) · 사진은 현재 RAW(제안 사양 아님) · 누르면 PART 04 같은 모델
  const DR=V.dna_row; if(DR&&(DR.codes||[]).length){ const cell=document.querySelectorAll('.dna5>.dsc')[DR.row||0]; if(cell){ cell.innerHTML=`<div class="u7rw">${DR.codes.map(cd=>{ const s=(P.styles||{})[cd]||{}, im=String(s.img||'').replace(/dims\/resize\/200x200$/,'dims/resize/600x600');
    return `<a href="#p3-${esc(cd)}" data-go="p3-${esc(cd)}" title="${esc(s.nm||cd)}"><div class="im">${im?`<img src="${esc(im)}" referrerpolicy="no-referrer" alt="" onerror="this.remove()">`:''}<span class="rw">현재 RAW</span></div><span class="cd">${esc(cd)}</span><span class="fx">${(DR.fx||{})[cd]?(([a,b])=>b!==undefined?`${esc(a)} → <b>${esc(b)}</b>`:`<b>${esc(a)}</b>`)(String(DR.fx[cd]).split(' → ')):`현재 ${esc(DR.from||'')} → 제안 <b>${esc(DR.to||'')}</b>`}</span><span class="go">PART 04 모델 보기 →</span></a>`; }).join('')}</div>${DR.note?`<p class="note" style="margin:6px 0 0;font-size:11.5px">${esc(DR.note)}</p>`:''}`; cell.querySelectorAll('a[data-go]').forEach(go); } }
  // (6) PART 04 = Product(신규 · 주력 · 그 밖의 확인)를 모델별 구성 앞에 · R44 카드(왼쪽 이유·확인 조건 | 오른쪽 사진 펼침)
  const c5=q('#c5'), pt3=q('#pt3'); let PR=V.prod;
  if(!PR&&pt3){ const ids=[...pt3.querySelectorAll('.r3n[id^="p3-"]')].map(n=>n.id); const nw=ids.filter(x=>/^p3-new/.test(x)), mn=ids.filter(x=>!/^p3-new/.test(x));
   PR={order:['main','new','other'], new:nw, main:mn, other:[], new_h:`신규 제안 ${nw.length}개 — ${(((P.meta||{}).seasons||{}).base_label)||PLs} RAW에 없는 모델`, main_h:`주력 상품 ${mn.length}개 — ${(((P.meta||{}).seasons||{}).base_label)||PLs} RAW에서 유지하는 모델`, lead:`${(((P.meta||{}).seasons||{}).base_label)||PLs} RAW에 새로 넣는 모델과 주력 모델을 나눠 봅니다 — 신규 ${nw.length}개 · 주력 ${mn.length}개.`}; }
  if(c5&&PR&&pt3){ const box=frag(`<div class="sec u7pr" id="c5prod"><h3 class="sec-h">Product — ${esc(PLs)} 모델 제안</h3><p class="sec-d">${esc(PR.lead||'')}</p></div>`);
   const card=(id,main)=>{ const n=document.getElementById(id); if(!n) return null; const nh=n.querySelector(':scope>.nh'), rc=n.querySelector(':scope>.r3c'); if(!rc) return n;
    const left=rc.firstElementChild, img=rc.querySelector('details.p3img'), ph=(PR.ph||{})[id]||[];
    const MV=main&&(PR.mainv||{})[id];
    if(MV&&left){ const cd=id.slice(3), s=(P.styles||{})[cd]||{}, raw=ph.find(o=>/RAW/.test(o.role||''))||{};
     if(nh){ const t=nh.querySelector('.r3t'); nh.insertAdjacentHTML('afterbegin',`<span class="u7tn">${esc(s.nm||cd)}</span><span class="u7tc">${esc(cd)}</span><span class="p3st u7main">주력</span>`); if(t) t.remove(); nh.classList.add('u7nh'); }
     const g=mk('div','u7mc'); g.innerHTML=`<div class="u7ma"><div class="u7lbl">${esc((((P.meta||{}).seasons||{})).base_label||'27F')} RAW 모델</div>${PH({code:cd,role:'현재 '+((((P.meta||{}).seasons||{})).base_label||'27F')+' RAW',stat:raw.stat||''},'u7t')}<p class="u7fx">${esc(MV.fix)}</p>${MV.keep?`<p class="u7kp">${esc(MV.keep)}</p>`:''}</div><div class="u7mb"><div class="u7lbl">${esc((MV&&MV.basis)||(((P.meta||{}).seasons||{})).sales||'26F')} 전작 판매</div><div class="u7ev">${PH({code:MV.prev,role:((MV&&MV.basis)||(((P.meta||{}).seasons||{})).sales||'26F')+' 판매 근거',stat:MV.pstat},'u7t')}${(MV.mk||[]).map(o=>PH(Object.assign({role:'시장 참고'},o),'u7t')).join('')}</div></div>`;
     const A=g.querySelector('.u7ma'), B=g.querySelector('.u7mb'); const pr=left.querySelector('.p3raw'); if(pr) pr.remove();
     [...left.querySelectorAll('.p3l')].forEach(x=>{ (/바꿀 사양/.test(x.textContent)?A:B).append(x); }); [...left.children].forEach(x=>B.append(x));
     if(img){ img.open=false; const sm=img.querySelector('summary'); if(sm) sm.textContent='전체 사진 보기'; img.classList.add('u7all'); B.append(img); }
     rc.replaceWith(g); n.classList.add('u7n','u7nm4'); return n; }
    if(main&&nh){ nh.insertAdjacentHTML('afterbegin','<span class="p3st u7main">주력</span>'); }
    const g=mk('div','u7c'); const R=mk('div','u7r');
    R.innerHTML=`<div class="u7ph n${Math.min(ph.length,4)}">${ph.map(o=>PH(o,'u7t')).join('')}</div>`;
    if(img){ img.open=false; const sm=img.querySelector('summary'); if(sm) sm.textContent='전체 사진 보기'; img.classList.add('u7all'); R.append(img); }
    if(main&&(PR.main_line||{})[id]&&left) left.insertAdjacentHTML('afterbegin',`<p class="u7ml"><b>주력 이유</b> ${esc(PR.main_line[id])}</p>`);
    g.append(left||mk('div')); g.append(R); rc.replaceWith(g); n.classList.add('u7n'); return n; };
   const grp=(h,ids,main,extra)=>{ const w=frag(`<div class="u7g${main?' main':''}"><div class="gh">${esc(h)}</div>${extra||''}</div>`); ids.forEach(id=>{ const n=card(id,main); if(n) w.append(n); }); box.append(w); };
   const G={new:()=>grp(PR.new_h,PR.new||[],false), main:()=>grp(PR.main_h,PR.main||[],true,`<p class="gw">${esc(PR.main_why||'')}</p><p class="gr">${esc(PR.main_rule||'')}</p>`), other:()=>{ if((PR.other||[]).length) grp(PR.other_h,PR.other,false); }};
   (PR.order||['new','main','other']).forEach(k=>G[k]&&G[k]());
   const group=box.querySelector('.u7g.main');
   if(group){
     const gr=group.querySelector('.gr');
     if(gr) gr.textContent=gr.textContent.replace(/^주력 선정 기준\s*—\s*/,'');
     const rule=more('주력 선정 기준',[gr]);
     if(rule) (group.querySelector('.gw')||group.querySelector('.gh')).after(rule);
   }
   // 상단의 변화표와 그룹 제목에 이미 있는 개수 안내만 제외한다.
   const lead=box.querySelector(':scope>.sec-d');
   if(lead&&(!lead.textContent.trim()||/^.+RAW에 새로 넣는 모델과 주력 모델을 나눠 봅니다\./.test(lead.textContent))) lead.remove();
   box.querySelectorAll('.u7nm4 .u7ma').forEach(a=>{
     const fix=a.querySelector('.u7fx');
     const detail=a.querySelector('.p3l');
     if(fix?.textContent.trim()&&detail){
       const d=more('사양·검증 방법',[detail]); if(d) a.append(d);
     }
   });
   box.querySelectorAll('.u7nm4 .u7mb').forEach(b=>{
     const stat=b.querySelector('.u7ev')?.textContent||'';
     const carry=[...b.querySelectorAll('.p3l')].find(l=>l.firstElementChild?.textContent==='근거가 된 26S 실적');
     if(!carry) return;
     const t=carry.textContent, nums=t.match(/\d+(?:,\d{3})*(?:\.\d+)?(?:%|pcs|원|위안)/g)||[];
     if(nums.length&&nums.every(n=>stat.includes(n))&&!/다만|반면|미만|이상|예상|제외|조건/.test(t)){
       const d=more('전작 판매 상세',[carry]); if(d) b.append(d);
     }
   });
   const at=c5.querySelector(':scope>.u45br')||c5.querySelector(':scope>.ph'); at.after(box);
   // 매트릭스와 선택지는 그대로 두고 분석 문단은 각 제목에서 펼친다.
   for(const sec of document.querySelectorAll('#c4>.sec,#c5>.sec')){
     const h=sec.querySelector(':scope>.sec-h'); if(!h)continue;
     const copy=[...sec.querySelectorAll(':scope>.sec-d,:scope>.sec-pt')].filter(n=>n.textContent.trim().length>58&&!n.querySelector('img,table,button,input'));
     if(copy.length){ const d=more('세부 근거',copy); if(d)h.after(d); }
   }
   box.querySelectorAll('.u7g').forEach(group=>{
     const lead=group.querySelector(':scope>.gw'), extra=group.querySelector(':scope>.brief-more');
     if(lead&&lead.textContent.length>64&&extra){ extra.append(lead);extra.querySelector('summary').textContent='상품 선정 근거'; }
   });
   if(pt1){ const hs=pt1.querySelector('.hs'), ev=hs&&hs.parentElement.querySelector(':scope>details.evt'), csp=pt1.querySelector('.csp');
    if(hs||ev){ const d=mk('details','u7vol'); d.innerHTML=`<summary>${esc(PLs)} 물량 계산 — ${esc((hs&&hs.textContent.replace(/\s+/g,' ').trim())||'')}</summary>`; if(csp) d.append(csp); if(ev){ ev.open=true; const sm=ev.querySelector('summary'); if(sm) sm.remove(); d.append(ev);} box.after(d); } }
   const tier3=pt3.closest('.tier'); if(tier3) tier3.remove(); }
  if(tier1) tier1.remove();
  const ending={end_sales:'판매·지역별 결론',end_market:'시장 분석 결론',end_dna:'DNA·회의 결론',end_line:'라인별 전략',end_plan:'구성 제안'};
  Object.entries(ending).forEach(([id,name])=>{
    const panel=document.getElementById(id);
    const c=panel?.querySelector('.pend .c .k'), s=panel?.querySelector('.pend .s .k');
    if(c) c.textContent=name;
    if(s) s.textContent=PLs+' 실행안';
  });
  // (7) R50: 근거를 더 보는 링크 = 페이지 아래로 이동하지 않고 누른 자리 바로 아래에서 펼침(PART 02 '전체 자료'와 같은 틀) · # 주소·자동 스크롤 없음
  //     '전체·자세히·상세' 링크 중 접힌 근거(details) 안을 가리키는 것만 바꾼다 — 파트 메뉴 · PART 03→PART 04 상품 · '나온 곳'(펼쳐진 본문으로 이동)은 그대로
  const SECT=t=>{ const d=[...document.querySelectorAll('main details.sec-ev')].find(x=>t.test((x.querySelector(':scope>summary')||{}).textContent||'')); return d?[...d.children].filter(c=>c.tagName!=='SUMMARY'):[]; };
  const FOLDC=t=>{ const f=[...document.querySelectorAll('main details.fold')].find(x=>t.test((x.querySelector(':scope>summary')||{}).textContent||'')); const fin=f&&(f.querySelector(':scope .fin')||f); return fin?[...fin.children].filter(c=>c.tagName!=='SUMMARY'):[]; };
  const WHOLE={salesT:()=>FOLDC(/판매 표 · 라벨별 판매율/), regv:()=>SECT(/지역별 자세히/), market:()=>{ const n=FOLDC(/무신사 · 경쟁사 · 전체 출처/); const h=[...document.querySelectorAll('#lim h3')].find(e=>/웹 출처/.test(e.textContent)); if(h){ const c=h.parentElement.cloneNode(true); c.querySelectorAll('[id]').forEach(x=>x.removeAttribute('id')); c.classList.add('u7src'); n.push(c); } return n; }};   // 출처 목록 = 부록 '웹 출처' 사본(부록은 그대로)
  const PROV=a=>{ if(a.closest('nav,.u7rw')||a.dataset.go||!a.closest('main section[id]')) return null; const id=(a.getAttribute('href')||'').slice(1); if(!id) return null;
   if(WHOLE[id]){ const n=WHOLE[id](); return n.length?n:null; }
   // R51: '지역 전략 2'·'제안 4'·방향 목록 같은 교차 참조도 접힌 카드면 제자리에서 펼친다 (보이는 섹션·파트 메뉴·data-go 칩은 이동 유지)
   const t=document.getElementById(id); if(!t||t.contains(a)) return null; return (t.closest('details')||t.closest('.u7bor'))?[t]:null; };
  const prune=()=>document.querySelectorAll('main details.fold, main details.sec-ev').forEach(d=>{ const box=d.querySelector(':scope .fin')||d; d.hidden=![...box.children].some(c=>c.tagName!=='SUMMARY'); });
  const home=n=>{ if(!n._home){ n._home=document.createComment('u7home'); n.before(n._home); } };
  const back=h=>{ [...h.querySelector('.u7bb').children].forEach(n=>{ if(n._home) n._home.after(n); }); };   // 빌려 온 카드는 닫으면 원래 자리로
  const BOX=a=>{ let h=a._bor; if(h) return h; h=mk('div','u7bor'); h.innerHTML='<div class="u7bb"></div><button type="button" class="u7cl">▲ 접기</button>'; h.hidden=true; h._a=a; a._bor=h;
   const tr=a.closest('tr'); if(tr){ const r=document.createElement('tr'); r.className='u7brow'; const td=document.createElement('td'); td.colSpan=tr.children.length||1; td.append(h); r.append(td); r.hidden=true; tr.after(r); h._row=r; }   // 표 안 링크 = 바로 아래 줄에 펼침
   else (a.closest('p,li,.note,.u7fr')||(a.parentElement&&a.parentElement.tagName==='DIV'?a.parentElement:a)).after(h);
   h.querySelector('.u7cl').addEventListener('click',()=>shut(h)); return h; };
  const shut=h=>{ h.hidden=true; if(h._row) h._row.hidden=true; h._a.classList.remove('u7on'); back(h); prune(); };
  // '판매 전체 자료'·'한국·중국 전체'·'전체 출처 목록' 자료는 처음부터 버튼 자리로 옮긴다 → 페이지 아래 같은 자료·빈 아코디언이 남지 않는다
  document.querySelectorAll('main section[id] a[href^="#"]').forEach(a=>{ const id=(a.getAttribute('href')||'').slice(1); if(!WHOLE[id]||a._bor) return; const n=WHOLE[id](); if(!n.length) return; const h=BOX(a); n.forEach(x=>h.querySelector('.u7bb').append(x)); a.removeAttribute('href'); a.setAttribute('role','button'); a.tabIndex=0; a.dataset.u7w=id; });
  prune(); document.querySelectorAll('main details.fold[hidden], main details.sec-ev[hidden]').forEach(d=>{ if(d.closest('.u7bor')) return; const box=d.querySelector(':scope .fin')||d; if(![...box.children].some(c=>c.tagName!=='SUMMARY')) d.remove(); });
  const keep=(a,f)=>{ const y0=a.getBoundingClientRect().top; f(); const d=a.getBoundingClientRect().top-y0; if(Math.abs(d)>0.5) window.scrollBy(0,d); };   /* R55: 열고 닫을 때 누른 링크가 화면에서 움직이지 않게(빌려 온 카드가 위에서 빠지면 생기던 21px 밀림) */
  const toggle=(a,nodes)=>keep(a,()=>toggle0(a,nodes));
  const toggle0=(a,nodes)=>{ const h=BOX(a); if(!h.hidden){ shut(h); return; }
   if(nodes){ const bb=h.querySelector('.u7bb'); nodes.forEach(n=>{ const o=n.parentElement&&n.parentElement.closest('.u7bor'); if(o&&o!==h){ o.hidden=true; if(o._row) o._row.hidden=true; o._a.classList.remove('u7on'); } home(n); bb.append(n); }); }
   h.querySelectorAll('img[loading="lazy"]').forEach(i=>i.loading='eager'); h.hidden=false; if(h._row) h._row.hidden=false; a.classList.add('u7on'); prune(); };
  document.addEventListener('click',e=>{ const w=e.target.closest&&e.target.closest('a[data-u7w]'); if(w){ e.preventDefault(); e.stopImmediatePropagation(); toggle(w,null); return; }
   const a=e.target.closest&&e.target.closest('a[href^="#"]'); if(!a) return; const nodes=PROV(a); if(!nodes) return;
   e.preventDefault(); e.stopImmediatePropagation(); toggle(a,nodes); },true);
  document.addEventListener('keydown',e=>{ const w=e.target.closest&&e.target.closest('a[data-u7w]'); if(w&&(e.key==='Enter'||e.key===' ')){ e.preventDefault(); toggle(w,null); } });
  if(V.rename) U.rename=(U.rename||[]).concat(V.rename);
  const RW=t=>(U.rename||[]).reduce((x,[f,to])=>x.replace(new RegExp(f,'g'),to),String(t));   // 복사 문장도 화면과 같은 이름
  if(navigator.clipboard&&navigator.clipboard.writeText){ const w0=navigator.clipboard.writeText.bind(navigator.clipboard); navigator.clipboard.writeText=t=>w0(RW(t)); }
  document.addEventListener('copy',e=>{ const a=document.activeElement; if(a&&a.tagName==='TEXTAREA'&&a.value){ a.value=RW(a.value); a.select(); } },true);
 }
 // 9. 우리 카테고리 이름 통일(시범) — 경쟁사 상품명(시장 카드·링크)과 원문 인용은 그대로
 const RN=root=>(U.rename||[]).forEach(([from,to])=>{ const re=new RegExp(from,'g'); const skip=n=>{let e=n.parentElement; while(e){ if(e.matches&&e.matches('.mc,a[href^="http"],script,style,.noimg')) return true; e=e.parentElement;} return false;};
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); const L=[]; while(w.nextNode()) L.push(w.currentNode); L.forEach(n=>{ re.lastIndex=0; if(re.test(n.nodeValue)&&!skip(n)){ re.lastIndex=0; n.nodeValue=n.nodeValue.replace(re,to);} }); document.title=document.title.replace(re,to); });
 const regionPlan=P.alloc?.life?._plan,lifeTable=document.querySelector('.lmRow .lmL')?.closest('.l10');
 if(lifeTable&&regionPlan&&regionPlan.KOR+regionPlan.CHN+regionPlan.ETC===regionPlan.total){
   const fmtQty=v=>v.toLocaleString('ko-KR')+'pcs';
   const totalNote=document.createElement('p');
   totalNote.className='note life-regions';
   totalNote.textContent='Lifestyle 합계는 한국·중국 '+fmtQty(regionPlan.KOR+regionPlan.CHN)+'입니다. 동남아 등 '+fmtQty(regionPlan.ETC)+'를 더하면 전체 '+fmtQty(regionPlan.total)+'입니다.';
   lifeTable.after(totalNote);
 }
 RN(document.body);
 document.dispatchEvent(new Event('category-market-ready'));
 document.querySelectorAll('#c1 .nums .v,#c1 .kpi .v').forEach(el=>{
   if(/^[+−-]?[\d,.]+\s*pcs$/i.test(el.textContent.trim()))el.classList.add('unit-value');
 });
 // 7. PART 05 = 질문 → AI 권고 → 선택지 · 상태 표시(지금 결정 / 확인 후 확정)
 const dec=q('#dec'); if(dec){ const deco=()=>dec.querySelectorAll('.card.dec:not([data-u])').forEach(c=>{ c.dataset.u='1'; const id=c.id.slice(4), d=DD0.find(x=>x.id===id); if(!d) return; const s=ST(d), lb=c.querySelector(':scope>.lbl'), dq=c.querySelector(':scope>.dq'), n=DD0.indexOf(d)+1;
   const k=mk('div','udk'); k.innerHTML=`<span class="ust ${s==='지금 결정'?'now':'chk'}">${esc(s)}</span><span>결정 ${n}</span>`; c.prepend(k);
   const reason=c.querySelector(':scope>.dwhy');
   if(reason&&reason.textContent.trim().length>64&&lb&&dq){
     const detail=mk('details','brief-more');
     detail.innerHTML='<summary>선택 근거</summary>';
     reason.before(detail);detail.append(reason);
   }
   if(lb&&dq){ lb.classList.add('u45'); dq.after(lb); }
   const ky=K.find(x=>x.dec===id&&x.state!=='지금 결정'&&(x.by||x.hold)); if(s!=='지금 결정'&&ky){ const w=c.querySelector(':scope>.dwhy'); const e=mk('div','udc'); e.textContent=(ky.by?'확인: '+ky.by:'')+(ky.by&&ky.hold?' · ':'')+(ky.hold?'보류: '+ky.hold:''); (w||lb).after(e);} });
  deco(); RN(dec); new MutationObserver(()=>{deco(); RN(dec);}).observe(dec,{childList:true}); }
}
 /* R55 첫 화면: 조립(run)과 상품 카드 나란히 놓기(duoCards — 전에는 사진이 다 뜬 뒤 load 때)를 한 번에 끝낸 뒤 화면을 연다. 사진은 기다리지 않는다 */
 const KW=()=>document.querySelectorAll('.keys.u7ky').forEach(k=>{ const L=[...k.querySelectorAll(':scope>div>.kl')]; L.forEach(l=>{ l.style.justifySelf='start'; l.style.width='max-content'; }); const w=Math.max(0,...L.map(l=>l.getBoundingClientRect().width)); L.forEach(l=>{ l.style.justifySelf=''; l.style.width=''; }); if(w) k.style.setProperty('--kw',Math.min(200,Math.ceil(w)+2)+'px'); });   /* 지표명 열 = 그 카드의 가장 긴 지표명(최대 200px) */
 const RUN=()=>{ try{ run(); KW(); }catch(e){ console.error(e); } try{ if(window.__U47&&typeof duoCards==='function') duoCards(); }catch(e){ console.error(e); } document.documentElement.classList.remove('u47w'); };
 if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',()=>setTimeout(RUN,30)); else setTimeout(RUN,30);})();</script>"""


U47_GATE = ("<style>html.u47w body{visibility:hidden}html.u47w::after{content:'화면을 준비하고 있습니다…';visibility:visible;position:fixed;top:38%;left:0;right:0;text-align:center;color:#6b7280;font:15px/1.5 system-ui,sans-serif}</style>"
            "<script>document.documentElement.classList.add('u47w');document.addEventListener('DOMContentLoaded',function(){setTimeout(function(){document.documentElement.classList.remove('u47w')},3000)});</script>")   # R55: 기존 구조가 먼저 보이지 않게 — 조립이 끝나면 run 이 연다(오류가 나도 DOM 준비 3초 뒤 연다)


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


_PICK_ITEMS = {"RS", "SWT", "TO", "PQ", "WS", "DR", "OP", "WP", "SM", "SP", "DP", "SK", "DS", "WJ", "JP", "DK"}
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
    cur_g = next((g for g, (key, _) in GROUP_PAGES.items() if key == stem), cur_g)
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
                   if gp and ((ROOT / f"analysis/{gp[0]}.json").exists() or (SITE / f"{gp[0]}.html").exists()) else "")
            l3.append(f'<div class="l3" data-s="{key}" data-g="{g}"><div class="lbl">{glbl(g)}</div>' + gpl
                      + ("".join(f'<a class="sitm{" on" if s == stem else ""}" href="{s}.html"><b>{html.escape(stem_code(s))}</b><small>{html.escape(ITEMS.get(s.split("_")[0], s))}</small></a>' for s in gs)
                         or '<div class="none">아직 분석한 아이템이 없습니다</div>') + "</div>")
    return (f'<div class="sn" data-cs="{cur_s}" data-cg="{cur_g}"><div class="l1w">{"".join(l1)}</div>'
            f'<div class="l2w">{"".join(l2)}</div><div class="l3w">{"".join(l3)}</div></div>')



def part(n, pid, title, question, body, end=None, fold=None):
    """보고서 파트 하나: 머리(PART n · 제목 · 질문) → 본문 → 근거 자료(접힘) → 결론·전략 상자."""
    folds = "".join(f'<details class="fold"><summary><span>근거 자료</span> {html.escape(s)}</summary><div class="fin">{inner}</div></details>' for s, inner in (fold or []))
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
    c6t = "27F 구성 — 지금 vs AI 제안" if has_raw else "28S 제안 구성"
    sales_fold = ('<div class="card" id="salesT"></div><div class="card" style="margin-top:14px" id="salesX"></div>'
                  '<h3 style="margin:18px 0 6px">라벨 효율</h3><p class="lead">평균 대비 = 그 라벨의 판매율이 전체 평균의 몇 배인지. '
                  + ('26F(마감)' if se.get('sales_closed') else '26F(진행)') + '와 25F 같은 주에서 방향이 같으면 확실한 신호입니다. 오른쪽은 모델 비중 26F(회색) → 27F RAW(파랑).</p><div class="grid" id="labels"></div>')
    body = "".join([
        part(1, "c1", "판매 — 무엇이 늘고 무엇이 줄었나", q("sales", "26F에 어떤 라벨이 잘 팔리고 덜 팔렸나"),
             '<div id="v2s"></div><div id="hits"></div><div id="sitA"></div><div id="sowhat"></div><div id="subsec"></div>',
             "sales", [("판매 표 · 라벨별 판매율 전체", sales_fold)]),
        part(2, "c2", "한국과 중국", q("region", "한국과 중국에서 같이 잘 팔린 것과 한쪽만 잘 팔린 것은"), '<div id="regv"></div>', "region"),
        part(3, "c3", "시장 · 경쟁사 · SNS · 고객", q("market", "시장이 찾는 것과 27F RAW 구성은 얼마나 맞나"),
             '<div id="sitB"></div><div id="v2m"></div><div id="news"></div>', "market",
             [("시장 vs 우리 — 같은 기준으로 맞춘 비교", '<div class="grid g2" id="common"></div>'),
              ("무신사 · 경쟁사 · 전체 출처", '<div id="market"><div id="mkt"></div></div>'),
              ("SNS(인스타) 트렌드", '<div id="snsS"><div id="sns"></div></div>'),
              ("중국 시장 — RED 게시물 · 티몰 판매 상위", '<div id="cnm"></div>'),
              ("고객 목소리(VOC) — 한국 무신사 후기 · 중국 매장 후기", '<div id="vocS"><div id="voc"></div></div>')]),
        part(4, "c4", "MLB DNA·회의와 27F 구성", q("dna", "DNA·판매·시장이 함께 가리키는 27F 구성은"),
             '<div id="dnafit"></div><div class="sh" id="dirH" style="margin:22px 0 10px"><h2 style="font-size:18px">27F DNA·회의 항목과 근거 대조</h2><p>항목마다 판매·한국 시장·경쟁사·SNS·VOC·전략/회의가 같은 쪽을 가리키는지</p></div><div id="dir"></div><div id="xchk"></div>', "dna"),
        part(5, "c5", "라인별 27F 전략", "라인마다 무엇을 몇 개, 언제, 어느 가격에",
             '<div id="lines"></div><details class="apx-in" style="margin-top:10px"><summary style="cursor:pointer;font-weight:700">가격 · 출고 시점 · 컬러·소재 · 지역 · 시나리오 자세히</summary><div id="stg" style="margin-top:10px"></div></details>', "line"),
        part(6, "c6", c6t, q("plan", "모델 수를 어디서 빼고 어디에 넣나 · 사진을 누르면 스타일 카드"),
             '<div id="v2a"></div><div id="grid3"></div><div id="regionAssignments"></div><details class="apx-in fold3" style="margin:12px 0"><summary>라벨별 판매율 표 열기</summary><div id="eff"></div></details><h3 style="margin:18px 0 8px">모델별로 보기 <span class="note" style="font-weight:400">사진을 누르면 스타일 카드와 AI 판단</span></h3><div id="mx"></div><div id="bridge" style="margin-top:14px"></div>',
             "plan", [("제안별 이유와 실제 변화", '<div class="grid" id="plan"></div>'),
                      ("27F 기획판의 부족한 점 · 구성 점검", '<div id="gapS"><div class="grid g2" id="gaps"></div></div><div id="chk" style="margin-top:14px"><div class="grid g2" id="check"></div></div>')]),
        part(7, "c7", "결정할 것", '선택지를 누르면 그 안의 할 일이 아래에 나옵니다 · 파란 테두리가 AI 제안 · 고른 답은 이 기기에만 저장 · <button id="copy" class="opt">선택 내용 복사</button>', ('<p class="note">' + html.escape((a.get('plan_top') or {}).get('decision_scope')) + '</p>' if (a.get('plan_top') or {}).get('decision_scope') else '') + '<div id="dec"></div>'),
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
<nav class="cnav" aria-label="바로가기"><a class="ch" href="#top">27F 큰 전략</a><a class="ch" href="#ov">왜 이 전략인가</a><a class="ch" href="#c1">1 판매</a><a class="ch" href="#c2">2 한국과 중국</a><a class="ch" href="#c3">3 시장 · 경쟁사 · SNS · 고객</a><a class="ch" href="#c4">4 MLB DNA·회의와 27F 구성</a><a class="ch" href="#c5">5 라인별 27F 전략</a><a class="ch" href="#c6">6 {c6t.split(" — ")[0]}</a><a class="ch" href="#c7">7 결정할 것</a><a class="ch" href="#apx">부록</a></nav>
<div class="mt mtr">26F 판매 × 27F RAW 구성 · 기준 {html.escape(a.get('as_of', ''))} · 판매·시장·경쟁사·SNS·VOC·MLB DNA 종합 분석</div>
<div class="mdl" id="mdl"><div class="box"><button class="x" type="button" aria-label="닫기">×</button><div id="mdlIn"></div></div></div>
<div class="rhead"><div class="bc">{"ACC" if ITEM_EN.get(item, ('', ''))[0] in ACC_GROUPS else "APPAREL"} / {html.escape(glbl(ITEM_EN.get(item, ('', ''))[0]))} / {html.escape(stem_code(stem))} · @@SEASON@@</div>
<h1><span class="cd">[{html.escape(stem_code(stem))}]</span> {html.escape(stem_en(stem))}<small>{html.escape(ITEMS.get(item, item))}</small></h1>
{f'<div class="sub"><a href="{item}.html">기존 {item} 분석 보기 ↗</a></div>' if stem.endswith("_codex") else ""}
</div>
<div class="tab on" id="t1">
<section class="rsec" id="top" style="margin-top:0"><div class="sh"><span class="n">STRATEGY</span><h2 class="sx">27F</h2></div><div id="ptH"></div><div id="ptP"></div><div class="tier"><div class="tn">1</div><div class="tb"><div class="tt">Category</div><div id="pt1"></div></div></div><div class="tier"><div class="tn">2</div><div class="tb"><div class="tt">Lifestyle</div><div id="pt2"></div></div></div><div class="tier"><div class="tn">3</div><div class="tb"><div class="tt">Product</div><div id="pt3"></div></div></div></section>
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


# 12/7 화면 정리 시제품(--layout v2): 세 층 — ① 첫 화면 결정 카드 3~4장 ② 섹션마다 결론 제목 + 그림 + 보이는 글 2줄
# ③ '자세히'를 열면 지금 화면의 글·표·계산식·근거가 빠짐없이 그대로. 내용은 analysis.view(결정 카드·섹션 결론)에서 읽고,
# 기존 화면은 그대로 그린 뒤 V2_JS 가 섹션 본문을 '자세히' 안으로 옮긴다(지우지 않는다).
V2_CSS = r"""
.v2ban{font-size:12.5px;color:#3b4a6b;background:#eef2ff;border:1px solid #d6dcf0;border-radius:12px;padding:8px 12px;margin:0 0 12px}
.v2dc .v2grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:12px}
@media(max-width:1250px){.v2dc .v2grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.v2dc .v2grid{grid-template-columns:1fr}}
.v2note{margin:6px 0 0;font-size:13px;color:#6e6e73}
.v2card{background:#fff;border-radius:20px;box-shadow:0 12px 28px rgba(0,0,0,.05);padding:14px;display:flex;flex-direction:column;gap:10px;min-width:0}
.v2tag{display:flex;align-items:center;gap:8px;font-weight:800;font-size:14px;color:#1d2a5b}
.v2tag b{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:99px;background:#1d2a5b;color:#fff;font-size:12.5px}
.v2pics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.v2ph{margin:0;position:relative;display:block;border-radius:14px;overflow:hidden;background:#f5f5f7;aspect-ratio:1/1;cursor:pointer;text-decoration:none!important;color:inherit}
.v2ph img{width:100%;height:100%;object-fit:contain;display:block}
a.v2ph img{object-fit:cover}
.v2ph .cap{position:absolute;left:0;right:0;bottom:0;padding:4px 7px;font-size:11px;line-height:1.3;background:rgba(255,255,255,.9);color:#1d1d1f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.v2ph .cap i{display:block;font-style:normal;color:#6e6e73;font-size:10.5px;overflow:hidden;text-overflow:ellipsis}
.v2who{display:inline-block;font-size:10px;font-weight:700;padding:0 6px;border-radius:99px;background:#e8ecf8;color:#1d2a5b;margin-right:4px}.v2who.o{background:#1d2a5b;color:#fff}
.v2claim{margin:0;font-size:15px;line-height:1.55;font-weight:600;flex:1;word-break:keep-all;overflow-wrap:anywhere}
.v2chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0}.v2card .v2chips{margin:0}
.v2chip{display:inline-flex;flex-direction:column;background:#f0f3fb;border-radius:12px;padding:6px 10px;min-width:0;max-width:100%}
.v2chip small{font-size:11.5px;color:#6e6e73;line-height:1.3}.v2chip b{font-size:15px;color:#1d2a5b;line-height:1.35}
.v2go{font-size:13px;font-weight:700;align-self:flex-start}
.v2kick{margin-bottom:0!important}.v2kick .pn{font-size:11px;padding:2px 10px}.v2kick h2{font-size:14px!important;color:#6e6e73;margin:6px 0 0!important;font-weight:600!important}
.v2h{margin:6px 0 4px}.v2t{font-size:clamp(19px,2.1vw,24px);line-height:1.42;margin:6px 0 12px;font-weight:800;word-break:keep-all;overflow-wrap:anywhere}
.v2l{margin:8px 0 0;font-size:15px;line-height:1.6;color:#333;word-break:keep-all;overflow-wrap:anywhere}
.v2lks{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:10px;font-size:12.5px;color:#6e6e73}
.v2lk{padding:3px 10px;border-radius:99px;background:#fff;border:1px solid #d6dcf0;font-weight:600}
.v2more{margin-top:12px;border-top:1px solid var(--line)}
.v2more>summary{cursor:pointer;list-style:none;padding:10px 0;font-size:13.5px;color:#3b5bdb;font-weight:600}
.v2more>summary::-webkit-details-marker{display:none}
.v2more>summary span{display:inline-block;background:#3b5bdb;color:#fff;border-radius:99px;padding:2px 12px;margin-right:8px}
.v2more>summary em{font-style:normal;color:#8e8e93;font-weight:400;margin-left:6px}
.v2more[open]>summary span::after{content:' · 접기'}
.v2bars{background:#fff;border-radius:16px;padding:12px 14px;margin:0 0 6px;box-shadow:0 6px 18px rgba(0,0,0,.04);max-width:760px}
.v2bt{font-size:12.5px;color:#6e6e73;margin-bottom:6px;display:flex;gap:12px;flex-wrap:wrap}.v2bt b{color:#1d1d1f}
.v2bt i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:4px;vertical-align:-1px}
.v2br{display:grid;grid-template-columns:minmax(90px,170px) 1fr minmax(90px,auto);gap:10px;align-items:center;font-size:13px;margin:5px 0}
.v2br .tr{display:flex;flex-direction:column;gap:2px}.v2br .tr i{display:block;height:8px;border-radius:4px;min-width:2px}
.v2bars i.a{background:#c7ccd8}.v2bars i.b{background:#257de0}.v2bars i.b.neg{background:#d70015}
.v2br .v{white-space:nowrap;color:#6e6e73;text-align:right}.v2br .v b{color:#1d1d1f}
.tier .tt small{font-weight:400;color:#8e8e93;font-size:12px;margin-left:6px}
.rsec:target .v2h,.v2card:target{outline:2px solid #3b5bdb;outline-offset:6px;border-radius:12px}
"""

V2_JS = r"""
(function(){
const V=A.view; if(!V) return;
const CARDS=V.cards||[], SECS=V.sections||{}, byId={}; CARDS.forEach((c,i)=>{c._n=i+1; byId[c.id]=c;});
const navLbl=id=>{const a=document.querySelector('.cnav a[href="#'+id+'"]'); return a?a.textContent:id;};
const chip=x=>`<span class="v2chip"><small>${esc(x.k)}</small><b>${esc(x.v)}</b></span>`;
const chips=l=>(l&&l.length)?`<div class="v2chips">${l.map(chip).join('')}</div>`:'';
const noimg="this.closest('.v2ph').remove()";
function ours(c){const s=P.styles[c]; if(!s||!s.img) return ''; return `<figure class="v2ph" data-pc="${esc(c)}" title="${esc(c)} ${esc(s.nm||'')} · 누르면 스타일 카드"><img referrerpolicy="no-referrer" src="${esc(s.img)}" alt="" onerror="${noimg}"><span class="cap"><span class="v2who o">우리</span>${esc(s.nm||c)}<i>${esc(c)}</i></span></figure>`;}
function ref(id){let src='',b='',n='',u='#';
  if(/^pr:/.test(id)){const q=((((P.v2||{}).prem||{}).items)||[]).find(x=>x.id===id); if(!q) return ''; src=q.media_url||q.image_url; b=q.brand||''; n=q.product_name_ko||q.product_name||''; u=q.product_url||'#';}
  else {const m=(P.market||{})[id]; if(!m) return ''; src=m.i; b=typeof brName==='function'?brName(m.b):(m.b||''); n=typeof mName==='function'?mName(m):(m.n||''); u=m.u||'#';}
  if(!src) return ''; return `<a class="v2ph" href="${esc(u)}" target="_blank" rel="noopener" title="${esc(b)} ${esc(n)}"><img referrerpolicy="no-referrer" src="${esc(src)}" alt="" onerror="${noimg}"><span class="cap"><span class="v2who">참고</span>${esc(b)}<i>${esc(n)}</i></span></a>`;}
const f=v=>v==null?'–':(Math.abs(v)>=1000?Math.round(v).toLocaleString():String(v));
function bars(b){if(!b||!(b.rows||[]).length) return ''; const pair=b.rows.some(r=>r.a!=null), u=b.unit||'', sg=!!b.signed;
  const mx=Math.max(...b.rows.flatMap(r=>[Math.abs(r.a||0),Math.abs(r.b||0)]))||1, w=v=>Math.max(0,Math.abs(v||0)/mx*100).toFixed(1);
  const lg=pair?`<span><i class="a"></i>${esc(b.a_label||'')}</span><span><i class="b"></i>${esc(b.b_label||'')}</span>`:'';
  return `<div class="v2bars"><div class="v2bt"><b>${esc(b.title||'')}</b>${lg}</div>${b.rows.map(r=>`<div class="v2br"><span class="k">${esc(r.k)}</span><span class="tr">${pair?`<i class="a" style="width:${w(r.a)}%"></i>`:''}<i class="b${(r.b||0)<0?' neg':''}" style="width:${w(r.b)}%"></i></span><span class="v">${pair?esc(f(r.a))+(b.cmp?esc(u)+' · ':' → '):''}<b>${sg&&r.b>0?'+':''}${esc(f(r.b))}${esc(u)}</b></span></div>`).join('')}${b.note?`<div class="v2bt" style="margin:6px 0 0">${esc(b.note)}</div>`:''}</div>`;}
function card(c){return `<article class="v2card" id="dc_${esc(c.id)}"><div class="v2tag"><b>${c._n}</b>${esc(c.tag)}</div><div class="v2pics">${(c.ours||[]).map(ours).join('')}${(c.refs||[]).map(ref).join('')}</div><p class="v2claim">${esc(c.claim)}</p>${chips(c.chips)}<a class="v2go" href="#${esc(c.link)}">근거 보기 · ${esc(navLbl(c.link))} ↓</a></article>`;}
const dc=document.getElementById('dc');
if(dc&&CARDS.length) dc.innerHTML=`<div class="sh"><span class="n">DECISION</span><h2>${esc(V.cards_title||'결정 카드')}</h2></div>${V.cards_note?`<p class="v2note">${esc(V.cards_note)}</p>`:''}<div class="v2grid">${CARDS.map(card).join('')}</div>`;
Object.entries(SECS).forEach(([id,s])=>{const sec=document.getElementById(id); if(!sec) return;
  const head=[...sec.children].find(c=>c.classList.contains('ph')||c.classList.contains('sh'));
  const rest=[...sec.children].filter(c=>c!==head), pq=head&&head.querySelector('.pq');
  const det=document.createElement('details'); det.className='v2more';
  const box=document.createElement('div'); box.className='v2in';
  if(pq) box.appendChild(pq); rest.forEach(c=>box.appendChild(c));
  const n=box.textContent.replace(/\s+/g,' ').trim().length;
  det.innerHTML=`<summary><span>자세히</span>이 파트의 전체 글 · 표 · 계산식 · 근거 · 자료 한계 그대로<em>${n.toLocaleString()}자</em></summary>`; det.appendChild(box);
  const cl=(s.cards||[]).map(k=>byId[k]).filter(Boolean).map(c=>`<a class="v2lk" href="#dc_${esc(c.id)}">결정 ${c._n} · ${esc(c.tag)} ↑</a>`).join('');
  const h=document.createElement('div'); h.className='v2h';
  h.innerHTML=`<h3 class="v2t">${esc(s.title_claim)}</h3>${bars(s.bars)}${chips(s.chips)}${(s.lines||[]).map(l=>`<p class="v2l">${esc(l)}</p>`).join('')}${cl?`<div class="v2lks"><span>이 근거로 정한 것</span>${cl}</div>`:''}`;
  if(head){head.classList.add('v2kick'); head.after(h);} else sec.prepend(h);
  h.after(det);
  if(s.tiers) det.querySelectorAll('.tier').forEach((t,i)=>{const tt=t.querySelector('.tt'), v=s.tiers[String(i+1)]; if(tt&&v) tt.innerHTML=`${esc(v)}<small>${esc(tt.textContent)}</small>`;});
});
if(location.hash&&typeof route==='function') route(true);
})();
"""


def page_v2(stem, a, p, stems=None, local=()):
    """시제품 화면: 기본 화면(page)을 그대로 만든 뒤 결정 카드 자리·배너·V2_CSS·V2_JS 를 더한다.
    S3 v3/proto/ 아래에 올려도 되게 다른 페이지 링크는 ../ 로(시제품으로 함께 만든 페이지 local 은 그대로)."""
    h = page(stem, a, p, stems)
    h = h.replace('<section class="rsec" id="top"', '<section class="rsec v2dc" id="dc"></section>\n<section class="rsec" id="top"', 1)
    h = h.replace('<a class="ch" href="#top">', '<a class="ch" href="#dc">결정 카드</a><a class="ch" href="#top">', 1)
    h = h.replace("</style></head>", V2_CSS + "</style></head>", 1)
    ban = (f'<div class="v2ban">화면 정리 시제품 — 결정 카드 → 섹션 결론 → 「자세히」 순서로 봅니다. 글은 지우지 않고 「자세히」 안에 그대로 접었습니다. '
           f'<a href="../{stem}.html">지금 게시 화면 보기 ↗</a></div>')
    h = h.replace('<div class="rhead">', ban + '<div class="rhead">', 1)
    keep = {f"{s}.html" for s in local}
    h = re.sub(r'href="((?:rounds/)?[A-Za-z0-9_]+\.html)"', lambda m: m.group(0) if m.group(1) in keep else f'href="../{m.group(1)}"', h)
    return h.replace("</body>", f"<script>{V2_JS}</script></body>", 1)


GRP_NAMES = {"GRP_HEADWEAR": "모자", "GRP_BAG": "가방", "GRP_SHOES": "신발", "GRP_ETC_ACC": "기타 용품"}


# These exact sources failed in the rendered report. Retain the underlying products,
# market citations and quantities. A corrected URL automatically becomes eligible.
_media_file = ROOT / "plan/unavailable_media.json"
UNAVAILABLE_IMAGES = {url for group in json.loads(_media_file.read_text(encoding="utf-8")).values()
                      for url in group} if _media_file.exists() else set()


def prepare_report_media(a, sp):
    for row in sp["styles"].values():
        if row.get("img") in UNAVAILABLE_IMAGES:
            row["img"] = None
    for row in sp["market"].values():
        if row.get("i") in UNAVAILABLE_IMAGES:
            row["i"] = None
    def filter_lists(obj):
        if isinstance(obj, list):
            for item in obj:
                filter_lists(item)
        elif isinstance(obj, dict):
            for key, value in obj.items():
                if key in ("refs", "images", "samples") and isinstance(value, list):
                    value[:] = [r for r in value if not (isinstance(r, dict) and "img" in r and
                                (r["img"] in UNAVAILABLE_IMAGES or (not r["img"] and not r.get("url"))))]
                filter_lists(value)
    filter_lists(a)
    # Keep the existing gallery's two-sample limit, with no unreviewed substitutions.
    for brand in (sp.get("comp") or {}).get("brands",[]):
        if brand.get("samples") and any(x.get("img") in UNAVAILABLE_IMAGES for x in brand["samples"][:2]):
            brand["samples"] = [x for x in brand["samples"][:2] if x.get("img") not in UNAVAILABLE_IMAGES]
    for item in ((sp.get("v2") or {}).get("prem") or {}).get("items",[]):
        if item.get("media_url") and item.get("image_url") in UNAVAILABLE_IMAGES:
            item["image_url"]=None
    if sp.get("musinsa"):
        sp["musinsa"]["top"]=[x for x in sp["musinsa"]["top"] if x.get("img") not in UNAVAILABLE_IMAGES]


def _pair_cues(pair, sp):
    """Pick one shared axis. Never put different axes or missing values side by side."""
    left,right=pair.get("sold"),pair.get("raw")
    if not left or not right:
        return {}
    a,b=sp["cy_labels"][left],sp["ny_labels"][right]
    options=[]
    for key,axis in (("FIT_INFO1","핏"),("LENGTH_NM","기장"),("lifestyle","Lifestyle")):
        x,y=a.get("_raw_"+key) or a.get(key),b.get("_raw_"+key) or b.get(key)   # 12/16 물량 계산용으로 바꾼 라벨이 아니라 RAW 값을 보여 준다
        if any(not isinstance(t,str) or not t.strip() or len(t)>18 or
               t.strip().upper() in {"TBA","X","-","미입력","미상","기타","N/A","없음","미분류"} for t in (x,y)):
            continue
        option={left:f"{axis} · {x}",right:f"{axis} · {y}"}
        if x!=y and key!="lifestyle":
            return option
        options.append(option)
    return options[0] if options else {}


def _brief_photos(v47, sp):
    """목록과 본문에 같은 상품을 쓴다. 서로 다른 제안의 전작과 RAW는 짝짓지 않는다."""
    prod = v47.get("prod") or {}
    first = {}
    # 편집자가 결론과 직접 연결한 상품이 있다면 그 제안부터 보여 준다.
    selected = (v47.get("focus") or {}).get("photo")
    groups = [prod.get(group) or [] for group in ("main", "new", "other")]
    if selected and any(selected in keys for keys in groups):
        groups.insert(0, [selected])
    for keys in groups:
        for key in keys:
            prev = ((prod.get("mainv") or {}).get(key) or {}).get("prev")
            chosen = (prod.get("ph") or {}).get(key) or []
            codes = [c for c in [prev] + [o.get("code") for o in chosen] if (sp["styles"].get(c) or {}).get("img")]
            sold = next((c for c in codes if c in sp["cy_labels"]), None)
            raw = next((c for c in codes if c in sp["ny_labels"] and c != sold), None)
            if sold or raw:
                pair = dict(sold=sold, raw=raw, current=raw == key.removeprefix("p3-"))
                if sold and raw:
                    return pair
                first = first or pair
    return first


def _grp_links(folder=SITE):
    """12/6: ACC 그룹 개요 페이지(build_group_site.py) 링크 줄 — site/GRP_*.html 이 있을 때만."""
    have = [k for k in GRP_NAMES if (folder / f"{k}.html").exists()]
    if not have:
        return ""
    return ('<p class="foot" style="margin:14px 0 0"><b>ACC 그룹 개요</b> · '
            + " · ".join(f'<a href="{k}.html">{GRP_NAMES[k]} 개요 ↗</a>' for k in have) + "</p>")


def index(cards, folder=SITE):
    """첫 화면(12/5 개편): 보고서 페이지와 같은 디자인 — 시즌(F/W·S/S) → 대분류(OUTER·INNER·BOTTOM·ACC) → 아이템 표."""
    E = html.escape
    def pct(v):
        if v is None:
            return '<span class="na">–</span>'
        cl = "up" if v > 0 else ("dn" if v < 0 else "")
        return f'<span class="{cl}">{"+" if v > 0 else ""}{v:.1f}%</span>'
    def row(c):
        preview = ""
        if c.get("preview"):
            src, name = c["preview"]
            preview = (f'<img width="52" height="56" loading="lazy" referrerpolicy="no-referrer" '
                       f'src="{E(src)}" alt="{E(name)}" title="{E(name)}" onerror="this.remove()">')
        mv = f'{c["m_now"]} → <b>{c["m_reco"]}</b>' if c.get("m_now") is not None else '<span class="na">–</span>'
        tot = f'{c["total"]:,.0f}' if c.get("total") else "–"
        link = f'{c["stem"]}.html'
        if c["stem"] in ACC_TYPE1:
            item = (f'<td class="nm" colspan="2"><a href="{link}">{preview}'
                    f'<span><b>{E(c["en"])}</b><small>{E(c["code"])}</small></span></a></td>')
        else:
            item = (f'<td class="cd"><a href="{link}">{E(c["code"])}</a></td>'
                    f'<td class="nm"><div>{preview}<span><b>{E(c["en"])}</b><small>{E(c["ko"])}</small></span></div></td>')
        return (f'<tr onclick="location.href=\'{link}\'">{item}'
                f'<td class="hl">{E(c["do"])}</td><td class="n mo">{mv}</td>'
                f'<td class="n"><b>{tot}</b><small>{pct(c.get("p_tot"))}</small><small class="ref">{E(c["base"])} 대비</small></td><td class="n">{pct(c.get("p_kor"))}</td><td class="n">{pct(c.get("p_chn"))}</td>'
                f'<td class="n dt">{E(c.get("as_of2") or "")}</td><td class="go">›</td></tr>')
    secs, n_sec = [], 0
    for key, lbl, fn in SEASON_GROUPS:
        cs = [c for c in cards if fn(c["stem"])]
        if not cs:
            continue
        n_sec += 1
        plan = "27F" if key == "FW" else "28S"
        body = ""
        for g in GROUPS:
            gs = sorted((c for c in cs if c["group"] == g), key=lambda c: nav_key(c["stem"]))
            if gs:
                body += f'<tr class="grp"><td colspan="9">{"ACC · " if g in ACC_GROUPS else ""}{glbl(g)}<i>{len(gs)}</i></td></tr>' + "".join(row(c) for c in gs)
        secs.append(f'''<section class="ss"><div class="num">{n_sec}</div><div class="box">
<div class="sh"><div><div class="ey">{"F/W" if key == "FW" else "S/S"} · {len(cs)} CATEGORIES</div><h2>{E(lbl)}</h2>
<p>{"26F 판매 중간 실적을 바탕으로 27F 기획안(RAW)에서 조정할 상품을 짚었습니다." if key == "FW" else "26S 최종 판매 실적과 27S 기획안(RAW)·발주량을 바탕으로 28S 구성을 제안합니다."}</p></div></div>
<div class="tw"><table><thead><tr><th colspan="2">아이템</th><th>핵심 제안</th><th class="n">모델 수<small>RAW → 제안</small></th><th class="n">{plan} 제안 물량<small>전체 · pcs</small></th><th class="n">한국</th><th class="n">중국</th><th class="n dt">기준일</th><th></th></tr></thead>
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
.box{{min-width:0}}.nm>div,.nm>a{{display:flex;gap:10px;align-items:center}}.nm img{{object-fit:contain;border-radius:6px;flex:none}}.hl,.hero p{{word-break:keep-all;overflow-wrap:anywhere}}
.foot a{{display:inline-block;color:#435eac}}.sh h2,.sh p{{word-break:keep-all}}
@media(min-width:901px) and (max-width:1200px){{.tw th,.tw td{{padding-left:6px;padding-right:6px}}.tw .hl{{min-width:235px}}.ss .box{{padding-left:18px;padding-right:18px}}}}
@media(min-width:601px) and (max-width:900px){{.tw th,.tw td{{padding-left:5px;padding-right:5px}}.tw .hl{{min-width:175px}}.tw .go{{display:none}}}}
td.n small.ref{{color:#697383;font-size:11px}}.nm>a span{{max-width:148px;overflow-wrap:anywhere}}.nm>a small{{display:block;line-height:1.35}}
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
@media (max-width:600px){{.wrap,.topbar .in{{padding:16px}}.hero,.box{{padding:16px}}.hero{{gap:14px}}.kpi div{{min-width:0;padding:8px 5px}}.kpi b.s{{font-size:13px}}.kpi small{{font-size:11px}}h1 small{{display:block;margin:6px 0;font-size:16px}}.tw table,.tw tbody,.tw td{{display:block}}.tw thead,.tw td.n,.tw td.go{{display:none}}.tw tr{{display:flex;align-items:center;flex-wrap:wrap;border-bottom:1px solid #e3e5ec;padding:6px 0}}.tw td{{padding:4px 6px;border:0}}.tw td.hl,.tw td[colspan]{{width:100%;min-width:0}}.tw .nm>a span{{max-width:none}}.tw .nm img{{height:50px}}}}
@media(max-width:600px){{.tw td.n:not(.dt){{display:block;align-self:flex-start;flex:1;text-align:left;font-size:12px}}.tw td.n::before{{display:block;font-size:10px;color:#697383}}.tw td.mo::before{{content:"모델 수"}}.tw td.mo+td::before{{content:"제안 물량"}}.tw td.mo+td+td::before{{content:"한국"}}.tw td.mo+td+td+td::before{{content:"중국"}}.tw td.n small.ref{{font-size:10px}}}}
</style></head><body>
<div class="topbar"><div class="in"><div class="brand">MLB CATEGORY<b>AI 분석 보고서</b></div><div class="sp"></div><nav><a href="rounds/index.html">라운드별 기록 ↗</a></nav></div></div>
<div class="wrap">
<div class="ey">APPAREL · ACC / CATEGORY INDEX</div>
<h1><span>[ALL]</span> Category AI Report<small>카테고리 AI 종합 분석</small></h1>
<div class="sub2">OVERVIEW</div>
<div class="hero"><div><div class="lb">카테고리별 구성 제안</div>
<p>품목별 <b>제안 물량</b>과 시장 근거를 확인하세요.</p></div>
<div class="kpi"><div><small>분석 카테고리</small><b>{len(cards)}</b></div><div><small>F/W · S/S</small><b>{n_fw}<span style="opacity:.5"> / </span>{len(cards) - n_fw}</b></div><div><small>최신 기준일</small><b class="s">{E(last)}</b></div></div></div>
{_grp_links(folder)}{''.join(secs)}
<p class="foot">전체 제안 물량에는 한국·중국 외 지역(동남아 등)도 포함합니다. 지역별 증감률은 각 행에 표시된 기준과 비교한 값입니다.</p>
<section class="ss"><div class="num">{n_sec + 1}</div><div class="box"><div class="sh"><div class="ey">HOW IT WORKS</div><h2>작업 흐름</h2><p>모든 카테고리가 같은 순서로 만들어집니다.</p></div>
<div class="flow">{''.join(f'<div>{x}</div>' for x in steps)}</div><div style="height:12px"></div></div></section>
</div></body></html>"""


def rs_strip(k, v):
    """지역 칩: 값 앞에 '한국:' 처럼 이름이 또 붙어 있으면 뗀다."""
    return re.sub(r"^" + re.escape(k) + r"\s*[:：]\s*", "", v or "")


def v3_extra(stem):
    """V3: 점수 구성안(v3/plan)과 사후 검증(v2/backtest) — 화면의 신뢰도 칸·라벨 조합별 구성 판."""
    import statistics as stt
    pf = ROOT / f"plan/{stem}.json"
    if not pf.exists():
        return None, None
    pl = json.loads(pf.read_text(encoding="utf-8"))
    plan = {k: pl.get(k) for k in ("raw_n", "total", "total_alt", "summary", "basis")}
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


LEDGER = False


def _opt(argv, name, default=None):
    """'--name 값' 을 argv 에서 꺼낸다(없으면 default)."""
    if name in argv:
        i = argv.index(name)
        v = argv[i + 1] if i + 1 < len(argv) else default
        del argv[i:i + 2]
        return v
    return default


def main():
    want = sys.argv[1:]
    # 12/9 안전장치: 기본 = 공식 화면(--ui47 · site_round). 옛 구조 site/ 는 --legacy 를 줄 때만(주간 비교용).
    #   옵션 없이 돌려 옛 구조를 검수·URL로 준 실수(12/9) 재발 방지.
    legacy = "--legacy" in want
    if legacy:
        want.remove("--legacy")
    elif "--out" not in want and not any(x in want for x in ("--ui45", "--ledger", "--ls3", "--restruct", "--layout")):
        want += ["--ui47", "--out", "site_round"]
        print("[build_site] 기본 = 공식 화면: --ui47 --out site_round (옛 구조는 --legacy)")
    layout = _opt(want, "--layout", "v1")   # 12/7 v2 = 화면 정리 시제품(결정 카드 · 결론 제목 · 접힘) — 기본(v1) 결과는 그대로
    # 12/7 사용자 확정("전체 새 라운드로 올리고"): analysis layout 이 있는 페이지는 기본(site/)도 세 단계 막대 + 공통 틀(RESTRUCT)로 만든다.
    ls3 = "--ls3" in want   # 12/7 라이프스타일 세 단계 막대 시제품(판매 현황 → RAW → 제안) — 기본 결과는 그대로
    if ls3:
        want.remove("--ls3")
    rs = set((_opt(want, "--restruct", "") or "").split(",")) - {""}   # 12/7 아래쪽 파트 재구성 시제품 — 적은 STEM 만(예: --restruct TR), 기본 결과는 그대로
    ui45 = "--ui45" in want   # 12/8 R45 화면 시범(첫 화면 판단 제목·파트 결론) — site/ 에는 쓰지 않는다
    if ui45:
        want.remove("--ui45")
    ui47 = "--ui47" in want   # 12/8 R47 WJ 한 페이지 시범(Summary 3문장 → Lifestyle → PART 01~04 재조립) — ui45 위에 얹는다, site/ 에는 쓰지 않는다
    if ui47:
        want.remove("--ui47"); ui45 = True
    global LEDGER
    LEDGER = "--ledger" in want   # 12/8 기준 기록 시범 — site/ 에는 쓰지 않는다
    if LEDGER:
        want.remove("--ledger")
    out = _opt(want, "--out")
    OUT = (Path(out) if Path(out).is_absolute() else ROOT / out) if out else (ROOT / "site_proto" if layout == "v2" or ls3 or rs else SITE)
    if OUT.resolve() == SITE.resolve() and (layout == "v2" or ls3 or rs):
        sys.exit("시제품은 site/ 에 쓰지 않는다 — --out site_proto")
    if OUT.resolve() == SITE.resolve() and not legacy:
        sys.exit("site/ 는 옛 구조(주간 비교용) — 쓰려면 --legacy")
    if ui47 and OUT.resolve() == SITE.resolve():
        sys.exit("공식 화면(--ui47)은 site/ 에 쓰지 않는다 — --out site_round")
    if ui45 and OUT.resolve() == SITE.resolve():
        sys.exit("R45 화면 시범은 site/ 에 쓰지 않는다 — --out site_ui45")
    if LEDGER and OUT.resolve() == SITE.resolve():
        sys.exit("기준 기록 시범은 site/ 에 쓰지 않는다 — --out site_ledger")
    OUT.mkdir(exist_ok=True)
    stems = [af.stem for af in sorted((ROOT / "analysis").glob("*.json")) if (ROOT / f"packs/{af.stem}.json").exists() and af.stem not in ("HD_A", "HD_B", "TR_codex") and not af.stem.startswith("GRP_")]   # GRP_ = ACC 그룹 개요(build_group_site.py)   # HD_A·HD_B 옛 시험본(12/4), TR_codex 사용자 지시로 제외(12/5)
    stems.sort(key=lambda k: (list(ITEMS).index(k.split("_")[0]) if k.split("_")[0] in ITEMS else 99, k))
    cards = []
    group_items = {}
    market_file = ROOT / "plan/market_signals.json"
    signals = json.loads(market_file.read_text(encoding="utf-8")) if ui47 and market_file.exists() else None
    for st in stems:
        a = json.loads((_ovr("analysis", st) or ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
        _lf = _ovr("layout", st) or ROOT / f"analysis/layout/{st}.json"   # 12/7 공통 틀 글(agent/LAYOUT_FRAME.md) — analysis 본문을 건드리지 않고 따로 둔다
        if not a.get("layout") and _lf.exists():
            a["layout"] = json.loads(_lf.read_text(encoding="utf-8"))
        p = json.loads((_ovr("packs", st) or ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
        if st.split("_")[0] in _PICK_ITEMS and st.endswith("_28S"):   # 12/21 점수표 품목 팩은 이너 라벨 축 이름이 RAW 컬럼명 그대로 → 화면용 이름(다른 품목은 그대로)
            _axk = {"DENIER_YARN": "원사 굵기", "GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부", "WEAVE": "조직", "SLOT1_NM": "니트 두께" if st.startswith("SWT_") else "시즌감(원단)",
                    "GU": "광택", "NECK_TYPE": "넥 타입", "SHEER": "비침", "FB_WEIGHT": "원단 중량", "PRDT_WEIGHT": "제품 무게감", "RA": "텍스처(Ra)", "STRECH": "스트레치",
                    "FINISHING": "후가공", "FABRIC_BLEND": "혼용", "FIBER_CONTENT": "혼용률", "TYPE": "형태", "DETAIL1": "디테일", "WASHED": "워싱", "UPF": "UPF"}
            for _a in (p.get("internal") or {}).get("axes") or []:
                if _a.get("name") == _a.get("key") and _a.get("key") in _axk:
                    _a["name"] = _axk[_a["key"]]
        if layout != "v2":
            a.pop("view", None)   # 12/7 시제품 전용 키 — 기본 화면 데이터에는 넣지 않는다(기본 결과 바이트 그대로)
        a = core_fill(p, a)
        a = resolve_refs(p, a)   # 근거 ref 의 목록 번호 → 값 이름(화면용)
        a = fit_glossary(p, a)   # R18: 볼캡 핏 코드 → 공식몰 핏 가이드 뜻(plan/fit_guide.json)
        item = st.split("_")[0]
        se = (p.get("meta") or {}).get("seasons") or {}
        preview, decision = None, None
        if not want or st in want or (item in want and not os.environ.get("NE_EXACT")):   # 12/22 새 판 단계는 정확한 스템만(FW TS가 TS_28S 중간 파일을 덮던 문제)
            sp = slim(p, item)
            attach_cn(sp, st)   # 12/17 RED·티몰(plan/cn_market.json) → 비교표 막대 + PART 03 접힘 칸
            if signals:
                import market_panel
                report = signals["categories"].get(st)
                if report and (report["sales"],report["plan"]) == (se["sales"],se["plan"]):
                    sp["market_panel"] = market_panel.render(report,signals["sources"])
                    if report["red"]["n"]:
                        a = market_panel.update_coverage(a)
            if ui47:
                v47 = (((a.get("layout") or {}).get("ui") or {}).get("v47") or {})
                focus = v47.get("focus") or {}
                if focus.get("as_of") == (a.get("as_of") or sp["meta"].get("sales_week")) and focus.get("basis"):
                    decision = focus.get("decision")
                pair = sp["brief"] = _brief_photos(v47, sp)
                sp["pair_cues"] = _pair_cues(pair,sp)
                if pair:
                    code = pair["sold"] or pair["raw"]
                    style = sp["styles"][code]
                    if pair["sold"] and signals and st in signals["categories"]:
                        group_items[st] = dict(photo=style,code=code,decision=decision or "",
                                               qty=None)
                    role = "판매 상품" if pair["sold"] else ("RAW" if pair["current"] else "유사 RAW")
                    preview = style["img"], " · ".join(filter(None, [role, style.get("nm"), code]))
            sp["market"] = cited_market(p, a)
            sp["u7picks"] = auto_picks(p, a, st)   # R53: v47 PART 02 대표 사진 자동(계획 pick 이 없을 때)
            for L_ in sp["u7picks"].values():
                for o_ in L_:
                    k_ = o_.get("mk"); v_ = (p.get("market_items") or {}).get(k_)
                    if k_ and v_ and k_ not in sp["market"]:
                        sp["market"][k_] = {"s": v_["src"], "n": v_.get("name"), "b": v_.get("brand"), "i": v_.get("img"), "u": v_.get("url"), "p": v_.get("price"), "q": v_.get("qty"), "ql": v_.get("qty_label"), "q1": v_.get("qty_1w"), "q1l": v_.get("qty_1w_label"), "qb": v_.get("qty_by_id") if len(v_.get("ids") or []) > 1 else None, "rn": v_.get("rank_note"), "ps": v_.get("price_src"), "pc": v_.get("price_cny"), "t": (v_.get("labels") or {}).get("tags")}
            _cn = [(k_, v_) for k_, v_ in (p.get("market_items") or {}).items() if v_.get("src") == "중국 티몰"]   # R54: 티몰 상위 상품 전체(집계 대상 N)
            sp["cn_total"] = len(_cn)
            _cm = ((p.get("china_weekly") or {}).get("comp_meta") or {})
            if _cm:
                sp["cn_meta"] = {k_: _cm.get(k_) for k_ in ("source", "qty_label", "qty_1w_label", "report_week", "start", "end", "week_start", "week_end")}
            if _cn:
                sp.setdefault("cn_meta", {})["html_label"] = cn_html_label(p)
            for o_, (k_, v_) in enumerate(_cn):
                if k_ in sp["market"]:
                    sp["market"][k_]["o"] = o_
                if k_ not in sp["market"]:
                    sp["market"][k_] = {"s": v_["src"], "n": v_.get("name"), "b": v_.get("brand"), "i": v_.get("img"), "u": v_.get("url"), "p": v_.get("price"), "q": v_.get("qty"), "ql": v_.get("qty_label"), "q1": v_.get("qty_1w"), "q1l": v_.get("qty_1w_label"), "qb": v_.get("qty_by_id") if len(v_.get("ids") or []) > 1 else None, "rn": v_.get("rank_note"), "ps": v_.get("price_src"), "pc": v_.get("price_cny"), "t": (v_.get("labels") or {}).get("tags")}
            for o_, (k_, v_) in enumerate(_cn):
                if k_ in sp["market"]:
                    sp["market"][k_]["o"] = o_
            if item in NAME_FIX and item in ITEMS:
                sp["meta"] = {**(sp.get("meta") or {}), "display_name": ITEMS[item], "label_join": " × "}
            _ax = {}   # R55: 라벨값 → 축(대상 라벨 ' × ' 묶음용) — 전 페이지
            for _a in (p.get("internal") or {}).get("axes") or []:
                for _r in _a.get("rows") or []:
                    if _r.get("value") is not None:
                        _ax.setdefault(str(_r["value"]), _a.get("key"))
            sp["meta"] = {**(sp.get("meta") or {}), "label_axis": _ax}
            if (a.get("sns") or {}).get("curated_only"):
                sp["sns"]["diverse"] = {"posts": []}
            if (ROOT / f"research/{st}_web.md").exists():
                sp["web"] = web_sources(st)   # 28S 는 자기 출처 목록(R07 수정)
            sp["plan3"], sp["trust3"] = v3_extra(st)
            _v2 = acc_v2_of(p)
            if _v2:   # 12/7 ACC v2: 물량 = 기간 판매 예상 + 리드타임 목표 재고 − 이어지는 품번 재고, 비교 = 판매 시즌 실제 입고
                sp["alloc"] = plan_alloc_v2(p, a, st)
                sp["scale"] = v2_scale(sp["scale"], sp["alloc"]["v2"], _v2)
                sp["v2"] = v2_slim(p, _v2, sp["alloc"].pop("v2"))
            else:
                sp["alloc"] = plan_alloc(p, a)   # 3-V: 라벨 조합별 권장 물량(계산식)
                if _ovr("alloc", st):   # R79 로컬 검토: 새 판 물량으로 덮어씀
                    sp["alloc"] = json.loads(_ovr("alloc", st).read_text(encoding="utf-8"))
            compare_js = ""
            if ui47:
                prepare_report_media(a, sp)
                if sp.get("market_panel"):
                    compare_js = "<style>"+market_panel.COMPARE_CSS+"</style>"+market_panel.COMPARE_JS
            sp["decx"] = dec_logic(p, a, st, sp.get("alloc"))
            _lt = ROOT / f"packs/{st}.latest.json"   # 12/15 S/S '최근 시장 판매'(F/W 자료·참고) — scripts/latest_trend.py
            if st.endswith("_28S") and _lt.exists():
                sp["latest"] = json.loads(_lt.read_text(encoding="utf-8"))
                sp["latest"]["base26"] = dict(ig=(p.get("sns") or {}).get("season"), ig_posts=(p.get("sns") or {}).get("season_posts"),
                                              mu_brands=((p.get("market") or {}).get("musinsa") or {}).get("brands", [])[:8],
                                              mu_period=((p.get("market") or {}).get("musinsa") or {}).get("period"))
            if st.endswith("_28S"):   # 12/15 27S 발주 결과(확정) — 화면 맨 위 한 줄
                _c = (p.get("internal") or {}).get("scale", {}).get("category", {})
                _ot = (((p.get("meta") or {}).get("seasons") or {}).get("order_src") or {}).get("totals") or {}
                sp["ss27"] = dict(styles_cy=_c.get("styles_cy"), styles_base=_c.get("styles_base"), stor_cy=_c.get("stor_cy"), st_cy=_c.get("st_cy"),
                                  stor_kor=(_c.get("regions") or {}).get("KOR", {}).get("stor_cy"), stor_chn=(_c.get("regions") or {}).get("CHN", {}).get("stor_cy"),
                                  ord=_ot)   # 12/8 R44: PART 05 선택 조합 검증
            if LEDGER and (ROOT / f"analysis/ledger/{st}.json").exists():   # 12/8 기준 기록 시범(agent/LEDGER_STANDARD.md)
                sp["ledger"] = json.loads((ROOT / f"analysis/ledger/{st}.json").read_text(encoding="utf-8"))
            if layout == "v2":
                (OUT / f"{st}.html").write_text(page_v2(st, a, sp, stems, local=[s for s in stems if s in want or s.split("_")[0] in want]).replace("</body>", PCS_JS + acc_code_js(st) + POLITE_JS + GAP_JS + HL_JS + "</body>"), encoding="utf-8")
                print(f"[{st}] {OUT.name}/{st}.html (v2 시제품)")
                continue
            (OUT / f"{st}.html").write_text(ALI.sub("https://img.alicdn.com/bao/uploaded/", page(st, a, sp, stems).replace('<div class="tab on" id="t1">', deck_entry(st, OUT) + '<div class="tab on" id="t1">', 1).replace("</head>", (U47_GATE if ui47 else "") + "</head>", 1).replace("</body>", PCS_JS + acc_code_js(st) + (LS3_JS if (ls3 or a.get("layout")) else "") + (RESTRUCT_JS if (st in rs or "all" in rs or a.get("layout")) else "") + POLITE_JS + GAP_JS + (SS_RESULT_JS if st.endswith("_28S") else "") + INNER_JS + (OPEN_JS if ui47 else "") + ("<script>window.__U47=1</script>" if ui47 else "") + (UI45_JS if ui45 else "") + compare_js + HL_JS + "</body>")), encoding="utf-8")   # 12/8 티몰 사진: http://g.search*.alicdn.com 은 https 페이지에서 https 로 바뀌어 열리지 않는다 → 같은 사진의 img.alicdn.com https 주소
            if not st.endswith("_28S"):   # 12/16: 고정 문구의 시즌 이름(S/S 기준으로 적힌 것)을 그 페이지 시즌으로
                _se = (sp.get("meta") or {}).get("seasons") or {}
                _S, _PLs, _Bs = _se.get("sales") or "26F", _se.get("plan") or "27F", _se.get("base_label") or _se.get("plan") or "27F"
                _f = OUT / f"{st}.html"; _h = _f.read_text(encoding="utf-8")
                for _a, _b in (("28S 구성 라벨의 26S 판매율 — 27S 발주 대비", f"{_PLs} 제안 구성 라벨의 {_S} 판매율 — {_Bs} RAW 대비"), ("근거가 된 26S 실적", f"근거가 된 {_S} 실적")):
                    _h = _h.replace(_a, _b)
                _f.write_text(_h, encoding="utf-8")
            print(f"[{st}] {OUT.name}/{st}.html")
        try:
            _pl = ((json.loads(_ovr("alloc", st).read_text(encoding="utf-8")) if _ovr("alloc", st) else (plan_alloc_v2(p, a, st) if acc_v2_of(p) else plan_alloc(p, a))).get("life") or {}).get("_plan") or {}
        except Exception:
            _pl = {}
        _vp = _pl.get("vs_base_pct") or {}
        _pc = (a.get("plan_top") or {}).get("category") or {}
        _ok = isinstance(_pc.get("models_base"), (int, float)) and isinstance(_pc.get("models_to"), (int, float))
        _mn, _mr = [_pc.get("models_base")], [_pc.get("models_to")]
        _ko = ITEMS.get(item) or (((p.get("meta") or {}).get("item_name") or item).split(" (")[0])
        compare = ((((p.get("internal") or {}).get("scale") or {}).get("category") or {}).get("compare") or {})
        sales = se.get("sales") or p["meta"]["cy"]
        volume_base = f"{sales} 실제 입고" if acc_v2_of(p) else compare.get("volume") or f"{sales} 입고"
        cards.append(dict(stem=st, item=item, code=stem_code(st), group=ITEM_EN.get(item, ("INNER", ""))[0], en=stem_en(st) or (ITEMS.get(item, item) if st in ACC_TYPE1 else item),
                          ko="" if st in ACC_TYPE1 else _ko, preview=preview, do=decision or (a.get("verdict") or {}).get("do") or (a.get("situation") or {}).get("headline") or a.get("headline", ""),
                          base=volume_base, as_of2=a.get("as_of") or (p.get("meta") or {}).get("sales_week", ""), total=_pl.get("total"), p_tot=_vp.get("total"), p_kor=_vp.get("KOR"), p_chn=_vp.get("CHN"),
                          m_now=int(sum(_mn)) if _ok else None, m_reco=int(sum(_mr)) if _ok else None,
                          label=stem_label(st, p)[1], seasons=f"{se.get('sales', '26F')} 판매 → {se.get('plan', '27F')} 기획",
                          headline=(a.get("situation") or {}).get("headline") or a.get("headline", "") or (a.get("verdict") or {}).get("do", ""), kpis=a.get("kpis", []), as_of=a.get("as_of", ""),
                          n_gaps=len(a.get("gaps", [])), n_plan=len(a.get("next_plan", [])), n_dec=len(a.get("decisions", []))))
    if ui47 and not want and OUT.resolve() == (ROOT / "site_round").resolve():
        if signals:
            import build_group_site
            for card in cards:
                if card["stem"] in group_items:
                    group_items[card["stem"]]["qty"]=int(card["total"])
            build_group_site.write_overviews(OUT, group_items, signals["categories"])
        (OUT / "index.html").write_text(index(cards, OUT), encoding="utf-8")
        print(f"{OUT.name}/index.html")
        return
    if layout == "v2" or ls3 or rs or ui45:   # 시제품은 페이지만 — 목록(index.html)은 만들지 않는다
        return
    (OUT / "index.html").write_text(index(cards), encoding="utf-8")
    print(f"{OUT.name}/index.html")


if __name__ == "__main__":
    main()
