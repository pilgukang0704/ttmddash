"""12/20 새 판 TR_28S 원고 — ne_write_TS.py 틀. 숫자는 review/new/TR_28S_calc.json 에서 바로 가져오고, 블록마다 근거 경로(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
TR은 26S 모델 13개 · 27S 모델 21개로 표본이 작다 → 두 해 확인 결과도 '신호'로 쓰고, 27S에 새로 들어온 사양은 '근거 없음'으로 밝힌다.
  python scripts/ne_write_TR.py  →  analysis/new/TR_28S.json
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "review/new/TR_28S_calc.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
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


def f1(x):
    return f"{x:.1f}"


def n0(x):
    return f"{round(x):,}"


A = O["avg"]
LA = O["ly_avg"]
avg_ev = [R("own.avg.ALL", "TR 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "TR 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)"),
          R("own.n26", "26S 모델 수"), R("own.n25", "25S 모델 수"), R("own.n27", "27S 모델 수")]
cnt = {}
for m in M:
    cnt[m["verdict"]] = cnt.get(m["verdict"], 0) + 1
ms = lambda v: [m for m in M if m["verdict"] == v]
mv = PL["moves"]
S = O["singles"]
# 26S에 3개 이상 있던 조직 값(Double Knit·French Terry)이 아닌 27S 모델, 기능 사양을 쓴 27S 모델
new_weave = [m for m in M if m["labels"].get("WEAVE") not in S["WEAVE"]]
func27 = [m for m in M if m["labels"].get("FUNCTION_G") != "기능 없음"]
nob_new = [m for m in ms("근거 없음") if m in new_weave or m in func27]
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": sum(1 for m in ms("제외 후보") if not m["ord_kor"]),
       "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0), "new_weave": len(new_weave), "func27": len(func27), "nob_new": len(nob_new),
       "cut_street": sum(1 for m in ms("제외 후보") if m["lifestyle"] == "Street"),
       "hold_kor_sxcp": sum(1 for m in ms("유지(판단 보류)") if m["ord_kor"] and "전체 · Stretch X × C/P" in m["KOR"]["low"])}
CNT["judged"] = CNT["n27"] - CNT["none"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수",
      "nob": "근거 없음 모델 수", "judged": "판정한 27S 모델 수", "new_weave": "26S에 3개 미만이던 조직을 쓴 27S 모델 수", "func27": "기능 사양을 쓴 27S 모델 수",
      "nob_new": "근거 없음 중 새 조직·기능 모델 수", "cut_street": "제외 후보 중 Street 모델 수", "hold_kor_sxcp": "한국 발주가 있는 Stretch X × C/P 유지 모델 수"}
CE = lambda *ks: [{"ref": "calc.models27 (센 수)", "value": CNT[k], "label": CL[k]} for k in ks]
cut_m = ms("제외 후보")
cut_codes = "·".join(m["code"] for m in cut_m)
SXCP = "Stretch X × C/P"
FSL = "Front Small Logo × 300~339g"
EZ = "300~339g × Enzyme·Bio 워싱"
EZi = combo("ALL", EZ)[0]
up_m = ms("확대 후보")
UPC = up_m[0]["code"] if up_m else ""
UPN = up_m[0]["name"] if up_m else ""

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S TR 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. 아래의 모든 라벨값과 조합은 판매율을 같은 지역의 이 평균과 비교했습니다. 26S TR 모델은 {O['n26']}개, 25S는 {O['n25']}개, 27S는 {O['n27']}개라 모델 수가 적습니다. 그래서 두 해 모두 같은 쪽으로 나온 결과도 몇 개 모델이 만든 신호로 읽습니다.",
                ev=avg_ev)
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 칸 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. 25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="그래픽", text=f"Big·Mega 크기 그래픽 모델의 판매율은 전체 26S {f1(SV('GFX_SIZE','Big·Mega','ALL','st'))}%, 25S 마감 {f1(SV('GFX_SIZE','Big·Mega','ALL','ly_st'))}%로 두 해 모두 TR 전체 평균보다 낮았고, 중국에서도 26S {f1(SV('GFX_SIZE','Big·Mega','CHN','st'))}%, 25S 마감 {f1(SV('GFX_SIZE','Big·Mega','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았습니다. 등판(Back) 그래픽 모델의 중국 판매율도 26S {f1(SV('GFX_POS','Back','CHN','st'))}%, 25S 마감 {f1(SV('GFX_POS','Back','CHN','ly_st'))}%로 두 해 모두 낮았습니다. 한국에서 판매한 Big·Mega·등판 그래픽 모델은 판단 기준 수보다 적어 한국 판단은 하지 않았습니다.",
         ev=[SR("GFX_SIZE", "Big·Mega", "ALL", "st", "26S 판매율"), SR("GFX_SIZE", "Big·Mega", "ALL", "ly_st", "25S 마감 판매율"), SR("GFX_SIZE", "Big·Mega", "CHN", "st", "26S 판매율"), SR("GFX_SIZE", "Big·Mega", "CHN", "ly_st", "25S 마감 판매율"),
             SR("GFX_POS", "Back", "CHN", "st", "26S 판매율"), SR("GFX_POS", "Back", "CHN", "ly_st", "25S 마감 판매율")]),
    dict(tag="조직·텍스처", text=f"French Terry 조직 모델 {SV('WEAVE','French Terry','ALL','n')}개의 중국 판매율은 26S {f1(SV('WEAVE','French Terry','CHN','st'))}%, 25S 마감 {f1(SV('WEAVE','French Terry','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았습니다. 텍스처(Ra) Ra-Lv3 모델의 중국 판매율도 26S {f1(SV('RA','Ra-Lv3','CHN','st'))}%로 French Terry와 같은데, 같은 26S 모델들이 French Terry와 Ra-Lv3를 함께 가졌기 때문입니다. 반대로 Double Knit 모델의 중국 판매율은 26S {f1(SV('WEAVE','Double Knit','CHN','st'))}%로 중국 평균보다 높았지만, 25S 마감에 같은 조직 모델이 {SV('WEAVE','Double Knit','CHN','ly_n')}개뿐이라 '26S만'으로 둡니다.",
         ev=[SR("WEAVE", "French Terry", "ALL", "n", "26S 모델 수"), SR("WEAVE", "French Terry", "CHN", "st", "26S 판매율"), SR("WEAVE", "French Terry", "CHN", "ly_st", "25S 마감 판매율"), SR("RA", "Ra-Lv3", "CHN", "st", "26S 판매율"),
             SR("WEAVE", "Double Knit", "CHN", "st", "26S 판매율"), SR("WEAVE", "Double Knit", "CHN", "ly_n", "25S 마감 모델 수")]),
    dict(tag="스트레치·혼용", text=f"Stretch X 모델의 중국 판매율은 26S {f1(SV('STRECH','X','CHN','st'))}%, 25S 마감 {f1(SV('STRECH','X','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았고, 혼용 C/P 모델도 26S {f1(SV('FABRIC_BLEND','C/P','CHN','st'))}%, 25S 마감 {f1(SV('FABRIC_BLEND','C/P','CHN','ly_st'))}%로 낮았습니다. 26S에서 Stretch X 모델과 C/P 모델은 같은 모델 {SV('STRECH','X','ALL','n')}개입니다. 같은 모델의 한국 판매율은 {f1(SV('STRECH','X','KOR','st'))}%로 한국 평균 {f1(A['KOR'])}%보다 높았으므로, 이 사양의 판매율이 낮다는 판단은 중국에만 해당합니다.",
         ev=[SR("STRECH", "X", "CHN", "st", "26S 판매율"), SR("STRECH", "X", "CHN", "ly_st", "25S 마감 판매율"), SR("FABRIC_BLEND", "C/P", "CHN", "st", "26S 판매율"), SR("FABRIC_BLEND", "C/P", "CHN", "ly_st", "25S 마감 판매율"),
             SR("STRECH", "X", "ALL", "n", "26S 모델 수"), SR("STRECH", "X", "KOR", "st", "26S 판매율"), R("own.avg.KOR", "한국 26S 평균 판매율(%)")]),
    dict(tag="후가공·넥", text=f"Enzyme·Bio 워싱 모델의 전체 판매율은 26S {f1(SV('FINISHING_G','Enzyme·Bio 워싱','ALL','st'))}%로 TR 전체 평균보다 높았지만, 25S 마감에서는 {f1(SV('FINISHING_G','Enzyme·Bio 워싱','ALL','ly_st'))}%로 25S 마감 평균 {f1(LA['ALL'])}%보다 낮아 '엇갈림'입니다. 넥 타입 Stand Neck 모델의 중국 판매율은 26S {f1(SV('NECK_TYPE','Stand Neck','CHN','st'))}%로 중국 평균보다 높았지만, 25S 마감 같은 넥 모델이 {SV('NECK_TYPE','Stand Neck','CHN','ly_n')}개뿐이라 '26S만'입니다.",
         ev=[SR("FINISHING_G", "Enzyme·Bio 워싱", "ALL", "st", "26S 판매율"), SR("FINISHING_G", "Enzyme·Bio 워싱", "ALL", "ly_st", "25S 마감 판매율"), R("own.ly_avg.ALL", "TR 전체 25S 마감 판매율(%)"),
             SR("NECK_TYPE", "Stand Neck", "CHN", "st", "26S 판매율"), SR("NECK_TYPE", "Stand Neck", "CHN", "ly_n", "25S 마감 모델 수")]),
    dict(tag="기능·무게", text=f"26S TR 모델 {O['n26']}개 중 {SV('FUNCTION_G','기능 없음','ALL','n')}개가 기능 없음 모델이라, 기능 사양의 판매율은 26S 판매로 판단할 수 없습니다. 27S에는 기능 사양을 쓴 모델이 {CNT['func27']}개로 늘었습니다. 제품 무게감 Light 모델의 전체 판매율은 26S {f1(SV('PRDT_WEIGHT','Light','ALL','st'))}%로 TR 전체 평균보다 낮았지만 25S 마감은 {f1(SV('PRDT_WEIGHT','Light','ALL','ly_st'))}%로 높았는데, 27S 모델 중 Light 모델은 {S['PRDT_WEIGHT']['Light']['ny_n']}개입니다.",
         ev=[R("own.n26", "26S 모델 수"), SR("FUNCTION_G", "기능 없음", "ALL", "n", "26S 모델 수")] + CE("func27") + [SR("PRDT_WEIGHT", "Light", "ALL", "st", "26S 판매율"), SR("PRDT_WEIGHT", "Light", "ALL", "ly_st", "25S 마감 판매율"),
                                                                                                    R("own.singles.PRDT_WEIGHT.Light.ny_n", "27S Light 모델 수")]),
]

combos = [
    dict(tag="전체 높음", text=f"300~339g 원단에 Enzyme·Bio 워싱을 함께 쓴 26S 모델 {CV('ALL',EZ,'n')}개의 전체 판매율은 26S {f1(CV('ALL',EZ,'st'))}%, 25S 마감 {f1(CV('ALL',EZ,'ly_st'))}%로 두 해 모두 TR 전체 평균보다 높았습니다. 그런데 27S에는 이 조합 모델이 {CV('ALL',EZ,'ny_n')}개입니다. 27S의 Enzyme·Bio 워싱 모델 {get(f'own.combos.ALL.{EZi}.ny_rest.FB_BAND.n')}개는 모두 ≥340g 원단이고, 27S 300~339g 모델 {get(f'own.combos.ALL.{EZi}.ny_rest.FINISHING_G.n')}개는 염색 가공이나 Soft 유연 가공을 썼습니다.",
         ev=[CR("ALL", EZ, "n", "26S 모델 수"), CR("ALL", EZ, "st", "26S 판매율"), CR("ALL", EZ, "ly_st", "25S 마감 판매율"), CR("ALL", EZ, "ny_n", "27S 발주 모델 수"),
             R(f"own.combos.ALL.{EZi}.ny_rest.FB_BAND.n", "27S Enzyme·Bio 워싱 모델 수(원단 중량은 다름)"), R(f"own.combos.ALL.{EZi}.ny_rest.FINISHING_G.n", "27S 300~339g 모델 수(후가공은 다름)")]),
    dict(tag="전체 높음", text=f"Front Small Logo × 300~339g 모델 {CV('ALL',FSL,'n')}개의 전체 판매율은 26S {f1(CV('ALL',FSL,'st'))}%, 25S 마감 {f1(CV('ALL',FSL,'ly_st'))}%로 두 해 모두 TR 전체 평균보다 높았습니다. 다만 입고가 가장 많은 여성 베이직 슬림핏 후드집업(3FTRB1561)을 빼면 판매율이 {f1(CV('ALL',FSL,'ex_top_st'))}%로 TR 전체 평균 {f1(A['ALL'])}%와 거의 같아, 이 조합은 모델 하나에 기댄 약한 신호입니다. 27S에 이 조합으로 발주한 모델은 {CV('ALL',FSL,'ny_n')}개입니다.",
         ev=[CR("ALL", FSL, "n", "26S 모델 수"), CR("ALL", FSL, "st", "26S 판매율"), CR("ALL", FSL, "ly_st", "25S 마감 판매율"), CR("ALL", FSL, "ex_top_st", "입고 1위 뺀 판매율"), R("own.avg.ALL", "TR 전체 26S 판매율(%)"), CR("ALL", FSL, "ny_n", "27S 발주 모델 수")]),
    dict(tag="중국 낮음", text=f"Stretch X × C/P 모델 {CV('CHN',SXCP,'n')}개의 중국 판매율은 26S {f1(CV('CHN',SXCP,'st'))}%, 25S 마감 {f1(CV('CHN',SXCP,'ly_st'))}%로 두 해 모두 중국 평균보다 낮았고, 전체 판매율도 26S {f1(CV('ALL',SXCP,'st'))}%, 25S 마감 {f1(CV('ALL',SXCP,'ly_st'))}%로 낮았습니다. 이 조합의 26S 모델 중 데님라이크 모노그램 빈티지 빅럭스 후드집업(3ATRM0261)과 엠트릿 등판 레터 메가오버핏 후드집업(3ATRB0361)은 Street 모델입니다. 27S에도 이 조합 모델이 {CV('CHN',SXCP,'ny_n')}개 있습니다.",
         ev=[CR("CHN", SXCP, "n", "26S 모델 수"), CR("CHN", SXCP, "st", "26S 판매율"), CR("CHN", SXCP, "ly_st", "25S 마감 판매율"), CR("ALL", SXCP, "st", "26S 판매율"), CR("ALL", SXCP, "ly_st", "25S 마감 판매율"), CR("CHN", SXCP, "ny_n", "27S 발주 모델 수")]),
    dict(tag="중국 높음(26S만)", text=f"중국에서는 Small & Medium Logo × 300~339g × Double Knit 모델 {CV('CHN','Small & Medium Logo × 300~339g × Double Knit','n')}개의 26S 판매율이 {f1(CV('CHN','Small & Medium Logo × 300~339g × Double Knit','st'))}%, Small & Medium Logo × Ra-Lv2 모델 {CV('CHN','Small & Medium Logo × Ra-Lv2','n')}개가 {f1(CV('CHN','Small & Medium Logo × Ra-Lv2','st'))}%로 중국 평균보다 높았습니다. 두 조합 모두 25S 마감에 같은 조합 모델이 거의 없어 26S 한 해의 신호입니다. 27S에 Small & Medium Logo × Ra-Lv2로 발주한 모델은 {CV('CHN','Small & Medium Logo × Ra-Lv2','ny_n')}개입니다.",
         ev=[CR("CHN", "Small & Medium Logo × 300~339g × Double Knit", "n", "26S 모델 수"), CR("CHN", "Small & Medium Logo × 300~339g × Double Knit", "st", "26S 판매율"),
             CR("CHN", "Small & Medium Logo × Ra-Lv2", "n", "26S 모델 수"), CR("CHN", "Small & Medium Logo × Ra-Lv2", "st", "26S 판매율"), CR("CHN", "Small & Medium Logo × Ra-Lv2", "ny_n", "27S 발주 모델 수")]),
]
effects = [
    dict(tag="겹친 값", text=f"Stretch X × C/P 조합의 중국 조합 효과는 {f1(CV('CHN',SXCP,'effect'))}%p입니다. 이 값은 두 사양을 함께 쓰면 판매율이 오른다는 뜻이 아닙니다. 26S에서 Stretch X와 C/P가 같은 모델 {CV('CHN',SXCP,'n')}개에 겹쳐 있어, 낮은 값 두 개를 더한 예상 판매율({f1(CV('CHN',SXCP,'expect'))}%)이 실제 판매율 {f1(CV('CHN',SXCP,'st'))}%보다 더 낮게 잡혔기 때문입니다. 그래서 이 조합은 사양 하나가 낮은 결과로 읽습니다.",
         ev=[CR("CHN", SXCP, "effect", "조합 효과(%p)"), CR("CHN", SXCP, "n", "26S 모델 수"), CR("CHN", SXCP, "expect", "단독 값으로 예상한 판매율"), CR("CHN", SXCP, "st", "26S 판매율")]),
]
cells_note = dict(text="라이프스타일 × 핏 칸은 28S 구성의 틀로만 씁니다. TR은 칸마다 26S 모델이 적어, 칸 평균과 8%p 이상 다르고 해당 모델이 3개 이상인 사양이 한 칸에서도 나오지 않았습니다.", ev=[], nocheck=True)

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
vc = MK["voc_cn"]
br = MK["brands"]
rvi = {t["theme"]: i for i, t in enumerate(mu["reviews"])}
rv = {t["theme"]: t for t in mu["reviews"]}
G, FN, STR, CR_, SL, WV, GM = "그래픽(印花·图案·字母)", "기능(速干·凉感·冰丝)", "Stretch(弹力)", "크롭(短款·露脐)", "Slim(修身)", "조직(华夫·罗纹·提花)", "기모(加绒·磨毛)"
negi = {x["label"]: i for i, x in enumerate(vc["overview"]["neg"])}
posi = {x["label"]: i for i, x in enumerate(vc["overview"]["pos"])}
p2 = [
    dict(src="티몰", title="중국 티몰에서는 크롭·조직감 상품의 상품당 판매량이 많았고, 그래픽·Stretch 상품은 적었습니다",
         saw=f"티몰 시장 자료(丰潮)로 26S 판매 기간(3/1~8/31) 티몰 트레이닝 집업 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)의 상품명 키워드를 나눴습니다. 상품당 판매량은 크롭 키워드 상품이 전체 평균의 {tm[CR_]['per_vs_all']}%, 조직감(와플·골지·자카드) 키워드 상품이 {tm[WV]['per_vs_all']}%, 기모 키워드 상품이 {tm[GM]['per_vs_all']}%였습니다. 반면 그래픽 키워드 상품은 {tm[G]['per_vs_all']}%, Stretch 키워드 상품은 {tm[STR]['per_vs_all']}%였고, 기능 키워드 상품은 {tm[FN]['per_vs_all']}%로 평균과 같았습니다.",
         compare="MLB 중국에서 Big·Mega·등판(Back) 그래픽 모델의 판매율이 낮았던 결과는 티몰 그래픽 상품의 상품당 판매량이 평균보다 적었던 결과와 같습니다. 티몰 Stretch 키워드 상품의 상품당 판매량이 적었던 결과는 MLB 중국에서 Stretch X 모델 판매율이 낮았던 결과와 다릅니다. 티몰 조직감 상품이 많이 팔린 결과는 27S에 새로 들어온 Waffle·Rib·Jacquard 모델을 뒷받침하지만, MLB 26S 판매에는 이 조직 모델이 3개 미만이라 자사 근거는 없습니다.",
         use="28S 중국 배정 모델은 Small 로고를 기본으로 두고, 크롭 기장과 조직감 모델은 2027년 4월 27S 판매율을 본 뒤 늘릴지 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), R(f"market.tmall.kw.{CR_}.per_vs_all", "크롭 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{WV}.per_vs_all", "조직감 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{GM}.per_vs_all", "기모 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{G}.per_vs_all", "그래픽 키워드 상품당 판매량(전체 평균을 100으로 본 값)"),
             R(f"market.tmall.kw.{STR}.per_vs_all", "Stretch 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{FN}.per_vs_all", "기능 키워드 상품당 판매량(전체 평균을 100으로 본 값)")],
         imgs=[x for k in (CR_, WV) for x in (tm[k].get("top") or [])[:2]], verdict={"그래픽 크기·위치": "같음", "Stretch X × C/P": "다름", "조직": "같음", "기능": "같음", "크롭 기장": "같음"}),
    dict(src="무신사", title="무신사 랭킹에서 후드 집업과 트레이닝 재킷의 비중은 비슷했습니다",
         saw=f"무신사 트레이닝 집업 랭킹 상품 {mu['n']}개의 카테고리는 후드 집업 {f1(mu['category']['후드 집업'])}%, 트레이닝 재킷 {f1(mu['category']['트레이닝 재킷'])}%였습니다. 상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {mu['kw']['그래픽(그래픽·프린트·로고·레터링)']}개, 와플·립 조직이 들어간 상품은 {mu['kw']['조직(와플·립)']}개였고, 기능·스판 키워드 상품은 없었습니다.",
         compare=f"무신사 랭킹 상품 중 그래픽 키워드 상품은 일부여서, MLB에서 Big·Mega 그래픽 모델 판매율이 낮았던 결과와 같은 방향입니다. MLB가 한국에서 판매한 26S 모델은 {SV('FUNCTION_G','기능 없음','KOR','n')}개라 한국에서 두 해 모두 확인된 라벨값이 없고, 무신사 자료로 한국 판단을 대신하지는 않습니다.",
         use="28S 한국 모델은 27S 발주 구성대로 두고, Stand Neck 트랙 재킷 모델은 2027년 4월 27S 한국 판매율로 비중을 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.category.후드 집업", "후드 집업 비중(%)"), R("market.musinsa.category.트레이닝 재킷", "트레이닝 재킷 비중(%)"),
             R("market.musinsa.kw.그래픽(그래픽·프린트·로고·레터링)", "그래픽 키워드 상품 수"), R("market.musinsa.kw.조직(와플·립)", "와플·립 키워드 상품 수")],
         verdict={"그래픽 크기·위치": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 언급이 가장 많았고, 마감·품질 평점이 낮았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 보온·두께를 말한 후기는 {f1(rv['보온·두께']['mention_pct'])}%였습니다. 언급이 적은 보풀을 빼면 평점이 가장 낮은 주제는 마감·품질({rv['마감·품질']['avg_grade']:.2f}점)이었습니다. 낮은 평점 후기에는 원단이 얇고 마감이 거칠다는 내용이 있었습니다.",
         compare="무신사 후기에는 Stretch X·C/P나 French Terry를 직접 평가한 내용이 없습니다. MLB는 27S에 26S보다 가벼운 원단 모델을 늘렸으므로, 원단이 얇다는 불만은 MLB 27S 모델에도 해당할 수 있습니다.",
         use="28S 가벼운 원단 모델은 품평에서 원단 두께와 마감 상태를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), R(f"market.musinsa.reviews.{rvi['핏·사이즈']}.mention_pct", "핏·사이즈 언급 비중(%)"), R(f"market.musinsa.reviews.{rvi['보온·두께']}.mention_pct", "보온·두께 언급 비중(%)"),
             R(f"market.musinsa.reviews.{rvi['마감·품질']}.avg_grade", "마감·품질 평균 평점")],
         verdict={"조직": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 카탈로그에서 그래픽 상품 비중은 Feminine에서만 높았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 트레이닝 집업 상품 {n0(br['n'])}개 중 상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {f1(br['kw']['그래픽(그래픽·프린트·로고·레터링)']['pct'])}%였습니다. 라이프스타일별 그래픽 상품 비중은 Feminine {f1(br['by_lifestyle']['Feminine']['graphic_pct'])}%, Oldmoney {f1(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['graphic_pct'])}%, Wellness {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%, Sportive {f1(br['by_lifestyle']['Sportive street']['graphic_pct'])}%였습니다. 기능 키워드 상품은 {f1(br['kw']['기능(쿨·드라이·UV)']['pct'])}%, 크롭 키워드 상품은 {f1(br['kw']['크롭(크롭)']['pct'])}%였습니다.",
         compare="경쟁사 Wellness·Sportive 상품의 그래픽 비중이 낮은 결과는 MLB에서 Big·Mega 그래픽 모델 판매율이 낮았던 결과와 같은 방향입니다. 경쟁사 기능 상품 비중이 낮아, 27S에 기능 모델을 늘린 MLB 구성은 경쟁사 카탈로그와 다릅니다.",
         use="28S Wellness·Sportive 모델은 Small 로고를 기본으로 두고, 기능 모델 수는 27S 판매율을 확인하기 전까지 늘리지 않습니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.kw.그래픽(그래픽·프린트·로고·레터링).pct", "그래픽 키워드 상품 비중(%)"),
             R("market.brands.by_lifestyle.Feminine.graphic_pct", "Feminine 그래픽 비중(%)"), R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).graphic_pct", "Oldmoney 그래픽 비중(%)"),
             R("market.brands.by_lifestyle.Wellness.graphic_pct", "Wellness 그래픽 비중(%)"), R("market.brands.by_lifestyle.Sportive street.graphic_pct", "Sportive 그래픽 비중(%)"),
             R("market.brands.kw.기능(쿨·드라이·UV).pct", "기능 키워드 상품 비중(%)"), R("market.brands.kw.크롭(크롭).pct", "크롭 키워드 상품 비중(%)")],
         verdict={"그래픽 크기·위치": "같음", "기능": "다름"}),
    dict(src="인스타", title="인스타 착장 게시물은 여유 있는 핏의 후드 집업이 많았습니다",
         saw=f"인스타 26S 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Hood Zip-up은 {f1(ig['design']['dist']['Hood Zip-up'])}%, track jacket은 {f1(ig['design']['dist']['track jacket'])}%였습니다. 핏 라벨 게시물의 {f1(ig['fit']['dist']['여유(세미오버+)'])}%가 여유(세미오버 이상) 핏이었고, 기장 라벨 게시물의 {f1(ig['len']['dist']['크롭(허리선)'])}%가 크롭이었습니다.",
         compare="인스타 착장에 크롭 기장이 많았던 결과는 티몰 크롭 상품의 상품당 판매량이 많았던 결과와 같습니다. 무늬 라벨 게시물은 20건뿐이어서 그래픽 판단에는 쓰지 않습니다.",
         use="28S 크롭 모델은 27S 구성대로 두고 2027년 4월 판매율로 늘릴지 정합니다.",
         ev=[R("market.insta.season_posts", "인스타 26S 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.Hood Zip-up", "Hood Zip-up 비중(%)"),
             R("market.insta.design.dist.track jacket", "track jacket 비중(%)"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.len.dist.크롭(허리선)", "크롭 비중(%)")],
         verdict={"크롭 기장": "같음", "그래픽 크기·위치": "자료 적음"}),
    dict(src="RED", title="RED 착장 게시물도 Hood Zip-up과 여유 있는 핏이 많았습니다",
         saw=f"26S 판매 기간의 RED 트레이닝 집업 착장 게시물 {rd['posts']}건 중 Hood Zip-up은 {f1(rd['design']['dist']['Hood Zip-up'])}%, track jacket은 {f1(rd['design']['dist']['track jacket'])}%였습니다. 핏은 여유(세미오버 이상)가 {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 슬림이 {f1(rd['fit']['dist']['슬림'])}%였고, 소재는 jersey가 {f1(rd['mat']['dist']['jersey'])}%였습니다.",
         compare="RED 게시물은 30건뿐이라 신호로만 봅니다. 슬림 핏 게시물이 적었던 결과는 27S 중국 발주에 Wellness × Slim 모델이 많은 구성과 다르지만, 착장 게시물 수가 적어 판단에는 쓰지 않습니다.",
         use="28S 중국 Wellness × Slim 모델은 27S 구성대로 두고, 2027년 4월 판매율과 RED 최근 게시물을 함께 봅니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.design.dist.Hood Zip-up", "Hood Zip-up 비중(%)"), R("market.red.season.design.dist.track jacket", "track jacket 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.red.season.fit.dist.슬림", "슬림 비중(%)"), R("market.red.season.mat.dist.jersey", "jersey 비중(%)")],
         verdict={"크롭 기장": "자료 적음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 핏·사이즈가 가장 많았고, 라이프스타일 중 Street 평가가 가장 낮았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건에서 불만이 가장 많은 주제는 핏·사이즈(版型, {vc['overview']['neg'][negi['版型']]['n']}건), 기장(衣长, {vc['overview']['neg'][negi['衣长']]['n']}건), 보온(保暖, {vc['overview']['neg'][negi['保暖']]['n']}건)였습니다. 항목 점수는 기능(功能)이 {vc['dims']['功能']['m']}점으로 가장 낮았고, 라이프스타일 중 Street 평가는 전체보다 {abs(vc['overview']['worst_ls']['gap'])}점 낮았습니다. 칭찬은 원단·만듦새(面料与做工, {vc['overview']['pos'][posi['面料与做工']]['n']}건)가 가장 많았습니다.",
         compare="Street 평가가 가장 낮았던 결과는 MLB 중국에서 Street 모델이 많은 Big·Mega·등판(Back) 그래픽 조합의 판매율이 낮았던 결과와 같은 방향입니다. 기능 항목 점수가 가장 낮았으므로, 27S에 늘린 기능 모델은 매장 평가도 함께 봐야 합니다.",
         use="28S 중국 Street 모델은 제외 후보 판정을 따르고, 기능 모델은 2027년 4월 27S 판매율과 매장 평가로 다시 정합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R(f"market.voc_cn.overview.neg.{negi['版型']}.n", "핏·사이즈 불만 수"), R(f"market.voc_cn.overview.neg.{negi['衣长']}.n", "기장 불만 수"),
             R(f"market.voc_cn.overview.neg.{negi['保暖']}.n", "보온 불만 수"), R("market.voc_cn.dims.功能.m", "기능 항목 점수"), {"ref": "calc.market.voc_cn.overview.worst_ls.gap", "value": vc["overview"]["worst_ls"]["gap"], "label": "Street 평가 차이(점)", "abs": True},
             R(f"market.voc_cn.overview.pos.{posi['面料与做工']}.n", "원단·만듦새 칭찬 수")],
         verdict={"그래픽 크기·위치": "같음", "기능": "확인 필요"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="그래픽 크기·위치", claim="Big·Mega·등판(Back) 그래픽 모델은 판매율이 낮습니다", own="전체·중국 낮음(두 해)", action="중국에만 발주한 Big·Mega·등판 그래픽 27S 모델을 제외 후보로 둠"),
    dict(key="Stretch X × C/P", claim="중국에서는 Stretch X × C/P 모델의 판매율이 낮습니다", own="중국 낮음(두 해), 한국은 평균보다 높음", action="중국에만 발주한 이 조합 모델을 빼고, 한국 발주가 있는 모델은 27S대로 둠"),
    dict(key="조직", claim="French Terry 조직 모델은 판매율이 낮고, 27S에 새로 들어온 조직은 MLB 판매 근거가 없습니다", own="French Terry 중국 낮음(두 해), Double Knit 26S만 높음", action="새 조직 모델은 27S 발주대로 두고 2027년 4월 판매율로 판단"),
    dict(key="기능", claim="기능 사양이 판매율을 올린다는 MLB 판매 근거가 없습니다", own="26S 모델 대부분 기능 없음(판단 불가)", action="기능 모델 수는 27S 판매율 확인 전까지 늘리지 않음"),
    dict(key="크롭 기장", claim="크롭 기장 상품이 시장에서 많이 팔렸습니다", own="기장 컬럼은 분석 범위 밖", action="27S 크롭 모델을 27S대로 두고 판매율로 확대 여부를 정함"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")
    if cl["key"] == "크롭 기장":
        cl["grade"] = "신호(시장 자료만)"   # 자사 판정이 없는 주장은 '확실'로 올리지 않는다
    if cl["key"] == "기능":
        cl["grade"] = "확인 필요"

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개 중 발주가 있는 {CNT['judged']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하는 모델 {CNT['cut']}개는 제외 후보이고, 판매율이 높은 조합에만 해당하는 모델 {CNT['up']}개는 확대 후보입니다. 근거가 약한 모델 {CNT['hold']}개는 유지(판단 보류)입니다. 근거 없음 모델 {CNT['nob']}개는 26S에서 두 해 모두 확인된 라벨값·조합에 하나도 해당하지 않는 모델이고, 그중 {CNT['nob_new']}개는 26S에 3개 미만이던 조직이나 26S에 거의 없던 기능 사양을 썼습니다. 유지 모델과 근거 없음 모델은 27S 발주 그대로 둡니다. 한국과 중국 판정이 갈린 지역 재배정 모델과 사양 변경 모델은 없습니다.",
                ev=CE("n27", "judged", "cut", "up", "hold", "nob", "nob_new"))
p4_qty = dict(text=f"28S 한국 물량은 27S 한국 발주와 같은 {n0(mv['KOR']['total28'])}pcs이고, 28S 중국 물량은 27S 중국 발주 {n0(mv['CHN']['total27'])}pcs에서 {n0(mv['CHN']['total28'])}pcs로 {'줄어듭니다' if mv['CHN']['total28'] < mv['CHN']['total27'] else '늘어납니다'}. 중국 제외 후보 모델 {CNT['cut']}개의 27S 발주 {n0(mv['CHN']['cut_qty'])}pcs 중 {n0(mv['CHN']['moved'])}pcs는 확대 후보 모델로 옮기되 그 모델 27S 발주의 50%까지만 늘렸고, 그 한도를 넘는 {n0(mv['CHN']['reduce'])}pcs는 28S 중국 물량에서 뺐습니다.",
              ev=[R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)"),
                  R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.CHN.reduce", "중국 28S 발주에서 줄이는 물량(pcs)")] + CE("cut"))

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
    names = ", ".join(f"{m['name']}({m['code']})" for m in mm)
    if key:
        reg_, i, f = find_combo(key)
        pth = f"own.combos.{reg_}.{i}"
        why = f"{RN_[reg_] if reg_ != 'ALL' else 'TR 전체'} 26S {f['name']} 모델 {f['n']}개의 판매율이 26S {f1(f['st'])}%, 25S 마감 {f1(f['ly_st'])}%로 두 해 모두 {RN_[reg_] if reg_ != 'ALL' else 'TR 전체'} 평균보다 높았습니다."
        ev = [R(pth + ".n", f"{RN_[reg_]} · {f['name']} · 26S 모델 수"), R(pth + ".st", f"{RN_[reg_]} · {f['name']} · 26S 판매율"), R(pth + ".ly_st", f"{RN_[reg_]} · {f['name']} · 25S 마감 판매율")]
        if f["ex_top_st"] - A[reg_] < 3:   # 입고 1위 모델을 빼면 평균과 거의 같은 조합 → 신호로 밝힌다
            why += f" 다만 입고가 가장 많은 모델({f['top']})을 빼면 판매율이 {f1(f['ex_top_st'])}%로 {RN_[reg_] if reg_ != 'ALL' else 'TR 전체'} 평균 {f1(A[reg_])}%와 거의 같아, 늘리는 물량은 신호에 기댄 것입니다."
            ev += [R(pth + ".ex_top_st", f"{RN_[reg_]} · {f['name']} · 입고 1위 뺀 판매율"), R(f"own.avg.{reg_}", f"{RN_[reg_]} 26S 평균 판매율(%)")]
        title, ev26 = f["name"], f.get("models", [])
    else:
        why = "판매율이 높은 라벨값 하나에만 해당하고 판매율이 낮은 값이 없는 모델입니다."
        ev, title, ev26 = [], "높은 라벨값에만 해당하는 모델", []
    rec_groups.append(dict(title=title, region=(RN_[find_combo(key)[0]] if key else ""), why=dict(text=why, ev=ev),
                           qty=dict(text=f"27S 모델 {len(mm)}개의 물량을 {qty_txt} 늘립니다. 대상 모델은 {names}입니다.", ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {REC_N}개입니다. 판매율이 두 해 모두 높은 조합에만 해당하는 모델 {CNT['up']}개는 물량을 늘리고, 나머지 모델은 27S 발주대로 추천합니다. 늘리는 물량은 중국 {n0(add_reg['CHN'])}pcs이고, 한국은 늘리는 모델이 없습니다. 추천 모델 중 {CNT['nob']}개는 26S 판매 근거가 없는 새 사양 모델이라, 2027년 4월 27S 판매율을 보고 다시 판단합니다.",
                 ev=CE("judged", "up", "nob") + [{"ref": "calc.models27 (센 수)", "value": REC_N, "label": "28S 추천 모델 수"}] + [{"ref": "calc.plan.rows (합계)", "value": round(add_reg[r]), "label": f"{RN_[r]} 확대 후보에 더한 물량(pcs)"} for r in ("KOR", "CHN")])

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


color_blocks = [
    dict(tag="한국 컬러", text=f"한국 컬러 단위(스타일 × 컬러) 판매율은 black이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%, 25S {f1(CO['region']['KOR']['ly_avg'])}%)보다 높았습니다. white는 26S {f1(FV('KOR','white','st'))}%로 낮았지만 25S 상품 누적은 {f1(FV('KOR','white','ly_st'))}%로 높아 '엇갈림'입니다. 한국 black 컬러 단위는 {FV('KOR','black','n')}개라 신호로 봅니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), R("color.region.KOR.ly_avg", "한국 컬러 단위 25S 평균 판매율"),
             FR("KOR", "white", "st", "26S 판매율"), FR("KOR", "white", "ly_st", "25S 상품 누적 판매율"), FR("KOR", "black", "n", "26S 컬러 단위 수")]),
    dict(tag="중국 컬러", text=f"중국 컬러 단위 판매율은 white {f1(FV('CHN','white','st'))}%, black {f1(FV('CHN','black','st'))}%로 두 계열 모두 중국 평균(26S {f1(CO['region']['CHN']['avg'])}%)과 5%p 넘게 차이 나지 않았습니다. 다른 계열은 컬러 단위가 적어 판단하지 않았습니다.",
         ev=[FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율")]),
    dict(tag="27S 발주 컬러 비중", text=f"한국 27S 발주에서 black 비중은 {f1(MX('KOR','black')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%보다 낮고, white 비중은 {f1(MX('KOR','white')[1]['ord_pct'])}%로 판매 비중 {f1(MX('KOR','white')[1]['sale_pct'])}%보다 높습니다. 중국 27S 발주의 white 비중 {f1(MX('CHN','white')[1]['ord_pct'])}%와 black 비중 {f1(MX('CHN','black')[1]['ord_pct'])}%는 26S 중국 판매 비중({f1(MX('CHN','white')[1]['sale_pct'])}%, {f1(MX('CHN','black')[1]['sale_pct'])}%)과 비슷합니다.",
         ev=[MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "white", "sale_pct", "26S 판매 비중(%)"),
             MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "black", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "black", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="28S 컬러 물량", text=f"28S 컬러 물량은 모델마다 27S 컬러 발주에, 두 해 모두 확인된 컬러 계열의 판매율 배수(컬러 계열 판매율이 지역 평균의 몇 배인지)를 곱해 다시 나눴습니다. 그 결과 한국 black 비중은 27S {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로, 한국 white 비중은 {f1(FPV('KOR','white','pct27'))}%에서 {f1(FPV('KOR','white','pct28'))}%로 바뀝니다. 중국은 확인된 컬러 계열이 없어 컬러 비율은 27S 그대로이고, 확대 후보 모델의 물량만 늘어납니다.",
         ev=[FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "white", "pct27", "27S 비중(%)"), FPR("KOR", "white", "pct28", "28S 비중(%)")]),
]
top_color = dict(text=f"한국에서는 black 컬러 판매율(26S {f1(FV('KOR','black','st'))}%)이 두 해 모두 한국 평균보다 높았는데 27S 한국 발주의 black 비중({f1(MX('KOR','black')[1]['ord_pct'])}%)이 26S 판매 비중({f1(MX('KOR','black')[1]['sale_pct'])}%)보다 낮기 때문에, 28S 한국 추천 모델의 black 비중을 {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
_HL = re.compile(r"·(Heavy|Light)\)")
nm0 = lambda t: _HL.sub(")", str(t))
COLK = {"GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부", "GFX_SIZE": "그래픽 크기", "GFX_POS": "그래픽 위치", "FB_BAND": "원단 중량", "PRDT_WEIGHT": "제품 무게감",
        "WEAVE": "조직", "YARN_BAND": "원사 굵기", "RA": "텍스처(Ra)", "STRECH": "스트레치", "FINISHING_G": "후가공", "FUNCTION_G": "기능", "FABRIC_BLEND": "혼용",
        "NECK_TYPE": "넥 타입", "SHEER": "비침"}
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
KN = SR("FUNCTION_G", "기능 없음", "KOR", "n", "한국에서 판매한 26S 모델 수(모두 기능 없음)")
top_new = [
    dict(text=f"중국에서 Stretch X × C/P 모델의 판매율이 26S {f1(CV('CHN',SXCP,'st'))}%, 25S 마감 {f1(CV('CHN',SXCP,'ly_st'))}%로 두 해 모두 중국 평균보다 낮았기 때문에, 28S에는 이 조합에만 해당하고 중국에만 발주한 27S 모델 {CNT['cut']}개({cut_codes})를 제외 후보로 두고 27S 발주 모델 {CNT['judged']}개 중 {REC_N}개를 추천합니다. 제외 후보의 중국 발주 {n0(mv['CHN']['cut_qty'])}pcs 중 {n0(mv['CHN']['moved'])}pcs는 Front Small Logo × 300~339g 조합의 {UPN}({UPC})에 옮기고, {n0(mv['CHN']['reduce'])}pcs는 줄입니다.",
         ev=[CR("CHN", SXCP, "st", "26S 판매율"), CR("CHN", SXCP, "ly_st", "25S 마감 판매율")] + CE("cut", "judged") + [{"ref": "calc.models27 (센 수)", "value": REC_N, "label": "28S 추천 모델 수"},
             R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)"), R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.CHN.reduce", "중국 28S 발주에서 줄이는 물량(pcs)")]),
    dict(text=f"26S에서 300~339g × Enzyme·Bio 워싱 모델의 판매율이 두 해 모두 TR 전체 평균보다 높았는데(26S {f1(CV('ALL',EZ,'st'))}%) 27S에는 이 조합 모델이 없고, French Terry·Stretch X·C/P 원단은 중국에서 두 해 모두 낮았기 때문에, 28S 중국 배정 모델의 원단은 Stretch O·스판 혼방(Span)을 기본으로 두고 300~339g 모델에 Enzyme·Bio 워싱을 다시 쓰는 안을 검토합니다.",
         ev=[CR("ALL", EZ, "st", "26S 판매율")]),
    top_color,
    dict(text=f"한국에서 판매한 26S TR 모델이 {SV('FUNCTION_G','기능 없음','KOR','n')}개뿐이라 한국에서 두 해 모두 확인된 라벨값·조합이 하나도 없기 때문에, 28S 한국 물량은 27S 한국 발주와 같은 {n0(mv['KOR']['total28'])}pcs로 두고 사양 판단은 중국 결과와 2027년 4월 27S 한국 판매율로 합니다.",
         ev=[KN, R("plan.moves.KOR.total28", "한국 28S 제안(pcs)")]),
]

p5 = [
    dict(text=f"늘릴 모델 {UPN}({UPC})의 근거인 Front Small Logo × 300~339g 조합은 입고가 가장 많은 모델(3FTRB1561)을 빼면 판매율이 {f1(CV('ALL',FSL,'ex_top_st'))}%로 TR 전체 평균과 거의 같습니다. 이 모델은 조직(Jacquard)과 후가공(염색 가공)이 26S 근거 모델과 다르므로, 중국 발주를 {n0(mv['CHN']['moved'])}pcs 늘리는 안을 그대로 받을지 줄여서 받을지 정합니다.",
         ev=[CR("ALL", FSL, "ex_top_st", "입고 1위 뺀 판매율"), R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)")]),
    dict(text=f"중국 28S 발주를 {n0(mv['CHN']['reduce'])}pcs 줄이는 안을 받을지, 그 물량을 300~339g × Enzyme·Bio 워싱 시험 모델로 돌릴지 정합니다. 26S에서 이 조합 모델은 {CV('ALL',EZ,'n')}개였고 27S에는 없습니다.",
         ev=[R("plan.moves.CHN.reduce", "중국 줄이는 물량(pcs)"), CR("ALL", EZ, "n", "26S 모델 수")]),
    dict(text=f"한국 발주가 있는 Stretch X × C/P 27S 모델 {CNT['hold_kor_sxcp']}개는 화면 판정에서 한국 '낮음'으로 표시되지만, 이 판정은 TR 전체 조합에서 온 것입니다. 26S 같은 사양 모델의 한국 판매율은 {f1(SV('STRECH','X','KOR','st'))}%로 한국 평균보다 높았으므로, 한국 물량은 줄이지 않고 27S대로 둡니다.",
         ev=CE("hold_kor_sxcp") + [SR("STRECH", "X", "KOR", "st", "26S 판매율")]),
    dict(text="2027년 4월 27S 판매율로 확인할 것: Anti-Bacterial·UV-Protection·Cool Touch 기능 모델, Tricot·Waffle·Rib·Jacquard 등 새 조직 모델, 크롭 기장 Wellness × Slim 모델, Stand Neck 모델(26S만 높음).", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다. 25S 마감 확인 규칙은 라벨값 하나와 같습니다.",
         "조합 효과: 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율과 실제 판매율의 차이입니다. 두 값이 같은 모델에 겹쳐 있으면 차이를 두 번 더하게 되므로 크게 나옵니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합에만 해당하면 확대 후보입니다. 확인된 라벨값·조합에 하나도 해당하지 않으면 근거 없음입니다.",
         "28S 물량: 제외 후보 물량은 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양은 줄입니다.",
         f"표본: TR은 26S 모델 {O['n26']}개, 25S 모델 {O['n25']}개라 두 해 모두 확인된 결과도 모델 3~4개가 만든 신호입니다."]

# 자료 한계 — 단일 값 컬럼 개수는 pack(26S 스타일 라벨)에서 센다
import os
_pk = (Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs") / "TR_28S.json"
_cy = json.loads(_pk.read_text(encoding="utf-8"))["internal"]["styles"]["cy_all"] if _pk.exists() else []
_cnt = lambda k, v: sum(1 for s in _cy if str((s.get("labels") or {}).get(k)) == v)
gaps = [f"비침은 26S 모델 {len(_cy)}개 모두 TBA로 비어 있어 판단하지 않았습니다.",
        f"UPF는 26S 모델 {len(_cy)}개 중 {_cnt('UPF', 'X')}개가 X, 워싱 여부는 {_cnt('WASHED', 'X')}개가 X, 시즌 구분은 {_cnt('SLOT1_NM', 'Spring')}개가 Spring으로 값이 하나뿐이라 비교하지 않았습니다.",
        "원단 중량·원사 굵기·기능은 26S 모델 3개 이상인 값이 하나뿐이라 컬럼 안 순위를 만들 수 없었습니다.",
        f"한국에서 판매한 26S 모델이 {SV('FUNCTION_G','기능 없음','KOR','n')}개뿐이라 한국에서 두 해 모두 확인된 라벨값·조합은 없습니다. 27S 모델의 한국 판정은 TR 전체 조합에서 왔습니다.",
        f"27S 모델 {CNT['n27']}개 중 {CNT['nob']}개가 근거 없음입니다. 27S에 26S에는 3개 미만이던 조직(Tricot·Waffle·Rib·Seersucker·Pique·Jacquard)과 기능 사양이 많이 들어왔기 때문입니다.",
        "티몰 상품에는 라벨이 없어 상품명 키워드로 사양을 나눴습니다. 상품명에 키워드가 없는 상품은 그 사양이 없는 상품으로 셌습니다.",
        "RED 26S 시즌 게시물은 30건, 인스타 무늬 라벨 게시물은 20건이라 신호로만 썼습니다.",
        f"컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다. 중국 컬러 단위 평균 판매율(26S {f1(CO['region']['CHN']['avg'])}%)도 중국 스타일 단위 평균 판매율({f1(A['CHN'])}%)과 다릅니다."]

head_lines = [
    f"중국에서 Stretch X × C/P 모델의 판매율이 두 해 모두 낮았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개 중 {REC_N}개를 추천합니다.",
    f"· 뺄 모델 {CNT['cut']}개 — 중국에만 발주한 Stretch X × C/P 모델({cut_codes})이고, 그중 {CNT['cut_street']}개는 Street 모델입니다.",
    f"· 늘릴 모델 {CNT['up']}개 — Front Small Logo × 300~339g 조합(26S 판매율 {f1(CV('ALL',FSL,'st'))}%)에 해당하는 {UPN}({UPC})이며, 중국 발주를 {n0(mv['CHN']['moved'])}pcs 늘립니다. 입고 1위 모델을 빼면 판매율이 {f1(CV('ALL',FSL,'ex_top_st'))}%라 신호로 봅니다.",
    f"· 근거 없는 모델 {CNT['nob']}개 — 26S에서 확인된 사양에 해당하지 않는 27S 모델이라 27S 발주대로 두고 2027년 4월 판매율로 다시 봅니다.",
    f"· 컬러 — 한국 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
    f"· 28S 물량 — 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "cut", "up", "nob", "cut_street") + [{"ref": "calc.models27 (판정 모델 − 제외)", "value": REC_N, "label": "28S 추천 모델 수"}, CR("ALL", FSL, "st", "26S 판매율"), CR("ALL", FSL, "ex_top_st", "입고 1위 뺀 판매율"),
                                                                     R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)"), FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"),
                                                                     R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")])
out = dict(stem="TR_28S", title="TR 28S — 이너 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-20",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           cut_note=dict(text=f"27S 모델 {CNT['cut']}개는 발주한 지역에서 판매율이 낮은 조합에만 해당해 28S 추천에서 뺐습니다. {CNT['cut_chn']}개 모두 중국에만 발주한 모델입니다.", ev=CE('cut', 'cut_chn')))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / "TR_28S.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
