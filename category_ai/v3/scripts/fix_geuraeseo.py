"""12/10 '그래서'로 시작하는 본문 문장 정리 — WJ_WRITE_BRIEF 23행 규칙. 접속어만 빼고 문장은 그대로 둔다.
쓰기: python -X utf8 scripts/fix_geuraeseo.py [--check]  (--check = 남은 건수만)"""
import json, re, sys, glob, os, shutil
RX = re.compile(r'(?:(?<=^)|(?<=[.!?。]\s)|(?<=\n))그래서\s*,?\s+')
SKIP = {"HD_A", "HD_B"}
FILES = [f for pat in ("analysis/*.json", "analysis/layout/*.json", "plan/r55/*.json", "plan/r56/*.json")
         for f in glob.glob(pat) if os.path.basename(f)[:-5] not in SKIP]
def walk(o, c):
    if isinstance(o, str):
        n = len(RX.findall(o)); c[0] += n
        return RX.sub('', o) if n else o
    if isinstance(o, list): return [walk(x, c) for x in o]
    if isinstance(o, dict): return {k: walk(v, c) for k, v in o.items()}
    return o
check = "--check" in sys.argv; tot = 0; per = {}
for f in FILES:
    raw = open(f, encoding="utf-8").read(); d = json.loads(raw); c = [0]; nd = walk(d, c)
    m = re.match(r"[\[{]\n( +)", raw); ind = len(m.group(1)) if m else None
    if c[0]:
        per[f] = c[0]; tot += c[0]
        if not check:
            b = os.path.join("plan/backup_1210_geuraeseo", f.replace("/", "__").replace("\\", "__"))
            if not os.path.exists(b): shutil.copy(f, b)
            json.dump(nd, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=ind)
for f, n in sorted(per.items()): print(f"{n:4d} {f}")
print(("남은" if check else "고침"), tot, "곳 ·", len(per), "파일")
