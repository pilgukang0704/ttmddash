# -*- coding: utf-8 -*-
"""R120 — 용품 물량 계산 규칙이 바뀌었을 때 계산값만 화면 원본·원고로 옮긴다(손으로 고친 문장은 지킨다).

쓰는 법
  python -X utf8 scripts/ne_acc_transfer.py --old <옛 규칙 사본 v3> --new <새 규칙 사본 v3> [STEM ...] [--apply] [-v]

두 사본은 v3 를 복사해 같은 파이프라인을 옛 규칙·새 규칙으로 각각 돌린 것이다(PYTHONHASHSEED=0).
옛 사본과 새 사본의 차이를 실제 파일에 3방향으로 합친다. 실제 파일이 옛 사본과 같은 자리만 새 값으로 바꾸고,
손으로 고친 자리와 겹치면 실제 값을 두고 목록으로 남긴다. 그 자리는 analysis/new/fix120/<STEM>.json 으로 고친다.
기본은 검사만 한다. --apply 면 바꾸기 전 파일을 new/r79/_bak120/ 에 한 번 남기고 쓴다.
"""
import io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEMS = ("BGX CHK_28S CRB CRB_28S ETC ETC_28S HAT_28S HOB HOB_28S LNR LNR_28S POU_28S RUN_28S SBC SBC_28S "
         "SNK SNK_28S SOX SOX_28S TOB TOB_28S UBC UBC_28S").split()   # BNE·SMS_28S 는 값이 바뀌지 않아 뺀다
WHOLE = ["review/new/%s_calc.json", "review/new/%s_accp.json", "new/r79/override/alloc/%s.json", "research/ne/gap_%s.json"]
MERGE = ["new/r79/override/packs/%s.json", "new/r79/override/analysis/%s.json", "new/r79/override/layout/%s.json",
         "analysis/new/%s.json", "new/r79/%s.html", "new/r79/%s_r84.html", "new/deck/%s_deck.html"]
R1 = r'(?<=[,{}\[\]<>])|(?<=다\. )'
R2 = r'(\s+|[^\w.,%+\-]|(?<=\d)(?=[^\d.,%])|(?<=[^\d.,+\-])(?=[\d+\-]))'
CONF = (r'(?ms)^<<<<<<< [^\n]*\n(.*?)^\|\|\|\|\|\|\| [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n')
PAIR = r'\["(?:물량|한국|중국) (?:[^"\\]|\\.)*시장 추가\)", "[^"]*"\]'
TMP = tempfile.mkdtemp(prefix="neacc_")


def rd(p):
    return io.open(p, encoding="utf-8", newline="").read()


def esc(x):
    return x.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")


def un(x):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "r": "\r"}.get(m[1], m[1]), x)


def merge3(l, o, n, rx):
    fs = []
    for k, t in (("l", l), ("o", o), ("n", n)):
        q = os.path.join(TMP, k)
        io.open(q, "w", encoding="utf-8", newline="").write("\n".join(esc(x) for x in re.split(rx, t) if x) + "\n")
        fs.append(q)
    r = subprocess.run(["git", "merge-file", "-p", "--diff3", "-L", "L", "-L", "O", "-L", "N", *fs], capture_output=True)
    if r.returncode < 0 or (r.returncode > 127):
        raise RuntimeError(r.stderr.decode("utf-8", "replace"))
    out, parts, i = r.stdout.decode("utf-8"), [], 0
    J = lambda s: un("".join(s.split("\n")))
    for m in re.finditer(CONF, out):
        parts += [J(out[i:m.start()]), (J(m[1]), J(m[2]), J(m[3]))]
        i = m.end()
    return parts + [J(out[i:])]


def obj_span(t, key):
    """key 뒤 JSON 객체의 자리(문자열 속 괄호는 세지 않음)."""
    i = t.find(key)
    if i < 0 or t.find(key, i + 1) >= 0:
        return None
    j = i + len(key)
    try:
        _, e = json.JSONDecoder().raw_decode(t, j)
    except ValueError:
        return None
    return j, e


def posmap(rx, o, n):
    """옛·새 사본에서 같은 차례로 나온 글자 조각의 짝(한 옛 조각이 두 새 조각에 걸리면 뺀다)."""
    a, b = re.findall(rx, o), re.findall(rx, n)
    if len(a) != len(b):
        return {}
    m, bad = {}, set()
    for x, y in zip(a, b):
        if m.setdefault(x, y) != y:
            bad.add(x)
    return {k: v for k, v in m.items() if k not in bad and k != v}


def pre(l, o, n):
    """순서만 다른 묶음과 비교용 옛 구성 자료(alloc_oldplan, 화면에 안 나옴)를 먼저 맞춘다."""
    S = [obj_span(t, '"alloc_oldplan": ') for t in (l, o, n)]
    if all(S):
        v = n[S[2][0]:S[2][1]]
        l, o = l[:S[0][0]] + v + l[S[0][1]:], o[:S[1][0]] + v + o[S[1][1]:]
    P = [list(re.finditer(PAIR, t)) for t in (l, o, n)]
    if all(P) and len(P[0]) == len(P[1]):   # 화면에서 쓰는 '물량 … → 제안' 바꿈 표는 계산값에서 나온 것이라 새 사본 묶음을 쓴다
        run = [t[p[0].start():p[-1].end()] for t, p in zip((l, o, n), P)]
        if all(r == ", ".join(m[0] for m in p) for r, p in zip(run, P)):
            l, o = l.replace(run[0], run[2]), o.replace(run[1], run[2])
    # 모델 사진 격자: 같은 칸 안 모델 순서만 다르므로 품번 표시글째로 바꾼다
    # 결정 칸의 권고 조합 물량(조합 번호는 손 교정으로 달라질 수 있어 값째로 바꾼다)
    for rx in (r'"vol": \{"KOR": [^{}]*"vs_base_pct": \{[^{}]*\}[^{}]*\}', r'title=\\?"3[A-Z0-9]{8} [^"]*에서 [^"]*로\\?"', r'\d\d[A-Z]{1,2} 한국 [\d,]+ · 중국 [\d,]+에서 \d\d[A-Z]{1,2} 한국 [\d,]+ · 중국 [\d,]+로'):
        m = posmap(rx, o, n)
        l, o = (re.sub(rx, lambda x: m.get(x[0], x[0]), t) for t in (l, o))
    return l, o, n


def nummap(o, n):
    """옛·새 문장이 숫자만 다르면 숫자 짝을 준다."""
    rx = r"[+-]?\d[\d,]*(?:\.\d+)?"
    if re.sub(rx, "#", o) != re.sub(rx, "#", n):
        return None
    m = {}
    for a, b in zip(re.findall(rx, o), re.findall(rx, n)):
        if m.setdefault(a, b) != b:
            return None
    return {a: b for a, b in m.items() if a != b}


def merge(l, o, n, tot=None):
    l, o, n = pre(l, o, n)
    res, con = [], []
    for p in merge3(l, o, n, R1):
        if isinstance(p, str):
            res.append(p)
            continue
        q = merge3(*p, R2)
        ok = all(isinstance(x, str) for x in q)
        r = "".join(q) if ok else p[0]
        if not ok:   # 손으로 고친 문장: 옛 숫자가 그대로 들어 있으면 그 숫자만 바꾼다
            m = dict(tot or {}, **(nummap(p[1], p[2]) or {}))
            r = re.sub(r"(?<![\d,.])[+-]?\d[\d,]*(?:\.\d+)?(?![\d])", lambda x: m.get(x[0], x[0]), p[0])
        res.append(r)
        con.append((ok, *p, r))
    return "".join(res), con


def canon(o):
    if isinstance(o, dict):
        return {k: canon(v) for k, v in o.items()}
    if isinstance(o, list):
        x = [canon(v) for v in o]
        return sorted(x, key=lambda v: (str(v.get("lifestyle")), str(v.get("cell")))) if x and all(isinstance(v, dict) and "lifestyle" in v for v in x) else x
    return o


def flat(o, p=""):
    it = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else None
    if it is None:
        yield p, o
    else:
        for k, v in it:
            yield from flat(v, p + "/" + str(k))


def main():
    a = sys.argv[1:]
    od, nd = a[a.index("--old") + 1], a[a.index("--new") + 1]
    apply = "--apply" in a
    only = [x for x in a if x in STEMS]
    rep = {}
    for s in only or STEMS:
        outs, rep[s] = {}, dict(changed={}, auto=[], conflict=[])
        for f in WHOLE:
            f = f % s
            l, o, n = (rd(os.path.join(r, f)) for r in (ROOT, od, nd))
            A, B, N = (dict(flat(json.loads(x))) for x in (l, o, n))
            if f.endswith("_calc.json"):   # 품목 합계 짝(손으로 쓴 '계산 물량 …pcs' 문장용)
                k = "/plan/acc/alloc/total/total"
                tot = {"{:,.0f}".format(B[k]): "{:,.0f}".format(N[k])} if B.get(k) and N.get(k) is not None else {}
            if f.endswith("_accp.json"):   # 같은 값의 칸은 순서가 달라질 수 있어 라벨로 맞춰 본다
                A, B, N = (dict(flat(canon(json.loads(x)))) for x in (l, o, n))
            odd = [k for k in A.keys() | B.keys() if A.get(k) != B.get(k) and "/oldplan" not in k and "/ly_same" not in k]
            if odd and not f.startswith("research"):
                rep[s]["conflict"].append((f, "계산 파일이 옛 규칙 재계산과 다름", str(odd[:5]), "", ""))
                continue
            outs[f] = n
            rep[s]["changed"][f] = sum(B.get(k) != N.get(k) for k in B.keys() | N.keys())
        for f in MERGE:
            f = f % s
            l, o, n = (rd(os.path.join(r, f)) for r in (ROOT, od, nd))
            t, con = merge(l, o, n, tot)
            if f.endswith(".json"):
                json.loads(t)
                A, B = dict(flat(json.loads(l))), dict(flat(json.loads(t)))
                rep[s]["changed"][f] = sum(A.get(k) != B.get(k) for k in A.keys() | B.keys())
            else:
                x, y = re.split(R1, l), re.split(R1, t)
                rep[s]["changed"][f] = sum(p != q for p, q in zip(x, y)) if len(x) == len(y) else "조각 수 %+d" % (len(y) - len(x))
            outs[f] = t
            for c in con:
                rep[s]["auto" if c[0] else "conflict"].append((f, *c[1:5]))
        d = rep[s]
        print("##", s, "바뀐 칸", {os.path.dirname(k)[-8:] + "/" + os.path.basename(k): v for k, v in d["changed"].items()},
              "· 문장 안 자동", len(d["auto"]), "· 손으로 볼 것", len(d["conflict"]))
        if "-v" in a:
            for f, x, y, z, r in d["conflict"]:
                print("  [%s]\n   지금 %s\n   옛   %s\n   새   %s\n   결과 %s" % (f, x[:600], y[:600], z[:600], "그대로" if r == x else r[:600]))
        if apply:
            for f, t in outs.items():
                b = os.path.join(ROOT, "new", "r79", "_bak120", f.replace("/", "__"))
                if not os.path.exists(b):
                    os.makedirs(os.path.dirname(b), exist_ok=True)
                    shutil.copy2(os.path.join(ROOT, f), b)
                io.open(os.path.join(ROOT, f), "w", encoding="utf-8", newline="").write(t)
    if "--json" in a:
        json.dump(rep, io.open(a[a.index("--json") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(TMP, ignore_errors=True)
    print("적용함" if apply else "검사만 함")


if __name__ == "__main__":
    main()
