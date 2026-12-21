"""12/21 DK(데님 재킷) 새 판 전용: 옛 원고(R78) 문장 중 새 판 계획과 어긋나는 것을 고친다.

ne_r79_override.py 가 ITEM == "DK" 일 때만 불러 쓴다(다른 품목은 영향 없음).
새 판 계획: 27S 발주 모델 1개(레터링 로고 데님 해링턴 자켓 3ADKS3171)를 27S 물량 그대로 두고,
trucker jacket 시험 모델 2개(Street(WOMEN'S) Over 크롭 1개, Street(UNISEX) Comfortable 1개)를 더한다.
옛 계획(Monogram JQD Trucker 중국 추가, Collar × LIGHT BLUE Trucker, 중국 Mega Over 워크자켓 787pcs,
권고안 4개·5,436pcs)은 없다. 숫자는 calc(27S 모델별 발주)·gap(시험 물량)·옛 원고에 이미 있던 pack 값만 쓴다.
"""
from __future__ import annotations

import re


def _walk_str(o, fn):
    if isinstance(o, dict):
        return {k: _walk_str(v, fn) for k, v in o.items()}
    if isinstance(o, list):
        return [_walk_str(v, fn) for v in o]
    return fn(o) if isinstance(o, str) else o


def _nums(C, G):
    n0 = lambda v: f"{int(round(v)):,}"
    M = {m["code"]: m for m in C["models27"]}
    h = M.get("3ADKS3171", {})
    A = G.get("adds") or []
    w = next((x for x in A if "WOMEN" in x["lifestyle"]), None)
    u = next((x for x in A if "UNISEX" in x["lifestyle"]), None)
    tv = lambda x, r: ((x or {}).get("trial", {}).get(r) or {}).get("total", 0) or 0
    return dict(n0=n0, hk=n0(h.get("ord_kor") or 0), hc=n0(h.get("ord_chn") or 0),
                wk=n0(tv(w, "KOR")), wc=n0(tv(w, "CHN")), uk=n0(tv(u, "KOR")), uc=n0(tv(u, "CHN")),
                tk=n0(sum(tv(x, "KOR") for x in A)), tc=n0(sum(tv(x, "CHN") for x in A)),
                totk=n0((h.get("ord_kor") or 0) + sum(tv(x, "KOR") for x in A)),
                totc=n0((h.get("ord_chn") or 0) + sum(tv(x, "CHN") for x in A)),
                nadd=sum(x["n"] for x in A), lead=G.get("lead_weeks"))


WNAME = "크롭 기장 Over trucker jacket"
UNAME = "Comfortable 핏 trucker jacket"


def fix(a: dict, C: dict, G: dict) -> dict:
    V = _nums(C, G)
    hk, hc, wk, wc, uk, uc, tk, tc, totk, totc = (V[k] for k in ("hk", "hc", "wk", "wc", "uk", "uc", "tk", "tc", "totk", "totc"))
    lead = V["lead"]

    # ── 결론 카드(verdict) · 상황 ─────────────────────────
    vd = a.get("verdict") or {}
    if vd.get("because"):
        vd["because"] = ("26S 전체 판매량 −64.3%는 입고를 61.7% 줄인 데서 나왔고, 전체 마감 판매율 45.8%는 25S 49.2%보다 조금 낮을 뿐입니다. "
                         "26S·25S 두 해 판매율 1위가 trucker jacket이었는데 27S 발주에는 Harrington 1개만 있습니다.")
    sit = a["situation"]
    sit["so_what"] = ("26S 데님 재킷은 수요가 꺼진 것이 아니라 덜 넣어서 덜 팔렸습니다. 28S에는 27S Harrington을 27S 발주대로 두고, "
                      f"두 해 판매율 1위였던 trucker jacket을 시험 모델 2개({WNAME} 1개, {UNAME} 1개)로 더해 반응을 봅니다.")
    for p in sit.get("points") or []:
        if p.get("why", "").startswith("이유는 한국 기본 Trucker 수요를 15만원대 셀비지가"):
            p["why"] = p["why"].replace("이유는 한국 기본 Trucker 수요를 15만원대 셀비지가 갖고 있기 때문으로 봅니다.",
                                        "무신사 기본 Trucker 상위가 15만원대 셀비지 상품이라, MLB 259,000원 Trucker는 같은 수요를 두고 겨루기 어렵다고 봅니다.")
        if p.get("source") == "중국 시장" and (p.get("title") or "").startswith("티몰 데님 재킷 상위"):
            p["title"] = "티몰 데님 재킷 상위는 인디고·에크루·카키·블랙 워싱이 많습니다"
            p["text"] = re.sub(r"28S 중국에는 Monogram Aop × LIGHT BLUE × Trucker를 중국 TAG 1,599위안에 넣습니다\.",
                               "28S 중국에는 27S Harrington을 27S 발주대로 두고 trucker jacket 시험 모델 2개를 더합니다.", p["text"])
            for k in p.get("keys") or []:
                if k.get("tag") == "핏·기장":
                    k["text"] = "상위 모델 사진은 숏 기장이 많지만, 상품명에 '짧은'이 든 상품의 상품당 판매는 티몰 데님 재킷 평균 아래입니다(PART 02 티몰 키워드)"
            p["why"] = ("JNBY 카키 지퍼 Harrington형이 143개 팔려 27S Harrington을 28S에 유지하는 판단과 같은 방향이고, JNBY Corduroy 칼라 Trucker도 123개 팔려 trucker jacket 시험 모델의 근거가 됩니다. "
                        "다만 사진으로 보면 블루 워싱은 드물어, 시험 모델 컬러는 확인 사항으로 둡니다. JNBY가 1,595~1,795위안에 팔려 MLB 중국 TAG 1,599위안은 같은 가격대에 판매 사례가 있지만, "
                        "상위 상품 이름이 대부분 '초가을·가을' 신상이라 봄 판매 근거로는 약합니다.")
        if p.get("source") == "경쟁사" and "점퍼형은 늘리지 않습니다" in (p.get("why") or ""):
            p["why"] = p["why"].replace("이유는 경쟁사도 Loose 핏 Trucker를 기본으로 두기 때문으로 봅니다.", "경쟁사도 Loose 핏 Trucker를 기본으로 둡니다.")
            p["why"] = p["why"].replace("점퍼형은 늘리지 않습니다.", "점퍼형은 27S Harrington 1개만 유지합니다.")
        for k in ("text", "why"):
            if "28S Collar × Trucker" in (p.get(k) or ""):
                p[k] = p[k].replace("28S Collar × Trucker는", "28S trucker jacket 시험 모델은")

    # ── 라인별 구성(strategy) ──────────────────────────────
    S = a["strategy"]
    for ln in S["lines"]:
        p = ln["plan"]
        if ln["line"].startswith("Street × Over"):
            ln["line"] = "Street × Over(27S Harrington 유지 + 여성 크롭 trucker jacket 시험)"
            ln["verdict"] = "늘린다"
            ln["why"] = ("26S Over 4개 중 Monogram JQD Trucker가 전체 52.0%로 가장 높았고 후드 Trucker는 35.9%였습니다. "
                         f"27S Harrington은 판매 이력이 없어 27S 발주대로 두고, 여성 쪽에는 {WNAME} 1개를 시험 물량으로 더합니다.")
            p.update(models_now=1, models_reco=2,
                     spec=f"Street × Over 모델을 27S 발주 1개에서 2개로 둡니다. 27S Harrington(3ADKS3171)을 유지하고, Street(WOMEN'S)에 {WNAME} 1개를 시험 모델로 더합니다. 시험 물량의 참고 모델은 26S 여성 베이직 스몰로고 져지 데님 크롭 자켓(3FDKB0361)입니다.",
                     price="한국 239,000~259,000원(27S Harrington 259,000원), 중국 1,499~1,599위안 — 1,699위안 후드 Trucker(중국 32.2%)보다 낮게 둡니다.",
                     timing="27S Harrington 한국 출시는 2027-01-20이고, 28S도 봄 판매가 몰리는 2~3월 전에 입고합니다.",
                     region="Harrington과 여성 크롭 시험 모델은 한국과 중국에 모두 냅니다.",
                     volume=f"Street × Over 28S 물량은 Harrington 한국 {hk}pcs·중국 {hc}pcs(27S 발주와 같음)에 시험 물량 한국 {wk}pcs·중국 {wc}pcs를 더합니다(리드타임 {lead}주 기준, 확인 필요).")
            ln["trace"] = [{"from": "판매", "note": "26S Over × Trucker 52.0%, Over × Hood 35.9%로 Trucker가 높았습니다."},
                           {"from": "시장", "note": "경쟁사 Feminine 데님 재킷의 78.0%가 trucker jacket이고, 크롭 기장이 46.0%입니다."},
                           {"from": "한국 시장", "note": "무신사 데님 재킷 판매의 91.1%가 트러커 재킷입니다."}]
        elif "Mega Over" in ln["line"]:
            ln["line"] = "Street × Comfortable(공용 trucker jacket 시험)"
            ln["verdict"] = "늘린다"
            ln["now"] = "26S에는 Street × Comfortable 데님 재킷 모델이 없었고, 27S 발주에도 없습니다."
            ln["why"] = ("경쟁사 데님 재킷의 55.8%가 trucker jacket이고 레귤러 핏이 30.4%인데, 27S 발주에는 trucker jacket과 레귤러 핏이 모두 없습니다. "
                         f"그래서 Street(UNISEX)에 {UNAME} 1개를 시험 물량으로 더합니다.")
            p.update(models_now=0, models_reco=1,
                     spec=f"Street × Comfortable 모델을 27S 발주 0개에서 1개로 둡니다. 시험 물량의 참고 모델은 26S 바시티 레터링 후드 데님 트러커 자켓(3ADKV0461)입니다.",
                     price="중국 TAG는 1,599위안을 넘기지 않습니다(26S 1,699위안 후드 Trucker는 중국 32.2%).",
                     timing="2~3월 봄 판매 전에 입고합니다.",
                     region="공용 trucker jacket 시험 모델은 한국과 중국에 모두 냅니다.",
                     volume=f"Street × Comfortable 28S 물량은 시험 물량 한국 {uk}pcs, 중국 {uc}pcs입니다(27S 발주 0pcs, 리드타임 {lead}주 기준, 확인 필요).")
            ln["trace"] = [{"from": "시장", "note": "경쟁사 데님 재킷 trucker jacket 55.8%, 레귤러 핏 30.4%."},
                           {"from": "판매", "note": "참고 모델 3ADKV0461은 26S 판매율 35.9%로 낮아, 시험 물량은 직전 판매 ÷ 주수 × 리드타임 주수까지만 둡니다."}]
    S["portfolio"] = [
        {"role": "유지", "name": "레터링 로고 Harrington(27S 발주)", "labels": "Street × Over × Harrington × Stand Collar × DARK GREY", "region": "공통",
         "why": f"레터링 로고 데님 해링턴 자켓(3ADKS3171)은 판매 이력이 없어 27S 발주(한국 {hk}pcs·중국 {hc}pcs)대로 둡니다.", "styles": ["3ADKS3171"], "add_names": [], "plan_ids": []},
        {"role": "시험", "name": f"{WNAME}(여성)", "labels": "Street(WOMEN'S) × Over × trucker jacket × 크롭", "region": "공통",
         "why": f"경쟁사 Feminine 데님 재킷의 78.0%가 trucker jacket인데 MLB 28S 여성 구성에는 없습니다. 시험 물량 한국 {wk}pcs·중국 {wc}pcs.", "styles": [], "add_names": [], "plan_ids": []},
        {"role": "시험", "name": f"{UNAME}(공용)", "labels": "Street(UNISEX) × Comfortable × trucker jacket", "region": "공통",
         "why": f"경쟁사 데님 재킷의 55.8%가 trucker jacket입니다. 시험 물량 한국 {uk}pcs·중국 {uc}pcs.", "styles": [], "add_names": [], "plan_ids": []},
    ]
    S["scenarios"] = [
        {"name": "보수안", "models": 1, "what": "27S Harrington만 27S 발주대로 둡니다", "upside": "판매 이력 없는 물량이 늘지 않습니다",
         "risk": "두 해 판매율 1위 trucker jacket이 28S에도 없습니다", "drops": "trucker jacket 시험 모델 2개", "sales_at_risk": "산출 불가 — 새 모델이라 같은 품번 판매 없음", "fallback": "레터링 로고 데님 해링턴 자켓(3ADKS3171)"},
        {"name": "권고안", "models": 3, "what": f"Harrington 유지 + {WNAME}·{UNAME} 시험 모델 2개", "upside": f"시험 물량 한국 {tk}pcs·중국 {tc}pcs로 trucker jacket 반응을 봅니다",
         "risk": "참고 모델 두 개의 26S 판매율이 42.0%·35.9%라 시험 물량을 넘겨 싣지 않습니다", "drops": "없음", "sales_at_risk": "해당 없음", "fallback": "없음(빼는 모델 없음)"},
    ]
    S["region"]["korea"]["do"] = [f"trucker jacket 시험 모델 2개를 한국에도 냅니다(시험 물량 한국 {tk}pcs).",
                                  "27S Harrington 한국 판매율이 25S 한국 마감 30.4% 이상인지 2027년 2월에 봅니다."]
    S["region"]["china"]["do"] = ["중국 Hood·Plain 모양은 잇지 않습니다.",
                                  f"trucker jacket 시험 모델 2개를 중국에도 냅니다(시험 물량 중국 {tc}pcs). 중국 TAG는 1,599위안을 넘기지 않습니다."]
    cm = S["color_material"]
    cm["add"] = ["trucker jacket 시험 모델 2개의 워싱은 26S에 가장 높았던 LIGHT BLUE(49.9%)를 후보로 둡니다"]
    cm["drop"] = ["워싱 MID INDIGO(26S 35.9%)", "조직 Plain 져지", "넥 Hood"]

    # ── 방향(directions) ──────────────────────────────────
    D = a["directions"]
    D["answer"] = "27S Harrington 유지, trucker jacket 2개 시험"
    D["cross_checks"] = []   # 옛 원고의 문자열 한 줄이 빈 대조표 행으로 보인다
    D["headline"] = ("26S·25S 두 해 판매율 1위가 trucker jacket이었는데 27S 발주에는 Harrington 1개만 있기 때문에, "
                     f"28S 데님 재킷은 Harrington을 27S 발주대로 두고 {WNAME}·{UNAME}를 시험 물량으로 추가합니다.")
    D["region_split"] = {"한국": f"한국: Harrington + 시험 2개 · {totk}pcs", "중국": f"중국: Harrington + 시험 2개 · {totc}pcs"}
    D["answer_terms"] = [{"term": "trucker jacket", "means": "디자인 trucker jacket · 셔츠 칼라 · 가슴 포켓이 있는 기본 데님 재킷"},
                         {"term": "Harrington", "means": "디자인 타입 Harrington · 넥 Stand Collar(27S 발주 모델)"}]
    D["answer_refs"] = {"why": "26S 전체 판매율 1위는 Monogram Aop × Trucker(52.0%)였고, 무신사 데님 재킷 판매의 91.1%도 Trucker입니다."}
    D["giveup"] = ("26S 한국 평균 위였던 후드 Trucker와 여성 져지 크롭은 같은 사양으로 잇지 않습니다. 두 모델 모두 중국 평균 아래였고, "
                   "한국은 모델마다 입고 200~250pcs라 신호이기 때문입니다.")
    D["items"] = [
        {"id": "R1", "move": "새로 넣는다", "dna": "④ Feminine Street", "title": f"Street(WOMEN'S)에 {WNAME} 1개 시험",
         "text": f"경쟁사 Feminine 데님 재킷의 78.0%가 trucker jacket이고 크롭 기장이 46.0%인데, MLB 28S 여성 구성에는 둘 다 없습니다. 시험 물량은 한국 {wk}pcs, 중국 {wc}pcs입니다(참고 모델 3FDKB0361, 리드타임 {lead}주 기준).",
         "support": {"자사 판매": {"sign": "같은 방향", "text": "Monogram Aop × Trucker 52.0%(26S 1위)"}, "한국 시장": {"sign": "같은 방향", "text": "무신사 Trucker 91.1%"},
                     "경쟁사": {"sign": "같은 방향", "text": "Feminine trucker jacket 78.0%·크롭 46.0%"}, "SNS": {"sign": "같은 방향", "text": "인스타 Trucker 반응 1,880"},
                     "VOC": {"sign": "같은 방향", "text": "후기 핏·사이즈 58.1%"}, "전략·회의": {"sign": "같은 방향", "text": "DNA: 여성은 Feminine Street"}}, "plan_ids": []},
        {"id": "R2", "move": "새로 넣는다", "dna": "④ Street 재해석", "title": f"Street(UNISEX)에 {UNAME} 1개 시험",
         "text": f"경쟁사 데님 재킷의 55.8%가 trucker jacket이고 레귤러 핏이 30.4%인데, 27S 발주에는 둘 다 없습니다. 시험 물량은 한국 {uk}pcs, 중국 {uc}pcs입니다(참고 모델 3ADKV0461, 리드타임 {lead}주 기준).",
         "support": {"자사 판매": {"sign": "같은 방향", "text": "Trucker 두 해 1위"}, "한국 시장": {"sign": "같은 방향", "text": "무신사 shirt_collar 85.5%"},
                     "경쟁사": {"sign": "같은 방향", "text": "trucker jacket 55.8%·레귤러 30.4%"}, "SNS": {"sign": "같은 방향", "text": "인스타 Trucker 33.3%"},
                     "VOC": {"sign": "자료 없음", "text": ""}, "전략·회의": {"sign": "엇갈림", "text": "10/11 27FW 품평: 전형적 데님 자켓보다 점퍼형"}}, "plan_ids": []},
    ] + [x for x in D.get("items") or [] if x.get("id") == "R4"]
    for x in D["items"]:
        if x.get("id") == "R4":
            x["id"] = "R3"
            x["text"] = (f"27S 발주 레터링 로고 데님 해링턴 자켓(3ADKS3171)은 한국 {hk}pcs·중국 {hc}pcs 발주가 이미 나갔고, Harrington·Stand Collar는 판매 이력이 없어 28S에도 27S 발주대로 둡니다. "
                         "같은 방향 근거는 27FW 품평 1개뿐이고 무신사 stand_collar 4.5%·MO&Co Harrington 4.2%는 반대라, 2027년 4월 27S 판매율을 보고 다시 정합니다.")
    for x in D.get("logic") or []:
        if x.get("source") == "SNS":
            x["text"] = "인스타 26S 시즌 Trucker 33.3%·blue 70.0%(16건 신호)"

    # ── AI 판단(insights) ───────────────────────────────
    for x in a.get("insights") or []:
        c = x.get("conclusion") or ""
        if c.startswith("28S 한국 새 모델은 26S 적중 가격"):
            x["conclusion"] = "28S 한국 시험 모델은 27S Harrington 259,000원을 넘기지 않습니다."
        elif "여성 전용 모델은 28S에 더하지 않습니다" in c:
            x["conclusion"] = "검색 증가를 물량에 곱하지 않습니다. '여성청자켓' +72.9%는 여성 크롭 trucker jacket 시험 모델의 근거로만 씁니다."
        elif c.startswith("Collar 라이트 워싱 Trucker"):
            x["conclusion"] = "trucker jacket 시험 모델 2개의 워싱을 데님 팬츠와 세트로 맞출지는 담당자가 정합니다."

    # ── 기사 해석·경쟁사 한 줄 ───────────────────────────
    news_fix = {
        "2월 초 입고로 봄 판매를 앞당깁니다": "봄 아우터 판매 창이 짧았습니다 — 28S 시험 모델 2개도 봄 판매가 몰리는 2~3월 전에 입고합니다.",
        "아이템 물량을 되살릴 여지": "MLB 전체는 늘었는데 데님 재킷은 입고를 줄여 판매가 줄었습니다 — 28S는 trucker jacket 시험 모델 2개로 반응을 봅니다.",
        "기법으로 차이를 둡니다": "중국 저가 오버사이즈 데님 재킷이 ¥399라, MLB는 같은 가격으로 겨루지 않습니다.",
        "셔츠 카라 트러커 원단에서 확인합니다": "여름 쪽 데님 재킷은 가벼운 원단이 나옵니다 — DNA의 기능성 소재 연결(6/21)은 trucker jacket 시험 모델 원단에서 확인합니다.",
        "28S Over·Mega Over 방향과 같습니다": "드롭 숄더·넉넉한 소매는 28S Over 핏 크롭 trucker jacket 시험 모델과 같은 방향입니다.",
        "판매 이력이 없어 시험으로 둡니다": "봄 재킷 수요의 상당 부분이 봄버로 갔습니다 — 27S Harrington(점퍼형)은 이 흐름과 같지만 판매 이력이 없어 27S 발주대로 둡니다.",
    }
    for x in a.get("news") or []:
        for k, v in news_fix.items():
            if k in (x.get("meaning") or ""):
                x["meaning"] = v
    for x in a.get("market", {}).get("competitors") or []:
        if (x.get("so_what") or "").startswith("한국 기본 Trucker는 15만원대 셀비지가"):
            x["so_what"] = "무신사 기본 Trucker 상위는 15만원대 셀비지 상품입니다 — MLB는 같은 가격으로 겨루지 않습니다"

    # ── 상단 카테고리 카드(plan_top) ─────────────────────
    pc = a["plan_top"]["category"]
    pc["hits_why"] = (f"27S 발주보다 물량을 늘리는 모델은 없습니다. 27S Harrington은 27S 발주(한국 {hk}pcs, 중국 {hc}pcs)대로 두고, "
                      f"trucker jacket 시험 모델 2개를 시험 물량(한국 {tk}pcs, 중국 {tc}pcs)으로 더합니다.")
    r2 = pc.get("reasons2") or {}
    if "base" in r2: r2["base"]["so"] = "1개 → 3개(시험 2개)"
    if "sns" in r2: r2["sns"].update(fact="인스타 Trucker 33.3%·blue 70.0%", so="trucker jacket 시험 2개")
    if "sns" in pc.get("reasons", {}):
        pc["reasons"]["sns"] = "인스타 26S 시즌 Trucker·셔츠 재킷 각 33.3%, 네이버 '데님재킷' +248.4%·'청자켓' −36.0%"
    R = pc.get("regions") or {}
    if "KOR" in R and R["KOR"].get("tag"):
        R["KOR"]["tag"]["to"] = "239,000~259,000원(27S Harrington 259,000원, 시험 모델은 259,000원을 넘기지 않음)"
        R["KOR"]["tag"]["why"] = R["KOR"]["tag"]["why"].replace("새 모델은 26S 적중 가격 239,000원에 둡니다.", "28S 시험 모델도 259,000원을 넘기지 않습니다.")
    if "CHN" in R and R["CHN"].get("tag"):
        R["CHN"]["tag"]["to"] = "1,499~1,599위안(27S Harrington 1,499위안, 시험 모델은 1,599위안을 넘기지 않음)"
    if "ETC" in R and R["ETC"].get("why"):
        R["ETC"]["why"] = re.sub(r"곱해 [\d,]+pcs입니다", f"곱해 {V['n0'](R['ETC'].get('volume_to') or 0)}pcs입니다", R["ETC"]["why"])

    # ── 점검표·데이터 공백 ─────────────────────────────
    for x in a.get("plan_check") or []:
        x["text"] = x["text"].replace("새 3개는 Collar로 둡니다", "trucker jacket 시험 모델 2개는 Collar로 둡니다")
        x["text"] = x["text"].replace("새 모델은 LIGHT BLUE(49.9%)로 둡니다", "시험 모델 워싱은 LIGHT BLUE(49.9%)를 후보로 둡니다")
    a["data_gaps"] = [("26S RAW 기장은 5개 모두 미입력이고 27S Harrington은 Regular로 들어 있습니다 — 기장 판단은 무신사·인스타·경쟁사 라벨로 대신했습니다."
                       if x.startswith("26S·27S RAW 기장") else x) for x in a.get("data_gaps") or []]

    def _s(t):
        t = t.replace("Over trucker jacket · 크롭 데님 재킷", WNAME)
        t = t.replace("Comfortable trucker jacket 데님 재킷", UNAME)
        t = t.replace("trucker jacket 데님 재킷", "trucker jacket")
        t = t.replace("진자켓", "데님 재킷")
        return t
    return _walk_str(a, _s)


def fix_layout(l: dict, C: dict, G: dict) -> dict:
    """override/layout(R78 공통 틀 글 사본)의 옛 계획 문장."""
    V = _nums(C, G)
    s = l.get("sales") or []
    if len(s) > 2 and isinstance(s[2].get("desc"), str):
        s[2]["desc"] = re.sub(r"한국에서 강했던 Hood·Plain은 중국에서 약했고 한국 표본도 작아,\s*$",
                              "한국에서 강했던 Hood·Plain은 중국에서 약했고, 한국은 모델마다 입고가 적어 신호로만 봅니다.", s[2]["desc"])
    v = (l.get("ui") or {}).get("v47") or {}
    c1 = v.get("c1") or []
    if len(c1) > 2:
        for row in c1[2].get("rows") or []:
            if (row.get("so") or "").startswith("한국 물량을 27S 한국 발주"):
                row["so"] = f"한국 물량을 27S 한국 발주 {V['hk']}pcs에서 {V['totk']}pcs로 늘리고, 늘어난 {V['tk']}pcs는 trucker jacket 시험 모델 2개의 시험 물량입니다."
    if len(c1) > 3 and "LIGHT BLUE × Trucker 2개" in (c1[3].get("so") or ""):
        c1[3]["so"] = "27S Harrington(DARK GREY)은 27S 발주대로 두고, trucker jacket 시험 모델 2개의 워싱은 26S에 가장 높았던 LIGHT BLUE를 후보로 둡니다."
    labs = v.get("labels") or {}
    if "Street × Mega Over (중국)" in labs:
        labs["Street × Mega Over (중국)"]["so"] = "28S에는 Mega Over 모델을 두지 않습니다(27S 발주에도 없습니다)."
    pr = v.get("prod") or {}
    if pr.get("main_why"):
        pr["main_why"] = pr["main_why"].replace("Harrington·Stand Collar 판매 이력이 없어 주력으로 두지 않습니다.", "Harrington·Stand Collar 판매 이력이 없어 27S 발주대로만 둡니다.")

    def _s(t):
        t = t.replace("입고를 줄인 것 외에도 한국 기본 Trucker 수요는 15만원대 셀비지가 갖고 있었고,",
                      "입고를 줄인 것 외에도 무신사 기본 Trucker 상위는 15만원대 셀비지 상품이었고,")
        t = t.replace("Over trucker jacket · 크롭 데님 재킷", WNAME)
        t = t.replace("Comfortable trucker jacket 데님 재킷", UNAME)
        t = t.replace("trucker jacket 데님 재킷", "trucker jacket")
        return t
    return _walk_str(l, _s)
