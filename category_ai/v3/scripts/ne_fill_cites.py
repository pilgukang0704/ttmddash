"""12/21 새 판 자료 묶음(new/r79/override/packs)에 원고가 인용한 시장 상품이 빠지면 화면이 같은 출처의 다른 상품 사진으로 칸을 채운다
(SWT 티몰 반팔 폴로·반팔 집업 가디건 대신 긴팔 가디건이 나간 지적). 원고 cites 중 빠진 상품을 기본 묶음 packs/<STEM>.json 에서 옮겨 온다.
  python -X utf8 scripts/ne_fill_cites.py SWT_28S [...]"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def cites(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("cites", "ref_market") and isinstance(v, list): out += [x for x in v if isinstance(x, str)]
            else: cites(v, out)
    elif isinstance(o, list):
        for v in o: cites(v, out)
    return out
for st in sys.argv[1:]:
    fa, fp, fb = ROOT / f"new/r79/override/analysis/{st}.json", ROOT / f"new/r79/override/packs/{st}.json", ROOT / f"packs/{st}.json"
    if not (fa.exists() and fp.exists() and fb.exists()):
        print(st, "건너뜀(override 자료 없음)"); continue
    a = json.loads(fa.read_text(encoding="utf-8")); p = json.loads(fp.read_text(encoding="utf-8")); b = json.loads(fb.read_text(encoding="utf-8"))
    om, bm = p.setdefault("market_items", {}), b.get("market_items") or {}
    miss = [c for c in dict.fromkeys(cites(a, [])) if c not in om]
    add = [c for c in miss if c in bm]
    for c in add: om[c] = bm[c]
    # 12/21 전체 점검: 새 판 묶음은 기본 묶음에서 갈라진 사본이라, 갈라진 뒤 기본 묶음에 붙은 자료(티몰 시즌 API 상품 등)가 빠졌다
    # (MT·HD 티몰 0개, DR 11→5개). RED(red:)는 새 판이 red_trend 로 따로 관리하므로 빼고, 기본 묶음의 시장 상품을 모두 맞춘다(사진 주소도 최신으로).
    sync = upd = 0
    for k, v in bm.items():
        if k.startswith("red:"): continue
        if k not in om: om[k] = v; sync += 1
        elif v.get("img") and om[k].get("img") != v.get("img"): om[k]["img"] = v["img"]; upd += 1
    if add or sync or upd: fp.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    print(st, f"인용 빠짐 {len(miss)}개 → 기본 묶음에서 {len(add)}개 옮김 · 그 밖에 빠진 시장 상품 {sync}개 · 사진 주소 {upd}개 맞춤", [c for c in miss if c not in bm] or "")
