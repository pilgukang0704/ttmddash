"""옛 R78 문장의 '라벨값(한국 a%·중국 b%)' 숫자를 새 판 계산(singles)과 대조 — 다르면 교정 후보 출력"""
import json, re, sys
ROOT = sys.argv[1]; stem = sys.argv[2]
a = open(f"{ROOT}/new/r79/override/analysis/{stem}.json", encoding="utf-8").read()
c = json.load(open(f"{ROOT}/review/new/{stem}_calc.json", encoding="utf-8"))
S = {}
for col, d in c["own"]["singles"].items():
    for v, x in d.items():
        for r in ("KOR", "CHN", "ALL"):
            if isinstance(x.get(r), dict) and x[r].get("st") is not None:
                S.setdefault(v, {})[r] = x[r]["st"]
out = []
for m in re.finditer(r"([A-Za-z][A-Za-z0-9 /&+.'-]{1,40}?)\(한국 (\d+\.\d)%·중국 (\d+\.\d)%\)", a):
    v = m.group(1).strip()
    cand = [k for k in S if v.endswith(k)]
    if not cand: continue
    k = max(cand, key=len); s = S[k]
    ko, cn = float(m.group(2)), float(m.group(3))
    bad = [(r, old, s.get(r)) for r, old in (("KOR", ko), ("CHN", cn)) if s.get(r) is not None and abs(s[r] - old) > 0.05]
    if bad:
        out.append({"old": m.group(0), "new": f"{m.group(1)}(한국 {s.get('KOR', ko):.1f}%·중국 {s.get('CHN', cn):.1f}%)", "calc": s})
for o in out: print(json.dumps(o, ensure_ascii=False))
print(len(out), "건")
