"""Lifestyle 굵은 문장을 한 틀로: [모델 수 조치] — [무엇을 · 왜].
첫째 절은 화면의 RAW → 제안 개수(자료)에서 만들고, 둘째 절은 clauses_*.py(기존 문장을 온전한 문장으로 옮긴 것)에서 가져온다.
검사: 화살표·기호 없음, '니다'로 끝남, 둘째 절의 숫자는 기존 문장에 있던 숫자만."""
import json, re, sys, pathlib, importlib.util
HERE = pathlib.Path(__file__).parent; V3 = HERE.parent.parent
def load(n):
    s = importlib.util.spec_from_file_location(n, HERE / f"{n}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.C
C = {**load("clauses_a"), **load("clauses_b")}
T = json.load(open(sys.argv[1], encoding="utf-8"))
apply = "--apply" in sys.argv
nums = lambda t: set(x.rstrip(",") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", t))
bad = []; done = 0; out = {}
for st, rows in T.items():
    if st not in C: continue
    for r in rows:
        n, d, old = r["n"], r["d"], r["t"]
        if n not in C[st]: bad.append((st, n, "둘째 절 없음")); continue
        c2 = C[st][n]
        m = re.search(r"(\d\d[FS]) RAW (\d+)개 → (\d\d[FS]) 제안 (\d+)개", d); k = re.search(r"(\d\d[FS]) RAW (\d+)개 유지", d); u = re.search(r"(\d\d[FS]) 제안 (\d+)개", d)
        if n == "TBA": head = c2
        else:
            if m:
                b, a, p, z = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
                if a == 0: c1 = f"{b} RAW에 없던 모델을 {z}개 넣습니다"
                elif z == 0: c1 = f"{b} RAW {a}개를 모두 빼 0개로 둡니다"
                elif z > a: c1 = f"모델 수를 {b} RAW {a}개에서 {z}개로 늘립니다"
                else: c1 = f"모델 수를 {b} RAW {a}개에서 {z}개로 줄입니다"
            elif k:
                b, a = k.group(1), int(k.group(2))
                c1 = f"모델 수는 {b} RAW {a}개 그대로 둡니다" if a else f"{b} RAW처럼 모델을 넣지 않습니다"
            elif u: c1 = f"{u.group(1)} 제안은 {u.group(2)}개입니다"
            else: bad.append((st, n, "개수 못 읽음 " + d)); continue
            head = c1 + (" — " + c2 if c2 else "")
        if re.search(r"[→▲▼■]", head): bad.append((st, n, "기호"))
        if not re.search(r"니다(\([^)]*\))?$", head): bad.append((st, n, "끝맺음 " + head[-12:]))
        extra = nums(c2) - nums(old) - nums(d)
        if extra: bad.append((st, n, "새 숫자 " + ",".join(sorted(extra))))
        if len(head) > 130: bad.append((st, n, f"길이 {len(head)}"))
        out.setdefault(st, {})[n] = head; done += 1
print("문장", done, "품목", len(out), "문제", len(bad))
for b in bad: print("  ", *b)
json.dump(out, open(HERE / "life_heads.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if apply and not bad:
    for st, heads in out.items():
        p = V3 / "analysis" / "layout" / f"{st}.json"; L = json.load(open(p, encoding="utf-8"))
        life = L.setdefault("ui", {}).setdefault("v47", {}).setdefault("life", {})
        for n, h in heads.items(): life.setdefault(n, {})["head"] = h
        raw = p.read_bytes(); nl = "\r\n" if b"\r\n" in raw else "\n"
        p.write_text(json.dumps(L, ensure_ascii=False, indent=1) + ("\n" if raw.endswith(b"\n") else ""), encoding="utf-8", newline=nl)
    print("적용", len(out))
