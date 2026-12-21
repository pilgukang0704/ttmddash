"""R79 검토본 문장 교정 반영 — new/r79/humanize/fix_*.json({old,new})을 원고 JSON 문자열에 바꿔 넣는다.
대상: new/r79/override/{analysis,layout}/<STEM>.json (ne_r79_override 뒤에 실행), analysis/new/<STEM>.json(ne_build_ui 입력)
못 찾은 항목은 new/r79/humanize/unmatched.json 에 남긴다(화면 조립 문구 → 스크립트에서 직접 고침).
  python scripts/ne_r79_humanize.py TS_28S
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
stem = sys.argv[1]
HZ = ROOT / "new/r79/humanize"
fixes = []
for f in sorted(HZ.glob("fix_*.json")):
    fixes += [x for x in json.loads(f.read_text(encoding="utf-8")) if x.get("old") and x.get("new") and not x.get("conflict") and x["old"] != x["new"]]
if stem != "TS_28S":
    fixes = []   # 교정표(fix_*.json)는 TS 원문 전용 — 다른 품목에 쓰면 TS 문장이 섞임(12/20 TR에서 확인)
    _sf = HZ / "stem" / f"{stem}.json"   # 12/21 품목 전용 교정표(있을 때만 · DR·WS 옛 R78 문장)
    if _sf.exists():
        fixes = [x for x in json.loads(_sf.read_text(encoding="utf-8")) if x.get("old") and x.get("new") and x["old"] != x["new"]]
targets = [ROOT / "new/r79/override/analysis" / f"{stem}.json", ROOT / "new/r79/override/layout" / f"{stem}.json", ROOT / "analysis/new" / f"{stem}.json"]
docs = {t: json.loads(t.read_text(encoding="utf-8")) for t in targets}
hit = [0] * len(fixes)


def walk(x):
    if isinstance(x, dict):
        return {k: walk(v) for k, v in x.items()}
    if isinstance(x, list):
        return [walk(v) for v in x]
    if isinstance(x, str):
        for i, fx in enumerate(fixes):
            for o, n in ((fx["old"], fx["new"]), (fx["old"].rstrip("."), fx["new"].rstrip("."))):
                if o and o in x:
                    x = x.replace(o, n); hit[i] += 1; break
    return x


for t in targets:
    t.write_text(json.dumps(walk(docs[t]), ensure_ascii=False, indent=1), encoding="utf-8")
um = [fx for fx, h in zip(fixes, hit) if not h]
(HZ / ("unmatched.json" if stem == "TS_28S" else f"unmatched_{stem}.json")).write_text(json.dumps(um, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"fixes {len(fixes)} applied {sum(1 for h in hit if h)} unmatched {len(um)}")
