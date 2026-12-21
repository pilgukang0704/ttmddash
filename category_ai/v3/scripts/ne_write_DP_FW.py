"""12/21 새 판 DP(데님 팬츠) FW 원고 — ne_write_PT_FW.py와 같은 틀. 공용 도구는 scripts/ne_fw_lower.py.
28S 원고 생성기(ne_write_DP.py → DP_28S)와 따로 돈다. 이 파일은 analysis/new/DP.json 만 쓴다.
DP 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 27F 선발주 0개. 27F RAW 31개 중 Twill 22개는 '유지(판단 보류)'(Twill: 26F 낮음 · 25F 마감 평균과 같음 = 엇갈림), 나머지 9개는 '근거 없음'.
- 두 해 모두 높은 라벨값·조합이 없어 확대 후보와 추천 묶음이 없다.
- 핏 Wide는 26F·25F 같은 주 모두 평균보다 낮은데 27F RAW에서 4개 → 8개. Curved Wide는 두 해 높음.
- 26F 판매의 대부분이 중국. 시장은 레귤러 핏(Straight) 비중이 MLB보다 크다 → 시장 추가 Straight 6개.
- 옛 FW 원고(analysis/DP.json) AI 판단 카드 id I1~I6.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=DP python scripts/ne_write_DP_FW.py  →  analysis/new/DP.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_fw_lower import Ctx, f1, n0, md, disp, grade_claims, finalize, RN_

X = Ctx("DP", "데님 팬츠")
E, R, AX, AXR, AXE, CE = X.E, X.R, X.AX, X.AXR, X.AXE, X.CE
S26, S25, S27, PLAN, BORD, SW, S26A, CHK, WK = X.S26, X.S25, X.S27, X.PLAN, X.BORD, X.SW, X.S26A, X.CHK, X.WK
O, MK, G, CNT = X.O, X.MK, X.G, X.CNT
sn, sw, sc, yoy = X.st_now, X.st_sw, X.st_cl, X.yoy
GA, GM, GE, G28 = X.GA, X.GM, X.GE, X.G28

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = X.p1_intro("그래픽, 조직, 원사 굵기, 워싱 컬러, 혼용")
p1_method = X.p1_method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
LSR = {r["value"]: r for r in X.rows("lifestyle")}
FIT = {r["value"]: r for r in X.rows("FIT_INFO1")}
cw, wd, mw = FIT["Curved Wide"], FIT["Wide"], FIT["Mega Wide"]
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=5,
                     extra=(f"Wide 모델 {wd['cy_n']}개의 판매율은 {SW}에도 {f1(wd['ly_sw_st'])}%로 평균 {f1(sw['ALL'])}%보다 낮았는데, {S27} RAW에서는 {wd['ny_n']}개로 늘었습니다.",
                            AXE("FIT_INFO1", "Wide", "cy_n", "ly_sw_st", "ny_n") + [X.sw_ev[0]]))
twill = X.single_sure("WEAVE", "Twill")
logo = X.single_sure("GRAPHIC", "Small & Medium Logo")
if logo:
    logo["text"] = logo["text"].replace(f"{S27} RAW에는 그래픽 Small & Medium Logo 모델이 0개 있습니다.",
                                        f"{S27} RAW는 그래픽 칸이 아직 비어 있어 이 그래픽의 모델 수를 셀 수 없습니다.")
slub = O["singles"]["WEAVE"]["Slub"]["ALL"]
slub_b = dict(tag="조직 Slub · 26F 높음",
              text=f"조직 Slub 모델 {slub['n']}개의 판매율은 {S26A} {f1(slub['st'])}%로 전체 평균 {f1(sn['ALL'])}%보다 높았지만, 입고가 가장 많은 모델을 빼면 {f1(slub['ex_top_st'])}%로 평균보다 낮아 판정에서는 '차이 없음'입니다. "
                   f"{S27} RAW에는 Slub 모델이 {O['singles']['WEAVE']['Slub']['ny_n']}개 있습니다.",
              ev=[X.SR("WEAVE", "Slub", "ALL", "n", f"{S26} 모델 수"), X.SR("WEAVE", "Slub", "ALL", "st", f"{S26} 판매율"), X.now_ev[0],
                  X.SR("WEAVE", "Slub", "ALL", "ex_top_st", "입고 1위 뺀 판매율"), R("own.singles.WEAVE.Slub.ny_n", f"Slub · {S27} RAW 모델 수")])
singles = [b for b in (ls_b, fit_b, twill, logo, slub_b) if b]
combos = X.combo_blocks()
effects = X.effect_blocks()
cells_note = X.cells_note()

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]
TK = tm["kw"]
tkn = lambda k: next(kk for kk in TK if kk.startswith(k))
tk = lambda k: TK[tkn(k)]
TE = lambda k, f, lb: E(tk(k)[f], f"티몰 {tkn(k)} · {lb}", f"calc.market.tmall.kw.{tkn(k)}.{f}")
mu = MK["musinsa"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
reg, ovr = GA["fit"]["레귤러"], GA["fit"]["여유(세미오버+)"]
iwin = X.iwin
BK = {k: v for k, v in br["kw"].items()}
bkn = lambda k: next(kk for kk in BK if kk.startswith(k))

p2 = [
    dict(src="티몰", title="티몰 데님 팬츠는 워싱 상품이 3할 가까이 됐고, 기모·스트레치 상품의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 데님 팬츠 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품 수로는 워싱(水洗·做旧) 상품이 {f1(tk('워싱')['n_pct'])}%, 여유 핏(宽松) 상품이 {f1(tk('Over')['n_pct'])}%, 슬림(修身) 상품이 {f1(tk('Slim')['n_pct'])}%, 기모(加绒) 상품이 {f1(tk('기모')['n_pct'])}%였습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 기모 {tk('기모')['per_vs_all']}, 스트레치(弹力) {tk('Stretch')['per_vs_all']}, 워싱 {tk('워싱')['per_vs_all']}, 슬림 {tk('Slim')['per_vs_all']}, 여유 핏 {tk('Over')['per_vs_all']}이었습니다.",
         compare=f"MLB {S26} 판매의 대부분은 중국이고, 중국 판매율은 {f1(sn['CHN'])}%로 {SW} {f1(sw['CHN'])}%보다 높았습니다. 티몰에서 여유 핏 상품의 상품당 판매량이 평균보다 적은 결과는 MLB 기본 구성이 여유 핏 중심인 것과 다릅니다.",
         use=f"{PLAN} 중국 본발주에서 기모 모델 물량은 {CHK} 중국 판매율로 정하고, 여유 핏이 아닌 Straight 모델은 시장 추가 시험 물량으로 확인합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "n_pct", "상품 수 비중(%)") for k in ("워싱", "Over", "Slim", "기모")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("기모", "Stretch", "워싱", "Slim", "Over")] + [X.now_ev[2], X.sw_ev[2]],
         imgs=[x for k in ("워싱", "기모") for x in tk(k)["top"][:2]], verdict={"레귤러": "같음", "워싱": "같음"}),
    dict(src="무신사 후기", title="무신사 데님 팬츠 후기는 핏·사이즈 이야기가 3분의 2를 넘었습니다",
         saw=f"무신사 데님 팬츠 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})의 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%, "
             f"색상이 {f1(rv['색상']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"핏·사이즈 후기 비중이 큰 결과는 데님 팬츠에서 핏이 구매를 가르는 조건이라는 뜻입니다. MLB {S27} RAW는 Curved Wide·Mega Wide·Wide 같은 여유 핏이 대부분입니다.",
         use=f"{PLAN} 품평에서 Wide 계열 모델의 허리·밑위 실측을 확인합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.n_reviews", "후기 수")] +
            [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "기장")] + [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"레귤러": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 데님 팬츠는 레귤러 핏이 3할을 넘었고, 워싱 상품이 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 팬츠 상품 {n0(br['n'])}개에서 핏은 여유 {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%, 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 슬림 {f1(GM('fit', '슬림', '경쟁사'))}%였고, "
             f"기장은 롱(무릎 아래)이 {f1(GM('len', '롱(무릎+)', '경쟁사'))}%였습니다. 상품명에 워싱이 들어간 상품은 {f1(BK[bkn('워싱')]['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성은 여유 핏이 {f1(ovr['mlb28'])}%, 레귤러 핏이 {f1(reg['mlb28'])}%로 경쟁사보다 여유 핏에 몰려 있습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN}에는 레귤러 핏 Straight 모델을 시장 추가 시험 물량으로 더합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"),
             GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"),
             GE("len", "롱(무릎+)", "경쟁사", "경쟁사 롱 기장 비중(%)"), E(BK[bkn("워싱")]["pct"], "경쟁사 워싱 상품 비중(%)", f"calc.market.brands.kw.{bkn('워싱')}.pct"),
             G28("fit", "여유(세미오버+)", "MLB 여유 핏 비중(%)"), G28("fit", "레귤러", "MLB 레귤러 핏 비중(%)")],
         verdict={"레귤러": "같음", "워싱": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 데님 팬츠는 여유 핏이 4분의 3이었고, 레귤러 핏은 1할 남짓이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 여유 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, "
             f"슬림 핏은 {f1(ig['fit']['dist']['슬림'])}%, 레귤러 핏은 {f1(ig['fit']['dist']['레귤러'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 여유 핏 비중은 MLB {PLAN} 기본 구성의 여유 핏 중심과 같은 방향이고, 레귤러 핏 비중은 MLB 기본 구성의 레귤러 핏 비중({f1(reg['mlb28'])}%)보다 큽니다.",
         use=f"{PLAN} 기본 구성의 여유 핏은 유지하고, 레귤러 핏은 시장 추가 모델로만 시험합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"),
             G28("fit", "레귤러", "MLB 레귤러 핏 비중(%)")],
         verdict={"레귤러": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 여유 핏이 가장 많았고, 레귤러 핏이 4분의 1이었으며, 컬러는 blue가 3분의 2였습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 핏은 여유 {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, "
             f"슬림 {f1(rd['fit']['dist']['슬림'])}%였습니다. 컬러는 blue {f1(rd['color']['dist']['blue'])}%, navy {f1(rd['color']['dist']['navy'])}%, black {f1(rd['color']['dist']['black'])}%였고, 기장은 롱(무릎 아래)이 {f1(rd['len']['dist']['롱(무릎+)'])}%였습니다.",
         compare=f"RED 레귤러 핏 비중은 MLB {PLAN} 기본 구성의 레귤러 핏 비중({f1(reg['mlb28'])}%)보다 큽니다. 중국 MLB {S26} 데님 판매는 navy 계열 비중이 가장 컸습니다.",
         use=f"중국 {PLAN} 시장 추가 Straight 모델은 시험 물량 상한 안에서만 넣습니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.fit.dist.{k}", f"RED {k} 핏 비중(%)") for k in ("여유(세미오버+)", "레귤러", "슬림")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("blue", "navy", "black")] +
            [R("market.red.season.len.dist.롱(무릎+)", "RED 롱 기장 비중(%)"), G28("fit", "레귤러", "MLB 레귤러 핏 비중(%)")],
         verdict={"레귤러": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = grade_claims([
    dict(key="레귤러", claim="시장 데님 팬츠는 레귤러 핏(Straight) 비중이 MLB보다 크다", own=f"{S26} MLB 레귤러 핏 모델 없음(자사 근거 없음), 여유 핏 모델 {ovr['sale26']['n']}개 판매율 {f1(ovr['sale26']['st'])}%",
         action="여유 핏 기본 구성은 유지하고, Straight 핏은 시장 추가 모델로만 시험"),
    dict(key="워싱", claim="시장 데님 팬츠는 워싱 상품이 많다", own=f"MLB {S27} RAW는 워싱 칸이 비어 있어 비교할 수 없음", action="품평에서 워싱 강도를 확인"),
], p2)

# ── PART 4 구성 · 컬러 · 칸별 순위 ─────────────────────────────────
P4 = X.p4()
rec_groups = X.rec_groups()
tw = O["singles"]["WEAVE"]["Twill"]
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개 전부입니다. 두 해 모두 판매율이 높거나 낮은 라벨값·조합이 없어 확대 후보와 제외 후보가 없습니다. "
                      f"조직 Twill 모델 {CNT['hold']}개는 {S26} 판매율이 평균보다 낮았지만 {S25} 마감은 평균과 같아 '유지(판단 보류)'이고, 나머지 {CNT['nob']}개는 판매 근거가 없는 '근거 없음'입니다. "
                      f"아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
                 ev=CE("judged", "hold", "nob"))
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
nK, nC = X.MX("KOR", "navy")[1], X.MX("CHN", "navy")[1]
top_color = dict(text=f"{S26} 데님 팬츠 컬러 계열 중 지역 평균과 판매율 차이가 확실한 계열이 없었기 때문에, {PLAN} 컬러는 RED 게시물 비중으로 바꾸지 않고 "
                      f"{S26} navy 판매 비중(한국 {f1(nK['sale_pct'])}%, 중국 {f1(nC['sale_pct'])}%)을 기준으로 본발주 때 정합니다.",
                 ev=[X.MR("KOR", "navy", "sale_pct", f"{S26} 판매 비중(%)"), X.MR("CHN", "navy", "sale_pct", f"{S26} 판매 비중(%)")])
col_rank = X.col_rank({"GRAPHIC": "그래픽", "WEAVE": "조직", "DENIER_YARN": "원사 굵기", "SLOT2_NM": "워싱 컬러", "SLOT1_NM": "혼용"})

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
twa = tw["ALL"]
top_new = [
    dict(text=f"{S27} RAW 데님 팬츠 {CNT['n27']}개 중 {CNT['hold']}개가 조직 Twill인데, Twill 모델의 판매율은 {S26A} {f1(twa['st'])}%로 평균 {f1(sn['ALL'])}%보다 낮았지만 {S25} 마감은 {f1(twa['ly_st'])}%로 평균과 같았기 때문에, "
              f"{PLAN}는 {S27} RAW 모델을 모두 추천하고 Twill 모델의 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. "
              f"라이프스타일별 판매율은 " + ", ".join(f"{v} {f1(LSR[v]['cy_st'])}%({SW} {f1(LSR[v]['ly_sw_st'])}%)" for v in up_ls + dn_ls) + "였습니다.",
         ev=CE("n27", "hold") + [X.SR("WEAVE", "Twill", "ALL", "st", f"{S26} 판매율"), X.now_ev[0], X.SR("WEAVE", "Twill", "ALL", "ly_st", f"{S25} 마감 판매율")] +
            [x for v in up_ls + dn_ls for x in AXE("lifestyle", v, "cy_st", "ly_sw_st")]),
    dict(text=f"핏 Wide 모델은 {S26} 판매율이 {f1(wd['cy_st'])}%, {SW} {f1(wd['ly_sw_st'])}%로 두 해 모두 평균보다 낮았는데 {S27} RAW에서 {wd['cy_n']}개에서 {wd['ny_n']}개로 늘었기 때문에, "
              f"Wide 모델의 본발주 물량은 Curved Wide({S26} {f1(cw['cy_st'])}%, {SW} {f1(cw['ly_sw_st'])}%)보다 작게 시작하고 {CHK} 판매율로 정합니다.",
         ev=AXE("FIT_INFO1", "Wide", "cy_st", "ly_sw_st", "cy_n", "ny_n") + AXE("FIT_INFO1", "Curved Wide", "cy_st", "ly_sw_st")),
    dict(text=f"{S26} 중국 판매율이 {f1(sn['CHN'])}%로 {SW} {f1(sw['CHN'])}%보다 높고 한국도 {f1(sn['KOR'])}%로 {SW} {f1(sw['KOR'])}%보다 높았기 때문에, "
              f"{PLAN} 본발주는 {S26} 발주(한국 {n0(X.ordq['KOR'])}pcs, 중국 {n0(X.ordq['CHN'])}pcs)보다 줄이지 않는 것을 기준으로 {CHK} 판매율을 보고 정합니다.",
         ev=X.now_ev[1:] + X.sw_ev[1:] + X.ord_ev),
    top_color,
    dict(text=f"경쟁사 데님 팬츠의 {f1(GM('fit', '레귤러', '경쟁사'))}%와 RED 게시물의 {f1(rd['fit']['dist']['레귤러'])}%가 레귤러 핏인데 MLB {PLAN} 기본 구성의 레귤러 핏은 {f1(reg['mlb28'])}%이기 때문에, "
              f"Oldmoney·Street 여성 라이프스타일에 Straight 모델을 시장 추가 시험 물량으로 더합니다.",
         ev=[GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"), G28("fit", "레귤러", "MLB 레귤러 핏 비중(%)")]),
]

adds_seg, adds_ev = X.adds_text()
p5 = [
    dict(text=f"{S27} RAW의 조직 Twill 모델은 {tw['ny_n'] if 'ny_n' in tw else CNT['hold']}개입니다. Twill 모델 {twa['n']}개의 판매율은 {S26A} {f1(twa['st'])}%로 전체 평균 {f1(sn['ALL'])}%보다 낮았지만, {S25} 마감은 {f1(twa['ly_st'])}%로 {S25} 평균과 같았습니다. "
              f"반면 Slub 모델은 {S26} {slub['n']}개가 {f1(slub['st'])}%였는데 {S27} RAW에는 {O['singles']['WEAVE']['Slub']['ny_n']}개뿐입니다. Twill 모델을 그대로 둘지, {CHK} 판매율을 보고 줄일지 정합니다.",
         ev=[R("own.singles.WEAVE.Twill.ny_n", f"Twill · {S27} RAW 모델 수"), X.SR("WEAVE", "Twill", "ALL", "n", f"{S26} 모델 수"), X.SR("WEAVE", "Twill", "ALL", "st", f"{S26} 판매율"), X.now_ev[0],
             X.SR("WEAVE", "Twill", "ALL", "ly_st", f"{S25} 마감 판매율"), X.SR("WEAVE", "Slub", "ALL", "n", f"{S26} 모델 수"), X.SR("WEAVE", "Slub", "ALL", "st", f"{S26} 판매율"),
             R("own.singles.WEAVE.Slub.ny_n", f"Slub · {S27} RAW 모델 수")]),
    dict(text=f"핏 Wide 모델은 {S26} {wd['cy_n']}개의 판매율이 {f1(wd['cy_st'])}%로 평균보다 낮았고 {SW}도 {f1(wd['ly_sw_st'])}%였는데, {S27} RAW에는 {wd['ny_n']}개가 있습니다. "
              f"Wide 모델 {wd['ny_n']}개의 본발주 물량을 Curved Wide와 같게 둘지, 작게 시작할지 정합니다.",
         ev=AXE("FIT_INFO1", "Wide", "cy_n", "cy_st", "ly_sw_st", "ny_n")),
    dict(text=f"시장 추가 계산은 {X.add_n}개 모델을 냈습니다. 시험 물량 상한은 " + ", ".join(adds_seg) + "입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {S27} 선발주에 더하지 않은 따로 둔 상한입니다. "
              f"MLB {S26}에는 레귤러 핏 데님 팬츠가 없어 자사 판매 근거는 없습니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=adds_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(1, "줄일 때 모델 수", "결정 대안")]),
    X.p5_tail(),
]
gaps = X.gaps_base() + [f"{S27} RAW는 그래픽·가격 칸이 비어 있어, {S26}에 잘 팔린 Megagram·20만원 이상 가격대가 {PLAN}에 얼마나 들어가는지 셀 수 없습니다.",
                        "중국 매장 조사(VOC)에 데님 팬츠 응답이 없어 중국 고객 의견은 보지 못했습니다."]

head_lines = [
    f"{S27} RAW {CNT['n27']}개 중 Twill {CNT['hold']}개의 판매율이 {S26}에는 평균보다 낮았지만 {S25} 마감은 평균과 같았기 때문에, {PLAN}는 RAW 모델을 모두 추천하고 물량은 {CHK} 판매율로 정합니다.",
    f"· 핏 — Wide는 두 해 모두 평균보다 낮았는데 {S27} RAW에서 {wd['cy_n']}개에서 {wd['ny_n']}개로 늘어, 본발주 물량을 작게 시작합니다.",
    f"· 지역 — 한국·중국 판매율이 모두 {SW}보다 높아, 본발주는 {S26} 발주보다 줄이지 않는 것을 기준으로 정합니다.",
    f"· 시장 — 레귤러 핏 비중이 MLB보다 커서 Oldmoney·Street 여성에 Straight 모델을 시험 물량으로 더합니다.",
]
headline = dict(text="\n".join(head_lines), ev=CE("n27", "hold") + AXE("FIT_INFO1", "Wide", "cy_n", "ny_n"))

# ── AI 판단 카드(옛 FW 원고 insights)의 "그래서" 줄 ──
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 추천하되, Wide 모델 {wd['ny_n']}개의 본발주 물량은 Curved Wide보다 작게 시작하고 {CHK} 판매율로 정합니다.", ev=CE("n27") + AXE("FIT_INFO1", "Wide", "ny_n")),
    "I2": dict(text=f"Slub 모델은 {S27} RAW에 {O['singles']['WEAVE']['Slub']['ny_n']}개뿐이라, Twill 모델 {CNT['hold']}개의 물량은 {CHK} 판매율을 보고 정하고 Slub 사양 추가는 품평에서 검토합니다.",
               ev=[R("own.singles.WEAVE.Slub.ny_n", f"Slub · {S27} RAW 모델 수")] + CE("hold")),
    "I3": dict(text=f"기모·Heavy 모델의 물량은 12/20 누적 판매율이 아니라 {CHK} 판매율을 보고 본발주 때 정합니다.", ev=[]),
    "I4": dict(text=f"{PLAN} 본발주는 중국 판매율을 기준으로 정하되, 한국은 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 줄이지 않는 것을 기준으로 둡니다.", ev=[X.ord_ev[0]]),
    "I5": dict(text=f"{PLAN} 기본 구성의 Curved Wide는 유지하고, Straight 핏은 시장 추가 모델 {X.add_n}개로만 시험합니다.", ev=[E(X.add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합")]),
    "I6": dict(text=f"{S27} RAW에 가격이 입력되면 20만원 이상 모델 수를 세어, 비싼 Megagram 사양이 {PLAN}에 충분한지 본발주 전에 확인합니다.", ev=[E(20, "가격대 라벨 ≥20만", "pack PRICE_BAND 라벨값")]),
}
fw_fix = [
    ["조직이 Twill로 바뀌어 26F 1위 사양을 잇지 못합니다.", "조직이 Twill로 바뀌어 26F 1위 사양(Slub)과 다릅니다."],
    ["Balloon·Wide는 두 지역 모두 그 지역 평균보다 약했습니다.", "Balloon·Wide는 두 지역 모두 판매율이 그 지역 평균보다 낮았습니다."],
    ["Curved Wide는 한국 47.3%·중국 71.4%로 두 나라 모두 강했고, Wide는 두 나라 모두 약했습니다", "Curved Wide 판매율은 한국 47.3%·중국 71.4%로 두 나라 모두 지역 평균보다 높았고, Wide는 두 나라 모두 낮았습니다"],
    ["한국에서만 강한 것은 무드 Feminine", "한국에서만 판매율이 평균보다 높은 것은 무드 Feminine"],
    ["두 나라 모두 약한 라벨값은 핏 Wide", "두 나라 모두 판매율이 평균보다 낮은 라벨값은 핏 Wide"],
    ["한국 Oldmoney는 한국 33.3%로 약하지만", "한국 Oldmoney 판매율은 33.3%로 한국 평균보다 낮지만"],
    ["중국에서만 강한 라벨 조합은 따로 없고,", "중국에서만 판매율이 평균보다 높은 라벨 조합은 따로 없고,"],
    ["두 지역 모두 약한 것은 핏 Wide", "두 지역 모두 판매율이 평균보다 낮은 것은 핏 Wide"],
    ["컬러는 인스타 blue가 74.4%로 MID INDIGO 판매와 같은 방향입니다.", "컬러는 인스타 blue가 74.4%로, MLB에서 판매율이 높았던 MID INDIGO 계열과 맞습니다."],
    ["26F 두 지역 모두 약했던 Wide 라벨이 4개", "26F 두 지역 모두 판매율이 평균보다 낮았던 Wide 라벨이 4개"],
    ["25F 마감도 같은 방향(Curved Wide 75.9%, Wide 61.2%)입니다.", "25F 마감도 Curved Wide 75.9%가 Wide 61.2%보다 높았습니다."],
    ["지역별 판매량·판매율이 같은 방향이고 티몰 자료도 중국 증가를 확인합니다.", "지역별 판매량과 판매율이 모두 중국 쪽이 높고, 티몰 자료도 중국 증가를 확인합니다."],
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {PLAN}에 유지합니다.", f"{S26}·{S25} 두 해 모두 판매율이 높거나 낮은 사양이 없기 때문에, {S27} RAW 모델을 모두 {PLAN}에 유지합니다."],
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 {PLAN}에 유지합니다.", f"{S26}·{S25} 두 해 모두 판매율이 높거나 낮은 사양이 없기 때문에, {S27} RAW 모델을 모두 {PLAN}에 유지합니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", f"유지하는 모델 중 조직 Twill 모델 {CNT['hold']}개는 판단 보류이고, 본발주 우선 후보로 둘 모델은 없습니다."],
    ["MLB는 시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", "시장 추가 모델 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."],
    ["시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", "시장 추가 모델 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."],
]

out = dict(stem="DP", title=f"DP {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="조직",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=P4, p5=p5, gaps=gaps, rules=X.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Twill 모델 {CNT['hold']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 줄입니다"],
                    recommend=f"{CHK} 판매율을 보고 줄입니다", why=p5[0]["text"]),
               dict(question=f"Wide 모델 {wd['ny_n']}개의 본발주 물량을 Curved Wide와 같게 둘까?", options=["Curved Wide와 같게 둡니다", "작게 시작합니다"],
                    recommend="작게 시작합니다", why=p5[1]["text"]),
               dict(question=f"시장 추가 모델 {X.add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[2]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
import re as _re


def _lbl_nums(o):
    """라벨값 이름 속 숫자(원사 굵기 6*(8/70D+8)·7*10 등)를 근거로 붙임 — 계산 숫자가 아니라 라벨 이름."""
    if isinstance(o, dict):
        if isinstance(o.get("text"), str) and isinstance(o.get("ev"), list):
            for lb in O["singles"].get("DENIER_YARN", {}):
                if lb in o["text"]:
                    o["ev"] += [E(int(n), f"라벨값 {lb}의 숫자", "라벨 이름") for n in _re.findall(r"\d+", lb)]
        for v in o.values():
            _lbl_nums(v)
    elif isinstance(o, list):
        for x in o:
            _lbl_nums(x)


_lbl_nums(out)
finalize(X, out)
