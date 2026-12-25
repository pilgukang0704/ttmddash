"""R108(12/25) 시장 판매 근거 — 무신사·티몰 순위 상품을 MLB 기획표 칼럼값으로 본 비중.
입력  FNF.ORG_MLB_AX.V_TMALL_PRODUCT_MLB_LABEL × TMALL_RANKING(판매 수량) · V_MUSINSA_PRODUCT_MLB_LABEL × MUSINSA_RANKING(순위 점수)
      자료 묶음 internal.label_cuts(MLB 같은 칼럼의 판매율·모델 비중)
출력  research/ne/mktlabel/<STEM>.json  — 핵심 인사이트의 "시장 판매" 줄이 읽는다(ne_insight 의 mk 값)
규칙  티몰: 월간 TOP20, MLB 상품 제외, 같은 달·같은 상품 한 번, 비중 = 판매 수량 합 기준. 값이 옮겨진(mapped) 상품만 분모.
      무신사: 주간 순위, 같은 주·같은 상품은 가장 좋은 순위 한 번, 점수 = 21 − 순위, 비중 = 점수 합 기준.
      S/S(…_28S) = 그 표에 있는 여름 달(7~8월), F/W = 9월 이후. 기간은 결과에 적는다.
사용  python -X utf8 scripts/ne_mkt_label.py TS_28S FD UBC_28S
"""
import collections, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import sf  # noqa: E402

# 페이지 품목 → 티몰·무신사 표의 품목 코드(여러 개면 합쳐서 본다). 없는 품목은 빈 목록 → 그 출처는 비워 둔다.
TMALL_CODES = {"UBC": ["Headwear:BALLCAP"], "SBC": ["Headwear:BALLCAP"], "BNE": ["Headwear:BEANIE"], "HAT": ["Headwear:HAT"],
               "BGX": ["Bag:BUCKET BAG", "Bag:BACKPACK"], "CRB": ["Bag:CROSS BAG"], "HOB": ["Bag:HOBO BAG"], "TOB": ["Bag:TOTE BAG"],
               "CHK": ["Shoes:CHUNKY"], "LNR": ["Shoes:LINER"], "RUN": ["Shoes:RUNNER", "Shoes:OUTDOOR"], "SMS": ["Shoes:SUMMER SHOES"],
               "SNK": ["Shoes:SNEAKERS"], "ETC": ["Acc_etc:ALL"], "SWT": ["KP", "KC"], "POU": [], "SOX": [], "DR": [], "DS": []}
MUSINSA_CODES = {"SWT": ["KP", "KC"]}


def pack(stem):
    for base in ([ROOT / "packs"] if stem == "TS_28S" else []) + [ROOT / "new/r79/override/packs", ROOT / "packs"]:
        p = base / f"{stem}.json"
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise SystemExit(f"{stem}: 자료 묶음 없음")


def shares(rows):
    """rows = [(칼럼, 값, 상품, 무게)] → {칼럼: {total, goods, values:[{value, pct, goods}]}}"""
    w, g = collections.defaultdict(lambda: collections.Counter()), collections.defaultdict(lambda: collections.defaultdict(set))
    for col, val, pid, wt in rows:
        for v in ([x.strip() for x in val.split(",")] if col == "FUNCTION" else [val]):
            w[col][v] += float(wt or 0); g[col][v].add(pid)
    out = {}
    for col in w:
        allg = set().union(*g[col].values())
        tot = sum(w[col].values()) if col != "FUNCTION" else None
        vals = []
        for v, x in w[col].most_common():
            vals.append({"value": v, "pct": round(100 * x / tot, 1) if tot else None, "goods": len(g[col][v]),
                         "goods_pct": round(100 * len(g[col][v]) / len(allg), 1)})
        out[col] = {"goods": len(allg), "values": vals}
    return out


def main(stems):
    cur = sf.connect().cursor()
    for stem in stems:
        d = pack(stem); m = d["meta"]; item = m["item"]; ss = stem.endswith("_28S")
        res = {"stem": stem, "item": item, "built": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")}
        # 티몰
        ticodes = TMALL_CODES.get(item, [item]) or ["-"]
        tin = "(" + ",".join(["%s"] * len(ticodes)) + ")"
        cond = "START_DATE BETWEEN '2026-07-01' AND '2026-08-31'" if ss else "START_DATE >= '2026-09-01'"
        cur.execute(f"""SELECT START_DATE::string, PRDT_ID, MAX(SALE_QTY) FROM FNF.ORG_MLB_AX.TMALL_RANKING
                        WHERE ITEM_CODE IN {tin} AND PERIOD_TYPE='monthly' AND {cond} AND COALESCE(IS_MLB,FALSE)=FALSE GROUP BY 1,2""", tuple(ticodes))
        tr = cur.fetchall(); qty = collections.Counter()
        for _, pid, q in tr:
            qty[pid] += float(q or 0)
        months = sorted({r[0][:7] for r in tr})
        cur.execute(f"""SELECT DISTINCT PRDT_ID, MLB_COLUMN, MLB_VALUE FROM FNF.ORG_MLB_AX.V_TMALL_PRODUCT_MLB_LABEL
                       WHERE ITEM_CODE IN {tin} AND LABEL_STATE='mapped' AND MLB_VALUE IS NOT NULL""", tuple(ticodes))
        rows = [(c, v, p, qty[p]) for p, c, v in cur.fetchall() if p in qty]
        res["tmall"] = {"codes": ticodes, "months": months, "goods": len(qty), "qty": round(sum(qty.values())), "rule": "월간 TOP20 · MLB 제외 · 판매 수량 비중 · 값이 옮겨진 상품만 분모", "cols": shares(rows)}
        # 무신사
        frm, to = ("2026-08-01", "2026-08-31") if ss else ("2026-09-01", "2027-03-07")
        mcodes = MUSINSA_CODES.get(item, [item]); min_ = "(" + ",".join(["%s"] * len(mcodes)) + ")"
        cur.execute("""SELECT PERIOD_DATE::string, GOODS_NO::string, MIN(RANK) FROM FNF.ORG_MLB_AX.MUSINSA_RANKING
                       WHERE ITEM_CODE IN """ + min_ + """ AND PERIOD_TYPE='weekly' AND PERIOD_DATE BETWEEN %s AND %s AND COALESCE(IS_MLB,FALSE)=FALSE GROUP BY 1,2""", (*mcodes, frm, to))
        mr = cur.fetchall(); pts = collections.Counter()
        for _, g_, r in mr:
            pts[g_] += 21 - int(r)
        cur.execute("""SELECT DISTINCT GOODS_NO::string, MLB_COLUMN, MLB_VALUE FROM FNF.ORG_MLB_AX.V_MUSINSA_PRODUCT_MLB_LABEL
                       WHERE ITEM_CODE IN """ + min_ + """ AND LABEL_STATE='mapped' AND MLB_VALUE IS NOT NULL""", tuple(mcodes))
        rows = [(c, v, p, pts[p]) for p, c, v in cur.fetchall() if p in pts]
        wk = sorted({r[0][:10] for r in mr})
        res["musinsa"] = {"weeks": [wk[0], wk[-1], len(wk)] if wk else [], "goods": len(pts), "rule": "주간 순위 · MLB 제외 · 점수(21−순위) 비중 · 값이 옮겨진 상품만 분모", "cols": shares(rows)}
        # MLB 같은 칼럼
        res["mlb"] = {k: v for k, v in (d["internal"].get("label_cuts") or {}).items()}
        mm = (d.get("market") or {}).get("musinsa") or {}
        res["musinsa_rank"] = {k: mm.get(k) for k in ("period", "weeks", "goods", "mlb_in_ranking", "mlb_share_pct")}
        res["mlb_avg"] = d["internal"].get("avg")
        out = ROOT / "research/ne/mktlabel" / f"{stem}.json"; out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("##", stem, "티몰", months, len(qty), "상품 · 무신사", res["musinsa"]["weeks"], len(pts), "상품")
        for src in ("tmall", "musinsa"):
            for col, o in res[src]["cols"].items():
                print("  ", src, col, f"(상품 {o['goods']})", " / ".join(f"{x['value']} {x['pct'] if x['pct'] is not None else x['goods_pct']}%·{x['goods']}" for x in o["values"][:6]))


if __name__ == "__main__":
    main(sys.argv[1:])
