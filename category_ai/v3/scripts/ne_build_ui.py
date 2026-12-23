"""12/18 새 판 — 기존 공식 화면(ui47) CSS·왼쪽 메뉴·카드 부품으로 그리는 로컬 HTML(게시 안 함).
입력: analysis/new/<STEM>.json · review/new/<STEM>_calc.json · packs/<STEM>.json · research/ne/tmall_*_26S_products.json
출력: new/<STEM>.html
순서: 맨 위 28S 추천 → PART 1 28S 추천 상품 → PART 2 자사 판매 근거 → PART 3 시장 → PART 4 자료 합치기 → PART 5 결정 → 부록(추천에서 뺀 모델·기준·한계)
숫자 검사는 ne_build.check 를 그대로 씁니다.
  python scripts/ne_build_ui.py TS_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from ne_build import check  # noqa: E402

_HL = re.compile(r"·(Heavy|Light)\)")
esc = lambda s: html.escape(_HL.sub(")", str(s if s is not None else "")))
nm = lambda t: _HL.sub(")", str(t))
RN = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}
COLN = {"FINISHING_G": "FINISHING(주 공정 묶음)", "WEIGHT_GROUP": "PRDT_WEIGHT(무게 묶음)", "GFX_SIZE": "GRAPHIC 크기(묶음)", "GFX_POS": "GRAPHIC 위치(묶음)", "FUNCTION_G": "FUNCTION(묶음)"}
cn = lambda c: COLN.get(c, c)
NOP = "this.replaceWith(Object.assign(document.createElement('div'),{className:'u6nop',textContent:'사진 없음'}))"


_f1n = lambda v: "자료 없음" if v is None else f"{v:.1f}%"   # 12/22 신발: 전년 중국 판매가 없으면 None(값이 있으면 출력 그대로)

def fnum(v):
    return format(v, ",") if isinstance(v, (int, float)) and not isinstance(v, bool) else v


def ref_name(r):
    """12/22 용품 v2: 근거 표 출처 칸에 내부 경로 대신 자료 이름(용품 기간 판매 계산 경로가 화면에 그대로 보이던 문제)."""
    r = str(r or "")
    if r.startswith("accp."):
        return "용품 기간 판매 계산"
    return r


def ev_html(ev, label="근거 숫자"):
    ev = [e for e in (ev or []) if e.get("label") and not isinstance(e.get("value"), list)]
    if not ev:
        return ""
    rows = "".join(f"<tr><td>{esc(e['label'])}</td><td class=r>{esc(fnum(e['value']))}</td><td class=ref>{esc(ref_name(e['ref']))}</td></tr>" for e in ev)
    return f"<details class=nev><summary>{label} {len(ev)}개 보기</summary><table>{rows}</table></details>"


def fig(img, role, role_cls, title, name, onclick=""):
    oc = f" onclick=\"window.open('{esc(onclick)}','_blank')\"" if onclick else ""
    return (f"<figure class='u6p u7t'{oc}><div class=u6im><img src='{esc(img)}' referrerpolicy=no-referrer alt='' onerror=\"{NOP}\"></div>"
            f"<figcaption><span class='u6r {role_cls}'>{esc(role)}</span><b>{esc(title)}</b><span class=nm>{esc(name)}</span></figcaption></figure>")


def pc(img, name, code_line, rows=None, q=None, badge=None, bcls=""):
    r3 = ("<div class=r3>" + "".join(f"<div>{esc(k)}<b class=p>{esc(v)}</b></div>" for k, v in rows) + "</div>") if rows else ""
    bd = f"<span class='nb {bcls}'>{esc(badge)}</span>" if badge else ""
    return (f"<div class=pc>{bd}<img loading=lazy referrerpolicy=no-referrer src='{esc(img)}' alt='' onerror=\"this.style.visibility='hidden'\">"
            f"<div class=n>{esc(name)}</div><div class=c>{esc(code_line)}</div>{r3}{('<div class=q>' + esc(q) + '</div>') if q else ''}</div>")


def build(stem):
    a = json.loads((ROOT / "analysis/new" / f"{stem}.json").read_text(encoding="utf-8"))
    c = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    pack = json.loads(((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json").read_text(encoding="utf-8"))
    O, M, PL, MK = c["own"], c["models27"], c["plan"], c["market"]
    ROWS = PL["rows"]
    MM = {m["code"]: m for m in M}
    CY = {s["part_cd"]: s for s in pack["internal"]["styles"]["cy_all"]}
    mi = list(pack["market_items"].values())
    item = stem.split("_")[0]
    if _SN.it28 != "TS":   # 12/20: 화면에 필드명 대신 한국어 컬럼 이름
        COLN.update({"GRAPHIC": "그래픽 종류", "GRAPHIC_DETAIL": "그래픽 세부", "GFX_SIZE": "그래픽 크기", "GFX_POS": "그래픽 위치", "FB_BAND": "원단 중량",
                     "PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직", "YARN_BAND": "원사 굵기", "RA": "텍스처(Ra)", "STRECH": "스트레치", "FINISHING_G": "후가공",
                     "FUNCTION_G": "기능", "FABRIC_BLEND": "혼용", "NECK_TYPE": "넥 타입", "SHEER": "비침", "SLOT1_NM": "시즌감"})
    COLN.update({"DENIER_YARN": "원사 굵기", "GU": "광택", "FB_WEIGHT": "원단 중량", "FINISHING": "후가공", "FIBER_CONTENT": "혼용률", "TYPE": "형태", "DETAIL1": "디테일",
                 "WASHED": "워싱", "UPF": "UPF", "LENGTH_NM": "기장"}) if _SN.it28 not in ("TS", "MT", "HD", "TR", "PT") else None   # 12/21 점수표 품목
    if item == "SWT":   # 12/21 스웨터: SLOT1_NM 값이 Ultra Fine~Semi Bulky(니트 굵기) · 원사 굵기 · 광택
        COLN.update({"SLOT1_NM": "니트 두께", "DENIER_YARN": "원사 굵기", "GU": "광택"})
    tm_f = ROOT / "research/ne" / f"tmall_{item}_{_SN.sales}_products.json"
    TM = [r for r in json.loads(tm_f.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()] if tm_f.exists() else []
    if item == "DR":   # 12/21 티몰 DR = 원피스 → 데님 셔츠는 WS(셔츠) 상품 중 상품명 牛仔(데님)
        _wf = ROOT / "research/ne" / "tmall_WS_26S_products.json"
        TM = [r for r in json.loads(_wf.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper() and "牛仔" in (r.get("product_name") or "")] if _wf.exists() else []
    TM.sort(key=lambda r: -(r.get("sale_qty") or 0))

    # ── 숫자 검사 ──
    errs = []
    blocks = [("headline", a["headline"])] + [("top", b) for b in a["top"]] + [("rec.intro", a["rec"]["intro"])] + [(f"rec.g{i}", g[k]) for i, g in enumerate(a["rec"]["groups"]) for k in ("why", "qty")]
    blocks += [(f"p1.{k}", a["p1"][k]) for k in ("intro", "method", "cells_note")] + [(f"p1.{g}{i}", b) for g in ("singles", "combos", "effects") for i, b in enumerate(a["p1"][g])]
    blocks += [(f"p2.{i}", dict(text=b["saw"], ev=b["ev"])) for i, b in enumerate(a["p2"])] + [(f"p4.{k}", a["p4"][k]) for k in ("intro", "qty")]
    blocks += [(f"color.{i}", b) for i, b in enumerate(a["color"])] + [(f"col_rank.{b['col']}", b) for b in a["col_rank"]]
    blocks += [(f"p5.{i}", b) for i, b in enumerate(a["p5"])] + [("cut_note", a["cut_note"])]
    for w, b in blocks:
        check(b, w, errs)
    if errs:
        print("숫자 검사 실패", len(errs)); print("\n".join(errs[:40])); sys.exit(1)

    def st26(code):
        s = CY.get(code) or {}
        try:
            return float(s.get("st") or 0)
        except ValueError:
            return 0.0

    def img26(code):
        return (CY.get(code) or {}).get("img")

    def market_ref(title, n=1):
        rx = []
        for k, r in (("Jacquard", "자카드|jacquard"), ("Monogram", "모노그램|monogram"), ("Stretch", "스판|슬림|span"), ("Cotton Span", "스판|span"), ("Back", "백그래픽|백 그래픽|등판|back"),
                     ("Small", "스몰로고|스몰 로고|미니로고|미니 로고|small logo"), ("Big", "빅로고|빅 로고|메가로고|big logo"), ("Heavy", "헤비|heavy|헤비웨이트"), ("Enzyme", "워싱|피그먼트|washed"), ("C/P", "코튼|cotton")):
            if k in title:
                rx.append(r)
        if item == "SWT":   # 12/21 스웨터 묶음 제목(핏 × 기장 × 넥)용 시장 검색어
            for k, r in (("Open Collar", "오픈카라|오픈 카라|카라|칼라|폴로|polo"), ("Crop", "크롭|crop"), ("Loose", "루즈|loose|오버"), ("Slim", "슬림|slim|골지|립"), ("Semi Over", "오버|over")):
                if k in title:
                    rx.append(r)
        out = []
        for r in rx:
            for v in mi:
                if v["src"] == "브랜드" and v.get("img") and re.search(r, v["name"], re.I) and v not in out:
                    out.append(v)
                    break
            if len(out) >= n:
                break
        return out

    VB = {"확대 후보": ("늘림", "up"), "지역 재배정": ("지역 이동", "mv"), "사양 변경": ("사양 변경", "ch"), "유지(판단 보류)": (f"{_SN.base}대로", "keep"), "근거 없음": (f"{_SN.base}대로", "keep")}

    def qline(code):
        m = MM[code]
        r = ROWS[code]
        return f"{_SN.base} 한국 {m['ord_kor']:,.0f} · 중국 {m['ord_chn']:,.0f}에서 {_SN.plan} 한국 {r['KOR']:,} · 중국 {r['CHN']:,}로"

    def model_pc(code, badge=True):
        m = MM[code]
        b = VB.get(m["verdict"]) if badge else None
        return pc(m["img"], m["name"], f"{code} · {m['lifestyle']} × {m['fit']}", q=qline(code), badge=b[0] if b else None, bcls=b[1] if b else "")

    H = []
    # ── 상단 ──
    _NM = {"TS": ("INNER", "T-shirt", "티셔츠"), "MT": ("INNER", "Sweatshirt", "맨투맨"), "HD": ("INNER", "Hoodie", "후드티"), "TR": ("INNER", "Training Top", "트레이닝 집업"), "PT": ("BOTTOM", "Pants", "팬츠"),
           "SWT": ("INNER", "Sweater", "스웨터"), "TO": ("INNER", "Top", "탑"), "PQ": ("INNER", "Polo", "카라 티셔츠"), "DR": ("INNER", "Denim Shirt", "데님 셔츠"), "OP": ("INNER", "One-piece", "원피스"), "WS": ("INNER", "Woven Shirt", "우븐 셔츠"), "RS": ("INNER", "Short-sleeve Sweatshirt", "반팔 맨투맨"), "WP": ("BOTTOM", "Woven Pants", "우븐 팬츠"), "SM": ("BOTTOM", "Woven Shorts", "우븐 반바지"), "SP": ("BOTTOM", "Knit Shorts", "니트 반바지"), "DP": ("BOTTOM", "Denim Pants", "데님 팬츠"), "SK": ("BOTTOM", "Skirt", "스커트"), "DS": ("BOTTOM", "Denim Skirt", "데님 스커트"), "WJ": ("OUTER", "Windbreaker", "바람막이"), "JP": ("OUTER", "Jumper", "점퍼"), "DK": ("OUTER", "Denim Jacket", "데님 재킷")}
    _g, _en, _ko = _NM.get(item, ("INNER", item, item))
    H.append(f"<div class=rhead><div class=bc>APPAREL / {_g} / {item} · {_SN.sales_ss} 판매 → {_SN.base_ord_ss} → {_SN.plan} 추천 · 새 판(로컬 검토본)</div><h1><span class=cd>[{item}]</span> {_en}<small>{_ko}</small></h1></div>")
    up_m = [m for m in M if m["verdict"] == "확대 후보"]
    best = sorted(up_m, key=lambda m: -(ROWS[m["code"]]["KOR"] + ROWS[m["code"]]["CHN"] - m["ord_kor"] - m["ord_chn"]))[:1]
    g0 = (a["rec"]["groups"] or [dict(ev26=[])])[0]   # 12/21 TO·PQ: 확대 후보가 없으면 늘릴 묶음도 없음(다른 품목은 그대로)
    ev0 = sorted(g0["ev26"], key=lambda x: -st26(x))[:1]
    pair = ""
    for code in ev0:
        pair += f"<div class='brief-item'><img src='{esc(img26(code))}' referrerpolicy=no-referrer alt='' onerror=\"this.remove()\"><b>{_SN.sales} 판매 근거</b><span class=pair-cue>판매율 {st26(code):.1f}%</span><span class=item-name>{esc((CY.get(code) or {}).get('prdt_nm'))}</span><small>{esc(code)}</small></div>"
    for m in best:
        pair += f"<div class='brief-item'><img src='{esc(m['img'])}' referrerpolicy=no-referrer alt='' onerror=\"this.remove()\"><b>{_SN.plan} 늘릴 모델</b><span class=pair-cue>{esc(m['lifestyle'])} × {esc(m['fit'])}</span><span class=item-name>{esc(m['name'])}</span><small>{esc(m['code'])}</small></div>"
    mv = PL["moves"]
    rec_n = a["counts"]["judged"] - a["counts"]["cut"]
    H.append(f"<div class='tab on' id=t1><section class=rsec id=top style='margin-top:0'><div class=sh><span class=n>STRATEGY</span><h2 class=sx>{_SN.plan}</h2></div>"
             f"<div id=ptH class='u7sum brief'><div class=brief-copy><div class=brief-label>{_SN.plan} 상품 추천</div><p class=brief-lead>{esc(a['top'][0]['text'])}</p>"
             f"<div class=brief-metrics><span>{_SN.plan} 추천 모델<strong>{rec_n}개</strong></span><span>늘릴 모델 · 지역 이동<strong>{a['counts']['up']}개 · {a['counts']['shift']}개</strong></span>"
             f"<span>{_SN.plan} 한국 · 중국<strong>{mv['KOR']['total28']:,} · {mv['CHN']['total28']:,}pcs</strong></span><a href='#c1'>추천 상품 →</a><a href='#c3'>시장 비교 →</a></div>"
             f"<div class=ss27><b>{esc(a.get('top1_label') or '원단')}</b> — {esc(a['top'][1]['text'])}<br><b>컬러</b> — {esc(a['top'][2]['text'])}<br><b>지역</b> — {esc(a['top'][3]['text'])}</div>"
             f"<details><summary>근거 숫자</summary>{''.join(ev_html(b.get('ev')) for b in a['top'])}</details></div><div class=brief-pair>{pair}</div></div></section>")

    def part(pid, n, title, lead=""):
        return f"<section class='rsec part' id={pid}><div class=ph><span class=pn>PART {n:02d}</span><h2>{esc(title)}</h2>{('<p class=u45c>' + esc(lead) + '</p>') if lead else ''}</div>"

    # ── PART 1 28S 추천 상품 ──
    s = [part("c1", 1, f"{_SN.plan} 추천 상품 — {_SN.base_ord} 모델 중 {_SN.plan}에 할 모델", a["rec"]["intro"]["text"]), ev_html(a["rec"]["intro"]["ev"])]
    # 매트릭스(추천 모델만)
    rec_models = [m for m in M if m["verdict"] not in ("제외 후보", f"{_SN.base_ord} 없음")]
    lss = sorted({m["lifestyle"] for m in rec_models}, key=lambda x: -sum(1 for m in rec_models if m["lifestyle"] == x))
    fts = sorted({m["fit"] for m in rec_models}, key=lambda x: -sum(1 for m in rec_models if m["fit"] == x))
    leg = "".join(f"<span class='nb {c_}'>{esc(t)}</span>" for t, c_ in [("늘림", "up"), ("지역 이동", "mv"), ("사양 변경", "ch"), (f"{_SN.base}대로", "keep")])
    cols = len(fts)
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>①</span>라이프스타일 × 핏으로 본 {_SN.plan} 추천 모델 {len(rec_models)}개</h3><p class=sec-d>사진 테두리 {leg} · 사진에 마우스를 올리면 {_SN.base_ord}와 {_SN.plan} 추천 물량이 보입니다.</p>"
             f"<div class=nmx style='grid-template-columns:110px repeat({cols},minmax(150px,1fr))'><div></div>" + "".join(f"<div class=hd>{esc(f)}</div>" for f in fts))
    for ls in lss:
        s.append(f"<div class=rl>{esc(ls)}</div>")
        for ft in fts:
            ms = [m for m in rec_models if m["lifestyle"] == ls and m["fit"] == ft]
            cells = "".join(f"<span class='mx {VB[m['verdict']][1]}' title='{esc(m['code'] + ' ' + m['name'] + ' · ' + VB[m['verdict']][0] + ' · ' + qline(m['code']))}'><img loading=lazy referrerpolicy=no-referrer src='{esc(m['img'])}' onerror=\"this.style.visibility='hidden'\"></span>" for m in ms)
            s.append(f"<div class='cl{'' if ms else ' em'}'>{('<div class=cnt>' + str(len(ms)) + '개</div>' + cells) if ms else ''}</div>")
    s.append("</div></div>")
    # 늘릴 모델 — 조합 묶음 카드
    _upq = sum((ROWS.get(m["code"], {}).get("KOR") or 0) + (ROWS.get(m["code"], {}).get("CHN") or 0) - (m.get("ord_kor") or 0) - (m.get("ord_chn") or 0) for m in M if m["verdict"] == "확대 후보")
    if not a["rec"]["groups"]:   # 12/21 TO·PQ: 확대 후보 0개 — 묶음 카드 대신 이유 한 줄
        s.append(f"<div class=sec><h3 class=sec-h><span class=sk>②</span>늘릴 후보 모델 {a['counts']['up']}개 — 두 해 모두 판매율이 높은 라벨값·조합에 해당하는 {_SN.base} 모델이 없습니다</h3>")
    elif _upq > 0 or _SN.it28 == "TS":
        s.append(f"<div class=sec><h3 class=sec-h><span class=sk>②</span>물량을 늘려 추천하는 모델 {a['counts']['up']}개 — 판매율이 두 해 모두 높은 조합</h3>")
    else:   # 12/20: 옮겨 올 제외 물량이 없으면 늘림 후보라도 28S 물량은 27S와 같음
        s.append(f"<div class=sec><h3 class=sec-h><span class=sk>②</span>늘릴 후보 모델 {a['counts']['up']}개 — 판매율이 두 해 모두 높은 사양(옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base}와 같습니다)</h3>")
    for g in a["rec"]["groups"]:
        ev26 = sorted(g["ev26"], key=lambda x: -st26(x))
        mk = market_ref(g["title"], 2)
        figs = ""
        if ev26:
            figs += fig(img26(ev26[0]), "판매 근거", "", f"{_SN.sales} 판매율 {st26(ev26[0]):.1f}%", f"{(CY.get(ev26[0]) or {}).get('prdt_nm', '')} ({ev26[0]})")
        m0 = MM[g["codes"][0]]
        figs += fig(m0["img"], f"{_SN.plan} 추천", "raw", f"{_SN.base_ord} 모델", f"{m0['name']} ({m0['code']})")
        for v in mk[:3 - (2 if ev26 else 1)] if len(mk) else []:
            figs += fig(v["img"], "시장 사양 참고", "mk", v["brand"], v["name"], v.get("url") or "")
        CM = c["color"]["models"]
        regs = [r for r in ("KOR", "CHN") if r in g["qty"]["text"].replace("한국", "KOR").replace("중국", "CHN")] or ["KOR", "CHN"]
        ctx = []
        for cd in g["codes"]:
            for r in regs:
                x = (CM.get(cd) or {}).get(r)
                if not x:
                    continue
                pl = (c["color"]["plan28"].get(cd) or {}).get(r) or []
                t = f"{cd} {RN[r]} " + ", ".join(f"{e['name']} {e['q27']:,}에서 {e['q28']:,}" for e in pl) if pl else f"{cd} {RN[r]} " + "·".join(e["name"] for e in x["colors"])
                if x["weak"]:
                    t += " — 판매율 낮은 계열 " + "·".join(e["name"] for e in x["weak"])
                if x["add"]:
                    t += " — 없는 높은 계열 " + "·".join(x["add"])
                ctx.append(t)
        col_txt = "<br>".join(esc(t) for t in ctx) or f"{_SN.base} 컬러 발주 자료가 없습니다."
        mk_txt = " · ".join(f"{v['brand']} {v['name']}" for v in mk) or "같은 사양 이름의 경쟁사 상품을 찾지 못했습니다."
        allp = "".join(model_pc(cd) for cd in g["codes"]) + "".join(
            pc(img26(cd), (CY.get(cd) or {}).get("prdt_nm", ""), f"{cd} · {_SN.sales}", rows=[("전체", f"{st26(cd):.1f}%")], q=f"{_SN.sales} 판매 근거") for cd in ev26[:8]) + "".join(
            pc(v["img"], v["name"], v["brand"], q="시장 사양 참고") for v in mk)
        s.append(f"<div class='r3n u7n'><div class=nh><span class='p3st add'>늘릴 모델</span><span class=chip>{esc(g['region'] or '라벨값')}</span> <span class=r3t>{esc(g['title'])}</span><b class=ct>{len(g['codes'])}개</b></div>"
                 f"<div class=u7c><div><div class=p3l><span>근거가 된 {_SN.sales} 실적</span><div>{esc(g['why']['text'])}</div></div><div class=p3l><span>{_SN.plan} 물량</span><div>{esc(g['qty']['text'])}</div></div>"
                 f"<div class=p3l><span>추천 모델</span><div>{esc(', '.join(MM[cd]['name'] + '(' + cd + ')' for cd in g['codes']))}</div></div><div class=p3l><span>컬러별 물량({_SN.base_ord}에서 {_SN.plan}로, pcs)</span><div>{col_txt}</div></div><div class=p3l><span>시장 자료에 같은 사양이 있는 것</span><div>{esc(mk_txt)}</div></div>"
                 f"{ev_html(g['why']['ev'] + g['qty']['ev'])}</div><div class=u7r><div class='u7ph n3'>{figs}</div></div></div>"
                 f"<details class='p3img u7all' open><summary>전체 사진 보기 — 추천 모델 {len(g['codes'])}개 · {_SN.sales} 판매 근거 {min(len(ev26), 8)}개 · 시장 {len(mk)}개</summary><div class=r3g>{allp}</div></details></div>")
    s.append("</div>")
    # 지역 이동 · 사양 변경
    sh = {x["code"]: x for x in PL["shift"]}
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>③</span>판매율이 높은 지역으로 물량을 옮겨 추천하는 모델 {len(sh)}개</h3><div class=r3g>")
    for cd, x in sorted(sh.items(), key=lambda kv: -kv[1]["qty"]):
        m = MM[cd]
        s.append(pc(m["img"], m["name"], f"{cd} · {m['lifestyle']} × {m['fit']}", rows=[("한국", m["KOR"]["verdict"][:2]), ("중국", m["CHN"]["verdict"][:2])],
                    q=f"{RN[x['frm']]}에서 {RN[x['to']]}으로 {x['qty']:,}pcs · " + qline(cd), badge="지역 이동", bcls="mv"))
    s.append("</div></div>")
    chg = [m for m in M if m["change"]]
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>④</span>사양을 바꿔 추천하는 모델 {len(chg)}개 — 판매율이 높은 조합과 한 값만 다른 모델</h3><div class=r3g>")
    for m in chg:
        tx = " / ".join(sorted({f"{RN[x['region']]} {cn(x['col'])}: {x['frm']} 대신 {x['to']}" for x in m["change"]}))
        s.append(pc(m["img"], m["name"], f"{m['code']} · {m['lifestyle']} × {m['fit']}", q=tx, badge="사양 변경", bcls="ch"))
    s.append("</div></div>")
    keep = [m for m in M if m["verdict"] in ("유지(판단 보류)", "근거 없음", "사양 변경") and not m["change"]]
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>⑤</span>{_SN.base_ord}대로 추천하는 모델 {len(keep)}개</h3><p class=sec-d>높은 조합과 낮은 조합에 함께 해당하거나 근거가 약해 {_SN.base_ord} 물량 그대로 추천합니다. {_SN.chk1} 판매율을 보고 다시 판단합니다.</p>")
    for ls in lss:
        ks = [m for m in keep if m["lifestyle"] == ls]
        if ks:
            s.append(f"<details class='p3img u7all' open><summary>{esc(ls)} {len(ks)}개</summary><div class=r3g>" + "".join(model_pc(m["code"], badge=False) for m in ks) + "</div></details>")
    s.append(f"<p class=sec-d>{esc(a['p4']['qty']['text'])}</p>{ev_html(a['p4']['qty']['ev'])}</div></section>")
    H.append("".join(s))

    # ── PART 2 자사 판매 근거 ──
    p1 = a["p1"]
    s = [part("c2", 2, "자사 판매 근거 — 한국·중국 두 해 판매로 본 이너 라벨", p1["intro"]["text"]), ev_html(p1["intro"]["ev"]), f"<p class=sec-d>{esc(p1['method']['text'])}</p>"]

    def combo_pics(names):
        codes = []
        for nm_ in names:
            for r in ("ALL", "KOR", "CHN"):
                for f in O["combos"][r]:
                    if f["name"] == nm_:
                        codes += [x for x in f.get("models", []) if x not in codes]
        codes = sorted(codes, key=lambda x: -st26(x))[:5]
        return "<div class=mini>" + "".join(f"<figure><img loading=lazy referrerpolicy=no-referrer src='{esc(img26(cd))}' onerror=\"this.closest('figure').remove()\"><figcaption>{st26(cd):.1f}%</figcaption></figure>" for cd in codes) + "</div>" if codes else ""

    def card(b, names=()):
        hi = any(k in b["tag"] for k in ("높음",))
        cls = "hi" if hi else ("lo" if any(k in b["tag"] for k in ("낮", "반대")) else "")
        return f"<div class='ncard {cls}'><span class=ntag>{esc(b['tag'])}</span><p>{esc(b['text'])}</p>{combo_pics(names)}{ev_html(b['ev'])}</div>"
    SGL = O["singles"]
    s.append("<div class=sec id=c2r><h3 class=sec-h><span class=sk>①</span>컬럼별 순위 — 컬럼마다 어느 값의 판매율이 가장 높았나 (모델 3개 이상인 값)</h3>"
             f"<p class=sec-d>컬럼 하나 안의 값을 {_SN.sales} 판매율 순서로 모두 늘어놓았습니다. 사진은 그 값에서 입고가 가장 많은 {_SN.sales} 모델입니다. 입고 1위 모델 한 개가 입고의 절반 이상이고 그 모델을 빼면 판매율이 5%p 넘게 달라지는 값은 회색으로 표시했습니다.</p><div class=crk>")
    for b in a["col_rank"]:
        vals = SGL[b["col"]]
        tabs = ""
        for r in ("KOR", "CHN"):
            vs = sorted([(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) >= 3], key=lambda t: -t[1]["st"])
            if not vs:
                continue
            if item == "OP" and len(vs) < 2:   # 12/21 OP: 값이 하나뿐인 지역은 '가장 높음'으로 잘못 보이므로 뺀다(원고 문장과 같게, 다른 품목은 그대로)
                continue
            mx_ = max(t[1]["st"] for t in vs) or 1
            rows_ = ""
            for i, (v, x) in enumerate(vs):
                dom = x.get("top_pct", 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
                vd = x["verdict"] + (" " + x["dir"] if x["verdict"] == "확실" else "")
                img = img26(x["top"]) if x.get("top") else ""
                rows_ += (f"<tr class='{'dom' if dom else ''} {('up' if x['dir'] == '높음' else 'dn') if x['verdict'] == '확실' else ''}'><td class=r>{i + 1}</td><td>{('<img class=ct loading=lazy referrerpolicy=no-referrer src=' + chr(39) + esc(img) + chr(39) + ' onerror=' + chr(34) + 'this.remove()' + chr(34) + '>') if img else ''}</td>"
                          f"<td><b>{esc(nm(v))}</b></td><td class=r>{x['n']}</td><td><div class=bar><i style='width:{x['st'] / mx_ * 100:.0f}%'></i><span>{x['st']:.1f}%</span></div></td>"
                          f"<td class=r>{(format(x['ly_st'], '.1f') + '%') if x.get('ly_st') is not None else '-'} <small>({x.get('ly_n', 0)}개)</small></td><td>{esc(vd)}</td></tr>")
            tabs += f"<div><p class=crh>{RN[r]} <small>({_SN.sales} 평균 {O['avg'][r]:.1f}%)</small></p><table class='nt crt'><thead><tr><th>순위</th><th></th><th>값</th><th>{_SN.sales} 모델</th><th>{_SN.sales} 판매율</th><th>{_SN.ly} 마감</th><th>판정</th></tr></thead><tbody>{rows_}</tbody></table></div>"
        s.append(f"<div class='ncard crc'><span class=ntag>{esc(COLN.get(b['tag'], b['tag']) if _SN.fw else b['tag'])}{(' · ' + esc(cn(b['col']))) if cn(b['col']) != b['tag'] else ''}</span><p>{esc(b['text'])}</p><div class=crg>{tabs}</div>{ev_html(b['ev'])}</div>")
    s.append("</div></div>")
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>②</span>라벨값 하나씩 — {_SN.sales}와 {_SN.ly} 마감에서 같은 쪽으로 나온 값</h3><div class=ngrid>" + "".join(card(b) for b in p1["singles"]) + "</div></div>")
    cnames = [["Back × Enzyme·Bio 워싱 × C/P", "Enzyme·Bio 워싱 × 가벼운 쪽(Mid Light·219g 이하) × C/P"], ["Small & Medium Logo × Cotton Span", "Small × Stretch O"], ["Monogram Aop × Enzyme·Bio 워싱"],
              ["Front × Soft 유연 가공"], ["Graphic·Lettering(중형) × Enzyme·Bio 워싱", "Graphic·Lettering(중형) × C/P"], ["Big&Mega Logo × 무거운 쪽(Mid·220~239g)"], ["Allover·Stripe × C100"]]
    if _SN.it28 != "TS":   # 12/20 품목 공통: 조합 카드 사진 이름은 근거(ev)에 걸린 조합에서
        def _cn(b):
            out = []
            for e in b.get("ev") or []:
                m_ = re.match(r"calc\.own\.combos\.(ALL|KOR|CHN)\.(\d+)\.", e.get("ref", ""))
                if m_:
                    nm_ = O["combos"][m_.group(1)][int(m_.group(2))]["name"]
                    if nm_ not in out:
                        out.append(nm_)
            return out[:2]
        cnames = [_cn(b) for b in p1["combos"] + p1["effects"]]
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>③</span>조합 — 컬럼 2·3개를 함께 본 결과 (사진은 {_SN.sales} 해당 모델, 숫자는 전체 판매율)</h3><div class=ngrid>"
             + "".join(card(b, cnames[i] if i < len(cnames) else ()) for i, b in enumerate(p1["combos"] + p1["effects"])) + "</div>")
    for r in ("ALL", "KOR", "CHN"):
        if _SN.fw and stem in ("PD", "FD", "ETC") and O["avg"][r] is None:   # 12/21 PD·FD FW: 판매가 없는 지역(중국)은 조합 표를 내지 않는다(다른 품목 그대로)
            continue
        cf = [f for f in O["combos"][r] if f["verdict"] == "확실"]
        tr = "".join(f"<tr class='{'up' if f['dir'] == '높음' else 'dn'}'><td><b>{esc(f['name'])}</b><div class=mut>{esc(' · '.join(cn(x) for x in f['cols']))}</div></td><td class=r>{f['n']}</td><td class=r>{f['st']:.1f}%</td><td class=r>{f['ex_top_st']:.1f}%</td><td class=r>{f['ly_st']:.1f}% <small>({f['ly_n']}개)</small></td><td class=r>{f['effect']:+.1f}%p</td><td class=r>{f['ny_n']}</td></tr>" for f in cf)
        s.append(f"<details class=brief-more><summary>{RN[r]} 조합 표 — 두 해 모두 확인된 조합 {len(cf)}개 ({RN[r]} {_SN.sales} 평균 {O['avg'][r]:.1f}% · {_SN.ly} 마감 {_f1n(O['ly_avg'][r])})</summary><table class=nt><thead><tr><th>라벨 조합</th><th>{_SN.sales} 모델</th><th>{_SN.sales} 판매율</th><th>입고 1위 뺀</th><th>{_SN.ly} 마감</th><th>조합 효과</th><th>{_SN.base} 모델</th></tr></thead><tbody>{tr}</tbody></table><p class=sec-d>조합 효과는 실제 판매율에서, 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율을 뺀 값입니다. 음수이면 두 사양을 함께 쓴 모델의 판매율이 예상보다 낮았다는 뜻입니다.</p></details>")
    s.append("</div>")
    s.append(f"<div class=sec><h3 class=sec-h><span class=sk>④</span>라이프스타일 × 핏 칸 안 사양</h3><p class=sec-d>{esc(p1['cells_note']['text'])}</p><table class=nt><thead><tr><th>칸</th><th>{_SN.sales} 모델</th><th>칸 판매율 전체·한국·중국</th><th>{_SN.base} 모델</th><th>칸 평균과 8%p 이상 다른 사양(모델 3개 이상)</th></tr></thead><tbody>")
    for k, cl in sorted(O["cells"].items(), key=lambda kv: -kv[1]["n"]):
        seen, items = set(), []
        for x in [x for x in cl["spec"] if x["n"] >= 3]:
            if (x["region"], x["name"]) in seen:
                continue
            seen.add((x["region"], x["name"]))
            items.append(f"<span class='sp {'up' if x['diff'] > 0 else 'dn'}'>{RN[x['region']]} {esc(x['name'])} {x['st']:.1f}% <small>({x['n']}개, 칸 {x['cell_st']:.1f}%)</small></span>")
        st_ = cl["st"]
        _p = lambda v: "—" if v is None else f"{v:.1f}%"   # 12/21 SM: 한국 입고가 없는 칸(Outdoor × Comfortable)은 한국 판매율이 없음 — 값이 있는 품목은 그대로
        s.append(f"<tr><td><b>{esc(k)}</b></td><td class=r>{cl['n']}</td><td>{_p(st_['ALL'])} · {_p(st_['KOR'])} · {_p(st_['CHN'])}</td><td class=r>{cl['ny_n']}</td><td>{''.join(items) or '<span class=mut>없음</span>'}</td></tr>")
    s.append("</tbody></table></div>")
    CO = c["color"]
    s.append(f"<div class=sec id=c2c><h3 class=sec-h><span class=sk>⑤</span>컬러 — {_SN.sales} 컬러 단위(스타일 × 컬러) {CO['n_units']}개와 {_SN.ly} {CO['ly_units']}개의 지역별 판매율</h3>"
             f"<p class=sec-d>컬러 계열은 컬러 코드 3~4번째 글자로 묶었습니다. {_SN.sales} 컬러 단위 5개 이상이고 지역 평균과 5%p 이상 차이 나며, 입고 1위 컬러 단위를 빼도 같은 쪽이고, {_SN.ly} 상품 누적 판매율도 같은 쪽이면 '확실'로 봅니다.</p>"
             "<div class=ngrid>" + "".join(f"<div class='ncard'><span class=ntag>{esc(b['tag'])}</span><p>{esc(b['text'])}</p>{ev_html(b['ev'])}</div>" for b in a["color"]) + "</div>")
    for r in ("KOR", "CHN"):
        jr = CO["region"][r]
        if _SN.fw and stem in ("PD", "FD", "ETC") and jr.get("avg") is None:   # 12/21 PD·FD FW: 판매가 없는 지역(중국)은 컬러 표를 내지 않는다
            continue
        mx = {x["family"]: x for x in CO["mix27"][r]}
        _ocol = lambda x: "" if _SN.nopre else "<td class=r>%.1f%%</td>" % ((mx.get(x['family']) or {}).get('ord_pct', 0))
        rows = sorted(jr["fam"].values(), key=lambda x: -x["n"])
        tr = "".join(f"<tr class='{('up' if x['dir'] == '높음' else 'dn') if x['verdict'] == '확실' else ''}'><td><b>{esc(x['family'])}</b></td><td class=r>{x['n']}</td><td class=r>{x['st']:.1f}%</td><td class=r>{(str(x['ly_st']) + '%') if x['ly_st'] is not None else '-'} <small>({x['ly_n']}개)</small></td><td>{esc(x['verdict'] if x['verdict'] != '확실' else '확실 ' + x['dir'])}</td><td class=r>{x['sale_pct']:.1f}%</td>{_ocol(x)}</tr>" for x in rows)   # 12/22 FW 선발주 0: 선발주 비중 열(모두 0.0%) 숨김
        s.append(f"<details class=brief-more open><summary>{RN[r]} 컬러 계열 표 ({RN[r]} {_SN.sales} 컬러 단위 평균 {jr['avg']:.1f}% · {_SN.ly} 상품 누적 {_f1n(jr['ly_avg'])})</summary><table class=nt><thead><tr><th>컬러 계열</th><th>{_SN.sales} 컬러 단위</th><th>{_SN.sales} 판매율</th><th>{_SN.ly} 상품 누적</th><th>판정</th><th>{_SN.sales} 판매 비중</th>{'' if _SN.nopre else f'<th>{_SN.base_ord} 비중</th>'}</tr></thead><tbody>{tr}</tbody></table></details>")
        CYI = {k: v.get("img") for k, v in CY.items()}
        for key, ttl in ((r, "판매율 상위 컬러 단위"), (r + "_low", "판매율 하위 컬러 단위")):
            us = CO["top_units"][key]
            if key.endswith("_low"):   # 상위 목록과 겹치는 컬러 단위는 빼고, 남는 것이 없으면 칸을 숨김
                _top = {(u["part"], u["color"]) for u in CO["top_units"][r]}
                us = [u for u in us if (u["part"], u["color"]) not in _top]
                if not us:
                    continue
            s.append(f"<details class='p3img u7all' open><summary>{RN[r]} {_SN.sales} {ttl} {len(us)}개 (입고 1,000장 이상)</summary><div class=r3g>"
                     + "".join(pc(u["img"] or CYI.get(u["part"]), u["name"] or "", f"{u['part']} · {u['lifestyle'] or ''}", rows=[("컬러", u["color"]), ("판매율", f"{u['st']:.1f}%"), ("입고", f"{u['stor']:,.0f}")]) for u in us) + "</div></details>")
    fp_rows = ""
    for r in ("KOR", "CHN"):
        fp_rows += "".join(f"<tr><td>{RN[r]}</td><td><b>{esc(x['family'])}</b></td><td class=r>{x['q27']:,}</td><td class=r>{x['pct27']:.1f}%</td><td class=r>{x['q28']:,.0f}</td><td class=r>{x['pct28']:.1f}%</td></tr>" for x in CO["fam_plan"][r] if x["q28"] or x["q27"])
    if _SN.nopre:   # 12/22 FW 선발주 0: 컬러 물량 표(모두 0)는 내지 않고 본발주 때 정한다고 한 줄로
        s.append(f"<p class=sec-d>{_SN.base_ord}가 없어 {_SN.plan} 컬러별 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다. 위 컬러 계열 판정(확실 높음·낮음)을 본발주 컬러 배분의 기준으로 씁니다.</p>")
    else:
     s.append(f"<details class=brief-more open><summary>{_SN.plan} 컬러 물량 — 컬러 계열별 {_SN.base_ord}와 {_SN.plan} 추천</summary><p class=sec-d>{esc(CO['index_rule'])}</p><table class=nt><thead><tr><th>지역</th><th>컬러 계열</th><th>{_SN.base_ord}</th><th>{_SN.base} 비중</th><th>{_SN.plan} 추천</th><th>{_SN.plan} 비중</th></tr></thead><tbody>{fp_rows}</tbody></table></details>")
    life_rows = []
    for ls, v in CO["lifestyle"].items():
        for r in ("KOR", "CHN"):
            for x in v[r]["hi"] + v[r]["lo"]:
                life_rows.append(f"<tr class='{'up' if x['dir'] == '높음' else 'dn'}'><td>{esc(ls)}</td><td>{RN[r]}</td><td><b>{esc(x['family'])}</b></td><td class=r>{x['n']}</td><td class=r>{x['st']:.1f}%</td><td class=r>{v[r]['avg']:.1f}%</td><td>{esc(x['verdict'])}</td></tr>")
    if life_rows: s.append(f"<details class=brief-more><summary>라이프스타일 안 컬러 — 칸 평균과 8%p 이상 다른 계열(컬러 단위 4개 이상)</summary><table class=nt><thead><tr><th>라이프스타일</th><th>지역</th><th>컬러 계열</th><th>{_SN.sales} 컬러 단위</th><th>{_SN.sales} 판매율</th><th>칸 평균</th><th>판정</th></tr></thead><tbody>" + "".join(life_rows) + "</tbody></table></details>")
    crow = "".join(f"<tr><td><b>{esc(x['name'])}</b> <small>({RN.get(x['judged_region'], x['judged_region'])} 판매)</small></td><td class=r>{x['avg']:.1f}%</td><td>{' · '.join(esc(y['family']) + ' ' + format(y['st'], '.1f') + '% (' + str(y['n']) + '개)' for y in x['rows'][:5])}</td></tr>" for x in ([y for i, y in enumerate(CO["combos"]) if (y["name"], y["judged_region"]) not in [(z["name"], z["judged_region"]) for z in CO["combos"][:i]]] if _SN.it28 == "SK" else CO["combos"]))   # 12/21 SK: 같은 조합·지역 줄이 두 번 나와 한 번만(다른 품목 그대로)
    MKC = CO["market"]
    def dist_txt(d):
        d = (d or {}).get("dist") if isinstance(d, dict) and "dist" in d else d
        return " · ".join(f"{k} {v:.1f}%" for k, v in list((d or {}).items())[:6]) if d else "-"
    mrows = [(f"무신사 {item} 랭킹 상품(VLM 컬러)", MKC.get("musinsa")), ("경쟁사 상품 전체(상품 수 가중)", (MKC.get("competitors") or {}).get("all")),
             (f"인스타 {_SN.sales} 게시물", (MKC.get("insta") or {}).get("season")), (f"RED {_SN.sales} 게시물", MKC.get("red"))]
    mrows += [(f"경쟁사 {k}", v) for k, v in ((MKC.get("competitors") or {}).get("by_lifestyle") or {}).items()]
    s.append("<details class=brief-more open><summary>시장 컬러 비중 — 자사 판매 비중과 비교용</summary><table class=nt><thead><tr><th>자료</th><th>컬러 비중 상위 6개</th></tr></thead><tbody>"
             + f"<tr><td><b>MLB 한국 {_SN.sales} 판매 비중</b></td><td>{' · '.join(x['family'] + ' ' + format(x['sale_pct'], '.1f') + '%' for x in sorted(CO['mix27']['KOR'], key=lambda x: -x['sale_pct'])[:6])}</td></tr>"
             + f"<tr><td><b>MLB 중국 {_SN.sales} 판매 비중</b></td><td>{' · '.join(x['family'] + ' ' + format(x['sale_pct'], '.1f') + '%' for x in sorted(CO['mix27']['CHN'], key=lambda x: -x['sale_pct'])[:6])}</td></tr>"
             + "".join(f"<tr><td>{esc(k)}</td><td>{esc(dist_txt(v))}</td></tr>" for k, v in mrows) + "</tbody></table></details>")
    s.append(f"<details class=brief-more><summary>두 해 모두 높았던 조합 안 컬러 계열 판매율</summary><table class=nt><thead><tr><th>조합</th><th>조합 판매율</th><th>컬러 계열별 판매율(컬러 단위 2개 이상)</th></tr></thead><tbody>{crow}</tbody></table></details></div></section>")
    H.append("".join(s))

    # ── PART 3 시장 ──
    s = [part("c3", 3, "시장 · 경쟁사 · SNS · 고객 — 자료 7종을 자사 판정과 비교")]
    pics = {
        "티몰": [dict(img=r["main_img_url"], cap=f"{r['brand']} · {r['sale_qty']:,}개", url="") for r in TM[:10]],
        "무신사": [dict(img=v["img"], cap=f"{v.get('brand', '')} · {(v.get('labels') or {}).get('design', '')}", url=v.get("url") or "") for v in mi if v["src"] == "무신사" and v.get("img")][:10],
        "무신사 후기": [dict(img=v["img"], cap=f"{v.get('brand', '')} · {v['name'][:20]}", url=v.get("url") or "") for v in mi if v["src"] == "무신사" and v.get("img")][10:15],
        "경쟁사": [dict(img=v["img"], cap=f"{v['brand']} · {v['name'][:20]}", url=v.get("url") or "") for v in mi if v["src"] == "브랜드" and v.get("img") and re.search(r"그래픽|로고|레터링", v["name"])][:10],
        "인스타": [dict(img=v["img"], cap=f"{v.get('brand', '')} · {(v.get('labels') or {}).get('design', '')}", url=v.get("url") or "") for v in sorted([v for v in mi if v["src"] == "인스타" and v.get("img")], key=lambda v: -float(v.get("eng") or 0))][:10],
        "RED": [dict(img=v["img"], cap=f"{v.get('brand', '')} · {(v.get('labels') or {}).get('design', '')}", url=v.get("url") or "") for v in mi if v["src"] == "RED" and v.get("img")][:10],
        "중국 VOC": [dict(img=img26(cd), cap=f"{_SN.sales} 판매율 {st26(cd):.1f}% · {(CY.get(cd) or {}).get('prdt_nm', '')[:16]}", url="") for cd in sorted(
            [s_["part_cd"] for s_ in CY.values() if _SN.it28 != "TS" or "Front Graphic" in str(s_.get("labels"))], key=st26)[:5]],
    }
    pic_t = {"중국 VOC": f"MLB {_SN.sales} Front Graphic 모델(판매율 낮은 순)" if _SN.it28 == "TS" else f"MLB {_SN.sales} {item} 모델(판매율 낮은 순)", "무신사 후기": "후기 대상 무신사 랭킹 상품"}
    chip = lambda v: f"<span class='vk {({'같음': 'g', '다름': 'r'}).get(v, 'n')}'>{esc(v)}</span>"
    s.append("<div class=sec>")
    for b in a["p2"]:
        ps = pics.get(b["src"], [])
        gal = "".join(f"<figure class='u7k mk'{(' onclick=' + chr(34) + 'window.open(' + chr(39) + esc(x['url']) + chr(39) + ',' + chr(39) + '_blank' + chr(39) + ')' + chr(34)) if x['url'] else ''}><div class=im><img loading=lazy src='{esc(x['img'])}' referrerpolicy=no-referrer alt='' onerror=\"this.closest('figure').remove()\"></div><figcaption><span class=nm>{esc(x['cap'])}</span></figcaption></figure>" for x in ps if x.get("img"))
        vd = " ".join(f"<span class=vkw>{esc(k)} {chip(v)}</span>" for k, v in b["verdict"].items())
        s.append(f"<div class='card pt'><div><span class=src>{esc(b['src'])}</span> {vd}</div><div class=cols><div><div class=u7hd><p class=h>{esc(b['title'])}</p></div>"
                 f"<div class='keys u7ky' style='--kw:120px'><div><span class='tg kl'>무엇을 봤나</span> <span class=kv>{esc(b['saw'])}</span></div><div><span class='tg kl'>자사 판정과 비교</span> <span class=kv>{esc(b['compare'])}</span></div>"
                 f"<div><span class='tg kl'>{_SN.plan}에 쓰는 곳</span> <span class=kv><b>{esc(b['use'])}</b></span></div></div></div>"
                 f"{('<div class=u7pk><p class=u7phh>' + esc(pic_t.get(b['src'], '관련 상품')) + '</p><div class=ngal>' + gal + '</div></div>') if gal else ''}{ev_html(b['ev'])}</div></div>")
    s.append("</div></section>")
    H.append("".join(s))

    # ── PART 4 자료 합치기 ──
    srcs = [b["src"] for b in a["p2"]]
    s = [part("c4", 4, "자료 합치기 — 판단마다 자사 판정과 같은 결과를 낸 시장 자료 수"),
         f"<p class=sec-d>자사 판정은 모두 {_SN.sales}와 {_SN.ly} 마감 두 해에서 같은 쪽인 결과입니다. 시장 자료 중 같음이 2개 이상이고 다름이 1개 이하이면 '확실', 시장 자료가 없거나 같음·다름이 섞이면 '조건부(자사 판매만)', 다름이 더 많으면 '엇갈림'입니다.</p>",
         "<div class=scx><table class=nt><thead><tr><th>판단</th><th>자사</th>" + "".join(f"<th>{esc(x)}</th>" for x in srcs) + f"<th>판정</th><th>{_SN.plan} 행동</th></tr></thead><tbody>"]
    for cl in a["p3"]:
        s.append(f"<tr><td><b>{esc(cl['claim'])}</b></td><td>{esc(cl['own'])}</td>" + "".join(f"<td>{chip(cl['sources'][x])}</td>" for x in srcs) + f"<td>{chip(cl['grade'])}<div class=mut>같음 {cl['same']} · 다름 {cl['diff']}</div></td><td>{esc(cl['action'])}</td></tr>")
    s.append("</tbody></table></div></section>")
    H.append("".join(s))

    # ── PART 5 · 부록 ──
    H.append(part("c7", 5, "결정할 것") + "<ol class=ndec>" + "".join(f"<li><p>{esc(b['text'])}</p>{ev_html(b.get('ev'))}</li>" for b in a["p5"]) + "</ol></section>")
    cut = [m for m in M if m["verdict"] == "제외 후보"]
    H.append(f"<section class='rsec part' id=apx><div class=ph><span class=pn>부록</span><h2>추천에서 뺀 모델 · 판정 기준 · 자료 한계</h2></div>"
             f"<details class=brief-more><summary>{_SN.plan} 추천에서 뺀 {_SN.base} 모델 {len(cut)}개</summary><p class=sec-d>{esc(a['cut_note']['text'])}</p><div class=r3g>"
             + "".join(pc(m["img"], m["name"], f"{m['code']} · {m['lifestyle']} × {m['fit']}", q=f"{_SN.base} 한국 {m['ord_kor']:,.0f} · 중국 {m['ord_chn']:,.0f}") for m in cut) + "</div></details>"
             f"<details class=brief-more><summary>판정 기준 {len(a['rules'])}개 (계산 스크립트 scripts/ne_calc.py)</summary><ul>" + "".join(f"<li>{esc(r)}</li>" for r in a["rules"]) + "</ul></details>"
             f"<details class=brief-more><summary>자료 한계 {len(a['gaps'])}개</summary><ul>" + "".join(f"<li>{esc(g)}</li>" for g in a["gaps"]) + "</ul></details></section></div>")

    css = (ROOT / "scripts/ne_assets/ui47.css").read_text(encoding="utf-8")
    side = (ROOT / "scripts/ne_assets/side.html").read_text(encoding="utf-8")
    extra = """
.nmx{display:grid;gap:6px;overflow-x:auto}.nmx .hd{font-size:13px;font-weight:700;color:#1f2a5c;padding:4px 6px}.nmx .rl{font-size:13px;font-weight:700;color:#1f2a5c;padding:10px 6px}
.nmx .cl{background:#fff;border-radius:12px;padding:8px;box-shadow:0 1px 2px rgba(0,0,0,.05);text-align:left}.nmx .cl.em{background:transparent;box-shadow:none}.nmx .cnt{font-size:11px;color:#6b7385;margin-bottom:4px}
.mx{display:inline-block;width:76px;height:76px;margin:2px;border-radius:10px;border:3px solid #d5d9e2;overflow:hidden;background:#f4f5f7;vertical-align:top}.mx img{width:100%;height:100%;object-fit:contain}
.mx.up{border-color:#2f9e60}.mx.mv{border-color:#f0a020}.mx.ch{border-color:#3b5bdb}
.nb{display:inline-block;font-size:11px;font-weight:700;border-radius:6px;padding:2px 7px;color:#fff;background:#8a91a1;margin-right:4px}.nb.up{background:#2f9e60}.nb.mv{background:#f0a020}.nb.ch{background:#3b5bdb}.nb.keep{background:#8a91a1}
.r3g .pc{position:relative}.r3g .pc .nb{position:absolute;top:6px;left:6px;z-index:1}
.ngrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.ncard{background:#fff;border-radius:18px;padding:18px 20px;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.ncard p{font-size:15px;line-height:1.75;margin:10px 0}.ntag{font-size:12px;border-radius:999px;padding:3px 10px;background:#eef1f6;color:#3b4456}.ncard.hi .ntag{background:#e7f6ee;color:#1f7a4a}.ncard.lo .ntag{background:#fdecec;color:#b42318}
.mini{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin:6px 0}.mini figure{margin:0}.mini img{width:100%;aspect-ratio:1;object-fit:contain;background:#f4f5f7;border-radius:8px}.mini figcaption{font-size:11px;text-align:center;color:#5d6576}
.ngal{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}.ngal figure{margin:0}.crk{display:grid;grid-template-columns:minmax(0,1fr);gap:14px;min-width:0}.crc{min-width:0;max-width:100%;box-sizing:border-box}.crc .crg{display:grid;grid-template-columns:repeat(auto-fit,minmax(560px,1fr));gap:14px;margin-top:10px}.crt{width:100%;table-layout:auto;font-size:13px}.crt td,.crt th{text-align:left!important}.crt td.r{text-align:right!important}.crh{font-weight:700;margin:4px 0}.crt td{vertical-align:middle;padding:4px 6px}.crt img.ct{width:44px;height:44px;object-fit:cover;border-radius:6px;background:#f4f5f7}
.crt tr.dom td{color:#9aa0a6}.crt tr.up b{color:#137333}.crt tr.dn b{color:#c5221f}.bar{position:relative;background:#eef1f5;border-radius:4px;height:18px;min-width:80px}.bar i{position:absolute;left:0;top:0;bottom:0;background:#9db7f5;border-radius:4px}.bar span{position:relative;padding-left:6px;font-size:12px;font-weight:600}
.ngal .im{aspect-ratio:3/4;overflow:hidden;border-radius:10px;background:#f4f5f7;height:auto!important}.ngal .im img{width:100%!important;height:100%!important;object-fit:cover!important;border-radius:10px}.ngal figcaption{font-size:11px;color:#6b7385}
details.nev{font-size:12px;margin-top:6px}details.nev summary{cursor:pointer;color:#3b5bdb}details.nev table{width:100%;border-collapse:collapse}details.nev td{border-top:1px solid #eef0f4;padding:3px 6px}td.ref{color:#a0a6b4;font-size:11px;word-break:break-all}
table.nt{width:100%;border-collapse:collapse;font-size:13px;background:#fff;margin-top:8px}table.nt th{background:#f0f2f6;text-align:left;padding:7px 8px}table.nt td{border-top:1px solid #eef0f4;padding:7px 8px;vertical-align:top}.r{text-align:right;white-space:nowrap}
tr.up td:first-child b{color:#1f7a4a}tr.dn td:first-child b{color:#b42318}.mut{color:#8a91a1;font-size:12px}.sp{display:inline-block;margin:2px 4px 2px 0;padding:2px 8px;border-radius:999px;font-size:12px;background:#f4f5f7}.sp.up{background:#e7f6ee}.sp.dn{background:#fdecec}
.vk{display:inline-block;font-size:12px;border-radius:6px;padding:1px 7px;font-weight:600}.vk.g{background:#e7f6ee;color:#1f7a4a}.vk.r{background:#fdecec;color:#b42318}.vk.n{background:#eef0f4;color:#5d6576}.vkw{font-size:12px;margin-left:6px}
.scx{overflow-x:auto}ol.ndec li{margin-bottom:12px;font-size:15px}ol.ndec p{margin:0}.r3g{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px}
"""
    nav = "".join(f"<a class=ch href='#{k}'>{t}</a>" for k, t in [("top", f"{_SN.plan} 추천 요약"), ("c1", f"1 {_SN.plan} 추천 상품"), ("c2", "2 자사 판매 근거"), ("c3", "3 시장 · 경쟁사 · SNS · 고객"), ("c4", "4 자료 합치기"), ("c7", "5 결정할 것"), ("apx", "부록")])
    doc = (f"<!DOCTYPE html><html lang=ko data-theme=light style='color-scheme:light'><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{esc(a['title'])}</title>"
           f"<style>{css}\n{extra}</style></head><body class=u47 data-tab=t1>{side}<main><nav class=cnav aria-label=바로가기>{nav}</nav>{''.join(H)}</main></body></html>")
    od = ROOT / "new"
    od.mkdir(exist_ok=True)
    (od / f"{stem}.html").write_text(doc, encoding="utf-8")
    (od / f"{stem}_extra.css").write_text(extra, encoding="utf-8")   # R78 화면에 끼울 때(ne_merge_r79.py) 쓰는 추가 CSS
    print("ok", od / f"{stem}.html", f"{len(doc):,}자")


if __name__ == "__main__":
    build(sys.argv[1])
