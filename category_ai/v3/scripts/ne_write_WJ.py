"""12/21 새 판 WJ_28S(바람막이) 원고 — ne_write_WP.py · ne_write_SK.py 와 같은 틀·출력 형식.
숫자는 review/new/WJ_28S_calc.json · 팩(packs/WJ_28S.json) · research/ne/gap_WJ_28S.json · research/ne/tmall_WJ_26S_products.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]' · 화면 이름은 '바람막이'(우븐 재킷 금지) · 물량은 계산식(plan.rows·gap trial) 숫자만.

WJ 사정
  - 모델 수: 26S 43개 · 25S 27개 · 27S 37개. 26S WJ 판매율 59.1%(한국 51.9 · 중국 60.4), 25S 마감 60.8%(51.0 · 62.8) → 두 해 비슷하다.
  - 두 해 확인 조합: 낮음 20D × Ultra Light(26S 49.6% · 25S 49.8%, 27S 7개) · Ra-Lv2 × Standard(43.2% · 55.1%, 27S 2개),
    높음 Water repellent × 원단 중량 180(65.7% · 72.1%, 27S 0개). 한국은 Water repellent × 75D(높음, 27S 3개).
    가공 WR + TPU Lamination(5개, 두 해 높음)은 Water repellent × 180과 같은 모델 묶음(2L 커브)이다. 27S 가공 칸은 'PD / C0 WR / Laminated(TPU)'처럼 표기가 달라 판정에 걸리지 않는다 → 상품명·가공 문자열로 따로 센다.
  - 27S 판정: 제외 후보 6 · 확대 후보 5 · 유지(판단 보류) 24 · 근거 없음 2. 확대 후보 5개는 모두 한국 근거(한국 Ra-Lv3 단독 · 한국 Water repellent × 75D)로만 판정됐다.
    그래서 한국 제외 물량 1,200pcs만 확대 후보로 옮겨지고, 중국 제외 물량 28,775pcs는 받을 중국 확대 후보가 없어 줄어든다(중국 28S = 384,537pcs).
    → PART 5 결정: 중국 물량을 규칙대로 줄일지(AI 제안 · 맨 위 계획 숫자), TPU 2L 커브 모델(3AWJO0171·3AWJO0371)로 옮길지(같은 규칙: 27S 발주 비례 · +50% 상한). 공통 '옮기지 못한 물량' 결정은 replaces=chn_left로 대신한다.
  - 숨은 위험: 20D × Ultra Light 모델 3개(3AWJA0173·3AWJA1673·3FWJA0573)는 한국 Ra-Lv3(높음)와 함께 걸려 '유지(판단 보류)'로 남았고 중국 발주가 크다.
    Sportive × Comfortable의 27S 발주는 26S 판매 기준 필요 물량의 17.09배, Wellness × Slim은 59.51배(26S Wellness Slim 모델은 1개, 판매율 14.6%).
  - 라벨 칸의 이상한 값: 핏 칸이 26S Over → 27S Semi Over로 바뀌었다(같은 이름의 2L 커브 바람막이가 26S Over, 27S Semi Over). 그래서 Outdoor × Semi Over의 필요 물량 대비 배수가 비어 있어
    26S Outdoor × Over 필요 물량과 따로 나눠 계산한다. 원단 중량 칸은 값이 모델마다 달라(26S 27가지) 표본이 작다. 원사 굵기에 75d+40d·N40 같은 표기가 섞여 있다. 텍스처(Ra) 칸 Ra-Lv3가 27S 23개에 있어 가르는 힘이 약하다.
  - 시장 차이(gap)는 12/21 ne_market_gap WJ 대응(디자인 = 상품명: 아노락·베스트·트랙·3L·고어 = Shell Jacket, 조직 = nylon_shell, 패턴 = 그래픽 칸, Outdoor 칸 추가)으로 다시 계산했다.
    시장 추가: Wellness Semi Over Shell Jacket 3개 · Outdoor Comfortable Shell Jacket 3개 · Sportive Semi Over 2개 · Street Comfortable 1개(시험 물량 7pcs), 참고 모델이 없는 Oldmoney·Street(WOMEN'S)는 후보로만.
    반대 근거: MLB 26S Shell Jacket(3L·고어) 모델 판매율이 WJ 평균보다 크게 낮았고, 티몰 冲锋衣 상품당 판매량도 평균보다 적다 → 시험 물량은 계산식 그대로 두되 결정 항목으로 묻는다.
  - 티몰 상품 769개는 calc에 없어 이 스크립트가 상품명 키워드로 직접 센다(가을·겨울 加绒 상품이 섞여 있음).
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_WJ.py  →  analysis/new/WJ_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "WJ_28S", "WJ"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
LYL = PK["internal"]["styles"]["ly_all"]
CY = {s["part_cd"]: s for s in CYL}
NY = {s["part_cd"]: s for s in PK["internal"]["styles"]["ny_all"]}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}
WM = "WOMEN'S"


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
disp = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())   # 시장 라벨 화면 표기(nylon_shell → Nylon Shell)
CYE = lambda code, label: E(CY[code]["st"], f"{code} {label}", f"pack.internal.styles.cy_all.{code}.st")

# ── 팩 축 ──────────────────────────────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# ── 팩 스타일 표 합산(라벨 판정 칸 밖: Shell Jacket · 2L 커브) ─────────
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
nm_ = lambda x: str(x.get("prdt_nm") or x.get("name") or "")
AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


is_shell = lambda x: bool(re.search(r"3L|고어|3 IN 1", nm_(x))) or lab(x, "TYPE") in ("Gore-tex", "Chong feng yi")
is_tpu = lambda x: lab(x, "FINISHING") == "WR + TPU Lamination"
sh26 = A_("sh26", "26S Shell Jacket(상품명 3L·고어) 모델", is_shell)
sh25 = A_("sh25", "25S Shell Jacket(상품명 3L·고어) 모델", is_shell, ly=True)
tp26 = A_("tp26", "26S 가공 WR + TPU Lamination 모델", is_tpu)
wb26 = A_("wb26", "26S Shell Jacket이 아닌 바람막이 모델", lambda x: not is_shell(x))
tp_codes26 = [s["part_cd"] for s in CYL if is_tpu(s)]
sh_codes26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if is_shell(s)]

# 27S 구성
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
U20 = "20D × Ultra Light"
R2S = "Ra-Lv2 × Standard"
W180 = "Water repellent × 180"
W75 = "Water repellent × 75D"
ul_codes = CV("ALL", U20, "ny_codes")
ul_hold = [m for m in hold_m if m["code"] in ul_codes]
ul_cut = [m for m in cut_m if m["code"] in ul_codes]
tpu27 = [m for m in M if re.search(r"tpu|lami", (m["labels"].get("FINISHING") or "").lower()) and m["verdict"] != "제외 후보"]
sp27 = [m for m in M if m["lifestyle"] == "Sportive"]
ws27 = [m for m in M if m["lifestyle"] == "Wellness" and m["fit"] == "Slim"]
up_od = [m for m in up_m if m["lifestyle"] == "Outdoor"]
up_sp = [m for m in up_m if m not in up_od]
up_chn = [m for m in up_od if m["ord_chn"] > 0]   # 중국 발주가 있는 Outdoor TPU 2L 커브 확대 후보
shell27 = [c for c, s in NY.items() if is_shell(s) and c not in PL["cut"]]

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "WJ 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "WJ 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
mv_ev = [R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주 합계(pcs)"), R("plan.moves.KOR.moved", "한국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.KOR.to_n", "한국 물량을 받는 확대 후보 모델 수"),
         R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)"), R("plan.moves.CHN.reduce", "중국에서 줄어드는 물량(pcs)")]
cut_codes = "·".join(m["code"] for m in cut_m)

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "nob": cnt.get("근거 없음", 0), "cut_ul": len(ul_cut), "cut_r2": sum(1 for m in cut_m if m["code"] in CV("ALL", R2S, "ny_codes")),
       "ul27": len(ul_codes), "ul_hold": len(ul_hold), "tpu27": len(tpu27), "sp27": len(sp27), "ws27": len(ws27), "up_od": len(up_od), "up_sp": len(up_sp), "up_chn": len(up_chn),
       "shell27": len(shell27), "cut_chn_only": sum(1 for m in cut_m if not m["ord_kor"])}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "nob": "근거 없음 모델 수", "cut_ul": "제외 후보 중 20D × Ultra Light 모델 수",
      "cut_r2": "제외 후보 중 Ra-Lv2 × Standard 모델 수", "ul27": "27S 20D × Ultra Light 모델 수", "ul_hold": "유지(판단 보류)로 남은 20D × Ultra Light 모델 수",
      "tpu27": "28S 기본 구성 중 가공에 TPU 라미네이션이 적힌 모델 수", "sp27": "27S Sportive 모델 수", "ws27": "27S Wellness × Slim 모델 수", "up_od": "확대 후보 중 Outdoor 모델 수",
      "up_sp": "확대 후보 중 Sportive 모델 수", "up_chn": "Outdoor 확대 후보 중 중국 발주가 있는 모델 수", "shell27": "28S 기본 구성 중 Shell Jacket(상품명 3L·고어·3 IN 1) 모델 수",
      "cut_chn_only": "제외 후보 중 중국에만 발주한 모델 수", "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
SUMK, SUMC = PK["internal"]["summary"]["KOR"]["cy"], PK["internal"]["summary"]["CHN"]["cy"]
kor_up = (mv["KOR"]["total27"] / SUMK["stor"] - 1) * 100
chn_up = (mv["CHN"]["total27"] / SUMC["stor"] - 1) * 100

# 라이프스타일 × 핏(팩 scale)
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
CRG = lambda ls, ft, r, field, label: E(CELLS[ci(ls, ft)]["reg"][r][field], f"{ls} × {ft} · {RN_[r]} {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.reg.{r}.{field}")
cl_ = lambda ls, ft: CELLS[ci(ls, ft)]
oo, oso, spc, spo, wsl, wov = cl_("Outdoor", "Over"), cl_("Outdoor", "Semi Over"), cl_("Sportive", "Comfortable"), cl_("Sportive", "Over"), cl_("Wellness", "Slim"), cl_("Wellness", "Over")
od_ratio = round(oso["ord_base"] / oo["demand"], 2)
od_ratio_ev = E(od_ratio, "27S Outdoor × Semi Over 발주 ÷ 26S Outdoor × Over 필요 물량(배)", "계산: cells Outdoor×Semi Over.ord_base ÷ Outdoor×Over.demand")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 바람막이(WJ) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"두 해 판매율이 비슷해 시즌 전체로는 좋아지거나 나빠진 흐름이 보이지 않습니다. 26S 모델은 {O['n26']}개, 25S 모델은 {O['n25']}개, 27S 발주 모델은 {O['n27']}개입니다. "
                     f"라벨 판정에는 기능, 원사 굵기, 원단 중량, 가공, 텍스처(Ra), 그래픽 세부, 광택, 제품 무게감 {len(O['cols'])}개 칸을 썼고, Shell Jacket 여부와 라이프스타일 × 핏은 팩 스타일 표에서 따로 합산했습니다.",
                ev=avg_ev + [R("own.n26", "26S WJ 모델 수"), R("own.n25", "25S WJ 모델 수"), R("own.n27", "27S WJ 발주 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 칸 2·3개 조합, 마지막으로 라이프스타일 × 핏 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "핏 칸은 26S에 Over, 27S에 Semi Over로 적혀 있는데, 같은 상품명의 2L 커브 바람막이가 두 시즌에 서로 다른 값으로 적혀 있어 두 값을 같은 실루엣으로 봅니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="가공 · 두 해 높음", text=f"가공 WR + TPU Lamination 모델 {SV('FINISHING','WR + TPU Lamination','ALL','n')}개의 판매율은 26S {f1(SV('FINISHING','WR + TPU Lamination','ALL','st'))}%, 25S 마감 {f1(SV('FINISHING','WR + TPU Lamination','ALL','ly_st'))}%로 두 해 모두 WJ 평균보다 높았고, "
                                     f"한국(26S {f1(SV('FINISHING','WR + TPU Lamination','KOR','st'))}%)과 중국(26S {f1(SV('FINISHING','WR + TPU Lamination','CHN','st'))}%, 25S 마감 {f1(SV('FINISHING','WR + TPU Lamination','CHN','ly_st'))}%) 모두 같은 쪽이었습니다. "
                                     f"이 모델들은 고프코어 2L 커브 바람막이(3AWJB0161 판매율 {f1(CY['3AWJB0161']['st'])}%) 계열입니다. 27S 가공 칸은 'PD / C0 WR / Laminated(TPU)'처럼 다르게 적혀 같은 라벨값의 27S 모델이 없지만, "
                                     f"가공에 TPU 라미네이션이 적힌 28S 기본 구성 모델은 {CNT['tpu27']}개입니다.",
         ev=[SR("FINISHING", "WR + TPU Lamination", "ALL", "n", "26S 모델 수"), SR("FINISHING", "WR + TPU Lamination", "ALL", "st", "26S 판매율"), SR("FINISHING", "WR + TPU Lamination", "ALL", "ly_st", "25S 마감 판매율"),
             SR("FINISHING", "WR + TPU Lamination", "KOR", "st", "26S 판매율"), SR("FINISHING", "WR + TPU Lamination", "CHN", "st", "26S 판매율"), SR("FINISHING", "WR + TPU Lamination", "CHN", "ly_st", "25S 마감 판매율"),
             CYE("3AWJB0161", "26S 판매율")] + CE("tpu27")),
    dict(tag="제품 무게감 · 원사 굵기 · 두 해 낮음", text=f"제품 무게감 Ultra Light 모델 {SV('PRDT_WEIGHT','Ultra Light','ALL','n')}개의 판매율은 26S {f1(SV('PRDT_WEIGHT','Ultra Light','ALL','st'))}%, 25S 마감 {f1(SV('PRDT_WEIGHT','Ultra Light','ALL','ly_st'))}%였고, "
                                                f"원사 굵기 20D 모델 {SV('DENIER_YARN','20D','ALL','n')}개도 26S {f1(SV('DENIER_YARN','20D','ALL','st'))}%, 25S 마감 {f1(SV('DENIER_YARN','20D','ALL','ly_st'))}%로 두 해 모두 WJ 평균보다 낮았습니다. "
                                                f"중국에서도 Ultra Light 26S {f1(SV('PRDT_WEIGHT','Ultra Light','CHN','st'))}%, 20D 26S {f1(SV('DENIER_YARN','20D','CHN','st'))}%로 낮았습니다. "
                                                f"그런데 27S 발주에는 Ultra Light 모델이 {O['singles']['PRDT_WEIGHT']['Ultra Light']['ny_n']}개, 20D 모델이 {O['singles']['DENIER_YARN']['20D']['ny_n']}개로 26S보다 많습니다.",
         ev=[SR("PRDT_WEIGHT", "Ultra Light", "ALL", "n", "26S 모델 수"), SR("PRDT_WEIGHT", "Ultra Light", "ALL", "st", "26S 판매율"), SR("PRDT_WEIGHT", "Ultra Light", "ALL", "ly_st", "25S 마감 판매율"),
             SR("DENIER_YARN", "20D", "ALL", "n", "26S 모델 수"), SR("DENIER_YARN", "20D", "ALL", "st", "26S 판매율"), SR("DENIER_YARN", "20D", "ALL", "ly_st", "25S 마감 판매율"),
             SR("PRDT_WEIGHT", "Ultra Light", "CHN", "st", "26S 판매율"), SR("DENIER_YARN", "20D", "CHN", "st", "26S 판매율"), SN("PRDT_WEIGHT", "Ultra Light"), SN("DENIER_YARN", "20D")]),
    dict(tag="텍스처(Ra) · 두 해 확인", text=f"텍스처(Ra) Ra-Lv2 모델 {SV('RA','Ra-Lv2','ALL','n')}개의 판매율은 26S {f1(SV('RA','Ra-Lv2','ALL','st'))}%, 25S 마감 {f1(SV('RA','Ra-Lv2','ALL','ly_st'))}%로 두 해 모두 WJ 평균보다 낮았습니다. "
                                         f"한국에서는 Ra-Lv3 모델 {SV('RA','Ra-Lv3','KOR','n')}개가 26S {f1(SV('RA','Ra-Lv3','KOR','st'))}%, 25S 마감 {f1(SV('RA','Ra-Lv3','KOR','ly_st'))}%로 두 해 모두 한국 평균보다 높았고, "
                                         f"Ra-Lv4 모델 {SV('RA','Ra-Lv4','KOR','n')}개는 26S {f1(SV('RA','Ra-Lv4','KOR','st'))}%, 25S 마감 {f1(SV('RA','Ra-Lv4','KOR','ly_st'))}%로 낮았습니다. "
                                         f"다만 27S 발주 모델 {CNT['n27']}개 가운데 Ra-Lv3가 {O['singles']['RA']['Ra-Lv3']['ny_n']}개라, 한국 Ra-Lv3 결과만으로 27S 모델을 가르는 힘은 약합니다.",
         ev=[SR("RA", "Ra-Lv2", "ALL", "n", "26S 모델 수"), SR("RA", "Ra-Lv2", "ALL", "st", "26S 판매율"), SR("RA", "Ra-Lv2", "ALL", "ly_st", "25S 마감 판매율"),
             SR("RA", "Ra-Lv3", "KOR", "n", "26S 모델 수"), SR("RA", "Ra-Lv3", "KOR", "st", "26S 판매율"), SR("RA", "Ra-Lv3", "KOR", "ly_st", "25S 마감 판매율"),
             SR("RA", "Ra-Lv4", "KOR", "n", "26S 모델 수"), SR("RA", "Ra-Lv4", "KOR", "st", "26S 판매율"), SR("RA", "Ra-Lv4", "KOR", "ly_st", "25S 마감 판매율"), SN("RA", "Ra-Lv3")] + CE("n27")),
    dict(tag="광택 · 두 해 낮음(중국)", text=f"Matt 광택 모델 {SV('GU','Matt','ALL','n')}개의 판매율은 26S {f1(SV('GU','Matt','ALL','st'))}%, 25S 마감 {f1(SV('GU','Matt','ALL','ly_st'))}%로 두 해 모두 WJ 평균보다 낮았고, 중국은 26S {f1(SV('GU','Matt','CHN','st'))}%, 25S 마감 {f1(SV('GU','Matt','CHN','ly_st'))}%였습니다. "
                                        f"26S Matt 모델에는 3L·고어 Shell Jacket이 많아, 아래 Shell Jacket 결과와 겹칩니다. 27S 발주에는 Matt 모델이 없습니다.",
         ev=[SR("GU", "Matt", "ALL", "n", "26S 모델 수"), SR("GU", "Matt", "ALL", "st", "26S 판매율"), SR("GU", "Matt", "ALL", "ly_st", "25S 마감 판매율"), SR("GU", "Matt", "CHN", "st", "26S 판매율"), SR("GU", "Matt", "CHN", "ly_st", "25S 마감 판매율")]),
    dict(tag="Shell Jacket · 26S만", text=f"상품명에 3L·고어가 들어간 Shell Jacket 모델 {sh26['n']}개의 26S 판매율은 {f1(sh26['st'])}%로, Shell Jacket이 아닌 바람막이 {wb26['n']}개의 {f1(wb26['st'])}%보다 낮았습니다. "
                                            f"한국 {f1(sh26['KOR'])}%, 중국 {f1(sh26['CHN'])}%로 두 지역 모두 낮았습니다. 25S Shell Jacket 모델은 {sh25['n']}개(마감 판매율 {f1(sh25['st'])}%)뿐이라 두 해 확인은 하지 못했습니다. "
                                            f"28S 기본 구성의 Shell Jacket 모델은 {CNT['shell27']}개입니다.",
         ev=[AE("sh26", "n", "모델 수"), AE("sh26", "st", "판매율"), AE("wb26", "n", "모델 수"), AE("wb26", "st", "판매율"), AE("sh26", "KOR", "한국 판매율"), AE("sh26", "CHN", "중국 판매율"),
             AE("sh25", "n", "모델 수"), AE("sh25", "st", "마감 판매율")] + CE("shell27")),
    dict(tag="기능 · 단독", text=f"Water repellent 모델 {SV('FUNCTION_G','Water repellent','ALL','n')}개의 26S 판매율은 {f1(SV('FUNCTION_G','Water repellent','ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G','Water repellent','ALL','ly_st'))}%로 두 해 모두 평균보다 높았지만 차이가 5%p에 못 미쳤습니다. "
                                 f"Cool Touch + UV-Protection 모델 {SV('FUNCTION_G','Cool Touch + UV-Protection','ALL','n')}개는 26S {f1(SV('FUNCTION_G','Cool Touch + UV-Protection','ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G','Cool Touch + UV-Protection','ALL','ly_st'))}%로 두 해 모두 낮았고, 27S에는 이 기능 모델이 없습니다. "
                                 f"기능 없음 모델은 {SV('FUNCTION_G','기능 없음','ALL','n')}개뿐이라 판단하지 않았습니다.",
         ev=[SR("FUNCTION_G", "Water repellent", "ALL", "n", "26S 모델 수"), SR("FUNCTION_G", "Water repellent", "ALL", "st", "26S 판매율"), SR("FUNCTION_G", "Water repellent", "ALL", "ly_st", "25S 마감 판매율"),
             SR("FUNCTION_G", "Cool Touch + UV-Protection", "ALL", "n", "26S 모델 수"), SR("FUNCTION_G", "Cool Touch + UV-Protection", "ALL", "st", "26S 판매율"), SR("FUNCTION_G", "Cool Touch + UV-Protection", "ALL", "ly_st", "25S 마감 판매율"),
             SR("FUNCTION_G", "기능 없음", "ALL", "n", "26S 모델 수")]),
    dict(tag="성별 · 라이프스타일", text=f"UNISEX 모델 {AXV('gender','UNISEX','cy_n')}개의 26S 판매율은 {f1(AXV('gender','UNISEX','cy_st'))}%, WOMEN'S 모델 {AXV('gender',WM,'cy_n')}개는 {f1(AXV('gender',WM,'cy_st'))}%로 비슷했습니다. "
                                    f"라이프스타일별로는 Outdoor {f1(AXV('lifestyle','Outdoor','cy_st'))}%(모델 {AXV('lifestyle','Outdoor','cy_n')}개), Sportive {f1(AXV('lifestyle','Sportive','cy_st'))}%(모델 {AXV('lifestyle','Sportive','cy_n')}개), Wellness {f1(AXV('lifestyle','Wellness','cy_st'))}%(모델 {AXV('lifestyle','Wellness','cy_n')}개)였습니다. "
                                    f"27S 발주는 Sportive 모델이 {AXV('lifestyle','Sportive','ny_n')}개, Wellness 모델이 {AXV('lifestyle','Wellness','ny_n')}개로 26S보다 크게 늘었고, Outdoor 모델은 {AXV('lifestyle','Outdoor','ny_n')}개로 줄었습니다.",
         ev=[AX("gender", "UNISEX", "cy_n", "26S 모델 수"), AX("gender", "UNISEX", "cy_st", "26S 판매율"), AX("gender", "WOMEN'S", "cy_n", "26S 모델 수"), AX("gender", "WOMEN'S", "cy_st", "26S 판매율"),
             AX("lifestyle", "Outdoor", "cy_st", "26S 판매율"), AX("lifestyle", "Outdoor", "cy_n", "26S 모델 수"), AX("lifestyle", "Sportive", "cy_st", "26S 판매율"), AX("lifestyle", "Sportive", "cy_n", "26S 모델 수"),
             AX("lifestyle", "Wellness", "cy_st", "26S 판매율"), AX("lifestyle", "Wellness", "cy_n", "26S 모델 수"), AX("lifestyle", "Sportive", "ny_n", "27S 모델 수"), AX("lifestyle", "Wellness", "ny_n", "27S 모델 수"),
             AX("lifestyle", "Outdoor", "ny_n", "27S 모델 수")]),
]

combos = [
    dict(tag="전체·중국 낮음 · 두 해 확인", text=f"두 해 모두 낮게 확인된 조합은 {U20}와 {R2S} 두 가지입니다. {U20} 모델 {CV('ALL',U20,'n')}개의 판매율은 26S {f1(CV('ALL',U20,'st'))}%, 25S 마감 {f1(CV('ALL',U20,'ly_st'))}%였고, "
                                             f"입고가 가장 많은 모델을 빼면 26S {f1(CV('ALL',U20,'ex_top_st'))}%로 더 낮습니다. {R2S} 모델 {CV('ALL',R2S,'n')}개는 26S {f1(CV('ALL',R2S,'st'))}%, 25S 마감 {f1(CV('ALL',R2S,'ly_st'))}%였고, "
                                             f"중국에서도 26S {f1(CV('CHN',R2S,'st'))}%, 25S 마감 {f1(CV('CHN',R2S,'ly_st'))}%로 낮았습니다. 27S에는 {U20} 모델이 {CV('ALL',U20,'ny_n')}개, {R2S} 모델이 {CV('ALL',R2S,'ny_n')}개 있습니다.",
         ev=[CR("ALL", U20, "n", "26S 모델 수"), CR("ALL", U20, "st", "26S 판매율"), CR("ALL", U20, "ly_st", "25S 마감 판매율"), CR("ALL", U20, "ex_top_st", "입고 1위 뺀 판매율"),
             CR("ALL", R2S, "n", "26S 모델 수"), CR("ALL", R2S, "st", "26S 판매율"), CR("ALL", R2S, "ly_st", "25S 마감 판매율"), CR("CHN", R2S, "st", "26S 판매율"), CR("CHN", R2S, "ly_st", "25S 마감 판매율"),
             CR("ALL", U20, "ny_n", "27S 발주 모델 수"), CR("ALL", R2S, "ny_n", "27S 발주 모델 수")]),
    dict(tag="전체 높음 · 두 해 확인", text=f"두 해 모두 높게 확인된 조합은 Water repellent × 원단 중량 180입니다. 이 조합 모델 {CV('ALL',W180,'n')}개의 판매율은 26S {f1(CV('ALL',W180,'st'))}%, 25S 마감 {f1(CV('ALL',W180,'ly_st'))}%였고, "
                                         f"입고가 가장 많은 모델을 빼도 26S {f1(CV('ALL',W180,'ex_top_st'))}%였습니다. 이 모델들은 가공 WR + TPU Lamination 모델과 같은 묶음입니다. 27S에는 원단 중량이 180으로 적힌 모델이 없어 이 조합에 걸리는 27S 모델도 없습니다.",
         ev=[CR("ALL", W180, "n", "26S 모델 수"), CR("ALL", W180, "st", "26S 판매율"), CR("ALL", W180, "ly_st", "25S 마감 판매율"), CR("ALL", W180, "ex_top_st", "입고 1위 뺀 판매율")]),
    dict(tag="한국 높음 · 두 해 확인", text=f"한국에서는 {W75} 조합 모델 {CV('KOR',W75,'n')}개의 판매율이 26S {f1(CV('KOR',W75,'st'))}%, 25S 마감 {f1(CV('KOR',W75,'ly_st'))}%로 두 해 모두 한국 평균보다 높았습니다. "
                                         f"27S에는 이 조합 모델이 {CV('KOR',W75,'ny_n')}개({'·'.join(CV('KOR',W75,'ny_codes'))}) 있는데, 3개 모두 중국에만 발주해 이 한국 결과는 27S 물량 판단에 쓰이지 않았습니다.",
         ev=[CR("KOR", W75, "n", "26S 모델 수"), CR("KOR", W75, "st", "26S 판매율"), CR("KOR", W75, "ly_st", "25S 마감 판매율"), CR("KOR", W75, "ny_n", "27S 발주 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="함께 쓰면 따로 볼 때보다 덜 낮음", text=f"{U20} 모델 {CV('ALL',U20,'n')}개의 26S 판매율 {f1(CV('ALL',U20,'st'))}%는 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',U20,'expect'))}%보다 {f1(CV('ALL',U20,'effect'))}%p 높았습니다. "
                                              f"20D 모델과 Ultra Light 모델이 대부분 겹치기 때문에, 두 사양이 함께 판매율을 더 깎는 것이 아니라 같은 초경량 모델 묶음이 낮았던 것으로 봅니다.",
         ev=[CR("ALL", U20, "n", "26S 모델 수"), CR("ALL", U20, "st", "26S 판매율"), CR("ALL", U20, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", U20)]),
]
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. 26S Outdoor × Over 모델 {oo['n_cy']}개의 판매율은 {f1(oo['st_cy'])}%였고, 이 실루엣은 27S에 Outdoor × Semi Over로 적혀 있습니다. "
                       f"27S Outdoor × Semi Over 발주 {n0(oso['ord_base'])}pcs는 26S Outdoor × Over 판매를 25S 마감 판매율로 팔 때 필요한 물량 {n0(oo['demand'])}pcs의 {od_ratio}배입니다. "
                       f"반대로 Sportive × Comfortable의 27S 발주 {n0(spc['ord_base'])}pcs는 필요 물량 {n0(spc['demand'])}pcs의 {spc['ord_vs_demand']}배이고, Wellness × Slim은 {wsl['ord_vs_demand']}배입니다. "
                       f"Outdoor × Over 안에서 평균과 8%p 이상 다른 사양은 3Layer 가공(모델 2개)처럼 모두 모델이 {max(x['n'] for c in O['cells'].values() for x in c['spec'])}개 이하라 신호로만 봅니다.",
                  ev=[CELL("Outdoor", "Over", "n_cy", "26S 모델 수"), CELL("Outdoor", "Over", "st_cy", "26S 판매율"), CELL("Outdoor", "Semi Over", "ord_base", "27S 발주(pcs)"), CELL("Outdoor", "Over", "demand", "필요 물량(pcs)"), od_ratio_ev,
                      CELL("Sportive", "Comfortable", "ord_base", "27S 발주(pcs)"), CELL("Sportive", "Comfortable", "demand", "필요 물량(pcs)"), CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CELL("Wellness", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), E(max(x['n'] for c in O['cells'].values() for x in c['spec']), "칸 안 사양의 최대 모델 수", "calc.own.cells.*.spec (센 수)"),
                      E(2, "3Layer 가공 모델 수", "calc.own.cells.Outdoor × Over.spec")])

# ── PART 2 시장 ──────────────────────────────────────────────────
_tf = ROOT / "research/ne" / f"tmall_{ITEM}_26S_products.json"
TMR = [r for r in json.loads(_tf.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"여성": r"女", "冲锋衣": r"冲锋衣", "三合一": r"三合一", "软壳": r"软壳", "防晒": r"防晒", "皮肤衣": r"皮肤衣", "立领": r"立领", "轻薄": r"轻薄|超薄|轻量",
       "连帽": r"连帽", "冰感": r"冰丝|凉感|冰感", "가을겨울": r"加绒|抓绒|棉服|羽绒"}
TM = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TM[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round(qq / len(mm_) / TM_PER * 100) if mm_ else None,
                 top=[dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"]) for r in sorted(mm_, key=lambda r: -r["sale_qty"])[:3]])
TMREF = "research/ne/tmall_WJ_26S_products.json (상품명 키워드, MLB 제외)"
TE = lambda k, f, lb: E(TM[k][f], f"티몰 {k} · {lb}", TMREF)

mu = MK["musinsa"]
ig = MK["insta"]
vc = MK["voc_cn"]
br = MK["brands"]
rd = MK["red"]["season"]
rdl = MK["red"]["latest"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
D_ = mu["design"]
gd = {r["value"]: r for r in G["axes"]["design"]["rows"]}
GE = lambda v, label, path: E(v, label, "gap." + path)
CW_ = PK["market"]["competitors"]["all_product_weighted"]["design"]["dist"]
vcross = {r["val"]: r for r in vc["cross"][0]["rows"]}
negev = lambda lb, i: neg[lb]["ev"][i][1]
NE = lambda lb, i, label: E(negev(lb, i), label, f"calc.market.voc_cn.overview.neg.{lb}.ev.{i}")
p2 = [
    dict(src="티몰", title="중국 티몰은 방풍 재킷 상품의 3할이 冲锋衣(Shell Jacket)였지만 상품당 판매량은 평균보다 적었고, 방풍·자외선 차단(防晒) 상품이 많았습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 바람막이·방풍 재킷 신상 판매량 상위 {n0(len(TMR))}개(MLB 제외)를 상품명 키워드로 나눴습니다. 冲锋衣(Shell Jacket)는 상품 수의 {f1(TM['冲锋衣']['n_pct'])}%로 가장 많았지만, "
             f"상품당 판매량을 전체 평균 100으로 놓으면 {TM['冲锋衣']['per_vs_all']}였고 三合一(겉감·안감 분리형)는 {TM['三合一']['per_vs_all']}였습니다. 반대로 防晒(자외선 차단) {TM['防晒']['per_vs_all']}, 皮肤衣(초경량 방풍 재킷) {TM['皮肤衣']['per_vs_all']}, "
             f"立领(스탠드 칼라) {TM['立领']['per_vs_all']}, 轻薄(얇고 가벼움) {TM['轻薄']['per_vs_all']}으로 평균보다 많이 팔렸습니다. 여성(女) 상품은 상품 수의 {f1(TM['여성']['n_pct'])}%, 판매량의 {f1(TM['여성']['qty_pct'])}%였습니다. "
             f"상위 상품에는 加绒(기모) 같은 가을·겨울 상품도 {f1(TM['가을겨울']['n_pct'])}% 섞여 있습니다.",
         compare="티몰에서 冲锋衣의 상품당 판매량이 적었던 결과는 MLB 26S Shell Jacket(3L·고어) 모델의 판매율이 낮았던 결과와 같습니다. "
                 "그러나 防晒·皮肤衣처럼 얇고 가벼운 상품이 많이 팔린 결과는 MLB 26S 20D × Ultra Light 모델의 중국 판매율이 두 해 모두 낮았던 결과와 다릅니다. 티몰 상위 초경량 상품은 蕉下·伯希和 같은 자외선 차단 전문 브랜드의 저가 상품이라, MLB 초경량 바람막이와 가격대와 손님층이 다르기 때문으로 봅니다.",
         use="28S 중국 초경량 모델은 MLB 자사 판매(두 해 낮음)로 판단하고, 티몰의 防晒 결과는 2027년 4월 27S 중국 판매율 점검 때 함께 봅니다.",
         ev=[E(len(TMR), "티몰 상품 수", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의"), TE("冲锋衣", "n_pct", "상품 수 비중(%)")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("冲锋衣", "三合一", "防晒", "皮肤衣", "立领", "轻薄")] +
            [TE("여성", "n_pct", "상품 수 비중(%)"), TE("여성", "qty_pct", "판매량 비중(%)"), TE("가을겨울", "n_pct", "상품 수 비중(%)")],
         imgs=[x for k in ("防晒", "冲锋衣") for x in TM[k]["top"][:2]], verdict={"2L": "자료 없음", "초경량": "다름", "Shell": "다름", "Sportive": "자료 없음"}),
    dict(src="무신사", title="무신사 랭킹은 windbreaker가 6할이었고, Shell Jacket은 가격 가운데값이 windbreaker보다 5만 원 넘게 높았습니다",
         saw=f"무신사 바람막이 랭킹 상품 {mu['n']}개(8/6~8/27) 중 windbreaker는 {f1(D_['windbreaker']['pct'])}%, Shell Jacket은 {f1(D_['Shell Jacket']['pct'])}%, anorak은 {f1(D_['anorak']['pct'])}%였습니다. "
             f"랭킹 점수 가운데값은 windbreaker {D_['windbreaker']['pts_med']:.1f}점, Shell Jacket {D_['Shell Jacket']['pts_med']:.1f}점, anorak {D_['anorak']['pts_med']:.1f}점이었고, "
             f"가격 가운데값은 Shell Jacket {n0(D_['Shell Jacket']['price_med'])}원, windbreaker {n0(D_['windbreaker']['price_med'])}원, anorak {n0(D_['anorak']['price_med'])}원이었습니다.",
         compare="무신사에서 windbreaker의 상품 수와 랭킹 점수가 가장 높았던 결과는 MLB 2L 커브 바람막이(TPU 라미네이션)의 판매율이 두 해 모두 높았던 결과와 같습니다. "
                 "Shell Jacket은 상품 수의 4분의 1이지만 랭킹 점수는 windbreaker보다 낮았습니다.",
         use="28S 한국 기본 구성은 2L 커브 바람막이 중심으로 두고, Shell Jacket은 시장 추가 모델의 시험 물량으로만 봅니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in ("windbreaker", "Shell Jacket", "anorak")] +
            [R(f"market.musinsa.design.{k}.pts_med", f"{k} 랭킹 점수 가운데값") for k in ("windbreaker", "Shell Jacket", "anorak")] +
            [R(f"market.musinsa.design.{k}.price_med", f"{k} 가격 가운데값(원)") for k in ("Shell Jacket", "windbreaker", "anorak")],
         verdict={"2L": "같음", "Shell": "확인 필요"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 두께·계절감 이야기가 그다음이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 두께·계절감을 말한 후기가 {f1(rv['두께·계절감']['mention_pct'])}%, 색상을 말한 후기가 {f1(rv['색상']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 낮은 평점 후기에는 소매가 크다는 내용과 얇아서 날씨가 추워지면 입기 어렵겠다는 내용이 있었습니다.",
         compare="두께·계절감 이야기가 많은 결과는 바람막이를 고를 때 원단 두께를 함께 본다는 뜻입니다. MLB 26S에서 얇은 20D × Ultra Light 모델의 판매율이 낮고 원단 중량 180 모델의 판매율이 높았던 결과와 방향이 같습니다.",
         use="28S 품평에서 소매 길이와 원단 두께(봄 초입에 입을 수 있는지)를 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["두께·계절감"]["mention_pct"], "두께·계절감 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"), E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"초경량": "같음"}),
    dict(src="경쟁사", title="경쟁사 카탈로그의 바람막이는 windbreaker가 7할, Shell Jacket이 4분의 1이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 바람막이 상품 {n0(br['n'])}개 중 windbreaker는 {f1(CW_['windbreaker'])}%, Shell Jacket은 {f1(CW_['Shell Jacket'])}%, anorak은 {f1(CW_['anorak'])}%였습니다(상품 수 가중). "
             f"경쟁사 Outdoor 라이프스타일 상품에서는 Shell Jacket이 {f1(next(x['mkt'] for x in G['ls_gaps'] if x['mlb_lifestyle'] == 'Outdoor' and x['value'] == 'Shell Jacket'))}%였고, 상품명 키워드로는 기능(쿨·드라이·UV)이 {f1(br['kw']['기능(쿨·드라이·UV)']['pct'])}%였습니다.",
         compare=f"MLB 28S 기본 구성의 Shell Jacket 비중은 {gd['Shell Jacket']['mlb28']}%로 경쟁사보다 작습니다. 그러나 MLB 26S Shell Jacket 모델의 판매율이 WJ 평균보다 크게 낮았으므로, 경쟁사 비중만으로 Shell Jacket 모델 수를 늘리지 않습니다. 경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품입니다.",
         use="경쟁사의 Shell Jacket 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성은 자사 판매로 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수")] + [E(CW_[k], f"경쟁사 {k} 비중(%, 상품 수 가중)", "pack.market.competitors.all_product_weighted.design.dist") for k in ("windbreaker", "Shell Jacket", "anorak")] +
            [E(next(x['mkt'] for x in G['ls_gaps'] if x['mlb_lifestyle'] == 'Outdoor' and x['value'] == 'Shell Jacket'), "경쟁사 Outdoor Shell Jacket 비중(%)", "gap.ls_gaps (Outdoor · Shell Jacket)"),
             R("market.brands.kw.기능(쿨·드라이·UV).pct", "경쟁사 기능 키워드 비중(%)")],
         verdict={"2L": "같음", "Shell": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 바람막이는 9할이 windbreaker였고, 핏은 모두 여유 있는 핏이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 windbreaker는 {f1(ig['design']['dist']['windbreaker'])}%, anorak은 {f1(ig['design']['dist']['anorak'])}%, Shell Jacket은 {f1(ig['design']['dist']['Shell Jacket'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건은 모두 여유(Semi Over 이상) 핏이었고, 기장은 숏(엉덩이) {f1(ig['len']['dist']['숏(엉덩이)'])}%, 크롭(허리선) {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare="인스타 착장에서 여유 핏 windbreaker가 대부분인 결과는 MLB 26S Outdoor × Over(27S Semi Over) 2L 커브 바람막이의 판매율이 높았던 결과와 같습니다. 반면 MLB 27S Sportive 모델은 모두 Comfortable 핏입니다.",
         use="28S 기본 구성의 Semi Over 2L 커브 바람막이는 유지하고, Sportive에는 Semi Over 핏 시험 모델을 추가합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("windbreaker", "anorak", "Shell Jacket")] +
            [R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), E(100, "여유 핏 비중(%)", "calc.market.insta.fit.dist"), R("market.insta.len.dist.숏(엉덩이)", "숏 기장 비중(%)"), R("market.insta.len.dist.크롭(허리선)", "크롭 기장 비중(%)")],
         verdict={"2L": "같음", "Sportive": "같음", "Shell": "다름"}),
    dict(src="RED", title="RED 착장 게시물은 Shell Jacket이 windbreaker보다 많았지만, 26S 기간 게시물은 12건뿐이었습니다",
         saw=f"샤오홍슈(RED) 26S 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, 수집은 8/4~8/31만 있음)에서 Shell Jacket은 {f1(rd['design']['dist']['Shell Jacket'])}%, windbreaker는 {f1(rd['design']['dist']['windbreaker'])}%였고, 핏은 여유(Semi Over 이상)가 {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다. "
             f"26S 판매 기간 뒤(9/3~12/8) 게시물 {rdl['posts']}건에서도 Shell Jacket이 {f1(rdl['design']['dist']['Shell Jacket'])}%였습니다.",
         compare="RED에서 Shell Jacket이 많았던 결과는 티몰 冲锋衣의 상품당 판매량이 적고 MLB 26S Shell Jacket 모델의 중국 판매율이 낮았던 결과와 다릅니다. RED 게시물은 표본이 작고, 9월 이후 게시물은 가을 착장이 섞여 있습니다.",
         use="28S 중국 Shell Jacket은 시장 추가 모델의 시험 물량으로만 넣고, 2027년 4월 27S 중국 판매율로 다시 봅니다.",
         ev=[R("market.red.season.posts", "RED 26S 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.Shell Jacket", "RED Shell Jacket 비중(%)"),
             R("market.red.season.design.dist.windbreaker", "RED windbreaker 비중(%)"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.latest.posts", "RED 9~12월 게시물 수"),
             R("market.red.latest.design.dist.Shell Jacket", "RED 9~12월 Shell Jacket 비중(%)")],
         verdict={"Shell": "같음", "Sportive": "같음"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 방풍·발수가 압도적으로 많았고, 불만은 '디자인이 예년과 비슷하다'가 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(바람막이 {vc['n_styles']}개 스타일)에서 칭찬은 '방풍·발수(防风防泼水)'가 {pos['防风防护与功能']['ev'][0][1]}건, '가볍다(轻盈不压身)'가 {pos['轻量感']['ev'][0][1]}건이었습니다. "
             f"불만은 '디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, '체형을 탄다(挑身材)'가 {negev('版型', 0)}건, '촉감이 뻣뻣하거나 답답하다(手感/体感欠佳)'가 {negev('面料与做工', 0)}건, "
             f"'색이 기본색 위주다(颜色偏基础)'가 {negev('配色', 0)}건, '색 선택이 적다(颜色选择少)'가 {negev('配色', 1)}건이었습니다. Outdoor 스타일의 '디자인이 비슷하다' 불만은 {vcross['Outdoor']['top_neg']['n']}건이었습니다.",
         compare="방풍·발수 칭찬이 가장 많은 결과는 MLB 26S 2L 커브 바람막이(TPU 라미네이션)의 판매율이 높았던 결과와 같습니다. 그러나 같은 Outdoor 스타일에 '예년과 비슷하다'는 불만이 몰려, 같은 실루엣을 그대로 반복하면 판매율이 떨어질 위험이 있습니다.",
         use="28S Outdoor 2L 커브 바람막이는 실루엣과 기능을 유지하되, 컬러와 디테일(지퍼·포켓·로고 배치)은 27S와 다르게 바꿉니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), E(pos["防风防护与功能"]["ev"][0][1], "방풍·발수 칭찬 수", "calc.market.voc_cn.overview.pos"),
             E(pos["轻量感"]["ev"][0][1], "가볍다 칭찬 수", "calc.market.voc_cn.overview.pos"), NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"), NE("版型", 0, "체형을 탐 불만 수"),
             NE("面料与做工", 0, "촉감 불만 수"), NE("配色", 0, "기본색 위주 불만 수"), NE("配色", 1, "색 선택 적음 불만 수"), E(vcross["Outdoor"]["top_neg"]["n"], "Outdoor 디자인이 비슷하다 불만 수", "calc.market.voc_cn.cross.lifestyle")],
         verdict={"2L": "같음", "초경량": "다름"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="2L", claim="TPU 라미네이션 2L 커브 바람막이는 두 해 모두 판매율이 높다", own="26S·25S 마감 모두 평균보다 높음(전체·한국·중국)", action=f"Outdoor 확대 후보 {CNT['up_od']}개의 한국 물량을 늘리고, 중국 제외 후보 물량을 TPU 2L 커브 모델로 옮길지 결정"),
    dict(key="초경량", claim="20D × Ultra Light 초경량 모델은 판매율이 낮다", own="26S·25S 마감 모두 낮음(전체·중국)", action=f"27S 모델 {CNT['ul27']}개 중 {CNT['cut_ul']}개 제외, 남은 {CNT['ul_hold']}개는 2027년 4월 27S 중국 판매율 점검"),
    dict(key="Shell", claim="시장에 많은 Shell Jacket이 MLB 기본 구성에는 적다", own="MLB 26S Shell Jacket(3L·고어) 판매율이 낮음(25S는 모델 1개라 26S만)", action="Wellness·Outdoor에 Shell Jacket을 시험 물량으로만 추가하고 모델 수는 결정 항목으로 둠"),
    dict(key="Sportive", claim="Sportive는 Comfortable보다 여유 핏이 맞다", own=f"26S Sportive × Over {f1(spo['st_cy'])}% · Comfortable {f1(spc['st_cy'])}%(모델 각 2개)", action="Sportive에 Semi Over 핏 시험 모델 추가, 27S Sportive × Comfortable 물량은 점검"),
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
ul_hold_c = q(ul_hold, "CHN")
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 제외 후보는 {CNT['cut']}개입니다. "
                     f"제외 후보 {CNT['cut']}개는 두 해 모두 판매율이 낮은 {U20} 조합 모델 {CNT['cut_ul']}개와 {R2S} 조합 모델 {CNT['cut_r2']}개입니다. "
                     f"확대 후보 {CNT['up']}개는 모두 한국 근거(한국 Ra-Lv3, 한국 {W75})로만 판정됐습니다. 유지(판단 보류)로 남은 {U20} 모델 {CNT['ul_hold']}개는 한국 Ra-Lv3 결과와 함께 걸려 제외되지 않았고, 이 모델들의 27S 중국 발주는 {n0(ul_hold_c)}pcs입니다.",
                ev=CE("n27", "up", "hold", "nob", "cut", "cut_ul", "cut_r2", "ul_hold") + [QE(ul_hold, "CHN", "유지(판단 보류) 20D × Ultra Light 모델 중국 27S 발주(pcs)")])
p4_qty = dict(text=f"28S 한국 물량은 27S 한국 발주와 같은 {n0(TOTK)}pcs입니다. 한국 제외 후보의 27S 발주 {n0(mv['KOR']['cut_qty'])}pcs를 한국 확대 후보 모델 {mv['KOR']['to_n']}개에 27S 발주 비율대로 나눴고, 모델마다 27S 발주의 50%까지만 늘리는 상한 안에 모두 들어갔습니다. "
                   f"중국은 제외 후보 27S 발주 {n0(mv['CHN']['cut_qty'])}pcs를 받을 중국 확대 후보가 없어, 28S 중국 물량은 27S 중국 발주 {n0(mv['CHN']['total27'])}pcs보다 {n0(mv['CHN']['reduce'])}pcs 적은 {n0(TOTC)}pcs입니다. "
                   "이 중국 물량을 TPU 2L 커브 모델로 옮길지는 PART 5에서 결정합니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + mv_ev)


def grp_q(mm):
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    return q27, q28


PRED = [("3AWJB0161", "3AWJO0171"), ("3AWJB0361", "3AWJO0371"), ("3FWJB0161", "3FWJO0171")]
GDEF = [
    ("Outdoor × Semi Over 2L 커브", up_od,
     (f"26S Outdoor × Over 모델 {oo['n_cy']}개의 판매율은 {f1(oo['st_cy'])}%였고, 같은 이름의 26S 모델인 {nm26('3AWJB0161')}은 {f1(CY['3AWJB0161']['st'])}%, {nm26('3AWJB0361')}은 {f1(CY['3AWJB0361']['st'])}%, "
      f"{nm26('3FWJB0161')}은 {f1(CY['3FWJB0161']['st'])}%였습니다. 이 계열의 가공 WR + TPU Lamination은 두 해 모두 판매율이 높았습니다(26S {f1(SV('FINISHING','WR + TPU Lamination','ALL','st'))}%).",
      [CELL("Outdoor", "Over", "n_cy", "26S 모델 수"), CELL("Outdoor", "Over", "st_cy", "26S 판매율"), CYE("3AWJB0161", "26S 판매율"), CYE("3AWJB0361", "26S 판매율"), CYE("3FWJB0161", "26S 판매율"),
       SR("FINISHING", "WR + TPU Lamination", "ALL", "st", "26S 판매율")]),
     [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if lab(s, "lifestyle") == "Outdoor" and lab(s, "FIT_INFO1") == "Over"][:6]),
    ("Sportive × Comfortable 스트레치", up_sp,
     (f"이 묶음은 한국 Ra-Lv3 하나로 확대 후보가 됐습니다. Sportive × Comfortable의 27S 발주는 26S 판매 기준 필요 물량의 {spc['ord_vs_demand']}배라, 리오더 순서는 Outdoor 묶음 뒤에 둡니다.",
      [CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
     [s["part_cd"] for s in CYL if lab(s, "lifestyle") == "Sportive"]),
]
rec_groups = []
for title, mm, (why, wev), ev26 in GDEF:
    if not mm:
        continue
    q27, q28 = grp_q(mm)
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)"), E(q28["KOR"] - q27["KOR"], "한국에 더한 물량(pcs)", "calc.plan.rows (합계)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    tail = ("2027년 4월 27S 한국 판매율이 한국 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다." if mm is up_od else
            "2027년 4월 27S 판매율이 지역 평균보다 낮으면 이 묶음에 더한 한국 물량을 Outdoor 묶음으로 돌릴지 정합니다.")
    qty_txt = (f"27S 모델 {len(mm)}개의 한국 물량을 27S 발주 {n0(q27['KOR'])}pcs에서 28S {n0(q28['KOR'])}pcs로 {n0(q28['KOR'] - q27['KOR'])}pcs 늘리고, 중국은 27S 발주대로 {n0(q28['CHN'])}pcs를 추천합니다. " + tail)
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
g0n = len(rec_groups[0]["codes"])
rec_intro = dict(text=f"28S에 추천하는 모델은 27S 발주 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개({cut_codes})를 뺀 {CNT['rec']}개입니다. 한국 제외 후보 물량을 확대 후보 {CNT['up']}개에 옮겨 확대 후보의 한국 물량을 {n0(add_reg['KOR'])}pcs 늘렸고, 중국은 늘린 물량이 없습니다. "
                      f"확대 후보는 라이프스타일 × 핏으로 나눠 26S 판매 근거가 맞는 순서로 놓았습니다. 첫 묶음인 Outdoor × Semi Over 2L 커브 모델 {g0n}개가 리오더를 가장 먼저 늘릴 묶음입니다.",
                 ev=CE("judged", "rec", "cut", "up") + [E(add_reg["KOR"], "한국 확대 후보에 더한 물량(pcs)", "calc.plan.rows (합계)"), E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")])

# 결정용 대안: 중국 제외 후보 물량을 중국 발주가 있는 확대 후보(TPU 2L 커브)에 같은 규칙(27S 발주 비례 · 모델당 +50% 상한)으로 나눌 때
_cutq = mv["CHN"]["cut_qty"]
_base = sum(m["ord_chn"] for m in up_chn)
alt_chn = {m["code"]: min(round(_cutq * m["ord_chn"] / _base), round(m["ord_chn"] * 0.5)) for m in up_chn}
if all(v < round(MM[c]["ord_chn"] * 0.5) for c, v in alt_chn.items()):   # 상한에 안 걸리면 반올림 차이를 가장 큰 모델에 맞춰 합계 = 제외 물량
    _big = max(alt_chn, key=alt_chn.get)
    alt_chn[_big] += _cutq - sum(alt_chn.values())
alt_sum = sum(alt_chn.values())
alt_txt = ", ".join(f"{nm27(c)} {n0(v)}pcs" for c, v in alt_chn.items())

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
    for i, x in enumerate(CO["fam_plan"][r]):
        if x["family"] == fam:
            return i, x
    raise KeyError(fam)


def FPR(r, fam, field, label):
    return R(f"color.fam_plan.{r}.{FP(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")


MKC = CO["market"]
color_blocks = [
    dict(tag="black · 두 해 높음", text=f"black 컬러 단위(스타일 × 컬러)의 판매율은 한국 26S {f1(FV('KOR','black','st'))}%(평균 {f1(CO['region']['KOR']['avg'])}%), 중국 26S {f1(FV('CHN','black','st'))}%(평균 {f1(CO['region']['CHN']['avg'])}%)로 두 지역 모두 평균보다 높았고, "
                                        f"25S 상품 누적 판매율도 한국 {f1(FV('KOR','black','ly_st'))}%, 중국 {f1(FV('CHN','black','ly_st'))}%로 같은 쪽이었습니다. black의 26S 판매 비중은 한국 {f1(MX('KOR','black')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','black')[1]['sale_pct'])}%로 가장 컸습니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"),
             FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FR("CHN", "black", "ly_st", "25S 상품 누적 판매율"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "black", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="grey · 두 해 낮음", text=f"grey 컬러 단위의 판매율은 한국 26S {f1(FV('KOR','grey','st'))}%, 25S 상품 누적 {f1(FV('KOR','grey','ly_st'))}%, 중국 26S {f1(FV('CHN','grey','st'))}%로 두 지역 모두 평균보다 낮았습니다. "
                                       f"그런데 한국 27S 발주의 grey 비중은 {f1(MX('KOR','grey')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','grey')[1]['sale_pct'])}%보다 큽니다.",
         ev=[FR("KOR", "grey", "st", "26S 판매율"), FR("KOR", "grey", "ly_st", "25S 상품 누적 판매율"), FR("CHN", "grey", "st", "26S 판매율"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="28S 컬러 물량", text=f"두 해 모두 확인된 컬러 계열(black 높음, grey 낮음)만 판매율 배수를 곱해 28S 컬러 물량을 나눴습니다. 한국 black 비중은 28S 기본 구성 기준 {f1(FP('KOR','black')[1]['pct27'])}%에서 {f1(FP('KOR','black')[1]['pct28'])}%로, "
                                   f"grey는 {f1(FP('KOR','grey')[1]['pct27'])}%에서 {f1(FP('KOR','grey')[1]['pct28'])}%로 바뀝니다. 중국 black은 {f1(FP('CHN','black')[1]['pct27'])}%에서 {f1(FP('CHN','black')[1]['pct28'])}%로, grey는 {f1(FP('CHN','grey')[1]['pct27'])}%에서 {f1(FP('CHN','grey')[1]['pct28'])}%로 바뀝니다.",
         ev=[FPR("KOR", "black", "pct27", "28S 기본 구성 27S 발주 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "grey", "pct27", "28S 기본 구성 27S 발주 비중(%)"), FPR("KOR", "grey", "pct28", "28S 비중(%)"),
             FPR("CHN", "black", "pct27", "28S 기본 구성 27S 발주 비중(%)"), FPR("CHN", "black", "pct28", "28S 비중(%)"), FPR("CHN", "grey", "pct27", "28S 기본 구성 27S 발주 비중(%)"), FPR("CHN", "grey", "pct28", "28S 비중(%)")]),
    dict(tag="시장 컬러 · 중국 VOC", text=f"무신사 바람막이 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%, white {MKC['musinsa']['dist']['white']}%였고, "
                                         f"경쟁사 상품 전체에서도 black {MKC['competitors']['all']['dist']['black']}%가 가장 많았습니다. 중국 매장에서는 '색이 기본색 위주다' 불만이 {negev('配色', 0)}건, '색 선택이 적다' 불만이 {negev('配色', 1)}건 나왔습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "grey", "white")] +
            [E(MKC["competitors"]["all"]["dist"]["black"], "경쟁사 black 비중(%)", "calc.color.market.competitors.all.dist.black"), NE("配色", 0, "기본색 위주 불만 수"), NE("配色", 1, "색 선택 적음 불만 수")]),
]
top_color = dict(text=f"black 컬러 단위의 판매율이 한국·중국 모두 두 해 평균보다 높고 grey는 두 해 낮았기 때문에, 28S 한국 black 비중을 {f1(FP('KOR','black')[1]['pct27'])}%에서 {f1(FP('KOR','black')[1]['pct28'])}%로 늘리고 grey 비중을 {f1(FP('KOR','grey')[1]['pct27'])}%에서 {f1(FP('KOR','grey')[1]['pct28'])}%로 줄입니다. "
                      f"중국 매장의 '색이 기본색 위주다' 불만({negev('配色', 0)}건)은 black을 늘리면서 기존 모델에 새 컬러를 하나씩 더할지 PART 5에서 함께 봅니다.",
                 ev=[FPR("KOR", "black", "pct27", "28S 기본 구성 27S 발주 비중(%)"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "grey", "pct27", "28S 기본 구성 27S 발주 비중(%)"), FPR("KOR", "grey", "pct28", "28S 비중(%)"),
                     NE("配色", 0, "기본색 위주 불만 수")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"FUNCTION_G": "기능", "DENIER_YARN": "원사 굵기", "FB_WEIGHT": "원단 중량", "FINISHING": "가공", "RA": "텍스처(Ra)", "GRAPHIC_DETAIL": "그래픽 세부", "GU": "광택", "PRDT_WEIGHT": "제품 무게감"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else (f"원단 중량 {t}" if col == "FB_WEIGHT" else t)))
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
    if col == "DENIER_YARN":
        regs.append("원사 굵기 칸에는 D·d 단위와 함께 75d+40d(두 원사를 합친 표기), N40 같은 값이 섞여 있어, 표기가 다른 값끼리는 굵기 순서로 비교하지 않았습니다.")
    if col == "FB_WEIGHT":
        regs.append("원단 중량 칸은 모델마다 값이 달라 같은 값을 가진 모델이 3개 이상인 값이 적습니다. 그래서 원단 중량 결과는 조합(Water repellent × 원단 중량 180)으로만 판단에 썼습니다.")
    if col == "FINISHING":
        regs.append(f"27S 가공 칸은 'Pd/wr/white Tpu Lami'처럼 염색 방식과 가공을 함께 적어 26S 값과 같은 라벨이 없습니다. 그래서 가공 결과로는 27S 모델 {CNT['n27']}개를 고를 수 없어, TPU 라미네이션 모델은 가공 문자열로 따로 셌습니다.")
        ev.append(E(CNT["n27"], "27S 발주 모델 수", "calc.models27 (센 수)"))
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
iw, aw = ADD["Wellness"]
io, ao = ADD["Outdoor"]
isp, asp = ADD["Sportive"]
ist, ast = ADD["Street(UNISEX)"]
NOSZ = [a["lifestyle"] for a in G["adds_nosize"]]
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"가공 WR + TPU Lamination 2L 커브 바람막이의 판매율이 26S {f1(SV('FINISHING','WR + TPU Lamination','ALL','st'))}%, 25S 마감 {f1(SV('FINISHING','WR + TPU Lamination','ALL','ly_st'))}%로 두 해 모두 WJ 평균(26S {f1(A['ALL'])}%, 25S {f1(LA['ALL'])}%)보다 높고 "
              f"{U20} 조합은 두 해 모두 낮았기 때문에, 28S에는 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개 모델을 추천하고 한국 제외 물량 {n0(mv['KOR']['moved'])}pcs를 Outdoor 2L 커브 중심의 확대 후보 {CNT['up']}개로 옮깁니다. "
              f"중국은 제외 물량 {n0(mv['CHN']['cut_qty'])}pcs를 받을 확대 후보가 없어 28S 물량이 {n0(TOTC)}pcs로 줄고, 한국은 {n0(TOTK)}pcs로 27S 발주와 같습니다.",
         ev=[SR("FINISHING", "WR + TPU Lamination", "ALL", "st", "26S 판매율"), SR("FINISHING", "WR + TPU Lamination", "ALL", "ly_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3]] + CE("cut", "rec", "up") + qty_ev + mv_ev),
    dict(text=f"{U20} 모델의 판매율이 두 해 모두 낮았는데도 한국 Ra-Lv3 결과와 함께 걸려 유지(판단 보류)로 남은 모델이 {CNT['ul_hold']}개(중국 27S 발주 {n0(ul_hold_c)}pcs)이기 때문에, 2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 이 모델들의 28S 물량을 가장 먼저 줄입니다. "
              f"같은 시점에 27S 발주가 26S 판매 기준 필요 물량의 {spc['ord_vs_demand']}배인 Sportive × Comfortable과 {wsl['ord_vs_demand']}배인 Wellness × Slim도 함께 점검합니다.",
         ev=CE("ul_hold") + [QE(ul_hold, "CHN", "유지(판단 보류) 20D × Ultra Light 모델 중국 27S 발주(pcs)"), CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Wellness", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
    top_color,
    dict(text=f"경쟁사 바람막이의 {f1(CW_['Shell Jacket'])}%와 무신사 랭킹의 {f1(D_['Shell Jacket']['pct'])}%가 Shell Jacket인데 MLB 28S 기본 구성은 {gd['Shell Jacket']['mlb28']}%이고, MLB 26S Shell Jacket 모델의 판매율은 {f1(sh26['st'])}%로 낮았기 때문에, "
              f"Shell Jacket은 Wellness·Outdoor에 시험 물량으로만 추가하고 기본 구성 모델 수는 늘리지 않습니다.",
         ev=[E(CW_["Shell Jacket"], "경쟁사 Shell Jacket 비중(%)", "pack.market.competitors.all_product_weighted.design.dist"), R("market.musinsa.design.Shell Jacket.pct", "무신사 Shell Jacket 비중(%)"),
             GE(gd["Shell Jacket"]["mlb28"], "MLB 28S Shell Jacket 비중(%)", "axes.design.Shell Jacket.mlb28"), AE("sh26", "st", "판매율")]),
]

trial_chn_all = sum(trial_c(a) for a in ADDS)
p5 = [
    dict(text=f"중국 제외 후보 {CNT['cut']}개의 27S 발주 {n0(mv['CHN']['cut_qty'])}pcs는 규칙상 받을 중국 확대 후보가 없어 28S에서 줄어듭니다. 그러나 가공 WR + TPU Lamination의 중국 판매율은 26S {f1(SV('FINISHING','WR + TPU Lamination','CHN','st'))}%, 25S 마감 {f1(SV('FINISHING','WR + TPU Lamination','CHN','ly_st'))}%로 두 해 모두 높았고, "
              f"27S 가공 칸 표기가 달라 이 결과가 판정에 걸리지 않았습니다. 같은 규칙(27S 발주 비례로 나누고 모델마다 27S 발주의 50%까지만 늘림)으로 중국 발주가 있는 TPU 2L 커브 확대 후보 {CNT['up_chn']}개에 나누면 {alt_txt}, 합계 {n0(alt_sum)}pcs를 옮길 수 있습니다. "
              f"다만 시장 추가 모델의 중국 시험 물량으로 이미 {n0(trial_chn_all)}pcs를 더했고, 두 모델의 27S 중국 발주도 {nm27('3AWJO0171')} {n0(MM['3AWJO0171']['ord_chn'])}pcs, {nm27('3AWJO0371')} {n0(MM['3AWJO0371']['ord_chn'])}pcs로 크기 때문에, "
              "맨 위 계획은 규칙대로 중국 물량을 줄였습니다. 2027년 4월 27S 중국 판매율에서 두 모델이 중국 평균보다 높으면 이 두 모델로 옮기는 안을 다시 봅니다.",
         ev=CE("cut", "up_chn") + [R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)"), SR("FINISHING", "WR + TPU Lamination", "CHN", "st", "26S 판매율"), SR("FINISHING", "WR + TPU Lamination", "CHN", "ly_st", "25S 마감 판매율"),
                                   E(trial_chn_all, "시장 추가 모델 중국 시험 물량 합계(pcs)", "계산: gap adds trial.CHN.total 합"),
                                   E(MM["3AWJO0171"]["ord_chn"], "3AWJO0171 27S 중국 발주(pcs)", "calc models27.ord_chn"), E(MM["3AWJO0371"]["ord_chn"], "3AWJO0371 27S 중국 발주(pcs)", "calc models27.ord_chn"),
                                   E(alt_sum, "TPU 2L 커브 확대 후보에 나눌 때 옮기는 중국 물량(pcs)", "계산: plan.moves.CHN.cut_qty 를 중국 발주가 있는 확대 후보에 27S 발주 비례 · +50% 상한")] +
            [E(v, f"{c} 중국에 옮기는 물량(pcs)", "계산: 27S 중국 발주 비례 · +50% 상한") for c, v in alt_chn.items()]),
    dict(text=f"{U20} 모델 가운데 유지(판단 보류)로 남은 {CNT['ul_hold']}개({'·'.join(m['code'] for m in ul_hold)})의 27S 중국 발주는 {n0(ul_hold_c)}pcs이고, 그중 {nm27('3AWJA0173')}이 {n0(MM['3AWJA0173']['ord_chn'])}pcs입니다. "
              f"26S 같은 조합 모델의 중국 판매율은 {f1(SV('DENIER_YARN','20D','CHN','st'))}%(20D 기준)였습니다. 2027년 4월 27S 중국 판매율이 중국 평균보다 낮으면 28S 중국 물량을 줄일지 정합니다.",
         ev=CE("ul_hold") + [QE(ul_hold, "CHN", "유지(판단 보류) 20D × Ultra Light 모델 중국 27S 발주(pcs)"), E(MM["3AWJA0173"]["ord_chn"], "3AWJA0173 중국 27S 발주(pcs)", "calc.models27.3AWJA0173.ord_chn"),
                             SR("DENIER_YARN", "20D", "CHN", "st", "26S 판매율")]),
    dict(text=f"27S Sportive 모델 {CNT['sp27']}개는 모두 Comfortable 핏이고, Sportive × Comfortable의 27S 발주 {n0(spc['ord_base'])}pcs는 26S 판매 기준 필요 물량 {n0(spc['demand'])}pcs의 {spc['ord_vs_demand']}배입니다. "
              f"26S Sportive 판매율은 Over 핏 {f1(spo['st_cy'])}%, Comfortable 핏 {f1(spc['st_cy'])}%(모델 각 {spo['n_cy']}개)였습니다. 2027년 4월 27S Sportive 판매율이 지역 평균보다 낮으면 28S Sportive × Comfortable 물량을 줄일지 정합니다.",
         ev=CE("sp27") + [CELL("Sportive", "Comfortable", "ord_base", "27S 발주(pcs)"), CELL("Sportive", "Comfortable", "demand", "필요 물량(pcs)"), CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                          CELL("Sportive", "Over", "st_cy", "26S 판매율"), CELL("Sportive", "Comfortable", "st_cy", "26S 판매율"), CELL("Sportive", "Over", "n_cy", "26S 모델 수")]),
    dict(text=f"27S Wellness × Slim 모델 {CNT['ws27']}개의 27S 발주는 26S 판매 기준 필요 물량의 {wsl['ord_vs_demand']}배입니다. 26S Wellness × Slim 모델은 {wsl['n_cy']}개뿐이었고 판매율은 {f1(wsl['st_cy'])}%였으며, Wellness × Over 모델 {wov['n_cy']}개는 {f1(wov['st_cy'])}%였습니다. "
              "MLB DNA는 Wellness에 Slim 핏을 권하지만 26S 판매로는 확인되지 않아, 2027년 4월 27S Wellness × Slim 판매율을 보고 28S 물량을 정합니다.",
         ev=CE("ws27") + [CELL("Wellness", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Wellness", "Slim", "n_cy", "26S 모델 수"), CELL("Wellness", "Slim", "st_cy", "26S 판매율"),
                          CELL("Wellness", "Over", "n_cy", "26S 모델 수"), CELL("Wellness", "Over", "st_cy", "26S 판매율")]),
    dict(text=f"시장 추가 계산은 Wellness에 Semi Over 핏 Shell Jacket {aw['n']}개(시험 물량 한국 {n0(trial_k(aw))}pcs, 중국 {n0(trial_c(aw))}pcs), Outdoor에 Comfortable 핏 Shell Jacket {ao['n']}개(한국 {n0(trial_k(ao))}pcs, 중국 {n0(trial_c(ao))}pcs)를 냈습니다. "
              f"그러나 MLB 26S Shell Jacket 모델 {sh26['n']}개의 판매율은 {f1(sh26['st'])}%였고, Outdoor 참고 모델인 {nm26(ao['ref']['part'])}의 판매율은 {f1(ao['ref']['st'])}%였습니다. "
              f"Wellness Shell Jacket을 계산대로 {aw['n']}개 넣을지, 1개(한국 {n0(aw['trial']['KOR']['per_model'])}pcs, 중국 {n0(aw['trial']['CHN']['per_model'])}pcs)로 줄일지 정합니다. 시험 물량은 같은 라이프스타일 26S 모델의 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값입니다.",
         ev=[AEV(iw, "n", "Wellness 시장 추가 모델 수"), AEV(iw, "trial.KOR.total", "Wellness 한국 시험 물량(pcs)"), AEV(iw, "trial.CHN.total", "Wellness 중국 시험 물량(pcs)"),
             AEV(io, "n", "Outdoor 시장 추가 모델 수"), AEV(io, "trial.KOR.total", "Outdoor 한국 시험 물량(pcs)"), AEV(io, "trial.CHN.total", "Outdoor 중국 시험 물량(pcs)"),
             AE("sh26", "n", "모델 수"), AE("sh26", "st", "판매율"), AEV(io, "ref.st", "Outdoor 참고 모델 26S 판매율"), AEV(iw, "trial.KOR.per_model", "Wellness 한국 모델당 시험 물량(pcs)"),
             AEV(iw, "trial.CHN.per_model", "Wellness 중국 모델당 시험 물량(pcs)"), E(1, "줄일 때 모델 수", "결정 대안"), E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")]),
    dict(text=f"Street 시장 추가 모델 {ast['n']}개의 시험 물량은 한국 {n0(trial_k(ast))}pcs뿐입니다. 참고 모델인 {nm26(ast['ref']['part'])}의 26S 판매가 {n0(ast['ref']['sale'])}pcs, 판매율이 {f1(ast['ref']['st'])}%였기 때문입니다. "
              "이 시험 모델을 넣을지, 넣지 않을지 정합니다.",
         ev=[AEV(ist, "n", "Street 시장 추가 모델 수"), AEV(ist, "trial.KOR.total", "Street 한국 시험 물량(pcs)"), AEV(ist, "ref.sale", "Street 참고 모델 26S 판매(pcs)"), AEV(ist, "ref.st", "Street 참고 모델 26S 판매율")]),
    dict(text="27S 작업지시서의 가공 칸은 26S와 다른 표기(염색 방식 + 가공)로 적혀 있고, 원단 중량 칸은 모델마다 값이 다르며, 핏 칸은 26S Over가 27S Semi Over로 바뀌었습니다. 28S 작업지시서에서 가공 표기를 26S 방식(WR + TPU Lamination)으로 맞출지 정합니다.",
         ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "Shell Jacket · 라이프스타일 × 핏: 라벨 판정 칸이 아니라서 팩 스타일 표의 26S·25S 입고와 판매를 그대로 더해 판매율을 냈습니다. Shell Jacket은 상품명에 3L·고어·3 IN 1이 들어 있거나 작업지시서 형태 칸이 Gore-tex·Chong feng yi인 모델입니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 받을 확대 후보가 없는 지역은 그만큼 줄어듭니다."]
gaps = ["27S 가공 칸은 'PD / C0 WR / Laminated(TPU)'처럼 26S와 다른 표기로 적혀, 두 해 모두 판매율이 높았던 WR + TPU Lamination 결과가 27S 모델 판정에 걸리지 않았습니다.",
        "핏 칸은 26S Over가 27S Semi Over로 바뀌어, Outdoor × Semi Over의 필요 물량 대비 배수는 26S Outdoor × Over 필요 물량으로 따로 계산했습니다.",
        "원단 중량 칸은 모델마다 값이 달라 표본이 작고, 원사 굵기 칸에는 75d+40d·N40 같은 표기가 섞여 있습니다.",
        f"텍스처(Ra) Ra-Lv3가 27S 모델 {CNT['n27']}개 가운데 {O['singles']['RA']['Ra-Lv3']['ny_n']}개에 있어, 한국 Ra-Lv3 결과로 확대 후보를 가르는 힘이 약합니다.",
        "RED(샤오홍슈) 26S 기간 게시물은 8/4~8/31 4주분 12건만 있습니다.",
        "티몰 상위 상품에는 加绒(기모) 같은 가을·겨울 상품이 섞여 있고, 경쟁사 카탈로그도 S/S와 F/W를 나누지 않습니다.",
        "무신사 랭킹은 26S 기간 중 8/6~8/27 4주분만 있습니다. 리드타임 주수(12주)는 임시값입니다.",
        "Oldmoney와 Street 여성 모델은 27S에 없어, 시장 차이는 계산했지만 참고 모델이 없어 시험 물량을 정하지 못했습니다(후보로만 둡니다).",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"가공 WR + TPU Lamination 2L 커브 바람막이의 판매율이 26S·25S 마감 두 해 모두 WJ 평균보다 높고 {U20} 조합은 두 해 모두 낮았기 때문에, 28S에는 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개 모델을 추천하고 한국 리오더는 Outdoor 2L 커브 모델부터 늘립니다.",
    f"· 물량 — 한국은 제외 물량 {n0(mv['KOR']['moved'])}pcs를 확대 후보로 옮겨 {n0(TOTK)}pcs로 27S 발주와 같고, 중국은 받을 확대 후보가 없어 {n0(mv['CHN']['reduce'])}pcs 줄어든 {n0(TOTC)}pcs입니다.",
    f"· 점검 — {U20} 모델 {CNT['ul_hold']}개가 유지(판단 보류)로 남아 중국 {n0(ul_hold_c)}pcs가 실려 있고, Sportive × Comfortable의 27S 발주는 필요 물량의 {spc['ord_vs_demand']}배입니다.",
    f"· 시장 — 경쟁사·무신사에 많은 Shell Jacket은 MLB 26S 판매율이 {f1(sh26['st'])}%로 낮아, Wellness·Outdoor에 시험 물량으로만 추가합니다.",
    f"· 컬러 — black은 두 해 높고 grey는 두 해 낮아, 한국 black 비중을 {f1(FP('KOR','black')[1]['pct28'])}%로 늘리고 grey 비중을 {f1(FP('KOR','grey')[1]['pct28'])}%로 줄입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("cut", "rec", "ul_hold") + [R("plan.moves.KOR.moved", "한국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"),
                                                  R("plan.moves.CHN.reduce", "중국에서 줄어드는 물량(pcs)"), QE(ul_hold, "CHN", "유지(판단 보류) 20D × Ultra Light 모델 중국 27S 발주(pcs)"),
                                                  CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), AE("sh26", "st", "판매율"), FPR("KOR", "black", "pct28", "28S 비중(%)"), FPR("KOR", "grey", "pct28", "28S 비중(%)")])

# 라벨값 이름에 든 숫자(20D·Ra-Lv3·2L·원단 중량 180·3 IN 1)를 근거 숫자로 붙인다
LBL_RX = [r"(\d)Layer", r"(\d+)[Dd]\b", r"Ra-Lv(\d)", r"(\d)L\b", r"원단 중량 (\d+)", r"(\d) IN 1", r"(\d+)d\+", r"N(\d+)\b", r"(\d+)K/"]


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


for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    add_lbl(x, ("saw",))

out = dict(stem=STEM, title="WJ 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21", top1_label="가공",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"중국 제외 후보 물량 {n0(mv['CHN']['cut_qty'])}pcs를 줄일까, TPU 2L 커브 모델 2개로 옮길까?", options=["규칙대로 중국 물량을 줄입니다", "TPU 2L 커브 모델 2개로 옮깁니다"],
                    recommend="규칙대로 중국 물량을 줄입니다", why=p5[0]["text"], replaces="chn_left"),
               dict(question=f"Wellness Shell Jacket 시험 모델을 {aw['n']}개 넣을까?", options=[f"계산대로 {aw['n']}개 넣습니다", "1개로 줄여 테스트해 봅니다"],
                    recommend="1개로 줄여 테스트해 봅니다", why=p5[4]["text"]),
           ],
           cut_note=dict(text=f"27S 모델 {CNT['cut']}개({cut_codes})는 발주한 지역에서 판매율이 두 해 모두 낮은 {U20} 또는 {R2S} 조합에만 해당해 28S 추천에서 뺐습니다. "
                              f"{CNT['cut_chn_only']}개는 중국에만 발주한 모델이고, 한국 27S 발주 {n0(mv['KOR']['cut_qty'])}pcs는 한국 확대 후보 모델로 옮겼으며 중국 27S 발주 {n0(mv['CHN']['cut_qty'])}pcs는 받을 확대 후보가 없어 줄었습니다.",
                         ev=CE("cut", "cut_chn_only") + [R("plan.moves.KOR.cut_qty", "한국 제외 후보 27S 발주 합계(pcs)"), R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)")]))
add_lbl(out["cut_note"])
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "alt", alt_chn, alt_sum, "sh26", sh26, "sh25", sh25, "tp26", tp26, "adds", [(a["lifestyle"], a["n"], a["trial"]) for a in ADDS], "nosize", NOSZ)
