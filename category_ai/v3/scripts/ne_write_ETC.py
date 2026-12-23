"""12/22 새 판 용품 ETC_28S(기타 ACC: 키링·참·볼캡 꾸미기·반다나 등) 원고 — 26S 판매 → 27S 발주 → 28S 방향.
틀: scripts/ne_write_acc_lt.py(리드타임 미정 품목) → ne_write_acc.py → ne_fw_lower.py. 이 파일은 analysis/new/ETC_28S.json 만 쓴다.
ETC 사정(자료에서 다시 읽음):
- 소품 세부 칸(FIT_INFO1)이 모두 비어 있어 칸 = 라이프스타일만이다. 소품 종류(SLOT3_NM: Plush·Charm·Crown Pin·Chain 등)는 스타일 판매로 직접 묶어 쓴다.
- 27S 발주 8개는 Plush 6개·Keyring 2개뿐이고, 한국 발주는 1개(뉴이어 양 메탈 키링), 중국 발주는 0개다. 26S 한국에서 판매율이 높았던 Crown Pin·Charm·Bandana는 27S에 없다.
- 시장 디자인은 지갑·카드지갑·벨트·넥타이를 뺀 비중(ne_market_gap ETC 분기). Headband가 세 출처 모두 10%를 넘는다.
- 리드타임 미정(기타 ACC 기본값으로 가정).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=ETC_28S python scripts/ne_write_ETC.py  →  analysis/new/ETC_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc_lt import AccLT, Blk, run, RG
from ne_fw_lower import md, grade_claims

A = AccLT("ETC_28S", "기타 ACC", None, "소품 세부 칸이 비어 있어 라이프스타일만")
X = A.X
S26, S25, S27, PLAN, SW, S26A = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
GA = X.GA
CYD = X.CY
nm = lambda s: (s.get("prdt_nm") or "").strip()
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
SUMM = X.PK["internal"]["summary"]
MISS = A.hojo_missing()
PROP = A.ACC.get("prop") or []
pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
M27 = X.M
typ = lambda s: (s.get("labels") or {}).get("SLOT3_NM")


def TY(b, types, label):
    """소품 종류 묶음의 한국 판매율(판매 합 ÷ 입고 합) — cy_all 스타일 합."""
    ss = [s for s in X.CYL if typ(s) in types]
    sa = sum(s["reg"]["KOR"]["sale"] for s in ss)
    st = sum(s["reg"]["KOR"]["stor"] for s in ss)
    return b.p(round(sa * 100 / st, 1), f"한국 · {label} 판매율(%)", f"pack.internal.styles.cy_all (SLOT3_NM {'·'.join(types)} 한국 판매 합 ÷ 입고 합)")


def TN(b, types, label):
    return b.n(sum(1 for s in X.CYL if typ(s) in types), f"{S26} {label} 모델 수", "pack.internal.styles.cy_all (센 수)")


# 12/22 용품 v2: 기간 판매 계산(accp) 값 — 소품 종류 묶음은 스타일 값을 더한다
ACS = {x["part_cd"]: x for x in A.accp_get("styles")}
_tk = lambda types: [ACS[s["part_cd"]]["regions"]["KOR"] for s in X.CYL if typ(s) in types and s["part_cd"] in ACS and ACS[s["part_cd"]]["regions"].get("KOR")]
TS = lambda b, types, label: b.q(sum(x["sale"] for x in _tk(types)), f"한국 · {label} 기간 판매 합(pcs)", f"accp.styles (SLOT3_NM {'·'.join(types)} 한국 기간 판매 합)")
TH = lambda b, types, label: b.n(sum(1 for x in _tk(types) if x["class"] == "호조"), f"한국 · {label} 호조 모델 수", f"accp.styles (SLOT3_NM {'·'.join(types)} 한국 호조 센 수)")
CW = lambda b, reg, ls, cell, f, lb, kind="p": A.AP(b, f"regions.{reg}.cells[{ls}|{cell}].cy.{f}", f"{RG[reg]} · {ls} · {lb}", kind)
SA = lambda b, code, reg, f, lb, kind="p": A.AP(b, f"styles[{code}].regions.{reg}.{f}", f"{RG[reg]} · {code} · {lb}", kind)
IT = lambda b, reg, path, lb, kind="p": A.AP(b, f"regions.{reg}.item.{path}", f"{RG[reg]} · {lb}", kind)


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")
SM = lambda b, r, k, lb: b.p(SUMM[r][k]["st"], lb, f"pack.internal.summary.{r}.{k}.st")
kor_m = [m for m in M27 if (m.get("ord_kor") or 0) > 0]
chn_m = [m for m in M27 if (m.get("ord_chn") or 0) > 0]
n_plush = sum(1 for m in M27 if (m.get("labels") or {}).get("SLOT3_NM") == "Plush")
n_key = sum(1 for m in M27 if (m.get("labels") or {}).get("SLOT3_NM") == "Keyring")
PIN = sorted([s for s in X.CYL if typ(s) == "Crown Pin"], key=lambda s: -(s.get("kor_st") or 0))
BAN = CYD["3AETPB15N"]
HB = next((a for a in X.ADDS if (a.get("spec") or {}).get("design") == "Headband"), None)

# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 기타 ACC 한국 기간 판매(3/1~8/30)는 {IT(b, 'KOR', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 {S25} 같은 기간 {IT(b, 'KOR', 'ly_same.sale', f'{S25} 같은 기간 판매(pcs)', 'q')}pcs보다 많지만, "
    f"판매 모델이 {S25} {IT(b, 'KOR', 'models_ly', f'{S25} 판매 모델 수', 'n')}개에서 {S26} {IT(b, 'KOR', 'models_cy', f'{S26} 판매 모델 수', 'n')}개로 늘어 증감은 전년 모델 수가 달라 참고로만 봅니다. "
    f"한국 모델 한 주당 기간 판매는 {IT(b, 'KOR', 'cy.wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs입니다(판매율 {IT(b, 'KOR', 'cy.st', '판매율(%)')}%, 보조). "
    f"중국 기간 판매는 {IT(b, 'CHN', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs이고, 중국 입고 모델은 {b.n(sum(1 for s in X.CYL if s['reg']['CHN']['stor'] > 0), f'{S26} 중국 입고 모델 수', 'pack.internal.styles.cy_all (센 수)')}개뿐이었습니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
b = Blk()
type_b = b.out(
    f"{S26} 소품 종류별로 보면 Crown Pin(볼캡 핀)은 {TN(b, ['Crown Pin'], 'Crown Pin')}개 중 {TH(b, ['Crown Pin'], 'Crown Pin')}개, Charm(참 키링)은 {TN(b, ['Charm'], 'Charm')}개 중 {TH(b, ['Charm'], 'Charm')}개, "
    f"Bandana는 {TN(b, ['Bandana'], 'Bandana')}개 중 {TH(b, ['Bandana'], 'Bandana')}개가 한국 호조입니다. "
    f"세 종류의 한국 기간 판매는 Charm {TS(b, ['Charm'], 'Charm')}pcs, Bandana {TS(b, ['Bandana'], 'Bandana')}pcs, Crown Pin {TS(b, ['Crown Pin'], 'Crown Pin')}pcs입니다. "
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개는 Plush {b.n(n_plush, f'{S27} Plush 모델 수', 'calc.models27 (센 수)')}개와 Keyring {b.n(n_key, f'{S27} Keyring 모델 수', 'calc.models27 (센 수)')}개라, Crown Pin·Charm·Bandana는 {S27}에 없습니다.",
    tag=f"소품 종류 · {S26} 한국 기간 판매")
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개입니다. "
    f"한국 Daily 칸은 모델 한 주당 기간 판매 {CW(b, 'KOR', 'Daily', 'TBA', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Daily', 'TBA', 'woc', '재고 주수(주)')}주로 호조이고, "
    f"한국 Sportive 칸은 {CW(b, 'KOR', 'Sportive', 'TBA', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·{CW(b, 'KOR', 'Sportive', 'TBA', 'woc', '재고 주수(주)')}주로 부진입니다. "
    f"중국 Daily 칸은 모델 한 주당 {CW(b, 'CHN', 'Daily', 'TBA', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs로 중국 안에서는 호조였지만, 중국 입고 모델이 적어 비교 폭이 좁습니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 상위 4개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {typ(s)}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in TOP[:4]) +
    f"입니다. 한국 재고 주수가 가장 짧은 모델은 {nm(CYD['3AETC136N'])}(3AETC136N, {SA(b, '3AETC136N', 'KOR', 'woc', '재고 주수(주)')}주)였고, "
    f"{nm(BAN)}({BAN['part_cd']})는 한국 기간 판매 {SA(b, '3AETPB15N', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·재고 주수 {SA(b, '3AETPB15N', 'KOR', 'woc', '재고 주수(주)')}주로 한국 호조인데, 중국은 {SA(b, '3AETPB15N', 'CHN', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 부진이었습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, type_b, cells_b, top_b) if x]
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 중 한국 발주 모델은 {b.n(len(kor_m), f'{S27} 한국 발주 모델 수', 'calc.models27 (ord_kor > 0 센 수)')}개"
    + (f"({kor_m[0]['name']} {b.q(kor_m[0]['ord_kor'], kor_m[0]['name'] + ' · 한국 발주(pcs)', 'calc.models27.' + kor_m[0]['code'] + '.ord_kor')}pcs)" if len(kor_m) == 1 else "")
    + f"이고, 중국 발주 모델은 {b.n(len(chn_m), f'{S27} 중국 발주 모델 수', 'calc.models27 (ord_chn > 0 센 수)')}개입니다. "
    f"나머지 모델은 시티 리미티드 에디션처럼 다른 시장 모델이거나 아직 발주가 없는 모델입니다. 다른 시장에 발주된 모델도 {S27} 구성으로 보고 판정했습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
mu, ig, rd, br = MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
p2 = []
b = Blk()
p2.append(dict(src="무신사", title="무신사 액세서리 랭킹은 Keyring이 4할이었고, 후기는 마감·품질 이야기가 가장 많았습니다",
               saw=f"무신사 액세서리 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 Keyring {b.p(mu['design']['Keyring']['pct'], '무신사 Keyring 비중(%)', 'calc.market.musinsa.design.Keyring.pct')}%, "
                   f"Detachable Jewellery Charm {b.p(mu['design']['Detachable Jewellery Charm']['pct'], '무신사 Detachable Jewellery Charm 비중(%)', 'calc.market.musinsa.design.Detachable Jewellery Charm.pct')}%였습니다. "
                   f"후기 중 마감·품질을 말한 후기가 {b.p(rv['마감·품질']['mention_pct'], '마감·품질 언급 비중(%)', 'calc.market.musinsa.reviews')}%였습니다.",
               compare=f"MLB {S27} 발주도 모두 가방에 거는 키링(Plush·Keyring)이라 무신사 주력과 같습니다.",
               use=f"{PLAN} 키링은 마감(고리·체인 연결부) 품질을 상세 페이지에 보여 줍니다.",
               ev=list(b.ev), verdict={"Headband": "자료 없음", "Bag Charm": "같음", "Hair Clip": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 소품은 지갑·벨트를 빼면 가방 걸이(Bag Charm)가 7할이었고, Headband가 3할 가까이 됐습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 소품 중 지갑·카드지갑·가죽 케이스·벨트·넥타이를 뺀 디자인 비중은 Bag Charm(Keyring 포함) {GEV(b, 'design', 'Bag Charm', '경쟁사', '경쟁사 Bag Charm 비중(%)')}%, "
                   f"Headband {GEV(b, 'design', 'Headband', '경쟁사', '경쟁사 Headband 비중(%)')}%였습니다.",
               compare=f"MLB {S27} 발주는 Bag Charm이 {G28(b, 'design', 'Bag Charm', f'MLB {S27} Bag Charm 비중(%)')}%이고 Headband는 {G28(b, 'design', 'Headband', f'MLB {S27} Headband 비중(%)')}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Headband는 세 출처 모두 10%를 넘어 {PLAN} 시장 추가 후보로 둡니다.",
               ev=list(b.ev), verdict={"Headband": "같음", "Bag Charm": "같음", "Hair Clip": "자료 없음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 소품은 집게핀(Claw Clip)과 Headband가 많았고, 가방 걸이는 적었습니다",
               saw=f"인스타 소품 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 벨트를 뺀 디자인 비중은 "
                   f"Claw Clip {GEV(b, 'design', 'Claw Clip', '인스타', '인스타 Claw Clip 비중(%)')}%, Headband {GEV(b, 'design', 'Headband', '인스타', '인스타 Headband 비중(%)')}%, Barrette {GEV(b, 'design', 'Barrette', '인스타', '인스타 Barrette 비중(%)')}%, "
                   f"Bag Charm {GEV(b, 'design', 'Bag Charm', '인스타', '인스타 Bag Charm 비중(%)')}%였습니다.",
               compare=f"MLB {S26} 헤어 소품은 스포티브 헤어밴드(3AETA016N) 1개였고, 한국 기간 판매 {SA(b, '3AETA016N', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·재고 주수 {SA(b, '3AETA016N', 'KOR', 'woc', '재고 주수(주)')}주로 부진이었습니다.",
               use="집게핀·바레트는 인스타 한 출처 신호라 결정에 올리고, Headband는 시험 상한 안에서 더합니다.",
               ev=list(b.ev), verdict={"Headband": "같음", "Bag Charm": "다름", "Hair Clip": "같음"}))
b = Blk()
p2.append(dict(src="RED", title="RED 소품 게시물은 가방 걸이(Bag Charm)가 절반이었고, 머리끈·Headband가 뒤를 이었습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 소품 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 벨트를 뺀 디자인 비중은 "
                   f"Bag Charm {GEV(b, 'design', 'Bag Charm', 'RED', 'RED Bag Charm 비중(%)')}%, Hair Tie {GEV(b, 'design', 'Hair Tie', 'RED', 'RED Hair Tie 비중(%)')}%, Headband {GEV(b, 'design', 'Headband', 'RED', 'RED Headband 비중(%)')}%였습니다.",
               compare=f"MLB {S27} 발주에는 중국 발주 모델이 {b.n(len(chn_m), f'{S27} 중국 발주 모델 수', 'calc.models27 (ord_chn > 0 센 수)')}개라, 중국 키링 반응은 {S27}에서 확인할 수 없습니다.",
               use=f"중국은 {S26} 호조였던 Daily 칸에 키링을 다시 넣는 안을 결정에 올립니다.",
               ev=list(b.ev), verdict={"Headband": "같음", "Bag Charm": "같음", "Hair Clip": "같음"}))
claims = grade_claims([
    dict(key="Headband", claim="시장 소품에는 Headband가 1~3할 있는데 MLB 27S 발주에는 없다", own=f"MLB {S26} 스포티브 헤어밴드는 한국 부진이었음", action="시장 추가 1개를 시험 상한 안에서 넣음"),
    dict(key="Bag Charm", claim="시장 소품의 주력은 가방에 거는 키링(Bag Charm)이다", own=f"MLB {S26} 한국 Daily 키링 칸은 호조", action=f"{S27} 키링을 모두 유지함"),
    dict(key="Hair Clip", claim="인스타에는 집게핀·바레트가 1할 넘게 있다", own="MLB에 같은 상품 판매 이력이 없음", action="신호로만 두고 결정에 올림"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 모두 한국 Daily 호조 칸 모델이라 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개이고, 제외 후보는 없습니다."),
    qty=A.qty_block())
rec_groups = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} 발주 모델 {b.n(CNT['judged'], f'판정한 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 모두 확대 후보입니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"SLOT3_NM": "소품 종류", "SLOT2_NM": "거는 곳", "SHEER": "소품 세부", "PRICE_BAND": "가격대", "GRAPHIC": "그래픽"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 컬러 계열(판매율 기준)이 한국·중국 모두 없어, {PLAN}에 새로 더할 컬러는 정하지 않습니다. "
    f"{S27} 키링 컬러는 그대로 두고, 다시 넣는 볼캡 핀·참 키링은 {S26} 컬러를 이어서 씁니다.")
b = Blk()
segs, aev = X.adds_text()
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): Headband는 지갑·벨트를 뺀 시장 소품 디자인에서 경쟁사 {GEV(b, 'design', 'Headband', '경쟁사', '경쟁사 Headband 비중(%)')}%, "
      f"인스타 {GEV(b, 'design', 'Headband', '인스타', '인스타 Headband 비중(%)')}%, RED {GEV(b, 'design', 'Headband', 'RED', 'RED Headband 비중(%)')}%인데 MLB {S27} 발주에는 없습니다. "
      f"시장 추가 모델과 시험 상한은 " + ", ".join(segs) + "입니다. 집게핀(Claw Clip)·머리끈(Hair Tie)·바레트(Barrette)는 한 출처에서만 10%를 넘어 신호로 두고, 참고할 MLB 판매 모델이 없어 시험 상한은 계산하지 않았습니다.")
d2 = dict(text=t2.strip(), ev=list(b.ev) + aev)
b = Blk()
seg3 = [f"중국 Daily {b.q(PROP[pi[('CHN', 'Daily', 'TBA')]]['vol'], '중국 · Daily · 모델 1개 다시 넣을 때 칸 물량(pcs)', 'calc.plan.acc.prop.' + str(pi[('CHN', 'Daily', 'TBA')]) + '.vol')}pcs"] if ("CHN", "Daily", "TBA") in pi else []
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} 한국에서 Crown Pin(볼캡 핀)은 {TN(b, ['Crown Pin'], 'Crown Pin')}개 모두, Charm(참 키링)은 {TN(b, ['Charm'], 'Charm')}개 중 {TH(b, ['Charm'], 'Charm')}개, Bandana는 {TN(b, ['Bandana'], 'Bandana')}개 중 {TH(b, ['Bandana'], 'Bandana')}개가 호조였는데, "
    f"{S27} 발주에는 이 세 종류가 없습니다. 한국 Daily 칸 물량은 칸 계산식으로 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs인데 {S27} 한국 발주 모델은 {b.n(len(kor_m), f'{S27} 한국 발주 모델 수', 'calc.models27 (ord_kor > 0 센 수)')}개뿐이라, "
    f"이 물량을 실을 모델로 볼캡 핀·참 키링·반다나를 업그레이드해 다시 넣는 안을 결정에 올립니다. 다시 넣어도 한국 칸 물량은 늘리지 않고 나눠 싣습니다."
    + (f" 중국은 {S26} Daily 칸이 중국 안에서 호조였는데 {S27} 중국 발주가 없어, 모델 1개를 다시 넣으면 칸 계산식 물량은 " + ", ".join(seg3) + "입니다." if seg3 else ""))
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% 적고, "
    f"동남아 등 {A.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs입니다. 중국은 {S27} 중국 발주가 없어 물량을 두지 않았습니다({S26} 중국 입고 {A.AT(b, 'stor_cy', 'CHN', f'{S26} 중국 입고(pcs)')}pcs). "
    f"한국 물량이 줄어든 것은 {S26} 한국 Sportive 칸이 부진이고 {S27}에 Sportive 모델이 없기 때문입니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 한국 Crown Pin(볼캡 핀) {TN(b, ['Crown Pin'], 'Crown Pin')}개가 모두 호조이고 스타 볼캡 핀(3AETC136N) 재고 주수가 {SA(b, '3AETC136N', 'KOR', 'woc', '재고 주수(주)')}주로 한국 모델 중 가장 짧았는데 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개는 키링(Plush·Keyring)뿐이기 때문에, "
    f"{PLAN}는 {S27} 키링을 모두 유지하고 볼캡 핀·참 키링·반다나를 업그레이드해 다시 넣는 안을 올립니다. 물량은 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.")]
b = Blk()
top_new.append(b.out(
    f"{S27} 한국 발주 모델이 {b.n(len(kor_m), f'{S27} 한국 발주 모델 수', 'calc.models27 (ord_kor > 0 센 수)')}개뿐이라 한국 Daily 칸 물량 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs를 실을 모델이 모자라기 때문에, "
    f"다시 넣는 모델은 칸 물량을 늘리지 않고 나눠 싣습니다."))
b = Blk()
top_new.append(b.out(
    f"Headband가 경쟁사 {GEV(b, 'design', 'Headband', '경쟁사', '경쟁사 Headband 비중(%)')}%·RED {GEV(b, 'design', 'Headband', 'RED', 'RED Headband 비중(%)')}%인데 MLB {S27} 발주에는 없기 때문에, "
    f"{PLAN}에 Headband {b.n(HB['n'], 'Headband 시장 추가 모델 수', 'gap.adds (Headband n)')}개를 시험 상한 안에서 추가해 테스트해 봅니다."))
b = Blk()
top_new.append(b.out(
    f"{S27} 중국 발주 모델이 {b.n(len(chn_m), f'{S27} 중국 발주 모델 수', 'calc.models27 (ord_chn > 0 센 수)')}개이기 때문에, 중국 {PLAN} 물량은 두지 않고 중국 Daily 칸에 키링을 다시 넣을지는 결정에 올립니다."))

p5 = [d1, d2, d3, reg_b, A.trial_block(), A.init_compare(), X.p5_tail()]
b = Blk()
gaps = [
    f"기타 ACC 생산 리드타임은 아직 정하지 않았습니다. 목표 재고 주수는 기타 ACC 기본값({A.lead_txt(b)})으로 계산했고, 리드타임이 정해지면 다시 계산합니다.",
    "기타 ACC는 소품 세부 칸이 비어 있어 칸을 라이프스타일로만 나눴습니다. 소품 종류(Crown Pin·Charm 등)별 기간 판매와 호조 모델 수는 스타일 값을 직접 더해 계산했습니다.",
    f"{S27} 발주 모델 중 한국·중국 발주가 없는 모델(시티 리미티드 에디션 등)은 다른 시장 발주를 보고 구성으로 판정했습니다.",
    "시장 디자인 비중은 지갑·카드지갑·가죽 케이스·벨트·넥타이(다른 품목)를 뺀 값이고, 시장 Keyring은 MLB 키링과 같은 Bag Charm으로 합쳤습니다. 시장 소재 라벨은 가죽 소품 기준이라 소재는 비교하지 않았습니다.",
    "MLB 기타 ACC 컬러는 소재색·멀티 컬러가 많아 시장 컬러와는 비교하지 않았고, 티몰 기타 ACC 순위는 판매 상품 수가 적어 시장 비교에서 뺐습니다.",
]
b = Blk()
head_lines = [
    f"{S26} 한국에서 볼캡 핀·참 키링·반다나가 빨리 팔렸는데 {S27} 발주는 키링 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개뿐이기 때문에, {PLAN}는 키링을 유지하고 세 종류를 업그레이드해 다시 넣습니다.",
    f"· 구성 — {S27} 발주 모델을 모두 유지하고, 볼캡 핀·참 키링·반다나를 다시 넣는 안과 중국 키링을 다시 넣는 안을 결정에 올립니다.",
    f"· 물량 — 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — 세 출처 모두 10%를 넘은 Headband를 시험으로 추가하고, 집게핀·머리끈·바레트는 신호로 둡니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {
    "I1": Blk().out(f"볼캡 핀을 {PLAN}에 업그레이드해 다시 넣는 안을 PART 5 결정에 올렸습니다."),
    "I2": Blk().out(f"{S27} 메가베어 키링은 모두 유지하고, 한국 발주가 없는 모델은 다른 시장 판매를 본 뒤 리오더합니다."),
    "I3": Blk().out(f"반다나는 한국에 다시 넣는 안을 결정에 올리고, 중국 물량은 두지 않습니다."),
    "I4": Blk().out(f"다시 넣는 참 키링은 {S26}에 빨리 팔린 진주 리본 하트 참 키링(3AETB046N)의 가격대를 이어서 씁니다."),
    "I5": Blk().out(f"한국 물량은 시즌 전체 공급으로 계산했고, 이니셜은 그 안에서 {S26} 리오더 비중만큼 남겨 둡니다."),
    "I6": Blk().out(f"{PLAN} 키링은 무신사 랭킹 상위의 털 인형 키링과 겹치는 메가베어 Plush를 유지합니다."),
}

out = dict(stem="ETC_28S", title=f"ETC {PLAN} — {S26} 판매와 {S27} 발주로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=A.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"{S26} 한국 호조 소품(볼캡 핀·참 키링·반다나)을 {PLAN}에 다시 넣을까?", options=["업그레이드해 다시 넣고 한국 칸 물량을 나눠 싣습니다", f"{S27} 발주 그대로 둡니다"],
                    recommend="업그레이드해 다시 넣고 한국 칸 물량을 나눠 싣습니다", why=d3["text"]),
               dict(question="Headband를 시장 추가로 시험할까?", options=["시험 상한 안에서 1개 넣습니다", "넣지 않습니다"],
                    recommend="시험 상한 안에서 1개 넣습니다", why=d2["text"]),
               dict(question=f"중국 Daily 칸에 키링을 다시 넣을까?", options=["모델 1개를 다시 넣습니다", "중국 물량을 두지 않습니다"],
                    recommend="모델 1개를 다시 넣습니다", why=top_new[3]["text"]),
               dict(question="기타 ACC 리드타임(목표 재고 주수)을 몇 주로 할까?", options=[f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", "실제 리드타임 주수로 다시 계산합니다"],
                    recommend=f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", why=gaps[0]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, out)
