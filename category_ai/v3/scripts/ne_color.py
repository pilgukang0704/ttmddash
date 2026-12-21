"""새 판 컬러 분석 — 26S·25S 컬러별 판매(pack.internal.style_color) + 27S 모델 × 컬러 발주(research/ne/color27_<ITEM>.json) + 시장 컬러.
결과는 review/new/<STEM>_calc.json 의 "color" 키에 붙인다(ne_calc.py 다음에 실행).
판정 기준(라벨값과 같은 틀):
  컬러 계열 — 26S 컬러 단위(스타일 × 컬러) 5개 이상 · 같은 지역 평균과 5%p 이상 · 입고 1위 컬러 단위를 빼도 같은 쪽 · 25S 마감 컬러 단위 3개 이상이면 같은 쪽 = 확실, 반대 = 엇갈림
  라이프스타일 안 컬러 — 컬러 단위 4개 이상 · 같은 칸(라이프스타일·지역) 평균과 8%p 이상
  27S 발주 컬러 비중 — 지역별 27S 발주 비중과 26S 판매 비중의 차이
  모델별 컬러 — 27S 모델의 컬러 중 그 지역 '확실 낮음' 계열(white·black 제외)은 '바꿀 컬러', 그 모델 라이프스타일 안에서 높은 계열이 모델에 없으면 '더할 컬러'
  white·black 비중 — 지역 27S 발주 비중을 26S 판매 비중과 비교(28S 제안 비중 = 26S 판매 비중)
  python scripts/ne_color.py TS_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = ("KOR", "CHN")
RN = {"KOR": "한국", "CHN": "중국"}
CORE = {"white", "black"}


def units(sc, codes, sesn):
    """컬러 단위 목록: (part, family, name, {reg: (stor, sale)})"""
    out = []
    for p in codes:
        s = sc["styles"].get(p)
        if _SN.acc:   # 12/22 ACC: 품번 시즌이 연중(25N·26N)이라 시즌으로 거르지 않고(코드 목록이 이미 그 시즌 스타일), 판매 창 숫자(창 시작 재고 + 창 안 입고, 창 안 판매)를 쓴다
            if not s:
                continue
            for c in s.get("colors") or []:
                w = (c.get("windows") or {}).get(sesn) or {}
                rg = {r: (((w.get(r) or {}).get("open") or 0) + ((w.get(r) or {}).get("stor_in") or 0), (w.get(r) or {}).get("sale") or 0) for r in REG}
                if any(a or b for a, b in rg.values()):
                    out.append(dict(part=p, family=c.get("family") or "other", name=c.get("name"), color_cd=c.get("color_cd"), rg=rg))
            continue
        if not s or s.get("sesn") != sesn:
            continue
        for c in s.get("colors") or []:
            rg = {r: ((c["regions"].get(r) or {}).get("stor", 0) or 0, (c["regions"].get(r) or {}).get("sale", 0) or 0) for r in REG}
            out.append(dict(part=p, family=c.get("family") or "other", name=c.get("name"), color_cd=c.get("color_cd"), rg=rg))
    return out


def rate(us, r):
    st = sum(u["rg"][r][0] for u in us)
    sa = sum(u["rg"][r][1] for u in us)
    return (round(sa * 100 / st, 1) if st else None), st, sa


def judge(cy, ly, r, thr=5, nmin=5):
    avg, tst, tsa = rate(cy, r)
    lavg = rate(ly, r)[0]
    fams = sorted({u["family"] for u in cy})
    res = {}
    for f in fams:
        us = [u for u in cy if u["family"] == f and u["rg"][r][0] > 0]
        if not us:
            continue
        st, s_st, s_sa = rate(us, r)
        top = max(us, key=lambda u: u["rg"][r][0])
        ex = [u for u in us if u is not top]
        ex_st = rate(ex, r)[0] if ex else None
        lus = [u for u in ly if u["family"] == f and u["rg"][r][0] > 0]
        l_st = rate(lus, r)[0] if lus else None
        d = round(st - avg, 1)
        ok = len(us) >= nmin and abs(d) >= thr and ex_st is not None and (ex_st - avg) * d > 0
        if not ok:
            v = "차이 없음"
        elif len(lus) >= 3 and l_st is not None:
            v = "확실" if (l_st - lavg) * d > 0 else "엇갈림"
        else:
            v = f"{_SN.sales}만"
        res[f] = dict(family=f, n=len(us), st=st, diff=d, ex_top_st=ex_st, ly_n=len(lus), ly_st=l_st, stor_pct=round(s_st * 100 / tst, 1) if tst else 0,
                      sale_pct=round(s_sa * 100 / tsa, 1) if tsa else 0, verdict=v, dir="높음" if d > 0 else "낮음")
    return dict(avg=avg, ly_avg=lavg, fam=res)


def main(stem):
    pack = json.loads(((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json").read_text(encoding="utf-8"))
    cf = ROOT / "review/new" / f"{stem}_calc.json"
    calc = json.loads(cf.read_text(encoding="utf-8"))
    item = stem.split("_")[0]
    sc = pack["internal"]["style_color"]
    S = pack["internal"]["styles"]
    lab = lambda s, k: (s.get("labels") or {}).get(k) if isinstance(s.get("labels"), dict) else None
    cy_codes = [s["part_cd"] for s in S["cy_all"]]
    ly_codes = [s["part_cd"] for s in S["ly_all"]]
    LS = {s["part_cd"]: lab(s, "lifestyle") for s in S["cy_all"] + S["ly_all"]}
    IMG = {s["part_cd"]: s.get("img") for s in S["cy_all"]}
    NM = {s["part_cd"]: (s.get("prdt_nm") or "").strip() for s in S["cy_all"]}
    cy, ly = units(sc, cy_codes, f"{_SN.sales}"), units(sc, ly_codes, f"{_SN.ly}")
    out = dict(n_units=len(cy), ly_units=len(ly), region={r: judge(cy, ly, r) for r in REG})
    # 라이프스타일 안 컬러
    life = {}
    for ls in sorted({LS[u["part"]] for u in cy if LS.get(u["part"])}):
        cu = [u for u in cy if LS.get(u["part"]) == ls]
        lu = [u for u in ly if LS.get(u["part"]) == ls]
        d = {}
        for r in REG:
            j = judge(cu, lu, r, thr=8, nmin=4)
            d[r] = dict(avg=j["avg"], hi=[x for x in j["fam"].values() if x["verdict"] in ("확실", f"{_SN.sales}만") and x["dir"] == "높음"],
                        lo=[x for x in j["fam"].values() if x["verdict"] in ("확실", f"{_SN.sales}만") and x["dir"] == "낮음"])
        life[ls] = dict(n=len(cu), **d)
    out["lifestyle"] = life
    # 높은 조합 안 컬러
    comb = []
    for reg_ in ("ALL", "KOR", "CHN"):
        for f in calc["own"]["combos"][reg_]:
            if f["verdict"] != "확실" or f["dir"] != "높음":
                continue
            cu = [u for u in cy if u["part"] in set(f.get("models") or [])]
            rr = "CHN" if reg_ == "ALL" else reg_
            rows = []
            for fam in sorted({u["family"] for u in cu}):
                us = [u for u in cu if u["family"] == fam and u["rg"][rr][0] > 0]
                if len(us) >= 2:
                    rows.append(dict(family=fam, n=len(us), st=rate(us, rr)[0]))
            rows.sort(key=lambda x: -x["st"])
            comb.append(dict(region=reg_, judged_region=rr, name=f["name"], avg=rate(cu, rr)[0], rows=rows))
    out["combos"] = comb
    # 상위 컬러 단위(스타일 × 컬러)
    top = {}
    for r in REG:
        us = [u for u in cy if u["rg"][r][0] >= 1000]
        us.sort(key=lambda u: -(u["rg"][r][1] / u["rg"][r][0]))
        top[r] = [dict(part=u["part"], name=NM.get(u["part"]), color=u["name"], family=u["family"], st=round(u["rg"][r][1] * 100 / u["rg"][r][0], 1),
                       stor=u["rg"][r][0], sale=u["rg"][r][1], img=IMG.get(u["part"]), lifestyle=LS.get(u["part"])) for u in us[:12]]
        low = sorted(us, key=lambda u: u["rg"][r][1] / u["rg"][r][0])[:8]
        top[r + "_low"] = [dict(part=u["part"], name=NM.get(u["part"]), color=u["name"], family=u["family"], st=round(u["rg"][r][1] * 100 / u["rg"][r][0], 1),
                                stor=u["rg"][r][0], sale=u["rg"][r][1], img=IMG.get(u["part"]), lifestyle=LS.get(u["part"])) for u in low]
    out["top_units"] = top
    # 27S 발주 컬러 비중 vs 26S 판매 비중
    c27 = json.loads((ROOT / "research/ne" / f"color27_{item}{_SN.c27_tag}.json").read_text(encoding="utf-8"))["parts"]
    mix = {}
    for r, k in (("KOR", "kor"), ("CHN", "chn")):
        tot = sum(e[k] for l in c27.values() for e in l) or 1
        fam_q = defaultdict(float)
        for l in c27.values():
            for e in l:
                fam_q[e["family"]] += e[k]
        rows = []
        for fam in sorted(set(fam_q) | set(out["region"][r]["fam"])):
            j = out["region"][r]["fam"].get(fam) or {}
            rows.append(dict(family=fam, ord_pct=round(fam_q.get(fam, 0) * 100 / tot, 1), ord_qty=round(fam_q.get(fam, 0)), sale_pct=j.get("sale_pct", 0), st=j.get("st"), verdict=j.get("verdict"), dir=j.get("dir")))
        rows.sort(key=lambda x: -x["ord_pct"])
        mix[r] = rows
    out["mix27"] = mix
    # 모델별 컬러 추천
    per = {}
    for m in calc["models27"]:
        cs = c27.get(m["code"]) or []
        if not cs:
            continue
        rec = {}
        for r, k in (("KOR", "kor"), ("CHN", "chn")):
            mine = [e for e in cs if e[k] > 0]
            if not mine:
                continue
            fam_r = out["region"][r]["fam"]
            lf = (life.get(m["lifestyle"]) or {}).get(r) or {}
            # white·black 은 기본 컬러라 모델에서 빼지 않고, 지역 전체 컬러 비중(mix27)으로 다룬다
            weak = [e for e in mine if e["family"] not in CORE and (fam_r.get(e["family"]) or {}).get("verdict") == "확실" and fam_r[e["family"]]["dir"] == "낮음"]
            hi_l = [x["family"] for x in lf.get("hi", []) if x["verdict"] == "확실" or x["n"] >= 6]
            have = {e["family"] for e in mine}
            add = [f for f in hi_l if f not in have]
            rec[r] = dict(colors=[dict(name=e["name"], family=e["family"], qty=round(e[k])) for e in sorted(mine, key=lambda e: -e[k])],
                          weak=[dict(name=e["name"], family=e["family"], qty=round(e[k])) for e in weak], add=add[:2])
        per[m["code"]] = rec
    out["models"] = per
    # 28S 컬러 물량 = 28S 모델 물량 × (27S 컬러 발주 × 지수) ÷ 같은 모델 합
    #   지수 = 그 지역에서 '확실'로 나온 컬러 계열은 계열 26S 판매율 ÷ 지역 평균, 나머지 1
    rows28 = calc["plan"]["rows"]
    q28, fam27, fam28 = {}, {r: defaultdict(float) for r in REG}, {r: defaultdict(float) for r in REG}
    for p, cs in c27.items():
        if p not in rows28:
            continue
        q28[p] = {}
        for r, k in (("KOR", "kor"), ("CHN", "chn")):
            mine = [e for e in cs if e[k] > 0]
            tot = rows28[p].get(r, 0)
            if not mine or not tot:
                continue
            fr = out["region"][r]["fam"]
            idx = lambda f: (fr[f]["st"] / out["region"][r]["avg"]) if (fr.get(f) or {}).get("verdict") == "확실" else 1.0
            w = [e[k] * idx(e["family"]) for e in mine]
            sw = sum(w)
            q = [int(round(tot * x / sw)) for x in w]
            q[max(range(len(q)), key=lambda i: q[i])] += tot - sum(q)
            q28[p][r] = [dict(color_cd=e["color_cd"], name=e["name"], family=e["family"], q27=round(e[k]), q28=qq, idx=round(idx(e["family"]), 2)) for e, qq in zip(mine, q)]
            for e, qq in zip(mine, q):
                fam27[r][e["family"]] += e[k]
                fam28[r][e["family"]] += qq
    out["plan28"] = q28
    out["fam_plan"] = {r: sorted([dict(family=f, q27=round(fam27[r][f]), q28=fam28[r][f], pct27=round(fam27[r][f] * 100 / (sum(fam27[r].values()) or 1), 1),
                                        pct28=round(fam28[r][f] * 100 / (sum(fam28[r].values()) or 1), 1)) for f in fam27[r]], key=lambda x: -x["q28"]) for r in REG}
    out["index_rule"] = f"{_SN.plan} 컬러 물량 = {_SN.plan} 모델 물량 × ({_SN.base} 컬러 발주 × 지수) ÷ 같은 모델 합. 지수 = 그 지역에서 두 해 모두 확인된('확실') 컬러 계열만 계열 {_SN.sales} 판매율 ÷ 지역 {_SN.sales} 평균, 나머지 계열은 1"
    if not str(sys.argv[1:2]).count("TS_"):
        out["index_rule"] = out["index_rule"].replace("지수", "판매율 배수")   # 12/20 비전문 용어
    # 시장 컬러
    mk = pack.get("market") or {}
    out["market"] = dict(musinsa=((mk.get("musinsa") or {}).get("vlm_dist") or {}).get("vlm_color"),
                         competitors=dict(all=((mk.get("competitors") or {}).get("all_product_weighted") or {}).get("color"),
                                          by_lifestyle={k: v.get("color") for k, v in ((mk.get("competitors") or {}).get("by_lifestyle") or {}).items()}),
                         insta=dict(season=(pack.get("sns") or {}).get("season", {}).get("color"), eng=(pack.get("sns") or {}).get("eng_median_season", {}).get("color")),
                         red=((pack.get("red") or {}).get("season") or {}).get("color"))
    calc["color"] = out
    cf.write_text(json.dumps(calc, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in REG:
        j = out["region"][r]
        print(RN[r], "평균", j["avg"], f"{_SN.ly}", j["ly_avg"], [(f, x["n"], x["st"], x["ly_st"], x["verdict"]) for f, x in sorted(j["fam"].items(), key=lambda kv: -kv[1]["n"])][:12])
        print(f"  {_SN.base_ord} 비중", [(x["family"], x["ord_pct"], x["sale_pct"]) for x in mix[r][:8]])
    for r in REG:
        print(RN[r], f"{_SN.plan} 컬러 물량", [(x["family"], x["pct27"], x["pct28"], x["q28"]) for x in out["fam_plan"][r][:8]])
    print("모델 컬러 추천", sum(1 for v in per.values() for r in v.values() if r["weak"] or r["add"]), "/", len(per))


if __name__ == "__main__":
    main(sys.argv[1])
