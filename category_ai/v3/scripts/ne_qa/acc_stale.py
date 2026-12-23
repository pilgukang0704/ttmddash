"""12/22 용품 v2: 재계산 전 calc(history/accv2_1222/calc)에만 있고 새 calc 에는 없는 숫자가 화면 글(site_round)에 남았는지 센다.
사용: python -X utf8 scripts/ne_qa/acc_stale.py UBC BNE ...  (화면 글 = review/new/<STEM>_fulltext.txt 가 아니라 site_round html 의 글자)"""
import json, re, sys, html as H
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
NUM = re.compile(r"(?<![\w.,])\d{1,3}(?:,\d{3})+(?:\.\d)?(?![\d])|(?<![\w.,])\d+\.\d(?![\d])")
def nums(o, out):
    if isinstance(o, dict): [nums(v, out) for v in o.values()]
    elif isinstance(o, list): [nums(v, out) for v in o]
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        f = float(o)
        if abs(f) >= 1000: out.add(f"{int(round(f)):,}")
        elif f != int(f) or abs(f) >= 100: out.add(f"{f:.1f}")
    return out
for s in sys.argv[1:]:
    old = nums(json.load(open(ROOT / "history/accv2_1222/calc" / f"{s}_calc.json", encoding="utf-8")), set())
    new = nums(json.load(open(ROOT / "review/new" / f"{s}_calc.json", encoding="utf-8")), set())
    accp = nums(json.load(open(ROOT / "review/new" / f"{s}_accp.json", encoding="utf-8")), set())
    stale = old - new - accp
    t = H.unescape(re.sub(r"<[^>]+>", " ", (ROOT / "site_round" / f"{s}.html").read_text(encoding="utf-8")))
    hits = {}
    for m in NUM.finditer(t):
        if m.group(0) in stale:
            hits.setdefault(m.group(0), t[max(0, m.start() - 40):m.end() + 15].replace("\n", " "))
    print(s, "옛 숫자", len(hits))
    for k, v in list(hits.items())[:int(sys.argv[0] and 6)]:
        print("   ", k, "|", v)
