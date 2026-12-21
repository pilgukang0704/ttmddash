"""12/21 새 판 WS_28S(우븐 셔츠 · 셔캣) 원고 — 짧은 판(사용자 결정: 26S 모델 8개 소형 카테고리).
ne_write_SWT.py · ne_write_DR.py 와 같은 출력 형식. 라이프스타일 × 핏, 컬러, 시장 비교만 다루고 컬럼별 라벨 판정은 쓰지 않는다.
WS 사정
  - 26S 모델 8개 · 25S 7개 · 27S 9개. 이너 라벨 칸(형태·조직·그래픽 등)이 비어 있어 calc singles·combos 가 비어 있다.
  - 26S 핏은 모두 Over, 26S 여성 모델 없음. 27S 는 Oldmoney × Comfortable 2개 · Street × Semi Over 1개 · Wellness × Semi Over 1개가 새 칸.
  - 27S 모델 9개 판정은 모두 '근거 없음'(라벨 판정 칸이 없음) → 28S 물량 = 27S 발주.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_WS.py  →  analysis/new/WS_28S.json
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "WS_28S", "WS"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
I = PK["internal"]
CY = {s["part_cd"]: s for s in I["styles"]["cy_all"]}
LY = {s["part_cd"]: s for s in I["styles"]["ly_all"]}
NY = {s["part_cd"]: s for s in I["styles"]["ny_all"]}
MM = {m["code"]: m for m in M}
RN_ = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}

f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
E = lambda value, label, ref: {"ref": ref, "value": value, "label": label}


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


R = lambda path, label: {"ref": "calc." + path, "value": get(path), "label": label}
nm26 = lambda code: f"{CY[code]['prdt_nm'].strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
S26 = lambda code, field, label: E(CY[code][field], f"{code} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")
S25 = lambda code, field, label: E(LY[code][field], f"{code} · {label}", f"pack.internal.styles.ly_all.{code}.{field}")

AXI = {a["key"]: i for i, a in enumerate(I["axes"])}
AXV = lambda key, val, field: next(r for r in I["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(I["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


CELLS = I["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
def CELLV(ls, ft, *path):
    o = CELLS[ci(ls, ft)]
    for p in path:
        o = o[p]
    return o


CELL = lambda ls, ft, path, label: E(CELLV(ls, ft, *path.split(".")), f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{path}")

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "WS 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "WS 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
SUM = I["summary"]
SUMR = lambda reg, per, f, label: E(SUM[reg][per][f], label, f"pack.internal.summary.{reg}.{per}.{f}")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
q = lambda ms_, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms_))
QE = lambda ms_, r, label: E(q(ms_, r), label, "calc.models27 (27S 발주 합계)")

# ── 센 수 ──────────────────────────────────────────────────────
SO = "Street × Over"
so27 = [m for m in M if m["lifestyle"] == "Street" and m["fit"] == "Over"]
new27 = [m for m in M if m not in so27]
chk27 = [m for m in M if "체크" in m["name"]]
wom27 = [m for m in M if m["code"].startswith("3F")]
kor27 = [m for m in M if m["ord_kor"] > 0]
B371 = "3AWSS0371"
CNT = {"n27": len(M), "cut": 0, "shift": 0, "up": 0, "hold": 0, "change": len(PL["change"]), "none": 0, "cut_chn": 0, "chg_v": 0,
       "nob": sum(m["verdict"] == "근거 없음" for m in M), "so27": len(so27), "new27": len(new27), "chk27": len(chk27), "wom27": len(wom27), "kor27": len(kor27)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수",
      "nob": "근거 없음 모델 수", "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수",
      "so27": "27S Street × Over 모델 수", "new27": "27S 새 칸(26S 판매 없음) 모델 수", "chk27": "27S 체크 셔츠 모델 수", "wom27": "27S 여성 모델 수", "kor27": "27S 한국 발주 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]

# 26S Street 안 플란넬 체크 1개 쏠림
TOP = "3AWSB1061"
st_sale, st_stor = CELLV("Street", "Over", "sale_cy"), CELLV("Street", "Over", "stor_cy")
top_sale_pct = round(CY[TOP]["sale"] * 100 / SUM["TTL"]["cy"]["sale"], 1)
top_in_street = round(CY[TOP]["sale"] * 100 / st_sale, 1)
st_ex = round((st_sale - CY[TOP]["sale"]) * 100 / (st_stor - CY[TOP]["stor"]), 1)
TOPE = [S26(TOP, "st", "26S 판매율"), S26(TOP, "sale", "26S 판매(pcs)"), E(top_sale_pct, "WS 26S 판매 중 3AWSB1061 비중(%)", "계산: 3AWSB1061 판매 ÷ WS 26S 판매"),
        E(top_in_street, "Street 26S 판매 중 3AWSB1061 비중(%)", "계산: 3AWSB1061 판매 ÷ Street × Over 판매"), E(st_ex, "3AWSB1061을 뺀 Street 26S 판매율(%)", "계산: (Street 판매 − 3AWSB1061 판매) ÷ (Street 입고 − 3AWSB1061 입고)")]
ONE = E(1, "플란넬 체크 모델 수(3AWSB1061)", "pack.internal.styles.cy_all (센 수)")
TOPE.append(ONE)
chn_up = round((mv["CHN"]["total27"] / SUM["CHN"]["cy"]["stor"] - 1) * 100, 1)
chk_chn = q(chk27, "CHN")
chk_chn_pct = round(chk_chn * 100 / mv["CHN"]["total27"], 1)
b371_pct = round(MM[B371]["ord_chn"] * 100 / mv["CHN"]["total27"], 1)

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 우븐 셔츠(WS) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%로, 25S 마감 판매율(전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%)보다 모두 높았습니다. "
                     f"26S 판매량은 {n0(SUM['TTL']['cy']['sale'])}pcs로 25S 같은 주차보다 {f1(SUM['TTL']['sale_yoy_same_week_pct'])}% 많았습니다. 모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개입니다. "
                     "WS는 이너 라벨 칸이 비어 있어 컬럼별 라벨 판정 대신 라이프스타일 × 핏과 컬러, 시장 비교만 봤습니다.",
                ev=avg_ev + [SUMR("TTL", "cy", "sale", "26S 판매(pcs)"), E(SUM["TTL"]["sale_yoy_same_week_pct"], "25S 같은 주차 대비 판매 증감(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct"),
                             R("own.n26", "26S WS 모델 수"), R("own.n25", "25S WS 모델 수"), R("own.n27", "27S WS 발주 모델 수")])
p1_method = dict(text="26S 모델이 8개뿐이고 이너 라벨 칸이 비어 있어, 라이프스타일 × 핏 칸별 판매율을 WS 평균과 비교했습니다. 25S 마감에도 같은 라이프스타일이 평균보다 높거나 낮으면 '두 해'로 적었고, 모델이 1~2개인 결과는 '신호'로만 적었습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="Street × Over · 두 해 높음",
         text=f"Street 모델 {AXV('lifestyle','Street','cy_n')}개의 26S 판매율은 {f1(AXV('lifestyle','Street','cy_st'))}%로 WS 평균 {f1(A['ALL'])}%보다 높았고, 25S 마감 판매율도 {f1(AXV('lifestyle','Street','ly_cl_st'))}%로 25S 평균 {f1(LA['ALL'])}%보다 높았습니다. "
              f"26S WS 모델은 모두 Over 핏이라 Street 모델은 모두 {SO} 칸입니다. 이 칸의 26S 판매율은 한국 {f1(CELLV('Street','Over','reg','KOR','st'))}%, 중국 {f1(CELLV('Street','Over','reg','CHN','st'))}%였습니다.",
         ev=[AX("lifestyle", "Street", "cy_n", "26S 모델 수"), AX("lifestyle", "Street", "cy_st", "26S 판매율"), AX("lifestyle", "Street", "ly_cl_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3],
             CELL("Street", "Over", "reg.KOR.st", "한국 26S 판매율"), CELL("Street", "Over", "reg.CHN.st", "중국 26S 판매율")]),
    dict(tag="플란넬 체크 1개에 쏠림",
         text=f"{nm26(TOP)}는 26S 판매율 {f1(CY[TOP]['st'])}%, 판매 {n0(CY[TOP]['sale'])}pcs로 WS 26S 판매의 {f1(top_sale_pct)}%, Street 판매의 {f1(top_in_street)}%를 차지했습니다. "
              f"이 모델을 빼면 Street 26S 판매율은 {f1(st_ex)}%로 WS 평균보다 낮아집니다. Street가 높았던 결과는 플란넬 체크 셔츠 1개의 결과에 가깝습니다.",
         ev=TOPE + [avg_ev[0]]),
    dict(tag="Outdoor × Over · 두 해 낮음",
         text=f"Outdoor(고프코어) 모델 {AXV('lifestyle','Outdoor','cy_n')}개의 판매율은 26S {f1(AXV('lifestyle','Outdoor','cy_st'))}%, 25S 마감 {f1(AXV('lifestyle','Outdoor','ly_cl_st'))}%로 두 해 모두 WS 평균보다 낮았습니다. "
              f"한국에서는 {nm26('3AWSB0463')}의 한국 판매율이 {f1(CY['3AWSB0463']['kor_st'])}%였습니다. 27S 발주에는 Outdoor 모델이 {AXV('lifestyle','Outdoor','ny_n')}개입니다.",
         ev=[AX("lifestyle", "Outdoor", "cy_n", "26S 모델 수"), AX("lifestyle", "Outdoor", "cy_st", "26S 판매율"), AX("lifestyle", "Outdoor", "ly_cl_st", "25S 마감 판매율"),
             S26("3AWSB0463", "kor_st", "26S 한국 판매율"), AX("lifestyle", "Outdoor", "ny_n", "27S 발주 모델 수")]),
    dict(tag="Big&Mega 그래픽 · 신호",
         text=f"등판·대형 로고 셔츠인 {nm26('3AWSB0563')}는 26S 판매율 {f1(CY['3AWSB0563']['st'])}%, {nm26('3AWSB0461')}는 {f1(CY['3AWSB0461']['st'])}%로 둘 다 WS 평균보다 낮았습니다. "
              f"27S에서 중국 발주가 가장 많은 모델은 등판 그래픽 체크 셔츠인 {nm27(B371)}로, 중국 {n0(MM[B371]['ord_chn'])}pcs(중국 27S 발주의 {f1(b371_pct)}%)입니다. 모델 2개의 결과라 신호로만 봅니다.",
         ev=[S26("3AWSB0563", "st", "26S 판매율"), S26("3AWSB0461", "st", "26S 판매율"), E(MM[B371]["ord_chn"], "3AWSS0371 중국 27S 발주(pcs)", "calc.models27"),
             E(b371_pct, "중국 27S 발주 중 3AWSS0371 비중(%)", "계산: 3AWSS0371 중국 발주 ÷ 중국 27S 발주"), E(2, "26S 등판·대형 로고 모델 수", "pack.internal.styles.cy_all (센 수)")]),
]
combos, effects = [], []

cells_note = dict(text=f"26S {SO} 모델 {CELLV('Street','Over','n_cy')}개의 판매율은 {f1(CELLV('Street','Over','st_cy'))}%, Outdoor × Over {CELLV('Outdoor','Over','n_cy')}개는 {f1(CELLV('Outdoor','Over','st_cy'))}%, Oldmoney × Over {CELLV('Oldmoney','Over','n_cy')}개는 {f1(CELLV('Oldmoney','Over','st_cy'))}%였습니다. "
                       f"27S 발주는 {SO} {CNT['so27']}개(한국 {n0(CELLV('Street','Over','reg','KOR','ord'))}pcs, 중국 {n0(CELLV('Street','Over','reg','CHN','ord'))}pcs)와 26S에 없던 칸 {CNT['new27']}개입니다. "
                       f"{SO}의 27S 한국·중국 발주는 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량의 {CELLV('Street','Over','ord_vs_demand')}배입니다.",
                  ev=[CELL("Street", "Over", "n_cy", "26S 모델 수"), CELL("Street", "Over", "st_cy", "26S 판매율"), CELL("Outdoor", "Over", "n_cy", "26S 모델 수"), CELL("Outdoor", "Over", "st_cy", "26S 판매율"),
                      CELL("Oldmoney", "Over", "n_cy", "26S 모델 수"), CELL("Oldmoney", "Over", "st_cy", "26S 판매율"), CELL("Street", "Over", "reg.KOR.ord", "한국 27S 발주(pcs)"),
                      CELL("Street", "Over", "reg.CHN.ord", "중국 27S 발주(pcs)"), CELL("Street", "Over", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")] + CE("so27", "new27"))

# ── PART 2 시장 ──────────────────────────────────────────────────
tmk, mu, ig, br, rd = MK["tmall"], MK["musinsa"], MK["insta"], MK["brands"], MK["red"]
tm = tmk["kw"]
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{K_(k)}.{f}", f"티몰 셔츠 {K_(k)} · {lb}")
MKW = lambda pfx: next(k for k in mu["kw"] if k.startswith(pfx))
MU_ = lambda pfx: R(f"market.musinsa.kw.{MKW(pfx)}", f"무신사 랭킹 {MKW(pfx)} 상품 수")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
NV = PK["naver_kwd"]["top"]
NVE = lambda i, f, label: E(NV[i][f], f"네이버 '{NV[i]['kwd']}' · {label}", f"pack.naver_kwd.top.{i}.{f}") | {"abs": True}
mu_chk_pct = round(mu["kw"][MKW("체크")] * 100 / mu["n"], 1)
p2 = [
    dict(src="티몰", title="중국 티몰 셔츠는 여성 상품이 판매량의 81.1%이고, 블라우스형 장식 셔츠의 상품당 판매량이 평균의 두 배였습니다",
         saw=f"丰潮 API 티몰 셔츠 26S 판매 기간(3/1~8/31) 판매량 상위 상품 중 MLB를 뺀 {n0(tmk['n'])}개의 판매량은 {n0(tmk['qty'])}개였습니다. 여성(女) 상품은 상품 수의 {f1(tm[K_('여성')]['n_pct'])}%, 판매량의 {f1(tm[K_('여성')]['qty_pct'])}%였습니다. "
             f"상품당 판매량을 평균 100으로 놓으면 블라우스형 장식(러플·리본·퍼프 소매) {tm[K_('블라우스')]['per_vs_all']}, 크롭 {tm[K_('크롭')]['per_vs_all']}, Slim {tm[K_('Slim')]['per_vs_all']}, 스트라이프 {tm[K_('스트라이프')]['per_vs_all']}, 체크 {tm[K_('체크')]['per_vs_all']}이었고, 오버핏은 {tm[K_('Over')]['per_vs_all']}로 평균보다 적었습니다.",
         compare="MLB 26S WS는 모두 UNISEX Over 핏이라, 티몰에서 많이 팔린 여성·블라우스형·Slim 셔츠와 겹치지 않습니다. 27S 여성 모델 3개가 이 시장 방향과 같은 쪽입니다.",
         use="28S 중국 여성 모델 수는 2027년 4월 27S 여성 모델 3개의 중국 판매율을 본 뒤 정합니다.",
         ev=[R("market.tmall.n", "티몰 셔츠 상품 수"), R("market.tmall.qty", "티몰 셔츠 판매량"), TR_("여성", "n_pct", "상품 수 비중(%)"), TR_("여성", "qty_pct", "판매량 비중(%)"), E(100, "상품당 판매량 기준값(평균)", "정의")] +
            [TR_(k, "per_vs_all", "상품당 판매량(평균 100)") for k in ("블라우스", "크롭", "Slim", "스트라이프", "체크", "Over")] + CE("wom27"),
         imgs=[x for k in ("블라우스", "체크") for x in tm[K_(k)]["top"][:2]], verdict={"Street": "다름", "체크": "같음", "여성": "같음", "white": "자료 없음"}),
    dict(src="무신사", title="무신사 셔츠 랭킹은 Button-up Shirt가 63.1%이고, 체크·반팔 상품이 13개씩이었습니다",
         saw=f"무신사 셔츠 랭킹 상품은 8/6~8/27에 {mu['n']}개였고, 디자인은 Button-up Shirt가 {mu['design']['Button-up Shirt']['n']}개({f1(mu['design']['Button-up Shirt']['pct'])}%), 가운데 가격은 {n0(mu['design']['Button-up Shirt']['price_med'])}원이었습니다. "
             f"상품명으로는 체크가 {mu['kw'][MKW('체크')]}개({f1(mu_chk_pct)}%), 반팔이 {mu['kw'][MKW('반팔')]}개, 오버핏이 {mu['kw'][MKW('오버')]}개, 옥스포드가 {mu['kw'][MKW('옥스포드')]}개였고, 셔캣은 {mu['kw'][MKW('셔켓')]}개였습니다.",
         compare="체크 셔츠가 랭킹 상품의 5분의 1인 결과는 MLB 26S 플란넬 체크 셔츠의 판매율이 가장 높았던 결과와 같은 쪽입니다. 셔캣은 랭킹에 없었습니다.",
         use="28S 한국 체크 셔츠는 27S 발주 모델(3AWSS0171)을 유지하고, 셔캣은 시장 근거가 없어 새로 더하지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Button-up Shirt.n", "Button-up Shirt 상품 수"), R("market.musinsa.design.Button-up Shirt.pct", "Button-up Shirt 비중(%)"),
             R("market.musinsa.design.Button-up Shirt.price_med", "Button-up Shirt 가운데 가격(원)"), MU_("체크"), E(mu_chk_pct, "무신사 랭킹 중 체크 비중(%)", "계산"), MU_("반팔"), MU_("오버"), MU_("옥스포드"), MU_("셔켓")],
         verdict={"Street": "자료 적음", "체크": "같음", "여성": "자료 없음", "white": "다름"}),
    dict(src="경쟁사", title="경쟁사 셔츠는 여유 핏이 64.7%이고, 스트라이프·체크가 각각 열 개 중 하나 남짓이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 셔츠 {n0(br['n'])}개 중 Feminine 브랜드 상품이 {n0(br['by_lifestyle']['Feminine']['n'])}개였습니다. 핏은 여유(세미오버 이상) {G['axes']['fit']['rows'][0]['mkt']['경쟁사']}%, 레귤러 {G['axes']['fit']['rows'][1]['mkt']['경쟁사']}%였고, "
             f"상품명으로는 스트라이프 {f1(br['kw'][BK('스트라이프')]['pct'])}%, 체크 {f1(br['kw'][BK('체크')]['pct'])}%, 오버·루즈 {f1(br['kw'][BK('오버')]['pct'])}%, 반팔 {f1(br['kw'][BK('반팔')]['pct'])}%였습니다.",
         compare="경쟁사에 여유 핏이 많은 결과는 MLB가 Over 핏 Street 셔츠로 판매율을 낸 결과와 같은 쪽입니다. 다만 경쟁사 상품의 절반 가까이는 여성 브랜드 상품입니다.",
         use="28S Street 셔츠는 Over 핏을 유지하고, 경쟁사 비중은 시장 추가 모델의 핏을 정할 때만 씁니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), R("market.brands.by_lifestyle.Feminine.n", "경쟁사 Feminine 상품 수"),
             E(G["axes"]["fit"]["rows"][0]["mkt"]["경쟁사"], "경쟁사 여유 핏 비중(%)", "gap.axes.fit.rows.0.mkt.경쟁사"), E(G["axes"]["fit"]["rows"][1]["mkt"]["경쟁사"], "경쟁사 레귤러 핏 비중(%)", "gap.axes.fit.rows.1.mkt.경쟁사"),
             BR_("스트라이프"), BR_("체크"), BR_("오버"), BR_("반팔")],
         verdict={"Street": "같음", "체크": "같음", "여성": "같음", "white": "다름"}),
    dict(src="네이버", title="네이버 셔츠 검색량은 상위 키워드 8개가 모두 전년보다 줄었습니다",
         saw=f"26S 판매 기간 네이버 검색량은 '{NV[0]['kwd']}' {n0(NV[0]['cy'])}회(전년 같은 기간 대비 {NV[0]['yoy']}%), '{NV[1]['kwd']}' {n0(NV[1]['cy'])}회({NV[1]['yoy']}%), '{NV[4]['kwd']}' {n0(NV[4]['cy'])}회({NV[4]['yoy']}%)였고, 상위 8개 키워드가 모두 줄었습니다.",
         compare="한국 검색량은 줄었지만 MLB 한국 26S 판매율은 25S 마감보다 높았습니다. 한국 26S 모델이 3개뿐이라 검색량 감소와 같이 보기 어렵습니다.",
         use="28S 한국 물량은 27S 발주 3,100pcs를 유지합니다.",
         ev=[NVE(0, "cy", "검색량"), NVE(0, "yoy", "전년 대비(%)"), NVE(1, "cy", "검색량"), NVE(1, "yoy", "전년 대비(%)"), NVE(4, "cy", "검색량"), NVE(4, "yoy", "전년 대비(%)"),
             E(8, "네이버 상위 키워드 수", "pack.naver_kwd.top"), R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), E(3, "한국 26S 모델 수", "pack.internal.summary.KOR.cy.styles")],
         verdict={"Street": "자료 없음", "체크": "자료 없음", "여성": "자료 없음", "white": "자료 없음"}),
    dict(src="인스타", title="인스타 셔츠 착장은 여유 핏이 89.8%이고, 패턴은 스트라이프가 체크보다 두 배 많았습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 게시물에서 Button-up Shirt {ig['design']['dist']['Button-up Shirt']}%, Oxford Button-down Shirt {ig['design']['dist']['Oxford Button-down Shirt']}%, Blouse {ig['design']['dist']['Blouse']}%였습니다. "
             f"패턴은 stripe {ig['pattern']['dist']['stripe']}%, check {ig['pattern']['dist']['check']}%였고, 핏은 여유(세미오버 이상)가 {ig['fit']['dist']['여유(세미오버+)']}%였습니다.",
         compare="여유 핏이 대부분인 결과는 MLB Over 핏 Street 셔츠와 같은 쪽입니다. 27S MLB 체크 모델은 4개, 스트라이프 모델은 2개라 인스타 패턴 순서와 반대입니다.",
         use="28S 패턴 구성은 2027년 4월 27S 체크·스트라이프 모델 판매율을 비교한 뒤 정합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.dist.Button-up Shirt", "Button-up Shirt 비중(%)"),
             R("market.insta.design.dist.Oxford Button-down Shirt", "Oxford 비중(%)"), R("market.insta.design.dist.Blouse", "Blouse 비중(%)"), R("market.insta.pattern.dist.stripe", "stripe 비중(%)"),
             R("market.insta.pattern.dist.check", "check 비중(%)"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), E(2, "27S 스트라이프 모델 수", "calc.models27 (센 수)")] + CE("chk27"),
         verdict={"Street": "같음", "체크": "다름", "여성": "같음", "white": "다름"}),
    dict(src="RED", title="RED 셔츠 착장 게시물은 Blouse가 54.4%였습니다",
         saw=f"샤오훙수(RED) 26S 판매 기간 셔츠 게시물 {rd['season']['posts']}건(계정 {rd['season']['authors']}개) 중 Blouse가 {rd['season']['design']['dist']['Blouse']}%, Button-up Shirt가 {rd['season']['design']['dist']['Button-up Shirt']}%였고, 핏은 여유(세미오버 이상) {rd['season']['fit']['dist']['여유(세미오버+)']}%, 레귤러 {rd['season']['fit']['dist']['레귤러']}%였습니다.",
         compare="중국 착장에서 Blouse가 절반을 넘는 결과는 티몰 블라우스형 셔츠의 상품당 판매량이 많았던 결과와 같습니다. MLB 26S에는 Blouse 모델이 없었습니다.",
         use="시장 추가 Oldmoney × Semi Over 모델은 Blouse 디테일을 넣은 여성 셔츠로 잡습니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.authors", "RED 계정 수"), R("market.red.season.design.dist.Blouse", "Blouse 비중(%)"),
             R("market.red.season.design.dist.Button-up Shirt", "Button-up Shirt 비중(%)"), R("market.red.season.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "레귤러 핏 비중(%)")],
         verdict={"Street": "자료 적음", "체크": "자료 적음", "여성": "같음", "white": "다름"}),
]

claims = [
    dict(key="Street", claim="Over 핏 Street 셔츠는 두 해 판매율이 높다", own="26S·25S 마감 모두 평균보다 높음(26S는 플란넬 체크 1개 쏠림)", action=f"27S {SO} 모델 {CNT['so27']}개를 28S에 유지"),
    dict(key="체크", claim="체크 셔츠는 시장에서 꾸준히 팔린다", own="26S 판매율 1위가 플란넬 체크 1개(모델 1개, 신호)", action=f"27S 체크 모델 {CNT['chk27']}개의 2027년 4월 판매율을 먼저 확인"),
    dict(key="여성", claim="여성·블라우스형 셔츠가 중국 시장의 중심이다", own="26S 여성 모델 없음(자사 판매 근거 없음)", action=f"27S 여성 모델 {CNT['wom27']}개 유지, 시장 추가 Oldmoney 블라우스형 1개를 시험 물량으로 더함"),
    dict(key="white", claim="white 셔츠는 시장에서 가장 많다", own="26S white 판매율은 한국·중국 모두 평균보다 낮음(중국 25S는 높아 엇갈림)", action="27S white 발주 비중을 유지하고 27S 판매율로 다시 판단"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same, diff = sum(v == "같음" for v in vs.values()), sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")
claims[2]["grade"] = "시장만(자사 판매 없음)"

# ── PART 4 구성 · 추천 묶음 ─────────────────────────────────────
ROWS = PL["rows"]
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개는 라벨 판정 칸이 비어 있어 모두 '근거 없음'으로 판정됐고, 제외 후보·확대 후보가 없습니다. "
                     f"그래서 28S 구성은 라이프스타일 × 핏 칸으로 나눠 {SO} {CNT['so27']}개와 26S에 없던 칸 {CNT['new27']}개를 모두 유지합니다.",
                ev=CE("n27", "so27", "new27"))
p4_qty = dict(text=f"27S 발주 모델 {CNT['n27']}개의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + CE("n27"))
GDEF = [
    (f"{SO} (체크·스트라이프·빅럭스)", so27,
     f"Street 셔츠 판매율이 26S {f1(AXV('lifestyle','Street','cy_st'))}%, 25S 마감 {f1(AXV('lifestyle','Street','ly_cl_st'))}%로 두 해 모두 WS 평균보다 높았습니다. 다만 26S는 {nm26(TOP)} 1개가 Street 판매의 {f1(top_in_street)}%였습니다.",
     [AX("lifestyle", "Street", "cy_st", "26S 판매율"), AX("lifestyle", "Street", "ly_cl_st", "25S 마감 판매율"), TOPE[3], ONE],
     [c for c in CY if CY[c]["labels"].get("lifestyle") == "Street"]),
    ("26S에 없던 칸 (Oldmoney × Comfortable · Semi Over)", new27,
     f"이 {CNT['new27']}개는 26S 판매가 없는 칸이고, 그중 {CNT['wom27']}개는 여성 모델입니다. 티몰 셔츠 판매량의 {f1(tm[K_('여성')]['qty_pct'])}%가 여성 상품이었고, RED 착장 게시물은 Blouse가 {rd['season']['design']['dist']['Blouse']}%였습니다.",
     CE("new27", "wom27") + [TR_("여성", "qty_pct", "판매량 비중(%)"), R("market.red.season.design.dist.Blouse", "RED Blouse 비중(%)")],
     ["3AWSM0263"]),
]
rec_groups = []
for title, mm, why, wev, ev26 in GDEF:
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    qev = [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 " + ", ".join(f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0) + "로 추천합니다. " + \
        ("2027년 4월 27S 판매율이 WS 평균보다 높은 모델부터 리오더합니다." if mm is so27 else "26S 판매 근거가 없어 2027년 4월 27S 판매율을 본 뒤 28S 물량을 정합니다.")
    rec_groups.append(dict(title=title, region=" · ".join(RN_[r] for r in ("KOR", "CHN") if q28[r] > 0), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 제외 후보가 없어 옮길 물량이 없고, 아래 두 묶음은 판매 근거가 있는 {SO}와 근거가 없는 새 칸으로 나눈 것입니다.",
                 ev=CE("judged"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def MX(r, fam):
    return next((i, x) for i, x in enumerate(CO["mix27"][r]) if x["family"] == fam)


MR = lambda r, fam, field, label: R(f"color.mix27.{r}.{MX(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")
MKC = CO["market"]
GC = {r["value"]: (i, r) for i, r in enumerate(G["axes"]["color"]["rows"])}
GCE = lambda fam, src: E(GC[fam][1]["mkt"][src], f"{src} {fam} 비중(%)", f"gap.axes.color.rows.{GC[fam][0]}.mkt.{src}")
color_blocks = [
    dict(tag="white · 두 지역 낮음(중국 엇갈림)",
         text=f"white 컬러 단위(스타일 × 컬러)의 26S 판매율은 한국 {f1(FV('KOR','white','st'))}%(한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','white','st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)로 두 지역 모두 평균보다 낮았습니다. "
              f"중국 25S 상품 누적 판매율은 {f1(FV('CHN','white','ly_st'))}%로 평균 {f1(CO['region']['CHN']['ly_avg'])}%보다 높아 '엇갈림'입니다. 그런데 27S 발주의 white 비중은 한국 {f1(MX('KOR','white')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','white')[1]['ord_pct'])}%입니다.",
         ev=[FR("KOR", "white", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균"), FR("CHN", "white", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균"),
             FR("CHN", "white", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.ly_avg", "중국 컬러 단위 25S 평균"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="blue · 26S 판매 없음",
         text=f"26S WS에는 blue 컬러 단위가 없었는데, 27S 발주의 blue 비중은 한국 {f1(MX('KOR','blue')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['ord_pct'])}%로 가장 큽니다. "
              f"반대로 26S 중국 navy 컬러 단위 1개는 판매율 {f1(FV('CHN','navy','st'))}%, 한국 navy는 {f1(FV('KOR','navy','st'))}%였지만 27S navy 발주는 없습니다.",
         ev=[MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), FR("CHN", "navy", "st", "26S 판매율"), FR("KOR", "navy", "st", "26S 판매율"), E(1, "중국 navy 컬러 단위 수", "calc.color.region.CHN.fam.navy.n")]),
    dict(tag="시장 컬러",
         text=f"white는 시장에서 가장 많았습니다. 경쟁사 셔츠 {n0(MKC['competitors']['all']['n'])}개 중 white {MKC['competitors']['all']['dist']['white']}%, 무신사 랭킹 white {MKC['musinsa']['dist']['white']}%, 인스타 게시물 white {MKC['insta']['season']['dist']['white']}%, RED 게시물 white {MKC['red']['dist']['white']}%였습니다. "
              f"blue는 경쟁사 {MKC['competitors']['all']['dist']['blue']}%, 무신사 {MKC['musinsa']['dist']['blue']}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n"), E(MKC["competitors"]["all"]["dist"]["white"], "경쟁사 white 비중(%)", "calc.color.market.competitors.all.dist.white"),
             E(MKC["musinsa"]["dist"]["white"], "무신사 white 비중(%)", "calc.color.market.musinsa.dist.white"), E(MKC["insta"]["season"]["dist"]["white"], "인스타 게시물 white 비중(%)", "calc.color.market.insta.season.dist.white"), E(MKC["red"]["dist"]["white"], "RED 게시물 white 비중(%)", "calc.color.market.red.dist.white"),
             E(MKC["competitors"]["all"]["dist"]["blue"], "경쟁사 blue 비중(%)", "calc.color.market.competitors.all.dist.blue"), E(MKC["musinsa"]["dist"]["blue"], "무신사 blue 비중(%)", "calc.color.market.musinsa.dist.blue")]),
    dict(tag="28S 컬러 물량",
         text="두 해 모두 확인된 컬러 계열이 없어 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. white와 blue 비중은 2027년 4월 27S 컬러별 판매율을 본 뒤 다시 정합니다.",
         ev=[], nocheck=True),
]
top_color = dict(text=f"white 셔츠의 26S 판매율이 한국 {f1(FV('KOR','white','st'))}%, 중국 {f1(FV('CHN','white','st'))}%로 두 지역 모두 평균보다 낮았지만 중국 25S는 높았기 때문에, 28S white 비중은 27S 발주(한국 {f1(MX('KOR','white')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','white')[1]['ord_pct'])}%)대로 두고 27S 판매율로 다시 정합니다. "
                      f"26S에 판매가 없던 blue가 27S 발주의 한국 {f1(MX('KOR','blue')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['ord_pct'])}%라 함께 확인합니다.",
                 ev=[FR("KOR", "white", "st", "26S 판매율"), FR("CHN", "white", "st", "26S 판매율"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"),
                     MR("KOR", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)")])

# ── 맨 위 결론 · PART 5 ─────────────────────────────────────────
top_new = [
    dict(text=f"Street 셔츠 판매율이 26S {f1(AXV('lifestyle','Street','cy_st'))}%, 25S 마감 {f1(AXV('lifestyle','Street','ly_cl_st'))}%로 두 해 모두 WS 평균보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 유지하고 {SO} {CNT['so27']}개를 구성의 중심에 둡니다. "
              f"다만 26S Street 판매의 {f1(top_in_street)}%는 플란넬 체크 1개({TOP})였고 이 모델을 빼면 Street 판매율은 {f1(st_ex)}%이므로, 리오더는 2027년 4월 27S 체크 모델 판매율을 본 뒤 정합니다.",
         ev=[AX("lifestyle", "Street", "cy_st", "26S 판매율"), AX("lifestyle", "Street", "ly_cl_st", "25S 마감 판매율"), TOPE[3], TOPE[4], ONE] + CE("judged", "so27")),
    dict(text=f"27S에 새로 생긴 Oldmoney × Comfortable·Semi Over 칸의 모델 {CNT['new27']}개(중국 {n0(q(new27, 'CHN'))}pcs)는 26S 판매가 없기 때문에, 28S에도 27S 발주대로 두고 2027년 4월 27S 판매율로 다시 판단합니다. "
              f"그중 여성 모델 {CNT['wom27']}개는 티몰 셔츠 판매량의 {f1(tm[K_('여성')]['qty_pct'])}%가 여성 상품인 시장과 같은 방향입니다.",
         ev=CE("new27", "wom27") + [QE(new27, "CHN", "27S 새 칸 모델 중국 발주(pcs)"), TR_("여성", "qty_pct", "판매량 비중(%)")]),
    top_color,
    dict(text=f"중국 27S 발주 {n0(mv['CHN']['total27'])}pcs는 26S 중국 입고 {n0(SUM['CHN']['cy']['stor'])}pcs보다 {f1(chn_up)}% 많고, 그중 체크 모델 {CNT['chk27']}개가 {f1(chk_chn_pct)}%({n0(chk_chn)}pcs)이기 때문에, 중국 리오더는 체크 모델 판매율을 먼저 봅니다. "
              f"한국 27S 발주 모델 {CNT['kor27']}개는 모두 {SO}이고 한국 물량은 {n0(TOTK)}pcs입니다.",
         ev=[R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), SUMR("CHN", "cy", "stor", "26S 중국 입고(pcs)"), E(chn_up, "중국 27S 발주가 26S 중국 입고보다 많은 비율(%)", "계산: 27S 발주 ÷ 26S 입고 − 1"),
             E(chk_chn_pct, "중국 27S 발주 중 체크 모델 비중(%)", "계산"), E(chk_chn, "체크 모델 중국 27S 발주(pcs)", "calc.models27 (27S 발주 합계)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)")] + CE("chk27", "kor27")),
]
p5 = [
    dict(text=f"27S 발주의 white 비중은 한국 {f1(MX('KOR','white')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','white')[1]['ord_pct'])}%이고, 26S white 판매율은 한국 {f1(FV('KOR','white','st'))}%, 중국 {f1(FV('CHN','white','st'))}%로 두 지역 평균보다 낮았습니다. "
              "2027년 4월 27S white 판매율이 지역 평균보다 낮으면 28S white 비중을 줄일지 정합니다.",
         ev=[MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"), FR("KOR", "white", "st", "26S 판매율"), FR("CHN", "white", "st", "26S 판매율")]),
    dict(text=f"{nm27(B371)}의 중국 발주는 {n0(MM[B371]['ord_chn'])}pcs로 27S WS 중 가장 많습니다. 26S 등판·대형 로고 셔츠 2개의 판매율은 {f1(CY['3AWSB0563']['st'])}%, {f1(CY['3AWSB0461']['st'])}%로 WS 평균보다 낮았습니다. "
              "2027년 4월 이 모델의 중국 판매율이 WS 중국 평균보다 낮으면 28S 물량을 줄일지 정합니다.",
         ev=[E(MM[B371]["ord_chn"], "3AWSS0371 중국 27S 발주(pcs)", "calc.models27"), S26("3AWSB0563", "st", "26S 판매율"), S26("3AWSB0461", "st", "26S 판매율"), E(2, "26S 등판·대형 로고 모델 수", "pack.internal.styles.cy_all (센 수)")]),
    dict(text="2027년 4월 27S 판매율로는 26S에 없던 Semi Over·Comfortable 핏 모델, 여성 모델, blue 컬러를 확인합니다.", ev=[], nocheck=True),
]
rules = ["WS는 이너 라벨 칸이 비어 있어 라벨값·조합 판정을 하지 않았습니다. 27S 모델 판정은 모두 '근거 없음'이고, 28S 물량은 27S 발주와 같습니다.",
         "라이프스타일 × 핏: 26S 판매율이 WS 평균보다 높고 25S 마감에도 같은 라이프스타일이 평균보다 높으면 '두 해'로 봅니다. 모델이 1~2개면 '신호'입니다.",
         "컬러: 컬러 계열은 26S 컬러 단위가 5개 이상이고 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 봅니다."]
gaps = ["WS 26S·27S 모델은 이너 라벨 칸(형태·조직·그래픽 등)이 비어 있어 컬럼별 라벨 판정을 하지 못했습니다.",
        "26S WS 모델은 모두 UNISEX Over 핏이라, 27S Semi Over·Comfortable 모델 4개와 여성 모델 3개는 26S 판매로 판단하지 못했습니다.",
        "26S·25S 기장 칸은 모두 TBA입니다.",
        "한국 26S 판매 모델은 3개뿐이라 한국 결과는 모두 신호입니다.",
        "티몰 셔츠 상위 상품에는 여성 블라우스가 많아, MLB UNISEX 셔츠와 같은 시장으로 보기 어렵습니다.",
        "WS에는 중국 매장 조사(VOC) 자료가 없습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라이프스타일 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"Street 셔츠 판매율이 26S·25S 마감 두 해 모두 WS 평균보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 유지하고 {SO} {CNT['so27']}개를 중심에 둡니다.",
    f"· 쏠림 — 26S Street 판매의 {f1(top_in_street)}%는 플란넬 체크 1개였고, 이 모델을 빼면 Street 판매율은 {f1(st_ex)}%입니다.",
    f"· 물량 — 제외 후보가 없어 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 새 칸 — 26S 판매가 없는 Oldmoney × Comfortable·Semi Over 모델 {CNT['new27']}개는 27S 판매율로 다시 판단합니다.",
    f"· 컬러 — 26S white 판매율은 두 지역 모두 평균보다 낮았지만 27S 중국 발주의 {f1(MX('CHN','white')[1]['ord_pct'])}%가 white입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "so27", "new27") + TOPE[3:6] + [R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)")])

out = dict(stem=STEM, title="WS 28S — 라이프스타일로 본 26S 판매와 28S 구성", as_of="2026-12-21", top1_label="새 칸",   # ne_build_ui 맨 위 둘째 줄 이름(기본 '원단')
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question="28S white 비중을 27S 발주보다 줄일까?", options=["2027년 4월 27S 판매율을 보고 정합니다", "27S 발주대로 둡니다"], recommend="2027년 4월 27S 판매율을 보고 정합니다", why=p5[0]["text"]),
               dict(question="등판 그래픽 체크 셔츠(3AWSS0371)의 28S 중국 물량을 줄일까?", options=["2027년 4월 27S 중국 판매율을 보고 정합니다", "27S 발주대로 둡니다"], recommend="2027년 4월 27S 중국 판매율을 보고 정합니다", why=p5[1]["text"]),
           ],
           cut_note=dict(text=f"WS에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, {"top_in_street": top_in_street, "st_ex": st_ex, "chn_up": chn_up, "chk_chn_pct": chk_chn_pct})
