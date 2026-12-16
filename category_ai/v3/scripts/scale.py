"""큰 그림 — 카테고리·라이프스타일 규모 계산 (규칙서 3-R · 3-S).

기획 단계(발주 전)의 주지표는 모델(M)·SKU(컬러) 수, 물량(입고)은 보조 지표다. 모든 숫자를 전체·한국·중국으로 나눈다.

  판매 시즌 예상 마감 판매량 = 지금 누적 판매 ÷ 진도(작년 같은 주 판매 ÷ 작년 마감 판매)   — 시즌이 끝났으면 실제 판매
  적정 입고(성장 0% 가정)   = 예상 마감 판매 ÷ 목표 판매율(작년 마감 판매율)
  다음 시즌 적정 입고        = 적정 입고(0%) × (1 + 시장 성장 가정)
적중률: 판매율이 그 지역 아이템 평균 이상인 스타일의 비율. 적중 상품 입고 비중 = 적중 스타일 입고 ÷ 전체 입고(잘 팔린 상품에 물량을 실었나).
적정 TAG: 적중 스타일의 판매량 가중 중앙값(한국 원, 중국 위안).

pack["internal"]["scale"] = {category: {..., regions: {KOR: {...}, CHN: {...}}}, lifestyles: [...], hits: {...}, formula}
근거 경로 예: internal.scale.category.regions.CHN.vol_g0_pct · internal.scale.lifestyles.Outdoor.regions.KOR.st · internal.scale.hits.cy.CHN.hit_rate
실행(이미 만든 pack 에 덧붙이기): python -X utf8 v3/scripts/scale.py DJ TR SWT TR_28S SWT_28S
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGS = ("KOR", "CHN")
SINGLE_RULE = True   # R18: 판매 시즌 모델 1개 칸은 배수를 신호로만(False 면 R17 이전 계산)
MIN_STOR = 1000   # 3-W: 칸 배수를 쓰는 최소 표본(그 지역 26S 입고 장수)
NEW_DEPTH_RULE = True   # R26: 늘린 모델·새 칸 = 모델당 평균 × (모델당 중앙값 ÷ 평균, 1배 상한), 이력 없는 라이프스타일 = 다른 지역 같은 라이프스타일 깊이(False 면 R25 계산)
MIN_DEPTH_N = 3   # 라이프스타일 깊이 비율을 쓰는 최소 모델 수(미만이면 지역 전체 비율)
STRONG_START_RULE = True   # R27(12/6 사용자): 판매율 평균 이상 라벨 조합의 출발 물량 = max(기준 발주, 판매 시즌 입고)는 판매율 배수 STRONG_IDX 이상인 칸만, 1~STRONG_IDX 칸은 기준 발주에서 출발(False 면 R26 계산)
STRONG_IDX = 1.10
ONE_CELL_LY_RULE = True   # R30: 판매 칸이 하나뿐인 지역은 지역 평균 대신 그 지역 전년 마감 판매율과 비교


def _r(v, d=1):
    return None if v is None else round(v, d)


def _pct(a, b):
    return a / b * 100 if b else None


def _wmed(pairs):
    """(값, 무게) 가중 중앙값"""
    pairs = sorted((v, w) for v, w in pairs if v and w)
    if not pairs:
        return None
    half, acc = sum(w for _, w in pairs) / 2, 0
    for v, w in pairs:
        acc += w
        if acc >= half:
            return v
    return pairs[-1][0]


MIN_PROG = 0.05


def _vol(stor, sale, prog, ly_cl_st, closed):
    est = sale if closed else (sale / prog if prog and prog >= MIN_PROG else None)   # 12/6: 전년 같은 주 진도가 너무 작으면(5% 미만) 예상 마감을 만들지 않는다(PD 동남아 293.6%)
    if est is not None and stor and est > stor:
        est = stor   # 예상 마감 판매는 입고를 넘을 수 없다
    est_st = _pct(est, stor) if est is not None else None
    tgt = ly_cl_st if ly_cl_st else est_st
    vol0 = est / (tgt / 100) if est is not None and tgt else None
    return dict(stor_cy=_r(stor, 0), sale_cy=_r(sale, 0), st_cy=_r(_pct(sale, stor)), est_close_sale=_r(est, 0), est_close_st=_r(est_st),
                target_st=_r(tgt), vol_g0=_r(vol0, 0), vol_g0_pct=_r((vol0 / stor - 1) * 100) if vol0 and stor else None)


def _rs(s, reg, k):
    return ((s.get("reg") or {}).get(reg) or {}).get(k) or 0


def _hits(rows, stor_k, sale_k, reg=None):
    get = (lambda s, k: _rs(s, reg, k)) if reg else (lambda s, k: s.get(k) or 0)
    rows = [s for s in rows if get(s, stor_k) > 0]
    T, S = sum(get(s, stor_k) for s in rows), sum(get(s, sale_k) for s in rows)
    avg = _pct(S, T)
    if not rows or avg is None:
        return None
    hit = [s for s in rows if _pct(get(s, sale_k), get(s, stor_k)) >= avg]
    hs = sum(get(s, stor_k) for s in hit)
    return dict(n=len(rows), hits=len(hit), hit_rate=_r(len(hit) / len(rows) * 100), avg_st=_r(avg),
                hit_stor_share=_r(_pct(hs, T)), hit_sale_share=_r(_pct(sum(get(s, sale_k) for s in hit), S)),
                hit_codes=[s["part_cd"] for s in sorted(hit, key=lambda s: -get(s, sale_k))[:6]])


def _tags(rows, reg, avg):
    """적중 스타일(그 지역 판매율 ≥ 평균)의 판매량 가중 중앙 TAG"""
    key = "tag_price" if reg == "KOR" else "tag_price_chn"
    pool = [s for s in rows if _rs(s, reg, "stor") > 0]
    hit = [s for s in pool if avg and _pct(_rs(s, reg, "sale"), _rs(s, reg, "stor")) >= avg]
    return dict(all=_wmed((s.get(key), _rs(s, reg, "sale")) for s in pool), hit=_wmed((s.get(key), _rs(s, reg, "sale")) for s in hit))


def cell_axis(pack):
    """칸 = 라이프스타일 × 이 축. 의류·UBC 는 FIT_INFO1, ACC 그룹 페이지(12/6)는 팩 meta.acc_group.order_axis(가방=크기, 신발=굽 높이 등)."""
    ag = (pack.get("meta") or {}).get("acc_group")
    if not ag:
        return "FIT_INFO1"
    return (ag.get("order_axis") or {}).get("key") or "_LIFESTYLE_ONLY_"   # 12/6: 그룹 축 없음 → 라이프스타일만(칸 값 TBA 하나)


def scale(pack):
    it = pack["internal"]
    se = (pack.get("meta") or {}).get("seasons") or {}
    closed = bool(se.get("sales_closed"))
    SM = it["summary"]
    cy, ly, ny = it["styles"]["cy_all"], it["styles"].get("ly_all") or [], it["styles"]["ny_all"]
    life = lambda s: (s.get("labels") or {}).get("lifestyle") or "TBA"

    def prog_of(reg):
        r = SM.get(reg) or {}
        a, b = (r.get("ly_same_week") or {}).get("sale"), (r.get("ly_close") or {}).get("sale")
        return a / b if (a and b and not closed) else None

    T = SM["TTL"]
    cat = dict(styles_cy=T["cy"]["styles"], styles_base=len(ny), sku_cy=sum(s.get("n_colors") or 0 for s in cy) or None,
               sku_base=sum(s.get("n_colors") or 0 for s in ny) or None, ly_close_styles=(T.get("ly_close") or {}).get("styles"),
               ly_close_st=(T.get("ly_close") or {}).get("st"), closed=closed, sales=se.get("sales"), ly=se.get("ly"),
               base=se.get("base_label") or se.get("plan"), plan=se.get("plan"), sale_yoy_same_week_pct=T.get("sale_yoy_same_week_pct"))
    cat["styles_pct_base_vs_cy"] = _r((cat["styles_base"] / cat["styles_cy"] - 1) * 100) if cat["styles_cy"] else None
    cat.update(_vol(T["cy"]["stor"], T["cy"]["sale"], prog_of("TTL"), cat["ly_close_st"], closed))
    cat["progress_pct"] = _r(prog_of("TTL") * 100) if prog_of("TTL") else None
    cat["regions"] = {}
    for reg in REGS:
        R = SM.get(reg) or {}
        rows = [s for s in cy if _rs(s, reg, "stor") > 0]
        v = _vol(R.get("cy", {}).get("stor") or 0, R.get("cy", {}).get("sale") or 0, prog_of(reg), (R.get("ly_close") or {}).get("st"), closed)
        v.update(styles_cy=len(rows), ly_close_st=(R.get("ly_close") or {}).get("st"), progress_pct=_r(prog_of(reg) * 100) if prog_of(reg) else None,
                 stor_share=_r(_pct(R.get("cy", {}).get("stor") or 0, T["cy"]["stor"])), sale_share=_r(_pct(R.get("cy", {}).get("sale") or 0, T["cy"]["sale"])),
                 base_with_order=sum(1 for s in ny if (s.get("ord_kor" if reg == "KOR" else "ord_chn") or 0) > 0),
                 tag=_tags(cy, reg, v["st_cy"]), tag_unit="원" if reg == "KOR" else "위안")
        cat["regions"][reg] = v
    # 라이프스타일
    ax = next((a for a in it["axes"] if a["key"] == "lifestyle"), None)
    lifes = []
    for r in (ax or {}).get("rows") or []:
        v = r["value"]
        rc, rl, rn = [s for s in cy if life(s) == v], [s for s in ly if life(s) == v], [s for s in ny if life(s) == v]
        pr = (r.get("sw_progress_pct") or 0) / 100 or prog_of("TTL")
        b = dict(value=v, styles_cy=len(rc), styles_ly=len(rl), styles_base=len(rn),
                 sku_cy=sum(s.get("n_colors") or 0 for s in rc) or None, sku_base=sum(s.get("n_colors") or 0 for s in rn) or None,
                 ly_close_st=r.get("ly_cl_st"), cy_style_pct=r.get("cy_style_pct"), base_style_pct=r.get("ny_style_pct"))
        b.update(_vol(sum(s.get("stor") or 0 for s in rc), sum(s.get("sale") or 0 for s in rc), pr, r.get("ly_cl_st"), closed))
        b["progress_pct"] = _r(pr * 100) if pr and not closed else None
        b["regions"] = {}
        for reg in REGS:
            st_, sl_ = sum(_rs(s, reg, "stor") for s in rc), sum(_rs(s, reg, "sale") for s in rc)
            lst, lsl = sum(_rs(s, reg, "cl_stor") for s in rl), sum(_rs(s, reg, "cl_sale") for s in rl)
            rv = _vol(st_, sl_, prog_of(reg), _pct(lsl, lst), closed)
            rv.update(styles_cy=sum(1 for s in rc if _rs(s, reg, "stor") > 0), ly_close_st=_r(_pct(lsl, lst)),
                      stor_share_in_region=_r(_pct(st_, (SM.get(reg) or {}).get("cy", {}).get("stor") or 0)),
                      tag=_tags(rc, reg, cat["regions"][reg]["st_cy"]))
            b["regions"][reg] = rv
        lifes.append(b)
    tot0 = sum(x["vol_g0"] or 0 for x in lifes)
    for x in lifes:
        x["vol_g0_share"] = _r((x["vol_g0"] or 0) / tot0 * 100) if tot0 else None
        x["stor_share_cy"] = _r(_pct(x["stor_cy"], T["cy"]["stor"]))
    # 3-T: 비교 기준 = 가장 최근 구성(RAW). 물량 기준은 RAW 발주(입력된 모델이 70% 이상일 때), 아니면 판매 시즌 입고.
    ok = lambda s, k: (s.get(k) or 0) > 0
    anyord = sum(1 for s in ny if ok(s, "ord_kor") or ok(s, "ord_chn") or ok(s, "ord_gvl"))
    ready = bool(ny) and anyord / len(ny) >= 0.7
    B = cat["base"]
    O = {"KOR": sum(s.get("ord_kor") or 0 for s in ny), "CHN": sum(s.get("ord_chn") or 0 for s in ny), "ETC": sum(s.get("ord_gvl") or 0 for s in ny)}
    cat["base_order"] = dict(ready=ready, models_with_order=anyord, coverage_pct=_r(_pct(anyord, len(ny))), total=_r(sum(O.values()), 0) if ready else None,
                             KOR=_r(O["KOR"], 0) if ready else None, CHN=_r(O["CHN"], 0) if ready else None, ETC=_r(O["ETC"], 0) if ready else None)
    cat["compare"] = dict(models=f"{B} RAW", volume=(f"{B} 발주" if ready else f"{cat['sales']} 입고"),
                          note=(None if ready else f"{B} RAW 발주가 {anyord}/{len(ny)}개 모델만 들어와 물량은 {cat['sales']} 입고와 비교한다"))
    cat["vol_base"] = cat["base_order"]["total"] if ready else cat["stor_cy"]
    for reg in REGS:
        R = cat["regions"][reg]
        R["models_base"] = R["base_with_order"] if ready else None
        R["vol_base"] = cat["base_order"][reg] if ready else R["stor_cy"]
    E = SM.get("SEA") or {}
    es, el = (E.get("cy") or {}), (E.get("ly_close") or {})
    cat["etc"] = dict(name="동남아 등", stor_cy=_r(es.get("stor"), 0), sale_cy=_r(es.get("sale"), 0), st_cy=es.get("st"), ly_close_st=el.get("st"),
                      stor_share=_r(_pct(es.get("stor") or 0, T["cy"]["stor"])), sale_share=_r(_pct(es.get("sale") or 0, T["cy"]["sale"])),
                      vol_base=cat["base_order"]["ETC"] if ready else _r(es.get("stor"), 0))
    cat["etc"].update({k: v for k, v in _vol(es.get("stor") or 0, es.get("sale") or 0, prog_of("SEA"), el.get("st"), closed).items()
                       if k in ("est_close_sale", "est_close_st", "target_st", "vol_g0")})
    # 3-U: 시장 성장 가정도 계산식으로 — 중국 = 중국 지사 주간 리포트 티몰 카테고리 최근 4주 매출 전년 대비의 주별 평균, 한국·동남아 = 시장 증감 자료 없음 → 0%
    cw = pack.get("china_weekly_trend") or {}
    wk = [(w, ((v or {}).get("market_cat_month") or {}).get("yoy")) for w, v in sorted(cw.items())]
    wk = [(w, float(y)) for w, y in wk if y not in (None, "")]
    gC = _r(sum(y for _, y in wk) / len(wk)) if wk else 0.0
    cat["growth"] = {
        "KOR": (lambda nv: dict(pct=None, src=f"네이버 검색량 상위 키워드별 {nv['window']['cy'][0]}~{nv['window']['cy'][1]} 전년 같은 주 대비(합치지 않음): " + " · ".join(f"{x['kwd']} {x['yoy']:+.1f}%" for x in nv['top'] if x.get('yoy') is not None),
                                kw=nv["top"]) if nv and nv.get("top") else dict(pct=0.0, src="한국 카테고리 시장 증감 자료 없음 → 0%"))(pack.get("naver_kwd")),
        "CHN": dict(pct=gC, src=(f"티몰 카테고리 최근 4주 매출 전년 대비, {wk[0][0]}~{wk[-1][0]} {len(wk)}주 평균" if wk else "중국 지사 주간 리포트에 이 아이템의 티몰 카테고리 매출이 없음 → 0%(참고만, 계산에 곱하지 않음)"),
                    weeks={w: y for w, y in wk}),
        "ETC": dict(pct=0.0, src="동남아 시장 증감 자료 없음 → 0%")}
    pv = {"KOR": cat["regions"]["KOR"]["vol_g0"], "CHN": cat["regions"]["CHN"]["vol_g0"], "ETC": cat["etc"].get("vol_g0")}
    plan = {r: _r((v or 0) * (1 + (cat["growth"][r]["pct"] or 0) / 100), 0) for r, v in pv.items()}
    g0 = sum(v or 0 for v in pv.values())
    plan["total"] = _r(sum(plan.values()), 0)
    plan["growth_pct"] = _r((plan["total"] / g0 - 1) * 100) if g0 else None
    plan["vs_base_pct"] = {r: (_r((plan[r] / b - 1) * 100) if b else None) for r, b in
                           (("KOR", cat["regions"]["KOR"]["vol_base"]), ("CHN", cat["regions"]["CHN"]["vol_base"]), ("ETC", cat["etc"]["vol_base"]), ("total", cat["vol_base"]))}
    plan["formula"] = (f"지역 물량 = {se.get('sales')} 판매" + ("" if closed else "(예상 마감)") + f" ÷ 목표 판매율({se.get('ly')} 마감) × (1 + 그 지역 시장 성장 가정). 전체 = 세 지역 합")
    cat["plan"] = plan
    for x in lifes:
        rn = [s for s in ny if life(s) == x["value"]]
        x["vol_base"] = _r(sum((s.get("ord_kor") or 0) + (s.get("ord_chn") or 0) + (s.get("ord_gvl") or 0) for s in rn), 0) if ready else x["stor_cy"]
        for reg, k in (("KOR", "ord_kor"), ("CHN", "ord_chn")):
            xr = x["regions"][reg]
            xr["models_base"] = sum(1 for s in rn if ok(s, k)) if ready else None
            xr["vol_base"] = _r(sum(s.get(k) or 0 for s in rn), 0) if ready else xr["stor_cy"]
    kc = lambda x: (x["regions"]["KOR"]["vol_base"] or 0) + (x["regions"]["CHN"]["vol_base"] or 0)
    vb = sum(kc(x) for x in lifes)
    for x in lifes:
        x["vol_base_share"] = _r(kc(x) / vb * 100) if vb else None  # 한국+중국 기준 물량 비중
    # 3-V: 판매율 평균 이상 라벨 조합 점검 — 라이프스타일 × 핏 칸마다 판매 시즌 수요(판매 ÷ 목표 판매율)와 기준 구성(RAW) 발주 비교
    CAX = cell_axis(pack)
    ck = lambda s: (life(s), (s.get("labels") or {}).get(CAX) or "TBA")
    cells = {}
    for s in cy:
        c = cells.setdefault(ck(s), dict(lifestyle=ck(s)[0], fit=ck(s)[1], n_cy=0, stor_cy=0, sale_cy=0, n_base=0, ord_base=0))
        c["n_cy"] += 1; c["stor_cy"] += s.get("stor") or 0; c["sale_cy"] += s.get("sale") or 0
        rg = c.setdefault("reg", {r: dict(n=0, stor=0, sale=0) for r in REGS})
        for r in REGS:
            if _rs(s, r, "stor") > 0:
                rg[r]["n"] += 1; rg[r]["stor"] += _rs(s, r, "stor"); rg[r]["sale"] += _rs(s, r, "sale")
    for s in ny:
        c = cells.setdefault(ck(s), dict(lifestyle=ck(s)[0], fit=ck(s)[1], n_cy=0, stor_cy=0, sale_cy=0, n_base=0, ord_base=0))
        c["n_base"] += 1; c["ord_base"] += (s.get("ord_kor") or 0) + (s.get("ord_chn") or 0) + (s.get("ord_gvl") or 0)
        rg = c.setdefault("reg", {r: dict(n=0, stor=0, sale=0) for r in REGS})
        for r, k_ in (("KOR", "ord_kor"), ("CHN", "ord_chn")):
            rg[r]["ord"] = (rg[r].get("ord") or 0) + (s.get(k_) or 0)
            rg[r]["n_base"] = (rg[r].get("n_base") or 0) + (1 if (s.get(k_) or 0) > 0 else 0)
        c["ord_kc"] = (c.get("ord_kc") or 0) + (s.get("ord_kor") or 0) + (s.get("ord_chn") or 0)
    tgt = cat["target_st"]
    avg_ = cat["est_close_st"] if not closed else cat["st_cy"]
    out_cells = []
    for c in cells.values():
        est = c["sale_cy"] if closed else (c["sale_cy"] / prog_of("TTL") if prog_of("TTL") else None)
        c["st_cy"] = _r(_pct(c["sale_cy"], c["stor_cy"]))
        c["est_close_st"] = _r(_pct(est, c["stor_cy"])) if est is not None and c["stor_cy"] else None
        c["hit"] = bool(c["est_close_st"] is not None and avg_ and c["est_close_st"] >= avg_)
        c["demand"] = _r(est / (tgt / 100), 0) if est and tgt else None
        c["stor_cy"], c["sale_cy"] = _r(c["stor_cy"], 0), _r(c["sale_cy"], 0)
        for r in REGS:  # 지역별 수요 = 그 지역 판매(예상 마감) ÷ 그 지역 목표 판매율 — 라이프스타일 배분(alloc)에 쓴다
            g = (c.get("reg") or {}).get(r) or dict(n=0, stor=0, sale=0)
            pr = prog_of(r)
            e_ = g["sale"] if closed else (g["sale"] / pr if pr else None)
            tr = cat["regions"][r]["target_st"]
            g["demand"] = _r(e_ / (tr / 100), 0) if e_ and tr else 0
            g["st"] = _r(_pct(e_, g["stor"])) if e_ is not None and g["stor"] else None   # 그 지역 (예상 마감) 판매율
            g["stor"], g["sale"] = _r(g["stor"], 0), _r(g["sale"], 0)
            g["ord"], g["n_base"] = _r(g.get("ord") or 0, 0), g.get("n_base") or 0
            c.setdefault("reg", {})[r] = g
        if ready:
            c["ord_base"] = _r(c["ord_base"], 0)
            c["demand_kc"] = _r(sum(((c.get("reg") or {}).get(r) or {}).get("demand") or 0 for r in REGS), 0)
            k = (c.get("ord_kc") or 0) / c["demand_kc"] if c["demand_kc"] else None   # 한국+중국 발주 ÷ 한국+중국 수요
            c["ord_vs_demand"] = _r(k, 2)
            c["verdict"] = ("판매 이력 없는 라벨 조합" if not c["n_cy"] else ("RAW에서 뺀 라벨 조합" if not c["n_base"] else
                            ("수요보다 많이 실음" if k >= 1.2 else (("수요보다 덜 실음 — 늘릴 후보" if c["hit"] else "수요보다 덜 실음(판매율 평균 이하 라벨 조합)") if k <= 0.8 else "수요만큼 실음"))))
        else:
            c["ord_base"] = None
            c["verdict"] = ("판매 이력 없는 라벨 조합" if not c["n_cy"] else ("RAW에서 뺀 라벨 조합" if not c["n_base"] else
                            ("판매율 평균 이상 라벨 조합 — RAW 모델 수 확인" if c["hit"] else "판매율 평균 이하 라벨 조합")))
        out_cells.append(c)
    out_cells.sort(key=lambda c: (-(c["sale_cy"] or 0), -(c["ord_base"] or 0)))
    cat["cells"] = dict(rule=(f"수요 = {se.get('sales')} 판매" + ("" if closed else "(예상 마감)") + f" ÷ 지역 목표 판매율({se.get('ly')} 마감 — 한국 {cat['regions']['KOR']['target_st']}%·중국 {cat['regions']['CHN']['target_st']}%), 한국+중국 합 — {se.get('sales')}만큼 팔고 판매율을 {se.get('ly')} 마감 수준으로 둘 때 필요한 물량(큰 전략 물량과 같은 계산). "
                              + (f"{B} 발주(한국+중국) ÷ 수요: 1.2배 이상 '수요보다 많이 실음', 0.8배 이하 '덜 실음 — 늘릴 후보'" if ready else f"{B} RAW 발주 전이라 모델 수만 비교")
                              + f". 판매율 평균 이상 라벨 조합 = {se.get('sales')} 판매율이 아이템 평균({avg_}%) 이상"), avg_st=avg_, rows=out_cells)
    hits = {"cy": {"TTL": _hits(cy, "stor", "sale")}, "ly": {"TTL": _hits(ly, "cl_stor", "cl_sale")}}
    for reg in REGS:
        hits["cy"][reg] = _hits(cy, "stor", "sale", reg)
        hits["ly"][reg] = _hits(ly, "cl_stor", "cl_sale", reg)
    by_life = {}
    for x in lifes:
        v = x["value"]
        by_life[v] = {"cy": _hits([s for s in cy if life(s) == v], "stor", "sale"), "ly": _hits([s for s in ly if life(s) == v], "cl_stor", "cl_sale")}
    hits["lifestyle"] = by_life
    hits["rule"] = "적중 = 판매율이 그 지역·시즌 아이템 평균 이상. 물량 판정 = 적중 상품 입고 비중 ÷ 적중률(스타일 수 비중): 1.1배 이상이면 잘 팔린 상품에 물량을 더 실음, 0.9배 이하면 덜 실음. (적중 상품의 판매 비중은 정의상 항상 입고 비중보다 크므로 판정에 쓰지 않는다)"
    # R26: 모델 깊이 — 판매 시즌 지역 입고의 모델당 중앙값 ÷ 평균(1배 상한). 늘린 모델·새 칸(검증 안 된 모델)은 평균 대신 이 비율만큼만 싣는다
    def _dep(vals):
        vals = sorted(x for x in vals if x > 0)
        if not vals:
            return None
        n = len(vals)
        med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
        mean = sum(vals) / n
        return dict(n=n, mean=_r(mean, 0), median=_r(med, 0), ratio=_r(min(1.0, med / mean), 3))
    cat["depth"] = {reg: dict(all=_dep([_rs(s, reg, "stor") for s in cy]),
                              life={x["value"]: _dep([_rs(s, reg, "stor") for s in cy if life(s) == x["value"]]) for x in lifes})
                    for reg in REGS}
    if pack.get("meta", {}).get("acc"):
        acc_attach(pack, cat, lifes, cy, life)
    return dict(category=cat, lifestyles=lifes, hits=hits,
                formula=("예상 마감 판매 = 지금 판매 ÷ 진도(작년 같은 주 ÷ 작년 마감)" if not closed else f"시즌 마감 — {se.get('sales')} 실제 판매")
                + f" · 적정 입고(성장 0%) = 예상 마감 판매 ÷ 목표 판매율({se.get('ly')} 마감 판매율) · 다음 시즌 = × (1 + 시장 성장 가정)")


def alloc_cells(sc, models_to, reg_models, cells_to):
    """3-V ④ (R09-2): 칸 단위, 수요 기준 배분. 지역마다:
      k = 지역 물량(plan) ÷ 그 지역 모든 칸 수요 합(= 1 + 시장 성장 가정)
      이어 가는 칸(판매 시즌 모델 있음·권장 모델 > 0) = 칸 수요 × k            ← 모델 수와 무관(모델 수는 모델당 깊이만 바꾼다)
      빼는 칸(권장 0) = 0 → 그 수요는 '풀린 몫'
      새 칸(판매 이력 없음) = 같은 라이프스타일의 모델당 수요 × k × 권장 모델 수 (풀린 몫 안에서, 넘으면 비례로 줄임)
      풀린 몫이 남으면 이어 가는 칸에 수요 비례로 더한다 → 지역 합 = plan 그대로
    지역 모델 수가 0인 라이프스타일(regions.<r>.models_to = 0)은 그 지역 0."""
    cat, out = sc["category"], {}
    rows = (cat.get("cells") or {}).get("rows") or []
    CL = {(c["lifestyle"], c["fit"]): c for c in rows}
    for reg in ("KOR", "CHN"):
        R = cat["plan"][reg] or 0
        dem = lambda c: (((c or {}).get("reg") or {}).get(reg) or {}).get("demand") or 0
        nreg = lambda c: (((c or {}).get("reg") or {}).get(reg) or {}).get("n") or 0
        total = sum(dem(c) for c in rows)
        k = R / total if total else 0
        off = lambda v: (((reg_models or {}).get(v) or {}).get(reg) == 0) or not models_to.get(v)
        cont, new_ = {}, {}
        for ct in cells_to:
            v, fit, m = ct.get("lifestyle"), ct.get("fit"), ct.get("models_to") or 0
            if not m or off(v):
                continue
            c = CL.get((v, fit))
            if c and c.get("n_cy") and dem(c) > 0:
                cont[(v, fit)] = dem(c) * k
            else:
                ls = [x for x in rows if x["lifestyle"] == v]
                per = (sum(dem(x) for x in ls) / sum(nreg(x) for x in ls)) if sum(nreg(x) for x in ls) else (total / max(1, sum(nreg(x) for x in rows)))
                new_[(v, fit)] = per * k * m
        freed = R - sum(cont.values())
        want = sum(new_.values())
        if want > freed > 0:
            new_ = {key: val * freed / want for key, val in new_.items()}
        elif freed <= 0:
            new_ = {key: 0.0 for key in new_}
        left = freed - sum(new_.values())
        cs = sum(cont.values())
        if left > 0 and cs:
            cont = {key: val + left * val / cs for key, val in cont.items()}
        for (v, fit), val in list(cont.items()) + list(new_.items()):
            o = out.setdefault(v, {})
            o.setdefault("cells", {}).setdefault(fit, {})[reg] = _r(val, 0)
        for x in sc["lifestyles"]:
            o = out.setdefault(x["value"], {})
            o[reg] = _r(sum((cr.get(reg) or 0) for cr in (o.get("cells") or {}).values()), 0)
    T = sum((o.get("KOR") or 0) + (o.get("CHN") or 0) for o in out.values())
    for v, o in out.items():
        o["share_kc"] = _r(((o.get("KOR") or 0) + (o.get("CHN") or 0)) / T * 100) if T else None
    return out


def alloc_grow(sc, models_to, reg_models, cells_to):
    """3-W 판매 극대화 배분(R10, R12 보완). 지역(한국·중국)마다 칸(라이프스타일 × 핏)별로:
      배수 = 칸 판매율(진행 중이면 예상 마감, 100% 상한) ÷ 지역 평균 판매율
      출발 물량 = 기준 발주(S/S) — 판매율 평균 이상 라벨 조합은 판매 시즌 입고와 큰 쪽, 발주 전(F/W)이면 판매 시즌 입고
      ① 판매율 평균 이상 라벨 조합(배수 ≥ 1): 출발 × 배수 (모델을 줄여도 유지)        ② 판매율 평균 이하 라벨 조합: 출발 × 배수 × (모델을 줄이면 계획÷기준)
      ⑥ 표본 작음(지역 입고 1,000장 미만): 배수 없이 출발 × (모델을 줄이면 계획÷기준)
      늘린 모델(①②⑥): + 늘린 모델 수 × 라이프스타일 모델당 평균 출발 × min(1, 칸 배수)
      ③ 판매 이력 없는 라벨 조합(기준 발주 있음): 발주 × (줄이면 계획÷기준) + 늘린 모델 × 모델당 평균 × min(1, 라이프스타일 배수)
      ④ 새 라벨 조합·발주 전 판매 이력 없는 라벨 조합: 모델당 평균 × min(1, 라이프스타일 배수) × 모델 수     ⑤ 그 지역 이력 없음·모델 0: 0
      R26: 늘린 모델·③④의 '모델당 평균'은 × 깊이 비율(그 지역·라이프스타일 판매 시즌 모델당 입고 중앙값 ÷ 평균, 1배 상한, 모델 3개 미만이면 지역 전체),
      그 지역에 이력 없는 라이프스타일의 모델당 = 다른 지역 같은 라이프스타일 모델당 × (이 지역 ÷ 다른 지역 모델당 평균).
      동남아 등 = 기준 동남아 × (한국+중국 계획 ÷ 기준). 시장 성장은 곱하지 않는다(참고)."""
    B_, S_ = sc["category"].get("base") or "기준", sc["category"].get("sales") or "판매 시즌"
    cat, out = sc["category"], {}
    rows = (cat.get("cells") or {}).get("rows") or []
    CL = {(c["lifestyle"], c["fit"]): c for c in rows}
    ready = bool((cat.get("base_order") or {}).get("ready"))
    plan = {}
    for reg in ("KOR", "CHN"):
        R_ = cat["regions"][reg]
        avg = R_.get("st_cy") if cat.get("closed") else R_.get("est_close_st")
        G = lambda c: (((c or {}).get("reg") or {}).get(reg) or {})
        # 12/6(R30): 그 지역에 판매 이력 있는 칸이 하나뿐이면 지역 평균 = 그 칸이라 배수가 늘 1 → 비교 기준을 그 지역 전년 마감 판매율로
        sold_cells = [c for c in rows if (G(c).get("stor") or 0) > 0]
        if ONE_CELL_LY_RULE and len(sold_cells) == 1 and R_.get("ly_close_st"):
            avg = R_["ly_close_st"]
        off = lambda v: (((reg_models or {}).get(v) or {}).get(reg) == 0) or not models_to.get(v)
        base_of = lambda c: (G(c).get("ord") or 0) if ready else (G(c).get("stor") or 0)
        nb_of = lambda c: (G(c).get("n_base") or 0) if ready else (G(c).get("n") or 0)

        def lidx(v):   # 그 라이프스타일의 지역 판매율 ÷ 지역 평균, 1배 상한(판매 이력 없으면 1)
            ls = [x for x in rows if x["lifestyle"] == v and (G(x).get("stor") or 0) > 0 and G(x).get("st") is not None]
            S_s = sum(G(x)["stor"] for x in ls)
            if not S_s or not avg:
                return 1.0
            return min(1.0, min(100.0, sum(G(x)["st"] * G(x)["stor"] for x in ls) / S_s) / avg)

        def pm_of(r, v=None):   # 지역 r 의 모델당 출발 물량(라이프스타일 v, None 이면 지역 전체). 이력 없으면 None
            Gr = lambda c: (((c or {}).get("reg") or {}).get(r) or {})
            ls = [x for x in rows if v is None or x["lifestyle"] == v]
            a_ = sum(((Gr(x).get("ord") or 0) if ready else (Gr(x).get("stor") or 0)) for x in ls)
            b_ = sum(((Gr(x).get("n_base") or 0) if ready else (Gr(x).get("n") or 0)) for x in ls)
            return a_ / b_ if b_ else None

        def per_model(v):
            p = pm_of(reg, v)
            if p is not None:
                return p
            if NEW_DEPTH_RULE:   # R26: 이 지역에 이력 없는 라이프스타일 → 다른 지역 같은 라이프스타일 모델당 × (이 지역 ÷ 다른 지역 모델당 평균)
                o_ = "CHN" if reg == "KOR" else "KOR"
                po, pa, pb = pm_of(o_, v), pm_of(reg), pm_of(o_)
                if po and pa and pb:
                    return po * pa / pb
            return pm_of(reg) or 0

        def depth(v):   # R26: 검증 안 된 모델의 깊이 비율 = 모델당 중앙값 ÷ 평균(1배 상한)
            if not NEW_DEPTH_RULE:
                return 1.0
            D = ((sc["category"].get("depth") or {}).get(reg)) or {}
            d = (D.get("life") or {}).get(v)
            d = d if (d and d["n"] >= MIN_DEPTH_N) else D.get("all")
            return (d or {}).get("ratio") or 1.0

        def per_model_new(v):
            return per_model(v) * depth(v)
        for ct in cells_to:
            v, fit, m = ct.get("lifestyle"), ct.get("fit"), ct.get("models_to") or 0
            mr = (ct.get("regions") or {}).get(reg)   # 칸 × 지역 모델 수(있으면 그 지역 모델로 계산)
            if mr is not None:
                m = mr
            if not m or off(v):
                continue
            c = CL.get((v, fit))
            g = G(c)
            stor, st, o27 = g.get("stor") or 0, g.get("st"), (g.get("ord") or 0) if ready else 0
            calc = dict(st=st, avg=avg, ord27=_r(o27, 0) if ready else None, stor26=_r(stor, 0))
            if stor > 0 and st is not None and avg:
                idx = min(st, 100.0) / avg   # 예상 마감 판매율은 100%를 넘을 수 없다
                raw_idx = idx
                small = stor < MIN_STOR
                single = SINGLE_RULE and not small and (g.get("n") or 0) <= 1   # R18: 판매 시즌 모델 1개 칸 — 한 모델 성적은 칸 성적이 아니다 → 배수는 신호로만
                if small or single:   # 표본이 작으면(그 지역 입고 1,000장 미만)·모델 1개면 배수를 쓰지 않는다
                    idx = 1.0
                if single:   # 출발 물량은 기준 발주(있으면) — 한 모델 성적으로 판매 시즌 입고까지 끌어올리지 않는다
                    base, kind = (o27, f"{B_} 발주") if (ready and o27 > 0) else (stor, f"{S_} 입고")
                elif idx >= 1 and not (STRONG_START_RULE and ready and o27 > 0 and idx < STRONG_IDX):
                    base, kind = (max(o27, stor), (f"{B_} 발주" if o27 >= stor else f"{S_} 입고")) if ready else (stor, f"{S_} 입고")
                elif idx >= 1:   # R27: 평균을 조금 넘는 칸(1~1.10배)은 기준 발주에서 출발 — 판매 시즌 입고가 더 커도 끌어올리지 않는다
                    base, kind = o27, f"{B_} 발주"
                else:
                    base, kind = (o27, f"{B_} 발주") if (ready and o27 > 0) else (stor, f"{S_} 입고")
                # 판매율 평균 이상 라벨 조합에 모델을 더 넣으면 늘린 모델도 같은 깊이로 싣는다: × max(1, 28S 모델 ÷ 출발 물량의 모델 수)
                nref = ((g.get("n_base") if kind == f"{B_} 발주" else g.get("n")) or 0) if mr is not None else (((c.get("n_base") if kind == f"{B_} 발주" else c.get("n_cy")) or 0) if c else 0)
                # 모델 수 반영: 판매율 평균 이상 라벨 조합은 늘릴 때만(줄여도 물량 유지), 그 밖의 라벨 조합(평균 아래·표본 작음)은 줄인 만큼 줄인다
                # R12: 모델을 늘리면 늘린 모델은 같은 라이프스타일 평균 모델당 물량만(검증 안 된 신규에 잘 팔린 배수를 곱하지 않는다 — 재고 효율),
                #      모델을 줄이면(판매율 평균 이상 라벨 조합 제외) 줄인 비율만큼 줄인다
                pm_ = per_model_new(v)
                extra = max(0, m - nref) if nref else 0
                shrink = (m / nref) if (nref and m < nref and (small or single or idx < 1)) else 1.0
                dq = 1.0 if single else min(1.0, raw_idx)   # 늘린 모델: 라이프스타일 평균 깊이 × (칸 배수, 1배 상한) — 약한 칸의 신규는 그만큼 덜 싣는다(모델 1개 칸은 배수 없음)
                val = base * idx * shrink + extra * pm_ * dq
                mf = shrink if shrink < 1 else (1 + extra * pm_ * dq / (base * idx) if base * idx else 1.0)
                how = (("⑥ 표본 작음(입고 1,000장 미만) — 출발 물량" + (" + 늘린 모델 × 라이프스타일 모델당 평균" if extra else (" × 모델 줄임" if shrink < 1 else " 유지"))) if small else
                       (f"⑦ 판매 시즌 모델 1개 칸 — 배수 없이 출발 물량(판매율 배수 {raw_idx:.2f}는 신호로만)" + (" + 늘린 모델 × 라이프스타일 모델당 평균" if extra else (" × 모델 줄임" if shrink < 1 else " 유지"))) if single else
                       ("① 판매율 평균 이상 라벨 조합 — 출발 물량 × 배수" + (" + 늘린 모델 × 라이프스타일 모델당 평균" if extra else "") if idx >= 1 else
                        "② 판매율 평균 이하 라벨 조합 — 출발 물량 × 배수" + (" × 모델 줄임" if shrink < 1 else (" + 늘린 모델 × 라이프스타일 모델당 평균" if extra else ""))))
                calc.update(extra_models=extra or None, per_model=_r(pm_ * dq, 0) if extra else None, depth=_r(depth(v), 2) if (extra and depth(v) < 1) else None)
                calc.update(idx=None if (small or single) else _r(idx, 2), signal_idx=_r(raw_idx, 2) if single else None, base=_r(base, 0), base_kind=kind, models_factor=_r(mf, 2) if mf != 1 else None, nref=nref)
            elif o27 > 0:
                nb_ = g.get("n_base") or 0
                mf = min(1.0, m / nb_) if nb_ else 1.0   # 판매 이력 없는 라벨 조합: 모델을 줄이면 그만큼 줄이고, 늘리면 늘린 모델 × 라이프스타일 모델당 평균
                ex_ = max(0, m - nb_) if nb_ else 0
                val, how = o27 * mf + ex_ * (per_model_new(v) * lidx(v) if ex_ else 0), f"③ 판매 이력 없음 — {B_} 발주 유지" + (" × 모델 줄임" if mf < 1 else (" + 늘린 모델 × 라이프스타일 모델당 평균" if ex_ else ""))
                calc.update(idx=None, base=_r(o27, 0), base_kind=f"{B_} 발주", models_factor=_r(mf, 2) if mf < 1 else None, nref=nb_, depth=_r(depth(v), 2) if (ex_ and depth(v) < 1) else None)
            elif not c or (not c.get("n_cy") and not c.get("n_base")) or (not ready and not stor and (c.get("n_base") or 0) > 0):
                # 새 칸 — 또는 발주 전(F/W)이라 판매 이력 없는 RAW 칸: 같은 라이프스타일 모델당 출발 물량 × 모델 수
                pm = per_model_new(v) * lidx(v)   # 같은 라이프스타일 모델당 × 라이프스타일 배수(1배 상한)
                val, how = pm * m, (f"④ 새 라벨 조합 — 같은 라이프스타일 {B_} 모델당 발주 × 모델 수" if ready else "④ 판매 이력 없는 라벨 조합 — 같은 라이프스타일 판매 시즌 모델당 입고 × 모델 수")
                calc.update(idx=None, base=_r(pm, 0), base_kind=("모델당 발주" if ready else "모델당 입고"), models=m, depth=_r(depth(v), 2) if depth(v) < 1 else None)
            elif mr is not None and m:
                pm = per_model_new(v) * lidx(v)   # 다른 지역에만 이력이 있는 칸에 이 지역 모델을 명시 → 이 지역 판매 이력 없는 라벨 조합
                val, how = pm * m, "④ 이 지역 판매 이력 없는 라벨 조합 — 같은 라이프스타일 모델당 평균 × min(1, 라이프스타일 배수) × 모델 수"
                calc.update(idx=None, base=_r(pm, 0), base_kind="모델당 평균", models=m, depth=_r(depth(v), 2) if depth(v) < 1 else None)
            else:
                val, how = 0, "⑤ 이 지역 판매·발주 이력 없음 — 0 (지역 모델 수를 cells.regions 로 주면 새 칸으로 계산)"
                calc.update(idx=None, base=0, base_kind="–")
            tr = ((ct.get("trial") or {}).get(reg)) if isinstance(ct.get("trial"), dict) else None
            if tr and tr.get("sale") and tr.get("weeks") and tr.get("lead_weeks"):   # 12/14 사용자: 시험 모델은 작게 — 직전 같은 모델 그 지역 주당 판매 × 리드타임 주수까지만 이니셜, 팔리면 리오더
                cap = tr["sale"] / tr["weeks"] * tr["lead_weeks"] * (tr.get("models") or 1)
                if cap < val:
                    how += f" → 시험 상한: 직전 같은 모델 판매 {tr['sale']:,.0f}pcs ÷ {tr['weeks']}주 × 리드타임 {tr['lead_weeks']}주" + (f" × {tr['models']}개" if (tr.get('models') or 1) > 1 else "")
                    calc.update(trial_cap=_r(cap, 0), trial_from=tr.get("from"), before_trial=_r(val, 0))
                    val = cap
            calc.update(how=how, vol=_r(val, 0))
            o = out.setdefault(v, {})
            cc = o.setdefault("cells", {}).setdefault(fit, {})
            cc[reg] = _r(val, 0)
            cc.setdefault("calc", {})[reg] = calc
        for x in sc["lifestyles"]:
            o = out.setdefault(x["value"], {})
            o[reg] = _r(sum((cr.get(reg) or 0) for cr in (o.get("cells") or {}).values()), 0)
        plan[reg] = _r(sum(o.get(reg) or 0 for o in out.values()), 0)
    T = sum((o.get("KOR") or 0) + (o.get("CHN") or 0) for o in out.values())
    for v, o in out.items():
        o["share_kc"] = _r(((o.get("KOR") or 0) + (o.get("CHN") or 0)) / T * 100) if T else None
    bKC = (cat["regions"]["KOR"].get("vol_base") or 0) + (cat["regions"]["CHN"].get("vol_base") or 0)
    eB = (cat.get("etc") or {}).get("vol_base") or 0
    E_ = cat.get("etc") or {}
    e_st = E_.get("st_cy") if cat.get("closed") else (E_.get("est_close_st") or E_.get("st_cy"))
    e_ok = e_st is not None and E_.get("ly_close_st") is not None and e_st >= E_["ly_close_st"]
    kc_ratio = T / bKC if bKC else 0
    e_ratio = kc_ratio if (kc_ratio <= 1 or e_ok) else 1.0   # 동남아 판매율이 전년 마감보다 낮으면 늘리지 않는다
    plan["ETC"] = _r(eB * e_ratio, 0) if bKC else 0
    plan["etc_rule"] = f"동남아 등 = 동남아 기준 물량 × {'(한국+중국 권고 물량 ÷ 한국+중국 기준 물량)' if e_ratio == kc_ratio else '1(동남아 판매율 ' + str(e_st) + '%가 전년 마감 ' + str(E_.get('ly_close_st')) + '%보다 낮아 늘리지 않음)'}"
    plan["total"] = _r(plan["KOR"] + plan["CHN"] + plan["ETC"], 0)
    vb = {"KOR": cat["regions"]["KOR"].get("vol_base"), "CHN": cat["regions"]["CHN"].get("vol_base"), "ETC": eB, "total": cat.get("vol_base")}
    plan["vs_base_pct"] = {k: (_r((plan[k] / b - 1) * 100) if b else None) for k, b in vb.items()}
    plan["vs_stor_pct"] = _r((plan["total"] / cat["stor_cy"] - 1) * 100) if cat.get("stor_cy") else None
    plan["formula"] = (f"라벨 조합별: 판매율 배수 = 라벨 조합 {S_} 판매율 ÷ 지역 {S_} 평균 판매율. 판매율 평균 이상 라벨 조합은 max({B_} 발주, {S_} 입고) × 배수, "
                       f"판매율 평균 이하 라벨 조합은 {B_} 발주 × 배수, 판매 이력 없는 라벨 조합은 {B_} 발주(발주 전이면 모델당 입고 × 모델 수), 새 라벨 조합은 모델당 × 깊이 비율 × 모델 수, 늘린 모델은 모델당 × 깊이 비율(모델당 입고 중앙값 ÷ 평균, 1배 상한). "
                       "지역 = 라벨 조합 합, 동남아 등 = 동남아 기준 물량 × (한국+중국 권고 물량 ÷ 한국+중국 기준 물량). 시장 성장은 곱하지 않음(참고)")
    out["_plan"] = plan
    return out


def alloc(sc, models_to, reg_models=None, cells_to=None):
    """3-U: 라이프스타일 × 지역 물량. plan_top.cells 가 있으면 칸 단위 수요 기준(alloc_cells), 없으면 라이프스타일 단위:
    수요 비중 ∝ (그 라이프스타일·지역 적정 물량 vol_g0) × (권장 모델 수 ÷ 판매 시즌 모델 수). 판매 시즌 모델이 없으면 계산 불가(None)."""
    if cells_to and (sc.get("category") or {}).get("acc"):
        return alloc_acc(sc, models_to, reg_models, cells_to)
    if cells_to:
        return alloc_grow(sc, models_to, reg_models, cells_to)
    cat, out = sc["category"], {}
    for reg in ("KOR", "CHN"):
        R = cat["plan"][reg]
        w = {}
        for x in sc["lifestyles"]:
            v = x["value"]
            rm = ((reg_models or {}).get(v) or {}).get(reg)
            m, n0 = (rm, x["regions"][reg]["styles_cy"]) if rm is not None else (models_to.get(v, 0), x["styles_cy"])
            d = (x["regions"][reg] or {}).get("vol_g0")
            if not m:
                w[v] = 0.0
            elif not n0 or d is None:
                w[v] = None  # 그 지역 판매 이력 없음 → 계산 불가
            else:
                w[v] = d * m / n0
        tot = sum(z for z in w.values() if z)
        for v, z in w.items():
            o = out.setdefault(v, {})
            o[reg] = None if z is None else (_r(R * z / tot, 0) if tot else 0)
    T = sum((o.get("KOR") or 0) + (o.get("CHN") or 0) for o in out.values())
    for v, o in out.items():
        o["share_kc"] = _r(((o.get("KOR") or 0) + (o.get("CHN") or 0)) / T * 100) if T else None
    return out


def md_section(pack):
    sc = pack["internal"].get("scale")
    if not sc:
        return ""
    c = sc["category"]
    S, B, Y = c["sales"], c["base"], c["ly"]
    f = lambda v: "–" if v is None else (f"{v:,.0f}" if isinstance(v, (int, float)) and abs(v) >= 1000 else str(v))
    o = ["## 0. 큰 그림 — 카테고리·라이프스타일 규모 (규칙서 3-R·3-S, `internal.scale`)",
         f"- 계산식: {sc['formula']}",
         f"- 주지표(기획): 모델 {S} {c['styles_cy']}M → {B} {c['styles_base']}M · SKU(컬러) {S} {f(c['sku_cy'])} → {B} {f(c['sku_base'])}",
         f"- 보조(물량): 입고 {f(c['stor_cy'])} · 판매 {f(c['sale_cy'])} · 예상 마감 판매율 {c['est_close_st']}% · 목표 판매율({Y} 마감) {c['target_st']}% · 적정 입고(성장 0%) {f(c['vol_g0'])} = 지금 대비 {c['vol_g0_pct']}%",
         f"- **비교 기준(3-T)**: 모델·SKU = {c['compare']['models']} 대비 · 물량 = {c['compare']['volume']} 대비 ({f(c['vol_base'])}장; 한국 {f(c['regions']['KOR']['vol_base'])} · 중국 {f(c['regions']['CHN']['vol_base'])} · 동남아 등 {f(c['etc']['vol_base'])})" + (f" — {c['compare']['note']}" if c['compare']['note'] else "") + f" · {S} 판매는 보조 지표" + ((lambda o: f" · **발주 출처: {o['kind']}({o['sql']}), 기준주 {o['week']}** — PREP_PRDT_PLAN 발주({o['prep_totals']['kor'] + o['prep_totals']['chn'] + o['prep_totals']['sea']:,.0f}장)는 수기 자료라 쓰지 않는다")(pack['meta']['seasons']['order_src']) if pack['meta']['seasons'].get('order_src') else ""),
         f"- {S} 판매 비중(세 지역 합 100%): 한국 {c['regions']['KOR']['sale_share']}% · 중국 {c['regions']['CHN']['sale_share']}% · 동남아 등 {c['etc']['sale_share']}%",
         f"- **{pack['meta']['seasons'].get('plan')} 물량 = 3-W 판매 극대화 배분(계산식 — 그대로 쓴다)**: `python -X utf8 scripts/scale.py --alloc <STEM>` 이 plan_top.cells(칸별 기획 시즌 모델 수)로 칸·라이프스타일·지역·전체 물량을 낸다. "
         f"칸별 판매율 배수 = 칸 판매율 ÷ 지역 평균 판매율({'마감' if c['closed'] else '예상 마감, 같은 시점 비교'}) → 판매율 평균 이상 라벨 조합(1배 이상)은 출발 물량 × 배수, 판매율 평균 이하 라벨 조합은 × 배수(모델 줄이면 × 모델비), 판매 이력 없는 라벨 조합은 출발 물량 유지(발주 전이면 모델당 입고 × 모델 수), 새 라벨 조합은 모델당 × 모델 수, 늘린 모델·새 라벨 조합은 라이프스타일 모델당 평균 × 깊이 비율(그 지역 모델당 입고 중앙값 ÷ 평균, 1배 상한 — 검증 안 된 모델은 가운데 모델만큼만), 그 지역에 이력 없는 라이프스타일은 다른 지역 같은 라이프스타일 모델당 물량을 지역 평균 차이만큼 맞춰 쓴다. "
         f"출발 물량 = {c['compare']['volume']}(판매율 평균 이상 라벨 조합은 {S} 입고와 큰 쪽). 많이 실었다는 이유로 판매율 평균 이상 라벨 조합을 줄이지 않는다. 뺄 칸(모델 0)은 근거가 있을 때만",
         f"- 시장 성장(참고, 물량에 곱하지 않음): 한국 {('키워드별' if c['growth']['KOR']['pct'] is None else str(c['growth']['KOR']['pct']) + '%')} ({c['growth']['KOR']['src']}) · 중국 {c['growth']['CHN']['pct']}% ({c['growth']['CHN']['src']}: {c['growth']['CHN'].get('weeks')}) · 동남아 {c['growth']['ETC']['pct']}%",
         "\n### 칸별 판매율 지수 (3-W 입력) — 지역 평균 판매율: 한국 " + str(c['regions']['KOR']['st_cy'] if c['closed'] else c['regions']['KOR']['est_close_st']) + "% · 중국 " + str(c['regions']['CHN']['st_cy'] if c['closed'] else c['regions']['CHN']['est_close_st']) + "%",
         f"| 라이프스타일 × 핏 | 한국 {S} 입고 · {'판매율' if c['closed'] else '예상 마감 판매율'} · 배수 | 한국 {B} 모델·발주 | 중국 {S} 입고 · 판매율 · 배수 | 중국 {B} 모델·발주 |", "|---|---|---|---|---|",
         *[(lambda K, C_, aK, aC: f"| {x['lifestyle']} × {x['fit']} | {f(K.get('stor'))} · {K.get('st') if K.get('st') is not None else '–'}% · {round(K['st'] / aK, 2) if K.get('st') and aK else '–'} | {K.get('n_base') or 0} · {f(K.get('ord'))} | "
                                     f"{f(C_.get('stor'))} · {C_.get('st') if C_.get('st') is not None else '–'}% · {round(C_['st'] / aC, 2) if C_.get('st') and aC else '–'} | {C_.get('n_base') or 0} · {f(C_.get('ord'))} |")(
             (x.get('reg') or {}).get('KOR') or {}, (x.get('reg') or {}).get('CHN') or {},
             c['regions']['KOR']['st_cy'] if c['closed'] else c['regions']['KOR']['est_close_st'], c['regions']['CHN']['st_cy'] if c['closed'] else c['regions']['CHN']['est_close_st'])
           for x in c['cells']['rows']],
         "\n### 판매율 평균 이상 라벨 조합 점검 (3-V, `internal.scale.category.cells`) — " + c['cells']['rule'],
         "| 라이프스타일 × 핏 | 판매 시즌 모델 | 입고 | 판매율 | 잘 팔림 | 수요(장) | RAW 모델 | RAW 발주(한국+중국) | 발주÷수요 | 판정 |", "|---|---|---|---|---|---|---|---|---|---|",
         *[f"| {x['lifestyle']} × {x['fit']} | {x['n_cy']} | {f(x['stor_cy'])} | {x['st_cy']} | {'예' if x['hit'] else ''} | {f(x['demand'])} | {x['n_base']} | {f(x.get('ord_kc'))} | {x.get('ord_vs_demand')} | {x['verdict']} |" for x in c['cells']['rows']],
         "",
         "- 칸·라이프스타일·지역·전체 물량은 `python -X utf8 scripts/scale.py --alloc <STEM>` (analysis 의 plan_top.cells 로 계산) 결과를 그대로 쓴다. 위 '수요'는 참고(3-V 판정용)",
         "- 근거 경로: `internal.scale.category.<키>` · `internal.scale.category.regions.<KOR|CHN>.<키>` · `internal.scale.lifestyles.<값>.regions.<KOR|CHN>.<키>` · `internal.scale.hits.<cy|ly>.<TTL|KOR|CHN>.<키>`",
         "\n### 지역별 (한국·중국)", "| 지역 | 스타일 | 입고 비중 | 판매 비중 | 판매율 | 작년 마감 판매율 | 적정 입고(0%) 대비 지금 | 적중 스타일 TAG 중앙(전체 중앙) |", "|---|---|---|---|---|---|---|---|"]
    for reg, v in c["regions"].items():
        u = "원" if reg == "KOR" else "위안"
        o.append(f"| {reg} | {v['styles_cy']} | {v['stor_share']}% | {v['sale_share']}% | {v['st_cy']}% | {v['ly_close_st']}% | {v['vol_g0_pct']}% | {f(v['tag']['hit'])}{u} ({f(v['tag']['all'])}{u}) |")
    o += ["\n### 적중률 — 평균 이상 팔린 스타일 비율과 그 스타일에 실은 입고 비중", f"- {sc['hits']['rule']}",
          f"| 시즌 | 지역 | 스타일 | 적중 | 적중률 | 평균 판매율 | 적중 상품 입고 비중 | 적중 상품 판매 비중 |", "|---|---|---|---|---|---|---|---|"]
    for ses, lbl in (("cy", S), ("ly", f"{Y} 마감")):
        for reg in ("TTL", "KOR", "CHN"):
            h = sc["hits"][ses].get(reg)
            if h:
                o.append(f"| {lbl} | {reg} | {h['n']} | {h['hits']} | {h['hit_rate']}% | {h['avg_st']}% | {h['hit_stor_share']}% | {h['hit_sale_share']}% |")
    o += ["\n### 라이프스타일 — 기준(물량 vol_base = " + c['compare']['volume'] + ")", "| 라이프스타일 | 기준 물량 전체/한국/중국(장) | 기준 물량 비중 | 모델 한국/중국(기준) |", "|---|---|---|---|"]
    for x in sc["lifestyles"]:
        K, C = x["regions"]["KOR"], x["regions"]["CHN"]
        o.append(f"| {x['value']} | {f(x['vol_base'])}/{f(K['vol_base'])}/{f(C['vol_base'])} | {x['vol_base_share']}% | {K.get('models_base')}/{C.get('models_base')} |")
    o += ["", f"| 라이프스타일 | 모델 {S}→{B} | SKU {S}→{B} | 입고 비중 | 판매율 전체/한국/중국 | 작년 마감 전체/한국/중국 | 적정 입고(0%) 전체/한국/중국 | 적중 TAG 한국 · 중국 | 적중률 {S} · {Y} |",
          "|---|---|---|---|---|---|---|---|---|"]
    for x in sc["lifestyles"]:
        K, C = x["regions"]["KOR"], x["regions"]["CHN"]
        h = sc["hits"]["lifestyle"].get(x["value"]) or {}
        hc, hl = h.get("cy") or {}, h.get("ly") or {}
        o.append(f"| {x['value']} | {x['styles_cy']}→{x['styles_base']} | {f(x['sku_cy'])}→{f(x['sku_base'])} | {x['stor_share_cy']}% | {x['st_cy']}/{K['st_cy']}/{C['st_cy']}% | "
                 f"{x['ly_close_st']}/{K['ly_close_st']}/{C['ly_close_st']}% | {x['vol_g0_pct']}/{K['vol_g0_pct']}/{C['vol_g0_pct']}% | {f(K['tag']['hit'])}원 · {f(C['tag']['hit'])}위안 | "
                 f"{hc.get('hit_rate', '–')}% · {hl.get('hit_rate', '–')}% |")
    return "\n".join(o) + "\n"


def apply_label_fix(stem, pack):
    """R15: RAW 라벨 바로잡기 — plan/label_fix.json {STEM: [{part_cd, field, value, why}]}.
    예: 26S 판매 1위 베이직의 27S 후속이 RAW 핏 Regular 로 들어가 26S 칸(Comfortable)과 이어지지 않을 때.
    원래 RAW 값은 labels['_raw_<field>'] 에 남기고, pack.internal.label_fix 에 무엇을 왜 바꿨는지 적는다."""
    f = ROOT / "plan/label_fix.json"
    fixes = (json.loads(f.read_text(encoding="utf-8")).get(stem) if f.exists() else None) or []
    done = []
    st = pack["internal"]["styles"]
    for fx in fixes:
        for grp in ("ny_all", "cy_all", "ly_all"):
            for x in st.get(grp) or []:
                if x.get("part_cd") != fx["part_cd"]:
                    continue
                lb = x.setdefault("labels", {})
                rk = "_raw_" + fx["field"]
                if rk not in lb:
                    lb[rk] = lb.get(fx["field"])
                lb[fx["field"]] = fx["value"]
                done.append(dict(part_cd=fx["part_cd"], group=grp, field=fx["field"], raw=lb[rk], value=fx["value"], why=fx.get("why")))
    pack["internal"]["label_fix"] = done
    return done


def augment(stem):
    jf, mf = ROOT / f"packs/{stem}.json", ROOT / f"packs/{stem}.md"
    pack = json.loads(jf.read_text(encoding="utf-8"))
    lf = apply_label_fix(stem, pack)
    keep_v2 = (((pack["internal"].get("scale") or {}).get("category") or {}).get("acc_v2"))   # 12/7 ACC v2(acc_v2_attach.py) 결과는 다시 계산해도 남긴다
    pack["internal"]["scale"] = scale(pack)
    if keep_v2:
        pack["internal"]["scale"]["category"]["acc_v2"] = keep_v2
    jf.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    md = mf.read_text(encoding="utf-8")
    head = "## 0. 큰 그림"
    if head in md:
        a = md.index(head)
        b = md.find("\n## ", a + 5)
        md = md[:a] + (md[b + 1:] if b > 0 else "")
    b = md.find("\n## ")
    sec = md_section(pack)
    if lf:
        sec += "\n### RAW 라벨 바로잡기 (plan/label_fix.json, `internal.label_fix`)\n" + "\n".join(
            f"- {x['part_cd']}({x['group']}) {x['field']}: RAW {x['raw']} → {x['value']} — {x['why']}" for x in lf) + "\n"
    md = md[:b + 1] + sec + "\n" + md[b + 1:] if b > 0 else md + "\n" + sec
    mf.write_text(md, encoding="utf-8")
    c = pack["internal"]["scale"]["category"]
    print(f"[{stem}] M {c['styles_cy']}→{c['styles_base']} SKU {c['sku_cy']}→{c['sku_base']} · 적정 입고 {c['vol_g0_pct']}% · 한국 {c['regions']['KOR']['vol_g0_pct']}% 중국 {c['regions']['CHN']['vol_g0_pct']}%"
          f" · 적중률 {pack['internal']['scale']['hits']['cy']['TTL']['hit_rate']}% / 작년 {((pack['internal']['scale']['hits']['ly']['TTL']) or {}).get('hit_rate')}%")


def alloc_cli(stem):
    pack = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
    LS = (an.get("plan_top") or {}).get("lifestyles") or []
    mt = {x["value"]: x.get("models_to") or 0 for x in LS}
    rm = {x["value"]: {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}
    sc = pack["internal"]["scale"]
    ct = (an.get("plan_top") or {}).get("cells")
    out = alloc(sc, mt, rm, ct)
    if ct:
        P_ = out.get("_plan") or {}
        print(f"  (3-W 판매 극대화 배분: plan_top.cells 사용) {pack['meta']['seasons'].get('plan')} 물량 한국 {P_.get('KOR')} · 중국 {P_.get('CHN')} · 동남아 등 {P_.get('ETC')} · 전체 {P_.get('total')}장 — {sc['category']['compare']['volume']} 대비 {P_.get('vs_base_pct')} · {sc['category'].get('sales')} 입고 대비 전체 {P_.get('vs_stor_pct')}%")
    print(f"[{stem}] 라이프스타일 × 지역 물량(장) — 모델 수 {mt} · 지역 모델 수 {rm} (None 이면 전체 모델 수 비율)")
    for x in sc["lifestyles"]:
        o = out[x["value"]]
        for r in ("KOR", "CHN"):
            b = x["regions"][r]["vol_base"]
            p = None if o[r] is None or not b else round((o[r] / b - 1) * 100, 1)
            print(f"  {x['value']:10s} {r}: volume_to={o[r]} volume_pct={p} (기준 {b})")
        print(f"  {x['value']:10s} share_to(한국+중국 비중)={o['share_kc']} share_from={x['vol_base_share']}")
        for fit, cr in (o.get("cells") or {}).items():
            print(f"      칸 {x['value']} × {fit}: KOR={cr.get('KOR')} CHN={cr.get('CHN')}  계산 {cr.get('calc')}")
    return out


# ═══ R18 ACC: 이니셜 오더 기준 배분 ═══════════════════════════════════════
ACC_SPEED = (0.8, 1.25)   # 소진 속도 배수 하한·상한


def acc_attach(pack, cat, lifes, cy, life):
    """cache/acc_orders_<ALIAS>_<판매 시즌>.json(acc_orders.py) → 칸(라이프스타일 × 핏)·지역별 이니셜·리오더·창 판매·8주 판매.
    비교 기준 물량을 '판매 시즌 이니셜 오더'로 바꾼다(ACC는 이니셜 뒤 리오더로 채우므로 입고·누적 발주는 기준이 아니다)."""
    se = pack["meta"]["seasons"]
    alias = pack["meta"]["acc"].get("alias")
    f = ROOT / f"cache/acc_orders_{alias}_{se.get('sales')}.json"
    if not f.exists():   # 12/7: 캐시 없이 조용히 넘어가 비교 기준이 의류식(발주·입고)으로 남은 일이 있었다 → 크게 알린다
        print(f"!! ACC 이니셜 캐시 없음: {f.name} — 먼저 python -X utf8 scripts/acc_orders.py {alias} {se.get('sales')} {se.get('base') or ''} 를 돌린다. 비교 기준이 이니셜 오더가 아님", file=sys.stderr)
        return
    A = json.loads(f.read_text(encoding="utf-8"))
    st_ = pack["internal"]["styles"]
    # 26S 스타일 라벨, 다음 기획(RAW)에도 이어지는 스타일은 RAW 라벨로(RAW에서 라이프스타일을 바꾼 스타일이 다음 칸으로 이어지게)
    CAX = cell_axis(pack)
    lab = {s["part_cd"]: (life(s), (s.get("labels") or {}).get(CAX) or "TBA") for g in ("cy_all", "ny_all") for s in st_.get(g) or []}
    cy_set = {s["part_cd"] for s in cy}
    lab = {k: v for k, v in lab.items() if k in cy_set}
    # 12/6 ③ 이월: 입고가 그 시즌 발주(이니셜+리오더)보다 많으면 판매에 이월 재고 판매가 섞였다 → 판매 × (발주 ÷ 입고)만 그 시즌 몫으로 센다
    STOR = {s["part_cd"]: s.get("reg") or {} for s in cy}
    # 12/6 ① 다음 기획(27S) 칸별 실제 이니셜(모델당) — 새 라벨 조합·늘린 모델 상한
    N27 = {}
    for s in st_.get("ny_all") or []:
        k = (life(s), (s.get("labels") or {}).get(CAX) or "TBA")
        for r, f_ in (("KOR", "ord_kor"), ("CHN", "ord_chn")):
            if (s.get(f_) or 0) > 0:
                q = N27.setdefault(k, {}).setdefault(r, [0, 0]); q[0] += s[f_]; q[1] += 1
    cells, LS = {}, {}
    for x in A["parts"]:
        k = lab.get(x["part_cd"])
        if not k:
            continue
        c = cells.setdefault(k, {r: dict(init=0, re=0, sale=0, sale_raw=0, carry=0, w8=0, n=0, sales=[]) for r in ("KOR", "CHN", "ETC")})
        for r in ("KOR", "CHN", "ETC"):
            g = x["regions"][r]
            cv = g.get("curve") or []
            od = (g["init"] or 0) + (g["re"] or 0)
            sto = ((STOR.get(x["part_cd"]) or {}).get(r) or {}).get("stor") or 0
            fr = min(1.0, od / sto) if (sto and od and sto > od) else 1.0
            sl = g.get("sale") or 0
            c[r]["init"] += g["init"]; c[r]["re"] += g["re"]; c[r]["sale"] += sl * fr; c[r]["sale_raw"] += sl; c[r]["carry"] += sl * (1 - fr)
            c[r]["w8"] += (cv[7] if len(cv) > 7 else (cv[-1] if cv else 0)) * fr
            c[r]["n"] += 1 if (g["init"] or g["re"] or sl > 0) else 0
            if g["init"] or g["re"] or sl > 0:
                c[r]["sales"].append(_r(sl * fr, 0))
        for r in ("KOR", "CHN", "ETC"):
            L_ = LS.setdefault(k[0], {q: 0 for q in ("KOR", "CHN", "ETC")})
            L_[r] += x["regions"][r]["init"]
    T = A["total"]
    reg = {}
    for r in ("KOR", "CHN"):
        t = T[r]
        cv = t.get("curve") or []
        w8 = cv[7] if len(cv) > 7 else (cv[-1] if cv else 0)
        sa = sum(c[r]["sale"] for c in cells.values())                     # 이월 뺀 판매(칸 합)
        sr = sum(c[r]["sale_raw"] for c in cells.values())
        ca = sum(c[r]["carry"] for c in cells.values())
        ci = sum(c[r]["init"] for c in cells.values())
        w8a = sum(c[r]["w8"] for c in cells.values())
        cov_all = (ci / sa) if sa else None
        # 12/6 ② 커버율 상한: 판매율(이월 뺀 판매 ÷ 이니셜)이 지역 평균 이상인 칸들의 커버율 — 지역 평균보다 느린 칸은 이것까지만 곱한다
        avg_st = (sa / ci) if ci else None
        hit = [c[r] for c in cells.values() if c[r]["init"] and avg_st and c[r]["sale"] / c[r]["init"] >= avg_st]
        hs, hi = sum(h["sale"] for h in hit), sum(h["init"] for h in hit)
        reg[r] = dict(init=t["init"], re=t["re"], sale=t.get("sale") or 0, re_share=t["re_share"],
                      cover=_r(cov_all, 3) if cov_all else (_r(t["init"] / t["sale"], 3) if t.get("sale") else None),
                      cover_raw=_r(t["init"] / t["sale"], 3) if t.get("sale") else None,
                      cover_hit=_r(hi / hs, 3) if hs else None, st_avg=_r(avg_st * 100) if avg_st else None,
                      sale_adj=_r(sa, 0), carry_cut=_r(ca, 0), carry_pct=_r(ca / sr * 100) if sr else None,
                      w8_st=_r(w8a / ci * 100) if ci else (_r(w8 / t["init"] * 100) if t["init"] else None), sell=t.get("sell"))
    reg["ETC"] = dict(init=T["ETC"]["init"], re=T["ETC"]["re"], re_share=T["ETC"]["re_share"])
    P = A.get("plan") or {}
    cat["acc"] = dict(season=A["season"], window=A["window"], rule=A["rule"], regions=reg,
                      cells=[dict(lifestyle=k[0], fit=k[1], reg=v) for k, v in cells.items()],
                      next_init={f"{k[0]}|{k[1]}": {r: dict(total=_r(q[0], 0), n=q[1]) for r, q in v.items()} for k, v in N27.items()},
                      plan_init=dict(season=P.get("season"), asof=P.get("asof"), **(P.get("init") or {})) if P else None,
                      formula=(f"이니셜 권고(조합·지역) = {A['season']} 그 조합 판매(이월 재고에서 팔린 몫은 뺌) × 그 지역 {A['season']} '이니셜 ÷ 판매' 비율 × 소진 속도 배수. "
                               "판매율이 지역 평균보다 낮은 조합은 '이니셜 ÷ 판매' 비율을 덜 팔린 만큼 낮춘다(평균 이상 조합들의 비율 밑으로는 내리지 않음). "
                               f"소진 속도 배수 = 조합 첫 8주 소진율 ÷ 지역 첫 8주 소진율({ACC_SPEED[0]}~{ACC_SPEED[1]} 사이, {A['season']} 모델 1개 조합은 1로 고정). "
                               "모델을 m개로 줄이면 그 조합 판매 상위 m개 모델의 판매 몫만 남긴다. 늘린 모델·새 조합은 모델 수 × (같은 라이프스타일 모델당 권고의 가운데값과 그 조합 다음 시즌 실제 이니셜 모델당 중 작은 값). "
                               f"동남아 등 = {A['season']} 동남아 이니셜 × (한국+중국 권고 ÷ 한국+중국 {A['season']} 이니셜). 리오더는 판매 속도를 보고 시즌 중 낸다(권고에 넣지 않음)"))
    # 칸 표의 '기준 발주' 열 = 판매 시즌 이니셜(ACC 비교 기준과 같게). 27S 진행분은 plan_init 에만
    for row in (cat.get("cells") or {}).get("rows") or []:
        g = cells.get((row["lifestyle"], row["fit"]))
        for r in ("KOR", "CHN"):
            rg = row.setdefault("reg", {}).setdefault(r, {})
            rg["ord"] = _r(g[r]["init"], 0) if g else 0
            rg["n_base"] = g[r]["n"] if g else 0
        row["ord_kc"] = _r(sum(row["reg"][r]["ord"] for r in ("KOR", "CHN")), 0)
        row["ord_base"] = _r(row["ord_kc"] + (g["ETC"]["init"] if g else 0), 0)
    ib = {r: reg[r]["init"] for r in ("KOR", "CHN", "ETC")}
    cat["compare"] = dict(models=cat["compare"]["models"], volume=f"{A['season']} 이니셜 오더",
                          note=f"ACC는 수주회 이니셜 발주 뒤 리오더로 채운다 → 물량 비교 기준 = {A['season']} 이니셜 오더" +
                          (f" · {P.get('season')} 이니셜은 {P.get('asof')} 기준 진행 중(한국 {P['init']['KOR']:,.0f} · 중국 {P['init']['CHN']:,.0f} · 동남아 등 {P['init']['ETC']:,.0f}pcs)" if P else ""))
    cat["vol_base"] = _r(sum(ib.values()), 0)
    for r in ("KOR", "CHN"):
        cat["regions"][r]["vol_base"] = _r(ib[r], 0)
    cat["etc"]["vol_base"] = _r(ib["ETC"], 0)
    for x in lifes:
        L_ = LS.get(x["value"]) or {}
        x["vol_base"] = _r(sum(L_.values()), 0) if L_ else 0
        for r in ("KOR", "CHN"):
            x["regions"][r]["vol_base"] = _r(L_.get(r, 0), 0)
    kc = lambda x: (x["regions"]["KOR"]["vol_base"] or 0) + (x["regions"]["CHN"]["vol_base"] or 0)
    vb = sum(kc(x) for x in lifes)
    for x in lifes:
        x["vol_base_share"] = _r(kc(x) / vb * 100) if vb else None


def alloc_acc(sc, models_to, reg_models, cells_to):
    cat, out = sc["category"], {}
    A = cat["acc"]
    S_ = A["season"]
    CL = {(c["lifestyle"], c["fit"]): c["reg"] for c in A["cells"]}
    plan = {}
    for reg in ("KOR", "CHN"):
        R = A["regions"][reg]
        cov, avg8 = R.get("cover") or 0, (R.get("w8_st") or 0) / 100
        cov_hit, st_avg = R.get("cover_hit"), (R.get("st_avg") or 0) / 100
        off = lambda v: (((reg_models or {}).get(v) or {}).get(reg) == 0) or not models_to.get(v)
        NI = A.get("next_init") or {}

        def cov_of(g):                                   # ② 느린 칸은 커버율 상한
            # 느린 칸 = 커버율 × (칸 판매율 ÷ 지역 평균), 다만 평균 이상 칸들의 커버율(cover_hit)보다 낮추지 않는다 — 평균 바로 아래 칸이 갑자기 깎이지 않게(12/6)
            if not (g.get("init") and st_avg and cov_hit):
                return cov
            r_ = (g["sale"] or 0) / g["init"] / st_avg
            return cov if r_ >= 1 else max(min(cov, cov_hit), cov * r_)
        base_of = lambda g: (g["sale"] or 0) * cov_of(g)

        def _med(xs):
            xs = sorted(xs)
            n = len(xs)
            return (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2) if n else 0

        def per_model(v, fit=None):                      # ① 칸별 모델당 권고의 가운데값, 다음 시즌 그 칸 실제 이니셜 모델당이 더 작으면 그것
            ls = [g[reg] for (lv, _), g in CL.items() if lv == v and g[reg]["n"] and (g[reg]["sale"] or 0) > 0]
            if not ls:
                ls = [g[reg] for g in CL.values() if g[reg]["n"] and (g[reg]["sale"] or 0) > 0]
            md = _med([base_of(g) / g["n"] for g in ls])
            q = (NI.get(f"{v}|{fit}") or {}).get(reg) if fit is not None else None
            nx = (q["total"] / q["n"]) if (q and q.get("n")) else None
            return (min(md, nx) if nx else md), md, nx
        for ct in cells_to:
            v, fit, m = ct.get("lifestyle"), ct.get("fit"), ct.get("models_to") or 0
            mr = (ct.get("regions") or {}).get(reg)
            if mr is not None:
                m = mr
            if not m or off(v):
                continue
            g = (CL.get((v, fit)) or {}).get(reg) or dict(init=0, re=0, sale=0, w8=0, n=0)
            calc = dict(sale=_r(g["sale"], 0), init=_r(g["init"], 0), re=_r(g["re"], 0), cover=cov, n=g["n"])
            if g["n"] and g["sale"] > 0:
                raw = ((g["w8"] / g["init"]) / avg8) if (g["init"] and avg8) else 1.0
                single = g["n"] <= 1
                sp = 1.0 if single else min(ACC_SPEED[1], max(ACC_SPEED[0], raw))
                base = base_of(g)
                # 모델을 m개로 줄이면 그 칸에서 잘 팔린 상위 m개 모델의 판매 몫만 남긴다(12/6)
                ss = sorted(g.get("sales") or [], reverse=True)
                shrink = ((sum(ss[:m]) / sum(ss)) if sum(ss) else m / g["n"]) if m < g["n"] else 1.0
                extra = max(0, m - g["n"])
                pm, pmd, pnx = per_model(v, fit)
                val = base * sp * shrink + extra * pm * min(1.0, sp)
                how = ((f"⑦ 판매 시즌 모델 1개 칸 — {S_} 판매 × 이니셜 커버율(소진 속도 배수 {raw:.2f}는 신호로만)") if single else
                       (f"① 빠른 칸 — {S_} 판매 × 이니셜 커버율 × 소진 속도 배수" if sp >= 1 else f"② 느린 칸 — {S_} 판매 × 이니셜 커버율 × 소진 속도 배수")) + \
                      (" × 모델 줄임" if shrink < 1 else "") + (" + 늘린 모델 × 라이프스타일 모델당" if extra else "")
                calc.update(speed=_r(sp, 2), speed_raw=_r(raw, 2), base=_r(base, 0), extra_models=extra or None, models_factor=_r(shrink, 2) if shrink < 1 else None,
                            cover_used=_r(cov_of(g), 3), sale_raw=_r(g.get("sale_raw"), 0), carry=_r(g.get("carry"), 0) or None,
                            **(dict(per_model=_r(pm, 0), per_model_median=_r(pmd, 0), per_model_next=_r(pnx, 0) if pnx else None) if extra else {}))
            else:
                pm, pmd, pnx = per_model(v, fit)
                val, how = pm * m, "④ 새 라벨 조합 — 모델 수 × min(같은 라이프스타일 모델당 권고 가운데값, 그 칸 다음 시즌 실제 이니셜 모델당)"
                calc.update(base=_r(pm, 0), models=m, per_model_median=_r(pmd, 0), per_model_next=_r(pnx, 0) if pnx else None)
            tr = ((ct.get("trial") or {}).get(reg)) if isinstance(ct.get("trial"), dict) else None
            if tr and tr.get("sale") and tr.get("weeks") and tr.get("lead_weeks"):   # 12/14 사용자: 시험 모델은 작게 — 직전 같은 모델 그 지역 주당 판매 × 리드타임 주수까지만 이니셜, 팔리면 리오더
                cap = tr["sale"] / tr["weeks"] * tr["lead_weeks"] * (tr.get("models") or 1)
                if cap < val:
                    how += f" → 시험 상한: 직전 같은 모델 판매 {tr['sale']:,.0f}pcs ÷ {tr['weeks']}주 × 리드타임 {tr['lead_weeks']}주" + (f" × {tr['models']}개" if (tr.get('models') or 1) > 1 else "")
                    calc.update(trial_cap=_r(cap, 0), trial_from=tr.get("from"), before_trial=_r(val, 0))
                    val = cap
            calc.update(how=how, vol=_r(val, 0))
            o = out.setdefault(v, {})
            cc = o.setdefault("cells", {}).setdefault(fit, {})
            cc[reg] = _r(val, 0)
            cc.setdefault("calc", {})[reg] = calc
        for x in sc["lifestyles"]:
            o = out.setdefault(x["value"], {})
            o[reg] = _r(sum((cr.get(reg) or 0) for cr in (o.get("cells") or {}).values()), 0)
        plan[reg] = _r(sum(o.get(reg) or 0 for o in out.values()), 0)
    T = sum((o.get("KOR") or 0) + (o.get("CHN") or 0) for o in out.values())
    for v, o in out.items():
        o["share_kc"] = _r(((o.get("KOR") or 0) + (o.get("CHN") or 0)) / T * 100) if T else None
    bKC = (A["regions"]["KOR"]["init"] or 0) + (A["regions"]["CHN"]["init"] or 0)
    plan["ETC"] = _r(A["regions"]["ETC"]["init"] * (T / bKC), 0) if bKC else 0
    plan["etc_rule"] = f"동남아 등 = {S_} 동남아 이니셜 × (한국+중국 권고 ÷ 한국+중국 {S_} 이니셜)"
    plan["total"] = _r(plan["KOR"] + plan["CHN"] + plan["ETC"], 0)
    vb = {"KOR": cat["regions"]["KOR"].get("vol_base"), "CHN": cat["regions"]["CHN"].get("vol_base"), "ETC": cat["etc"].get("vol_base"), "total": cat.get("vol_base")}
    plan["vs_base_pct"] = {k: (_r((plan[k] / b - 1) * 100) if b else None) for k, b in vb.items()}
    PI = A.get("plan_init")
    if PI:
        pt = (PI.get("KOR") or 0) + (PI.get("CHN") or 0) + (PI.get("ETC") or 0)
        plan["vs_plan_init_pct"] = {"KOR": _r((plan["KOR"] / PI["KOR"] - 1) * 100) if PI.get("KOR") else None,
                                    "CHN": _r((plan["CHN"] / PI["CHN"] - 1) * 100) if PI.get("CHN") else None,
                                    "total": _r((plan["total"] / pt - 1) * 100) if pt else None, "season": PI.get("season"), "asof": PI.get("asof")}
    plan["vs_stor_pct"] = None
    plan["formula"] = A["formula"]
    out["_plan"] = plan
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--alloc":
        for s in a[1:]:
            alloc_cli(s)
    elif a and a[0] == "--alloc-v2":   # 12/7 ACC v2: 기간 판매 + 목표 기말 재고(scripts/acc_v2_attach.py). 기존 --alloc 출력은 그대로
        import acc_v2_attach as V2
        for s in [x for x in a[1:] if not x.startswith("--")]:
            jf = ROOT / f"packs/{s}.json"
            pk = json.loads(jf.read_text(encoding="utf-8"))
            if "acc_v2" not in pk["internal"]["scale"]["category"]:
                raise SystemExit(f"{s}: acc_v2 없음 — 먼저 python -X utf8 scripts/acc_v2_attach.py {s}")
            A = V2.alloc_v2(pk, s)
            V2.print_alloc(s, A)
            if "--save" in a:   # acc_v2.alloc 만 다시 쓴다(쓰기 직전에 다시 읽음)
                pk2 = json.loads(jf.read_text(encoding="utf-8"))
                pk2["internal"]["scale"]["category"]["acc_v2"]["alloc"] = A
                jf.write_text(json.dumps(pk2, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
                print(f"  → packs/{s}.json internal.scale.category.acc_v2.alloc")
    else:
        for s in a or ["DJ"]:
            augment(s)
