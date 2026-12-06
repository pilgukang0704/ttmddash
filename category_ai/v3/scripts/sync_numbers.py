"""팩 갱신 후 숫자 맞추기 (12/5) — 근거(evidence)의 값이 팩과 다를 때, 그 카드 글 속 같은 숫자를 새 값으로 바꾼다.

python -X utf8 scripts/sync_numbers.py TR_28S [--dry]
  → review/<STEM>_sync.txt 에 바꾼 곳 기록. 결론 문장은 고정하지 않는다: 기록을 보고 방향이 바뀐 카드는 분석→결론을 다시 쓴다.
규칙: 값이 소수 한 자리 반올림 차이(0.05 이하)면 그대로 둔다. 글 속 숫자는 앞뒤가 숫자가 아닌 곳만 바꾼다(1,234 형식 포함).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_analysis import resolve, walk_evidence  # noqa: E402

SKIP = {"evidence", "cites", "images", "ref_market", "styles", "labels"}


def fnum(x):
    try:
        return float(str(x).replace(",", "").replace("%", "").strip())
    except ValueError:
        return None


def fmt(new, old_s):
    old_s = str(old_s)
    dec = len(old_s.split(".")[1]) if "." in old_s else 0
    s = f"{new:,.{dec}f}" if "," in old_s else f"{new:.{dec}f}"
    return s


def get(a, path):
    o = a
    for i, k in re.findall(r"\[(\d+)\]|\.([^.\[]+)", path):
        o = o[int(i)] if i else o[k]
    return o


def sub_text(o, mp, log, where):
    """mp = {옛 숫자 글자: 새 숫자 글자} — 한 번에 바꾼다(바꾼 값을 다시 바꾸지 않게)."""
    pat = re.compile(r"(?<![\d.,])(" + "|".join(re.escape(k) for k in sorted(mp, key=len, reverse=True)) + r")(?![\d])")
    def one(v, w):
        t = pat.sub(lambda m: mp[m.group(1)], v)
        if t != v:
            log.append(f"  {w}: {v[:70]} → {t[:70]}")
        return t
    if isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP:
                continue
            if isinstance(v, str):
                o[k] = one(v, f"{where}.{k}")
            else:
                sub_text(v, mp, log, f"{where}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str):
                o[i] = one(v, f"{where}[{i}]")
            else:
                sub_text(v, mp, log, f"{where}[{i}]")


def main(stem, dry=False):
    ap = ROOT / f"analysis/{stem}.json"
    a = json.loads(ap.read_text(encoding="utf-8"))
    pk = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    log, n, cards = [], 0, {}
    for path, e in list(walk_evidence(a)):
        if not isinstance(e, dict) or e.get("src") != "pack" or not e.get("ref"):
            continue
        ok, v = resolve(pk, e["ref"])
        ov = fnum(e.get("value"))
        if not ok or not isinstance(v, (int, float)) or ov is None or abs(ov - v) <= 0.051:
            continue
        olds = str(e.get("value")).replace("%", "").strip()
        news = fmt(v, olds)
        card = re.sub(r"\.evidence\[\d+\]$", "", path)
        log.append(f"{card} {e['ref']}: {olds} → {news}")
        e["value"] = news
        n += 1
        mp = cards.setdefault(card, {})
        variants = {olds}
        if "," not in olds and (fnum(olds) or 0) >= 1000 and "." not in olds:
            variants.add(f"{int(fnum(olds)):,}")
        for vs in variants:
            nv = fmt(v, vs)
            if vs in mp and mp[vs] != nv:
                mp[vs] = None   # 같은 카드에서 같은 숫자가 두 값으로 가야 함 → 손으로
                log.append(f"  !! {card}: '{vs}' 가 {nv} 와 다른 값 둘로 가야 함 — 글은 손으로 고칠 것")
            elif vs not in mp:
                mp[vs] = nv
    for card, mp in cards.items():
        mp = {k: v for k, v in mp.items() if v and k != v}
        if not mp:
            continue
        try:
            c = get(a, card)
        except (KeyError, IndexError, TypeError):
            continue
        sub_text(c, mp, log, card)
    out = ROOT / f"review/{stem}_sync.txt"
    out.write_text("\n".join(log), encoding="utf-8")
    if not dry:
        ap.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{stem}] 근거 값 {n}개 갱신{' (dry)' if dry else ''} → {out}")


if __name__ == "__main__":
    main(sys.argv[1], "--dry" in sys.argv)
