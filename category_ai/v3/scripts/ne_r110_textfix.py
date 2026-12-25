"""R110 본문 글자 고치기 — 분석 원고와 게시 화면에서 같은 글자를 같은 값으로 바꾼다.

입력  analysis/new/fix110/<STEM>.json
      {"fixes": [{"old": "원고에 있는 글자 그대로", "new": "바꿀 글자", "why": "근거(자료 묶음 경로와 값, 또는 계획 값)", "kind": "숫자|지역 표기|옛 계획|출처 표기"}],
       "head": {"old": "...", "new": "...", "why": "..."}   # 핵심 인사이트 첫 줄(선택) — 총괄이 따로 반영
       "ask": ["총괄이 판단할 것"]}
대상  new/r79/override/analysis/<STEM>.json (문자열 값만) · new/r79/<STEM>_r84.html · site_round/presentations/<STEM>_summary.html
사용  python -X utf8 scripts/ne_r110_textfix.py <STEM> [...]            # 검사만(쓰지 않음)
      python -X utf8 scripts/ne_r110_textfix.py --apply <STEM> [...]    # 적용(총괄만)
규칙  old는 8자 이상, 원고 문자열 안에 있어야 하고, 화면 파일에도 한 번 이상 있어야 한다. 같은 old가 뜻이 다른 곳까지 바꾸지 않게 앞뒤 글자를 넉넉히 넣는다.
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def walk_replace(o, old, new, cnt):
    if isinstance(o, str):
        if old in o:
            cnt[0] += o.count(old)
            return o.replace(old, new)
        return o
    if isinstance(o, dict):
        return {k: walk_replace(v, old, new, cnt) for k, v in o.items()}
    if isinstance(o, list):
        return [walk_replace(v, old, new, cnt) for v in o]
    return o


def variants(s):
    v = [s, json.dumps(s, ensure_ascii=False)[1:-1], html.escape(s, quote=False), html.escape(s)]
    out = []
    for x in v:
        if x not in out:
            out.append(x)
    return out


def run(stem, apply):
    fp = ROOT / "analysis/new/fix110" / f"{stem}.json"
    spec = json.loads(fp.read_text(encoding="utf-8"))
    ap = ROOT / "new/r79/override/analysis" / f"{stem}.json"
    hp = ROOT / "new/r79" / f"{stem}_r84.html"
    pp = ROOT / "site_round/presentations" / f"{stem}_summary.html"
    a = json.loads(ap.read_text(encoding="utf-8"))
    h = hp.read_text(encoding="utf-8")
    p = pp.read_text(encoding="utf-8") if pp.exists() else ""
    lp = ROOT / "new/r79/override/layout" / f"{stem}.json"   # 화면에만 있는 한국·중국 문장의 원천(있으면 함께 바꾼다)
    lay = json.loads(lp.read_text(encoding="utf-8")) if lp.exists() else None
    bad = 0
    for i, f in enumerate(spec.get("fixes") or []):
        old, new = f["old"], f["new"]
        msg = []
        if f.get("path"):   # 8자 미만 숫자 칸: 원고 경로(예 "situation/points/0/numbers/1")의 객체 안에서 key 값을 바꾼다. 화면에서는 그 객체를 JSON으로 적은 글자를 찾아 바꾼다
            node = a
            for k in f["path"].split("/"):
                node = node[int(k)] if isinstance(node, list) else node[k]
            key = f["key"]
            if node.get(key) != old or not f.get("why"):
                msg.append(f"경로의 {key} 값이 old와 다름({node.get(key)!r})")
                hn = pn = 0
            else:
                before = dict(node)
                node[key] = new
                hn = pn = done = 0
                for sep in ((", ", ": "), (",", ":")):
                    so, sn = (json.dumps(x, ensure_ascii=False, separators=sep) for x in (before, node))
                    done += h.count(sn)   # 화면이 이미 새 값인 경우(옛 화면 고침 표가 먼저 바꿔 둔 곳)
                    hn += h.count(so)
                    h = h.replace(so, sn)
                    pn += p.count(so)
                    p = p.replace(so, sn)
                if hn == 0 and done == 0:
                    msg.append("화면에서 그 객체를 못 찾음")
                elif hn == 0:
                    hn = f"0(이미 새 값 {done})"
            bad += bool(msg)
            print(f"  [{i}] 경로 {f['path']}.{key} · 화면 {hn} · 발표본 {pn} {'✗ ' + ' / '.join(msg) if msg else 'ok'} | {old!r} → {new!r}")
            continue
        if len(old) < 8 or old == new or not f.get("why"):
            msg.append("old 8자 미만·old와 new 같음·why 없음 중 하나")
        c = [0]
        a = walk_replace(a, old, new, c)
        lc = [0]
        if lay is not None:
            lay = walk_replace(lay, old, new, lc)
        where = f.get("where")   # "screen": 원고에 없고 화면(layout)에만 있는 문장 · "manuscript": 화면에는 이미 없고 원고에만 남은 문장
        hn = pn = 0
        for vo, vn in zip(variants(old), variants(new)):
            hn += h.count(vo)
            h = h.replace(vo, vn)
            pn += p.count(vo)
            p = p.replace(vo, vn)
        if c[0] == 0 and where != "screen":
            msg.append("원고에 없음")
        if hn == 0 and where != "manuscript":
            msg.append("화면에 없음")
        bad += bool(msg)
        print(f"  [{i}] 원고 {c[0]} · 화면 {hn} · 발표본 {pn} · layout {lc[0]} {'✗ ' + ' / '.join(msg) if msg else 'ok'} | {old[:46]} → {new[:46]}")
    if bad:
        print(f"✗ {stem}: 고칠 항목 {bad}개")
        return False
    if apply:
        ap.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
        hp.write_text(h, encoding="utf-8")
        if lay is not None:
            lp.write_text(json.dumps(lay, ensure_ascii=False, indent=1), encoding="utf-8")
        if p:
            pp.write_text(p, encoding="utf-8")
    print(f"{'적용' if apply else '검사 통과'} {stem}: {len(spec.get('fixes') or [])}건" + (f" · 첫 줄 제안 있음" if spec.get("head") else "") + (f" · 총괄 판단 {len(spec.get('ask') or [])}건" if spec.get("ask") else ""))
    return True


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--apply"]
    ok = all([run(s, "--apply" in sys.argv) for s in args])
    sys.exit(0 if ok else 1)
