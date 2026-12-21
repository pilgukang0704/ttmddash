"""12/21 새 판 OP_28S(원피스) 원고 — ne_write_SWT.py 와 같은 틀·출력 형식.
숫자는 review/new/OP_28S_calc.json · 팩(override packs/OP_28S.json) · research/ne/gap_OP_28S.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
OP 사정
  - 26S 모델 16개 · 25S 15개 · 27S 17개(한국 8개). 라벨 판정(ne_calc)에서 두 해 확인 조합은 0개이고, 두 해 확인 단독 값은 중국 Monogram Aop(높음)·Open Collar·Rib·Pique(낮음)뿐이다.
  - 기장 칸은 26S 16개 중 15개가 미입력이라 기장 판단은 Long 모델(한 해 1개씩)만 신호로 쓴다.
  - 넥 × 그래픽(Monogram Collar vs Open Collar), 나시 × 넥, Wellness Rib 반팔은 판정 칸 밖이라 팩 스타일 표에서 직접 합산한다(ref: pack.…).
  - 중국 매장 VOC 없음, RED는 2026-08 한 달(70건)만 판매 창 안.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_OP.py  →  analysis/new/OP_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "OP_28S", "OP"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
LYL = PK["internal"]["styles"]["ly_all"]
CY = {s["part_cd"]: s for s in CYL}
LY = {s["part_cd"]: s for s in LYL}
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


def SN(col, val):
    return R(f"own.singles.{col}.{val}.ny_n", f"{O['singles'][col][val]['name']} · 27S 발주 모델 수")


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{CY[code]['prdt_nm'].strip()}({code})"
nm25 = lambda code: f"{LY[code]['prdt_nm'].strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
lab = lambda x, k: (x.get("labels") or {}).get(k)


# ── 모델 하나 값(팩 스타일 표) ─────────────────────────────────────
def S26(code, field="st", label="26S 판매율(%)"):
    return E(CY[code][field], f"{nm26(code)} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")


def S25(code):
    return E(LY[code]["cl_st"], f"{nm25(code)} · 25S 마감 판매율(%)", f"pack.internal.styles.ly_all.{code}.cl_st")


RK26 = {c: i + 1 for i, c in enumerate(sorted(CY, key=lambda c: -CY[c]['st']))}
RK25 = {c: i + 1 for i, c in enumerate(sorted(LY, key=lambda c: -LY[c]['cl_st']))}
RKE = lambda code, ly=False: E((RK25 if ly else RK26)[code], f"{code} {'25S' if ly else '26S'} 판매율 순위", f"계산: pack.internal.styles.{'ly_all' if ly else 'cy_all'} 판매율 정렬")


# ── 팩 축(라이프스타일·핏) 값 ─────────────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# ── 팩 스타일 표 합산(판정 칸 밖) ─────────────────────────────────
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


AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


MONO = lambda x: lab(x, "GRAPHIC") == "Monogram Aop"
mc26 = A_("mc26", "26S Monogram Aop × Collar", lambda x: MONO(x) and lab(x, "NECK_TYPE") == "Collar")
mo26 = A_("mo26", "26S Monogram Aop × Open Collar", lambda x: MONO(x) and lab(x, "NECK_TYPE") == "Open Collar")
mc25 = A_("mc25", "25S Monogram Aop × Collar", lambda x: MONO(x) and lab(x, "NECK_TYPE") == "Collar", ly=True)
mo25 = A_("mo25", "25S Monogram Aop × Open Collar", lambda x: MONO(x) and lab(x, "NECK_TYPE") == "Open Collar", ly=True)
SL = lambda x: lab(x, "TYPE") == "Sleeveless"
slc26 = A_("slc26", "26S Sleeveless × Collar", lambda x: SL(x) and lab(x, "NECK_TYPE") == "Collar")
slc25 = A_("slc25", "25S Sleeveless × Collar", lambda x: SL(x) and lab(x, "NECK_TYPE") == "Collar", ly=True)
slr26 = A_("slr26", "26S Sleeveless × Round", lambda x: SL(x) and lab(x, "NECK_TYPE") == "Round")
slr25 = A_("slr25", "25S Sleeveless × Round", lambda x: SL(x) and lab(x, "NECK_TYPE") == "Round", ly=True)
scp26 = A_("scp26", "26S Sportive × Comfortable × Pique", lambda x: lab(x, "lifestyle") == "Sportive" and lab(x, "FIT_INFO1") == "Comfortable" and lab(x, "WEAVE") == "Pique")
scp25 = A_("scp25", "25S Sportive × Comfortable × Pique", lambda x: lab(x, "lifestyle") == "Sportive" and lab(x, "FIT_INFO1") == "Comfortable" and lab(x, "WEAVE") == "Pique", ly=True)
rib26 = A_("rib26", "26S Rib", lambda x: lab(x, "WEAVE") == "Rib")
well26 = A_("well26", "26S Wellness", lambda x: lab(x, "lifestyle") == "Wellness")
well25 = A_("well25", "25S Wellness", lambda x: lab(x, "lifestyle") == "Wellness", ly=True)

# 27S 구성(팩 ny_all · calc models27)
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")
NYE = lambda v, label: E(v, label, "pack.internal.styles.ny_all (센 수)")
mono_col27 = [m for m in M if m["labels"].get("GRAPHIC") == "Monogram Aop" and lab(NY[m["code"]], "NECK_TYPE") == "Collar"]
mono_open27 = [m for m in M if m["labels"].get("GRAPHIC") == "Monogram Aop" and lab(NY[m["code"]], "NECK_TYPE") == "Open Collar"]
well27 = [m for m in M if m["lifestyle"] == "Wellness"]
off27 = [m for m in M if lab(NY[m["code"]], "NECK_TYPE") == "Off Shoulder"]
rib27 = [m for m in M if m["labels"].get("WEAVE") == "Rib"]
sl27 = [m for m in M if lab(NY[m["code"]], "TYPE") == "Sleeveless"]
slc27 = [m for m in sl27 if lab(NY[m["code"]], "NECK_TYPE") == "Collar"]
long27 = [m for m in M if lab(NY[m["code"]], "LENGTH_NM") == "Long"]
slim27 = [m for m in M if m["fit"] == "Slim"]
over27 = [m for m in M if m["fit"] == "Over"]

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "OP 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "OP 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
SUM = PK["internal"]["summary"]
SCR = PK["internal"]["scale"]["category"]["regions"]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": 0, "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "mono_col27": len(mono_col27), "mono_open27": len(mono_open27), "well27": len(well27), "off27": len(off27), "rib27": len(rib27), "sl27": len(sl27), "slc27": len(slc27),
       "long27": len(long27), "slim27": len(slim27), "over27": len(over27), "kor_models": sum(1 for m in M if m["ord_kor"] > 0),
       "kor_well": sum(1 for m in M if m["ord_kor"] > 0 and m["lifestyle"] == "Wellness"), "hold_open": sum(1 for m in hold_m if lab(NY[m["code"]], "NECK_TYPE") == "Open Collar")}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수",
      "mono_col27": "27S Monogram Aop × Collar 모델 수", "mono_open27": "27S Monogram Aop × Open Collar 모델 수", "well27": "27S Wellness 모델 수", "off27": "27S Off Shoulder 모델 수",
      "rib27": "27S Rib 모델 수", "sl27": "27S Sleeveless 모델 수", "slc27": "27S Sleeveless × Collar 모델 수", "long27": "27S Long 기장 모델 수", "slim27": "27S Slim 핏 모델 수",
      "over27": "27S Over 핏 모델 수", "kor_models": "27S 한국 발주 모델 수", "kor_well": "27S 한국 발주 모델 중 Wellness 모델 수", "hold_open": "유지(판단 보류) 중 Open Collar 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]

# 자주 쓰는 27S 물량
mcC, moC, moK = q(mono_col27, "CHN"), q(mono_open27, "CHN"), q(mono_open27, "KOR")
wC, wK = q(well27, "CHN"), q(well27, "KOR")
w_share = round(wC * 100 / mv["CHN"]["total27"], 1)
wk_share = round(wK * 100 / mv["KOR"]["total27"], 1)
mo_x = round(moC / mcC, 1)
offC, offK = q(off27, "CHN"), q(off27, "KOR")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 원피스(OP) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"26S 판매 수량은 25S 같은 주보다 {f1(-SUM['TTL']['sale_yoy_same_week_pct'])}% 적었습니다. 원피스는 26S 모델이 {O['n26']}개, 25S 모델이 {O['n25']}개, 27S 발주 모델이 {O['n27']}개라 라벨값 하나에 모델이 서너 개뿐이어서, 모델이 적거나 26S에서만 확인된 값은 '신호'로 적었습니다. "
                     f"라벨 판정에 쓴 컬럼은 조직, 원사 굵기, 혼용, 넥 타입, 혼용률, 텍스처(Ra), 그래픽 종류, 그래픽 세부 {len(O['cols'])}개이고, 넥 × 그래픽·소매 × 넥·라이프스타일 묶음은 팩 스타일 표에서 따로 합산했습니다.",
                ev=avg_ev + [E(-SUM["TTL"]["sale_yoy_same_week_pct"], "26S 판매 수량 25S 같은 주 대비 감소(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct"),
                             R("own.n26", "26S OP 모델 수"), R("own.n25", "25S OP 모델 수"), R("own.n27", "27S OP 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합을 봤고, 조합이 하나도 기준을 넘지 못해 마지막으로 넥 × 그래픽, 소매 × 넥, 라이프스타일 묶음을 팩 스타일 표에서 직접 더했습니다. "
                      "라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 직접 더한 묶음은 모델이 한 해 1~2개뿐이라 모두 '신호'입니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="넥 × 그래픽 · 두 해 신호", text=f"Monogram Aop 모델의 중국 판매율은 26S {f1(SV('GRAPHIC','Monogram Aop','CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC','Monogram Aop','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았고, 입고 1위 모델을 빼도 {f1(SV('GRAPHIC','Monogram Aop','CHN','ex_top_st'))}%였습니다. "
                                         f"Monogram 안에서는 넥이 결과를 갈랐습니다. Collar 모델인 {nm26('3FOPM0163')}의 26S 판매율은 {f1(CY['3FOPM0163']['st'])}%, 25S {nm25('3FOPM0353')}은 {f1(LY['3FOPM0353']['cl_st'])}%였습니다. "
                                         f"Open Collar 모델 {mo26['n']}개의 26S 판매율은 {f1(mo26['st'])}%, 25S Open Collar 모델 {mo25['n']}개는 {f1(mo25['st'])}%로 OP 평균({f1(A['ALL'])}%, {f1(LA['ALL'])}%) 근처나 아래였습니다. "
                                         f"그런데 27S 중국 발주는 Monogram Open Collar 모델 {CNT['mono_open27']}개가 {n0(moC)}pcs로, Monogram Collar 모델 {CNT['mono_col27']}개의 {n0(mcC)}pcs보다 많습니다.",
         ev=[SR("GRAPHIC", "Monogram Aop", "CHN", "st", "26S 판매율"), SR("GRAPHIC", "Monogram Aop", "CHN", "ly_st", "25S 마감 판매율"), SR("GRAPHIC", "Monogram Aop", "CHN", "ex_top_st", "입고 1위 뺀 26S 판매율"),
             S26("3FOPM0163"), S25("3FOPM0353"), AE("mo26", "n", "모델 수"), AE("mo26", "st", "판매율"), AE("mo25", "n", "모델 수"), AE("mo25", "st", "마감 판매율"), avg_ev[0], avg_ev[3],
             QE(mono_open27, "CHN", "27S Monogram Open Collar 중국 발주(pcs)"), QE(mono_col27, "CHN", "27S Monogram Collar 중국 발주(pcs)")] + CE("mono_open27", "mono_col27")),
    dict(tag="Open Collar · 두 해 낮음", text=f"Open Collar 넥 모델의 전체 판매율은 26S {f1(SV('NECK_TYPE','Open Collar','ALL','st'))}%, 25S 마감 {f1(SV('NECK_TYPE','Open Collar','ALL','ly_st'))}%로 두 해 모두 OP 평균보다 낮았고, 중국 판매율도 26S {f1(SV('NECK_TYPE','Open Collar','CHN','st'))}%, 25S 마감 {f1(SV('NECK_TYPE','Open Collar','CHN','ly_st'))}%였습니다. "
                                        f"한국은 Open Collar 모델이 {nm26('3FOPB0263')} 하나였고, 이 모델의 한국 판매율은 {f1(CY['3FOPB0263']['kor_st'])}%로 한국 평균보다 높았습니다. 같은 모델의 중국 판매율은 {f1(CY['3FOPB0263']['chn_st'])}%라, Open Collar 판단은 중국 결과입니다.",
         ev=[SR("NECK_TYPE", "Open Collar", "ALL", "st", "26S 판매율"), SR("NECK_TYPE", "Open Collar", "ALL", "ly_st", "25S 마감 판매율"), SR("NECK_TYPE", "Open Collar", "CHN", "st", "26S 판매율"),
             SR("NECK_TYPE", "Open Collar", "CHN", "ly_st", "25S 마감 판매율"), S26("3FOPB0263", "kor_st", "한국 26S 판매율(%)"), S26("3FOPB0263", "chn_st", "중국 26S 판매율(%)")]),
    dict(tag="Rib · Wellness 반팔", text=f"Rib 조직 모델 {rib26['n']}개의 26S 판매율은 {f1(SV('WEAVE','Rib','ALL','st'))}%, 25S 마감 {f1(SV('WEAVE','Rib','ALL','ly_st'))}%로 두 해 모두 평균보다 낮았고, 중국 26S 판매율은 {f1(SV('WEAVE','Rib','CHN','st'))}%였습니다. "
                                    f"26S Rib 모델은 Off Shoulder·나시·컬러배색 모델이었습니다. 반면 25S의 Wellness Round 반팔 Rib 모델인 {nm25('3FOPB0453')}은 {f1(LY['3FOPB0453']['cl_st'])}%로 25S 모델 {O['n25']}개 중 판매율 {RK25['3FOPB0453']}위였고, 26S에는 같은 사양 모델이 없었습니다. "
                                    f"27S {nm27('3FOPA0173')}(한국 {n0(MM['3FOPA0173']['ord_kor'])}pcs, 중국 {n0(MM['3FOPA0173']['ord_chn'])}pcs)이 이 25S 사양과 같아, Rib 결과만으로 판단하지 않습니다.",
         ev=[AE("rib26", "n", "모델 수"), SR("WEAVE", "Rib", "ALL", "st", "26S 판매율"), SR("WEAVE", "Rib", "ALL", "ly_st", "25S 마감 판매율"), SR("WEAVE", "Rib", "CHN", "st", "26S 판매율"), S25("3FOPB0453"), R("own.n25", "25S OP 모델 수"), RKE("3FOPB0453", True),
             E(MM["3FOPA0173"]["ord_kor"], "3FOPA0173 한국 27S 발주(pcs)", "calc.models27.3FOPA0173.ord_kor"), E(MM["3FOPA0173"]["ord_chn"], "3FOPA0173 중국 27S 발주(pcs)", "calc.models27.3FOPA0173.ord_chn")]),
    dict(tag="Wellness · 중국 낮음", text=f"Wellness 모델 {well26['n']}개의 26S 판매율은 한국 {f1(well26['KOR'])}%, 중국 {f1(well26['CHN'])}%로 중국에서만 평균보다 크게 낮았습니다. 그중 {nm26('3FOPB0863')}은 Off Shoulder 모델이고 중국 판매율이 {f1(CY['3FOPB0863']['chn_st'])}%였습니다. "
                                      f"25S Wellness 모델 {well25['n']}개는 {f1(well25['st'])}%였지만, 이 값은 {nm25('3FOPB0453')} 한 모델이 거의 다 만든 값입니다. "
                                      f"27S 중국 발주에서 Wellness 모델 {CNT['well27']}개는 {n0(wC)}pcs로 중국 27S 발주의 {f1(w_share)}%이고, Off Shoulder 모델 {CNT['off27']}개는 중국 {n0(offC)}pcs입니다.",
         ev=[AE("well26", "n", "모델 수"), AE("well26", "KOR", "한국 판매율"), AE("well26", "CHN", "중국 판매율"), S26("3FOPB0863", "chn_st", "중국 26S 판매율(%)"), AE("well25", "n", "모델 수"), AE("well25", "st", "마감 판매율"),
             QE(well27, "CHN", "27S Wellness 중국 발주(pcs)"), E(w_share, "27S Wellness 중국 발주 ÷ 중국 27S 발주(%)", "계산: 위 값 ÷ plan.moves.CHN.total27"), QE(off27, "CHN", "27S Off Shoulder 중국 발주(pcs)")] + CE("well27", "off27")),
    dict(tag="나시 × 넥 · 두 해 신호", text=f"Sleeveless(나시) 모델은 넥에 따라 결과가 달랐습니다. Collar 나시 모델은 26S {nm26('3FOPV0263')}이 {f1(slc26['st'])}%, 25S {nm25('3FOPV0353')}이 {f1(slc25['st'])}%로 두 해 모두 평균보다 높았습니다. "
                                        f"Round 나시 모델은 26S {slr26['n']}개가 {f1(slr26['st'])}%, 25S {slr25['n']}개가 {f1(slr25['st'])}%로 두 해 모두 평균보다 낮았습니다. "
                                        f"27S 나시 모델 {CNT['sl27']}개 중 Collar 나시는 {nm27('3FOPA1173')} {CNT['slc27']}개(중국 {n0(q(slc27, 'CHN'))}pcs)뿐이고, 한국 발주는 없습니다.",
         ev=[AE("slc26", "st", "판매율"), AE("slc25", "st", "마감 판매율"), AE("slr26", "n", "모델 수"), AE("slr26", "st", "판매율"), AE("slr25", "n", "모델 수"), AE("slr25", "st", "마감 판매율"),
             QE(slc27, "CHN", "27S Collar 나시 중국 발주(pcs)")] + CE("sl27", "slc27")),
    dict(tag="Long · Over 핏", text=f"Long 기장 모델은 한 해에 한 개씩뿐이지만 두 해 모두 평균보다 높았습니다. {nm26('3FOPB0163')}의 26S 판매율은 {f1(CY['3FOPB0163']['st'])}%(한국 {f1(CY['3FOPB0163']['kor_st'])}%, 중국 {f1(CY['3FOPB0163']['chn_st'])}%), 25S {nm25('3FOPB0153')}은 {f1(LY['3FOPB0153']['cl_st'])}%였고, 두 모델 모두 Over 핏 × Round 넥 Single Jersey입니다. "
                                    f"27S Long 모델 {CNT['long27']}개는 모두 Slim 핏이고 한국 발주가 없으며, 27S 모델 {CNT['n27']}개 중 Over 핏 모델은 {CNT['over27']}개입니다.",
         ev=[S26("3FOPB0163"), S26("3FOPB0163", "kor_st", "한국 26S 판매율(%)"), S26("3FOPB0163", "chn_st", "중국 26S 판매율(%)"), S25("3FOPB0153")] + CE("long27", "n27", "over27")),
    dict(tag="Comfortable Pique · 두 해 낮음", text=f"Sportive × Comfortable 핏 Pique 모델은 26S {scp26['n']}개가 {f1(scp26['st'])}%, 25S {scp25['n']}개가 {f1(scp25['st'])}%로 두 해 모두 평균보다 낮았습니다. 27S에는 이 사양 모델이 없습니다. "
                                                    f"반면 같은 Comfortable 핏이라도 하프 집업 우븐 모델은 26S {nm26('3FOPV0463')}이 {f1(CY['3FOPV0463']['st'])}%, 25S {nm25('3FOPB0353')}이 {f1(LY['3FOPB0353']['cl_st'])}%로 두 해 모두 평균보다 높았습니다. "
                                                    f"27S에서 가장 가까운 모델은 {nm27('3FOPA0973')}인데, 원단이 우븐이 아니라 Tricot입니다.",
         ev=[AE("scp26", "n", "모델 수"), AE("scp26", "st", "판매율"), AE("scp25", "n", "모델 수"), AE("scp25", "st", "마감 판매율"), S26("3FOPV0463"), S25("3FOPB0353")]),
]

combos = [
    dict(tag="두 해 조합 없음", text=f"컬럼 2·3개 조합 중 한국·중국·전체 어느 쪽에서도 기준(모델 4개 이상, 지역 평균과 6%p 이상 차이)을 넘은 조합이 없었습니다. 26S 모델이 {O['n26']}개뿐이라 한 조합에 기준만큼 모델이 모이기 어렵기 때문입니다. "
                                  f"그래서 위의 넥 × 그래픽, 나시 × 넥 묶음은 조합 판정이 아니라 모델 한두 개짜리 신호로 적었습니다.",
         ev=[R("own.n26", "26S OP 모델 수")]),
]
effects = []

CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
LSV = lambda ls, f: AXV("lifestyle", ls, f)
LSE = lambda ls, f, label: AX("lifestyle", ls, f, label)
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. 27S 발주 모델 {CNT['n27']}개 중 {CNT['slim27']}개가 Slim 핏이라 라이프스타일 × 핏 칸은 사실상 라이프스타일 하나로 나뉩니다. "
                       f"Wellness × Slim의 27S 한국·중국 발주 합계는 26S만큼 팔고 25S 마감 판매율을 낼 때 필요한 물량의 {CELLS[ci('Wellness', 'Slim')]['ord_vs_demand']}배이고, "
                       f"Oldmoney × Slim과 Sportive × Slim은 {CELLS[ci('Oldmoney', 'Slim')]['ord_vs_demand']}배, Sportive × Comfortable은 {CELLS[ci('Sportive', 'Comfortable')]['ord_vs_demand']}배입니다.",
                  ev=CE("n27", "slim27") + [CELL("Wellness", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Oldmoney", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                                            CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TK = {k: K_(k) for k in ("Collar", "V Neck", "민소매", "반팔", "롱", "Slim", "니트", "Jacquard", "운동", "Off Shoulder")}
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{TK[k]}.{f}", f"티몰 {TK[k]} · {lb}")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
MUK = lambda pfx: next(k for k in mu["kw"] if k.startswith(pfx))
D_ = mu["design"]
gax = {a: {r["value"]: r for r in G["axes"][a]["rows"]} for a in G["axes"]}
GE = lambda v, label, path: E(v, label, "gap." + path)
NV = {x["kwd"]: (i, x) for i, x in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
p2 = [
    dict(src="티몰", title="중국 티몰 원피스는 나시·끈 원피스가 판매량의 절반이었고, 카라·반팔 원피스의 상품당 판매량은 평균의 절반이 안 됐습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 원피스(连衣裙) 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"나시·끈(无袖·背心·吊带) 원피스는 상품 수의 {f1(tm[TK['민소매']]['n_pct'])}%, 판매량의 {f1(tm[TK['민소매']]['qty_pct'])}%였습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"나시·끈 {tm[TK['민소매']]['per_vs_all']}, V Neck(V领) {tm[TK['V Neck']]['per_vs_all']}, 운동(运动) {tm[TK['운동']]['per_vs_all']}, Jacquard(提花) {tm[TK['Jacquard']]['per_vs_all']}이었습니다. "
             f"반면 카라·폴로·셔츠(翻领·POLO·衬衫) {tm[TK['Collar']]['per_vs_all']}, 반팔(短袖) {tm[TK['반팔']]['per_vs_all']}, 롱(长裙·长款) {tm[TK['롱']]['per_vs_all']}, 니트(针织) {tm[TK['니트']]['per_vs_all']}으로 평균보다 적었습니다.",
         compare="티몰에서 카라 원피스가 적게 팔린 결과는 MLB 중국 Monogram Collar 모델의 판매율이 높았던 결과와 다릅니다. MLB Collar 모델의 판매율은 카라 디자인보다 Monogram 자카드 그래픽에서 나온 결과로 봅니다. "
                 "티몰에서 나시·끈 원피스가 판매량의 절반이었던 결과는 MLB Collar 나시 모델 판매율이 두 해 모두 높았던 결과와 같은 쪽입니다.",
         use="28S 중국은 Monogram 모델을 Collar 넥 중심으로 두고, 나시 원피스는 Round Rib 대신 Collar 나시를 먼저 검토합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의"), TR_("민소매", "n_pct", "상품 수 비중(%)"), TR_("민소매", "qty_pct", "판매량 비중(%)")] +
            [TR_(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("민소매", "V Neck", "운동", "Jacquard", "Collar", "반팔", "롱", "니트")],
         imgs=[x for k in ("민소매", "Jacquard") for x in tm[TK[k]]["top"][:2]], verdict={"Monogram Collar": "다름", "나시 × 넥": "같음", "Long": "다름", "Wellness·Off Shoulder": "자료 적음"}),
    dict(src="무신사", title="무신사 원피스 랭킹은 미디·맥시·미니가 3분의 1씩이었고, 점퍼 드레스·블레이저 드레스의 랭킹 점수가 높았습니다",
         saw=f"무신사 원피스 랭킹 상품 {mu['n']}개(8/6~8/27)의 카테고리 비중은 미디원피스 {f1(mu['category']['미디원피스'])}%, 맥시원피스 {f1(mu['category']['맥시원피스'])}%, 미니원피스 {f1(mu['category']['미니원피스'])}%였습니다. "
             f"디자인별 랭킹 점수 가운데값은 jumper dress {D_['jumper dress']['pts_med']:.1f}점, Blazer Dress {D_['Blazer Dress']['pts_med']:.1f}점, shirt dress {D_['shirt dress']['pts_med']:.1f}점, slip dress {D_['slip dress']['pts_med']:.1f}점, "
             f"tea dress {D_['tea dress']['pts_med']:.1f}점, Tank Dress {D_['Tank Dress']['pts_med']:.1f}점, T-shirt Dress {D_['T-shirt Dress']['pts_med']:.1f}점이었습니다. 상품명에 카라·셔츠가 들어간 상품은 {mu['kw'][MUK('Collar')]}개였습니다.",
         compare="셔츠 드레스 점수가 Tank·T-shirt 드레스보다 높았던 결과는 MLB Collar 모델의 판매율이 Round 모델보다 높았던 결과와 같은 쪽입니다. 맥시원피스 비중이 3분의 1인 결과는 MLB Long 모델 판매율이 두 해 모두 높았던 결과와 같은 쪽입니다. "
                 "무신사 자료는 26S 판매 기간 중 마지막 4주만 들어 있습니다.",
         use="28S 한국 모델은 Collar 넥을 기본으로 두고, Long 기장 모델을 한국에도 넣을지 결정할 때 근거로 씁니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.category.미디원피스", "미디원피스 비중(%)"), R("market.musinsa.category.맥시원피스", "맥시원피스 비중(%)"), R("market.musinsa.category.미니원피스", "미니원피스 비중(%)")] +
            [R(f"market.musinsa.design.{k}.pts_med", f"{k} 랭킹 점수 가운데값") for k in ("jumper dress", "Blazer Dress", "shirt dress", "slip dress", "tea dress", "Tank Dress", "T-shirt Dress")] +
            [R(f"market.musinsa.kw.{MUK('Collar')}", "카라·셔츠 상품 수")],
         verdict={"Monogram Collar": "같음", "Long": "같음", "나시 × 넥": "자료 적음"}),
    dict(src="무신사 후기", title="무신사 원피스 후기는 기장 이야기가 가장 많았고, 짧다는 불만이 낮은 평점 후기에 모여 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%로 가장 많았고, 핏·사이즈 {f1(rv['핏·사이즈']['mention_pct'])}%, 촉감·소재 {f1(rv['촉감·소재']['mention_pct'])}%, 두께·계절감 {f1(rv['두께·계절감']['mention_pct'])}% 순이었습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 기장 주제의 낮은 평점 후기 {rv['기장']['low_grade_n']}건은 대부분 '생각보다 짧다'는 내용이었습니다. 얇은 면 한 겹이라 비친다는 불만도 있었습니다.",
         compare="기장이 짧다는 불만은 MLB Long 모델의 판매율이 두 해 모두 평균보다 높았던 결과와 같은 쪽입니다. 비침 불만은 MLB Single Jersey·Rib 모델에도 해당할 수 있습니다.",
         use="28S 품평에서 모델마다 총장과 비침을 확인하고, Long 모델은 한국 판매 여부를 결정할 때 이 후기를 근거로 씁니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["촉감·소재"]["mention_pct"], "촉감·소재 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["두께·계절감"]["mention_pct"], "두께·계절감 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews"), E(rv["기장"]["low_grade_n"], "기장 낮은 평점 후기 수", "calc.market.musinsa.reviews")],
         verdict={"Long": "같음"}),
    dict(src="경쟁사", title="경쟁사 원피스는 Slim·Regular·여유 핏이 고르게 있었고, MLB 27S는 거의 모두 Slim 핏입니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 원피스 상품 {n0(br['n'])}개 중 Regular 핏은 {gax['fit']['레귤러']['mkt']['경쟁사']}%, Slim 핏은 {gax['fit']['슬림']['mkt']['경쟁사']}%, 여유(세미오버 이상) 핏은 {gax['fit']['여유(세미오버+)']['mkt']['경쟁사']}%였습니다. "
             f"상품명 키워드로는 미니 {f1(br['kw'][BK('미니')]['pct'])}%, 롱·맥시 {f1(br['kw'][BK('롱')]['pct'])}%, 나시·끈 {f1(br['kw'][BK('민소매')]['pct'])}%, 카라·셔츠 {f1(br['kw'][BK('Collar')]['pct'])}%, 니트 {f1(br['kw'][BK('니트')]['pct'])}%였습니다. "
             f"디자인으로는 shift dress {gax['design']['shift dress']['mkt']['경쟁사']}%, slip dress {gax['design']['slip dress']['mkt']['경쟁사']}%, shirt dress {gax['design']['shirt dress']['mkt']['경쟁사']}%였습니다.",
         compare=f"MLB 27S 모델의 Slim 핏 비중은 {gax['fit']['슬림']['mlb27']}%로 경쟁사보다 훨씬 높고, slip dress 비중은 {gax['design']['slip dress']['mlb27']}%입니다. MLB에서 두 해 모두 판매율이 평균보다 높았던 Long 모델이 Over 핏이었던 점과 함께 보면, 27S의 Slim 쏠림은 판매 근거가 없는 구성입니다. "
                 "경쟁사 카탈로그는 지금 팔고 있는 상품이라 S/S 원피스만의 비중은 아닙니다.",
         use="경쟁사의 Regular·여유 핏 비중은 시장 추가 모델(시험 물량)의 근거로 씁니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(gax["fit"]["레귤러"]["mkt"]["경쟁사"], "경쟁사 Regular 핏 비중(%)", "axes.fit.레귤러.mkt.경쟁사"),
             GE(gax["fit"]["슬림"]["mkt"]["경쟁사"], "경쟁사 Slim 핏 비중(%)", "axes.fit.슬림.mkt.경쟁사"), GE(gax["fit"]["여유(세미오버+)"]["mkt"]["경쟁사"], "경쟁사 여유 핏 비중(%)", "axes.fit.여유(세미오버+).mkt.경쟁사"),
             BR_("미니"), BR_("롱"), BR_("민소매"), BR_("Collar"), BR_("니트"),
             GE(gax["design"]["shift dress"]["mkt"]["경쟁사"], "경쟁사 shift dress 비중(%)", "axes.design.shift dress.mkt.경쟁사"), GE(gax["design"]["slip dress"]["mkt"]["경쟁사"], "경쟁사 slip dress 비중(%)", "axes.design.slip dress.mkt.경쟁사"),
             GE(gax["design"]["shirt dress"]["mkt"]["경쟁사"], "경쟁사 shirt dress 비중(%)", "axes.design.shirt dress.mkt.경쟁사")],
         verdict={"Long": "확인 필요", "Monogram Collar": "자료 적음"}),
    dict(src="인스타", title="인스타 착장 게시물은 slip dress가 4분의 1이었고, 기장 라벨이 붙은 게시물은 거의 모두 무릎 아래 롱 기장이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 slip dress는 {f1(ig['design']['dist']['slip dress'])}%, halter dress는 {f1(ig['design']['dist']['halter dress'])}%, "
             f"shift dress는 {f1(ig['design']['dist']['shift dress'])}%, sundress는 {f1(ig['design']['dist']['sundress'])}%, Tank Dress는 {f1(ig['design']['dist']['Tank Dress'])}%였습니다. "
             f"기장 라벨 게시물 {ig['len']['labeled_posts']}건 중 롱(무릎 아래)은 {f1(ig['len']['dist']['롱(무릎+)'])}%였고, 무늬 라벨 게시물 {ig['pattern']['labeled_posts']}건 중 floral은 {f1(ig['pattern']['dist']['floral'])}%였습니다.",
         compare="롱 기장 게시물이 대부분인 결과는 MLB Long 모델 판매율이 두 해 모두 높았던 결과와 같습니다. slip·halter 원피스 게시물이 많은 결과는 MLB 나시 모델 중 Collar 나시만 판매율이 높았던 결과와는 바로 대응하지 않습니다.",
         use="28S Long 기장 모델은 27S Slim 모델 외에 Over 핏 모델을 다시 둘지 결정할 때 근거로 씁니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("slip dress", "halter dress", "shift dress", "sundress", "Tank Dress")] +
            [R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.롱(무릎+)", "롱 기장 비중(%)"), R("market.insta.pattern.labeled_posts", "무늬 라벨 게시물 수"), R("market.insta.pattern.dist.floral", "floral 비중(%)")],
         verdict={"Long": "같음", "나시 × 넥": "확인 필요"}),
    dict(src="RED", title="RED 원피스 게시물은 나시가 70% 이상이었고, white·black 컬러가 절반이었습니다",
         saw=f"샤오홍슈(RED) 원피스 게시물 중 26S 판매 기간 안에 든 것은 2026년 8월 게시물 {rd['posts']}건(작성자 {rd['authors']}명)뿐입니다. 소매 라벨 게시물 {rd['sleeve']['labeled_posts']}건 중 sleeveless는 {f1(rd['sleeve']['dist']['sleeveless'])}%였고, "
             f"디자인은 slip dress {f1(rd['design']['dist']['slip dress'])}%, Drop-waist Dress {f1(rd['design']['dist']['Drop-waist Dress'])}%, Tube Dress {f1(rd['design']['dist']['Tube Dress'])}% 순이었습니다. "
             f"컬러는 white {f1(rd['color']['dist']['white'])}%, black {f1(rd['color']['dist']['black'])}%, pink {f1(rd['color']['dist']['pink'])}%였습니다.",
         compare="중국 SNS에서 나시 원피스 게시물이 70% 이상인 결과는 티몰 나시·끈 원피스 판매량 비중과 같은 쪽입니다. MLB 중국 나시 모델은 Collar 나시만 판매율이 높아, 나시 비중을 늘린다면 Collar 넥부터 늘리는 것이 판매 결과와 맞습니다.",
         use="28S 중국 나시 모델 구성은 Collar 나시를 먼저 검토하는 근거로 씁니다. 게시물이 한 달 70건이라 신호로만 씁니다.",
         ev=[R("market.red.season.posts", "RED 26S 기간 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.sleeve.labeled_posts", "소매 라벨 게시물 수"),
             R("market.red.season.sleeve.dist.sleeveless", "sleeveless 비중(%)"), R("market.red.season.design.dist.slip dress", "slip dress 비중(%)"), R("market.red.season.design.dist.Drop-waist Dress", "Drop-waist Dress 비중(%)"),
             R("market.red.season.design.dist.Tube Dress", "Tube Dress 비중(%)"), R("market.red.season.color.dist.white", "white 비중(%)"), R("market.red.season.color.dist.black", "black 비중(%)"), R("market.red.season.color.dist.pink", "pink 비중(%)")],
         verdict={"나시 × 넥": "같음", "Monogram Collar": "자료 없음"}),
    dict(src="네이버", title="네이버 '원피스' 검색량은 25S 같은 기간보다 30% 넘게 줄었고, '플리츠원피스'만 늘었습니다",
         saw=f"네이버 원피스 키워드 상위 8개 중 '원피스' 검색량은 26S 판매 기간 {n0(NV['원피스'][1]['cy'])}회로 25S 같은 기간보다 {f1(-NV['원피스'][1]['yoy'])}% 적었고, "
             f"'롱원피스'는 {f1(-NV['롱원피스'][1]['yoy'])}%, '휴양지원피스'는 {f1(-NV['휴양지원피스'][1]['yoy'])}% 적었습니다. 반면 '플리츠원피스'는 {f1(NV['플리츠원피스'][1]['yoy'])}% 많았습니다.",
         compare="'원피스' 검색량 감소 폭은 MLB 26S 원피스 판매 수량 감소 폭과 비슷해, 26S 판매 감소는 MLB만의 결과가 아니라 한국 원피스 수요 감소와 같은 쪽입니다. "
                 "'롱원피스' 검색량이 줄어든 결과는 MLB Long 모델 판매율이 높았던 결과와 반대입니다.",
         use="28S 한국 물량은 27S 발주 수준에서 늘리지 않고, Long 모델의 한국 판매는 2027년 4월 27S 판매율을 보고 정합니다.",
         ev=[E(len(NV), "네이버 키워드 수", "pack.naver_kwd.top"), NVE("원피스", "cy", "26S 기간 검색량"), NVE("원피스", "yoy", "전년 대비(%)") | {"abs": True}, NVE("롱원피스", "yoy", "전년 대비(%)") | {"abs": True},
             NVE("휴양지원피스", "yoy", "전년 대비(%)") | {"abs": True}, NVE("플리츠원피스", "yoy", "전년 대비(%)")],
         verdict={"Long": "다름"}),
    dict(src="중국 VOC", title="중국 매장 조사 자료에는 원피스 응답이 없습니다",
         saw="MLB 중국 지사 매장 조사 자료에는 원피스 응답이 없어, 중국 고객 의견 비교는 하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 RED 게시물로만 확인했습니다.",
         use="28S 판단에는 쓰지 않습니다.",
         ev=[], nocheck=True, verdict={"Wellness·Off Shoulder": "자료 없음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Monogram Collar", claim="중국 Monogram 모델은 Collar 넥이 Open Collar보다 판매율이 높다", own="두 해 모두(모델 한 해 1~2개, 신호)", action=f"리오더는 Monogram Collar 모델 {CNT['mono_col27']}개부터 늘리고, Open Collar 모델 {CNT['mono_open27']}개는 2027년 4월 27S 중국 판매율로 점검"),
    dict(key="나시 × 넥", claim="나시 원피스는 Collar 넥이 높고 Round 넥이 낮다", own="두 해 모두(Collar 한 해 1개, 신호)", action=f"28S 나시 모델은 Collar 나시({CNT['slc27']}개)를 먼저 검토"),
    dict(key="Long", claim="Long 기장(Over 핏) 모델은 판매율이 높다", own="두 해 모두(한 해 1개, 신호)", action=f"27S Long 모델 {CNT['long27']}개의 한국 판매 여부를 결정 항목으로 둠"),
    dict(key="Wellness·Off Shoulder", claim="중국 Wellness·Off Shoulder 모델은 판매율이 낮다", own="26S만(Off Shoulder 1개), 25S는 반대", action=f"27S 중국 Wellness {n0(wC)}pcs는 2027년 4월 27S 중국 판매율 점검 대상"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개이고, 제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"확대 후보 {CNT['up']}개는 중국 Monogram Aop 하나로 판정된 Monogram Collar 모델입니다. 유지(판단 보류) {CNT['hold']}개 중 {CNT['hold_open']}개는 Monogram이지만 두 해 모두 판매율이 낮았던 Open Collar 넥이라 높은 값과 낮은 값이 함께 걸린 모델이고, "
                     f"나머지는 Rib·Pique 조직으로 낮은 값에만 걸렸지만 기준상 제외 후보가 되려면 낮은 조합이 있어야 해서 보류로 남았습니다.",
                ev=CE("n27", "up", "hold", "nob", "hold_open"))
p4_qty = dict(text=f"27S 발주 모델 {CNT['n27']}개의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 제외 후보가 없어 확대 후보 모델로 옮길 물량이 없기 때문입니다. "
                   f"27S 발주는 이미 26S 입고(한국 {n0(SUM['KOR']['cy']['stor'])}pcs, 중국 {n0(SUM['CHN']['cy']['stor'])}pcs)보다 적고, 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량(한국 {n0(SCR['KOR']['vol_g0'])}pcs, 중국 {n0(SCR['CHN']['vol_g0'])}pcs)보다도 적습니다.",
              ev=qty_ev + CE("n27") + [E(SUM["KOR"]["cy"]["stor"], "한국 26S 입고(pcs)", "pack.internal.summary.KOR.cy.stor"), E(SUM["CHN"]["cy"]["stor"], "중국 26S 입고(pcs)", "pack.internal.summary.CHN.cy.stor"),
                                       E(SCR["KOR"]["vol_g0"], "한국 필요 물량(pcs)", "pack.internal.scale.category.regions.KOR.vol_g0"), E(SCR["CHN"]["vol_g0"], "중국 필요 물량(pcs)", "pack.internal.scale.category.regions.CHN.vol_g0")])

# ── 28S 추천 상품(확대 후보 묶음) ─────────────────────────────────
ROWS = PL["rows"]
GDEF = [
    ("Oldmoney × Slim · Monogram Collar", lambda m: True,
     lambda: (f"중국 Monogram Aop 모델의 판매율은 26S {f1(SV('GRAPHIC','Monogram Aop','CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC','Monogram Aop','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다. "
              f"그중 Collar 넥 모델은 26S {nm26('3FOPM0163')}이 {f1(CY['3FOPM0163']['st'])}%, 25S {nm25('3FOPM0353')}이 {f1(LY['3FOPM0353']['cl_st'])}%로 26S 모델 중 {RK26['3FOPM0163']}위, 25S 모델 중 {RK25['3FOPM0353']}위였습니다.",
              [SR("GRAPHIC", "Monogram Aop", "CHN", "st", "26S 판매율"), SR("GRAPHIC", "Monogram Aop", "CHN", "ly_st", "25S 마감 판매율"), S26("3FOPM0163"), S25("3FOPM0353"), RKE("3FOPM0163"), RKE("3FOPM0353", True)]),
     ["3FOPM0163", "3FOPM0263"]),
]
rec_groups, used = [], set()
for title, flt, whyf, ev26 in GDEF:
    mm = [m for m in up_m if flt(m) and m["code"] not in used]
    if not mm:
        continue
    used |= {m["code"] for m in mm}
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    why, wev = whyf()
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)"), QE(mono_open27, "CHN", "27S Monogram Open Collar 중국 발주(pcs)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    qty_txt = (f"27S 모델 {len(mm)}개를 27S 발주대로 중국 {n0(q28['CHN'])}pcs로 추천합니다. 옮겨 받을 물량이 없어 지금은 늘리지 않고, 2027년 4월 27S 중국 판매율이 중국 OP 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다. "
               f"같은 Monogram이라도 Open Collar 모델의 27S 중국 발주는 {n0(moC)}pcs로 이 묶음보다 많습니다.")
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
g0n = len(rec_groups[0]["codes"])
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 제외 후보가 {CNT['cut']}개라 옮겨 받을 물량이 없어 27S 발주대로 추천하며, 확대 후보에 더한 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다. "
                      f"확대 후보 {g0n}개는 모두 중국 전용 Oldmoney Monogram Collar 모델이라 한 묶음으로 놓았습니다.",
                 ev=CE("judged", "rec", "up", "cut") + [E(add_reg[r], f"{RN_[r]} 확대 후보에 더한 물량(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")])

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
    dict(tag="한국 black", text=f"한국 black 컬러 단위(스타일 × 컬러) {FV('KOR','black','n')}개의 26S 판매율은 {f1(FV('KOR','black','st'))}%로 한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%보다 높았고, 25S 상품 누적 판매율도 {f1(FV('KOR','black','ly_st'))}%로 높아 두 해 모두 확인됐습니다. "
                                f"그런데 27S 한국 발주의 black 비중은 {f1(MX('KOR','black')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%보다 작습니다.",
         ev=[FR("KOR", "black", "n", "26S 컬러 단위 수"), FR("KOR", "black", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"),
             MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="한국 white", text=f"한국 white 컬러 단위 {FV('KOR','white','n')}개의 26S 판매율은 {f1(FV('KOR','white','st'))}%, 25S 상품 누적 판매율은 {f1(FV('KOR','white','ly_st'))}%로 두 해 모두 한국 평균보다 낮았습니다. "
                                f"27S 한국 발주의 white 비중은 {f1(MX('KOR','white')[1]['ord_pct'])}%로 26S 한국 판매 비중 {f1(MX('KOR','white')[1]['sale_pct'])}%보다 큽니다.",
         ev=[FR("KOR", "white", "n", "26S 컬러 단위 수"), FR("KOR", "white", "st", "26S 판매율"), FR("KOR", "white", "ly_st", "25S 상품 누적 판매율"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "white", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="중국 컬러", text=f"중국은 두 해 모두 확인된 컬러 계열이 없습니다. white 컬러 단위의 26S 판매율은 {f1(FV('CHN','white','st'))}%, black은 {f1(FV('CHN','black','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%와 비슷했습니다. "
                               f"중국 pink 컬러 단위 {FV('CHN','pink','n')}개의 26S 판매율은 {f1(FV('CHN','pink','st'))}%로 평균과 같았는데, 27S 중국 발주의 pink 비중은 {f1(MX('CHN','pink')[1]['ord_pct'])}%로 26S 판매 비중 {f1(MX('CHN','pink')[1]['sale_pct'])}%보다 훨씬 작습니다.",
         ev=[FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("CHN", "pink", "n", "26S 컬러 단위 수"), FR("CHN", "pink", "st", "26S 판매율"),
             MR("CHN", "pink", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "pink", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="시장 컬러", text=f"무신사 원피스 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%, white {MKC['musinsa']['dist']['white']}%였고, "
                               f"경쟁사 상품 전체에서는 black {MKC['competitors']['all']['dist']['black']}%, white {MKC['competitors']['all']['dist']['white']}%였습니다. 한국 시장도 black 비중이 가장 커, 한국 black 판매율이 높았던 결과와 같은 쪽입니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "grey", "white")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "white")]),
    dict(tag="28S 컬러 물량", text=f"한국 28S 컬러 물량은 black을 27S {n0(FP('KOR','black')[1]['q27'])}pcs에서 {n0(FP('KOR','black')[1]['q28'])}pcs로 늘리고 white를 {n0(FP('KOR','white')[1]['q27'])}pcs에서 {n0(FP('KOR','white')[1]['q28'])}pcs로 줄입니다. "
                                   "모델마다 27S 컬러 발주에 두 해 확인된 계열의 판매율 배수(계열 26S 판매율 ÷ 한국 평균)를 곱해 나눈 결과이고, 한국 전체 물량은 바뀌지 않습니다. 중국은 두 해 확인된 계열이 없어 27S 컬러 발주 비중대로 둡니다.",
         ev=[FPR("KOR", "black", "q27", "27S 발주(pcs)"), FPR("KOR", "black", "q28", "28S 제안(pcs)"), FPR("KOR", "white", "q27", "27S 발주(pcs)"), FPR("KOR", "white", "q28", "28S 제안(pcs)")]),
]
top_color = dict(text=f"한국 black 컬러 단위 판매율이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균보다 높고 white는 두 해 모두 낮았기 때문에, "
                      f"한국 28S 컬러 물량은 black을 {n0(FP('KOR','black')[1]['q27'])}pcs에서 {n0(FP('KOR','black')[1]['q28'])}pcs로 늘리고 white를 {n0(FP('KOR','white')[1]['q27'])}pcs에서 {n0(FP('KOR','white')[1]['q28'])}pcs로 줄입니다. 중국은 27S 컬러 발주 비중대로 둡니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FPR("KOR", "black", "q27", "27S 발주(pcs)"), FPR("KOR", "black", "q28", "28S 제안(pcs)"),
                     FPR("KOR", "white", "q27", "27S 발주(pcs)"), FPR("KOR", "white", "q28", "28S 제안(pcs)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"WEAVE": "조직", "DENIER_YARN": "원사 굵기", "FABRIC_BLEND": "혼용", "NECK_TYPE": "넥 타입", "FIBER_CONTENT": "혼용률", "RA": "텍스처(Ra)", "GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else t))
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
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
        ev += [E(float(d), f"{COLK.get(col, col)} 라벨값 속 숫자", "라벨값") for d in set(re.findall(r'\d+', v1 + ' ' + v9))]
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    if col == "DENIER_YARN":
        regs.append("27S 발주 모델은 원사 굵기를 26S와 다른 단위(nm·D 등)로 적어, 26S 값과 같은 라벨의 27S 모델이 없습니다.")
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
mono_ev = [SR("GRAPHIC", "Monogram Aop", "CHN", "st", "26S 판매율"), SR("GRAPHIC", "Monogram Aop", "CHN", "ly_st", "25S 마감 판매율"), S26("3FOPM0163"), S25("3FOPM0353")]
top_new = [
    dict(text=f"중국 Monogram Aop 모델의 판매율이 26S {f1(SV('GRAPHIC','Monogram Aop','CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC','Monogram Aop','CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았고 그중 Collar 넥 모델(26S {f1(CY['3FOPM0163']['st'])}%, 25S {f1(LY['3FOPM0353']['cl_st'])}%)이 가장 높았기 때문에, "
              f"28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 Monogram Collar 모델 {g0n}개부터 늘립니다. 제외 후보가 없어 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
         ev=mono_ev + CE("judged") + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")] + qty_ev),
    dict(text=f"Monogram Open Collar 모델의 판매율이 26S {f1(mo26['st'])}%, 25S 마감 {f1(mo25['st'])}%로 Collar 모델보다 두 해 모두 낮았는데 27S 중국 발주는 Open Collar 모델이 {n0(moC)}pcs로 Collar 모델 {n0(mcC)}pcs의 {f1(mo_x)}배이기 때문에, "
              f"2027년 4월 27S 중국 판매율에서 {nm27('3FOPM0273')}이 중국 OP 평균보다 낮으면 28S 중국 Monogram 물량을 Collar 모델 쪽으로 옮길지 정합니다.",
         ev=[AE("mo26", "st", "판매율"), AE("mo25", "st", "마감 판매율"), QE(mono_open27, "CHN", "27S Monogram Open Collar 중국 발주(pcs)"), QE(mono_col27, "CHN", "27S Monogram Collar 중국 발주(pcs)"),
             E(mo_x, "Open Collar 중국 발주 ÷ Collar 중국 발주(배)", "계산: 위 두 값")]),
    top_color,
    dict(text=f"중국 Wellness 모델의 26S 중국 판매율이 {f1(well26['CHN'])}%로 중국 평균 {f1(A['CHN'])}%보다 크게 낮았는데 27S 중국 발주의 {f1(w_share)}%({n0(wC)}pcs)가 Wellness 모델이기 때문에, 중국 Wellness 리오더는 2027년 4월 27S 중국 판매율을 본 뒤 정합니다. "
              f"한국은 Wellness 모델 판매율이 {f1(well26['KOR'])}%로 한국 평균과 비슷해, 한국 Wellness 모델 {CNT['kor_well']}개({n0(wK)}pcs)는 27S 발주대로 둡니다.",
         ev=[AE("well26", "CHN", "중국 판매율"), avg_ev[2], E(w_share, "27S Wellness 중국 발주 ÷ 중국 27S 발주(%)", "계산"), QE(well27, "CHN", "27S Wellness 중국 발주(pcs)"), AE("well26", "KOR", "한국 판매율"),
             QE(well27, "KOR", "27S Wellness 한국 발주(pcs)")] + CE("kor_well")),
]

p5 = [
    dict(text=f"27S 중국 Monogram 발주는 Open Collar 모델 {CNT['mono_open27']}개가 {n0(moC)}pcs, Collar 모델 {CNT['mono_col27']}개가 {n0(mcC)}pcs입니다. 두 해 모두 Collar 모델 판매율({f1(CY['3FOPM0163']['st'])}%, {f1(LY['3FOPM0353']['cl_st'])}%)이 Open Collar 모델({f1(mo26['st'])}%, {f1(mo25['st'])}%)보다 높았습니다. "
              f"2027년 4월 27S 중국 판매율을 보고 28S 중국 Monogram 물량을 Collar 모델 쪽으로 옮길지 정합니다.",
         ev=CE("mono_open27", "mono_col27") + [QE(mono_open27, "CHN", "27S Monogram Open Collar 중국 발주(pcs)"), QE(mono_col27, "CHN", "27S Monogram Collar 중국 발주(pcs)"), S26("3FOPM0163"), S25("3FOPM0353"),
                                                AE("mo26", "st", "판매율"), AE("mo25", "st", "마감 판매율")]),
    dict(text=f"한국에서 26S 판매율이 가장 높았던 {nm26('3FOPM0163')}(한국 {f1(CY['3FOPM0163']['kor_st'])}%)과 같은 Monogram Collar 모델은 27S 한국 발주가 없고, 한국 Oldmoney 모델은 Open Collar인 {nm27('3FOPM0273')}(한국 {n0(MM['3FOPM0273']['ord_kor'])}pcs)뿐입니다. "
              "28S 한국에 Monogram Collar 모델을 더할지 정합니다.",
         ev=[S26("3FOPM0163", "kor_st", "한국 26S 판매율(%)"), E(MM["3FOPM0273"]["ord_kor"], "3FOPM0273 한국 27S 발주(pcs)", "calc.models27.3FOPM0273.ord_kor")]),
    dict(text=f"Long 기장 모델은 두 해 모두 판매율이 평균보다 높았지만(26S {f1(CY['3FOPB0163']['st'])}%, 25S {f1(LY['3FOPB0153']['cl_st'])}%) 27S Long 모델 {CNT['long27']}개는 한국 발주가 없고 모두 Slim 핏입니다. "
              f"네이버 '롱원피스' 검색량은 {f1(-NV['롱원피스'][1]['yoy'])}% 줄어 반대 신호도 있어, 28S 한국에 Over 핏 Long 모델을 다시 둘지 정합니다.",
         ev=[S26("3FOPB0163"), S25("3FOPB0153"), NVE("롱원피스", "yoy", "전년 대비(%)") | {"abs": True}] + CE("long27")),
    dict(text=f"27S 나시 모델 {CNT['sl27']}개 중 두 해 모두 판매율이 높았던 Collar 나시는 {nm27('3FOPA1173')}(중국 {n0(q(slc27, 'CHN'))}pcs) {CNT['slc27']}개뿐입니다. "
              f"Round 나시 모델은 26S {f1(slr26['st'])}%, 25S {f1(slr25['st'])}%로 두 해 모두 낮았습니다. 2027년 4월 27S 판매율에서 Collar 나시가 OP 평균보다 높으면 28S 나시 모델 중 Collar 나시 수를 늘릴지 정합니다.",
         ev=CE("sl27", "slc27") + [QE(slc27, "CHN", "27S Collar 나시 중국 발주(pcs)"), AE("slr26", "st", "판매율"), AE("slr25", "st", "마감 판매율")]),
    dict(text=f"2027년 4월 27S 판매율로는 25S 판매율이 높았던 Wellness Round 반팔 Rib 사양의 {nm27('3FOPA0173')}, 26S에 없던 V Neck·Henley Neck·Square Neck·Zip Up·Scoop 넥 모델, Tricot 조직 모델을 확인합니다.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "넥 × 그래픽 · 소매 × 넥 · 라이프스타일 묶음: 라벨 판정 컬럼 조합이 아니라서 팩 스타일 표의 26S·25S 입고와 판매를 그대로 더해 판매율을 냈습니다. 모델이 한 해 1~2개라 모두 신호입니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 옮길 물량이 없으면 확대 후보도 27S 발주대로 둡니다."]
gaps = ["컬럼 2·3개 조합 중 두 해 확인된 조합이 한 지역에서도 없어, 28S 판단은 라벨값 하나와 모델 1~2개짜리 묶음 신호에 기댑니다.",
        f"26S 모델 {O['n26']}개 중 {sum(1 for s in CYL if lab(s, 'LENGTH_NM') == 'TBA')}개는 기장 칸이 미입력이라, 기장 판단은 Long 모델(한 해 1개씩)로만 했습니다.",
        "MLB 중국 지사 매장 조사 자료에 원피스 응답이 없어 중국 고객 의견을 비교하지 못했습니다. 한국 고객 의견은 무신사 경쟁 상품 후기로 대신했습니다.",
        "RED(샤오홍슈) 게시물은 26S 판매 기간 중 2026년 8월 한 달 70건만 있어 신호로만 썼습니다.",
        "무신사 랭킹은 26S 판매 기간 중 마지막 4주(8/6~8/27)만 들어 있고, 경쟁사 카탈로그는 지금(11월) 팔고 있는 상품이라 S/S 원피스만의 비중이 아닙니다.",
        "티몰 상위 상품에는 2026년 가을 신상(秋季新款)이 섞여 있습니다.",
        "27S 모델 정보의 '닮은 26S 모델' 칸이 모두 같은 26S 모델을 가리켜, 27S 모델과 26S 모델의 연결은 라벨값으로 직접 했습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"중국 Monogram Aop 모델의 판매율이 26S·25S 마감 두 해 모두 중국 평균보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 Monogram Collar 모델 {g0n}개부터 늘립니다.",
    f"· 물량 — 제외 후보가 {CNT['cut']}개라 옮길 물량이 없어, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 26S 판매 수량은 25S 같은 주보다 {f1(-SUM['TTL']['sale_yoy_same_week_pct'])}% 적었고, 네이버 '원피스' 검색량도 {f1(-NV['원피스'][1]['yoy'])}% 줄었습니다.",
    f"· 넥 — Monogram 안에서 Open Collar 모델은 두 해 모두 Collar 모델보다 판매율이 낮았는데, 27S 중국 발주는 Open Collar 모델이 Collar 모델의 {f1(mo_x)}배입니다.",
    f"· 구성 — 27S 모델 {CNT['n27']}개 중 {CNT['slim27']}개가 Slim 핏이고, 두 해 모두 판매율이 높았던 Over 핏 Long 모델과 Collar 나시 모델은 27S 한국 발주가 없습니다.",
    f"· 지역 — 중국 Wellness 모델의 26S 판매율은 {f1(well26['CHN'])}%였는데 27S 중국 발주의 {f1(w_share)}%가 Wellness 모델이고, 한국은 Wellness 판매율이 {f1(well26['KOR'])}%로 평균과 비슷했습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "cut", "n27", "slim27") + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"),
                                                          E(-SUM["TTL"]["sale_yoy_same_week_pct"], "26S 판매 수량 25S 같은 주 대비 감소(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct"),
                                                          NVE("원피스", "yoy", "전년 대비(%)") | {"abs": True}, E(mo_x, "Open Collar 중국 발주 ÷ Collar 중국 발주(배)", "계산"),
                                                          AE("well26", "CHN", "중국 판매율"), AE("well26", "KOR", "한국 판매율"), E(w_share, "27S Wellness 중국 발주 ÷ 중국 27S 발주(%)", "계산")])

out = dict(stem=STEM, title="OP 28S — 라벨값으로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question="28S 중국 Monogram 물량을 Open Collar 모델에서 Collar 모델 쪽으로 옮길까?", options=["2027년 4월 27S 중국 판매율을 보고 옮깁니다", "27S 발주 비중대로 둡니다"], recommend="2027년 4월 27S 중국 판매율을 보고 옮깁니다", why=p5[0]["text"]),
               dict(question="28S 한국에 Monogram Collar 원피스를 더할까?", options=["한국에도 Monogram Collar 모델을 둡니다", "중국 전용으로 둡니다"], recommend="한국에도 Monogram Collar 모델을 둡니다", why=p5[1]["text"]),
           ],
           cut_note=dict(text=f"OP에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
