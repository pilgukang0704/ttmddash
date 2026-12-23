"""12/22 새 판 용품 SBC_28S(스트럭처 볼캡) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_acc.py · 모자 보조 scripts/ne_write_hat_kit.py · 의류 원고 도구 scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/SBC_28S.json 만 쓴다.
SBC_28S 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26S 모델 8개, 27S 발주 7개는 모두 새 품번이다. 26S 판매 1~3위 기본형(고딕 어드레스 Daily × A Fit, 베이직 5패널 Sportive × 5 Panel, 뉴 스트럭쳐 Daily × R Fit)이
  27S 발주에 없다(Daily 라이프스타일 0개, 5 Panel 0개).
- 등급: 한국 Daily × A Fit·Sportive × 5 Panel·Sportive × A Fit 호조, 중국 Sportive × 5 Panel·U Fit·A Fit 호조. 중국 Daily × A Fit은 판매량이 가장 많았지만
  판매율이 중국 가운데값보다 낮고 재고 주수가 길어 부진이다(옛 판의 '중국 고딕 어드레스 다시 넣기'와 어긋남 → 결정에 올림).
- 27S 발주 칸만 계산한 28S 물량은 26S 입고보다 크게 적다. 호조인데 빠진 칸에 모델을 다시 넣을 때 물량(calc.plan.acc.prop)을 따로 더해 보인다.
- 시장: 디자인은 Baseball Cap이 기본(12/22 ne_market_gap 모자 분기로 고침, 그 전에는 볼캡 기본값 Dad Cap이라 시장 추가 2칸이 잘못 잡혔음).
  Five-panel Cap이 경쟁사 한 출처에서만 10% 이상(신호), canvas는 경쟁사·RED 두 출처 10% 이상이지만 시장 추가 칸으로 잡히지 않았고 참고 MLB 모델이 없다.
- 컬러: 두 해 모두 지역 평균보다 높은 계열이 없다. 한국 black·brown은 두 해 모두 낮다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SBC_28S python scripts/ne_write_SBC.py  →  analysis/new/SBC_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims
from ne_write_hat_kit import fix_more, nm, ST, SUM, colors, CF, rec_groups, prop_sum, PR, has_prop, qty_pool, pool_block, pool_rules, pool, readd_text
from ne_write_hat_kit import AP, ud, accp_get as _ag   # 12/22 용품 v2: 기간 판매 계산값(accp)·새 판정
X_ap = lambda path: _ag('SBC_28S', path)

STEM = "SBC_28S"
A = Acc(STEM, "스트럭처 볼캡")
X = A.X
S26, S25, S27, PLAN = X.S26, X.S25, X.S27, X.PLAN
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
sn, scl = X.st_now, X.st_cl
GA = X.GA
LEAD = A.lead
mv = X.mv
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
LB = lambda s, k: (s.get("labels") or {}).get(k)
cellof = lambda s: (LB(s, "lifestyle"), LB(s, "FIT_INFO1"))
IN27C = {(m["lifestyle"], m["fit"]) for m in X.M}
BASIC = [s for s in TOP[:3] if cellof(s) not in IN27C]          # 26S 판매 상위 3개 중 27S 발주에 같은 칸이 없는 모델
TOT = X.SUMM["TTL"]["cy"]["sale"]
nK = sum(1 for m in X.M if (m["ord_kor"] or 0) > 0)
nC = sum(1 for m in X.M if (m["ord_chn"] or 0) > 0)
CO = colors(X)
row = lambda r, ls, c: A.rows[A.ri[(r, ls, c)]]
GO = next(s for s in TOP if cellof(s) == ("Daily", "A Fit"))     # 고딕 어드레스
P5 = next(s for s in TOP if cellof(s) == ("Sportive", "5 Panel"))  # 베이직 5패널
NR = next(s for s in TOP if cellof(s) == ("Daily", "R Fit"))      # 뉴 스트럭쳐
SM = O["singles"]["GRAPHIC"]["Small & Medium Logo"]
VA = O["singles"]["GRAPHIC"]["Varsity"]
BR5, BR6 = O["singles"]["BRIM"]["5~5.9cm"], O["singles"]["BRIM"]["≥6cm"]
SGL = O["singles"]


def share(b):
    v = round(sum(s["sale"] for s in BASIC) / TOT * 100, 1)
    return b.p(v, f"{S26} 판매 상위 기본형 {b.n(len(BASIC), '판매 상위 기본형 모델 수', 'pack.internal.styles.cy_all (센 수)')}개 판매 비중(%)", "pack.internal.styles.cy_all (기본형 판매 합 ÷ pack.internal.summary.TTL.cy.sale)")


# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 스트럭처 볼캡 마감 판매율은 전체 {SUM(X, b, 'TTL', 'cy.st', f'{S26} 마감 판매율(%)')}%, 한국 {SUM(X, b, 'KOR', 'cy.st', f'{S26} 마감 판매율(%)')}%, 중국 {SUM(X, b, 'CHN', 'cy.st', f'{S26} 마감 판매율(%)')}%입니다. "
    f"{S25} 마감과 비교하면 중국 판매율은 {SUM(X, b, 'CHN', 'ly_close.st', f'{S25} 마감 판매율(%)')}%보다 높았고, 한국 판매율은 {SUM(X, b, 'KOR', 'ly_close.st', f'{S25} 마감 판매율(%)')}%보다 낮았습니다. "
    f"전체 판매량은 {S25}보다 {SUM(X, b, 'TTL', 'sale_yoy_same_week_pct', f'{S25} 대비 판매량 증감(%)')}% 늘었습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개였고, {S27} 발주는 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 모델(한국 발주 {b.n(nK, f'한국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개, "
    f"중국 발주 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개)에 한국 {b.q(mv['KOR']['total27'], f'한국 {S27} 발주(pcs)', 'calc.plan.moves.KOR.total27')}pcs, 중국 {b.q(mv['CHN']['total27'], f'중국 {S27} 발주(pcs)', 'calc.plan.moves.CHN.total27')}pcs입니다. "
    f"{S27} 발주 모델은 모두 새 품번이라 {S26} 모델에서 이어지는 품번이 없습니다. {S27} 발주는 확정된 결과로 보고, {S26} 판매와 시장 신호로 {PLAN} 가이드를 정합니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {X.SW} 대비", top=5)
b = Blk()
cnt = A.ACC["counts"]
cd = row("CHN", "Daily", "A Fit")
cells_b = b.out(
    f"{S26} 스타일 등급(모델 주평균 기간 판매·재고 주수)은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Sportive × 5 Panel 칸은 모델 한 주당 기간 판매가 한국 {AP(b, 'SBC_28S', 'regions.KOR.cells[Sportive|5 Panel].cy.wk_avg', '한국 · Sportive × 5 Panel · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·중국 {AP(b, 'SBC_28S', 'regions.CHN.cells[Sportive|5 Panel].cy.wk_avg', '중국 · Sportive × 5 Panel · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 두 지역 모두 호조입니다. "
    f"Daily × A Fit 칸은 중국에서 모델 한 주당 {AP(b, 'SBC_28S', 'regions.CHN.cells[Daily|A Fit].cy.wk_avg', '중국 · Daily × A Fit · 모델 한 주당 기간 판매(pcs)', 'p')}pcs를 팔았지만 재고 주수가 {AP(b, 'SBC_28S', 'regions.CHN.cells[Daily|A Fit].cy.woc', '중국 · Daily × A Fit · 재고 주수(주)', 'p')}주로 중국 가운데값보다 조금 길어 보통입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 3개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {LB(s, 'lifestyle')} × {LB(s, 'FIT_INFO1')}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:3]) +
    f"이고, 세 모델이 {S26} 판매 수량의 {share(b)}%를 차지했습니다. 세 모델의 칸(Daily × A Fit·Sportive × 5 Panel·Daily × R Fit)은 {S27} 발주에 모델이 없습니다. "
    f"{nm(GO)}의 기간 판매는 중국 {AP(b, 'SBC_28S', 'styles[' + GO['part_cd'] + '].regions.CHN.sale', nm(GO) + ' · 중국 26S 기간 판매(pcs)')}pcs에 몰려 있었고, 한국은 {AP(b, 'SBC_28S', 'styles[' + GO['part_cd'] + '].regions.KOR.sale', nm(GO) + ' · 한국 26S 기간 판매(pcs)')}pcs였습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
b = Blk()
singles.append(b.out(
    f"한국 그래픽 Small & Medium Logo 모델 {b.n(SM['KOR']['n'], f'Small & Medium Logo · 한국 {S26} 모델 수', 'calc.own.singles.GRAPHIC.Small & Medium Logo.KOR.n')}개의 {S26} 판매율은 "
    f"{b.p(SM['KOR']['st'], f'Small & Medium Logo · 한국 {S26} 판매율(%)', 'calc.own.singles.GRAPHIC.Small & Medium Logo.KOR.st')}%로 한국 평균 {b.p(sn['KOR'], f'한국 · {S26} 마감 판매율(%)', 'pack.internal.summary.KOR.cy.st')}%보다 높았고, "
    f"{S25}에도 {b.p(SM['KOR']['ly_st'], f'Small & Medium Logo · 한국 {S25} 판매율(%)', 'calc.own.singles.GRAPHIC.Small & Medium Logo.KOR.ly_st')}%로 평균보다 높았습니다. "
    f"Varsity 모델의 한국 판매율은 {b.p(VA['KOR']['st'], f'Varsity · 한국 {S26} 판매율(%)', 'calc.own.singles.GRAPHIC.Varsity.KOR.st')}%였습니다. "
    f"{S27} 발주에는 Small & Medium Logo 모델이 {b.n(SM['ny_n'], f'Small & Medium Logo · {S27} 발주 모델 수', 'calc.own.singles.GRAPHIC.Small & Medium Logo.ny_n')}개, Varsity 모델이 {b.n(VA['ny_n'], f'Varsity · {S27} 발주 모델 수', 'calc.own.singles.GRAPHIC.Varsity.ny_n')}개입니다.",
    tag="그래픽 Small & Medium Logo · 한국 두 해 높음"))
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"{S26}에 판매가 있었는데 {S27} 발주에 모델이 없는 칸은 Daily × A Fit({nm(GO)} {ST(b, GO, 'sale', f'{S26} 판매(pcs)', 'q')}pcs), Sportive × 5 Panel({nm(P5)} {ST(b, P5, 'sale', f'{S26} 판매(pcs)', 'q')}pcs), "
    f"Daily × R Fit({nm(NR)} {ST(b, NR, 'sale', f'{S26} 판매(pcs)', 'q')}pcs), Street × R Fit입니다. 이 가운데 호조 칸(두 지역 Sportive × 5 Panel)은 "
    f"모델 1개를 다시 넣을 때의 칸 물량을 PART 5에 계산했습니다. Daily × R Fit·Street × R Fit은 다시 넣지 않고, 판매 1위 모델이 만든 Daily × A Fit은 두 지역 모두 보통이라 칸 계산식 다시 넣기에서 빠졌지만, 다시 넣을지를 결정에 올립니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
tm, mu, ig, rd, br = MK["tmall"], MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
rv = {t["theme"]: t for t in mu["reviews"]}
SIGS = {(s["axis"], s["value"]): s for s in A.signal_adds()}
fp_s = SIGS.get(("design", "Five-panel Cap"))
GM = lambda ax, v, src: GA[ax][v]["mkt"].get(src)
GEV = lambda b, ax, v, src, lb: b.p(GM(ax, v, src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")

p2 = []
b = Blk()
gk = tkn("그래픽")
p2.append(dict(src="티몰", title="티몰 스트럭처 볼캡은 그래픽 상품의 상품당 판매량이 전체 평균의 두 배였습니다",
               saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 스트럭처 볼캡 신상 판매량 상위 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
                   f"그래픽(印花·图案·字母) 상품은 상품 수의 {b.p(TK[gk]['n_pct'], '티몰 그래픽 · 상품 수 비중(%)', f'calc.market.tmall.kw.{gk}.n_pct')}%, 판매량의 {b.p(TK[gk]['qty_pct'], '티몰 그래픽 · 판매량 비중(%)', f'calc.market.tmall.kw.{gk}.qty_pct')}%였고, "
                   f"상품당 판매량은 전체 평균을 {b.n(100, '상품당 판매량 기준값(전체 평균)', '정의')}으로 놓으면 {b.n(TK[gk]['per_vs_all'], '티몰 그래픽 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{gk}.per_vs_all')}이었습니다.",
               compare=f"MLB {S26} 중국 기간 판매는 {n0(X_ap('regions.CHN.item.cy.sale'))}pcs로 {S25} 같은 기간보다 {f1(abs(X_ap('regions.CHN.item.growth')))}% {ud('SBC_28S', 'regions.CHN.item.growth')}았습니다. 티몰 상위 그래픽 상품은 앞판에 레터링·자수를 크게 넣은 볼캡이 많아, MLB 팀 로고 기본형과 모양이 다릅니다.",
               use=f"{PLAN} 중국 구성은 Sportive × 5 Panel·U Fit·A Fit 호조 칸을 중심에 두고, 그래픽을 크게 넣은 모델은 {S27} 발주의 Street 모델 판매를 보고 정합니다.",
               ev=list(b.ev) + [X.now_ev[2], X.cl_ev[2]], imgs=TK[gk]["top"][:3], verdict={"Five-panel": "자료 없음", "canvas": "자료 없음", "black": "자료 없음"}))
b = Blk()
p2.append(dict(src="무신사", title="무신사 스트럭처 볼캡 랭킹 상품은 5개뿐이라, 후기 주제만 참고했습니다",
               saw=f"무신사 볼캡 랭킹에서 스트럭처 볼캡으로 분류된 상품은 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})였습니다. "
                   f"후기 {b.n(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 핏·사이즈(깊이·둘레)를 말한 후기가 {b.p(rv['핏·사이즈']['mention_pct'], '핏·사이즈 언급 비중(%)', 'calc.market.musinsa.reviews')}%, "
                   f"색상이 {b.p(rv['색상']['mention_pct'], '색상 언급 비중(%)', 'calc.market.musinsa.reviews')}%, 촉감·소재가 {b.p(rv['촉감·소재']['mention_pct'], '촉감·소재 언급 비중(%)', 'calc.market.musinsa.reviews')}%였습니다.",
               compare="상품 수가 적어 디자인·소재 비중은 비교하지 않았습니다. 후기도 깊이와 둘레 이야기가 가장 많아, 앞판이 선 스트럭처 볼캡도 크라운 깊이가 구매 판단에 쓰입니다.",
               use=f"{PLAN} 상세 페이지에 A Fit·U Fit·B Fit의 크라운 깊이·챙 길이 치수를 나란히 적습니다.",
               ev=list(b.ev), verdict={"Five-panel": "자료 없음", "canvas": "자료 없음", "black": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 스트럭처 볼캡은 Five-panel Cap과 canvas 소재가 1할을 넘었고, 컬러는 black이 가장 많았습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 볼캡 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Baseball Cap {GEV(b, 'design', 'Baseball Cap', '경쟁사', '경쟁사 Baseball Cap 비중(%)')}%, "
                   f"Five-panel Cap {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%였고, 소재는 canvas {GEV(b, 'mat', 'canvas', '경쟁사', '경쟁사 canvas 비중(%)')}%, "
                   f"컬러는 black {GEV(b, 'color', 'black', '경쟁사', '경쟁사 black 비중(%)')}%, white {GEV(b, 'color', 'white', '경쟁사', '경쟁사 white 비중(%)')}%였습니다.",
               compare=f"MLB {S27} 발주 컬러 중 black은 {G28(b, 'color', 'black', f'MLB {S27} 발주 black 비중(%)')}%이고, Five-panel Cap·canvas 모델은 없습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Five-panel Cap은 {S26} 베이직 5패널이 두 지역 호조였던 칸이라 {PLAN}에 다시 넣는 안을 PART 5에 두고, canvas는 참고할 MLB 모델이 없어 후보로만 둡니다.",
               ev=list(b.ev), verdict={"Five-panel": "같음", "canvas": "같음", "black": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 볼캡은 대부분 Baseball Cap이었고, 컬러는 black·navy가 많았습니다",
               saw=f"인스타 볼캡 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Baseball Cap {b.p(ig['design']['dist']['Baseball Cap'], '인스타 Baseball Cap 비중(%)', 'calc.market.insta.design.dist.Baseball Cap')}%, Five-panel Cap {b.p(ig['design']['dist']['Five-panel Cap'], '인스타 Five-panel Cap 비중(%)', 'calc.market.insta.design.dist.Five-panel Cap')}%였습니다. "
                   f"컬러는 black {GEV(b, 'color', 'black', '인스타', '인스타 black 비중(%)')}%, navy {GEV(b, 'color', 'navy', '인스타', '인스타 navy 비중(%)')}%였습니다.",
               compare=f"인스타 볼캡 모양은 MLB 스트럭처 볼캡과 같습니다. canvas 소재 게시물은 {GEV(b, 'mat', 'canvas', '인스타', '인스타 canvas 비중(%)')}%였습니다.",
               use=f"{PLAN} 기본 모양은 Baseball Cap을 유지합니다.",
               ev=list(b.ev), verdict={"Five-panel": "다름", "canvas": "다름", "black": "같음"}))
b = Blk()
p2.append(dict(src="RED", title="RED 볼캡 게시물도 대부분 Baseball Cap이었고, canvas 소재가 1할을 넘었습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 볼캡 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Baseball Cap {b.p(rd['design']['dist']['Baseball Cap'], 'RED Baseball Cap 비중(%)', 'calc.market.red.season.design.dist.Baseball Cap')}%, 컬러는 black {b.p(rd['color']['dist']['black'], 'RED black 비중(%)', 'calc.market.red.season.color.dist.black')}%, "
                   f"navy {b.p(rd['color']['dist']['navy'], 'RED navy 비중(%)', 'calc.market.red.season.color.dist.navy')}%였고, 소재는 평직 면(plain_woven) {b.p(rd['mat']['dist']['plain_woven'], 'RED plain_woven 비중(%)', 'calc.market.red.season.mat.dist.plain_woven')}%, "
                   f"canvas {b.p(rd['mat']['dist']['canvas'], 'RED canvas 비중(%)', 'calc.market.red.season.mat.dist.canvas')}%였습니다.",
               compare=f"RED 게시물은 {S26} 판매 기간 끝(8월)에만 모여 있어 수가 적습니다. MLB {S26} 중국 판매에서 두 해 모두 평균보다 판매율이 높았던 컬러는 없습니다.",
               use=f"중국 {PLAN} 컬러 비중은 {S27} 발주 비중에서 시작하고, black 비중은 본발주 때 {S27} 판매를 보고 정합니다.",
               ev=list(b.ev), verdict={"Five-panel": "다름", "canvas": "같음", "black": "같음"}))

claims = grade_claims([
    dict(key="Five-panel", claim="시장 스트럭처 볼캡에는 Five-panel Cap이 1할 가까이 있다", own=f"MLB {S26} 베이직 5패널({P5['part_cd']})이 두 지역 호조였는데 {S27} 발주에는 Five-panel Cap 모델이 없음", action="호조 칸이라 칸 계산식 물량으로 다시 넣는 안을 결정에 올림"),
    dict(key="canvas", claim="경쟁사·RED 볼캡은 canvas 소재가 1할을 넘는다", own=f"MLB {S26}·{S27} 발주 모두 canvas 모델 없음(자사 근거 없음)", action="참고 모델이 없어 물량 없이 후보로만 둠"),
    dict(key="black", claim="시장 볼캡 컬러는 black이 가장 많다", own=f"MLB {S26} 한국 black 판매율은 두 해 모두 한국 평균보다 낮음", action="black 비중을 늘리지 않음"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
    f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개이고 제외 후보는 없습니다. "
    f"근거 없음 모델은 {S26}에 같은 칸 모델이 없던 Street × B Fit·Street × A Fit·Wellness × A Fit 모델입니다."), qty=qty_pool(A))
rec_groups_ = rec_groups(A)
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} 발주 모델 {b.n(CNT['judged'], f'판정한 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 "
                  f"두 지역 호조인 Sportive × A Fit과 중국 호조인 Sportive × U Fit 칸 모델입니다. 호조인데 {S27} 발주에 없는 Daily × A Fit·Sportive × 5 Panel은 PART 5에서 다시 넣을지 정합니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"BRIM": "챙 길이", "GRAPHIC": "그래픽", "WASHED": "워싱", "FIT_INFO1": "핏", "PRICE_BAND": "가격대"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
pK, pKt = prop_sum(A, Blk(), "KOR", "")
pC, _ = prop_sum(A, Blk(), "CHN", "")
pS, _ = prop_sum(A, Blk(), "SEA", "")
b = Blk()
bad = CO["KOR"]["bad"]
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26} 호조 칸인데 {S27} 발주에 없는 칸은 두 지역 Sportive × 5 Panel입니다. 이 칸의 {nm(P5)}({P5['part_cd']})는 기간 판매 한국 {AP(b, 'SBC_28S', 'styles[' + P5['part_cd'] + '].regions.KOR.sale', nm(P5) + ' · 한국 26S 기간 판매(pcs)')}pcs·중국 {AP(b, 'SBC_28S', 'styles[' + P5['part_cd'] + '].regions.CHN.sale', nm(P5) + ' · 중국 26S 기간 판매(pcs)')}pcs, "
    f"재고 주수 한국 {AP(b, 'SBC_28S', 'styles[' + P5['part_cd'] + '].regions.KOR.woc', nm(P5) + ' · 한국 재고 주수(주)', 'p')}주·중국 {AP(b, 'SBC_28S', 'styles[' + P5['part_cd'] + '].regions.CHN.woc', nm(P5) + ' · 중국 재고 주수(주)', 'p')}주로 두 지역 모두 호조였습니다. "
    f"모델을 1개 다시 넣으면 칸 계산식 물량은 한국 {PR(A, b, 'KOR', 'Sportive', '5 Panel', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs·중국 {PR(A, b, 'CHN', 'Sportive', '5 Panel', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs, "
    f"동남아 등 Daily × A Fit {PR(A, b, 'SEA', 'Daily', 'A Fit', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs입니다. "
    f"{S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았던 컬러가 한국·중국 모두 없어, 새 컬러는 정하지 않고 {S26} 컬러에서 시작합니다. "
    + (f"한국 " + "·".join(f"{f}({CF(b, 'KOR', f, v, S26)}%)" for f, v in bad) + f"은 두 해 모두 한국 평균 {b.p(X.C['color']['region']['KOR']['avg'], f'한국 · {S26} 컬러 평균 판매율(%)', 'calc.color.region.KOR.avg')}%보다 낮아 비중을 늘리지 않습니다." if bad else ""))
b = Blk()
cv = GA["mat"]["canvas"]["mkt"]
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): 경쟁사 볼캡의 {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%가 Five-panel Cap인데 {S27} 발주에는 없습니다. "
      f"인스타({GEV(b, 'design', 'Five-panel Cap', '인스타', '인스타 Five-panel Cap 비중(%)')}%)·RED({GEV(b, 'design', 'Five-panel Cap', 'RED', 'RED Five-panel Cap 비중(%)')}%)는 10%에 못 미쳐 시장 추가가 아니라 신호입니다. "
      f"다만 {S26} 베이직 5패널이 두 지역 호조였으므로, 시험 상한(한국 {b.q(fp_s['trial']['KOR']['total'], 'Five-panel Cap 시험 상한 · 한국(pcs)', 'gap.acc_signal.Five-panel Cap.trial.KOR.total')}pcs·중국 {b.q(fp_s['trial']['CHN']['total'], 'Five-panel Cap 시험 상한 · 중국(pcs)', 'gap.acc_signal.Five-panel Cap.trial.CHN.total')}pcs)이 아니라 "
      f"방향 1의 호조 칸 물량으로 다시 넣습니다. canvas 소재는 경쟁사 {GEV(b, 'mat', 'canvas', '경쟁사', '경쟁사 canvas 비중(%)')}%·RED {GEV(b, 'mat', 'canvas', 'RED', 'RED canvas 비중(%)')}%로 두 출처에서 10%를 넘었지만, "
      f"시장 추가 칸 계산에는 잡히지 않았고 참고할 MLB canvas 모델도 없어 물량 없이 후보로만 둡니다.") if fp_s else ""
d2 = b.out(t2)
b = Blk()
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): 한국 그래픽 Small & Medium Logo 모델 판매율은 {S26} {b.p(SM['KOR']['st'], f'Small & Medium Logo · 한국 {S26} 판매율(%)', 'calc.own.singles.GRAPHIC.Small & Medium Logo.KOR.st')}%, "
    f"{S25} {b.p(SM['KOR']['ly_st'], f'Small & Medium Logo · 한국 {S25} 판매율(%)', 'calc.own.singles.GRAPHIC.Small & Medium Logo.KOR.ly_st')}%로 두 해 모두 한국 평균보다 높았습니다. "
    f"챙 5~5.9cm 모델의 한국 판매율도 {b.p(BR5['KOR']['st'], f'5~5.9cm · 한국 {S26} 판매율(%)', 'calc.own.singles.BRIM.5~5.9cm.KOR.st')}%로 ≥6cm 모델 {b.p(BR6['KOR']['st'], f'≥6cm · 한국 {S26} 판매율(%)', 'calc.own.singles.BRIM.≥6cm.KOR.st')}%보다 높았지만, "
    f"{S27} 발주에는 ≥6cm 모델이 {b.n(BR6['ny_n'], f'≥6cm · {S27} 발주 모델 수', 'calc.own.singles.BRIM.≥6cm.ny_n')}개, 5~5.9cm 모델이 {b.n(BR5['ny_n'], f'5~5.9cm · {S27} 발주 모델 수', 'calc.own.singles.BRIM.5~5.9cm.ny_n')}개입니다. "
    f"{PLAN}에 다시 넣는 호조 기본형은 Small & Medium Logo·챙 5~5.9cm 사양을 유지하고, 앞판 원단이나 자수 패치를 바꾼 업그레이드는 {S27} 프리미엄 스포티브(Sportive × A Fit) 기간 판매를 보고 더할지 정합니다.")
b = Blk()
P_ = pool(A)
UD = lambda v: "적고" if v < 0 else "많고"
UD2 = lambda v: "적습니다" if v < 0 else "많습니다"
fits = all(prop_sum(A, Blk(), r, "")[0] <= (P_.get(r) or {}).get("vol", 0) for r in ("KOR", "CHN", "SEA"))
reg_b = b.out(
    f"{PLAN} 물량은 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% {UD(A.AL['vs_stor_pct']['KOR'])}, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% {UD2(A.AL['vs_stor_pct']['CHN'])}. "
    f"판매 이력이 없는 Street·Wellness 칸의 {S27} 발주 모델이 이 가운데 한국 {b.q(P_['KOR']['vol'], '한국 · 판매 이력 없는 칸 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.KOR.vol')}pcs, "
    f"중국 {b.q(P_['CHN']['vol'], '중국 · 판매 이력 없는 칸 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.CHN.vol')}pcs를 받습니다. {S26} 판매 상위 기본형 칸이 {S27} 발주에 없기 때문입니다. "
    + readd_text(A, b, "판매 이력 없는 칸"))
CA = X.PK["internal"]["scale"]["category"]["acc"]
ci = next(i for i, c in enumerate(CA["cells"]) if (c["lifestyle"], c["fit"]) == ("Daily", "A Fit"))
cc = CA["cells"][ci]["reg"]["CHN"]
CREF = f"pack.internal.scale.category.acc.cells.{ci}.reg.CHN"
b = Blk()
cn_b = b.out(
    f"Daily × A Fit은 {nm(GO)}({GO['part_cd']})가 {S26} 판매 1위를 만든 칸입니다. 중국에서는 기간 판매 {AP(b, 'SBC_28S', 'regions.CHN.cells[Daily|A Fit].cy.sale', '중국 · Daily × A Fit · 26S 기간 판매(pcs)')}pcs, 모델 한 주당 {AP(b, 'SBC_28S', 'regions.CHN.cells[Daily|A Fit].cy.wk_avg', '중국 · Daily × A Fit · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 중국 가운데값 {AP(b, 'SBC_28S', 'regions.CHN.medians.wk_avg', '중국 · 모델 주평균 기간 판매 가운데값(pcs)', 'p')}pcs를 크게 넘었지만, "
    f"재고 주수가 {AP(b, 'SBC_28S', 'regions.CHN.cells[Daily|A Fit].cy.woc', '중국 · Daily × A Fit · 재고 주수(주)', 'p')}주로 가운데값 {AP(b, 'SBC_28S', 'regions.CHN.medians.woc', '중국 · 재고 주수 가운데값(주)', 'p')}주보다 조금 길어 보통입니다. "
    f"이 판매 가운데 {AP(b, 'SBC_28S', 'regions.CHN.cells[Daily|A Fit].cy.carry_sale', '중국 · Daily × A Fit · 이월 재고 판매(pcs)')}pcs는 이전 시즌 이월 재고에서 팔렸습니다. "
    f"한국은 기간 판매 {AP(b, 'SBC_28S', 'regions.KOR.cells[Daily|A Fit].cy.sale', '한국 · Daily × A Fit · 26S 기간 판매(pcs)')}pcs로 보통이지만, 재고가 떨어져 {AP(b, 'SBC_28S', 'styles[' + GO['part_cd'] + '].regions.KOR.lost', nm(GO) + ' · 한국 품절 손실(pcs)')}pcs를 못 판 것으로 추정됩니다. "
    f"새 판정으로는 칸 계산식 다시 넣기에서 빠져 이 칸 물량은 계산하지 않았습니다. 판매 1위 모델 칸이라 다시 넣는 안을 결정에 올리고, 넣으면 각 지역 합계 안에서 몫을 나눕니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 판매 상위 기본형 {b.n(len(BASIC), '판매 상위 기본형 모델 수', 'pack.internal.styles.cy_all (센 수)')}개가 판매 수량의 {share(b)}%였는데 {S27} 발주에 같은 칸이 없기 때문에, {PLAN}는 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 유지하고 "
    f"호조 칸인 두 지역 Sportive × 5 Panel에 모델을 다시 넣습니다.")]
b = Blk()
top_new.append(b.out(
    f"한국 Sportive × B Fit 칸이 모델 한 주당 {AP(b, 'SBC_28S', 'regions.KOR.cells[Sportive|B Fit].cy.wk_avg', '한국 · Sportive × B Fit · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 호조였기 때문에, {PLAN} 구성은 이 칸의 {S27} 발주 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘리고, "
    f"판매 이력이 없는 Street·Wellness 칸 모델은 품목 모델당 평균 물량으로 계산합니다."))
b = Blk()
top_new.append(b.out(
    f"한국 그래픽 Small & Medium Logo 모델은 두 해 모두 한국 평균보다 판매율(보조 지표)이 높았고({S26} {b.p(SM['KOR']['st'], f'Small & Medium Logo · 한국 {S26} 판매율(%)', 'calc.own.singles.GRAPHIC.Small & Medium Logo.KOR.st')}%), "
    f"두 해 모두 높았던 컬러는 없기 때문에, {PLAN} 다시 넣는 기본형은 작은 로고 사양을 유지하고 새 컬러는 정하지 않습니다."))
b = Blk()
top_new.append(b.out(
    f"판매 이력이 없는 칸의 {S27} 발주 모델이 {PLAN} 물량 가운데 한국 {b.q(P_['KOR']['vol'], '한국 · 판매 이력 없는 칸 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.KOR.vol')}pcs·중국 {b.q(P_['CHN']['vol'], '중국 · 판매 이력 없는 칸 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.CHN.vol')}pcs를 받기 때문에, "
    f"{PLAN}는 호조 칸에 모델을 다시 넣어 그 몫을 판매가 확인된 칸으로 옮깁니다."))
b = Blk()
top_new.append(b.out(
    f"경쟁사 볼캡의 {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%가 Five-panel Cap이고 {S26} 베이직 5패널이 두 지역 호조였기 때문에, "
    f"{PLAN}에 Five-panel Cap을 다시 넣고, canvas 소재는 참고 모델이 없어 후보로만 둡니다."))

p5 = [d1, d2, d3, reg_b, cn_b, pool_block(A, '스트럭처 볼캡'), A.init_compare(), X.p5_tail()]
gaps = [
    f"{S27} 판매는 2월 이후에 시작해, {S27} 발주 모델의 판매 결과는 아직 없습니다. {PLAN} 가이드는 {S26} 판매와 {S27} 발주 구성으로만 정했습니다.",
    f"{S27} 발주 모델은 모두 새 품번이라 같은 칸 등급으로 판정했습니다. 판매 시즌에 없던 칸(Street × B Fit·Street × A Fit·Wellness × A Fit)은 근거 없음입니다.",
    "시장 디자인 비교는 MLB 스트럭처 볼캡을 Baseball Cap(상품명에 5패널이 있으면 Five-panel Cap)으로 맞춰 계산했습니다. MLB 소재는 상품 기획 자료의 소재 칸과 상품명으로 맞췄습니다.",
    f"무신사 랭킹에서 스트럭처 볼캡으로 분류된 상품은 적어 디자인·소재 비중은 비교하지 않았습니다. RED 게시물은 {S26} 판매 기간 중 8월에만 있습니다.",
    "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
]
b = Blk()
head_lines = [
    f"{S26} 판매 상위 기본형 {b.n(len(BASIC), '판매 상위 기본형 모델 수', 'pack.internal.styles.cy_all (센 수)')}개(판매 수량의 {share(b)}%)가 {S27} 발주에 없고 그중 두 지역 Sportive × 5 Panel이 호조였기 때문에, "
    f"{PLAN}는 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 유지하고 호조 칸에 모델을 다시 넣습니다.",
    f"· 구성 — Sportive × B Fit 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 늘리고, 판매 1위 모델이 만든 Daily × A Fit은 다시 넣는 안을 결정에 올립니다.",
    f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs이고, 호조 칸 다시 넣기는 이 합계 안에서 몫을 나눕니다.",
    "· 시장 — Five-panel Cap은 호조 칸 다시 넣기로, canvas는 후보로만 둡니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {f"I{i}": Blk().out(t) for i, t in enumerate([
    f"{PLAN}는 {S26} 판매 상위 기본형 칸 가운데 두 지역 호조인 Sportive × 5 Panel에 모델을 다시 넣는 안을 방향 1로 둡니다.",
    f"Daily × A Fit은 중국 모델 한 주당 판매가 가운데값을 크게 넘었지만 재고 주수가 조금 길어 보통이고, 판매 1위 모델 칸이라 다시 넣는 안을 결정에 올렸습니다.",
    f"한국과 중국의 {PLAN} 물량은 이니셜이 아니라 리오더까지 합한 칸 계산식으로 다시 정했습니다.",
    None,
    f"한국 Sportive × B Fit은 호조 칸이라 {S27} 발주 확대 후보를 먼저 늘리고, 칸 계산식 물량 안에서 봅니다.",
    f"{PLAN} 물량은 시장 기사가 아니라 {S26} 판매와 목표 재고 주수로 계산했고, Five-panel Cap은 {S26} 호조 칸이라 칸 계산식 물량으로 다시 넣습니다.",
], start=1) if t}
b = Blk()
insight_so["I4"] = b.out(f"중국 Sportive × U Fit은 보통 칸이라 {S27} 발주 모델 수를 유지하고, {PLAN} 중국 물량은 {S27} 발주가 아니라 칸 계산식({A.AR(b, 'CHN', 'Sportive', 'U Fit', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs)으로 정합니다.")

out = dict(stem=STEM, title=f"{STEM} {PLAN} — {S26} 판매와 {S27} 발주(결과)로 본 {PLAN} 가이드", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups_), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=pool_rules(A), counts=CNT,
           decisions_extra=[
               dict(question=f"호조인데 {S27} 발주에 없는 Sportive × 5 Panel에 모델을 다시 넣을까?", options=["두 지역에 1개 다시 넣습니다", f"{S27} 발주 그대로 둡니다"],
                    recommend="두 지역에 1개 다시 넣습니다", why=d1["text"]),
               dict(question=f"판매 1위 {nm(GO)} 자리(Daily × A Fit)에 모델을 다시 넣을까?", options=["한국·중국에 1개 넣고 각 지역 합계 안에서 몫을 나눕니다", "넣지 않습니다"],
                    recommend="한국·중국에 1개 넣고 각 지역 합계 안에서 몫을 나눕니다", why=cn_b["text"]),
               dict(question="canvas 소재 모델을 더할까?", options=["후보로만 둡니다", "지금 더합니다"], recommend="후보로만 둡니다", why=d2["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, fix_more(out))
