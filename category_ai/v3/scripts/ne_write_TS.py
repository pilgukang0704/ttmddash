"""12/18 새 판 TS_28S 원고 — 숫자는 review/new/TS_28S_calc.json 에서 바로 가져오고, 블록마다 근거 경로(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
  python scripts/ne_write_TS.py  →  analysis/new/TS_28S.json
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "review/new/TS_28S_calc.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]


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
    return R(f"own.combos.{reg}.{i}.{field}", f"{ {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}[reg]} · {name} · {label}")


def CV(reg, name, field):
    return combo(reg, name)[1][field]


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{O['singles'][col][val]['name']} · { {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


def f1(x):
    return f"{x:.1f}"


def n0(x):
    return f"{round(x):,}"


A = O["avg"]
LA = O["ly_avg"]
avg_ev = [R("own.avg.ALL", "TS 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "TS 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = {}
for m in M:
    cnt[m["verdict"]] = cnt.get(m["verdict"], 0) + 1
ms = lambda v: [m for m in M if m["verdict"] == v]
mid = [m for m in M if m["labels"].get("GFX_SIZE") == "Graphic·Lettering(중형)"]
mid_cut = [m for m in mid if m["verdict"] == "제외 후보"]
mono = [m for m in M if m["labels"].get("GRAPHIC") == "Monogram Aop"]
mono_soft = [m for m in mono if m["labels"].get("FINISHING_G") == "Soft 유연 가공"]
mv = PL["moves"]
calc_ev = [R("models27", "27S 모델 판정 목록")]   # 개수 근거 = 판정 목록(화면 표와 같음)
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "mid": len(mid), "mid_cut": len(mid_cut), "mono": len(mono), "mono_soft": len(mono_soft), "change": len(PL["change"]),
       "none": cnt.get("27S 발주 없음", 0), "cut_chn": sum(1 for m in ms("제외 후보") if not m["ord_kor"]), "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "mid": "27S 중형 그래픽 모델 수",
      "mid_cut": "중형 그래픽 제외 후보 수", "mono": "27S Monogram Aop 모델 수", "mono_soft": "그중 Soft 유연 가공 모델 수", "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수",
      "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수", "judged": "판정한 27S 모델 수"}
CE = lambda *ks: [{"ref": "calc.models27 (센 수)", "value": CNT[k], "label": CL[k]} for k in ks]

# ── 맨 위 결론(PART 1~4 계산 뒤에 씀) ─────────────────────────────
top = [
    dict(text=f"Front Graphic 모델의 판매율은 한국·중국 모두, 중형 그래픽 모델의 판매율은 한국과 TS 전체에서 26S와 25S 마감 모두 평균보다 낮았기 때문에, 28S 구성에서는 27S 중형 그래픽 모델 {CNT['mid']}개 중 {CNT['mid_cut']}개를 제외 후보로 두고, 그 물량을 Monogram Aop × Jacquard·Small 그래픽 × Stretch O처럼 판매율이 높은 조합의 모델로 옮깁니다.",
         ev=CE("mid", "mid_cut") + [SR("GRAPHIC_DETAIL", "Front Graphic", "KOR", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", "Front Graphic", "CHN", "st", "26S 판매율"), SR("GFX_SIZE", "Graphic·Lettering(중형)", "KOR", "st", "26S 판매율"), SR("GFX_SIZE", "Graphic·Lettering(중형)", "ALL", "st", "26S 판매율")]),
    dict(text="한국에서는 Enzyme·Bio 워싱 × C/P 조합 모델이, 중국에서는 Cotton Span 모델과 Stretch O 모델이 26S와 25S 마감 모두 각 지역 평균보다 판매율이 높았기 때문에, 28S 원단 사양을 한국 배정 모델과 중국 배정 모델로 나눠 정합니다.",
         ev=[CR("KOR", f"Enzyme·Bio 워싱 × 가벼운 쪽(Mid Light·219g 이하) × C/P", "st", "26S 판매율"), SR("FABRIC_BLEND", "Cotton Span", "CHN", "st", "26S 판매율"), SR("STRECH", "O", "CHN", "st", "26S 판매율")]),
    dict(text=f"27S 모델 {CNT['cut']}개는 발주한 지역에서 판매율이 낮은 조합에만 해당했기 때문에(그중 {CNT['cut_chn']}개는 중국에만 발주) 28S 제외 후보로 두고, 그 물량을 같은 지역의 확대 후보 모델 {CNT['up']}개로 옮깁니다. 중국 제외 후보 모델의 27S 발주 {n0(mv['CHN']['cut_qty'])}pcs 중 {n0(mv['CHN']['moved'])}pcs는 확대 후보 모델로 옮기고, 받을 수 있는 양을 넘는 {n0(mv['CHN']['reduce'])}pcs는 28S 중국 발주에서 줄입니다.",
         ev=CE("cut", "cut_chn", "up") + [R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)"), R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.CHN.reduce", "중국 28S 발주에서 줄이는 물량(pcs)")]),
]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S TS 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. 아래의 모든 라벨값과 조합은 판매율을 같은 지역의 이 평균과 비교했습니다.",
                ev=avg_ev)
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 칸 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. 25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다.",
                 ev=[], nocheck=True)

E, S_, CP, CS = "Enzyme·Bio 워싱", "Soft 유연 가공", "C/P", "Cotton Span"
singles = [
    dict(tag="그래픽", text=f"Front Graphic 모델의 26S 판매율은 한국 {f1(SV('GRAPHIC_DETAIL','Front Graphic','KOR','st'))}%, 중국 {f1(SV('GRAPHIC_DETAIL','Front Graphic','CHN','st'))}%로 두 지역 모두 각 지역 평균보다 낮았고, 25S 마감 판매율도 한국 {f1(SV('GRAPHIC_DETAIL','Front Graphic','KOR','ly_st'))}%, 중국 {f1(SV('GRAPHIC_DETAIL','Front Graphic','CHN','ly_st'))}%로 각 지역 평균보다 낮았습니다. 반대로 Allover Print 모델의 중국 판매율은 26S {f1(SV('GRAPHIC_DETAIL','Allover Print','CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL','Allover Print','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다.",
         ev=[SR("GRAPHIC_DETAIL", "Front Graphic", "KOR", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", "Front Graphic", "CHN", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", "Front Graphic", "KOR", "ly_st", "25S 마감 판매율"),
             SR("GRAPHIC_DETAIL", "Front Graphic", "CHN", "ly_st", "25S 마감 판매율"), SR("GRAPHIC_DETAIL", "Allover Print", "CHN", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", "Allover Print", "CHN", "ly_st", "25S 마감 판매율")]),
    dict(tag="원단", text=f"한국 판매율은 {E} 모델이 26S {f1(SV('FINISHING_G',E,'KOR','st'))}%, 25S 마감 {f1(SV('FINISHING_G',E,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았고, {S_} 모델은 26S {f1(SV('FINISHING_G',S_,'KOR','st'))}%, 25S 마감 {f1(SV('FINISHING_G',S_,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 낮았습니다. 한국 {CP} 모델 판매율도 26S {f1(SV('FABRIC_BLEND',CP,'KOR','st'))}%, 25S 마감 {f1(SV('FABRIC_BLEND',CP,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다.",
         ev=[SR("FINISHING_G", E, "KOR", "st", "26S 판매율"), SR("FINISHING_G", E, "KOR", "ly_st", "25S 마감 판매율"), SR("FINISHING_G", S_, "KOR", "st", "26S 판매율"), SR("FINISHING_G", S_, "KOR", "ly_st", "25S 마감 판매율"),
             SR("FABRIC_BLEND", CP, "KOR", "st", "26S 판매율"), SR("FABRIC_BLEND", CP, "KOR", "ly_st", "25S 마감 판매율")]),
    dict(tag="원단", text=f"중국 판매율은 {CS} 모델이 26S {f1(SV('FABRIC_BLEND',CS,'CHN','st'))}%, 25S 마감 {f1(SV('FABRIC_BLEND',CS,'CHN','ly_st'))}%, Stretch O 모델이 26S {f1(SV('STRECH','O','CHN','st'))}%, 25S 마감 {f1(SV('STRECH','O','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다. 반면 중국 {E} 모델의 판매율은 중국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=[SR("FABRIC_BLEND", CS, "CHN", "st", "26S 판매율"), SR("FABRIC_BLEND", CS, "CHN", "ly_st", "25S 마감 판매율"), SR("STRECH", "O", "CHN", "st", "26S 판매율"), SR("STRECH", "O", "CHN", "ly_st", "25S 마감 판매율")]),
    dict(tag="형태·조직", text=f"Long Sleeve 모델의 전체 판매율은 26S {f1(SV('TYPE','Long Sleeve','ALL','st'))}%, 25S 마감 {f1(SV('TYPE','Long Sleeve','ALL','ly_st'))}%로 두 해 모두 TS 전체 평균보다 낮았고, Jacquard 모델의 전체 판매율은 26S {f1(SV('WEAVE','Jacquard','ALL','st'))}%, 25S 마감 {f1(SV('WEAVE','Jacquard','ALL','ly_st'))}%로 두 해 모두 TS 전체 평균보다 높았습니다.",
         ev=[SR("TYPE", "Long Sleeve", "ALL", "st", "26S 판매율"), SR("TYPE", "Long Sleeve", "ALL", "ly_st", "25S 마감 판매율"), SR("WEAVE", "Jacquard", "ALL", "st", "26S 판매율"), SR("WEAVE", "Jacquard", "ALL", "ly_st", "25S 마감 판매율")]),
    dict(tag="기능·무게", text=f"중국 판매율은 기능 없음 모델이 26S {f1(SV('FUNCTION_G','기능 없음','CHN','st'))}%, 25S 마감 {f1(SV('FUNCTION_G','기능 없음','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다. 한국 Heavy(240g 이상) 모델 판매율은 26S {f1(SV('WEIGHT_GROUP','Heavy(240g 이상·Heavy)','KOR','st'))}%, 25S 마감 {f1(SV('WEIGHT_GROUP','Heavy(240g 이상·Heavy)','KOR','ly_st'))}%로 두 해 모두 한국 평균보다 낮았습니다.",
         ev=[SR("FUNCTION_G", "기능 없음", "CHN", "st", "26S 판매율"), SR("FUNCTION_G", "기능 없음", "CHN", "ly_st", "25S 마감 판매율"), SR("WEIGHT_GROUP", "Heavy(240g 이상·Heavy)", "KOR", "st", "26S 판매율"), SR("WEIGHT_GROUP", "Heavy(240g 이상·Heavy)", "KOR", "ly_st", "25S 마감 판매율")]),
]
singles[1]["ev"] += []
singles[2]["ev"] += []

K1, K2 = f"Back × {E} × {CP}", f"{E} × 가벼운 쪽(Mid Light·219g 이하) × {CP}"
combos = [
    dict(tag="한국 높음", text=f"한국에서는 등판(Back) 그래픽에 {E}과 {CP}를 함께 쓴 모델 {CV('KOR',K1,'n')}개의 판매율이 26S {f1(CV('KOR',K1,'st'))}%, 25S 마감 {f1(CV('KOR',K1,'ly_st'))}%였습니다. 가벼운 쪽(219g 이하) 원단에 {E}·{CP}를 쓴 모델 {CV('KOR',K2,'n')}개도 26S {f1(CV('KOR',K2,'st'))}%, 25S 마감 {f1(CV('KOR',K2,'ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다.",
         ev=[CR("KOR", K1, "n", "26S 모델 수"), CR("KOR", K1, "st", "26S 판매율"), CR("KOR", K1, "ly_st", "25S 마감 판매율"), CR("KOR", K2, "n", "26S 모델 수"), CR("KOR", K2, "st", "26S 판매율"), CR("KOR", K2, "ly_st", "25S 마감 판매율")]),
    dict(tag="중국 높음", text=f"중국에서는 Small & Medium Logo × {CS} 모델 {CV('CHN','Small & Medium Logo × Cotton Span','n')}개의 판매율이 26S {f1(CV('CHN','Small & Medium Logo × Cotton Span','st'))}%, 25S 마감 {f1(CV('CHN','Small & Medium Logo × Cotton Span','ly_st'))}%였고, Small 그래픽 × Stretch O 모델 {CV('CHN','Small × Stretch O','n')}개도 26S {f1(CV('CHN','Small × Stretch O','st'))}%, 25S 마감 {f1(CV('CHN','Small × Stretch O','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다.",
         ev=[CR("CHN", "Small & Medium Logo × Cotton Span", "n", "26S 모델 수"), CR("CHN", "Small & Medium Logo × Cotton Span", "st", "26S 판매율"), CR("CHN", "Small & Medium Logo × Cotton Span", "ly_st", "25S 마감 판매율"),
             CR("CHN", "Small × Stretch O", "n", "26S 모델 수"), CR("CHN", "Small × Stretch O", "st", "26S 판매율"), CR("CHN", "Small × Stretch O", "ly_st", "25S 마감 판매율")]),
    dict(tag="전체 높음", text=f"Monogram Aop × {E} 모델 {CV('ALL','Monogram Aop × Enzyme·Bio 워싱','n')}개의 전체 판매율은 26S {f1(CV('ALL','Monogram Aop × Enzyme·Bio 워싱','st'))}%, 25S 마감 {f1(CV('ALL','Monogram Aop × Enzyme·Bio 워싱','ly_st'))}%였습니다. 그런데 27S Monogram Aop 모델 {CNT['mono']}개 중 {CNT['mono_soft']}개의 후가공이 {S_}으로 적혀 있어, Monogram Aop × {E} 조합으로 발주한 27S 모델은 {CV('ALL','Monogram Aop × Enzyme·Bio 워싱','ny_n')}개뿐입니다.",
         ev=CE("mono", "mono_soft") + [CR("ALL", "Monogram Aop × Enzyme·Bio 워싱", "n", "26S 모델 수"), CR("ALL", "Monogram Aop × Enzyme·Bio 워싱", "st", "26S 판매율"), CR("ALL", "Monogram Aop × Enzyme·Bio 워싱", "ly_st", "25S 마감 판매율"), CR("ALL", "Monogram Aop × Enzyme·Bio 워싱", "ny_n", "27S 발주 모델 수")]),
    dict(tag="지역이 반대", text=f"Front 그래픽 × {S_} 모델의 26S 판매율은 한국 {f1(CV('KOR','Front × Soft 유연 가공','st'))}%로 한국 평균보다 낮았지만, 중국 {f1(CV('CHN','Front × Soft 유연 가공','st'))}%로 중국 평균보다 높았습니다. 같은 사양의 판매율이 한국과 중국에서 반대로 나왔으므로, 이 사양을 쓴 27S 모델 {CV('CHN','Front × Soft 유연 가공','ny_n')}개는 PART 4에서 한국과 중국 판정을 따로 냈습니다.",
         ev=[CR("KOR", "Front × Soft 유연 가공", "st", "26S 판매율"), CR("CHN", "Front × Soft 유연 가공", "st", "26S 판매율"), CR("CHN", "Front × Soft 유연 가공", "ny_n", "27S 발주 모델 수")]),
    dict(tag="전체 낮음", text=f"중형 그래픽 × {E} 모델 {CV('ALL','Graphic·Lettering(중형) × Enzyme·Bio 워싱','n')}개의 전체 판매율은 26S {f1(CV('ALL','Graphic·Lettering(중형) × Enzyme·Bio 워싱','st'))}%, 25S 마감 {f1(CV('ALL','Graphic·Lettering(중형) × Enzyme·Bio 워싱','ly_st'))}%였고, 중형 그래픽 × {CP} 모델 {CV('ALL','Graphic·Lettering(중형) × C/P','n')}개는 26S {f1(CV('ALL','Graphic·Lettering(중형) × C/P','st'))}%, 25S 마감 {f1(CV('ALL','Graphic·Lettering(중형) × C/P','ly_st'))}%였습니다. 한국에서 판매율이 높았던 {E}·{CP} 원단을 써도 중형 그래픽 모델의 판매율은 TS 전체 평균보다 낮았습니다. 그래서 28S 중형 그래픽 모델은 원단을 바꾸는 것보다 그래픽 크기·위치를 바꾸는 쪽을 먼저 검토합니다.",
         ev=[CR("ALL", "Graphic·Lettering(중형) × Enzyme·Bio 워싱", "n", "26S 모델 수"), CR("ALL", "Graphic·Lettering(중형) × Enzyme·Bio 워싱", "st", "26S 판매율"), CR("ALL", "Graphic·Lettering(중형) × Enzyme·Bio 워싱", "ly_st", "25S 마감 판매율"),
             CR("ALL", "Graphic·Lettering(중형) × C/P", "n", "26S 모델 수"), CR("ALL", "Graphic·Lettering(중형) × C/P", "st", "26S 판매율"), CR("ALL", "Graphic·Lettering(중형) × C/P", "ly_st", "25S 마감 판매율")]),
]
BM = "Big&Mega Logo × 무거운 쪽(Mid·220~239g)"
effects = [
    dict(tag="함께 쓰면 낮아짐", text=f"Big&Mega Logo와 무거운 쪽(220~239g) 원단은 따로 보면 평균과 크게 다르지 않았지만, 두 사양을 함께 쓴 모델 {CV('ALL',BM,'n')}개의 전체 판매율은 26S {f1(CV('ALL',BM,'st'))}%로 단독 값으로 예상한 판매율보다 {f1(-CV('ALL',BM,'effect'))}%p 낮았습니다. 25S 마감 판매율도 {f1(CV('ALL',BM,'ly_st'))}%로 TS 전체 25S 마감 평균보다 낮았고, 27S에는 이 조합 모델이 {CV('ALL',BM,'ny_n')}개 있습니다.",
         ev=[CR("ALL", BM, "n", "26S 모델 수"), CR("ALL", BM, "st", "26S 판매율"), {"ref": "calc.own.combos.ALL." + str(combo("ALL", BM)[0]) + ".effect", "value": CV("ALL", BM, "effect"), "label": f"{BM} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True},
             CR("ALL", BM, "ly_st", "25S 마감 판매율"), CR("ALL", BM, "ny_n", "27S 발주 모델 수")]),
    dict(tag="함께 쓰면 낮아짐", text=f"Allover·Stripe 그래픽은 단독으로 판매율이 높았지만, C100 원단과 함께 쓴 모델 {CV('ALL','Allover·Stripe × C100','n')}개의 전체 판매율은 26S {f1(CV('ALL','Allover·Stripe × C100','st'))}%, 25S 마감 {f1(CV('ALL','Allover·Stripe × C100','ly_st'))}%로 두 해 모두 TS 전체 평균보다 낮았습니다. 27S에는 이 조합 모델이 없습니다.",
         ev=[CR("ALL", "Allover·Stripe × C100", "n", "26S 모델 수"), CR("ALL", "Allover·Stripe × C100", "st", "26S 판매율"), CR("ALL", "Allover·Stripe × C100", "ly_st", "25S 마감 판매율")]),
]
cells_note = dict(text="라이프스타일 × 핏 칸은 28S 구성의 틀로만 씁니다. 표에는 칸마다 판매율이 같은 칸 평균과 8%p 이상 다르고 해당 모델이 3개 이상인 사양만 남겼습니다.", ev=[], nocheck=True)

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
vc = MK["voc_cn"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
neg = {x["label"]: x for x in vc["overview"]["neg"]}
G, FN, SL, HV, CT = "그래픽(印花·图案·字母)", "기능(速干·凉感·冰丝)", "Slim(修身)", "Heavy(重磅)", "C100(纯棉)"
p2 = [
    dict(src="티몰", title="중국 티몰은 그래픽·Slim 상품의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 TS 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)의 상품명 키워드를 나눴습니다. 그래픽 키워드 상품은 상품 수의 {f1(tm[G]['n_pct'])}%, 판매량의 {f1(tm[G]['qty_pct'])}%였고, 상품당 판매량은 전체 평균의 {tm[G]['per_vs_all']}%였습니다. Slim 키워드 상품의 상품당 판매량은 전체 평균의 {tm[SL]['per_vs_all']}%, 기능 키워드는 {tm[FN]['per_vs_all']}%, Heavy 키워드는 {tm[HV]['per_vs_all']}%였습니다.",
         compare=f"MLB 중국 판매에서는 Front Graphic·중형 그래픽 모델의 판매율이 낮았습니다. 티몰에서는 그래픽 티가 평균보다 많이 팔렸으므로, MLB 그래픽 티는 그래픽이 있어서가 아니라 그래픽의 크기·위치 때문에 판매율이 낮았다고 봅니다. 티몰에서 Slim 상품이 많이 팔린 결과는 MLB 중국 Stretch O·{CS} 모델 판매율이 높았던 결과와 같습니다. 티몰에서 기능 상품이 많이 팔린 결과는 MLB 중국에서 기능 없음 모델 판매율이 더 높았던 결과와 다릅니다.",
         use="28S 중국 배정 모델은 Small 로고·Allover 그래픽과 Slim·Stretch O 사양을 기본으로 둡니다. 기능 모델은 2027년 4월 27S Quick drying 판매율을 본 뒤 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), R(f"market.tmall.kw.{G}.n_pct", "그래픽 키워드 상품 비중(%)"), R(f"market.tmall.kw.{G}.qty_pct", "그래픽 키워드 판매량 비중(%)"), R(f"market.tmall.kw.{G}.per_vs_all", "그래픽 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{SL}.per_vs_all", "Slim 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{FN}.per_vs_all", "기능 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{HV}.per_vs_all", "Heavy 키워드 상품당 판매량(전체 평균을 100으로 본 값)")],
         imgs=[x for k in (G, SL) for x in tm[k]["top"][:2]], verdict={"그래픽 종류": "다름", "Slim·Stretch": "같음", "기능": "다름", "Heavy": "다름"}),
    dict(src="무신사", title="무신사 랭킹에서 Graphic Tee의 랭킹 점수는 기본 티와 같았습니다",
         saw=f"무신사 TS 랭킹 상품 {mu['n']}개 중 Graphic Tee는 {f1(mu['design']['Graphic Tee']['pct'])}%, 기본 티(classic t-shirt)는 {f1(mu['design']['classic t-shirt']['pct'])}%였습니다. 랭킹 점수 가운데값은 Graphic Tee {mu['design']['Graphic Tee']['pts_med']:.0f}점, classic t-shirt {mu['design']['classic t-shirt']['pts_med']:.0f}점으로 같았습니다.",
         compare="MLB 한국 판매에서도 Front Graphic 모델은 판매율이 낮고 등판(Back) 그래픽 조합 모델은 판매율이 높아, 그래픽이 있다는 것만으로 판매율이 높지 않았습니다. 이 결과는 무신사 랭킹 결과와 같습니다.",
         use="28S 한국 그래픽 모델은 그래픽 개수보다 등판(Back) 그래픽 × Enzyme·Bio 워싱 × C/P처럼 두 해 모두 높았던 조합으로 고릅니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Graphic Tee.pct", "Graphic Tee 비중(%)"), R("market.musinsa.design.classic t-shirt.pct", "classic t-shirt 비중(%)"),
             R("market.musinsa.design.Graphic Tee.pts_med", "Graphic Tee 랭킹 점수 가운데값"), R("market.musinsa.design.classic t-shirt.pts_med", "classic t-shirt 랭킹 점수 가운데값")],
         verdict={"그래픽 종류": "같음"}),
    dict(src="무신사 후기", title="무신사 후기에서 평점이 가장 낮은 주제는 세탁·변형이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 평점이 가장 낮은 주제는 세탁·변형({rv['세탁·변형']['avg_grade']:.2f}점)이었습니다. 낮은 평점 후기에는 세탁 뒤 프린트가 갈라지거나 로고 실이 풀린다는 내용이 있었습니다.",
         compare="무신사 후기에는 MLB 한국 Enzyme·Bio 워싱 모델 판매율이 높았던 결과를 확인할 내용이 없습니다. 다만 세탁 뒤 프린트가 갈라진다는 불만은 MLB Front Graphic·중형 그래픽 모델 판매율이 낮았던 결과와 같은 방향입니다.",
         use="28S 프린트 그래픽 모델은 세탁 뒤 프린트 갈라짐 시험 결과를 품평 기준에 넣습니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), {"ref": "calc.market.musinsa.reviews", "value": rv["핏·사이즈"]["mention_pct"], "label": "핏·사이즈 언급 비중(%)"},
             {"ref": "calc.market.musinsa.reviews", "value": rv["세탁·변형"]["avg_grade"], "label": "세탁·변형 평균 평점"}],
         verdict={"그래픽 종류": "같음", "원단·후가공": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 카탈로그의 그래픽 상품은 Oldmoney·Feminine에 몰려 있었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 TS 상품 {n0(br['n'])}개 중 상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {f1(br['kw']['그래픽(그래픽·프린트·로고·레터링)']['pct'])}%였습니다. 라이프스타일별 그래픽 상품 비중은 Oldmoney {f1(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['graphic_pct'])}%, Feminine {f1(br['by_lifestyle']['Feminine']['graphic_pct'])}%, Sportive {f1(br['by_lifestyle']['Sportive street']['graphic_pct'])}%, Wellness {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%였습니다.",
         compare="MLB Wellness·Sportive 모델 중 판매율이 높았던 조합은 그래픽이 아니라 Small 로고·Stretch O·Cotton Span 조합이었습니다. 경쟁사 Wellness·Sportive 상품도 그래픽 상품 비중이 낮아, 두 결과는 같은 방향입니다.",
         use="28S Wellness·Sportive 모델은 그래픽을 늘리지 않고 Small 로고와 Stretch O·Cotton Span 사양을 유지합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.kw.그래픽(그래픽·프린트·로고·레터링).pct", "그래픽 키워드 상품 비중(%)"),
             R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).graphic_pct", "Oldmoney 그래픽 비중(%)"), R("market.brands.by_lifestyle.Feminine.graphic_pct", "Feminine 그래픽 비중(%)"),
             R("market.brands.by_lifestyle.Sportive street.graphic_pct", "Sportive 그래픽 비중(%)"), R("market.brands.by_lifestyle.Wellness.graphic_pct", "Wellness 그래픽 비중(%)")],
         verdict={"그래픽 종류": "같음", "Slim·Stretch": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물은 무지 티가 글자·숫자 무늬 티보다 많았습니다",
         saw=f"인스타 26S 시즌 게시물 중 무늬 라벨이 붙은 {ig['pattern']['labeled_posts']}건에서 무지(plain_pattern)는 {f1(ig['pattern']['dist']['plain_pattern'])}%, 글자·숫자(letters_numbers)는 {f1(ig['pattern']['dist']['letters_numbers'])}%였습니다. 게시물 반응(좋아요·댓글 가운데값)은 Graphic Tee {n0(ig['eng']['Graphic Tee'])}, classic t-shirt {n0(ig['eng']['classic t-shirt'])}이었습니다.",
         compare="무지 티 게시물이 많았던 결과는 무지에 가까운 MLB Small 로고 모델의 판매율이 높았던 결과와 같은 방향입니다. Graphic Tee 게시물의 반응이 더 높았던 결과는 MLB Front Graphic 모델 판매율이 낮았던 결과와 다릅니다.",
         use="28S 그래픽 모델 수는 27S보다 늘리지 않고, 그래픽 모델은 판매율이 높았던 Allover·등판(Back) 그래픽 위주로 고릅니다.",
         ev=[R("market.insta.pattern.labeled_posts", "무늬 라벨 게시물 수"), R("market.insta.pattern.dist.plain_pattern", "무지 비중(%)"), R("market.insta.pattern.dist.letters_numbers", "글자·숫자 비중(%)"),
             R("market.insta.eng.Graphic Tee", "Graphic Tee 반응 가운데값"), R("market.insta.eng.classic t-shirt", "classic t-shirt 반응 가운데값")],
         verdict={"그래픽 종류": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 기본 티가 많았고, 글자·숫자 무늬 티와 무지 티는 같은 비중이었습니다",
         saw=f"26S 판매 기간의 RED 티셔츠 착장 게시물 {rd['posts']}건 중 classic t-shirt는 {f1(rd['design']['dist']['classic t-shirt'])}%, Graphic Tee는 {f1(rd['design']['dist']['Graphic Tee'])}%였습니다. 무늬 라벨이 붙은 {rd['pattern']['labeled_posts']}건에서는 글자·숫자와 무지가 각각 {f1(rd['pattern']['dist']['letters_numbers'])}%였고, 핏 라벨 게시물의 {f1(rd['fit']['dist']['슬림'])}%가 슬림이었습니다.",
         compare="RED 착장 게시물에 슬림 핏이 많았던 결과는 MLB 중국 Stretch O 모델 판매율이 높았던 결과와 같습니다. 무늬 라벨 게시물은 45건뿐이어서 그래픽 판단에는 쓰지 않습니다.",
         use="28S 중국 여성 모델은 Slim·Stretch O 사양을 유지합니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.design.dist.classic t-shirt", "classic t-shirt 비중(%)"), R("market.red.season.design.dist.Graphic Tee", "Graphic Tee 비중(%)"),
             R("market.red.season.pattern.labeled_posts", "무늬 라벨 게시물 수"), R("market.red.season.pattern.dist.letters_numbers", "글자·숫자 비중(%)"), R("market.red.season.fit.dist.슬림", "슬림 비중(%)")],
         verdict={"Slim·Stretch": "같음", "그래픽 종류": "자료 적음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 핏·사이즈, 기장, 디자인 새로움 순이었습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건에서 불만이 가장 많은 주제는 핏·사이즈({neg['版型']['n']}건), 기장({neg['衣长']['n']}건), 디자인 새로움({neg['设计辨识度']['n']}건)이었습니다. 디자인 불만 중 '그림·로고가 마음에 들지 않음(너무 작음·화려함·평범함)'은 {neg['设计辨识度']['ev'][1][1]}건이었습니다.",
         compare="그림·로고 불만은 MLB 중국 Front Graphic·중형 그래픽 모델 판매율이 낮았던 결과와 같은 방향입니다. 핏·사이즈 불만이 가장 많았으므로, Slim·Stretch O 모델은 사이즈 범위도 함께 봐야 합니다.",
         use="28S 중국 그래픽 모델은 그래픽을 Small 로고 크기나 Allover 배치로 바꾸고, Slim 모델은 사이즈 범위를 품평에서 확인합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), {"ref": "calc.market.voc_cn.overview.neg", "value": neg["版型"]["n"], "label": "핏·사이즈 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["衣长"]["n"], "label": "기장 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["n"], "label": "디자인 새로움 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["ev"][1][1], "label": "그림·로고 불만 수"}],
         verdict={"그래픽 종류": "같음", "Slim·Stretch": "확인 필요"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="그래픽 종류", claim="Front Graphic·중형 그래픽 모델은 판매율이 낮고, Small 로고·Allover·Monogram Aop 모델은 높다", own="Front Graphic 한국·중국 낮음, 중형 그래픽 한국·전체 낮음(두 해)", action="중형 그래픽 제외 후보의 물량을 판매율이 높은 조합의 확대 후보 모델로 옮김"),
    dict(key="Slim·Stretch", claim="중국은 Slim·Stretch O·Cotton Span이 높다", own="중국 높음(두 해)", action="중국 배정 모델의 기본 사양을 Stretch O·Cotton Span으로 둠"),
    dict(key="원단·후가공", claim="한국은 Enzyme·Bio 워싱 × C/P가 높고 Soft 유연 가공이 낮다", own="한국 높음·낮음(두 해)", action="한국 배정 모델의 기본 사양을 Enzyme·Bio 워싱 × C/P로 둠"),
    dict(key="기능", claim="중국은 기능 없음 모델이 더 잘 팔렸다", own="중국 기능 없음 높음(두 해)", action="27S Quick drying 모델 판매율을 확인한 뒤 결정함"),
    dict(key="Heavy", claim="Heavy는 단독으로 늘리지 않는다(한국 낮음, Stretch O와 함께일 때만 높음)", own="한국 Heavy 낮음(두 해)", action="Heavy 원단은 Stretch O와 함께 쓰는 Oldmoney·Wellness 모델에만 씀"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개 중 발주가 있는 {CNT['judged']}개를 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하는 모델 {CNT['cut']}개는 제외 후보입니다. 한국·중국에 모두 발주했는데 한 지역에서만 판매율이 높은 모델 {CNT['shift']}개는 지역 재배정, 판매율이 높은 조합에만 해당하는 모델 {CNT['up']}개는 확대 후보입니다. 높은 조합과 낮은 조합에 함께 해당하거나 근거가 약한 모델 {CNT['hold']}개, 사양 변경 판정 모델 {CNT['chg_v']}개, 근거 없음 모델 {CNT['nob']}개는 27S 발주 그대로 둡니다. 27S 발주가 없는 {CNT['none']}개는 판정하지 않았습니다.",
                ev=CE("n27", "judged", "cut", "shift", "up", "hold", "chg_v", "nob", "none"))
p4_qty = dict(text=f"한국 28S 발주는 27S {n0(mv['KOR']['total27'])}pcs에서 {n0(mv['KOR']['total28'])}pcs로, 중국 28S 발주는 {n0(mv['CHN']['total27'])}pcs에서 {n0(mv['CHN']['total28'])}pcs로 바뀝니다. 지역 재배정 모델은 판매율이 낮은 지역의 발주를 높은 지역으로 옮기되, 높은 지역 27S 발주의 50%까지만 옮겼습니다. 제외 후보의 물량은 같은 지역 확대 후보 모델에 27S 발주 비율대로 나눠 주되 모델마다 27S 발주의 50%까지만 늘렸고, 받을 수 있는 양을 넘는 중국 물량 {n0(mv['CHN']['reduce'])}pcs는 줄였습니다.",
              ev=[R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"), R("plan.moves.CHN.reduce", "중국 줄이는 물량(pcs)")])


# ── 28S 추천 상품(제외 후보는 부록으로) ───────────────────────────
ROWS = PL["rows"]
RK = {"한국": "KOR", "중국": "CHN", "전체": "ALL"}


def find_combo(tag):
    rg, nm_ = tag.split(" · ", 1)
    reg_ = RK[rg]
    for i, f in enumerate(O["combos"][reg_]):
        if f["name"] == nm_ and f["verdict"] == "확실":
            return reg_, i, f
    return reg_, None, None


up_m = ms("확대 후보")
groups, gkey = {}, {}
for m in up_m:
    inc = [r for r in ("KOR", "CHN") if ROWS[m["code"]][r] > (m["ord_kor"] if r == "KOR" else m["ord_chn"])]
    tags = [t for r in inc for t in m[r]["high"] if find_combo(t)[2]]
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
    qty_txt = "·".join(f"{RN_[r]} {n0(q27[r])}pcs에서 {n0(q28[r])}pcs로" for r in ("KOR", "CHN") if q28[r] != q27[r])
    if key:
        reg_, i, f = find_combo(key)
        pth = f"own.combos.{reg_}.{i}"
        why = f"{RN_[reg_]} 26S {f['name']} 모델 {f['n']}개의 판매율이 26S {f1(f['st'])}%, 25S 마감 {f1(f['ly_st'])}%로 두 해 모두 {RN_[reg_] if reg_ != 'ALL' else 'TS 전체'} 평균보다 높았습니다."
        ev = [R(pth + ".n", f"{RN_[reg_]} · {f['name']} · 26S 모델 수"), R(pth + ".st", f"{RN_[reg_]} · {f['name']} · 26S 판매율"), R(pth + ".ly_st", f"{RN_[reg_]} · {f['name']} · 25S 마감 판매율")]
        title, ev26 = f["name"], f.get("models", [])
    else:
        why = "판매율이 높은 라벨값 하나에만 해당하고 판매율이 낮은 값이 없는 모델입니다."
        ev, title, ev26 = [], "높은 라벨값에만 해당하는 모델", []
    rec_groups.append(dict(title=title, region=(RN_[find_combo(key)[0]] if key else ""), why=dict(text=why, ev=ev), qty=dict(text=f"27S 모델 {len(mm)}개의 물량을 {qty_txt} 늘립니다.", ev=qev),
                           codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {REC_N}개입니다. 판매율이 두 해 모두 높은 조합에만 해당하는 모델 {CNT['up']}개는 물량을 늘리고, 한국과 중국 판정이 갈린 모델 {CNT['shift']}개는 판매율이 높은 지역으로 물량을 옮기며, 나머지 모델은 27S 발주대로 추천합니다. 늘리는 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다.",
                 ev=CE("judged", "up", "shift") + [{"ref": "calc.models27 (센 수)", "value": REC_N, "label": "28S 추천 모델 수"}] + [{"ref": "calc.plan.rows (합계)", "value": round(add_reg[r]), "label": f"{RN_[r]} 확대 후보에 더한 물량(pcs)"} for r in ("KOR", "CHN")])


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


conf_c = {r: [f for f, x in CO["region"][r]["fam"].items() if x["verdict"] == "확실"] for r in ("KOR", "CHN")}
lo_kor = [f for f in conf_c["KOR"] if CO["region"]["KOR"]["fam"][f]["dir"] == "낮음" and f != "white"]
lo_chn = [f for f in conf_c["CHN"] if CO["region"]["CHN"]["fam"][f]["dir"] == "낮음"]
hi_chn = [f for f in conf_c["CHN"] if CO["region"]["CHN"]["fam"][f]["dir"] == "높음"]
color_blocks = [
    dict(tag="한국 컬러", text=f"한국 컬러 단위(스타일 × 컬러) 판매율은 black이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%)보다 높았고, white는 {f1(FV('KOR','white','st'))}%, {f1(FV('KOR','white','ly_st'))}%로 두 해 모두 낮았습니다. {'·'.join(lo_kor)} 컬러도 두 해 모두 한국 평균보다 낮았습니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FR("KOR", "white", "st", "26S 판매율"), FR("KOR", "white", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율")]),
    dict(tag="중국 컬러", text=f"중국 컬러 단위 판매율은 {'·'.join(f'{f} {f1(FV(chr(67)+chr(72)+chr(78), f, chr(115)+chr(116)))}%' for f in hi_chn)}가 두 해 모두 중국 평균(26S {f1(CO['region']['CHN']['avg'])}%)보다 높았고, {'·'.join(f'{f} {f1(FV(chr(67)+chr(72)+chr(78), f, chr(115)+chr(116)))}%' for f in lo_chn)}는 두 해 모두 낮았습니다. 중국 white·black 판매율은 중국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=[R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율")] + [FR("CHN", f, "st", "26S 판매율") for f in hi_chn + lo_chn]),
    dict(tag="27S 발주 컬러 비중", text=f"한국 27S 발주에서 black 비중은 {f1(MX('KOR','black')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%보다 낮습니다. 중국 27S 발주에서 blue 비중은 {f1(MX('CHN','blue')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','blue')[1]['sale_pct'])}%보다 높고, pink 비중은 {f1(MX('CHN','pink')[1]['ord_pct'])}%로 판매 비중 {f1(MX('CHN','pink')[1]['sale_pct'])}%보다 낮습니다.",
         ev=[MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "sale_pct", "26S 판매 비중(%)"),
             MR("CHN", "pink", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "pink", "sale_pct", "26S 판매 비중(%)")]),
]
LSC = CO["lifestyle"]
st_kor_b = next(x for x in LSC["Street"]["KOR"]["hi"] if x["family"] == "black")
st_kor_w = next(x for x in LSC["Street"]["KOR"]["lo"] if x["family"] == "white")
sp_kor_b = next(x for x in LSC["Sportive"]["KOR"]["hi"] if x["family"] == "black")
color_blocks.append(dict(tag="라이프스타일 안 컬러", text=f"한국 Street 모델 안에서는 black 컬러 단위 판매율이 {f1(st_kor_b['st'])}%로 Street 한국 평균({f1(LSC['Street']['KOR']['avg'])}%)보다 높았고 white는 {f1(st_kor_w['st'])}%로 낮았습니다. 한국 Sportive 모델 안에서도 black 판매율이 {f1(sp_kor_b['st'])}%로 Sportive 한국 평균({f1(LSC['Sportive']['KOR']['avg'])}%)보다 높았습니다.",
                         ev=[{"ref": "calc.color.lifestyle.Street.KOR.hi", "value": st_kor_b["st"], "label": "한국 Street · black 판매율"}, {"ref": "calc.color.lifestyle.Street.KOR.avg", "value": LSC["Street"]["KOR"]["avg"], "label": "한국 Street 평균"},
                             {"ref": "calc.color.lifestyle.Street.KOR.lo", "value": st_kor_w["st"], "label": "한국 Street · white 판매율"}, {"ref": "calc.color.lifestyle.Sportive.KOR.hi", "value": sp_kor_b["st"], "label": "한국 Sportive · black 판매율"},
                             {"ref": "calc.color.lifestyle.Sportive.KOR.avg", "value": LSC["Sportive"]["KOR"]["avg"], "label": "한국 Sportive 평균"}]))
FP = CO["fam_plan"]


def FPi(r, fam):
    return next(i for i, x in enumerate(FP[r]) if x["family"] == fam)


def FPR(r, fam, field, label):
    return R(f"color.fam_plan.{r}.{FPi(r, fam)}.{field}", f"{RN_[r]} · {fam} · {label}")


def FPV(r, fam, field):
    return FP[r][FPi(r, fam)][field]


color_blocks.append(dict(tag="28S 컬러 물량", text=f"28S 컬러 물량은 모델마다 27S 컬러 발주에, 두 해 모두 확인된 컬러 계열의 판매율 지수(계열 판매율 ÷ 지역 평균)를 곱해 다시 나눴습니다. 그 결과 한국 black 비중은 27S {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로, 한국 white 비중은 {f1(FPV('KOR','white','pct27'))}%에서 {f1(FPV('KOR','white','pct28'))}%로 바뀝니다. 중국 blue 비중은 27S {f1(FPV('CHN','blue','pct27'))}%에서 28S {f1(FPV('CHN','blue','pct28'))}%로, 중국 grey 비중은 {f1(FPV('CHN','grey','pct27'))}%에서 {f1(FPV('CHN','grey','pct28'))}%로 바뀝니다.",
                         ev=[FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "white", "pct27", "27S 비중(%)"), FPR("KOR", "white", "pct28", "28S 비중(%)"),
                             FPR("CHN", "blue", "pct27", "27S 비중(%)"), FPR("CHN", "blue", "pct28", "28S 비중(%)"), FPR("CHN", "grey", "pct27", "27S 비중(%)"), FPR("CHN", "grey", "pct28", "28S 비중(%)")]))
top_color = dict(text=f"한국에서는 black 컬러 판매율(26S {f1(FV('KOR','black','st'))}%)이 두 해 모두 한국 평균보다 높았는데 27S 한국 발주의 black 비중({f1(MX('KOR','black')[1]['ord_pct'])}%)이 26S 판매 비중({f1(MX('KOR','black')[1]['sale_pct'])}%)보다 낮기 때문에, 28S 한국 추천 모델의 black 비중을 {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")])
# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
_HL = re.compile(r"·(Heavy|Light)\)")
nm0 = lambda t: _HL.sub(")", str(t))
COLK = {"GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부", "GFX_SIZE": "그래픽 크기", "GFX_POS": "그래픽 위치", "FINISHING_G": "후가공", "WEIGHT_GROUP": "무게",
        "FABRIC_BLEND": "원단 혼용", "SHEER": "비침", "WEAVE": "조직", "STRECH": "스트레치", "FUNCTION_G": "기능", "TYPE": "기장·소매"}
SG = C["own"]["singles"]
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
        domf = lambda x: x.get("top_pct", 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
        if domf(a1):
            nx = next(((v, x) for v, x in vs[1:] if not domf(x)), None)
            dom = f" 다만 {nm(v1)}은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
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

# ── PART 5 결정 ─────────────────────────────────────────────────
big_shift = max(PL["shift"], key=lambda x: x["qty"])

K_BACK = "Back × Enzyme·Bio 워싱 × C/P"
top_new = [
    dict(text=f"Monogram Aop × Jacquard 모델(26S 전체 {f1(CV('ALL','Monogram Aop × Jacquard','st'))}%), 중국 Small 그래픽 × Stretch O 모델({f1(CV('CHN','Small × Stretch O','st'))}%), 한국 등판(Back) 그래픽 × Enzyme·Bio 워싱 × C/P 모델({f1(CV('KOR',K_BACK,'st'))}%)의 판매율이 26S와 25S 마감 모두 평균보다 높았기 때문에, 28S에는 이 조합에 해당하는 27S 모델 {CNT['up']}개를 늘려 추천합니다. 늘리는 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다.",
         ev=CE("up") + [CR("ALL", "Monogram Aop × Jacquard", "st", "26S 판매율"), CR("CHN", "Small × Stretch O", "st", "26S 판매율"), CR("KOR", K_BACK, "st", "26S 판매율")] + [{"ref": "calc.plan.rows (합계)", "value": round(add_reg[r]), "label": f"{RN_[r]} 늘리는 물량(pcs)"} for r in ("KOR", "CHN")]),
    top[1],
    top_color,
    dict(text=f"27S 모델 {CNT['shift']}개는 한국과 중국 중 한 지역에서만 판매율이 높은 조합에 해당했기 때문에, 28S에는 판매율이 높은 지역으로 물량을 옮겨 추천합니다. 가장 큰 이동은 {big_shift['code']} 모델의 {n0(big_shift['qty'])}pcs입니다.",
         ev=CE("shift") + [{"ref": "calc.plan.shift", "value": big_shift["qty"], "label": f"{big_shift['code']} 지역 이동 물량(pcs)"}]),
]

p5 = [
    dict(text=f"지역 재배정 중 가장 큰 이동은 {big_shift['code']} 모델의 27S {'중국' if big_shift['to'] == 'KOR' else '한국'} 발주 중 {n0(big_shift['qty'])}pcs를 {'한국' if big_shift['to'] == 'KOR' else '중국'}으로 옮기는 안입니다. {'한국' if big_shift['to'] == 'KOR' else '중국'} 매장이 이 물량을 소화할 수 있는지 확인한 뒤 확정합니다.",
         ev=[{"ref": "calc.plan.shift", "value": big_shift["qty"], "label": f"{big_shift['code']} 지역 이동 물량(pcs)"}]),
    dict(text=f"중국 28S 발주를 {n0(mv['CHN']['reduce'])}pcs 줄이는 안을 받을지, 그 물량을 새 시험 모델로 돌릴지 정합니다.", ev=[R("plan.moves.CHN.reduce", "중국 줄이는 물량(pcs)")]),
    dict(text=f"27S Monogram Aop 모델 {CNT['mono']}개 중 {CNT['mono_soft']}개가 Soft 유연 가공으로 적혀 있습니다. 26S에서 판매율이 두 해 모두 높았던 조합은 Monogram Aop × Enzyme·Bio 워싱(모델 {CV('ALL','Monogram Aop × Enzyme·Bio 워싱','n')}개)이었고, Monogram Aop × Soft 유연 가공 조합은 판정 기준을 넘는 26S 결과가 없었습니다. 27S 작업지시서에서 실제 가공을 확인하고, 2027년 4월 27S 판매율로 두 후가공을 비교한 뒤 28S 후가공을 정합니다.", ev=CE("mono", "mono_soft") + [CR("ALL", "Monogram Aop × Enzyme·Bio 워싱", "n", "26S 모델 수")]),
    dict(text="2027년 4월 27S 판매율로 확인할 것: Quick drying·Anti-Bacterial 신규 기능 모델, Long Sleeve 모델, Front Small Logo 모델(26S와 25S 결과가 반대).", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다. 25S 마감 확인 규칙은 라벨값 하나와 같습니다.",
         "조합 효과: 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율과 실제 판매율의 차이입니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합에만 해당하면 확대 후보입니다. 판매율이 높은 2개 조합과 한 값만 다르고 그 값이 그 지역에서 낮은 값이면 사양을 바꿀 수 있는 모델로 표시합니다.",
         "28S 물량: 지역 재배정은 낮은 지역 발주를 높은 지역으로 옮기되 높은 지역 27S 발주의 50%까지만 옮기고, 남는 양이 300pcs 또는 10% 미만이면 함께 옮깁니다. 제외 후보 물량은 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양은 줄입니다."]
gaps = ["WASHED는 26S 모델 143개 중 141개가 X, NECK_TYPE은 138개가 미입력이라 판단하지 않았습니다.",
        "FINISHING 칸에는 26S는 공정 하나, 27S는 여러 공정이 이어 적혀 있어, 두 시즌 모두 주 공정 하나로 묶어 비교했습니다.",
        "27S 모델 12개의 FABRIC_BLEND 칸에 혼용률이 아니라 조직 이름 Ribbed가 적혀 있습니다.",
        "티몰 상품에는 라벨이 없어 상품명 키워드로 사양을 나눴습니다. 상품명에 키워드가 없는 상품은 그 사양이 없는 상품으로 셌습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다. 컬러 단위 평균(한국 26S 66.3%)도 스타일 단위 평균(65.0%)과 다릅니다.",
        "27S 모델의 '이전 모델' 칸은 대부분 메모여서, 26S 원래 모델의 판매율로 제외 후보를 걸러내지 못했습니다."]

REC_ALL = CNT["judged"] - CNT["cut"]
BIG_SH = max(C["plan"]["shift"], key=lambda x: x["qty"])
head_lines = [
    f"두 해 모두 판매율이 높았던 라벨 조합과 컬러 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개 중 {REC_ALL}개를 추천합니다.",
    f"· 늘릴 모델 {CNT['up']}개 — Monogram Aop × Jacquard(26S 판매율 {f1(CV('ALL','Monogram Aop × Jacquard','st'))}%), 중국 Small 그래픽 × Stretch O({f1(CV('CHN','Small × Stretch O','st'))}%), 한국 등판 그래픽 × Enzyme·Bio 워싱 × C/P({f1(CV('KOR',K_BACK,'st'))}%) 조합에 해당하는 모델입니다.",
    f"· 지역을 옮길 모델 {CNT['shift']}개 — 판매율이 높은 지역으로 물량을 옮기며, 가장 큰 이동은 {BIG_SH['code']} 모델의 {n0(BIG_SH['qty'])}pcs입니다.",
    "· 원단 — 한국 배정 모델은 Enzyme·Bio 워싱 × C/P, 중국 배정 모델은 Cotton Span·Stretch O 사양으로 정합니다.",
    f"· 컬러 — 한국 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
    f"· 28S 물량 — 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs이고, 늘리는 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "cut", "up", "shift") + [{"ref": "calc.models27 (판정 모델 − 제외)", "value": REC_ALL, "label": "28S 추천 모델 수"}] + top_new[0]["ev"] + top_new[3]["ev"]
                + [FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")])
out = dict(stem="TS_28S", title="TS 28S — 이너 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-18",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank, p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT, cut_note=dict(text=f"27S 모델 {CNT['cut']}개는 발주한 지역에서 판매율이 낮은 조합에만 해당해 28S 추천에서 뺐습니다. 그중 {CNT['cut_chn']}개는 중국에만 발주한 모델입니다.", ev=CE('cut', 'cut_chn')))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / "TS_28S.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
