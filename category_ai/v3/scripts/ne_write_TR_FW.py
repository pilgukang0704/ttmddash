"""12/21 새 판 TR(트레이닝 집업) FW 원고 — ne_write_WS_FW.py(FW 짧은 판 틀)와 ne_write_TR.py(28S 트레이닝 집업 말)를 합친 판.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그 결과를 반영했는가 → 27FW 방향.
TR FW 사정(12/20 기준 자료에서 읽음, 숫자는 모두 calc·팩·gap에서 가져온다)
  - 26F 판매 모델 25개 · 25F 20개 · 27F RAW 39개. 27F 선발주는 한 모델도 없다(ne_fw_pack 선발주 0) → 27FW 물량은 이 페이지에서 정하지 않는다.
  - 라벨 판정 칸은 DENIER_YARN·GRAPHIC·WEAVE 세 개. 두 해 모두 판매율이 높은 값 = Monogram Aop·Jacquard·40(수), 두 해 모두 낮은 값 = Big&Mega Logo.
    27F RAW 판정: 확대 후보 9개(대부분 Oldmoney 모노그램·자카드) · 유지(판단 보류) 4개(Big&Mega Logo) · 근거 없음 26개 · 제외 후보 0개.
  - 26F 판매율 53.4%는 25F 같은 주 55.5%보다 조금 낮고, 입고를 70.4% 늘려 판매량은 64.0% 많다. 한국 판매율은 25F 같은 주보다 낮고 중국은 높다.
  - 옛 FW 원고(analysis/TR.json R12)는 27F 모델 12개 제외·Slim 15→12·Oldmoney 14→9·물량 244,077pcs 같은 옛 구성안이라, 화면 문장은 fw_fix로 새 계획에 맞춘다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=TR python scripts/ne_write_TR_FW.py  →  analysis/new/TR.json
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "TR", "TR"
SN = ne_season.get(STEM)
assert SN.fw, "TR FW 원고는 FW 스템에서만 돈다"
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
I = PK["internal"]
CY = {s["part_cd"]: s for s in I["styles"]["cy_all"]}
MM = {m["code"]: m for m in M}
RN_ = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}
SUMM = I["summary"]

f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
E = lambda value, label, ref: {"ref": ref, "value": value, "label": label}


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


R = lambda path, label: {"ref": "calc." + path, "value": get(path), "label": label}
nm26 = lambda code: f"{CY[code]['prdt_nm'].strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
S26E = lambda code, field, label: E(CY[code][field], f"{code} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")


def SM(r, *ks):
    o = SUMM[r]
    for k in ks:
        o = o[k]
    return o


REG = {"ALL": "TTL", "KOR": "KOR", "CHN": "CHN"}
SE = lambda r, path, label: E(SM(r, *path.split(".")), f"{RN_['ALL' if r == 'TTL' else r]} · {label}", f"pack.internal.summary.{r}.{path}")
st_now = {r: SM(REG[r], "cy", "st") for r in REG}
st_sw = {r: SM(REG[r], "ly_same_week", "st") for r in REG}
st_cl = {r: SM(REG[r], "ly_close", "st") for r in REG}
yoy = {r: SM(REG[r], "sale_yoy_same_week_pct") for r in REG}
now_ev = [SE(REG[r], "cy.st", f"{S26A} 판매율(%)") for r in REG]
sw_ev = [SE(REG[r], "ly_same_week.st", f"{SW} 판매율(%)") for r in REG]
cl_ev = [SE(REG[r], "ly_close.st", f"{S25} 마감 판매율(%)") for r in REG]
yoy_ev = [dict(SE(REG[r], "sale_yoy_same_week_pct", f"{SW} 대비 판매량 증감(%)"), abs=True) for r in REG]

# ── 팩 축(라이프스타일·핏 등, 25F 같은 주 판매율 포함) ─────────
AXI = {a["key"]: i for i, a in enumerate(I["axes"])}


def AXR(key, val):
    return next(r for r in I["axes"][AXI[key]]["rows"] if r["value"] == val)


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(I["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXR(key, val)[field], f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


AXL = {"cy_st": f"{S26A} 판매율", "ly_sw_st": f"{SW} 판매율", "ly_cl_st": f"{S25} 마감 판매율", "cy_n": f"{S26} 모델 수", "ly_n": f"{S25} 모델 수", "ny_n": f"{S27} RAW 모델 수",
       "kor_st": f"{S26} 한국 판매율", "chn_st": f"{S26} 중국 판매율"}
AXE = lambda key, val, *fs: [AX(key, val, f, AXL[f]) for f in fs]
lsW, lsO, lsP, lsS = (AXR("lifestyle", v) for v in ("Wellness", "Oldmoney", "Sportive", "Street"))
fSl, fSo, fCo, fOv = (AXR("FIT_INFO1", v) for v in ("Slim", "Semi Over", "Comfortable", "Over"))
pr14 = AXR("PRICE_BAND", "14~16만")

# ── calc 단독 값(두 해 모두 확인된 값) ─────────────────────────
SG = O["singles"]
SV = lambda col, val, r, f: SG[col][val][r][f]
SVE = lambda col, val, r, f, label: E(SG[col][val][r][f], f"{RN_[r]} · {val} · {label}", f"calc.own.singles.{col}.{val}.{r}.{f}")
SNY = lambda col, val: E(SG[col][val]["ny_n"], f"{val} · {S27} RAW 모델 수", f"calc.own.singles.{col}.{val}.ny_n")
AVG = E(O["avg"]["ALL"], f"TR {S26} 전체 평균 판매율", "calc.own.avg.ALL")
AVGC = E(O["avg"]["CHN"], f"TR {S26} 중국 평균 판매율", "calc.own.avg.CHN")
LAVG = E(O["ly_avg"]["ALL"], f"TR {S25} 마감 전체 평균 판매율", "calc.own.ly_avg.ALL")

# ── 센 수 · 계산 ───────────────────────────────────────────────
by_ls = lambda v: [m for m in M if m["lifestyle"] == v]
old27, wel27, spo27, st27 = by_ls("Oldmoney"), by_ls("Wellness"), by_ls("Sportive"), by_ls("Street")
up27 = [m for m in M if m["verdict"] == "확대 후보"]
hold27 = [m for m in M if m["verdict"] == "유지(판단 보류)"]
nob27 = [m for m in M if m["verdict"] == "근거 없음"]
up_old = [m for m in up27 if m["lifestyle"] == "Oldmoney"]
pre_m = [m for m in M if m["pre"]]
CNT = {"n27": len(M), "cut": sum(m["verdict"] == "제외 후보" for m in M), "nob": len(nob27), "pre": len(pre_m),
       "old27": len(old27), "wel27": len(wel27), "spo27": len(spo27), "st27": len(st27), "up": len(up27), "hold": len(hold27), "up_old": len(up_old),
       "shift": 0, "change": len(PL["change"]), "none": 0}
CNT["nopre"] = CNT["n27"] - CNT["pre"]
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "nob": "근거 없음 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "old27": f"{S27} RAW Oldmoney 모델 수", "wel27": f"{S27} RAW Wellness 모델 수", "spo27": f"{S27} RAW Sportive 모델 수", "st27": f"{S27} RAW Street 모델 수",
      "up": "확대 후보(본발주 우선 후보) 모델 수", "hold": "유지(판단 보류) 모델 수", "up_old": "확대 후보 중 Oldmoney 모델 수", "shift": "지역 재배정 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} RAW가 없는 모델 수", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
ONE = E(1, "모델 1개", "센 수")

TOP, MONO, TRK = "3FTRB0164", "3ATRM0164", "3ATRV0364"
tot_sale = SM("TTL", "cy", "sale")
top_pct = round(CY[TOP]["sale"] * 100 / tot_sale, 1)
stor_cy, stor_sw = SM("TTL", "cy", "stor"), SM("TTL", "ly_same_week", "stor")
stor_up = round((stor_cy / stor_sw - 1) * 100, 1)
STORE = [SE("TTL", "cy.stor", f"{S26} 입고(pcs)"), SE("TTL", "ly_same_week.stor", f"{SW} 입고(pcs)"), E(stor_up, f"{S26} 입고가 {SW}보다 많은 비율(%)", f"계산: {S26} 입고 ÷ {SW} 입고 − 1")]
TOPE = [S26E(TOP, "st", f"{S26} 판매율"), S26E(TOP, "sale", f"{S26} 판매(pcs)"), SE("TTL", "cy.sale", f"{S26} TR 판매(pcs)"),
        E(top_pct, f"TR {S26} 판매 중 {TOP} 비중(%)", f"계산: {TOP} 판매 ÷ TR {S26} 판매")]
chn_share = I["brand_region"]["this"]["chn_share"]
CHSE = E(chn_share, f"{S26} 트레이닝 집업 판매 중 중국 비중(%)", "pack.internal.brand_region.this.chn_share")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 트레이닝 집업(TR) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{S26} 입고가 {SW}보다 {f1(stor_up)}% 많아 판매량은 전체 {f1(yoy['ALL'])}%, 한국 {f1(yoy['KOR'])}%, 중국 {f1(yoy['CHN'])}% 늘었습니다. "
                     f"전체 판매율은 {SW}보다 조금 낮고, 한국은 낮고 중국은 높습니다. "
                     f"{S26} 판매 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + STORE + [R("own.n26", f"{S26} TR 판매 모델 수"), R("own.n25", f"{S25} TR 모델 수"), R("own.n27", f"{S27} RAW 모델 수")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 {S25} 마감 판매율과 바로 비교하지 않고, 팩에 있는 {SW} 판매율과 비교했습니다. "
                      f"라벨 판정은 원사·로고 유형·조직 세 칸으로 했고, 모델 3개 이상인 값만 {S26} 판매율과 {S25} 마감 판매율이 같은 쪽일 때 '확실'로 봤습니다. "
                      f"{S27} RAW 모델은 확실한 값에 걸린 수로 확대 후보·유지(판단 보류)·근거 없음으로 나눴습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="로고 · Monogram Aop 두 해 모두 높음",
         text=f"로고 유형 Monogram Aop 모델 {SV('GRAPHIC','Monogram Aop','ALL','n')}개의 {S26A} 전체 판매율은 {f1(SV('GRAPHIC','Monogram Aop','ALL','st'))}%로 TR 평균 {f1(O['avg']['ALL'])}%보다 높았고, "
              f"{S25} 마감 판매율도 {f1(SV('GRAPHIC','Monogram Aop','ALL','ly_st'))}%로 {S25} 평균 {f1(O['ly_avg']['ALL'])}%보다 높았습니다. "
              f"중국 판매율은 {f1(SV('GRAPHIC','Monogram Aop','CHN','st'))}%였고, 이 모델들은 한국에 입고되지 않았습니다. {S27} RAW에는 Monogram Aop 모델이 {SG['GRAPHIC']['Monogram Aop']['ny_n']}개 있습니다.",
         ev=[SVE("GRAPHIC", "Monogram Aop", "ALL", "n", "모델 수"), SVE("GRAPHIC", "Monogram Aop", "ALL", "st", f"{S26} 판매율"), AVG,
             SVE("GRAPHIC", "Monogram Aop", "ALL", "ly_st", f"{S25} 마감 판매율"), LAVG, SVE("GRAPHIC", "Monogram Aop", "CHN", "st", f"{S26} 판매율"), SNY("GRAPHIC", "Monogram Aop")]),
    dict(tag="조직 · Jacquard 두 해 모두 높음",
         text=f"조직 Jacquard 모델 {SV('WEAVE','Jacquard','ALL','n')}개의 {S26A} 전체 판매율은 {f1(SV('WEAVE','Jacquard','ALL','st'))}%, 중국 판매율은 {f1(SV('WEAVE','Jacquard','CHN','st'))}%였고, "
              f"{S25} 마감 판매율은 {f1(SV('WEAVE','Jacquard','ALL','ly_st'))}%였습니다. {S27} RAW에는 Jacquard 모델이 {SG['WEAVE']['Jacquard']['ny_n']}개 있습니다. "
              f"{S26} 판매 1위 Oldmoney 모델은 {nm26(MONO)}로 전체 판매율 {f1(CY[MONO]['st'])}%였습니다.",
         ev=[SVE("WEAVE", "Jacquard", "ALL", "n", "모델 수"), SVE("WEAVE", "Jacquard", "ALL", "st", f"{S26} 판매율"), SVE("WEAVE", "Jacquard", "CHN", "st", f"{S26} 판매율"),
             SVE("WEAVE", "Jacquard", "ALL", "ly_st", f"{S25} 마감 판매율"), SNY("WEAVE", "Jacquard"), S26E(MONO, "st", f"{S26} 판매율"), E(1, "판매 1위", "순위")]),
    dict(tag="로고 · Big&Mega Logo 두 해 모두 낮음",
         text=f"로고 유형 Big&Mega Logo 모델 {SV('GRAPHIC','Big&Mega Logo','ALL','n')}개의 {S26A} 전체 판매율은 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','st'))}%로 TR 평균보다 {f1(abs(SV('GRAPHIC','Big&Mega Logo','ALL','diff')))}%p 낮았고, "
              f"{S25} 마감 판매율도 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','ly_st'))}%로 {S25} 평균 {f1(O['ly_avg']['ALL'])}%보다 낮았습니다. {S27} RAW에는 Big&Mega Logo 모델이 {SG['GRAPHIC']['Big&Mega Logo']['ny_n']}개 있습니다.",
         ev=[SVE("GRAPHIC", "Big&Mega Logo", "ALL", "n", "모델 수"), SVE("GRAPHIC", "Big&Mega Logo", "ALL", "st", f"{S26} 판매율"), dict(SVE("GRAPHIC", "Big&Mega Logo", "ALL", "diff", "평균과 차이(%p)"), abs=True),
             SVE("GRAPHIC", "Big&Mega Logo", "ALL", "ly_st", f"{S25} 마감 판매율"), LAVG, SNY("GRAPHIC", "Big&Mega Logo")]),
    dict(tag=f"라이프스타일 · Street 두 해 모두 가장 낮음",
         text=f"라이프스타일별 {S26A} 판매율은 Oldmoney {f1(lsO['cy_st'])}%, Sportive {f1(lsP['cy_st'])}%, Wellness {f1(lsW['cy_st'])}%, Street {f1(lsS['cy_st'])}%였습니다. "
              f"Street는 {S25} 마감 판매율도 {f1(lsS['ly_cl_st'])}%로 가장 낮았습니다. {S27} RAW 모델 수는 Oldmoney {lsO['ny_n']}개, Wellness {lsW['ny_n']}개, Sportive {lsP['ny_n']}개, Street {lsS['ny_n']}개입니다.",
         ev=AXE("lifestyle", "Oldmoney", "cy_st", "ny_n") + AXE("lifestyle", "Sportive", "cy_st", "ny_n") + AXE("lifestyle", "Wellness", "cy_st", "ny_n") + AXE("lifestyle", "Street", "cy_st", "ly_cl_st", "ny_n")),
    dict(tag="핏 · Slim은 늘리고 판매율 내려감",
         text=f"Slim 모델 {fSl['cy_n']}개의 {S26A} 판매율은 {f1(fSl['cy_st'])}%로 {SW} {f1(fSl['ly_sw_st'])}%보다 낮았고, Comfortable 모델 {fCo['cy_n']}개는 {f1(fCo['cy_st'])}%로 {SW} {f1(fCo['ly_sw_st'])}%보다 높았습니다. "
              f"{S27} RAW에는 Slim 모델이 {fSl['ny_n']}개, Semi Over {fSo['ny_n']}개, Comfortable {fCo['ny_n']}개, Over {fOv['ny_n']}개 있습니다.",
         ev=AXE("FIT_INFO1", "Slim", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "ny_n") + AXE("FIT_INFO1", "Over", "ny_n")),
    dict(tag="판매 1위 · 여성 절개 후드",
         text=f"{nm26(TOP)}의 {S26} 전체 판매율은 {f1(CY[TOP]['st'])}%이고 판매는 {n0(CY[TOP]['sale'])}pcs로, TR {S26} 판매 {n0(tot_sale)}pcs의 {f1(top_pct)}%입니다. "
              f"한국 판매율은 {f1(CY[TOP]['kor_st'])}%, 중국 판매율은 {f1(CY[TOP]['chn_st'])}%였습니다.",
         ev=TOPE + [S26E(TOP, "kor_st", f"{S26} 한국 판매율"), S26E(TOP, "chn_st", f"{S26} 중국 판매율")]),
]
combos, effects = [], []
CELLS = I["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)


def CV(ls, ft, *p):
    o = CELLS[ci(ls, ft)]
    for k in p:
        o = o[k]
    return o


CEL = lambda ls, ft, path, label: E(CV(ls, ft, *path.split(".")), f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{path}")
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 Wellness × Slim 모델 {CV('Wellness','Slim','n_cy')}개의 {S26} 판매율이 {f1(CV('Wellness','Slim','st_cy'))}%였고, {S27} RAW에는 이 칸 모델이 {CV('Wellness','Slim','n_base')}개 있습니다. "
                       f"Oldmoney × Semi Over 모델 {CV('Oldmoney','Semi Over','n_cy')}개는 {f1(CV('Oldmoney','Semi Over','st_cy'))}%, Oldmoney × Comfortable 모델 {CV('Oldmoney','Comfortable','n_cy')}개는 {f1(CV('Oldmoney','Comfortable','st_cy'))}%였고, "
                       f"{S27} RAW에는 각각 {CV('Oldmoney','Semi Over','n_base')}개와 {CV('Oldmoney','Comfortable','n_base')}개 있습니다. Street × Over 모델 {CV('Street','Over','n_cy')}개는 {f1(CV('Street','Over','st_cy'))}%였습니다.",
                  ev=[CEL("Wellness", "Slim", "n_cy", f"{S26} 모델 수"), CEL("Wellness", "Slim", "st_cy", f"{S26} 판매율"), CEL("Wellness", "Slim", "n_base", f"{S27} RAW 모델 수"),
                      CEL("Oldmoney", "Semi Over", "n_cy", f"{S26} 모델 수"), CEL("Oldmoney", "Semi Over", "st_cy", f"{S26} 판매율"), CEL("Oldmoney", "Comfortable", "n_cy", f"{S26} 모델 수"),
                      CEL("Oldmoney", "Comfortable", "st_cy", f"{S26} 판매율"), CEL("Oldmoney", "Semi Over", "n_base", f"{S27} RAW 모델 수"), CEL("Oldmoney", "Comfortable", "n_base", f"{S27} RAW 모델 수"),
                      CEL("Street", "Over", "n_cy", f"{S26} 모델 수"), CEL("Street", "Over", "st_cy", f"{S26} 판매율")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tmk, mu, ig, br, rd = MK["tmall"], MK["musinsa"], MK["insta"], MK["brands"], MK["red"]["season"]
tm = tmk["kw"]
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{K_(k)}.{f}", f"티몰 트레이닝 집업 {K_(k)} · {lb}")
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
NV = PK["naver_kwd"]["top"]
NVI = {x["kwd"]: i for i, x in enumerate(NV)}
NVE = lambda k, f, label: dict(E(NV[NVI[k]][f], f"네이버 '{k}' · {label}", f"pack.naver_kwd.top.{NVI[k]}.{f}"), abs=True)
GA = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
GM = lambda ax, val, src: GA[ax][val]["mkt"].get(src)
GE = lambda ax, val, src, label: E(GM(ax, val, src), label, f"gap.axes.{ax}.{val}.mkt.{src}")
G28 = lambda ax, val, label: E(GA[ax][val]["mlb28"], label, f"gap.axes.{ax}.{val}.mlb28")
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"
iwin = SN.windows.get("instagram") or ["", ""]
VC = MK["voc_cn"]
vneg = VC["overview"]["neg"][0]

p2 = [
    dict(src="티몰", title="티몰 트레이닝 집업은 기능 소재와 조직감 있는 원단의 상품당 판매량이 가장 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 트레이닝 집업 판매량 상위 상품 중 MLB를 뺀 {n0(tmk['n'])}개의 판매량은 {n0(tmk['qty'])}개였습니다. "
             f"상품당 판매량을 평균 100으로 놓으면 기능(速干·凉感) {tm[K_('기능')]['per_vs_all']}, 조직(华夫·罗纹·提花) {tm[K_('조직')]['per_vs_all']}, 크롭 {tm[K_('크롭')]['per_vs_all']}이었고, "
             f"기모 {tm[K_('기모')]['per_vs_all']}, Over {tm[K_('Over')]['per_vs_all']}, 그래픽 {tm[K_('그래픽')]['per_vs_all']}, Slim {tm[K_('Slim')]['per_vs_all']}으로 평균보다 적었습니다.",
         compare=f"티몰에서 조직(자카드 포함) 상품의 상품당 판매량이 평균보다 많은 결과는 MLB {S26} Jacquard의 판매율이 두 해 모두 높았던 결과와 같습니다. "
                 f"그래픽 상품이 평균보다 적게 팔린 결과는 MLB Big&Mega Logo의 판매율이 낮았던 결과와 같습니다.",
         use=f"{PLAN} 중국 구성은 Jacquard·모노그램 모델을 본발주 우선 후보로 두고, 큰 로고 모델은 로고 크기를 품평에서 다시 봅니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), R("market.tmall.qty", "티몰 판매량"), E(100, "상품당 판매량 기준값(평균)", "정의")] +
            [TR_(k, "per_vs_all", "상품당 판매량(평균 100)") for k in ("기능", "조직", "크롭", "기모", "Over", "그래픽", "Slim")],
         imgs=[x for k in ("조직", "기능") for x in tm[K_(k)]["top"][:2]], verdict={"자카드": "같음", "큰로고": "같음", "크롭": "같음", "Slim": "같음"}),
    dict(src="무신사", title="무신사 트레이닝 집업 랭킹은 후드 집업과 트레이닝 재킷이 절반씩이었습니다",
         saw=f"무신사 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 Hood Zip-up은 {mu['design']['Hood Zip-up']['n']}개({f1(mu['design']['Hood Zip-up']['pct'])}%)로 가운데 가격이 {n0(mu['design']['Hood Zip-up']['price_med'])}원, "
             f"track jacket은 {mu['design']['track jacket']['n']}개({f1(mu['design']['track jacket']['pct'])}%)로 가운데 가격이 {n0(mu['design']['track jacket']['price_med'])}원이었습니다. "
             f"랭킹 점수 기준 카테고리 비중은 후드 집업 {f1(mu['category']['후드 집업'])}%, 트레이닝 재킷 {f1(mu['category']['트레이닝 재킷'])}%였습니다.",
         compare=f"MLB {S26} 판매도 후드 집업이 대부분이었고, UNISEX 트랙탑 {nm26(TRK)}는 전체 판매율 {f1(CY[TRK]['st'])}%로 판매율이 가장 높은 모델 중 하나였습니다.",
         use=f"{PLAN} 한국 구성은 후드 집업을 중심에 두고 트랙탑은 {S27} RAW 모델을 유지합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Hood Zip-up.n", "Hood Zip-up 상품 수"), R("market.musinsa.design.Hood Zip-up.pct", "Hood Zip-up 비중(%)"),
             R("market.musinsa.design.Hood Zip-up.price_med", "Hood Zip-up 가운데 가격(원)"), R("market.musinsa.design.track jacket.n", "track jacket 상품 수"),
             R("market.musinsa.design.track jacket.pct", "track jacket 비중(%)"), R("market.musinsa.design.track jacket.price_med", "track jacket 가운데 가격(원)"),
             R("market.musinsa.category.후드 집업", "후드 집업 점수 비중(%)"), R("market.musinsa.category.트레이닝 재킷", "트레이닝 재킷 점수 비중(%)")],
         verdict={"자카드": "자료 없음", "큰로고": "자료 없음", "크롭": "자료 없음", "Slim": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 트레이닝 집업 후기는 핏·사이즈 이야기가 절반을 넘었고, 평점은 보풀 후기가 가장 낮았습니다",
         saw=f"무신사 경쟁 트레이닝 집업 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, 보온·두께가 {f1(rv['보온·두께']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"핏 이야기가 가장 많은 결과는 MLB {S26} 판매율이 핏(Slim·Comfortable)에 따라 {SW}와 다르게 움직인 결과와 같은 쪽입니다.",
         use=f"{PLAN} 품평에서 Slim 모델의 품·기장을 {S26} Comfortable 모델과 나란히 비교합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "촉감·소재", "보온·두께")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 트레이닝 집업은 Jersey 원단이 62.5%였고, MLB 27FW 기본 구성은 Slim 핏이 경쟁사보다 많습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 트레이닝 집업 {n0(br['n'])}개 중 Sportive street 브랜드 상품이 {n0(br['by_lifestyle']['Sportive street']['n'])}개, Wellness 브랜드 상품이 {n0(br['by_lifestyle']['Wellness']['n'])}개였습니다. "
             f"핏은 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%, 슬림 {f1(GM('fit','슬림','경쟁사'))}%였고, "
             f"원단은 jersey {f1(GM('mat','jersey','경쟁사'))}%, 기장은 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 슬림 핏이 {f1(GA['fit']['슬림']['mlb28'])}%로 경쟁사보다 많고, jersey 원단은 {f1(GA['mat']['jersey']['mlb28'])}%, 크롭 기장은 {f1(GA['len']['크롭(허리선)']['mlb28'])}%로 경쟁사보다 적습니다. "
                 "경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Comfortable·Semi Over 핏의 크롭 트랙탑·후드 집업으로 계산합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.by_lifestyle.Sportive street.n", "경쟁사 Sportive street 상품 수"),
             R("market.brands.by_lifestyle.Wellness.n", "경쟁사 Wellness 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("mat", "jersey", "경쟁사", "경쟁사 jersey 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 비중(%)"),
             G28("fit", "슬림", f"MLB {PLAN} 슬림 핏 비중(%)"), G28("mat", "jersey", f"MLB {PLAN} jersey 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 비중(%)")],
         verdict={"크롭": "같음", "Slim": "같음"}),
    dict(src="네이버", title="네이버 트레이닝 집업 검색은 아디다스 져지가 대부분이었고, 대부분 전년보다 줄었습니다",
         saw=f"{S26} 판매 기간({md(PK['naver_kwd']['window']['cy'][0])}~{md(PK['naver_kwd']['window']['cy'][1])}) 네이버 검색량은 '아디다스져지' {n0(NV[NVI['아디다스져지']]['cy'])}회(전년 같은 기간 대비 {NV[NVI['아디다스져지']]['yoy']}%), "
             f"'아디다스트랙탑' {n0(NV[NVI['아디다스트랙탑']]['cy'])}회({NV[NVI['아디다스트랙탑']]['yoy']}%), '저지' {n0(NV[NVI['저지']]['cy'])}회({NV[NVI['저지']]['yoy']}%), '트랙탑' {n0(NV[NVI['트랙탑']]['cy'])}회({NV[NVI['트랙탑']]['yoy']}%)였습니다.",
         compare=f"한국 검색량은 줄었고, MLB 한국 {S26} 판매율도 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮습니다. 한국 판매량은 {SW}보다 {f1(yoy['KOR'])}% 늘었지만 입고가 늘어난 만큼은 아닙니다.",
         use=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정합니다.",
         ev=[NVE("아디다스져지", "cy", "검색량"), NVE("아디다스져지", "yoy", "전년 대비(%)"), NVE("아디다스트랙탑", "cy", "검색량"), NVE("아디다스트랙탑", "yoy", "전년 대비(%)"),
             NVE("저지", "cy", "검색량"), NVE("저지", "yoy", "전년 대비(%)"), NVE("트랙탑", "cy", "검색량"), NVE("트랙탑", "yoy", "전년 대비(%)"), now_ev[1], sw_ev[1], yoy_ev[1]],
         verdict={}),
    dict(src="인스타", title="인스타 트레이닝 집업 착장은 후드 집업이 92.0%였고, 여유 핏이 85.4%였습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Hood Zip-up은 {f1(ig['design']['dist']['Hood Zip-up'])}%, track jacket은 {f1(ig['design']['dist']['track jacket'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 슬림은 {f1(ig['fit']['dist']['슬림'])}%였고, "
             f"기장 라벨 게시물 {ig['len']['labeled_posts']}건에서 크롭은 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"여유 핏이 대부분인 결과는 MLB {PLAN} 기본 구성의 슬림 핏 비중 {f1(GA['fit']['슬림']['mlb28'])}%와 다릅니다.",
         use=f"{PLAN} 시장 추가 모델은 여유 핏(Semi Over·Comfortable)으로 계산합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"),
             R("market.insta.design.dist.Hood Zip-up", "Hood Zip-up 비중(%)"), R("market.insta.design.dist.track jacket", "track jacket 비중(%)"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"),
             R("market.insta.len.dist.크롭(허리선)", "크롭 비중(%)")],
         verdict={"크롭": "같음", "Slim": "같음"}),
    dict(src="RED", title="RED 트레이닝 집업 착장 게시물은 여유 핏이 73.4%였고, 크롭 기장이 31.1%였습니다",
         saw=f"샤오훙수(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Hood Zip-up은 {f1(rd['design']['dist']['Hood Zip-up'])}%, track jacket은 {f1(rd['design']['dist']['track jacket'])}%였습니다. "
             f"핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 슬림 {f1(rd['fit']['dist']['슬림'])}%였고, 기장은 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%, "
             f"원단은 jersey {f1(rd['mat']['dist']['jersey'])}%, 컬러는 grey {f1(rd['color']['dist']['grey'])}%가 가장 많았습니다.",
         compare=f"RED의 슬림 핏 비중은 MLB {PLAN} 기본 구성의 슬림 비중({f1(GA['fit']['슬림']['mlb28'])}%)보다 작고, 크롭 비중은 MLB {PLAN} 기본 구성({f1(GA['len']['크롭(허리선)']['mlb28'])}%)보다 큽니다.",
         use=f"중국 {PLAN} 시장 추가 모델은 크롭 기장으로 계산합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.Hood Zip-up", "RED Hood Zip-up 비중(%)"),
             R("market.red.season.design.dist.track jacket", "RED track jacket 비중(%)"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.fit.dist.슬림", "RED 슬림 핏 비중(%)"), R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 비중(%)"), R("market.red.season.mat.dist.jersey", "RED jersey 비중(%)"),
             R("market.red.season.color.dist.grey", "RED grey 비중(%)"), G28("fit", "슬림", f"MLB {PLAN} 슬림 핏 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 비중(%)")],
         verdict={"크롭": "같음", "Slim": "같음"}),
    dict(src="중국 VOC", title="중국 매장 응답은 촉감을 가장 많이 칭찬했고, 사이즈·품이 맞지 않는다는 불만이 가장 많았습니다",
         saw=f"중국 매장 조사 응답 {n0(VC['n_resp'])}건(스타일 {VC['n_styles']}개, 매장 {VC['n_shops']}개)의 종합 점수는 {VC['overall']:.2f}점이었습니다. "
             f"불만 1위는 사이즈·품이 맞지 않는다는 응답({vneg['n']}건)이었고, 라이프스타일별로는 Wellness 점수가 가장 높고 Street 점수가 가장 낮았습니다.",
         compare=f"Street 점수가 가장 낮은 결과는 MLB {S26} Street 판매율이 두 해 모두 가장 낮았던 결과와 같습니다.",
         use=f"{PLAN} 품평에서 Slim·Street 모델의 품과 사이즈를 다시 봅니다.",
         ev=[R("market.voc_cn.n_resp", "중국 VOC 응답 수"), R("market.voc_cn.n_styles", "중국 VOC 스타일 수"), R("market.voc_cn.n_shops", "중국 VOC 매장 수"), R("market.voc_cn.overall", "중국 VOC 종합 점수"),
             R("market.voc_cn.overview.neg.0.n", "사이즈·품 불만 수"), E(1, "불만 1위", "순위")],
         verdict={}),
]

claims = [
    dict(key="자카드", claim="조직감 있는 자카드 원단이 잘 팔린다", own=f"{S26} Jacquard {f1(SV('WEAVE','Jacquard','ALL','st'))}%, {S25} 마감 {f1(SV('WEAVE','Jacquard','ALL','ly_st'))}%로 두 해 모두 평균보다 높음",
         action=f"{S27} RAW 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둠"),
    dict(key="큰로고", claim="큰 로고·그래픽 집업은 덜 팔린다", own=f"{S26} Big&Mega Logo {f1(SV('GRAPHIC','Big&Mega Logo','ALL','st'))}%로 TR 평균보다 낮음",
         action=f"{S27} RAW Big&Mega Logo 모델 {CNT['hold']}개는 로고 크기를 본발주 전에 정함"),
    dict(key="크롭", claim="크롭 기장 집업이 시장에서 많이 보인다", own=f"MLB {PLAN} 기본 구성의 크롭 비중 {f1(GA['len']['크롭(허리선)']['mlb28'])}%", action="시장 추가 모델 대부분을 크롭 기장으로 계산"),
    dict(key="Slim", claim="Slim 핏은 시장보다 MLB 구성에 많다", own=f"{S26} Slim 판매율 {f1(fSl['cy_st'])}%로 {SW} {f1(fSl['ly_sw_st'])}%보다 낮음", action=f"{S27} RAW Slim 모델 {fSl['ny_n']}개는 유지하고 품평에서 품·기장을 다시 봄"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same, diff = sum(v == "같음" for v in vs.values()), sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total27"], mv["CHN"]["total27"]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개 중 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개이고 제외 후보는 {CNT['cut']}개입니다. "
                     f"그래서 {PLAN}에는 {S27} RAW 모델 {CNT['rec']}개를 모두 추천합니다. 라이프스타일로는 Oldmoney {CNT['old27']}개, Wellness {CNT['wel27']}개, Sportive {CNT['spo27']}개, Street {CNT['st27']}개입니다.",
                ev=CE("n27", "up", "hold", "nob", "cut", "rec", "old27", "wel27", "spo27", "st27"))
p4_qty = dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없습니다(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs). 옮길 제외 후보도 없어 이 페이지에서 정하는 물량은 없고, "
                   f"{PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. 확대 후보 {CNT['up']}개는 본발주에서 먼저 물량을 정할 모델입니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + CE("n27", "up"))
GDEF = [
    ("Oldmoney 모노그램·자카드 집업 (본발주 우선 후보)", up27,
     f"Monogram Aop의 {S26} 전체 판매율은 {f1(SV('GRAPHIC','Monogram Aop','ALL','st'))}%, Jacquard는 {f1(SV('WEAVE','Jacquard','ALL','st'))}%로 두 해 모두 TR 평균보다 높았습니다. 이 값을 가진 {S27} RAW 모델 {CNT['up']}개 중 {CNT['up_old']}개가 Oldmoney입니다.",
     [SVE("GRAPHIC", "Monogram Aop", "ALL", "st", f"{S26} 판매율"), SVE("WEAVE", "Jacquard", "ALL", "st", f"{S26} 판매율")] + CE("up", "up_old"), [MONO, "3FTRM0264", "3FTRM0364"]),
    ("Big&Mega Logo 집업 (판단 보류)", hold27,
     f"Big&Mega Logo의 {S26} 전체 판매율은 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','st'))}%로 두 해 모두 TR 평균보다 낮았습니다. {S27} RAW Big&Mega Logo 모델 {CNT['hold']}개는 다른 높은 값이 없어 판단을 보류했습니다.",
     [SVE("GRAPHIC", "Big&Mega Logo", "ALL", "st", f"{S26} 판매율")] + CE("hold"), ["3FTRV0664", "3ATRV0164"]),
    ("그 밖의 RAW 모델 (판매 근거 없음)", nob27,
     f"나머지 {S27} RAW 모델 {CNT['nob']}개는 두 해 모두 확인된 값에 걸리지 않아 '근거 없음'입니다. {S26} 판매 1위 여성 절개 후드({TOP})와 같은 Wellness × Slim 칸 모델이 여기에 있습니다.",
     CE("nob") + [E(1, "판매 1위", "순위")], [TOP, TRK]),
]
rec_groups = []
for title, mm, why, wev, ev26 in GDEF:
    if not mm:
        continue
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)"), E(sum(1 for m in mm if m["pre"]), f"이 묶음 중 {BORD} 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 후보이고, 물량은 {CHK} 판매율을 보고 정합니다."
    rec_groups.append(dict(title=title, region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 아래 묶음은 두 해 모두 판매율이 높은 값을 가진 확대 후보, "
                      f"두 해 모두 낮은 값을 가진 판단 보류, 판매 근거가 없는 모델 순서로 놓았습니다.",
                 ev=CE("judged", "cut", "rec"))
cut_note = dict(text=f"제외 후보는 없습니다(제외 후보 {CNT['cut']}개). {S27} RAW 모델에 {BORD}가 없어 옮길 물량도 없습니다.", ev=CE("cut"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")
MKC = CO["market"]
color_blocks = [
    dict(tag=f"black · 한국 두 해 모두 높음",
         text=f"한국 black 컬러 단위(스타일 × 컬러) {FV('KOR','black','n')}개의 {S26} 판매율은 {f1(FV('KOR','black','st'))}%로 한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%보다 높았고, 한국 {S26} 입고의 {f1(FV('KOR','black','stor_pct'))}%였습니다. "
              f"{S25} 상품 누적 판매율도 같은 쪽이라 '확실'로 봅니다.",
         ev=[FR("KOR", "black", "n", "컬러 단위 수"), FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균"), FR("KOR", "black", "stor_pct", f"{S26} 입고 비중(%)")]),
    dict(tag="pink · 중국 두 해 모두 낮음",
         text=f"중국 pink 컬러 단위 {FV('CHN','pink','n')}개의 {S26} 판매율은 {f1(FV('CHN','pink','st'))}%로 중국 컬러 단위 평균 {f1(CO['region']['CHN']['avg'])}%보다 낮았고, 중국 {S26} 입고의 {f1(FV('CHN','pink','stor_pct'))}%였습니다. "
              f"중국 입고가 가장 많은 white는 {f1(FV('CHN','white','st'))}%였습니다.",
         ev=[FR("CHN", "pink", "n", "컬러 단위 수"), FR("CHN", "pink", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균"), FR("CHN", "pink", "stor_pct", f"{S26} 입고 비중(%)"),
             FR("CHN", "white", "st", f"{S26} 판매율")]),
    dict(tag="시장 컬러",
         text=f"시장에서는 black과 grey가 많았습니다. 경쟁사 트레이닝 집업 {n0(MKC['competitors']['all']['n'])}개 중 black {MKC['competitors']['all']['dist']['black']}%, grey {MKC['competitors']['all']['dist']['grey']}%였고, "
              f"무신사 랭킹은 black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%, RED 게시물은 grey {f1(GM('color','grey','RED'))}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n"), E(MKC["competitors"]["all"]["dist"]["black"], "경쟁사 black 비중(%)", "calc.color.market.competitors.all.dist.black"),
             E(MKC["competitors"]["all"]["dist"]["grey"], "경쟁사 grey 비중(%)", "calc.color.market.competitors.all.dist.grey"), E(MKC["musinsa"]["dist"]["black"], "무신사 black 비중(%)", "calc.color.market.musinsa.dist.black"),
             E(MKC["musinsa"]["dist"]["grey"], "무신사 grey 비중(%)", "calc.color.market.musinsa.dist.grey"), GE("color", "grey", "RED", "RED grey 비중(%)")]),
    dict(tag=f"{PLAN} 컬러",
         text=f"{BORD}가 없어 {S27} 컬러 발주 비중도 아직 없습니다. {PLAN} 컬러는 한국 black을 먼저 보고, 중국 pink 비중은 {CHK} 컬러별 판매율을 보고 본발주 때 정합니다.",
         ev=[], nocheck=True),
]
top_color = dict(text=f"한국 black 컬러 단위의 {S26} 판매율이 {f1(FV('KOR','black','st'))}%로 한국 평균보다 높고 중국 pink는 {f1(FV('CHN','pink','st'))}%로 중국 평균보다 낮은 것이 두 해 모두 같기 때문에, "
                      f"{PLAN} 본발주 컬러는 한국 black을 먼저 보고 중국 pink 비중은 {CHK} 판매율로 정합니다.",
                 ev=[FR("KOR", "black", "st", f"{S26} 판매율"), FR("CHN", "pink", "st", f"{S26} 판매율")])

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
add_n = sum(a["n"] for a in ADDS)
tk_sum, tc_sum = sum(trial_k(a) for a in ADDS), sum(trial_c(a) for a in ADDS)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"Monogram Aop·Jacquard 트레이닝 집업의 판매율이 {S26}·{S25} 두 해 모두 TR 평균보다 높았기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 모두 추천하고 그중 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
         ev=CE("rec", "up")),
    dict(text=f"Big&Mega Logo 모델의 {S26} 전체 판매율이 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','st'))}%로 TR 평균 {f1(O['avg']['ALL'])}%보다 낮고 {S25} 마감도 평균보다 낮았기 때문에, "
              f"{S27} RAW Big&Mega Logo 모델 {CNT['hold']}개는 로고 크기를 본발주 전에 정합니다.",
         ev=[SVE("GRAPHIC", "Big&Mega Logo", "ALL", "st", f"{S26} 판매율"), AVG] + CE("hold")),
    dict(text=f"{S26A} 한국 판매율이 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮고 중국은 {f1(st_now['CHN'])}%로 {SW} {f1(st_sw['CHN'])}%보다 높기 때문에, "
              f"{BORD}가 없는 {PLAN} 물량은 두 지역 모두 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=now_ev[1:] + sw_ev[1:]),
    top_color,
]
p5 = [
    dict(text=f"{S26} Big&Mega Logo 모델 {SV('GRAPHIC','Big&Mega Logo','ALL','n')}개의 전체 판매율은 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','st'))}%로 Monogram Aop {f1(SV('GRAPHIC','Monogram Aop','ALL','st'))}%·Small & Medium Logo {f1(SV('GRAPHIC','Small & Medium Logo','ALL','st'))}%보다 낮았고, "
              f"{S25} 마감 판매율도 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','ly_st'))}%로 {S25} 평균 {f1(O['ly_avg']['ALL'])}%보다 낮았습니다. "
              f"{S27} RAW Big&Mega Logo 모델 {CNT['hold']}개({nm27('3FTRS0176')}, {nm27('3FTRA1474')}, {nm27('3ATRA0274')}, {nm27('3ATRA0976')})의 로고를 Small & Medium Logo로 줄일지 본발주 전에 정합니다.",
         ev=[SVE("GRAPHIC", "Big&Mega Logo", "ALL", "n", "모델 수"), SVE("GRAPHIC", "Big&Mega Logo", "ALL", "st", f"{S26} 판매율"), SVE("GRAPHIC", "Monogram Aop", "ALL", "st", f"{S26} 판매율"),
             SVE("GRAPHIC", "Small & Medium Logo", "ALL", "st", f"{S26} 판매율"), SVE("GRAPHIC", "Big&Mega Logo", "ALL", "ly_st", f"{S25} 마감 판매율"), LAVG] + CE("hold")),
    dict(text=f"{S27} RAW Slim 모델은 {fSl['ny_n']}개로 {S26} {fSl['cy_n']}개보다 많지만, {S26} Slim 판매율은 {f1(fSl['cy_st'])}%로 {SW} {f1(fSl['ly_sw_st'])}%보다 낮았습니다. "
              f"Slim의 {S25} 마감 판매율은 {f1(fSl['ly_cl_st'])}%로 높아 Slim 수요가 줄었다고 단정할 수는 없으므로, Slim 모델은 유지하고 품평에서 품·기장을 {S26} Comfortable 모델과 비교합니다.",
         ev=AXE("FIT_INFO1", "Slim", "ny_n", "cy_n", "cy_st", "ly_sw_st", "ly_cl_st")),
    dict(text=f"시장 추가 계산은 {len(ADDS)}묶음 모델 {add_n}개를 냈고, 시험 물량 상한은 한국 {n0(tk_sum)}pcs, 중국 {n0(tc_sum)}pcs입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, 시험 모델이 팔리면 리오더합니다.",
         ev=[E(len(ADDS), "시장 추가 묶음 수", "gap.adds (센 수)"), E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), E(tk_sum, "한국 시험 물량 상한 합계(pcs)", "계산: gap adds trial.KOR.total 합"),
             E(tc_sum, "중국 시험 물량 상한 합계(pcs)", "계산: gap adds trial.CHN.total 합"), E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없습니다. 주간 갱신에서 {BORD}가 들어오거나 RAW 모델이 바뀌면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27")),
]
rules = [f"라벨 판정: 원사·로고 유형·조직 칸에서 모델 3개 이상인 값만, {S26} 판매율이 TR 평균과 5%p 이상 차이 나고 {S25} 마감도 같은 쪽이면 '확실'로 봅니다.",
         f"{S27} RAW 모델: 확실히 높은 값에 걸리면 확대 후보, 낮은 값만 걸리면 유지(판단 보류), 걸리지 않으면 근거 없음입니다.",
         f"{PLAN} 물량: {BORD}가 없는 모델의 물량은 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 시험 물량은 상한이고 선발주에 더하지 않습니다.",
         "컬러: 컬러 계열은 컬러 단위가 5개 이상이고 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 봅니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다.",
        f"{S27} RAW 모델 {CNT['n27']}개에는 {BORD}가 없고, 정가도 아직 입력되지 않았습니다.",
        f"Monogram Aop·Jacquard 모델은 {S26}에 한국 입고가 없어, 한국에서 같은 결과가 나오는지 알 수 없습니다.",
        f"{S27} RAW에 처음 들어온 원단(Velour·Velboa·Bonding 등)은 {S26} 판매가 없어 판정하지 못했습니다.",
        "티몰 상품명 키워드는 상품명 글자로 센 값이라, 한 상품이 여러 키워드에 들어갈 수 있습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라이프스타일 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"Monogram Aop·Jacquard 트레이닝 집업이 {S26}·{S25} 두 해 모두 TR 평균보다 잘 팔렸기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하고 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
    f"· 판매 — {S26} 판매율은 {SW}보다 조금 낮지만, 입고를 {f1(stor_up)}% 늘려 판매량은 {f1(yoy['ALL'])}% 많았습니다.",
    f"· 물량 — {S27} RAW에는 {BORD}가 없어, {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 로고 — Big&Mega Logo는 두 해 모두 평균보다 덜 팔려, RAW {CNT['hold']}개의 로고 크기를 본발주 전에 정합니다.",
    f"· 시장 — 인스타·RED 착장은 여유 핏과 크롭이 많아, 시장 추가 모델은 여유 핏 크롭 집업으로 계산했습니다.",
]
headline = dict(text="\n".join(head_lines), ev=CE("rec", "up", "hold") + [STORE[2], yoy_ev[0]])

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 — 새 판 계획(RAW 유지·선발주 없음·본발주 때 물량)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{S26} 1위 여성 절개 후드({TOP})의 후속 모델은 {S27} RAW에 그대로 두고, 원단을 {S26}과 같은 Double Knit로 둘지 본발주 전에 MD와 소싱이 정합니다.", ev=[E(1, "판매 1위", "순위")]),
    "I2": dict(text=f"{S27} RAW의 Slim 모델 {fSl['ny_n']}개와 Oldmoney 모델 {CNT['old27']}개는 줄이지 않고 유지합니다. 모델별 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=AXE("FIT_INFO1", "Slim", "ny_n") + CE("old27")),
    "I3": dict(text=f"{S27} RAW Oldmoney 모노그램·자카드 확대 후보 {CNT['up_old']}개는 중국 본발주 우선 후보로 두고, 한국에 낼지는 {CHK} 판매율과 한국 시장 가격을 보고 본발주 때 정합니다.",
               ev=CE("up_old")),
    "I4": dict(text=f"{S27} RAW의 트랙탑 모델은 유지하고, 시장 추가 모델의 트랙탑은 시험 물량 상한까지만 넣습니다.", ev=[]),
    "I5": dict(text=f"{S27} 정가를 넣을 때 Jacquard·질감 소재 모델이 17만 원 이상을 받을 이유가 있는지, 기본 후드가 14만 원 미만에 있는지 확인합니다.",
               ev=[E(17, "가격대 경계(만 원)", "pack.internal.axes PRICE_BAND 17~19만"), E(14, "가격대 경계(만 원)", "pack.internal.axes PRICE_BAND <14만")]),
    "I6": dict(text=f"{S27} RAW Wellness 모델 {CNT['wel27']}개는 유지하고, Brushed·Fleece 모델 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.", ev=CE("wel27")),
}
fw_fix = [
    # 12/21 전체 글 읽기 — 27F 선발주가 없는 TR에 맞지 않는 공통 문장·옛 FW 원고(29개안)의 옛 구성안·옛 숫자를 고친다
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 27FW에 유지합니다.",
     "26F·25F 두 해 모두 판매율이 높았던 사양의 27F 모델이 9개 있기 때문에, 이 9개를 본발주 우선 후보로 두고 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 27FW에 유지합니다.",
     "26F·25F 두 해 모두 판매율이 높았던 사양의 27F 모델이 9개 있기 때문에, 이 9개를 본발주 우선 후보로 두고 27F RAW 모델을 27FW에 모두 유지합니다."],
    [", MLB는 그 구성의 모델을 27FW에 더합니다", ", 그 구성의 모델을 27FW에 시험 물량으로 더합니다"],
    ["적기 때문에, 그 구성의 모델을 27FW에 더합니다.", "적기 때문에, 그 구성의 모델을 27FW에 시험 물량으로 더합니다."],
    [", MLB는 이 모델들의 사양을 바꿉니다", ", 이 모델들의 사양을 바꿉니다"],
    ["MLB는 유지하는 27F 모델 중", "유지하는 27F 모델 중"],
    ["MLB는 시장 추가 모델 중", "시장 추가 모델 중"],
    ["MLB는 무신사가 입점 채널이 아니라", "무신사는 MLB 입점 채널이 아니라"],
    ["MLB는 27F RAW 모델", "27F RAW 모델"],
    ["모델 수를 27F 선발주 ", "모델 수를 27F RAW "],
    ["물량 ${VR} ${n0(o.vr)} → ${PL} 제안 <b>${n0(o.vt)}pcs</b>", "물량 <b>본발주 때 결정</b>"],
    ["MLB 26F 판매와 27F 선발주에서 판매율이 높았던", "MLB 26F 판매와 27F RAW에서 판매율이 높았던"],
    ["시험 물량은 27F 선발주 총량에 더합니다.", "시험 물량은 본발주 물량에 더합니다."],
    ["27FW 라이프스타일별 모델 수는 27F 선발주 대비", "27FW 라이프스타일별 모델 수는 27F RAW 대비"],
    ["\"role\": \"MLB 27F 발주\"", "\"role\": \"MLB 27F RAW\""],
    ["27F 선발주 모델의 27FW 물량은 27F 선발주와 같습니다", "27FW 물량은 2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다"],
    ["27FW 컬러 물량 = 27FW 모델 물량", "27F 선발주가 없어 아래 컬러 물량 표는 비어 있고, 본발주 때 다시 계산합니다. 27FW 컬러 물량 = 27FW 모델 물량"],
    ["두 해 모두 높았던 조합 안 컬러 계열 판매율", "두 해 모두 높았던 조합 안 컬러 계열 판매율 — 컬러 단위 2개 이상인 계열이 없어 비어 있습니다"],
    ["는 늘릴 후보로 두되, 27F 선발주가 없어 물량은 본발주 때 정합니다.", "는 본발주 우선 후보로 두되, 27F 선발주가 없어 물량은 본발주 때 정합니다."],
    ["27FW TR은 27F RAW", "27FW 트레이닝 집업은 27F RAW"],
    ["27FW TR 모델은", "27FW 트레이닝 집업 모델은"],
    ["26F TR은 ", "26F 트레이닝 집업은 "],
    ["26F TR 판매량", "26F 트레이닝 집업 판매량"],
    ["26F TR 판매 수량", "26F 트레이닝 집업 판매 수량"],
    # PART 01 — 지금 팩과 다른 옛 숫자
    ["25F 같은 주 1,871pcs보다 58.5% 많습니다", "25F 같은 주 1,616pcs보다 63.2% 많습니다"],
    ["Brushed·Fleece 39.6%", "Brushed·Fleece 41.7%"],
    ["Brushed·Fleece는 39.6%", "Brushed·Fleece는 41.7%"],
    ["Brushed·Fleece 판매율 43.7%", "Brushed·Fleece 판매율 41.7%"],
    ["Brushed·Fleece 41.8%", "Brushed·Fleece 41.7%"],
    ["반면 핏 Slim 안에서 Brushed·Fleece 판매율은 41.8%로 Slim × Double Knit 64.8%의 절반 수준이며,",
     "반면 핏 Slim 안에서도 Brushed 모델 3FTRB0266의 전체 판매율은 45.0%로 Double Knit 모델 3FTRB0164 71.5%보다 낮았으며,"],
    ["TR 평균 53.1%", "TR 평균 53.4%"],
    ["트레이닝 집업 평균 53.1%", "트레이닝 집업 평균 53.4%"],
    ["전체 판매율이 25F 같은 주 76.8%에서", "전체 판매율이 25F 같은 주 78.2%에서"],
    ["라이프스타일 Sportive 판매율이 54.7%로 한국 평균 49.5%보다", "라이프스타일 Sportive 판매율이 55.8%로 한국 평균 49.5%보다"],
    ["판매율 중국 71.1%, 한국 46.0%", "판매율 중국 71.1%, 한국 45.0%"],
    ["대신 신발 콘텐츠 착장에 TR 세트업을", "2027 중국 마케팅 핵심 카테고리에 TR이 없으므로, 신발 콘텐츠 착장에 TR 세트업을"],
    [" 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", ""],
    ["25F 중국 마감 66.5%", "25F 중국 마감 65.2%"],
    ["15.8%p 낮", "16.1%p 낮"],   # 한국 26F 49.5% vs 25F 같은 주 65.6%
    ["3ATRB0164(한국 판매율 53.4%)", "3ATRB0164(한국 판매율 54.0%)"],
    ["27F 물량은 같은 라벨값이라도 지역별 판매율에 따라 다르게 배분합니다.", "27FW 본발주 물량은 같은 라벨값이라도 지역별 판매율을 보고 정합니다."],
    # PART 03 — 옛 구성안을 확정처럼 쓴 문장
    ["27F Street 모델은 사양을 바꿉니다", "27FW는 DNA 기준과 다른 Oldmoney·Wellness 모델 14개의 사양을 바꿉니다"],
    ["27F 제안 5가지 — Wellness 판매율이 Double Knit 63.9%, Rib 32.3%였기 때문에, Wellness는 Double Knit × Slim 2개를 유지하고 Rib 2개를 제외합니다",
     "DNA·회의 항목 5가지를 여섯 가지 자료와 대조했기 때문에, 자료와 일치하는 항목만 27FW 사양 점검에 씁니다"],
    ["3FTRA0174는 26F 1위와 같은 Double Knit로 조직을 바꾸고,", "3FTRA0174는 26F 1위와 같은 Double Knit로 조직을 바꿀지 본발주 전에 정하고,"],
    ["3FTRA0174는 27F RAW 조직이 Brushed Interlock이라 26F와 같은 Double Knit로 바꿉니다", "3FTRA0174는 27F RAW 조직이 Brushed Interlock이라 26F와 같은 Double Knit로 바꿀지 본발주 전에 정합니다"],
    # 부록 — 옛 계산식·옛 결정 번호
    ["원단과 유사 스타일 연결을 확인해야 합니다(결정 D2).", "원단과 유사 스타일 연결을 본발주 전에 확인해야 합니다."],
    ["지역별 배분(Jacquard와 Comfortable × Stand Neck은 중국, Sportive UNISEX 후드는 한국)을 숫자로 점검하려면 지역별 발주 계획이 필요합니다.",
     "지역별 배분을 숫자로 점검하려면 본발주 때 지역별 발주 계획이 필요합니다."],
    ["MD 확인 — 늘린 모델의 깊이: 계산식은 늘린 모델마다 같은 라이프스타일 26F 판매 시즌 모델의 입고 가운데값만큼만 더합니다(중국 Wellness × Slim 5개 → 9개, 중국 Oldmoney × Semi Over 2개 → 5개). ",
     "MD 확인 — 본발주 우선 후보의 깊이: "],
    ["늘린 새 모델이 입고 가운데값만큼 팔린다는 근거는 아직 없습니다.", "그래서 본발주 우선 후보 9개도 모델당 물량은 2027년 3월 26F 마감 판매율을 보고 정합니다."],
    ["27F 기장(LENGTH_NM) ", "27F 기장 "],
    ["중국 지사의 요청 이유(매장·채널)가 자료에 없어, 제외 전에 지사 확인이 필요합니다.", "MD 확인 — 중국 요청 모델: 3FTRA0676과 3ATRA0274는 중국 요청으로 RAW에 들어온 모델이라, 본발주 물량을 정할 때 지사의 요청 이유(매장·채널)를 확인합니다."],
    ["26F Big&Mega Logo(전체 판매율 30.1%)와 여성 Slim × Brushed(3FTRB0266 전체 판매율 45.0%)가 모두 TR 평균 53.4%보다 낮았으므로 사양 변경 여부를 정해야 합니다(MD 확인).",
     "MD 확인 — 판매율이 낮았던 라벨이 남은 모델: 26F Big&Mega Logo(전체 판매율 30.1%)와 여성 Slim × Brushed(3FTRB0266 전체 판매율 45.0%)가 모두 TR 평균 53.4%보다 낮았기 때문에, 27F RAW의 3ATRA0976(Big&Mega Logo × Velboa 하이넥)과 3FTRA0276(여성 Heavy × Slim × Brushed)의 사양 변경 여부를 본발주 전에 정합니다."],
    ["비교 값은 '라벨 조합마다", "라벨 조합 배분의 사후 검증에서 비교 값은 '라벨 조합마다"],
    ["라벨 조합마다 모델 수와 구성에서 제외하는 품번은 맨 위 제안·모델 목록과 같습니다.", "27F RAW 모델은 모두 유지하고, 라벨 조합마다 늘어난 수는 시장 추가 모델입니다."],
    ["2027-03 26F 마감 뒤 27F 발주를 조정하는 단계", "2027-03 26F 마감 뒤 27FW 본발주를 정하는 단계"],
    ["라벨 조합(라이프스타일 × 핏) × 지역마다 26F 입고에서 출발합니다.", "27F 선발주가 없어 이번 27FW 계획에는 쓰지 않은 계산식입니다. 라벨 조합(라이프스타일 × 핏) × 지역마다 26F 입고에서 출발합니다."],
]
from ne_build import check as _nb_check  # noqa: E402
_ie = []
for _k, _b in insight_so.items():
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))

out = dict(stem=STEM, title=f"TR {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="로고 유형",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW Big&Mega Logo 모델 {CNT['hold']}개의 로고를 Small & Medium Logo로 줄일까?", options=["Small & Medium Logo로 줄입니다", "Big&Mega Logo 그대로 둡니다"],
                    recommend="Small & Medium Logo로 줄입니다", why=p5[0]["text"]),
               dict(question=f"{S27} RAW Slim 모델 {fSl['ny_n']}개를 그대로 둘까?", options=["Slim 그대로 두고 품평에서 품·기장 확인", "일부를 Comfortable로 바꿉니다"],
                    recommend="Slim 그대로 두고 품평에서 품·기장 확인", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, {"top_pct": top_pct, "stor_up": stor_up, "chn_share": chn_share, "add_n": add_n, "tk": tk_sum, "tc": tc_sum}, "claims", [(c["key"], c["grade"]) for c in claims])

# ── 12/21 TR FW: 화면 '라벨 조합별 구성' 판(build_site v3_extra가 plan/TR.json을 읽음)을 새 판 구성에 맞춘다 ──
# 옛 점수 구성안(12/13, 39개 → 29개)은 새 판(RAW 39개 모두 유지 + 시장 추가 12개)과 어긋난다. 원본은 history/plan_TR.json.bak_1221_FW_TR.
_pf = ROOT / "plan" / f"{STEM}.json"
_pb = ROOT / "history" / f"plan_{STEM}.json.bak_1221_FW_TR"
if False and _pb.exists():   # 12/22 FW 공통 단계 scripts/ne_fw_plan.py(ne_run_stem.sh)로 옮김 — 18개 품목 모두 같은 방법
    _pl = json.loads(_pb.read_text(encoding="utf-8"))
    _fg = {"Slim": "슬림", "Comfortable": "레귤러", "Semi Over": "여유(세미오버+)", "Over": "여유(세미오버+)"}
    _add = {}
    for a in ADDS:
        k = (a["lifestyle"].split("(")[0], _fg.get(a["fit"], a["fit"]))
        _add[k] = _add.get(k, 0) + a["n"]
    for c in _pl["cells"]:
        c["rec"] = c["now"] + _add.pop((c["lifestyle"], c["fit"]), 0)
    for (ls, fg), n in _add.items():
        _pl["cells"].append({k: None for k in _pl["cells"][0]} | dict(lifestyle=ls, fit=fg, now=0, rec=n, target=n, judged=False, n26=0, market=True))
    _pl["total"] = sum(c["rec"] for c in _pl["cells"])
    _pl["summary"] = dict(keep=_pl["raw_n"], out=0, new=add_n, mod=0)
    _pf.write_text(json.dumps(_pl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("plan cells", [(c["lifestyle"], c["fit"], c["now"], c["rec"]) for c in _pl["cells"]], "total", _pl["total"])
