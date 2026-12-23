"""12/22 새 판 용품 UBC_28S(언스트럭처 볼캡) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_acc.py · 의류 원고 도구 scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/UBC_28S.json 만 쓴다.
UBC_28S 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 27S 발주 31개(한국 22개·중국 29개·동남아 등 31개 발주). 26S 판매 상위 4개(베이직 워싱·데미지 워싱·빈티지 나노·시그니처)는 27S에도 이어진다.
- 26S Daily × W Fit(나노로고)·Outdoor × D Fit(고프코어 경량 나일론)은 27S 발주에 모델이 없다. Outdoor는 N Fit 아웃도어 경량 1개로 바뀌었다.
- 27S W Fit이 26S 3개에서 10개로 늘었는데 중국 Street × W Fit 칸은 부진 → 늘린 모델은 시험 상한.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=UBC_28S python scripts/ne_write_UBC.py  →  analysis/new/UBC_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims

# 12/22 묶음 규칙 v2(코디네이터): 기준 모델은 시험 상한 대신 품목 모델당 평균 물량 — 신발 원고의 문장 함수 재사용
from ne_write_shoes import Shoe as _Shoe
from ne_write_hat_kit import AP, ud, accp_get as _ag   # 12/22 용품 v2: 기간 판매 계산값(accp)
X_ap = lambda path: _ag('UBC_28S', path)
_OLD_TRIAL = "호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 시험 상한(같은 칸, 없으면 같은 라이프스타일 칸의 모델당 판매 ÷ 판매 주수 × 리드타임 주수)까지만 넣었습니다. "


def _qty_v2(A):
    if not hasattr(A, "CAXKO"):
        A.CAXKO = "핏"   # 신발 문장 함수가 읽는 칸 축 이름(모자 = 핏)
    if not hasattr(A, "BAS"):
        A.BAS = A.BASE
    b = Blk()
    o = A.qty_block()
    t = o["text"]
    new = ("판정 칸에 늘린 모델은 호조 칸이면 그 칸 모델당 물량을, 그 밖의 칸이면 같은 라이프스타일 칸 모델당 물량의 가운데값을 더했습니다. "
           + _Shoe.pool_sentence(A, b))
    assert _OLD_TRIAL in t, "qty 옛 시험 상한 문장 없음"
    o["text"] = t.replace(_OLD_TRIAL, new)
    o["ev"] = list(o.get("ev") or []) + list(b.ev)
    return o


def _rules_v2(A):
    out = []
    for x in A.rules():
        if x.startswith("시험 상한:"):
            out.append("지역 물량: 지역마다 '품목 기간 판매 예상 + 리드타임 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고'에 호조 칸 품절 손실을 더한 값입니다(앞의 값이 0 이하이면 이어지는 재고로 수요를 채움, 손실만). 이 물량을 칸 계산값과 품목 모델당 평균 물량(라벨이 정해지지 않았거나 같은 칸 판매 이력이 없는 기준 모델)의 비중으로 나누고, 칸 안에서는 기준 발주 수량 비중으로 나눕니다(RAW는 모델마다 같게).")
            out.append("시험 상한: 시장 추가 모델에만 씁니다. 상한은 같은 칸(없으면 같은 라이프스타일 칸) 모델당 판매 ÷ 판매 주수 × 리드타임 주수입니다.")
        else:
            out.append(x)
    return out


A = Acc("UBC_28S", "언스트럭처 볼캡")
X = A.X
S26, S25, S27, PLAN, SW, S26A = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
sn, scl = X.st_now, X.st_cl
GA = X.GA
LEAD = A.lead
mv = X.mv
CYD = X.CY
nm = lambda s: (s.get("prdt_nm") or "").strip()
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
IN27 = {m["code"] for m in X.M}
V1, SIG = CYD.get("3ACPB096N"), CYD.get("3ACPB245N")
MISSA = A.missing_any()
MS = {k: A.top_cell_style(*k, 1)[0] for k in MISSA if A.top_cell_style(*k, 1)}
nK = sum(1 for m in X.M if (m["ord_kor"] or 0) > 0)
nC = sum(1 for m in X.M if (m["ord_chn"] or 0) > 0)
CO = X.C["color"]["region"]
gK, bC, pC = CO["KOR"]["fam"]["grey"], CO["CHN"]["fam"]["blue"], CO["CHN"]["fam"]["pink"]


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


def SUM(b, r, path, label):
    o = X.SUMM[r]
    for k in path.split("."):
        o = o[k]
    return b.p(o, f"{RG.get(r, '전체')} · {label}", f"pack.internal.summary.{r}.{path}")


# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 언스트럭처 볼캡 마감 판매율은 전체 {SUM(b, 'TTL', 'cy.st', f'{S26} 마감 판매율(%)')}%, 한국 {SUM(b, 'KOR', 'cy.st', f'{S26} 마감 판매율(%)')}%, 중국 {SUM(b, 'CHN', 'cy.st', f'{S26} 마감 판매율(%)')}%입니다. "
    f"{S25} 마감과 비교하면 중국은 {SUM(b, 'CHN', 'ly_close.st', f'{S25} 마감 판매율(%)')}%에서 크게 올랐고, 한국은 {SUM(b, 'KOR', 'ly_close.st', f'{S25} 마감 판매율(%)')}%보다 낮았습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개였고, {S27} 발주는 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 모델(한국 발주 {b.n(nK, f'한국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개, "
    f"중국 발주 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개)에 한국 {b.q(mv['KOR']['total27'], f'한국 {S27} 발주(pcs)', 'calc.plan.moves.KOR.total27')}pcs, 중국 {b.q(mv['CHN']['total27'], f'중국 {S27} 발주(pcs)', 'calc.plan.moves.CHN.total27')}pcs입니다. "
    f"{S27} 발주는 확정된 결과로 보고, {S26} 판매와 시장 신호로 {PLAN} 가이드를 정합니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=5)
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Street × S Fit 칸은 한국 판매율 {A.AR(b, 'KOR', 'Street', 'S Fit', 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, 'KOR', 'Street', 'S Fit', 'woc', '재고 주수(주)')}주, "
    f"중국 {A.AR(b, 'CHN', 'Street', 'S Fit', 'st', '기간 판매율(%)')}%·{A.AR(b, 'CHN', 'Street', 'S Fit', 'woc', '재고 주수(주)')}주로 두 지역 모두 호조입니다. "
    f"중국 Street × W Fit 칸은 판매율 {A.AR(b, 'CHN', 'Street', 'W Fit', 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, 'CHN', 'Street', 'W Fit', 'woc', '재고 주수(주)')}주로 부진이고, "
    f"중국 Street × D Fit 칸도 재고 주수가 {A.AR(b, 'CHN', 'Street', 'D Fit', 'woc', '재고 주수(주)')}주로 부진입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top4 = TOP[:4]
top_b = b.out(
    f"{S26} 판매 상위 4개는 " + ", ".join(f"{nm(s)}({s.get('labels', {}).get('lifestyle')} × {s.get('labels', {}).get('FIT_INFO1')}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in top4) +
    f"이고, 네 모델 모두 {S27} 발주에 이어집니다. 빈티지 나노의 한국 판매율은 {ST(b, V1, 'kor_st', '한국 판매율(%)')}%로 상위 4개 중 가장 높았습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
for col, val in (("PRICE_BAND", "≥5만"), ("RA", "Micro-Plain")):
    x = O["singles"][col][val]["ALL"]
    b = Blk()
    singles.append(b.out(
        f"{'가격대' if col == 'PRICE_BAND' else '텍스처'} {val} 모델 {b.n(x['n'], f'{val} · {S26} 모델 수', f'calc.own.singles.{col}.{val}.ALL.n')}개의 {S26} 판매율은 {b.p(x['st'], f'{val} · {S26} 판매율(%)', f'calc.own.singles.{col}.{val}.ALL.st')}%로 "
        f"전체 평균 {b.p(sn['ALL'], f'전체 · {S26} 마감 판매율(%)', 'pack.internal.summary.TTL.cy.st')}%보다 높았지만, {S25}에는 같은 값 모델이 모자라 '{S26}만'입니다. "
        f"{S27} 발주에는 {val} 모델이 {b.n(O['singles'][col][val]['ny_n'], f'{val} · {S27} 발주 모델 수', f'calc.own.singles.{col}.{val}.ny_n')}개 있습니다.",
        tag=f"{'가격대' if col == 'PRICE_BAND' else '텍스처'} {val} · {S26}만 높음"))
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"{S26}에 판매가 있었는데 {S27} 발주에 모델이 없는 칸은 " + ", ".join(f"{k[0]} × {k[1]}({nm(MS[k])} {ST(b, MS[k], 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for k in MISSA if k in MS) +
    f"입니다. 두 칸 모두 {S26} 등급이 호조가 아니어서 {PLAN} 물량 계산에는 넣지 않았고, Outdoor는 {S27}에 N Fit 아웃도어 경량 1개로 바뀌었습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
tm, mu, ig, rd, br = MK["tmall"], MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
rv = {t["theme"]: t for t in mu["reviews"]}
iwin = X.iwin
SIGS = {(s["axis"], s["value"]): s for s in A.signal_adds()}
ny_s = SIGS.get(("mat", "nylon_shell"))
GM = lambda ax, v, src: GA[ax][v]["mkt"].get(src)
GEV = lambda b, ax, v, src, lb: b.p(GM(ax, v, src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")

p2 = []
b = Blk()
gk, wk_ = tkn("그래픽"), tkn("워싱")
p2.append(dict(src="티몰", title="티몰 볼캡은 그래픽 상품이 4분의 1이었고, 상위 상품은 로고가 작은 Dad Cap 모양이었습니다",
               saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 언스트럭처 볼캡 신상 판매량 상위 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
                   f"그래픽(印花·图案·字母) 상품은 상품 수의 {b.p(TK[gk]['n_pct'], '티몰 그래픽 · 상품 수 비중(%)', f'calc.market.tmall.kw.{gk}.n_pct')}%, 워싱(水洗·做旧) 상품은 {b.p(TK[wk_]['n_pct'], '티몰 워싱 · 상품 수 비중(%)', f'calc.market.tmall.kw.{wk_}.n_pct')}%였고, "
                   f"상품당 판매량은 전체 평균을 {b.n(100, '상품당 판매량 기준값(전체 평균)', '정의')}으로 놓으면 그래픽 {b.n(TK[gk]['per_vs_all'], '티몰 그래픽 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{gk}.per_vs_all')}, "
                   f"워싱 {b.n(TK[wk_]['per_vs_all'], '티몰 워싱 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{wk_}.per_vs_all')}이었습니다.",
               compare=f"MLB {S26} 중국 기간 판매는 {n0(X_ap('regions.CHN.item.cy.sale'))}pcs로 {S25} 같은 기간보다 {f1(abs(X_ap('regions.CHN.item.growth')))}% {ud('UBC_28S', 'regions.CHN.item.growth')}았습니다. 티몰 상위 상품은 작은 로고 Dad Cap이 많아, MLB 판매 상위의 베이직 워싱·나노 로고와 같은 모양입니다.",
               use=f"{PLAN} 중국 구성은 작은 로고 기본형(빈티지 나노·베이직 워싱)을 중심에 둡니다.",
               ev=list(b.ev) + [X.now_ev[2], X.cl_ev[2]], imgs=TK[gk]["top"][:3], verdict={"black": "자료 없음", "Five-panel": "자료 없음", "나일론": "자료 없음"}))
b = Blk()
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
p2.append(dict(src="무신사", title="무신사 볼캡 랭킹은 Dad Cap이 4분의 3이었고, 후기는 깊이·사이즈와 색상 이야기가 많았습니다",
               saw=f"무신사 볼캡 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 Dad Cap {b.p(mu['design']['Dad Cap']['pct'], '무신사 Dad Cap 비중(%)', 'calc.market.musinsa.design.Dad Cap.pct')}%, "
                   f"Five-panel Cap {b.p(mu['design']['Five-panel Cap']['pct'], '무신사 Five-panel Cap 비중(%)', 'calc.market.musinsa.design.Five-panel Cap.pct')}%였습니다. "
                   f"후기 {b.n(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 핏·사이즈(깊이·둘레)를 말한 후기가 {b.p(rv['핏·사이즈']['mention_pct'], '핏·사이즈 언급 비중(%)', 'calc.market.musinsa.reviews')}%, "
                   f"색상이 {b.p(rv['색상']['mention_pct'], '색상 언급 비중(%)', 'calc.market.musinsa.reviews')}%였고, 평점이 가장 낮은 주제는 {low_t['theme']}({b.p(low_t['avg_grade'], low_t['theme'] + ' 평균 평점', 'calc.market.musinsa.reviews')}점)이었습니다.",
               compare="MLB 언스트럭처 볼캡은 모두 Dad Cap 모양이라 무신사 주력 모양과 같습니다. 낮은 평점 후기는 챙 안쪽 실밥 마감과 깊이를 지적했습니다.",
               use=f"{PLAN} D Fit 상세 페이지에 크라운 깊이·챙 길이 치수를 S Fit과 나란히 적고, 입고 검사에 챙 안쪽 마감을 넣습니다.",
               ev=list(b.ev), verdict={"Five-panel": "같음", "black": "자료 없음", "나일론": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 언스트럭처 볼캡은 Five-panel Cap과 나일론 소재가 1할을 넘었고, 컬러는 black이 가장 많았습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 볼캡 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Dad Cap {GEV(b, 'design', 'Dad Cap', '경쟁사', '경쟁사 Dad Cap 비중(%)')}%, "
                   f"Five-panel Cap {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%였고, 소재는 나일론 {GEV(b, 'mat', 'nylon_shell', '경쟁사', '경쟁사 나일론 비중(%)')}%, "
                   f"컬러는 black {GEV(b, 'color', 'black', '경쟁사', '경쟁사 black 비중(%)')}%였습니다.",
               compare=f"MLB {S27} 발주 컬러 중 black은 {G28(b, 'color', 'black', f'MLB {S27} 발주 black 비중(%)')}%이고, 나일론 모델은 {G28(b, 'mat', 'nylon_shell', f'MLB {S27} 발주 나일론 비중(%)')}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Five-panel Cap은 참고할 MLB 판매 모델이 없어 {PLAN}에 후보로만 두고, 나일론은 {S26} 고프코어 경량 나일론 판매로 시험 상한을 계산했습니다.",
               ev=list(b.ev), verdict={"Five-panel": "같음", "나일론": "같음", "black": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 볼캡은 모두 Dad Cap이었고, 컬러는 black·navy가 많았습니다",
               saw=f"인스타 볼캡 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Dad Cap {b.p(ig['design']['dist']['Dad Cap'], '인스타 Dad Cap 비중(%)', 'calc.market.insta.design.dist.Dad Cap')}%였습니다. 컬러는 black {GEV(b, 'color', 'black', '인스타', '인스타 black 비중(%)')}%, navy {GEV(b, 'color', 'navy', '인스타', '인스타 navy 비중(%)')}%였습니다.",
               compare=f"인스타 볼캡 모양은 MLB와 같고, Five-panel Cap 게시물은 {GEV(b, 'design', 'Five-panel Cap', '인스타', '인스타 Five-panel Cap 비중(%)')}%였습니다.",
               use=f"{PLAN} 기본 모양은 Dad Cap을 유지합니다.",
               ev=list(b.ev), verdict={"Five-panel": "다름", "black": "같음", "나일론": "다름"}))
b = Blk()
p2.append(dict(src="RED", title="RED 볼캡 게시물도 모두 Dad Cap이었고, 컬러는 black이 가장 많았습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 볼캡 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Dad Cap {b.p(rd['design']['dist']['Dad Cap'], 'RED Dad Cap 비중(%)', 'calc.market.red.season.design.dist.Dad Cap')}%, 컬러는 black {b.p(rd['color']['dist']['black'], 'RED black 비중(%)', 'calc.market.red.season.color.dist.black')}%, "
                   f"blue·white·grey가 각각 {b.p(rd['color']['dist']['blue'], 'RED blue 비중(%)', 'calc.market.red.season.color.dist.blue')}%였고, 소재는 평직 면(plain_woven)이 {b.p(rd['mat']['dist']['plain_woven'], 'RED plain_woven 비중(%)', 'calc.market.red.season.mat.dist.plain_woven')}%였습니다.",
               compare=f"RED 게시물은 {S26} 판매 기간 끝(8월)에만 모여 있어 수가 적습니다. MLB {S26} 중국 판매는 blue 판매율이 중국 평균보다 높았습니다.",
               use=f"중국 {PLAN} 컬러는 blue를 유지하고, black 비중은 본발주 때 확인합니다.",
               ev=list(b.ev), verdict={"Five-panel": "다름", "black": "같음", "나일론": "다름"}))

claims = grade_claims([
    dict(key="Five-panel", claim="시장 언스트럭처 볼캡에는 MLB에 없는 Five-panel Cap이 1할 넘게 있다", own=f"MLB {S26}·{S27} 발주 모두 Dad Cap 모양뿐(자사 근거 없음)", action="참고 모델이 없어 물량 없이 후보로만 둠"),
    dict(key="나일론", claim="경쟁사 볼캡은 나일론 소재 비중이 MLB보다 크다", own=f"MLB {S26} 고프코어 경량 나일론은 기간 판매가 한국 {n0(X_ap('styles[3ACPB055N].regions.KOR.sale'))}pcs·중국 {n0(X_ap('styles[3ACPB055N].regions.CHN.sale'))}pcs였지만 {S27} 발주에는 같은 칸 모델이 없음", action="시험 상한 안에서 다시 넣는 안을 결정에 올림"),
    dict(key="black", claim="시장 볼캡 컬러는 black이 가장 많다", own=f"MLB {S26} black은 한국·중국 모두 지역 평균보다 판매율(보조 지표)이 낮음", action="black은 늘리지 않고 grey(한국)·blue·pink(중국)를 유지"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
    f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개, 제외 후보는 {b.n(CNT['cut'], '제외 후보 모델 수', 'calc.models27 (센 수)')}개입니다. "
    f"근거 없음 모델은 {S26}에 같은 칸 모델이 없던 Wellness·Outdoor × N Fit·Street × H Fit 모델입니다."), qty=_qty_v2(A))
rec_groups = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} 발주 모델 {b.n(CNT['judged'], f'판정한 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 "
                  f"두 지역 호조인 Street × S Fit과 중국 호조인 Sportive 칸 모델입니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"BRIM": "챙 길이", "PRICE_BAND": "가격대", "FIT_INFO1": "핏", "RA": "텍스처", "WASHED": "워싱", "SLOT1_NM": "그래픽 종류"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): Street × S Fit은 두 지역 모두 호조였고, 이 칸의 빈티지 나노({V1['part_cd']})는 {S26} 기간 판매가 한국 {AP(b, 'UBC_28S', 'styles[3ACPB096N].regions.KOR.sale', '빈티지 나노 · 한국 26S 기간 판매(pcs)')}pcs(모델 한 주당 {AP(b, 'UBC_28S', 'styles[3ACPB096N].regions.KOR.wk_avg', '빈티지 나노 · 한국 주평균 기간 판매(pcs)', 'p')}pcs)·중국 {AP(b, 'UBC_28S', 'styles[3ACPB096N].regions.CHN.sale', '빈티지 나노 · 중국 26S 기간 판매(pcs)')}pcs였습니다. "
    f"{PLAN}에는 빈티지 나노와 베이직 투톤 로고에 새 컬러를 더합니다. 컬러는 {S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았던 한국 grey({b.p(gK['st'], '한국 · grey 컬러 판매율(%)', 'calc.color.region.KOR.fam.grey.st')}%)와 "
    f"중국 blue({b.p(bC['st'], '중국 · blue 컬러 판매율(%)', 'calc.color.region.CHN.fam.blue.st')}%)·pink({b.p(pC['st'], '중국 · pink 컬러 판매율(%)', 'calc.color.region.CHN.fam.pink.st')}%)입니다.")
b = Blk()
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): 경쟁사 볼캡의 {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%가 Five-panel Cap이고 나일론 소재가 {GEV(b, 'mat', 'nylon_shell', '경쟁사', '경쟁사 나일론 비중(%)')}%인데, "
      f"MLB {S27} 발주에는 둘 다 없습니다. 두 값 모두 경쟁사 한 출처에서만 10%를 넘어 신호로 둡니다. Five-panel Cap은 참고할 MLB 판매 모델이 없어 물량 없이 후보로만 둡니다. ")
if ny_s and ny_s.get("ref"):
    r_ = ny_s["ref"]
    t2 += (f"나일론은 {S26} {r_['name']}({r_['part']})가 기간 판매 한국 {AP(b, 'UBC_28S', 'styles[' + r_['part'] + '].regions.KOR.sale', '참고 모델 · 한국 26S 기간 판매(pcs)')}pcs·중국 {AP(b, 'UBC_28S', 'styles[' + r_['part'] + '].regions.CHN.sale', '참고 모델 · 중국 26S 기간 판매(pcs)')}pcs를 팔았는데 {S27}에는 같은 칸 모델이 없습니다. "
           f"이 모델의 {S26} 판매로 계산한 시험 상한은 한국 {b.q(ny_s['trial']['KOR']['total'], '나일론 시험 상한 · 한국(pcs)', 'gap.acc_signal.nylon_shell.trial.KOR.total')}pcs, "
           f"중국 {b.q(ny_s['trial']['CHN']['total'], '나일론 시험 상한 · 중국(pcs)', 'gap.acc_signal.nylon_shell.trial.CHN.total')}pcs입니다.")
d2 = b.out(t2)
b = Blk()
pb, ra = O["singles"]["PRICE_BAND"]["≥5만"], O["singles"]["RA"]["Micro-Plain"]
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): 가격대 ≥5만 모델 {b.n(pb['ALL']['n'], f'≥5만 · {S26} 모델 수', 'calc.own.singles.PRICE_BAND.≥5만.ALL.n')}개와 텍스처 Micro-Plain 모델은 {S26} 판매율(보조 지표)이 평균보다 높았습니다(≥5만 {b.p(pb['ALL']['st'], f'≥5만 · {S26} 판매율(%)', 'calc.own.singles.PRICE_BAND.≥5만.ALL.st')}%, "
    f"Micro-Plain {b.p(ra['ALL']['st'], f'Micro-Plain · {S26} 판매율(%)', 'calc.own.singles.RA.Micro-Plain.ALL.st')}%). 다만 두 값 모두 {S25} 모델이 모자라 '{S26}만'이고, "
    f"{S27} 발주에서 ≥5만 모델이 {b.n(pb['ny_n'], f'≥5만 · {S27} 발주 모델 수', 'calc.own.singles.PRICE_BAND.≥5만.ny_n')}개로 이미 늘었습니다. "
    f"{PLAN}은 시그니처({SIG['part_cd']}) 같은 호조 기본형에 Micro-Plain 원단·프리미엄 패치를 쓴 업그레이드 모델을 {S27} 기간 판매를 보고 더할지 정합니다.")
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% 적고, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% 많습니다. "
    f"한국은 {PLAN}에 이어지는 같은 품번의 지금 재고 {b.q(sum((x.get('carry_stock') or 0) for x in A.rows if x['region'] == 'KOR'), '한국 · 이어지는 품번 재고 합계(pcs)', 'calc.plan.acc.alloc.rows (carry_stock 합)')}pcs를 빼서 줄었고, "
    f"중국은 {S27} 발주 모델이 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개로 {S26} 판매 모델보다 많아 늘었습니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 판매 상위 4개 기본형이 {S27} 발주에 모두 이어지고 Street × S Fit이 두 지역 모두 호조였기 때문에, {PLAN}는 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 유지하고 "
    f"호조 상품 새 컬러·나일론 재투입 시험·호조 상품 업그레이드 3방향을 더합니다. 물량은 칸 계산식으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.")]
b = Blk()
top_new.append(b.out(
    f"중국 Street × W Fit 칸 판매는 {S25} 같은 기간 {AP(b, 'UBC_28S', 'regions.CHN.cells[Street|W Fit].ly_same.sale', '중국 · Street × W Fit · 25S 같은 기간 판매(pcs)')}pcs에서 {AP(b, 'UBC_28S', 'regions.CHN.cells[Street|W Fit].cy.sale', '중국 · Street × W Fit · 26S 기간 판매(pcs)')}pcs로 줄어 부진인데 {S27} 발주에서 W Fit 모델이 늘었기 때문에, "
    f"{PLAN}에 늘린 W Fit 모델은 같은 라이프스타일 칸 모델당 물량의 가운데값으로 계산하고, 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘립니다."))
b = Blk()
top_new.append(b.out(
    f"한국 grey와 중국 blue·pink는 {S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았기 때문에, {PLAN} 새 컬러는 grey(한국 {b.p(gK['st'], '한국 · grey 컬러 판매율(%)', 'calc.color.region.KOR.fam.grey.st')}%)와 "
    f"blue(중국 {b.p(bC['st'], '중국 · blue 컬러 판매율(%)', 'calc.color.region.CHN.fam.blue.st')}%)로 더합니다."))
b = Blk()
top_new.append(b.out(
    f"한국은 이어지는 품번 재고가 남아 있고 중국은 {S26} 기간 판매가 {S25} 같은 기간보다 {AP(b, 'UBC_28S', 'regions.CHN.item.growth', '중국 · 25S 같은 기간 대비 기간 판매 증감(%)', 'a')}% {ud('UBC_28S', 'regions.CHN.item.growth')}았기 때문에, {PLAN} 물량은 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 계산했습니다."))
b = Blk()
top_new.append(b.out(
    f"경쟁사 볼캡의 {GEV(b, 'mat', 'nylon_shell', '경쟁사', '경쟁사 나일론 비중(%)')}%가 나일론이고 MLB {S26} 고프코어 경량 나일론이 한국에서 {AP(b, 'UBC_28S', 'styles[3ACPB055N].regions.KOR.sale', '고프코어 경량 나일론 · 한국 26S 기간 판매(pcs)')}pcs를 팔아 호조였기 때문에, "
    f"{PLAN}에 경량 나일론 모델을 시험 상한 안에서 다시 넣는 안을 결정에 올립니다."))

p5 = [d1, d2, d3, reg_b, _Shoe.pool_block(A), A.init_compare(), X.p5_tail()]
gaps = [
    f"{S27} 판매는 2월 이후에 시작해, {S27} 발주 모델의 판매 결과는 아직 없습니다. {PLAN} 가이드는 {S26} 판매와 {S27} 발주 구성으로만 정했습니다.",
    f"{S27} 발주 모델 대부분이 새 품번이라 같은 칸 등급으로 판정했습니다. 판매 시즌에 없던 칸(Wellness 등)은 근거 없음입니다.",
    "시장 소재·디자인 비교는 경쟁사·인스타·RED 라벨이고, MLB 소재는 상품 기획 자료의 소재 칸과 상품명으로 맞췄습니다. Five-panel Cap은 참고할 MLB 모델이 없어 물량을 계산하지 않았습니다.",
    f"RED 게시물은 {S26} 판매 기간 중 8월에만 있어 수가 적습니다.",
    "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다. 무신사 랭킹은 볼캡 전체 기준이라 언스트럭처·스트럭쳐가 섞여 있을 수 있습니다.",
]
b = Blk()
head_lines = [
    f"{S26} 판매 상위 4개 기본형이 {S27} 발주에 이어지고 Street × S Fit이 두 지역 모두 호조였기 때문에, {PLAN}는 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 유지하고 호조 칸을 늘립니다.",
    f"· 구성 — 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 늘리고, 중국 W Fit에 늘린 모델은 같은 라이프스타일 칸 모델당 가운데값으로 계산합니다.",
    f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — 나일론은 경량 나일론 재투입 시험으로, Five-panel Cap은 후보로만 둡니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {
    "I1": Blk().out(f"{PLAN}는 나노 로고 기본형(빈티지 나노)에 새 컬러를 더하는 안을 방향 1로 둡니다."),
    "I2": Blk().out(f"중국 {PLAN} 물량은 이니셜이 아니라 리오더까지 합한 칸 계산식으로 다시 정했습니다."),
    "I3": Blk().out(f"≥5만 업그레이드는 {S27} 기간 판매를 보고 더할지 정합니다(방향 3)."),
    "I4": Blk().out(f"Sportive × S Fit은 판정이 중국 보통·한국 부진이라 확대 후보에서 빼고, {S27} 발주 모델 수 안에서 판매를 봅니다."),
    "I5": Blk().out(f"빈티지 나노는 Street × S Fit 호조 칸의 중심 모델이라 {PLAN}에도 이어서 구성합니다."),
    "I6": Blk().out(f"Q Fit은 {S27} 발주 모델 수를 그대로 두고, 칸 계산식 물량 안에서 판매를 봅니다."),
    "I7": Blk().out(f"{PLAN} 물량은 검색량이 아니라 판매 시즌 판매와 목표 재고 주수로 계산했습니다."),
}

out = dict(stem="UBC_28S", title=f"UBC_28S {PLAN} — {S26} 판매와 {S27} 발주(결과)로 본 {PLAN} 가이드", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=_rules_v2(A), counts=CNT,
           decisions_extra=[
               dict(question="빈티지 나노·베이직 투톤 로고에 새 컬러를 더할까?", options=["grey(한국)·blue(중국) 컬러를 더합니다", f"{S27} 발주 컬러 그대로 둡니다"],
                    recommend="grey(한국)·blue(중국) 컬러를 더합니다", why=d1["text"]),
               dict(question="경량 나일론 모델을 다시 넣을까?", options=["시험 상한 안에서 다시 넣습니다", "넣지 않습니다"],
                    recommend="시험 상한 안에서 다시 넣습니다", why=d2["text"]),
               dict(question="≥5만 업그레이드 모델을 더할까?", options=[f"{S27} 기간 판매를 보고 정합니다", "지금 더합니다"],
                    recommend=f"{S27} 기간 판매를 보고 정합니다", why=d3["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, out)
