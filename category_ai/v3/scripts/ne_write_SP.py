"""12/21 새 판 SP_28S(니트 반바지) 원고 — ne_write_SM.py(우븐 반바지) · ne_write_PT.py 와 같은 출력 형식.
숫자는 review/new/SP_28S_calc.json · 팩(packs/SP_28S.json) · research/ne/gap_SP_28S.json · research/ne/tmall_SP_26S_products.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]' · 물량은 계산식(plan.moves·plan.rows) 숫자만.

SP 사정
  - 모델 수: 26S 23개 · 25S 25개 · 27S 28개(모두 발주 있음). 판정: 제외 후보 4 · 확대 후보 4 · 유지(판단 보류) 11 · 근거 없음 9 · 사양 변경·지역 재배정 0.
  - 낮은 쪽의 중심은 시즌감 Hot Summer(한여름용 냉감 원단). 26S Hot Summer 모델 5개는 기능 Cool Touch 모델 5개와 같은 묶음이고, 5개 모두 Sportive 모델이다.
    그래서 Sportive 26S 판매율(가장 낮음)은 Hot Summer 묶음의 결과로 읽는다(Sportive에서 Hot Summer를 빼면 SP 평균과 비슷).
  - 25S 마감 차이는 작다: Hot Summer 25S 마감은 전체 평균보다 2.2%p, 중국은 1.5%p 낮은 데 그치고, 한국은 25S 마감이 평균보다 높아 '엇갈림'. 문장으로 밝힌다.
  - 제외 후보 4개는 모두 Hot Summer × Double Knit(조합 효과 −0.4%p, 즉 Hot Summer 하나의 결과). 같은 조합인 27S 최대 발주 모델 3FSPA3173은
    한국 Ra-Lv3(높음)에도 해당해 유지(판단 보류) → 결정할 것에 따로 적는다. 27S Hot Summer 모델은 26S 5개에서 10개로 늘었고 그중 4개가 Wellness(26S Wellness에는 Hot Summer 없음).
  - 확대 후보 4개는 모두 한국 텍스처 Ra-Lv3 하나로만 판정. Ra-Lv3는 26S 모델 23개 중 15개가 가진 값이라 모델을 가르는 힘이 약하다 → 신호로 쓴다.
    한국 제외 물량 2,200pcs는 모두 옮기고(상한 안), 중국 제외 물량 10,434pcs는 받을 확대 후보가 없어 모두 줄인다(plan.moves 그대로).
  - 비어 있거나 이상한 자료: 중국 매장 VOC 없음(voc_chn 없음) · 27S 원사 굵기는 30S·32S·N40·21s/1·Cm30·125d처럼 단위가 섞여 26S 값(30·32·40)과 이름이 달라
    한국 두 해 높음인 원사 굵기 32가 27S 모델 0개로 셈 · 27S 후가공은 공정 약어 자유 입력, 제품 무게감은 27S 28개 중 26개가 TBA ·
    핏 칸(FIT_INFO1)에 기장 값(Dolphin·Bermuda·Capri) 섞임 · calc 에 티몰 묶음이 없어 상품 파일에서 직접 센다(中长裤 2개는 반바지가 아니라 뺌).
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_SP.py  →  analysis/new/SP_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "SP_28S", "SP"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
CY = {s["part_cd"]: s for s in CYL}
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
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
lab = lambda x, k: (x.get("labels") or {}).get(k)

# ── 팩 축(라이프스타일·기장·핏·성별) ─────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


LS = lambda v, f: AXV("lifestyle", v, f)
LSE = lambda v, f, l: AX("lifestyle", v, f, l)
LN = lambda v, f: AXV("LENGTH_NM", v, f)
LNE = lambda v, f, l: AX("LENGTH_NM", v, f, l)
FT = lambda v, f: AXV("FIT_INFO1", v, f)
FTE = lambda v, f, l: AX("FIT_INFO1", v, f, l)
GD = lambda v, f: AXV("gender", v, f)
WM = "WOMEN'S"
GDE = lambda v, f, l: AX("gender", v, f, l)

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "SP 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "SP 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
mv_ev = [R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)"), R("plan.moves.KOR.moved", "한국 확대 후보로 옮긴 물량(pcs)"), R("plan.moves.KOR.reduce", "한국 줄인 물량(pcs)"),
         R("plan.moves.KOR.to_n", "한국 물량을 받는 확대 후보 수"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)"), R("plan.moves.CHN.reduce", "중국 줄인 물량(pcs)"),
         R("plan.moves.CHN.to_n", "중국 물량을 받는 확대 후보 수")]
q = lambda ms_, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms_))

# 주요 라벨값
HS, ES, CT, R3, R2 = "Hot Summer", "Early Summer", "Cool Touch", "Ra-Lv3", "Ra-Lv2"
HSDK, BPL, BPFT, D40L = "Hot Summer × Double Knit", "Bio-Polish × Light", "Bio-Polish × French Terry", "40 × Light"
DK, FTR = "Double Knit", "French Terry"
BIG = "3FSPA3173"   # 27S 최대 발주 모델(Hot Summer × Double Knit인데 한국 Ra-Lv3로 유지)
assert max(M, key=lambda m: m["ord_kor"] + m["ord_chn"])["code"] == BIG and MM[BIG]["verdict"] == "유지(판단 보류)"

# 26S 모델 묶음(팩 스타일 표)
hs26 = [s for s in CYL if lab(s, "SLOT1_NM") == HS]
ct26 = [s for s in CYL if lab(s, "FUNCTION_G") == CT]
assert {s["part_cd"] for s in hs26} == {s["part_cd"] for s in ct26}
hs26_sp = [s for s in hs26 if lab(s, "lifestyle") == "Sportive"]
r2_26 = [s for s in CYL if lab(s, "RA") == R2]
r2_26_hs = [s for s in r2_26 if lab(s, "SLOT1_NM") == HS]
r3_26 = [s for s in CYL if lab(s, "RA") == R3]


def st_of(rows):
    so = sum(s.get("stor") or 0 for s in rows)
    return round(sum(s.get("sale") or 0 for s in rows) * 100 / so, 1) if so else None


sp_ex = [s for s in CYL if lab(s, "lifestyle") == "Sportive" and lab(s, "SLOT1_NM") != HS]
SP_EX_ST = st_of(sp_ex)
# 27S 묶음
ny_ls = Counter(m["lifestyle"] for m in M)
cut_ls = Counter(m["lifestyle"] for m in cut_m)
hs27 = [m for m in M if m["labels"].get("SLOT1_NM") == HS]
hs27_well = [m for m in hs27 if m["lifestyle"] == "Wellness"]
hs27_hold = [m for m in hs27 if m["verdict"] == "유지(판단 보류)"]
hs26_well = [s for s in hs26 if lab(s, "lifestyle") == "Wellness"]
well27 = [m for m in M if m["lifestyle"] == "Wellness"]
om27 = [m for m in M if m["lifestyle"] == "Oldmoney"]
y32_27 = [m for m in M if m["labels"].get("DENIER_YARN") == "32S"]
pw_tba27 = [m for m in M if m["labels"].get("PRDT_WEIGHT") == "TBA"]
tr27 = [m for m in M if m["labels"].get("WEAVE") == "Tricot"]
l3_27 = [s for s in NY.values() if lab(s, "LENGTH_NM") == "3 Length"]
fit_new27 = [m for m in M if m["fit"] in ("A Line", "Balloon", "Capri")]
up_r3 = [m for m in up_m if m["labels"].get("RA") == R3]
hold_r3 = [m for m in hold_m if "한국 · Ra-Lv3" in (m["KOR"].get("s_high") or [])]
D_R3 = round(SV("RA", R3, "KOR", "ly_st") - LA["KOR"], 1)
D_HS_ALL = round(LA["ALL"] - SV("SLOT1_NM", HS, "ALL", "ly_st"), 1)
D_HS_CHN = round(LA["CHN"] - SV("SLOT1_NM", HS, "CHN", "ly_st"), 1)
D_HS26 = round(A["ALL"] - SV("SLOT1_NM", HS, "ALL", "st"), 1)
big_q = {r: q([MM[BIG]], r) for r in ("KOR", "CHN")}
BIG_CHN_PCT = round(big_q["CHN"] * 100 / mv["CHN"]["total27"], 1)

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "nob": cnt.get("근거 없음", 0),
       "cut_chn": sum(1 for m in cut_m if not m["ord_kor"]), "cut_kor": sum(1 for m in cut_m if m["ord_kor"]),
       "cut_hsdk": sum(1 for m in cut_m if m["code"] in CV("ALL", HSDK, "ny_codes")), "cut_well": cut_ls.get("Wellness", 0), "cut_sp": cut_ls.get("Sportive", 0),
       "hs26": len(hs26), "hs26_sp": len(hs26_sp), "hs26_well": len(hs26_well), "hs27": len(hs27), "hs27_well": len(hs27_well), "hs27_hold": len(hs27_hold),
       "r2_26": len(r2_26), "r2_26_hs": len(r2_26_hs), "r3_26": len(r3_26), "n26": O["n26"], "sp_ex": len(sp_ex),
       "well27": len(well27), "om27": len(om27), "y32_27": len(y32_27), "pw_tba27": len(pw_tba27), "tr27": len(tr27), "l3_27": len(l3_27),
       "fit_new27": len(fit_new27), "up_r3": len(up_r3), "hold_r3": len(hold_r3),
       "up_st": sum(1 for m in up_m if m["lifestyle"] == "Street"), "up_sp": sum(1 for m in up_m if m["lifestyle"] == "Sportive")}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CNT["hs28"] = CNT["hs27"] - CNT["cut"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "nob": "근거 없음 모델 수",
      "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "cut_kor": "제외 후보 중 한국 발주가 있는 모델 수", "cut_hsdk": "제외 후보 중 Hot Summer × Double Knit 모델 수",
      "cut_well": "제외 후보 중 Wellness 모델 수", "cut_sp": "제외 후보 중 Sportive 모델 수", "hs26": "26S Hot Summer 모델 수", "hs26_sp": "26S Hot Summer 중 Sportive 모델 수",
      "hs26_well": "26S Hot Summer 중 Wellness 모델 수", "hs27": "27S Hot Summer 모델 수", "hs27_well": "27S Hot Summer 중 Wellness 모델 수",
      "hs27_hold": "27S Hot Summer 중 유지(판단 보류) 모델 수", "r2_26": "26S Ra-Lv2 모델 수", "r2_26_hs": "26S Ra-Lv2 중 Hot Summer 모델 수",
      "r3_26": "26S Ra-Lv3 모델 수", "n26": "26S SP 모델 수", "sp_ex": "26S Sportive 중 Hot Summer가 아닌 모델 수", "well27": "27S Wellness 모델 수",
      "om27": "27S Oldmoney 모델 수", "y32_27": "27S 원사 굵기가 32S로 적힌 모델 수", "pw_tba27": "27S 제품 무게감이 TBA인 모델 수", "tr27": "27S Tricot 모델 수",
      "l3_27": "27S 3 Length 모델 수", "fit_new27": "27S A Line·Balloon·Capri 핏 모델 수", "up_r3": "확대 후보 중 Ra-Lv3 모델 수", "hold_r3": "유지(판단 보류) 중 한국 Ra-Lv3 모델 수",
      "up_st": "확대 후보 중 Street 모델 수", "up_sp": "확대 후보 중 Sportive 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수", "hs28": "28S 추천에 남는 Hot Summer 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 · pack.internal.styles (센 수)") for k in ks]
SPEX_EV = E(SP_EX_ST, "26S Sportive 중 Hot Summer가 아닌 모델 판매율(%)", "pack.internal.styles.cy_all (판매 ÷ 입고 계산)")
BIG_EV = [E(big_q["KOR"], f"{BIG} 한국 27S 발주(pcs)", "calc.models27"), E(big_q["CHN"], f"{BIG} 중국 27S 발주(pcs)", "calc.models27"),
          E(BIG_CHN_PCT, f"{BIG} 중국 발주가 중국 27S 발주 전체에서 차지하는 비중(%)", "계산: models27.ord_chn ÷ plan.moves.CHN.total27")]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 니트 반바지(SP) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"전체와 중국 판매율은 25S 마감보다 조금 높았고 한국 판매율은 조금 낮았으므로, 아래에서는 라벨값마다 같은 해·같은 지역 평균과 비교했습니다. SP 모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개입니다. "
                     f"라벨 판정에 쓴 칸은 시즌감, 기능, 원사 굵기, 텍스처(Ra), 후가공, 원단 중량, 제품 무게감, 조직 {len(O['cols'])}개이고, 라이프스타일·기장·핏은 자료 묶음의 축 표에서 따로 읽었습니다.",
                ev=avg_ev + [R("own.n26", "26S SP 모델 수"), R("own.n25", "25S SP 모델 수"), R("own.n27", "27S SP 발주 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 칸 2·3개 조합, 마지막으로 라이프스타일 × 핏 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "시즌감 Hot Summer는 한여름용 냉감 원단 모델에 붙는 값이고, 텍스처(Ra)는 Ra-Lv1(매끈함)에서 숫자가 커질수록 겉면 요철이 큰 원단에 붙는 값입니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="시즌감 · 기능 · 두 해 낮음",
         text=f"시즌감 {HS} 모델 {SV('SLOT1_NM',HS,'ALL','n')}개의 26S 판매율은 전체 {f1(SV('SLOT1_NM',HS,'ALL','st'))}%로 SP 평균 {f1(A['ALL'])}%보다 {f1(D_HS26)}%p 낮았고, 한국 {f1(SV('SLOT1_NM',HS,'KOR','st'))}%, 중국 {f1(SV('SLOT1_NM',HS,'CHN','st'))}%로 두 지역 모두 평균보다 낮았습니다. "
              f"25S 마감 판매율도 전체 {f1(SV('SLOT1_NM',HS,'ALL','ly_st'))}%, 중국 {f1(SV('SLOT1_NM',HS,'CHN','ly_st'))}%로 평균보다 낮았지만, 차이는 전체 {f1(D_HS_ALL)}%p, 중국 {f1(D_HS_CHN)}%p에 그쳤습니다. "
              f"한국 {HS} 모델의 25S 마감 판매율은 {f1(SV('SLOT1_NM',HS,'KOR','ly_st'))}%로 한국 25S 마감 평균 {f1(LA['KOR'])}%보다 조금 높아 한국 판정은 '엇갈림'입니다. "
              f"26S {HS} 모델 {CNT['hs26']}개는 기능 {CT} 모델 {SV('FUNCTION_G',CT,'ALL','n')}개와 같은 모델 묶음이고, {CNT['hs26_sp']}개 모두 Sportive 모델이었습니다. 27S 발주에서 {HS} 모델은 {CNT['hs27']}개로 26S의 두 배가 됐습니다.",
         ev=[SR("SLOT1_NM", HS, "ALL", "n", "26S 모델 수"), SR("SLOT1_NM", HS, "ALL", "st", "26S 판매율"), avg_ev[0], E(D_HS26, "SP 26S 평균 − Hot Summer 26S 판매율(%p)", "계산: own.avg.ALL − own.singles.SLOT1_NM.Hot Summer.ALL.st"),
             SR("SLOT1_NM", HS, "KOR", "st", "26S 판매율"), SR("SLOT1_NM", HS, "CHN", "st", "26S 판매율"), SR("SLOT1_NM", HS, "ALL", "ly_st", "25S 마감 판매율"), SR("SLOT1_NM", HS, "CHN", "ly_st", "25S 마감 판매율"),
             E(D_HS_ALL, "전체 25S 마감 평균 − Hot Summer 25S 마감(%p)", "계산: own.ly_avg.ALL − ly_st"), E(D_HS_CHN, "중국 25S 마감 평균 − Hot Summer 25S 마감(%p)", "계산: own.ly_avg.CHN − ly_st"),
             SR("SLOT1_NM", HS, "KOR", "ly_st", "25S 마감 판매율"), avg_ev[4], SR("FUNCTION_G", CT, "ALL", "n", "26S 모델 수"), SN("SLOT1_NM", HS)] + CE("hs26", "hs26_sp", "hs27")),
    dict(tag="라이프스타일",
         text=f"라이프스타일별 26S 판매율은 Sportive {f1(LS('Sportive','cy_st'))}%, Street {f1(LS('Street','cy_st'))}%, Wellness {f1(LS('Wellness','cy_st'))}%였고, Oldmoney는 모델 {LS('Oldmoney','cy_n')}개라 신호로만 봅니다. "
              f"Sportive 모델 {LS('Sportive','cy_n')}개의 판매율은 25S 마감 {f1(LS('Sportive','ly_cl_st'))}%에서 26S {f1(LS('Sportive','cy_st'))}%로 내려가 가장 낮았지만, {HS} 모델을 뺀 Sportive 모델 {CNT['sp_ex']}개의 판매율은 {f1(SP_EX_ST)}%로 SP 평균과 비슷했습니다. "
              f"Street 판매율은 25S 마감 {f1(LS('Street','ly_cl_st'))}%에서 26S {f1(LS('Street','cy_st'))}%로, Wellness 판매율은 {f1(LS('Wellness','ly_cl_st'))}%에서 {f1(LS('Wellness','cy_st'))}%로 올랐습니다. "
              f"27S 발주 모델은 Sportive {ny_ls.get('Sportive', 0)}개, Wellness {CNT['well27']}개, Street {ny_ls.get('Street', 0)}개, Oldmoney {CNT['om27']}개이고, Wellness 모델은 26S {LS('Wellness','cy_n')}개에서 늘었습니다.",
         ev=[LSE("Sportive", "cy_st", "26S 판매율"), LSE("Street", "cy_st", "26S 판매율"), LSE("Wellness", "cy_st", "26S 판매율"), LSE("Oldmoney", "cy_n", "26S 모델 수"), LSE("Sportive", "cy_n", "26S 모델 수"),
             LSE("Sportive", "ly_cl_st", "25S 마감 판매율"), SPEX_EV, LSE("Street", "ly_cl_st", "25S 마감 판매율"), LSE("Wellness", "ly_cl_st", "25S 마감 판매율"), LSE("Wellness", "cy_n", "26S 모델 수"),
             E(ny_ls.get("Sportive", 0), "27S Sportive 모델 수", "calc.models27 (센 수)"), E(ny_ls.get("Street", 0), "27S Street 모델 수", "calc.models27 (센 수)")] + CE("sp_ex", "well27", "om27")),
    dict(tag="기장 · 성별",
         text=f"기장별 26S 판매율은 3 Length 모델 {LN('3 Length','cy_n')}개가 {f1(LN('3 Length','cy_st'))}%로 가장 높았고, 6 Length 모델 {LN('6 Length','cy_n')}개는 {f1(LN('6 Length','cy_st'))}%, Dolphin 모델 {LN('Dolphin','cy_n')}개는 {f1(LN('Dolphin','cy_st'))}%였습니다. "
              f"5 Length 모델 {LN('5 Length','cy_n')}개는 26S {f1(LN('5 Length','cy_st'))}%(한국 {f1(LN('5 Length','kor_st'))}%)로 낮았지만 25S 마감에는 {f1(LN('5 Length','ly_cl_st'))}%여서 두 해 결과가 반대입니다. "
              f"Bermuda 모델 {LN('Bermuda','cy_n')}개는 한국 판매율이 {f1(LN('Bermuda','kor_st'))}%, 중국 판매율이 {f1(LN('Bermuda','chn_st'))}%로 크게 갈렸습니다. "
              f"성별로는 WOMEN'S 모델 {GD(WM,'cy_n')}개의 26S 판매율이 {f1(GD(WM,'cy_st'))}%로 UNISEX 모델 {GD('UNISEX','cy_n')}개의 {f1(GD('UNISEX','cy_st'))}%보다 높았고, 27S에는 3 Length 모델이 {CNT['l3_27']}개, WOMEN'S 모델이 {GD(WM,'ny_n')}개입니다.",
         ev=[LNE("3 Length", "cy_n", "26S 모델 수"), LNE("3 Length", "cy_st", "26S 판매율"), LNE("6 Length", "cy_n", "26S 모델 수"), LNE("6 Length", "cy_st", "26S 판매율"), LNE("Dolphin", "cy_n", "26S 모델 수"),
             LNE("Dolphin", "cy_st", "26S 판매율"), LNE("5 Length", "cy_n", "26S 모델 수"), LNE("5 Length", "cy_st", "26S 판매율"), LNE("5 Length", "kor_st", "한국 26S 판매율"), LNE("5 Length", "ly_cl_st", "25S 마감 판매율"),
             LNE("Bermuda", "cy_n", "26S 모델 수"), LNE("Bermuda", "kor_st", "한국 26S 판매율"), LNE("Bermuda", "chn_st", "중국 26S 판매율"), GDE("WOMEN'S", "cy_n", "26S 모델 수"), GDE("WOMEN'S", "cy_st", "26S 판매율"),
             GDE("UNISEX", "cy_n", "26S 모델 수"), GDE("UNISEX", "cy_st", "26S 판매율"), GDE("WOMEN'S", "ny_n", "27S 모델 수")] + CE("l3_27")),
    dict(tag="텍스처(Ra) · 한국 두 해 높음",
         text=f"한국 텍스처 {R3} 모델 {SV('RA',R3,'KOR','n')}개의 한국 판매율은 26S {f1(SV('RA',R3,'KOR','st'))}%, 25S 마감 {f1(SV('RA',R3,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. 다만 25S 마감 판매율은 한국 25S 마감 평균 {f1(LA['KOR'])}%보다 {f1(D_R3)}%p 높은 수준이고, "
              f"{R3}는 26S 모델 {CNT['n26']}개 중 {CNT['r3_26']}개가 가진 값이라 모델을 가르는 힘이 약합니다. 중국 {R3} 판매율은 {f1(SV('RA',R3,'CHN','st'))}%로 중국 평균과 비슷했습니다. "
              f"{R2} 모델 {CNT['r2_26']}개의 26S 판매율은 {f1(SV('RA',R2,'ALL','st'))}%로 낮았지만(26S만) {CNT['r2_26_hs']}개가 {HS} 모델이라 {HS} 결과와 겹칩니다. 27S에는 {R3} 모델이 {O['singles']['RA'][R3]['ny_n']}개, {R2} 모델이 {O['singles']['RA'][R2]['ny_n']}개 있습니다.",
         ev=[SR("RA", R3, "KOR", "n", "26S 모델 수"), SR("RA", R3, "KOR", "st", "26S 판매율"), SR("RA", R3, "KOR", "ly_st", "25S 마감 판매율"), avg_ev[4],
             E(D_R3, "한국 Ra-Lv3 25S 마감 − 한국 25S 마감 평균(%p)", "계산: own.singles.RA.Ra-Lv3.KOR.ly_st − own.ly_avg.KOR"), SR("RA", R3, "CHN", "st", "26S 판매율"), SR("RA", R2, "ALL", "st", "26S 판매율"),
             SN("RA", R3), SN("RA", R2)] + CE("n26", "r3_26", "r2_26", "r2_26_hs")),
    dict(tag="원사 굵기 · 원단 중량 · 제품 무게감",
         text=f"한국 원사 굵기 32 모델 {SV('DENIER_YARN','32','KOR','n')}개의 판매율은 26S {f1(SV('DENIER_YARN','32','KOR','st'))}%, 25S 마감 {f1(SV('DENIER_YARN','32','KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. 그런데 27S 원사 굵기 칸은 32S처럼 단위를 붙여 적어, 26S 값 32와 같은 이름인 27S 모델은 {O['singles']['DENIER_YARN']['32']['ny_n']}개이고 32S로 적힌 모델은 {CNT['y32_27']}개입니다. "
              f"중국 원사 굵기 40 모델은 26S {f1(SV('DENIER_YARN','40','CHN','st'))}%, 25S 마감 {f1(SV('DENIER_YARN','40','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았습니다. "
              f"원단 중량 300 모델은 전체 26S {f1(SV('FB_WEIGHT','300','ALL','st'))}%, 25S 마감 {f1(SV('FB_WEIGHT','300','ALL','ly_st'))}%, 중국 26S {f1(SV('FB_WEIGHT','300','CHN','st'))}%로 두 해 모두 평균보다 낮았고, 27S에는 {O['singles']['FB_WEIGHT']['300']['ny_n']}개 있습니다. "
              f"제품 무게감 Mid 모델도 26S {f1(SV('PRDT_WEIGHT','Mid','ALL','st'))}%로 낮았지만, 27S 제품 무게감 칸은 {CNT['n27']}개 중 {CNT['pw_tba27']}개가 TBA라 27S 모델에 적용하지 못했습니다.",
         ev=[SR("DENIER_YARN", "32", "KOR", "n", "26S 모델 수"), SR("DENIER_YARN", "32", "KOR", "st", "26S 판매율"), SR("DENIER_YARN", "32", "KOR", "ly_st", "25S 마감 판매율"), SN("DENIER_YARN", "32"),
             SR("DENIER_YARN", "40", "CHN", "st", "26S 판매율"), SR("DENIER_YARN", "40", "CHN", "ly_st", "25S 마감 판매율"), SR("FB_WEIGHT", "300", "ALL", "st", "26S 판매율"), SR("FB_WEIGHT", "300", "ALL", "ly_st", "25S 마감 판매율"),
             SR("FB_WEIGHT", "300", "CHN", "st", "26S 판매율"), SN("FB_WEIGHT", "300"), SR("PRDT_WEIGHT", "Mid", "ALL", "st", "26S 판매율")] + CE("y32_27", "n27", "pw_tba27")),
    dict(tag="조직 · 후가공",
         text=f"조직별 26S 판매율은 {DK} 모델 {SV('WEAVE',DK,'ALL','n')}개가 {f1(SV('WEAVE',DK,'ALL','st'))}%(25S 마감 {f1(SV('WEAVE',DK,'ALL','ly_st'))}%), {FTR} 모델 {SV('WEAVE',FTR,'ALL','n')}개가 {f1(SV('WEAVE',FTR,'ALL','st'))}%(25S 마감 {f1(SV('WEAVE',FTR,'ALL','ly_st'))}%)였지만, 두 값 모두 SP 평균과 5%p 넘게 차이 나지 않았습니다. "
              f"후가공 Bio-Polish 모델의 중국 판매율은 26S {f1(SV('FINISHING','Bio-Polish','CHN','st'))}%, 25S 마감 {f1(SV('FINISHING','Bio-Polish','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았지만, 27S 후가공 칸은 공정 약어를 이어 적은 값이라 Bio-Polish로 적힌 27S 모델은 {O['singles']['FINISHING']['Bio-Polish']['ny_n']}개입니다. "
              f"27S에는 26S에 없던 Tricot 조직 모델이 {CNT['tr27']}개 들어갔습니다.",
         ev=[SR("WEAVE", DK, "ALL", "n", "26S 모델 수"), SR("WEAVE", DK, "ALL", "st", "26S 판매율"), SR("WEAVE", DK, "ALL", "ly_st", "25S 마감 판매율"), SR("WEAVE", FTR, "ALL", "n", "26S 모델 수"),
             SR("WEAVE", FTR, "ALL", "st", "26S 판매율"), SR("WEAVE", FTR, "ALL", "ly_st", "25S 마감 판매율"), SR("FINISHING", "Bio-Polish", "CHN", "st", "26S 판매율"), SR("FINISHING", "Bio-Polish", "CHN", "ly_st", "25S 마감 판매율"),
             SN("FINISHING", "Bio-Polish")] + CE("tr27")),
]

combos = [
    dict(tag="전체 낮음 · 제외 후보의 조합",
         text=f"두 해 모두 평균보다 낮았던 조합 가운데 27S 모델이 있는 조합은 {HSDK} 하나입니다. 이 조합 모델 {CV('ALL',HSDK,'n')}개의 전체 판매율은 26S {f1(CV('ALL',HSDK,'st'))}%, 25S 마감 {f1(CV('ALL',HSDK,'ly_st'))}%였고, 입고가 가장 많은 모델을 빼도 26S {f1(CV('ALL',HSDK,'ex_top_st'))}%였습니다. "
              f"27S에는 이 조합 모델이 {CV('ALL',HSDK,'ny_n')}개 있고, 그중 {CNT['cut_hsdk']}개가 제외 후보입니다. 나머지 1개인 {nm27(BIG)}는 한국 {R3}(높음)에도 해당해 유지(판단 보류)로 남았습니다.",
         ev=[CR("ALL", HSDK, "n", "26S 모델 수"), CR("ALL", HSDK, "st", "26S 판매율"), CR("ALL", HSDK, "ly_st", "25S 마감 판매율"), CR("ALL", HSDK, "ex_top_st", "입고 1위 뺀 26S 판매율"),
             CR("ALL", HSDK, "ny_n", "27S 발주 모델 수"), E(1, "제외되지 않은 조합 모델 수", "calc.own.combos.ALL.ny_codes − 제외 후보")] + CE("cut_hsdk")),
    dict(tag="전체·중국 낮음 · 27S 모델 없음",
         text=f"{BPL} 모델 {CV('ALL',BPL,'n')}개는 전체 판매율이 26S {f1(CV('ALL',BPL,'st'))}%, 25S 마감 {f1(CV('ALL',BPL,'ly_st'))}%로 두 해 모두 평균보다 확실히 낮았고, 중국에서도 26S {f1(CV('CHN',BPL,'st'))}%, 25S 마감 {f1(CV('CHN',BPL,'ly_st'))}%였습니다. "
              f"중국 {D40L} 모델 {CV('CHN',D40L,'n')}개도 26S {f1(CV('CHN',D40L,'st'))}%, 25S 마감 {f1(CV('CHN',D40L,'ly_st'))}%로 두 해 모두 낮았습니다. "
              f"그러나 27S 후가공·제품 무게감 칸에는 Bio-Polish·Light로 적힌 모델이 없어, 두 조합에 해당하는 27S 모델은 0개로 셉니다.",
         ev=[CR("ALL", BPL, "n", "26S 모델 수"), CR("ALL", BPL, "st", "26S 판매율"), CR("ALL", BPL, "ly_st", "25S 마감 판매율"), CR("CHN", BPL, "st", "26S 판매율"), CR("CHN", BPL, "ly_st", "25S 마감 판매율"),
             CR("CHN", D40L, "n", "26S 모델 수"), CR("CHN", D40L, "st", "26S 판매율"), CR("CHN", D40L, "ly_st", "25S 마감 판매율"), CR("ALL", BPL, "ny_n", "27S 발주 모델 수")]),
    dict(tag="중국 낮음 · 1위 모델 영향",
         text=f"중국 {BPFT} 모델 {CV('CHN',BPFT,'n')}개의 중국 판매율은 26S {f1(CV('CHN',BPFT,'st'))}%, 25S 마감 {f1(CV('CHN',BPFT,'ly_st'))}%였는데, 25S 마감 판매율은 중국 25S 마감 평균 {f1(LA['CHN'])}%와 거의 같았습니다. "
              f"중국 입고가 가장 많은 모델을 빼면 26S 판매율은 {f1(CV('CHN',BPFT,'ex_top_st'))}%로 더 낮아집니다. 27S에는 이 조합으로 적힌 모델이 없습니다.",
         ev=[CR("CHN", BPFT, "n", "26S 모델 수"), CR("CHN", BPFT, "st", "26S 판매율"), CR("CHN", BPFT, "ly_st", "25S 마감 판매율"), avg_ev[5], CR("CHN", BPFT, "ex_top_st", "입고 1위 뺀 26S 판매율")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{RN_[reg]} · {name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="Hot Summer 하나의 결과",
         text=f"전체 {HSDK} 모델의 26S 판매율은 {f1(CV('ALL',HSDK,'st'))}%로, {HS}와 {DK}를 따로 본 차이를 더해 예상한 {f1(CV('ALL',HSDK,'expect'))}%와 거의 같았습니다(차이 {f1(abs(CV('ALL',HSDK,'effect')))}%p). "
              f"{DK} 모델 전체의 26S 판매율은 {f1(SV('WEAVE',DK,'ALL','st'))}%로 오히려 평균보다 높았으므로, 이 조합의 낮은 판매율은 {DK} 원단이 아니라 {HS} 냉감 원단의 결과로 봅니다.",
         ev=[CR("ALL", HSDK, "st", "26S 판매율"), CR("ALL", HSDK, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", HSDK), SR("WEAVE", DK, "ALL", "st", "26S 판매율")]),
    dict(tag="함께 쓰면 더 낮음",
         text=f"반대로 전체 {BPL} 모델 {CV('ALL',BPL,'n')}개의 26S 판매율은 {f1(CV('ALL',BPL,'st'))}%로, 단독 값으로 예상한 {f1(CV('ALL',BPL,'expect'))}%보다 {f1(-CV('ALL',BPL,'effect'))}%p 낮았습니다. "
              f"후가공 Bio-Polish와 제품 무게감 Light를 함께 쓴 모델은 각각 따로 쓴 모델보다 판매율이 더 낮았습니다.",
         ev=[CR("ALL", BPL, "n", "26S 모델 수"), CR("ALL", BPL, "st", "26S 판매율"), CR("ALL", BPL, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", BPL)]),
]
SLC = "Sportive × Loose"
sl = O["cells"][SLC]
sl_hs = next(x for x in sl["spec"] if x["val"] == HS and x["region"] == "KOR")
sl_r2c = next(x for x in sl["spec"] if x["val"] == R2 and x["region"] == "CHN")
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. {SLC} 모델 {sl['n']}개의 26S 판매율은 전체 {f1(sl['st']['ALL'])}%, 한국 {f1(sl['st']['KOR'])}%, 중국 {f1(sl['st']['CHN'])}%였습니다. "
                       f"이 칸 안에서 한국 {HS} 모델 {sl_hs['n']}개의 한국 판매율은 {f1(sl_hs['st'])}%로 칸 평균 {f1(sl_hs['cell_st'])}%보다 낮았고, 중국 {R2} 모델 {sl_r2c['n']}개는 {f1(sl_r2c['st'])}%로 높았지만 모델이 적어 신호로만 봅니다. "
                       f"27S 발주 모델은 {SLC}가 {sl['ny_n']}개입니다.",
                  ev=[R(f"own.cells.{SLC}.n", f"{SLC} 26S 모델 수"), R(f"own.cells.{SLC}.st.ALL", f"{SLC} 전체 26S 판매율"), R(f"own.cells.{SLC}.st.KOR", f"{SLC} 한국 26S 판매율"), R(f"own.cells.{SLC}.st.CHN", f"{SLC} 중국 26S 판매율"),
                      E(sl_hs["n"], "칸 안 한국 Hot Summer 모델 수", f"calc.own.cells.{SLC}.spec"), E(sl_hs["st"], "칸 안 한국 Hot Summer 판매율", f"calc.own.cells.{SLC}.spec"),
                      E(sl_hs["cell_st"], "칸 한국 판매율", f"calc.own.cells.{SLC}.spec"), E(sl_r2c["n"], "칸 안 중국 Ra-Lv2 모델 수", f"calc.own.cells.{SLC}.spec"),
                      E(sl_r2c["st"], "칸 안 중국 Ra-Lv2 판매율", f"calc.own.cells.{SLC}.spec"), R(f"own.cells.{SLC}.ny_n", f"{SLC} 27S 모델 수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 묶음이 없어 상품 파일에서 직접 센다. 中长裤(무릎 아래 팬츠)는 반바지가 아니라 뺀다.
TMF = "research/ne/tmall_SP_26S_products.json"
_tm_all = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
_long = re.compile(r"中长裤|长裤")
TMR = [r for r in _tm_all if not _long.search(r.get("product_name") or "")]
TM_EX = len(_tm_all) - len(TMR)
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"타이트": r"紧身|骑行|修身", "하이": r"高腰", "운동": r"运动|训练|健身|瑜伽|跑步", "여유": r"宽松|阔腿", "기능": r"速干|凉感|冰丝|芯吸|吸湿",
       "니트": r"针织", "테리": r"毛圈", "5부": r"五分", "구기": r"足球|篮球|球迷"}
TKN = {"타이트": "몸에 붙는 핏(紧身·骑行·修身)", "하이": "하이웨이스트(高腰)", "운동": "운동(运动·训练·瑜伽)", "여유": "여유 핏(宽松·阔腿)", "기능": "냉감·속건(速干·凉感·冰丝)",
       "니트": "니트(针织)", "테리": "테리(毛圈)", "5부": "5부(五分)", "구기": "축구·농구(足球·篮球)"}
TK = {}
for k, rx in TKW.items():
    mm = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm)
    TK[k] = dict(n=len(mm), n_pct=round(len(mm) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round((qq / len(mm)) / TM_PER * 100) if mm else None,
                 top=[dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"]) for r in sorted(mm, key=lambda r: -r["sale_qty"])[:3]])
TMREF = f"{TMF} (MLB·中长裤 제외 계산)"
TE = lambda k, f, lb: E(TK[k][f], f"티몰 {TKN[k]} · {lb}", TMREF)
tm1 = max(TMR, key=lambda r: r["sale_qty"])
assert "紧身" in tm1["product_name"], tm1
tm_loose = TK["여유"]["top"][0]

mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
rl = MK["red"]["latest"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
D_ = mu["design"]
gax = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
len_g, des_g, fit_g, mat_g = gax["len"], gax["design"], gax["fit"], gax["mat"]
CW = PK["market"]["competitors"]["all_product_weighted"]
GE = lambda v, label, path: E(v, label, "gap." + path)
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
FN27 = G["dna_sum"]["function_pct"]["27S"]
p2 = [
    dict(src="티몰", title="중국 티몰은 몸에 붙는 하이웨이스트 쇼츠의 상품당 판매량이 평균의 두 배를 넘었고, 5부 기장 반바지는 적었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 니트 반바지 신상 판매량 상위 상품을 받아 무릎 아래 팬츠(中长裤) {TM_EX}개를 빼고 {n0(len(TMR))}개를 상품명 키워드로 나눴습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"몸에 붙는 핏(紧身·骑行·修身) {TK['타이트']['per_vs_all']}, 하이웨이스트(高腰) {TK['하이']['per_vs_all']}, 운동(运动·训练·瑜伽) {TK['운동']['per_vs_all']}이었습니다. "
             f"반면 냉감·속건(速干·凉感·冰丝) {TK['기능']['per_vs_all']}, 여유 핏(宽松·阔腿) {TK['여유']['per_vs_all']}, 니트(针织) {TK['니트']['per_vs_all']}, 테리(毛圈) {TK['테리']['per_vs_all']}, 5부(五分) {TK['5부']['per_vs_all']}는 평균보다 적었습니다. "
             f"몸에 붙는 핏 키워드 상품은 상품 수의 {f1(TK['타이트']['n_pct'])}%, 판매량의 {f1(TK['타이트']['qty_pct'])}%였고, 판매량이 가장 많은 상품도 {tm1['brand']} 여성 하이웨이스트 타이트 쇼츠(女士运动高腰紧身短裤, {n0(tm1['sale_qty'])}개)였습니다. "
             f"여유 핏 상품 중에서는 {tm_loose['brand']} 남성 여유 핏 운동 쇼츠(宽松运动休闲短裤, {n0(tm_loose['qty'])}개)가 가장 많이 팔렸습니다.",
         compare=f"티몰에서 5부 기장 반바지의 상품당 판매량이 평균의 절반 수준이었던 결과는 MLB 26S 5 Length 모델 판매율({f1(LN('5 Length','cy_st'))}%)이 낮았던 결과와 같습니다. 냉감·속건 상품이 평균보다 적게 팔린 결과도 MLB {HS} 모델 판매율이 낮았던 결과와 같은 방향입니다. "
                 f"반면 티몰에서 가장 많이 팔린 몸에 붙는 하이웨이스트 쇼츠는 MLB 27S 발주에 없는 모양이라, 자사 판매로 확인할 근거가 없습니다.",
         use="28S 중국 배정 모델은 5부 기장과 Hot Summer 냉감 원단을 늘리지 않습니다. 몸에 붙는 하이웨이스트 쇼츠는 시장 추가 계산에 티몰이 아직 들어가지 않아, 27S 중국 판매를 본 뒤 시험 여부를 정합니다.",
         ev=[E(TM_EX, "티몰에서 뺀 中长裤 상품 수", TMREF), E(len(TMR), "티몰 반바지 상품 수(MLB·中长裤 제외)", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("타이트", "하이", "운동", "기능", "여유", "니트", "테리", "5부")] +
            [TE("타이트", "n_pct", "상품 수 비중(%)"), TE("타이트", "qty_pct", "판매량 비중(%)"), E(tm1["sale_qty"], f"티몰 판매량 최다 상품 {tm1['brand']} 판매량", TMREF), E(tm_loose["qty"], f"티몰 {tm_loose['brand']} 여유 핏 쇼츠 판매량", TMREF)],
         imgs=[dict(name=tm1["product_name"], brand=tm1["brand"], qty=tm1["sale_qty"], img=tm1.get("main_img_url"), id=tm1["prdt_id"]), tm_loose],
         verdict={"시즌감": "같음", "Sportive": "다름", "기장": "같음", "핏": "다름", "텍스처": "자료 없음"}),
    dict(src="무신사", title="무신사 랭킹에서 lounge shorts의 랭킹 점수가 bermuda shorts보다 높았습니다",
         saw=f"무신사 반바지 랭킹 상품 {mu['n']}개(8/6~8/27, 26S 판매 기간 중 4주) 중 bermuda shorts는 {f1(D_['bermuda shorts']['pct'])}%, lounge shorts는 {f1(D_['lounge shorts']['pct'])}%였습니다. "
             f"랭킹 점수 가운데값은 lounge shorts {D_['lounge shorts']['pts_med']:.1f}점, bermuda shorts {D_['bermuda shorts']['pts_med']:.1f}점이었고, 가격 가운데값은 각각 {n0(D_['lounge shorts']['price_med'])}원, {n0(D_['bermuda shorts']['price_med'])}원이었습니다.",
         compare=f"무신사에서는 bermuda shorts 상품이 많았지만 랭킹 점수는 lounge shorts가 높았습니다. MLB 한국 Bermuda 모델 판매율({f1(LN('Bermuda','kor_st'))}%)은 한국 평균보다 높았는데 모델이 {LN('Bermuda','cy_n')}개뿐이고, 무신사 점수와도 방향이 달라 한국 Bermuda 결과는 신호로 봅니다.",
         use="28S 한국 Bermuda 확대 후보의 물량은 2027년 4월 27S 한국 판매율을 본 뒤 확정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.bermuda shorts.pct", "bermuda shorts 비중(%)"), R("market.musinsa.design.lounge shorts.pct", "lounge shorts 비중(%)"),
             R("market.musinsa.design.lounge shorts.pts_med", "lounge shorts 랭킹 점수 가운데값"), R("market.musinsa.design.bermuda shorts.pts_med", "bermuda shorts 랭킹 점수 가운데값"),
             R("market.musinsa.design.lounge shorts.price_med", "lounge shorts 가격 가운데값(원)"), R("market.musinsa.design.bermuda shorts.price_med", "bermuda shorts 가격 가운데값(원)"),
             E(4, "무신사 반영 주수", "pack.meta.limits")],
         verdict={"Bermuda": "다름"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈와 기장 이야기가 많았고, 낮은 평점 후기에는 기장이 너무 짧다는 불만이 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 기장 {f1(rv['기장']['mention_pct'])}%, 촉감·소재 {f1(rv['촉감·소재']['mention_pct'])}%, 색상 {f1(rv['색상']['mention_pct'])}% 순이었습니다. "
             f"기장 후기 중 평점이 낮은 후기는 {rv['기장']['low_grade_n']}건이었고, '바지 길이가 짧아 속바지를 입고 착용한다', '너무 짧아서 처음에 당황했다'는 여성 반바지 후기가 있었습니다. 촉감·소재 후기의 평균 평점은 {rv['촉감·소재']['avg_grade']}점이었습니다.",
         compare=f"기장이 짧다는 불만은 27S에 3 Length 모델이 {CNT['l3_27']}개로 늘어난 MLB 구성에서 확인할 점입니다. 후기 표본이 작아 신호로 봅니다.",
         use="28S 품평에서 여성 3 Length 모델의 기장과 이너(속바지) 유무를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["촉감·소재"]["mention_pct"], "촉감·소재 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["기장"]["low_grade_n"], "기장 낮은 평점 후기 수", "calc.market.musinsa.reviews"), E(rv["촉감·소재"]["avg_grade"], "촉감·소재 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"기장": "확인 필요"}),
    dict(src="경쟁사", title="경쟁사 니트 반바지는 lounge shorts가 대부분이고, 허벅지 기장이 무릎 기장보다 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 반바지 상품 {n0(br['n'])}개를 사진 라벨로 나누면 디자인은 lounge shorts가 {des_g['lounge shorts']['mkt']['경쟁사']}%였고, 기장은 미드(허벅지) {len_g['미드(허벅지)']['mkt']['경쟁사']}%, 롱(무릎+) {len_g['롱(무릎+)']['mkt']['경쟁사']}%였습니다. "
             f"핏은 여유 핏 {fit_g['여유(세미오버+)']['mkt']['경쟁사']}%, 레귤러 핏 {fit_g['레귤러']['mkt']['경쟁사']}%였고, 상품명에 기능(쿨·드라이·UV)을 적은 상품은 {f1(br['kw'][BK('기능')]['pct'])}%뿐이었습니다.",
         compare=f"MLB 28S 기본 구성은 미드(허벅지) 기장이 {len_g['미드(허벅지)']['mlb28']}%, 롱(무릎+) 기장이 {len_g['롱(무릎+)']['mlb28']}%로 경쟁사보다 무릎 기장이 많습니다. MLB 26S 판매율이 가장 높았던 기장도 3 Length라, 허벅지 기장이 많은 경쟁사 구성과 같은 방향입니다. "
                 f"반면 MLB 27S 발주 모델의 {FN27}%는 기능이 있는 모델이라 경쟁사와 다릅니다. 경쟁사 카탈로그는 지금(2026년 11월) 파는 상품이라 26S 당시 구성과 다를 수 있습니다.",
         use="경쟁사 기장 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 기장 비중은 27S 판매율을 보고 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(des_g["lounge shorts"]["mkt"]["경쟁사"], "경쟁사 lounge shorts 비중(%)", "axes.design.lounge shorts.mkt.경쟁사"),
             GE(len_g["미드(허벅지)"]["mkt"]["경쟁사"], "경쟁사 미드(허벅지) 비중(%)", "axes.len.미드(허벅지).mkt.경쟁사"), GE(len_g["롱(무릎+)"]["mkt"]["경쟁사"], "경쟁사 롱(무릎+) 비중(%)", "axes.len.롱(무릎+).mkt.경쟁사"),
             GE(fit_g["여유(세미오버+)"]["mkt"]["경쟁사"], "경쟁사 여유 핏 비중(%)", "axes.fit.여유.mkt.경쟁사"), GE(fit_g["레귤러"]["mkt"]["경쟁사"], "경쟁사 레귤러 핏 비중(%)", "axes.fit.레귤러.mkt.경쟁사"),
             R(f"market.brands.kw.{BK('기능')}.pct", "경쟁사 기능 키워드 상품 비중(%)"), GE(len_g["미드(허벅지)"]["mlb28"], "MLB 28S 미드(허벅지) 모델 비중(%)", "axes.len.미드(허벅지).mlb28"),
             GE(len_g["롱(무릎+)"]["mlb28"], "MLB 28S 롱(무릎+) 모델 비중(%)", "axes.len.롱(무릎+).mlb28"), E(FN27, "MLB 27S 기능 있는 모델 비중(%)", "gap.dna_sum.function_pct.27S"),
             E(2026, "카탈로그 수집 연도", "pack.meta.limits"), E(11, "카탈로그 수집 월", "pack.meta.limits")],
         verdict={"기장": "같음", "핏": "같음", "시즌감": "자료 없음"}),
    dict(src="인스타", title="인스타 착장 게시물의 니트 반바지는 허벅지 기장의 여유 핏 lounge shorts가 대부분이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 lounge shorts는 {f1(ig['design']['dist']['lounge shorts'])}%, Dolphin Shorts는 {f1(ig['design']['dist']['Dolphin Shorts'])}%였습니다. "
             f"기장 라벨 게시물 {ig['len']['labeled_posts']}건 중 미드(허벅지) 기장은 {f1(ig['len']['dist']['미드(허벅지)'])}%, 핏 라벨 게시물 {ig['fit']['labeled_posts']}건 중 여유 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다. "
             f"패턴 라벨 게시물 {ig['pattern']['labeled_posts']}건에서는 stripe가 {f1(ig['pattern']['dist']['stripe'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타에서 허벅지 기장이 대부분이었던 결과는 MLB 26S 3 Length 모델 판매율({f1(LN('3 Length','cy_st'))}%)이 가장 높았던 결과와 같습니다. 여유 핏 게시물이 많은 결과도 MLB 26S Loose 핏 판매율({f1(FT('Loose','cy_st'))}%)이 Comfortable 핏({f1(FT('Comfortable','cy_st'))}%)보다 높았던 결과와 같습니다. "
                 f"stripe 게시물이 많았지만 MLB 28S 기본 구성의 stripe 모델은 {gax['pattern']['stripe']['mlb28_n']}개입니다.",
         use="28S 허벅지 기장 모델은 27S 구성대로 두고, Street·Oldmoney의 시장 추가 모델은 허벅지 기장으로 시험합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.lounge shorts", "lounge shorts 비중(%)"),
             R("market.insta.design.dist.Dolphin Shorts", "Dolphin Shorts 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.미드(허벅지)", "미드(허벅지) 비중(%)"),
             R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.pattern.labeled_posts", "패턴 라벨 게시물 수"),
             R("market.insta.pattern.dist.stripe", "stripe 비중(%)"), LNE("3 Length", "cy_st", "26S 판매율"), FTE("Loose", "cy_st", "26S 판매율"), FTE("Comfortable", "cy_st", "26S 판매율"),
             GE(gax["pattern"]["stripe"]["mlb28_n"], "MLB 28S stripe 모델 수", "axes.pattern.stripe.mlb28_n")],
         verdict={"기장": "같음", "핏": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 여유 핏이 대부분이었고, 26S 끝에는 Basketball Shorts 게시물도 많았습니다",
         saw=f"26S 판매 기간 끝(8/13~8/29) RED 니트 반바지 착장 게시물 {rd['posts']}건 중 lounge shorts는 {f1(rd['design']['dist']['lounge shorts'])}%, Basketball Shorts는 {f1(rd['design']['dist']['Basketball Shorts'])}%였고, 여유 핏은 {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다. "
             f"소재 라벨 게시물 {rd['mat']['labeled_posts']}건 중 jersey는 {f1(rd['mat']['dist']['jersey'])}%였습니다. 9월 이후 게시물 {rl['posts']}건에서는 lounge shorts가 {f1(rl['design']['dist']['lounge shorts'])}%였고, 컬러는 grey가 {f1(rl['color']['dist']['grey'])}%였습니다.",
         compare=f"RED에서 Basketball Shorts 게시물이 많았던 결과는 MLB 28S 기본 구성에 Basketball Shorts 모델이 없는 구성과 다릅니다. 다만 26S 시즌 게시물이 {rd['posts']}건이라 신호로 봅니다.",
         use="Sportive·Street 시장 추가 모델 중 일부는 Basketball Shorts로 시험하고, 기본 구성은 27S 중국 판매율을 본 뒤 정합니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.design.dist.lounge shorts", "lounge shorts 비중(%)"), R("market.red.season.design.dist.Basketball Shorts", "Basketball Shorts 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.red.season.mat.labeled_posts", "소재 라벨 게시물 수"), R("market.red.season.mat.dist.jersey", "jersey 비중(%)"),
             R("market.red.latest.posts", "RED 9월 이후 게시물 수"), R("market.red.latest.design.dist.lounge shorts", "9월 이후 lounge shorts 비중(%)"), R("market.red.latest.color.dist.grey", "9월 이후 grey 비중(%)")],
         verdict={"핏": "같음", "기장": "같음", "Sportive": "확인 필요"}),
    dict(src="중국 VOC", title="중국 매장 조사 자료에 니트 반바지 응답이 없습니다",
         saw="중국 지사 매장 조사 자료에는 니트 반바지(SP) 응답이 없어, 중국 고객 평가는 비교하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 RED 게시물로만 확인했습니다.",
         use="28S 판단에는 쓰지 않습니다. 27S 판매 기간 매장 조사에 반바지가 들어오면 다시 비교합니다.",
         ev=[], nocheck=True, verdict={}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="시즌감", claim=f"시즌감 {HS}(한여름용 냉감) 니트 반바지는 판매율이 낮다", own="전체·중국 두 해 낮음(25S 마감 차이는 작음), 한국은 엇갈림",
         action=f"{HSDK}에만 해당하는 27S 모델 {CNT['cut']}개를 28S 추천에서 뺌"),
    dict(key="Sportive", claim="Sportive 니트 반바지는 판매율이 낮다", own=f"26S 가장 낮음, 25S 마감은 평균보다 높음(26S Hot Summer 모델 {CNT['hs26']}개가 모두 Sportive)",
         action=f"27S Sportive 모델 {ny_ls.get('Sportive', 0)}개 중 Hot Summer × Double Knit {CNT['cut_sp']}개만 뺌"),
    dict(key="기장", claim="허벅지 기장(3 Length) 니트 반바지가 잘 팔린다", own=f"26S 3 Length 가장 높음(모델 {LN('3 Length','cy_n')}개), 5 Length는 두 해 반대",
         action=f"27S 3 Length 모델 {CNT['l3_27']}개를 27S 발주대로 두고, 시장 추가 모델 일부를 허벅지 기장으로 시험"),
    dict(key="핏", claim="여유 핏(Loose) 니트 반바지가 잘 팔린다", own="26S Loose가 Comfortable보다 높음, 25S 마감은 반대", action="핏 구성은 27S 발주대로 두고 시장 추가 모델은 Loose로 시험"),
    dict(key="텍스처", claim=f"한국은 텍스처 {R3} 모델의 판매율이 높다", own="한국 두 해 높음, 다만 26S 모델 대부분이 가진 값", action=f"한국 확대 후보 {CNT['up']}개의 물량을 27S 발주의 50%까지 늘림"),
    dict(key="Bermuda", claim="한국 Bermuda 니트 반바지는 판매율이 높다", own=f"한국 26S 높음(모델 {LN('Bermuda','cy_n')}개), 중국은 낮음", action="한국 Bermuda 확대 후보 물량은 27S 판매율을 본 뒤 확정"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 니트 반바지 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 발주한 모든 지역에서 판매율이 낮은 조합·라벨값에만 해당하는 모델 {CNT['cut']}개는 제외 후보이고, 판매율이 높은 라벨값에만 해당하는 모델 {CNT['up']}개는 확대 후보입니다. "
                     f"높은 값과 낮은 값에 함께 해당하는 유지(판단 보류) {CNT['hold']}개와 근거 없음 {CNT['nob']}개는 27S 발주대로 둡니다. 사양 변경·지역 재배정 판정 모델은 없습니다. "
                     f"제외 후보 {CNT['cut']}개는 모두 {HSDK} 모델이고 Wellness {CNT['cut_well']}개, Sportive {CNT['cut_sp']}개입니다. 27S {HS} 모델 {CNT['hs27']}개 중 {CNT['hs27_hold']}개는 유지(판단 보류)로 남았습니다.",
                ev=CE("n27", "cut", "up", "hold", "nob", "cut_well", "cut_sp", "hs27", "hs27_hold"))
p4_qty = dict(text=f"제외 후보 {CNT['cut']}개의 27S 발주는 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs입니다. 한국 물량은 한국 확대 후보 {mv['KOR']['to_n']}개에 27S 발주 비율대로 나눴고, 모델마다 27S 발주의 50%까지만 늘리는 상한 안에서 {n0(mv['KOR']['moved'])}pcs를 모두 옮겼습니다. "
                   f"중국에는 확대 후보가 {mv['CHN']['to_n']}개라 옮겨 받을 모델이 없어, 중국 제외 물량 {n0(mv['CHN']['reduce'])}pcs를 모두 줄였습니다. "
                   f"그래서 시장 추가 모델을 더하기 전 28S 물량은 한국 {n0(mv['KOR']['total27'])}pcs 그대로, 중국은 {n0(mv['CHN']['total27'])}pcs에서 {n0(TOTC)}pcs로 바뀝니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=CE("cut") + mv_ev + qty_ev)

# ── 28S 추천 상품(확대 후보는 한국 Ra-Lv3 하나로 판정 → 라이프스타일로 나눠 묶음) ──
ROWS = PL["rows"]
GDEF = [("Street", "한국 텍스처 Ra-Lv3 · Street"), ("Sportive", "한국 텍스처 Ra-Lv3 · Sportive")]


def ev26_of(ls):
    return [cd for cd, s in CY.items() if lab(s, "RA") == R3 and lab(s, "lifestyle") == ls and ((s.get("reg") or {}).get("KOR") or {}).get("stor")]


rec_groups = []
x3 = O["singles"]["RA"][R3]["KOR"]
for ls, title in GDEF:
    mm = [m for m in up_m if m["lifestyle"] == ls]
    if not mm:
        continue
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    base = (f"한국 26S {R3} 모델 {x3['n']}개의 한국 판매율이 26S {f1(x3['st'])}%, 25S 마감 {f1(x3['ly_st'])}%로 두 해 모두 한국 평균보다 높았습니다. 다만 {R3}는 26S 모델 {CNT['n26']}개 중 {CNT['r3_26']}개가 가진 값이고, "
            f"이 묶음은 중국 판정 근거가 없어 한국 물량만 늘립니다. ")
    bev = [SR("RA", R3, "KOR", "n", "26S 모델 수"), SR("RA", R3, "KOR", "st", "26S 판매율"), SR("RA", R3, "KOR", "ly_st", "25S 마감 판매율")] + CE("n26", "r3_26")
    if ls == "Street":
        why = base + f"Street 판매율은 25S 마감 {f1(LS('Street','ly_cl_st'))}%에서 26S {f1(LS('Street','cy_st'))}%로 올랐고 한국 Street 판매율은 {f1(LS('Street','kor_st'))}%였습니다."
        ev = bev + [LSE("Street", "ly_cl_st", "25S 마감 판매율"), LSE("Street", "cy_st", "26S 판매율"), LSE("Street", "kor_st", "한국 26S 판매율")]
    else:
        why = base + f"Sportive 한국 판매율은 26S {f1(LS('Sportive','kor_st'))}%로 한국 평균보다 낮았지만, {HS} 모델을 뺀 Sportive 모델 {CNT['sp_ex']}개의 판매율은 {f1(SP_EX_ST)}%였습니다. 이 묶음 모델은 모두 시즌감 {ES}입니다."
        ev = bev + [LSE("Sportive", "kor_st", "한국 26S 판매율"), SPEX_EV] + CE("sp_ex")
    qty_txt = "27S 모델 {}개의 한국 물량을 {}pcs에서 {}pcs로 늘립니다.".format(len(mm), n0(q27["KOR"]), n0(q28["KOR"])) + \
        (f" 중국 물량({n0(q28['CHN'])}pcs)은 27S 발주대로 둡니다." if q28["CHN"] else "")
    rec_groups.append(dict(title=title, region="한국", why=dict(text=why, ev=ev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26_of(ls)))
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 한국 물량을 늘리고, 나머지 {CNT['keep']}개는 27S 발주대로 추천합니다. "
                      f"확대 후보에 더하는 물량은 한국 {n0(add_reg['KOR'])}pcs이고 중국은 없습니다. 확대 후보는 모두 조합이 아니라 한국 텍스처 {R3} 하나로 골랐고, {R3}는 26S 모델 대부분이 가진 값이라 이 판정은 신호로 읽습니다.",
                 ev=CE("judged", "rec", "up", "keep") + [E(add_reg["KOR"], "한국 확대 후보에 더한 물량(pcs)", "calc.plan.rows (합계)")])

# ── 컬러(scripts/ne_color.py 결과) ─────────────────────────────────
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


FP = CO["fam_plan"]


def FPi(r, fam):
    return next(i for i, x in enumerate(FP[r]) if x["family"] == fam)


def FPR(r, fam, field, label):
    return R(f"color.fam_plan.{r}.{FPi(r, fam)}.{field}", f"{RN_[r]} · {fam} · {label}")


def FPV(r, fam, field):
    return FP[r][FPi(r, fam)][field]


MKC = CO["market"]
color_blocks = [
    dict(tag="중국 컬러", text=f"중국 컬러 단위(스타일 × 컬러) 판매율은 white가 26S {f1(FV('CHN','white','st'))}%, 25S 상품 누적 {f1(FV('CHN','white','ly_st'))}%로 두 해 모두 중국 평균(26S {f1(CO['region']['CHN']['avg'])}%, 25S {f1(CO['region']['CHN']['ly_avg'])}%)보다 높았습니다. "
                                f"중국 black은 26S {f1(FV('CHN','black','st'))}%로 중국 평균과 비슷했고, pink는 {f1(FV('CHN','pink','st'))}%로 낮았지만 컬러 단위가 {FV('CHN','pink','n')}개라 신호로 봅니다.",
         ev=[FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "white", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), R("color.region.CHN.ly_avg", "중국 컬러 단위 25S 평균 판매율"),
             FR("CHN", "black", "st", "26S 판매율"), FR("CHN", "pink", "st", "26S 판매율"), FR("CHN", "pink", "n", "컬러 단위 수")]),
    dict(tag="한국 컬러", text=f"한국에서는 두 해 모두 평균과 5%p 넘게 차이 난 컬러가 없었습니다. 한국 black 판매율은 26S {f1(FV('KOR','black','st'))}%로 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%)보다 조금 높았고, grey는 {f1(FV('KOR','grey','st'))}%, white는 {f1(FV('KOR','white','st'))}%였습니다. "
                                f"pink는 {f1(FV('KOR','pink','st'))}%로 낮았지만 컬러 단위가 {FV('KOR','pink','n')}개뿐입니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), FR("KOR", "grey", "st", "26S 판매율"), FR("KOR", "white", "st", "26S 판매율"),
             FR("KOR", "pink", "st", "26S 판매율"), FR("KOR", "pink", "n", "컬러 단위 수")]),
    dict(tag="27S 발주 컬러 비중", text=f"한국 grey는 26S 한국 판매의 {f1(MX('KOR','grey')[1]['sale_pct'])}%를 차지했지만 27S 한국 발주 비중은 {f1(MX('KOR','grey')[1]['ord_pct'])}%입니다. 반대로 한국 white는 26S 판매 비중 {f1(MX('KOR','white')[1]['sale_pct'])}%에서 27S 발주 비중 {f1(MX('KOR','white')[1]['ord_pct'])}%로 커졌습니다. "
                                       f"두 컬러 모두 한국 판매율이 평균과 5%p 넘게 차이 나지 않아, 이 비중 변화를 뒷받침하는 판매 근거는 없습니다.",
         ev=[MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "white", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="시장 컬러", text=f"무신사 반바지 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%였고, 인스타 시즌 게시물에서는 grey가 {MKC['insta']['season']['dist']['grey']}%로 가장 많았습니다. "
                                f"경쟁사 상품 전체에서는 black {MKC['competitors']['all']['dist']['black']}%, grey {MKC['competitors']['all']['dist']['grey']}%, blue {MKC['competitors']['all']['dist']['blue']}%였습니다. MLB 27S 한국 발주의 grey 비중은 {f1(MX('KOR','grey')[1]['ord_pct'])}%, blue 비중은 {f1(MX('KOR','blue')[1]['ord_pct'])}%입니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "grey")] + [E(MKC["insta"]["season"]["dist"]["grey"], "인스타 grey 비중(%)", "calc.color.market.insta.season.dist.grey")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "grey", "blue")] + [MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="28S 컬러 물량", text=f"28S 컬러 물량은 모델마다 27S 컬러 발주를 다시 나눈 값입니다. 두 해 모두 확인된 컬러 계열은 그 계열 판매율을 지역 평균으로 나눈 값을 27S 컬러 발주에 곱했습니다. "
                                    f"두 해 모두 확인된 계열은 중국 white 하나라, 중국 white 비중은 27S {f1(FPV('CHN','white','pct27'))}%에서 28S {f1(FPV('CHN','white','pct28'))}%로, 중국 black 비중은 {f1(FPV('CHN','black','pct27'))}%에서 {f1(FPV('CHN','black','pct28'))}%로 바뀝니다. "
                                    f"한국 black 비중이 27S {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 바뀌는 것은 확대 후보 물량이 늘어난 결과입니다.",
         ev=[FPR("CHN", "white", "pct27", "27S 비중(%)"), FPR("CHN", "white", "pct28", "28S 비중(%)"), FPR("CHN", "black", "pct27", "27S 비중(%)"), FPR("CHN", "black", "pct28", "28S 비중(%)"),
             FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")]),
]
top_color = dict(text=f"중국 white 컬러 판매율이 26S {f1(FV('CHN','white','st'))}%, 25S 상품 누적 {f1(FV('CHN','white','ly_st'))}%로 두 해 모두 중국 평균보다 높았기 때문에, 28S 중국 추천 모델의 white 비중을 27S {f1(FPV('CHN','white','pct27'))}%에서 {f1(FPV('CHN','white','pct28'))}%로 올립니다. "
                      f"한국은 두 해 모두 확인된 컬러가 없어 27S 컬러 구성을 따르지만, 26S 한국 판매의 {f1(MX('KOR','grey')[1]['sale_pct'])}%였던 grey가 27S 한국 발주에서는 {f1(MX('KOR','grey')[1]['ord_pct'])}%여서 결정할 것에 적었습니다.",
                 ev=[FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "white", "ly_st", "25S 상품 누적 판매율"), FPR("CHN", "white", "pct27", "27S 비중(%)"), FPR("CHN", "white", "pct28", "28S 비중(%)"),
                     MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)")])

# ── 칸별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"SLOT1_NM": "시즌감", "FUNCTION_G": "기능", "DENIER_YARN": "원사 굵기", "RA": "텍스처(Ra)", "FINISHING": "후가공", "FB_WEIGHT": "원단 중량", "PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직"}
NUMCOL = {"DENIER_YARN", "FB_WEIGHT"}   # 값이 숫자뿐인 칸 → 칸 이름을 붙여 읽는다(원사 굵기 32, 원단 중량 300)
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else f"{COLK[col]} {t}" if col in NUMCOL else t))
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
    if col == "SLOT1_NM":
        regs.append(f"26S {HS} 모델은 기능 {CT} 모델과 같은 {CNT['hs26']}개라, 시즌감과 기능의 결과는 같은 모델 묶음의 결과입니다.")
        ev += CE("hs26")
    if col == "DENIER_YARN":
        regs.append(f"27S 원사 굵기 칸은 30S·32S처럼 단위를 붙여 적어 26S 값과 이름이 다르고, 32S로 적힌 27S 모델은 {CNT['y32_27']}개입니다.")
        ev += CE("y32_27")
    if col == "FINISHING":
        regs.append(f"27S 후가공 칸은 공정 약어를 이어 적은 값이 대부분이라, 26S 값과 같은 이름인 27S 모델은 Tenter {O['singles']['FINISHING']['Tenter']['ny_n']}개뿐입니다.")
        ev += [SN("FINISHING", "Tenter")]
    if col == "PRDT_WEIGHT":
        regs.append(f"27S 제품 무게감 칸은 {CNT['n27']}개 중 {CNT['pw_tba27']}개가 TBA입니다.")
        ev += CE("n27", "pw_tba27")
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
cut_codes = [m["code"] for m in cut_m]
top_new = [
    dict(text=f"시즌감 {HS}(한여름용 냉감) 모델의 26S 판매율이 {f1(SV('SLOT1_NM',HS,'ALL','st'))}%로 SP 평균 {f1(A['ALL'])}%보다 {f1(D_HS26)}%p 낮았고 중국에서는 25S 마감까지 두 해 모두 평균보다 낮았기 때문에, "
              f"28S에는 27S 발주 모델 {CNT['judged']}개 중 {HSDK}에만 해당하는 {CNT['cut']}개를 빼고 {CNT['rec']}개를 추천합니다. "
              f"뺀 모델의 27S 발주 중 한국 {n0(mv['KOR']['moved'])}pcs는 한국 확대 후보 {mv['KOR']['to_n']}개로 옮기고, 중국 {n0(mv['CHN']['reduce'])}pcs는 받을 모델이 없어 줄여 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs입니다.",
         ev=[SR("SLOT1_NM", HS, "ALL", "st", "26S 판매율"), avg_ev[0], E(D_HS26, "SP 26S 평균 − Hot Summer 26S 판매율(%p)", "계산")] + CE("judged", "cut", "rec") + mv_ev + qty_ev),
    dict(text=f"Sportive 판매율은 26S {f1(LS('Sportive','cy_st'))}%로 라이프스타일 중 가장 낮았지만 {HS} 모델을 빼면 {f1(SP_EX_ST)}%로 SP 평균과 비슷했기 때문에, Sportive 모델은 {HS} 모델만 줄이고 나머지는 27S 발주대로 추천합니다. "
              f"27S {HS} 모델은 26S {CNT['hs26']}개에서 {CNT['hs27']}개로 늘었고, 제외 후보를 빼도 {CNT['hs28']}개가 28S 추천에 남습니다.",
         ev=[LSE("Sportive", "cy_st", "26S 판매율"), SPEX_EV] + CE("hs26", "hs27", "hs28")),
    top_color,
    dict(text=f"27S 발주가 가장 많은 {nm27(BIG)}는 제외 후보와 같은 {HSDK} 모델이지만 한국 {R3}(높음)에도 해당해 유지(판단 보류)로 남았기 때문에, 28S에도 27S 발주(한국 {n0(big_q['KOR'])}pcs, 중국 {n0(big_q['CHN'])}pcs)대로 추천합니다. "
              f"이 모델의 중국 발주는 중국 27S 발주의 {f1(BIG_CHN_PCT)}%라, 2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 28S 중국 물량을 다시 정합니다.",
         ev=BIG_EV),
]

p5 = [
    dict(text=f"제외 후보 {CNT['cut']}개({', '.join(nm27(c) for c in cut_codes)})를 28S에서 뺄지 정합니다. {CNT['cut']}개 모두 시즌감 {HS}이면서 조직 {DK}인 모델입니다. "
              f"같은 디자인을 남기려면 시즌감을 {ES} 원단으로 바꿔 다시 기획하는 안을 함께 봅니다.",
         ev=CE("cut")),
    dict(text=f"{nm27(BIG)}는 27S 발주가 가장 많은 모델(한국 {n0(big_q['KOR'])}pcs, 중국 {n0(big_q['CHN'])}pcs)인데 제외 후보와 같은 {HSDK} 모델입니다. 2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 28S 중국 물량을 줄일지, {ES} 원단으로 바꿀지 정합니다.",
         ev=BIG_EV[:2]),
    dict(text=f"한국 확대 후보 {CNT['up']}개의 물량을 늘려 한국 {n0(mv['KOR']['moved'])}pcs를 옮겼습니다. 이 판정은 한국 {R3} 하나에만 기대고, {R3}의 25S 마감 판매율은 한국 25S 마감 평균보다 {f1(D_R3)}%p 높은 데 그쳤습니다. "
              f"2027년 4월 27S 한국 판매율에서 이 모델들이 한국 평균보다 낮으면 28S 한국 물량을 27S 발주로 되돌립니다.",
         ev=CE("up") + [R("plan.moves.KOR.moved", "한국 확대 후보로 옮긴 물량(pcs)"), E(D_R3, "한국 Ra-Lv3 25S 마감 − 한국 25S 마감 평균(%p)", "계산: own.singles.RA.Ra-Lv3.KOR.ly_st − own.ly_avg.KOR")]),
    dict(text=f"중국 제외 물량 {n0(mv['CHN']['reduce'])}pcs는 받을 모델이 없어 줄였습니다. 중국은 여름이 길어 반바지를 오래 판다는 회의 보고가 있었으므로, 2027년 4월 27S 중국 판매율에서 Street·Wellness 모델이 중국 평균보다 높으면 줄인 물량 안에서 리오더할지 정합니다.",
         ev=[R("plan.moves.CHN.reduce", "중국 줄인 물량(pcs)")]),
    dict(text=f"한국 grey는 26S 한국 판매의 {f1(MX('KOR','grey')[1]['sale_pct'])}%였지만 27S 한국 발주 비중은 {f1(MX('KOR','grey')[1]['ord_pct'])}%이고, 무신사·인스타에서는 grey 비중이 높았습니다. 28S 한국 컬러 구성에서 grey 비중을 27S 발주대로 둘지 정합니다.",
         ev=[MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)")]),
    dict(text=f"27S 원사 굵기는 32S처럼 단위를 붙여 적어 한국 두 해 높음인 원사 굵기 32가 27S 모델 {O['singles']['DENIER_YARN']['32']['ny_n']}개로 셈되고, 제품 무게감은 {CNT['n27']}개 중 {CNT['pw_tba27']}개가 TBA입니다. 28S 작업지시서에서 원사 굵기·후가공·제품 무게감 표기를 26S 라벨과 같게 맞출지 정합니다.",
         ev=[SN("DENIER_YARN", "32")] + CE("n27", "pw_tba27")),
    dict(text="2027년 4월 27S 판매율로는 26S에 없던 Tricot 조직 모델, A Line·Balloon·Capri 핏 모델, Hot Summer 원단을 쓴 Wellness 모델, Oldmoney 모델을 확인합니다.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다. 같은 쪽인지 여부만 보므로, 25S 마감 차이가 1%p 안팎이어도 '확실'이 될 수 있습니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "라이프스타일·기장·핏: 라벨 판정 칸이 아니라서 자료 묶음 축 표의 26S·25S 판매율을 그대로 읽었습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합·라벨값에만 해당하면 제외 후보, 높은 라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양과 받을 모델이 없는 지역의 물량은 줄입니다."]
fit_odd = [v for v in Counter(lab(s, "FIT_INFO1") for s in NY.values()) if v in ("Bermuda", "Capri", "Dolphin")]
gaps = ["중국 지사 매장 조사 자료에 니트 반바지 응답이 없어 중국 고객 평가(VOC)는 비교하지 못했습니다.",
        "라벨 판정 칸에는 기장이 들어 있지 않아, 기장·라이프스타일·핏은 자료 묶음 축 표의 판매율로 따로 봤습니다.",
        f"핏 칸에 기장 값({'·'.join(fit_odd)})이 섞여 있어, 핏 결과와 기장 결과가 같은 모델 묶음을 두 번 셉니다.",
        f"27S 원사 굵기 칸은 30S·32S·N40·21s/1·Cm30·125d처럼 단위가 섞여 26S 값(30·32·40)과 이름이 달라, 26S 원사 굵기 판정이 27S 모델에 거의 적용되지 않았습니다.",
        f"27S 후가공 칸은 공정 약어를 이어 적은 자유 입력이고, 27S 제품 무게감 칸은 {CNT['n27']}개 중 {CNT['pw_tba27']}개가 TBA입니다. 그래서 두 해 낮음인 {BPL} 조합도 27S 모델에 적용하지 못했습니다.",
        f"26S {HS} 모델과 {CT} 모델은 같은 {CNT['hs26']}개이고 모두 Sportive라, 시즌감·기능·라이프스타일 결과가 같은 모델 묶음을 여러 번 셉니다.",
        f"티몰 묶음은 계산 파일에 없어 상품 파일에서 직접 셌고, 반바지가 아닌 무릎 아래 팬츠(中长裤) {TM_EX}개는 뺐습니다. 티몰은 아직 시장 추가 계산에 들어가지 않습니다.",
        f"무신사 랭킹은 26S 판매 기간 중 8/6~8/27 4주만 반영됐고, RED 26S 시즌 게시물은 {rd['posts']}건이며, 경쟁사 카탈로그는 지금(2026년 11월) 파는 상품입니다.",
        f"시장 추가 모델의 시험 물량에 쓰는 리드타임은 임시값 {G['lead_weeks']}주입니다(SP 리드타임 확인 필요).",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"시즌감 {HS}(한여름용 냉감) 모델의 26S 판매율이 {f1(SV('SLOT1_NM',HS,'ALL','st'))}%로 SP 평균보다 {f1(D_HS26)}%p 낮았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개 중 {HSDK} 모델 {CNT['cut']}개를 빼고 {CNT['rec']}개를 추천합니다.",
    f"· 뺄 모델 {CNT['cut']}개 — 모두 {HSDK} 모델이고 Wellness {CNT['cut_well']}개, Sportive {CNT['cut_sp']}개입니다. 27S 발주는 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs입니다.",
    f"· 물량 — 한국은 {n0(mv['KOR']['moved'])}pcs를 확대 후보 {CNT['up']}개로 옮겨 {n0(TOTK)}pcs를 유지하고, 중국은 받을 모델이 없어 {n0(mv['CHN']['reduce'])}pcs를 줄여 {n0(TOTC)}pcs입니다.",
    f"· 라이프스타일 — Sportive 판매율은 26S {f1(LS('Sportive','cy_st'))}%로 가장 낮았지만 {HS} 모델을 빼면 {f1(SP_EX_ST)}%여서, Sportive는 {HS} 모델만 뺍니다.",
    f"· 컬러 — 중국 white 비중을 27S 발주 {f1(FPV('CHN','white','pct27'))}%에서 28S {f1(FPV('CHN','white','pct28'))}%로 올립니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "cut", "rec", "cut_well", "cut_sp", "up") + mv_ev + qty_ev +
                   [SR("SLOT1_NM", HS, "ALL", "st", "26S 판매율"), E(D_HS26, "SP 26S 평균 − Hot Summer 26S 판매율(%p)", "계산"), LSE("Sportive", "cy_st", "26S 판매율"), SPEX_EV,
                    FPR("CHN", "white", "pct27", "27S 비중(%)"), FPR("CHN", "white", "pct28", "28S 비중(%)")])

# 라벨값 이름에 든 숫자(3 Length·3부·원사 굵기 32·원단 중량 300 등)를 근거 숫자로 붙인다 — 숫자 검사기가 라벨값 이름 속 숫자를 근거 없는 숫자로 보지 않게
LBL_RX = [r"(\d+) Length", r"(\d+)부", r"원사 굵기 (\d+)", r"원단 중량 (\d+)", r"(?<!\d)(\d{2})S(?=[·처로])", r"\b(\d+) × Light"]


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
            b.setdefault("ev", []).append({"ref": "calc.own.cols (라벨값 이름)", "value": float(d) if "." in d else int(d), "label": f"라벨값 이름에 든 숫자 — {m.group(0)}"})


for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    if not x.get("nocheck"):
        add_lbl(x, ("saw",))
cut_note = dict(text=f"27S 모델 {CNT['cut']}개는 발주한 모든 지역에서 판매율이 낮은 조합({HSDK})에만 해당해 28S 추천에서 뺐습니다. "
                     f"{CNT['cut']}개 중 {CNT['cut_chn']}개는 중국에만 발주한 모델이고, 뺀 모델의 27S 발주는 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs입니다.",
                ev=CE("cut", "cut_chn") + [R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)")])

out = dict(stem=STEM, title="SP 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"제외 후보 {CNT['cut']}개를 28S에서 뺄까, 원단을 바꿔 남길까?", options=["28S에서 뺍니다", f"시즌감 {ES} 원단으로 바꿔 남깁니다"], recommend="28S에서 뺍니다", why=p5[0]["text"]),
               # 중국 제외 물량 결정은 공통 결정 1(중국 남는 물량)과 겹쳐 넣지 않는다
           ],
           cut_note=cut_note)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "tmall", len(TMR), "ex", TM_EX)
