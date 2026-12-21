"""카테고리별 라벨 컬럼 점수표 (12/21, NE_ROLLOUT_PLAN 3단계). Snowflake SELECT 만.

라벨 엑셀(이너라벨링값.xlsx)에 O 표시가 없는 품목의 분석 컬럼을 데이터로 고른다.
  1. 실제 값 채움률 — TBA·빈칸·'-' 같은 자리 채움 값은 뺀다
  2. 값 다양성 — 모델 3개 이상인 값이 2개 이상, 한 값이 90% 이상이면 정보 없음
  3. 판매율 차이 — 26S 값별 판매율(판매÷입고) 1위와 꼴찌의 차이(%p), 전체·한국·중국 중 가장 큰 차이(지역은 값마다 그 지역 입고 모델 3개 이상 · 차이 12%p 이상일 때만)
  5. 같은 방식으로 스타일을 나누는 칸(90% 이상 일치)은 차이가 큰 칸 하나만 쓴다
  0. 다른 칸 값 — 라이프스타일 이름·원단 조직 이름이 들어간 칸(PT DETAIL1·GRAPHIC_DETAIL)은 뺀다
  4. 25S 마감에서도 1위 값이 25S 평균보다 높은가 · 입고 1위 모델을 빼도 1위 값이 평균보다 높은가
쓰기 기준: 채움 70% 이상 · 값 2개 이상 · 쏠림 90% 미만 · 차이 8%p 이상. 라이프스타일·핏은 항상 쓴다.

사용: python ne_label_pick.py WP_28S SM_28S ...  → plan/label_pick.json 갱신 + 표 출력
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json, re, sys
from collections import defaultdict
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V3.parents[1] / "hub"))
CAND = ["GRAPHIC", "GRAPHIC_DETAIL", "TYPE", "FB_WEIGHT", "WEAVE", "DENIER_YARN", "RA", "STRECH", "FINISHING", "WASHED",
        "FUNCTION", "SHEER", "UPF", "PRDT_WEIGHT", "NECK_TYPE", "FABRIC_BLEND", "LENGTH_NM", "GU", "SLOT1_NM", "DETAIL1", "FIBER_CONTENT"]
SKIP = {"", "TBA", "-", "N/A", "NA", "NONE", "NULL", "미입력", "위치 미표기", "0"}
CODES = {"SWT": ["KC", "KP"]}
LSN = {"STREET", "SPORTIVE", "WELLNESS", "OLDMONEY", "OUTDOOR", "LIFESTYLE"}
WEAVES = {"DOUBLE KNIT", "TERRY", "FRENCH TERRY", "SINGLE JERSEY", "JACQUARD", "PIQUE", "PLAIN", "TWILL", "RIB"}
FW_SKIP = {"lifestyle", "gender", "FIT_INFO1", "sub_sesn", "LIFESTYLE2_NM"}   # FW 팩 라벨 중 점수에서 빼는 칸(라이프스타일·핏은 기본 축)
import ne_season as _season  # noqa: E402
RULE = dict(fill=70, nval=2, top=90, spread=8, reg_spread=12, dup=0.9)


def rate(ss, ks=("sale", "stor"), reg=None):
    g = (lambda s: ((s.get("reg") or {}).get(reg) or {})) if reg else (lambda s: s)
    a = sum(g(s).get(ks[0]) or 0 for s in ss)
    b = sum(g(s).get(ks[1]) or 0 for s in ss)
    return round(a * 100 / b, 1) if b else None


def dup(a, b):
    """두 칸이 스타일을 같은 방식으로 나누는 정도 — 한쪽 값을 알면 다른 쪽 값이 정해지는 비율(양방향 중 작은 값)."""
    ks = [k for k in a if k in b]
    if len(ks) < 5:
        return 0
    def pur(x, y):
        g = defaultdict(lambda: defaultdict(int))
        for k in ks:
            g[x[k]][y[k]] += 1
        return sum(max(v.values()) for v in g.values()) / len(ks)
    return min(pur(a, b), pur(b, a))


def score(stem, conn):
    item = stem.split("_")[0]
    fw = _season.get(stem).fw
    _pf = Path(_os.environ["NE_PACKS"]) / f"{stem}.json" if ((fw or _season.get(stem).acc) and _os.environ.get("NE_PACKS")) else None   # 12/22 ACC 28S 도 새 판 팩
    pk = json.loads((_pf if _pf and _pf.exists() else V3 / "packs" / f"{stem}.json").read_text(encoding="utf-8"))
    S = [s for s in pk["internal"]["styles"]["cy_all"] if (s.get("stor") or 0) > 0]
    LY = [s for s in (pk["internal"]["styles"].get("ly_all") or []) if (s.get("cl_stor") or 0) > 0]
    lab = defaultdict(dict)
    CAND = globals()["CAND"]
    if fw or _season.get(stem).acc:   # 12/22 ACC 도 팩 라벨(PREP 아이템 코드로 못 고름) · 12/21 A2: FW 팩은 품목별 라벨 칸(다운 종류·충전량·데니어 등)을 이미 스타일마다 갖고 있다 → SQL 대신 팩 라벨로 점수
        CAND = sorted({k for s in S for k in (s.get("labels") or {})} - FW_SKIP)
        for se, rows in ((_SN.sales, S), (_SN.ly, LY)):
            for s in rows:
                lab[se][s["part_cd"]] = {c: (s.get("labels") or {}).get(c) for c in CAND}
    else:
        codes = CODES.get(item, [item])
        sel = ", ".join(f'MODE(NULLIF(TRIM(p."{c}"::string),\'\'))' for c in CAND)
        cur = conn.cursor()
        cur.execute(f"SELECT REPLACE(UPPER(TRIM(p.SESN)),'SS','S'), p.PART_CD, {sel} FROM FNF.DASHFF.PREP_PRDT_PLAN p "
                    f"WHERE p.BRD_CD='M' AND p.ITEM IN ({','.join(['%s'] * len(codes))}) AND REPLACE(UPPER(TRIM(p.SESN)),'SS','S') IN ('{_SN.ly}','{_SN.sales}') GROUP BY 1,2", codes)
        for se, pc, *v in cur.fetchall():
            lab[se][pc] = dict(zip(CAND, v))
    avg, lavg = rate(S), rate(LY, ("cl_sale", "cl_stor"))
    top_in = max(S, key=lambda s: s.get("stor") or 0)["part_cd"] if S else None
    out = []
    for c in CAND:
        val = lambda s, se=f"{_SN.sales}": (lab[se].get(s["part_cd"]) or {}).get(c)
        real = [s for s in S if (str(val(s) or "").strip().upper() not in SKIP)]
        fill = round(len(real) * 100 / len(S)) if S else 0
        g = defaultdict(list)
        for s in real:
            g[str(val(s)).strip()].append(s)
        big = {v: ss for v, ss in g.items() if len(ss) >= 3}
        topsh = round(max((len(ss) for ss in g.values()), default=0) * 100 / max(len(real), 1))
        rr = sorted(((rate(ss), v, len(ss)) for v, ss in big.items() if rate(ss) is not None), reverse=True)
        spread = round(rr[0][0] - rr[-1][0], 1) if len(rr) >= 2 else 0
        rsp = {}
        for reg in ("KOR", "CHN"):   # 지역별 차이 — 한국에서만·중국에서만 갈리는 칸(MT Off Shoulder 같은 경우)을 놓치지 않는다
            q = sorted((rate(ss, reg=reg), v) for v, ss in big.items()
                       if sum(1 for s in ss if (((s.get("reg") or {}).get(reg) or {}).get("stor") or 0) > 0) >= 3)
            if len(q) >= 2 and q[-1][0] - q[0][0] >= RULE["reg_spread"]:
                rsp[reg] = (round(q[-1][0] - q[0][0], 1), q[-1][1], q[-1][0])
        mx = max([spread] + [x[0] for x in rsp.values()])
        vs = {v.upper() for v in g}
        wrong = (len(vs & LSN) >= 2 and "라이프스타일 이름") or (c != "WEAVE" and len(vs & WEAVES) >= 2 and "원단 조직 이름") or ""
        ly_ok = rob = None
        if len(rr) >= 2:
            best = rr[0][1]
            lys = [s for s in LY if str(val(s, f"{_SN.ly}") or "").strip() == best]
            lr = rate(lys, ("cl_sale", "cl_stor")) if len(lys) >= 2 else None
            ly_ok = None if lr is None or lavg is None else lr > lavg
            rest = [s for s in big[best] if s["part_cd"] != top_in]
            rob = (rate(rest) or 0) > (avg or 0) if rest else False
        use = not wrong and fill >= RULE["fill"] and len(rr) >= RULE["nval"] and topsh < RULE["top"] and mx >= RULE["spread"]
        why = ("" if use else f"다른 칸 값({wrong})" if wrong else "채움 낮음" if fill < RULE["fill"] else "값 1개뿐" if len(rr) < RULE["nval"]
               else f"한 값 {topsh}%" if topsh >= RULE["top"] else f"차이 {mx}%p")
        part = {s["part_cd"]: str(val(s)).strip() for s in real}
        out.append(dict(_part=part, col=c, use=use, why=why, fill=fill, nval=len(rr), top_share=topsh, spread=spread, max_spread=mx, reg_spread=rsp, ly_ok=ly_ok, robust=rob,
                        best=(rr[0][1], rr[0][0], rr[0][2]) if rr else None, worst=(rr[-1][1], rr[-1][0], rr[-1][2]) if len(rr) >= 2 else None))
    out.sort(key=lambda r: (not r["use"], -r["max_spread"]))
    kept = []
    for r in out:   # 같은 방식으로 스타일을 나누는 칸(FIBER_CONTENT↔FABRIC_BLEND, TR TYPE↔NECK_TYPE)은 앞 칸 하나만 쓴다
        if r["use"]:
            d = next((k["col"] for k in kept if dup(k["_part"], r["_part"]) >= RULE["dup"]), None)
            if d:
                r["use"], r["why"] = False, f"{d}와 겹침"
            else:
                kept.append(r)
    for r in out:
        r.pop("_part", None)
    out.sort(key=lambda r: (not r["use"], -r["max_spread"]))
    return dict(stem=stem, n26=len(S), n25=len(LY), avg26=avg, avg25=lavg, cols=out)


def main():
    import sf
    conn = sf.connect() if not all(_season.get(s).fw for s in sys.argv[1:]) else None
    f = V3 / "plan" / "label_pick.json"
    allr = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"_rule": RULE, "items": {}}
    for stem in sys.argv[1:]:
        r = score(stem, conn)
        allr["items"][stem] = r
        use = [c for c in r["cols"] if c["use"]]
        print(f"\n## {stem} {_SN.sales} 모델 {r['n26']}개 · {_SN.sales} 판매율 {r['avg26']}% · {_SN.ly} 마감 {r['avg25']}%")
        for c in r["cols"]:
            b, w = c["best"], c["worst"]
            rs = " ".join(f"{k} {v[0]}" for k, v in c["reg_spread"].items())
            print(f"  {'O' if c['use'] else '·'} {c['col']:<15} 채움 {c['fill']:>3}% 값 {c['nval']} 쏠림 {c['top_share']:>3}% 차이 {c['spread']:>5}%p({rs})"
                  + (f" | 1위 {b[0]} {b[1]}%({b[2]}) 꼴찌 {w[0]} {w[1]}%({w[2]})" if b and w else "")
                  + (f" | {_SN.ly} {'같음' if c['ly_ok'] else '다름' if c['ly_ok'] is False else '-'} 입고1위제외 {'유지' if c['robust'] else '깨짐'}" if c["use"] else f" | {c['why']}"))
    allr["_rule"] = RULE
    f.write_text(json.dumps(allr, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()


# 12/21 사용자 확정: 점수표 컬럼으로 진행 · 모델 적은 품목(RS·DK·DS·WS)은 라이프스타일 × 핏 위주로 짧게
ODD = {("SP_28S", "FABRIC_BLEND"): "기장 값(3 Length)이 들어 있음", ("DP_28S", "DETAIL1"): "시즌 값(Spring)이 들어 있음"}
SHORT = {"RS", "DK", "DS", "WS"}
CAP = 8


def picked(stem):
    """새 판에 쓸 PREP 컬럼(차이 큰 순 최대 8칸). 짧게 쓰는 품목은 빈 목록(라이프스타일·핏만)."""
    if stem.endswith("_28S") and stem.split("_")[0] in SHORT:
        return []
    r = json.loads((V3 / "plan" / "label_pick.json").read_text(encoding="utf-8"))["items"][stem]
    return [c["col"] for c in r["cols"] if c["use"] and (stem, c["col"]) not in ODD][:CAP]
