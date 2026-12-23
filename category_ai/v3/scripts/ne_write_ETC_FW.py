"""12/22 새 판 용품 ETC(기타 ACC) FW 원고 — 26F 판매(진행 중) → 27F RAW → 27FW 방향.
틀: scripts/ne_write_acc_lt.py(리드타임 미정 품목) → ne_write_acc.py → ne_fw_lower.py. 이 파일은 analysis/new/ETC.json 만 쓴다.
ETC FW 사정(자료에서 다시 읽음):
- 26F 판매의 대부분이 Plush 인형 키링(미야옹 캣 키링 1개가 7할)인데, 27F RAW 12개는 모두 Street 엔젤 컬렉션(금속 참·볼캡 핀·슈레이스)이고 Plush는 0개다.
- 칸 = 라이프스타일만(소품 세부 칸 비어 있음). 27F RAW 12개는 26F에 없던 Street 칸이라 모두 근거 없음 → 12/22 묶음 규칙 v2(품목 모델당 평균 물량 × 모델 수, 한국만, 중국 판매 이력 없음).
- 26F 한국 Daily·Oldmoney 칸은 호조인데 27F RAW에 모델이 없다. 시장 Bag Charm은 경쟁사 신호(참고 모델 = 26F 키링, 시험 상한 계산됨).
- 리드타임 미정(기타 ACC 기본값으로 가정).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=ETC python scripts/ne_write_ETC_FW.py  →  analysis/new/ETC.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc_lt import AccLT, Blk, run, RG
from ne_fw_lower import md, grade_claims

A = AccLT("ETC", "기타 ACC", None, "소품 세부 칸이 비어 있어 라이프스타일만")
X = A.X
S26, S25, S27, PLAN, SW, S26A, WK = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A, X.WK
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
GA = X.GA
CYD = X.CY
nm = lambda s: (s.get("prdt_nm") or "").strip()
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
SUMM = X.PK["internal"]["summary"]
MISS = A.hojo_missing()
PROP = A.ACC.get("prop") or []
pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
ROWS = A.rows
PL = A.ACC["alloc"]["pool"]
trial_sum = {r: sum(x["vol"] for x in ROWS if x["region"] == r and x.get("trial_k")) for r in ("KOR", "CHN")}
CAT = CYD["3AETMC16N"]
EAR = CYD["3AETB0266"]
sale_all = sum(s.get("sale") or 0 for s in X.CYL)
sale_plush = sum(s.get("sale") or 0 for s in X.CYL if (s.get("labels") or {}).get("SLOT3_NM") == "Plush")
SIGS = {(s["axis"], s["value"]): s for s in A.signal_adds()}
bc = SIGS.get(("design", "Bag Charm"))
AD = X.ADDS[0] if X.ADDS else None


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")
# 12/22 용품 v2: 기간 판매 계산(accp) 값
CW = lambda b, reg, ls, cell, f, lb, kind="p": A.AP(b, f"regions.{reg}.cells[{ls}|{cell}].cy.{f}", f"{RG[reg]} · {ls} · {lb}", kind)
SA = lambda b, code, reg, f, lb, kind="p": A.AP(b, f"styles[{code}].regions.{reg}.{f}", f"{RG[reg]} · {code} · {lb}", kind)
IT = lambda b, reg, path, lb, kind="p": A.AP(b, f"regions.{reg}.item.{path}", f"{RG[reg]} · {lb}", kind)
SM = lambda b, r, k, lb: b.p(SUMM[r][k]["st"], lb, f"pack.internal.summary.{r}.{k}.st")
PSH = lambda b: b.p(round(sale_plush * 100 / sale_all, 1), f"{S26} 판매 중 Plush 비중(%)", "pack.internal.styles.cy_all (Plush 판매 합 ÷ 판매 합)")
CSH = lambda b: b.p(round((CAT.get("sale") or 0) * 100 / sale_all, 1), f"{S26} 판매 중 미야옹 캣 키링 비중(%)", "pack.internal.styles.cy_all (3AETMC16N 판매 ÷ 판매 합)")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 기타 ACC 한국 기간 판매(9/1부터 전주까지)는 {IT(b, 'KOR', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs이고, {S25} 같은 기간은 {IT(b, 'KOR', 'ly_same.sale', f'{S25} 같은 기간 판매(pcs)', 'q')}pcs였습니다. "
    f"판매 모델이 {S25} {IT(b, 'KOR', 'models_ly', f'{S25} 판매 모델 수', 'n')}개에서 {S26} {IT(b, 'KOR', 'models_cy', f'{S26} 판매 모델 수', 'n')}개로 바뀌고 상품도 달라(25F 볼캡 참 키링·캐리어, 26F 인형 키링), 증감은 전년 모델 수가 달라 참고로만 봅니다. "
    f"한국 모델 한 주당 기간 판매는 {IT(b, 'KOR', 'cy.wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs입니다(판매율 {IT(b, 'KOR', 'cy.st', '판매율(%)')}%, 보조). 중국에는 {S26} 입고가 없었습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개, {S27} RAW 모델은 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개이고, {S27} RAW 모델은 아직 선발주가 없습니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
b = Blk()
type_b = b.out(
    f"{S26} 판매 수량의 {PSH(b)}%가 Plush 인형 키링이었고, 그중 {nm(CAT)}({CAT['part_cd']}) 한 모델이 {S26} 판매의 {CSH(b)}%였습니다. "
    f"{nm(CAT)}는 한국 모델 주평균 기간 판매 {SA(b, '3AETMC16N', 'KOR', 'wk_avg', '모델 주평균 기간 판매(pcs)')}pcs·재고 주수 {SA(b, '3AETMC16N', 'KOR', 'woc', '재고 주수(주)')}주로 한국 호조입니다. "
    f"{S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개는 모두 Street 엔젤 컬렉션(금속 키링·볼캡 핀·비니 참·슈레이스)이고 Plush 인형 키링은 없습니다.",
    tag=f"소품 종류 · {S26} 판매")
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개입니다. "
    f"한국 Daily 칸은 모델 한 주당 기간 판매 {CW(b, 'KOR', 'Daily', 'TBA', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Daily', 'TBA', 'woc', '재고 주수(주)')}주, "
    f"한국 Oldmoney 칸(퍼 이어머프)은 {CW(b, 'KOR', 'Oldmoney', 'TBA', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·{CW(b, 'KOR', 'Oldmoney', 'TBA', 'woc', '재고 주수(주)')}주로 둘 다 호조입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 3개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:3]) +
    f"입니다. {nm(EAR)}({EAR['part_cd']})는 {S26} 새 품번으로 한국 기간 판매 {SA(b, '3AETB0266', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs, 재고 주수 {SA(b, '3AETB0266', 'KOR', 'woc', '재고 주수(주)')}주로 한국 모델 중 재고 주수가 가장 짧습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, type_b, cells_b, top_b) if x]
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"{S26} 호조 칸인데 {S27} RAW에 모델이 없는 칸은 한국 Daily와 한국 Oldmoney입니다. {S27} RAW 모델 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개는 {S26}에 판매가 없던 Street 칸이라 근거 없음으로 판정했습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
mu, ig, rd, br = MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
p2 = []
b = Blk()
p2.append(dict(src="무신사", title="무신사 액세서리 랭킹은 Keyring이 3할 넘었고, 후기는 마감·품질 이야기가 가장 많았습니다",
               saw=f"무신사 액세서리 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 Keyring {b.p(mu['design']['Keyring']['pct'], '무신사 Keyring 비중(%)', 'calc.market.musinsa.design.Keyring.pct')}%, "
                   f"Detachable Jewellery Charm {b.p(mu['design']['Detachable Jewellery Charm']['pct'], '무신사 Detachable Jewellery Charm 비중(%)', 'calc.market.musinsa.design.Detachable Jewellery Charm.pct')}%였습니다. "
                   f"후기 중 마감·품질을 말한 후기가 {b.p(rv['마감·품질']['mention_pct'], '마감·품질 언급 비중(%)', 'calc.market.musinsa.reviews')}%였습니다.",
               compare=f"MLB {S27} RAW도 키링·참이 대부분이라 무신사 주력과 같습니다. 무신사 랭킹 상위의 인형 키링 같은 Plush는 MLB {S27} RAW에 없습니다.",
               use=f"{PLAN} 키링은 마감(고리·체인 연결부) 품질을 상세 페이지에 보여 줍니다.",
               ev=list(b.ev), verdict={"Bag Charm": "같음", "Headband": "자료 없음", "Plush": "같음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 소품은 지갑·벨트를 빼면 가방 걸이(Bag Charm)가 7할이었고, Headband가 3할 가까이 됐습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 소품 중 지갑·카드지갑·가죽 케이스·벨트·넥타이를 뺀 디자인 비중은 Bag Charm(Keyring 포함) {GEV(b, 'design', 'Bag Charm', '경쟁사', '경쟁사 Bag Charm 비중(%)')}%, "
                   f"Headband {GEV(b, 'design', 'Headband', '경쟁사', '경쟁사 Headband 비중(%)')}%였습니다.",
               compare=f"MLB {S27} RAW는 Bag Charm이 {G28(b, 'design', 'Bag Charm', f'MLB {S27} RAW Bag Charm 비중(%)')}%, 볼캡·비니에 거는 Cap Charm이 {G28(b, 'design', 'Cap Charm', f'MLB {S27} RAW Cap Charm 비중(%)')}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Bag Charm은 경쟁사 한 출처에서 MLB보다 10%p 넘게 많아 신호로 두고, {S26} 키링 판매로 시험 상한을 계산했습니다.",
               ev=list(b.ev), verdict={"Bag Charm": "같음", "Headband": "같음", "Plush": "자료 없음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 소품은 Headband가 가장 많았고, 바레트·집게핀이 뒤를 이었습니다",
               saw=f"인스타 소품 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 벨트를 뺀 디자인 비중은 "
                   f"Headband {GEV(b, 'design', 'Headband', '인스타', '인스타 Headband 비중(%)')}%, Bag Charm {GEV(b, 'design', 'Bag Charm', '인스타', '인스타 Bag Charm 비중(%)')}%, "
                   f"Barrette {GEV(b, 'design', 'Barrette', '인스타', '인스타 Barrette 비중(%)')}%, Claw Clip {GEV(b, 'design', 'Claw Clip', '인스타', '인스타 Claw Clip 비중(%)')}%였습니다.",
               compare=f"MLB {S26} 헤어 소품(스크런치·볼끼·반다나)은 판매가 적었고, {S27} RAW에는 헤어 소품이 없습니다.",
               use="Headband는 세 출처 모두 10%를 넘었지만 라이프스타일 안 비교에서 추가 묶음에 들지 않아, 결정에서 함께 봅니다.",
               ev=list(b.ev), verdict={"Bag Charm": "다름", "Headband": "같음", "Plush": "자료 없음"}))
b = Blk()
p2.append(dict(src="RED", title="RED 소품 게시물은 가방 걸이(Bag Charm)가 6할이었고, 컬러는 black이 가장 많았습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 소품 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 벨트를 뺀 디자인 비중은 "
                   f"Bag Charm {GEV(b, 'design', 'Bag Charm', 'RED', 'RED Bag Charm 비중(%)')}%, Headband {GEV(b, 'design', 'Headband', 'RED', 'RED Headband 비중(%)')}%였고, "
                   f"컬러는 black {b.p(rd['color']['dist']['black'], 'RED black 비중(%)', 'calc.market.red.season.color.dist.black')}%였습니다.",
               compare=f"MLB {S26} 기타 ACC는 중국 입고가 없었고, {S27} RAW도 중국 발주가 없습니다.",
               use="중국 키링 반응은 MLB 판매 이력이 없어, 중국 물량은 두지 않고 결정에서 다시 봅니다.",
               ev=list(b.ev), verdict={"Bag Charm": "같음", "Headband": "같음", "Plush": "자료 없음"}))
claims = grade_claims([
    dict(key="Bag Charm", claim="시장 소품의 주력은 가방에 거는 키링(Bag Charm)이다", own=f"MLB {S26} 한국 Daily 키링 칸은 호조였음", action="인형 키링 업그레이드 모델을 다시 넣는 안을 결정에 올림"),
    dict(key="Headband", claim="시장 소품에는 Headband가 1~3할 있다", own="MLB에 판매 중인 헤어밴드가 없음", action="결정에서 시험 여부를 봄"),
    dict(key="Plush", claim="무신사 랭킹 상위는 인형 키링이다", own=f"MLB {S26} 판매의 대부분이 Plush 인형 키링", action="Plush 인형 키링을 다시 넣는 안을 결정에 올림"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} RAW 모델 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. {S26}에 판매가 없던 Street 칸이라 모두 근거 없음이고, 제외 후보와 확대 후보는 없습니다."),
    qty=A.qty_block())
rec_groups = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {b.n(CNT['judged'], f'판정한 {S27} RAW 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 판매 이력이 없는 칸의 모델이라 기타 ACC 모델당 평균 물량으로 넣습니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"SLOT1_NM": "소품 분류", "SLOT2_NM": "거는 곳", "SLOT3_NM": "소품 종류", "PRICE_BAND": "가격대", "GRAPHIC": "그래픽"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 컬러 계열(판매율 기준)이 없고 {S27} RAW에 선발주도 없어, {PLAN}에 새로 더할 컬러는 정하지 않습니다. "
    f"인형 키링을 다시 넣는다면 {nm(CAT)}의 {S26} 컬러를 이어서 쓰고, 새 컬러는 본발주 때 {S26} 마감 기간 판매를 보고 정합니다.")
b = Blk()
segs, aev = X.adds_text()
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): 라이프스타일 안 비교에서 시장 추가 모델과 시험 상한은 " + ", ".join(segs) + "입니다. "
      f"Headband는 지갑·벨트를 뺀 시장 소품 디자인에서 경쟁사 {GEV(b, 'design', 'Headband', '경쟁사', '경쟁사 Headband 비중(%)')}%, 인스타 {GEV(b, 'design', 'Headband', '인스타', '인스타 Headband 비중(%)')}%, "
      f"RED {GEV(b, 'design', 'Headband', 'RED', 'RED Headband 비중(%)')}%인데 MLB {S27} RAW에는 없습니다. 참고할 MLB 판매 모델이 없어 시험 상한은 계산하지 않았습니다.")
d2 = dict(text=t2.strip(), ev=list(b.ev) + aev)
b = Blk()
seg3 = [f"{RG[r]} {ls} {b.q(PROP[pi[(r, ls, c)]]['vol'], f'{RG[r]} · {ls} · 모델 1개 다시 넣을 때 칸 물량(pcs)', 'calc.plan.acc.prop.' + str(pi[(r, ls, c)]) + '.vol')}pcs"
        for (ls, c), regs in MISS.items() for r in regs if (r, ls, c) in pi]
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} 판매 수량의 {PSH(b)}%가 Plush 인형 키링이었고 {nm(CAT)}는 한국 모델 주평균 기간 판매 {SA(b, '3AETMC16N', 'KOR', 'wk_avg', '모델 주평균 기간 판매(pcs)')}pcs로 한국 호조였는데, {S27} RAW에는 Plush가 없습니다. "
    f"{nm(CAT)}를 새 캐릭터로 업그레이드해 다시 넣고, 퍼 이어머프도 다시 넣으면 같은 칸 계산식으로 칸 물량은 " + ", ".join(seg3) + "입니다."
    + (f" 경쟁사 Bag Charm 신호로 계산한 시험 상한은 한국 {b.q(bc['trial']['KOR']['total'], 'Bag Charm 시험 상한 · 한국(pcs)', 'gap.acc_signal.Bag Charm.trial.KOR.total')}pcs입니다." if bc and (bc.get("trial") or {}).get("KOR") else ""))
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% " + ("많고, " if A.ACC['alloc']['vs_stor_pct']['KOR'] >= 0 else "적고, ") +
    f"동남아 등 {A.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs입니다. {S27} RAW 모델은 모두 판매 이력이 없는 Street 칸이라 한국 물량 전체({b.q(PL['KOR']['F'], '한국 기타 ACC 합계(pcs)', 'calc.plan.acc.alloc.pool.KOR.F')}pcs = 기타 ACC 전체 계산값 + 호조 칸 품절 손실)를 이 {b.n(PL['KOR']['k'], '묶음 모델 수', 'calc.plan.acc.alloc.pool.KOR.k')}개에 기준 발주 수량 비중으로 나눴고, "
    f"중국은 {S26} 판매가 없어 물량을 두지 않았습니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 판매 수량의 {PSH(b)}%가 Plush 인형 키링인데 {S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개는 모두 Street 엔젤 컬렉션이기 때문에, {PLAN}는 RAW 모델을 모델당 평균 물량으로 넣고 "
    f"인형 키링을 업그레이드해 다시 넣는 안을 올립니다. 물량은 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.")]
b = Blk()
top_new.append(b.out(
    f"{S26} 한국 Daily 칸이 모델 한 주당 기간 판매 {CW(b, 'KOR', 'Daily', 'TBA', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Daily', 'TBA', 'woc', '재고 주수(주)')}주로 호조인데 {S27} RAW에 Daily 모델이 없기 때문에, "
    f"인형 키링을 다시 넣으면 한국 Daily 칸 물량은 {b.q(PROP[pi[('KOR', 'Daily', 'TBA')]]['vol'], '한국 · Daily · 모델 1개 다시 넣을 때 칸 물량(pcs)', 'calc.plan.acc.prop.' + str(pi[('KOR', 'Daily', 'TBA')]) + '.vol')}pcs입니다."))
b = Blk()
top_new.append(b.out(
    f"{S27} RAW 모델 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개가 {S26}에 판매가 없던 Street 칸이기 때문에, 이 모델들은 한국 기타 ACC 전체 계산값 {b.q(PL['KOR']['F'], '한국 기타 ACC 합계(pcs)', 'calc.plan.acc.alloc.pool.KOR.F')}pcs를 나눠 넣고 판매를 보고 리오더합니다."))
b = Blk()
top_new.append(b.out(
    f"Headband가 경쟁사 {GEV(b, 'design', 'Headband', '경쟁사', '경쟁사 Headband 비중(%)')}%·인스타 {GEV(b, 'design', 'Headband', '인스타', '인스타 Headband 비중(%)')}%인데 MLB {S27} RAW에는 없기 때문에, "
    f"Headband 시험 여부를 결정에 올립니다."))

p5 = [d1, d2, d3, reg_b, A.trial_block(), A.init_compare(), X.p5_tail()]
b = Blk()
gaps = [
    f"기타 ACC 생산 리드타임은 아직 정하지 않았습니다. 목표 재고 주수는 기타 ACC 기본값({A.lead_txt(b)})으로 계산했고, 리드타임이 정해지면 다시 계산합니다.",
    f"{S26}는 시즌 진행 중({WK} 기준)이라 기간 판매는 전주까지 값입니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.",
    "기타 ACC는 소품 세부 칸이 비어 있어 칸을 라이프스타일로만 나눴습니다.",
    "시장 디자인 비중은 지갑·카드지갑·가죽 케이스·벨트·넥타이(다른 품목)를 뺀 값이고, 시장 Keyring은 MLB 키링과 같은 Bag Charm으로 합쳤습니다. 시장 소재 라벨은 가죽 소품 기준이라 소재는 비교하지 않았습니다.",
    f"{S26} 기타 ACC는 중국 입고가 없어 중국 물량 근거가 없습니다. 티몰 기타 ACC 순위에는 두건·모자 같은 다른 품목이 섞여 시장 비교에서 뺐습니다.",
]
b = Blk()
head_lines = [
    f"{S26} 판매의 대부분이 Plush 인형 키링인데 {S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개에는 인형 키링이 없기 때문에, {PLAN}는 RAW 모델을 모델당 평균 물량으로 넣고 인형 키링을 다시 넣습니다.",
    f"· 구성 — 인형 키링 업그레이드 모델과 퍼 이어머프를 다시 넣는 안을 결정에 올리고, Street 엔젤 컬렉션 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개는 모델당 평균 물량으로 넣습니다.",
    f"· 물량 — 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — 세 출처 모두 10%를 넘은 Headband는 결정에서 보고, Bag Charm은 경쟁사 신호로 둡니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {
    "I1": Blk().out(f"인형 키링을 업그레이드해 {PLAN}에 다시 넣는 안을 PART 5 결정에 올렸습니다."),
    "I2": Blk().out(f"엔젤 컬렉션은 기타 ACC 모델당 평균 물량으로 넣고, 판매를 보고 리오더합니다."),
    "I3": Blk().out(f"한국 기간 판매 증감은 {S25}와 상품·모델 수가 달라 참고로만 보고, {PLAN} 판단은 칸 등급으로 했습니다."),
    "I4": Blk().out(f"동남아 물량은 {S26} 판매로 칸 계산식에 넣었습니다."),
    "I5": Blk().out(f"인형 키링은 새 캐릭터로 바꿔 넣고, 물량은 칸 계산식 안에서 시험 후 리오더합니다."),
    "I6": Blk().out(f"다시 넣는 인형 키링은 {S26}에 가장 많이 팔린 가격대를 이어서 씁니다."),
    "I7": Blk().out(f"퍼 이어머프는 {S26} 마감 판매를 보고 본발주 때 다시 넣을지 정합니다."),
}

_T = SUMM["TTL"]
_CR = CYD["3AETMR16N"]
_dcr = f"{CAT['st'] - _CR['st']:.1f}"   # 미야옹 캣 - 캔디 래빗 전체 판매율 차이
_dst = f"{abs(100 * _T['cy']['sale'] / _T['cy']['stor'] - 100 * _T['ly_same_week']['sale'] / _T['ly_same_week']['stor']):.1f}"   # 전체 판매율 차이(입고·판매로 계산)
out = dict(stem="ETC", title=f"ETC {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=A.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"Plush 인형 키링을 {PLAN}에 다시 넣을까?", options=["업그레이드 모델 1개를 다시 넣습니다", f"{S27} RAW 그대로 둡니다"],
                    recommend="업그레이드 모델 1개를 다시 넣습니다", why=d3["text"]),
               dict(question="Headband를 시험할까?", options=["참고 모델을 정해 시험 상한 안에서 1개 넣습니다", "넣지 않습니다"],
                    recommend="참고 모델을 정해 시험 상한 안에서 1개 넣습니다", why=d2["text"]),
               dict(question="기타 ACC 리드타임(목표 재고 주수)을 몇 주로 할까?", options=[f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", "실제 리드타임 주수로 다시 계산합니다"],
                    recommend=f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", why=gaps[0]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[["공통으로 강한 라벨값", "공통으로 판매율이 높은 라벨값"],
                   # 옛 원고(12/13 layout)의 같은 주 판매율·차이 → 현재 자료(전체 입고·판매로 계산)
                   [f"25F 같은 주 31.9%보다 2.1%p", f"25F 같은 주 {SUMM['TTL']['ly_same_week']['st']}%보다 {_dst}%p"],
                   [f"25F 같은 주 33.9%보다 2.1%p", f"25F 같은 주 {SUMM['TTL']['ly_same_week']['st']}%보다 {_dst}%p"],
                   [f"25F 같은 주보다 2.1%p", f"25F 같은 주보다 {_dst}%p"],
                   ["무신사 캐릭터 상품 수 8배", "무신사 캐릭터 상품 수 전년 대비 8배"],   # 출처 research/ETC_web.md: 전년 대비 8배
                   [f"(전체 1,119pcs, 31.9%)보다 전체 판매율은 2.1%p", f"(전체 {_T['ly_same_week']['sale']:,.0f}pcs, {_T['ly_same_week']['st']}%)보다 전체 판매율은 {_dst}%p"],
                   [f"(3AETMR16N, 전체 23.1%)보다 12.1%p", f"(3AETMR16N, 전체 {_CR['st']}%)보다 {_dcr}%p"],
                   [f"(3AETMR16N, 전체 판매율 21.9%)보다 전체 판매율이 12.1%p", f"(3AETMR16N, 전체 판매율 {_CR['st']}%)보다 전체 판매율이 {_dcr}%p"]])
run(A, out)
