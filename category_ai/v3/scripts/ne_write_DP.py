"""12/21 새 판 DP_28S(데님 팬츠·진바지) 원고 — ne_write_WP.py · ne_write_WS.py 와 같은 틀·출력 형식.
숫자는 review/new/DP_28S_calc.json · 팩(packs/DP_28S.json) · research/ne/gap_DP_28S.json · research/ne/tmall_DP_26S_products.json ·
research/ne/color27_DP.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
DP 사정
  - 26S 모델 24개 · 25S 21개 · 27S 25개. 26S DP 판매율 64.3%(한국 46.2, 중국 66.9), 25S 마감 63.6%(한국 56.2, 중국 64.8). 한국이 25S보다 10%p 떨어졌다.
  - 조합(2·3개)은 전체·한국·중국 모두 0개. 두 해 확인('확실') 라벨값은 한국 워싱 Lv4: Heavy Wash(PP+Brush) 하나(26S 52.8% · 25S 마감 61.8%).
    → 27S 판정: 확대 후보 8개(한국에 발주한 모델 8개 전부, 모두 Heavy Wash) · 유지(판단 보류) 7개(Heavy Wash인데 중국에만 발주) · 근거 없음 10개(Heavy Wash 아님, 모두 중국만).
    제외 후보가 없어 옮길 물량이 없다 → 28S 물량 = 27S 발주(한국 4,650 · 중국 61,812). '확대 후보'는 리오더 순서로만 쓴다.
  - 26S에만 높았던 값: 그래픽 Megagram(26S 77.8%)·Allover Print·Monogram Aop, 혼용 C/sp. 25S는 그래픽 칸이 모두 TBA라 상품명(메가그램·모노그램)으로 세면 25S 마감은 평균과 같다 → 26S만.
  - 남성 모델은 두 해 모두 낮다(상품명 '남성'). 27S 남성 모델은 1개.
  - 라이프스타일 × 핏(팩 scale 칸): 27S Street × Bermuda 중국 발주 8,307pcs = 26S 판매 기준 필요 물량의 3.34배(26S 중국 판매율 56.5%로 낮음).
    26S Oldmoney × Wide(텐셀 와이드, 한국 83.2%·중국 73.1%)는 27S 발주 0 → 시장 추가 Oldmoney × Straight 1개(gap)와 같은 방향.
  - 라벨 칸의 이상한 값: 27S 그래픽 세부(GRAPHIC_DETAIL) 칸은 '베이직 텐셀'처럼 로고가 작은 모델에도 Allover Print가 적혀 있다(26S Allover Print는 모두 메가그램·모노그램).
    원사 굵기(DENIER_YARN) 칸은 '8*10'처럼 경사·위사 번수를 곱하기로 적은 값과 복합 표기가 섞여 굵기 순서 비교가 안 된다. 27S 기장 칸은 Full, 26S는 Long.
  - 컬러: 26S 주력 Indigo(색상 코드 INS)가 컬러 계열 계산에서 navy로 묶이고, 27S Dark Indigo·Dark Blue는 blue로 묶인다 → 'navy가 사라짐'은 색 이름 차이라 그대로 쓰지 않는다.
    27S는 black 발주 0, 시장(경쟁사·RED)은 black 14~16%. 중국 VOC(매장 조사) 자료 없음.
  - 시장 차이(gap)는 12/21 ne_market_gap DP 대응(시장 디자인 jeans 100%·조직 denim 100%라 비교 제외, 핏·기장·패턴만)으로 다시 계산했다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_DP.py  →  analysis/new/DP_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DP_28S", "DP"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
COL27 = json.loads((ROOT / f"research/ne/color27_{ITEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
LYL = PK["internal"]["styles"]["ly_all"]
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


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"


def NN(*names):
    """상품명 속 숫자(6부·3.5부)가 숫자 검사에 걸리지 않게 근거로 둔다."""
    out = []
    for s in names:
        for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", re.sub(r"[0-9][A-Z]{4}[0-9A-Z]{4}", " ", s)):
            out.append(E(float(x) if "." in x else int(x), f"상품명 속 숫자({x})", "상품명"))
    return out


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{O['singles'][col][val]['name']} · {RN_[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


def SN(col, val):
    return R(f"own.singles.{col}.{val}.ny_n", f"{O['singles'][col][val]['name']} · 27S 발주 모델 수")


# ── 팩 축(라이프스타일·핏·성별·워싱) 값 ─────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# ── 팩 스타일 표 합산(라벨 판정 밖: 상품명 묶음 · 25S 워싱) ──────────
def agg(rows, flt, ly=False):
    s = dict(n=0, stor=0.0, sale=0.0, KORs=0.0, KORa=0.0, CHNs=0.0, CHNa=0.0)
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
    for x in rows:
        if not flt(x):
            continue
        s["n"] += 1
        s["stor"] += x.get(fs) or 0
        s["sale"] += x.get(fa) or 0
        for r in ("KOR", "CHN"):
            g = (x.get("reg") or {}).get(r) or {}
            s[r + "s"] += g.get(fs) or 0
            s[r + "a"] += g.get(fa) or 0
    st = lambda a, b: round(a * 100 / b, 1) if b else None
    return dict(n=s["n"], st=st(s["sale"], s["stor"]), KOR=st(s["KORa"], s["KORs"]), CHN=st(s["CHNa"], s["CHNs"]), stor=round(s["stor"]))


lab = lambda x, k: (x.get("labels") or {}).get(k)
nmx = lambda x: x.get("prdt_nm") or ""
AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


is_logo = lambda x: bool(re.search("메가그램|모노그램", nmx(x)))
lg26 = A_("lg26", "26S 상품명 메가그램·모노그램 모델", is_logo)
lg25 = A_("lg25", "25S 상품명 메가그램·모노그램 모델", is_logo, ly=True)
men26 = A_("men26", "26S 상품명 남성 모델", lambda x: "남성" in nmx(x))
men25 = A_("men25", "25S 상품명 남성 모델", lambda x: "남성" in nmx(x), ly=True)
bs26 = A_("bs26", "26S 상품명 베이직 모델", lambda x: "베이직" in nmx(x))
bs25 = A_("bs25", "25S 상품명 베이직 모델", lambda x: "베이직" in nmx(x), ly=True)
mw25 = A_("mw25", "25S 워싱 Lv2: Mid Wash(Bleach)", lambda x: lab(x, "WASHED") == "Lv2: Mid Wash(Bleach)", ly=True)
gd25 = A_("gd25", "25S 워싱 Lv3: Garment Dyeing", lambda x: lab(x, "WASHED") == "Lv3: Garment Dyeing", ly=True)
hw25 = A_("hw25", "25S 워싱 Lv4: Heavy Wash(PP+Brush)", lambda x: lab(x, "WASHED") == "Lv4: Heavy Wash(PP+Brush)", ly=True)

NYE = lambda v, label: E(v, label, "pack.internal.styles.ny_all (센 수)")
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")

WM = "WOMEN'S"
HW, VW, GD, MW = "Lv4: Heavy Wash(PP+Brush)", "Lv5: Vintage Wash(PP+Brush+Damage)", "Lv3: Garment Dyeing", "Lv2: Mid Wash(Bleach)"
wash27 = Counter(m["labels"].get("WASHED") for m in M)
gd_m = [m for m in M if m["labels"].get("WASHED") == GD]
mw_m = [m for m in M if m["labels"].get("WASHED") == MW]
logo27 = [m for m in M if re.search("메가그램|모노그램", m["name"])]
tencel27 = [m for m in M if m["labels"].get("FABRIC_BLEND") == "C/T"]
men27 = [m for m in M if "남성" in m["name"]]
bm_m = [m for m in M if m["fit"] == "Bermuda"]
st_bm = [m for m in bm_m if m["lifestyle"] == "Street"]

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "DP 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "DP 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "kor_models": sum(1 for m in M if m["ord_kor"] > 0), "hw27": wash27.get(HW, 0), "gd27": len(gd_m), "mw27": len(mw_m), "vw27": wash27.get(VW, 0),
       "logo27": len(logo27), "tencel27": len(tencel27), "men27": len(men27), "bm27": len(bm_m), "st_bm27": len(st_bm),
       "up_cn": sum(1 for m in up_m if m["ord_chn"] > 0), "nob_logo": sum(1 for m in nob_m if m in logo27)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "kor_models": "27S 한국 발주 모델 수", "hw27": "27S Heavy Wash 모델 수",
      "gd27": "27S Garment Dyeing 모델 수", "mw27": "27S Mid Wash 모델 수", "vw27": "27S Vintage Wash 모델 수", "logo27": "27S 상품명 메가그램·모노그램 모델 수",
      "tencel27": "27S 혼용 C/T(텐셀) 모델 수", "men27": "27S 상품명 남성 모델 수", "bm27": "27S Bermuda 핏 모델 수", "st_bm27": "27S Street × Bermuda 모델 수",
      "up_cn": "확대 후보 중 중국에도 발주한 모델 수", "nob_logo": "근거 없음 중 메가그램·모노그램 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
SUMK, SUMC = PK["internal"]["summary"]["KOR"]["cy"], PK["internal"]["summary"]["CHN"]["cy"]
kor_dn = (1 - mv["KOR"]["total27"] / SUMK["stor"]) * 100
chn_up = (mv["CHN"]["total27"] / SUMC["stor"] - 1) * 100
nob_cq, hold_cq, logo_cq = q(nob_m, "CHN"), q(hold_m, "CHN"), q(logo27, "CHN")

# 라이프스타일 × 핏 칸(팩 scale)
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
CRG = lambda ls, ft, r, field, label: E(CELLS[ci(ls, ft)]["reg"][r][field], f"{ls} × {ft} · {RN_[r]} {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.reg.{r}.{field}")
CV_ = lambda ls, ft, r, field: CELLS[ci(ls, ft)]["reg"][r][field]
bm_row, cw_row = CELLS[ci("Street", "Bermuda")], CELLS[ci("Street", "Curved Wide")]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 데님 팬츠(DP) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"한국 판매율은 25S 마감보다 {f1(LA['KOR'] - A['KOR'])}%p 떨어졌고, 중국 판매율은 {f1(A['CHN'] - LA['CHN'])}%p 올랐습니다. 26S 모델은 {O['n26']}개, 25S 모델은 {O['n25']}개, 27S 발주 모델은 {O['n27']}개입니다. "
                     f"라벨 판정에는 그래픽 세부, 그래픽 종류, 혼용, 원사 굵기, 워싱 {len(O['cols'])}개 컬럼을 썼고, 25S 그래픽 종류 칸이 비어 있어 메가그램·모노그램과 남성 모델은 상품명으로 따로 셌습니다.",
                ev=avg_ev + [E(round(LA['KOR'] - A['KOR'], 1), "한국 25S 마감 − 26S 판매율(%p)", "계산: own.ly_avg.KOR − own.avg.KOR"), E(round(A['CHN'] - LA['CHN'], 1), "중국 26S − 25S 마감 판매율(%p)", "계산"),
                             R("own.n26", "26S DP 모델 수"), R("own.n25", "25S DP 모델 수"), R("own.n27", "27S DP 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "DP는 이 기준을 넘는 조합이 전체·한국·중국 모두 없어, 라벨값 하나의 결과와 상품명 묶음으로 판단했습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="워싱 · 한국 두 해 확인", text=f"워싱 {HW} 모델의 한국 판매율은 26S {f1(SV('WASHED',HW,'KOR','st'))}%(모델 {SV('WASHED',HW,'KOR','n')}개), 25S 마감 {f1(SV('WASHED',HW,'KOR','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(A['KOR'])}%, 25S {f1(LA['KOR'])}%)보다 높았습니다. "
                                      f"입고가 가장 많은 모델을 빼도 한국 26S 판매율은 {f1(SV('WASHED',HW,'KOR','ex_top_st'))}%입니다. 중국 판매율은 26S {f1(SV('WASHED',HW,'CHN','st'))}%로 중국 평균과 {f1(SV('WASHED',HW,'CHN','diff'))}%p 차이라 높다고 보지 않았습니다. "
                                      f"27S 발주 모델 {CNT['n27']}개 중 {HW} 모델은 {CNT['hw27']}개입니다.",
         ev=[SR("WASHED", HW, "KOR", "st", "26S 판매율"), SR("WASHED", HW, "KOR", "n", "26S 모델 수"), SR("WASHED", HW, "KOR", "ly_st", "25S 마감 판매율"), avg_ev[1], avg_ev[4],
             SR("WASHED", HW, "KOR", "ex_top_st", "입고 1위 뺀 판매율"), SR("WASHED", HW, "CHN", "st", "26S 판매율"), SR("WASHED", HW, "CHN", "diff", "중국 평균과 차이(%p)")] + CE("n27", "hw27")),
    dict(tag="그래픽 · 26S만 높음", text=f"그래픽 종류 Megagram 모델 {SV('GRAPHIC','Megagram','ALL','n')}개의 26S 판매율은 {f1(SV('GRAPHIC','Megagram','ALL','st'))}%, 중국 {f1(SV('GRAPHIC','Megagram','CHN','st'))}%로 DP 평균보다 높았고, 그래픽 세부 Allover Print 모델 {SV('GRAPHIC_DETAIL','Allover Print','ALL','n')}개도 {f1(SV('GRAPHIC_DETAIL','Allover Print','ALL','st'))}%였습니다. "
                                    f"25S는 그래픽 종류 칸이 모두 비어 있어, 상품명에 메가그램·모노그램이 들어간 모델로 다시 셌습니다. 이 모델의 판매율은 26S {f1(lg26['st'])}%(모델 {lg26['n']}개)였지만 25S 마감은 {f1(lg25['st'])}%(모델 {lg25['n']}개)로 25S 평균 {f1(LA['ALL'])}%와 비슷했습니다. "
                                    f"그래서 메가그램·모노그램 패턴은 26S에만 높았던 값으로 봅니다. 27S에는 상품명 메가그램·모노그램 모델이 {CNT['logo27']}개 있고, 중국 27S 발주 {n0(logo_cq)}pcs가 이 모델들에 실려 있습니다.",
         ev=[SR("GRAPHIC", "Megagram", "ALL", "n", "26S 모델 수"), SR("GRAPHIC", "Megagram", "ALL", "st", "26S 판매율"), SR("GRAPHIC", "Megagram", "CHN", "st", "26S 판매율"),
             SR("GRAPHIC_DETAIL", "Allover Print", "ALL", "n", "26S 모델 수"), SR("GRAPHIC_DETAIL", "Allover Print", "ALL", "st", "26S 판매율"),
             AE("lg26", "st", "판매율"), AE("lg26", "n", "모델 수"), AE("lg25", "st", "마감 판매율"), AE("lg25", "n", "모델 수"), avg_ev[3], QE(logo27, "CHN", "27S 메가그램·모노그램 모델 중국 발주(pcs)")] + CE("logo27")),
    dict(tag="그래픽 · 26S만 낮음", text=f"그래픽 종류 Small & Medium Logo 모델 {SV('GRAPHIC','Small & Medium Logo','ALL','n')}개의 26S 판매율은 {f1(SV('GRAPHIC','Small & Medium Logo','ALL','st'))}%, 중국 {f1(SV('GRAPHIC','Small & Medium Logo','CHN','st'))}%로 DP 평균보다 낮았습니다. "
                                    f"상품명에 '베이직'이 들어간 모델도 26S {f1(bs26['st'])}%(모델 {bs26['n']}개), 25S 마감 {f1(bs25['st'])}%(모델 {bs25['n']}개)로 두 해 모두 평균보다 낮았습니다. "
                                    f"다만 한국에서는 Small & Medium Logo 모델 판매율이 {f1(SV('GRAPHIC','Small & Medium Logo','KOR','st'))}%로 한국 평균과 비슷했습니다. 27S에도 이 그래픽 종류 모델이 {O['singles']['GRAPHIC']['Small & Medium Logo']['ny_n']}개 있습니다.",
         ev=[SR("GRAPHIC", "Small & Medium Logo", "ALL", "n", "26S 모델 수"), SR("GRAPHIC", "Small & Medium Logo", "ALL", "st", "26S 판매율"), SR("GRAPHIC", "Small & Medium Logo", "CHN", "st", "26S 판매율"),
             AE("bs26", "st", "판매율"), AE("bs26", "n", "모델 수"), AE("bs25", "st", "마감 판매율"), AE("bs25", "n", "모델 수"), SR("GRAPHIC", "Small & Medium Logo", "KOR", "st", "26S 판매율"),
             SN("GRAPHIC", "Small & Medium Logo")]),
    dict(tag="혼용 · 26S만", text=f"혼용 C/sp(면·스판) 모델 {SV('FABRIC_BLEND','C/sp','ALL','n')}개의 26S 판매율은 {f1(SV('FABRIC_BLEND','C/sp','ALL','st'))}%, 중국 {f1(SV('FABRIC_BLEND','C/sp','CHN','st'))}%로 높았지만, 27S 발주에는 C/sp 모델이 없습니다. "
                                f"혼용 C/T(면·텐셀) 모델은 26S {AXV('FABRIC_BLEND','C/T','cy_n')}개뿐이었고 판매율은 {f1(AXV('FABRIC_BLEND','C/T','cy_st'))}%였는데, 27S에는 {CNT['tencel27']}개로 늘었습니다. "
                                f"C100 모델 {SV('FABRIC_BLEND','C100','ALL','n')}개의 26S 판매율은 {f1(SV('FABRIC_BLEND','C100','ALL','st'))}%로 평균과 비슷했습니다.",
         ev=[SR("FABRIC_BLEND", "C/sp", "ALL", "n", "26S 모델 수"), SR("FABRIC_BLEND", "C/sp", "ALL", "st", "26S 판매율"), SR("FABRIC_BLEND", "C/sp", "CHN", "st", "26S 판매율"),
             AX("FABRIC_BLEND", "C/T", "cy_n", "26S 모델 수"), AX("FABRIC_BLEND", "C/T", "cy_st", "26S 판매율"), SR("FABRIC_BLEND", "C100", "ALL", "n", "26S 모델 수"),
             SR("FABRIC_BLEND", "C100", "ALL", "st", "26S 판매율")] + CE("tencel27")),
    dict(tag="핏 · 26S", text=f"Wide 핏 모델 {AXV('FIT_INFO1','Wide','cy_n')}개의 26S 판매율은 {f1(AXV('FIT_INFO1','Wide','cy_st'))}%(한국 {f1(AXV('FIT_INFO1','Wide','kor_st'))}%, 중국 {f1(AXV('FIT_INFO1','Wide','chn_st'))}%)로 가장 높은 축이었고, "
                            f"Curved Wide 모델 {AXV('FIT_INFO1','Curved Wide','cy_n')}개는 전체 {f1(AXV('FIT_INFO1','Curved Wide','cy_st'))}%였지만 한국 판매율이 {f1(AXV('FIT_INFO1','Curved Wide','kor_st'))}%로 한국 평균보다 크게 낮았습니다. "
                            f"Straight 모델 {AXV('FIT_INFO1','Straight','cy_n')}개는 {f1(AXV('FIT_INFO1','Straight','cy_st'))}%, Balloon 모델 {AXV('FIT_INFO1','Balloon','cy_n')}개는 {f1(AXV('FIT_INFO1','Balloon','cy_st'))}%였습니다. "
                            f"27S 발주는 Curved Wide 모델이 {AXV('FIT_INFO1','Curved Wide','ny_n')}개로 가장 많고, Wide는 {AXV('FIT_INFO1','Wide','ny_n')}개, Bermuda는 {AXV('FIT_INFO1','Bermuda','ny_n')}개입니다.",
         ev=[AX("FIT_INFO1", "Wide", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "Wide", "cy_st", "26S 판매율"), AX("FIT_INFO1", "Wide", "kor_st", "한국 26S 판매율"), AX("FIT_INFO1", "Wide", "chn_st", "중국 26S 판매율"),
             AX("FIT_INFO1", "Curved Wide", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "Curved Wide", "cy_st", "26S 판매율"), AX("FIT_INFO1", "Curved Wide", "kor_st", "한국 26S 판매율"),
             AX("FIT_INFO1", "Straight", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "Straight", "cy_st", "26S 판매율"), AX("FIT_INFO1", "Balloon", "cy_n", "26S 모델 수"), AX("FIT_INFO1", "Balloon", "cy_st", "26S 판매율"),
             AX("FIT_INFO1", "Curved Wide", "ny_n", "27S 모델 수"), AX("FIT_INFO1", "Wide", "ny_n", "27S 모델 수"), AX("FIT_INFO1", "Bermuda", "ny_n", "27S 모델 수")]),
    dict(tag="성별 · 두 해 낮음", text=f"상품명에 '남성'이 들어간 모델의 판매율은 26S {f1(men26['st'])}%(모델 {men26['n']}개), 25S 마감 {f1(men25['st'])}%(모델 {men25['n']}개)로 두 해 모두 DP 평균보다 낮았습니다. "
                                  f"WOMEN'S 모델 {AXV('gender',WM,'cy_n')}개의 26S 판매율은 {f1(AXV('gender',WM,'cy_st'))}%였습니다. 27S 발주에는 남성 모델이 {CNT['men27']}개만 남았습니다.",
         ev=[AE("men26", "st", "판매율"), AE("men26", "n", "모델 수"), AE("men25", "st", "마감 판매율"), AE("men25", "n", "모델 수"), AX("gender", "WOMEN'S", "cy_n", "26S 모델 수"),
             AX("gender", "WOMEN'S", "cy_st", "26S 판매율")] + CE("men27")),
]

combos, effects = [], []

SCW = "Street × Curved Wide"
scw = O["cells"][SCW]
spec_lg = next(x for x in scw["spec"] if x["val"] == "Megagram" and x["region"] == "ALL")
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. {SCW} 모델 {scw['n']}개의 26S 판매율은 전체 {f1(scw['st']['ALL'])}%, 한국 {f1(scw['st']['KOR'])}%, 중국 {f1(scw['st']['CHN'])}%였고, 이 칸 안에서 Megagram 모델 {spec_lg['n']}개는 {f1(spec_lg['st'])}%였습니다. "
                       f"Street × Bermuda의 27S 중국 발주는 {n0(CV_('Street','Bermuda','CHN','ord'))}pcs로 26S 중국 입고 {n0(CV_('Street','Bermuda','CHN','stor'))}pcs보다 많아, 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량의 {bm_row['ord_vs_demand']}배입니다. "
                       f"26S Street × Bermuda의 중국 판매율은 {f1(CV_('Street','Bermuda','CHN','st'))}%였습니다. 반대로 26S Oldmoney × Wide는 한국 {f1(CV_('Oldmoney','Wide','KOR','st'))}%, 중국 {f1(CV_('Oldmoney','Wide','CHN','st'))}%로 높았지만 27S 발주가 없습니다.",
                  ev=[R(f"own.cells.{SCW}.n", f"{SCW} 26S 모델 수"), R(f"own.cells.{SCW}.st.ALL", f"{SCW} 전체 26S 판매율"), R(f"own.cells.{SCW}.st.KOR", f"{SCW} 한국 26S 판매율"), R(f"own.cells.{SCW}.st.CHN", f"{SCW} 중국 26S 판매율"),
                      E(spec_lg["n"], f"{SCW} 안 Megagram 모델 수", "calc.own.cells.spec"), E(spec_lg["st"], f"{SCW} 안 Megagram 판매율", "calc.own.cells.spec"),
                      CRG("Street", "Bermuda", "CHN", "ord", "27S 발주(pcs)"), CRG("Street", "Bermuda", "CHN", "stor", "26S 입고(pcs)"), CELL("Street", "Bermuda", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CRG("Street", "Bermuda", "CHN", "st", "26S 판매율"), CRG("Oldmoney", "Wide", "KOR", "st", "26S 판매율"), CRG("Oldmoney", "Wide", "CHN", "st", "26S 판매율")])

# ── PART 2 시장 ──────────────────────────────────────────────────
_tf = ROOT / "research/ne" / f"tmall_{ITEM}_26S_products.json"
TMR = [r for r in json.loads(_tf.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"여성": r"女", "와이드": r"阔腿", "스트레이트": r"直筒", "배럴": r"弯刀|香蕉|桶", "플레어": r"喇叭|微喇", "반바지": r"短裤", "버뮤다": r"五分|中裤",
       "프린트": r"印花|满印|老花|字母|图案", "데미지": r"破洞|毛边", "워싱": r"水洗|做旧", "텐셀": r"天丝|莱赛尔", "블랙": r"黑"}
TM = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TM[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round(qq / len(mm_) / TM_PER * 100) if mm_ else None)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
tm1 = TOPS[0]                                                      # UR 라이오셀 와이드 데님
tm_fl = next(r for r in TOPS if re.search(TKW["플레어"], r["product_name"]) and r["brand"] != tm1["brand"])
TMREF = "research/ne/tmall_DP_26S_products.json (상품명 키워드, MLB 제외)"
TE = lambda k, f, lb: E(TM[k][f], f"티몰 {k} · {lb}", TMREF)
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])

mu = MK["musinsa"]
ig = MK["insta"]
br = MK["brands"]
rd = MK["red"]["season"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
CW_ = PK["market"]["competitors"]["all_product_weighted"]
CWF = CW_["fit"]["dist"]
MKC = C["color"]["market"]
gp = {r["value"]: r for r in G["axes"]["pattern"]["rows"]}
gf = {r["value"]: r for r in G["axes"]["fit"]["rows"]}
GE = lambda v, label, path: E(v, label, "gap." + path)
mu_wash = mu["kw"]["워싱(워싱·피그먼트)"]

p2 = [
    dict(src="티몰", title="중국 티몰은 플레어·텐셀(라이오셀) 데님의 상품당 판매량이 평균보다 많았고, 스트레이트·버뮤다·프린트 데님은 적었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 데님 팬츠 신상 판매량 상위 {n0(len(TMR))}개(MLB 제외)를 상품명 키워드로 나눴습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"텐셀·라이오셀(天丝·莱赛尔) {TM['텐셀']['per_vs_all']}, 데미지(破洞) {TM['데미지']['per_vs_all']}, 플레어(喇叭) {TM['플레어']['per_vs_all']}, 와이드(阔腿) {TM['와이드']['per_vs_all']}, 배럴(弯刀·香蕉) {TM['배럴']['per_vs_all']}였고, "
             f"스트레이트(直筒) {TM['스트레이트']['per_vs_all']}, 프린트(印花·老花) {TM['프린트']['per_vs_all']}, 버뮤다(五分·中裤) {TM['버뮤다']['per_vs_all']}로 평균보다 적었습니다. "
             f"가장 많이 팔린 상품은 {tm1['brand']}의 스티치 와이드 라이오셀 데님 팬츠({n0(tm1['sale_qty'])}개)였고, {tm_fl['brand']}의 레트로 플레어 데님 팬츠({n0(tm_fl['sale_qty'])}개)가 그다음이었습니다. "
             f"여성(女) 상품은 상품 수의 {f1(TM['여성']['n_pct'])}%, 판매량의 {f1(TM['여성']['qty_pct'])}%였습니다.",
         compare="티몰에서 텐셀 데님이 많이 팔린 결과는 MLB 27S가 혼용 C/T(면·텐셀) 모델을 늘린 방향과 같습니다. 프린트 데님이 적게 팔린 결과는 MLB 26S 메가그램·모노그램 모델의 중국 판매율이 높았던 결과와 다른데, 티몰 상위 상품은 UR·ZARA·ONLY 같은 패션 브랜드라 로고 데님을 사는 MLB 손님층과 다르기 때문으로 봅니다. "
                 "버뮤다 데님이 적게 팔린 결과는 MLB 26S Street × Bermuda의 중국 판매율이 낮았던 결과와 같습니다.",
         use="28S 중국 Bermuda 모델 물량은 2027년 4월 27S 중국 판매율로 다시 보고, 텐셀 모델은 27S 발주대로 둡니다. 메가그램·모노그램 모델은 자사 판매로 판단합니다.",
         ev=[E(len(TMR), "티몰 상품 수", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] + [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("텐셀", "데미지", "플레어", "와이드", "배럴", "스트레이트", "프린트", "버뮤다")] +
            [E(tm1["sale_qty"], f"티몰 {tm1['brand']} 1위 상품 판매량", TMREF), E(tm_fl["sale_qty"], f"티몰 {tm_fl['brand']} 플레어 상품 판매량", TMREF), TE("여성", "n_pct", "상품 수 비중(%)"), TE("여성", "qty_pct", "판매량 비중(%)")],
         imgs=[timg(tm1), timg(tm_fl)], verdict={"Heavy Wash": "확인 필요", "로고 패턴": "다름", "Bermuda": "같음", "Straight": "다름", "black": "자료 적음"}),
    dict(src="무신사", title="무신사 데님 랭킹은 jeans 디자인이 대부분이었고, 컬러는 blue 다음으로 grey가 많았습니다",
         saw=f"무신사 데님 팬츠 랭킹 상품 {mu['n']}개(8/6~8/27) 중 jeans 디자인은 {f1(mu['design']['jeans']['pct'])}%였고, 랭킹 점수 가운데값은 {mu['design']['jeans']['pts_med']:.1f}점, 가격 가운데값은 {n0(mu['design']['jeans']['price_med'])}원이었습니다. "
             f"상품명에 워싱·피그먼트가 들어간 상품은 {mu_wash}개였습니다. 컬러 라벨이 붙은 상품 {MKC['musinsa']['goods']}개의 컬러 비중은 blue {f1(MKC['musinsa']['dist']['blue'])}%, grey {f1(MKC['musinsa']['dist']['grey'])}%, navy {f1(MKC['musinsa']['dist']['navy'])}%, black {f1(MKC['musinsa']['dist']['black'])}%였습니다.",
         compare="무신사 랭킹 데님은 그래픽이 없는 상품이 대부분이라, MLB 메가그램·모노그램 모델의 판매율 결과를 한국 시장에서 확인하지는 못했습니다. grey 비중이 큰 결과는 MLB 27S 한국 발주에서 grey가 늘어난 방향과 같습니다.",
         use="28S 한국 컬러는 27S 발주 비중대로 두고, 2027년 4월 27S 한국 grey 판매율을 확인합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.jeans.pct", "jeans 비중(%)"), R("market.musinsa.design.jeans.pts_med", "jeans 랭킹 점수 가운데값"),
             R("market.musinsa.design.jeans.price_med", "jeans 가격 가운데값(원)"), R("market.musinsa.kw.워싱(워싱·피그먼트)", "상품명 워싱 상품 수"), R("color.market.musinsa.goods", "무신사 컬러 라벨 상품 수")] +
            [R(f"color.market.musinsa.dist.{k}", f"무신사 {k} 비중(%)") for k in ("blue", "grey", "navy", "black")],
         verdict={"Heavy Wash": "자료 적음", "로고 패턴": "자료 없음", "black": "확인 필요"}),
    dict(src="무신사 후기", title="무신사 데님 후기는 핏·사이즈 이야기가 가장 많았고, 평점이 가장 낮은 주제는 세탁·변형이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상을 말한 후기가 {f1(rv['색상']['mention_pct'])}%, 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 낮은 평점 후기에는 허리가 커서 조이면 엉덩이 부분이 접힌다는 내용, 기장이 너무 길다는 내용, 몇 번 입은 뒤 보풀이 생겼다는 내용이 있었습니다.",
         compare="무신사 후기에는 MLB 워싱·그래픽 결과를 직접 확인할 내용이 없습니다. 기장이 길다는 불만은 MLB 27S 모델이 대부분 Full 기장이라 품평에서 확인할 내용입니다.",
         use="28S 품평에서 허리 대비 엉덩이 패턴, 기장, 세탁 후 보풀을 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"), E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 데님 팬츠는 그래픽 상품이 1%도 되지 않았고, 핏은 여유 핏이 6할이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 팬츠 상품 {n0(br['n'])}개 중 상품명에 그래픽·프린트·로고가 들어간 상품은 {f1(br['kw']['그래픽(그래픽·프린트·로고·레터링)']['pct'])}%, 워싱·피그먼트가 들어간 상품은 {f1(br['kw']['워싱(워싱·피그먼트)']['pct'])}%였습니다. "
             f"핏 라벨이 붙은 상품 {n0(CW_['fit']['n'])}개 중 여유(Semi Over 이상) 핏은 {f1(CWF['여유(세미오버+)'])}%, 레귤러 핏은 {f1(CWF['레귤러'])}%, 슬림 핏은 {f1(CWF['슬림'])}%였고(상품 수 가중), "
             f"컬러는 blue {f1(MKC['competitors']['all']['dist']['blue'])}%, black {f1(MKC['competitors']['all']['dist']['black'])}%, white {f1(MKC['competitors']['all']['dist']['white'])}% 순이었습니다.",
         compare=f"경쟁사 데님은 그래픽이 거의 없어, MLB 27S 발주 모델 {CNT['n27']}개 중 {CNT['logo27']}개가 메가그램·모노그램인 구성과 다릅니다. 그러나 MLB 26S 메가그램 모델의 중국 판매율이 높았으므로, 경쟁사 비중만으로 로고 패턴 모델을 줄이지 않습니다. "
                 f"레귤러 핏 비중은 MLB 28S 기본 구성의 레귤러 비중 {gf['레귤러']['mlb28']}%와 비슷하고, black은 MLB 27S 발주에 없습니다. 경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품입니다.",
         use="경쟁사의 레귤러 핏 비중은 Oldmoney 시장 추가 모델(Straight)의 근거로 쓰고, black은 기존 모델 컬러 추가 후보로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.kw.그래픽(그래픽·프린트·로고·레터링).pct", "경쟁사 그래픽 키워드 비중(%)"),
             R("market.brands.kw.워싱(워싱·피그먼트).pct", "경쟁사 워싱 키워드 비중(%)"), E(CW_["fit"]["n"], "경쟁사 핏 라벨 상품 수", "pack.market.competitors.all_product_weighted.fit.n")] +
            [E(CWF[k], f"경쟁사 {k} 핏 비중(%)", "pack.market.competitors.all_product_weighted.fit.dist") for k in ("여유(세미오버+)", "레귤러", "슬림")] +
            [R(f"color.market.competitors.all.dist.{k}", f"경쟁사 {k} 비중(%)") for k in ("blue", "black", "white")],
         verdict={"Heavy Wash": "자료 적음", "로고 패턴": "다름", "Straight": "같음", "black": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 데님은 무지 데님이 8할 이상이었고, 핏은 여유 핏이 대부분이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 패턴 라벨이 붙은 {ig['pattern']['labeled_posts']}건에서 무지(plain) 데님은 {f1(ig['pattern']['dist']['plain_pattern'])}%였고, "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건 중 여유(Semi Over 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 슬림 핏은 {f1(ig['fit']['dist']['슬림'])}%, 레귤러 핏은 {f1(ig['fit']['dist']['레귤러'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다). "
             f"컬러 라벨 게시물 {MKC['insta']['season']['labeled_posts']}건에서는 blue {f1(MKC['insta']['season']['dist']['blue'])}%, navy {f1(MKC['insta']['season']['dist']['navy'])}%, black {f1(MKC['insta']['season']['dist']['black'])}%였습니다.",
         compare="인스타 착장에서 여유 핏이 대부분인 결과는 MLB 27S 발주가 Wide·Curved Wide 중심인 구성과 같습니다. 무지 데님이 대부분인 결과는 MLB 메가그램·모노그램 구성과 다르지만, 패턴 라벨이 붙은 게시물이 적습니다.",
         use="28S 기본 핏은 27S 발주처럼 Wide·Curved Wide로 두고, 무지 데님은 시장 추가 후보로만 둡니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.pattern.labeled_posts", "패턴 라벨 게시물 수"), R("market.insta.pattern.dist.plain_pattern", "무지 비중(%)"),
             R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"),
             R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"), R("color.market.insta.season.labeled_posts", "컬러 라벨 게시물 수")] +
            [R(f"color.market.insta.season.dist.{k}", f"인스타 {k} 비중(%)") for k in ("blue", "navy", "black")],
         verdict={"로고 패턴": "다름", "Straight": "다름", "black": "확인 필요"}),
    dict(src="RED", title="RED 착장 게시물의 데님은 무지 데님이 9할이었고, 레귤러 핏과 black 데님도 1할 이상이었습니다",
         saw=f"샤오홍슈(RED) 26S 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, 수집은 8/4~8/31만 있음)에서 패턴 라벨 게시물 {rd['pattern']['labeled_posts']}건 중 무지(plain) 데님은 {f1(rd['pattern']['dist']['plain_pattern'])}%였습니다. "
             f"핏 라벨 게시물 {rd['fit']['labeled_posts']}건 중 여유(Semi Over 이상) 핏은 {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 핏은 {f1(rd['fit']['dist']['레귤러'])}%였고, 컬러는 blue {f1(rd['color']['dist']['blue'])}%, navy {f1(rd['color']['dist']['navy'])}%, black {f1(rd['color']['dist']['black'])}%였습니다.",
         compare="RED에서 레귤러 핏이 1할 이상인 결과는 MLB 26S Straight 모델의 판매율이 높았던 결과와 같습니다. black 데님 비중은 MLB 27S에 black 발주가 없는 점과 대비됩니다. 다만 RED 게시물은 26S 판매 기간 끝의 4주만 모여 있어 표본이 작습니다.",
         use="28S Oldmoney에 Straight 핏을 시험 물량으로 추가하고, black은 기존 모델 컬러 추가 후보로 둡니다.",
         ev=[R("market.red.season.posts", "RED 26S 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.pattern.labeled_posts", "RED 패턴 라벨 게시물 수"),
             R("market.red.season.pattern.dist.plain_pattern", "RED 무지 비중(%)"), R("market.red.season.fit.labeled_posts", "RED 핏 라벨 게시물 수"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("blue", "navy", "black")],
         verdict={"로고 패턴": "다름", "Straight": "같음", "black": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Heavy Wash", claim=f"워싱 {HW} 모델은 한국 판매율이 두 해 모두 높다", own="한국 26S·25S 마감 모두 평균보다 높음(중국은 차이 없음)", action=f"한국에 발주한 27S 모델 {CNT['up']}개(모두 Heavy Wash)를 확대 후보로 두고 리오더를 먼저 늘림"),
    dict(key="로고 패턴", claim="메가그램·모노그램 패턴 모델은 판매율이 높다", own="26S만 높음(25S 마감은 평균과 비슷)", action=f"27S 메가그램·모노그램 모델 {CNT['logo27']}개는 27S 발주대로 두고 2027년 4월 27S 중국 판매율로 다시 봄"),
    dict(key="Bermuda", claim="Street × Bermuda는 중국 판매율이 낮은데 27S 발주가 많다", own=f"26S 중국 판매율 {f1(CV_('Street','Bermuda','CHN','st'))}%, 27S 중국 발주는 필요 물량의 {bm_row['ord_vs_demand']}배", action=f"27S Street × Bermuda 모델 {CNT['st_bm27']}개는 2027년 4월 27S 중국 판매율 점검 대상"),
    dict(key="Straight", claim="레귤러(Straight) 핏 데님이 시장에 있고 MLB에도 잘 팔렸다", own=f"26S Straight 모델 {AXV('FIT_INFO1','Straight','cy_n')}개 판매율 {f1(AXV('FIT_INFO1','Straight','cy_st'))}%(모델 적음)", action="Oldmoney 라이프스타일에 Straight 핏 데님을 시험 물량으로 추가"),
    dict(key="black", claim="시장에 있는 black 데님이 MLB 27S에 없다", own="26S black 판매율은 평균과 비슷, 25S 상품 누적은 평균보다 높음", action="black은 기존 모델 컬러 추가 후보로 둠"),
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
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개이고, 제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"확대 후보 {CNT['up']}개는 한국에 발주한 27S 모델 {CNT['kor_models']}개 전부이고, 모두 한국에서 두 해 판매율이 높았던 워싱 {HW} 모델입니다. "
                     f"유지(판단 보류) {CNT['hold']}개는 같은 Heavy Wash 모델이지만 중국에만 발주해 한국 결과를 쓸 수 없는 모델이고, 근거 없음 {CNT['nob']}개는 Heavy Wash가 아닌 중국 발주 모델입니다.",
                ev=CE("n27", "up", "hold", "nob", "kor_models"))
p4_qty = dict(text=f"제외 후보가 없어 옮길 물량이 없으므로, 28S 한국 물량은 27S 한국 발주와 같은 {n0(TOTK)}pcs이고 28S 중국 물량도 27S 중국 발주와 같은 {n0(TOTC)}pcs입니다. "
                   f"확대 후보는 물량을 미리 더하지 않고, 2027년 4월 27S 판매율을 본 뒤 리오더를 먼저 늘릴 순서로 씁니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev)


def grp_q(mm):
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    return q27, q28


hw26_kor = [s["part_cd"] for s in CYL if lab(s, "WASHED") == HW and ((s.get("reg") or {}).get("KOR") or {}).get("stor")]
GDEF = [
    (f"{HW} · 한국 발주 모델", up_m,
     (f"한국 {HW} 모델의 판매율은 26S {f1(SV('WASHED',HW,'KOR','st'))}%, 25S 마감 {f1(SV('WASHED',HW,'KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
      f"26S 예로는 {nm26('3FDPB0963')}의 한국 판매율이 {f1(CY['3FDPB0963']['kor_st'])}%였습니다. 이 묶음은 한국에 발주한 27S 모델 전부이고, 그중 {CNT['up_cn']}개는 중국에도 발주했습니다.",
      [SR("WASHED", HW, "KOR", "st", "26S 판매율"), SR("WASHED", HW, "KOR", "ly_st", "25S 마감 판매율"), E(CY["3FDPB0963"]["kor_st"], "3FDPB0963 한국 26S 판매율", "pack.internal.styles.cy_all.3FDPB0963.kor_st")] + CE("up_cn")),
     hw26_kor,
     "2027년 4월 27S 한국 판매율이 한국 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다."),
    (f"{HW} · 중국에만 발주한 모델", hold_m,
     (f"이 묶음도 워싱 {HW} 모델이지만 중국에만 발주했습니다. 26S 중국 {HW} 모델의 판매율은 {f1(SV('WASHED',HW,'CHN','st'))}%로 중국 평균 {f1(A['CHN'])}%와 비슷해, 한국 결과를 중국 물량 판단에 쓰지 않았습니다.",
      [SR("WASHED", HW, "CHN", "st", "26S 판매율"), avg_ev[2]]),
     [s["part_cd"] for s in CYL if lab(s, "WASHED") == HW],
     "2027년 4월 27S 중국 판매율이 중국 평균보다 높은 모델부터 리오더합니다."),
    ("Heavy Wash가 아닌 중국 모델 (Garment Dyeing · Mid Wash · Vintage Wash)", nob_m,
     (f"이 묶음은 26S 판매 근거가 약한 워싱입니다. 26S {GD} 모델은 {AXV('WASHED',GD,'cy_n')}개뿐이었고 판매율은 {f1(AXV('WASHED',GD,'cy_st'))}%였으며, {MW} 모델은 26S에 없고 25S 마감 {mw25['n']}개 모델의 판매율이 {f1(mw25['st'])}%였습니다. "
      f"이 묶음 {CNT['nob']}개 중 {CNT['nob_logo']}개는 26S에 판매율이 높았던 메가그램·모노그램 모델입니다.",
      [AX("WASHED", GD, "cy_n", "26S 모델 수"), AX("WASHED", GD, "cy_st", "26S 판매율"), AE("mw25", "n", "모델 수"), AE("mw25", "st", "마감 판매율")] + CE("nob", "nob_logo")),
     [s["part_cd"] for s in CYL if lab(s, "WASHED") != HW],
     "26S 판매 근거가 약해 2027년 4월 27S 중국 판매율을 본 뒤 28S 물량을 정합니다."),
]
rec_groups = []
for title, mm, (why, wev), ev26, tail in GDEF:
    if not mm:
        continue
    q27, q28 = grp_q(mm)
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    parts = [f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0]
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 {', '.join(parts)}로 추천합니다. " + tail
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 제외 후보가 없어 옮길 물량이 없고, 아래 세 묶음은 26S 판매 근거가 있는 순서로 나눈 것입니다. "
                      f"첫 묶음인 한국 발주 {HW} 모델 {CNT['up']}개가 리오더를 가장 먼저 늘릴 묶음이고, 마지막 묶음 {CNT['nob']}개(중국 {n0(nob_cq)}pcs)는 27S 판매율을 본 뒤 28S 물량을 정합니다.",
                 ev=CE("judged", "up", "nob") + [E(nob_cq, "근거 없음 모델 중국 27S 발주 합계(pcs)", "calc.models27 (27S 발주 합계)")])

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


DARK = {"50INS", "50IND", "50BLD", "50NYD"}   # 진한 인디고 계열 색상 코드(26S Indigo · 27S Dark Indigo·Dark Blue·Dark Navy)
_d27 = {"KOR": [0, 0], "CHN": [0, 0]}
for p, xs in COL27["parts"].items():
    for x in xs:
        for r, k in (("KOR", "kor"), ("CHN", "chn")):
            v = x.get(k) or 0
            _d27[r][1] += v
            if x.get("color_cd") in DARK:
                _d27[r][0] += v
dark27 = {r: round(a * 100 / b, 1) if b else 0.0 for r, (a, b) in _d27.items()}
DREF = "research/ne/color27_DP.json (색상 코드 INS·IND·BLD·NYD 발주 비중)"
color_blocks = [
    dict(tag="진한 인디고 → 밝은 blue", text=f"26S 판매가 가장 많았던 컬러는 Indigo였고, 컬러 계열 계산에서는 navy로 묶였습니다. 이 계열의 26S 판매 비중은 한국 {f1(MX('KOR','navy')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','navy')[1]['sale_pct'])}%였습니다. "
                                         f"27S 발주에서는 진한 인디고 계열(Dark Indigo·Dark Blue·Dark Navy)이 한국 {f1(dark27['KOR'])}%, 중국 {f1(dark27['CHN'])}%로 줄고, Blue·Melange Blue·Light Blue 같은 밝은 blue가 늘었습니다. "
                                         f"27S Dark Indigo는 컬러 계열 계산에서 blue로 묶여, 계열 이름(navy·blue)만으로는 이 변화를 비교할 수 없습니다. 26S 판매율은 navy 계열이 한국 {f1(FV('KOR','navy','st'))}%, 중국 {f1(FV('CHN','navy','st'))}%, blue 계열이 한국 {f1(FV('KOR','blue','st'))}%, 중국 {f1(FV('CHN','blue','st'))}%였습니다.",
         ev=[MR("KOR", "navy", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "navy", "sale_pct", "26S 판매 비중(%)"), E(dark27["KOR"], "한국 27S 진한 인디고 계열 발주 비중(%)", DREF), E(dark27["CHN"], "중국 27S 진한 인디고 계열 발주 비중(%)", DREF),
             FR("KOR", "navy", "st", "26S 판매율"), FR("CHN", "navy", "st", "26S 판매율"), FR("KOR", "blue", "st", "26S 판매율"), FR("CHN", "blue", "st", "26S 판매율")]),
    dict(tag="grey 비중", text=f"27S 발주의 grey 비중은 한국 {f1(MX('KOR','grey')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','grey')[1]['ord_pct'])}%로, 26S 판매 비중(한국 {f1(MX('KOR','grey')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','grey')[1]['sale_pct'])}%)보다 커졌습니다. "
                               f"26S grey 컬러 단위는 한국·중국 모두 {FV('KOR','grey','n')}개뿐이라, 한국 판매율 {f1(FV('KOR','grey','st'))}%는 신호로만 봅니다.",
         ev=[MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "grey", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "grey", "sale_pct", "26S 판매 비중(%)"),
             FR("KOR", "grey", "n", "26S 컬러 단위 수"), FR("KOR", "grey", "st", "26S 판매율")]),
    dict(tag="black 없음", text=f"26S black 컬러 단위의 판매 비중은 한국 {f1(MX('KOR','black')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','black')[1]['sale_pct'])}%였지만, 27S 발주에는 black이 없습니다. "
                                f"black 판매율은 26S 한국 {f1(FV('KOR','black','st'))}%(평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','black','st'))}%(평균 {f1(CO['region']['CHN']['avg'])}%)로 평균보다 조금 낮았고, "
                                f"25S 상품 누적은 한국 {f1(FV('KOR','black','ly_st'))}%(평균 {f1(CO['region']['KOR']['ly_avg'])}%), 중국 {f1(FV('CHN','black','ly_st'))}%(평균 {f1(CO['region']['CHN']['ly_avg'])}%)로 평균보다 높아 두 해 결과가 엇갈립니다.",
         ev=[MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "black", "sale_pct", "26S 판매 비중(%)"), FR("KOR", "black", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"),
             FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.ly_avg", "한국 25S 상품 누적 평균"),
             FR("CHN", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.ly_avg", "중국 25S 상품 누적 평균")]),
    dict(tag="시장 컬러", text=f"경쟁사 데님 상품의 컬러 비중은 blue {MKC['competitors']['all']['dist']['blue']}%, black {MKC['competitors']['all']['dist']['black']}%, white {MKC['competitors']['all']['dist']['white']}%, navy {MKC['competitors']['all']['dist']['navy']}% 순이었고, "
                               f"RED 착장 게시물은 blue {MKC['red']['dist']['blue']}%, navy {MKC['red']['dist']['navy']}%, black {MKC['red']['dist']['black']}%였습니다. 무신사 랭킹 상품은 blue {MKC['musinsa']['dist']['blue']}%, grey {MKC['musinsa']['dist']['grey']}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("blue", "black", "white", "navy")] +
            [E(MKC["red"]["dist"][k], f"RED {k} 비중(%)", f"calc.color.market.red.dist.{k}") for k in ("blue", "navy", "black")] +
            [E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("blue", "grey")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국과 중국 모두 없어, 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. black은 새 모델이 아니라 기존 모델의 컬러 추가 후보로 둡니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"두 해 모두 확인된 컬러 계열이 없기 때문에, 28S 컬러 물량은 27S 발주 비중(blue 한국 {f1(MX('KOR','blue')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['ord_pct'])}%)대로 둡니다. "
                      f"경쟁사 데님의 {f1(MKC['competitors']['all']['dist']['black'])}%가 black인데 27S 발주에는 black이 없어, black은 기존 모델 컬러 추가 후보로 둡니다.",
                 ev=[MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), R("color.market.competitors.all.dist.black", "경쟁사 black 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"GRAPHIC_DETAIL": "그래픽 세부", "GRAPHIC": "그래픽 종류", "FABRIC_BLEND": "혼용", "DENIER_YARN": "원사 굵기", "WASHED": "워싱"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else t))
    regs, ev = [], []
    if col == "DENIER_YARN":   # 값이 '8*10' 같은 번수 곱하기 표기라 순위 문장 대신 설명만
        new_vals = [r["value"] for r in PK["internal"]["axes"][AXI["DENIER_YARN"]]["rows"] if not r["cy_n"] and r["ny_n"]]
        top_v = max(vals.items(), key=lambda t: t[1]["ALL"]["n"])
        col_rank.append(dict(col=col, tag=COLK[col], text=f"원사 굵기 칸은 경사·위사 번수를 곱하기로 적은 값이라 굵기 순서로 비교하지 않았습니다. 26S 모델이 가장 많은 값은 {top_v[0]}(모델 {top_v[1]['ALL']['n']}개, 판매율 {f1(top_v[1]['ALL']['st'])}%)였고, "
                                                             f"이 값은 DP 평균과 비슷했습니다. 27S에는 26S에 없던 표기가 {len(new_vals)}가지 있습니다.",
                             ev=[E(top_v[1]["ALL"]["n"], "26S 모델이 가장 많은 원사 굵기 값의 모델 수", f"calc.own.singles.DENIER_YARN.{top_v[0]}.ALL.n"),
                                 E(top_v[1]["ALL"]["st"], "그 값의 26S 판매율", f"calc.own.singles.DENIER_YARN.{top_v[0]}.ALL.st"), E(len(new_vals), "27S에만 있는 원사 굵기 표기 수", "pack.internal.axes (센 수)")] +
                                [E(int(x), "라벨값 속 숫자", "라벨값 이름") for x in re.findall(r"\d+", top_v[0])]))
        continue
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
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    if col == "GRAPHIC_DETAIL":
        regs.append(f"27S 그래픽 세부 칸에는 '베이직 텐셀'처럼 로고가 작은 모델에도 Allover Print가 적혀 있어(27S Allover Print {SG['GRAPHIC_DETAIL']['Allover Print']['ny_n']}개), 26S Allover Print 결과로 27S 모델을 고르지 않았습니다.")
        ev.append(R("own.singles.GRAPHIC_DETAIL.Allover Print.ny_n", "27S Allover Print 모델 수"))
    if col == "WASHED":
        regs.append(f"27S에는 26S에 없던 {MW} 모델이 {CNT['mw27']}개, 26S에 1개뿐이던 {GD} 모델이 {CNT['gd27']}개 있습니다.")
        ev += CE("mw27", "gd27") + [E(1, "26S Garment Dyeing 모델 수", f"pack.internal.axes.{AXI['WASHED']}")]
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
add0 = G["adds"][0] if G["adds"] else None
tr0 = (add0 or {}).get("trial") or {}
ref0 = (add0 or {}).get("ref") or {}
top_new = [
    dict(text=f"워싱 {HW} 모델의 한국 판매율이 26S {f1(SV('WASHED',HW,'KOR','st'))}%, 25S 마감 {f1(SV('WASHED',HW,'KOR','ly_st'))}%로 두 해 모두 한국 평균(26S {f1(A['KOR'])}%, 25S {f1(LA['KOR'])}%)보다 높았기 때문에, "
              f"한국에 발주한 27S 모델 {CNT['up']}개(모두 Heavy Wash)를 확대 후보로 두고 2027년 4월 리오더를 이 모델부터 늘립니다. "
              f"낮은 조합에 걸린 모델이 없어 27S 발주 모델 {CNT['judged']}개를 모두 추천하고, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
         ev=[SR("WASHED", HW, "KOR", "st", "26S 판매율"), SR("WASHED", HW, "KOR", "ly_st", "25S 마감 판매율"), avg_ev[1], avg_ev[4]] + CE("up", "judged") + qty_ev),
    dict(text=f"중국에서 두 해 모두 확인된 라벨값이 없고 26S에 판매율이 높았던 메가그램·모노그램 모델도 25S 마감 판매율은 {f1(lg25['st'])}%로 평균과 비슷했기 때문에, "
              f"중국 27S 발주 중 근거 없음 모델 {CNT['nob']}개의 {n0(nob_cq)}pcs는 27S 발주대로 두고 2027년 4월 27S 중국 판매율로 28S 물량을 다시 정합니다. "
              f"Street × Bermuda의 27S 중국 발주는 26S 판매 기준 필요 물량의 {bm_row['ord_vs_demand']}배라 같은 시점에 가장 먼저 점검합니다.",
         ev=[AE("lg25", "st", "마감 판매율"), E(nob_cq, "근거 없음 모델 중국 27S 발주 합계(pcs)", "calc.models27 (27S 발주 합계)"), CELL("Street", "Bermuda", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")] + CE("nob")),
    top_color,
    dict(text=f"한국 26S 판매율이 {f1(A['KOR'])}%로 25S 마감 {f1(LA['KOR'])}%보다 {f1(LA['KOR'] - A['KOR'])}%p 떨어졌고 한국 27S 발주 {n0(mv['KOR']['total27'])}pcs는 26S 한국 입고 {n0(SUMK['stor'])}pcs보다 {f1(kor_dn)}% 적기 때문에, 한국은 27S 발주대로 두고 리오더는 27S 판매율을 본 뒤 정합니다. "
              f"중국 27S 발주 {n0(mv['CHN']['total27'])}pcs는 26S 중국 입고보다 {f1(chn_up)}% 많습니다.",
         ev=[avg_ev[1], avg_ev[4], E(round(LA['KOR'] - A['KOR'], 1), "한국 25S 마감 − 26S 판매율(%p)", "계산"), R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), E(SUMK["stor"], "26S 한국 입고(pcs)", "pack.internal.summary.KOR.cy.stor"),
             E(round(kor_dn, 1), "1 − 한국 27S 발주 ÷ 26S 한국 입고(%)", "계산"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), E(round(chn_up, 1), "중국 27S 발주 ÷ 26S 중국 입고 − 1(%)", "계산")]),
]

st_bm_cq = q(st_bm, "CHN")
p5 = [
    dict(text=f"27S Street × Bermuda 모델 {CNT['st_bm27']}개의 중국 발주는 {n0(st_bm_cq)}pcs로, 26S 같은 칸 중국 입고 {n0(CV_('Street','Bermuda','CHN','stor'))}pcs보다 많고 26S 판매 기준 필요 물량의 {bm_row['ord_vs_demand']}배입니다. "
              f"26S 같은 칸 중국 판매율은 {f1(CV_('Street','Bermuda','CHN','st'))}%로 중국 평균 {f1(A['CHN'])}%보다 낮았고, 티몰 버뮤다 데님의 상품당 판매량도 전체 평균의 {TM['버뮤다']['per_vs_all']}% 수준이었습니다. "
              f"2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 28S Street × Bermuda 중국 물량을 줄일지 정합니다.",
         ev=CE("st_bm27") + [QE(st_bm, "CHN", "27S Street × Bermuda 중국 발주(pcs)"), CRG("Street", "Bermuda", "CHN", "stor", "26S 입고(pcs)"), CELL("Street", "Bermuda", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                                  CRG("Street", "Bermuda", "CHN", "st", "26S 판매율"), avg_ev[2], TE("버뮤다", "per_vs_all", "상품당 판매량(전체 평균 100)")]),
    dict(text=f"근거 없음 모델 {CNT['nob']}개는 모두 중국에만 발주했고 중국 발주는 {n0(nob_cq)}pcs로, 중국 27S 발주 {n0(mv['CHN']['total27'])}pcs의 {f1(nob_cq * 100 / mv['CHN']['total27'])}%입니다. "
              f"그중 {GD} 모델 {CNT['gd27']}개의 중국 발주는 {n0(q(gd_m, 'CHN'))}pcs이고, 26S 같은 워싱의 유일한 모델 {nm26('3FDPV0261')}은 입고가 가장 많았지만 판매율이 {f1(CY['3FDPV0261']['st'])}%였습니다. "
              f"28S에는 27S 발주대로 두고, 2027년 4월 27S 중국 판매율이 중국 평균보다 낮은 모델은 28S 물량을 줄일지 정합니다.",
         ev=CE("nob", "gd27") + [E(nob_cq, "근거 없음 모델 중국 27S 발주 합계(pcs)", "calc.models27 (27S 발주 합계)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"),
                                 E(round(nob_cq * 100 / mv["CHN"]["total27"], 1), "근거 없음 모델 중국 발주 비중(%)", "계산"), QE(gd_m, "CHN", "27S Garment Dyeing 모델 중국 발주(pcs)"),
                                 E(CY["3FDPV0261"]["st"], "3FDPV0261 26S 판매율", "pack.internal.styles.cy_all.3FDPV0261.st")]),
    dict(text=f"한국 Curved Wide 모델의 26S 판매율은 {f1(AXV('FIT_INFO1','Curved Wide','kor_st'))}%로 한국 평균보다 낮았고, Wide 모델은 {f1(AXV('FIT_INFO1','Wide','kor_st'))}%였습니다. "
              f"그런데 한국 27S 발주 {n0(mv['KOR']['total27'])}pcs 중 {n0(q([m for m in M if m['fit'] == 'Curved Wide'], 'KOR'))}pcs가 Curved Wide 모델에 실려 있습니다. "
              f"2027년 4월 27S 한국 판매율에서 Curved Wide 모델이 한국 평균보다 낮으면, 28S 한국 리오더를 Wide 모델부터 할지 정합니다.",
         ev=[AX("FIT_INFO1", "Curved Wide", "kor_st", "한국 26S 판매율"), AX("FIT_INFO1", "Wide", "kor_st", "한국 26S 판매율"), R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"),
             QE([m for m in M if m["fit"] == "Curved Wide"], "KOR", "27S Curved Wide 한국 발주(pcs)")]),
    dict(text=(f"26S Oldmoney × Wide 모델은 한국 판매율 {f1(CV_('Oldmoney','Wide','KOR','st'))}%, 중국 {f1(CV_('Oldmoney','Wide','CHN','st'))}%로 높았지만 27S 발주가 없고, 경쟁사 Oldmoney 데님은 레귤러 핏이 많았습니다. "
               + (f"그래서 28S Oldmoney × {add0['fit']} 데님 {add0['n']}개를 시험 물량(한국 {n0(tr0.get('KOR', {}).get('total', 0))}pcs, 중국 {n0(tr0.get('CHN', {}).get('total', 0))}pcs)으로 추가할지 정합니다. 시험 물량은 {nm26(ref0['part'])}의 26S 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값입니다."
                  if add0 else "")),
         ev=[CRG("Oldmoney", "Wide", "KOR", "st", "26S 판매율"), CRG("Oldmoney", "Wide", "CHN", "st", "26S 판매율")] +
            ([E(add0["n"], "시장 추가 모델 수", "gap.adds.0.n"), E(tr0.get("KOR", {}).get("total", 0), "한국 시험 물량(pcs)", "gap.adds.0.trial.KOR.total"), E(tr0.get("CHN", {}).get("total", 0), "중국 시험 물량(pcs)", "gap.adds.0.trial.CHN.total"),
              E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")] if add0 else [])),
    dict(text=f"27S 작업지시서는 그래픽 세부 칸에 로고가 작은 베이직 텐셀 모델도 Allover Print로 적었고, 원사 굵기 칸은 번수 곱하기와 복합 표기가 섞여 있습니다. 28S 작업지시서에서 그래픽 세부를 26S 방식(메가그램·모노그램만 Allover Print)으로 맞출지 정합니다.",
         ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "메가그램·모노그램 · 베이직 · 남성 · 25S 워싱: 라벨 판정 컬럼이 아니거나 25S 칸이 비어 있어 팩 스타일 표의 26S·25S 입고와 판매를 그대로 더해 판매율을 냈습니다. 메가그램·모노그램·베이직·남성은 상품명으로 셌습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. DP는 제외 후보가 없어 27S 발주와 같습니다."]
gaps = [f"조합(컬럼 2·3개)은 기준을 넘는 것이 전체·한국·중국 모두 없어, 라벨값 하나와 상품명 묶음으로만 판단했습니다.",
        "25S 그래픽 종류·그래픽 세부 칸은 모두 비어 있어, 메가그램·모노그램 두 해 비교는 상품명으로 했습니다.",
        "27S 그래픽 세부 칸에 로고가 작은 모델도 Allover Print로 적혀 있어, 26S와 같은 기준이 아닙니다.",
        "원사 굵기 칸은 경사·위사 번수 곱하기와 복합 표기가 섞여 있어 굵기 순서로 비교하지 못했습니다.",
        "26S 주력 컬러 Indigo는 컬러 계열 계산에서 navy로, 27S Dark Indigo는 blue로 묶여 계열 이름끼리 비교할 수 없습니다. 진한 인디고 계열은 색상 코드로 따로 셌습니다.",
        "중국 매장 조사(VOC) 자료가 DP에는 없고, MLB 한국 고객 후기 자료도 없어 무신사 경쟁 상품 후기로 대신했습니다.",
        "RED(샤오홍슈) 26S 기간 게시물은 8/4~8/31 4주분만 있고, 무신사 랭킹도 8/6~8/27 4주분만 있습니다.",
        "경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품이고, 리드타임 주수(12주)는 임시값입니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"워싱 {HW} 모델의 한국 판매율이 26S·25S 마감 두 해 모두 한국 평균보다 높았기 때문에, 한국에 발주한 27S 모델 {CNT['up']}개를 확대 후보로 두고 27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다.",
    f"· 물량 — 낮은 조합에 걸린 모델이 없어 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 중국 — 두 해 확인된 라벨값이 없어, 근거 없음 모델 {CNT['nob']}개(중국 {n0(nob_cq)}pcs)는 27S 중국 판매율을 본 뒤 28S 물량을 정합니다.",
    f"· 점검 — Street × Bermuda의 27S 중국 발주는 26S 판매 기준 필요 물량의 {bm_row['ord_vs_demand']}배이고, 26S 같은 칸 중국 판매율은 {f1(CV_('Street','Bermuda','CHN','st'))}%였습니다.",
    (f"· 시장 — 26S Oldmoney × Wide가 잘 팔렸는데 27S 발주가 없어, Oldmoney × {add0['fit']} 데님 {add0['n']}개를 시험 물량으로 추가합니다." if add0 else "· 시장 — 시험 물량을 정할 시장 추가 모델이 없습니다."),
]
headline = dict(text="\n".join(head_lines),
                ev=CE("up", "judged", "nob") + [R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"), E(nob_cq, "근거 없음 모델 중국 27S 발주 합계(pcs)", "calc.models27 (27S 발주 합계)"),
                                               CELL("Street", "Bermuda", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CRG("Street", "Bermuda", "CHN", "st", "26S 판매율")] +
                   ([E(add0["n"], "시장 추가 모델 수", "gap.adds.0.n")] if add0 else []))

out = dict(stem=STEM, title="DP 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21", top1_label="워싱",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"27S Street × Bermuda 모델 {CNT['st_bm27']}개의 28S 중국 물량을 줄일까?", options=["2027년 4월 27S 중국 판매율을 보고 정합니다", "27S 발주대로 둡니다"],
                    recommend="2027년 4월 27S 중국 판매율을 보고 정합니다", why=p5[0]["text"]),
               dict(question="28S 데님에 black 컬러를 추가할까?", options=["기존 모델에 black 컬러를 추가해 테스트해 봅니다", "넣지 않습니다"],
                    recommend="기존 모델에 black 컬러를 추가해 테스트해 봅니다", why=color_blocks[2]["text"]),
           ],
           cut_note=dict(text=f"DP에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "dark27", dark27, "add", add0 and (add0["lifestyle"], add0["fit"], add0["n"], tr0))
