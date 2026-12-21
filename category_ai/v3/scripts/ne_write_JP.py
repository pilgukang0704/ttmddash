"""12/21 새 판 JP_28S(점퍼) 원고 — ne_write_SK.py(출력 형식·시장 블록) · ne_write_SP.py(제외 후보 · 한국 옮김 · 중국 줄임)와 같은 출력 형식.
숫자는 review/new/JP_28S_calc.json · 팩(packs/JP_28S.json) · research/ne/gap_JP_28S.json · research/ne/tmall_JP_26S_products.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]' · 물량은 계산식(plan.moves·plan.rows·gap trial) 숫자만.

JP 사정
  - 모델 수: 26S 19개 · 25S 17개 · 27S 26개(모두 발주 있음). 26S JP 판매율 65.2%(한국 41.0 · 중국 70.1), 25S 마감 60.5%(45.6 · 66.7).
    한국 26S 판매 수량은 25S 같은 주보다 32.1% 적고, 중국은 36.8% 많다. 한국과 중국의 판매율 차이가 29.1%p로 크다.
  - 라벨 판정 칸 8개(원사 굵기 · 소재 구성 · 제품 무게감 · 그래픽 세부 · 여밈(DETAIL1) · 광택 · 넥 · 종류(TYPE)). 종류 칸이 점퍼 디자인(Baseball = 바시티, Bomber, Coach, Work, Harrington).
  - 확실한 결과: 전체·한국 Heavy × Collar 낮음(조합), 종류 Baseball 한국 높음 · Bomber 한국 낮음, 넥 Collar 전체 낮음, 소재 Artificial Leather(100% Polyurethane) 전체 낮음.
    Heavy × Collar의 한국 조합 효과는 +12.2%p(예상보다 높음) → 한국은 조합이 아니라 Heavy·Collar 각각이 낮은 결과로 읽는다. 25S 마감 차이(전체 −5.8, 한국 −3.3%p)는 작다.
  - 27S 판정: 제외 후보 3(모두 Heavy × Collar: 신세틱 레더 봄버 · 저지 카라 바시티 · 여성 신세틱 스웨이드) · 확대 후보 6(모두 한국 Baseball 단독) · 유지(판단 보류) 16 · 근거 없음 1.
    한국 제외 물량 600pcs는 한국 확대 후보 6개로 모두 옮기고, 중국 제외 물량 2,779pcs는 중국 확대 후보가 없어 줄인다(plan.moves 그대로).
  - 27S 구성 변화가 크다: Oldmoney 모델 26S 5개 → 27S 19개, 여성 2개 → 6개, 26S에 없던 Semi Over 8개 · Comfortable 2개, 26S Mega Over 8개 → 27S 0개.
    26S Oldmoney 판매율(68.6%)은 모노그램 저지 JQD 2개가 끌어올린 값이고 나머지 Oldmoney 3개는 낮았다 → 27S 나일론 Oldmoney 모델에는 26S 근거가 약하다.
  - 핏 라벨이 26S Mega Over → 27S Over·Semi Over로 바뀌어, 팩 scale 칸(라이프스타일 × 핏)의 '필요 물량 대비 27S 발주'가 칸마다 왜곡된다(Sportive × Over 3.62배).
    라이프스타일 단위로 핏을 합쳐 다시 계산해 문장에 쓴다(Sportive · Oldmoney · Street).
  - 시장: 무신사 랭킹은 varsity jacket이 가장 많지만(12.7%), 경쟁사·인스타·RED는 Zip-front·Blouson·Shirt Jacket과 면 우븐·레더가 많다. 네이버 '바시티자켓' −47.0%, '봄버자켓' +11.3%.
    시장 차이(gap)는 12/21 ne_market_gap JP 대응(디자인 = 종류 칸, 조직 = 상품명·혼용률, 기장에 Mid, 핏에 Mega Over)으로 다시 계산했다.
    시장 추가 5묶음 8개(Wellness 1 · Oldmoney 3 · Sportive 2 · Street 여성 1 · Street 공용 1), 모두 면 우븐(Plain Woven) Zip-front·Blouson Jacket.
    8개는 28S 기본 23개의 35%로 많은 편이지만 규칙(차이 × 라이프스타일 모델 수 ÷ 100, 1~3개)대로이고, Wellness·Street 여성은 28S 모델이 0개라 1개씩이다.
    Sportive 참고 모델(3AJPV0161)은 사양이 하나도 맞지 않아(match 0) 시험 물량 상한이 넉넉하다 → 문장으로 밝힌다.
  - 비어 있거나 이상한 자료: 칸 안 사양(cells) 결과 없음 · 중국 매장 VOC 없음 · 27S 신세틱 레더 모델의 조직 칸 = KNIT, 소재 구성 '60%Polyurethane 40% Polyester'
    (26S '100% Polyurethane'과 이름이 달라 소재 판정이 27S 모델에 적용되지 않음) · 원사 굵기 단위 혼재(100d·70D·40S·32s/2·Artificial Leather) ·
    25S 기장 16개 TBA · 시장 넥 라벨 없음 · 티몰 상위 상품의 대부분이 가을 신상(秋), 트렌치·패딩(风衣·羽绒·棉服)은 점퍼가 아니라 자료 단계에서 뺌.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_JP.py  →  analysis/new/JP_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "JP_28S", "JP"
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
disp = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())   # 시장 라벨 화면 표기(plain_woven → Plain Woven)

# ── 팩 축(라이프스타일·핏·기장·성별·종류) ─────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


LS = lambda v, f: AXV("lifestyle", v, f)
LSE = lambda v, f, l: AX("lifestyle", v, f, l)
FT = lambda v, f: AXV("FIT_INFO1", v, f)
FTE = lambda v, f, l: AX("FIT_INFO1", v, f, l)
LN = lambda v, f: AXV("LENGTH_NM", v, f)
LNE = lambda v, f, l: AX("LENGTH_NM", v, f, l)
GD = lambda v, f: AXV("gender", v, f)
GDE = lambda v, f, l: AX("gender", v, f, l)


# ── 팩 스타일 표 합산(상품명 묶음: Oldmoney 모노그램) ───────────────
def agg(rows, flt):
    s = dict(n=0, stor=0.0, sale=0.0)
    for x in rows:
        if flt(x):
            s["n"] += 1
            s["stor"] += x.get("stor") or 0
            s["sale"] += x.get("sale") or 0
    return dict(n=s["n"], st=round(s["sale"] * 100 / s["stor"], 1) if s["stor"] else None)


AGG = {}


def A_(key, desc, flt):
    AGG[key] = (desc, agg(CYL, flt), f"pack.internal.styles.cy_all (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


nmx = lambda x: x.get("prdt_nm") or ""
om_mono = A_("om_mono", "26S Oldmoney 모노그램 저지 JQD 모델", lambda x: lab(x, "lifestyle") == "Oldmoney" and "모노그램" in nmx(x))
om_rest = A_("om_rest", "26S Oldmoney 모노그램 아닌 모델", lambda x: lab(x, "lifestyle") == "Oldmoney" and "모노그램" not in nmx(x))
lea26 = A_("lea26", "26S 페이크 레더 모델", lambda x: "레더" in nmx(x))

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "JP 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "JP 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
mv_ev = [R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)"), R("plan.moves.KOR.moved", "한국 확대 후보로 옮긴 물량(pcs)"), R("plan.moves.KOR.to_n", "한국 확대 후보 모델 수"),
         R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)"), R("plan.moves.CHN.reduce", "중국 줄인 물량(pcs)"), R("plan.moves.CHN.to_n", "중국 확대 후보 모델 수")]
q = lambda ms_, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms_))
QE = lambda ms_, r, label: E(q(ms_, r), label, "calc.models27 (27S 발주 합계)")
ROWS = PL["rows"]
q28 = lambda ms_, r: round(sum(ROWS[m["code"]][r] for m in ms_))

# 주요 라벨값
HC, BB, BM = "Heavy × Collar", "Baseball", "Bomber"
AL, PU, CO_ = "Artificial Leather", "100% Polyurethane", "Collar"
NS_, HB = "100% Nylon × Snap", "Heavy × Bomber"
WM = "WOMEN'S"
typ = lambda m: m["labels"].get("TYPE")
bb27 = [m for m in M if typ(m) == BB]
bm27 = [m for m in M if typ(m) == BM]
lea27 = [m for m in M if "레더" in m["name"]]
lea28 = [m for m in lea27 if m["verdict"] != "제외 후보"]
col27 = [m for m in M if m["labels"].get("NECK_TYPE") == CO_]
hold_bb = [m for m in hold_m if typ(m) == BB]
hold_bm = [m for m in hold_m if typ(m) == BM]
hold_ot = [m for m in hold_m if typ(m) not in (BB, BM)]
up_all_bb = all(typ(m) == BB for m in up_m)
assert up_all_bb, [m["code"] for m in up_m]
assert all(m["code"] in CV("ALL", HC, "ny_codes") for m in cut_m)
assert all(not m["ord_kor"] for m in hold_bb), [m["code"] for m in hold_bb]
ny_ls = Counter(m["lifestyle"] for m in M)
ny_fit = Counter(m["fit"] for m in M)
ny_gd = Counter(lab(NY[m["code"]], "gender") for m in M)
mono27 = [m for m in M if "모노그램" in m["name"]]
om27 = [m for m in M if m["lifestyle"] == "Oldmoney"]
BIG = max(M, key=lambda m: m["ord_kor"] + m["ord_chn"])

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "bb27": len(bb27), "bm27": len(bm27), "lea27": len(lea27), "lea28": len(lea28), "col27": len(col27),
       "hold_bb": len(hold_bb), "hold_bm": len(hold_bm), "hold_ot": len(hold_ot), "om27": ny_ls.get("Oldmoney", 0), "om26": LS("Oldmoney", "cy_n"),
       "wm27": ny_gd.get("WOMEN'S", 0), "so27": ny_fit.get("Semi Over", 0), "cf27": ny_fit.get("Comfortable", 0), "mo27": ny_fit.get("Mega Over", 0),
       "mono27": len(mono27), "cut_chn": sum(1 for m in cut_m if not m["ord_kor"]), "cut_kor": sum(1 for m in cut_m if m["ord_kor"]),
       "kor_models": sum(1 for m in M if m["ord_kor"] > 0), "chn_models": sum(1 for m in M if m["ord_chn"] > 0)}
CNT["hold_bm_om"] = sum(1 for m in hold_bm if m["lifestyle"] == "Oldmoney")
CNT["hold_bm_chn"] = sum(1 for m in hold_bm if not m["ord_kor"])
CL_X = {"hold_bm_om": "유지(판단 보류) Bomber 중 Oldmoney 모델 수", "hold_bm_chn": "유지(판단 보류) Bomber 중 중국에만 발주한 모델 수"}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "bb27": "27S Baseball 모델 수", "bm27": "27S Bomber 모델 수", "lea27": "27S 신세틱 레더 모델 수", "lea28": "28S 추천에 남는 신세틱 레더 모델 수", "col27": "27S Collar 넥 모델 수",
      "hold_bb": "유지(판단 보류) 중 Baseball 모델 수", "hold_bm": "유지(판단 보류) 중 Bomber 모델 수", "hold_ot": "유지(판단 보류) 중 Coach·Work 모델 수",
      "om27": "27S Oldmoney 모델 수", "om26": "26S Oldmoney 모델 수", "wm27": "27S 여성 모델 수", "so27": "27S Semi Over 핏 모델 수", "cf27": "27S Comfortable 핏 모델 수",
      "mo27": "27S Mega Over 핏 모델 수", "mono27": "27S 모노그램 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "cut_kor": "제외 후보 중 한국 발주가 있는 모델 수",
      "kor_models": "27S 한국 발주 모델 수", "chn_models": "27S 중국 발주 모델 수", "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수"}
CL.update(CL_X)
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
SUM = PK["internal"]["summary"]
SUMK, SUMC = SUM["KOR"]["cy"], SUM["CHN"]["cy"]
k_ratio = round(mv["KOR"]["total27"] / SUMK["stor"], 2)
c_ratio = round(mv["CHN"]["total27"] / SUMC["stor"], 2)
KC_GAP = round(A["CHN"] - A["KOR"], 1)
bb_k27, bm_k27 = q(bb27, "KOR"), q(bm27, "KOR")
bb_k28, bm_k28 = q28([m for m in bb27 if m["verdict"] != "제외 후보"], "KOR"), q28([m for m in bm27 if m["verdict"] != "제외 후보"], "KOR")
om_c27 = q(om27, "CHN")
om_c_pct = round(om_c27 * 100 / mv["CHN"]["total27"], 1)
SUMEV = [E(SUM["KOR"]["sale_yoy_same_week_pct"], "한국 26S 판매 수량의 25S 같은 주 대비 증감(%)", "pack.internal.summary.KOR.sale_yoy_same_week_pct"),
         E(SUM["CHN"]["sale_yoy_same_week_pct"], "중국 26S 판매 수량의 25S 같은 주 대비 증감(%)", "pack.internal.summary.CHN.sale_yoy_same_week_pct")]

# 라이프스타일 × 핏 칸(팩 scale) — 26S Mega Over가 27S Over·Semi Over로 바뀌어 라이프스타일 단위로 다시 합친다
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
CL_ = lambda ls, ft, field: CELLS[ci(ls, ft)][field]


def ls_sum(ls):
    rows = [(i, x) for i, x in enumerate(CELLS) if x["lifestyle"] == ls]
    o = sum(x.get("ord_kc") or 0 for _, x in rows)
    d = sum(x.get("demand_kc") or 0 for _, x in rows)
    return dict(ord=round(o), dem=round(d), ratio=round(o / d, 2) if d else None, fits=[x["fit"] for _, x in rows])


LSS = {ls: ls_sum(ls) for ls in ("Sportive", "Oldmoney", "Street")}
LSSE = lambda ls, k, label: E(LSS[ls][k], f"{ls}(핏 합계) · {label}", f"pack.internal.scale.category.cells.rows (라이프스타일 {ls} 칸 합계)")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
COLK = {"DENIER_YARN": "원사 굵기", "FIBER_CONTENT": "소재 구성", "PRDT_WEIGHT": "제품 무게감", "GRAPHIC_DETAIL": "그래픽 세부", "DETAIL1": "여밈",
        "GU": "광택", "NECK_TYPE": "넥", "TYPE": "종류"}
p1_intro = dict(text=f"26S 점퍼(JP) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"26S 판매 수량은 25S 같은 주보다 한국이 {f1(-SUM['KOR']['sale_yoy_same_week_pct'])}% 적고 중국이 {f1(SUM['CHN']['sale_yoy_same_week_pct'])}% 많아, 한국 판매율은 중국보다 {f1(KC_GAP)}%p 낮았습니다. "
                     f"JP 모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개입니다. 라벨 판정에 쓴 칸은 원사 굵기, 소재 구성, 제품 무게감, 그래픽 세부, 여밈, 광택, 넥, 종류 {len(O['cols'])}개이고, "
                     f"라이프스타일·핏·기장·성별은 자료 묶음의 축 표에서 따로 읽었습니다.",
                ev=avg_ev + [SUMEV[0] | {"abs": True}, SUMEV[1]] + [E(KC_GAP, "중국 − 한국 26S 판매율(%p)", "계산: own.avg.CHN − own.avg.KOR"),
                                     R("own.n26", "26S JP 모델 수"), R("own.n25", "25S JP 모델 수"), R("own.n27", "27S JP 발주 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 칸 2·3개 조합을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "종류 칸의 Baseball은 소매와 몸판 색이 다르고 립 넥·밑단이 달린 바시티(야구) 점퍼, Bomber는 립 밑단의 항공 점퍼이고, 넥 Collar는 셔츠처럼 접힌 칼라입니다. 제품 무게감 Heavy는 두꺼운 원단(저지·레더·울)입니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="종류 · 한국 두 해",
         text=f"종류 {BB}(바시티) 모델의 한국 판매율은 26S {f1(SV('TYPE',BB,'KOR','st'))}%(모델 {SV('TYPE',BB,'KOR','n')}개), 25S 마감 {f1(SV('TYPE',BB,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았고, "
              f"{BM} 모델의 한국 판매율은 26S {f1(SV('TYPE',BM,'KOR','st'))}%(모델 {SV('TYPE',BM,'KOR','n')}개), 25S 마감 {f1(SV('TYPE',BM,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 낮았습니다. "
              f"중국에서는 {BB} 판매율이 26S {f1(SV('TYPE',BB,'CHN','st'))}%로 중국 평균과 비슷했고, {BM} 판매율은 26S {f1(SV('TYPE',BM,'CHN','st'))}%로 높았지만 25S 마감 {f1(SV('TYPE',BM,'CHN','ly_st'))}%로 낮아 두 해 결과가 엇갈립니다. "
              f"27S에는 {BB} 모델이 {CNT['bb27']}개, {BM} 모델이 {CNT['bm27']}개 있고, 27S 한국 발주는 {BB} 모델이 {n0(bb_k27)}pcs, {BM} 모델이 {n0(bm_k27)}pcs입니다.",
         ev=[SR("TYPE", BB, "KOR", "st", "26S 판매율"), SR("TYPE", BB, "KOR", "n", "26S 모델 수"), SR("TYPE", BB, "KOR", "ly_st", "25S 마감 판매율"),
             SR("TYPE", BM, "KOR", "st", "26S 판매율"), SR("TYPE", BM, "KOR", "n", "26S 모델 수"), SR("TYPE", BM, "KOR", "ly_st", "25S 마감 판매율"),
             SR("TYPE", BB, "CHN", "st", "26S 판매율"), SR("TYPE", BM, "CHN", "st", "26S 판매율"), SR("TYPE", BM, "CHN", "ly_st", "25S 마감 판매율"),
             QE(bb27, "KOR", "27S Baseball 모델 한국 발주(pcs)"), QE(bm27, "KOR", "27S Bomber 모델 한국 발주(pcs)")] + CE("bb27", "bm27")),
    dict(tag="넥 · 소재 · 두 해 낮음",
         text=f"넥 {CO_} 모델 {SV('NECK_TYPE',CO_,'ALL','n')}개의 전체 판매율은 26S {f1(SV('NECK_TYPE',CO_,'ALL','st'))}%, 25S 마감 {f1(SV('NECK_TYPE',CO_,'ALL','ly_st'))}%로 두 해 모두 JP 평균보다 낮았습니다. "
              f"원사 굵기 칸이 {AL}이고 소재 구성이 {PU}인 페이크 레더 모델 {SV('FIBER_CONTENT',PU,'ALL','n')}개도 전체 판매율이 26S {f1(SV('FIBER_CONTENT',PU,'ALL','st'))}%, 25S 마감 {f1(SV('FIBER_CONTENT',PU,'ALL','ly_st'))}%로 두 해 모두 낮았습니다. "
              f"다만 페이크 레더의 25S 마감 판매율은 25S 마감 평균보다 {f1(LA['ALL'] - SV('FIBER_CONTENT',PU,'ALL','ly_st'))}%p 낮은 데 그칩니다. "
              f"27S에는 {CO_} 넥 모델이 {CNT['col27']}개 있고, 신세틱 레더 모델 {CNT['lea27']}개는 소재 구성이 '60%Polyurethane 40% Polyester'로 적혀 26S 라벨값과 이름이 달라 소재 판정을 받지 않았습니다.",
         ev=[SR("NECK_TYPE", CO_, "ALL", "n", "26S 모델 수"), SR("NECK_TYPE", CO_, "ALL", "st", "26S 판매율"), SR("NECK_TYPE", CO_, "ALL", "ly_st", "25S 마감 판매율"),
             SR("FIBER_CONTENT", PU, "ALL", "n", "26S 모델 수"), SR("FIBER_CONTENT", PU, "ALL", "st", "26S 판매율"), SR("FIBER_CONTENT", PU, "ALL", "ly_st", "25S 마감 판매율"),
             E(round(LA["ALL"] - SV("FIBER_CONTENT", PU, "ALL", "ly_st"), 1), "25S 마감 평균 − 페이크 레더 25S 마감(%p)", "계산: own.ly_avg.ALL − own.singles.FIBER_CONTENT.100% Polyurethane.ALL.ly_st")] + CE("col27", "lea27")),
    dict(tag="광택 · 무게감 · 엇갈림",
         text=f"광택 Semi Glossy 모델의 전체 판매율은 26S {f1(SV('GU','Semi Glossy','ALL','st'))}%로 높았지만 25S 마감 {f1(SV('GU','Semi Glossy','ALL','ly_st'))}%로 낮았고, "
              f"제품 무게감 Light 모델도 26S {f1(SV('PRDT_WEIGHT','Light','ALL','st'))}%, 25S 마감 {f1(SV('PRDT_WEIGHT','Light','ALL','ly_st'))}%로 두 해 결과가 엇갈립니다. "
              f"소재 구성 100% Nylon 모델도 26S {f1(SV('FIBER_CONTENT','100% Nylon','ALL','st'))}%, 25S 마감 {f1(SV('FIBER_CONTENT','100% Nylon','ALL','ly_st'))}%로 엇갈렸습니다. "
              f"26S에는 가벼운 나일론 바시티 점퍼가 잘 팔렸지만 25S에는 그렇지 않았으므로, 이 세 라벨값으로는 27S 모델을 판정하지 않았습니다.",
         ev=[SR("GU", "Semi Glossy", "ALL", "st", "26S 판매율"), SR("GU", "Semi Glossy", "ALL", "ly_st", "25S 마감 판매율"), SR("PRDT_WEIGHT", "Light", "ALL", "st", "26S 판매율"),
             SR("PRDT_WEIGHT", "Light", "ALL", "ly_st", "25S 마감 판매율"), SR("FIBER_CONTENT", "100% Nylon", "ALL", "st", "26S 판매율"), SR("FIBER_CONTENT", "100% Nylon", "ALL", "ly_st", "25S 마감 판매율")]),
    dict(tag="라이프스타일",
         text=f"라이프스타일별 26S 판매율은 Oldmoney {f1(LS('Oldmoney','cy_st'))}%(모델 {LS('Oldmoney','cy_n')}개), Sportive {f1(LS('Sportive','cy_st'))}%({LS('Sportive','cy_n')}개), Street {f1(LS('Street','cy_st'))}%({LS('Street','cy_n')}개)였습니다. "
              f"한국 판매율은 Sportive {f1(LS('Sportive','kor_st'))}%, Oldmoney {f1(LS('Oldmoney','kor_st'))}%, Street {f1(LS('Street','kor_st'))}%로 Sportive만 한국 평균보다 높았습니다. "
              f"26S Oldmoney 판매율은 모노그램 저지 JQD 모델 {om_mono['n']}개가 {f1(om_mono['st'])}%로 끌어올린 값이고, 나머지 Oldmoney 모델 {om_rest['n']}개(울·페이크 레더)는 {f1(om_rest['st'])}%였습니다. "
              f"27S 발주 모델은 Oldmoney가 {CNT['om27']}개로 26S {CNT['om26']}개보다 크게 늘었고, Sportive {ny_ls.get('Sportive', 0)}개, Street {ny_ls.get('Street', 0)}개입니다. 27S Oldmoney 모델 중 모노그램 모델은 {CNT['mono27']}개입니다.",
         ev=[LSE("Oldmoney", "cy_st", "26S 판매율"), LSE("Oldmoney", "cy_n", "26S 모델 수"), LSE("Sportive", "cy_st", "26S 판매율"), LSE("Sportive", "cy_n", "26S 모델 수"),
             LSE("Street", "cy_st", "26S 판매율"), LSE("Street", "cy_n", "26S 모델 수"), LSE("Sportive", "kor_st", "한국 26S 판매율"), LSE("Oldmoney", "kor_st", "한국 26S 판매율"),
             LSE("Street", "kor_st", "한국 26S 판매율"), AE("om_mono", "n", "모델 수"), AE("om_mono", "st", "판매율"), AE("om_rest", "n", "모델 수"), AE("om_rest", "st", "판매율")] +
            [E(ny_ls.get(k, 0), f"27S {k} 모델 수", "calc.models27 (센 수)") for k in ("Sportive", "Street")] + CE("om27", "om26", "mono27")),
    dict(tag="핏 · 기장 · 성별",
         text=f"핏별 26S 판매율은 Over 모델 {FT('Over','cy_n')}개가 {f1(FT('Over','cy_st'))}%, Mega Over 모델 {FT('Mega Over','cy_n')}개가 {f1(FT('Mega Over','cy_st'))}%였습니다. "
              f"27S에는 Mega Over 모델이 {CNT['mo27']}개이고, 26S에 없던 Semi Over 모델 {CNT['so27']}개와 Comfortable 모델 {CNT['cf27']}개가 들어갔습니다. "
              f"기장은 Short 모델 {LN('Short','cy_n')}개가 {f1(LN('Short','cy_st'))}%였고, Mid 모델 {LN('Mid','cy_n')}개는 {f1(LN('Mid','cy_st'))}%, Crop 모델 {LN('Crop','cy_n')}개는 {f1(LN('Crop','cy_st'))}%였습니다. "
              f"여성 모델 {GD(WM,'cy_n')}개의 26S 판매율은 {f1(GD(WM,'cy_st'))}%였는데, 27S 여성 모델은 {CNT['wm27']}개입니다.",
         ev=[FTE("Over", "cy_n", "26S 모델 수"), FTE("Over", "cy_st", "26S 판매율"), FTE("Mega Over", "cy_n", "26S 모델 수"), FTE("Mega Over", "cy_st", "26S 판매율"),
             LNE("Short", "cy_n", "26S 모델 수"), LNE("Short", "cy_st", "26S 판매율"), LNE("Mid", "cy_n", "26S 모델 수"), LNE("Mid", "cy_st", "26S 판매율"),
             LNE("Crop", "cy_n", "26S 모델 수"), LNE("Crop", "cy_st", "26S 판매율"), GDE("WOMEN'S", "cy_n", "26S 모델 수"), GDE("WOMEN'S", "cy_st", "26S 판매율")] + CE("mo27", "so27", "cf27", "wm27")),
]

combos = [
    dict(tag="전체·한국 낮음 · 두 해",
         text=f"두 해 모두 평균보다 낮았던 조합은 {HC}(두꺼운 원단에 셔츠 칼라) 하나였습니다. 이 조합 모델 {CV('ALL',HC,'n')}개의 전체 판매율은 26S {f1(CV('ALL',HC,'st'))}%, 25S 마감 {f1(CV('ALL',HC,'ly_st'))}%였고, "
              f"한국 판매율은 26S {f1(CV('KOR',HC,'st'))}%, 25S 마감 {f1(CV('KOR',HC,'ly_st'))}%였습니다. 입고가 가장 많은 {nm26(CV('ALL',HC,'top'))}을 빼도 전체 26S 판매율은 {f1(CV('ALL',HC,'ex_top_st'))}%입니다. "
              f"26S 예로는 {nm26('3AJPB1461')}의 판매율이 {f1(CY['3AJPB1461']['st'])}%, {nm26('3AJPB0461')}이 {f1(CY['3AJPB0461']['st'])}%였습니다. "
              f"다만 25S 마감 판매율은 25S 마감 평균보다 전체 {f1(-CV('ALL',HC,'ly_diff'))}%p, 한국 {f1(-CV('KOR',HC,'ly_diff'))}%p 낮은 데 그칩니다. 27S에는 이 조합 모델이 {CV('ALL',HC,'ny_n')}개 있고, 모두 제외 후보입니다.",
         ev=[CR("ALL", HC, "n", "26S 모델 수"), CR("ALL", HC, "st", "26S 판매율"), CR("ALL", HC, "ly_st", "25S 마감 판매율"), CR("KOR", HC, "st", "26S 판매율"), CR("KOR", HC, "ly_st", "25S 마감 판매율"),
             CR("ALL", HC, "ex_top_st", "입고 1위 뺀 26S 판매율"), E(CY["3AJPB1461"]["st"], "3AJPB1461 26S 판매율", "pack.internal.styles.cy_all.3AJPB1461.st"),
             E(CY["3AJPB0461"]["st"], "3AJPB0461 26S 판매율", "pack.internal.styles.cy_all.3AJPB0461.st"), CR("ALL", HC, "ly_diff", "25S 마감 − 평균(%p)") | {"abs": True},
             CR("KOR", HC, "ly_diff", "25S 마감 − 평균(%p)") | {"abs": True}, CR("ALL", HC, "ny_n", "27S 발주 모델 수")]),
    dict(tag="26S만 · 높음·낮음",
         text=f"{NS_}(나일론 스냅 여밈) 모델 {CV('ALL',NS_,'n')}개의 26S 전체 판매율은 {f1(CV('ALL',NS_,'st'))}%로 높았고, {HB} 모델 {CV('ALL',HB,'n')}개는 {f1(CV('ALL',HB,'st'))}%로 낮았지만, 두 조합 모두 25S 모델이 모자라 26S 한 해 결과입니다. "
              f"{HB}는 입고가 가장 많은 모노그램 후드 자켓을 빼면 {f1(CV('ALL',HB,'ex_top_st'))}%로 더 낮아집니다. 27S에는 {NS_} 모델이 {CV('ALL',NS_,'ny_n')}개, {HB} 모델이 {CV('ALL',HB,'ny_n')}개 있습니다.",
         ev=[CR("ALL", NS_, "n", "26S 모델 수"), CR("ALL", NS_, "st", "26S 판매율"), CR("ALL", HB, "n", "26S 모델 수"), CR("ALL", HB, "st", "26S 판매율"), CR("ALL", HB, "ex_top_st", "입고 1위 뺀 26S 판매율"),
             CR("ALL", NS_, "ny_n", "27S 발주 모델 수"), CR("ALL", HB, "ny_n", "27S 발주 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{RN_[reg]} · {name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="한국은 각각 낮음",
         text=f"{HC} 모델의 전체 26S 판매율은 {f1(CV('ALL',HC,'st'))}%로, Heavy와 {CO_}를 따로 본 차이를 더해 예상한 {f1(CV('ALL',HC,'expect'))}%보다 {f1(-CV('ALL',HC,'effect'))}%p 낮았습니다. "
              f"반대로 한국 판매율은 {f1(CV('KOR',HC,'st'))}%로 예상한 {f1(CV('KOR',HC,'expect'))}%보다 {f1(CV('KOR',HC,'effect'))}%p 높았습니다. "
              f"한국에서는 Heavy 모델(26S {f1(SV('PRDT_WEIGHT','Heavy','KOR','st'))}%)과 {CO_} 넥 모델(26S {f1(SV('NECK_TYPE',CO_,'KOR','st'))}%)이 각각 낮았던 결과가 겹친 것이고, 두 값이 만나 더 낮아진 것은 아닙니다.",
         ev=[CR("ALL", HC, "st", "26S 판매율"), CR("ALL", HC, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", HC), CR("KOR", HC, "st", "26S 판매율"), CR("KOR", HC, "expect", "단독 값으로 예상한 판매율"),
             eff_ev("KOR", HC), SR("PRDT_WEIGHT", "Heavy", "KOR", "st", "26S 판매율"), SR("NECK_TYPE", CO_, "KOR", "st", "26S 판매율")]),
]

cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. 26S Mega Over 모델이 27S에는 Over·Semi Over로 적혀 핏 칸마다 비교하면 왜곡되므로, 핏을 합쳐 라이프스타일 단위로 봤습니다. "
                       f"Sportive × Over 칸만 보면 27S 발주가 필요 물량의 {CL_('Sportive','Over','ord_vs_demand')}배이지만, 핏을 합친 Sportive 27S 발주(한국+중국 {n0(LSS['Sportive']['ord'])}pcs)는 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량 {n0(LSS['Sportive']['dem'])}pcs의 {f1(LSS['Sportive']['ratio'])}배입니다. "
                       f"Oldmoney 27S 발주 {n0(LSS['Oldmoney']['ord'])}pcs는 필요 물량 {n0(LSS['Oldmoney']['dem'])}pcs의 {f1(LSS['Oldmoney']['ratio'])}배이고, 이 중 판매 이력이 없는 Oldmoney × Semi Over 칸이 {n0(CL_('Oldmoney','Semi Over','ord_kc'))}pcs입니다. "
                       f"Street 27S 발주 {n0(LSS['Street']['ord'])}pcs는 필요 물량 {n0(LSS['Street']['dem'])}pcs의 {f1(LSS['Street']['ratio'])}배입니다.",
                  ev=[CELL("Sportive", "Over", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), LSSE("Sportive", "ord", "27S 발주 한국+중국(pcs)"), LSSE("Sportive", "dem", "필요 물량 한국+중국(pcs)"),
                      LSSE("Sportive", "ratio", "27S 발주 ÷ 필요 물량(배)"), LSSE("Oldmoney", "ord", "27S 발주 한국+중국(pcs)"), LSSE("Oldmoney", "dem", "필요 물량 한국+중국(pcs)"),
                      LSSE("Oldmoney", "ratio", "27S 발주 ÷ 필요 물량(배)"), CELL("Oldmoney", "Semi Over", "ord_kc", "27S 발주 한국+중국(pcs)"), LSSE("Street", "ord", "27S 발주 한국+중국(pcs)"),
                      LSSE("Street", "dem", "필요 물량 한국+중국(pcs)"), LSSE("Street", "ratio", "27S 발주 ÷ 필요 물량(배)")])

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 묶음이 없어 상품 파일에서 직접 센다. 트렌치·패딩(风衣·羽绒·棉服)은 점퍼가 아니라 뺀다.
TMF = "research/ne/tmall_JP_26S_products.json"
_tm_all = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TMR = [r for r in _tm_all if not re.search(r"风衣|羽绒|棉服", r.get("product_name") or "")]
TM_EX = len(_tm_all) - len(TMR)
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"스탠드": r"立领", "짧은": r"短款|短外套|短夹克|小个子", "스웨이드": r"绒面|麂皮|翻毛", "운동": r"运动", "라펠": r"翻领", "워크": r"工装",
       "봄버": r"飞行员|MA-?1", "가죽": r"皮衣|皮质|PU|仿皮|皮革", "야구": r"棒球", "여성": r"女", "남성": r"男", "가을": r"秋"}
TKN = {"스탠드": "스탠드 칼라(立领)", "짧은": "짧은 기장(短款·短外套)", "스웨이드": "스웨이드(绒面·麂皮)", "운동": "운동(运动)", "라펠": "접힌 칼라(翻领)", "워크": "워크(工装)",
       "봄버": "항공·봄버(飞行员)", "가죽": "가죽·PU(皮衣·皮质)", "야구": "야구 점퍼(棒球)", "여성": "여성(女)", "남성": "남성(男)", "가을": "가을 신상(秋)"}
TK = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TK[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round((qq / len(mm_)) / TM_PER * 100) if mm_ else None)
TMREF = f"{TMF} (MLB·트렌치·패딩 제외 계산)"
TE = lambda k, f, lb: E(TK[k][f], f"티몰 {TKN[k]} · {lb}", TMREF)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
tm_st = next(r for r in TOPS if re.search(TKW["스탠드"], r["product_name"]))
tm_bm = next(r for r in TOPS if re.search(TKW["봄버"], r["product_name"]))
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])
tv = lambda k, hi: "같음" if (TK[k]["per_vs_all"] >= 110) == hi and abs(TK[k]["per_vs_all"] - 100) >= 10 else ("다름" if abs(TK[k]["per_vs_all"] - 100) >= 10 else "확인 필요")

mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
rl = MK["red"]["latest"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
D_ = mu["design"]
gax = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
GE = lambda v, label, path: E(v, label, "gap." + path)
gd, gm, gf, gl = gax["design"], gax["mat"], gax["fit"], gax["len"]
NV = {x["kwd"]: (i, x) for i, x in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
mu_d = sorted([(k, v) for k, v in D_.items() if k != "미분류"], key=lambda kv: -kv[1]["pct"])
assert mu_d[0][0] == "varsity jacket", mu_d[0]
MUC = mu["category"]

p2 = [
    dict(src="티몰", title="중국 티몰 점퍼 신상은 스탠드 칼라·짧은 기장·스웨이드 점퍼의 상품당 판매량이 평균보다 많았고, 가죽·야구 점퍼는 적었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 점퍼 신상 판매량 상위 상품을 받아 MLB 상품과 트렌치·패딩 {TM_EX}개를 빼고 {n0(len(TMR))}개를 상품명 키워드로 나눴습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"스탠드 칼라(立领) {TK['스탠드']['per_vs_all']}, 짧은 기장(短款·短外套) {TK['짧은']['per_vs_all']}, 스웨이드(绒面·麂皮) {TK['스웨이드']['per_vs_all']}, 운동(运动) {TK['운동']['per_vs_all']}이었고, "
             f"접힌 칼라(翻领) {TK['라펠']['per_vs_all']}, 항공·봄버(飞行员) {TK['봄버']['per_vs_all']}, 워크(工装) {TK['워크']['per_vs_all']}, 가죽·PU(皮衣·皮质) {TK['가죽']['per_vs_all']}, 야구 점퍼(棒球) {TK['야구']['per_vs_all']}로 평균보다 적었습니다. "
             f"스탠드 칼라 상품은 상품 수의 {f1(TK['스탠드']['n_pct'])}%였고 판매량의 {f1(TK['스탠드']['qty_pct'])}%를 차지했습니다. 야구 점퍼는 {TK['야구']['n']}개뿐이었고, 여성 상품이 판매량의 {f1(TK['여성']['qty_pct'])}%였습니다. "
             f"스탠드 칼라 상품 중 판매량이 가장 많은 상품은 {tm_st['brand']}의 레이스 배색 짧은 자켓({n0(tm_st['sale_qty'])}개), 항공 점퍼 중에서는 {tm_bm['brand']}의 브라운 항공 점퍼({n0(tm_bm['sale_qty'])}개)였습니다.",
         compare=f"가죽·PU 점퍼의 상품당 판매량이 적었던 결과는 MLB 26S 페이크 레더 모델의 판매율({f1(lea26['st'])}%)이 낮았던 결과와 같습니다. 야구 점퍼가 티몰 상위 신상에 거의 없는 결과는 MLB 중국 {BB} 판매율이 중국 평균과 비슷했던 결과와 함께 읽습니다. "
                 f"스탠드 칼라가 많이 팔린 결과는 MLB 26S Stand Neck 모델의 중국 판매율({f1(AXV('NECK_TYPE','Stand Neck','chn_st'))}%)이 높았던 결과와 같은 방향이지만, MLB Stand Neck 모델은 26S {AXV('NECK_TYPE','Stand Neck','cy_n')}개라 신호로 봅니다. "
                 f"티몰 상위 상품의 {f1(TK['가을']['n_pct'])}%가 가을 신상이라, 봄 점퍼 수요와는 다를 수 있습니다.",
         use=f"28S 중국 구성에서 신세틱 레더 모델 {CNT['lea28']}개는 2027년 4월 27S 중국 판매율로 먼저 점검하고, 스탠드 칼라는 중국 시장 추가 모델의 사양 후보로 둡니다.",
         ev=[E(TM_EX, "티몰에서 뺀 트렌치·패딩 상품 수", TMREF), E(len(TMR), "티몰 점퍼 상품 수(MLB·트렌치·패딩 제외)", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("스탠드", "짧은", "스웨이드", "운동", "라펠", "봄버", "워크", "가죽", "야구")] +
            [TE("스탠드", "n_pct", "상품 수 비중(%)"), TE("스탠드", "qty_pct", "판매량 비중(%)"), TE("야구", "n", "상품 수"), TE("여성", "qty_pct", "판매량 비중(%)"),
             E(tm_st["sale_qty"], f"티몰 스탠드 칼라 판매량 최다 상품 {tm_st['brand']} 판매량", TMREF), E(tm_bm["sale_qty"], f"티몰 항공 점퍼 판매량 최다 상품 {tm_bm['brand']} 판매량", TMREF),
             AE("lea26", "st", "판매율"), AX("NECK_TYPE", "Stand Neck", "chn_st", "중국 26S 판매율"), AX("NECK_TYPE", "Stand Neck", "cy_n", "26S 모델 수"), TE("가을", "n_pct", "상품 수 비중(%)")] + CE("lea28"),
         imgs=[timg(tm_st), timg(tm_bm)],
         verdict={"Baseball": "확인 필요", "Bomber": "확인 필요", "Leather": tv("가죽", False), "Woven": "확인 필요", "Collar": tv("라펠", False)}),
    dict(src="무신사", title=f"무신사 점퍼 랭킹에서 상품 수가 가장 많은 디자인은 varsity jacket이었고, 카테고리는 레더·스타디움·블루종 재킷이 비슷했습니다",
         saw=f"무신사 점퍼 랭킹 상품 {mu['n']}개(8/6~8/27, 26S 판매 기간 중 4주)를 디자인으로 나누면 varsity jacket {f1(D_['varsity jacket']['pct'])}%, Blouson Jacket {f1(D_['Blouson Jacket']['pct'])}%, "
             f"Zip-front Jacket {f1(D_['Zip-front Jacket']['pct'])}%, bomber jacket {f1(D_['bomber jacket']['pct'])}%, Harrington Jacket {f1(D_['Harrington Jacket']['pct'])}% 순이었습니다. "
             f"랭킹 점수 가운데값은 varsity jacket {D_['varsity jacket']['pts_med']:.1f}점, bomber jacket {D_['bomber jacket']['pts_med']:.1f}점, Blouson Jacket {D_['Blouson Jacket']['pts_med']:.1f}점, Zip-front Jacket {D_['Zip-front Jacket']['pts_med']:.1f}점이었습니다. "
             f"무신사 카테고리 비중은 레더/라이더스 재킷 {f1(MUC['레더/라이더스 재킷'])}%, 스타디움 재킷 {f1(MUC['스타디움 재킷'])}%, 블루종/MA-1 {f1(MUC['블루종/MA-1'])}%였고, 나일론/코치 재킷은 {f1(MUC['나일론/코치 재킷'])}%였습니다.",
         compare=f"varsity jacket 상품이 가장 많은 결과는 MLB 한국 {BB} 모델의 판매율이 두 해 모두 한국 평균보다 높았던 결과와 같습니다. 다만 varsity jacket의 랭킹 점수 가운데값은 Blouson Jacket보다 낮아, 상품은 많지만 한 상품의 순위는 높지 않습니다. "
                 f"레더/라이더스 재킷 카테고리가 가장 큰 결과는 MLB 페이크 레더 판매율이 낮았던 결과와 다르고, 블루종/MA-1 비중은 MLB 한국 {BM} 판매율이 낮았던 결과와 다릅니다.",
         use=f"28S 한국 구성은 {BB} 확대 후보 {CNT['up']}개를 중심에 두고, {BM}·신세틱 레더 모델의 한국 물량은 2027년 4월 27S 한국 판매율을 본 뒤 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.varsity jacket.pct", "varsity jacket 비중(%)"), R("market.musinsa.design.Blouson Jacket.pct", "Blouson Jacket 비중(%)"),
             R("market.musinsa.design.Zip-front Jacket.pct", "Zip-front Jacket 비중(%)"), R("market.musinsa.design.bomber jacket.pct", "bomber jacket 비중(%)"), R("market.musinsa.design.Harrington Jacket.pct", "Harrington Jacket 비중(%)"),
             R("market.musinsa.design.varsity jacket.pts_med", "varsity jacket 랭킹 점수 가운데값"), R("market.musinsa.design.bomber jacket.pts_med", "bomber jacket 랭킹 점수 가운데값"),
             R("market.musinsa.design.Blouson Jacket.pts_med", "Blouson Jacket 랭킹 점수 가운데값"), R("market.musinsa.design.Zip-front Jacket.pts_med", "Zip-front Jacket 랭킹 점수 가운데값"),
             R("market.musinsa.category.레더/라이더스 재킷", "레더/라이더스 재킷 비중(%)"), R("market.musinsa.category.스타디움 재킷", "스타디움 재킷 비중(%)"), R("market.musinsa.category.블루종/MA-1", "블루종/MA-1 비중(%)"),
             R("market.musinsa.category.나일론/코치 재킷", "나일론/코치 재킷 비중(%)"), E(4, "무신사 반영 주수", "pack.meta.limits"), E(1, "라벨값 이름에 든 숫자 — MA-1", "calc.market.musinsa.category")] + CE("up"),
         verdict={"Baseball": "같음", "Bomber": "다름", "Leather": "다름", "Woven": "확인 필요", "Collar": "확인 필요"}),
    dict(src="무신사 후기", title="무신사 점퍼 후기는 핏·사이즈 이야기가 가장 많았고, 낮은 평점 후기에는 마감·박음질과 무거운 부자재 불만이 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상 {f1(rv['색상']['mention_pct'])}%, 촉감·소재 {f1(rv['촉감·소재']['mention_pct'])}%, "
             f"가성비·가격 {f1(rv['가성비·가격']['mention_pct'])}%, 두께·계절감 {f1(rv['두께·계절감']['mention_pct'])}%, 마감·품질 {f1(rv['마감·품질']['mention_pct'])}% 순이었습니다. "
             f"낮은 평점 후기에는 '실밥 마감과 단추 박음질이 기대보다 못하다', '밑단 버클이 무거워 축 처진다', '비슷한 디자인이 많은데 가격이 가장 비싼 편'이라는 내용이 있었고, 높은 평점 후기에는 '오버핏이라 후드 위에 겹쳐 입기 좋다'는 내용이 있었습니다.",
         compare=f"오버핏을 겹쳐 입는 후기는 MLB 28S 기본 구성의 {f1(gf['여유(세미오버+)']['mlb28'])}%가 여유 핏(Semi Over·Over)인 점과 같은 방향입니다. 마감·부자재 불만은 MLB 점퍼도 품평에서 확인할 내용이고, 후기 표본이 작아 신호로 봅니다.",
         use="28S 품평에서 모델마다 박음질 마감, 스냅·지퍼 같은 부자재 무게, 오버핏 어깨선을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["촉감·소재"]["mention_pct"], "촉감·소재 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["가성비·가격"]["mention_pct"], "가성비·가격 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["두께·계절감"]["mention_pct"], "두께·계절감 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["마감·품질"]["mention_pct"], "마감·품질 언급 비중(%)", "calc.market.musinsa.reviews"),
             GE(gf["여유(세미오버+)"]["mlb28"], "MLB 28S 여유 핏 모델 비중(%)", "axes.fit.여유(세미오버+).mlb28")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 점퍼는 Zip-front Jacket과 Blouson Jacket이 가장 많았고, 소재는 면 우븐과 레더가 나일론보다 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 점퍼 상품 {n0(br['n'])}개를 사진 라벨로 나누면 디자인은 Zip-front Jacket {gd['Zip-front Jacket']['mkt']['경쟁사']}%, Blouson Jacket {gd['Blouson Jacket']['mkt']['경쟁사']}%, "
             f"Shirt Jacket {gd['Shirt Jacket']['mkt']['경쟁사']}%, bomber jacket {gd['bomber jacket']['mkt']['경쟁사']}%였고, varsity jacket은 상위 디자인에 없었습니다. "
             f"소재는 면 우븐(plain_woven) {gm['plain_woven']['mkt']['경쟁사']}%, 레더(smooth_leather) {gm['smooth_leather']['mkt']['경쟁사']}%, 나일론 원단(nylon_shell) {gm['nylon_shell']['mkt']['경쟁사']}%, 테일러드 원단(tailored_cloth) {gm['tailored_cloth']['mkt']['경쟁사']}%였고, "
             f"핏은 레귤러가 {gf['레귤러']['mkt']['경쟁사']}%, 기장은 크롭(허리선)이 {gl['크롭(허리선)']['mkt']['경쟁사']}%였습니다.",
         compare=f"MLB 28S 기본 구성은 varsity jacket이 {gd['varsity jacket']['mlb28']}%, 나일론 원단이 {gm['nylon_shell']['mlb28']}%로 경쟁사와 반대입니다. 그러나 MLB 26S에서는 나일론 원단 모델의 판매율({gm['nylon_shell']['sale26']['st']}%)이 "
                 f"면 우븐 모델({gm['plain_woven']['sale26']['st']}%, {gm['plain_woven']['sale26']['n']}개)보다 높았으므로, 경쟁사 비중만으로 기본 원단을 바꾸지 않습니다. 경쟁사 카탈로그는 지금(2026년 11월) 파는 상품이라 26S 당시 구성과 다를 수 있습니다.",
         use="경쟁사 Zip-front Jacket·면 우븐 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 원단은 27S 판매율을 보고 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(gd["Zip-front Jacket"]["mkt"]["경쟁사"], "경쟁사 Zip-front Jacket 비중(%)", "axes.design.Zip-front Jacket.mkt.경쟁사"),
             GE(gd["Blouson Jacket"]["mkt"]["경쟁사"], "경쟁사 Blouson Jacket 비중(%)", "axes.design.Blouson Jacket.mkt.경쟁사"), GE(gd["Shirt Jacket"]["mkt"]["경쟁사"], "경쟁사 Shirt Jacket 비중(%)", "axes.design.Shirt Jacket.mkt.경쟁사"),
             GE(gd["bomber jacket"]["mkt"]["경쟁사"], "경쟁사 bomber jacket 비중(%)", "axes.design.bomber jacket.mkt.경쟁사"),
             GE(gm["plain_woven"]["mkt"]["경쟁사"], "경쟁사 plain_woven 비중(%)", "axes.mat.plain_woven.mkt.경쟁사"), GE(gm["smooth_leather"]["mkt"]["경쟁사"], "경쟁사 smooth_leather 비중(%)", "axes.mat.smooth_leather.mkt.경쟁사"),
             GE(gm["nylon_shell"]["mkt"]["경쟁사"], "경쟁사 nylon_shell 비중(%)", "axes.mat.nylon_shell.mkt.경쟁사"), GE(gm["tailored_cloth"]["mkt"]["경쟁사"], "경쟁사 tailored_cloth 비중(%)", "axes.mat.tailored_cloth.mkt.경쟁사"),
             GE(gf["레귤러"]["mkt"]["경쟁사"], "경쟁사 레귤러 핏 비중(%)", "axes.fit.레귤러.mkt.경쟁사"), GE(gl["크롭(허리선)"]["mkt"]["경쟁사"], "경쟁사 크롭 기장 비중(%)", "axes.len.크롭(허리선).mkt.경쟁사"),
             GE(gd["varsity jacket"]["mlb28"], "MLB 28S varsity jacket 비중(%)", "axes.design.varsity jacket.mlb28"), GE(gm["nylon_shell"]["mlb28"], "MLB 28S nylon_shell 비중(%)", "axes.mat.nylon_shell.mlb28"),
             GE(gm["nylon_shell"]["sale26"]["st"], "MLB 26S nylon_shell 판매율(%)", "axes.mat.nylon_shell.sale26.st"), GE(gm["plain_woven"]["sale26"]["st"], "MLB 26S plain_woven 판매율(%)", "axes.mat.plain_woven.sale26.st"),
             GE(gm["plain_woven"]["sale26"]["n"], "MLB 26S plain_woven 모델 수", "axes.mat.plain_woven.sale26.n"), E(2026, "카탈로그 수집 연도", "pack.meta.limits"), E(11, "카탈로그 수집 월", "pack.meta.limits")],
         verdict={"Baseball": "다름", "Bomber": "확인 필요", "Leather": "다름", "Woven": "같음", "Collar": "확인 필요"}),
    dict(src="인스타", title="인스타 착장 게시물의 점퍼는 Zip-front Jacket과 Shirt Jacket이 가장 많았고, 소재는 레더가 절반을 넘었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Zip-front Jacket은 {f1(ig['design']['dist']['Zip-front Jacket'])}%, Shirt Jacket은 {f1(ig['design']['dist']['Shirt Jacket'])}%, "
             f"Blouson Jacket은 {f1(ig['design']['dist']['Blouson Jacket'])}%, bomber jacket은 {f1(ig['design']['dist']['bomber jacket'])}%였습니다. 소재 라벨은 레더(smooth_leather)가 {gm['smooth_leather']['mkt']['인스타']}%, 스웨이드(suede)가 {gm['suede']['mkt']['인스타']}%였고(합계 100으로 맞춘 값), "
             f"기장 라벨 게시물 {ig['len']['labeled_posts']}건 중 크롭(허리선)은 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타에서 레더 점퍼가 많은 결과는 MLB 26S 페이크 레더 판매율({f1(lea26['st'])}%)이 낮았던 결과와 다릅니다. MLB 페이크 레더는 Collar 넥의 두꺼운 자켓이었고 인스타의 레더는 짧은 라이더 재킷이 많아 같은 상품군으로 보기 어렵습니다. "
                 f"인스타 상위 디자인에 varsity jacket이 없는 결과는 MLB {BB} 중심 구성과 다릅니다.",
         use="레더·스웨이드는 28S 기본 구성에서 늘리지 않고, 크롭 기장은 Sportive 시장 추가 모델의 사양으로 시험합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.Zip-front Jacket", "Zip-front Jacket 비중(%)"),
             R("market.insta.design.dist.Shirt Jacket", "Shirt Jacket 비중(%)"), R("market.insta.design.dist.Blouson Jacket", "Blouson Jacket 비중(%)"), R("market.insta.design.dist.bomber jacket", "bomber jacket 비중(%)"),
             GE(gm["smooth_leather"]["mkt"]["인스타"], "인스타 smooth_leather 비중(%)", "axes.mat.smooth_leather.mkt.인스타"), GE(gm["suede"]["mkt"]["인스타"], "인스타 suede 비중(%)", "axes.mat.suede.mkt.인스타"),
             E(100, "비중 합계 기준값", "정의"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.크롭(허리선)", "크롭 기장 비중(%)"), AE("lea26", "st", "판매율")],
         verdict={"Baseball": "다름", "Bomber": "확인 필요", "Leather": "다름", "Woven": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 Zip-front Jacket이 가장 많았고, 소재는 레더·면 우븐·스웨이드 순이었습니다",
         saw=f"26S 판매 기간 끝(8/3~8/31) RED 점퍼 착장 게시물 {rd['posts']}건 중 Zip-front Jacket은 {f1(rd['design']['dist']['Zip-front Jacket'])}%, bolero는 {f1(rd['design']['dist']['bolero'])}%, "
             f"biker jacket은 {f1(rd['design']['dist']['biker jacket'])}%, bomber jacket은 {f1(rd['design']['dist']['bomber jacket'])}%였습니다. 9월 이후 게시물 {rl['posts']}건에서는 Zip-front Jacket이 {f1(rl['design']['dist']['Zip-front Jacket'])}%, "
             f"Blouson Jacket이 {f1(rl['design']['dist']['Blouson Jacket'])}%, bomber jacket이 {f1(rl['design']['dist']['bomber jacket'])}%였습니다. 소재 라벨 게시물 {rd['mat']['labeled_posts']}건 중 레더는 {f1(rd['mat']['dist']['smooth_leather'])}%, "
             f"면 우븐은 {f1(rd['mat']['dist']['plain_woven'])}%, 스웨이드는 {f1(rd['mat']['dist']['suede'])}%였고, 핏은 레귤러가 {f1(rd['fit']['dist']['레귤러'])}%였습니다.",
         compare=f"RED에서 Zip-front Jacket과 면 우븐이 많은 결과는 시장 추가 모델의 사양(면 우븐 Zip-front Jacket)과 같습니다. 나일론 원단 게시물은 {f1(rd['mat']['dist']['nylon_shell'])}%뿐이라 나일론 위주인 MLB 구성과 다르고, "
                 f"9월 이후 bomber jacket 비중이 커진 결과는 MLB 중국 {BM} 판매율이 26S에 높았던 결과와 같은 방향입니다.",
         use="중국 시장 추가 모델은 면 우븐 Zip-front Jacket으로 시험하고, 레더·스웨이드는 넣지 않습니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.design.dist.Zip-front Jacket", "Zip-front Jacket 비중(%)"), R("market.red.season.design.dist.bolero", "bolero 비중(%)"),
             R("market.red.season.design.dist.biker jacket", "biker jacket 비중(%)"), R("market.red.season.design.dist.bomber jacket", "bomber jacket 비중(%)"), R("market.red.latest.posts", "RED 9월 이후 게시물 수"),
             R("market.red.latest.design.dist.Zip-front Jacket", "9월 이후 Zip-front Jacket 비중(%)"), R("market.red.latest.design.dist.Blouson Jacket", "9월 이후 Blouson Jacket 비중(%)"),
             R("market.red.latest.design.dist.bomber jacket", "9월 이후 bomber jacket 비중(%)"), R("market.red.season.mat.labeled_posts", "소재 라벨 게시물 수"),
             R("market.red.season.mat.dist.smooth_leather", "smooth_leather 비중(%)"), R("market.red.season.mat.dist.plain_woven", "plain_woven 비중(%)"), R("market.red.season.mat.dist.suede", "suede 비중(%)"),
             R("market.red.season.fit.dist.레귤러", "레귤러 핏 비중(%)"), R("market.red.season.mat.dist.nylon_shell", "nylon_shell 비중(%)")],
         verdict={"Baseball": "다름", "Bomber": "확인 필요", "Leather": "다름", "Woven": "같음"}),
    dict(src="네이버", title="네이버에서 '바시티자켓'·'야구점퍼' 검색량은 25S 같은 기간보다 크게 줄었고, '봄버자켓'·'블루종자켓'은 늘었습니다",
         saw=f"네이버 점퍼 키워드 상위 {len(NV)}개 중 '바시티자켓' 검색량은 26S 판매 기간 {n0(NV['바시티자켓'][1]['cy'])}회로 25S 같은 기간보다 {f1(-NV['바시티자켓'][1]['yoy'])}% 적었고, "
             f"'야구점퍼'는 {n0(NV['야구점퍼'][1]['cy'])}회로 {f1(-NV['야구점퍼'][1]['yoy'])}% 적었습니다. 반면 '봄버자켓'은 {n0(NV['봄버자켓'][1]['cy'])}회로 {f1(NV['봄버자켓'][1]['yoy'])}% 많았고, "
             f"'블루종자켓'은 {f1(NV['블루종자켓'][1]['yoy'])}% 많았습니다. '블루종'은 {f1(-NV['블루종'][1]['yoy'])}%, '점퍼'는 {f1(-NV['점퍼'][1]['yoy'])}% 적었습니다(키워드마다 따로 비교).",
         compare=f"'바시티자켓'·'야구점퍼' 검색량 감소는 MLB 한국 {BB} 판매율이 두 해 모두 높았던 결과와 다릅니다. 한국 {BB} 판매율 자체도 25S 마감 {f1(SV('TYPE',BB,'KOR','ly_st'))}%에서 26S {f1(SV('TYPE',BB,'KOR','st'))}%로 높았으므로, "
                 f"MLB 바시티는 시장 관심이 줄어드는 가운데에서도 팔린 것으로 봅니다. '봄버자켓' 검색량 증가는 MLB 한국 {BM} 판매율이 낮았던 결과와 다릅니다.",
         use=f"한국 {BB} 확대 후보는 2027년 4월 27S 한국 판매율이 한국 평균보다 높을 때만 리오더를 늘리고, 낮으면 28S 한국 물량을 27S 발주로 되돌립니다.",
         ev=[E(len(NV), "네이버 키워드 수", "pack.naver_kwd.top"), NVE("바시티자켓", "cy", "26S 기간 검색량"), NVE("바시티자켓", "yoy", "전년 대비(%)") | {"abs": True}, NVE("야구점퍼", "cy", "26S 기간 검색량"),
             NVE("야구점퍼", "yoy", "전년 대비(%)") | {"abs": True}, NVE("봄버자켓", "cy", "26S 기간 검색량"), NVE("봄버자켓", "yoy", "전년 대비(%)"), NVE("블루종자켓", "yoy", "전년 대비(%)"),
             NVE("블루종", "yoy", "전년 대비(%)") | {"abs": True}, NVE("점퍼", "yoy", "전년 대비(%)") | {"abs": True},
             SR("TYPE", BB, "KOR", "ly_st", "25S 마감 판매율"), SR("TYPE", BB, "KOR", "st", "26S 판매율")],
         verdict={"Baseball": "다름", "Bomber": "다름"}),
    dict(src="중국 VOC", title="중국 매장 조사 자료에 점퍼 응답이 없습니다",
         saw="중국 지사 매장 조사 자료에는 점퍼(JP) 응답이 없어, 중국 고객 평가는 비교하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 RED 게시물로만 확인했습니다.",
         use="28S 판단에는 쓰지 않습니다. 27S 판매 기간 매장 조사에 점퍼가 들어오면 다시 비교합니다.",
         ev=[], nocheck=True, verdict={}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Baseball", claim=f"종류 {BB}(바시티) 점퍼는 한국에서 판매율이 높다", own="한국 두 해 높음, 중국은 평균과 비슷",
         action=f"한국 {BB} 확대 후보 {CNT['up']}개에 한국 제외 물량을 옮기고, 리오더도 이 모델부터 늘림"),
    dict(key="Bomber", claim=f"종류 {BM} 점퍼는 한국에서 판매율이 낮다", own="한국 두 해 낮음, 중국은 엇갈림",
         action=f"27S {BM} 모델의 한국 발주({n0(bm_k27)}pcs)를 2027년 4월 한국 판매율로 먼저 점검"),
    dict(key="Leather", claim="페이크·신세틱 레더 점퍼는 판매율이 낮다", own=f"전체 두 해 낮음(25S 마감 차이는 작음), 26S 모델 {SV('FIBER_CONTENT',PU,'ALL','n')}개",
         action=f"28S에 남는 신세틱 레더 모델 {CNT['lea28']}개를 2027년 4월 중국 판매율로 점검하고, 레더 모델은 늘리지 않음"),
    dict(key="Woven", claim="시장에는 면 우븐 Zip-front·Blouson Jacket이 많다", own=f"MLB 26S 면 우븐 모델 {gm['plain_woven']['sale26']['n']}개 {gm['plain_woven']['sale26']['st']}%(신호)",
         action="면 우븐 Zip-front·Blouson Jacket을 다섯 라이프스타일 묶음에 시험 물량으로 추가"),
    dict(key="Collar", claim="두꺼운 원단의 Collar 넥 점퍼는 판매율이 낮다", own="전체·한국 두 해 낮음(Heavy × Collar)",
         action=f"이 조합에만 해당하는 27S 모델 {CNT['cut']}개를 28S 추천에서 뺌"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
cut_codes = [m["code"] for m in cut_m]
p4_intro = dict(text=f"27S 점퍼 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하는 모델 {CNT['cut']}개는 제외 후보이고, 판매율이 높은 라벨값에만 해당하는 모델 {CNT['up']}개는 확대 후보입니다. "
                     f"유지(판단 보류) {CNT['hold']}개와 근거 없음 {CNT['nob']}개는 27S 발주대로 둡니다. 사양 변경·지역 재배정 판정 모델은 없습니다. "
                     f"제외 후보 {CNT['cut']}개는 모두 {HC} 모델이고, 확대 후보 {CNT['up']}개는 모두 한국 {BB} 단독 값으로 골랐습니다. 유지(판단 보류) 중 {CNT['hold_bm']}개는 한국 {BM}(낮음)에만 해당하는 모델입니다.",
                ev=CE("n27", "cut", "up", "hold", "nob", "hold_bm"))
p4_qty = dict(text=f"제외 후보 {CNT['cut']}개의 27S 발주는 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs입니다. 한국 물량은 한국 확대 후보 {mv['KOR']['to_n']}개에 27S 발주 비율대로 나눴고, 모델마다 27S 발주의 50%까지만 늘리는 상한 안에서 {n0(mv['KOR']['moved'])}pcs를 모두 옮겼습니다. "
                   f"중국에는 확대 후보가 {mv['CHN']['to_n']}개라 옮겨 받을 모델이 없어, 중국 제외 물량 {n0(mv['CHN']['reduce'])}pcs를 모두 줄였습니다. "
                   f"그래서 시장 추가 모델을 더하기 전 28S 물량은 한국 {n0(mv['KOR']['total27'])}pcs 그대로, 중국은 {n0(mv['CHN']['total27'])}pcs에서 {n0(TOTC)}pcs로 바뀝니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=CE("cut") + mv_ev + qty_ev)


def grp(title, mm, why, wev, ev26, tail, region=None):
    q27_ = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28_ = {r: q28(mm, r) for r in ("KOR", "CHN")}
    qev = [E(q27_[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28_[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28_[r] > 0]
    if q28_["KOR"] != q27_["KOR"]:
        qty_txt = f"27S 모델 {len(mm)}개의 한국 물량을 {n0(q27_['KOR'])}pcs에서 {n0(q28_['KOR'])}pcs로 늘리고, 중국 물량({n0(q28_['CHN'])}pcs)은 27S 발주대로 둡니다. " + tail
    else:
        parts = [f"{RN_[r]} {n0(q28_[r])}pcs" for r in ("KOR", "CHN") if q28_[r] > 0]
        qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 {', '.join(parts)}로 추천합니다. " + tail
    return dict(title=title, region=region or " · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26)


x_bb = O["singles"]["TYPE"][BB]["KOR"]
rec_groups = [
    grp(f"한국 {BB} · 확대 후보", up_m,
        f"종류 {BB} 모델의 한국 판매율은 26S {f1(x_bb['st'])}%, 25S 마감 {f1(x_bb['ly_st'])}%로 두 해 모두 한국 평균보다 높았습니다. 26S 예로는 {nm26('3AJPV2161')}의 판매율이 {f1(CY['3AJPV2161']['st'])}%, "
        f"{nm26('3AJPV0161')}이 {f1(CY['3AJPV0161']['st'])}%였습니다. 이 묶음은 중국 판정 근거가 없어 한국 물량만 늘립니다.",
        [SR("TYPE", BB, "KOR", "st", "26S 판매율"), SR("TYPE", BB, "KOR", "ly_st", "25S 마감 판매율"), E(CY["3AJPV2161"]["st"], "3AJPV2161 26S 판매율", "pack.internal.styles.cy_all.3AJPV2161.st"),
         E(CY["3AJPV0161"]["st"], "3AJPV0161 26S 판매율", "pack.internal.styles.cy_all.3AJPV0161.st")],
        [s["part_cd"] for s in CYL if lab(s, "TYPE") == BB],
        "2027년 4월 27S 한국 판매율이 한국 평균보다 높으면 리오더를 이 묶음부터 늘리고, 낮으면 28S 한국 물량을 27S 발주로 되돌립니다.", region="한국"),
    grp(f"{BB} · 중국에만 발주 · 유지(판단 보류)", hold_bb,
        f"이 묶음은 한국 {BB} 높음에 해당하지만 한국 발주가 없고 중국 판정 근거도 없어 유지(판단 보류)로 남은 모델입니다. 중국 {BB} 판매율은 26S {f1(SV('TYPE',BB,'CHN','st'))}%로 중국 평균과 비슷했습니다. "
        f"{nm27('3AJPM0171')}은 27S 중국 발주가 {n0(MM['3AJPM0171']['ord_chn'])}pcs로, 26S 판매율이 가장 높았던 {nm26('3AJPM0261')}({f1(CY['3AJPM0261']['st'])}%)을 잇는 모델입니다.",
        [SR("TYPE", BB, "CHN", "st", "26S 판매율"), E(MM["3AJPM0171"]["ord_chn"], "3AJPM0171 중국 27S 발주(pcs)", "calc.models27"), E(CY["3AJPM0261"]["st"], "3AJPM0261 26S 판매율", "pack.internal.styles.cy_all.3AJPM0261.st")],
        [s["part_cd"] for s in CYL if lab(s, "TYPE") == BB and ((s.get("reg") or {}).get("CHN") or {}).get("stor")],
        "2027년 4월 27S 중국 판매율이 중국 평균보다 높으면 리오더를 늘립니다."),
    grp(f"{BM} · 유지(판단 보류)", hold_bm,
        f"이 묶음은 한국 {BM}(낮음)에만 해당하는 모델입니다. {BM} 모델의 한국 판매율은 26S {f1(SV('TYPE',BM,'KOR','st'))}%, 25S 마감 {f1(SV('TYPE',BM,'KOR','ly_st'))}%로 두 해 모두 낮았지만, "
        f"중국 판매율은 26S {f1(SV('TYPE',BM,'CHN','st'))}%로 높아 낮은 조합에는 걸리지 않았습니다. 이 묶음 {CNT['hold_bm']}개 중 {CNT['hold_bm_om']}개는 Oldmoney 모델이고, {CNT['hold_bm_chn']}개는 중국에만 발주했습니다.",
        [SR("TYPE", BM, "KOR", "st", "26S 판매율"), SR("TYPE", BM, "KOR", "ly_st", "25S 마감 판매율"), SR("TYPE", BM, "CHN", "st", "26S 판매율")] + CE("hold_bm", "hold_bm_om", "hold_bm_chn"),
        [s["part_cd"] for s in CYL if lab(s, "TYPE") == BM],
        "2027년 4월 27S 판매율이 지역 평균보다 낮으면 28S 물량을 줄일지 정합니다."),
    grp("Coach · Work · Harrington · 유지·근거 없음", hold_ot + nob_m,
        f"이 묶음은 26S 모델이 적은 종류(Coach {AXV('TYPE','Coach','cy_n')}개, Work {AXV('TYPE','Work','cy_n')}개)와 26S에 없던 Harrington 모델입니다. 26S {nm26('3AJPB0561')}의 판매율은 {f1(CY['3AJPB0561']['st'])}%로 높았지만 "
        f"Work 모델 {AXV('TYPE','Work','cy_n')}개의 판매율은 {f1(AXV('TYPE','Work','cy_st'))}%였습니다. {nm27('3AJPA0971')}은 한국·중국 모두 판정 근거가 없습니다.",
        [E(CY["3AJPB0561"]["st"], "3AJPB0561 26S 판매율", "pack.internal.styles.cy_all.3AJPB0561.st"), AX("TYPE", "Coach", "cy_n", "26S 모델 수"), AX("TYPE", "Work", "cy_n", "26S 모델 수"), AX("TYPE", "Work", "cy_st", "26S 판매율")],
        [s["part_cd"] for s in CYL if lab(s, "TYPE") in ("Coach", "Work")],
        "26S 판매 근거가 약해 2027년 4월 27S 판매율을 본 뒤 28S 물량을 정합니다."),
]
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 한국 물량을 늘리고, 나머지 {CNT['keep']}개는 27S 발주대로 추천합니다. "
                      f"확대 후보에 더하는 물량은 한국 {n0(add_reg['KOR'])}pcs이고 중국은 없습니다. 확대 후보는 모두 조합이 아니라 한국 {BB} 하나로 골랐습니다.",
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
    dict(tag="한국 컬러", text=f"한국 black 컬러 단위(스타일 × 컬러)의 판매율은 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(CO['region']['KOR']['avg'])}%, 25S {f1(CO['region']['KOR']['ly_avg'])}%)보다 높았고, "
                                f"한국 26S 판매의 {f1(MX('KOR','black')[1]['sale_pct'])}%를 차지했습니다. 한국 brown은 {f1(FV('KOR','brown','st'))}%, beige는 {f1(FV('KOR','beige','st'))}%로 낮았지만 컬러 단위가 {FV('KOR','brown','n')}개, {FV('KOR','beige','n')}개라 신호로 봅니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), R("color.region.KOR.ly_avg", "한국 컬러 단위 25S 평균 판매율"),
             MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), FR("KOR", "brown", "st", "26S 판매율"), FR("KOR", "beige", "st", "26S 판매율"), FR("KOR", "brown", "n", "컬러 단위 수"), FR("KOR", "beige", "n", "컬러 단위 수")]),
    dict(tag="중국 컬러", text=f"중국 black 컬러 단위의 판매율은 26S {f1(FV('CHN','black','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았지만 25S 상품 누적 {f1(FV('CHN','black','ly_st'))}%는 25S 평균 {f1(CO['region']['CHN']['ly_avg'])}%보다 낮아 두 해 결과가 엇갈립니다. "
                                f"중국 white는 26S {f1(FV('CHN','white','st'))}%로 평균과 비슷했고 중국 26S 판매의 {f1(MX('CHN','white')[1]['sale_pct'])}%를 차지했습니다.",
         ev=[FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("CHN", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.ly_avg", "중국 컬러 단위 25S 평균 판매율"),
             FR("CHN", "white", "st", "26S 판매율"), MR("CHN", "white", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="27S 발주 컬러 비중", text=f"한국 beige는 26S 한국 판매 비중이 {f1(MX('KOR','beige')[1]['sale_pct'])}%였는데 27S 한국 발주 비중은 {f1(MX('KOR','beige')[1]['ord_pct'])}%로 커졌고, 한국 navy는 26S 판매 비중 {f1(MX('KOR','navy')[1]['sale_pct'])}%에서 27S 발주 비중 {f1(MX('KOR','navy')[1]['ord_pct'])}%로 작아졌습니다. "
                                       f"두 컬러 모두 한국 판매율이 두 해 모두 확인되지 않아, 이 비중 변화를 뒷받침하는 판매 근거는 없습니다.",
         ev=[MR("KOR", "beige", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "beige", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "navy", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "navy", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="시장 컬러", text=f"무신사 점퍼 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, green {MKC['musinsa']['dist']['green']}%, navy {MKC['musinsa']['dist']['navy']}%, brown {MKC['musinsa']['dist']['brown']}%였고, "
                                f"경쟁사 상품 전체에서는 black {MKC['competitors']['all']['dist']['black']}%, brown {MKC['competitors']['all']['dist']['brown']}%, beige {MKC['competitors']['all']['dist']['beige']}%였습니다. "
                                f"RED 착장 게시물은 brown {f1(rd['color']['dist']['brown'])}%, black {f1(rd['color']['dist']['black'])}%였습니다. MLB 28S 기본 구성의 brown 모델 비중은 {G['axes']['color']['rows'][1]['mlb28']}%입니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "green", "navy", "brown")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "brown", "beige")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("brown", "black")] + [GE(G["axes"]["color"]["rows"][1]["mlb28"], "MLB 28S brown 모델 비중(%)", "axes.color.rows.1.mlb28")]),
    dict(tag="28S 컬러 물량", text=f"28S 컬러 물량은 모델마다 27S 컬러 발주를 다시 나눈 값입니다. 두 해 모두 확인된 컬러 계열은 그 계열 판매율을 지역 평균으로 나눈 값을 27S 컬러 발주에 곱했습니다. "
                                    f"두 해 모두 확인된 계열은 한국 black 하나라, 한국 black 비중은 27S {f1(FPV('KOR','black','pct27'))}%에서 28S {f1(FPV('KOR','black','pct28'))}%로 바뀝니다. 중국은 확인된 계열이 없어 27S 컬러 비중 그대로입니다.",
         ev=[FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)")]),
]
assert G["axes"]["color"]["rows"][1]["value"] == "brown"
top_color = dict(text=f"한국 black 컬러 판매율이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균보다 높았기 때문에, 28S 한국 추천 모델의 black 비중을 27S {f1(FPV('KOR','black','pct27'))}%에서 {f1(FPV('KOR','black','pct28'))}%로 올립니다. "
                      f"brown은 경쟁사({MKC['competitors']['all']['dist']['brown']}%)와 RED({f1(rd['color']['dist']['brown'])}%)에서 많지만 MLB 한국 brown 판매율이 {f1(FV('KOR','brown','st'))}%로 낮아, 기존 모델에 더하지 않고 시장 추가 모델 컬러로만 시험합니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FPR("KOR", "black", "pct27", "27S 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"),
                     E(MKC["competitors"]["all"]["dist"]["brown"], "경쟁사 brown 비중(%)", "calc.color.market.competitors.all.dist.brown"), R("market.red.season.color.dist.brown", "RED brown 비중(%)"), FR("KOR", "brown", "st", "26S 판매율")])

# ── 칸별 순위(라벨값 하나씩 전부) ─────────────────────────────
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else SG[col][t]["name"]))
    regs, ev = [], []
    for r in ("KOR", "CHN"):
        vs = [(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) and (x.get(r) or {}).get("n", 0) >= 3]
        if len(vs) < 2:
            continue
        vs.sort(key=lambda t: -t[1]["st"])
        (v1, a1), (v9, a9) = vs[0], vs[-1]
        lv = [(v, x) for v, x in vs if (x.get("ly_n") or 0) >= 2 and x.get("ly_st") is not None]
        same = ""
        if len(lv) >= 2:
            l1 = max(lv, key=lambda t: t[1]["ly_st"])
            same = (f" 25S 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" 25S 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · 25S 마감 판매율"})
        dom = ""
        domf = lambda x: (x.get("top_pct") or 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
        if domf(a1):
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    if col == "DENIER_YARN":
        regs.append("원사 굵기 칸은 데니어(100d·70D)와 면 번수(40S·32s/2), 원단 이름(Artificial Leather)이 섞여 있어 굵기 순서로 비교하지 않았습니다.")
    if col == "FIBER_CONTENT":
        regs.append("소재 구성 칸은 같은 폴리우레탄 원단도 26S '100% Polyurethane', 27S '60%Polyurethane 40% Polyester'처럼 다르게 적혀, 26S 판정이 27S 모델에 적용되지 않은 값이 있습니다.")
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
NOSZ = [a["lifestyle"] for a in G["adds_nosize"]]
LSK = {"Wellness": "Wellness", "Oldmoney": "Oldmoney", "Sportive": "Sportive", "Street(WOMEN'S)": "Street 여성", "Street(UNISEX)": "Street 공용"}
KEYK = {"mat": "조직", "design": "디자인", "pattern": "패턴", "len": "기장"}
spec_txt = lambda a: " · ".join(f"{KEYK.get(k, k)} {disp(v)}" for k, v in a["spec"].items())
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
ADD_N = sum(a["n"] for a in ADDS)
TRK = sum(a["trial"].get("KOR", {}).get("total", 0) for a in ADDS)
TRC = sum(a["trial"].get("CHN", {}).get("total", 0) for a in ADDS)
add_ev = [E(ADD_N, "시장 추가 모델 수 합계", "gap.adds (합계)"), E(TRK, "시장 추가 한국 시험 물량 합계(pcs)", "gap.adds (합계)"), E(TRC, "시장 추가 중국 시험 물량 합계(pcs)", "gap.adds (합계)"),
          E(len(ADDS), "시장 추가 묶음 수", "gap.adds (센 수)"), E(G["n28_base"], "28S 기본 구성 모델 수", "gap.n28_base")]


def add_line(ls):
    i, a = ADD[ls]
    regs = [f"{RN_[r]} {n0(a['trial'][r]['total'])}pcs" for r in ("KOR", "CHN") if r in a["trial"]]
    return (f"{LSK[ls]}에 {a['fit']} 핏 {a['n']}개({spec_txt(a)}, {', '.join(regs)})",
            [AEV(i, "n", f"{ls} 시장 추가 모델 수")] + [AEV(i, f"trial.{r}.total", f"{ls} {RN_[r]} 시험 물량(pcs)") for r in ("KOR", "CHN") if r in a["trial"]])


add_txt, add_lev = zip(*[add_line(ls) for ls in ADD])
add_lev = [x for l in add_lev for x in l]
isp = ADD["Sportive"][0]
asp = ADDS[isp]

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"두꺼운 원단에 Collar 넥을 단 {HC} 모델의 판매율이 26S {f1(CV('ALL',HC,'st'))}%, 25S 마감 {f1(CV('ALL',HC,'ly_st'))}%로 두 해 모두 JP 평균보다 낮았기 때문에, "
              f"28S에는 27S 발주 모델 {CNT['judged']}개 중 이 조합에만 해당하는 {CNT['cut']}개를 빼고 {CNT['rec']}개를 추천합니다. "
              f"뺀 모델의 27S 발주 중 한국 {n0(mv['KOR']['moved'])}pcs는 한국 {BB} 확대 후보 {mv['KOR']['to_n']}개로 옮기고, 중국 {n0(mv['CHN']['reduce'])}pcs는 받을 모델이 없어 줄여 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs입니다.",
         ev=[CR("ALL", HC, "st", "26S 판매율"), CR("ALL", HC, "ly_st", "25S 마감 판매율")] + CE("judged", "cut", "rec") + mv_ev + qty_ev),
    dict(text=f"종류 {BB}(바시티) 모델의 한국 판매율이 26S {f1(x_bb['st'])}%, 25S 마감 {f1(x_bb['ly_st'])}%로 두 해 모두 한국 평균보다 높았고 {BM} 모델은 26S {f1(SV('TYPE',BM,'KOR','st'))}%, 25S 마감 {f1(SV('TYPE',BM,'KOR','ly_st'))}%로 낮았기 때문에, "
              f"한국 물량은 {BB} 모델부터 늘리고 27S {BM} 모델의 한국 발주 {n0(bm_k27)}pcs는 2027년 4월 한국 판매율로 먼저 점검합니다.",
         ev=[SR("TYPE", BB, "KOR", "st", "26S 판매율"), SR("TYPE", BB, "KOR", "ly_st", "25S 마감 판매율"), SR("TYPE", BM, "KOR", "st", "26S 판매율"), SR("TYPE", BM, "KOR", "ly_st", "25S 마감 판매율"),
             QE(bm27, "KOR", "27S Bomber 모델 한국 발주(pcs)")]),
    top_color,
    dict(text=f"한국 26S 판매율이 {f1(A['KOR'])}%로 25S 마감 {f1(LA['KOR'])}%보다 낮았고 한국 판매 수량도 25S 같은 주보다 {f1(-SUM['KOR']['sale_yoy_same_week_pct'])}% 줄었는데 27S 한국 발주 {n0(mv['KOR']['total27'])}pcs는 26S 한국 입고 {n0(SUMK['stor'])}pcs의 {f1(k_ratio)}배이기 때문에, "
              f"한국 28S 물량은 27S 발주 안에서만 옮기고 리오더는 27S 한국 판매율을 본 뒤 정합니다. 중국 27S 발주 {n0(mv['CHN']['total27'])}pcs는 26S 중국 입고 {n0(SUMC['stor'])}pcs의 {f1(c_ratio)}배이고, 그중 {f1(om_c_pct)}%가 Oldmoney 모델입니다.",
         ev=[avg_ev[1], avg_ev[4], SUMEV[0] | {"abs": True}, R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), E(SUMK["stor"], "26S 한국 입고(pcs)", "pack.internal.summary.KOR.cy.stor"),
             E(k_ratio, "한국 27S 발주 ÷ 26S 한국 입고(배)", "계산"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), E(SUMC["stor"], "26S 중국 입고(pcs)", "pack.internal.summary.CHN.cy.stor"),
             E(c_ratio, "중국 27S 발주 ÷ 26S 중국 입고(배)", "계산"), E(om_c_pct, "중국 27S 발주 중 Oldmoney 모델 비중(%)", "계산: calc.models27 Oldmoney 중국 발주 ÷ plan.moves.CHN.total27")]),
]

p5 = [
    dict(text=f"제외 후보 {CNT['cut']}개({', '.join(nm27(c) for c in cut_codes)})를 28S에서 뺄지 정합니다. {CNT['cut']}개 모두 두꺼운 원단(Heavy)에 {CO_} 넥을 단 모델이고, 27S 발주는 중국 {n0(mv['CHN']['cut_qty'])}pcs, 한국 {n0(mv['KOR']['cut_qty'])}pcs입니다. "
              f"같은 디자인을 남기려면 넥을 Baseball Rib으로 바꾸거나 가벼운 원단으로 다시 기획하는 안을 함께 봅니다.",
         ev=CE("cut") + [R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)"), R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)")]),
    dict(text=f"27S Oldmoney 모델은 {CNT['om27']}개로 26S {CNT['om26']}개보다 크게 늘었고, 핏을 합친 Oldmoney 27S 발주는 필요 물량의 {f1(LSS['Oldmoney']['ratio'])}배입니다. 26S Oldmoney 판매율은 모노그램 저지 JQD 모델 {om_mono['n']}개({f1(om_mono['st'])}%)가 끌어올린 값이고, "
              f"나머지 Oldmoney 모델은 {f1(om_rest['st'])}%였습니다. 2027년 4월 27S 중국 판매율에서 판매 이력이 없는 Oldmoney × Semi Over 모델이 중국 평균보다 낮으면 28S 중국 물량을 줄일지 정합니다.",
         ev=CE("om27", "om26") + [LSSE("Oldmoney", "ratio", "27S 발주 ÷ 필요 물량(배)"), AE("om_mono", "n", "모델 수"), AE("om_mono", "st", "판매율"), AE("om_rest", "st", "판매율")]),
    dict(text=f"한국 {BB} 확대 후보 {CNT['up']}개의 물량을 늘려 한국 {n0(mv['KOR']['moved'])}pcs를 옮겼습니다. 그런데 네이버 '바시티자켓' 검색량은 25S 같은 기간보다 {f1(-NV['바시티자켓'][1]['yoy'])}%, '야구점퍼'는 {f1(-NV['야구점퍼'][1]['yoy'])}% 줄었습니다. "
              f"2027년 4월 27S 한국 판매율에서 이 모델들이 한국 평균보다 낮으면 28S 한국 물량을 27S 발주로 되돌립니다.",
         ev=CE("up") + [R("plan.moves.KOR.moved", "한국 확대 후보로 옮긴 물량(pcs)"), NVE("바시티자켓", "yoy", "전년 대비(%)") | {"abs": True}, NVE("야구점퍼", "yoy", "전년 대비(%)") | {"abs": True}]),
    dict(text=f"28S에 남는 신세틱 레더 모델 {CNT['lea28']}개({', '.join(nm27(m['code']) for m in lea28)})는 모두 중국에만 발주했고, 26S 페이크 레더 모델의 판매율은 {f1(lea26['st'])}%였습니다. "
              f"인스타·RED에서는 레더 점퍼가 많지만 티몰 가죽·PU 점퍼의 상품당 판매량은 평균 100 대비 {TK['가죽']['per_vs_all']}이었습니다. 2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 28S에서 뺄지 정합니다.",
         ev=CE("lea28") + [AE("lea26", "st", "판매율"), TE("가죽", "per_vs_all", "상품당 판매량(전체 평균 100)"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")]),
    dict(text=f"시장에서 많은 면 우븐 Zip-front·Blouson Jacket이 MLB 28S 기본 구성에는 없어, 다섯 라이프스타일 묶음에 시장 추가 모델 {ADD_N}개를 시험 물량으로 넣을지 정합니다. "
              f"{'; '.join(add_txt)}입니다. 시험 물량은 같은 라이프스타일 26S 모델의 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 상한입니다. "
              f"다만 Sportive 참고 모델 {nm26(asp['ref']['part'])}은 판매율 {f1(asp['ref']['st'])}%의 나일론 바시티 점퍼라 시험 모델과 사양이 하나도 같지 않아, Sportive 시험 물량은 상한보다 적게 시작할지 함께 봅니다.",
         ev=add_ev + add_lev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), AEV(isp, "ref.st", "Sportive 참고 모델 26S 판매율")]),
    dict(text=f"27S 신세틱 레더 모델의 소재 구성은 '60%Polyurethane 40% Polyester'로 적혀 26S '100% Polyurethane'과 이름이 다르고, 조직 칸에는 KNIT가 들어 있습니다. 원사 굵기 칸에도 데니어·면 번수·원단 이름이 섞여 있습니다. "
              f"28S 작업지시서에서 소재 구성·조직·원사 굵기 표기를 26S 라벨과 같은 방식으로 맞출지 정합니다.",
         ev=[], nocheck=True),
    dict(text=f"2027년 4월 27S 판매율로는 26S에 없던 Semi Over·Comfortable 핏 모델, 여성 모델 {CNT['wm27']}개, Harrington 모델, Oldmoney 나일론 봄버 모델을 확인합니다.", ev=CE("wm27")),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다. 같은 쪽인지 여부만 보므로, 25S 마감 차이가 작아도 '확실'이 될 수 있습니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "라이프스타일·핏·기장·성별 · 모노그램·레더: 라벨 판정 칸이 아니라서 자료 묶음 축 표의 판매율을 읽거나, 팩 스타일 표의 입고와 판매를 상품명으로 묶어 더했습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 라벨값에만 해당하면 확대 후보, 낮은 단독 값에만 해당하면 유지(판단 보류), 높은 값과 낮은 값을 함께 가지면 근거 없음입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양과 받을 모델이 없는 지역의 물량은 줄입니다.",
         "라이프스타일 물량 비교: 26S Mega Over가 27S Over·Semi Over로 바뀌어, 큰 전략 물량 표의 핏 칸을 라이프스타일마다 합쳐 '27S 발주 ÷ 필요 물량'을 다시 계산했습니다."]
gaps = [f"조합(칸 2·3개)은 두 해 모두 확인된 것이 {HC} 하나였고 중국은 없었습니다. 이 조합의 25S 마감 판매율은 평균보다 전체 {f1(-CV('ALL',HC,'ly_diff'))}%p, 한국 {f1(-CV('KOR',HC,'ly_diff'))}%p 낮은 데 그칩니다.",
        "라벨 판정 칸에는 라이프스타일·핏·기장이 들어 있지 않아 자료 묶음 축 표의 판매율로 따로 봤습니다.",
        "칸 안 사양 비교는 기준을 넘는 결과가 없어, 라이프스타일 × 핏은 큰 전략 물량 표(필요 물량 대비 27S 발주)로 봤습니다. 26S Mega Over와 27S Over·Semi Over는 이름이 달라 라이프스타일 단위로 합쳤습니다.",
        f"27S에 새로 들어간 Semi Over 모델 {CNT['so27']}개, Comfortable 모델 {CNT['cf27']}개, Harrington 모델, 여성 모델 대부분은 26S 판매가 없어 판정 근거가 라벨값 하나뿐이거나 없습니다.",
        "27S 신세틱 레더 모델의 소재 구성 값은 26S 값과 이름이 달라 소재 판정을 받지 않았고, 조직 칸에는 KNIT가 적혀 있습니다. 원사 굵기 칸은 데니어·면 번수·원단 이름이 섞여 있습니다. 25S 기장 칸은 모두 TBA입니다.",
        "중국 매장 조사(VOC) 자료에 점퍼가 없고, MLB 한국 고객 후기 자료도 없어 무신사 경쟁 상품 후기로 대신했습니다. 시장 넥 라벨이 없어 넥은 시장과 비교하지 않았습니다.",
        f"티몰 묶음은 계산 파일에 없어 상품 파일에서 직접 셌고, 트렌치·패딩 {TM_EX}개는 점퍼가 아니라 뺐습니다. 티몰 상위 상품의 {f1(TK['가을']['n_pct'])}%는 2026년 가을 신상입니다.",
        f"무신사 랭킹은 26S 판매 기간 중 8/6~8/27 4주만 반영됐고, RED 26S 게시물은 8/3~8/31 {rd['posts']}건이며, 경쟁사 카탈로그는 지금(2026년 11월) 파는 상품입니다. 리드타임 주수({G['lead_weeks']}주)는 임시값입니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"두꺼운 원단에 Collar 넥을 단 {HC} 모델의 판매율이 26S·25S 마감 두 해 모두 JP 평균보다 낮았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개 중 이 조합 모델 {CNT['cut']}개를 빼고 {CNT['rec']}개를 추천합니다.",
    f"· 물량 — 한국은 {n0(mv['KOR']['moved'])}pcs를 {BB} 확대 후보 {CNT['up']}개로 옮겨 {n0(TOTK)}pcs를 유지하고, 중국은 받을 모델이 없어 {n0(mv['CHN']['reduce'])}pcs를 줄여 {n0(TOTC)}pcs입니다.",
    f"· 종류 — 한국 판매율은 {BB}가 두 해 모두 높고 {BM}가 두 해 모두 낮아, 27S {BM} 모델의 한국 발주 {n0(bm_k27)}pcs를 2027년 4월 먼저 점검합니다.",
    f"· 구성 — 27S Oldmoney 모델은 26S {CNT['om26']}개에서 {CNT['om27']}개로 늘었고, 핏을 합친 Oldmoney 27S 발주는 필요 물량의 {f1(LSS['Oldmoney']['ratio'])}배입니다.",
    f"· 시장 — 경쟁사·인스타·RED에서 많은 면 우븐 Zip-front Jacket이 MLB 28S 기본 구성에 없어, 다섯 라이프스타일 묶음에 {ADD_N}개를 시험 물량으로 추가합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "cut", "rec", "up", "om26", "om27") + mv_ev + qty_ev + [QE(bm27, "KOR", "27S Bomber 모델 한국 발주(pcs)"), LSSE("Oldmoney", "ratio", "27S 발주 ÷ 필요 물량(배)"), add_ev[0]])

# 라벨값 이름에 든 숫자(100d·70D·40S·100% Nylon·60%Polyurethane 등)를 근거 숫자로 붙인다 — 숫자 검사기가 라벨값 이름 속 숫자를 근거 없는 숫자로 보지 않게
LBL_RX = [r"(\d+)[Dd]\b", r"(\d+(?:\.\d+)?)% ?(?:Nylon|Spandex|Polyester|Poly|Cotton|Polyurethane)", r"(\d+)[Ss]\b", r"(\d+)[Ss]/2", r"/(\d)\b"]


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
cut_note = dict(text=f"27S 모델 {CNT['cut']}개({', '.join(nm27(c) for c in cut_codes)})는 발주한 모든 지역에서 판매율이 낮은 조합({HC})에만 해당해 28S 추천에서 뺐습니다. "
                     f"{CNT['cut']}개 중 {CNT['cut_chn']}개는 중국에만 발주한 모델이고, 뺀 모델의 27S 발주는 한국 {n0(mv['KOR']['cut_qty'])}pcs, 중국 {n0(mv['CHN']['cut_qty'])}pcs입니다.",
                ev=CE("cut", "cut_chn") + [R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주(pcs)"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주(pcs)")])

out = dict(stem=STEM, title="JP 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21", top1_label="종류",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"제외 후보 {CNT['cut']}개를 28S에서 뺄까, 넥·원단을 바꿔 남길까?", options=["28S에서 뺍니다", "넥을 Baseball Rib으로 바꾸거나 가벼운 원단으로 바꿔 남깁니다"], recommend="28S에서 뺍니다", why=p5[0]["text"]),
               dict(question="28S 점퍼에 brown 컬러를 추가할까?", options=["시장 추가 모델 컬러로만 테스트해 봅니다", "기존 모델에 brown 컬러를 추가해 테스트해 봅니다", "넣지 않습니다"],
                    recommend="시장 추가 모델 컬러로만 테스트해 봅니다", why=top_color["text"]),
           ],
           cut_note=cut_note)
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "tmall", len(TMR), "ex", TM_EX, "LSS", LSS, "adds", [(a["lifestyle"], a["n"], a["trial"]) for a in ADDS], "nosize", NOSZ, "BIG", BIG["code"])
