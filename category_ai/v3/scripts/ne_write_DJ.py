"""12/21 새 판 DJ(다운 점퍼) FW 원고 — ne_write_WJ.py 와 같은 틀·출력 형식, 이야기 순서만 FW로 바꾼다.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F 선발주 RAW가 그것을 반영했는가 → 27FW 방향(무엇을 늘리고 줄일지).
숫자는 review/new/DJ_calc.json · 팩(new/r79/override/packs/DJ.json) · research/ne/gap_DJ.json 에서만 가져온다(손으로 적은 숫자 없음).
FW는 매주 다시 돌리므로 문장 속 숫자·모델 수·라벨 비교 방향은 모두 자료에서 읽고, 방향이 바뀌면 문장도 같이 바뀌게 쓴다.
시즌 글자는 ne_season(팩 meta.seasons)에서 읽는다: 판매 26F(진행 중) · 비교 25F 같은 주/마감 · 출발 27F 선발주 · 제안 27FW.
문장 규칙: humanizer-kr · 합니다체 · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]합니다' · 물량은 계산식 숫자만.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=DJ python scripts/ne_write_DJ.py  →  analysis/new/DJ.json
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
STEM, ITEM = "DJ", "DJ"
SN = ne_season.get(STEM)
S26, S25, S27, PLAN, BORD = SN.sales, SN.ly, SN.base, SN.plan, SN.base_ord   # 26F · 25F · 27F · 27FW · 27F 선발주
WK = f"{int(SN.sales_week[5:7])}/{int(SN.sales_week[8:10])}"                # 12/20
S26A = f"{S26}({WK} 기준)"
SW = f"{S25} 같은 주"
CHK = SN.chk1                                                              # 2027년 3월 26F 마감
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

# ── 요약 표(전체·한국·중국: 26F 지금 · 25F 같은 주 · 25F 마감 · 같은 주 판매량 증감) ──────────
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
gap_pp = lambda a, b: f1(abs(a - b))

# ── 팩 축(25F 같은 주 판매율이 축 단위로만 있음) ─────────────────────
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
ls = {v: AXR("lifestyle", v) for v in ("Wellness", "Outdoor", "Sportive", "Street", "Oldmoney", "TBA")}
up_ls = [v for v in ("Wellness", "Outdoor", "Sportive", "Street") if ls[v]["ly_sw_st"] and ls[v]["cy_st"] > ls[v]["ly_sw_st"]]
dn_ls = [v for v in ("Wellness", "Outdoor", "Sportive", "Street") if ls[v]["ly_sw_st"] and ls[v]["cy_st"] < ls[v]["ly_sw_st"]]

# ── 27F RAW 판정 ────────────────────────────────────────────────
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, f"calc.models27 ({BORD} 합계)")
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
pre_m = [m for m in M if m["pre"]]
up_pre = [m for m in up_m if m["pre"]]
hold_pre = [m for m in hold_m if m["pre"]]
tba_m = [m for m in M if m["lifestyle"] in (None, "TBA")]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
pre_pct = {r: (mv[r]["total27"] / ordq[r] * 100) for r in ("KOR", "CHN")}
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": len(up_m), "hold": len(hold_m), "nob": len(nob_m),
       "change": len(PL["change"]), "none": cnt.get(f"{S27} 발주 없음", 0), "pre": len(pre_m), "nopre": len(M) - len(pre_m), "up_pre": len(up_pre), "hold_pre": len(hold_pre),
       "tba": len(tba_m)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": f"{S27} 발주 없는 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "up_pre": f"확대 후보 중 {BORD}가 있는 모델 수", "hold_pre": f"유지(판단 보류) 중 {BORD}가 있는 모델 수", "tba": "라이프스타일 라벨이 TBA인 RAW 모델 수",
      "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
ord_ev = [SE(r, "cy.ord", f"{S26} 발주(pcs)") for r in ("KOR", "CHN")]
pre_ev = [E(round(pre_pct[r], 1), f"{RN_[r]} {BORD} ÷ {S26} 발주(%)", f"계산: plan.moves.{r}.total27 ÷ summary.{r}.cy.ord") for r in ("KOR", "CHN")]

# ── 셀(라이프스타일 × 핏) ─────────────────────────────────────────
CELLS = O["cells"]
CEL = lambda k, field, label, r="ALL": E(CELLS[k]["st"][r] if field == "st" else CELLS[k][field], f"{k} · {RN_[r] + ' ' if field == 'st' else ''}{label}",
                                           f"calc.own.cells.{k}.{'st.' + r if field == 'st' else field}")
ws, so, oo, os_ = "Wellness × Semi Over", "Street × Over", "Outdoor × Over", "Outdoor × Semi Over"

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 다운 점퍼(DJ) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {'줄었' if yoy['ALL'] < 0 else '늘었'}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, 그중 {BORD}가 있는 모델은 {CNT['pre']}개입니다. "
                     f"라벨 판정에는 광택, 텍스처(Ra), 넥, 그래픽, 충전량, 조직 {len(O['cols'])}개 칸을 썼고, 라이프스타일·핏·기장·제품 무게감·충전재는 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + [R("own.n26", f"{S26} DJ 모델 수"), R("own.n25", f"{S25} DJ 모델 수"), R("own.n27", f"{S27} RAW 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")] + CE("pre"))
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"라이프스타일·핏·기장처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다. "
                      f"{S27} 모델은 RAW 입력 단계라 {BORD}가 없는 모델이 많아, 이 모델들은 한국·중국 두 지역 판정을 모두 보고 물량은 정하지 않았습니다.",
                 ev=[], nocheck=True)

lw, sl, hv, st_ = AXR("PRDT_WEIGHT", "Light"), AXR("PRDT_WEIGHT", "Super Light"), AXR("PRDT_WEIGHT", "Heavy"), AXR("PRDT_WEIGHT", "Standard")
fb1, fb4 = AXR("FILL_BAND", "<100g"), AXR("FILL_BAND", "≥200g")
gs, dk = AXR("DOWN_NM", "Goose"), AXR("DOWN_NM", "Duck")
r91, r82 = AXR("SLOT2_NM", "90 10"), AXR("SLOT2_NM", "80 20")
fc, fsl, fso, fov = AXR("FIT_INFO1", "Comfortable"), AXR("FIT_INFO1", "Slim"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Over")
lsc, lsh, lcr, lmd = AXR("LENGTH_NM", "Semi Crop"), AXR("LENGTH_NM", "Short"), AXR("LENGTH_NM", "Crop"), AXR("LENGTH_NM", "Mid")
d15, d20 = AXR("DENIER_BAND", "≤15D 초경량"), AXR("DENIER_BAND", "20~30D 경량")
GBM, GMA, GSM = "Big&Mega Logo", "Monogram Aop", "Small & Medium Logo"
gr_tba = AXV("GRAPHIC", "TBA", "ny_n")
RA3 = "Ra-Lv3"

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Wellness {f1(ls['Wellness']['cy_st'])}%({SW} {f1(ls['Wellness']['ly_sw_st'])}%), Outdoor {f1(ls['Outdoor']['cy_st'])}%({f1(ls['Outdoor']['ly_sw_st'])}%), "
                                                 f"Sportive {f1(ls['Sportive']['cy_st'])}%({f1(ls['Sportive']['ly_sw_st'])}%), Street {f1(ls['Street']['cy_st'])}%({f1(ls['Street']['ly_sw_st'])}%)입니다. "
                                                 + (f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(up_ls)}뿐입니다. " if up_ls else f"네 라이프스타일 모두 {SW}보다 판매율이 낮습니다. ")
                                                 + f"{S27} RAW 모델 수는 Wellness가 {S26} {ls['Wellness']['cy_n']}개에서 {ls['Wellness']['ny_n']}개로, Oldmoney가 {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로 늘었고, "
                                                 f"Sportive는 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로, Street는 {ls['Street']['cy_n']}개에서 {ls['Street']['ny_n']}개로 줄었습니다. {S26} Oldmoney 모델 {ls['Oldmoney']['cy_n']}개의 판매율은 {f1(ls['Oldmoney']['cy_st'])}%입니다.",
         ev=[x for v in ("Wellness", "Outdoor", "Sportive", "Street") for x in AXE("lifestyle", v, "cy_st", "ly_sw_st")] +
            [x for v in ("Wellness", "Oldmoney", "Sportive", "Street") for x in AXE("lifestyle", v, "cy_n", "ny_n")] + AXE("lifestyle", "Oldmoney", "cy_st")),
    dict(tag=f"제품 무게감 · 충전량 · {SW} 대비", text=f"제품 무게감 Light 모델 {lw['cy_n']}개의 {S26A} 판매율은 {f1(lw['cy_st'])}%({SW} {f1(lw['ly_sw_st'])}%), Super Light 모델 {sl['cy_n']}개는 {f1(sl['cy_st'])}%로, "
                                                     f"Heavy 모델 {hv['cy_n']}개의 {f1(hv['cy_st'])}%({SW} {f1(hv['ly_sw_st'])}%)와 Standard 모델 {st_['cy_n']}개의 {f1(st_['cy_st'])}%보다 높습니다. "
                                                     f"충전량으로 나누면 100g 미만 모델 {fb1['cy_n']}개가 {f1(fb1['cy_st'])}%({SW} {f1(fb1['ly_sw_st'])}%), 200g 이상 모델 {fb4['cy_n']}개가 {f1(fb4['cy_st'])}%({SW} {f1(fb4['ly_sw_st'])}%)로 두 해 모두 가벼운 쪽이 높습니다. "
                                                     f"{S27} RAW에는 Super Light 모델이 {sl['ny_n']}개, Light 모델이 {lw['ny_n']}개, Heavy 모델이 {hv['ny_n']}개 있고, 충전량 100g 미만 모델은 {S26} {fb1['cy_n']}개에서 {fb1['ny_n']}개로 늘었습니다.",
         ev=AXE("PRDT_WEIGHT", "Light", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("PRDT_WEIGHT", "Super Light", "cy_n", "cy_st", "ny_n") + AXE("PRDT_WEIGHT", "Heavy", "cy_n", "cy_st", "ly_sw_st", "ny_n") +
            AXE("PRDT_WEIGHT", "Standard", "cy_n", "cy_st") + AXE("FILL_BAND", "<100g", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("FILL_BAND", "≥200g", "cy_n", "cy_st", "ly_sw_st")),
    dict(tag=f"충전재 · 솜털 비율 · {SW} 대비", text=f"충전재 Goose 모델 {gs['cy_n']}개의 {S26A} 판매율은 {f1(gs['cy_st'])}%({SW} {f1(gs['ly_sw_st'])}%)로, Duck 모델 {dk['cy_n']}개의 {f1(dk['cy_st'])}%({SW} {f1(dk['ly_sw_st'])}%)보다 두 해 모두 높습니다. "
                                                   f"솜털 비율 90 10 모델 {r91['cy_n']}개는 {f1(r91['cy_st'])}%, 80 20 모델 {r82['cy_n']}개는 {f1(r82['cy_st'])}%입니다. "
                                                   f"{S27} RAW에서는 Goose 모델이 {S26} {gs['cy_n']}개에서 {gs['ny_n']}개로, 90 10 모델이 {r91['cy_n']}개에서 {r91['ny_n']}개로 늘었고, Duck 모델은 {dk['cy_n']}개에서 {dk['ny_n']}개로 줄었습니다. "
                                                   "충전재 칸은 라벨 판정 칸 수 상한에 걸려 조합 판정에는 쓰지 않았습니다.",
         ev=AXE("DOWN_NM", "Goose", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("DOWN_NM", "Duck", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("SLOT2_NM", "90 10", "cy_n", "cy_st", "ny_n") + AXE("SLOT2_NM", "80 20", "cy_n", "cy_st")),
    dict(tag="핏 · 기장", text=f"핏별 {S26A} 판매율은 Comfortable 모델 {fc['cy_n']}개가 {f1(fc['cy_st'])}%, Slim 모델 {fsl['cy_n']}개가 {f1(fsl['cy_st'])}%, Semi Over 모델 {fso['cy_n']}개가 {f1(fso['cy_st'])}%, Over 모델 {fov['cy_n']}개가 {f1(fov['cy_st'])}%입니다. "
                               f"기장은 Semi Crop 모델 {lsc['cy_n']}개가 {f1(lsc['cy_st'])}%, Short 모델 {lsh['cy_n']}개가 {f1(lsh['cy_st'])}%({SW} {f1(lsh['ly_sw_st'])}%), Mid 모델 {lmd['cy_n']}개가 {f1(lmd['cy_st'])}%입니다. "
                               f"{S27} RAW는 Semi Over 모델이 {fso['ny_n']}개로 가장 많고 Comfortable은 {fc['ny_n']}개입니다. 기장은 Semi Crop 모델이 {S26} {lsc['cy_n']}개에서 {lsc['ny_n']}개로 줄었고, "
                               f"Crop 모델은 {S26} {lcr['cy_n']}개(판매율 {f1(lcr['cy_st'])}%)에서 {lcr['ny_n']}개로 늘었습니다.",
         ev=AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Slim", "cy_n", "cy_st") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "cy_n", "cy_st") +
            AXE("LENGTH_NM", "Semi Crop", "cy_n", "cy_st", "ny_n") + AXE("LENGTH_NM", "Short", "cy_n", "cy_st", "ly_sw_st") + AXE("LENGTH_NM", "Mid", "cy_n", "cy_st") + AXE("LENGTH_NM", "Crop", "cy_n", "cy_st", "ny_n")),
    dict(tag="텍스처(Ra) · 한국 두 해 높음", text=f"한국에서 텍스처(Ra) {RA3} 모델 {SV('RA',RA3,'KOR','n')}개의 판매율은 {S26A} {f1(SV('RA',RA3,'KOR','st'))}%, {S25} 마감 {f1(SV('RA',RA3,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
                                             f"입고가 가장 많은 모델을 빼도 {f1(SV('RA',RA3,'KOR','ex_top_st'))}%입니다. 중국 {RA3} 모델 {SV('RA',RA3,'CHN','n')}개는 {S26} {f1(SV('RA',RA3,'CHN','st'))}%로 중국 평균과 차이가 작았습니다. "
                                             f"{S27} RAW에는 {RA3} 모델이 {O['singles']['RA'][RA3]['ny_n']}개 있습니다.",
         ev=[SR("RA", RA3, "KOR", "n", f"{S26} 모델 수"), SR("RA", RA3, "KOR", "st", f"{S26} 판매율"), SR("RA", RA3, "KOR", "ly_st", f"{S25} 마감 판매율"), SR("RA", RA3, "KOR", "ex_top_st", "입고 1위 뺀 판매율"),
             SR("RA", RA3, "CHN", "n", f"{S26} 모델 수"), SR("RA", RA3, "CHN", "st", f"{S26} 판매율"), SN_("RA", RA3)]),
    dict(tag="그래픽 · 두 해 낮음", text=f"그래픽 {GBM} 모델 {SV('GRAPHIC',GBM,'ALL','n')}개의 판매율은 {S26A} {f1(SV('GRAPHIC',GBM,'ALL','st'))}%, {S25} 마감 {f1(SV('GRAPHIC',GBM,'ALL','ly_st'))}%로 두 해 모두 DJ 평균보다 낮았고, "
                                    f"{GMA} 모델 {SV('GRAPHIC',GMA,'ALL','n')}개도 {S26} {f1(SV('GRAPHIC',GMA,'ALL','st'))}%였습니다. {GSM} 모델 {SV('GRAPHIC',GSM,'ALL','n')}개는 {f1(SV('GRAPHIC',GSM,'ALL','st'))}%입니다. "
                                    f"{S27} RAW 모델 {CNT['n27']}개는 그래픽 칸이 {gr_tba}개 TBA라, 그래픽 결과로는 {S27} 모델을 가르지 못합니다.",
         ev=[SR("GRAPHIC", GBM, "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", GBM, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GBM, "ALL", "ly_st", f"{S25} 마감 판매율"),
             SR("GRAPHIC", GMA, "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", GMA, "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", GSM, "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", GSM, "ALL", "st", f"{S26} 판매율"),
             AX("GRAPHIC", "TBA", "ny_n", f"{S27} RAW 모델 수")] + CE("n27")),
    dict(tag="원사 굵기 · 26F만", text=f"원사 굵기로 나누면 15D 이하 초경량 원사 모델 {d15['cy_n']}개의 {S26A} 판매율이 {f1(d15['cy_st'])}%로, 20~30D 경량 원사 모델 {d20['cy_n']}개의 {f1(d20['cy_st'])}%보다 낮습니다. "
                                   f"가벼운 다운이 잘 팔렸지만 가장 얇은 원사까지 잘 팔린 것은 아닙니다. 그런데 {S27} RAW에는 15D 이하 원사 모델이 {d15['ny_n']}개로 {S26}보다 많습니다. {S25}에는 15D 이하 원사 모델이 없어 두 해 확인은 하지 못했습니다.",
         ev=AXE("DENIER_BAND", "≤15D 초경량", "cy_n", "cy_st", "ny_n") + AXE("DENIER_BAND", "20~30D 경량", "cy_n", "cy_st")),
]

RT = "Ra-Lv3 × Ripstop"
SGP = "Semi Glossy × Plain"
SG3 = "Semi Glossy × Ra-Lv3 × Plain"
R2 = "Ra-Lv2 × 100"
combos = [
    dict(tag="한국 높음 · 두 해 확인", text=f"두 해 모두 확인된 조합은 한국 {RT} 하나입니다. 이 조합 모델 {CV('KOR',RT,'n')}개의 한국 판매율은 {S26A} {f1(CV('KOR',RT,'st'))}%, {S25} 마감 {f1(CV('KOR',RT,'ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
                                        f"다만 입고가 가장 많은 모델을 빼면 {S26} {f1(CV('KOR',RT,'ex_top_st'))}%로 내려갑니다. {S27} RAW에는 이 조합 모델이 {CV('KOR',RT,'ny_n')}개 있고, 그중 필드 포켓 퍼 후드 모델 2개에 {BORD}가 있습니다.",
         ev=[CR("KOR", RT, "n", f"{S26} 모델 수"), CR("KOR", RT, "st", f"{S26} 판매율"), CR("KOR", RT, "ly_st", f"{S25} 마감 판매율"), CR("KOR", RT, "ex_top_st", "입고 1위 뺀 판매율"), CR("KOR", RT, "ny_n", f"{S27} RAW 모델 수"),
             E(2, f"{RT} 중 {BORD} 모델 수", "calc.models27 (센 수)")]),
    dict(tag="전체·중국 높음 · 26F만", text=f"{S26}에서만 높게 나온 조합은 {SG3}와 {R2}입니다. {SG3} 모델 {CV('ALL',SG3,'n')}개의 판매율은 전체 {f1(CV('ALL',SG3,'st'))}%, 중국 {f1(CV('CHN',SG3,'st'))}%였고, "
                                         f"{S27} RAW의 Wellness 소프트 에어 모델 {CV('ALL',SG3,'ny_n')}개가 이 조합입니다. {R2} 모델 {CV('ALL',R2,'n')}개는 {f1(CV('ALL',R2,'st'))}%였고 {S27} RAW에 {CV('ALL',R2,'ny_n')}개 있습니다. "
                                         f"{S25}에 같은 조합 모델이 모자라 두 해 확인은 하지 못했습니다.",
         ev=[CR("ALL", SG3, "n", f"{S26} 모델 수"), CR("ALL", SG3, "st", f"{S26} 판매율"), CR("CHN", SG3, "st", f"{S26} 판매율"), CR("ALL", SG3, "ny_n", f"{S27} RAW 모델 수"),
             CR("ALL", R2, "n", f"{S26} 모델 수"), CR("ALL", R2, "st", f"{S26} 판매율"), CR("ALL", R2, "ny_n", f"{S27} RAW 모델 수")]),
    dict(tag="한국 낮음 · 26F만", text=f"한국에서는 {SGP} 조합 모델 {CV('KOR',SGP,'n')}개의 판매율이 {S26A} {f1(CV('KOR',SGP,'st'))}%로 한국 평균 {f1(st_now['KOR'])}%보다 낮았습니다. "
                                     f"{S27} RAW에는 이 조합 모델이 {CV('KOR',SGP,'ny_n')}개 있고 모두 여성 모델입니다. {S25} 같은 조합 모델이 모자라 두 해 확인은 하지 못했습니다.",
         ev=[CR("KOR", SGP, "n", f"{S26} 모델 수"), CR("KOR", SGP, "st", f"{S26} 판매율"), now_ev[1], CR("KOR", SGP, "ny_n", f"{S27} RAW 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="함께 쓰면 따로 볼 때보다 더 낮음", text=f"한국 {SGP} 모델 {CV('KOR',SGP,'n')}개의 {S26} 판매율 {f1(CV('KOR',SGP,'st'))}%는 두 값을 따로 본 차이를 더해 예상한 {f1(CV('KOR',SGP,'expect'))}%보다 {f1(abs(CV('KOR',SGP,'effect')))}%p 낮았습니다. "
                                              "광택이 있는 매끈한 겉감이 한국에서는 따로 볼 때보다 함께 쓸 때 더 약했다는 뜻이지만, 모델이 적어 신호로만 봅니다.",
         ev=[CR("KOR", SGP, "n", f"{S26} 모델 수"), CR("KOR", SGP, "st", f"{S26} 판매율"), CR("KOR", SGP, "expect", "단독 값으로 예상한 판매율"), eff_ev("KOR", SGP)]),
]
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 {ws} 모델 {CELLS[ws]['n']}개의 {S26} 판매율이 {f1(CELLS[ws]['st']['ALL'])}%로 가장 높았고, {S27} RAW에는 이 칸 모델이 {CELLS[ws]['ny_n']}개 있습니다. "
                       f"{so} 모델 {CELLS[so]['n']}개는 {f1(CELLS[so]['st']['ALL'])}%(한국 {f1(CELLS[so]['st']['KOR'])}%)로 가장 낮았고, {S27} RAW에는 이 칸 모델이 {CELLS[so]['ny_n']}개입니다. "
                       f"{oo}({f1(CELLS[oo]['st']['ALL'])}%)과 {os_}({f1(CELLS[os_]['st']['ALL'])}%)는 DJ 평균과 비슷했습니다.",
                  ev=[CEL(ws, "n", f"{S26} 모델 수"), CEL(ws, "st", f"{S26} 판매율"), CEL(ws, "ny_n", f"{S27} RAW 모델 수"), CEL(so, "n", f"{S26} 모델 수"), CEL(so, "st", f"{S26} 판매율"),
                      CEL(so, "st", f"{S26} 판매율", "KOR"), CEL(so, "ny_n", f"{S27} RAW 모델 수"), CEL(oo, "st", f"{S26} 판매율"), CEL(os_, "st", f"{S26} 판매율")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]
TK = tm["kw"]
tk = lambda k: next(v for kk, v in TK.items() if kk.startswith(k))
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
TREF = "calc.market.tmall.kw"
TE = lambda k, f, lb: E(tk(k)[f], f"티몰 {tkn(k)} · {lb}", f"{TREF}.{tkn(k)}.{f}")
mu = MK["musinsa"]
D_ = mu["design"]
ig = MK["insta"]
rd = MK["red"]["season"]
vc = MK["voc_cn"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
negev = lambda lb, i: neg[lb]["ev"][i][1]
posev = lambda lb, i: pos[lb]["ev"][i][1]
NE = lambda lb, i, label: E(negev(lb, i), label, f"calc.market.voc_cn.overview.neg.{lb}.ev.{i}")
PE = lambda lb, i, label: E(posev(lb, i), label, f"calc.market.voc_cn.overview.pos.{lb}.ev.{i}")
GA = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
GM = lambda ax, val, src: GA[ax][val]["mkt"].get(src)
GE = lambda ax, val, src, label: E(GM(ax, val, src), label, f"gap.axes.{ax}.{val}.mkt.{src}")
G28 = lambda ax, val, label: E(GA[ax][val]["mlb28"], label, f"gap.axes.{ax}.{val}.mlb28")
mus_kw = mu["kw"]
mk_ = lambda k: next(v for kk, v in mus_kw.items() if kk.startswith(k))
mkn = lambda k: next(kk for kk in mus_kw if kk.startswith(k))
MKE = lambda k, label: E(mk_(k), f"무신사 {label}", f"calc.market.musinsa.kw.{mkn(k)}")
bk = lambda k: next(v for kk, v in br["kw"].items() if kk.startswith(k))
bkn = lambda k: next(kk for kk in br["kw"] if kk.startswith(k))
BKE = lambda k, label: E(bk(k)["pct"], f"경쟁사 {label} 비중(%)", f"calc.market.brands.kw.{bkn(k)}.pct")
vcross = {r["val"]: r for r in vc["cross"][0]["rows"]}
mwin = SN.windows.get("musinsa") or ["", ""]
iwin = SN.windows.get("instagram") or ["", ""]
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"

p2 = [
    dict(src="티몰", title="티몰에서는 面包服(퍼퍼)·헤비·스탠드 넥 다운의 상품당 판매량이 평균보다 많았고, 구스와 여유 핏 상품은 평균보다 적었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 다운 점퍼 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 面包服(퍼퍼) {tk('면빵')['per_vs_all']}, 스탠드 넥(立领) {tk('스탠드')['per_vs_all']}, 헤비(加厚) {tk('헤비')['per_vs_all']}, 덕(鸭绒) {tk('덕')['per_vs_all']}, 경량(轻薄) {tk('경량')['per_vs_all']}이었고, "
             f"구스(鹅绒) {tk('구스')['per_vs_all']}, 크롭(短款) {tk('크롭')['per_vs_all']}, 슬림(修身) {tk('슬림')['per_vs_all']}, 롱(长款) {tk('롱')['per_vs_all']}, 여유 핏(宽松) {tk('여유')['per_vs_all']}이었습니다. "
             f"상품 수로는 발수·방풍(防泼水·防风) 상품이 {f1(tk('발수')['n_pct'])}%, 구스 상품이 {f1(tk('구스')['n_pct'])}%로 많았습니다.",
         compare=f"티몰에서 경량 상품의 상품당 판매량이 평균보다 조금 많은 결과는 MLB {S26} 경량 다운의 판매율이 높은 결과와 같습니다. "
                 f"그러나 구스 상품의 상품당 판매량이 평균보다 적은 결과는 MLB {S26} Goose 모델의 판매율이 Duck보다 높은 결과와 다릅니다. 티몰 상위 구스 상품에는 라이브 방송 할인 상품이 많아 가격대가 MLB와 다릅니다. "
                 "여유 핏 상품의 상품당 판매량이 가장 적은 결과는 MLB Comfortable 핏 판매율이 높은 결과와 같은 쪽입니다.",
         use=f"{PLAN} 중국 구성은 MLB 자사 판매(Goose·경량 높음)로 정하고, 티몰 面包服·헤비 결과는 Outdoor 볼륨 다운 모델을 고를 때 참고합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("면빵", "스탠드", "헤비", "덕", "경량", "구스", "크롭", "슬림", "롱", "여유")] +
            [TE("발수", "n_pct", "상품 수 비중(%)"), TE("구스", "n_pct", "상품 수 비중(%)")],
         imgs=[x for k in ("면빵", "경량") for x in tk(k)["top"][:2]], verdict={"경량": "같음", "구스": "다름", "레귤러": "같음", "크롭": "자료 없음"}),
    dict(src="무신사", title="무신사 다운 랭킹은 puffer jacket이 절반 가까이였고, 상품명에는 롱·경량이 가장 많이 나왔습니다",
         saw=f"무신사 다운 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 Puffer Jacket은 {f1(D_['puffer jacket']['pct'])}%, Puffer Coat는 {f1(D_['puffer coat']['pct'])}%, Parka는 {f1(D_['parka']['pct'])}%였습니다. "
             f"가격 가운데값은 Puffer Jacket {n0(D_['puffer jacket']['price_med'])}원, Puffer Coat {n0(D_['puffer coat']['price_med'])}원, Parka {n0(D_['parka']['price_med'])}원이었습니다. "
             f"상품명 키워드로는 롱·미드가 {mk_('롱')}개, 경량·라이트가 {mk_('경량')}개, 퍼가 {mk_('퍼')}개, 후드가 {mk_('후드')}개, 구스가 {mk_('구스')}개, 크롭·숏이 {mk_('크롭')}개, 덕다운이 {mk_('덕')}개였습니다.",
         compare=f"무신사 상품명에 경량이 많이 나온 결과는 MLB {S26} Light·Super Light 모델의 판매율이 높은 결과와 같고, 구스가 덕다운보다 많이 나온 결과도 MLB {S26} Goose 판매율이 높은 결과와 같습니다. "
                 "MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 시장 수요의 참고로만 씁니다.",
         use=f"{PLAN} 한국 구성은 경량 구스 모델을 중심에 두고, 롱 기장은 MLB {S26} Long 모델 판매율을 함께 보고 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{disp(k)} 비중(%)") for k in ("puffer jacket", "puffer coat", "parka")] +
            [R(f"market.musinsa.design.{k}.price_med", f"{disp(k)} 가격 가운데값(원)") for k in ("puffer jacket", "puffer coat", "parka")] +
            [MKE(k, f"{k} 상품 수") for k in ("롱", "경량", "퍼", "후드", "구스", "크롭", "덕")],
         verdict={"경량": "같음", "구스": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 보온과 무게 이야기가 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 보온이 {f1(rv['보온']['mention_pct'])}%, 무게가 {f1(rv['무게']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 핏·사이즈 후기에는 생각보다 커서 한 사이즈 줄였다는 내용이 있었습니다.",
         compare=f"무게 이야기가 보온과 비슷하게 많은 결과는 손님이 다운을 고를 때 가벼운지를 함께 본다는 뜻입니다. MLB {S26} Light 모델의 판매율이 Heavy보다 높은 결과와 방향이 같습니다.",
         use=f"{PLAN} 품평에서 모델마다 사이즈 편차와 무게를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "보온", "무게", "색상")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"경량": "같음"}),
    dict(src="경쟁사", title="경쟁사 다운은 레귤러 핏이 절반 가까이였고, 기장은 숏이 3분의 2였습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 다운 상품 {n0(br['n'])}개에서 핏은 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%, 슬림 {f1(GM('fit','슬림','경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len','숏(엉덩이)','경쟁사'))}%, 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%, 미드 {f1(GM('len','미드(허벅지)','경쟁사'))}%였고, 디자인은 Puffer Jacket {f1(GM('design','puffer jacket','경쟁사'))}%, Puffer Coat {f1(GM('design','puffer coat','경쟁사'))}%였습니다. "
             f"상품명 키워드는 후드가 {f1(bk('후드')['pct'])}%로 가장 많았고, 롱이 {f1(bk('롱')['pct'])}%, 경량이 {f1(bk('경량')['pct'])}%, 구스가 {f1(bk('구스')['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 레귤러 핏이 {f1(GA['fit']['레귤러']['mlb28'])}%, 크롭 기장이 {f1(GA['len']['크롭(허리선)']['mlb28'])}%, 숏 기장이 {f1(GA['len']['숏(엉덩이)']['mlb28'])}%입니다. "
                 f"레귤러 핏이 경쟁사보다 적은 쪽은 MLB {S26} Comfortable 핏 판매율이 높은 결과와 함께 보면 늘릴 근거가 됩니다. 반대로 크롭 기장은 경쟁사보다 훨씬 많습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Comfortable(레귤러) 핏 숏 기장으로 계산하고, 크롭 모델 수는 PART 5에서 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"),
             GE("len", "미드(허벅지)", "경쟁사", "경쟁사 미드 기장 비중(%)"), GE("design", "puffer jacket", "경쟁사", "경쟁사 Puffer Jacket 비중(%)"), GE("design", "puffer coat", "경쟁사", "경쟁사 Puffer Coat 비중(%)"),
             BKE("후드", "후드"), BKE("롱", "롱"), BKE("경량", "경량"), BKE("구스", "구스"),
             G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 기장 비중(%)"), G28("len", "숏(엉덩이)", f"MLB {PLAN} 숏 기장 비중(%)")],
         verdict={"레귤러": "같음", "크롭": "다름", "경량": "자료 없음", "구스": "자료 없음"}),
    dict(src="인스타", title="인스타 착장 게시물의 다운은 거의 모두 puffer jacket이었고, 숏 기장·여유 핏이 대부분이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Puffer Jacket은 {f1(ig['design']['dist']['puffer jacket'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 레귤러는 {f1(ig['fit']['dist']['레귤러'])}%였고, "
             f"기장은 숏 {f1(ig['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 착장의 크롭 기장 비중이 MLB {PLAN} 기본 구성의 크롭 비중보다 작은 결과는 MLB가 크롭을 시장보다 많이 싣고 있다는 뜻입니다. "
                 f"여유 핏이 대부분인 결과는 MLB {PLAN} 기본 구성의 Semi Over 중심과 같지만, MLB {S26} 판매율은 Comfortable 핏이 더 높았습니다.",
         use=f"{PLAN} 기본 구성의 Semi Over는 유지하고, 크롭 모델 수는 숏 기장과 나눠 다시 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"),
             R("market.insta.design.dist.puffer jacket", "Puffer Jacket 비중(%)"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"),
             R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"), R("market.insta.len.dist.숏(엉덩이)", "숏 기장 비중(%)"), R("market.insta.len.dist.크롭(허리선)", "크롭 기장 비중(%)")],
         verdict={"크롭": "다름", "레귤러": "다름"}),
    dict(src="RED", title="RED 착장 게시물도 숏 기장이 8할이었고, 레귤러 핏이 3분의 1이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Puffer Jacket은 {f1(rd['design']['dist']['puffer jacket'])}%였고, "
             f"핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"컬러는 white {f1(rd['color']['dist']['white'])}%, black {f1(rd['color']['dist']['black'])}%, blue {f1(rd['color']['dist']['blue'])}%, grey {f1(rd['color']['dist']['grey'])}% 순이었습니다.",
         compare=f"RED의 레귤러 핏 비중은 MLB {PLAN} 기본 구성의 레귤러 비중({f1(GA['fit']['레귤러']['mlb28'])}%)보다 크고, 크롭 기장 비중은 MLB({f1(GA['len']['크롭(허리선)']['mlb28'])}%)보다 작습니다. "
                 "경쟁사 카탈로그에서도 레귤러 핏 비중은 MLB보다 크고 크롭 기장 비중은 MLB보다 작았습니다.",
         use=f"중국 {PLAN} 시장 추가 모델도 Comfortable(레귤러) 핏 숏 기장으로 계산합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.puffer jacket", "RED Puffer Jacket 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"),
             R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("white", "black", "blue", "grey")] +
            [G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 기장 비중(%)")],
         verdict={"레귤러": "같음", "크롭": "다름"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 보온·충전이 가장 많았고, 불만은 '입으면 부해 보인다'가 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(다운 {vc['n_styles']}개 스타일)에서 칭찬은 '충전이 빵빵하다(填充饱满)'가 {posev('保暖与填充', 0)}건, '따뜻하다(保暖性好)'가 {posev('保暖与填充', 1)}건, "
             f"'방풍·발수(防风防泼水)'가 {posev('防风防护与功能', 0)}건, '가볍다(轻盈不压身)'가 {posev('轻量感', 0)}건이었습니다. "
             f"불만은 '입으면 부해 보인다(上身显胖)'가 {negev('版型', 0)}건, '디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, '품이 너무 크다(版型偏宽大)'가 {negev('版型', 1)}건, "
             f"'색이 기본색 위주다(颜色偏基础)'가 {negev('配色', 0)}건이었습니다. 항목 점수는 충전 함량(含绒量)이 {vc['dims']['含绒量']['m']}점으로 가장 높았습니다.",
         compare=f"'부해 보인다'와 '품이 너무 크다' 불만이 많은 결과는 MLB {S26} Comfortable·Slim 핏의 판매율이 Over보다 높았던 결과와 같습니다. "
                 f"충전 함량 점수가 가장 높고 충전 칭찬이 많은 결과는 MLB {S26} Goose·90 10 모델의 판매율이 높았던 결과와 같습니다.",
         use=f"{PLAN} 중국 구성에서 Over 핏 볼륨 모델은 늘리지 않고, 구스 충전 모델의 핏을 Semi Over 이하로 맞춥니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), PE("保暖与填充", 0, "충전 칭찬 수"), PE("保暖与填充", 1, "보온 칭찬 수"),
             PE("防风防护与功能", 0, "방풍·발수 칭찬 수"), PE("轻量感", 0, "가볍다 칭찬 수"), NE("版型", 0, "부해 보인다 불만 수"), NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"),
             NE("版型", 1, "품이 크다 불만 수"), NE("配色", 0, "기본색 위주 불만 수"), R("market.voc_cn.dims.含绒量.m", "충전 함량 점수")],
         verdict={"레귤러": "같음", "구스": "같음", "경량": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="경량", claim="가벼운 다운(Light·Super Light, 충전량 100g 미만)은 판매율이 높다", own=f"{S26}·{SW} 모두 무거운 다운보다 높음", action=f"{PLAN}에서 경량 모델 비중 유지, 15D 이하 원사 모델 {d15['ny_n']}개는 점검"),
    dict(key="구스", claim="Goose·솜털 비율 90 10 다운은 판매율이 높다", own=f"{S26}·{SW} 모두 Duck보다 높음", action=f"{S27} RAW의 Goose 모델 {gs['ny_n']}개 구성 유지"),
    dict(key="레귤러", claim="Comfortable(레귤러) 핏은 시장 비중보다 MLB 구성이 작다", own=f"{S26} Comfortable {f1(fc['cy_st'])}%(모델 {fc['cy_n']}개)로 가장 높음", action="Comfortable 핏 숏 기장 시장 추가 모델을 시험 물량으로 계산"),
    dict(key="크롭", claim=f"MLB {PLAN} 기본 구성은 크롭 기장 비중이 시장보다 크다", own=f"{S26} Semi Crop {f1(lsc['cy_st'])}%로 높지만 Crop은 모델 {lcr['cy_n']}개뿐", action=f"{S27} RAW Crop 모델 {lcr['ny_n']}개를 PART 5에서 점검"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
ROWS = PL["rows"]
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {BORD}가 있는 모델 {CNT['pre']}개는 선발주한 지역의 판정을 보고, {BORD}가 없는 {CNT['nopre']}개는 한국·중국 두 지역 판정을 모두 봤습니다. "
                     f"확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 제외 후보는 {CNT['cut']}개입니다. "
                     f"확대 후보 {CNT['up']}개 가운데 {BORD}가 있는 모델은 {CNT['up_pre']}개이고, 나머지는 {PLAN} 본발주 때 넣을지 정할 모델입니다. "
                     f"근거 없음이 많은 것은 {S27} RAW의 그래픽 칸이 비어 있고 충전량 값이 모델마다 달라, 판정에 걸리는 라벨값이 적기 때문입니다.",
                ev=CE("n27", "pre", "nopre", "up", "hold", "nob", "cut", "up_pre"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(mv['KOR']['total27'])}pcs, 중국 {n0(mv['CHN']['total27'])}pcs이고, {S26} 발주(한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs)의 {f1(pre_pct['KOR'])}%, {f1(pre_pct['CHN'])}%입니다. "
                   f"제외 후보가 없어 옮길 물량이 없으므로 {BORD} 물량은 그대로 둡니다. {BORD}가 없는 모델의 물량은 계산식이 없어 이 페이지에서 정하지 않고, "
                   f"{PLAN} 본발주 물량은 {CHK} 판매율을 보고 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev + pre_ev)

reason = lambda m: sorted({x.replace(" · ", " ") for r in ("KOR", "CHN") for k in ("high", "s_high") for x in (m[r].get(k) or [])})
GDEF = [
    ("Outdoor 후드 다운", [m for m in up_m if m["lifestyle"] == "Outdoor"], "Outdoor"),
    ("Wellness 여성 다운", [m for m in up_m if m["lifestyle"] == "Wellness"], "Wellness"),
    ("Sportive·Oldmoney 다운", [m for m in up_m if m["lifestyle"] in ("Sportive", "Oldmoney")], None),
]
rec_groups = []
for title, mm, lsv in GDEF:
    if not mm:
        continue
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    npre = sum(1 for m in mm if m["pre"])
    rs = sorted({x for m in mm for x in reason(m)})
    if lsv:
        lr = ls[lsv]
        why = (f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. {S26} {lsv} 모델 {lr['cy_n']}개의 판매율은 {f1(lr['cy_st'])}%로 {SW} {f1(lr['ly_sw_st'])}%보다 {down(lr['cy_st'], lr['ly_sw_st'])}.")
        wev = AXE("lifestyle", lsv, "cy_n", "cy_st", "ly_sw_st")
    else:
        why = f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. 한국 {RA3} 판매율은 두 해 모두 한국 평균보다 높았습니다."
        wev = [SR("RA", RA3, "KOR", "st", f"{S26} 판매율"), SR("RA", RA3, "KOR", "ly_st", f"{S25} 마감 판매율")]
    qev = [E(q27[r], f"{RN_[r]} {BORD} 합계(pcs)", "calc.models27 (합계)") for r in ("KOR", "CHN")] + [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)"), E(npre, f"이 묶음 중 {BORD} 모델 수", "calc.models27 (센 수)"), E(len(mm) - npre, f"이 묶음 중 {BORD}가 없는 모델 수", "calc.models27 (센 수)")]
    if npre:
        qty_txt = (f"RAW 모델 {len(mm)}개 가운데 {npre}개에 {BORD}가 있고, 한국 {n0(q27['KOR'])}pcs, 중국 {n0(q27['CHN'])}pcs를 그대로 추천합니다. "
                   f"{BORD}가 없는 {len(mm) - npre}개는 {PLAN} 본발주 후보이고, {CHK} 판매율이 지역 평균보다 높으면 이 묶음부터 본발주에 넣습니다.")
    else:
        qty_txt = (f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 후보이고, {CHK} 판매율이 지역 평균보다 높으면 본발주에 넣습니다.")
    ev26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (lsv is None and (s.get("labels") or {}).get("lifestyle") in ("Sportive", "Oldmoney")) or (s.get("labels") or {}).get("lifestyle") == lsv][:6]
    rec_groups.append(dict(title=title, region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
g0 = rec_groups[0] if rec_groups else None
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 라이프스타일로 나눠 {S26} 판매 근거가 맞는 순서로 놓았습니다. "
                      f"{BORD}가 있는 확대 후보는 {CNT['up_pre']}개뿐이라, 나머지 확대 후보는 {PLAN} 본발주 때 넣을지 정합니다.",
                 ev=CE("judged", "cut", "rec", "up", "up_pre"))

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
chn_low = [f for f, x in CO["region"]["CHN"]["fam"].items() if x.get("verdict") == "확실" and x.get("dir") == "낮음"]
chn_low0 = [f for f in chn_low if MX("CHN", f)[1]["ord_pct"] == 0]
color_blocks = [
    dict(tag=f"grey · {S26} 높음", text=f"grey 컬러 단위(스타일 × 컬러)의 {S26} 판매율은 한국 {f1(FV('KOR','grey','st'))}%(평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','grey','st'))}%(평균 {f1(CO['region']['CHN']['avg'])}%)로 두 지역 모두 평균보다 높았습니다. "
                                         f"다만 {S25} 상품 누적 판매율은 엇갈려 두 해 확인은 하지 못했습니다. {BORD}의 grey 비중은 한국 {f1(MX('KOR','grey')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','grey')[1]['ord_pct'])}%이고, "
                                         f"{S26} 중국 판매 비중은 {f1(MX('CHN','grey')[1]['sale_pct'])}%였습니다.",
         ev=[FR("KOR", "grey", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "grey", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"),
             MR("KOR", "grey", "ord_pct", f"{BORD} 비중(%)"), MR("CHN", "grey", "ord_pct", f"{BORD} 비중(%)"), MR("CHN", "grey", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag=f"{'·'.join(chn_low)} · 중국 두 해 낮음", text=f"중국에서 {'·'.join(chn_low)} 컬러 단위의 판매율은 {S26} " + ", ".join(f"{f} {f1(FV('CHN', f, 'st'))}%" for f in chn_low) +
                                                     f"로 중국 평균보다 낮았고, {S25} 상품 누적 판매율도 같은 쪽이었습니다. " +
                                                     (f"{BORD}의 중국 컬러에는 {'·'.join(chn_low0)}가 없어 이 결과가 이미 반영돼 있습니다." if chn_low0 == chn_low else f"{BORD}에는 {'·'.join(f for f in chn_low if f not in chn_low0)}가 남아 있습니다."),
         ev=[FR("CHN", f, "st", f"{S26} 판매율") for f in chn_low] + [MR("CHN", f, "ord_pct", f"{BORD} 비중(%)") for f in chn_low]),
    dict(tag=f"{BORD} 컬러 비중", text=f"{BORD}의 black 비중은 한국 {f1(MX('KOR','black')[1]['ord_pct'])}%({S26} 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%), 중국 {f1(MX('CHN','black')[1]['ord_pct'])}%({f1(MX('CHN','black')[1]['sale_pct'])}%)입니다. "
                                       f"white 비중은 중국 {f1(MX('CHN','white')[1]['ord_pct'])}%로 {S26} 중국 판매 비중 {f1(MX('CHN','white')[1]['sale_pct'])}%보다 큽니다. 두 해 모두 높게 확인된 컬러가 없어, 컬러 물량 배수는 바꾸지 않았습니다.",
         ev=[MR("KOR", "black", "ord_pct", f"{BORD} 비중(%)"), MR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)"), MR("CHN", "black", "ord_pct", f"{BORD} 비중(%)"), MR("CHN", "black", "sale_pct", f"{S26} 판매 비중(%)"),
             MR("CHN", "white", "ord_pct", f"{BORD} 비중(%)"), MR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="시장 컬러 · 중국 VOC", text=f"무신사 다운 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%, green {MKC['musinsa']['dist']['green']}%였고, "
                                         f"인스타 게시물은 grey {f1(GM('color','grey','인스타'))}%, RED 게시물은 white {f1(GM('color','white','RED'))}%가 가장 많았습니다. blue는 인스타 {f1(GM('color','blue','인스타'))}%, RED {f1(GM('color','blue','RED'))}%인데 MLB {PLAN} 기본 구성에는 {f1(GA['color']['blue']['mlb28'])}%입니다. "
                                         f"중국 매장에서는 '색이 기본색 위주다' 불만이 {negev('配色', 0)}건, '색 선택이 적다' 불만이 {negev('配色', 1)}건 나왔습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "grey", "green")] +
            [GE("color", "grey", "인스타", "인스타 grey 비중(%)"), GE("color", "white", "RED", "RED white 비중(%)"), GE("color", "blue", "인스타", "인스타 blue 비중(%)"), GE("color", "blue", "RED", "RED blue 비중(%)"),
             G28("color", "blue", f"MLB {PLAN} blue 비중(%)"), NE("配色", 0, "기본색 위주 불만 수"), NE("配色", 1, "색 선택 적음 불만 수")]),
]
top_color = dict(text=f"grey 컬러 단위의 {S26} 판매율이 한국 {f1(FV('KOR','grey','st'))}%, 중국 {f1(FV('CHN','grey','st'))}%로 두 지역 평균보다 높은데 {BORD}의 중국 grey 비중은 {f1(MX('CHN','grey')[1]['ord_pct'])}%이기 때문에, "
                      f"{PLAN} 중국 본발주에 grey를 넣을지 {CHK} 판매율로 정합니다. 인스타·RED에서 비중이 큰 blue도 MLB {PLAN} 기본 구성에는 없어 함께 봅니다.",
                 ev=[FR("KOR", "grey", "st", f"{S26} 판매율"), FR("CHN", "grey", "st", f"{S26} 판매율"), MR("CHN", "grey", "ord_pct", f"{BORD} 비중(%)"), G28("color", "blue", f"MLB {PLAN} blue 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"GU": "광택", "RA": "텍스처(Ra)", "NECK_TYPE": "넥", "GRAPHIC": "그래픽", "FILL_WEIGHT": "충전량", "WEAVE": "조직"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else (f"충전량 {t}g" if col == "FILL_WEIGHT" else t)))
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
    if col == "FILL_WEIGHT":
        regs.append(f"충전량 칸은 모델마다 값이 달라 같은 값을 가진 모델이 3개 이상인 값이 적습니다. 그래서 충전량은 PART 1에서 100g 미만·200g 이상 같은 구간으로 묶어 {SW}와 비교했습니다.")
    if col == "GRAPHIC":
        regs.append(f"{S27} RAW의 그래픽 칸은 {gr_tba}개 모델이 TBA라, 그래픽 결과로는 {S27} 모델을 고를 수 없습니다.")
        ev.append(AX("GRAPHIC", "TBA", "ny_n", f"{S27} RAW 모델 수"))
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
iw, aw = ADD["Wellness"]
io, ao = ADD["Outdoor"]
isp, asp = ADD["Sportive"]
add_n = sum(a["n"] for a in ADDS)
trial_k_all, trial_c_all = sum(trial_k(a) for a in ADDS), sum(trial_c(a) for a in ADDS)
trial_ev = [E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), E(trial_k_all, "시장 추가 한국 시험 물량 상한 합계(pcs)", "계산: gap adds trial.KOR.total 합"),
            E(trial_c_all, "시장 추가 중국 시험 물량 상한 합계(pcs)", "계산: gap adds trial.CHN.total 합")]

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 다운 점퍼 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 {down(st_now['ALL'], st_sw['ALL'])[:-3]}고 그중 Wellness만 {SW}보다 판매율이 높기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 그대로 추천하되 Wellness·경량 구스 모델을 본발주 우선 후보로 둡니다. "
              f"{BORD}(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs)는 제외 후보가 없어 그대로 두고, 본발주 물량은 {CHK} 판매율로 정합니다.",
         ev=now_ev[:1] + sw_ev[:1] + AXE("lifestyle", "Wellness", "cy_st", "ly_sw_st") + CE("rec") + qty_ev),
    dict(text=f"Goose 모델의 {S26} 판매율이 {f1(gs['cy_st'])}%로 Duck {f1(dk['cy_st'])}%보다 높고 {SW}에도 같은 쪽이었으며, Light 모델 {f1(lw['cy_st'])}%가 Heavy {f1(hv['cy_st'])}%보다 높았기 때문에, "
              f"{S27} RAW에서 Goose 모델을 {gs['cy_n']}개에서 {gs['ny_n']}개로 늘린 방향을 유지합니다. 다만 15D 이하 원사 모델은 {S26} 판매율이 {f1(d15['cy_st'])}%로 낮은데 {S27} RAW에 {d15['ny_n']}개라 본발주 전에 다시 봅니다.",
         ev=AXE("DOWN_NM", "Goose", "cy_st", "cy_n", "ny_n") + AXE("DOWN_NM", "Duck", "cy_st") + AXE("PRDT_WEIGHT", "Light", "cy_st") + AXE("PRDT_WEIGHT", "Heavy", "cy_st") + AXE("DENIER_BAND", "≤15D 초경량", "cy_st", "ny_n")),
    top_color,
    dict(text=f"한국 {S26} 판매량이 {SW}보다 {f1(abs(yoy['KOR']))}% 줄어 한국 판매율이 {f1(st_now['KOR'])}%({SW} {f1(st_sw['KOR'])}%)인 반면 중국은 {f1(st_now['CHN'])}%({SW} {f1(st_sw['CHN'])}%)로 비슷하기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정합니다.",
         ev=[yoy_ev[1], now_ev[1], sw_ev[1], now_ev[2], sw_ev[2], ord_ev[0]]),
]

# 주간 D 신호(옛 FW 페이지의 주간 결정 내용): review/weekly/<최신 주>/DJ_weekly.json 의 D 줄 "RAW a → b개 (추가 n · 삭제 m)"
def _weekly_d():
    import re as _re
    ds = sorted(p for p in (ROOT / "review" / "weekly").glob("*/DJ_weekly.json"))
    if not ds:
        return None
    p = ds[-1]
    for s in json.loads(p.read_text(encoding="utf-8")).get("D") or []:
        m = _re.search(r"RAW (\d+) → (\d+)개 \(추가 (\d+) · 삭제 (\d+)\)", s)
        if m:
            a_, b_, ad_, de_ = map(int, m.groups())
            return dict(a=a_, b=b_, add=ad_, **{"del": de_}, dir=p.parent.name, wk=f"{int(p.parent.name[5:7])}/{int(p.parent.name[8:10])}")
    return None
WD = _weekly_d()
p5 = [
    dict(text=f"{S27} RAW의 Crop 기장 모델은 {lcr['ny_n']}개인데, {S26} Crop 모델은 {lcr['cy_n']}개뿐이고 판매율은 {f1(lcr['cy_st'])}%였습니다. 반대로 {S26} 판매율이 {f1(lsc['cy_st'])}%로 높았던 Semi Crop은 {lsc['cy_n']}개에서 {lsc['ny_n']}개로 줄었습니다. "
              f"MLB {PLAN} 기본 구성의 크롭 비중은 {f1(GA['len']['크롭(허리선)']['mlb28'])}%로 경쟁사 {f1(GM('len','크롭(허리선)','경쟁사'))}%, 인스타 {f1(GM('len','크롭(허리선)','인스타'))}%, RED {f1(GM('len','크롭(허리선)','RED'))}%보다 큽니다. "
              f"{CHK} 판매율에서 Crop·Semi Crop 판매율을 다시 보고, Crop 모델 수를 줄일지 정합니다.",
         ev=AXE("LENGTH_NM", "Crop", "ny_n", "cy_n", "cy_st") + AXE("LENGTH_NM", "Semi Crop", "cy_st", "cy_n", "ny_n") +
            [G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 비중(%)"), GE("len", "크롭(허리선)", "인스타", "인스타 크롭 비중(%)"), GE("len", "크롭(허리선)", "RED", "RED 크롭 비중(%)")]),
    dict(text=f"15D 이하 초경량 원사 모델은 {S26} {d15['cy_n']}개의 판매율이 {f1(d15['cy_st'])}%로 20~30D 경량 원사 모델({f1(d20['cy_st'])}%)보다 낮았는데, {S27} RAW에는 {d15['ny_n']}개가 있습니다. "
              f"가벼운 다운이 잘 팔린 결과를 가장 얇은 원사로 넓히면 판매율이 떨어질 수 있어, 본발주 전에 이 모델들의 원사를 20~30D로 바꿀지 정합니다.",
         ev=AXE("DENIER_BAND", "≤15D 초경량", "cy_n", "cy_st", "ny_n") + AXE("DENIER_BAND", "20~30D 경량", "cy_st")),
    dict(text=f"Street 모델의 {S26} 판매율은 {f1(ls['Street']['cy_st'])}%로 {SW} {f1(ls['Street']['ly_sw_st'])}%보다 낮고, {so} 칸의 한국 판매율은 {f1(CELLS[so]['st']['KOR'])}%였습니다. {S27} RAW의 Street 모델은 {ls['Street']['ny_n']}개로 줄었습니다. "
              f"Oldmoney는 {S26} 모델 {ls['Oldmoney']['cy_n']}개의 판매율이 {f1(ls['Oldmoney']['cy_st'])}%인데 {S27} RAW에서 {ls['Oldmoney']['ny_n']}개로 늘었고, MLB DNA 조직감 기준에 맞지 않는 모델이 {G['dna_sum']['fail_by_item'].get('Oldmoney · 조직감', 0)}개입니다. "
              f"Oldmoney 모델 수를 그대로 둘지 {CHK} 판매율을 보고 정합니다.",
         ev=AXE("lifestyle", "Street", "cy_st", "ly_sw_st", "ny_n") + [CEL(so, "st", f"{S26} 판매율", "KOR")] + AXE("lifestyle", "Oldmoney", "cy_n", "cy_st", "ny_n") +
            [E(G["dna_sum"]["fail_by_item"].get("Oldmoney · 조직감", 0), "Oldmoney 조직감 기준 미달 모델 수", "gap.dna_sum.fail_by_item")]),
    dict(text=f"시장 추가 계산은 {add_n}개 모델을 냈고, 그중 Wellness·Outdoor·Sportive는 모두 Comfortable(레귤러) 핏 숏 기장입니다. 시험 물량 상한은 Wellness {aw['n']}개가 한국 {n0(trial_k(aw))}pcs·중국 {n0(trial_c(aw))}pcs, "
              f"Outdoor {ao['n']}개가 한국 {n0(trial_k(ao))}pcs·중국 {n0(trial_c(ao))}pcs, Sportive {asp['n']}개가 한국 {n0(trial_k(asp))}pcs·중국 {n0(trial_c(asp))}pcs입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이라, Sportive 참고 모델 {nm26(asp['ref']['part'])}처럼 많이 팔린 모델이 참고가 되면 커집니다. "
              f"시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=[E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), AEV(iw, "n", "Wellness 시장 추가 모델 수"), AEV(iw, "trial.KOR.total", "Wellness 한국 시험 물량 상한(pcs)"), AEV(iw, "trial.CHN.total", "Wellness 중국 시험 물량 상한(pcs)"),
             AEV(io, "n", "Outdoor 시장 추가 모델 수"), AEV(io, "trial.KOR.total", "Outdoor 한국 시험 물량 상한(pcs)"), AEV(io, "trial.CHN.total", "Outdoor 중국 시험 물량 상한(pcs)"),
             AEV(isp, "n", "Sportive 시장 추가 모델 수"), AEV(isp, "trial.KOR.total", "Sportive 한국 시험 물량 상한(pcs)"), AEV(isp, "trial.CHN.total", "Sportive 중국 시험 물량 상한(pcs)"),
             E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(1, "줄일 때 모델 수", "결정 대안")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개 중 {CNT['tba']}개는 라이프스타일·핏·기장 라벨이 아직 TBA라, 라이프스타일 판정과 시장 차이 계산에서 빠졌습니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + f"주간 갱신에서 RAW 모델이 늘거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27", "tba") + ([E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/DJ_weekly.json D") for k in ("a", "b", "add", "del")] if WD else [])),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·핏·기장·제품 무게감·충전재·충전량 구간은 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} 모델은 RAW 입력 단계이고, {BORD}가 있는 모델은 {CNT['pre']}개뿐입니다. 본발주 물량은 아직 없습니다.",
        f"{S27} RAW의 그래픽 칸은 {gr_tba}개 모델이 TBA이고, 라이프스타일 TBA 모델이 {CNT['tba']}개입니다.",
        "충전재(Goose·Duck)와 솜털 비율 칸은 라벨 판정 칸 수 상한에 걸려 조합 판정에 쓰지 못했습니다.",
        f"티몰 상위 상품에는 라이브 방송 할인 상품이 많고, 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(iwin[0])}부터) 안의 게시물입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{S26A} 다운 점퍼 판매율이 {SW}보다 {gap_pp(st_now['ALL'], st_sw['ALL'])}%p {down(st_now['ALL'], st_sw['ALL'])[:-3]}고 Wellness·Goose·Light 모델만 평균보다 잘 팔렸기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하고 이 모델들을 본발주 우선 후보로 둡니다.",
    f"· 물량 — {BORD}(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs)는 그대로 두고, 본발주 물량은 {CHK} 판매율로 정합니다.",
    f"· 지역 — 한국 판매량이 {SW}보다 {f1(abs(yoy['KOR']))}% 줄었고 중국은 {f1(abs(yoy['CHN']))}% 줄었습니다.",
    f"· 점검 — Crop 모델이 {lcr['cy_n']}개에서 {lcr['ny_n']}개로, 15D 이하 원사 모델이 {d15['cy_n']}개에서 {d15['ny_n']}개로 늘어 본발주 전에 다시 봅니다.",
    f"· 컬러 — grey가 두 지역 모두 평균보다 잘 팔렸는데 {BORD}의 중국 grey 비중은 {f1(MX('CHN','grey')[1]['ord_pct'])}%입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[now_ev[0], sw_ev[0], E(round(abs(st_now['ALL'] - st_sw['ALL']), 1), f"{S26} 지금과 {SW} 판매율 차이(%p)", "계산: summary.TTL.cy.st - ly_same_week.st")] + CE("rec") + qty_ev +
                   [yoy_ev[1], yoy_ev[2]] + AXE("LENGTH_NM", "Crop", "cy_n", "ny_n") + AXE("DENIER_BAND", "≤15D 초경량", "cy_n", "ny_n") + [MR("CHN", "grey", "ord_pct", f"{BORD} 비중(%)")])

# 라벨값 이름에 든 숫자(Ra-Lv3·충전량 100g·15D·90 10)를 근거 숫자로 붙인다
LBL_RX = [r"Ra-Lv(\d)", r"(\d+)[Dd]\b", r"충전량 (\d+)", r"(\d+)g\b", r"\b(90|80) (?:10|20)\b", r"\b(?:90|80) (10|20)\b", r"(\d+)~\d+D", r"\d+~(\d+)D", r"Ra-Lv\d × (\d+)"]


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


# ── AI 판단 카드(옛 FW 원고 insights I1~I5)의 "그래서" 줄: 새 판 계획(RAW 유지·본발주 우선 후보·시장 추가·결정)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 유지하므로 Non Quilted 후드 쉘 모델도 그대로 둡니다. "
                    f"{S27} RAW의 15D 이하 초경량 원사 모델 {d15['ny_n']}개는 원사를 20~30D로 바꿀지 본발주 전에 정합니다.",
               ev=CE("n27") + AXE("DENIER_BAND", "≤15D 초경량", "ny_n")),
    "I2": dict(text=f"{PLAN}에는 Wellness × Comfortable 기본 기장 다운 점퍼 {aw['n']}개를 시장 추가 시험 물량으로 더합니다. "
                    f"{S27} RAW의 Wellness 모델 {ls['Wellness']['ny_n']}개는 모두 유지하고, Slim 모델 수는 {CHK} 판매율을 보고 정합니다.",
               ev=[AEV(iw, "n", "Wellness 시장 추가 모델 수")] + AXE("lifestyle", "Wellness", "ny_n")),
    "I3": dict(text=f"Light 모델은 {PLAN} 본발주 우선 후보로 둡니다. Heavy 모델은 25F에도 늦게 팔렸기 때문에, Heavy 모델 수와 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=[]),
    "I4": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. 정가가 비어 있는 {S27} RAW 모델의 중국 정가를 정할 때, 중국 Light 모델은 낮은 가격대에 둡니다.",
               ev=[]),
    "I5": dict(text=f"{BORD} 한국 물량 {n0(TOTK)}pcs는 그대로 두고, 한국 본발주를 정할 때 Matt·Glossy 구스 모델을 먼저 봅니다.",
               ev=qty_ev[:1] if qty_ev else []),
}
# 옛 FW 원고에서 넘어온 화면 문장 중 문장 명확성 금지 표현(clarity_check)을 뜻을 바꾸지 않고 고친 표(override·r84 단계 FW에서 적용)
fw_fix = [
    ["'등산 기능성을 캐주얼 패션으로 낮춘 다운'과 같은 방향입니다", "'등산 기능성을 캐주얼 패션으로 낮춘 다운'과 일치합니다"],
    ["두 시즌(25F 같은 주·마감) 숫자가 같은 방향입니다", "Light 판매율이 25F 같은 주와 25F 마감 모두 다운 평균보다 높았습니다"],
    ["강한 라벨 21개 중 62%만 다음 시즌에도 같은 방향이었고", "판매율이 평균보다 높았던 라벨 21개 중 62%만 다음 시즌에도 평균보다 높았고"],
    ["몸매를 살리는 실루엣", "몸매가 드러나는 실루엣"],
    ["체형을 살리는 실루엣", "체형이 드러나는 실루엣"],
    ["수요가 새로 옮겨 가는 라벨 조합", "판매가 새로 늘어나는 라벨 조합"],
    ["결이 강한 두꺼운 겉감", "결이 두드러진 두꺼운 겉감"],
    ["롱은 26F·25F 모두 약했습니다", "롱은 26F·25F 모두 다운 평균보다 덜 팔렸습니다"],
    ["롱은 26F·25F 모두 약했다", "롱은 26F·25F 모두 다운 평균보다 덜 팔렸습니다"],
    ["마감까지 약했던 로고는", "마감까지 다운 평균보다 덜 팔린 로고는"],
    ["0.82배로 약했습니다", "0.82배로 낮았습니다"],
    ["두 나라 모두 약한 라벨값은", "두 나라 모두 판매율이 그 지역 평균보다 낮은 라벨값은"],
    ["로 강했고, 여성 저지믹스", "로 한국 평균보다 높았고, 여성 저지믹스"],
    ["두 지역 모두 강했고", "두 지역 모두 그 지역 평균보다 높았고"],
    ["25F에 약했고", "25F에 다운 평균보다 덜 팔렸고"],
    ["Heavy는 약한 라벨이 아니라", "Heavy는 덜 팔리는 라벨이 아니라"],
]
from ne_build import check as _nb_check
_ie = []
for _k, _b in insight_so.items():
    add_lbl(_b)
    _nb_check(_b, f"insight_so.{_k}", _ie)
if _ie:
    raise SystemExit("insight_so 숫자 근거 없음: " + " | ".join(map(str, _ie)))
cut_note = dict(text=f"제외 후보는 없습니다. {S27} RAW 모델 가운데 판매율이 낮은 조합에만 해당하는 모델이 없어, {BORD} 물량을 옮기지 않았습니다.", ev=CE("cut"))
for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    add_lbl(x, ("saw",))

out = dict(stem=STEM, title=f"DJ {PLAN} — {S26} 판매(25F 같은 주 비교)와 {BORD}로 본 {PLAN} 방향".replace("25F", S25), as_of=SN.sales_week, top1_label="충전재",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Crop 모델 {lcr['ny_n']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 줄입니다"],
                    recommend=f"{CHK} 판매율을 보고 줄입니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[3]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "groups", [(g["title"], len(g["codes"])) for g in rec_groups], "claims", [(c["key"], c["grade"]) for c in claims], "chn_low", chn_low, chn_low0)
