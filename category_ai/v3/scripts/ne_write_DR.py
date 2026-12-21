"""12/21 새 판 DR_28S(데님 셔츠) 원고 — ne_write_SWT.py 와 같은 틀·출력 형식.
숫자는 review/new/DR_28S_calc.json · 팩(override packs/DR_28S.json) · research/ne/gap_DR_28S.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
DR 사정
  - 26S 모델 17개 · 25S 19개 · 27S 7개. 조합은 모두 26S만(25S 그래픽 칸이 비어 있음), 두 해 확인은 라벨값 하나(형태·후가공·텍스처)뿐이다.
  - 26S 기장 칸은 모두 미입력이라 크롭은 상품명(여성 크롭)으로만 본다. 26S 핏은 모두 Over, 27S Semi Over 4개는 26S에 없던 값.
  - 27S 후가공 Non-desizing 4개는 26S에 없던 값이다. 26S 'X'(두 해 낮음)와 같은 공정인지 확인 필요.
  - 티몰 DR 은 원피스라, 티몰은 WS(셔츠) 상위 상품 중 상품명 牛仔 33개만 쓴다(ne_calc DR 분기). 무신사 9개·인스타 3건·RED 1건 · 중국 매장 VOC 없음.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_DR.py  →  analysis/new/DR_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DR_28S", "DR"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
LYL = PK["internal"]["styles"]["ly_all"]
CY = {s["part_cd"]: s for s in CYL}
LY = {s["part_cd"]: s for s in LYL}
NY = {s["part_cd"]: s for s in PK["internal"]["styles"]["ny_all"]}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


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


def SN(col, val):
    return R(f"own.singles.{col}.{val}.ny_n", f"{O['singles'][col][val]['name']} · 27S 발주 모델 수")


f1 = lambda x: f"{x:.1f}"
LNE = lambda *names: [E(float(n) if "." in n else int(n), f"라벨값 이름 속 숫자({nm_})", "calc.own (라벨값 이름)") for nm_ in names for n in sorted(set(re.findall(r"\d+(?:\.\d+)?", nm_)))]
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
nm25 = lambda code: f"{(LY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
lab = lambda x, k: (x.get("labels") or {}).get(k)

# ── 팩 축 ────────────────────────────────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# 스타일 한 개 값(팩 스타일 표)
def S26(code, field, label):
    return E(CY[code][field], f"{code} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")


def S25(code, field, label):
    return E(LY[code][field], f"{code} · {label}", f"pack.internal.styles.ly_all.{code}.{field}")


def KST(code):   # 26S 한국 판매율(%)
    g = (CY[code].get("reg") or {}).get("KOR") or {}
    return round(g["sale"] * 100 / g["stor"], 1)


A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "DR 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "DR 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
SUM = PK["internal"]["summary"]
SUMR = lambda reg, per, f, label: E(SUM[reg][per][f], label, f"pack.internal.summary.{reg}.{per}.{f}")
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m = ms("확대 후보"), ms("유지(판단 보류)")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
q = lambda ms_, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms_))
QE = lambda ms_, r, label: E(q(ms_, r), label, "calc.models27 (27S 발주 합계)")
NYE = lambda v, label: E(v, label, "pack.internal.styles.ny_all (센 수)")

SS, LS_, WOM = "Short Sleeve", "Long Sleeve", "WOMEN'S"
ss27 = [m for m in M if m["labels"].get("TYPE") == SS]
ls27 = [m for m in M if m["labels"].get("TYPE") == LS_]
mega27 = [m for m in M if m["labels"].get("GRAPHIC") == "Megagram"]
nond27 = [m for m in M if m["labels"].get("FINISHING") == "Non-desizing"]
semi27 = [m for m in M if m["fit"] == "Semi Over"]
wom27 = [m for m in M if m["code"].startswith("3F")]
crop27 = [m for m in M if lab(NY[m["code"]], "LENGTH_NM") == "Crop"]
up_nond = [m for m in up_m if m in nond27]
hold_chn_only = [m for m in hold_m if m["ord_kor"] == 0]
kor27 = [m for m in M if m["ord_kor"] > 0]
kor_ss = [m for m in kor27 if m in ss27]
wom26 = [c for c in CY if c.startswith("3F")]
crop_w26 = sorted(wom26, key=lambda c: -CY[c]["st"])

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": 0, "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "ss27": len(ss27), "ls27": len(ls27), "mega27": len(mega27), "nond27": len(nond27), "semi27": len(semi27), "wom27": len(wom27), "crop27": len(crop27),
       "up_nond": len(up_nond), "hold_chn_only": len(hold_chn_only), "kor27": len(kor27), "kor_ss": len(kor_ss), "up_ss": sum(1 for m in up_m if m in ss27)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수",
      "ss27": "27S Short Sleeve 모델 수", "ls27": "27S Long Sleeve 모델 수", "mega27": "27S Megagram 모델 수", "nond27": "27S Non-desizing 후가공 모델 수",
      "semi27": "27S Semi Over 핏 모델 수", "wom27": "27S 여성 모델 수", "crop27": "27S Crop 기장 모델 수", "up_nond": "확대 후보 중 Non-desizing 모델 수",
      "hold_chn_only": "유지(판단 보류) 중 중국에만 발주한 모델 수", "kor27": "27S 한국 발주 모델 수", "kor_ss": "27S 한국 발주 모델 중 Short Sleeve 모델 수",
      "up_ss": "확대 후보 중 Short Sleeve 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]

kor_ss_q = q(kor_ss, "KOR")
kor_ss_pct = round(kor_ss_q * 100 / mv["KOR"]["total27"], 1)
stor_drop = (SUM["TTL"]["cy"]["stor"] / SUM["TTL"]["ly_close"]["stor"] - 1) * 100
chn_cut = (mv["CHN"]["total27"] / SUM["CHN"]["cy"]["stor"] - 1) * 100
kor_cut = (mv["KOR"]["total27"] / SUM["KOR"]["cy"]["stor"] - 1) * 100

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 데님 셔츠(DR) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%로, 25S 마감 판매율(전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%)보다 모두 낮았습니다. "
                     f"26S 입고는 {n0(SUM['TTL']['cy']['stor'])}pcs로 25S {n0(SUM['TTL']['ly_close']['stor'])}pcs보다 {f1(-stor_drop)}% 적었고, 모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개입니다. "
                     f"모델이 적어 라벨값 하나에 모델이 서너 개뿐이므로, 두 해 모두 확인되지 않은 값은 '신호'로 적었습니다. 라벨 판정에는 형태, 조직, 원사 굵기, 후가공, 원단 중량, 그래픽 종류, 제품 무게감, 텍스처(Ra) {len(O['cols'])}개 컬럼을 썼습니다.",
                ev=avg_ev + [R("own.n26", "26S DR 모델 수"), R("own.n25", "25S DR 모델 수"), R("own.n27", "27S DR 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols"),
                             SUMR("TTL", "cy", "stor", "26S 입고(pcs)"), SUMR("TTL", "ly_close", "stor", "25S 입고(pcs)"), E(round(-stor_drop, 1), "26S 입고가 25S보다 적은 비율(%)", "계산: 26S 입고 ÷ 25S 입고 − 1")])
p1_method = dict(text="라벨값 하나씩 먼저 보고, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 안의 사양을 봤습니다. 라벨값 하나는 해당 26S 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. DR은 25S 그래픽 칸이 모두 비어 있어 그래픽이 들어간 조합은 모두 '26S만'입니다. "
                      "26S 기장 칸도 모두 비어 있어, 크롭 기장은 상품명에 '크롭'이 들어간 여성 모델로만 봤습니다.",
                 ev=[], nocheck=True)

ly_ss = AXV("TYPE", SS, "ly_n")
singles = [
    dict(tag="형태 · 두 해 높음", text=f"Short Sleeve 모델 {SV('TYPE',SS,'ALL','n')}개의 26S 판매율은 {f1(SV('TYPE',SS,'ALL','st'))}%로 Long Sleeve 모델 {SV('TYPE',LS_,'ALL','n')}개의 {f1(SV('TYPE',LS_,'ALL','st'))}%보다 높았고, "
                                   f"25S 마감 판매율도 Short Sleeve {f1(SV('TYPE',SS,'ALL','ly_st'))}%, Long Sleeve {f1(SV('TYPE',LS_,'ALL','ly_st'))}%로 같은 순서였습니다. "
                                   f"한국에서는 차이가 더 컸습니다. 한국 26S 판매율은 Short Sleeve {f1(SV('TYPE',SS,'KOR','st'))}%, Long Sleeve {f1(SV('TYPE',LS_,'KOR','st'))}%였고, 25S 마감도 {f1(SV('TYPE',SS,'KOR','ly_st'))}% 대 {f1(SV('TYPE',LS_,'KOR','ly_st'))}%였습니다. "
                                   f"그런데 27S 발주 모델 {CNT['n27']}개 중 Short Sleeve 모델은 {CNT['ss27']}개입니다.",
         ev=[SR("TYPE", SS, "ALL", "n", "26S 모델 수"), SR("TYPE", SS, "ALL", "st", "26S 판매율"), SR("TYPE", LS_, "ALL", "n", "26S 모델 수"), SR("TYPE", LS_, "ALL", "st", "26S 판매율"),
             SR("TYPE", SS, "ALL", "ly_st", "25S 마감 판매율"), SR("TYPE", LS_, "ALL", "ly_st", "25S 마감 판매율"), SR("TYPE", SS, "KOR", "st", "26S 판매율"), SR("TYPE", LS_, "KOR", "st", "26S 판매율"),
             SR("TYPE", SS, "KOR", "ly_st", "25S 마감 판매율"), SR("TYPE", LS_, "KOR", "ly_st", "25S 마감 판매율")] + CE("n27", "ss27")),
    dict(tag="후가공 · 두 해 낮음", text=f"후가공 X(디자이징 없음) 모델 {SV('FINISHING','X','ALL','n')}개의 판매율은 26S {f1(SV('FINISHING','X','ALL','st'))}%, 25S 마감 {f1(SV('FINISHING','X','ALL','ly_st'))}%로 두 해 모두 DR 평균보다 낮았고, 한국({f1(SV('FINISHING','X','KOR','st'))}%)과 중국({f1(SV('FINISHING','X','CHN','st'))}%)도 모두 '확실' 낮음입니다. "
                                     f"Desizing 모델 {SV('FINISHING','Desizing','ALL','n')}개는 26S {f1(SV('FINISHING','Desizing','ALL','st'))}%, 25S 마감 {f1(SV('FINISHING','Desizing','ALL','ly_st'))}%였습니다. "
                                     f"27S 발주에는 X 모델이 {O['singles']['FINISHING']['X']['ny_n']}개이지만, 26S에 없던 Non-desizing 모델이 {CNT['nond27']}개 있습니다. Non-desizing이 26S의 X와 같은 공정이라면 27S 모델 {CNT['nond27']}개가 두 해 모두 판매율이 낮았던 후가공에 해당하므로, 같은 공정인지 확인이 필요합니다.",
         ev=[SR("FINISHING", "X", "ALL", "n", "26S 모델 수"), SR("FINISHING", "X", "ALL", "st", "26S 판매율"), SR("FINISHING", "X", "ALL", "ly_st", "25S 마감 판매율"), SR("FINISHING", "X", "KOR", "st", "26S 판매율"),
             SR("FINISHING", "X", "CHN", "st", "26S 판매율"), SR("FINISHING", "Desizing", "ALL", "n", "26S 모델 수"), SR("FINISHING", "Desizing", "ALL", "st", "26S 판매율"),
             SR("FINISHING", "Desizing", "ALL", "ly_st", "25S 마감 판매율"), SN("FINISHING", "X")] + CE("nond27")),
    dict(tag="텍스처 · 중국 두 해 높음", text=f"텍스처 Ra-Lv4 모델 {SV('RA','Ra-Lv4','ALL','n')}개의 판매율은 26S {f1(SV('RA','Ra-Lv4','ALL','st'))}%로 DR 평균보다 높았고, 중국에서도 26S {f1(SV('RA','Ra-Lv4','CHN','st'))}%, 25S 마감 {f1(SV('RA','Ra-Lv4','CHN','ly_st'))}%로 두 해 모두 높았습니다. "
                                         f"다만 25S 마감 판매율 {f1(SV('RA','Ra-Lv4','ALL','ly_st'))}%는 DR 25S 마감 평균 {f1(LA['ALL'])}%와 거의 같고, 입고가 가장 많은 {nm26(SV('RA','Ra-Lv4','ALL','top'))}를 빼면 26S 판매율이 {f1(SV('RA','Ra-Lv4','ALL','ex_top_st'))}%로 내려갑니다. "
                                         f"Ra-Lv3 모델 {SV('RA','Ra-Lv3','ALL','n')}개는 26S {f1(SV('RA','Ra-Lv3','ALL','st'))}%였습니다. 27S 발주는 Ra-Lv4 모델 {O['singles']['RA']['Ra-Lv4']['ny_n']}개, Ra-Lv3 모델 {O['singles']['RA']['Ra-Lv3']['ny_n']}개입니다.",
         ev=[SR("RA", "Ra-Lv4", "ALL", "n", "26S 모델 수"), SR("RA", "Ra-Lv4", "ALL", "st", "26S 판매율"), SR("RA", "Ra-Lv4", "CHN", "st", "26S 판매율"), SR("RA", "Ra-Lv4", "CHN", "ly_st", "25S 마감 판매율"),
             SR("RA", "Ra-Lv4", "ALL", "ly_st", "25S 마감 판매율"), avg_ev[3], SR("RA", "Ra-Lv4", "ALL", "ex_top_st", "입고 1위 모델을 뺀 26S 판매율"), SR("RA", "Ra-Lv3", "ALL", "n", "26S 모델 수"),
             SR("RA", "Ra-Lv3", "ALL", "st", "26S 판매율"), SN("RA", "Ra-Lv4"), SN("RA", "Ra-Lv3")]),
    dict(tag="그래픽 종류 · 26S만", text=f"Monogram Aop 모델 {SV('GRAPHIC','Monogram Aop','ALL','n')}개의 26S 판매율은 {f1(SV('GRAPHIC','Monogram Aop','ALL','st'))}%로 DR 평균보다 높았고, Megagram 모델 {SV('GRAPHIC','Megagram','ALL','n')}개는 {f1(SV('GRAPHIC','Megagram','ALL','st'))}%로 낮았습니다. 25S 그래픽 칸이 비어 있어 두 결과 모두 26S만의 결과입니다. "
                                        f"반대 근거도 있습니다. 25S의 {nm25('3ADRG0351')}는 25S 마감 판매율이 {f1(LY['3ADRG0351']['cl_st'])}%(입고 {n0(LY['3ADRG0351']['cl_stor'])}pcs)로 25S 평균 {f1(LA['ALL'])}%보다 높았습니다. "
                                        f"27S 발주에는 Monogram Aop 모델이 {O['singles']['GRAPHIC']['Monogram Aop']['ny_n']}개이고, Megagram 모델은 {CNT['mega27']}개(중국 {n0(q(mega27, 'CHN'))}pcs)입니다.",
         ev=[SR("GRAPHIC", "Monogram Aop", "ALL", "n", "26S 모델 수"), SR("GRAPHIC", "Monogram Aop", "ALL", "st", "26S 판매율"), SR("GRAPHIC", "Megagram", "ALL", "n", "26S 모델 수"), SR("GRAPHIC", "Megagram", "ALL", "st", "26S 판매율"),
             S25("3ADRG0351", "cl_st", "25S 마감 판매율"), S25("3ADRG0351", "cl_stor", "25S 입고(pcs)"), avg_ev[3], SN("GRAPHIC", "Monogram Aop"), QE(mega27, "CHN", "27S Megagram 모델 중국 발주(pcs)")] + CE("mega27")),
    dict(tag="조직 · 26S만", text=f"Jacquard 모델 {SV('WEAVE','Jacquard','ALL','n')}개의 26S 판매율은 {f1(SV('WEAVE','Jacquard','ALL','st'))}%로 높았지만, {nm26(SV('WEAVE','Jacquard','ALL','top'))}를 빼면 {f1(SV('WEAVE','Jacquard','ALL','ex_top_st'))}%입니다. "
                                 f"25S에서는 입고가 가장 많았던 Jacquard 모델 {nm25('3ADRM0151')}의 25S 마감 판매율이 {f1(LY['3ADRM0151']['cl_st'])}%로 25S 평균보다 낮았습니다. "
                                 f"Slub 모델 {SV('WEAVE','Slub','ALL','n')}개의 26S 판매율은 {f1(SV('WEAVE','Slub','ALL','st'))}%로 낮았는데, 이 4개 중 3개는 Megagram Long Sleeve 모델이었습니다. 25S Slub 모델인 {nm25('3ADRB0653')}는 {f1(LY['3ADRB0653']['cl_st'])}%였습니다. "
                                 f"27S 발주에서 Slub 모델은 {O['singles']['WEAVE']['Slub']['ny_n']}개이고, Jacquard 계열 모델은 Jacquard(broken Twill) 1개입니다.",
         ev=[SR("WEAVE", "Jacquard", "ALL", "n", "26S 모델 수"), SR("WEAVE", "Jacquard", "ALL", "st", "26S 판매율"), SR("WEAVE", "Jacquard", "ALL", "ex_top_st", "입고 1위 모델을 뺀 26S 판매율"),
             S25("3ADRM0151", "cl_st", "25S 마감 판매율"), SR("WEAVE", "Slub", "ALL", "n", "26S 모델 수"), SR("WEAVE", "Slub", "ALL", "st", "26S 판매율"), E(3, "26S Slub 중 Megagram Long Sleeve 모델 수", "pack.internal.styles.cy_all (센 수)"),
             E(4, "26S Slub 모델 수", "calc.own.singles.WEAVE.Slub.ALL.n"), S25("3ADRB0653", "cl_st", "25S 마감 판매율"), SN("WEAVE", "Slub"), E(1, "27S Jacquard(broken Twill) 모델 수", "pack.internal.styles.ny_all (센 수)")]),
    dict(tag="여성 크롭 · 신호", text=f"여성(WOMEN'S) 모델 {AXV('gender', WOM, 'cy_n')}개의 26S 판매율은 {f1(AXV('gender', WOM, 'cy_st'))}%로 DR 평균보다 낮았지만, 25S 마감에는 여성 모델이 {f1(AXV('gender', WOM, 'ly_cl_st'))}%로 평균보다 조금 높았습니다. "
                                     f"26S 여성 모델 3개는 모두 크롭이었고, 그중 {nm26('3FDRG0361')}가 {f1(CY['3FDRG0361']['st'])}%로 낮았으며 나머지 2개는 {f1(CY['3FDRM0661']['st'])}%, {f1(CY['3FDRM0563']['st'])}%였습니다. "
                                     f"27S 여성 모델 {CNT['wom27']}개는 모두 중국에만 발주한 크롭 모델이고, 그중 {nm27('3FDRS0271')}는 26S에서 판매율이 낮았던 Megagram × Slub 모델입니다.",
         ev=[AX("gender", "WOMEN'S", "cy_n", "26S 모델 수"), AX("gender", "WOMEN'S", "cy_st", "26S 판매율"), AX("gender", "WOMEN'S", "ly_cl_st", "25S 마감 판매율"),
             S26("3FDRG0361", "st", "26S 판매율"), S26("3FDRM0661", "st", "26S 판매율"), S26("3FDRM0563", "st", "26S 판매율"), E(3, "26S 여성 크롭 모델 수", "pack.internal.styles.cy_all (센 수)")] + CE("wom27")),
]

combos = [
    dict(tag="26S만 · 높음", text=f"26S에서 평균보다 높았던 조합은 Short Sleeve × Mid(제품 무게감) 모델 {CV('ALL','Short Sleeve × Mid','n')}개로 26S 판매율이 {f1(CV('ALL','Short Sleeve × Mid','st'))}%였고, 입고 1위 모델을 빼도 {f1(CV('ALL','Short Sleeve × Mid','ex_top_st'))}%였습니다. "
                                  f"Short Sleeve × Monogram Aop 모델 {CV('ALL','Short Sleeve × Monogram Aop','n')}개는 {f1(CV('ALL','Short Sleeve × Monogram Aop','st'))}%였지만 입고 1위 모델을 빼면 {f1(CV('ALL','Short Sleeve × Monogram Aop','ex_top_st'))}%로 내려갑니다. "
                                  f"두 조합 모두 25S 그래픽·무게감 칸이 비어 있어 26S만의 결과이고, 27S 발주 모델은 각각 {CV('ALL','Short Sleeve × Mid','ny_n')}개, {CV('ALL','Short Sleeve × Monogram Aop','ny_n')}개입니다.",
         ev=[CR("ALL", "Short Sleeve × Mid", "n", "26S 모델 수"), CR("ALL", "Short Sleeve × Mid", "st", "26S 판매율"), CR("ALL", "Short Sleeve × Mid", "ex_top_st", "입고 1위 뺀 26S 판매율"),
             CR("ALL", "Short Sleeve × Monogram Aop", "n", "26S 모델 수"), CR("ALL", "Short Sleeve × Monogram Aop", "st", "26S 판매율"), CR("ALL", "Short Sleeve × Monogram Aop", "ex_top_st", "입고 1위 뺀 26S 판매율"),
             CR("ALL", "Short Sleeve × Mid", "ny_n", "27S 발주 모델 수"), CR("ALL", "Short Sleeve × Monogram Aop", "ny_n", "27S 발주 모델 수")]),
    dict(tag="26S만 · 낮음", text=f"Slub × 10*16(원사 굵기) 모델 {CV('ALL','Slub × 10*16','n')}개의 26S 판매율은 {f1(CV('ALL','Slub × 10*16','st'))}%로 평균보다 낮았습니다. 이 조합은 Slub 단독 결과와 같은 모델 4개이고, 27S 발주 모델은 {CV('ALL','Slub × 10*16','ny_n')}개입니다. "
                                  f"27S Slub 모델 2개는 원사 굵기가 7*10이라 이 조합에 들어가지 않습니다.",
         ev=[CR("ALL", "Slub × 10*16", "n", "26S 모델 수"), CR("ALL", "Slub × 10*16", "st", "26S 판매율"), CR("ALL", "Slub × 10*16", "ny_n", "27S 발주 모델 수"), E(2, "27S Slub 모델 수", "calc.own.singles.WEAVE.Slub.ny_n"),
             E(4, "26S Slub 모델 수", "calc.own.singles.WEAVE.Slub.ALL.n")] + LNE("10*16", "7*10")),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


JQ = "Jacquard × 12*14"
effects = [
    dict(tag="함께 써도 더 오르지 않음", text=f"Jacquard 조직과 원사 굵기 12*14를 함께 쓴 모델 {CV('ALL',JQ,'n')}개의 26S 판매율은 {f1(CV('ALL',JQ,'st'))}%로, 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',JQ,'expect'))}%보다 {f1(-CV('ALL',JQ,'effect'))}%p 낮았습니다. "
                                    "두 라벨값을 가진 26S 모델이 같은 4개이기 때문이며, 이 조합은 두 사양의 효과를 더한 결과가 아니라 같은 모델 묶음을 두 번 센 결과입니다.",
         ev=[CR("ALL", JQ, "n", "26S 모델 수"), CR("ALL", JQ, "st", "26S 판매율"), CR("ALL", JQ, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", JQ)] + LNE("12*14")),
]

SOC = "Street × Over"
so = O["cells"][SOC]
SPI = lambda reg, name: next(i for i, x in enumerate(so["spec"]) if x["region"] == reg and x["name"] == name)
SP = lambda reg, name, field, label: R(f"own.cells.{SOC}.spec.{SPI(reg, name)}.{field}", f"{SOC} 안 {RN_[reg]} {name} · {label}")
SPV = lambda reg, name, field: so["spec"][SPI(reg, name)][field]
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
CELLV = lambda ls, ft, field: CELLS[ci(ls, ft)][field]
cells_note = dict(text=f"26S DR 모델은 모두 Over 핏이라 라이프스타일 × 핏은 두 칸뿐입니다. {SOC} 모델 {so['n']}개의 26S 판매율은 전체 {f1(so['st']['ALL'])}%, 한국 {f1(so['st']['KOR'])}%, 중국 {f1(so['st']['CHN'])}%였고, Oldmoney × Over 모델 {CELLV('Oldmoney', 'Over', 'n_cy')}개는 {f1(CELLV('Oldmoney', 'Over', 'st_cy'))}%였습니다. "
                       f"{SOC} 안에서 한국 Megagram 모델 {SPV('KOR','Megagram','n')}개는 {f1(SPV('KOR','Megagram','st'))}%로 칸 평균보다 낮았고, 한국 Short Sleeve 모델 {SPV('KOR','Short Sleeve','n')}개는 {f1(SPV('KOR','Short Sleeve','st'))}%로 높았습니다. "
                       f"27S 발주는 {SOC} {so['ny_n']}개, 26S에 없던 Street × Semi Over 3개, Oldmoney × Semi Over 1개이고, Oldmoney × Over 모델은 없습니다. {SOC}의 27S 한국·중국 발주 합계는 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량의 {CELLV('Street', 'Over', 'ord_vs_demand')}배입니다.",
                  ev=[R(f"own.cells.{SOC}.n", f"{SOC} 26S 모델 수"), R(f"own.cells.{SOC}.st.ALL", f"{SOC} 전체 26S 판매율"), R(f"own.cells.{SOC}.st.KOR", f"{SOC} 한국 26S 판매율"), R(f"own.cells.{SOC}.st.CHN", f"{SOC} 중국 26S 판매율"),
                      CELL("Oldmoney", "Over", "n_cy", "26S 모델 수"), CELL("Oldmoney", "Over", "st_cy", "26S 판매율"), SP("KOR", "Megagram", "n", "모델 수"), SP("KOR", "Megagram", "st", "판매율"),
                      SP("KOR", "Short Sleeve", "n", "모델 수"), SP("KOR", "Short Sleeve", "st", "판매율"), R(f"own.cells.{SOC}.ny_n", f"{SOC} 27S 모델 수"), E(3, "27S Street × Semi Over 모델 수", "pack.internal.styles.ny_all (센 수)"),
                      E(1, "27S Oldmoney × Semi Over 모델 수", "pack.internal.styles.ny_all (센 수)"), CELL("Street", "Over", "ord_vs_demand", "27S 발주 대비 필요 물량 배수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tmk = MK["tmall"]
tm = tmk["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
br = MK["brands"]
rd = MK.get("red") or {}
rv = {t["theme"]: t for t in mu["reviews"]}
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TK = {k: K_(k) for k in ("여성", "남성", "크롭", "민소매", "반팔", "긴팔", "Over", "Slim", "워싱", "라이오셀", "포켓")}
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{TK[k]}.{f}", f"티몰 데님 셔츠 {TK[k]} · {lb}")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
MKW = lambda pfx: next(k for k in mu["kw"] if k.startswith(pfx))
MU_ = lambda pfx: R(f"market.musinsa.kw.{MKW(pfx)}", f"무신사 랭킹 {MKW(pfx)} 상품 수")
gax = lambda axis: {r["value"]: (i, r) for i, r in enumerate(G["axes"][axis]["rows"])}
GL, GF, GC = gax("len"), gax("fit"), gax("color")
GE = lambda axis, val, path, label: E(eval("G['axes'][axis]['rows'][gax(axis)[val][0]]" + "".join(f"[{p!r}]" for p in path)), label, f"gap.axes.{axis}.rows.{gax(axis)[val][0]}." + ".".join(path))
NV = PK["naver_kwd"]["top"]
NVE = lambda i, f, label: E(NV[i][f], f"네이버 '{NV[i]['kwd']}' · {label}", f"pack.naver_kwd.top.{i}.{f}") | {"abs": True}
p2 = [
    dict(src="티몰", title="중국 티몰 데님 셔츠는 표본이 33개뿐이며, 여성 크롭·민소매 상품의 상품당 판매량이 평균보다 많았습니다",
         saw=f"티몰은 DR 코드가 원피스라, 丰潮 API 티몰 셔츠(WS) 26S 판매 기간(3/1~8/31) 판매량 상위 {n0(tmk['ws_n'])}개(MLB 제외) 중 상품명에 牛仔(데님)가 있는 {tmk['n']}개만 따로 봤습니다. "
             f"이 {tmk['n']}개의 판매량은 {n0(tmk['qty'])}개로 셔츠 상위 상품 판매량의 {f1(tmk['qty_pct_of_ws'])}%뿐이라 신호로만 씁니다. 상품당 판매량을 평균 100으로 놓으면 "
             f"민소매·끈(无袖·吊带) {tm[TK['민소매']]['per_vs_all']}, 크롭(短款) {tm[TK['크롭']]['per_vs_all']}, 라이오셀·텐셀(莱赛尔·天丝) {tm[TK['라이오셀']]['per_vs_all']}이었고, "
             f"반팔(短袖) {tm[TK['반팔']]['per_vs_all']}, 긴팔(长袖) {tm[TK['긴팔']]['per_vs_all']}, 오버핏(宽松) {tm[TK['Over']]['per_vs_all']}으로 평균보다 적었습니다. 여성(女) 상품은 상품 수의 {f1(tm[TK['여성']]['n_pct'])}%, 판매량의 {f1(tm[TK['여성']]['qty_pct'])}%였습니다.",
         compare="티몰 데님 셔츠에서 여성 크롭 상품이 많이 팔린 결과는 MLB 25S 여성 크롭 모델 판매율이 평균보다 높았던 결과와 같고, 26S 여성 크롭 모델 판매율이 낮았던 결과와는 다릅니다. "
                 "티몰에서 반팔 상품의 상품당 판매량이 긴팔보다 많았던 점은 MLB Short Sleeve 결과와 같은 방향이지만, 두 값 모두 평균 아래라 근거로는 약합니다.",
         use="28S 중국 여성 크롭 모델 수는 2027년 4월 27S 중국 판매율을 본 뒤 정하고, 티몰 표본은 방향 참고로만 씁니다.",
         ev=[R("market.tmall.ws_n", "티몰 셔츠 상위 상품 수"), R("market.tmall.n", "티몰 데님 셔츠 상품 수"), R("market.tmall.qty", "티몰 데님 셔츠 판매량"), R("market.tmall.qty_pct_of_ws", "셔츠 상위 상품 판매량 중 데님 셔츠 비중(%)"),
             E(100, "상품당 판매량 기준값(평균)", "정의")] + [TR_(k, "per_vs_all", "상품당 판매량(평균 100)") for k in ("민소매", "크롭", "라이오셀", "반팔", "긴팔", "Over")] +
            [TR_("여성", "n_pct", "상품 수 비중(%)"), TR_("여성", "qty_pct", "판매량 비중(%)")],
         imgs=[x for k in ("크롭", "민소매") for x in tm[TK[k]]["top"][:2]], verdict={"반팔": "자료 적음", "후가공": "자료 없음", "Monogram": "자료 없음", "Megagram": "자료 없음", "크롭": "같음"}),
    dict(src="무신사", title="무신사 데님 셔츠 랭킹 상품은 9개뿐이고, 그중 반팔·크롭·포켓 워크 셔츠가 3~5개씩이었습니다",
         saw=f"무신사 데님 셔츠 랭킹 상품은 8/6~8/27에 {mu['n']}개였습니다. 디자인은 Utility Shirt가 {mu['design']['Utility Shirt']['n']}개({f1(mu['design']['Utility Shirt']['pct'])}%)였고, "
             f"상품명 기준으로 반팔이 {mu['kw'][MKW('반팔')]}개, 크롭이 {mu['kw'][MKW('크롭')]}개, 포켓·워크가 {mu['kw'][MKW('포켓')]}개, 워싱이 {mu['kw'][MKW('워싱')]}개였습니다. 자카드·모노그램 상품은 {mu['kw'][MKW('자카드')]}개였습니다.",
         compare="무신사 랭킹에 반팔 데님 셔츠가 9개 중 4개인 결과는 MLB Short Sleeve 모델의 판매율이 두 해 모두 높았던 결과와 같은 방향입니다. 다만 상품이 9개라 신호로만 봅니다. 무신사 랭킹에는 MLB가 판매율 근거로 삼은 Monogram·Jacquard 상품이 없습니다.",
         use="28S 한국 Short Sleeve 모델은 27S 발주 모델 2개를 유지하고, 포켓 워크 셔츠는 시장 추가 후보로만 봅니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Utility Shirt.n", "Utility Shirt 상품 수"), R("market.musinsa.design.Utility Shirt.pct", "Utility Shirt 비중(%)"),
             MU_("반팔"), MU_("크롭"), MU_("포켓"), MU_("워싱"), MU_("자카드"), E(4, "무신사 반팔 데님 셔츠 수", f"calc.market.musinsa.kw.{MKW('반팔')}"), E(9, "무신사 랭킹 상품 수", "calc.market.musinsa.n")],
         verdict={"반팔": "같음", "Monogram": "자료 없음", "크롭": "같음"}),
    dict(src="무신사 후기", title="무신사 데님 셔츠 후기는 핏·사이즈와 색상 이야기가 가장 많았습니다",
         saw=f"무신사 데님 셔츠 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%, 색상을 말한 후기가 {f1(rv['색상']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 가성비·가격({rv['가성비·가격']['avg_grade']:.2f}점)이었습니다.",
         compare="후기에는 MLB 판정(Short Sleeve·후가공·그래픽)을 직접 확인할 내용이 없습니다. 색상 언급이 많은 점은 데님 셔츠가 워싱 색으로 고르는 상품이라는 뜻으로 보고, 컬러 판단에서 함께 봅니다.",
         use="28S 품평에서 워싱 색 단계(라이트·미디엄·다크 블루)를 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["가성비·가격"]["avg_grade"], "가성비·가격 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"반팔": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 데님 셔츠는 엉덩이 길이 기장과 여유 핏이 가장 많고, 블루 컬러가 상품의 4분의 3이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 셔츠 {n0(br['n'])}개 중 엉덩이 길이 기장은 {GL['숏(엉덩이)'][1]['mkt']['경쟁사']}%, 허리선 크롭은 {GL['크롭(허리선)'][1]['mkt']['경쟁사']}%, 허벅지 길이는 {GL['미드(허벅지)'][1]['mkt']['경쟁사']}%였고, "
             f"핏은 여유(세미오버 이상) {GF['여유(세미오버+)'][1]['mkt']['경쟁사']}%, 레귤러 {GF['레귤러'][1]['mkt']['경쟁사']}%였습니다. 컬러는 blue가 {GC['blue'][1]['mkt']['경쟁사']}%였습니다. "
             f"상품명으로는 오버·루즈가 {f1(br['kw'][BK('오버')]['pct'])}%, 워싱이 {f1(br['kw'][BK('워싱')]['pct'])}%, 크롭이 {f1(br['kw'][BK('크롭')]['pct'])}%, 자카드·모노그램이 {f1(br['kw'][BK('자카드')]['pct'])}%였습니다.",
         compare=f"MLB 27S 발주의 Crop 기장 모델 비중은 {GL['크롭(허리선)'][1]['mlb27']}%로 경쟁사 크롭 비중과 비슷합니다. MLB 27S blue 컬러 발주 비중은 {GC['blue'][1]['mlb27']}%로 경쟁사보다 낮습니다. "
                 "경쟁사 상품명에 반팔이 드물어 MLB Short Sleeve 결과와는 비교하기 어렵습니다.",
         use="경쟁사 비중은 시장 추가 모델의 기장·컬러를 정할 때만 쓰고, 28S 기본 구성은 자사 판매로 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("len", "숏(엉덩이)", ["mkt", "경쟁사"], "경쟁사 엉덩이 길이 비중(%)"), GE("len", "크롭(허리선)", ["mkt", "경쟁사"], "경쟁사 크롭 비중(%)"),
             GE("len", "미드(허벅지)", ["mkt", "경쟁사"], "경쟁사 허벅지 길이 비중(%)"), GE("fit", "여유(세미오버+)", ["mkt", "경쟁사"], "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", ["mkt", "경쟁사"], "경쟁사 레귤러 핏 비중(%)"),
             GE("color", "blue", ["mkt", "경쟁사"], "경쟁사 blue 비중(%)"), BR_("오버"), BR_("워싱"), BR_("크롭"), BR_("자카드"), GE("len", "크롭(허리선)", ["mlb27"], "MLB 27S Crop 모델 비중(%)"),
             GE("color", "blue", ["mlb27"], "MLB 27S blue 발주 비중(%)")],
         verdict={"반팔": "자료 적음", "Monogram": "다름", "크롭": "같음"}),
    dict(src="네이버", title="네이버 데님 셔츠 검색량은 상위 키워드 8개가 모두 전년보다 줄었습니다",
         saw=f"26S 판매 기간(3/1~8/30) 네이버 검색량 상위 키워드는 '{NV[0]['kwd']}'({n0(NV[0]['cy'])}회, 전년 같은 기간 대비 {NV[0]['yoy']}%), '{NV[1]['kwd']}'({n0(NV[1]['cy'])}회, {NV[1]['yoy']}%), "
             f"'{NV[2]['kwd']}'({n0(NV[2]['cy'])}회, {NV[2]['yoy']}%) 순이었고, 상위 8개 키워드가 모두 전년보다 줄었습니다. 여성 키워드인 '{NV[6]['kwd']}' 검색량도 {NV[6]['yoy']}%였습니다.",
         compare="한국 검색량이 줄어든 결과는 MLB 한국 26S 판매율이 25S 마감보다 낮았던 결과와 같은 방향입니다. 다만 검색량은 시장 크기 참고일 뿐, 어느 사양이 팔렸는지는 알려 주지 않습니다.",
         use="28S 한국 물량은 27S 발주 2,600pcs에서 늘리지 않고, 리오더는 Short Sleeve 모델의 2027년 4월 한국 판매율을 본 뒤 정합니다.",
         ev=[NVE(0, "cy", "검색량"), NVE(0, "yoy", "전년 대비(%)"), NVE(1, "cy", "검색량"), NVE(1, "yoy", "전년 대비(%)"), NVE(2, "cy", "검색량"), NVE(2, "yoy", "전년 대비(%)"), NVE(6, "yoy", "전년 대비(%)"),
             E(8, "네이버 상위 키워드 수", "pack.naver_kwd.top"), R("plan.moves.KOR.total27", "한국 27S 발주(pcs)")],
         verdict={"반팔": "자료 없음", "크롭": "자료 없음"}),
    dict(src="인스타", title="인스타 시즌 게시물은 데님 셔츠 착장이 3건뿐이라 비교에 쓰지 않았습니다",
         saw=f"인스타 시즌 게시물 중 데님 셔츠 착장은 {ig['season_posts']}건이었고, 기장 라벨이 붙은 {ig['len']['labeled_posts']}건은 크롭(허리선)이었습니다.",
         compare="게시물이 너무 적어 MLB 판정과 같고 다름을 말할 수 없습니다.",
         use="28S 판단에는 쓰지 않습니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수")],
         verdict={"반팔": "자료 적음", "크롭": "자료 적음"}),
    dict(src="RED", title="RED 26S 판매 기간 데님 셔츠 게시물은 1건이고, 9월 게시물 5건은 Button-up Shirt가 많았습니다",
         saw=f"샤오홍슈(RED) 26S 판매 기간(2/1~8/31) 데님 셔츠 게시물은 {rd['season']['posts']}건(민소매 크롭)이었고, 가장 최근 수집분(9/14~9/29) {rd['latest']['posts']}건 중 Button-up Shirt가 {f1(rd['latest']['design']['dist']['Button-up Shirt'])}%였습니다.",
         compare="게시물이 적어 MLB 판정과 비교하지 않았습니다. 민소매 크롭 게시물은 티몰에서 민소매·크롭 상품이 많이 팔린 결과와 같은 모양입니다.",
         use="28S 판단에는 쓰지 않습니다. 27S 판매 기간 RED 게시물이 모이면 다시 비교합니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.latest.posts", "RED 최근 게시물 수"), R("market.red.latest.design.dist.Button-up Shirt", "Button-up Shirt 비중(%)")],
         verdict={"반팔": "자료 적음", "크롭": "자료 적음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="반팔", claim="Short Sleeve 데님 셔츠는 두 해 모두 판매율이 높다", own="26S·25S 마감 모두 평균보다 높음(한국 차이가 더 큼)", action=f"27S Short Sleeve 모델 {CNT['ss27']}개를 확대 후보로 두고, 리오더는 이 모델부터 늘림"),
    dict(key="후가공", claim="후가공 X(디자이징 없음) 모델은 두 해 모두 판매율이 낮다", own="26S·25S 마감 모두 낮음(한국·중국 같음)", action=f"27S Non-desizing 모델 {CNT['nond27']}개가 X와 같은 공정인지 28S 작업지시서 전에 확인"),
    dict(key="Monogram", claim="Monogram Aop·Jacquard·Ra-Lv4 모델은 판매율이 높다", own="Ra-Lv4는 중국 두 해 높음, Monogram Aop·Jacquard는 26S만", action="27S Monogram JQD × Ra-Lv4 모델 1개(3ADRM0171)를 확대 후보로 둠"),
    dict(key="Megagram", claim="Megagram 모델은 판매율이 낮다", own="26S만(모델 3개), 25S Megagram 모델은 평균보다 높아 반대", action=f"27S Megagram 모델 {CNT['mega27']}개는 2027년 4월 27S 중국 판매율로 판단함"),
    dict(key="크롭", claim="여성 크롭 데님 셔츠는 시장에서 많이 팔린다", own="25S 마감 높음, 26S 낮음(모델 3개, 신호)", action=f"27S 여성 크롭 모델 {CNT['wom27']}개(중국)는 27S 판매율로 판단하고, 시장 추가 Oldmoney 크롭 모델 1개를 시험 물량으로 더함"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개이고, 제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"확대 후보 {CNT['up']}개는 두 해 확인된 조합이 아니라 라벨값 하나로 판정됐습니다. {CNT['up_ss']}개는 Short Sleeve로, 1개는 중국 Ra-Lv4로 판정됐습니다. "
                     f"그런데 확대 후보 중 {CNT['up_nond']}개는 Non-desizing 후가공 모델이라, Non-desizing이 26S의 X와 같은 공정이면 반대 근거가 됩니다. "
                     f"유지(판단 보류) {CNT['hold']}개는 모두 Long Sleeve 모델이며, 그중 {CNT['hold_chn_only']}개는 중국에만 발주한 모델입니다.",
                ev=CE("n27", "up", "hold", "up_ss", "up_nond", "hold_chn_only") + [E(1, "확대 후보 중 중국 Ra-Lv4 모델 수", "calc.models27 (센 수)")])
p4_qty = dict(text=f"27S 발주 모델 {CNT['n27']}개의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 제외 후보가 없어 확대 후보 모델로 옮길 물량이 없기 때문입니다. "
                   "확대 후보 모델의 추가 물량은 2027년 4월 27S 판매율을 본 뒤 리오더로 정하고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + CE("n27"))

# ── 28S 추천 상품(확대 후보 묶음) ─────────────────────────────────
ROWS = PL["rows"]
ss26_codes = [s["part_cd"] for s in CYL if lab(s, "TYPE") == SS]
ra4_codes = [s["part_cd"] for s in CYL if lab(s, "RA") == "Ra-Lv4"]
GDEF = [
    ("Short Sleeve (Street × Over · Oldmoney × Semi Over)", lambda m: m in ss27,
     lambda: (f"26S Short Sleeve 모델 {SV('TYPE',SS,'ALL','n')}개의 판매율은 {f1(SV('TYPE',SS,'ALL','st'))}%, 25S 마감은 {f1(SV('TYPE',SS,'ALL','ly_st'))}%로 두 해 모두 DR 평균보다 높았고, 한국 26S 판매율은 {f1(SV('TYPE',SS,'KOR','st'))}%였습니다. "
              f"Oldmoney 반팔 모델인 {nm26('3ADRB1063')}는 26S 판매율 {f1(CY['3ADRB1063']['st'])}%, 한국 판매율 {f1(KST('3ADRB1063'))}%로 26S DR 모델 중 한국 판매율이 가장 높았습니다.",
              [SR("TYPE", SS, "ALL", "n", "26S 모델 수"), SR("TYPE", SS, "ALL", "st", "26S 판매율"), SR("TYPE", SS, "ALL", "ly_st", "25S 마감 판매율"), SR("TYPE", SS, "KOR", "st", "26S 판매율"),
               S26("3ADRB1063", "st", "26S 판매율"), E(KST("3ADRB1063"), "3ADRB1063 · 26S 한국 판매율", "pack.internal.styles.cy_all.3ADRB1063.reg.KOR (판매 ÷ 입고)")]),
     ss26_codes),
    ("Monogram JQD × Ra-Lv4 (Street × Semi Over)", lambda m: m["labels"].get("RA") == "Ra-Lv4",
     lambda: (f"중국 Ra-Lv4 모델의 판매율은 26S {f1(SV('RA','Ra-Lv4','CHN','st'))}%, 25S 마감 {f1(SV('RA','Ra-Lv4','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았고, 26S Ra-Lv4 모델은 모두 Monogram Aop 자카드·컬러 모노그램 모델이었습니다. "
              f"다만 25S의 {nm25('3ADRM0151')}는 {f1(LY['3ADRM0151']['cl_st'])}%로 25S 평균보다 낮았으므로, 리오더는 Short Sleeve 묶음 다음에 둡니다.",
              [SR("RA", "Ra-Lv4", "CHN", "st", "26S 판매율"), SR("RA", "Ra-Lv4", "CHN", "ly_st", "25S 마감 판매율"), S25("3ADRM0151", "cl_st", "25S 마감 판매율")]),
     ra4_codes),
]
rec_groups, used = [], set()
for title, flt, whyf, ev26 in GDEF:
    mm = [m for m in up_m if flt(m) and m["code"] not in used]
    if not mm:
        continue
    used |= {m["code"] for m in mm}
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    why, wev = whyf()
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    tail = "옮겨 받을 물량이 없어 지금은 늘리지 않고, 2027년 4월 27S 판매율이 DR 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다." if title.startswith("Short") else \
        "2027년 4월 27S 중국 판매율이 DR 중국 평균보다 높으면 Short Sleeve 묶음 다음으로 리오더 물량을 늘립니다."
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 " + ", ".join(f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0) + "로 추천합니다. " + tail
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
g0n = len(rec_groups[0]["codes"])
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 제외 후보가 {CNT['cut']}개라 옮겨 받을 물량이 없어 27S 발주대로 추천하며, 확대 후보에 더한 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다. "
                      f"아래에서는 확대 후보를 사양으로 다시 묶어 근거가 두 해 확인된 순서로 놓았습니다. 첫 묶음인 Short Sleeve 모델 {g0n}개가 리오더를 가장 먼저 늘릴 묶음입니다.",
                 ev=CE("judged", "rec", "up", "cut") + [E(add_reg[r], f"{RN_[r]} 확대 후보에 더한 물량(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")])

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


def FP(r, fam):
    return next((i, x) for i, x in enumerate(CO["fam_plan"][r]) if x["family"] == fam)


def FPR(r, fam, field, label):
    return R(f"color.fam_plan.{r}.{FP(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")


MKC = CO["market"]
P371 = CO["plan28"]["3ADRS0371"]["KOR"]
pk = lambda fam: next((i, x) for i, x in enumerate(P371) if x["family"] == fam)
P3E = lambda fam, f, label: R(f"color.plan28.3ADRS0371.KOR.{pk(fam)[0]}.{f}", f"3ADRS0371 한국 {pk(fam)[1]['name']} · {label}")
color_blocks = [
    dict(tag="한국 navy · 두 해 낮음", text=f"한국 navy 컬러 단위(스타일 × 컬러) {FV('KOR','navy','n')}개의 26S 판매율은 {f1(FV('KOR','navy','st'))}%로 한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%보다 낮았고, 25S 상품 누적 판매율도 {f1(FV('KOR','navy','ly_st'))}%로 낮아 '확실' 낮음입니다. "
                                          f"navy는 26S 한국 입고의 {f1(FV('KOR','navy','stor_pct'))}%를 차지했지만 판매 비중은 {f1(FV('KOR','navy','sale_pct'))}%였습니다. 27S 한국 발주의 navy 비중은 {f1(MX('KOR','navy')[1]['ord_pct'])}%로 이미 줄었고, "
                                          f"28S에서는 {nm27('3ADRS0371')}의 한국 Dark Navy를 {P3E('navy','q27','')['value']:,}pcs에서 {P3E('navy','q28','')['value']:,}pcs로 줄이고 Cream을 {P3E('white','q27','')['value']:,}pcs에서 {P3E('white','q28','')['value']:,}pcs로 늘립니다.",
         ev=[FR("KOR", "navy", "n", "26S 컬러 단위 수"), FR("KOR", "navy", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), FR("KOR", "navy", "ly_st", "25S 상품 누적 판매율"),
             FR("KOR", "navy", "stor_pct", "26S 입고 비중(%)"), FR("KOR", "navy", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "navy", "ord_pct", "27S 발주 비중(%)"),
             P3E("navy", "q27", "27S 발주(pcs)"), P3E("navy", "q28", "28S 제안(pcs)"), P3E("white", "q27", "27S 발주(pcs)"), P3E("white", "q28", "28S 제안(pcs)")]),
    dict(tag="중국 blue · pink", text=f"중국 blue 컬러 단위 {FV('CHN','blue','n')}개의 26S 판매율은 {f1(FV('CHN','blue','st'))}%로 중국 컬러 단위 평균 {f1(CO['region']['CHN']['avg'])}%보다 낮았지만 25S 상품 누적은 {f1(FV('CHN','blue','ly_st'))}%여서 '엇갈림'입니다. "
                                    f"pink 컬러 단위 {FV('CHN','pink','n')}개는 26S {f1(FV('CHN','pink','st'))}%로 평균보다 높았는데, 27S 중국 발주의 pink 비중은 {f1(MX('CHN','pink')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','pink')[1]['sale_pct'])}%보다 작습니다. "
                                    f"pink는 컬러 단위가 {FV('CHN','pink','n')}개뿐이라 신호로만 봅니다.",
         ev=[FR("CHN", "blue", "n", "26S 컬러 단위 수"), FR("CHN", "blue", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("CHN", "blue", "ly_st", "25S 상품 누적 판매율"),
             FR("CHN", "pink", "n", "26S 컬러 단위 수"), FR("CHN", "pink", "st", "26S 판매율"), MR("CHN", "pink", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "pink", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="시장 컬러", text=f"경쟁사 데님 셔츠 {MKC['competitors']['all']['n']}개의 컬러는 blue가 {MKC['competitors']['all']['dist']['blue']}%, navy가 {MKC['competitors']['all']['dist']['navy']}%였고, 무신사 랭킹 상품은 blue {MKC['musinsa']['dist']['blue']}%, grey {MKC['musinsa']['dist']['grey']}%였습니다. "
                               f"MLB 27S 발주의 blue 비중은 한국 {f1(MX('KOR','blue')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['ord_pct'])}%로 경쟁사보다 낮고, 중국은 navy({f1(MX('CHN','navy')[1]['ord_pct'])}%)와 blue가 비슷합니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n"), E(MKC["competitors"]["all"]["dist"]["blue"], "경쟁사 blue 비중(%)", "calc.color.market.competitors.all.dist.blue"),
             E(MKC["competitors"]["all"]["dist"]["navy"], "경쟁사 navy 비중(%)", "calc.color.market.competitors.all.dist.navy"), E(MKC["musinsa"]["dist"]["blue"], "무신사 blue 비중(%)", "calc.color.market.musinsa.dist.blue"),
             E(MKC["musinsa"]["dist"]["grey"], "무신사 grey 비중(%)", "calc.color.market.musinsa.dist.grey"), MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "navy", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="28S 컬러 물량", text=f"두 해 모두 확인된 컬러 계열은 한국 navy(낮음) 하나뿐이라, 28S 컬러 물량은 한국 navy 비중만 27S {f1(FP('KOR','navy')[1]['pct27'])}%에서 {f1(FP('KOR','navy')[1]['pct28'])}%로 줄이고 white를 {f1(FP('KOR','white')[1]['pct27'])}%에서 {f1(FP('KOR','white')[1]['pct28'])}%로 늘립니다. "
                                   "중국 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다.",
         ev=[FPR("KOR", "navy", "pct27", "27S 발주 비중(%)"), FPR("KOR", "navy", "pct28", "28S 제안 비중(%)"), FPR("KOR", "white", "pct27", "27S 발주 비중(%)"), FPR("KOR", "white", "pct28", "28S 제안 비중(%)")]),
]
top_color = dict(text=f"한국 navy 컬러의 판매율이 26S {f1(FV('KOR','navy','st'))}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 낮고 25S도 낮았기 때문에, 28S 한국 navy 비중을 27S {f1(FP('KOR','navy')[1]['pct27'])}%에서 {f1(FP('KOR','navy')[1]['pct28'])}%로 줄이고 white를 늘립니다. "
                      f"중국은 두 해 확인된 컬러 계열이 없어 27S 발주 비중(navy {f1(MX('CHN','navy')[1]['ord_pct'])}%, blue {f1(MX('CHN','blue')[1]['ord_pct'])}%)대로 둡니다.",
                 ev=[FR("KOR", "navy", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), FPR("KOR", "navy", "pct27", "27S 발주 비중(%)"), FPR("KOR", "navy", "pct28", "28S 제안 비중(%)"),
                     MR("CHN", "navy", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"TYPE": "형태", "WEAVE": "조직", "DENIER_YARN": "원사 굵기", "FINISHING": "후가공", "FB_WEIGHT": "원단 중량", "GRAPHIC": "그래픽 종류", "PRDT_WEIGHT": "제품 무게감", "RA": "텍스처(Ra)"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else t))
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
            same = (f" 25S 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" 25S 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · 25S 마감 판매율"})
        dom = ""
        domf = lambda x: x.get("top_pct", 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
        if domf(a1):
            nx = next(((v, x) for v, x in vs[1:] if not domf(x)), None)
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
            if nx and nx[0] != v9:
                dom += f" 그래서 실제로 가장 높은 값은 {nm(nx[0])} 모델 {nx[1]['n']}개의 {f1(nx[1]['st'])}%로 봅니다."
                ev += [{"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.st", "value": nx[1]["st"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.n", "value": nx[1]["n"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 모델 수"}]
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    _lv = sorted({n for v in vals if v in " ".join(regs) for n in re.findall(r"\d+(?:\.\d+)?", v)})   # 라벨값 이름 속 숫자(원사 굵기 10*16, 원단 중량 9.3)
    ev += [E(float(n) if "." in n else int(n), f"{COLK.get(col, col)} 라벨값 이름 속 숫자", f"calc.own.singles.{col} (라벨값 이름)") for n in _lv]
    if col == "FINISHING":
        regs.append(f"27S 발주 모델 {CNT['n27']}개 중 {CNT['nond27']}개는 26S에 없던 Non-desizing으로 적혀 있어, 26S의 X와 같은 공정인지 확인해야 비교할 수 있습니다.")
        ev += CE("n27", "nond27")
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"Short Sleeve 모델의 판매율이 26S {f1(SV('TYPE',SS,'ALL','st'))}%, 25S 마감 {f1(SV('TYPE',SS,'ALL','ly_st'))}%로 두 해 모두 DR 평균(26S {f1(A['ALL'])}%, 25S {f1(LA['ALL'])}%)보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 Short Sleeve 모델 {g0n}개부터 늘립니다. "
              f"제외 후보가 없어 27S 발주 모델의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
         ev=[SR("TYPE", SS, "ALL", "st", "26S 판매율"), SR("TYPE", SS, "ALL", "ly_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3], E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")] + CE("judged") + qty_ev),
    dict(text=f"후가공 X(디자이징 없음) 모델의 판매율이 26S {f1(SV('FINISHING','X','ALL','st'))}%, 25S 마감 {f1(SV('FINISHING','X','ALL','ly_st'))}%로 두 해 모두 낮았기 때문에, 27S에 새로 적힌 Non-desizing 모델 {CNT['nond27']}개(한국 {n0(q(nond27, 'KOR'))}pcs, 중국 {n0(q(nond27, 'CHN'))}pcs)가 X와 같은 공정인지 28S 작업지시서 전에 확인합니다. "
              f"같은 공정이면 Desizing(26S {f1(SV('FINISHING','Desizing','ALL','st'))}%)으로 바꿀지 정합니다.",
         ev=[SR("FINISHING", "X", "ALL", "st", "26S 판매율"), SR("FINISHING", "X", "ALL", "ly_st", "25S 마감 판매율"), QE(nond27, "KOR", "27S Non-desizing 모델 한국 발주(pcs)"), QE(nond27, "CHN", "27S Non-desizing 모델 중국 발주(pcs)"),
             SR("FINISHING", "Desizing", "ALL", "st", "26S 판매율")] + CE("nond27")),
    top_color,
    dict(text=f"중국 27S 발주 {n0(mv['CHN']['total27'])}pcs는 26S 중국 입고 {n0(SUM['CHN']['cy']['stor'])}pcs보다 {f1(-chn_cut)}% 적고 26S 중국 판매율은 {f1(A['CHN'])}%로 25S 마감 {f1(LA['CHN'])}%보다 낮았기 때문에, 중국 리오더는 27S 판매율을 본 뒤 정합니다. "
              f"한국은 27S 발주 모델 {CNT['kor27']}개 중 {CNT['kor_ss']}개가 Short Sleeve이고 이 모델이 한국 발주의 {f1(kor_ss_pct)}%({n0(kor_ss_q)}pcs)이므로, 한국 26S Long Sleeve 판매율 {f1(SV('TYPE',LS_,'KOR','st'))}%가 낮았던 결과는 27S 한국 구성에 이미 반영됐습니다.",
         ev=[R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), SUMR("CHN", "cy", "stor", "26S 중국 입고(pcs)"), E(round(-chn_cut, 1), "중국 27S 발주가 26S 중국 입고보다 적은 비율(%)", "계산: 1 − 27S 발주 ÷ 26S 입고"),
             avg_ev[2], avg_ev[5], E(kor_ss_q, "한국 27S Short Sleeve 발주(pcs)", "calc.models27 (27S 발주 합계)"), E(kor_ss_pct, "한국 27S 발주 중 Short Sleeve 비중(%)", "계산: 위 값 ÷ 한국 27S 발주"),
             SR("TYPE", LS_, "KOR", "st", "26S 판매율")] + CE("kor27", "kor_ss")),
]

p5 = [
    dict(text=f"27S 후가공 Non-desizing 모델 {CNT['nond27']}개는 26S에 없던 값이고, 그중 {CNT['up_nond']}개는 확대 후보입니다. 26S 후가공 X 모델의 판매율은 26S {f1(SV('FINISHING','X','ALL','st'))}%, 25S 마감 {f1(SV('FINISHING','X','ALL','ly_st'))}%로 두 해 모두 낮았습니다. "
              "Non-desizing이 X와 같은 공정인지 원단 담당에게 확인하고, 같으면 28S 작업지시서에서 Desizing으로 바꿀지 정합니다.",
         ev=CE("nond27", "up_nond") + [SR("FINISHING", "X", "ALL", "st", "26S 판매율"), SR("FINISHING", "X", "ALL", "ly_st", "25S 마감 판매율")]),
    dict(text=f"27S Megagram 모델 {CNT['mega27']}개({nm27('3ADRS3171')}, {nm27('3FDRS0271')})의 중국 발주는 {n0(q(mega27, 'CHN'))}pcs입니다. 26S Megagram 모델 판매율은 {f1(SV('GRAPHIC','Megagram','ALL','st'))}%로 낮았지만 25S {nm25('3ADRG0351')}는 {f1(LY['3ADRG0351']['cl_st'])}%였습니다. "
              f"2027년 4월 27S 중국 판매율이 DR 중국 평균보다 낮으면 28S에서 이 {CNT['mega27']}개의 물량을 줄일지 정합니다.",
         ev=CE("mega27") + [QE(mega27, "CHN", "27S Megagram 모델 중국 발주(pcs)"), SR("GRAPHIC", "Megagram", "ALL", "st", "26S 판매율"), S25("3ADRG0351", "cl_st", "25S 마감 판매율")]),
    dict(text=f"27S 발주 모델 {CNT['n27']}개 중 Short Sleeve 모델은 {CNT['ss27']}개입니다. 26S Short Sleeve × Monogram Aop 모델 {CV('ALL','Short Sleeve × Monogram Aop','n')}개는 26S 판매율 {f1(CV('ALL','Short Sleeve × Monogram Aop','st'))}%였지만 27S에는 이 조합 모델이 없습니다. "
              "28S Street에 Monogram 반팔 데님 셔츠를 새로 더할지 2027년 4월 27S Short Sleeve 판매율을 보고 정합니다.",
         ev=CE("n27", "ss27") + [CR("ALL", "Short Sleeve × Monogram Aop", "n", "26S 모델 수"), CR("ALL", "Short Sleeve × Monogram Aop", "st", "26S 판매율")]),
    dict(text=f"27S 여성 크롭 모델 {CNT['wom27']}개는 모두 중국에만 발주했고 중국 발주는 {n0(q(wom27, 'CHN'))}pcs입니다. 26S 여성 크롭 모델 판매율은 {f1(AXV('gender', WOM, 'cy_st'))}%로 낮았고 25S는 {f1(AXV('gender', WOM, 'ly_cl_st'))}%로 높아 결과가 엇갈립니다. "
              "2027년 4월 27S 중국 판매율로 28S 여성 크롭 모델 수를 정합니다.",
         ev=CE("wom27") + [QE(wom27, "CHN", "27S 여성 모델 중국 발주(pcs)"), AX("gender", "WOMEN'S", "cy_st", "26S 판매율"), AX("gender", "WOMEN'S", "ly_cl_st", "25S 마감 판매율")]),
    dict(text="2027년 4월 27S 판매율로는 26S에 없던 Semi Over 핏 모델, Regular·Crop 기장 모델, Non-desizing 후가공 모델, 중국 navy·blue 컬러 비중을 확인합니다.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "여성·크롭: 26S 기장 칸이 비어 있어 품번이 3F로 시작하는 여성 모델(모두 상품명에 '크롭')로 봤습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 옮길 물량이 없으면 확대 후보도 27S 발주대로 둡니다.",
         "티몰: DR 코드는 티몰에서 원피스라, 셔츠(WS) 상위 상품 중 상품명에 牛仔(데님)가 있는 상품만 셌습니다."]
gaps = ["26S DR 모델 17개는 기장 칸이 모두 미입력이라, 크롭 판단은 상품명으로만 했습니다.",
        "25S DR 모델 19개는 그래픽 칸이 모두 미입력이라, 그래픽이 들어간 판정(Monogram Aop·Megagram)은 26S만의 결과입니다.",
        f"27S 후가공 Non-desizing 모델 {CNT['nond27']}개는 26S에 없던 값이라, 두 해 모두 낮았던 26S 후가공 X와 같은 공정인지 확인이 필요합니다.",
        "26S DR 모델은 모두 Over 핏이라, 27S Semi Over 모델 4개는 26S 판매로 판단하지 못했습니다.",
        f"티몰 데님 셔츠는 셔츠 상위 상품 중 상품명에 牛仔가 있는 {tmk['n']}개(판매량 {n0(tmk['qty'])}개)뿐이고, 여성 상품이 대부분입니다.",
        f"무신사 데님 셔츠 랭킹 상품은 {mu['n']}개, 인스타 시즌 게시물은 {ig['season_posts']}건, RED 26S 판매 기간 게시물은 {rd['season']['posts']}건뿐이라 시장 비교 대부분이 신호입니다.",
        "DR에는 중국 매장 조사(VOC) 자료가 없습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"Short Sleeve 모델의 판매율이 26S·25S 마감 두 해 모두 DR 평균보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 Short Sleeve 모델 {g0n}개부터 늘립니다.",
    f"· 확대 후보 {CNT['up']}개 — Short Sleeve {CNT['up_ss']}개와 중국 Ra-Lv4 1개이고, 그중 {CNT['up_nond']}개는 27S에 새로 적힌 Non-desizing 후가공이라 26S 후가공 X(두 해 낮음)와 같은 공정인지 확인해야 합니다.",
    f"· 물량 — 제외 후보가 {CNT['cut']}개라 옮길 물량이 없어, 27S 발주 모델의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 구성 — 27S Megagram 모델 {CNT['mega27']}개(중국 {n0(q(mega27, 'CHN'))}pcs)는 26S 판매율이 낮았지만 25S Megagram 모델은 높았으므로, 2027년 4월 27S 중국 판매율로 점검합니다.",
    f"· 지역 — 중국 27S 발주는 26S 중국 입고보다 {f1(-chn_cut)}% 적고, 한국 27S 발주의 {f1(kor_ss_pct)}%는 Short Sleeve 모델입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "up", "up_ss", "up_nond", "cut", "mega27") + [E(round(-chn_cut, 1), "중국 27S 발주가 26S 중국 입고보다 적은 비율(%)", "계산"), E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)"),
                                                                       R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"), QE(mega27, "CHN", "27S Megagram 모델 중국 발주(pcs)"),
                                                                       E(1, "확대 후보 중 중국 Ra-Lv4 모델 수", "calc.models27 (센 수)"), E(kor_ss_pct, "한국 27S 발주 중 Short Sleeve 비중(%)", "계산")])

out = dict(stem=STEM, title="DR 28S — 라벨로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question="27S Non-desizing 후가공을 28S 작업지시서에서 Desizing으로 바꿀까?", options=["X와 같은 공정이면 바꿉니다", "지금처럼 둡니다"], recommend="X와 같은 공정이면 바꿉니다", why=p5[0]["text"]),
               dict(question="28S Street에 Monogram 반팔 데님 셔츠를 신규로 더할까?", options=["2027년 4월 27S 판매율을 보고 더합니다", "더하지 않습니다"], recommend="2027년 4월 27S 판매율을 보고 더합니다", why=p5[2]["text"]),
           ],
           cut_note=dict(text=f"DR에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
