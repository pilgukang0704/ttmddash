"""12/21 새 판 DR(데님 셔츠) FW 원고 — ne_write_WS_FW.py(FW 짧은 판 틀)와 ne_write_DR.py(28S 데님 셔츠 말)를 합친 판.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그 결과를 반영했는가 → 27FW 방향.
DR FW 사정(12/20 기준 자료에서 읽음, 숫자는 모두 calc·팩·gap에서 가져온다)
  - 26F 판매 모델 5개 · 25F 11개 · 27F RAW 6개. 27F 선발주는 한 모델도 없다 → 27FW 물량은 이 페이지에서 정하지 않는다.
  - 라벨 판정 칸이 없다(ne_label_pick: 모든 칸 '값 1개뿐') → calc singles·combos 가 비어 27F 모델 6개 판정은 모두 '근거 없음'.
  - 26F 판매율 47.0%는 25F 같은 주 28.6%보다 높지만, 입고를 76.5% 줄인 결과다(판매량 −61.5%). 판매의 91.6%가 중국.
  - 조직 Twill은 26F·25F 두 해 모두 가장 낮은데 27F RAW 6개 중 4개가 Twill이고 Jacquard는 0개다. 26F·25F 판매 모델은 모두 Over인데 27F RAW는 5개가 Semi Over.
  - 한국은 26F 모델 1개(바시티 로고, 입고 600pcs). 시장 자료(티몰 데님 셔츠 33개·무신사 17개·인스타 10건·RED 5건)가 적다. 중국 매장 VOC 없음.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=DR python scripts/ne_write_DR_FW.py  →  analysis/new/DR.json
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DR", "DR"
SN = ne_season.get(STEM)
assert SN.fw, "DR FW 원고는 FW 스템에서만 돈다"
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

# ── 팩 축(라이프스타일·핏·조직 등) ─────────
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
fOv, fSo = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over")
wTw, wSl, wJb, wSh = AXR("WEAVE", "Twill"), AXR("WEAVE", "Slub"), AXR("WEAVE", "Jacquard (Broken Twill)"), AXR("WEAVE", "Shine")
gSm = AXR("GRAPHIC", "Small & Medium Logo")

# ── 센 수 · 계산 ───────────────────────────────────────────────
by_ls = lambda v: [m for m in M if m["lifestyle"] == v]
old27, st27 = by_ls("Oldmoney"), by_ls("Street")
so27 = [m for m in M if m["fit"] == "Semi Over"]
wom27 = [m for m in M if m["code"].startswith("3F")]
tw27 = [c for c, s in NY.items() if (s.get("labels") or {}).get("WEAVE") == "Twill"]
pre_m = [m for m in M if m["pre"]]
CNT = {"n27": len(M), "cut": sum(m["verdict"] == "제외 후보" for m in M), "nob": sum(m["verdict"] == "근거 없음" for m in M), "pre": len(pre_m),
       "old27": len(old27), "st27": len(st27), "so27": len(so27), "wom27": len(wom27), "tw27": len(tw27), "up": 0, "hold": 0, "shift": 0,
       "change": len(PL["change"]), "none": 0}
CNT["nopre"] = CNT["n27"] - CNT["pre"]
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["tw_after"] = CNT["tw27"] - 2
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "nob": "근거 없음 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "old27": f"{S27} RAW Oldmoney 모델 수", "st27": f"{S27} RAW Street 모델 수", "so27": f"{S27} RAW Semi Over 모델 수", "wom27": f"{S27} RAW 여성 모델 수",
      "tw27": f"{S27} RAW Twill 모델 수", "tw_after": "Twill 2개를 바꾼 뒤 Twill 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "shift": "지역 재배정 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} RAW가 없는 모델 수", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
TWO = E(2, "바꿀지 정하는 Twill 모델 수", "센 수: 3ADRA0374 · 3ADRS0174")
ONE = E(1, "모델 1개", "센 수")

JAC, SLB, WSL, FADE, VAR = "3ADRM1164", "3ADRG0164", "3FDRG2264", "3ADRM0164", "3ADRV0164"
MONO27, MEGA27 = "3ADRA0374", "3ADRS0174"
stor_cy, stor_sw = SM("TTL", "cy", "stor"), SM("TTL", "ly_same_week", "stor")
stor_dn = round((1 - stor_cy / stor_sw) * 100, 1)
STORE = [SE("TTL", "cy.stor", f"{S26} 입고(pcs)"), SE("TTL", "ly_same_week.stor", f"{SW} 입고(pcs)"), E(stor_dn, f"{S26} 입고가 {SW}보다 적은 비율(%)", f"계산: 1 − {S26} 입고 ÷ {SW} 입고")]
chn_share = I["brand_region"]["this"]["chn_share"]
CHSE = E(chn_share, f"{S26} 데님 셔츠 판매 중 중국 비중(%)", "pack.internal.brand_region.this.chn_share")
kor_stor = SM("KOR", "cy", "stor")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 데님 셔츠(DR) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"판매율은 {SW}보다 높지만 {S26} 판매량은 {SW}보다 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% 적습니다. {S26} 입고가 {SW}보다 {f1(stor_dn)}% 적어 판매율이 올라갔습니다. "
                     f"{S26} 판매 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다. "
                     "DR은 모델이 적고 라벨 칸 값이 거의 하나뿐이라, 컬럼별 라벨 판정 대신 라이프스타일·조직·핏과 모델별 판매율, 시장 비교를 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + STORE + [R("own.n26", f"{S26} DR 판매 모델 수"), R("own.n25", f"{S25} DR 모델 수"), R("own.n27", f"{S27} RAW 모델 수")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 {S25} 마감 판매율과 바로 비교하지 않고, 팩에 있는 {SW} 판매율과 비교했습니다. "
                      f"{S26} 판매 모델이 적어 라이프스타일·조직·핏 값과 모델별 판매율을 DR 평균과 비교했고, 모델 1~2개의 결과는 신호로만 적었습니다. "
                      f"{S27} RAW 모델은 라벨 판정 칸이 없어 모두 '근거 없음'으로 판정됐습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="조직 · Twill 두 해 모두 가장 낮음",
         text=f"조직 Twill 모델 {wTw['cy_n']}개의 {S26A} 판매율은 {f1(wTw['cy_st'])}%로 DR 평균 {f1(st_now['ALL'])}%보다 낮았고, {S25} 마감 판매율도 {f1(wTw['ly_cl_st'])}%로 {S25} 평균 {f1(st_cl['ALL'])}%보다 낮았습니다. "
              f"Slub 모델 {wSl['cy_n']}개는 {f1(wSl['cy_st'])}%, Jacquard (Broken Twill) 모델 {wJb['cy_n']}개는 {f1(wJb['cy_st'])}%였습니다. "
              f"그런데 {S27} RAW {CNT['n27']}개 중 Twill이 {wTw['ny_n']}개, Slub {wSl['ny_n']}개, Shine {wSh['ny_n']}개이고 Jacquard는 {wJb['ny_n']}개입니다.",
         ev=AXE("WEAVE", "Twill", "cy_n", "cy_st", "ly_cl_st", "ny_n") + AXE("WEAVE", "Slub", "cy_n", "cy_st", "ny_n") + AXE("WEAVE", "Jacquard (Broken Twill)", "cy_n", "cy_st", "ny_n")
            + AXE("WEAVE", "Shine", "ny_n") + [now_ev[0], cl_ev[0]] + CE("n27")),
    dict(tag="라이프스타일 · Oldmoney 두 해 모두 높음",
         text=f"Oldmoney 모델 {lsO['cy_n']}개의 {S26A} 판매율은 {f1(lsO['cy_st'])}%로 Street 모델 {lsS['cy_n']}개의 {f1(lsS['cy_st'])}%보다 높았고, {S25} 마감 판매율도 Oldmoney {f1(lsO['ly_cl_st'])}%, Street {f1(lsS['ly_cl_st'])}%였습니다. "
              f"{S25} Oldmoney는 모델 {lsO['ly_n']}개였습니다. {S27} RAW는 Oldmoney {lsO['ny_n']}개, Street {lsS['ny_n']}개입니다.",
         ev=AXE("lifestyle", "Oldmoney", "cy_n", "cy_st", "ly_cl_st", "ly_n", "ny_n") + AXE("lifestyle", "Street", "cy_n", "cy_st", "ly_cl_st", "ny_n")),
    dict(tag="핏 · 판매는 모두 Over, RAW는 Semi Over",
         text=f"{S26} 판매 모델 {fOv['cy_n']}개와 {S25} 모델 {fOv['ly_n']}개는 모두 Over 핏이었습니다. {S27} RAW는 Over {fOv['ny_n']}개, Semi Over {fSo['ny_n']}개로, "
              f"Semi Over는 두 시즌 모두 판매 이력이 없는 핏입니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "ly_n", "ny_n") + AXE("FIT_INFO1", "Semi Over", "ny_n")),
    dict(tag="중국 · 판매의 대부분",
         text=f"{S26} 데님 셔츠 판매의 {f1(chn_share)}%가 중국에서 나왔습니다. 중국 판매율 1위는 {nm26(JAC)} {f1(CY[JAC]['chn_st'])}%였고, "
              f"가장 낮은 모델은 {nm26(VAR)} {f1(CY[VAR]['chn_st'])}%(중국 평균 {f1(st_now['CHN'])}%)였습니다.",
         ev=[CHSE, S26E(JAC, "chn_st", f"{S26} 중국 판매율"), S26E(VAR, "chn_st", f"{S26} 중국 판매율"), now_ev[2], E(1, "판매율 순위 1위", "순위")]),
    dict(tag="한국 · 모델 1개",
         text=f"한국 {S26} 데님 셔츠는 {nm26(VAR)} 1개, 입고 {n0(kor_stor)}pcs였고 한국 판매율은 {f1(st_now['KOR'])}%({SW} {f1(st_sw['KOR'])}%)였습니다. "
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
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 Oldmoney × Over 모델 {CV('Oldmoney','Over','n_cy')}개의 {S26} 판매율이 {f1(CV('Oldmoney','Over','st_cy'))}%, Street × Over 모델 {CV('Street','Over','n_cy')}개가 {f1(CV('Street','Over','st_cy'))}%였습니다. "
                       f"{S27} RAW에는 Oldmoney × Over 모델이 {CV('Oldmoney','Over','n_base')}개, Street × Over 모델이 {CV('Street','Over','n_base')}개이고, "
                       f"Oldmoney × Semi Over {CV('Oldmoney','Semi Over','n_base')}개와 Street × Semi Over {CV('Street','Semi Over','n_base')}개는 {S26} 판매가 없는 칸입니다.",
                  ev=[CEL("Oldmoney", "Over", "n_cy", f"{S26} 모델 수"), CEL("Oldmoney", "Over", "st_cy", f"{S26} 판매율"), CEL("Street", "Over", "n_cy", f"{S26} 모델 수"), CEL("Street", "Over", "st_cy", f"{S26} 판매율"),
                      CEL("Oldmoney", "Over", "n_base", f"{S27} RAW 모델 수"), CEL("Street", "Over", "n_base", f"{S27} RAW 모델 수"), CEL("Oldmoney", "Semi Over", "n_base", f"{S27} RAW 모델 수"),
                      CEL("Street", "Semi Over", "n_base", f"{S27} RAW 모델 수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tmk, mu, ig, br, rd = MK["tmall"], MK["musinsa"], MK["insta"], MK["brands"], MK["red"]["season"]
tm = tmk["kw"]
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{K_(k)}.{f}", f"티몰 데님 셔츠 {K_(k)} · {lb}")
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

p2 = [
    dict(src="티몰", title="티몰 데님 셔츠는 여성 상품이 판매량의 76.0%였고, 크롭·민소매 상품의 상품당 판매량이 가장 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간 티몰 셔츠 판매량 상위 상품 중 상품명에 데님(牛仔)이 있는 상품 {n0(tmk['n'])}개의 판매량은 {n0(tmk['qty'])}개였습니다(MLB 제외). "
             f"여성(女) 상품은 상품 수의 {f1(tm[K_('여성')]['n_pct'])}%, 판매량의 {f1(tm[K_('여성')]['qty_pct'])}%였습니다. "
             f"상품당 판매량을 평균 100으로 놓으면 민소매·끈 {tm[K_('민소매')]['per_vs_all']}, 크롭 {tm[K_('크롭')]['per_vs_all']}, 라이오셀·텐셀 {tm[K_('라이오셀')]['per_vs_all']}이었고, "
             f"워싱·빈티지 {tm[K_('워싱')]['per_vs_all']}, 긴팔 {tm[K_('긴팔')]['per_vs_all']}, Over {tm[K_('Over')]['per_vs_all']}로 평균보다 적었습니다.",
         compare=f"티몰 데님 셔츠는 여성 크롭·민소매 상품이 많이 팔렸고, MLB {S26} 중국 판매는 UNISEX Over 긴팔 셔츠에서 나왔습니다. "
                 f"티몰에서 Over 상품의 상품당 판매량이 적은 결과는 MLB {S27} RAW에서 Semi Over 모델이 늘어난 방향과 같습니다. 다만 티몰 데님 셔츠는 {n0(tmk['n'])}개뿐이라 신호로 봅니다.",
         use=f"{PLAN} 중국 여성 데님 셔츠는 {S27} RAW 여성 모델 {CNT['wom27']}개를 유지하고, 크롭 여성 셔츠는 시장 추가 시험 물량 상한까지만 계산합니다.",
         ev=[R("market.tmall.n", "티몰 데님 셔츠 상품 수"), R("market.tmall.qty", "티몰 데님 셔츠 판매량"), TR_("여성", "n_pct", "상품 수 비중(%)"), TR_("여성", "qty_pct", "판매량 비중(%)"), E(100, "상품당 판매량 기준값(평균)", "정의")] +
            [TR_(k, "per_vs_all", "상품당 판매량(평균 100)") for k in ("민소매", "크롭", "라이오셀", "워싱", "긴팔", "Over")] + CE("wom27"),
         imgs=[x for k in ("크롭", "라이오셀") for x in tm[K_(k)]["top"][:2]], verdict={"텍스처": "자료 없음", "Over": "다름", "여성": "같음", "Comfortable": "자료 없음"}),
    dict(src="무신사", title="무신사 데님 셔츠 랭킹 17개는 Utility Shirt와 Button-up Shirt가 5개씩이었고, 상품명에는 포켓·워크가 가장 많았습니다",
         saw=f"무신사 셔츠 랭킹 중 데님 셔츠 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})에서 Utility Shirt는 {mu['design']['Utility Shirt']['n']}개(가운데 가격 {n0(mu['design']['Utility Shirt']['price_med'])}원), "
             f"Button-up Shirt는 {mu['design']['Button-up Shirt']['n']}개(가운데 가격 {n0(mu['design']['Button-up Shirt']['price_med'])}원)였습니다. "
             f"상품명 키워드는 포켓·워크가 {mu['kw'][MKW('포켓')]}개, 크롭이 {mu['kw'][MKW('크롭')]}개, 반팔이 {mu['kw'][MKW('반팔')]}개, 워싱이 {mu['kw'][MKW('워싱')]}개였고, 자카드·모노그램은 {mu['kw'][MKW('자카드')]}개였습니다.",
         compare=f"무신사 데님 셔츠 상위는 4~5만원대 워크 셔츠라, MLB {S26} 데님 셔츠(199,000~239,000원)와 가격대가 다릅니다. 자카드·모노그램 상품이 랭킹에 없는 결과는 MLB가 모노그램 자카드로 다른 브랜드와 구분될 수 있다는 뜻이기도 합니다.",
         use=f"{PLAN} 한국 데님 셔츠 수는 {CHK} 한국 판매율을 보고 정하고, 무신사 랭킹은 가격대가 달라 물량 근거로 쓰지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 데님 셔츠 수"), R("market.musinsa.design.Utility Shirt.n", "Utility Shirt 상품 수"), R("market.musinsa.design.Utility Shirt.price_med", "Utility Shirt 가운데 가격(원)"),
             R("market.musinsa.design.Button-up Shirt.n", "Button-up Shirt 상품 수"), R("market.musinsa.design.Button-up Shirt.price_med", "Button-up Shirt 가운데 가격(원)"),
             MU_("포켓"), MU_("크롭"), MU_("반팔"), MU_("워싱"), MU_("자카드"), S26E(VAR, "tag_price", "정가(원)"), S26E(JAC, "tag_price", "정가(원)")],
         verdict={"텍스처": "자료 없음", "Over": "자료 없음", "여성": "자료 없음", "Comfortable": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 데님 셔츠 후기는 핏·사이즈 이야기가 절반을 넘었습니다",
         saw=f"무신사 데님 셔츠 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"핏 이야기가 가장 많은 결과는 MLB {S27} RAW의 핏이 Over에서 Semi Over로 바뀌는 점을 품평에서 확인해야 한다는 뜻입니다.",
         use=f"{PLAN} 품평에서 Semi Over 모델의 어깨·품 크기를 {S26} Over 모델과 나란히 비교합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "두께·계절감", "촉감·소재")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"Over": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 데님 셔츠는 여유 핏이 65.4%, 레귤러 핏이 30.8%였습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 셔츠 {n0(br['n'])}개 중 Oldmoney(Premium) 브랜드 상품이 {n0(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['n'])}개였습니다. "
             f"핏은 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%였고, 기장은 숏 {f1(GM('len','숏(엉덩이)','경쟁사'))}%, 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%, 미드 {f1(GM('len','미드(허벅지)','경쟁사'))}%였습니다. "
             f"상품명으로는 오버·루즈 {f1(br['kw'][BK('오버')]['pct'])}%, 워싱 {f1(br['kw'][BK('워싱')]['pct'])}%, 자카드·모노그램 {f1(br['kw'][BK('자카드')]['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%, 레귤러 핏이 {f1(GA['fit']['레귤러']['mlb28'])}%입니다. "
                 "레귤러 핏과 미드 기장은 경쟁사보다 적습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Oldmoney와 Street(WOMEN'S) 라이프스타일의 Comfortable(레귤러) 핏으로 계산합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).n", "경쟁사 Oldmoney 상품 수"),
             GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"),
             GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), GE("len", "미드(허벅지)", "경쟁사", "경쟁사 미드 기장 비중(%)"), BR_("오버"), BR_("워싱"), BR_("자카드"),
             G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)"), G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)")],
         verdict={"텍스처": "다름", "Over": "같음", "여성": "자료 없음", "Comfortable": "같음"}),
    dict(src="네이버", title="네이버 데님 셔츠 검색량은 '데님셔츠'·'청남방' 모두 전년보다 줄었습니다",
         saw=f"{S26} 판매 기간({md(PK['naver_kwd']['window']['cy'][0])}~{md(PK['naver_kwd']['window']['cy'][1])}) 네이버 검색량은 '데님셔츠' {n0(NV[NVI['데님셔츠']]['cy'])}회(전년 같은 기간 대비 {NV[NVI['데님셔츠']]['yoy']}%), "
             f"'청남방' {n0(NV[NVI['청남방']]['cy'])}회({NV[NVI['청남방']]['yoy']}%), '여성청남방' {n0(NV[NVI['여성청남방']]['cy'])}회({NV[NVI['여성청남방']]['yoy']}%), '청셔츠' {n0(NV[NVI['청셔츠']]['cy'])}회({NV[NVI['청셔츠']]['yoy']}%)였습니다.",
         compare=f"한국 데님 셔츠 검색량이 줄었고, MLB 한국 {S26} 판매량도 {SW}보다 {f1(abs(yoy['KOR']))}% 적었습니다. 한국 판매율은 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 높습니다.",
         use=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정합니다.",
         ev=[NVE("데님셔츠", "cy", "검색량"), NVE("데님셔츠", "yoy", "전년 대비(%)"), NVE("청남방", "cy", "검색량"), NVE("청남방", "yoy", "전년 대비(%)"), NVE("여성청남방", "cy", "검색량"), NVE("여성청남방", "yoy", "전년 대비(%)"),
             NVE("청셔츠", "cy", "검색량"), NVE("청셔츠", "yoy", "전년 대비(%)"), yoy_ev[1], now_ev[1], sw_ev[1]],
         verdict={"텍스처": "자료 없음", "Over": "자료 없음", "여성": "자료 없음", "Comfortable": "자료 없음"}),
    dict(src="인스타", title="인스타 데님 셔츠 착장 10건은 대부분 Button-up Shirt·여유 핏이었습니다",
         saw=f"인스타 데님 셔츠 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 Button-up Shirt는 {f1(ig['design']['dist']['Button-up Shirt'])}%였고, "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다. 게시물이 적어 신호로만 봅니다.",
         compare=f"여유 핏이 대부분인 결과는 MLB {S26} Over 데님 셔츠가 팔린 결과와 같은 쪽입니다.",
         use=f"{PLAN} Semi Over 모델은 품평에서 여유 핏으로 보이는지 확인합니다.",
         ev=[R("market.insta.season_posts", "인스타 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.dist.Button-up Shirt", "Button-up Shirt 비중(%)"),
             R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)")],
         verdict={"Over": "같음", "여성": "자료 없음", "Comfortable": "다름"}),
    dict(src="RED", title="RED 데님 셔츠 착장 게시물 5건은 여유 핏과 레귤러 핏이 같은 비중이었습니다",
         saw=f"샤오훙수(RED) 데님 셔츠 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Button-up Shirt는 {f1(rd['design']['dist']['Button-up Shirt'])}%였고, "
             f"핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. 게시물이 적어 신호로만 봅니다.",
         compare=f"RED의 레귤러 핏 비중은 MLB {PLAN} 기본 구성의 레귤러 비중({f1(GA['fit']['레귤러']['mlb28'])}%)보다 큽니다.",
         use=f"중국 {PLAN} 시장 추가 모델은 Comfortable(레귤러) 핏으로 계산합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.Button-up Shirt", "RED Button-up Shirt 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)"), G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)")],
         verdict={"Over": "다름", "여성": "같음", "Comfortable": "같음"}),
]

claims = [
    dict(key="텍스처", claim="Slub·Jacquard 같은 텍스처 조직이 Twill보다 잘 팔린다", own=f"{S26} Twill {f1(wTw['cy_st'])}%로 Slub {f1(wSl['cy_st'])}%·Jacquard (Broken Twill) {f1(wJb['cy_st'])}%보다 낮음, {S25} 마감도 Twill이 가장 낮음",
         action=f"{S27} RAW Twill 모델 {CNT['tw27']}개 중 2개를 Jacquard·Slub로 바꿀지 본발주 전에 정함"),
    dict(key="Over", claim="데님 셔츠는 여유 핏이 팔린다", own=f"{S26}·{S25} 판매 모델은 모두 Over(Semi Over 판매 이력 없음)", action=f"{S27} RAW Semi Over 모델 {CNT['so27']}개는 품평에서 여유 핏으로 보이는지 확인"),
    dict(key="여성", claim="중국 데님 셔츠 시장은 여성 상품이 중심이다", own=f"{S26} 여성 모델 1개의 판매율은 DR 평균과 비슷함", action=f"{S27} RAW 여성 모델 {CNT['wom27']}개 유지, 여성 셔츠 추가는 시험 물량 상한까지만"),
    dict(key="Comfortable", claim=f"레귤러(Comfortable) 핏은 시장 비중보다 MLB {PLAN} 구성이 작다", own=f"{S26} Comfortable 모델 없음(자사 판매 근거 없음)", action="Oldmoney·Street(WOMEN'S) × Comfortable 1개씩을 시험 물량 상한으로 계산"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same, diff = sum(v == "같음" for v in vs.values()), sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")
claims[0]["grade"] = "조건부(자사 판매만)"
claims[3]["grade"] = "시장만(자사 판매 없음)"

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
    ("Oldmoney 모노그램·텍스처 데님 셔츠", old27,
     f"Oldmoney 모델의 {S26A} 판매율은 {f1(lsO['cy_st'])}%로 DR 평균 {f1(st_now['ALL'])}%보다 높았고, 그중 Jacquard 모노그램 셔츠({JAC})가 {f1(CY[JAC]['st'])}%였습니다. "
     f"{S27} RAW Oldmoney {CNT['old27']}개에는 Jacquard 모델이 없습니다.",
     AXE("lifestyle", "Oldmoney", "cy_st") + [now_ev[0], S26E(JAC, "st", f"{S26} 판매율")] + CE("old27"), [JAC, FADE]),
    ("Street 메가그램·여성 크롭 데님 셔츠", st27,
     f"Street 모델의 {S26A} 판매율은 {f1(lsS['cy_st'])}%였고, Slub 메가그램 셔츠({SLB})가 {f1(CY[SLB]['st'])}%, Twill 바시티 로고 셔츠({VAR})가 {f1(CY[VAR]['st'])}%였습니다. "
     f"{S27} RAW Street {CNT['st27']}개 중 여성 모델이 {CNT['wom27']}개입니다.",
     AXE("lifestyle", "Street", "cy_st") + [S26E(SLB, "st", f"{S26} 판매율"), S26E(VAR, "st", f"{S26} 판매율")] + CE("st27", "wom27"), [SLB, WSL, VAR]),
]
rec_groups = []
for title, mm, why, wev, ev26 in GDEF:
    if not mm:
        continue
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)"), E(sum(1 for m in mm if m["pre"]), f"이 묶음 중 {BORD} 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 후보이고, 물량은 {CHK} 판매율을 보고 정합니다."
    rec_groups.append(dict(title=title, region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 아래 묶음은 {S26} 판매율이 더 높았던 Oldmoney, Street 순서로 놓았습니다.",
                 ev=CE("judged", "cut", "rec"))
cut_note = dict(text=f"제외 후보는 없습니다(제외 후보 {CNT['cut']}개). {S27} RAW 모델에 {BORD}가 없어 옮길 물량도 없습니다.", ev=CE("cut"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")
MKC = CO["market"]
color_blocks = [
    dict(tag=f"navy · 중국 입고 1위, 평균보다 조금 높음",
         text=f"중국 navy 컬러 단위(스타일 × 컬러) {FV('CHN','navy','n')}개는 중국 {S26} 입고의 {f1(FV('CHN','navy','stor_pct'))}%였고, 판매율은 {f1(FV('CHN','navy','st'))}%로 중국 컬러 단위 평균 {f1(CO['region']['CHN']['avg'])}%보다 조금 높았습니다. "
              f"차이가 5%p보다 작아 높다고 판정하지는 않았습니다.",
         ev=[FR("CHN", "navy", "n", "컬러 단위 수"), FR("CHN", "navy", "stor_pct", f"{S26} 입고 비중(%)"), FR("CHN", "navy", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균"),
             E(5, "판정 기준 차이(%p)", "규칙")]),
    dict(tag="시장 컬러",
         text=f"시장에서는 blue가 가장 많았습니다. 경쟁사 데님 셔츠 {n0(MKC['competitors']['all']['n'])}개 중 blue {MKC['competitors']['all']['dist']['blue']}%, navy {MKC['competitors']['all']['dist']['navy']}%였고, "
              f"무신사 데님 셔츠는 black {MKC['musinsa']['dist']['black']}%, blue {MKC['musinsa']['dist']['blue']}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n"), E(MKC["competitors"]["all"]["dist"]["blue"], "경쟁사 blue 비중(%)", "calc.color.market.competitors.all.dist.blue"),
             E(MKC["competitors"]["all"]["dist"]["navy"], "경쟁사 navy 비중(%)", "calc.color.market.competitors.all.dist.navy"), E(MKC["musinsa"]["dist"]["black"], "무신사 black 비중(%)", "calc.color.market.musinsa.dist.black"),
             E(MKC["musinsa"]["dist"]["blue"], "무신사 blue 비중(%)", "calc.color.market.musinsa.dist.blue")]),
    dict(tag=f"{PLAN} 컬러",
         text=f"{BORD}가 없어 {S27} 컬러 발주 비중도 아직 없습니다. 두 해 모두 확인된 컬러 계열이 없어, {PLAN} 컬러는 {CHK} 컬러별 판매율을 보고 본발주 때 정합니다.",
         ev=[], nocheck=True),
]
top_color = dict(text=f"중국 navy 컬러 단위가 중국 입고의 {f1(FV('CHN','navy','stor_pct'))}%였고 판매율이 {f1(FV('CHN','navy','st'))}%로 중국 평균과 비슷했기 때문에, "
                      f"{PLAN} 본발주 컬러는 {CHK} 컬러별 판매율을 보고 정합니다.",
                 ev=[FR("CHN", "navy", "stor_pct", f"{S26} 입고 비중(%)"), FR("CHN", "navy", "st", f"{S26} 판매율")])

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
io, ao = ADD["Oldmoney"]
iw, aw = ADD["Street(WOMEN'S)"]
add_n = sum(a["n"] for a in ADDS)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
TWE = AXE("WEAVE", "Twill", "cy_st", "ly_cl_st", "ny_n")
top_new = [
    dict(text=f"{S26A} 데님 셔츠 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 높지만 입고가 {f1(stor_dn)}% 줄어 판매량은 {f1(abs(yoy['ALL']))}% 적었기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 모두 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + yoy_ev[:1] + STORE[2:] + CE("rec")),
    dict(text=f"조직 Twill의 판매율이 {S26} {f1(wTw['cy_st'])}%, {S25} 마감 {f1(wTw['ly_cl_st'])}%로 두 해 모두 가장 낮은데 {S27} RAW {CNT['n27']}개 중 {wTw['ny_n']}개가 Twill이기 때문에, "
              f"Twill 모델 {CNT['tw27']}개 중 2개를 Jacquard·Slub로 바꿀지 본발주 전에 정합니다.",
         ev=TWE + CE("n27", "tw27") + [TWO]),
    top_color,
    dict(text=f"{S26}·{S25} 판매 모델이 모두 Over였는데 {S27} RAW는 {fSo['ny_n']}개가 판매 이력이 없는 Semi Over이기 때문에, 품평에서 Semi Over 모델이 여유 핏으로 보이는지 {S26} Over 모델과 나란히 확인합니다.",
         ev=AXE("FIT_INFO1", "Semi Over", "ny_n")),
]
p5 = [
    dict(text=f"{S26} Twill 모델 {wTw['cy_n']}개의 판매율은 {f1(wTw['cy_st'])}%로 Slub {f1(wSl['cy_st'])}%·Jacquard (Broken Twill) {f1(wJb['cy_st'])}%보다 낮았고, {S25} 마감에서도 Twill이 {f1(wTw['ly_cl_st'])}%로 낮았습니다. "
              f"그런데 {S27} RAW {CNT['n27']}개 중 {wTw['ny_n']}개가 Twill입니다. Oldmoney {nm27(MONO27)}는 Jacquard로, Street {nm27(MEGA27)}는 Slub로 바꿀지 본발주 전에 정합니다. "
              f"두 모델을 바꾸면 Twill 모델은 {CNT['tw27']}개에서 {CNT['tw_after']}개가 됩니다.",
         ev=AXE("WEAVE", "Twill", "cy_n", "cy_st", "ly_cl_st", "ny_n") + AXE("WEAVE", "Slub", "cy_st") + AXE("WEAVE", "Jacquard (Broken Twill)", "cy_st") + CE("n27", "tw27", "tw_after")),
    dict(text=f"{S26}·{S25} 판매 모델은 모두 Over였고, {S27} RAW Semi Over 모델 {fSo['ny_n']}개는 판매 이력이 없는 핏입니다. 티몰 데님 셔츠에서는 Over 상품의 상품당 판매량이 평균보다 적었고, "
              f"인스타 착장은 여유 핏이 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다. 두 자료가 엇갈려 핏은 바꾸지 않고, 품평에서 Semi Over 모델의 어깨·품을 {S26} Over 모델과 비교합니다.",
         ev=AXE("FIT_INFO1", "Semi Over", "ny_n") + [R("market.insta.fit.dist.여유(세미오버+)", "인스타 여유 핏 비중(%)")]),
    dict(text=f"시장 추가 계산은 모델 {add_n}개를 냈습니다. 이와 별도로 시험 물량 상한은 Oldmoney × Comfortable 미드 기장 셔츠 {ao['n']}개가 중국 {n0(trial_c(ao))}pcs, "
              f"Street 여성 Comfortable 셔츠 {aw['n']}개가 중국 {n0(trial_c(aw))}pcs입니다. 상한은 같은 라이프스타일 참고 모델의 {S26} 중국 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, "
              f"참고 모델에 한국 판매가 없어 한국 시험 물량은 계산하지 않았습니다.",
         ev=[E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), AEV(io, "n", "Oldmoney 시장 추가 모델 수"), AEV(io, "trial.CHN.total", "Oldmoney 중국 시험 물량 상한(pcs)"),
             AEV(iw, "n", "Street 여성 시장 추가 모델 수"), AEV(iw, "trial.CHN.total", "Street 여성 중국 시험 물량 상한(pcs)"), E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")]),
    dict(text=f"한국 {S26} 데님 셔츠는 모델 1개(입고 {n0(kor_stor)}pcs)라, 한국 모델 수와 물량은 {CHK} 한국 판매율을 보고 본발주 때 정합니다.",
         ev=[ONE, SE("KOR", "cy.stor", f"{S26} 입고(pcs)")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개에는 아직 {BORD}가 없고, 라벨 판정 칸이 없어 모두 '근거 없음'입니다. 주간 갱신에서 {BORD}가 들어오거나 RAW 모델이 바뀌면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27")),
]
rules = [f"DR은 {S26} 판매 모델이 적고 라벨 칸 값이 거의 하나뿐이라 라벨값·조합 판정을 하지 않았습니다. {S27} RAW 모델 판정은 모두 '근거 없음'입니다.",
         f"라이프스타일·조직·핏: {S26} 지금 판매율을 {SW} 판매율, {S25} 마감 판매율, DR 평균과 비교합니다. 모델이 1~2개면 신호로만 봅니다.",
         f"{PLAN} 물량: {BORD}가 없는 모델의 물량은 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 시험 물량은 상한이고 선발주에 더하지 않습니다.",
         "컬러: 컬러 계열은 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 봅니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다.",
        f"{S27} RAW 모델 {CNT['n27']}개에는 {BORD}가 없고, 라벨 판정 칸이 없어 모델 판정이 모두 '근거 없음'입니다.",
        f"{S26} 판매 모델은 {O['n26']}개뿐이고 모두 Over라, {S27} RAW Semi Over 모델의 판매를 비교할 자료가 없습니다.",
        f"한국 {S26} 판매 모델은 1개(입고 {n0(kor_stor)}pcs)뿐입니다.",
        "DR에는 중국 매장 조사(VOC) 자료가 없습니다.",
        f"티몰 데님 셔츠는 셔츠 상위 상품 중 상품명에 데님(牛仔)이 있는 {n0(tmk['n'])}개, 인스타는 {ig['season_posts']}건, RED는 {rd['posts']}건이라 시장 판단은 신호로 봅니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다."]

head_lines = [
    f"Twill 판매율이 {S26} {f1(wTw['cy_st'])}%·{S25} 마감 {f1(wTw['ly_cl_st'])}%로 두 해 모두 가장 낮은데 {S27} RAW {CNT['n27']}개 중 {wTw['ny_n']}개가 Twill이기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하되 Twill 2개를 Jacquard·Slub로 바꿀지 본발주 전에 정합니다.",
    f"· 판매 — {S26} 판매율은 {SW}보다 높지만 입고가 {f1(stor_dn)}% 줄어 판매량은 {f1(abs(yoy['ALL']))}% 적었습니다.",
    f"· 물량 — {S27} RAW에는 {BORD}가 없어, {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 중국 — 판매의 {f1(chn_share)}%가 중국이고, 한국은 모델 1개뿐입니다.",
    f"· 핏 — {S26}·{S25} 판매 모델은 모두 Over인데 {S27} RAW는 {fSo['ny_n']}개가 Semi Over라 품평에서 핏을 확인합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=TWE + CE("n27", "rec") + [TWO, STORE[2], yoy_ev[0], CHSE, ONE] + AXE("FIT_INFO1", "Semi Over", "ny_n"))

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 — 새 판 계획(RAW 유지·선발주 없음·본발주 때 물량·Twill 2개 변경 검토)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 유지합니다. {BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정하고, 입고를 줄여 올라간 판매율인지 그때 함께 봅니다.",
               ev=CE("n27")),
    "I2": dict(text=f"{S27} RAW Oldmoney 모델 {CNT['old27']}개를 유지하고, 중국 Oldmoney 물량은 {CHK} 중국 판매율을 보고 본발주 때 정합니다. 패널 모노그램 셔츠({MONO27})는 Jacquard 조직으로 바꿀지 본발주 전에 정합니다.",
               ev=CE("old27")),
    "I3": dict(text=f"Twill 모델 {CNT['tw27']}개 중 Oldmoney 패널 모노그램({MONO27})은 Jacquard로, Street 럭키 메가그램({MEGA27})은 Slub로 바꿀지 본발주 전에 정합니다. 두 모델을 바꾸면 Twill 모델은 {CNT['tw27']}개에서 {CNT['tw_after']}개가 됩니다.",
               ev=CE("tw27", "tw_after")),
    "I4": dict(text=f"한국 {S26} 데님 셔츠는 모델 1개뿐이라, 한국 모델 수와 물량은 {CHK} 한국 판매율을 보고 본발주 때 정합니다.", ev=[ONE]),
    "I5": dict(text=f"{PLAN} 한국 본발주 물량은 검색량보다 {CHK} 한국 판매율을 기준으로 정하고, 한국 출시 시점을 늦출지는 한국 MD가 검토합니다.", ev=[]),
    "I6": dict(text=f"{PLAN} 조직별 출시 주차는 {CHK} 주간 판매 흐름을 보고 본발주 때 정합니다.", ev=[]),
}
fw_fix = [
    # 12/21 전체 글 읽기 — 27F 선발주가 없는 DR에 맞지 않는 공통 문장·옛 FW 원고의 옛 구성안·옛 주간 숫자를 고친다
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 27FW에 유지합니다.",
     "26F·25F 두 해 모두 판매율이 높았던 사양의 27F 모델은 없지만 뺄 근거도 없기 때문에, 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["26F·25F 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 27FW에 유지합니다.",
     "26F·25F 두 해 모두 판매율이 높았던 사양의 27F 모델은 없지만 뺄 근거도 없기 때문에, 27F RAW 모델을 27FW에 모두 유지합니다."],
    ["유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    [", MLB는 그 구성의 모델을 27FW에 더합니다", ", 그 구성의 모델을 27FW에 시험 물량으로 더합니다"],
    ["적기 때문에, 그 구성의 모델을 27FW에 더합니다.", "적기 때문에, 그 구성의 모델을 27FW에 시험 물량으로 더합니다."],
    ["MLB는 2묶음(", "27FW에는 시장 추가 2묶음("],
    ["), 모두 2개를 더합니다.", ")에서 모두 2개를 더합니다."],
    [", MLB는 이 모델들의 사양을 바꿉니다", ", 이 모델들의 사양을 바꿉니다"],
    ["MLB는 유지하는 27F 모델 중", "유지하는 27F 모델 중"],
    ["MLB는 시장 추가 모델 중", "시장 추가 모델 중"],
    ["MLB는 무신사가 입점 채널이 아니라", "무신사는 MLB 입점 채널이 아니라"],
    ["MLB는 27F RAW 모델", "27F RAW 모델"],
    ["시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
     "시장 추가 모델 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."],
    ["모델 수를 27F 선발주 ", "모델 수를 27F RAW "],
    ["물량 ${VR} ${n0(o.vr)} → ${PL} 제안 <b>${n0(o.vt)}pcs</b>", "물량 <b>본발주 때 결정</b>"],   # 라이프스타일 카드 물량 줄(JS 템플릿 안 글자만 바꿈)
    ["MLB 26F 판매와 27F 선발주에서 판매율이 높았던", "MLB 26F 판매와 27F RAW에서 판매율이 높았던"],
    ["한국 26F 미출시 — 27F도 한국에 내지 않습니다", "26F 미출시 — 한국 출시 여부는 본발주 때 정합니다"],
    ["한국 26F 미출시(27F도 내지 않음)", "한국 26F 미출시(한국 출시 여부는 본발주 때 결정)"],
    ["시험 물량은 27F 선발주 총량에 더합니다.", "시험 물량은 본발주 물량에 더합니다."],
    ["27FW 라이프스타일별 모델 수는 27F 선발주 대비 Street", "27FW 라이프스타일별 모델 수는 27F RAW 대비 Street"],
    ["\"role\": \"MLB 27F 발주\"", "\"role\": \"MLB 27F RAW\""],
    ["27F 선발주 모델의 27FW 물량은 27F 선발주와 같습니다", "27FW 물량은 2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다"],
    ["27FW 컬러 물량 = 27FW 모델 물량", "27F 선발주가 없어 아래 컬러 물량 표는 비어 있고, 본발주 때 다시 계산합니다. 27FW 컬러 물량 = 27FW 모델 물량"],
    ["두 해 모두 높았던 조합 안 컬러 계열 판매율", "두 해 모두 높았던 조합 안 컬러 계열 판매율 — 두 해 모두 높았던 조합이 없어 비어 있습니다"],
    ["판매율이 두 해 모두 높았던 사양의 모델 0개는 늘릴 후보로 두되, 27F 선발주가 없어 물량은 본발주 때 정합니다.",
     "판매율이 두 해 모두 높았던 사양의 모델은 없어 27F RAW 모델을 모두 유지하고, 27F 선발주가 없어 물량은 본발주 때 정합니다."],
    ["판매율이 두 해 모두 높은 조합을 본발주 우선 후보로 두고 시장 빈칸을 채우기 때문에,", "27F RAW 모델을 모두 유지하고 시장 빈칸을 채우기 때문에,"],
    ["27FW DR은 27F RAW", "27FW 데님 셔츠는 27F RAW"],
    ["27FW DR 모델은", "27FW 데님 셔츠 모델은"],
    # PART 01 — 옛 구성안(확정처럼 쓴 문장)·숫자 불일치
    ["27F에는 이 Jacquard 조직을 Oldmoney 후속 모델에 옮깁니다.", "27F RAW Oldmoney 패널 모노그램(3ADRA0374)을 이 Jacquard 조직으로 바꿀지 본발주 전에 정합니다."],
    ["27F는 Twill 2개를 이 두 조직으로 바꿉니다.", "27F RAW Twill 2개를 이 두 조직으로 바꿀지 본발주 전에 정합니다."],
    ["전체 판매율 1위(56.3%)", "전체 판매율 1위(56.6%)"],
    ["\"stat\": \"전체 판매율 56.3%\"", "\"stat\": \"전체 판매율 56.6%\""],
    ["메가그램 빈티지 워싱(3ADRG0164)은 56.3%였지만", "메가그램 빈티지 워싱(3ADRG0164)은 56.6%였지만"],
    ["25F 마감 34.8%에 이어 가장 낮았습니다", "25F 마감 34.8%와 마찬가지로 조직 중 가장 낮았습니다"],
    ["25F 마감(34.8%)에 이어 가장 낮았습니다", "25F 마감(34.8%)과 마찬가지로 조직 중 가장 낮았습니다"],
    ["DNA의 '평범한 코튼 축소·단순 프린트 축소'와 같은 방향으로,", "DNA의 '평범한 코튼 축소·단순 프린트 축소'와 맞게,"],
    # PART 01 ③ 지역 — 옛 문장·틀린 값
    ["\"label\": \"중국 판매율(12/20 누적)\", \"value\": \"52.1%\"", "\"label\": \"중국 판매율(12/20 누적)\", \"value\": \"51.5%\""],
    ["27F 한국은 26F처럼 Street 모델 하나만 냅니다.", "27F 한국 출시 모델 수는 본발주 때 정합니다."],
    ["중국 판매 비중 91.6%는 MLB 의류 17개 아이템 중 2위지만 이것만으로 특징은 아닙니다.", "중국 판매 비중 91.6%는 MLB 의류 17개 아이템 중 2위입니다."],
    ["중국에서 가장 약한 라벨값은 조직 Twill", "중국에서 판매율이 가장 낮은 라벨값은 조직 Twill"],
    ["한국에서만 강한 라벨은 판단할 수 없습니다.", "한국에서만 판매율이 높은 라벨은 판단할 수 없습니다."],
    ["중국에서 가장 약한 것은 조직 Twill", "중국에서 판매율이 가장 낮은 것은 조직 Twill"],
    ["한국 MLB 주간 판매는 7→3→8pcs로 따라가지 않았습니다", "한국 MLB 주간 판매는 3→8→2pcs로 따라가지 않았습니다"],
    ["한국 주간 판매 7→3→8pcs(바시티 로고 1개)", "한국 주간 판매 3→8→2pcs(바시티 로고 1개)"],
    ["중국 주간 판매 80→44→37pcs, 그중 Street 51→20→23pcs", "중국 주간 판매 44→37→47pcs, 그중 Street 20→23→33pcs"],
    ["\"kor_s\": \"7→7→3pcs\"", "\"kor_s\": \"3→8→2pcs\""],
    ["\"chn_s\": \"64→80→38pcs\"", "\"chn_s\": \"44→37→47pcs\""],
    # PART 01 ④ 가격·출고·컬러 — 옛 주간 숫자·무신사 가운데값·컬러 계열
    ["두꺼운 Slub 빈티지 워싱의 중국 주간 판매는 11/29 주에 가장 많았고 가벼운 Jacquard는 12/20 주에 줄었습니다",
     "두꺼운 Slub 빈티지 워싱(Heavy)의 중국 주간 판매는 12/6 주 9pcs에서 12/20 주 15pcs로 늘었고 가벼운 Jacquard는 22pcs에서 13pcs로 줄었습니다"],
    ["중국에서 DARK INDIGO 빈티지 워싱은 56.3%, PINK 모노그램은 54.2%였고 VIOLET 바시티 로고는 34.5%였습니다.",
     "모델 전체 판매율은 DARK INDIGO 빈티지 워싱 56.6%, PINK 모노그램 54.2%, VIOLET 바시티 로고 34.5%였습니다."],
    ["무신사 데님셔츠 가격 가운데값은 39,800원", "무신사 데님셔츠 가격 가운데값은 36,895원"],
    ["무신사 가격 가운데 39,800원, 트릴리온 빈티지 우드 버튼 39,800원", "무신사 가격 가운데 36,895원, 트릴리온 빈티지 우드 버튼 36,895원"],
    ["무신사 데님셔츠 가격 가운데 39,800원", "무신사 데님셔츠 가격 가운데 36,895원"],
    ["무신사 데님셔츠 상위 상품 가격 가운데는 39,800원", "무신사 데님셔츠 상위 상품 가격 가운데는 36,895원"],
    ["중국 Slub 주간 판매는 31→21→18pcs로 11/29 주에 가장 많았습니다.", "중국 Slub 주간 판매는 21→18→21pcs(12/6~12/20 주)로 12월에도 유지됐습니다."],
    ["중국 Slub(Megagram) 주간 판매는 31→21→21pcs(11/29~12/20 주)로 11/29 주에 가장 많았고, Jacquard는 21→22→11pcs로 12/20 주에 줄었습니다.",
     "중국 Slub(Megagram) 주간 판매는 21→18→21pcs(12/6~12/20 주)로 12월에도 유지됐고, Jacquard는 22→11→13pcs로 12/6 주보다 줄었습니다."],
    ["한국은 blue가 한국 판매의 65.4%였고, white는 한국 판매율 27.0%로 blue 25.5%보다 높았습니다.",
     "한국은 navy 계열이 한국 판매의 65.8%였고, white는 한국 판매율 27.0%로 navy 26.0%보다 높았습니다."],
    ["MLB가 모은 럭셔리(Dior 가운데 3,200,000원)와 다른 대", "경쟁사 카탈로그의 럭셔리(Dior 가운데 3,200,000원)와 다른 가격대"],
    # PART 03 DNA 결론
    ["26F Twill 36.0%·Twill × Monogram 프린트 43.8%로 판매와 같은 방향입니다.", "26F Twill 36.0%·Twill × Monogram 프린트 43.8%라는 판매 결과와 일치합니다."],
    ["12/20 RAW Semi Over 5개·Over 1개와 같은 방향입니다.", "12/20 RAW Semi Over 5개·Over 1개와 맞습니다."],
    # 부록 기사 — 옛 물량안(중국 13,143pcs·모델당 2,006pcs)과 옛 주간 숫자
    ["중국 늘린 물량은 겉옷형 Oldmoney 3개에 싣습니다.", "중국 본발주 물량을 정할 때 겉옷형 Oldmoney 3개를 먼저 봅니다."],
    ["Slub로 바꾸는 럭키 메가그램은 Heavy 대신 Mid 중량으로 둡니다.", "럭키 메가그램을 Slub로 바꾸면 Heavy 대신 Mid 중량으로 둡니다."],
    ["Jacquard로 바꾸는 패널 모노그램(3ADRA0374)은 Mid 중량으로 둡니다.", "패널 모노그램(3ADRA0374)을 Jacquard로 바꾸면 Mid 중량으로 둡니다."],
    ["MLB 중국 데님셔츠 물량을 26F 중국 입고 9,720pcs에서 13,143pcs로 늘리는 근거 중 하나입니다.", "27FW 중국 본발주 물량을 정할 때 참고할 근거입니다(26F 중국 입고 9,720pcs)."],
    ["중국 전용으로 모델당 2,006pcs씩 시험하고 출시 4주 판매율로 리오더를 정합니다.", "본발주 물량을 작게 잡고 출시 4주 판매율로 리오더를 정할 후보입니다."],
    ["26F 데님셔츠 중국 Street 주간 판매가 11/22 주 40pcs에서 11/29 주 51pcs로 오른 것과 같은 방향입니다.",
     "26F 데님셔츠 중국 Street 주간 판매가 12/6 주 20pcs에서 12/20 주 33pcs로 오른 결과와 일치합니다."],
    ["Tencel Blend·Slub 조직은 FW27 소재 예측과 같은 방향입니다.", "Tencel Blend·Slub 조직은 FW27 소재 예측과 맞습니다."],
    # AI 판단 — 옛 주간 숫자·오타(13/29·13월)·출처 번호
    ["다만 중국 Street 주간 판매가 11/29 주 51pcs에서 12/20 주 33pcs로 줄어, 남은 기간 진도는 25F보다 느릴 수 있습니다.",
     "다만 이번 주 전체 판매 70pcs가 25F 같은 주 289pcs보다 75.8% 적어, 남은 기간 진도는 25F보다 느릴 수 있습니다."],
    ["마감까지 약 28%가 남았습니다", "마감까지 약 25%가 남았습니다"],
    ["또 Oldmoney 중국 주간 판매는 29→24→14pcs로 12월 두 주에 줄었습니다.", "또 Oldmoney 중국 주간 판매는 12/6 주 24pcs에서 12/13·12/20 주 14pcs로 줄었습니다."],
    ["한국 MLB 데님셔츠 주간 판매는 7→3→2pcs로", "한국 MLB 데님셔츠 주간 판매는 3→8→2pcs로"],
    ["Slub × Megagram 중국 판매는 13/29 주에 가장 많았고 12월 두 주에 줄었습니다", "Slub × Megagram 중국 주간 판매는 12월에도 유지됐고 Jacquard는 줄었습니다"],
    ["조직 Slub(Megagram) 중국 주간 판매는 13/29 주 21pcs로 최근 3주 중 가장 많았고 12/20 주에 18pcs로 줄었습니다. 같은 기간 Jacquard(Broken Twill) 중국 주간 판매는 22→22→13pcs로 12/20 주에 줄었습니다. Slub × Heavy의 중국 주간 판매는 9pcs에서 10pcs로 줄었습니다.",
     "조직 Slub(Megagram) 중국 주간 판매는 12/6 주 21pcs, 12/13 주 18pcs, 12/20 주 21pcs로 유지됐습니다. 같은 기간 Jacquard(Broken Twill) 중국 주간 판매는 22→11→13pcs로 12/6 주보다 줄었습니다. Slub × Heavy의 중국 주간 판매는 9→10→15pcs로 늘었습니다."],
    ["13월 말까지는 두꺼운 Slub 빈티지 워싱이 가벼운 Jacquard보다 중국 주간 판매가 많았습니다. 12/20 주에는 Heavy가 10pcs, Jacquard가 13pcs로 줄어 두 조직 모두 12월에 중국 주간 판매가 줄었습니다.",
     "기온이 내려간 12월에 두꺼운 Slub 빈티지 워싱(Heavy)은 중국 주간 판매가 늘었고, 가벼운 Jacquard는 줄었습니다."],
    ["'10월~13월 초 따뜻한 날씨에 수요가 약해졌다가 기온이 내려가며 개선'됐다고 했습니다[21]", "'10월~11월 초 따뜻한 날씨에 수요가 약해졌다가 기온이 내려가며 개선'됐다고 했습니다[26]"],
    ["주간 판매가 하루 수십 pcs 수준이라", "주간 판매가 한 주 수십 pcs 수준이라"],
    ["최근 3주 판매라 표본이 작고, 12/20 주에 Slub 판매가 줄어 13월의 흐름이 이어지는지 1/21에 다시 봅니다.", "최근 3주 판매라 표본이 작아, 12월의 흐름이 이어지는지 1/21에 다시 봅니다."],
]
from ne_build import check as _nb_check  # noqa: E402
_ie = []
for _k, _b in insight_so.items():
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))

out = dict(stem=STEM, title=f"DR {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="조직",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Twill 모델 2개를 Jacquard·Slub로 바꿀까?", options=["Jacquard·Slub로 바꿉니다", "Twill 그대로 둡니다"],
                    recommend="Jacquard·Slub로 바꿉니다", why=p5[0]["text"]),
               dict(question=f"{S27} RAW Semi Over 모델 {fSo['ny_n']}개의 핏을 바꿀까?", options=["Semi Over 그대로 두고 품평에서 확인합니다", "Over로 바꿉니다"],
                    recommend="Semi Over 그대로 두고 품평에서 확인합니다", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, {"stor_dn": stor_dn, "chn_share": chn_share}, "claims", [(c["key"], c["grade"]) for c in claims])
