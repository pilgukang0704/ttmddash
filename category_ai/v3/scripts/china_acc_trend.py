"""중국 지사 주간 리포트(티몰 ACC 표) 여러 주 → 신발·모자·가방 카테고리 시장 증감 · MLB 증감 · 카테고리별 브랜드 순위 흐름.

12/7 사용자 지적("중국은 두꺼운 밑창보다 얇은 복고 트레일 신발이 컸다면 그걸 참고한 신상품"):
  S/S 페이지 팩에는 china_weekly(티몰 ACC 표)가 없다(리포트가 26FW 시장뿐 — build_pack.china_weekly_acc 규칙).
  차기 시즌 '마켓 상품 추가' 제안의 방향 근거로만 쓰도록 별도 키에 붙인다(F/W 시점 자료라는 표시를 함께 둔다).

원본: category_ai/cache/china_weekly_W##.json (scripts/china_weekly.py 가 리포트 HTML 에서 뽑은 상수)
팩에 붙는 키: pack.market.china_acc_trend
  cats[카테고리][W##] = {sales, ly, yoy, share}       티몰 ACC 시장 최근 4주(월) 매출
  mlb[카테고리][W##]  = {sales, ly, yoy, share}       MLB 같은 카테고리
  brands[카테고리][W##] = [{rank, name, sales_cny, yoy}]  카테고리 브랜드 월 순위(상위 n)
사용:
  python -X utf8 scripts/china_acc_trend.py RUN_28S --cats RUNNER,CHUNKY,OUTDOOR,SNEAKERS
팩의 다른 키는 건드리지 않는다.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parent / "cache"


def _r(v, d=1):
    return None if v is None else round(float(v), d)


def load_weeks():
    out = {}
    for f in sorted(CACHE.glob("china_weekly_W*.json")):
        m = re.search(r"_W(\d\d)\.json$", f.name)
        if not m:
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("ACC_ALL_CAT_M"):
            out[f"W{m.group(1)}"] = d
    return out


def build(cats, top=10):
    W = load_weeks()
    row = lambda arr, c: next((dict(sales=_r(r.get("s"), 0), ly=_r(r.get("ly"), 0), yoy=_r(r.get("yoy")), share=_r(r.get("share"))) for r in (arr or []) if r.get("cat") == c), None)
    res = dict(cats={}, mlb={}, brands={}, weeks=sorted(W), sources={w: (d.get("_meta") or {}).get("source") for w, d in W.items()},
               periods={w: ((d.get("_meta") or {}).get("meta") or {}) for w, d in W.items()},
               note="중국 지사 주간 리포트 티몰 ACC 표(최근 4주 매출, 전년 같은 기간 대비). 26FW 시장(가을·겨울) 자료 — 봄·여름 물량 근거로 쓰지 않고, 차기 시즌 상품 방향(마켓 상품 추가) 참고로만 쓴다.")
    for c in cats:
        key = c.replace(" ", "_")
        res["cats"][c] = {w: row(d.get("ACC_ALL_CAT_M"), c) for w, d in W.items() if row(d.get("ACC_ALL_CAT_M"), c)}
        res["mlb"][c] = {w: row(d.get("ACC_MLB_CAT_M"), c) for w, d in W.items() if row(d.get("ACC_MLB_CAT_M"), c)}
        br = {}
        for w, d in W.items():
            rows = d.get(f"ACC_BRAND_{key}_M") or []
            if rows:
                br[w] = [dict(rank=r.get("rank"), name=r.get("name"), sales_cny=_r(r.get("s"), 0), yoy=_r(r.get("yoy"))) for r in rows[:top]]
        res["brands"][c] = br
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stem")
    ap.add_argument("--cats", required=True)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    cats = [c.strip().upper() for c in a.cats.split(",") if c.strip()]
    res = build(cats, a.top)
    for c in cats:
        print(c, " · ".join(f"{w} {v['yoy']:+.1f}%" for w, v in res["cats"][c].items()), "| MLB", " · ".join(f"{w} {v['yoy']:+.1f}%" for w, v in res["mlb"][c].items() if v.get("yoy") is not None))
    if a.dry:
        return
    pf = ROOT / f"packs/{a.stem}.json"
    pack = json.loads(pf.read_text(encoding="utf-8"))
    pack.setdefault("market", {})["china_acc_trend"] = res
    pf.write_text(json.dumps(pack, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"  → {pf.name} market.china_acc_trend 저장")


if __name__ == "__main__":
    main()
