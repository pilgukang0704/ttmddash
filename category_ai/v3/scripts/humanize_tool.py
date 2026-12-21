"""문장 다듬기 라운드(12/17~) 도구 — 분석 원고의 한글 문장만 뽑고, 고친 문장만 되돌려 넣는다. 구조·키·숫자는 건드리지 않는다.

  dump  STEM            → review/humanize/<STEM>_strings.tsv  (id · 글자 수 · 문장, 같은 문장은 한 줄로 묶음)
  apply STEM EDITS.json → EDITS = {"edits":[{"id":"s0123","new":"..."}]}  같은 문장이 있는 모든 경로에 반영
                          숫자 묶음이 달라지거나 원고에 없던 품번이 생기면 그 수정은 건너뛰고 이유를 찍는다
                          (--allow-num s0123,s0456 : 숫자 차이를 일부러 낸 수정만 허용)
python -X utf8 scripts/humanize_tool.py dump TR
"""
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review/humanize"
HANGUL = re.compile(r"[가-힣]")
CODE = re.compile(r"\b\d[A-Z]{3}[A-Z0-9]{5}\b")
SKIP_KEYS = {"_note", "analyst", "round", "as_of", "stem", "item", "ref", "src", "url", "img", "key", "id", "evidence"}


def files(stem):
    return [p for p in (ROOT / f"analysis/{stem}.json", ROOT / f"analysis/layout/{stem}.json") if p.exists()]


def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP_KEYS:
                continue
            walk(v, path + [k], out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + [i], out)
    elif isinstance(o, str) and len(o) >= 6 and HANGUL.search(o):
        out.append((path, o))


def collect(stem):
    groups = {}   # 문장 → [(파일, 경로)]
    for p in files(stem):
        found = []
        walk(json.loads(p.read_text(encoding="utf-8")), [], found)
        for path, t in found:
            groups.setdefault(t, []).append((p.name if p.parent.name == "analysis" else "layout/" + p.name, path))
    return [(f"s{i:04d}", t, locs) for i, (t, locs) in enumerate(groups.items())]


def nums(t):
    return sorted(re.findall(r"\d[\d.]*", t.replace(",", "")))


def dump(stem):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = collect(stem)
    lines = ["id\t글자\t위치\t문장"]
    for sid, t, locs in rows:
        where = "/".join(str(x) for x in locs[0][1][:3])
        lines.append(f"{sid}\t{len(t)}\t{where}\t{t.replace(chr(9), ' ').replace(chr(10), ' ⏎ ')}")
    (OUT / f"{stem}_strings.tsv").write_text("\n".join(lines), encoding="utf-8")
    (OUT / f"{stem}_strings.json").write_text(json.dumps({sid: t for sid, t, _ in rows}, ensure_ascii=False), encoding="utf-8")   # id → 덤프 때 원문(apply 기준)
    print(f"[{stem}] 문장 {len(rows)}개 · {sum(len(t) for _, t, _ in rows):,}자 → review/humanize/{stem}_strings.tsv")


def setp(o, path, v):
    for k in path[:-1]:
        o = o[k]
    o[path[-1]] = v


def apply(stem, ef, allow):
    base = json.loads((OUT / f"{stem}_strings.json").read_text(encoding="utf-8"))   # id 는 덤프 때 원문 기준 — 앞 묶음 적용 뒤에도 그대로
    cur = {t: locs for _, t, locs in collect(stem)}
    rows = {sid: (t, cur[t]) for sid, t in base.items() if t in cur}
    edits = json.loads(Path(ef).read_text(encoding="utf-8"))["edits"]
    docs, raw = {}, {}
    for p in files(stem):
        key = p.name if p.parent.name == "analysis" else "layout/" + p.name
        raw[key] = (p, p.read_bytes())
        docs[key] = json.loads(raw[key][1].decode("utf-8"))
    bak = ROOT / "plan/backup_1217_humanize"
    bak.mkdir(parents=True, exist_ok=True)
    for key, (p, b) in raw.items():
        t = bak / key.replace("/", "__")
        if not t.exists():
            t.write_bytes(b)
    ok = skip = 0
    for e in edits:
        sid, new = e["id"], e["new"]
        if sid not in rows:
            print("  없는 id 또는 이미 고친 문장", sid); skip += 1; continue
        old, locs = rows[sid]
        if new == old:
            continue
        if nums(old) != nums(new) and sid not in allow:
            print(f"  숫자 다름 {sid}: {sorted(set(nums(old)) ^ set(nums(new)))}"); skip += 1; continue
        if set(CODE.findall(new)) - set(CODE.findall(old)):
            print(f"  새 품번 {sid}: {set(CODE.findall(new)) - set(CODE.findall(old))}"); skip += 1; continue
        if old.count("[[") != new.count("[["):
            print(f"  강조 표시 [[ ]] 개수 다름 {sid}"); skip += 1; continue
        for key, path in locs:
            setp(docs[key], path, new)
        ok += 1
    for key, (p, b) in raw.items():
        txt = b.decode("utf-8")
        m = re.match(r"\{\r?\n( +)", txt)
        s = json.dumps(docs[key], ensure_ascii=False, indent=len(m.group(1)) if m else 1)
        if "\r\n" in txt:
            s = s.replace("\n", "\r\n")
        if txt.endswith("\n"):
            s += "\r\n" if txt.endswith("\r\n") else "\n"
        p.write_text(s, encoding="utf-8", newline="")
    print(f"[{stem}] 적용 {ok} · 건너뜀 {skip} (원본 백업 plan/backup_1217_humanize/)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "dump":
        for st in a[1:]:
            dump(st)
    elif a[0] == "apply":
        allow = set()
        if "--allow-num" in a:
            i = a.index("--allow-num"); allow = set(a[i + 1].split(",")); del a[i:i + 2]
        apply(a[1], a[2], allow)
