"""27S 발주를 모델 × 컬러로 뽑는다(SELECT 만). real_orders.py 의 의류 발주 식과 같다.
  한국 = DB_SCS_W 기준 주 누적 ac_ord_qty_kor − ac_ord_qty_kor_mkt(면세 제외)
  중국 = DW_ORD + DW_ORD_SCS, po_cntry '5'(승인 C·P, po_cust_cntry != 'M')
  컬러 = DB_PRDT_COLOR_MAP color_cd_aft, 계열 = labels.color_family, 이름 = PREP_COLOR_GROUP_MAP
출력: research/ne/color27_<ITEM>.json  {part_cd: [{color_cd, name, family, kor, chn}]}
  python scripts/ne_color27.py TS 27S
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
sys.path.insert(0, str(ROOT / "scripts"))
import sf  # noqa: E402
import real_orders as RO  # noqa: E402
from labels import color_family  # noqa: E402


def _acc_rows(item, sesn):
    """12/22 ACC: 품번 시즌이 연중(N)이라 DB_PRDT 시즌·아이템으로 고르지 않는다.
    새 판 팩의 기준 구성 품번 × 운영 시즌(SESN_RUNNING = 기준 구성 시즌) 발주, 한국 po_cntry 'A' · 중국 '5'(acc_orders 와 같은 기준). 의류는 이 함수를 쓰지 않는다."""
    import os
    import ne_season as NS
    sn = NS.get(f"{item}_28S" if sesn.endswith("S") else item)
    pf = Path(os.environ.get("NE_PACKS") or ROOT / "new/r79/override/packs") / f"{sn.stem}.json"
    parts = [s["part_cd"] for s in json.loads(pf.read_text(encoding="utf-8"))["internal"]["styles"]["ny_all"]]
    conn = sf.connect()
    try:
        cur = conn.cursor()
        res = {}
        for key, cn in (("kor", "A"), ("chn", "5")):
            res[key] = []
            if parts:
                cur.execute(f"""SELECT b.part_cd, COALESCE(cm.color_cd_aft, c.color_cd), SUM(c.qty)
                    FROM FNF.PRCS.DW_ORD a JOIN FNF.PRCS.DW_ORD_SCS c ON a.prdt_cd=c.prdt_cd AND a.po_no=c.po_no
                    JOIN FNF.PRCS.DB_PRDT b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
                    LEFT JOIN FNF.PRCS.DB_PRDT_COLOR_MAP cm ON cm.style_cd = b.style_cd AND cm.color_cd = c.color_cd
                    WHERE a.brd_cd='M' AND a.apv_stat_pr IN ('C','P') AND a.po_cust_cntry != 'M' AND a.sesn_running=%s AND a.po_cntry=%s
                      AND b.part_cd IN ({",".join(["%s"] * len(parts))}) GROUP BY 1, 2""", (sesn, cn, *parts))
                res[key] = cur.fetchall()
        cur.execute("SELECT origin_color_cd, MAX(color_nm_en) FROM FNF.PRCS.PREP_COLOR_GROUP_MAP GROUP BY 1")
        names = dict(cur.fetchall())
    finally:
        conn.close()
    return res["kor"], res["chn"], names


def _is_acc(item):
    import ne_season as NS
    return NS._acc_page(item) is not None


def main(item, sesn):
    wk = RO.ord_week().isoformat()
    codes = {"SWT": ("KC", "KP")}.get(item, (item,))   # 12/21 스웨터 = KC+KP
    inn = ",".join(["%s"] * len(codes))
    if _is_acc(item):
        kor, chn, names = _acc_rows(item, sesn)
        return _write(item, sesn, wk, kor, chn, names)
    conn = sf.connect()
    try:
        cur = conn.cursor()
        cur.execute(f"""SELECT a.part_cd, COALESCE(cm.color_cd_aft, a.color_cd), SUM(a.ac_ord_qty_kor) - SUM(COALESCE(a.ac_ord_qty_kor_mkt, 0))
            FROM FNF.PRCS.DB_SCS_W a JOIN FNF.PRCS.DB_PRDT b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
            LEFT JOIN FNF.PRCS.DB_PRDT_COLOR_MAP cm ON cm.style_cd = b.style_cd AND cm.color_cd = a.color_cd
            WHERE a.brd_cd='M' AND b.sesn=%s AND b.item IN ({inn}) AND a.end_dt = DATE(%s) GROUP BY 1, 2""", (sesn, *codes, wk))
        kor = cur.fetchall()
        cur.execute(f"""SELECT b.part_cd, COALESCE(cm.color_cd_aft, c.color_cd), SUM(CASE WHEN a.po_cntry='5' THEN c.qty END)
            FROM FNF.PRCS.DW_ORD a JOIN FNF.PRCS.DW_ORD_SCS c ON a.prdt_cd=c.prdt_cd AND a.po_no=c.po_no
            JOIN FNF.PRCS.DB_PRDT b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
            LEFT JOIN FNF.PRCS.DB_PRDT_COLOR_MAP cm ON cm.style_cd = b.style_cd AND cm.color_cd = c.color_cd
            WHERE a.brd_cd='M' AND a.apv_stat_pr IN ('C','P') AND a.po_cust_cntry != 'M' AND b.sesn=%s AND b.item IN ({inn}) GROUP BY 1, 2""", (sesn, *codes))
        chn = cur.fetchall()
        cur.execute("SELECT origin_color_cd, MAX(color_nm_en) FROM FNF.PRCS.PREP_COLOR_GROUP_MAP GROUP BY 1")
        names = dict(cur.fetchall())
    finally:
        conn.close()
    return _write(item, sesn, wk, kor, chn, names)


def _write(item, sesn, wk, kor, chn, names):
    out = {}
    for rows, key in ((kor, "kor"), (chn, "chn")):
        for p, c, q in rows:
            if not q:
                continue
            lst = out.setdefault(p, [])
            e = next((x for x in lst if x["color_cd"] == c), None)
            if not e:
                e = dict(color_cd=c, name=names.get(str(c)[2:5]) or names.get(c) or c, family=color_family(c), kor=0.0, chn=0.0)
                lst.append(e)
            e[key] += float(q)
    od = ROOT / "research/ne"
    od.mkdir(parents=True, exist_ok=True)
    # 12/21 A2: FW(27F)는 28S(27S) 파일과 겹치지 않게 color27_<ITEM>_27F.json
    (od / (f"color27_{item}_{sesn}.json" if sesn.endswith("F") else f"color27_{item}.json")).write_text(json.dumps(dict(week=wk, sesn=sesn, item=item, parts=out), ensure_ascii=False, indent=1), encoding="utf-8")
    tk = sum(e["kor"] for l in out.values() for e in l)
    tc = sum(e["chn"] for l in out.values() for e in l)
    print(f"{item} {sesn} 품번 {len(out)} · 컬러 {sum(len(l) for l in out.values())} · 한국 {tk:,.0f} · 중국 {tc:,.0f} (기준 주 {wk})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
