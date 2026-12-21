"""12/21 새 판 DK(데님 재킷) FW 원고 — ne_write_DR_FW.py(FW 짧은 판 틀)와 ne_write_DK.py(28S 데님 재킷 말)를 합친 판.
28S 원고 생성기(ne_write_DK.py · ne_dk_fix.py → DK_28S)와 따로 돈다. 이 파일은 analysis/new/DK.json 만 쓴다.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그 결과를 반영했는가 → 27FW 방향.
DK FW 사정(12/20 기준 자료에서 읽음, 숫자는 모두 calc·팩·gap·티몰 상품 파일에서 가져온다)
  - 26F 판매 모델 4개(모두 Street · Twill) · 25F 6개 · 27F RAW 9개(Oldmoney 7 · Street 2). 27F 선발주는 한 모델도 없다 → 27FW 물량은 이 페이지에서 정하지 않는다.
  - 라벨 판정 칸이 없다(ne_label_pick: 쓸 칸 없음) → calc singles·combos 가 비어 27F 모델 9개 판정은 모두 '근거 없음'.
  - 26F 판매율 33.6%는 25F 같은 주 32.1%와 비슷하지만, 입고를 67.4% 줄인 결과다(판매량 −65.9%). 판매 대부분이 중국, 한국은 모델 1개.
  - 25F 마감 판매율이 가장 높았던 Oldmoney 모노그램 자카드(2개)는 26F에 빠졌고, 27F RAW는 Oldmoney 7개(JQD 2개)로 되돌렸다.
  - 시장(경쟁사·인스타·RED)은 trucker jacket이 절반 넘는데 MLB 27FW 기본 구성은 Blouson(점퍼형)이 절반 넘는다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=DK python scripts/ne_write_DK_FW.py  →  analysis/new/DK.json
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DK", "DK"
SN = ne_season.get(STEM)
assert SN.fw, "DK FW 원고는 FW 스템에서만 돈다"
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
NY = {s["part_cd"]: s for s in I["styles"]["ny_all"]}
MM = {m["code"]: m for m in M}
RN_ = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}
SUMM = I["summary"]
assert not any(m["pre"] for m in M), "27F 선발주가 들어오면 물량 문장을 다시 써야 합니다"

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

# ── 팩 축(라이프스타일·핏·타입·조직·소재) ─────────
AXI = {a["key"]: i for i, a in enumerate(I["axes"])}


def AXR(key, val):
    return next(r for r in I["axes"][AXI[key]]["rows"] if r["value"] == val)


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(I["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXR(key, val)[field], f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


AXL = {"cy_st": f"{S26A} 판매율", "ly_sw_st": f"{SW} 판매율", "ly_cl_st": f"{S25} 마감 판매율", "cy_n": f"{S26} 모델 수", "ly_n": f"{S25} 모델 수", "ny_n": f"{S27} RAW 모델 수",
       "chn_st": f"{S26} 중국 판매율"}
AXE = lambda key, val, *fs: [AX(key, val, f, AXL[f]) for f in fs]
lsS, lsO = AXR("lifestyle", "Street"), AXR("lifestyle", "Oldmoney")
fOv, fSo, fSl = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Slim")
tTr, tJu, tHo = AXR("TYPE", "Trucker"), AXR("TYPE", "Jumper"), AXR("TYPE", "Hood")
wTw, wJq, wJQD = AXR("WEAVE", "Twill"), AXR("WEAVE", "Jacquard"), AXR("WEAVE", "JQD")
mC, mT = AXR("SLOT1_NM", "C100"), AXR("SLOT1_NM", "Tencel Blend")
assert lsO["cy_n"] == 0 and lsO["ly_cl_st"] > st_cl["ALL"] and wJq["ly_cl_st"] >= lsO["ly_cl_st"], (lsO, wJq)
assert fOv["cy_st"] > st_now["ALL"] > fSo["cy_st"] and mT["cy_st"] < st_now["ALL"] < mC["cy_st"]

# ── 센 수 · 계산 ───────────────────────────────────────────────
by_ls = lambda v: [m for m in M if m["lifestyle"] == v]
old27, st27 = by_ls("Oldmoney"), by_ls("Street")
wom27 = [m for m in M if m["code"].startswith("3F")]
jqd27 = [c for c, s in NY.items() if (s.get("labels") or {}).get("WEAVE") == "JQD"]
tcl27 = [c for c, s in NY.items() if (s.get("labels") or {}).get("SLOT1_NM") == "Tencel Blend"]
assert all(MM[c]["lifestyle"] == "Oldmoney" for c in jqd27) and len(tcl27) == 1
CNT = {"n27": len(M), "cut": sum(m["verdict"] == "제외 후보" for m in M), "nob": sum(m["verdict"] == "근거 없음" for m in M), "pre": 0,
       "old27": len(old27), "st27": len(st27), "wom27": len(wom27), "jqd27": len(jqd27), "up": 0, "hold": 0, "shift": 0,
       "change": len(PL["change"]), "none": 0}
CNT["nopre"] = CNT["n27"] - CNT["pre"]
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "nob": "근거 없음 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "old27": f"{S27} RAW Oldmoney 모델 수", "st27": f"{S27} RAW Street 모델 수", "wom27": f"{S27} RAW 여성 모델 수", "jqd27": f"{S27} RAW JQD 모델 수",
      "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "shift": "지역 재배정 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} RAW가 없는 모델 수", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
ONE = E(1, "모델 1개", "센 수")

TRK, WRK, WHD, VAR = "3ADKM0364", "3ADKV0264", "3FDKV0264", "3ADKV0164"
FUR, TCL = "3ADKA0176", tcl27[0]
stor_cy, stor_sw = SM("TTL", "cy", "stor"), SM("TTL", "ly_same_week", "stor")
stor_dn = round((1 - stor_cy / stor_sw) * 100, 1)
STORE = [SE("TTL", "cy.stor", f"{S26} 입고(pcs)"), SE("TTL", "ly_same_week.stor", f"{SW} 입고(pcs)"), E(stor_dn, f"{S26} 입고가 {SW}보다 적은 비율(%)", f"계산: 1 − {S26} 입고 ÷ {SW} 입고")]
chn_share = round(SM("CHN", "cy", "sale") / SM("TTL", "cy", "sale") * 100, 1)
CHSE = E(chn_share, f"{S26} 데님 재킷 판매 중 중국 비중(%)", "계산: summary.CHN.cy.sale ÷ summary.TTL.cy.sale")
kor_stor = SM("KOR", "cy", "stor")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 데님 재킷(DK) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"전체 판매율은 {SW}와 비슷하지만 {S26} 판매량은 {SW}보다 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% 적습니다. {S26} 입고가 {SW}보다 {f1(stor_dn)}% 적었기 때문입니다. "
                     f"{S26} 판매 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다. "
                     "DK는 모델이 적고 판정에 쓸 라벨 칸이 없어, 컬럼별 라벨 판정 대신 라이프스타일·핏·디자인 타입·소재와 모델별 판매율, 시장 비교를 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + STORE + [R("own.n26", f"{S26} DK 판매 모델 수"), R("own.n25", f"{S25} DK 모델 수"), R("own.n27", f"{S27} RAW 모델 수")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 {S25} 마감 판매율과 바로 비교하지 않고, 팩에 있는 {SW} 판매율과 비교했습니다. "
                      f"{S26} 판매 모델이 적어 라이프스타일·핏·디자인 타입·소재 값과 모델별 판매율을 DK 평균과 비교했고, 모델 1~2개의 결과는 신호로만 적었습니다. "
                      f"{S27} RAW 모델은 라벨 판정 칸이 없어 모두 '근거 없음'으로 판정됐습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · Oldmoney는 {S26}에 빠짐",
         text=f"{S26} 판매 모델 {lsS['cy_n']}개는 모두 Street였고, Oldmoney 모델은 {lsO['cy_n']}개였습니다. {S25}에는 Oldmoney 모델 {lsO['ly_n']}개가 있었고, {S25} 마감 판매율은 Oldmoney {f1(lsO['ly_cl_st'])}%, Street {f1(lsS['ly_cl_st'])}%로 "
              f"Oldmoney가 {S25} 평균 {f1(st_cl['ALL'])}%보다 높았습니다. {S25} Oldmoney 모델은 모두 조직 Jacquard·그래픽 Monogram이었습니다. {S27} RAW는 Oldmoney {lsO['ny_n']}개, Street {lsS['ny_n']}개입니다.",
         ev=AXE("lifestyle", "Street", "cy_n", "ly_cl_st", "ny_n") + AXE("lifestyle", "Oldmoney", "cy_n", "ly_n", "ly_cl_st", "ny_n") + [cl_ev[0]]),
    dict(tag="핏 · Over가 Semi Over보다 높음",
         text=f"Over 모델 {fOv['cy_n']}개의 {S26A} 판매율은 {f1(fOv['cy_st'])}%로 DK 평균 {f1(st_now['ALL'])}%보다 높았고, Semi Over 모델 {fSo['cy_n']}개는 {f1(fSo['cy_st'])}%였습니다. "
              f"{S25} 모델 {fOv['ly_n']}개는 모두 Over였습니다. {S27} RAW는 Over {fOv['ny_n']}개, Semi Over {fSo['ny_n']}개, Slim {fSl['ny_n']}개입니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ly_n", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Slim", "ny_n") + [now_ev[0]]),
    dict(tag="디자인 타입 · Trucker가 판매율 1위",
         text=f"Trucker 모델 {tTr['cy_n']}개({nm26(TRK)})의 {S26A} 판매율은 {f1(tTr['cy_st'])}%로 {S26} 모델 가운데 가장 높았고, {S25} Trucker 모델 {tTr['ly_n']}개의 마감 판매율은 {f1(tTr['ly_cl_st'])}%였습니다. "
              f"{S27} RAW는 Trucker {tTr['ny_n']}개, Jumper(점퍼형) {tJu['ny_n']}개입니다. Jumper는 {S26}·{S25} 모두 판매 이력이 없는 타입입니다.",
         ev=AXE("TYPE", "Trucker", "cy_n", "cy_st", "ly_n", "ly_cl_st", "ny_n") + AXE("TYPE", "Jumper", "ny_n")),
    dict(tag="소재 · Tencel Blend가 C100보다 낮음",
         text=f"소재 Tencel Blend 모델 {mT['cy_n']}개의 {S26A} 판매율은 {f1(mT['cy_st'])}%로 C100 모델 {mC['cy_n']}개의 {f1(mC['cy_st'])}%보다 낮았습니다. "
              f"Tencel Blend 2개는 여성 후드 자켓과 바시티 자켓으로, 둘 다 {S26}에 늦게 나온 모델입니다. {S27} RAW Tencel Blend 모델은 {nm27(TCL)} {len(tcl27)}개입니다.",
         ev=AXE("SLOT1_NM", "Tencel Blend", "cy_n", "cy_st", "ny_n") + AXE("SLOT1_NM", "C100", "cy_n", "cy_st") + [E(len(tcl27), f"{S27} RAW Tencel Blend 모델 수", "센 수")]),
    dict(tag="중국 · 판매의 대부분",
         text=f"{S26} 데님 재킷 판매의 {f1(chn_share)}%가 중국에서 나왔습니다. 중국 판매율 1위는 {nm26(TRK)} {f1(CY[TRK]['chn_st'])}%였고, "
              f"가장 낮은 모델은 {nm26(VAR)} {f1(CY[VAR]['chn_st'])}%(중국 평균 {f1(st_now['CHN'])}%)였습니다.",
         ev=[CHSE, S26E(TRK, "chn_st", f"{S26} 중국 판매율"), S26E(VAR, "chn_st", f"{S26} 중국 판매율"), now_ev[2], E(1, "판매율 순위 1위", "순위")]),
    dict(tag="한국 · 모델 1개",
         text=f"한국 {S26} 데님 재킷은 {nm26(WHD)} 1개, 입고 {n0(kor_stor)}pcs였고 한국 판매율은 {f1(st_now['KOR'])}%({SW} {f1(st_sw['KOR'])}%)였습니다. "
              f"모델 1개의 결과라 한국 판단은 신호로만 봅니다.",
         ev=[ONE, SE("KOR", "cy.stor", f"{S26} 입고(pcs)"), now_ev[1], sw_ev[1]]),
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
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 Street × Over 모델 {CV('Street','Over','n_cy')}개의 {S26} 판매율이 {f1(CV('Street','Over','st_cy'))}%, Street × Semi Over 모델 {CV('Street','Semi Over','n_cy')}개가 {f1(CV('Street','Semi Over','st_cy'))}%였습니다. "
                       f"{S27} RAW에는 Street × Over 모델이 {CV('Street','Over','n_base')}개이고, Oldmoney × Over {CV('Oldmoney','Over','n_base')}개, Oldmoney × Semi Over {CV('Oldmoney','Semi Over','n_base')}개, "
                       f"Oldmoney × Slim {CV('Oldmoney','Slim','n_base')}개는 {S26} 판매가 없는 칸입니다.",
                  ev=[CEL("Street", "Over", "n_cy", f"{S26} 모델 수"), CEL("Street", "Over", "st_cy", f"{S26} 판매율"), CEL("Street", "Semi Over", "n_cy", f"{S26} 모델 수"),
                      CEL("Street", "Semi Over", "st_cy", f"{S26} 판매율"), CEL("Street", "Over", "n_base", f"{S27} RAW 모델 수"), CEL("Oldmoney", "Over", "n_base", f"{S27} RAW 모델 수"),
                      CEL("Oldmoney", "Semi Over", "n_base", f"{S27} RAW 모델 수"), CEL("Oldmoney", "Slim", "n_base", f"{S27} RAW 모델 수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 데님 재킷 묶음이 없어 상품 파일에서 상품명 키워드로 직접 센다(MLB 상품 제외).
TMF = f"research/ne/tmall_DK_{S26}_products.json"
TMR = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"빈티지": r"复古|美式", "워싱": r"水洗|做旧", "칼라": r"翻领", "루즈": r"宽松|oversize|廓形", "크롭": r"短款", "여성": r"女", "남성": r"男"}
TKN = {"빈티지": "빈티지(复古·美式)", "워싱": "워싱(水洗·做旧)", "칼라": "칼라(翻领)", "루즈": "루즈 핏(宽松)", "크롭": "크롭(短款)", "여성": "여성(女)", "남성": "남성(男)"}
TK = {}
for k, rx in TKW.items():
    _m = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    _q = sum(r["sale_qty"] for r in _m)
    TK[k] = dict(n=len(_m), n_pct=round(len(_m) * 100 / len(TMR), 1), qty_pct=round(_q * 100 / TM_TOT, 1), per_vs_all=round((_q / len(_m)) / TM_PER * 100) if _m else None)
TMREF = f"{TMF} (MLB 제외 계산)"
TE = lambda k, f, lb: E(TK[k][f], f"티몰 {TKN[k]} · {lb}", TMREF)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])
tm_v = next(r for r in TOPS if re.search(TKW["빈티지"], r["product_name"]) and re.search(TKW["워싱"], r["product_name"]))
tm_c = next(r for r in TOPS if re.search(TKW["크롭"], r["product_name"]))
assert TK["빈티지"]["per_vs_all"] > 100 and TK["워싱"]["per_vs_all"] > 100 and TK["크롭"]["per_vs_all"] < 100

mu, ig, br, rd = MK["musinsa"], MK["insta"], MK["brands"], MK["red"]["season"]
MKW = lambda pfx: next(k for k in mu["kw"] if k.startswith(pfx))
MU_ = lambda pfx: R(f"market.musinsa.kw.{MKW(pfx)}", f"무신사 랭킹 {MKW(pfx)} 상품 수")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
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
TRJ, BLJ = GA["design"]["trucker jacket"], GA["design"]["Blouson Jacket"]
mcat = mu["category"]

p2 = [
    dict(src="티몰", title="티몰 데님 재킷 신상은 빈티지·워싱 상품이 평균보다 많이 팔렸고, 크롭 상품은 평균보다 적게 팔렸습니다",
         saw=f"丰潮 API로 {S26} 판매 기간 티몰 데님 재킷 신상 판매량 상위 {n0(len(TMR))}개(MLB 제외, 판매량 {n0(TM_TOT)}개)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 {TKN['빈티지']} {TK['빈티지']['per_vs_all']}, {TKN['남성']} {TK['남성']['per_vs_all']}, {TKN['워싱']} {TK['워싱']['per_vs_all']}, {TKN['칼라']} {TK['칼라']['per_vs_all']}이었고, "
             f"{TKN['루즈']} {TK['루즈']['per_vs_all']}, {TKN['여성']} {TK['여성']['per_vs_all']}, {TKN['크롭']} {TK['크롭']['per_vs_all']}로 평균보다 적었습니다. "
             f"여성 상품은 상품 수의 {f1(TK['여성']['n_pct'])}%, 판매량의 {f1(TK['여성']['qty_pct'])}%였습니다.",
         compare=f"빈티지·워싱 상품이 많이 팔린 결과는 MLB {S26} 데미지드 워싱 모노그램 Trucker({TRK})가 중국 판매율 1위였던 결과와 같은 쪽입니다. "
                 f"크롭 상품의 상품당 판매량이 평균보다 적은 결과는 MLB {S26} 여성 크롭 후드 자켓({WHD}) 판매율({f1(CY[WHD]['st'])}%)이 낮았던 결과와 같은 쪽입니다.",
         use=f"중국 {PLAN} 시장 추가 모델 중 여성 크롭 trucker는 시험 물량 상한 안에서만 넣습니다.",
         ev=[E(len(TMR), "티몰 데님 재킷 상품 수(MLB 제외)", TMREF), E(TM_TOT, "티몰 데님 재킷 판매량", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in TKW] + [TE("여성", "n_pct", "상품 수 비중(%)"), TE("여성", "qty_pct", "판매량 비중(%)"),
                                                                                   S26E(WHD, "st", f"{S26} 판매율")],
         imgs=[timg(tm_v), timg(tm_c)], verdict={"Trucker": "자료 없음", "Over": "다름", "Jacquard": "자료 없음", "Crop": "다름"}),
    dict(src="무신사", title="무신사 데님 재킷 랭킹은 트러커 재킷이 대부분이었고, 상품명에는 워싱이 가장 많았습니다",
         saw=f"무신사 데님 재킷 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})의 무신사 카테고리는 트러커 재킷이 {f1(mcat['트러커 재킷'])}%였습니다. "
             f"사진 라벨이 붙은 상품 중 trucker jacket은 {mu['design']['trucker jacket']['n']}개(가운데 가격 {n0(mu['design']['trucker jacket']['price_med'])}원)였습니다. "
             f"상품명 키워드는 워싱이 {mu['kw'][MKW('워싱')]}개, 크롭이 {mu['kw'][MKW('크롭')]}개였고, 자카드는 {mu['kw'][MKW('Jacquard')]}개였습니다.",
         compare=f"트러커 재킷이 대부분인 결과는 MLB {S26} Trucker 판매율({f1(tTr['cy_st'])}%)이 가장 높았던 결과와 같은 쪽입니다. 자카드 상품이 랭킹에 없는 결과는 MLB가 모노그램 자카드로 다른 브랜드와 구분될 수 있다는 뜻이기도 합니다. "
                 "MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 수요의 참고로만 씁니다.",
         use=f"{PLAN} 한국 본발주는 Trucker 모델부터 정합니다.",
         ev=[R("market.musinsa.n", "무신사 데님 재킷 수"), R("market.musinsa.category.트러커 재킷", "무신사 트러커 재킷 카테고리 비중(%)"), R("market.musinsa.design.trucker jacket.n", "trucker jacket 상품 수"),
             R("market.musinsa.design.trucker jacket.price_med", "trucker jacket 가운데 가격(원)"), MU_("워싱"), MU_("크롭"), MU_("Jacquard"), AX("TYPE", "Trucker", "cy_st", f"{S26} 판매율")],
         verdict={"Trucker": "같음", "Jacquard": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 데님 재킷 후기는 핏·사이즈 이야기가 절반을 넘었습니다",
         saw=f"무신사 데님 재킷 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 가성비·가격이 {f1(rv['가성비·가격']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"핏 이야기가 가장 많은 결과는 MLB {S27} RAW에 {S26} 판매 이력이 없는 Semi Over·Slim 모델이 있다는 점을 품평에서 확인해야 한다는 뜻입니다.",
         use=f"{PLAN} 품평에서 Semi Over·Slim 모델의 어깨·품 크기를 {S26} Over 모델과 나란히 비교합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "가성비·가격", "기장")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"Over": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 데님 재킷은 trucker jacket이 절반을 넘었고, 핏은 여유 핏이 레귤러보다 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 재킷 {n0(br['n'])}개 중 Oldmoney(Premium) 브랜드 상품이 {n0(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['n'])}개, Feminine 브랜드 상품이 {n0(br['by_lifestyle']['Feminine']['n'])}개였습니다. "
             f"디자인은 trucker jacket {f1(GM('design', 'trucker jacket', '경쟁사'))}%, Blouson Jacket {f1(GM('design', 'Blouson Jacket', '경쟁사'))}%였고, "
             f"핏은 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%, 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 기장은 숏 {f1(GM('len', '숏(엉덩이)', '경쟁사'))}%, 크롭 {f1(GM('len', '크롭(허리선)', '경쟁사'))}%였습니다. "
             f"상품명으로는 크롭 {f1(br['kw'][BK('크롭')]['pct'])}%, 워싱 {f1(br['kw'][BK('워싱')]['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 trucker jacket이 {f1(TRJ['mlb28'])}%, Blouson Jacket이 {f1(BLJ['mlb28'])}%라 경쟁사와 반대입니다. "
                 f"레귤러 핏은 MLB {PLAN} 기본 구성에 {f1(GA['fit']['레귤러']['mlb28'])}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Street(WOMEN'S) Comfortable(레귤러) 크롭 trucker와 Street(UNISEX) Over 숏 기장 모델로 계산합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).n", "경쟁사 Oldmoney 상품 수"),
             R("market.brands.by_lifestyle.Feminine.n", "경쟁사 Feminine 상품 수"),
             GE("design", "trucker jacket", "경쟁사", "경쟁사 trucker jacket 비중(%)"), GE("design", "Blouson Jacket", "경쟁사", "경쟁사 Blouson Jacket 비중(%)"),
             GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"),
             GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), BR_("크롭"), BR_("워싱"),
             G28("design", "trucker jacket", f"MLB {PLAN} trucker jacket 비중(%)"), G28("design", "Blouson Jacket", f"MLB {PLAN} Blouson Jacket 비중(%)"), G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)")],
         verdict={"Trucker": "같음", "Over": "같음", "Jacquard": "자료 없음", "Crop": "같음"}),
    dict(src="인스타", title="인스타 데님 재킷 착장은 trucker jacket이 절반을 넘었고, 여유 핏이 8할이었습니다",
         saw=f"인스타 {S26} 기간 데님 재킷 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨 게시물에서 trucker jacket은 {f1(ig['design']['dist']['trucker jacket'])}%, "
             f"Zip-front Jacket은 {f1(ig['design']['dist']['Zip-front Jacket'])}%였습니다. 핏 라벨 게시물에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였고, "
             f"기장은 숏 {f1(ig['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"여유 핏이 대부분인 결과는 MLB {S26} Over 모델 판매율({f1(fOv['cy_st'])}%)이 Semi Over({f1(fSo['cy_st'])}%)보다 높았던 결과와 같은 쪽입니다.",
         use=f"{PLAN} Semi Over·Slim 모델은 품평에서 여유 핏으로 보이는지 확인합니다.",
         ev=[R("market.insta.season_posts", "인스타 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.dist.trucker jacket", "trucker jacket 비중(%)"),
             R("market.insta.design.dist.Zip-front Jacket", "Zip-front Jacket 비중(%)"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"),
             R("market.insta.len.dist.숏(엉덩이)", "숏 기장 비중(%)"), R("market.insta.len.dist.크롭(허리선)", "크롭 기장 비중(%)")] + AXE("FIT_INFO1", "Over", "cy_st") + AXE("FIT_INFO1", "Semi Over", "cy_st"),
         verdict={"Trucker": "같음", "Over": "같음", "Crop": "같음"}),
    dict(src="RED", title="RED 데님 재킷 착장은 trucker jacket이 7할에 가까웠고, 레오파드 패턴 게시물도 있었습니다",
         saw=f"샤오훙수(RED) {S26} 기간 데님 재킷 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 trucker jacket은 {f1(rd['design']['dist']['trucker jacket'])}%였고, "
             f"핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"패턴 라벨 게시물 {rd['pattern']['labeled_posts']}건 중 leopard는 {f1(rd['pattern']['dist']['leopard'])}%였고, 컬러는 blue {f1(rd['color']['dist']['blue'])}%, navy {f1(rd['color']['dist']['navy'])}%였습니다.",
         compare=f"trucker jacket이 많은 결과는 MLB {S26} Trucker가 중국 판매율 1위였던 결과와 같습니다. 레오파드 게시물은 {S27} RAW 여성 레오파드 데님 자켓(3FDKS0274)과 같은 쪽이지만 게시물이 적어 신호로 봅니다.",
         use=f"중국 {PLAN} 본발주는 Trucker 모델부터 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.trucker jacket", "RED trucker jacket 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)"),
             R("market.red.season.pattern.labeled_posts", "RED 패턴 라벨 게시물 수"), R("market.red.season.pattern.dist.leopard", "RED leopard 비중(%)"),
             R("market.red.season.color.dist.blue", "RED blue 비중(%)"), R("market.red.season.color.dist.navy", "RED navy 비중(%)")],
         verdict={"Trucker": "같음", "Over": "같음", "Crop": "같음"}),
    dict(src="네이버", title="네이버 '데님재킷'·'청자켓'·'트러커자켓' 검색량은 줄었고, 브랜드 이름이 붙은 '리바이스청자켓'은 늘었습니다",
         saw=f"{S26} 판매 기간({md(PK['naver_kwd']['window']['cy'][0])}~{md(PK['naver_kwd']['window']['cy'][1])}) 네이버 검색량은 '데님재킷' {n0(NV[NVI['데님재킷']]['cy'])}회(전년 같은 기간 대비 {NV[NVI['데님재킷']]['yoy']}%), "
             f"'청자켓' {n0(NV[NVI['청자켓']]['cy'])}회({NV[NVI['청자켓']]['yoy']}%), '트러커자켓' {n0(NV[NVI['트러커자켓']]['cy'])}회({NV[NVI['트러커자켓']]['yoy']}%)였고, "
             f"'리바이스청자켓'은 {n0(NV[NVI['리바이스청자켓']]['cy'])}회(+{NV[NVI['리바이스청자켓']]['yoy']}%)였습니다(키워드마다 따로 비교).",
         compare=f"한국 데님 재킷 검색량이 줄었고, MLB 한국 {S26} 판매량도 {SW}보다 {f1(abs(yoy['KOR']))}% 적었습니다. 한국 판매율은 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮습니다.",
         use=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정합니다.",
         ev=[NVE("데님재킷", "cy", "검색량"), NVE("데님재킷", "yoy", "전년 대비(%)"), NVE("청자켓", "cy", "검색량"), NVE("청자켓", "yoy", "전년 대비(%)"), NVE("트러커자켓", "cy", "검색량"),
             NVE("트러커자켓", "yoy", "전년 대비(%)"), NVE("리바이스청자켓", "cy", "검색량"), NVE("리바이스청자켓", "yoy", "전년 대비(%)"), yoy_ev[1], now_ev[1], sw_ev[1]],
         verdict={}),
]

claims = [
    dict(key="Trucker", claim="데님 재킷은 trucker jacket이 시장 주력이고 MLB에서도 잘 팔린다", own=f"{S26} Trucker 모델 1개 {f1(tTr['cy_st'])}%로 1위, {S25} Trucker 마감 {f1(tTr['ly_cl_st'])}%",
         action=f"{PLAN} 본발주는 {S27} RAW Trucker 모델 {tTr['ny_n']}개부터 정하고, Jumper 모델 {tJu['ny_n']}개는 품평에서 확인"),
    dict(key="Over", claim="데님 재킷은 여유(Over) 핏이 팔린다", own=f"{S26} Over {f1(fOv['cy_st'])}%·Semi Over {f1(fSo['cy_st'])}%, {S25} 모델은 모두 Over",
         action=f"{S27} RAW Semi Over {fSo['ny_n']}개·Slim {fSl['ny_n']}개는 품평에서 여유 핏으로 보이는지 확인"),
    dict(key="Jacquard", claim="Oldmoney 모노그램 자카드 데님 재킷이 잘 팔린다", own=f"{S25} Oldmoney Jacquard 모델 {wJq['ly_n']}개 마감 {f1(wJq['ly_cl_st'])}%({S25} 평균 {f1(st_cl['ALL'])}%), {S26} 모델 없음",
         action=f"{S27} RAW JQD 모델 {len(jqd27)}개 유지"),
    dict(key="Crop", claim="여성 크롭 데님 재킷이 시장에 많다", own=f"{S26} 여성 크롭 후드 자켓 1개 {f1(CY[WHD]['st'])}%(DK 평균보다 낮음)",
         action="시장 추가 Street(WOMEN'S) 크롭 trucker는 시험 물량 상한 안에서만 넣음"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same, diff = sum(v == "같음" for v in vs.values()), sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")
claims[2]["grade"] = "조건부(자사 판매만)"   # 시장 자료에 자카드 판매 근거가 없어 25F 자사 판매만
claims[3]["grade"] = "엇갈림"   # 경쟁사·인스타·RED는 크롭이 많지만 티몰 크롭 상품당 판매량과 MLB 26F 크롭 판매율은 낮음

# ── PART 4 구성 ─────────────────────────────────────────────────
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total27"], mv["CHN"]["total27"]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 라벨 판정 칸이 없어 모두 '근거 없음'으로 판정됐고, 제외 후보와 확대 후보는 없습니다. "
                     f"그래서 {PLAN}에는 {S27} RAW 모델 {CNT['n27']}개를 모두 추천합니다. 라이프스타일로는 Oldmoney {CNT['old27']}개, Street {CNT['st27']}개입니다.",
                ev=CE("n27", "old27", "st27"))
p4_qty = dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없습니다(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs). 옮길 제외 후보도 없어 이 페이지에서 정하는 물량은 없고, "
                   f"{PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + CE("n27"))
GDEF = [
    ("Oldmoney 모노그램 자카드·Trucker 데님 재킷", old27,
     f"{S26}에는 Oldmoney 모델이 없었고, {S25} Oldmoney 모델 {lsO['ly_n']}개의 마감 판매율은 {f1(lsO['ly_cl_st'])}%로 {S25} 평균 {f1(st_cl['ALL'])}%보다 높았습니다. "
     f"{S27} RAW Oldmoney {CNT['old27']}개 중 JQD 모델이 {len(jqd27)}개입니다.",
     AXE("lifestyle", "Oldmoney", "ly_n", "ly_cl_st") + [cl_ev[0], E(len(jqd27), f"{S27} RAW JQD 모델 수", "센 수")] + CE("old27"), []),
    ("Street 여성 데님 재킷", st27,
     f"Street 모델의 {S26A} 판매율은 {f1(lsS['cy_st'])}%였고, 데미지드 모노그램 Trucker({TRK})가 {f1(CY[TRK]['st'])}%, 여성 바시티 후드 자켓({WHD})이 {f1(CY[WHD]['st'])}%였습니다. "
     f"{S27} RAW Street {CNT['st27']}개는 모두 여성 모델입니다.",
     AXE("lifestyle", "Street", "cy_st") + [S26E(TRK, "st", f"{S26} 판매율"), S26E(WHD, "st", f"{S26} 판매율")] + CE("st27"), [TRK, WRK, WHD, VAR]),
]
assert all(m["code"].startswith("3F") for m in st27)
rec_groups = []
for title, mm, why, wev, ev26 in GDEF:
    if not mm:
        continue
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)"), E(sum(1 for m in mm if m["pre"]), f"이 묶음 중 {BORD} 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 후보이고, 물량은 {CHK} 판매율을 보고 정합니다."
    rec_groups.append(dict(title=title, region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 아래 묶음은 {S25} 마감 판매율이 더 높았던 Oldmoney, Street 순서로 놓았습니다.",
                 ev=CE("judged", "cut", "rec"))
cut_note = dict(text=f"제외 후보는 없습니다(제외 후보 {CNT['cut']}개). {S27} RAW 모델에 {BORD}가 없어 옮길 물량도 없습니다.", ev=CE("cut"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")
MKC = CO["market"]
assert all(v["verdict"] != "확실" for r in ("KOR", "CHN") for v in CO["region"][r]["fam"].values())
color_blocks = [
    dict(tag="black · 중국 판매율이 navy보다 높음",
         text=f"중국 black 컬러 단위(스타일 × 컬러) {FV('CHN','black','n')}개의 판매율은 {f1(FV('CHN','black','st'))}%로 중국 컬러 단위 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았고, "
              f"navy {FV('CHN','navy','n')}개는 {f1(FV('CHN','navy','st'))}%였습니다. 그런데 {S25} navy는 중국 마감 판매율이 {f1(FV('CHN','navy','ly_st'))}%로 높았고 {S25} black은 없어, 두 해 같은 쪽으로 확인된 컬러 계열은 없습니다.",
         ev=[FR("CHN", "black", "n", "컬러 단위 수"), FR("CHN", "black", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균"),
             FR("CHN", "navy", "n", "컬러 단위 수"), FR("CHN", "navy", "st", f"{S26} 판매율"), FR("CHN", "navy", "ly_st", f"{S25} 마감 판매율")]),
    dict(tag="시장 컬러",
         text=f"시장에서는 blue가 가장 많았습니다. 경쟁사 데님 재킷 {n0(MKC['competitors']['all']['n'])}개 중 blue {MKC['competitors']['all']['dist']['blue']}%, black {MKC['competitors']['all']['dist']['black']}%, navy {MKC['competitors']['all']['dist']['navy']}%였고, "
              f"무신사 데님 재킷은 black {MKC['musinsa']['dist']['black']}%, blue {MKC['musinsa']['dist']['blue']}%, navy {MKC['musinsa']['dist']['navy']}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("blue", "black", "navy")] +
            [E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "blue", "navy")]),
    dict(tag=f"{PLAN} 컬러",
         text=f"{BORD}가 없어 {S27} 컬러 발주 비중도 아직 없습니다. 두 해 모두 확인된 컬러 계열이 없어, {PLAN} 컬러는 {CHK} 컬러별 판매율을 보고 본발주 때 정합니다.",
         ev=[], nocheck=True),
]
top_color = dict(text=f"중국 black 컬러 단위의 {S26} 판매율이 {f1(FV('CHN','black','st'))}%로 navy {f1(FV('CHN','navy','st'))}%보다 높았지만 {S25} navy 마감 판매율은 {f1(FV('CHN','navy','ly_st'))}%로 높았기 때문에, "
                      f"{PLAN} 본발주 컬러는 {CHK} 컬러별 판매율을 보고 정합니다.",
                 ev=[FR("CHN", "black", "st", f"{S26} 판매율"), FR("CHN", "navy", "st", f"{S26} 판매율"), FR("CHN", "navy", "ly_st", f"{S25} 마감 판매율")])

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
iw, aw = ADD["Street(WOMEN'S)"]
iu, au = ADD["Street(UNISEX)"]
add_n = sum(a["n"] for a in ADDS)
assert trial_k(au) == 0 and trial_k(aw) > 0

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 데님 재킷 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%와 비슷하지만 입고가 {f1(stor_dn)}% 줄어 판매량은 {f1(abs(yoy['ALL']))}% 적었기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 모두 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + yoy_ev[:1] + STORE[2:] + CE("rec")),
    dict(text=f"{S25} Oldmoney 모노그램 자카드 모델 {lsO['ly_n']}개의 마감 판매율이 {f1(lsO['ly_cl_st'])}%로 {S25} 평균 {f1(st_cl['ALL'])}%보다 높았는데 {S26}에는 Oldmoney 모델이 없었기 때문에, "
              f"{S27} RAW Oldmoney 모델 {CNT['old27']}개(JQD {len(jqd27)}개)를 {PLAN}에 그대로 둡니다.",
         ev=AXE("lifestyle", "Oldmoney", "ly_n", "ly_cl_st", "cy_n") + [cl_ev[0], E(len(jqd27), f"{S27} RAW JQD 모델 수", "센 수")] + CE("old27")),
    dict(text=f"경쟁사·인스타·RED에서 trucker jacket 비중이 {f1(GM('design', 'trucker jacket', '경쟁사'))}%·{f1(GM('design', 'trucker jacket', '인스타'))}%·{f1(GM('design', 'trucker jacket', 'RED'))}%이고 MLB {S26} Trucker 판매율도 {f1(tTr['cy_st'])}%로 가장 높았기 때문에, "
              f"{PLAN} 본발주는 {S27} RAW Trucker 모델 {tTr['ny_n']}개부터 정하고, 판매 이력이 없는 Jumper(점퍼형) {tJu['ny_n']}개는 품평에서 확인합니다.",
         ev=[GE("design", "trucker jacket", s, f"{s} trucker jacket 비중(%)") for s in ("경쟁사", "인스타", "RED")] + AXE("TYPE", "Trucker", "cy_st", "ny_n") + AXE("TYPE", "Jumper", "ny_n")),
    top_color,
    dict(text=f"{S26} Semi Over 모델 판매율이 {f1(fSo['cy_st'])}%로 Over {f1(fOv['cy_st'])}%보다 낮았는데 {S27} RAW에는 Semi Over {fSo['ny_n']}개·Slim {fSl['ny_n']}개가 있기 때문에, 품평에서 이 모델들이 여유 핏으로 보이는지 {S26} Over 모델과 나란히 확인합니다.",
         ev=AXE("FIT_INFO1", "Semi Over", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "cy_st") + AXE("FIT_INFO1", "Slim", "ny_n")),
]
p5 = [
    dict(text=f"시장 추가 계산은 모델 {add_n}개를 냈습니다. 시험 물량 상한은 Street(WOMEN'S) × Comfortable 크롭 trucker {aw['n']}개가 한국 {n0(trial_k(aw))}pcs·중국 {n0(trial_c(aw))}pcs, "
              f"Street(UNISEX) × Over 숏 기장 모델 {au['n']}개가 중국 {n0(trial_c(au))}pcs입니다. 상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {BORD}에 더하지 않은 별도 상한입니다. "
              f"여성 크롭은 경쟁사·인스타·RED에는 많지만 티몰 크롭 상품의 상품당 판매량({TK['크롭']['per_vs_all']})이 평균 100보다 적고 MLB {S26} 여성 크롭 후드 자켓 판매율도 {f1(CY[WHD]['st'])}%로 낮았습니다. "
              f"시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=[E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), AEV(iw, "n", "Street(WOMEN'S) 시장 추가 모델 수"), AEV(iw, "trial.KOR.total", "Street(WOMEN'S) 한국 시험 물량 상한(pcs)"),
             AEV(iw, "trial.CHN.total", "Street(WOMEN'S) 중국 시험 물량 상한(pcs)"), AEV(iu, "n", "Street(UNISEX) 시장 추가 모델 수"), AEV(iu, "trial.CHN.total", "Street(UNISEX) 중국 시험 물량 상한(pcs)"),
             E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), TE("크롭", "per_vs_all", "상품당 판매량(전체 평균 100)"), E(100, "상품당 판매량 기준값(전체 평균)", "정의"),
             S26E(WHD, "st", f"{S26} 판매율"), E(1, "줄일 때 모델 수", "결정 대안")]),
    dict(text=f"소재 Tencel Blend 모델 {mT['cy_n']}개의 {S26} 판매율은 {f1(mT['cy_st'])}%로 C100 {f1(mC['cy_st'])}%보다 낮았습니다. 다만 두 모델 모두 늦게 나왔고 {S25}에는 Tencel Blend가 없어 마감 비교가 안 됩니다. "
              f"{S27} RAW의 Tencel Blend 모델 {nm27(TCL)}는 소재를 C100으로 바꿀지 {CHK} 판매율을 보고 정합니다.",
         ev=AXE("SLOT1_NM", "Tencel Blend", "cy_n", "cy_st") + AXE("SLOT1_NM", "C100", "cy_st")),
    dict(text=f"한국 {S26} 데님 재킷은 모델 1개(입고 {n0(kor_stor)}pcs)라, 한국 모델 수와 물량은 {CHK} 한국 판매율을 보고 본발주 때 정합니다.",
         ev=[ONE, SE("KOR", "cy.stor", f"{S26} 입고(pcs)")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없고, 라벨 판정 칸이 없어 모두 '근거 없음'입니다. 주간 갱신에서 {BORD}가 들어오거나 RAW 모델이 바뀌면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27")),
]
rules = [f"데님 재킷은 {S26} 판매 모델이 적고 판정에 쓸 라벨 칸이 없어 라벨값·조합 판정을 하지 않았습니다. {S27} RAW 모델 판정은 모두 '근거 없음'입니다.",
         f"라이프스타일·핏·디자인 타입·소재: {S26} 지금 판매율을 {SW} 판매율, {S25} 마감 판매율, DK 평균과 비교합니다. 모델이 1~2개면 신호로만 봅니다.",
         f"{PLAN} 물량: {BORD}가 없는 모델의 물량은 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 시험 물량은 상한이고 선발주에 더하지 않습니다.",
         "컬러: 컬러 계열은 지역 평균과 5%p 이상 차이 나고 두 해 같은 쪽일 때만 높거나 낮다고 봅니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다.",
        f"{S27} RAW 모델 {CNT['n27']}개에는 {BORD}가 없고, 라벨 판정 칸이 없어 모델 판정이 모두 '근거 없음'입니다.",
        f"{S26} 판매 모델은 {O['n26']}개뿐이고 모두 Street라, {S27} RAW Oldmoney {CNT['old27']}개는 {S25} 판매로만 비교합니다.",
        f"한국 {S26} 판매 모델은 1개(입고 {n0(kor_stor)}pcs)뿐입니다.",
        "DK에는 중국 매장 조사(VOC) 자료가 없습니다.",
        f"티몰 데님 재킷은 신상 판매량 상위 {n0(len(TMR))}개를 상품명 키워드로 나눈 결과이고, 인스타는 {ig['season_posts']}건, RED는 {rd['posts']}건이라 시장 판단은 신호로 봅니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다."]

head_lines = [
    f"{S26} 데님 재킷 판매율이 {SW}와 비슷하지만 입고를 {f1(stor_dn)}% 줄여 판매량이 {f1(abs(yoy['ALL']))}% 적었기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 모두 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 구성 — {S26}에 빠진 Oldmoney는 {S25} 마감 판매율이 {f1(lsO['ly_cl_st'])}%로 높았고, {S27} RAW는 Oldmoney를 {CNT['old27']}개로 되돌렸습니다.",
    f"· 디자인 — 시장은 trucker jacket이 절반을 넘고 MLB {S26} Trucker 판매율도 가장 높아, 본발주는 Trucker 모델 {tTr['ny_n']}개부터 정합니다.",
    f"· 중국 — 판매의 {f1(chn_share)}%가 중국이고, 한국은 모델 1개뿐입니다.",
    f"· 핏 — {S26} Semi Over 판매율이 Over보다 낮은데 {S27} RAW에는 Semi Over {fSo['ny_n']}개가 있어 품평에서 핏을 확인합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[STORE[2], yoy_ev[0]] + CE("rec", "old27") + AXE("lifestyle", "Oldmoney", "ly_cl_st") + AXE("TYPE", "Trucker", "ny_n") + [CHSE, ONE] + AXE("FIT_INFO1", "Semi Over", "ny_n"))

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 — 새 판 계획(RAW 9개 유지·선발주 없음·본발주 때 물량·시장 추가 시험)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 유지합니다. {BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정하고, 입고를 줄여 판매량이 줄었는지 그때 함께 봅니다.",
               ev=CE("n27")),
    "I2": dict(text=f"{S27} RAW Oldmoney JQD 모델 {len(jqd27)}개는 {PLAN}에 그대로 두고, 여성 플라워 모노그램 자카드(3FDKA0574)의 Slim 핏은 품평에서 확인합니다.",
               ev=[E(len(jqd27), f"{S27} RAW JQD 모델 수", "센 수")]),
    "I3": dict(text=f"{S27} RAW {CNT['n27']}개는 판정 근거가 없어 모두 유지하고, 판매 이력이 없는 Jumper(점퍼형) {tJu['ny_n']}개는 품평에서 확인한 뒤 본발주에 넣을지 정합니다.",
               ev=CE("n27") + AXE("TYPE", "Jumper", "ny_n")),
    "I4": dict(text=f"{PLAN} 정가는 {CHK} 판매율을 보고 본발주 때 정하고, 출시 시점은 {S26} 판매율 1위 Trucker의 출시 주차를 참고합니다.", ev=[E(1, "판매율 순위 1위", "순위")]),
    "I5": dict(text=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정하고, 한국 모델은 Trucker 모델부터 검토합니다.", ev=[]),
    "I6": dict(text=f"{S27} RAW의 Tencel Blend 모델(3ADKA0474)은 유지하고, 소재를 C100으로 바꿀지 {CHK} 판매율을 보고 정합니다.", ev=[]),
}
# 옛 FW 원고(analysis/DK.json)에서 넘어온 화면 문장 중 옛 구성안 숫자를 고친 표 — 첫 실행 뒤 전체 글을 읽고 채움
nC100 = sum(1 for s in NY.values() if (s.get("labels") or {}).get("SLOT1_NM") == "C100")
fw_fix = [
    # 옛 FW 원고(R78) 계획 문장 → 새 판 계획(27F RAW 9개 유지·선발주 없음·본발주 때 물량)
    ["9개 그대로면 전체 물량이 6,538pcs로 권고안보다 1,078pcs 많습니다.", f"{BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    ["Street 26F 1개(여성 후드, 한국 18.7%)는 27F RAW에서 빠졌고, 한국은 Oldmoney × Trucker 1개로 바꿉니다",
     f"Street {S26} 모델은 여성 후드 1개(한국 18.7%)뿐이라, 한국 모델은 {CHK} 판매율을 보고 본발주 때 정합니다"],
    ["다만 두 라벨은 같은 모델 2개에서 겹쳐 나와 어느 쪽이 원인인지 가를 수 없어, 27F에는 Collar와 C100을 함께 씁니다.",
     f"다만 두 라벨은 같은 모델 2개에서 겹쳐 나와 어느 쪽이 원인인지 가를 수 없습니다. {S27} RAW는 {CNT['n27']}개 중 {nC100}개가 C100입니다."],
    ["둘 다 27F에 그대로 쓸 수 있어, 27F 7개 모두 C100으로 두고 Street 2개를 Collar로 둡니다.", f"{S27} RAW는 {CNT['n27']}개 중 {nC100}개가 C100이고, 넥 칸은 아직 입력되지 않았습니다."],
    ["27F에는 판매율이 아니라 입고 규모를 먼저 다시 정합니다.", f"{PLAN}는 판매율과 함께 입고 규모를 본발주 때 다시 정합니다."],
    ["Active Old Money 축의 두 모델은 사양을 유지하고, 판매 이력이 없어 한국·중국 출시 4주 판매율로 2차 발주를 정합니다.", f"Oldmoney 모델은 {S26} 판매 이력이 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    ["27F 7개를 여기에 둡니다", f"{S27} RAW 정가는 아직 입력되지 않았습니다"],
    ["MLB가 겨루지 않는 가격대", "MLB 상품이 없는 가격대"],
    ["— MLB는 같은 기본 트러커로 겨루지 않고 퍼 카라 트러커 1개, 300pcs로 한국 신호만 봅니다.", f"— 한국 {PLAN} 모델 수와 물량은 {CHK} 한국 판매율을 보고 본발주 때 정합니다."],
    ["과 셔츠 카라로 바꾸는 여성 퍼 데님 자켓(3FDKS0176)의 탈부착 퍼 카라에 근거가 됩니다.", "과 여성 퍼 후드 데님 자켓(3FDKS0176)의 퍼 디테일과 같은 쪽입니다."],
    ["— 데님 재킷 수요 자체가 꺼진 것은 아니라는 판단(I1)과 같은 방향입니다.", "— 데님 재킷 수요 자체가 꺼진 것은 아니라는 판단(I1)과 맞습니다."],
    ["— 3/7 마감 판매율로 중국 2차 발주를 정합니다(D3).", f"— 중국 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    ["— Oldmoney 5개 중 4개를 Semi Over·Over로 둔 권고와 같습니다.", f"— {S27} RAW Oldmoney {CNT['old27']}개 중 Semi Over·Over 모델은 {sum(1 for m in old27 if m['fit'] in ('Semi Over', 'Over'))}개입니다."],
    ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
    ["컬러 비중은 MLB 27FW 컬러 수 기준 0.0%이고", f"컬러는 {BORD}가 없어 MLB {PLAN} 컬러 비중을 아직 셀 수 없고"],
    # 오기·판매 표현(강했·약했)은 판매율 비교로
    ["Varsity(3ADKV0164)는 중국 27.3%로", f"Varsity(3ADKV0164)는 중국 {f1(CY[VAR]['chn_st'])}%로"],
    ["두 나라 모두 약한 라벨값은", "두 나라 모두 판매율이 평균보다 낮은 라벨값은"],
    ["두 지역 모두 강했다고 할 라벨은 없습니다", "두 지역 모두 평균의 1.10배 이상인 라벨은 없습니다"],
    ["중국에서 약한 것은", "중국 평균보다 판매율이 낮은 것은"],
    ["한국은 모델 1개라 약한 라벨을 가를 수 없습니다.", "한국은 모델 1개라 평균보다 낮은 라벨을 가를 수 없습니다."],
    ["339,000원 Varsity는 26.5%로 가장 약했습니다", "339,000원 Varsity는 26.5%로 가장 낮았습니다"],
    ["9/16에 나온 Varsity가 가장 약했습니다", "9/16에 나온 Varsity의 판매율이 가장 낮았습니다"],
    ["가장 비싼 Varsity가 가장 늦게 나와 가장 약했습니다", "가장 비싼 Varsity가 가장 늦게 나와 판매율도 가장 낮았습니다"],
    ["27FW 데님 재킷는", "27FW 데님 재킷은"], ["데님 재킷는 전용 분석 축이", "데님 재킷은 전용 분석 축이"],
    [f"{PLAN} DK는 ", f"{PLAN} 데님 재킷은 "], ["DK는 전용 분석 축이", "데님 재킷은 전용 분석 축이"],
    ["— 3/7 마감 판매율로 중국 2차 발주를 정한다(D3).", f"— 중국 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    # 공통 문장 중 DK에 맞지 않는 것(두 해 높았던 사양·Sportive 묶음이 없음)
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {PLAN}에 유지합니다.",
     f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양의 {S27} 모델은 없지만 뺄 근거도 없기 때문에, {S27} RAW 모델을 {PLAN}에 모두 유지합니다."],
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 {PLAN}에 유지합니다.",
     f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양의 {S27} 모델은 없지만 뺄 근거도 없기 때문에, {S27} RAW 모델을 {PLAN}에 모두 유지합니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    ["유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    ["시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
     "시장 추가 Street 2묶음(WOMEN'S·UNISEX)의 그래픽·컬러를 Street DNA 기준에 맞춰 정했습니다."],
]
# 라이프스타일 이유 문장의 'N개 중 N개를 유지' → '모두 유지'(제외 후보 0개)
for _ls, _n in (("Oldmoney", CNT["old27"]), ("Street", CNT["st27"])):
    fw_fix.append([f"{S27} RAW 모델 {_n}개 중 {_n}개를 유지하고 {_n}개로 구성합니다.", f"{S27} RAW 모델 {_n}개를 모두 유지합니다."])
    fw_fix.append([f"{S27} RAW 모델 {_n}개 중 {_n}개를 유지하고", f"{S27} RAW 모델 {_n}개를 모두 유지하고"])
from ne_build import check as _nb_check  # noqa: E402
_ie = []
for _k, _b in insight_so.items():
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))

out = dict(stem=STEM, title=f"DK {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="디자인 타입",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"시장 추가 모델 {add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[0]["text"]),
               dict(question=f"{S27} RAW Tencel Blend 모델(3ADKA0474)의 소재를 C100으로 바꿀까?", options=["C100으로 바꿉니다", f"Tencel Blend 그대로 두고 {CHK} 판매율을 보고 정합니다"],
                    recommend=f"Tencel Blend 그대로 두고 {CHK} 판매율을 보고 정합니다", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, {"stor_dn": stor_dn, "chn_share": chn_share}, "claims", [(c["key"], c["grade"]) for c in claims])
