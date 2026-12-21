"""12/21 새 판 WJ(바람막이) FW 원고 — ne_write_DJ.py(FW 시범)와 같은 틀·출력 형식. 공용 도구는 scripts/ne_fw_lower.py(Ctx, 읽기 전용으로 씀).
28S 원고 생성기(ne_write_WJ.py → WJ_28S)와 따로 돈다. 이 파일은 analysis/new/WJ.json 만 쓴다(28S 출력은 건드리지 않음).
FW 이야기: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F RAW가 그것을 반영했는가 → 27FW 방향.
WJ 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 27F RAW 모델 33개, 27F 선발주 0개(한국·중국 모두). 물량은 2027년 3월 26F 마감 판매율로 본발주 때 정한다.
- 판정: 제외 후보 6개(모두 No Layer × Ra-Lv4 조합), 확대 후보 3개(2L × 75D 2개 + 단독 높음 1개), 사양 변경 4개, 나머지 유지·근거 없음.
- 26F 판매율은 25F 같은 주보다 높다(중국이 끌어올림). 한국은 25F 같은 주보다 크게 낮다.
- 26F에 판매율이 가장 높았던 Over 핏 모델이 27F RAW에는 0개(Semi Over로 바뀜). 안감 있는(Lining) 모델·2L·75D는 두 해 모두 높고, 홑겹(Single)·No Layer·Ra-Lv4·Light·Gore-tex는 두 해 모두 낮다.
  27F RAW는 Single(10→19)·No Layer(9→15)·Ra-Lv4(7→16)를 늘렸다.
- 티몰은 calc 묶음이 없어 상품 파일(research/ne/tmall_WJ_26F_products.json)에서 상품명 키워드로 직접 센다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=WJ python scripts/ne_write_WJ_FW.py  →  analysis/new/WJ.json
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_fw_lower import Ctx, ROOT, f1, n0, md, disp, grade_claims, finalize, RN_
import ne_fw_lower
# 바람막이 라벨값 이름(2L·3L·3 In 1)과 결정 번호에 든 숫자도 '라벨값 이름' 근거로 붙인다(이 원고 실행 안에서만, 공용 파일은 그대로)
ne_fw_lower.LBL_RX += [r"\b(\d)L\b", r"\b(\d) [Ii]n 1\b", r"\b\d [Ii]n (1)\b", r"결정 (\d)", r"(\d)L × 75D"]

X = Ctx("WJ", "바람막이")
E, R, AX, AXR, AXE, CE = X.E, X.R, X.AX, X.AXR, X.AXE, X.CE
S26, S25, S27, PLAN, BORD, SW, S26A, CHK, WK = X.S26, X.S25, X.S27, X.PLAN, X.BORD, X.SW, X.S26A, X.CHK, X.WK
O, MK, G, CNT, M = X.O, X.MK, X.G, X.CNT, X.M
sn, sw, sc, yoy = X.st_now, X.st_sw, X.st_cl, X.yoy
GA, GM, GE, G28 = X.GA, X.GM, X.GE, X.G28
assert not X.HAS_PRE, "27F 선발주가 들어오면 물량 문장을 다시 써야 합니다"

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = X.p1_intro("겉감 구조, 안감, 원사 굵기, 텍스처(Ra), 제품 무게감")
p1_method = X.p1_method()
ls_b, up_ls, dn_ls = X.lifestyle_block()
LSR = {r["value"]: r for r in X.rows("lifestyle")}
ov, so_, cf = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Comfortable")
od, wl, om = LSR["Outdoor"], LSR["Wellness"], LSR["Oldmoney"]
lin, sgl = O["singles"]["SLOT1_NM"]["Lining"], O["singles"]["SLOT1_NM"]["Single"]
l2, nl, gt = O["singles"]["SLOT2_NM"]["2L"], O["singles"]["SLOT2_NM"]["No Layer"], O["singles"]["SLOT2_NM"]["Gore-tex"]
d75, d50 = O["singles"]["DENIER_YARN"]["75D"], O["singles"]["DENIER_YARN"]["50D"]
ra4 = O["singles"]["RA"]["Ra-Lv4"]
lt = O["singles"]["PRDT_WEIGHT"]["Light"]
for _x, _d in ((lin, "높음"), (sgl, "낮음"), (l2, "높음"), (nl, "낮음"), (d75, "높음"), (d50, "낮음"), (ra4, "낮음"), (lt, "낮음")):
    assert _x["ALL"]["verdict"] == "확실" and _x["ALL"]["dir"] == _d, (_x["name"], _x["ALL"])
assert ov["cy_st"] > sn["ALL"] and ov["ny_n"] == 0 and so_["cy_st"] < sn["ALL"]
fit_b = X.axis_block("FIT_INFO1", "핏", tag=f"핏 · {SW} 대비", top=5,
                     extra=(f"{S26}에 판매율이 가장 높았던 Over 모델은 {S27} RAW에 {ov['ny_n']}개이고, {S26} 판매율이 {f1(so_['cy_st'])}%였던 Semi Over가 {so_['ny_n']}개로 가장 많습니다.",
                            AXE("FIT_INFO1", "Over", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_st", "ny_n")))
lyr_b = X.axis_block("SLOT2_NM", "겉감 구조", tag=f"겉감 구조 · {SW} 대비", top=6)
slot_b = X.axis_block("SLOT1_NM", "안감", tag=f"안감 · {SW} 대비",
                      extra=(f"{S27} RAW는 판매율이 낮았던 Single(홑겹) 모델을 {S26} {sgl['ALL']['n']}개에서 {sgl['ny_n']}개로 늘렸습니다.",
                             [X.SR("SLOT1_NM", "Single", "ALL", "n", f"{S26} 모델 수"), R("own.singles.SLOT1_NM.Single.ny_n", f"Single · {S27} RAW 모델 수")]))
singles = [b for b in (ls_b, fit_b, lyr_b, slot_b, X.single_sure("SLOT1_NM", "Lining", "안감 Lining"), X.single_sure("SLOT2_NM", "2L", "겉감 구조 2L"),
                       X.single_sure("DENIER_YARN", "75D", "원사 굵기 75D"), X.single_sure("SLOT2_NM", "No Layer", "겉감 구조 No Layer"),
                       X.single_sure("RA", "Ra-Lv4", "텍스처(Ra) Ra-Lv4"), X.single_sure("SLOT2_NM", "Gore-tex", "겉감 구조 Gore-tex")) if b]
combos = X.combo_blocks()
effects = X.effect_blocks()
cells_note = X.cells_note()
c_hi = X.combo("ALL", "2L × 75D")[1]
c_lo = X.combo("ALL", "No Layer × Ra-Lv4")[1]
CH_EV = [X.CR("ALL", "2L × 75D", "n", f"{S26} 모델 수"), X.CR("ALL", "2L × 75D", "st", f"{S26} 판매율"), X.CR("ALL", "2L × 75D", "ly_st", f"{S25} 마감 판매율")]
CL_EV = [X.CR("ALL", "No Layer × Ra-Lv4", "n", f"{S26} 모델 수"), X.CR("ALL", "No Layer × Ra-Lv4", "st", f"{S26} 판매율"), X.CR("ALL", "No Layer × Ra-Lv4", "ly_st", f"{S25} 마감 판매율")]

# 27F RAW 판정 모델 묶음(센 수)
cut_m, up_m = X.cut_m, X.up_m
cut_wl = [m for m in cut_m if m["lifestyle"] == "Wellness"]
curve_so = [m for m in M if "커브" in m["name"] and m["fit"] == "Semi Over"]
mm_ = lambda code: X.MM[code]
assert mm_("3AWJA0674")["verdict"] == "제외 후보" and all("No Layer × Ra-Lv4" in " ".join(m["KOR"].get("low") or []) for m in cut_m)
up_2l = [m for m in up_m if any("2L × 75D" in x for x in (m["KOR"].get("high") or []) + (m["CHN"].get("high") or []))]
n3in1, nbr = AXR("SLOT2_NM", "3 In 1")["ny_n"], AXR("SLOT2_NM", "Brushed")["ny_n"]
nstand = AXR("NECK_TYPE", "Stand Neck")["ny_n"]
CNTX = lambda v, lb: E(v, lb, "calc.models27 (센 수)")

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 바람막이 묶음이 없어 상품 파일에서 직접 센다(MLB 상품 제외).
TMF = f"research/ne/tmall_WJ_{S26}_products.json"
TMR = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"기모": r"加绒|摇粒绒|抓绒", "삼합": r"三合一", "하드쉘": r"冲锋", "방풍": r"防风", "소프트쉘": r"软壳", "후드": r"连帽", "얇은": r"轻薄|薄款|皮肤衣|防晒", "다운": r"羽绒|鸭绒|鹅绒", "여성": r"女"}
TKN = {"기모": "기모·플리스 안감(加绒·抓绒)", "삼합": "3 in 1(三合一)", "하드쉘": "하드쉘(冲锋衣)", "방풍": "방풍(防风)", "소프트쉘": "소프트쉘(软壳)", "후드": "후드(连帽)",
       "얇은": "얇은 바람막이(轻薄·皮肤衣)", "다운": "다운 안감(羽绒)", "여성": "여성(女)"}
TK = {}
for k, rx in TKW.items():
    _m = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    _q = sum(r["sale_qty"] for r in _m)
    TK[k] = dict(n=len(_m), n_pct=round(len(_m) * 100 / len(TMR), 1), qty_pct=round(_q * 100 / TM_TOT, 1), per_vs_all=round((_q / len(_m)) / TM_PER * 100) if _m else None)
TMREF = f"{TMF} (MLB 제외 계산)"
TE = lambda k, f, lb: E(TK[k][f], f"티몰 {TKN[k]} · {lb}", TMREF)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])
tm_3 = next(r for r in TOPS if re.search(TKW["삼합"], r["product_name"]))
tm_t = next(r for r in TOPS if re.search(TKW["얇은"], r["product_name"]))
hi_k = sorted([k for k in ("기모", "삼합", "하드쉘", "방풍", "소프트쉘", "후드", "얇은") if TK[k]["per_vs_all"]], key=lambda k: -TK[k]["per_vs_all"])
above = [k for k in hi_k if TK[k]["per_vs_all"] >= 100]
below = [k for k in hi_k if TK[k]["per_vs_all"] < 100]
assert {"기모", "삼합"} <= set(above) and "얇은" in below, (above, below)

mu = MK["musinsa"]
D_ = mu["design"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
ig = MK["insta"]
rd = MK["red"]["season"]
vc = MK["voc_cn"]
br = MK["brands"]
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
negev = lambda lb, i: neg[lb]["ev"][i][1]
posev = lambda lb, i: pos[lb]["ev"][i][1]
NE = lambda lb, i, label: E(negev(lb, i), label, f"calc.market.voc_cn.overview.neg.{lb}.ev.{i}")
PE = lambda lb, i, label: E(posev(lb, i), label, f"calc.market.voc_cn.overview.pos.{lb}.ev.{i}")
NV = {x["kwd"]: (i, x) for i, x in enumerate(X.PK["naver_kwd"]["top"])}
nv = lambda k, f: NV[k][1][f]
NVE = lambda k, f, label, ab=False: dict(E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}"), **({"abs": True} if ab else {}))
wb, sh = GA["design"]["windbreaker"], GA["design"]["Shell Jacket"]
iwin = X.iwin

p2 = [
    dict(src="티몰", title="중국 티몰 바람막이 신상은 기모 안감·3 in 1 상품이 많이 팔렸고, 얇은 바람막이는 평균보다 덜 팔렸습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 바람막이 신상 판매량 상위 {n0(len(TMR))}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 " + ", ".join(f"{TKN[k]} {TK[k]['per_vs_all']}" for k in above) + "로 평균 이상이었고, "
             + ", ".join(f"{TKN[k]} {TK[k]['per_vs_all']}" for k in below) + "로 평균보다 적었습니다. "
             f"상품 수로는 하드쉘 상품이 {f1(TK['하드쉘']['n_pct'])}%, 3 in 1 상품이 {f1(TK['삼합']['n_pct'])}%, 다운 안감 상품이 {f1(TK['다운']['n_pct'])}%였고, 여성 상품이 판매량의 {f1(TK['여성']['qty_pct'])}%였습니다.",
         compare=f"기모·3 in 1처럼 안감이 있는 상품이 많이 팔린 결과는 MLB {S26} Lining 모델 판매율이 두 해 모두 평균보다 높았던 결과와 같습니다. "
                 f"하드쉘 상품의 상품당 판매량이 평균보다 많은 결과는 MLB {S26} Gore-tex 모델 판매율({f1(gt['ALL']['st'])}%)이 낮았던 결과와 다릅니다. 티몰 상위 하드쉘은 다운 안감을 넣은 아웃도어 브랜드 상품이 많아 MLB Gore-tex 바람막이와 쓰임이 다릅니다.",
         use=f"{PLAN} 중국 구성은 MLB 자사 판매로 정하고, 티몰의 안감 결과는 {S27} RAW Single(홑겹) 모델을 본발주에서 줄일지 정할 때 참고합니다.",
         ev=[E(len(TMR), "티몰 바람막이 상품 수(MLB 제외)", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in hi_k] +
            [TE("하드쉘", "n_pct", "상품 수 비중(%)"), TE("삼합", "n_pct", "상품 수 비중(%)"), TE("다운", "n_pct", "상품 수 비중(%)"), TE("여성", "qty_pct", "판매량 비중(%)"),
             X.SR("SLOT2_NM", "Gore-tex", "ALL", "st", f"{S26} 판매율")],
         imgs=[timg(tm_3), timg(tm_t)], verdict={"Lining": "같음", "Shell": "다름", "Over": "자료 없음", "2L": "자료 없음"}),
    dict(src="무신사", title="무신사 바람막이 랭킹은 windbreaker가 절반 가까이였고, Shell Jacket은 windbreaker보다 비쌌습니다",
         saw=f"무신사 바람막이 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 windbreaker는 {f1(D_['windbreaker']['pct'])}%, Shell Jacket은 {f1(D_['Shell Jacket']['pct'])}%, anorak은 {f1(D_['anorak']['pct'])}%였습니다. "
             f"가격 가운데값은 windbreaker {n0(D_['windbreaker']['price_med'])}원, Shell Jacket {n0(D_['Shell Jacket']['price_med'])}원, anorak {n0(D_['anorak']['price_med'])}원이었습니다.",
         compare=f"windbreaker가 가장 많은 결과는 MLB {PLAN} 기본 구성의 windbreaker 비중 {f1(wb['mlb28'])}%와 같은 쪽입니다. MLB {S26} 2L 모델 판매율({f1(l2['ALL']['st'])}%)도 두 해 모두 평균보다 높았습니다. "
                 "MLB 상품은 무신사 랭킹에 들어가지 않으므로 이 결과는 한국 온라인 수요의 참고로만 씁니다.",
         use=f"한국 {PLAN} 본발주는 2L windbreaker 모델부터 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in ("windbreaker", "Shell Jacket", "anorak")] +
            [R(f"market.musinsa.design.{k}.price_med", f"{k} 가격 가운데값(원)") for k in ("windbreaker", "Shell Jacket", "anorak")] +
            [X.G28("design", "windbreaker", "MLB 27FW windbreaker 비중(%)"), X.SR("SLOT2_NM", "2L", "ALL", "st", f"{S26} 판매율")],
         verdict={"2L": "같음", "Shell": "같음"}),
    dict(src="무신사 후기", title="무신사 바람막이 후기는 핏·사이즈 이야기가 가장 많았고, 두께·계절감이 그 뒤를 이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, "
             f"색상이 {f1(rv['색상']['mention_pct'])}%, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"두께·계절감 후기가 많은 결과는 MLB {S26} Lining 모델 판매율({f1(lin['ALL']['st'])}%)이 Single(홑겹) 모델 판매율({f1(sgl['ALL']['st'])}%)보다 높았던 결과와 같은 쪽입니다.",
         use=f"{PLAN} 품평에서 홑겹 모델의 두께와 안감 모델의 무게를 함께 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "두께·계절감", "색상", "촉감·소재")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews"), X.SR("SLOT1_NM", "Lining", "ALL", "st", f"{S26} 판매율"), X.SR("SLOT1_NM", "Single", "ALL", "st", f"{S26} 판매율")],
         verdict={"Lining": "같음"}),
    dict(src="경쟁사", title="경쟁사 바람막이는 windbreaker가 7할이었고, 핏은 레귤러가 여유 핏보다 많았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 바람막이 상품 {n0(br['n'])}개에서 디자인은 windbreaker {f1(GM('design', 'windbreaker', '경쟁사'))}%, Shell Jacket {f1(GM('design', 'Shell Jacket', '경쟁사'))}%였고, "
             f"핏은 레귤러 {f1(GM('fit', '레귤러', '경쟁사'))}%, 여유(세미오버 이상) {f1(GM('fit', '여유(세미오버+)', '경쟁사'))}%였습니다.",
         compare=f"windbreaker가 많은 결과는 MLB {S26} 2L 모델이 잘 팔린 결과와 같은 쪽입니다. 레귤러 핏이 많은 결과는 MLB {S26} Over 모델 판매율({f1(ov['cy_st'])}%)이 가장 높았던 결과와 다릅니다. "
                 f"Shell Jacket 비중은 MLB {PLAN} 기본 구성({f1(sh['mlb28'])}%)과 비슷합니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델 중 레귤러(Comfortable) 핏 모델은 시험 물량 상한 안에서만 넣습니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("design", "windbreaker", "경쟁사", "경쟁사 windbreaker 비중(%)"),
             GE("design", "Shell Jacket", "경쟁사", "경쟁사 Shell Jacket 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"),
             AX("FIT_INFO1", "Over", "cy_st", f"Over · {S26} 판매율"), X.G28("design", "Shell Jacket", "MLB 27FW Shell Jacket 비중(%)")],
         verdict={"2L": "같음", "Over": "다름", "Shell": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 바람막이는 거의 모두 windbreaker였고, 여유 핏이 대부분이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 디자인 라벨 게시물에서 windbreaker는 {f1(ig['design']['dist']['windbreaker'])}%, "
             f"anorak은 {f1(ig['design']['dist']['anorak'])}%, Shell Jacket은 {f1(ig['design']['dist']['Shell Jacket'])}%였습니다. 핏 라벨 게시물에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"여유 핏이 대부분인 결과는 MLB {S26} Over 모델 판매율({f1(ov['cy_st'])}%)이 핏 가운데 가장 높았던 결과와 같습니다. 그런데 {S27} RAW에는 Over 모델이 {ov['ny_n']}개입니다.",
         use=f"{S27} RAW의 커브 바람막이 Semi Over 모델을 Over로 바꿀지 PART 5 결정 1에서 정합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("windbreaker", "anorak", "Shell Jacket")] +
            [R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)")] + AXE("FIT_INFO1", "Over", "cy_st", "ny_n"),
         verdict={"Over": "같음", "2L": "같음", "Shell": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 Shell Jacket이 windbreaker보다 많았고, 여유 핏이 8할이었습니다",
         saw=f"샤오훙수(RED) {S26} 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 Shell Jacket은 {f1(rd['design']['dist']['Shell Jacket'])}%, "
             f"windbreaker는 {f1(rd['design']['dist']['windbreaker'])}%였고, 여유(세미오버 이상) 핏은 {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다. "
             f"컬러는 pink {f1(rd['color']['dist']['pink'])}%, white {f1(rd['color']['dist']['white'])}%, black {f1(rd['color']['dist']['black'])}%였습니다.",
         compare=f"Shell Jacket 게시물이 많은 결과는 MLB {S26} Gore-tex 모델 판매율({f1(gt['ALL']['st'])}%)이 낮았던 결과와 다릅니다. 여유 핏이 많은 결과는 MLB {S26} Over 모델이 가장 잘 팔린 결과와 같습니다.",
         use=f"중국 {PLAN} 시장 추가 Shell Jacket은 시험 물량 상한 안에서만 넣고, 중국 본발주는 Over 핏 2L 모델부터 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {k} 비중(%)") for k in ("Shell Jacket", "windbreaker")] +
            [R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("pink", "white", "black")] +
            [X.SR("SLOT2_NM", "Gore-tex", "ALL", "st", f"{S26} 판매율")],
         verdict={"Shell": "다름", "Over": "같음"}),
    dict(src="네이버", title="네이버 '바람막이' 검색량은 25F 같은 기간보다 줄었지만, 최근 4주는 늘었습니다",
         saw=f"네이버 바람막이 키워드 상위 {len(NV)}개 중 '바람막이' 검색량은 {S26} 판매 기간 {n0(nv('바람막이', 'cy'))}회로 {S25} 같은 기간보다 {f1(abs(nv('바람막이', 'yoy')))}% 적었고, "
             f"'아노락'은 {f1(abs(nv('아노락', 'yoy')))}% 적었습니다. 최근 4주만 보면 '바람막이' 검색량은 {S25} 같은 기간보다 {f1(nv('바람막이', 'r4_yoy'))}% 많았습니다(키워드마다 따로 비교).",
         compare=f"한국 검색량 감소는 MLB {S26} 한국 판매율({f1(sn['KOR'])}%)이 {SW}({f1(sw['KOR'])}%)보다 낮았던 결과와 같은 쪽입니다.",
         use=f"한국 {PLAN} 본발주는 {CHK} 한국 판매율을 보고 {S26} 한국 발주보다 줄일지 정합니다.",
         ev=[E(len(NV), "네이버 키워드 수", "pack.naver_kwd.top"), NVE("바람막이", "cy", f"{S26} 기간 검색량"), NVE("바람막이", "yoy", "전년 대비(%)", True), NVE("아노락", "yoy", "전년 대비(%)", True),
             E(4, "최근 주수", "pack.naver_kwd.window.recent4"), NVE("바람막이", "r4_yoy", "최근 4주 전년 대비(%)"), X.now_ev[1], X.sw_ev[1]],
         verdict={}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 '바람을 막고 물이 스며들지 않는다'가 가장 많았고, 불만은 '디자인이 예년·경쟁사와 비슷하다'가 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(바람막이 {vc['n_styles']}개 스타일)에서 칭찬은 '방풍·발수(防风防泼水)'가 {posev('防风防护与功能', 0)}건, '가볍다(轻盈不压身)'가 {posev('轻量感', 0)}건이었습니다. "
             f"불만은 '디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, '체형을 탄다(挑身材)'가 {negev('版型', 0)}건, '촉감이 뻣뻣하다(手感欠佳)'가 {negev('面料与做工', 0)}건, "
             f"'기본 컬러뿐이다(颜色偏基础)'가 {negev('配色', 0)}건, '품이 크고 부해 보인다(版型偏宽大)'가 {negev('版型', 2)}건이었습니다.",
         compare=f"'품이 크고 부해 보인다' 불만은 여유 핏과 부딪히지만, 같은 응답에서 '체형을 탄다' 불만이 더 많았고 MLB {S26} 중국 Over 모델 판매율도 높았습니다. "
                 "'디자인이 비슷하다' 불만이 가장 많은 결과는 실루엣보다 겉감·컬러로 새로움을 주라는 뜻입니다.",
         use=f"{PLAN} 중국 본발주 전 품평에서 겉감 촉감과 컬러 신색을 확인하고, 실루엣은 {S26}에 잘 팔린 Over를 기준으로 봅니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), PE("防风防护与功能", 0, "방풍·발수 칭찬 수"), PE("轻量感", 0, "가볍다 칭찬 수"),
             NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"), NE("版型", 0, "체형을 탄다 불만 수"), NE("面料与做工", 0, "촉감 불만 수"), NE("配色", 0, "기본 컬러 불만 수"), NE("版型", 2, "부해 보인다 불만 수")],
         verdict={"Over": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = grade_claims([
    dict(key="Lining", claim="안감 있는(Lining) 바람막이가 홑겹보다 잘 팔린다", own=f"{S26} Lining {f1(lin['ALL']['st'])}%·Single {f1(sgl['ALL']['st'])}%(두 해 같은 쪽)",
         action=f"{S27} RAW Single 모델({sgl['ny_n']}개)은 {CHK} 판매율을 보고 본발주에서 줄일지 정함"),
    dict(key="Over", claim="여유(Over) 핏 바람막이가 더 팔린다", own=f"{S26} Over {f1(ov['cy_st'])}%({SW} {f1(ov['ly_sw_st'])}%), {S27} RAW Over {ov['ny_n']}개",
         action="커브 바람막이 Semi Over 모델을 Over로 바꿀지 PART 5 결정 1에서 정함"),
    dict(key="2L", claim="2L windbreaker가 시장 주력이고 MLB에서도 잘 팔린다", own=f"{S26} 2L {f1(l2['ALL']['st'])}%·{S25} 마감 {f1(l2['ALL']['ly_st'])}%(두 해 높음)",
         action="2L × 75D 모델을 본발주 우선 후보로 둠"),
    dict(key="Shell", claim="Shell Jacket(3L·고어)은 시장에 많다", own=f"{S26} Gore-tex {f1(gt['ALL']['st'])}%(두 해 낮음)", action="시장 추가 Shell Jacket은 시험 물량 상한 안에서만 넣음"),
], p2)

# ── PART 4 구성 · 컬러 · 칸별 순위 ─────────────────────────────────
P4 = X.p4()
rec_groups = X.rec_groups(order=("Outdoor", "Oldmoney", "Wellness", "Sportive", "Street"),
                          titles={"Outdoor": "Outdoor 2L·3 In 1 바람막이", "Oldmoney": "Oldmoney 모노그램 자카드 2L 바람막이"})
rec_intro = X.rec_intro()
cut_note = dict(text=f"제외 후보는 {CNT['cut']}개입니다. 모두 두 해 판매율이 평균보다 낮았던 No Layer × Ra-Lv4 조합에만 해당하는 모델이고, 그중 Wellness 모델이 {len(cut_wl)}개입니다.",
                ev=CE("cut") + [CNTX(len(cut_wl), "Wellness 제외 후보 모델 수")])
color_blocks = X.color_blocks()
_mc = X.market_color_block(voc_neg=(f"중국 매장에서는 '기본 컬러뿐이다' 불만이 {negev('配色', 0)}건이었습니다.", [NE("配色", 0, "기본 컬러 불만 수")]))
if _mc:
    color_blocks.append(_mc)
CO = X.C["color"]
assert all(v["verdict"] != "확실" for r in ("KOR", "CHN") for v in CO["region"][r]["fam"].values())
top_color = dict(text=f"한국·중국 모두 두 해 같은 쪽으로 판매율이 평균과 다른 컬러 계열이 없고 black이 한국 {S26} 판매의 {f1(X.FV('KOR', 'black', 'sale_pct'))}%를 차지했기 때문에, "
                      f"{PLAN} 컬러는 black을 기본으로 두고 {S27} RAW 컬러 발주가 들어오면 컬러 비중을 본발주 때 정합니다.",
                 ev=[X.FR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)")])
col_rank = [b for b in X.col_rank({"SLOT2_NM": "겉감 구조", "SLOT1_NM": "안감", "DENIER_YARN": "원사 굵기", "RA": "텍스처(Ra)", "PRDT_WEIGHT": "제품 무게감", "FUNCTION": "기능", "NECK_TYPE": "넥"}) if b["col"] != "DOWN_NM"]   # DOWN_NM 값(1·3)은 바람막이에서 뜻이 정해지지 않은 칸

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 바람막이 판매율이 {f1(sn['ALL'])}%로 {SW} {f1(sw['ALL'])}%보다 높고, 2L × 75D 조합 모델 {c_hi['n']}개의 판매율이 {S26} {f1(c_hi['st'])}%, {S25} 마감 {f1(c_hi['ly_st'])}%로 두 해 모두 평균보다 높았기 때문에, "
              f"{PLAN}는 {S27} RAW 모델 {CNT['judged']}개 가운데 {CNT['rec']}개를 추천하고 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다. {S27} RAW에는 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=X.now_ev[:1] + X.sw_ev[:1] + CH_EV + CE("judged", "rec", "up")),
    dict(text=f"No Layer × Ra-Lv4 조합 모델 {c_lo['n']}개의 판매율이 {S26} {f1(c_lo['st'])}%, {S25} 마감 {f1(c_lo['ly_st'])}%로 두 해 모두 평균보다 낮았기 때문에, "
              f"{S27} RAW에서 이 조합에만 해당하는 모델 {CNT['cut']}개를 제외 후보로 둡니다. {S27} RAW는 판매율이 낮았던 Single(홑겹)을 {sgl['ALL']['n']}개에서 {sgl['ny_n']}개로, No Layer를 {nl['ALL']['n']}개에서 {nl['ny_n']}개로 늘렸습니다.",
         ev=CL_EV + CE("cut") + [X.SR("SLOT1_NM", "Single", "ALL", "n", f"{S26} 모델 수"), R("own.singles.SLOT1_NM.Single.ny_n", f"Single · {S27} RAW 모델 수"),
                                 X.SR("SLOT2_NM", "No Layer", "ALL", "n", f"{S26} 모델 수"), R("own.singles.SLOT2_NM.No Layer.ny_n", f"No Layer · {S27} RAW 모델 수")]),
    dict(text=f"{S26} Over 모델 {ov['cy_n']}개의 판매율이 {f1(ov['cy_st'])}%로 핏 가운데 가장 높았는데 {S27} RAW에는 Over 모델이 {ov['ny_n']}개이고 Semi Over가 {so_['ny_n']}개이기 때문에, "
              f"커브 바람막이 Semi Over 모델 {len(curve_so)}개를 Over로 바꿀지 PART 5에서 정합니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "ny_n") + [CNTX(len(curve_so), "커브 바람막이 Semi Over 모델 수")]),
    top_color,
    dict(text=f"중국 {S26} 판매율이 {f1(sn['CHN'])}%로 {SW} {f1(sw['CHN'])}%보다 높은 반면 한국은 {f1(sn['KOR'])}%로 {SW} {f1(sw['KOR'])}%보다 낮기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정합니다.",
         ev=[X.now_ev[2], X.sw_ev[2], X.now_ev[1], X.sw_ev[1], X.ord_ev[0]]),
]

adds_seg, adds_ev = X.adds_text({"Shell Jacket": "Shell Jacket", "windbreaker": "windbreaker"})
p5 = [
    dict(text=f"{S26} Over 모델 {ov['cy_n']}개의 판매율은 {f1(ov['cy_st'])}%({SW} {f1(ov['ly_sw_st'])}%)로 핏 가운데 가장 높았고, Semi Over 모델 {so_['cy_n']}개는 {f1(so_['cy_st'])}%였습니다. "
              f"그런데 {S27} RAW에는 Over 모델이 {ov['ny_n']}개이고 Semi Over 모델이 {so_['ny_n']}개입니다. 커브 바람막이 Semi Over 모델 {len(curve_so)}개를 Over로 바꿀지 정합니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") + [CNTX(len(curve_so), "커브 바람막이 Semi Over 모델 수")]),
    dict(text=f"Single(홑겹) 모델은 {S26} {sgl['ALL']['n']}개의 판매율이 {f1(sgl['ALL']['st'])}%로 바람막이 평균 {f1(O['avg']['ALL'])}%보다 낮았고 {S25} 마감에도 평균보다 낮았는데, {S27} RAW에는 {sgl['ny_n']}개가 있습니다. "
              f"제외 후보 {CNT['cut']}개를 뺀 뒤에도 {CHK} 판매율에서 Single 모델 판매율이 다시 평균보다 낮으면, 본발주에서 Single 모델을 줄일지 정합니다.",
         ev=[X.SR("SLOT1_NM", "Single", "ALL", "n", f"{S26} 모델 수"), X.SR("SLOT1_NM", "Single", "ALL", "st", f"{S26} 판매율"), R("own.avg.ALL", f"전체 {S26} 평균 판매율"),
             R("own.singles.SLOT1_NM.Single.ny_n", f"Single · {S27} RAW 모델 수")] + CE("cut")),
    dict(text=f"시장 추가 계산은 {X.add_n}개 모델을 냈습니다. 시험 물량 상한은 " + ", ".join(adds_seg) + "입니다. "
              f"상한은 같은 라이프스타일 참고 모델의 {S26} 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값이고, 이와 별도로 {BORD}에 더하지 않은 상한입니다. "
              f"Outdoor Shell Jacket은 MLB {S26} Gore-tex 모델 판매율이 {f1(gt['ALL']['st'])}%로 낮아 자사 근거가 약합니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=adds_ev + [E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks"), X.SR("SLOT2_NM", "Gore-tex", "ALL", "st", f"{S26} 판매율"), E(1, "줄일 때 모델 수", "결정 대안")]),
    X.p5_tail(),
]
gaps = X.gaps_base() + [f"{S26} 디자인 타입 칸은 대부분 TBA이고 {S27} RAW 그래픽·가격 칸도 비어 있어, 이 칸들로는 판정하지 못했습니다.",
                        "티몰 상위 바람막이에는 다운 안감을 넣은 아웃도어 하드쉘이 많아 MLB 바람막이와 쓰임이 다른 상품이 섞여 있습니다."]

head_lines = [
    f"{S26A} 바람막이 판매율이 {SW}보다 {f1(abs(sn['ALL'] - sw['ALL']))}%p 높고 2L × 75D 조합 모델이 두 해 모두 평균보다 잘 팔렸기 때문에, {PLAN}는 {S27} RAW {CNT['judged']}개 가운데 {CNT['rec']}개를 추천하고 확대 후보 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
    f"· 제외 — 두 해 모두 판매율이 낮았던 No Layer × Ra-Lv4 조합에만 해당하는 {S27} RAW 모델 {CNT['cut']}개는 제외 후보입니다.",
    f"· 물량 — {S27} RAW에는 아직 {BORD}가 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 중국 판매율은 {f1(sn['CHN'])}%로 {SW}보다 높고, 한국 판매율은 {f1(sn['KOR'])}%로 {SW}보다 낮습니다.",
    f"· 점검 — {S26}에 판매율이 가장 높았던 Over 핏 모델이 {S27} RAW에 {ov['ny_n']}개라, 커브 바람막이 Semi Over 모델 {len(curve_so)}개를 Over로 바꿀지 PART 5에서 정합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[X.now_ev[0], X.sw_ev[0], E(round(abs(sn['ALL'] - sw['ALL']), 1), f"{S26} 지금과 {SW} 판매율 차이(%p)", "계산: summary.TTL.cy.st - ly_same_week.st")] + CE("judged", "rec", "up", "cut") +
                   [X.now_ev[2], X.now_ev[1]] + AXE("FIT_INFO1", "Over", "ny_n") + [CNTX(len(curve_so), "커브 바람막이 Semi Over 모델 수")])

# ── AI 판단 카드(옛 FW 원고 insights I1~I8)의 "그래서" 줄 — 새 판 계획(RAW 유지·제외 후보·본발주 우선 후보·시장 추가·PART 5 결정)에 맞춰 다시 씀 ──
isp = next((i for i, a in enumerate(X.ADDS) if a["lifestyle"] == "Outdoor"), None)
insight_so = {
    "I1": dict(text=f"한국 {PLAN} 본발주는 {S26} 한국 판매율이 {SW}보다 낮아 {CHK} 한국 판매율을 보고 {S26} 한국 발주 {n0(X.ordq['KOR'])}pcs보다 줄일지 정하고, "
                    f"중국 본발주는 두 해 모두 판매율이 높았던 2L × 75D 조합 모델부터 넣습니다.", ev=[X.ord_ev[0]]),
    "I2": dict(text=f"{S27} RAW의 커브 바람막이 Semi Over 모델 {len(curve_so)}개는 {S26}에 판매율이 가장 높았던 Over로 바꿀지 PART 5 결정 1에서 정합니다.",
               ev=[CNTX(len(curve_so), "커브 바람막이 Semi Over 모델 수")]),
    "I3": dict(text=f"{PLAN}에서도 2L × 75D 조합 모델 {len(up_2l)}개를 본발주 우선 후보로 두고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=[CNTX(len(up_2l), "2L × 75D 확대 후보 모델 수")]),
    "I4": dict(text=f"{S27} RAW의 3 In 1 모델 {n3in1}개와 Brushed 모델 {nbr}개는 {PLAN} 구성에서 빼지 않고, {CHK} 판매율을 보고 본발주 물량을 정합니다.",
               ev=AXE("SLOT2_NM", "3 In 1", "ny_n") + AXE("SLOT2_NM", "Brushed", "ny_n")),
    "I5": dict(text=f"{S27} RAW의 Wellness 모델 {wl['ny_n']}개 가운데 No Layer × Ra-Lv4 조합에만 해당하는 {len(cut_wl)}개는 제외 후보로 두고, 나머지 Wellness 모델은 {CHK} 판매율을 보고 본발주에 넣을지 정합니다.",
               ev=AXE("lifestyle", "Wellness", "ny_n") + [CNTX(len(cut_wl), "Wellness 제외 후보 모델 수")]),
    "I6": dict(text=f"{S27} RAW의 Stand Neck 모델 {nstand}개는 유지하되, 액티브 스탠드넥 웜업 바람막이(3AWJA0674)는 No Layer × Ra-Lv4 조합이라 제외 후보로 둡니다.",
               ev=AXE("NECK_TYPE", "Stand Neck", "ny_n")),
    "I7": dict(text=f"{PLAN} 본발주 전 품평에서 겉감 촉감과 컬러 신색을 확인하고, 실루엣은 {S26}에 판매율이 높았던 Over 핏을 기준으로 봅니다.", ev=[]),
    "I8": dict(text=f"{PLAN} 추천 모델은 {S27} RAW {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개이고, 시장 추가 모델 {X.add_n}개는 PART 5 결정 2에서 넣을 수를 정합니다.",
               ev=CE("judged", "cut", "rec") + [E(X.add_n, "시장 추가 모델 수", "계산: gap adds n 합")]),
}
# 옛 FW 원고(analysis/WJ.json)에서 넘어온 화면 문장 중 옛 구성안 숫자·문장 명확성 금지 표현을 고친 표(override·r84 단계 FW에서 적용) — 첫 실행 뒤 전체 글을 읽고 채움
ncrop = AXR("LENGTH_NM", "Crop")["ny_n"]
gtK = X.SV("SLOT2_NM", "Gore-tex", "KOR", "st")
fw_fix = [
    ['Wellness는 한국에서 가장 약했습니다', 'Wellness 한국 판매율이 한국 평균보다 낮았습니다'],   # 12/22 FW 공통 검사(clarity)
    # 옛 FW 원고(R78) 계획 문장 → 새 판 계획(27F RAW·제외 후보·본발주·PART 5 결정)
    ["'Wellness 12개'는 26F Wellness 한국 11.8%와 반대라 8개로 둡니다.",
     f"'Wellness 12개'는 26F Wellness 한국 판매율 11.8%와 반대라, {PLAN}는 No Layer × Ra-Lv4 조합에만 해당하는 Wellness 모델 {len(cut_wl)}개를 제외 후보로 둡니다."],
    ["한국 바람막이 판매 창은 짧고 늦었습니다 — 한국 1차 발주를 적정 입고까지로 묶는 근거입니다.", f"한국 바람막이 판매 창은 짧고 늦었습니다 — 한국 {PLAN} 본발주를 {CHK} 판매율을 보고 정하는 근거입니다."],
    ["— 27F Oldmoney 스탠드넥 2개(웜업·코튼터치)를 한국에 두는 근거입니다.", f"— {S27} RAW Stand Neck 모델 {nstand}개를 유지하는 근거이고, 스탠드넥 웜업(3AWJA0674)은 판매율이 낮았던 조합이라 제외 후보입니다."],
    ["— MLB 한국은 3L·고어텍스를 다시 하지 않습니다.", f"— MLB {S26} 한국 Gore-tex 모델 판매율도 {f1(gtK)}%로 낮았습니다."],
    ["— 크롭은 Wellness 일부만 둡니다.", f"— {S27} RAW Crop 모델 {ncrop}개는 {CHK} 판매율을 보고 본발주에 넣을지 정합니다."],
    ["— 겨울 Brushed 커브 바람막이와 코튼터치 Oldmoney의 근거입니다.", f"— {S27} RAW Brushed 모델 {nbr}개를 구성에 두는 근거입니다."],
    ["— 여성 커브 바람막이(중국 77.3%)와 Wellness × Over를 중국 중심으로 둡니다.", "— 중국 본발주는 여성 커브 바람막이처럼 판매율이 높았던 2L 모델부터 정합니다."],
    ["중국 MLB 26F 입고 감소(−16.1%)는 출고 조정과 같은 방향입니다 — 판매율은 올라 물량을 다시 늘릴 여지가 있습니다.",
     f"중국 MLB 26F 입고 감소(−16.1%)는 출고 조정과 함께 나타났습니다 — 중국 판매율은 올라, {PLAN} 중국 본발주에서 물량을 다시 늘릴지 {CHK} 판매율로 정합니다."],
    ["27F는 등산복처럼 보이지 않는 Over 실루엣 + 코튼터치 겉감으로 갑니다.", f"{PLAN} 커브 바람막이를 Over로 바꿀지 PART 5 결정 1에서 정합니다."],
    ["Over는 25F 마감도 54.5%로 두 시즌 같은 방향입니다.", f"Over는 25F 마감 판매율도 54.5%로 25F 평균 {f1(O['ly_avg']['ALL'])}%보다 높았습니다."],
    ["27F RAW는 커브 바람막이 겉감 원단 코드를 MARIA_LAYER(26F 원단)에서 RYU·MUSK(27F 새 원단)로 바꿨습니다.", "27F RAW는 커브 바람막이 겉감 원단을 26F 원단에서 RYU·MUSK(27F 새 원단)로 바꿨습니다."],
    ["20월 말 전체 누적 판매율로 보면", f"{WK} 전체 누적 판매율로 보면"],
    ["한국 상위는 스탠드 칼라 웜업, 후드뿐", "한국 상위는 스탠드 칼라 웜업이고, MLB 26F 바람막이는 후드 위주였습니다"],
    ["적중 상품에 이미 크게 실었고, 잘했습니다", "26F는 잘 팔린 상품에 입고를 많이 실었습니다"],
    ["한국은 판매율이 반 토막, 중국은 판매율이 올랐습니다", "한국 판매율은 25F 같은 주의 절반 수준으로 낮아졌고, 중국 판매율은 올랐습니다"],
    ["적중률의 2.67배만큼 잘 팔린 상품에 더 실었습니다", "잘 팔린 상품에 모델 수 비중의 2.67배만큼 입고를 실었습니다"],
    ["같은 Outdoor × Over 라벨 조합이라도 한국은 물량을 줄이는 문제이고, 중국은 평균보다 잘 팔린 Outdoor × Over 라벨 조합 물량을 늘리는 문제입니다.",
     f"같은 Outdoor × Over 라벨 조합이라도 한국은 본발주 물량을 줄일지, 중국은 늘릴지를 {CHK} 판매율로 정합니다."],
    ["적정 입고는 지난 시즌 판매 속도만 본 물량이고, 권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다.",
     f"적정 입고는 지난 시즌 판매 속도만 본 참고 물량이고, {PLAN} 물량은 {BORD}가 없어 본발주 때 정합니다."],
    ["27F는 3 In 1 3개(Outdoor 1·Wellness 2), 고어텍스 0개", f"27F RAW는 3 In 1 {n3in1}개, 고어텍스 0개"],
    ["Outdoor 만족도는 전체보다 높습니다(10점 만점에 0.05점).", "Outdoor 만족도는 전체보다 10점 만점에 0.05점 높습니다."],
    ["이 PART는 MLB 26F 판매와 27F 선발주에서 판매율이 높았던", "이 PART는 MLB 26F 판매에서 판매율이 높았던"],
    # 판매 표현(강했·약했)은 판매율 비교로
    ["핏 Over는 두 나라 모두 강했고, Wellness는 한국 판매율 11.8%로 한국에서 특히 약했습니다", "핏 Over는 두 나라 모두 그 나라 평균보다 판매율이 높았고, Wellness는 한국 판매율 11.8%로 한국 평균보다 크게 낮았습니다"],
    ["중국에서 가장 강한 것도", "중국 판매율 1위도"],
    ["두 나라 모두 약한 라벨값은", "두 나라 모두 판매율이 그 나라 평균보다 낮은 라벨값은"],
    ["한국에서만 강한 것은", "한국에서만 판매율이 한국 평균보다 높은 것은"],
    ["평균보다 1.1배 이상 강한 것은 Over·2L 정도입니다. 중국은 여성 커브 바람막이가 중국 78.9%로 가장 강했습니다.",
     "중국 평균의 1.1배 이상인 것은 Over·2L 정도입니다. 중국 판매율 1위는 여성 커브 바람막이(중국 78.9%)입니다."],
    ["두 지역 모두 약한 것은", "두 지역 모두 판매율이 그 지역 평균보다 낮은 것은"],
    ["grey는 입고 5.7%에 판매율 13.2%로 가장 약했습니다", "grey는 입고 5.7%에 판매율 13.2%로 가장 낮았습니다"],
    ["아웃도어 브랜드 매출은 강했지만", "아웃도어 브랜드 매출은 늘었지만"],
    ["Stand Neck 3개는 한국 11.8%로 약했습니다", "Stand Neck 3개는 한국 판매율 11.8%로 한국 평균보다 낮았습니다"],
    ["두 나라 모두 같은 방향이었습니다.", "두 나라 모두 15~19만원 스타일의 판매율이 더 높았습니다."],
    ["'등산복처럼 보이면 안 된다'·고어텍스 종료는 판매와 같은 방향입니다.", "'등산복처럼 보이면 안 된다'·고어텍스 종료는 26F Gore-tex 판매율이 낮았던 결과와 맞습니다."],
    # 칸 이름 표기: 슬롯1·슬롯2 → 안감·겉감 구조
    # 옛 원고 KPI 칸의 중국 25F 같은 주 판매율(42.4%)을 지금 팩 값으로
    ["25F 같은 주 42.4%", f"{S25} 같은 주 {f1(X.SUMM['CHN']['ly_same_week']['st'])}%"],
    ["시험 물량은 27F 선발주 총량에 더합니다.", f"시험 물량은 {BORD}에 더하지 않은 별도 상한입니다."],
    ["적은 것은 기본 기장(기장)입니다.", "적은 것은 기본 기장입니다."],
    ["슬롯1", "안감"], ["슬롯2", "겉감 구조"],
]
# 라이프스타일 이유 문장의 'N개 중 N개'·'0개를 유지' 표현 → 뺀 모델 수·유지 모델 수로(숫자는 팩 axes·calc models27 에서 센 값)
for _r in X.rows("lifestyle"):
    _n = _r["ny_n"] or 0
    _c = sum(1 for m in cut_m if m["lifestyle"] == _r["value"])
    _k = _n - _c
    if not _n:
        continue
    if not _c:
        fw_fix.append([f"{S27} RAW 모델 {_n}개 중 {_n}개를 유지하고", f"{S27} RAW 모델 {_n}개를 모두 유지하고"])
    elif _k:
        fw_fix.append([f"{S27} RAW 모델 {_n}개 중 {_k}개를 유지하고 {_c}개를 빼며 {_k}개로 구성합니다.", f"{S27} RAW 모델 {_n}개에서 {_c}개를 빼 {_k}개로 구성합니다."])
        fw_fix.append([f"{S27} RAW 모델 {_n}개 중 {_k}개를 유지하고 {_c}개를 빼며", f"{S27} RAW 모델 {_n}개에서 {_c}개를 빼고 {_k}개를 유지하며"])
    else:
        fw_fix.append([f"{PLAN} {_r['value']} 모델은 {S27} RAW 모델 {_n}개 중 0개를 유지하고 {_n}개를 빼며 0개로 구성합니다.",
                       f"{_r['value']} 라이프스타일은 {S27} RAW 모델 {_n}개를 모두 빼, {PLAN}에는 {_r['value']} 모델이 없습니다."])
        fw_fix.append([f"{S27} RAW 모델 {_n}개 중 0개를 유지하고 {_n}개를 빼며,", f"{S27} RAW 모델 {_n}개를 모두 빼고,"])
        fw_fix.append([f"{_r['value']} 모델 수를 {S27} RAW {_n}개에서 {_n}개로 유지합니다.",
                       f"판매율이 낮은 조합에만 해당하는 {S27} RAW 모델 {_n}개를 빼고 이 구성을 더합니다. {_r['value']} 모델 수는 {S27} RAW와 같습니다."])

out = dict(stem="WJ", title=f"WJ {PLAN} — {S26} 판매({S25} 같은 주 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=X.SN.sales_week, top1_label="겉감 구조",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=P4, p5=p5, gaps=gaps, rules=X.rules(), counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 커브 바람막이 Semi Over 모델 {len(curve_so)}개를 Over로 바꿀까?", options=[f"{S27} RAW대로 Semi Over로 둡니다", "Over로 바꿉니다"],
                    recommend="Over로 바꿉니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {X.add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[2]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finalize(X, out)
