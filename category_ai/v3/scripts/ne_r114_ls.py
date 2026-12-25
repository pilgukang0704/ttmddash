"""R114 — 라이프스타일 줄 새 문장을 검사하고 적용한다.

입력  analysis/new/fix114/<STEM>.json
      {"life": {"Street": {"head": "새 문장", "basis": "어느 자료의 어느 값으로 썼는지"}, ...},
       "report": ["자료가 모자라 그대로 둔 라이프스타일과 이유"]}
검사  python -X utf8 scripts/ne_r114_ls.py <STEM> [...]
적용  python -X utf8 scripts/ne_r114_ls.py --apply <STEM> [...]     총괄만. 화면 배치·바탕 화면·게시 원본의 같은 글자를 함께 바꾼다.
규칙  (어기면 멈춘다)
  1 첫 문장이 "…때문에, …" 꼴이다(근거 때문에 결론).
  2 숫자는 ne_ls_ctx.py 가 보여 준 숫자만 쓴다. 시즌 표기(26S·27F 등)는 숫자로 치지 않는다.
  3 지금 문장이 "N개에서 M개로"라고 말하면 새 문장도 같은 N개와 M개를 말한다(계획을 바꾸지 않는다).
  4 320자 이하, 괄호 없음, "시장에 많은데 MLB" 틀 문구 없음, 문장 주어로 "MLB는"을 쓰지 않는다.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_ls_ctx import facts, numbers, NUM   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEASON = re.compile(r"\d{2}(?:SS|FW|S|F|N)(?![A-Za-z])")


def variants(s):
    out = []
    for x in (s, json.dumps(s, ensure_ascii=False)[1:-1], html.escape(s, quote=False), html.escape(s)):
        if x not in out:
            out.append(x)
    return out


def check(stem, ls, old, new, fact):
    errs = []
    first = re.split(r"(?<=다\.)\s", new)[0]
    if "때문에, " not in first:
        errs.append("첫 문장에 '때문에, '가 없음")
    if len(new) > 320:
        errs.append(f"{len(new)}자(320자 넘음)")
    if "(" in new or ")" in new:
        errs.append("괄호가 있음")
    if "시장에 많은데 MLB" in new:
        errs.append("틀 문구 '시장에 많은데 MLB'")
    if re.search(r"(^|[.,] )MLB는 ", new):
        errs.append("주어 'MLB는'")
    if re.search(r"[가-힣]다$", new) is None and not new.endswith("다."):
        errs.append("문장이 '…다.'로 끝나지 않음")
    allowed = numbers(fact)
    for tok in NUM.findall(SEASON.sub(" ", new)):
        v = round(float(tok.replace(",", "").rstrip(".")), 4)
        if v not in allowed:
            errs.append(f"자료에 없는 숫자 {tok}")
    m = re.search(r"(\d+)개에서 (\d+)개로", old)
    if m and not (f"{m.group(1)}개" in new and f"{m.group(2)}개" in new):
        errs.append(f"모델 수 {m.group(1)}개 → {m.group(2)}개가 빠짐")
    return errs


def run(stem, apply):
    fp = ROOT / "analysis/new/fix114" / f"{stem}.json"
    if not fp.exists():
        print(f"-- {stem}: 작업 파일 없음")
        return False
    spec = json.loads(fp.read_text(encoding="utf-8"))
    F = facts(stem)
    lp = ROOT / "new/r79/override/layout" / f"{stem}.json"
    L = json.loads(lp.read_text(encoding="utf-8"))
    files = [ROOT / "new/r79" / f"{stem}_r84.html", ROOT / "new/r79" / f"{stem}.html"]
    texts = {f: f.read_text(encoding="utf-8") for f in files if f.exists()}
    orig = dict(texts)   # 찾기 검사는 바꾸기 전 글자로 한다(두 라이프스타일의 옛 문장이 같을 때 앞 줄이 뒤 줄을 지우지 않게)
    shared = {}
    for ls_ in (spec.get("life") or {}):
        if ls_ in F:
            shared[F[ls_]["지금 문장"]] = shared.get(F[ls_]["지금 문장"], 0) + 1
    ok, n = True, 0
    for ls, v in (spec.get("life") or {}).items():
        if ls not in F:
            print(f"!! {stem} {ls}: 화면에 없는 라이프스타일"); ok = False; continue
        old, new = F[ls]["지금 문장"], v["head"].strip()
        if old == new:
            continue
        errs = check(stem, ls, old, new, F[ls])
        r84 = files[0]
        if not any(x in orig[r84] for x in variants(old)):
            errs.append("게시 원본 화면에서 지금 문장을 찾지 못함")
        if errs:
            print(f"!! {stem} {ls}: " + " / ".join(errs)); ok = False; continue
        n += 1
        if apply:
            olds = [old] + ([F[ls]["배치 파일의 옛 문장(화면에는 안 나옴)"]] if "배치 파일의 옛 문장(화면에는 안 나옴)" in F[ls] else [])
            L["ui"]["v47"]["life"][ls]["head"] = new
            for f in texts:
                for o_ in olds:
                    for a, b in zip(variants(o_), variants(new)):
                        # 먼저 "<라이프스타일>": {"head": "<옛 문장>" 자리를 바꾼다
                        for sep in (': {"head": "', ':{"head":"'):
                            key = json.dumps(ls, ensure_ascii=False) + sep
                            texts[f] = texts[f].replace(key + a, key + b)
                        if shared.get(o_, 1) == 1:   # 옛 문장이 한 라이프스타일에만 있을 때만 나머지 자리도 바꾼다
                            texts[f] = texts[f].replace(a, b)
    todo = [ls for ls in F if ls not in (spec.get("life") or {})]
    if apply and ok:
        lp.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding="utf-8")
        for f, t in texts.items():
            f.write_text(t, encoding="utf-8")
    print(f"{'ok' if ok else 'XX'} {stem}: 바꿀 문장 {n}개" + (f" · 안 쓴 라이프스타일 {todo}" if todo else "") + (" · 적용함" if apply and ok else ""))
    return ok


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--apply"]
    res = [run(s, "--apply" in sys.argv) for s in args]
    sys.exit(0 if all(res) else 1)
