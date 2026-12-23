"""12/22 새 판 용품 HAT_28S(햇·썬캡·매쉬캡·비니) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_acc.py · 모자 보조 scripts/ne_write_hat_kit.py · 의류 원고 도구 scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/HAT_28S.json 만 쓴다.
HAT_28S 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 판매·발주 자료(acc_source)는 TYPE1 HAT(버킷햇·사파리햇)만 담는다. 26S 모델 5개 · 27S 발주 2개. 옛 판에 있던 썬캡·매쉬캡·S/S 비니 절은
  이 자료에 없어 물량을 계산하지 않는다(확인 필요로 남김).
- 26S 판매 상위 칸 Bucket Hat S(세 지역 호조)·Safari Hat S(한국 호조)가 27S 발주에 없다. 27S 발주는 Outdoor Safari Hat W(유지)와
  Wellness Bucket Hat W(판매 이력 없는 새 칸) 2개뿐이다. 12/22 물량 규칙 v3: 지역 합계 = 품목 전체 계산값 + 호조 손실, Wellness Bucket Hat W는 품목 모델당 평균 비중으로 몫을 받고, 호조 칸 다시 넣기는 합계 안에서 몫을 나눈다.
- 시장: braided_straw(경쟁사·RED)와 Cloche Hat(인스타·RED)이 두 출처 10% 이상이지만 참고할 MLB 모델이 없어 시장 추가 칸이 없다.
  white 컬러는 세 출처 모두 10% 이상인데 27S 발주에 white가 없다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=HAT_28S python scripts/ne_write_HAT.py  →  analysis/new/HAT_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims
from ne_write_hat_kit import fix_more, nm, ST, SUM, colors, CF, rec_groups, prop_sum, PR, qty_pool, pool_block, pool_rules, pool, readd_text
from ne_write_hat_kit import AP, ud, accp_get as _ag   # 12/22 용품 v2: 기간 판매 계산값(accp)·새 판정
X_ap = lambda path: _ag('HAT_28S', path)

STEM = "HAT_28S"
A = Acc(STEM, "햇")
X = A.X
S26, S25, S27, PLAN = X.S26, X.S25, X.S27, X.PLAN
CNT, MK = X.CNT, X.MK
sn, scl = X.st_now, X.st_cl
GA = X.GA
LEAD = A.lead
mv = X.mv
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
LB = lambda s, k: (s.get("labels") or {}).get(k)
cellof = lambda s: (LB(s, "lifestyle"), LB(s, "FIT_INFO1"))
IN27C = {(m["lifestyle"], m["fit"]) for m in X.M}
TOT = X.SUMM["TTL"]["cy"]["sale"]
CO = colors(X)
HOJO = [("Outdoor", "Safari Hat S"), ("Street", "Bucket Hat S")]      # 26S 호조인데 27S 발주에 없는 칸
HS = [s for s in X.CYL if cellof(s) in HOJO]
SF = next(s for s in TOP if cellof(s) == ("Outdoor", "Safari Hat S"))   # 고프코어 경량 나일론 사파리 버킷햇
BK = next(s for s in TOP if cellof(s) == ("Street", "Bucket Hat S"))    # 빈티지 데님 커브 로고 버킷햇
BD = next(s for s in TOP if cellof(s) == ("Street", "Bucket Hat D"))    # 베이직 버킷햇 드롭핏
SW = next(s for s in TOP if cellof(s) == ("Outdoor", "Safari Hat W"))   # 경량 나일론 와이드 사파리햇(26S)
MW = next(m for m in X.M if m["fit"] == "Safari Hat W")
MB = next(m for m in X.M if m["fit"] == "Bucket Hat W")
MAT = lambda b, v, k, lb: b.p(GA["mat"][v]["sale26"][k], lb, f"gap.axes.mat.{v}.sale26.{k}")
GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")


def share(b):
    v = round(sum(s["sale"] for s in HS) / TOT * 100, 1)
    return b.p(v, f"{S26} 호조인데 {S27} 발주에 없는 두 칸 판매 비중(%)", "pack.internal.styles.cy_all (두 칸 판매 합 ÷ pack.internal.summary.TTL.cy.sale)")


def street_share(b):
    v = round(sum(s["sale"] for s in X.CYL if LB(s, "lifestyle") == "Street") / TOT * 100, 1)
    return b.p(v, f"{S26} Street 판매 비중(%)", "pack.internal.styles.cy_all (Street 판매 합 ÷ pack.internal.summary.TTL.cy.sale)")


def tot_all(b, label):
    pv = sum(p["vol"] for p in (A.ACC.get("prop") or []))
    return b.q(A.AL["total"]["total"] + pv, label, "calc.plan.acc.alloc.total.total + calc.plan.acc.prop (vol 합)")


# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 햇 마감 판매율은 전체 {SUM(X, b, 'TTL', 'cy.st', f'{S26} 마감 판매율(%)')}%, 한국 {SUM(X, b, 'KOR', 'cy.st', f'{S26} 마감 판매율(%)')}%, 중국 {SUM(X, b, 'CHN', 'cy.st', f'{S26} 마감 판매율(%)')}%로, "
    f"{S25} 마감(전체 {SUM(X, b, 'TTL', 'ly_close.st', f'{S25} 마감 판매율(%)')}%, 한국 {SUM(X, b, 'KOR', 'ly_close.st', f'{S25} 마감 판매율(%)')}%, 중국 {SUM(X, b, 'CHN', 'ly_close.st', f'{S25} 마감 판매율(%)')}%)보다 모두 낮았습니다. "
    f"전체 판매량은 {S25}보다 {b.p(abs(X.SUMM['TTL']['sale_yoy_same_week_pct']), f'{S25} 대비 판매량 감소율(%)', 'pack.internal.summary.TTL.sale_yoy_same_week_pct (절댓값)')}% 줄었고, 한국 판매량은 {b.p(abs(X.SUMM['KOR']['sale_yoy_same_week_pct']), f'한국 {S25} 대비 판매량 감소율(%)', 'pack.internal.summary.KOR.sale_yoy_same_week_pct (절댓값)')}%, "
    f"중국 판매량은 {b.p(abs(X.SUMM['CHN']['sale_yoy_same_week_pct']), f'중국 {S25} 대비 판매량 감소율(%)', 'pack.internal.summary.CHN.sale_yoy_same_week_pct (절댓값)')}% 줄었습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개로 {S25} {b.n(X.SUMM['TTL']['ly_close']['styles'], f'{S25} 모델 수', 'pack.internal.summary.TTL.ly_close.styles')}개보다 적었습니다. "
    f"{S27} 발주는 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 모델에 한국 {b.q(mv['KOR']['total27'], f'한국 {S27} 발주(pcs)', 'calc.plan.moves.KOR.total27')}pcs, "
    f"중국 {b.q(mv['CHN']['total27'], f'중국 {S27} 발주(pcs)', 'calc.plan.moves.CHN.total27')}pcs입니다. {S27} 발주는 확정된 결과로 보고, {S26} 판매와 시장 신호로 {PLAN} 가이드를 정합니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {X.SW} 대비", top=5)
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Street × Bucket Hat S 칸은 모델 한 주당 기간 판매가 한국 {AP(b, 'HAT_28S', 'regions.KOR.cells[Street|Bucket Hat S].cy.wk_avg', '한국 · Street × Bucket Hat S · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·중국 {AP(b, 'HAT_28S', 'regions.CHN.cells[Street|Bucket Hat S].cy.wk_avg', '중국 · Street × Bucket Hat S · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 두 지역 모두 호조입니다. "
    f"Outdoor × Safari Hat S 칸은 한국 모델 한 주당 {AP(b, 'HAT_28S', 'regions.KOR.cells[Outdoor|Safari Hat S].cy.wk_avg', '한국 · Outdoor × Safari Hat S · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 호조였지만, 중국은 재고 주수가 {AP(b, 'HAT_28S', 'regions.CHN.cells[Outdoor|Safari Hat S].cy.woc', '중국 · Outdoor × Safari Hat S · 재고 주수(주)', 'p')}주로 길어 부진입니다. "
    f"{S27} 발주에 남은 Outdoor × Safari Hat W 칸은 한국 보통, 중국은 모델 한 주당 {AP(b, 'HAT_28S', 'regions.CHN.cells[Outdoor|Safari Hat W].cy.wk_avg', '중국 · Outdoor × Safari Hat W · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·재고 주수 {AP(b, 'HAT_28S', 'regions.CHN.cells[Outdoor|Safari Hat W].cy.woc', '중국 · Outdoor × Safari Hat W · 재고 주수(주)', 'p')}주로 부진입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 3개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {LB(s, 'lifestyle')} × {LB(s, 'FIT_INFO1')}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:3]) +
    f"입니다. 호조였던 Safari Hat S·Bucket Hat S 두 칸이 {S26} 판매 수량의 {share(b)}%를 냈는데, 두 칸 모두 {S27} 발주에 모델이 없습니다. "
    f"{nm(BK)}는 기간 판매 한국 {AP(b, 'HAT_28S', 'styles[' + BK['part_cd'] + '].regions.KOR.sale', nm(BK) + ' · 한국 26S 기간 판매(pcs)')}pcs·중국 {AP(b, 'HAT_28S', 'styles[' + BK['part_cd'] + '].regions.CHN.sale', nm(BK) + ' · 중국 26S 기간 판매(pcs)')}pcs로 두 지역 모두 호조였습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
b = Blk()
singles.append(b.out(
    f"{S26} 소재별로 보면 nylon_shell(나일론) 모델 {b.n(GA['mat']['nylon_shell']['sale26']['n'], f'nylon_shell · {S26} 모델 수', 'gap.axes.mat.nylon_shell.sale26.n')}개가 판매 수량의 {MAT(b, 'nylon_shell', 'sale_pct', f'nylon_shell · {S26} 판매 비중(%)')}%를 냈고 "
    f"판매율은 {MAT(b, 'nylon_shell', 'st', f'nylon_shell · {S26} 판매율(%)')}%였습니다. denim 모델 {b.n(GA['mat']['denim']['sale26']['n'], f'denim · {S26} 모델 수', 'gap.axes.mat.denim.sale26.n')}개({nm(BK)})는 판매 수량의 "
    f"{MAT(b, 'denim', 'sale_pct', f'denim · {S26} 판매 비중(%)')}%, 판매율 {MAT(b, 'denim', 'st', f'denim · {S26} 판매율(%)')}%로 판매율이 가장 높았습니다. "
    f"{S27} 발주 소재는 nylon_shell {G28(b, 'mat', 'nylon_shell', f'MLB {S27} 발주 nylon_shell 비중(%)')}%, plain_woven {G28(b, 'mat', 'plain_woven', f'MLB {S27} 발주 plain_woven 비중(%)')}%이고 denim 모델은 없습니다.",
    tag="소재 · denim 판매율 가장 높음"))
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"{S26}에 판매가 있었는데 {S27} 발주에 모델이 없는 칸은 Outdoor × Safari Hat S({nm(SF)} {ST(b, SF, 'sale', f'{S26} 판매(pcs)', 'q')}pcs 등), Street × Bucket Hat S({nm(BK)} {ST(b, BK, 'sale', f'{S26} 판매(pcs)', 'q')}pcs), "
    f"Street × Bucket Hat D({nm(BD)} {ST(b, BD, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)입니다. 이 가운데 호조 칸(한국 Safari Hat S, 한국·중국 Bucket Hat S)은 "
    f"모델 1개를 다시 넣을 때의 칸 물량을 PART 5에 계산했습니다. 중국 Safari Hat S(부진)와 Bucket Hat D(한국 부진·중국 보통)는 다시 넣지 않습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
tm, mu, ig, rd, br = MK["tmall"], MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
rv = {t["theme"]: t for t in mu["reviews"]}
MD = mu["design"]
VK = ("bucket", "straw", "white")
p2 = []
b = Blk()
gk = tkn("그래픽")
p2.append(dict(src="티몰", title="티몰 햇은 상위 상품이 적고, 자수·프린트 버킷햇의 상품당 판매량이 전체 평균의 두 배였습니다",
               saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 햇 신상 판매량 상위 상품을 모았더니 MLB를 뺀 상품이 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개였습니다. "
                   f"그래픽(印花·图案·字母) 상품은 상품 수의 {b.p(TK[gk]['n_pct'], '티몰 그래픽 · 상품 수 비중(%)', f'calc.market.tmall.kw.{gk}.n_pct')}%, 판매량의 {b.p(TK[gk]['qty_pct'], '티몰 그래픽 · 판매량 비중(%)', f'calc.market.tmall.kw.{gk}.qty_pct')}%였고, "
                   f"상품당 판매량은 전체 평균을 {b.n(100, '상품당 판매량 기준값(전체 평균)', '정의')}으로 놓으면 {b.n(TK[gk]['per_vs_all'], '티몰 그래픽 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{gk}.per_vs_all')}이었습니다.",
               compare=f"티몰 상위 그래픽 상품은 꽃 자수·동물 무늬를 넣은 여성 버킷햇입니다. MLB {S26} 중국 기간 판매는 {n0(X_ap('regions.CHN.item.cy.sale'))}pcs로 {S25} 같은 기간보다 {f1(abs(X_ap('regions.CHN.item.growth')))}% {ud('HAT_28S', 'regions.CHN.item.growth')}았습니다. 상품 수가 적어 디자인 비중은 비교하지 않았습니다.",
               use=f"{PLAN} 중국 Wellness 버킷햇은 {S27} 발주 모델의 판매를 보고 자수·프린트 사양을 더할지 정합니다.",
               ev=list(b.ev) + [X.now_ev[2], X.cl_ev[2]], imgs=TK[gk]["top"][:3], verdict={k: "자료 없음" for k in VK}))
b = Blk()
p2.append(dict(src="무신사", title="무신사 햇 랭킹은 Bucket Hat이 가장 많고, 후기는 핏·사이즈 이야기가 가장 많았습니다",
               saw=f"무신사 버킷·사파리햇 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})에서 디자인은 "
                   f"Bucket Hat {b.p(MD['Bucket Hat']['pct'], '무신사 Bucket Hat 비중(%)', 'calc.market.musinsa.design.Bucket Hat.pct')}%, Boonie Hat {b.p(MD['Boonie Hat']['pct'], '무신사 Boonie Hat 비중(%)', 'calc.market.musinsa.design.Boonie Hat.pct')}%, "
                   f"Wide-brim Sun Hat {b.p(MD['Wide-brim Sun Hat']['pct'], '무신사 Wide-brim Sun Hat 비중(%)', 'calc.market.musinsa.design.Wide-brim Sun Hat.pct')}%였습니다. "
                   f"후기 {b.n(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 핏·사이즈를 말한 후기가 {b.p(rv['핏·사이즈']['mention_pct'], '핏·사이즈 언급 비중(%)', 'calc.market.musinsa.reviews')}%, "
                   f"색상이 {b.p(rv['색상']['mention_pct'], '색상 언급 비중(%)', 'calc.market.musinsa.reviews')}%였습니다.",
               compare=f"MLB {S26} 판매도 Bucket Hat 칸이 가장 컸고, 무신사 Bucket Hat 가격 가운데값은 {b.n(int(MD['Bucket Hat']['price_med']), '무신사 Bucket Hat 가격 가운데값(원)', 'calc.market.musinsa.design.Bucket Hat.price_med')}원입니다. "
                       "낮은 점수 후기에는 챙이 흐물거린다는 불만과 사진과 다른 색상 불만이 있었습니다.",
               use=f"{PLAN}에 다시 넣는 Bucket Hat S는 챙 심지와 실제 색상 사진을 상세 페이지에 같이 싣습니다.",
               ev=list(b.ev), verdict={"bucket": "같음", "straw": "자료 없음", "white": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 햇은 Bucket Hat이 6할을 넘었고, braided_straw(밀짚) 소재가 2할 가까이 있었습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 햇 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Bucket Hat {GEV(b, 'design', 'Bucket Hat', '경쟁사', '경쟁사 Bucket Hat 비중(%)')}%, "
                   f"Wide-brim Sun Hat {GEV(b, 'design', 'Wide-brim Sun Hat', '경쟁사', '경쟁사 Wide-brim Sun Hat 비중(%)')}%였고, 소재는 braided_straw {GEV(b, 'mat', 'braided_straw', '경쟁사', '경쟁사 braided_straw 비중(%)')}%, "
                   f"컬러는 black {GEV(b, 'color', 'black', '경쟁사', '경쟁사 black 비중(%)')}%, beige {GEV(b, 'color', 'beige', '경쟁사', '경쟁사 beige 비중(%)')}%, white {GEV(b, 'color', 'white', '경쟁사', '경쟁사 white 비중(%)')}%였습니다.",
               compare=f"MLB {S27} 발주 디자인은 Bucket Hat·Wide-brim Sun Hat 각 {G28(b, 'design', 'Bucket Hat', f'MLB {S27} 발주 Bucket Hat 비중(%)')}%이고, braided_straw·white 모델은 없습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"braided_straw는 참고할 MLB 모델이 없어 후보로만 두고, white는 {PLAN}에 다시 넣는 Bucket Hat S의 컬러 후보로 둡니다.",
               ev=list(b.ev), verdict={"bucket": "같음", "straw": "같음", "white": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 햇은 Wide-brim Sun Hat과 Bucket Hat이 비슷하게 많았습니다",
               saw=f"인스타 햇 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Wide-brim Sun Hat {b.p(ig['design']['dist']['Wide-brim Sun Hat'], '인스타 Wide-brim Sun Hat 비중(%)', 'calc.market.insta.design.dist.Wide-brim Sun Hat')}%, "
                   f"Bucket Hat {b.p(ig['design']['dist']['Bucket Hat'], '인스타 Bucket Hat 비중(%)', 'calc.market.insta.design.dist.Bucket Hat')}%, Cloche Hat {b.p(ig['design']['dist']['Cloche Hat'], '인스타 Cloche Hat 비중(%)', 'calc.market.insta.design.dist.Cloche Hat')}%였습니다. "
                   f"컬러는 beige {GEV(b, 'color', 'beige', '인스타', '인스타 beige 비중(%)')}%, black {GEV(b, 'color', 'black', '인스타', '인스타 black 비중(%)')}%, white {GEV(b, 'color', 'white', '인스타', '인스타 white 비중(%)')}%였습니다.",
               compare=f"인스타 게시물에는 braided_straw 소재가 없었고, crochet(코바늘 뜨개) 소재가 {GEV(b, 'mat', 'crochet', '인스타', '인스타 crochet 비중(%)')}%였습니다.",
               use=f"{PLAN} Wide-brim Sun Hat은 {S27} 발주 Safari Hat W 모델을 유지하는 근거로 씁니다.",
               ev=list(b.ev), verdict={"bucket": "다름", "straw": "다름", "white": "같음"}))
b = Blk()
p2.append(dict(src="RED", title="RED 햇 게시물은 12건뿐이고 절반이 Cowboy Hat이었습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 햇 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Cowboy Hat {b.p(rd['design']['dist']['Cowboy Hat'], 'RED Cowboy Hat 비중(%)', 'calc.market.red.season.design.dist.Cowboy Hat')}%, 컬러는 white {b.p(rd['color']['dist']['white'], 'RED white 비중(%)', 'calc.market.red.season.color.dist.white')}%, "
                   f"소재는 felt {b.p(rd['mat']['dist']['felt'], 'RED felt 비중(%)', 'calc.market.red.season.mat.dist.felt')}%, braided_straw {b.p(rd['mat']['dist']['braided_straw'], 'RED braided_straw 비중(%)', 'calc.market.red.season.mat.dist.braided_straw')}%였습니다.",
               compare=f"RED 게시물은 {S26} 판매 기간 끝(8월)에만 모여 있고 Bucket Hat 게시물이 없어, MLB 판매 칸과 직접 비교하기 어렵습니다.",
               use=f"Cowboy Hat·felt는 한 출처 신호라 {PLAN} 구성에 넣지 않습니다.",
               ev=list(b.ev), verdict={"bucket": "다름", "straw": "같음", "white": "같음"}))

wK, wC = CO["KOR"], CO["CHN"]
claims = grade_claims([
    dict(key="bucket", claim="시장 햇은 Bucket Hat 비중이 가장 크다", own=f"MLB {S26} Street × Bucket Hat S가 한국·중국 모두 호조였는데 {S27} 발주 Bucket Hat은 Wellness 와이드 1개뿐임", action="Bucket Hat S 칸에 모델을 다시 넣는 안을 결정에 올림"),
    dict(key="straw", claim="경쟁사·RED 햇은 braided_straw(밀짚) 소재가 1할을 넘는다", own=f"MLB {S26}·{S27} 발주 모두 braided_straw 모델 없음(자사 근거 없음)", action="참고 모델이 없어 물량 없이 후보로만 둠"),
    dict(key="white", claim="시장 햇 컬러에 white가 1할 이상 있다", own=f"MLB {S27} 발주에 white 없음, {S26} 중국 white 판매율은 중국 컬러 평균과 차이 없음", action=f"{PLAN}에 다시 넣는 Bucket Hat S의 컬러 후보로 둠"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, "
    f"근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개이고 확대 후보와 제외 후보는 없습니다. "
    f"근거 없음 모델은 {S26}에 같은 칸 모델이 없던 Wellness × Bucket Hat W {nm(MB)}({MB['code']})입니다."), qty=qty_pool(A))
rec_groups_ = rec_groups(A)
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} 발주 모델 {b.n(CNT['judged'], f'판정한 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 확대 후보도 없습니다. "
                  f"호조인데 {S27} 발주에 없는 Outdoor × Safari Hat S·Street × Bucket Hat S는 PART 5에서 다시 넣을지 정합니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"BRIM": "챙 길이", "GRAPHIC": "그래픽", "WASHED": "워싱", "FIT_INFO1": "핏", "PRICE_BAND": "가격대"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
pK, _ = prop_sum(A, Blk(), "KOR", "")
pC, _ = prop_sum(A, Blk(), "CHN", "")
pS, _ = prop_sum(A, Blk(), "SEA", "")
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26} 호조 칸인데 {S27} 발주에 없는 칸은 한국 Outdoor × Safari Hat S({nm(SF)}, 한국 기간 판매 {AP(b, 'HAT_28S', 'styles[' + SF['part_cd'] + '].regions.KOR.sale', nm(SF) + ' · 한국 26S 기간 판매(pcs)')}pcs)와 "
    f"한국·중국 Street × Bucket Hat S({nm(BK)}, 재고 주수 한국 {AP(b, 'HAT_28S', 'styles[' + BK['part_cd'] + '].regions.KOR.woc', nm(BK) + ' · 한국 재고 주수(주)', 'p')}주·중국 {AP(b, 'HAT_28S', 'styles[' + BK['part_cd'] + '].regions.CHN.woc', nm(BK) + ' · 중국 재고 주수(주)', 'p')}주)입니다. "
    f"두 칸에 모델을 1개씩 다시 넣으면 칸 계산식 물량은 한국 Safari Hat S {PR(A, b, 'KOR', 'Outdoor', 'Safari Hat S', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs, "
    f"Bucket Hat S 한국 {PR(A, b, 'KOR', 'Street', 'Bucket Hat S', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs·중국 {PR(A, b, 'CHN', 'Street', 'Bucket Hat S', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs입니다. "
    f"{S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았던 컬러가 한국·중국 모두 없어, 다시 넣는 모델의 컬러는 {S26} 같은 모델 컬러에서 시작합니다.")
b = Blk()
d2 = b.out(
    f"방향 2(시장에 있는데 MLB에 없는 상품): braided_straw(밀짚) 소재는 경쟁사 {GEV(b, 'mat', 'braided_straw', '경쟁사', '경쟁사 braided_straw 비중(%)')}%·RED {GEV(b, 'mat', 'braided_straw', 'RED', 'RED braided_straw 비중(%)')}%, "
    f"Cloche Hat은 인스타 {GEV(b, 'design', 'Cloche Hat', '인스타', '인스타 Cloche Hat 비중(%)')}%·RED {GEV(b, 'design', 'Cloche Hat', 'RED', 'RED Cloche Hat 비중(%)')}%로 두 출처에서 10%를 넘었습니다. "
    f"두 사양 모두 {S26}·{S27} 발주에 참고할 MLB 모델이 없어 시험 상한을 계산할 수 없으므로, 물량 없이 후보로만 둡니다. "
    f"white 컬러는 경쟁사 {GEV(b, 'color', 'white', '경쟁사', '경쟁사 white 비중(%)')}%·인스타 {GEV(b, 'color', 'white', '인스타', '인스타 white 비중(%)')}%·RED {GEV(b, 'color', 'white', 'RED', 'RED white 비중(%)')}%로 세 출처 모두 10%를 넘었는데 "
    f"{S27} 발주 컬러 비중은 {G28(b, 'color', 'white', f'MLB {S27} 발주 white 비중(%)')}%입니다. {S26} 중국 white 판매율은 {CF(b, 'CHN', 'white', X.C['color']['region']['CHN']['fam']['white'], S26)}%로 "
    f"중국 컬러 평균 {b.p(X.C['color']['region']['CHN']['avg'], f'중국 · {S26} 컬러 평균 판매율(%)', 'calc.color.region.CHN.avg')}%와 차이가 없어, white는 다시 넣는 Bucket Hat S의 컬러 후보로 두고 칸 물량은 바꾸지 않습니다.")
b = Blk()
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} denim 버킷햇({nm(BK)})의 판매율은 {MAT(b, 'denim', 'st', f'denim · {S26} 판매율(%)')}%로 햇 소재 가운데 가장 높았고, "
    f"nylon_shell 모델은 판매 수량의 {MAT(b, 'nylon_shell', 'sale_pct', f'nylon_shell · {S26} 판매 비중(%)')}%를 냈습니다. "
    f"{PLAN}에 다시 넣는 Bucket Hat S는 denim 사양을, Safari Hat S는 경량 나일론 사양을 유지합니다. 무신사 낮은 점수 후기에 챙이 흐물거린다는 불만이 있어, "
    f"업그레이드는 챙 심지와 사이즈 조절 끈 같은 착용감 사양에서 찾습니다.")
b = Blk()
P_ = pool(A)
UD = lambda v: "적고" if v < 0 else "많고"
fits = all(prop_sum(A, Blk(), r, "")[0] <= (P_.get(r) or {}).get("vol", 0) for r in ("KOR", "CHN", "SEA"))
reg_b = b.out(
    f"{PLAN} 물량은 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% {UD(A.AL['vs_stor_pct']['KOR'])}, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% {UD(A.AL['vs_stor_pct']['CHN'])}, "
    f"동남아 등은 {A.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs입니다. "
    f"한국·중국 물량이 {S26} 입고보다 많은 것은 {S26} 판매(한국 {b.q(P_['KOR']['sale_proj'], '한국 · 품목 기간 판매 예상(pcs)', 'calc.plan.acc.alloc.pool.KOR.sale_proj')}pcs, 중국 {b.q(P_['CHN']['sale_proj'], '중국 · 품목 기간 판매 예상(pcs)', 'calc.plan.acc.alloc.pool.CHN.sale_proj')}pcs)가 {S26} 입고보다 많았기 때문입니다. "
    f"{S26} 판매의 {share(b)}%를 낸 호조 두 칸이 {S27} 발주에 없어, 판매 이력이 없는 Wellness 버킷햇 모델 하나가 이 가운데 한국 {b.q(P_['KOR']['vol'], '한국 · 판매 이력 없는 칸 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.KOR.vol')}pcs, "
    f"중국 {b.q(P_['CHN']['vol'], '중국 · 판매 이력 없는 칸 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.CHN.vol')}pcs를 받습니다. "
    + readd_text(A, b, "Wellness 버킷햇") + f" {S26} 시즌 전체 입고는 {A.AT(b, 'stor_cy', 'total', f'{S26} 시즌 전체 입고(pcs)')}pcs입니다.")
b = Blk()
cn_b = b.out(
    f"중국 Outdoor × Safari Hat W는 {S27} 발주가 {b.q(MW['ord_chn'], f'중국 {S27} 발주 · {nm(MW)}(pcs)', 'calc.models27.' + MW['code'] + '.ord_chn')}pcs인데, "
    f"{S26} 같은 칸이 모델 한 주당 기간 판매 {AP(b, 'HAT_28S', 'regions.CHN.cells[Outdoor|Safari Hat W].cy.wk_avg', '중국 · Outdoor × Safari Hat W · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·재고 주수 {A.AR(b, 'CHN', 'Outdoor', 'Safari Hat W', 'woc', '재고 주수(주)')}주로 부진이었습니다. "
    f"칸 계산식은 {S26} 판매와 목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주로 중국 물량을 {A.AR(b, 'CHN', 'Outdoor', 'Safari Hat W', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs로 계산했습니다. "
    f"{PLAN} 중국 Safari Hat W는 {S27} 발주 수준이 아니라 칸 계산식 물량으로 싣고, 시즌 중 팔리면 리오더합니다.")
b = Blk()
sc_b = b.out(
    f"칸 계산식에 쓴 판매·발주 자료는 TYPE1 HAT(버킷햇·사파리햇)만 담고 있어, 썬캡·매쉬캡·S/S 비니는 칸 등급과 물량 계산에 들어 있지 않습니다. "
    f"이 페이지의 {PLAN} 모델 수와 물량은 버킷햇·사파리햇 기준입니다. 썬캡·매쉬캡·S/S 비니의 {S26} 실적은 아래 묶은 세 아이템 절에 있고, {PLAN} 구성과 물량은 자료 범위를 확인한 뒤 따로 정합니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 판매의 {share(b)}%를 낸 호조 칸 Safari Hat S·Bucket Hat S가 {S27} 발주에 없기 때문에, {PLAN} 햇은 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 유지하고 "
    f"한국 Safari Hat S와 한국·중국 Bucket Hat S에 모델을 다시 넣습니다.")]
b = Blk()
top_new.append(b.out(
    f"{S27} 발주에 남은 Safari Hat W가 한국 보통·중국 부진 칸이고 Wellness 버킷햇은 판매 이력이 없기 때문에, {PLAN} 구성은 늘릴 후보 없이 {S27} 발주 모델을 유지하고 "
    f"Wellness 버킷햇은 판매 이력이 없어 품목 모델당 평균 물량으로 계산합니다."))
b = Blk()
top_new.append(b.out(
    f"white 컬러가 경쟁사·인스타·RED 세 출처에서 모두 10%를 넘었는데 {S27} 발주에 white가 없기 때문에, {PLAN}에 다시 넣는 Bucket Hat S의 컬러 후보로 white를 둡니다."))
b = Blk()
top_new.append(b.out(
    f"판매 이력이 없는 Wellness 버킷햇 모델 하나가 {PLAN} 한국 물량의 {b.p(round(P_['KOR']['vol'] / A.AL['total']['KOR'] * 100, 1), '한국 · 판매 이력 없는 칸 모델 몫 비중(%)', 'calc.plan.acc.alloc.pool.KOR.vol ÷ calc.plan.acc.alloc.total.KOR')}%를 받기 때문에, "
    f"{PLAN}는 호조 칸에 모델을 다시 넣어 그 몫을 판매가 확인된 칸으로 옮깁니다."))
b = Blk()
top_new.append(b.out(
    f"braided_straw·Cloche Hat은 두 출처에서 10%를 넘었지만 참고할 MLB 모델이 없기 때문에, {PLAN}에는 물량 없이 후보로만 둡니다."))

p5 = [d1, d2, d3, reg_b, cn_b, sc_b, pool_block(A, '햇'), A.init_compare(), X.p5_tail()]
gaps = [
    f"{S27} 판매는 2월 이후에 시작해, {S27} 발주 모델의 판매 결과는 아직 없습니다. {PLAN} 가이드는 {S26} 판매와 {S27} 발주 구성으로만 정했습니다.",
    "칸 계산식 자료는 TYPE1 HAT(버킷햇·사파리햇)만 담고 있습니다. 썬캡·매쉬캡·S/S 비니는 이 페이지 물량에 들어 있지 않습니다(자료 범위 확인 필요).",
    "시장 디자인 비교는 MLB 햇을 핏 칸으로 맞춰 계산했습니다. Bucket Hat 칸은 Bucket Hat, Safari Hat W는 Wide-brim Sun Hat, 나머지 Safari Hat은 Boonie Hat입니다.",
    f"티몰 햇 상위 상품은 적어 디자인 비중은 비교하지 않았습니다. RED 게시물은 {S26} 판매 기간 중 8월에만 있습니다.",
    "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
]
b = Blk()
head_lines = [
    f"{S26} 판매의 {share(b)}%를 낸 호조 칸 Safari Hat S·Bucket Hat S가 {S27} 발주에 없기 때문에, {PLAN} 햇은 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 유지하고 두 칸에 모델을 다시 넣습니다.",
    f"· 구성 — 한국 Safari Hat S와 한국·중국 Bucket Hat S에 1개씩 다시 넣고, Wellness 버킷햇은 품목 모델당 평균 물량으로 넣습니다.",
    f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs이고, 호조 칸 다시 넣기는 이 합계 안에서 몫을 나눕니다.",
    "· 시장 — white는 다시 넣는 버킷햇 컬러 후보로, braided_straw·Cloche Hat은 후보로만 둡니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {f"I{i}": Blk().out(t) for i, t in enumerate([
    f"{PLAN}는 호조 칸 Bucket Hat S(한국·중국)·Safari Hat S(한국)에 모델을 1개씩 다시 넣고, {S27} 발주 와이드 모델은 모두 유지하는 안을 방향 1로 둡니다.",
    f"한국 {PLAN} 물량은 이니셜이 아니라 리오더까지 합한 칸 계산식으로 다시 정했습니다.",
    None,
    f"Street × Bucket Hat S에 다시 넣는 모델은 denim 사양을 유지하고, 물량은 칸 계산식으로 정합니다.",
    f"{PLAN}는 다시 넣는 두 칸의 가격을 {S26} 같은 칸 정가에서 시작하고, Wellness 와이드 버킷햇은 판매 이력이 없어 품목 모델당 평균 물량으로 넣습니다.",
    "썬캡·매쉬캡은 칸 계산식 자료(TYPE1 HAT)에 들어 있지 않아, 이 페이지에서는 물량을 계산하지 않았습니다. 썬캡·매쉬캡 구성은 자료 범위를 확인한 뒤 따로 정합니다.",
], start=1) if t}
b = Blk()
insight_so["I3"] = b.out(f"중국 {PLAN} 물량은 {S27} 발주가 아니라 칸 계산식으로 정해, Safari Hat W는 {A.AR(b, 'CHN', 'Outdoor', 'Safari Hat W', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs, "
                         f"다시 넣는 Bucket Hat S는 {PR(A, b, 'CHN', 'Street', 'Bucket Hat S', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs입니다.")

out = dict(stem=STEM, title=f"{STEM} {PLAN} — {S26} 판매와 {S27} 발주(결과)로 본 {PLAN} 가이드", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups_), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=pool_rules(A), counts=CNT,
           decisions_extra=[
               dict(question=f"호조인데 {S27} 발주에 없는 Safari Hat S(한국)·Bucket Hat S(한국·중국)에 모델을 다시 넣을까?", options=["칸마다 1개씩 다시 넣습니다", f"{S27} 발주 그대로 둡니다"],
                    recommend="칸마다 1개씩 다시 넣습니다", why=d1["text"]),
               dict(question="다시 넣는 Bucket Hat S에 white 컬러를 더할까?", options=["white를 컬러 후보로 둡니다", f"{S26} 컬러 그대로 둡니다"],
                    recommend="white를 컬러 후보로 둡니다", why=d2["text"]),
               dict(question="썬캡·매쉬캡·S/S 비니 구성은 어떻게 정할까?", options=["자료 범위를 확인한 뒤 따로 정합니다", "이 페이지 구성에 포함합니다"],
                    recommend="자료 범위를 확인한 뒤 따로 정합니다", why=sc_b["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, fix_more(out))
