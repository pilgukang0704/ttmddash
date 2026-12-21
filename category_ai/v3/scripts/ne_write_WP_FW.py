"""12/21 새 판 WP(우븐 팬츠) FW 원고 — ne_write_PT_FW.py와 같은 틀. 공용 도구는 scripts/ne_fw_lower.py.
28S 원고 생성기(ne_write_WP.py → WP_28S)와 따로 돈다. 이 파일은 analysis/new/WP.json 만 쓴다.
WP 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 27F RAW 모델 60개, 27F 선발주는 아직 0개(한국·중국 모두). 물량은 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 판정: 확대 후보 12개(원사 160D × 시즌감 Fall · 82D × Early Fall), 제외 후보 6개(Fall × Twill), 지역 재배정 4개(Late Winter: 한국 높음·중국 낮음), 사양 변경 1개.
- 26F 판매율은 25F 같은 주보다 조금 낮고(판매량은 늘었다), Street만 25F 같은 주보다 높다. Wellness·Sportive는 크게 낮은데 27F RAW에서 Wellness 8→14개, Oldmoney 3→11개로 늘었다.
- 27F RAW는 두 해 모두 높았던 160D를 7→4개로 줄이고, 두 해 모두 낮았던 Twill을 6→17개로 늘렸다 → PART 5 점검.
- 시장(무신사·인스타·RED·경쟁사)은 Tailored Trousers가 가장 많고 MLB 27F RAW에는 없다(MLB는 Chino 57%) → 시장 추가 Tailored Trousers. 다만 26F 레귤러 핏 모델 2개 판매율은 낮았다.
- 옛 FW 원고(analysis/WP.json) AI 판단 카드 id I1~I6.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=WP python scripts/ne_write_WP_FW.py  →  analysis/new/WP.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_fw_lower import Ctx, f1, n0, md, disp, grade_claims, finalize, RN_

X = Ctx("WP", "우븐 팬츠")
E, R, AX, AXR, AXE, CE = X.E, X.R, X.AX, X.AXR, X.AXE, X.CE
S26, S25, S27, PLAN, BORD, SW, S26A, CHK, WK = X.S26, X.S25, X.S27, X.PLAN, X.BORD, X.SW, X.S26A, X.CHK, X.WK
O, MK, G, CNT = X.O, X.MK, X.G, X.CNT
sn, sw, sc, yoy = X.st_now, X.st_sw, X.st_cl, X.yoy
GA, GM, GE, G28 = X.GA, X.GM, X.GE, X.G28
SV, SR = X.SV, X.SR

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = X.p1_intro("원사 굵기, 광택, 텍스처(Ra), 조직, 시즌감")
p1_method = X.p1_method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
LSR = {r["value"]: r for r in X.rows("lifestyle")}
wel, spo, old = LSR["Wellness"], LSR["Sportive"], LSR["Oldmoney"]
twl, pln, rip = AXR("WEAVE", "Twill"), AXR("WEAVE", "Plain"), AXR("WEAVE", "Ripstop")
cw, fwd, wd = AXR("FIT_INFO1", "Curved Wide"), AXR("FIT_INFO1", "Feminine Wide"), AXR("FIT_INFO1", "Wide")
d160, d82, d70 = (O["singles"]["DENIER_YARN"][v] for v in ("160D", "82D", "70D"))
matt = O["singles"]["GU"]["Matt"]
lw = O["singles"]["SLOT1_NM"]["Late Winter"]
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=6,
                     extra=(f"{S26} 판매율이 가장 낮았던 축의 Feminine Wide는 {S27} RAW에서 {fwd['cy_n']}개에서 {fwd['ny_n']}개로 줄었고, 판매율이 높았던 Curved Wide는 {cw['cy_n']}개에서 {cw['ny_n']}개로 늘었습니다.",
                            AXE("FIT_INFO1", "Feminine Wide", "cy_n", "ny_n") + AXE("FIT_INFO1", "Curved Wide", "cy_n", "ny_n")))
wv_b = X.axis_block("WEAVE", "조직", tag=f"조직 · {S27} RAW 변화", top=5,
                    extra=(f"{S26} 판매율이 {f1(twl['cy_st'])}%로 낮았던 Twill은 {S27} RAW에서 {twl['cy_n']}개에서 {twl['ny_n']}개로 늘었습니다.",
                           AXE("WEAVE", "Twill", "cy_st", "cy_n", "ny_n")))
slot_b = X.axis_block("SLOT1_NM", "시즌감", tag=f"시즌감 · {SW} 대비",
                      extra=(f"Winter·Late Winter 모델은 Fall 모델보다 늦게 들어와 {WK} 기준 판매 기간이 짧으므로, 시즌감 판매율 차이에는 입고 시점 차이도 섞여 있습니다.", []))
singles = [b for b in (ls_b, fit_b, wv_b, slot_b, X.single_sure("DENIER_YARN", "160D", "원사 160D"), X.single_sure("WEAVE", "Twill", "조직 Twill"),
                       X.single_sure("GU", "Matt", "광택 Matt"), X.single_sure("SLOT1_NM", "Late Winter", "시즌감 Late Winter")) if b]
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
tlr, chn, cgo = (GA["design"][v] for v in ("Tailored Trousers", "Chino Pants", "cargo pants"))
reg_fit = GA["fit"]["레귤러"]
iwin = X.iwin
lwK, lwC = lw["KOR"], lw["CHN"]

p2 = [
    dict(src="티몰", title="티몰에서는 기모(加绒) 우븐 팬츠의 상품당 판매량이 평균보다 크게 많았고, 기능·조직감 상품은 평균보다 적었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 우븐 팬츠 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 기모(加绒·磨毛) {tk('기모')['per_vs_all']}, 크롭(短款) {tk('크롭')['per_vs_all']}, 그래픽(印花·字母) {tk('그래픽')['per_vs_all']}, 스트레치(弹力) {tk('Stretch')['per_vs_all']}, "
             f"여유 핏(宽松) {tk('Over')['per_vs_all']}이었고, 기능(速干·凉感) {tk('기능')['per_vs_all']}, 조직감(华夫·罗纹·提花) {tk('조직')['per_vs_all']}이었습니다. "
             f"상품 수로는 여유 핏 상품이 {f1(tk('Over')['n_pct'])}%, 기모 상품이 {f1(tk('기모')['n_pct'])}%였습니다.",
         compare=f"티몰 기모 상품의 상품당 판매량이 많은 결과는 MLB {S26} 중국 결과와 다릅니다. 기모 모델이 많은 시즌감 Late Winter의 중국 판매율은 {f1(lwC['st'])}%로 중국 평균 {f1(O['avg']['CHN'])}%보다 낮았고, "
                 f"한국은 {f1(lwK['st'])}%로 한국 평균 {f1(O['avg']['KOR'])}%보다 높았습니다.",
         use=f"{PLAN} 중국 구성은 MLB 자사 판매로 정하고, 티몰 기모 결과는 중국 Late Winter 기모 모델 수를 정할 때 참고만 합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("기모", "크롭", "그래픽", "Stretch", "Over", "기능", "조직")] +
            [TE("Over", "n_pct", "상품 수 비중(%)"), TE("기모", "n_pct", "상품 수 비중(%)"),
             SR("SLOT1_NM", "Late Winter", "CHN", "st", f"{S26} 판매율"), R("own.avg.CHN", f"중국 {S26} 평균 판매율"),
             SR("SLOT1_NM", "Late Winter", "KOR", "st", f"{S26} 판매율"), R("own.avg.KOR", f"한국 {S26} 평균 판매율")],
         imgs=[x for k in ("기모", "Over") for x in tk(k)["top"][:2]], verdict={"기모": "다름", "테일러드": "자료 없음", "레귤러": "자료 없음"}),
    dict(src="무신사", title="무신사 우븐 팬츠 랭킹은 Tailored Trousers가 4분의 1로 가장 많았고, MLB 주력인 Chino Pants는 7%대였습니다",
         saw=f"무신사 우븐 팬츠 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 Tailored Trousers는 {f1(D_['Tailored Trousers']['pct'])}%, Pleated Trousers는 {f1(D_['Pleated Trousers']['pct'])}%, "
             f"Cargo Pants는 {f1(D_['cargo pants']['pct'])}%, Barrel-leg Pants는 {f1(D_['Barrel-leg Pants']['pct'])}%, Chino Pants는 {f1(D_['Chino Pants']['pct'])}%였습니다. "
             f"가격 가운데값은 Tailored Trousers {n0(D_['Tailored Trousers']['price_med'])}원, Cargo Pants {n0(D_['cargo pants']['price_med'])}원이었고, 상품명 키워드로는 기모가 {mu['kw'][mkn('기모')]}개로 가장 많았습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 Chino Pants가 {f1(chn['mlb28'])}%, Cargo Pants가 {f1(cgo['mlb28'])}%이고 Tailored Trousers는 {f1(tlr['mlb28'])}%입니다. "
                 "MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 수요의 참고로만 씁니다.",
         use=f"{PLAN} 한국 시장 추가 모델은 Tailored Trousers로 계산합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{disp(k)} 비중(%)") for k in ("Tailored Trousers", "Pleated Trousers", "cargo pants", "Barrel-leg Pants", "Chino Pants")] +
            [R(f"market.musinsa.design.{k}.price_med", f"{disp(k)} 가격 가운데값(원)") for k in ("Tailored Trousers", "cargo pants")] +
            [E(mu["kw"][mkn("기모")], "무신사 기모 상품 수", f"calc.market.musinsa.kw.{mkn('기모')}"),
             G28("design", "Chino Pants", "MLB Chino Pants 비중(%)"), G28("design", "cargo pants", "MLB Cargo Pants 비중(%)"), G28("design", "Tailored Trousers", "MLB Tailored Trousers 비중(%)")],
         verdict={"테일러드": "같음", "기모": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 색상과 기장이 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%, "
             f"두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"기장 후기가 4분의 1을 넘지만 MLB {S27} RAW는 기장 칸이 거의 모두 비어 있어, 기장 결과를 MLB 모델과 맞춰 보지 못했습니다.",
         use=f"{PLAN} 품평에서 모델마다 기장과 원단 두께를 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "기장", "두께·계절감")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 우븐 팬츠는 여유 핏이 6할, 레귤러 핏이 3할이었고, 디자인은 Tailored Trousers가 가장 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 우븐 팬츠 상품 {n0(br['n'])}개에서 핏은 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%, 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 슬림 {f1(GM('fit', '슬림', '경쟁사'))}%였습니다. "
             f"디자인은 Tailored Trousers {f1(GM('design', 'Tailored Trousers', '경쟁사'))}%, Technical Pants {f1(GM('design', 'Technical Pants', '경쟁사'))}%, Pull-On Trousers {f1(GM('design', 'Pull-On Trousers', '경쟁사'))}%, "
             f"Cargo Pants {f1(GM('design', 'cargo pants', '경쟁사'))}%였고, Chino Pants는 {f1(GM('design', 'Chino Pants', '경쟁사'))}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%, 레귤러 핏이 {f1(reg_fit['mlb28'])}%로 경쟁사보다 여유 핏에 더 몰려 있습니다. "
                 f"다만 MLB {S26} 레귤러 핏 모델 {reg_fit['sale26']['n']}개의 판매율은 {f1(reg_fit['sale26']['st'])}%로 우븐 팬츠 평균 {f1(sn['ALL'])}%보다 낮았습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 경쟁사 비중이 MLB보다 큰 Tailored Trousers로 계산하되, 레귤러 핏의 자사 판매 근거가 약해 시험 물량 상한 안에서만 넣습니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)")] +
            [GE("design", k, "경쟁사", f"경쟁사 {disp(k)} 비중(%)") for k in ("Tailored Trousers", "Technical Pants", "Pull-On Trousers", "cargo pants", "Chino Pants")] +
            [G28("fit", "여유(세미오버+)", "MLB 여유 핏 비중(%)"), G28("fit", "레귤러", "MLB 레귤러 핏 비중(%)"),
             E(reg_fit["sale26"]["n"], f"{S26} 레귤러 핏 모델 수", "gap.axes.fit.레귤러.sale26.n"), E(reg_fit["sale26"]["st"], f"{S26} 레귤러 핏 판매율", "gap.axes.fit.레귤러.sale26.st"), R("own.avg.ALL", f"전체 {S26} 평균 판매율")],
         verdict={"테일러드": "같음", "레귤러": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 우븐 팬츠는 Tailored Trousers가 절반에 가까웠고, 거의 모두 여유 핏이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Tailored Trousers는 {f1(ig['design']['dist']['Tailored Trousers'])}%, "
             f"Cargo Pants는 {f1(ig['design']['dist']['cargo pants'])}%, Chino Pants는 {f1(ig['design']['dist']['Chino Pants'])}%, Palazzo Pants는 {f1(ig['design']['dist']['Palazzo Pants'])}%였습니다. "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 레귤러 핏은 {f1(ig['fit']['dist']['레귤러'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타 Tailored Trousers 비중은 MLB {PLAN} 기본 구성의 Tailored Trousers 비중({f1(tlr['mlb28'])}%)보다 크고, 여유 핏이 대부분인 결과는 MLB 기본 구성의 Wide·Curved Wide 중심과 같습니다.",
         use=f"{PLAN} 기본 구성의 Wide·Curved Wide는 유지하고, Tailored Trousers는 시장 추가 시험 물량으로 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{disp(k)} 비중(%)") for k in ("Tailored Trousers", "cargo pants", "Chino Pants", "Palazzo Pants")] +
            [R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"),
             G28("design", "Tailored Trousers", "MLB Tailored Trousers 비중(%)")],
         verdict={"테일러드": "같음", "레귤러": "다름"}),
    dict(src="RED", title="RED 착장 게시물은 Cargo Pants와 Tailored Trousers가 많았고, 컬러는 grey·black·beige 순이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Cargo Pants는 {f1(rd['design']['dist']['cargo pants'])}%, "
             f"Tailored Trousers는 {f1(rd['design']['dist']['Tailored Trousers'])}%, Pleated Trousers는 {f1(rd['design']['dist']['Pleated Trousers'])}%였고, 여유(세미오버 이상) 핏은 {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다. "
             f"소재는 Plain Woven {f1(rd['mat']['dist']['plain_woven'])}%, Tailored Cloth {f1(rd['mat']['dist']['tailored_cloth'])}%, Corduroy {f1(rd['mat']['dist']['corduroy'])}%였고, "
             f"컬러는 grey {f1(rd['color']['dist']['grey'])}%, black {f1(rd['color']['dist']['black'])}%, beige {f1(rd['color']['dist']['beige'])}%였습니다.",
         compare=f"RED Cargo Pants 비중은 MLB {PLAN} 기본 구성의 Cargo Pants 비중({f1(cgo['mlb28'])}%)과 비슷하고, Tailored Trousers는 MLB 기본 구성에 없습니다. "
                 "RED에서 grey 게시물이 가장 많지만, MLB 중국 grey 컬러 단위 판매율은 중국 평균보다 낮았습니다(PART 4 컬러).",
         use=f"중국 {PLAN} 시장 추가 Tailored Trousers는 시험 물량 상한 안에서만 넣고, grey 컬러는 RED 게시물 비중만 보고 늘리지 않습니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {disp(k)} 비중(%)") for k in ("cargo pants", "Tailored Trousers", "Pleated Trousers")] +
            [R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)")] +
            [R(f"market.red.season.mat.dist.{k}", f"RED {disp(k)} 비중(%)") for k in ("plain_woven", "tailored_cloth", "corduroy")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("grey", "black", "beige")] + [G28("design", "cargo pants", "MLB Cargo Pants 비중(%)")],
         verdict={"테일러드": "같음", "레귤러": "다름"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 '바람을 막고 물이 잘 스미지 않는다'와 '부드럽고 편하다'가 가장 많았고, 불만은 '체형을 탄다'가 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(우븐 팬츠 {vc['n_styles']}개 스타일)에서 칭찬은 '바람을 막고 물이 잘 스미지 않는다(防风防泼水)'가 {posev('防风防护与功能', 0)}건, "
             f"'촉감이 부드럽고 편하다(手感柔软舒适)'가 {posev('面料与做工', 0)}건, '색이 무난해 잘 어울린다(颜色百搭耐看)'가 {posev('配色', 0)}건이었습니다. "
             f"불만은 '체형·키를 탄다(挑身材)'가 {negev('版型', 0)}건으로 가장 많았고, '신축성이 부족해 답답하다(弹力不足)'가 {negev('版型', 1)}건, '품이 크고 부해 보인다(版型偏宽大)'가 {negev('版型', 2)}건, "
             f"'디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건이었습니다.",
         compare=f"방풍·발수 칭찬이 가장 많은 결과는 MLB {S26} 중국 판매율이 높았던 82D × Early Fall 조합(파라슈트·경량 카고 모델)과 같습니다. "
                 "'체형을 탄다'·'품이 부해 보인다' 불만은 MLB 기본 구성이 여유 핏에 몰려 있는 것과 부딪힙니다.",
         use=f"{PLAN} 중국 본발주에서는 방풍·발수 기능이 있는 경량 모델을 우선 후보로 보고, 여유 핏 모델은 품평에서 통 너비와 기장을 다시 봅니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), PE("防风防护与功能", 0, "방풍·발수 칭찬 수"), PE("面料与做工", 0, "촉감 칭찬 수"),
             PE("配色", 0, "컬러 칭찬 수"), NE("版型", 0, "체형을 탄다 불만 수"), NE("版型", 1, "신축성 부족 불만 수"), NE("版型", 2, "부해 보인다 불만 수"), NE("设计辨识度", 0, "디자인이 비슷하다 불만 수")],
         verdict={"레귤러": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = grade_claims([
    dict(key="테일러드", claim="Tailored Trousers는 시장 비중보다 MLB 구성이 작다", own=f"{S26}에 Tailored Trousers 모델 없음(자사 근거 없음)",
         action="Tailored Trousers 시장 추가 모델을 시험 물량 상한 안에서 계산"),
    dict(key="기모", claim="기모 우븐 팬츠는 상품당 판매량이 많다", own=f"{S26} Late Winter 판매율이 한국은 높고 중국은 낮음", action="중국 Late Winter 기모 모델은 늘리지 않고 한국 비중을 높이는 후보로 봄"),
    dict(key="레귤러", claim="레귤러 핏은 시장 비중보다 MLB 구성이 작다", own=f"{S26} 레귤러 핏 모델 {reg_fit['sale26']['n']}개 판매율 {f1(reg_fit['sale26']['st'])}%(평균 {f1(sn['ALL'])}%)",
         action="기본 구성의 핏은 바꾸지 않고, 시장 추가 Straight 모델만 시험"),
], p2)

# ── PART 4 구성 · 컬러 · 칸별 순위 ─────────────────────────────────
P4 = X.p4()
rec_groups = X.rec_groups(order=("Street", "Outdoor", "Sportive", "Wellness", "Oldmoney"),
                          titles={"Street": "Street 코튼터치 와이드·커브드 팬츠", "Outdoor": "Outdoor 파라슈트·카고 팬츠", "Sportive": "Sportive 경량 트랙 팬츠",
                                  "Wellness": "Wellness 여성 와이드 팬츠", "Oldmoney": "Oldmoney 팬츠"})
rec_intro = X.rec_intro()
cut_note = X.cut_note()
color_blocks = X.color_blocks()
_mc = X.market_color_block(voc_neg=(f"중국 매장에서는 '색이 무난해 잘 어울린다' 칭찬이 {posev('配色', 0)}건이었습니다.", [PE("配色", 0, "컬러 칭찬 수")]))
if _mc:
    color_blocks.append(_mc)
CO = X.C["color"]
gK, gC, wC = X.FV("KOR", "grey", "st"), X.FV("CHN", "grey", "st"), X.FV("CHN", "white", "st")
top_color = dict(text=f"grey 컬러 단위의 {S26} 판매율이 한국 {f1(gK)}%, 중국 {f1(gC)}%로 두 지역 모두 평균({f1(CO['region']['KOR']['avg'])}%, {f1(CO['region']['CHN']['avg'])}%)보다 낮고 {S25}에도 같은 쪽이었기 때문에, "
                      f"RED에서 grey 게시물이 가장 많더라도 {PLAN} 본발주에서 grey 비중을 늘리지 않습니다. 중국 white는 {f1(wC)}%로 두 해 모두 중국 평균보다 높았고, {S27} RAW에는 아직 컬러 발주가 없어 컬러 비중은 본발주 때 정합니다.",
                 ev=[X.FR("KOR", "grey", "st", f"{S26} 판매율"), X.FR("CHN", "grey", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"),
                     R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), X.FR("CHN", "white", "st", f"{S26} 판매율")])
col_rank = X.col_rank({"DENIER_YARN": "원사 굵기", "GU": "광택", "RA": "텍스처(Ra)", "WEAVE": "조직", "SLOT1_NM": "시즌감"})

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
c160, c82, cft = X.combo("ALL", "160D × Fall")[1], X.combo("ALL", "82D × Early Fall")[1], X.combo("ALL", "Fall × Twill")[1]
CRE = lambda nm, *fs: [X.CR("ALL", nm, f, {"n": f"{S26} 모델 수", "st": f"{S26} 판매율", "ly_st": f"{S25} 마감 판매율"}[f]) for f in fs]
dst = round(sw["ALL"] - sn["ALL"], 1)
top_new = [
    dict(text=f"{S26A} 우븐 팬츠 판매율이 {f1(sn['ALL'])}%로 {SW} {f1(sw['ALL'])}%보다 조금 낮고, 라이프스타일별로는 "
              + "·".join(f"{v} {f1(LSR[v]['cy_st'])}%({SW} {f1(LSR[v]['ly_sw_st'])}%)" for v in up_ls) + f"만 {SW}보다 높고 "
              + "·".join(f"{v} {f1(LSR[v]['cy_st'])}%({SW} {f1(LSR[v]['ly_sw_st'])}%)" for v in dn_ls) + "가 낮기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개를 추천하고 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다. "
              f"{S27} RAW에는 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=X.now_ev[:1] + X.sw_ev[:1] + CE("n27", "cut", "rec", "up") + [x for v in up_ls + dn_ls for x in AXE("lifestyle", v, "cy_st", "ly_sw_st")]),
    dict(text=f"원사 160D × 시즌감 Fall 조합 모델 {c160['n']}개의 판매율이 {S26} {f1(c160['st'])}%, {S25} 마감 {f1(c160['ly_st'])}%이고 82D × Early Fall 조합 모델 {c82['n']}개도 {f1(c82['st'])}%, {f1(c82['ly_st'])}%로 두 해 모두 평균보다 높았기 때문에, "
              f"이 두 조합의 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다. Fall × Twill 조합 모델 {cft['n']}개는 {f1(cft['st'])}%, {f1(cft['ly_st'])}%로 두 해 모두 평균보다 낮아, 이 조합에만 해당하는 제외 후보 {CNT['cut']}개를 {PLAN}에서 뺍니다. "
              f"다만 {S27} RAW는 160D 모델을 {d160['ALL']['n']}개에서 {d160['ny_n']}개로 줄이고 Twill 모델을 {twl['cy_n']}개에서 {twl['ny_n']}개로 늘려 본발주 전에 다시 봅니다.",
         ev=CRE("160D × Fall", "n", "st", "ly_st") + CRE("82D × Early Fall", "n", "st", "ly_st") + CRE("Fall × Twill", "n", "st", "ly_st") + CE("up", "cut") +
            [SR("DENIER_YARN", "160D", "ALL", "n", f"{S26} 모델 수"), R("own.singles.DENIER_YARN.160D.ny_n", f"160D · {S27} RAW 모델 수")] + AXE("WEAVE", "Twill", "cy_n", "ny_n")),
    top_color,
    dict(text=f"{S26} 판매량은 {SW}보다 {f1(yoy['ALL'])}% 많지만 판매율은 {SW}보다 {f1(dst)}%p 낮기 때문에, "
              f"{PLAN} 본발주는 {S26} 발주(한국 {n0(X.ordq['KOR'])}pcs, 중국 {n0(X.ordq['CHN'])}pcs)보다 늘리지 않고 {CHK} 판매율로 정합니다.",
         ev=[X.yoy_ev[0], X.now_ev[0], X.sw_ev[0], E(dst, f"{SW}와 {S26} 지금 판매율 차이(%p)", "계산: ly_same_week.st - summary.TTL.cy.st")] + X.ord_ev),
]

adds_seg, adds_ev = X.adds_text({"Tailored Trousers": "Tailored Trousers"})
twK = twl
p5 = [
    dict(text=f"조직 Twill 모델은 {S26} {twl['cy_n']}개의 판매율이 {f1(twl['cy_st'])}%로 우븐 팬츠 평균 {f1(O['avg']['ALL'])}%보다 낮았고 {S25} 마감에도 평균보다 낮았는데, {S27} RAW에는 {twl['ny_n']}개가 있습니다. "
              f"광택 Matt도 {S26} 모델 {matt['ALL']['n']}개의 판매율이 {f1(matt['ALL']['st'])}%로 두 해 모두 평균보다 낮았는데 {S27} RAW에는 {matt['ny_n']}개가 있습니다. "
              f"제외 후보 {CNT['cut']}개 말고도 {CHK} 판매율에서 Twill·Matt 모델 판매율이 다시 평균보다 낮으면, 이 모델들을 본발주에서 줄일지 정합니다.",
         ev=AXE("WEAVE", "Twill", "cy_n", "cy_st", "ny_n") + [R("own.avg.ALL", f"전체 {S26} 평균 판매율"), SR("GU", "Matt", "ALL", "n", f"{S26} 모델 수"), SR("GU", "Matt", "ALL", "st", f"{S26} 판매율"),
                                                             R("own.singles.GU.Matt.ny_n", f"Matt · {S27} RAW 모델 수")] + CE("cut")),
    dict(text=f"원사 160D는 {S26} 모델 {d160['ALL']['n']}개의 판매율이 {f1(d160['ALL']['st'])}%, {S25} 마감 {f1(d160['ALL']['ly_st'])}%로 두 해 모두 평균보다 높았지만, {S27} RAW에는 {d160['ny_n']}개만 있습니다. "
              f"{CHK} 판매율에서도 160D 모델 판매율이 평균보다 높으면, 본발주에서 160D 코튼터치 모델을 늘릴지 정합니다.",
         ev=[SR("DENIER_YARN", "160D", "ALL", k, l) for k, l in (("n", f"{S26} 모델 수"), ("st", f"{S26} 판매율"), ("ly_st", f"{S25} 마감 판매율"))] + [R("own.singles.DENIER_YARN.160D.ny_n", f"160D · {S27} RAW 모델 수")]),
    dict(text=f"시즌감 Late Winter 모델은 한국 판매율이 {S26} {f1(lwK['st'])}%, {S25} 마감 {f1(lwK['ly_st'])}%로 두 해 모두 한국 평균보다 높았고, 중국은 {f1(lwC['st'])}%, {f1(lwC['ly_st'])}%로 두 해 모두 중국 평균보다 낮았습니다. "
              f"그래서 지역 재배정 모델 {CNT['shift']}개는 본발주 때 한국 비중을 높이는 후보로 봅니다.",
         ev=[SR("SLOT1_NM", "Late Winter", r, k, f"{S26 if k == 'st' else S25 + ' 마감'} 판매율") for r in ("KOR", "CHN") for k in ("st", "ly_st")] + CE("shift")),
    dict(text=f"시장 추가 계산은 {X.add_n}개 모델을 냈습니다. 시험 물량 상한은 " + ", ".join(adds_seg) + "입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, {S27} 선발주에 더하지 않은 따로 둔 상한입니다. "
              f"MLB에는 {S26} Tailored Trousers 모델이 없고, {S26} 레귤러 핏 모델 {reg_fit['sale26']['n']}개의 판매율은 {f1(reg_fit['sale26']['st'])}%로 평균보다 낮았습니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=adds_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), E(reg_fit["sale26"]["n"], f"{S26} 레귤러 핏 모델 수", "gap.axes.fit.레귤러.sale26.n"),
                       E(reg_fit["sale26"]["st"], f"{S26} 레귤러 핏 판매율", "gap.axes.fit.레귤러.sale26.st"), E(1, "줄일 때 모델 수", "결정 대안")]),
    X.p5_tail(),
]
gaps = X.gaps_base() + [f"{S26}·{S27} 모두 넥·형태 칸이 TBA이고, {S27} RAW는 기장·그래픽·가격 칸도 비어 있어 이 칸들로는 판정하지 못했습니다.",
                        f"제품 무게감 칸은 {S26} 모델의 절반 가까이가 TBA라 라벨 판정 칸에서 뺐습니다.",
                        "티몰 상위 상품에는 기모 와이드 팬츠처럼 MLB 우븐 팬츠보다 두꺼운 상품이 섞여 있습니다."]

head_lines = [
    f"원사 160D × 시즌감 Fall과 82D × Early Fall 모델이 두 해 모두 평균보다 잘 팔렸고 Fall × Twill 모델은 두 해 모두 낮았기 때문에, {PLAN}는 {S27} RAW {CNT['n27']}개에서 제외 후보 {CNT['cut']}개를 빼고 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
    f"· 물량 — {S27} RAW에는 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 시즌감 Late Winter 모델은 한국 판매율이 두 해 모두 높고 중국은 두 해 모두 낮아, 지역 재배정 모델 {CNT['shift']}개는 한국 비중을 높이는 후보로 봅니다.",
    f"· 점검 — 두 해 모두 판매율이 낮았던 Twill 모델이 {twl['cy_n']}개에서 {twl['ny_n']}개로 늘고, 두 해 모두 높았던 160D 모델은 {d160['ALL']['n']}개에서 {d160['ny_n']}개로 줄어 본발주 전에 다시 봅니다.",
    f"· 시장 — 무신사·인스타·RED·경쟁사 모두 Tailored Trousers 비중이 큰데 {S27} RAW에는 없어, Tailored Trousers를 시험 물량으로 추가합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("n27", "cut", "up", "shift") + AXE("WEAVE", "Twill", "cy_n", "ny_n") + [SR("DENIER_YARN", "160D", "ALL", "n", f"{S26} 모델 수"), R("own.singles.DENIER_YARN.160D.ny_n", f"160D · {S27} RAW 모델 수")])

# ── AI 판단 카드(옛 FW 원고 insights)의 "그래서" 줄 — 새 판 계획(제외 후보·본발주 우선 후보·시장 추가·PART 5 결정)에 맞춰 다시 씀 ──
UPL = lambda ls, fit=None: [m for m in X.up_m if m["lifestyle"] == ls and (fit is None or m["fit"] == fit)]
up_scw, up_out, up_spo, up_wel = UPL("Street", "Curved Wide"), UPL("Outdoor"), UPL("Sportive"), UPL("Wellness")
iwl = next(i for i, a in enumerate(X.ADDS) if a["lifestyle"] == "Wellness")
isp = next(i for i, a in enumerate(X.ADDS) if a["lifestyle"] == "Sportive")
pr_tba = AXR("PRICE_BAND", "TBA")["ny_n"]
insight_so = {
    "I1": dict(text=f"Street × Curved Wide 확대 후보 {len(up_scw)}개(160D × Fall 코튼터치 모델)는 {PLAN} 본발주 우선 후보로 두고, Fall × Twill 조합에만 해당하는 모델은 제외 후보로 {PLAN}에서 뺍니다.",
               ev=[E(len(up_scw), "Street × Curved Wide 확대 후보 모델 수", "calc.models27 (센 수)")]),
    "I2": dict(text=f"Outdoor 확대 후보 {len(up_out)}개(82D × Early Fall 파라슈트·카고 모델)는 {PLAN} 본발주 우선 후보로 두고, 나머지 Outdoor 와이드 모델은 {CHK} 중국 판매율을 보고 본발주 물량을 정합니다.",
               ev=[E(len(up_out), "Outdoor 확대 후보 모델 수", "calc.models27 (센 수)")]),
    "I3": dict(text=f"Wellness 확대 후보 {len(up_wel)}개는 {PLAN} 본발주 우선 후보로 두고, 판매율이 {SW}보다 낮았던 나머지 Wellness 모델은 {CHK} 판매율을 보고 본발주 물량을 정합니다. "
                    f"이와 별도로 Wellness에는 시장에 많은 Tailored Trousers {X.ADDS[iwl]['n']}개를 시험 물량으로 추가합니다.",
               ev=[E(len(up_wel), "Wellness 확대 후보 모델 수", "calc.models27 (센 수)"), X.AEV(iwl, "n", "Wellness 시장 추가 모델 수")]),
    "I4": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. {S27} RAW 모델 {pr_tba}개의 가격 칸이 아직 비어 있어, 중국 고가 모델의 정가는 {S26}에 잘 팔린 모델의 가격대를 기준으로 정합니다.",
               ev=[AX("PRICE_BAND", "TBA", "ny_n", f"가격 칸이 빈 {S27} RAW 모델 수")]),
    "I5": dict(text=f"{PLAN}는 {S27} RAW 모델 {CNT['rec']}개를 추천하고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. 판매율이 낮은 조합의 모델은 그때까지 본발주 물량을 늘리지 않습니다.",
               ev=CE("rec")),
    "I6": dict(text=f"Sportive 확대 후보 {len(up_spo)}개(경량 트랙·스트레이트 모델)는 {PLAN} 본발주 우선 후보로 두고, 이와 별도로 Sportive에는 시장에 많은 Tailored Trousers {X.ADDS[isp]['n']}개를 시험 물량으로 추가합니다.",
               ev=[E(len(up_spo), "Sportive 확대 후보 모델 수", "calc.models27 (센 수)"), X.AEV(isp, "n", "Sportive 시장 추가 모델 수")]),
}
# 옛 FW 원고에서 넘어온 화면 문장 중 문장 명확성 금지 표현(clarity_check)을 뜻·숫자를 바꾸지 않고 고친 표(override·r84 단계 FW에서 적용)
fw_fix = [
    ["소재·볼륨으로 차이를 내는 흐름과 같은 방향으로,", "소재·볼륨으로 차이를 내는 흐름과 맞고,"],
    ["잘 팔린 모델에 물량을 덜 주었고, 25F 한국 마감에도 같은 방향이었습니다.", "잘 팔린 모델에 물량을 덜 주었고, 25F 한국 마감에서도 잘 팔린 모델에 물량을 덜 주었습니다."],
    ["Street × Curved Wide는 두 나라 모두 강했고,", "Street × Curved Wide는 한국·중국 모두 판매율이 지역 평균보다 높았고,"],
    ["한국은 Outdoor 바지 수요 자체가 약했습니다.", "한국은 Outdoor 바지 판매율 자체가 낮았습니다."],
    ["중국은 15만원 미만이 더 팔렸고 black이 강했습니다", "중국은 15만원 미만이 더 팔렸고 black 판매 비중이 가장 컸습니다"],
    ["약한 조합의 물량을 보류하고 강한 조합을 지킵니다.", "판매율이 평균보다 낮은 조합의 물량을 보류하고 높은 조합의 물량을 지킵니다."],
]

out = dict(stem="WP", title=f"WP {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="원사 굵기",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=P4, p5=p5, gaps=gaps, rules=X.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Twill 모델 {twl['ny_n']}개와 Matt 모델 {matt['ny_n']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 줄입니다"],
                    recommend=f"{CHK} 판매율을 보고 줄입니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {X.add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[3]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finalize(X, out)
