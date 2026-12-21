"""12/22 가방 새 판 — 핵심 인사이트 문장 틀 review/new/spec_<STEM>.json 을 원고(analysis/new/<STEM>.json) 맨 위 결론 문장에서 만든다.
틀 숫자는 {이름} 자리표시자로 바꾸고, 값은 ne_insight 가 같은 원고 문장(정규식 rx)에서 다시 읽는다(숫자를 틀에 적지 않음).
맨 위 결론 문장 "[근거]기 때문에, [결론]." → "[근거]습니다. 그래서 [결론]." 로 바꾼다. 시즌 이름(26S·27FW)과 'PART 5'의 숫자는 그대로 둔다.
  python scripts/ne_bag_spec.py CRB_28S HOB_28S ...
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUM = r"\d[\d,]*(?:\.\d+)?"


def nums(s):
    out = []
    for x in re.finditer(NUM, s):
        if s[x.end():x.end() + 1] in ("S", "F") or s[max(0, x.start() - 5):x.start()] == "PART ":
            continue
        out.append(x)
    return out


def templ(s, rx=None):
    parts, last, v = [], 0, {}
    for k, x in enumerate(nums(s), 1):
        parts.append(s[last:x.start()] + "{n%d}" % k)
        last = x.end()
        v["n%d" % k] = ["rx", rx, k]
    parts.append(s[last:])
    return "".join(parts), v


def item(sent):
    m = re.match(r"(.+?)(이기|기) 때문에, (.+)$", sent)
    if not m:
        return None
    body = m.group(1) + ("입니다." if m.group(2) == "이기" else "습니다.") + " 그래서 " + m.group(3)
    rx, last = "", 0
    for x in nums(sent):
        rx += re.escape(sent[last:x.start()]) + "(" + NUM + ")"
        last = x.end()
    rx += re.escape(sent[last:])
    t, v = templ(body, rx)
    if len(nums(body)) != len(nums(sent)):
        return None
    t = re.sub(r"\(모델당 \{n\d+\}pcs\)", "", t)   # 핵심 인사이트에는 물량(pcs)을 쓰지 않는다(review.py 검사)
    if "pcs" in t:
        return None
    return {"t": t, "v": v, "need": [], "check": []}


def main_line(n):
    hl = n["headline"]["text"].split("\n")[0]
    m = re.match(r".+? 때문에, (.+)$", hl)
    s = m.group(1) if m else hl
    return re.sub(r" \d[\d,]*개", "", s).replace("모델를", "모델을")


for stem in sys.argv[1:]:
    n = json.loads((ROOT / "analysis/new" / f"{stem}.json").read_text(encoding="utf-8"))
    items = [it for it in (item(n["top"][i]["text"]) for i in (1, 2, 4)) if it]
    spec = {"main": main_line(n), "items": items}
    (ROOT / "review/new" / f"spec_{stem}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(stem, len(items), spec["main"])
    for it in items:
        print("   ", it["t"])
