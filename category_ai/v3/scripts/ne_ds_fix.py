"""12/21 DS(데님 스커트) 새 판 전용: 옛 원고(R78) 문장 중 새 판 계획과 어긋나는 것을 고친다.

ne_r79_override.py 가 ITEM == "DS" 일 때만 불러 쓴다(다른 품목은 영향 없음).
새 판 계획: 27S 발주 모델 6개를 27S 물량 그대로 28S에 추천(모두 '근거 없음'),
Street × A Line 데님 스커트 3개를 시장 추가 시험 물량으로 더함. 무릎 펜슬·연청 벨티드·
플리츠 워싱 변경·그래픽 모델 제외 같은 옛 계획은 없다.
숫자는 calc(27S 모델별 발주)·gap(시험 물량) 값만 쓴다.
"""
from __future__ import annotations

import re


def _walk_str(o, fn):
    if isinstance(o, dict):
        return {k: _walk_str(v, fn) for k, v in o.items()}
    if isinstance(o, list):
        return [_walk_str(v, fn) for v in o]
    return fn(o) if isinstance(o, str) else o


def fix(a: dict, C: dict, G: dict) -> dict:
    n0 = lambda v: f"{int(round(v)):,}"
    M = {m["code"]: m for m in C["models27"]}
    ok = lambda c: n0(M[c].get("ord_kor") or 0)
    oc = lambda c: n0(M[c].get("ord_chn") or 0)
    ad = G["adds"][0] if G.get("adds") else None
    tk = n0(ad["trial"]["KOR"]["total"]) if ad else "0"
    tc = n0(ad["trial"]["CHN"]["total"]) if ad else "0"
    nadd = ad["n"] if ad else 0
    lead = G.get("lead_weeks")
    hl = ["3FDSS5373", "3FDSS0273", "3FDSS0173", "3FDSM0173"]
    hl_c = sum(M[c].get("ord_chn") or 0 for c in hl)
    hl_k = sum(M[c].get("ord_kor") or 0 for c in hl)

    S = a["strategy"]
    for ln in S["lines"]:
        p = ln["plan"]
        if ln["line"] == "A Line":
            ln["verdict"] = "늘린다"
            ln["why"] = ("A Line 안에서도 Small & Medium Logo 카고 랩 미니가 전체 73.7%로 가장 높았고, 레터링·메가그램·컬러 모노그램 Jacquard 그래픽 3개는 34.4~44.5%였습니다. "
                         f"27S 발주에는 A Line 모델이 없어, 28S에는 경쟁사·RED에 많은 A Line 데님 스커트 {nadd}개를 시험 물량으로 추가합니다.")
            p.update(models_now=0, models_reco=nadd,
                     spec=f"A Line 모델을 27S 발주 0개에서 {nadd}개로 둡니다. {nadd}개 모두 시장 추가 시험 모델이고, 시험 물량의 참고 모델은 26S 카고 데님 랩스커트(3FDSB0263)입니다.",
                     region=f"A Line 시험 모델 {nadd}개는 한국과 중국에 모두 냅니다.",
                     volume=f"A Line 28S 물량은 시험 물량 한국 {tk}pcs, 중국 {tc}pcs입니다(27S 발주 0pcs, 리드타임 {lead}주 기준, 확인 필요).")
            for t in ln.get("trace") or []:
                if "되살" in t.get("note", ""):
                    t["note"] = "A Line 안에서 카고 랩 미니 73.7%, 그래픽 3개 34.4~44.5%라 그래픽을 앞세우지 않은 A Line 데님 스커트로 시험합니다."
        elif ln["line"] == "H Line":
            ln["verdict"] = "지킨다"
            ln["why"] = ("27S H Line 4개는 26S에 같은 핏의 판매 이력이 한국 롱 스커트 1개(한국 판매율 29.0%)뿐이라 늘리거나 뺄 근거가 없습니다. "
                         "그래서 28S에는 27S 발주 모델과 물량을 그대로 두고, 2027년 4월 27S 중국 판매율을 보고 다시 정합니다.")
            p.update(models_now=4, models_reco=4,
                     spec="H Line 모델을 27S 발주 4개에서 4개로 둡니다. 핫픽스 랩·카고 스트랩 미니·스팽글 모노그램 미니·트롱프뢰유 그래픽을 27S 발주대로 잇습니다.",
                     price="한국 TAG 159,000원 · 중국 TAG 899위안이고, 트롱프뢰유 그래픽(3FDSS5373)은 199,000원(중국 1,099위안)입니다.",
                     timing="27S와 같은 2/24~3/10에 입고합니다.",
                     region="한국 1개(핫픽스 랩) · 중국 4개로 27S 발주와 같습니다.",
                     volume=f"H Line 28S 물량은 한국 {n0(hl_k)}pcs, 중국 {n0(hl_c)}pcs로 27S 발주와 같습니다.")
            for t in ln.get("trace") or []:
                if "펜슬" in t.get("note", ""):
                    t["note"] = "무릎 길이 펜슬 기사(기사 [1][4][9])가 있지만 MLB Long 기장 판매율이 26S·25S 모두 낮아, 28S에 무릎 펜슬은 넣지 않습니다."
                if "그래픽 고가를 뺐습니다" in t.get("note", ""):
                    t["note"] = "26S H Line 1개 한국 29.0%, 그래픽 미니 34.4~36.5%였지만 27S H Line은 판매 이력이 없어 27S 발주대로 둡니다."
        elif ln["line"].startswith("Pleats"):
            ln["verdict"] = "지킨다"
            ln["why"] = ("Pleats 안에서는 LIGHT BLUE × Jacquard 모노그램 플리츠가 중국 59.1%로 높았습니다. 27S 플리츠(DARK CREAM)와 버블 플레어는 같은 사양의 26S 판매 이력이 없어 28S에는 27S 발주대로 두고, "
                         "플리츠 워싱을 LIGHT BLUE로 바꿀지는 2027년 4월 27S 중국 판매율을 보고 정합니다.")
            p.update(spec="Pleats·Flare 모델을 27S 발주 2개에서 2개로 둡니다. 베이직 스몰로고 데님 플리츠(3FDSS0373)와 샤인 데님 버블 플레어(3FDSS0673)를 27S 발주대로 잇습니다.",
                     volume=f"Pleats 28S 물량은 중국 {oc('3FDSS0373')}pcs, Flare는 중국 {oc('3FDSS0673')}pcs로 27S 발주와 같습니다.")
            for t in ln.get("trace") or []:
                if "LIGHT BLUE로 바꿨습니다" in t.get("note", ""):
                    t["note"] = "LIGHT BLUE × Jacquard 플리츠가 중국 59.1%여서, 27S 플리츠 워싱 변경은 27S 판매율을 보고 정합니다."

    S["portfolio"] = [x for x in S.get("portfolio") or [] if "펜슬" not in (x.get("name") or "")]
    for x in S["portfolio"]:
        if (x.get("name") or "").startswith("그래픽 고가"):
            x["why"] = "199,000원(1,099위안) 트롱프뢰유 그래픽. 26S 메가그램 중국 35.8%로 낮았지만, 27S 모델은 판매 이력이 없어 27S 발주대로 둡니다."
    S["scenarios"] = [x for x in S.get("scenarios") or [] if "연청 벨티드" not in (x.get("what") or "")]

    S["region"]["korea"]["text"] = ("한국은 26S 데님 스커트 판매율이 42.5%로 25S 마감 46.4%보다 낮았고 네이버 데님 스커트 검색 상위 8개 중 7개가 줄었지만, 카고 랩 미니는 한국 75.2%·black은 83.3%였습니다. "
                                    "28S 한국은 27S 핫픽스 랩 1개를 27S 발주대로 두고, A Line 시험 모델을 더합니다.")
    S["region"]["korea"]["do"] = [f"A Line 데님 스커트 시험 모델 {nadd}개를 한국에도 냅니다(시험 물량 한국 {tk}pcs)",
                                  f"27S 핫픽스 랩(3FDSS0273)은 27S 한국 발주 {ok('3FDSS0273')}pcs 그대로 둡니다"]
    S["region"]["china"]["do"] = [f"A Line 데님 스커트 시험 모델 {nadd}개를 중국에도 냅니다(시험 물량 중국 {tc}pcs)",
                                  f"H Line 4개는 27S 중국 발주 {n0(hl_c)}pcs 그대로 두고, 2027년 4월 27S 중국 판매율로 다시 정합니다",
                                  "Pleats 워싱 변경(DARK CREAM → LIGHT BLUE)은 27S 중국 판매율을 보고 정합니다"]
    S["price"]["text"] = ("26S 데님 스커트는 15~19만원 전체 판매율이 59.1%로 가격대 중 가장 높았습니다. 28S는 27S 발주 가격(한국 159,000원, 중국 839~999위안)을 그대로 둡니다. "
                          "한국 마뗑킴 168,000원과 같은 자리이고, 중국은 '천 위안대 여성복이 버텼다'(기사 [30]) 가격대 바로 아래입니다.")
    for b in S["price"].get("bands") or []:
        if b.get("note") == "28S에서 뺍니다":
            b["note"] = "27S 발주대로 둡니다(판매 이력 없음)"
        b["market"] = (b.get("market") or "")
    S["timing"]["text"] = "26S 데님 스커트는 한국·중국 모두 2~3월 입고로 8월 말까지 팔렸습니다. 27S 발주 모델의 출시일은 2/24~3/10이고, 28S도 같은 때 입고합니다."
    cm = S["color_material"]
    cm["text"] = ("26S 워싱 STANDARD BLUE는 전체 판매율 59.1%로 가장 높았고, MID INDIGO 1개는 34.4%였습니다. 한국 컬러는 black 83.3%·blue 38.3%입니다. "
                  "28S A Line 시험 모델은 STANDARD BLUE를 바탕으로 하고, black 추가는 PART 05 결정에서 정합니다. 27S 플리츠 DARK CREAM의 워싱 변경은 27S 판매율을 보고 정합니다.")
    cm["add"] = [x for x in cm.get("add") or [] if "펜슬" not in x]
    cm["drop"] = [x for x in cm.get("drop") or [] if "DARK CREAM" not in x]
    cm["images"] = [x for x in cm.get("images") or [] if "펜슬" not in (x.get("label") or "")]

    D = a["directions"]
    D["headline"] = "26S에 잘 팔린 A Line이 27S 발주에 없기 때문에, 28S 데님 스커트는 27S 발주 모델을 그대로 두고 A Line 데님 스커트를 시험 물량으로 추가합니다"
    D["region_split"] = {"한국": f"한국: 27S 1개 유지 + A Line 시험 {nadd}개", "중국": f"중국: 27S 6개 유지 + A Line 시험 {nadd}개"}
    D["items"] = [x for x in D.get("items") or [] if "펜슬" not in x.get("title", "")]
    for x in D["items"]:
        if x["title"].startswith("Pleats는"):
            x["title"] = "Pleats 중국 1개는 27S 발주대로 두고, 워싱 변경은 27S 판매율로 정합니다"
            x["text"] = re.sub(r"물량은 중국 [\d,]+pcs에서 [\d,]+pcs[^.]*\.", f"28S 물량은 27S 중국 발주와 같은 {oc('3FDSS0373')}pcs입니다.", x["text"])
    for x in D.get("logic") or []:
        if "펜슬" in (x.get("text") or ""):
            x["text"] = "한국 패션지는 2026 S/S Dior 데님 미니 6개 룩(기사 [3])과 Khaite 생지 펜슬(기사 [1])을 함께 다뤘습니다. MLB Long 기장 판매율은 두 해 모두 낮아 28S에 펜슬은 넣지 않습니다."

    g = a["gaps"]
    for x in g:
        if (x.get("title") or "").startswith("RAW 기장 라벨"):
            x["text"] = ("26S RAW 기장은 Mini 6개·Long 1개로 입력돼 있고 Mini가 전체 판매의 97.9%입니다. 기장 공통 기준 표에는 MLB 값이 들어가지 않아, "
                         "시장 비교에서는 경쟁사 기장 라벨만 MLB 28S 기본 구성과 맞댔습니다. 28S 기획 구성표의 기장은 미니·미디·롱으로 정확히 입력합니다.")
        if (x.get("title") or "").startswith("27S 플리츠 워싱"):
            x["text"] += " 워싱 변경은 2027년 4월 27S 중국 판매율을 보고 정합니다."
    news_fix = {
        "한국 무릎 펜슬 시험 근거": "한국 스커트 수요는 롱·미디 쪽이 더 컸지만, MLB Long 기장 판매율은 두 해 모두 낮아 28S에 롱 기장은 넣지 않습니다.",
        "연청 워싱은 맞는 방향": "중국 스커트 시장은 커지지 않았습니다. 그래서 28S 중국 물량은 27S 발주보다 늘리지 않고 A Line 시험 물량만 더합니다.",
        "플리츠는 연청으로 바꿉니다": "STANDARD·LIGHT BLUE 워싱이 26S에 잘 팔렸습니다. 27S 플리츠 워싱 변경은 27S 판매율을 보고 정합니다.",
        "한국 시험으로 반영합니다": "여성 데님 수요는 있지만 길이 신호는 미디 쪽입니다. MLB Long 판매율이 낮아 28S에는 반영하지 않고 28F 이후 다시 봅니다.",
    }
    for x in a.get("news") or []:
        for k, v in news_fix.items():
            if k in (x.get("meaning") or ""):
                x["meaning"] = v
    for x in a.get("market", {}).get("competitors") or []:
        if "무릎 펜슬 시험" in (x.get("so_what") or ""):
            x["so_what"] = "2027 데님 스커트는 무릎 길이·펜슬이 많지만(기사 [9]), MLB Long 판매율이 낮아 28S에는 넣지 않습니다."
    for x in (a.get("voc") or {}).get("korea") or []:
        if x.get("theme") == "기장":
            x["do"] = "28S 기획 구성표에 기장 라벨(Mini·Midi·Long)을 모두 입력하고, 롱 기장은 28F 이후 다시 봅니다."

    sit = a["situation"]["points"]
    for x in sit:
        if "A Line 미니를 되살립니다" in (x.get("text") or ""):
            x["text"] = re.sub(r"28S 한국은 27S RAW 랩 스커트에[^.]*\.\s*$",
                               f"28S는 27S 발주 모델 6개를 27S 물량 그대로 두고, A Line 데님 스커트 {nadd}개를 한국·중국에 시험 물량으로 더합니다.", x["text"])
        if x.get("source") == "중국 시장" or "丰潮" in (x.get("text") or ""):
            if (x.get("title") or "").startswith("티몰 26S 데님 스커트 상위"):
                x["title"] = x["title"].replace("티몰 26S 데님 스커트 상위", "티몰 수집 점포의 26S 데님 스커트 상위")
            x["why"] = ("UR 초미니 세 모델(합 553개)과 HOLLISTER 로우라이즈 A라인 미니(153개)가 상위에 있어, 중국 온라인에서도 미니·A라인 데님 스커트가 팔렸습니다. "
                        "UR 머메이드 데님 스커트(389개)와 금속 버클 셔링 데님 스커트(181개)는 사진에서 무릎 아래 기장이지만, MLB Long은 25S 마감 전체 판매율이 34.0%로 낮아 28S에 두지 않습니다. "
                        "丰潮 수집 점포 신상 수량이라 시장 비중·28S 물량에는 쓰지 않고 사진 참고로만 둡니다. 티몰 월간 순위·라벨 비중 자료에는 데님 스커트가 없습니다.")

    pc = a["plan_top"]["category"]
    pc["hits_why"] = (f"27S 발주보다 물량을 늘리는 모델은 없습니다. 27S에 없던 Street × A Line은 A Line 데님 스커트 {nadd}개를 시험 물량(한국 {tk}pcs, 중국 {tc}pcs)으로 추가합니다.")
    r2 = pc.get("reasons2") or {}
    if "sales" in r2: r2["sales"]["so"] = f"A Line 시험 물량을 한국 {tk}pcs, 중국 {tc}pcs로 둡니다"
    if "base" in r2: r2["base"]["so"] = f"A Line을 0개에서 {nadd}개로 추가해 테스트합니다"
    if "sns" in r2: r2["sns"]["so"] = "MLB Long 판매율이 낮아 롱 기장은 넣지 않습니다"
    if "comp" in r2: r2["comp"]["so"] = "27S 발주 가격(한국 159,000원)을 유지합니다"

    a["data_gaps"] = [("티몰 월간 순위·라벨 비중 자료(V_TMALL_LABEL_SHARE)와 중국 지사 주간 리포트에 데님 스커트의 티몰 시장 매출·브랜드 순위가 없습니다. "
                       "丰潮 API 수집 점포 신상 판매(스커트 중 상품명에 데님이 든 상품, 26S 판매 기간)는 사진 참고로만 썼습니다.") if "丰潮" in x else
                      ("기장 공통 기준 표에는 MLB 값이 들어가지 않는다(RAW 라벨로는 26S Mini 판매 비중 97.9%). 인스타·RED 기장 라벨은 상의 기준이라 쓰지 않았고, 시장 비교에는 경쟁사 기장 라벨만 썼습니다." if x.startswith("기장 공통") else x)
                      for x in a.get("data_gaps") or []]

    def _s(t):
        t = t.replace("A Line A Line Skirt 데님 스커트", "A Line 데님 스커트")
        t = t.replace("진스커트", "데님 스커트")
        t = t.replace("27S RAW", "27S 발주")
        return t
    return _walk_str(a, _s)
