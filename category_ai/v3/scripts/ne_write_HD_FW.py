"""12/21 새 판 HD(후드티) FW 원고 — ne_write_DJ.py 틀·출력 형식. 28S 원고(ne_write_HD.py → HD_28S)는 건드리지 않는다.
품목 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 17개 · 25F 23개 · 27F RAW 17개. 27F 선발주는 한국·중국 모두 0pcs(선발주 모델 없음).
- 라벨 판정 칸은 그래픽 종류·제품 무게감·조직·텍스처(Ra)·넥 타입 5개. 두 해 모두 확인된 라벨값과 조합이 하나도 없어 27F RAW 17개 판정은 모두 '근거 없음'.
  그래서 이 페이지는 "RAW 17개 유지 + 본발주 때 볼 순서 + 점검할 칸"으로 쓰고, 늘릴 묶음 카드는 없다.
- 신호(모델 2~3개): Slim 핏 모델 2개(둘 다 Rib 조직 Henley Neck) 판매율이 가장 높고, Comfortable 모델 2개가 가장 낮다. 27F RAW는 Slim 2개 · Comfortable 3개.
- 시장 추가 계산은 Wellness × Semi Over 3개인데, 26F Wellness는 Slim 판매율이 높아 서로 어긋난다 → PART 5 결정으로 둔다.
- 컬러: 한국 white가 두 해 모두 한국 평균보다 낮음(확실). 선발주가 없어 27F 컬러 비중은 0이다(그래서 '선발주 컬러 비중' 문장은 쓰지 않음).
- 27F RAW 기장 라벨은 대부분 TBA, 가격대는 모두 TBA.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_HD_FW.py  →  analysis/new/HD.json
"""
import os
os.environ["NE_STEM"] = "HD"
from ne_write_fw_kit import *  # noqa: E402,F403

# ── 축 값 ─────────────────────────────────────────────────────────
ls = {v: AXR("lifestyle", v) for v in ("Wellness", "Sportive", "Street", "Oldmoney")}
LS4 = ("Wellness", "Street", "Oldmoney", "Sportive")
up_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] > ls[v]["ly_sw_st"]]
dn_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] < ls[v]["ly_sw_st"]]
fov, fso, fsl, fco = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Slim"), AXR("FIT_INFO1", "Comfortable")
nhd, nhn = AXR("NECK_TYPE", "Hood"), AXR("NECK_TYPE", "Henley Neck")
nh2, nhz, nvn = AXR("NECK_TYPE", "Henley"), AXR("NECK_TYPE", "Half Zip"), AXR("NECK_TYPE", "V Neck")
wft, wbf, wrb, wfl, wdk = AXR("WEAVE", "French Terry"), AXR("WEAVE", "Brushed French Terry"), AXR("WEAVE", "Rib"), AXR("WEAVE", "Fleece"), AXR("WEAVE", "Double Knit")
sfa, swi = AXR("SLOT1_NM", "Fall"), AXR("SLOT1_NM", "Winter")
sbr = AXR("SLOT2_NM", "Brushed")
gsm, gbm, ggr, gmt, gml = (AXR("GRAPHIC", v) for v in ("Small & Medium Logo", "Big&Mega Logo", "Graphics", "Monotive", "Monogram Big Lux"))
pw_mid, pw_ml = AXR("PRDT_WEIGHT", "Mid"), AXR("PRDT_WEIGHT", "Mid Light")
pb89, pb1014 = AXR("PRICE_BAND", "8~9만"), AXR("PRICE_BAND", "10~14만")
len_tba = AXV("LENGTH_NM", "TBA", "ny_n")
pb_tba = AXV("PRICE_BAND", "TBA", "ny_n")
so = "Street × Over"
mono27 = [m for m in M if (m["labels"] or {}).get("GRAPHIC") == "Monotive"]
slim27 = [m for m in M if m["fit"] == "Slim"]
com27 = [m for m in M if m["fit"] == "Comfortable"]
DNA26 = G["dna_sum"]["evidence_26s"]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 후드티(HD) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {updown(yoy['ALL'])}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 없습니다. "
                     f"라벨 판정에는 그래픽 종류, 제품 무게감, 조직, 텍스처(Ra), 넥 타입 {len(O['cols'])}개 칸을 썼고, 라이프스타일·핏·시즌감·가격대는 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + [R("own.n26", f"{S26} HD 모델 수"), R("own.n25", f"{S25} HD 모델 수"), R("own.n27", f"{S27} RAW 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"라이프스타일·핏·시즌감처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다. "
                      f"후드티는 {S26} 모델이 적어 모델 1~2개뿐인 라벨값이 많습니다. 이런 칸은 판매율이 높거나 낮아도 '신호'로만 적고 물량 판단에는 쓰지 않았습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Wellness {f1(ls['Wellness']['cy_st'])}%({SW} {f1(ls['Wellness']['ly_sw_st'])}%), Street {f1(ls['Street']['cy_st'])}%({f1(ls['Street']['ly_sw_st'])}%), "
                                                 f"Oldmoney {f1(ls['Oldmoney']['cy_st'])}%({f1(ls['Oldmoney']['ly_sw_st'])}%), Sportive {f1(ls['Sportive']['cy_st'])}%({f1(ls['Sportive']['ly_sw_st'])}%)입니다. "
                                                 + (f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(up_ls)}이고, 낮은 라이프스타일은 {'·'.join(dn_ls)}입니다. " if up_ls and dn_ls else "")
                                                 + f"지역으로 나누면 Wellness 판매율은 한국 {f1(ls['Wellness']['kor_st'])}%, 중국 {f1(ls['Wellness']['chn_st'])}%이고, Oldmoney 판매율은 한국 {f1(ls['Oldmoney']['kor_st'])}%(모델 {ls['Oldmoney']['kor_n']}개), 중국 {f1(ls['Oldmoney']['chn_st'])}%로 두 라이프스타일이 지역마다 반대로 팔렸습니다. "
                                                 f"{S27} RAW 모델 수는 Wellness가 {S26} {ls['Wellness']['cy_n']}개에서 {ls['Wellness']['ny_n']}개로, Oldmoney가 {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로 늘었고, "
                                                 f"Street는 {ls['Street']['cy_n']}개에서 {ls['Street']['ny_n']}개로, Sportive는 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로 줄었습니다.",
         ev=[x for v in LS4 for x in AXE("lifestyle", v, "cy_st", "ly_sw_st", "cy_n", "ny_n")] + AXE("lifestyle", "Wellness", "kor_st", "chn_st") + AXE("lifestyle", "Oldmoney", "kor_st", "kor_n", "chn_st")),
    dict(tag="핏 · Slim 높음 신호", text=f"핏별 {S26A} 판매율은 Slim 모델 {fsl['cy_n']}개가 {f1(fsl['cy_st'])}%로 가장 높고, Over 모델 {fov['cy_n']}개가 {f1(fov['cy_st'])}%({SW} {f1(fov['ly_sw_st'])}%), "
                                    f"Semi Over 모델 {fso['cy_n']}개가 {f1(fso['cy_st'])}%, Comfortable 모델 {fco['cy_n']}개가 {f1(fco['cy_st'])}%입니다. "
                                    f"Over는 {S26} 후드티 판매 수량의 {f1(fov['cy_sale_pct'])}%를 차지했고, {S26}에 새로 늘린 Semi Over의 판매율은 Over보다 {gap_pp(fov['cy_st'], fso['cy_st'])}%p 낮았습니다. "
                                    f"{S27} RAW는 Over 모델 {fov['ny_n']}개, Semi Over {fso['ny_n']}개, Comfortable {fco['ny_n']}개, Slim {fsl['ny_n']}개입니다. Slim과 Comfortable은 모델이 {fsl['cy_n']}개씩이라 신호로만 봅니다.",
         ev=AXE("FIT_INFO1", "Slim", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ly_sw_st", "cy_sale_pct", "ny_n") + AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") +
            AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + [E(round(abs(fov["cy_st"] - fso["cy_st"]), 1), "Over와 Semi Over 판매율 차이(%p)", "계산: axes FIT_INFO1 Over.cy_st - Semi Over.cy_st")]),
    dict(tag="넥 타입 · 조직", text=f"Slim 모델 {fsl['cy_n']}개는 둘 다 Rib 조직 Henley Neck 후드티이고, 이 모델들의 {S26} 판매율은 한국 {f1(nhn['kor_st'])}%(모델 {nhn['kor_n']}개), 중국 {f1(nhn['chn_st'])}%입니다. "
                                    f"Hood 넥 모델 {nhd['cy_n']}개의 판매율은 {f1(nhd['cy_st'])}%입니다. 조직은 Brushed French Terry 모델 {wbf['cy_n']}개가 {f1(wbf['cy_st'])}%, French Terry 모델 {wft['cy_n']}개가 {f1(wft['cy_st'])}%, "
                                    f"Double Knit 모델 {wdk['cy_n']}개가 {f1(wdk['cy_st'])}%였습니다. "
                                    f"{S27} RAW에는 Henley 넥 모델 {nh2['ny_n']}개, Half Zip {nhz['ny_n']}개, V Neck {nvn['ny_n']}개가 새로 들어왔고, Rib 조직 모델은 {wrb['ny_n']}개, Brushed French Terry 모델은 없습니다.",
         ev=AXE("FIT_INFO1", "Slim", "cy_n") + AXE("NECK_TYPE", "Henley Neck", "kor_st", "kor_n", "chn_st") + AXE("NECK_TYPE", "Hood", "cy_n", "cy_st") +
            AXE("WEAVE", "Brushed French Terry", "cy_n", "cy_st") + AXE("WEAVE", "French Terry", "cy_n", "cy_st") + AXE("WEAVE", "Double Knit", "cy_n", "cy_st") +
            AXE("NECK_TYPE", "Henley", "ny_n") + AXE("NECK_TYPE", "Half Zip", "ny_n") + AXE("NECK_TYPE", "V Neck", "ny_n") + AXE("WEAVE", "Rib", "ny_n")),
    dict(tag=f"시즌감 · 기모 · {SW} 대비", text=f"시즌감 Winter 모델 {swi['cy_n']}개의 {S26A} 판매율은 {f1(swi['cy_st'])}%({SW} {f1(swi['ly_sw_st'])}%)로 Fall 모델 {sfa['cy_n']}개의 {f1(sfa['cy_st'])}%({SW} {f1(sfa['ly_sw_st'])}%)보다 조금 높습니다. "
                                                f"{S25} 마감 판매율은 Winter {f1(swi['ly_cl_st'])}%, Fall {f1(sfa['ly_cl_st'])}%로 Winter가 더 높았습니다. 중국 Brushed(기모) 모델 {sbr['chn_n']}개의 판매율은 {f1(sbr['chn_st'])}%로 중국 평균 {f1(st_now['CHN'])}%보다 높습니다. "
                                                f"반면 Fleece 조직 모델 {wfl['cy_n']}개는 {f1(wfl['cy_st'])}%로 가장 낮았습니다. {S27} RAW에는 Winter 모델 {swi['ny_n']}개, Fleece 조직 모델 {wfl['ny_n']}개가 있습니다.",
         ev=AXE("SLOT1_NM", "Winter", "cy_n", "cy_st", "ly_sw_st", "ly_cl_st", "ny_n") + AXE("SLOT1_NM", "Fall", "cy_n", "cy_st", "ly_sw_st", "ly_cl_st") + AXE("SLOT2_NM", "Brushed", "chn_n", "chn_st") +
            [now_ev[2]] + AXE("WEAVE", "Fleece", "cy_n", "cy_st", "ny_n")),
    dict(tag="그래픽 종류 · 같은 그래픽 반복 낮음", text=f"그래픽 종류별 {S26A} 판매율은 Small & Medium Logo 모델 {gsm['cy_n']}개가 {f1(gsm['cy_st'])}%, Big&Mega Logo 모델 {gbm['cy_n']}개가 {f1(gbm['cy_st'])}%, Graphics 모델 {ggr['cy_n']}개가 {f1(ggr['cy_st'])}%입니다. "
                                                    f"한국 Big&Mega Logo 모델 {SV('GRAPHIC','Big&Mega Logo','KOR','n')}개의 판매율은 {f1(SV('GRAPHIC','Big&Mega Logo','KOR','st'))}%로 한국 평균 {f1(st_now['KOR'])}%보다 낮았지만, {S25} 마감에서는 한국 평균보다 높아 '엇갈림'입니다. "
                                                    f"Monotive 모델은 {S25} 마감 판매율이 {f1(gmt['ly_cl_st'])}%였는데, {S26}에 다시 낸 모델 {gmt['cy_n']}개는 {f1(gmt['cy_st'])}%였습니다. "
                                                    f"{S27} RAW에는 Small & Medium Logo 모델이 {gsm['ny_n']}개로 가장 많고, Graphics 모델 {ggr['ny_n']}개와 Monotive 모델 {gmt['ny_n']}개가 있습니다.",
         ev=AXE("GRAPHIC", "Small & Medium Logo", "cy_n", "cy_st", "ny_n") + AXE("GRAPHIC", "Big&Mega Logo", "cy_n", "cy_st") + AXE("GRAPHIC", "Graphics", "cy_n", "cy_st", "ny_n") +
            [SR("GRAPHIC", "Big&Mega Logo", "KOR", "n", f"{S26} 모델 수"), SR("GRAPHIC", "Big&Mega Logo", "KOR", "st", f"{S26} 판매율"), now_ev[1]] + AXE("GRAPHIC", "Monotive", "ly_cl_st", "cy_n", "cy_st", "ny_n")),
    dict(tag="가격대 · 한국 낮은 가격 높음 신호", text=f"가격대 8~9만 원 모델 {pb89['cy_n']}개의 {S26A} 판매율은 {f1(pb89['cy_st'])}%(한국 {f1(pb89['kor_st'])}%)로, 10~14만 원 모델 {pb1014['cy_n']}개의 {f1(pb1014['cy_st'])}%(한국 {f1(pb1014['kor_st'])}%)보다 높습니다. "
                                                  f"8~9만 원 모델 {pb89['cy_n']}개는 Slim·Rib 모델과 같은 모델이라 가격과 소재의 영향이 섞여 있습니다. {S27} RAW 모델 {CNT['n27']}개는 가격대가 {pb_tba}개 TBA입니다.",
         ev=AXE("PRICE_BAND", "8~9만", "cy_n", "cy_st", "kor_st") + AXE("PRICE_BAND", "10~14만", "cy_n", "cy_st", "kor_st") + CE("n27") + [AX("PRICE_BAND", "TBA", "ny_n")]),
    dict(tag="제품 무게감", text=f"제품 무게감 Mid Light 모델 {pw_ml['cy_n']}개의 {S26A} 판매율은 {f1(pw_ml['cy_st'])}%(한국 {f1(pw_ml['kor_st'])}%)로 Mid 모델 {pw_mid['cy_n']}개의 {f1(pw_mid['cy_st'])}%보다 높습니다. "
                                  f"Mid Light 모델은 {pw_ml['cy_n']}개뿐이고 입고량이 가장 많은 모델의 비중이 커서, 그 모델을 빼면 판매율이 {f1(SV('PRDT_WEIGHT','Mid Light','ALL','ex_top_st'))}%로 내려갑니다. {S27} RAW에는 Mid Light 모델이 {pw_ml['ny_n']}개, Mid 모델이 {pw_mid['ny_n']}개 있습니다.",
         ev=AXE("PRDT_WEIGHT", "Mid Light", "cy_n", "cy_st", "kor_st", "ny_n") + AXE("PRDT_WEIGHT", "Mid", "cy_n", "cy_st", "ny_n") + [SR("PRDT_WEIGHT", "Mid Light", "ALL", "ex_top_st", "입고 1위 뺀 판매율")]),
]

combos = [
    dict(tag="조합 · 두 해 확인 없음", text=f"칸 2·3개를 묶은 조합 중 부록 '판정 기준'의 조합 기준을 넘은 조합은 전체·한국·중국 모두 없습니다. "
                                         f"{S26} 후드티 모델이 {O['n26']}개뿐이라 칸을 둘만 묶어도 모델 수가 기준에 모자랍니다. 그래서 {S27} RAW 모델 판정도 조합으로는 가를 수 없었습니다.",
         ev=[R("own.n26", f"{S26} HD 모델 수")]),
]
effects = []
cells_note = dict(text=f"라이프스타일 × 핏 칸 중 모델 4개 이상인 칸은 {so} 하나입니다. 이 칸 모델 {CELLS[so]['n']}개의 {S26} 판매율은 전체 {f1(CELLS[so]['st']['ALL'])}%, 한국 {f1(CELLS[so]['st']['KOR'])}%, 중국 {f1(CELLS[so]['st']['CHN'])}%로 후드티 평균보다 조금 높았고, "
                       f"{S27} RAW에도 이 칸 모델이 {CELLS[so]['ny_n']}개 있습니다. 칸 평균과 8%p 이상 다른 사양은 나오지 않았습니다.",
                  ev=[CEL(so, "n", f"{S26} 모델 수"), CEL(so, "st", f"{S26} 판매율"), CEL(so, "st", f"{S26} 판매율", "KOR"), CEL(so, "st", f"{S26} 판매율", "CHN"), CEL(so, "ny_n", f"{S27} RAW 모델 수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
p2 = [
    dict(src="티몰", title="티몰 후드티는 기모 상품과 긴팔 레이어드 상품의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 후드티 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 기모(加绒) {tk('기모')['per_vs_all']}, 긴팔(长袖) {tk('Long')['per_vs_all']}, 여유 핏(宽松) {tk('Over')['per_vs_all']}, 조직(华夫·罗纹) {tk('조직')['per_vs_all']}, 그래픽(印花·字母) {tk('그래픽')['per_vs_all']}, "
             f"슬림(修身) {tk('Slim')['per_vs_all']}, 크롭(短款) {tk('크롭')['per_vs_all']}이었습니다. 상품 수로는 여유 핏 상품이 {f1(tk('Over')['n_pct'])}%, 기모 상품이 {f1(tk('기모')['n_pct'])}%, 그래픽 상품이 {f1(tk('그래픽')['n_pct'])}%였습니다.",
         compare=f"기모 상품의 상품당 판매량이 평균보다 많은 결과는 MLB {S26} 중국 Brushed 모델의 판매율이 중국 평균보다 높은 결과와 같습니다. "
                 f"그래픽 상품의 상품당 판매량이 평균보다 적은 결과도 MLB {S26} Graphics 모델의 판매율이 낮은 결과와 같습니다. 슬림 상품은 상품당 판매량이 평균의 절반이라, MLB Slim 신호와는 다릅니다.",
         use=f"{PLAN} 중국 본발주는 Brushed·Winter 모델부터 보고, Graphics 그래픽 모델은 늘리지 않습니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("기모", "Long", "Over", "조직", "그래픽", "Slim", "크롭")] +
            [TE("Over", "n_pct", "상품 수 비중(%)"), TE("기모", "n_pct", "상품 수 비중(%)"), TE("그래픽", "n_pct", "상품 수 비중(%)")],
         verdict={"기모": "같음", "그래픽": "같음", "Slim": "다름"}),
    dict(src="무신사", title="무신사 후드티 랭킹은 그래픽 상품명이 가장 많았고, 가격 가운데값은 6만 원 아래였습니다",
         saw=f"무신사 후드티 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 디자인 라벨이 Hoodie인 상품은 {f1(D_['hoodie']['pct'])}%였고, 나머지 {f1(D_['미분류']['pct'])}%는 디자인 라벨이 붙지 않았습니다. "
             f"Hoodie 상품의 가격 가운데값은 {n0(D_['hoodie']['price_med'])}원입니다. 상품명 키워드로는 그래픽·로고·레터링이 {mk_('그래픽')}개로 가장 많았고, 기모가 {mk_('기모')}개, 워싱이 {mk_('워싱')}개, "
             f"와플·립 조직이 {mk_('조직')}개, 헤비가 {mk_('Heavy')}개, 크롭이 {mk_('크롭')}개였습니다.",
         compare=f"그래픽 상품명이 가장 많은 결과는 MLB {S26} Graphics 모델의 판매율이 낮은 결과와 다릅니다. 기모 상품명이 두 번째로 많은 결과는 MLB {S26} 기모 모델이 늦게 팔리는 결과와 같습니다. "
                 f"Hoodie 가격 가운데값은 MLB {S26} 모델 대부분이 있는 10~14만 원 가격대보다 낮습니다.",
         use=f"{PLAN} 한국 정가는 바꾸지 않고, 한국 본발주는 {S26} 8~9만 원 모델처럼 판매율이 높았던 모델을 먼저 봅니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.hoodie.pct", "Hoodie 비중(%)"), R("market.musinsa.design.미분류.pct", "디자인 라벨 없음 비중(%)"),
             R("market.musinsa.design.hoodie.price_med", "Hoodie 가격 가운데값(원)")] + [MKE(k, f"{k} 상품 수") for k in ("그래픽", "기모", "워싱", "조직", "Heavy", "크롭")],
         verdict={"기모": "같음", "그래픽": "다름", "white": "같음", "grey": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 절반을 넘었고, 평점은 세탁·변형이 가장 낮았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, "
             f"촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, "
             "핏·사이즈 후기에는 오버핏이라 한 사이즈 줄여 샀다는 내용이 많았습니다.",
         compare=f"오버핏을 사이즈로 맞춰 입는다는 후기는 MLB {S26} Over 모델의 판매율이 Semi Over보다 높은 결과와 같은 쪽입니다. 두께·계절감 후기가 많은 결과는 기모 모델을 따로 보는 근거입니다.",
         use=f"{PLAN} 품평에서 Over·Semi Over 모델의 사이즈 편차와 세탁 뒤 변형을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "두께·계절감", "촉감·소재", "기장")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 후드티는 여유 핏이 7할이었고, Wellness 상품에는 그래픽이 거의 없었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 후드티 상품 {n0(br['n'])}개에서 핏은 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%, 슬림 {f1(GM('fit','슬림','경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len','숏(엉덩이)','경쟁사'))}%, 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%였습니다. 상품명에 그래픽·로고가 들어간 상품은 전체 {f1(bk('그래픽')['pct'])}%였고, "
             f"라이프스타일별로는 Wellness 상품 {br['by_lifestyle']['Wellness']['n']}개 중 {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%, Sportive street 상품 {br['by_lifestyle']['Sportive street']['n']}개 중 {f1(br['by_lifestyle']['Sportive street']['graphic_pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%, 슬림이 {f1(GA['fit']['슬림']['mlb28'])}%로 경쟁사와 비슷합니다. 크롭 기장은 MLB가 {f1(GA['len']['크롭(허리선)']['mlb28'])}%로 경쟁사보다 적습니다. "
                 f"Wellness 경쟁 상품에 그래픽이 거의 없는 결과는 MLB {S26} Graphics 모델의 판매율이 낮은 결과와 같은 쪽입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} Wellness 모델은 작은 로고 중심 구성을 유지하고, 시장 추가 모델의 핏은 PART 5에서 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), BKE("그래픽", "그래픽 상품명"),
             R("market.brands.by_lifestyle.Wellness.n", "경쟁사 Wellness 상품 수"), R("market.brands.by_lifestyle.Wellness.graphic_pct", "경쟁사 Wellness 그래픽 비중(%)"),
             R("market.brands.by_lifestyle.Sportive street.n", "경쟁사 Sportive street 상품 수"), R("market.brands.by_lifestyle.Sportive street.graphic_pct", "경쟁사 Sportive street 그래픽 비중(%)"),
             G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)"), G28("fit", "슬림", f"MLB {PLAN} 슬림 핏 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 기장 비중(%)")],
         verdict={"그래픽": "같음", "Slim": "다름", "grey": "같음", "white": "같음"}),
    dict(src="인스타", title="인스타 후드티 착장은 여유 핏이 8할이었고, 슬림 핏이 2할이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 후드티 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, "
             f"슬림은 {f1(ig['fit']['dist']['슬림'])}%, 레귤러는 {f1(ig['fit']['dist']['레귤러'])}%였습니다. 기장 라벨은 {ig['len']['labeled_posts']}건뿐이라 기장 비중은 쓰지 않았습니다. "
             f"컬러는 grey {f1(MKC['insta']['season']['dist']['grey'])}%, white {f1(MKC['insta']['season']['dist']['white'])}%가 많았습니다.",
         compare=f"인스타 착장의 슬림 비중은 MLB {PLAN} 기본 구성의 슬림 비중({f1(GA['fit']['슬림']['mlb28'])}%)보다 크고, MLB {S26} Slim 모델의 판매율이 가장 높은 결과와 같은 쪽입니다. "
                 "white 비중이 큰 결과는 한국 white 판매율이 낮은 MLB 결과와 다릅니다.",
         use=f"{S27} RAW의 Slim 모델 {fsl['ny_n']}개는 유지하고 본발주 우선 후보로 둡니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"),
             R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)"), R("color.market.insta.season.dist.white", "인스타 white 비중(%)"),
             G28("fit", "슬림", f"MLB {PLAN} 슬림 핏 비중(%)")] + AXE("FIT_INFO1", "Slim", "ny_n"),
         verdict={"Slim": "같음", "grey": "같음", "white": "다름"}),
    dict(src="RED", title="RED 후드티 착장은 grey가 4할이었고, 여유 핏 숏 기장이 대부분이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 후드티 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 슬림 {f1(rd['fit']['dist']['슬림'])}%, "
             f"레귤러 {f1(rd['fit']['dist']['레귤러'])}%였고, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"컬러는 grey {f1(rd['color']['dist']['grey'])}%, blue {f1(rd['color']['dist']['blue'])}%, black {f1(rd['color']['dist']['black'])}%, navy {f1(rd['color']['dist']['navy'])}%, white {f1(rd['color']['dist']['white'])}% 순이었고, "
             f"소재는 저지 {f1(rd['mat']['dist']['jersey'])}%였습니다.",
         compare=f"RED의 grey 비중은 MLB {S26} 중국 판매에서 grey가 차지한 {f1(MX('CHN','grey')[1]['sale_pct'])}%보다 훨씬 큽니다. 중국 grey 컬러 단위 {FV('CHN','grey','n')}개의 판매율은 {f1(FV('CHN','grey','st'))}%로 중국 평균보다 높지만 컬러 단위가 적어 신호입니다. "
                 f"RED의 슬림 비중은 MLB {PLAN} 기본 구성의 슬림 비중과 비슷합니다.",
         use=f"{PLAN} 중국 본발주에서 grey 컬러를 넣을지 {CHK} 판매율로 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"),
             R("market.red.season.fit.dist.슬림", "RED 슬림 핏 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"),
             R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("grey", "blue", "black", "navy", "white")] +
            [R("market.red.season.mat.dist.jersey", "RED 저지 비중(%)"), MR("CHN", "grey", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "grey", "n", f"{S26} 컬러 단위 수"), FR("CHN", "grey", "st", f"{S26} 판매율")],
         verdict={"grey": "같음", "white": "같음", "Slim": "다름"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 부드러운 촉감이 가장 많았고, 불만은 '디자인이 새롭지 않다'가 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(후드티 {vc['n_styles']}개 스타일, 매장 {vc['n_shops']}곳)에서 칭찬은 '촉감이 부드럽고 편하다(手感柔软舒适)'가 {posev('面料与做工', 0)}건, '원단이 튼튼하다(面料耐穿耐磨)'가 {posev('面料与做工', 1)}건, "
             f"'따뜻하다(保暖性好)'가 {posev('保暖', 0)}건이었습니다. 불만은 '디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, '체형을 탄다(挑身材)'가 {negev('版型', 0)}건, "
             f"'기장이 맞지 않는다(长度不合适)'가 {negev('衣长', 0)}건, '사이즈·품이 맞지 않는다(尺码/围度不合适)'가 {negev('版型', 1)}건, '색 선택이 적다(颜色选择少)'가 {negev('配色', 0)}건이었습니다.",
         compare=f"'디자인이 새롭지 않다' 불만이 가장 많은 결과는 MLB {S26}에 다시 낸 Monotive 모델의 판매율이 {S25} 마감보다 크게 낮은 결과와 같습니다. "
                 f"'체형을 탄다'는 불만은 Oldmoney 응답에서 많이 나왔는데, 중국 Oldmoney 판매율은 중국 평균보다 높았습니다.",
         use=f"{PLAN} 중국 그래픽 모델은 {S26} 그래픽을 그대로 반복하지 않고, {S27} RAW의 Monotive 모델은 PART 5에서 본발주 여부를 정합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), R("market.voc_cn.n_shops", "조사 매장 수"), PE("面料与做工", 0, "촉감 칭찬 수"), PE("面料与做工", 1, "원단 튼튼 칭찬 수"),
             PE("保暖", 0, "보온 칭찬 수"), NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"), NE("版型", 0, "체형을 탄다 불만 수"), NE("衣长", 0, "기장 불만 수"), NE("版型", 1, "사이즈 불만 수"), NE("配色", 0, "색 선택 적음 불만 수")],
         verdict={"그래픽": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Slim", claim="Slim·Rib Henley Neck 후드티는 판매율이 높다", own=f"{S26} Slim 모델 {fsl['cy_n']}개 {f1(fsl['cy_st'])}%로 가장 높음(신호)", action=f"{S27} RAW Slim 모델 {fsl['ny_n']}개 유지, 본발주 우선 후보"),
    dict(key="기모", claim="기모(Brushed)·Winter 후드티는 늦게 팔리고 중국에서 판매율이 높다", own=f"중국 Brushed {f1(sbr['chn_st'])}%로 중국 평균보다 높음, {S25} 마감 Winter {f1(swi['ly_cl_st'])}%", action=f"{S27} RAW Winter 모델 {swi['ny_n']}개 유지, 중국 본발주에서 먼저 봄"),
    dict(key="그래픽", claim="Graphics 그래픽과 다시 낸 그래픽은 판매율이 낮다", own=f"{S26} Graphics {f1(ggr['cy_st'])}%, Monotive {f1(gmt['cy_st'])}%", action=f"{S27} RAW Monotive 모델 본발주 여부를 PART 5에서 정함"),
    dict(key="white", claim="한국 white는 판매율이 낮다", own=f"한국 white {f1(FV('KOR','white','st'))}%로 두 해 모두 한국 평균보다 낮음", action="한국 본발주 white 비중을 26F 입고 비중보다 낮출지 확인"),
    dict(key="grey", claim="grey는 시장 비중이 크고 MLB 판매 비중은 작다", own=f"{S26} 판매 비중 한국 {f1(MX('KOR','grey')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','grey')[1]['sale_pct'])}%", action="중국 본발주에서 grey 추가 여부 확인"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {BORD}가 있는 모델이 없어 모든 모델을 한국·중국 두 지역 판정으로 봤습니다. "
                     f"판정 결과는 {CNT['n27']}개 모두 근거 없음입니다. {S26}와 {S25} 마감에서 같은 쪽으로 확인된 라벨값과 조합이 하나도 없어, 판정에 걸리는 라벨값이 없기 때문입니다. "
                     f"그래서 {PLAN} 구성은 {S27} RAW를 그대로 두고, 본발주 때 PART 1의 신호(Slim·Brushed·그래픽 반복)를 보고 모델마다 물량을 정합니다.",
                ev=CE("n27", "nob"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(mv['KOR']['total27'])}pcs, 중국 {n0(mv['CHN']['total27'])}pcs로 아직 없습니다. {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. "
                   f"제외 후보가 없어 옮길 물량도 없으므로 {PLAN} 물량은 이 페이지에서 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)
rec_groups = []
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['rec']}개 전부입니다. 제외 후보와 확대 후보가 모두 없어 늘리거나 뺄 묶음은 없습니다. "
                      f"{BORD}가 없으므로 모든 모델은 {PLAN} 본발주 때 물량을 정합니다.",
                 ev=CE("rec"))

# ── 컬러 ────────────────────────────────────────────────────────
kw_, kg_ = CO["region"]["KOR"]["fam"]["white"], CO["region"]["KOR"]["fam"]["grey"]
st_white_ls = next((x for x in CO["lifestyle"]["Street"]["KOR"]["lo"] if x["family"] == "white"), None)
color_blocks = [
    dict(tag="white · 한국 두 해 낮음", text=f"한국 white 컬러 단위(스타일 × 컬러) {kw_['n']}개의 {S26} 판매율은 {f1(kw_['st'])}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 낮았고, {S25} 상품 누적 판매율도 {f1(kw_['ly_st'])}%로 {S25} 평균 {f1(CO['region']['KOR']['ly_avg'])}%보다 낮았습니다. "
                                         f"{S26} 한국 입고의 {f1(kw_['stor_pct'])}%가 white였는데 한국 판매 비중은 {f1(kw_['sale_pct'])}%였습니다. "
                                         + (f"Street 라이프스타일 안에서도 한국 white 판매율은 {f1(st_white_ls['st'])}%로 Street 한국 평균 {f1(CO['lifestyle']['Street']['KOR']['avg'])}%보다 낮았습니다." if st_white_ls else ""),
         ev=[FR("KOR", "white", "n", f"{S26} 컬러 단위 수"), FR("KOR", "white", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "white", "ly_st", f"{S25} 상품 누적 판매율"),
             R("color.region.KOR.ly_avg", f"한국 {S25} 상품 누적 평균 판매율"), FR("KOR", "white", "stor_pct", f"{S26} 입고 비중(%)"), FR("KOR", "white", "sale_pct", f"{S26} 판매 비중(%)")] +
            ([E(st_white_ls["st"], f"Street 한국 white {S26} 판매율", "calc.color.lifestyle.Street.KOR.lo"), R("color.lifestyle.Street.KOR.avg", f"Street 한국 컬러 단위 {S26} 평균")] if st_white_ls else [])),
    dict(tag="black · white 판매 비중", text=f"한국 black 컬러 단위 {FV('KOR','black','n')}개의 판매율은 {f1(FV('KOR','black','st'))}%로 한국 평균과 차이가 작았고, 한국 판매 비중은 {f1(FV('KOR','black','sale_pct'))}%(입고 비중 {f1(FV('KOR','black','stor_pct'))}%)였습니다. "
                                            f"중국은 white 컬러 단위 {FV('CHN','white','n')}개가 {f1(FV('CHN','white','st'))}%, black {FV('CHN','black','n')}개가 {f1(FV('CHN','black','st'))}%로 중국 평균과 비슷했고, 중국 판매 비중은 white {f1(FV('CHN','white','sale_pct'))}%, black {f1(FV('CHN','black','sale_pct'))}%였습니다. "
                                            "white가 한국에서만 덜 팔렸습니다.",
         ev=[FR("KOR", "black", "n", f"{S26} 컬러 단위 수"), FR("KOR", "black", "st", f"{S26} 판매율"), FR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)"), FR("KOR", "black", "stor_pct", f"{S26} 입고 비중(%)"),
             FR("CHN", "white", "n", f"{S26} 컬러 단위 수"), FR("CHN", "white", "st", f"{S26} 판매율"), FR("CHN", "black", "n", f"{S26} 컬러 단위 수"), FR("CHN", "black", "st", f"{S26} 판매율"),
             FR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "black", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="grey · 중국 신호", text=f"중국 grey 컬러 단위 {FV('CHN','grey','n')}개의 {S26} 판매율은 {f1(FV('CHN','grey','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았지만, 컬러 단위가 {FV('CHN','grey','n')}개뿐이라 신호입니다. "
                                     f"중국 판매에서 grey가 차지한 비중은 {f1(FV('CHN','grey','sale_pct'))}%, 한국은 {f1(kg_['sale_pct'])}%였습니다. {S25} 중국 grey 상품 누적 판매율은 {f1(FV('CHN','grey','ly_st'))}%였습니다.",
         ev=[FR("CHN", "grey", "n", f"{S26} 컬러 단위 수"), FR("CHN", "grey", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "grey", "sale_pct", f"{S26} 판매 비중(%)"),
             FR("KOR", "grey", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "grey", "ly_st", f"{S25} 상품 누적 판매율")]),
    dict(tag="시장 컬러 · 중국 VOC", text=f"시장 네 곳 모두 grey 비중이 가장 컸습니다. 무신사 후드티 랭킹 상품은 grey {MKC['musinsa']['dist']['grey']}%, black {MKC['musinsa']['dist']['black']}%, navy {MKC['musinsa']['dist']['navy']}%였고, "
                                         f"경쟁사 상품은 grey {MKC['competitors']['all']['dist']['grey']}%, 인스타 게시물은 grey {f1(MKC['insta']['season']['dist']['grey'])}%, RED 게시물은 grey {f1(rd['color']['dist']['grey'])}%였습니다. "
                                         f"white 비중은 무신사 {MKC['musinsa']['dist']['white']}%, 경쟁사 {MKC['competitors']['all']['dist']['white']}%로 작았습니다. 중국 매장에서는 '색 선택이 적다' 불만이 {negev('配色', 0)}건, '색이 기본색 위주다' 불만이 {negev('配色', 1)}건 나왔습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("grey", "black", "navy", "white")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("grey", "white")] +
            [R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)"), R("market.red.season.color.dist.grey", "RED grey 비중(%)"), NE("配色", 0, "색 선택 적음 불만 수"), NE("配色", 1, "기본색 위주 불만 수")]),
]
top_color = dict(text=f"한국 white 컬러 단위의 {S26} 판매율이 {f1(kw_['st'])}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 낮고 {S25}에도 낮았는데 {S26} 한국 입고의 {f1(kw_['stor_pct'])}%가 white였기 때문에, "
                      f"{PLAN} 한국 본발주에서는 white 비중을 {S26} 입고 비중보다 낮출지 {CHK} 판매율로 정합니다. 시장 네 곳에서 비중이 가장 큰 grey는 {S26} 한국 판매 비중이 {f1(kg_['sale_pct'])}%라 함께 봅니다.",
                 ev=[FR("KOR", "white", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "white", "stor_pct", f"{S26} 입고 비중(%)"), FR("KOR", "grey", "sale_pct", f"{S26} 판매 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"GRAPHIC": "그래픽 종류", "PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직", "RA": "텍스처(Ra)", "NECK_TYPE": "넥 타입"}
col_rank = []
for col, vals in O["singles"].items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else t))
    regs, ev = [], []
    for r in ("KOR", "CHN"):
        vs = [(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) >= 3]
        if len(vs) < 2:
            continue
        vs.sort(key=lambda t: -t[1]["st"])
        (v1, a1), (v9, a9) = vs[0], vs[-1]
        lv = [(v, x) for v, x in vs if x.get("ly_n", 0) >= 2 and x.get("ly_st") is not None]
        same = ""
        if len(lv) >= 2:
            l1 = max(lv, key=lambda t: t[1]["ly_st"])
            same = (f" {S25} 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" {S25} 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · {S25} 마감 판매율"})
        regs.append(f"{RN_[r]} {S26} 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 모델 수"}]
    if not regs:
        one = [(v, x) for v, x in vals.items() if (x.get("ALL") or {}).get("n", 0) >= 3]
        if one:
            v, x = one[0]
            regs.append(f"모델 3개 이상인 값이 {nm(v)} 하나뿐이라 값끼리 비교하지 못했습니다. {nm(v)} 모델 {x['ALL']['n']}개의 {S26} 판매율은 {f1(x['ALL']['st'])}%입니다.")
            ev += [{"ref": f"calc.own.singles.{col}.{v}.ALL.n", "value": x["ALL"]["n"], "label": f"{nm(v)} · {S26} 모델 수"}, {"ref": f"calc.own.singles.{col}.{v}.ALL.st", "value": x["ALL"]["st"], "label": f"{nm(v)} · {S26} 판매율"}]
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가 ───────────────────────────────────────────────────
iw, aw = next((i, a) for i, a in enumerate(ADDS) if a["lifestyle"] == "Wellness")
wsl, wnsl = DNA26["Wellness Slim"], DNA26["Wellness Slim 아님"]

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{S26A} 후드티 판매율이 {f1(st_now['ALL'])}%로 {SW} {f1(st_sw['ALL'])}%보다 {hl_(st_now['ALL'], st_sw['ALL'])}지만 {S27} RAW 모델 {CNT['n27']}개 모두 두 해 확인된 라벨 근거가 없기 때문에, "
              f"{PLAN}는 {S27} RAW {CNT['rec']}개를 그대로 추천하고 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. {BORD}는 한국·중국 모두 없습니다.",
         ev=now_ev[:1] + sw_ev[:1] + CE("n27", "rec") + qty_ev),
    dict(text=f"Slim 핏 모델 {fsl['cy_n']}개(둘 다 Rib 조직 Henley Neck)의 {S26} 판매율이 {f1(fsl['cy_st'])}%로 가장 높고 Comfortable 모델 {fco['cy_n']}개는 {f1(fco['cy_st'])}%로 가장 낮았기 때문에, "
              f"{S27} RAW의 Slim 모델 {fsl['ny_n']}개는 본발주 우선 후보로 두고 Comfortable 모델 {fco['ny_n']}개는 {CHK} 판매율을 보고 정합니다. 두 핏 모두 모델이 {fsl['cy_n']}개씩이라 신호로만 봅니다.",
         ev=AXE("FIT_INFO1", "Slim", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n")),
    top_color,
    dict(text=f"한국 {S26} 판매율이 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮고 중국은 {f1(st_now['CHN'])}%로 {SW} {f1(st_sw['CHN'])}%보다 높기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정하고, 중국 본발주는 중국 판매율이 {f1(sbr['chn_st'])}%였던 Brushed 기모 모델부터 봅니다.",
         ev=[now_ev[1], sw_ev[1], now_ev[2], sw_ev[2], ord_ev[0]] + AXE("SLOT2_NM", "Brushed", "chn_st")),
]

WD = weekly_d()
p5 = [
    dict(text=f"{S27} RAW의 Comfortable 핏 모델은 {fco['ny_n']}개입니다. {S26} Comfortable 모델 {fco['cy_n']}개의 판매율은 {f1(fco['cy_st'])}%(한국 {f1(fco['kor_st'])}%)로 핏 가운데 가장 낮았고, Slim 모델 {fsl['cy_n']}개는 {f1(fsl['cy_st'])}%로 가장 높았습니다. "
              f"{S27} RAW의 Slim 모델은 {fsl['ny_n']}개입니다. {CHK} 판매율에서 Comfortable 판매율이 후드티 평균보다 낮게 끝나면, Comfortable 모델 수를 줄일지 본발주 전에 정합니다.",
         ev=AXE("FIT_INFO1", "Comfortable", "ny_n", "cy_n", "cy_st", "kor_st") + AXE("FIT_INFO1", "Slim", "cy_n", "cy_st", "ny_n")),
    dict(text=f"시장 추가 계산은 Wellness × Semi Over 모델 {aw['n']}개를 냈습니다. 경쟁사 Wellness 후드티의 여유 핏 비중이 {f1(aw['gaps'][0]['mkt'])}%인데 MLB {PLAN} Wellness 모델의 여유 핏 비중은 {f1(aw['gaps'][0]['mlb28'])}%이기 때문입니다. "
              f"그러나 {S26} Wellness Slim 모델 {wsl['n']}개의 판매율은 {f1(wsl['st'])}%로 Slim이 아닌 Wellness 모델 {wnsl['n']}개({f1(wnsl['st'])}%)보다 높았습니다. "
              f"시험 물량 상한은 한국 {n0(trial_k(aw))}pcs, 중국 {n0(trial_c(aw))}pcs이고, 참고 모델이 Slim 모델인 {nm26(aw['ref']['part'])}라 상한이 커졌습니다. "
              f"시장 추가 모델을 계산대로 넣을지, 1개로 줄여 시험할지 정합니다.",
         ev=[AEV(iw, "n", "Wellness 시장 추가 모델 수"), AEV(iw, "gaps.0.mkt", "경쟁사 Wellness 여유 핏 비중(%)"), AEV(iw, "gaps.0.mlb28", f"MLB {PLAN} Wellness 여유 핏 비중(%)"),
             E(wsl["n"], f"{S26} Wellness Slim 모델 수", "gap.dna_sum.evidence_26s.Wellness Slim.n"), E(wsl["st"], f"{S26} Wellness Slim 판매율", "gap.dna_sum.evidence_26s.Wellness Slim.st"),
             E(wnsl["n"], f"{S26} Wellness Slim 아닌 모델 수", "gap.dna_sum.evidence_26s.Wellness Slim 아님.n"), E(wnsl["st"], f"{S26} Wellness Slim 아닌 판매율", "gap.dna_sum.evidence_26s.Wellness Slim 아님.st"),
             AEV(iw, "trial.KOR.total", "Wellness 한국 시험 물량 상한(pcs)"), AEV(iw, "trial.CHN.total", "Wellness 중국 시험 물량 상한(pcs)"), E(1, "줄일 때 모델 수", "결정 대안")]),
    dict(text=f"Monotive 그래픽 모델은 {S25} 마감 판매율이 {f1(gmt['ly_cl_st'])}%였는데, {S26}에 다시 낸 모델 {gmt['cy_n']}개는 {f1(gmt['cy_st'])}%로 후드티 모델 가운데 낮은 편이었습니다. "
              f"중국 매장 불만 1위도 '디자인이 예년·경쟁사와 비슷하다'({negev('设计辨识度', 0)}건)입니다. "
              + (f"{S27} RAW에는 Monotive 모델 {nm27(mono27[0]['code'])}이 있습니다. " if mono27 else "")
              + f"이 모델을 본발주에 넣을지, 그래픽을 바꿔 넣을지 정합니다.",
         ev=AXE("GRAPHIC", "Monotive", "ly_cl_st", "cy_n", "cy_st") + [NE("设计辨识度", 0, "디자인이 비슷하다 불만 수")]),
    dict(text=f"Oldmoney 판매율은 한국 {f1(ls['Oldmoney']['kor_st'])}%(모델 {ls['Oldmoney']['kor_n']}개), 중국 {f1(ls['Oldmoney']['chn_st'])}%(모델 {ls['Oldmoney']['chn_n']}개)로 지역마다 달랐고, Wellness 판매율은 한국 {f1(ls['Wellness']['kor_st'])}%, 중국 {f1(ls['Wellness']['chn_st'])}%였습니다. "
              f"{S27} RAW에는 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개, Wellness 모델 {ls['Wellness']['ny_n']}개가 있습니다. 본발주 때 Oldmoney 모델을 중국 위주로, Wellness 모델을 한국 위주로 낼지 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "kor_st", "kor_n", "chn_st", "chn_n", "ny_n") + AXE("lifestyle", "Wellness", "kor_st", "chn_st", "ny_n")),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 기장 라벨이 {len_tba}개 모델에서 TBA이고, 가격대는 {pb_tba}개 모델에서 TBA입니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 RAW 모델이 늘거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + [AX("LENGTH_NM", "TBA", "ny_n"), AX("PRICE_BAND", "TBA", "ny_n")] + wd_ev(WD)),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·핏·시즌감·조직·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} 모델은 RAW 입력 단계이고, {BORD}가 있는 모델이 없습니다. 본발주 물량도 아직 없습니다.",
        f"{S26} 후드티 모델이 {O['n26']}개뿐이라 모델 1~2개인 라벨값이 많고, 두 해 모두 확인된 라벨값·조합이 없습니다.",
        f"{S27} RAW의 기장·가격대 라벨은 대부분 TBA입니다.",
        "티몰 상위 상품에는 라이브 방송 할인 상품이 많고, 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(iwin[0])}부터) 안의 게시물입니다. 인스타 기장 라벨 게시물은 {ig['len']['labeled_posts']}건뿐입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{S26A} 후드티 판매율이 {SW}보다 {gap_pp(st_now['ALL'], st_sw['ALL'])}%p {hl_(st_now['ALL'], st_sw['ALL'])}지만 {S27} RAW 모델 {CNT['n27']}개 모두 두 해 확인된 라벨 근거가 없기 때문에, {PLAN}는 RAW {CNT['rec']}개를 그대로 추천하고 본발주 때 모델별 물량을 정합니다.",
    f"· 물량 — {BORD}는 한국·중국 모두 없고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 한국 판매율은 {SW}보다 {gap_pp(st_now['KOR'], st_sw['KOR'])}%p {hl_(st_now['KOR'], st_sw['KOR'])}고, 중국 판매율은 {gap_pp(st_now['CHN'], st_sw['CHN'])}%p {hl_(st_now['CHN'], st_sw['CHN'])}습니다.",
    f"· 점검 — 판매율이 가장 높은 Slim 핏은 {S27} RAW에 {fsl['ny_n']}개, 가장 낮은 Comfortable 핏은 {fco['ny_n']}개입니다.",
    f"· 컬러 — 한국 white가 두 해 모두 한국 평균보다 덜 팔렸는데 {S26} 한국 입고의 {f1(kw_['stor_pct'])}%가 white였습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[now_ev[0], sw_ev[0], PP("ALL"), PP("KOR"), PP("CHN")] + CE("n27", "rec") + AXE("FIT_INFO1", "Slim", "ny_n") + AXE("FIT_INFO1", "Comfortable", "ny_n") + [FR("KOR", "white", "stor_pct", f"{S26} 입고 비중(%)")])

# ── AI 판단 카드(옛 FW 원고 insights I1~I8)의 "그래서" 줄: 새 판 계획(RAW 유지·본발주 우선 후보·시장 추가·결정)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{BORD}가 없어 지금 정할 물량은 없습니다. 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs를 출발점으로 두고, {CHK} 한국 판매율을 보고 늘릴지 줄일지 정합니다.",
               ev=[ord_ev[0]]),
    "I2": dict(text=f"{S27} RAW의 Over 모델 {fov['ny_n']}개는 모두 유지합니다. {S26} Over 판매율 {f1(fov['cy_st'])}%가 Semi Over {f1(fso['cy_st'])}%보다 높았기 때문에, 본발주 때 Over 모델 물량을 Semi Over보다 먼저 정합니다.",
               ev=AXE("FIT_INFO1", "Over", "ny_n", "cy_st") + AXE("FIT_INFO1", "Semi Over", "cy_st")),
    "I3": dict(text=f"{S27} RAW의 Winter 모델 {swi['ny_n']}개는 모두 유지하고, 기모 모델 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=AXE("SLOT1_NM", "Winter", "ny_n")),
    "I4": dict(text=f"{S27} RAW의 Wellness 모델 {ls['Wellness']['ny_n']}개와 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개는 모두 유지합니다. 본발주 때 Wellness는 한국 물량부터, Oldmoney는 중국 물량부터 정합니다.",
               ev=AXE("lifestyle", "Wellness", "ny_n") + AXE("lifestyle", "Oldmoney", "ny_n")),
    "I5": dict(text=(f"{S27} RAW의 Monotive 모델 {nm27(mono27[0]['code'])}은 RAW에 남기고, 본발주에 넣을지는 PART 5 결정에서 정합니다." if mono27 else "Monotive 모델의 본발주 여부는 PART 5 결정에서 정합니다."),
               ev=[]),
    "I6": dict(text=f"{S27} RAW의 Slim 모델 {fsl['ny_n']}개는 유지하고 본발주 우선 후보로 둡니다. 시장 추가 계산은 Wellness Semi Over 모델 {aw['n']}개를 냈지만 {S26} Wellness는 Slim 판매율이 더 높아, PART 5에서 둘을 견줘 정합니다.",
               ev=AXE("FIT_INFO1", "Slim", "ny_n") + [AEV(iw, "n", "Wellness 시장 추가 모델 수")]),
    "I7": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. {S27} RAW 모델은 가격대가 아직 TBA라, 한국 정가를 정할 때 {S26} 8~9만 원 모델의 판매율이 10~14만 원 모델보다 높았던 결과를 참고합니다.",
               ev=[]),
    "I8": dict(text=f"{BORD}에는 컬러 물량이 없어, {PLAN} 한국 본발주에서 white 비중을 {S26} 한국 입고 비중 {f1(kw_['stor_pct'])}%보다 낮출지 {CHK} 판매율로 정합니다.",
               ev=[FR("KOR", "white", "stor_pct", f"{S26} 입고 비중(%)")]),
}
# 옛 FW 원고에서 넘어온 화면 문장 중 문장 명확성 금지 표현을 뜻을 바꾸지 않고 고친 표(override·r84 단계 FW에서 적용) — 검사 뒤 채움
fw_fix = [
    ['판매는 Over가 가장 강합니다', '판매는 Over가 Semi Over보다 높습니다'],   # 12/22 FW 공통 검사(clarity)
    ['Over는 26F·25F 마감 두 시즌 모두 평균 이상이고 한국·중국 모두 같은 방향입니다.', 'Over 판매율이 26F·25F 마감 두 시즌 모두 평균 이상이고, 한국과 중국 판매율도 모두 평균 이상입니다.'],   # 12/22 FW 공통 검사(clarity)
    # 1단계 공통 문장 — HD는 두 해 판매 근거로 늘리거나 뺄 27F RAW 모델이 없음
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {PLAN}에 유지합니다.",
     f"{S26}·{S25} 두 해 판매 근거로 늘리거나 뺄 {S27} RAW 모델이 없기 때문에, {S27} RAW 모델 {CNT['n27']}개를 {PLAN}에 모두 유지합니다."],
    [f"{S26}·{S25} 두 해 모두 판매율이 높았던 사양이 있기 때문에, 그 사양의 모델을 {PLAN}에 유지합니다.",
     f"{S26}·{S25} 두 해 판매 근거로 늘리거나 뺄 {S27} RAW 모델이 없기 때문에, {S27} RAW 모델 {CNT['n27']}개를 {PLAN}에 모두 유지합니다."],
    [f"{PLAN} 라이프스타일별 모델 수는 {S27} RAW 대비 Street 6개에서 6개로, Sportive 3개에서 3개로, Oldmoney 3개에서 3개로, Wellness 5개에서 8개로 바꿉니다.",
     f"{PLAN} 라이프스타일별 모델 수는 Wellness만 {S27} RAW 5개에서 8개로 늘리고, Street 6개·Sportive 3개·Oldmoney 3개는 {S27} RAW와 같습니다."],
    # 옛 FW 레이아웃(PART 01 ①·②)의 지난 숫자 → 지금 팩 숫자(pack.internal.summary·scale.hits·axes)
    ["한국 판매율이 38.1%에서 35.7%로 내렸습니다.", f"한국 판매율이 {st_sw['KOR']}%에서 {st_now['KOR']}%로 내렸습니다."],
    ["중국 판매율이 35.3%에서 39.5%로 올랐습니다.", f"중국 판매율이 {st_sw['CHN']}%에서 {st_now['CHN']}%로 올랐습니다."],
    ["평균 이상 팔린 스타일 비율은 29.4%(25F 마감 34.8%)이지만, 이 스타일들이 전체 입고의 41.9%를 받았습니다.",
     f"평균 이상 팔린 스타일 비율은 {PK['internal']['scale']['hits']['cy']['TTL']['hit_rate']}%(25F 마감 34.8%)이지만, 이 스타일들이 전체 입고의 {PK['internal']['scale']['hits']['cy']['TTL']['hit_stor_share']}%를 받았습니다."],
    ["전체 예상 마감 판매율도 55.0%로", f"전체 예상 마감 판매율도 {PK['internal']['scale']['category']['est_close_st']}%로"],
    ["26F 17개 중 전체 평균 이상 팔린 5개(적중률 29.4%)에 전체 입고의 41.9%를 실어",
     f"26F 모델 17개에서 전체 평균 이상 팔린 모델 6개(적중률 {PK['internal']['scale']['hits']['cy']['TTL']['hit_rate']}%)에 전체 입고의 {PK['internal']['scale']['hits']['cy']['TTL']['hit_stor_share']}%를 실어"],
    ["26F 17개 중 전체 평균 이상 팔린 6개(적중률 35.3%)에", "26F 모델 17개에서 전체 평균 이상 팔린 모델 6개(적중률 35.3%)에"],
    ["Double Knit는 32.8%입니다.", f"Double Knit는 {AXV('WEAVE', 'Double Knit', 'cy_st')}%입니다."],
    ["Semi Over는 34.5%입니다.", f"Semi Over는 {AXV('FIT_INFO1', 'Semi Over', 'cy_st')}%입니다."],
    ["26F에 새로 옮긴 Semi Over 7개는 34.5%로", f"26F에 새로 옮긴 Semi Over 7개는 {AXV('FIT_INFO1', 'Semi Over', 'cy_st')}%로"],
    ["시장 추가 모델은 1묶음(Wellness) 모두 3개입니다.", "시장 추가 모델은 1묶음(Wellness), 모두 3개입니다."],
    ["MLB는 1묶음(Wellness), 모두 3개를 더합니다.", "시장 추가 모델은 1묶음(Wellness), 모두 3개입니다."],
    ["MLB는 시장 추가 모델 중 Sportive를 뺀 0묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
     "시장 추가 모델 1묶음(Wellness)의 그래픽·조직·컬러는 DNA 기준에 맞춰 정했습니다."],
    [f"판매율이 두 해 모두 높았던 사양의 모델 0개는 {PLAN} 본발주 우선 후보로 둡니다.", f"판매율이 두 해 모두 높았던 사양에 해당하는 {S27} RAW 모델은 없어, {S27} RAW 모델을 모두 유지합니다."],
    # 옛 FW 원고의 구성안(모델 4개 제외 → 15개 등) — 새 판은 RAW 17개 유지
    ["27F는 입고를 다시 늘리기보다 26F 평균 아래였던 Graphics·Monotive·Comfortable·Polar Fleece 모델 4개를 빼고 15개로 구성합니다.",
     f"{PLAN}는 {S27} RAW 모델 {CNT['n27']}개를 유지하고, 26F 평균 아래였던 Graphics·Monotive·Comfortable·Polar Fleece 모델의 본발주 물량은 {CHK} 판매율을 보고 정합니다."],
    ["27F는 Street × Over 주력 모델을 유지하고, Comfortable은 Waffle 기모 모델만 남깁니다.",
     f"{PLAN}는 Street × Over 주력 모델을 유지하고, {S27} RAW의 Comfortable 모델은 PART 05 결정 1에서 {CHK} 판매율을 보고 정합니다."],
    ["27F 한국에는 한국 판매율이 낮았던 셰리프 레터링의 후속을 빼고, 중국에는 중국 평균보다 팔린 Oldmoney × Jacquard에 겨울 모델을 추가합니다.",
     f"{PLAN} 본발주 때 한국은 한국 판매율이 낮았던 셰리프 레터링 후속 모델의 물량을 늘리지 않고, 중국은 판매율이 중국 평균보다 높았던 Oldmoney × Jacquard를 우선 후보로 봅니다."],
    ["Over는 두 지역 모두 강했고, Wellness × Slim은 한국, Oldmoney는 중국에서만 강했습니다",
     "Over는 두 지역 모두 판매율이 지역 평균보다 높았고, Wellness × Slim은 한국에서만, Oldmoney는 중국에서만 높았습니다"],
    ["로 두 시즌 연속 강했고", "로 두 시즌 연속 중국 평균보다 높았고"],
    ["Over는 두 지역에, Slim과 Oldmoney는 지역을 나눠 배정해야 합니다.", "본발주 때 Over는 두 지역 물량을 함께 정하고, Slim은 한국 물량부터, Oldmoney는 중국 물량부터 정합니다."],
    ["로 두 지역에서 가장 강했습니다.", "로 두 지역에서 가장 높았습니다."],
    ["26F 조직 Fleece는 13.6%로 약했습니다.", "26F 조직 Fleece 판매율은 13.6%로 낮았습니다."],
    # 기사 표의 'MLB에 뜻하는 것' — 옛 구성안 문장
    ["— 27F Brushed 5개를 지키는 근거입니다.", f"— {S27} RAW의 Brushed 모델을 유지하는 근거입니다."],
    ["26F 중국 후드 입고 −42.5%는 출고 조정과 같은 방향 — 27F 중국 물량은 1월에 출고 계획과 맞춥니다.",
     f"26F 중국 후드 입고 −42.5%는 회사의 출고 조정 설명과 맞습니다 — {PLAN} 중국 물량은 본발주 때 출고 계획과 맞춥니다."],
    ["— 중국 Jacquard는 Brushed 겨울 1개를 더합니다.", "— 중국 Oldmoney × Jacquard는 본발주 때 겨울 소재 모델과 함께 봅니다."],
    ["— Graphics·Monotive 2개를 빼는 근거입니다.", "— Graphics·Monotive 모델을 본발주 우선 후보로 두지 않는 근거입니다."],
    ["27F Brushed·Mid Light 방향과 맞습니다 — 텐셀 Slim을 Mid Light로 바꾸는 근거입니다.", f"{S27} RAW의 Brushed·Mid Light 모델 방향과 맞습니다."],
    # AI 판단 카드 본문(옛 원고) — 금지 표현·옛 물량 규칙
    ["물량을 늘리는 곳은 한국에서는 한국 평균 이상 라벨 조합(Street × Over, Wellness × Slim)으로 한정합니다.",
     "한국 본발주에서 물량을 늘릴 후보는 한국 평균 이상 라벨 조합(Street × Over, Wellness × Slim)으로 한정합니다."],
    ["25F 같은 주 비교는 같은 방향입니다.", "25F 같은 주와 비교해도 결론은 같습니다."],
    ["25F 마감과 이번 주 흐름이 같은 방향이지만", "25F 마감과 이번 주 흐름이 같은 결론을 가리키지만"],
    ["라벨 조합은 늘리되 1차 발주는 계산 물량의 절반에서 시작하는 단계로 나눕니다.", f"두 라이프스타일의 본발주 물량은 {CHK} 판매율을 보고 지역별로 정합니다."],
    ["26F 두 지역 모두 같은 방향이지만 각각 1~2개 스타일 결과이고 25F 한국 Wellness는 약했습니다.",
     "26F 두 지역 결과가 서로 맞지만 각각 1~2개 스타일 결과이고, 25F 한국 Wellness 마감 판매율은 23.1%로 낮았습니다."],
    ["작년 히트 그래픽을 다시 내면 약했습니다", "작년 히트 그래픽을 다시 내면 덜 팔렸습니다"],
    ["로고 유형 Monogram Big Lux는 25F 마감 42.1%로 약했다가 26F 52.2%로 가장 강해졌습니다. 반복이 항상 약한 것은 아니며,",
     "로고 유형 Monogram Big Lux는 25F 마감 42.1%로 낮았다가 26F 52.2%로 가장 높아졌습니다. 다시 낸 디자인이 늘 덜 팔리는 것은 아니며,"],
    ["Slim 모델은 3개까지만 두고 1차 발주를 나눠 냅니다.", f"{S27} RAW의 Slim 모델은 유지하되 더 늘리지는 않습니다."],
    ["경쟁사 분포와 판매가 같은 방향이지만", "경쟁사 분포와 MLB 판매가 같은 결론을 가리키지만"],
    ["라벨 기준 6개 중 5개에서", "라벨 기준 6개를 보면 5개에서"],
    ["27F RAW 기장(LENGTH_NM)은", "27F RAW 기장 라벨은"],
] + nopre_fix("후드티")
cut_note = dict(text=f"제외 후보는 없습니다. {S27} RAW 모델 가운데 판매율이 낮은 조합에만 해당하는 모델이 없어, 뺄 모델도 옮길 물량도 없습니다.", ev=CE("cut"))

out = dict(stem=STEM, title=f"HD {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="핏·넥",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 Comfortable 모델 {fco['ny_n']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 줄입니다"],
                    recommend=f"{CHK} 판매율을 보고 줄입니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {aw['n']}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "1개로 줄여 시험합니다"],
                    recommend="1개로 줄여 시험합니다", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finish(out, [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5], p2)
print("claims", [(c["key"], c["grade"]) for c in claims])
