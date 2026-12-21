"""12/20 새 판 HD_28S 원고 — ne_write_TS.py 틀. 숫자는 review/new/HD_28S_calc.json · research/ne/gap_HD_28S.json 에서 바로 가져오고, 블록마다 근거 경로(ev)를 붙인다.
HD는 26S 모델 16개·27S 모델 9개라 두 해 모두 확인된 조합이 0개다. 근거는 단독 라벨값('확실')뿐이고, 모자란 곳은 2027년 27S 판매율로 확인할 것으로 적는다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_HD.py  →  analysis/new/HD_28S.json
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM = "HD_28S"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
_pk = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PACK = json.loads((_pk / f"{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
RN_ = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}


def _get(root, path):
    o = root
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def get(path):
    return _get(C, path)


def R(path, label):
    return {"ref": "calc." + path, "value": get(path), "label": label}


def GR(path, label):
    return {"ref": "gap." + path, "value": _get(G, path), "label": label}


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{O['singles'][col][val]['name']} · {RN_[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


def CNTE(value, label, ref="calc.models27 (센 수)"):
    return {"ref": ref, "value": value, "label": label}


def f1(x):
    return f"{x:.1f}"


def n0(x):
    return f"{round(x):,}"


A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "HD 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "HD 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]

# ── 27S 모델 센 수 ───────────────────────────────────────────────
cnt = {}
for m in M:
    cnt[m["verdict"]] = cnt.get(m["verdict"], 0) + 1
ms = lambda v: [m for m in M if m["verdict"] == v]
mv = PL["moves"]
ROWS = PL["rows"]
up_m = ms("확대 후보")
back27 = [m for m in M if m["labels"].get("GFX_POS") == "Back"]
func27 = [m for m in M if m["labels"].get("FUNCTION_G") != "기능 없음"]
anti27 = [m for m in M if m["labels"].get("FUNCTION_G") == "Anti-Bacterial"]
cool27 = [m for m in M if m["labels"].get("FUNCTION_G") == "Cool Touch + UV-Protection"]
nofunc27 = [m for m in M if m["labels"].get("FUNCTION_G") == "기능 없음"]
over27 = [m for m in M if "Over" in m["fit"]]
heavy_kor27 = [m for m in M if m["labels"].get("FB_BAND") == "≥340g" and m["ord_kor"]]
weak_chn27 = [m for m in M if m["ord_chn"] and m["labels"].get("GFX_POS") == "Front" and m["labels"].get("GRAPHIC") == "Small & Medium Logo"]
weak_chn_q = round(sum(m["ord_chn"] for m in weak_chn27))
up_q = {r: round(sum(ROWS[m["code"]][r] for m in up_m)) for r in ("KOR", "CHN")}
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": sum(1 for m in ms("제외 후보") if not m["ord_kor"]),
       "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0), "back": len(back27), "func": len(func27), "anti": len(anti27), "cool": len(cool27),
       "nofunc": len(nofunc27), "over": len(over27), "heavy_kor": len(heavy_kor27), "weak_chn": len(weak_chn27)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수",
      "nob": "근거 없음 모델 수", "judged": "판정한 27S 모델 수", "back": "27S 등판(Back) 그래픽 모델 수", "func": "27S 기능 있는 모델 수",
      "anti": "27S Anti-Bacterial 모델 수", "cool": "27S Cool Touch + UV-Protection 모델 수", "nofunc": "27S 기능 없음 모델 수",
      "over": "27S Over·Semi Over 핏 모델 수", "heavy_kor": "27S 한국 발주 ≥340g 모델 수", "weak_chn": "27S 중국 발주 Front × Small & Medium Logo 모델 수"}
CE = lambda *ks: [CNTE(CNT[k], CL[k]) for k in ks]
codes = lambda mm: "·".join(m["code"] for m in mm)
nm_code = lambda m: f"{m['name']}({m['code']})"
weak_q_ev = [R(f"plan.rows.{m['code']}.CHN", f"{m['code']} 중국 27S 발주(pcs)") for m in weak_chn27] + [CNTE(weak_chn_q, "중국 Front × Small & Medium Logo 모델 27S 발주 합계(pcs)", "calc.plan.rows (합계)")]
tot_ev = [R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]

# 26S 판매 모델 수(26S 모델은 모두 기능 없음 → 기능 없음 모델 수 = 지역 판매 모델 수)
n26_ev = [R("own.n26", "26S 모델 수"), SR("FUNCTION_G", "기능 없음", "KOR", "n", "한국 판매 26S 모델 수(모두 기능 없음)"), SR("FUNCTION_G", "기능 없음", "CHN", "n", "중국 판매 26S 모델 수(모두 기능 없음)")]
N26, N26K, N26C = O["n26"], SV("FUNCTION_G", "기능 없음", "KOR", "n"), SV("FUNCTION_G", "기능 없음", "CHN", "n")

_CYN = {x['part_cd']: x['prdt_nm'] for x in PACK['internal']['styles']['cy_all']}
B, FR_, SM, HV, RA, EZ, MB = "Back", "Front", "Small & Medium Logo", "≥340g", "Ra-Lv3", "Enzyme·Bio 워싱", "300~339g"
_TOPN = _CYN.get(O['singles']['GRAPHIC'][SM]['ALL']['top'], '')
back_ev = [SR("GFX_POS", B, "ALL", "n", "26S 모델 수"), SR("GFX_POS", B, "ALL", "st", "26S 판매율"), SR("GFX_POS", B, "ALL", "ly_st", "25S 마감 판매율")]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S HD 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"26S HD 모델은 {N26}개(한국 판매 {N26K}개, 중국 판매 {N26C}개)뿐이어서, 아래 결과는 모델 몇 개의 판매율로 크게 흔들릴 수 있습니다. 모든 라벨값은 판매율을 같은 지역의 이 평균과 비교했습니다.",
                ev=avg_ev + n26_ev)
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 칸 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. 25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="그래픽 위치", text=f"등판(Back) 그래픽 모델 {SV('GFX_POS',B,'ALL','n')}개의 HD 전체 판매율은 26S {f1(SV('GFX_POS',B,'ALL','st'))}%, 25S 마감 {f1(SV('GFX_POS',B,'ALL','ly_st'))}%로 두 해 모두 HD 전체 평균(26S {f1(A['ALL'])}%, 25S 마감 {f1(LA['ALL'])}%)보다 높았습니다. "
                               f"반대로 Front 그래픽 모델 {SV('GFX_POS',FR_,'ALL','n')}개의 전체 판매율은 26S {f1(SV('GFX_POS',FR_,'ALL','st'))}%, 25S 마감 {f1(SV('GFX_POS',FR_,'ALL','ly_st'))}%로 두 해 모두 낮았고, 중국 Front 그래픽 모델의 판매율도 26S {f1(SV('GFX_POS',FR_,'CHN','st'))}%, 25S 마감 {f1(SV('GFX_POS',FR_,'CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았습니다. "
                               f"중국 등판 그래픽 모델만 따로 보면 판매율이 {f1(SV('GFX_POS',B,'CHN','st'))}%로 중국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=back_ev + [R("own.avg.ALL", "HD 전체 26S 판매율(%)"), R("own.ly_avg.ALL", "HD 전체 25S 마감 판매율(%)"), SR("GFX_POS", FR_, "ALL", "n", "26S 모델 수"), SR("GFX_POS", FR_, "ALL", "st", "26S 판매율"),
                       SR("GFX_POS", FR_, "ALL", "ly_st", "25S 마감 판매율"), SR("GFX_POS", FR_, "CHN", "st", "26S 판매율"), SR("GFX_POS", FR_, "CHN", "ly_st", "25S 마감 판매율"), SR("GFX_POS", B, "CHN", "st", "26S 판매율")]),
    dict(tag="그래픽 크기·종류", text=f"{SM} 모델 {SV('GRAPHIC',SM,'ALL','n')}개의 HD 전체 판매율은 26S {f1(SV('GRAPHIC',SM,'ALL','st'))}%, 25S 마감 {f1(SV('GRAPHIC',SM,'ALL','ly_st'))}%로 두 해 모두 HD 전체 평균보다 낮았고, 중국 판매율도 26S {f1(SV('GRAPHIC',SM,'CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC',SM,'CHN','ly_st'))}%로 두 해 모두 중국 평균보다 낮았습니다. "
                                    f"그래픽 크기 Small 모델도 같은 모델 {SV('GFX_SIZE','Small','ALL','n')}개여서 판매율이 똑같습니다. 입고가 가장 많은 {_TOPN}({O['singles']['GRAPHIC'][SM]['ALL']['top']})를 빼면 {SM} 모델의 전체 판매율은 {f1(SV('GRAPHIC',SM,'ALL','ex_top_st'))}%로 더 낮아집니다.",
         ev=[SR("GRAPHIC", SM, "ALL", "n", "26S 모델 수"), SR("GRAPHIC", SM, "ALL", "st", "26S 판매율"), SR("GRAPHIC", SM, "ALL", "ly_st", "25S 마감 판매율"), SR("GRAPHIC", SM, "CHN", "st", "26S 판매율"),
             SR("GRAPHIC", SM, "CHN", "ly_st", "25S 마감 판매율"), SR("GFX_SIZE", "Small", "ALL", "n", "26S 모델 수"), SR("GRAPHIC", SM, "ALL", "ex_top_st", "입고 1위 뺀 26S 판매율")]),
    dict(tag="원단 중량·텍스처(한국)", text=f"한국에서는 원단 중량 {HV} 모델 {SV('FB_BAND',HV,'KOR','n')}개의 판매율이 26S {f1(SV('FB_BAND',HV,'KOR','st'))}%, 25S 마감 {f1(SV('FB_BAND',HV,'KOR','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(A['KOR'])}%, 25S 마감 {f1(LA['KOR'])}%)보다 낮았습니다. "
                                         f"같은 {HV} 모델의 중국 판매율은 {f1(SV('FB_BAND',HV,'CHN','st'))}%로 중국 평균과 5%p 넘게 차이 나지 않아, 이 결과는 한국에만 해당합니다. "
                                         f"텍스처(Ra) {RA} 모델 {SV('RA',RA,'KOR','n')}개의 한국 판매율은 26S {f1(SV('RA',RA,'KOR','st'))}%, 25S 마감 {f1(SV('RA',RA,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
                                         f"다만 {RA}는 26S 한국 판매 모델 {N26K}개 중 {SV('RA',RA,'KOR','n')}개가 가진 값이고 27S 모델 {CNT['n27']}개 중 {O['singles']['RA'][RA]['ny_n']}개도 {RA}여서, 28S 모델을 고르는 기준으로는 약합니다.",
         ev=[SR("FB_BAND", HV, "KOR", "n", "26S 모델 수"), SR("FB_BAND", HV, "KOR", "st", "26S 판매율"), SR("FB_BAND", HV, "KOR", "ly_st", "25S 마감 판매율"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"),
             R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), SR("FB_BAND", HV, "CHN", "st", "26S 판매율"), SR("RA", RA, "KOR", "n", "26S 모델 수"), SR("RA", RA, "KOR", "st", "26S 판매율"),
             SR("RA", RA, "KOR", "ly_st", "25S 마감 판매율"), n26_ev[1], R(f"own.singles.RA.{RA}.ny_n", f"{RA} · 27S 발주 모델 수")] + CE("n27")),
    dict(tag="엇갈림", text=f"한국 {EZ} 모델의 판매율은 26S {f1(SV('FINISHING_G',EZ,'KOR','st'))}%로 한국 평균보다 낮았지만, 25S 마감에는 {f1(SV('FINISHING_G',EZ,'KOR','ly_st'))}%로 한국 평균보다 높았습니다. "
                          f"한국 원단 중량 {MB} 모델도 26S {f1(SV('FB_BAND',MB,'KOR','st'))}%로 한국 평균보다 높았지만 25S 마감에는 {f1(SV('FB_BAND',MB,'KOR','ly_st'))}%로 낮았습니다. 두 사양은 두 해 결과가 반대여서 28S 판단에 쓰지 않고, 2027년 27S 한국 판매율을 본 뒤 다시 봅니다.",
         ev=[SR("FINISHING_G", EZ, "KOR", "st", "26S 판매율"), SR("FINISHING_G", EZ, "KOR", "ly_st", "25S 마감 판매율"), SR("FB_BAND", MB, "KOR", "st", "26S 판매율"), SR("FB_BAND", MB, "KOR", "ly_st", "25S 마감 판매율")]),
]

CELL = "Street × Mega Over"
_cl = O["cells"][CELL]
_ci = next(i for i, x in enumerate(_cl["spec"]) if x["region"] == "ALL" and x["val"] == FR_)
combos = [
    dict(tag="조합 없음", text=f"컬럼 2·3개를 묶은 조합 중 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 넘은 조합은 전체·한국·중국 모두 {len(O['combos']['ALL']) + len(O['combos']['KOR']) + len(O['combos']['CHN'])}개였습니다. "
                             f"26S 모델이 {N26}개뿐이어서 조합으로 나누면 묶음마다 모델이 몇 개 남지 않기 때문입니다. 라이프스타일 × 핏 칸 안에서는 {CELL} 모델 {_cl['n']}개 중 Front 그래픽 모델 {_cl['spec'][_ci]['n']}개의 전체 판매율이 {f1(_cl['spec'][_ci]['st'])}%로 칸 평균 {f1(_cl['st']['ALL'])}%보다 낮았지만, 모델 수가 적어 신호로만 봅니다.",
         ev=[CNTE(len(O["combos"]["ALL"]) + len(O["combos"]["KOR"]) + len(O["combos"]["CHN"]), "두 해 확인 조합 수(전체+한국+중국)", "calc.own.combos (센 수)"), R("own.n26", "26S 모델 수"),
             R(f"own.cells.{CELL}.n", f"{CELL} · 26S 모델 수"), R(f"own.cells.{CELL}.spec.{_ci}.n", f"{CELL} · Front · 모델 수"), R(f"own.cells.{CELL}.spec.{_ci}.st", f"{CELL} · Front · 전체 판매율"),
             R(f"own.cells.{CELL}.st.ALL", f"{CELL} · 칸 전체 판매율")]),
]
effects = []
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
pos = {x["label"]: x for x in vc["overview"]["pos"]}
GF, GM, CR_, SL = "그래픽(印花·图案·字母)", "기모(加绒·磨毛)", "크롭(短款·露脐)", "Slim(修身)"
BG = "그래픽(그래픽·프린트·로고·레터링)"
_dz = dict(neg["设计辨识度"]["ev"])
_cs = dict(neg["配色"]["ev"])
p2 = [
    dict(src="티몰", title="중국 티몰은 그래픽 후드티의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 후드티 신상 판매량 상위 상품 중 MLB를 뺀 {MK['tmall']['n']}개의 상품명 키워드를 나눴습니다. 그래픽 키워드 상품은 상품 수의 {f1(tm[GF]['n_pct'])}%였지만 판매량의 {f1(tm[GF]['qty_pct'])}%를 차지했고, 상품당 판매량은 전체 평균의 {tm[GF]['per_vs_all']}%였습니다. "
             f"기모 키워드 상품은 상품 수의 {f1(tm[GM]['n_pct'])}%, 상품당 판매량은 전체 평균의 {tm[GM]['per_vs_all']}%였습니다. 크롭 키워드 상품 {tm[CR_]['n']}개의 상품당 판매량은 전체 평균의 {tm[CR_]['per_vs_all']}%였지만 상품 수가 적습니다.",
         compare="MLB 중국 판매에서는 Front 그래픽·Small & Medium Logo 모델의 판매율이 두 해 모두 낮았습니다. 티몰에서 그래픽 상품이 평균보다 많이 팔린 결과는, 로고를 작게 넣은 모델보다 그래픽이 눈에 띄는 모델이 잘 팔린다는 점에서 MLB 중국 결과와 같은 방향입니다. 티몰 후드티 상품명에는 Stretch·Heavy·기능 키워드가 하나도 없어 원단 사양은 비교하지 않았습니다.",
         use="28S 중국 배정 물량은 등판(Back) Big·Mega 그래픽 모델에 먼저 둡니다. 크롭 후드티는 티몰 상품 수가 적어 시험 후보로만 적어 둡니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), R(f"market.tmall.kw.{GF}.n_pct", "그래픽 키워드 상품 비중(%)"), R(f"market.tmall.kw.{GF}.qty_pct", "그래픽 키워드 판매량 비중(%)"),
             R(f"market.tmall.kw.{GF}.per_vs_all", "그래픽 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{GM}.n_pct", "기모 키워드 상품 비중(%)"),
             R(f"market.tmall.kw.{GM}.per_vs_all", "기모 키워드 상품당 판매량(전체 평균을 100으로 본 값)"), R(f"market.tmall.kw.{CR_}.n", "크롭 키워드 상품 수"), R(f"market.tmall.kw.{CR_}.per_vs_all", "크롭 키워드 상품당 판매량(전체 평균을 100으로 본 값)")],
         imgs=[x for k in (GF, CR_) for x in tm[k]["top"][:2]], verdict={"그래픽": "같음", "원단 중량": "자료 없음", "기능": "자료 없음"}),
    dict(src="무신사", title="무신사 랭킹 자료로는 그래픽 위치와 크기를 나눌 수 없었습니다",
         saw=f"무신사 후드 티셔츠 랭킹 상품 {mu['n']}개를 봤습니다. 디자인 라벨은 hoodie {f1(mu['design']['hoodie']['pct'])}%, 미분류 {f1(mu['design']['미분류']['pct'])}%여서 디자인 종류는 비교하지 않았습니다. "
             f"상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {mu['n']}개 중 {mu['kw'][BG]}개였고, 랭킹 점수 가운데값은 hoodie {mu['design']['hoodie']['pts_med']:.0f}점, 미분류 {mu['design']['미분류']['pts_med']:.0f}점이었습니다.",
         compare="상품명 키워드만으로는 그래픽이 등판에 있는지, 로고가 작은지 알 수 없습니다. 그래서 MLB 등판 그래픽·Small & Medium Logo 결과와 비교하지 않았습니다.",
         use="무신사 랭킹 자료는 28S 판단에 쓰지 않고, 그래픽 위치 라벨이 생기면 다시 비교합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.hoodie.pct", "hoodie 비중(%)"), R("market.musinsa.design.미분류.pct", "미분류 비중(%)"),
             R(f"market.musinsa.kw.{BG}", "그래픽 키워드 상품 수"), R("market.musinsa.design.hoodie.pts_med", "hoodie 랭킹 점수 가운데값"), R("market.musinsa.design.미분류.pts_med", "미분류 랭킹 점수 가운데값")],
         verdict={"그래픽": "자료 적음"}),
    dict(src="무신사 후기", title="무신사 후기에서 평점이 가장 낮은 주제는 세탁·변형과 마감·품질이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상 {f1(rv['색상']['mention_pct'])}%, 두께·계절감 {f1(rv['두께·계절감']['mention_pct'])}% 순이었습니다. "
             f"평점이 가장 낮은 주제는 세탁·변형({rv['세탁·변형']['avg_grade']:.2f}점)과 마감·품질({rv['마감·품질']['avg_grade']:.2f}점)이었고, 낮은 평점 후기에는 건조기 수축과 보풀 이야기가 있었습니다.",
         compare=f"두께·계절감 후기의 평균 평점은 {rv['두께·계절감']['avg_grade']:.2f}점으로 낮지 않았고, 낮은 평점 후기에는 원단이 얇다는 말이 있었습니다. 그래서 MLB 한국 ≥340g 모델 판매율이 낮았던 결과를 이 후기로 설명할 수는 없습니다.",
         use="28S 후드티 품평 기준에 건조기 수축과 보풀 시험 결과를 넣습니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), {"ref": "calc.market.musinsa.reviews", "value": rv["핏·사이즈"]["mention_pct"], "label": "핏·사이즈 언급 비중(%)"},
             {"ref": "calc.market.musinsa.reviews", "value": rv["색상"]["mention_pct"], "label": "색상 언급 비중(%)"}, {"ref": "calc.market.musinsa.reviews", "value": rv["두께·계절감"]["mention_pct"], "label": "두께·계절감 언급 비중(%)"},
             {"ref": "calc.market.musinsa.reviews", "value": rv["세탁·변형"]["avg_grade"], "label": "세탁·변형 평균 평점"}, {"ref": "calc.market.musinsa.reviews", "value": rv["마감·품질"]["avg_grade"], "label": "마감·품질 평균 평점"}],
         verdict={"원단 중량": "확인 필요"}),
    dict(src="경쟁사", title="경쟁사 후드티의 그래픽 상품은 Sportive street에 가장 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 후드티 상품 {n0(br['n'])}개 중 상품명에 그래픽·프린트·로고·레터링이 들어간 상품은 {f1(br['kw'][BG]['pct'])}%였습니다. 라이프스타일별 그래픽 상품 비중은 Sportive street {f1(br['by_lifestyle']['Sportive street']['graphic_pct'])}%, Feminine {f1(br['by_lifestyle']['Feminine']['graphic_pct'])}%, Wellness {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%였습니다. "
             f"상품명에 헤비가 들어간 상품은 {f1(br['kw']['Heavy(헤비)']['pct'])}%, 기모·브러쉬가 들어간 상품은 {f1(br['kw']['기모(기모·브러쉬)']['pct'])}%였습니다.",
         compare="MLB에서 판매율이 높았던 26S 등판 그래픽 모델은 모두 Street 모델이고, 경쟁사도 Sportive street 상품의 그래픽 비중이 가장 높아 같은 방향입니다. 경쟁사 상품명에 헤비를 내세운 상품이 적은 결과는 MLB 한국 ≥340g 모델 판매율이 낮았던 결과와 같은 방향이지만, 상품명 키워드여서 근거는 약합니다.",
         use="28S Street 모델은 등판 그래픽을 유지하고, Wellness 모델은 그래픽을 늘리지 않습니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R(f"market.brands.kw.{BG}.pct", "그래픽 키워드 상품 비중(%)"),
             R("market.brands.by_lifestyle.Sportive street.graphic_pct", "Sportive street 그래픽 비중(%)"), R("market.brands.by_lifestyle.Feminine.graphic_pct", "Feminine 그래픽 비중(%)"),
             R("market.brands.by_lifestyle.Wellness.graphic_pct", "Wellness 그래픽 비중(%)"), R("market.brands.kw.Heavy(헤비).pct", "헤비 키워드 상품 비중(%)"), R("market.brands.kw.기모(기모·브러쉬).pct", "기모 키워드 상품 비중(%)")],
         verdict={"그래픽": "같음", "원단 중량": "같음"}),
    dict(src="인스타", title="인스타 후드티 착장은 여유 핏이 대부분이었습니다",
         saw=f"인스타 26S 시즌 후드티 게시물 {ig['season_posts']}건({ig['accounts']}개 계정)을 봤습니다. 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건 중 여유(세미오버+)가 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 슬림이 {f1(ig['fit']['dist']['슬림'])}%였습니다. "
             f"무늬 라벨이 붙은 게시물은 {ig['pattern']['labeled_posts']}건뿐이었고, 그중 무지가 {f1(ig['pattern']['dist']['plain_pattern'])}%였습니다.",
         compare=f"MLB 27S 후드티 모델 {CNT['n27']}개 중 {CNT['over']}개가 Over·Semi Over 핏이어서, 인스타 착장에서 여유 핏이 많은 결과와 같습니다. 무늬 라벨 게시물이 {ig['pattern']['labeled_posts']}건뿐이어서 그래픽 판단에는 쓰지 않습니다.",
         use="28S 핏 구성은 27S처럼 여유 핏 위주로 둡니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "계정 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유(세미오버+) 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 비중(%)"), R("market.insta.pattern.labeled_posts", "무늬 라벨 게시물 수"),
             R("market.insta.pattern.dist.plain_pattern", "무지 비중(%)")],
         verdict={"그래픽": "자료 적음"}),
    dict(src="RED", title=f"RED 후드티 착장 게시물은 26S 판매 기간에 {rd['posts']}건뿐이었습니다",
         saw=f"26S 판매 기간의 RED 후드티 착장 게시물은 {rd['posts']}건({rd['authors']}명)뿐이었습니다. 핏 라벨은 여유(세미오버+) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 슬림 {f1(rd['fit']['dist']['슬림'])}%였고, 소재 라벨은 jersey가 {f1(rd['mat']['dist']['jersey'])}%였습니다.",
         compare="게시물이 너무 적어 자사 판정과 비교하지 않습니다.",
         use="RED 자료는 28S 판단에 쓰지 않고, 2027년 시즌 게시물이 쌓이면 다시 봅니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.authors", "작성자 수"), R("market.red.season.fit.dist.여유(세미오버+)", "여유(세미오버+) 비중(%)"),
             R("market.red.season.fit.dist.슬림", "슬림 비중(%)"), R("market.red.season.mat.dist.jersey", "jersey 비중(%)")],
         verdict={"그래픽": "자료 적음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 핏, 디자인 새로움, 컬러 구성 순이었습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(스타일 {vc['n_styles']}개, 매장 {vc['n_shops']}곳)에서 불만이 가장 많은 주제는 핏({neg['版型']['n']}건), 디자인 새로움({neg['设计辨识度']['n']}건), 컬러 구성({neg['配色']['n']}건), 기장({neg['衣长']['n']}건) 순이었습니다. "
             f"디자인 불만 중 '예년·경쟁사와 비슷함'은 {_dz['款式缺新意（与往年/竞品相似）']}건, '그림·로고가 마음에 들지 않음(너무 작음·화려함·평범함)'은 {_dz['图案/LOGO 不讨喜（太小/太花/普通）']}건이었습니다. 칭찬은 부드러운 촉감({pos['面料与做工']['ev'][0][1]}건)이 가장 많았습니다.",
         compare=f"그림·로고 불만과 디자인 새로움 불만은 MLB 중국 Front 그래픽·Small & Medium Logo 모델 판매율이 낮았던 결과와 같은 방향입니다. 컬러 불만 중 '색 선택이 적음'은 {_cs['颜色选择少']}건으로, PART 5의 중국 grey 발주 비중 확인과 이어집니다.",
         use="28S 중국 배정 모델은 27S와 다른 등판 그래픽을 넣고, 중국 컬러 수를 줄이지 않습니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), R("market.voc_cn.n_shops", "조사 매장 수"),
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["版型"]["n"], "label": "핏 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["设计辨识度"]["n"], "label": "디자인 새로움 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": neg["配色"]["n"], "label": "컬러 구성 불만 수"}, {"ref": "calc.market.voc_cn.overview.neg", "value": neg["衣长"]["n"], "label": "기장 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": _dz["款式缺新意（与往年/竞品相似）"], "label": "예년·경쟁사와 비슷함 불만 수"},
             {"ref": "calc.market.voc_cn.overview.neg", "value": _dz["图案/LOGO 不讨喜（太小/太花/普通）"], "label": "그림·로고 불만 수"},
             {"ref": "calc.market.voc_cn.overview.pos", "value": pos["面料与做工"]["ev"][0][1], "label": "부드러운 촉감 칭찬 수"}],
         verdict={"그래픽": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="그래픽", claim="등판(Back) 그래픽 모델은 판매율이 높고, Front 그래픽·Small & Medium Logo 모델은 낮다", own="전체 Back 높음, 전체·중국 Front·Small & Medium Logo 낮음(두 해)",
         action="중국 Front × Small & Medium Logo 모델 물량을 등판 그래픽 모델로 옮길지 결정함"),
    dict(key="원단 중량", claim="한국은 원단 중량 ≥340g 모델의 판매율이 낮다", own="한국 ≥340g 낮음(두 해), 중국은 평균과 비슷", action="28S 한국 배정 모델에 ≥340g 원단을 늘리지 않음"),
    dict(key="텍스처", claim="한국은 텍스처(Ra) Ra-Lv3 모델의 판매율이 높다", own="한국 Ra-Lv3 높음(두 해), 다만 대부분 모델이 가진 값", action="27S 모델 대부분이 이미 Ra-Lv3여서 그대로 둠"),
    dict(key="기능", claim="26S에는 기능 모델이 없어 기능 효과를 판단할 수 없다", own="26S 모델 모두 기능 없음", action="2027년 27S Anti-Bacterial 모델 판매율을 보고 결정함"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개 중 발주가 있는 {CNT['judged']}개를 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 두 해 모두 확인된 조합이 없어 제외 후보는 {CNT['cut']}개, 지역 재배정 모델은 {CNT['shift']}개입니다. "
                     f"등판(Back) 그래픽처럼 판매율이 높은 라벨값에만 해당하는 모델 {CNT['up']}개는 확대 후보, 높은 값과 낮은 값에 함께 해당하거나 근거가 약한 모델 {CNT['hold']}개는 유지(판단 보류)입니다. 27S 발주가 없는 모델은 {CNT['none']}개입니다.",
                ev=CE("n27", "judged", "cut", "shift", "up", "hold", "none"))
p4_qty = dict(text=f"제외 후보가 없어 확대 후보로 옮길 물량이 없으므로, 시장 추가 시험 물량을 뺀 한국 28S 기본 물량은 27S 발주와 같은 {n0(mv['KOR']['total28'])}pcs, 중국 28S 기본 물량도 27S 발주와 같은 {n0(mv['CHN']['total28'])}pcs로 둡니다. "
                   f"중국 확대 후보 모델이 {mv['CHN']['to_n']}개 있지만, 옮겨 올 제외 후보 물량이 {n0(mv['CHN']['cut_qty'])}pcs여서 늘어나는 양은 없습니다.",
              ev=[R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"),
                  R("plan.moves.CHN.to_n", "중국 확대 후보 모델 수"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)")])

# ── 28S 추천 상품 ────────────────────────────────────────────────
CY = PACK["internal"]["styles"]["cy_all"]
back26 = [s["part_cd"] for s in CY if (s.get("labels") or {}).get("GFX_POS") == B]
REC_N = CNT["judged"] - CNT["cut"]
add_reg = {r: sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m) for r in ("KOR", "CHN")}
q27 = {r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in up_m)) for r in ("KOR", "CHN")}
qev = [CNTE(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
      [CNTE(up_q[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [CNTE(len(up_m), "이 묶음의 27S 모델 수")]
rec_groups = [dict(
    title="Back × Big·Mega 그래픽", region="전체",
    why=dict(text=f"26S 등판(Back) 그래픽 모델 {SV('GFX_POS',B,'ALL','n')}개의 HD 전체 판매율은 26S {f1(SV('GFX_POS',B,'ALL','st'))}%, 25S 마감 {f1(SV('GFX_POS',B,'ALL','ly_st'))}%로 두 해 모두 HD 전체 평균보다 높았습니다. 조합 기준을 넘은 결과가 아니라 라벨값 하나의 결과여서 신호로 봅니다.", ev=back_ev),
    qty=dict(text=f"27S 모델 {len(up_m)}개의 물량은 중국 {n0(up_q['CHN'])}pcs, 한국 {n0(up_q['KOR'])}pcs로 27S 발주와 같습니다. 제외 후보가 없어 옮겨 올 물량이 없기 때문이며, 늘릴 양은 PART 5에서 정합니다.", ev=qev),
    codes=[m["code"] for m in up_m], ev26=back26)]
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 그중 등판(Back) 그래픽 모델 {CNT['up']}개는 판매율이 높은 라벨값에만 해당해 늘릴 후보로 표시했지만, 제외 후보가 없어 옮겨 올 물량이 없으므로 이 모델들의 28S 물량은 27S 발주와 같습니다. 나머지 {CNT['hold']}개도 27S 발주대로 추천합니다.",
                 ev=CE("judged", "up", "hold") + [CNTE(REC_N, "28S 추천 모델 수")])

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


def MV(r, fam, field):
    return MX(r, fam)[1][field]


FP = CO["fam_plan"]


def FPi(r, fam):
    return next(i for i, x in enumerate(FP[r]) if x["family"] == fam)


def FPR(r, fam, field, label):
    return R(f"color.fam_plan.{r}.{FPi(r, fam)}.{field}", f"{RN_[r]} · {fam} · {label}")


def FPV(r, fam, field):
    return FP[r][FPi(r, fam)][field]


conf_chn = [f for f, x in CO["region"]["CHN"]["fam"].items() if x["verdict"] == "확실"]
LSC = CO["lifestyle"]
st_kor_g = next(x for x in LSC["Street"]["KOR"]["lo"] if x["family"] == "grey")
color_blocks = [
    dict(tag="한국 컬러", text=f"한국 컬러 단위(스타일 × 컬러) 판매율은 black이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%, 25S {f1(CO['region']['KOR']['ly_avg'])}%)보다 높았습니다. "
                             f"grey 판매율은 26S {f1(FV('KOR','grey','st'))}%로 한국 평균보다 낮았지만 25S 상품 누적은 {f1(FV('KOR','grey','ly_st'))}%로 한국 평균보다 높아 두 해 결과가 엇갈렸습니다. white 판매율은 26S {f1(FV('KOR','white','st'))}%로 한국 평균과 5%p 넘게 차이 나지 않았습니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), R("color.region.KOR.ly_avg", "한국 컬러 단위 25S 평균 판매율"),
             FR("KOR", "grey", "st", "26S 판매율"), FR("KOR", "grey", "ly_st", "25S 상품 누적 판매율"), FR("KOR", "white", "st", "26S 판매율")]),
    dict(tag="중국 컬러", text=f"중국에서 판매율이 두 해 모두 중국 평균과 다르다고 확인된 컬러 계열은 {len(conf_chn)}개입니다. 중국 컬러 단위 판매율은 white {f1(FV('CHN','white','st'))}%, black {f1(FV('CHN','black','st'))}%, grey {f1(FV('CHN','grey','st'))}%로 모두 중국 평균(26S {f1(CO['region']['CHN']['avg'])}%)과 5%p 넘게 차이 나지 않았습니다.",
         ev=[CNTE(len(conf_chn), "중국 '확실' 컬러 계열 수", "calc.color.region.CHN.fam (센 수)"), FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "black", "st", "26S 판매율"), FR("CHN", "grey", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율")]),
    dict(tag="27S 발주 컬러 비중", text=f"한국 27S 발주에서 white 비중은 {f1(MV('KOR','white','ord_pct'))}%로 26S 한국 판매 비중 {f1(MV('KOR','white','sale_pct'))}%보다 높고, grey 비중은 {f1(MV('KOR','grey','ord_pct'))}%로 26S 한국 판매 비중 {f1(MV('KOR','grey','sale_pct'))}%보다 낮습니다. "
                                      f"중국 27S 발주에서 black 비중은 {f1(MV('CHN','black','ord_pct'))}%로 26S 중국 판매 비중 {f1(MV('CHN','black','sale_pct'))}%보다 높고, grey 비중은 {f1(MV('CHN','grey','ord_pct'))}%로 26S 중국 판매 비중 {f1(MV('CHN','grey','sale_pct'))}%보다 크게 낮습니다.",
         ev=[MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "white", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"),
             MR("CHN", "black", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "grey", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "grey", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="라이프스타일 안 컬러", text=f"한국 Street 모델 안에서는 grey 컬러 단위 {st_kor_g['n']}개의 판매율이 {f1(st_kor_g['st'])}%로 한국 Street 컬러 단위 평균({f1(LSC['Street']['KOR']['avg'])}%)보다 낮았습니다. Sportive·Wellness 모델 안에서는 판매율이 라이프스타일 평균과 8%p 이상 다른 컬러 계열이 없었습니다.",
         ev=[{"ref": "calc.color.lifestyle.Street.KOR.lo", "value": st_kor_g["n"], "label": "한국 Street · grey 컬러 단위 수"}, {"ref": "calc.color.lifestyle.Street.KOR.lo", "value": st_kor_g["st"], "label": "한국 Street · grey 판매율"},
             R("color.lifestyle.Street.KOR.avg", "한국 Street 평균")]),
    dict(tag="28S 컬러 물량", text=f"MLB는 28S 컬러 물량을 모델마다 다시 나눴습니다. 27S 컬러 발주량에, 두 해 모두 판매율 차이가 확인된 컬러 계열만 '계열 판매율 ÷ 지역 평균'을 곱하고 나머지 계열은 그대로 두었습니다. 그 결과 한국 black 비중은 27S {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 늘고, 그만큼 한국 white 비중은 {f1(FPV('KOR','white','pct27'))}%에서 {f1(FPV('KOR','white','pct28'))}%로 줄어듭니다. "
                                  f"중국은 판매율 차이가 확인된 컬러 계열이 없어, black {f1(FPV('CHN','black','pct28'))}%, white {f1(FPV('CHN','white','pct28'))}%처럼 27S 발주 비중을 그대로 둡니다.",
         ev=[FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "white", "pct27", "27S 비중(%)"), FPR("KOR", "white", "pct28", "28S 비중(%)"),
             FPR("CHN", "black", "pct28", "28S 비중(%)"), FPR("CHN", "white", "pct28", "28S 비중(%)")]),
]
top_color = dict(text=f"한국에서는 black 컬러 판매율(26S {f1(FV('KOR','black','st'))}%)이 두 해 모두 한국 평균보다 높았기 때문에, 28S 한국 추천 모델의 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
_HL = re.compile(r"·(Heavy|Light)\)")
nm0 = lambda t: _HL.sub(")", str(t))
COLK = {"GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부", "GFX_SIZE": "그래픽 크기", "GFX_POS": "그래픽 위치", "FB_BAND": "원단 중량", "PRDT_WEIGHT": "제품 무게감",
        "WEAVE": "조직", "YARN_BAND": "원사 굵기", "RA": "텍스처(Ra)", "STRECH": "스트레치", "FINISHING_G": "후가공", "FUNCTION_G": "기능", "FABRIC_BLEND": "혼용", "NECK_TYPE": "넥 타입"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: ("Stretch " + nm0(t)) if col == "STRECH" else (f"{COLK.get(col, col)} 없음" if nm0(t) == "없음" else nm0(t)))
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
            same = (f" 25S 마감에서도 {nm(v1)} 모델의 {RN_[r]} 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" 25S 마감에서는 {nm(l1[0])} 모델의 {RN_[r]} 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · 25S 마감 판매율"})
        dom = ""
        domf = lambda x: x.get("top_pct", 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
        if domf(a1):
            nx = next(((v, x) for v, x in vs[1:] if not domf(x)), None)
            dom = f" 다만 {nm(v1)} 모델 입고의 {f1(a1['top_pct'])}%를 입고가 가장 많은 모델 한 개가 차지하고, 이 모델을 빼면 {nm(v1)} 모델의 {RN_[r]} 판매율은 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
            if nx and nx[0] != v9:
                dom += f" 그래서 {RN_[r]} 판매율이 가장 높은 값은 {nm(nx[0])} 모델 {nx[1]['n']}개의 {f1(nx[1]['st'])}%로 봅니다."
                ev += [{"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.st", "value": nx[1]["st"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.n", "value": nx[1]["n"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 모델 수"}]
        close = f" 두 값의 판매율 차이가 5%p보다 작아, 이 컬럼에서는 판매율 차이로 보지 않습니다." if abs(a1["st"] - a9["st"]) < 5 else ""
        regs.append(f"{RN_[r]}에서는 {nm(v1)} 모델 {a1['n']}개의 26S 판매율이 {f1(a1['st'])}%로 가장 높았고, {nm(v9)} 모델 {a9['n']}개의 판매율이 {f1(a9['st'])}%로 가장 낮았습니다.{close}{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 ──────────────────────────────────────────────────
top = [
    dict(text=f"26S 등판(Back) 그래픽 모델의 HD 전체 판매율이 {f1(SV('GFX_POS',B,'ALL','st'))}%로 26S와 25S 마감 모두 평균보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 등판 그래픽 모델 {CNT['up']}개({codes(up_m)})를 늘릴 후보로 둡니다. "
              f"다만 두 해 모두 확인된 조합과 제외 후보가 없어, 시장 추가 시험 물량을 뺀 28S 기본 물량은 27S 발주와 같은 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs입니다.",
         ev=[SR("GFX_POS", B, "ALL", "st", "26S 판매율")] + CE("judged", "up") + tot_ev),
    dict(text=f"한국에서는 원단 중량 ≥340g 모델의 판매율이 26S {f1(SV('FB_BAND',HV,'KOR','st'))}%로 두 해 모두 한국 평균보다 낮았기 때문에, 28S 한국 배정 모델에는 ≥340g 원단을 늘리지 않습니다. 27S 한국 발주 ≥340g 모델 {CNT['heavy_kor']}개({codes(heavy_kor27)})는 2027년 27S 한국 판매율을 본 뒤 다시 정합니다.",
         ev=[SR("FB_BAND", HV, "KOR", "st", "26S 판매율")] + CE("heavy_kor")),
    top_color,
    dict(text=f"중국에서는 Front 그래픽 모델(26S {f1(SV('GFX_POS',FR_,'CHN','st'))}%)과 Small & Medium Logo 모델(26S {f1(SV('GRAPHIC',SM,'CHN','st'))}%)의 판매율이 두 해 모두 중국 평균보다 낮았기 때문에, 27S 중국 발주 중 이 사양을 함께 가진 모델 {CNT['weak_chn']}개의 {n0(weak_chn_q)}pcs를 등판 그래픽 모델로 옮길지 PART 5에서 정합니다.",
         ev=[SR("GFX_POS", FR_, "CHN", "st", "26S 판매율"), SR("GRAPHIC", SM, "CHN", "st", "26S 판매율")] + CE("weak_chn") + weak_q_ev),
]

# ── PART 5 결정 ─────────────────────────────────────────────────
cadd = G["color_adds"][0]
ladd = G["adds"][0]
lgap = G["ls_gaps"][0]
wslim = G["dna_sum"]["evidence_26s"]["Wellness Slim"]
wel27 = [m for m in M if m["lifestyle"] == "Wellness"]
p5 = [
    dict(text=f"중국 Front 그래픽·Small & Medium Logo 모델의 판매율이 두 해 모두 중국 평균보다 낮았기 때문에, 27S 중국 발주 중 " + "와 ".join(f"{nm_code(m)} {n0(m['ord_chn'])}pcs" for m in weak_chn27) +
              f", 합계 {n0(weak_chn_q)}pcs를 등판 그래픽 모델 {CNT['up']}개(27S 중국 발주 {n0(up_q['CHN'])}pcs)로 옮길지 정합니다. 두 모델은 조합 기준을 넘은 결과가 없어 제외 후보로 판정되지 않았습니다.",
         ev=weak_q_ev + CE("up") + [CNTE(up_q["CHN"], "중국 등판 그래픽 확대 후보 27S 발주 합계(pcs)", "calc.plan.rows (합계)")]),
    dict(text=f"27S 모델 {CNT['n27']}개 중 {CNT['func']}개에 기능(Anti-Bacterial {CNT['anti']}개, Cool Touch + UV-Protection {CNT['cool']}개)이 들어갔지만, 26S 모델 {N26}개는 모두 기능 없음이어서 기능 모델의 판매율을 비교할 자료가 없습니다. "
              f"2027년 4월 27S 판매율에서 기능 모델과 기능 없음 모델({codes(nofunc27)})을 비교한 뒤 28S 기능 비중을 정합니다.",
         ev=CE("n27", "func", "anti", "cool") + [R("own.n26", "26S 모델 수")]),
    dict(text=f"중국 grey 컬러의 26S 판매 비중은 {f1(MV('CHN','grey','sale_pct'))}%였고 판매율({f1(FV('CHN','grey','st'))}%)도 중국 평균({f1(CO['region']['CHN']['avg'])}%)과 비슷했는데, 27S 중국 발주의 grey 비중은 {f1(MV('CHN','grey','ord_pct'))}%입니다. "
              f"시장 자료의 grey 비중도 경쟁사 {f1(cadd['mkt']['경쟁사'])}%, 인스타 {f1(cadd['mkt']['인스타'])}%, RED {f1(cadd['mkt']['RED'])}%로 MLB 28S 기본 구성의 grey 비중 {f1(cadd['mlb28'])}%보다 높기 때문에, 28S 중국 배정 모델에 grey를 다시 넣을지 정합니다.",
         ev=[MR("CHN", "grey", "sale_pct", "26S 판매 비중(%)"), FR("CHN", "grey", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), MR("CHN", "grey", "ord_pct", "27S 발주 비중(%)"),
             GR("color_adds.0.mkt.경쟁사", "경쟁사 grey 비중(%)"), GR("color_adds.0.mkt.인스타", "인스타 grey 비중(%)"), GR("color_adds.0.mkt.RED", "RED grey 비중(%)"), GR("color_adds.0.mlb28", "MLB 28S 기본 grey 비중(%)")]),
    dict(text=f"경쟁사 {lgap['comp_lifestyle']} 후드티 상품 {lgap['comp_products']}개의 {f1(lgap['mkt'])}%가 여유(세미오버+) 핏인데, MLB 28S {lgap['mlb_lifestyle']} 모델은 " + "·".join(nm_code(m) for m in wel27) + f" {len(wel27)}개뿐입니다. "
              f"그래서 시장 빈칸 계산은 {ladd['lifestyle']} × {ladd['fit']} 기본 기장 모델 {ladd['n']}개를 시험 후보로 냈습니다. 다만 26S {lgap['mlb_lifestyle']} Slim 모델 {wslim['n']}개의 판매율은 {f1(wslim['st'])}%로 HD 전체 평균({f1(A['ALL'])}%)보다 낮았으므로, 시험 모델을 더할지는 핏을 바꾼 효과를 따로 확인할 수 있을 때 정합니다.",
         ev=[GR("ls_gaps.0.comp_products", "경쟁사 Wellness 후드티 상품 수"), GR("ls_gaps.0.mkt", "경쟁사 Wellness 여유(세미오버+) 비중(%)"), CNTE(len(wel27), "27S Wellness 모델 수"),
             GR("adds.0.n", "시장 빈칸 시험 후보 모델 수"), GR("dna_sum.evidence_26s.Wellness Slim.n", "26S Wellness Slim 모델 수"), GR("dna_sum.evidence_26s.Wellness Slim.st", "26S Wellness Slim 판매율"), R("own.avg.ALL", "HD 전체 26S 판매율(%)")]),
    dict(text=f"2027년 4월 27S 판매율로 확인할 것: 등판 그래픽 모델({codes(back27)})이 26S처럼 HD 평균보다 높은지, 한국 ≥340g 모델({codes(heavy_kor27)})이 26S처럼 한국 평균보다 낮은지, 기능 모델의 판매율. "
              f"26S 결과는 모델 {N26}개에서 나온 신호여서, 27S 판매율이 같은 쪽으로 나와야 28S 물량을 옮깁니다.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다. 25S 마감 확인 규칙은 라벨값 하나와 같습니다.",
         "조합 효과: 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율과 실제 판매율의 차이입니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 판매율이 높은 조합이나 라벨값에만 해당하면 확대 후보입니다. 라벨값 하나만으로는 제외 후보가 되지 않습니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 제외 후보가 없으면 확대 후보 물량도 27S 발주와 같습니다."]

# 자료 한계(화면 숫자는 pack·calc·gap에서 센 값)
_cy = [s.get("labels") or {} for s in CY]
_ny = [s.get("labels") or {} for s in PACK["internal"]["styles"]["ny_all"]]
_one = lambda col: sorted({l.get(col) for l in _cy})
_neck_hood = sum(1 for l in _cy if l.get("NECK_TYPE") == "Hood")
_collab = max(CY, key=lambda s: float(s.get("st") or 0))
_m571 = next(m for m in M if m["code"] == "3AHDS0571")
gaps = [f"UPF·WASHED·SLOT1_NM·FUNCTION은 26S 모델 {len(_cy)}개가 모두 한 값(UPF {_one('UPF')[0]}, WASHED {_one('WASHED')[0]}, SLOT1_NM {_one('SLOT1_NM')[0]}, FUNCTION {_one('FUNCTION')[0]})이어서 판단하지 않았습니다. NECK_TYPE도 {len(_cy)}개 중 {_neck_hood}개가 Hood입니다.",
        f"26S HD 모델은 {N26}개(한국 판매 {N26K}개, 중국 판매 {N26C}개), 27S 모델은 {CNT['n27']}개뿐이어서 두 해 모두 확인된 조합이 전체·한국·중국 모두 {sum(len(v) for v in O['combos'].values())}개입니다. 이 페이지의 근거는 라벨값 하나씩의 결과이고, 모두 신호로 읽어야 합니다.",
        f"FUNCTION은 26S 모델이 모두 기능 없음인데 27S 모델은 {CNT['n27']}개 중 {CNT['func']}개가 기능 모델(Anti-Bacterial {CNT['anti']}개)이어서, 27S 기능 모델은 26S 판매율로 판정할 수 없습니다.",
        f"확대 후보 {CNT['up']}개는 화면에 '늘림'으로 표시되지만, 제외 후보 물량이 {n0(mv['KOR']['cut_qty'] + mv['CHN']['cut_qty'])}pcs여서 이 모델들의 28S 물량은 27S 발주와 같습니다.",
        f"{_m571['name']}({_m571['code']})의 중국 '높음' 판정은 HD 전체의 등판(Back) 그래픽 결과에서 나왔습니다. 중국 등판 그래픽 모델만 보면 판매율 {f1(SV('GFX_POS',B,'CHN','st'))}%로 중국 평균 {f1(A['CHN'])}%와 5%p 넘게 차이 나지 않습니다.",
        f"Ra-Lv3는 26S 한국 판매 모델 {N26K}개 중 {SV('RA',RA,'KOR','n')}개, 27S 모델 {CNT['n27']}개 중 {O['singles']['RA'][RA]['ny_n']}개가 가진 값이라 모델을 가르는 힘이 약합니다.",
        f"Small & Medium Logo 26S 모델에는 {_collab['prdt_nm']}({_collab['part_cd']}, 판매율 {f1(float(_collab['st']))}%)가 들어 있습니다. 이 콜라보 모델의 판매율이 다른 Small & Medium Logo 모델보다 크게 높아, 이 값의 평균 판매율을 끌어올립니다. 그래서 Small & Medium Logo 모델의 실제 판매력은 화면 숫자보다 낮게 봐야 합니다.",
        "티몰 상품에는 라벨이 없어 상품명 키워드로 사양을 나눴습니다. 상품명에 키워드가 없는 상품은 그 사양이 없는 상품으로 셌습니다. 시장 자료의 디자인 축은 모두 hoodie여서 비교하지 않았습니다.",
        f"컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다. 중국 컬러 단위 25S 평균({f1(CO['region']['CHN']['ly_avg'])}%)이 26S 평균({f1(CO['region']['CHN']['avg'])}%)보다 높으므로, 두 숫자를 바로 비교하지 않습니다.",
        f"{G['lead_note']}."]

# ── 헤드라인 ─────────────────────────────────────────────────────
head_lines = [
    f"26S 등판(Back) 그래픽 모델의 판매율은 26S와 25S 마감 모두 HD 평균보다 높았지만 두 해 모두 확인된 조합이 없기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 27S 물량대로 추천합니다.",
    f"· 늘릴 후보 {CNT['up']}개 — 등판 그래픽 모델({codes(up_m)})이며, 26S 등판 그래픽 모델의 HD 전체 판매율은 {f1(SV('GFX_POS',B,'ALL','st'))}%입니다. 옮겨 올 물량이 없어 이 3개 모델의 28S 물량은 27S 발주와 같습니다.",
    f"· 옮길지 정할 물량 — 중국 Small & Medium Logo 모델 판매율이 {f1(SV('GRAPHIC',SM,'CHN','st'))}%로 중국 평균 {f1(A['CHN'])}%보다 낮아, 이 사양의 27S 중국 발주 {n0(weak_chn_q)}pcs를 등판 그래픽 모델로 옮길지 정합니다.",
    f"· 원단 — 한국 ≥340g 모델 판매율이 {f1(SV('FB_BAND',HV,'KOR','st'))}%로 한국 평균 {f1(A['KOR'])}%보다 낮아, 28S 한국 배정 모델에 ≥340g 원단을 늘리지 않습니다.",
    f"· 컬러 — 한국 black 비중을 27S 발주 {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 올립니다.",
    f"· 28S 기본 물량(시장 추가 시험 물량 제외) — 한국 {n0(mv['KOR']['total28'])}pcs, 중국 {n0(mv['CHN']['total28'])}pcs이고, 27S 기능 모델 {CNT['func']}개는 2027년 27S 판매율을 본 뒤 다시 정합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "up", "func") + [SR("GFX_POS", B, "ALL", "st", "26S 판매율"), SR("GRAPHIC", SM, "CHN", "st", "26S 판매율"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
                                                 SR("FB_BAND", HV, "KOR", "st", "26S 판매율"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")]
                + weak_q_ev + tot_ev)
cut_note = dict(text=f"27S 모델 중 제외 후보는 {CNT['cut']}개입니다. 두 해 모두 확인된 조합이 없어, 판매율이 낮은 라벨값에 해당하는 모델도 28S 추천에서 빼지 않았습니다.", ev=CE("cut"))

out = dict(stem=STEM, title="HD 28S — 이너 라벨로 본 26S 판매와 28S 구성", as_of="2026-12-20",
           top=top, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT, cut_note=cut_note)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
