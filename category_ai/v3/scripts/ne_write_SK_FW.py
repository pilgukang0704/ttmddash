"""12/21 새 판 SK(스커트) FW 원고 — ne_write_PT_FW.py와 같은 틀. 공용 도구는 scripts/ne_fw_lower.py.
28S 원고 생성기(ne_write_SK.py → SK_28S)와 따로 돈다. 이 파일은 analysis/new/SK.json 만 쓴다.
SK 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 4개뿐(25F 6개). 라벨값마다 모델 3개 이상이라는 판정 기준을 넘는 칸이 없어 라벨·조합 판정이 없다 → 27F RAW 12개 모두 '근거 없음'.
- 27F 선발주 0개. 물량은 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 한국 판매율은 25F 같은 주보다 크게 높고 중국은 낮다. 판매량 감소는 입고 감소.
- 27F RAW는 Mini 10개·Midi 1개·Long 1개인데, 경쟁사·RED는 롱(무릎 아래) 기장이 대부분 → PART 5 결정.
- 시장 추가: Wellness A Line Skirt 2개, Street(WOMEN'S) Sheath Skirt 1개. 중국 VOC 자료 없음.
- 옛 FW 원고(analysis/SK.json) AI 판단 카드 id I1~I6.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SK python scripts/ne_write_SK_FW.py  →  analysis/new/SK.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_fw_lower import Ctx, f1, n0, md, disp, grade_claims, finalize, RN_

X = Ctx("SK", "스커트")
E, R, AX, AXR, AXE, CE = X.E, X.R, X.AX, X.AXR, X.AXE, X.CE
S26, S25, S27, PLAN, BORD, SW, S26A, CHK, WK = X.S26, X.S25, X.S27, X.PLAN, X.BORD, X.SW, X.S26A, X.CHK, X.WK
O, MK, G, CNT = X.O, X.MK, X.G, X.CNT
sn, sw, sc, yoy = X.st_now, X.st_sw, X.st_cl, X.yoy
GA, GM, GE, G28 = X.GA, X.GM, X.GE, X.G28

# ── PART 1 자사 판매 ─────────────────────────────────────────────
_i = X.p1_intro("")
_i["text"] = _i["text"].replace(f"라벨 판정에는  {len(O['cols'])}개 칸을 썼고, 라이프스타일·핏 같은 칸은",
                                f"{S26} 모델이 {O['n26']}개뿐이라 라벨값마다 모델 3개 이상이라는 판정 기준을 넘는 라벨 칸이 없었고, 라이프스타일·핏 같은 칸은")
p1_intro = _i
p1_method = X.p1_method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
ls_b["text"] += f" 라이프스타일마다 {S26} 모델이 1~2개뿐이라, 이 판매율 차이는 모델 하나의 결과에 가깝습니다."
LSR = {r["value"]: r for r in X.rows("lifestyle")}
old = LSR["Oldmoney"]
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=4)
mini, midi, long_ = AXR("LENGTH_NM", "Mini"), AXR("LENGTH_NM", "Midi"), AXR("LENGTH_NM", "Long")
len_b = dict(tag=f"기장 · {S27} RAW",
             text=f"{S26} 모델 {O['n26']}개는 기장 칸이 비어 있었고, {S27} RAW 모델은 Mini {mini['ny_n']}개, Midi {midi['ny_n']}개, Long {long_['ny_n']}개입니다. "
                  f"{S27} RAW는 Oldmoney 모델 {old['ny_n']}개를 새로 넣었는데, Oldmoney 스커트는 {S26}·{S25} 판매 이력이 없습니다.",
             ev=AXE("LENGTH_NM", "Mini", "ny_n") + AXE("LENGTH_NM", "Midi", "ny_n") + AXE("LENGTH_NM", "Long", "ny_n") + [R("own.n26", f"{S26} 모델 수")] + AXE("lifestyle", "Oldmoney", "ny_n"))
singles = [b for b in (ls_b, fit_b, len_b) if b]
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
D_ = mu["design"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
ig = MK["insta"]
rd = MK["red"]["season"]
br = MK["brands"]
aln, sth = GA["design"]["A Line Skirt"], GA["design"]["sheath skirt"]
lng, mdl = GA["len"]["롱(무릎+)"], GA["len"]["미드(허벅지)"]
reg_fit = GA["fit"]["레귤러"]
iwin = X.iwin

p2 = [
    dict(src="티몰", title="티몰에서는 짧은 기장(短款)·그래픽 스커트의 상품당 판매량이 평균보다 많았고, 기모 상품은 평균보다 크게 적었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 스커트 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 짧은 기장(短款) {tk('크롭')['per_vs_all']}, 그래픽(印花·字母) {tk('그래픽')['per_vs_all']}, 기능(速干·凉感) {tk('기능')['per_vs_all']}, "
             f"스트레치(弹力) {tk('Stretch')['per_vs_all']}, 슬림(修身) {tk('Slim')['per_vs_all']}, 기모(加绒) {tk('기모')['per_vs_all']}이었습니다. "
             f"상품 수로는 슬림 상품이 {f1(tk('Slim')['n_pct'])}%, 그래픽 상품이 {f1(tk('그래픽')['n_pct'])}%였습니다.",
         compare=f"티몰에서 짧은 기장 상품의 상품당 판매량이 많은 결과는 MLB {S27} RAW가 Mini 기장 모델 {mini['ny_n']}개 중심인 것과 같습니다. "
                 f"다만 MLB {S26} 중국 스커트 판매율은 {f1(sn['CHN'])}%로 {SW} {f1(sw['CHN'])}%보다 낮았습니다.",
         use=f"{PLAN} 중국 구성은 Mini 기장을 유지하되, 중국 본발주 물량은 {CHK} 중국 판매율로 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("크롭", "그래픽", "기능", "Stretch", "Slim", "기모")] +
            [TE("Slim", "n_pct", "상품 수 비중(%)"), TE("그래픽", "n_pct", "상품 수 비중(%)")] + AXE("LENGTH_NM", "Mini", "ny_n") + [X.now_ev[2], X.sw_ev[2]],
         imgs=[x for k in ("크롭", "그래픽") for x in tk(k)["top"][:2]], verdict={"롱기장": "다름", "A라인": "자료 없음", "시스": "자료 없음"}),
    dict(src="무신사", title="무신사 스커트 랭킹은 A Line Skirt가 가장 많았고, Column·Tiered·Pleated Skirt가 뒤를 이었습니다",
         saw=f"무신사 스커트 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 A Line Skirt는 {f1(D_['A Line Skirt']['pct'])}%, Column Skirt는 {f1(D_['Column Skirt']['pct'])}%, "
             f"Tiered Skirt는 {f1(D_['Tiered Skirt']['pct'])}%, Pleated Skirt는 {f1(D_['Pleated Skirt']['pct'])}%, Sheath Skirt는 {f1(D_['sheath skirt']['pct'])}%였습니다. "
             f"가격 가운데값은 A Line Skirt {n0(D_['A Line Skirt']['price_med'])}원, Pleated Skirt {n0(D_['Pleated Skirt']['price_med'])}원이었습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)에서 A Line Skirt는 {f1(aln['mlb28'])}%, Sheath Skirt는 {f1(sth['mlb28'])}%입니다. MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 수요의 참고로만 씁니다.",
         use=f"{PLAN} 한국 시장 추가 모델은 A Line Skirt로 계산합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{disp(k)} 비중(%)") for k in ("A Line Skirt", "Column Skirt", "Tiered Skirt", "Pleated Skirt", "sheath skirt")] +
            [R(f"market.musinsa.design.{k}.price_med", f"{disp(k)} 가격 가운데값(원)") for k in ("A Line Skirt", "Pleated Skirt")] +
            [G28("design", "A Line Skirt", "MLB A Line Skirt 비중(%)"), G28("design", "sheath skirt", "MLB Sheath Skirt 비중(%)")],
         verdict={"A라인": "같음"}),
    dict(src="무신사 후기", title="무신사 스커트 후기는 기장 이야기가 가장 많았고, 핏·사이즈가 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%로 가장 많았고, 핏·사이즈가 {f1(rv['핏·사이즈']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%, "
             f"촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"기장 후기가 가장 많은 결과는 스커트에서 기장이 구매를 가르는 조건이라는 뜻입니다. MLB {S26} 모델은 기장 칸이 비어 있어 기장별 판매율을 낼 수 없었습니다.",
         use=f"{PLAN} 품평에서 Mini 모델의 기장(허리에서 밑단까지)과 속바지 유무를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("기장", "핏·사이즈", "색상", "촉감·소재")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"롱기장": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 스커트는 무릎 아래 롱 기장이 8할을 넘었고, 디자인은 A Line Skirt가 절반 가까이 됐습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 스커트 상품 {n0(br['n'])}개에서 기장은 롱(무릎 아래) {f1(GM('len', '롱(무릎+)', '경쟁사'))}%, 미드(허벅지) {f1(GM('len', '미드(허벅지)', '경쟁사'))}%였습니다. "
             f"핏은 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 슬림 {f1(GM('fit', '슬림', '경쟁사'))}%, 여유 {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%였고, "
             f"디자인은 A Line Skirt {f1(GM('design', 'A Line Skirt', '경쟁사'))}%, Sheath Skirt {f1(GM('design', 'sheath skirt', '경쟁사'))}%, Skort {f1(GM('design', 'skort', '경쟁사'))}%, Column Skirt {f1(GM('design', 'Column Skirt', '경쟁사'))}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성은 롱 기장이 {f1(lng['mlb28'])}%, 미드 기장이 {f1(mdl['mlb28'])}%로 경쟁사와 반대입니다. "
                 f"MLB {S26} 모델 {mdl['sale26']['n']}개는 모두 미드 기장으로 분류됐고 판매율은 {f1(mdl['sale26']['st'])}%였습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 기본 구성의 Mini 기장은 유지하고, 롱 기장은 시장 추가 모델로만 시험합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("len", "롱(무릎+)", "경쟁사", "경쟁사 롱 기장 비중(%)"), GE("len", "미드(허벅지)", "경쟁사", "경쟁사 미드 기장 비중(%)"),
             GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)")] +
            [GE("design", k, "경쟁사", f"경쟁사 {disp(k)} 비중(%)") for k in ("A Line Skirt", "sheath skirt", "skort", "Column Skirt")] +
            [G28("len", "롱(무릎+)", "MLB 롱 기장 비중(%)"), G28("len", "미드(허벅지)", "MLB 미드 기장 비중(%)"),
             E(mdl["sale26"]["n"], f"{S26} 미드 기장 모델 수", "gap.axes.len.미드(허벅지).sale26.n"), E(mdl["sale26"]["st"], f"{S26} 미드 기장 판매율", "gap.axes.len.미드(허벅지).sale26.st")],
         verdict={"롱기장": "같음", "A라인": "같음", "시스": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 스커트는 Sheath Skirt가 4할에 가까웠고, 슬림 핏이 가장 많았습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Sheath Skirt는 {f1(ig['design']['dist']['sheath skirt'])}%, "
             f"Column Skirt는 {f1(ig['design']['dist']['Column Skirt'])}%, Slip Skirt는 {f1(ig['design']['dist']['Slip Skirt'])}%, A Line Skirt는 {f1(ig['design']['dist']['A Line Skirt'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 슬림 핏은 {f1(ig['fit']['dist']['슬림'])}%, 여유 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 Sheath Skirt 비중은 MLB {PLAN} 기본 구성의 Sheath Skirt 비중({f1(sth['mlb28'])}%)보다 크고, MLB 기본 구성에는 Sheath·Column처럼 몸에 붙는 긴 스커트가 없습니다.",
         use=f"{PLAN} Street 여성 라이프스타일에 Sheath Skirt를 시장 추가 시험 물량으로 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{disp(k)} 비중(%)") for k in ("sheath skirt", "Column Skirt", "Slip Skirt", "A Line Skirt")] +
            [R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"),
             G28("design", "sheath skirt", "MLB Sheath Skirt 비중(%)")],
         verdict={"시스": "같음", "롱기장": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 A Line Skirt와 Pleated Skirt가 많았고, 모두 롱 기장이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 A Line Skirt는 {f1(rd['design']['dist']['A Line Skirt'])}%, "
             f"Pleated Skirt는 {f1(rd['design']['dist']['Pleated Skirt'])}%, Sheath Skirt는 {f1(rd['design']['dist']['sheath skirt'])}%였고, 기장 라벨은 롱(무릎 아래)이 {f1(rd['len']['dist']['롱(무릎+)'])}%였습니다. "
             f"핏은 레귤러 {f1(rd['fit']['dist']['레귤러'])}%였고, 컬러는 black {f1(rd['color']['dist']['black'])}%, grey {f1(rd['color']['dist']['grey'])}%, brown {f1(rd['color']['dist']['brown'])}%였습니다.",
         compare=f"RED A Line Skirt 비중은 MLB {PLAN} 기본 구성의 A Line Skirt 비중({f1(aln['mlb28'])}%)보다 크고, RED 롱 기장 결과는 MLB {S27} RAW의 Mini 중심 구성과 반대입니다.",
         use=f"중국 {PLAN} 시장 추가 A Line Skirt는 시험 물량 상한 안에서만 넣고, Mini 기장 모델의 중국 본발주는 {CHK} 중국 판매율로 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {disp(k)} 비중(%)") for k in ("A Line Skirt", "Pleated Skirt", "sheath skirt")] +
            [R("market.red.season.len.dist.롱(무릎+)", "RED 롱 기장 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("black", "grey", "brown")] + [G28("design", "A Line Skirt", "MLB A Line Skirt 비중(%)")],
         verdict={"A라인": "같음", "롱기장": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = grade_claims([
    dict(key="롱기장", claim="시장 스커트는 무릎 아래 롱 기장이 많다", own=f"{S26} MLB 모델 {mdl['sale26']['n']}개는 모두 미드 기장(판매율 {f1(mdl['sale26']['st'])}%), 롱 기장 판매 이력 없음",
         action="기본 구성의 Mini는 유지하고, 롱 기장은 시장 추가 모델로만 시험"),
    dict(key="A라인", claim="A Line Skirt는 시장 비중보다 MLB 구성이 작다", own=f"{S26} A Line Skirt 모델 {aln['sale26']['n']}개 판매율 {f1(aln['sale26']['st'])}%", action="Wellness에 A Line Skirt 시장 추가 모델을 시험 물량으로 계산"),
    dict(key="시스", claim="Sheath Skirt는 시장 비중보다 MLB 구성이 작다", own=f"{S26}에 Sheath Skirt 모델 없음(자사 근거 없음)", action="Street 여성 라이프스타일에 Sheath Skirt 시장 추가 모델을 시험 물량으로 계산"),
], p2)

# ── PART 4 구성 · 컬러 · 칸별 순위 ─────────────────────────────────
P4 = X.p4()
rec_groups = X.rec_groups()
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개 전부입니다. {S26} 모델이 {O['n26']}개뿐이라 판매율이 높거나 낮은 라벨값·조합이 없어 확대 후보와 제외 후보가 없고, "
                      f"모든 모델은 '근거 없음'입니다. 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
                 ev=CE("judged", "nob") + [R("own.n26", f"{S26} 모델 수")])
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block()
if _mc:
    color_blocks.append(_mc)
CO = X.C["color"]
bK, bC = X.MX("KOR", "black")[1], X.MX("CHN", "black")[1]
top_color = dict(text=f"{S26} 스커트 컬러 단위가 한국·중국 모두 적어 지역 평균과 판매율 차이가 확실한 컬러 계열이 없었기 때문에, {PLAN} 컬러는 RED·인스타 게시물 비중으로 바꾸지 않고 "
                      f"{S26} black 판매 비중(한국 {f1(bK['sale_pct'])}%, 중국 {f1(bC['sale_pct'])}%)을 기준으로 본발주 때 정합니다.",
                 ev=[X.MR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)"), X.MR("CHN", "black", "sale_pct", f"{S26} 판매 비중(%)")])
col_rank = X.col_rank({})

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
ups = [v for v in up_ls]
top_new = [
    dict(text=f"{S26} 스커트 모델이 {O['n26']}개뿐이라 판매율이 높거나 낮은 라벨값·조합을 가릴 수 없었기 때문에, {PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. "
              f"{S26A} 판매율은 {f1(sn['ALL'])}%로 {SW} {f1(sw['ALL'])}%와 비슷했고, 라이프스타일별로는 "
              + ", ".join(f"{v} {f1(LSR[v]['cy_st'])}%({SW} {f1(LSR[v]['ly_sw_st'])}%)" for v in up_ls + dn_ls) + "였습니다.",
         ev=X.now_ev[:1] + X.sw_ev[:1] + CE("n27") + [R("own.n26", f"{S26} 모델 수")] + [x for v in up_ls + dn_ls for x in AXE("lifestyle", v, "cy_st", "ly_sw_st")]),
    dict(text=f"한국 {S26} 판매율이 {f1(sn['KOR'])}%로 {SW} {f1(sw['KOR'])}%보다 높고 중국은 {f1(sn['CHN'])}%로 {SW} {f1(sw['CHN'])}%보다 낮기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 늘릴지를, 중국 본발주는 {S26} 중국 발주 {n0(X.ordq['CHN'])}pcs보다 줄일지를 {CHK} 판매율로 정합니다.",
         ev=[X.now_ev[1], X.sw_ev[1], X.now_ev[2], X.sw_ev[2]] + X.ord_ev),
    top_color,
    dict(text=f"경쟁사 스커트의 {f1(GM('len', '롱(무릎+)', '경쟁사'))}%와 RED 게시물의 {f1(rd['len']['dist']['롱(무릎+)'])}%가 무릎 아래 롱 기장인데 {S27} RAW는 Mini 모델이 {mini['ny_n']}개로 대부분이기 때문에, "
              f"롱 기장은 {PLAN} 시장 추가 모델(A Line Skirt·Sheath Skirt)로 시험하고 Mini 모델의 본발주 물량은 {CHK} 판매율로 정합니다.",
         ev=[GE("len", "롱(무릎+)", "경쟁사", "경쟁사 롱 기장 비중(%)"), R("market.red.season.len.dist.롱(무릎+)", "RED 롱 기장 비중(%)")] + AXE("LENGTH_NM", "Mini", "ny_n")),
]

adds_seg, adds_ev = X.adds_text({"A Line Skirt": "A Line Skirt", "sheath skirt": "Sheath Skirt"})
p5 = [
    dict(text=f"{S27} RAW 스커트 {CNT['n27']}개 중 Mini 기장이 {mini['ny_n']}개입니다. 시장은 경쟁사 롱 기장 비중이 {f1(GM('len', '롱(무릎+)', '경쟁사'))}%로 MLB 기본 구성의 롱 기장 비중 {f1(lng['mlb28'])}%와 반대이지만, "
              f"MLB {S26} 모델 {mdl['sale26']['n']}개는 모두 미드 기장이었고 한국 판매율은 {f1(sn['KOR'])}%로 {SW}보다 높았습니다. "
              f"Mini 모델은 그대로 두고, 롱 기장은 시장 추가 모델로만 시험할지 정합니다.",
         ev=CE("n27") + AXE("LENGTH_NM", "Mini", "ny_n") + [GE("len", "롱(무릎+)", "경쟁사", "경쟁사 롱 기장 비중(%)"), G28("len", "롱(무릎+)", "MLB 롱 기장 비중(%)"),
                                                           E(mdl["sale26"]["n"], f"{S26} 미드 기장 모델 수", "gap.axes.len.미드(허벅지).sale26.n"), X.now_ev[1]]),
    dict(text=f"{S27} RAW의 Oldmoney 스커트 {old['ny_n']}개는 {S26}·{S25} 판매 이력이 없는 새 라이프스타일입니다. {CHK} 판매율로도 판단할 수 없으므로, 본발주 물량은 시장 추가 모델처럼 모델당 시험 물량 수준에서 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "ny_n")),
    dict(text=f"시장 추가 계산은 {X.add_n}개 모델을 냈습니다. 시험 물량 상한은 " + ", ".join(adds_seg) + "입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {S27} 선발주에 더하지 않은 따로 둔 상한입니다. "
              f"MLB {S26} A Line Skirt 모델 {aln['sale26']['n']}개의 판매율은 {f1(aln['sale26']['st'])}%였고, Sheath Skirt는 {S26} 모델이 없습니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=adds_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(aln["sale26"]["n"], f"{S26} A Line Skirt 모델 수", "gap.axes.design.A Line Skirt.sale26.n"),
                       E(aln["sale26"]["st"], f"{S26} A Line Skirt 판매율", "gap.axes.design.A Line Skirt.sale26.st"), E(1, "줄일 때 모델 수", "결정 대안")]),
    X.p5_tail(),
]
gaps = X.gaps_base() + [f"{S26} 모델이 {O['n26']}개뿐이라 라벨값·조합 판정이 없고, 라이프스타일별 판매율도 모델 1~2개의 결과입니다.",
                        f"{S26} 모델은 기장·넥·형태·제품 무게감 칸이 비어 있고, {S27} RAW는 그래픽·가격 칸이 비어 있습니다.",
                        "중국 매장 조사(VOC)에 스커트 응답이 없어 중국 고객 의견은 보지 못했습니다."]

head_lines = [
    f"{S26} 모델이 {O['n26']}개뿐이라 판매율이 높거나 낮은 라벨값을 가릴 수 없었기 때문에, {PLAN}는 {S27} RAW {CNT['n27']}개를 모두 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 한국 판매율은 {f1(sn['KOR'])}%로 {SW}보다 높고, 중국 판매율은 {f1(sn['CHN'])}%로 {SW}보다 낮습니다.",
    f"· 기장 — {S27} RAW는 Mini가 {mini['ny_n']}개인데 경쟁사·RED는 롱 기장이 대부분이라, 롱 기장은 시장 추가 모델로만 시험합니다.",
    f"· 점검 — Oldmoney 스커트 {old['ny_n']}개는 판매 이력이 없어 본발주 물량을 시험 물량 수준에서 정합니다.",
    f"· 시장 — A Line Skirt·Sheath Skirt를 시장 추가 시험 물량으로 더합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[R("own.n26", f"{S26} 모델 수")] + CE("n27") + [X.now_ev[1], X.now_ev[2]] + AXE("LENGTH_NM", "Mini", "ny_n") + AXE("lifestyle", "Oldmoney", "ny_n"))

# ── AI 판단 카드(옛 FW 원고 insights)의 "그래서" 줄 — 새 판 계획(RAW 전부 추천·본발주 때 물량·시장 추가)에 맞춰 다시 씀 ──
bal = AXR("FIT_INFO1", "Balloon")
iwl = next(i for i, a in enumerate(X.ADDS) if a["lifestyle"] == "Wellness")
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 추천하고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.", ev=CE("n27")),
    "I2": dict(text=f"한국 판매율이 {SW}보다 높아, {PLAN} 한국 본발주는 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 늘릴지를 {CHK} 한국 판매율로 정합니다.", ev=[X.ord_ev[0]]),
    "I3": dict(text=f"{PLAN} 중국 본발주는 {S26} 중국 발주 {n0(X.ordq['CHN'])}pcs보다 늘리지 않고, {CHK} 중국 판매율을 보고 정합니다.", ev=[X.ord_ev[1]]),
    "I4": dict(text=f"{S27} RAW의 Mini 기장 모델 {mini['ny_n']}개는 그대로 두고, 롱 기장은 시장 추가 모델(A Line Skirt·Sheath Skirt)로만 시험합니다.", ev=AXE("LENGTH_NM", "Mini", "ny_n")),
    "I5": dict(text=f"Oldmoney 스커트 {old['ny_n']}개는 {PLAN} 구성에 두되, 판매 이력이 없어 본발주 물량은 모델당 시험 물량 수준에서 정합니다.", ev=AXE("lifestyle", "Oldmoney", "ny_n")),
    "I6": dict(text=f"중국 모델 수는 늘리지 않고, {S27} RAW의 Balloon 모델 {bal['ny_n']}개와 시장 추가 A Line Skirt {X.ADDS[iwl]['n']}개로 중국 실루엣 반응을 시험합니다.",
               ev=AXE("FIT_INFO1", "Balloon", "ny_n") + [X.AEV(iwl, "n", "Wellness 시장 추가 모델 수")]),
}
fw_fix = [
    ["판매와 시장 근거가 모두 약했습니다.", "판매와 시장 근거가 모두 부족했습니다."],
    ["중국 롱·Winter 모델은 두 시즌 약했습니다.", "중국 롱·Winter 모델은 두 시즌 모두 판매율이 중국 평균보다 낮았습니다."],
    ["두 나라 모두 약한 것은 Print 레오파드 미니", "두 나라 모두 판매율이 평균보다 낮은 것은 Print 레오파드 미니"],
    ["두 지역 모두 약한 것은 레오파드입니다.", "두 지역 모두 판매율이 평균보다 낮은 것은 레오파드입니다."],
    ["중국 롱이 두 시즌 약했습니다.", "중국 롱 모델은 두 시즌 모두 판매율이 중국 평균보다 낮았습니다."],
    ["밴딩 허리로 사이즈 폭을 넓히고,", "밴딩 허리를 넣어 맞는 사이즈 범위를 늘리고,"],
    ["왜? 모델 수 3배의 근거는 회의록의 '27SS 3배 이상 확대 검토'입니다.", "왜? 27F RAW 모델이 26F 4개의 3배인 12개가 된 근거는 회의록의 '27SS 스커트 모델 수를 26S 대비 3배 이상으로 확대 검토'입니다."],
    ["회의는 '스커트 3배 확대(27SS)'와 '웰니스·스트릿·올드머니로 다양화'를 지시했습니다. F/W 판매는 한국만 확대를 받쳐, 모델은 26F 4개에서 9개로 늘리고 Oldmoney는 2개로 시험합니다.",
     "회의는 27SS 스커트 모델 수를 26S 대비 3배로 늘리고 웰니스·스트릿·올드머니로 다양화하라고 지시했습니다. F/W 판매는 한국만 확대를 받쳐, 27FW는 27F RAW 모델 12개를 모두 두고 Oldmoney 4개의 본발주 물량은 시험 물량 수준에서 정합니다."],
    ["대상 라벨: lifestyle Wellness × FIT_INFO1 Balloon", "대상 라벨: 라이프스타일 Wellness × 핏 Balloon"],
    ["대상 라벨: FIT_INFO1 Balloon × FIT_INFO1 Pleats", "대상 라벨: 핏 Balloon · 핏 Pleats"],
    ["대상 라벨: SLOT1_NM Winter", "대상 라벨: 시즌감 Winter"],
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {PLAN}에 유지합니다.", f"{S26}·{S25} 판매율로 늘리거나 뺄 근거가 있는 사양이 없기 때문에, {S27} RAW 모델을 모두 {PLAN}에 유지합니다."],
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 {PLAN}에 유지합니다.", f"{S26}·{S25} 판매율로 늘리거나 뺄 근거가 있는 사양이 없기 때문에, {S27} RAW 모델을 모두 {PLAN}에 유지합니다."],
    ["유지하는 모델 중 본발주 우선 후보 모델은 0개입니다.", "유지하는 모델 중 본발주 우선 후보로 둘 모델은 없습니다."],
    ["MLB는 시장 추가 모델 중 Sportive를 뺀 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", "시장 추가 모델 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."],
    ["시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", "시장 추가 모델 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."],
    ["MLB는 시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", "시장 추가 모델 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."],
]

out = dict(stem="SK", title=f"SK {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="라이프스타일",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=P4, p5=p5, gaps=gaps, rules=X.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Mini 기장 모델 {mini['ny_n']}개를 그대로 둘까?", options=["그대로 두고 롱 기장은 시장 추가 모델로만 시험합니다", "일부를 롱 기장으로 바꿉니다"],
                    recommend="그대로 두고 롱 기장은 시장 추가 모델로만 시험합니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {X.add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="계산대로 넣습니다", why=p5[2]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
def _josa(b):
    if isinstance(b, dict):
        for k, v in b.items():
            if isinstance(v, str):
                b[k] = v.replace("A Line가", "A Line이").replace("× A Line A Line Skirt", "× A Line Skirt").replace("× A Line Sheath Skirt", "× Sheath Skirt")
            else:
                _josa(v)
    elif isinstance(b, list):
        for x in b:
            _josa(x)


_josa(out)
finalize(X, out)
