"""12/21 새 판 TO_28S(탑 · 나시 티셔츠) 원고 — ne_write_SWT.py 와 같은 틀·출력 형식.
숫자는 review/new/TO_28S_calc.json · 팩(new/r79/override/packs/TO_28S.json) · research/ne/gap_TO_28S.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
TO 사정
  - 26S 모델 14개 · 25S 6개 · 27S 11개. 두 해 확인 조합은 0개, 두 해 확인 라벨값은 Stretch O·Mid 무게(모두 낮음)뿐이다.
    27S 모델 판정은 유지(판단 보류) 9개 · 근거 없음 2개로, 늘리거나 뺄 모델이 없다(rec.groups 비움).
  - 판정 칸 밖의 성별(UNISEX·WOMEN'S)이 두 해 모두 가장 뚜렷한 차이를 보여, 팩 스타일 표에서 직접 합산해 근거로 쓴다.
    판매율은 지역별(한국·중국)로만 비교한다(지역 합산 판매율은 기타 지역이 빠져 TO 전체 평균과 기준이 다름).
  - 티몰 TO 상위 상품은 운동 내의·요가 탱크가 대부분이라 MLB 나시와 직접 비교하기 어렵다. 중국 매장 조사(VOC)는 TO 응답이 없다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_TO.py  →  analysis/new/TO_28S.json
"""
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "TO_28S", "TO"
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

# ── 팩 축(라이프스타일·성별·핏·기장) 값 ───────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# ── 팩 스타일 표 합산(판정 칸 밖: 성별 · 조직 · 넥 · 기장) ─────────────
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


UNI, WOM = "UNISEX", "WOMEN'S"
isU = lambda x: lab(x, "gender") == UNI
isW = lambda x: lab(x, "gender") == WOM
uni26 = A_("uni26", "26S UNISEX", isU)
uni25 = A_("uni25", "25S UNISEX", isU, ly=True)
wom26 = A_("wom26", "26S WOMEN'S", isW)
wom25 = A_("wom25", "25S WOMEN'S", isW, ly=True)
crop26 = A_("crop26", "26S Crop 기장", lambda x: lab(x, "LENGTH_NM") == "Crop")
crop25 = A_("crop25", "25S Crop 기장", lambda x: lab(x, "LENGTH_NM") == "Crop", ly=True)
rib26 = A_("rib26", "26S Rib 조직", lambda x: lab(x, "WEAVE") == "Rib")
rib25 = A_("rib25", "25S Rib 조직", lambda x: lab(x, "WEAVE") == "Rib", ly=True)
hal26 = A_("hal26", "26S Halter Neck", lambda x: lab(x, "NECK_TYPE") == "Halter Neck")
wel26 = A_("wel26", "26S Wellness", lambda x: lab(x, "lifestyle") == "Wellness")
tot26 = A_("tot26", "26S TO 전체", lambda x: True)
tot25 = A_("tot25", "25S TO 전체", lambda x: True, ly=True)

# 27S 구성(팩 ny_all · calc.models27)
uni_m = [m for m in M if lab(NY[m["code"]], "gender") == UNI]
wom_m = [m for m in M if lab(NY[m["code"]], "gender") == WOM]
wom_cn = [m for m in wom_m if m["ord_chn"] > 0]
so27 = [m for m in M if lab(NY[m["code"]], "STRECH") == "O"]
so27w = [m for m in so27 if m in wom_m]
semi27 = [m for m in M if lab(NY[m["code"]], "LENGTH_NM") == "Semi Crop"]
crop27 = [m for m in M if lab(NY[m["code"]], "LENGTH_NM") == "Crop"]
rib27 = [m for m in M if lab(NY[m["code"]], "WEAVE") == "Rib"]
hal27 = [m for m in M if lab(NY[m["code"]], "NECK_TYPE") == "Halter Neck"]
hen27 = [m for m in M if lab(NY[m["code"]], "NECK_TYPE") == "Henley Neck"]
uneck27 = [m for m in M if lab(NY[m["code"]], "NECK_TYPE") == "U Neck"]
wel27 = [m for m in M if m["lifestyle"] == "Wellness"]
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")
chn_w_x = q(wom_m, "CHN") / wom26["CHNs"]
chn_u_chg = (q(uni_m, "CHN") / uni26["CHNs"] - 1) * 100
wom_share26 = wom26["CHNs"] * 100 / tot26["CHNs"]
wom_share27 = q(wom_m, "CHN") * 100 / q(M, "CHN")

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "TO 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "TO 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
reg_avg_ev = [avg_ev[1], avg_ev[2], avg_ev[4], avg_ev[5]]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": 0, "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "uni27": len(uni_m), "wom27": len(wom_m), "wom_cn": len(wom_cn), "so27": len(so27), "so27w": len(so27w), "semi27": len(semi27), "crop27": len(crop27),
       "rib27": len(rib27), "hal27": len(hal27), "hen27": len(hen27), "uneck27": len(uneck27), "wel27": len(wel27),
       "nob_uni": sum(1 for m in nob_m if m in uni_m), "hold_wom": sum(1 for m in hold_m if m in wom_m)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수",
      "uni27": "27S UNISEX 모델 수", "wom27": "27S WOMEN'S 모델 수", "wom_cn": "27S WOMEN'S 중 중국 발주 모델 수", "so27": "27S Stretch O 모델 수", "so27w": "27S Stretch O 중 WOMEN'S 모델 수",
      "semi27": "27S Semi Crop 기장 모델 수", "crop27": "27S Crop 기장 모델 수", "rib27": "27S Rib 조직 모델 수", "hal27": "27S Halter Neck 모델 수", "hen27": "27S Henley Neck 모델 수",
      "uneck27": "27S U Neck 모델 수", "wel27": "27S Wellness 모델 수", "nob_uni": "근거 없음 중 UNISEX 모델 수", "hold_wom": "유지(판단 보류) 중 WOMEN'S 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
NYE = lambda v, label: E(v, label, "pack.internal.styles.ny_all (센 수)")
uni_ev = [AE("uni26", "n", "모델 수"), AE("uni26", "KOR", "한국 판매율"), AE("uni26", "CHN", "중국 판매율"), AE("uni25", "n", "모델 수"), AE("uni25", "KOR", "한국 마감 판매율"), AE("uni25", "CHN", "중국 마감 판매율")]
wom_ev = [AE("wom26", "n", "모델 수"), AE("wom26", "KOR", "한국 판매율"), AE("wom26", "CHN", "중국 판매율"), AE("wom25", "n", "모델 수"), AE("wom25", "KOR", "한국 마감 판매율"), AE("wom25", "CHN", "중국 마감 판매율")]
chnw_ev = [QE(wom_m, "CHN", "27S WOMEN'S 중국 발주(pcs)"), AE("wom26", "CHNs", "중국 입고(pcs)"), E(round(chn_w_x, 1), "27S WOMEN'S 중국 발주 ÷ 26S WOMEN'S 중국 입고(배)", "계산: 위 두 값")]

# ── 라이프스타일 × 핏 칸(팩 scale) ─────────────────────────────────
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
OVD = lambda ls, ft: CELLS[ci(ls, ft)]["ord_vs_demand"]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 탑·나시 티셔츠(TO) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"TO는 26S 모델이 {O['n26']}개, 25S 모델이 {O['n25']}개, 27S 발주 모델이 {O['n27']}개뿐이라, 라벨값 하나에 모델이 서너 개 이하인 경우가 많습니다. 그래서 모델이 적거나 26S에서만 확인된 값은 '신호'로 적었습니다. "
                     f"라벨 판정에 쓴 컬럼은 원단 무게, 신축(Stretch), 원사 굵기, 그래픽 세부, 원단 중량, 후가공 {len(O['cols'])}개이고, 성별·핏·기장·조직·넥 타입은 팩 스타일 표에서 지역별로 따로 합산했습니다.",
                ev=avg_ev + [R("own.n26", "26S TO 모델 수"), R("own.n25", "25S TO 모델 수"), R("own.n27", "27S TO 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "성별처럼 판정 컬럼이 아닌 값은 한국과 중국을 나눠 26S·25S 입고와 판매를 더해 판매율을 냈습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="성별 · 두 해 높음", text=f"UNISEX 기본 나시 모델의 판매율은 한국이 26S {f1(uni26['KOR'])}%, 25S 마감 {f1(uni25['KOR'])}%, 중국이 26S {f1(uni26['CHN'])}%, 25S 마감 {f1(uni25['CHN'])}%로 두 지역 모두 두 해 연속 평균보다 높았습니다(한국 평균 {f1(A['KOR'])}%·{f1(LA['KOR'])}%, 중국 평균 {f1(A['CHN'])}%·{f1(LA['CHN'])}%). "
                                f"WOMEN'S 모델은 한국 {f1(wom26['KOR'])}%·{f1(wom25['KOR'])}%, 중국 {f1(wom26['CHN'])}%·{f1(wom25['CHN'])}%로 두 지역 모두 두 해 연속 평균보다 낮았습니다. 26S UNISEX 모델은 {uni26['n']}개(25S {uni25['n']}개), WOMEN'S 모델은 {wom26['n']}개(25S {wom25['n']}개)입니다. "
                                f"그런데 27S 발주는 UNISEX 모델 {CNT['uni27']}개, WOMEN'S 모델 {CNT['wom27']}개로, WOMEN'S 쪽 모델 수가 더 많습니다.",
         ev=uni_ev + wom_ev + reg_avg_ev + CE("uni27", "wom27")),
    dict(tag="신축 · 두 해 낮음", text=f"Stretch O 모델 {SV('STRECH','O','ALL','n')}개의 전체 판매율은 26S {f1(SV('STRECH','O','ALL','st'))}%, 25S 마감 {f1(SV('STRECH','O','ALL','ly_st'))}%로 두 해 모두 TO 평균(26S {f1(A['ALL'])}%, 25S {f1(LA['ALL'])}%)보다 낮았습니다. "
                                f"다만 26S Stretch O 모델은 모두 WOMEN'S Slim 모델이라, 낮은 판매율이 신축 사양 때문인지 여성 Slim 핏 때문인지 이 자료로는 나눌 수 없습니다. 27S Stretch O 모델은 {CNT['so27']}개이고 그중 {CNT['so27w']}개가 WOMEN'S입니다.",
         ev=[SR("STRECH", "O", "ALL", "n", "26S 모델 수"), SR("STRECH", "O", "ALL", "st", "26S 판매율"), SR("STRECH", "O", "ALL", "ly_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3]] + CE("so27", "so27w")),
    dict(tag="원단 무게 · 두 해 낮음", text=f"원단 무게 Mid 모델 {SV('PRDT_WEIGHT','Mid','ALL','n')}개의 전체 판매율은 26S {f1(SV('PRDT_WEIGHT','Mid','ALL','st'))}%, 25S 마감 {f1(SV('PRDT_WEIGHT','Mid','ALL','ly_st'))}%로 두 해 모두 평균보다 낮았고, 중국 판매율도 26S {f1(SV('PRDT_WEIGHT','Mid','CHN','st'))}%, 25S 마감 {f1(SV('PRDT_WEIGHT','Mid','CHN','ly_st'))}%로 낮았습니다. "
                                    f"가벼운 Mid Light 모델은 26S {f1(SV('PRDT_WEIGHT','Mid Light','ALL','st'))}%였지만 대부분 UNISEX 모델이었고, Mid Light인 WOMEN'S 모델 여성 스트릿 로고 크롭 나시 티셔츠(3FTOB0363)는 {f1(CY['3FTOB0363']['st'])}%였습니다. 그래서 원단을 가볍게 바꾸는 것만으로 WOMEN'S 모델 판매율이 오른다고 보지 않습니다. 27S Mid 무게 모델은 {O['singles']['PRDT_WEIGHT']['Mid']['ny_n']}개입니다.",
         ev=[SR("PRDT_WEIGHT", "Mid", "ALL", "n", "26S 모델 수"), SR("PRDT_WEIGHT", "Mid", "ALL", "st", "26S 판매율"), SR("PRDT_WEIGHT", "Mid", "ALL", "ly_st", "25S 마감 판매율"),
             SR("PRDT_WEIGHT", "Mid", "CHN", "st", "26S 판매율"), SR("PRDT_WEIGHT", "Mid", "CHN", "ly_st", "25S 마감 판매율"), SR("PRDT_WEIGHT", "Mid Light", "ALL", "st", "26S 판매율"),
             E(CY["3FTOB0363"]["st"], "3FTOB0363 26S 판매율", "pack.internal.styles.cy_all.3FTOB0363.st"), SN("PRDT_WEIGHT", "Mid")]),
    dict(tag="기장 · 두 해 낮음", text=f"Crop 기장 모델 {crop26['n']}개의 판매율은 한국 26S {f1(crop26['KOR'])}%, 중국 26S {f1(crop26['CHN'])}%였고, 25S 마감에서도 Crop 모델 {crop25['n']}개가 한국 {f1(crop25['KOR'])}%, 중국 {f1(crop25['CHN'])}%로 두 지역 모두 평균보다 낮았습니다. "
                                f"Crop 모델도 모두 WOMEN'S Slim·Comfortable 모델이라 성별 결과와 겹칩니다. 27S는 Crop 모델을 {CNT['crop27']}개로 줄이고 26S에 1개뿐이던 Semi Crop 모델을 {CNT['semi27']}개로 늘렸으므로, Semi Crop은 27S 판매율로 처음 판단하게 됩니다.",
         ev=[AE("crop26", "n", "모델 수"), AE("crop26", "KOR", "한국 판매율"), AE("crop26", "CHN", "중국 판매율"), AE("crop25", "n", "모델 수"), AE("crop25", "KOR", "한국 마감 판매율"), AE("crop25", "CHN", "중국 마감 판매율"),
             E(AXV("LENGTH_NM", "Semi Crop", "cy_n"), "26S Semi Crop 모델 수", f"pack.internal.axes.{AXI['LENGTH_NM']}.rows (Semi Crop cy_n)")] + CE("crop27", "semi27")),
    dict(tag="넥 · 라이프스타일 · 신호", text=f"Halter Neck 모델 {hal26['n']}개의 한국 26S 판매율은 {f1(hal26['KOR'])}%로 한국 평균보다 낮았고, Wellness 모델 {wel26['n']}개도 한국 {f1(wel26['KOR'])}%, 중국 {f1(wel26['CHN'])}%로 두 지역 모두 평균보다 낮았습니다. "
                                       f"두 값 모두 26S 모델이 2~3개뿐인 신호입니다. 27S에는 Halter Neck 모델 {CNT['hal27']}개(한국 {n0(q(hal27, 'KOR'))}pcs)와 Wellness 모델 {CNT['wel27']}개가 있습니다.",
         ev=[AE("hal26", "n", "모델 수"), AE("hal26", "KOR", "한국 판매율"), AE("wel26", "n", "모델 수"), AE("wel26", "KOR", "한국 판매율"), AE("wel26", "CHN", "중국 판매율"),
             QE(hal27, "KOR", "27S Halter Neck 한국 발주(pcs)")] + CE("hal27", "wel27")),
]

C1, C2 = "Mid × 30", "Front Small Logo × Softie"
combos = [
    dict(tag="전체·한국 낮음 · 26S만", text=f"평균보다 낮았던 조합은 두 개였고 모두 26S에서만 확인됐습니다. 원단 무게 Mid × 원사 굵기 30 모델 {CV('ALL',C1,'n')}개의 전체 26S 판매율은 {f1(CV('ALL',C1,'st'))}%, Front Small Logo × Softie 후가공 모델 {CV('ALL',C2,'n')}개는 {f1(CV('ALL',C2,'st'))}%였습니다. "
                                         f"25S 마감 모델이 모자라 두 해 확인은 하지 못했고, 27S 모델은 원사 굵기를 '30S'처럼 다른 표기로 적고 후가공도 다른 값을 써서 두 조합 모두 27S 해당 모델이 {CV('ALL',C1,'ny_n')}개입니다.",
         ev=[E(30, "원사 굵기 라벨값 30", "calc.own.combos.ALL (Mid × 30)"), CR("ALL", C1, "n", "26S 모델 수"), CR("ALL", C1, "st", "26S 판매율"), CR("ALL", C2, "n", "26S 모델 수"), CR("ALL", C2, "st", "26S 판매율"), CR("ALL", C1, "ny_n", "27S 발주 모델 수")]),
]
effects = []
cells_note = dict(text=f"라이프스타일 × 핏 칸 안에서 모델 3개 이상인 사양이 없어 칸 안 사양은 비교하지 않았습니다. 대신 27S 발주 합계를 '26S만큼 팔고 25S 마감 판매율을 낼 때 필요한 물량'과 비교했습니다. "
                       f"27S 발주는 Sportive × Over에서 필요 물량의 {OVD('Sportive', 'Over')}배, Street × Over에서 필요 물량의 {OVD('Street', 'Over')}배로 모자랐고, Sportive × Slim에서 필요 물량의 {OVD('Sportive', 'Slim')}배, Wellness × Slim에서 필요 물량의 {OVD('Wellness', 'Slim')}배로 넘쳤습니다.",
                  ev=[CELL("Sportive", "Over", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Street", "Over", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CELL("Sportive", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Wellness", "Slim", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TK = {k: K_(k) for k in ("운동 내의", "요가", "튜브탑", "캐미솔", "Rib", "Slim", "크롭", "니트", "자수", "기능")}
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{TK[k]}.{f}", f"티몰 {TK[k]} · {lb}")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
D_ = mu["design"]
gax = {r["value"]: r for r in G["axes"]["len"]["rows"]}
gfit = {r["value"]: r for r in G["axes"]["fit"]["rows"]}
crop_g, short_g, slim_g = gax["크롭(허리선)"], gax["숏(엉덩이)"], gfit["슬림"]
GE = lambda v, label, path: E(v, label, "gap." + path)
NV = {t["kwd"]: (i, t) for i, t in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' · {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
p2 = [
    dict(src="티몰", title="중국 티몰 TO 판매량의 대부분은 운동 내의·요가 탱크였고, 로고·프린트 나시는 거의 없었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 TO 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. 운동 내의·브라(运动内衣·文胸) 상품이 상품 수의 {f1(tm[TK['운동 내의']]['n_pct'])}%, 판매량의 {f1(tm[TK['운동 내의']]['qty_pct'])}%였고, "
             f"요가·운동 탱크(瑜伽·健身·运动背心) 상품의 상품당 판매량은 전체 평균을 100으로 놓을 때 {tm[TK['요가']]['per_vs_all']}이었습니다. "
             f"반면 Slim(修身) {tm[TK['Slim']]['per_vs_all']}, 튜브탑·홀터(抹胸·挂脖) {tm[TK['튜브탑']]['per_vs_all']}, 크롭(短款) {tm[TK['크롭']]['per_vs_all']}, 니트(针织) {tm[TK['니트']]['per_vs_all']}로 평균보다 적었고, "
             f"자수·로고·프린트(刺绣·LOGO·印花) 상품은 {tm[TK['자수']]['n']}개뿐이었습니다.",
         compare="티몰 TO는 운동 내의 시장에 가까워, 로고 그래픽을 넣은 MLB 일상용 나시와 같은 상품군으로 보기 어렵습니다. 그래도 Slim·크롭 상품의 상품당 판매량이 평균보다 적었던 결과는 MLB WOMEN'S Slim·Crop 모델 판매율이 낮았던 결과와 같습니다.",
         use="28S 중국 TO 구성은 티몰 운동 내의 판매로 정하지 않고 자사 판매로 정합니다. 운동 내의 형태(브라탑)는 시장 추가 모델 후보로만 둡니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의"), TR_("운동 내의", "n_pct", "상품 수 비중(%)"), TR_("운동 내의", "qty_pct", "판매량 비중(%)")] +
            [TR_(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("요가", "Slim", "튜브탑", "크롭", "니트")] + [TR_("자수", "n", "상품 수")],
         verdict={"UNISEX": "자료 없음", "여성 Slim": "같음", "Crop": "같음", "Halter": "같음"}),
    dict(src="무신사", title="무신사 민소매 랭킹에서 기본 이너 나시(undershirt)의 랭킹 점수가 캐미솔·슬리브리스 탑보다 높았습니다",
         saw=f"무신사 민소매 티셔츠 랭킹 상품 {mu['n']}개(8/6~8/27) 중 undershirt(기본 이너 나시)와 camisole이 각각 {f1(D_['undershirt']['pct'])}%, Sleeveless Top이 {f1(D_['Sleeveless Top']['pct'])}%, Muscle Tee가 {f1(D_['Muscle Tee']['pct'])}%였습니다. "
             f"랭킹 점수 가운데값은 undershirt {D_['undershirt']['pts_med']:.1f}점, Sleeveless Top {D_['Sleeveless Top']['pts_med']:.1f}점, camisole {D_['camisole']['pts_med']:.1f}점, Muscle Tee {D_['Muscle Tee']['pts_med']:.1f}점이었습니다.",
         compare="기본 이너 나시의 랭킹 점수가 가장 높은 결과는 MLB UNISEX 기본 나시 판매율이 두 해 모두 높았던 결과와 같습니다. 캐미솔처럼 몸에 붙는 여성 나시는 랭킹 점수가 기본 이너 나시보다 낮았습니다.",
         use="28S 한국 구성에서 UNISEX 기본 나시 모델은 27S 발주대로 유지하고, 리오더를 늘릴 첫 대상으로 둡니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in ("undershirt", "Sleeveless Top", "Muscle Tee")] +
            [R(f"market.musinsa.design.{k}.pts_med", f"{k} 랭킹 점수 가운데값") for k in ("undershirt", "Sleeveless Top", "camisole", "Muscle Tee")],
         verdict={"UNISEX": "같음", "여성 Slim": "같음", "Crop": "자료 적음", "Halter": "자료 적음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 낮은 평점 후기에는 가슴 파임과 비침 불만이 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 컬러를 말한 후기가 {f1(rv['색상']['mention_pct'])}%였습니다. "
             "핏·사이즈 주제의 낮은 평점 후기에는 '가슴이 너무 파였다', '얇아서 비친다', '밑가슴 박음질에 신축성이 없다'는 내용이 있었고, 높은 평점 후기는 몸에 붙는 이너용 나시를 칭찬했습니다.",
         compare="파임·비침 불만은 몸에 붙는 여성 Slim 나시에서 나오는 불만이라, MLB WOMEN'S Slim 모델 판매율이 낮았던 이유 후보로 볼 수 있습니다. 다만 MLB 자사 후기가 아니므로 원인으로 확정하지 않습니다.",
         use="28S WOMEN'S Slim 모델은 품평에서 넥 파임 깊이와 원단 비침을 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews")],
         verdict={"UNISEX": "자료 없음", "여성 Slim": "확인 필요", "Crop": "자료 없음", "Halter": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 나시는 슬림 핏·크롭 기장이 많았고, 그래픽을 넣은 상품은 적었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 나시 상품 {n0(br['n'])}개 중 슬림 핏 상품은 {slim_g['mkt']['경쟁사']}%, 허리선 크롭 상품은 {crop_g['mkt']['경쟁사']}%, 엉덩이 길이 상품은 {short_g['mkt']['경쟁사']}%였습니다. "
             f"상품명 키워드로는 탱크탑 {f1(br['kw'][BK('탱크탑')]['pct'])}%, 브라탑·캡내장 {f1(br['kw'][BK('브라탑')]['pct'])}%, 니트·포인텔 {f1(br['kw'][BK('니트')]['pct'])}%, Rib {f1(br['kw'][BK('Rib')]['pct'])}%, 홀터넥 {f1(br['kw'][BK('홀터넥')]['pct'])}%, 그래픽·로고 {f1(br['kw'][BK('그래픽')]['pct'])}%였습니다.",
         compare=f"MLB 27S 발주 모델의 슬림 핏 비중은 {slim_g['mlb27']}%, 크롭 비중은 {crop_g['mlb27']}%로 경쟁사보다 높습니다. 경쟁사 구성은 WOMEN'S Slim·Crop 쪽이지만, MLB 자사 판매에서는 이 모델들의 판매율이 두 해 모두 낮아 경쟁사 비중과 자사 판매가 반대입니다.",
         use="경쟁사의 엉덩이 길이 나시 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 성별·핏 비중은 자사 판매로 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(slim_g["mkt"]["경쟁사"], "경쟁사 슬림 핏 비중(%)", "axes.fit.슬림.mkt.경쟁사"),
             GE(crop_g["mkt"]["경쟁사"], "경쟁사 크롭 기장 비중(%)", "axes.len.크롭(허리선).mkt.경쟁사"), GE(short_g["mkt"]["경쟁사"], "경쟁사 엉덩이 길이 비중(%)", "axes.len.숏(엉덩이).mkt.경쟁사"),
             BR_("탱크탑"), BR_("브라탑"), BR_("니트"), BR_("Rib"), BR_("홀터넥"), BR_("그래픽"), GE(slim_g["mlb27"], "MLB 27S 슬림 핏 비중(%)", "axes.fit.슬림.mlb27"), GE(crop_g["mlb27"], "MLB 27S 크롭 비중(%)", "axes.len.크롭(허리선).mlb27")],
         verdict={"UNISEX": "확인 필요", "여성 Slim": "다름", "Crop": "다름", "Halter": "확인 필요"}),
    dict(src="인스타", title="인스타 착장 게시물의 나시는 슬림 핏·크롭 기장이 대부분이었고, 캐미솔과 홀터 탑도 많았습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Sleeveless Top은 {f1(ig['design']['dist']['Sleeveless Top'])}%, camisole은 {f1(ig['design']['dist']['camisole'])}%, halter top은 {f1(ig['design']['dist']['halter top'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 슬림은 {f1(ig['fit']['dist']['슬림'])}%, 기장 라벨 게시물 {ig['len']['labeled_posts']}건에서 크롭(허리선)은 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare="인스타 착장은 슬림·크롭 나시가 대부분이라 MLB 27S WOMEN'S Slim 구성과 같은 쪽이지만, MLB 자사 판매에서 WOMEN'S Slim·Crop 모델 판매율은 두 해 모두 낮았습니다. 착장 게시물이 많다는 것과 MLB 모델이 팔린다는 것은 다른 결과입니다.",
         use="28S WOMEN'S 모델 수는 27S 발주대로 두되, 2027년 4월 27S WOMEN'S 판매율을 보고 리오더를 정합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("Sleeveless Top", "camisole", "halter top")] +
            [R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.슬림", "슬림 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.크롭(허리선)", "크롭 비중(%)")],
         verdict={"UNISEX": "자료 없음", "여성 Slim": "다름", "Crop": "다름", "Halter": "다름"}),
    dict(src="RED", title="RED(샤오홍슈) 착장 게시물은 캐미솔이 가장 많았고, 슬림 핏·크롭 기장이 대부분이었습니다",
         saw=f"RED 26S 시즌 게시물 {rd['posts']}건(작성자 {rd['authors']}명) 중 camisole은 {f1(rd['design']['dist']['camisole'])}%, Sleeveless Top은 {f1(rd['design']['dist']['Sleeveless Top'])}%, halter top은 {f1(rd['design']['dist']['halter top'])}%였습니다. "
             f"핏 라벨 게시물 {rd['fit']['labeled_posts']}건에서 슬림은 {f1(rd['fit']['dist']['슬림'])}%, 기장 라벨 게시물 {rd['len']['labeled_posts']}건에서 크롭(허리선)은 {f1(rd['len']['dist']['크롭(허리선)'])}%였고, 넥은 scoop_neck이 {f1(rd['neck']['dist']['scoop_neck'])}%로 가장 많았습니다.",
         compare="중국 SNS 착장도 슬림·크롭 나시가 대부분이라 MLB 27S 중국 WOMEN'S 발주와 같은 쪽입니다. 그러나 MLB 중국 WOMEN'S 모델 판매율은 26S·25S 모두 중국 평균보다 낮아, 중국 SNS와 자사 판매가 반대입니다.",
         use="28S 중국 WOMEN'S 물량은 RED 게시물 비중이 아니라 2027년 4월 27S 중국 판매율로 정합니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] + [R(f"market.red.season.design.dist.{k}", f"RED {k} 비중(%)") for k in ("camisole", "Sleeveless Top", "halter top")] +
            [R("market.red.season.fit.labeled_posts", "RED 핏 라벨 게시물 수"), R("market.red.season.fit.dist.슬림", "RED 슬림 비중(%)"), R("market.red.season.len.labeled_posts", "RED 기장 라벨 게시물 수"),
             R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 비중(%)"), R("market.red.season.neck.dist.scoop_neck", "RED scoop_neck 비중(%)")],
         verdict={"UNISEX": "자료 없음", "여성 Slim": "다름", "Crop": "다름", "Halter": "다름"}),
    dict(src="네이버", title="네이버 검색량은 '여성나시'·'레이스나시'가 전년보다 늘었고, '나시'·'남자나시'는 줄었습니다",
         saw=f"네이버 나시 관련 키워드 중 26S 판매 기간 검색량 상위 키워드를 키워드별로 봤습니다. '나시'는 {n0(NV['나시'][1]['cy'])}건으로 전년 같은 기간보다 {f1(-NV['나시'][1]['yoy'])}% 줄었고, '남자나시'는 {f1(-NV['남자나시'][1]['yoy'])}%, '나시티'는 {f1(-NV['나시티'][1]['yoy'])}% 줄었습니다. "
             f"반면 '여성나시'는 {n0(NV['여성나시'][1]['cy'])}건으로 {f1(NV['여성나시'][1]['yoy'])}%, '레이스나시'는 {n0(NV['레이스나시'][1]['cy'])}건으로 {f1(NV['레이스나시'][1]['yoy'])}% 늘었고, '홀터넥나시'는 {f1(-NV['홀터넥나시'][1]['yoy'])}% 줄었습니다.",
         compare="여성 나시 검색이 늘어난 결과는 MLB 27S가 WOMEN'S 모델을 늘린 방향과 같지만, MLB WOMEN'S 모델 판매율과는 반대입니다. 남성·기본 나시 검색이 줄어든 결과도 MLB UNISEX 기본 나시 판매율이 높았던 결과와 반대입니다. 홀터넥 검색이 줄어든 결과는 MLB Halter Neck 모델 판매율이 낮았던 결과와 같습니다.",
         use="네이버 검색은 키워드별 참고로만 쓰고 물량에 곱하지 않습니다. 레이스 검색 증가는 27S Pointelle 레이스 모델의 판매율을 볼 때 함께 확인합니다.",
         ev=[NVE("나시", "cy", "26S 검색량"), NVE("나시", "yoy", "전년 대비(%)") | {"abs": True}, NVE("남자나시", "yoy", "전년 대비(%)") | {"abs": True}, NVE("나시티", "yoy", "전년 대비(%)") | {"abs": True},
             NVE("여성나시", "cy", "26S 검색량"), NVE("여성나시", "yoy", "전년 대비(%)"), NVE("레이스나시", "cy", "26S 검색량"), NVE("레이스나시", "yoy", "전년 대비(%)"), NVE("홀터넥나시", "yoy", "전년 대비(%)") | {"abs": True}],
         verdict={"UNISEX": "다름", "여성 Slim": "다름", "Crop": "자료 없음", "Halter": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="UNISEX", claim="UNISEX 기본 나시는 두 해 모두 판매율이 높다", own="26S·25S 마감 모두 평균보다 높음(한국·중국 같음)", action=f"UNISEX 모델 {CNT['uni27']}개를 28S에 유지하고, 리오더를 늘릴 첫 대상으로 둠"),
    dict(key="여성 Slim", claim="WOMEN'S Slim·Stretch O 모델은 두 해 모두 판매율이 낮다", own="26S·25S 마감 모두 평균보다 낮음(Stretch O 확실)", action=f"WOMEN'S 모델 {CNT['wom27']}개는 27S 발주대로 두고 2027년 4월 중국 판매율로 점검"),
    dict(key="Crop", claim="Crop 기장 모델은 두 해 모두 판매율이 낮다", own="26S·25S 마감 모두 평균보다 낮음(WOMEN'S 모델과 겹침)", action=f"27S Crop {CNT['crop27']}개·Semi Crop {CNT['semi27']}개는 27S 판매율로 비교"),
    dict(key="Halter", claim="Halter Neck 모델은 판매율이 낮다", own="26S만(모델 2개, 신호)", action=f"27S Halter Neck 모델 {CNT['hal27']}개는 27S 한국 판매율 점검 대상"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개이고, 확대 후보·제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"유지(판단 보류) {CNT['hold']}개는 모두 WOMEN'S 모델이고, 두 해 모두 판매율이 낮았던 라벨값(Stretch O·Mid 무게)에만 해당하지만 낮은 조합에 걸리지 않아 제외 후보가 되지 않았습니다. "
                     f"근거 없음 {CNT['nob']}개는 모두 UNISEX 기본 나시인데, 라벨값이 모두 평균과 차이가 없거나 26S에 없는 값이라 라벨 판정이 되지 않았습니다. 성별로 보면 두 해 모두 판매율이 높았던 쪽입니다.",
                ev=CE("n27", "hold", "nob", "hold_wom", "nob_uni"))
p4_qty = dict(text=f"27S 발주 모델 {CNT['n27']}개의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 제외 후보가 없어 다른 모델로 옮길 물량이 없기 때문입니다. "
                   f"UNISEX 모델의 추가 물량과 중국 WOMEN'S 모델의 물량 조정은 2027년 4월 27S 판매율을 본 뒤 정하고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + CE("n27"))

# ── 28S 추천 상품 — TO는 확대 후보가 없어 늘릴 묶음이 없음 ─────────────
rec_groups = []
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 확대 후보와 제외 후보가 없어 물량을 늘리거나 뺄 모델이 없으므로, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. "
                      f"다만 성별로 보면 UNISEX 모델 {CNT['uni27']}개는 두 해 모두 판매율이 높았던 쪽이고, WOMEN'S 모델 {CNT['wom27']}개는 두 해 모두 낮았던 쪽입니다. 그래서 2027년 4월 27S 판매율을 보고 리오더를 UNISEX 모델부터 늘릴지 정합니다.",
                 ev=CE("judged", "uni27", "wom27") + qty_ev[1::2])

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


FPR = lambda r, fam, field, label: R(f"color.fam_plan.{r}.{FP(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")
MKC = CO["market"]
color_blocks = [
    dict(tag="한국 black · 두 해 높음", text=f"한국 black 컬러 단위(스타일 × 컬러) {FV('KOR','black','n')}개의 판매율은 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 컬러 단위 평균(26S {f1(CO['region']['KOR']['avg'])}%, 25S {f1(CO['region']['KOR']['ly_avg'])}%)보다 높았습니다. "
                                      f"한국 26S 판매 비중도 black이 {f1(MX('KOR','black')[1]['sale_pct'])}%로 white {f1(MX('KOR','white')[1]['sale_pct'])}%보다 컸지만, 27S 한국 발주 비중은 black {f1(MX('KOR','black')[1]['ord_pct'])}%, white {f1(MX('KOR','white')[1]['ord_pct'])}%로 white가 더 큽니다. "
                                      f"그래서 28S 한국 black 물량을 {n0(FP('KOR','black')[1]['q27'])}pcs에서 {n0(FP('KOR','black')[1]['q28'])}pcs로 늘리고, white 물량을 {n0(FP('KOR','white')[1]['q27'])}pcs에서 {n0(FP('KOR','white')[1]['q28'])}pcs로 줄입니다.",
         ev=[FR("KOR", "black", "n", "26S 컬러 단위 수"), FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), R("color.region.KOR.ly_avg", "한국 컬러 단위 25S 평균 판매율"),
             MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "white", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"),
             FPR("KOR", "black", "q27", "27S 발주(pcs)"), FPR("KOR", "black", "q28", "28S 제안(pcs)"), FPR("KOR", "white", "q27", "27S 발주(pcs)"), FPR("KOR", "white", "q28", "28S 제안(pcs)")]),
    dict(tag="중국 navy·blue", text=f"중국 27S 발주에서 navy 비중은 {f1(MX('CHN','navy')[1]['ord_pct'])}%, blue 비중은 {f1(MX('CHN','blue')[1]['ord_pct'])}%인데, 26S 중국 판매에는 두 계열 컬러 단위가 없었습니다. "
                                   f"반대로 grey는 26S 중국 판매 비중이 {f1(MX('CHN','grey')[1]['sale_pct'])}%, 판매율이 {f1(FV('CHN','grey','st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)였지만 27S 중국 발주 비중은 {f1(MX('CHN','grey')[1]['ord_pct'])}%입니다. "
                                   "navy·blue는 26S 판매로 확인되지 않은 컬러이므로 2027년 4월 27S 중국 판매율로 다시 판단합니다.",
         ev=[MR("CHN", "navy", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "grey", "sale_pct", "26S 판매 비중(%)"), FR("CHN", "grey", "st", "26S 판매율"),
             R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), MR("CHN", "grey", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="시장 컬러", text=f"무신사 민소매 랭킹 상품의 컬러 비중은 white {MKC['musinsa']['dist']['white']}%, black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%였고, "
                               f"경쟁사 상품 전체에서는 black {MKC['competitors']['all']['dist']['black']}%, white {MKC['competitors']['all']['dist']['white']}%, grey {MKC['competitors']['all']['dist']['grey']}%였습니다. 시장도 white·black·grey가 대부분이라 MLB 구성과 크게 다르지 않습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("white", "black", "grey")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "white", "grey")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열은 한국 black 하나라서, 28S 한국 컬러 물량만 black 쪽으로 조정하고 중국 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"한국 black 컬러 판매율이 26S {f1(FV('KOR','black','st'))}%, 25S 상품 누적 {f1(FV('KOR','black','ly_st'))}%로 두 해 모두 한국 평균보다 높았기 때문에, 28S 한국 black 물량을 {n0(FP('KOR','black')[1]['q27'])}pcs에서 {n0(FP('KOR','black')[1]['q28'])}pcs로 늘립니다. "
                      f"중국은 확인된 컬러 계열이 없어 27S 컬러 발주 비중대로 두고, 26S 판매가 없던 navy({f1(MX('CHN','navy')[1]['ord_pct'])}%)·blue({f1(MX('CHN','blue')[1]['ord_pct'])}%)는 27S 판매율로 다시 판단합니다.",
                 ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "black", "ly_st", "25S 상품 누적 판매율"), FPR("KOR", "black", "q27", "27S 발주(pcs)"), FPR("KOR", "black", "q28", "28S 제안(pcs)"),
                     MR("CHN", "navy", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"PRDT_WEIGHT": "원단 무게", "STRECH": "신축", "DENIER_YARN": "원사 굵기", "GRAPHIC_DETAIL": "그래픽 세부", "FB_WEIGHT": "원단 중량", "FINISHING": "후가공"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else (f"Stretch {t}" if col == "STRECH" else (f"{t}g" if col == "FB_WEIGHT" else t))))
    regs, ev = [], []
    if col == "DENIER_YARN":   # 원사 굵기 라벨값은 숫자(26·30·40) — 숫자 검사용 근거
        ev += [E(int(v), f"원사 굵기 라벨값 {v}", f"calc.own.singles.DENIER_YARN.{v}.name") for v in vals if str(v).isdigit()]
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
    if col == "DENIER_YARN":
        regs.append("27S 발주 모델은 원사 굵기를 '30S'·'20S'처럼 26S와 다른 표기로 적어, 26S 원사 굵기 값과 같은 라벨의 27S 모델이 없습니다.")
    if col == "FINISHING":
        regs.append("27S 발주 모델은 후가공을 'Pd+softner'처럼 26S와 다른 값으로 적어, 26S 후가공 결과로는 27S 모델을 고를 수 없습니다.")
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"UNISEX 기본 나시의 판매율이 한국 26S {f1(uni26['KOR'])}%·25S 마감 {f1(uni25['KOR'])}%, 중국 {f1(uni26['CHN'])}%·{f1(uni25['CHN'])}%로 두 지역·두 해 모두 평균보다 높았고 WOMEN'S 모델은 모두 낮았기 때문에, "
              f"28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하되 리오더는 UNISEX 모델 {CNT['uni27']}개부터 늘립니다. 제외 후보가 없어 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
         ev=[AE("uni26", "KOR", "한국 판매율"), AE("uni25", "KOR", "한국 마감 판매율"), AE("uni26", "CHN", "중국 판매율"), AE("uni25", "CHN", "중국 마감 판매율")] + CE("judged", "uni27") + qty_ev),
    dict(text=f"Stretch O 모델의 판매율이 26S {f1(SV('STRECH','O','ALL','st'))}%, 25S 마감 {f1(SV('STRECH','O','ALL','ly_st'))}%로 두 해 모두 TO 평균보다 낮았기 때문에, 27S Stretch O 모델 {CNT['so27']}개는 28S 품평에서 신축 정도·원단 비침·넥 파임을 다시 확인합니다. "
              "26S Stretch O 모델은 모두 WOMEN'S Slim이라, 신축 사양만 바꿔서 판매율이 오른다고 단정하지 않습니다.",
         ev=[SR("STRECH", "O", "ALL", "st", "26S 판매율"), SR("STRECH", "O", "ALL", "ly_st", "25S 마감 판매율")] + CE("so27")),
    top_color,
    dict(text=f"중국 27S WOMEN'S 발주 {n0(q(wom_m, 'CHN'))}pcs가 26S 중국 WOMEN'S 입고 {n0(wom26['CHNs'])}pcs의 {f1(chn_w_x)}배인데 중국 WOMEN'S 판매율은 26S {f1(wom26['CHN'])}%, 25S 마감 {f1(wom25['CHN'])}%로 중국 평균보다 낮았기 때문에, "
              f"2027년 4월 27S 중국 WOMEN'S 판매율이 중국 TO 평균보다 낮으면 28S 중국 WOMEN'S 물량을 줄일지 정합니다. 한국은 UNISEX와 WOMEN'S 발주가 {n0(q(uni_m, 'KOR'))}pcs와 {n0(q(wom_m, 'KOR'))}pcs로 26S 입고 구성과 큰 차이가 없습니다.",
         ev=chnw_ev + [AE("wom26", "CHN", "중국 판매율"), AE("wom25", "CHN", "중국 마감 판매율"), QE(uni_m, "KOR", "27S UNISEX 한국 발주(pcs)"), QE(wom_m, "KOR", "27S WOMEN'S 한국 발주(pcs)")]),
]

p5 = [
    dict(text=f"중국 27S WOMEN'S 모델 {CNT['wom_cn']}개의 발주는 {n0(q(wom_m, 'CHN'))}pcs로, 26S 중국 WOMEN'S 입고 {n0(wom26['CHNs'])}pcs의 {f1(chn_w_x)}배입니다. 중국 발주에서 WOMEN'S가 차지하는 비중도 26S 입고 기준 {f1(wom_share26)}%에서 27S 발주 기준 {f1(wom_share27)}%로 커졌습니다. "
              f"그런데 중국 WOMEN'S 판매율은 26S {f1(wom26['CHN'])}%, 25S 마감 {f1(wom25['CHN'])}%로 중국 평균보다 낮았습니다. 2027년 4월 27S 중국 WOMEN'S 판매율이 중국 TO 평균보다 낮으면, 28S 중국 WOMEN'S 물량을 줄이고 UNISEX 기본 나시 물량으로 옮길지 정합니다.",
         ev=chnw_ev + CE("wom_cn") + [E(round(wom_share26, 1), "26S 중국 입고 중 WOMEN'S 비중(%)", "계산: wom26.CHNs ÷ tot26.CHNs"), E(round(wom_share27, 1), "27S 중국 발주 중 WOMEN'S 비중(%)", "계산: calc.models27"),
                      AE("wom26", "CHN", "중국 판매율"), AE("wom25", "CHN", "중국 마감 판매율")]),
    dict(text=f"UNISEX 기본 나시 {CNT['uni27']}개는 라벨 판정으로는 근거 없음이지만, 성별로 보면 두 해 모두 판매율이 높았던 쪽입니다. 27S 중국 UNISEX 발주 {n0(q(uni_m, 'CHN'))}pcs는 26S 중국 UNISEX 입고 {n0(uni26['CHNs'])}pcs보다 {f1(-chn_u_chg)}% 적고, "
              f"Sportive × Over의 27S 발주는 필요 물량의 {OVD('Sportive', 'Over')}배입니다. 2027년 4월 27S UNISEX 판매율이 TO 평균보다 높으면 28S 리오더를 이 {CNT['uni27']}개부터 늘릴지 정합니다.",
         ev=CE("uni27") + [QE(uni_m, "CHN", "27S UNISEX 중국 발주(pcs)"), AE("uni26", "CHNs", "중국 입고(pcs)"), E(round(-chn_u_chg, 1), "27S UNISEX 중국 발주가 26S 입고보다 적은 비율(%)", "계산: 위 두 값"),
                           CELL("Sportive", "Over", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
    dict(text=f"27S Halter Neck 모델 여성 스트릿 레터링 홀터넥 나시 티셔츠(3FTOS0273)는 한국에만 {n0(q(hal27, 'KOR'))}pcs 발주됐습니다. 26S Halter Neck 모델 {hal26['n']}개의 한국 판매율은 {f1(hal26['KOR'])}%로 한국 평균보다 낮았고, 네이버 '홀터넥나시' 검색도 전년보다 {f1(-NV['홀터넥나시'][1]['yoy'])}% 줄었습니다. "
              "2027년 4월 이 모델의 한국 판매율이 한국 TO 평균보다 낮으면 28S 구성에서 제외할지 정합니다.",
         ev=[QE(hal27, "KOR", "27S Halter Neck 한국 발주(pcs)"), AE("hal26", "n", "모델 수"), AE("hal26", "KOR", "한국 판매율"), NVE("홀터넥나시", "yoy", "전년 대비(%)") | {"abs": True}]),
    dict(text=f"27S는 26S에 없던 사양이 많아 26S 판매로 판단하지 못한 모델이 있습니다. Semi Crop 기장 모델 {CNT['semi27']}개, Henley Neck 모델 {CNT['hen27']}개, U Neck 모델 {CNT['uneck27']}개, Pointelle 레이스 모델 여성 웰니스 포인텔 레이스 나시 티셔츠(3FTOA0973)는 2027년 4월 27S 판매율로 처음 확인합니다.",
         ev=CE("semi27", "hen27", "uneck27")),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "성별 · 기장 · 조직 · 넥 타입: 라벨 판정 컬럼이 아니라서 팩 스타일 표의 26S·25S 입고와 판매를 지역별로 더해 판매율을 냈습니다. 기타 지역이 빠지므로 한국·중국 판매율로만 비교합니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다. 낮은 라벨값에만 해당하면 유지(판단 보류)입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 옮길 물량이 없으면 27S 발주대로 둡니다.",
         "필요 물량: 라이프스타일 × 핏 칸의 26S 판매량을 25S 마감 판매율로 나눈 값입니다. 27S 발주 ÷ 필요 물량이 1보다 작으면 27S 발주가 26S 판매 수준보다 적다는 뜻입니다."]
gaps = [f"26S TO 모델은 {O['n26']}개, 25S 모델은 {O['n25']}개뿐이라 두 해 확인된 조합이 없고, 대부분의 판단이 모델 2~4개 묶음의 신호입니다.",
        "성별·Stretch·Crop 결과는 같은 WOMEN'S Slim 모델 묶음을 가리켜, 어느 사양이 판매율을 낮췄는지 나눌 수 없습니다.",
        "27S 발주 모델은 원사 굵기와 후가공을 26S와 다른 표기로 적어, 두 컬럼의 26S 결과를 27S 모델에 연결하지 못했습니다.",
        "Semi Crop 기장·Henley Neck·U Neck·Pointelle 조직은 26S에 없거나 1개뿐인 값이라, 해당 27S 모델은 26S 판매로 판단하지 못했습니다.",
        "티몰 TO 상위 상품은 운동 내의·요가 탱크가 대부분이라 MLB 일상용 나시와 직접 비교하기 어렵습니다.",
        "중국 매장 조사(VOC) 자료에 TO 응답이 없어 중국 고객 의견을 비교하지 못했습니다. 한국 고객 의견은 무신사 경쟁 상품 후기로 대신했습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"UNISEX 기본 나시의 판매율이 한국·중국 모두 26S·25S 마감 두 해 연속 평균보다 높았고 WOMEN'S 모델은 두 해 모두 낮았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 UNISEX 모델 {CNT['uni27']}개부터 늘립니다.",
    f"· 판정 — 27S 모델은 유지(판단 보류) {CNT['hold']}개·근거 없음 {CNT['nob']}개로, 두 해 확인된 조합이 없어 늘리거나 뺄 모델이 없습니다.",
    f"· 물량 — 제외 후보가 {CNT['cut']}개라 옮길 물량이 없어, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 구성 — 27S는 WOMEN'S 모델 {CNT['wom27']}개·UNISEX 모델 {CNT['uni27']}개이고, 중국 WOMEN'S 발주는 26S 중국 WOMEN'S 입고의 {f1(chn_w_x)}배라 2027년 4월 중국 판매율로 점검합니다.",
    "· 시장 — 인스타·RED·경쟁사는 슬림 핏·크롭 나시가 대부분이지만, MLB WOMEN'S Slim·Crop 모델 판매율은 두 해 모두 낮아 시장 자료와 자사 판매가 반대입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "uni27", "wom27", "hold", "nob", "cut") + [E(round(chn_w_x, 1), "27S WOMEN'S 중국 발주 ÷ 26S WOMEN'S 중국 입고(배)", "계산"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")])

out = dict(stem=STEM, title="TO 28S — 성별·라벨로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question="28S 중국 WOMEN'S Slim 나시 물량을 27S 발주대로 둘까?", options=["2027년 4월 27S 중국 판매율을 보고 정합니다", "27S 발주대로 둡니다"], recommend="2027년 4월 27S 중국 판매율을 보고 정합니다", why=p5[0]["text"]),
               dict(question="28S 리오더를 UNISEX 기본 나시부터 늘릴까?", options=["2027년 4월 27S 판매율이 TO 평균보다 높으면 늘립니다", "늘리지 않습니다"], recommend="2027년 4월 27S 판매율이 TO 평균보다 높으면 늘립니다", why=p5[1]["text"]),
           ],
           cut_note=dict(text=f"TO에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
