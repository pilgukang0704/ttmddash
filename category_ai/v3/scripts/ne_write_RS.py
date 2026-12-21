"""12/21 새 판 RS_28S(반팔 맨투맨) 원고 — 짧은 판(사용자 결정: 작은 카테고리라 라이프스타일 × 핏 중심, 빠진 자료를 그대로 적음).
출력 형식은 ne_write_SWT.py 와 같다(필드는 짧게). 숫자는 review/new/RS_28S_calc.json · 팩(override packs/RS_28S.json)에서만 가져오고 블록마다 근거(ev)를 붙인다.
RS 사정
  - 26S 모델 5개 · 25S 8개 · 27S 2개(한국만 발주). 라벨 판정 컬럼이 하나도 기준을 넘지 못해 단독 값·조합 판정이 없다.
  - 티몰 자료 없음, RED 없음, 인스타 26S 게시물 0건, 경쟁사 카탈로그 0개, 무신사 랭킹 상품 1개(1주), 중국 매장 VOC 없음.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_RS.py  →  analysis/new/RS_28S.json
"""
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "RS_28S", "RS"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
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


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{CY[code]['prdt_nm'].strip()}({code})"
nm25 = lambda code: f"{LY[code]['prdt_nm'].strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
lab = lambda x, k: (x.get("labels") or {}).get(k)


def rst(s, r, ly=False):
    g = (s.get("reg") or {}).get(r) or {}
    a, b = (g.get("cl_sale"), g.get("cl_stor")) if ly else (g.get("sale"), g.get("stor"))
    return round(a * 100 / b, 1) if b else None


def S26(code, r=None):
    v = CY[code]["st"] if r is None else rst(CY[code], r)
    return E(v, f"{nm26(code)} · {RN_[r] + ' ' if r else ''}26S 판매율(%)", f"pack.internal.styles.cy_all.{code}" + (f".reg.{r} (판매 ÷ 입고)" if r else ".st"))


def S25(code):
    return E(LY[code]["cl_st"], f"{nm25(code)} · 25S 마감 판매율(%)", f"pack.internal.styles.ly_all.{code}.cl_st")


def agg(rows, flt, ly=False):
    s = dict(n=0, KORs=0.0, KORa=0.0, stor=0.0, sale=0.0)
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
    for x in rows:
        if not flt(x):
            continue
        s["n"] += 1
        s["stor"] += x.get(fs) or 0
        s["sale"] += x.get(fa) or 0
        g = (x.get("reg") or {}).get("KOR") or {}
        s["KORs"] += g.get(fs) or 0
        s["KORa"] += g.get(fa) or 0
    st = lambda a, b: round(a * 100 / b, 1) if b else None
    return dict(n=s["n"], st=st(s["sale"], s["stor"]), KOR=st(s["KORa"], s["KORs"]))


AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


out25 = A_("out25", "25S Outdoor × Over", lambda x: lab(x, "lifestyle") == "Outdoor", ly=True)
spo26 = A_("spo26", "26S Sportive × Over", lambda x: lab(x, "lifestyle") == "Sportive" and lab(x, "FIT_INFO1") == "Over")
spo25 = A_("spo25", "25S Sportive × Over", lambda x: lab(x, "lifestyle") == "Sportive" and lab(x, "FIT_INFO1") == "Over", ly=True)

A, LA = O["avg"], O["ly_avg"]
SUM = PK["internal"]["summary"]
mv = PL["moves"]
TOTK = mv["KOR"]["total28"]
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CK = lambda ls, ft, f, label: E(CELLS[ci(ls, ft)]["reg"]["KOR"][f], f"{ls} × {ft} · 한국 {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.reg.KOR.{f}")
CKV = lambda ls, ft, f: CELLS[ci(ls, ft)]["reg"]["KOR"][f]
OUT, SPD = "3ARSO0173", "3ARSD0173"
out_share = round(MM[OUT]["ord_kor"] * 100 / mv["KOR"]["total27"], 1)
NV = {x["kwd"]: (i, x) for i, x in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
avg_ev = [R("own.avg.ALL", "RS 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 판매율(%)"), R("own.ly_avg.ALL", "RS 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 판매율(%)")]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)")]
OE = lambda code: E(MM[code]["ord_kor"], f"{code} 한국 27S 발주(pcs)", f"calc.models27.{code}.ord_kor")
cnt = Counter(m["verdict"] for m in M)
CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": 0, "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0), "change": len(PL["change"]), "none": 0, "cut_chn": 0,
       "chg_v": 0, "nob": cnt.get("근거 없음", 0), "kor_models": sum(1 for m in M if m["ord_kor"] > 0), "chn_models": sum(1 for m in M if m["ord_chn"] > 0)}
CNT["judged"], CNT["rec"], CNT["keep"] = CNT["n27"], CNT["n27"] - CNT["cut"], CNT["n27"] - CNT["cut"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "nob": "근거 없음 모델 수", "kor_models": "27S 한국 발주 모델 수", "chn_models": "27S 중국 발주 모델 수", "rec": "28S 추천 모델 수", "judged": "판정한 27S 모델 수", "up": "확대 후보 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]

# ── PART 1 자사 판매(라이프스타일 × 핏) ────────────────────────────
p1_intro = dict(text=f"26S 반팔 맨투맨(RS) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%로 25S 마감(전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%)보다 높았습니다. "
                     f"26S 입고는 {n0(SUM['TTL']['cy']['stor'])}pcs로 25S {n0(SUM['TTL']['ly_close']['stor'])}pcs의 절반 아래였고, 판매 수량은 25S 같은 주보다 {f1(-SUM['TTL']['sale_yoy_same_week_pct'])}% 적었습니다. "
                     f"모델이 26S {O['n26']}개, 25S {O['n25']}개, 27S {O['n27']}개뿐이라 라벨값 판정은 하지 않고 라이프스타일 × 핏별로 모델을 직접 비교했습니다.",
                ev=avg_ev + [E(SUM["TTL"]["cy"]["stor"], "26S 입고(pcs)", "pack.internal.summary.TTL.cy.stor"), E(SUM["TTL"]["ly_close"]["stor"], "25S 입고(pcs)", "pack.internal.summary.TTL.ly_close.stor"),
                             E(-SUM["TTL"]["sale_yoy_same_week_pct"], "판매 수량 25S 같은 주 대비 감소(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct"), R("own.n26", "26S 모델 수"), R("own.n25", "25S 모델 수"), R("own.n27", "27S 모델 수")])
p1_method = dict(text="모델이 라이프스타일 × 핏마다 한두 개라 모든 비교는 신호입니다. 판매율은 마감 주 누적 판매 ÷ 입고이고, 한국 판매율은 한국 입고와 판매만으로 냈습니다.", ev=[], nocheck=True)

singles = [
    dict(tag="Street × Over · 26S 최고 판매율", text=f"Street × Over 모델인 {nm26('3ARSB0263')}의 26S 판매율은 {f1(CY['3ARSB0263']['st'])}%(한국 {f1(rst(CY['3ARSB0263'], 'KOR'))}%)로 RS 모델 중 가장 높았습니다. "
                                          f"이 칸의 27S 발주 모델은 없습니다. 26S만큼 팔고 25S 마감 판매율을 낼 때 필요한 한국 물량은 {n0(CKV('Street', 'Over', 'demand'))}pcs였습니다.",
         ev=[S26("3ARSB0263"), S26("3ARSB0263", "KOR"), CK("Street", "Over", "demand", "필요 물량(pcs)")]),
    dict(tag="Sportive × Over · 로고 크기", text=f"Sportive × Over 모델 {spo26['n']}개의 26S 판매율은 {f1(spo26['st'])}%였습니다. 같은 칸 안에서 Small & Medium Logo Double Knit 모델인 {nm26('3ARSB0163')}은 한국 {f1(rst(CY['3ARSB0163'], 'KOR'))}%, "
                                               f"Big&Mega Logo 우븐 모델인 {nm26('3ARSV0163')}은 한국 {f1(rst(CY['3ARSV0163'], 'KOR'))}%였습니다. 27S {nm27(SPD)}는 {nm26('3ARSB0163')}과 같은 사양이고 한국 발주는 {n0(MM[SPD]['ord_kor'])}pcs로, "
                                               f"이 칸의 26S 한국 판매를 25S 마감 판매율로 팔 때 필요한 {n0(CKV('Sportive', 'Over', 'demand'))}pcs보다 적습니다.",
         ev=[AE("spo26", "n", "모델 수"), AE("spo26", "st", "판매율"), S26("3ARSB0163", "KOR"), S26("3ARSV0163", "KOR"), OE(SPD), CK("Sportive", "Over", "demand", "필요 물량(pcs)")]),
    dict(tag="Outdoor × Over · 27S 신규", text=f"Outdoor × Over(고프코어 우븐) 모델은 26S에 없었고, 25S 모델 {out25['n']}개의 25S 마감 판매율은 전체 {f1(out25['st'])}%, 한국 {f1(out25['KOR'])}%로 25S 한국 평균 {f1(LA['KOR'])}%보다 조금 낮았습니다. "
                                             f"27S 한국 발주 {n0(mv['KOR']['total27'])}pcs 중 {n0(MM[OUT]['ord_kor'])}pcs({f1(out_share)}%)가 이 칸의 {nm27(OUT)}입니다.",
         ev=[AE("out25", "n", "모델 수"), AE("out25", "st", "마감 판매율"), AE("out25", "KOR", "한국 마감 판매율"), avg_ev[3], R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), OE(OUT),
             E(out_share, "Outdoor 한국 발주 ÷ 한국 27S 발주(%)", "계산")]),
]
combos = [dict(tag="판정 없음", text=f"라벨 컬럼 중 모델 3개 이상이 모인 값이 없어, 단독 값과 조합 판정이 하나도 없습니다. 26S 모델이 {O['n26']}개뿐이기 때문입니다.", ev=[R("own.n26", "26S 모델 수")])]
cells_note = dict(text=f"27S 발주 모델 {CNT['n27']}개는 모두 한국에만 발주했고 중국 발주는 없습니다. 26S 중국 판매율은 {f1(A['CHN'])}%였지만 27S에는 중국 판단에 쓸 모델이 없습니다.",
                  ev=CE("n27") + [R("own.avg.CHN", "중국 26S 판매율(%)")])

# ── PART 2 시장(가진 자료만) ──────────────────────────────────────
mu = MK["musinsa"]
p2 = [
    dict(src="네이버", title="네이버 '반팔맨투맨' 검색량은 25S 같은 기간의 절반 아래였습니다",
         saw=f"네이버 반팔 맨투맨 키워드 중 '반팔맨투맨' 검색량은 26S 판매 기간 {n0(NV['반팔맨투맨'][1]['cy'])}회로 25S 같은 기간보다 {f1(-NV['반팔맨투맨'][1]['yoy'])}% 적었고, '여성반팔맨투맨'은 {f1(-NV['여성반팔맨투맨'][1]['yoy'])}% 적었습니다.",
         compare="검색량이 줄어든 결과는 26S 판매 수량 감소와 같은 쪽이지만, MLB 26S 판매율은 입고를 줄여 25S보다 높았습니다.",
         use="28S 한국 물량은 27S 발주 수준에서 늘리지 않습니다.",
         ev=[NVE("반팔맨투맨", "cy", "26S 기간 검색량"), NVE("반팔맨투맨", "yoy", "전년 대비(%)") | {"abs": True}, NVE("여성반팔맨투맨", "yoy", "전년 대비(%)") | {"abs": True}],
         verdict={"Outdoor": "자료 없음", "Small Logo": "자료 없음"}),
    dict(src="무신사", title="무신사 랭킹에는 반팔 맨투맨 상품이 1개뿐이었습니다",
         saw=f"무신사 랭킹(8/6 한 주)에 든 반팔 맨투맨은 무신사 스탠다드 우먼 칼라 반소매 스웨트셔츠 {mu['n']}개였고, 후기 {mu['n_reviews']}건은 기장·핏 만족 내용이었습니다.",
         compare="상품이 1개라 MLB 모델과 비교하지 않았습니다.", use="28S 판단에는 쓰지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.n_reviews", "후기 수")], verdict={"Outdoor": "자료 적음", "Small Logo": "자료 적음"}),
    dict(src="티몰·RED·인스타·경쟁사", title="중국 시장·SNS·경쟁사 자료가 없습니다",
         saw="티몰 반팔 맨투맨 판매 자료, RED 게시물, 26S 기간 인스타 게시물, 경쟁사 카탈로그 상품이 모두 없고, 중국 매장 조사에도 반팔 맨투맨 응답이 없습니다.",
         compare="시장 자료로 자사 판매 결과를 확인하지 못했습니다.", use="28S 판단은 자사 판매만으로 합니다.",
         ev=[], nocheck=True, verdict={"Outdoor": "자료 없음", "Small Logo": "자료 없음"}),
]
claims = [
    dict(key="Small Logo", claim="Sportive Small Logo 모델은 Big Logo 우븐 모델보다 판매율이 높다", own="26S만(모델 1개씩, 신호)", action=f"{SPD} 한국 {n0(MM[SPD]['ord_kor'])}pcs는 27S 발주대로 두고 리오더 첫 대상"),
    dict(key="Outdoor", claim="Outdoor 고프코어 모델은 한국 평균 판매율 근처다", own="25S만(26S 모델 없음)", action=f"{OUT} 한국 {n0(MM[OUT]['ord_kor'])}pcs는 2027년 4월 27S 한국 판매율로 점검"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    cl["sources"], cl["same"], cl["diff"] = vs, sum(v == "같음" for v in vs.values()), sum(v == "다름" for v in vs.values())
    cl["grade"] = "조건부(자사 판매만)"

# ── 구성 · 추천 ────────────────────────────────────────────────
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개는 라벨 판정이 없어 모두 근거 없음으로 나왔고, 제외 후보·확대 후보는 없습니다.", ev=CE("n27", "nob"))
p4_qty = dict(text=f"28S 물량은 한국 {n0(TOTK)}pcs로 27S 발주와 같습니다. 27S 한국 발주는 26S 한국 입고 {n0(SUM['KOR']['cy']['stor'])}pcs보다 조금 많습니다.",
              ev=qty_ev + [E(SUM["KOR"]["cy"]["stor"], "한국 26S 입고(pcs)", "pack.internal.summary.KOR.cy.stor")])
GD = [("Sportive × Over · Small & Medium Logo", SPD,
       (f"26S {nm26('3ARSB0163')}의 한국 판매율이 {f1(rst(CY['3ARSB0163'], 'KOR'))}%로 한국 평균 {f1(A['KOR'])}%보다 높았고, 27S 모델이 같은 사양입니다.", [S26("3ARSB0163", "KOR"), avg_ev[1]]), ["3ARSB0163"]),
      ("Outdoor × Over · 고프코어 우븐", OUT,
       (f"26S에는 같은 칸 모델이 없었고, 25S Outdoor 모델 {out25['n']}개의 한국 마감 판매율은 {f1(out25['KOR'])}%였습니다.", [AE("out25", "n", "모델 수"), AE("out25", "KOR", "한국 마감 판매율")]), ["3ARSB0263"])]
rec_groups = []
for title, code, (why, wev), ev26 in GD:
    k = MM[code]["ord_kor"]
    rec_groups.append(dict(title=title, region="한국", why=dict(text=why, ev=wev),
                           qty=dict(text=f"27S 모델 1개를 27S 발주대로 한국 {n0(PL['rows'][code]['KOR'])}pcs로 추천합니다." + (" 2027년 4월 27S 한국 판매율이 RS 한국 평균보다 낮으면 28S 물량을 다시 판단합니다." if code == OUT else " 2027년 4월 27S 한국 판매율이 RS 한국 평균보다 높으면 리오더를 이 모델부터 늘립니다."),
                                    ev=[E(PL["rows"][code]["KOR"], f"{code} 한국 28S 추천(pcs)", f"calc.plan.rows.{code}.KOR"), E(1, "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]),
                           codes=[code], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['n27']}개를 모두 28S에 추천합니다. 두 모델 모두 한국 전용입니다.", ev=CE("n27"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
MX = lambda r, fam: next((i, x) for i, x in enumerate(CO["mix27"][r]) if x["family"] == fam)
MR = lambda r, fam, f, label: R(f"color.mix27.{r}.{MX(r, fam)[0]}.{f}", f"{RN_[r]} · {fam} · {label}")
color_blocks = [dict(tag="한국 white", text=f"한국 white 컬러 단위의 26S 판매 비중은 {f1(MX('KOR','white')[1]['sale_pct'])}%였지만 27S 한국 발주에는 white가 {f1(MX('KOR','white')[1]['ord_pct'])}%이고, grey가 26S 판매 비중 {f1(MX('KOR','grey')[1]['sale_pct'])}%에서 27S 발주 비중 {f1(MX('KOR','grey')[1]['ord_pct'])}%가 됐습니다. "
                                         "계열마다 컬러 단위가 적어 두 해 확인된 계열은 없고, 28S 컬러 물량은 27S 발주 비중대로 둡니다.",
                     ev=[MR("KOR", "white", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)")])]

# ── 맨 위 · 결정 ────────────────────────────────────────────────
top_new = [
    dict(text=f"27S 한국 발주의 {f1(out_share)}%({n0(MM[OUT]['ord_kor'])}pcs)가 26S에 없던 Outdoor 고프코어 모델이고 이 칸의 25S 한국 마감 판매율은 {f1(out25['KOR'])}%였기 때문에, 28S 물량은 한국 {n0(TOTK)}pcs로 27S 발주대로 두고 "
              f"2027년 4월 {nm27(OUT)}의 한국 판매율이 RS 한국 평균보다 낮으면 28S Outdoor 물량을 줄일지 정합니다.",
         ev=[E(out_share, "Outdoor 한국 발주 ÷ 한국 27S 발주(%)", "계산"), OE(OUT), AE("out25", "KOR", "한국 마감 판매율")] + qty_ev),
    dict(text=f"26S 한국 판매율이 가장 높았던 Street × Over 메가로고 우븐 모델({f1(rst(CY['3ARSB0263'], 'KOR'))}%)과 같은 칸의 27S 모델이 없기 때문에, 28S에 Street × Over 우븐 모델을 다시 둘지 결정 항목으로 둡니다.",
         ev=[S26("3ARSB0263", "KOR")]),
    dict(text=color_blocks[0]["text"], ev=color_blocks[0]["ev"]),
    dict(text=cells_note["text"], ev=cells_note["ev"]),
]
p5 = [
    dict(text=f"{nm26('3ARSB0263')}은 26S 한국 판매율 {f1(rst(CY['3ARSB0263'], 'KOR'))}%로 RS 모델 중 가장 높았지만 27S 발주 모델이 없습니다. 28S에 Street × Over 우븐 모델을 다시 둘지 정합니다.", ev=[S26("3ARSB0263", "KOR")]),
    dict(text=f"27S 한국 발주 {n0(mv['KOR']['total27'])}pcs 중 {n0(MM[OUT]['ord_kor'])}pcs가 Outdoor 모델 하나입니다. 2027년 4월 27S 한국 판매율에서 이 모델이 RS 한국 평균보다 낮으면 28S Outdoor 물량을 줄일지 정합니다.",
         ev=[R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), OE(OUT)]),
    dict(text=f"{nm27(SPD)}의 27S 한국 발주 {n0(MM[SPD]['ord_kor'])}pcs는 같은 사양 26S 모델의 한국 판매를 25S 마감 판매율로 팔 때 필요한 물량보다 적습니다. 2027년 4월 27S 한국 판매율이 RS 한국 평균보다 높으면 28S 물량을 늘릴지 정합니다.",
         ev=[OE(SPD)]),
]
gaps = ["라벨 컬럼마다 모델이 3개 이상 모인 값이 없어 라벨값·조합 판정을 하지 못했습니다.",
        "티몰 반팔 맨투맨 판매 자료와 RED 게시물이 없어 중국 시장을 확인하지 못했습니다.",
        "인스타 수집 게시물 중 26S 판매 기간(2/1~8/31) 게시물이 없습니다.",
        "경쟁사 카탈로그에 반팔 맨투맨 상품이 없고, 무신사 랭킹에는 1개 상품이 한 주만 있습니다.",
        "중국 매장 조사 자료에 반팔 맨투맨 응답이 없고, 27S 중국 발주가 없어 중국 판단은 하지 않았습니다.",
        "26S 여성 바시티 스포티브 브이넥 우븐 반팔 맨투맨(3FRSV1063)은 한국·중국 입고가 없어 지역 비교에서 뺐습니다."]
rules = ["모델이 라이프스타일 × 핏마다 한두 개라 라벨값 판정 대신 모델 판매율을 직접 비교했습니다.",
         "필요 물량 = 26S 판매 ÷ 25S 마감 판매율(지역별). 비교용이며 28S 물량에 쓰지 않았습니다.",
         "28S 물량: 제외 후보가 없으면 27S 발주대로 둡니다."]
headline = dict(text="\n".join([
    f"27S 한국 발주의 {f1(out_share)}%가 26S에 없던 Outdoor 고프코어 모델이기 때문에, 28S 물량은 한국 {n0(TOTK)}pcs로 27S 발주대로 두고 이 모델의 2027년 4월 한국 판매율로 다시 판단합니다.",
    f"· 판매 — 26S 판매율은 한국 {f1(A['KOR'])}%로 25S 마감 {f1(LA['KOR'])}%보다 높았고, 한국 판매율이 가장 높았던 모델은 Street × Over 메가로고 우븐 모델이었지만 27S에 같은 칸 모델이 없습니다.",
    "· 자료 — 티몰·RED·인스타·경쟁사 자료가 없어 자사 판매로만 판단했습니다."]),
    ev=[E(out_share, "Outdoor 한국 발주 ÷ 한국 27S 발주(%)", "계산"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), avg_ev[1], avg_ev[3]])

out = dict(stem=STEM, title="RS 28S — 라이프스타일 × 핏으로 본 26S 판매와 28S 구성(짧은 판)", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=[], cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[dict(question="28S에 Street × Over 메가로고 우븐 반팔 맨투맨을 다시 둘까?", options=["다시 둡니다", "두지 않습니다"], recommend="다시 둡니다", why=p5[0]["text"])],
           cut_note=dict(text=f"RS에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)
