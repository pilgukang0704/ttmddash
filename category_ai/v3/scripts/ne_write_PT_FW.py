"""12/21 새 판 PT(트레이닝 팬츠) FW 원고 — ne_write_DJ.py(FW 시범)와 같은 틀·출력 형식. 공용 도구는 scripts/ne_fw_lower.py.
28S 원고 생성기(ne_write_PT.py → PT_28S)와 따로 돈다. 이 파일은 analysis/new/PT.json 만 쓴다.
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그것을 반영했는가 → 27FW 방향.
PT 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 27F RAW 모델 50개, 27F 선발주는 아직 0개(한국·중국 모두). 그래서 물량은 정하지 않고 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 판정: 확대 후보 10개(모두 제품 무게감 Mid × 시즌감 Fall 조합), 유지(판단 보류) 16개, 근거 없음 24개, 제외 후보 0개.
- 26F 판매율은 25F 같은 주보다 높지만(중국이 끌어올림) 한국은 낮다. 판매량은 입고가 줄어 25F 같은 주보다 적다.
- 27F RAW는 Heavy를 줄이고(26F 15개 → 4개) Mid Light를 늘려 26F 결과를 반영했지만, 26F에 판매율이 낮았던 텍스처 Ra-Lv3(4개 → 16개)·Fleece(1개 → 9개)는 늘었고 가장 잘 팔린 Double Knit(7개 → 4개)는 줄었다.
- 26F track pants 모델 2개 판매율이 평균보다 높은데 27F RAW에는 track pants가 없다 → 시장 추가(track pants)와 같은 쪽.
- 라벨 칸 빈 곳: 기장·넥·형태·그래픽 칸은 26F·27F 모두 TBA, 27F 가격 칸도 TBA. 컬러는 선발주가 없어 27F 비중을 모른다.
- 옛 FW 원고(analysis/PT.json) AI 판단 카드는 id I4가 두 번 나온다 → 두 번째 카드는 insight_so 키 'I4#2'(ne_r79_override PT 분기).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=PT python scripts/ne_write_PT_FW.py  →  analysis/new/PT.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_fw_lower import Ctx, f1, n0, md, disp, grade_claims, finalize, RN_

X = Ctx("PT", "트레이닝 팬츠")
E, R, AX, AXR, AXE, CE = X.E, X.R, X.AX, X.AXR, X.AXE, X.CE
S26, S25, S27, PLAN, BORD, SW, S26A, CHK, WK = X.S26, X.S25, X.S27, X.PLAN, X.BORD, X.SW, X.S26A, X.CHK, X.WK
O, MK, G, CNT = X.O, X.MK, X.G, X.CNT
sn, sw, sc, yoy = X.st_now, X.st_sw, X.st_cl, X.yoy
GA, GM, GE, G28 = X.GA, X.GM, X.GE, X.G28

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = X.p1_intro("제품 무게감, 조직, 텍스처(Ra), 시즌감")
p1_method = X.p1_method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
mid, mdl, hv, uh = AXR("PRDT_WEIGHT", "Mid"), AXR("PRDT_WEIGHT", "Mid Light"), AXR("PRDT_WEIGHT", "Heavy"), AXR("PRDT_WEIGHT", "Ultra Heavy")
dk, ft, bft, fl, rib, vel = (AXR("WEAVE", v) for v in ("Double Knit", "French Terry", "Brushed French Terry", "Fleece", "Rib", "Velour"))
fall, win, lwin = AXR("SLOT1_NM", "Fall"), AXR("SLOT1_NM", "Winter"), AXR("SLOT1_NM", "Late Winter")
cw, smw, fw_ = AXR("FIT_INFO1", "Curved Wide"), AXR("FIT_INFO1", "Semi Wide"), AXR("FIT_INFO1", "Feminine Wide")
RA3 = "Ra-Lv3"
ra3 = O["singles"]["RA"][RA3]
dks = O["singles"]["WEAVE"]["Double Knit"]
wt_b = X.axis_block("PRDT_WEIGHT", "제품 무게감", tag=f"제품 무게감 · {SW} 대비")
wv_b = X.axis_block("WEAVE", "조직", tag=f"조직 · {SW} 대비", top=5,
                    extra=(f"{S26}에 판매율이 가장 높았던 Double Knit는 {S27} RAW에서 {dk['cy_n']}개에서 {dk['ny_n']}개로 줄었고, {S26} 모델 {fl['cy_n']}개의 판매율이 {f1(fl['cy_st'])}%였던 Fleece는 {fl['ny_n']}개로 늘었습니다.",
                           AXE("WEAVE", "Double Knit", "cy_n", "ny_n") + AXE("WEAVE", "Fleece", "cy_n", "cy_st", "ny_n")))
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=6)
slot_b = X.axis_block("SLOT1_NM", "시즌감", tag=f"시즌감 · {SW} 대비",
                      extra=(f"Winter·Late Winter 모델은 Fall 모델보다 늦게 들어와 {WK} 기준 판매 기간이 짧으므로, 시즌감 판매율 차이에는 입고 시점 차이도 섞여 있습니다.", []))
singles = [b for b in (ls_b, wt_b, wv_b, fit_b, slot_b, X.single_sure("RA", RA3, "텍스처(Ra) Ra-Lv3"), X.single_sure("PRDT_WEIGHT", "Heavy", "제품 무게감 Heavy"),
                       X.single_sure("WEAVE", "Double Knit", "조직 Double Knit")) if b]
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
mkn = lambda k: next(kk for kk in mu["kw"] if kk.startswith(k))
ig = MK["insta"]
rd = MK["red"]["season"]
vc = MK["voc_cn"]
br = MK["brands"]
bkn = lambda k: next(kk for kk in br["kw"] if kk.startswith(k))
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
negev = lambda lb, i: neg[lb]["ev"][i][1]
posev = lambda lb, i: pos[lb]["ev"][i][1]
NE = lambda lb, i, label: E(negev(lb, i), label, f"calc.market.voc_cn.overview.neg.{lb}.ev.{i}")
PE = lambda lb, i, label: E(posev(lb, i), label, f"calc.market.voc_cn.overview.pos.{lb}.ev.{i}")
cross0 = vc["cross"][0]["rows"][0]
trk, jog, swp, fla = (GA["design"][v] for v in ("track pants", "Jogger Pants", "sweatpants", "Flared Pants"))
iwin = X.iwin

p2 = [
    dict(src="티몰", title="티몰에서는 기모(加绒)·조직감(罗纹·华夫)·스트레치 팬츠의 상품당 판매량이 평균보다 많았고, 그래픽·기능 상품은 평균보다 적었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 트레이닝 팬츠 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 기모(加绒·磨毛) {tk('기모')['per_vs_all']}, 조직감(华夫·罗纹·提花) {tk('조직')['per_vs_all']}, 스트레치(弹力) {tk('Stretch')['per_vs_all']}, 슬림(修身) {tk('Slim')['per_vs_all']}, "
             f"여유 핏(宽松) {tk('Over')['per_vs_all']}이었고, 그래픽(印花·字母) {tk('그래픽')['per_vs_all']}, 기능(速干·凉感) {tk('기능')['per_vs_all']}이었습니다. "
             f"상품 수로는 여유 핏 상품이 {f1(tk('Over')['n_pct'])}%, 기모 상품이 {f1(tk('기모')['n_pct'])}%였습니다.",
         compare=f"티몰 기모 상품의 상품당 판매량이 평균보다 많은 결과는 MLB {S26} 한국 Heavy × Brushed French Terry 조합 판매율이 한국 평균보다 높았던 결과와 같습니다. "
                 f"조직감 상품의 상품당 판매량이 많은 결과는 MLB {S26} Rib 모델 판매율이 평균보다 낮았던 결과와 다릅니다. 티몰 상위 조직감 상품은 요가·애슬레저 브랜드의 고탄성 와이드 팬츠라 MLB 골지 팬츠와 쓰임이 다릅니다.",
         use=f"{PLAN} 중국 구성은 MLB 자사 판매로 정하고, 티몰 기모 결과는 {S27} RAW 기모 모델을 본발주에서 뺄지 정할 때 참고합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("기모", "조직", "Stretch", "Slim", "Over", "그래픽", "기능")] +
            [TE("Over", "n_pct", "상품 수 비중(%)"), TE("기모", "n_pct", "상품 수 비중(%)")],
         imgs=[x for k in ("기모", "Stretch") for x in tk(k)["top"][:2]], verdict={"기모": "같음", "트랙": "자료 없음", "레귤러": "자료 없음", "무게": "자료 없음"}),
    dict(src="무신사", title="무신사 트레이닝 팬츠 랭킹은 Sweatpants가 절반을 넘었고, Track Pants가 4분의 1 가까이 됐습니다",
         saw=f"무신사 트레이닝 팬츠 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 Sweatpants는 {f1(D_['sweatpants']['pct'])}%, Track Pants는 {f1(D_['track pants']['pct'])}%, Jogger Pants는 {f1(D_['Jogger Pants']['pct'])}%였습니다. "
             f"가격 가운데값은 Sweatpants {n0(D_['sweatpants']['price_med'])}원, Track Pants {n0(D_['track pants']['price_med'])}원, Jogger Pants {n0(D_['Jogger Pants']['price_med'])}원이었습니다. "
             f"상품명 키워드로는 기모가 {mu['kw'][mkn('기모')]}개로 가장 많았습니다.",
         compare=f"무신사 랭킹에서 Track Pants 비중이 큰 결과는 MLB {S26} track pants 모델 {trk['sale26']['n']}개의 판매율이 {f1(trk['sale26']['st'])}%로 트레이닝 팬츠 평균 {f1(sn['ALL'])}%보다 높았던 결과와 같습니다. "
                 f"그런데 MLB {PLAN} 기본 구성(RAW 모델)에는 track pants가 {f1(trk['mlb28'])}%입니다. MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 수요의 참고로만 씁니다.",
         use=f"{PLAN} 한국 시장 추가 모델은 track pants로 계산합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{disp(k)} 비중(%)") for k in ("sweatpants", "track pants", "Jogger Pants")] +
            [R(f"market.musinsa.design.{k}.price_med", f"{disp(k)} 가격 가운데값(원)") for k in ("sweatpants", "track pants", "Jogger Pants")] +
            [E(mu["kw"][mkn("기모")], "무신사 기모 상품 수", f"calc.market.musinsa.kw.{mkn('기모')}")],
         verdict={"기모": "같음", "트랙": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 기장과 촉감·소재가 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 기장이 {f1(rv['기장']['mention_pct'])}%, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, "
             f"두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"두께·계절감 후기가 많은 결과는 MLB {S26} 제품 무게감 Mid Light·Mid 모델의 판매율이 Heavy보다 높았던 결과와 함께 보면, 손님이 트레이닝 팬츠의 두께를 따진다는 뜻입니다.",
         use=f"{PLAN} 품평에서 모델마다 기장 편차와 원단 두께를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "기장", "촉감·소재", "두께·계절감")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"무게": "같음"}),
    dict(src="경쟁사", title="경쟁사 트레이닝 팬츠는 여유 핏이 7할이었고, 디자인은 Sweatpants·Jogger Pants·Track Pants 순이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 트레이닝 팬츠 상품 {n0(br['n'])}개에서 핏은 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%, 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 슬림 {f1(GM('fit', '슬림', '경쟁사'))}%였습니다. "
             f"디자인은 Sweatpants {f1(GM('design', 'sweatpants', '경쟁사'))}%, Jogger Pants {f1(GM('design', 'Jogger Pants', '경쟁사'))}%, Track Pants {f1(GM('design', 'track pants', '경쟁사'))}%였고, "
             f"상품명 키워드는 기모가 {f1(br['kw'][bkn('기모')]['pct'])}%, 그래픽이 {f1(br['kw'][bkn('그래픽')]['pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%, 레귤러 핏이 {f1(GA['fit']['레귤러']['mlb28'])}%로 경쟁사보다 여유 핏에 더 몰려 있습니다. "
                 f"Jogger Pants는 MLB {f1(jog['mlb28'])}%, Track Pants는 MLB {f1(trk['mlb28'])}%로 경쟁사보다 적습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 경쟁사 비중이 MLB보다 큰 Track Pants·Jogger Pants로 계산하고, 핏은 MLB 주력인 Semi Wide로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("design", "sweatpants", "경쟁사", "경쟁사 Sweatpants 비중(%)"), GE("design", "Jogger Pants", "경쟁사", "경쟁사 Jogger Pants 비중(%)"),
             GE("design", "track pants", "경쟁사", "경쟁사 Track Pants 비중(%)"), E(br["kw"][bkn("기모")]["pct"], "경쟁사 기모 비중(%)", f"calc.market.brands.kw.{bkn('기모')}.pct"),
             E(br["kw"][bkn("그래픽")]["pct"], "경쟁사 그래픽 비중(%)", f"calc.market.brands.kw.{bkn('그래픽')}.pct")],
         verdict={"트랙": "같음", "레귤러": "같음", "기모": "자료 없음"}),
    dict(src="인스타", title="인스타 착장 게시물의 트레이닝 팬츠는 Sweatpants가 3분의 2였고, 거의 모두 여유 핏 긴 기장이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Sweatpants는 {f1(ig['design']['dist']['sweatpants'])}%, "
             f"Track Pants는 {f1(ig['design']['dist']['track pants'])}%, Pajama Pants는 {f1(ig['design']['dist']['Pajama Pants'])}%, Jogger Pants는 {f1(ig['design']['dist']['Jogger Pants'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 Track Pants 비중은 MLB {PLAN} 기본 구성의 Track Pants 비중({f1(trk['mlb28'])}%)보다 크고, 여유 핏이 대부분인 결과는 MLB 기본 구성의 Wide·Semi Wide 중심과 같습니다. "
                 f"Pajama Pants는 인스타·RED에서만 나오고 경쟁사 카탈로그에는 없습니다.",
         use=f"{PLAN} 기본 구성의 Semi Wide·Wide는 유지하고, Track Pants는 시장 추가 시험 물량으로 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{disp(k)} 비중(%)") for k in ("sweatpants", "track pants", "Pajama Pants", "Jogger Pants")] +
            [R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)")],
         verdict={"트랙": "같음", "레귤러": "다름"}),
    dict(src="RED", title="RED 착장 게시물도 Sweatpants가 4분의 3이었고, 컬러는 grey가 가장 많았습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Sweatpants는 {f1(rd['design']['dist']['sweatpants'])}%, "
             f"Pajama Pants는 {f1(rd['design']['dist']['Pajama Pants'])}%, Track Pants는 {f1(rd['design']['dist']['track pants'])}%였고, 여유(세미오버 이상) 핏은 {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다. "
             f"조직은 Jersey {f1(rd['mat']['dist']['jersey'])}%, Fleece {f1(rd['mat']['dist']['fleece'])}%였고, 컬러는 grey {f1(rd['color']['dist']['grey'])}%, white {f1(rd['color']['dist']['white'])}%, black {f1(rd['color']['dist']['black'])}%였습니다.",
         compare=f"RED Fleece 비중({f1(rd['mat']['dist']['fleece'])}%)은 MLB {PLAN} 기본 구성의 Fleece 비중({f1(GA['mat']['fleece']['mlb28'])}%)보다 작습니다. "
                 f"RED Track Pants 비중도 인스타·경쟁사보다 작아, 중국 Track Pants 추가 근거는 경쟁사·인스타보다 약합니다.",
         use=f"중국 {PLAN} 시장 추가 Track Pants는 시험 물량 상한 안에서만 넣고, Fleece 모델 수는 PART 5에서 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {disp(k)} 비중(%)") for k in ("sweatpants", "Pajama Pants", "track pants")] +
            [R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.mat.dist.jersey", "RED Jersey 비중(%)"), R("market.red.season.mat.dist.fleece", "RED Fleece 비중(%)")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("grey", "white", "black")],
         verdict={"트랙": "다름", "레귤러": "다름", "기모": "다름"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 '부드럽고 편하다'가 가장 많았고, 불만은 '보풀·올 뜯김·변형'과 '품이 크고 부해 보인다'가 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(트레이닝 팬츠 {vc['n_styles']}개 스타일)에서 칭찬은 '촉감이 부드럽고 편하다(手感柔软舒适)'가 {posev('面料与做工', 0)}건, "
             f"'색이 무난해 잘 어울린다(颜色百搭耐看)'가 {posev('配色', 0)}건, '따뜻하다(保暖性好)'가 {posev('保暖', 0)}건이었습니다. "
             f"불만은 '보풀·올 뜯김·변형(耐用性差)'이 {cross0['top_neg']['n']}건으로 가장 많았고, '품이 크고 부해 보인다(版型偏宽大/显蓬)'가 {negev('版型', 0)}건, '체형을 탄다(挑身材)'가 {negev('版型', 1)}건, "
             f"'디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, '기장이 맞지 않는다(长度不合适)'가 {negev('衣长', 0)}건이었습니다.",
         compare=f"'품이 크고 부해 보인다' 불만은 MLB {PLAN} 기본 구성이 여유 핏에 몰려 있는 것과 부딪힙니다. 그러나 MLB {S26} Curved Wide 모델 판매율({f1(cw['cy_st'])}%)은 평균보다 높았습니다. "
                 "보풀·올 뜯김 불만이 가장 많은 결과는 Fleece·Velour처럼 기모가 긴 조직을 늘린 27F RAW에서 더 커질 수 있는 위험입니다.",
         use=f"{PLAN} 중국 본발주 전에 Fleece·Velour 모델의 보풀 시험 결과를 확인하고, 중국 Wide 핏 모델은 통 너비를 품평에서 다시 봅니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), PE("面料与做工", 0, "촉감 칭찬 수"), PE("配色", 0, "컬러 칭찬 수"), PE("保暖", 0, "보온 칭찬 수"),
             E(cross0["top_neg"]["n"], "보풀·변형 불만 수", "calc.market.voc_cn.cross.0.rows.0.top_neg.n"), NE("版型", 0, "부해 보인다 불만 수"), NE("版型", 1, "체형을 탄다 불만 수"),
             NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"), NE("衣长", 0, "기장 불만 수")],
         verdict={"레귤러": "같음", "기모": "다름"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = grade_claims([
    dict(key="트랙", claim="Track Pants는 시장 비중보다 MLB 구성이 작다", own=f"{S26} track pants 모델 {trk['sale26']['n']}개 판매율 {f1(trk['sale26']['st'])}%(평균 {f1(sn['ALL'])}%)",
         action="Track Pants 시장 추가 모델을 시험 물량으로 계산"),
    dict(key="기모", claim="기모(브러쉬드) 트레이닝 팬츠는 상품당 판매량이 많다", own=f"{S26} 한국 Heavy × Brushed French Terry 조합만 높음({S26}만)", action=f"{S27} RAW 기모 모델은 유지하고 Fleece 모델 수는 PART 5에서 점검"),
    dict(key="레귤러", claim="레귤러 핏은 시장 비중보다 MLB 구성이 작다", own=f"{S26} Straight·Comfortable 모델 판매율은 평균과 비슷함", action="핏은 바꾸지 않음"),
    dict(key="무게", claim="두께가 중간인 트레이닝 팬츠가 더 잘 팔린다", own=f"{S26} Mid Light {f1(mdl['cy_st'])}%·Mid {f1(mid['cy_st'])}%가 Heavy {f1(hv['cy_st'])}%보다 높음",
         action=f"{S27} RAW에서 Heavy를 {hv['cy_n']}개에서 {hv['ny_n']}개로 줄인 방향 유지"),
], p2)

# ── PART 4 구성 · 컬러 · 칸별 순위 ─────────────────────────────────
P4 = X.p4()
rec_groups = X.rec_groups(order=("Sportive", "Wellness", "Oldmoney", "Street"),
                          titles={"Sportive": "Sportive 기본 와이드·조거 팬츠", "Wellness": "Wellness 여성 팬츠", "Oldmoney": "Oldmoney 조직감 팬츠", "Street": "Street 여성 팬츠"})
rec_intro = X.rec_intro()
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block(voc_neg=(f"중국 매장에서는 '색이 무난해 잘 어울린다' 칭찬이 {posev('配色', 0)}건으로 두 번째로 많았습니다.", [PE("配色", 0, "컬러 칭찬 수")]))
if _mc:
    color_blocks.append(_mc)
CO = X.C["color"]
gK, gC = X.FV("KOR", "grey", "st"), X.FV("CHN", "grey", "st")
top_color = dict(text=f"grey 컬러 단위의 {S26} 판매율이 한국 {f1(gK)}%, 중국 {f1(gC)}%로 두 지역 모두 평균({f1(CO['region']['KOR']['avg'])}%, {f1(CO['region']['CHN']['avg'])}%)보다 낮고 {S25}에도 같은 쪽이었기 때문에, "
                      f"인스타·RED에서 grey 게시물이 가장 많더라도 {PLAN} 본발주에서 grey 비중을 늘리지 않습니다. {S27} RAW에는 아직 컬러 발주가 없어 컬러 비중은 본발주 때 정합니다.",
                 ev=[X.FR("KOR", "grey", "st", f"{S26} 판매율"), X.FR("CHN", "grey", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율")])
col_rank = X.col_rank({"PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직", "RA": "텍스처(Ra)", "SLOT1_NM": "시즌감"})

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
mf = X.combo("ALL", "Mid × Fall")[1]
hft = X.combo("ALL", "Heavy × French Terry")[1]
up_txt = "·".join(up_ls)
LSR = {r["value"]: r for r in X.rows("lifestyle")}
top_new = [
    dict(text=f"{S26A} 트레이닝 팬츠 판매율이 {f1(sn['ALL'])}%로 {SW} {f1(sw['ALL'])}%보다 높고, 라이프스타일별로는 "
              + "·".join(f"{v} {f1(LSR[v]['cy_st'])}%({SW} {f1(LSR[v]['ly_sw_st'])}%)" for v in up_ls) + f"가 {SW}보다 높고 "
              + "·".join(f"{v} {f1(LSR[v]['cy_st'])}%({SW} {f1(LSR[v]['ly_sw_st'])}%)" for v in dn_ls) + "만 낮기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 그대로 추천하고 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다. {S27} RAW에는 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=X.now_ev[:1] + X.sw_ev[:1] + CE("rec", "up") + [x for v in up_ls + dn_ls for x in AXE("lifestyle", v, "cy_st", "ly_sw_st")]),
    dict(text=f"제품 무게감 Mid × 시즌감 Fall 조합 모델 {mf['n']}개의 판매율이 {S26} {f1(mf['st'])}%, {S25} 마감 {f1(mf['ly_st'])}%로 두 해 모두 평균보다 높았고 Heavy 모델은 {f1(hv['cy_st'])}%로 낮았기 때문에, "
              f"{S27} RAW에서 Heavy를 {S26} {hv['cy_n']}개에서 {hv['ny_n']}개로 줄이고 Mid Light를 {mdl['cy_n']}개에서 {mdl['ny_n']}개로 늘린 방향을 유지합니다. "
              f"다만 두 해 모두 판매율이 낮았던 텍스처 {RA3} 모델이 {ra3['ALL']['n']}개에서 {ra3['ny_n']}개로 늘어 본발주 전에 다시 봅니다.",
         ev=[X.CR("ALL", "Mid × Fall", "n", f"{S26} 모델 수"), X.CR("ALL", "Mid × Fall", "st", f"{S26} 판매율"), X.CR("ALL", "Mid × Fall", "ly_st", f"{S25} 마감 판매율")] +
            AXE("PRDT_WEIGHT", "Heavy", "cy_st", "cy_n", "ny_n") + AXE("PRDT_WEIGHT", "Mid Light", "cy_n", "ny_n") +
            [X.SR("RA", RA3, "ALL", "n", f"{S26} 모델 수"), R(f"own.singles.RA.{RA3}.ny_n", f"{RA3} · {S27} RAW 모델 수")]),
    top_color,
    dict(text=f"중국 {S26} 판매율이 {f1(sn['CHN'])}%로 {SW} {f1(sw['CHN'])}%보다 높은 반면 한국은 {f1(sn['KOR'])}%로 {SW} {f1(sw['KOR'])}%보다 낮기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정합니다.",
         ev=[X.now_ev[2], X.sw_ev[2], X.now_ev[1], X.sw_ev[1], X.ord_ev[0]]),
]

adds_seg, adds_ev = X.adds_text({"track pants": "Track Pants", "Jogger Pants": "Jogger Pants"})
p5 = [
    dict(text=f"텍스처 {RA3} 모델은 {S26} {ra3['ALL']['n']}개의 판매율이 {f1(ra3['ALL']['st'])}%로 트레이닝 팬츠 평균 {f1(O['avg']['ALL'])}%보다 낮았고 {S25} 마감에도 평균보다 낮았는데, {S27} RAW에는 {ra3['ny_n']}개가 있습니다. "
              f"Fleece도 {S26} 모델 {fl['cy_n']}개의 판매율이 {f1(fl['cy_st'])}%였는데 {S27} RAW에는 {fl['ny_n']}개가 있습니다. "
              f"{CHK} 판매율에서 {RA3}·Fleece 모델 판매율이 다시 평균보다 낮으면, 이 모델들을 본발주에서 줄일지 정합니다.",
         ev=[X.SR("RA", RA3, "ALL", "n", f"{S26} 모델 수"), X.SR("RA", RA3, "ALL", "st", f"{S26} 판매율"), R("own.avg.ALL", f"전체 {S26} 평균 판매율"), R(f"own.singles.RA.{RA3}.ny_n", f"{RA3} · {S27} RAW 모델 수")] +
            AXE("WEAVE", "Fleece", "cy_n", "cy_st", "ny_n")),
    dict(text=f"조직 Double Knit는 {S26} 모델 {dk['cy_n']}개의 판매율이 {f1(dk['cy_st'])}%로 조직 중 가장 높았지만, {S25} 마감 판매율은 {f1(dks['ALL']['ly_st'])}%로 {S25} 평균 {f1(O['ly_avg']['ALL'])}%보다 낮았습니다. "
              f"{S27} RAW의 Double Knit 모델은 {dk['ny_n']}개입니다. 두 해 결과가 엇갈려 지금은 모델을 더 넣지 않고, {CHK} 판매율을 보고 본발주에서 늘릴지 정합니다.",
         ev=AXE("WEAVE", "Double Knit", "cy_n", "cy_st", "ny_n") + [X.SR("WEAVE", "Double Knit", "ALL", "ly_st", f"{S25} 마감 판매율"), R("own.ly_avg.ALL", f"전체 {S25} 마감 평균 판매율")]),
    dict(text=f"시장 추가 계산은 {X.add_n}개 모델을 냈습니다. 시험 물량 상한은 " + ", ".join(adds_seg) + "입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {S27} 선발주에 더하지 않은 따로 둔 상한입니다. "
              f"{S26} track pants 모델 {trk['sale26']['n']}개의 판매율이 {f1(trk['sale26']['st'])}%로 평균보다 높았다는 점이 Track Pants 추가의 자사 근거입니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=adds_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(trk["sale26"]["n"], f"{S26} track pants 모델 수", "gap.axes.design.track pants.sale26.n"),
                       E(trk["sale26"]["st"], f"{S26} track pants 판매율", "gap.axes.design.track pants.sale26.st"), E(1, "줄일 때 모델 수", "결정 대안")]),
    X.p5_tail(),
]
gaps = X.gaps_base() + [f"{S26}·{S27} 모두 기장·넥·형태·그래픽 칸이 TBA라 이 칸들로는 판정하지 못했고, {S27} RAW의 가격 칸도 비어 있습니다.",
                        "티몰 상위 상품에는 요가·애슬레저 브랜드의 고탄성 팬츠가 많아 MLB 트레이닝 팬츠와 쓰임이 다른 상품이 섞여 있습니다."]

head_lines = [
    f"{S26A} 트레이닝 팬츠 판매율이 {SW}보다 {f1(abs(sn['ALL'] - sw['ALL']))}%p 높고 제품 무게감 Mid × 시즌감 Fall 모델이 두 해 모두 평균보다 잘 팔렸기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 추천하고 이 조합의 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
    f"· 물량 — {S27} RAW에는 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 중국 판매율은 {f1(sn['CHN'])}%로 {SW}보다 높고, 한국 판매율은 {f1(sn['KOR'])}%로 {SW}보다 낮습니다.",
    f"· 점검 — 두 해 모두 판매율이 낮았던 {RA3} 모델이 {ra3['ALL']['n']}개에서 {ra3['ny_n']}개로, {S26} 판매율이 낮았던 Fleece 모델이 {fl['cy_n']}개에서 {fl['ny_n']}개로 늘어 본발주 전에 다시 봅니다.",
    f"· 시장 — {S26} track pants 판매율이 {f1(trk['sale26']['st'])}%로 평균보다 높은데 {S27} RAW에는 track pants가 없어, Track Pants를 시험 물량으로 추가합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[X.now_ev[0], X.sw_ev[0], E(round(abs(sn['ALL'] - sw['ALL']), 1), f"{S26} 지금과 {SW} 판매율 차이(%p)", "계산: summary.TTL.cy.st - ly_same_week.st")] + CE("rec", "up") +
                   [X.now_ev[2], X.now_ev[1], X.SR("RA", RA3, "ALL", "n", f"{S26} 모델 수"), R(f"own.singles.RA.{RA3}.ny_n", f"{RA3} · {S27} RAW 모델 수")] + AXE("WEAVE", "Fleece", "cy_n", "ny_n") +
                   [E(trk["sale26"]["st"], f"{S26} track pants 판매율", "gap.axes.design.track pants.sale26.st")])

# ── AI 판단 카드(옛 FW 원고 insights)의 "그래서" 줄 — 새 판 계획(RAW 유지·본발주 우선 후보·시장 추가·PART 5 결정)에 맞춰 다시 씀 ──
up_sp = [m for m in X.up_m if m["lifestyle"] == "Sportive"]
up_wc = [m for m in X.up_m if m["lifestyle"] == "Wellness" and m["fit"] == "Curved Wide"]
isp = next(i for i, a in enumerate(X.ADDS) if a["lifestyle"] == "Sportive")
pr_tba = AXR("PRICE_BAND", "TBA")["ny_n"]
insight_so = {
    "I1": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 모두 추천하고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. "
                    f"한국 판매율은 {SW}보다 낮아, 한국 본발주는 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 줄일지를 한국 마감 판매율로 정합니다.",
               ev=CE("n27") + [X.ord_ev[0]]),
    "I4": dict(text=f"{S27} RAW의 Double Knit 모델 {dk['ny_n']}개는 그대로 두고, Double Knit 모델을 더 넣을지는 {S25} 마감 판매율이 평균보다 낮았던 점을 함께 보고 {CHK} 판매율로 정합니다.",
               ev=AXE("WEAVE", "Double Knit", "ny_n")),
    "I3": dict(text=f"{S27} RAW의 Fleece 모델 {fl['ny_n']}개는 {PLAN} 구성에서 빼지 않고, {CHK} 판매율을 보고 본발주 물량을 정합니다.",
               ev=AXE("WEAVE", "Fleece", "ny_n")),
    "I4#2": dict(text=f"Sportive 확대 후보 {len(up_sp)}개는 {PLAN} 본발주 우선 후보로 두고, 이와 별도로 Sportive에는 시장에 많은 Track Pants {X.ADDS[isp]['n']}개를 시험 물량으로 추가합니다.",
                 ev=[E(len(up_sp), "Sportive 확대 후보 모델 수", "calc.models27 (센 수)"), X.AEV(isp, "n", "Sportive 시장 추가 모델 수")]),
    "I5": dict(text=f"{PLAN} 컬러는 black을 기본으로 두고, 인스타 grey 비중만 보고 grey 컬러를 늘리지 않습니다. {S27} RAW에는 아직 컬러 발주가 없어 컬러 비중은 본발주 때 정합니다.", ev=[]),
    "I6": dict(text=f"Rib·Velour 계열과 스커트 레이어드 모델은 {S27} RAW대로 두되, {CHK} 판매율이 트레이닝 팬츠 평균보다 낮으면 본발주에서 뺄 후보로 봅니다.", ev=[]),
    "I7": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. {S27} RAW 모델 {pr_tba}개의 가격 칸이 아직 비어 있어, 정가는 {S26}에 잘 팔린 모델의 가격대를 기준으로 정합니다.",
               ev=[AX("PRICE_BAND", "TBA", "ny_n", f"가격 칸이 빈 {S27} RAW 모델 수")]),
    "I8": dict(text=f"{S27} RAW의 Curved Wide 모델 {cw['ny_n']}개는 그대로 두고, Wellness × Curved Wide 확대 후보 {len(up_wc)}개를 {PLAN} 본발주 우선 후보로 둡니다.",
               ev=AXE("FIT_INFO1", "Curved Wide", "ny_n") + [E(len(up_wc), "Wellness × Curved Wide 확대 후보 모델 수", "calc.models27 (센 수)")]),
}
# 옛 FW 원고에서 넘어온 화면 문장 중 문장 명확성 금지 표현(clarity_check)을 뜻·숫자를 바꾸지 않고 고친 표(override·r84 단계 FW에서 적용)
fw_fix = [
]

out = dict(stem="PT", title=f"PT {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="제품 무게감",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=P4, p5=p5, gaps=gaps, rules=X.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 {RA3} 모델 {ra3['ny_n']}개와 Fleece 모델 {fl['ny_n']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 줄입니다"],
                    recommend=f"{CHK} 판매율을 보고 줄입니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {X.add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[2]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finalize(X, out)
