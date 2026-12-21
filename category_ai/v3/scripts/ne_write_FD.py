"""12/21 새 판 FD(플리스 점퍼) FW 원고 — ne_write_DV.py·ne_write_DJ.py 와 같은 틀·출력 형식.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그것을 반영했는가 → 27FW 방향(무엇을 늘리고 줄일지).
숫자는 review/new/FD_calc.json · 팩(new/r79/override/packs/FD.json) · research/ne/gap_FD.json 에서만 가져온다(손으로 적은 숫자 없음).

FD 사정(12/21 기준, 매주 바뀔 수 있음):
- 26F 모델 7개(Street 4·Outdoor 2·Wellness 1), 25F 모델 5개, 27F RAW 모델 7개(Wellness 5·Oldmoney 2). 27F 선발주는 한 모델도 없다 → 27FW 물량은 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 26F 판매율은 25F 같은 주보다 낮고, 입고는 비슷한데 판매량이 줄었다. Outdoor 기본 플리스 2개가 가장 낮았고, 27F RAW는 Outdoor를 뺐다.
- 라벨 점수표로 고른 칸은 LENGTH_NM 하나이고, 모델 3개 이상인 라벨값 판정·조합 판정은 0개다(모델이 적음). 라벨은 팩의 25F 같은 주 판매율과 나란히 놓고 본다.
- 26F 페이크 퍼(SLOT2_NM Fur) 3개는 평균보다 조금 높았는데 27F RAW에는 Fur가 없다. 인스타·RED 착장 게시물은 퍼·테디 디자인이 대부분 → 시장 추가 Street(WOMEN'S) Fur 1개.
- 27F RAW 7개 모두 DNA 점검에서 걸린다(Wellness Slim 핏·Rib 또는 기능, Oldmoney 조직감) — 공통 규칙 그대로 둔다.
문장 규칙: humanizer-kr · 합니다체 · 주어·목적어 · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]합니다' · 물량은 계산식 숫자만.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=FD python scripts/ne_write_FD.py  →  analysis/new/FD.json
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
STEM, ITEM = "FD", "FD"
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


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
STY = lambda code, f, lb: E(CY[code][f], f"{code} · {lb}", f"pack.internal.styles.cy_all.{code}.{f}")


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
stq_ev = lambda r: [SE(REG[r], "cy.stor", f"{S26} 입고(pcs)"), SE(REG[r], "ly_same_week.stor", f"{SW} 입고(pcs)")]
higher = lambda a, b: "낮습니다" if a < b else ("높습니다" if a > b else "같습니다")
moreless = lambda x: "줄었" if x < 0 else "늘었"

# ── 팩 축 ─────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXR(key, val):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXR(key, val)[field], f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


AXL = {"cy_st": f"{S26A} 판매율", "ly_sw_st": f"{SW} 판매율", "cy_n": f"{S26} 모델 수", "ny_n": f"{S27} RAW 모델 수"}
AXE = lambda key, val, *fs: [AX(key, val, f, AXL[f]) for f in fs]
ls = {v: AXR("lifestyle", v) for v in ("Street", "Wellness", "Outdoor", "Oldmoney")}
fur, flc, cfur = AXR("SLOT2_NM", "Fur"), AXR("SLOT2_NM", "Fleece"), AXR("SLOT2_NM", "Curly Fur")
lcr, lsh, lmd, lsc = AXR("LENGTH_NM", "Crop"), AXR("LENGTH_NM", "Short"), AXR("LENGTH_NM", "Mid"), AXR("LENGTH_NM", "Semi Crop")
gw, gu = AXR("gender", "WOMEN'S"), AXR("gender", "UNISEX")
fso, fov, fco = AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Comfortable")
pb1, pb2 = AXR("PRICE_BAND", "15~19만"), AXR("PRICE_BAND", "≥20만")
# 26F 대표 스타일(팩 스타일 단위)
CW = "3FFDB0466"   # Wellness 여성 후리스 크롭 집업
OUT2 = [s["part_cd"] for s in CYL if s["part_cd"] in ("3AFDB0166", "3AFDB0266")]   # Outdoor 기본 플리스 2개
FUR3 = [s["part_cd"] for s in CYL if (s.get("labels") or {}).get("SLOT2_NM") == "Fur"]

# ── 27F RAW 판정 ────────────────────────────────────────────────
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
pre_m = [m for m in M if m["pre"]]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total27"], mv["CHN"]["total27"]
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": len(up_m), "hold": len(hold_m), "nob": len(nob_m),
       "change": len(PL["change"]), "none": cnt.get(f"{S27} 발주 없음", 0), "pre": len(pre_m), "nopre": len(M) - len(pre_m), "up_pre": 0, "hold_pre": 0, "tba": 0,
       "newls": ls["Oldmoney"]["ny_n"]}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} 발주 없는 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "up_pre": "", "hold_pre": "", "tba": "", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수", "newls": f"{S26} 판매가 없는 라이프스타일의 {S27} RAW 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
ord_ev = [SE(r, "cy.ord", f"{S26} 발주(pcs)") for r in ("KOR", "CHN")]
crop27 = lcr["ny_n"] + lsc["ny_n"]

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
add_n = sum(a["n"] for a in ADDS)
LSD = lambda l: l.replace("(", " ").replace(")", "")   # Street(WOMEN'S) → Street WOMEN'S


def add_cap(a):
    p = [f"한국 {n0(trial_k(a))}pcs" if trial_k(a) else "", f"중국 {n0(trial_c(a))}pcs" if trial_c(a) else ""]
    return "·".join(x for x in p if x) + ("(한국은 같은 라이프스타일의 26F 한국 판매가 없어 상한 없음)" if not trial_k(a) else "")


add_txt = ", ".join(f"{LSD(a['lifestyle'])} {a['n']}개가 {add_cap(a)}" for a in ADDS)
add_ev = [E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합")] + [x for i, a in enumerate(ADDS) for x in (
    [AEV(i, "n", f"{LSD(a['lifestyle'])} 시장 추가 모델 수")] + ([E(trial_k(a), f"{LSD(a['lifestyle'])} 한국 시험 물량 상한(pcs)", f"gap.adds.{i}.trial.KOR.total")] if trial_k(a) else [])
    + ([E(trial_c(a), f"{LSD(a['lifestyle'])} 중국 시험 물량 상한(pcs)", f"gap.adds.{i}.trial.CHN.total")] if trial_c(a) else []))]
FA = next(((i, a) for i, a in enumerate(ADDS) if (a.get("spec") or {}).get("mat") == "fur"), (None, None))
fi, fa = FA
fur_cap = add_cap(fa) if fa else ""
fur_cap_ev = ([E(trial_k(fa), "Street WOMEN'S 한국 시험 물량 상한(pcs)", f"gap.adds.{fi}.trial.KOR.total")] if fa and trial_k(fa) else []) + \
             ([E(trial_c(fa), "Street WOMEN'S 중국 시험 물량 상한(pcs)", f"gap.adds.{fi}.trial.CHN.total")] if fa and trial_c(fa) else [])
fur_n_ev = [AEV(fi, "n", "Street WOMEN'S Fur 시장 추가 모델 수")] if fa else []
CNT["add"] = add_n
CNT["plan"] = CNT["rec"] + add_n
CL["add"], CL["plan"] = "시장 추가 모델 수", f"{PLAN} 모델 수(RAW 유지 + 시장 추가)"

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 플리스 점퍼(FD) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{S26} 입고는 {SW}와 거의 같았지만({n0(stor_ly['ALL'])}pcs → {n0(stor['ALL'])}pcs), 판매량은 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {moreless(yoy['ALL'])}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + stq_ev("ALL") + [R("own.n26", f"{S26} FD 모델 수"), R("own.n25", f"{S25} FD 모델 수"), R("own.n27", f"{S27} RAW 모델 수")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 해당 모델이 3개 이상이고 {S26} 지금 판매율이 같은 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 판단합니다. "
                      f"플리스 점퍼는 {S26} 모델이 적어 이 기준을 넘은 라벨 칸이 없습니다. 그래서 라이프스타일·소재·기장·성별·핏·가격대마다 {S26} 지금 판매율을 팩에 있는 {SW} 판매율과 나란히 놓고 신호로만 봤습니다. "
                      f"{S27} RAW 모델은 모두 {BORD}가 없어 물량은 정하지 않았습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Wellness 모델 {ls['Wellness']['cy_n']}개가 {f1(ls['Wellness']['cy_st'])}%({SW} {f1(ls['Wellness']['ly_sw_st'])}%), "
                                                 f"Street 모델 {ls['Street']['cy_n']}개가 {f1(ls['Street']['cy_st'])}%({SW} {f1(ls['Street']['ly_sw_st'])}%), Outdoor 모델 {ls['Outdoor']['cy_n']}개가 {f1(ls['Outdoor']['cy_st'])}%({SW} {f1(ls['Outdoor']['ly_sw_st'])}%)입니다. "
                                                 f"Outdoor 기본 플리스 {nm26(OUT2[0])}·{nm26(OUT2[1])}의 판매율은 {f1(CY[OUT2[0]]['st'])}%·{f1(CY[OUT2[1]]['st'])}%로 가장 낮았습니다. "
                                                 f"{S27} RAW는 Outdoor {ls['Outdoor']['ny_n']}개, Street {ls['Street']['ny_n']}개, Wellness {ls['Wellness']['ny_n']}개, Oldmoney {ls['Oldmoney']['ny_n']}개로, 가장 약했던 Outdoor를 빼고 가장 잘 팔린 Wellness를 늘렸습니다. "
                                                 f"Oldmoney {ls['Oldmoney']['ny_n']}개는 {S26}에 같은 라이프스타일 모델이 없어 판매 근거가 없습니다.",
         ev=[x for v in ("Wellness", "Street", "Outdoor") for x in AXE("lifestyle", v, "cy_n", "cy_st", "ly_sw_st", "ny_n")] + AXE("lifestyle", "Oldmoney", "ny_n")
            + [STY(c, "st", f"{S26} 전체 판매율(%)") for c in OUT2]),
    dict(tag="소재(SLOT2_NM)", text=f"소재 칸으로 나누면 Fur(페이크 퍼) 모델 {fur['cy_n']}개의 {S26A} 판매율은 {f1(fur['cy_st'])}%로 FD 평균 {f1(st_now['ALL'])}%보다 높고 {SW} {f1(fur['ly_sw_st'])}%보다도 높습니다. "
                                    f"Fleece 모델 {flc['cy_n']}개는 {f1(flc['cy_st'])}%로 {SW} {f1(flc['ly_sw_st'])}%의 절반에 못 미쳤습니다. "
                                    f"그런데 {S27} RAW는 Fleece {flc['ny_n']}개·Curly Fur {cfur['ny_n']}개이고 Fur 모델은 {fur['ny_n']}개라, {S26}에 덜 떨어진 페이크 퍼가 빠졌습니다.",
         ev=AXE("SLOT2_NM", "Fur", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("SLOT2_NM", "Fleece", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("SLOT2_NM", "Curly Fur", "ny_n") + [now_ev[0]]),
    dict(tag="기장", text=f"기장은 Crop 모델 {lcr['cy_n']}개의 {S26A} 판매율이 {f1(lcr['cy_st'])}%({SW} {f1(lcr['ly_sw_st'])}%)로 가장 높았고, Short 모델 {lsh['cy_n']}개는 {f1(lsh['cy_st'])}%, Mid 모델 {lmd['cy_n']}개는 {f1(lmd['cy_st'])}%였습니다. "
                             f"Crop 3개는 Wellness 크롭 집업 1개와 크롭 페이크 퍼 2개라, 기장과 소재 차이를 자료로 가를 수 없습니다. {S27} RAW는 Crop {lcr['ny_n']}개·Semi Crop {lsc['ny_n']}개·Short {lsh['ny_n']}개입니다.",
         ev=AXE("LENGTH_NM", "Crop", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("LENGTH_NM", "Short", "cy_n", "cy_st", "ny_n") + AXE("LENGTH_NM", "Mid", "cy_n", "cy_st") + AXE("LENGTH_NM", "Semi Crop", "ny_n")),
    dict(tag="성별 · 핏", text=f"성별은 WOMEN'S 모델 {gw['cy_n']}개가 {f1(gw['cy_st'])}%({SW} {f1(gw['ly_sw_st'])}%), UNISEX 모델 {gu['cy_n']}개가 {f1(gu['cy_st'])}%({SW} {f1(gu['ly_sw_st'])}%)입니다. "
                                f"핏은 {S26} {O['n26']}개 중 Semi Over가 {fso['cy_n']}개({f1(fso['cy_st'])}%)였고, {S27} RAW는 Semi Over {fso['ny_n']}개·Comfortable {fco['ny_n']}개, WOMEN'S {gw['ny_n']}개·UNISEX {gu['ny_n']}개로 여성 비중이 커졌습니다.",
         ev=AXE("gender", "WOMEN'S", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("gender", "UNISEX", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n")
            + AXE("FIT_INFO1", "Comfortable", "ny_n") + [R("own.n26", f"{S26} FD 모델 수")]),
    dict(tag="가격대", text=f"가격대로 나누면 15~19만 원 모델 {pb1['cy_n']}개의 {S26A} 판매율이 {f1(pb1['cy_st'])}%로 {SW} {f1(pb1['ly_sw_st'])}%보다 크게 낮았고, 20만 원 이상 모델 {pb2['cy_n']}개는 {f1(pb2['cy_st'])}%({SW} {f1(pb2['ly_sw_st'])}%)였습니다. "
                               f"15~19만 원 모델에는 Outdoor 기본 플리스 2개가 들어 있어, 가격대보다 모델 차이가 컸습니다. {S27} RAW는 가격대 칸이 아직 비어 있습니다.",
         ev=AXE("PRICE_BAND", "15~19만", "cy_n", "cy_st", "ly_sw_st") + AXE("PRICE_BAND", "≥20만", "cy_n", "cy_st", "ly_sw_st") + [E(15, "가격대 하한(만 원)", "라벨값 이름"), E(19, "가격대 상한(만 원)", "라벨값 이름"), E(20, "가격대(만 원)", "라벨값 이름"), E(len(OUT2), "Outdoor 기본 플리스 모델 수", "pack.internal.styles.cy_all (센 수)")]),
]
combos, effects = [], []
cells_note = dict(text=f"라이프스타일 × 핏 칸은 {S26} 모델이 칸마다 1~4개뿐이라 조합 판정을 하지 않았습니다.",
                  ev=[E(1, "칸당 최소 모델 수", "calc.own.cells"), AX("lifestyle", "Street", "cy_n", f"{S26} 모델 수")])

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
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"
TB, SC, FJ = "teddy bear coat", "shearling coat", "Fur Jacket"

p2 = []
if TK:
    p2.append(dict(src="티몰", title="티몰 플리스 점퍼는 판매량의 대부분이 기본 플리스였고, 두꺼운 플리스의 상품당 판매량이 가장 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 플리스 점퍼 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"플리스(摇粒绒·抓绒) 상품이 판매량의 {f1(tk('플리스')['qty_pct'])}%였고, 양털·셰르파(羊羔绒·羊羔毛) 상품은 {f1(tk('양털')['qty_pct'])}%였습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 두꺼운(加厚·加绒) {tk('두꺼운')['per_vs_all']}, 플리스 {tk('플리스')['per_vs_all']}, 하프집 {tk('하프집')['per_vs_all']}, 아웃도어 {tk('아웃도어')['per_vs_all']}, 양털·셰르파 {tk('양털')['per_vs_all']}이었고, "
             f"리버시블 {tk('리버시블')['per_vs_all']}, 여유 핏(宽松) {tk('여유')['per_vs_all']}, 레트로 {tk('레트로')['per_vs_all']}은 평균보다 적었습니다. 상품당 판매량은 판매량이 매우 큰 상위 상품 몇 개에 크게 흔들립니다.",
         compare=f"티몰 판매량은 기본 플리스와 아웃도어 상품에 몰려 있지만, MLB {S26} Outdoor 기본 플리스 2개의 판매율은 가장 낮았습니다. "
                 f"중국 판매량이 큰 기본 플리스 시장은 안타(ANTA)·蕉下 같은 스포츠·아웃도어 브랜드 상품이 상위를 차지했습니다.",
         use=f"{PLAN} 중국 구성은 기본 플리스로 스포츠 브랜드와 겨루지 않고, {S27} RAW의 Wellness 여성 플리스와 시장 추가 모델로 둡니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의"), TE("플리스", "qty_pct", "판매량 비중(%)"), TE("양털", "qty_pct", "판매량 비중(%)")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("두꺼운", "플리스", "하프집", "아웃도어", "양털", "리버시블", "여유", "레트로")],
         imgs=[x for k in ("플리스", "양털") for x in tk(k)["top"][:2]], verdict={"퍼": "자료 없음", "크롭": "자료 없음", "여유": "다름"}))
p2 += [
    dict(src="무신사", title="무신사 플리스 랭킹은 플리스·뽀글이가 절반이었고, 무스탕·퍼가 3분의 1이었습니다",
         saw=f"무신사 플리스 점퍼 랭킹 상품은 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})입니다. 무신사 분류로는 플리스·뽀글이가 {f1(mu['category']['플리스/뽀글이'])}%, 무스탕·퍼가 {f1(mu['category']['무스탕/퍼'])}%, 아노락 재킷이 {f1(mu['category']['아노락 재킷'])}%였습니다. "
             f"사진 디자인 라벨로는 {TB} {f1(D_[TB]['pct'])}%, Zip-front Jacket {f1(D_['Zip-front Jacket']['pct'])}%, {SC} {f1(D_[SC]['pct'])}%, {FJ} {f1(D_[FJ]['pct'])}% 순이었고, "
             f"가격 가운데값은 Zip-front Jacket {n0(D_['Zip-front Jacket']['price_med'])}원, {TB} {n0(D_[TB]['price_med'])}원, {FJ} {n0(D_[FJ]['price_med'])}원이었습니다.",
         compare=f"무신사에서는 플리스 집업과 퍼·테디 아우터가 함께 팔립니다. MLB {S26} 페이크 퍼 판매율이 기본 플리스보다 높은 결과와 같은 쪽입니다.",
         use=f"{PLAN} 한국에는 {S27} RAW 플리스 집업을 두고, 퍼·테디 모델은 시장 추가 모델로 시험합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.category.플리스/뽀글이", "무신사 플리스·뽀글이 분류 비중(%)"), R("market.musinsa.category.무스탕/퍼", "무신사 무스탕·퍼 분류 비중(%)"),
             R("market.musinsa.category.아노락 재킷", "무신사 아노락 재킷 분류 비중(%)")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in (TB, "Zip-front Jacket", SC, FJ)]
            + [R(f"market.musinsa.design.{k}.price_med", f"{k} 가격 가운데값(원)") for k in ("Zip-front Jacket", TB, FJ)],
         verdict={"퍼": "같음", "크롭": "자료 없음", "여유": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈와 두께 이야기가 가장 많았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%, "
             f"촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%였습니다. 기장 후기에는 '짧아서 긴바지와 잘 어울린다'는 칭찬이 있었습니다.",
         compare=f"짧은 기장을 칭찬하는 후기는 MLB {S26} Crop 모델의 판매율이 높은 결과와 같습니다. 두께·촉감 후기가 많아, 플리스는 소재 감촉이 구매 이유가 됩니다.",
         use=f"{PLAN} 품평에서 Wellness 플리스의 두께와 촉감을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "두께·계절감", "색상", "촉감·소재", "기장")],
         verdict={"크롭": "같음"}),
    dict(src="경쟁사", title="경쟁사 플리스 점퍼는 Fleece 소재·숏 기장이 대부분이었고, 핏은 여유 핏이 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 플리스 점퍼 상품 {n0(br['n'])}개에서 핏은 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%, 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len', '숏(엉덩이)', '경쟁사'))}%, 크롭 {f1(GM('len', '크롭(허리선)', '경쟁사'))}%였고, 소재는 Fleece {f1(GM('mat', 'fleece', '경쟁사'))}%, Sherpa {f1(GM('mat', 'sherpa', '경쟁사'))}%, Fur {f1(GM('mat', 'fur', '경쟁사'))}%였습니다. "
             f"상품명 키워드는 플리스가 {f1(bk('플리스')['pct'])}%로 가장 많았고, 풀집업이 {f1(bk('풀집업')['pct'])}%, 하프집이 {f1(bk('하프집')['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%로 경쟁사와 비슷하고, 숏 기장은 {f1(GA['len']['숏(엉덩이)']['mlb28'])}%로 경쟁사보다 적습니다. "
                 f"MLB {S26}에서는 Crop 모델의 판매율이 높아, 경쟁사의 숏 기장 비중과 MLB 판매 결과가 엇갈립니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 숏 기장으로 계산하고, {S27} RAW의 Crop·Semi Crop 모델은 그대로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), GE("mat", "fleece", "경쟁사", "경쟁사 Fleece 비중(%)"),
             GE("mat", "sherpa", "경쟁사", "경쟁사 Sherpa 비중(%)"), GE("mat", "fur", "경쟁사", "경쟁사 Fur 비중(%)"), BKE("플리스", "플리스"), BKE("풀집업", "풀집업"), BKE("하프집", "하프집"),
             G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)"), G28("len", "숏(엉덩이)", f"MLB {PLAN} 숏 기장 비중(%)")],
         verdict={"퍼": "다름", "크롭": "다름", "여유": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물은 테디·시어링·퍼 아우터가 대부분이었고, 핏은 거의 모두 여유 핏이었습니다",
         saw=f"인스타 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 {TB} {f1(ig['design']['dist'][TB])}%, {FJ} {f1(ig['design']['dist'][FJ])}%, {SC} {f1(ig['design']['dist'][SC])}%, Fur Coat {f1(ig['design']['dist']['Fur Coat'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였고, 기장 라벨 게시물 {ig['len']['labeled_posts']}건은 숏 {f1(ig['len']['dist']['숏(엉덩이)'])}%, 미드 {f1(ig['len']['dist']['미드(허벅지)'])}%, 크롭 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다.",
         compare=f"인스타 게시물의 플리스 점퍼 착장은 퍼·테디 아우터가 대부분이라, Fur 모델이 없는 MLB {S27} RAW와 다릅니다. 여유 핏 비중은 MLB {S27} RAW의 Semi Over 구성과 같은 쪽입니다.",
         use=f"{PLAN}에 Street 여성 Fur 모델 1개를 시장 추가로 계산합니다.",
         ev=[R("market.insta.season_posts", "인스타 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)")]
            + fur_n_ev + [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in (TB, FJ, SC, "Fur Coat")] + [R(f"market.insta.len.dist.{k}", f"{k} 비중(%)") for k in ("숏(엉덩이)", "미드(허벅지)", "크롭(허리선)")],
         verdict={"퍼": "같음", "크롭": "다름", "여유": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 퍼 재킷이 대부분이었고, 숏 기장과 여유 핏이 많았습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 디자인은 {FJ} {f1(rd['design']['dist'][FJ])}%, {TB} {f1(rd['design']['dist'][TB])}%였고, "
             f"소재는 Fur {f1(rd['mat']['dist']['fur'])}%, Sherpa {f1(rd['mat']['dist']['sherpa'])}%였습니다. 핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였고, "
             f"컬러는 beige {f1(rd['color']['dist']['beige'])}%, brown {f1(rd['color']['dist']['brown'])}%, white {f1(rd['color']['dist']['white'])}% 순이었습니다.",
         compare=f"RED에서도 퍼 재킷이 대부분이라 인스타와 같은 쪽입니다. MLB {S26} 페이크 퍼 3개의 중국 판매가 가장 많았던 점과도 맞습니다.",
         use=f"중국 {PLAN} 시장 추가 Fur 모델은 beige·brown 같은 뉴트럴 컬러로 계산합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R(f"market.red.season.design.dist.{FJ}", f"RED {FJ} 비중(%)"), R(f"market.red.season.design.dist.{TB}", f"RED {TB} 비중(%)"),
             R("market.red.season.mat.dist.fur", "RED Fur 비중(%)"), R("market.red.season.mat.dist.sherpa", "RED Sherpa 비중(%)"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"),
             R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("beige", "brown", "white")],
         verdict={"퍼": "같음", "크롭": "다름", "여유": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="퍼", claim="페이크 퍼(Fur) 아우터는 시장에 많고 MLB에서도 평균보다 잘 팔렸다", own=f"{S26} Fur 모델 {fur['cy_n']}개 {f1(fur['cy_st'])}%({SW} {f1(fur['ly_sw_st'])}%)", action=f"Street WOMEN'S Fur 모델 1개를 시장 추가로 시험"),
    dict(key="크롭", claim="Crop 기장은 MLB에서 잘 팔리지만 시장 다수 기장은 아니다", own=f"{S26} Crop 모델 {lcr['cy_n']}개 {f1(lcr['cy_st'])}%, Short {f1(lsh['cy_st'])}%", action=f"{S27} RAW의 Crop·Semi Crop {crop27}개 유지, 시장 추가는 숏 기장"),
    dict(key="여유", claim="플리스 점퍼는 여유(Semi Over 이상) 핏이 주력이다", own=f"{S26} Semi Over 모델 {fso['cy_n']}개 {f1(fso['cy_st'])}%", action=f"{S27} RAW의 Semi Over {fso['ny_n']}개 유지"),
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
                     f"확대 후보는 {CNT['up']}개, 제외 후보는 {CNT['cut']}개, 근거 없음은 {CNT['nob']}개입니다. "
                     f"근거 없음이 많은 것은 {S26} 모델이 적어 모델 3개 이상인 라벨값이 없고, {S27} RAW의 Wellness·Oldmoney 플리스와 같은 사양의 {S26} 모델이 거의 없기 때문입니다.",
                ev=CE("n27", "up", "cut", "nob"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 아직 없습니다. 참고로 {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. "
                   f"{BORD}가 없어 옮길 물량도 없으므로, {PLAN} 물량은 이 페이지에서 정하지 않고 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)
rec_groups = []
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개이고, 여기에 시장 추가 모델 {add_n}개를 더합니다. "
                      f"판매 근거로 고른 확대 후보는 {CNT['up']}개라, 본발주 우선 순서는 {CHK} 판매율로 정합니다.",
                 ev=CE("judged", "cut", "rec", "up") + [add_ev[0]])

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]


def FR(r, fam, field, label):
    return R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def FV(r, fam, field):
    return CO["region"][r]["fam"][fam][field]


MKC = CO["market"]
color_blocks = [
    dict(tag=f"brown · {S26}", text=f"컬러 단위(스타일 × 컬러) {S26} 판매율은 brown이 한국 {f1(FV('KOR', 'brown', 'st'))}%(한국 평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN', 'brown', 'st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)입니다. "
                                    f"brown은 판매 비중이 한국 {f1(FV('KOR', 'brown', 'sale_pct'))}%, 중국 {f1(FV('CHN', 'brown', 'sale_pct'))}%로 가장 큰 컬러이고, 판매율은 두 지역 모두 평균과 비슷했습니다.",
         ev=[FR("KOR", "brown", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "brown", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"),
             FR("KOR", "brown", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "brown", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="white · grey · 신호", text=f"한국 white {f1(FV('KOR', 'white', 'st'))}%, 중국 grey {f1(FV('CHN', 'grey', 'st'))}%·white {f1(FV('CHN', 'white', 'st'))}%는 지역 평균보다 높았지만, 각각 컬러 단위가 하나뿐이라 신호로만 봅니다. "
                                         f"한국 green {f1(FV('KOR', 'green', 'st'))}%·blue {f1(FV('KOR', 'blue', 'st'))}%는 한국 평균보다 낮았습니다.",
         ev=[FR("KOR", "white", "st", f"{S26} 판매율"), FR("CHN", "grey", "st", f"{S26} 판매율"), FR("CHN", "white", "st", f"{S26} 판매율"), FR("KOR", "green", "st", f"{S26} 판매율"), FR("KOR", "blue", "st", f"{S26} 판매율")]),
    dict(tag="시장 컬러", text=f"RED 게시물은 beige {f1(MKC['red']['dist']['beige'])}%, brown {f1(MKC['red']['dist']['brown'])}%, white {f1(MKC['red']['dist']['white'])}% 순이었고, "
                              f"경쟁사 플리스 점퍼는 black {f1(MKC['competitors']['all']['dist']['black'])}%, grey {f1(MKC['competitors']['all']['dist']['grey'])}%, brown {f1(MKC['competitors']['all']['dist']['brown'])}% 순이었습니다. "
                              f"{BORD}가 없어 {S27} 컬러 비중은 아직 비교할 수 없습니다.",
         ev=[E(MKC["red"]["dist"][k], f"RED {k} 비중(%)", f"calc.color.market.red.dist.{k}") for k in ("beige", "brown", "white")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "grey", "brown")]),
]
top_color = dict(text=f"brown 컬러 단위의 {S26} 판매 비중이 중국 {f1(FV('CHN', 'brown', 'sale_pct'))}%로 가장 크고 RED 게시물도 beige·brown이 {f1(MKC['red']['dist']['beige'])}%·{f1(MKC['red']['dist']['brown'])}%로 많기 때문에, "
                      f"{PLAN} 본발주 컬러는 brown·beige 같은 뉴트럴 컬러를 중심에 두고 {CHK} 판매율로 비중을 정합니다.",
                 ev=[FR("CHN", "brown", "sale_pct", f"{S26} 판매 비중(%)"), E(MKC["red"]["dist"]["beige"], "RED beige 비중(%)", "calc.color.market.red.dist.beige"), E(MKC["red"]["dist"]["brown"], "RED brown 비중(%)", "calc.color.market.red.dist.brown")])
col_rank = []

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 플리스 점퍼 판매율은 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 낮고 그중 Outdoor 기본 플리스가 {f1(ls['Outdoor']['cy_st'])}%로 가장 낮았는데, {S27} RAW가 Outdoor를 빼고 Wellness 모델 {ls['Wellness']['ny_n']}개로 짰기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 모두 유지하고 시장 추가 모델 {add_n}개를 더해 {CNT['plan']}개로 구성합니다. {BORD}가 없어 물량은 {CHK} 판매율로 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + AXE("lifestyle", "Outdoor", "cy_st") + AXE("lifestyle", "Wellness", "ny_n") + CE("rec", "add", "plan")),
    dict(text=f"{S26} Fur(페이크 퍼) 모델 {fur['cy_n']}개의 판매율이 {f1(fur['cy_st'])}%로 FD 평균보다 높고 인스타·RED 착장 게시물도 퍼·테디 아우터가 대부분이기 때문에, "
              f"{S27} RAW에서 빠진 Fur 모델을 Street WOMEN'S 시장 추가 모델 1개로 시험합니다.",
         ev=AXE("SLOT2_NM", "Fur", "cy_n", "cy_st") + fur_n_ev),
    top_color,
    dict(text=f"한국 {S26} 입고가 {SW}보다 {f1(stor_chg['KOR'])}% 늘었는데 한국 판매율은 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 크게 낮기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 입고 {n0(stor['KOR'])}pcs를 넘기지 않을지 {CHK} 한국 판매율로 정합니다.",
         ev=[stor_ev[1], now_ev[1], sw_ev[1], SE("KOR", "cy.stor", f"{S26} 입고(pcs)")]),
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
DNA = G["dna_sum"]["fail_by_item"]
p5 = [
    dict(text=f"{S26} Fur 모델 {fur['cy_n']}개의 판매율은 {f1(fur['cy_st'])}%로 FD 평균 {f1(st_now['ALL'])}%보다 높았고, {SW} Fur 판매율 {f1(fur['ly_sw_st'])}%보다도 높았습니다. "
              f"그런데 {S27} RAW에는 Fur 모델이 {fur['ny_n']}개입니다. 시장 계산은 인스타·RED의 Fur·{TB} 비중으로 Street WOMEN'S Fur 모델 1개를 냈고, 시험 물량 상한은 {fur_cap}입니다. "
              f"시험 모델이 팔리면 리오더하고, 본발주에 넣을지는 {CHK} Fur 판매율로 정합니다.",
         ev=AXE("SLOT2_NM", "Fur", "cy_n", "cy_st", "ly_sw_st", "ny_n") + [now_ev[0]] + fur_cap_ev + fur_n_ev),
    dict(text=f"{S27} RAW의 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개는 {S26}에 같은 라이프스타일 모델이 없어 판매 근거가 없고, MLB DNA 조직감 기준에 맞지 않는 모델이 {DNA.get('Oldmoney · 조직감', 0)}개입니다. "
              f"두 모델을 본발주에 얼마나 넣을지 {CHK} 판매율로 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "ny_n") + [E(DNA.get("Oldmoney · 조직감", 0), "Oldmoney 조직감 기준 미달 모델 수", "gap.dna_sum.fail_by_item")]),
    dict(text=f"시장 추가 계산은 {add_n}개 모델을 냈고, 시험 물량 상한은 {add_txt}입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {BORD}에 더하지 않은 별도 상한입니다.",
         ev=add_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 모두 {BORD}가 없고, 가격대 칸도 비어 있습니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 선발주가 들어오거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + ([E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/{ITEM}_weekly.json D") for k in ("a", "b", "add", "del")] if WD else [])),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·소재·기장·성별·핏·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다. 시장 추가 모델은 시험 물량 상한까지만 둡니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨은 팩의 {SW} 판매율과 비교했습니다.",
        f"{S27} RAW 모델은 모두 {BORD}가 없습니다. 본발주 물량은 아직 없습니다.",
        f"{S26} 모델이 {O['n26']}개, 한국 판매 모델은 {SM('KOR', 'cy', 'styles')}개뿐이라 모델 3개 이상인 라벨값이 없어 라벨 판정을 하지 못했습니다.",
        f"{S26} 판매 칸(SLOT2_NM·LENGTH_NM)과 {S27} RAW 칸(WEAVE·SLOT2_NM)이 달라, 소재는 상품명과 SLOT2_NM으로 맞췄습니다. {S27} RAW의 가격대·그래픽 칸은 비어 있습니다.",
        f"인스타 게시물은 {md(ig['period'][0])}부터 모은 자료라 {S26} 시즌 창보다 깁니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{S26A} 플리스 점퍼 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 낮고 Outdoor 기본 플리스가 가장 약했는데 {S27} RAW가 Outdoor를 빼고 Wellness로 짰기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 유지하고 시장 추가 {add_n}개를 더해 {CNT['plan']}개로 구성합니다.",
    f"· 물량 — {BORD}가 없어 본발주 물량은 {CHK} 판매율로 정합니다.",
    f"· 지역 — 한국 판매량이 {SW}보다 {f1(abs(yoy['KOR']))}%, 중국이 {f1(abs(yoy['CHN']))}% 줄었습니다.",
    f"· 소재 — {S26} Fur 모델 판매율 {f1(fur['cy_st'])}%가 Fleece {f1(flc['cy_st'])}%보다 높은데 {S27} RAW에는 Fur가 없어, Street WOMEN'S Fur 1개를 시험합니다.",
    f"· 점검 — {S26} 판매가 없는 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개는 본발주 전에 다시 봅니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[now_ev[0], sw_ev[0], yoy_ev[1], yoy_ev[2]] + CE("rec", "add", "plan") + AXE("SLOT2_NM", "Fur", "cy_st") + AXE("SLOT2_NM", "Fleece", "cy_st") + AXE("lifestyle", "Oldmoney", "ny_n") + fur_n_ev)

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 ──
insight_so = {
    "I1": dict(text=f"{S27} RAW에 없는 페이크 퍼(Fur)는 Street WOMEN'S 시장 추가 모델 1개로 시험하고, 시험 물량 상한은 {fur_cap}입니다. 본발주에 넣을지는 {CHK} Fur 판매율로 정합니다.",
               ev=fur_cap_ev + fur_n_ev),
    "I2": dict(text=f"{S27} RAW는 Outdoor 모델이 {ls['Outdoor']['ny_n']}개이고 Wellness 모델이 {ls['Wellness']['ny_n']}개라, 한국 입고를 Outdoor 기본 플리스에 싣는 구성은 없어졌습니다. "
                    f"한국 본발주 물량은 {CHK} 한국 판매율이 {S25} 한국 마감 {f1(st_cl['KOR'])}%에 닿는지 보고 정합니다.",
               ev=AXE("lifestyle", "Outdoor", "ny_n") + AXE("lifestyle", "Wellness", "ny_n") + [cl_ev[1]]),
    "I3": dict(text=f"중국 본발주는 Wellness 모델 {ls['Wellness']['ny_n']}개를 우선 후보로 두고, 중국 물량은 {CHK} 중국 판매율이 {S25} 중국 마감 {f1(st_cl['CHN'])}%에 닿는지 보고 정합니다.",
               ev=AXE("lifestyle", "Wellness", "ny_n") + [cl_ev[2]]),
    "I4": dict(text=f"{PLAN}는 Wellness 크롭 계열을 포함한 {S27} RAW 모델 {CNT['rec']}개를 모두 유지하고, 리버시블 모델 2개(3FFDA0476·3AFDO0176)의 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=CE("rec") + [E(2, "27F RAW 리버시블 모델 수", "calc.models27 상품명 '리버시블'")]),
    "I5": dict(text=f"{S27} RAW 정가 칸이 비어 있어 TAG는 이 페이지에서 정하지 않습니다. {S26} Wellness 크롭 집업이 {n0(CY[CW]['tag_price'])}원에 한국 판매율 {f1(CY[CW]['kor_st'])}%였으므로, Wellness TAG는 본발주 때 이 가격을 기준으로 봅니다.",
               ev=[STY(CW, "tag_price", "TAG(원)"), STY(CW, "kor_st", f"{S26} 한국 판매율(%)")]),
    "I6": dict(text=f"{PLAN}는 {S27} RAW의 Crop {lcr['ny_n']}개·Semi Crop {lsc['ny_n']}개·Short {lsh['ny_n']}개를 그대로 두고, 시장 추가 모델 {add_n}개는 숏 기장으로 계산해 시장 다수 기장도 둡니다.",
               ev=AXE("LENGTH_NM", "Crop", "ny_n") + AXE("LENGTH_NM", "Semi Crop", "ny_n") + AXE("LENGTH_NM", "Short", "ny_n") + [add_ev[0]]),
}
assert sum(1 for m in M if "리버시블" in m["name"]) == 2

# 옛 FW 원고(analysis/FD.json)와 FW 공통 화면 문구에서 새 판(선발주 0 · RAW 유지 · 시장 추가 상한)과 어긋나거나 명확성 금지 표현이 든 문장을 고치는 표.
# ne_r79_override(원고)와 ne_r84_fix(화면 글)가 FW에서 적용한다.
_NOPRE = not (TOTK or TOTC)
fw_fix = [
    ["<b>corduroy</b>", "<b>Corduroy</b>"], ["<b>sherpa</b>", "<b>Sherpa</b>"], ["<b>fur</b>", "<b>Fur</b>"], ["<b>fleece</b>", "<b>Fleece</b>"], ["<b>shearling</b>", "<b>Shearling</b>"], ["<b>suede</b>", "<b>Suede</b>"],
    *[[f"<b>{w}<\\/b>", f"<b>{w.title()}<\\/b>"] for w in ("corduroy", "sherpa", "fur", "fleece", "shearling", "suede")],
    # FW 공통 화면 문구(DJ 시범에서 만든 틀) — 선발주가 없는 품목에 맞게
    ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
    ["한국은 (), 중국은 ", "한국은 같은 라이프스타일의 26F 한국 판매가 없어 시험 물량을 두지 않았고, 중국은 "],
    [" 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", ""],
    ["MLB는 그 사양의 모델을 27FW에 유지합니다", "그 사양의 모델을 27FW에 유지합니다"],
    ["MLB는 그 구성의 모델을 27FW에 더합니다", "그 구성의 모델을 27FW에 더합니다"],
    ["MLB는 이 모델들의 사양을 바꿉니다", "이 모델들의 사양을 바꿉니다"],
    ["MLB는 유지하는 27F 모델 중", "유지하는 27F 모델 중"],
    ["MLB는 시장 추가 모델 중", "시장 추가 모델 중"],
    ["모델 수를 27F 선발주 ", "모델 수를 27F RAW "],
    ["모델 수는 27F 선발주 대비", "모델 수는 27F RAW 대비"],
    ["MLB 26F 판매와 27F 선발주에서 판매율이 높았던", "MLB 26F 판매와 27F RAW에서 판매율이 높았던"],
    ["권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다.", "27FW 물량은 27F 선발주가 없어 본발주 때 정합니다."],
]
if _NOPRE:
    fw_fix += [
        ["제외 모델이 없어 옮겨 올 물량이 없으므로 27FW 물량은 27F 선발주와 같습니다.", f"{BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        ["옮겨 올 물량이 없어 27FW 물량은 27F 선발주와 같습니다", f"{BORD}가 없어 {PLAN} 물량은 본발주 때 정합니다"],
        ["제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 27FW 물량은 27F 선발주와 같습니다.", f"{BORD}가 없어 이 모델들의 {PLAN} 물량은 본발주 때 정합니다."],
        ["27FW는 27F 라벨 기준 기본 구성 0개로 셉니다.", f"{BORD}가 없어 {PLAN} 물량 비중은 계산하지 않았습니다."],
        [" 한국 0pcs·중국 0pcs", " 물량은 본발주 때 결정"],
        ["구성합니다. 물량은 0pcs입니다.", "구성합니다. 물량은 본발주 때 정합니다."],
        ["MLB 27F 발주", f"MLB {S27} RAW"],
        ["27FW 물량은 한국 0pcs, 중국 0pcs이고, 이와 별도로", f"{PLAN} 물량은 본발주 때 정하고, 이와 별도로"],
    ]
_fp = f1(fur["sw_progress_pct"])
_n = CNT["n27"]
_LS3 = "Wellness 1개, Street WOMEN'S 1개, Street UNISEX 1개"
fw_fix += [
    # 옛 원고 숫자 — 팩 SLOT2_NM·PRICE_BAND 값과 다른 것(옛 원고 계산판이 섞임)
    ["Fur는 25F에 마감 판매의 42.6%만 이 주까지 팔린", f"Fur는 25F에 마감 판매의 {_fp}%만 이 주까지 팔린"],
    ["소재 Fur의 12/20 판매율 25.1%는 25F 같은 주 17.1%보다 높습니다.", f"소재 Fur의 12/20 판매율 {f1(fur['cy_st'])}%는 25F 같은 주 {f1(fur['ly_sw_st'])}%보다 높습니다."],
    ["소재 Fleece의 12/20 판매율은 18.9%로 25F 같은 주 38.7%보다 낮아", f"소재 Fleece의 12/20 판매율은 {f1(flc['cy_st'])}%로 25F 같은 주 {f1(flc['ly_sw_st'])}%보다 낮아"],
    ["페이크 퍼(25F 진도 42.6%)", f"페이크 퍼(25F 진도 {_fp}%)"],
    ["15~19만원의 전체 판매율은 18.4%로 25F 같은 주 50.2%보다", f"15~19만원의 전체 판매율은 {f1(pb1['cy_st'])}%로 25F 같은 주 {f1(pb1['ly_sw_st'])}%보다"],
    ["MLB 한국 퍼는 1개 스타일 신호(한국 36.7%)로만 보고 27F 한국에는 두지 않습니다.", f"MLB 한국 퍼는 1개 스타일 신호(한국 {f1(CY['3FFDB0366']['kor_st'])}%)라, 시장 추가 Fur 모델은 한국 시험 물량 상한 안에서만 둡니다."],
    ["MLB 중국 Outdoor 플리스(중국 9.0%)를 잇지 않는 판단과 같은 방향입니다.", f"MLB 중국 Outdoor 플리스(중국 {f1(CY['3AFDB0166']['chn_st'])}%)를 27F RAW에 두지 않은 구성과 맞습니다."],
    # 옛 구성안(스탠드넥 1개 빼고 중국 크롭 페이크 퍼 1개 추가·지역별 출시) → 새 판(RAW 7개 유지 + 시장 추가 3개 · 물량은 본발주 때)
    ["MLB도 Outdoor 기본 플리스 재킷 2개를 잇지 않습니다.", "27F RAW에도 Outdoor 기본 플리스 재킷은 없습니다."],
    ["27F RAW 울 혼방 스탠드넥(Oldmoney)은 울 제품과 직접 겨뤄야 해 빼는 쪽으로 판단합니다.", f"27F RAW 울 혼방 스탠드넥(Oldmoney)은 울 제품과 같은 자리라, 본발주에 넣을지 {CHK} 판매율로 정합니다(결정 2)."],
    ["27F 중국에 크롭 페이크 퍼 1개를 추가하는 근거입니다(인조 모피 약 1,000위안 안팎).", "27FW 시장 추가 Fur 모델 1개의 근거입니다(인조 모피 약 1,000위안 안팎)."],
    ["27F 중국에 Wellness 여성 5개를 모두 내는 근거입니다.", f"27F RAW Wellness 여성 {ls['Wellness']['ny_n']}개를 중국 본발주 우선 후보로 두는 근거입니다."],
    ["27F는 크롭 Sherpa(Wellness)와 크롭 페이크 퍼(Street, 중국)를 둡니다", "27FW는 27F RAW의 크롭 Sherpa(Wellness)를 두고, 페이크 퍼는 Street WOMEN'S 시장 추가 모델 1개로 시험합니다"],
    ["27F Wellness는 점퍼 5개 안에서 크롭·셔켓처럼 모양을 나눕니다.", "27F RAW Wellness 5개도 크롭·셔켓처럼 모양을 나눴습니다."],
    ["27F Wellness는 Sherpa·Jacquard fleece 같은 질감 원단 3개를 지킵니다.", "27F RAW Wellness의 Sherpa·Jacquard fleece 같은 질감 원단 모델을 유지합니다."],
    ["27F 중국 크롭 페이크 퍼·리버시블", f"27F RAW 리버시블 2개, 시장 추가 Fur 1개(TAG는 본발주 때 결정)"],
    ["27F Wellness 5개 기준 가격", f"27F RAW Wellness {ls['Wellness']['ny_n']}개 TAG 기준(본발주 때 결정)"],
    ["27F 해당 없음(Outdoor 0개)", "27F RAW 해당 없음(Outdoor 0개)"],
    ["두 지역 공통으로 이어 갈 모양은 여성 Crop이고, 페이크 퍼는 중국에서만 이어 갑니다.", "두 지역 모두 판매율이 높았던 모양은 여성 Crop이고, 페이크 퍼는 Street WOMEN'S 시장 추가 모델 1개로 시험합니다."],
    ["27F에는 Outdoor를 RAW처럼 0개로 두고 Wellness 여성 크롭 계열 5개를 지킵니다.", f"27FW에도 27F RAW처럼 Outdoor 모델을 두지 않고, Wellness 여성 플리스 {ls['Wellness']['ny_n']}개를 유지합니다."],
    ["한국 Street는 1개 스타일(한국 47.7%) 신호라 27F 한국에는 내지 않습니다", f"한국 {BORD} 없음 — 시장 추가 모델은 한국 시험 물량 상한 안에서만"],
    ["한국 UNISEX Short 26F 10.5% — 한국에는 내지 않습니다", f"한국 {BORD} 없음 — 본발주 때 결정"],
    ["판매 이력 없음 — 중국 26F 모델당 입고 가운데값만큼", f"중국 {BORD} 없음 — 본발주 때 결정"],
    ["26F Outdoor 2개를 27F에 잇지 않습니다(27F RAW와 같습니다)", "26F Outdoor 2개는 27F RAW에 없습니다"],
    ["26F Outdoor 2개를 27F에 잇지 않는다(27F RAW와 같습니다)", "26F Outdoor 2개는 27F RAW에 없습니다"],
    ["약한 Outdoor 2개를 잇지 않습니다", "판매율이 낮은 Outdoor 2개는 27F RAW에 없습니다"],
    ["한국 Outdoor 기본 플리스 재킷도 잇지 않습니다.", "한국 Outdoor 기본 플리스 재킷도 27F RAW에 없습니다."],
    ["MLB Outdoor 기본 플리스를 잇지 않는 이유", "MLB Outdoor 기본 플리스가 27F RAW에 없는 이유"],
    ["울 미드레이어가 플리스", "울 미드레이어 제품이 플리스"],
    ["중국 12.7%(1개 스타일) — 잇지 않습니다", "중국 12.7%(1개 스타일) — 27F RAW에 없습니다"],
    ["27F Outdoor 모델을 빼거나 더할 판매·시장 근거가 없기 때문에(26F Outdoor 판매율 10.9%, 플리스 점퍼 전체 22.2%), Outdoor 모델은 27F 선발주에 없어 27FW에도 두지 않습니다.",
     f"26F Outdoor 판매율이 {f1(ls['Outdoor']['cy_st'])}%로 플리스 점퍼 전체 {f1(st_now['ALL'])}%보다 크게 낮았기 때문에, 27F RAW처럼 27FW에도 Outdoor 모델을 두지 않습니다."],
    ["27F Outdoor 발주 모델은 없고, 27FW Outdoor 모델은 0개로 구성합니다.", "27F RAW에 Outdoor 모델이 없고, 27FW에도 두지 않습니다."],
    ["27F Street 발주 모델은 없고, 27FW Street 모델은, 시장 추가 모델", "27F RAW에 Street 모델은 없고, 27FW Street 모델은 시장 추가 모델"],
    # FW 공통 화면 문구 — 두 해 높았던 사양·확대 후보가 없는 품목
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 27FW에 유지합니다.", f"26F 판매율이 가장 낮았던 Outdoor가 27F RAW에서 빠졌기 때문에, 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", f"판매 근거로 고른 확대 후보는 없고, 본발주 우선 순서는 {CHK} 판매율로 정합니다."],
    ["사양의 모델 0개는 늘릴 후보로 두되, 27F 선발주가 없어 물량은 본발주 때 정합니다.", "사양이 없어 늘릴 후보는 없고, 물량은 27F 선발주가 없어 본발주 때 정합니다."],
    ["사양의 모델 0개는 늘릴 후보로 두되, 27F 선발주가 없어 27FW 물량은 본발주 때 정합니다.", "사양이 없어 늘릴 후보는 없고, 27FW 물량은 27F 선발주가 없어 본발주 때 정합니다."],
    ["판매율이 두 해 모두 높은 조합을 본발주 우선 후보로 두고 시장 빈칸을 채우기 때문에,", "시장에 많은데 MLB에 없던 구성을 채우기 때문에,"],
    [" Outdoor 0개에서 0개.", " Outdoor 0개 그대로."],
    ["Outdoor 0개에서 0개로, Oldmoney 2개에서 2개로 바꿉니다.", "Outdoor는 0개, Oldmoney는 2개 그대로 둡니다."],
    ["라벨 기준 4개 중 0개에서 판매율이 평균보다 높은 라벨의 모델 비중이 늘고, 2개에서는 판매율이 평균보다 낮은 라벨의 모델 비중이 늘어납니다.",
     "라벨 기준 4개 가운데 판매율이 평균보다 높은 라벨의 모델 비중이 늘어난 기준은 없고, 라이프스타일·성별 2개에서는 판매율이 평균보다 낮은 라벨의 모델 비중이 조금 늘어납니다."],
    ["시장 추가 모델은 3묶음(Wellness, Street(WOMEN'S), Street(UNISEX)) 모두 3개입니다.", f"시장 추가 모델은 {_LS3}로 모두 {add_n}개입니다."],
    ["시장에 많은데 MLB에 없던 구성은 3묶음(Wellness, Street(WOMEN'S), Street(UNISEX)), 모두 3개를 시험 물량으로 더합니다.", f"시장에 많은데 MLB에 없던 구성으로 {_LS3}를 시험 물량으로 더합니다."],
    ["시장 추가 모델 중 Sportive를 뺀 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", ""],
    ["컬러 비중은 MLB 27FW 컬러 수 기준 0.0%이고", f"컬러는 {BORD}가 없어 MLB {PLAN} 컬러 비중을 아직 셀 수 없고"],
    # DNA 공통 문구 중 여름(S/S) 말 — FW 플리스에 맞게(규칙 판정은 그대로)
    ["Rib 조직이나 Cool Touch 기능을 더합니다", "Rib 조직이나 보온 기능을 더합니다"],
    ["Single Jersey를 Jacquard·Rib 같은 조직감 소재로 바꿉니다", "원단을 Jacquard fleece 같은 조직감 소재로 바꿉니다"],
    # 명확성 금지 표현
    ["Outdoor는 두 지역 모두 약했고 UNISEX는 한국에서만 약했습니다", "Outdoor는 두 지역 모두 지역 평균보다 낮았고 UNISEX는 한국에서만 한국 평균보다 낮았습니다"],
    ["두 지역 모두 약한 것은 Outdoor(", "두 지역 모두 판매율이 지역 평균보다 낮은 것은 Outdoor("],
    ["UNISEX는 한국 10.5%로 약했지만", "UNISEX는 한국 10.5%로 한국 평균보다 낮았지만"],
    ["두 지역 모두 강한 것은", "두 지역 모두 판매율이 지역 평균보다 높은 것은"],
    ["Crop은 한국에서 더 강한 기장입니다", "Crop은 한국에서 판매율이 더 높은 기장입니다"],
    ["한국에서만 크게 강한 것은", "한국에서만 판매율이 크게 높은 것은"],
    ["두 지역 모두 약한 것은 라이프스타일 Outdoor입니다.", "두 지역 모두 판매율이 지역 평균보다 낮은 것은 라이프스타일 Outdoor입니다."],
    ["15~19만원대가 약했던 것은", "15~19만원대 판매율이 낮았던 것은"],
    ["같은 가격대 안의 Outdoor 기본 플리스 2개가 약했습니다.", "같은 가격대 안의 Outdoor 기본 플리스 2개의 판매율이 낮았습니다."],
    ["기본 플리스로 겨루지 않습니다", "이 가격대에는 기본 플리스 모델을 두지 않습니다"],
    ["약한 라벨 조합에 실었습니다", "판매율이 낮은 라벨 조합에 실었습니다"],
    ["Wellness도 25F만큼 강하지는 않습니다", "Wellness도 25F만큼 높지는 않습니다"],
]
# 시장 라벨 한 단어·여러 단어 값 Title Case(화면 글 자리만, 자료 키는 그대로)
for _w in ("teddy bear coat", "shearling coat", "hoodie", "fur", "fleece", "sherpa", "shearling"):
    _W = _w.title()
    fw_fix += [[f"<b>{_w}<\\/b>", f"<b>{_W}<\\/b>"], [f"<b>디자인 {_w}<\\/b>", f"<b>디자인 {_W}<\\/b>"], [f"<b>조직 {_w}<\\/b>", f"<b>조직 {_W}<\\/b>"],
               [f"<b>디자인 {_w}</b>", f"<b>디자인 {_W}</b>"], [f"<b>조직 {_w}</b>", f"<b>조직 {_W}</b>"],
               [f"인스타 {_w} ", f"인스타 {_W} "], [f"RED {_w} ", f"RED {_W} "], [f"경쟁사 {_w} ", f"경쟁사 {_W} "], [f"{_w} <strong>", f"{_W} <strong>"]]
fw_fix += [["Semi Over fur · 기본 기장 · teddy bear coat", "Semi Over Fur · 기본 기장 · Teddy Bear Coat"], ["fur · 기본 기장 · teddy bear coat", "Fur · 기본 기장 · Teddy Bear Coat"],
           ["조직 fur —", "조직 Fur —"], ["디자인 teddy bear coat —", "디자인 Teddy Bear Coat —"], ["경쟁사 fleece 72.6%·fur 9.3%·sherpa 7.0%", "경쟁사 Fleece 72.6%·Fur 9.3%·Sherpa 7.0%"],
           ["fleece 72.6%이고", "Fleece 72.6%이고"], ["Fur·teddy bear coat 비중", "Fur·Teddy Bear Coat 비중"]]
fw_fix += [[o.replace("플리스 점퍼", "FD"), v] for o, v in list(fw_fix) if "플리스 점퍼" in o]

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
cut_note = dict(text=f"제외 후보는 없습니다. {S27} RAW 모델 가운데 판매율이 낮은 조합에 걸린 모델이 없고, {BORD}도 없어 옮길 물량이 없습니다.", ev=CE("cut"))
for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *color_blocks, *col_rank, *p5]:
    add_lbl(b)
for x in p2:
    add_lbl(x, ("saw",))

out = dict(stem=STEM, title=f"FD {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="소재",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW에서 빠진 Fur(페이크 퍼)를 Street WOMEN'S 시장 추가 모델 1개로 넣을까?", options=["시험 물량 상한 안에서 넣습니다", "넣지 않습니다"],
                    recommend="시험 물량 상한 안에서 넣습니다", why=p5[0]["text"]),
               dict(question=f"{S27} RAW의 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개를 본발주에 넣을까?", options=["모두 넣습니다", f"{CHK} 판매율을 보고 넣을 수를 정합니다"],
                    recommend=f"{CHK} 판매율을 보고 넣을 수를 정합니다", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "claims", [(c["key"], c["grade"]) for c in claims], "adds", [(a["lifestyle"], a["n"]) for a in ADDS])

# ── 12/21 FW: 화면 '라벨 조합별 구성' 판(build_site v3_extra가 plan/FD.json을 읽음)을 새 판 구성에 맞춘다 ──
# 옛 점수 구성안(12/14, 스탠드넥 1개 제외·크롭 페이크 퍼 1개 추가)은 새 판(RAW 7개 모두 유지 + 시장 추가 3개)과 어긋난다. 원본은 history/plan_FD.json.bak_1221_FW_FD.
_pf = ROOT / "plan" / f"{STEM}.json"
_pb = ROOT / "history" / f"plan_{STEM}.json.bak_1221_FW_FD"
if False and _pb.exists():   # 12/22 FW 공통 단계 scripts/ne_fw_plan.py(ne_run_stem.sh)로 옮김 — 18개 품목 모두 같은 방법
    _pl = json.loads(_pb.read_text(encoding="utf-8"))
    _add = {}
    for a in ADDS:
        k = (a["lifestyle"].split("(")[0], a.get("fit_market") or "여유(세미오버+)")
        _add[k] = _add.get(k, 0) + a["n"]
    for c in _pl["cells"]:
        c["rec"] = c["now"] + _add.pop((c["lifestyle"], c["fit"]), 0)
    for (ls_, fit_), n in _add.items():
        _pl["cells"].append({k: None for k in _pl["cells"][0]} | dict(lifestyle=ls_, fit=fit_, now=0, rec=n, target=n, judged=False, n26=0, market=True))
    _pl["total"] = sum(c["rec"] for c in _pl["cells"])
    _pl["summary"] = dict(keep=_pl["raw_n"], out=0, new=add_n, mod=0)
    _pf.write_text(json.dumps(_pl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("plan cells", [(c["lifestyle"], c["fit"], c["now"], c["rec"]) for c in _pl["cells"]], "total", _pl["total"])
