"""12/21 새 판 DS_28S(데님 스커트) 원고 — 짧은 판(ne_label_pick SHORT 품목: 모델이 적어 라벨 컬럼 판정 대신 라이프스타일 × 핏 위주).
출력 형식은 ne_write_WS.py · ne_write_DP.py 와 같다. 숫자는 review/new/DS_28S_calc.json · 팩(override packs/DS_28S.json) ·
research/ne/gap_DS_28S.json 에서만 가져오고 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
DS 사정
  - 26S 모델 7개 · 25S 8개 · 27S 6개. 모두 Street · WOMEN'S. 26S 판매율 55.3%(한국 42.5, 중국 57.3), 25S 마감 56.4%(한국 46.4, 중국 57.2).
  - 라벨 컬럼 판정 없음(SHORT 품목) → 단독 값·조합 0개, 27S 모델 6개 모두 '근거 없음', 제외 후보 0 → 28S 물량 = 27S 발주(한국 1,100 · 중국 18,854).
  - 핏: 26S A Line 4개 57.3%(판매 수량의 65.7%)인데 27S A Line 0개. 다만 A Line 판매는 3FDSB0263(베이직 스몰로고 카고 랩스커트, 73.7%) 하나가 이끌었고,
    이 모델을 빼면 A Line 3개 판매율은 37.8%. 상품명 '베이직 카고 미니'는 25S(3FDSB0153 76.1%)·26S 모두 1위(모델 1개씩).
    27S는 H Line 4개(중국 13,825pcs, 중국 27S 발주의 73%)인데 26S H Line은 한국 롱스커트 1개뿐(한국 29.0%) → 중국 판매 이력 없음.
  - 기장: Long 26S 1개 42.5%, 25S 2개 34.0% — 두 해 모두 평균보다 낮음. 시장(경쟁사 75%·무신사 미디·롱)은 무릎 아래가 많지만 롱 기장은 넣지 않음.
    인스타·RED 기장 라벨은 상의 기준이라 쓰지 않는다(ne_market_gap DS 대응에서 비교 제외).
  - 워싱 칸(WASHED)은 DS 팩에 없다 → 워싱 분석 없음.
  - 시장: 티몰 DS 상품 0개(자료 없음 블록), 중국 VOC 없음, MLB 한국 후기 없음. 시장 추가 = Street × A Line(A Line Skirt) 3개 시험(gap).
  - 컬러: 26S black 컬러 단위 1개(3FDSB0263 Black)가 한국 83.3%·중국 72.7%, 27S black 발주 0, 시장 black 15~27%. 단위 1개라 신호.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_DS.py  →  analysis/new/DS_28S.json
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DS_28S", "DS"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
I = PK["internal"]
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL, LYL = I["styles"]["cy_all"], I["styles"]["ly_all"]
CY = {s["part_cd"]: s for s in CYL}
LY = {s["part_cd"]: s for s in LYL}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


def get(path, root=None):
    o = C if root is None else root
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def E(value, label, ref):
    return {"ref": ref, "value": value, "label": label}


R = lambda path, label: {"ref": "calc." + path, "value": get(path), "label": label}
GE = lambda path, label: {"ref": "gap." + path, "value": get(path, G), "label": label}
f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{CY[code]['prdt_nm'].strip()}({code})"
nm25 = lambda code: f"{LY[code]['prdt_nm'].strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
S26 = lambda code, field, label: E(CY[code][field], f"{code} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")

AXI = {a["key"]: i for i, a in enumerate(I["axes"])}
AXV = lambda key, val, field: next(r for r in I["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(I["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


CELLS = I["scale"]["category"]["cells"]["rows"]
ci = lambda ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == "Street" and x["fit"] == ft)


def CELLV(ft, *path):
    o = CELLS[ci(ft)]
    for p in path:
        o = o[p]
    return o


CELL = lambda ft, path, label: E(CELLV(ft, *path.split(".")), f"Street × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ft)}.{path}")

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "DS 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "DS 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
SUM = I["summary"]
SUMR = lambda reg, per, f, label: E(SUM[reg][per][f], label, f"pack.internal.summary.{reg}.{per}.{f}")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
q = lambda ms_, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms_))
QE = lambda ms_, r, label: E(q(ms_, r), label, "calc.models27 (27S 발주 합계)")


# ── 팩 스타일 표 합산(상품명 묶음 · 입고 1위 뺀 A Line) ─────────────────
def agg(rows, flt, ly=False):
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
    s = dict(n=0, stor=0.0, sale=0.0, KORs=0.0, KORa=0.0, CHNs=0.0, CHNa=0.0)
    for x in rows:
        if not flt(x):
            continue
        s["n"] += 1
        s["stor"] += x.get(fs) or 0
        s["sale"] += x.get(fa) or 0
        for r in ("KOR", "CHN"):
            g = (x.get("reg") or {}).get(r) or {}
            s[r + "s"] += g.get(fs) or 0
            s[r + "a"] += g.get(fa) or 0
    st = lambda a, b: round(a * 100 / b, 1) if b else None
    return dict(n=s["n"], st=st(s["sale"], s["stor"]), KOR=st(s["KORa"], s["KORs"]), CHN=st(s["CHNa"], s["CHNs"]), stor=round(s["stor"]), sale=round(s["sale"]))


nmx = lambda x: x.get("prdt_nm") or ""
fit_ = lambda x: (x.get("labels") or {}).get("FIT_INFO1")
len_ = lambda x: (x.get("labels") or {}).get("LENGTH_NM")
AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


TOP = "3FDSB0263"     # 26S 입고·판매 1위(베이직 스몰로고 카고 랩스커트, A Line)
TOP25 = "3FDSB0153"   # 25S 판매율 1위(베이직 플리츠 카고 데님 스커트)
is_bcm = lambda x: "베이직" in nmx(x) and "카고" in nmx(x) and len_(x) == "Mini"
alx = A_("alx", "26S A Line 중 3FDSB0263을 뺀 모델", lambda x: fit_(x) == "A Line" and x["part_cd"] != TOP)
bcm26 = A_("bcm26", "26S 상품명 베이직·카고 Mini 모델", is_bcm)
bcm25 = A_("bcm25", "25S 상품명 베이직·카고 Mini 모델", is_bcm, ly=True)
lg26 = A_("lg26", "26S 상품명 모노그램·메가그램 모델", lambda x: bool(re.search("모노그램|메가그램", nmx(x))))
lg25 = A_("lg25", "25S 상품명 모노그램·메가그램 모델", lambda x: bool(re.search("모노그램|메가그램", nmx(x))), ly=True)
vs26 = A_("vs26", "26S 상품명 바시티 모델", lambda x: "바시티" in nmx(x))
vs25 = A_("vs25", "25S 상품명 바시티 모델", lambda x: "바시티" in nmx(x), ly=True)
top_stor_pct = round(CY[TOP]["stor"] * 100 / CELLV("A Line", "stor_cy"), 1)
top_sale_pct = round(CY[TOP]["sale"] * 100 / SUM["TTL"]["cy"]["sale"], 1)
TOPE = [S26(TOP, "st", "26S 판매율"), E(top_stor_pct, "26S A Line 입고 중 3FDSB0263 비중(%)", "계산: 3FDSB0263 입고 ÷ Street × A Line 입고"),
        E(top_sale_pct, "DS 26S 판매 중 3FDSB0263 비중(%)", "계산: 3FDSB0263 판매 ÷ DS 26S 판매"), AE("alx", "st", "판매율"), AE("alx", "n", "모델 수")]

# ── 27S 구성 센 수 ─────────────────────────────────────────────
hl27 = [m for m in M if m["fit"] == "H Line"]
pf27 = [m for m in M if m["fit"] in ("Pleats", "Flare")]
kor27 = [m for m in M if m["ord_kor"] > 0]
lg27 = [m for m in M if re.search("모노그램|메가그램", m["name"])]
cg27 = [m for m in M if "카고" in m["name"]]
CNT = {"n27": len(M), "cut": 0, "shift": 0, "up": 0, "hold": 0, "change": len(PL["change"]), "none": 0, "chg_v": 0,
       "nob": sum(m["verdict"] == "근거 없음" for m in M), "hl27": len(hl27), "pf27": len(pf27), "kor27": len(kor27),
       "al27": sum(m["fit"] == "A Line" for m in M), "long27": AXV("LENGTH_NM", "Long", "ny_n"), "lg27": len(lg27), "cg27": len(cg27)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수", "hl27": "27S H Line 모델 수",
      "pf27": "27S Pleats·Flare 모델 수", "kor27": "27S 한국 발주 모델 수", "al27": "27S A Line 모델 수", "long27": "27S Long 기장 모델 수",
      "lg27": "27S 상품명 모노그램·메가그램 모델 수", "cg27": "27S 상품명 카고 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
hl_cq = q(hl27, "CHN")
hl_pct = round(hl_cq * 100 / mv["CHN"]["total27"], 1)
HLE = [QE(hl27, "CHN", "27S H Line 중국 발주(pcs)"), E(hl_pct, "중국 27S 발주 중 H Line 비중(%)", "계산: H Line 중국 발주 ÷ 중국 27S 발주")]
kor_dn = round((1 - mv["KOR"]["total27"] / SUM["KOR"]["cy"]["stor"]) * 100, 1)
KW = I["scale"]["category"]["growth"]["KOR"]["kw"]
kwi = lambda k: next(i for i, x in enumerate(KW) if x["kwd"] == k)
KWE = lambda k: E(-KW[kwi(k)]["yoy"], f"네이버 '{k}' 검색량 전년 같은 주 대비 감소(%)", f"pack.internal.scale.category.growth.KOR.kw.{kwi(k)}.yoy (부호 바꿈)")
KWV = lambda k: -KW[kwi(k)]["yoy"]

# 시장 추가(gap) — Street × A Line
add0 = G["adds"][0] if G["adds"] else None
tr0 = (add0 or {}).get("trial") or {}
ref0 = (add0 or {}).get("ref") or {}
ADDE = ([GE("adds.0.n", "시장 추가 모델 수"), GE("adds.0.trial.KOR.total", "한국 시험 물량(pcs)"), GE("adds.0.trial.CHN.total", "중국 시험 물량(pcs)"),
         GE("adds.0.trial.KOR.per_model", "한국 모델당 시험 물량(pcs)"), GE("adds.0.trial.CHN.per_model", "중국 모델당 시험 물량(pcs)"), GE("lead_weeks", "리드타임 주수(임시)")] if add0 else [])
GD = {r["value"]: (i, r) for i, r in enumerate(G["axes"]["design"]["rows"])}
GDE = lambda v, src: E(GD[v][1]["mkt"][src], f"{src} {v} 비중(%)", f"gap.axes.design.rows.{GD[v][0]}.mkt.{src}")
GDV = lambda v, src: GD[v][1]["mkt"][src]
GF = {r["value"]: (i, r) for i, r in enumerate(G["axes"]["fit"]["rows"])}
GFE = lambda v, src: E(GF[v][1]["mkt"][src], f"{src} {v} 핏 비중(%)", f"gap.axes.fit.rows.{GF[v][0]}.mkt.{src}")
GL = {r["value"]: (i, r) for i, r in enumerate(G["axes"]["len"]["rows"])}
GLE = lambda v, src: E(GL[v][1]["mkt"][src], f"{src} {v} 기장 비중(%)", f"gap.axes.len.rows.{GL[v][0]}.mkt.{src}")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 데님 스커트(DS) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"26S 판매량은 {n0(SUM['TTL']['cy']['sale'])}pcs로 25S 같은 주차보다 {f1(-SUM['TTL']['sale_yoy_same_week_pct'])}% 적었습니다. 모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개이고, 모두 Street 라이프스타일의 여성 모델입니다. "
                     "DS는 모델이 적어 컬럼별 라벨 판정을 하지 않고, 핏·기장과 상품명 묶음, 컬러, 시장 비교만 봤습니다.",
                ev=avg_ev + [SUMR("TTL", "cy", "sale", "26S 판매(pcs)"), E(-SUM["TTL"]["sale_yoy_same_week_pct"], "25S 같은 주차 대비 판매 감소(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct (부호 바꿈)"),
                             R("own.n26", "26S DS 모델 수"), R("own.n25", "25S DS 모델 수"), R("own.n27", "27S DS 발주 모델 수")])
p1_method = dict(text="26S 모델이 7개뿐이라 라벨값마다 모델 3개 이상을 모으기 어려워, 핏(Street × 핏 칸)과 기장, 상품명 묶음의 판매율을 DS 평균과 비교했습니다. "
                      "25S 마감에도 같은 쪽이면 '두 해'로 적었고, 모델이 1~2개인 결과는 '신호'로만 적었습니다. 입고가 가장 많은 모델 한 개가 결과를 끌어올렸는지도 함께 봤습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="핏 · A Line 높음(한 모델에 쏠림)",
         text=f"A Line 모델 {AXV('FIT_INFO1','A Line','cy_n')}개의 26S 판매율은 {f1(AXV('FIT_INFO1','A Line','cy_st'))}%(한국 {f1(AXV('FIT_INFO1','A Line','kor_st'))}%, 중국 {f1(AXV('FIT_INFO1','A Line','chn_st'))}%)로 DS 평균보다 높았고, DS 26S 판매 수량의 {f1(AXV('FIT_INFO1','A Line','cy_sale_pct'))}%가 A Line 모델에서 나왔습니다. "
              f"그런데 {nm26(TOP)} 한 모델이 A Line 입고의 {f1(top_stor_pct)}%를 차지했고 판매율은 {f1(CY[TOP]['st'])}%였습니다. 이 모델을 빼면 나머지 A Line {alx['n']}개의 판매율은 {f1(alx['st'])}%로 DS 평균보다 낮습니다. "
              f"25S에는 A Line 라벨 모델이 없어 두 해 비교는 하지 못했고, 27S 발주에도 A Line 모델은 {CNT['al27']}개입니다.",
         ev=[AX("FIT_INFO1", "A Line", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "A Line", "cy_st", "26S 판매율"), AX("FIT_INFO1", "A Line", "kor_st", "한국 26S 판매율"), AX("FIT_INFO1", "A Line", "chn_st", "중국 26S 판매율"),
             AX("FIT_INFO1", "A Line", "cy_sale_pct", "26S 판매 수량 비중(%)")] + TOPE + CE("al27")),
    dict(tag="상품명 · 베이직 카고 Mini 두 해 1위(신호)",
         text=f"상품명에 '베이직'과 '카고'가 함께 들어간 Mini 기장 모델은 두 해 모두 판매율 1위였습니다. 26S {nm26(TOP)}는 {f1(bcm26['st'])}%, 25S {nm25(TOP25)}는 마감 판매율 {f1(bcm25['st'])}%로, 각 시즌 DS 평균({f1(A['ALL'])}%, {f1(LA['ALL'])}%)보다 높았습니다. "
              f"시즌마다 모델이 {bcm26['n']}개뿐이라 신호로만 봅니다. 27S 발주에서 상품명에 '카고'가 들어간 모델은 {CNT['cg27']}개({nm27('3FDSS0173')})이고, H Line 핏입니다.",
         ev=[AE("bcm26", "st", "판매율"), AE("bcm26", "n", "모델 수"), AE("bcm25", "st", "마감 판매율"), avg_ev[0], avg_ev[3]] + CE("cg27")),
    dict(tag="기장 · Long 두 해 낮음",
         text=f"Long 기장 모델의 판매율은 26S {f1(AXV('LENGTH_NM','Long','cy_st'))}%(모델 {AXV('LENGTH_NM','Long','cy_n')}개), 25S 마감 {f1(AXV('LENGTH_NM','Long','ly_cl_st'))}%(모델 {AXV('LENGTH_NM','Long','ly_n')}개)로 두 해 모두 DS 평균보다 낮았습니다. "
              f"Mini 기장 모델은 26S {f1(AXV('LENGTH_NM','Mini','cy_st'))}%(모델 {AXV('LENGTH_NM','Mini','cy_n')}개), 25S 마감 {f1(AXV('LENGTH_NM','Mini','ly_cl_st'))}%(모델 {AXV('LENGTH_NM','Mini','ly_n')}개)였습니다. 27S 발주 모델 {CNT['n27']}개는 모두 Mini 기장입니다.",
         ev=[AX("LENGTH_NM", "Long", "cy_st", "26S 판매율"), AX("LENGTH_NM", "Long", "cy_n", "26S 모델 수"), AX("LENGTH_NM", "Long", "ly_cl_st", "25S 마감 판매율"), AX("LENGTH_NM", "Long", "ly_n", "25S 모델 수"),
             AX("LENGTH_NM", "Mini", "cy_st", "26S 판매율"), AX("LENGTH_NM", "Mini", "cy_n", "26S 모델 수"), AX("LENGTH_NM", "Mini", "ly_cl_st", "25S 마감 판매율"), AX("LENGTH_NM", "Mini", "ly_n", "25S 모델 수")] + CE("n27")),
    dict(tag="핏 · Pleats 두 해(신호)",
         text=f"Pleats 모델의 판매율은 26S {f1(AXV('FIT_INFO1','Pleats','cy_st'))}%(모델 {AXV('FIT_INFO1','Pleats','cy_n')}개), 25S 마감 {f1(AXV('FIT_INFO1','Pleats','ly_cl_st'))}%(모델 {AXV('FIT_INFO1','Pleats','ly_n')}개)였습니다. "
              f"26S는 DS 평균보다 낮고 25S는 높아 방향이 엇갈렸고, 26S 한국 판매율은 {f1(AXV('FIT_INFO1','Pleats','kor_st'))}%로 낮았습니다. 27S 발주에는 Pleats 모델이 {AXV('FIT_INFO1','Pleats','ny_n')}개 있습니다.",
         ev=[AX("FIT_INFO1", "Pleats", "cy_st", "26S 판매율"), AX("FIT_INFO1", "Pleats", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "Pleats", "ly_cl_st", "25S 마감 판매율"), AX("FIT_INFO1", "Pleats", "ly_n", "25S 모델 수"),
             AX("FIT_INFO1", "Pleats", "kor_st", "한국 26S 판매율"), AX("FIT_INFO1", "Pleats", "ny_n", "27S 모델 수")]),
    dict(tag="상품명 · 모노그램·바시티",
         text=f"상품명에 모노그램·메가그램이 들어간 모델은 26S {f1(lg26['st'])}%(모델 {lg26['n']}개)로 DS 평균보다 낮았지만, 25S 마감은 {f1(lg25['st'])}%(모델 {lg25['n']}개)로 평균보다 높아 두 해 결과가 엇갈렸습니다. "
              f"바시티 모델은 26S {f1(vs26['st'])}%(모델 {vs26['n']}개), 25S 마감 {f1(vs25['st'])}%(모델 {vs25['n']}개)로 두 해 모두 평균보다 낮았습니다. 27S 발주에는 바시티 모델이 없고, 모노그램·메가그램 모델은 {CNT['lg27']}개입니다.",
         ev=[AE("lg26", "st", "판매율"), AE("lg26", "n", "모델 수"), AE("lg25", "st", "마감 판매율"), AE("lg25", "n", "모델 수"), AE("vs26", "st", "판매율"), AE("vs26", "n", "모델 수"),
             AE("vs25", "st", "마감 판매율"), AE("vs25", "n", "모델 수")] + CE("lg27")),
]
combos = [dict(tag="판정 없음", text=f"DS는 26S 모델이 {O['n26']}개뿐이라 라벨 컬럼 판정을 하지 않았고, 그래서 단독 값과 조합 판정이 없습니다. 위 카드는 핏·기장·상품명으로 직접 묶어 본 결과입니다.",
               ev=[R("own.n26", "26S 모델 수")])]
effects = []

cells_note = dict(text=f"26S Street × A Line 모델 {CELLV('A Line','n_cy')}개의 판매율은 {f1(CELLV('A Line','st_cy'))}%, Street × Pleats {CELLV('Pleats','n_cy')}개는 {f1(CELLV('Pleats','st_cy'))}%, Street × H Line {CELLV('H Line','n_cy')}개는 {f1(CELLV('H Line','st_cy'))}%였습니다. "
                       f"27S 발주는 Street × H Line {CELLV('H Line','n_base')}개(한국 {n0(CELLV('H Line','reg','KOR','ord'))}pcs, 중국 {n0(CELLV('H Line','reg','CHN','ord'))}pcs)가 가장 많고, 26S 판매가 가장 많았던 Street × A Line은 {CELLV('A Line','n_base')}개입니다. "
                       f"26S H Line은 한국 롱스커트 {CELLV('H Line','reg','KOR','n')}개뿐이라 중국 판매 이력이 없습니다.",
                  ev=[CELL("A Line", "n_cy", "26S 모델 수"), CELL("A Line", "st_cy", "26S 판매율"), CELL("Pleats", "n_cy", "26S 모델 수"), CELL("Pleats", "st_cy", "26S 판매율"),
                      CELL("H Line", "n_cy", "26S 모델 수"), CELL("H Line", "st_cy", "26S 판매율"), CELL("H Line", "n_base", "27S 모델 수"), CELL("H Line", "reg.KOR.ord", "한국 27S 발주(pcs)"),
                      CELL("H Line", "reg.CHN.ord", "중국 27S 발주(pcs)"), CELL("A Line", "n_base", "27S 모델 수"), CELL("H Line", "reg.KOR.n", "한국 26S 모델 수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
mu, ig, br = MK["musinsa"], MK["insta"], MK["brands"]
rd, rl = MK["red"]["season"], MK["red"]["latest"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
MKC = C["color"]["market"]
CWL = PK["market"]["competitors"]["all_product_weighted"]["len"]
p2 = [
    dict(src="티몰", title="티몰 순위·라벨 비중 자료에 데님 스커트가 없습니다",
         saw="티몰 월간 판매 순위·라벨 비중 자료(V_TMALL_LABEL_SHARE)에는 데님 스커트 카테고리가 없어, 중국 온라인 시장의 핏·기장·컬러 비중은 확인하지 못했습니다. 다른 품목의 티몰 비중으로 대신하지 않았습니다. 丰潮 수집 점포의 데님 스커트(牛仔半裙) 신상 판매 상위 상품은 아래 중국 시장 칸에 사진으로만 남겼고, 수집 점포 신상만 본 자료라 시장 비중 판정에는 쓰지 않았습니다. 중국 매장 조사(VOC)에도 데님 스커트 자료가 없습니다.",
         compare="중국 비중 판단은 MLB 26S 중국 판매율과 RED 게시물로만 했습니다.",
         use="28S 중국 물량은 2027년 4월 27S 중국 판매율을 본 뒤 다시 정합니다.",
         ev=[], verdict={"A Line": "자료 없음", "롱 기장": "자료 없음", "black": "자료 없음", "H Line": "자료 없음"}),
    dict(src="무신사", title="무신사 데님 스커트 랭킹은 미디·롱스커트가 대부분이었습니다",
         saw=f"무신사 데님 스커트 랭킹 상품 {mu['n']}개(8/6~8/27) 중 {mu['design']['Column Skirt']['n']}개({f1(mu['design']['Column Skirt']['pct'])}%)가 Column Skirt였고, 가격 가운데값은 {n0(mu['design']['Column Skirt']['price_med'])}원이었습니다. "
             f"랭킹 카테고리 비중은 미디스커트 {f1(mu['category']['미디스커트'])}%, 롱스커트 {f1(mu['category']['롱스커트'])}%, 미니스커트 {f1(mu['category']['미니스커트'])}%였습니다. "
             f"컬러 라벨이 붙은 상품의 컬러 비중은 navy {f1(MKC['musinsa']['dist']['navy'])}%, grey {f1(MKC['musinsa']['dist']['grey'])}%, black {f1(MKC['musinsa']['dist']['black'])}%였습니다.",
         compare="무신사 랭킹은 무릎 아래 기장이 대부분이라, MLB 26S·25S에서 Long 기장 판매율이 낮았던 결과와 다릅니다. MLB 상품은 무신사에 입점하지 않아 한국 온라인 시장의 참고 지표로만 봅니다.",
         use="롱 기장은 MLB 손님층에서 두 해 모두 낮았으므로 28S에 넣지 않고, A Line 시험 모델도 Mini 기장으로 둡니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Column Skirt.n", "Column Skirt 상품 수"), R("market.musinsa.design.Column Skirt.pct", "Column Skirt 비중(%)"),
             R("market.musinsa.design.Column Skirt.price_med", "Column Skirt 가격 가운데값(원)"), R("market.musinsa.category.미디스커트", "미디스커트 비중(%)"), R("market.musinsa.category.롱스커트", "롱스커트 비중(%)"),
             R("market.musinsa.category.미니스커트", "미니스커트 비중(%)")] + [R(f"color.market.musinsa.dist.{k}", f"무신사 {k} 비중(%)") for k in ("navy", "grey", "black")],
         verdict={"A Line": "자료 적음", "롱 기장": "같음", "black": "같음", "H Line": "자료 적음"}),
    dict(src="무신사 후기", title="무신사 데님 스커트 후기는 기장 이야기가 가장 많았고, 낮은 평점 후기는 없었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%로 가장 많았고(평균 평점 {rv['기장']['avg_grade']:.2f}점), 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제도 {low_t['theme']}({low_t['avg_grade']:.2f}점)라 불만이 뚜렷한 주제는 없었습니다. 기장 후기에는 키가 작아도 길이가 적당하다는 내용이 많았습니다.",
         compare="후기 수가 적고 대부분 미디·롱스커트 후기라, MLB Mini 스커트의 사양 판단에 직접 쓰지 않습니다. MLB 한국 고객 후기 자료는 없습니다.",
         use="28S 품평에서 Mini 기장의 앞뒤 길이와 허리 사이즈를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["기장"]["avg_grade"], "기장 평균 평점", "calc.market.musinsa.reviews"),
             E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 데님 스커트는 A Line 스커트가 절반이었고, 핏은 레귤러가 대부분이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 스커트 상품 {n0(br['n'])}개 중(상품 수 가중) 디자인은 A Line Skirt {f1(GDV('A Line Skirt','경쟁사'))}%, Column Skirt {f1(GDV('Column Skirt','경쟁사'))}%, sheath skirt {f1(GDV('sheath skirt','경쟁사'))}% 순이었습니다. "
             f"핏은 레귤러가 {f1(GF['레귤러'][1]['mkt']['경쟁사'])}%였고, 기장 라벨이 붙은 상품 {CWL['n']}개 중 롱(무릎+)이 {f1(GL['롱(무릎+)'][1]['mkt']['경쟁사'])}%였습니다. "
             f"컬러는 blue {f1(MKC['competitors']['all']['dist']['blue'])}%, black {f1(MKC['competitors']['all']['dist']['black'])}%, navy {f1(MKC['competitors']['all']['dist']['navy'])}% 순이었습니다.",
         compare=f"경쟁사에서 가장 많은 A Line 스커트는 MLB 26S 판매가 가장 많았던 핏과 같지만, MLB 27S 발주에는 A Line 모델이 없습니다. 반대로 MLB 27S 발주의 중심인 H Line(sheath skirt에 가까움)은 경쟁사에서 적었습니다. 경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품입니다.",
         use="Street 라이프스타일에 A Line 데님 스커트를 시험 물량으로 추가하고, black은 기존 모델 컬러 추가 후보로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GDE("A Line Skirt", "경쟁사"), GDE("Column Skirt", "경쟁사"), GDE("sheath skirt", "경쟁사"),
             GFE("레귤러", "경쟁사"), E(CWL["n"], "경쟁사 기장 라벨 상품 수", "pack.market.competitors.all_product_weighted.len.n"), GLE("롱(무릎+)", "경쟁사")] +
            [R(f"color.market.competitors.all.dist.{k}", f"경쟁사 {k} 비중(%)") for k in ("blue", "black", "navy")],
         verdict={"A Line": "같음", "롱 기장": "같음", "black": "같음", "H Line": "다름"}),
    dict(src="인스타", title="인스타 착장 게시물의 데님 스커트는 sheath skirt가 가장 많았습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 sheath skirt가 {f1(ig['design']['dist']['sheath skirt'])}%, Column Skirt가 {f1(ig['design']['dist']['Column Skirt'])}%, Utility Skirt가 {f1(ig['design']['dist']['Utility Skirt'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다). "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건 중 슬림 핏이 {f1(ig['fit']['dist']['슬림'])}%였고, 컬러 라벨 게시물 {MKC['insta']['season']['labeled_posts']}건에서는 blue {f1(MKC['insta']['season']['dist']['blue'])}%, black {f1(MKC['insta']['season']['dist']['black'])}%였습니다.",
         compare="인스타에서 sheath skirt가 많은 결과는 MLB 27S 발주가 H Line 중심인 구성과 같습니다. A Line 스커트는 인스타 라벨에 거의 없어 경쟁사·RED와 다릅니다. 인스타 기장 라벨은 상의 기준이라 스커트 기장 비교에는 쓰지 않았습니다.",
         use="27S H Line 모델은 27S 발주대로 두고, 2027년 4월 27S 중국 판매율로 28S 물량을 다시 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.sheath skirt", "sheath skirt 비중(%)"),
             R("market.insta.design.dist.Column Skirt", "Column Skirt 비중(%)"), R("market.insta.design.dist.Utility Skirt", "Utility Skirt 비중(%)"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("color.market.insta.season.labeled_posts", "컬러 라벨 게시물 수")] +
            [R(f"color.market.insta.season.dist.{k}", f"인스타 {k} 비중(%)") for k in ("blue", "black")],
         verdict={"A Line": "다름", "롱 기장": "자료 없음", "black": "같음", "H Line": "같음"}),
    dict(src="RED", title="RED 착장 게시물의 데님 스커트는 A Line 스커트가 절반 이상이었습니다",
         saw=f"샤오홍슈(RED) 26S 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, 수집은 8/11~8/31만 있음)에서 A Line Skirt가 {f1(rd['design']['dist']['A Line Skirt'])}%였고, 핏은 레귤러가 {f1(rd['fit']['dist']['레귤러'])}%였습니다. "
             f"9/7~11/22 최근 게시물 {rl['posts']}건에서도 A Line Skirt가 {f1(rl['design']['dist']['A Line Skirt'])}%로 가장 많았습니다. 26S 기간 컬러는 blue {f1(rd['color']['dist']['blue'])}%, black {f1(rd['color']['dist']['black'])}%였습니다.",
         compare="RED에서 A Line 스커트가 많은 결과는 MLB 26S A Line 모델의 중국 판매율이 중국 평균보다 높았던 결과와 같습니다. RED 기장 라벨은 상의 기준이라 스커트 기장 비교에 쓰지 않았고, 게시물 수도 적습니다.",
         use="A Line 시험 모델은 중국에도 시험 물량을 둡니다. black은 기존 모델 컬러 추가 후보로 둡니다.",
         ev=[R("market.red.season.posts", "RED 26S 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.A Line Skirt", "RED A Line Skirt 비중(%)"),
             R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"), R("market.red.latest.posts", "RED 최근 게시물 수"), R("market.red.latest.design.dist.A Line Skirt", "RED 최근 A Line Skirt 비중(%)")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("blue", "black")],
         verdict={"A Line": "같음", "롱 기장": "자료 없음", "black": "같음", "H Line": "다름"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="A Line", claim="A Line 데님 스커트가 시장에 많고 MLB 26S에도 잘 팔렸다",
         own=f"26S A Line {AXV('FIT_INFO1','A Line','cy_n')}개 판매율 {f1(AXV('FIT_INFO1','A Line','cy_st'))}%(입고 1위 모델을 빼면 {f1(alx['st'])}%)",
         action=(f"Street 라이프스타일에 A Line 데님 스커트 {add0['n']}개를 시험 물량으로 추가" if add0 else "시험 물량을 정할 시장 추가 모델 없음")),
    dict(key="롱 기장", claim="시장 데님 스커트는 무릎 아래 기장이 많다", own=f"MLB Long 기장 판매율 26S {f1(AXV('LENGTH_NM','Long','cy_st'))}%, 25S 마감 {f1(AXV('LENGTH_NM','Long','ly_cl_st'))}%로 두 해 모두 낮음",
         action="롱 기장 모델은 28S에 넣지 않음"),
    dict(key="black", claim="시장에 있는 black 데님 스커트가 MLB 27S에 없다", own="26S black 컬러 단위 1개는 한국·중국 모두 평균보다 높음(25S는 중국 낮음)", action="black은 기존 모델 컬러 추가 후보로 둠"),
    dict(key="H Line", claim="27S 발주의 중심인 H Line 스커트가 시장에도 많다", own=f"26S H Line은 한국 롱스커트 {CELLV('H Line','n_cy')}개뿐(중국 판매 이력 없음)", action=f"27S H Line 모델 {CNT['hl27']}개는 2027년 4월 27S 중국 판매율 점검 대상"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff >= same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
ROWS = PL["rows"]
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개는 모두 '근거 없음'입니다. DS는 라벨 컬럼 판정을 하지 않아 높거나 낮은 라벨값에 걸린 모델이 없고, 그래서 제외 후보·확대 후보·지역 재배정 모델도 없습니다. "
                     f"27S 발주 모델 {CNT['n27']}개 중 H Line이 {CNT['hl27']}개, Pleats·Flare가 {CNT['pf27']}개이고, 한국에 발주한 모델은 {CNT['kor27']}개({nm27('3FDSS0273')})입니다.",
                ev=CE("n27", "hl27", "pf27", "kor27"))
p4_qty = dict(text=f"제외 후보가 없어 옮길 물량이 없으므로, 28S 한국 물량은 27S 한국 발주와 같은 {n0(TOTK)}pcs이고 28S 중국 물량도 27S 중국 발주와 같은 {n0(TOTC)}pcs입니다. "
                   "시장 추가 A Line 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev)

GDEF = [
    ("Street × H Line · 27S에 새로 늘어난 칸", hl27,
     f"26S H Line은 한국 롱스커트 {nm26('3FDSB0361')} 하나뿐이었고 한국 판매율은 {f1(CY['3FDSB0361']['kor_st'])}%였습니다. 중국에는 H Line 판매 이력이 없는데, 27S 중국 발주의 {f1(hl_pct)}%({n0(hl_cq)}pcs)가 이 묶음에 실려 있습니다.",
     [S26("3FDSB0361", "kor_st", "26S 한국 판매율")] + HLE, ["3FDSB0361"],
     "26S 중국 판매 근거가 없어 2027년 4월 27S 중국 판매율을 본 뒤 28S 물량을 정합니다."),
    ("Street × Pleats · Flare", pf27,
     f"26S Pleats 모델 {AXV('FIT_INFO1','Pleats','cy_n')}개의 판매율은 {f1(AXV('FIT_INFO1','Pleats','cy_st'))}%, 25S 마감 {AXV('FIT_INFO1','Pleats','ly_n')}개는 {f1(AXV('FIT_INFO1','Pleats','ly_cl_st'))}%였습니다. Flare 모델은 26S·25S 모두 없었습니다.",
     [AX("FIT_INFO1", "Pleats", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "Pleats", "cy_st", "26S 판매율"), AX("FIT_INFO1", "Pleats", "ly_n", "25S 모델 수"), AX("FIT_INFO1", "Pleats", "ly_cl_st", "25S 마감 판매율")],
     [c for c in CY if fit_(CY[c]) == "Pleats"],
     "2027년 4월 27S 중국 판매율이 중국 평균보다 높은 모델부터 리오더합니다."),
]
rec_groups = []
for title, mm, why, wev, ev26, tail in GDEF:
    if not mm:
        continue
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    qev = [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 " + ", ".join(f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0) + "로 추천합니다. " + tail
    rec_groups.append(dict(title=title, region=" · ".join(RN_[r] for r in ("KOR", "CHN") if q28[r] > 0), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 제외 후보가 없어 옮길 물량이 없고, 아래 두 묶음은 핏으로 나눈 것입니다. "
                      f"H Line {CNT['hl27']}개는 중국 판매 이력이 없어 27S 판매율을 본 뒤 28S 물량을 정합니다.",
                 ev=CE("judged", "hl27"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def MX(r, fam):
    return next((i, x) for i, x in enumerate(CO["mix27"][r]) if x["family"] == fam)


MR = lambda r, fam, field, label: R(f"color.mix27.{r}.{MX(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")
color_blocks = [
    dict(tag="black · 27S 발주 없음(신호)",
         text=f"26S black 컬러 단위(스타일 × 컬러)는 {nm26(TOP)}의 Black 하나였고, 판매율은 한국 {f1(FV('KOR','black','st'))}%(한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','black','st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)로 높았습니다. "
              f"25S 상품 누적 판매율은 한국 {f1(FV('KOR','black','ly_st'))}%, 중국 {f1(FV('CHN','black','ly_st'))}%(중국 평균 {f1(CO['region']['CHN']['ly_avg'])}%)로 중국이 낮아 두 해 결과가 엇갈립니다. 27S 발주에는 black이 없습니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균"), FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균"),
             FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FR("CHN", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.ly_avg", "중국 컬러 단위 25S 평균")]),
    dict(tag="Indigo(navy) → 밝은 blue",
         text=f"26S 판매가 가장 많았던 컬러는 Indigo였고, 컬러 계열 계산에서는 navy로 묶였습니다. navy 계열의 26S 판매 비중은 한국 {f1(MX('KOR','navy')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','navy')[1]['sale_pct'])}%였고, 판매율은 한국 {f1(FV('KOR','navy','st'))}%, 중국 {f1(FV('CHN','navy','st'))}%였습니다. "
              f"27S 발주에서는 Sky Blue·Melange Blue·Light Blue 같은 blue 계열이 한국 {f1(MX('KOR','blue')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['ord_pct'])}%이고, navy 계열은 중국 {f1(MX('CHN','navy')[1]['ord_pct'])}%입니다. "
              f"26S 중국 blue 컬러 단위 1개의 판매율은 {f1(FV('CHN','blue','st'))}%였습니다.",
         ev=[MR("KOR", "navy", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "navy", "sale_pct", "26S 판매 비중(%)"), FR("KOR", "navy", "st", "26S 판매율"), FR("CHN", "navy", "st", "26S 판매율"),
             MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "navy", "ord_pct", "27S 발주 비중(%)"), FR("CHN", "blue", "st", "26S 판매율"),
             E(1, "26S 중국 blue 컬러 단위 수", "calc.color.region.CHN.fam.blue.n")]),
    dict(tag="시장 컬러",
         text=f"경쟁사 데님 스커트 {n0(MKC['competitors']['all']['n'])}개의 컬러 비중은 blue {MKC['competitors']['all']['dist']['blue']}%, black {MKC['competitors']['all']['dist']['black']}%, navy {MKC['competitors']['all']['dist']['navy']}% 순이었고, "
              f"인스타 게시물은 blue {MKC['insta']['season']['dist']['blue']}%, black {MKC['insta']['season']['dist']['black']}%, RED 게시물은 blue {MKC['red']['dist']['blue']}%, black {MKC['red']['dist']['black']}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("blue", "black", "navy")] +
            [E(MKC["insta"]["season"]["dist"][k], f"인스타 {k} 비중(%)", f"calc.color.market.insta.season.dist.{k}") for k in ("blue", "black")] +
            [E(MKC["red"]["dist"][k], f"RED {k} 비중(%)", f"calc.color.market.red.dist.{k}") for k in ("blue", "black")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국과 중국 모두 없어, 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. black은 새 모델이 아니라 기존 모델의 컬러 추가 후보로 둡니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"26S black 컬러 단위의 판매율이 한국 {f1(FV('KOR','black','st'))}%, 중국 {f1(FV('CHN','black','st'))}%로 높았고 경쟁사 데님 스커트의 {f1(MKC['competitors']['all']['dist']['black'])}%가 black인데 27S 발주에는 black이 없기 때문에, black을 기존 모델의 컬러 추가 후보로 둡니다. "
                      f"다만 26S black은 컬러 단위 1개의 결과이므로, 나머지 28S 컬러 물량은 27S 발주 비중(blue 한국 {f1(MX('KOR','blue')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['ord_pct'])}%)대로 둡니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), FR("CHN", "black", "st", "26S 판매율"), R("color.market.competitors.all.dist.black", "경쟁사 black 비중(%)"),
                     E(1, "26S black 컬러 단위 수", "calc.color.region.KOR.fam.black.n"), MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)")])

# ── 맨 위 결론 · PART 5 ─────────────────────────────────────────
add_txt = (f"Street 라이프스타일에 A Line 데님 스커트 {add0['n']}개를 시험 물량(한국 {n0(tr0['KOR']['total'])}pcs, 중국 {n0(tr0['CHN']['total'])}pcs)으로 추가합니다" if add0 else "시험 물량을 정할 시장 추가 모델이 없습니다")
top_new = [
    dict(text=f"26S DS 판매 수량의 {f1(AXV('FIT_INFO1','A Line','cy_sale_pct'))}%가 A Line 모델에서 나왔고 경쟁사 데님 스커트의 {f1(GDV('A Line Skirt','경쟁사'))}%, RED 게시물의 {f1(rd['design']['dist']['A Line Skirt'])}%가 A Line 스커트인데 27S 발주에는 A Line 모델이 없기 때문에, "
              f"{add_txt}. 시험 모델은 26S 판매율 1위인 {nm26(TOP)}를 기준으로 하고, 나머지 26S A Line 모델은 판매율이 {f1(alx['st'])}%로 낮았으므로 같은 사양을 늘리지 않습니다.",
         ev=[AX("FIT_INFO1", "A Line", "cy_sale_pct", "26S 판매 수량 비중(%)"), GDE("A Line Skirt", "경쟁사"), R("market.red.season.design.dist.A Line Skirt", "RED A Line Skirt 비중(%)"), AE("alx", "st", "판매율"), E(1, "26S DS 판매율 순위(3FDSB0263)", "pack.internal.styles.cy_all (판매율 순)")] + ADDE),
    dict(text=f"27S 중국 발주의 {f1(hl_pct)}%({n0(hl_cq)}pcs)가 H Line 모델 {CNT['hl27']}개에 실려 있는데 26S에는 중국 H Line 판매 이력이 없기 때문에, H Line 모델은 27S 발주대로 두고 2027년 4월 27S 중국 판매율로 28S 물량을 다시 정합니다. "
              f"27S 모델 {CNT['n27']}개는 모두 '근거 없음'이라 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
         ev=HLE + CE("hl27", "n27") + qty_ev),
    top_color,
    dict(text=f"한국 27S 발주 {n0(mv['KOR']['total27'])}pcs가 26S 한국 입고 {n0(SUM['KOR']['cy']['stor'])}pcs보다 {f1(kor_dn)}% 적고, 네이버 검색량도 전년 같은 기간보다 '청치마' {f1(KWV('청치마'))}%, '데님스커트' {f1(KWV('데님스커트'))}% 줄었기 때문에, 한국은 27S 발주 모델 {CNT['kor27']}개를 그대로 두고 리오더는 27S 한국 판매율을 본 뒤 정합니다.",
         ev=[R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), SUMR("KOR", "cy", "stor", "26S 한국 입고(pcs)"), E(kor_dn, "1 − 한국 27S 발주 ÷ 26S 한국 입고(%)", "계산"), KWE("청치마"), KWE("데님스커트")] + CE("kor27")),
]

p5 = [
    dict(text=f"27S H Line 모델 {CNT['hl27']}개의 중국 발주는 {n0(hl_cq)}pcs로 중국 27S 발주의 {f1(hl_pct)}%입니다. 26S H Line은 한국 롱스커트 {CELLV('H Line','n_cy')}개뿐이었고 한국 판매율이 {f1(CELLV('H Line','reg','KOR','st'))}%로 한국 평균 {f1(A['KOR'])}%보다 낮았습니다. "
              f"인스타 게시물에서는 sheath skirt가 {f1(ig['design']['dist']['sheath skirt'])}%였지만, 경쟁사 상품에서는 {f1(GDV('sheath skirt','경쟁사'))}%였습니다. 2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 28S H Line 중국 물량을 줄일지 정합니다.",
         ev=CE("hl27") + HLE + [CELL("H Line", "n_cy", "26S 모델 수"), CELL("H Line", "reg.KOR.st", "한국 26S 판매율"), avg_ev[1], R("market.insta.design.dist.sheath skirt", "인스타 sheath skirt 비중(%)"), GDE("sheath skirt", "경쟁사")]),
    dict(text=(f"Street × A Line 시험 모델 {add0['n']}개의 물량은 {nm26(ref0['part'])}의 26S 주당 판매(한국 {add0['ref_weekly']['KOR']['per_wk']}pcs, 중국 {add0['ref_weekly']['CHN']['per_wk']}pcs)에 리드타임 {G['lead_weeks']}주를 곱한 모델당 한국 {n0(tr0['KOR']['per_model'])}pcs, 중국 {n0(tr0['CHN']['per_model'])}pcs입니다. "
               f"이 모델은 26S DS 판매의 {f1(top_sale_pct)}%를 차지한 한 모델이라, 시험 모델 {add0['n']}개를 모두 같은 물량으로 둘지, 일부만 먼저 넣을지 정합니다." if add0 else "시장 추가 모델이 없습니다."),
         ev=(ADDE + [GE("adds.0.ref_weekly.KOR.per_wk", "기준 모델 한국 26S 주당 판매(pcs)"), GE("adds.0.ref_weekly.CHN.per_wk", "기준 모델 중국 26S 주당 판매(pcs)"), TOPE[2]]) if add0 else [], nocheck=not add0),
    dict(text=f"경쟁사 데님 스커트의 {f1(GL['롱(무릎+)'][1]['mkt']['경쟁사'])}%가 롱(무릎+) 기장이고 무신사 랭킹도 미디스커트가 {f1(mu['category']['미디스커트'])}%였지만, MLB Long 기장 판매율은 26S {f1(AXV('LENGTH_NM','Long','cy_st'))}%, 25S 마감 {f1(AXV('LENGTH_NM','Long','ly_cl_st'))}%로 두 해 모두 낮았습니다. "
              "28S에는 롱 기장을 넣지 않고, 시장 기장 변화는 28F 이후 다시 봅니다.",
         ev=[GLE("롱(무릎+)", "경쟁사"), R("market.musinsa.category.미디스커트", "무신사 미디스커트 비중(%)"), AX("LENGTH_NM", "Long", "cy_st", "26S 판매율"), AX("LENGTH_NM", "Long", "ly_cl_st", "25S 마감 판매율")]),
    dict(text="티몰 순위·라벨 비중 자료에 데님 스커트가 없고 중국 매장 조사(VOC)도 없어, 중국 시장의 라벨 비중은 RED 게시물로만 확인했습니다. 28S 중국 물량은 2027년 4월 27S 중국 판매율을 본 뒤 다시 정합니다.", ev=[], nocheck=True),
]
rules = ["DS는 모델이 적은 품목이라 컬럼별 라벨 판정을 하지 않았습니다. 27S 모델 판정은 모두 '근거 없음'이고, 28S 물량은 27S 발주와 같습니다.",
         "핏·기장·상품명 묶음: 26S 판매율이 DS 평균보다 높거나 낮고 25S 마감에도 같은 쪽이면 '두 해'로 봅니다. 모델이 1~2개면 '신호'입니다.",
         "입고 1위 모델: 한 모델이 묶음 입고의 절반 이상이면, 그 모델을 뺀 판매율도 함께 적습니다.",
         "상품명 묶음(베이직·카고·모노그램·바시티): 팩 스타일 표의 26S·25S 입고와 판매를 그대로 더해 판매율을 냈습니다.",
         "시장 추가: 경쟁사·인스타·RED 중 두 곳 이상에서 시장 비중이 MLB 28S 기본 구성보다 10%p 이상 높은 값을 빈칸으로 보고, 시험 물량은 기준 26S 모델의 주당 판매 × 리드타임 주수까지만 둡니다.",
         "컬러: 컬러 계열은 26S 컬러 단위가 5개 이상이고 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 봅니다."]
gaps = ["DS는 모델이 적어 컬럼별 라벨 판정을 하지 않았고, 조합 판정도 없습니다.",
        "DS 팩에는 워싱 칸이 없어 워싱별 판매율을 보지 못했습니다.",
        "25S에는 A Line 핏 라벨 모델이 없어(Comfortable·Pleats만 있음) A Line 두 해 비교를 하지 못했습니다.",
        "티몰 순위·라벨 비중 자료에 데님 스커트가 없어 중국 온라인 시장의 라벨 비중을 확인하지 못했고(丰潮 수집 점포 신상 판매 상위 상품은 사진 참고로만 둠), 중국 매장 조사(VOC)와 MLB 한국 고객 후기 자료도 없습니다.",
        "인스타·RED 기장 라벨은 상의 기준(엉덩이·허벅지·무릎)이라 스커트 기장 비교에는 경쟁사 라벨과 무신사 카테고리만 썼습니다.",
        "RED 26S 기간 게시물은 8/11~8/31만 있고, 무신사 랭킹은 8/6~8/27 4주분 상품 9개뿐입니다.",
        "경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품이고, 리드타임 주수(12주)는 임시값입니다.",
        "한국 26S 판매 모델은 4개뿐이라 한국 결과는 모두 신호입니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 핏 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"26S DS 판매 수량의 {f1(AXV('FIT_INFO1','A Line','cy_sale_pct'))}%가 A Line 모델에서 나왔고 경쟁사 데님 스커트의 {f1(GDV('A Line Skirt','경쟁사'))}%가 A Line 스커트인데 27S 발주에는 A Line 모델이 없기 때문에, 27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천하고 "
    + (f"Street에 A Line 데님 스커트 {add0['n']}개를 시험 물량으로 추가합니다." if add0 else "시장 추가 모델은 두지 않습니다."),
    f"· 물량 — 27S 모델 {CNT['n27']}개가 모두 '근거 없음'이라 이 모델들의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같고, A Line 시험 물량은 한국 {n0(tr0['KOR']['total'])}pcs, 중국 {n0(tr0['CHN']['total'])}pcs입니다(리드타임 {G['lead_weeks']}주 기준, 확인 필요)." if add0 else f"· 물량 — 27S 모델 {CNT['n27']}개가 모두 '근거 없음'이라 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 점검 — 27S 중국 발주의 {f1(hl_pct)}%가 H Line 모델에 실려 있는데, 26S 중국에는 H Line 판매 이력이 없습니다.",
    f"· 한계 — 26S A Line 판매는 {TOP} 한 모델이 이끌었고(이 모델을 빼면 {f1(alx['st'])}%), 티몰 순위·라벨 비중 자료에 데님 스커트가 없어 중국 시장 비중은 RED로만 확인했습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[AX("FIT_INFO1", "A Line", "cy_sale_pct", "26S 판매 수량 비중(%)"), GDE("A Line Skirt", "경쟁사"), AE("alx", "st", "판매율"), E(hl_pct, "중국 27S 발주 중 H Line 비중(%)", "계산")] +
                   CE("judged", "n27") + qty_ev + (ADDE if add0 else []))

out = dict(stem=STEM, title="DS 28S — 핏·기장으로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=([dict(question=f"28S Street에 A Line 데님 스커트 {add0['n']}개를 시험 물량으로 추가할까?",
                                  options=["추가해 테스트해 봅니다", "넣지 않습니다"], recommend="추가해 테스트해 봅니다", why=top_new[0]["text"])] if add0 else []) + [
               dict(question="28S 데님 스커트에 black 컬러를 추가할까?", options=["기존 모델에 black 컬러를 추가해 테스트해 봅니다", "넣지 않습니다"],
                    recommend="기존 모델에 black 컬러를 추가해 테스트해 봅니다", why=color_blocks[0]["text"]),
           ],
           cut_note=dict(text=f"DS에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "hl", hl_cq, hl_pct, "alx", alx, "add", add0 and (add0["lifestyle"], add0["fit"], add0["n"], tr0))
