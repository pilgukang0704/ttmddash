"""12/22 새 판 용품 SBC(스트럭처 볼캡) FW 원고 — 26F 판매(진행 중) → 27F RAW → 27FW 방향.
공용 생성기 scripts/ne_write_acc.py · 모자 보조 scripts/ne_write_hat_kit.py · 의류 원고 도구 scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/SBC.json 만 쓴다.
SBC 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 5개, 27F RAW 3개(모두 새 품번, 선발주 없음). 26F 판매 1위 베이직 컬러 스웨이드(Oldmoney × A Fit)가 만든 호조 칸에는 27F RAW 확대 후보 1개가 있다.
- 한국 판매량이 25F 같은 주보다 크게 줄었고(한국 판매율도 낮음), 중국 판매율은 25F 같은 주보다 높다.
- 시장 추가 2묶음: Oldmoney × A Fit canvas(경쟁사 Oldmoney·RED), Sportive × B Fit Five-panel Cap(경쟁사 Sportive·인스타) — 시험 상한 안에서만.
- 컬러: 두 해 모두 지역 평균보다 높은 계열이 없다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SBC python scripts/ne_write_SBC_FW.py  →  analysis/new/SBC.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, md, grade_claims
from ne_write_hat_kit import fix_more, nm, ST, qty_pool, pool_block, pool_rules
from ne_write_hat_kit import AP, ud, accp_get as _ag   # 12/22 용품 v2: 기간 판매 계산값(accp)
X_ap = lambda path: _ag('SBC', path)
from ne_fw_lower import n0

A = Acc("SBC", "스트럭처 볼캡")
X = A.X
S26, S25, S27, PLAN, SW, S26A, WK = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A, X.WK
CNT, MK = X.CNT, X.MK
sn, sw, yoy = X.st_now, X.st_sw, X.yoy
GA = X.GA
LEAD = A.lead
ADDS = X.ADDS
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
LB = lambda s, k: (s.get("labels") or {}).get(k)
cellof = lambda s: (LB(s, "lifestyle"), LB(s, "FIT_INFO1"))
SU = TOP[0]                                                        # 베이직 컬러 스웨이드
WL = next(s for s in TOP if cellof(s) == ("Wellness", "U Fit"))    # 페미닌 웰니스
MUP = next(m for m in X.M if (m["lifestyle"], m["fit"]) == ("Oldmoney", "A Fit"))
MUF = next(m for m in X.M if (m["lifestyle"], m["fit"]) == ("Sportive", "U Fit"))
MBF = next(m for m in X.M if (m["lifestyle"], m["fit"]) == ("Sportive", "B Fit"))
ai = {(a["lifestyle"], a["fit"]): i for i, a in enumerate(ADDS)}
iC, iF = ai[("Oldmoney", "A Fit")], ai[("Sportive", "B Fit")]
GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")
AE = lambda b, i, path, lb, kind="q": getattr(b, kind)(_dig(ADDS[i], path), lb, f"gap.adds.{i}.{path}")
SUMS = X.SUMM


def _dig(o, path):
    for p in path.split("."):
        o = o[p]
    return o


def YO(b, r, lb):
    return b.p(abs(yoy[r]), lb, f"pack.internal.summary.{ {'ALL': 'TTL'}.get(r, r) }.sale_yoy_same_week_pct (절댓값)")


def trial_sum(b, i, lb):
    t = ADDS[i]["trial"]
    return b.q(sum(v["total"] for v in t.values()), lb, f"gap.adds.{i}.trial (지역 total 합)")


# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26A} 스트럭처 볼캡 판매율은 전체 {b.p(sn['ALL'], f'전체 · {S26A} 판매율(%)', 'pack.internal.summary.TTL.cy.st')}%로 {SW} {b.p(sw['ALL'], f'전체 · {SW} 판매율(%)', 'pack.internal.summary.TTL.ly_same_week.st')}%보다 조금 높습니다. "
    f"한국 판매율은 {b.p(sn['KOR'], f'한국 · {S26A} 판매율(%)', 'pack.internal.summary.KOR.cy.st')}%로 {SW} {b.p(sw['KOR'], f'한국 · {SW} 판매율(%)', 'pack.internal.summary.KOR.ly_same_week.st')}%보다 낮고, "
    f"중국 판매율은 {b.p(sn['CHN'], f'중국 · {S26A} 판매율(%)', 'pack.internal.summary.CHN.cy.st')}%로 {SW} {b.p(sw['CHN'], f'중국 · {SW} 판매율(%)', 'pack.internal.summary.CHN.ly_same_week.st')}%보다 높습니다. "
    f"판매량은 {SW}보다 전체 {YO(b, 'ALL', f'전체 · {SW} 대비 판매량 감소율(%)')}%, 한국 {YO(b, 'KOR', f'한국 · {SW} 대비 판매량 감소율(%)')}%, 중국 {YO(b, 'CHN', f'중국 · {SW} 대비 판매량 감소율(%)')}% 줄었습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개로 {S25} {b.n(SUMS['TTL']['ly_close']['styles'], f'{S25} 모델 수', 'pack.internal.summary.TTL.ly_close.styles')}개보다 적었고, "
    f"{S27} RAW 모델은 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개입니다. {S27} RAW 모델은 모두 새 품번이고 아직 {S27} 선발주가 없습니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=5)
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Oldmoney × A Fit 칸은 한국 판매율 {A.AR(b, 'KOR', 'Oldmoney', 'A Fit', 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, 'KOR', 'Oldmoney', 'A Fit', 'woc', '재고 주수(주)')}주, "
    f"중국 {A.AR(b, 'CHN', 'Oldmoney', 'A Fit', 'st', '기간 판매율(%)')}%·{A.AR(b, 'CHN', 'Oldmoney', 'A Fit', 'woc', '재고 주수(주)')}주로 두 지역 모두 호조입니다. "
    f"Wellness × U Fit 칸은 한국 판매율 {A.AR(b, 'KOR', 'Wellness', 'U Fit', 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, 'KOR', 'Wellness', 'U Fit', 'woc', '재고 주수(주)')}주로 "
    f"한국 가운데값({A.med(b, 'KOR', 'st', '기간 판매율 가운데값(%)')}%·{A.med(b, 'KOR', 'woc', '재고 주수 가운데값(주)')}주)보다 판매율이 낮고 재고 주수가 길어 부진입니다. "
    f"Sportive × B Fit 칸은 한국 판매율 {A.AR(b, 'KOR', 'Sportive', 'B Fit', 'st', '기간 판매율(%)')}%로 보통이고, 중국에는 {S26} 판매 이력이 없습니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 3개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {LB(s, 'lifestyle')} × {LB(s, 'FIT_INFO1')}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:3]) +
    f"입니다. 1위 {nm(SU)}는 한국 판매율 {ST(b, SU, 'kor_st', '한국 판매율(%)')}%, 중국 판매율 {ST(b, SU, 'chn_st', '중국 판매율(%)')}%로 두 지역 모두 지역 평균보다 높았고, "
    f"이 모델이 Oldmoney × A Fit 호조 칸을 만들었습니다. 같은 칸의 {S27} RAW 모델은 {MUP['name']}({MUP['code']}) {b.n(1, '같은 칸 RAW 모델 수', 'calc.models27 (센 수)')}개입니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"{S26}에 판매가 있었는데 {S27} RAW에 모델이 없는 칸은 Wellness × U Fit({nm(WL)} {ST(b, WL, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)입니다. 이 칸은 한국 부진·중국 보통이라 다시 넣지 않습니다. "
    f"{S27} RAW의 Sportive × U Fit({MUF['name']})은 {S26} 판매 이력이 없는 칸이라 품목 모델당 평균 물량으로 계산합니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
tm, mu, ig, rd, br = MK["tmall"], MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
rv = {t["theme"]: t for t in mu["reviews"]}
VK = ("five", "canvas")
p2 = []
b = Blk()
gk = tkn("그래픽")
p2.append(dict(src="티몰", title="티몰 스트럭처 볼캡은 그래픽 상품이 판매량의 2할을 넘었습니다",
               saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 스트럭처 볼캡 신상 판매량 상위 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
                   f"그래픽(印花·图案·字母) 상품은 상품 수의 {b.p(TK[gk]['n_pct'], '티몰 그래픽 · 상품 수 비중(%)', f'calc.market.tmall.kw.{gk}.n_pct')}%, 판매량의 {b.p(TK[gk]['qty_pct'], '티몰 그래픽 · 판매량 비중(%)', f'calc.market.tmall.kw.{gk}.qty_pct')}%였고, "
                   f"상품당 판매량은 전체 평균을 {b.n(100, '상품당 판매량 기준값(전체 평균)', '정의')}으로 놓으면 {b.n(TK[gk]['per_vs_all'], '티몰 그래픽 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{gk}.per_vs_all')}이었습니다.",
               compare=f"MLB {S26} 중국 기간 판매는 {n0(X_ap('regions.CHN.item.cy.sale'))}pcs로 {S25} 같은 기간보다 {f1(abs(X_ap('regions.CHN.item.growth')))}% {ud('SBC', 'regions.CHN.item.growth')}았습니다. 티몰 그래픽 상품의 상품당 판매량은 전체 평균과 비슷해, 그래픽 여부가 판매를 가르지는 않았습니다.",
               use=f"{PLAN} 중국 구성은 Oldmoney × A Fit 호조 칸을 중심에 두고, 그래픽 사양은 {S27} RAW 아트웍 모델 판매를 보고 정합니다.",
               ev=list(b.ev) + [X.now_ev[2], X.sw_ev[2]], imgs=TK[gk]["top"][:3], verdict={k: "자료 없음" for k in VK}))
b = Blk()
p2.append(dict(src="무신사", title="무신사 볼캡 후기는 핏·사이즈 이야기가 가장 많았습니다",
               saw=f"무신사 볼캡 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 후기 {b.n(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 "
                   f"핏·사이즈(깊이·둘레)를 말한 후기가 {b.p(rv['핏·사이즈']['mention_pct'], '핏·사이즈 언급 비중(%)', 'calc.market.musinsa.reviews')}%, 색상이 {b.p(rv['색상']['mention_pct'], '색상 언급 비중(%)', 'calc.market.musinsa.reviews')}%였습니다.",
               compare="무신사 볼캡 랭킹은 스트럭처 볼캡과 언스트럭처 볼캡이 섞여 있어 디자인 비중은 비교하지 않고 후기만 참고했습니다.",
               use=f"{PLAN} 상세 페이지에 A Fit·B Fit·U Fit의 크라운 깊이·챙 길이 치수를 나란히 적습니다.",
               ev=list(b.ev), verdict={k: "자료 없음" for k in VK}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 스트럭처 볼캡은 Five-panel Cap과 canvas 소재가 1할을 넘었습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 볼캡 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Baseball Cap {GEV(b, 'design', 'Baseball Cap', '경쟁사', '경쟁사 Baseball Cap 비중(%)')}%, "
                   f"Five-panel Cap {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%였고, 소재는 canvas {GEV(b, 'mat', 'canvas', '경쟁사', '경쟁사 canvas 비중(%)')}%였습니다. "
                   f"Oldmoney(Premium) 브랜드 상품만 보면 canvas가 {AE(b, iC, 'gap_max', 'Oldmoney · canvas 차이(%p)', 'p')}%p, Sportive 브랜드 상품만 보면 Five-panel Cap이 {AE(b, iF, 'gap_max', 'Sportive · Five-panel Cap 차이(%p)', 'p')}%p MLB보다 많았습니다.",
               compare=f"MLB {S27} RAW는 Baseball Cap {G28(b, 'design', 'Baseball Cap', f'MLB {S27} RAW Baseball Cap 비중(%)')}%이고 canvas·Five-panel Cap 모델이 없습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"canvas는 Oldmoney × A Fit에, Five-panel Cap은 Sportive × B Fit에 시장 추가 모델로 두고, 물량은 시험 상한 안에서만 넣습니다.",
               ev=list(b.ev), verdict={"five": "같음", "canvas": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 볼캡 게시물의 Five-panel Cap 비중이 1할을 넘었습니다",
               saw=f"인스타 {S26} 기간({md(X.iwin[0])}부터) 볼캡 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Baseball Cap {GEV(b, 'design', 'Baseball Cap', '인스타', '인스타 Baseball Cap 비중(%)')}%, Five-panel Cap {GEV(b, 'design', 'Five-panel Cap', '인스타', '인스타 Five-panel Cap 비중(%)')}%였습니다.",
               compare=f"인스타 canvas 소재 게시물은 {GEV(b, 'mat', 'canvas', '인스타', '인스타 canvas 비중(%)')}%로 10%에 못 미쳤습니다.",
               use=f"{PLAN} Sportive × B Fit Five-panel Cap 시장 추가 모델의 근거로 씁니다.",
               ev=list(b.ev), verdict={"five": "같음", "canvas": "다름"}))
b = Blk()
p2.append(dict(src="RED", title="RED 볼캡 게시물은 대부분 Baseball Cap이었고, canvas 소재가 1할을 넘었습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 볼캡 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Baseball Cap {GEV(b, 'design', 'Baseball Cap', 'RED', 'RED Baseball Cap 비중(%)')}%, 소재는 canvas {GEV(b, 'mat', 'canvas', 'RED', 'RED canvas 비중(%)')}%, "
                   f"컬러는 black {b.p(rd['color']['dist']['black'], 'RED black 비중(%)', 'calc.market.red.season.color.dist.black')}%였습니다.",
               compare=f"RED Five-panel Cap 게시물은 {GEV(b, 'design', 'Five-panel Cap', 'RED', 'RED Five-panel Cap 비중(%)')}%였습니다. MLB {S26} 중국 판매에서 두 해 모두 평균보다 판매율이 높았던 컬러는 없습니다.",
               use=f"{PLAN} Oldmoney × A Fit canvas 시장 추가 모델의 근거로 씁니다.",
               ev=list(b.ev), verdict={"five": "다름", "canvas": "같음"}))

claims = grade_claims([
    dict(key="five", claim="시장 스트럭처 볼캡에는 Five-panel Cap이 1할 넘게 있다", own=f"MLB {S26}·{S27} RAW 모두 Five-panel Cap 모델 없음(자사 근거 없음)", action="Sportive × B Fit에 시장 추가 모델 1개를 시험 상한 안에서만 넣음"),
    dict(key="canvas", claim="경쟁사·RED 볼캡은 canvas 소재가 1할을 넘는다", own=f"MLB {S26}·{S27} RAW 모두 canvas 모델 없음, {S26} 판매 1위는 스웨이드", action="Oldmoney × A Fit에 시장 추가 모델 1개를 시험 상한 안에서만 넣음"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} RAW 모델 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
    f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개이고 제외 후보는 없습니다. "
    f"확대 후보는 Oldmoney × A Fit의 {MUP['name']}, 근거 없음은 {S26} 판매 이력이 없는 Sportive × U Fit의 {MUF['name']}입니다."), qty=qty_pool(A))
rec_groups_ = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {b.n(CNT['judged'], f'판정한 {S27} RAW 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 "
                  f"두 지역 호조인 Oldmoney × A Fit 칸 모델입니다. 시장 추가 모델 {b.n(len(ADDS), '시장 추가 묶음 수', 'gap.adds (센 수)')}개는 PART 5에서 시험 상한으로 정합니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"BRIM": "챙 길이", "GRAPHIC": "그래픽", "WASHED": "워싱", "FIT_INFO1": "핏", "PRICE_BAND": "가격대"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26} 판매 1위 {nm(SU)}({SU['part_cd']})가 만든 Oldmoney × A Fit 칸은 모델 한 주당 기간 판매가 한국 {AP(b, 'SBC', 'regions.KOR.cells[Oldmoney|A Fit].cy.wk_avg', '한국 · Oldmoney × A Fit · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·중국 {AP(b, 'SBC', 'regions.CHN.cells[Oldmoney|A Fit].cy.wk_avg', '중국 · Oldmoney × A Fit · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 두 지역 모두 호조이고, "
    f"같은 칸 {S27} RAW {MUP['name']}({MUP['code']})가 확대 후보입니다. "
    f"칸 계산식 물량은 한국 {A.AR(b, 'KOR', 'Oldmoney', 'A Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs, 중국 {A.AR(b, 'CHN', 'Oldmoney', 'A Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs입니다. "
    f"{S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았던 컬러가 한국·중국 모두 없어, 새 컬러는 정하지 않고 {S26} 같은 칸 컬러에서 시작합니다.")
b = Blk()
d2 = b.out(
    f"방향 2(시장에 있는데 MLB에 없는 상품): canvas 소재는 경쟁사 Oldmoney 브랜드에서 MLB보다 {AE(b, iC, 'gap_max', 'Oldmoney · canvas 차이(%p)', 'p')}%p 많고 RED({GEV(b, 'mat', 'canvas', 'RED', 'RED canvas 비중(%)')}%)에서도 10%를 넘었습니다. "
    f"Oldmoney × A Fit에 canvas 모델 {AE(b, iC, 'n', 'canvas 시장 추가 모델 수', 'n')}개를 넣으면 시험 상한은 한국 {AE(b, iC, 'trial.KOR.total', 'canvas 시험 상한 · 한국(pcs)')}pcs, 중국 {AE(b, iC, 'trial.CHN.total', 'canvas 시험 상한 · 중국(pcs)')}pcs입니다"
    f"(참고 모델 {ADDS[iC]['ref']['name']}의 {S26} 판매 ÷ 판매 주수 {AE(b, iC, 'ref_weekly.KOR.weeks', '참고 모델 판매 주수(주)', 'n')}주 × 리드타임 {b.n(LEAD, '리드타임(주)', 'calc.plan.acc.lead_weeks')}주). "
    f"Five-panel Cap은 경쟁사 Sportive 브랜드에서 MLB보다 {AE(b, iF, 'gap_max', 'Sportive · Five-panel Cap 차이(%p)', 'p')}%p 많고 인스타({GEV(b, 'design', 'Five-panel Cap', '인스타', '인스타 Five-panel Cap 비중(%)')}%)에서도 10%를 넘었습니다. "
    f"Sportive × B Fit에 1개를 넣으면 시험 상한은 한국 {AE(b, iF, 'trial.KOR.total', 'Five-panel Cap 시험 상한 · 한국(pcs)')}pcs이고, 참고 모델 {ADDS[iF]['ref']['name']}의 중국 판매가 없어 중국 물량은 계산하지 않았습니다. "
    f"두 모델 모두 시즌 중 팔리면 리오더합니다.")
b = Blk()
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} 판매 1위 {nm(SU)}는 스웨이드 소재로 기간 판매가 한국 {AP(b, 'SBC', 'styles[' + SU['part_cd'] + '].regions.KOR.sale', nm(SU) + ' · 한국 26F 기간 판매(pcs)')}pcs·중국 {AP(b, 'SBC', 'styles[' + SU['part_cd'] + '].regions.CHN.sale', nm(SU) + ' · 중국 26F 기간 판매(pcs)')}pcs였고 두 지역 모두 호조입니다. "
    f"같은 칸 {S27} RAW {MUP['name']}는 겨울 소재 모델이라, 본발주 때 스웨이드처럼 F/W 촉감이 드러나는 소재인지 확인합니다. "
    f"canvas 시장 추가 모델도 같은 Oldmoney × A Fit 칸이라, 스웨이드 판매 모델의 크라운 높이·챙 길이를 그대로 씁니다.")
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% {'적고' if A.AL['vs_stor_pct']['KOR'] < 0 else '많고'}, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% {'적습니다' if A.AL['vs_stor_pct']['CHN'] < 0 else '많습니다'}. "
    f"한국은 Sportive × B Fit 칸 재고 주수가 {A.AR(b, 'KOR', 'Sportive', 'B Fit', 'woc', '재고 주수(주)')}주로 목표 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주보다 길고, "
    f"Wellness × U Fit 칸은 {S27} RAW에 모델이 없어 물량을 두지 않았습니다. 시장 추가 모델 두 개의 시험 상한(canvas {trial_sum(b, iC, 'canvas 시험 상한 합(pcs)')}pcs, Five-panel Cap {trial_sum(b, iF, 'Five-panel Cap 시험 상한 합(pcs)')}pcs)은 이 물량과 별도입니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 판매 1위 스웨이드 모델이 만든 Oldmoney × A Fit 칸이 두 지역 모두 호조였기 때문에, {PLAN}는 {S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 유지하고 이 칸의 확대 후보를 먼저 늘립니다.")]
b = Blk()
top_new.append(b.out(
    f"경쟁사·RED에서 canvas가, 경쟁사·인스타에서 Five-panel Cap이 10%를 넘었는데 {S27} RAW에 없기 때문에, {PLAN}에 시장 추가 모델 {b.n(len(ADDS), '시장 추가 묶음 수', 'gap.adds (센 수)')}개를 시험 상한 안에서만 넣습니다."))
b = Blk()
top_new.append(b.out(
    f"한국 기간 판매가 {S25} 같은 기간 {AP(b, 'SBC', 'regions.KOR.item.ly_same.sale', '한국 · 25F 같은 기간 판매(pcs)')}pcs에서 {AP(b, 'SBC', 'regions.KOR.item.cy.sale', '한국 · 26F 기간 판매(pcs)')}pcs로 줄고 한국 Sportive × B Fit 재고 주수가 길었기 때문에, {PLAN} 한국 물량은 칸 계산식대로 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 계산했습니다."))
b = Blk()
top_new.append(b.out(
    f"두 해 모두 지역 평균보다 판매율(보조 지표)이 높았던 컬러가 없기 때문에, {PLAN} 새 컬러는 정하지 않고 {S26} 컬러에서 시작합니다."))

p5 = [d1, d2, d3, reg_b, pool_block(A, '스트럭처 볼캡'), A.init_compare(), X.p5_tail()]
gaps = [
    f"{S26}는 시즌 진행 중({WK} 기준)이라 기간 판매는 전주까지 값이고, {S25} 같은 기간과 비교했습니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.",
    f"{S27} RAW 모델은 모두 새 품번이라 스타일 이력이 없고, 같은 칸 등급으로 판정했습니다. {S27} 선발주가 아직 없어 {PLAN} 컬러 비중은 비교하지 못했습니다.",
    "시장 디자인 비교는 MLB 스트럭처 볼캡을 Baseball Cap(상품명에 5패널이 있으면 Five-panel Cap)으로 맞춰 계산했습니다. MLB 소재는 상품 기획 자료의 소재 칸과 상품명으로 맞췄습니다.",
    "무신사 볼캡 랭킹은 스트럭처·언스트럭처가 섞여 있어 후기만 참고했습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
]
b = Blk()
head_lines = [
    f"{S26} 판매 1위 스웨이드 모델이 만든 Oldmoney × A Fit 칸이 두 지역 모두 호조였기 때문에, {PLAN}는 {S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 유지하고 이 칸을 늘립니다.",
    f"· 구성 — Oldmoney × A Fit 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 늘리고, Sportive × U Fit은 판매 이력이 없어 품목 모델당 평균 물량으로 넣습니다.",
    f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — canvas(Oldmoney × A Fit)·Five-panel Cap(Sportive × B Fit) 시장 추가 모델은 시험 상한 안에서만 넣습니다.",
]
headline = b.out("\n".join(head_lines))

b = Blk()
insight_so = {
    "I1": b.out(f"{PLAN}는 Oldmoney × A Fit의 {S27} RAW 확대 후보를 늘리고, 같은 칸에 canvas 시장 추가 모델 하나를 시험 상한 안에서 넣는 안을 결정에 올립니다."),
    "I2": (lambda bb: bb.out(f"{PLAN} 물량은 이니셜이 아니라 리오더까지 합한 칸 계산식으로 다시 정해 합계 {A.AT(bb, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다."))(Blk()),
    "I3": (lambda bb: bb.out(f"{PLAN} 칸 물량은 한국 Sportive × B Fit {A.AR(bb, 'KOR', 'Sportive', 'B Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs·Oldmoney × A Fit {A.AR(bb, 'KOR', 'Oldmoney', 'A Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs, "
                             f"중국 Oldmoney × A Fit {A.AR(bb, 'CHN', 'Oldmoney', 'A Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs입니다."))(Blk()),
    "I4": Blk().out(f"두 해 모두 지역 평균보다 판매율(보조 지표)이 높았던 컬러가 없어, {PLAN} 컬러 비중은 {S26} 같은 칸 컬러에서 시작합니다."),
    "I5": (lambda bb: bb.out(f"Sportive × U Fit {MUF['name']}({MUF['code']})는 판매 이력이 없는 칸이라 품목 모델당 평균 물량으로 한국 {A.AR(bb, 'KOR', 'Sportive', 'U Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs를 받고, 팔리면 리오더합니다."))(Blk()),
    "I6": Blk().out(f"{S27} RAW에 정가·소재가 입력되면 칸 계산식을 다시 돌립니다."),
}

out = dict(stem="SBC", title=f"SBC {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups_), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=pool_rules(A), counts=CNT,
           decisions_extra=[
               dict(question="시장 추가 canvas·Five-panel Cap 모델을 넣을까?", options=["시험 상한 안에서 넣습니다", "후보로만 둡니다"],
                    recommend="시험 상한 안에서 넣습니다", why=d2["text"]),
               dict(question=f"Oldmoney × A Fit 확대 후보의 소재를 스웨이드처럼 F/W 촉감 소재로 둘까?", options=["본발주 때 소재를 확인합니다", f"{S27} RAW 그대로 둡니다"],
                    recommend="본발주 때 소재를 확인합니다", why=d3["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[   # 옛 FW 원고 문장의 명확성 금지 표현·옛 이니셜 구성안(바꿀 글자, 새 글자)
               (f"{S25} 흐름을 따르면", f"{S25} 같은 주 진도를 그대로 적용하면"),
               ("약한 R Fit을 뺀 결과와 강한 B Fit을 줄인 결과", "판매율이 낮은 R Fit을 뺀 결과와 판매율이 높은 B Fit을 줄인 결과"),
               ("4만원대 모델이 약했던 것은", "4만원대 모델의 판매율이 낮았던 것은"), ("모양이 약했던 모델이라", "모양 때문에 판매율이 낮았던 모델이라"),
               ("중국 시장 전체는 약했지만", "중국 시장 전체는 부진했지만"),
               (f"{S27} 중국은 중국 이니셜의 95.0%를 MLB가 강한 Oldmoney × A Fit 라벨 조합에 둡니다.", f"{PLAN} 중국 물량도 Oldmoney × A Fit 칸이 가장 큽니다."),
               ("딥 톤으로 옮겨 가", "딥 톤으로 바뀌어"),
               (f"MLB {S26} 판매와 {S27} 선발주에서 판매율이 높았던", f"MLB {S26} 판매에서 판매율이 높았던"),
           ])
run(A, fix_more(out))
