"""12/22 새 판 용품 UBC(언스트럭처 볼캡) FW 원고 — 26F 판매(진행 중) → 27F RAW → 27FW 방향.
공용 생성기 scripts/ne_write_acc.py · 의류 원고 도구 scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/UBC.json 만 쓴다.
UBC 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 27F RAW 15개가 모두 새 품번이라 스타일 이력이 없고, 칸(라이프스타일 × 핏) 등급으로 판정했다.
- 26F 판매 1·2위(빈티지 나노 Street S Fit, 시그니처 Sportive D Fit)와 Oldmoney S Fit·D Fit, 중국 Outdoor D Fit은 호조 칸인데 27F RAW에 모델이 없다.
- 시장: 경쟁사 Five-panel Cap·나일론 소재가 한 출처에서만 10% 이상(신호), 컬러는 black이 많다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=UBC python scripts/ne_write_UBC_FW.py  →  analysis/new/UBC.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims
from ne_write_hat_kit import AP, ud   # 12/22 용품 v2: 기간 판매 계산값(accp)

# 12/22 묶음 규칙 v2(코디네이터): 기준 모델은 시험 상한 대신 품목 모델당 평균 물량 — 신발 원고의 문장 함수 재사용
from ne_write_shoes import Shoe as _Shoe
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


A = Acc("UBC", "언스트럭처 볼캡")
from ne_write_hat_kit import accp_get as _ag
X_ap = lambda path: _ag('UBC', path)
X = A.X
S26, S25, S27, PLAN, SW, S26A, WK = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A, X.WK
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
sn, sw, yoy = X.st_now, X.st_sw, X.yoy
GA = X.GA
LEAD = A.lead
MISS = A.hojo_missing()
PROP = A.ACC.get("prop") or []
pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
V1 = next(s for s in TOP if s["part_cd"] == "3ACPB096N") if any(s["part_cd"] == "3ACPB096N" for s in TOP) else TOP[0]
SIG = next((s for s in TOP if (s.get("labels") or {}).get("lifestyle") == "Sportive" and (s.get("labels") or {}).get("FIT_INFO1") == "D Fit"), None)
OMS = next((s for s in TOP if (s.get("labels") or {}).get("lifestyle") == "Oldmoney" and (s.get("labels") or {}).get("FIT_INFO1") == "S Fit"), None)
nm = lambda s: (s.get("prdt_nm") or "").strip()
UP = X.up_m
V1P = f"styles[{V1['part_cd']}]"
OMP = f"styles[{OMS['part_cd']}]" if OMS else ''
NOB = X.nob_m


def PR(b, reg, ls, cell, field, label, kind="q"):
    i = pi[(reg, ls, cell)]
    return getattr(b, kind)(PROP[i][field], f"{RG[reg]} · {ls} × {cell} · {label}", f"calc.plan.acc.prop.{i}.{field}")


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26A} 언스트럭처 볼캡 판매율은 전체 {b.p(sn['ALL'], f'전체 · {S26A} 판매율(%)', 'pack.internal.summary.TTL.cy.st')}%, 한국 {b.p(sn['KOR'], f'한국 · {S26A} 판매율(%)', 'pack.internal.summary.KOR.cy.st')}%, "
    f"중국 {b.p(sn['CHN'], f'중국 · {S26A} 판매율(%)', 'pack.internal.summary.CHN.cy.st')}%로, {SW} 전체 {b.p(sw['ALL'], f'전체 · {SW} 판매율(%)', 'pack.internal.summary.TTL.ly_same_week.st')}%보다 조금 높습니다. "
    f"{SW}와 비교하면 판매량은 한국이 {b.a(yoy['KOR'], f'한국 · {SW} 대비 판매량 증감(%)', 'pack.internal.summary.KOR.sale_yoy_same_week_pct')}% 줄었고 중국이 {b.a(yoy['CHN'], f'중국 · {SW} 대비 판매량 증감(%)', 'pack.internal.summary.CHN.sale_yoy_same_week_pct')}% 늘어, 두 지역이 반대로 움직였습니다. "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개, {S27} RAW 모델은 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개이고, {S27} RAW 모델은 모두 새 품번이라 아직 {S27} 선발주가 없습니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=5)
# 칸 등급 블록
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"칸으로 보면 한국 Street × S Fit은 판매율 {A.AR(b, 'KOR', 'Street', 'S Fit', 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, 'KOR', 'Street', 'S Fit', 'woc', '재고 주수(주)')}주로 호조이고, "
    f"한국 Street × D Fit은 판매율 {A.AR(b, 'KOR', 'Street', 'D Fit', 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, 'KOR', 'Street', 'D Fit', 'woc', '재고 주수(주)')}주로 부진입니다. "
    f"중국은 Street × N Fit이 판매율 {A.AR(b, 'CHN', 'Street', 'N Fit', 'st', '기간 판매율(%)')}%로 호조였습니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top_b = b.out(
    f"{S26} 판매 1위 모델은 Street × S Fit {nm(V1)}({V1['part_cd']})로 {ST(b, V1, 'sale', f'{S26} 판매(pcs)', 'q')}pcs를 팔았고 판매율은 한국 {ST(b, V1, 'kor_st', '한국 판매율(%)')}%, 중국 {ST(b, V1, 'chn_st', '중국 판매율(%)')}%입니다. "
    + (f"2위는 Sportive × D Fit {nm(SIG)}({SIG['part_cd']})로 {ST(b, SIG, 'sale', f'{S26} 판매(pcs)', 'q')}pcs를 팔았습니다. " if SIG else "")
    + f"두 모델은 연중 품번이고, {S27} RAW에는 들어 있지 않습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
cells_note = b.out(
    f"호조 칸인데 {S27} RAW에 모델이 없는 칸은 " + ", ".join(f"{k[0]} × {k[1]}({'·'.join(RG[r] for r in v)})" for k, v in MISS.items()) +
    f"입니다. 이 칸들은 {PLAN} 제안 방향 3(호조 상품 업그레이드)의 후보로 PART 5에 계산했습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
tm, mu, ig, rd, br = MK["tmall"], MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
rv = {t["theme"]: t for t in mu["reviews"]}
iwin = X.iwin
SIGS = {(s["axis"], s["value"]): s for s in A.signal_adds()}
ny_s = SIGS.get(("mat", "nylon_shell"))
fp_s = SIGS.get(("design", "Five-panel Cap"))
GM = lambda ax, v, src: GA[ax][v]["mkt"].get(src)
GEV = lambda b, ax, v, src, lb: b.p(GM(ax, v, src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")
CWD = X.PK["market"]["competitors"]["all_product_weighted"]
IGD = X.PK["sns"]["season"]
CWE = lambda b, ax, v, lb: b.p(CWD[ax]["dist"][v], lb, f"pack.market.competitors.all_product_weighted.{ax}.dist.{v}")
IGE = lambda b, ax, v, lb: b.p(IGD[ax]["dist"][v], lb, f"pack.sns.season.{ax}.dist.{v}")
LSG = {(x["mlb_lifestyle"], x["axis"], x["value"]): (i, x) for i, x in enumerate(G["ls_gaps"])}

b = Blk()
gk = tkn("그래픽")
p2 = []
p2.append(dict(src="티몰", title="티몰 볼캡은 그래픽 상품의 상품당 판매량이 평균보다 많았고, 상위 상품은 로고가 작은 Dad Cap 모양이었습니다",
               saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 언스트럭처 볼캡 신상 판매량 상위 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
                   f"그래픽(印花·图案·字母) 상품은 상품 수의 {b.p(TK[gk]['n_pct'], '티몰 그래픽 · 상품 수 비중(%)', f'calc.market.tmall.kw.{gk}.n_pct')}%, 판매량의 {b.p(TK[gk]['qty_pct'], '티몰 그래픽 · 판매량 비중(%)', f'calc.market.tmall.kw.{gk}.qty_pct')}%였고, "
                   f"상품당 판매량은 전체 평균을 {b.n(100, '상품당 판매량 기준값(전체 평균)', '정의')}으로 놓으면 {b.n(TK[gk]['per_vs_all'], '티몰 그래픽 · 상품당 판매량(전체 평균 100)', f'calc.market.tmall.kw.{gk}.per_vs_all')}이었습니다.",
               compare=f"MLB {S26} 중국 기간 판매는 {n0(X_ap('regions.CHN.item.cy.sale'))}pcs로 {S25} 같은 기간보다 {f1(abs(X_ap('regions.CHN.item.growth')))}% {ud('UBC', 'regions.CHN.item.growth')}았습니다. 티몰 상위 그래픽 상품은 작은 고무 패치·레터링이 많아 MLB 빅로고와 모양이 다릅니다.",
               use=f"{PLAN} 중국 구성은 Street × N Fit·S Fit 호조 칸을 늘리고, 그래픽은 작은 로고 중심을 유지합니다.",
               ev=list(b.ev) + [X.now_ev[2], X.sw_ev[2]], imgs=TK[gk]["top"][:3], verdict={"black": "자료 없음", "Five-panel": "자료 없음", "나일론": "자료 없음"}))
b = Blk()
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
p2.append(dict(src="무신사", title="무신사 볼캡 랭킹은 Dad Cap이 7할이 넘었고, 후기는 깊이·사이즈 이야기가 가장 많았습니다",
               saw=f"무신사 볼캡 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 Dad Cap {b.p(mu['design']['Dad Cap']['pct'], '무신사 Dad Cap 비중(%)', 'calc.market.musinsa.design.Dad Cap.pct')}%, "
                   f"Five-panel Cap {b.p(mu['design']['Five-panel Cap']['pct'], '무신사 Five-panel Cap 비중(%)', 'calc.market.musinsa.design.Five-panel Cap.pct')}%였습니다. "
                   f"후기 {b.q(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 핏·사이즈(깊이·둘레)를 말한 후기가 {b.p(rv['핏·사이즈']['mention_pct'], '핏·사이즈 언급 비중(%)', 'calc.market.musinsa.reviews')}%, 색상이 {b.p(rv['색상']['mention_pct'], '색상 언급 비중(%)', 'calc.market.musinsa.reviews')}%였고, "
                   f"평점이 가장 낮은 주제는 {low_t['theme']}({b.p(low_t['avg_grade'], low_t['theme'] + ' 평균 평점', 'calc.market.musinsa.reviews')}점)이었습니다.",
               compare=f"MLB 언스트럭처 볼캡은 모두 Dad Cap 모양이라 무신사 주력 모양과 같습니다. 낮은 평점 후기는 챙 안쪽 실밥 마감을 지적했습니다.",
               use=f"{PLAN} 상세 페이지에 크라운 깊이·챙 길이 치수를 적고, 입고 검사에 챙 안쪽 마감을 넣습니다.",
               ev=list(b.ev), verdict={"Five-panel": "같음", "black": "자료 없음", "나일론": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 언스트럭처 볼캡은 Five-panel Cap과 나일론 소재가 1할을 넘었고, Outdoor 브랜드는 Five-panel Cap이 절반을 넘었습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 볼캡 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Dad Cap {GEV(b, 'design', 'Dad Cap', '경쟁사', '경쟁사 Dad Cap 비중(%)')}%, "
                   f"Five-panel Cap {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%였고, 소재는 나일론 {GEV(b, 'mat', 'nylon_shell', '경쟁사', '경쟁사 나일론 비중(%)')}%였습니다. "
                   + (f"Outdoor 브랜드 상품만 보면 Five-panel Cap이 MLB보다 {b.p(LSG[('Outdoor', 'design', 'Five-panel Cap')][1]['gap'], 'Outdoor · Five-panel Cap 차이(%p)', 'gap.ls_gaps.' + str(LSG[('Outdoor', 'design', 'Five-panel Cap')][0]) + '.gap')}%p 많았습니다. " if ("Outdoor", "design", "Five-panel Cap") in LSG else "")
                   + f"컬러는 black {CWE(b, 'color', 'black', '경쟁사 black 비중(%)')}%가 가장 많았습니다.",
               compare=f"MLB {PLAN} 기본 구성은 Dad Cap {G28(b, 'design', 'Dad Cap', 'MLB Dad Cap 비중(%)')}%이고, 나일론 모델은 {G28(b, 'mat', 'nylon_shell', 'MLB 나일론 비중(%)')}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Five-panel Cap은 참고할 MLB 판매 모델이 없어 물량을 계산하지 못하므로 {PLAN}에는 후보로만 둡니다. 나일론은 MLB 판매 모델을 참고해 시험 상한을 계산했습니다.",
               ev=list(b.ev), verdict={"Five-panel": "같음", "나일론": "같음", "black": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 볼캡은 모두 Dad Cap이었고, 컬러는 navy·black이 많았습니다",
               saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 볼캡 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Dad Cap {b.p(ig['design']['dist']['Dad Cap'], '인스타 Dad Cap 비중(%)', 'calc.market.insta.design.dist.Dad Cap')}%였습니다. 컬러는 navy {IGE(b, 'color', 'navy', '인스타 navy 비중(%)')}%, black {IGE(b, 'color', 'black', '인스타 black 비중(%)')}%였습니다.",
               compare=f"인스타 볼캡 모양은 MLB와 같고, Five-panel Cap 게시물은 {GEV(b, 'design', 'Five-panel Cap', '인스타', '인스타 Five-panel Cap 비중(%)')}%였습니다.",
               use=f"{PLAN} 기본 모양은 Dad Cap을 유지합니다.",
               ev=list(b.ev), verdict={"Five-panel": "다름", "black": "같음", "나일론": "다름"}))
b = Blk()
p2.append(dict(src="RED", title="RED 볼캡 게시물도 모두 Dad Cap이었고, 컬러는 black이 가장 많았습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 볼캡 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Dad Cap {b.p(rd['design']['dist']['Dad Cap'], 'RED Dad Cap 비중(%)', 'calc.market.red.season.design.dist.Dad Cap')}%, 컬러는 black {b.p(rd['color']['dist']['black'], 'RED black 비중(%)', 'calc.market.red.season.color.dist.black')}%, "
                   f"navy {b.p(rd['color']['dist']['navy'], 'RED navy 비중(%)', 'calc.market.red.season.color.dist.navy')}%, brown {b.p(rd['color']['dist']['brown'], 'RED brown 비중(%)', 'calc.market.red.season.color.dist.brown')}%였고, "
                   f"소재는 평직 면(plain_woven)이 {b.p(rd['mat']['dist']['plain_woven'], 'RED plain_woven 비중(%)', 'calc.market.red.season.mat.dist.plain_woven')}%였습니다.",
               compare=f"MLB {S26} 중국 판매는 navy 판매율이 중국 평균보다 높았습니다. RED 나일론 게시물은 {b.p(rd['mat']['dist'].get('nylon_shell', 0), 'RED 나일론 비중(%)', 'calc.market.red.season.mat.dist.nylon_shell')}%였습니다.",
               use=f"중국 {PLAN} 컬러는 navy를 유지하고 black 비중을 본발주 때 확인합니다.",
               ev=list(b.ev), verdict={"Five-panel": "다름", "black": "같음", "나일론": "다름"}))

claims = grade_claims([
    dict(key="Five-panel", claim="시장 언스트럭처 볼캡에는 MLB에 없는 Five-panel Cap이 1할 넘게 있다", own=f"MLB {S26}·{S27} RAW 모두 Dad Cap 모양뿐(자사 근거 없음)", action="참고 모델이 없어 물량 없이 후보로만 둠"),
    dict(key="나일론", claim="경쟁사 볼캡은 나일론 소재 비중이 MLB보다 크다", own=f"MLB {S27} RAW에는 나일론 모델이 없음", action="참고 모델 판매로 시험 상한을 계산해 결정에 올림"),
    dict(key="black", claim="시장 볼캡 컬러는 black이 가장 많다", own=f"MLB {S26} black 판매율은 한국·중국 평균보다 낮음", action="black은 늘리지 않고, 판매율이 높은 grey(한국)·navy(중국)를 유지"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} RAW 모델 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
    f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개, 제외 후보는 {b.n(CNT['cut'], '제외 후보 모델 수', 'calc.models27 (센 수)')}개입니다. "
    f"근거 없음 모델은 {S26}에 같은 칸 모델이 없는 Oldmoney·Wellness·Sportive × S Fit 모델입니다."), qty=_qty_v2(A))
rec_groups = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {b.n(CNT['judged'], f'판정한 {S27} RAW 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 "
                  f"한국 Street × S Fit과 중국 Street × N Fit 호조 칸 모델입니다. 호조 칸인데 RAW에 없는 칸은 PART 5에서 다시 넣을지 정합니다.")
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
col_rank = X.col_rank({"BRIM": "챙 길이", "PRICE_BAND": "가격대", "FIT_INFO1": "핏", "RA": "텍스처", "WASHED": "워싱", "SLOT1_NM": "그래픽 종류"})

# ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
# 방향 1: 호조 상품 새 컬러
gK = X.C["color"]["region"]["KOR"]["fam"].get("grey", {})
nC = X.C["color"]["region"]["CHN"]["fam"].get("navy", {})
b = Blk()
d1 = b.out(
    f"방향 1(호조 상품 새 컬러): {S26} 판매 1위 {nm(V1)}({V1['part_cd']})는 한국 기간 판매 {AP(b, 'UBC', V1P + '.regions.KOR.sale', f'{nm(V1)} · 한국 {S26} 기간 판매(pcs)')}pcs(모델 한 주당 {AP(b, 'UBC', V1P + '.regions.KOR.wk_avg', f'{nm(V1)} · 한국 주평균 기간 판매(pcs)', 'p')}pcs)로 Street × S Fit 호조 칸을 만든 모델인데 {S27} RAW에 없습니다. "
    f"같은 칸 {S27} RAW 확대 후보는 SURONG 투톤 로고 1개뿐입니다. {nm(V1)}를 {PLAN}에도 이어서 구성하고, 새 컬러는 {S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았던 "
    f"한국 grey({b.p(gK.get('st'), '한국 · grey 컬러 판매율(%)', 'calc.color.region.KOR.fam.grey.st')}%)와 중국 navy({b.p(nC.get('st'), '중국 · navy 컬러 판매율(%)', 'calc.color.region.CHN.fam.navy.st')}%)로 더합니다.")
# 방향 2: 시장엔 있는데 MLB에 없는 상품
b = Blk()
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): 경쟁사 볼캡의 {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%가 Five-panel Cap이고 "
      f"나일론 소재가 {GEV(b, 'mat', 'nylon_shell', '경쟁사', '경쟁사 나일론 비중(%)')}%인데, MLB {S27} RAW에는 둘 다 없습니다. 두 값 모두 경쟁사 한 출처에서만 10%를 넘어 시장 추가가 아니라 신호입니다. "
      f"Five-panel Cap은 참고할 MLB 판매 모델이 없어 물량을 계산하지 않고 후보로만 둡니다. ")
if ny_s and ny_s.get("ref"):
    t2 += (f"나일론은 {S26} MLB 나일론·폴리 소재 모델 {ny_s['ref']['name']}({ny_s['ref']['part']})의 판매로 시험 상한을 계산하면 "
           f"한국 {b.q(ny_s['trial']['KOR']['total'], '나일론 시험 상한 · 한국(pcs)', 'gap.acc_signal.nylon_shell.trial.KOR.total')}pcs, 중국 {b.q(ny_s['trial']['CHN']['total'], '나일론 시험 상한 · 중국(pcs)', 'gap.acc_signal.nylon_shell.trial.CHN.total')}pcs입니다. "
           f"다만 이 참고 모델의 {S26} 판매율은 {b.p(ny_s['ref']['st'], '참고 모델 판매율(%)', 'gap.acc_signal.nylon_shell.ref.st')}%로 낮아, 나일론은 시험으로만 넣을지 정합니다.")
d2 = b.out(t2)
# 방향 3: 호조 상품 업그레이드
b = Blk()
seg = []
for (ls, cell), regs in MISS.items():
    for r in regs:
        if (r, ls, cell) in pi:
            seg.append(f"{RG[r]} {ls} × {cell} {PR(b, r, ls, cell, 'vol', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs")
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} 호조 칸인데 {S27} RAW에 모델이 없는 칸이 {b.n(len(MISS), '호조인데 RAW에 없는 칸 수', 'calc.plan.acc.alloc.rows (센 수)')}개입니다. "
    + (f"Sportive × D Fit은 {S26} 판매 2위 {nm(SIG)}({SIG['part_cd']})가 만든 칸입니다. " if SIG else "")
    + (f"Oldmoney × S Fit은 {nm(OMS)}({OMS['part_cd']})가 중국에서 {AP(b, 'UBC', OMP + '.regions.CHN.weeks', f'{nm(OMS)} · 중국 판매 주수', 'n')}주 동안 모델 한 주당 {AP(b, 'UBC', OMP + '.regions.CHN.wk_avg', f'{nm(OMS)} · 중국 주평균 기간 판매(pcs)', 'p')}pcs를 판 칸입니다. " if OMS else "")
    + f"이 칸에 기존 호조 모델의 소재·패치를 바꾼 업그레이드 모델을 1개씩 다시 넣으면, 같은 계산식으로 칸 물량은 " + ", ".join(seg) + "입니다.")
# 물량 블록(지역)
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고보다 {A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}% {'적고' if A.AL['vs_stor_pct']['KOR'] < 0 else '많고'}, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고보다 {A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}% {'적습니다' if A.AL['vs_stor_pct']['CHN'] < 0 else '많습니다'}. "
    f"한국은 Street × D Fit 칸이 재고 주수 {A.AR(b, 'KOR', 'Street', 'D Fit', 'woc', '재고 주수(주)')}주로 목표 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주보다 길어 이 칸 물량이 줄었습니다.")

top_new = [
    b.out("") if False else None,
]
b = Blk()
miss_txt = "·".join(f"{k[0]} × {k[1]}" for k in MISS)
top_new = [
    b.out(f"{S26} 판매 1·2위 모델과 {miss_txt} 칸이 호조인데 {S27} RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개에는 이 칸들이 빠졌기 때문에, "
          f"{PLAN}는 RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 모두 유지하고 호조 상품 새 컬러·시장 신호 상품·호조 상품 업그레이드 3방향을 더합니다. "
          f"물량은 칸 계산식으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다."),
]
b = Blk()
top_new.append(b.out(f"한국 Street × S Fit 칸은 모델 한 주당 {AP(b, 'UBC', 'regions.KOR.cells[Street|S Fit].cy.wk_avg', '한국 · Street × S Fit · 모델 한 주당 기간 판매(pcs)', 'p')}pcs를 팔아 호조이고, 한국 Street × D Fit 칸 판매는 {S25} 같은 기간 {AP(b, 'UBC', 'regions.KOR.cells[Street|D Fit].ly_same.sale', '한국 · Street × D Fit · 25F 같은 기간 판매(pcs)')}pcs에서 {AP(b, 'UBC', 'regions.KOR.cells[Street|D Fit].cy.sale', '한국 · Street × D Fit · 26F 기간 판매(pcs)')}pcs로 줄어 부진이었기 때문에, "
                     f"{PLAN} 구성은 Street × S Fit·N Fit 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘리고, Street × D Fit 장식형 모델의 한국 물량은 칸 계산식대로 줄입니다."))
b = Blk()
top_new.append(b.out(f"한국 grey와 중국 navy는 {S26}·{S25} 모두 지역 평균보다 판매율(보조 지표)이 높았기 때문에, {PLAN} 새 컬러는 grey(한국 {b.p(gK.get('st'), '한국 · grey 컬러 판매율(%)', 'calc.color.region.KOR.fam.grey.st')}%)와 "
                     f"navy(중국 {b.p(nC.get('st'), '중국 · navy 컬러 판매율(%)', 'calc.color.region.CHN.fam.navy.st')}%)로 더합니다."))
b = Blk()
top_new.append(b.out(f"{S26} 기간 판매가 한국은 {S25} 같은 기간보다 {AP(b, 'UBC', 'regions.KOR.item.growth', '한국 · 25F 같은 기간 대비 기간 판매 증감(%)', 'a')}% {ud('UBC', 'regions.KOR.item.growth')}고 중국은 {AP(b, 'UBC', 'regions.CHN.item.growth', '중국 · 25F 같은 기간 대비 기간 판매 증감(%)', 'a')}% {ud('UBC', 'regions.CHN.item.growth')}았기 때문에, "
                     f"{PLAN} 물량은 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, 중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 계산했습니다."))
b = Blk()
top_new.append(b.out(f"경쟁사 볼캡의 {GEV(b, 'design', 'Five-panel Cap', '경쟁사', '경쟁사 Five-panel Cap 비중(%)')}%가 Five-panel Cap이지만 인스타·RED 게시물은 모두 Dad Cap이었기 때문에, "
                     f"Five-panel Cap은 {PLAN}에 물량 없이 후보로만 두고 Dad Cap 기본 모양을 유지합니다."))

p5 = [d1, d2, d3, reg_b, _Shoe.pool_block(A), A.init_compare(), X.p5_tail()]
gaps = [
    f"{S26}는 시즌 진행 중({WK} 기준)이라 기간 판매는 전주까지 값이고, {S25} 같은 기간과 비교했습니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.",
    f"{S27} RAW 모델은 모두 새 품번이라 스타일 이력이 없고, 같은 칸 등급으로 판정했습니다. {S27} 선발주가 아직 없어 {PLAN} 컬러 비중은 비교하지 못했습니다.",
    f"{S27} RAW에는 소재·그래픽·가격 칸이 대부분 비어 있어, 가격대·챙 길이 판정은 {S26} 판매 모델로만 했습니다.",
    "시장 소재·디자인 비교는 경쟁사·인스타·RED 라벨이고, MLB 소재는 상품 기획 자료의 소재 칸과 상품명으로 맞췄습니다. Five-panel Cap은 참고할 MLB 모델이 없어 물량을 계산하지 않았습니다.",
    "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다. 무신사 랭킹은 볼캡 전체 기준이라 언스트럭처·스트럭쳐가 섞여 있을 수 있습니다.",
]
b = Blk()
head_lines = [
    f"{S26} 판매 1·2위 모델과 호조 칸 {b.n(len(MISS), '호조인데 RAW에 없는 칸 수', 'calc.plan.acc.alloc.rows (센 수)')}개가 {S27} RAW에 빠졌기 때문에, {PLAN}는 RAW {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개를 유지하고 호조 상품을 다시 넣습니다.",
    f"· 구성 — Street × S Fit·N Fit 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 늘리고, 빠진 호조 칸은 업그레이드 모델로 다시 넣습니다.",
    f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    f"· 시장 — Five-panel Cap·나일론은 경쟁사 한 출처 신호라 후보와 시험 물량으로만 둡니다.",
]
headline = b.out("\n".join(head_lines))

b = Blk()
insight_so = {
    "I1": b.out(f"{PLAN}는 {S26} 판매가 몰린 Street × S Fit 호조 칸을 이어서 구성하고, 판매 1위 {nm(V1)}를 RAW에 다시 넣을지 PART 5에서 정합니다."),
    "I2": Blk().out(f"S Fit 칸은 {PLAN}에서 늘리고, 워싱 사양은 칸 등급과 함께 본발주 때 확인합니다."),
    "I3": (lambda bb: bb.out(f"Corduroy 모델은 {S27} RAW에 {bb.n(sum(1 for m in X.M if '코듀로이' in (m.get('name') or '')), f'{S27} RAW 코듀로이 모델 수', 'calc.models27 (상품명 센 수)')}개만 있어, 칸 계산식 물량 안에서 시험합니다."))(Blk()),
    "I4": Blk().out(f"빠진 Sportive × D Fit 칸은 업그레이드 모델 1개를 다시 넣는 안을 PART 5 결정에 올렸습니다."),
    "I5": Blk().out(f"{PLAN} 새 컬러는 한국 grey·중국 navy로 더하고, black은 늘리지 않습니다."),
    "I6": Blk().out(f"{S27} RAW에 가격이 입력되면 4만 원대 초반 모델 수를 다시 셉니다."),
}

out = dict(stem="UBC", title=f"UBC {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=_rules_v2(A), counts=CNT,
           decisions_extra=[
               dict(question=f"{S26} 판매 1위 {nm(V1)}를 {PLAN}에도 이어서 구성할까?", options=["이어서 구성하고 새 컬러를 더합니다", f"{S27} RAW 그대로 둡니다"],
                    recommend="이어서 구성하고 새 컬러를 더합니다", why=d1["text"]),
               dict(question=f"호조인데 {S27} RAW에 없는 칸에 업그레이드 모델을 다시 넣을까?", options=["칸마다 1개씩 다시 넣습니다", "넣지 않습니다"],
                    recommend="칸마다 1개씩 다시 넣습니다", why=d3["text"]),
               dict(question="경쟁사 신호(Five-panel Cap·나일론)를 시험할까?", options=["나일론만 시험 상한 안에서 넣습니다", "둘 다 후보로만 둡니다"],
                    recommend="둘 다 후보로만 둡니다", why=d2["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, out)
