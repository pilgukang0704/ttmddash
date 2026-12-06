"""수정안 목록(review/<STEM>_*_edits.json {edits:[{path,old,new}]})을 분석 파일에 적용 — 표기만 바꾸는 기계 수정용(12/5).
python -X utf8 scripts/apply_edits.py TR_28S review/TR_28S_fix67_edits.json"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
stem, ef = sys.argv[1], sys.argv[2]
p = ROOT / f"analysis/{stem}.json"
an = json.loads(p.read_text(encoding="utf-8"))
codes = {s["part_cd"] for k in ("cy_all", "ly_all", "ny_all") for s in json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))["internal"]["styles"][k]}
def get(o, path):
    toks = re.findall(r"\[(\d+)\]|\.([^.\[]+)", path)
    for i, k in toks[:-1]:
        o = o[int(i)] if i else o[k]
    i, k = toks[-1]
    return o, (int(i) if i else k)
ok = bad = 0
for e in json.loads(Path(ef).read_text(encoding="utf-8"))["edits"]:
    o, k = get(an, e["path"])
    t = o[k]
    new_codes = set(re.findall(r"\b\d[A-Z]{3}[A-Z0-9]{5}\b", e["new"])) - set(re.findall(r"\b\d[A-Z]{3}[A-Z0-9]{5}\b", e["old"]))
    if t.count(e["old"]) != 1 or (new_codes - codes):
        bad += 1; print("  건너뜀", e["path"], e["old"][:40], new_codes - codes); continue
    o[k] = t.replace(e["old"], e["new"]); ok += 1
p.write_text(json.dumps(an, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[{stem}] 적용 {ok} · 건너뜀 {bad}")
