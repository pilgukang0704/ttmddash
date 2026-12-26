"""12/18 새 판(28S) 계산 — 기획서 agent/NEW_EDITION_28S_PLAN.md.
자사 판매(단독·조합·지역·칸 안) → 27S 모델 판정 → 28S 구성, 시장 자료(티몰 API·경쟁사 크롤링·무신사·인스타·RED·후기·VOC)를 같은 라벨 말로 바꾼 표.
결과: review/new/<STEM>_calc.json (근거 경로 = calc.<경로>), review/new/<STEM>_calc.md
  python scripts/ne_calc.py TS_28S
판정 기준(고정):
  단독 값 — 모델 3개 이상 · 26S 판매율이 같은 지역 평균과 5%p 이상 차이 · 입고 1위 모델을 빼도 같은 쪽
            25S 마감 같은 값 모델 3개 이상이면: 같은 쪽 = 확실, 반대 = 엇갈림 / 3개 미만 = 26S만
  조합 — 2·3개(같은 묶음 컬럼끼리 X, 모델 60% 이상이 가진 값 X) · 모델 4개 이상 · 입고 1위 비중 70% 미만 · 6%p 이상 · 입고 1위 빼도 같은 쪽 · 25S 규칙 같음
  조합 효과 — 단독 값 차이를 더한 예상 판매율과 실제 판매율의 차이(8%p 이상만 표시)
  27S 모델 — 확실한 조합·단독 값에 걸린 수(높음/낮음) → 높은 조합 · 낮은 조합 · 엇갈림 · 근거 없음, 2개 조합 중 한 값만 다르면 '사양 변경 후보'
  28S 구성 — 낮은 조합만 걸리고 높은 조합이 없는 모델 = 제외 후보, 그 지역 발주는 같은 지역에서 높은 조합 모델에 27S 발주 비례로 옮김(모델당 +50% 상한, 남는 물량은 시험 물량)
"""
from __future__ import annotations
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import itertools, json, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLS = {"TS": ["GRAPHIC", "GRAPHIC_DETAIL", "GFX_SIZE", "GFX_POS", "FINISHING_G", "WEIGHT_GROUP", "FABRIC_BLEND", "SHEER", "WEAVE", "STRECH", "FUNCTION_G", "TYPE"]}
# 12/20 MT·HD·TR·PT — 이너라벨링값.xlsx O 컬럼(값이 하나뿐인 UPF·WASHED·SLOT1은 판정에서 자연히 빠짐, SLOT2는 WEAVE와 같은 뜻이라 뺌)
_SW = ["GRAPHIC", "GRAPHIC_DETAIL", "GFX_SIZE", "GFX_POS", "FB_BAND", "PRDT_WEIGHT", "WEAVE", "YARN_BAND", "RA", "STRECH", "FINISHING_G", "FUNCTION_G", "FABRIC_BLEND"]
COLS["MT"] = _SW + ["NECK_TYPE"]
COLS["HD"] = _SW + ["NECK_TYPE"]
COLS["TR"] = _SW + ["NECK_TYPE", "SHEER"]
COLS["PT"] = [  # GRAPHIC_DETAIL 제외: 26S PT 칸에 그래픽 대신 원단 이름(TERRY·Double Knit 등)이 적혀 있음(12/20)
    "FB_BAND", "PRDT_WEIGHT", "WEAVE", "YARN_BAND", "RA", "STRECH", "FINISHING_G", "FUNCTION_G", "SLOT1_NM", "SHEER"]
# 12/21 점수표 품목: 고른 PREP 칸 그대로(FUNCTION 은 묶음 FUNCTION_G)
import ne_label_pick as _NLP  # noqa: E402
for _it in ("RS", "SWT", "TO", "PQ", "WS", "DR", "OP", "WP", "SM", "SP", "DP", "SK", "DS", "WJ", "JP", "DK") + ((_SN.item,) if (_SN.fw or _SN.acc) else ()):   # 12/21 A2: FW 스템은 점수표(팩 라벨) 칸 · 12/22 ACC 28S 도 점수표 칸
    try:
        COLS[_it] = [("FUNCTION_G" if c == "FUNCTION" else c) for c in _NLP.picked(f"{_it}{_SN.suffix}") if c != "LENGTH_NM"]
    except KeyError:
        pass
FAM = {"GRAPHIC": "그래픽", "GRAPHIC_DETAIL": "그래픽", "GFX_SIZE": "그래픽", "GFX_POS": "그래픽", "WEIGHT_GROUP": "무게", "PRDT_WEIGHT": "무게",
       "FINISHING_G": "후가공", "FABRIC_BLEND": "혼용", "SHEER": "비침", "WEAVE": "조직", "STRECH": "신축", "FUNCTION_G": "기능", "FUNCTION": "기능", "TYPE": "형태", "FB_BAND": "무게", "YARN_BAND": "원사", "RA": "촉감", "NECK_TYPE": "형태", "SLOT1_NM": "시즌감", "FB_WEIGHT": "무게", "DENIER_YARN": "원사", "FINISHING": "후가공", "FUNCTION": "기능", "GU": "광택", "DETAIL1": "디테일", "FIBER_CONTENT": "혼용", "WASHED": "워싱", "UPF": "기능", "LENGTH_NM": "기장",
       "DOWN_NM": "충전재", "SLOT2_NM": "충전재", "FILL_WEIGHT": "충전량"}   # 12/21 FW 다운 칸
SKIP = {"TBA", "", None, "미입력", "위치 미표기"}
REG = {"ALL": None, "KOR": "KOR", "CHN": "CHN"}
RN = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}


def lab(s, c):
    return (s.get("labels") or {}).get(c)


def vname(c, v):
    return ("Stretch " + v) if c == "STRECH" else v


def st(ss, reg=None, cl=False):
    ks = ("cl_sale", "cl_stor") if cl else ("sale", "stor")
    if reg:
        a = sum(((s.get("reg") or {}).get(reg) or {}).get(ks[0], 0) for s in ss)
        b = sum(((s.get("reg") or {}).get(reg) or {}).get(ks[1], 0) for s in ss)
    else:
        a = sum((s.get(ks[0]) or 0) for s in ss)
        b = sum((s.get(ks[1]) or 0) for s in ss)
    return round(a * 100 / b, 1) if b else None


def stor(s, reg):
    return ((s.get("reg") or {}).get(reg) or {}).get("stor", 0) if reg else (s.get("stor") or 0)


def judge(ss, ly, reg, avg, lavg, thr, nmin):
    """한 묶음(모델 목록)의 판정."""
    if len(ss) < nmin:
        return None
    pool = [s for s in ss if stor(s, reg) > 0]
    if len(pool) < nmin:
        return None
    a = st(pool, reg)
    tot = sum(stor(s, reg) for s in pool)
    top = max(pool, key=lambda s: stor(s, reg))
    tp = stor(top, reg) * 100 / tot if tot else 0
    ex = st([s for s in pool if s is not top], reg)
    lyp = [s for s in ly if ((s.get("reg") or {}).get(reg) or {}).get("cl_stor", 0) > 0] if reg else [s for s in ly if (s.get("cl_stor") or 0) > 0]
    la = st(lyp, reg, cl=True) if len(lyp) >= 3 else None
    d = round(a - avg, 1)
    r = dict(n=len(pool), st=a, diff=d, ex_top_st=ex, top=top["part_cd"], top_pct=round(tp, 1), ly_n=len(lyp), ly_st=la,
             ly_diff=round(la - lavg, 1) if la is not None else None)
    if abs(d) < thr or ex is None or (ex - avg) * d <= 0:
        r["verdict"] = "차이 없음"
    elif la is None:
        r["verdict"] = f"{_SN.sales}만"
    elif (la - lavg) * d > 0:
        r["verdict"] = "확실"
    else:
        r["verdict"] = "엇갈림"
    r["dir"] = "높음" if d > 0 else "낮음"
    return r


def own(pack, item):
    I = pack["internal"]
    S = [s for s in I["styles"]["cy_all"] if (s.get("stor") or 0) > 0]
    LY = I["styles"].get("ly_all") or []
    NY = I["styles"].get("ny_all") or []
    if _SN.fw and "FUNCTION_G" in COLS[item] and not any(lab(s, "FUNCTION_G") for s in S + NY):
        # 12/22 FW 공통: FW 팩에는 묶음 칸 FUNCTION_G 가 없어(build_pack FW는 RAW FUNCTION만) 'FUNCTION → FUNCTION_G'로 바꾼 칸이 조용히 빠졌다
        #   → S/S와 같은 묶음 함수(labels.function_dj 아우터 · function_tr 그 밖)로 RAW FUNCTION에서 FUNCTION_G를 만든다.
        #   'X'는 기능 없음, TBA는 판정에서 뺀다(DJ 기능 규칙이 X를 기능 있음으로 세던 문제와 같은 기준)
        import labels as _LB
        _fg = _LB.function_dj if item in ("DJ", "DV", "PD", "FD", "JP", "WJ", "DK") else _LB.function_tr
        for s in S + LY + NY:
            L_ = s.setdefault("labels", {})
            v = L_.get("FUNCTION")
            if v not in (None, ""):
                g = _fg(v)
                if g and g != _LB.TBA:
                    L_["FUNCTION_G"] = g
    cols = [c for c in COLS[item] if any(lab(s, c) is not None for s in S)]
    avg = {r: st(S, REG[r]) for r in REG}
    lavg = {r: st(LY, REG[r], cl=True) for r in REG}
    big = {(c, v) for c in cols for v, k in Counter(lab(s, c) for s in S).items() if k >= 0.6 * len(S)}
    out = dict(avg=avg, ly_avg=lavg, n26=len(S), n25=len(LY), n27=len(NY), cols=cols, singles={}, combos={}, cells={}, rules=__doc__.split("판정 기준(고정):")[1].strip())
    # 단독 값
    for c in cols:
        out["singles"][c] = {}
        for v in sorted({lab(s, c) for s in S} - SKIP, key=str):
            ss = [s for s in S if lab(s, c) == v]
            ly = [s for s in LY if lab(s, c) == v]
            row = {"name": vname(c, v), "ny_n": sum(1 for s in NY if lab(s, c) == v)}
            for r in REG:
                j = judge(ss, ly, REG[r], avg[r], lavg[r], 5, 3)
                if j:
                    row[r] = j
            if any(r in row for r in REG):
                out["singles"][c][v] = row
    # 조합
    ok = lambda c, v: (c, v) not in big and v not in SKIP and not (v == "X" and c != "STRECH") and v != "기능 없음"
    for r in REG:
        found, seen = [], set()
        for k in (2, 3):
            for cs in itertools.combinations(cols, k):
                if len({FAM.get(c, c) for c in cs}) < k:
                    continue
                g = defaultdict(list)
                for s in S:
                    vs = tuple(lab(s, c) for c in cs)
                    if all(ok(c, v) for c, v in zip(cs, vs)):
                        g[vs].append(s)
                for vs, ss in g.items():
                    ly = [s for s in LY if all(lab(s, c) == v for c, v in zip(cs, vs))]
                    j = judge(ss, ly, REG[r], avg[r], lavg[r], 6, 4)
                    if not j or j["verdict"] in ("차이 없음", "엇갈림") or j["top_pct"] >= 70:
                        continue
                    key = frozenset(s["part_cd"] for s in ss if stor(s, REG[r]) > 0)
                    if key in seen:
                        continue
                    seen.add(key)
                    exp = avg[r] + sum(((out["singles"][c].get(v) or {}).get(r) or {}).get("diff", 0) for c, v in zip(cs, vs))
                    ny = [s for s in NY if all(lab(s, c) == v for c, v in zip(cs, vs))]
                    rest = {}
                    if k == 2:
                        for i, c in enumerate(cs):
                            o = 1 - i
                            m = [s for s in NY if lab(s, cs[o]) == vs[o]]
                            rest[c] = dict(n=len(m), dist=dict(Counter(lab(s, c) or "미입력" for s in m).most_common(5)))
                    found.append(dict(cols=list(cs), vals=list(vs), name=" × ".join(vname(c, v) for c, v in zip(cs, vs)), **j,
                                      expect=round(exp, 1), effect=round(j["st"] - exp, 1), ny_n=len(ny), ny_codes=[s["part_cd"] for s in ny],
                                      ny_rest=rest, models=sorted(key)))
        found.sort(key=lambda x: (x["verdict"] != "확실", -abs(x["diff"])))
        keep = []
        for f in found:
            ms = set(f["models"])
            sub = [q for q in keep if set(zip(q["cols"], q["vals"])) <= set(zip(f["cols"], f["vals"])) and q["dir"] == f["dir"]]
            if sub and abs(f["diff"]) - max(abs(q["diff"]) for q in sub) < 5:
                continue
            if any(len(ms & set(q["models"])) / len(ms | set(q["models"])) >= 0.75 and q["dir"] == f["dir"] for q in keep):
                continue
            keep.append(f)
        out["combos"][r] = keep
    # 라이프스타일 × 핏 칸 안 사양(26S)
    cells = defaultdict(list)
    for s in S:
        cells[(lab(s, "lifestyle"), lab(s, _CAX))].append(s)
    for (ls, ft), ss in cells.items():
        if ls in SKIP or ft in SKIP or len(ss) < 5:
            continue
        key = f"{ls} × {ft}"
        ca = {r: st(ss, REG[r]) for r in REG}
        rows = []
        for c in cols:
            for v in {lab(s, c) for s in ss} - SKIP:
                inn = [s for s in ss if lab(s, c) == v]
                if len(inn) < 2 or len(inn) == len(ss):
                    continue
                for r in REG:
                    a = st(inn, REG[r])
                    if a is None or ca[r] is None:
                        continue
                    rows.append(dict(col=c, val=v, name=vname(c, v), region=r, n=len(inn), st=a, cell_st=ca[r], diff=round(a - ca[r], 1)))
        rows = [x for x in rows if abs(x["diff"]) >= 8]
        rows.sort(key=lambda x: -abs(x["diff"]))
        out["cells"][key] = dict(n=len(ss), st=ca, ny_n=sum(1 for s in NY if (lab(s, "lifestyle"), lab(s, _CAX)) == (ls, ft)), spec=rows[:12])
    return out, S, LY, NY


_CAX = "FIT_INFO1"   # 칸 축(의류 = FIT_INFO1). 12/22 ACC 는 main 에서 scale.cell_axis(pack)


def _v2_of(pack):
    return pack["internal"]["scale"]["category"].get("acc_v2")


def models27_acc(o, NY, pack):
    """12/22 ACC 모델 판정 — 기존 용품 규칙(acc_v2, 사용자 12/7)의 스타일 분류를 그대로 쓴다.
    (12/22 v2) 호조 = 주평균 기간 판매 ≥ 같은 품목·지역 스타일 가운데값 그리고 재고 주수 < 가운데값, 부진 = 주평균 < 가운데값 그리고 재고 주수 > 가운데값, 그 밖 보통.
    판매율은 보조(판정에 쓰지 않음). 판정 바꾸기는 ne_acc_period.apply 가 한다.
      · 판매 시즌에 팔린 같은 품번(이어지는 품번): 판매가 있던 한국·중국 분류로 판정
          모든 지역 부진 → 제외 후보 / 호조가 있고 부진이 없음 → 확대 후보 / 한 지역 호조·다른 지역 부진 → 지역 재배정 / 그 밖 → 유지(판단 보류)
      · 새 품번(판매 이력 없음): 그 칸(라이프스타일 × 칸 축)의 한국·중국 분류로 같은 규칙을 적용. 칸 부진은 그 지역 판매 시즌 칸 모델이 2개 이상일 때만
        (1개면 신호라 유지(판단 보류)). 판매 이력 없는 칸 → 근거 없음. 물량은 칸 단위 계산식이 정한다.
    어느 지역이든 발주된 스타일은 구성된 것으로 본다(동남아 등만 발주한 스타일도 제외 근거가 아님)."""
    v2 = _v2_of(pack)
    SV = {x["part_cd"]: x for x in v2["styles"]}
    CL = {(c["lifestyle"], c["cell"]): c for c in v2["cells"]}
    med = v2["medians"]
    res = []
    for s in NY:
        p = s["part_cd"]
        ls, cell = lab(s, "lifestyle"), lab(s, _CAX)
        x = SV.get(p)
        reg = {}
        for r in ("KOR", "CHN"):
            m = ((x or {}).get("regions") or {}).get(r) or {}
            c = m.get("class") if m.get("active") else None
            info = (f"{RN[r]} · {c}(주평균 기간 판매 {m.get('wk_avg')}pcs · 재고 주수 {m.get('woc')}주, 가운데값 {med[r].get('wk_avg')}pcs · {med[r]['woc']}주)") if c else None
            v = {"호조": "높음", "부진": "낮음"}.get(c) or ("근거 없음" if not c else "보통")
            reg[r] = dict(verdict=v, cls=c, st=m.get("st"), woc=m.get("woc"), sale=m.get("sale"), stor=m.get("stor"),
                          high=[info] if c == "호조" else [], low=[info] if c == "부진" else [], s_high=[], s_low=[])
        cg = (CL.get((ls, cell)) or {}).get("regions") or {}
        cell_cls = {r: (cg.get(r) or {}).get("class") for r in ("KOR", "CHN")}
        if not x:   # 새 품번 → 칸 분류
            for r in ("KOR", "CHN"):
                g = cg.get(r) or {}
                c = g.get("class")
                if c == "부진" and (g.get("n") or 0) < 2:
                    c = "보통"
                info = (f"{RN[r]} · {ls} × {cell} 칸 {c}(칸 모델 {g.get('n')}개 · 모델 한 주당 기간 판매 {g.get('wk_avg')}pcs · 재고 주수 {g.get('woc')}주, 가운데값 {med[r].get('wk_avg')}pcs · {med[r]['woc']}주)") if c else None
                # 12/22 사용자 지적(LNR_28S 커브 라이너): 같은 칸에 같은 이름의 판매 시즌 스타일이 그 지역 호조면, 칸이 부진이어도 후속 모델은 호조 상품 후속으로 본다
                _nm = re.sub(r"\s+", "", (s.get("prdt_nm") or ""))
                _pd = [y for y in v2["styles"] if _nm and re.sub(r"\s+", "", (y.get("prdt_nm") or "")) == _nm and (y.get("lifestyle"), y.get("cell")) == (ls, cell)
                       and ((y.get("regions") or {}).get(r) or {}).get("active") and ((y.get("regions") or {}).get(r) or {}).get("class") == "호조"]
                _by = "cell"
                if _pd and c != "호조":
                    y = max(_pd, key=lambda z: (z["regions"][r].get("sale") or 0)); ym = y["regions"][r]
                    info = (f"{RN[r]} · 같은 칸 같은 이름 판매 시즌 스타일 {(y.get('prdt_nm') or '').strip()}({y['part_cd']}) 호조(주평균 기간 판매 {ym.get('wk_avg')}pcs · 재고 주수 {ym.get('woc')}주) — 칸은 {c or '자료 없음'}")
                    c, _by = "호조", "pred"
                v = {"호조": "높음", "부진": "낮음"}.get(c) or ("근거 없음" if not c else "보통")
                reg[r] = dict(verdict=v, cls=c, st=g.get("st"), woc=g.get("woc"), sale=g.get("sale"), stor=g.get("stor"), cell_n=g.get("n"), by=_by,
                              high=[info] if c == "호조" else [], low=[info] if c == "부진" else [], s_high=[], s_low=[])
        act = [r for r in ("KOR", "CHN") if reg[r]["cls"]]
        cs = [reg[r]["cls"] for r in act]
        if not act:
            v = "근거 없음"
        elif all(c == "부진" for c in cs):
            v = "제외 후보"
        elif "호조" in cs and "부진" in cs:
            v = "지역 재배정"
        elif "호조" in cs:
            v = "확대 후보"
        else:
            v = "유지(판단 보류)"
        ok_, oc, og = s.get("ord_kor") or 0, s.get("ord_chn") or 0, s.get("ord_gvl") or 0
        res.append(dict(code=p, name=(s.get("prdt_nm") or "").strip(), img=s.get("img"), lifestyle=ls, fit=cell,
                        ord_kor=ok_, ord_chn=oc, ord_sea=og, tag=s.get("tag_price"), similar=s.get("similar"), labels={c: lab(s, c) for c in o["cols"]},
                        KOR=reg["KOR"], CHN=reg["CHN"], verdict=v, change=[], pre=bool(ok_ or oc or og), sold=bool(x), cell_cls=cell_cls))
    return res


def _acc_trial_cap(A, v2):
    """12/22 ACC 시험 물량 상한(사용자 12/14 R72 규칙): 호조가 아닌 칸에 늘린 모델과 판매 이력 없는 칸의 모델은
    '같은 칸(없으면 같은 라이프스타일 칸, 그것도 없으면 지역 전체 칸) 판매 시즌 모델당 판매 ÷ 판매 주수 × 리드타임 주수'까지만 넣는다.
    호조 칸에 늘린 모델은 acc_v2 그대로(그 칸 모델당 — 잘 팔린 칸은 늘림). acc_v2_attach 는 옛 화면도 써서 고치지 않고 여기서만 바꾼다."""
    import datetime as _dt
    import statistics as _st
    w0 = _dt.date.fromisoformat(_SN.acc_win[0])
    w1 = _dt.date.fromisoformat(_SN.acc_win[1] if v2.get("closed") else (v2.get("asof") or _SN.sales_week))
    weeks = max(1, round((w1 - w0).days / 7))
    lead = _SN.lead_weeks
    per = {}
    for r in A["rows"]:
        if r.get("n") and r.get("sale_cy"):
            per.setdefault(r["region"], []).append((r["lifestyle"], r["sale_cy"] / r["n"]))
    for r in A["rows"]:
        k = (r.get("m") or 0) - (r.get("n") or 0)
        if k <= 0 or r.get("cls") == "호조":
            continue
        if r.get("n"):
            pm_sale, src = r["sale_cy"] / r["n"], "같은 칸"
        else:
            same = [v for ls, v in per.get(r["region"], []) if ls == r["lifestyle"]]
            pm_sale, src = (_st.median(same), "같은 라이프스타일 칸") if same else (_st.median([v for _, v in per.get(r["region"], [])] or [0]), "지역 전체 칸")
        v2pm = (r.get("per_model_extra") if r.get("n") else r.get("per_model")) or 0
        cap = min(round(pm_sale / weeks * lead), round(v2pm))   # 상한이 acc_v2 모델당 물량보다 크면 acc_v2 값(상한은 줄이는 데만 씀)
        old_add = k * v2pm
        cs = r.get("carry_stock") or 0
        before = (r.get("vol") or 0) + cs if r.get("n") else 0
        new = max(0, round(before - (old_add if r.get("n") else 0) + k * cap - cs))
        r.update(trial_k=k, trial_cap=cap, trial_src=src, trial_weeks=weeks, trial_pm_sale=round(pm_sale), vol_v2=r.get("vol"), vol=new,
                 how=(r["how"].split(" + 늘린 모델")[0] if r.get("n") else "판매 이력 없는 라벨 조합")
                     + (f" + 시험 모델 {k}개 × 시험 상한({src} 모델당 판매 {round(pm_sale):,} ÷ {weeks}주 × 리드타임 {lead}주 = {cap:,})" if cap < round(v2pm)
                        else f" + 시험 모델 {k}개 × 모델당 {cap:,}(시험 상한 {round(pm_sale / weeks * lead):,}보다 작아 그대로)")
                     + (f" − 이어지는 품번의 지금 재고 {cs:,.0f}" if cs else ""))
    regs = [x for x in A["total"] if x != "total"]
    A["total_v2"] = dict(A["total"])
    A["total"] = {r: round(sum(x["vol"] or 0 for x in A["rows"] if x["region"] == r)) for r in regs}
    A["total"]["total"] = sum(A["total"][r] for r in regs)
    A["vs_stor_pct"] = {r: (round((A["total"][r] - A["stor_cy"][r]) * 100 / A["stor_cy"][r], 1) if A["stor_cy"].get(r) else None) for r in A["total"]}
    A["trial_rule"] = f"호조가 아닌 칸에 늘린 모델·판매 이력 없는 칸의 모델 = 시험 상한(같은 칸 → 같은 라이프스타일 칸 → 지역 전체 칸 순서의 판매 시즌 모델당 판매 ÷ {weeks}주 × 리드타임 {lead}주)"


def _acc_new_cap(m, r, v2):
    """12/26 판매 기록이 없는 기준 모델의 시험 상한 = 직전 같은 사양 모델의 그 지역 주평균 기간 판매(가운데값) × 리드타임 주수.
    같은 사양 = 같은 칸 축 값(핏·굽·크기). 없으면 같은 라이프스타일, 그것도 없으면 지역 전체 모델(직전 같은 사양 모델 없음으로 표시)."""
    S = [(y["lifestyle"], y["cell"], y["regions"][r]["wk_avg"]) for y in v2["styles"] if (y["regions"].get(r) or {}).get("active") and y["regions"][r].get("wk_avg") is not None]
    ls, cell = m["lifestyle"] or "TBA", m["fit"] or "TBA"
    for src, xs in (("같은 사양", [w for _, c, w in S if c == cell and cell != "TBA"]), ("같은 라이프스타일", [w for l, _, w in S if l == ls and ls != "TBA"]), ("지역 전체", [w for _, _, w in S])):
        if xs:
            wk = statistics.median(xs)
            return dict(src=src, n=len(xs), wk=round(wk, 1), cap=round(wk * _SN.lead_weeks))
    return dict(src="근거 없음", n=0, wk=0, cap=0)


def _newsale(g):
    """12/22: 이월 판매 뺀 기간 판매(sale_new). 없으면 기간 판매."""
    v = g.get("sale_new")
    return (v if v is not None else (g.get("sale") or 0)) or 0


def _acc_pool(A, v2, M, pack):
    """12/22 ACC 물량 규칙 v3(코디네이터 결정) — 지역 합계를 품목 수요에 묶는다.
    · 기준 모델(28S = 27S 발주, FW = 27F RAW)은 시험 상한을 쓰지 않는다. 시험 상한은 시장 추가 모델에만(ne_market_gap, F 밖에서 따로 더함).
    · 지역마다 T = 품목 기간 판매 예상 + 리드타임 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고(진행 중 시즌은 진도·말 4주 비율 보정),
      L = 호조 칸 품절 손실 합(같은 진도 보정), F = T + L. T ≤ 0 이면 F = L(이어지는 재고로 수요를 채움).
    · F 를 비중으로 나눈다: 판정 칸(같은 칸 판매 이력 있음) = 그 칸 계산값(acc_v2, 호조 칸 늘림 포함),
      묶음 모델(라벨 TBA·같은 칸 이력 없는 기준 모델) = 모델마다 품목 모델당 평균(T ÷ 판매 시즌 품목 판매 모델 수),
      이어지는 같은 품번 = 자기 판매 계산값. 칸 안 모델 배분은 plan_acc 가 기준 발주 비중(FW RAW 같게)으로 한다."""
    closed = v2["closed"]
    prog = v2.get("progress") or {}
    tw = {r: v2["target_woc"][r]["value"] for r in v2["target_woc"]}
    NYC = {x["part_cd"] for x in (pack["internal"]["styles"].get("ny_all") or [])}
    SV = {x["part_cd"]: x for x in v2["styles"]}
    regs = [x for x in A["total"] if x != "total"]
    okey = {"KOR": "ord_kor", "CHN": "ord_chn", "SEA": "ord_sea"}
    import acc_v2_attach as _V2c
    ADJ = _V2c.carry_left(pack, v2)
    pool = {}
    for r in regs:
        pr = (prog.get(r) or {}).get("progress") if not closed else None
        er = (prog.get(r) or {}).get("end_avg4_ratio") if not closed else None
        dv = (lambda s: s / pr) if (pr and pr > 0) else (lambda s: s)
        sp_t = end_t = loss = 0.0
        cs_t = cut_t = 0.0
        for c in v2["cells"]:
            g = (c.get("regions") or {}).get(r)
            if g and g.get("n"):
                cs_t += g.get("carry_sale") or 0
                cut_t += min(g.get("carry_sale") or 0, ADJ.get((c["lifestyle"], c["cell"], r), 0))
                sp_t += dv((g.get("sale") or 0) - min(g.get("carry_sale") or 0, ADJ.get((c["lifestyle"], c["cell"], r), 0)))   # 12/22 사용자 승인: 이월 재고 판매는 남은 이월 재고까지 새 수요에서 뺌
                end_t += tw[r] * (g.get("avg4") or 0) * (er if er else 1.0)
                if g.get("class") == "호조":
                    loss += dv(g.get("lost") or 0)
        carry = sum(max((st_["regions"].get(r) or {}).get("end_stock") or 0, 0) for st_ in v2["styles"] if st_["part_cd"] in NYC)
        T = sp_t + end_t - carry
        F = (T if T > 0 else 0.0) + loss
        n_sold = sum(1 for st_ in v2["styles"] if (st_["regions"].get(r) or {}).get("active"))
        per_m = (T / n_sold) if (n_sold and T > 0) else 0.0
        rows_r = [x for x in A["rows"] if x["region"] == r]
        prow = [x for x in rows_r if x.get("m") and not x.get("n")]
        keys = {(x["lifestyle"], x["cell"]) for x in prow}
        mm = [m for m in M if m["verdict"] != "제외 후보" and ((m["lifestyle"] or "TBA"), (m["fit"] or "TBA")) in keys
              and (_SN.nopre or r == "SEA" or (m[okey[r]] or 0) > 0)]
        own = {}
        for m in mm:
            g = ((SV.get(m["code"]) or {}).get("regions") or {}).get(r)
            if g and g.get("sale"):
                own[m["code"]] = max(0.0, dv(g.get("sale") or 0) + tw[r] * (g.get("avg4") or 0) * (er if er else 1.0) - max(g.get("end_stock") or 0, 0))
        rest = [m for m in mm if m["code"] not in own]
        caps = {m["code"]: _acc_new_cap(m, r, v2) for m in rest} if _os.environ.get("NE_ACC_TRIAL") == "1" else {}
        ocap = _os.environ.get("NE_ACC_ORDERCAP") == "1" and not _SN.fw
        # 비중
        wj = {id(x): (x.get("vol") or 0) for x in rows_r if x.get("n")}
        wp = {}
        for x in prow:
            ms = [m for m in mm if ((m["lifestyle"] or "TBA"), (m["fit"] or "TBA")) == (x["lifestyle"], x["cell"])]
            wp[id(x)] = (ms, sum(own.get(m["code"], per_m) for m in ms))
        W = sum(wj.values()) + sum(v for _, v in wp.values())
        if not W and F > 0:   # 12/22: 칸 계산값이 모두 0(이어지는 재고가 칸 수요를 넘음)인데 지역 수요 F 가 남으면 기획 모델 수 비중으로 나눈다(지역 물량이 사라지지 않게)
            for x in rows_r:
                if x.get("n") and x.get("m"):
                    wj[id(x)] = float(x["m"]); x["how"] = (x.get("how") or "") + " · 칸 계산값 0 → 지역 물량을 기획 모델 수 비중으로 나눔"
            W = sum(wj.values())
        sc = (F / W) if W else 0.0
        for x in rows_r:
            if x.get("n"):
                x.update(vol_v2=x.get("vol"), vol=round(wj.get(id(x), 0) * sc), f_scale=round(sc, 4))
            elif id(x) in wp:
                ms, w = wp[id(x)]
                x.update(pool_k=len(ms), vol_v2=x.get("vol"), vol=round(w * sc), per_model=None, f_scale=round(sc, 4),
                         how=f"라벨 판정 근거가 없는 기준 모델 {len(ms)}개 — 품목 모델당 평균 물량 비중으로 지역 합계에서 나눔")
                if caps:   # 12/26 NE_ACC_TRIAL=1: 판매 기록이 없는 기준 모델은 시험 상한까지만. 줄어든 물량은 다른 칸에 다시 나누지 않는다
                    q_ = [(m["code"], (own[m["code"]] if m["code"] in own else per_m) * sc) for m in ms]
                    x.update(vol_nocap=x["vol"], trial=[dict(code=c_, before=round(v_), **caps[c_]) for c_, v_ in q_ if c_ in caps],
                             vol=round(sum(min(v_, caps[c_]["cap"]) if c_ in caps else v_ for c_, v_ in q_)))
                    x["how"] += " · 판매 기록이 없는 모델은 시험 상한(주당 판매 × 리드타임 주수)까지만"
                if ocap and x["vol"]:   # 12/27 사용자 결정(NE_ACC_ORDERCAP=1, 28S만): 칸 물량을 발주 비율로 나눈 모델 물량이 그 지역 기준 시즌 발주보다 많으면 발주까지로 낮춘다. 줄어든 물량은 다시 나누지 않는다
                    od_ = {m["code"]: (m[okey[r]] or 0) for m in ms}
                    so_ = sum(od_.values())
                    mv_ = {c_: (x["vol"] * o_ / so_ if so_ else x["vol"] / len(ms)) for c_, o_ in od_.items()}
                    nv_ = {c_: (min(v_, od_[c_]) if c_ not in own else v_) for c_, v_ in mv_.items()}
                    if round(sum(nv_.values())) < x["vol"]:
                        x.update(vol_noordcap=x["vol"], vol=round(sum(nv_.values())), model_vol=nv_,
                                 ordercap=[dict(code=c_, before=round(mv_[c_]), after=round(nv_[c_]), ord=round(od_[c_])) for c_ in mv_ if nv_[c_] < mv_[c_]])
                        x["how"] += f" · 판매 기록이 없는 모델은 {_SN.base} 발주까지로 낮춤"
            else:
                x.update(vol=0)
        pool[r] = dict(k=len(mm), codes=[m["code"] for m in mm], carry_sale=round(cs_t), carry_cut=round(cut_t), sale_all=round(sum(((c.get("regions") or {}).get(r) or {}).get("sale") or 0 for c in v2["cells"])), sale_proj=round(sp_t), end_target=round(end_t), carry=round(carry),
                       T=round(T), loss=round(loss), F=round(F), t_nonpos=T <= 0, n_sold=n_sold, per_model=round(per_m), item_total=round(T),
                       judged_w=round(sum(wj.values())), pool_w=round(sum(v for _, v in wp.values())), scale=round(sc, 4),
                       judged=round(sum(x["vol"] for x in rows_r if x.get("n"))), vol=round(sum(x["vol"] for x in rows_r if id(x) in wp)))
    A["total_v2"] = dict(A["total"])
    A["total"] = {r: round(sum(x["vol"] or 0 for x in A["rows"] if x["region"] == r)) for r in regs}
    A["total"]["total"] = sum(A["total"][r] for r in regs)
    A["vs_stor_pct"] = {r: (round((A["total"][r] - A["stor_cy"][r]) * 100 / A["stor_cy"][r], 1) if A["stor_cy"].get(r) else None) for r in A["total"]}
    A["pool"] = {r: v for r, v in pool.items() if v["k"]}
    A["region_F"] = pool
    A["pool_n"] = len({c for v in pool.values() for c in v["codes"]})
    A["pool_rule"] = (f"묶음 규칙 v3: 지역 물량 = 품목 기간 판매 예상(이월 재고에서 나간 판매는 지금 남은 이월 재고까지 뺌) + 리드타임 {_SN.lead_weeks}주 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고 + 호조 칸 품절 손실, "
                      "이 물량을 칸 계산값과 품목 모델당 평균 물량(묶음 모델)의 비중으로 나눔")


def plan_acc(M, pack, stem):
    """12/22 ACC 구성·물량 — 칸별 모델 수(기준 구성 RAW − 제외 후보, 지역 재배정은 부진 지역에서만 뺌)를 acc_v2_attach.alloc_v2 에 넘긴다.
    칸 물량 = 기간 판매 예상(호조 칸은 + 품절 손실, 진행 중이면 ÷ 전년 같은 주 진도) + 목표 재고 주수(리드타임) × 시즌 말 4주 평균 판매 − 이어지는 품번의 지금 재고.
    모델별 물량은 나누지 않는다(칸 단위 계산식만). rows 는 기준 구성 발주(제외 후보 0)로, 구성 모델 수를 세는 데만 쓴다."""
    import acc_v2_attach as _V2
    v2 = _v2_of(pack)
    cells = {}
    for m in M:
        k = (m["lifestyle"] or "TBA", m["fit"] or "TBA")
        c = cells.setdefault(k, {"lifestyle": k[0], "fit": k[1], "models_to": 0, "regions": {"KOR": 0, "CHN": 0}, "n_raw": 0, "cut": 0})
        c["n_raw"] += 1
        if m["verdict"] == "제외 후보":
            c["cut"] += 1
            continue
        c["models_to"] += 1
        for r in ("KOR", "CHN"):
            if m["verdict"] == "지역 재배정" and m[r]["cls"] == "부진":
                continue
            _to = m["verdict"] == "지역 재배정" and m[r]["cls"] == "호조"   # 12/22 용품: 지역 재배정은 호조 지역으로 옮기므로, 그 지역 발주가 없어도 칸 모델 수에 넣는다
            if not _to and not _SN.nopre and not (m["ord_kor" if r == "KOR" else "ord_chn"] or 0) > 0:   # 28S: 기준 구성 발주(결과)가 그 지역에 없는 모델은 그 지역 칸 모델 수에서 뺀다(동남아 등은 칸 전체 모델 수)
                continue
            c["regions"][r] += 1
    cl = list(cells.values())
    A = _V2.alloc_v2(pack, stem, v2, cells=[{k: c[k] for k in ("lifestyle", "fit", "models_to", "regions")} for c in cl], compare=True)
    _acc_pool(A, v2, M, pack)   # 12/22 기준 모델은 시험 상한 대신 품목 전체 칸 묶음(옛 _acc_trial_cap 은 쓰지 않음)
    # 12/22 제안 방향 3(호조 상품 업그레이드): 판매 시즌 호조 칸인데 기준 구성에 모델이 없는 칸에 모델 1개를 다시 넣으면 칸 물량이 얼마인지(같은 계산식) — 화면 제안 근거
    miss = {}
    for r in A["rows"]:
        if r["m"] == 0 and r.get("n") and r.get("cls") == "호조":
            miss.setdefault((r["lifestyle"], r["cell"]), set()).add(r["region"])
    prop = []
    if miss:
        c2 = [{k: c[k] for k in ("lifestyle", "fit", "models_to", "regions")} for c in cl if (c["lifestyle"], c["fit"]) not in miss]
        c2 += [dict(lifestyle=k[0], fit=k[1], models_to=1 if "SEA" in rs else 0, regions={r: (1 if r in rs else 0) for r in ("KOR", "CHN")}) for k, rs in miss.items()]
        A2 = _V2.alloc_v2(pack, stem, v2, cells=c2, compare=False)
        prop = [dict(x, models_added=1) for x in A2["rows"] if (x["lifestyle"], x["cell"]) in miss and x["region"] in miss[(x["lifestyle"], x["cell"])]]
    # 모델별 물량 = 칸 계산식 물량을 칸 안 모델에 나눔(28S: 그 지역 기준 구성 발주 비율, FW·발주 없음: 같게). 화면·발표본이 모델 물량을 더해 라이프스타일·지역 합을 내므로 칸 합 = 지역 합이 되게 한다
    q = {m["code"]: {"KOR": 0, "CHN": 0} for m in M}
    for r, k in (("KOR", "ord_kor"), ("CHN", "ord_chn")):
        for x in A["rows"]:
            if x["region"] != r or not x.get("vol"):
                continue
            mm = [m for m in M if m["verdict"] != "제외 후보" and (m["lifestyle"] or "TBA") == x["lifestyle"] and (m["fit"] or "TBA") == x["cell"]
                  and (_SN.nopre or (m[k] or 0) > 0) and not (m["verdict"] == "지역 재배정" and m[r]["cls"] == "부진")]
            if not mm:
                continue
            w = [(m[k] or 0) if not _SN.nopre else 1 for m in mm]
            if x.get("model_vol"):   # 12/27 NE_ACC_ORDERCAP: 발주까지로 낮춘 모델 물량 그대로
                w = [x["model_vol"].get(m["code"], 0) for m in mm]
            if not sum(w):
                w = [1] * len(mm)
            for m, wi in zip(mm, w):
                q[m["code"]][r] += x["vol"] * wi / sum(w)
        if q:   # 반올림 차이는 물량이 가장 큰 모델에 넣어 모델 합 = 지역 합
            for c in q:
                q[c][r] = round(q[c][r])
            big = max(q, key=lambda c: q[c][r])
            q[big][r] += round(A["total"][r] or 0) - sum(q[c][r] for c in q)
    cut = [m["code"] for m in M if m["verdict"] == "제외 후보"]
    moves = {}
    for r, k in (("KOR", "ord_kor"), ("CHN", "ord_chn")):
        t27 = sum(m[k] for m in M)
        cq = sum(m[k] for m in M if m["verdict"] == "제외 후보")
        moves[r] = dict(cut_qty=round(cq), to_n=sum(1 for m in M if m["verdict"] == "확대 후보"), moved=0, left=0, total27=round(t27),
                        total28=sum(round(q[c][r]) for c in q), reduce=0)
    shift = [dict(code=m["code"], frm=("KOR" if m["KOR"]["cls"] == "부진" else "CHN"), to=("CHN" if m["KOR"]["cls"] == "부진" else "KOR"),
                  qty=round(m["ord_kor"] if m["KOR"]["cls"] == "부진" else m["ord_chn"])) for m in M if m["verdict"] == "지역 재배정"]
    return dict(cut=cut, change=[], shift=shift, moves=moves, rows={c: {kk: round(vv) for kk, vv in d.items()} for c, d in q.items()},
                acc=dict(cells=cl, alloc=A, prop=prop, target_woc=A["target_woc"], lead_weeks=_SN.lead_weeks, group=_SN.acc_group,
                         medians=v2["medians"], counts=v2["counts"], progress=v2.get("progress"), closed=v2["closed"], asof=v2.get("asof"),
                         oldplan=(v2.get("alloc_oldplan") or {}).get("total"), oldplan_models=(v2.get("alloc_oldplan") or {}).get("models"),
                         init=(pack["internal"]["scale"]["category"].get("acc") or {}).get("regions"),
                         init_formula=(pack["internal"]["scale"]["category"].get("acc") or {}).get("formula")))


def models27(o, NY):
    """27S 모델마다 한국·중국 판정 → 최종 판정."""
    conf = {r: [f for f in o["combos"][r] if f["verdict"] == "확실"] for r in REG}

    def low_single(r, c, v):
        for rr in (r, "ALL"):
            j = ((o["singles"].get(c) or {}).get(v) or {}).get(rr)
            if j and j["verdict"] == "확실" and j["dir"] == "낮음":
                return True
        return False
    res = []
    for s in NY:
        reg = {}
        for r in ("KOR", "CHN"):
            hit = {"높음": [], "낮음": []}
            sh = {"높음": [], "낮음": []}
            for rr in (r, "ALL"):
                for f in conf[rr]:
                    if all(lab(s, c) == v for c, v in zip(f["cols"], f["vals"])):
                        hit[f["dir"]].append(f"{RN[rr]} · {f['name']}")
                for c, d in o["singles"].items():
                    v = lab(s, c)
                    j = (d.get(v) or {}).get(rr) if v is not None else None
                    if j and j["verdict"] == "확실":
                        sh[j["dir"]].append(f"{RN[rr]} · {d[v]['name']}")
            if hit["높음"] and not hit["낮음"]:
                v = "높음"
            elif hit["낮음"] and not hit["높음"]:
                v = "낮음"
            elif hit["높음"] and hit["낮음"]:
                v = "엇갈림"
            elif sh["높음"] and not sh["낮음"]:
                v = "높음(단독)"
            elif sh["낮음"] and not sh["높음"]:
                v = "낮음(단독)"
            else:
                v = "근거 없음"
            reg[r] = dict(verdict=v, high=hit["높음"], low=hit["낮음"], s_high=sh["높음"], s_low=sh["낮음"])
        # 사양 변경 후보: 높은 2개 조합 중 한 값만 다르고, 지금 값이 그 지역에서 낮은 값인 경우
        change = []
        for r in ("KOR", "CHN"):
            if not (s.get("ord_kor") if r == "KOR" else s.get("ord_chn")) and not (_SN.fw and not (s.get("ord_kor") or s.get("ord_chn"))):   # 발주 없는 지역은 사양 변경도 안 봄(FW 선발주 없는 RAW 모델은 두 지역 모두 봄)
                continue
            for rr in (r, "ALL"):
                for f in conf[rr]:
                    if f["dir"] != "높음" or len(f["cols"]) != 2:
                        continue
                    m = [lab(s, c) == v for c, v in zip(f["cols"], f["vals"])]
                    if sum(m) != 1:
                        continue
                    i = m.index(False)
                    c = f["cols"][i]
                    if FAM[c] == "그래픽" or not low_single(r, c, lab(s, c)):
                        continue
                    x = dict(region=r, combo=f["name"], combo_region=rr, col=c, frm=lab(s, c), to=f["vals"][i])
                    if x not in change:
                        change.append(x)
        k, c_ = reg["KOR"]["verdict"], reg["CHN"]["verdict"]
        lo = lambda v: v.startswith("낮음")
        hi = lambda v: v.startswith("높음")
        ok_, oc = s.get("ord_kor") or 0, s.get("ord_chn") or 0
        def strong_low(r):   # 그 지역에서 낮은 조합 2개 이상, 또는 평균보다 8%p 이상 낮은 조합 1개 · 높은 단독 값 없음
            R = reg[r]
            if R["verdict"] != "낮음" or R["s_high"]:
                return False
            ds = [f["diff"] for rr in (r, "ALL") for f in conf[rr] if f["dir"] == "낮음" and all(lab(s, c) == v for c, v in zip(f["cols"], f["vals"]))]
            return len(ds) >= 2 or (ds and min(ds) <= -8)
        # 판정은 27S 발주가 있는 지역만 본다(발주 없는 지역의 높음·낮음으로 물량을 옮기지 않음)
        act = [r for r, q_ in (("KOR", ok_), ("CHN", oc)) if q_ > 0]
        if _SN.fw and not act:   # 12/21 A2 FW: 27F 발주는 선발주라 선발주 없는 RAW 모델도 구성에 있다 → 두 지역 판정으로 방향만 정함(물량은 0이라 옮기지 않음)
            act = ["KOR", "CHN"]
        av = [reg[r]["verdict"] for r in act]
        if not act:
            v = f"{_SN.base_ord} 없음"
        elif all(strong_low(r) for r in act):
            v = "제외 후보"
        elif len(act) == 2 and (hi(k) and lo(c_) or lo(k) and hi(c_)):
            v = "지역 재배정"
        elif any(hi(x) for x in av) and not any(lo(x) for x in av) and "엇갈림" not in av:
            v = "확대 후보"
        elif change:
            v = "사양 변경"
        elif k == "근거 없음" and c_ == "근거 없음":
            v = "근거 없음"
        else:
            v = "유지(판단 보류)"
        res.append(dict(code=s["part_cd"], name=(s.get("prdt_nm") or "").strip(), img=s.get("img"), lifestyle=lab(s, "lifestyle"), fit=lab(s, "FIT_INFO1"),
                        ord_kor=ok_, ord_chn=oc, tag=s.get("tag_price"), similar=s.get("similar"), labels={c: lab(s, c) for c in o["cols"]},
                        KOR=reg["KOR"], CHN=reg["CHN"], verdict=v, change=change, pre=bool(ok_ or oc)))
    return res


def plan28(M):
    """제외 물량 → 같은 지역 확대 후보(27S 발주 비례, +50% 상한) · 지역 재배정 → 낮은 지역 발주를 높은 지역으로(높은 지역 27S 발주의 +50% 상한)."""
    out = dict(cut=[m["code"] for m in M if m["verdict"] == "제외 후보"], change=[m["code"] for m in M if m["change"]],
               shift=[], moves={}, rows={})
    q = {m["code"]: dict(KOR=m["ord_kor"], CHN=m["ord_chn"]) for m in M}
    for m in M:
        if m["verdict"] == "지역 재배정":
            hiR = "KOR" if m["KOR"]["verdict"].startswith("높음") else "CHN"
            loR = "CHN" if hiR == "KOR" else "KOR"
            mv = min(q[m["code"]][loR], q[m["code"]][hiR] * 0.5)
            if q[m["code"]][loR] - mv < max(300, q[m["code"]][loR] * 0.1):   # 조금 남는 물량은 함께 옮김
                mv = q[m["code"]][loR]
            q[m["code"]][loR] -= mv
            q[m["code"]][hiR] += mv
            out["shift"].append(dict(code=m["code"], frm=loR, to=hiR, qty=round(mv)))
    for reg in ("KOR", "CHN"):
        pool = sum(q[c][reg] for c in out["cut"])
        rec = [m for m in M if m["verdict"] == "확대 후보" and m[reg].get("verdict", "").startswith("높음") and q[m["code"]][reg] > 0]
        base = sum(q[m["code"]][reg] for m in rec)
        add = {m["code"]: min(q[m["code"]][reg] * 0.5, pool * q[m["code"]][reg] / base) if base else 0 for m in rec}
        for c in out["cut"]:
            q[c][reg] = 0
        for c, a in add.items():
            q[c][reg] += a
        used = sum(add.values())
        t27 = sum((m["ord_kor"] if reg == "KOR" else m["ord_chn"]) for m in M)
        out["moves"][reg] = dict(cut_qty=round(pool), to_n=len(rec), moved=round(used), left=round(pool - used), total27=round(t27),
                                 total28=round(sum(v[reg] for v in q.values())), reduce=round(pool - used))
    out["rows"] = {c: {k: round(v) for k, v in d.items()} for c, d in q.items()}
    return out


KW_CN = {"기모(加绒·磨毛)": r"加绒|磨毛|抓绒", "기능(速干·凉感·冰丝)": r"速干|凉感|冰丝|冰感|吸湿|排汗", "Stretch(弹力)": r"弹力|弹性|高弹", "Heavy(重磅)": r"重磅|厚实", "워싱(水洗·做旧)": r"水洗|做旧|复古洗",
         "그래픽(印花·图案·字母)": r"印花|图案|字母|涂鸦|LOGO|logo|Logo|标|刺绣", "C100(纯棉)": r"纯棉|全棉|100%棉", "조직(华夫·罗纹·提花)": r"华夫|罗纹|提花|坑条",
         "Slim(修身)": r"修身|紧身|显瘦", "Over(宽松·oversize)": r"宽松|oversize|落肩|廓形", "크롭(短款·露脐)": r"短款|露脐|短款", "Long Sleeve(长袖)": r"长袖|长T"}
KW_KR = {"기모(기모·브러쉬)": r"기모|브러쉬|brushed|플리스|fleece", "기능(쿨·드라이·UV)": r"쿨|cool|드라이|dry|UV|냉감|기능|퀵", "Stretch(스판)": r"스판|span|stretch|스트레치", "Heavy(헤비)": r"헤비|heavy|두꺼", "워싱(워싱·피그먼트)": r"워싱|피그먼트|pigment|빈티지|vintage|washed",
         "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍", "Jacquard(자카드)": r"자카드|jacquard", "조직(와플·립)": r"와플|waffle|립|rib",
         "Long Sleeve(긴팔·롱슬리브)": r"긴팔|롱슬리브|long sleeve|롱 슬리브", "크롭(크롭)": r"크롭|crop"}
# 12/21 품목별 키워드(스웨터 SWT = 가디건 KC + 풀오버 KP). 위 기본 묶음은 티·맨투맨·후드·팬츠용이라 니트 사양이 없다.
# 여기에 없는 품목은 기본 묶음을 그대로 쓴다(TS·MT·HD·TR·PT 결과 변화 없음).
KW_ITEM = {
    "SWT": dict(
        cn={"가디건(开衫)": r"开衫|开襟", "풀오버(套头)": r"套头", "V Neck(V领)": r"V领|v领", "Round(圆领)": r"圆领", "Collar·폴로(翻领·POLO)": r"翻领|POLO|polo|Polo",
            "Cable(麻花)": r"麻花", "오픈워크(镂空)": r"镂空", "Crochet(钩织·钩花)": r"钩针|钩花|钩织", "Rib(罗纹·坑条)": r"罗纹|坑条", "크롭(短款·露脐)": r"短款|露脐",
            "Slim(修身)": r"修身|紧身|显瘦", "Over(宽松·oversize)": r"宽松|oversize|落肩|廓形", "얇은 여름 원단(薄款·冰丝·凉感·天丝)": r"薄款|冰丝|凉感|冰感|天丝",
            "울·캐시미어(羊毛·羊绒)": r"羊毛|羊绒|马海毛|美利奴", "반팔(短袖)": r"短袖|半袖", "민소매·베스트(背心·马甲·吊带)": r"背心|马甲|吊带",
            "스트라이프(条纹)": r"条纹", "자수·로고·프린트(刺绣·LOGO·印花)": r"刺绣|LOGO|logo|Logo|字母|印花|图案"},
        kr={"가디건(가디건·카디건)": r"가디건|카디건|cardigan", "풀오버(풀오버·스웨터)": r"풀오버|pullover|스웨터|sweater", "V Neck(브이넥)": r"브이넥|v넥|v-neck|vneck",
            "Collar·폴로(카라·폴로)": r"카라|칼라|collar|폴로|polo", "Cable(케이블·꽈배기)": r"케이블|cable|꽈배기", "Crochet·오픈워크(크로셰·코바늘·펀칭·포인텔)": r"크로셰|크로쉐|crochet|코바늘|펀칭|포인텔|pointelle|메쉬|mesh",
            "Rib(립·골지)": r"립|rib|골지", "크롭(크롭)": r"크롭|crop", "반팔(반팔·하프슬리브)": r"반팔|하프 ?슬리브|숏 ?슬리브|short sleeve", "민소매·베스트(베스트·나시·슬리브리스)": r"베스트|vest|나시|슬리브리스|sleeveless",
            "울·캐시미어(울·캐시미어·모헤어)": r"울|wool|캐시미어|cashmere|모헤어|mohair|메리노|merino", "린넨·썸머(린넨·썸머)": r"린넨|linen|썸머|summer",
            "스트라이프(스트라이프)": r"스트라이프|stripe", "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍|자수"}),
    # 12/21 TO(나시 티셔츠) — 티몰 TO 상위에 운동 내의·요가 탱크가 많아 따로 센다.
    "TO": dict(
        cn={"운동 내의·브라(运动内衣·文胸·Bra)": r"运动内衣|文胸|胸罩|内衣|[Bb][Rr][Aa]", "요가·운동 탱크(瑜伽·健身·训练·运动背心)": r"瑜伽|健身|训练|跑步|运动背心|网球",
            "튜브탑·홀터·오프숄더(抹胸·挂脖·露肩·裹胸)": r"抹胸|挂脖|露肩|裹胸|胸衣", "캐미솔·끈(吊带·细肩带)": r"吊带|细肩带|肩带", "Rib(罗纹·坑条)": r"罗纹|坑条",
            "Slim(修身·紧身)": r"修身|紧身|显瘦", "크롭(短款·露脐)": r"短款|露脐", "니트(针织·毛织)": r"针织|毛织|钩织", "레이스(蕾丝)": r"蕾丝",
            "자수·로고·프린트(刺绣·LOGO·印花)": r"刺绣|LOGO|logo|Logo|字母|印花|图案", "기능(速干·凉感·冰丝)": r"速干|凉感|冰丝|冰感|吸湿|透气", "면(纯棉·棉)": r"纯棉|全棉|棉"},
        kr={"브라탑·캡내장(브라·캡·컵)": r"브라|bra|캡내장|컵|cup", "탱크탑(탱크)": r"탱크|tank", "슬리브리스·나시(슬리브리스·나시)": r"슬리브리스|sleeveless|나시",
            "홀터넥(홀터)": r"홀터|halter", "캐미솔·스트링(캐미·스트랩)": r"캐미|cami|스트링|string|스트랩|strap", "튜브탑·오프숄더(튜브·오프숄더)": r"튜브|tube|오프 ?숄더|off ?shoulder",
            "Rib(골지·리브)": r"골지|리브|ribbed|\brib", "크롭(크롭)": r"크롭|crop", "니트·포인텔(니트·포인텔·크로셰)": r"니트|knit|포인텔|pointelle|크로셰|crochet",
            "레이스(레이스)": r"레이스|lace", "헨리넥(헨리)": r"헨리|henley", "기능(쿨·드라이·러닝·요가)": r"쿨|cool|드라이|dry|러닝|running|요가|yoga|퍼포먼스|performance",
            "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍|자수"}),
    # 12/21 PQ(카라 티셔츠·피케) — 티몰 POLO 상위에 남성 기능성 트레이닝 폴로가 많아 성별·기능·운동 종목을 센다.
    "PQ": dict(
        cn={"여성(女)": r"女", "남성(男)": r"男", "기능(速干·凉感·冰丝·防晒)": r"速干|凉感|冰丝|冰感|吸湿|防晒|UPF|DRI-FIT", "운동(网球·高尔夫·训练)": r"网球|高尔夫|训练|综训|健身|运动",
            "반집업(半拉链)": r"半拉链|拉链", "스트라이프(条纹)": r"条纹", "럭비(橄榄球)": r"橄榄球", "니트(针织)": r"针织", "피케(珠地)": r"珠地", "롱슬리브(长袖)": r"长袖",
            "Slim(修身·紧身)": r"修身|紧身", "Over(宽松·oversize)": r"宽松|oversize|落肩", "크롭(短款)": r"短款", "자수·로고·프린트(刺绣·LOGO·印花)": r"刺绣|LOGO|logo|Logo|字母|印花|图案",
            "면(纯棉·棉)": r"纯棉|全棉|棉", "리넨(亚麻)": r"亚麻"},
        kr={"피케(피케)": r"피케|pique|piqué", "기능(쿨·드라이·테크)": r"쿨|cool|드라이|dry|테크|tech|퍼포먼스|performance|UV|클라이마", "테니스·골프(테니스·골프)": r"테니스|tennis|골프|golf",
            "스트라이프(스트라이프)": r"스트라이프|stripe", "럭비(럭비)": r"럭비|rugby", "니트(니트)": r"니트|knit", "롱슬리브(긴팔·롱슬리브)": r"긴팔|롱 ?슬리브|long ?sleeve|\bLS\b",
            "크롭(크롭)": r"크롭|crop", "집업(집업·지퍼)": r"집업|zip", "오픈카라(오픈카라·캠프)": r"오픈 ?카라|open ?collar|캠프|camp", "자카드(자카드)": r"자카드|jacquard",
            "와플(와플)": r"와플|waffle", "Rib(골지·리브)": r"골지|리브|ribbed|\brib", "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍|자수"}),
    # 12/21 DR(데님 셔츠) — 티몰 DR 은 원피스라, 티몰은 WS(셔츠) 상품 중 상품명 牛仔 만 쓴다(market() 의 DR 분기).
    "DR": dict(
        cn={"여성(女)": r"女", "남성(男)": r"男", "크롭(短款·超短)": r"短款|超短|露脐", "민소매·끈(无袖·吊带)": r"无袖|吊带|背心", "반팔(短袖)": r"短袖|半袖",
            "긴팔(长袖)": r"长袖", "Over(宽松·oversize)": r"宽松|oversize|落肩|廓形|宽大", "Slim(修身·收腰)": r"修身|收腰|紧身", "워싱·빈티지(水洗·做旧·复古)": r"水洗|做旧|复古|酵洗",
            "라이오셀·텐셀(莱赛尔·天丝)": r"莱赛尔|天丝", "포켓·워크(口袋·工装)": r"口袋|工装|工作"},
        kr={"크롭(크롭)": r"크롭|crop", "워싱(워싱·빈티지)": r"워싱|washed|빈티지|vintage|피그먼트", "반팔(반팔·숏슬리브)": r"반팔|숏 ?슬리브|short ?sleeve|하프",
            "오버(오버·루즈·와이드)": r"오버|over|루즈|loose|와이드|wide", "포켓·워크(포켓·워크·웨스턴)": r"포켓|pocket|워크|work|웨스턴|western|유틸리티|utility",
            "텐셀·린넨(텐셀·린넨)": r"텐셀|tencel|린넨|linen|라이오셀", "자카드·모노그램(자카드·모노그램)": r"자카드|jacquard|모노그램|monogram",
            "데미지·컷오프(데미지·컷오프)": r"데미지|damage|디스트로이|컷오프|cut ?off", "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍|자수"}),
    # 12/21 WS(우븐 셔츠·셔캣) — 티몰 셔츠 상위에 여성 블라우스형 셔츠가 많아 성별·디테일·원단을 센다.
    "WS": dict(
        cn={"여성(女)": r"女", "남성(男)": r"男", "체크(格纹·格子)": r"格纹|格子|格", "스트라이프(条纹)": r"条纹", "반팔(短袖)": r"短袖|半袖", "긴팔(长袖)": r"长袖",
            "민소매(无袖·吊带·背心)": r"无袖|吊带|背心", "Over(宽松·oversize)": r"宽松|oversize|落肩|廓形", "Slim(修身·收腰)": r"修身|收腰|紧身", "크롭(短款)": r"短款|露脐",
            "린넨·라이오셀(亚麻·苎麻·莱赛尔·天丝)": r"亚麻|苎麻|莱赛尔|天丝", "블라우스 장식(荷叶边·花边·系带·泡泡袖·褶)": r"荷叶边|花边|系带|泡泡袖|褶|蕾丝",
            "포켓·워크(口袋·工装)": r"口袋|工装", "프린트·자수·로고(印花·刺绣·LOGO)": r"印花|刺绣|LOGO|logo|Logo|字母|图案", "자외선 차단(防晒)": r"防晒|UPF"},
        kr={"체크(체크·플란넬·깅엄)": r"체크|check|플란넬|flannel|깅엄|gingham|타탄|tartan", "스트라이프(스트라이프)": r"스트라이프|stripe", "반팔(반팔·숏슬리브)": r"반팔|숏 ?슬리브|short ?sleeve|하프",
            "오버(오버·루즈·와이드)": r"오버|over|루즈|loose|와이드|wide", "크롭(크롭)": r"크롭|crop", "린넨·시어서커(린넨·시어서커·텐셀)": r"린넨|linen|리넨|시어서커|seersucker|텐셀|tencel",
            "옥스포드(옥스포드)": r"옥스포드|옥스퍼드|oxford", "워크·포켓(워크·포켓·유틸리티)": r"워크|work|포켓|pocket|유틸리티|utility|카고|cargo",
            "셔켓(셔켓·셔츠 재킷)": r"셔켓|셔캣|셔츠 ?자켓|셔츠 ?재킷|shacket", "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍|자수"}),
    # 12/21 OP(원피스) — 기본 묶음은 티·맨투맨용이라 원피스 디자인(카라·나시·롱·니트)을 따로 센다.
    "OP": dict(
        cn={"Collar·폴로·셔츠(翻领·POLO·衬衫)": r"翻领|POLO|polo|Polo|衬衫", "V Neck(V领)": r"V领|v领", "Square Neck(方领)": r"方领", "Off Shoulder(一字肩·露肩)": r"一字肩|露肩|抹胸",
            "민소매·끈(无袖·背心·吊带)": r"无袖|背心|吊带", "반팔(短袖)": r"短袖|半袖", "롱(长裙·长款)": r"长裙|长款|中长", "미니(短裙·短款)": r"短裙|短款",
            "Slim(修身·收腰)": r"修身|紧身|收腰|显瘦", "Over(宽松)": r"宽松|oversize", "니트(针织)": r"针织", "Rib(罗纹·坑条)": r"罗纹|坑条", "Jacquard(提花)": r"提花",
            "운동(运动)": r"运动", "플로럴(碎花·印花)": r"碎花|印花|花朵|小花", "스트라이프(条纹)": r"条纹", "데님(牛仔)": r"牛仔"},
        kr={"Collar·폴로·셔츠(카라·폴로·셔츠)": r"카라|칼라|collar|폴로|polo|셔츠|shirt", "니트(니트)": r"니트|knit", "피케(피케)": r"피케|pique", "Rib(골지)": r"골지|ribbed|\brib\b",
            "민소매·끈(나시·슬리브리스·슬립·뷔스티에)": r"나시|슬리브리스|sleeveless|슬립|slip|뷔스티에|캐미", "롱·맥시(롱·맥시)": r"(^|\s)롱|롱원피스|맥시|maxi|long ?dress", "미니(미니)": r"미니|mini",
            "Off Shoulder(오프숄더)": r"오프 ?숄더|off ?shoulder", "셔링·플리츠(셔링·플리츠)": r"셔링|플리츠|pleat", "Jacquard(자카드)": r"자카드|jacquard",
            "스트라이프(스트라이프)": r"스트라이프|stripe", "플로럴(플라워·플로럴)": r"플라워|플로럴|floral|꽃", "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍|자수"}),
}
# 12/21 DJ(다운 점퍼, FW 시범) — 기본 묶음은 티셔츠용이라 다운 사양(충전재·두께·넥·기장·기능)으로 센다. DJ는 FW에만 있어 28S 결과는 그대로.
KW_ITEM["DJ"] = dict(
    cn={"구스(鹅绒)": r"鹅绒|鹅毛", "덕(鸭绒)": r"鸭绒|鸭毛", "경량(轻薄·轻量)": r"轻薄|轻量|薄款|薄羽绒|内胆|内搭", "헤비(加厚·厚款)": r"加厚|厚款|厚实|极寒|高蓬",
        "후드(连帽)": r"连帽|帽", "스탠드 넥(立领)": r"立领", "퍼 카라(毛领)": r"毛领|貉子|狐狸毛|毛毛领", "크롭(短款)": r"短款|短外套|露腰",
        "롱(长款·过膝)": r"长款|过膝|中长", "면빵·퍼퍼(面包服)": r"面包服", "발수·방풍(防泼水·防风)": r"防泼水|防水|防风", "아웃도어(户外·冲锋)": r"户外|冲锋|三合一",
        "여유 핏(宽松·oversize)": r"宽松|oversize|廓形", "슬림(修身)": r"修身|收腰|显瘦"},
    kr={"구스(구스)": r"구스|goose", "덕(덕다운)": r"덕 ?다운|duck", "경량(경량·라이트)": r"경량|라이트|light|패커블", "헤비(헤비·볼륨)": r"헤비|heavy|볼륨|벌키",
        "후드(후드)": r"후드|hood", "스탠드 넥(스탠드·하이넥)": r"스탠드|스탠넥|하이넥|stand", "퍼(퍼·무스탕)": r"퍼 |퍼$|fur|페이크퍼|무스탕", "크롭(크롭·숏)": r"크롭|crop|숏|short",
        "롱(롱·미드)": r"롱|long|미드|롱패딩", "발수·방풍(발수·방풍·고어)": r"발수|방풍|고어|gore|윈드", "아웃도어(아웃도어·마운틴)": r"아웃도어|마운틴|outdoor|트레킹",
        "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍"})

# 12/21 DV(다운 베스트, FW) — 기본 묶음은 티셔츠용이라 다운 베스트 사양(충전재·경량 排骨·레이어드·넥·기능)으로 센다. DV는 FW에만 있어 28S 결과는 그대로.
KW_ITEM["DV"] = dict(
    cn={"구스(鹅绒)": r"鹅绒|鹅毛", "덕(鸭绒)": r"鸭绒|鸭毛", "경량·排骨(轻薄·排骨)": r"轻薄|轻量|排骨|薄款", "레이어드·내피(内胆·内搭·叠穿)": r"内胆|内搭|叠穿|内穿",
        "퍼퍼(面包·蓬蓬·泡芙)": r"面包|蓬蓬|泡芙|高蓬", "스탠드 넥(立领)": r"立领", "후드(连帽)": r"连帽", "라운드·V넥(圆领·V领)": r"圆领|V领|v领|V型",
        "발수·방풍(防泼水·拒水·防风)": r"防泼水|拒水|防水|防风", "운동(运动)": r"运动|跑步|健身", "아웃도어(户外)": r"户外|徒步", "여유 핏(宽松·oversize)": r"宽松|oversize|廓形"},
    kr={"구스(구스)": r"구스|goose", "덕(덕다운)": r"덕 ?다운|duck", "경량(경량·라이트·패커블)": r"경량|라이트|light|패커블", "헤비(헤비·볼륨·푸퍼)": r"헤비|heavy|볼륨|벌키|푸퍼|puffer",
        "후드(후드)": r"후드|hood", "스탠드 넥(스탠드·하이넥)": r"스탠드|스탠넥|하이넥|stand", "퀼팅(퀼팅)": r"퀼팅|quilt", "크롭(크롭·숏)": r"크롭|crop|숏|short",
        "발수·방풍(발수·방풍·고어)": r"발수|방풍|고어|gore|윈드", "아웃도어(아웃도어·마운틴)": r"아웃도어|마운틴|outdoor|트레킹", "플리스(플리스·후리스·셰르파)": r"플리스|후리스|fleece|셰르파|쉐르파|보아",
        "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍"})

KW_ITEM["PD"] = KW_ITEM["DV"]   # 12/21 PD FW(패딩 점퍼): 다운 베스트와 같은 충전재·두께·넥·기능 키워드
KW_ITEM["FD"] = dict(   # 12/21 FD FW(플리스 점퍼)
    cn={"양털·셰르파(羊羔绒·羊羔毛)": r"羊羔|仿羊|颗粒绒", "플리스(摇粒绒·抓绒)": r"摇粒绒|抓绒|fleece|极地绒", "산호·밍크(珊瑚绒·貂绒)": r"珊瑚绒|貂绒|水貂",
        "하프집(半拉链·半开襟)": r"半拉|半开|半襟", "스탠드 넥(立领)": r"立领", "후드(连帽)": r"连帽", "리버시블(双面穿)": r"双面", "아웃도어(户外·登山)": r"户外|登山|徒步",
        "레트로(复古·美式)": r"复古|美式|vintage", "두꺼운(加厚·加绒)": r"加厚|加绒", "여유 핏(宽松·oversize)": r"宽松|oversize|廓形"},
    kr={"셰르파·뽀글이(셰르파·보아·뽀글이)": r"셰르파|쉐르파|보아|뽀글|sherpa|boa|부클", "플리스(플리스·후리스)": r"플리스|후리스|fleece", "하프집(하프집·반집업·아노락)": r"하프|반집업|half|아노락",
        "풀집업(집업)": r"집업|zip", "후드(후드)": r"후드|hood", "스탠드 넥(스탠드·하이넥)": r"스탠드|스탠넥|하이넥|stand", "리버시블(리버시블)": r"리버시블|reversible",
        "아웃도어(아웃도어·마운틴)": r"아웃도어|마운틴|outdoor|트레킹", "오버핏(오버·루즈)": r"오버|루즈|over", "그래픽(그래픽·프린트·로고·레터링)": r"그래픽|graphic|프린트|print|로고|logo|레터링|아트웍"})


def market(pack, stem):
    o = {}
    _kw = KW_ITEM.get(stem.split("_")[0]) or {}
    KW_CN, KW_KR = _kw.get("cn") or globals()["KW_CN"], _kw.get("kr") or globals()["KW_KR"]
    f = ROOT / "research/ne" / f"tmall_{stem.split('_')[0]}_{_SN.sales}_products.json"
    _den = stem.split("_")[0] == "DR"   # 12/21 티몰 DR = 원피스 → 데님 셔츠는 WS(셔츠) 상품 중 상품명 牛仔(데님)만
    if _den:
        f = ROOT / "research/ne" / "tmall_WS_26S_products.json"
    if f.exists():
        rows = [r for r in json.loads(f.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
        if _den:
            _all_n, _all_q = len(rows), sum(r["sale_qty"] for r in rows)
            rows = [r for r in rows if "牛仔" in (r.get("product_name") or "")]
        tot = sum(r["sale_qty"] for r in rows)
        per = tot / len(rows)
        kw = {}
        for k, rx in KW_CN.items():
            m = [r for r in rows if re.search(rx, r.get("product_name") or "")]
            q = sum(r["sale_qty"] for r in m)
            kw[k] = dict(n=len(m), qty=q, qty_pct=round(q * 100 / tot, 1), n_pct=round(len(m) * 100 / len(rows), 1),
                         per_item=round(q / len(m)) if m else None, per_vs_all=round((q / len(m)) / per * 100) if m else None,
                         top=[dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"]) for r in sorted(m, key=lambda r: -r["sale_qty"])[:3]])
        o["tmall"] = dict(source=f"丰潮 API 티몰 {stem.split('_')[0]} 신상 판매({_SN.tmall_win[0]}~{_SN.tmall_win[1][5:]}) 판매량 상위 1,000개, MLB 제외", n=len(rows), qty=tot, per_item=round(per), kw=kw)
        if _den:
            o["tmall"].update(source=f"丰潮 API 티몰 WS(셔츠) 신상 판매({_SN.tmall_win[0]}~{_SN.tmall_win[1][5:]}) 판매량 상위 1,000개 중 상품명에 牛仔(데님)가 있는 상품, MLB 제외",
                              ws_n=_all_n, ws_qty=_all_q, qty_pct_of_ws=round(tot * 100 / _all_q, 1))
    br = [v for v in pack["market_items"].values() if v["src"] == "브랜드"]
    o["brands"] = dict(n=len(br), n_brand=len({v["brand"] for v in br}), kw={k: dict(n=c, pct=round(c * 100 / max(len(br), 1), 1)) for k, rx in KW_KR.items()
                                                                     for c in [sum(bool(re.search(rx, v["name"], re.I)) for v in br)]})
    bl = defaultdict(list)
    for v in br:
        bl[v.get("lifestyle") or "기타"].append(v)
    o["brands"]["by_lifestyle"] = {ls: dict(n=len(vs), graphic_pct=round(sum(bool(re.search(KW_KR["그래픽(그래픽·프린트·로고·레터링)"], v["name"], re.I)) for v in vs) * 100 / len(vs), 1))
                                   for ls, vs in bl.items() if len(vs) >= 50}
    mu = [v for v in pack["market_items"].values() if v["src"] == "무신사"]
    md = defaultdict(list)
    for v in mu:
        md[(v.get("labels") or {}).get("design") or "미분류"].append(v)
    o["musinsa"] = dict(n=len(mu), period=pack["market"]["musinsa"]["period"], design={k: dict(n=len(vs), pct=round(len(vs) * 100 / max(len(mu), 1), 1), pts_med=statistics.median([float(x.get("points") or 0) for x in vs]),
                                                                                       price_med=statistics.median([float(x.get("price") or 0) for x in vs])) for k, vs in md.items() if len(vs) >= 5},
                        kw={k: sum(bool(re.search(rx, v["name"], re.I)) for v in mu) for k, rx in KW_KR.items()},
                        category=pack["market"]["musinsa"]["category_share"], reviews=pack["market"]["musinsa"]["reviews"]["themes"], n_reviews=pack["market"]["musinsa"]["reviews"]["reviews"])
    sn = pack["sns"]
    o["insta"] = dict(period=sn["period"], season_posts=sn["season_posts"], accounts=sn["accounts"], design=sn["season"]["design"], pattern=sn["season"]["pattern"], fit=sn["season"]["fit"],
                      len=sn["season"]["len"], eng=sn["eng_median_season"]["design"], eng_pattern=sn["eng_median_season"]["pattern"])
    rd = pack.get("red") or {}
    if rd:
        o["red"] = {k: rd[k] for k in ("window", "season", "latest", "monthly")}
    v = (pack.get("china_weekly") or {}).get("voc")   # 12/21 중국 VOC 가 없는 품목도 있음
    if not v:
        return o
    o["voc_cn"] = dict(n_resp=v["n_resp"], n_styles=v["n_styles"], n_shops=v["n_shops"], overall=v["cat_overall"], dims=v["cat_dim"], overview=v["overview"],
                       cross=[dict(key=c["key"], rows=[dict(val=r["val"], n=r.get("n_styles"), top_neg=(r.get("all") or {}).get("top_neg"), top_pos=(r.get("all") or {}).get("top_pos"),
                                                               neg1=((r.get("all") or {}).get("concl") or {}).get("neg1")) for r in c["rows"]]) for c in v["cross"]])
    return o


def main():
    stem = sys.argv[1]
    item = stem.split("_")[0]
    pack = json.loads(((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json").read_text(encoding="utf-8"))
    global _CAX
    if _SN.acc:   # 12/22 ACC: 칸 = 라이프스타일 × 그룹 칸 축(볼캡 = FIT_INFO1, 가방 = 크기 등, scale.cell_axis)
        import scale as _SC
        _CAX = _SC.cell_axis(pack)
    o, S, LY, NY = own(pack, item)
    if _SN.acc:   # 12/22 ACC: 모델 판정·물량은 기존 용품 규칙(acc_v2 호조·보통·부진, 목표 재고 주수 물량)
        # 12/22 용품 v2(agent/NE_ACC_V2_PLAN.md): 판정 = 주평균 기간 판매 + 재고 주수(판매율은 보조), 기간 판매 진단 자료 accp.json
        import ne_acc_period as _AP
        _A = _AP.compute(stem, pack)
        _AP.apply(_v2_of(pack), _A)
        (ROOT / "review/new" / f"{stem}_accp.json").write_text(json.dumps(_A, ensure_ascii=False, indent=1), encoding="utf-8")
        M = models27_acc(o, NY, pack)
        P = plan_acc(M, pack, stem)
    else:
        M = models27(o, NY)
        P = plan28(M)
    calc = dict(stem=stem, own=o, models27=M, plan=P, market=market(pack, stem),
                verdict_count=dict(Counter(m["verdict"] for m in M)))
    od = ROOT / "review/new"
    od.mkdir(parents=True, exist_ok=True)
    (od / f"{stem}_calc.json").write_text(json.dumps(calc, ensure_ascii=False, indent=1), encoding="utf-8")
    L = [f"# {stem} 새 판 계산", "", f"평균 {_SN.sales} {o['avg']} · {_SN.ly} 마감 {o['ly_avg']} · 모델 {_SN.sales} {o['n26']} / {_SN.ly} {o['n25']} / {_SN.base} {o['n27']}", ""]
    for r in REG:
        cf = [f for f in o["combos"][r] if f["verdict"] == "확실"]
        L += [f"## 조합 {RN[r]} — 확실 {len(cf)}개 ({_SN.sales}만 {len(o['combos'][r]) - len(cf)}개)", "", f"| 조합 | 방향 | {_SN.sales} 모델 | {_SN.sales} | 1위 뺀 | {_SN.ly}(모델) | 조합 효과 | {_SN.base} 모델 |", "|---|---|---:|---:|---:|---|---:|---:|"]
        L += [f"| {f['name']} | {f['dir']} | {f['n']} | {f['st']} | {f['ex_top_st']} | {f['ly_st']}({f['ly_n']}) | {f['effect']} | {f['ny_n']} |" for f in cf]
        L.append("")
    L += ["## 단독 값 확실", ""]
    for c, d in o["singles"].items():
        for v, row in d.items():
            for r in REG:
                j = row.get(r)
                if j and j["verdict"] == "확실":
                    L.append(f"- {c} {row['name']} · {RN[r]} {j['dir']} {j['st']} ({_SN.ly} {j['ly_st']}) · {_SN.base} {row['ny_n']}")
    L += ["", f"## {_SN.base} 모델 판정 {calc['verdict_count']}", ""]
    for m in M:
        L.append(f"- {m['code']} {m['name']} [{m['lifestyle']} × {m['fit']}] **{m['verdict']}** · 한국 {m['KOR']['verdict']} {m['KOR']['high'][:2]}/{m['KOR']['low'][:2]} · 중국 {m['CHN']['verdict']} {m['CHN']['high'][:2]}/{m['CHN']['low'][:2]} · 변경 {[(c['frm'], c['to']) for c in m['change']][:2]} · 발주 {m['ord_kor']:.0f}/{m['ord_chn']:.0f}")
    L += ["", f"## {_SN.plan} 구성", "", f"제외 후보 {len(P['cut'])} · 사양 변경 후보 {len(P['change'])} · 지역 재배정 {len(P['shift'])}", json.dumps(P["moves"], ensure_ascii=False), json.dumps(P["shift"], ensure_ascii=False)[:800], "", "## 칸 안 사양(8%p 이상)", ""]
    for k, c in sorted(o["cells"].items(), key=lambda kv: -kv[1]["n"]):
        L.append(f"- {k} ({_SN.sales} {c['n']}개, {c['st']}, {_SN.base} {c['ny_n']}개): " + "; ".join(f"{x['region']} {x['name']} {x['st']}({x['n']}) vs {x['cell_st']}" for x in c["spec"][:6]))
    L += ["", "## 티몰 키워드", ""]
    for k, x in (calc["market"].get("tmall") or {}).get("kw", {}).items():
        L.append(f"- {k}: 상품 {x['n']}({x['n_pct']}%) 판매량 {x['qty_pct']}% · 상품당 판매량 = 전체의 {x['per_vs_all']}%")
    (od / f"{stem}_calc.md").write_text("\n".join(L), encoding="utf-8")
    print(stem, "확실 조합", {r: sum(f["verdict"] == "확실" for f in o["combos"][r]) for r in REG}, "모델 판정", calc["verdict_count"], "제외", len(P["cut"]), "변경", len(P["change"]))


if __name__ == "__main__":
    main()
