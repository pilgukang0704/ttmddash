"""주간 갱신 뒤 새 팩에서 빠진 키를 지난주 팩에서 옮겨 붙인다(12/21, memory weekly-update-1214-gaps 빈틈 1).
build_pack 이 다시 만들지 않는 것: china_weekly · internal.style_color · market_items 의 cn:* (티몰) · 그 밖에 새 팩에 없는 최상위/internal 키.
  python -X utf8 scripts/carry_forward.py --prev history/2026-12-13/packs BGX BNE ...
이미 새 팩에 있는 키는 건드리지 않는다.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
a = sys.argv[1:]
i = a.index("--prev"); prev = ROOT / a[i + 1]; del a[i:i + 2]
for st in a:
    of, nf = prev / f"{st}.json", ROOT / "packs" / f"{st}.json"
    if not of.exists():
        print(st, "지난주 팩 없음"); continue
    o, n = json.loads(of.read_text(encoding="utf-8")), json.loads(nf.read_text(encoding="utf-8"))
    moved = [k for k in o if k not in n]
    for k in moved:
        n[k] = o[k]
    im = [k for k in o.get("internal", {}) if k not in n.get("internal", {})]
    for k in im:
        n["internal"][k] = o["internal"][k]
    cn = {k: v for k, v in (o.get("market_items") or {}).items() if k.startswith("cn:") and k not in (n.get("market_items") or {})}
    if cn:
        n.setdefault("market_items", {}).update(cn)
    nf.write_text(json.dumps(n, ensure_ascii=False, indent=1), encoding="utf-8")
    print(st, "최상위", moved, "internal", im, "cn 항목", len(cn))
