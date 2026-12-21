"""12/21 새 판 PD(패딩 점퍼) FW 원고 — ne_write_DV.py·ne_write_DJ.py 와 같은 틀·출력 형식.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그것을 반영했는가 → 27FW 방향.
숫자는 review/new/PD_calc.json · 팩(new/r79/override/packs/PD.json) · research/ne/gap_PD.json 에서만 가져온다(손으로 적은 숫자 없음).

PD 사정(12/21 기준, 매주 바뀔 수 있음):
- 한국 전용 아이템. 26F 모델 2개(UNISEX Short 1·WOMEN'S Crop 1), 25F 모델 1개, 27F RAW 모델 6개(모두 Outdoor), 중국 판매는 26F·25F 모두 없다.
- 27F 선발주는 한 모델도 없다 → 27FW 물량은 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 26F 판매율은 25F 같은 주보다 낮다. 입고를 크게 늘려 판매량은 늘었지만 입고만큼 늘지 않았다.
- 모델이 적어 라벨 판정(모델 3개 이상)을 넘는 칸이 없다 → 27F RAW 6개 모두 '근거 없음', 모델별 판매율은 신호로만 쓴다.
- 시장 추가 계산은 Outdoor 숏 기장 2개를 냈지만, 27F RAW에 같은 라이프스타일·핏·기장 모델이 이미 4개라 넣지 않는다(gap adds_dropped).
문장 규칙: humanizer-kr · 합니다체 · 주어·목적어 · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]합니다' · 물량은 계산식 숫자만.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=PD python scripts/ne_write_PD.py  →  analysis/new/PD.json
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
STEM, ITEM = "PD", "PD"
IKO = "패딩 점퍼"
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
NYL = {s["part_cd"]: s for s in PK["internal"]["styles"]["ny_all"]}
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
nm27 = lambda code: f"{MM[code]['name']}({code})"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"


def SM(r, *ks):
    o = SUMM[r]
    for k in ks:
        o = o[k]
    return o


SE = lambda r, path, label: E(SM(r, *path.split(".")), f"{RN_[r if r != 'TTL' else 'ALL']} · {label}", f"pack.internal.summary.{r}.{path}")
st_now, st_sw, st_cl = SM("TTL", "cy", "st"), SM("TTL", "ly_same_week", "st"), SM("TTL", "ly_close", "st")
kst_now, kst_sw, kst_cl = SM("KOR", "cy", "st"), SM("KOR", "ly_same_week", "st"), SM("KOR", "ly_close", "st")
yoy, kyoy = SM("TTL", "sale_yoy_same_week_pct"), SM("KOR", "sale_yoy_same_week_pct")
stor, stor_ly = SM("TTL", "cy", "stor"), SM("TTL", "ly_same_week", "stor")
kstor, kstor_ly = SM("KOR", "cy", "stor"), SM("KOR", "ly_same_week", "stor")
stor_chg = (stor / stor_ly - 1) * 100
kstor_chg = (kstor / kstor_ly - 1) * 100
ordk = SM("KOR", "cy", "ord")
now_ev, sw_ev, cl_ev = SE("TTL", "cy.st", f"{S26A} 판매율(%)"), SE("TTL", "ly_same_week.st", f"{SW} 판매율(%)"), SE("TTL", "ly_close.st", f"{S25} 마감 판매율(%)")
know_ev, ksw_ev, kcl_ev = SE("KOR", "cy.st", f"{S26A} 판매율(%)"), SE("KOR", "ly_same_week.st", f"{SW} 판매율(%)"), SE("KOR", "ly_close.st", f"{S25} 마감 판매율(%)")
yoy_ev = dict(SE("TTL", "sale_yoy_same_week_pct", f"{SW} 대비 판매량 증감(%)"), abs=True)
kyoy_ev = dict(SE("KOR", "sale_yoy_same_week_pct", f"{SW} 대비 판매량 증감(%)"), abs=True)
stor_ev = dict(E(round(stor_chg, 1), f"전체 {S26} 입고 ÷ {SW} 입고 − 1(%)", "계산: summary.TTL.cy.stor ÷ ly_same_week.stor"), abs=True)
kstor_ev = dict(E(round(kstor_chg, 1), f"한국 {S26} 입고 ÷ {SW} 입고 − 1(%)", "계산: summary.KOR.cy.stor ÷ ly_same_week.stor"), abs=True)
stq_ev = [SE("TTL", "cy.stor", f"{S26} 입고(pcs)"), SE("TTL", "ly_same_week.stor", f"{SW} 입고(pcs)")]
ord_ev = SE("KOR", "cy.ord", f"{S26} 발주(pcs)")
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
od_ = AXR("lifestyle", "Outdoor")
gu, gw = AXR("gender", "UNISEX"), AXR("gender", "WOMEN'S")
fc, fso, fov = AXR("FIT_INFO1", "Comfortable"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Over")
lsh, lcr = AXR("LENGTH_NM", "Short"), AXR("LENGTH_NM", "Crop")
nhd, nst, ntba = AXR("NECK_TYPE", "Hood"), AXR("NECK_TYPE", "Stand Neck"), AXR("NECK_TYPE", "TBA")
lw, stw = AXR("PRDT_WEIGHT", "Light"), AXR("PRDT_WEIGHT", "Standard")
wrs, wpl = AXR("WEAVE", "Ripstop"), AXR("WEAVE", "Plain")
pb1, pb2, pbt = AXR("PRICE_BAND", "15~19만"), AXR("PRICE_BAND", "≥20만"), AXR("PRICE_BAND", "TBA")
gr_tba = AXR("GRAPHIC", "TBA")["ny_n"]
CODE_S = next(s["part_cd"] for s in CYL if (s.get("labels") or {}).get("LENGTH_NM") == "Short")   # 26F UNISEX Short
CODE_C = next(s["part_cd"] for s in CYL if (s.get("labels") or {}).get("LENGTH_NM") == "Crop")    # 26F WOMEN'S Crop
STY = lambda code, f, lb: E(CY[code][f], f"{code} · {lb}", f"pack.internal.styles.cy_all.{code}.{f}")
crop_light27 = [m for m in M if (NYL[m["code"]].get("labels") or {}).get("LENGTH_NM") == "Crop" and (NYL[m["code"]].get("labels") or {}).get("PRDT_WEIGHT") == "Light"]
std27 = [m for m in M if (NYL[m["code"]].get("labels") or {}).get("PRDT_WEIGHT") == "Standard"]
KS, KC = CY[CODE_S]['kor_st'], CY[CODE_C]['kor_st']   # PD는 한국 아이템 — 모델 비교는 한국 판매율(전체 판매율에는 동남아 입고가 섞임)
KS_EV, KC_EV = STY(CODE_S, 'kor_st', f'{S26} 한국 판매율(%)'), STY(CODE_C, 'kor_st', f'{S26} 한국 판매율(%)')
uni_short27 = [m for m in M if (NYL[m["code"]].get("labels") or {}).get("LENGTH_NM") == "Short"]

# ── 27F RAW 판정 ────────────────────────────────────────────────
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
pre_m = [m for m in M if m["pre"]]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total27"], mv["CHN"]["total27"]
CNT = {"n27": len(M), "cut": len(cut_m), "shift": cnt.get("지역 재배정", 0), "up": len(up_m), "hold": len(hold_m), "nob": len(nob_m),
       "change": len(PL["change"]), "none": cnt.get(f"{S27} 발주 없음", 0), "pre": len(pre_m), "nopre": len(M) - len(pre_m), "up_pre": 0, "hold_pre": 0, "tba": 0, "newls": 0}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} 발주 없는 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "up_pre": "", "hold_pre": "", "tba": "", "newls": "", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
n27e = [R("own.n27", f"{S27} RAW 모델 수")]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 패딩 점퍼(PD) 판매율은 전체 {f1(st_now)}%, 한국 {f1(kst_now)}%입니다. {SW} 판매율은 전체 {f1(st_sw)}%, 한국 {f1(kst_sw)}%였고, {S25} 마감 판매율은 전체 {f1(st_cl)}%, 한국 {f1(kst_cl)}%였습니다. "
                     f"{S26} 입고는 {SW}보다 {f1(abs(stor_chg))}% {moreless(stor_chg)}지만 판매량은 {f1(abs(yoy))}%만 {moreless(yoy)}어서, 판매율이 {SW}보다 낮습니다. "
                     f"PD는 한국 아이템이라 {S26}·{S25} 모두 중국 판매가 없습니다. {S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다.",
                ev=[now_ev, know_ev, sw_ev, ksw_ev, cl_ev, kcl_ev, stor_ev, yoy_ev, R("own.n26", f"{S26} PD 모델 수"), R("own.n25", f"{S25} PD 모델 수")] + n27e + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 해당 모델이 3개 이상이고 {S26} 지금 판매율이 같은 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 판단합니다. "
                      f"패딩 점퍼는 {S26} 모델이 2개뿐이라 이 기준을 넘은 라벨 칸이 없습니다. 그래서 라벨마다 {S26} 모델 1개씩의 판매율을 {SW} 판매율과 나란히 놓고 신호로만 봤습니다. "
                      f"{S27} RAW 모델은 모두 {BORD}가 없어 물량은 정하지 않았습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"성별·기장 · {SW} 대비", text=f"{S26} UNISEX Short 모델 {nm26(CODE_S)}의 {S26A} 한국 판매율은 {f1(KS)}%로 한국 평균 {f1(kst_now)}%보다 낮았고, "
                                         f"WOMEN'S Crop 모델 {nm26(CODE_C)}은 {f1(KC)}%로 한국 평균보다 높았습니다. {S25}에는 UNISEX Short 모델 1개만 있었고, {SW} 판매율이 {f1(lsh['ly_sw_st'])}%였습니다. "
                                         f"입고는 UNISEX Short 모델이 {n0(CY[CODE_S]['stor'])}pcs로 WOMEN'S Crop 모델 {n0(CY[CODE_C]['stor'])}pcs보다 많았습니다. "
                                         f"{S27} RAW는 Short 모델 {lsh['ny_n']}개, Crop 모델 {lcr['ny_n']}개로, 판매율이 낮았던 Short 쪽 모델이 더 많습니다. 모델이 하나씩이라 신호로만 봅니다.",
         ev=AXE("LENGTH_NM", "Short", "cy_st", "ly_sw_st", "ny_n") + AXE("LENGTH_NM", "Crop", "cy_st", "ny_n") + [know_ev, KS_EV, KC_EV, STY(CODE_S, "stor", f"{S26} 입고(pcs)"), STY(CODE_C, "stor", f"{S26} 입고(pcs)"), R("own.n25", f"{S25} PD 모델 수")]),
    dict(tag="핏", text=f"{S26} 모델 {fc['cy_n']}개는 모두 Comfortable 핏이었고 판매율은 {f1(fc['cy_st'])}%입니다. {S25} 모델은 Over 핏이었고 {SW} 판매율이 {f1(fov['ly_sw_st'])}%였습니다. "
                        f"{S26}에 핏을 Over에서 Comfortable로 바꾸고 입고를 늘린 뒤 같은 주 판매율이 낮아졌지만, 두 변화가 겹쳐 핏 때문인지는 가를 수 없습니다. "
                        f"{S27} RAW는 Comfortable {fc['ny_n']}개, Semi Over {fso['ny_n']}개입니다.",
         ev=AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "ly_sw_st") + AXE("FIT_INFO1", "Semi Over", "ny_n")),
    dict(tag="넥 · 무게감 · 조직", text=f"{S26} 모델 {nhd['cy_n']}개는 모두 Hood 넥, Light 무게감이었습니다. {S27} RAW는 Hood {nhd['ny_n']}개, Stand Neck {nst['ny_n']}개, 넥 칸이 TBA인 모델 {ntba['ny_n']}개이고, "
                                    f"무게감은 Light {lw['ny_n']}개, Standard {stw['ny_n']}개입니다. Stand Neck과 Standard는 {S26}·{S25}에 판매가 없던 사양입니다. "
                                    f"조직은 {S26} Ripstop 모델이 {f1(wrs['cy_st'])}%, Plain 모델이 {f1(wpl['cy_st'])}%였고, {S27} RAW는 {wrs['ny_n']}개 모두 Ripstop입니다.",
         ev=AXE("NECK_TYPE", "Hood", "cy_n", "ny_n") + AXE("NECK_TYPE", "Stand Neck", "ny_n") + AXE("NECK_TYPE", "TBA", "ny_n") + AXE("PRDT_WEIGHT", "Light", "ny_n") + AXE("PRDT_WEIGHT", "Standard", "ny_n")
            + AXE("WEAVE", "Ripstop", "cy_st", "ny_n") + AXE("WEAVE", "Plain", "cy_st")),
    dict(tag="가격대", text=f"{S26} 가격대는 20만 원 이상 모델 {pb2['cy_n']}개가 {f1(pb2['cy_st'])}%, 15~19만 원 모델 {pb1['cy_n']}개가 {f1(pb1['cy_st'])}%였습니다. "
                           f"{S25} 모델은 15~19만 원이었고 {SW} 판매율이 {f1(pb1['ly_sw_st'])}%였습니다. {S27} RAW는 가격대 칸이 {pbt['ny_n']}개 모두 비어 있습니다.",
         ev=AXE("PRICE_BAND", "≥20만", "cy_n", "cy_st") + AXE("PRICE_BAND", "15~19만", "cy_n", "cy_st", "ly_sw_st") + AXE("PRICE_BAND", "TBA", "ny_n")
            + [E(15, "가격대 하한(만 원)", "라벨값 이름"), E(19, "가격대 상한(만 원)", "라벨값 이름"), E(20, "가격대(만 원)", "라벨값 이름")]),
]
combos, effects = [], []
cells_note = dict(text=f"{S26} 모델이 {O['n26']}개라 라벨 조합 판정은 하지 않았습니다. 라이프스타일은 {S26}·{S27} 모두 Outdoor 하나입니다.",
                  ev=[R("own.n26", f"{S26} PD 모델 수")])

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
QL, PJ = "Quilted Liner Jacket", "puffer jacket"

p2 = []
if TK:
    p2.append(dict(src="티몰", title="티몰 패딩 점퍼는 경량·레이어드 상품의 상품당 판매량이 평균보다 많았지만, MLB는 중국에서 패딩 점퍼를 팔지 않습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 패딩 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 퍼퍼(面包·蓬蓬) {tk('퍼퍼')['per_vs_all']}, 레이어드·내피(内胆·内搭·叠穿) {tk('레이어드')['per_vs_all']}, 경량·排骨(轻薄·排骨) {tk('경량')['per_vs_all']}, "
             f"스탠드 넥(立领) {tk('스탠드')['per_vs_all']}이었고, 후드(连帽) {tk('후드')['per_vs_all']}, 아웃도어(户外) {tk('아웃도어')['per_vs_all']}, 여유 핏(宽松) {tk('여유')['per_vs_all']}이었습니다. "
             f"상품 수로는 발수·방풍 상품이 {f1(tk('발수')['n_pct'])}%, 여유 핏 상품이 {f1(tk('여유')['n_pct'])}%, 후드 상품이 {f1(tk('후드')['n_pct'])}%였습니다.",
         compare=f"MLB 패딩 점퍼는 {S26}·{S25} 모두 중국 판매가 없어, 티몰 결과를 MLB 판매와 직접 비교하지 않습니다. 경량 상품의 상품당 판매량이 평균보다 많은 점은 MLB {S27} RAW가 대부분 Light인 구성과 같은 방향입니다.",
         use=f"{PLAN} 중국 출시는 이 페이지에서 정하지 않고, 티몰 결과는 경량 사양의 참고로만 씁니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("퍼퍼", "레이어드", "경량", "스탠드", "후드", "아웃도어", "여유")] +
            [TE(k, "n_pct", "상품 수 비중(%)") for k in ("발수", "여유", "후드")],
         imgs=[x for k in ("경량", "레이어드") for x in tk(k)["top"][:2]], verdict={"레귤러": "같음"}))
p2 += [
    dict(src="무신사", title="무신사 패딩 랭킹은 puffer jacket이 가장 많았고, 퀼팅 라이너형 상품은 적었습니다",
         saw=f"무신사 패딩 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})에서 {PJ}가 {f1(D_[PJ]['pct'])}%, puffer coat가 {f1(D_['puffer coat']['pct'])}%, {QL}이 {f1(D_[QL]['pct'])}%였습니다. "
             f"가격 가운데값은 {PJ} {n0(D_[PJ]['price_med'])}원, {QL} {n0(D_[QL]['price_med'])}원입니다. 무신사 분류로는 경량 패딩·패딩 베스트가 {f1(mu['category']['경량 패딩/패딩 베스트'])}%, 숏패딩·헤비 아우터가 {f1(mu['category']['숏패딩/헤비 아우터'])}%였습니다.",
         compare=f"MLB {S27} RAW 6개 중 {QL}로 본 퀼팅 모델은 {f1(GA['design'][QL]['mlb28'])}%로 무신사 비중보다 큽니다. MLB {S26} TAG({n0(CY[CODE_C]['tag_price'])}원·{n0(CY[CODE_S]['tag_price'])}원)는 무신사 {PJ} 가격 가운데값과 비슷합니다.",
         use=f"{PLAN} 한국 가격은 {S26}과 같은 대로 두고, 퀼팅 모델 수는 늘리지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R(f"market.musinsa.design.{PJ}.pct", f"{PJ} 비중(%)"), R("market.musinsa.design.puffer coat.pct", "puffer coat 비중(%)"), R(f"market.musinsa.design.{QL}.pct", f"{QL} 비중(%)"),
             R(f"market.musinsa.design.{PJ}.price_med", f"{PJ} 가격 가운데값(원)"), R(f"market.musinsa.design.{QL}.price_med", f"{QL} 가격 가운데값(원)"),
             R("market.musinsa.category.경량 패딩/패딩 베스트", "경량 패딩·패딩 베스트 분류 비중(%)"), R("market.musinsa.category.숏패딩/헤비 아우터", "숏패딩·헤비 아우터 분류 비중(%)"),
             G28("design", QL, f"MLB {PLAN} {QL} 비중(%)"), STY(CODE_C, "tag_price", "TAG(원)"), STY(CODE_S, "tag_price", "TAG(원)")],
         verdict={"퀼팅": "다름"}),
    dict(src="무신사 후기", title="무신사 패딩 후기는 핏·사이즈 이야기가 절반이었고, 두께와 색상이 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%였습니다. "
             "높은 평점 후기에는 '가벼운데 두께가 적당하다', '후드 핏이 자연스럽다'는 내용이 있었고, 낮은 평점 후기에는 '경량은 생각보다 크다'는 사이즈 이야기가 있었습니다.",
         compare=f"가볍고 적당히 따뜻한 패딩을 칭찬하는 후기는 MLB {S27} RAW가 대부분 Light인 구성과 같은 방향입니다. 사이즈 후기가 많아 Comfortable 핏의 실제 품을 품평에서 확인해야 합니다.",
         use=f"{PLAN} 품평에서 Comfortable 모델의 품과 Crop 모델의 기장을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "두께·계절감", "색상", "기장")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 패딩은 레귤러 핏과 여유 핏이 반씩이었고, 기장은 대부분 숏이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 패딩 상품 {n0(br['n'])}개에서 핏은 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len', '숏(엉덩이)', '경쟁사'))}%, 크롭 {f1(GM('len', '크롭(허리선)', '경쟁사'))}%였고, 디자인은 {PJ} {f1(GM('design', PJ, '경쟁사'))}%, {QL} {f1(GM('design', QL, '경쟁사'))}%였습니다. "
             f"상품명 키워드는 헤비가 {f1(bk('헤비')['pct'])}%, 후드가 {f1(bk('후드')['pct'])}%, 퀼팅이 {f1(bk('퀼팅')['pct'])}%, 경량이 {f1(bk('경량')['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 레귤러 핏이 {f1(GA['fit']['레귤러']['mlb28'])}%, 숏 기장이 {f1(GA['len']['숏(엉덩이)']['mlb28'])}%로 경쟁사와 같은 쪽입니다. 크롭 기장은 MLB가 {f1(GA['len']['크롭(허리선)']['mlb28'])}%로 경쟁사보다 많습니다.",
         use=f"{PLAN} 기본 구성의 핏·기장은 {S27} RAW 그대로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"),
             GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), GE("design", PJ, "경쟁사", f"경쟁사 {PJ} 비중(%)"), GE("design", QL, "경쟁사", f"경쟁사 {QL} 비중(%)"),
             BKE("헤비", "헤비"), BKE("후드", "후드"), BKE("퀼팅", "퀼팅"), BKE("경량", "경량"),
             G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("len", "숏(엉덩이)", f"MLB {PLAN} 숏 기장 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 기장 비중(%)")],
         verdict={"레귤러": "같음", "숏": "같음", "퀼팅": "다름"}),
    dict(src="인스타", title=f"인스타 착장 게시물의 패딩은 모두 {QL}이었고, 여유 핏이 대부분이었습니다",
         saw=f"인스타 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건은 모두 {QL}이었습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 레귤러는 {f1(ig['fit']['dist']['레귤러'])}%였고, 기장 라벨 게시물 {ig['len']['labeled_posts']}건에서 숏 기장은 {f1(ig['len']['dist']['숏(엉덩이)'])}%였습니다.",
         compare=f"인스타 게시물은 여유 핏이 대부분이라 MLB {S27} RAW의 Comfortable 구성과 다릅니다. 게시물이 {ig['season_posts']}건뿐이라 신호로만 봅니다.",
         use=f"{PLAN} 품평에서 Semi Over 모델 {fso['ny_n']}개(여성 스탠넥 에어쉘 크롭 패딩)의 반응을 따로 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.숏(엉덩이)", "숏 기장 비중(%)")],
         verdict={"레귤러": "다름", "숏": "같음", "퀼팅": "같음"}),
    dict(src="RED", title=f"RED 착장 게시물은 {rd['posts']}건뿐이고, 모두 {QL}이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})은 모두 {QL}이었고, "
             f"핏은 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 미드 {f1(rd['len']['dist']['미드(허벅지)'])}%였습니다. "
             f"컬러는 pink {f1(rd['color']['dist']['pink'])}%가 가장 많았습니다.",
         compare=f"RED 게시물은 {rd['posts']}건뿐이고 MLB는 중국에서 패딩 점퍼를 팔지 않아, 디자인 방향의 참고로만 봅니다.",
         use=f"{PLAN} 구성에는 반영하지 않습니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.len.dist.미드(허벅지)", "RED 미드 기장 비중(%)"),
             R("market.red.season.color.dist.pink", "RED pink 비중(%)")],
         verdict={"퀼팅": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="숏", claim="패딩 점퍼는 숏 기장이 주력이다", own=f"{S26} Short 모델 1개 한국 {f1(KS)}%로 Crop 모델 {f1(KC)}%보다 낮음(신호)", action=f"{S27} RAW의 Short {lsh['ny_n']}개를 모두 본발주에 넣을지 {CHK} 판매율로 정함"),
    dict(key="레귤러", claim="레귤러(Comfortable) 핏이 시장의 절반이다", own=f"{S26} 모델 {fc['cy_n']}개 모두 Comfortable, {f1(fc['cy_st'])}%", action=f"{S27} RAW의 Comfortable {fc['ny_n']}개 구성 유지"),
    dict(key="퀼팅", claim=f"퀼팅 라이너형({QL}) 패딩이 착장 게시물에 많다", own=f"{S26}에 퀼팅 모델 없음", action=f"{S27} RAW의 퀼팅 모델 {sum(1 for c in NYL if re.search('퀼팅', NYL[c].get('prdt_nm', '')))}개 유지, 더 늘리지 않음"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했고, {CNT['nob']}개 모두 근거 없음입니다. {S26} 모델이 {O['n26']}개뿐이라 판정에 쓸 수 있는 라벨 칸이 없기 때문입니다. "
                     f"제외 후보는 {CNT['cut']}개라 {S27} RAW {CNT['n27']}개를 모두 유지합니다.",
                ev=CE("n27", "nob", "cut") + [R("own.n26", f"{S26} PD 모델 수")])
p4_qty = dict(text=f"{BORD}는 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 아직 없습니다. 참고로 {S26} 한국 발주는 {n0(ordk)}pcs였습니다. "
                   f"{BORD}가 없어 {PLAN} 물량은 이 페이지에서 정하지 않고 {CHK} 판매율을 보고 본발주 때 정합니다.",
              ev=qty_ev + [ord_ev])
rec_groups = []
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 판매 근거로 고른 확대 후보는 없고, "
                      f"{S26}에 판매율이 평균보다 높았던 WOMEN'S Crop 사양의 Light 모델 {len(crop_light27)}개를 본발주 우선 후보로 봅니다.",
                 ev=CE("judged", "cut", "rec") + [E(len(crop_light27), f"{S27} RAW WOMEN'S Crop Light 모델 수", "pack.internal.styles.ny_all labels")])

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FR = lambda fam, field, label: R(f"color.region.KOR.fam.{fam}.{field}", f"한국 · {fam} · {label}")
FV = lambda fam, field: CO["region"]["KOR"]["fam"][fam][field]
MKC = CO["market"]
color_blocks = [
    dict(tag=f"grey · white · black · {S26}", text=f"한국 컬러 단위(스타일 × 컬러) {S26} 판매율은 grey {f1(FV('grey', 'st'))}%, white {f1(FV('white', 'st'))}%, black {f1(FV('black', 'st'))}%이고, 한국 평균은 {f1(CO['region']['KOR']['avg'])}%입니다. "
                                                 f"판매 비중은 grey {f1(FV('grey', 'sale_pct'))}%, black {f1(FV('black', 'sale_pct'))}%, white {f1(FV('white', 'sale_pct'))}%로 세 컬러가 대부분입니다. "
                                                 f"grey는 {S25} 판매율도 {f1(FV('grey', 'ly_st'))}%로 높았지만, 컬러 단위가 하나라 신호로만 봅니다.",
         ev=[FR(k, "st", f"{S26} 판매율") for k in ("grey", "white", "black")] + [R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율")] + [FR(k, "sale_pct", f"{S26} 판매 비중(%)") for k in ("grey", "black", "white")] + [FR("grey", "ly_st", f"{S25} 판매율")]),
    dict(tag="brown·green·orange · 신호", text=f"brown {f1(FV('brown', 'st'))}%, orange {f1(FV('orange', 'st'))}%, green {f1(FV('green', 'st'))}%는 한국 평균보다 크게 낮았지만, 각각 컬러 단위가 하나라 신호로만 봅니다.",
         ev=[FR(k, "st", f"{S26} 판매율") for k in ("brown", "orange", "green")]),
    dict(tag="시장 컬러", text=f"무신사 패딩은 black {f1(MKC['musinsa']['dist']['black'])}%, grey {f1(MKC['musinsa']['dist']['grey'])}%, white {f1(MKC['musinsa']['dist']['white'])}% 순이었고, "
                              f"경쟁사 Outdoor 패딩은 black {f1(MKC['competitors']['by_lifestyle']['Outdoor']['dist']['black'])}%, grey {f1(MKC['competitors']['by_lifestyle']['Outdoor']['dist']['grey'])}% 순이었습니다. "
                              f"{BORD}가 없어 {S27} 컬러 비중은 아직 비교할 수 없습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "grey", "white")] +
            [E(MKC["competitors"]["by_lifestyle"]["Outdoor"]["dist"][k], f"경쟁사 Outdoor {k} 비중(%)", f"calc.color.market.competitors.by_lifestyle.Outdoor.dist.{k}") for k in ("black", "grey")]),
]
top_color = dict(text=f"grey 컬러 단위의 {S26} 한국 판매율이 {f1(FV('grey', 'st'))}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 높고 무신사 패딩에서도 black 다음으로 grey가 많기 때문에, "
                      f"{PLAN} 본발주 컬러는 black·grey·white를 중심에 두고 {CHK} 판매율로 비중을 정합니다.",
                 ev=[FR("grey", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율")])
col_rank = []

# ── 시장 추가 ─────────────────────────────────────────────────
ADDS = G["adds"]
DROP = G.get("adds_dropped") or []
add_n = sum(a["n"] for a in ADDS)
DEV = (lambda path, label: E(eval("DROP[0]" + "".join(f"[{p if p.isdigit() else json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds_dropped.0.{path}")) if DROP else None
drop_txt, drop_ev = "", []
if DROP:
    d0 = DROP[0]
    gp = d0["gaps"][0]
    drop_txt = (f"시장 비교 계산은 경쟁사 Outdoor 패딩의 숏 기장 비중 {f1(gp['mkt'])}%와 MLB {PLAN} 기본 구성의 {f1(gp['mlb28'])}% 차이로 Outdoor 숏 기장 Comfortable 모델 {d0['n']}개를 냈습니다. "
                f"그러나 {S27} RAW에 같은 Outdoor·Comfortable·Short 모델이 이미 {len(d0['same_raw'])}개 있고, {S26} Short 모델의 판매율이 Crop 모델보다 낮아 시장 추가 모델로 넣지 않습니다.")
    drop_ev = [DEV("gaps.0.mkt", "경쟁사 Outdoor 숏 기장 비중(%)"), DEV("gaps.0.mlb28", f"MLB {PLAN} 숏 기장 비중(%)"), DEV("n", "시장 계산 모델 수"),
               E(len(d0["same_raw"]), f"같은 사양의 {S27} RAW 모델 수", "gap.adds_dropped.0.same_raw")]

# ── 맨 위 결론 · PART 5 ─────────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 패딩 점퍼 판매율은 {f1(st_now)}%로 {SW} {f1(st_sw)}%보다 낮고, 입고를 {f1(abs(stor_chg))}% 늘렸지만 판매량은 {f1(abs(yoy))}%만 늘었기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 유지하되 본발주 물량은 {CHK} 판매율로 정합니다.",
         ev=[now_ev, sw_ev, stor_ev, yoy_ev] + CE("rec")),
    dict(text=f"{S26} WOMEN'S Crop 모델의 한국 판매율이 {f1(KC)}%로 UNISEX Short 모델 {f1(KS)}%보다 높았기 때문에, {S27} RAW의 Crop Light 모델 {len(crop_light27)}개를 본발주 우선 후보로 두고, "
              f"Short 모델 {lsh['ny_n']}개는 {CHK} 판매율을 보고 본발주에 넣을 수를 정합니다.",
         ev=[KC_EV, KS_EV] + AXE("LENGTH_NM", "Short", "ny_n") + [E(len(crop_light27), f"{S27} RAW WOMEN'S Crop Light 모델 수", "pack.internal.styles.ny_all labels")]),
    top_color,
    dict(text=f"{S27} RAW에 시장에 많은 Outdoor 숏 기장 Comfortable 모델이 이미 {len(DROP[0]['same_raw']) if DROP else 0}개 있기 때문에, {PLAN}에는 시장 추가 모델을 더하지 않습니다.",
         ev=drop_ev[3:] if DROP else []),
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
    dict(text=f"{S27} RAW의 Short 모델은 {lsh['ny_n']}개인데, {S26} Short 모델 {nm26(CODE_S)}의 한국 판매율은 {f1(KS)}%로 한국 평균 {f1(kst_now)}%보다 낮았고 입고는 {n0(CY[CODE_S]['stor'])}pcs로 가장 많았습니다. "
              f"{CHK} 판매율에서도 Short 모델 판매율이 평균보다 낮으면, Short 모델 {lsh['ny_n']}개 중 본발주에 넣을 수를 줄입니다.",
         ev=AXE("LENGTH_NM", "Short", "ny_n") + [KS_EV, know_ev, STY(CODE_S, "stor", f"{S26} 입고(pcs)")]),
    dict(text=drop_txt or "시장 추가 모델은 없습니다.", ev=drop_ev),
    dict(text=f"{S27} RAW의 Standard 모델 {nm27(std27[0]['code']) if std27 else ''}은 Stand Neck·Semi Over 사양으로, {S26}·{S25}에 같은 사양의 판매가 없어 근거 없음입니다. 모델은 유지하되, 본발주에 넣을지는 {CHK} 판매율로 정합니다.",
         ev=AXE("PRDT_WEIGHT", "Standard", "ny_n")),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 모두 {BORD}가 없고, 그래픽 칸은 {gr_tba}개, 가격대 칸은 {pbt['ny_n']}개가 TBA입니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 선발주가 들어오거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + [AX("GRAPHIC", "TBA", "ny_n", f"{S27} RAW 모델 수")] + AXE("PRICE_BAND", "TBA", "ny_n") + ([E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/{ITEM}_weekly.json D") for k in ("a", "b", "add", "del")] if WD else [])),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다.",
         f"{SW} 비교: 성별·기장·핏·넥·조직·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다.",
         f"{S27} 모델 판정: 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보, 걸린 칸이 없으면 근거 없음입니다.",
         f"시장 추가: 시장 계산이 낸 칸과 같은 라이프스타일·핏·기장의 {S27} RAW 모델이 3개 이상이면 'MLB에 없던 구성'이 아니라 더하지 않습니다.",
         f"{PLAN} 물량: {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다.",
        f"{S27} RAW 모델은 모두 {BORD}가 없습니다. 본발주 물량은 아직 없습니다.",
        f"{S26} 모델이 {O['n26']}개, {S25} 모델이 {O['n25']}개뿐이라 라벨 판정을 넘는 칸이 없습니다. 모델별 판매율은 신호로만 썼습니다.",
        "PD는 중국 판매가 없어 중국 판정·중국 VOC가 없습니다. 티몰·RED는 시장 참고로만 썼습니다.",
        f"{S27} RAW의 그래픽 칸은 {gr_tba}개, 가격대 칸은 {pbt['ny_n']}개 모델이 TBA입니다.",
        f"인스타는 {ig['season_posts']}건, RED는 {rd['posts']}건뿐이라 신호로만 썼습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다."]

head_lines = [
    f"{S26A} 패딩 점퍼 판매율이 {f1(st_now)}%로 {SW} {f1(st_sw)}%보다 낮고 입고 증가({f1(abs(stor_chg))}%)만큼 판매량이 늘지 않았기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 유지하고 본발주 물량은 {CHK} 판매율로 정합니다.",
    f"· 물량 — {BORD}가 없어 본발주 물량은 {CHK} 판매율로 정합니다.",
    f"· 사양 — {S26} WOMEN'S Crop 한국 판매율이 {f1(KC)}%로 UNISEX Short {f1(KS)}%보다 높아, Crop Light 모델을 본발주 우선 후보로 둡니다.",
    f"· 점검 — {S27} RAW의 Short 모델 {lsh['ny_n']}개는 본발주 전에 다시 봅니다.",
    f"· 시장 — 시장에 많은 Outdoor 숏 기장 Comfortable 모델이 {S27} RAW에 이미 있어, 시장 추가 모델은 더하지 않습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[now_ev, sw_ev, stor_ev] + CE("rec") + [KC_EV, KS_EV] + AXE("LENGTH_NM", "Short", "ny_n"))

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 ──
insight_so = {
    "I1": dict(text=f"{PLAN} 물량은 {BORD}가 없어 이 페이지에서 정하지 않습니다. 출시 시점과 본발주 물량은 {CHK} 한국 판매율이 {S25} 한국 마감 {f1(kst_cl)}%에 닿는지 보고 정합니다.",
               ev=[kcl_ev]),
    "I2": dict(text=f"{S27} RAW의 Short Light 모델 {len([m for m in uni_short27 if (NYL[m['code']].get('labels') or {}).get('PRDT_WEIGHT') == 'Light'])}개는 모두 유지합니다. "
                    f"{S26} UNISEX Short 모델(3APDB0166)의 한국 판매율이 {f1(KS)}%로 한국 평균 {f1(kst_now)}%보다 낮았기 때문에, 본발주에 넣을 수는 {CHK} 판매율로 정합니다.",
               ev=AXE("LENGTH_NM", "Short", "ny_n") + [KS_EV, know_ev]),
    "I3": dict(text=f"{S27} RAW의 WOMEN'S Crop 모델 {lcr['ny_n']}개를 유지하고, 그중 Light 모델 여성 에어쉘 후드 크롭 경량 패딩(3FPDO1076)을 본발주 우선 후보로 둡니다.",
               ev=AXE("LENGTH_NM", "Crop", "ny_n")),
    "I4": dict(text=f"{S27} RAW 가격대 칸이 {pbt['ny_n']}개 모두 비어 있어 TAG는 이 페이지에서 정하지 않습니다. 모델 수는 {S27} RAW {CNT['n27']}개를 유지하고, 본발주 물량은 {CHK} 판매율로 정합니다.",
               ev=AXE("PRICE_BAND", "TBA", "ny_n") + CE("n27")),
    "I5": dict(text=f"Standard·Semi Over 모델 여성 스탠넥 에어쉘 크롭 패딩(3FPDO1176)은 {S26}에 같은 사양의 판매가 없어 근거 없음으로 판정했습니다. 모델은 유지하되, 본발주에 넣을지는 {CHK} 판매율로 정합니다.",
               ev=[]),
    "I6": dict(text=f"중국은 {S26}·{S25} 판매가 없어 이 페이지에서 중국 모델과 물량을 정하지 않습니다. 중국 출시는 중국 지사 수주로 정합니다.",
               ev=[]),
}
_NOPRE = not (TOTK or TOTC)
fw_fix = [
    ["MLB는 그 사양의 모델을 27FW에 유지합니다", "그 사양의 모델을 27FW에 유지합니다"],
    ["MLB는 그 구성의 모델을 27FW에 더합니다", "그 구성의 모델을 27FW에 더합니다"],
    ["MLB는 이 모델들의 사양을 바꿉니다", "이 모델들의 사양을 바꿉니다"],
    ["MLB는 유지하는 27F 모델 중", "유지하는 27F 모델 중"],
    ["MLB는 시장 추가 모델 중", "시장 추가 모델 중"],
    ["모델 수를 27F 선발주 ", "모델 수를 27F RAW "],
    ["모델 수는 27F 선발주 대비", "모델 수는 27F RAW 대비"],
    ["MLB 27F 발주", f"MLB {S27} RAW"],
    *[[f"<b>{w}</b>", f"<b>{w.title()}</b>"] for w in ("corduroy", "sherpa", "fur", "fleece", "denim")],
    *[[f"<b>{w}<\\/b>", f"<b>{w.title()}<\\/b>"] for w in ("corduroy", "sherpa", "fur", "fleece", "denim")],
]
RW = PK["internal"]["recent_weeks"]["axes"]
_wk = next(r for x in RW if x["key"] == "lifestyle" for r in x["rows"])["KOR"]
_wc = next(r for x in RW if x["key"] == "gender" for r in x["rows"] if r["value"] == "WOMEN'S")["KOR"]
fw_fix += [
    # 옛 원고의 주간 숫자 오류(팩 recent_weeks와 다름) — 1주 전·2주 전·WOMEN'S 비중
    [f"1주 전 {_wk['wk']}pcs·2주 전 {_wk['wk2']}pcs", f"1주 전 {_wk['wk1']}pcs·2주 전 {_wk['wk2']}pcs"],
    [f"26F는 1주 전 한 주만 {_wk['wk2']}pcs로", f"26F는 2주 전 한 주만 {_wk['wk2']}pcs로"],
    [f"1주 전 {_wk['wk2']}pcs는", f"2주 전 {_wk['wk2']}pcs는"],
    [f"WOMEN'S Crop 비중은 {_wc['share_now']}%로 2주 전 39.8%보다 줄었습니다", f"WOMEN'S Crop 비중은 {_wc['share_now']}%로 2주 전 {_wc['share_2wk_ago']}%보다 늘었습니다"],
    ["이번 주 151pcs로 줄었고, 25F 같은 주보다 3.8% 적습니다.", "이번 주 151pcs로 줄었지만, 25F 같은 주 125pcs보다는 20.8% 많습니다."],
    ["26F 이번 주 한국 판매도 25F 같은 주와 비슷했습니다.", "26F 이번 주 한국 판매는 1주 전보다 줄었습니다."],
    ["새로 넣은 WOMEN'S Crop은 41.1%로", f"새로 넣은 WOMEN'S Crop은 {f1(KC)}%로"],
    ["커브패딩(3FPDB0166)이 한국 41.1%로", f"커브패딩(3FPDB0166)이 한국 {f1(KC)}%로"],
    ["25F는 12/21까지 한국 마감 판매의", "25F는 12/20 같은 주까지 한국 마감 판매의"],
    ["이번 주에 25F 같은 주 수준으로 돌아와", "이번 주에 151pcs로 줄어"],
    ["UNISEX Short 34.1%(0.95배)", "UNISEX Short 34.1%(한국 평균의 0.95배)"],
    # 명확성 금지 표현
    ["와 같은 방향의 기장이었습니다", "에 맞는 기장이었습니다"],
    ["이 아이템에서는 가격·컬러·원단이 같은 방향으로 WOMEN'S Crop 쪽을 가리켰습니다", "이 아이템에서는 가격·컬러·원단 모두 WOMEN'S Crop 쪽의 판매율이 높았습니다"],
    ["'블랙 축소'는 판매와 같은 방향이고", "'블랙 축소'는 판매 결과와 일치하고"],
    ["(한국 평균 36.3%의 1.09배)로 강했고, 3APDB0166은 34.1%로 약했습니다", "(한국 평균 36.3%의 1.09배)로 한국 평균보다 높았고, 3APDB0166은 34.1%로 한국 평균보다 낮았습니다"],
    ["(한국 평균 36.3%의 1.09배)로 강했고, 커브 에어쉘 경량 후드 패딩(3APDB0166)은 34.1%로 약했습니다", "(한국 평균 36.3%의 1.09배)로 한국 평균보다 높았고, 커브 에어쉘 경량 후드 패딩(3APDB0166)은 34.1%로 한국 평균보다 낮았습니다"],
    ["한국에서 약한 라벨값은", "한국에서 판매율이 한국 평균보다 낮은 라벨값은"],
    ["한국에서 약한 것은", "한국에서 판매율이 한국 평균보다 낮은 것은"],
    ["SPA·온라인 브랜드 자리 — MLB는 겨루지 않습니다", "SPA·온라인 브랜드 가격대 — 이 가격대에는 모델을 두지 않습니다"],
    # 옛 구성안(2개로 줄임·물량 0.89배·Standard 28F·겉감 변경 등) → 새 판(RAW 6개 유지·본발주 때 결정)
    ["27F 한국은 2개 모델을 내고 Outdoor × Comfortable 라벨 조합 물량을 26F 한국 입고의 0.89배로 줄이며, 중국에는 내지 않습니다.", f"{PLAN} 한국은 {S27} RAW {CNT['n27']}개를 유지하고 물량은 본발주 때 정하며, 중국 출시는 중국 지사 수주로 정합니다."],
    ["27F 경량 2개(WOMEN'S Crop·UNISEX Short)", f"{S27} RAW 경량 모델(TAG는 본발주 때 결정)"],
    ["27F에는 이 가격대 모델을 두지 않습니다(Standard Stand Neck은 28F 후보)", f"{S27} RAW 가격대 칸이 비어 있어 본발주 때 정합니다"],
    ["사진은 현재 27F RAW입니다. 3FPDO1076은 겉감만 26F와 같게 바꿉니다.", "사진은 현재 27F RAW입니다."],
    ["중국 계산 불가(중국 판매 이력 없음) — 27F는 중국에 내지 않습니다", "중국 판매 이력 없음 — 중국 출시는 중국 지사 수주로 결정"],
    ["중국 27F 선발주는 없고, 물량은 2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다.", "중국은 판매 이력이 없어 중국 출시를 중국 지사 수주로 정합니다."],
    ["물량은 26F 입고를 출발점으로 계산했습니다.", f"{BORD}가 없어 물량은 계산하지 않았습니다."],
    ["몸에 붙지 않는 기본 Semi Over 이상 핏(레귤러에 가까움)", "몸에 붙지 않는 기본 핏(레귤러에 가까움)"],
    # 기사 표 'MLB에 뜻하는 것'의 옛 구성안 꼬리
    ["경량 수요는 8월에 시작합니다 — 27F 경량 2개는 한국 8월 셋째 주 출시.", "경량 수요는 8월에 시작합니다."],
    ["후드가 경량의 기본입니다 — 27F 2개 모두 후드로 둡니다.", "후드가 경량의 기본입니다."],
    ["가격 대신 겉감·핏으로 차별합니다 — 여성 크롭 20D Plain 조직 유지.", "경량은 가격 대신 겉감·핏으로 차별합니다."],
    [" — MLB 219,000원은 내립니다.", ""],
    ["업계 전체가 경량 모델을 늘렸습니다 — MLB는 모델을 늘리지 않고 2개에 모읍니다.", "업계 전체가 경량 모델을 늘렸습니다."],
    ["가을이 길면 경량 판매 기간이 늘어납니다 — 경량 2개 한국 8월 셋째 주 출시, Standard는 10월.", "가을이 길면 경량 판매 기간이 늘어납니다."],
    ["누빔 선이 보이는 리브 퀼팅 후드(3APDO1576)를 유니섹스 숏 1개로 남깁니다.", "누빔 선이 보이는 퀼팅 재킷이 따로 팔리는 아이템이 됐습니다."],
    ["MLB 1,299~1,399위안은 압박받는 가격대입니다 — 중국 출시는 결정 2로.", "MLB 1,299~1,399위안은 압박받는 가격대입니다."],
    [" — 시험을 하면 1개만, 합성 충전 장점을 상세에 적습니다.", ""],
    ["경량은 출시 직후 초도가 판가름 납니다 — 27F 리오더 판단은 9월 넷째 주 판매율로.", "경량은 출시 직후 초도 판매가 결과를 가릅니다."],
    ["27F 경량은 겹쳐 입는 얇은 퀼팅 — 블루 1컬러를 더합니다.", "겹쳐 입는 얇은 퀼팅 경량이 FW27 방향과 맞습니다."],
    # FW 공통 화면 문구 — 시장 추가·DNA 변경·확대 후보가 모두 0인 품목
    ["시장 추가 모델은 0묶음이고, 시험 물량 상한은 한국 0pcs, 중국 0pcs입니다.", "시장 추가 모델은 없습니다. 시장 계산이 낸 Outdoor 숏 기장 모델은 27F RAW에 같은 사양이 이미 있어 더하지 않았습니다."],
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 27FW에 유지합니다.", "판매율로 빼거나 늘릴 근거가 있는 사양이 없기 때문에, 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", f"판매 근거로 고른 확대 후보는 없고, WOMEN'S Crop Light 모델 {len(crop_light27)}개를 본발주 우선 후보로 봅니다."],
    ["경쟁사·인스타·RED에 많은 구성이 MLB 27FW 기본 구성에는 적기 때문에, 그 구성의 모델을 27FW에 더합니다.", "시장에 많은 Outdoor 숏 기장 구성은 27F RAW에 이미 있기 때문에, 27FW에 더하는 모델은 없습니다."],
    ["시장 추가 모델은 0묶음() 모두 0개입니다.", "시장 추가 모델은 없습니다."],
    ["시장 추가 시험 물량 상한은 한국 0pcs, 중국 0pcs이고, 시험 모델이 팔리면 리오더합니다.", ""],
    ["시험 물량은 리드타임 12주로 계산했고, 이 리드타임은 확인이 필요합니다.", ""],
    ["27FW 모델 중 0개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에, 이 모델들의 사양을 바꿉니다.", "27FW 모델은 모두 Outdoor이고 DNA 점검에서 다른 사양이 없기 때문에, 사양을 바꾸는 모델은 없습니다."],
    ["②27FW 모델 중 0개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에,", "②27FW 모델은 모두 Outdoor이고 DNA 점검에서 다른 사양이 없기 때문에,"],
    ["이 모델들의 사양을 바꿉니다", "사양을 바꾸는 모델은 없습니다"],
    ["유지하는 27F 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.", ""],
    ["시장 추가 모델 중 Sportive를 뺀 -1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", ""],
    ["시장 추가 모델 0개는 입니다.", "시장 추가 모델은 없습니다. 시장 계산이 낸 Outdoor 숏 기장 모델은 27F RAW에 같은 사양이 이미 있어 더하지 않았습니다."],
    ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
    [" 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", ""],
    ["기능 없는 27FW 패딩 점퍼 모델 0개는 빼지 않고, 기능 소재 적용은 2027년 3월 26F 마감 판매율을 보고 정합니다.", f"27FW 패딩 점퍼 모델 {CNT['n27']}개는 모두 발수·방풍 기능이 있습니다."],
    ["우리 판매·수주에서 판매율이 두 해 모두 높았던 사양의 모델 0개는 늘릴 후보로 두되, 27F 선발주가 없어 물량은 본발주 때 정합니다.", f"판매율이 두 해 모두 높았던 사양이 없어 늘릴 후보는 없고, WOMEN'S Crop Light 모델 {len(crop_light27)}개를 본발주 우선 후보로 봅니다."],
    ["DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "DNA 기준과 다른 모델은 없습니다."],
    ["판매율이 두 해 모두 높은 조합을 본발주 우선 후보로 두고 시장 빈칸을 채우기 때문에,", "판매·시장 근거로 빼거나 더할 모델이 없기 때문에,"],
    [f"27FW 모델은 {CNT['n27']}개에서 {CNT['n27']}개가 됩니다", f"27FW 모델은 27F RAW {CNT['n27']}개 그대로입니다"],
    [f"Outdoor {CNT['n27']}개에서 {CNT['n27']}개.", f"Outdoor {CNT['n27']}개 그대로."],
    ["②라벨 조합별 구성 — 시장 추가 0개는 모두 칸에 들어갑니다", "②라벨 조합별 구성 — 시장 추가 모델은 없습니다"],
    [f"27FW 라이프스타일별 모델 수는 27F RAW 대비 Outdoor {CNT['n27']}개에서 {CNT['n27']}개로 바꿉니다.", f"27FW Outdoor 모델 수는 27F RAW {CNT['n27']}개 그대로입니다."],
    [f"모델 {CNT['n27']}개를 모두 유지하고 시장 추가 모델 0개를 더해 {CNT['n27']}개로 구성합니다.", f"모델 {CNT['n27']}개를 모두 유지해 {CNT['n27']}개로 구성합니다."],
    [f"27F RAW 모델 {CNT['n27']}개를 모두 27FW에 유지하고, 시장 추가 모델 0개를 더합니다.", f"27F RAW 모델 {CNT['n27']}개를 모두 27FW에 유지하고, 시장 추가 모델은 더하지 않습니다."],
    ["라벨 기준 3개 중 0개에서 판매율이 평균보다 높은 라벨의 모델 비중이 늘고, 나머지 3개는 변화가 0.01배 미만입니다.", "27F RAW를 그대로 유지해, 라벨 기준 3개 모두 변화가 0.01배 미만입니다."],
    ["26F 2개 중 한국 평균 이상 팔린 1개(WOMEN'S Crop, 적중률 50.0%)에", "26F 모델 2개 가운데 한국 평균 이상 팔린 모델은 1개(WOMEN'S Crop, 적중률 50.0%)이고, 이 모델에"],
]
if _NOPRE:
    fw_fix += [
        ["제외 모델이 없어 옮겨 올 물량이 없으므로 27FW 물량은 27F 선발주와 같습니다.", f"{BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        ["옮겨 올 물량이 없어 27FW 물량은 27F 선발주와 같습니다", f"{BORD}가 없어 {PLAN} 물량은 본발주 때 정합니다"],
        ["제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 27FW 물량은 27F 선발주와 같습니다.", f"{BORD}가 없어 이 모델들의 {PLAN} 물량은 본발주 때 정합니다."],
        ["구성합니다. 물량은 0pcs입니다.", "구성합니다. 물량은 본발주 때 정합니다."],
        [" 한국 0pcs·중국 0pcs", " 물량은 본발주 때 결정"],
    ]

# 화면 JS 원문(아이템 코드 PD·꾸미기 전 문장)에 맞춘 변형
_n = CNT['n27']
fw_fix += [
    [f"MLB는 27F RAW 모델 {_n}개 중 {_n}개를 27FW에 유지하고, 시장 추가 모델 0개를 더합니다.", f"27F RAW 모델 {_n}개를 모두 27FW에 유지하고, 시장 추가 모델은 더하지 않습니다."],
    [f"27F RAW 모델 {_n}개 중 {_n}개를 유지하고 시장 추가 모델 0개를 더해 {_n}개로 구성합니다.", f"27F RAW 모델 {_n}개를 모두 유지해 {_n}개로 구성합니다."],
    ["사양의 모델 0개는 늘릴 후보로 두되, 27F 선발주가 없어 27FW 물량은 본발주 때 정합니다.", f"사양이 없어 늘릴 후보는 없고, WOMEN'S Crop Light 모델 {len(crop_light27)}개를 본발주 우선 후보로 봅니다. 27FW 물량은 본발주 때 정합니다."],
    ["기능 없는 27FW PD 모델 0개는 빼지 않고, 기능 소재 적용은 2027년 3월 26F 마감 판매율을 보고 정합니다.", f"27FW 패딩 점퍼 모델 {_n}개는 모두 발수·방풍 기능이 있습니다."],
    ["라벨 조합별 구성 — 시장 추가 0개는 모두  칸에 들어갑니다", "라벨 조합별 구성 — 시장 추가 모델은 없습니다"],
    ["사양을 바꾸는 모델 0개<", "사양을 바꾸는 모델 없음<"],
    ["27FW에 사양을 바꾸는 모델은 0개입니다.", "27FW에 사양을 바꾸는 모델은 없습니다."],
    ["시장 추가 모델 0개 — 시장에 많은데 MLB에 없던 구성", "시장 추가 모델 없음 — 시장 계산이 낸 모델은 27F RAW에 같은 사양이 있어 더하지 않았습니다"],
    ["계산 불가(중국 판매 이력 없음) — 27F는 중국에 내지 않습니다", "중국 판매 이력 없음 — 중국 출시는 중국 지사 수주로 결정"],
    ["27F는 중국에 내지 않습니다. 중국 시험을 정하면(결정 2) 라인 퀼팅 에어쉘 후드 경량 패딩(3APDO1576) 1개를 26F 중국 TAG 1,399위안 이하로 두고, 중국 매장 조사에 패딩 점퍼 문항을 넣어 28F 판단 자료로 씁니다.",
     "중국은 판매 이력이 없어 이 페이지에서 중국 모델과 물량을 정하지 않고, 중국 출시는 중국 지사 수주로 정합니다."],
]
fw_fix += [
    ["DNA 기준과 다른 사양이라 27FW에 사양을 바꾸는 모델은 없습니다.", "DNA 점검에서 다른 사양이 나오지 않아 27FW에 사양을 바꾸는 모델은 없습니다."],
    ["DNA 기준과 다른 사양의 27FW 패딩 점퍼 모델은 0개입니다.", "DNA 기준과 다른 사양의 27FW 패딩 점퍼 모델은 없습니다."],
    ["MLB 26F 판매와 27F 선발주에서 판매율이 높았던", "MLB 26F 판매와 27F RAW에서 판매율이 높았던"],
    ["권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다.", "27FW 물량은 27F 선발주가 없어 본발주 때 정합니다."],
]
fw_fix += [[o.replace("패딩 점퍼", "PD"), v] for o, v in list(fw_fix) if "패딩 점퍼" in o]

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

out = dict(stem=STEM, title=f"PD {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="기장",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Short 모델 {lsh['ny_n']}개를 모두 본발주에 넣을까?", options=["모두 넣습니다", f"{CHK} 판매율을 보고 넣을 수를 정합니다"],
                    recommend=f"{CHK} 판매율을 보고 넣을 수를 정합니다", why=p5[0]["text"]),
           ] + ([dict(question=f"시장 계산이 낸 Outdoor 숏 기장 모델 {DROP[0]['n']}개를 더할까?", options=["더하지 않습니다", "계산대로 더합니다"],
                      recommend="더하지 않습니다", why=p5[1]["text"])] if DROP else []),
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "claims", [(c["key"], c["grade"]) for c in claims], "drop", len(DROP))

# ── 12/21 FW: 화면 '라벨 조합별 구성' 판(build_site v3_extra가 plan/PD.json을 읽음)을 새 판 구성(RAW 6개 유지, 시장 추가 없음)에 맞춘다 ──
# 옛 점수 구성안(12/14, 제외 3)은 새 판과 어긋난다. 원본은 history/plan_PD.json.bak_1221_FW_PD.
_pb = ROOT / "history" / f"plan_{STEM}.json.bak_1221_FW_PD"
if False and _pb.exists():   # 12/22 FW 공통 단계 scripts/ne_fw_plan.py(ne_run_stem.sh)로 옮김 — 18개 품목 모두 같은 방법
    _pl = json.loads(_pb.read_text(encoding="utf-8"))
    for c in _pl["cells"]:
        c["rec"] = c["now"]
    _pl["total"] = sum(c["rec"] for c in _pl["cells"])
    _pl["summary"] = dict(keep=_pl["raw_n"], out=0, new=add_n, mod=0)
    (ROOT / "plan" / f"{STEM}.json").write_text(json.dumps(_pl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("plan cells", [(c["lifestyle"], c["fit"], c["now"], c["rec"]) for c in _pl["cells"]], "total", _pl["total"])
