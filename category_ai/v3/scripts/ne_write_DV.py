"""12/21 새 판 DV(다운 베스트) FW 원고 — ne_write_DJ.py 와 같은 틀·출력 형식.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그것을 반영했는가 → 27FW 방향(무엇을 늘리고 줄일지).
숫자는 review/new/DV_calc.json · 팩(new/r79/override/packs/DV.json) · research/ne/gap_DV.json 에서만 가져온다(손으로 적은 숫자 없음).

DV 사정(12/21 기준, 매주 바뀔 수 있음):
- 26F 모델 8개, 25F 모델 8개, 27F RAW 모델 10개. 27F 선발주는 한 모델도 없다(한국·중국 0pcs) → 27FW 물량은 정하지 않고 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 26F 판매율은 25F 같은 주보다 높지만 판매량은 줄었다(입고가 크게 줄어 판매율이 오른 것). 이 착시를 맨 위에서 밝힌다.
- 라벨 판정 칸은 제품 무게감(PRDT_WEIGHT) 하나만 남았다(라벨 점수표에서 FUNCTION도 골랐지만 FW 팩 칸 이름이 FUNCTION이라 판정 칸에서 빠짐 → 보고에 적음).
  조합 판정은 0개, 두 해 확인된 단독 값은 Light(높음)·Standard(낮음).
- 27F RAW는 10개 모두 Semi Over 핏. 26F Comfortable 모델 1개(고프코어 경량 패딩조끼)가 판매율이 가장 높고, 경쟁사 다운 베스트는 레귤러 핏이 대부분 → 시장 추가 3개 라이프스타일(Sportive·Street·Outdoor)이 모두 Comfortable.
- 27F RAW의 Oldmoney 3개·Wellness 2개는 26F에 같은 라이프스타일 모델이 없어 판매 근거가 없다.
- 그래픽 칸은 27F RAW 10개 모두 TBA, 중국 매장 VOC 자료는 다운 베스트에 없다.
- 무신사 다운 베스트 랭킹 상품은 12개뿐이라 신호로만 쓴다. 인스타 게시물도 적다.
문장 규칙: humanizer-kr · 합니다체 · 주어·목적어 · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]합니다' · 물량은 계산식 숫자만.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=DV python scripts/ne_write_DV.py  →  analysis/new/DV.json
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DV", "DV"
SN = ne_season.get(STEM)
S26, S25, S27, PLAN, BORD = SN.sales, SN.ly, SN.base, SN.plan, SN.base_ord
WK = f"{int(SN.sales_week[5:7])}/{int(SN.sales_week[8:10])}"
S26A = f"{S26}({WK} 기준)"
SW = f"{S25} 같은 주"
CHK = SN.chk1
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
CY = {s["part_cd"]: s for s in CYL}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}
SUMM = PK["internal"]["summary"]


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def R(path, label):
    return {"ref": "calc." + path, "value": get(path), "label": label}


def E(value, label, ref):
    return {"ref": ref, "value": value, "label": label}


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{val} · {RN_[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm27 = lambda code: f"{MM[code]['name']}({code})"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"


def SM(r, *ks):
    o = SUMM[r]
    for k in ks:
        o = o[k]
    return o


SE = lambda r, path, label: E(SM(r, *path.split(".")), f"{RN_[r if r != 'TTL' else 'ALL']} · {label}", f"pack.internal.summary.{r}.{path}")
REG = {"ALL": "TTL", "KOR": "KOR", "CHN": "CHN"}
st_now = {r: SM(REG[r], "cy", "st") for r in REG}
st_sw = {r: SM(REG[r], "ly_same_week", "st") for r in REG}
st_cl = {r: SM(REG[r], "ly_close", "st") for r in REG}
yoy = {r: SM(REG[r], "sale_yoy_same_week_pct") for r in REG}
ordq = {r: SM(REG[r], "cy", "ord") for r in ("KOR", "CHN")}
stor = {r: SM(REG[r], "cy", "stor") for r in REG}
stor_ly = {r: SM(REG[r], "ly_same_week", "stor") for r in REG}
stor_chg = {r: (stor[r] / stor_ly[r] - 1) * 100 for r in REG}
now_ev = [SE(REG[r], "cy.st", f"{S26A} 판매율(%)") for r in REG]
sw_ev = [SE(REG[r], "ly_same_week.st", f"{SW} 판매율(%)") for r in REG]
cl_ev = [SE(REG[r], "ly_close.st", f"{S25} 마감 판매율(%)") for r in REG]
yoy_ev = [dict(SE(REG[r], "sale_yoy_same_week_pct", f"{SW} 대비 판매량 증감(%)"), abs=True) for r in REG]
stor_ev = [dict(E(round(stor_chg[r], 1), f"{RN_[r]} {S26} 입고 ÷ {SW} 입고 − 1(%)", f"계산: summary.{REG[r]}.cy.stor ÷ ly_same_week.stor"), abs=True) for r in REG]
higher = lambda a, b: "낮습니다" if a < b else ("높습니다" if a > b else "같습니다")
gap_pp = lambda a, b: f1(abs(a - b))
moreless = lambda x: "줄었" if x < 0 else "늘었"

# ── 팩 축 ─────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXR(key, val):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)


def AXV(key, val, field):
    return AXR(key, val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


AXL = {"cy_st": f"{S26A} 판매율", "ly_sw_st": f"{SW} 판매율", "cy_n": f"{S26} 모델 수", "ny_n": f"{S27} RAW 모델 수"}
AXE = lambda key, val, *fs: [AX(key, val, f, AXL[f]) for f in fs]
LSV = ("Outdoor", "Street", "Sportive", "Oldmoney", "Wellness")
ls = {v: AXR("lifestyle", v) for v in LSV}
sold_ls = [v for v in LSV if ls[v]["cy_n"]]
new_ls = [v for v in LSV if not ls[v]["cy_n"] and ls[v]["ny_n"]]

# ── 27F RAW 판정 ────────────────────────────────────────────────
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
pre_m = [m for m in M if m["pre"]]
tba_m = [m for m in M if m["lifestyle"] in (None, "TBA")]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total27"], mv["CHN"]["total27"]
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": len(up_m), "hold": len(hold_m), "nob": len(nob_m),
       "change": len(PL["change"]), "none": cnt.get(f"{S27} 발주 없음", 0), "pre": len(pre_m), "nopre": len(M) - len(pre_m), "up_pre": sum(1 for m in up_m if m["pre"]),
       "hold_pre": sum(1 for m in hold_m if m["pre"]), "tba": len(tba_m), "newls": sum(ls[v]["ny_n"] for v in new_ls)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} 발주 없는 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "up_pre": f"확대 후보 중 {BORD}가 있는 모델 수", "hold_pre": f"유지(판단 보류) 중 {BORD}가 있는 모델 수", "tba": "라이프스타일 라벨이 TBA인 RAW 모델 수",
      "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수", "newls": f"{S26} 판매가 없는 라이프스타일의 {S27} RAW 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
ord_ev = [SE(r, "cy.ord", f"{S26} 발주(pcs)") for r in ("KOR", "CHN")]

# ── 라벨 값 ─────────────────────────────────────────────────────
lw, stw, hv = AXR("PRDT_WEIGHT", "Light"), AXR("PRDT_WEIGHT", "Standard"), AXR("PRDT_WEIGHT", "Heavy")
fso, fc = AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Comfortable")
fov, fmo = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Mega Over")
lsh, lcr, lsc = AXR("LENGTH_NM", "Short"), AXR("LENGTH_NM", "Crop"), AXR("LENGTH_NM", "Semi Crop")
nst, nhd, ncl = AXR("NECK_TYPE", "Stand Neck"), AXR("NECK_TYPE", "Hood"), AXR("NECK_TYPE", "Collar")
wpl, wrs, wjq = AXR("WEAVE", "Plain"), AXR("WEAVE", "Ripstop"), AXR("WEAVE", "Jacquard")
GBM, GMA, GSM = "Big&Mega Logo", "Monogram Aop", "Small & Medium Logo"
gbm, gma, gsm = AXR("GRAPHIC", GBM), AXR("GRAPHIC", GMA), AXR("GRAPHIC", GSM)
gr_tba = AXV("GRAPHIC", "TBA", "ny_n")
pb1, pb2 = AXR("PRICE_BAND", "15~19만"), AXR("PRICE_BAND", "≥20만")
LGT = O["singles"]["PRDT_WEIGHT"]["Light"]
STD = O["singles"]["PRDT_WEIGHT"]["Standard"]
comf_code = next((s["part_cd"] for s in CYL if (s.get("labels") or {}).get("FIT_INFO1") == "Comfortable"), None)
heavy27 = [m for m in M if (m.get("labels") or {}).get("PRDT_WEIGHT") == "Heavy"]
light27 = [m for m in M if (m.get("labels") or {}).get("PRDT_WEIGHT") == "Light"]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 다운 베스트(DV) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"그러나 {S26} 판매량은 {SW}보다 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {moreless(yoy['ALL'])}습니다. "
                     f"{S26} 입고가 {SW}보다 전체 {f1(abs(stor_chg['ALL']))}% {moreless(stor_chg['ALL'])}기 때문에, 판매율이 오른 것은 더 많이 팔려서가 아니라 입고가 적어서입니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + stor_ev[:1] + [R("own.n26", f"{S26} DV 모델 수"), R("own.n25", f"{S25} DV 모델 수"), R("own.n27", f"{S27} RAW 모델 수")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"다운 베스트는 {S26} 모델이 적어 이 기준을 넘은 칸은 제품 무게감 하나뿐이고, 라이프스타일·핏·기장·넥·조직·그래픽은 팩에 있는 {SW} 판매율과 나란히 놓고 봤습니다. "
                      f"{S27} 모델은 모두 {BORD}가 없어 한국·중국 두 지역 판정을 모두 보고, 물량은 정하지 않았습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 " + ", ".join(f"{v} 모델 {ls[v]['cy_n']}개가 {f1(ls[v]['cy_st'])}%({SW} {f1(ls[v]['ly_sw_st'])}%)" for v in sold_ls) + "입니다. "
                                                 + (f"{S26}에 판매한 라이프스타일 모두 {SW}보다 판매율이 높고, " if all(ls[v]["cy_st"] > ls[v]["ly_sw_st"] for v in sold_ls) else f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(v for v in sold_ls if ls[v]['cy_st'] > ls[v]['ly_sw_st'])}입니다. ") + f"Outdoor 판매율은 {SW}보다 {gap_pp(ls['Outdoor']['cy_st'], ls['Outdoor']['ly_sw_st'])}%p {higher(ls['Outdoor']['cy_st'], ls['Outdoor']['ly_sw_st'])[:-3]}습니다. "
                                                 f"{S27} RAW 모델 수는 Outdoor가 {S26} {ls['Outdoor']['cy_n']}개에서 {ls['Outdoor']['ny_n']}개로, Street가 {ls['Street']['cy_n']}개에서 {ls['Street']['ny_n']}개로, Sportive가 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로 줄었습니다. "
                                                 f"반대로 {S26}에 모델이 없던 Oldmoney가 {ls['Oldmoney']['ny_n']}개, Wellness가 {ls['Wellness']['ny_n']}개 새로 들어와, {S27} RAW 모델 {CNT['n27']}개 중 {CNT['newls']}개는 {S26} 판매 근거가 없는 라이프스타일입니다.",
         ev=[x for v in sold_ls for x in AXE("lifestyle", v, "cy_n", "cy_st", "ly_sw_st", "ny_n")] + AXE("lifestyle", "Oldmoney", "ny_n") + AXE("lifestyle", "Wellness", "ny_n")
            + [E(round(abs(ls['Outdoor']['cy_st'] - ls['Outdoor']['ly_sw_st']), 1), f"Outdoor {S26} 판매율 − {SW} 판매율(%p)", "계산: lifestyle Outdoor cy_st − ly_sw_st")] + CE("n27", "newls")),
    dict(tag="제품 무게감 · 두 해 확인", text=f"제품 무게감 Light 모델 {lw['cy_n']}개의 {S26A} 판매율은 {f1(lw['cy_st'])}%로 DV 평균 {f1(st_now['ALL'])}%보다 높고, {S25} 마감에서도 {f1(LGT['ALL']['ly_st'])}%로 {S25} 평균 {f1(st_cl['ALL'])}%보다 높았습니다. "
                                                f"입고가 가장 많은 모델을 빼도 {f1(LGT['ALL']['ex_top_st'])}%입니다. Standard 모델 {stw['cy_n']}개는 {f1(stw['cy_st'])}%로 평균보다 낮았고, {S25} 마감에서도 {f1(STD['ALL']['ly_st'])}%로 {S25} 평균보다 낮았습니다. "
                                                f"그런데 {S27} RAW에는 Light 모델이 {lw['ny_n']}개, Standard 모델이 {stw['ny_n']}개, Heavy 모델이 {hv['ny_n']}개 있어, 판매율이 낮은 Standard가 RAW의 대부분입니다. "
                                                f"{S25}의 Heavy 모델은 {SW} 판매율이 {f1(hv['ly_sw_st'])}%였습니다.",
         ev=AXE("PRDT_WEIGHT", "Light", "cy_n", "cy_st", "ny_n") + AXE("PRDT_WEIGHT", "Standard", "cy_n", "cy_st", "ny_n") + AXE("PRDT_WEIGHT", "Heavy", "ny_n", "ly_sw_st")
            + [now_ev[0], cl_ev[0], SR("PRDT_WEIGHT", "Light", "ALL", "ly_st", f"{S25} 마감 판매율"), SR("PRDT_WEIGHT", "Light", "ALL", "ex_top_st", "입고 1위 뺀 판매율"), SR("PRDT_WEIGHT", "Standard", "ALL", "ly_st", f"{S25} 마감 판매율")]),
    dict(tag="핏", text=f"{S26} 핏은 Semi Over 모델이 {fso['cy_n']}개, Comfortable 모델이 {fc['cy_n']}개였고, {S26A} 판매율은 Semi Over {f1(fso['cy_st'])}%, Comfortable {f1(fc['cy_st'])}%입니다. "
                             f"Comfortable 모델 {nm26(comf_code)}의 판매율은 DV 평균 {f1(st_now['ALL'])}%보다 {higher(fc['cy_st'], st_now['ALL'])[:-3]}지만, 모델이 하나라 신호로만 봅니다. "
                             f"{S25}에는 Over·Mega Over가 주력이었고 {SW} 판매율은 Over {f1(fov['ly_sw_st'])}%, Mega Over {f1(fmo['ly_sw_st'])}%였습니다. {S27} RAW는 {fso['ny_n']}개 모두 Semi Over이고 Comfortable 모델은 {fc['ny_n']}개입니다.",
         ev=AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "ly_sw_st") + AXE("FIT_INFO1", "Mega Over", "ly_sw_st") + [now_ev[0]]),
    dict(tag="기장 · 넥", text=f"기장은 Short 모델 {lsh['cy_n']}개의 {S26A} 판매율이 {f1(lsh['cy_st'])}%({SW} {f1(lsh['ly_sw_st'])}%), Crop 모델 {lcr['cy_n']}개가 {f1(lcr['cy_st'])}%({SW} {f1(lcr['ly_sw_st'])}%)입니다. "
                                f"넥은 Stand Neck 모델 {nst['cy_n']}개가 {f1(nst['cy_st'])}%, Hood 모델 {nhd['cy_n']}개가 {f1(nhd['cy_st'])}%로 비슷했습니다. "
                                f"{S27} RAW는 Short {lsh['ny_n']}개·Crop {lcr['ny_n']}개·Semi Crop {lsc['ny_n']}개, Stand Neck {nst['ny_n']}개·Hood {nhd['ny_n']}개·Collar {ncl['ny_n']}개로 {S26}와 구성이 거의 같습니다.",
         ev=AXE("LENGTH_NM", "Short", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("LENGTH_NM", "Crop", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("LENGTH_NM", "Semi Crop", "ny_n")
            + AXE("NECK_TYPE", "Stand Neck", "cy_n", "cy_st", "ny_n") + AXE("NECK_TYPE", "Hood", "cy_n", "cy_st", "ny_n") + AXE("NECK_TYPE", "Collar", "ny_n")),
    dict(tag="조직 · 그래픽", text=f"조직은 Plain 모델 {wpl['cy_n']}개가 {f1(wpl['cy_st'])}%, Ripstop 모델 {wrs['cy_n']}개가 {f1(wrs['cy_st'])}%, Jacquard 모델 {wjq['cy_n']}개가 {f1(wjq['cy_st'])}%({SW} {f1(wjq['ly_sw_st'])}%)였습니다. "
                                   f"그래픽은 {GBM} 모델 {gbm['cy_n']}개가 {f1(gbm['cy_st'])}%로 가장 높았고, {GMA} 모델 {gma['cy_n']}개는 {f1(gma['cy_st'])}%로 가장 낮았습니다. {GMA}는 {SW} 판매율이 {f1(gma['ly_sw_st'])}%였는데 {S26}에 크게 낮아졌습니다. "
                                   f"{S27} RAW 모델 {CNT['n27']}개는 그래픽 칸이 {gr_tba}개 TBA라, 그래픽 결과로는 {S27} 모델을 가르지 못합니다.",
         ev=AXE("WEAVE", "Plain", "cy_n", "cy_st") + AXE("WEAVE", "Ripstop", "cy_n", "cy_st") + AXE("WEAVE", "Jacquard", "cy_n", "cy_st", "ly_sw_st")
            + AXE("GRAPHIC", GBM, "cy_n", "cy_st") + AXE("GRAPHIC", GMA, "cy_n", "cy_st", "ly_sw_st") + [AX("GRAPHIC", "TBA", "ny_n", f"{S27} RAW 모델 수")] + CE("n27")),
    dict(tag="가격대", text=f"가격대로 나누면 15~19만 원 모델 {pb1['cy_n']}개의 {S26A} 판매율이 {f1(pb1['cy_st'])}%({SW} {f1(pb1['ly_sw_st'])}%), 20만 원 이상 모델 {pb2['cy_n']}개가 {f1(pb2['cy_st'])}%({SW} {f1(pb2['ly_sw_st'])}%)입니다. "
                                f"두 해 모두 낮은 가격대의 판매율이 조금 높지만 차이가 작습니다. {S27} RAW는 가격대 칸이 아직 비어 있습니다.",
         ev=AXE("PRICE_BAND", "15~19만", "cy_n", "cy_st", "ly_sw_st") + AXE("PRICE_BAND", "≥20만", "cy_n", "cy_st", "ly_sw_st") + [E(15, "가격대 하한(만 원)", "라벨값 이름"), E(19, "가격대 상한(만 원)", "라벨값 이름"), E(20, "가격대(만 원)", "라벨값 이름")]),
]
combos, effects = [], []
cells_note = dict(text=f"라이프스타일 × 핏 칸은 {S26} 모델이 칸마다 1~4개뿐이라 조합 판정을 하지 않았습니다. {S26} 모델 {O['n26']}개 중 {fso['cy_n']}개가 Semi Over라, 칸을 나누면 라이프스타일 비교와 결과가 같습니다.",
                  ev=[R("own.n26", f"{S26} DV 모델 수"), AX("FIT_INFO1", "Semi Over", "cy_n", f"{S26} 모델 수"), E(1, "칸당 최소 모델 수", "calc.own.cells"), E(4, "칸당 최대 모델 수", "pack lifestyle cy_n")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK.get("tmall") or {}
TK = tm.get("kw") or {}
tk = lambda k: next(v for kk, v in TK.items() if kk.startswith(k))
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
TE = lambda k, f, lb: E(tk(k)[f], f"티몰 {tkn(k)} · {lb}", f"calc.market.tmall.kw.{tkn(k)}.{f}")
mu = MK["musinsa"]
D_ = mu["design"]
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
GA = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
GM = lambda ax, val, src: GA[ax][val]["mkt"].get(src)
GE = lambda ax, val, src, label: E(GM(ax, val, src), label, f"gap.axes.{ax}.{val}.mkt.{src}")
G28 = lambda ax, val, label: E(GA[ax][val]["mlb28"], label, f"gap.axes.{ax}.{val}.mlb28")
bk = lambda k: next(v for kk, v in br["kw"].items() if kk.startswith(k))
bkn = lambda k: next(kk for kk in br["kw"] if kk.startswith(k))
BKE = lambda k, label: E(bk(k)["pct"], f"경쟁사 {label} 비중(%)", f"calc.market.brands.kw.{bkn(k)}.pct")
iwin = SN.windows.get("instagram") or ["", ""]
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"
PV = "Puffer Vest"

p2 = []
if TK:
    p2.append(dict(src="티몰", title="티몰 다운 베스트는 경량 排骨(가는 퀼팅)·레이어드·퍼퍼 상품의 상품당 판매량이 평균보다 많았고, 구스·여유 핏 상품은 평균보다 적었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 다운 베스트 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 경량·排骨(轻薄·排骨) {tk('경량')['per_vs_all']}, 레이어드·내피(内胆·内搭·叠穿) {tk('레이어드')['per_vs_all']}, 퍼퍼(面包·蓬蓬) {tk('퍼퍼')['per_vs_all']}, "
             f"라운드·V넥(圆领·V领) {tk('라운드')['per_vs_all']}이었고, 스탠드 넥(立领) {tk('스탠드')['per_vs_all']}, 덕(鸭绒) {tk('덕')['per_vs_all']}, 후드(连帽) {tk('후드')['per_vs_all']}, 구스(鹅绒) {tk('구스')['per_vs_all']}, 여유 핏(宽松) {tk('여유')['per_vs_all']}이었습니다. "
             f"상품 수로는 발수·방풍(防泼水·拒水·防风) 상품이 {f1(tk('발수')['n_pct'])}%, 스탠드 넥 상품이 {f1(tk('스탠드')['n_pct'])}%로 가장 많았습니다. 상품당 판매량은 판매량이 매우 큰 상위 상품 몇 개에 크게 흔들립니다.",
         compare=f"경량 상품의 상품당 판매량이 평균보다 많은 결과는 MLB {S26} Light 모델의 판매율이 Standard보다 높은 결과와 같습니다. "
                 f"여유 핏 상품의 상품당 판매량이 가장 적은 결과는 MLB {S27} RAW가 모두 Semi Over인 구성과 맞지 않습니다. "
                 "티몰 상위 상품은 니트·코트 안에 겹쳐 입는 얇은 다운 베스트가 많아, MLB 숏 기장 아우터형 베스트와 쓰임이 다른 상품이 섞여 있습니다.",
         use=f"{PLAN} 중국 본발주 우선 후보는 Light 모델로 두고, 시장 추가 모델의 핏은 Comfortable로 계산합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("경량", "레이어드", "퍼퍼", "라운드", "스탠드", "덕", "후드", "구스", "여유")] +
            [TE("발수", "n_pct", "상품 수 비중(%)"), TE("스탠드", "n_pct", "상품 수 비중(%)")],
         imgs=[x for k in ("경량", "레이어드") for x in tk(k)["top"][:2]], verdict={"경량": "같음", "레귤러": "같음", "숏": "자료 없음"}))
p2 += [
    dict(src="무신사", title="무신사 다운 베스트 랭킹은 상품이 적고, 그중 대부분이 Puffer Vest였습니다",
         saw=f"무신사 다운 베스트 랭킹 상품은 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})이고, 그중 {PV}가 {f1(D_[PV]['pct'])}%였습니다. "
             f"{PV} 가격 가운데값은 {n0(D_[PV]['price_med'])}원입니다. 무신사 분류로는 베스트가 {f1(mu['category']['베스트'])}%, 경량 패딩·패딩 베스트가 {f1(mu['category']['경량 패딩/패딩 베스트'])}%였습니다.",
         compare=f"무신사 랭킹 상품이 {mu['n']}개뿐이라 라벨 비교에는 쓰지 않고, 가격 가운데값만 MLB {S26} 가격대(15~19만 원·20만 원 이상)와 비교합니다. 무신사 {PV}는 MLB보다 낮은 가격대에 몰려 있습니다.",
         use=f"{PLAN} 한국 구성은 MLB {S26} 판매 결과로 정하고, 무신사 랭킹은 가격 참고로만 씁니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R(f"market.musinsa.design.{PV}.pct", f"{PV} 비중(%)"), R(f"market.musinsa.design.{PV}.price_med", f"{PV} 가격 가운데값(원)"),
             R("market.musinsa.category.베스트", "무신사 베스트 분류 비중(%)"), R("market.musinsa.category.경량 패딩/패딩 베스트", "무신사 경량 패딩·패딩 베스트 분류 비중(%)"),
             E(15, "가격대 하한(만 원)", "라벨값 이름"), E(19, "가격대 상한(만 원)", "라벨값 이름"), E(20, "가격대(만 원)", "라벨값 이름")],
         verdict={}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 가격과 두께가 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 가성비·가격이 {f1(rv['가성비·가격']['mention_pct'])}%, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%였습니다. "
             "두께 후기에는 '가볍고 얇다', '출퇴근용으로 자주 입는다'는 내용이 있었고, 사이즈 후기에는 '넉넉하다', '생각보다 크다'는 내용이 있었습니다.",
         compare=f"가볍고 얇은 다운 베스트를 칭찬하는 후기는 MLB {S26} Light 모델의 판매율이 높은 결과와 같습니다. 후기 수가 {n0(mu['n_reviews'])}건으로 적어 신호로만 봅니다.",
         use=f"{PLAN} 품평에서 Standard 모델의 두께와 사이즈 편차를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "가성비·가격", "두께·계절감", "색상")],
         verdict={"경량": "같음"}),
    dict(src="경쟁사", title="경쟁사 다운 베스트는 레귤러 핏이 4분의 3이었고, 기장은 거의 모두 숏이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 다운 베스트 상품 {n0(br['n'])}개에서 핏은 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%, 슬림 {f1(GM('fit', '슬림', '경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len', '숏(엉덩이)', '경쟁사'))}%, 크롭 {f1(GM('len', '크롭(허리선)', '경쟁사'))}%였고, 디자인은 {PV}가 {f1(GM('design', PV, '경쟁사'))}%였습니다. "
             f"상품명 키워드는 퀼팅이 {f1(bk('퀼팅')['pct'])}%로 가장 많았고, 후드가 {f1(bk('후드')['pct'])}%, 구스가 {f1(bk('구스')['pct'])}%, 경량이 {f1(bk('경량')['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%이고 레귤러 핏은 {f1(GA['fit']['레귤러']['mlb28'])}%입니다. "
                 f"경쟁사의 레귤러 핏 비중과 MLB {S26} Comfortable 모델의 판매율을 함께 보면 Comfortable 핏을 시험할 근거가 됩니다. 숏 기장 비중은 MLB({f1(GA['len']['숏(엉덩이)']['mlb28'])}%)와 경쟁사가 비슷합니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Comfortable(레귤러) 핏으로 계산합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"),
             GE("design", PV, "경쟁사", f"경쟁사 {PV} 비중(%)"), BKE("퀼팅", "퀼팅"), BKE("후드", "후드"), BKE("구스", "구스"), BKE("경량", "경량"),
             G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)"), G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("len", "숏(엉덩이)", f"MLB {PLAN} 숏 기장 비중(%)")],
         verdict={"레귤러": "같음", "숏": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 다운 베스트는 모두 Puffer Vest였고, 기장은 모두 숏이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건은 모두 {PV}였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 레귤러는 {f1(ig['fit']['dist']['레귤러'])}%였고, 기장 라벨 게시물 {ig['len']['labeled_posts']}건은 모두 숏 기장이었습니다.",
         compare=f"인스타 게시물은 여유 핏이 대부분이라 MLB {S27} RAW의 Semi Over 구성과 같습니다. 다만 게시물이 {ig['season_posts']}건뿐이라 신호로만 봅니다.",
         use=f"{PLAN} 기본 구성의 Semi Over는 유지합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수")],
         verdict={"레귤러": "다름", "숏": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 레귤러 핏과 여유 핏이 반씩이었고, 숏 기장이 대부분이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})은 모두 {PV}였고, "
             f"핏은 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 슬림 {f1(rd['fit']['dist']['슬림'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"컬러는 white {f1(rd['color']['dist']['white'])}%, grey {f1(rd['color']['dist']['grey'])}%, black {f1(rd['color']['dist']['black'])}%, blue {f1(rd['color']['dist']['blue'])}% 순이었습니다.",
         compare=f"RED의 레귤러 핏 비중은 MLB {PLAN} 기본 구성의 레귤러 비중({f1(GA['fit']['레귤러']['mlb28'])}%)보다 큽니다. 경쟁사 카탈로그에서도 레귤러 핏 비중이 MLB보다 컸습니다.",
         use=f"중국 {PLAN} 시장 추가 모델도 Comfortable(레귤러) 핏으로 계산합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.슬림", "RED 슬림 핏 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"),
             R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("white", "grey", "black", "blue")] +
            [G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)")],
         verdict={"레귤러": "같음", "숏": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="경량", claim="Light(가벼운) 다운 베스트는 판매율이 높다", own=f"{S26}·{S25} 마감 모두 DV 평균보다 높음", action=f"{S27} RAW의 Light 모델 {lw['ny_n']}개를 본발주 우선 후보로 둠"),
    dict(key="레귤러", claim="Comfortable(레귤러) 핏은 시장 비중보다 MLB 구성이 작다", own=f"{S26} Comfortable 모델 {fc['cy_n']}개 {f1(fc['cy_st'])}%(신호)", action="Comfortable 핏 시장 추가 모델을 시험 물량 상한 안에서 계산"),
    dict(key="숏", claim="다운 베스트는 숏 기장이 주력이다", own=f"{S26} Short 모델 {lsh['cy_n']}개 {f1(lsh['cy_st'])}%", action=f"{S27} RAW의 Short {lsh['ny_n']}개 구성 유지"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {BORD}가 있는 모델이 없어 모든 모델을 한국·중국 두 지역 판정으로 봤습니다. "
                     f"확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 제외 후보는 {CNT['cut']}개입니다. "
                     f"유지(판단 보류)가 많은 것은 Standard 모델이 {S26}·{S25} 마감 모두 평균보다 낮았지만, 판정에 쓸 수 있는 라벨 칸이 제품 무게감 하나라 한 칸만으로 빼지 않았기 때문입니다.",
                ev=CE("n27", "up", "hold", "nob", "cut"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 아직 없습니다. 참고로 {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. "
                   f"{BORD}가 없어 옮길 물량도 없으므로, {PLAN} 물량은 이 페이지에서 정하지 않고 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)

reason = lambda m: sorted({x.replace(" · ", " ") for r in ("KOR", "CHN") for k in ("high", "s_high") for x in (m[r].get(k) or [])})
rec_groups = []
if up_m:
    mm = up_m
    q27 = {r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in mm)) for r in ("KOR", "CHN")}
    why = (f"이 묶음은 제품 무게감 Light 모델입니다. {S26} Light 모델 {lw['cy_n']}개의 판매율은 {f1(lw['cy_st'])}%로 {SW} {f1(lw['ly_sw_st'])}%보다 {higher(lw['cy_st'], lw['ly_sw_st'])}. "
           f"{S25} 마감 Light 판매율도 {f1(LGT['ALL']['ly_st'])}%로 {S25} 평균보다 높았습니다.")
    wev = AXE("PRDT_WEIGHT", "Light", "cy_n", "cy_st", "ly_sw_st") + [SR("PRDT_WEIGHT", "Light", "ALL", "ly_st", f"{S25} 마감 판매율"),
           SR("PRDT_WEIGHT", "Light", "ALL", "st", f"{S26A} 판매율"), SR("PRDT_WEIGHT", "Light", "ALL", "n", f"{S26} 모델 수")]  # 발표본 1쪽 배지가 .st·.ly_st·.n을 읽음
    qty_txt = (f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 우선 후보이고, {CHK} 판매율에서도 Light 모델 판매율이 지역 평균보다 높으면 이 묶음부터 본발주에 넣습니다.")
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)")]
    ev26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("PRDT_WEIGHT") == "Light"][:6]
    rec_groups.append(dict(title="Light 다운 베스트(Outdoor·Wellness)", region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 모두 Light 모델입니다. "
                      f"{BORD}가 있는 모델이 없어, 확대 후보는 물량 대신 {PLAN} 본발주 우선 순서로 다룹니다.",
                 ev=CE("judged", "cut", "rec", "up"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]


def FR(r, fam, field, label):
    return R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def FV(r, fam, field):
    return CO["region"][r]["fam"][fam][field]


MKC = CO["market"]
color_blocks = [
    dict(tag=f"white · black · {S26}", text=f"컬러 단위(스타일 × 컬러) {S26} 판매율은 한국 white {f1(FV('KOR', 'white', 'st'))}%, black {f1(FV('KOR', 'black', 'st'))}%(한국 평균 {f1(CO['region']['KOR']['avg'])}%), "
                                              f"중국 white {f1(FV('CHN', 'white', 'st'))}%, black {f1(FV('CHN', 'black', 'st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)입니다. "
                                              f"{S26} 판매 비중은 한국 black {f1(FV('KOR', 'black', 'sale_pct'))}%·white {f1(FV('KOR', 'white', 'sale_pct'))}%, 중국 black {f1(FV('CHN', 'black', 'sale_pct'))}%·white {f1(FV('CHN', 'white', 'sale_pct'))}%로 두 컬러가 대부분입니다. "
                                              "두 해 모두 평균보다 높거나 낮게 확인된 컬러는 없습니다.",
         ev=[FR("KOR", "white", "st", f"{S26} 판매율"), FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "white", "st", f"{S26} 판매율"),
             FR("CHN", "black", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)"), FR("KOR", "white", "sale_pct", f"{S26} 판매 비중(%)"),
             FR("CHN", "black", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="한국 grey·navy·pink · 신호", text=f"한국에서 grey {f1(FV('KOR', 'grey', 'st'))}%, navy {f1(FV('KOR', 'navy', 'st'))}%, pink {f1(FV('KOR', 'pink', 'st'))}%는 한국 평균보다 크게 낮았지만, 각각 컬러 단위가 하나뿐이라 신호로만 봅니다.",
         ev=[FR("KOR", f, "st", f"{S26} 판매율") for f in ("grey", "navy", "pink")]),
    dict(tag="시장 컬러", text=f"RED 게시물은 white {f1(MKC['red']['dist']['white'])}%, grey {f1(MKC['red']['dist']['grey'])}%, black {f1(MKC['red']['dist']['black'])}% 순이었고, "
                              f"경쟁사 다운 베스트는 black {f1(MKC['competitors']['all']['dist']['black'])}%, brown {f1(MKC['competitors']['all']['dist']['brown'])}%, beige {f1(MKC['competitors']['all']['dist']['beige'])}% 순이었습니다. "
                              f"{BORD}가 없어 {S27} 컬러 비중은 아직 비교할 수 없습니다.",
         ev=[E(MKC["red"]["dist"][k], f"RED {k} 비중(%)", f"calc.color.market.red.dist.{k}") for k in ("white", "grey", "black")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "brown", "beige")]),
]
top_color = dict(text=f"white 컬러 단위의 {S26} 판매율이 한국 {f1(FV('KOR', 'white', 'st'))}%, 중국 {f1(FV('CHN', 'white', 'st'))}%로 두 지역 평균보다 높고 RED 게시물도 white가 {f1(MKC['red']['dist']['white'])}%로 가장 많기 때문에, "
                      f"{PLAN} 본발주 컬러는 black과 white를 중심에 두고 {CHK} 판매율로 비중을 정합니다.",
                 ev=[FR("KOR", "white", "st", f"{S26} 판매율"), FR("CHN", "white", "st", f"{S26} 판매율"), E(MKC["red"]["dist"]["white"], "RED white 비중(%)", "calc.color.market.red.dist.white")])

# ── 컬럼별 순위 ─────────────────────────────────────────────────
col_rank = []
for col, vals in O["singles"].items():
    regs, ev = [], []
    for r in ("ALL", "CHN"):
        vs = [(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) >= 3]
        if len(vs) < 2:
            continue
        vs.sort(key=lambda t: -t[1]["st"])
        (v1, a1), (v9, a9) = vs[0], vs[-1]
        regs.append(f"{RN_[r]} {S26} 판매율은 {v1} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {v9} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.")
        ev += [{"ref": f"calc.own.singles.{col}.{v}.{r}.{k}", "value": a[k], "label": f"{RN_[r]} · {v} · {S26} {lb}"} for v, a in ((v1, a1), (v9, a9)) for k, lb in (("st", "판매율"), ("n", "모델 수"))]
    regs.append(f"한국은 {S26} 모델이 {SM('KOR', 'cy', 'styles')}개뿐이라 값마다 모델 3개를 채우지 못했습니다.")
    ev.append(SE("KOR", "cy.styles", f"{S26} 모델 수"))
    if regs:
        col_rank.append(dict(col=col, tag="제품 무게감", text=" ".join(regs), ev=ev))

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
add_n = sum(a["n"] for a in ADDS)
LSD = lambda l: l.split("(")[0]
add_txt = ", ".join(f"{LSD(a['lifestyle'])} {a['n']}개가 한국 {n0(trial_k(a))}pcs·중국 {n0(trial_c(a))}pcs" for a in ADDS)
add_ev = [E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합")] + [x for i, a in enumerate(ADDS) for x in (AEV(i, "n", f"{LSD(a['lifestyle'])} 시장 추가 모델 수"),
                                                                       E(trial_k(a), f"{LSD(a['lifestyle'])} 한국 시험 물량 상한(pcs)", f"gap.adds.{i}.trial.KOR.total"),
                                                                       E(trial_c(a), f"{LSD(a['lifestyle'])} 중국 시험 물량 상한(pcs)", f"gap.adds.{i}.trial.CHN.total"))]
add_ls = "·".join(LSD(a["lifestyle"]) for a in ADDS)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 다운 베스트 판매율은 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 높지만 판매량은 {f1(abs(yoy['ALL']))}% {moreless(yoy['ALL'])}고, 그중 Light 모델만 두 해 모두 평균보다 잘 팔렸기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 그대로 추천하되 Light 모델 {lw['ny_n']}개를 본발주 우선 후보로 둡니다. {BORD}가 없어 물량은 {CHK} 판매율로 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + yoy_ev[:1] + CE("rec") + AXE("PRDT_WEIGHT", "Light", "ny_n")),
    dict(text=f"Light 모델의 {S26} 판매율이 {f1(lw['cy_st'])}%로 Standard {f1(stw['cy_st'])}%보다 높고 {S25} 마감에서도 같은 쪽이었기 때문에, "
              f"{S27} RAW의 Standard 모델 {stw['ny_n']}개와 Heavy 모델 {hv['ny_n']}개는 본발주 전에 {CHK} 판매율로 다시 봅니다.",
         ev=AXE("PRDT_WEIGHT", "Light", "cy_st") + AXE("PRDT_WEIGHT", "Standard", "cy_st", "ny_n") + AXE("PRDT_WEIGHT", "Heavy", "ny_n")),
    top_color,
    dict(text=f"한국 {S26} 판매량이 {SW}보다 {f1(abs(yoy['KOR']))}%, 중국이 {f1(abs(yoy['CHN']))}% 줄었고 한국 판매율은 {f1(st_now['KOR'])}%로 중국 {f1(st_now['CHN'])}%보다 낮기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs를 넘기지 않을지 {CHK} 한국 판매율로 정합니다.",
         ev=[yoy_ev[1], yoy_ev[2], now_ev[1], now_ev[2], ord_ev[0]]),
]


def _weekly_d():
    ds = sorted(p for p in (ROOT / "review" / "weekly").glob(f"*/{ITEM}_weekly.json"))
    if not ds:
        return None
    p = ds[-1]
    for s in json.loads(p.read_text(encoding="utf-8")).get("D") or []:
        m = re.search(r"RAW (\d+) → (\d+)개 \(추가 (\d+) · 삭제 (\d+)\)", s)
        if m:
            a_, b_, ad_, de_ = map(int, m.groups())
            return dict(a=a_, b=b_, add=ad_, **{"del": de_}, dir=p.parent.name, wk=f"{int(p.parent.name[5:7])}/{int(p.parent.name[8:10])}")
    return None


WD = _weekly_d()
p5 = [
    dict(text=f"{S27} RAW의 Standard 모델은 {stw['ny_n']}개인데, {S26} Standard 모델 {stw['cy_n']}개의 판매율은 {f1(stw['cy_st'])}%로 DV 평균보다 낮았고 {S25} 마감에서도 {f1(STD['ALL']['ly_st'])}%로 {S25} 평균보다 낮았습니다. "
              f"반대로 Light 모델은 {S26} {lw['cy_n']}개에서 {S27} RAW {lw['ny_n']}개로 줄었습니다. {CHK} 판매율에서도 Standard 판매율이 평균보다 낮으면, Standard 모델 중 일부를 Light로 바꿀지 본발주 전에 정합니다.",
         ev=AXE("PRDT_WEIGHT", "Standard", "ny_n", "cy_n", "cy_st") + AXE("PRDT_WEIGHT", "Light", "cy_n", "ny_n") + [SR("PRDT_WEIGHT", "Standard", "ALL", "ly_st", f"{S25} 마감 판매율")]),
    dict(text=f"{S27} RAW의 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개와 Wellness 모델 {ls['Wellness']['ny_n']}개는 {S26}에 같은 라이프스타일 모델이 없어 판매 근거가 없습니다. "
              f"Oldmoney 중 MLB DNA 조직감 기준에 맞지 않는 모델이 {G['dna_sum']['fail_by_item'].get('Oldmoney · 조직감', 0)}개, Wellness 중 Slim 핏 기준에 맞지 않는 모델이 {G['dna_sum']['fail_by_item'].get('Wellness · Slim 핏', 0)}개입니다. "
              f"{S26} {GMA} 모델의 판매율이 {f1(gma['cy_st'])}%로 가장 낮았던 점도 함께 보고, 두 라이프스타일 모델을 본발주에 얼마나 넣을지 {CHK} 판매율로 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "ny_n") + AXE("lifestyle", "Wellness", "ny_n") + AXE("GRAPHIC", GMA, "cy_st")
            + [E(G["dna_sum"]["fail_by_item"].get("Oldmoney · 조직감", 0), "Oldmoney 조직감 기준 미달 모델 수", "gap.dna_sum.fail_by_item"),
               E(G["dna_sum"]["fail_by_item"].get("Wellness · Slim 핏", 0), "Wellness Slim 핏 기준 미달 모델 수", "gap.dna_sum.fail_by_item")]),
    dict(text=f"시장 추가 계산은 {add_ls}에 모두 {add_n}개 모델을 냈고, 모두 Comfortable(레귤러) 핏입니다. 시험 물량 상한은 {add_txt}입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {BORD}에 더하지 않은 별도 상한입니다. "
              f"시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=add_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(1, "줄일 때 모델 수", "결정 대안")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 모두 {BORD}가 없고, 그래픽 칸은 {gr_tba}개가 TBA입니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 선발주가 들어오거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + [AX("GRAPHIC", "TBA", "ny_n", f"{S27} RAW 모델 수")] + ([E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/{ITEM}_weekly.json D") for k in ("a", "b", "add", "del")] if WD else [])),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·핏·기장·넥·조직·그래픽·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} RAW 모델은 모두 {BORD}가 없습니다. 본발주 물량은 아직 없습니다.",
        f"{S26} 모델이 {O['n26']}개, 한국 판매 모델은 {SM('KOR', 'cy', 'styles')}개뿐이라 라벨 판정 칸이 제품 무게감 하나만 남았습니다.",
        f"{S27} RAW의 그래픽 칸은 {gr_tba}개 모델이 TBA이고, 가격대 칸도 비어 있습니다.",
        "중국 매장 VOC 조사에는 다운 베스트 자료가 없습니다.",
        f"무신사 랭킹은 {mu['n']}개 상품, 인스타는 {ig['season_posts']}건뿐이라 신호로만 썼습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{S26A} 다운 베스트 판매율이 {SW}보다 {gap_pp(st_now['ALL'], st_sw['ALL'])}%p 높지만 입고가 줄어 판매량은 {f1(abs(yoy['ALL']))}% {moreless(yoy['ALL'])}고, Light 모델만 두 해 모두 평균보다 잘 팔렸기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하고 Light 모델 {lw['ny_n']}개를 본발주 우선 후보로 둡니다.",
    f"· 물량 — {BORD}가 없어 본발주 물량은 {CHK} 판매율로 정합니다.",
    f"· 지역 — 한국 판매량이 {SW}보다 {f1(abs(yoy['KOR']))}%, 중국이 {f1(abs(yoy['CHN']))}% 줄었습니다.",
    f"· 점검 — {S27} RAW의 Standard 모델 {stw['ny_n']}개와 {S26} 판매가 없는 Oldmoney·Wellness 모델 {CNT['newls']}개를 본발주 전에 다시 봅니다.",
    f"· 시장 — 경쟁사 다운 베스트의 레귤러 핏 비중은 {f1(GM('fit', '레귤러', '경쟁사'))}%인데 {S27} RAW는 모두 Semi Over라, {add_ls}에 Comfortable 모델을 시험합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[now_ev[0], sw_ev[0], E(round(abs(st_now['ALL'] - st_sw['ALL']), 1), f"{S26} 지금과 {SW} 판매율 차이(%p)", "계산: summary.TTL.cy.st - ly_same_week.st"), yoy_ev[0]] + CE("rec", "newls") +
                   AXE("PRDT_WEIGHT", "Light", "ny_n") + AXE("PRDT_WEIGHT", "Standard", "ny_n") + [yoy_ev[1], yoy_ev[2], GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)")])

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 ──
oc = AXR("lifestyle", "Outdoor")
_ad = lambda k: ADD.get(k, (None, None))
io, ao = _ad("Outdoor")
insight_so = {
    "I1": dict(text=f"{PLAN} 물량은 {BORD}가 없어 이 페이지에서 정하지 않습니다. 본발주 물량은 {CHK} 판매율이 {S25} 마감 {f1(st_cl['ALL'])}%에 닿는지 보고 정합니다.",
               ev=[cl_ev[0]]),
    "I2": (dict(text=f"{PLAN}에는 Outdoor × Comfortable 다운 베스트 {ao['n']}개를 시장 추가 모델로 계산했고, 시험 물량 상한은 한국 {n0(trial_k(ao))}pcs, 중국 {n0(trial_c(ao))}pcs입니다. "
                     f"{S27} RAW의 웨이브 퀼팅 에어쉘 경량 다운 베스트(3ADVO1076)는 Light 확대 후보라 본발주 우선 후보로 둡니다.",
                ev=[AEV(io, "n", "Outdoor 시장 추가 모델 수"), E(trial_k(ao), "Outdoor 한국 시험 물량 상한(pcs)", f"gap.adds.{io}.trial.KOR.total"), E(trial_c(ao), "Outdoor 중국 시험 물량 상한(pcs)", f"gap.adds.{io}.trial.CHN.total")])
           if ao else dict(text=f"{S27} RAW의 웨이브 퀼팅 에어쉘 경량 다운 베스트(3ADVO1076)는 Light 확대 후보라 본발주 우선 후보로 둡니다.", ev=[])),
    "I3": dict(text=f"중국 본발주 우선 후보는 Light 모델 {lw['ny_n']}개로 두고, 중국 물량은 {CHK} 중국 판매율이 {S25} 중국 마감 {f1(st_cl['CHN'])}%에 닿는지 보고 정합니다.",
               ev=AXE("PRDT_WEIGHT", "Light", "ny_n") + [cl_ev[2]]),
    "I4": dict(text=f"{PLAN}는 {S27} RAW를 모두 유지하므로 Oldmoney 모노그램 프린트 숏 다운 베스트(3ADVA0276)도 남깁니다. "
                    f"{S26} {GMA} 모델의 판매율이 {f1(gma['cy_st'])}%로 가장 낮았기 때문에, 이 모델을 본발주에 넣을지는 {CHK} 판매율로 정합니다.",
               ev=AXE("GRAPHIC", GMA, "cy_st")),
    "I5": dict(text=f"{S27} RAW의 Heavy 모델 베이직 에어쉘 다운 베스트(3ADVO1176)는 {S26}에 같은 무게감 모델이 없어 근거 없음으로 판정했습니다. 본발주 우선 후보에서는 빼고, {CHK} 판매율을 보고 넣을지 정합니다.",
               ev=[]),
    "I6": dict(text=f"한국과 중국 모두 Light 모델 {lw['ny_n']}개를 본발주 우선 후보로 두고, 한국 Hood 모델은 {S27} RAW {nhd['ny_n']}개를 그대로 둡니다.",
               ev=AXE("PRDT_WEIGHT", "Light", "ny_n") + AXE("NECK_TYPE", "Hood", "ny_n")),
}
# 옛 FW 원고(analysis/DV.json)와 FW 공통 화면 문구에서 새 판(선발주 0 · RAW 유지 · 시장 추가 상한)과 어긋나거나 명확성 금지 표현이 든 문장을 고치는 표.
# ne_r79_override(원고)와 ne_r84_fix(화면 글)가 FW에서 적용한다. 숫자가 든 줄은 자료에서 만든다(주간 재실행 때 같이 바뀜).
_NOPRE = not (TOTK or TOTC)
fw_fix = [
    ["25F 마감 확정값과 중국 온라인 Light/Heavy 판매가 같은 방향입니다.", "25F 마감 Heavy 판매율이 25F 평균보다 낮았고 중국 MLB 온라인 다운 판매도 Heavy가 줄어, 두 자료 모두 Heavy가 약하다고 보여 줍니다."],   # 12/22 FW 공통 검사(clarity '같은 방향')
    ["은 판매와 같은 방향입니다", f"은 MLB {S26} Light 판매율이 높은 결과와 일치합니다"],
    ["한국에서만 강한 넥 Hood는", "한국에서만 판매율이 한국 평균보다 높은 넥 Hood는"],
    ["두 지역 모두 약한 라벨 조합은", "두 지역 모두 판매율이 지역 평균보다 낮은 라벨 조합은"],
    ["한국에서만 강한 것은", "한국에서만 판매율이 한국 평균보다 높은 것은"],
    ["두 지역 모두 약한 것은", "두 지역 모두 판매율이 지역 평균보다 낮은 것은"],
    ["로 약했습니다", "로 한국 평균보다 낮았습니다"],
    ["적중 3개 중 2개가 Light였고", "적중 모델 3개에 Light 모델 2개가 들어 있었고"],
    ["적중 3개 중 2개가 Light였습니다", "적중 모델 3개에 Light 모델 2개가 들어 있습니다"],
    ["26F 8개 중 전체 평균 이상 팔린 3개", "26F 모델 8개에서 전체 평균 이상 팔린 모델 3개"],
    ["적중 3개 중 2개가 경량 Light입니다", "적중 모델 3개에 경량 Light 모델 2개가 들어 있습니다"],
    ["27F에는 Street 메가로고 경량과 Outdoor × Comfortable 경량 모델을 더하고 Outdoor × Heavy는 뺍니다.",
     f"{PLAN}는 {S27} RAW를 모두 유지하고, Outdoor × Comfortable 모델은 시장 추가로 시험하며, Outdoor × Heavy 모델은 본발주 우선 후보에서 뺍니다."],
    ["27F에는 중국 물량을 26F 중국 입고보다 늘리고, 한국은 26F 한국 입고 수준에서 Sportive 후드를 지킵니다.", f"{BORD}가 없어 지역별 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    [" 늘리는 곳은 중국입니다.", " 본발주 때 물량을 늘릴 후보는 중국입니다."],
    ["한국 물량은 후드 1개를 중심으로, 중국 물량은 경량 모델을 중심으로 나눠야 합니다.", "본발주 때 한국은 후드 모델을, 중국은 경량 모델을 먼저 봅니다."],
    ["Oldmoney 소재 차별 2개만 소물량", "Oldmoney 소재 차별 모델(물량은 본발주 때 결정)"],
    ["MLB는 들어가지 않습니다", "이 가격대에는 모델을 두지 않습니다"],
    ["Heavy 베스트는 뺍니다.", "Heavy 베스트는 본발주 우선 후보에서 뺍니다."],
    ["MLB 한국 경량은 Wellness 1개로 시험하고 컬러로 차별.", "MLB 한국 경량은 컬러로 차별합니다."],
    ["Light 3개·여성 Wellness 2개를 중국에.", "Light 모델과 여성 Wellness 모델을 중국 본발주 우선 후보로 봅니다."],
    ["MLB Outdoor는 경량·Comfortable 1개로.", "MLB Outdoor는 경량·Comfortable 모델로 시험합니다."],
    ["Semi Over보다 몸에 가까운 Semi Over 이상 핏", "Semi Over보다 몸에 가까운 기본 핏"],
    ["<b>corduroy</b>", "<b>Corduroy</b>"], ["<b>sherpa</b>", "<b>Sherpa</b>"], ["<b>fur</b>", "<b>Fur</b>"], ["<b>fleece</b>", "<b>Fleece</b>"], ["<b>denim</b>", "<b>Denim</b>"], *[[f"<b>{w}<\\/b>", f"<b>{w.title()}<\\/b>"] for w in ("corduroy", "sherpa", "fur", "fleece", "denim")],   # 시장 조직 라벨 표(ne_merge_r79) 한 단어 값 Title Case
    # FW 공통 화면 문구(DJ 시범에서 만든 틀) — 선발주가 없는 품목에 맞게
    ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
    ["한국은 (), 중국은 ", "한국은 같은 라이프스타일의 26F 한국 판매가 없어 시험 물량을 두지 않았고, 중국은 "],
    ["Single Jersey를 Jacquard·Rib 같은 조직감 소재로 바꿉니다", "겉감을 코듀로이·Jacquard 같은 조직감 소재로 바꿉니다"],
    [" 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", ""],
    ["MLB는 그 사양의 모델을 27FW에 유지합니다", "그 사양의 모델을 27FW에 유지합니다"],
    ["MLB는 그 구성의 모델을 27FW에 더합니다", "그 구성의 모델을 27FW에 더합니다"],
    ["MLB는 이 모델들의 사양을 바꿉니다", "이 모델들의 사양을 바꿉니다"],
    ["MLB는 3묶음(", "시장 추가 모델은 3묶음("],
    ["MLB는 유지하는 27F 모델 중", "유지하는 27F 모델 중"],
    ["MLB는 이 1개의 사양 변경을", "이 1개의 사양 변경은"],
    ["MLB는 시장 추가 모델 중", "시장 추가 모델 중"],
    ["모델 수를 27F 선발주 ", "모델 수를 27F RAW "],
    ["모델 수는 27F 선발주 대비", "모델 수는 27F RAW 대비"],
]
if _NOPRE:
    fw_fix += [
        ["제외 모델이 없어 옮겨 올 물량이 없으므로 27FW 물량은 27F 선발주와 같습니다.", f"{BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        ["옮겨 올 물량이 없어 27FW 물량은 27F 선발주와 같습니다", f"{BORD}가 없어 {PLAN} 물량은 본발주 때 정합니다"],
        ["한국은 26F 3개 구성을 유지해 Oldmoney를 내지 않습니다", f"한국 {BORD} 없음 — 본발주 때 결정"],
        ["한국 26F 미출시 — 27F도 한국에 내지 않습니다", f"한국 26F 미출시 — 한국 {BORD} 없음"],
        ["이 컬럼의 1위·꼴찌 값은 27FW 물량 비중이 27F 선발주와 거의 같습니다(변화 0.5%p 미만).", f"{BORD}가 없어 이 컬럼 값의 {PLAN} 물량 비중은 아직 계산하지 않았습니다."],
        ["27FW는 27F 라벨 기준 기본 구성 0개로 셉니다.", f"{BORD}가 없어 {PLAN} 물량 비중은 계산하지 않았습니다."],
        [f"▲ 중국 판매율 1위 Light 모델 수는 27F와 27FW 모두 0개이고, 중국 물량에서 차지하는 비중은 27F 선발주 0.0%에서 27FW 0.0%로 같습니다.",
         f"▲ 중국 판매율 1위 Light 모델은 {S27} RAW에 {lw['ny_n']}개 있고, 물량 비중은 본발주 때 정합니다."],
        [f"▼ 중국 판매율 꼴찌 Standard 모델 수는 27F와 27FW 모두 0개이고, 중국 물량에서 차지하는 비중은 27F 선발주 0.0%에서 27FW 0.0%로 같습니다.",
         f"▼ 중국 판매율 꼴찌 Standard 모델은 {S27} RAW에 {stw['ny_n']}개 있고, 물량 비중은 본발주 때 정합니다."],
        ["27FW 한국 물량은 27F 한국 선발주 0pcs에서 0pcs로, 중국 물량은 27F 중국 선발주 0pcs에서 0pcs로 정합니다.", f"{BORD}가 없어 {PLAN} 한국·중국 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        ["컬러 비중은 MLB 27FW 컬러 수 기준 0.0%이고", f"컬러는 {BORD}가 없어 MLB {PLAN} 컬러 비중을 아직 셀 수 없고"],
        ["27FW 다운 베스트 물량은 27F 선발주 0pcs에서 0pcs로 0% 줄어듭니다. 한국 물량은 0% 줄고, 중국 물량은 0% 줄어듭니다.", f"{BORD}가 없어 {PLAN} 다운 베스트 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        [" 한국 0pcs·중국 0pcs", " 물량은 본발주 때 결정"],
        ["구성합니다. 물량은 0pcs입니다.", "구성합니다. 물량은 본발주 때 정합니다."],
        ["MLB 27F 발주", f"MLB {S27} RAW"],
        ["제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 27FW 물량은 27F 선발주와 같습니다.", f"{BORD}가 없어 이 모델들의 {PLAN} 물량은 본발주 때 정합니다."],
        ["27FW 물량은 한국 0pcs, 중국 0pcs이고, 이와 별도로", f"{PLAN} 물량은 본발주 때 정하고, 이와 별도로"],
    ]

LBL_RX = [r"Ra-Lv(\d)", r"(\d+)[Dd]\b", r"\b(90|80) (?:10|20)\b", r"(\d+)~\d+만", r"\d+~(\d+)만", r"(\d+)만 원 이상"]


def add_lbl(b, keys=("text", "saw")):
    if not isinstance(b, dict) or b.get("nocheck"):
        return
    t = " ".join(b.get(k) or "" for k in keys)
    seen = set()
    for rx in LBL_RX:
        for m in re.finditer(rx, t):
            d = m.group(1)
            if d in seen:
                continue
            seen.add(d)
            b.setdefault("ev", []).append({"ref": "calc.own.cols (라벨값 이름)", "value": int(d), "label": f"라벨값 이름에 든 숫자 — {m.group(0)}"})


from ne_build import check as _nb_check
_ie = []
for _k, _b in insight_so.items():
    add_lbl(_b)
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))
cut_note = dict(text=f"제외 후보는 없습니다. {S27} RAW 모델 가운데 판매율이 낮은 조합에만 해당하는 모델이 없고, {BORD}도 없어 옮길 물량이 없습니다.", ev=CE("cut"))
for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    add_lbl(x, ("saw",))

out = dict(stem=STEM, title=f"DV {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="제품 무게감",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Standard 모델 {stw['ny_n']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 일부를 Light로 바꿉니다"],
                    recommend=f"{CHK} 판매율을 보고 일부를 Light로 바꿉니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[2]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "groups", [(g["title"], len(g["codes"])) for g in rec_groups], "claims", [(c["key"], c["grade"]) for c in claims])

# ── 12/21 FW: 화면 '라벨 조합별 구성' 판(build_site v3_extra가 plan/DV.json을 읽음)을 새 판 구성에 맞춘다 ──
# 옛 점수 구성안(12/14, 제외 2·추가 1)은 새 판(RAW 10개 모두 유지 + 시장 추가 Comfortable 4개)과 어긋난다. 원본은 history/plan_DV.json.bak_1221_FW_DV.
_pf = ROOT / "plan" / f"{STEM}.json"
_pb = ROOT / "history" / f"plan_{STEM}.json.bak_1221_FW_DV"
if False and _pb.exists():   # 12/22 FW 공통 단계 scripts/ne_fw_plan.py(ne_run_stem.sh)로 옮김 — 18개 품목 모두 같은 방법
    _pl = json.loads(_pb.read_text(encoding="utf-8"))
    _add = {}
    for a in ADDS:
        _add[a["lifestyle"].split("(")[0]] = _add.get(a["lifestyle"].split("(")[0], 0) + a["n"]
    for c in _pl["cells"]:
        c["rec"] = c["now"] + (_add.pop(c["lifestyle"], 0) if c["fit"] == "레귤러" else 0)
    for ls, n in _add.items():   # 레귤러 칸이 없던 라이프스타일은 칸을 새로 만든다(판매 이력 없음)
        _pl["cells"].append({k: None for k in _pl["cells"][0]} | dict(lifestyle=ls, fit="레귤러", now=0, rec=n, target=n, judged=False, n26=0, market=True))   # judged=False → "판매 이력 없음" 표기(25F 값 없음)
    _pl["total"] = sum(c["rec"] for c in _pl["cells"])
    _pl["summary"] = dict(keep=_pl["raw_n"], out=0, new=add_n, mod=0)
    _pf.write_text(json.dumps(_pl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("plan cells", [(c["lifestyle"], c["fit"], c["now"], c["rec"]) for c in _pl["cells"]], "total", _pl["total"])
