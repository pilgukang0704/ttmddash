"""12/18 R78 — 이너 라벨 복합 분석. 사용자가 O 표시한 컬럼끼리 2개·3개 조합을 모두 만들어
26S 판매율이 TS 평균과 크게 다르고, 입고 1위 모델을 빼도 같은 방향이며, 25S 마감에서도 같은 방향인 조합을 고른다.
pack["internal"]["inner_combo"] 와 review/inner/<STEM>_combo.md 를 쓴다.

  python scripts/inner_combo.py TS_28S
기준: 26S 모델 4개 이상 · 입고 1위 모델 비중 70% 미만 · |판매율 − TS 평균| ≥ 6%p · 입고 1위 뺀 판매율도 같은 쪽
      25S 마감 같은 조합 모델 3개 이상이면 두 해 비교(같은 쪽 = '두 해 확인', 반대 = 제외), 3개 미만이면 '26S만'
      같은 모델 묶음을 가리키는 조합은 컬럼 수가 적은 것 하나만 남긴다.
"""
from __future__ import annotations
import itertools, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLS = {"TS": ["GRAPHIC", "GRAPHIC_DETAIL", "GFX_SIZE", "GFX_POS", "FINISHING_G", "WEIGHT_GROUP", "FABRIC_BLEND", "SHEER", "WEAVE", "STRECH", "FUNCTION_G", "TYPE"]}
SKIP = {"TBA", "", None, "X", "기능 없음", "위치 미표기", "미입력"}
FAM = {"GRAPHIC": "그래픽", "GRAPHIC_DETAIL": "그래픽", "GFX_SIZE": "그래픽", "GFX_POS": "그래픽", "WEIGHT_GROUP": "무게", "PRDT_WEIGHT": "무게",
       "FINISHING_G": "후가공", "FABRIC_BLEND": "혼용", "SHEER": "비침", "WEAVE": "조직", "STRECH": "신축", "FUNCTION_G": "기능", "TYPE": "형태"}
NOSKIP_X = {"STRECH"}   # Stretch X 는 값으로 본다


def st(ss, reg=None, cl=False):
    ks = ("cl_sale", "cl_stor") if cl else ("sale", "stor")
    if reg:
        a = sum(((s.get("reg") or {}).get(reg) or {}).get(ks[0], 0) for s in ss); b = sum(((s.get("reg") or {}).get(reg) or {}).get(ks[1], 0) for s in ss)
    else:
        a = sum((s.get(ks[0]) or 0) for s in ss); b = sum((s.get(ks[1]) or 0) for s in ss)
    return round(a * 100 / b, 1) if b else None


def main():
    stem = sys.argv[1]; item = stem.split("_")[0]
    pf = ROOT / "packs" / f"{stem}.json"; pack = json.loads(pf.read_text(encoding="utf-8"))
    I = pack["internal"]; S = [s for s in I["styles"]["cy_all"] if (s.get("stor") or 0) > 0]
    LY = I["styles"].get("ly_all") or []; NY = I["styles"].get("ny_all") or []
    for s in LY:   # 25S 마감 판매율 = cl_sale/cl_stor
        if "cl_sale" not in s:
            s["cl_sale"] = sum(((s.get("reg") or {}).get(r) or {}).get("cl_sale", 0) for r in ("KOR", "CHN")); s["cl_stor"] = sum(((s.get("reg") or {}).get(r) or {}).get("cl_stor", 0) for r in ("KOR", "CHN"))
    cols = [c for c in COLS.get(item, []) if any(c in (s.get("labels") or {}) for s in S)]
    avg, lavg = st(S), st(LY, cl=True)
    from collections import Counter
    big = {(c, v) for c in cols for v, k in Counter((s.get("labels") or {}).get(c) for s in S).items() if k >= 0.6 * len(S)}   # 모델 60% 이상이 가진 값(SR-Lv2·Single Jersey·Short Sleeve)은 조합에 넣어도 뜻이 없음
    ok = lambda c, v: (c, v) not in big and (v not in SKIP or (c in NOSKIP_X and v == "X"))
    lab = lambda s, c: (s.get("labels") or {}).get(c)
    found, seen = [], {}
    for r in (2, 3):
        for cs in itertools.combinations(cols, r):
            if len({FAM.get(c, c) for c in cs}) < r: continue   # 같은 묶음(그래픽 4개·무게 2개)끼리는 조합하지 않음
            groups = {}
            for s in S:
                vs = tuple(lab(s, c) for c in cs)
                if all(ok(c, v) for c, v in zip(cs, vs)):
                    groups.setdefault(vs, []).append(s)
            for vs, ss in groups.items():
                if len(ss) < 4: continue
                tot = sum(s["stor"] for s in ss); top = max(ss, key=lambda s: s["stor"]); tp = top["stor"] * 100 / tot
                if tp >= 70: continue
                a = st(ss); ex = st([s for s in ss if s is not top]); d = a - avg
                if abs(d) < 6 or (ex - avg) * d <= 0: continue
                key = frozenset(s["part_cd"] for s in ss)
                if key in seen: continue
                ly = [s for s in LY if all(lab(s, c) == v for c, v in zip(cs, vs))]
                ny = [s for s in NY if all(lab(s, c) == v for c, v in zip(cs, vs))]
                la = st(ly, cl=True) if len(ly) >= 3 else None
                if la is not None and (la - lavg) * d <= 0: continue
                seen[key] = 1
                rest = {}   # 27S: 나머지 컬럼 값이 같은 모델이 이 컬럼에 어떤 값을 가졌는지(조합이 27S에 왜 줄었는지 보려고)
                for i, c in enumerate(cs):
                    m = [s for s in NY if all(lab(s, c2) == v2 for j, (c2, v2) in enumerate(zip(cs, vs)) if j != i)]
                    rest[c] = dict(n=len(m), dist=dict(Counter(lab(s, c) or "미입력" for s in m).most_common(4)))
                found.append(dict(cols=list(cs), vals=list(vs), name=" × ".join(("Stretch " + v) if c == "STRECH" else v for c, v in zip(cs, vs)), n=len(ss), st=a, kor_st=st(ss, "KOR"), chn_st=st(ss, "CHN"),
                                  ex_top_st=ex, top=top["part_cd"], top_stor_pct=round(tp, 1), ly_n=len(ly), ly_cl_st=la, ny_n=len(ny),
                                  diff=round(d, 1), both=la is not None, models=sorted(key), ny_rest=rest))
    # 하위 조합이 이미 같은 결론이면 3개 조합은 차이가 더 클 때만 남김
    found.sort(key=lambda x: (not x["both"], -abs(x["diff"])))
    keep = []
    for f in found:
        sub = [k for k in keep if set(zip(k["cols"], k["vals"])) <= set(zip(f["cols"], f["vals"])) and (k["diff"] > 0) == (f["diff"] > 0)]
        if sub and abs(f["diff"]) - max(abs(k["diff"]) for k in sub) < 5: continue
        ms = set(f["models"])
        if any(len(ms & set(k["models"])) / len(ms | set(k["models"])) >= 0.75 and (k["diff"] > 0) == (f["diff"] > 0) for k in keep): continue   # 거의 같은 모델 묶음
        keep.append(f)
    out = dict(avg_st=avg, ly_avg_st=lavg, cols=cols, rule="26S 모델 4개 이상 · 입고 1위 비중 70% 미만 · 평균과 6%p 이상 차이 · 입고 1위 빼도 같은 쪽 · 25S 같은 조합 3개 이상이면 같은 쪽",
               up=[f for f in keep if f["diff"] > 0], down=[f for f in keep if f["diff"] < 0])
    I["inner_combo"] = out
    pf.write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# {stem} 이너 라벨 조합 (TS 26S 평균 {avg}% · 25S 마감 평균 {lavg}%)", "", out["rule"], ""]
    for t, L in (("평균 이상", out["up"]), ("평균 이하", out["down"])):
        md += [f"## {t} {len(L)}개", "", "| 조합 | 컬럼 | 26S 모델 | 26S 판매율 전체/한국/중국 | 1위 뺀 | 25S 마감(모델) | 27S 모델 |", "|---|---|---:|---|---:|---|---:|"]
        md += [f"| {f['name']} | {'·'.join(f['cols'])} | {f['n']} | {f['st']}/{f['kor_st']}/{f['chn_st']} | {f['ex_top_st']} | {f['ly_cl_st']}({f['ly_n']}) | {f['ny_n']} |" for f in L]
        md.append("")
    od = ROOT / "review" / "inner"; od.mkdir(parents=True, exist_ok=True); (od / f"{stem}_combo.md").write_text("\n".join(md), encoding="utf-8")
    print(stem, "cols", len(cols), "up", len(out["up"]), "down", len(out["down"]), "both", sum(f["both"] for f in keep))


if __name__ == "__main__":
    main()
