"""12/22 새 판 용품 SOX_28S(양말) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
틀: scripts/ne_write_acc_lt.py(리드타임 미정 품목) → ne_write_acc.py(용품 공용) → ne_fw_lower.py(숫자·근거 도구). 이 파일은 analysis/new/SOX_28S.json 만 쓴다.
SOX_28S 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 칸 = 라이프스타일 × 길이(FIT_INFO1: Low·Mid·Crew·High·Knee·Fake Socks). 양말 리드타임은 사용자 미정 → 기타 ACC 기본값(calc lead_weeks)으로 계산하고 화면에 '미정, n주로 가정'.
- 27S 발주 15개는 모두 새 품번(26S 품번이 이어지지 않음) → 이어지는 품번 재고 차감이 없다. 그중 Wellness 8개·Daily × Crew 2개는 26S에 같은 칸이 없어 근거 없음 → 시험 상한.
- 12/22 용품 v2 판정(모델 주평균 기간 판매 + 재고 주수): 한국 Sportive × Crew 호조인데 27S 모델(변형 로고 크루 삭스 3족 세트 3ASOCS27N)은 중국만 발주(중국 칸 보통 → 확대 후보) → 방향 3에서 한국 발주 안을 결정에 올림.
  한국 Daily × Knee 는 보통(옛 판정 호조) → Knee 업그레이드 결정은 빼고, 리본 니삭스(한국 호조 모델) 디테일은 방향 2 Knee-high Socks 시험에 참고.
- 컬러는 두 해 모두 높은 '확실' 계열이 없다(중국 black·brown은 두 해 낮음) → 방향 1은 새 컬러를 정하지 않는다.
- 티몰 丰潮 API에 양말 분류가 없어 티몰 블록은 없다. 시장 디자인은 Knee-high Socks가 경쟁사·인스타·RED 세 출처 모두 10% 이상인데 27S 발주에 없다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SOX_28S python scripts/ne_write_SOX.py  →  analysis/new/SOX_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc_lt import AccLT, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims

A = AccLT("SOX_28S", "양말", "길이", "Low·Mid·Crew·High·Knee·Fake Socks")
X = A.X
S26, S25, S27, PLAN, SW, S26A = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A
CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
sn, scl = X.st_now, X.st_cl
GA = X.GA
CYD = X.CY
nm = lambda s: (s.get("prdt_nm") or "").strip()
TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
IN26 = set(CYD)
NEW27 = [m for m in X.M if m["code"] not in IN26]
nK = sum(1 for m in X.M if (m["ord_kor"] or 0) > 0)
nC = sum(1 for m in X.M if (m["ord_chn"] or 0) > 0)
WEL = [m for m in X.M if m["lifestyle"] == "Wellness"]
WEL_C = sum(m["ord_chn"] or 0 for m in WEL)
WEL_K = sum(m["ord_kor"] or 0 for m in WEL)
ROWS = A.rows
wel_vol = {r: sum(x["vol"] for x in ROWS if x["region"] == r and x["lifestyle"] == "Wellness") for r in ("KOR", "CHN")}
MISS = A.hojo_missing()
PROP = A.ACC.get("prop") or []
pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
FRILL, RUFFLE, RIBBON, BIGST = CYD.get("3ASOLB16N"), CYD.get("3ASOH026N"), CYD.get("3ASOKR163"), CYD.get("3ASOMS35N")
SPC = next((m for m in X.M if m["code"] == "3ASOCS27N"), None)   # 한국 호조 칸 Sportive × Crew 의 27S 모델(중국만 발주)
CO = X.C["color"]["region"]
bkC, brC = CO["CHN"]["fam"]["black"], CO["CHN"]["fam"]["brown"]
SURE_HI = [(r, f) for r in ("KOR", "CHN") for f, x in CO[r]["fam"].items() if x.get("verdict") == "확실" and x.get("dir") == "높음"]


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


def SUM(b, r, path, label, kind="p"):
    o = X.SUMM[r]
    for k in path.split("."):
        o = o[k]
    return getattr(b, kind)(o, f"{RG.get(r, '전체')} · {label}", f"pack.internal.summary.{r}.{path}")


def PR(b, reg, ls, cell, field, label, kind="q"):
    i = pi[(reg, ls, cell)]
    return getattr(b, kind)(PROP[i][field], f"{RG[reg]} · {ls} × {cell} · {label}", f"calc.plan.acc.prop.{i}.{field}")


GEV = lambda b, ax, v, src, lb: b.p(GA[ax][v]["mkt"].get(src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
# 12/22 용품 v2: 기간 판매 계산(accp) 값
CW = lambda b, reg, ls, cell, f, lb, kind="p": A.AP(b, f"regions.{reg}.cells[{ls}|{cell}].cy.{f}", f"{RG[reg]} · {ls} × {cell} · {lb}", kind)
SA = lambda b, code, reg, f, lb, kind="p": A.AP(b, f"styles[{code}].regions.{reg}.{f}", f"{RG[reg]} · {code} · {lb}", kind)
IT = lambda b, reg, path, lb, kind="p": A.AP(b, f"regions.{reg}.item.{path}", f"{RG[reg]} · {lb}", kind)
UD = lambda reg, a="많고", c="적고": a if A.accp_get(f"regions.{reg}.item.growth") >= 0 else c
G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
b = Blk()
p1_intro = b.out(
    f"{S26} 양말 기간 판매(3/1~8/30)는 한국 {IT(b, 'KOR', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 {S25} 같은 기간보다 {IT(b, 'KOR', 'growth', f'{S25} 같은 기간 대비 증감(%)', 'a')}% {UD('KOR')}, "
    f"중국 {IT(b, 'CHN', 'cy.sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 {IT(b, 'CHN', 'growth', f'{S25} 같은 기간 대비 증감(%)', 'a')}% {UD('CHN', '많습니다', '적습니다')}. "
    f"모델 한 주당 기간 판매는 한국 {IT(b, 'KOR', 'ly_same.wk_avg', f'{S25} 모델 한 주당 기간 판매(pcs)')}pcs에서 {IT(b, 'KOR', 'cy.wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs로, 중국 {IT(b, 'CHN', 'ly_same.wk_avg', f'{S25} 모델 한 주당 기간 판매(pcs)')}pcs에서 {IT(b, 'CHN', 'cy.wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs로 줄었습니다"
    f"(판매율 한국 {IT(b, 'KOR', 'cy.st', '판매율(%)')}%·중국 {IT(b, 'CHN', 'cy.st', '판매율(%)')}%, 보조). "
    f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개였고, {S27} 발주는 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 모델(한국 발주 {b.n(nK, f'한국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개, "
    f"중국 발주 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개)에 한국 {b.q(X.mv['KOR']['total27'], f'한국 {S27} 발주(pcs)', 'calc.plan.moves.KOR.total27')}pcs, 중국 {b.q(X.mv['CHN']['total27'], f'중국 {S27} 발주(pcs)', 'calc.plan.moves.CHN.total27')}pcs입니다. "
    f"{S27} 발주 모델 {b.n(len(NEW27), f'{S27} 발주 중 새 품번 수', 'calc.models27 (센 수)')}개는 모두 새 품번입니다. {S27} 발주는 확정된 결과로 보고, {S26} 판매와 시장 신호로 {PLAN} 가이드를 정합니다.")
p1_method = A.method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
fit_b = X.axis_block("FIT_INFO1", "길이", tag=f"길이 · {SW} 대비", top=6)
b = Blk()
cnt = A.ACC["counts"]
cells_b = b.out(
    f"{S26} 스타일 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
    f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. "
    f"Daily × Low 칸은 모델 한 주당 기간 판매가 한국 {CW(b, 'KOR', 'Daily', 'Low', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Daily', 'Low', 'woc', '재고 주수(주)')}주, "
    f"중국 {CW(b, 'CHN', 'Daily', 'Low', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·{CW(b, 'CHN', 'Daily', 'Low', 'woc', '재고 주수(주)')}주로 두 지역 모두 호조입니다. "
    f"Daily × Mid 칸은 중국에서 모델 한 주당 {CW(b, 'CHN', 'Daily', 'Mid', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'CHN', 'Daily', 'Mid', 'woc', '재고 주수(주)')}주로 호조인데, "
    f"한국에서는 모델 한 주당 {CW(b, 'KOR', 'Daily', 'Mid', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Daily', 'Mid', 'woc', '재고 주수(주)')}주로 부진입니다. "
    f"한국 Sportive × Crew 칸은 모델 한 주당 {CW(b, 'KOR', 'Sportive', 'Crew', 'wk_avg', '모델 한 주당 기간 판매(pcs)')}pcs·재고 주수 {CW(b, 'KOR', 'Sportive', 'Crew', 'woc', '재고 주수(주)')}주로 호조이고, "
    f"중국 Sportive × Crew 칸은 재고 주수 {CW(b, 'CHN', 'Sportive', 'Crew', 'woc', '재고 주수(주)')}주가 중국 가운데값보다 길어 보통입니다.",
    tag="칸 등급 · 호조·보통·부진")
b = Blk()
top4 = TOP[:4]
top_b = b.out(
    f"{S26} 판매 상위 4개는 " + ", ".join(f"{nm(s)}({s['part_cd']}, {s.get('labels', {}).get('lifestyle')} × {s.get('labels', {}).get('FIT_INFO1')}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in top4) +
    f"입니다. {nm(RUFFLE)}({RUFFLE['part_cd']})는 모델 주평균 기간 판매가 한국 {SA(b, '3ASOH026N', 'KOR', 'wk_avg', '모델 주평균 기간 판매(pcs)')}pcs·중국 {SA(b, '3ASOH026N', 'CHN', 'wk_avg', '모델 주평균 기간 판매(pcs)')}pcs로 두 지역 모두 호조였고, "
    f"시험 물량으로 낸 {nm(FRILL)}({FRILL['part_cd']})는 판매 수량이 한국 {SA(b, '3ASOLB16N', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 적어 보통입니다(한국 판매율 {SA(b, '3ASOLB16N', 'KOR', 'st', '판매율(%)')}%, 보조). "
    f"두 모델은 Thin 두께에 프릴·러플 디테일을 단 여성 디자인이고, {S27} 발주에는 같은 디테일의 러플 크루 삭스(3ASOCL17N)가 들어갔습니다.",
    tag=f"{S26} 판매 상위 모델")
singles = [x for x in (ls_b, fit_b, cells_b, top_b) if x]
gl = O["singles"]["GRAPHIC"]["Lettering"]
b = Blk()
singles.append(b.out(
    f"그래픽 Lettering 모델 {b.n(gl['ALL']['n'], f'Lettering · {S26} 모델 수', 'calc.own.singles.GRAPHIC.Lettering.ALL.n')}개는 {S26} 입고 대비 판매(판매율 {b.p(gl['ALL']['st'], f'Lettering · {S26} 판매율(%)', 'calc.own.singles.GRAPHIC.Lettering.ALL.st')}%)가 "
    f"전체 평균 {b.p(sn['ALL'], f'전체 · {S26} 마감 판매율(%)', 'pack.internal.summary.TTL.cy.st')}%보다 낮았고, {S25} 마감 때도 {b.p(gl['ALL']['ly_st'], f'Lettering · {S25} 마감 판매율(%)', 'calc.own.singles.GRAPHIC.Lettering.ALL.ly_st')}%로 "
    f"{S25} 평균 {b.p(scl['ALL'], f'전체 · {S25} 마감 판매율(%)', 'pack.internal.summary.TTL.ly_close.st')}%보다 낮아 두 해 모두 같은 결과입니다. "
    f"{S27} 발주에는 Lettering 모델이 {b.n(gl['ny_n'], f'Lettering · {S27} 발주 모델 수', 'calc.own.singles.GRAPHIC.Lettering.ny_n')}개 있습니다.",
    tag="그래픽 Lettering · 두 해 낮음"))
combos = X.combo_blocks()
effects = X.effect_blocks()
b = Blk()
miss_seg = []
for (ls, cell), regs in MISS.items():
    top = A.top_cell_style(ls, cell, 1)
    if top:
        miss_seg.append(f"{'·'.join(RG[r] for r in regs)} {ls} × {cell}({nm(top[0])} {ST(b, top[0], 'sale', f'{S26} 판매(pcs)', 'q')}pcs)")
cells_note = b.out(
    f"{S26} 호조 칸인데 {S27} 발주에 그 지역 모델이 없는 칸은 " + ", ".join(miss_seg) + "입니다. "
    f"{S27} 발주의 {SPC['name']}({SPC['code']})는 Sportive × Crew 칸 모델인데 중국에만 발주됐습니다. 중국 Sportive × Crew 칸은 보통이라 이 모델은 확대 후보로 판정했고, 한국 발주는 방향 3에서 결정에 올립니다. "
    f"반대로 {S27} 발주의 Wellness {b.n(len(WEL), f'{S27} 발주 Wellness 모델 수', 'calc.models27 (센 수)')}개는 {S26}에 같은 칸 모델이 없어 근거 없음으로 판정했습니다.")

# ── PART 2 시장 ──────────────────────────────────────────────────
mu, ig, rd, br = MK["musinsa"], MK["insta"], MK["red"]["season"], MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
p2 = []
b = Blk()
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
p2.append(dict(src="무신사", title="무신사 양말 랭킹은 Crew Socks가 3분의 2였고, 후기는 가격과 두께 이야기가 가장 많았습니다",
               saw=f"무신사 양말 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 Crew Socks {b.p(mu['design']['Crew Socks']['pct'], '무신사 Crew Socks 비중(%)', 'calc.market.musinsa.design.Crew Socks.pct')}%, "
                   f"Ankle Socks {b.p(mu['design']['Ankle Socks']['pct'], '무신사 Ankle Socks 비중(%)', 'calc.market.musinsa.design.Ankle Socks.pct')}%였습니다. "
                   f"후기 중 가성비·가격을 말한 후기가 {b.p(rv['가성비·가격']['mention_pct'], '가성비·가격 언급 비중(%)', 'calc.market.musinsa.reviews')}%, 두께·계절감이 {b.p(rv['두께·계절감']['mention_pct'], '두께·계절감 언급 비중(%)', 'calc.market.musinsa.reviews')}%였고, "
                   f"평점이 가장 낮은 주제는 {low_t['theme']}({b.p(low_t['avg_grade'], low_t['theme'] + ' 평균 평점', 'calc.market.musinsa.reviews')}점)이었습니다.",
               compare=f"MLB {S27} 발주 양말도 Crew Socks 모양이 가장 많아 무신사 주력 모양과 같습니다. 낮은 평점 후기는 첫 착용 때 올이 풀린다는 마감 불만이었습니다.",
               use=f"{PLAN} 양말 입고 검사에 올 풀림 마감 확인을 넣고, 상세 페이지에 두께(Thin·Medium)를 적습니다.",
               ev=list(b.ev), verdict={"Knee-high": "다름", "Crew": "같음", "white": "자료 없음"}))
b = Blk()
p2.append(dict(src="경쟁사", title="경쟁사 양말은 Crew Socks가 3분의 2였고, Knee-high Socks와 Ankle Socks가 각각 1할을 넘었습니다",
               saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 양말 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 Crew Socks {GEV(b, 'design', 'Crew Socks', '경쟁사', '경쟁사 Crew Socks 비중(%)')}%, "
                   f"Ankle Socks {GEV(b, 'design', 'Ankle Socks', '경쟁사', '경쟁사 Ankle Socks 비중(%)')}%, Knee-high Socks {GEV(b, 'design', 'Knee-high Socks', '경쟁사', '경쟁사 Knee-high Socks 비중(%)')}%였고, "
                   f"컬러는 white {GEV(b, 'color', 'white', '경쟁사', '경쟁사 white 비중(%)')}%, black {GEV(b, 'color', 'black', '경쟁사', '경쟁사 black 비중(%)')}%였습니다.",
               compare=f"MLB {S27} 발주 모델 중 Crew Socks 모양은 {G28(b, 'design', 'Crew Socks', f'MLB {S27} 발주 Crew Socks 비중(%)')}%이고, Knee-high Socks 모양은 {G28(b, 'design', 'Knee-high Socks', f'MLB {S27} 발주 Knee-high Socks 비중(%)')}%입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
               use=f"Knee-high Socks는 세 출처 모두 1할을 넘어 {PLAN}에 시장 추가 후보로 둡니다.",
               ev=list(b.ev), verdict={"Knee-high": "같음", "Crew": "같음", "white": "같음"}))
b = Blk()
p2.append(dict(src="인스타", title="인스타 착장 게시물의 양말은 Crew Socks가 절반이었고, Knee-high Socks와 Slouch Socks가 뒤를 이었습니다",
               saw=f"인스타 양말 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인 라벨은 "
                   f"Crew Socks {b.p(ig['design']['dist']['Crew Socks'], '인스타 Crew Socks 비중(%)', 'calc.market.insta.design.dist.Crew Socks')}%, Knee-high Socks {b.p(ig['design']['dist']['Knee-high Socks'], '인스타 Knee-high Socks 비중(%)', 'calc.market.insta.design.dist.Knee-high Socks')}%, "
                   f"Slouch Socks {b.p(ig['design']['dist']['Slouch Socks'], '인스타 Slouch Socks 비중(%)', 'calc.market.insta.design.dist.Slouch Socks')}%였습니다. 컬러는 white {GEV(b, 'color', 'white', '인스타', '인스타 white 비중(%)')}%, black {GEV(b, 'color', 'black', '인스타', '인스타 black 비중(%)')}%였습니다.",
               compare=f"MLB {S26} Slouch 모양인 스포티브 루즈핏 하이삭스(3ASOHB26N)는 재고 주수가 한국 {SA(b, '3ASOHB26N', 'KOR', 'woc', '재고 주수(주)')}주·중국 {SA(b, '3ASOHB26N', 'CHN', 'woc', '재고 주수(주)')}주로 길었고(한국 보통·중국 부진), 리본 디테일의 썸머 리본 니삭스(3ASOKR163)는 한국 기간 판매 {SA(b, '3ASOKR163', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs·재고 주수 {SA(b, '3ASOKR163', 'KOR', 'woc', '재고 주수(주)')}주로 한국 호조 모델이었습니다.",
               use=f"{PLAN} Knee 길이는 리본처럼 디테일이 있는 모델로 시험하고, Slouch 모양은 넣지 않습니다.",
               ev=list(b.ev), verdict={"Knee-high": "같음", "Crew": "같음", "white": "같음"}))
b = Blk()
p2.append(dict(src="RED", title="RED 양말 게시물은 Crew Socks와 Knee-high Socks가 대부분이었고, 컬러는 white가 7할이었습니다",
               saw=f"샤오홍슈(RED) {S26} 기간 양말 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
                   f"디자인은 Crew Socks {b.p(rd['design']['dist']['Crew Socks'], 'RED Crew Socks 비중(%)', 'calc.market.red.season.design.dist.Crew Socks')}%, Knee-high Socks {b.p(rd['design']['dist']['Knee-high Socks'], 'RED Knee-high Socks 비중(%)', 'calc.market.red.season.design.dist.Knee-high Socks')}%였고, "
                   f"컬러는 white {b.p(rd['color']['dist']['white'], 'RED white 비중(%)', 'calc.market.red.season.color.dist.white')}%, grey {b.p(rd['color']['dist']['grey'], 'RED grey 비중(%)', 'calc.market.red.season.color.dist.grey')}%였습니다.",
               compare=f"RED 게시물은 {S26} 판매 기간 끝(8월)에만 모여 있어 수가 적습니다. MLB {S26} 중국 Daily × Mid 칸은 기간 판매 {CW(b, 'CHN', 'Daily', 'Mid', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 중국 판매 1위 칸이고, 재고 주수 {CW(b, 'CHN', 'Daily', 'Mid', 'woc', '재고 주수(주)')}주로 중국 칸 중 가장 짧았습니다.",
               use=f"중국 {PLAN}은 white 비중을 {S27} 발주 수준으로 두고, Knee-high Socks 시험은 중국에도 같이 넣습니다.",
               ev=list(b.ev), verdict={"Knee-high": "같음", "Crew": "같음", "white": "같음"}))

claims = grade_claims([
    dict(key="Knee-high", claim="시장 양말에는 MLB 27S 발주에 없는 Knee-high Socks가 1~3할 있다", own=f"MLB {S26} 썸머 리본 니삭스는 한국 호조 모델이었지만 {S27} 발주에는 Knee 길이 모델이 없음", action="시장 추가 1개를 시험 상한 안에서 넣고, 리본 디테일을 시험 모델에 참고함"),
    dict(key="Crew", claim="시장 양말의 주력 모양은 Crew Socks다", own=f"MLB {S27} 발주도 Crew Socks 모양이 가장 많음", action="Crew Socks 모양을 유지"),
    dict(key="white", claim="시장 양말 컬러는 white가 가장 많다", own=f"MLB {S26} white 컬러 판매는 한국·중국 평균과 차이가 없음(두 해 확인 안 됨)", action=f"white 비중은 {S27} 발주 수준으로 두고 늘리지 않음"),
], p2)

# ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
b = Blk()
p4 = dict(intro=b.out(
    f"{S27} 발주 모델 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
    f"근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개이고, 제외 후보는 없습니다. "
    f"근거 없음 모델은 {S26}에 같은 칸 모델이 없던 Wellness와 Daily × Crew 모델입니다."), qty=A.qty_block())
rec_groups = A.rec_groups()
b = Blk()
rec_intro = b.out(f"{PLAN}에 추천하는 모델은 {S27} 발주 모델 {b.n(CNT['judged'], f'판정한 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개 전부입니다. 제외 후보가 없고, 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 "
                  f"중국 호조인 Daily × Mid·Low·High·Fake Socks 칸과 한국 호조인 Sportive × Crew 칸 모델입니다.")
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
    f"중국 black·brown 컬러는 판매율(black {b.p(bkC['st'], '중국 · black 컬러 판매율(%)', 'calc.color.region.CHN.fam.black.st')}%, brown {b.p(brC['st'], '중국 · brown 컬러 판매율(%)', 'calc.color.region.CHN.fam.brown.st')}%)이 "
    f"두 해 모두 중국 평균 {b.p(CO['CHN']['avg'], '중국 · 컬러 단위 평균 판매율(%)', 'calc.color.region.CHN.avg')}%보다 낮아 늘리지 않습니다. "
    f"호조 상품인 {nm(FRILL)}({FRILL['part_cd']})와 {nm(RUFFLE)}({RUFFLE['part_cd']})는 {S27} 러플 크루 삭스(3ASOCL17N)로 디테일이 이어지므로, 이 모델의 컬러는 {S27} 기간 판매를 보고 정합니다.")
b = Blk()
segs, aev = X.adds_text()
kh = next((a for a in X.ADDS if (a.get("spec") or {}).get("design") == "Knee-high Socks"), None)
t2 = (f"방향 2(시장에 있는데 MLB에 없는 상품): Knee-high Socks는 경쟁사 {GEV(b, 'design', 'Knee-high Socks', '경쟁사', '경쟁사 Knee-high Socks 비중(%)')}%, 인스타 {GEV(b, 'design', 'Knee-high Socks', '인스타', '인스타 Knee-high Socks 비중(%)')}%, "
      f"RED {GEV(b, 'design', 'Knee-high Socks', 'RED', 'RED Knee-high Socks 비중(%)')}%인데 MLB {S27} 발주에는 없습니다. "
      f"Street·Outdoor 라이프스타일은 {S27} 발주에 양말 모델이 없어 시장의 Crew Socks가 그대로 빈칸으로 잡혔습니다. "
      f"시장 추가 모델과 시험 상한은 " + ", ".join(segs) + "입니다. 시험 상한은 같은 라이프스타일 {S26} 참고 모델의 판매 ÷ 판매 주수 × 리드타임 주수입니다.")
d2 = dict(text=t2, ev=list(b.ev) + aev)
b = Blk()
seg3 = []
for (ls, cell), regs in MISS.items():
    for r in regs:
        if (r, ls, cell) in pi:
            seg3.append(f"{RG[r]} {ls} × {cell} {PR(b, r, ls, cell, 'vol', '모델 1개 다시 넣을 때 칸 물량(pcs)')}pcs")
d3 = b.out(
    f"방향 3(호조 상품 업그레이드): {S26} 호조 칸인데 {S27} 발주에 그 지역 모델이 없는 칸이 {b.n(len(MISS), '호조인데 발주에 없는 칸 수', 'calc.plan.acc.alloc.rows (센 수)')}개(한국 Sportive × Crew)입니다. "
    f"이 칸의 {nm(BIGST)}({BIGST['part_cd']})는 한국 기간 판매 {SA(b, '3ASOMS35N', 'KOR', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs, 모델 주평균 {SA(b, '3ASOMS35N', 'KOR', 'wk_avg', '모델 주평균 기간 판매(pcs)')}pcs로 한국 호조였습니다. "
    f"{S27} 발주의 {SPC['name']}({SPC['code']})는 같은 칸 모델인데 중국에만 발주됐으므로, 이 모델을 한국에도 넣는 안을 결정에 올립니다. "
    f"같은 칸 계산식으로 모델 1개를 넣을 때 칸 물량은 " + ", ".join(seg3) + "입니다. "
    f"한국 Daily × Knee 칸은 보통이라 업그레이드 대상에서 뺐고, 한국 호조 모델인 {nm(RIBBON)}({RIBBON['part_cd']})의 리본 디테일은 방향 2의 Knee-high Socks 시험 모델에 참고합니다.")
b = Blk()
reg_b = b.out(
    f"{PLAN} 물량 계산 결과는 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs로 {S26} 한국 입고와 비교한 증감이 {'+' if A.AL['vs_stor_pct']['KOR'] >= 0 else '−'}{A.AT(b, 'vs_stor_pct', 'KOR', f'{S26} 입고 대비(%)', 'a')}%이고, "
    f"중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 {S26} 중국 입고와 비교한 증감이 {'+' if A.AL['vs_stor_pct']['CHN'] >= 0 else '−'}{A.AT(b, 'vs_stor_pct', 'CHN', f'{S26} 입고 대비(%)', 'a')}%입니다. "
    f"한국 Sportive × Crew 칸은 {S27} 한국 발주 모델이 없어 칸 물량이 계산되지 않았고, 방향 3에서 한국에도 넣으면 {PR(b, 'KOR', 'Sportive', 'Crew', 'vol', '모델 1개 넣을 때 칸 물량(pcs)')}pcs가 더해집니다. "
    f"{S27} 발주 Wellness {b.n(len(WEL), f'{S27} 발주 Wellness 모델 수', 'calc.models27 (센 수)')}개는 판매 이력이 없어, {S27} 중국 발주 {b.q(WEL_C, f'중국 {S27} 발주 Wellness 합계(pcs)', 'calc.models27 (ord_chn 합)')}pcs와 달리 "
    f"{PLAN} 중국 물량은 양말 합계 안에서 모델당 평균 물량 비중으로 나눈 {b.q(wel_vol['CHN'], f'중국 · Wellness 칸 물량 합(pcs)', 'calc.plan.acc.alloc.rows (Wellness vol 합)')}pcs를 넣었습니다.")

b = Blk()
top_new = [b.out(
    f"{S26} 한국 호조 칸 Sportive × Crew의 {S27} 모델({SPC['name']})이 중국에만 발주됐기 때문에, {PLAN}는 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 모두 유지하고 "
    f"이 모델을 한국에도 넣는 안을 결정에 올리며, Knee-high Socks를 시장 추가로 시험합니다. 물량은 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.")]
b = Blk()
top_new.append(b.out(
    f"중국 Daily × Mid 칸이 기간 판매 {CW(b, 'CHN', 'Daily', 'Mid', 'sale', f'{S26} 기간 판매(pcs)', 'q')}pcs로 중국 판매 1위이고 재고 주수 {CW(b, 'CHN', 'Daily', 'Mid', 'woc', '재고 주수(주)')}주로 호조이기 때문에, {PLAN} 중국 물량은 Daily × Mid 칸에 "
    f"{A.AR(b, 'CHN', 'Daily', 'Mid', 'vol', f'{PLAN} 칸 물량(pcs)', 'q')}pcs를 싣고, 같은 칸의 데일리 미드 나노 삭스(3ASOMN17N) 등 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘립니다."))
b = Blk()
top_new.append(b.out(
    f"{S27} 발주 Wellness {b.n(len(WEL), f'{S27} 발주 Wellness 모델 수', 'calc.models27 (센 수)')}개는 {S26}에 같은 칸 판매가 없기 때문에, {PLAN} Wellness 물량은 양말 합계 안에서 모델당 평균 물량 비중으로 나눈 몫(한국 {b.q(wel_vol['KOR'], '한국 · Wellness 칸 물량 합(pcs)', 'calc.plan.acc.alloc.rows (Wellness vol 합)')}pcs, "
    f"중국 {b.q(wel_vol['CHN'], '중국 · Wellness 칸 물량 합(pcs)', 'calc.plan.acc.alloc.rows (Wellness vol 합)')}pcs)로 넣고 {S27} 기간 판매를 본 뒤 리오더합니다."))
b = Blk()
top_new.append(b.out(
    f"두 해 모두 평균보다 잘 팔린 컬러 계열(판매율 기준)이 없고 중국 black·brown은 두 해 모두 중국 평균보다 낮았기 때문에, {PLAN} 컬러는 새로 더하지 않고 중국 black·brown을 늘리지 않습니다."))
b = Blk()
top_new.append(b.out(
    f"Knee-high Socks가 경쟁사 {GEV(b, 'design', 'Knee-high Socks', '경쟁사', '경쟁사 Knee-high Socks 비중(%)')}%·RED {GEV(b, 'design', 'Knee-high Socks', 'RED', 'RED Knee-high Socks 비중(%)')}%인데 MLB {S27} 발주에 없기 때문에, "
    f"{PLAN}에 Knee-high Socks {b.n(kh['n'], 'Knee-high Socks 시장 추가 모델 수', 'gap.adds (Knee-high Socks n)')}개를 시험 상한 안에서 추가해 테스트해 봅니다."))

p5 = [d1, d2, d3, reg_b, A.trial_block(), A.init_compare(), X.p5_tail()]
b = Blk()
gaps = [
    f"양말 생산 리드타임은 아직 정하지 않았습니다. 목표 재고 주수는 기타 ACC 기본값({A.lead_txt(b)})으로 계산했고, 리드타임이 정해지면 다시 계산합니다.",
    f"{S27} 판매는 2월 이후에 시작해, {S27} 발주 모델의 판매 결과는 아직 없습니다. {PLAN} 가이드는 {S26} 판매와 {S27} 발주 구성으로만 정했습니다.",
    f"{S27} 발주 모델은 모두 새 품번이라 같은 칸 등급으로 판정했습니다. 판매 시즌에 없던 칸(Wellness·Daily × Crew)은 근거 없음입니다.",
    "티몰 丰潮 API에는 양말 분류가 없어 중국 시장은 RED 게시물로만 봤습니다. RED 게시물은 판매 기간 중 8월에만 있어 수가 적습니다.",
    "MLB 양말 라벨에는 조직(골지·평편) 칸이 없어 시장 소재와는 비교하지 않았고, 디자인은 길이 칸으로 시장 라벨에 맞췄습니다.",
    "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
]
gaps_ev = b.ev
b = Blk()
head_lines = [
    f"{S26} 한국 호조 칸 Sportive × Crew의 {S27} 모델이 중국에만 발주됐기 때문에, {PLAN}는 {S27} 발주 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개를 유지하고 이 크루 삭스를 한국에도 넣는 안을 결정에 올립니다.",
    f"· 구성 — 호조 칸 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 늘리고, 판매 이력이 없는 Wellness {b.n(len(WEL), f'{S27} 발주 Wellness 모델 수', 'calc.models27 (센 수)')}개는 양말 모델당 평균 물량으로 넣습니다.",
    f"· 물량 — 칸 계산식({A.lead_txt(b)})으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.",
    "· 시장 — 세 출처 모두 10%를 넘은 Knee-high Socks를 시험으로 추가합니다.",
]
headline = b.out("\n".join(head_lines))

insight_so = {
    "I1": Blk().out(f"{PLAN}는 프릴·러플 디테일을 {S27} 러플 크루 삭스로 잇고, 컬러는 {S27} 기간 판매를 보고 정합니다."),
    "I2": Blk().out(f"Daily × Mid는 중국 호조 칸이라 {PLAN} 중국 물량을 칸 계산식대로 싣고, 한국은 늘리지 않습니다."),
    "I3": Blk().out(f"중국 Daily × Mid 확대 후보는 {PLAN} 칸 계산식 물량 안에서 먼저 늘립니다."),
    "I4": Blk().out("썸머 시스루 하이삭스(3ASOHB263)는 한국 재고 주수가 길어 부진이라 늘리지 않고, 시스루는 시장 모양을 확인한 뒤 다시 봅니다."),
    "I5": Blk().out(f"기본 흰 Crew Socks는 늘리지 않고, 디테일이 있는 {S27} Crew 모델을 유지합니다."),
    "I7": Blk().out(f"{PLAN} 물량은 입고 감소를 그대로 잇지 않고 칸 계산식으로 다시 정했습니다."),
    "I8": Blk().out(f"{S27} 발주는 모두 새 품번이라 {PLAN} 물량에서 뺄 이어지는 품번 재고가 없습니다."),
    "I9": Blk().out(f"Knee 길이는 시장 추가 Knee-high Socks 시험 모델에 리본 디테일을 참고해 넣습니다."),
}

out = dict(stem="SOX_28S", title=f"SOX_28S {PLAN} — {S26} 판매와 {S27} 발주(결과)로 본 {PLAN} 가이드", as_of=X.SN.sales_week, top1_label="구성",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=A.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"한국 호조 칸 Sportive × Crew에 {SPC['name']}({SPC['code']})를 한국에도 넣을까?", options=["한국에도 1개 모델로 넣습니다", f"{S27} 발주처럼 중국에만 둡니다"],
                    recommend="한국에도 1개 모델로 넣습니다", why=d3["text"]),
               dict(question="Knee-high Socks를 시장 추가로 시험할까?", options=["시험 상한 안에서 1개 넣습니다", "넣지 않습니다"],
                    recommend="시험 상한 안에서 1개 넣습니다", why=d2["text"]),
               dict(question=f"양말 리드타임(목표 재고 주수)을 몇 주로 할까?", options=[f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", "실제 리드타임 주수로 다시 계산합니다"],
                    recommend=f"리드타임이 정해질 때까지 {A.lead}주 가정으로 계산합니다", why=gaps[0]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=[])
run(A, out)
