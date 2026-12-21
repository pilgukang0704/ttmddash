"""12/18 R78 — 이너 라벨 확인표. 라벨값마다 '큰 모델 영향'과 '라이프스타일·핏 안에서도 같은 방향인지'를 계산해
pack["internal"]["inner_check"] 에 넣고 review/inner/<STEM>_check.md 를 쓴다(판정은 사람이 이 표를 보고 한다).

값마다 담는 것:
  n · st · kor_st · chn_st          — 26S 모델 수와 판매율(전체·한국·중국, 입고 대비 판매 합계)
  top · top_stor_pct                — 입고가 가장 많은 모델과 그 모델이 그 값 입고에서 차지하는 비중(%)
  ex_top_st · ex_top_kor_st · ex_top_chn_st — 그 모델을 뺀 판매율
  median_st                         — 모델별 판매율 중앙값
  life / fit                        — 라이프스타일·핏 칸별 {값: [모델 수, 판매율, 그 칸 평균 판매율]} (모델 3개 이상 칸만)
  same_dir_life / same_dir_fit      — 그 칸들 중 '칸 평균보다 높음/낮음' 방향이 전체 방향과 같은 칸 수 / 칸 수
  ly_cl_st · ny_n                   — 25S 마감 판매율 · 27S 발주 모델 수(pack axes 에서 그대로)

  python scripts/inner_check.py TS_28S
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = [
    ("기본 축", ["lifestyle", "FIT_INFO1"]),
    ("A 그래픽", ["GRAPHIC", "GRAPHIC_DETAIL", "GFX_SIZE", "GFX_POS"]),
    ("B 원단 무게·촉감", ["WEIGHT_GROUP", "FB_BAND", "PRDT_WEIGHT", "FINISHING_G", "FABRIC_BLEND", "SHEER"]),
    ("C 조직·신축", ["WEAVE", "STRECH"]),
    ("D 기능", ["FUNCTION_G"]),
    ("E 형태", ["TYPE", "NECK_TYPE"]),
    ("입력 보완", ["WASHED"]),
]
SKIP = {"TBA", "", None}


def st_of(ss, reg=None):
    if reg:
        a = sum(((s.get("reg") or {}).get(reg) or {}).get("sale", 0) for s in ss)
        b = sum(((s.get("reg") or {}).get(reg) or {}).get("stor", 0) for s in ss)
    else:
        a = sum(s.get("sale") or 0 for s in ss)
        b = sum(s.get("stor") or 0 for s in ss)
    return round(a * 100 / b, 1) if b else None


def main():
    stem = sys.argv[1]
    pf = ROOT / "packs" / f"{stem}.json"
    pack = json.loads(pf.read_text(encoding="utf-8"))
    S = [s for s in pack["internal"]["styles"]["cy_all"] if (s.get("stor") or 0) > 0]
    AX = {a["key"]: a for a in pack["internal"]["axes"]}
    avg = st_of(S)
    cells = {}
    for dim in ("lifestyle", "FIT_INFO1"):
        g = defaultdict(list)
        for s in S:
            g[s["labels"].get(dim)].append(s)
        cells[dim] = {k: v for k, v in g.items() if k not in SKIP}
    out = {"avg_st": avg, "groups": {g: ks for g, ks in GROUPS}, "axes": {}}
    md = [f"# {stem} 이너 라벨 확인표 (26S 마감 · TS 평균 판매율 {avg}%)", "",
          "열: 26S 모델 수 · 판매율(전체/한국/중국) · 25S 마감 · 1위 입고 모델과 비중 · 그 모델 뺀 판매율(전체/한국/중국) · 모델별 중앙값 · "
          "라이프스타일 칸 중 같은 방향 · 핏 칸 중 같은 방향 · 27S 발주 모델 수", ""]
    for gname, keys in GROUPS:
        md.append(f"## {gname}")
        for k in keys:
            if k not in AX:
                continue
            rows = {r["value"]: r for r in AX[k]["rows"]}
            g = defaultdict(list)
            for s in S:
                g[s["labels"].get(k)].append(s)
            res = {}
            md.append(f"\n### {k} ({AX[k].get('name')})\n")
            md.append("| 값 | 26S 모델 | 판매율 전체/한국/중국 | 25S 마감 | 1위 모델(입고 비중) | 1위 뺀 전체/한국/중국 | 중앙값 | 라이프스타일 같은 방향 | 핏 같은 방향 | 27S 모델 |")
            md.append("|---|---:|---|---:|---|---|---:|---|---|---:|")
            for v, ss in sorted(g.items(), key=lambda x: -len(x[1])):
                if v in SKIP or len(ss) < 3:
                    continue
                top = max(ss, key=lambda s: s.get("stor") or 0)
                ex = [s for s in ss if s is not top]
                tot_stor = sum(s.get("stor") or 0 for s in ss)
                st = st_of(ss)
                up = st is not None and avg is not None and st >= avg
                r = dict(n=len(ss), st=st, kor_st=st_of(ss, "KOR"), chn_st=st_of(ss, "CHN"),
                         top=top["part_cd"], top_nm=top.get("prdt_nm"), top_stor_pct=round((top.get("stor") or 0) * 100 / tot_stor, 1) if tot_stor else None,
                         ex_top_st=st_of(ex), ex_top_kor_st=st_of(ex, "KOR"), ex_top_chn_st=st_of(ex, "CHN"),
                         median_st=round(statistics.median([s.get("st") or 0 for s in ss]), 1),
                         ly_cl_st=(rows.get(v) or {}).get("ly_cl_st"), ny_n=(rows.get(v) or {}).get("ny_n"))
                for dim, tag in (("lifestyle", "life"), ("FIT_INFO1", "fit")):
                    d, same, tot = {}, 0, 0
                    for cv, cs in cells[dim].items():
                        inn = [s for s in cs if s["labels"].get(k) == v]
                        if len(inn) < 3 or len(inn) == len(cs):
                            continue
                        a1, a0 = st_of(inn), st_of(cs)
                        d[cv] = [len(inn), a1, a0]
                        tot += 1
                        same += int((a1 >= a0) == up)
                    r[tag] = d
                    r[f"same_dir_{tag}"] = [same, tot]
                res[v] = r
                md.append(f"| {v} | {r['n']} | {r['st']}/{r['kor_st']}/{r['chn_st']} | {r['ly_cl_st']} | {r['top']} ({r['top_stor_pct']}%) | "
                          f"{r['ex_top_st']}/{r['ex_top_kor_st']}/{r['ex_top_chn_st']} | {r['median_st']} | "
                          f"{r['same_dir_life'][0]}/{r['same_dir_life'][1]} | {r['same_dir_fit'][0]}/{r['same_dir_fit'][1]} | {r['ny_n']} |")
            out["axes"][k] = res
        md.append("")
    # 12/18: 지역 × 시즌 교차 — 라이프스타일(또는 핏) 칸 안에서 라벨값별 한국·중국 판매율(26S, 25S 마감)과 27S 모델 수
    LY = pack["internal"]["styles"].get("ly_all") or []
    NY = pack["internal"]["styles"].get("ny_all") or []

    def cl(ss, reg):
        a = sum(((x.get("reg") or {}).get(reg) or {}).get("cl_sale", 0) for x in ss)
        b = sum(((x.get("reg") or {}).get(reg) or {}).get("cl_stor", 0) for x in ss)
        return round(a * 100 / b, 1) if b else None

    def pack_cell(c, l, n):
        return dict(n=len(c), st=st_of(c), kor_st=st_of(c, "KOR"), chn_st=st_of(c, "CHN"),
                    ly_n=len(l), ly_kor_st=cl(l, "KOR"), ly_chn_st=cl(l, "CHN"), ny_n=len(n))
    cross = {"ALL": {}}
    for k in out["axes"]:
        for v in out["axes"][k]:
            cross["ALL"].setdefault(k, {})[v] = pack_cell([x for x in S if x["labels"].get(k) == v], [x for x in LY if (x.get("labels") or {}).get(k) == v],
                                                          [x for x in NY if (x.get("labels") or {}).get(k) == v])
    for dim in ("lifestyle", "FIT_INFO1"):
        for cv in cells[dim]:
            for k in out["axes"]:
                for v in out["axes"][k]:
                    c = [x for x in S if x["labels"].get(dim) == cv and x["labels"].get(k) == v]
                    if len(c) < 3:
                        continue
                    l_ = [x for x in LY if (x.get("labels") or {}).get(dim) == cv and (x.get("labels") or {}).get(k) == v]
                    n_ = [x for x in NY if (x.get("labels") or {}).get(dim) == cv and (x.get("labels") or {}).get(k) == v]
                    cross.setdefault(cv, {}).setdefault(k, {})[v] = pack_cell(c, l_, n_)
    out["cross"] = cross
    out["ly_avg"] = dict(kor_st=cl(LY, "KOR"), chn_st=cl(LY, "CHN"))
    pack["internal"]["inner_check"] = out
    pf.write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
    od = ROOT / "review" / "inner"
    od.mkdir(parents=True, exist_ok=True)
    (od / f"{stem}_check.md").write_text("\n".join(md), encoding="utf-8")
    print(stem, "축", len(out["axes"]), "→", od / f"{stem}_check.md")


if __name__ == "__main__":
    main()
