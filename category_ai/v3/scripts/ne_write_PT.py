"""12/20 새 판 PT_28S 원고 — ne_write_TS.py 와 같은 틀. 숫자는 review/new/PT_28S_calc.json 에서 바로 가져오고, 블록마다 근거 경로(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
PT 사정: 26S 모델 28개로 표본이 작고, 27S 확대 후보 22개 중 대부분이 Stretch O 하나를 공유한다 → 강한 신호 22개가 아니라 근거 하나로 쓴다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_PT.py  →  analysis/new/PT_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "review/new/PT_28S_calc.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
PACK_DIR = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PACK = json.loads((PACK_DIR / "PT_28S.json").read_text(encoding="utf-8"))
CY = PACK["internal"]["styles"]["cy_all"]


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def R(path, label):
    return {"ref": "calc." + path, "value": get(path), "label": label}


RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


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


def f1(x):
    return f"{x:.1f}"


def n0(x):
    return f"{round(x):,}"


A = O["avg"]
LA = O["ly_avg"]
avg_ev = [R("own.avg.ALL", "PT 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "PT 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
mi_ = {m["code"]: i for i, m in enumerate(M)}
up_m = ms("확대 후보")
hold_m = ms("유지(판단 보류)")
mv = PL["moves"]
DK, FT, SO, SX, CT = "Double Knit", "French Terry", "O", "X", "Cool Touch"
Y40 = "40수 이상(가는 실)"
DKSO = "Double Knit × Stretch O"

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "mid": 0, "mid_cut": 0, "mono": 0, "mono_soft": 0, "change": len(PL["change"]),
       "none": cnt.get("27S 발주 없음", 0), "cut_chn": sum(1 for m in ms("제외 후보") if not m["ord_kor"]), "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       # PT 전용
       "so27": sum(1 for m in M if m["labels"].get("STRECH") == SO), "dk27": sum(1 for m in M if m["labels"].get("WEAVE") == DK),
       "ft27": sum(1 for m in M if m["labels"].get("WEAVE") == FT), "sx27": sum(1 for m in M if m["labels"].get("STRECH") == SX),
       "up_so": sum(1 for m in up_m if m["labels"].get("STRECH") == SO), "up_dk": sum(1 for m in up_m if m["labels"].get("WEAVE") == DK),
       "up_single": sum(1 for m in up_m if not (m["KOR"]["high"] or m["CHN"]["high"])),
       "hold_sx": sum(1 for m in hold_m if m["labels"].get("STRECH") == SX), "hold_ft": sum(1 for m in hold_m if m["labels"].get("WEAVE") == FT),
       "chg_sx": sum(1 for cd in PL["change"] if any(x["col"] == "STRECH" for x in M[mi_[cd]]["change"])),
       "ct27": sum(1 for m in M if "Cool Touch" in str(m["labels"].get("FUNCTION_G"))),
       "eff_neg": sum(1 for f in O["combos"]["ALL"] if f["verdict"] == "확실" and f["effect"] < 0), "conf_all": sum(1 for f in O["combos"]["ALL"] if f["verdict"] == "확실")}
CNT["judged"] = CNT["n27"] - CNT["none"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "mid": "(TS 전용) 중형 그래픽 모델 수", "mid_cut": "(TS 전용) 중형 그래픽 제외 후보 수", "mono": "(TS 전용) Monogram Aop 모델 수", "mono_soft": "(TS 전용) Soft 유연 가공 Monogram 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "so27": "27S Stretch O 모델 수", "dk27": "27S Double Knit 모델 수", "ft27": "27S French Terry 모델 수", "sx27": "27S Stretch X 모델 수",
      "up_so": "확대 후보 중 Stretch O 모델 수", "up_dk": "확대 후보 중 Double Knit 모델 수", "up_single": "확대 후보 중 높은 조합 없이 라벨값 하나로만 판정된 모델 수",
      "hold_sx": "유지(판단 보류) 중 Stretch X 모델 수", "hold_ft": "유지(판단 보류) 중 French Terry 모델 수", "chg_sx": "사양 변경 표시 중 Stretch X를 O로 바꾸는 모델 수",
      "ct27": "27S Cool Touch 포함 모델 수", "eff_neg": "PT 전체 확실 조합 중 조합 효과가 음수인 조합 수", "conf_all": "PT 전체 확실 조합 수"}
CE = lambda *ks: [{"ref": "calc.models27 (센 수)", "value": CNT[k], "label": CL[k]} for k in ks]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S PT 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. 아래에서는 모든 라벨값과 조합의 판매율을 같은 지역의 이 평균과 비교했습니다. 26S PT 모델은 {O['n26']}개뿐이라, 모델이 서너 개인 라벨값은 '신호'로만 읽습니다.",
                ev=avg_ev + [R("own.n26", "26S PT 모델 수")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 칸 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. 25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. 그래픽 세부·비침 칸은 26S에 원단 이름이 적혀 있거나 비어 있어 판단에서 뺐습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="조직", text=f"Double Knit 모델의 26S 판매율은 PT 전체 {f1(SV('WEAVE',DK,'ALL','st'))}%, 한국 {f1(SV('WEAVE',DK,'KOR','st'))}%, 중국 {f1(SV('WEAVE',DK,'CHN','st'))}%로 세 기준 모두 같은 지역 평균보다 높았습니다. 25S 마감 판매율도 전체 {f1(SV('WEAVE',DK,'ALL','ly_st'))}%, 한국 {f1(SV('WEAVE',DK,'KOR','ly_st'))}%, 중국 {f1(SV('WEAVE',DK,'CHN','ly_st'))}%로 평균보다 높았지만, 25S 마감 평균(전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%)과 비교한 차이는 26S 차이보다 훨씬 작았습니다. 반대로 French Terry 모델의 전체 판매율은 26S {f1(SV('WEAVE',FT,'ALL','st'))}%, 25S 마감 {f1(SV('WEAVE',FT,'ALL','ly_st'))}%로 두 해 모두 PT 전체 평균보다 낮았습니다.",
         ev=[SR("WEAVE", DK, r, k, l) for r in ("ALL", "KOR", "CHN") for k, l in (("st", "26S 판매율"), ("ly_st", "25S 마감 판매율"))] + avg_ev[3:] + [SR("WEAVE", FT, "ALL", "st", "26S 판매율"), SR("WEAVE", FT, "ALL", "ly_st", "25S 마감 판매율")]),
    dict(tag="스트레치", text=f"Stretch O 모델의 26S 판매율은 한국 {f1(SV('STRECH',SO,'KOR','st'))}%, 중국 {f1(SV('STRECH',SO,'CHN','st'))}%로 두 지역 모두 평균보다 높았고, Stretch X 모델은 한국 {f1(SV('STRECH',SX,'KOR','st'))}%, 중국 {f1(SV('STRECH',SX,'CHN','st'))}%로 낮았습니다. 25S 마감에서도 방향은 같았습니다(Stretch O 한국 {f1(SV('STRECH',SO,'KOR','ly_st'))}%, 중국 {f1(SV('STRECH',SO,'CHN','ly_st'))}%). 다만 26S Stretch O 모델 {SV('STRECH',SO,'ALL','n')}개 중 {CV('ALL',DKSO,'n')}개가 Double Knit 모델이라, Stretch O와 Double Knit의 결과는 사실상 같은 모델 묶음의 결과입니다.",
         ev=[SR("STRECH", SO, "KOR", "st", "26S 판매율"), SR("STRECH", SO, "CHN", "st", "26S 판매율"), SR("STRECH", SX, "KOR", "st", "26S 판매율"), SR("STRECH", SX, "CHN", "st", "26S 판매율"),
             SR("STRECH", SO, "KOR", "ly_st", "25S 마감 판매율"), SR("STRECH", SO, "CHN", "ly_st", "25S 마감 판매율"), SR("STRECH", SO, "ALL", "n", "26S 모델 수"), CR("ALL", DKSO, "n", "26S 모델 수")]),
    dict(tag="중국 기능·중량·시즌감", text=f"중국 판매율은 Cool Touch 모델이 26S {f1(SV('FUNCTION_G',CT,'CHN','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',CT,'CHN','ly_st'))}%, 원단 중량 260g 미만 모델이 26S {f1(SV('FB_BAND','<260g','CHN','st'))}%, 25S 마감 {f1(SV('FB_BAND','<260g','CHN','ly_st'))}%, 시즌감 Hot Summer 모델이 26S {f1(SV('SLOT1_NM','Hot Summer','CHN','st'))}%, 25S 마감 {f1(SV('SLOT1_NM','Hot Summer','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다. 그러나 26S 중국 모델이 각각 {SV('FUNCTION_G',CT,'CHN','n')}개, {SV('FB_BAND','<260g','CHN','n')}개, {SV('SLOT1_NM','Hot Summer','CHN','n')}개뿐이고 서로 겹치는 모델이 많아, 세 결과를 '가볍고 시원한 여름 팬츠가 중국에서 잘 팔렸다'는 신호 하나로 읽습니다.",
         ev=[SR("FUNCTION_G", CT, "CHN", "st", "26S 판매율"), SR("FUNCTION_G", CT, "CHN", "ly_st", "25S 마감 판매율"), SR("FB_BAND", "<260g", "CHN", "st", "26S 판매율"), SR("FB_BAND", "<260g", "CHN", "ly_st", "25S 마감 판매율"),
             SR("SLOT1_NM", "Hot Summer", "CHN", "st", "26S 판매율"), SR("SLOT1_NM", "Hot Summer", "CHN", "ly_st", "25S 마감 판매율"), SR("FUNCTION_G", CT, "CHN", "n", "26S 모델 수"), SR("FB_BAND", "<260g", "CHN", "n", "26S 모델 수"), SR("SLOT1_NM", "Hot Summer", "CHN", "n", "26S 모델 수")]),
    dict(tag="텍스처(Ra)", text=f"텍스처 Ra-Lv3 모델 {SV('RA','Ra-Lv3','ALL','n')}개의 전체 판매율은 26S {f1(SV('RA','Ra-Lv3','ALL','st'))}%로 PT 전체 평균보다 낮았습니다. 그런데 25S 마감 판매율은 {f1(SV('RA','Ra-Lv3','ALL','ly_st'))}%로 PT 25S 마감 평균 {f1(LA['ALL'])}%와 거의 같았습니다. 그래서 Ra-Lv3는 '확실 낮음'으로 판정됐지만 실제 근거는 26S 한 해입니다. Ra-Lv2 모델 {SV('RA','Ra-Lv2','KOR','n')}개의 한국 26S 판매율은 {f1(SV('RA','Ra-Lv2','KOR','st'))}%로 높았지만 25S 마감 모델이 {SV('RA','Ra-Lv2','ALL','ly_n')}개뿐이라 26S 결과만 있습니다.",
         ev=[SR("RA", "Ra-Lv3", "ALL", "n", "26S 모델 수"), SR("RA", "Ra-Lv3", "ALL", "st", "26S 판매율"), SR("RA", "Ra-Lv3", "ALL", "ly_st", "25S 마감 판매율"), avg_ev[3],
             SR("RA", "Ra-Lv2", "KOR", "n", "26S 모델 수"), SR("RA", "Ra-Lv2", "KOR", "st", "26S 판매율"), SR("RA", "Ra-Lv2", "ALL", "ly_n", "25S 마감 모델 수")]),
    dict(tag="엇갈림", text=f"제품 무게감 Light 모델의 한국 판매율은 26S {f1(SV('PRDT_WEIGHT','Light','KOR','st'))}%로 한국 평균보다 높았지만, 25S 마감은 {f1(SV('PRDT_WEIGHT','Light','KOR','ly_st'))}%로 한국 25S 마감 평균 {f1(LA['KOR'])}%보다 낮았습니다. 두 해 결과가 반대이므로 Light는 28S 판단에 쓰지 않습니다. 27S 모델은 제품 무게감 칸이 거의 비어 있어 이 값으로 27S 모델을 고를 수도 없습니다.",
         ev=[SR("PRDT_WEIGHT", "Light", "KOR", "st", "26S 판매율"), SR("PRDT_WEIGHT", "Light", "KOR", "ly_st", "25S 마감 판매율"), avg_ev[4]]),
]

K_CN = [DKSO, "Double Knit × Cool Touch", f"Double Knit × {Y40}"]
combos = [
    dict(tag="한국 높음", text=f"한국에서 두 해 모두 평균보다 높았던 조합은 Double Knit × Stretch O 하나였습니다. 이 조합 모델 {CV('KOR',DKSO,'n')}개의 한국 판매율은 26S {f1(CV('KOR',DKSO,'st'))}%, 25S 마감 {f1(CV('KOR',DKSO,'ly_st'))}%였고, 한국 입고가 가장 많은 모델을 빼면 26S 판매율이 {f1(CV('KOR',DKSO,'ex_top_st'))}%로 더 높았습니다. 25S 마감 판매율은 한국 25S 마감 평균 {f1(LA['KOR'])}%보다 조금 높은 수준입니다.",
         ev=[CR("KOR", DKSO, "n", "26S 모델 수"), CR("KOR", DKSO, "st", "26S 판매율"), CR("KOR", DKSO, "ly_st", "25S 마감 판매율"), CR("KOR", DKSO, "ex_top_st", "입고 1위 뺀 26S 판매율"), avg_ev[4]]),
    dict(tag="중국 높음", text=f"중국에서는 Double Knit × Cool Touch 모델 {CV('CHN',K_CN[1],'n')}개가 26S {f1(CV('CHN',K_CN[1],'st'))}%, 25S 마감 {f1(CV('CHN',K_CN[1],'ly_st'))}%, Double Knit × Stretch O 모델 {CV('CHN',DKSO,'n')}개가 26S {f1(CV('CHN',DKSO,'st'))}%, 25S 마감 {f1(CV('CHN',DKSO,'ly_st'))}%, {K_CN[2]} 모델 {CV('CHN',K_CN[2],'n')}개가 26S {f1(CV('CHN',K_CN[2],'st'))}%, 25S 마감 {f1(CV('CHN',K_CN[2],'ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다. 세 조합 모두 Double Knit가 들어 있습니다.",
         ev=[CR("CHN", k, f, l) for k in (K_CN[1], DKSO, K_CN[2]) for f, l in (("n", "26S 모델 수"), ("st", "26S 판매율"), ("ly_st", "25S 마감 판매율"))]),
    dict(tag="전체 높음", text=f"PT 전체에서는 Double Knit × Stretch O 모델 {CV('ALL',DKSO,'n')}개의 판매율이 26S {f1(CV('ALL',DKSO,'st'))}%, 25S 마감 {f1(CV('ALL',DKSO,'ly_st'))}%였고, Stretch O × Cool Touch 모델 {CV('ALL','Stretch O × Cool Touch','n')}개도 26S {f1(CV('ALL','Stretch O × Cool Touch','st'))}%, 25S 마감 {f1(CV('ALL','Stretch O × Cool Touch','ly_st'))}%로 두 해 모두 PT 전체 평균보다 높았습니다. 27S에는 Double Knit × Stretch O 모델이 {CV('ALL',DKSO,'ny_n')}개, Stretch O × Cool Touch 모델이 {CV('ALL','Stretch O × Cool Touch','ny_n')}개 있습니다.",
         ev=[CR("ALL", DKSO, "n", "26S 모델 수"), CR("ALL", DKSO, "st", "26S 판매율"), CR("ALL", DKSO, "ly_st", "25S 마감 판매율"), CR("ALL", "Stretch O × Cool Touch", "n", "26S 모델 수"),
             CR("ALL", "Stretch O × Cool Touch", "st", "26S 판매율"), CR("ALL", "Stretch O × Cool Touch", "ly_st", "25S 마감 판매율"), CR("ALL", DKSO, "ny_n", "27S 발주 모델 수"), CR("ALL", "Stretch O × Cool Touch", "ny_n", "27S 발주 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


DKCT = "Double Knit × Cool Touch"
effects = [
    dict(tag="함께 써도 더 오르지 않음", text=f"Double Knit와 Stretch O는 따로 보면 둘 다 판매율이 높았지만, 두 사양을 함께 쓴 모델 {CV('ALL',DKSO,'n')}개의 전체 판매율은 26S {f1(CV('ALL',DKSO,'st'))}%로 단독 값으로 예상한 {f1(CV('ALL',DKSO,'expect'))}%보다 {f1(-CV('ALL',DKSO,'effect'))}%p 낮았습니다. 두 라벨값을 가진 모델이 대부분 겹치기 때문입니다. 그래서 이 조합은 두 사양의 효과를 더한 결과가 아니라, 같은 모델 묶음을 두 번 센 결과로 봅니다. PT 전체에서 두 해 모두 높았던 조합 {CNT['conf_all']}개 중 조합 효과가 음수인 조합은 {CNT['eff_neg']}개입니다.",
         ev=[CR("ALL", DKSO, "n", "26S 모델 수"), CR("ALL", DKSO, "st", "26S 판매율"), CR("ALL", DKSO, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", DKSO)] + CE("conf_all", "eff_neg")),
    dict(tag="함께 써도 더 오르지 않음", text=f"Double Knit × Cool Touch 모델 {CV('ALL',DKCT,'n')}개의 전체 판매율도 26S {f1(CV('ALL',DKCT,'st'))}%로 단독 값으로 예상한 {f1(CV('ALL',DKCT,'expect'))}%보다 {f1(-CV('ALL',DKCT,'effect'))}%p 낮았습니다. Cool Touch를 Double Knit에 더해도 판매율이 더 오른다는 근거는 없으며, 27S에는 이 조합 모델이 {CV('ALL',DKCT,'ny_n')}개 있습니다.",
         ev=[CR("ALL", DKCT, "n", "26S 모델 수"), CR("ALL", DKCT, "st", "26S 판매율"), CR("ALL", DKCT, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", DKCT), CR("ALL", DKCT, "ny_n", "27S 발주 모델 수")]),
]
SW = "Street × Wide"
sw = O["cells"][SW]
cells_note = dict(text=f"라이프스타일 × 핏 칸은 28S 구성의 틀로만 씁니다. 표에는 칸마다 판매율이 같은 칸 평균과 8%p 이상 다르고 해당 모델 3개 이상인 사양만 남겼습니다. PT에서는 Street × Wide 칸 하나만 남았습니다. 이 칸 모델 {sw['n']}개의 26S 판매율은 전체 {f1(sw['st']['ALL'])}%, 한국 {f1(sw['st']['KOR'])}%로 PT 평균보다 낮았고, 27S에는 이 칸 모델이 {sw['ny_n']}개 있습니다. 칸 안에서 원단 중량 300~339g 모델 {sw['spec'][0]['n']}개의 한국 판매율은 {f1(sw['spec'][0]['st'])}%였지만, 모델 수가 적어 신호로만 봅니다.",
                  ev=[R(f"own.cells.{SW}.n", "Street × Wide 26S 모델 수"), R(f"own.cells.{SW}.st.ALL", "Street × Wide 전체 26S 판매율"), R(f"own.cells.{SW}.st.KOR", "Street × Wide 한국 26S 판매율"),
                      R(f"own.cells.{SW}.ny_n", "Street × Wide 27S 모델 수"), R(f"own.cells.{SW}.spec.0.n", "칸 안 300~339g 모델 수"), R(f"own.cells.{SW}.spec.0.st", "칸 안 300~339g 한국 판매율")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
rl = MK["red"]["latest"]
vc = MK["voc_cn"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
ST, ZJ, FN, SL, OV, GM = "Stretch(弹力)", "조직(华夫·罗纹·提花)", "기능(速干·凉感·冰丝)", "Slim(修身)", "Over(宽松·oversize)", "기모(加绒·磨毛)"
KB = {"st": "Stretch(스판)", "fn": "기능(쿨·드라이·UV)", "gm": "기모(기모·브러쉬)", "zj": "조직(와플·립)"}
p2 = [
    dict(src="티몰", title="중국 티몰은 Stretch·조직감 있는 팬츠의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 PT 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. Stretch(弹力) 키워드 상품은 상품 수의 {f1(tm[ST]['n_pct'])}%, 판매량의 {f1(tm[ST]['qty_pct'])}%였고, 상품당 판매량은 전체 평균의 {tm[ST]['per_vs_all']}%였습니다. 와플·립·자카드 같은 조직 키워드 상품의 상품당 판매량은 전체 평균의 {tm[ZJ]['per_vs_all']}%, Slim 키워드는 {tm[SL]['per_vs_all']}%, Over 키워드는 {tm[OV]['per_vs_all']}%, 기능 키워드는 {tm[FN]['per_vs_all']}%였습니다.",
         compare="MLB 중국 판매에서 Stretch O 모델의 판매율이 높았던 결과는 티몰에서 Stretch 상품이 많이 팔린 결과와 같습니다. 반면 MLB 중국에서 Cool Touch 모델 판매율이 높았던 결과는 티몰 기능 키워드 상품의 상품당 판매량이 평균보다 적었던 결과와 다릅니다. 티몰 상위 상품에는 몸에 붙는 Slim·플레어 팬츠가 많아, 여유 핏 위주인 MLB 구성과도 다릅니다.",
         use="28S 중국 배정 모델은 Stretch O를 기본 사양으로 둡니다. 기능(Cool Touch) 모델 수는 27S 판매율을 본 뒤 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), R(f"market.tmall.kw.{ST}.n_pct", "Stretch 키워드 상품 비중(%)"), R(f"market.tmall.kw.{ST}.qty_pct", "Stretch 키워드 판매량 비중(%)"), R(f"market.tmall.kw.{ST}.per_vs_all", "Stretch 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{ZJ}.per_vs_all", "조직 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{SL}.per_vs_all", "Slim 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{OV}.per_vs_all", "Over 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{FN}.per_vs_all", "기능 키워드 상품당 판매량(전체 평균을 100으로 본 값)")],
         imgs=[x for k in (ST, ZJ) for x in tm[k]["top"][:2]], verdict={"Stretch": "같음", "조직": "확인 필요", "기능": "다름", "핏": "다름"}),
    dict(src="무신사", title="무신사 랭킹에서 track pants의 랭킹 점수가 sweatpants보다 높았습니다",
         saw=f"무신사 PT 랭킹 상품 {mu['n']}개 중 sweatpants는 {f1(mu['design']['sweatpants']['pct'])}%, track pants는 {f1(mu['design']['track pants']['pct'])}%, Jogger Pants는 {f1(mu['design']['Jogger Pants']['pct'])}%였습니다. 랭킹 점수 가운데값은 track pants {mu['design']['track pants']['pts_med']:.0f}점, Jogger Pants {mu['design']['Jogger Pants']['pts_med']:.0f}점, sweatpants {mu['design']['sweatpants']['pts_med']:.0f}점이었습니다.",
         compare="MLB 26S PT는 Double Knit·French Terry 원단의 sweatpants가 대부분이라, 무신사에서 점수가 높았던 track pants와 직접 비교할 자사 판매가 없습니다. 27S에 새로 들어간 Tricot 모델이 track pants에 가까운 모델입니다.",
         use="28S 한국 track pants(Tricot) 모델 수는 27S Tricot 모델의 판매율을 본 뒤 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.sweatpants.pct", "sweatpants 비중(%)"), R("market.musinsa.design.track pants.pct", "track pants 비중(%)"), R("market.musinsa.design.Jogger Pants.pct", "Jogger Pants 비중(%)"),
             R("market.musinsa.design.track pants.pts_med", "track pants 랭킹 점수 가운데값"), R("market.musinsa.design.Jogger Pants.pts_med", "Jogger Pants 랭킹 점수 가운데값"), R("market.musinsa.design.sweatpants.pts_med", "sweatpants 랭킹 점수 가운데값")],
         verdict={"조직": "확인 필요"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 평점이 가장 낮은 주제는 마감·품질이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다. 낮은 평점 후기에는 원단이 너무 얇아 무릎이 늘어날 것 같다는 내용이 있었습니다.",
         compare="무신사 후기에는 MLB Double Knit·Stretch O 모델 판매율이 높았던 결과를 직접 확인할 내용이 없습니다. 원단이 얇아 늘어난다는 불만이 있으므로, Stretch O 원단을 쓸 때는 회복력을 함께 봐야 합니다.",
         use="28S Stretch O 모델은 품평에서 무릎 늘어남(회복력) 시험 결과를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), {"ref": "calc.market.musinsa.reviews", "value": rv["핏·사이즈"]["mention_pct"], "label": "핏·사이즈 언급 비중(%)"},
             {"ref": "calc.market.musinsa.reviews", "value": rv["기장"]["mention_pct"], "label": "기장 언급 비중(%)"}, {"ref": "calc.market.musinsa.reviews", "value": low_t["avg_grade"], "label": f"{low_t['theme']} 평균 평점"}],
         verdict={"핏": "확인 필요", "Stretch": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 카탈로그의 PT 상품명에는 기모가 많았고 스판·기능은 드물었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 PT 상품 {n0(br['n'])}개 중 상품명에 기모가 들어간 상품은 {f1(br['kw'][KB['gm']]['pct'])}%, 와플·립 같은 조직 이름이 들어간 상품은 {f1(br['kw'][KB['zj']]['pct'])}%였습니다. 기능(쿨·드라이·UV) 키워드는 {f1(br['kw'][KB['fn']]['pct'])}%, 스판 키워드는 {f1(br['kw'][KB['st']]['pct'])}%였습니다.",
         compare="경쟁사 상품명에는 스판·기능 같은 사양을 거의 적지 않아, MLB Stretch O·Cool Touch 모델 판매율이 높았던 결과를 경쟁사 카탈로그로는 확인할 수 없습니다. 기모 상품이 많은 결과는 시즌을 나누지 않은 카탈로그라서 S/S 판단에는 쓰지 않습니다.",
         use="경쟁사 카탈로그는 28S 사양 판단에 쓰지 않고, 컬러 비중 비교에만 씁니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R(f"market.brands.kw.{KB['gm']}.pct", "기모 키워드 상품 비중(%)"), R(f"market.brands.kw.{KB['zj']}.pct", "조직 키워드 상품 비중(%)"),
             R(f"market.brands.kw.{KB['fn']}.pct", "기능 키워드 상품 비중(%)"), R(f"market.brands.kw.{KB['st']}.pct", "스판 키워드 상품 비중(%)")],
         verdict={"Stretch": "자료 적음", "기능": "자료 적음"}),
    dict(src="인스타", title="인스타 착장 게시물의 팬츠는 대부분 여유 핏이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 여유 핏(세미오버 이상)은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 슬림은 {f1(ig['fit']['dist']['슬림'])}%였습니다. 디자인 라벨 게시물 {ig['design']['labeled_posts']}건에서는 sweatpants가 {f1(ig['design']['dist']['sweatpants'])}%였습니다.",
         compare="인스타 착장에서 여유 핏이 대부분이었던 결과는 MLB 27S PT가 Semi Wide·Wide·Curved Wide 같은 여유 핏 위주로 구성된 방향과 같습니다.",
         use="28S PT는 여유 핏(Semi Wide·Wide·Curved Wide)을 기본으로 유지합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 비중(%)"),
             R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.sweatpants", "sweatpants 비중(%)")],
         verdict={"핏": "같음"}),
    dict(src="RED", title="RED 착장 게시물도 여유 핏 팬츠가 대부분이었고, 9월 이후에는 grey 팬츠 비중이 늘었습니다",
         saw=f"26S 판매 기간 끝(8/6~8/31)의 RED 팬츠 착장 게시물 {rd['posts']}건 중 여유 핏은 {f1(rd['fit']['dist']['여유(세미오버+)'])}%, sweatpants는 {f1(rd['design']['dist']['sweatpants'])}%였습니다. 컬러는 grey가 {f1(rd['color']['dist']['grey'])}%로 가장 많았고, 9월 이후 게시물 {rl['posts']}건에서는 grey 비중이 {f1(rl['color']['dist']['grey'])}%였습니다.",
         compare="RED 착장에서 여유 핏이 대부분이었던 결과는 MLB 여유 핏 구성과 같습니다. 게시물 수가 적은 기간이라, 원단·조직 판단에는 쓰지 않습니다.",
         use="28S 중국 배정 모델도 여유 핏을 유지하고, grey 컬러는 자사 판매 컬러 판정(중국 grey 판매율 낮음)과 함께 봅니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.red.season.design.dist.sweatpants", "sweatpants 비중(%)"),
             R("market.red.season.color.dist.grey", "grey 비중(%)"), R("market.red.latest.posts", "RED 9월 이후 게시물 수"), R("market.red.latest.color.dist.grey", "9월 이후 grey 비중(%)")],
         verdict={"핏": "같음", "조직": "자료 적음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 핏이 가장 많았고, 핏 불만은 Street 모델에 몰려 있었습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건에서 불만이 가장 많은 주제는 핏({neg['版型']['n']}건), 디자인 새로움({neg['设计辨识度']['n']}건), 기장({neg['衣长']['n']}건)이었습니다. 핏 불만 중 '통이 넓어 부해 보인다'가 {neg['版型']['ev'][0][1]}건, '체형을 탄다'가 {neg['版型']['ev'][1][1]}건이었습니다. 칭찬은 원단·만듦새({pos['面料与做工']['n']}건)가 가장 많았고, 그중 '촉감이 부드럽고 편하다'가 {pos['面料与做工']['ev'][0][1]}건이었습니다.",
         compare="핏 불만이 Street 모델에 몰린 결과는 MLB 26S Street × Wide 칸 판매율이 PT 평균보다 낮았던 결과와 같은 방향입니다.",
         use="28S Street × Wide 모델은 통 너비를 품평에서 다시 확인합니다. Wellness·Sportive의 여유 핏은 유지합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), {"ref": "calc.market.voc_cn.overview.neg", "value": neg["版型"]["n"], "label": "핏 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["n"], "label": "디자인 새로움 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["衣长"]["n"], "label": "기장 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["版型"]["ev"][0][1], "label": "통이 넓어 부해 보임 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["版型"]["ev"][1][1], "label": "체형을 탐 불만 수"},
             {"ref": "calc.market.voc_cn.overview.pos", "value": pos["面料与做工"]["n"], "label": "원단·만듦새 칭찬 수"}, {"ref": "calc.market.voc_cn.overview.pos", "value": pos["面料与做工"]["ev"][0][1], "label": "촉감이 부드럽고 편함 칭찬 수"}],
         verdict={"핏": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Stretch", claim="Stretch O 모델은 판매율이 높고, Stretch X 모델은 낮다", own="한국·중국 두 해 같은 쪽(25S 마감 차이는 작음)", action="28S 기본 사양을 Stretch O로 두고, Stretch X 모델은 사양 변경을 검토함"),
    dict(key="조직", claim="Double Knit 모델은 판매율이 높고, French Terry 모델은 낮다", own="전체·한국·중국 두 해 같은 쪽(Stretch O와 같은 모델 묶음)", action="French Terry 모델은 27S대로 두고 27S 판매율로 다시 판단함"),
    dict(key="기능", claim="중국은 Cool Touch 모델이 잘 팔렸다", own="중국 두 해 높음(모델 수 적음, 신호)", action="27S Cool Touch 모델 판매율을 확인한 뒤 28S 기능 모델 수를 정함"),
    dict(key="핏", claim="여유 핏은 유지하되, Street × Wide 칸은 통 너비를 점검한다", own="Street × Wide 칸 26S 판매율 낮음(26S만)", action="Street × Wide 모델은 품평에서 통 너비를 다시 확인함"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개 중 발주가 있는 {CNT['judged']}개를 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 판매율이 높은 라벨값·조합에만 해당하는 확대 후보는 {CNT['up']}개, 낮은 쪽에 해당하거나 근거가 약해 27S 발주대로 두는 유지(판단 보류)는 {CNT['hold']}개, 사양 변경 판정은 {CNT['chg_v']}개입니다. 제외 후보와 지역 재배정 모델은 각각 {CNT['cut']}개, {CNT['shift']}개입니다. 확대 후보 {CNT['up']}개 중 {CNT['up_so']}개가 Stretch O 모델이고 {CNT['up_single']}개는 높은 조합 없이 라벨값 하나로만 판정됐으므로, 확대 후보의 수가 많은 것은 27S가 이미 Stretch O 위주로 짜여 있기 때문입니다. 유지(판단 보류) {CNT['hold']}개는 모두 Stretch X 모델입니다.",
                ev=CE("n27", "judged", "up", "hold", "chg_v", "cut", "shift", "up_so", "up_single", "hold_sx"))
p4_qty = dict(text=f"27S 발주 모델 {CNT['n27']}개의 28S 물량은 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs로 27S 발주와 같습니다. 확대 후보 모델은 제외 후보·지역 재배정 모델의 물량을 옮겨 받을 때만 물량이 늘어나는데, PT에는 옮길 물량이 없어 물량이 늘어난 모델이 없습니다. 확대 후보 모델의 추가 물량은 2027년 4월 27S 판매율을 본 뒤 리오더로 정하고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + CE("n27"))

# ── 28S 추천 상품 ───────────────────────────────────────────────
ROWS = PL["rows"]
RK = {"한국": "KOR", "중국": "CHN", "전체": "ALL"}


def find_combo(tag):
    rg, nm_ = tag.split(" · ", 1)
    reg_ = RK[rg]
    for i, f in enumerate(O["combos"][reg_]):
        if f["name"] == nm_ and f["verdict"] == "확실":
            return reg_, i, f
    return reg_, None, None


groups, gkey = {}, {}
for m in up_m:
    # PT는 늘어나는 지역이 없으므로, 27S 발주가 있는 지역의 높은 조합으로 묶는다
    regs_ = [r for r in ("KOR", "CHN") if (m["ord_kor"] if r == "KOR" else m["ord_chn"]) > 0]
    tags = [t for r in regs_ for t in m[r]["high"] if find_combo(t)[2]]
    key = tags[0] if tags else None
    nk = key.split(" · ", 1)[1] if key else None
    if nk in gkey:
        key = gkey[nk]
    else:
        gkey[nk] = key
    groups.setdefault(key, []).append(m)
add_reg = {r: sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m) for r in ("KOR", "CHN")}
REC_N = CNT["judged"] - CNT["cut"]
rec_groups = []
for key, mm in sorted(groups.items(), key=lambda kv: -sum(ROWS[m["code"]]["KOR"] + ROWS[m["code"]]["CHN"] for m in kv[1])):
    q27 = {r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in mm)) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    qev = [{"ref": "calc.plan.rows (합계)", "value": q27[r], "label": f"{RN_[r]} 27S 발주 합계(pcs)"} for r in ("KOR", "CHN")] + \
          [{"ref": "calc.plan.rows (합계)", "value": q28[r], "label": f"{RN_[r]} 28S 추천 합계(pcs)"} for r in ("KOR", "CHN")] + \
          [{"ref": "calc.models27 (센 수)", "value": len(mm), "label": "이 묶음의 27S 모델 수"}]
    chg_codes = [m["code"] for m in mm if m["change"]]
    if key:
        reg_, i, f = find_combo(key)
        pth = f"own.combos.{reg_}.{i}"
        why = f"{RN_[reg_]} 26S {f['name']} 모델 {f['n']}개의 판매율이 26S {f1(f['st'])}%, 25S 마감 {f1(f['ly_st'])}%로 두 해 모두 {RN_[reg_] if reg_ != 'ALL' else 'PT 전체'} 평균보다 높았습니다."
        ev = [R(pth + ".n", f"{RN_[reg_]} · {f['name']} · 26S 모델 수"), R(pth + ".st", f"{RN_[reg_]} · {f['name']} · 26S 판매율"), R(pth + ".ly_st", f"{RN_[reg_]} · {f['name']} · 25S 마감 판매율")]
        title, ev26 = f["name"], f.get("models", [])
    else:
        why = (f"이 묶음의 모델은 높은 조합 없이 Stretch O 같은 높은 라벨값 하나에만 해당하는 모델입니다. 26S Stretch O 모델 {SV('STRECH',SO,'ALL','n')}개의 전체 판매율은 26S {f1(SV('STRECH',SO,'ALL','st'))}%, 25S 마감 {f1(SV('STRECH',SO,'ALL','ly_st'))}%였지만, "
               f"이 모델들은 Tricot·Jacquard·Rib·Waffle·Pique·Seersucker처럼 26S에 없거나 모델이 적었던 조직이 많아 26S 근거가 약합니다.")
        ev = [SR("STRECH", SO, "ALL", "n", "26S 모델 수"), SR("STRECH", SO, "ALL", "st", "26S 판매율"), SR("STRECH", SO, "ALL", "ly_st", "25S 마감 판매율")]
        title, ev26 = "Stretch O 라벨값 하나로 판정된 모델", []
    if chg_codes:
        why += f" 다만 {', '.join(M[mi_[cd]]['name'] + '(' + cd + ')' for cd in chg_codes)} 모델은 Stretch X라서 사양 변경 검토 대상에도 올렸습니다."
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 한국 {n0(q28['KOR'])}pcs, 중국 {n0(q28['CHN'])}pcs로 추천합니다. 옮겨 받을 물량이 없어 지금은 늘리지 않고, 27S 판매율이 이 근거만큼 나오면 리오더 물량을 이 모델부터 늘립니다."
    rec_groups.append(dict(title=title, region=(RN_[find_combo(key)[0]] if key else ""), why=dict(text=why, ev=ev), qty=dict(text=qty_txt, ev=qev),
                           codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {REC_N}개입니다. 확대 후보 {CNT['up']}개는 판매율이 높은 라벨값·조합에만 해당하지만, 제외 후보가 {CNT['cut']}개라 옮겨 받을 물량이 없어 27S 발주대로 추천합니다. 그래서 확대 후보에 더한 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다. 확대 후보 {CNT['up']}개 중 {CNT['up_so']}개가 Stretch O 모델이므로, 이 숫자는 강한 근거 여러 개가 아니라 Stretch O·Double Knit 근거 하나를 27S 모델 수만큼 센 결과입니다.",
                 ev=CE("judged", "up", "cut", "up_so") + [{"ref": "calc.models27 (센 수)", "value": REC_N, "label": "28S 추천 모델 수"}] + [{"ref": "calc.plan.rows (합계)", "value": round(add_reg[r]), "label": f"{RN_[r]} 확대 후보에 더한 물량(pcs)"} for r in ("KOR", "CHN")])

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


FP = CO["fam_plan"]


def FPi(r, fam):
    return next(i for i, x in enumerate(FP[r]) if x["family"] == fam)


def FPR(r, fam, field, label):
    return R(f"color.fam_plan.{r}.{FPi(r, fam)}.{field}", f"{RN_[r]} · {fam} · {label}")


def FPV(r, fam, field):
    return FP[r][FPi(r, fam)][field]


spw = next(x for x in CO["lifestyle"]["Sportive"]["KOR"]["lo"] if x["family"] == "white")
color_blocks = [
    dict(tag="한국 컬러", text=f"한국 컬러 단위(스타일 × 컬러) 판매율은 black이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%)보다 높았고, white는 26S {f1(FV('KOR','white','st'))}%, 25S 상품 누적 {f1(FV('KOR','white','ly_st'))}%로 두 해 모두 낮았습니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FR("KOR", "white", "st", "26S 판매율"), FR("KOR", "white", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율")]),
    dict(tag="중국 컬러", text=f"중국 컬러 단위 판매율은 grey가 26S {f1(FV('CHN','grey','st'))}%로 중국 평균(26S {f1(CO['region']['CHN']['avg'])}%)보다 낮았고, 25S 상품 누적에서도 중국 평균보다 낮았습니다. 중국 black({f1(FV('CHN','black','st'))}%)과 white({f1(FV('CHN','white','st'))}%)의 판매율은 중국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=[FR("CHN", "grey", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("CHN", "black", "st", "26S 판매율"), FR("CHN", "white", "st", "26S 판매율")]),
    dict(tag="27S 발주 컬러 비중", text=f"한국 27S 발주에서 black 비중은 {f1(MX('KOR','black')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%보다 낮습니다. 중국 27S 발주에서 white 비중은 {f1(MX('CHN','white')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','white')[1]['sale_pct'])}%보다 높지만, 중국 white 판매율이 평균과 다르지 않아 28S에서도 비중을 바꾸지 않습니다.",
         ev=[MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="라이프스타일 안 컬러", text=f"한국 Sportive 모델 안에서는 white 컬러 단위 판매율이 26S {f1(spw['st'])}%로 Sportive 한국 평균({f1(CO['lifestyle']['Sportive']['KOR']['avg'])}%)보다 낮았고, 25S 상품 누적도 {f1(spw['ly_st'])}%로 낮았습니다. 다만 26S 컬러 단위가 {spw['n']}개뿐이라 신호로 봅니다.",
         ev=[{"ref": "calc.color.lifestyle.Sportive.KOR.lo", "value": spw["st"], "label": "한국 Sportive · white 판매율"}, {"ref": "calc.color.lifestyle.Sportive.KOR.avg", "value": CO["lifestyle"]["Sportive"]["KOR"]["avg"], "label": "한국 Sportive 평균"},
             {"ref": "calc.color.lifestyle.Sportive.KOR.lo", "value": spw["ly_st"], "label": "한국 Sportive · white 25S 상품 누적 판매율"}, {"ref": "calc.color.lifestyle.Sportive.KOR.lo", "value": spw["n"], "label": "한국 Sportive · white 26S 컬러 단위 수"}]),
    dict(tag="28S 컬러 물량", text=f"28S 컬러 물량은 모델마다 27S 컬러 발주를 다시 나눈 값입니다. 두 해 모두 확인된 컬러 계열은 그 계열 판매율을 지역 평균으로 나눈 값을 27S 컬러 발주에 곱했습니다. 그 결과 한국 black 비중은 27S {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로, 한국 white 비중은 {f1(FPV('KOR','white','pct27'))}%에서 {f1(FPV('KOR','white','pct28'))}%로 바뀝니다. 중국 grey 비중은 27S {f1(FPV('CHN','grey','pct27'))}%에서 28S {f1(FPV('CHN','grey','pct28'))}%로 바뀝니다.",
         ev=[FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "white", "pct27", "27S 비중(%)"), FPR("KOR", "white", "pct28", "28S 비중(%)"),
             FPR("CHN", "grey", "pct27", "27S 비중(%)"), FPR("CHN", "grey", "pct28", "28S 비중(%)")]),
]
top_color = dict(text=f"한국에서는 black 컬러 판매율(26S {f1(FV('KOR','black','st'))}%)이 두 해 모두 한국 평균보다 높았는데 27S 한국 발주의 black 비중({f1(MX('KOR','black')[1]['ord_pct'])}%)이 26S 판매 비중({f1(MX('KOR','black')[1]['sale_pct'])}%)보다 낮기 때문에, 28S 한국 추천 모델의 black 비중을 {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
_HL = re.compile(r"·(Heavy|Light)\)")
nm0 = lambda t: _HL.sub(")", str(t))
COLK = {"FB_BAND": "원단 중량", "PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직", "YARN_BAND": "원사 굵기", "RA": "텍스처(Ra)", "STRECH": "스트레치",
        "FINISHING_G": "후가공", "FUNCTION_G": "기능", "SLOT1_NM": "시즌감", "GRAPHIC_DETAIL": "그래픽 세부", "SHEER": "비침"}
SKIP_COL = {"GRAPHIC_DETAIL", "SHEER"}   # 26S 그래픽 세부 칸에 원단 이름이 적혀 있고, 비침은 비어 있음(gaps 참고)
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    if col in SKIP_COL:
        continue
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
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"26S Double Knit × Stretch O 모델 {CV('ALL',DKSO,'n')}개의 판매율이 {f1(CV('ALL',DKSO,'st'))}%로 PT 전체 평균 {f1(A['ALL'])}%보다 높았고 25S 마감에서도 {f1(CV('ALL',DKSO,'ly_st'))}%로 평균 {f1(LA['ALL'])}%보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천합니다. 27S 모델 {CNT['n27']}개 중 {CNT['so27']}개가 이미 Stretch O이고 제외 후보가 없어, 27S 발주 모델의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
         ev=[CR("ALL", DKSO, "n", "26S 모델 수"), CR("ALL", DKSO, "st", "26S 판매율"), CR("ALL", DKSO, "ly_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3]] + CE("judged", "n27", "so27") + qty_ev),
    dict(text=f"French Terry 모델(26S 전체 {f1(SV('WEAVE',FT,'ALL','st'))}%)과 Stretch X 모델({f1(SV('STRECH',SX,'ALL','st'))}%)의 판매율이 두 해 모두 PT 전체 평균보다 낮았기 때문에, Double Knit × Stretch O 조합과 한 값만 다른 27S 모델 {CNT['change']}개는 Stretch O 또는 Double Knit로 바꾸는 안을 검토하고, 27S대로 두는 Stretch X 모델 {CNT['hold']}개는 2027년 4월 27S 판매율로 다시 판단합니다.",
         ev=[SR("WEAVE", FT, "ALL", "st", "26S 판매율"), SR("STRECH", SX, "ALL", "st", "26S 판매율")] + CE("change", "hold")),
    top_color,
    dict(text=f"한국과 중국 판정이 갈린 27S 모델이 없기 때문에(지역 재배정 {CNT['shift']}개), 28S에는 지역 사이에 물량을 옮기지 않습니다. 중국에서는 Cool Touch 모델 판매율이 26S {f1(SV('FUNCTION_G',CT,'CHN','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',CT,'CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았지만 모델이 {SV('FUNCTION_G',CT,'CHN','n')}개뿐이라, 중국 여름 모델의 Cool Touch 비중은 27S 판매율을 본 뒤 정합니다.",
         ev=CE("shift") + [SR("FUNCTION_G", CT, "CHN", "st", "26S 판매율"), SR("FUNCTION_G", CT, "CHN", "ly_st", "25S 마감 판매율"), SR("FUNCTION_G", CT, "CHN", "n", "26S 모델 수")]),
]

big_hold = max(hold_m, key=lambda m: m["ord_kor"] + m["ord_chn"])
bi = mi_[big_hold["code"]]
NC = lambda cd: f"{M[mi_[cd]]['name']}({cd})"
chg_ft = [cd for cd in PL["change"] if any(x["col"] == "WEAVE" for x in M[mi_[cd]]["change"])]
chg_sx = [cd for cd in PL["change"] if any(x["col"] == "STRECH" for x in M[mi_[cd]]["change"])]
p5 = [
    dict(text=f"27S 모델 {CNT['change']}개는 Double Knit × Stretch O 조합과 한 값만 다릅니다. {', '.join(NC(cd) for cd in chg_sx)} {CNT['chg_sx']}개는 Stretch X를 Stretch O로, {', '.join(NC(cd) for cd in chg_ft)} 모델은 French Terry를 Double Knit로 바꾸면 이 조합에 해당합니다. 28S 작업지시서에서 사양을 바꿀지 정합니다.",
         ev=CE("change", "chg_sx")),
    dict(text=f"확대 후보 {CNT['up']}개는 옮겨 받을 물량이 없어 27S 발주대로 추천했습니다. 2027년 4월 27S 판매율에서 Stretch O 모델 판매율이 26S처럼 평균보다 높으면, 28S 리오더 물량을 Double Knit × Stretch O 모델부터 늘릴지 정합니다. 확대 후보 중 {CNT['up_single']}개는 Tricot·Jacquard·Rib처럼 26S에 없거나 모델이 적었던 조직의 모델이라, 같은 판단 안에서 따로 봅니다.",
         ev=CE("up", "up_single")),
    dict(text=f"유지(판단 보류) 모델 중 27S 발주가 가장 많은 모델은 {big_hold['name']}({big_hold['code']})로, 한국 {n0(big_hold['ord_kor'])}pcs, 중국 {n0(big_hold['ord_chn'])}pcs입니다. 이 모델은 판매율이 낮았던 French Terry·Stretch X 사양이므로, 2027년 4월 27S 판매율이 26S처럼 낮으면 28S 물량을 줄이거나 Stretch O 원단으로 바꿉니다. 같은 이름의 26S 모델(3APTB0261)이 있으므로, 그 모델의 26S 판매율도 함께 확인합니다.",
         ev=[R(f"models27.{bi}.ord_kor", f"{big_hold['code']} 한국 27S 발주(pcs)"), R(f"models27.{bi}.ord_chn", f"{big_hold['code']} 중국 27S 발주(pcs)")]),
    dict(text=f"Street × Wide 칸 모델의 26S 판매율은 {f1(sw['st']['ALL'])}%로 낮았고, 중국 매장 핏 불만도 Street 모델에 몰려 있었습니다. 27S Street × Wide 모델 {sw['ny_n']}개의 통 너비를 28S 품평에서 다시 볼지 정합니다.",
         ev=[R(f"own.cells.{SW}.st.ALL", "Street × Wide 전체 26S 판매율"), R(f"own.cells.{SW}.ny_n", "Street × Wide 27S 모델 수")]),
    dict(text="2027년 4월 27S 판매율로는 26S에 없던 Anti-Bacterial 기능 모델과 UV-Protection 단독 기능 모델, Tricot·Jacquard·Seersucker 조직 모델, 25S 마감 결과가 반대였던 제품 무게감 Light 모델을 확인합니다.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다. 같은 쪽인지 여부만 보므로, 25S 마감 차이가 1%p 안팎이어도 '확실'이 될 수 있습니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다. 25S 마감 확인 규칙은 라벨값 하나와 같습니다.",
         "조합 효과: 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율과 실제 판매율의 차이입니다. 음수이면 두 라벨값을 가진 모델이 겹쳐 효과가 더해지지 않았다는 뜻입니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다. 판매율이 높은 2개 조합과 한 값만 다르고 그 값이 그 지역에서 낮은 값이면 사양을 바꿀 수 있는 모델로 표시합니다.",
         "28S 물량: 지역 재배정은 낮은 지역 발주를 높은 지역으로 옮기되 높은 지역 27S 발주의 50%까지만 옮기고, 남는 양이 300pcs 또는 10% 미만이면 함께 옮깁니다. 제외 후보 물량은 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양은 줄입니다. 옮길 물량이 없으면 확대 후보도 27S 발주대로 둡니다."]
cnt_lab = lambda col: Counter(s["labels"].get(col) for s in CY)
n26 = len(CY)
gd = cnt_lab("GRAPHIC_DETAIL")
pw27 = Counter(m["labels"].get("PRDT_WEIGHT") for m in M)
sh27 = Counter(m["labels"].get("SHEER") for m in M)
gaps = [f"그래픽 칸은 26S 모델 {n26}개 모두 미입력이고, 원단 혼용·비침 칸도 26S 모델 {n26}개 모두 미입력이어서 그래픽·원단 혼용·비침은 판단하지 않았습니다. 27S도 비침 칸은 모델 {len(M)}개 중 {sh27.get('TBA', 0)}개가 미입력입니다.",
        f"26S 그래픽 세부 칸에는 그래픽 대신 원단 이름(TERRY {gd.get('TERRY', 0)}개, Double Knit {gd.get('Double Knit', 0)}개, NYLON SPAN {gd.get('NYLON SPAN', 0)}개, RIBBED {gd.get('RIBBED', 0)}개)이 적혀 있습니다. 이 칸을 조합에 넣으면 'Double Knit × Double Knit'처럼 같은 원단을 두 번 세게 되므로, 그래픽 세부 칸은 라벨값 하나와 조합 계산에서 모두 뺐습니다.",
        f"UPF·워싱 칸은 26S 모델 {n26}개가 모두 X 하나뿐이라 판단하지 않았습니다.",
        f"제품 무게감 칸은 27S 모델 {len(M)}개 중 {pw27.get('TBA', 0)}개가 미입력이어서, Light가 들어간 조합(Light × Double Knit 등)에 해당하는 27S 모델을 찾을 수 없습니다. 26S 제품 무게감 Mid 모델과 원단 중량 340g 이상 모델은 같은 모델 묶음입니다.",
        f"26S PT 모델이 {n26}개뿐이라, 대부분의 라벨값은 모델 서너 개로 판정했습니다. 25S 마감 판매율로 '확실'이 된 Double Knit·Stretch O도 25S 차이는 평균과 1%p 안팎입니다.",
        "티몰 상품에는 라벨이 없어 상품명 키워드로 사양을 나눴습니다. 26S 판매 기간 자료지만 상위 상품에 가을·겨울용 기모(加绒) 상품이 섞여 있습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다.",
        "27S 모델의 '이전 모델' 칸은 대부분 메모여서, 26S 원래 모델의 판매율로 27S 모델을 확인하지 못했습니다."]

REC_ALL = CNT["judged"] - CNT["cut"]
head_lines = [
    f"26S와 25S 마감 모두 Double Knit·Stretch O 모델의 판매율이 PT 평균보다 높았고 27S 모델 {CNT['n27']}개 중 {CNT['so27']}개가 이미 Stretch O이기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천합니다.",
    f"· 확대 후보 {CNT['up']}개 — 그중 {CNT['up_so']}개가 Stretch O 모델이라, 확대 후보는 서로 다른 근거가 아니라 Stretch O·Double Knit 근거 하나에 기댑니다. 26S Double Knit × Stretch O 모델 {CV('ALL',DKSO,'n')}개의 판매율은 {f1(CV('ALL',DKSO,'st'))}%였습니다.",
    f"· 물량 — 제외 후보가 {CNT['cut']}개라 옮길 물량이 없어, 27S 발주 모델의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 확대 후보의 추가 물량은 27S 판매율을 본 뒤 리오더로 정합니다.",
    f"· 사양 — French Terry·Stretch X 모델의 판매율이 두 해 모두 평균보다 낮았기 때문에, Double Knit × Stretch O 조합과 한 값만 다른 27S 모델 {CNT['change']}개는 Stretch O 또는 Double Knit로 바꾸는 안을 검토합니다.",
    f"· 컬러 — 한국 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("n27", "so27", "judged", "cut", "up", "up_so", "change") + [{"ref": "calc.models27 (판정 모델 − 제외)", "value": REC_ALL, "label": "28S 추천 모델 수"},
                                                                                   CR("ALL", DKSO, "n", "26S 모델 수"), CR("ALL", DKSO, "st", "26S 판매율"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"),
                                                                                   FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")])

# 라벨값 이름에 든 숫자(40수·30~32수 등)를 근거 숫자로 붙인다 — 숫자 검사기가 라벨값 이름 속 숫자를 근거 없는 숫자로 보지 않게
LBL_NUM = {"40수": "40수 이상(가는 실)", "30~32수": "30~32수", "20~26수": "20~26수(굵은 실)"}


def add_lbl(b):
    if not isinstance(b, dict) or b.get("nocheck"):
        return
    t = (b.get("text") or "") + " " + (b.get("saw") or "")
    for key, full in LBL_NUM.items():
        if key in t:
            for d in re.findall(r"\d+", key):
                b.setdefault("ev", []).append({"ref": "calc.own.cols (라벨값 이름)", "value": int(d), "label": f"라벨값 이름에 든 숫자 — {full}"})


for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    add_lbl(dict(text=x["saw"], ev=x["ev"]))

out = dict(stem="PT_28S", title="PT 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-20",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           cut_note=dict(text=f"PT에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / "PT_28S.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
