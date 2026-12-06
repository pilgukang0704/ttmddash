"""시장 상품 찾기 — packs/<STEM>.json 의 market_items 에서 조건에 맞는 상품 id 를 고른다(에이전트가 cites 를 달 때 쓴다).
사용: python -X utf8 scripts/find_market.py DJ --q 경량 --price-max 200000 --src 무신사 --label len=숏 --top 15
  --q      이름·브랜드·라벨에 들어간 낱말(여러 개면 모두 포함, 공백으로 구분)
  --label  key=value (라벨 값에 value 가 들어가면 통과, 여러 번 가능)
"""
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("stem"); ap.add_argument("--q", default=""); ap.add_argument("--src"); ap.add_argument("--price-min", type=float); ap.add_argument("--price-max", type=float)
ap.add_argument("--label", action="append", default=[]); ap.add_argument("--brand"); ap.add_argument("--top", type=int, default=20); ap.add_argument("--sort", default="score", help="score(기본: 무신사 점수·인스타 반응) | recent(최근 순) | small(팔로워 적은 순)"); ap.add_argument("--max-followers", type=float)
a = ap.parse_args()
mi = json.loads((ROOT / f"packs/{a.stem}.json").read_text(encoding="utf-8")).get("market_items") or {}
out = []
for v in mi.values():
    lab = json.dumps(v.get("labels") or {}, ensure_ascii=False)
    hay = f"{v.get('name')} {v.get('brand')} {lab}"
    if a.src and v["src"] != a.src: continue
    if a.brand and a.brand.lower() not in str(v.get("brand")).lower(): continue
    if a.q and not all(w.lower() in hay.lower() for w in a.q.split()): continue
    p = v.get("price")
    if a.price_min and (p is None or p < a.price_min): continue
    if a.price_max and (p is None or p > a.price_max): continue
    ok = True
    for kv in a.label:
        k, _, val = kv.partition("=")
        x = (v.get("labels") or {}).get(k)
        if x is None or val.lower() not in json.dumps(x, ensure_ascii=False).lower(): ok = False
    if a.max_followers and (v.get('followers') or 0) > a.max_followers: ok = False
    if ok: out.append(v)
out.sort(key=(lambda v: str(v.get('date') or '')) if a.sort == 'recent' else ((lambda v: v.get('followers') or 0) if a.sort == 'small' else (lambda v: v.get('points') or v.get('eng') or 0)), reverse=(a.sort != 'small'))
for v in out[:a.top]:
    print(f"{v['id']}\t{v['src']}\t{v.get('date') or ''}\t팔로워 {v.get('followers') or '-'}\t{v.get('brand')}\t{(v.get('name') or '')[:50]}\t{v.get('price')}\t{json.dumps(v.get('labels') or {}, ensure_ascii=False)[:120]}")
print(f"-- {len(out)}개 중 {min(len(out), a.top)}개")
