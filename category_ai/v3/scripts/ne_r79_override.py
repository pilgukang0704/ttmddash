"""R79: 새 판(1단계) + 시장 추가(2단계) + DNA 점검(3단계)을 R78 원고 틀에 맞춘 사본으로 만든다.

출력(로컬 검토용, 공식 analysis/ 는 건드리지 않음)
  new/r79/override/analysis/{STEM}.json   — R78 원고 사본(구성·결론·라이프스타일·칸·변화표·결정·DNA 칸 교체)
  new/r79/override/layout/{STEM}.json     — R78 공통 틀 글 사본
  new/r79/override/alloc/{STEM}.json      — 화면 물량(새 판 물량 + 시험 물량). build_site 가 계산 대신 이 값을 쓴다
build: CAT_OVERRIDE_DIR=new/r79/override python scripts/build_site.py TS_28S --ui47 --out new/r79
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json, sys, copy, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM = sys.argv[1] if len(sys.argv) > 1 else "TS_28S"
OUT = ROOT / "new" / "r79" / "override"
# 12/25 R112 안전장치: R110·R111에서 원고(new/r79/override/analysis)를 손으로 고친 품목은 이 스크립트가 다시 쓰면 옛 문장으로 돌아간다.
# 수정 목록(analysis/new/fix110·fix111)이 있는 품목은 NE_ALLOW_OVERRIDE_REWRITE=1 일 때만 다시 쓰고, 그때도 지금 원고·layout을 backup_before_rewrite 에 남긴다.
# 다시 쓴 뒤에는 ne_r110_textfix.py·ne_r111_ops.py 를 다시 적용해야 한다(agent/R111_REMAINING.md).
import os as _os0, shutil as _sh0, datetime as _dt0
if any((ROOT / "analysis" / "new" / d / f"{STEM}.json").exists() for d in ("fix110", "fix111")) and (OUT / "analysis" / f"{STEM}.json").exists():
    if not _os0.environ.get("NE_ALLOW_OVERRIDE_REWRITE"):
        print(f"중지: {STEM} 원고는 R110·R111에서 손으로 고쳤습니다. 다시 쓰면 그 문장이 옛 값으로 돌아갑니다. 꼭 다시 쓸 때만 NE_ALLOW_OVERRIDE_REWRITE=1, 그 뒤 ne_r110_textfix.py·ne_r111_ops.py 를 다시 적용하세요.")
        sys.exit(5)
    _bk = OUT / "backup_before_rewrite" / _dt0.datetime.now().strftime("%Y%m%d_%H%M%S")
    for _d in ("analysis", "layout"):
        if (OUT / _d / f"{STEM}.json").exists():
            (_bk / _d).mkdir(parents=True, exist_ok=True)
            _sh0.copy2(OUT / _d / f"{STEM}.json", _bk / _d / f"{STEM}.json")
J = lambda p: json.load(open(p, encoding="utf-8"))
A = J(ROOT / "analysis" / f"{STEM}.json")
L = A["layout"] if STEM == "TR" and not (ROOT / "analysis" / "layout" / "TR.json").exists() and isinstance(A.get("layout"), dict) else J(ROOT / "analysis" / "layout" / f"{STEM}.json")   # 12/21 TR FW: 공통 틀 글이 analysis/layout 파일이 아니라 analysis/TR.json 안 layout 키에 있어 그것을 쓴다(다른 품목 그대로)
C = J(ROOT / "review" / "new" / f"{STEM}_calc.json")
G = J(ROOT / "research" / "ne" / f"gap_{STEM}.json")
N = J(ROOT / "analysis" / "new" / f"{STEM}.json")
P = J((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{STEM}.json")
COL = C["color"]

n0 = lambda v: f"{int(round(v or 0)):,}"
NY = {s["part_cd"]: s for s in P["internal"]["styles"]["ny_all"]}
ROWS = C["plan"]["rows"]
M27 = {m["code"]: m for m in C["models27"]}
ITEM = STEM.split("_")[0]
IS_TS = _SN.it28 == "TS"
_ly = lambda x: f"{_SN.ly} 마감 {x['ly_close_st']}%" if x.get("ly_close_st") is not None else f"{_SN.ly} 모델 없음"   # 12/21 SWT Wellness 처럼 25S 모델이 없으면 None% 대신
IKO = {"TS": "티셔츠", "MT": "맨투맨", "HD": "후드티", "TR": "트레이닝 집업", "PT": "트레이닝 팬츠", "SWT": "스웨터", "TO": "탑", "PQ": "카라 티셔츠", "DR": "데님 셔츠", "OP": "원피스", "WS": "우븐 셔츠", "RS": "반팔 맨투맨", "WP": "우븐 팬츠", "SM": "우븐 반바지", "SP": "니트 반바지", "DP": "데님 팬츠", "SK": "스커트", "DS": "데님 스커트", "WJ": "바람막이", "JP": "점퍼", "DK": "데님 재킷", "DJ": "다운 점퍼", "DV": "다운 베스트", "PD": "패딩 점퍼", "FD": "플리스 점퍼", "UBC": "언스트럭처 볼캡", "SBC": "스트럭처 볼캡", "HAT": "햇·썬캡·매쉬캡·비니", "BNE": "비니·동절 모자", "CRB": "크로스백", "HOB": "호보백", "TOB": "토트백·버킷백", "POU": "파우치", "BGX": "버킷백·백팩", "SOX": "양말", "ETC": "기타 ACC", "CHK": "청키", "RUN": "러너·아웃도어", "SNK": "스니커즈", "LNR": "라이너", "SMS": "썸머 슈즈"}.get(ITEM, ITEM)
ITOP = "은" if ITEM in ("TR", "DR") else "는"   # TR(티알)·DR(디알)은 받침 ㄹ
LS_ORDER = ["Street", "Sportive", "Oldmoney", "Wellness"]
if not IS_TS:   # 12/20 품목 공통: 팩 라이프스타일 순서 + 27S에만 있는 라이프스타일
    LS_ORDER = [x["value"] for x in P["internal"]["scale"]["lifestyles"]]
    LS_ORDER += sorted({(x["labels"] or {}).get("lifestyle") for x in NY.values()} - set(LS_ORDER) - {None})
lab = lambda c, k: (NY[c]["labels"] or {}).get(k) or "TBA"
nm = lambda c: (NY[c].get("prdt_nm") or c).strip()

# ---------- 모델 판정 ----------
VMAP = {"확대 후보": "늘림", "지역 재배정": "지역 이동", "사양 변경": "사양 변경", "유지(판단 보류)": f"{_SN.base}대로", "근거 없음": f"{_SN.base}대로",
        "제외 후보": "제외", f"{_SN.base_ord} 없음": f"{_SN.base_ord} 없음"}
base28 = [c for c, v in ROWS.items() if (v.get("KOR") or 0) + (v.get("CHN") or 0) > 0]
cut = [c for c in M27 if M27[c]["verdict"] == "제외 후보"]
noord = [c for c in M27 if M27[c]["verdict"] == f"{_SN.base_ord} 없음"]
if _SN.fw:   # 12/21 FW: 27F 선발주가 없는 RAW 모델도 27FW 구성(본발주 후보)이라, 제외 후보만 빼고 모두 기본 구성으로 둔다(물량은 0pcs)
    base28 = [c for c in M27 if c not in cut]
if _SN.acc:   # 12/22 용품: 어느 지역이든 발주된 스타일은 구성됨(동남아 등만 발주·지역 재배정으로 한국·중국 계획 0인 모델 포함, ne_market_gap 기본 구성과 같은 규칙)
    base28 = [c for c in M27 if c not in cut]
grow = [c for c in base28 if M27[c]["verdict"] == "확대 후보"]
shift = [c for c in base28 if M27[c]["verdict"] == "지역 재배정"]
chg = [c for c in base28 if M27[c]["verdict"] == "사양 변경"]
UPQ = sum((ROWS[c].get("KOR") or 0) + (ROWS[c].get("CHN") or 0) - (M27[c].get("ord_kor") or 0) - (M27[c].get("ord_chn") or 0) for c in grow)   # 늘림 모델에 실제로 더한 물량
NOGROW = (ITEM in ("TO", "PQ", "WS") or _SN.fw) and not grow   # 12/22 FW 공통: 늘릴 후보 0개면 "모델 0개는 늘릴 후보로" 대신 없다고 쓴다   # 12/21 TO·PQ: 늘릴 모델 0개일 때 "0개는 늘립니다" 문장 대신(다른 품목 그대로)
GROW_V = "물량을 늘립니다" if (UPQ > 0 or STEM.startswith("TS_")) else f"늘릴 후보로 두되, 옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다"
_NOPRE_FW = _SN.nopre or (_SN.fw and not any((M27[c].get("ord_kor") or 0) + (M27[c].get("ord_chn") or 0) for c in M27))   # 12/22 FW 공통: 선발주 합계로 판단(품목 목록 없앰)   # 12/21 PT·WP·SK·DP FW: 27F 선발주가 한 모델도 없음
if _NOPRE_FW:
    GROW_V = f"{_SN.plan} 본발주 우선 후보로 둡니다"
    LS_ORDER = [ls for ls in LS_ORDER if any((NY[c]["labels"] or {}).get("lifestyle") == ls for c in NY) or any(((s_.get("labels") or {}).get("lifestyle") == ls) for s_ in P["internal"]["styles"]["cy_all"])]   # 26F·27F 모두 모델이 없는 라이프스타일(Outdoor 등)은 칸을 두지 않음

# ---------- 3단계 DNA 사양 변경(늘림 모델은 점검만) ----------
DNA_HOW = {
    "Front Graphic·중형 그래픽 아님": "앞판 중형 그래픽을 등판 그래픽·작은 로고·자수로 바꿉니다",
    "조직감": "Single Jersey를 Jacquard·Rib 같은 조직감 소재로 바꿉니다",
    "작은 로고·무그래픽": "큰 로고를 작은 로고나 톤온톤으로 바꿉니다",
    "Rib 또는 기능": "Rib 조직이나 Cool Touch 기능을 더합니다",
    "Slim 핏": "핏을 Slim으로 바꿉니다",
}
dna_mod, dna_watch, dna_color = {}, {}, []
for d in G["dna"]:
    fails = [x for x in d["checks"] if not x["ok"]]
    spec = [x for x in fails if x["item"] in DNA_HOW]
    if any(x["item"] == "pink·beige·brown 컬러 있음" for x in fails):
        dna_color.append(d["code"])
    if not spec:
        continue
    how = " · ".join(DNA_HOW[x["item"]] for x in spec)
    if ITEM in ("DR", "WS", "WP", "SM") or (ITEM == "DK" and _SN.fw):   # 12/21 셔츠류·WP·SM(·DK FW 데님 재킷): 실제 조직·로고 값으로 문구(Single Jersey·큰 로고 문구는 티셔츠 전용)
        _sh = {"조직감": lambda v: f"조직 {v}을 Jacquard·Dobby 같은 조직감 있는 원단으로 바꿉니다",
               "작은 로고·무그래픽": lambda v: f"로고({v.split(' · ')[0]})를 톤온톤이나 무로고로 바꿉니다"}
        how = " · ".join(_sh[x["item"]](x["value"]) if x["item"] in _sh else DNA_HOW[x["item"]] for x in spec)
    if ITEM == "JP":   # 12/21 JP 점퍼: 조직 Plain(나일론·폴리 우븐)·KNIT(신세틱 레더) 값으로 문구 — Single Jersey 문구는 티셔츠 전용(다른 품목 그대로)
        _sh = {"조직감": lambda v: ("신세틱 레더의 매끈한 표면을 엠보싱처럼 조직감 있는 표면으로 바꿉니다" if v == "KNIT" else f"조직 {v} 원단을 Twill·Jacquard 같은 조직감 있는 원단으로 바꿉니다"),
               "작은 로고·무그래픽": lambda v: f"로고({v.split(' · ')[0]})를 작은 로고나 톤온톤으로 바꿉니다"}
        how = " · ".join(_sh[x["item"]](x["value"]) if x["item"] in _sh else DNA_HOW[x["item"]] for x in spec)
    if d["code"] in grow:
        dna_watch[d["code"]] = how
    else:
        dna_mod[d["code"]] = how
EV = G["dna_sum"]["evidence_26s"]

# ---------- 2단계 시장 추가 모델 ----------
LS_OF = lambda ml: ml.split("(")[0]
AX_KO = {"len": {"숏(엉덩이)": "기본 기장", "크롭(허리선)": "크롭"}, "design": {"Graphic Tee": "그래픽 티", "classic t-shirt": "classic 티"},
         "pattern": {"letters_numbers": "레터링"}}
if ITEM == "SWT":   # 12/21 스웨터 시장 라벨(조직) 값은 snake_case → 화면용 RAW 표기
    AX_KO["mat"] = {"fine_knit": "Fine Knit", "ribbed_knit": "Ribbed Knit", "chunky_knit": "Chunky Knit", "cable_knit": "Cable Knit", "open_knit": "Open Knit"}
if ITEM == "OP":   # 12/21 원피스 시장 라벨(소재) 값도 snake_case → 화면용 RAW 표기
    AX_KO["mat"] = {"plain_woven": "Plain Woven", "tailored_cloth": "Tailored Cloth", "ribbed_knit": "Ribbed Knit", "fine_knit": "Fine Knit"}
if ITEM == "SK":   # 12/21 스커트: 시장 라벨 snake_case → RAW 표기, 디자인 A Line Skirt는 핏(A Line)과 겹쳐 이름에서 뺀다(다른 품목 그대로)
    AX_KO["mat"] = {"plain_woven": "Plain Woven", "tailored_cloth": "Tailored Cloth", "nylon_shell": "Nylon Shell", "satin": "Satin"}
    AX_KO["pattern"] = {"graphic_print": "Graphic Print", "plain_pattern": "무지", "check": "Check", "polka_dot": "Polka Dot"}
if ITEM in ("PT", "WP", "SK", "DP") and _SN.fw:   # 12/21 PT·WP·SK·DP FW: 시장 디자인 라벨(track pants 등) 소문자 → 화면 Title Case(28S·다른 품목 그대로)
    AX_KO["design"] = {**AX_KO["design"], **{k: " ".join(w[:1].upper() + w[1:] for w in k.split()) for k in ("track pants", "sweatpants", "cargo pants", "wide-leg pants", "jeans", "pleated skirt", "a line skirt", "skater skirt", "capri pants", "culottes", "crop pants", "sheath skirt", "skort", "cargo skirt", "wrap skirt", "accordion skirt", "dirndl skirt", "kilt")}}
if ITEM == "DV" and _SN.fw:   # 12/21 DV FW: 시장 조직 라벨 snake_case·소문자 → 화면 Title Case(다른 품목 그대로)
    AX_KO["mat"] = {"nylon_shell": "Nylon Shell", "chunky_knit": "Chunky Knit", "corduroy": "Corduroy", "sherpa": "Sherpa"}
ADD_NAME = {"Street(UNISEX)": "레터링 classic 티", "Wellness": "기본 기장 여성 티", "Sportive": "기본 기장 그래픽 티",
            "Oldmoney": "톤온톤 Jacquard 그래픽 티", "Street(WOMEN'S)": "기본 기장 여성 그래픽 티"}
LEAD = G["lead_weeks"]


def gap_line(a):
    xs = []
    for x in sorted(a["gaps"], key=lambda x: -x["gap"]):
        k = (x["axis"], x["value"])
        if k in [(y[0], y[1]) for y in xs]:
            continue
        xs.append((x["axis"], x["value"], x))
    out = []
    for ax, v, x in xs[:3]:
        vv = AX_KO.get(ax, {}).get(v, v).replace("여유(세미오버+)", "여유(Semi Over·Over)").replace("숏(엉덩이)", "기본 기장(엉덩이)")
        axk = {"fit": "핏", "len": "기장", "design": "디자인", "pattern": "패턴", "mat": "조직"}[ax]
        src = x["comp_lifestyle"]
        if src == "(전체)":
            mk = ", ".join(f"{s} {a_['mkt'][s]}%" for s in x["confirm"] for a_ in [next(o for o in G["overall_gaps"] if o["axis"] == ax and o["value"] == v)] if s in a_["mkt"])
            out.append(f"{vv if axk in vv else axk + ' ' + vv} 비중은 시장 전체에서 {mk}이고, MLB {_SN.plan} 기본 구성에서는 {next(o for o in G['overall_gaps'] if o['axis'] == ax and o['value'] == v)['mlb28']}%입니다.")
        else:
            out.append(f"{vv if axk in vv else axk + ' ' + vv} 비중은 경쟁사 {src} 상품에서 {x['mkt']}%이고, MLB {a['lifestyle']} {_SN.plan} 기본 구성에서는 {x['mlb28']}%입니다.")
    return out


adds = []
for i, a in enumerate(G["adds"]):
    ls = LS_OF(a["lifestyle"])
    spec_ko = " · ".join(AX_KO.get(k, {}).get(v, v) for k, v in a["spec"].items())
    if ITEM == "SK":
        spec_ko = " · ".join(x for x in spec_ko.split(" · ") if not (x == "A Line Skirt" and a["fit"] == "A Line"))
    tr = a["trial"]
    ref = a["ref_weekly"]
    reason = gap_line(a)
    for j in range(a["n"]):
        adds.append({"set": i, "lifestyle": ls, "ml": a["lifestyle"], "fit": a["fit"], "gender": "WOMEN'S" if "WOMEN" in a["lifestyle"] or ls == "Wellness" else "UNISEX",
                     "name": f"{a['lifestyle']} × {a['fit']} {ADD_NAME.get(a['lifestyle'], spec_ko) if IS_TS else (spec_ko or IKO)} — 시장 추가 {j + 1}/{a['n']}",
                     "like": (a.get("ref") or {}).get("part"),
                     "qty": {r: 0 if _SN.fw else (tr.get(r) or {}).get("per_model", 0) for r in ("KOR", "CHN")}})   # 12/21 FW: 시험 물량은 상한이라 선발주 합계에 더하지 않는다
    a["_reason"] = reason
    a["_name"] = ADD_NAME.get(a["lifestyle"], spec_ko) if IS_TS else (f"{spec_ko} {IKO}" if spec_ko else IKO)
# 12/21 WP: Street(WOMEN'S)·Street(UNISEX) 두 묶음이 같은 이름으로 나란히 나와 성별을 이름 앞에 붙인다(다른 품목은 그대로)
AN = lambda a: (f"{a['lifestyle'][a['lifestyle'].find('(') + 1:-1]} " if ITEM == "WP" and "(" in a["lifestyle"] else "") + f"{a['fit']} {a['_name']}"

# ---------- 칸 · 라이프스타일 집계 ----------
cell = defaultdict(lambda: {"models": [], "KOR": 0, "CHN": 0, "nK": 0, "nC": 0, "add": 0})
for c in base28:
    k = (lab(c, "lifestyle"), lab(c, "FIT_INFO1"))
    q = ROWS[c]
    cell[k]["models"].append(c)
    for r, n_ in (("KOR", "nK"), ("CHN", "nC")):
        if (q.get(r) or 0) > 0:
            cell[k][r] += q[r]; cell[k][n_] += 1
for a in adds:
    k = (a["lifestyle"], a["fit"])
    cell[k]["add"] += 1
    for r, n_ in (("KOR", "nK"), ("CHN", "nC")):
        if a["qty"][r] > 0:
            cell[k][r] += a["qty"][r]; cell[k][n_] += 1

SC = {x["value"]: x for x in P["internal"]["scale"]["lifestyles"]}
if _SN.fw:   # 12/21 FW: 팩 vol_base 는 RAW 추정 물량이라, 라이프스타일 출발 물량을 27F 선발주 합(모델별 ROWS)으로 바꾼다(28S는 그대로)
    for _ls, _x in SC.items():
        for _r in ("KOR", "CHN"):
            _x["regions"][_r]["vol_base"] = float(sum((ROWS.get(c) or {}).get(_r) or 0 for c in base28 if lab(c, "lifestyle") == _ls))
R78L = {x["value"]: x for x in A["plan_top"]["lifestyles"]}
n27 = Counter(lab(c, "lifestyle") for c in NY)
lsd = {}
for ls in LS_ORDER:
    ks = [k for k in cell if k[0] == ls]
    mt = sum(len(cell[k]["models"]) + cell[k]["add"] for k in ks)
    reg = {}
    for r, n_ in (("KOR", "nK"), ("CHN", "nC")):
        vb = SC[ls]["regions"][r]["vol_base"] if ls in SC else 0
        vt = sum(cell[k][r] for k in ks)
        reg[r] = {"models_to": sum(cell[k][n_] for k in ks), "models_base": ((R78L.get(ls) or {}).get("regions") or {}).get(r, {}).get("models_base", 0),
                  "volume_to": float(vt), "volume_base": vb, "volume_pct": round((vt / vb - 1) * 100, 1) if vb else None}
    lsd[ls] = {"models_to": mt, "models_base": n27[ls], "reg": reg,
               "keep": len([c for c in base28 if lab(c, "lifestyle") == ls]),
               "cut": [c for c in cut + noord if lab(c, "lifestyle") == ls],
               "grow": [c for c in grow if lab(c, "lifestyle") == ls],
               "shift": [c for c in shift if lab(c, "lifestyle") == ls],
               "add": [a for a in G["adds"] if LS_OF(a["lifestyle"]) == ls],
               "dna": [c for c in dna_mod if lab(c, "lifestyle") == ls]}

for r in ("KOR", "CHN"):   # 반올림 맞춤: 라이프스타일 합 = 전체 합의 반올림
    tgt = C["plan"]["moves"][r]["total28"] + sum(a["qty"][r] for a in adds)   # calc 화면 숫자(total28)와 맞춤
    big = max(LS_ORDER, key=lambda ls: lsd[ls]["reg"][r]["volume_to"])
    lsd[big]["reg"][r]["volume_to"] += tgt - sum(lsd[ls]["reg"][r]["volume_to"] for ls in LS_ORDER)
TOT = {r: sum(lsd[ls]["reg"][r]["volume_to"] for ls in LS_ORDER) for r in ("KOR", "CHN")}
BO = P["internal"]["scale"]["category"]["base_order"]
if (_SN.fw or (_SN.acc and BO.get("total") is None)) and not BO.get("ready"):   # 12/22 용품 28S도 발주 합계가 비면(ETC_28S: 발주 모델 8개 중 5개만 발주) 같은 방법 · 12/21 FW: 27F 선발주만 있어 팩 발주 합계가 비어 있음 → 선발주 합계(calc total27)로 둔다
    BO = dict(BO, KOR=C["plan"]["moves"]["KOR"]["total27"], CHN=C["plan"]["moves"]["CHN"]["total27"], ETC=0)
    BO["total"] = BO["KOR"] + BO["CHN"]
if _SN.fw and ITEM in ("WS", "DR", "TR", "DV", "PD", "FD", "PT", "WP", "SK", "DP", "HD", "MT", "SWT", "TS", "JP", "WJ", "DK") and not (BO["KOR"] + BO["CHN"]):   # 12/21 PT·WP·SK·DP·HD·MT·SWT·TS·JP도 같음
      # 12/21 DV·PD·FD·HD·MT·SWT·TS도 같음 ·   # 12/21 FW WS·DR·TR: 27F 선발주가 한 모델도 없으면 기타 지역 물량도 0(나눗셈 0 방지, 다른 품목 그대로)
    ETC = 0
elif _SN.acc:   # 12/22 용품(ACC): 동남아 등 물량도 칸 계산식(acc_v2) 값을 그대로 쓴다(의류 그대로)
    ETC = round(C["plan"]["acc"]["alloc"]["total"]["SEA"])
else:
    ETC = round(BO["ETC"] * (TOT["KOR"] + TOT["CHN"]) / (BO["KOR"] + BO["CHN"]))
TOTAL = TOT["KOR"] + TOT["CHN"] + ETC
N28 = len(base28) + len(adds)
TRIAL = {r: sum((a["trial"].get(r) or {}).get("total", 0) for a in G["adds"]) for r in ("KOR", "CHN")}
NEWK = {r: TOT[r] - (0 if _SN.fw else TRIAL[r]) for r in ("KOR", "CHN")}   # 새 판(1단계) 물량

# ---------- 글 ----------
CB = N["headline"]["text"].split("\n")
top3 = [g for g in N["rec"]["groups"][:3]]
adds_txt = " · ".join(f"{a['lifestyle']} × {a['fit']} {a['_name']} {a['n']}개" for a in G["adds"])
dmod_n = len(dna_mod)
fg = [c for c, h in dna_mod.items() if "앞판" in h]
headline_lines = [
    f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 라벨 조합을 키우고 시장에 많은데 MLB에 없던 구성을 채우기 때문에, {_SN.plan} TS는 {_SN.base_ord} 모델 {len(M27)}개 중 {len(base28)}개를 유지하고 시장 추가 모델 {len(adds)}개를 더해 {N28}개로 구성합니다.",
    f"· 우리 판매·수주를 보고 물량을 늘릴 모델은 {len(grow)}개이고, 중국 Monogram Aop × Jacquard({_SN.sales} 판매율 73.9%), 중국 Small 그래픽 × Stretch O(70.9%), 한국 등판 그래픽 × Enzyme·Bio 워싱 × C/P(81.9%) 조합의 모델입니다. 지역을 옮길 모델은 {len(shift)}개입니다.",
    f"· 시장에 많은데 MLB에 없던 구성으로 더할 모델은 {len(adds)}개이고, {adds_txt}입니다.",
    f"· DNA 기준에 맞춰 사양을 바꿀 모델은 {dmod_n}개이고, 그중 앞판 중형 그래픽 Street 모델 {len(fg)}개는 등판·작은 로고·자수로 바꿉니다({_SN.sales} 판매율은 앞판 중형 그래픽 모델 {EV['Street Front Graphic·중형']['st']}%, 나머지 Street 모델 {EV['Street 그 밖']['st']}%).",
    f"· {_SN.plan} 물량은 한국 {n0(TOT['KOR'])}pcs, 중국 {n0(TOT['CHN'])}pcs이고, 그중 시장 추가 시험 물량은 한국 {n0(TRIAL['KOR'])}pcs, 중국 {n0(TRIAL['CHN'])}pcs입니다(리드타임 {LEAD}주 기준, 확인 필요).",
]
if ITEM in ("SBC", "HAT", "BNE"):   # 12/22 모자: 리드타임 12주는 정해진 값(확인 필요 아님), 시험 물량이 없으면 0pcs 대신 '없음'
    headline_lines[-1] = (f"· {_SN.plan} 물량은 한국 {n0(TOT['KOR'])}pcs, 중국 {n0(TOT['CHN'])}pcs이고, " +
               (f"그중 시장 추가 시험 물량은 한국 {n0(TRIAL['KOR'])}pcs, 중국 {n0(TRIAL['CHN'])}pcs입니다(모자 리드타임 {LEAD}주 기준)." if (TRIAL.get('KOR') or TRIAL.get('CHN')) else "시장 추가 시험 물량은 없습니다."))

# 12/22 FW 공통: 늘릴 후보가 없을 때의 문장(제외 후보 수·선발주 유무를 센 값으로)
_FW_NOGROW = (f"우리 판매·수주에서는 판매율이 두 해 모두 높았던 사양의 {_SN.base} RAW 모델이 없어 늘릴 후보 모델은 두지 않습니다. "
              + (f"판매율이 두 해 모두 낮은 조합에만 해당하는 모델 {len(cut)}개는 뺍니다. " if cut else "")
              + (f"{_SN.base_ord}가 없어 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if _NOPRE_FW else f"{_SN.base} RAW 모델의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."))
_FW_NOGROW_L = "· " + _FW_NOGROW
if not IS_TS:
    _g3 = [g["title"] for g in N["rec"]["groups"][:3]]
    if ITEM in ("SK", "JP"):   # 12/21 SK·JP: 늘릴 후보 괄호에 유지(판단 보류) 묶음 제목이 섞이지 않게 확대 묶음만(다른 품목 그대로)
        _g3 = [t for t in _g3 if "확대" in t]
    headline_lines = [
        (f"{_SN.sales}·{_SN.ly} 판매율이 두 해 모두 높은 사양에 해당하는 {_SN.base} 모델이 없어 {_SN.base + ' RAW' if _SN.fw else _SN.base_ord} 모델을 그대로 두고 시장에 많은데 MLB에 없던 구성을 채우기 때문에, {_SN.plan} {ITEM}{ITOP} {_SN.base_ord} 모델 {len(M27)}개 중 {len(base28)}개를 유지하고 시장 추가 모델 {len(adds)}개를 더해 {N28}개로 구성합니다." if NOGROW else
        f"{_SN.sales}·{_SN.ly} 판매율 판정으로 늘릴 모델을 고르고 시장에 많은데 MLB에 없던 구성을 채우기 때문에, {_SN.plan} {ITEM}{ITOP} {_SN.base_ord} 모델 {len(M27)}개 중 {len(base28)}개를 유지하고 시장 추가 모델 {len(adds)}개를 더해 {N28}개로 구성합니다."),
        (_FW_NOGROW_L if (NOGROW and _SN.fw) else f"· 우리 판매·수주에서는 판매율이 두 해 모두 높은 사양의 {_SN.base} 모델이 없어 늘릴 모델이 없고, 제외 모델도 없어 {_SN.base_ord} 모델의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다." if NOGROW else
        f"· 우리 판매·수주를 보고 고른 늘릴 후보 모델은 {len(grow)}개입니다" + (f"({'; '.join(_g3)})" if _g3 and grow else "") + ("." if UPQ > 0 else (f". {_SN.base_ord}가 없어 이 모델들을 {_SN.plan} 본발주 우선 후보로 두고, 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if (_SN.fw and _NOPRE_FW) else f". 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if (_SN.fw and cut) else f". 제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.")) + (f" 지역을 옮길 모델은 {len(shift)}개입니다." if shift else "")),
        f"· 시장에 많은데 MLB에 없던 구성으로 더할 모델은 {len(adds)}개이고, {adds_txt}입니다." if adds else "· 시장 비교에서 더할 모델은 없습니다.",
        f"· DNA 기준에 맞춰 사양을 바꿀 모델은 {dmod_n}개입니다.",
        headline_lines[4],
    ]
if _SN.it28 == "DP" and grow and not UPQ > 0:   # 12/21 DP: 추천 묶음 3개 중 늘릴 후보는 첫 묶음(한국 발주 Heavy Wash)뿐 — 세 묶음 제목을 모두 늘릴 후보로 나열하지 않는다(다른 품목 그대로)
    headline_lines[1] = (f"· 우리 판매·수주를 보고 고른 늘릴 후보 모델은 {len(grow)}개이고, 모두 한국에도 발주한 Heavy Wash(PP+Brush) 워싱 모델입니다. "
                         + (f"{_SN.base_ord}가 없어 이 모델들을 {_SN.plan} 본발주 우선 후보로 두고, 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if (_SN.fw and _NOPRE_FW) else f"제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."))   # 12/22 FW 공통
    headline_lines[3] = "· DNA 기준과 다른 사양의 모델이 없어 사양을 바꿀 모델은 없습니다."
if _SN.it28 == "RS":   # 12/21 RS 짧은 판: 시장 추가·늘림이 0개라 공통 문장이 "0개를 더해"로 읽히므로 원고 헤드라인을 그대로 쓴다(다른 품목 그대로)
    headline_lines = N["headline"]["text"].split("\n")
if _SN.it28 == "DS":   # 12/21 DS 짧은 판: 늘림 0개·DNA 변경 0개라 공통 문장이 "0개"로 읽히므로 원고 헤드라인을 그대로 쓴다(다른 품목 그대로)
    headline_lines = N["headline"]["text"].split("\n")
if _SN.it28 == "DK":   # 12/21 DK 짧은 판: 늘림 0개·DNA 변경 0개라 공통 문장이 "0개"로 읽히므로 원고 헤드라인을 그대로 쓴다(다른 품목 그대로)
    headline_lines = N["headline"]["text"].split("\n")

LS_DNA = {
    "Oldmoney": "좋은 소재에 로고를 작게 쓴 클래식 스포츠 옷(DNA ③ Active Old Money)",
    "Wellness": "몸매를 드러내지 않고 보완하는 일상 애슬레저(DNA ② 여성 × 몸매 보완)",
    "Street": "그래픽만이 아니라 소재·기법을 갖춘 새로운 힙스트리트, 여성은 Feminine Street(DNA ④)",
    "Sportive": "운동복 바탕의 프리미엄 데일리 웨어(DNA 정의가 얇아 점검 기준 없음)",
    "Outdoor": "아웃도어 기능을 일상복으로 옮긴 옷(DNA 정의 없음)",
}


def ls_texts(ls):
    d = lsd[ls]; s = SC.get(ls); K, Cn = d["reg"]["KOR"], d["reg"]["CHN"]
    sg = lambda v: "새로" if v is None else (f"+{v}" if v > 0 else f"{v}") + "%"
    add_s = " · ".join(f"{AN(a)} {a['n']}개" for a in d["add"])
    short = ((f"모델 {d['models_base']}개에서 {d['models_to']}개로" if d['models_base'] != d['models_to'] or IS_TS else f"모델 {d['models_to']}개 그대로") + f" · 물량 한국 {sg(K['volume_pct'])} · 중국 {sg(Cn['volume_pct'])}"
             + (f" · 시장 추가 {sum(a['n'] for a in d['add'])}개" if d["add"] else ""))
    why = ((f"{_SN.sales} {ls} 전체 판매율은 {s['st_cy']}%({_ly(s)})였습니다. " if s and s.get('st_cy') is not None else f"{_SN.sales} {ls} 모델은 없었습니다. ") +
           (f"{_SN.plan} {ls} 모델은 {_SN.base_ord} 모델 {d['models_base']}개 중 {d['keep']}개를 유지하고" if d['models_base'] or IS_TS else f"{_SN.base} {ls} 발주 모델은 없고, {_SN.plan} {ls} 모델은")
           + (f" {len(d['cut'])}개를 빼며" if d["cut"] else "")
           + (f", 시장 추가 모델 {sum(a['n'] for a in d['add'])}개({add_s})를 더해 {d['models_to']}개로 구성합니다." if d["add"] else f" {d['models_to']}개로 구성합니다.")
           + ((f" 판매율이 두 해 모두 높은 조합의 모델 {len(d['grow'])}개는 물량을 늘립니다." if IS_TS else f" 판매율이 두 해 모두 높은 사양의 모델 {len(d['grow'])}개는 {GROW_V}.") if d["grow"] else "")
           + (f" DNA 방향에 맞춰 사양을 바꿀 모델은 {len(d['dna'])}개입니다." if d["dna"] else "")
           + (f" 물량은 한국 {n0(K['volume_base'])}pcs에서 {n0(K['volume_to'])}pcs로, 중국 {n0(Cn['volume_base'])}pcs에서 {n0(Cn['volume_to'])}pcs로 정합니다." if IS_TS
              else " " + " ".join(f"{RG_}" for RG_ in [(f"{nm_} 물량은 {_SN.base} {nm_} 발주 {n0(R_['volume_base'])}pcs에서 {n0(R_['volume_to'])}pcs로 정합니다." if R_['volume_base'] != R_['volume_to'] else f"{nm_} 물량은 {_SN.base} {nm_} 발주와 같은 {n0(R_['volume_to'])}pcs입니다.") if (R_['volume_base'] or R_['volume_to']) else (f"{nm_} {_SN.base_ord}는 없고, 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if _SN.fw else f"{nm_}에는 이 라이프스타일 모델을 내지 않습니다.") for nm_, R_ in (("한국", K), ("중국", Cn))])))
    return short, why


# ---------- 원고 사본 ----------
a = copy.deepcopy(A)
if _SN.fw and STEM == "TR" and L is A.get("layout"):   # 12/21 TR FW: analysis/TR.json 안의 옛 layout 사본이 남으면 build_site가 새로 쓴 layout 파일 대신 그것을 읽어 옛 구성안 문장이 화면에 나온다 → 사본을 뺀다(다른 품목 그대로)
    a.pop("layout", None)
a["headline"] = headline_lines[0]
a["r79_headline"] = headline_lines
a["verdict"] = {**a["verdict"], "do": headline_lines[0]}
pt = a["plan_top"]
pt["headline"] = headline_lines[0]
cat = pt["category"]
cat.update(models_to=N28, models_vs_base=N28 - cat["models_base"], models_pct=round((N28 / cat["models_base"] - 1) * 100, 1),
           volume_to=float(TOTAL), volume_pct=round((TOTAL / cat["volume_base"] - 1) * 100, 1), move="유지" if abs(N28 - cat["models_base"]) <= 6 else ("늘린다" if N28 > cat["models_base"] else "줄인다"))
cat["why"] = (f"{_SN.plan} 물량은 모델마다 {_SN.base_ord}에 {_SN.sales}·{_SN.ly} 판매율 판정을 적용한 새 판 물량(한국 {n0(NEWK['KOR'])}pcs · 중국 {n0(NEWK['CHN'])}pcs)에 "
              f"시장 추가 모델의 시험 물량(한국 {n0(TRIAL['KOR'])}pcs · 중국 {n0(TRIAL['CHN'])}pcs)을 더한 값입니다. "
              f"시험 물량은 가장 가까운 MLB {_SN.sales} 모델의 판매를 판매 주수로 나눈 뒤 리드타임 {LEAD}주를 곱해 정했고, 팔리면 리오더합니다. 리드타임 주수는 확인이 필요합니다.")
if _NOPRE_FW:   # 12/21 PT·WP·SK·DP FW: 위 LS_ORDER 에서 뺀 라이프스타일(26F·27F 모델 없음)은 옛 원고 칸에서도 뺀다
    pt["lifestyles"] = [x for x in pt["lifestyles"] if x["value"] in LS_ORDER]
for x in pt["lifestyles"]:
    ls = x["value"]; d = lsd[ls]
    short, why = ls_texts(ls)
    x.update(models_to=d["models_to"], models_vs_base=d["models_to"] - d["models_base"],
             models_pct=round((d["models_to"] / x["models_from"] - 1) * 100, 1) if x.get("models_from") else None,
             move="늘린다" if d["models_to"] > d["models_base"] else ("줄인다" if d["models_to"] < d["models_base"] else "유지"),
             volume_to=d["reg"]["KOR"]["volume_to"] + d["reg"]["CHN"]["volume_to"], short=short, why=why,
             regions={r: {**x["regions"][r], **{k: d["reg"][r][k] for k in ("models_to", "volume_to", "volume_pct")}} for r in ("KOR", "CHN")})
    if _SN.fw and ls in SC:   # 12/21 FW: 출발 물량 = 27F 선발주 합
        x["volume_base"] = SC[ls]["regions"]["KOR"]["vol_base"] + SC[ls]["regions"]["CHN"]["vol_base"]
        for _r in ("KOR", "CHN"):
            x["regions"][_r]["volume_base"] = SC[ls]["regions"][_r]["vol_base"]
    x["volume_pct"] = round((x["volume_to"] / x["volume_base"] - 1) * 100, 1) if x.get("volume_base") else None
    x.pop("sku_to", None)
pt["cells"] = [{"lifestyle": k[0], "fit": k[1], "models_to": len(v["models"]) + v["add"], "regions": {"KOR": v["nK"], "CHN": v["nC"]}}
               for k, v in sorted(cell.items(), key=lambda kv: (LS_ORDER.index(kv[0][0]), kv[0][1]))]
pt["new"] = [{"name": f"{x['lifestyle']} × {x['fit']} {x['_name']}", "lifestyle": LS_OF(x["lifestyle"]), "count": x["n"],
              "labels": " · ".join([x["lifestyle"], f"핏 {x['fit']}", *[AX_KO.get(k, {}).get(v, v) for k, v in x["spec"].items()]]),
              "why": "시장 근거: " + " ".join(x["_reason"])} for x in G["adds"]]
pt["hero"] = []
sale_b = {r["value"]: r for r in G["axes"]["design"]["rows"]}["Baby Tee"] if IS_TS else None
pt["insights_top"] = [] if not IS_TS else [
    {"type": "숨은 위험", "title": f"중국 물량은 {_SN.base_ord}보다 줄어듭니다",
     "text": f"제외 모델의 중국 {_SN.base_ord} {n0(C['plan']['moves']['CHN']['cut_qty'])}pcs 중 {n0(C['plan']['moves']['CHN']['moved'])}pcs만 늘릴 모델로 옮겼습니다. 시장 추가 시험 물량 {n0(TRIAL['CHN'])}pcs를 더해도 중국 {_SN.plan} 물량 {n0(TOT['CHN'])}pcs는 {_SN.base} 중국 발주 {n0(BO['CHN'])}pcs보다 적습니다.",
     "so": "남는 중국 물량을 시험 모델로 더 돌릴지는 결정 2에서 정합니다."},
    {"type": "자료 충돌", "title": f"기능 없는 티의 {_SN.sales} 판매율이 더 높았습니다",
     "text": f"MLB DNA는 기능성 없는 티를 줄이라고 하지만, {_SN.sales} 기능 없는 모델 {EV['기능 없음']['n']}개의 판매율은 {EV['기능 없음']['st']}%로 기능 있는 모델 {EV['기능 있음']['n']}개 {EV['기능 있음']['st']}%보다 높았습니다.",
     "so": f"{_SN.plan} 기본 구성의 기능 없는 모델 {len(G['dna_sum']['no_function'])}개는 빼지 않고, Cool Touch 추가 여부를 결정 3에서 정합니다."},
    {"type": "시장 대비", "title": "Baby Tee형 비중은 시장보다 크게 높습니다",
     "text": f"여성 Slim 크롭 반팔(Baby Tee형)은 MLB {_SN.plan} 기본 구성의 {sale_b['mlb28']}%인데, 경쟁사 {sale_b['mkt'].get('경쟁사')}%·인스타 {sale_b['mkt'].get('인스타')}%·RED {sale_b['mkt'].get('RED')}%입니다. {_SN.sales} Baby Tee형 판매율은 {sale_b['sale26']['st']}%였습니다.",
     "so": f"{_SN.chk1} Baby Tee형 판매율이 TS 평균보다 낮으면 {_SN.plan} 크롭 모델을 기본 기장으로 돌립니다."},
]
MV = C["plan"]["moves"]
FP = (COL.get("fam_plan") or {}).get("KOR") or []
SH = sorted(C["plan"].get("shift") or [], key=lambda x: -x["qty"])
RK = {"KOR": "한국", "CHN": "중국"}
if not IS_TS:
    if MV["CHN"].get("cut_qty"):
        pt["insights_top"].append({"type": "숨은 위험", "title": "중국 제외 물량을 다 옮기지 못합니다",
            "text": f"제외 모델의 중국 {_SN.base_ord} {n0(MV['CHN']['cut_qty'])}pcs 중 {n0(MV['CHN']['moved'])}pcs만 늘릴 모델로 옮겼습니다. 중국 {_SN.plan} 물량은 {n0(TOT['CHN'])}pcs, {_SN.base} 중국 발주는 {n0(BO['CHN'])}pcs입니다.",
            "so": "남는 중국 물량을 시험 모델로 더 돌릴지는 결정 칸에서 정합니다."})
    if EV.get("기능 없음", {}).get("n", 0) >= 3 and EV.get("기능 있음", {}).get("n", 0) >= 3:
        hi = EV["기능 없음"]["st"] > EV["기능 있음"]["st"]
        pt["insights_top"].append({"type": "자료 충돌" if hi else "DNA와 같음", "title": f"{_SN.sales} 판매율은 기능 {'없는' if hi else '있는'} {ITEM} 모델이 더 높았습니다",
            "text": f"{_SN.sales} 기능 없는 {ITEM} 모델 {EV['기능 없음']['n']}개의 판매율은 {EV['기능 없음']['st']}%, 기능 있는 모델 {EV['기능 있음']['n']}개의 판매율은 {EV['기능 있음']['st']}%였습니다.",
            "so": "기능 사양은 모델 수를 바꾸지 않고 DNA 칸에서 점검합니다."})
pt["risks"] = [] if not IS_TS else [
    {"what": f"시장 추가 모델 {len(adds)}개 — 시험 물량 한국 {n0(TRIAL['KOR'])}pcs · 중국 {n0(TRIAL['CHN'])}pcs", "check": f"입고 후 4주 판매율이 같은 시점 TS 평균 이상인지", "then": "높으면 리오더, 낮으면 리오더하지 않음"},
    {"what": f"한국 black 컬러 비중 {_SN.base_ord} {COL['fam_plan']['KOR'][0]['pct27']}%에서 {_SN.plan} {COL['fam_plan']['KOR'][0]['pct28']}%로", "check": f"{_SN.chk2} 한국 black 판매율이 한국 평균 이상인지", "then": f"낮으면 {_SN.base_ord} 비중으로 되돌림(결정 4)"},
    {"what": "3ATSD0173 중국 물량 80,000pcs를 한국으로 이동", "check": f"{_SN.chk1} 한국 판매율", "then": "한국 매장이 소화하지 못하면 이동 물량을 줄임(결정 1)"},
]
if not IS_TS:
    if adds:
        pt["risks"].append({"what": f"시장 추가 모델 {len(adds)}개 — 시험 물량 한국 {n0(TRIAL['KOR'])}pcs · 중국 {n0(TRIAL['CHN'])}pcs", "check": f"입고 후 4주 판매율이 같은 시점 {ITEM} 평균 이상인지", "then": "높으면 리오더, 낮으면 리오더하지 않음"})
    if FP and FP[0].get("pct28") is not None and FP[0]["pct28"] != FP[0].get("pct27"):
        pt["risks"].append({"what": f"한국 {FP[0]['family']} 컬러 비중 {_SN.base_ord} {FP[0]['pct27']}%에서 {_SN.plan} {FP[0]['pct28']}%로", "check": f"{_SN.chk2} 한국 {FP[0]['family']} 판매율이 한국 평균 이상인지", "then": f"낮으면 {_SN.base_ord} 비중으로 되돌림"})
    if SH:
        pt["risks"].append({"what": f"{SH[0]['code']} {RK['CHN' if SH[0]['to'] == 'KOR' else 'KOR']} 물량 {n0(SH[0]['qty'])}pcs를 {RK[SH[0]['to']]}으로 이동", "check": f"{_SN.chk1} {RK[SH[0]['to']]} 판매율", "then": "옮긴 지역 매장이 소화하지 못하면 이동 물량을 줄임"})
pt["action_plan"] = [
    {"when": "2026-12 넷째 주", "who": "MD", "what": f"{_SN.plan} 모델 {N28}개 구성 확정 — 유지 {len(base28)}개, 시장 추가 {len(adds)}개", "ref": "결정 1~6"},
    {"when": "2027-01", "who": "MD·생산", "what": f"{ITEM} 리드타임 주수 확인 → 시장 추가 시험 물량 다시 계산(지금 {LEAD}주 기준)", "ref": "결정 5"},
    {"when": _SN.chk1_ym, "who": "MD", "what": f"{_SN.chk1_s} 판매율로 Monogram Aop 후가공·Baby Tee형·신규 기능 모델 점검" if IS_TS else f"{_SN.chk1_s} 판매율로 시장 추가·사양 변경 모델 점검", "ref": "결정 6" if IS_TS else "—"},
    {"when": _SN.conf_ym, "who": "MD", "what": f"{_SN.plan} 발주 물량 확정", "ref": "—"},
]

# 변화표(매트릭스 · 제안 구성 내역)
why_low = lambda c: " · ".join(dict.fromkeys(x.split(" · ", 1)[1] for r in ("KOR", "CHN") for x in (M27[c][r]["low"] or [])[:2]))
reg_of = lambda c: "·".join(n for r, n in (("KOR", "한국"), ("CHN", "중국")) if (M27[c].get("ord_kor" if r == "KOR" else "ord_chn") or 0) > 0)
steps = [
    {"label": f"판매율이 낮은 조합에만 해당하는 모델 {len(cut)}개 제외", "delta": -len(cut), "remove": cut,
     "remove_why": {c: f"{_SN.base} {reg_of(c)} 발주 모델로, {_SN.sales} 판매율이 지역 평균보다 낮았던 조합({why_low(c) or '판정 기준 미달'})에만 해당합니다." for c in cut}},
    {"label": f"{_SN.base_ord}가 없는 모델 {len(noord)}개 제외", "delta": -len(noord), "remove": noord,
     "remove_why": {c: f"{_SN.base} 한국·중국 발주가 모두 0pcs라 {_SN.plan} 구성에서 뺍니다." for c in noord}},
]
mods = {c: "사양 변경(판매 근거): " + "; ".join(dict.fromkeys(f"{'FUNCTION(묶음)' if (_SN.fw and x['col'] == 'FUNCTION_G') else x['col']} {x['frm']} → {x['to']}" for x in M27[c]["change"][:2])) for c in chg if M27[c]["change"]}
for c, h in dna_mod.items():
    mods[c] = (mods[c] + " / DNA 사양 변경: " + h) if c in mods else ("DNA 사양 변경: " + h)
steps.append({"label": f"모델 수는 그대로, 사양만 바꾸는 모델 {len(mods)}개 (수 변동 없음)", "delta": 0, "modify": list(mods), "modify_how": mods,
              "modify_note": "사양 변경"})
for x in G["adds"]:
    ls = LS_OF(x["lifestyle"])
    lb = {"lifestyle": ls, "FIT_INFO1": x["fit"], "gender": "WOMEN'S" if "WOMEN" in x["lifestyle"] or ls == "Wellness" else "UNISEX"}
    if x["spec"].get("len") == "숏(엉덩이)":
        lb["LENGTH_NM"] = "TBA"
    steps.append({"label": f"시장 추가 — {x['lifestyle']} × {x['fit']} {x['_name']} {x['n']}개", "delta": x["n"], "kind": "market",
                  "add_note": "시장 근거: " + " / ".join(x["_reason"]),
                  "add": [{"name": f"{x['lifestyle']} × {x['fit']} {x['_name']} ({j + 1}/{x['n']})", "like": (x.get("ref") or {}).get("part"),
                           "labels": lb, "kind": "market",
                           "why": "시장 근거: " + " ".join(x["_reason"]) + f" 시험 물량은 모델당 한국 {n0((x['trial'].get('KOR') or {}).get('per_model'))}pcs · 중국 {n0((x['trial'].get('CHN') or {}).get('per_model'))}pcs입니다. 한국은 {(x['ref_weekly'].get('KOR') or {}).get('name', '')}({(x['ref_weekly'].get('KOR') or {}).get('part', '')}), 중국은 {(x['ref_weekly'].get('CHN') or {}).get('name', '')}({(x['ref_weekly'].get('CHN') or {}).get('part', '')})의 {_SN.sales} 판매를 기준으로 리드타임 {LEAD}주 물량을 계산했습니다."}
                          for j in range(x["n"])]})
a["bridge"] = {"start": len(M27), "end": N28, "steps": steps, "grow": grow, "dna_watch": dna_watch, "r79": True, "grow_qty": UPQ}
a["next_plan"] = []

# 결정
fp = COL.get("fam_plan") or {}
a["decisions"] = [
    {"id": "D1", "question": f"3ATSD0173의 {_SN.base} 중국 발주 중 80,000pcs를 한국으로 옮길까?", "options": ["옮깁니다", f"{_SN.base_ord}대로 둡니다"], "recommend": "옮깁니다",
     "why": N["p5"][0]["text"], "plan_ids": [], "options_detail": [{"label": "옮깁니다", "effect": "한국 판매율이 높은 지역으로 물량을 옮깁니다."}, {"label": f"{_SN.base_ord}대로 둡니다", "effect": "한국 물량이 80,000pcs 줄어듭니다."}]},
    {"id": "D2", "question": f"중국 제외 물량 중 옮기지 못한 {n0(C['plan']['moves']['CHN']['left'])}pcs를 줄일까, 시험 모델로 더 돌릴까?",
     "options": ["줄입니다", "시장 추가 모델 시험 물량을 늘립니다"], "recommend": "줄입니다",
     "why": f"시장 추가 모델의 중국 시험 물량은 이미 {n0(TRIAL['CHN'])}pcs입니다. 시험 모델은 팔리는 것을 확인한 뒤 리오더로 키우는 것이 원칙이라, 남는 물량은 줄이는 안을 권합니다.", "plan_ids": [], "options_detail": []},
    {"id": "D3", "question": f"기능 없는 {_SN.plan} 모델 {len(G['dna_sum']['no_function'])}개에 Cool Touch를 더할까?", "options": ["Cool Touch를 더합니다", f"{_SN.sales}처럼 기능 없이 둡니다"],
     "recommend": "Cool Touch를 더합니다",
     "why": f"DNA는 기능성 없는 티를 줄이라고 합니다. {_SN.sales} 기능 없는 모델 판매율 {EV['기능 없음']['st']}%가 기능 있는 모델 {EV['기능 있음']['st']}%보다 높아 모델은 빼지 않고, 사양만 더하는 안을 권합니다.", "plan_ids": [], "options_detail": []},
    {"id": "D4", "question": f"한국 black 컬러 비중을 {_SN.plan} 49.5%까지 올릴까?", "options": ["49.5%로 올립니다", f"{_SN.sales} 판매 비중 44.9%까지만 올립니다"], "recommend": "49.5%로 올립니다",
     "why": f"{_SN.sales}·{_SN.ly} 모두 한국 black 판매율이 높았습니다({_SN.sales} 81.1%·{_SN.ly} 82.8%). 판매 극대화 원칙대로 계산식 값을 권하고, {_SN.chk2} 한국 black 판매율로 다시 봅니다.", "plan_ids": [], "options_detail": []},
    {"id": "D5", "question": "TS 생산 리드타임은 몇 주인가?", "options": [f"{LEAD}주(지금 계산)", "다른 주수"], "recommend": f"{LEAD}주(지금 계산)",
     "why": f"시장 추가 시험 물량은 리드타임 주수에 비례합니다. 지금은 {LEAD}주로 계산했고, 실제 주수를 받으면 다시 계산합니다.", "plan_ids": [], "options_detail": []},
    {"id": "D6", "question": f"{_SN.base} Monogram Aop 모델의 후가공을 {_SN.plan}에 무엇으로 할까?", "options": ["2027년 4월 판매율로 정합니다", "Enzyme·Bio 워싱으로 정합니다"], "recommend": "2027년 4월 판매율로 정합니다",
     "why": N["p5"][2]["text"], "plan_ids": [], "options_detail": []},
]

if not IS_TS:
    D_ = []
    if SH and not _NOPRE_FW:   # 12/22 FW 공통(선발주 0이면 옮길 물량 없음)   # 12/21 PT·WP·SK·DP FW: 선발주가 없으면 옮길 물량이 없어 '0pcs를 옮길까?' 결정을 만들지 않음(재배정 후보는 원고 PART 5 문장)
        fr = RK["CHN" if SH[0]["to"] == "KOR" else "KOR"]; to = RK[SH[0]["to"]]
        D_.append({"question": f"{SH[0]['code']}의 {_SN.base} {fr} 발주 중 {n0(SH[0]['qty'])}pcs를 {to}으로 옮길까?", "options": ["옮깁니다", f"{_SN.base_ord}대로 둡니다"], "recommend": "옮깁니다",
                   "why": f"{SH[0]['code']} 모델은 {to}에서만 판매율이 높은 조합에 해당합니다. 판매율이 높은 지역으로 물량을 옮기는 안을 권합니다."})
    if (MV["CHN"].get("left") or 0) > 0 and not any(d.get("replaces") == "chn_left" for d in N.get("decisions_extra") or []):   # 12/21 WJ: 원고 결정이 같은 물량을 다루면(replaces=chn_left) 공통 결정을 넣지 않음(다른 품목 그대로)
        D_.append({"question": f"중국 제외 물량 중 옮기지 못한 {n0(MV['CHN']['left'])}pcs를 줄일까, 시험 모델로 더 돌릴까?", "options": ["줄입니다", "시장 추가 모델 시험 물량을 늘립니다"], "recommend": "줄입니다",
                   "why": f"시장 추가 모델의 중국 시험 물량은 이미 {n0(TRIAL['CHN'])}pcs입니다. 시험 모델은 팔리는 것을 확인한 뒤 리오더로 키우는 것이 원칙이라, 남는 물량은 줄이는 안을 권합니다."})
    if FP and FP[0].get("pct28") is not None and FP[0]["pct28"] > (FP[0].get("pct27") or 0):
        D_.append({"question": f"한국 {FP[0]['family']} 컬러 비중을 {_SN.plan} {FP[0]['pct28']}%까지 올릴까?", "options": [f"{FP[0]['pct28']}%로 올립니다", f"{_SN.base_ord} 비중대로 둡니다"], "recommend": f"{FP[0]['pct28']}%로 올립니다",
                   "why": f"{_SN.sales}·{_SN.ly} 판매율 판정으로 한국 {FP[0]['family']} 컬러의 비중을 {_SN.base_ord} {FP[0]['pct27']}%에서 올리는 계산이 나왔습니다. {_SN.chk2} 한국 판매율로 다시 봅니다."})
    D_ += [{k: v for k, v in d.items() if k != "replaces"} for d in N.get("decisions_extra") or []]   # 12/21 원고에 품목 고유 결정이 있으면(SWT) 리드타임 결정 앞에 넣는다 — 없는 품목은 그대로
    if (adds or IS_TS) and not (_SN.acc and ITEM in ("SOX", "ETC", "SBC", "HAT", "BNE")):  # 12/22 모자는 리드타임 12주가 정해져 있어 리드타임 결정을 두지 않는다  # 12/22 양말·기타 ACC는 리드타임 미정 결정을 원고가 직접 넣는다(겹침 방지) · 12/21 시장 추가 모델이 없으면 시험 물량도 없어 리드타임 결정이 필요 없다(RS)
      D_.append({"question": f"{ITEM} 생산 리드타임은 몇 주인가?", "options": [f"{LEAD}주(지금 계산)", "다른 주수"], "recommend": f"{LEAD}주(지금 계산)",
               "why": f"시장 추가 시험 물량은 리드타임 주수에 비례합니다. 지금은 {LEAD}주로 계산했고, 실제 주수를 받으면 다시 계산합니다."})
    a["decisions"] = [{"id": f"D{i + 1}", **d, "plan_ids": [], "options_detail": []} for i, d in enumerate(D_)]
    # 12/21 일정의 결정 번호를 실제 결정 수에 맞춘다(틀의 '결정 1~6'·'결정 5'는 TS 기준이었다)
    _nd = len(a["decisions"])
    _ld = next((i + 1 for i, d in enumerate(a["decisions"]) if "리드타임" in d.get("question", "")), None)
    _ap = pt["action_plan"]
    _ap[0]["ref"] = (f"결정 1~{_nd}" if _nd > 1 else "결정 1") if _nd else "—"
    if adds and _ld:
        _ap[1]["ref"] = f"결정 {_ld}"
    elif not adds:
        pt["action_plan"] = [x for x in _ap if "리드타임" not in x["what"]]
        for x in pt["action_plan"]:
            x["what"] = x["what"].replace("시장 추가·사양 변경 모델 점검", "사양 변경 모델 점검" if dmod_n else "유지 모델 점검")

# 라인별 전략(26S 사실·이유는 R78 그대로, 28S 계획만 새로)
for ln in a["strategy"]["lines"]:
    ls = next((k for k in LS_ORDER if ln["line"].startswith(k)), None)
    if ls is None:
        continue
    d = lsd[ls]; short, why = ls_texts(ls)
    ln["verdict"] = {"늘린다": "늘린다", "줄인다": "줄인다", "유지": "유지"}["늘린다" if d["models_to"] > d["models_base"] else ("줄인다" if d["models_to"] < d["models_base"] else "유지")]
    ln["plan"] = {**ln["plan"], "models_now": d["models_base"], "models_reco": d["models_to"], "spec": why,
                  "region": f"{_SN.plan} {ls} 모델은 한국에 {d['reg']['KOR']['models_to']}개, 중국에 {d['reg']['CHN']['models_to']}개를 냅니다.",
                  "volume": f"{ls} 물량은 한국 {n0(d['reg']['KOR']['volume_to'])}pcs({_SN.base} 한국 발주 {n0(d['reg']['KOR']['volume_base'])}pcs), 중국 {n0(d['reg']['CHN']['volume_to'])}pcs({_SN.base} 중국 발주 {n0(d['reg']['CHN']['volume_base'])}pcs)입니다.",
                  "price": (" ".join(x for x in re.split(r"(?<=[다)]\.)\s+", re.sub(r"\([^)]*제외[^)]*\)", "", ln["plan"].get("price") or "")) if "제외" not in x)   # 12/21 WP: 14.9만원의 소수점에서 잘려 문장이 깨짐 → 문장 단위로 뺀다
                            if _SN.it28 == "WP" else re.sub(r"[^.]*제외[^.]*\.\s*", "", ln["plan"].get("price") or ""))}
    ln["dna"] = LS_DNA.get(ls, "")

# DNA 칸 — 라이프스타일 정의 요점 + 점검
DEF = [
    ("Old Money", "Oldmoney", "좋은 소재에 로고를 작게 쓴 클래식 스포츠 옷. 조직감 소재(Jacquard·Rib) · 톤온톤·무로고 · cream·camel·뉴트럴 · 나이 들어 보이면 안 됨(W32·W34~W39)",
     f"{_SN.sales} Oldmoney 조직감 모델 {EV['Oldmoney 조직감']['n']}개 판매율 {EV['Oldmoney 조직감']['st']}%, Single Jersey 모델 {EV['Oldmoney Single Jersey']['n']}개 {EV['Oldmoney Single Jersey']['st']}%(신호)"),
    ("Wellness", "Wellness", "몸매를 드러내지 않고 보완하는 일상 애슬레저. Slim 실루엣 · Rib·기능 소재 · 스킨톤·핑크 · Alo식 노출 아님(TS·W37)",
     f"{_SN.sales} Wellness Slim 모델 {EV['Wellness Slim']['n']}개 판매율 {EV['Wellness Slim']['st']}%, Slim이 아닌 모델 {EV['Wellness Slim 아님']['n']}개 {EV['Wellness Slim 아님']['st']}%"),
    ("Street", "Street", "그래픽만으로 승부하지 않는 새로운 힙스트리트. 그래픽은 몸의 볼륨 안에서 · 단순 프린트 대신 자수·입체 · 효율 낮은 유니섹스 반복 그래픽 정리(W30·W32·W36)",
     f"{_SN.sales} Street 앞판 중형 그래픽 모델 {EV['Street Front Graphic·중형']['n']}개 판매율 {EV['Street Front Graphic·중형']['st']}%, 나머지 Street {EV['Street 그 밖']['n']}개 {EV['Street 그 밖']['st']}%"),
    ("Sportive", "Sportive", "운동복 바탕의 프리미엄 데일리 웨어. 27SS 1차 수주에서 Premium Sportive 비중 17%에서 28%로(W30), TR은 '올드머니 스포츠'로. 소재·컬러 정의는 없음",
     (f"{_SN.sales} Sportive 전체 판매율 {SC['Sportive']['st_cy']}%({_ly(SC['Sportive'])})" if "Sportive" in SC else "")),   # 12/21 DR·WS 등 Sportive 없는 품목(아래 not IS_TS 에서 다시 씀)
    ("기능성", None, "기능성은 모든 카테고리의 기본값, TS는 기능성 없는 티 축소(W30·TS)",
     f"{_SN.sales} 기능 없는 모델 {EV['기능 없음']['n']}개 판매율 {EV['기능 없음']['st']}%, 기능 있는 모델 {EV['기능 있음']['n']}개 {EV['기능 있음']['st']}%"),
]
if not IS_TS:
    _st = lambda ls: (f"{_SN.sales} {ls} 판매율 {SC[ls]['st_cy']}%({_ly(SC[ls])}), {ITEM} 전체 {G['avg_st26']}%" if ls in SC and SC[ls].get('st_cy') is not None else f"{_SN.sales} {ls} 모델 없음")
    _ev = lambda k, lb: (f"{lb} {EV[k]['n']}개 판매율 {EV[k]['st']}%" if (EV.get(k) or {}).get("n") else None)
    DEF = [("Old Money", "Oldmoney", "좋은 소재에 로고를 작게 쓴 클래식 스포츠 옷. 조직감 소재 · 톤온톤·무로고 · cream·camel·뉴트럴 · 나이 들어 보이면 안 됨", _st("Oldmoney")),
           ("Wellness", "Wellness", "몸매를 드러내지 않고 보완하는 일상 애슬레저. 기능 소재 · 스킨톤·핑크 · 노출 아님", _st("Wellness")),
           ("Street", "Street", "그래픽만으로 승부하지 않는 새로운 힙스트리트. 그래픽은 몸의 볼륨 안에서 · 단순 프린트 대신 자수·입체", _st("Street")),
           ("Sportive", "Sportive", "운동복 바탕의 프리미엄 데일리 웨어. 소재·컬러 정의는 없음", _st("Sportive")),
           ("기능성", None, "기능성은 모든 카테고리의 기본값", ", ".join(x for x in (_ev("기능 없음", f"{_SN.sales} 기능 없는 {ITEM} 모델"), _ev("기능 있음", "기능 있는 모델")) if x) or f"{_SN.sales} 기능 라벨이 한쪽에 몰려 비교하지 않음")]
dfit = []
for t, ls, says, shows in DEF:
    if ls:
        dm = [c for c in dna_mod if lab(c, "lifestyle") == ls]
        _mt = (lsd.get(ls) or {}).get("models_to", 0)   # 12/21 라이프스타일이 팩에 없는 품목(DR·WS의 Wellness 등)
        plan = (f"{_SN.plan} {ls} 모델 {_mt}개 중 DNA 기준과 다른 사양의 모델 {len(dm)}개는 사양을 바꿉니다." if dm else f"{_SN.plan} {ls} 모델 {_mt}개는 DNA 기준과 다른 사양이 없습니다." if _mt else f"{_SN.plan} {ls} 모델은 없습니다.")
        if ITEM in ("DR", "WS") and not dm:   # 12/21 셔츠류: 늘림 모델의 DNA 차이(점검만)를 표에도 적기
            _wm = [c for c in dna_watch if lab(c, "lifestyle") == ls]
            if _wm:
                plan = f"{_SN.plan} {ls} 모델 {_mt}개 중 늘림 모델 {len(_wm)}개({'·'.join(_wm)})가 DNA 기준과 다르고, 이 모델의 사양 변경은 {_SN.chk1} 판매율을 보고 정합니다."
        if ls == "Oldmoney" and IS_TS:
            plan += f" 작은 로고 Oldmoney 모델 {len(G['dna_sum']['oldmoney_small_logo'])}개가 이미 있어 무로고 프리미엄 티는 새로 더하지 않고, 시장 추가 3개는 톤온톤 Jacquard 그래픽으로 냅니다."
        if ls == "Wellness" and not (ITEM in ("DR", "WS") and not [c for c in dna_color if lab(c, 'lifestyle') == ls]) and not (_SN.fw and not [c for c in dna_color if lab(c, 'lifestyle') == ls]):   # 12/22 FW: 0개면 문장을 붙이지 않음
            plan += f" 스킨톤(pink·beige·brown) 컬러가 없는 모델 {len([c for c in dna_color if lab(c, 'lifestyle') == ls])}개는 스킨톤 컬러 추가를 검토합니다."
        if ls == "Sportive" and IS_TS:
            plan = "DNA 정의가 얇아 점검하지 않습니다. 시장 추가 3개(기본 기장 그래픽 티)는 시장 근거로만 정했습니다."
    else:
        plan = (f"모델은 빼지 않고, 기능 없는 {_SN.plan} 모델 {len(G['dna_sum']['no_function'])}개에 Cool Touch를 더할지 결정 3에서 정합니다(DNA와 판매가 어긋남)." if IS_TS
                else (f"{_SN.plan} {ITEM} 모델 중 기능 없는 모델은 없습니다." if _SN.fw and not G['dna_sum']['no_function'] else f"기능 없는 {_SN.plan} {ITEM} 모델 {len(G['dna_sum']['no_function'])}개는 빼지 않고, 기능 소재 적용은 {_SN.chk1} 판매율을 보고 정합니다."))   # 12/22 FW: 0개 문장
    dfit.append({"axis": t, "dna_says": says, "sales_shows": shows, "plan_27f": plan, "evidence": []})
a["directions"]["dna_fit"] = dfit

# R78 맨 위 요약 줄 중 구성 숫자가 든 줄은 새 판 줄로
a["summary"] = [{"text": headline_lines[0], "strength": "강", "evidence": []}] + [s for s in a["summary"] if not re.search(fr"{_SN.plan}|{_SN.base} RAW|제외|신규", s.get("text", ""))]

# ---------- 공통 틀 글 ----------
l = copy.deepcopy(L)
l["category"]["head"] = headline_lines[0]
l["category"]["desc"] = " ".join(x.lstrip("· ") for x in headline_lines[1:])
l["category"]["grow"] = [{"cell": f"{g['title']}({g['region'] or '전체'})", "fact": g["why"]["text"], "how": g["qty"]["text"], "act": ["발주 증가"]} for g in top3] + \
    [{"cell": f"{x['lifestyle']} × {x['fit']}", "fact": "시장 근거: " + " ".join(x["_reason"]), "how": f"{x['_name']} {x['n']}개를 시험 물량(모델당 한국 {n0((x['trial'].get('KOR') or {}).get('per_model'))}pcs · 중국 {n0((x['trial'].get('CHN') or {}).get('per_model'))}pcs)으로 추가합니다.", "act": ["모델 추가"]} for x in G["adds"]]
l["category"]["fix"] = [] if not (IS_TS or fg) else [{"cell": "Street 앞판 중형 그래픽", "fact": f"{_SN.sales} 판매율 {EV['Street Front Graphic·중형']['st']}%로 나머지 Street {EV['Street 그 밖']['st']}%보다 낮았습니다",
                         "fix": f"{_SN.plan} 해당 모델 {len(fg)}개의 그래픽을 등판·작은 로고·자수로 바꿉니다.", "then": f"{_SN.chk1} Street 판매율로 확인합니다."}]
l["category"]["path"] = f"{_SN.plan}는 {_SN.base_ord} 모델 {len(M27)}개에서 {N28}개로 구성합니다. 2027년 1월 리드타임 주수를 확인해 시험 물량을 다시 계산하고, {_SN.chk1} 판매율을 점검한 뒤 {_SN.conf_m}에 {_SN.plan} 발주 물량을 확정합니다."
l["plan"] = [
    {"k": "①", "head": (f"라이프스타일별 구성 — 판매율이 두 해 모두 높은 조합을 키우고 시장 빈칸을 채우기 때문에, {_SN.plan} 모델은 {len(M27)}개에서 {N28}개가 됩니다" if _SN.it28 not in ("SWT", "TO", "PQ") else   # 12/21 SWT·TO·PQ 부터 금지어(키우고) 뺀 문장 — 다른 품목은 재실행 때 함께 바꿀 것
             f"라이프스타일별 구성 — {_SN.base_ord} 모델을 모두 유지하고 시장에 많은데 MLB에 없던 구성을 더하기 때문에, {_SN.plan} {IKO} 모델 수는 {len(M27)}개에서 {N28}개로 늘어납니다"),
     "desc": " ".join(f"{ls} {lsd[ls]['models_base']}개에서 {lsd[ls]['models_to']}개." for ls in LS_ORDER), "points": []},
    {"k": "②", "head": f"라벨 조합별 구성 — 시장 추가 {len(adds)}개는 모두 " + "·".join(dict.fromkeys(x["fit"] for x in G["adds"])) + " 칸에 들어갑니다",
     "desc": "; ".join(f"{x['lifestyle']} × {x['fit']} {x['_name']} {x['n']}개" for x in G["adds"]) + ".", "points": []},
]
_dh = (f"{_SN.sales} Street 앞판 중형 그래픽 모델의 판매율이 {EV['Street Front Graphic·중형']['st']}%로 나머지 Street 모델 {EV['Street 그 밖']['st']}%보다 낮았기 때문에, DNA 기준과 다른 사양의 모델 {dmod_n}개는 사양을 바꿉니다"
       if fg and (EV.get('Street Front Graphic·중형') or {}).get('st') is not None and (EV.get('Street 그 밖') or {}).get('st') is not None and EV['Street Front Graphic·중형']['st'] < EV['Street 그 밖']['st']
       else f"{_SN.plan} 모델 중 {dmod_n}개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에, 이 모델들의 사양을 바꿉니다")
if ITEM in ("DR", "WS") and dmod_n == 0:   # 12/21 셔츠류: 바꿀 모델이 0개일 때
    _dh = (f"{_SN.plan}에 유지하는 {_SN.base} 모델은 사양을 바로 바꾸지 않고, DNA 기준과 다른 늘림 모델 {len(dna_watch)}개는 {_SN.base} 판매율을 보고 정합니다"
           if dna_watch else f"{_SN.plan}에 유지하는 {_SN.base} 모델은 모두 라이프스타일 DNA 기준에 맞아 사양을 바꾸지 않습니다")
l["dna"] = [{"k": "①", "head": _dh, "desc": " ".join(f"{t}: {shows}." for t, ls, says, shows in DEF), "points": []}] if not IS_TS else [{"k": "①", "head": f"{_SN.sales} 판매가 DNA 방향과 같은 곳은 Oldmoney 조직감({EV['Oldmoney 조직감']['st']}%)과 Wellness Slim({EV['Wellness Slim']['st']}%)이고, 어긋나는 곳은 기능성이라서 기능은 결정 칸에 올립니다",
             "desc": " ".join(f"{t}: {shows}." for t, ls, says, shows in DEF), "points": []}]
for c_ in l["sales"]:
    c_["desc"] = re.sub(fr"\s*{_SN.plan}[^.]*\.", "", c_["desc"])
    c_["head"] = re.sub(fr"[,，]\s*{_SN.plan}[^,]*$", "", c_["head"])

# ---------- 물량 ----------
life = {}
for ls in LS_ORDER:
    ks = [k for k in cell if k[0] == ls]
    life[ls] = {"cells": {k[1]: {**{r: float(cell[k][r]) for r in ("KOR", "CHN") if cell[k][r]},
                                 "calc": {r: {"how": f"새 판: 모델별 {_SN.plan} 물량 합({_SN.base_ord} × {_SN.sales}·{_SN.ly} 판정) + 시장 추가 시험 물량", "vol": float(cell[k][r]),
                                              "ord27": float(sum((M27[c].get("ord_kor" if r == "KOR" else "ord_chn") or 0) for c in cell[k]["models"]))} for r in ("KOR", "CHN")}}
                         for k in ks},
                "KOR": float(sum(cell[k]["KOR"] for k in ks)), "CHN": float(sum(cell[k]["CHN"] for k in ks))}
kc = TOT["KOR"] + TOT["CHN"]
_vp = lambda x, base: round((x / base - 1) * 100, 1) if base else 0.0   # 12/21 RS: 27S 중국 발주 0 → 0으로 나누기 방지(발주가 있는 품목은 값 그대로)
for ls in LS_ORDER:
    if _SN.fw and ITEM in ("WS", "DR", "TR", "DV", "PD", "FD", "HD", "MT", "SWT", "TS", "PT", "WP", "SK", "DP", "JP", "WJ", "DK") and not kc:   # 12/21 DV·PD·FD·HD·MT·SWT·TS도 같음 ·   # 12/21 FW WS·DR·TR: 27F 선발주 0 → 물량 비중 0(나눗셈 0 방지, 다른 품목 그대로)
        life[ls]["share_kc"] = 0.0
        continue
    life[ls]["share_kc"] = round((life[ls]["KOR"] + life[ls]["CHN"]) * 100 / kc, 1)
life["_plan"] = {"KOR": float(TOT["KOR"]), "CHN": float(TOT["CHN"]), "ETC": float(ETC), "total": float(TOTAL),
                 "etc_rule": f"동남아 등 = 동남아 기준 물량 × (한국+중국 {_SN.plan} 물량 ÷ 한국+중국 {_SN.base_ord})",
                 "vs_base_pct": {"KOR": _vp(TOT["KOR"], BO["KOR"]), "CHN": _vp(TOT["CHN"], BO["CHN"]),
                                 "ETC": _vp(ETC, BO["ETC"]), "total": _vp(TOTAL, BO["total"])},
                 "formula": f"모델별: {_SN.base_ord} × {_SN.sales}·{_SN.ly} 판매율 판정(늘림·지역 이동·{_SN.base}대로·제외) + 시장 추가 모델 시험 물량(가까운 {_SN.sales} 모델 판매 ÷ 판매 주수 × 리드타임 {LEAD}주)"}
alloc = {"life": life, "cells_to": pt["cells"], "dec": {}}

for sub, obj in (("analysis", a), ("layout", l), ("alloc", alloc)):
    (OUT / sub).mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(OUT / sub / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("models", len(M27), "->", N28, "base", len(base28), "adds", len(adds), "| KOR", TOT["KOR"], "CHN", TOT["CHN"], "ETC", ETC, "TOTAL", TOTAL)
print({ls: (lsd[ls]["models_base"], lsd[ls]["models_to"]) for ls in LS_ORDER}, "dna_mod", len(dna_mod), "watch", len(dna_watch), "mods", len(mods))

# ---------- R78 공통 틀 화면 글(ui.v47) ----------
lg = {(x["mlb_lifestyle"], x["axis"], x["value"]): x for x in G["ls_gaps"]}
def _reason(ls):
    d = lsd[ls]
    st = (f"{_SN.sales} {ls} 판매율 {SC[ls]['st_cy']}%, {ITEM} 전체 {G['avg_st26']}%" if ls in SC and SC[ls].get('st_cy') is not None else None)
    if d["add"]:
        r = "시장에 많은데 MLB " + ls + "에 없던 " + ", ".join(AN(a_) for a_ in d["add"]) + " 구성이 있기 때문에"
    elif d["cut"]:
        r = f"판매율이 낮은 조합에만 해당하는 {_SN.base} {ls} 모델 {len(d['cut'])}개가 있기 때문에"
    elif d["grow"]:
        r = f"판매율이 두 해 모두 높은 사양의 {_SN.base} {ls} 모델 {len(d['grow'])}개가 있기 때문에"
    else:
        r = f"{_SN.base} {ls} 모델을 빼거나 더할 판매·시장 근거가 없기 때문에"
    return r + (f"({st})" if st else "")
REASON = {ls: _reason(ls) for ls in LS_ORDER} if not IS_TS else {
    "Street": f"{_SN.sales} Street 판매율 {SC['Street']['st_cy']}%가 TS 전체 {G['avg_st26']}%보다 낮고, 그중 앞판 중형 그래픽 모델의 판매율은 {EV['Street Front Graphic·중형']['st']}%로 더 낮았기 때문에",
    "Sportive": (lambda x: f"경쟁사 Sportive 상품의 {x['mkt']}%가 그래픽 티인데 MLB Sportive {_SN.plan} 기본 구성에는 그래픽 티가 한 개도 없었기 때문에")(lg[("Sportive", "design", "Graphic Tee")]),
    "Wellness": (lambda x: f"경쟁사 Wellness 상품의 {x['mkt']}%가 기본 기장인데 MLB Wellness {_SN.plan} 기본 구성에서 기본 기장 모델 비중은 {x['mlb28']}%였기 때문에")(lg[("Wellness", "len", "숏(엉덩이)")]),
    "Oldmoney": f"Oldmoney 판매율이 {_SN.sales} {SC['Oldmoney']['st_cy']}%·{_SN.ly} 마감 {SC['Oldmoney']['ly_close_st']}%로 라이프스타일 중 가장 높았기 때문에",
}


def life_head(ls):
    d = lsd[ls]
    verb = "늘리고" if d["models_to"] > d["models_base"] else ("줄이고" if d["models_to"] < d["models_base"] else "유지하고")
    tail = []
    if d["grow"]:
        tail.append(f"판매율이 두 해 모두 높았던 사양의 모델 {len(d['grow'])}개는 {GROW_V}" if not IS_TS else f"판매율이 두 해 모두 높았던 조합의 모델 {len(d['grow'])}개는 물량을 늘립니다")
    if d["add"]:
        tail.append("시장에 많은데 MLB에 없던 " + "와 ".join(f"{AN(a)} {a['n']}개" for a in d["add"]) + "를 시험 물량으로 더합니다")
    if d["dna"]:
        tail.append(f"DNA 기준과 다른 모델 {len(d['dna'])}개는 사양을 바꿉니다")
    head = f"{REASON[ls]} {ls} 모델은 {_SN.base_ord} {d['models_base']}개에서 {d['models_to']}개로 {verb[:-2]}입니다." if False else f"{REASON[ls]}, {ls} 모델 수를 {_SN.base_ord} {d['models_base']}개에서 {d['models_to']}개로 {dict(늘리고='늘립니다', 줄이고='줄입니다', 유지하고='유지합니다')[verb]}."
    return head + "".join(f" {t}." for t in tail)


v = l["ui"]["v47"]
for ls in LS_ORDER:
    v["life"].setdefault(ls, {})["head"] = life_head(ls)
v["focus"] = {"as_of": v["focus"].get("as_of"), "decision": headline_lines[0], "basis": headline_lines[1].lstrip("· ")}
for m in v["market"]:
    m["so"] = f"{_SN.plan} 구성 반영은 PART 04의 시장 추가 묶음과 매트릭스에 있습니다."
v["c1"][0]["so"] = (f"모델은 {_SN.base_ord} {len(M27)}개에서 {N28}개로 구성합니다(판정 모델 {len(base28) + len(cut)}개 중 {len(base28)}개 유지, 시장 추가 {len(adds)}개). "
                    f"물량은 {n0(TOTAL)}pcs로 {_SN.base_ord} {n0(BO['total'])}pcs보다 {abs(life['_plan']['vs_base_pct']['total'])}% {'적습니다' if TOTAL < BO['total'] else '많습니다'}.")
for x in v["c1"][1:]:
    if re.search(fr"{_SN.plan}|{_SN.base} RAW|신규|제외", x.get("so", "")):
        ls = next((k for k in LS_ORDER if k in x["so"][:20]), None)
        x["so"] = life_head(ls) if ls else f"{_SN.plan} 구성은 맨 위 결론과 PART 04에 있습니다."
for k_, x in v["labels"].items():
    if " × " not in k_ or k_.split(" × ", 1)[0] not in LS_ORDER:   # 라이프스타일 × 핏 칸이 아닌 라벨 카드
        x["so"] = f"{_SN.plan} 구성은 맨 위 결론과 PART 04에 있습니다."
        continue
    ls, rest = k_.split(" × ", 1)
    fit = rest.split(" (")[0]
    c_ = cell.get((ls, fit))
    if c_:
        x["so"] = (f"{_SN.plan} {ls} × {fit} 모델은 {len(c_['models']) + c_['add']}개({_SN.base_ord} 모델 중 유지 {len(c_['models'])}개"
                   + (f", 시장 추가 {c_['add']}개" if c_["add"] else "") + f")이고, 물량은 한국 {n0(c_['KOR'])}pcs · 중국 {n0(c_['CHN'])}pcs입니다.")
    else:
        x["so"] = f"{_SN.plan} {ls} × {fit} 모델은 0개입니다({_SN.base_ord} 모델을 모두 뺐습니다)."
if _SN.it28 == "WP" or _SN.fw:   # 12/21 WP·FW: 옛 라운드 ui.keys(사진 붙은 핵심 판단 1개)가 남아 build_site 사진 붙이기에서 오류가 난다 → 새 판에선 비운다
    l["ui"]["keys"] = []
l["keys"] = [] if not IS_TS else [
    {"find": "시장 추가: " + " / ".join(G["adds"][0]["_reason"][:2]) + ".", "propose": f"{G['adds'][0]['lifestyle']} × {G['adds'][0]['fit']} {G['adds'][0]['_name']} {G['adds'][0]['n']}개를 시험 물량으로 추가합니다. 시장 추가는 모두 {len(adds)}개입니다.", "state": "지금 결정", "ev": "c5", "dec": "D5"},
    {"find": f"{_SN.sales} Street 앞판 중형 그래픽 모델 판매율은 {EV['Street Front Graphic·중형']['st']}%로 나머지 Street {EV['Street 그 밖']['st']}%보다 낮았습니다.", "propose": f"{_SN.plan} Street 앞판 중형 그래픽 모델 {len(fg)}개를 등판·작은 로고·자수로 바꿉니다(DNA ④ 그래픽은 몸의 볼륨 안에서).", "state": "지금 결정", "ev": "c5", "dec": "D3"},
    {"find": f"{_SN.sales} 기능 없는 모델 판매율 {EV['기능 없음']['st']}%가 기능 있는 모델 {EV['기능 있음']['st']}%보다 높아 DNA(기능성 없는 티 축소)와 어긋납니다.", "propose": f"기능 없는 {_SN.plan} 모델 {len(G['dna_sum']['no_function'])}개는 빼지 않고 Cool Touch 추가를 정합니다.", "state": "확인 후 확정", "ev": "c5", "dec": "D3"},
]
if not IS_TS:
    if G["adds"]:
        l["keys"].append({"find": "시장 추가: " + " / ".join(G["adds"][0]["_reason"][:2]), "propose": f"{G['adds'][0]['lifestyle']} × {G['adds'][0]['fit']} {G['adds'][0]['_name']} {G['adds'][0]['n']}개를 시험 물량으로 추가합니다. 시장 추가는 모두 {len(adds)}개입니다.", "state": "지금 결정", "ev": "c5", "dec": ""})
    if grow:
        l["keys"].append({"find": f"{_SN.sales}·{_SN.ly} 판매율이 두 해 모두 높은 조합에 해당하는 {_SN.base} {ITEM} 모델이 {len(grow)}개입니다.", "propose": ((f"이 모델 {len(grow)}개를 {_SN.plan} 본발주 우선 후보로 둡니다. {_SN.base_ord}가 아직 없어 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if _NOPRE_FW else f"이 모델 {len(grow)}개를 {_SN.plan} 본발주 우선 후보로 둡니다. 옮겨 올 물량이 없어 지금 물량은 {_SN.base_ord}와 같습니다.") if _SN.fw and not UPQ else f"이 모델 {len(grow)}개의 {_SN.plan} 물량을 늘립니다."), "state": "지금 결정", "ev": "c5", "dec": ""})
if _SN.fw:   # 12/21 FW: 옛 FW 원고의 "27FW 방향 n가지"(Wellness 25→19개·Oldmoney 13→7개 등)는 새 판(RAW 81개 유지)과 어긋나 화면에서 뺀다
    (l["ui"].get("v47") or {})["dirs"] = []
json.dump(l, open(OUT / "layout" / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ui.v47 rewritten")

# ---------- R78 28S 계획 문장 정리(손으로 바꾼 항목 밖) ----------
PLAN_RE = re.compile(fr"({_SN.plan}|{_SN.base} RAW|제안안|제안 구성).{{0,90}}?(\d+개|pcs|늘립|줄입|추가|제외|둡니다|냅니다|유지합|정합니다|씁니다|적습|많습)|신규 추가|신규 \d+개|122개|3,569,523|220,025|228,213|213,225|1,032,901|9,551|54개로|63개에서 54|14개에서 15|13개 제외|제외 모델 수|\+1\.9%|1\.9% (늘|많)|래글런[^.]{{0,40}}(시험|한정|입고|넣|신규|추가|견본)|신규|1개 시험|늘립니다|줄입니다|대로 둡니다|159,800|2,633,619|물량 증감\(pcs\)은 [A-Z]")
if _SN.it28 == "WP" or _SN.fw:   # 12/21 WP·FW: 옛 판 AI 판단의 "권고안·공격안(51개안)" 문장이 남아 새 판 구성과 어긋남 → 같은 방식으로 지운다
    PLAN_RE = re.compile(PLAN_RE.pattern + "|공격안|권고안")
if _SN.fw and ITEM == "TR":   # 12/21 TR FW: 옛 원고는 "27F 제안·27F 한국 물량·8월 5일 출시·제외 후보 12개"처럼 27FW 대신 27F로 옛 구성안(29개안)을 써서 위 식에 안 걸린다 → 그 문장도 지운다(다른 품목 그대로)
    PLAN_RE = re.compile(PLAN_RE.pattern + r"|27F 제안|27F (한국|중국) 물량|8월 5일|제외 후보|189,209|27,052|새 여성 Semi Over|먼저 출시합니다|먼저 냅니다|한국에만 출시|하나만 (냅니다|한국에)|27F에는 이 가격대|판매 극대화 계산식|29개 중")
if _SN.fw:   # 12/22 FW 공통: 옛 원고가 27FW 대신 "27F"로 쓴 옛 구성안 문장("27F 제안"·"27F 물량(권고)"·"27F 한국 물량"·"제외 후보 n개")도 지운다(TR 전용이던 규칙을 FW 전체로)
    PLAN_RE = re.compile(PLAN_RE.pattern + fr"|{_SN.base} 제안|{_SN.base} 물량\(권고\)|{_SN.base} 권고|{_SN.base} (한국|중국) 물량|{_SN.base} 물량\(계산식\)|제외 후보 \d+개|권고 물량")
# 12/22 FW: AI 판단 카드의 '그래서'는 원고 insight_so(새 판 문장)로 먼저 바꾸고 지우기 대상에서 뺀다 — 옛 '그래서'의 구성안 숫자 때문에 카드 전체가 빠지던 원인(SWT I2~I4·DR I3 등)
if _SN.acc_group == "SHOES":   # 12/22 신발: 옛 원고의 묶은 하위 카테고리 절(다른 시즌 옛 이니셜 숫자·코드 노출)은 새 판에 쓰지 않는다(신발 담당)
    a.pop("sub_sections", None)
if _SN.fw or _SN.acc_group == "SHOES":   # 12/22 신발 28S도(신발 담당)
    _iso0 = N.get("insight_so") or {}
    _idn0 = {}
    for _x in a.get("insights") or []:
        _idn0[_x.get("id")] = _idn0.get(_x.get("id"), 0) + 1
        _k0 = _x.get("id") if _idn0[_x.get("id")] == 1 else f"{_x.get('id')}#{_idn0[_x.get('id')]}"
        if _k0 in _iso0:
            _x["conclusion"] = _iso0[_k0]["text"]
            _x["_so_new"] = True
KEEP_A = {"headline", "r79_headline", "verdict.do", "plan_top.headline", "plan_top.lifestyles", "plan_top.cells", "plan_top.new", "plan_top.insights_top",
          "plan_top.risks", "plan_top.action_plan", "plan_top.category.why", "bridge", "decisions", "directions.dna_fit", "summary", "strategy.lines.plan", "strategy.lines.dna"}
KEEP_L = {"category", "plan", "dna", "keys", "ui.v47.life", "ui.v47.focus", "ui.v47.c1", "ui.v47.labels"}
PTR = f"{_SN.plan} 구성과 물량은 맨 위 결론과 PART 04에 있습니다."
sent_split = re.compile(r"(?<=다\.)\s+|(?<=다)\s*(?=·)")
stat = Counter()


def scrub(x, path, keep):
    if any(path == k or path.startswith(k + ".") for k in keep):
        return x
    if isinstance(x, dict) and x.get("_so_new"):   # 12/22 FW: 새 판 '그래서'가 든 AI 판단 카드는 그 칸을 지우지 않는다
        return {k: (v if k == "conclusion" else scrub(v, f"{path}.{k}" if path else k, keep)) for k, v in x.items()}
    if isinstance(x, dict):
        return {k: scrub(v, f"{path}.{k}" if path else k, keep) for k, v in x.items()}
    if isinstance(x, list):
        return [scrub(v, path, keep) for v in x]
    if isinstance(x, str) and PLAN_RE.search(x):
        ss = [s_ for s_ in re.split(r"(?<=다\.)\s+", x)]
        kept = [s_ for s_ in ss if not PLAN_RE.search(s_)]
        stat[path.split(".")[0]] += len(ss) - len(kept)
        return " ".join(kept) if kept else PTR
    return x


a = scrub(a, "", KEEP_A)
l = scrub(l, "", KEEP_L)
l["ui"]["v47"]["c1"][1:] = scrub(l["ui"]["v47"]["c1"][1:], "c1x", set())


def dedup(x, key=""):
    if isinstance(x, dict):
        return {k: dedup(v, k) for k, v in x.items()}
    if isinstance(x, list):
        y = [dedup(v, key) for v in x if v != PTR and not (key not in ("bands", "rows", "market", "c1", "kr_cn") and isinstance(v, dict) and PTR in v.values())]
        return y if y or not x else [PTR]
    return x


a, l = dedup(a), dedup(l)
for ln_ in a["strategy"].get("lines") or []:
    if not isinstance(ln_, dict):   # 12/22 모자: 옛 HAT_28S 원고는 글자 항목이 섞여 있다
        continue
    ln_["trace"] = [t for t in ln_.get("trace") or [] if not re.search(r"3개에서 4개로|모델 7개를 제외|늘리는 데 반영", str(t))]
for it in (a.get("directions") or {}).get("items") or []:
    if isinstance(it, dict) and re.search(r"개에서 \d+개로", it.get("title", "")):
        it["title"] = re.sub(r" 모델을 \d+개에서 \d+개로", "", it["title"])
for ln_ in a["strategy"].get("lines") or []:
    if not isinstance(ln_, dict):   # 12/22 모자: dedup이 줄을 모두 지우면 안내 문장 한 줄(PTR)만 남는다
        continue
    for k_, v_ in list((ln_.get("plan") or {}).items()):
        if isinstance(v_, str) and re.search(r"래글런|신규", v_):
            ln_["plan"][k_] = " ".join(x for x in re.split(r"(?<=다\.)\s+", v_.replace("하고, 래글런은", "합니다. 래글런은")) if not re.search("래글런|신규", x))
for x in a["strategy"].get("portfolio") or []:
    if isinstance(x, dict):
        x["add_names"] = []
for m in l["ui"]["v47"]["market"]:
    m["so"] = f"{_SN.plan} 구성 반영은 PART 04의 시장 추가 묶음과 매트릭스에 있습니다."
U = l.setdefault("ui", {})
U.setdefault("parts", {})["plan"] = f"{_SN.plan} 구성은 세 단계로 짰습니다. 우리 판매·수주에서 유지하고 늘릴 모델을 고르고, 시장에 많은데 MLB에 없던 구성을 더한 뒤, DNA 기준에 맞춰 사양을 바꿉니다."
U["parts"]["dna"] = f"라이프스타일 정의를 {ITEM} 라벨 기준으로 옮겨 {_SN.plan} 모델을 하나씩 점검했습니다."
dnaU = U.setdefault("dna", {})
dnaU["adopt"] = [f"Street 앞판 중형 그래픽 모델 {len(fg)}개는 등판 그래픽·작은 로고·자수로 바꿉니다({_SN.sales} 판매율 {EV['Street Front Graphic·중형']['st']}%, 나머지 Street {EV['Street 그 밖']['st']}%).",
                 f"Oldmoney 시장 추가 3개는 톤온톤 Jacquard로 냅니다({_SN.sales} Oldmoney 조직감 모델 판매율 {EV['Oldmoney 조직감']['st']}%)."]
if not IS_TS:
    dnaU["adopt"] = ([f"Street 앞판 중형 그래픽 모델 {len(fg)}개는 등판 그래픽·작은 로고·자수로 바꿉니다."] if fg else []) + [f"DNA 기준과 다른 사양의 {_SN.plan} {ITEM} 모델은 {dmod_n}개입니다." if dmod_n or ITEM not in ("DR", "WS") else (f"DNA 기준과 다른 {_SN.plan} {ITEM} 모델은 늘림 모델 {len(dna_watch)}개이고, 사양 변경은 {_SN.base} 판매율을 보고 정합니다." if dna_watch else f"{_SN.plan} {ITEM} 모델은 모두 DNA 기준에 맞습니다.")]
dnaU["adjust"] = [] if not IS_TS else [f"DNA는 기능성 없는 티를 줄이라고 하지만 {_SN.sales} 기능 없는 모델 판매율 {EV['기능 없음']['st']}%가 기능 있는 모델 {EV['기능 있음']['st']}%보다 높아, 모델은 빼지 않고 Cool Touch 추가를 결정 3에서 정합니다."]
for k_ in a.get("kpis") or []:
    if isinstance(k_, dict) and (k_.get("label", "").startswith(f"{_SN.plan} 제안 물량") or (not IS_TS and k_.get("label", "").startswith(f"{_SN.plan}") and "물량" in k_.get("label", ""))):
        k_["value"] = f"{n0(TOTAL)}pcs"; k_["sub"] = f"{_SN.base_ord} 대비 {life['_plan']['vs_base_pct']['total']:+.1f}%"
if _SN.fw:   # 12/22 FW 공통: 옛 원고 KPI의 옛 구성안 물량("27F 물량(계산식)"·"27F 권고 물량")을 새 판 값으로(화면에서 숨겨진 KPI도 데이터에 남지 않게)
    for k_ in a.get("kpis") or []:
        lb_ = k_.get("label", "") if isinstance(k_, dict) else ""
        if "물량" in lb_ and "판매량" not in lb_ and (lb_.startswith(_SN.base) or "권고" in lb_ or "계산식" in lb_):
            k_["label"] = f"{_SN.plan} 물량"
            if _NOPRE_FW:
                k_["value"], k_["sub"] = "본발주 때 결정", f"{_SN.base_ord} 없음 · {_SN.chk1} 판매율로 결정"
            else:
                k_["value"], k_["sub"] = f"{n0(TOTAL)}pcs", f"{_SN.base_ord} 대비 {life['_plan']['vs_base_pct']['total']:+.1f}%"
            k_["evidence"] = []
a["plan_top"]["category"]["kr_cn"] = [dict(x, so=PTR, so_s="PART 04") for x in a["plan_top"]["category"].get("kr_cn") or []]
for sub, obj in (("analysis", a), ("layout", l)):
    json.dump(obj, open(OUT / sub / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("scrubbed sentences", dict(stat))

# ---------- PART 타일(parts.*) 새 판 문장 ----------
ls_line = ", ".join(f"{ls} {lsd[ls]['models_base']}개에서 {lsd[ls]['models_to']}개로" for ls in LS_ORDER)
P_ = a.setdefault("parts", {})
P_.setdefault("line", {})["conclusion"] = f"{_SN.plan} 라이프스타일별 모델 수는 {_SN.base_ord} 대비 {ls_line} 바꿉니다."
if ITEM == "DP" or _SN.fw:   # 12/22 FW 공통도 · 12/21 DP: 'Street 21개에서 21개로'처럼 같은 수를 바꾼다고 쓰지 않는다 — 같은 라이프스타일과 바뀐 라이프스타일을 나눠 쓴다(다른 품목은 그대로)
    _same = [f"{ls} {lsd[ls]['models_to']}개" for ls in LS_ORDER if lsd[ls]["models_base"] == lsd[ls]["models_to"]]
    _chg = [f"{ls} 모델은 {lsd[ls]['models_base']}개에서 {lsd[ls]['models_to']}개로 {'늘립니다' if lsd[ls]['models_to'] > lsd[ls]['models_base'] else '줄입니다'}." for ls in LS_ORDER if lsd[ls]["models_base"] != lsd[ls]["models_to"]]
    _bw = f"{_SN.base} RAW" if _SN.fw else _SN.base_ord   # 12/22 FW: 모델 수 비교 기준은 27F RAW
    P_["line"]["conclusion"] = f"{_SN.plan} " + (f"{'와 '.join(_same)}는 {_bw}와 모델 수가 같고, " if _same else "") + " ".join(_chg) if _chg else f"{_SN.plan} 라이프스타일별 모델 수는 {', '.join(_same)}로 {_bw}와 같습니다."
P_.setdefault("plan", {})["conclusion"] = f"{_SN.plan} {ITEM}{ITOP} {_SN.base_ord} 모델 {len(M27)}개 중 {len(base28)}개를 유지하고 시장 추가 모델 {len(adds)}개를 더해 {N28}개로 구성합니다. 물량은 {n0(TOTAL)}pcs입니다."
P_["plan"]["strategy"] = [_FW_NOGROW if (NOGROW and _SN.fw) else f"우리 판매·수주에서는 판매율이 두 해 모두 높았던 사양의 {_SN.base} 모델이 없어, {_SN.base_ord} 모델의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다." if NOGROW else f"우리 판매·수주에서 판매율이 두 해 모두 높았던 조합의 모델 {len(grow)}개는 물량을 늘립니다." if IS_TS else f"우리 판매·수주에서 판매율이 두 해 모두 높았던 사양의 모델 {len(grow)}개는 {GROW_V}.",
                          (f"시장에 많은데 MLB에 없던 구성은 라이프스타일별로 한 묶음씩(Street는 WOMEN'S와 UNISEX로 나눠) {len(G['adds'])}묶음, 모두 {len(adds)}개를 시험 물량으로 더합니다." if IS_TS
                           else f"시장에 많은데 MLB에 없던 구성은 {len(G['adds'])}묶음({', '.join(x['lifestyle'] for x in G['adds'])}), 모두 {len(adds)}개를 시험 물량으로 더합니다."),
                          (f"DNA 기준과 다른 모델 {dmod_n}개는 사양을 바꿉니다." if dmod_n or ITEM not in ("DR", "WS") else f"{_SN.plan}에 유지하는 {_SN.base} 모델 중 사양을 바꾸는 모델은 없습니다.")]
P_.setdefault("dna", {})["strategy"] = l["ui"]["dna"]["adopt"] + l["ui"]["dna"]["adjust"]
P_.setdefault("sales", {})["strategy"] = [P_["plan"]["strategy"][0]]
_og = sorted(G["overall_gaps"], key=lambda x: -x["gap"])
_lbl = lambda x: f"{AX_KO.get(x['axis'], {}).get(x['value'], x['value'])}({ {'fit': '핏', 'len': '기장', 'mat': '조직', 'design': '디자인', 'pattern': '패턴', 'color': '컬러'}.get(x['axis'], x['axis'])})"
P_.setdefault("market", {})["conclusion"] = (f"경쟁사·인스타·RED에 많은데 MLB {_SN.plan} 기본 구성에 적은 것은 {', '.join(_lbl(x) for x in _og[:3])}입니다." if _og else f"시장과 MLB {_SN.plan} 기본 구성의 차이가 기준(10%p)을 넘는 라벨은 없습니다.") if not IS_TS else f"경쟁사·인스타·RED에 많은데 MLB {_SN.plan} 기본 구성에 적은 것은 레귤러 핏, classic 티, 레터링 패턴이고, MLB가 시장보다 많은 것은 Baby Tee형, 그래픽 프린트, 여유 핏입니다."
if _SN.fw:   # 12/21 FW: 옛 원고의 중량 라인 카드(strategy.lines: Standard 23→14개 등)·방향 항목(directions.items)도 옛 구성안이라 뺀다
    if isinstance(a.get("strategy"), dict):
        a["strategy"]["lines"] = []
    if isinstance(a.get("directions"), dict):
        a["directions"]["items"] = []
        a["directions"]["cross_checks"] = []
if _SN.fw and isinstance(a.get("data_gaps"), list):   # 12/21 FW: 옛 FW 원고의 "발주 아직 없음·26F 입고 출발"·"빼기 n개"는 새 판(선발주 기준·제외 0)과 어긋나 뺀다
    a["data_gaps"] = [(re.sub(r"\s*빼기 \d+개도 모델 하나하나로는 반반이라 'MD 확인 후보'로 씁니다\.", "", g) if isinstance(g, str) else g) for g in a["data_gaps"]
                      if not (isinstance(g, str) and ("발주는 아직 넣지 않았" in g or "입고에서 출발합니다" in g))]
if _SN.fw:   # 12/21 FW: AI 판단 카드의 "그래서"(conclusion)는 원고 insight_so 문장으로 바꾸고(옛 구성안 숫자 제거), 옛 문장의 명확성 금지 표현은 원고 fw_fix 표로 고친다
    _iso = N.get("insight_so") or {}
    _idn = {}
    for _x in a.get("insights") or []:
        if _x.get("id") in _iso:
            _x["conclusion"] = _iso[_x["id"]]["text"]
        if ITEM == "PT":   # 12/21 PT FW: 옛 원고 AI 판단 카드에 id I4가 두 번 있어, 두 번째 카드는 원고 키 'I4#2'로 바꾼다(다른 품목 그대로)
            _idn[_x.get("id")] = _idn.get(_x.get("id"), 0) + 1
            if _idn[_x.get("id")] > 1 and f"{_x.get('id')}#{_idn[_x.get('id')]}" in _iso:
                _x["conclusion"] = _iso[f"{_x.get('id')}#{_idn[_x.get('id')]}"]["text"]
    _fx = N.get("fw_fix") or []
    def _fxs(s):
        for _o, _n in _fx:
            s = s.replace(_o, _n)
        return s
    def _fxw(o):   # 제자리에서 바꾼다(앞에서 잡아 둔 하위 객체 참조가 그대로 이어지게)
        it = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()
        for k, v in list(it):
            if isinstance(v, str):
                o[k] = _fxs(v)
            else:
                _fxw(v)
    if _fx:
        _fxw(a)
    # 12/22 FW 공통: 화면에 남은 AI 판단 카드를 보이는 순서대로 I1부터 다시 번호를 매기고(빠진 번호 없음), 결정·전략의 'AI 판단 In' 참조도 같이 바꾼다
    _ren = {}
    for _i, _x in enumerate(a.get("insights") or [], 1):
        _x.pop("_so_new", None)
        if re.fullmatch(r"I\d+", str(_x.get("id"))) and _x["id"] not in _ren:
            _ren[_x["id"]] = f"I{_i}"
            _x["id"] = f"I{_i}"
        elif re.fullmatch(r"I\d+", str(_x.get("id"))):
            _x["id"] = f"I{_i}"
    def _rref(o):
        it = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()
        for k, v in list(it):
            if isinstance(v, str) and "I" in v and not (isinstance(o, dict) and k == "id"):
                o[k] = re.sub(r"(AI 판단 |\(|^)I(\d+)(?=\s*[·)]|$)", lambda m: (m.group(1) + _ren["I" + m.group(2)]) if ("I" + m.group(2)) in _ren else m.group(1).rstrip(), v)   # 빠진 카드 참조는 번호를 지움
            elif not isinstance(v, str):
                _rref(v)
    _rref({k: v for k, v in a.items() if k != "insights"})
if _SN.fw and ITEM == "MT":   # 12/21 MT FW: 옛 원고 KPI 칸(전체·지역 판매율·Graphics) 값이 지난 주 숫자라 지금 팩 값으로 바꾼다(다른 품목 그대로)
    _sm = P["internal"]["summary"]
    _ax = {r["value"]: r for x_ in P["internal"]["axes"] if x_.get("key") == "GRAPHIC" for r in x_["rows"]}
    _rg = P["internal"]["scale"]["category"]["regions"]
    _kv = {"26F 전체 판매율(12/20)": f"{_sm['TTL']['cy']['st']}%", "전체 판매율(12/20 누적)": f"{_sm['TTL']['cy']['st']}%",
           "한국 판매율": f"{_sm['KOR']['cy']['st']}%", "중국 판매율": f"{_sm['CHN']['cy']['st']}%", "중국 예상 마감": f"{_rg['CHN']['est_close_st']}%", "한국 예상 마감": f"{_rg['KOR']['est_close_st']}%"}
    _kc = {"중국 판매율": f"25F 같은 주 {_sm['CHN']['ly_same_week']['st']}%"}
    if "Graphics" in _ax:
        _kv["Graphics 전체 판매율"] = f"{_ax['Graphics']['cy_st']}%"
    for _k in [a.get("kpis") or []] + [p_.get("numbers") or [] for p_ in ((a.get("situation") or {}).get("points") or [])]:
        for _x in _k:
            if _x.get("label") in _kv:
                _x["value"] = _kv[_x["label"]]
            if _x.get("label") in _kc and "compare" in _x:
                _x["compare"] = _kc[_x["label"]]
    _ht, _cs = P["internal"]["scale"]["hits"]["cy"]["TTL"], P["internal"]["scale"]["category"]
    for _x in a.get("kpis") or []:   # 선발주 0인데 옛 원고의 "27F 전체 물량 317,760장"·지난 주 적중 모델 수가 남아 있어 바꾼다
        if _x.get("label") == "27F 전체 물량":
            _x["label"], _x["value"], _x["sub"] = f"{_SN.plan} 전체 물량", "본발주 때 결정", f"{_SN.base_ord} 없음 · {_SN.sales} 전체 입고 {n0(_cs['stor_cy'])}pcs"
        if str(_x.get("label", "")).startswith("적중률") and isinstance(_x.get("sub"), str):
            _x["value"] = f"{_ht['hit_rate']}%"
            _x["sub"] = re.sub(r"^\d+개 중 \d+개", f"모델 {_ht['n']}개에서 {_ht['hits']}개", _x["sub"])
if _SN.fw and ITEM == "TR":   # 12/21 TR FW: 옛 원고 PART 01 숫자 칸의 '판매율(전체)' 값(53.1%)이 지금 팩 값과 달라 팩 값으로 바꾼다(다른 품목 그대로)
    for p_ in ((a.get("situation") or {}).get("points") or []):
        for _x in p_.get("numbers") or []:
            if _x.get("label") == "판매율(전체)":
                _x["value"] = f"{P['internal']['summary']['TTL']['cy']['st']}%"
    for _k in a.get("kpis") or []:   # 옛 원고 KPI '27F 물량(계산식, 전체) 244,077pcs'는 옛 구성안 숫자 → 본발주 때 결정, 미입력 칸은 값이 길어 발표본 칸을 넘쳐 정가만 값으로 둔다
        if str(_k.get("label", "")).startswith("27F 물량(계산식"):
            _k.update(label=f"{_SN.plan} 물량", value="본발주 때 결정", sub=f"{_SN.base_ord} 없음 · {_SN.chk1} 판매율로 결정", tone="", evidence=[])
        elif _k.get("label") == "27F RAW 미입력" and str(_k.get("value", "")).startswith("미입력 비율: 기장"):
            _k.update(value="정가 100% 미입력", sub="기장 84.6%(33/39) · 무드 56.4%(22/39) · 중량 12.8%(5/39) 미입력")
if _SN.fw and ITEM == "DR":   # 12/21 DR FW: 옛 원고 중국 판매율 KPI 값(52.1%)이 지금 팩 값과 달라 팩 값으로 바꾼다(다른 품목 그대로)
    _cst = f"{P['internal']['summary']['CHN']['cy']['st']}%"
    for _k in [a.get("kpis") or []] + [p_.get("numbers") or [] for p_ in ((a.get("situation") or {}).get("points") or [])]:
        for _x in _k:
            if str(_x.get("label", "")).startswith("중국 판매율(12/20"):
                _x["value"] = _cst
if _SN.fw:   # 12/21 FW: 기사 표 'MLB에 뜻하는 것'의 둘째 문장부터는 옛 FW 구성안(모델 수·차수 결정)이라 첫 문장(기사가 말하는 시장 사실)만 남긴다
    for _n in a.get("news") or []:
        if isinstance(_n.get("meaning"), str):
            _n["meaning"] = re.split(r"(?<=다\.)\s+", _n["meaning"].strip())[0]
json.dump(a, open(OUT / "analysis" / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("parts rewritten")
P_["line"]["strategy"] = [f"{ls} 한국 {n0(lsd[ls]['reg']['KOR']['volume_to'])}pcs·중국 {n0(lsd[ls]['reg']['CHN']['volume_to'])}pcs" for ls in LS_ORDER]
_bst = lambda r: max((ls for ls in LS_ORDER if ls in SC and SC[ls]["regions"].get(r, {}).get("st_cy") is not None), key=lambda ls: SC[ls]["regions"][r]["st_cy"], default=None)
P_.setdefault("region", {})["conclusion"] = (f"{_SN.sales} 판매율이 가장 높은 라이프스타일은 " + ", ".join(f"{RK[r]} {_bst(r)}({SC[_bst(r)]['regions'][r]['st_cy']}%)" for r in ("KOR", "CHN") if _bst(r)) + "였습니다.") if not IS_TS else "Jacquard 판매율은 한국·중국 모두 지역 평균보다 높았고, 한국은 Street × Semi Over(80.8%), 중국은 Wellness × Slim(71.6%) 판매율이 지역 평균보다 높았습니다."
P_["region"]["strategy"] = [f"{_SN.plan} 한국 물량은 {_SN.base} 한국 발주 {n0(BO['KOR'])}pcs에서 {n0(TOT['KOR'])}pcs로, 중국 물량은 {_SN.base} 중국 발주 {n0(BO['CHN'])}pcs에서 {n0(TOT['CHN'])}pcs로 정합니다."]
P_["market"]["strategy"] = [f"시장 추가 모델 {len(adds)}개는 " + " · ".join(f"{x['lifestyle']} × {x['fit']} {x['_name']} {x['n']}개" for x in G["adds"]) + "입니다."]
json.dump(a, open(OUT / "analysis" / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

RN = {"KOR": "한국", "CHN": "중국"}
for r in ("KOR", "CHN"):
    if not BO[r]:   # 12/21 RS: 27S 그 지역 발주가 없으면 증감 문장 대신 한 줄(발주가 있는 품목은 그대로)
        a["plan_top"]["category"]["regions"][r]["why"] = f"{_SN.base} {RN[r]} 발주가 없어 {_SN.plan} {RN[r]} 물량도 두지 않습니다."
        continue
    dl_ = sorted(((ls, lsd[ls]["reg"][r]["volume_to"] - SC[ls]["regions"][r]["vol_base"]) for ls in LS_ORDER), key=lambda x: -abs(x[1]))
    a["plan_top"]["category"]["regions"][r]["why"] = (f"{_SN.plan} 물량은 {_SN.base} {RN[r]} 발주 {n0(BO[r])}pcs에서 {n0(TOT[r])}pcs로 {abs(life['_plan']['vs_base_pct'][r])}% {'늘어납' if TOT[r] > BO[r] else '줄어듭'}니다. "
        f"라이프스타일별 {RN[r]} 물량 증감(pcs)은 " + ", ".join(f"{ls} {d_:+,.0f}" for ls, d_ in dl_) + f"이고, 그중 시장 추가 시험 물량은 {n0(TRIAL[r])}pcs입니다.")
    if _SN.fw:   # 12/21 FW: 선발주만 있어 물량 증감이 없다 — 선발주 그대로 + 본발주 시점 + 시험 물량 상한(따로)
        a["plan_top"]["category"]["regions"][r]["why"] = (f"{_SN.plan} {RN[r]} 물량은 {_SN.base_ord} {n0(BO[r])}pcs를 그대로 둡니다. 본발주 물량은 {_SN.chk1} 판매율을 보고 정하고, "
                                                         f"이와 별도로 시장 추가 시험 물량 상한은 {n0(TRIAL[r])}pcs입니다.")
if _SN.fw:   # 12/21 FW: 전체 물량 설명·출발 물량(선발주 합) — a 는 scrub 뒤 새 객체라 다시 잡는다
    cat = a["plan_top"]["category"]
    # 옛 FW 원고(analysis/<IT>.json)의 물량 계산 문장(26F 입고 × 배수로 더 싣는다)은 새 판(선발주 그대로 + 본발주 때 결정)과 어긋나 새 판 원고 문장으로 바꾼다
    a["verdict"]["because"] = N["top"][0]["text"]
    a["verdict"]["watch"] = N["p5"][0]["text"]
    cat["hits_why"] = N["p4"]["qty"]["text"]
    if isinstance((cat.get("reasons") or {}).get("comp"), str):
        cat["reasons"]["comp"] = cat["reasons"]["comp"].split(" — ")[0]
    cat["volume_base"] = float(BO["total"])
    cat["volume_pct"] = round((TOTAL / BO["total"] - 1) * 100, 1) if BO["total"] else None
    cat["why"] = (f"{_SN.plan} 물량은 지금 {_SN.base_ord}(한국 {n0(BO['KOR'])}pcs · 중국 {n0(BO['CHN'])}pcs)뿐입니다. " + ("제외 후보가 없어 옮길 물량도 없습니다. " if not cut else "") +
                  f"본발주 물량은 {_SN.chk1} 판매율을 보고 정합니다. 시장 추가 모델의 시험 물량 상한(한국 {n0(TRIAL['KOR'])}pcs · 중국 {n0(TRIAL['CHN'])}pcs)은 선발주에 더하지 않고 따로 둡니다. "
                  f"시험 물량은 가장 가까운 MLB {_SN.sales} 모델의 판매를 판매 주수로 나눈 뒤 리드타임 {LEAD}주를 곱한 값이고, 리드타임 주수는 확인이 필요합니다.")
json.dump(a, open(OUT / "analysis" / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
RG = a["plan_top"]["category"]["regions"]
for r, nk in (("KOR", "nK"), ("CHN", "nC")):
    RG[r].update(models_to=sum(v[nk] for v in cell.values()), volume_to=float(TOT[r]), volume_pct=life["_plan"]["vs_base_pct"][r])
if "ETC" in RG:   # 12/21 SWT 원고(R78)에는 기타 지역 칸이 없다 — 있는 품목만 갱신
    RG["ETC"].update(volume_to=float(ETC), volume_pct=life["_plan"]["vs_base_pct"]["ETC"])
if (RG["KOR"].get("tag") or {}).get("why"):
    RG["KOR"]["tag"]["why"] = RG["KOR"]["tag"]["why"].split(" 한국은 베이직")[0]
if _SN.fw:   # 12/21 FW: 지역 출발 물량 = 27F 지역 선발주(옛 원고 값은 26F 입고), 지역 모델 수 = 그 지역에 선발주가 있는 모델 수(RAW 81개 → 8개처럼 줄어 보이지 않게)
    for r in ("KOR", "CHN"):
        RG[r].update(volume_base=float(BO[r]), models_base=RG[r]["models_to"])
    if "ETC" in RG:
        RG["ETC"]["volume_base"] = 0.0
print("regions models", RG["KOR"]["models_to"], RG["CHN"]["models_to"])
a["summary"] = [x for x in a["summary"] if not re.search("대로 둡니다" + ("|입고보다 전체" if _SN.fw else ""), x.get("text", "") if isinstance(x, dict) else x)]   # 12/21 FW: 옛 원고 "27F 물량은 26F 입고보다 전체 n% 적은" 문장은 새 판(선발주 기준)과 어긋나 뺀다
if not IS_TS:  # 12/21 R78 원고의 옛 계획 문장(모델 n개로만·물량 n% 적게 둡니다)은 새 판 계획과 어긋나 뺀다
    a["summary"] = [x for x in a["summary"] if not re.search(r"모델은 \d+개로|물량은 .*(둡니다|늘립니다|줄입니다)", x.get("text", "") if isinstance(x, dict) else x)]
if not IS_TS:  # 12/21 새 판과 어긋나는 옛 숫자·빈 시험 물량 문장 정리(시장 추가 모델이 없는 품목 RS 등)
    for k_ in a.get("kpis") or []:
        if isinstance(k_, dict) and k_.get("label") == "모델 수":
            k_["value"] = f"{_SN.base} RAW {len(M27)} → {_SN.plan} {N28}"

    def _fix(o):
        if isinstance(o, dict):
            return {k: _fix(v) for k, v in o.items()}
        if isinstance(o, list):
            return [_fix(v) for v in o]
        if not isinstance(o, str):
            return o
        t = re.sub(r"(모델(?:은|을)\s*)\d+개로만", lambda m: f"{m.group(1)}{N28}개로만", o)
        if not adds:
            t = re.sub(r"에 시장 추가 모델의 시험 물량\([^)]*\)을 더한 값입니다\.(\s*시험 물량은[^.]*\.)*", "입니다.", t)
            t = re.sub(r"이고, 그중 시장 추가 시험 물량은 0pcs입니다\.", "입니다.", t)
            t = re.sub(r"(?<=입니다\.)\s*리드타임 주수는 확인이 필요합니다\.", "", t)
            t = re.sub(r"에서 ([\d,]+)pcs로 0\.0% 줄어듭니다", r"와 같은 \1pcs입니다", t)
        return t
    a = _fix(a)
    if not adds:
        _ps = (a.get("parts") or {}).get("plan") or {}
        if isinstance(_ps.get("strategy"), list):
            _ps["strategy"] = [x for x in _ps["strategy"] if not re.search(r"시장에 많은데 MLB에 없던 구성은 0묶음", x)]
if _SN.it28 == "DS":   # 12/21 DS: 옛 원고(R78)의 무릎 펜슬·연청 벨티드·플리츠 워싱 변경 계획 문장을 새 판(27S 발주대로 + A Line 시험)으로 고친다 — scripts/ne_ds_fix.py(다른 품목 그대로)
    import ne_ds_fix
    a = ne_ds_fix.fix(a, C, G)
if _SN.it28 == "DK":   # 12/21 DK: 옛 원고(R78)의 Monogram JQD Trucker 중국 추가·Collar × LIGHT BLUE Trucker·중국 Mega Over 워크자켓 계획 문장을 새 판(27S Harrington 발주대로 + trucker jacket 시험 2개)으로 고친다 — scripts/ne_dk_fix.py(다른 품목 그대로)
    import ne_dk_fix
    a = ne_dk_fix.fix(a, C, G)
    _lp = OUT / "layout" / f"{STEM}.json"
    json.dump(ne_dk_fix.fix_layout(json.load(open(_lp, encoding="utf-8")), C, G), open(_lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if _SN.acc:   # 12/22 용품(ACC) 시범: 물량 비교 기준(판매 시즌 입고)·결론·라이프스타일 문장을 칸 계산식 기준으로 — scripts/ne_acc_fix.py(의류 그대로)
    import ne_acc_fix
    a = ne_acc_fix.fix(a, C, G, N, P)
json.dump(a, open(OUT / "analysis" / f"{STEM}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
_t = json.dumps(a, ensure_ascii=False, indent=1).replace("Sportive street#street", "Sportive street 중 스트리트").replace("Premium & Premium sports (Oldmoney)", "Premium & Premium sports")
if _SN.it28 == "OP":   # 12/21 OP 새 판: 옛 원고(R78) 기사 해석의 Collar 비중·Over 롱 문장이 새 판(27S 발주 유지 + 시장 추가)과 어긋나 바꾼다(다른 품목 그대로)
    _t = _t.replace("Collar 비중을 23.5%에서 30.8%로 늘리는 근거입니다.", f"Collar 원피스를 {_SN.plan}에도 유지하는 근거입니다.")
    _t = _t.replace("Over 롱을 되살립니다.", "Sportive × Semi Over 시장 추가 모델의 근거입니다.")
if _SN.it28 == "RS":   # 12/21 RS 새 판: 옛 원고(R78)의 '물량 늘림·중국 1개' 문장이 새 판(27S 발주대로·중국 없음)과 어긋나 바꾼다(다른 품목 그대로)
    _t = _t.replace(f"{_SN.plan}는 물량을 {_SN.base_ord}보다 늘리되 팔린 Street 우븐·Double Knit 모양에만 싣습니다.", f"{_SN.base}에는 Street 우븐 모델이 없어, {_SN.plan}에 다시 둘지는 담당자가 정합니다.")
    _t = _t.replace(f"모델은 1개만 내고 물량은 {_SN.sales} 중국 입고 아래로 둡니다.", f"{_SN.base}처럼 {_SN.plan}에도 중국 물량은 두지 않습니다.")
if _SN.fw:   # 12/21 FW 화면 글자: 27F 모델은 RAW(선발주는 일부), 지역 물량은 선발주, 시험 물량은 선발주에 더하지 않은 상한
    _t = _t.replace(f"{_SN.base_ord} 모델 ", f"{_SN.base} RAW 모델 ").replace(f"{_SN.base} 한국 발주", f"{_SN.base} 한국 선발주").replace(f"{_SN.base} 중국 발주", f"{_SN.base} 중국 선발주")
    _t = _t.replace("그중 시장 추가 시험 물량은", "이와 별도로 시장 추가 시험 물량 상한은")
if _SN.fw and ITEM in ("PT", "WP", "SK", "DP"):   # 12/21 PT·WP·SK·DP FW: 한 지역에만 참고 모델이 있는 시장 추가 묶음의 '한국은 ()' 빈칸 문장
    _t = re.sub(r"시험 물량은 모델당 한국 0pcs · 중국 ([\d,]+)pcs입니다\. 한국은 \(\), 중국은 ", lambda m_: f"시험 물량은 모델당 중국 {m_.group(1)}pcs이고, 한국은 참고할 {_SN.sales} 모델이 없어 두지 않습니다. 중국은 ", _t)
    _t = re.sub(r"시험 물량은 모델당 한국 ([\d,]+)pcs · 중국 0pcs입니다\. 한국은 ([^\n\"]*?), 중국은 \(\)의 ", lambda m_: f"시험 물량은 모델당 한국 {m_.group(1)}pcs이고, 중국은 참고할 {_SN.sales} 모델이 없어 두지 않습니다. 한국은 {m_.group(2)}의 ", _t)
(OUT / "analysis" / f"{STEM}.json").write_text(_t, encoding="utf-8")
