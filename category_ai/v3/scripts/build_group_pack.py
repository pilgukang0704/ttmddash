"""ACC 그룹 개요 페이지용 팩 — 그룹 안 하위 카테고리별 판매·입고·판매율·모델 수 · 다음 시즌 RAW 모델 수 · 이니셜/리오더 비중 · 시장 건수·증감.

사용:  python -X utf8 scripts/build_group_pack.py HEADWEAR            → packs/GRP_HEADWEAR.json
       python -X utf8 scripts/build_group_pack.py HEADWEAR --out-dir <폴더>
분류·페이지·축 = plan/acc_groups.json (12/6 2차). 판매 숫자는 acc_source 와 같은 창 방식(S/S 3/1~8/31 · F/W 9/1~2월 말,
판매 = 창 끝 주 누적 − 창 직전 주 누적). 이니셜/리오더 = cache/acc_orders_<짧은 이름>_<시즌>.json(없으면 acc_orders.run 으로 만든다).
상시 1모델(클래식 볼캡 CP66·CP77 = CBC)은 구성 비교에서 빼고 '상시 모델' 칸(물량·소진)으로 따로 둔다.
sub_summary() 는 build_pack 의 묶음 페이지 절(pack.acc.sections)도 같이 쓴다. Snowflake 는 SELECT 만.
"""
import argparse
import collections
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                   # v3
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import acc_source as AS  # noqa: E402
import fetch_season as FS  # noqa: E402
import labels as L  # noqa: E402

ALWAYS_ON = {"CBC"}                                  # 상시 모델(구성 분석 없음)
SEASON_SET = {"S/S": dict(sales="26S", ly="25S", base="27S"), "F/W": dict(sales="26F", ly="25F", base="27F")}


def pct(a, b):
    return round(a / b * 100, 1) if b else None


def _matrix(conn, sub, sales, ly):
    """지역별 품번 줄(acc_source.sql_part_matrix — 판매 시즌·비교 시즌 PREP 품번)."""
    mod = FS.cat_module()
    w = AS.ref_weeks(sales, ly)
    return {reg: [dict(zip(mod.PART_MATRIX_COLS, r)) for r in FS._run(conn, AS.sql_part_matrix(sub, sales, ly, reg, w, mod))]
            for reg in ("KOR", "CHN", "SEA")}, w


def _orders(sub, sales, run=True):
    f = ROOT / f"cache/acc_orders_{sub}_{sales}.json"
    if not f.exists() and run:
        import acc_orders
        acc_orders.run(sub, sales)
    if not f.exists():
        return None, "cache 없음"
    A = json.loads(f.read_text(encoding="utf-8"))
    out = {}
    for r in ("KOR", "CHN", "ETC"):
        t = A["total"][r]
        m = t.get("sell") or {}
        out[r] = dict(init=t["init"], re=t["re"], re_share=t["re_share"], sale=t.get("sale"),
                      sell={k: m.get(k) for k in ("w4", "w8", "w13", "last", "wk_50")} if m else None)
    i_ = sum(out[r]["init"] for r in out)
    re_ = sum(out[r]["re"] for r in out)
    out["TTL"] = dict(init=i_, re=re_, re_share=pct(re_, i_ + re_))
    return out, f"cache/{f.name}"


def _label_summary(conn, sub, sales_rows, base_rows, sales, base):
    """그룹 축별 채움률·상위 값(판매 시즌 PREP 품번 · 기준 구성 RAW). 0% 축은 'VLM 필요' 표시만."""
    import build_pack as BP                          # 축 정의·값 정리 함수(_acc_axis_fn) 재사용
    ex = AS.prep_extra(conn, sub, [sales, base])
    for r in sales_rows:
        r.update(ex.get((sales, r["part_cd"])) or {})
    for r in base_rows:
        r.update(ex.get((base, r["part_cd"])) or {})
    out = {}
    for a in BP.acc_axes_cfg(sub):
        if a["key"] == "PRICE_BAND":                 # 정가는 이 요약 줄에 없음(페이지 팩 axes 에 있음)
            continue
        if not a.get("col"):
            out[a["key"]] = dict(name=a["name"], status="VLM 필요 — PREP 칸 없음")
            continue
        fn = BP._acc_axis_fn(a)
        fill = lambda rows: pct(sum(1 for s in rows if fn(s, sub) != L.TBA), len(rows)) if rows else None
        fs, fb = fill(sales_rows), fill(base_rows)
        top = collections.Counter(fn(s, sub) for s in sales_rows + base_rows if fn(s, sub) != L.TBA).most_common(5)
        st = "ok" if (fs or fb) and (fb or not base_rows) else ("VLM 필요 — 판매·기준 구성 0%" if not fs and not fb else f"VLM 필요 — 기준 구성({base}) 0%")
        out[a["key"]] = dict(name=a["name"], fill_sales=fs, fill_base=fb, top=[[v, n] for v, n in top], status=st)
    return out


def _tmall(sub):
    cat = AS.TMALL_CAT.get(sub)
    p = ROOT.parent / "cache/china_weekly.json"
    if not cat:
        return dict(cat=None, why="티몰 ACC 표에 칸 없음")
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    row = lambda arr: next(({k: r.get(k) for k in ("s", "ly", "yoy", "share")} for r in (arr or []) if r.get("cat") == cat), None)
    return dict(cat=cat, source=(d.get("_meta") or {}).get("source"), period="26FW 월(MTH)·주(W) — F/W 시장만",
                market_month=row(d.get("ACC_ALL_CAT_M")), market_week=row(d.get("ACC_ALL_CAT_W")),
                mlb_month=row(d.get("ACC_MLB_CAT_M")), mlb_week=row(d.get("ACC_MLB_CAT_W")))


def sub_summary(conn, sub, sales, ly, base, ref_raw=None, why=None, run_orders=True):
    """한 하위 카테고리 · 한 판매 시즌 요약(plan/acc_groups.json section_schema 모양)."""
    sales, ly, base = FS.norm_season(sales), FS.norm_season(ly), FS.norm_season(base)
    M, w = _matrix(conn, sub, sales, ly)
    reg_tot = {}
    ly_tot = {}
    stor_by_part = collections.Counter()
    for reg, rows in M.items():
        cy = [r for r in rows if r["sesn"] == sales]
        lr = [r for r in rows if r["sesn"] == ly]
        f = lambda rows_, k: round(sum(float(r.get(k) or 0) for r in rows_))
        reg_tot[reg] = dict(stor=f(cy, "cy_stor_qty"), sale=f(cy, "cy_ac_sale_qty"))
        reg_tot[reg]["st"] = pct(reg_tot[reg]["sale"], reg_tot[reg]["stor"])
        ly_tot[reg] = dict(cl_stor=f(lr, "ly_cl_stor_qty"), cl_sale=f(lr, "ly_cl_ac_sale_qty"), sw_stor=f(lr, "ly_stor_qty"), sw_sale=f(lr, "ly_ac_sale_qty"))
        ly_tot[reg]["cl_st"] = pct(ly_tot[reg]["cl_sale"], ly_tot[reg]["cl_stor"])
        ly_tot[reg]["sw_st"] = pct(ly_tot[reg]["sw_sale"], ly_tot[reg]["sw_stor"])
        for r in cy:
            stor_by_part[r["part_cd"]] += float(r.get("cy_stor_qty") or 0)
    T = {k: sum(reg_tot[r][k] for r in reg_tot) for k in ("stor", "sale")}
    reg_tot["TTL"] = dict(**T, st=pct(T["sale"], T["stor"]))
    TL = {k: sum(ly_tot[r][k] for r in ly_tot) for k in ("cl_stor", "cl_sale", "sw_stor", "sw_sale")}
    ly_tot["TTL"] = dict(**TL, cl_st=pct(TL["cl_sale"], TL["cl_stor"]), sw_st=pct(TL["sw_sale"], TL["sw_stor"]))
    kor = M["KOR"]
    sales_rows = [dict(r) for r in kor if r["sesn"] == sales]
    base_rows = AS.fetch_acc_raw(conn, sub, base)
    models = dict(sales=len({r["part_cd"] for r in sales_rows}), sales_stocked=sum(1 for v in stor_by_part.values() if v > 0),
                  ly=len({r["part_cd"] for r in kor if r["sesn"] == ly}), base_raw=len(base_rows))
    if ref_raw:
        models["ref_raw"] = {FS.norm_season(ref_raw): len(AS.fetch_acc_raw(conn, sub, ref_raw))}
    orders, osrc = _orders(sub, sales, run_orders) if models["sales"] else (None, "판매 시즌 PREP 품번 0")
    c = AS.sub_cfg(sub)
    mk = c.get("market") or {}
    kind = "SS" if FS.parse_season(sales)[1] == "S" else "FW"
    out = dict(sub=sub, name_ko=c.get("name_ko"), group=c.get("group"), sales=sales, ly=ly, base=base, why=why,
               window=[d.isoformat() for d in AS.acc_window(sales)], sales_week=w["cy_end"].isoformat(), closed=w["closed"],
               sales_by_region=reg_tot, ly_by_region=ly_tot, models=models, orders=orders, orders_source=osrc,
               labels=_label_summary(conn, sub, sales_rows, base_rows, sales, base),
               market=dict(codes=AS.MKT_CODES.get(sub), musinsa=mk.get(f"musinsa_{kind}"), ig=mk.get(f"ig_{kind}"),
                           unit="[행, 상품] / [행, 게시물] — 12/6 준비 단계 값(acc_groups.json subs.*.market), 시즌 창 기준"),
               tmall=_tmall(sub) if kind == "FW" else dict(cat=AS.TMALL_CAT.get(sub), why="자료 없음 — 티몰 ACC 표는 26FW 시장뿐(S/S 에 가을·겨울 자료 금지)"),
               note=("판매 시즌 진행 중(" + w["cy_end"].isoformat() + " 주까지)") if not w["closed"] else "판매 시즌 마감")
    return out


def _market_trend(conn, sub):
    """시장 증감: 무신사 랭킹 상품 수 최근 4주 vs 그 전 4주 · 인스타 게시물 최근 8주 vs 그 전 8주 · 작년 같은 창."""
    codes = AS.MKT_CODES.get(sub) or []
    if not codes:
        return None
    ph = ",".join(["%s"] * len(codes))
    cur = conn.cursor()
    cur.execute(f"SELECT PERIOD_DATE::date, GOODS_NO FROM FNF.ORG_MLB_AX.MUSINSA_RANKING WHERE ITEM_CODE IN ({ph}) AND PERIOD_TYPE='weekly'", codes)
    mr = cur.fetchall()
    cur.execute(f"SELECT DISTINCT i.PUBLISHED_DATE::date, i.POST_ID FROM FNF.ORG_MLB_AX.IG_TREND_ITEM i WHERE i.ITEM_CODE IN ({ph}) AND i.IS_RELEASED", codes)
    ir = [(d, p) for d, p in cur.fetchall() if d]
    out = {}
    if mr:
        last = max(d for d, _ in mr)
        g = lambda a, b: len({x for d, x in mr if a < d <= b})
        r4, p4 = g(last - dt.timedelta(weeks=4), last), g(last - dt.timedelta(weeks=8), last - dt.timedelta(weeks=4))
        out["musinsa"] = dict(last_week=last.isoformat(), goods_recent4=r4, goods_prev4=p4, chg_pct=pct(r4 - p4, p4),
                              note="랭킹 표는 2026-08-06 부터라 작년 비교 없음")
    if ir:
        last = min(max(d for d, _ in ir), FS.last_sunday())
        g = lambda a, b: len({x for d, x in ir if a < d <= b})
        r8, p8 = g(last - dt.timedelta(weeks=8), last), g(last - dt.timedelta(weeks=16), last - dt.timedelta(weeks=8))
        yo = g(last - dt.timedelta(weeks=8) - dt.timedelta(days=364), last - dt.timedelta(days=364))
        out["instagram"] = dict(last_day=last.isoformat(), posts_recent8=r8, posts_prev8=p8, chg_pct=pct(r8 - p8, p8),
                                posts_recent8_ly=yo, yoy_pct=pct(r8 - yo, yo) if yo else None,
                                first_day=min(d for d, _ in ir).isoformat())
    return out


def build(group, out_dir=None):
    cfg = AS.groups_cfg()
    G = cfg["groups"][group]
    subs = G["subs"]
    import sf
    conn = sf.connect()
    rows, always = [], {}
    try:
        for sub in subs:
            if sub in ("BGX",):                      # 묶음 별칭(BKB+BPK) — 하위 카테고리 줄은 BKB·BPK 로 따로 센다
                continue
            print(f"[{group}] {sub}")
            per = {}
            for k, S in SEASON_SET.items():
                per[S["sales"]] = sub_summary(conn, sub, S["sales"], S["ly"], S["base"])
            pages = [p["stem"] for p in cfg["pages"] if p["item"] == sub]
            in_sections = [f"{p['stem']}#{s['key']}" for p in cfg["pages"] for s in p.get("sections") or [] if s["sub"] == sub]
            row = dict(sub=sub, name_ko=AS.sub_cfg(sub).get("name_ko"), pages=pages, sections=in_sections,
                       seasons={s: {k: v[k] for k in ("sales_by_region", "ly_by_region", "models", "orders", "labels", "market", "tmall", "note", "window", "sales_week", "closed")}
                                for s, v in per.items()},
                       raw_models={per["26S"]["base"]: per["26S"]["models"]["base_raw"], per["26F"]["base"]: per["26F"]["models"]["base_raw"]},
                       market_trend=_market_trend(conn, sub),
                       tmall=_tmall(sub))
            if sub in ALWAYS_ON:
                always[sub] = dict(name_ko=row["name_ko"], why="상시 1+1 모델(CP66·CP77) — 구성 분석 없음, 물량·소진만(계획 5절)",
                                   seasons={s: dict(stor=v["sales_by_region"], st_ttl=v["sales_by_region"]["TTL"]["st"],
                                                    models=v["models"], orders=v["orders"], ly=v["ly_by_region"]) for s, v in per.items()},
                                   raw_models=row["raw_models"], tmall=row["tmall"])
                continue
            rows.append(row)
    finally:
        conn.close()
    # 그룹 안 비중(상시 모델 제외): 입고·판매·모델·다음 시즌 RAW 모델
    share = {}
    for s in ("26S", "26F"):
        tot = lambda k: sum(r["seasons"][s]["sales_by_region"]["TTL"][k] for r in rows)
        tm = sum(r["seasons"][s]["models"]["sales_stocked"] for r in rows)
        base = SEASON_SET["S/S" if s.endswith("S") else "F/W"]["base"]
        tr = sum(r["raw_models"][base] for r in rows)
        share[s] = dict(stor=tot("stor"), sale=tot("sale"), st=pct(tot("sale"), tot("stor")), models_stocked=tm, base=base, raw_models=tr,
                        rows=[dict(sub=r["sub"], stor_pct=pct(r["seasons"][s]["sales_by_region"]["TTL"]["stor"], tot("stor")),
                                   sale_pct=pct(r["seasons"][s]["sales_by_region"]["TTL"]["sale"], tot("sale")),
                                   st=r["seasons"][s]["sales_by_region"]["TTL"]["st"],
                                   models_pct=pct(r["seasons"][s]["models"]["sales_stocked"], tm),
                                   raw_models_pct=pct(r["raw_models"][base], tr),
                                   re_share=((r["seasons"][s]["orders"] or {}).get("TTL") or {}).get("re_share"))
                              for r in rows])
    p = ROOT.parent / "cache/china_weekly.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    gk = AS.TMALL_GROUP_KEY.get(group)
    kpi = lambda K: ((d.get(K) or {}).get("all") or {}).get(gk.lower()) if gk else None
    kpim = lambda K: ((d.get(K) or {}).get("mlb") or {}).get(gk.lower()) if gk else None
    pack = dict(
        meta=dict(kind="group_overview", group=group, name_ko=G.get("name_ko"), built_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                  seasons=SEASON_SET, subs=[r["sub"] for r in rows], always_on=sorted(always),
                  overview_sections=G.get("overview_sections"), axes=[{k: a.get(k) for k in ("key", "name", "col")} for a in G.get("axes") or []],
                  rule=("판매 = 창 끝 주 누적 − 창 직전 주 누적(acc_source). 판매율 = 판매 ÷ 입고(창 안 가용). 26F 는 진행 중. "
                        "이니셜/리오더 = DW_ORD ORD_TYPE·SESN_RUNNING(acc_orders). 시장 건수 = acc_groups.json(12/6) · 증감 = 최근 4주/8주 대 그 전(무신사/인스타)."),
                  source="Snowflake SELECT(PREP_PRDT_PLAN · DB_SCS_W · DW_ORD · ORG_MLB_AX) + 중국 지사 주간 리포트(티몰 ACC 표)"),
        subs=rows,
        share=share,
        always_on=always,
        tmall_group=dict(source=(d.get("_meta") or {}).get("source"), key=gk, market_month=kpi("ACC_KPI_SUB_M"), market_week=kpi("ACC_KPI_SUB_W"),
                         mlb_month=kpim("ACC_KPI_SUB_M"), mlb_week=kpim("ACC_KPI_SUB_W"),
                         brands_month=(d.get(f"ACC_{gk}_BRAND_M") or [])[:15] if gk else [],
                         note="26FW 티몰. S/S 판단에는 쓰지 않는다"),
    )
    out = Path(out_dir) if out_dir else ROOT / "packs"
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"GRP_{group}.json"
    f.write_text(json.dumps(pack, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"[{group}] {f} 저장 — 하위 {len(rows)} · 상시 {sorted(always)}")
    return pack


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("group", nargs="?", default="HEADWEAR")
    ap.add_argument("--out-dir")
    a = ap.parse_args()
    build(a.group.upper(), a.out_dir)
