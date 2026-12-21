"""12/21 새 판 PQ_28S(카라 티셔츠 · 피케) 원고 — ne_write_SWT.py · ne_write_TO.py 와 같은 틀·출력 형식.
숫자는 review/new/PQ_28S_calc.json · 팩(new/r79/override/packs/PQ_28S.json) · research/ne/gap_PQ_28S.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
PQ 사정
  - 26S 모델 21개 · 25S 22개 · 27S 22개. 라벨 판정 컬럼(RA · GRAPHIC · GRAPHIC_DETAIL)에서 두 해 확인 라벨값·조합이 0개라,
    27S 모델 판정은 근거 없음 21개 · 27S 발주 없음 1개다. 늘리거나 뺄 모델이 없다(rec.groups 비움).
  - 판정 칸 밖의 넥(Open Collar)·조직(Single Jersey·Jacquard)·핏(Over)을 팩 스타일 표에서 지역별로 합산해 근거로 쓴다.
    판매율은 지역별(한국·중국)로만 비교한다(지역 합산 판매율은 기타 지역이 빠져 PQ 전체 평균과 기준이 다름).
  - 중국 매장 조사(VOC)는 PQ 응답이 없다. 27S 상품명의 '웰니스'와 라이프스타일 라벨(Sportive)이 다른 모델이 있어, 라벨값은 RAW 그대로 쓴다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_PQ.py  →  analysis/new/PQ_28S.json
"""
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "PQ_28S", "PQ"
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


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def R(path, label):
    return {"ref": "calc." + path, "value": get(path), "label": label}


def E(value, label, ref):
    return {"ref": ref, "value": value, "label": label}


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{O['singles'][col][val]['name']} · {RN_[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"


# ── 팩 스타일 표 합산(판정 칸 밖: 넥 · 조직 · 핏 · 기장 · 라이프스타일) ─────
def agg(rows, flt, ly=False):
    s = dict(n=0, KORs=0.0, KORa=0.0, CHNs=0.0, CHNa=0.0, KORn=0, CHNn=0)
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
    for x in rows:
        if not flt(x):
            continue
        s["n"] += 1
        for r in ("KOR", "CHN"):
            g = (x.get("reg") or {}).get(r) or {}
            s[r + "s"] += g.get(fs) or 0
            s[r + "a"] += g.get(fa) or 0
            s[r + "n"] += 1 if (g.get(fs) or 0) > 0 else 0
    st = lambda a, b: round(a * 100 / b, 1) if b else None
    return dict(n=s["n"], KOR=st(s["KORa"], s["KORs"]), CHN=st(s["CHNa"], s["CHNs"]), KORn=s["KORn"], CHNn=s["CHNn"], KORs=round(s["KORs"]), CHNs=round(s["CHNs"]))


lab = lambda x, k: (x.get("labels") or {}).get(k)
AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


L_ = lambda k, v: (lambda x: lab(x, k) == v)
oc26 = A_("oc26", "26S Open Collar", L_("NECK_TYPE", "Open Collar"))
oc25 = A_("oc25", "25S Open Collar", L_("NECK_TYPE", "Open Collar"), ly=True)
sj26 = A_("sj26", "26S Single Jersey 조직", L_("WEAVE", "Single Jersey"))
sj25 = A_("sj25", "25S Single Jersey 조직", L_("WEAVE", "Single Jersey"), ly=True)
jq26 = A_("jq26", "26S Jacquard 조직", L_("WEAVE", "Jacquard"))
jq25 = A_("jq25", "25S Jacquard 조직", L_("WEAVE", "Jacquard"), ly=True)
pk26 = A_("pk26", "26S Pique 조직", L_("WEAVE", "Pique"))
pk25 = A_("pk25", "25S Pique 조직", L_("WEAVE", "Pique"), ly=True)
ov26 = A_("ov26", "26S Over 핏", L_("FIT_INFO1", "Over"))
ov25 = A_("ov25", "25S Over 핏", L_("FIT_INFO1", "Over"), ly=True)
cp26 = A_("cp26", "26S Crop 기장", L_("LENGTH_NM", "Crop"))
cp25 = A_("cp25", "25S Crop 기장", L_("LENGTH_NM", "Crop"), ly=True)
wl26 = A_("wl26", "26S Wellness", L_("lifestyle", "Wellness"))
wl25 = A_("wl25", "25S Wellness", L_("lifestyle", "Wellness"), ly=True)
om26 = A_("om26", "26S Oldmoney", L_("lifestyle", "Oldmoney"))
om25 = A_("om25", "25S Oldmoney", L_("lifestyle", "Oldmoney"), ly=True)
sp26 = A_("sp26", "26S Sportive", L_("lifestyle", "Sportive"))
sp25 = A_("sp25", "25S Sportive", L_("lifestyle", "Sportive"), ly=True)
un26 = A_("un26", "26S UNISEX", L_("gender", "UNISEX"))
un25 = A_("un25", "25S UNISEX", L_("gender", "UNISEX"), ly=True)
wo26 = A_("wo26", "26S WOMEN'S", L_("gender", "WOMEN'S"))
wo25 = A_("wo25", "25S WOMEN'S", L_("gender", "WOMEN'S"), ly=True)
tot26 = A_("tot26", "26S PQ 전체", lambda x: True)
tot25 = A_("tot25", "25S PQ 전체", lambda x: True, ly=True)

# 27S 구성(팩 ny_all · calc.models27)
N_ = lambda k, v: [m for m in M if lab(NY[m["code"]], k) == v]
oc27, sj27, jq27, pk27 = N_("NECK_TYPE", "Open Collar"), N_("WEAVE", "Single Jersey"), N_("WEAVE", "Jacquard"), N_("WEAVE", "Pique")
rib27, ptl27 = N_("WEAVE", "Rib"), N_("WEAVE", "Pointelle")
ov27, so27 = N_("FIT_INFO1", "Over"), N_("FIT_INFO1", "Semi Over")
cp27, sc27 = N_("LENGTH_NM", "Crop"), N_("LENGTH_NM", "Semi Crop")
om27, wl27 = N_("lifestyle", "Oldmoney"), N_("lifestyle", "Wellness")
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")
jq_x = q(jq27, "CHN") / jq26["CHNs"]
kor_drop = (1 - tot26["KORs"] / tot25["KORs"]) * 100
oc_kshare = q(oc27, "KOR") * 100 / q(M, "KOR")

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "PQ 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "PQ 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
reg_avg_ev = [avg_ev[1], avg_ev[2], avg_ev[4], avg_ev[5]]
dp = lambda a, b: round(a - b, 1)
DPE = lambda v, label: E(v, label, "계산: 판매율 − 지역 평균")
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
nob_m = ms("근거 없음")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": 0, "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "oc27": len(oc27), "sj27": len(sj27), "jq27": len(jq27), "pk27": len(pk27), "rib27": len(rib27), "ptl27": len(ptl27), "ov27": len(ov27), "so27": len(so27),
       "cp27": len(cp27), "sc27": len(sc27), "om27": len(om27), "wl27": len(wl27)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수",
      "oc27": "27S Open Collar 모델 수", "sj27": "27S Single Jersey 모델 수", "jq27": "27S Jacquard 모델 수", "pk27": "27S Pique 모델 수", "rib27": "27S Rib 모델 수", "ptl27": "27S Pointelle 모델 수",
      "ov27": "27S Over 핏 모델 수", "so27": "27S Semi Over 핏 모델 수", "cp27": "27S Crop 기장 모델 수", "sc27": "27S Semi Crop 기장 모델 수", "om27": "27S Oldmoney 모델 수", "wl27": "27S Wellness 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
oc_ev = [AE("oc26", "n", "모델 수"), AE("oc26", "KOR", "한국 판매율"), AE("oc26", "CHN", "중국 판매율"), AE("oc25", "n", "모델 수"), AE("oc25", "KOR", "한국 마감 판매율"), AE("oc25", "CHN", "중국 마감 판매율")]
jq_ev = [QE(jq27, "CHN", "27S Jacquard 중국 발주(pcs)"), AE("jq26", "CHNs", "중국 입고(pcs)"), E(round(jq_x, 1), "27S Jacquard 중국 발주 ÷ 26S Jacquard 중국 입고(배)", "계산: 위 두 값")]

# ── 라이프스타일 × 핏 칸(팩 scale) ─────────────────────────────────
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
OVD = lambda ls, ft: CELLS[ci(ls, ft)]["ord_vs_demand"]
CVE = lambda ls, ft: CELL(ls, ft, "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 카라 티셔츠(PQ) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"PQ는 26S 모델 {O['n26']}개, 25S 모델 {O['n25']}개, 27S 발주 모델 {O['n27']}개입니다. 라벨 판정 컬럼은 텍스처, 그래픽, 그래픽 세부 {len(O['cols'])}개뿐이고, 세 컬럼 모두 두 해 연속 평균과 차이 나는 값이 없었습니다. "
                     "그래서 넥 타입·조직·핏·기장·라이프스타일은 팩 스타일 표에서 지역별로 따로 합산했고, 모델이 적은 값은 '신호'로 적었습니다.",
                ev=avg_ev + [R("own.n26", "26S PQ 모델 수"), R("own.n25", "25S PQ 모델 수"), R("own.n27", "27S PQ 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. "
                      "넥 타입처럼 판정 컬럼이 아닌 값은 한국과 중국을 나눠 26S·25S 입고와 판매를 더해 판매율을 냈습니다.",
                 ev=[], nocheck=True)

oc_dk26, oc_dk25, oc_dc26, oc_dc25 = dp(oc26["KOR"], A["KOR"]), dp(oc25["KOR"], LA["KOR"]), dp(oc26["CHN"], A["CHN"]), dp(oc25["CHN"], LA["CHN"])
jq_dc26, jq_dc25 = dp(jq26["CHN"], A["CHN"]), dp(jq25["CHN"], LA["CHN"])
singles = [
    dict(tag="넥 · 두 해 높음 · 신호", text=f"Open Collar 모델의 판매율은 한국이 26S {f1(oc26['KOR'])}%, 25S 마감 {f1(oc25['KOR'])}%, 중국이 26S {f1(oc26['CHN'])}%, 25S 마감 {f1(oc25['CHN'])}%로 두 지역 모두 두 해 연속 평균보다 높았습니다(한국 평균 {f1(A['KOR'])}%·{f1(LA['KOR'])}%, 중국 평균 {f1(A['CHN'])}%·{f1(LA['CHN'])}%). "
                                      f"다만 Open Collar 모델은 26S {oc26['n']}개, 25S {oc25['n']}개뿐이고 한국에 입고된 모델은 26S {oc26['KORn']}개, 25S {oc25['KORn']}개라 신호로 봅니다. 27S는 Open Collar 모델을 {oc26['n']}개에서 {CNT['oc27']}개로 늘렸고, 발주는 한국 {n0(q(oc27, 'KOR'))}pcs, 중국 {n0(q(oc27, 'CHN'))}pcs입니다.",
         ev=oc_ev + reg_avg_ev + [AE("oc26", "KORn", "한국 입고 모델 수"), AE("oc25", "KORn", "한국 입고 모델 수"), QE(oc27, "KOR", "27S Open Collar 한국 발주(pcs)"), QE(oc27, "CHN", "27S Open Collar 중국 발주(pcs)")] + CE("oc27")),
    dict(tag="조직 · 한국 두 해 낮음 · 신호", text=f"Single Jersey 조직 모델의 한국 판매율은 26S {f1(sj26['KOR'])}%, 25S 마감 {f1(sj25['KOR'])}%로 두 해 모두 한국 평균보다 낮았습니다. 중국 판매율은 26S {f1(sj26['CHN'])}%로 낮았지만 25S 마감은 {f1(sj25['CHN'])}%로 중국 평균과 비슷해 두 해가 엇갈립니다. "
                                            f"Single Jersey 모델은 26S {sj26['n']}개, 25S {sj25['n']}개뿐입니다. 26S 판매율이 가장 낮았던 여성 바시티 스포티브 저지 카라 티셔츠(3FPQV0763)는 전체 {f1(CY['3FPQV0763']['st'])}%였습니다. 27S Single Jersey 모델은 {CNT['sj27']}개이고 발주는 한국 {n0(q(sj27, 'KOR'))}pcs, 중국 {n0(q(sj27, 'CHN'))}pcs입니다.",
         ev=[AE("sj26", "KOR", "한국 판매율"), AE("sj25", "KOR", "한국 마감 판매율"), AE("sj26", "CHN", "중국 판매율"), AE("sj25", "CHN", "중국 마감 판매율"), AE("sj26", "n", "모델 수"), AE("sj25", "n", "모델 수"),
             E(CY["3FPQV0763"]["st"], "3FPQV0763 26S 판매율", "pack.internal.styles.cy_all.3FPQV0763.st"), QE(sj27, "KOR", "27S Single Jersey 한국 발주(pcs)"), QE(sj27, "CHN", "27S Single Jersey 중국 발주(pcs)")] + CE("sj27")),
    dict(tag="조직 · 중국 두 해 조금 높음", text=f"Jacquard 조직 모델의 중국 판매율은 26S {f1(jq26['CHN'])}%, 25S 마감 {f1(jq25['CHN'])}%로 두 해 모두 중국 평균보다 {f1(jq_dc26)}%p, {f1(jq_dc25)}%p 높았습니다. 차이가 판정 기준 5%p보다 작아 '높음'으로 판정하지는 않았습니다. "
                                         f"한국은 26S {f1(jq26['KOR'])}%(모델 {jq26['KORn']}개), 25S 마감 {f1(jq25['KOR'])}%(모델 {jq25['KORn']}개)로 두 해가 엇갈립니다. "
                                         f"27S는 Jacquard 모델 {CNT['jq27']}개에 중국 {n0(q(jq27, 'CHN'))}pcs를 발주했는데, 이 발주는 26S Jacquard 중국 입고 {n0(jq26['CHNs'])}pcs의 {f1(jq_x)}배입니다.",
         ev=[AE("jq26", "CHN", "중국 판매율"), AE("jq25", "CHN", "중국 마감 판매율"), DPE(jq_dc26, "26S Jacquard 중국 − 중국 평균(%p)"), DPE(jq_dc25, "25S Jacquard 중국 − 중국 평균(%p)"), E(5, "판정 기준 차이(%p)", "규칙"),
             AE("jq26", "KOR", "한국 판매율"), AE("jq26", "KORn", "한국 입고 모델 수"), AE("jq25", "KOR", "한국 마감 판매율"), AE("jq25", "KORn", "한국 입고 모델 수")] + jq_ev + CE("jq27")),
    dict(tag="핏 · 한국 25S 낮음 · 신호", text=f"Over 핏 모델의 한국 판매율은 25S 마감 {f1(ov25['KOR'])}%(한국 입고 모델 {ov25['KORn']}개)로 한국 평균 {f1(LA['KOR'])}%보다 낮았고, 26S에는 한국 입고 모델이 {ov26['KORn']}개뿐이라 {f1(ov26['KOR'])}%를 두 해 비교에 쓰기 어렵습니다. "
                                         f"중국 Over 판매율은 26S {f1(ov26['CHN'])}%, 25S 마감 {f1(ov25['CHN'])}%로 두 해 모두 중국 평균보다 낮았습니다. 27S는 Over 모델을 {CNT['ov27']}개로 줄이고, 26S에 없던 Semi Over 모델 {CNT['so27']}개(한국 {n0(q(so27, 'KOR'))}pcs)를 새로 넣었습니다.",
         ev=[AE("ov25", "KOR", "한국 마감 판매율"), AE("ov25", "KORn", "한국 입고 모델 수"), avg_ev[4], AE("ov26", "KORn", "한국 입고 모델 수"), AE("ov26", "KOR", "한국 판매율"), AE("ov26", "CHN", "중국 판매율"), AE("ov25", "CHN", "중국 마감 판매율"),
             QE(so27, "KOR", "27S Semi Over 한국 발주(pcs)")] + CE("ov27", "so27")),
    dict(tag="기장 · 라이프스타일 · 엇갈림", text=f"Crop 기장 모델의 한국 판매율은 26S {f1(cp26['KOR'])}%로 한국 평균보다 낮았지만 25S 마감은 {f1(cp25['KOR'])}%로 한국 평균보다 높아 두 해가 엇갈립니다. 26S 여성 베이직 크롭 카라 티셔츠(3FPQB0163)는 한국 입고 {n0(CY['3FPQB0163']['reg']['KOR']['stor'])}pcs에 한국 판매율 {f1(CY['3FPQB0163']['kor_st'])}%였습니다. "
                                            f"Wellness 모델의 중국 판매율은 26S {f1(wl26['CHN'])}%, 25S 마감 {f1(wl25['CHN'])}%로 두 해 모두 중국 평균 이상이었지만, 27S Wellness 모델 {CNT['wl27']}개의 한국 발주는 {n0(q(wl27, 'KOR'))}pcs뿐입니다.",
         ev=[AE("cp26", "KOR", "한국 판매율"), AE("cp25", "KOR", "한국 마감 판매율"), E(round(CY["3FPQB0163"]["reg"]["KOR"]["stor"]), "3FPQB0163 한국 입고(pcs)", "pack.internal.styles.cy_all.3FPQB0163.reg.KOR.stor"),
             E(CY["3FPQB0163"]["kor_st"], "3FPQB0163 한국 판매율", "pack.internal.styles.cy_all.3FPQB0163.kor_st"), AE("wl26", "CHN", "중국 판매율"), AE("wl25", "CHN", "중국 마감 판매율"), QE(wl27, "KOR", "27S Wellness 한국 발주(pcs)")] + CE("wl27")),
]
combos = []
effects = []
cells_note = dict(text="라이프스타일 × 핏 칸 안에서 두 해 확인된 사양이 없어 칸 안 사양은 비교하지 않았습니다. 대신 27S 발주 합계를 '26S만큼 팔고 25S 마감 판매율을 낼 때 필요한 물량'과 비교했습니다. "
                       f"27S 발주는 Wellness × Slim에서 필요 물량의 {OVD('Wellness', 'Slim')}배, Sportive × Over에서 필요 물량의 {OVD('Sportive', 'Over')}배, Sportive × Comfortable에서 필요 물량의 {OVD('Sportive', 'Comfortable')}배로 모자랐고, "
                       f"Sportive × Slim에서는 필요 물량의 {OVD('Sportive', 'Slim')}배였습니다. 27S Sportive × Slim 모델에는 상품명에 '웰니스'가 붙은 여성 골지·오픈카라 모델이 많아, 26S Wellness × Slim에 있던 사양이 27S 라벨로는 Sportive × Slim 칸에 들어간 것으로 봅니다.",
                  ev=[CVE("Wellness", "Slim"), CVE("Sportive", "Over"), CVE("Sportive", "Comfortable"), CVE("Sportive", "Slim")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TK = {k: K_(k) for k in ("여성", "남성", "기능", "운동", "스트라이프", "럭비", "니트", "피케", "Slim", "Over")}
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{TK[k]}.{f}", f"티몰 {TK[k]} · {lb}")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
bp = lambda pfx: f1(br["kw"][BK(pfx)]["pct"])
MKW = lambda pfx: next(k for k in mu["kw"] if k.startswith(pfx))
MKE = lambda pfx: R(f"market.musinsa.kw.{MKW(pfx)}", f"무신사 {MKW(pfx)} 상품 수")
D_ = mu["design"]
GA = {k: {r["value"]: r for r in a["rows"]} for k, a in G["axes"].items()}
GE = lambda v, label, path: E(v, label, "gap." + path)
reg_g, rug_g, stp_g, gp_g = GA["fit"]["레귤러"], GA["design"]["rugby shirt"], GA["pattern"]["stripe"], GA["pattern"]["graphic_print"]
NV = {t["kwd"]: (i, t) for i, t in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' · {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
p2 = [
    dict(src="티몰", title="중국 티몰 카라 티셔츠는 남성 상품이 판매량의 절반 넘게 차지했고, 기능·스트라이프 상품의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 PQ 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. 남성(男) 상품이 상품 수의 {f1(tm[TK['남성']]['n_pct'])}%, 판매량의 {f1(tm[TK['남성']]['qty_pct'])}%였고, "
             f"상품당 판매량을 전체 평균 100으로 놓으면 남성 {tm[TK['남성']]['per_vs_all']}, 여성(女) {tm[TK['여성']]['per_vs_all']}이었습니다. "
             f"기능(速干·凉感·冰丝·防晒) 상품은 {tm[TK['기능']]['per_vs_all']}, 스트라이프(条纹) 상품은 {tm[TK['스트라이프']]['per_vs_all']}로 평균보다 많았고, 니트(针织) {tm[TK['니트']]['per_vs_all']}, 피케(珠地) {tm[TK['피케']]['per_vs_all']}로 평균보다 적었습니다. "
             f"Slim(修身·紧身)은 {tm[TK['Slim']]['per_vs_all']}, Over(宽松·oversize)는 {tm[TK['Over']]['per_vs_all']}였습니다.",
         compare="티몰은 남성 상품과 기능 상품이 중심입니다. MLB 중국 Jacquard 판매율은 두 해 모두 중국 평균보다 조금 높았지만, 티몰에서는 니트·피케 같은 조직감 상품의 상품당 판매량이 평균보다 적어 방향이 다릅니다.",
         use="28S 중국 구성은 27S 발주대로 두고, 티몰에서 많이 팔린 기능 소재와 스트라이프는 시장 추가 모델 후보로만 봅니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의"), TR_("남성", "n_pct", "상품 수 비중(%)"), TR_("남성", "qty_pct", "판매량 비중(%)")] +
            [TR_(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("남성", "여성", "기능", "스트라이프", "니트", "피케", "Slim", "Over")],
         verdict={"Open Collar": "자료 없음", "Single Jersey": "자료 없음", "Jacquard": "다름", "Over": "확인 필요"}),
    dict(src="무신사", title="무신사 카라 티셔츠 랭킹은 기본 폴로가 절반이었고, 럭비 셔츠는 랭킹 점수가 폴로의 절반이었습니다",
         saw=f"무신사 카라 티셔츠 랭킹 상품 {mu['n']}개(8/6~8/27) 중 polo shirt가 {f1(D_['polo shirt']['pct'])}%, rugby shirt가 {f1(D_['rugby shirt']['pct'])}%였고, 랭킹 점수 가운데값은 polo shirt {D_['polo shirt']['pts_med']:.1f}점, rugby shirt {D_['rugby shirt']['pts_med']:.1f}점이었습니다. "
             f"상품명 키워드로는 피케 {mu['kw'][MKW('피케')]}개, Rib {mu['kw'][MKW('Rib')]}개, 스트라이프 {mu['kw'][MKW('스트라이프')]}개, 럭비 {mu['kw'][MKW('럭비')]}개였고, 오픈카라와 자카드 상품은 없었습니다.",
         compare="무신사 상위에 오픈카라·자카드 상품이 없다는 결과는 MLB Open Collar·Jacquard 모델과 겹치는 경쟁 상품이 적다는 뜻입니다. 기본 피케 폴로가 랭킹의 중심이라는 결과는 MLB Pique 모델의 중국 판매율이 두 해 모두 중국 평균 수준이었던 결과와 맞습니다.",
         use="28S 한국 구성에서 Open Collar 모델은 27S 발주대로 유지하고, 럭비 셔츠는 시장 추가 모델 후보로 봅니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in ("polo shirt", "rugby shirt")] +
            [R(f"market.musinsa.design.{k}.pts_med", f"{k} 랭킹 점수 가운데값") for k in ("polo shirt", "rugby shirt")] + [MKE(k) for k in ("피케", "Rib", "스트라이프", "럭비")],
         verdict={"Open Collar": "확인 필요", "Single Jersey": "자료 없음", "Jacquard": "확인 필요", "Over": "자료 없음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 절반이었고, 낮은 평점 후기에는 넥 파임과 더운 원단 불만이 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 컬러는 {f1(rv['색상']['mention_pct'])}%, 촉감·소재는 {f1(rv['촉감·소재']['mention_pct'])}%, 두께·계절감은 {f1(rv['두께·계절감']['mention_pct'])}%였습니다. "
             "낮은 평점 후기에는 '천이 덥고 헐렁하다', '넥라인이 파여 단추 하나만 풀어도 내려온다', '밝은색 속옷이 비친다'는 내용이 있었고, 높은 평점 후기는 오버핏·세미 오버핏을 정사이즈로 입기 좋다고 칭찬했습니다.",
         compare="한국 고객은 카라 티셔츠의 핏과 넥 모양을 가장 많이 말했습니다. MLB 25S 한국 Over 판매율은 낮았지만 무신사 높은 평점 후기는 세미 오버핏을 칭찬해, 27S Semi Over 모델이 이 사이를 겨냥한 구성인지는 27S 판매율로 확인해야 합니다.",
         use="28S 품평에서 Open Collar 모델의 넥 파임 깊이와 원단 비침을 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "촉감·소재", "두께·계절감")],
         verdict={"Open Collar": "확인 필요", "Single Jersey": "자료 없음", "Jacquard": "자료 없음", "Over": "다름"}),
    dict(src="경쟁사", title="경쟁사 카라 티셔츠는 레귤러 핏·피케·스트라이프가 많았고, 오픈카라·자카드는 1%도 안 됐습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 카라 티셔츠 {n0(br['n'])}개 중 레귤러 핏 상품은 {reg_g['mkt']['경쟁사']}%, rugby shirt는 {rug_g['mkt']['경쟁사']}%였습니다. "
             f"상품명 키워드로는 피케 {bp('피케')}%, 스트라이프 {bp('스트라이프')}%, 그래픽·로고 {bp('그래픽')}%, 롱슬리브 {bp('롱슬리브')}%, 기능 {bp('기능')}%, Rib {bp('Rib')}%, 럭비 {bp('럭비')}%였고, 자카드는 {bp('자카드')}%, 오픈카라는 {bp('오픈카라')}%였습니다.",
         compare=f"MLB 27S 발주 모델의 레귤러 핏 비중은 {reg_g['mlb27']}%로 경쟁사 {reg_g['mkt']['경쟁사']}%보다 낮고, rugby shirt는 {rug_g['mlb27']}%입니다. 경쟁사에 거의 없는 오픈카라·자카드를 MLB는 27S에서 늘렸으므로, 이 두 사양은 시장 흐름이 아니라 MLB 자사 판매가 근거입니다.",
         use="경쟁사의 레귤러 핏·럭비·스트라이프 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성은 자사 판매로 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(reg_g["mkt"]["경쟁사"], "경쟁사 레귤러 핏 비중(%)", "axes.fit.레귤러.mkt.경쟁사"), GE(rug_g["mkt"]["경쟁사"], "경쟁사 rugby shirt 비중(%)", "axes.design.rugby shirt.mkt.경쟁사"),
             BR_("피케"), BR_("스트라이프"), BR_("그래픽"), BR_("롱슬리브"), BR_("기능"), BR_("Rib"), BR_("럭비"), BR_("자카드"), BR_("오픈카라"),
             GE(reg_g["mlb27"], "MLB 27S 레귤러 핏 비중(%)", "axes.fit.레귤러.mlb27"), GE(rug_g["mlb27"], "MLB 27S rugby shirt 비중(%)", "axes.design.rugby shirt.mlb27")],
         verdict={"Open Collar": "다름", "Single Jersey": "자료 없음", "Jacquard": "다름", "Over": "같음"}),
    dict(src="인스타", title="인스타 카라 티셔츠 착장은 무늬가 있으면 스트라이프가 가장 많았고, 슬림 핏과 여유 핏이 반반이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 polo shirt는 {f1(ig['design']['dist']['polo shirt'])}%, rugby shirt는 {f1(ig['design']['dist']['rugby shirt'])}%였습니다. 무늬 라벨이 붙은 게시물 {ig['pattern']['labeled_posts']}건에서 stripe는 {f1(ig['pattern']['dist']['stripe'])}%였고, "
             f"핏은 슬림 {f1(ig['fit']['dist']['슬림'])}%, 여유(세미오버+) {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 게시물이 {ig['season_posts']}건뿐이라 신호로만 봅니다. 무늬가 있는 착장 대부분이 스트라이프인데, MLB 27S 발주 모델의 stripe 비중은 {stp_g['mlb27']}%이고 graphic_print 비중이 {gp_g['mlb27']}%입니다.",
         use="스트라이프 카라 티셔츠는 27S 스트라이프 모델의 판매율을 2027년 4월에 보고, 28S 시장 추가 모델 후보로 함께 검토합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수")] + [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("polo shirt", "rugby shirt")] +
            [R("market.insta.pattern.labeled_posts", "무늬 라벨 게시물 수"), R("market.insta.pattern.dist.stripe", "stripe 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 비중(%)"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"),
             GE(stp_g["mlb27"], "MLB 27S stripe 비중(%)", "axes.pattern.stripe.mlb27"), GE(gp_g["mlb27"], "MLB 27S graphic_print 비중(%)", "axes.pattern.graphic_print.mlb27")],
         verdict={"Open Collar": "자료 없음", "Single Jersey": "자료 없음", "Jacquard": "자료 없음", "Over": "다름"}),
    dict(src="RED", title="RED(샤오홍슈) 착장도 스트라이프가 대부분이었고, 럭비 셔츠와 긴소매가 많았습니다",
         saw=f"RED 26S 시즌 게시물 {rd['posts']}건(작성자 {rd['authors']}명) 중 polo shirt는 {f1(rd['design']['dist']['polo shirt'])}%, rugby shirt는 {f1(rd['design']['dist']['rugby shirt'])}%였습니다. 무늬 라벨 게시물 {rd['pattern']['labeled_posts']}건에서 stripe는 {f1(rd['pattern']['dist']['stripe'])}%였고, "
             f"소매 라벨 게시물 {rd['sleeve']['labeled_posts']}건에서 wrist_length(긴소매)가 {f1(rd['sleeve']['dist']['wrist_length'])}%였습니다. 컬러는 blue와 navy가 각각 {f1(rd['color']['dist']['blue'])}%였습니다.",
         compare=f"RED 게시물도 {rd['posts']}건뿐이라 신호입니다. MLB 27S 발주 모델의 stripe 비중은 {stp_g['mlb27']}%, rugby shirt 비중은 {rug_g['mlb27']}%라 중국 SNS 착장보다 스트라이프·럭비가 적습니다.",
         use="28S 중국 시장 추가 모델 후보로 스트라이프·럭비 카라 티셔츠를 검토하고, 긴소매는 다른 품목과 겹치는지 함께 봅니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] + [R(f"market.red.season.design.dist.{k}", f"RED {k} 비중(%)") for k in ("polo shirt", "rugby shirt")] +
            [R("market.red.season.pattern.labeled_posts", "RED 무늬 라벨 게시물 수"), R("market.red.season.pattern.dist.stripe", "RED stripe 비중(%)"), R("market.red.season.sleeve.labeled_posts", "RED 소매 라벨 게시물 수"),
             R("market.red.season.sleeve.dist.wrist_length", "RED 긴소매 비중(%)"), R("market.red.season.color.dist.blue", "RED blue 비중(%)"),
             GE(stp_g["mlb27"], "MLB 27S stripe 비중(%)", "axes.pattern.stripe.mlb27"), GE(rug_g["mlb27"], "MLB 27S rugby shirt 비중(%)", "axes.design.rugby shirt.mlb27")],
         verdict={"Open Collar": "자료 없음", "Single Jersey": "자료 없음", "Jacquard": "자료 없음", "Over": "다름"}),
    dict(src="네이버", title="네이버 검색량은 '반팔카라티'만 전년보다 늘었고, '폴로카라티'·'카라티'는 줄었습니다",
         saw=f"네이버 카라 티셔츠 관련 키워드 중 26S 판매 기간 검색량 상위 키워드를 키워드별로 봤습니다. '폴로카라티'는 {n0(NV['폴로카라티'][1]['cy'])}건으로 전년 같은 기간보다 {f1(-NV['폴로카라티'][1]['yoy'])}% 줄었고, '카라티'는 {f1(-NV['카라티'][1]['yoy'])}%, '폴로티셔츠'는 {f1(-NV['폴로티셔츠'][1]['yoy'])}%, '남자카라티'는 {f1(-NV['남자카라티'][1]['yoy'])}% 줄었습니다. "
             f"반면 '반팔카라티'는 {n0(NV['반팔카라티'][1]['cy'])}건으로 {f1(NV['반팔카라티'][1]['yoy'])}% 늘었습니다.",
         compare="일반 카라티 검색은 줄었지만, 이 결과는 MLB 한국 PQ 판매율이 26S에 25S 마감보다 높았던 결과와 반대 방향입니다. 한국 입고를 줄인 26S에 판매율이 올랐으므로, 검색량 감소를 물량 축소 근거로 쓰지 않습니다.",
         use="네이버 검색은 키워드별 참고로만 쓰고 물량에 곱하지 않습니다.",
         ev=[NVE("폴로카라티", "cy", "26S 검색량"), NVE("폴로카라티", "yoy", "전년 대비(%)") | {"abs": True}, NVE("카라티", "yoy", "전년 대비(%)") | {"abs": True}, NVE("폴로티셔츠", "yoy", "전년 대비(%)") | {"abs": True},
             NVE("남자카라티", "yoy", "전년 대비(%)") | {"abs": True}, NVE("반팔카라티", "cy", "26S 검색량"), NVE("반팔카라티", "yoy", "전년 대비(%)")],
         verdict={"Open Collar": "자료 없음", "Single Jersey": "자료 없음", "Jacquard": "자료 없음", "Over": "자료 없음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Open Collar", claim="Open Collar 모델은 두 해 모두 판매율이 높다", own="26S·25S 마감 모두 한국·중국 평균보다 높음(모델 3개씩, 신호)", action=f"27S Open Collar 모델 {CNT['oc27']}개를 28S에 유지"),
    dict(key="Single Jersey", claim="Single Jersey 조직 모델은 한국에서 판매율이 낮다", own="한국 26S·25S 마감 모두 낮음, 중국은 엇갈림(모델 2~3개, 신호)", action=f"27S Single Jersey 모델 {CNT['sj27']}개는 27S 한국 판매율 점검 대상"),
    dict(key="Jacquard", claim="Jacquard 조직 모델은 중국에서 평균보다 조금 더 팔렸다", own="중국 두 해 모두 평균보다 조금 높음(판정 기준 미만), 한국 엇갈림", action="27S 중국 Jacquard 발주는 2027년 4월 중국 판매율로 점검"),
    dict(key="Over", claim="Over 핏 모델은 한국에서 판매율이 낮았다", own="25S 마감 한국 낮음, 26S 한국 모델 1개(신호)", action=f"27S Semi Over 모델 {CNT['so27']}개는 27S 한국 판매율로 처음 판단"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개 중 발주가 있는 {CNT['judged']}개를 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. {CNT['judged']}개 모두 근거 없음이고, 확대 후보·제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"근거 없음은 모델의 라벨값(텍스처·그래픽·그래픽 세부)이 모두 평균과 차이가 없다는 뜻입니다. 나머지 {CNT['none']}개 여성 스포티브 우븐 레이어드 카라 티셔츠(3FPQA0773)는 27S 발주가 없습니다.",
                ev=CE("n27", "judged", "nob", "none"))
p4_qty = dict(text=f"27S 발주 모델 {CNT['judged']}개의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 제외 후보가 없어 다른 모델로 옮길 물량이 없기 때문입니다. "
                   "시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + CE("judged"))

# ── 28S 추천 상품 — PQ는 확대 후보가 없어 늘릴 묶음이 없음 ─────────────
rec_groups = []
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 확대 후보와 제외 후보가 없어 물량을 늘리거나 뺄 모델이 없으므로, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. "
                      f"판정 칸 밖에서는 Open Collar 모델 판매율이 두 해 모두 높았으므로, 27S가 Open Collar 모델을 {oc26['n']}개에서 {CNT['oc27']}개로 늘린 구성을 그대로 둡니다.",
                 ev=CE("judged", "oc27") + qty_ev[1::2] + [AE("oc26", "n", "모델 수")])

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


MKC = CO["market"]
color_blocks = [
    dict(tag="한국 black · 신호", text=f"한국 black 컬러 단위(스타일 × 컬러) {FV('KOR','black','n')}개의 판매율은 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 컬러 단위 평균(26S {f1(CO['region']['KOR']['avg'])}%, 25S {f1(CO['region']['KOR']['ly_avg'])}%)보다 높았지만, 26S 차이가 5%p보다 작아 '확실'로 판정하지 않았습니다. "
                                  f"한국 26S 판매에서 black은 {f1(MX('KOR','black')[1]['sale_pct'])}%를 차지했는데, 27S 한국 발주에서 black 비중은 {f1(MX('KOR','black')[1]['ord_pct'])}%이고 white가 {f1(MX('KOR','white')[1]['ord_pct'])}%입니다.",
         ev=[FR("KOR", "black", "n", "26S 컬러 단위 수"), FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), R("color.region.KOR.ly_avg", "한국 컬러 단위 25S 평균 판매율"),
             E(5, "판정 기준 차이(%p)", "규칙"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="새 컬러 · blue·brown", text=f"한국 27S 발주에서 blue 비중은 {f1(MX('KOR','blue')[1]['ord_pct'])}%, brown 비중은 {f1(MX('KOR','brown')[1]['ord_pct'])}%인데, 26S 한국 판매에는 두 계열 컬러 단위가 없었습니다. "
                                     f"중국 27S 발주의 blue 비중도 {f1(MX('CHN','blue')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','blue')[1]['sale_pct'])}%보다 크고, 26S 중국 blue 컬러 단위 {FV('CHN','blue','n')}개의 판매율은 {f1(FV('CHN','blue','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 낮았습니다. "
                                     "blue·brown은 26S 판매로 확인되지 않은 컬러이므로 2027년 4월 27S 판매율로 다시 판단합니다.",
         ev=[MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "brown", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "sale_pct", "26S 판매 비중(%)"),
             FR("CHN", "blue", "n", "26S 컬러 단위 수"), FR("CHN", "blue", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율")]),
    dict(tag="중국 pink · 엇갈림", text=f"중국 pink 컬러 단위 {FV('CHN','pink','n')}개의 판매율은 26S {f1(FV('CHN','pink','st'))}%로 중국 평균보다 낮았지만 25S 상품 누적은 {f1(FV('CHN','pink','ly_st'))}%로 평균({f1(CO['region']['CHN']['ly_avg'])}%)보다 높아 두 해가 엇갈립니다. "
                                    f"27S 중국 발주의 pink 비중은 {f1(MX('CHN','pink')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','pink')[1]['sale_pct'])}%보다 작습니다.",
         ev=[FR("CHN", "pink", "n", "26S 컬러 단위 수"), FR("CHN", "pink", "st", "26S 판매율"), FR("CHN", "pink", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.ly_avg", "중국 컬러 단위 25S 평균 판매율"),
             MR("CHN", "pink", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "pink", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="시장 컬러", text=f"무신사 카라 티셔츠 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, navy {MKC['musinsa']['dist']['navy']}%, white {MKC['musinsa']['dist']['white']}%였고, "
                               f"경쟁사 상품 전체에서는 white {MKC['competitors']['all']['dist']['white']}%, black {MKC['competitors']['all']['dist']['black']}%, navy {MKC['competitors']['all']['dist']['navy']}%였습니다. 한국 시장 랭킹은 black 비중이 커서 MLB 한국 26S 판매와 같은 쪽입니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "navy", "white")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("white", "black", "navy")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국·중국 모두 없어, 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. 한국 black은 27S 한국 판매율로 다시 판단합니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"두 해 모두 확인된 컬러 계열이 없기 때문에, 28S 컬러 물량은 27S 컬러 발주 비중대로 둡니다. 다만 한국 black은 26S 한국 판매의 {f1(MX('KOR','black')[1]['sale_pct'])}%였는데 27S 한국 발주에서는 {f1(MX('KOR','black')[1]['ord_pct'])}%이고, "
                      f"26S 판매가 없던 blue({f1(MX('KOR','blue')[1]['ord_pct'])}%)·brown({f1(MX('KOR','brown')[1]['ord_pct'])}%)이 새로 들어갔으므로 2027년 4월 한국 컬러별 판매율로 다시 판단합니다.",
                 ev=[MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "brown", "ord_pct", "27S 발주 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"RA": "텍스처", "GRAPHIC": "그래픽", "GRAPHIC_DETAIL": "그래픽 세부"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else t))
    regs, ev = [], []
    if col == "RA":   # 텍스처 라벨값(Ra-Lv2·Ra-Lv5)의 숫자 — 숫자 검사용 근거
        ev += [E(int(v.split("Lv")[-1]), f"텍스처 라벨값 {v}", f"calc.own.singles.RA.{v}.name") for v in vals if "Lv" in v]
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
    if regs:
        _k = [v for v, x in vals.items() if (x.get("KOR") or {}).get("n", 0) >= 3]
        if len(_k) == 1:
            regs.append(f"한국에서 한국 입고 모델이 3개 이상인 값은 {nm(_k[0])} 하나뿐이라, 한국 칸에 적힌 값은 다른 값과 비교한 순위가 아닙니다.")
        ev.append(E(3, "순위 비교 최소 모델 수", "규칙"))
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"Open Collar 모델 판매율이 한국 26S {f1(oc26['KOR'])}%·25S 마감 {f1(oc25['KOR'])}%, 중국 {f1(oc26['CHN'])}%·{f1(oc25['CHN'])}%로 두 지역·두 해 모두 평균보다 높았기 때문에, "
              f"27S가 Open Collar 모델을 {oc26['n']}개에서 {CNT['oc27']}개로 늘린 구성을 28S에 그대로 둡니다. 27S 발주 모델 {CNT['judged']}개는 모두 근거 없음이라 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
         ev=[AE("oc26", "KOR", "한국 판매율"), AE("oc25", "KOR", "한국 마감 판매율"), AE("oc26", "CHN", "중국 판매율"), AE("oc25", "CHN", "중국 마감 판매율"), AE("oc26", "n", "모델 수")] + CE("oc27", "judged") + qty_ev),
    dict(text=f"Jacquard 모델의 중국 판매율이 26S {f1(jq26['CHN'])}%, 25S 마감 {f1(jq25['CHN'])}%로 중국 평균보다 조금 높은 수준이었는데 27S 중국 Jacquard 발주는 26S 중국 입고의 {f1(jq_x)}배이기 때문에, "
              f"2027년 4월 27S 중국 Jacquard 판매율이 중국 PQ 평균보다 낮으면 28S 중국 Jacquard 물량을 줄일지 정합니다.",
         ev=[AE("jq26", "CHN", "중국 판매율"), AE("jq25", "CHN", "중국 마감 판매율"), jq_ev[2]]),
    top_color,
    dict(text=f"Single Jersey 모델의 한국 판매율이 26S {f1(sj26['KOR'])}%, 25S 마감 {f1(sj25['KOR'])}%로 두 해 모두 한국 평균보다 낮았기 때문에, 27S Single Jersey 모델 {CNT['sj27']}개(한국 {n0(q(sj27, 'KOR'))}pcs)는 2027년 4월 한국 판매율을 먼저 확인합니다. "
              "모델이 두세 개뿐인 신호라 지금 28S 구성에서 빼지는 않습니다.",
         ev=[AE("sj26", "KOR", "한국 판매율"), AE("sj25", "KOR", "한국 마감 판매율"), QE(sj27, "KOR", "27S Single Jersey 한국 발주(pcs)")] + CE("sj27")),
]

p5 = [
    dict(text=f"27S 중국 Jacquard 모델 {CNT['jq27']}개의 발주는 {n0(q(jq27, 'CHN'))}pcs로, 26S 중국 Jacquard 입고 {n0(jq26['CHNs'])}pcs의 {f1(jq_x)}배입니다. 중국 Jacquard 판매율은 26S {f1(jq26['CHN'])}%, 25S 마감 {f1(jq25['CHN'])}%로 중국 평균보다 {f1(jq_dc26)}%p, {f1(jq_dc25)}%p 높은 수준이었습니다. "
              "2027년 4월 27S 중국 Jacquard 판매율이 중국 PQ 평균보다 낮으면 28S 중국 Jacquard 물량을 줄일지 정합니다.",
         ev=jq_ev + CE("jq27") + [AE("jq26", "CHN", "중국 판매율"), AE("jq25", "CHN", "중국 마감 판매율"), DPE(jq_dc26, "26S Jacquard 중국 − 중국 평균(%p)"), DPE(jq_dc25, "25S Jacquard 중국 − 중국 평균(%p)")]),
    dict(text=f"한국 26S PQ 입고는 {n0(tot26['KORs'])}pcs로 25S {n0(tot25['KORs'])}pcs보다 {f1(kor_drop)}% 줄었는데, 한국 판매율은 25S 마감 {f1(LA['KOR'])}%에서 26S {f1(A['KOR'])}%로 올랐습니다. "
              f"Open Collar 모델의 한국 판매율은 26S {f1(oc26['KOR'])}%, 25S 마감 {f1(oc25['KOR'])}%로 두 해 모두 한국 평균보다 높았고, 27S Open Collar 모델 {CNT['oc27']}개의 한국 발주는 {n0(q(oc27, 'KOR'))}pcs로 27S 한국 발주 {n0(TOTK)}pcs의 {f1(oc_kshare)}%입니다. "
              "2027년 4월 27S Open Collar 모델의 한국 판매율이 한국 PQ 평균보다 높으면 28S 한국 리오더를 이 모델들부터 늘릴지 정합니다.",
         ev=[AE("tot26", "KORs", "한국 입고(pcs)"), AE("tot25", "KORs", "한국 마감 입고(pcs)"), E(round(kor_drop, 1), "한국 입고 감소율(%)", "계산: 위 두 값"), avg_ev[4], avg_ev[1], AE("oc26", "KOR", "한국 판매율"), AE("oc25", "KOR", "한국 마감 판매율"),
             QE(oc27, "KOR", "27S Open Collar 한국 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), E(round(oc_kshare, 1), "27S 한국 발주 중 Open Collar 비중(%)", "계산: 위 두 값")] + CE("oc27")),
    dict(text=f"27S는 26S에 없던 사양이 많아 26S 판매로 판단하지 못한 모델이 있습니다. Semi Over 핏 모델 {CNT['so27']}개, Semi Crop 기장 모델 {CNT['sc27']}개, Rib 조직 모델 {CNT['rib27']}개, Pointelle 조직 모델 스몰로고 골지 카라 티셔츠(3APQA0673)는 2027년 4월 27S 판매율로 처음 확인합니다.",
         ev=CE("so27", "sc27", "rib27")),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "넥 타입 · 조직 · 핏 · 기장 · 라이프스타일: 라벨 판정 컬럼이 아니라서 팩 스타일 표의 26S·25S 입고와 판매를 지역별로 더해 판매율을 냈습니다. 기타 지역이 빠지므로 한국·중국 판매율로만 비교합니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다. 해당하는 값이 없으면 근거 없음입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 옮길 물량이 없으면 27S 발주대로 둡니다.",
         "필요 물량: 라이프스타일 × 핏 칸의 26S 판매량을 25S 마감 판매율로 나눈 값입니다. 27S 발주 ÷ 필요 물량이 1보다 작으면 27S 발주가 26S 판매 수준보다 적다는 뜻입니다."]
gaps = ["라벨 판정 컬럼이 텍스처·그래픽·그래픽 세부 세 개뿐이고 두 해 확인된 값이 없어, 27S 모델 21개가 모두 근거 없음입니다.",
        "Open Collar·Single Jersey·Jacquard·Over 결과는 값마다 모델이 2~4개인 신호이고, 한국 입고 모델은 그보다 더 적습니다.",
        "27S 상품명에 '웰니스'가 붙은 모델 중 상당수가 라이프스타일 라벨 Sportive로 적혀 있어, 라이프스타일별 26S·27S 비교가 라벨 기준과 상품명 기준에서 다르게 보입니다.",
        "Semi Over 핏·Semi Crop 기장·Rib·Pointelle 조직은 26S에 없던 값이라, 해당 27S 모델은 26S 판매로 판단하지 못했습니다.",
        "인스타(게시물 32건)와 RED(게시물 13건)는 표본이 작아 신호로만 썼습니다.",
        "중국 매장 조사(VOC) 자료에 PQ 응답이 없어 중국 고객 의견을 비교하지 못했습니다. 한국 고객 의견은 무신사 경쟁 상품 후기로 대신했습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"Open Collar 모델 판매율이 한국·중국 모두 26S·25S 마감 두 해 연속 평균보다 높았기 때문에, 27S가 Open Collar 모델을 {oc26['n']}개에서 {CNT['oc27']}개로 늘린 구성을 28S에 그대로 두고 27S 발주 모델 {CNT['judged']}개를 모두 추천합니다.",
    f"· 판정 — 27S 모델 {CNT['judged']}개가 모두 근거 없음이라 늘리거나 뺄 모델이 없고, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 점검 — 27S 중국 Jacquard 발주는 26S 중국 Jacquard 입고의 {f1(jq_x)}배라, 2027년 4월 중국 판매율로 28S 물량을 다시 봅니다.",
    "· 시장 — 경쟁사·인스타·RED는 레귤러 핏·스트라이프·럭비 카라 티셔츠가 많고 오픈카라·자카드는 거의 없어, MLB 27S 구성과 시장 구성이 다릅니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "oc27") + [AE("oc26", "n", "모델 수"), jq_ev[2], R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")])

out = dict(stem=STEM, title="PQ 28S — 넥·조직으로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question="28S 중국 Jacquard 카라 티셔츠 물량을 27S 발주대로 둘까?", options=["2027년 4월 27S 중국 판매율을 보고 정합니다", "27S 발주대로 둡니다"], recommend="2027년 4월 27S 중국 판매율을 보고 정합니다", why=p5[0]["text"]),
               dict(question="28S 한국 리오더를 Open Collar 모델부터 늘릴까?", options=["2027년 4월 27S 한국 판매율이 PQ 평균보다 높으면 늘립니다", "늘리지 않습니다"], recommend="2027년 4월 27S 한국 판매율이 PQ 평균보다 높으면 늘립니다", why=p5[1]["text"]),
           ],
           cut_note=dict(text=f"PQ에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
