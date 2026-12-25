# -*- coding: utf-8 -*-
"""R111: 원고(new/r79/override/analysis/<STEM>.json)와 화면 배치(new/r79/override/layout/<STEM>.json)를 고치는 작업 목록 적용.
화면 파일은 건드리지 않는다. 적용 뒤 총괄이 ne_run_tail.sh 로 화면을 다시 만든다.

analysis/new/fix111/<STEM>.json = {"ops": [...], "report": ["총괄·사용자가 정해야 해서 손대지 않은 것"]}
  {"op":"text","old":"...","new":"...","why":"..."}                       원고·layout 문자열 안의 글자 바꾸기(old 8자 이상, 한 곳 이상 있어야 함)
  {"op":"set","file":"analysis","path":"strategy/portfolio/1","key":"role","old":"정리","new":"핵심","why":"..."}   한 칸 값 바꾸기(old 는 지금 값과 같아야 함. 값은 문자열·숫자·목록 모두 가능)
  {"op":"del","file":"analysis","path":"strategy/portfolio","index":2,"expect":"메가와이드","why":"..."}           목록에서 한 항목 빼기(expect 글자가 그 항목 안에 있어야 함)
  {"op":"delkey","file":"analysis","path":"strategy","key":"price","expect":"...","why":"..."}                        한 칸을 통째로 빼기
file 은 "analysis"(기본) 또는 "layout". path 는 슬래시로 구분하고 목록은 번호. del 은 같은 목록에서 번호가 큰 것부터 적용된다(번호는 적용 전 기준으로 적는다).
기본은 검사만, --apply 로 적용(총괄만)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def node_at(o, path):
    if path in ("", None):
        return o
    for k in path.split("/"):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def walk(o, old, new, c):
    if isinstance(o, str):
        if old in o:
            c[0] += o.count(old)
            return o.replace(old, new)
        return o
    if isinstance(o, dict):
        return {k: walk(v, old, new, c) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v, old, new, c) for v in o]
    return o


def run(stem, apply):
    spec = json.loads((ROOT / "analysis/new/fix111" / f"{stem}.json").read_text(encoding="utf-8"))
    files = {"analysis": ROOT / "new/r79/override/analysis" / f"{stem}.json", "layout": ROOT / "new/r79/override/layout" / f"{stem}.json"}
    D = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in files.items() if p.exists()}
    ops = spec.get("ops") or []
    bad = 0
    dels = sorted([o for o in ops if o["op"] == "del"], key=lambda o: (o.get("file", "analysis"), o["path"], -o["index"]))
    rest = [o for o in ops if o["op"] != "del"]
    for i, o in enumerate(rest + dels):   # 값 바꾸기·글자 바꾸기를 먼저, 빼기를 나중에(번호가 밀리지 않게)
        msg = ""
        try:
            if not o.get("why"):
                raise ValueError("why 없음")
            f = o.get("file", "analysis")
            if o["op"] == "text":
                if len(o["old"]) < 8 or o["old"] == o["new"]:
                    raise ValueError("old 8자 미만이거나 new 와 같음")
                n = 0
                for k in D:
                    c = [0]
                    D[k] = walk(D[k], o["old"], o["new"], c)
                    n += c[0]
                if n == 0:
                    raise ValueError("원고·layout 에 없음")
                msg = f"{n}곳"
            elif o["op"] == "set":
                nd = node_at(D[f], o["path"])
                if nd.get(o["key"]) != o["old"]:
                    raise ValueError(f"지금 값이 old 와 다름: {json.dumps(nd.get(o['key']), ensure_ascii=False)[:80]}")
                nd[o["key"]] = o["new"]
            elif o["op"] == "del":
                lst = node_at(D[f], o["path"])
                it = json.dumps(lst[o["index"]], ensure_ascii=False)
                if o["expect"] not in it:
                    raise ValueError(f"expect 글자가 그 항목에 없음: {it[:80]}")
                del lst[o["index"]]
            elif o["op"] == "delkey":
                nd = node_at(D[f], o["path"])
                it = json.dumps(nd[o["key"]], ensure_ascii=False)
                if o["expect"] not in it:
                    raise ValueError(f"expect 글자가 그 칸에 없음: {it[:80]}")
                del nd[o["key"]]
            else:
                raise ValueError("모르는 op")
        except Exception as e:   # noqa
            bad += 1
            msg = f"✗ {type(e).__name__}: {e}"
        print(f"  [{i}] {o['op']} {o.get('file', '')} {o.get('path', '')} {o.get('key', o.get('index', ''))} {msg or 'ok'} | {str(o.get('old', o.get('expect', '')))[:50]}")
    if bad:
        print(f"✗ {stem}: 고칠 항목 {bad}개")
        return False
    if apply:
        for k, p in files.items():
            if k in D:
                p.write_text(json.dumps(D[k], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{'적용' if apply else '검사 통과'} {stem}: {len(ops)}건 · 보고 {len(spec.get('report') or [])}건")
    return True


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--apply"]
    sys.exit(0 if all([run(s, "--apply" in sys.argv) for s in args]) else 1)
