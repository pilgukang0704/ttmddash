"""12/21 FW 이너 원고(HD·MT·SWT·TS) 공통 도구 — ne_write_DJ.py 앞부분(자료 읽기·근거 만들기)을 품목 공통으로 뺀 것.
이 파일은 ne_write_HD_FW.py · ne_write_MT_FW.py · ne_write_SWT_FW.py · ne_write_TS_FW.py 만 쓴다(28S 원고·다른 품목은 쓰지 않음).
쓰는 법: 원고 스크립트가 os.environ["NE_STEM"] = "<IT>" 를 정한 뒤 `from ne_write_fw_kit import *`.
숫자는 review/new/<IT>_calc.json · 팩(new/r79/override/packs/<IT>.json) · research/ne/gap_<IT>.json 에서만 읽는다.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
STEM = ITEM = os.environ["NE_STEM"]
SN = ne_season.get(STEM)
assert SN.fw, STEM
S26, S25, S27, PLAN, BORD = SN.sales, SN.ly, SN.base, SN.plan, SN.base_ord   # 26F · 25F · 27F · 27FW · 27F 선발주
WK = f"{int(SN.sales_week[5:7])}/{int(SN.sales_week[8:10])}"
S26A = f"{S26}({WK} 기준)"
SW = f"{S25} 같은 주"
CHK = SN.chk1
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "new/r79/override/packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
CY = {s["part_cd"]: s for s in CYL}
MM = {m["code"]: m for m in M}
RN_ = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}
SUMM = PK["internal"]["summary"]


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


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm27 = lambda code: f"{MM[code]['name']}({code})"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
disp = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())


def SM(r, *ks):
    o = SUMM[r]
    for k in ks:
        o = o[k]
    return o


SE = lambda r, path, label: E(SM(r, *path.split(".")), f"{RN_[r if r != 'TTL' else 'ALL']} · {label}", f"pack.internal.summary.{r}.{path}")
REG = {"ALL": "TTL", "KOR": "KOR", "CHN": "CHN"}
st_now = {r: SM(REG[r], "cy", "st") for r in REG}
st_sw = {r: SM(REG[r], "ly_same_week", "st") for r in REG}
st_cl = {r: SM(REG[r], "ly_close", "st") for r in REG}
yoy = {r: SM(REG[r], "sale_yoy_same_week_pct") for r in REG}
ordq = {r: SM(REG[r], "cy", "ord") for r in ("KOR", "CHN")}
now_ev = [SE(REG[r], "cy.st", f"{S26A} 판매율(%)") for r in REG]
sw_ev = [SE(REG[r], "ly_same_week.st", f"{SW} 판매율(%)") for r in REG]
cl_ev = [SE(REG[r], "ly_close.st", f"{S25} 마감 판매율(%)") for r in REG]
yoy_ev = [dict(SE(REG[r], "sale_yoy_same_week_pct", f"{SW} 대비 판매량 증감(%)"), abs=True) for r in REG]
hl = lambda a, b: "낮습니다" if a < b else ("높습니다" if a > b else "같습니다")
hl_ = lambda a, b: "낮" if a < b else ("높" if a > b else "같")          # 연결형: "낮고"·"높고"
updown = lambda x: "줄었" if x < 0 else "늘었"
gap_pp = lambda a, b: f1(abs(a - b))
PP = lambda r: E(round(abs(st_now[r] - st_sw[r]), 1), f"{RN_[r]} {S26} 지금과 {SW} 판매율 차이(%p)", f"계산: summary.{REG[r]}.cy.st - ly_same_week.st")

# ── 팩 축(라벨값별 26F 지금 · 25F 같은 주 · 25F 마감 · 27F RAW 모델 수, 지역별) ──
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXR(key, val):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)


def AXV(key, val, field):
    return AXR(key, val)[field]


def has_ax(key, val):
    return key in AXI and any(r["value"] == val for r in PK["internal"]["axes"][AXI[key]]["rows"])


AXL = {"cy_st": f"{S26A} 판매율", "ly_sw_st": f"{SW} 판매율", "ly_cl_st": f"{S25} 마감 판매율", "cy_n": f"{S26} 모델 수", "ny_n": f"{S27} RAW 모델 수", "ly_n": f"{S25} 모델 수",
       "kor_st": f"한국 {S26} 판매율", "chn_st": f"중국 {S26} 판매율", "kor_ly_sw_st": f"한국 {SW} 판매율", "chn_ly_sw_st": f"중국 {SW} 판매율", "kor_n": f"한국 {S26} 모델 수", "chn_n": f"중국 {S26} 모델 수",
       "cy_sale_pct": f"{S26} 판매 수량 비중(%)"}


def AX(key, val, field, label=None):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label or AXL[field]}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


AXE = lambda key, val, *fs: [AX(key, val, f) for f in fs]

# ── 27F RAW 판정 ────────────────────────────────────────────────
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
cnt = Counter(m["verdict"] for m in M)
ms_ = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m, chg_m = ms_("확대 후보"), ms_("유지(판단 보류)"), ms_("근거 없음"), ms_("제외 후보"), ms_("사양 변경")
pre_m = [m for m in M if m["pre"]]
up_pre = [m for m in up_m if m["pre"]]
hold_pre = [m for m in hold_m if m["pre"]]
tba_m = [m for m in M if m["lifestyle"] in (None, "TBA")]
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
pre_pct = {r: (mv[r]["total27"] / ordq[r] * 100) if ordq[r] else 0 for r in ("KOR", "CHN")}
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": len(up_m), "hold": len(hold_m), "nob": len(nob_m),
       "change": len(PL["change"]), "chg": len(chg_m), "none": cnt.get(f"{S27} 발주 없음", 0), "pre": len(pre_m), "nopre": len(M) - len(pre_m), "up_pre": len(up_pre), "hold_pre": len(hold_pre),
       "tba": len(tba_m)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": f"{S27} RAW 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "chg": "사양 변경 판정 모델 수", "none": f"{S27} 발주 없는 모델 수", "pre": f"{BORD}가 있는 모델 수", "nopre": f"{BORD}가 없는 RAW 모델 수",
      "up_pre": f"확대 후보 중 {BORD}가 있는 모델 수", "hold_pre": f"유지(판단 보류) 중 {BORD}가 있는 모델 수", "tba": "라이프스타일 라벨이 TBA인 RAW 모델 수",
      "judged": f"판정한 {S27} RAW 모델 수", "rec": f"{PLAN} 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
qty_ev = [R("plan.moves.KOR.total27", f"한국 {BORD}(pcs)"), R("plan.moves.CHN.total27", f"중국 {BORD}(pcs)")]
qty28_ev = [R("plan.moves.KOR.total28", f"한국 {PLAN} 물량(pcs)"), R("plan.moves.CHN.total28", f"중국 {PLAN} 물량(pcs)")]
ord_ev = [SE(r, "cy.ord", f"{S26} 발주(pcs)") for r in ("KOR", "CHN")]
pre_ev = [E(round(pre_pct[r], 1), f"{RN_[r]} {BORD} ÷ {S26} 발주(%)", f"계산: plan.moves.{r}.total27 ÷ summary.{r}.cy.ord") for r in ("KOR", "CHN")]
QE = lambda ms, r, label: E(q(ms, r), label, f"calc.models27 ({BORD} 합계)")

# ── 셀(라이프스타일 × 핏) ─────────────────────────────────────────
CELLS = O["cells"]
CEL = lambda k, field, label, r="ALL": E(CELLS[k]["st"][r] if field == "st" else CELLS[k][field], f"{k} · {RN_[r] + ' ' if field == 'st' else ''}{label}",
                                           f"calc.own.cells.{k}.{'st.' + r if field == 'st' else field}")

# ── 시장 ──────────────────────────────────────────────────────────
tm = MK.get("tmall") or {}
TK = tm.get("kw") or {}
tk = lambda k: next(v for kk, v in TK.items() if kk.startswith(k))
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
TE = lambda k, f, lb: E(tk(k)[f], f"티몰 {tkn(k)} · {lb}", f"calc.market.tmall.kw.{tkn(k)}.{f}")
mu = MK["musinsa"]
D_ = mu["design"]
ig = MK["insta"]
rd = (MK.get("red") or {}).get("season") or {}
vc = MK["voc_cn"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
negev = lambda lb, i: neg[lb]["ev"][i][1]
posev = lambda lb, i: pos[lb]["ev"][i][1]
NE = lambda lb, i, label: E(negev(lb, i), label, f"calc.market.voc_cn.overview.neg.{lb}.ev.{i}")
PE = lambda lb, i, label: E(posev(lb, i), label, f"calc.market.voc_cn.overview.pos.{lb}.ev.{i}")
GA = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
GM = lambda ax, val, src: GA[ax][val]["mkt"].get(src)
GE = lambda ax, val, src, label: E(GM(ax, val, src), label, f"gap.axes.{ax}.{val}.mkt.{src}")
G28 = lambda ax, val, label: E(GA[ax][val]["mlb28"], label, f"gap.axes.{ax}.{val}.mlb28")
mus_kw = mu["kw"]
mk_ = lambda k: next(v for kk, v in mus_kw.items() if kk.startswith(k))
mkn = lambda k: next(kk for kk in mus_kw if kk.startswith(k))
MKE = lambda k, label: E(mk_(k), f"무신사 {label}", f"calc.market.musinsa.kw.{mkn(k)}")
bk = lambda k: next(v for kk, v in br["kw"].items() if kk.startswith(k))
bkn = lambda k: next(kk for kk in br["kw"] if kk.startswith(k))
BKE = lambda k, label: E(bk(k)["pct"], f"경쟁사 {label} 비중(%)", f"calc.market.brands.kw.{bkn(k)}.pct")
mwin = SN.windows.get("musinsa") or ["", ""]
iwin = SN.windows.get("instagram") or ["", ""]
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"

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
sure = lambda r, d: [f for f, x in CO["region"][r]["fam"].items() if x.get("verdict") == "확실" and x.get("dir") == d]

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
def _aget(i, path):
    o = ADDS[i]
    for p in path.split("."):
        o = o[int(p)] if isinstance(o, list) else o[p]
    return o


AEV = lambda i, path, label: E(_aget(i, path), label, f"gap.adds.{i}.{path}")
trial_k = lambda a: (a["trial"].get("KOR") or {}).get("total", 0)
trial_c = lambda a: (a["trial"].get("CHN") or {}).get("total", 0)
add_n = sum(a["n"] for a in ADDS)
trial_k_all, trial_c_all = sum(trial_k(a) for a in ADDS), sum(trial_c(a) for a in ADDS)
trial_ev = [E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합"), E(trial_k_all, "시장 추가 한국 시험 물량 상한 합계(pcs)", "계산: gap adds trial.KOR.total 합"),
            E(trial_c_all, "시장 추가 중국 시험 물량 상한 합계(pcs)", "계산: gap adds trial.CHN.total 합")]


def weekly_d():
    """옛 FW 페이지의 주간 D 신호: review/weekly/<주>/<IT>_weekly.json 의 D 줄 "RAW a → b개 (추가 n · 삭제 m)" — D가 있는 가장 최근 주."""
    for p in sorted((ROOT / "review" / "weekly").glob(f"*/{ITEM}_weekly.json"), reverse=True):
        for s in json.loads(p.read_text(encoding="utf-8")).get("D") or []:
            m = re.search(r"RAW (\d+) → (\d+)개 \(추가 (\d+) · 삭제 (\d+)\)", s)
            if m:
                a_, b_, ad_, de_ = map(int, m.groups())
                return dict(a=a_, b=b_, add=ad_, **{"del": de_}, dir=p.parent.name, wk=f"{int(p.parent.name[5:7])}/{int(p.parent.name[8:10])}")
    return None


def wd_ev(WD):
    return [E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/{ITEM}_weekly.json D") for k in ("a", "b", "add", "del")] if WD else []


# 라벨값 이름에 든 숫자(Ra-Lv3·2/68NM·8~9만)를 근거 숫자로 붙인다
LBL_RX = [r"Ra-Lv(\d)", r"(\d+)/\d+NM", r"\d+/(\d+)NM", r"(\d+)~\d+만", r"\d+~(\d+)만", r"Lv(\d)", r"(\d+)[Dd]\b", r"C(\d{2,3})\b"]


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


def finish(out, blocks, p2):
    """라벨 숫자 붙이기 → 숫자 검사(ne_build.check) → analysis/new/<IT>.json 저장."""
    from ne_build import check as _nb_check
    errs = []
    for k, b in (out.get("insight_so") or {}).items():
        add_lbl(b)
        _nb_check(b, f"insight_so.{k}", errs)
    for i, b in enumerate(blocks):
        add_lbl(b)
        _nb_check(b, f"block{i}", errs)
    for i, x in enumerate(p2):
        add_lbl(x, ("saw",))
        _nb_check(dict(text=x["saw"], ev=x["ev"]), f"p2.{i}", errs)
    if errs:
        raise SystemExit("숫자 근거 없음:\n" + "\n".join(map(str, errs)))
    od = ROOT / "analysis/new"
    od.mkdir(parents=True, exist_ok=True)
    (od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", STEM, CNT)


def nopre_fix(itn):
    """27F 선발주가 한 모델도 없는 FW 품목의 화면 공통 문장(0pcs·'MLB는 …'·옛 FW 금지 표현) 교정표 — fw_fix 뒤쪽에 붙인다."""
    return [
        ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
        [f"{PLAN} {itn} 물량은 {BORD} 0pcs에서 0pcs로 0% 줄어듭니다. 한국 물량은 0% 줄고, 중국 물량은 0% 줄어듭니다.", f"{BORD}가 없어 {PLAN} {itn} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        [f"{PLAN} 한국 물량은 {S27} 한국 선발주 0pcs에서 0pcs로, 중국 물량은 {S27} 중국 선발주 0pcs에서 0pcs로 정합니다.", f"{BORD}가 없어 {PLAN} 한국·중국 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
        [" 한국 0pcs·중국 0pcs", " 물량은 본발주 때 결정"],
        [f"물량 {BORD} 0 → {PLAN} 제안 0pcs", f"물량 {BORD} 없음 · 본발주 때 결정"],
        [f"물량 {BORD} 0 → {PLAN} 제안 본발주 때 결정", f"물량 {BORD} 없음 · 본발주 때 결정"],
        [f"물량 {BORD} 0 → {PLAN} 제안 ", f"물량 {BORD} 없음 · {PLAN} "],
        ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", "두 해 판매 근거로 본발주 우선 후보가 되는 모델은 없습니다."],
        [f"물량 {BORD} 0pcs → 본발주 때 결정 (0.0% · 한국 0.0% · 중국 0.0%)", f"물량은 {BORD}가 없어 본발주 때 결정"],
        ["구성합니다. 물량은 0pcs입니다.", "구성합니다. 물량은 본발주 때 정합니다."],
        [f"모델 수는 {BORD} 대비", f"모델 수는 {S27} RAW 대비"],
        [f"모델 수를 {BORD} ", f"모델 수를 {S27} RAW "],
        [f"MLB는 그 사양의 모델을 {PLAN}에 유지합니다", f"그 사양의 모델을 {PLAN}에 유지합니다"],
        [f"MLB는 그 구성의 모델을 {PLAN}에 더합니다", f"그 구성의 모델을 {PLAN}에 더합니다"],
        ["MLB는 이 모델들의 사양을 바꿉니다", "이 모델들의 사양을 바꿉니다"],
        [f"MLB는 유지하는 {S27} 모델 중", f"유지하는 {S27} 모델 중"],
        [" 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", ""],
        ["한국에서만 강한 것은", "한국에서만 판매율이 한국 평균보다 높은 것은"],
        ["중국에서만 강한 것은", "중국에서만 판매율이 중국 평균보다 높은 것은"],
        ["두 지역 모두 약한 것은", "두 지역 모두 판매율이 지역 평균보다 낮은 것은"],
    ] + [[f"RAW {n}개에서 {n}개로 유지합니다", f"RAW와 같은 {n}개로 유지합니다"] for n in range(150, 0, -1)]
