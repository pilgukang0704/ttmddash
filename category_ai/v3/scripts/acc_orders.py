"""R18 ACC 관점 — 이니셜 오더(수주회 첫 발주) 대비 판매 소진 속도·리오더 비중.

이니셜 오더 찾는 법(2026-12-03 Snowflake 확인):
  FNF.PRCS.DW_ORD 에 ORD_TYPE('이니셜 오더' / '리오더')과 SESN_RUNNING(운영 시즌)이 있다.
  → 시즌 X 이니셜 = ORD_TYPE='이니셜 오더' AND SESN_RUNNING=X, 리오더 = ORD_TYPE='리오더' AND SESN_RUNNING=X.
  수량은 DW_ORD_SCS.QTY 합(DW_ORD.ORD_QTY 는 SCS 행마다 반복돼 부풀려짐). 결재 상태 APV_STAT_PR IN ('C','P').
  지역 = PO_CNTRY: 'A' 한국 · '5' 중국 · '8','Z' 동남아 등 (real_orders.py 와 같은 구분).
  ACC 스타일 SESN 은 24N·25N·26N(연중)이라 시즌은 운영 시즌으로만 가른다 — 이월 스타일의 이전 시즌 발주가 섞이지 않는다.
소진 속도 = 판매 창(S/S 3/1~8/31, F/W 9/1~2월 말) 안 누적 판매 ÷ 이니셜 오더, 주차별.
사용: python -X utf8 scripts/acc_orders.py UBC 26S [27S]  → cache/acc_orders_UBC_26S.json
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import acc_source as AS  # noqa: E402
import fetch_season as FS  # noqa: E402

REG = {"A": "KOR", "5": "CHN", "8": "ETC", "Z": "ETC"}


def parts_of(cur, alias, sesn):
    cur.execute(f"SELECT DISTINCT p.PART_CD FROM FNF.DASHFF.PREP_PRDT_PLAN p WHERE {AS._prep_where(alias, [sesn])}")
    return [r[0] for r in cur.fetchall()]


def orders(cur, parts, sesn):
    if not parts:                                    # 그 시즌 PREP 품번이 없는 카테고리(예: 26F 청키) — 빈 IN () SQL 오류 방지
        return {}
    ph = ",".join(["%s"] * len(parts))
    cur.execute(f"""SELECT a.PART_CD, a.PO_CNTRY, a.ORD_TYPE, SUM(c.QTY), MIN(COALESCE(a.APV_DT, a.PO_SEND_DT)), MAX(COALESCE(a.APV_DT, a.PO_SEND_DT))
        FROM FNF.PRCS.DW_ORD a JOIN FNF.PRCS.DW_ORD_SCS c ON a.PRDT_CD = c.PRDT_CD AND a.PO_NO = c.PO_NO
        WHERE a.BRD_CD = 'M' AND a.APV_STAT_PR IN ('C','P') AND a.PO_CUST_CNTRY != 'M' AND a.SESN_RUNNING = %s AND a.PART_CD IN ({ph})
        GROUP BY 1, 2, 3""", (sesn, *parts))
    out = {}
    for p, cn, ot, q, d0, d1 in cur.fetchall():
        r = REG.get(cn)
        if not r:
            continue
        k = "init" if "이니셜" in (ot or "") else "re"
        o = out.setdefault(p, {}).setdefault(r, dict(init=0, re=0, init_first=None, init_last=None))
        o[k] += float(q or 0)
        if k == "init":
            o["init_first"] = min(filter(None, [o["init_first"], d0 and d0.isoformat()])) if d0 else o["init_first"]
            o["init_last"] = max(filter(None, [o["init_last"], d1 and d1.isoformat()])) if d1 else o["init_last"]
    return out


def weekly_sales(cur, parts, sesn, mod):
    """창 안 주차별 누적 판매(한국·중국) = 그 주 누적 − 창 직전 주 누적."""
    w0, w1 = AS.acc_window(sesn)
    today = dt.date.today()
    cur.execute("SELECT DISTINCT end_dt FROM FNF.PRCS.DB_SCS_W WHERE brd_cd='M' AND end_dt BETWEEN %s AND %s ORDER BY 1",
                ((w0 - dt.timedelta(days=7)).isoformat(), min(w1, today).isoformat()))
    ends = [r[0] for r in cur.fetchall()]
    if not ends or not parts:
        return [], {}
    pre, wks = ends[0], ends[1:]
    kor = "a.ac_sale_nml_qty_cns + a.ac_sale_ret_qty_cns"
    chn = mod._part_matrix_to_chn(kor)
    ph = ",".join(["%s"] * len(parts))
    cur.execute(f"""SELECT a.part_cd, a.end_dt, SUM({kor}), SUM({chn}) FROM FNF.PRCS.DB_SCS_W a
        WHERE a.brd_cd='M' AND a.part_cd IN ({ph}) AND a.end_dt BETWEEN %s AND %s GROUP BY 1, 2""",
                (*parts, pre.isoformat(), wks[-1].isoformat() if wks else pre.isoformat()))
    raw = {}
    for p, e, k, c in cur.fetchall():
        raw.setdefault(p, {})[e] = (float(k or 0), float(c or 0))
    out = {}
    for p, d in raw.items():
        b = d.get(pre, (0.0, 0.0))
        out[p] = {"KOR": [round(d.get(e, b)[0] - b[0]) for e in wks], "CHN": [round(d.get(e, b)[1] - b[1]) for e in wks]}
    return [e.isoformat() for e in wks], out


def metrics(init, curve):
    """이니셜 대비 소진: 4·8·13주·마지막 주 소진율, 50%·100% 도달 주."""
    if not init:
        return None
    r = [round(v / init * 100, 1) for v in curve]
    at = lambda n: r[n - 1] if len(r) >= n else None
    first = lambda t: next((i + 1 for i, v in enumerate(r) if v >= t), None)
    return dict(w4=at(4), w8=at(8), w13=at(13), last=r[-1] if r else None, weeks=len(r), wk_50=first(50), wk_100=first(100))


def run(alias, sales, plan=None):
    import sf
    conn = sf.connect()
    cur = conn.cursor()
    mod = FS.cat_module()
    ps = parts_of(cur, alias, sales)
    od = orders(cur, ps, sales)
    wks, ws = weekly_sales(cur, ps, sales, mod)
    rows = []
    for p in ps:
        o = od.get(p, {})
        row = dict(part_cd=p, regions={})
        for r in ("KOR", "CHN", "ETC"):
            x = o.get(r) or dict(init=0, re=0)
            cv = (ws.get(p) or {}).get(r) or []
            row["regions"][r] = dict(init=round(x["init"]), re=round(x["re"]), re_share=round(x["re"] / (x["init"] + x["re"]) * 100, 1) if (x["init"] + x["re"]) else None,
                                     init_first=x.get("init_first"), sale=cv[-1] if cv else None, sell=metrics(x["init"], cv) if r != "ETC" else None, curve=cv or None)
        rows.append(row)
    tot = {}
    for r in ("KOR", "CHN", "ETC"):
        i_ = sum(x["regions"][r]["init"] for x in rows)
        re_ = sum(x["regions"][r]["re"] for x in rows)
        cv = [sum(((ws.get(x["part_cd"]) or {}).get(r) or [0] * len(wks))[k] for x in rows) for k in range(len(wks))] if r != "ETC" else []
        tot[r] = dict(init=i_, re=re_, re_share=round(re_ / (i_ + re_) * 100, 1) if (i_ + re_) else None, sale=cv[-1] if cv else None,
                      sell=metrics(i_, cv) if cv else None, curve=cv or None)
    res = dict(alias=alias, season=sales, window=[d.isoformat() for d in AS.acc_window(sales)], weeks=wks, total=tot, parts=rows,
               rule="이니셜 = DW_ORD ORD_TYPE '이니셜 오더' · SESN_RUNNING 시즌, 리오더 = '리오더'. 수량 DW_ORD_SCS.QTY. 소진율 = 판매 창 안 누적 판매 ÷ 이니셜 오더(한국·중국).")
    if plan:
        pp = parts_of(cur, alias, plan)
        po = orders(cur, pp, plan)
        res["plan"] = dict(season=plan, asof=dt.date.today().isoformat(), parts=len(pp),
                           init={r: round(sum((po.get(p, {}).get(r) or {}).get("init", 0) for p in pp)) for r in ("KOR", "CHN", "ETC")},
                           re={r: round(sum((po.get(p, {}).get(r) or {}).get("re", 0) for p in pp)) for r in ("KOR", "CHN", "ETC")},
                           by_part={p: {r: round((po.get(p, {}).get(r) or {}).get("init", 0)) for r in ("KOR", "CHN", "ETC")} for p in pp})
    f = ROOT / f"cache/acc_orders_{alias}_{sales}.json"
    f.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    T = tot
    print(f"[{alias} {sales}] 스타일 {len(ps)} · 주 {len(wks)} · 이니셜 한국 {T['KOR']['init']:,.0f} 중국 {T['CHN']['init']:,.0f} 기타 {T['ETC']['init']:,.0f} · "
          f"리오더 비중 한국 {T['KOR']['re_share']}% 중국 {T['CHN']['re_share']}% · 소진 한국 {T['KOR']['sell']} 중국 {T['CHN']['sell']} → {f.name}")
    if plan:
        print(f"  {plan} 이니셜(지금까지) {res['plan']['init']} · 리오더 {res['plan']['re']}")
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[0], a[1], a[2] if len(a) > 2 else None)
