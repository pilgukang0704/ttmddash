"""12/21 새 판 SWT(스웨터) FW 원고 — ne_write_HD_FW.py · ne_write_DJ.py 틀. 28S 원고(ne_write_SWT.py → SWT_28S)는 건드리지 않는다.
품목 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 30개 · 25F 20개 · 27F RAW 47개. 27F 선발주는 한국·중국 모두 0pcs(선발주 모델 없음).
- 라벨 판정 칸: 넥 타입·원사 번수·원사 굵기·조직·그래픽 종류·제품 무게감·텍스처(Ra)·소재 8개.
- 두 해 확인 조합: Heavy × Wool Blend 높음(27F RAW 7개 → 확대 후보), Round × Wool Blend 낮음(27F RAW 5개 → 제외 후보).
  Zip Up 넥 단독 높음(확대 후보 1개 더). 제외 후보 5개를 빼면 추천 42개. 선발주가 없어 옮길 물량은 없다.
- 가디건(26F 55.5%) > 풀오버(30.0%)인데 27F RAW는 풀오버 27개 · 가디건 20개.
- 시장 추가 4묶음(Wellness·Oldmoney·Sportive·Street(UNISEX)). Crewneck(라운드 넥) 묶음은 Round × Wool Blend 두 해 낮음과 어긋나 PART 5 결정.
- 컬러: 중국 white 두 해 높음, 중국 brown·pink 두 해 낮음(확실). 한국은 차이 없음. 선발주가 없어 27F 컬러 비중은 0.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_SWT_FW.py  →  analysis/new/SWT.json
"""
import os
os.environ["NE_STEM"] = "SWT"
from ne_write_fw_kit import *  # noqa: E402,F403

IKO_ = "스웨터"
# ── 축 값 ─────────────────────────────────────────────────────────
LS4 = ("Oldmoney", "Wellness", "Sportive", "Street")
ls = {v: AXR("lifestyle", v) for v in LS4}
kc, kp = AXR("ITEM_KIND", "가디건"), AXR("ITEM_KIND", "풀오버")
nzu, nrd, ncl, nyn = AXR("NECK_TYPE", "Zip Up"), AXR("NECK_TYPE", "Round"), AXR("NECK_TYPE", "Collar"), AXR("NECK_TYPE", "Y Neck")
fov, fsl, fco, fso = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Slim"), AXR("FIT_INFO1", "Comfortable"), AXR("FIT_INFO1", "Semi Over")
whv, wml, wmd, wlt = AXR("PRDT_WEIGHT", "Heavy"), AXR("PRDT_WEIGHT", "Mid Light"), AXR("PRDT_WEIGHT", "Mid"), AXR("PRDT_WEIGHT", "Light")
pb20, pb15 = AXR("PRICE_BAND", "≥20만"), AXR("PRICE_BAND", "15~19만")
lreg, lsc, lcr = AXR("LENGTH_NM", "Regular"), AXR("LENGTH_NM", "Semi Crop"), AXR("LENGTH_NM", "Crop")
pb_tba = AXV("PRICE_BAND", "TBA", "ny_n")
gr_tba = AXV("GRAPHIC", "TBA", "ny_n")
HWB, RWB, MAH, RHV = "Heavy × Wool Blend", "Round × Wool Blend", "Monogram Aop × Heavy", "Round × Heavy"
hwb, rwb = CV("ALL", HWB, "ny_codes"), CV("ALL", RWB, "ny_codes")
WS = "Wellness × Slim"
sp_ = sum(1 for m in up_m if m["lifestyle"] == "Street")


def cc(reg, name, *fs):
    lb = {"n": f"{S26} 모델 수", "st": f"{S26} 판매율", "ly_st": f"{S25} 마감 판매율", "ny_n": f"{S27} RAW 모델 수", "ex_top_st": "입고 1위 뺀 판매율",
          "expect": "단독 값으로 예상한 판매율", "effect": "조합 효과(%p)", "ly_n": f"{S25} 모델 수"}
    return [CR(reg, name, f, lb[f]) for f in fs]


# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 스웨터(SWT) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {updown(yoy['ALL'])}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 없습니다. "
                     f"라벨 판정에는 넥 타입, 원사 번수, 원사 굵기, 조직, 그래픽 종류, 제품 무게감, 텍스처(Ra), 소재 {len(O['cols'])}개 칸을 썼고, 니트 종류·라이프스타일·핏·가격대는 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + [R("own.n26", f"{S26} SWT 모델 수"), R("own.n25", f"{S25} SWT 모델 수"), R("own.n27", f"{S27} RAW 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"니트 종류·라이프스타일·핏처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"니트 종류 · 가디건 높음", text=f"니트 종류별 {S26A} 판매율은 가디건 모델 {kc['cy_n']}개가 {f1(kc['cy_st'])}%({SW} {f1(kc['ly_sw_st'])}%), 풀오버 모델 {kp['cy_n']}개가 {f1(kp['cy_st'])}%({SW} {f1(kp['ly_sw_st'])}%)입니다. "
                                                 f"가디건은 {S26} 스웨터 판매 수량의 {f1(kc['cy_sale_pct'])}%를 차지했고, {S25} 마감에서도 가디건 {f1(kc['ly_cl_st'])}%, 풀오버 {f1(kp['ly_cl_st'])}%로 가디건 판매율이 높았습니다. "
                                                 f"그런데 {S27} RAW는 풀오버 모델이 {kp['ny_n']}개, 가디건 모델이 {kc['ny_n']}개로 풀오버가 더 많습니다.",
         ev=AXE("ITEM_KIND", "가디건", "cy_n", "cy_st", "ly_sw_st", "cy_sale_pct", "ly_cl_st", "ny_n") + AXE("ITEM_KIND", "풀오버", "cy_n", "cy_st", "ly_sw_st", "ly_cl_st", "ny_n")),
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Oldmoney {f1(ls['Oldmoney']['cy_st'])}%({SW} {f1(ls['Oldmoney']['ly_sw_st'])}%), Sportive {f1(ls['Sportive']['cy_st'])}%({f1(ls['Sportive']['ly_sw_st'])}%), "
                                                 f"Street {f1(ls['Street']['cy_st'])}%({f1(ls['Street']['ly_sw_st'])}%), Wellness {f1(ls['Wellness']['cy_st'])}%입니다. 네 라이프스타일 모두 {SW}보다 판매율이 낮거나 {SW} 값이 없습니다. "
                                                 f"Sportive 모델 {ls['Sportive']['cy_n']}개는 판매율이 높지만 모델이 적고, Wellness 모델 {ls['Wellness']['cy_n']}개는 {S26}에 처음 나눈 라이프스타일이라 {SW} 값이 없습니다. "
                                                 f"{S27} RAW 모델 수는 Oldmoney가 {S26} {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로, Street가 {ls['Street']['cy_n']}개에서 {ls['Street']['ny_n']}개로 늘었고, "
                                                 f"Wellness는 {ls['Wellness']['cy_n']}개에서 {ls['Wellness']['ny_n']}개로, Sportive는 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로 줄었습니다.",
         ev=[x for v in ("Oldmoney", "Sportive", "Street") for x in AXE("lifestyle", v, "cy_st", "ly_sw_st", "cy_n", "ny_n")] + AXE("lifestyle", "Wellness", "cy_st", "cy_n", "ny_n")),
    dict(tag="넥 타입 · Zip Up 높음 · Round 낮음 (두 해 확인)", text=f"넥 타입 Zip Up 모델 {SV('NECK_TYPE','Zip Up','ALL','n')}개의 {S26} 판매율은 {f1(SV('NECK_TYPE','Zip Up','ALL','st'))}%로 전체 평균 {f1(O['avg']['ALL'])}%보다 높았고, {S25} 마감도 {f1(SV('NECK_TYPE','Zip Up','ALL','ly_st'))}%로 높아 '확실'입니다. "
                                                                f"한국·중국 모두 같은 결과입니다. 반대로 Round 모델 {SV('NECK_TYPE','Round','ALL','n')}개는 {f1(SV('NECK_TYPE','Round','ALL','st'))}%로 두 해 모두 평균보다 낮았습니다. "
                                                                f"{S27} RAW에는 Zip Up 모델 {nzu['ny_n']}개, Round 모델 {nrd['ny_n']}개, Collar 모델 {ncl['ny_n']}개가 있습니다.",
         ev=[SR("NECK_TYPE", "Zip Up", "ALL", "n", f"{S26} 모델 수"), SR("NECK_TYPE", "Zip Up", "ALL", "st", f"{S26} 판매율"), R("own.avg.ALL", f"{S26} 전체 평균 판매율"), SR("NECK_TYPE", "Zip Up", "ALL", "ly_st", f"{S25} 마감 판매율"),
             SR("NECK_TYPE", "Round", "ALL", "n", f"{S26} 모델 수"), SR("NECK_TYPE", "Round", "ALL", "st", f"{S26} 판매율")] + AXE("NECK_TYPE", "Zip Up", "ny_n") + AXE("NECK_TYPE", "Round", "ny_n") + AXE("NECK_TYPE", "Collar", "ny_n")),
    dict(tag="제품 무게감 · Heavy", text=f"제품 무게감 Heavy 모델 {whv['cy_n']}개의 {S26A} 판매율은 {f1(whv['cy_st'])}%({SW} {f1(whv['ly_sw_st'])}%)이고, {S26} 스웨터 판매 수량의 {f1(whv['cy_sale_pct'])}%를 차지했습니다. "
                                         f"Mid Light 모델 {wml['cy_n']}개는 {f1(wml['cy_st'])}%, Mid 모델 {wmd['cy_n']}개는 {f1(wmd['cy_st'])}%, Light 모델 {wlt['cy_n']}개는 {f1(wlt['cy_st'])}%입니다. "
                                         f"{S27} RAW에는 Heavy 모델이 {whv['ny_n']}개로 줄고, Mid Light {wml['ny_n']}개, Light {wlt['ny_n']}개로 가벼운 모델이 늘었습니다.",
         ev=AXE("PRDT_WEIGHT", "Heavy", "cy_n", "cy_st", "ly_sw_st", "cy_sale_pct", "ny_n") + AXE("PRDT_WEIGHT", "Mid Light", "cy_n", "cy_st", "ny_n") + AXE("PRDT_WEIGHT", "Mid", "cy_n", "cy_st") + AXE("PRDT_WEIGHT", "Light", "cy_n", "cy_st", "ny_n")),
    dict(tag="그래픽 종류 · Monogram Aop 높음 (두 해 확인)", text=f"그래픽 종류 Monogram Aop 모델 {SV('GRAPHIC','Monogram Aop','ALL','n')}개의 {S26} 판매율은 {f1(SV('GRAPHIC','Monogram Aop','ALL','st'))}%로 두 해 모두 평균보다 높았고, "
                                                             f"Small & Medium Logo 모델 {SV('GRAPHIC','Small & Medium Logo','ALL','n')}개는 {f1(SV('GRAPHIC','Small & Medium Logo','ALL','st'))}%로 두 해 모두 평균보다 낮았습니다. "
                                                             f"{S27} RAW는 그래픽 칸이 {gr_tba}개 모델에서 TBA라, Monogram Aop 모델이 몇 개인지 라벨로는 셀 수 없습니다. 상품명에 '모노그램'이 들어간 RAW 모델은 많지만 라벨 입력을 확인해야 합니다.",
         ev=[SR("GRAPHIC", "Monogram Aop", "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", "Monogram Aop", "ALL", "st", f"{S26} 판매율"), SR("GRAPHIC", "Small & Medium Logo", "ALL", "n", f"{S26} 모델 수"),
             SR("GRAPHIC", "Small & Medium Logo", "ALL", "st", f"{S26} 판매율"), AX("GRAPHIC", "TBA", "ny_n")]),
    dict(tag="핏 · 기장", text=f"핏별 {S26A} 판매율은 Over 모델 {fov['cy_n']}개가 {f1(fov['cy_st'])}%, Slim 모델 {fsl['cy_n']}개가 {f1(fsl['cy_st'])}%, Comfortable 모델 {fco['cy_n']}개가 {f1(fco['cy_st'])}%입니다. "
                                  f"기장은 Regular 모델 {lreg['cy_n']}개가 {f1(lreg['cy_st'])}%, Semi Crop 모델 {lsc['cy_n']}개가 {f1(lsc['cy_st'])}%, Crop 모델 {lcr['cy_n']}개가 {f1(lcr['cy_st'])}%였습니다. "
                                  f"{S27} RAW는 Semi Over 모델이 {fso['ny_n']}개, Comfortable 모델이 {fco['ny_n']}개로 늘었고, Over 모델은 {fov['ny_n']}개로 줄었습니다.",
         ev=AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Slim", "cy_n", "cy_st") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Semi Over", "ny_n") +
            AXE("LENGTH_NM", "Regular", "cy_n", "cy_st") + AXE("LENGTH_NM", "Semi Crop", "cy_n", "cy_st") + AXE("LENGTH_NM", "Crop", "cy_n", "cy_st")),
    dict(tag="가격대 · 고가 가디건 높음", text=f"가격대 20만 원 이상 모델 {pb20['cy_n']}개의 {S26A} 판매율은 {f1(pb20['cy_st'])}%로, 15~19만 원 모델 {pb15['cy_n']}개의 {f1(pb15['cy_st'])}%보다 높습니다. "
                                             f"20만 원 이상 모델은 대부분 Monogram Aop 가디건이라 가격보다 디자인의 영향이 큽니다. {S27} RAW 모델 {CNT['n27']}개는 가격대가 {pb_tba}개 모두 TBA입니다.",
         ev=AXE("PRICE_BAND", "≥20만", "cy_n", "cy_st") + AXE("PRICE_BAND", "15~19만", "cy_n", "cy_st") + CE("n27") + [AX("PRICE_BAND", "TBA", "ny_n"), E(20, "가격대 이름 숫자(만 원)", "pack.axes PRICE_BAND ≥20만")]),
]

combos = [
    dict(tag="전체·중국 높음 · 두 해 확인", text=f"{HWB} 조합 모델 {CV('ALL',HWB,'n')}개의 {S26} 판매율은 {f1(CV('ALL',HWB,'st'))}%, {S25} 마감은 {f1(CV('ALL',HWB,'ly_st'))}%로 두 해 모두 전체 평균보다 높았습니다. "
                                         f"중국만 보면 {f1(CV('CHN',HWB,'st'))}%입니다. 입고가 가장 많은 모델을 빼도 {f1(CV('ALL',HWB,'ex_top_st'))}%라 한 모델의 결과가 아닙니다. "
                                         f"{S27} RAW에는 이 조합 모델이 {CV('ALL',HWB,'ny_n')}개 있습니다.",
         ev=cc("ALL", HWB, "n", "st", "ly_st", "ex_top_st", "ny_n") + cc("CHN", HWB, "st")),
    dict(tag="전체·중국 낮음 · 두 해 확인", text=f"{RWB} 조합 모델 {CV('ALL',RWB,'n')}개의 {S26} 판매율은 {f1(CV('ALL',RWB,'st'))}%, {S25} 마감은 {f1(CV('ALL',RWB,'ly_st'))}%로 두 해 모두 전체 평균보다 낮았습니다. "
                                         f"중국만 보면 {f1(CV('CHN',RWB,'st'))}%입니다. {S27} RAW에는 이 조합 모델이 {CV('ALL',RWB,'ny_n')}개 있고, 이 모델들이 제외 후보입니다.",
         ev=cc("ALL", RWB, "n", "st", "ly_st", "ny_n") + cc("CHN", RWB, "st")),
    dict(tag="전체 높음 · 두 해 확인 · RAW 라벨 없음", text=f"{MAH} 조합 모델 {CV('ALL',MAH,'n')}개의 {S26} 판매율은 {f1(CV('ALL',MAH,'st'))}%로 두 해 모두 평균보다 높았습니다. "
                                                     f"{S27} RAW는 그래픽 칸이 대부분 TBA라 이 조합으로 잡히는 모델이 {CV('ALL',MAH,'ny_n')}개입니다.",
         ev=cc("ALL", MAH, "n", "st", "ny_n")),
    dict(tag="전체 낮음 · 두 해 확인 · RAW 해당 없음", text=f"{RHV} 조합 모델 {CV('ALL',RHV,'n')}개의 {S26} 판매율은 {f1(CV('ALL',RHV,'st'))}%로 두 해 모두 평균보다 낮았습니다. "
                                                     f"Heavy 니트라도 Round 넥 풀오버는 덜 팔렸다는 뜻입니다. {S27} RAW에는 이 조합 모델이 없습니다.",
         ev=cc("ALL", RHV, "n", "st")),
]
effects = [
    dict(tag="함께 쓰면 따로 볼 때보다 더 높음", text=f"{HWB} 모델 {CV('ALL',HWB,'n')}개의 {S26} 판매율 {f1(CV('ALL',HWB,'st'))}%는 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',HWB,'expect'))}%보다 {f1(CV('ALL',HWB,'effect'))}%p 높았습니다. "
                                               "무거운 울 혼방 니트는 두 라벨을 함께 쓸 때 더 잘 팔렸습니다.",
         ev=cc("ALL", HWB, "n", "st", "expect", "effect")),
    dict(tag="함께 쓰면 따로 볼 때보다 더 낮음", text=f"{RHV} 모델 {CV('ALL',RHV,'n')}개의 {S26} 판매율 {f1(CV('ALL',RHV,'st'))}%는 따로 본 차이로 예상한 {f1(CV('ALL',RHV,'expect'))}%보다 {f1(abs(CV('ALL',RHV,'effect')))}%p 낮았습니다. "
                                               "Round 넥은 Heavy와 함께 쓸 때 더 덜 팔렸습니다.",
         ev=cc("ALL", RHV, "n", "st", "expect") + [dict(CR("ALL", RHV, "effect", "조합 효과(%p)"), abs=True)]),
]
cells_note = dict(text=f"라이프스타일 × 핏 칸 중 모델 4개 이상인 칸은 {WS} 하나입니다. 이 칸 모델 {CELLS[WS]['n']}개의 {S26} 판매율은 전체 {f1(CELLS[WS]['st']['ALL'])}%, 한국 {f1(CELLS[WS]['st']['KOR'])}%, 중국 {f1(CELLS[WS]['st']['CHN'])}%였고, "
                       f"{S27} RAW에는 이 칸 모델이 {CELLS[WS]['ny_n']}개 있습니다. 칸 안에서는 Collar 넥 모델의 판매율이 칸 평균보다 낮았지만 모델이 2개라 신호로만 봅니다.",
                  ev=[CEL(WS, "n", f"{S26} 모델 수"), CEL(WS, "st", f"{S26} 판매율"), CEL(WS, "st", f"{S26} 판매율", "KOR"), CEL(WS, "st", f"{S26} 판매율", "CHN"), CEL(WS, "ny_n", f"{S27} RAW 모델 수"), E(2, "Collar 모델 수", "calc.own.cells.Wellness × Slim.spec")])

# ── PART 2 시장 ──────────────────────────────────────────────────
p2 = [
    dict(src="티몰", title="티몰 스웨터는 울·캐시미어 상품이 절반 가까이였고, 가디건 상품이 3분의 1이었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 스웨터 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품 수로는 울·캐시미어 상품이 {f1(tk('울')['n_pct'])}%, 가디건이 {f1(tk('가디건')['n_pct'])}%, Round 넥이 {f1(tk('Round')['n_pct'])}%, Collar·폴로가 {f1(tk('Collar')['n_pct'])}%였습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 울·캐시미어 {tk('울')['per_vs_all']}, 가디건 {tk('가디건')['per_vs_all']}, Round {tk('Round')['per_vs_all']}, Cable {tk('Cable')['per_vs_all']}, Collar·폴로 {tk('Collar')['per_vs_all']}, Rib {tk('Rib')['per_vs_all']}이었습니다.",
         compare=f"울·캐시미어 상품의 상품당 판매량이 평균보다 많은 결과는 MLB {S26} {HWB} 조합의 판매율이 높은 결과와 같습니다. Collar·폴로 상품의 상품당 판매량이 평균보다 적은 결과도 MLB Collar 모델의 판매율이 낮은 결과와 같습니다. "
                 f"Round 넥 상품의 상품당 판매량은 평균보다 많아, MLB Round 넥 모델의 판매율이 두 해 모두 낮은 결과와 다릅니다.",
         use=f"{PLAN} 중국 본발주는 {HWB} 모델부터 보고, Round 넥 풀오버는 MLB 판매 결과를 따릅니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "n_pct", "상품 수 비중(%)") for k in ("울", "가디건", "Round", "Collar")] + [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("울", "가디건", "Round", "Cable", "Collar", "Rib")],
         verdict={"울": "같음", "가디건": "같음", "Round": "다름"}),
    dict(src="무신사", title="무신사 스웨터 랭킹은 가디건 상품명이 가장 많았고, 가격 가운데값은 6만 원 아래였습니다",
         saw=f"무신사 스웨터 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])})에서 디자인 라벨은 Button-front Cardigan이 {f1(D_['Button-front Cardigan']['pct'])}%로 가장 많았고, "
             f"Crewneck Sweater {f1(D_['Crewneck Sweater']['pct'])}%, V-neck Sweater {f1(D_['V-neck Sweater']['pct'])}%, Zip Cardigan {f1(D_['Zip Cardigan']['pct'])}%였습니다. Button-front Cardigan의 가격 가운데값은 {n0(D_['Button-front Cardigan']['price_med'])}원입니다. "
             f"상품명 키워드로는 가디건이 {mk_('가디건')}개, 울·캐시미어가 {mk_('울')}개, 크롭이 {mk_('크롭')}개, 풀오버가 {mk_('풀오버')}개, Cable이 {mk_('Cable')}개였습니다.",
         compare=f"가디건 상품이 가장 많은 결과는 MLB {S26} 가디건 판매율이 풀오버보다 높은 결과와 같습니다. 울·캐시미어 상품명이 두 번째로 많은 결과도 MLB {HWB} 결과와 같습니다. "
                 f"무신사 가격 가운데값은 MLB {S26} 모델 대부분이 있는 15만 원 이상 가격대보다 훨씬 낮습니다.",
         use=f"{PLAN} 한국 본발주는 가디건·울 혼방 모델부터 보고, 정가는 바꾸지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in ("Button-front Cardigan", "Crewneck Sweater", "V-neck Sweater", "Zip Cardigan")] +
            [R("market.musinsa.design.Button-front Cardigan.price_med", "Button-front Cardigan 가격 가운데값(원)")] + [MKE(k, f"{k} 상품 수") for k in ("가디건", "울", "크롭", "풀오버", "Cable")] + [E(15, "가격대 기준(만 원)", "pack.axes PRICE_BAND")],
         verdict={"가디건": "같음", "울": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 절반을 넘었고, 평점은 세탁·변형(보풀)이 가장 낮았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%, "
             f"두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%, 기장이 {f1(rv['기장']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 낮은 평점 후기에는 두세 번 입고 보풀이 났다는 내용이 많았습니다.",
         compare="보풀 불만은 중국 매장 조사의 '보풀·변형' 불만과 같은 내용입니다. 촉감·소재 언급이 많은 결과는 울 혼방 모델을 따로 보는 근거입니다.",
         use=f"{PLAN} 품평에서 울 혼방·가디건 모델의 보풀(필링) 등급과 세탁 뒤 변형을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "촉감·소재", "색상", "두께·계절감", "기장")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"보풀": "같음", "울": "같음"}),
    dict(src="경쟁사", title="경쟁사 스웨터는 엉덩이 기장이 절반을 넘었고, MLB 27FW 기본 구성은 크롭 비중이 더 큽니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 스웨터 상품 {n0(br['n'])}개에서 상품명 기준 풀오버가 {f1(bk('풀오버')['pct'])}%, 울·캐시미어가 {f1(bk('울')['pct'])}%, 가디건이 {f1(bk('가디건')['pct'])}%, Collar·폴로가 {f1(bk('Collar')['pct'])}%였습니다. "
             f"기장은 숏(엉덩이) {f1(GM('len','숏(엉덩이)','경쟁사'))}%, 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%였고, 핏은 여유 {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%, 슬림 {f1(GM('fit','슬림','경쟁사'))}%였습니다. "
             f"소재는 Ribbed Knit가 {f1(GM('mat','ribbed_knit','경쟁사'))}%, Chunky Knit가 {f1(GM('mat','chunky_knit','경쟁사'))}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 숏 기장이 {f1(GA['len']['숏(엉덩이)']['mlb28'])}%, 크롭이 {f1(GA['len']['크롭(허리선)']['mlb28'])}%로 경쟁사보다 크롭이 많고, Ribbed Knit 모델은 {f1(GA['mat']['ribbed_knit']['mlb28'])}%입니다. "
                 f"핏 비중은 MLB가 여유 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%로 경쟁사와 비슷합니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"시장 추가 모델은 숏 기장과 Ribbed Knit 조직으로 시험하고, {S27} RAW의 크롭 모델은 그대로 둡니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), BKE("풀오버", "풀오버 상품명"), BKE("울", "울·캐시미어 상품명"), BKE("가디건", "가디건 상품명"), BKE("Collar", "Collar·폴로 상품명"),
             GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"),
             GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("mat", "ribbed_knit", "경쟁사", "경쟁사 Ribbed Knit 비중(%)"), GE("mat", "chunky_knit", "경쟁사", "경쟁사 Chunky Knit 비중(%)"),
             G28("len", "숏(엉덩이)", f"MLB {PLAN} 숏 기장 비중(%)"), G28("len", "크롭(허리선)", f"MLB {PLAN} 크롭 비중(%)"), G28("mat", "ribbed_knit", f"MLB {PLAN} Ribbed Knit 비중(%)"), G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)")],
         verdict={"울": "같음", "가디건": "같음"}),
    dict(src="인스타", title="인스타 스웨터 착장은 여유 핏이 7할이었고, Button-front Cardigan이 가장 많았습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 스웨터 게시물 {n0(ig['season_posts'])}건(계정 {ig['accounts']}개) 중 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, "
             f"슬림은 {f1(ig['fit']['dist']['슬림'])}%였습니다. 디자인은 Button-front Cardigan {f1(ig['design']['dist']['Button-front Cardigan'])}%, Crewneck Sweater {f1(ig['design']['dist']['Crewneck Sweater'])}%, V-neck Sweater {f1(ig['design']['dist']['V-neck Sweater'])}% 순이었습니다. "
             f"게시물 하나에 라벨이 여러 개 붙어 비중 합은 100을 넘습니다. 컬러는 grey {f1(MKC['insta']['season']['dist']['grey'])}%, white {f1(MKC['insta']['season']['dist']['white'])}%가 많았습니다.",
         compare=f"가디건 착장이 가장 많은 결과는 MLB {S26} 가디건 판매율이 높은 결과와 같습니다. Crewneck Sweater 착장이 두 번째로 많은 결과는 MLB Round 넥 판매율이 두 해 모두 낮은 결과와 다릅니다.",
         use=f"{PLAN} 가디건 모델은 {S27} RAW를 유지하고, Crewneck 시장 추가 모델은 PART 5에서 정합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("Button-front Cardigan", "Crewneck Sweater", "V-neck Sweater")] +
            [E(100, "비중 합 기준", "정의"), R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)"), R("color.market.insta.season.dist.white", "인스타 white 비중(%)")],
         verdict={"가디건": "같음", "Round": "다름", "white": "같음"}),
    dict(src="RED", title="RED 스웨터 착장은 풀오버와 가디건이 같은 비중이었고, white와 grey가 많았습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 스웨터 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 디자인은 Knit Pullover {f1(rd['design']['dist']['Knit Pullover'])}%, Button-front Cardigan {f1(rd['design']['dist']['Button-front Cardigan'])}%, "
             f"Crewneck Sweater {f1(rd['design']['dist']['Crewneck Sweater'])}%였습니다. 소재는 Fine Knit {f1(rd['mat']['dist']['fine_knit'])}%, Chunky Knit {f1(rd['mat']['dist']['chunky_knit'])}%, Ribbed Knit {f1(rd['mat']['dist']['ribbed_knit'])}%였고, "
             f"컬러는 white {f1(rd['color']['dist']['white'])}%, grey {f1(rd['color']['dist']['grey'])}%, black {f1(rd['color']['dist']['black'])}% 순이었습니다.",
         compare=f"white 비중이 가장 큰 결과는 MLB {S26} 중국 white 컬러의 판매율이 두 해 모두 중국 평균보다 높은 결과와 같습니다. Chunky Knit 비중은 MLB {PLAN} 기본 구성의 {f1(GA['mat']['chunky_knit']['mlb28'])}%보다 큽니다.",
         use=f"{PLAN} 중국 본발주에서 white 컬러 비중을 {S26} 중국 입고 비중보다 높일지 {CHK} 판매율로 정합니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {k} 비중(%)") for k in ("Knit Pullover", "Button-front Cardigan", "Crewneck Sweater")] +
            [R(f"market.red.season.mat.dist.{k}", f"RED {k} 비중(%)") for k in ("fine_knit", "chunky_knit", "ribbed_knit")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("white", "grey", "black")] + [G28("mat", "chunky_knit", f"MLB {PLAN} Chunky Knit 비중(%)")],
         verdict={"white": "같음", "가디건": "같음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 '입으면 부해 보인다'와 '보풀·변형'이 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(스웨터 {vc['n_styles']}개 스타일, 매장 {vc['n_shops']}곳)에서 불만은 '보풀·올 뜯김·변형(耐用性差)'이 {negev('面料与做工', 0)}건, '촉감이 거칠다(手感欠佳)'가 {negev('面料与做工', 1)}건, "
             f"'입으면 부해 보인다(上身显胖)'가 {negev('版型', 0)}건, '체형을 탄다(挑身材)'가 {negev('版型', 1)}건, '기장이 맞지 않는다(长度不合适)'가 {negev('衣长', 0)}건이었습니다. "
             f"칭찬은 '색이 무난하고 오래 봐도 좋다(颜色百搭耐看)'가 {posev('配色', 0)}건, '따뜻하다(保暖性好)'가 {posev('保暖', 0)}건, '무늬·로고가 눈에 띈다(图案/LOGO 有辨识度)'가 {posev('设计辨识度', 0)}건이었습니다.",
         compare="보풀·변형 불만이 가장 많은 결과는 무신사 후기의 낮은 평점 주제와 같습니다. 무늬·로고 칭찬은 MLB Monogram Aop 모델의 판매율이 높은 결과와 같은 쪽입니다.",
         use=f"{PLAN} 중국 모델은 보풀이 적은 원사를 품평에서 확인하고, Monogram 무늬 가디건을 중국 본발주에서 먼저 봅니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), R("market.voc_cn.n_shops", "조사 매장 수"), NE("面料与做工", 0, "보풀·변형 불만 수"), NE("面料与做工", 1, "촉감 불만 수"),
             NE("版型", 0, "부해 보임 불만 수"), NE("版型", 1, "체형을 탄다 불만 수"), NE("衣长", 0, "기장 불만 수"), PE("配色", 0, "색 무난 칭찬 수"), PE("保暖", 0, "보온 칭찬 수"), PE("设计辨识度", 0, "무늬·로고 칭찬 수")],
         verdict={"보풀": "같음", "울": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="가디건", claim="가디건이 풀오버보다 잘 팔린다", own=f"{S26} 가디건 {f1(kc['cy_st'])}%, 풀오버 {f1(kp['cy_st'])}%", action=f"{S27} RAW 가디건 모델 {kc['ny_n']}개 유지, 풀오버 물량은 본발주 때 정함"),
    dict(key="울", claim="무거운 울 혼방 니트(Heavy × Wool Blend)가 잘 팔린다", own=f"{S26} {f1(CV('ALL',HWB,'st'))}%, {S25} 마감 {f1(CV('ALL',HWB,'ly_st'))}%로 두 해 높음", action=f"{S27} RAW 해당 모델 {CV('ALL',HWB,'ny_n')}개를 본발주 우선 후보로 둠"),
    dict(key="Round", claim="Round 넥 풀오버는 판매율이 낮다", own=f"{S26} Round {f1(SV('NECK_TYPE','Round','ALL','st'))}%로 두 해 낮음", action=f"{RWB} 모델 {CV('ALL',RWB,'ny_n')}개를 제외 후보로 둠"),
    dict(key="보풀", claim="보풀·변형이 가장 큰 불만이다", own="자사 판매 자료로는 확인하지 않음", action="품평에서 보풀 등급 확인"),
    dict(key="white", claim="중국 white 컬러가 잘 팔린다", own=f"중국 white {f1(FV('CHN','white','st'))}%로 두 해 모두 중국 평균보다 높음", action="중국 본발주 white 비중 확인"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {BORD}가 있는 모델이 없어 모든 모델을 한국·중국 두 지역 판정으로 봤습니다. "
                     f"확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 사양 변경은 {CNT['chg']}개, 제외 후보는 {CNT['cut']}개입니다. "
                     f"근거 없음이 많은 것은 {S27} RAW의 그래픽 칸이 대부분 TBA이고 원사·조직 값이 {S26}와 다르게 적혀, 판정에 걸리는 라벨값이 적기 때문입니다.",
                ev=CE("n27", "up", "hold", "nob", "chg", "cut"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(mv['KOR']['total27'])}pcs, 중국 {n0(mv['CHN']['total27'])}pcs로 아직 없습니다. {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. "
                   f"제외 후보에도 {BORD}가 없어 옮길 물량이 없으므로 {PLAN} 물량은 이 페이지에서 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)
reason = lambda m: sorted({x.replace(" · ", " ") for r in ("KOR", "CHN") for k in ("high", "s_high") for x in (m[r].get(k) or [])})
GDEF = [
    (f"{HWB} 니트", [m for m in up_m if m["code"] in hwb], ("Oldmoney", "Street")),
    ("Zip Up 가디건", [m for m in up_m if m["code"] not in hwb], ("Oldmoney",)),
]
rec_groups = []
for title, mm, lsv in GDEF:
    if not mm:
        continue
    rs = sorted({x for m in mm for x in reason(m)})
    if title.startswith(HWB):
        why = (f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. {HWB} 조합의 판매율은 {S26} {f1(CV('ALL',HWB,'st'))}%, {S25} 마감 {f1(CV('ALL',HWB,'ly_st'))}%로 두 해 모두 전체 평균보다 높았습니다.")
        wev = cc("ALL", HWB, "st", "ly_st")
    else:
        why = (f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. Zip Up 넥 판매율은 {S26} {f1(SV('NECK_TYPE','Zip Up','ALL','st'))}%, {S25} 마감 {f1(SV('NECK_TYPE','Zip Up','ALL','ly_st'))}%로 두 해 모두 전체 평균보다 높았습니다.")
        wev = [SR("NECK_TYPE", "Zip Up", "ALL", "st", f"{S26} 판매율"), SR("NECK_TYPE", "Zip Up", "ALL", "ly_st", f"{S25} 마감 판매율")]
    qty_txt = f"RAW 모델 {len(mm)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 우선 후보이고, {CHK} 판매율이 지역 평균보다 높으면 이 묶음부터 본발주에 넣습니다."
    qev = [E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)")]
    ev26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("lifestyle") in lsv][:6]
    rec_groups.append(dict(title=title, region="한국 · 중국", why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 {HWB} 니트와 Zip Up 가디건 두 묶음으로 나눴습니다. "
                      f"{BORD}가 없어 확대 후보도 물량은 정하지 않았고, {PLAN} 본발주 때 이 묶음부터 넣을지 정합니다.",
                 ev=CE("judged", "cut", "rec", "up"))
cut_note = dict(text=f"제외 후보는 {RWB} 조합의 {S27} RAW 모델 {CNT['cut']}개입니다. 이 조합은 {S26}·{S25} 두 해 모두 판매율이 전체 평균보다 낮았습니다. "
                     f"{BORD}가 없어 옮길 물량은 없고, 이 모델들은 {PLAN} 본발주에 넣지 않는 쪽으로 봅니다.",
                ev=CE("cut"))

# ── 컬러 ────────────────────────────────────────────────────────
cw_ = CO["region"]["CHN"]["fam"]["white"]
color_blocks = [
    dict(tag="white · 중국 두 해 높음", text=f"중국 white 컬러 단위(스타일 × 컬러) {cw_['n']}개의 {S26} 판매율은 {f1(cw_['st'])}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았고, {S25} 상품 누적 판매율도 {f1(cw_['ly_st'])}%로 {S25} 평균 {f1(CO['region']['CHN']['ly_avg'])}%보다 높았습니다. "
                                         f"{S26} 중국 입고의 {f1(cw_['stor_pct'])}%가 white였는데 중국 판매 비중은 {f1(cw_['sale_pct'])}%로 더 컸습니다.",
         ev=[FR("CHN", "white", "n", f"{S26} 컬러 단위 수"), FR("CHN", "white", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "white", "ly_st", f"{S25} 상품 누적 판매율"),
             R("color.region.CHN.ly_avg", f"중국 {S25} 상품 누적 평균 판매율"), FR("CHN", "white", "stor_pct", f"{S26} 입고 비중(%)"), FR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="brown · pink · 중국 두 해 낮음", text=f"중국 brown 컬러 단위 {FV('CHN','brown','n')}개의 판매율은 {f1(FV('CHN','brown','st'))}%, pink {FV('CHN','pink','n')}개는 {f1(FV('CHN','pink','st'))}%로 두 해 모두 중국 평균보다 낮았습니다. "
                                                f"{S26} 중국 입고 비중은 brown {f1(FV('CHN','brown','stor_pct'))}%, pink {f1(FV('CHN','pink','stor_pct'))}%였습니다.",
         ev=[FR("CHN", "brown", "n", f"{S26} 컬러 단위 수"), FR("CHN", "brown", "st", f"{S26} 판매율"), FR("CHN", "pink", "n", f"{S26} 컬러 단위 수"), FR("CHN", "pink", "st", f"{S26} 판매율"),
             FR("CHN", "brown", "stor_pct", f"{S26} 입고 비중(%)"), FR("CHN", "pink", "stor_pct", f"{S26} 입고 비중(%)")]),
    dict(tag="한국 · 차이 없음", text=f"한국은 white 컬러 단위 {FV('KOR','white','n')}개가 {f1(FV('KOR','white','st'))}%, grey {FV('KOR','grey','n')}개가 {f1(FV('KOR','grey','st'))}%, black {FV('KOR','black','n')}개가 {f1(FV('KOR','black','st'))}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%와 차이가 작았습니다. "
                                    f"한국 판매 비중은 white {f1(FV('KOR','white','sale_pct'))}%, grey {f1(FV('KOR','grey','sale_pct'))}%, black {f1(FV('KOR','black','sale_pct'))}%였습니다.",
         ev=[FR("KOR", f, k, f"{S26} {lb}") for f in ("white", "grey", "black") for k, lb in (("n", "컬러 단위 수"), ("st", "판매율"), ("sale_pct", "판매 비중(%)"))] + [R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율")]),
    dict(tag="시장 컬러", text=f"무신사 스웨터 랭킹 상품은 grey {MKC['musinsa']['dist']['grey']}%, black {MKC['musinsa']['dist']['black']}%, navy {MKC['musinsa']['dist']['navy']}%였고, 경쟁사 상품은 grey {MKC['competitors']['all']['dist']['grey']}%, white {MKC['competitors']['all']['dist']['white']}%였습니다. "
                               f"인스타 게시물은 grey {f1(MKC['insta']['season']['dist']['grey'])}%, white {f1(MKC['insta']['season']['dist']['white'])}%, RED 게시물은 white {f1(rd['color']['dist']['white'])}%, grey {f1(rd['color']['dist']['grey'])}%였습니다. "
                               f"중국 매장에서는 '색이 무난하다'는 칭찬이 {posev('配色', 0)}건이었습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("grey", "black", "navy")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("grey", "white")] +
            [R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)"), R("color.market.insta.season.dist.white", "인스타 white 비중(%)"), R("market.red.season.color.dist.white", "RED white 비중(%)"), R("market.red.season.color.dist.grey", "RED grey 비중(%)"), PE("配色", 0, "색 무난 칭찬 수")]),
]
top_color = dict(text=f"중국 white 컬러 단위의 {S26} 판매율이 {f1(cw_['st'])}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높고 {S25}에도 높았기 때문에, "
                      f"{PLAN} 중국 본발주에서는 white 비중을 {S26} 중국 입고 비중 {f1(cw_['stor_pct'])}%보다 높일지 {CHK} 판매율로 정합니다. 두 해 모두 낮았던 brown·pink는 비중을 늘리지 않습니다.",
                 ev=[FR("CHN", "white", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "white", "stor_pct", f"{S26} 입고 비중(%)")])

# ── 컬럼별 순위 ─────────────────────────────────────────────────
COLK = {"NECK_TYPE": "넥 타입", "DENIER_YARN": "원사 번수", "SLOT1_NM": "원사 굵기", "WEAVE": "조직", "GRAPHIC": "그래픽 종류", "PRDT_WEIGHT": "제품 무게감", "RA": "텍스처(Ra)", "SLOT2_NM": "소재"}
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
AI_ = {a["lifestyle"]: i for i, a in enumerate(ADDS)}
crew = [a for a in ADDS if (a.get("spec") or {}).get("design") == "Crewneck Sweater"]
crew_n = sum(a["n"] for a in crew)

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{HWB} 조합은 {S26}·{S25} 두 해 모두 판매율이 높고 {RWB} 조합은 두 해 모두 낮았기 때문에, {PLAN}는 {S27} RAW 모델 {CNT['n27']}개에서 {RWB} 모델 {CNT['cut']}개를 뺀 {CNT['rec']}개를 추천하고 "
              f"{HWB} 모델 {CV('ALL',HWB,'ny_n')}개를 본발주 우선 후보로 둡니다. {BORD}는 한국·중국 모두 없어 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=CE("n27", "cut", "rec") + cc("ALL", HWB, "ny_n") + qty_ev),
    dict(text=f"{S26} 가디건 판매율이 {f1(kc['cy_st'])}%로 풀오버 {f1(kp['cy_st'])}%보다 높았는데 {S27} RAW는 풀오버 모델이 {kp['ny_n']}개로 가디건 {kc['ny_n']}개보다 많기 때문에, "
              f"가디건 모델은 모두 유지하고 풀오버 모델 수는 {CHK} 판매율을 보고 본발주 전에 정합니다.",
         ev=AXE("ITEM_KIND", "가디건", "cy_st", "ny_n") + AXE("ITEM_KIND", "풀오버", "cy_st", "ny_n")),
    top_color,
    dict(text=f"한국 {S26} 판매율이 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮고 중국도 {f1(st_now['CHN'])}%로 {SW} {f1(st_sw['CHN'])}%보다 낮기 때문에, "
              f"{PLAN} 본발주는 두 지역 모두 {S26} 발주(한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs)보다 늘리지 않고 {CHK} 판매율로 정합니다.",
         ev=[now_ev[1], sw_ev[1], now_ev[2], sw_ev[2]] + ord_ev),
]

p5 = [
    dict(text=f"{S27} RAW의 풀오버 모델은 {kp['ny_n']}개, 가디건 모델은 {kc['ny_n']}개입니다. {S26} 풀오버 모델 {kp['cy_n']}개의 판매율은 {f1(kp['cy_st'])}%로 가디건 {f1(kc['cy_st'])}%보다 낮았고, {S25} 마감도 풀오버가 낮았습니다. "
              f"{CHK} 판매율에서도 풀오버 판매율이 스웨터 평균보다 낮게 끝나면, 풀오버 모델 수를 줄일지 본발주 전에 정합니다.",
         ev=AXE("ITEM_KIND", "풀오버", "ny_n", "cy_n", "cy_st") + AXE("ITEM_KIND", "가디건", "ny_n", "cy_st")),
    dict(text=f"시장 추가 계산은 {len(ADDS)}묶음, 모델 {add_n}개를 냈습니다. 그중 Crewneck Sweater 묶음 모델 {crew_n}개는 라운드 넥 니트인데, MLB {RWB} 조합은 {S26}·{S25} 두 해 모두 판매율이 낮았습니다. "
              f"시험 물량 상한은 한국 {n0(trial_k_all)}pcs, 중국 {n0(trial_c_all)}pcs입니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 Wool Blend가 아닌 Ribbed Knit 조직으로 시험할지 정합니다.",
         ev=trial_ev + [E(len(ADDS), "시장 추가 묶음 수", "gap.adds"), E(crew_n, "Crewneck Sweater 묶음 모델 수", "gap.adds spec.design"), E(1, "줄일 때 모델 수", "결정 대안")]),
    dict(text=f"그래픽 종류 Monogram Aop 모델 {SV('GRAPHIC','Monogram Aop','ALL','n')}개의 {S26} 판매율은 {f1(SV('GRAPHIC','Monogram Aop','ALL','st'))}%로 두 해 모두 높았지만, {S27} RAW는 그래픽 칸이 {gr_tba}개 모델에서 TBA입니다. "
              f"상품명에 '모노그램'이 들어간 RAW 모델의 그래픽 라벨을 채우면, Monogram Aop 판정이 들어가 확대 후보가 늘 수 있습니다.",
         ev=[SR("GRAPHIC", "Monogram Aop", "ALL", "n", f"{S26} 모델 수"), SR("GRAPHIC", "Monogram Aop", "ALL", "st", f"{S26} 판매율"), AX("GRAPHIC", "TBA", "ny_n")]),
    dict(text=f"Oldmoney 모델은 {S26} {ls['Oldmoney']['cy_n']}개에서 {S27} RAW {ls['Oldmoney']['ny_n']}개로 늘었습니다. {S26} Oldmoney 판매율은 한국 {f1(ls['Oldmoney']['kor_st'])}%(모델 {ls['Oldmoney']['kor_n']}개), 중국 {f1(ls['Oldmoney']['chn_st'])}%였습니다. "
              f"본발주 때 Oldmoney 모델을 중국 위주로 낼지 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "cy_n", "ny_n", "kor_st", "kor_n", "chn_st")),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 가격대가 {pb_tba}개 모델에서 TBA이고, 그래픽 칸은 {gr_tba}개 모델에서 TBA입니다. 주간 갱신에서 RAW 모델이 늘거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + [AX("PRICE_BAND", "TBA", "ny_n"), AX("GRAPHIC", "TBA", "ny_n")]),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 니트 종류·라이프스타일·핏·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} 모델은 RAW 입력 단계이고, {BORD}가 있는 모델이 없습니다. 본발주 물량도 아직 없습니다.",
        f"{S27} RAW의 그래픽·가격대 라벨은 대부분 TBA이고, 원사·조직 값은 {S26}와 다른 이름으로 적힌 것이 많습니다.",
        "티몰 상위 상품에는 라이브 방송 할인 상품이 많고, 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(iwin[0])}부터) 안의 게시물입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{HWB} 조합은 두 해 모두 판매율이 높고 {RWB} 조합은 두 해 모두 낮았기 때문에, {PLAN}는 {S27} RAW {CNT['n27']}개에서 {RWB} 모델 {CNT['cut']}개를 뺀 {CNT['rec']}개를 추천합니다.",
    f"· 물량 — {BORD}는 한국·중국 모두 없고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 한국 판매율은 {SW}보다 {gap_pp(st_now['KOR'], st_sw['KOR'])}%p {hl_(st_now['KOR'], st_sw['KOR'])}고, 중국 판매율은 {gap_pp(st_now['CHN'], st_sw['CHN'])}%p {hl_(st_now['CHN'], st_sw['CHN'])}습니다.",
    f"· 구성 — {S26} 가디건 판매율이 풀오버보다 높은데 {S27} RAW는 풀오버 모델이 {kp['ny_n']}개로 가디건 {kc['ny_n']}개보다 많습니다.",
    f"· 컬러 — 중국 white는 두 해 모두 중국 평균보다 많이 팔렸고, brown·pink는 덜 팔렸습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[PP("KOR"), PP("CHN")] + CE("n27", "cut", "rec") + AXE("ITEM_KIND", "풀오버", "ny_n") + AXE("ITEM_KIND", "가디건", "ny_n"))

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄 ──
insight_so = {
    "I1": dict(text=f"{S27} RAW의 가디건 모델 {kc['ny_n']}개는 모두 유지합니다. 풀오버 모델 {kp['ny_n']}개 가운데 {RWB} 모델은 본발주에 넣지 않고, 나머지 풀오버 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=AXE("ITEM_KIND", "가디건", "ny_n") + AXE("ITEM_KIND", "풀오버", "ny_n")),
    "I2": dict(text=f"{S27} RAW의 Zip Up 모델 {nzu['ny_n']}개는 모두 유지하고 본발주 우선 후보로 둡니다. Sportive는 모델이 적어 라이프스타일 판매율을 주력 근거로 쓰지 않습니다.",
               ev=AXE("NECK_TYPE", "Zip Up", "ny_n")),
    "I3": dict(text=f"{S27} RAW의 Collar 모델 {ncl['ny_n']}개는 RAW에 남기고, 본발주 물량은 {CHK} 판매율을 보고 정합니다. {S26} Wellness × Slim 칸에서 Collar 모델 판매율이 칸 평균보다 낮았던 결과를 함께 봅니다.",
               ev=AXE("NECK_TYPE", "Collar", "ny_n")),
    "I4": dict(text=f"{S27} RAW의 기장 구성은 그대로 두고, 시장 추가 모델은 엉덩이를 덮는 숏 기장으로 시험합니다.", ev=[]),
    "I5": dict(text=f"가디건 모델은 {S27} RAW대로 유지하고, 늦게 팔리는 풀오버의 본발주 물량은 {CHK} 판매율을 보고 정합니다.", ev=[]),
    "I6": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. {S27} RAW 모델은 가격대가 아직 입력되지 않아, 정가를 정할 때 {S26} 고가 Monogram Aop 가디건의 판매율이 높았던 결과를 참고합니다.", ev=[]),
}
_CY = PK["internal"]["styles"]["cy_all"]
_cx = [x for x in _CY if x["part_cd"][3] == "C" and x["part_cd"] != "3AKCM0464"]
card_ex = round(sum(x["sale"] for x in _cx) / sum(x["stor"] for x in _cx) * 100, 1)   # 1위 테이프 집업 가디건을 뺀 가디건 판매율(팩 스타일에서 계산)
kor_sp = AXV("lifestyle", "Sportive", "kor_st")
fw_fix = [
    # 'N개 중 N개' 표기 → 'N개에서'
    [f"{S27} RAW 모델 {CNT['n27']}개 중 {CNT['rec']}개를", f"{S27} RAW 모델 {CNT['n27']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개를"],
    [f"{S27} RAW 모델 27개 중 25개를 유지하고 2개를 빼며", f"{S27} RAW 모델 27개에서 2개를 빼고 25개를 유지하며"],
    [f"{S27} RAW 모델 8개 중 5개를 유지하고 3개를 빼며", f"{S27} RAW 모델 8개에서 3개를 빼고 5개를 유지하며"],
    ["라벨 기준 6개 중 3개에서", "라벨 기준 6개를 보면 3개에서"],
    ["(30개 중 6개)", "(스타일 30개에서 6개)"],
    ["평균 이상 팔린 스타일이 30개 중 6개뿐이었기", "평균 이상 팔린 스타일이 30개에서 6개뿐이었기"],
    [f"{PLAN} 라이프스타일별 모델 수는 {S27} RAW 대비 Oldmoney 27개에서 28개로, Wellness 9개에서 12개로, Sportive 3개에서 4개로, Street 8개에서 6개로 바꿉니다.",
     f"{PLAN} 라이프스타일별 모델 수는 {S27} RAW 대비 Oldmoney 모델 27개에서 28개로, Wellness 모델 9개에서 12개로, Sportive 모델 3개에서 4개로, Street 모델 8개에서 6개로 바꿉니다."],
    # Street 줄임 이유 — 공통 문장은 시장 추가를 이유로 들지만 실제로 줄이는 이유는 Round × Wool Blend 제외 후보 3개
    [f"시장에 많은데 MLB Street에 없던 Comfortable Chunky Knit 스웨터 구성이 있기 때문에(26F Street 판매율 35.3%, 스웨터 전체 44.8%), Street 모델 수를 {S27} RAW 8개에서 6개로 줄입니다.",
     f"{RWB} 조합의 판매율이 {S26}·{S25} 두 해 모두 낮았기 때문에(26F Street 판매율 35.3%, 스웨터 전체 44.8%), Street 모델 수를 {S27} RAW 8개에서 Round 넥 Wool Blend 모델 3개를 빼고 시장 추가 모델 1개를 더한 6개로 줄입니다."],
    # 옛 FW 구성안의 지역 물량 문장(선발주가 없어 물량 없음)
    ["한국 Slim 7,163pcs → 3,277pcs(모델 절반), Comfortable 1,008pcs → 1,319pcs, Over 1,831pcs → 1,995pcs(둘 다 한국 평균 이상)", f"{BORD} 없음"],
    ["한국에는 내지 않습니다(모델 0개 · 26F 한국 판매 이력 없음)", f"{BORD} 없음(26F 한국 판매 이력 없음)"],
    ["27F 한국은 여성 Comfortable 집업 가디건을 주력으로 두고 넥 타입 Round 기본 풀오버는 내지 않으며, 중국 물량은 26F 중국 입고 115,042pcs에서 123,610pcs로 늘리고 늘어난 물량은 Oldmoney × Over·Comfortable·Slim과 Sportive × Over 라벨 조합에 둡니다.",
     f"{PLAN} 한국은 Zip Up 가디건을 본발주 우선 후보로 보고 {RWB} 풀오버는 넣지 않으며, 한국·중국 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    ["권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다.", f"{PLAN} 본발주 물량은 {CHK} 판매율을 보고 정합니다."],
    ["기본 니트와 가격이 비교되는 구간이라 27F에서 늘리지 않습니다", f"기본 니트와 가격이 비교되는 구간이라 {PLAN}에서 늘리지 않습니다"],
    ["Wellness × Rib × Zip Up 가디건(17.9만원 · 999위안)만 한국 주력으로 둡니다", "Wellness × Rib × Zip Up 가디건(17.9만원 · 999위안)이 이 가격대의 26F 모델입니다"],
    [" ④ 3AKPA0574 제거는 전략서의 스트라이프와 하프집 복구 의견과 다릅니다(결정 4).", ""],
    [" 이 라벨 조합 중국 13,080pcs는 26F 마감(3/7) 판매율로 다시 봅니다. 판매 이력 없는 Street × Semi Over, Street × Slim 라벨 조합은 1개씩만 시험으로 두고 26F 중국 Street 모델당 입고 × Street 배수로 잡아 중국 Street 물량은 17,407pcs → 17,323pcs입니다. Oldmoney × Semi Over 엠보 반집업 풀오버(3AKPA0874)는 한국·중국 모델 수에서 빼(중국 4개 · 한국 1개는 UNISEX 가디건) 동남아 등에만 둘지 MD가 확인합니다.",
     f" {PLAN} 물량은 {CHK} 판매율을 보고 본발주 때 정합니다."],
    # 옛 레이아웃(PART 01 ①·②·③)의 지난 숫자 → 지금 팩·시장 숫자
    ["49.1%", f"{card_ex}%"],
    ["무신사 후기의 51.8%가", f"무신사 후기의 {f1(rv['핏·사이즈']['mention_pct'])}%가"],
    ["한국 스웨터 평균 36.9%보다 높고", f"한국 스웨터 평균 {f1(st_now['KOR'])}%보다 높고"],
    ["28.1%(한국 평균 36.9%의 0.7배)", f"{f1(kor_sp)}%(한국 평균 {f1(st_now['KOR'])}%의 {kor_sp / st_now['KOR']:.2f}배)"],
    ["기본 라운드는 8위와 8위", "기본 라운드는 7위와 8위"],
    ["후기 중 세탁과 변형 평점이 4.40점으로", f"후기 중 세탁과 변형 평점이 {low_t['avg_grade']:.2f}점으로"],
] + nopre_fix(IKO_)

out = dict(stem=STEM, title=f"SWT {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="니트 종류·넥",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"{S27} RAW의 풀오버 모델 {kp['ny_n']}개를 그대로 둘까?", options=["그대로 둡니다", f"{CHK} 판매율을 보고 줄입니다"],
                    recommend=f"{CHK} 판매율을 보고 줄입니다", why=p5[0]["text"]),
               dict(question=f"시장 추가 모델 {add_n}개를 계산대로 넣을까?", options=["계산대로 넣습니다", "라이프스타일마다 1개로 줄여 시험합니다"],
                    recommend="라이프스타일마다 1개로 줄여 시험합니다", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finish(out, [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
             *[g[k] for g in rec_groups for k in ("why", "qty")]], p2)
print("groups", [(g["title"], len(g["codes"])) for g in rec_groups], "claims", [(c["key"], c["grade"]) for c in claims])
