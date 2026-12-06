"""라벨·판매 자료 갱신 영향 보고 (12/5) — 분석을 처음부터 다시 쓰지 않고, 바뀐 곳만 다시 분석하기 위한 목록.

python -X utf8 scripts/refresh_diff.py TR_28S --new cache/pack_new/TR_28S.json
  → review/<STEM>_refresh.md : ① 라벨이 바뀐 품번 ② 평균 위/아래가 뒤집힌 라벨값(전체·한국·중국)
                                ③ 분석 글의 근거 숫자 중 값이 바뀐 것(카드별) ④ 새 자료에서 사라진 근거
결론은 이 보고서가 정하지 않는다 — 바뀐 숫자가 닿는 카드는 자료를 다시 보고 분석→결론 순서로 새로 쓴다(사용자 12/5).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_analysis import resolve, walk_evidence, all_numbers  # noqa: E402


def nums(v):
    return sorted(round(x, 1) for x in all_numbers(v, set()))


def axis_flips(old, new):
    out = []
    tod = lambda axes: {a["key"]: {r["value"]: r for r in a.get("rows") or []} for a in axes}
    ao, an = tod(old["internal"]["axes"]), tod(new["internal"]["axes"])
    avo, avn = old["internal"].get("avg") or {}, new["internal"].get("avg") or {}
    for ax, vals in an.items():
        if not isinstance(vals, dict):
            continue
        for v, r in vals.items():
            if not isinstance(r, dict):
                continue
            o = (ao.get(ax) or {}).get(v)
            for key, avk in (("cy_st", "cy_st_avg"), ("kor_st", "kor_st_avg"), ("chn_st", "chn_st_avg")):
                nv, na = r.get(key), avn.get(avk)
                if nv is None or na is None:
                    continue
                if not isinstance(o, dict) or o.get(key) is None:
                    out.append((ax, v, key, None, nv, na, "새로 생김"))
                    continue
                ov, oa = o.get(key), avo.get(avk) or na
                if (ov >= oa) != (nv >= na):
                    out.append((ax, v, key, ov, nv, na, "평균 위/아래 뒤집힘"))
                elif abs(nv - ov) >= 3:
                    out.append((ax, v, key, ov, nv, na, "3%p 이상 변동"))
        for v in (ao.get(ax) or {}):
            if isinstance(vals, dict) and v not in vals:
                out.append((ax, v, "-", None, None, None, "새 자료에 없음(라벨 값 변경)"))
    return out


def label_changes(old, new):
    def m(p):
        d = {}
        for k in ("cy_all", "ly_all", "ny_all"):
            for s in p["internal"]["styles"].get(k) or []:
                d[(k, s["part_cd"])] = s.get("labels") or {}
        return d
    mo, mn = m(old), m(new)
    out = []
    for key, ln in mn.items():
        lo = mo.get(key)
        if lo is None:
            out.append((key, "새 품번", ""))
            continue
        ch = [f"{k}: {lo.get(k)} → {ln.get(k)}" for k in sorted(set(lo) | set(ln)) if lo.get(k) != ln.get(k)]
        if ch:
            out.append((key, "라벨 변경", "; ".join(ch)))
    for key in mo:
        if key not in mn:
            out.append((key, "새 자료에 없음", ""))
    return out


def main(stem, newp, oldp=None):
    an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
    old = json.loads((Path(oldp) if oldp else ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    new = json.loads(Path(newp).read_text(encoding="utf-8"))
    L = [f"# {stem} 자료 갱신 영향 — 바뀐 곳만 다시 분석\n", "결론은 여기서 정하지 않는다. 아래 카드는 새 자료로 분석을 다시 보고 결론을 새로 낸다.\n"]
    lc = label_changes(old, new)
    L.append(f"\n## ① 라벨이 바뀐 품번 {len(lc)}개\n")
    L += [f"- {k[0]} {k[1]} — {t} {d}" for k, t, d in lc]
    fl = axis_flips(old, new)
    L.append(f"\n## ② 라벨값 판매율 변화 {len(fl)}건 (뒤집힘 {sum(1 for x in fl if '뒤집' in x[6])})\n")
    L += [f"- {ax}={v} [{key}] {ov} → {nv} (평균 {na}) — {why}" for ax, v, key, ov, nv, na, why in fl]
    card = {}
    gone = []
    n_ev = 0
    for path, e in walk_evidence(an):
        if not isinstance(e, dict) or e.get("src") != "pack" or not e.get("ref"):
            continue
        n_ev += 1
        ok_o, vo = resolve(old, e["ref"])
        ok_n, vn = resolve(new, e["ref"])
        cp = re.sub(r"\.evidence\[\d+\]$", "", path)
        if not ok_n:
            gone.append((cp, e["ref"], e.get("value")))
        elif ok_o and nums(vo) != nums(vn):
            card.setdefault(cp, []).append((e["ref"], e.get("value"), nums(vn)[:4]))
    L.append(f"\n## ③ 근거 숫자가 바뀐 카드 {len(card)}개 (근거 {n_ev}개 중 {sum(len(v) for v in card.values())}개)\n")
    for cp, lst in sorted(card.items()):
        L.append(f"- **{cp}**")
        L += [f"  - {r}: 글의 값 {v} → 새 값 {nv}" for r, v, nv in lst]
    L.append(f"\n## ④ 새 자료에서 찾을 수 없는 근거 {len(gone)}개\n")
    L += [f"- {cp}: {r} (글의 값 {v})" for cp, r, v in gone]
    out = ROOT / f"review/{stem}_refresh.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"[{stem}] 라벨 변경 품번 {len(lc)} · 라벨값 변화 {len(fl)}(뒤집힘 {sum(1 for x in fl if '뒤집' in x[6])}) · 숫자 바뀐 카드 {len(card)} · 사라진 근거 {len(gone)} → {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[a.index("--new") + 1], a[a.index("--old") + 1] if "--old" in a else None)
