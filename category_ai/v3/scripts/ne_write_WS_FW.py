"""12/21 새 판 WS(우븐 셔츠) FW 원고 — ne_write_DJ.py(FW 틀)와 ne_write_WS.py(28S 셔츠 말)를 합친 짧은 판.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그 결과를 반영했는가 → 27FW 방향.
WS FW 사정(12/20 기준 자료에서 읽음, 숫자는 모두 calc·팩·gap에서 가져온다)
  - 26F 판매 모델 4개 · 25F 4개 · 27F RAW 10개. 27F 선발주는 한 모델도 없다(팩 meta.order_src totals 0) → 27FW 물량은 이 페이지에서 정하지 않는다.
  - 라벨 판정 칸이 없다(ne_label_pick: 모든 칸이 '값 1개뿐') → calc singles·combos 가 비어 27F 모델 10개 판정은 모두 '근거 없음'.
  - 26F 판매의 절반 이상이 Street × Over 플란넬 체크셔츠 1개(3AWSB0364)에서 나왔다. 26F Over 모델 3개는 판매율이 높은데 27F RAW에는 Over 모델이 0개이고 Semi Over가 8개다.
  - 26F 여성 Semi Over 체크셔츠(3FWSB0364)는 중국 입고가 가장 많은데 중국 판매율이 중국 평균보다 낮다. 시장 추가 'Street(WOMEN'S) × Semi Over'의 참고 모델이 이 모델이다.
  - 27F RAW Oldmoney 6개는 26F에 같은 칸 판매가 없다(26F Oldmoney는 Over 코듀로이 1개). 중국 매장 조사(VOC) 자료는 없다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=WS python scripts/ne_write_WS_FW.py  →  analysis/new/WS.json
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "WS", "WS"
SN = ne_season.get(STEM)
assert SN.fw, "WS FW 원고는 FW 스템에서만 돈다"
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
down = lambda a, b: "낮습니다" if a < b else ("높습니다" if a > b else "같습니다")

# ── 팩 축(라이프스타일·핏·조직 등, 25F 같은 주 판매율 포함) ─────────
AXI = {a["key"]: i for i, a in enumerate(I["axes"])}


def AXR(key, val):
    return next(r for r in I["axes"][AXI[key]]["rows"] if r["value"] == val)


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(I["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXR(key, val)[field], f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


AXL = {"cy_st": f"{S26A} 판매율", "ly_sw_st": f"{SW} 판매율", "ly_cl_st": f"{S25} 마감 판매율", "cy_n": f"{S26} 모델 수", "ny_n": f"{S27} RAW 모델 수"}
AXE = lambda key, val, *fs: [AX(key, val, f, AXL[f]) for f in fs]
lsS, lsO = AXR("lifestyle", "Street"), AXR("lifestyle", "Oldmoney")
fOv, fSo, fCo = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Comfortable")
wCh, wCd = AXR("WEAVE", "Check"), AXR("WEAVE", "Corduroy")

# ── 센 수 · 계산 ───────────────────────────────────────────────
by_ls = lambda v: [m for m in M if m["lifestyle"] == v]
old27, st27 = by_ls("Oldmoney"), by_ls("Street")
sw27 = [m for m in M if m["lifestyle"] in ("Sportive", "Wellness")]
so27 = [m for m in M if m["fit"] == "Semi Over"]
co27 = [m for m in M if m["fit"] == "Comfortable"]
wom27 = [m for m in M if m["code"].startswith("3F")]
pre_m = [m for m in M if m["pre"]]
CNT = {"n27": len(M), "cut": sum(m["verdict"] == "제외 후보" for m in M), "nob": sum(m["verdict"] == "근거 없음" for m in M), "pre": len(pre_m),
       "old27": len(old27), "st27": len(st27), "sw27": len(sw27), "so27": len(so27), "co27": len(co27), "wom27": len(wom27), "up": 0, "hold": 0, "shift": 0,
       "change": len(PL["change"]), "none": 0}
CNT["nopre"] = CNT["n27"] - CNT["pre"]
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "nob": "근거 없음 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "old27": f"{S27} RAW Oldmoney 모델 수", "st27": f"{S27} RAW Street 모델 수", "sw27": f"{S27} RAW Sportive·Wellness 모델 수", "so27": f"{S27} RAW Semi Over 모델 수",
      "co27": f"{S27} RAW Comfortable 모델 수", "wom27": f"{S27} RAW 여성 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "shift": "지역 재배정 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} RAW가 없는 모델 수", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]

TOP, WOM, COR, MON = "3AWSB0364", "3FWSB0364", "3AWSB0266", "3AWSM0264"
tot_sale = SM("TTL", "cy", "sale")
top_pct = round(CY[TOP]["sale"] * 100 / tot_sale, 1)
so_pct = round((CY[TOP]["sale"] + CY[MON]["sale"]) * 100 / tot_sale, 1)
wom_chn_stor = CY[WOM]["reg"]["CHN"]["stor"]
wom_chn_pct = round(wom_chn_stor * 100 / SM("CHN", "cy", "stor"), 1)
stor_up = round((SM("TTL", "cy", "stor") / SM("TTL", "ly_close", "stor") - 1) * 100, 1)
TOPE = [S26E(TOP, "st", f"{S26} 판매율"), S26E(TOP, "sale", f"{S26} 판매(pcs)"), SE("TTL", "cy.sale", f"{S26} WS 판매(pcs)"),
        E(top_pct, f"WS {S26} 판매 중 {TOP} 비중(%)", f"계산: {TOP} 판매 ÷ WS {S26} 판매")]
SOE = E(so_pct, f"WS {S26} 판매 중 Street × Over 모델 2개 비중(%)", f"계산: ({TOP} + {MON}) 판매 ÷ WS {S26} 판매")
WOME = [S26E(WOM, "chn_st", f"{S26} 중국 판매율"), E(wom_chn_stor, f"{WOM} {S26} 중국 입고(pcs)", f"pack.internal.styles.cy_all.{WOM}.reg.CHN.stor"),
        E(wom_chn_pct, f"중국 {S26} 입고 중 {WOM} 비중(%)", f"계산: {WOM} 중국 입고 ÷ 중국 {S26} 입고"), now_ev[2]]
STORE = [SE("TTL", "cy.stor", f"{S26} 입고(pcs)"), SE("TTL", "ly_close.stor", f"{S25} 입고(pcs)"), E(stor_up, f"{S26} 입고가 {S25}보다 많은 비율(%)", f"계산: {S26} 입고 ÷ {S25} 입고 − 1")]
ONE = E(1, "모델 1개", "센 수")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 우븐 셔츠(WS) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"판매율은 {SW}보다 낮지만 {S26} 판매량은 {SW}보다 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% 많습니다. {S26} 입고가 {S25}보다 {f1(stor_up)}% 많아 판매율이 낮아졌습니다. "
                     f"{S26} 판매 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다. "
                     "WS는 모델이 적고 라벨 칸 값이 거의 하나뿐이라, 컬럼별 라벨 판정 대신 라이프스타일 × 핏, 컬러, 시장 비교를 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + STORE + [R("own.n26", f"{S26} WS 판매 모델 수"), R("own.n25", f"{S25} WS 모델 수"), R("own.n27", f"{S27} RAW 모델 수")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 {S25} 마감 판매율과 바로 비교하지 않고, 팩에 있는 {SW} 판매율과 비교했습니다. "
                      f"{S26} 판매 모델이 적어 라이프스타일 × 핏 칸과 모델별 판매율을 WS 평균과 비교했고, 모델 1~2개의 결과는 신호로만 적었습니다. "
                      f"{S27} RAW 모델은 라벨 판정 칸이 없어 모두 '근거 없음'으로 판정됐습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비",
         text=f"Street 모델 {lsS['cy_n']}개의 {S26A} 판매율은 {f1(lsS['cy_st'])}%({SW} {f1(lsS['ly_sw_st'])}%), Oldmoney 모델 {lsO['cy_n']}개는 {f1(lsO['cy_st'])}%({SW} {f1(lsO['ly_sw_st'])}%)로 두 라이프스타일 모두 {SW}보다 낮습니다. "
              f"{S27} RAW 모델 수는 Oldmoney가 {S26} {lsO['cy_n']}개에서 {lsO['ny_n']}개로 늘었고, Street는 {lsS['cy_n']}개에서 {lsS['ny_n']}개로 줄었습니다. "
              f"{S27} RAW에는 {S26}에 없던 Sportive·Wellness 모델도 {CNT['sw27']}개 있습니다.",
         ev=AXE("lifestyle", "Street", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("lifestyle", "Oldmoney", "cy_n", "cy_st", "ly_sw_st", "ny_n") + CE("sw27")),
    dict(tag="핏 · Over 모델이 RAW에서 빠짐",
         text=f"Over 모델 {fOv['cy_n']}개의 {S26A} 판매율은 {f1(fOv['cy_st'])}%({SW} {f1(fOv['ly_sw_st'])}%)로, Semi Over 모델 {fSo['cy_n']}개의 {f1(fSo['cy_st'])}%보다 높습니다. "
              f"그런데 {S27} RAW에는 Over 모델이 {fOv['ny_n']}개이고 Semi Over 모델이 {fSo['ny_n']}개, Comfortable 모델이 {fCo['ny_n']}개입니다. "
              f"{S26} Semi Over 모델 1개는 여성 모델이라 핏과 성별의 차이가 섞여 있어 신호로 봅니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Comfortable", "ny_n") + [ONE]),
    dict(tag="플란넬 체크 1개에 쏠림",
         text=f"{nm26(TOP)}의 {S26} 판매율은 {f1(CY[TOP]['st'])}%이고 판매는 {n0(CY[TOP]['sale'])}pcs로, WS {S26} 판매 {n0(tot_sale)}pcs의 {f1(top_pct)}%입니다. "
              f"이 모델과 {nm26(MON)}를 합친 Street × Over 모델 2개가 {S26} 판매의 {f1(so_pct)}%를 냈습니다. "
              f"조직이 Check인 {S26} 모델은 이 플란넬 1개뿐이고, {S27} RAW의 체크 셔츠는 Semi Over 핏입니다.",
         ev=TOPE + [SOE, E(2, "Street × Over 모델 수", "pack.internal.scale.category.cells (센 수)"), S26E(MON, "sale", f"{S26} 판매(pcs)"), AX("WEAVE", "Check", "cy_n", AXL["cy_n"])]),
    dict(tag="여성 Semi Over · 중국 입고 1위인데 판매율 낮음",
         text=f"{nm26(WOM)}의 중국 {S26} 판매율은 {f1(CY[WOM]['chn_st'])}%로 중국 평균 {f1(st_now['CHN'])}%보다 낮습니다. "
              f"이 모델의 중국 입고는 {n0(wom_chn_stor)}pcs로 중국 {S26} 입고의 {f1(wom_chn_pct)}%였습니다. 같은 원단의 Over 모델 {nm26(TOP)}는 중국 판매율이 {f1(CY[TOP]['chn_st'])}%였습니다.",
         ev=WOME + [S26E(TOP, "chn_st", f"{S26} 중국 판매율")]),
    dict(tag="Corduroy · 한국 높음, 중국 낮음",
         text=f"Oldmoney {nm26(COR)}의 {S26} 판매율은 한국 {f1(CY[COR]['kor_st'])}%(한국 평균 {f1(st_now['KOR'])}%), 중국 {f1(CY[COR]['chn_st'])}%(중국 평균 {f1(st_now['CHN'])}%)로 두 지역이 반대입니다. "
              f"{S27} RAW에는 Corduroy 모델이 {wCd['ny_n']}개 있습니다. 모델 1개의 결과라 신호로만 봅니다.",
         ev=[S26E(COR, "kor_st", f"{S26} 한국 판매율"), now_ev[1], S26E(COR, "chn_st", f"{S26} 중국 판매율"), now_ev[2], AX("WEAVE", "Corduroy", "ny_n", AXL["ny_n"]), ONE]),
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
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 Street × Over 모델 {CV('Street','Over','n_cy')}개의 {S26} 판매율이 {f1(CV('Street','Over','st_cy'))}%로 가장 높았고, Street × Semi Over 모델 {CV('Street','Semi Over','n_cy')}개는 {f1(CV('Street','Semi Over','st_cy'))}%로 가장 낮았습니다. "
                       f"{S27} RAW에는 Street × Over 모델이 {CV('Street','Over','n_base')}개, Street × Semi Over 모델이 {CV('Street','Semi Over','n_base')}개 있습니다. "
                       f"Oldmoney × Semi Over {CV('Oldmoney','Semi Over','n_base')}개와 Oldmoney × Comfortable {CV('Oldmoney','Comfortable','n_base')}개는 {S26} 판매가 없는 칸입니다.",
                  ev=[CEL("Street", "Over", "n_cy", f"{S26} 모델 수"), CEL("Street", "Over", "st_cy", f"{S26} 판매율"), CEL("Street", "Semi Over", "n_cy", f"{S26} 모델 수"), CEL("Street", "Semi Over", "st_cy", f"{S26} 판매율"),
                      CEL("Street", "Over", "n_base", f"{S27} RAW 모델 수"), CEL("Street", "Semi Over", "n_base", f"{S27} RAW 모델 수"), CEL("Oldmoney", "Semi Over", "n_base", f"{S27} RAW 모델 수"),
                      CEL("Oldmoney", "Comfortable", "n_base", f"{S27} RAW 모델 수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tmk, mu, ig, br, rd = MK["tmall"], MK["musinsa"], MK["insta"], MK["brands"], MK["red"]["season"]
tm = tmk["kw"]
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{K_(k)}.{f}", f"티몰 셔츠 {K_(k)} · {lb}")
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
iwin = SN.windows.get("instagram") or ["", ""]

p2 = [
    dict(src="티몰", title="티몰 셔츠는 여성 상품이 판매량의 85.2%였고, 프린트·자수·로고 셔츠의 상품당 판매량이 가장 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 셔츠 판매량 상위 상품 중 MLB를 뺀 {n0(tmk['n'])}개의 판매량은 {n0(tmk['qty'])}개였습니다. "
             f"여성(女) 상품은 상품 수의 {f1(tm[K_('여성')]['n_pct'])}%, 판매량의 {f1(tm[K_('여성')]['qty_pct'])}%였습니다. "
             f"상품당 판매량을 평균 100으로 놓으면 프린트·자수·로고 {tm[K_('프린트')]['per_vs_all']}, Slim {tm[K_('Slim')]['per_vs_all']}, 스트라이프 {tm[K_('스트라이프')]['per_vs_all']}, 긴팔 {tm[K_('긴팔')]['per_vs_all']}이었고, "
             f"Over {tm[K_('Over')]['per_vs_all']}, 체크 {tm[K_('체크')]['per_vs_all']}로 평균보다 적었습니다.",
         compare=f"티몰에서 체크 셔츠의 상품당 판매량이 평균보다 적은 결과는 MLB {S26} 중국 판매율 1위가 Over 체크 셔츠({TOP})인 결과와 다릅니다. "
                 f"MLB {S26} 중국 판매는 등판 레터링이 큰 체크 셔츠에서 나왔고, 티몰에서도 프린트·자수·로고 셔츠의 상품당 판매량이 가장 많았습니다.",
         use=f"{PLAN} 중국 체크 셔츠는 등판 레터링 같은 그래픽을 유지하고, 여성 셔츠 수는 {CHK} 판매율을 보고 정합니다.",
         ev=[R("market.tmall.n", "티몰 셔츠 상품 수"), R("market.tmall.qty", "티몰 셔츠 판매량"), TR_("여성", "n_pct", "상품 수 비중(%)"), TR_("여성", "qty_pct", "판매량 비중(%)"), E(100, "상품당 판매량 기준값(평균)", "정의")] +
            [TR_(k, "per_vs_all", "상품당 판매량(평균 100)") for k in ("프린트", "Slim", "스트라이프", "긴팔", "Over", "체크")],
         imgs=[x for k in ("프린트", "체크") for x in tm[K_(k)]["top"][:2]], verdict={"Over": "다름", "체크": "다름", "여성": "같음", "Blouse": "자료 없음"}),
    dict(src="무신사", title="무신사 셔츠 랭킹은 Button-up Shirt가 63.6%였고, 상품명에는 체크가 가장 많이 나왔습니다",
         saw=f"무신사 셔츠 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 Button-up Shirt는 {mu['design']['Button-up Shirt']['n']}개({f1(mu['design']['Button-up Shirt']['pct'])}%)였고 가운데 가격은 {n0(mu['design']['Button-up Shirt']['price_med'])}원이었습니다. "
             f"상품명 키워드는 체크가 {mu['kw'][MKW('체크')]}개, 오버가 {mu['kw'][MKW('오버')]}개, 스트라이프가 {mu['kw'][MKW('스트라이프')]}개, 옥스포드가 {mu['kw'][MKW('옥스포드')]}개였고, 셔켓은 {mu['kw'][MKW('셔켓')]}개였습니다.",
         compare=f"상품명에 체크와 오버가 많이 나온 결과는 MLB {S26} Over 체크 셔츠의 판매율이 가장 높았던 결과와 같습니다. "
                 f"셔켓은 랭킹에 한 개도 없었는데, {S27} RAW에는 셔츠 자켓 모델이 여러 개 있습니다.",
         use=f"{PLAN} 한국 구성은 Over 체크 셔츠를 중심에 두고, 셔츠 자켓 모델은 {CHK} 판매율을 보고 본발주 수를 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Button-up Shirt.n", "Button-up Shirt 상품 수"), R("market.musinsa.design.Button-up Shirt.pct", "Button-up Shirt 비중(%)"),
             R("market.musinsa.design.Button-up Shirt.price_med", "Button-up Shirt 가운데 가격(원)"), MU_("체크"), MU_("오버"), MU_("스트라이프"), MU_("옥스포드"), MU_("셔켓")],
         verdict={"Over": "같음", "체크": "같음", "여성": "자료 없음", "Blouse": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 셔츠 후기는 핏·사이즈 이야기가 절반을 넘었고, 평점은 마감·품질 후기가 가장 낮았습니다",
         saw=f"무신사 경쟁 셔츠 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"핏 이야기가 가장 많은 결과는 MLB {S26} 판매율이 핏(Over와 Semi Over)에 따라 크게 갈린 결과와 같은 쪽입니다.",
         use=f"{PLAN} 품평에서 Semi Over 모델의 어깨·품 크기를 {S26} Over 모델과 나란히 비교합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "촉감·소재", "두께·계절감")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"Over": "같음"}),
    dict(src="경쟁사", title="경쟁사 셔츠는 여유 핏이 64.7%였고, 상품명에는 스트라이프·체크가 열 개 중 하나 남짓이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 셔츠 {n0(br['n'])}개 중 Feminine 브랜드 상품이 {n0(br['by_lifestyle']['Feminine']['n'])}개, Oldmoney(Premium) 브랜드 상품이 {n0(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['n'])}개였습니다. "
             f"핏은 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%였고, 디자인은 Button-up Shirt {f1(GM('design','Button-up Shirt','경쟁사'))}%, Blouse {f1(GM('design','Blouse','경쟁사'))}%였습니다. "
             f"상품명으로는 스트라이프 {f1(br['kw'][BK('스트라이프')]['pct'])}%, 체크 {f1(br['kw'][BK('체크')]['pct'])}%, 오버·루즈 {f1(br['kw'][BK('오버')]['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%, 레귤러 핏이 {f1(GA['fit']['레귤러']['mlb28'])}%이고 Blouse는 {f1(GA['design']['Blouse']['mlb28'])}%입니다. "
                 "레귤러 핏과 Blouse는 경쟁사보다 적습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Oldmoney와 Street 라이프스타일의 Comfortable(레귤러) 핏으로 계산합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.by_lifestyle.Feminine.n", "경쟁사 Feminine 상품 수"),
             R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).n", "경쟁사 Oldmoney 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"),
             GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("design", "Button-up Shirt", "경쟁사", "경쟁사 Button-up Shirt 비중(%)"), GE("design", "Blouse", "경쟁사", "경쟁사 Blouse 비중(%)"),
             BR_("스트라이프"), BR_("체크"), BR_("오버"), G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)"), G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("design", "Blouse", f"MLB {PLAN} Blouse 비중(%)")],
         verdict={"Over": "같음", "체크": "같음", "여성": "같음", "Blouse": "같음"}),
    dict(src="네이버", title="네이버 셔츠 검색량은 '셔츠'·'체크셔츠'가 모두 전년보다 줄었고, '린넨셔츠'만 크게 늘었습니다",
         saw=f"{S26} 판매 기간({md(PK['naver_kwd']['window']['cy'][0])}~{md(PK['naver_kwd']['window']['cy'][1])}) 네이버 검색량은 '셔츠' {n0(NV[NVI['셔츠']]['cy'])}회(전년 같은 기간 대비 {NV[NVI['셔츠']]['yoy']}%), "
             f"'체크셔츠' {n0(NV[NVI['체크셔츠']]['cy'])}회({NV[NVI['체크셔츠']]['yoy']}%), '남방' {n0(NV[NVI['남방']]['cy'])}회({NV[NVI['남방']]['yoy']}%)였고, '린넨셔츠'는 {n0(NV[NVI['린넨셔츠']]['cy'])}회(+{NV[NVI['린넨셔츠']]['yoy']}%)였습니다.",
         compare=f"한국 셔츠 검색량은 줄었지만 MLB 한국 {S26} 판매량은 {SW}보다 {f1(abs(yoy['KOR']))}% 많았습니다. 한국 판매가 늘어난 것은 입고가 늘었기 때문이고, 한국 판매율은 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮습니다.",
         use=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정합니다.",
         ev=[NVE("셔츠", "cy", "검색량"), NVE("셔츠", "yoy", "전년 대비(%)"), NVE("체크셔츠", "cy", "검색량"), NVE("체크셔츠", "yoy", "전년 대비(%)"), NVE("남방", "cy", "검색량"), NVE("남방", "yoy", "전년 대비(%)"),
             NVE("린넨셔츠", "cy", "검색량"), NVE("린넨셔츠", "yoy", "전년 대비(%)"), yoy_ev[1], now_ev[1], sw_ev[1]],
         verdict={"Over": "자료 없음", "체크": "다름", "여성": "자료 없음", "Blouse": "자료 없음"}),
    dict(src="인스타", title="인스타 셔츠 착장은 여유 핏이 85.2%였고, 패턴은 check가 stripe보다 조금 많았습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Button-up Shirt는 {f1(ig['design']['dist']['Button-up Shirt'])}%, Blouse는 {f1(ig['design']['dist']['Blouse'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였고, 패턴 라벨 게시물 {ig['pattern']['labeled_posts']}건에서 check는 {f1(ig['pattern']['dist']['check'])}%, stripe는 {f1(ig['pattern']['dist']['stripe'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"여유 핏이 대부분인 결과는 MLB {S26} Over 셔츠의 판매율이 높았던 결과와 같습니다. check가 패턴 1위인 결과도 MLB {S26} 플란넬 체크 셔츠의 판매율이 가장 높았던 결과와 같습니다.",
         use=f"{PLAN} Street 체크 셔츠의 핏은 Over를 기준으로 다시 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"),
             R("market.insta.design.dist.Button-up Shirt", "Button-up Shirt 비중(%)"), R("market.insta.design.dist.Blouse", "Blouse 비중(%)"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.pattern.labeled_posts", "패턴 라벨 게시물 수"), R("market.insta.pattern.dist.check", "check 비중(%)"), R("market.insta.pattern.dist.stripe", "stripe 비중(%)")],
         verdict={"Over": "같음", "체크": "같음", "여성": "같음", "Blouse": "같음"}),
    dict(src="RED", title="RED 셔츠 착장 게시물은 Blouse가 42.3%였고, 레귤러 핏이 3분의 1을 넘었습니다",
         saw=f"샤오훙수(RED) {S26} 기간 셔츠 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Button-up Shirt는 {f1(rd['design']['dist']['Button-up Shirt'])}%, Blouse는 {f1(rd['design']['dist']['Blouse'])}%였습니다. "
             f"핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%였고, 컬러는 white가 {f1(rd['color']['dist']['white'])}%로 가장 많았습니다.",
         compare=f"RED의 레귤러 핏 비중은 MLB {PLAN} 기본 구성의 레귤러 비중({f1(GA['fit']['레귤러']['mlb28'])}%)보다 크고, Blouse 비중은 MLB {PLAN} 기본 구성({f1(GA['design']['Blouse']['mlb28'])}%)보다 훨씬 큽니다.",
         use=f"중국 {PLAN} 시장 추가 모델에서 Oldmoney 모델은 Comfortable Blouse로 계산합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.Button-up Shirt", "RED Button-up Shirt 비중(%)"),
             R("market.red.season.design.dist.Blouse", "RED Blouse 비중(%)"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.color.dist.white", "RED white 비중(%)"),
             G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("design", "Blouse", f"MLB {PLAN} Blouse 비중(%)")],
         verdict={"Over": "다름", "여성": "같음", "Blouse": "같음"}),
]

claims = [
    dict(key="Over", claim="Over 핏 셔츠는 판매율이 높다", own=f"{S26} Over 모델 {fOv['cy_n']}개 {f1(fOv['cy_st'])}%로 Semi Over {f1(fSo['cy_st'])}%보다 높음", action=f"{S27} RAW Street 체크 셔츠의 핏을 Over로 바꿀지 본발주 전에 정함"),
    dict(key="체크", claim="체크 셔츠는 시장에서 꾸준히 팔린다", own=f"{S26} 판매의 {f1(top_pct)}%가 플란넬 체크 1개(모델 1개, 신호)", action=f"{S27} RAW Street 체크 셔츠 {CNT['st27']}개 유지"),
    dict(key="여성", claim="여성 셔츠가 중국 시장의 중심이다", own=f"{S26} 여성 Semi Over 체크 1개의 중국 판매율은 중국 평균보다 낮음", action=f"{S27} RAW 여성 모델 {CNT['wom27']}개 유지, 여성 셔츠 추가는 시험 물량 상한까지만"),
    dict(key="Blouse", claim=f"Blouse는 시장 비중보다 MLB {PLAN} 구성이 작다", own=f"{S26} Blouse 모델 없음(자사 판매 근거 없음)", action="Oldmoney × Comfortable Blouse 1개를 시험 물량 상한으로 계산"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same, diff = sum(v == "같음" for v in vs.values()), sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")
claims[3]["grade"] = "시장만(자사 판매 없음)"

# ── PART 4 구성 ─────────────────────────────────────────────────
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total27"], mv["CHN"]["total27"]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 라벨 판정 칸이 없어 모두 '근거 없음'으로 판정됐고, 제외 후보와 확대 후보는 없습니다. "
                     f"그래서 {PLAN}에는 {S27} RAW 모델 {CNT['n27']}개를 모두 추천합니다. 라이프스타일로는 Oldmoney {CNT['old27']}개, Street {CNT['st27']}개, Sportive·Wellness {CNT['sw27']}개입니다.",
                ev=CE("n27", "old27", "st27", "sw27"))
p4_qty = dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없습니다(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs). 옮길 제외 후보도 없어 이 페이지에서 정하는 물량은 없고, "
                   f"{PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + CE("n27"))
GDEF = [
    ("Street 체크 셔츠 (Semi Over)", st27,
     f"Street 모델의 {S26A} 판매율은 {f1(lsS['cy_st'])}%이고, 그중 Over 플란넬 체크 셔츠({TOP}) 1개가 WS {S26} 판매의 {f1(top_pct)}%를 냈습니다. {S27} RAW의 Street 모델 {CNT['st27']}개는 모두 Semi Over 체크 셔츠입니다.",
     AXE("lifestyle", "Street", "cy_st") + TOPE[3:4] + CE("st27") + [ONE], [TOP, MON, WOM]),
    ("Oldmoney 셔츠·셔츠 자켓 (Comfortable · Semi Over)", old27,
     f"{S26} Oldmoney 모델은 Over 코듀로이 셔츠({COR}) 1개뿐이고, 한국 판매율은 {f1(CY[COR]['kor_st'])}%, 중국 판매율은 {f1(CY[COR]['chn_st'])}%였습니다. {S27} RAW Oldmoney {CNT['old27']}개는 {S26}에 판매가 없는 칸입니다.",
     [S26E(COR, "kor_st", f"{S26} 한국 판매율"), S26E(COR, "chn_st", f"{S26} 중국 판매율"), ONE] + CE("old27"), [COR]),
    ("Sportive · Wellness 스트라이프 셔츠", sw27,
     f"{S26}에는 Sportive·Wellness 셔츠가 없어 판매 근거가 없습니다. 인스타 셔츠 패턴 라벨 게시물에서 stripe는 {f1(ig['pattern']['dist']['stripe'])}%였습니다.",
     [R("market.insta.pattern.dist.stripe", "인스타 stripe 비중(%)")], []),
]
rec_groups = []
for title, mm, why, wev, ev26 in GDEF:
    if not mm:
        continue
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)"), E(sum(1 for m in mm if m["pre"]), f"이 묶음 중 {BORD} 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 후보이고, 물량은 {CHK} 판매율을 보고 정합니다."
    rec_groups.append(dict(title=title, region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 아래 묶음은 {S26} 판매 근거가 있는 Street 체크 셔츠, "
                      f"판매 근거가 적은 Oldmoney, 판매 근거가 없는 Sportive·Wellness 순서로 놓았습니다.",
                 ev=CE("judged", "cut", "rec"))
cut_note = dict(text=f"제외 후보는 없습니다(제외 후보 {CNT['cut']}개). {S27} RAW 모델에 {BORD}가 없어 옮길 물량도 없습니다.", ev=CE("cut"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")
MKC = CO["market"]
color_blocks = [
    dict(tag=f"black · {S26} 두 지역 높음(신호)",
         text=f"black 컬러 단위(스타일 × 컬러)의 {S26} 판매율은 한국 {f1(FV('KOR','black','st'))}%(한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','black','st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)로 두 지역 모두 평균보다 높았습니다. "
              f"다만 지역마다 black 컬러 단위가 {FV('KOR','black','n')}개뿐이라 신호로만 봅니다.",
         ev=[FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균"), FR("CHN", "black", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균"),
             FR("KOR", "black", "n", "컬러 단위 수")]),
    dict(tag="pink · 중국 입고 1위인데 평균보다 낮음",
         text=f"중국 pink 컬러 단위 {FV('CHN','pink','n')}개는 중국 {S26} 입고의 {f1(FV('CHN','pink','stor_pct'))}%였고, 판매율은 {f1(FV('CHN','pink','st'))}%로 중국 평균보다 낮았습니다. "
              f"한국 pink 판매율은 {f1(FV('KOR','pink','st'))}%였습니다.",
         ev=[FR("CHN", "pink", "n", "컬러 단위 수"), FR("CHN", "pink", "stor_pct", f"{S26} 입고 비중(%)"), FR("CHN", "pink", "st", f"{S26} 판매율"), FR("KOR", "pink", "st", f"{S26} 판매율")]),
    dict(tag="시장 컬러",
         text=f"시장에서는 white가 가장 많았습니다. 경쟁사 셔츠 {n0(MKC['competitors']['all']['n'])}개 중 white {MKC['competitors']['all']['dist']['white']}%, 무신사 랭킹 white {MKC['musinsa']['dist']['white']}%, RED 게시물 white {f1(GM('color','white','RED'))}%였고, "
              f"blue는 경쟁사 {MKC['competitors']['all']['dist']['blue']}%, 무신사 {MKC['musinsa']['dist']['blue']}%였습니다. MLB {S26} 한국 WS에는 white 컬러 단위가 없었습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n"), E(MKC["competitors"]["all"]["dist"]["white"], "경쟁사 white 비중(%)", "calc.color.market.competitors.all.dist.white"),
             E(MKC["musinsa"]["dist"]["white"], "무신사 white 비중(%)", "calc.color.market.musinsa.dist.white"), GE("color", "white", "RED", "RED white 비중(%)"),
             E(MKC["competitors"]["all"]["dist"]["blue"], "경쟁사 blue 비중(%)", "calc.color.market.competitors.all.dist.blue"), E(MKC["musinsa"]["dist"]["blue"], "무신사 blue 비중(%)", "calc.color.market.musinsa.dist.blue")]),
    dict(tag=f"{PLAN} 컬러",
         text=f"{BORD}가 없어 {S27} 컬러 발주 비중도 아직 없습니다. 두 해 모두 확인된 컬러 계열이 없어, {PLAN} 컬러는 {CHK} 컬러별 판매율을 보고 본발주 때 정합니다.",
         ev=[], nocheck=True),
]
top_color = dict(text=f"black 컬러 단위의 {S26} 판매율이 한국 {f1(FV('KOR','black','st'))}%, 중국 {f1(FV('CHN','black','st'))}%로 두 지역 평균보다 높고 중국 pink는 입고의 {f1(FV('CHN','pink','stor_pct'))}%인데 판매율이 평균보다 낮기 때문에, "
                      f"{PLAN} 본발주 컬러는 black을 먼저 보고 중국 pink 비중은 {CHK} 판매율로 정합니다.",
                 ev=[FR("KOR", "black", "st", f"{S26} 판매율"), FR("CHN", "black", "st", f"{S26} 판매율"), FR("CHN", "pink", "stor_pct", f"{S26} 입고 비중(%)")])

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
io, ao = ADD["Oldmoney"]
iw, aw = ADD["Street(WOMEN'S)"]
iu, au = ADD["Street(UNISEX)"]
add_n = sum(a["n"] for a in ADDS)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 우븐 셔츠 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 낮지만 판매량은 {f1(abs(yoy['ALL']))}% 많고 입고가 {f1(stor_up)}% 늘었기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 모두 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + yoy_ev[:1] + STORE[2:] + CE("rec")),
    dict(text=f"Over 모델 {fOv['cy_n']}개의 {S26} 판매율이 {f1(fOv['cy_st'])}%로 Semi Over {f1(fSo['cy_st'])}%보다 높고 플란넬 체크 셔츠 1개가 {S26} 판매의 {f1(top_pct)}%를 냈는데 {S27} RAW에는 Over 모델이 {fOv['ny_n']}개이기 때문에, "
              f"{S27} RAW의 Street 체크 셔츠 {CNT['st27']}개를 Over 핏으로 바꿀지 본발주 전에 정합니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_st") + TOPE[3:4] + [ONE] + CE("st27")),
    top_color,
    dict(text=f"여성 Semi Over 체크 셔츠({WOM})가 중국 입고의 {f1(wom_chn_pct)}%였는데 중국 판매율은 {f1(CY[WOM]['chn_st'])}%로 중국 평균 {f1(st_now['CHN'])}%보다 낮았기 때문에, "
              f"{PLAN} 중국 여성 셔츠 물량은 {CHK} 판매율을 보고 정하고, 시장 추가 여성 셔츠는 시험 물량 상한까지만 넣습니다.",
         ev=WOME[:1] + WOME[2:]),
]
p5 = [
    dict(text=f"{S26} Over 모델 {fOv['cy_n']}개의 판매율은 {f1(fOv['cy_st'])}%로 Semi Over 모델 {fSo['cy_n']}개의 {f1(fSo['cy_st'])}%보다 높았고, 인스타 착장의 여유 핏 비중도 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다. "
              f"그런데 {S27} RAW의 Street 체크 셔츠 {CNT['st27']}개({nm27('3AWSS0274')}, {nm27('3AWSS0374')})는 모두 Semi Over입니다. "
              f"{S26} Semi Over 모델은 여성 모델 1개라 핏만의 차이라고 단정할 수는 없으므로, 본발주 전에 이 {CNT['st27']}개의 핏을 Over로 바꿀지 정합니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st") + [R("market.insta.fit.dist.여유(세미오버+)", "인스타 여유 핏 비중(%)"), ONE] + CE("st27")),
    dict(text=f"{S27} RAW Oldmoney 모델은 {CNT['old27']}개로 {S26} {lsO['cy_n']}개보다 많지만, {S26} Oldmoney 판매율은 {f1(lsO['cy_st'])}%로 {SW} {f1(lsO['ly_sw_st'])}%보다 낮습니다. "
              f"MLB DNA 조직감 기준에 맞지 않는 Oldmoney 모델이 {G['dna_sum']['fail_by_item'].get('Oldmoney · 조직감', 0)}개입니다. Oldmoney 본발주 모델 수는 {CHK} 판매율을 보고 정합니다.",
         ev=CE("old27") + AXE("lifestyle", "Oldmoney", "cy_n", "cy_st", "ly_sw_st") + [E(G["dna_sum"]["fail_by_item"].get("Oldmoney · 조직감", 0), "Oldmoney 조직감 기준 미달 모델 수", "gap.dna_sum.fail_by_item")]),
    dict(text=f"시장 추가 계산은 모델 {add_n}개를 냈습니다. 이와 별도로 시험 물량 상한은 Oldmoney × Comfortable Blouse {ao['n']}개가 한국 {n0(trial_k(ao))}pcs·중국 {n0(trial_c(ao))}pcs, "
              f"Street 여성 Semi Over 셔츠 {aw['n']}개가 한국 {n0(trial_k(aw))}pcs·중국 {n0(trial_c(aw))}pcs, Street × Comfortable 셔츠 {au['n']}개가 한국 {n0(trial_k(au))}pcs·중국 {n0(trial_c(au))}pcs입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값입니다. Street 여성 셔츠의 참고 모델은 중국 판매율이 중국 평균보다 낮았던 {nm26(WOM)}라, "
              f"이 모델은 체크가 아닌 다른 패턴으로 바꿔 시험할지 정합니다.",
         ev=[E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), AEV(io, "n", "Oldmoney 시장 추가 모델 수"), AEV(io, "trial.KOR.total", "Oldmoney 한국 시험 물량 상한(pcs)"), AEV(io, "trial.CHN.total", "Oldmoney 중국 시험 물량 상한(pcs)"),
             AEV(iw, "n", "Street 여성 시장 추가 모델 수"), AEV(iw, "trial.KOR.total", "Street 여성 한국 시험 물량 상한(pcs)"), AEV(iw, "trial.CHN.total", "Street 여성 중국 시험 물량 상한(pcs)"),
             AEV(iu, "n", "Street 공용 시장 추가 모델 수"), AEV(iu, "trial.KOR.total", "Street 공용 한국 시험 물량 상한(pcs)"), AEV(iu, "trial.CHN.total", "Street 공용 중국 시험 물량 상한(pcs)"),
             E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없고, 라벨 판정 칸이 없어 모두 '근거 없음'입니다. 주간 갱신에서 {BORD}가 들어오거나 RAW 모델이 바뀌면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27")),
]
rules = [f"WS는 {S26} 판매 모델이 적고 라벨 칸 값이 거의 하나뿐이라 라벨값·조합 판정을 하지 않았습니다. {S27} RAW 모델 판정은 모두 '근거 없음'입니다.",
         f"라이프스타일 × 핏: {S26} 지금 판매율을 {SW} 판매율, WS 평균과 비교합니다. 모델이 1~2개면 신호로만 봅니다.",
         f"{PLAN} 물량: {BORD}가 없는 모델의 물량은 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 시험 물량은 상한이고 선발주에 더하지 않습니다.",
         "컬러: 컬러 계열은 컬러 단위가 5개 이상이고 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 봅니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다.",
        f"{S27} RAW 모델 {CNT['n27']}개에는 {BORD}가 없고, 라벨 판정 칸이 없어 모델 판정이 모두 '근거 없음'입니다.",
        f"{S26} 판매 모델은 {O['n26']}개뿐이고 Semi Over 모델은 여성 모델 1개라, 핏 차이와 성별 차이를 나눠 보지 못했습니다.",
        f"{S27} RAW의 Oldmoney × Comfortable·Semi Over, Sportive, Wellness 칸은 {S26} 판매가 없습니다.",
        "WS에는 중국 매장 조사(VOC) 자료가 없습니다.",
        "티몰 셔츠 상위 상품에는 여성 셔츠가 많아, MLB UNISEX 셔츠와 같은 시장으로 보기 어렵습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라이프스타일 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"Over 셔츠 판매율이 {S26A} {f1(fOv['cy_st'])}%로 Semi Over {f1(fSo['cy_st'])}%보다 높은데 {S27} RAW에는 Over 모델이 {fOv['ny_n']}개이기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하되 Street 체크 셔츠 {CNT['st27']}개의 핏을 Over로 바꿀지 본발주 전에 정합니다.",
    f"· 판매 — {S26} 판매율은 {SW}보다 낮지만 판매량은 {f1(abs(yoy['ALL']))}% 많고, 판매의 {f1(top_pct)}%가 플란넬 체크 셔츠 1개에서 나왔습니다.",
    f"· 물량 — {S27} RAW에는 {BORD}가 없어, {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 중국 — 여성 Semi Over 체크 셔츠가 중국 입고의 {f1(wom_chn_pct)}%였는데 중국 판매율은 중국 평균보다 낮았습니다.",
    f"· 시장 — RED 셔츠 착장의 {f1(rd['design']['dist']['Blouse'])}%가 Blouse라, Oldmoney × Comfortable Blouse를 시험 물량 상한으로 계산했습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=AXE("FIT_INFO1", "Over", "cy_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_st") + CE("rec", "st27") + [yoy_ev[0], TOPE[3], ONE, WOME[2], R("market.red.season.design.dist.Blouse", "RED Blouse 비중(%)")])

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 — 새 판 계획(RAW 유지·선발주 없음·본발주 때 물량·시장 추가 상한)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 유지합니다. {BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정하고, 늘어난 입고만큼 팔리는지 그때 다시 봅니다.",
               ev=CE("n27")),
    "I2": dict(text=f"{S27} RAW의 Street 체크 셔츠 {CNT['st27']}개는 모두 Semi Over라, 본발주 전에 이 {CNT['st27']}개를 Over 핏으로 바꿀지 정합니다.",
               ev=CE("st27")),
    "I3": dict(text=f"{S27} RAW의 Corduroy 모델 {wCd['ny_n']}개는 한국 본발주 때 먼저 보고, 중국 Corduroy 물량은 {CHK} 중국 판매율을 보고 정합니다.",
               ev=[AX("WEAVE", "Corduroy", "ny_n", AXL["ny_n"])]),
    "I4": dict(text=f"{S27} RAW 여성 모델 {CNT['wom27']}개는 유지하고, 시장 추가 여성 Semi Over 셔츠는 시험 물량 상한까지만 넣습니다. 이 모델을 체크가 아닌 다른 패턴으로 바꿔 시험할지 본발주 전에 정합니다.",
               ev=CE("wom27")),
    "I5": dict(text=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정합니다.", ev=[]),
    "I6": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. 정가가 비어 있는 {S27} RAW 모델은 {S26} 한국 정가를 기준으로 입력하고, 같은 정가를 받을 이유(원단 두께·등판 레터링)를 품평에서 확인합니다.",
               ev=[]),
}
# 옛 FW 원고에서 넘어온 화면 문장 중 문장 명확성 금지 표현(clarity_check)을 뜻을 바꾸지 않고 고친 표(override·r84 단계 FW에서 적용) — 화면 검사 후 채움
fw_fix = [
    ["크게 강하지 않았습니다", "중국 평균보다 크게 높지 않았습니다"],
    ["주간 판매는 시즌 누적 판매율만큼 강하지 않습니다", "주간 판매 비중은 시즌 누적 판매율만큼 높지 않습니다"],
    ["가장 약한 여성 Semi Over 체크", "판매율이 가장 낮은 여성 Semi Over 체크"],
    ["전체 26.4%로 가장 약했는데", "전체 26.4%로 판매율이 가장 낮았는데"],
    ["에스콰이어가 고른", "에스콰이어 매거진이 고른"],
    ["MLB 중국 1위가 면 플란넬 체크인 것과 같은 방향입니다", "MLB 중국 판매율 1위가 면 플란넬 체크인 결과와 일치합니다"],
    ["회의 지적과 판매가 같은 방향입니다", "회의 지적과 판매 결과가 일치합니다"],
    ["Over 핏은 두 나라 모두 강했고", "Over 핏 판매율은 두 나라 모두 그 나라 평균보다 높았고"],
    ["black·beige와 Heavy 면은 강했고, pink·blue는 약했습니다", "black·beige와 Heavy 면은 판매율이 평균보다 높았고, pink·blue는 평균보다 낮았습니다"],
    ["두 나라 모두 약한 것은", "두 나라 모두 판매율이 그 나라 평균보다 낮은 것은"],
    ["중국 Corduroy(25.6%)가 가장 약했습니다", "중국 Corduroy(25.6%)의 판매율이 가장 낮았습니다"],
    ["약했던 것", "평균보다 낮았던 것"],
    ["MLB가 가격으로 겨루지 않는 구간", "MLB 정가보다 낮은 가격 구간"],
    ["MLB 체크 셔츠는 가격으로 겨루지 않고", "MLB 체크 셔츠는 정가를 낮추지 않고"],
    # 12/21 전체 글 읽기 — 27F 선발주가 없는 WS에 맞지 않는 공통 문장·옛 FW 원고의 옛 구성안·옛 숫자를 고친다
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 27FW에 유지합니다.",
     "26F·25F 두 해 모두 판매율이 높았던 사양의 27F 모델은 없지만 뺄 근거도 없기 때문에, 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["제외 모델이 없어 옮겨 올 물량이 없으므로 27FW 물량은 27F 선발주와 같습니다.",
     "27F 선발주가 없어 27FW 물량은 2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다."],
    ["유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    [", MLB는 그 구성의 모델을 27FW에 더합니다", ", 그 구성의 모델을 27FW에 시험 물량으로 더합니다"],
    ["MLB는 3묶음(", "27FW에는 시장 추가 3묶음("],
    ["), 모두 3개를 더합니다.", ")에서 모두 3개를 더합니다."],
    [", MLB는 이 모델들의 사양을 바꿉니다", ", 이 모델들의 사양을 바꿉니다"],
    ["MLB는 유지하는 27F 모델 중", "유지하는 27F 모델 중"],
    ["MLB는 시장 추가 모델 중", "시장 추가 모델 중"],
    ["MLB는 무신사가 입점 채널이 아니라", "무신사는 MLB 입점 채널이 아니라"],
    ["MLB는 27F RAW 모델", "27F RAW 모델"],
    ["모델 수를 27F 선발주 ", "모델 수를 27F RAW "],
    ["물량 ${VR} ${n0(o.vr)} → ${PL} 제안 <b>${n0(o.vt)}pcs</b>", "물량 <b>본발주 때 결정</b>"],   # 라이프스타일 카드 물량 줄(JS 템플릿 안 글자만 바꿈)
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 27FW에 유지합니다.", "26F·25F 두 해 모두 판매율이 높았던 사양의 27F 모델은 없지만 뺄 근거도 없기 때문에, 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    ["적기 때문에, 그 구성의 모델을 27FW에 더합니다.", "적기 때문에, 그 구성의 모델을 27FW에 시험 물량으로 더합니다."],
    ["MLB 26F 판매와 27F 선발주에서 판매율이 높았던", "MLB 26F 판매와 27F RAW에서 판매율이 높았던"],
    ["최근 3주 Street 전체 주간 판매는 233pcs, 263pcs, 215pcs로", "최근 3주 Street 전체 주간 판매는 2주 전 233pcs, 지난주 263pcs, 이번 주 215pcs로"],
    ["이번 주 Street 전체 판매는 259pcs로, 2주 전 256pcs·지난주 233pcs와 비슷합니다.", "이번 주 Street 전체 판매는 215pcs로, 2주 전 233pcs·지난주 263pcs보다 적습니다."],
    ["2주 전 233pcs → 지난주 233pcs → 이번 주 215pcs", "2주 전 233pcs → 지난주 263pcs → 이번 주 215pcs"],
    ["\"label\": \"black 판매율(전체)\", \"value\": \"53.3%\"", "\"label\": \"black 판매율(전체)\", \"value\": \"51.8%\""],
    ["beige 53.3%", "brown 53.3%"],
    ["beige는 53.3%였고", "brown은 53.3%였고"],
    ["27F에는 Semi Over 베이직 체크를 Over × Heavy 면 플란넬로 바꾸고, 백레터링 플란넬 후속의 pink 계열 컬러 1개를 26F 전체 판매율 53.3%였던 beige로 바꿉니다.",
     "27FW 본발주 전에는 27F RAW의 Street Semi Over 체크 셔츠 2개를 Over 핏으로 바꿀지 정하고, 컬러는 2027년 3월 26F 마감 컬러별 판매율을 보고 정합니다."],
    ["27F 한국에는 Street × Over 체크셔츠와 Oldmoney × Over Corduroy 셔츠를 내고, 중국은 Street × Over 물량을 26F 중국 입고보다 늘리며 Street × Semi Over 베이직 체크는 핏을 Over로 바꿉니다.",
     "27FW 물량은 두 지역 모두 2027년 3월 26F 마감 판매율을 보고 본발주 때 정하고, 27F RAW의 Street Semi Over 체크 셔츠 2개는 본발주 전에 Over 핏으로 바꿀지 정합니다."],
    ["적정 입고는 지난 시즌 판매 속도만 본 물량이고, 권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다.",
     "적정 입고는 지난 시즌 판매 속도만 본 참고 물량이고, 27FW 물량은 27F 선발주가 없어 본발주 때 정합니다."],
    ["한국 판매량 +56.5%(MLB 의류 한국 -14.0%)", "한국 판매량 +56.2%(MLB 의류 한국 -14.9%)"],
    ["중국 판매량 +32.7%(MLB 의류 중국 +0.6%)", "중국 판매량 +33.3%(MLB 의류 중국 +0.8%)"],
    ["+56.5% (의류 -14.0%)", "+56.2% (의류 -14.9%)"],
    ["+32.7% (의류 +0.6%)", "+33.3% (의류 +0.8%)"],
    ["판매량은 56.5% 늘었습니다", "판매량은 56.2% 늘었습니다"],
    ["한국 판매량은 +56.5%였습니다", "한국 판매량은 +56.2%였습니다"],
    ["MLB 의류 한국 전체는 -15.2%였습니다", "MLB 의류 한국 전체는 -14.9%였습니다"],
    ["한국 Oldmoney 주간 판매 비중은 이번 주 27.8%로 2주 전 52.4%보다 낮아졌습니다.",
     "한국 Oldmoney 주간 판매 비중은 이번 주 66.7%로 2주 전 44.0%보다 높았지만, 한국 주간 판매가 15pcs 안팎이라 신호로만 봅니다."],
    ["한국 이번 주 Oldmoney 비중도 2주 전보다 낮아져 신호로 봅니다.", "한국 주간 판매도 15pcs 안팎이라 신호로 봅니다."],
    ["다만 한국 이번 주 판매에서 Oldmoney 비중은 66.7%로 2주 전 44.0%보다 낮아져, 주간 판매 비중은 시즌 누적 판매율만큼 높지 않습니다.",
     "한국 이번 주 판매에서 Oldmoney 비중은 66.7%로 2주 전 44.0%보다 높았지만, 한국 주간 판매가 15pcs 안팎이라 신호로만 봅니다."],
    ["모델이 3개 이상인 값만 비교했고, 27FW는 27F 라벨 기준 기본 구성 '+D83.nbase+'개로 셉니다.",
     "모델이 3개 이상인 값만 비교했는데, 26F 우븐 셔츠 판매 모델이 4개뿐이라 비교할 값이 없습니다."],
    ["27FW 컬러 물량 = 27FW 모델 물량", "27F 선발주가 없어 아래 컬러 물량 표는 비어 있고, 본발주 때 다시 계산합니다. 27FW 컬러 물량 = 27FW 모델 물량"],
    ["두 해 모두 높았던 조합 안 컬러 계열 판매율", "두 해 모두 높았던 조합 안 컬러 계열 판매율 — 두 해 모두 높았던 조합이 없어 비어 있습니다"],
    ["27F 모델이 없어, 27F 선발주 모델의 27FW 물량은 27F 선발주와 같습니다", "27F 모델이 없고 27F 선발주도 없어, 27FW 물량은 2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다"],
    ["27F 선발주 모델의 27FW 물량은 27F 선발주와 같습니다", "27FW 물량은 2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다"],
    ["27FW 한국 물량은 27F 한국 선발주 0pcs에서 0pcs로, 중국 물량은 27F 중국 선발주 0pcs에서 0pcs로 정합니다.", "27F 선발주가 없어 한국·중국 물량도 본발주 때 정합니다."],
    ["MLB 한국 26F 176,000원", "MLB 한국 26F 159,000~169,000원"],
    ["MLB 26F 176,000원", "MLB 26F 159,000~169,000원"],
    ["시험 물량은 27F 선발주 총량에 더합니다.", "시험 물량은 본발주 물량에 더합니다."],
    ["Corduroy을", "Corduroy를"],
    ["27FW 라이프스타일별 모델 수는 27F 선발주 대비 Street", "27FW 라이프스타일별 모델 수는 27F RAW 대비 Street"],
    ["Sportive 1개에서 1개로, Wellness 1개에서 1개로 바꿉니다", "Sportive 1개와 Wellness 1개는 그대로 둡니다"],
    ["Sportive 1개에서 1개. Wellness 1개에서 1개.", "Sportive 1개 그대로. Wellness 1개 그대로."],
    ["한국 0pcs·중국 0pcs", "물량은 본발주 때 결정"],
    ["13개로 구성합니다. 물량은 0pcs입니다.", "13개로 구성합니다. 물량은 27F 선발주가 없어 본발주 때 정합니다."],
    ["26F는 2026-12-06 주까지", "26F는 2026-12-20 주까지"],
    ["\"role\": \"MLB 27F 발주\"", "\"role\": \"MLB 27F RAW\""],
]
from ne_build import check as _nb_check  # noqa: E402
_ie = []
for _k, _b in insight_so.items():
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))

out = dict(stem=STEM, title=f"WS {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="핏",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Street 체크 셔츠 {CNT['st27']}개를 Over 핏으로 바꿀까?", options=["Over 핏으로 바꿉니다", "Semi Over 그대로 둡니다"],
                    recommend="Over 핏으로 바꿉니다", why=p5[0]["text"]),
               dict(question="시장 추가 Street 여성 Semi Over 셔츠를 체크로 시험할까?", options=["체크로 시험합니다", "체크가 아닌 다른 패턴으로 바꿔 시험합니다"],
                    recommend="체크가 아닌 다른 패턴으로 바꿔 시험합니다", why=p5[2]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, {"top_pct": top_pct, "so_pct": so_pct, "wom_chn_pct": wom_chn_pct, "stor_up": stor_up}, "claims", [(c["key"], c["grade"]) for c in claims])
