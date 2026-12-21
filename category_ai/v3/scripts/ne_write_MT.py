"""12/20 새 판 MT_28S(맨투맨) 원고 — ne_write_TS.py 와 같은 틀. 숫자는 review/new/MT_28S_calc.json 에서 바로 가져오고, 블록마다 근거 경로(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
맨투맨은 26S 모델 28개 · 27S 22개라 표본이 작다 → 모델 3~4개 값과 '26S만' 값은 '신호'로 쓴다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_MT.py  →  analysis/new/MT_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "MT_28S", "MT"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CY = {s["part_cd"]: s for s in PK["internal"]["styles"]["cy_all"]}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def R(path, label):
    return {"ref": "calc." + path, "value": get(path), "label": label}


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


def SN(col, val):   # 27S 발주 모델 수(라벨값 하나)
    return R(f"own.singles.{col}.{val}.ny_n", f"{O['singles'][col][val]['name']} · 27S 발주 모델 수")


def CNTE(value, label, ref="calc.models27 (센 수)"):
    return {"ref": ref, "value": value, "label": label}


def f1(x):
    return f"{x:.1f}"


def n0(x):
    return f"{round(x):,}"


def nm26(code):
    return f"{(CY.get(code) or {}).get('prdt_nm', '')}({code})"


def nm27(code):
    return f"{MM[code]['name']}({code})"


A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "MT 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "MT 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
mv = PL["moves"]

# ── 주요 라벨값·조합 이름 ─────────────────────────────────────────
BM, FG, FL, FSL = "Big&Mega Logo", "Front Graphic", "Front Lettering", "Front Small Logo"
W300, W340 = "300~339g", "≥340g"
FX340, FX300 = "Front × ≥340g", "Front × 300~339g"
iFX = combo("ALL", FX340)[0]
fx_models = combo("ALL", FX340)[1]["models"]
fx_mega = [c for c in fx_models if (CY.get(c) or {}).get("labels", {}).get("FIT_INFO1") == "Mega Over"]
fx_rest_hi = [c for c in fx_models if c not in fx_mega and (CY.get(c) or {}).get("st", 0) > A["ALL"]]
bm27 = [m for m in M if m["labels"].get("GRAPHIC") == BM]
fsl27 = [m for m in M if m["labels"].get("GRAPHIC_DETAIL") == FSL]
fx27 = [m for m in M if m["code"] in combo("ALL", FX340)[1]["ny_codes"]]
fx27_mega = [m for m in fx27 if m["fit"] == "Mega Over"]
off27 = [m for m in M if m["labels"].get("NECK_TYPE") == "Off Shoulder"]
new_vals = {col: sorted({m["labels"].get(col) for m in M} - set(O["singles"][col]) - {None, "없음"}) for col in ("GRAPHIC_DETAIL", "FB_BAND", "WEAVE")}
up_m = ms("확대 후보")
add_reg = {r: round(sum(PL["rows"][m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
up_chn = [m for m in up_m if PL["rows"][m["code"]]["CHN"] > m["ord_chn"]]
up_kor = [m for m in up_m if PL["rows"][m["code"]]["KOR"] > m["ord_kor"]]
bm27_chn = round(sum(m["ord_chn"] for m in bm27))
fsl27_w300 = [m for m in fsl27 if m["labels"].get("FB_BAND") == W300]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": sum(1 for m in ms("제외 후보") if not m["ord_kor"]),
       "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "bm27": len(bm27), "fsl27": len(fsl27), "fx27": len(fx27), "fx27_mega": len(fx27_mega), "fx26": len(fx_models), "fx26_mega": len(fx_mega), "fx26_rest_hi": len(fx_rest_hi),
       "off27": len(off27), "up_chn": len(up_chn), "up_kor": len(up_kor), "fx26_rest": len(fx_models) - len(fx_mega), "up_chn_well": sum(1 for m in up_chn if m["lifestyle"] == "Wellness")}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수", "bm27": "27S Big&Mega Logo 모델 수", "fsl27": "27S Front Small Logo 모델 수",
      "fx27": "27S 앞판 그래픽 × 340g 이상 모델 수", "fx27_mega": "그중 Mega Over 핏 모델 수", "fx26": "26S 앞판 그래픽 × 340g 이상 모델 수", "fx26_mega": "그중 Street × Mega Over 핏 모델 수",
      "fx26_rest_hi": "Mega Over를 뺀 나머지 중 MT 전체 평균보다 판매율이 높은 모델 수", "off27": "27S Off Shoulder 모델 수", "up_chn": "중국 물량을 늘리는 확대 후보 수", "up_kor": "한국 물량을 늘리는 확대 후보 수", "fx26_rest": "Mega Over를 뺀 나머지 26S 모델 수", "up_chn_well": "중국 확대 후보 중 Wellness 모델 수"}
CE = lambda *ks: [CNTE(CNT[k], CL[k]) for k in ks]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 맨투맨(MT) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"맨투맨은 26S 모델이 {O['n26']}개, 25S 모델이 {O['n25']}개, 27S 발주 모델이 {O['n27']}개뿐이라 라벨값 하나에 모델이 3~4개인 경우가 많습니다. 그래서 아래 결과 중 모델이 적거나 26S에서만 확인된 값은 '신호'로 적었습니다.",
                ev=avg_ev + [R("own.n26", "26S 모델 수"), R("own.n25", "25S 모델 수"), R("own.n27", "27S 발주 모델 수"), CNTE(3, "신호로 보는 모델 수 하한", "calc.own.rules"), CNTE(4, "신호로 보는 모델 수 상한", "calc.own.rules")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 칸 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "분석한 컬럼은 그래픽 종류, 그래픽 세부, 그래픽 크기, 그래픽 위치, 원단 중량, 제품 무게감, 조직, 원사 굵기, 텍스처(터치감), 스트레치, 후가공, 기능, 혼용, 넥 타입입니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="그래픽 낮음", text=f"{BM} 모델의 26S 판매율은 전체 {f1(SV('GRAPHIC',BM,'ALL','st'))}%, 한국 {f1(SV('GRAPHIC',BM,'KOR','st'))}%, 중국 {f1(SV('GRAPHIC',BM,'CHN','st'))}%로 전체·한국·중국 모두 각 평균보다 5%p 넘게 낮았습니다. "
                               f"다만 25S 마감 판매율은 전체 {f1(SV('GRAPHIC',BM,'ALL','ly_st'))}%(평균 {f1(LA['ALL'])}%), 한국 {f1(SV('GRAPHIC',BM,'KOR','ly_st'))}%(평균 {f1(LA['KOR'])}%), 중국 {f1(SV('GRAPHIC',BM,'CHN','ly_st'))}%(평균 {f1(LA['CHN'])}%)로 평균과 거의 같았습니다. "
                               f"중국에서는 입고가 가장 많은 {nm26(SV('GRAPHIC',BM,'CHN','top'))} 한 모델이 입고의 {f1(SV('GRAPHIC',BM,'CHN','top_pct'))}%를 차지했고, 이 모델을 빼면 판매율이 {f1(SV('GRAPHIC',BM,'CHN','ex_top_st'))}%로 더 낮았습니다. 27S에는 {BM} 모델이 {O['singles']['GRAPHIC'][BM]['ny_n']}개 있습니다.",
         ev=[SR("GRAPHIC", BM, r, "st", "26S 판매율") for r in ("ALL", "KOR", "CHN")] + [SR("GRAPHIC", BM, r, "ly_st", "25S 마감 판매율") for r in ("ALL", "KOR", "CHN")]
         + [R("own.ly_avg.ALL", "MT 전체 25S 마감 평균(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균(%)"),
            SR("GRAPHIC", BM, "CHN", "top_pct", "입고 1위 모델 비중(%)"), SR("GRAPHIC", BM, "CHN", "ex_top_st", "입고 1위 모델을 뺀 26S 판매율"), SN("GRAPHIC", BM)]),
    dict(tag="그래픽 낮음", text=f"{FG} 모델의 판매율은 전체 26S {f1(SV('GRAPHIC_DETAIL',FG,'ALL','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FG,'ALL','ly_st'))}%, 중국 26S {f1(SV('GRAPHIC_DETAIL',FG,'CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FG,'CHN','ly_st'))}%로 두 해 모두 평균보다 낮았습니다. "
                               f"{FL} 모델의 중국 판매율도 26S {f1(SV('GRAPHIC_DETAIL',FL,'CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FL,'CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았습니다. "
                               f"두 결과 모두 26S 모델이 {SV('GRAPHIC_DETAIL',FG,'ALL','n')}개 이하라 신호로 봅니다. 27S에는 {FG} 모델이 없고, {FL} 모델은 {nm27('3FMTA0571')} {O['singles']['GRAPHIC_DETAIL'][FL]['ny_n']}개입니다.",
         ev=[SR("GRAPHIC_DETAIL", FG, "ALL", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FG, "ALL", "ly_st", "25S 마감 판매율"), SR("GRAPHIC_DETAIL", FG, "CHN", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FG, "CHN", "ly_st", "25S 마감 판매율"),
             SR("GRAPHIC_DETAIL", FL, "CHN", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FL, "CHN", "ly_st", "25S 마감 판매율"), SR("GRAPHIC_DETAIL", FG, "ALL", "n", "26S 모델 수"), SN("GRAPHIC_DETAIL", FL)]),
    dict(tag="그래픽 높음", text=f"{FSL} 모델의 전체 판매율은 26S {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','ly_st'))}%로 두 해 모두 MT 전체 평균보다 높았습니다. "
                               f"한국 26S 판매율은 {f1(SV('GRAPHIC_DETAIL',FSL,'KOR','st'))}%로 높았지만(25S 모델 부족으로 26S만), 중국 26S 판매율은 {f1(SV('GRAPHIC_DETAIL',FSL,'CHN','st'))}%로 중국 평균과 5%p 넘게 차이 나지 않았습니다. "
                               f"26S {FSL} 모델은 {SV('GRAPHIC_DETAIL',FSL,'ALL','n')}개이고, 그중 {nm26(SV('GRAPHIC_DETAIL',FSL,'ALL','top'))} 한 모델이 입고의 {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','top_pct'))}%를 차지합니다. 이 모델을 빼도 판매율은 {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','ex_top_st'))}%로 평균보다 높았습니다.",
         ev=[SR("GRAPHIC_DETAIL", FSL, "ALL", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FSL, "ALL", "ly_st", "25S 마감 판매율"), SR("GRAPHIC_DETAIL", FSL, "KOR", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FSL, "CHN", "st", "26S 판매율"),
             SR("GRAPHIC_DETAIL", FSL, "ALL", "n", "26S 모델 수"), SR("GRAPHIC_DETAIL", FSL, "ALL", "top_pct", "입고 1위 모델 비중(%)"), SR("GRAPHIC_DETAIL", FSL, "ALL", "ex_top_st", "입고 1위 모델을 뺀 26S 판매율")]),
    dict(tag="원단 중량", text=f"한국 판매율은 원단 중량 {W300} 모델이 26S {f1(SV('FB_BAND',W300,'KOR','st'))}%, 25S 마감 {f1(SV('FB_BAND',W300,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았고, 340g 이상 모델은 26S {f1(SV('FB_BAND',W340,'KOR','st'))}%로 한국 평균보다 낮았습니다. "
                             f"340g 이상 모델의 한국 25S 마감 판매율({f1(SV('FB_BAND',W340,'KOR','ly_st'))}%)은 한국 25S 마감 평균({f1(LA['KOR'])}%)과 거의 같았습니다. 중국에서는 두 중량 모두 중국 평균과 5%p 넘게 차이 나지 않았습니다. "
                             f"한국 {W300} 모델은 26S {SV('FB_BAND',W300,'KOR','n')}개뿐이라 신호로 보며, 27S에는 {W300} 모델이 {O['singles']['FB_BAND'][W300]['ny_n']}개, 340g 이상 모델이 {O['singles']['FB_BAND'][W340]['ny_n']}개 있습니다.",
         ev=[SR("FB_BAND", W300, "KOR", "st", "26S 판매율"), SR("FB_BAND", W300, "KOR", "ly_st", "25S 마감 판매율"), SR("FB_BAND", W340, "KOR", "st", "26S 판매율"), SR("FB_BAND", W340, "KOR", "ly_st", "25S 마감 판매율"),
             R("own.ly_avg.KOR", "한국 25S 마감 평균(%)"), SR("FB_BAND", W300, "KOR", "n", "26S 모델 수"), SN("FB_BAND", W300), SN("FB_BAND", W340)]),
    dict(tag="신호(26S만)", text=f"한국 26S 판매율은 Off Shoulder 넥 모델이 {f1(SV('NECK_TYPE','Off Shoulder','KOR','st'))}%, Double Knit 조직 모델이 {f1(SV('WEAVE','Double Knit','KOR','st'))}%, Stretch O 모델이 {f1(SV('STRECH','O','KOR','st'))}%로 한국 평균보다 높았습니다. "
                                f"세 값 모두 한국 26S 모델이 {SV('NECK_TYPE','Off Shoulder','KOR','n')}개이고 25S 마감 모델이 모자라 두 해를 확인하지 못했으므로 신호로 봅니다. "
                                f"같은 Off Shoulder 모델의 중국 26S 판매율은 {f1(SV('NECK_TYPE','Off Shoulder','CHN','st'))}%로 중국 평균보다 낮은 쪽이었고, 중국 Soft 유연 가공 모델 판매율은 {f1(SV('FINISHING_G','Soft 유연 가공','CHN','st'))}%로 중국 평균보다 낮았습니다(26S만).",
         ev=[SR("NECK_TYPE", "Off Shoulder", "KOR", "st", "26S 판매율"), SR("WEAVE", "Double Knit", "KOR", "st", "26S 판매율"), SR("STRECH", "O", "KOR", "st", "26S 판매율"), SR("NECK_TYPE", "Off Shoulder", "KOR", "n", "26S 모델 수"),
             SR("NECK_TYPE", "Off Shoulder", "CHN", "st", "26S 판매율"), SR("FINISHING_G", "Soft 유연 가공", "CHN", "st", "26S 판매율")]),
]

combos = [
    dict(tag="전체 낮음", text=f"앞판(Front) 그래픽에 340g 이상 원단을 쓴 모델의 판매율은 세 곳 모두 두 해 연속 평균보다 낮았습니다. 전체는 모델 {CV('ALL',FX340,'n')}개가 26S {f1(CV('ALL',FX340,'st'))}%, 25S 마감 {f1(CV('ALL',FX340,'ly_st'))}%, "
                             f"한국은 모델 {CV('KOR',FX340,'n')}개가 26S {f1(CV('KOR',FX340,'st'))}%, 25S 마감 {f1(CV('KOR',FX340,'ly_st'))}%, 중국은 모델 {CV('CHN',FX340,'n')}개가 26S {f1(CV('CHN',FX340,'st'))}%, 25S 마감 {f1(CV('CHN',FX340,'ly_st'))}%였습니다. "
                             f"맨투맨에서 세 곳 모두 두 해 확인된 조합은 이 조합 하나이고, 27S에는 이 조합 모델이 {CV('ALL',FX340,'ny_n')}개 있습니다.",
         ev=[CR(r, FX340, k, lb) for r in ("ALL", "KOR", "CHN") for k, lb in (("n", "26S 모델 수"), ("st", "26S 판매율"), ("ly_st", "25S 마감 판매율"))] + [CR("ALL", FX340, "ny_n", "27S 발주 모델 수")]),
    dict(tag="한국 높음", text=f"한국에서는 앞판 그래픽에 {W300} 원단을 쓴 모델 {CV('KOR',FX300,'n')}개의 판매율이 26S {f1(CV('KOR',FX300,'st'))}%, 25S 마감 {f1(CV('KOR',FX300,'ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
                             f"그런데 이 조합 모델은 한국 {W300} 모델과 같은 모델들이라, 조합이 더한 판매율은 없습니다(조합 효과 {f1(CV('KOR',FX300,'effect'))}%p). 그래서 한국 판매율 차이는 앞판 그래픽이 아니라 원단 중량 {W300} 때문으로 봅니다. 27S에는 이 조합 그대로 발주한 모델이 없습니다.",
         ev=[CR("KOR", FX300, "n", "26S 모델 수"), CR("KOR", FX300, "st", "26S 판매율"), CR("KOR", FX300, "ly_st", "25S 마감 판매율"), dict(CR("KOR", FX300, "effect", "조합 효과(%p)"), abs=True)]),
    dict(tag="높은 조합 없음", text="전체와 중국에서는 두 해 모두 판매율이 높았던 조합이 없습니다. 맨투맨은 모델 수가 적어 조합 하나에 모델 4개 이상이 모이는 경우가 드물었고, 그래서 28S 확대 후보도 조합이 아니라 라벨값 하나로 골랐습니다.", ev=[]),
]
EFF = CV("ALL", FX340, "effect")
effects = [
    dict(tag="함께 쓰면 낮아짐", text=f"그래픽 위치 Front 모델(전체 26S {f1(SV('GFX_POS','Front','ALL','st'))}%)과 340g 이상 모델({f1(SV('FB_BAND',W340,'ALL','st'))}%)은 따로 보면 MT 전체 평균과 크게 다르지 않았지만, 두 사양을 함께 쓴 모델의 전체 판매율은 "
                                    f"{f1(CV('ALL',FX340,'st'))}%로 단독 값으로 예상한 판매율보다 {f1(-EFF)}%p 낮았습니다. 다만 이 조합 26S 모델 {CNT['fx26']}개 중 {CNT['fx26_mega']}개가 Street × Mega Over 핏이고, Street × Mega Over 칸의 26S 전체 판매율은 {f1(O['cells']['Street × Mega Over']['st']['ALL'])}%였습니다. "
                                    f"Mega Over를 뺀 나머지 {CNT['fx26_rest']}개 중 {CNT['fx26_rest_hi']}개는 MT 전체 평균보다 판매율이 높았습니다. " + (f"27S 해당 모델 {CNT['fx27']}개에는 Mega Over 핏 모델이 없으므로, 이 조합의 26S 판매율에는 Mega Over 핏 영향이 섞여 있어 27S 모델에 그대로 적용하기 어렵습니다." if not CNT['fx27_mega'] else f"27S 해당 모델 {CNT['fx27']}개 중 {CNT['fx27_mega']}개가 Mega Over 핏이라, 이 조합의 낮은 판매율에는 핏 영향이 섞여 있을 수 있습니다."),
         ev=[SR("GFX_POS", "Front", "ALL", "st", "26S 판매율"), SR("FB_BAND", W340, "ALL", "st", "26S 판매율"), CR("ALL", FX340, "st", "26S 판매율"),
             {"ref": f"calc.own.combos.ALL.{iFX}.effect", "value": EFF, "label": f"{FX340} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True},
             R("own.cells.Street × Mega Over.st.ALL", "Street × Mega Over 칸 26S 전체 판매율")] + CE("fx26", "fx26_mega", "fx26_rest", "fx26_rest_hi", "fx27", "fx27_mega")),
]
cells_note = dict(text="라이프스타일 × 핏 칸은 28S 구성의 틀로만 씁니다. 표에는 칸마다 판매율이 같은 칸 평균과 8%p 이상 다르고 해당 모델이 3개 이상인 사양만 남겼습니다. 맨투맨은 칸마다 26S 모델이 6~9개뿐이라 칸 안 사양은 대부분 모델 2~4개짜리 신호입니다. Street × Mega Over 칸은 26S 판매율이 가장 낮았고, 27S에는 이 칸 모델이 없습니다.", ev=[], nocheck=True)

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
vc = MK["voc_cn"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
G, CROP, SL, OV, HV, GM = "그래픽(印花·图案·字母)", "크롭(短款·露脐)", "Slim(修身)", "Over(宽松·oversize)", "Heavy(重磅)", "기모(加绒·磨毛)"
BG = "그래픽(그래픽·프린트·로고·레터링)"
low_rv = min(mu["reviews"], key=lambda t: t["avg_grade"])
p2 = [
    dict(src="티몰", title="중국 티몰은 그래픽 맨투맨의 상품당 판매량이 평균보다 적었고, 크롭·Slim 상품은 많았습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 맨투맨 신상 판매량 상위 상품 중 MLB를 뺀 {n0(MK['tmall']['n'])}개의 상품명 키워드를 나눴습니다. 그래픽 키워드(印花·图案·字母, 프린트·도안·글자) 상품은 상품 수의 {f1(tm[G]['n_pct'])}%, 판매량의 {f1(tm[G]['qty_pct'])}%였고, 상품당 판매량은 전체 평균의 {tm[G]['per_vs_all']}%였습니다. "
             f"크롭 키워드(短款·露脐) 상품의 상품당 판매량은 전체 평균의 {tm[CROP]['per_vs_all']}%, Slim 키워드(修身)는 {tm[SL]['per_vs_all']}%, Over 키워드(宽松)는 {tm[OV]['per_vs_all']}%였습니다. 기모 키워드(加绒·磨毛) 상품은 상품 수의 {f1(tm[GM]['n_pct'])}%였고, Heavy 키워드(重磅) 상품은 {tm[HV]['n']}개뿐이었습니다.",
         compare=f"MLB 중국 판매에서는 {BM}·{FG}·{FL} 모델의 판매율이 중국 평균보다 낮았습니다. 티몰에서도 그래픽 맨투맨의 상품당 판매량이 평균보다 적었으므로 두 결과는 같은 방향입니다. "
                 f"MLB 26S에는 Slim 핏 모델이 없고 크롭 모델의 중국 판매율도 없어, 티몰에서 크롭·Slim 상품이 많이 팔린 결과는 MLB와 비교하지 못했습니다. Heavy 키워드 상품은 너무 적어 원단 중량 판단에는 쓰지 않습니다.",
         use=f"28S 중국 배정 모델은 {BM}·앞판 큰 그래픽 모델을 늘리지 않고 {FSL} 모델 위주로 둡니다. 크롭·Slim은 27S {nm27('3FMTA0971')}의 2027년 4월 판매율을 본 뒤 모델 수를 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), R(f"market.tmall.kw.{G}.n_pct", "그래픽 키워드 상품 비중(%)"), R(f"market.tmall.kw.{G}.qty_pct", "그래픽 키워드 판매량 비중(%)"), R(f"market.tmall.kw.{G}.per_vs_all", "그래픽 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{CROP}.per_vs_all", "크롭 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{SL}.per_vs_all", "Slim 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{OV}.per_vs_all", "Over 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{GM}.n_pct", "기모 키워드 상품 비중(%)"), R(f"market.tmall.kw.{HV}.n", "Heavy 키워드 상품 수")],
         imgs=[x for k in (G, CROP) for x in tm[k]["top"][:2]], verdict={"그래픽": "같음", "원단 중량": "자료 적음"}),
    dict(src="무신사", title="무신사 맨투맨 랭킹은 Crewneck이 절반 넘게 차지했고, Half Zip의 랭킹 점수는 Crewneck보다 낮았습니다",
         saw=f"무신사 맨투맨 랭킹 상품 {mu['n']}개 중 Crewneck Sweatshirt는 {f1(mu['design']['Crewneck Sweatshirt']['pct'])}%, Half Zip Sweatshirt는 {f1(mu['design']['Half Zip Sweatshirt']['pct'])}%였습니다. "
             f"랭킹 점수 가운데값은 Crewneck {f1(mu['design']['Crewneck Sweatshirt']['pts_med'])}점, Half Zip {f1(mu['design']['Half Zip Sweatshirt']['pts_med'])}점이었습니다. 상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {mu['kw'][BG]}개였습니다.",
         compare=f"무신사 랭킹 자료에는 그래픽 크기·위치별 점수가 없어 MLB {BM}·{FSL} 결과와 비교하지 못했습니다. MLB 27S 반집업 모델 {nm27('3AMTA0471')}은 앞판 그래픽 × 340g 이상 조합으로 제외 후보이고, 무신사에서도 Half Zip의 랭킹 점수가 Crewneck보다 낮았습니다. 다만 MLB 26S 반집업 모델이 적어 넥 타입 판정에는 쓰지 않습니다.",
         use="28S 한국 맨투맨은 Crewneck(Round 넥)을 기본으로 두고, 반집업은 27S 판매율을 본 뒤 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Crewneck Sweatshirt.pct", "Crewneck 비중(%)"), R("market.musinsa.design.Half Zip Sweatshirt.pct", "Half Zip 비중(%)"),
             R("market.musinsa.design.Crewneck Sweatshirt.pts_med", "Crewneck 랭킹 점수 가운데값"), R("market.musinsa.design.Half Zip Sweatshirt.pts_med", "Half Zip 랭킹 점수 가운데값"), R(f"market.musinsa.kw.{BG}", "그래픽 키워드 상품 수")],
         verdict={"그래픽": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 맨투맨 후기는 핏·사이즈를 가장 많이 말했고, 두께를 말한 후기는 두껍지 않은 쪽을 좋게 봤습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 두께·계절감을 말한 후기는 {rv['두께·계절감']['mentions']}건({f1(rv['두께·계절감']['mention_pct'])}%)이었습니다. "
             f"평점이 가장 낮은 주제는 {low_rv['theme']}로, 평균 {low_rv['avg_grade']:.2f}점이었습니다. 두께를 말한 후기에는 '두껍지 않아서 쌀쌀해진 요즘 입기 좋다', '생각보다 얇아서 봄에 입기 좋다'는 내용이 있었습니다.",
         compare=f"MLB 한국 판매에서 원단 중량 {W300} 모델의 판매율이 높고 340g 이상 모델이 낮았던 결과는, 봄 맨투맨은 두껍지 않은 쪽을 좋게 본 후기와 같은 방향입니다. 다만 후기 문장이라 중량을 숫자로 확인할 수는 없습니다.",
         use=f"28S 한국 배정 맨투맨은 {W300} 원단을 기본으로 두고, 340g 이상 원단은 늘리지 않습니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), {"ref": "calc.market.musinsa.reviews", "value": rv["핏·사이즈"]["mention_pct"], "label": "핏·사이즈 언급 비중(%)"},
             {"ref": "calc.market.musinsa.reviews", "value": rv["두께·계절감"]["mentions"], "label": "두께·계절감 언급 수"}, {"ref": "calc.market.musinsa.reviews", "value": rv["두께·계절감"]["mention_pct"], "label": "두께·계절감 언급 비중(%)"},
             {"ref": "calc.market.musinsa.reviews", "value": low_rv["avg_grade"], "label": f"{low_rv['theme']} 평균 평점"}],
         verdict={"원단 중량": "같음"}),
    dict(src="경쟁사", title="경쟁사 맨투맨 중 그래픽 상품은 Feminine에 많고 Wellness에 적었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 맨투맨 상품 {n0(br['n'])}개 중 상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {f1(br['kw'][BG]['pct'])}%였습니다. "
             f"라이프스타일별 그래픽 상품 비중은 Feminine {f1(br['by_lifestyle']['Feminine']['graphic_pct'])}%, Oldmoney {f1(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['graphic_pct'])}%, Sportive {f1(br['by_lifestyle']['Sportive street']['graphic_pct'])}%, Wellness {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%였습니다. "
             f"상품명에 헤비가 들어간 상품은 {f1(br['kw']['Heavy(헤비)']['pct'])}%였습니다.",
         compare=f"MLB에서 판매율이 높았던 그래픽 세부는 큰 그래픽이 아니라 {FSL}였고, 경쟁사 Wellness·Sportive 상품도 그래픽 상품 비중이 낮아 두 결과는 같은 방향입니다. 헤비 상품명은 너무 적어 원단 중량 비교에는 쓰지 않습니다.",
         use=f"28S Wellness·Sportive 모델은 {FSL}를 기본 그래픽으로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R(f"market.brands.kw.{BG}.pct", "그래픽 키워드 상품 비중(%)"),
             R("market.brands.by_lifestyle.Feminine.graphic_pct", "Feminine 그래픽 비중(%)"), R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).graphic_pct", "Oldmoney 그래픽 비중(%)"),
             R("market.brands.by_lifestyle.Sportive street.graphic_pct", "Sportive 그래픽 비중(%)"), R("market.brands.by_lifestyle.Wellness.graphic_pct", "Wellness 그래픽 비중(%)"), R("market.brands.kw.Heavy(헤비).pct", "헤비 키워드 상품 비중(%)")],
         verdict={"그래픽": "같음", "원단 중량": "자료 적음"}),
    dict(src="인스타", title="인스타 맨투맨 착장 게시물은 Crewneck·여유 핏이 대부분이었고, 무늬 라벨은 거의 없었습니다",
         saw=f"인스타 26S 시즌 맨투맨 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Crewneck Sweatshirt가 {f1(ig['design']['dist']['Crewneck Sweatshirt'])}%였고, 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏이 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다. 무늬 라벨이 붙은 게시물은 {ig['pattern']['labeled_posts']}건뿐이었습니다.",
         compare="게시물 수가 적고 무늬 라벨이 거의 없어 그래픽 종류 판단에는 쓰지 않습니다. 여유 핏 착장이 대부분이었던 결과는 MLB 맨투맨 대부분이 Over·Semi Over 핏인 구성과 같습니다.",
         use="28S 맨투맨은 Over·Semi Over 핏 비중을 27S대로 둡니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.Crewneck Sweatshirt", "Crewneck 비중(%)"),
             R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.pattern.labeled_posts", "무늬 라벨 게시물 수")],
         verdict={"그래픽": "자료 적음"}),
    dict(src="RED", title="RED 맨투맨 착장 게시물은 오프숄더 넥과 크롭 기장이 많았지만 게시물 수가 적었습니다",
         saw=f"26S 판매 기간의 RED 맨투맨 착장 게시물은 {rd['posts']}건이었습니다. 넥 라벨이 붙은 {rd['neck']['labeled_posts']}건 중 오프숄더(off_the_shoulder)가 {f1(rd['neck']['dist']['off_the_shoulder'])}%였고, 기장 라벨이 붙은 {rd['len']['labeled_posts']}건 중 크롭(허리선)이 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"9월 이후 게시물 {MK['red']['latest']['posts']}건에서는 Half Zip Sweatshirt가 {f1(MK['red']['latest']['design']['dist']['Half Zip Sweatshirt'])}%였습니다.",
         compare=f"오프숄더 착장이 많았던 결과는 MLB 한국 Off Shoulder 모델 판매율이 높았던 신호와 같은 방향입니다. 그러나 MLB 중국 Off Shoulder 모델 판매율은 중국 평균보다 낮은 쪽이었고, RED 시즌 게시물이 너무 적어 판정에는 쓰지 않습니다.",
         use=f"28S Off Shoulder 모델 수는 27S {CNT['off27']}개 그대로 두고, 2027년 4월 27S 한국·중국 판매율을 본 뒤 지역 물량을 정합니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.neck.labeled_posts", "넥 라벨 게시물 수"), R("market.red.season.neck.dist.off_the_shoulder", "오프숄더 비중(%)"),
             R("market.red.season.len.labeled_posts", "기장 라벨 게시물 수"), R("market.red.season.len.dist.크롭(허리선)", "크롭 비중(%)"), R("market.red.latest.posts", "9월 이후 게시물 수"),
             R("market.red.latest.design.dist.Half Zip Sweatshirt", "9월 이후 Half Zip 비중(%)")],
         verdict={"넥 타입": "자료 적음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 핏, 디자인 새로움, 기장 순이었고 Wellness 평가가 가장 낮았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건에서 불만이 가장 많은 주제는 핏(版型, {neg['版型']['n']}건), 디자인 새로움(设计辨识度, {neg['设计辨识度']['n']}건), 기장(衣长, {neg['衣长']['n']}건)이었습니다. "
             f"디자인 불만 중 '스타일이 예년·경쟁사와 비슷하다'는 {neg['设计辨识度']['ev'][0][1]}건, '그림·로고가 마음에 들지 않는다(너무 작음·화려함·평범함)'는 {neg['设计辨识度']['ev'][1][1]}건이었습니다. "
             f"칭찬은 원단·만듦새(面料与做工, {pos['面料与做工']['n']}건)가 가장 많았습니다.",
         compare=f"그림·로고 불만은 너무 작다는 말과 너무 화려하다는 말이 섞여 있어, MLB 중국 {BM} 판매율이 낮았던 결과와 같은 방향인지 확인할 수 없습니다. "
                 f"라이프스타일 중 Wellness의 평가가 가장 낮고 핏 불만도 Wellness에서 나왔는데, 27S 중국 물량을 늘리는 확대 후보 {CNT['up_chn']}개 중 {CNT['up_chn_well']}개가 Wellness 모델입니다. 이 VOC 결과는 중국 Wellness 물량을 늘리는 결론과 어긋납니다.",
         use="28S 중국 Wellness 확대 후보는 사이즈 범위와 기장을 품평에서 확인한 뒤 물량을 확정합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), {"ref": "calc.market.voc_cn.overview.neg", "value": neg["版型"]["n"], "label": "핏 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["n"], "label": "디자인 새로움 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["衣长"]["n"], "label": "기장 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["ev"][0][1], "label": "스타일 새로움 부족 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["ev"][1][1], "label": "그림·로고 불만 수"},
             {"ref": "calc.market.voc_cn.overview.pos", "value": pos["面料与做工"]["n"], "label": "원단·만듦새 칭찬 수"}] + CE("up_chn", "up_chn_well"),
         verdict={"그래픽": "확인 필요"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="그래픽", claim=f"{BM}·{FG} 모델은 판매율이 낮고 {FSL} 모델은 높다", own=f"{BM} 세 곳 낮음(25S는 평균과 비슷), {FG} 전체·중국 낮음, {FSL} 전체 높음(두 해)",
         action=f"{FSL} 27S 확대 후보의 물량을 늘리고, {BM} 27S 모델 {CNT['bm27']}개는 27S 판매율을 본 뒤 정함"),
    dict(key="원단 중량", claim=f"한국은 원단 중량 {W300} 모델이 높고 340g 이상 모델이 낮다", own=f"한국 {W300} 높음(두 해, 모델 {SV('FB_BAND',W300,'KOR','n')}개), 340g 이상 26S 낮음",
         action=f"한국 배정 340g 이상 앞판 그래픽 모델은 원단을 {W300} 쪽으로 바꾸는 안을 검토함"),
    dict(key="앞판 × 340g 이상", claim="앞판 그래픽 × 340g 이상 조합은 한국·중국 모두 낮다", own="세 곳 모두 낮음(두 해), Mega Over 핏 영향이 섞였을 수 있음",
         action=f"27S 해당 모델 {CNT['fx27']}개 중 {CNT['cut']}개는 제외 후보, 나머지는 원단 변경 검토"),
    dict(key="넥 타입", claim="Off Shoulder 넥은 한국에서만 판매율이 높았다", own=f"한국 높음(26S만, 모델 {SV('NECK_TYPE','Off Shoulder','KOR','n')}개), 중국은 평균보다 낮은 쪽",
         action=f"27S Off Shoulder 모델 {CNT['off27']}개는 27S 판매율을 본 뒤 지역 물량을 정함"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 맨투맨 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하는 모델 {CNT['cut']}개는 제외 후보이고, 판매율이 높은 값에만 해당하는 모델 {CNT['up']}개는 확대 후보입니다. "
                     f"높은 값과 낮은 값에 함께 해당하거나 라벨값 하나로만 낮은 모델 {CNT['hold']}개, 사양 변경 판정 모델 {CNT['chg_v']}개, 근거 없음 모델 {CNT['nob']}개는 27S 발주 그대로 둡니다. 한국과 중국 판정이 갈린 27S 모델은 없어 지역 재배정 모델도 없습니다.",
                ev=CE("n27", "cut", "up", "hold", "chg_v", "nob"))
p4_qty = dict(text=f"시장 추가 모델을 더하기 전 28S 물량은 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs로 27S 발주와 같습니다. 제외 후보 {CNT['cut']}개의 27S 발주 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs를 같은 지역 확대 후보 모델(한국 {mv['KOR']['to_n']}개, 중국 {mv['CHN']['to_n']}개)에 "
                   f"27S 발주 비율대로 나눴고, 모델마다 27S 발주의 50%까지만 늘렸고, 이 상한을 넘는 물량이 없어서 줄인 물량은 없습니다.",
              ev=CE("cut") + [R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"), R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)"),
                              R("plan.moves.KOR.to_n", "한국 물량을 받는 확대 후보 수"), R("plan.moves.CHN.to_n", "중국 물량을 받는 확대 후보 수")])

# ── 28S 추천 상품(확대 후보는 라벨값 하나로 판정 → 그 라벨값으로 묶음) ──
ROWS = PL["rows"]
SH = {"전체 · Front Small Logo": ("GRAPHIC_DETAIL", FSL, "ALL"), "한국 · 300~339g": ("FB_BAND", W300, "KOR")}
groups = {}
for m in up_m:
    inc = [r for r in ("KOR", "CHN") if ROWS[m["code"]][r] > (m["ord_kor"] if r == "KOR" else m["ord_chn"])]
    tags = [t for r in inc for t in m[r]["s_high"] if t in SH]
    groups.setdefault(tags[0] if tags else None, []).append(m)


def ev26_of(col, val, reg):
    out = []
    for cd, s in CY.items():
        if s["labels"].get(col) != val:
            continue
        if reg == "KOR" and s.get("kor_st") is None:
            continue
        out.append(cd)
    return out


rec_groups = []
for key, mm in sorted(groups.items(), key=lambda kv: -sum(ROWS[m["code"]]["KOR"] + ROWS[m["code"]]["CHN"] for m in kv[1])):
    q27 = {r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in mm)) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    qev = [{"ref": "calc.plan.rows (합계)", "value": q27[r], "label": f"{RN_[r]} 27S 발주 합계(pcs)"} for r in ("KOR", "CHN")] + \
          [{"ref": "calc.plan.rows (합계)", "value": q28[r], "label": f"{RN_[r]} 28S 추천 합계(pcs)"} for r in ("KOR", "CHN")] + \
          [{"ref": "calc.models27 (센 수)", "value": len(mm), "label": "이 묶음의 27S 모델 수"}]
    qty_txt = "·".join(f"{RN_[r]} {n0(q27[r])}pcs에서 {n0(q28[r])}pcs로" for r in ("KOR", "CHN") if q28[r] != q27[r])
    if key:
        col, val, reg = SH[key]
        x = O["singles"][col][val][reg]
        base = f"{x['n']}개의 판매율이 26S {f1(x['st'])}%, 25S 마감 {f1(x['ly_st'])}%로 두 해 모두 {RN_[reg] if reg != 'ALL' else 'MT 전체'} 평균보다 높았습니다."
        ev = [SR(col, val, reg, "n", "26S 모델 수"), SR(col, val, reg, "st", "26S 판매율"), SR(col, val, reg, "ly_st", "25S 마감 판매율")]
        if col == "GRAPHIC_DETAIL":
            why = (f"26S {FSL} 모델 {base} 다만 중국 판매율은 {f1(SV(col, val, 'CHN', 'st'))}%로 중국 평균과 5%p 넘게 차이 나지 않아, 이 묶음의 중국 물량을 늘리는 근거는 전체 판매율 판정뿐이라 신호로 봅니다. "
                   + (f"27S {FSL} 모델 중 26S {FSL} 모델과 같은 {W300} 원단을 쓴 모델은 없어, 두 시즌 모델은 그래픽 세부만 같습니다." if not fsl27_w300 else ""))
            ev += [SR(col, val, "CHN", "st", "26S 판매율")]
            title = f"그래픽 세부 {FSL}"
        else:
            why = f"한국 26S 원단 중량 {W300} 모델 {base} 26S 모델이 적어 신호로 보며, 중국에서는 이 중량의 판매율이 중국 평균과 5%p 넘게 차이 나지 않아 한국 물량만 늘립니다."
            title = f"한국 원단 중량 {W300}"
        ev26 = ev26_of(col, val, reg)
        region = RN_[reg]
    else:
        why, ev, title, ev26, region = "판매율이 높은 라벨값 하나에만 해당하고 판매율이 낮은 값이 없는 모델입니다.", [], "높은 라벨값에만 해당하는 모델", [], ""
    rec_groups.append(dict(title=title, region=region, why=dict(text=why, ev=ev), qty=dict(text=f"27S 모델 {len(mm)}개의 물량을 {qty_txt} 늘립니다.", ev=qev),
                           codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 판매율이 두 해 모두 높은 값에만 해당하는 모델 {CNT['up']}개는 물량을 늘리고, 나머지 {CNT['keep']}개는 27S 발주대로 추천합니다. "
                      f"확대 후보에 더하는 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs로, 제외 후보 {CNT['cut']}개에서 옮긴 물량과 같습니다. 확대 후보는 모두 조합이 아니라 라벨값 하나로 골랐고 맨투맨은 모델이 적어서, 이 판정은 신호로 읽습니다.",
                 ev=CE("judged", "rec", "up", "keep", "cut") + [{"ref": "calc.plan.rows (합계)", "value": add_reg[r], "label": f"{RN_[r]} 확대 후보에 더한 물량(pcs)"} for r in ("KOR", "CHN")])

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


LSC = CO["lifestyle"]
st_chn_g = next(x for x in LSC["Street"]["CHN"]["lo"] if x["family"] == "grey")
color_blocks = [
    dict(tag="한국 컬러", text=f"한국 컬러 단위(스타일 × 컬러) 판매율은 black이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%, 25S {f1(CO['region']['KOR']['ly_avg'])}%)보다 높았습니다. "
                             f"white는 26S {f1(FV('KOR','white','st'))}%로 한국 평균과 5%p 넘게 차이 나지 않았고, 나머지 컬러 계열은 한국 26S 컬러 단위가 계열마다 {FV('KOR','navy','n')}개 이하라 판단하지 않았습니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), R("color.region.KOR.ly_avg", "한국 컬러 단위 25S 평균 판매율"),
             FR("KOR", "white", "st", "26S 판매율"), FR("KOR", "navy", "n", "26S 컬러 단위 수")]),
    dict(tag="중국 컬러", text=f"중국 컬러 단위 판매율은 green이 26S {f1(FV('CHN','green','st'))}%, grey가 {f1(FV('CHN','grey','st'))}%로 두 해 모두 중국 평균(26S {f1(CO['region']['CHN']['avg'])}%)보다 낮았습니다. 두 계열 모두 26S 컬러 단위가 {FV('CHN','green','n')}개인 신호입니다. "
                             f"중국 white·black 판매율은 둘 다 {f1(FV('CHN','white','st'))}%로 중국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=[FR("CHN", "green", "st", "26S 판매율"), FR("CHN", "grey", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("CHN", "green", "n", "26S 컬러 단위 수"), FR("CHN", "white", "st", "26S 판매율")]),
    dict(tag="27S 발주 컬러 비중", text=f"27S 발주 모델 {CNT['n27']}개 전체의 한국 발주에서 black 컬러 비중은 {f1(MX('KOR','black')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%보다 낮습니다. "
                                   f"중국 27S 발주에서 pink 컬러 비중은 {f1(MX('CHN','pink')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','pink')[1]['sale_pct'])}%보다 낮지만, 중국 pink 판매율은 26S와 25S 결과가 엇갈려 늘리지 않습니다.",
         ev=CE("n27") + [MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "pink", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "pink", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="라이프스타일 안 컬러", text=f"중국 Street 모델 안에서는 grey 컬러 단위 판매율이 {f1(st_chn_g['st'])}%로 Street 중국 평균({f1(LSC['Street']['CHN']['avg'])}%)보다 낮았습니다. 다른 라이프스타일 안에서는 칸 평균과 8%p 이상 다른 컬러 계열이 없었습니다.",
         ev=[{"ref": "calc.color.lifestyle.Street.CHN.lo", "value": st_chn_g["st"], "label": "중국 Street · grey 판매율"}, {"ref": "calc.color.lifestyle.Street.CHN.avg", "value": LSC["Street"]["CHN"]["avg"], "label": "중국 Street 평균"}]),
    dict(tag="28S 컬러 물량", text=f"28S 컬러 물량은 모델마다 27S 컬러 발주에, 두 해 모두 확인된 컬러 계열은 그 계열 판매율이 지역 평균의 몇 배인지를 곱해 다시 나눴습니다. 그 결과 28S에 유지하는 27S 모델 기준으로 한국 black 비중은 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로, "
                                f"한국 white 비중은 {f1(FPV('KOR','white','pct27'))}%에서 {f1(FPV('KOR','white','pct28'))}%로 바뀝니다. 중국 green 비중은 27S {f1(FPV('CHN','green','pct27'))}%에서 28S {f1(FPV('CHN','green','pct28'))}%로, grey 비중은 {f1(FPV('CHN','grey','pct27'))}%에서 {f1(FPV('CHN','grey','pct28'))}%로 줄어듭니다.",
         ev=[FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "white", "pct27", "27S 비중(%)"), FPR("KOR", "white", "pct28", "28S 비중(%)"),
             FPR("CHN", "green", "pct27", "27S 비중(%)"), FPR("CHN", "green", "pct28", "28S 비중(%)"), FPR("CHN", "grey", "pct27", "27S 비중(%)"), FPR("CHN", "grey", "pct28", "28S 비중(%)")]),
]
top_color = dict(text=f"한국 black 컬러 판매율(26S {f1(FV('KOR','black','st'))}%)이 두 해 모두 한국 평균보다 높았는데 27S 한국 발주 전체의 black 비중({f1(MX('KOR','black')[1]['ord_pct'])}%)은 26S 한국 판매 비중({f1(MX('KOR','black')[1]['sale_pct'])}%)보다 낮기 때문에, 28S에 유지하는 27S 모델의 한국 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
_HL = re.compile(r"·(Heavy|Light)\)")
nm0 = lambda t: _HL.sub(")", str(t))
COLK = {"GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부", "GFX_SIZE": "그래픽 크기", "GFX_POS": "그래픽 위치", "FB_BAND": "원단 중량", "PRDT_WEIGHT": "제품 무게감",
        "WEAVE": "조직", "YARN_BAND": "원사 굵기", "RA": "텍스처(터치감)", "STRECH": "스트레치", "FINISHING_G": "후가공", "FUNCTION_G": "기능", "FABRIC_BLEND": "혼용", "NECK_TYPE": "넥 타입"}
NUMNAME = re.compile(r"\d+")
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: ("Stretch " + nm0(t)) if col == "STRECH" else (f"{COLK.get(col, col)} 없음" if nm0(t) == "없음" else nm0(t)))
    regs = []
    ev = []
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
        domf = lambda x: x.get("top_pct", 0) >= 50 and x.get("ex_top_st") is not None and x["st"] - x["ex_top_st"] >= 5   # 1위 모델을 빼면 5%p 넘게 내려가는 값만
        if domf(a1):
            nx = next(((v, x) for v, x in vs[1:] if not domf(x)), None)
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
            if nx and nx[0] != v9:
                dom += f" 그래서 실제로 가장 높은 값은 {nm(nx[0])} 모델 {nx[1]['n']}개의 {f1(nx[1]['st'])}%로 봅니다."
                ev += [{"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.st", "value": nx[1]["st"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.n", "value": nx[1]["n"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 모델 수"}]
        small = " 두 값 모두 모델이 4개 이하라 신호입니다." if a1["n"] <= 4 and a9["n"] <= 4 else ""
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}{small}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
        if small:
            ev.append({"ref": "calc.own.rules", "value": 4, "label": "신호로 보는 모델 수 상한"})
    if regs:
        txt = " ".join(regs)
        if col == "YARN_BAND":   # 라벨값 이름(30~32수·40수)에 든 숫자는 판매 숫자가 아니므로 이름 근거로 붙인다
            for k in sorted({int(x) for v in vals for x in NUMNAME.findall(str(v))}):
                ev.append({"ref": f"calc.own.singles.{col} (라벨값 이름)", "value": k, "label": f"원사 굵기 라벨값 이름에 든 숫자({k}수)"})
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=txt, ev=ev))

# ── 맨 위 결론 · PART 5 결정 ───────────────────────────────────────
cut_codes = [m["code"] for m in ms("제외 후보")]
chg_only = [m["code"] for m in ms("사양 변경")]
top_new = [
    dict(text=f"앞판(Front) 그래픽에 340g 이상 원단을 쓴 모델의 판매율이 한국·중국에서 26S와 25S 마감 두 해 연속 평균보다 낮았기 때문에(전체 26S {f1(CV('ALL',FX340,'st'))}%), 28S에는 27S 해당 모델 {CNT['fx27']}개 중 {CNT['cut']}개를 제외 후보로 두고 "
              f"그 물량을 {FSL} 모델(전체 26S 판매율 {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','st'))}%)을 포함한 확대 후보 {CNT['up']}개로 옮깁니다. 이 조합의 낮은 판매율에는 Mega Over 핏 영향이 섞였을 수 있어, 원단을 {W300} 쪽으로 바꿔 남기는 안도 함께 검토합니다.",
         ev=CE("fx27", "cut", "up") + [CR("ALL", FX340, "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FSL, "ALL", "st", "26S 판매율")]),
    dict(text=f"한국에서 원단 중량 {W300} 모델의 판매율이 26S {f1(SV('FB_BAND',W300,'KOR','st'))}%, 25S 마감 {f1(SV('FB_BAND',W300,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았기 때문에, 28S 한국 배정 모델은 {W300} 원단을 기본으로 두고 "
              f"340g 이상 앞판 그래픽 모델 {CNT['change']}개는 원단을 {W300} 쪽으로 바꾸는 안을 검토합니다. 중국에서는 원단 중량별 판매율이 중국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=CE("change") + [SR("FB_BAND", W300, "KOR", "st", "26S 판매율"), SR("FB_BAND", W300, "KOR", "ly_st", "25S 마감 판매율")]),
    top_color,
    dict(text=f"27S 맨투맨 모델 중 한국과 중국 판정이 갈린 모델이 없기 때문에, 28S에서 지역 사이로 옮기는 물량은 없습니다. 다만 Off Shoulder 넥 모델의 26S 판매율은 한국 {f1(SV('NECK_TYPE','Off Shoulder','KOR','st'))}%, 중국 {f1(SV('NECK_TYPE','Off Shoulder','CHN','st'))}%로 갈렸으므로(모델 {SV('NECK_TYPE','Off Shoulder','KOR','n')}개, 26S만), "
              f"27S Off Shoulder 모델 {CNT['off27']}개의 지역 물량은 2027년 4월 27S 판매율을 본 뒤 정합니다.",
         ev=CE("off27") + [SR("NECK_TYPE", "Off Shoulder", "KOR", "st", "26S 판매율"), SR("NECK_TYPE", "Off Shoulder", "CHN", "st", "26S 판매율"), SR("NECK_TYPE", "Off Shoulder", "KOR", "n", "26S 모델 수")]),
]

p5 = [
    dict(text=f"제외 후보 {CNT['cut']}개({', '.join(nm27(c) for c in cut_codes)})를 뺄지, 원단 중량을 {W300} 쪽으로 바꿔 남길지 정합니다. 앞판 그래픽 × 340g 이상 26S 모델 {CNT['fx26']}개 중 {CNT['fx26_mega']}개가 Street × Mega Over 핏이었고, "
              f"27S 해당 모델에는 Mega Over 핏이 없습니다. {nm27(chg_only[0]) if chg_only else ''}도 같은 조합이라 같은 기준으로 정합니다.",
         ev=CE("cut", "fx26", "fx26_mega")),
    dict(text=f"중국 확대 후보 {CNT['up_chn']}개에 더한 {n0(add_reg['CHN'])}pcs를 그대로 받을지 정합니다. {FSL} 모델의 중국 26S 판매율({f1(SV('GRAPHIC_DETAIL',FSL,'CHN','st'))}%)은 중국 평균과 차이가 작았고, 중국 매장 조사에서 Wellness 평가가 가장 낮았습니다. 받지 않으면 28S 중국 발주가 그만큼 줄어듭니다.",
         ev=CE("up_chn") + [{"ref": "calc.plan.rows (합계)", "value": add_reg["CHN"], "label": "중국 확대 후보에 더한 물량(pcs)"}, SR("GRAPHIC_DETAIL", FSL, "CHN", "st", "26S 판매율")]),
    dict(text=f"{BM} 27S 모델 {CNT['bm27']}개(중국 27S 발주 {n0(bm27_chn)}pcs)는 26S 판매율이 세 곳 모두 낮았지만 25S 마감 판매율은 평균과 거의 같아, 판정 규칙상 27S 발주대로 둡니다. 2027년 4월 27S 판매율에서도 중국 평균보다 낮으면 28S 중국 물량을 줄입니다.",
         ev=CE("bm27") + [{"ref": "calc.models27 (합계)", "value": bm27_chn, "label": f"{BM} 27S 모델 중국 발주 합계(pcs)"}]),
    dict(text="2027년 4월 27S 판매율로 확인할 것: 한국 Off Shoulder·Double Knit·Stretch O 신호(26S만), 크롭·Slim 시험 모델 3FMTA0971, 27S에 처음 나온 조직(Rib·Waffle·Tricot·Jacquard)과 원단 중량 260~299g 모델.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다. 25S 마감 확인 규칙은 라벨값 하나와 같습니다.",
         "조합 효과: 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율과 실제 판매율의 차이입니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합이나 높은 라벨값에만 해당하면 확대 후보입니다. 판매율이 높은 조합과 한 값만 다르고 그 값이 그 지역에서 낮은 값이면 사양을 바꿀 수 있는 모델로 표시합니다.",
         "28S 물량: 지역 재배정은 낮은 지역 발주를 높은 지역으로 옮기되 높은 지역 27S 발주의 50%까지만 옮기고, 남는 양이 300pcs 또는 10% 미만이면 함께 옮깁니다. 제외 후보 물량은 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양은 줄입니다.",
         "맨투맨 표본: 26S 모델이 적어 모델 3~4개 값과 '26S만' 값은 신호로 적고, 28S 물량 판단은 2027년 4월 27S 판매율로 다시 확인합니다."]
cyl = list(CY.values())
cnt_of = lambda k: Counter(s["labels"].get(k) for s in cyl)
one = []
for k in ("UPF", "WASHED", "SLOT1_NM"):
    v, n = cnt_of(k).most_common(1)[0]
    one.append(f"{ {'UPF': 'UPF', 'WASHED': '워싱(빈티지)', 'SLOT1_NM': '시즌감'}[k]} {n}개({v})")
neck = cnt_of("NECK_TYPE")
kor_n = sum(1 for s in cyl if s.get("kor_st") is not None)
gaps = [f"UPF·워싱(빈티지)·시즌감은 26S 모델 {len(cyl)}개 중 가장 많은 값을 가진 모델이 각각 " + "·".join(one) + "라 거의 모든 모델이 같은 값이어서 판단하지 않았습니다.",
        f"넥 타입은 Round {neck.get('Round', 0)}개, Off Shoulder {neck.get('Off Shoulder', 0)}개 외의 값(" + "·".join(f"{k} {v}개" for k, v in neck.items() if k not in ("Round", "Off Shoulder")) + ")이 모델 3개 미만이라 Round와 Off Shoulder만 판정했습니다. 텍스처(터치감)도 Ra-Lv3 외 값은 모델이 3개 미만이었고, 기능은 26S 모델 대부분이 기능 없음이었습니다.",
        f"26S 맨투맨 {len(cyl)}개 중 한국 판매율이 있는 모델은 {kor_n}개뿐이라, 한국 판정은 대부분 모델 3~5개짜리 값에서 나왔습니다.",
        "'확실' 판정은 25S 마감 판매율이 같은 쪽이기만 하면 붙습니다. "
        f"{BM}(25S 마감 전체 {f1(SV('GRAPHIC',BM,'ALL','ly_st'))}%, 평균 {f1(LA['ALL'])}%)와 한국 340g 이상(25S 마감 {f1(SV('FB_BAND',W340,'KOR','ly_st'))}%, 평균 {f1(LA['KOR'])}%)은 25S 차이가 매우 작아, 26S에서만 뚜렷한 결과로 읽어야 합니다.",
        "27S 모델에는 26S에 없거나 26S 모델이 3개 미만이라 판정하지 않은 값이 있어 근거가 없었습니다: " + " / ".join(f"{COLK[c]} {'·'.join(v)}" for c, v in new_vals.items() if v) + f". 근거 없음 모델 {CNT['nob']}개는 대부분 이 때문입니다.",
        f"컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다. 특히 중국 컬러 단위 평균(26S {f1(CO['region']['CHN']['avg'])}%, 25S {f1(CO['region']['CHN']['ly_avg'])}%)은 중국 스타일 단위 평균(26S {f1(A['CHN'])}%, 25S 마감 {f1(LA['CHN'])}%)보다 크게 높습니다.",
        "티몰 상품에는 라벨이 없어 상품명 키워드로 사양을 나눴습니다. 상품명에 키워드가 없는 상품은 그 사양이 없는 상품으로 셌습니다.",
        "27S 모델의 '이전 모델' 칸은 대부분 메모여서, 26S 원래 모델의 판매율로 제외 후보를 걸러내지 못했습니다."]

head_lines = [
    f"앞판 그래픽 × 340g 이상 모델의 판매율이 한국·중국 모두 두 해 연속 평균보다 낮았기 때문에, 28S에는 27S 발주 맨투맨 {CNT['judged']}개 중 이 조합에만 해당하는 {CNT['cut']}개를 빼고 {CNT['rec']}개를 추천합니다.",
    f"· 늘릴 모델 {CNT['up']}개 — {FSL}(전체 26S 판매율 {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FSL,'ALL','ly_st'))}%) 모델과 한국 원단 중량 {W300}(한국 26S 판매율 {f1(SV('FB_BAND',W300,'KOR','st'))}%) 모델입니다. 모두 라벨값 하나로 골라서 신호로 봅니다.",
    f"· 뺄 모델 {CNT['cut']}개 — {', '.join(cut_codes)}의 27S 발주 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs를 늘릴 모델로 옮깁니다. 이 조합의 낮은 판매율에는 Mega Over 핏 영향이 섞였을 수 있어, 원단을 {W300} 쪽으로 바꿔 남기는 안도 함께 봅니다.",
    f"· 원단 — 한국 배정 모델은 {W300} 원단을 기본으로 두고, 340g 이상 앞판 그래픽 모델은 {W300} 쪽으로 바꾸는 안을 검토합니다.",
    f"· {BM} — 26S 판매율은 세 곳 모두 낮았지만 25S 마감은 평균과 비슷해, 27S 모델 {CNT['bm27']}개는 27S 판매율을 본 뒤 정합니다.",
    f"· 컬러 — 28S에 유지하는 27S 모델의 한국 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
    f"· 시장 추가 전 28S 물량 — 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs로 27S 발주와 같고, 확대 후보에 더하는 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "cut", "rec", "up", "bm27") + [SR("GRAPHIC_DETAIL", FSL, "ALL", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FSL, "ALL", "ly_st", "25S 마감 판매율"), SR("FB_BAND", W300, "KOR", "st", "26S 판매율"),
                                                                    R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)"),
                                                                    FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
                + [{"ref": "calc.plan.rows (합계)", "value": add_reg[r], "label": f"{RN_[r]} 늘리는 물량(pcs)"} for r in ("KOR", "CHN")])
out = dict(stem=STEM, title="MT 28S — 이너 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-20",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           cut_note=dict(text=f"27S 모델 {CNT['cut']}개는 발주한 한국·중국 모두에서 판매율이 낮은 조합(앞판 그래픽 × 340g 이상)에만 해당해 28S 추천에서 뺐습니다. 두 모델 모두 원단 중량을 {W300} 쪽으로 바꾸면 한국에서 판매율이 높은 쪽 값에 해당합니다.",
                         ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
print("groups", [(g["title"], g["codes"]) for g in rec_groups])
