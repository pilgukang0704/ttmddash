"""12/22 새 판 용품 SOX(양말) FW 원고 — 26F 판매(진행 중) → 27F RAW → 27FW 방향.
틀: scripts/ne_write_acc_lt.py(리드타임 미정 품목) → ne_write_acc.py → ne_fw_lower.py. 이 파일은 analysis/new/SOX.json 만 쓴다.
SOX 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 판매의 60%가 3Pack(발목·중목 3족세트)인데 27F RAW 19개는 Single 18개·2Pack 1개로 3Pack이 없다. 3Pack이 든 Daily × Low·Mid 칸은 판매율이 가운데값보다 낮다.
- 26F Daily × Crew(하트 크루 삭스 등)는 한국·중국 모두 호조인데 27F RAW에 모델이 없다. 한국 Daily × Knee도 호조인데 없다.
- 27F RAW는 Oldmoney·Street 중심의 새 칸이라 17개가 근거 없음 → 시험 상한. 27F 선발주는 아직 없다.
- 컬러 '확실' 계열 없음, 27F 선발주가 없어 컬러 비중 비교 없음. 양말 리드타임은 미정(기타 ACC 기본값으로 가정).
- 시장 디자인은 타이츠·레그워머를 뺀 비중(ne_market_gap SOX 분기). Knee-high Socks가 세 출처 모두 10% 이상.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SOX python scripts/ne_write_SOX_FW.py  →  analysis/new/SOX.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc_lt import AccLT, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims

A = AccLT("SOX", "양말", "길이", "Low·Mid·Crew·High·Knee·Fake Socks")
X = A.X
S26, S25, S27, PLAN, SW, S26A, WK = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A, X.WK
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
sn, sw, yoy = X.st_now, X.st_sw, X.yoy
GA = X.GA
CYD = X.CY
nm = lambda s: (s.get("prdt_nm") or "").strip()
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
NY = X.PK["internal"]["styles"].get("ny_all") or []
sale_all = sum(s.get("sale") or 0 for s in X.CYL)
sale_3p = sum(s.get("sale") or 0 for s in X.CYL if (s.get("labels") or {}).get("SLOT3_NM") == "3Pack")
n_single = sum(1 for s in NY if (s.get("labels") or {}).get("SLOT3_NM") == "Single")
n_2p = sum(1 for s in NY if (s.get("labels") or {}).get("SLOT3_NM") == "2Pack")
MISS = A.hojo_missing()
PROP = A.ACC.get("prop") or []
pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
HEART = CYD.get("3ASOCH16N")
ROWS = A.rows
PL = A.ACC["alloc"]["pool"]
trial_sum = {r: sum(x["vol"] for x in ROWS if x["region"] == r and x.get("trial_k")) for r in ("KOR", "CHN")}
trial_n = {r: sum(x["trial_k"] for x in ROWS if x["region"] == r and x.get("trial_k")) for r in ("KOR", "CHN")}
SIGS = {(s["axis"], s["value"]): s for s in A.signal_adds()}
ank = SIGS.get(("design", "Ankle Socks"))
kh = next((a for a in X.ADDS if (a.get("spec") or {}).get("design") == "Knee-high Socks"), None)


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


def PR(b, reg, ls, cell, field, label, kind="q"):
    i = pi[(reg, ls, cell)]
    return getattr(b, kind)(PROP[i][field], f"{RG[reg]} · {ls} × {cell} · {label}", f"calc.plan.acc.prop.{i}.{field}")


# 12/22 용품 v2: 기간 판매 계산(accp) 값
CW = lambda b, reg, ls, cell, f, lb, kind="p": A.AP(b, f"regions.{reg}.cells[{ls}|{cell}].cy.{f}", f"{RG[reg]} · {ls} × {cell} · {lb}", kind)
SA = lambda b, code, reg, f, lb, kind="p": A.AP(b, f"styles[{code}].regions.{reg}.{f}", f"{RG[reg]} · {code} · {lb}", kind)
IT = lambda b, reg, path, lb, kind="p": A.AP(b, f"regions.{reg}.item.{path}", f"{RG[reg]} · {lb}", kind)
UD = lambda reg, a="많고", c="적고": a if A.accp_get(f"regions.{reg}.item.growth") >= 0 else c
GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")
P3 = lambda b: b.p(round(sale_3p * 100 / sale_all, 1), f"{S26} 판매 중 3Pack 비중(%)", "pack.internal.styles.cy_all (3Pack 판매 합 ÷ 판매 합)")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 양말 기간 판매(9/1부터 전주까지)는 한국 {IT(b, 'KOR', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 {S25} 같은 기간보다 {IT(b, 'KOR', 'growth', f'{S25} 같은 기간 대비 증감(%)', 'a')}% {UD('KOR')}, "
    f"중국 {IT(b, 'CHN', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 {IT(b, 'CHN', 'growth', f'{S25} 같은 기간 대비 증감(%)', 'a')}% {UD('CHN', '많습니다', '적습니다')}. "
    f"모델 한 주당 기간 판매는 한국 {IT(b, 'KOR', 'cy.wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs, 중국 {IT(b, 'CHN', 'cy.wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs입니다(판매율 한국 {IT(b, 'KOR', 'cy.st', '판매율(%)')}%·중국 {IT(b, 'CHN', 'cy.st', '판매율(%)')}%, 보조). "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개, {S27} RAW 모델은 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개이고, {S27} RAW 모델은 아직 {S27} 선발주가 없습니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "길이", tag=f"길이 · {SW} 대비", top=6)
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Daily × Crew 칸은 모델 한 주당 기간 판매가 한국 {CW(b, 'KOR', 'Daily', 'Crew', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Daily', 'Crew', 'woc', '재고 주수(주)')}주, "
    f"중국 {CW(b, 'CHN', 'Daily', 'Crew', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·{CW(b, 'CHN', 'Daily', 'Crew', 'woc', '재고 주수(주)')}주로 두 지역 모두 호조입니다. "
    f"3Pack이 든 Daily × Low 칸은 모델 한 주당 기간 판매가 한국 {CW(b, 'KOR', 'Daily', 'Low', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·중국 {CW(b, 'CHN', 'Daily', 'Low', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs로 많지만, 재고 주수가 가운데값보다 길어 두 지역 모두 보통입니다. "
    f"한국은 Daily × High({CW(b, 'KOR', 'Daily', 'High', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·{CW(b, 'KOR', 'Daily', 'High', 'woc', '재고 주수(주)')}주)와 Daily × Knee({CW(b, 'KOR', 'Daily', 'Knee', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·{CW(b, 'KOR', 'Daily', 'Knee', 'woc', '재고 주수(주)')}주)도 호조입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 4개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {(s.get('labels') or {}).get('lifestyle')} × {(s.get('labels') or {}).get('FIT_INFO1')}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:4]) +
    f"입니다. {S26} 판매 수량의 {P3(b)}%가 3Pack이었는데, {S27} RAW 모델 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개는 Single {b.n(n_single, f'{S27} RAW Single 모델 수', 'pack.internal.styles.ny_all (센 수)')}개와 "
    f"2Pack {b.n(n_2p, f'{S27} RAW 2Pack 모델 수', 'pack.internal.styles.ny_all (센 수)')}개로 3Pack이 없습니다. 중국 재고 주수가 가장 짧은 모델은 {nm(HEART)}({HEART['part_cd']}, 중국 기간 판매 {SA(b, '3ASOCH16N', 'CHN', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·재고 주수 {SA(b, '3ASOCH16N', 'CHN', 'woc', '재고 주수(주)')}주)였습니다.",
    tag=f"{S26} 판매 상위 모델 · 3Pack")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
miss_seg = []
for (ls, cell), regs in MISS.items():
    top = A.top_cell_style(ls, cell, 1)
    if top:
        miss_seg.append(f"{'·'.join(RG[r] for r in regs)} {ls} × {cell}({nm(top[0])} {ST(b, top[0], 'sale', f'{S26} 판매(pcs)', 'q')}pcs)")
cells_note = b.out(
    f"{S26} 호조 칸인데 {S27} RAW에 모델이 없는 칸은 " + ", ".join(miss_seg) + "입니다. "
    f"{S27} RAW는 Oldmoney·Street 모델이 대부분이라, {S27} RAW 모델 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개는 {S26}에 같은 칸 모델이 없어 근거 없음으로 판정했습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
mu, ig, rd, br = MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
p2 = []
b = Blk()
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
p2.append(dict(src="무신사", title="무신사 양말 랭킹은 Crew Socks가 절반이었고, 후기는 두께·계절감 이야기가 가장 많았습니다",
               saw=f"무신사 양말 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 Crew Socks {b.p(mu['design']['Crew Socks']['pct'], '무신사 Crew Socks 비중(%)', 'calc.market.musinsa.design.Crew Socks.pct')}%, "
                   f"Ankle Socks {b.p(mu['design']['Ankle Socks']['pct'], '무신사 Ankle Socks 비중(%)', 'calc.market.musinsa.design.Ankle Socks.pct')}%였습니다. "
                   f"후기 중 두께·계절감을 말한 후기가 {b.p(rv['두께·계절감']['mention_pct'], '두께·계절감 언급 비중(%)', 'calc.market.musinsa.reviews')}%, 가성비·가격이 {b.p(rv['가성비·가격']['mention_pct'], '가성비·가격 언급 비중(%)', 'calc.market.musinsa.reviews')}%였고, "
                   f"평점이 가장 낮은 주제는 {low_t['theme']}({b.p(low_t['avg_grade'], low_t['theme'] + ' 평균 평점', 'calc.market.musinsa.reviews')}점)이었습니다.",
               compare=f"MLB {S27} RAW도 Crew Socks 모양이 가장 많아 무신사 주력 모양과 같습니다. MLB {S27} RAW에는 Ankle Socks 모양(Low 길이)이 없습니다.",
               use=f"{PLAN} 상세 페이지에 두께(Thin·Medium·Thick)를 적고, Ankle Socks는 경쟁사 신호로 결정에 올립니다.",
               ev=list(b.ev), verdict={"Knee-high": "자료 없음", "Crew": "같음", "Ankle": "같음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 양말은 Crew Socks가 7할이었고, Ankle Socks와 Knee-high Socks가 각각 1할을 넘었습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 양말 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개(타이츠·레그워머 제외)에서 디자인은 Crew Socks {GEV(b, 'design', 'Crew Socks', '경쟁사', '경쟁사 Crew Socks 비중(%)')}%, "
                   f"Ankle Socks {GEV(b, 'design', 'Ankle Socks', '경쟁사', '경쟁사 Ankle Socks 비중(%)')}%, Knee-high Socks {GEV(b, 'design', 'Knee-high Socks', '경쟁사', '경쟁사 Knee-high Socks 비중(%)')}%였습니다.",
               compare=f"MLB {S27} RAW 모델 중 Crew Socks 모양은 {G28(b, 'design', 'Crew Socks', f'MLB {S27} RAW Crew Socks 비중(%)')}%, Knee-high Socks 모양은 {G28(b, 'design', 'Knee-high Socks', f'MLB {S27} RAW Knee-high Socks 비중(%)')}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Knee-high Socks는 세 출처 모두 10%를 넘어 {PLAN}에 시장 추가 후보로 둡니다.",
               ev=list(b.ev), verdict={"Knee-high": "같음", "Crew": "같음", "Ankle": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 양말은 Crew Socks가 가장 많았고, Knee-high Socks가 두 번째였습니다",
               saw=f"인스타 양말 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 타이츠·레그워머를 뺀 양말 디자인 비중은 "
                   f"Crew Socks {GEV(b, 'design', 'Crew Socks', '인스타', '인스타 Crew Socks 비중(%)')}%, Knee-high Socks {GEV(b, 'design', 'Knee-high Socks', '인스타', '인스타 Knee-high Socks 비중(%)')}%, "
                   f"Slouch Socks {GEV(b, 'design', 'Slouch Socks', '인스타', '인스타 Slouch Socks 비중(%)')}%였습니다.",
               compare=f"MLB {S26} Knee 길이인 플러시 오버 니삭스(3ASOKF166)는 새 품번인데 한국 기간 판매 {SA(b, '3ASOKF166', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·재고 주수 {SA(b, '3ASOKF166', 'KOR', 'woc', '재고 주수(주)')}주로 한국 호조였고, {S27} RAW에는 Knee 길이 모델이 {b.n(sum(1 for m in X.M if m['fit'] == 'Knee'), f'{S27} RAW Knee 모델 수', 'calc.models27 (센 수)')}개 있습니다.",
               use=f"{PLAN} Knee-high Socks는 시장 추가 1개를 시험 상한 안에서 더합니다.",
               ev=list(b.ev), verdict={"Knee-high": "같음", "Crew": "같음", "Ankle": "다름"}))
b = Blk()
p2.append(dict(src="RED", title="RED 양말 게시물은 Crew Socks와 Knee-high Socks가 비슷하게 많았고, 컬러는 white가 절반이었습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 양말 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"타이츠·레그워머를 뺀 양말 디자인 비중은 Crew Socks {GEV(b, 'design', 'Crew Socks', 'RED', 'RED Crew Socks 비중(%)')}%, Knee-high Socks {GEV(b, 'design', 'Knee-high Socks', 'RED', 'RED Knee-high Socks 비중(%)')}%였고, "
                   f"컬러는 white {b.p(rd['color']['dist']['white'], 'RED white 비중(%)', 'calc.market.red.season.color.dist.white')}%, grey {b.p(rd['color']['dist']['grey'], 'RED grey 비중(%)', 'calc.market.red.season.color.dist.grey')}%였습니다.",
               compare=f"MLB {S26} 중국 Daily × Crew 칸은 기간 판매 {CW(b, 'CHN', 'Daily', 'Crew', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·재고 주수 {CW(b, 'CHN', 'Daily', 'Crew', 'woc', '재고 주수(주)')}주로, 중국 칸 중 재고 주수가 가장 짧은 호조 칸이었습니다.",
               use=f"중국 {PLAN}은 Daily × Crew를 다시 넣고, Knee-high Socks 시험은 중국 반응도 같이 봅니다.",
               ev=list(b.ev), verdict={"Knee-high": "같음", "Crew": "같음", "Ankle": "다름"}))

claims = grade_claims([
    dict(key="Knee-high", claim="시장 양말에는 Knee-high Socks가 1~4할 있는데 MLB 27F RAW 비중은 그보다 작다", own=f"MLB {S26} 한국 Daily × Knee 칸은 호조였음", action="시장 추가 1개를 시험 상한 안에서 넣음"),
    dict(key="Crew", claim="시장 양말의 주력 모양은 Crew Socks다", own=f"MLB {S26} Daily × Crew는 한국·중국 모두 호조인데 {S27} RAW에 없음", action="Daily × Crew 호조 상품을 다시 넣는 안을 결정에 올림"),
    dict(key="Ankle", claim="경쟁사 양말에는 Ankle Socks가 1할 넘게 있다", own=f"MLB {S26} 발목 3족세트는 중국 기간 판매 1위 모델이지만 재고 주수가 길어 한국·중국 모두 보통", action="시험 상한만 계산하고 결정에 올림"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} RAW 모델 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, "
    f"근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개" + (f", 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개(한국 호조 칸 Daily × Mid)이고, 제외 후보는 없습니다." if CNT['up'] else "이고, 제외 후보와 확대 후보는 없습니다.") + f" 근거 없음 모델은 {S26}에 같은 칸 모델이 없던 Oldmoney·Street 등의 모델입니다."), qty=A.qty_block())
rec_groups = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {b.n(CNT['judged'], f'판정한 {S27} RAW 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 판매 이력이 없는 칸의 모델은 양말 모델당 평균 물량으로 넣습니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"PRDT_WEIGHT": "로고 기법", "FIT_INFO1": "길이", "FINISHING": "쿠션", "SLOT3_NM": "팩 수", "SHEER": "두께", "SLOT2_NM": "단품·세트",
                       "NECK_TYPE": "로고 위치", "GRAPHIC": "그래픽", "PRICE_BAND": "가격대"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 컬러 계열(판매율 기준)이 한국·중국 모두 없어, {PLAN}에 새로 더할 컬러는 정하지 않습니다. "
    f"{S27} RAW에는 아직 선발주가 없어 컬러 비중도 비교하지 못했습니다. 호조 상품인 {nm(HEART)}({HEART['part_cd']})를 다시 넣는다면 {S26} 컬러를 이어서 쓰고, 새 컬러는 본발주 때 {S26} 마감 기간 판매를 보고 정합니다.")
b = Blk()
segs, aev = X.adds_text()
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): Knee-high Socks는 타이츠·레그워머를 뺀 시장 양말 디자인에서 경쟁사 {GEV(b, 'design', 'Knee-high Socks', '경쟁사', '경쟁사 Knee-high Socks 비중(%)')}%, "
      f"인스타 {GEV(b, 'design', 'Knee-high Socks', '인스타', '인스타 Knee-high Socks 비중(%)')}%, RED {GEV(b, 'design', 'Knee-high Socks', 'RED', 'RED Knee-high Socks 비중(%)')}%인데 "
      f"MLB {S27} RAW에서는 {G28(b, 'design', 'Knee-high Socks', f'MLB {S27} RAW Knee-high Socks 비중(%)')}%입니다. 시장 추가 모델과 시험 상한은 " + ", ".join(segs) + "입니다. ")
if ank and ank.get("ref"):
    t2 += (f"Ankle Socks는 경쟁사 한 출처에서만 10%를 넘어 신호로 둡니다. {S26} {ank['ref']['name']}({ank['ref']['part']})의 판매로 계산한 시험 상한은 "
           f"한국 {b.q(ank['trial']['KOR']['total'], 'Ankle Socks 시험 상한 · 한국(pcs)', 'gap.acc_signal.Ankle Socks.trial.KOR.total')}pcs, 중국 {b.q(ank['trial']['CHN']['total'], 'Ankle Socks 시험 상한 · 중국(pcs)', 'gap.acc_signal.Ankle Socks.trial.CHN.total')}pcs입니다.")
d2 = dict(text=t2.strip(), ev=list(b.ev) + aev)
b = Blk()
seg3 = []
for (ls, cell), regs in MISS.items():
    for r in regs:
        if (r, ls, cell) in pi:
            seg3.append(f"{RG[r]} {ls} × {cell} {PR(b, r, ls, cell, 'vol', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs")
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} 호조 칸인데 {S27} RAW에 모델이 없는 칸이 {b.n(len(MISS), '호조인데 RAW에 없는 칸 수', 'calc.plan.acc.alloc.rows (센 수)')}개입니다. "
    f"Daily × Crew의 {nm(HEART)}({HEART['part_cd']})는 {S26} 기간 판매가 한국 {SA(b, '3ASOCH16N', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·중국 {SA(b, '3ASOCH16N', 'CHN', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs이고, "
    f"재고 주수가 한국 {SA(b, '3ASOCH16N', 'KOR', 'woc', '재고 주수(주)')}주·중국 {SA(b, '3ASOCH16N', 'CHN', 'woc', '재고 주수(주)')}주로 두 지역 모두 호조였습니다. "
    f"하트 자수 크루 삭스의 그래픽을 바꾼 업그레이드 모델을 다시 넣으면, 같은 칸 계산식으로 칸 물량은 " + ", ".join(seg3) + "입니다. "
    f"3Pack은 {S26} 판매 수량의 {P3(b)}%였지만 3Pack이 든 Daily × Low 칸은 재고 주수가 길어 호조가 아니므로, 칸 계산식으로 늘리지 않고 다시 넣을지는 결정에 올립니다.")
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% " + ("많고, " if A.ACC['alloc']['vs_stor_pct']['KOR'] >= 0 else "적고, ") +
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% " + ("많습니다. " if A.ACC['alloc']['vs_stor_pct']['CHN'] >= 0 else "적습니다. ") +
    f"지역 합계는 양말 전체 계산값(기간 판매 예상 + 리드타임 주수 × 시즌 말 4주 평균 판매 − 이어지는 품번 재고)에 호조 칸 품절 손실을 더한 값이고, 이 합계를 판정 칸 계산값과 판매 이력 없는 모델의 모델당 평균 물량 비중으로 나눴습니다. "
    f"그래서 {S27} RAW의 판매 이력 없는 모델 몫은 한국 {b.q(PL['KOR']['vol'], '한국 판매 이력 없는 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.KOR.vol')}pcs({b.n(PL['KOR']['k'], '한국 묶음 모델 수', 'calc.plan.acc.alloc.pool.KOR.k')}개), 중국 {b.q(PL['CHN']['vol'], '중국 판매 이력 없는 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.CHN.vol')}pcs({b.n(PL['CHN']['k'], '중국 묶음 모델 수', 'calc.plan.acc.alloc.pool.CHN.k')}개)입니다. "
    f"중국 합계가 {S26} 중국 입고보다 많은 것은 {S26} 중국 기간 판매 예상 {b.q(PL['CHN']['sale_proj'], '중국 기간 판매 예상(pcs)', 'calc.plan.acc.alloc.pool.CHN.sale_proj')}pcs가 이미 {S26} 중국 입고와 비슷하고, 여기에 리드타임 주수 × 시즌 말 4주 평균 판매 {b.q(PL['CHN']['end_target'], '중국 리드타임 × 시즌 말 4주 평균(pcs)', 'calc.plan.acc.alloc.pool.CHN.end_target')}pcs를 더하기 때문입니다.")

b = Blk()
top_new = [b.out(
    f"{S26} Daily × Crew 칸이 모델 한 주당 기간 판매 한국 {CW(b, 'KOR', 'Daily', 'Crew', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·중국 {CW(b, 'CHN', 'Daily', 'Crew', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs로 두 지역 모두 호조인데 {S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개에는 이 칸 모델이 없기 때문에, {PLAN}는 RAW 모델을 모두 유지하고 "
    f"Daily × Crew 호조 상품을 업그레이드 모델로 다시 넣으며 Knee-high Socks를 시장 추가로 시험합니다. 물량은 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.")]
b = Blk()
top_new.append(b.out(
    f"{S26} 판매 수량의 {P3(b)}%가 3Pack인데 3Pack이 든 Daily × Low 칸은 재고 주수가 한국 {CW(b, 'KOR', 'Daily', 'Low', 'woc', '재고 주수(주)')}주·중국 {CW(b, 'CHN', 'Daily', 'Low', 'woc', '재고 주수(주)')}주로 길어 두 지역 모두 보통이었기 때문에, "
    f"{PLAN}에서 3Pack을 다시 넣을지는 물량을 늘리지 않는 조건으로 결정에 올립니다."))
b = Blk()
top_new.append(b.out(
    f"{S27} RAW 모델 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개가 {S26}에 없던 Oldmoney·Street 칸이기 때문에, 이 모델들은 양말 전체 합계 안에서 모델당 평균 물량 비중으로 나눈 몫(한국 {b.q(PL['KOR']['vol'], '한국 판매 이력 없는 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.KOR.vol')}pcs, 중국 {b.q(PL['CHN']['vol'], '중국 판매 이력 없는 모델 몫(pcs)', 'calc.plan.acc.alloc.pool.CHN.vol')}pcs)만 넣고 판매를 보고 리오더합니다."))
b = Blk()
top_new.append(b.out(
    f"Knee-high Socks가 경쟁사 {GEV(b, 'design', 'Knee-high Socks', '경쟁사', '경쟁사 Knee-high Socks 비중(%)')}%·RED {GEV(b, 'design', 'Knee-high Socks', 'RED', 'RED Knee-high Socks 비중(%)')}%인데 MLB {S27} RAW에서는 "
    f"{G28(b, 'design', 'Knee-high Socks', f'MLB {S27} RAW Knee-high Socks 비중(%)')}%이기 때문에, {PLAN}에 Knee-high Socks {b.n(kh['n'], 'Knee-high Socks 시장 추가 모델 수', 'gap.adds (Knee-high Socks n)')}개를 시험 상한 안에서 추가해 테스트해 봅니다."))

p5 = [d1, d2, d3, reg_b, A.trial_block(), A.init_compare(), X.p5_tail()]
b = Blk()
gaps = [
    f"양말 생산 리드타임은 아직 정하지 않았습니다. 목표 재고 주수는 기타 ACC 기본값({A.lead_txt(b)})으로 계산했고, 리드타임이 정해지면 다시 계산합니다.",
    f"{S26}는 시즌 진행 중({WK} 기준)이라 기간 판매는 전주까지 값입니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.",
    f"{S27} RAW 모델은 대부분 {S26}에 없던 칸이라 근거 없음으로 판정했고, {S27} 선발주가 아직 없어 {PLAN} 컬러 비중은 비교하지 못했습니다.",
    "티몰 丰潮 API에는 양말 분류가 없어 중국 시장은 RED 게시물로만 봤습니다. 시장 디자인 비중은 타이츠·레그워머(다른 품목)를 뺀 값입니다.",
    "MLB 양말 라벨에는 조직(골지·평편) 칸이 없어 시장 소재와는 비교하지 않았고, 디자인은 길이 칸으로 시장 라벨에 맞췄습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
]
b = Blk()
head_lines = [
    f"{S26} Daily × Crew가 한국·중국 모두 호조인데 {S27} RAW에 이 칸 모델이 없기 때문에, {PLAN}는 RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 유지하고 호조 상품을 다시 넣습니다.",
    f"· 구성 — Daily × Crew 업그레이드 모델을 다시 넣고, {S26}에 없던 칸의 RAW 모델 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개는 모델당 평균 물량으로 넣습니다.",
    f"· 물량 — 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — 세 출처 모두 10%를 넘은 Knee-high Socks를 시험으로 추가하고, Ankle Socks는 신호로 둡니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {
    "I1": Blk().out(f"3Pack을 {PLAN}에 다시 넣을지는 물량을 늘리지 않는 조건으로 PART 5 결정에 올렸습니다."),
    "I2": Blk().out(f"한국 Daily × High는 호조인데 {S27} RAW에 모델이 없어, 방향 3에서 같은 칸 계산식 물량을 함께 계산했습니다."),
    "I3": Blk().out(f"중국 3Pack 반응은 다시 넣을 때 중국 물량부터 시험 상한 안에서 확인합니다."),
    "I4": Blk().out(f"Knee 길이는 시장 추가 Knee-high Socks로 시험 상한 안에서 더합니다."),
    "I5": Blk().out(f"{S27} RAW 그래픽·정가가 입력되면 칸 판정과 물량을 다시 계산합니다."),
    "I6": Blk().out(f"Thin 두께의 Daily × Crew 호조 상품은 업그레이드 모델로 다시 넣는 안을 결정에 올렸습니다."),
}

out = dict(stem="SOX", title=f"SOX {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=A.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"Daily × Crew 호조 상품을 {PLAN}에 다시 넣을까?", options=["업그레이드 모델 1개를 다시 넣습니다", f"{S27} RAW 그대로 둡니다"],
                    recommend="업그레이드 모델 1개를 다시 넣습니다", why=d3["text"]),
               dict(question="3Pack을 다시 넣을까?", options=[f"물량을 늘리지 않고 {S26} 3Pack 1개를 이어서 넣습니다", "넣지 않습니다"],
                    recommend=f"물량을 늘리지 않고 {S26} 3Pack 1개를 이어서 넣습니다", why=top_new[1]["text"]),
               dict(question="Knee-high Socks를 시장 추가로 시험할까?", options=["시험 상한 안에서 1개 넣습니다", "넣지 않습니다"],
                    recommend="시험 상한 안에서 1개 넣습니다", why=d2["text"]),
               dict(question="양말 리드타임(목표 재고 주수)을 몇 주로 할까?", options=[f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", "실제 리드타임 주수로 다시 계산합니다"],
                    recommend=f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", why=gaps[0]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[["중국 의류 소비가 약한 가운데서도", "중국 의류 소비가 줄어든 가운데서도"],
                   ["27F 이니셜 진행분이 2026-12-07 기준 0pcs라 두 번째 비교 기준을 쓰지 못했습니다.", "27F 이니셜 진행분이 2026-12-07 기준 아직 없어 두 번째 비교 기준을 쓰지 못했습니다."],
                   ["쿠션·두께·길이는 사진 판독 라벨이 없어 시장 비교에서 뺐습니다.", "쿠션·두께는 사진 판독 라벨이 없어 시장 비교에서 뺐고, 길이는 시장 디자인(Crew Socks·Knee-high Socks 등)에 맞춰 비교했습니다."],
                   ["중국 시장은 기사로만 봤습니다.", "중국 시장은 RED 게시물과 기사로 봤습니다."],
                   ["2개(러플 레이어드 하이·러플 레이스 하이)만 남깁니다.", "27F RAW의 러플·레이스 하이 삭스로 이 수요를 시험 물량 안에서 확인합니다."],
                   ["중국 출고 조정 중이라 중국 이니셜 +90.3%는 12/27 누적 판매로 다시 확인합니다.", "중국 출고 조정 중이라 중국 물량은 26F 마감 기간 판매를 보고 본발주 때 다시 확인합니다."]])
run(A, out)
