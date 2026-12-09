"""럭셔리(Premium · Oldmoney) 레퍼런스 패턴 요약 — market.premium_ref.items 의 라벨을 세어 제안 근거로 쓴다.

12/7 사용자 지적("럭셔리 레퍼런스도 거기서 얻은 인사이트를 제안하는 게 좋을 것 같다"):
  갤러리로 보여 주는 데서 그치지 않고 '24개 중 18개가 Retro Runner, flat 굽 20개' 같은 패턴을 숫자로 뽑아 제안 문장에 쓴다.
팩에 붙는 키: pack.market.premium_patterns
  n(상품 수) · n_products(같은 상품명 묶음 수) · counts[라벨][값] = 개수(라벨 없음은 '미입력') · by_value[라벨][값] = 해당 premium_ref id 목록
  products[상품명] = {brand, ids, colors, price_text}   같은 상품의 컬러 묶음
사용:
  python -X utf8 scripts/premium_patterns.py RUN_28S [--dry]
"""
import argparse
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = (("design", "design_type_label"), ("material", "material"), ("color", "color"), ("heel", "heel_type"), ("toe", "toe_shape"),
          ("silhouette", "silhouette"), ("pattern", "pattern"), ("bag_carry", "bag_carry_style"), ("bag_structure", "bag_structure"))


def build(pr):
    items = pr.get("items") or []
    counts, by_value = {}, {}
    for k, f in FIELDS:
        c = collections.Counter()
        b = collections.defaultdict(list)
        for x in items:
            v = x.get(f)
            v = str(v).strip() if v not in (None, "") else "미입력"
            c[v] += 1
            b[v].append(x.get("id"))
        if any(v != "미입력" for v in c):
            counts[k] = dict(c.most_common())
            by_value[k] = dict(b)
    prods = {}
    for x in items:
        nm = f"{x.get('brand')} | {x.get('product_name')}"
        p = prods.setdefault(nm, dict(brand=x.get("brand"), name=x.get("product_name_ko") or x.get("product_name"), ids=[], colors=[], price_text=x.get("price_text")))
        p["ids"].append(x.get("id"))
        if x.get("color"):
            p["colors"].append(x.get("color"))
    return dict(source="market.premium_ref.items", n=len(items), n_products=len(prods), counts=counts, by_value=by_value, products=prods,
                rule="premium_ref 상품(브랜드별로 돌아가며 뽑은 최대 24개)의 라벨 값을 센다. 같은 상품의 다른 컬러도 1개로 센다(n), 상품명 묶음 수는 n_products.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stem")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    pf = ROOT / f"packs/{a.stem}.json"
    pack = json.loads(pf.read_text(encoding="utf-8"))
    pr = (pack.get("market") or {}).get("premium_ref") or {}
    res = build(pr)
    print(f"[{a.stem}] 럭셔리 레퍼런스 {res['n']}개(상품명 {res['n_products']}개)")
    for k, c in res["counts"].items():
        print(f"  {k}: " + " · ".join(f"{v} {n}" for v, n in c.items()))
    if a.dry:
        return
    pack = json.loads(pf.read_text(encoding="utf-8"))
    pack.setdefault("market", {})["premium_patterns"] = res
    pf.write_text(json.dumps(pack, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"  → {pf.name} market.premium_patterns 저장")


if __name__ == "__main__":
    main()
