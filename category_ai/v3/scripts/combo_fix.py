"""라벨 조합 이름 교정(12/9) — '<값> 라벨 조합'에서 ×가 빠진 곳을 축 사전(pack internal.axes)으로 판정해 고친다.

- 서로 다른 축의 값이 공백·'·'로 붙어 있으면 ' × '로 잇는다: 'Wellness Standard 라벨 조합' → 'Wellness × Standard 라벨 조합'
- 한 축의 값만 있으면 조합이 아니므로 '라벨'로 쓴다: 'Over 라벨 조합을' → 'Over 라벨을', 'Comfortable·Slim 조합' → 'Comfortable·Slim 라벨'
  (조합으로 → 라벨로: 받침이 ㅂ→ㄹ 이라 '으로'만 바뀐다)
- 사전에 없는 말이 섞이면 고치지 않고 '남김'으로 보고한다(사람이 문맥으로 판정 — 실제 교차 조합 이름을 pack 에서 확인해 쓴다).
- 한글 라이프스타일 이름(아웃도어 등)은 RAW 값으로 바꾼다.
python -X utf8 scripts/combo_fix.py ST… [--dry]
"""
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("analysis/{}.json", "analysis/layout/{}.json", "plan/r53/{}.json", "plan/r55/{}.json", "plan/r56/{}.json")
KO = {"아웃도어": "Outdoor", "웰니스": "Wellness", "스포티브": "Sportive", "올드머니": "Oldmoney", "스트리트": "Street"}
COMBO_RE = re.compile(r"((?:(?<=^)|(?<=[\s(·,]))(?:(?:아웃도어|웰니스|스포티브|올드머니|스트리트) )?[A-Za-z0-9&'][A-Za-z0-9&' .×\-]*(?:·[A-Za-z0-9&' .×\-]+)*)\s?(라벨 조합(?!별)|조합(?!별|의 커브)(?=[은는이가을를에의으\s)·,.]|$))")


def vocab(st):
    pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    V = {}
    for ax in pk["internal"].get("axes") or []:
        for r in ax.get("rows") or []:
            v = str(r.get("value") or "").strip()
            if v and not re.search(r"[가-힣]", v):
                V.setdefault(v, ax.get("key"))
    return V


def cells(st):
    pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    return (((pk["internal"].get("scale") or {}).get("category") or {}).get("cells") or {}).get("rows") or []


def cell_nums(r):
    out = set()
    def add(v):
        if isinstance(v, (int, float)) and v:
            out.add(f"{v:,.0f}" if v >= 100 else f"{v:.1f}")
    for k in ("stor_cy", "sale_cy", "demand", "est_close_st", "st_cy"):
        add(r.get(k))
    for g in (r.get("reg") or {}).values():
        for k in ("stor", "sale", "demand", "st"):
            add(g.get(k))
    return out


def pick_cell(fit, text, C):
    """한 축(핏) 값만 쓴 '라벨 조합' → 실제 라이프스타일 × 핏 칸을 찾는다: ① 문장 숫자가 한 칸의 숫자와 맞으면 그 칸 ② 그 핏 26F 판매의 70% 이상이 한 칸이면 그 칸."""
    cand = [r for r in C if r.get("fit") == fit]
    if not cand:
        return None
    nums = set(re.findall(r"\d[\d,]*(?:\.\d)?", text))
    hit = [r for r in cand if cell_nums(r) & nums]
    if len(hit) == 1:
        return hit[0]["lifestyle"]
    tot = sum(r.get("sale_cy") or 0 for r in cand)
    top = max(cand, key=lambda r: r.get("sale_cy") or 0)
    if tot and (top.get("sale_cy") or 0) / tot >= 0.7:
        return top["lifestyle"]
    return None


def split_vals(span, V):
    """span 을 축 값들로 나눈다. 값 사이 구분자('·' 또는 공백)를 기억한다. 못 나누면 None."""
    toks, i, s = [], 0, span
    keys = sorted(V, key=len, reverse=True)
    while i < len(s):
        if s[i] in " ·":
            i += 1
            continue
        hit = next((k for k in keys if s.startswith(k, i) and (i + len(k) == len(s) or s[i + len(k)] in " ·")), None)
        if not hit:
            return None
        toks.append(hit)
        i += len(hit)
    return toks


def fix_text(t, V, log, C=()):
    def rep(m):
        span, word = m.group(1).strip(), m.group(2)
        if "×" in span or not re.search(r"[A-Za-z가-힣]", span) or re.fullmatch(r"(?:\d{2}[FS](?:\s?RAW)?|RAW|MLB)", span):
            return m.group(0)
        sp2 = span
        for k, v in KO.items():
            sp2 = re.sub(rf"^{k}(?=\s|·|$)", v, sp2)
        toks = split_vals(sp2, V)
        if not toks:
            log.append(("남김", span + " " + word))
            return m.group(0)
        axes = [V[x] for x in toks]
        if "·" in sp2:   # 'A·B' — 같은 축 나열이면 라벨, 'A × B·C × D' 꼴은 사람이 판정
            if len(set(axes)) == 1:
                new = f"{sp2} 라벨"
            else:
                log.append(("남김", span + " " + word)); return m.group(0)
        elif len(toks) == 1:
            ls = pick_cell(toks[0], t, C) if V[toks[0]] == "FIT_INFO1" else None
            new = f"{ls} × {toks[0]} {word}" if ls else f"{toks[0]} 라벨"
        elif len(set(axes)) == len(axes):
            new = " × ".join(toks) + " 라벨 조합"
        else:
            log.append(("남김", span + " " + word)); return m.group(0)
        pre = m.group(0)[: m.group(0).find(m.group(1))]
        log.append(("고침", f"{span} {word} → {new}"))
        return pre + new
    out = COMBO_RE.sub(rep, t)
    return out.replace("라벨으로", "라벨로")


def walk(o, V, log, C=()):
    if isinstance(o, dict):
        return {k: (v if k in ("ref", "evidence", "src", "img", "url", "id", "products", "cites") else walk(v, V, log, C)) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v, V, log, C) for v in o]
    if isinstance(o, str):
        return fix_text(o, V, log, C)
    return o


def main():
    dry = "--dry" in sys.argv
    for st in [x for x in sys.argv[1:] if not x.startswith("--")]:
        V = vocab(st); C = cells(st)
        tot = {"고침": 0, "남김": []}
        for f in FILES:
            p = ROOT / f.format(st)
            if not p.exists():
                continue
            log = []
            d = walk(json.loads(p.read_text(encoding="utf-8")), V, log, C)
            fx = [x for x in log if x[0] == "고침"]
            tot["고침"] += len(fx); tot["남김"] += [x[1] for x in log if x[0] == "남김"]
            if fx and not dry:
                bk = ROOT / "plan/backup_1209_combo" / f.format(st).replace("/", "_")
                bk.parent.mkdir(parents=True, exist_ok=True)
                if not bk.exists():
                    shutil.copy(p, bk)
                p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            for x in fx[:8 if dry else 0]:
                print("  ", f, x[1])
        print(f"{st}: 고침 {tot['고침']} · 남김 {len(tot['남김'])}" + (" — " + " | ".join(sorted(set(tot['남김']))[:8]) if tot["남김"] else ""))


if __name__ == "__main__":
    main()
