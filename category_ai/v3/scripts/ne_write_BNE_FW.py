"""12/22 새 판 용품 BNE(비니·동절 모자) FW 원고 — 26F 판매(진행 중) → 27F RAW → 27FW 방향.
공용 생성기 scripts/ne_write_acc.py · 모자 보조 scripts/ne_write_hat_kit.py · 의류 원고 도구 scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/BNE.json 만 쓴다.
BNE 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 21개, 27F RAW 16줄(품번이 빈 줄 1개가 '페미닌 스트라이프 이어플랩 미야옹 비니'와 이름이 같음 → 확인 필요), 선발주 없음.
- Street × Mid Beanie가 두 지역 호조이고 판매 대부분을 낸다. Outdoor × Mid Beanie도 두 지역 호조인데 27F RAW에 모델이 없다.
- 26F 판매의 7할 넘게 낸 Ultra Thick 실 모델이 27F RAW에 없다.
- 시장: Uncuffed Beanie가 경쟁사 Sportive·Outdoor 브랜드에서 MLB보다 많아 시장 추가 2묶음(시험 상한).
- 컬러: 한국 grey, 중국 black이 두 해 모두 지역 평균보다 높다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=BNE python scripts/ne_write_BNE_FW.py  →  analysis/new/BNE.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims
from ne_write_hat_kit import fix_more, nm, ST, colors, CF, PR, qty_pool, pool_block, pool_rules, pool, readd_text
from ne_write_hat_kit import AP, ud, accp_get as _ag   # 12/22 용품 v2: 기간 판매 계산값(accp)·새 판정
X_ap = lambda path: _ag('BNE', path)

A = Acc("BNE", "비니")
P_ = pool(A)
PZ = [r for r in ("KOR", "SEA") if r in P_ and not P_[r]["vol"]]
X = A.X
S26, S25, S27, PLAN, SW, S26A, WK = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A, X.WK
CNT, MK = X.CNT, X.MK
sn, sw, yoy = X.st_now, X.st_sw, X.yoy
GA = X.GA
LEAD = A.lead
ADDS = X.ADDS
SUMS = X.SUMM
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
LB = lambda s, k: (s.get("labels") or {}).get(k)
cellof = lambda s: (LB(s, "lifestyle"), LB(s, "FIT_INFO1"))
TOT = SUMS["TTL"]["cy"]["sale"]
CO = colors(X)
OD = [s for s in TOP if cellof(s) == ("Outdoor", "Mid Beanie")]
UT = [s for s in X.CYL if LB(s, "DENIER_YARN") == "Ultra Thick"]
SG = X.O["singles"]
ai = {(a["lifestyle"], a["fit"]): i for i, a in enumerate(ADDS)}
iS, iO = ai[("Sportive", "Mid Beanie")], ai[("Outdoor", "Mid Beanie")]
BLANK = [m for m in X.M if not (m.get("code") or "").strip()]
GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")
S26D = lambda b, v, k, lb: b.p(GA["design"][v]["sale26"][k], lb, f"gap.axes.design.{v}.sale26.{k}")
AE = lambda b, i, path, lb, kind="q": getattr(b, kind)(_dig(ADDS[i], path), lb, f"gap.adds.{i}.{path}")
SGv = lambda b, ax, v, r, k, lb: b.p(SG[ax][v][r][k], lb, f"calc.own.singles.{ax}.{v}.{r}.{k}")


def _dig(o, path):
    for p in path.split("."):
        o = o[p]
    return o


def YO(b, r, lb):
    return b.p(abs(yoy[r]), lb, f"pack.internal.summary.{ {'ALL': 'TTL'}.get(r, r) }.sale_yoy_same_week_pct (절댓값)")


def ut_share(b):
    return b.p(round(sum(s["sale"] for s in UT) / TOT * 100, 1), f"Ultra Thick · {S26} 판매 비중(%)", "pack.internal.styles.cy_all (Ultra Thick 판매 합 ÷ pack.internal.summary.TTL.cy.sale)")


gK, wK, pK = (X.C["color"]["region"]["KOR"]["fam"][f] for f in ("grey", "white", "pink"))
bC = X.C["color"]["region"]["CHN"]["fam"]["black"]
CAV = lambda b, r: b.p(X.C["color"]["region"][r]["avg"], f"{RG[r]} · {S26} 컬러 평균 판매율(%)", f"calc.color.region.{r}.avg")
CLY = lambda b, r, f, lb: b.p(X.C["color"]["region"][r]["fam"][f]["ly_st"], lb, f"calc.color.region.{r}.fam.{f}.ly_st")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26A} 비니 판매율은 전체 {b.p(sn['ALL'], f'전체 · {S26A} 판매율(%)', 'pack.internal.summary.TTL.cy.st')}%로 {SW} {b.p(sw['ALL'], f'전체 · {SW} 판매율(%)', 'pack.internal.summary.TTL.ly_same_week.st')}%보다 낮습니다. "
    f"한국 판매율은 {b.p(sn['KOR'], f'한국 · {S26A} 판매율(%)', 'pack.internal.summary.KOR.cy.st')}%로 {SW} {b.p(sw['KOR'], f'한국 · {SW} 판매율(%)', 'pack.internal.summary.KOR.ly_same_week.st')}%보다 낮고, "
    f"중국 판매율은 {b.p(sn['CHN'], f'중국 · {S26A} 판매율(%)', 'pack.internal.summary.CHN.cy.st')}%로 {SW} {b.p(sw['CHN'], f'중국 · {SW} 판매율(%)', 'pack.internal.summary.CHN.ly_same_week.st')}%와 비슷합니다. "
    f"판매량은 {SW}보다 전체 {YO(b, 'ALL', f'전체 · {SW} 대비 판매량 증가율(%)')}%, 한국 {YO(b, 'KOR', f'한국 · {SW} 대비 판매량 증가율(%)')}%, 중국 {YO(b, 'CHN', f'중국 · {SW} 대비 판매량 증가율(%)')}% 늘었습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개, {S27} RAW는 {b.n(CNT['n27'], f'{S27} RAW 줄 수', 'calc.models27 (센 수)')}줄입니다. "
    f"{S27} RAW 모델은 모두 새 품번이고 아직 {S27} 선발주가 없습니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=5)
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Street × Mid Beanie 칸은 모델 한 주당 기간 판매가 한국 {AP(b, 'BNE', 'regions.KOR.cells[Street|Mid Beanie].cy.wk_avg', '한국 · Street × Mid Beanie · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·중국 {AP(b, 'BNE', 'regions.CHN.cells[Street|Mid Beanie].cy.wk_avg', '중국 · Street × Mid Beanie · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 두 지역 모두 호조입니다. "
    f"Outdoor × Mid Beanie 칸은 모델 한 주당 한국 {AP(b, 'BNE', 'regions.KOR.cells[Outdoor|Mid Beanie].cy.wk_avg', '한국 · Outdoor × Mid Beanie · 모델 한 주당 기간 판매(pcs)', 'p')}pcs·중국 {AP(b, 'BNE', 'regions.CHN.cells[Outdoor|Mid Beanie].cy.wk_avg', '중국 · Outdoor × Mid Beanie · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 지역 가운데값보다 적어 두 지역 모두 보통이고, {S27} RAW에 모델이 없습니다. "
    f"Sportive × Mid Beanie 칸은 한국 모델 한 주당 {AP(b, 'BNE', 'regions.KOR.cells[Sportive|Mid Beanie].cy.wk_avg', '한국 · Sportive × Mid Beanie · 모델 한 주당 기간 판매(pcs)', 'p')}pcs로 부진입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 3개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:3]) +
    f"로 모두 Street × Mid Beanie입니다. 1위 {nm(TOP[0])}는 기간 판매 한국 {AP(b, 'BNE', 'styles[' + TOP[0]['part_cd'] + '].regions.KOR.sale', nm(TOP[0]) + ' · 한국 26F 기간 판매(pcs)')}pcs·중국 {AP(b, 'BNE', 'styles[' + TOP[0]['part_cd'] + '].regions.CHN.sale', nm(TOP[0]) + ' · 중국 26F 기간 판매(pcs)')}pcs로 두 지역 모두 호조였습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
b = Blk()
singles.append(b.out(
    f"실 두께가 Ultra Thick인 모델 {b.n(len(UT), f'Ultra Thick · {S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개가 {S26} 판매 수량의 {ut_share(b)}%를 냈고, "
    f"판매율은 한국 {SGv(b, 'DENIER_YARN', 'Ultra Thick', 'KOR', 'st', f'Ultra Thick · 한국 {S26} 판매율(%)')}%, 중국 {SGv(b, 'DENIER_YARN', 'Ultra Thick', 'CHN', 'st', f'Ultra Thick · 중국 {S26} 판매율(%)')}%로 "
    f"한국 평균 {b.p(sn['KOR'], f'한국 · {S26A} 판매율(%)', 'pack.internal.summary.KOR.cy.st')}%·중국 평균 {b.p(sn['CHN'], f'중국 · {S26A} 판매율(%)', 'pack.internal.summary.CHN.cy.st')}%보다 높았습니다. "
    f"{S27} RAW에는 Ultra Thick 모델이 {b.n(SG['DENIER_YARN']['Ultra Thick']['ny_n'], f'Ultra Thick · {S27} RAW 모델 수', 'calc.own.singles.DENIER_YARN.Ultra Thick.ny_n')}개이고, "
    f"Thin 모델의 판매율은 한국 {SGv(b, 'DENIER_YARN', 'Thin', 'KOR', 'st', f'Thin · 한국 {S26} 판매율(%)')}%로 낮았는데 {S27} RAW에 {b.n(SG['DENIER_YARN']['Thin']['ny_n'], f'Thin · {S27} RAW 모델 수', 'calc.own.singles.DENIER_YARN.Thin.ny_n')}개 있습니다.",
    tag="실 두께 · Ultra Thick 판매율 높음"))
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
_odt = ", ".join(nm(s) + " " + ST(b, s, "sale", f"{S26} 판매(pcs)", "q") + "pcs" for s in OD)
cells_note = b.out(
    f"{S26}에 판매가 있었는데 {S27} RAW에 모델이 없는 칸은 Outdoor × Mid Beanie({_odt})입니다. "
    f"이 칸은 두 지역 모두 보통이라 칸 계산식 다시 넣기에서 빠졌고, PART 5에서 시장 추가 시험 모델로 봅니다. {S27} RAW의 Oldmoney × Mid Beanie 모델은 {S26} 판매 이력이 없는 칸이라 품목 모델당 평균 물량으로 계산합니다."
    )

# ── PART 2 시장 ──────────────────────────────────────────────────
tm, mu, ig, rd, br = MK["tmall"], MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
rv = {t["theme"]: t for t in mu["reviews"]}
MD = mu["design"]
VK = ("uncuff", "black")
p2 = []
b = Blk()
gk = tkn("기모")
p2.append(dict(src="티몰", title="티몰 비니는 기모 상품의 상품당 판매량이 전체 평균과 비슷했습니다",
               saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 비니 신상 판매량 상위 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
                   f"기모(加绒·磨毛) 상품은 상품 수의 {b.p(TK[gk]['n_pct'], '티몰 기모 · 상품 수 비중(%)', f'calc.market.tmall.kw.{gk}.n_pct')}%, 판매량의 {b.p(TK[gk]['qty_pct'], '티몰 기모 · 판매량 비중(%)', f'calc.market.tmall.kw.{gk}.qty_pct')}%였고, "
                   f"상품당 판매량은 전체 평균을 {b.n(100, '상품당 판매량 기준값(전체 평균)', '정의')}으로 놓으면 {b.n(TK[gk]['per_vs_all'], '티몰 기모 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{gk}.per_vs_all')}이었습니다.",
               compare=f"MLB {S26} 중국 기간 판매는 {n0(X_ap('regions.CHN.item.cy.sale'))}pcs로 {SW}보다 {f1(abs(X_ap('regions.CHN.item.growth')))}% {ud('BNE', 'regions.CHN.item.growth')}았습니다. 티몰 상품명 키워드로는 디자인(접단 여부)을 나눌 수 없어 디자인 비중은 비교하지 않았습니다.",
               use=f"{PLAN} 중국 구성은 Street × Mid Beanie 호조 칸을 중심에 둡니다.",
               ev=list(b.ev) + [X.now_ev[2], X.sw_ev[2]], imgs=TK[gk]["top"][:3], verdict={k: "자료 없음" for k in VK}))
b = Blk()
p2.append(dict(src="무신사", title="무신사 비니 랭킹은 Uncuffed Beanie가 6할을 넘었습니다",
               saw=f"무신사 비니 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})에서 디자인은 "
                   f"Uncuffed Beanie {b.p(MD['Uncuffed Beanie']['pct'], '무신사 Uncuffed Beanie 비중(%)', 'calc.market.musinsa.design.Uncuffed Beanie.pct')}%, Cuffed Beanie {b.p(MD['Cuffed Beanie']['pct'], '무신사 Cuffed Beanie 비중(%)', 'calc.market.musinsa.design.Cuffed Beanie.pct')}%였습니다. "
                   f"후기 {b.n(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 핏·사이즈를 말한 후기가 {b.p(rv['핏·사이즈']['mention_pct'], '핏·사이즈 언급 비중(%)', 'calc.market.musinsa.reviews')}%, "
                   f"두께·계절감이 {b.p(rv['두께·계절감']['mention_pct'], '두께·계절감 언급 비중(%)', 'calc.market.musinsa.reviews')}%였습니다.",
               compare=f"MLB {S26} 판매는 Cuffed Beanie가 판매 수량의 {S26D(b, 'Cuffed Beanie', 'sale_pct', f'MLB {S26} Cuffed Beanie 판매 비중(%)')}%였고, Uncuffed Beanie는 {S26D(b, 'Uncuffed Beanie', 'sale_pct', f'MLB {S26} Uncuffed Beanie 판매 비중(%)')}%였습니다. "
                       f"{S27} RAW의 Uncuffed Beanie 비중은 {G28(b, 'design', 'Uncuffed Beanie', f'MLB {S27} RAW Uncuffed Beanie 비중(%)')}%입니다.",
               use=f"{PLAN} 한국 Uncuffed Beanie는 {S27} RAW 모델과 시장 추가 모델로 시험하고, 물량은 MLB 판매가 있는 Cuffed Beanie 중심으로 둡니다.",
               ev=list(b.ev), verdict={"uncuff": "같음", "black": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 비니는 Cuffed Beanie가 많았지만, Sportive·Outdoor 브랜드는 Uncuffed Beanie가 MLB보다 많았습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 비니 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Cuffed Beanie {GEV(b, 'design', 'Cuffed Beanie', '경쟁사', '경쟁사 Cuffed Beanie 비중(%)')}%, "
                   f"Uncuffed Beanie {GEV(b, 'design', 'Uncuffed Beanie', '경쟁사', '경쟁사 Uncuffed Beanie 비중(%)')}%였습니다. Sportive 브랜드 상품만 보면 Uncuffed Beanie가 MLB보다 {AE(b, iS, 'gap_max', 'Sportive · Uncuffed Beanie 차이(%p)', 'p')}%p, "
                   f"Outdoor 브랜드 상품만 보면 {AE(b, iO, 'gap_max', 'Outdoor · Uncuffed Beanie 차이(%p)', 'p')}%p 많았습니다.",
               compare=f"MLB {S27} RAW의 Sportive·Outdoor 비니에는 Uncuffed Beanie 모델이 없습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Sportive × Mid Beanie와 Outdoor × Mid Beanie에 Uncuffed Beanie 시장 추가 모델을 1개씩 두고, 물량은 시험 상한 안에서만 넣습니다.",
               ev=list(b.ev), verdict={"uncuff": "같음", "black": "자료 없음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 비니는 Uncuffed Beanie가 절반을 넘었습니다",
               saw=f"인스타 {S26} 기간({md(X.iwin[0])}부터) 비니 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Uncuffed Beanie {GEV(b, 'design', 'Uncuffed Beanie', '인스타', '인스타 Uncuffed Beanie 비중(%)')}%, Cuffed Beanie {GEV(b, 'design', 'Cuffed Beanie', '인스타', '인스타 Cuffed Beanie 비중(%)')}%였습니다.",
               compare=f"인스타의 Uncuffed Beanie 비중은 MLB {S27} RAW {G28(b, 'design', 'Uncuffed Beanie', f'MLB {S27} RAW Uncuffed Beanie 비중(%)')}%보다 높습니다.",
               use=f"{PLAN} Uncuffed Beanie 시장 추가 모델의 근거로 씁니다.",
               ev=list(b.ev), verdict={"uncuff": "같음", "black": "자료 없음"}))
b = Blk()
p2.append(dict(src="RED", title="RED 비니 게시물은 Cuffed Beanie가 6할 가까이였고, 컬러는 black이 가장 많았습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 비니 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Cuffed Beanie {GEV(b, 'design', 'Cuffed Beanie', 'RED', 'RED Cuffed Beanie 비중(%)')}%, Uncuffed Beanie {GEV(b, 'design', 'Uncuffed Beanie', 'RED', 'RED Uncuffed Beanie 비중(%)')}%였고, "
                   f"컬러는 black {b.p(rd['color']['dist']['black'], 'RED black 비중(%)', 'calc.market.red.season.color.dist.black')}%, grey {b.p(rd['color']['dist']['grey'], 'RED grey 비중(%)', 'calc.market.red.season.color.dist.grey')}%였습니다.",
               compare=f"MLB {S26} 중국 black 판매율은 {CF(b, 'CHN', 'black', bC, S26)}%로 중국 컬러 평균 {CAV(b, 'CHN')}%보다 높았고, {S25}에도 {CLY(b, 'CHN', 'black', f'중국 black {S25} 판매율(%)')}%로 높았습니다.",
               use=f"중국 {PLAN} 컬러는 black을 중심에 둡니다.",
               ev=list(b.ev), verdict={"uncuff": "다름", "black": "같음"}))

claims = grade_claims([
    dict(key="uncuff", claim="시장 비니는 Uncuffed Beanie 비중이 MLB보다 높다", own=f"MLB {S26} Uncuffed Beanie 판매 비중이 작고 판매율도 평균보다 낮음", action="Sportive·Outdoor에 시장 추가 모델을 시험 상한 안에서만 넣음"),
    dict(key="black", claim="중국 비니 컬러는 black이 가장 많다", own=f"MLB {S26}·{S25} 중국 black 판매율이 두 해 모두 중국 평균보다 높음", action="중국 컬러는 black 중심 유지"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} RAW {b.n(CNT['n27'], f'{S27} RAW 줄 수', 'calc.models27 (센 수)')}줄을 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
    f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개이고 제외 후보는 없습니다. "
    f"근거 없음은 {S26} 판매 이력이 없는 Oldmoney × Mid Beanie 모델입니다."
    + (f" {S27} RAW에는 품번이 빈 줄이 {b.n(len(BLANK), '품번이 빈 RAW 줄 수', 'calc.models27 (code 빈 값 센 수)')}개 있고, 이름이 같은 모델이 따로 있어 중복 입력인지 확인이 필요합니다." if BLANK else "")),
    qty=qty_pool(A))
rec_groups_ = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} RAW {b.n(CNT['judged'], f'판정한 {S27} RAW 줄 수', 'calc.models27 (센 수)')}줄 전부입니다. 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 "
                  f"두 지역 호조인 Street × Mid Beanie·Wellness × Mid Beanie 칸 모델입니다. 호조인데 {S27} RAW에 없는 Outdoor × Mid Beanie는 PART 5에서 다시 넣을지 정합니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"DENIER_YARN": "실 두께", "NECK_TYPE": "접단", "SLOT3_NM": "소재", "RA": "텍스처", "PRICE_BAND": "가격대"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): 한국 grey 컬러 판매율은 {S26} {CF(b, 'KOR', 'grey', gK, S26)}%, {S25} {CLY(b, 'KOR', 'grey', f'한국 grey {S25} 판매율(%)')}%로 두 해 모두 한국 평균({S26} {CAV(b, 'KOR')}%)보다 높았고, "
    f"중국 black은 {S26} {CF(b, 'CHN', 'black', bC, S26)}%로 중국 평균 {CAV(b, 'CHN')}%보다 높았습니다. Street × Mid Beanie 확대 후보에 한국은 grey, 중국은 black을 먼저 겁니다. "
    f"한국 white({CF(b, 'KOR', 'white', wK, S26)}%)·pink({CF(b, 'KOR', 'pink', pK, S26)}%)는 두 해 모두 한국 평균보다 낮아 비중을 늘리지 않습니다. "
    f"컬러 판단은 판매율(보조 지표)로 비교했습니다.")
b = Blk()
d2 = b.out(
    f"방향 2(시장에 있는데 MLB에 없는 상품): Uncuffed Beanie는 경쟁사 Outdoor 브랜드에서 MLB보다 {AE(b, iO, 'gap_max', 'Outdoor · Uncuffed Beanie 차이(%p)', 'p')}%p, Sportive 브랜드에서 {AE(b, iS, 'gap_max', 'Sportive · Uncuffed Beanie 차이(%p)', 'p')}%p 많았고, "
    f"인스타({GEV(b, 'design', 'Uncuffed Beanie', '인스타', '인스타 Uncuffed Beanie 비중(%)')}%)에서도 많았습니다. "
    f"Outdoor × Mid Beanie 시장 추가 모델의 시험 상한은 한국 {AE(b, iO, 'trial.KOR.total', 'Outdoor Uncuffed 시험 상한 · 한국(pcs)')}pcs, 중국 {AE(b, iO, 'trial.CHN.total', 'Outdoor Uncuffed 시험 상한 · 중국(pcs)')}pcs이고"
    f"(참고 모델 {ADDS[iO]['ref']['name']}), Outdoor × Mid Beanie는 두 지역 모두 보통 칸이라 칸 계산식 물량이 아니라 이 시험 상한까지만 넣고 팔리면 리오더합니다. "
    f"Sportive × Mid Beanie 시장 추가 모델은 참고 모델 {ADDS[iS]['ref']['name']}의 {S26} 판매율(보조 지표)이 {AE(b, iS, 'ref.st', '참고 모델 판매율(%)', 'p')}%로 낮아 시험 상한이 한국 {AE(b, iS, 'trial.KOR.total', 'Sportive Uncuffed 시험 상한 · 한국(pcs)')}pcs로 작습니다. 이 수량으로 시험하고 팔리면 리오더합니다.")
b = Blk()
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): Ultra Thick 실 모델이 {S26} 판매 수량의 {ut_share(b)}%를 냈고 판매율(보조 지표)도 한국 {SGv(b, 'DENIER_YARN', 'Ultra Thick', 'KOR', 'st', f'Ultra Thick · 한국 {S26} 판매율(%)')}%로 높았는데, "
    f"{S27} RAW에는 Ultra Thick 모델이 없습니다. Street × Mid Beanie 확대 후보 가운데 Thin·Normal 실 모델의 실 두께를 Ultra Thick·Thick으로 올릴지 본발주 때 정합니다. "
    f"물량은 칸 계산식 안에서 나누므로 모델 사양만 바뀌고 칸 물량은 그대로입니다.")
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% {'적고' if A.AL['vs_stor_pct']['KOR'] < 0 else '많고'}, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% {'적습니다' if A.AL['vs_stor_pct']['CHN'] < 0 else '많습니다'}. "
    f"물량 대부분은 Street × Mid Beanie 칸(한국 {A.AR(b, 'KOR', 'Street', 'Mid Beanie', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs, 중국 {A.AR(b, 'CHN', 'Street', 'Mid Beanie', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs)입니다. "
    + readd_text(A, b, "판매 이력 없는 칸") + " "
    + "방향 2의 시장 추가 시험 물량은 이 물량과 별도입니다.")

b = Blk()
top_new = [b.out(
    f"Street × Mid Beanie가 두 지역 모두 호조이고 {S26} 판매 상위 3개가 모두 이 칸이었기 때문에, {PLAN}는 {S27} RAW를 모두 유지하고 이 칸의 확대 후보를 먼저 늘립니다.")]
b = Blk()
top_new.append(b.out(
    f"Ultra Thick 실 모델이 {S26} 판매 수량의 {ut_share(b)}%를 냈는데 {S27} RAW에는 없기 때문에, {PLAN} Street × Mid Beanie 확대 후보의 실 두께를 본발주 때 올릴지 정합니다."))
b = Blk()
top_new.append(b.out(
    f"한국 grey 판매율(보조 지표)이 두 해 모두 한국 평균보다 높았고({S26} {CF(b, 'KOR', 'grey', gK, S26)}%), 중국 black도 중국 평균보다 높았기 때문에, {PLAN} 확대 후보 컬러는 한국 grey·중국 black을 먼저 겁니다."))
b = Blk()
top_new.append(b.out(
    f"경쟁사 Outdoor 브랜드는 Uncuffed Beanie가 많은데 MLB Outdoor × Mid Beanie는 두 지역 모두 보통이고 {S27} RAW에 모델이 없기 때문에, {PLAN}에 Outdoor Uncuffed Beanie를 시험 상한 물량으로 넣는 안을 결정에 올립니다."))

p5 = [d1, d2, d3, reg_b, pool_block(A, '비니'), A.init_compare(), X.p5_tail()]
gaps = [
    f"{S26} 기간 판매는 시즌 진행 중({WK} 기준) 값이고, {SW}와 비교합니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.",
    f"{S27} RAW 모델은 모두 새 품번이라 스타일 이력이 없고, 같은 칸 등급으로 판정했습니다. {S27} 선발주가 아직 없어 {PLAN} 컬러 비중은 비교하지 못했습니다.",
    f"{S27} RAW에 품번이 빈 줄이 있어 모델 수가 하나 많게 셌을 수 있습니다(확인 필요).",
    "시장 디자인 비교는 MLB 비니의 접단 칸(Cuff·No-Cuff)과 상품명으로 Cuffed·Uncuffed·Earflap Beanie를 맞춰 계산했습니다.",
    "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
]
b = Blk()
head_lines = [
    f"Street × Mid Beanie가 두 지역 모두 호조였기 때문에, {PLAN}는 {S27} RAW를 모두 유지하고 이 칸의 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘립니다.",
    f"· 구성 — Ultra Thick 실 두께와 한국 grey·중국 black 컬러를 확대 후보에 먼저 겁니다.",
    f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — Outdoor·Sportive Uncuffed Beanie는 시험 상한 물량으로 넣고, 팔리면 리오더합니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {
    "I1": Blk().out(f"{PLAN}는 {S27} RAW에 없는 Ultra Thick 실 두께를 Street × Mid Beanie 확대 후보에 넣을지 본발주 때 정하고, 물량은 칸 계산식 안에서 나눕니다."),
    "I2": Blk().out(f"Uncuffed Beanie는 경쟁사 Sportive·Outdoor 브랜드에서 MLB보다 많아, 두 칸 모두 시험 상한 물량으로 넣고 팔리면 리오더합니다."),
    "I3": (lambda bb: bb.out(f"{PLAN} 물량은 이니셜이 아니라 리오더까지 합한 칸 계산식으로 다시 정해, 한국 {A.AT(bb, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs·중국 {A.AT(bb, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs입니다."))(Blk()),
    "I4": Blk().out(f"{S26}는 시즌 진행 중이라, {S26} 마감 판매가 나오면 칸 계산식을 다시 돌려 {PLAN} 물량을 확정합니다."),
    "I5": Blk().out(f"{PLAN} Street × Mid Beanie 확대 후보의 한국 컬러에 grey를 먼저 넣습니다."),
    "I6": (lambda bb: bb.out(f"Wellness × Mid Beanie는 두 지역 모두 호조 칸이라 {S27} RAW 모델을 확대 후보로 두고, 물량은 칸 계산식(한국 {A.AR(bb, 'KOR', 'Wellness', 'Mid Beanie', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs, "
                             f"중국 {A.AR(bb, 'CHN', 'Wellness', 'Mid Beanie', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs)으로 정합니다."))(Blk()),
}

out = dict(stem="BNE", title=f"BNE {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups_), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=pool_rules(A), counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW에 없는 Outdoor × Mid Beanie에 Uncuffed Beanie 모델을 시험으로 넣을까?", options=["시험 상한 물량으로 넣습니다", f"{S27} RAW 그대로 둡니다"],
                    recommend="시험 상한 물량으로 넣습니다", why=d2["text"]),
               dict(question="Street × Mid Beanie 확대 후보의 실 두께를 Ultra Thick·Thick으로 올릴까?", options=["본발주 때 실 두께를 올립니다", f"{S27} RAW 그대로 둡니다"],
                    recommend="본발주 때 실 두께를 올립니다", why=d3["text"]),
               dict(question=f"{S27} RAW의 품번 빈 줄은 중복 입력인가?", options=["MD 확인 뒤 지웁니다", "별도 모델로 둡니다"],
                    recommend="MD 확인 뒤 지웁니다", why=p4["intro"]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, fix_more(out))
