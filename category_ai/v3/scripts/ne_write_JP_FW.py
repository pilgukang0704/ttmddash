"""12/21 새 판 JP(점퍼) FW 원고 — ne_write_DJ.py(FW 틀) · ne_write_JP.py(28S 점퍼 어휘·티몰 직접 집계)와 같은 출력 형식.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그것을 반영했는가 → 27FW 방향(무엇을 늘리고 줄일지).
숫자는 review/new/JP_calc.json · 팩(new/r79/override/packs/JP.json) · research/ne/gap_JP.json · research/ne/tmall_JP_26F_products.json 에서만 가져온다.
FW는 매주 다시 돌리므로 문장 속 숫자·모델 수는 모두 자료에서 읽는다. 방향이 문장과 어긋나면 assert 로 멈춘다(문장을 다시 써야 함).

JP FW 사정(12/20 기준)
  - 모델 수: 26F 18개 · 25F 14개 · 27F RAW 33개. 27F 선발주는 한국·중국 모두 0pcs(선발주 모델 없음) → 물량은 이 페이지에서 정하지 않는다.
  - 26F 판매율 46.2%(한국 29.0 · 중국 53.8)로 25F 같은 주 49.7%(47.0 · 51.8)보다 낮다. 판매량은 +20.2%(한국 −14.3 · 중국 +29.8) — 입고가 늘어난 결과.
  - 라벨 판정 칸 8개(제품 무게감 · 텍스처(Ra) · 조직 · 그래픽 · 안감(SLOT1: Single 홑겹 / Padding) · 겉감(SLOT2) · 종류(TYPE) · 원사 굵기).
  - 확실한 결과: 그래픽 Monogram Aop 전체·중국 높음(3개, 모두 중국 판매), Small & Medium Logo 전체·중국 낮음, 한국 Bomber 높음, 한국 조직 Plain 높음(26F Plain 3개가 울 바시티·페이크 레더·여성 유광으로 서로 다름 → 신호).
    확실한 조합은 없다(26F만 5개, 한국 26F만 2개).
  - 27F RAW 구성 변화: Oldmoney 7→26개, Small & Medium Logo 6→21개, 여성 4→12개, Light 4→11개, 겉감 Suede 1→6개(26F 스웨이드 1개 판매율 6.4%).
    26F에 덜 팔린 라벨값이 27F RAW에서 늘었다 → PART 5 점검.
  - 판정: 확대 후보 7(모노그램 5 + 한국 신호 2) · 유지(판단 보류) 21(대부분 중국 Small & Medium Logo 낮음) · 근거 없음 5 · 제외 후보 0.
  - 시장: 인스타·RED·경쟁사는 Zip-front Jacket이 가장 많고 MLB 27FW 기본 구성에는 0%. 레더·스웨이드 비중이 시장에서 크지만 MLB 26F 레더·스웨이드 판매율은 낮다(반대 근거).
    gap 조직 칸은 12/21 FW 분기(ne_market_gap: 겉감 칸 SLOT2_NM)로 다시 계산. 시장 추가 5묶음 8개, 모두 면 우븐(plain_woven).
  - 비어 있는 자료: 중국 매장 VOC 없음 · 27F 컬러 선발주 없음 · 27F 조직 이름이 섞여 있음(Double jqd·Double JQD, Plain·Plain Weave) · 칸 안 사양은 Sportive × Over 한 칸뿐.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=JP python scripts/ne_write_JP_FW.py  →  analysis/new/JP.json
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("NE_STEM", "JP")
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "JP", "JP"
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


def combo(reg, name):
    for i, f in enumerate(O["combos"][reg]):
        if f["name"] == name:
            return i, f
    raise KeyError((reg, name))


def CR(reg, name, field, label):
    i, f = combo(reg, name)
    return R(f"own.combos.{reg}.{i}.{field}", f"{RN_[reg]} · {name} · {label}")


def CV(reg, name, field):
    return combo(reg, name)[1][field]


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{O['singles'][col][val]['name']} · {RN_[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


def SN_(col, val):
    return R(f"own.singles.{col}.{val}.ny_n", f"{O['singles'][col][val]['name']} · {S27} RAW 모델 수")


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm27 = lambda code: f"{MM[code]['name']}({code})"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
disp = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())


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
now_ev = [SE(REG[r], "cy.st", f"{S26A} 판매율(%)") for r in REG]
sw_ev = [SE(REG[r], "ly_same_week.st", f"{SW} 판매율(%)") for r in REG]
cl_ev = [SE(REG[r], "ly_close.st", f"{S25} 마감 판매율(%)") for r in REG]
yoy_ev = [dict(SE(REG[r], "sale_yoy_same_week_pct", f"{SW} 대비 판매량 증감(%)"), abs=True) for r in REG]
down = lambda a, b: "낮습니다" if a < b else ("높습니다" if a > b else "같습니다")
updn = lambda x: "줄었" if x < 0 else "늘었"
gap_pp = lambda a, b: f1(abs(a - b))

# ── 팩 축 ────────────────────────────────────────────────────────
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
LS4 = ("Sportive", "Oldmoney", "Street")
ls = {v: AXR("lifestyle", v) for v in ("Sportive", "Oldmoney", "Street", "Wellness")}
up_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] > ls[v]["ly_sw_st"]]

# ── 27F RAW 판정 ────────────────────────────────────────────────
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
pre_m = [m for m in M if m["pre"]]
up_pre = [m for m in up_m if m["pre"]]
tba_m = [m for m in M if m["lifestyle"] in (None, "TBA")]
mono_m = [m for m in M if (m.get("labels") or {}).get("GRAPHIC") == "Monogram Aop"]
sml_m = [m for m in M if (m.get("labels") or {}).get("GRAPHIC") == "Small & Medium Logo"]
sml_hold = [m for m in sml_m if m["verdict"] == "유지(판단 보류)"]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "none": cnt.get(f"{S27} 발주 없음", 0), "hold_pre": sum(1 for m in hold_m if m["pre"]), "up": len(up_m), "hold": len(hold_m), "nob": len(nob_m), "change": len(PL["change"]),
       "pre": len(pre_m), "nopre": len(M) - len(pre_m), "up_pre": len(up_pre), "tba": len(tba_m), "mono": len(mono_m), "sml": len(sml_m), "sml_hold": len(sml_hold),
       "mono_up": sum(1 for m in mono_m if m["verdict"] == "확대 후보")}
CNT["judged"] = CNT["n27"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수", "up_pre": f"확대 후보 중 {BORD}가 있는 모델 수",
      "tba": "라이프스타일 라벨이 TBA인 RAW 모델 수", "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수", "mono": f"{S27} RAW Monogram Aop 모델 수",
      "sml": f"{S27} RAW Small & Medium Logo 모델 수", "sml_hold": "Small & Medium Logo 중 유지(판단 보류) 모델 수", "mono_up": "Monogram Aop 중 확대 후보 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
ord_ev = [SE(r, "cy.ord", f"{S26} 발주(pcs)") for r in ("KOR", "CHN")]
NO_PRE = CNT["pre"] == 0

# 문장이 기대는 방향(주간 재실행에서 바뀌면 멈추고 문장을 다시 쓴다)
assert st_now["ALL"] < st_sw["ALL"] and st_now["KOR"] < st_sw["KOR"] and yoy["KOR"] < 0 < yoy["CHN"], "26F 대 25F 같은 주 방향 바뀜"
assert SV("GRAPHIC", "Monogram Aop", "ALL", "verdict") == "확실" and SV("GRAPHIC", "Small & Medium Logo", "ALL", "verdict") == "확실", "그래픽 판정 바뀜"
assert CNT["cut"] == 0 and NO_PRE, "제외 후보·선발주 생김 — 물량 문장 다시 쓰기"

# ── PART 1 자사 판매 ─────────────────────────────────────────────
gw, gu = AXR("gender", "WOMEN'S"), AXR("gender", "UNISEX")
p1_intro = dict(text=f"{S26A} 점퍼(JP) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(yoy['ALL']))}% {updn(yoy['ALL'])}고, 한국은 {f1(abs(yoy['KOR']))}% {updn(yoy['KOR'])}으며, 중국은 {f1(abs(yoy['CHN']))}% {updn(yoy['CHN'])}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 {CNT['pre']}개입니다. "
                     f"라벨 판정에는 제품 무게감, 텍스처(Ra), 조직, 그래픽, 안감, 겉감, 종류, 원사 굵기 {len(O['cols'])}개 칸을 썼고, 라이프스타일·성별·핏·기장은 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + [R("own.n26", f"{S26} JP 모델 수"), R("own.n25", f"{S25} JP 모델 수"), R("own.n27", f"{S27} RAW 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"라이프스타일·성별·핏·기장·제품 무게감·안감·겉감처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다. "
                      f"{S27} 모델은 RAW 입력 단계이고 {BORD}가 있는 모델이 없어, 모든 모델을 한국·중국 두 지역 판정으로 보고 물량은 정하지 않았습니다.",
                 ev=[], nocheck=True)

lw, hv, uh, st_ = AXR("PRDT_WEIGHT", "Light"), AXR("PRDT_WEIGHT", "Heavy"), AXR("PRDT_WEIGHT", "Ultra Heavy"), AXR("PRDT_WEIGHT", "Standard")
sg, pd = AXR("SLOT1_NM", "Single"), AXR("SLOT1_NM", "Padding")
nyl, jqd, sue, lea = AXR("SLOT2_NM", "Nylon/Poly"), AXR("SLOT2_NM", "Jacquard"), AXR("SLOT2_NM", "Suede"), AXR("SLOT2_NM", "Leather")
fov, fso, fco = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Comfortable")
lcr, lsh, lsc = AXR("LENGTH_NM", "Crop"), AXR("LENGTH_NM", "Short"), AXR("LENGTH_NM", "Semi Crop")
tbb, tbm = AXR("TYPE", "Baseball"), AXR("TYPE", "Bomber")
GMA, GSM, GBM = "Monogram Aop", "Small & Medium Logo", "Big&Mega Logo"
gma, gsm, gbm = AXR("GRAPHIC", GMA), AXR("GRAPHIC", GSM), AXR("GRAPHIC", GBM)
assert lw["cy_st"] < hv["cy_st"] and sg["cy_st"] > pd["cy_st"] and gw["cy_st"] < gu["cy_st"], "무게감·안감·성별 방향 바뀜"
BB, BM = "Baseball", "Bomber"

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Sportive {f1(ls['Sportive']['cy_st'])}%({SW} {f1(ls['Sportive']['ly_sw_st'])}%), Oldmoney {f1(ls['Oldmoney']['cy_st'])}%({f1(ls['Oldmoney']['ly_sw_st'])}%), "
                                                 f"Street {f1(ls['Street']['cy_st'])}%({f1(ls['Street']['ly_sw_st'])}%)입니다. "
                                                 + (f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(up_ls)}뿐입니다. " if up_ls else f"세 라이프스타일 모두 {SW}보다 판매율이 낮습니다. ")
                                                 + f"{S27} RAW 모델 수는 Oldmoney가 {S26} {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로 늘었고, Sportive는 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로 줄었으며, "
                                                 f"Street는 {ls['Street']['ny_n']}개, Wellness는 {ls['Wellness']['ny_n']}개입니다. {S26} Wellness 모델은 {ls['Wellness']['cy_n']}개뿐이라 판정에 쓰지 않았습니다.",
         ev=[x for v in LS4 for x in AXE("lifestyle", v, "cy_st", "ly_sw_st")] + AXE("lifestyle", "Oldmoney", "cy_n", "ny_n") + AXE("lifestyle", "Sportive", "cy_n", "ny_n") +
            AXE("lifestyle", "Street", "ny_n") + AXE("lifestyle", "Wellness", "cy_n", "ny_n")),
    dict(tag="그래픽 · 두 해 확인", text=f"그래픽 {GMA} 모델 {SV('GRAPHIC',GMA,'ALL','n')}개의 판매율은 {S26A} {f1(SV('GRAPHIC',GMA,'ALL','st'))}%, {S25} 마감 {f1(SV('GRAPHIC',GMA,'ALL','ly_st'))}%로 두 해 모두 점퍼 평균보다 높았고, "
                                     f"입고가 가장 많은 모델을 빼도 {f1(SV('GRAPHIC',GMA,'ALL','ex_top_st'))}%입니다. 이 모델들은 중국에서만 팔았고, 중국 판매율은 {f1(SV('GRAPHIC',GMA,'CHN','st'))}%였습니다. "
                                     f"반대로 {GSM} 모델 {SV('GRAPHIC',GSM,'ALL','n')}개는 {S26} {f1(SV('GRAPHIC',GSM,'ALL','st'))}%, {S25} 마감 {f1(SV('GRAPHIC',GSM,'ALL','ly_st'))}%로 두 해 모두 평균보다 낮았고, 입고가 가장 많은 모델을 빼면 {f1(SV('GRAPHIC',GSM,'ALL','ex_top_st'))}%까지 내려갑니다. "
                                     f"{S27} RAW에는 {GMA} 모델이 {gma['ny_n']}개, {GSM} 모델이 {S26} {gsm['cy_n']}개에서 늘어난 {gsm['ny_n']}개 있습니다.",
         ev=[SR("GRAPHIC", GMA, "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", GMA, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GMA, "ALL", "ly_st", f"{S25} 마감 판매율"), SR("GRAPHIC", GMA, "ALL", "ex_top_st", "입고 1위 뺀 판매율"),
             SR("GRAPHIC", GMA, "CHN", "st", f"{S26} 판매율"), SR("GRAPHIC", GSM, "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", GSM, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GSM, "ALL", "ly_st", f"{S25} 마감 판매율"),
             SR("GRAPHIC", GSM, "ALL", "ex_top_st", "입고 1위 뺀 판매율")] + AXE("GRAPHIC", GMA, "ny_n") + AXE("GRAPHIC", GSM, "cy_n", "ny_n")),
    dict(tag=f"안감 · 겉감 · {SW} 대비", text=f"안감 칸으로 나누면 홑겹(Single) 모델 {sg['cy_n']}개의 {S26A} 판매율이 {f1(sg['cy_st'])}%({SW} {f1(sg['ly_sw_st'])}%)로, 충전 안감(Padding) 모델 {pd['cy_n']}개의 {f1(pd['cy_st'])}%({SW} {f1(pd['ly_sw_st'])}%)보다 높습니다. "
                                                  f"{S25} 같은 주에는 Padding 판매율이 더 높았으므로 두 해가 같은 쪽은 아닙니다. 겉감으로 나누면 Jacquard 모델 {jqd['cy_n']}개가 {f1(jqd['cy_st'])}%, Nylon/Poly 모델 {nyl['cy_n']}개가 {f1(nyl['cy_st'])}%({SW} {f1(nyl['ly_sw_st'])}%), "
                                                  f"Leather 모델 {lea['cy_n']}개가 {f1(lea['cy_st'])}%, Suede 모델 {sue['cy_n']}개가 {f1(sue['cy_st'])}%입니다. "
                                                  f"{S27} RAW에는 Single 모델이 {sg['ny_n']}개, Padding 모델이 {pd['ny_n']}개 있고, Suede 모델은 {S26} {sue['cy_n']}개에서 {sue['ny_n']}개로, Leather 모델은 {lea['cy_n']}개에서 {lea['ny_n']}개로 늘었습니다.",
         ev=AXE("SLOT1_NM", "Single", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("SLOT1_NM", "Padding", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("SLOT2_NM", "Jacquard", "cy_n", "cy_st") +
            AXE("SLOT2_NM", "Nylon/Poly", "cy_n", "cy_st", "ly_sw_st") + AXE("SLOT2_NM", "Leather", "cy_n", "cy_st", "ny_n") + AXE("SLOT2_NM", "Suede", "cy_n", "cy_st", "ny_n")),
    dict(tag=f"제품 무게감 · {SW}와 반대", text=f"제품 무게감 Light 모델 {lw['cy_n']}개의 {S26A} 판매율은 {f1(lw['cy_st'])}%로, Heavy 모델 {hv['cy_n']}개 {f1(hv['cy_st'])}%, Ultra Heavy 모델 {uh['cy_n']}개 {f1(uh['cy_st'])}%, Standard 모델 {st_['cy_n']}개 {f1(st_['cy_st'])}%보다 낮습니다. "
                                                    f"{SW}에는 Light 판매율이 {f1(lw['ly_sw_st'])}%로 Heavy {f1(hv['ly_sw_st'])}%보다 높았으므로, 무게감 결과는 두 해가 반대입니다. "
                                                    f"{S27} RAW에는 Light 모델이 {S26} {lw['cy_n']}개에서 {lw['ny_n']}개로 늘었고, Heavy는 {hv['ny_n']}개, Standard는 {st_['ny_n']}개, Ultra Heavy는 {uh['ny_n']}개입니다.",
         ev=AXE("PRDT_WEIGHT", "Light", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("PRDT_WEIGHT", "Heavy", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("PRDT_WEIGHT", "Ultra Heavy", "cy_n", "cy_st", "ny_n") +
            AXE("PRDT_WEIGHT", "Standard", "cy_n", "cy_st", "ny_n")),
    dict(tag="성별 · 핏 · 기장", text=f"여성 모델 {gw['cy_n']}개의 {S26A} 판매율은 {f1(gw['cy_st'])}%({SW} {f1(gw['ly_sw_st'])}%)로 공용 모델 {gu['cy_n']}개의 {f1(gu['cy_st'])}%({SW} {f1(gu['ly_sw_st'])}%)보다 낮습니다. "
                                f"핏은 Semi Over 모델 {fso['cy_n']}개가 {f1(fso['cy_st'])}%, Over 모델 {fov['cy_n']}개가 {f1(fov['cy_st'])}%({SW} {f1(fov['ly_sw_st'])}%), Comfortable 모델 {fco['cy_n']}개가 {f1(fco['cy_st'])}%이고, "
                                f"기장은 Short 모델 {lsh['cy_n']}개가 {f1(lsh['cy_st'])}%, Crop 모델 {lcr['cy_n']}개가 {f1(lcr['cy_st'])}%입니다. "
                                f"{S27} RAW에서는 여성 모델이 {gw['cy_n']}개에서 {gw['ny_n']}개로, Comfortable 모델이 {fco['cy_n']}개에서 {fco['ny_n']}개로, Crop 모델이 {lcr['cy_n']}개에서 {lcr['ny_n']}개로 늘었고, Semi Over 모델은 {fso['ny_n']}개입니다.",
         ev=AXE("gender", "WOMEN'S", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("gender", "UNISEX", "cy_n", "cy_st", "ly_sw_st") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") +
            AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ly_sw_st") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + AXE("LENGTH_NM", "Short", "cy_n", "cy_st") + AXE("LENGTH_NM", "Crop", "cy_n", "cy_st", "ny_n")),
    dict(tag="종류 · 한국 두 해 높음", text=f"한국에서 종류 {BM} 모델 {SV('TYPE',BM,'KOR','n')}개의 판매율은 {S26A} {f1(SV('TYPE',BM,'KOR','st'))}%, {S25} 마감 {f1(SV('TYPE',BM,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았고, 입고가 가장 많은 모델을 빼도 {f1(SV('TYPE',BM,'KOR','ex_top_st'))}%입니다. "
                                       f"중국 {BM} 모델 {SV('TYPE',BM,'CHN','n')}개는 {f1(SV('TYPE',BM,'CHN','st'))}%로 중국 평균과 차이가 작았습니다. {BB}(바시티) 모델 {tbb['cy_n']}개는 전체 {f1(tbb['cy_st'])}%, 한국 {f1(SV('TYPE',BB,'KOR','st'))}%로 평균과 비슷했습니다. "
                                       f"{S27} RAW에는 {BM} 모델이 {S26} {tbm['cy_n']}개에서 {tbm['ny_n']}개로 늘었고, {BB} 모델은 {tbb['ny_n']}개입니다.",
         ev=[SR("TYPE", BM, "KOR", "n", f"{S26} 모델 수"), SR("TYPE", BM, "KOR", "st", f"{S26} 판매율"), SR("TYPE", BM, "KOR", "ly_st", f"{S25} 마감 판매율"), SR("TYPE", BM, "KOR", "ex_top_st", "입고 1위 뺀 판매율"),
             SR("TYPE", BM, "CHN", "n", f"{S26} 모델 수"), SR("TYPE", BM, "CHN", "st", f"{S26} 판매율"), SR("TYPE", BB, "KOR", "st", f"{S26} 판매율")] + AXE("TYPE", BB, "cy_n", "cy_st", "ny_n") + AXE("TYPE", BM, "cy_n", "ny_n")),
    dict(tag="조직 · 한국 두 해 높음(신호)", text=f"한국에서 조직 Plain 모델 {SV('WEAVE','Plain','KOR','n')}개의 판매율은 {S26A} {f1(SV('WEAVE','Plain','KOR','st'))}%, {S25} 마감 {f1(SV('WEAVE','Plain','KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
                                            f"다만 {S26} Plain 모델 {SV('WEAVE','Plain','KOR','n')}개는 울 바시티, 페이크 레더, 여성 유광 자켓으로 서로 다른 상품이라, 조직 하나의 효과로 보기 어렵습니다. "
                                            f"{S27} RAW에는 Plain 모델이 {O['singles']['WEAVE']['Plain']['ny_n']}개 있고 대부분 스웨이드·레더·나일론 Oldmoney 모델입니다. 같은 조직이 Plain·Plain Weave처럼 다른 이름으로 적힌 모델도 있습니다.",
         ev=[SR("WEAVE", "Plain", "KOR", "n", f"{S26} 모델 수"), SR("WEAVE", "Plain", "KOR", "st", f"{S26} 판매율"), SR("WEAVE", "Plain", "KOR", "ly_st", f"{S25} 마감 판매율"), SN_("WEAVE", "Plain")]),
]

SB, SBA, SMB = f"{GSM} × {BM}", f"Single × {BB}", f"Single × {BM}"
BP = f"{GBM} × Padding"
combos = [
    dict(tag=f"전체 낮음 · {S26}만", text=f"두 해 모두 확인된 조합은 없습니다. {S26}에서만 낮게 나온 조합은 {SB}입니다. 이 조합 모델 {CV('ALL',SB,'n')}개의 판매율은 {S26A} {f1(CV('ALL',SB,'st'))}%로 점퍼 평균 {f1(st_now['ALL'])}%보다 낮았고, "
                                           f"입고가 가장 많은 모델을 빼도 {f1(CV('ALL',SB,'ex_top_st'))}%입니다. {S27} RAW에는 이 조합 모델이 {CV('ALL',SB,'ny_n')}개 있습니다. {S25}에 같은 조합 모델이 모자라 두 해 확인은 하지 못했습니다.",
         ev=[CR("ALL", SB, "n", f"{S26} 모델 수"), CR("ALL", SB, "st", f"{S26} 판매율"), now_ev[0], CR("ALL", SB, "ex_top_st", "입고 1위 뺀 판매율"), CR("ALL", SB, "ny_n", f"{S27} RAW 모델 수")]),
    dict(tag=f"전체 높음 · {S26}만", text=f"{S26}에서만 높게 나온 조합은 {SMB}와 {SBA}입니다. {SMB} 모델 {CV('ALL',SMB,'n')}개의 판매율은 {f1(CV('ALL',SMB,'st'))}%였고 {S27} RAW에 {CV('ALL',SMB,'ny_n')}개 있습니다. "
                                           f"{SBA} 모델 {CV('ALL',SBA,'n')}개는 {f1(CV('ALL',SBA,'st'))}%였고 {S27} RAW에 {CV('ALL',SBA,'ny_n')}개 있습니다. 두 조합 모두 모노그램 저지 JQD 모델이 판매율을 끌어올렸습니다.",
         ev=[CR("ALL", SMB, "n", f"{S26} 모델 수"), CR("ALL", SMB, "st", f"{S26} 판매율"), CR("ALL", SMB, "ny_n", f"{S27} RAW 모델 수"), CR("ALL", SBA, "n", f"{S26} 모델 수"), CR("ALL", SBA, "st", f"{S26} 판매율"), CR("ALL", SBA, "ny_n", f"{S27} RAW 모델 수")]),
    dict(tag=f"한국 낮음 · {S26}만", text=f"한국에서는 {BP} 조합 모델 {CV('KOR',BP,'n')}개의 판매율이 {S26A} {f1(CV('KOR',BP,'st'))}%로 한국 평균 {f1(st_now['KOR'])}%보다 낮았습니다. "
                                           f"Sportive 나일론 충전 바시티 모델이 이 조합이고, {S27} RAW에는 이 조합 모델이 {CV('KOR',BP,'ny_n')}개 있습니다.",
         ev=[CR("KOR", BP, "n", f"{S26} 모델 수"), CR("KOR", BP, "st", f"{S26} 판매율"), now_ev[1], CR("KOR", BP, "ny_n", f"{S27} RAW 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="함께 쓰면 따로 볼 때보다 더 낮음", text=f"{SB} 모델 {CV('ALL',SB,'n')}개의 {S26} 판매율 {f1(CV('ALL',SB,'st'))}%는 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',SB,'expect'))}%보다 {f1(abs(CV('ALL',SB,'effect')))}%p 낮았습니다. "
                                              f"작은 로고 Bomber 모델은 {GSM}와 {BM}를 따로 볼 때보다 함께 쓸 때 판매율이 더 낮았다는 뜻이지만, 모델이 적어 신호로만 봅니다.",
         ev=[CR("ALL", SB, "n", f"{S26} 모델 수"), CR("ALL", SB, "st", f"{S26} 판매율"), CR("ALL", SB, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", SB)]),
]
CELLS = O["cells"]
CEL = lambda k, field, label, r="ALL": E(CELLS[k]["st"][r] if field == "st" else CELLS[k][field], f"{k} · {RN_[r] + ' ' if field == 'st' else ''}{label}",
                                           f"calc.own.cells.{k}.{'st.' + r if field == 'st' else field}")
so = "Sportive × Over"
cells_note = dict(text=f"라이프스타일 × 핏 칸 중 모델이 충분한 칸은 {so} 하나입니다. 이 칸 모델 {CELLS[so]['n']}개의 {S26} 판매율은 전체 {f1(CELLS[so]['st']['ALL'])}%, 한국 {f1(CELLS[so]['st']['KOR'])}%, 중국 {f1(CELLS[so]['st']['CHN'])}%였고, "
                       f"그 안에서 Light 모델 {CELLS[so]['spec'][0]['n']}개는 {f1(CELLS[so]['spec'][0]['st'])}%로 칸 평균보다 낮았습니다. {S27} RAW에는 이 칸 모델이 {CELLS[so]['ny_n']}개 있습니다.",
                  ev=[CEL(so, "n", f"{S26} 모델 수"), CEL(so, "st", f"{S26} 판매율"), CEL(so, "st", f"{S26} 판매율", "KOR"), CEL(so, "st", f"{S26} 판매율", "CHN"),
                      E(CELLS[so]["spec"][0]["n"], f"{so} 안 Light 모델 수", f"calc.own.cells.{so}.spec.0.n"), E(CELLS[so]["spec"][0]["st"], f"{so} 안 Light 판매율", f"calc.own.cells.{so}.spec.0.st"),
                      CEL(so, "ny_n", f"{S27} RAW 모델 수")])
assert CELLS[so]["spec"][0]["val"] == "Light" and CELLS[so]["spec"][0]["region"] == "ALL"

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 점퍼 묶음이 없어 상품 파일에서 직접 센다. 트렌치(风衣)·다운·솜 패딩(羽绒·棉服)은 점퍼가 아니라 뺀다.
TMF = f"research/ne/tmall_JP_{S26}_products.json"
_tm_all = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TMR = [r for r in _tm_all if not re.search(r"风衣|羽绒|棉服|棉衣|棉袄", r.get("product_name") or "")]
TM_EX = len(_tm_all) - len(TMR)
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"스탠드": r"立领", "봄버": r"飞行员|飞行夹克|MA-?1", "가죽": r"皮衣|皮夹克|皮质|PU|仿皮|皮革", "스웨이드": r"绒面|麂皮|翻毛", "라펠": r"翻领", "후드": r"连帽",
       "짧은": r"短款|短外套", "야구": r"棒球", "기모": r"加绒|羊羔|毛领", "워크": r"工装", "여성": r"女", "가을": r"秋", "겨울": r"冬"}
TKN = {"스탠드": "스탠드 칼라(立领)", "봄버": "항공·봄버(飞行员)", "가죽": "가죽·PU(皮衣·皮质)", "스웨이드": "스웨이드(绒面·麂皮)", "라펠": "접힌 칼라(翻领)", "후드": "후드(连帽)",
       "짧은": "짧은 기장(短款)", "야구": "야구 점퍼(棒球)", "기모": "기모·양털(加绒·羊羔)", "워크": "워크(工装)", "여성": "여성(女)", "가을": "가을 신상(秋)", "겨울": "겨울 신상(冬)"}
TK = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TK[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round((qq / len(mm_)) / TM_PER * 100) if mm_ else None)
TMREF = f"{TMF} (MLB·트렌치·패딩 제외 계산)"
TE = lambda k, f, lb: E(TK[k][f], f"티몰 {TKN[k]} · {lb}", TMREF)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
tm_bm = next(r for r in TOPS if re.search(TKW["봄버"], r["product_name"]))
tm_le = next(r for r in TOPS if re.search(TKW["가죽"], r["product_name"]))
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])
hi_k = sorted([k for k in ("스탠드", "봄버", "가죽", "스웨이드", "라펠", "후드", "짧은", "야구", "기모", "워크") if TK[k]["per_vs_all"]], key=lambda k: -TK[k]["per_vs_all"])
above = [k for k in hi_k if TK[k]["per_vs_all"] >= 100]
below = [k for k in hi_k if TK[k]["per_vs_all"] < 100]
tv = lambda k, hi: ("같음" if (TK[k]["per_vs_all"] >= 100) == hi else "다름") if abs(TK[k]["per_vs_all"] - 100) >= 10 else "확인 필요"

mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
D_ = mu["design"]
MUC = mu["category"]
gax = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
gd, gm, gf, gl = gax["design"], gax["mat"], gax["fit"], gax["len"]
GE = lambda ax, val, src, label: E(gax[ax][val]["mkt"].get(src), label, f"gap.axes.{ax}.{val}.mkt.{src}")
G28 = lambda ax, val, label: E(gax[ax][val]["mlb28"], label, f"gap.axes.{ax}.{val}.mlb28")
GS = lambda ax, val, f, label: E(gax[ax][val]["sale26"][f], label, f"gap.axes.{ax}.{val}.sale26.{f}")
NV = {x["kwd"]: (i, x) for i, x in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label, ab=False: dict(E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}"), **({"abs": True} if ab else {}))
nv = lambda k, f: NV[k][1][f]
mwin = SN.windows.get("musinsa") or ["", ""]
iwin = SN.windows.get("instagram") or ["", ""]
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"
mu_top = sorted([(k, v) for k, v in D_.items() if k != "미분류"], key=lambda kv: -kv[1]["pct"])
assert gd["Zip-front Jacket"]["mlb28"] == 0 and gd["Zip-front Jacket"]["mkt"]["인스타"] > 30, "Zip-front 비교 방향 바뀜"

p2 = [
    dict(src="티몰", title="중국 티몰 점퍼 신상은 항공·봄버와 스탠드 칼라 점퍼가 많이 팔렸고, 야구 점퍼는 상위 상품에 거의 없었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 점퍼 신상 판매량 상위 상품을 받아 MLB 상품과 트렌치·패딩 {TM_EX}개를 빼고 {n0(len(TMR))}개를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 " + ", ".join(f"{TKN[k]} {TK[k]['per_vs_all']}" for k in above) + "로 평균 이상이었고, "
             + ", ".join(f"{TKN[k]} {TK[k]['per_vs_all']}" for k in below) + "로 평균보다 적었습니다. "
             f"상품 수로는 스탠드 칼라 상품이 {f1(TK['스탠드']['n_pct'])}%, 가죽·PU 상품이 {f1(TK['가죽']['n_pct'])}%, 항공·봄버 상품이 {f1(TK['봄버']['n_pct'])}%였고, 야구 점퍼는 {TK['야구']['n']}개뿐이었습니다. "
             f"가을 신상이 상품 수의 {f1(TK['가을']['n_pct'])}%, 여성 상품이 판매량의 {f1(TK['여성']['qty_pct'])}%였습니다.",
         compare=f"항공·봄버 점퍼가 많이 팔린 결과는 MLB {S26} {BM} 모델의 한국 판매율이 높았던 결과와 같은 쪽이지만, MLB 중국 {BM} 판매율은 중국 평균과 비슷했습니다. "
                 f"가죽·PU 점퍼는 상품 수가 많지만 상품당 판매량이 평균 100 대비 {TK['가죽']['per_vs_all']}이라, MLB {S26} Leather 모델의 판매율이 낮았던 결과와 같은 쪽입니다. "
                 f"스웨이드 점퍼의 상품당 판매량({TK['스웨이드']['per_vs_all']})은 평균보다 많아, MLB {S26} Suede 모델(1개)의 판매율이 낮았던 결과와 다릅니다. 야구 점퍼가 상위 상품에 거의 없는 것은 MLB 중국 판매가 모노그램 저지 JQD 바시티에 몰린 결과와 함께 읽습니다.",
         use=f"{PLAN} 중국 구성은 MLB 자사 판매(Monogram Aop 높음)로 정하고, 티몰의 항공·봄버와 스탠드 칼라 결과는 중국 시장 추가 모델의 사양을 고를 때 참고합니다.",
         ev=[E(TM_EX, "티몰에서 뺀 트렌치·패딩 상품 수", TMREF), E(len(TMR), "티몰 점퍼 상품 수(MLB·트렌치·패딩 제외)", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in hi_k] +
            [TE("스탠드", "n_pct", "상품 수 비중(%)"), TE("가죽", "n_pct", "상품 수 비중(%)"), TE("봄버", "n_pct", "상품 수 비중(%)"), TE("야구", "n", "상품 수"), TE("가을", "n_pct", "상품 수 비중(%)"), TE("여성", "qty_pct", "판매량 비중(%)")],
         imgs=[timg(tm_bm), timg(tm_le)],
         verdict={"Monogram": "자료 없음", "SmallLogo": "자료 없음", "Single": "같음" if TK["가을"]["n_pct"] >= 50 else "확인 필요", "ZipFront": "자료 없음", "Leather": tv("가죽", False), "Baseball": "같음"}),
    dict(src="무신사", title="무신사 점퍼 랭킹은 Blouson Jacket·varsity jacket·Zip-front Jacket 순으로 많았고, 카테고리는 레더/라이더스 재킷이 가장 컸습니다",
         saw=f"무신사 점퍼 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})를 디자인으로 나누면 " + ", ".join(f"{k} {f1(v['pct'])}%" for k, v in mu_top[:5]) + " 순이었습니다. "
             f"가격 가운데값은 varsity jacket {n0(D_['varsity jacket']['price_med'])}원, Blouson Jacket {n0(D_['Blouson Jacket']['price_med'])}원, bomber jacket {n0(D_['bomber jacket']['price_med'])}원이었습니다. "
             f"무신사 카테고리 비중은 레더/라이더스 재킷 {f1(MUC['레더/라이더스 재킷'])}%, 블루종/MA-1 {f1(MUC['블루종/MA-1'])}%, 스타디움 재킷 {f1(MUC['스타디움 재킷'])}%였고, 상품명 키워드로는 워싱이 {mu['kw']['워싱(워싱·피그먼트)']}개, 크롭이 {mu['kw']['크롭(크롭)']}개였습니다.",
         compare=f"varsity jacket이 상위 디자인인 결과는 MLB {S27} RAW의 {BB} 모델 {tbb['ny_n']}개와 같은 쪽입니다. 레더/라이더스 재킷 카테고리가 가장 큰 결과는 MLB {S26} Leather·Suede 판매율이 낮았던 결과와 다릅니다. "
                 "MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 시장 수요의 참고로만 씁니다.",
         use=f"{PLAN} 한국 구성에서 {BB} 모델은 {S27} RAW대로 두고, 레더·스웨이드 모델의 한국 물량은 {CHK} 한국 판매율을 보고 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k, _ in mu_top[:5]] +
            [R(f"market.musinsa.design.{k}.price_med", f"{k} 가격 가운데값(원)") for k in ("varsity jacket", "Blouson Jacket", "bomber jacket")] +
            [R(f"market.musinsa.category.{k}", f"{k} 비중(%)") for k in ("레더/라이더스 재킷", "블루종/MA-1", "스타디움 재킷")] +
            [R("market.musinsa.kw.워싱(워싱·피그먼트)", "워싱 상품 수"), R("market.musinsa.kw.크롭(크롭)", "크롭 상품 수"), E(1, "라벨값 이름에 든 숫자 — MA-1", "calc.market.musinsa.category")] + AXE("TYPE", BB, "ny_n"),
         verdict={"Leather": "다름", "Baseball": "다름", "ZipFront": "같음"}),
    dict(src="무신사 후기", title="무신사 점퍼 후기는 핏·사이즈 이야기가 가장 많았고, 낮은 평점 후기에는 마감·박음질 불만이 많았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상 {f1(rv['색상']['mention_pct'])}%, 두께·계절감 {f1(rv['두께·계절감']['mention_pct'])}%, "
             f"촉감·소재 {f1(rv['촉감·소재']['mention_pct'])}%, 마감·품질 {f1(rv['마감·품질']['mention_pct'])}% 순이었습니다. 마감·품질 후기의 평균 평점은 {rv['마감·품질']['avg_grade']:.2f}점으로 다른 주요 주제보다 낮았고, "
             "낮은 평점 후기에는 '실밥 마감과 단추 박음질이 기대보다 못하다', '두께가 얇아 추운 날에는 입기 어렵다'는 내용이 있었습니다.",
         compare=f"두께·계절감 후기가 많은 결과는 MLB {S26} 홑겹(Single) 모델의 판매율이 Padding보다 높았던 결과와 함께 보면, 손님이 가을 점퍼를 고를 때 두께를 따로 본다는 뜻입니다. 후기 표본이 작아 신호로 봅니다.",
         use=f"{PLAN} 품평에서 모델마다 박음질 마감과 홑겹 모델의 원단 두께를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "두께·계절감", "촉감·소재", "마감·품질")] +
            [E(rv["마감·품질"]["avg_grade"], "마감·품질 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"Single": "확인 필요"}),
    dict(src="경쟁사", title="경쟁사 점퍼는 Zip-front Jacket과 Blouson Jacket이 가장 많았고, 소재는 면 우븐이 나일론보다 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 점퍼 상품 {n0(br['n'])}개를 사진 라벨로 나누면 디자인은 Zip-front Jacket {gd['Zip-front Jacket']['mkt']['경쟁사']}%, Blouson Jacket {gd['Blouson Jacket']['mkt']['경쟁사']}%, "
             f"Shirt Jacket {gd['Shirt Jacket']['mkt']['경쟁사']}%, bomber jacket {gd['bomber jacket']['mkt']['경쟁사']}%였고, varsity jacket은 {gd['varsity jacket']['mkt']['경쟁사']}%였습니다. "
             f"소재는 면 우븐(Plain Woven) {gm['plain_woven']['mkt']['경쟁사']}%, 레더(Smooth Leather) {gm['smooth_leather']['mkt']['경쟁사']}%, 나일론 원단(Nylon Shell) {gm['nylon_shell']['mkt']['경쟁사']}%, 테일러드 원단(Tailored Cloth) {gm['tailored_cloth']['mkt']['경쟁사']}%였고, "
             f"핏은 레귤러가 {gf['레귤러']['mkt']['경쟁사']}%, 기장은 크롭(허리선)이 {gl['크롭(허리선)']['mkt']['경쟁사']}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 bomber jacket이 {gd['bomber jacket']['mlb28']}%, varsity jacket이 {gd['varsity jacket']['mlb28']}%이고 Zip-front Jacket은 {gd['Zip-front Jacket']['mlb28']}%입니다. "
                 f"소재는 나일론 원단이 {gm['nylon_shell']['mlb28']}%, 면 우븐이 {gm['plain_woven']['mlb28']}%로 경쟁사와 반대입니다. 그러나 MLB {S26} 나일론 원단 모델 {gm['nylon_shell']['sale26']['n']}개의 판매율은 {gm['nylon_shell']['sale26']['st']}%로 점퍼 평균과 비슷했으므로, "
                 "경쟁사 비중만으로 기본 원단을 바꾸지 않습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use="경쟁사 Zip-front Jacket·면 우븐 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 원단은 본발주 때 26F 마감 판매율을 보고 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수")] +
            [GE("design", k, "경쟁사", f"경쟁사 {k} 비중(%)") for k in ("Zip-front Jacket", "Blouson Jacket", "Shirt Jacket", "bomber jacket", "varsity jacket")] +
            [GE("mat", k, "경쟁사", f"경쟁사 {disp(k)} 비중(%)") for k in ("plain_woven", "smooth_leather", "nylon_shell", "tailored_cloth")] +
            [GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)")] +
            [G28("design", k, f"MLB {PLAN} {k} 비중(%)") for k in ("bomber jacket", "varsity jacket", "Zip-front Jacket")] +
            [G28("mat", "nylon_shell", f"MLB {PLAN} Nylon Shell 비중(%)"), G28("mat", "plain_woven", f"MLB {PLAN} Plain Woven 비중(%)"), GS("mat", "nylon_shell", "n", f"MLB {S26} Nylon Shell 모델 수"), GS("mat", "nylon_shell", "st", f"MLB {S26} Nylon Shell 판매율(%)")],
         verdict={"ZipFront": "같음", "Leather": "다름", "Baseball": "같음", "SmallLogo": "확인 필요"}),
    dict(src="인스타", title="인스타 착장 게시물의 점퍼는 Zip-front Jacket이 절반 넘게 차지했고, 소재는 레더가 가장 많았습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Zip-front Jacket은 {f1(ig['design']['dist']['Zip-front Jacket'])}%, "
             f"Field Jacket은 {f1(ig['design']['dist']['Field Jacket'])}%, Blouson Jacket은 {f1(ig['design']['dist']['Blouson Jacket'])}%, bomber jacket은 {f1(ig['design']['dist']['bomber jacket'])}%였습니다. "
             f"소재 라벨은 레더(Smooth Leather)가 {gm['smooth_leather']['mkt']['인스타']}%, 면 우븐이 {gm['plain_woven']['mkt']['인스타']}%였고(합계 100으로 맞춘 값), "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 상위 디자인에 varsity jacket이 없고 Zip-front Jacket이 많은 결과는 MLB {PLAN} 기본 구성(bomber jacket·varsity jacket 중심)과 다릅니다. "
                 f"레더 게시물이 많은 결과는 MLB {S26} Leather 모델 판매율({f1(lea['cy_st'])}%)이 평균보다 낮았던 결과와 다르며, 여유 핏이 대부분인 결과는 MLB Semi Over·Over 중심 구성과 같습니다.",
         use="레더·스웨이드는 27FW 본발주에서 늘리지 않고, Zip-front Jacket은 시장 추가 모델로 시험합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("Zip-front Jacket", "Field Jacket", "Blouson Jacket", "bomber jacket")] +
            [GE("mat", "smooth_leather", "인스타", "인스타 Smooth Leather 비중(%)"), GE("mat", "plain_woven", "인스타", "인스타 Plain Woven 비중(%)"), E(100, "비중 합계 기준값", "정의"),
             R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)")] + AXE("SLOT2_NM", "Leather", "cy_st"),
         verdict={"ZipFront": "같음", "Leather": "다름", "Baseball": "같음"}),
    dict(src="RED", title="RED 착장 게시물도 Zip-front Jacket이 가장 많았고, 소재는 레더·면 우븐·스웨이드 순이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Zip-front Jacket은 {f1(rd['design']['dist']['Zip-front Jacket'])}%, "
             f"Blouson Jacket은 {f1(rd['design']['dist']['Blouson Jacket'])}%, bomber jacket은 {f1(rd['design']['dist']['bomber jacket'])}%, biker jacket은 {f1(rd['design']['dist']['biker jacket'])}%였습니다. "
             f"소재 라벨 게시물 {rd['mat']['labeled_posts']}건 중 레더는 {f1(rd['mat']['dist']['smooth_leather'])}%, 면 우븐은 {f1(rd['mat']['dist']['plain_woven'])}%, 스웨이드는 {f1(rd['mat']['dist']['suede'])}%, 나일론 원단은 {f1(rd['mat']['dist']['nylon_shell'])}%였고, "
             f"컬러는 black {f1(rd['color']['dist']['black'])}%, brown {f1(rd['color']['dist']['brown'])}%, beige {f1(rd['color']['dist']['beige'])}% 순이었습니다.",
         compare=f"RED에서 bomber jacket이 {f1(rd['design']['dist']['bomber jacket'])}%로 상위인 결과는 MLB {S27} RAW의 {BM} 모델 {tbm['ny_n']}개와 같은 쪽입니다. "
                 f"나일론 원단 게시물이 적은 결과는 MLB {PLAN} 기본 구성의 나일론 원단 비중({gm['nylon_shell']['mlb28']}%)과 다르고, 레더·스웨이드가 많은 결과는 MLB {S26} Leather·Suede 판매율이 낮았던 결과와 다릅니다.",
         use="중국 시장 추가 모델은 면 우븐 Zip-front Jacket으로 시험하고, 레더·스웨이드 모델의 중국 물량은 26F 마감 중국 판매율을 본 뒤 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {k} 비중(%)") for k in ("Zip-front Jacket", "Blouson Jacket", "bomber jacket", "biker jacket")] +
            [R("market.red.season.mat.labeled_posts", "RED 소재 라벨 게시물 수")] + [R(f"market.red.season.mat.dist.{k}", f"RED {disp(k)} 비중(%)") for k in ("smooth_leather", "plain_woven", "suede", "nylon_shell")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("black", "brown", "beige")] + AXE("TYPE", BM, "ny_n") + [G28("mat", "nylon_shell", f"MLB {PLAN} Nylon Shell 비중(%)")],
         verdict={"ZipFront": "같음", "Leather": "다름", "SmallLogo": "다름"}),
    dict(src="네이버", title="네이버에서 '바시티자켓'·'항공점퍼' 검색량은 25F 같은 기간보다 크게 줄었고, '야상점퍼'는 늘었습니다",
         saw=f"네이버 점퍼 키워드 상위 {len(NV)}개 중 '바시티자켓' 검색량은 {S26} 판매 기간 {n0(nv('바시티자켓','cy'))}회로 {S25} 같은 기간보다 {f1(abs(nv('바시티자켓','yoy')))}% 적었고, "
             f"'야구점퍼'는 {n0(nv('야구점퍼','cy'))}회로 {f1(abs(nv('야구점퍼','yoy')))}% 적었으며, '항공점퍼'는 {n0(nv('항공점퍼','cy'))}회로 {f1(abs(nv('항공점퍼','yoy')))}% 적었습니다. "
             f"반면 '야상점퍼'는 {n0(nv('야상점퍼','cy'))}회로 {f1(nv('야상점퍼','yoy'))}% 많았습니다. 최근 4주만 보면 '야구점퍼' 검색량은 {S25} 같은 기간보다 {f1(nv('야구점퍼','r4_yoy'))}% 많았습니다(키워드마다 따로 비교).",
         compare=f"'바시티자켓' 검색량이 줄어든 결과는 MLB 한국 {BB} 판매율({f1(SV('TYPE',BB,'KOR','st'))}%)이 한국 평균과 비슷했던 결과와 함께 읽습니다. "
                 f"'항공점퍼' 검색량 감소는 MLB 한국 {BM} 판매율이 높았던 결과와 다르지만, MLB {BM}는 항공 점퍼보다 짧은 봄버라 같은 상품군으로 보기 어렵습니다.",
         use=f"한국 {BB} 모델은 {S27} RAW대로 두고, 한국 본발주는 {CHK} 한국 판매율이 높은 {BM} 모델부터 정합니다.",
         ev=[E(len(NV), "네이버 키워드 수", "pack.naver_kwd.top"), NVE("바시티자켓", "cy", f"{S26} 기간 검색량"), NVE("바시티자켓", "yoy", "전년 대비(%)", True), NVE("야구점퍼", "cy", f"{S26} 기간 검색량"),
             NVE("야구점퍼", "yoy", "전년 대비(%)", True), NVE("항공점퍼", "cy", f"{S26} 기간 검색량"), NVE("항공점퍼", "yoy", "전년 대비(%)", True), NVE("야상점퍼", "cy", f"{S26} 기간 검색량"),
             NVE("야상점퍼", "yoy", "전년 대비(%)"), E(4, "최근 주수", "pack.naver_kwd.window.recent4"), NVE("야구점퍼", "r4_yoy", "최근 4주 전년 대비(%)"), SR("TYPE", BB, "KOR", "st", f"{S26} 판매율")],
         verdict={"Baseball": "같음"}),
    dict(src="중국 VOC", title="중국 매장 조사 자료에 점퍼 응답이 없습니다",
         saw="중국 지사 매장 조사 자료에는 점퍼(JP) 응답이 없어, 중국 고객 평가는 비교하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 RED 게시물로만 확인했습니다.",
         use=f"{PLAN} 판단에는 쓰지 않습니다. 매장 조사에 점퍼가 들어오면 다시 비교합니다.",
         ev=[], nocheck=True, verdict={}),
]
assert above and below, "티몰 키워드가 한쪽으로만 나옴 — 제목 다시 쓰기"
assert "봄버" in above and "야구" not in above, f"티몰 제목 방향 바뀜 {above}"

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Monogram", claim=f"그래픽 {GMA}(모노그램 저지 JQD) 점퍼는 판매율이 높다", own=f"전체·중국 두 해 높음({S26} {f1(SV('GRAPHIC',GMA,'ALL','st'))}%, 모델 {SV('GRAPHIC',GMA,'ALL','n')}개)",
         action=f"{S27} RAW {GMA} 모델 {CNT['mono']}개를 {PLAN} 본발주 우선 후보로 둠"),
    dict(key="SmallLogo", claim=f"그래픽 {GSM} 점퍼는 판매율이 낮다", own=f"전체·중국 두 해 낮음({S26} {f1(SV('GRAPHIC',GSM,'ALL','st'))}%)",
         action=f"{S27} RAW {GSM} 모델 {CNT['sml']}개 중 유지(판단 보류) {CNT['sml_hold']}개는 {CHK} 판매율로 본발주 여부를 정함"),
    dict(key="Single", claim="홑겹(Single) 점퍼는 Padding보다 판매율이 높다", own=f"{S26} {f1(sg['cy_st'])}% 대 {f1(pd['cy_st'])}%({SW}에는 반대)",
         action=f"{S27} RAW Single 모델 {sg['ny_n']}개 구성 유지"),
    dict(key="Leather", claim="레더·스웨이드 점퍼는 MLB에서 판매율이 낮다", own=f"{S26} Leather {lea['cy_n']}개 {f1(lea['cy_st'])}%, Suede {sue['cy_n']}개 {f1(sue['cy_st'])}%(모델이 적어 신호)",
         action=f"{S27} RAW Suede {sue['ny_n']}개·Leather {lea['ny_n']}개는 {CHK} 판매율로 본발주 여부를 정함"),
    dict(key="ZipFront", claim="시장에는 Zip-front Jacket이 가장 많은데 MLB 구성에는 없다", own=f"MLB {PLAN} 기본 구성 Zip-front Jacket {gd['Zip-front Jacket']['mlb28']}%",
         action="면 우븐 Zip-front·Blouson Jacket을 시장 추가 모델(시험 물량)로 계산"),
    dict(key="Baseball", claim=f"{BB}(바시티) 점퍼는 한국 시장 관심이 줄었다", own=f"한국 {BB} {f1(SV('TYPE',BB,'KOR','st'))}%로 한국 평균과 비슷",
         action=f"{S27} RAW {BB} 모델 {tbb['ny_n']}개 유지, 한국 본발주는 {BM}부터"),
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
                     f"확대 후보 {CNT['up']}개 가운데 {CNT['mono_up']}개가 {GMA} 모델입니다. 유지(판단 보류)가 많은 것은 {S27} RAW의 {GSM} 모델 {CNT['sml']}개가 " + ("모두 " if CNT['sml_hold'] == CNT['sml'] else f"대부분({CNT['sml_hold']}개) ") + f"중국 {GSM} 낮음 판정에 걸리고, "
                     "한국에서는 다른 라벨값 판정이 높게 나와 두 지역 판정이 엇갈리기 때문입니다.",
                ev=CE("n27", "up", "hold", "nob", "cut", "mono_up", "sml", "sml_hold"))
p4_qty = dict(text=f"{S27} RAW 모델은 아직 {BORD}가 없습니다(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs). 그래서 {PLAN} 물량은 이 페이지에서 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. "
                   f"참고로 {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)

reason = lambda m: sorted({x.replace(" · ", " ") for r in ("KOR", "CHN") for k in ("high", "s_high") for x in (m[r].get(k) or [])})
GDEF = [
    (f"Oldmoney 모노그램 저지 JQD 점퍼", [m for m in up_m if (m.get("labels") or {}).get("GRAPHIC") == GMA], "mono"),
    ("한국 판정만 높은 점퍼", [m for m in up_m if (m.get("labels") or {}).get("GRAPHIC") != GMA], "kor"),
]
rec_groups = []
for title, mm, kind in GDEF:
    if not mm:
        continue
    rs = sorted({x for m in mm for x in reason(m)})
    if kind == "mono":
        why = (f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. {S26} {GMA} 모델 {SV('GRAPHIC',GMA,'ALL','n')}개의 판매율은 {f1(SV('GRAPHIC',GMA,'ALL','st'))}%, {S25} 마감 {f1(SV('GRAPHIC',GMA,'ALL','ly_st'))}%로 두 해 모두 점퍼 평균보다 높았습니다.")
        wev = [SR("GRAPHIC", GMA, "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", GMA, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GMA, "ALL", "ly_st", f"{S25} 마감 판매율")]
        ev26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("GRAPHIC") == GMA][:6]
    else:
        why = (f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. 한국 {BM} 판매율은 {S26} {f1(SV('TYPE',BM,'KOR','st'))}%, 한국 Plain 판매율은 {f1(SV('WEAVE','Plain','KOR','st'))}%로 두 해 모두 한국 평균보다 높았지만, "
               "중국 판정에는 근거가 없어 한국 신호로만 봅니다.")
        wev = [SR("TYPE", BM, "KOR", "st", f"{S26} 판매율"), SR("WEAVE", "Plain", "KOR", "st", f"{S26} 판매율")]
        ev26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("TYPE") == BM and (s.get("reg") or {}).get("KOR")][:6]
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 후보이고, {CHK} 판매율이 지역 평균보다 높으면 " + ("이 묶음부터 본발주에 넣습니다." if kind == "mono" else "한국 본발주에 넣습니다.")
    rec_groups.append(dict(title=title, region="한국 · 중국" if kind == "mono" else "한국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 {GMA} 묶음과 한국 판정만 높은 묶음으로 나눴습니다. "
                      f"{BORD}가 있는 모델이 없어, 확대 후보도 {PLAN} 본발주 때 넣을지와 물량을 정합니다.",
                 ev=CE("judged", "cut", "rec", "up"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]


def FR(r, fam, field, label):
    return R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def FV(r, fam, field):
    return CO["region"][r]["fam"][fam][field]


def MX(r, fam):
    for i, x in enumerate(CO["mix27"][r]):
        if x["family"] == fam:
            return i, x
    raise KeyError(fam)


def MR(r, fam, field, label):
    return R(f"color.mix27.{r}.{MX(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")


MKC = CO["market"]
assert FV("KOR", "black", "verdict") == "확실" and FV("CHN", "white", "verdict") == "확실", "컬러 판정 바뀜"
color_blocks = [
    dict(tag=f"한국 black · 두 해 높음", text=f"한국에서 black 컬러 단위(스타일 × 컬러) {FV('KOR','black','n')}개의 {S26} 판매율은 {f1(FV('KOR','black','st'))}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 높았고, "
                                           f"{S25} 상품 누적 판매율도 {f1(FV('KOR','black','ly_st'))}%로 한국 평균 {f1(CO['region']['KOR']['ly_avg'])}%보다 높았습니다. black은 {S26} 한국 판매 수량의 {f1(MX('KOR','black')[1]['sale_pct'])}%였습니다.",
         ev=[FR("KOR", "black", "n", "컬러 단위 수"), FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "black", "ly_st", f"{S25} 누적 판매율"),
             R("color.region.KOR.ly_avg", f"한국 컬러 단위 {S25} 평균 판매율"), MR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag=f"중국 white · 두 해 높음", text=f"중국에서 white 컬러 단위 {FV('CHN','white','n')}개의 {S26} 판매율은 {f1(FV('CHN','white','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았고, "
                                           f"{S25} 상품 누적 판매율도 {f1(FV('CHN','white','ly_st'))}%로 중국 평균 {f1(CO['region']['CHN']['ly_avg'])}%보다 높았습니다. white는 {S26} 중국 판매 수량의 {f1(MX('CHN','white')[1]['sale_pct'])}%였고, "
                                           f"중국 black 판매율은 {f1(FV('CHN','black','st'))}%로 중국 평균보다 조금 낮았습니다.",
         ev=[FR("CHN", "white", "n", "컬러 단위 수"), FR("CHN", "white", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "white", "ly_st", f"{S25} 누적 판매율"),
             R("color.region.CHN.ly_avg", f"중국 컬러 단위 {S25} 평균 판매율"), MR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "black", "st", f"{S26} 판매율")]),
    dict(tag="시장 컬러", text=f"무신사 점퍼 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, green {MKC['musinsa']['dist']['green']}%, brown {MKC['musinsa']['dist']['brown']}%였고, "
                               f"RED 게시물은 black {f1(gax['color']['black']['mkt']['RED'])}%, brown {f1(gax['color']['brown']['mkt']['RED'])}%, 경쟁사 상품은 black {f1(gax['color']['black']['mkt']['경쟁사'])}%, brown {f1(gax['color']['brown']['mkt']['경쟁사'])}%였습니다. "
                               f"MLB {S26} brown 컬러 단위의 판매율은 한국 {f1(FV('KOR','brown','st'))}%, 중국 {f1(FV('CHN','brown','st'))}%로 두 지역 모두 평균보다 낮았습니다. {S27} RAW에는 아직 컬러가 들어 있지 않아 {BORD} 컬러 비중은 비교하지 못했습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "green", "brown")] +
            [GE("color", "black", "RED", "RED black 비중(%)"), GE("color", "brown", "RED", "RED brown 비중(%)"), GE("color", "black", "경쟁사", "경쟁사 black 비중(%)"), GE("color", "brown", "경쟁사", "경쟁사 brown 비중(%)"),
             FR("KOR", "brown", "st", f"{S26} 판매율"), FR("CHN", "brown", "st", f"{S26} 판매율")]),
]
top_color = dict(text=f"black 컬러 단위의 한국 {S26} 판매율이 {f1(FV('KOR','black','st'))}%(한국 평균 {f1(CO['region']['KOR']['avg'])}%)이고 white 컬러 단위의 중국 판매율이 {f1(FV('CHN','white','st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)로 두 해 모두 평균보다 높았기 때문에, "
                      f"{PLAN} 본발주 컬러는 한국 black, 중국 white 비중을 {S26} 판매 비중(한국 black {f1(MX('KOR','black')[1]['sale_pct'])}%, 중국 white {f1(MX('CHN','white')[1]['sale_pct'])}%)보다 낮추지 않습니다.",
                 ev=[FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", "한국 평균 판매율"), FR("CHN", "white", "st", f"{S26} 판매율"), R("color.region.CHN.avg", "중국 평균 판매율"),
                     MR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)"), MR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)")])

# ── 컬럼별 순위 ─────────────────────────────────────────────────
COLK = {"PRDT_WEIGHT": "제품 무게감", "RA": "텍스처(Ra)", "WEAVE": "조직", "GRAPHIC": "그래픽", "SLOT1_NM": "안감", "SLOT2_NM": "겉감", "TYPE": "종류", "DENIER_YARN": "원사 굵기"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: f"{COLK.get(col, col)} 없음" if t == "없음" else t)
    regs, ev = [], []
    for r in ("KOR", "CHN"):
        vs = [(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) >= 3]
        if len(vs) < 2:
            continue
        vs.sort(key=lambda t: -t[1]["st"])
        (v1, a1), (v9, a9) = vs[0], vs[-1]
        lv = [(v, x) for v, x in vs if x.get("ly_n", 0) >= 2 and x.get("ly_st") is not None]
        same = ""
        if len(lv) >= 2:
            l1 = max(lv, key=lambda t: t[1]["ly_st"])
            same = (f" {S25} 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" {S25} 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · {S25} 마감 판매율"})
        regs.append(f"{RN_[r]} {S26} 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 모델 수"}]
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
add_n = sum(a["n"] for a in ADDS)
LSN = lambda a: a["lifestyle"].replace("(WOMEN'S)", " 여성").replace("(UNISEX)", " 공용")
DSN = lambda a: a["spec"].get("design")
add_txt = []
add_ev = [E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), E(len(ADDS), "시장 추가 묶음 수", "계산: gap adds 개수"), E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(1, "줄일 때 모델 수", "결정 대안")]
for i, a in enumerate(ADDS):
    k, c = trial_k(a), trial_c(a)
    reg = "·".join(x for x, v in (("한국 " + n0(k) + "pcs", k), ("중국 " + n0(c) + "pcs", c)) if v)
    add_txt.append(f"{LSN(a)} {a['n']}개({a['fit']} {DSN(a)}) {reg}")
    add_ev += [AEV(i, "n", f"{LSN(a)} 시장 추가 모델 수")] + ([AEV(i, "trial.KOR.total", f"{LSN(a)} 한국 시험 물량 상한(pcs)")] if k else []) + ([AEV(i, "trial.CHN.total", f"{LSN(a)} 중국 시험 물량 상한(pcs)")] if c else [])
big = max(ADDS, key=lambda a: trial_c(a) + trial_k(a))
iB = ADDS.index(big)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 점퍼 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 낮고 두 해 모두 평균보다 잘 팔린 그래픽은 {GMA}뿐이기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 그대로 추천하되 {GMA} 모델 {CNT['mono']}개를 본발주 우선 후보로 둡니다. "
              f"{BORD}가 아직 없어(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs) 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + CE("rec", "mono") + qty_ev),
    dict(text=f"{GSM} 모델의 판매율이 {S26} {f1(SV('GRAPHIC',GSM,'ALL','st'))}%, {S25} 마감 {f1(SV('GRAPHIC',GSM,'ALL','ly_st'))}%로 두 해 모두 평균보다 낮은데 {S27} RAW에서는 {gsm['cy_n']}개에서 {gsm['ny_n']}개로 늘었기 때문에, "
              f"이 모델들은 본발주 우선 후보에서 빼고 {CHK} 판매율을 본 뒤 넣을지 정합니다.",
         ev=[SR("GRAPHIC", GSM, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GSM, "ALL", "ly_st", f"{S25} 마감 판매율")] + AXE("GRAPHIC", GSM, "cy_n", "ny_n")),
    top_color,
    dict(text=f"한국 {S26} 판매량이 {SW}보다 {f1(abs(yoy['KOR']))}% 줄어 한국 판매율이 {f1(st_now['KOR'])}%({SW} {f1(st_sw['KOR'])}%)인 반면 중국은 판매량이 {f1(abs(yoy['CHN']))}% 늘고 판매율이 {f1(st_now['CHN'])}%({SW} {f1(st_sw['CHN'])}%)이기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정합니다.",
         ev=[yoy_ev[1], now_ev[1], sw_ev[1], yoy_ev[2], now_ev[2], sw_ev[2], ord_ev[0]]),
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
    dict(text=f"{S27} RAW의 {GSM} 모델은 {gsm['ny_n']}개로 {S26} {gsm['cy_n']}개보다 많은데, {S26} {GSM} 판매율은 {f1(SV('GRAPHIC',GSM,'ALL','st'))}%, 중국은 {f1(SV('GRAPHIC',GSM,'CHN','st'))}%로 두 해 모두 평균보다 낮았습니다. "
              + ("이 모델은 모두 중국 판정이 낮아 유지(판단 보류)입니다. " if CNT['sml_hold'] == CNT['sml'] else f"이 가운데 {CNT['sml_hold']}개는 중국 판정이 낮아 유지(판단 보류)입니다. ") + f"한국 {GSM} 판매율은 {f1(SV('GRAPHIC',GSM,'KOR','st'))}%로 한국 평균보다 높았으므로, "
              f"{CHK} 판매율을 보고 이 모델들을 한국 중심으로 넣을지, 중국 본발주에서 뺄지 정합니다.",
         ev=AXE("GRAPHIC", GSM, "ny_n", "cy_n") + [SR("GRAPHIC", GSM, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GSM, "CHN", "st", f"{S26} 판매율"), SR("GRAPHIC", GSM, "KOR", "st", f"{S26} 판매율")] + CE("sml_hold")),
    dict(text=f"{S27} RAW에는 Suede 겉감 모델이 {sue['ny_n']}개, Leather 모델이 {lea['ny_n']}개, 여성 모델이 {gw['ny_n']}개, Light 모델이 {lw['ny_n']}개 있습니다. "
              f"{S26}에서는 Suede 모델 {sue['cy_n']}개의 판매율이 {f1(sue['cy_st'])}%, Leather {lea['cy_n']}개가 {f1(lea['cy_st'])}%, 여성 {gw['cy_n']}개가 {f1(gw['cy_st'])}%, Light {lw['cy_n']}개가 {f1(lw['cy_st'])}%로 모두 점퍼 평균 {f1(st_now['ALL'])}%보다 낮았습니다. "
              f"인스타 레더 비중({gm['smooth_leather']['mkt']['인스타']}%)과 RED 스웨이드 비중({f1(rd['mat']['dist']['suede'])}%)은 시장 수요를 보여 주지만 MLB 판매로는 확인되지 않았으므로, 이 모델들은 {CHK} 판매율을 보고 본발주에 넣을지 정합니다.",
         ev=AXE("SLOT2_NM", "Suede", "ny_n", "cy_n", "cy_st") + AXE("SLOT2_NM", "Leather", "ny_n", "cy_n", "cy_st") + AXE("gender", "WOMEN'S", "ny_n", "cy_n", "cy_st") + AXE("PRDT_WEIGHT", "Light", "ny_n", "cy_n", "cy_st") +
            [now_ev[0], GE("mat", "smooth_leather", "인스타", "인스타 Smooth Leather 비중(%)"), R("market.red.season.mat.dist.suede", "RED Suede 비중(%)")]),
    dict(text=f"Sportive 모델의 {S26} 판매율은 {f1(ls['Sportive']['cy_st'])}%로 {SW} {f1(ls['Sportive']['ly_sw_st'])}%보다 낮고, 충전 안감(Padding) 모델은 {f1(pd['cy_st'])}%로 홑겹(Single) {f1(sg['cy_st'])}%보다 낮았습니다. "
              f"{S27} RAW의 Sportive 모델은 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로, Padding 모델은 {pd['cy_n']}개에서 {pd['ny_n']}개로 줄어 이 결과가 이미 반영돼 있습니다. "
              f"Oldmoney는 {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로 늘었고, MLB DNA 조직감 기준에 맞지 않는 Oldmoney 모델이 {G['dna_sum']['fail_by_item'].get('Oldmoney · 조직감', 0)}개입니다. Oldmoney 모델 수를 그대로 둘지 {CHK} 판매율을 보고 정합니다.",
         ev=AXE("lifestyle", "Sportive", "cy_st", "ly_sw_st", "cy_n", "ny_n") + AXE("SLOT1_NM", "Padding", "cy_st", "cy_n", "ny_n") + AXE("SLOT1_NM", "Single", "cy_st") + AXE("lifestyle", "Oldmoney", "cy_n", "ny_n") +
            [E(G["dna_sum"]["fail_by_item"].get("Oldmoney · 조직감", 0), "Oldmoney 조직감 기준 미달 모델 수", "gap.dna_sum.fail_by_item")]),
    dict(text=f"시장 추가 계산은 {len(ADDS)}개 묶음에서 모델 {add_n}개를 냈고, 모두 면 우븐(Plain Woven) 점퍼입니다. 시험 물량 상한은 " + ", ".join(add_txt) + "입니다. "
              f"이와 별도로 계산한 상한이라 {BORD}에 더하지 않습니다. 상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이라, {LSN(big)} 참고 모델 {nm26(big['ref']['part'])}처럼 사양이 다른 모델이 참고가 되면 커집니다. "
              "시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=add_ev),
    dict(text=(f"{S27} RAW 모델 {CNT['n27']}개 중 {CNT['tba']}개는 라이프스타일 라벨이 TBA라 판정에서 빠졌습니다. " if CNT["tba"] else f"{S27} RAW 모델 {CNT['n27']}개는 모두 라이프스타일 라벨이 있습니다. ")
              + f"다만 {S27} RAW의 조직 칸에는 Double jqd·Double JQD, Plain·Plain Weave처럼 같은 조직이 다른 이름으로 적힌 모델이 있어 RAW 입력 정리가 필요합니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 RAW 모델이 늘거나 선발주가 들어오면 이 페이지의 판정과 물량을 다시 계산합니다.",
         ev=CE("n27", "tba") + ([E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/{ITEM}_weekly.json D") for k in ("a", "b", "add", "del")] if WD else [])),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·성별·핏·기장·제품 무게감·안감·겉감은 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} 모델은 RAW 입력 단계이고, {BORD}가 있는 모델이 없습니다. 본발주 물량도 아직 없습니다.",
        f"{S27} RAW의 조직 칸에 같은 조직이 다른 이름으로 적혀 있고, 컬러는 아직 들어 있지 않습니다.",
        "중국 지사 매장 조사에는 점퍼 응답이 없습니다.",
        f"티몰 상위 상품의 대부분이 가을 신상이고, 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(iwin[0])}부터) 안의 게시물입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{S26A} 점퍼 판매율이 {SW}보다 {gap_pp(st_now['ALL'], st_sw['ALL'])}%p 낮고 두 해 모두 잘 팔린 그래픽이 {GMA}뿐이기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하고 {GMA} 모델 {CNT['mono']}개를 본발주 우선 후보로 둡니다.",
    f"· 물량 — {BORD}가 아직 없어, 본발주 물량은 {CHK} 판매율로 정합니다.",
    f"· 지역 — 한국 판매량은 {SW}보다 {f1(abs(yoy['KOR']))}% 줄었고 중국은 {f1(abs(yoy['CHN']))}% 늘었습니다.",
    f"· 점검 — {S26}에 덜 팔린 {GSM} 모델이 {gsm['cy_n']}개에서 {gsm['ny_n']}개로, Suede 모델이 {sue['cy_n']}개에서 {sue['ny_n']}개로 늘어 본발주 전에 다시 봅니다.",
    f"· 컬러 — 한국 black과 중국 white가 두 해 모두 평균보다 잘 팔렸습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[now_ev[0], sw_ev[0], E(round(abs(st_now['ALL'] - st_sw['ALL']), 1), f"{S26} 지금과 {SW} 판매율 차이(%p)", "계산: summary.TTL.cy.st - ly_same_week.st")] + CE("rec", "mono") +
                   [yoy_ev[1], yoy_ev[2]] + AXE("GRAPHIC", GSM, "cy_n", "ny_n") + AXE("SLOT2_NM", "Suede", "cy_n", "ny_n"))

LBL_RX = [r"Ra-Lv(\d)", r"(\d+)[DdSs]\b", r"MA-(\d)"]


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


# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄: 새 판 계획(RAW 유지·본발주 우선 후보·시장 추가·결정)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{BORD}가 아직 없어 {PLAN} 물량은 이 페이지에서 정하지 않습니다. 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정하고, 중국 본발주는 {GMA} 모델부터 정합니다.",
               ev=[ord_ev[0]]),
    "I2": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 유지하지만, 여성 모델 {gw['ny_n']}개와 Light 모델 {lw['ny_n']}개는 본발주 우선 후보로 두지 않고 {CHK} 판매율을 본 뒤 넣을지 정합니다.",
               ev=CE("n27") + AXE("gender", "WOMEN'S", "ny_n") + AXE("PRDT_WEIGHT", "Light", "ny_n")),
    "I3": dict(text=f"{S27} RAW의 {GMA} 모델 {CNT['mono']}개는 {PLAN} 본발주 우선 후보로 두고, 여성 모노그램 크롭자켓(3FJPA2274)은 {CHK} 판매율을 보고 물량을 정합니다.",
               ev=CE("mono")),
    "I4": dict(text=f"한국 {PLAN} 본발주는 {S26} 한국 판매율이 한국 평균보다 높았던 {BM} 모델부터 정하고, {S27} RAW의 Suede 모델 {sue['ny_n']}개는 {CHK} 한국 판매율을 보고 넣을지 정합니다.",
               ev=AXE("SLOT2_NM", "Suede", "ny_n")),
    "I5": dict(text=f"중국 {PLAN} 본발주는 {CHK} 중국 판매율과 중국 지사 주간 리포트의 MLB 점퍼 판매 증감을 함께 보고 정합니다.", ev=[]),
    "I6": dict(text=f"{S26} 판매 이력이 없거나 적은 소재(Leather·Suede·Corduroy·Fleece) 모델의 물량은 이 페이지에서 정하지 않습니다. {BORD}가 없는 모델은 {CHK} 판매율을 보고 본발주 때 정합니다.", ev=[]),
}
# 옛 FW 원고 문장 중 문장 명확성 금지 표현(clarity_check)을 뜻을 바꾸지 않고 고친 표(override·r84 단계 FW에서 적용)
fw_fix = [
    ['25F 같은 주 비교와 예상 마감 비교가 같은 방향입니다.', '25F 같은 주 비교와 예상 마감 비교 모두 26F 판매율이 25F보다 낮다고 보여 줍니다.'],   # 12/22 FW 공통 검사(clarity)
    ['두 시즌 연속 같은 방향이고 회의 원문(모노그램 JP 매출 45% 이상)과도 같습니다.', 'Monogram Aop 판매율이 두 시즌 연속 점퍼 전체 평균보다 높았고, 회의 원문(모노그램 JP 매출 45% 이상)과도 일치합니다.'],   # 12/22 FW 공통 검사(clarity)
    ["27F RAW가 가장 많이 늘린 라벨이 26F에 가장 약했습니다", "27F RAW가 가장 많이 늘린 라벨이 26F에 판매율이 가장 낮았습니다"],
    ["한국 점퍼 수요는 바시티에서 레더·스웨이드 블루종으로 옮겨 가,", "한국 점퍼 수요는 바시티에서 줄고 레더·스웨이드 블루종에서 늘어,"],
    ["또 27F RAW와 같은 방향으로 늘린 여성·Light가 26F 전체 판매율 ", "또 27F RAW가 모델 수를 늘린 여성·Light는 26F 전체 판매율이 "],
    ["25F에 가장 강했던 Light가 26F에 무너진 이유는", "25F 같은 주에 판매율이 가장 높았던 Light가 26F에 평균보다 낮아진 이유는"],
    ["중량 Standard는 두 나라 모두 강했고,", "중량 Standard는 두 나라 모두 그 지역 평균보다 판매율이 높았고,"],
    ["중국 점퍼 수요가 다운에서 일상 아우터로 옮겨 가는 가운데", "중국 점퍼 수요가 다운보다 일상 아우터에서 늘어나는 가운데"],
    ["한국 43.6%로 한국에서만 강했습니다", "한국 43.6%로 한국에서만 한국 평균보다 높았습니다"],
    ["두 나라 모두 약한 라벨값은", "두 나라 모두 판매율이 그 지역 평균보다 낮은 라벨값은"],
    ["로 가장 강했던 라벨값입니다", "로 판매율이 가장 높았던 라벨값입니다"],
    ["로 가장 강했던 라벨입니다", "로 판매율이 가장 높았던 라벨입니다"],
    ["한국에서만 강한 것은", "한국에서만 판매율이 한국 평균보다 높은 것은"],
    ["중국에서만 강한 것은", "중국에서만 판매율이 중국 평균보다 높은 것은"],
    ["두 지역 모두 약한 것은", "두 지역 모두 판매율이 그 지역 평균보다 낮은 것은"],
    ["지난주까지 두 지역 모두 강했지만", "지난주까지 두 지역 모두 그 지역 평균보다 높았지만"],
    ["한국만 강한 쪽으로 옮겼습니다", "한국에서만 평균보다 높은 쪽으로 바뀌었습니다"],
    ["한국 점퍼 수요가 바시티에서 레더·스웨이드 블루종으로 옮겨 갔습니다", "한국 점퍼 수요가 바시티보다 레더·스웨이드 블루종에서 늘었습니다"],
    ["여성 Comfortable 크롭은 약했습니다", "여성 Comfortable 크롭은 중국 평균보다 덜 팔렸습니다"],
    ["중국 점퍼 시장 전체는 약하지만 MLB는 시장보다 나았습니다", "중국 점퍼 시장 전체는 줄었지만 MLB 판매는 시장보다 덜 줄었습니다"],
]
# 12/21 FW JP: 27F 선발주가 없어 화면 공통 문장의 '0pcs'·'0.0%에서 0.0%로' 물량 비교를 본발주 안내로 바꾼다(숫자는 팩 axes 의 27F RAW 모델 수)
if NO_PRE:
    for _a in PK["internal"]["axes"]:
        for _r in _a["rows"]:
            for _rg in ("한국", "중국"):
                for _ar, _rk in (("▲", "1위"), ("▼", "꼴찌")):
                    _o = (f"{_ar} {_rg} 판매율 {_rk} {_r['value']} 모델 수는 {S27}와 {PLAN} 모두 0개이고, {_rg} 물량에서 차지하는 비중은 {BORD} 0.0%에서 {PLAN} 0.0%로 같습니다.")
                    _n = (f"{_ar} {_rg} 판매율 {_rk} {_r['value']} 모델은 {S27} RAW에 {_r['ny_n']}개 있고, 물량 비중은 본발주 때 정합니다." if _r["ny_n"]
                          else f"{_ar} {_rg} 판매율 {_rk} {_r['value']} 모델은 {S27} RAW에 없습니다.")
                    fw_fix.append([_o, _n])
    for _rg in ("한국", "중국"):
        fw_fix.append([f" 모델 수는 {S27}와 {PLAN} 모두 0개이고, {_rg} 물량에서 차지하는 비중은 {BORD} 0.0%에서 {PLAN} 0.0%로 같습니다.", f" 모델의 {PLAN} 물량 비중은 본발주 때 정합니다."])
    fw_fix += [
        [f"이 컬럼의 1위·꼴찌 값은 {PLAN} 물량 비중이 {BORD}와 거의 같습니다(변화 0.5%p 미만).", f"{BORD}가 없어 이 컬럼 값의 {PLAN} 물량 비중은 아직 계산하지 않았습니다."],
        [f"{PLAN} 비중 변화가 0.5%p 미만인 값 ", f"{PLAN} 물량 비중을 아직 계산하지 않은 값 "],
        [" 비중 변화가 0.5%p 미만인 값은 접어 두었습니다.", f" {BORD}가 없어 물량 비중을 아직 계산하지 않은 값은 접어 두었습니다."],
        [f"{PLAN}는 {S27} 라벨 기준 기본 구성 0개로 셉니다.", f"{BORD}가 없어 {PLAN} 물량 비중은 계산하지 않았습니다."],
        [f"제외 모델이 없어 옮겨 올 물량이 없으므로 {PLAN} 물량은 {BORD}와 같습니다.", f"{BORD}가 없어 {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        [f"물량 {BORD} 0 → {PLAN} 제안 0pcs", f"물량 {BORD} 없음 · 본발주 때 결정"],
        ["Lifestyle 합계는 한국·중국 0pcs입니다. 동남아 등 0pcs를 더하면 전체 0pcs입니다.", f"{BORD}가 없어 Lifestyle 물량 합계는 아직 없습니다."],
        [f"모델 수를 {BORD} ", f"모델 수를 {S27} RAW "],
        [f"모델 수는 {BORD} 대비", f"모델 수는 {S27} RAW 대비"],
        ["구성합니다. 물량은 0pcs입니다.", "구성합니다. 물량은 본발주 때 정합니다."],
        [f"막대는 모델 비중, 물량은 {BORD} 대비 변화입니다", f"막대는 모델 비중이고, {BORD}가 없어 물량 변화는 없습니다"],
        [f"{PLAN} 한국 물량은 {S27} 한국 선발주 0pcs에서 0pcs로, 중국 물량은 {S27} 중국 선발주 0pcs에서 0pcs로 정합니다.", f"{BORD}가 없어 {PLAN} 한국·중국 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        [f"{PLAN} 점퍼 물량은 {BORD} 0pcs에서 0pcs로 0% 줄어듭니다. 한국 물량은 0% 줄고, 중국 물량은 0% 줄어듭니다.", f"{BORD}가 없어 {PLAN} 점퍼 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        [" 한국 0pcs·중국 0pcs", " 물량은 본발주 때 결정"],
    ]
# 옛 FW AI 판단 6(물량 증가)·사건 표의 옛 구성안 문장 → 27F RAW 모델 수 기준(선발주가 없어 물량 비교 없음)
_NEWMAT = [m for m in M if (m.get("labels") or {}).get("SLOT2_NM") in ("Leather", "Suede", "Corduroy") or (m.get("labels") or {}).get("SLOT1_NM") == "Fleece"]
_NV_B = NV["야구점퍼"][1]
fw_fix += [
    ["늘어나는 물량의 대부분은 판매 이력 없는 소재입니다", f"{S27} RAW에는 {S26} 판매 이력이 없거나 적은 소재 모델이 {len(_NEWMAT)}개 있습니다"],
    ["27F 전체 물량 80,360pcs는 26F 전체 입고 66,512pcs보다 20.8% 많습니다. 늘어나는 곳은 중국 Oldmoney(17,750pcs → 37,705pcs)이고, 그 안에는 26F에 없던 레더·스웨이드·Corduroy·Fleece 모델 10개가 들어 있습니다.",
     f"{S27} RAW 모델 {CNT['n27']}개 가운데 Leather·Suede·Corduroy·Fleece 모델은 {len(_NEWMAT)}개이고, "
     + ("모두 Oldmoney 모델입니다. " if all(m['lifestyle'] == 'Oldmoney' for m in _NEWMAT) else f"그중 Oldmoney 모델이 {sum(1 for m in _NEWMAT if m['lifestyle'] == 'Oldmoney')}개입니다. ")
     + f"{BORD}가 없어 물량은 아직 없습니다."],
    ["MLB 26F 여성 크롭은 한국 16.0%였습니다", f"MLB 26F 여성 크롭(3FJPB0464)은 한국 판매율 {f1(CY['3FJPB0464']['kor_st'])}%였습니다"],
    ["판매 이력 없는 신소재 모델은 중국 Oldmoney 판매 시즌 모델 가운데 가운데 모델의 입고만큼만 받고, 모노그램 Jacquard처럼 판매 이력이 있는 모델은 판매율 배수를 곱한 물량을 받습니다.",
     f"판매 이력 없는 소재 모델은 {S26} 판매율로 물량을 정할 근거가 없어, {CHK} 판매율과 시장 반응을 함께 보고 본발주에서 넣을지 정합니다."],
    ["전체 물량은 전략서 목표 발주(107,432pcs)보다 25.2% 적어 회사 계획 범위 안입니다.", "전략서는 'Old Money 집중'을 방향으로 두고 있어, Oldmoney 소재 모델을 모두 빼면 전략서 방향과 어긋납니다."],
    ["물량은 계산식 값이지만 신소재 모델의 실제 판매율은 알 수 없습니다.", "소재 모델 수는 27F RAW에서 센 값이지만, 판매 이력이 없는 소재 모델의 실제 판매율은 알 수 없습니다."],
    ["27F 스웨이드 4개·코듀로이 2개를 시험으로 남깁니다.", f"{S27} RAW의 Suede 모델 {AXV('SLOT2_NM', 'Suede', 'ny_n')}개·Corduroy 모델 {AXV('SLOT2_NM', 'Corduroy', 'ny_n')}개는 {CHK} 판매율을 보고 본발주 때 넣을지 정합니다."],
    ["바시티는 리버시블·가죽 소매로 고급화합니다 — 27F 중국 모노그램 셰르파는 리버시블로 냅니다.", "해외 협업 바시티는 리버시블·가죽 소매로 값을 올렸습니다."],
    ["네이버 '야구점퍼' 최근 4주 검색은 +23.5%로 반등해", f"네이버 '야구점퍼' 최근 4주 검색은 25F 같은 기간보다 {f1(_NV_B['r4_yoy'])}% 많아"],
]
fw_fix += [   # 옛 VOC 실행 문장(옛 27F 구성안 숫자) → 27F RAW 기준 · 시험 물량은 선발주와 별도 상한
    ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
    ["27F 한국 Sportive 바시티 4개와 레더 카라 봄버는", f"{PLAN} 한국 Sportive 바시티와 레더 칼라 봄버는"],
    ["27F 스웨이드·레더 모델은 black과", f"{PLAN} 스웨이드·레더 모델은 black과"],
    ["27F 신세틱 스웨이드 11개는", f"{S27} RAW의 Suede 모델 {AXV('SLOT2_NM', 'Suede', 'ny_n')}개는"],
    ["컬러 비중은 MLB 27FW 컬러 수 기준 0.0%이고", f"컬러는 {BORD}가 없어 MLB {PLAN} 컬러 비중을 아직 셀 수 없고"],
]
fw_fix += [
    ['"compare": "28F 28.1%"', '"compare": "26F 28.1%"'],
    ["26F 18개 · 권고 25개", f"26F 18개 · {PLAN} 제안 {len(M) - len(cut_m) + add_n}개"],   # 옛 원고 KPI 칸의 옛 권고 모델 수   # 옛 FW 원고 시즌 오기
    ["26F 점퍼 전체 판매량은 25F 같은 주보다 19.0% 많지만", f"26F 점퍼 전체 판매량은 25F 같은 주보다 {f1(SUMM['TTL']['sale_yoy_same_week_pct'])}% 많지만"],   # 옛 원고 숫자 → 현재 팩 summary
]
from ne_build import check as _nb_check
_ie = []
for _k, _b in insight_so.items():
    add_lbl(_b)
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))
cut_note = dict(text=f"제외 후보는 없습니다. {S27} RAW 모델 가운데 판매율이 낮은 조합에만 해당하는 모델이 없습니다.", ev=CE("cut"))
for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    add_lbl(x, ("saw",))

out = dict(stem=STEM, title=f"JP {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="그래픽",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 {GSM} 모델 {gsm['ny_n']}개를 모두 본발주에 넣을까?", options=["모두 넣습니다", f"{CHK} 판매율을 보고 한국 중심으로 넣습니다"],
                    recommend=f"{CHK} 판매율을 보고 한국 중심으로 넣습니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[3]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "groups", [(g["title"], len(g["codes"])) for g in rec_groups], "claims", [(c["key"], c["grade"]) for c in claims], "tmall", len(TMR), TM_EX, "above", above, "below", below)
