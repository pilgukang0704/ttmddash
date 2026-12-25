"""28S 프레젠테이션 요약(화면 이름) — 자료 흐름은 v7(docs/MLB_AI_Retail_Strategy_v7.html) 시범과 같고, 디자인(컬러·폰트·사진 타일)은 기존 발표본 V2(scripts/deck_v2.py, site_deck/TR_28S.html)를 따른다.
python -X utf8 scripts/ne_deck_v7.py TS_28S  →  new/deck/TS_28S_deck.html + site_round/presentations/TS_28S_summary.html(공식 페이지 "프레젠테이션" 버튼이 여는 파일)
숫자는 모두 계산 결과 파일에서 가져온다(직접 쓴 숫자 없음):
  new/r79/override/analysis/<STEM>.json · analysis/new/<STEM>.json · review/new/<STEM>_calc.json · research/ne/gap_<STEM>.json
시장 이미지(인스타그램·RED·경쟁 브랜드)는 pack(sns.top_posts · red.images · market.competitors.brands[].samples, 모두 사내 CDN 사본).
인스타는 AGENTS.md 5절대로 반응 순으로 고르지 않는다 — 시장 차이 라벨과 맞는 게시물 먼저, 계정당 1개, 최근 순.
TS는 게시 페이지와 같은 숫자 교체표(new/r79/humanize/fix_conflicts_r82.json)를 문장에 적용한다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html, json, sys
import re as _re
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
STEM = sys.argv[1] if len(sys.argv) > 1 else "TS_28S"
ITEM = STEM.split("_")[0]
IKO = {"TS": "티셔츠", "MT": "맨투맨", "HD": "후드티", "TR": "트레이닝 집업", "PT": "트레이닝 팬츠", "SWT": "스웨터", "TO": "탑", "PQ": "카라 티셔츠", "DR": "데님 셔츠", "OP": "원피스", "WS": "우븐 셔츠", "RS": "반팔 맨투맨", "WP": "우븐 팬츠", "SM": "우븐 반바지", "SP": "니트 반바지", "DP": "데님 팬츠", "SK": "스커트", "DS": "데님 스커트", "WJ": "바람막이", "JP": "점퍼", "DK": "데님 재킷", "DJ": "다운 점퍼", "DV": "다운 베스트", "PD": "패딩 점퍼", "FD": "플리스 점퍼", "UBC": "언스트럭처 볼캡", "SBC": "스트럭처 볼캡", "HAT": "햇·썬캡·매쉬캡·비니", "BNE": "비니·동절 모자", "CRB": "크로스백", "HOB": "호보백", "TOB": "토트백·버킷백", "POU": "파우치", "BGX": "버킷백·백팩", "SOX": "양말", "ETC": "기타 ACC", "CHK": "청키", "RUN": "러너·아웃도어", "SNK": "스니커즈", "LNR": "라이너", "SMS": "썸머 슈즈"}.get(ITEM, ITEM)
J = lambda p: json.load(open(V3 / p, encoding="utf-8"))
A = J(f"new/r79/override/analysis/{STEM}.json")
N = J(f"analysis/new/{STEM}.json")
C = J(f"review/new/{STEM}_calc.json")
G = J(f"research/ne/gap_{STEM}.json")
_pk = V3 / "new/r79/override/packs" / f"{STEM}.json"
PK = json.load(open(_pk if (_pk.exists() and _SN.it28 != "TS") else V3 / f"packs/{STEM}.json", encoding="utf-8"))
FX = J("new/r79/humanize/fix_conflicts_r82.json") if _SN.it28 == "TS" else []
M27 = {m["code"]: m for m in C["models27"]}
ROWS = C["plan"]["rows"]
RN = {"KOR": "한국", "CHN": "중국", "ALL": "전체"}
AX = {"fit": "핏", "len": "기장", "design": "디자인", "pattern": "패턴", "mat": "조직", "color": "컬러", "neck": "넥", "sleeve": "소매"}
if _SN.acc_group == "SHOES":   # 12/22 신발: 소재 = 갑피, 칸 축 = 굽 높이(신발 담당)
    AX = dict(AX, mat="갑피", fit="굽 높이")
_BAGI = _SN.acc_group == "BAG" or _SN.item == "POU"   # 12/22 가방 담당: 가방(파우치 포함)만
if _BAGI:
    AX = dict(AX, mat="소재", fit="크기")


def josa(w, a, b):  # 받침 있으면 a(은·이·을), 없으면 b(는·가·를)
    c = str(w).strip()[-1:] if str(w).strip() else ""
    has = ("가" <= c <= "힣" and (ord(c) - 0xAC00) % 28 != 0) or c.isdigit() and c in "013678"
    return f"{w}{a if has else b}"


_JP = {"은": ("은", "는"), "는": ("은", "는"), "이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "과": ("과", "와"), "와": ("과", "와"), "으로": ("으로", "로"), "로": ("으로", "로")}
_CODE = _re.compile(r"\(\s*" + _re.escape(ITEM) + r"\s*\)|(?<![A-Za-z0-9&_/])" + _re.escape(ITEM) + r"(?![A-Za-z0-9&_])(으로|은|는|이|가|을|를|과|와|로)?")
_SNAKE = _re.compile(r"(?<![A-Za-z0-9_./-])[a-z]+(?:_[a-z]+)+(?![A-Za-z0-9_])")


def _code_ko(m):  # 12/21 화면에 품목 코드 금지 → 한국어 품목명(조사 맞춤), '나시(TO)' 같은 괄호 코드는 뺀다
    if m.group(0).startswith("("):
        return ""
    j = m.group(1)
    return josa(IKO, *_JP[j]) if j else IKO


def fx(t):
    t = str(t if t is not None else "")
    for f in FX:
        if f.get("old") and f["old"] in t:
            t = t.replace(f["old"], f["new"])
    t = _CODE.sub(_code_ko, t)
    _i = t.find(IKO)
    if _i >= 0:  # 같은 문장에서 품목명이 거듭 나오면 두 번째부터 '품목명 전체·평균'의 품목명을 뺀다(반복 줄이기)
        t = t[:_i + len(IKO)] + _re.sub(_re.escape(IKO) + r" (?=전체|평균)", "", t[_i + len(IKO):])
    return _SNAKE.sub(lambda m: " ".join(w.capitalize() for w in m.group(0).split("_")), t)  # plain_woven → Plain Woven (RAW 화면 표기)


def e(t):
    return html.escape(fx(t))


def num(v, d=0):
    return f"{v:,.{d}f}"


def hl(t, words):
    t = e(t)
    for w in words:
        w = html.escape(w)
        if w and w in t:
            t = t.replace(w, f"<span>{w}</span>", 1)
    return t


def info_attr(d):
    return html.escape(json.dumps(d or {}, ensure_ascii=False), quote=True)


def tile(img, badge, title, sub, info, cls="", bcls="", alts=()):
    alt = html.escape("|".join(a for a in alts if a and a != img))
    im = (f"<img loading=lazy referrerpolicy=no-referrer src='{html.escape(img)}' data-alt='{alt}' alt='' onerror='imgFail(this)'>") if img else "<i class=noimg>사진 없음</i>"
    return (f"<figure class='tl {cls}' data-info=\"{info_attr(info)}\"><div class=ph>{im}"
            + (f"<em class='bd {bcls}'>{e(badge)}</em>" if badge else "") + "</div>"
            + (f"<h4>{e(title)}</h4>" if title else "") + (f"<small>{e(sub)}</small>" if sub else "") + "</figure>")


def info27(code):
    m = M27.get(code) or {}
    rows = [["품번", code], [f"라이프스타일 × {AX['fit'] if _BAGI else '핏'}", f"{m.get('lifestyle','')} × {m.get('fit','')}"]]
    if m:
        rows += [[f"{_SN.base_ord} 한국", f"{num(m.get('ord_kor') or 0)}pcs"], [f"{_SN.base_ord} 중국", f"{num(m.get('ord_chn') or 0)}pcs"], ["정가", f"{num(m.get('tag') or 0)}원"]]
        q = ROWS.get(code)
        rows += [[f"{_SN.plan} 한국", f"{num(q.get('KOR', 0))}pcs"], [f"{_SN.plan} 중국", f"{num(q.get('CHN', 0))}pcs"]] if q else [[f"{_SN.plan}", f"{_SN.plan}에서 빼는 모델"]]
        for r in ("KOR", "CHN"):
            v = (m.get(r) or {}).get("verdict")
            if v:
                rows.append([f"{RN[r]} {_SN.sales}·{_SN.ly} 판정", v])
    return {"title": m.get("name", code), "img": m.get("img", ""), "rows": rows}


def bar(label, val, mx=100, right="", tone="", sub="", avg=None):
    w = max(1.5, min(100, val / mx * 100)) if mx else 0
    u = f"<u style='left:{min(100, avg / mx * 100):.1f}%'></u>" if avg is not None and mx else ""
    return (f"<div class='bar {tone}'><span>{label}" + (f"<small>{sub}</small>" if sub else "") + f"</span>"
            f"<div class=tr><i style='width:{w:.1f}%'></i>{u}</div><b>{right}</b></div>")


NAV = [f"{_SN.sales} 진단", f"{_SN.base} → {_SN.plan} 구성", "시장 이미지", "시장 추가 모델", "DNA·컬러", "구성 매트릭스", f"{_SN.plan} 물량·결정", "일정·주의"]
TOT = len(NAV)


_INSF = V3 / "new/r79" / f"{STEM}_insight.json"   # ne_insight.py 결과(핵심 인사이트) — 따로 장을 만들지 않고 1쪽 한 줄 + 2쪽 라이프스타일 방향에 녹인다
INS = json.loads(_INSF.read_text(encoding="utf-8")) if _INSF.exists() else None


def page(i, eb, title_html, body, key, src=""):
    nav = "".join(f"<a data-go={j} class='{'on' if j == i else ''}'>{e(t)}</a>" for j, t in enumerate(NAV, 1))
    return (f"<div class=wrap><section id=s{i}><header><div class=logo>MLB<small>{_SN.plan} {e(ITEM)}</small></div><nav>{nav}</nav>"
            f"<div class=pg><a data-go={max(1, i-1)}>←</a>{i} / {TOT}<a data-go={min(TOT, i+1)}>→</a></div></header>"
            f"<div class=eb><b>0{i}</b>{e(eb)}</div>"
            + (f"<div class=insl><b>{_SN.plan} 핵심 인사이트</b><span>{e(INS['head'])}</span></div>" if (INS and i == 1) else "")
            + f"<h1>{title_html}</h1><div class=bdy>{body}</div>"
            f"<div class=call2><b>그래서</b>{key}</div>"
            f"<footer><span>{e(src)}</span><a href='../{e(STEM)}.html'>보고서 원문 ↗</a></footer></section></div>")


own = C["own"]
pt = A["plan_top"]
cat = pt["category"]
_NOPRE = _SN.nopre   # 12/22 FW 공통: 품목 목록 대신 팩의 27F 선발주 합계(meta.seasons.pre_total)로 판단 · 옛 조건   # 12/21 FW WS·DR·TR(·DV·PD·FD): 27F 선발주가 한 모델도 없으면 증감률이 None — 0으로 두고 물량 글은 "본발주 때 결정"(다른 품목 그대로)
if _NOPRE:
    cat["volume_pct"] = cat.get("volume_pct") or 0.0
    for _r in (cat.get("regions") or {}).values():
        _r["volume_pct"] = _r.get("volume_pct") or 0.0
LS = pt["lifestyles"]
hd = A["r79_headline"]
HD = lambda i: hd[i].lstrip("· ") if i < len(hd) else ""  # 작은 품목은 헤드라인 줄이 5개보다 적다
kpis = A["kpis"]
SRC = (f"Snowflake {_SN.sales} 2026-08-30 마감 · {_SN.base_ord}(확정) · 경쟁 브랜드 수집 상품 · Instagram · RED(샤오홍슈) {_SN.sales} 시즌" if not _SN.fw
       else f"Snowflake {_SN.sales} {_SN.sales_week} 기준(판매 중) · {_SN.base} RAW·{_SN.base_ord} · 경쟁 브랜드 수집 상품 · Instagram · RED(샤오홍슈) {_SN.sales} 시즌")   # 12/21 FW: 26F는 판매 중, 27F는 선발주(확정 아님)

# ── 01 26S 진단 ─────────────────────────────────────────
kbar = "".join(f"<div><b>{e(k['value'])}</b><span>{e(fx(k['label']).replace(f' {IKO} 시장', ' 시장'))}<br><em class='{k.get('tone','')}'>{e(fx(k.get('sub','')).replace(f'MLB {IKO} ', 'MLB '))}</em></span></div>" for k in kpis[:5])  # KPI 칸은 좁아 'MLB 품목명'을 'MLB'로 줄인다
PREF = ["GRAPHIC", "GFX_POS", "WEIGHT_GROUP", "WEAVE", "STRECH", "FUNCTION_G", "FINISHING_G", "FABRIC_BLEND", "GFX_SIZE", "NECK_TYPE", "FIT_PT"]
TAG = {c["col"]: c["tag"] for c in N["col_rank"]}
if _SN.fw:   # 12/22 FW 공통: 묶음 칸 코드(FUNCTION_G)는 화면 표기로
    TAG = {k: ("FUNCTION(묶음)" if v == "FUNCTION_G" else v) for k, v in TAG.items()}
cols = [c for c in (PREF if _SN.it28 == "TS" else [x["col"] for x in N["col_rank"]]) if c in own["singles"] and c in TAG][:4]
avg = own.get("avg") or {}


def top_bottom(col, r):
    vs = [(v["name"], v[r]) for v in own["singles"][col].values() if (v.get(r) or {}).get("n", 0) >= 3 and v[r].get("st") is not None]
    if len(vs) < 2:
        return None
    vs.sort(key=lambda x: -x[1]["st"])
    return vs[0], vs[-1]


rk = []
for col in cols:
    rows_ = []
    for r in ("KOR", "CHN"):
        tb = top_bottom(col, r)
        if tb:
            (tn, t), (bn, b) = tb
            a_ = avg.get(r) if isinstance(avg, dict) else None
            rows_.append(bar(f"{RN[r]} 1위 <b>{e(tn)}</b>", t["st"], 100, f"{t['st']:.1f}%", "hi", f"모델 {t['n']}개", a_)
                         + bar(f"{RN[r]} 최하위 {e(bn)}", b["st"], 100, f"{b['st']:.1f}%", "lo", f"모델 {b['n']}개", a_))
    if rows_ or not (_SN.fw and ITEM in ("HD", "MT", "SWT", "TS")):   # 12/21 HD·MT·SWT·TS FW: 1위·최하위를 못 가리는 컬럼(모델 3개 이상인 값 1개)은 빈 칸으로 두지 않음(다른 품목 그대로)
        rk.append(f"<div class=rk><h5>{e(TAG[col])}</h5>{''.join(rows_)}</div>")
avg_s = "" if (_SN.fw and ITEM in ("PD", "FD")) else " · ".join(f"{RN[r]} 평균 {avg[r]:.1f}%" for r in ("KOR", "CHN") if isinstance(avg, dict) and r in avg and avg[r] is not None)
if _SN.fw and ITEM in ("PD", "FD") and isinstance(avg, dict):   # 12/21 PD·FD FW: 판매가 없는 지역(중국 평균 None)은 빼고 적는다(다른 품목 그대로)
    avg_s = " · ".join(f"{RN[r]} 평균 {avg[r]:.1f}%" for r in ("KOR", "CHN") if avg.get(r) is not None)
p1a = f"<div class='proof rkw'><div class=ey>컬럼별 {_SN.sales} 판매율 1위·최하위 (모델 3개 이상인 값) · 주황 선 = {e(avg_s)}</div><div class=rkg>{''.join(rk)}</div></div>"
if not any(r_ for r_ in rk if "class='bar" in r_):  # 작은 품목: 라벨값마다 모델이 3개 미만이라 순위가 없다 → 빈 막대 대신 한 줄
    p1a = f"<div class='proof rkw'><div class=ey>컬럼별 {_SN.sales} 판매율 1위·최하위</div><p class=sm>라벨값마다 {_SN.sales} 모델이 3개 이상인 컬럼이 없어 컬럼별 판매율 순위를 싣지 않았습니다." + (f" 지역 평균 판매율은 {e(avg_s)}입니다." if avg_s else "") + "</p></div>"


def ev_val(evs, suf):
    for x in evs:
        if str(x.get("ref", "")).endswith(suf):
            return x.get("value")


groups = [gq for gq in N["rec"]["groups"] if ev_val(gq["why"].get("ev", []), ".ly_st") is not None]
G2Y = bool(groups)  # 두 해 모두 잘 팔린 조합이 없으면(작은 품목) 모델별 판매율로 고른 추천 묶음을 대신 보여 준다
gsrc = groups if G2Y else N["rec"]["groups"]
gshow = [gq for gq in gsrc if any(M27.get(c, {}).get("img") for c in gq.get("codes", []))][:4]
gt = []
for gq in gshow:
    ev = gq["why"].get("ev", [])
    st, ly, n = ev_val(ev, ".st"), ev_val(ev, ".ly_st"), ev_val(ev, ".n")
    code = next((c for c in gq.get("codes", []) if M27.get(c, {}).get("img")), (gq.get("codes") or [""])[0])
    alts = [M27[c]["img"] for c in gq.get("codes", []) if M27.get(c, {}).get("img")]
    if not G2Y:
        gt.append(tile(M27.get(code, {}).get("img", ""), gq["region"], gq["title"], fx(gq["why"].get("text", "")), info27(code), "g", "w", alts))
        continue
    gt.append(tile(M27.get(code, {}).get("img", ""), f"{gq['region']} · {_SN.sales} {st}% · {_SN.ly} {ly}%", gq["title"],
                   (f"{_SN.sales} 모델 {n}개 · " if n is not None else "") + fx(gq['qty']['text']), info27(code), "g", "w", alts))
s1t = hl(f"{_SN.sales} {IKO} 전체 판매율은 {kpis[0]['value']}였고 두 해 모두 평균보다 잘 팔린 라벨 조합이 {len(groups)}개 있었기 때문에, {_SN.plan}에는 이 조합의 모델 물량부터 늘립니다",
         [f"{len(groups)}개", "이 조합의 모델 물량부터 늘립니다"]) if not (_SN.fw and not cat.get("volume_pct")) else \
      hl(f"{_SN.sales} {IKO} 판매율은 {_SN.sales_week[5:7].lstrip('0')}/{_SN.sales_week[8:].lstrip('0')} 기준 {kpis[0]['value']}였고 두 해 모두 평균보다 잘 팔린 라벨 조합이 {len(groups)}개 있었기 때문에, {_SN.plan}에는 이 조합의 모델을 본발주 우선 후보로 둡니다",
         [f"{len(groups)}개", "본발주 우선 후보로 둡니다"])   # 12/21 FW: 선발주만 있고 옮길 물량이 없으면 "물량부터 늘립니다" 대신
EB1 = f"{_SN.sales} 판매 / 두 해 모두 잘 팔린 라벨 조합 {len(groups)}개"
GH1 = f"두 해 모두 평균보다 잘 팔린 조합 {len(gshow)}개 · 사진은 그 조합의 {_SN.base_ord} 모델"
if _NOPRE and ITEM in ("DV", "PD", "FD", "TS"):   # 12/21 FW DV·PD·FD(·TS): 선발주가 없으면 사진은 RAW 모델
    GH1 = GH1.replace(_SN.base_ord, f"{_SN.base} RAW")
if not G2Y:
    s1t = hl(f"{_SN.sales} {IKO} 전체 판매율은 {kpis[0]['value']}였고 두 해 모두 평균보다 잘 팔린 라벨 조합이 없기 때문에, {_SN.plan} 추천 물량은 모델별 {_SN.sales}·{_SN.ly} 판매율로 정합니다", [f"모델별 {_SN.sales}·{_SN.ly} 판매율로 정합니다"])
    EB1 = f"{_SN.sales} 판매 / 모델별 판매율로 고른 {_SN.plan} 추천 묶음 {len(gsrc)}개"
    GH1 = f"모델별 판매율로 고른 {_SN.plan} 추천 묶음 {len(gshow)}개 · 사진은 그 묶음의 {_SN.base_ord} 모델"
    if not gsrc:  # 추천 묶음도 없는 품목(PQ·TO 등): 인과 문장 대신 사실 한 줄 + 27S 발주 모델 판정 수
        s1t = hl(f"{_SN.sales} {IKO} 전체 판매율은 {kpis[0]['value']}였고, {_SN.sales}·{_SN.ly} 두 해 모두 평균보다 잘 팔린 라벨 조합은 없었습니다", ["라벨 조합은 없었습니다"])
        EB1 = f"{_SN.sales} 판매 / 두 해 모두 잘 팔린 라벨 조합 없음"
        GH1 = f"{_SN.base_ord} 모델 {cat['models_base']}개의 {_SN.sales}·{_SN.ly} 판매율 판정"
        gt = ["<div class=vc>" + "".join(f"<span class=chip>{e(k)} <b>{v}</b></span>" for k, v in C["verdict_count"].items()) + "</div>"]
if _NOPRE and ITEM in ("HD", "MT", "SWT", "TS") and not G2Y and not gsrc:   # 12/21 HD·MT·SWT·TS FW: 선발주가 없으면 판정 대상은 RAW 모델 · 빈 칸 대신 판정 뜻 한 줄(다른 품목 그대로)
    GH1 = f"{_SN.base} RAW 모델 {cat['models_base']}개의 {_SN.sales}·{_SN.ly} 판매율 판정"
    gt = [f"<div style='grid-column:1/-1'>" + "".join(gt) + f"<p class=sm style='margin-top:10px'>{_SN.base} RAW 모델은 {_SN.sales}·{_SN.ly} 두 해 판매율 근거로 늘리거나 뺄 모델이 없어 모두 {_SN.plan}에 유지합니다. {_SN.base_ord}가 없어 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다.</p></div>"]
if _NOPRE and G2Y and ITEM in ("PT", "WP", "SK", "DP"):   # 12/21 PT·WP·SK·DP FW: 묶음은 라이프스타일별이라 묶음 수 ≠ 조합 수 → 조합 수로 세고, 사진은 RAW 모델(다른 품목 그대로)
    _nc = len({(ev_val(g["why"].get("ev", []), ".st"), ev_val(g["why"].get("ev", []), ".ly_st")) for g in groups})
    s1t = hl(f"{_SN.sales}·{_SN.ly} 두 해 모두 평균보다 잘 팔린 라벨 조합이 {_nc}개 있었기 때문에, {_SN.plan}에는 이 조합의 모델을 본발주 우선 후보로 둡니다", [f"{_nc}개", "본발주 우선 후보로 둡니다"])   # 판매율은 바로 아래 KPI 칸에 있어 한 줄로 줄임
    EB1 = f"{_SN.sales} 판매 / 두 해 모두 잘 팔린 라벨 조합 {_nc}개 · 라이프스타일별 추천 묶음 {len(groups)}개"
    GH1 = f"두 해 모두 잘 팔린 조합으로 고른 라이프스타일별 추천 묶음 {len(gshow)}개 · 사진은 그 묶음의 {_SN.base} RAW 모델"
if _NOPRE and not G2Y and ITEM in ("WS", "DR", "TR", "PD", "FD", "DK"):   # 12/21 WS·DR·TR FW: 두 해 높았던 조합도, 27F 선발주도 없으면 물량은 본발주 때 · 순위가 빈 왼쪽 칸은 26F 모델별 판매율 사진으로(다른 품목 그대로)
    s1t = hl(f"{_SN.sales} {IKO} 판매율은 {kpis[0]['value']}였고 두 해 모두 잘 팔린 조합과 {_SN.base_ord}가 없기 때문에, {_SN.plan} 물량은 본발주 때 정합니다",
             ["본발주 때 정합니다"])
    GH1 = GH1.replace(f"{_SN.base_ord} 모델", f"{_SN.base} RAW 모델")
    if "class='bar" not in "".join(rk):
        _ts = (PK.get("internal", {}).get("styles", {}) or {}).get("top_st") or []
        _tt = [tile(s.get("img", ""), f"전체 {s['st']:.1f}%", s.get("prdt_nm", s["part_cd"]),
                    f"{s['part_cd']} · 한국 " + (f"{s['kor_st']}%" if s.get('kor_st') is not None else "판매 없음") + " · 중국 " + (f"{s['chn_st']}%" if s.get('chn_st') is not None else "판매 없음"), {"title": s.get("prdt_nm", s["part_cd"]), "img": s.get("img", ""), "rows": [["품번", s["part_cd"]], [f"{_SN.sales} 판매율(전체)", f"{s['st']:.1f}%"], [f"{_SN.sales} 판매율(한국)", f"{s.get('kor_st')}%"], [f"{_SN.sales} 판매율(중국)", f"{s.get('chn_st')}%"], ["판매·입고", f"{num(s.get('sale') or 0)}pcs · {num(s.get('stor') or 0)}pcs"]]}, "s")
               for s in sorted(_ts, key=lambda s: -(s.get("st") or 0))[:4]]
        if _tt:
            p1a = (f"<div class='proof rkw'><div class=ey>{_SN.sales} 모델별 판매율 (전체·한국·중국) · 라벨값마다 모델이 3개 미만이라 컬럼별 순위 대신 모델을 보여 줍니다"
                   + (f" · {e(avg_s)}" if avg_s else "") + f"</div><div class=g4 style='grid-template-columns:repeat(4,1fr)'>{''.join(_tt)}</div></div>")
if _NOPRE and not G2Y and ITEM == "TR" and gsrc:   # 12/21 TR FW: TR은 두 해 모두 높았던 사양의 RAW 모델 9개(본발주 우선 후보)가 있어 '두 해 잘 팔린 조합이 없다'는 공통 문장이 틀린다 · 묶음 3개면 오른쪽 사진 칸이 넘쳐 앞 2묶음만(다른 품목 그대로)
    s1t = hl(f"{_SN.sales} {IKO} 판매율은 {kpis[0]['value']}였고 {_SN.base_ord}가 없기 때문에, 두 해 모두 잘 팔린 사양의 {_SN.base} RAW 모델 {len(gsrc[0].get('codes') or [])}개를 본발주 우선 후보로 두고 물량은 본발주 때 정합니다",
             ["본발주 우선 후보로 두고 물량은 본발주 때 정합니다"])
    EB1 = f"{_SN.sales} 판매 / 판매율 근거로 나눈 {_SN.base} RAW 모델 묶음 {len(gsrc)}개"
    GH1 = f"{_SN.base} RAW 모델 묶음 {len(gsrc)}개 중 본발주 우선 후보·판단 보류 {min(2, len(gt))}개 · 사진은 그 묶음의 {_SN.base} RAW 모델"
    gt = gt[:2]
    p1a = p1a.replace("라벨값마다 모델이 3개 미만이라 컬럼별 순위 대신 모델을 보여 줍니다", f"{_SN.base_ord}가 없어 컬럼별 순위 대신 판매율 상위 모델을 보여 줍니다")
    kbar = "".join(f"<div><b>{e(k['value'])}</b><span>{e(fx(k['label']).replace(f' {IKO} 시장', ' 시장'))}<br><em class='{k.get('tone','')}'>{e(fx(k.get('sub','')).replace(f'MLB {IKO} ', 'MLB '))}</em></span></div>" for k in kpis[:5])
if _NOPRE and ITEM in ("PD", "FD"):   # 12/21 FW PD·FD: 선발주가 없으면 '권고 물량' KPI는 옛 계획 숫자 → 본발주 때 결정, 첫 KPI가 한국 판매율이면 헤드라인도 '한국'(다른 품목 그대로)
    for _k in kpis:
        if "권고 물량" in _k.get("label", ""):
            _k.update(value="본발주 때 결정", label=f"{_SN.plan} 물량", sub=f"{_SN.base_ord} 없음 · {_SN.chk1} 판매율로 결정", tone="")
    kbar = "".join(f"<div><b>{e(k['value'])}</b><span>{e(fx(k['label']).replace(f' {IKO} 시장', ' 시장'))}<br><em class='{k.get('tone','')}'>{e(fx(k.get('sub','')).replace(f'MLB {IKO} ', 'MLB '))}</em></span></div>" for k in kpis[:5])
    if "한국" in kpis[0].get("label", ""):
        s1t = s1t.replace(f"{IKO} 판매율은", f"{IKO} 한국 판매율은").replace(f"{IKO} 전체 판매율은", f"{IKO} 한국 판매율은")
    if not G2Y and not gsrc:   # 판정 칸: 칩 하나만 있던 빈 칸 → RAW 모델 사진과 판정 뜻 한 줄
        _m6 = C["models27"][:6]
        gt = [f"<div style='grid-column:1/-1'>" + "".join(gt) + f"<div style='display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin-top:8px'>"
              + "".join(tile(m.get("img", ""), m.get("verdict") or "", m.get("name", m["code"]), f"{m['code']} · {m.get('lifestyle', '')} × {m.get('fit', '')}", info27(m["code"]), "s") for m in _m6)
              + f"</div><p class=sm style='margin-top:8px'>{_SN.base} RAW 모델은 {_SN.sales}·{_SN.ly} 판매율 근거로 늘리거나 뺄 모델이 없어 모두 {_SN.plan}에 유지합니다. {_SN.base_ord}가 없어 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다.</p></div>"]
if _NOPRE and ITEM in ("PT", "WP", "SK", "DP") and any(("물량" in _k.get("label", "")) and ("판매량" not in _k.get("label", "")) for _k in kpis):   # 12/21 PT·WP·SK·DP FW: 선발주가 없으면 '27F 전체 물량' KPI는 옛 계획 숫자 → 본발주 때 결정(다른 품목 그대로)
    for _k in kpis:
        if "물량" in _k.get("label", "") and "판매량" not in _k.get("label", ""):
            _k.update(value="본발주 때 결정", label=f"{_SN.plan} 물량", sub=f"{_SN.base_ord} 없음 · {_SN.chk1} 판매율로 결정", tone="")
    kbar = "".join(f"<div><b>{e(k['value'])}</b><span>{e(fx(k['label']).replace(f' {IKO} 시장', ' 시장'))}<br><em class='{k.get('tone','')}'>{e(fx(k.get('sub','')).replace(f'MLB {IKO} ', 'MLB '))}</em></span></div>" for k in kpis[:5])
if _NOPRE and not G2Y and not gsrc and ITEM in ("PT", "WP", "SK", "DP"):   # 12/21 PT·WP·SK·DP FW: 판정 근거가 없는 작은 품목 — 빈 칸 대신 26F 모델 사진(왼쪽)과 RAW 모델 사진(오른쪽)(다른 품목 그대로)
    _n26 = (PK.get("internal", {}).get("summary", {}) or {}).get("n26") or len((PK.get("internal", {}).get("styles", {}) or {}).get("cy_all") or [])
    s1t = hl((f"{_SN.sales} 모델이 {_n26}개뿐이라 판매율 근거가 있는 라벨 조합이 없기 때문에" if _n26 < 10 else f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높거나 낮은 라벨 조합이 없기 때문에")
             + f", {_SN.plan}는 RAW {cat['models_base']}개를 모두 두고 물량은 본발주 때 정합니다",
             ["모두 두고 물량은 본발주 때 정합니다"])
    EB1 = f"{_SN.sales} 판매 / 판매율 근거가 있는 라벨 조합 없음"
    GH1 = f"{_SN.base} RAW 모델 {cat['models_base']}개 (사진 {min(6, len(C['models27']))}개)"
    _ts = (PK.get("internal", {}).get("styles", {}) or {}).get("top_st") or (PK.get("internal", {}).get("styles", {}) or {}).get("cy_all") or []
    _tt = [tile(s_.get("img", ""), f"전체 {s_['st']:.1f}%", s_.get("prdt_nm", s_["part_cd"]),
                f"{s_['part_cd']} · 한국 " + (f"{s_['kor_st']}%" if s_.get('kor_st') is not None else "판매 없음") + " · 중국 " + (f"{s_['chn_st']}%" if s_.get('chn_st') is not None else "판매 없음"),
                {"title": s_.get("prdt_nm", s_["part_cd"]), "img": s_.get("img", ""), "rows": [["품번", s_["part_cd"]]]}, "g", "w", [])
           for s_ in sorted([x for x in _ts if x.get("st") is not None], key=lambda x: -(x.get("st") or 0))[:4]]
    if _tt:
        p1a = (f"<div class='proof rkw'><div class=ey>{_SN.sales} 모델별 판매율 (전체·한국·중국) · 라벨값마다 모델이 3개 미만이라 컬럼별 순위 대신 모델을 보여 줍니다"
               + (f" · {e(avg_s)}" if avg_s else "") + f"</div><div class=g4 style='grid-template-columns:repeat(2,1fr)'>{''.join(_tt)}</div></div>")
    gt = [f"<div style='grid-column:1/-1'><div style='display:grid;grid-template-columns:repeat(3,1fr);gap:6px'>"
          + "".join(tile(m.get("img", ""), m.get("lifestyle") or "", m.get("name", m["code"]), f"{m['code']} · {m.get('lifestyle', '')} × {m.get('fit', '')}", info27(m["code"]), "s") for m in C["models27"][:6])
          + f"</div><p class=sm style='margin-top:6px'>늘리거나 뺄 판매율 근거가 없어 모두 {_SN.plan}에 둡니다. 물량은 {_SN.chk1} 판매율로 정합니다.</p></div>"]
if getattr(_SN, "acc", False) and gsrc:   # 12/22 용품(ACC) 시범: 추천 묶음 = 지역 판매율이 가운데값보다 높은 호조 라벨 조합(칸 계산식) — '두 해 모두 잘 팔린 조합 없음' 문장 대신(의류 그대로)
    _B1 = f"{_SN.base} RAW" if _SN.fw else _SN.base_ord
    s1t = hl(f"{_SN.sales} {IKO} 전체 판매율은 {kpis[0]['value']}였고 지역 판매율이 가운데값보다 높은 호조 라벨 조합이 {len(gsrc)}개 있었기 때문에, {_SN.plan}에는 이 조합의 {_B1} 모델을 확대 후보로 둡니다",
             [f"{len(gsrc)}개", "확대 후보로 둡니다"])
    EB1 = f"{_SN.sales} 판매 / 호조 라벨 조합으로 고른 {_SN.plan} 추천 묶음 {len(gsrc)}개"
    GH1 = f"호조 라벨 조합으로 고른 {_SN.plan} 추천 묶음 {len(gshow)}개 · 사진은 그 묶음의 {_B1} 모델"
P1 = page(1, EB1, s1t,
          f"<div class=kpi>{kbar}</div><div class=c2 style='grid-template-columns:1.05fr 1fr'>{p1a}<div style='display:flex;flex-direction:column;min-height:0'><div class=ey2 style='margin-top:0'>{GH1}</div><div class=g4>{''.join(gt)}</div></div></div>",
          e(A["summary"][1]["text"]) if len(A["summary"]) > 1 else e(A["headline"]), SRC)


# ── 02 27S → 28S 구성 ───────────────────────────────────
def vol_top(get, k=4):
    xs = sorted(((get(c), c) for c in M27 if get(c) > 0), reverse=True)[:k]
    return "".join(tile(M27[c].get("img", ""), "", M27[c].get("name", c), f"{num(v)}pcs", info27(c), "s") for v, c in xs)


def step_label(st):
    mh = st.get("modify_how") or {}
    if st["delta"] == 0 and mh:
        ns = sum(1 for v in mh.values() if v.startswith("사양 변경(판매 근거)"))
        return f"모델 수는 그대로 두고 사양만 바꾸는 모델 {len(mh)}개 — {_SN.sales}·{_SN.ly} 판매 근거로 바꾸는 {ns}개와 DNA 기준으로만 바꾸는 {len(mh) - ns}개"
    return st["label"]


reg = cat.get("regions") or {}


def vcell(x):  # 27S 발주가 0이면 증감률이 없다 → 새로 넣는 물량으로 표기
    v = x.get("volume_pct")
    if v is None:
        return f"<td class='r up'>{'새로 ' + num(x['volume_to']) + 'pcs' if x.get('volume_to') else '0pcs'}</td>"
    return f"<td class='r {'up' if v >= 0 else 'dn'}'>{v:+.1f}%</td>"


def _b27(r, ls=None):  # 27S 발주 물량 = 27S 발주 모델 발주 합(plan_top의 volume_base와 같은 정의) — plan_top에 값이 없는 품목(SWT 등)만 이 합을 쓴다
    o = "ord_kor" if r == "KOR" else "ord_chn"
    return sum((m.get(o) or 0) for m in C["models27"] if ls is None or m.get("lifestyle") == ls)


def reg_vb(r):
    v = (reg.get(r) or {}).get("volume_base")
    return v if v is not None else _b27(r)


def lsr_vb(l, r):
    v = ((l.get("regions") or {}).get(r) or {}).get("volume_base")
    return v if v is not None else _b27(r, l["value"])


def ls_vb(l):
    v = l.get("volume_base")
    return v if v is not None else lsr_vb(l, "KOR") + lsr_vb(l, "CHN")


n_reg27 = {r: sum(1 for m in C["models27"] if (m.get("ord_kor" if r == "KOR" else "ord_chn") or 0) > 0) for r in ("KOR", "CHN")}
asis = "".join(f"<div class=lr><b>{e(l['value'])}</b><span>모델 {l['models_base']}개</span><span>{num(ls_vb(l))}pcs</span></div>" for l in LS)
asis += "".join(f"<div class='lr rg'><b>{RN[r]}</b><span>모델 {n_reg27[r]}개</span><span>{num(reg_vb(r))}pcs</span></div>" for r in ("KOR", "CHN"))
ETC = reg.get("ETC")
if ETC:
    asis += f"<div class='lr rg'><b>{e(ETC.get('name', '기타'))}</b><span></span><span>{num(ETC['volume_base'])}pcs</span></div>"
c_a = (f"<div class=lane3><div class=k>AS-IS · {_SN.base_ord}</div><div class=big><b>{cat['models_base']}</b>개 모델 <small>{num(cat['volume_base'])}pcs</small></div>{asis}"
       f"<div class=ey2>{_SN.base_ord} 물량 상위 모델</div><div class=g4s>{vol_top(lambda c: (M27[c].get('ord_kor') or 0) + (M27[c].get('ord_chn') or 0))}</div></div>")
_stp = A["bridge"]["steps"]
if len(_stp) > 7:  # 단계가 8개 이상이면 가운데 칸이 넘친다 → 변화 없는 단계(+0, 사양 변경 없음)는 뺀다
    _stp = [s for s in _stp if s["delta"] != 0 or s.get("modify_how")]
steps = "".join(f"<div class=st><em class='{'n' if s['delta'] < 0 else 'p'}'>{s['delta']:+d}</em><span>{e(step_label(s))}</span></div>" for s in _stp)
vcs = "".join(f"<span class=chip>{e(k)} <b>{v}</b></span>" for k, v in C["verdict_count"].items())
def _act(r):   # "그래서 Oldmoney 라이프스타일은 …" → 라이프스타일 이름은 앞 칸에 있으니 뒤 문장에서 뺀다
    s = r["action"].removeprefix("그래서 ")
    s2 = _re.sub(r"^" + _re.escape(r["ls"]) + r" 라이프스타일(?:은|는|에는|의|을|를)\s*", "", s) if r["ls"] else s
    return s2[:1].upper() + s2[1:] if s2 else s


LSDIR = ((f"<div class=lsdir><div class=ey2>라이프스타일별 {_SN.plan} 방향</div>" + "".join(f"<p><b>{e(r['ls'])}</b><span>{e(_act(r))}</span></p>" for r in INS['items']) + "</div>") if INS else "")
c_b = (f"<div class='lane3 mid'><div class=k>무엇을 바꾸나</div><div class=steps>{steps}</div>{LSDIR}"
       + (f"<div class=vc><small>{_SN.base_ord} 모델 {cat['models_base']}개의 {_SN.sales}·{_SN.ly} 판매율 판정</small>{vcs}</div>" if not (INS and len(A["bridge"]["steps"]) > 6) else "") + "</div>")
rows = "".join(f"<tr><td><b>{e(l['value'])}</b></td><td class=r>{l['models_base']} → <b>{l['models_to']}</b></td>"
               + "".join(vcell(l["regions"].get(r) or {}) for r in ("KOR", "CHN")) + "</tr>" for l in LS)
res = "".join(f"<div class='lr rg'><b>{RN[r]}</b><span>모델 {reg.get(r, {}).get('models_to', '-')}개</span><span>{num(reg.get(r, {}).get('volume_to', 0))}pcs</span></div>" for r in ("KOR", "CHN"))
if ETC:
    res += f"<div class='lr rg'><b>{e(ETC.get('name', '기타'))}</b><span></span><span>{num(ETC['volume_to'])}pcs</span></div>"
c_c = (f"<div class='lane3 res'><div class=k>RESULT · {_SN.plan} 구성</div><div class=big><b>{cat['models_to']}</b>개 모델 <small>{(_SN.base_ord + ' 없음 · 물량은 본발주 때 결정') if _NOPRE else (num(cat['volume_to']) + 'pcs · ' + _SN.base_ord + ' 대비 ' + format(cat['volume_pct'], '+.1f') + '%')}</small></div>"
       f"<table class=nt><tr><th>라이프스타일</th><th class=r>모델 수</th><th class=r>한국 물량</th><th class=r>중국 물량</th></tr>{rows}</table>{res}"
       + f"<div class=ey2>{_SN.plan} 물량 상위 모델</div><div class=g4s>{vol_top(lambda c: (ROWS.get(c) or {}).get('KOR', 0) + (ROWS.get(c) or {}).get('CHN', 0))}</div></div>")
P2 = page(2, f"{(_SN.base + ' RAW') if _SN.fw else _SN.base_ord} {cat['models_base']}개 → {_SN.plan} {cat['models_to']}개", hl(fx(hd[0]), [f"{cat['models_to']}개로 구성합니다"]),
          f"<div class=flow>{c_a}<i class=ar>›</i>{c_b}<i class=ar>›</i>{c_c}</div>", e(hd[1].lstrip("· ").replace("우리 판매·수주를 보고 ", "MLB 판매·수주를 보고 ")), SRC)

# ── 03 시장 이미지 — 인스타그램 · RED · 경쟁 브랜드 ─────────────────
sns = PK.get("sns") or {}
red = PK.get("red") or {}
brands = ((PK.get("market") or {}).get("competitors") or {}).get("brands") or []
GAPV = {str(g["value"]).lower() for g in G["overall_gaps"]} | {str(x["value"]).lower() for a in G["adds"] for x in a.get("gaps", [])}
FITMAP = {"relaxed": "레귤러", "oversized": "여유(세미오버+)", "slim": "슬림", "bodycon": "슬림"}


def lab(v):
    return " · ".join(v) if isinstance(v, list) else (v or "")


def match(p):
    vals = [str(x).lower() for k in ("design", "fit", "len", "pattern") for x in (p.get(k) or [] if isinstance(p.get(k), list) else [p.get(k)]) if x]
    vals += [FITMAP.get(v, "").lower() for v in vals]
    return sum(1 for v in vals if v and v in GAPV)


ITEMW = {  # 브랜드 사진은 그 품목 상품만: (포함 단어, 제외 단어)
    "TS": (('티셔츠', '반팔', ' 티', 'tee', 't-shirt', 'tshirt', 't shirt'), ('긴팔', '롱 슬리브', '롱슬리브', 'long sleeve', 'long-sleeve', ' ls ', '맨투맨', 'sweat')),
    "MT": (('맨투맨', '스웨트', 'sweat', 'crew', '크루넥'), ('후드', 'hood', 'zip', '집업', 'pant', '팬츠')),
    "HD": (('후드', 'hood', 'hoodie'), ('zip', '집업', 'pant', '팬츠')),
    "TR": (('트레이닝', 'track', '집업', 'zip', 'jacket', '자켓', '재킷', '저지'), ('pant', '팬츠', '바지', 'short', '쇼츠')),
    "PT": (('팬츠', 'pant', '바지', 'jogger', '조거', 'trouser'), ('short', '쇼츠', '반바지', 'skirt', '스커트')),
    "PQ": (('폴로', 'polo', '카라', 'collar', '피케', 'pique', 'piqué', 'rugby', '럭비'), ('long sleeve', 'long-sleeve', '롱 슬리브', '롱슬리브', 'l/s', '긴팔', 'sweatshirt', 'vest', '슬리브리스', 'dress', '원피스')),
    "DR": (('denim', '데님'), ('pant', '팬츠', 'jean', 'skirt', '스커트', 'jacket', '재킷', '자켓', '톱', ' top', '블라우스', '티셔츠', 't-shirt')),
    "TO": (('탑', '톱', ' top', 'tank', '캐미', 'cami', 'sleeveless', '슬리브리스', 'bustier', '뷔스티에', 'halter', '나시', 'bra'), ('pant', '팬츠', 'dress', '원피스', 'jacket', '재킷', 'shirt', '셔츠', 'pullover', 'hood', '후드', 'skirt', '스커트', 'jumpsuit')),
    "OP": (('원피스', 'dress', '드레스', 'one-piece', 'onepiece', ' ops'), ('pant', '팬츠', 'jumpsuit', 'bodysuit', 'skirt', '스커트')),
    "WS": (('셔츠', 'shirt', '남방', 'blouse', '블라우스'), ('t-shirt', 'tshirt', '티셔츠', 'sweat', '스웨트', 'denim', '데님', 'dress', '원피스', 'coat', 'jacket', 'knit', '니트', 'pique', '피케', '폴로', 'polo')),
    "RS": (('반팔 맨투맨', '반팔맨투맨', '반소매 맨투맨', '반소매 스웨트', 'short sleeve sweat'), ('긴팔', 'long sleeve')),
    "SWT": (('니트', '스웨터', '가디건', '카디건', 'knit', 'sweater', 'cardigan', 'pullover'), ('팬츠', 'pant', '스커트', 'skirt', '원피스', 'dress', '머플러', 'muffler', '비니', 'beanie')),
}
ITEMW.update({  # 12/21 하의·아우터 — 빠져 있어 티셔츠 단어로 찾다가 경쟁사 사진 0장(SK 발표본)
    "WP": (('팬츠', 'pant', '바지', 'trouser', 'slacks', '슬랙스', 'cargo', '카고', 'wide', '와이드'), ('short', '쇼츠', '반바지', 'skirt', '스커트', 'denim', '데님', 'jean', '청바지', 'jogger', '조거', 'sweat')),
    "SM": (('short', '쇼츠', '반바지', '하프', 'bermuda', '버뮤다'), ('skirt', '스커트', 'denim', '데님', 'jean', 'sweat', '스웨트', 'knit', '니트', 'swim', '수영')),
    "SP": (('short', '쇼츠', '반바지', '하프', 'bermuda', '버뮤다'), ('skirt', '스커트', 'denim', '데님', 'jean', 'nylon', '나일론', 'woven', '우븐', 'swim', '수영')),
    "DP": (('denim', '데님', 'jean', '진', '청바지'), ('short', '쇼츠', '반바지', 'skirt', '스커트', 'jacket', '재킷', '자켓', 'shirt', '셔츠')),
    "SK": (('skirt', '스커트', '치마', 'skort', '스코트'), ('denim', '데님', 'jean', 'dress', '원피스', 'pant', '팬츠')),
    "DS": (('skirt', '스커트', '치마', 'skort', '스코트'), ('dress', '원피스', 'pant', '팬츠', 'jacket', '재킷')),
    "WJ": (('windbreaker', '바람막이', 'wind', '윈드', 'anorak', '아노락', 'jacket', '재킷', '자켓', 'shell'), ('pant', '팬츠', 'short', '쇼츠', 'denim', '데님', 'knit', '니트', 'padding', '패딩', 'down', '다운')),
    "JP": (('jumper', '점퍼', 'jacket', '재킷', '자켓', 'blouson', '블루종', 'bomber', '봄버', 'varsity', '바시티', 'stadium', '스타디움', 'coach', '코치'), ('pant', '팬츠', 'short', '쇼츠', 'denim', '데님', 'knit', '니트', 'padding', '패딩', 'down', '다운')),
    "DK": (('denim jacket', '데님 재킷', '데님 자켓', '청자켓', 'jean jacket', 'trucker', '트러커'), ('pant', '팬츠', 'jean pant', 'short', '쇼츠', 'skirt', '스커트', 'shirt', '셔츠')),
})
ITEMW.update({  # 12/22 용품 시범 UBC(언스트럭처 볼캡) — 키 추가만
    "UBC": (('cap', '캡', '볼캡', '모자', '帽'), ('beanie', '비니', 'bucket', '버킷', 'visor', '바이저', '썬캡', 'balaclava', '바라클라바', 'earflap', '귀달이', '트루퍼')),
    "SOX": (('socks', 'sock', '양말', '삭스', '袜'), ('tights', '타이츠', '스타킹', 'stocking', 'warmer', '워머', '裤袜')),
    "ETC": (('keyring', 'key ring', 'keychain', '키링', 'charm', '挂件', '钥匙扣', 'sunglass', '선글라스', '墨镜', 'muffler', '머플러', 'scarf', '스카프', 'pouch', '파우치'), ()),
})
ITEMW.update({  # 12/22 용품 모자 SBC·HAT·BNE — 키 추가만
    "SBC": (('cap', '캡', '볼캡', '모자', '帽'), ('beanie', '비니', 'bucket', '버킷', 'visor', '바이저', '썬캡', 'balaclava', '바라클라바', 'earflap', '귀달이', '트루퍼')),
    "HAT": (('hat', '햇', 'bucket', '버킷', 'visor', '바이저', '썬캡', '선캡', 'mesh', '메쉬', '매쉬', 'beanie', '비니', '渔夫帽', '遮阳帽'), ('balaclava', '바라클라바', 'earflap', '귀달이', '트루퍼', 'bag', '가방')),
    "BNE": (('beanie', '비니', 'knit cap', '니트캡', 'watch cap', 'balaclava', '바라클라바', 'earflap', '귀달이', '트루퍼', '毛线帽', '针织帽'), ('bucket', '버킷', 'visor', '바이저', 'muffler', '머플러', 'glove', '장갑', 'bag', '가방')),
})
ITEMW.update({  # 12/22 용품 가방 CRB·HOB·TOB·POU·BGX — 키 추가만
    "CRB": (('cross', '크로스', 'crossbody', 'shoulder', '숄더', 'bag', '백', '가방', '包'), ('backpack', '백팩', 'tote', '토트', 'wallet', '지갑', 'pouch', '파우치', 'cap', '캡', '모자', 'hat')),
    "HOB": (('hobo', '호보', 'shoulder', '숄더', 'bag', '백', '가방', '包'), ('backpack', '백팩', 'wallet', '지갑', 'pouch', '파우치', 'cap', '캡', '모자', 'hat')),
    "TOB": (('tote', '토트', 'bucket bag', '버킷백', '버킷 백', 'shopper', '쇼퍼', 'bag', '백', '가방', '包'), ('backpack', '백팩', 'wallet', '지갑', 'pouch', '파우치', 'cap', '캡', '모자', 'hat', '햇')),
    "POU": (('pouch', '파우치', 'keyring', '키링', 'case', '케이스', '包'), ('backpack', '백팩', 'tote', '토트', 'hat', '햇', 'cap', '캡', '모자', '볼캡', 'beanie', '비니', 'visor', '바이저')),
    "BGX": (('bucket bag', '버킷백', '버킷 백', 'backpack', '백팩', 'bag', '백', '가방', '包'), ('wallet', '지갑', 'pouch', '파우치', 'cap', '캡', '모자', 'hat', '햇')),
})
ITEMW.update({  # 12/22 용품 신발 CHK·RUN·SNK·LNR·SMS — 키 추가만
    "SNK": (('sneaker', '스니커', '운동화', '板鞋', '休闲鞋', '帆布鞋', '德训', '芭蕾', 'mary jane', '메리제인'), ('sandal', '샌들', 'slipper', '슬리퍼', 'boot', '부츠', '靴', 'running', '러닝', '跑鞋', 'chunky', '청키', '老爹', 'sock', '양말', '袜')),
    "CHK": (('chunky', '청키', 'dad shoe', '어글리', '老爹鞋', '厚底', '增高', 'platform', '플랫폼'), ('sandal', '샌들', 'slipper', '슬리퍼', 'boot', '부츠', 'sock', '양말', '袜')),
    "RUN": (('runner', '러너', 'running', '러닝', '跑鞋', '跑步', 'trail', '트레일', 'outdoor', '아웃도어', '户外', '越野', 'run', '런', '페가수스', '줌 플라이', '스트럭처', '듀라모', '아디스타', 'adistar', 'adizero', 'xt-', 'u880'), ('sandal', '샌들', 'slipper', '슬리퍼', 'sock', '양말', '袜', 'cap', '캡', '帽')),
    "LNR": (('sneaker', '스니커', '운동화', 'court', '코트', 'skate', '板鞋', '小白鞋', '休闲鞋', 'liner', '라이너'), ('sandal', '샌들', 'slipper', '슬리퍼', 'boot', '부츠', 'running', '러닝', '跑鞋', 'sock', '양말', '袜')),
    "SMS": (('sandal', '샌들', 'slipper', '슬리퍼', 'slide', '슬라이드', 'mule', '뮬', 'flip', '플립', 'clog', '클로그', '凉鞋', '拖鞋', '洞洞鞋'), ('sock', '양말', '袜', 'sneaker', '스니커', 'boot', '부츠', '运动鞋')),
})
ITEMW.update({  # 12/21 FW 다운·패딩·플리스(DJ 시범과 FW 17개용)
    "DJ": (('down', '다운', 'padding', '패딩', 'puffer', '푸퍼', 'parka', '파카', 'goose', '구스', '덕다운'), ('vest', '베스트', '조끼', 'pant', '팬츠', 'boots', '부츠', 'slipper', '슬리퍼', 'muffler', '머플러', 'glove', '장갑', 'bag', '가방')),
    "DV": (('vest', '베스트', '조끼', 'gilet', '질레'), ('pant', '팬츠', 'boots', '부츠', 'knit', '니트', 'shirt', '셔츠')),
    "PD": (('padding', '패딩', 'puffer', '푸퍼', 'quilted', '퀼팅', 'insulated', '인슐레이션', '웰론'), ('vest', '베스트', '조끼', 'pant', '팬츠', 'boots', '부츠', 'goose', '구스')),
    "FD": (('fleece', '플리스', '후리스', 'boa', '보아', 'sherpa', '셰르파'), ('pant', '팬츠', 'blanket', '담요', 'slipper', '슬리퍼', 'glove', '장갑')),
})
if ITEM not in ITEMW:  # 12/21 없는 품목은 티셔츠 단어로 대신 찾지 않고 멈춘다(말없이 사진 0장이 되는 것을 막음)
    raise SystemExit(f"ne_deck_v7: ITEMW에 {ITEM} 단어가 없습니다 — 품목 상품 이름 단어를 먼저 넣으세요")
TEEW, LONGW = ITEMW[ITEM]


def off_item(p):  # 12/21 게시물 디자인 라벨이 다른 품목(예: 데님 셔츠 덱의 Corset Top)이면 뺀다 — 품목 제외 단어로 거른다
    ds = p.get("design")
    ds = ds if isinstance(ds, list) else [ds]
    return any(w in (" " + str(d)).lower() for d in ds if d for w in LONGW)


ig, seen_u = [], set()
for p in sorted(sns.get("top_posts") or [], key=lambda x: (-match(x), x.get("date", "")), reverse=False):
    pass
cand = sorted(sns.get("top_posts") or [], key=lambda x: (match(x), x.get("date", "")), reverse=True)
_igp = V3 / "scripts/ne_assets/ig_pick.json"   # 12/21 사람이 사진을 보고 고른 게시물이 있으면 그것을 쓴다(상품이 안 보이는 사진 제외)
if _igp.exists() and STEM in json.loads(_igp.read_text(encoding="utf-8")):
    cand = json.loads(_igp.read_text(encoding="utf-8"))[STEM]["posts"]
IG_PICKED = _igp.exists() and STEM in json.loads(_igp.read_text(encoding="utf-8"))
IG_HEAD = (f"{josa(IKO, '이', '가')} 잘 보이는 게시물" if _igp.exists() and STEM in json.loads(_igp.read_text(encoding="utf-8")) else "시장 차이 라벨과 맞는 게시물")
for p in cand:
    if p.get("user") in seen_u or not p.get("media") or (off_item(p) and not IG_PICKED):  # 사람이 고른 게시물(ig_pick)은 그대로
        continue
    seen_u.add(p.get("user"))
    ig.append(p)
    if len(ig) >= 6:
        break
if _SN.fw and ITEM in ("PT", "WP", "SK", "DP") and len(ig) < 6:   # 12/21 PT·WP·SK·DP FW: 팩 게시물의 계정이 2~3개뿐이면 빈칸이 남음 → 같은 계정의 다른 게시물로 채운다(다른 품목 그대로)
    for p in cand:
        if len(ig) >= 6:
            break
        if p in ig or not p.get("media") or (off_item(p) and not IG_PICKED) or not p.get("design"):
            continue
        ig.append(p)
ig_t = "".join(tile(p.get("media", ""), "Instagram", lab(p.get("design")) or f"{IKO} 착장", (f"핏 {lab(p.get('fit'))} · " if _SN.acc_group != "SHOES" and not _BAGI else "") + p.get('date', ''),
                    {"title": f"Instagram · {p.get('user','')}", "img": p.get("media", ""), "link": p.get("link", ""),
                     "rows": [["날짜", p.get("date", "")], ["반응(좋아요+댓글)", num(p.get("eng") or 0)], ["디자인", lab(p.get("design"))]] + ([] if _BAGI else [["핏", lab(p.get("fit"))]]) + [ ["컬러", lab(p.get("color"))]]}, "m", "ig")
               for p in ig)
rd, seen_r = [], set()
for p in sorted(red.get("images") or [], key=lambda x: (match(x), x.get("date", "")), reverse=True):
    au = p.get("url", "")
    if au in seen_r or not p.get("img") or off_item(p):
        continue
    seen_r.add(au)
    rd.append(p)
    if len(rd) >= 6:
        break
RED_N = len([x for x in red.get("images") or [] if x.get("img")])
rd_t = "".join(tile(p.get("img", ""), "RED", p.get("design", ""), p.get("label", "").replace("RED · ", ""),
                    {"title": p.get("label", "RED"), "img": p.get("img", ""), "link": p.get("url", ""),
                     "rows": [["날짜", p.get("date", "")], ["반응", num(p.get("eng") or 0)], ["디자인", p.get("design", "")]]}, "m", "rd")
               for p in rd)


def sample(b):
    ss = [x for x in b.get('samples') or [] if x.get('img')]
    nm = lambda x: (' ' + str(x.get('name', ''))).lower()
    return next((x for x in ss if any(w in nm(x) for w in TEEW) and not any(w in nm(x) for w in LONGW)), None)


for b in brands:
    b['_s'] = sample(b)
seen_l, br_pick = set(), []
for b in sorted(brands, key=lambda x: -(x.get("products") or 0)):
    if b["lifestyle"] in seen_l or not b.get("_s"):
        continue
    seen_l.add(b["lifestyle"])
    br_pick.append(b)
for b in sorted(brands, key=lambda x: -(x.get("products") or 0)):
    if len(br_pick) >= 6:
        break
    if b not in br_pick and b.get("_s"):
        br_pick.append(b)
br_t = "".join(tile(b["_s"].get("img", ""), b["brand"], b["_s"].get("name", ""), f"{b['lifestyle']} · 수집 상품 {num(b.get('products') or 0)}개",
                    {"title": f"{b['brand']} · {b['_s'].get('name','')}", "img": b["_s"].get("img", ""), "link": b["_s"].get("url", ""),
                     "rows": [["브랜드", b["brand"]], ["경쟁사 라이프스타일", b["lifestyle"]], ["수집 상품 수", f"{num(b.get('products') or 0)}개"],
                              ["가격", f"{num(b['_s'].get('price') or 0)} {b['_s'].get('ccy','')}"]]}, "m", "br")
               for b in br_pick[:6])

if not br_t:  # 12/21 경쟁 브랜드 수집 자료가 0건이면(RS) 보고서와 같은 시장 인용 상품(무신사·티몰) 사진을 쓴다
    _mi = [x for x in (PK.get("market_items") or {}).values() if x.get("img") and x.get("src") in ("무신사", "티몰")][:6]
    br_t = "".join(tile(x["img"], x.get("brand") or x["src"], x.get("name", ""), f"{x['src']} 인용 상품",
                        {"title": f"{x.get('brand','')} · {x.get('name','')}", "img": x["img"], "link": x.get("url", ""),
                         "rows": [["출처", x["src"]], ["브랜드", x.get("brand", "")], ["가격", f"{num(x.get('price') or 0)}"]]}, "m", "br") for x in _mi)

BRH = f"경쟁 브랜드 {len(brands)}곳 · 라이프스타일별 대표 상품" if brands else "경쟁 브랜드 수집 자료 없음 · 보고서에 인용한 무신사·티몰 상품"

def glab(g):
    ak = AX.get(g["axis"], g["axis"])
    return f"{g['value']} {ak}"


OG = sorted(G["overall_gaps"], key=lambda g: -g["gap"])
ADDED = [g for g in OG if "붙임" in g["result"]]
SKIP = [g for g in OG if "붙임" not in g["result"]]
SIG_ONLY = []
if _SN.acc_group == "SHOES":   # 12/22 신발: 라이프스타일 시장 추가 모델 사양에 들어간 라벨만 '넣습니다', 나머지는 두 출처 기준을 넘지 않은 신호(신발 담당)
    _specs = {(k, v) for a in G.get("adds") or [] for k, v in (a.get("spec") or {}).items()}
    SIG_ONLY = [g for g in ADDED if (g["axis"], g["value"]) not in _specs]
    ADDED = [g for g in ADDED if (g["axis"], g["value"]) in _specs]


def chan_bars(src, name):
    h = ""
    # 12/21 막대는 4개까지(28S 추가 라벨 먼저) — 많으면 위 사진 칸이 눌려 높이 0이 됐다(SK 발표본 RED)
    gs = [g for g in OG if g["mkt"].get(src) is not None and g["mkt"][src] > g["mlb28"]]
    gs.sort(key=lambda g: ("붙임" not in g["result"], -g["gap"]))
    more = len(gs) - 4
    for g in gs[:4]:
        v = g["mkt"].get(src)
        ok = "붙임" in g["result"]
        if _NOPRE and ITEM in ("PD", "FD") and not G.get("adds") and G.get("adds_dropped"):   # 12/21 FW PD·FD: 시장 계산 모델을 RAW 중복으로 뺐으면 '추가' 표시도 끈다
            ok = False
        if _SN.acc_group == "SHOES":   # 12/22 신발: 실제 시장 추가 사양 라벨만 '추가' 표시
            ok = any(g is x for x in ADDED)
        if (_SN.item in ("SBC", "HAT", "BNE") or _BAGI) and not G.get("adds"):   # 12/22 모자: 참고할 MLB 모델이 없어 시장 추가 모델이 0개면 '추가' 대신 '후보'
            ok = False
        _off = "후보" if ((_SN.item in ("SBC", "HAT", "BNE") or _BAGI) and not G.get("adds") and "붙임" in g["result"]) else "추가 안 함"
        h += (f"<div class=cb><div class=cbh>{e(glab(g))}<em class='vd {'on' if ok else ''}'>{f'{_SN.plan} 추가' if ok else _off}</em></div>"
              + bar(name, v, 100, f"{v:.1f}%", "mk") + bar(f"MLB {_SN.plan}", g["mlb28"], 100, f"{g['mlb28']:.1f}%", "own") + "</div>")
    if more > 0:
        h += f"<p class=sm>이 밖에 MLB {_SN.plan}보다 많은 라벨 {more}개는 아래 '그래서'에 적었습니다.</p>"
    if src == "인스타" and any(g["axis"] == "fit" for g in OG) and not any(g["axis"] == "fit" and "인스타" in g["mkt"] for g in OG):
        h += "<p class=sm>인스타 게시물에는 레귤러 핏 라벨이 거의 붙지 않아 핏 비교에서 뺐습니다.</p>"
    return h


n_ig = num(sns.get("season_posts") or sns.get("posts") or 0)
NOMKT = not (ig or rd or br_pick or OG)   # 시장 자료가 하나도 없는 품목(RS 등)
_nb = lambda: f"<p class=sm>MLB {_SN.plan}보다 시장 비중이 10%p 이상 높은 라벨이 없습니다.</p>"
_cb = {k: chan_bars(k, k) for k in ("인스타", "RED", "경쟁사")}
cols3 = (f"<div class=ch><div class=chh><b class=ig>Instagram</b><span>{_SN.sales} 시즌 게시물 {n_ig}건 중 {IG_HEAD}</span></div><div class=g3m>{ig_t or '<p class=nored>' + e(f'{_SN.sales} 시즌 인스타그램 {IKO} 게시물 사진이 없습니다.') + '</p>'}</div>"
         f"<div class=chp><div class=ey>MLB {_SN.plan}보다 많은 라벨 · 인스타 게시물 비중</div>{_cb['인스타'] or _nb()}</div></div>"
         f"<div class=ch><div class=chh><b class=rd>RED</b><span>샤오홍슈 {_SN.sales} 착장 게시물</span></div>"
         + (f"<div class=g3m>{rd_t}</div>" if RED_N >= 3 else f"<div class=g3m>{rd_t}<p class=nored>RED(샤오홍슈) {_SN.sales} {e(IKO)} 착장 게시물은 사진 사본이 {RED_N}장뿐입니다.{' 게시물 라벨 비중은 아래 막대로 보여 드립니다.' if _cb['RED'] else ''}</p></div>")
         + f"<div class=chp><div class=ey>MLB {_SN.plan}보다 많은 라벨 · RED 게시물 비중</div>{_cb['RED'] or _nb()}</div></div>"
         f"<div class=ch><div class=chh><b class=br>Brand</b><span>{BRH}</span></div><div class=g3m>{br_t or '<p class=nored>' + e(f'경쟁 브랜드 수집 상품 가운데 {IKO} 사진이 없습니다.') + '</p>'}</div>"
         f"<div class=chp><div class=ey>MLB {_SN.plan}보다 많은 라벨 · 경쟁사 상품 비중</div>{_cb['경쟁사'] or _nb()}</div></div>")
if ADDED:
    lab_add = "·".join(glab(g) for g in ADDED)
    s3t = f"인스타그램·RED·경쟁 브랜드에 많은 {josa(lab_add, '이', '가')} MLB {_SN.plan} 기본 구성에는 적기 때문에, {_SN.plan}에는 이 라벨을 시장 추가 모델에 넣습니다"
else:  # 전체 비교에서는 추가할 라벨이 없고, 라이프스타일 안에서만 시장이 더 많은 라벨이 있을 때
    _al = []
    for a in G["adds"]:
        gm = max(a.get("gaps") or [{}], key=lambda x: x.get("gap") or 0)
        if gm.get("value") and glab(gm) not in _al:
            _al.append(glab(gm))
    lab_add = "·".join(_al)
    s3t = f"전체로는 MLB {_SN.plan} 비중이 시장보다 낮은 라벨이 없지만 라이프스타일 안에서는 {josa(lab_add, '이', '가')} 시장보다 적기 때문에, {_SN.plan}에는 이 라벨을 시장 추가 모델에 넣습니다"
_key3 = f"세 출처 중 둘 이상에서 시장 비중이 10% 이상이고 MLB {_SN.plan} 비중보다 10%p 이상 높은 라벨은 {len(OG)}개입니다."
if ADDED:
    _key3 += f" {_SN.plan}에는 그중 {josa(', '.join(glab(g) for g in ADDED), '을', '를')} 라이프스타일별 시장 추가 모델에 넣습니다."
for g in SKIP:
    _key3 += f" {josa(glab(g), '은', '는')} 라이프스타일 안에서 보면 MLB에 이미 시장만큼 있어 추가하지 않습니다."
if SIG_ONLY:   # 12/22 신발
    _key3 += f" {josa(', '.join(glab(g) for g in SIG_ONLY), '은', '는')} 라이프스타일 안에서는 두 출처 기준을 넘지 않아 신호로만 둡니다."
if not ADDED and lab_add:
    _key3 += f" 시장 추가 모델 {sum(a['n'] for a in G['adds'])}개는 라이프스타일 안에서 시장보다 적은 {josa(lab_add, '으로', '로')} 정했습니다."
H3 = ["이 라벨을 시장 추가 모델에 넣습니다"]
if not ADDED and not lab_add:  # 시장보다 적은 라벨이 전체에도 라이프스타일 안에도 없을 때 → 시장 추가 모델 없음
    if NOMKT:
        s3t = f"{_SN.sales} 인스타그램 게시물·RED 게시물·경쟁 브랜드 상품 자료가 모두 없어 시장 라벨 비중을 비교할 수 없기 때문에, {_SN.plan}에는 시장 추가 모델을 두지 않습니다"
        _key3 = f"인스타그램 게시물 사진, RED 게시물 사진, 경쟁 브랜드 수집 상품이 모두 없어 시장 라벨 비중을 비교하지 않았습니다. {_SN.plan} 구성은 자사 {_SN.sales}·{_SN.ly} 판매율로만 정했습니다."
    else:
        s3t = f"인스타그램·RED·경쟁 브랜드에서 시장 비중이 MLB {_SN.plan}보다 10%p 이상 높은 라벨이 없기 때문에, {_SN.plan}에는 시장 추가 모델을 두지 않습니다"
    H3 = [f"{_SN.plan}에는 시장 추가 모델을 두지 않습니다"]
if _NOPRE and ITEM in ("PD", "FD") and not G.get("adds") and G.get("adds_dropped"):   # 12/21 FW PD·FD: 시장 계산이 낸 모델이 27F RAW와 같은 사양이라 뺐으면 '넣습니다' 대신 '두지 않습니다'(다른 품목 그대로)
    s3t = f"인스타그램·RED·경쟁 브랜드에 많은 {josa(lab_add, '이', '가')} MLB {_SN.plan} 기본 구성에는 적지만, 같은 사양의 {_SN.base} RAW 모델이 이미 있기 때문에 {_SN.plan}에는 시장 추가 모델을 두지 않습니다"
    H3 = [f"{_SN.plan}에는 시장 추가 모델을 두지 않습니다"]
    _key3 = _re.sub(r" \S+에는 그중 .*?시장 추가 모델에 넣습니다\.", "", _key3) + f" 시장 계산이 낸 모델은 {_SN.base} RAW에 같은 사양이 이미 있어 더하지 않았습니다."
if _SN.acc_group == "SHOES" and SIG_ONLY and not ADDED and not G.get("adds"):   # 12/22 신발: 전체로는 시장이 많지만 라이프스타일 안에서 기준을 넘지 않은 라벨만 있을 때
    _sl = "·".join(glab(g) for g in SIG_ONLY)
    s3t = f"인스타그램·RED·경쟁 브랜드에 많은 {josa(_sl, '이', '가')} 라이프스타일 안에서는 두 출처 기준을 넘지 않기 때문에, {_SN.plan}에는 시장 추가 모델을 두지 않고 신호로만 둡니다"
    H3 = [f"{_SN.plan}에는 시장 추가 모델을 두지 않고 신호로만 둡니다"]
if (_SN.item in ("SBC", "HAT", "BNE") or _BAGI) and ADDED and not G.get("adds"):   # 12/22 모자: 두 출처 기준을 넘었지만 참고할 MLB 모델이 없어 시장 추가 모델 0개(HAT_28S braided straw·Cloche Hat)
    _la = "·".join(glab(g) for g in ADDED)
    s3t = f"인스타그램·RED·경쟁 브랜드에 많은 {josa(_la, '이', '가')} MLB {_SN.plan} 기본 구성에는 적지만 참고할 MLB 모델이 없기 때문에, {_SN.plan}에는 이 라벨을 물량 없이 후보로만 둡니다"
    H3 = ["물량 없이 후보로만 둡니다"]
    _key3 = (f"세 출처 중 둘 이상에서 시장 비중이 10% 이상이고 MLB {_SN.plan} 비중보다 10%p 이상 높은 라벨은 {len(OG)}개입니다. "
             f"{josa(_la, '은', '는')} {_SN.sales}·{_SN.base} 발주에 같은 사양의 MLB 모델이 없어 시험 상한을 계산할 수 없으므로, 시장 추가 모델로 두지 않고 PART 05 결정에 후보로 올립니다.")
P3 = page(3, "시장 / Instagram · RED · 경쟁 브랜드", hl(s3t, H3),
    f"<div class=c3>{cols3}</div>", e(_key3), SRC)

# ── 04 시장 추가 모델 ───────────────────────────────────
BY_LS = {}
for b in sorted(brands, key=lambda x: -(x.get("products") or 0)):
    BY_LS.setdefault(b["lifestyle"], []).append(b)
cards, used_b = [], set()
ig_all = sorted(sns.get("top_posts") or [], key=lambda x: x.get("date", ""), reverse=True)
red_all = sorted(red.get("images") or [], key=lambda x: x.get("date", ""), reverse=True)
used_img = {p.get("media") for p in ig} | {p.get("img") for p in rd}
import urllib.request as _ur


def _cad(code):
    if not code:
        return ""
    u = f"https://op-milkyway-pub-s3.s3.ap-northeast-2.amazonaws.com/interstellar/cad_img/M/{_SN.sales}/{code}.jpg"
    try:
        return u if _ur.urlopen(_ur.Request(u, method="HEAD"), timeout=8).status == 200 else ""
    except Exception:
        return ""


_HCP = {}
if _SN.item in ("SBC", "HAT", "BNE"):   # 12/22 모자: 4쪽 카드 사진 = 그 라벨이 나온 출처(경쟁사 VLM 라벨·인스타·RED)에서 라벨이 맞고 상품이 보이는 것을 사람이 보고 고른 목록
    try:
        _HCP = json.loads((V3 / "scripts/ne_assets/hat_card_photos.json").read_text(encoding="utf-8")).get(STEM) or {}
    except Exception:
        _HCP = {}
if _SN.acc_group == "SHOES":   # 12/22 신발: 4쪽 경쟁사 사진 = VLM 라벨(Low-top Sneaker·mesh 등)이 맞고 신발이 크게 보이는 상품 컷을 고른 목록(없는 카드는 그대로)
    try:
        _HCP = json.loads((V3 / "scripts/ne_assets/shoe_card_photos.json").read_text(encoding="utf-8")).get(STEM) or {}
    except Exception:
        _HCP = {}


def _hcp_tiles(key, n):
    _ph = ((_HCP.get(key) or {}).get("photos") or [])[:n]
    return "".join(tile(p["img"], f"{p['src']} · {p['who']}", "", "", {"title": f"{p['src']} · {p['who']}" + (f" · {p['name']}" if p.get("name") else ""), "img": p["img"], "link": p.get("url", ""),
                                                                      "rows": [["출처", p["src"]], ["브랜드·계정", str(p["who"])]] + ([["상품명", p["name"]]] if p.get("name") else [])}, "b", "c") for p in _ph)


for ad in G["adds"]:
    ref = ad.get("ref") or {}
    tr = ad.get("trial") or {}
    spec = " · ".join(str(v) for v in (ad.get("spec") or {}).values())
    gm = max(ad["gaps"], key=lambda x: x["gap"]) if ad.get("gaps") else None
    cl = next((x["comp_lifestyle"].split("#")[0] for x in ad.get("gaps", []) if x.get("comp_lifestyle") and x["comp_lifestyle"] != "(전체)"), "")
    bs = [(b, b["_s"]) for b in BY_LS.get(cl, []) if b.get("_s") and b["brand"] not in used_b][:2]
    used_b |= {b["brand"] for b, _ in bs}
    if len(bs) < 2:  # 같은 라이프스타일 브랜드에 반팔 티 사진이 모자라면, 묶음 라벨(레터링·로고)과 닮은 다른 브랜드 반팔 티로 채운다
        kw = ("script", "letter", "logo", "로고", "레터")
        rest = [b for b in sorted(brands, key=lambda x: -(x.get("products") or 0)) if b.get("_s") and b["brand"] not in used_b]
        rest.sort(key=lambda b: not any(k in str(b["_s"].get("name", "")).lower() for k in kw))
        for b in rest[:2 - len(bs)]:
            bs.append((b, b["_s"]))
            used_b.add(b["brand"])
    if _SN.item in ("SBC", "HAT", "BNE"):   # 12/22 모자: 시장 추가 카드의 경쟁사 사진은 그 사양(canvas·Five-panel Cap 등)이 상품명에 있는 상품만(없으면 사진 없이)
        for b, _ in bs:
            used_b.discard(b["brand"])
        _hk = {"canvas": ("canvas", "캔버스"), "Five-panel Cap": ("camp", "캠프", "5패널", "5 패널", "five", "5-panel", "파이브"),
               "Uncuffed Beanie": ("언커프", "노 커프", "노커프", "노립", "uncuff", "no cuff", "no-cuff")}
        _kws = [k for v in (ad.get("spec") or {}).values() for k in _hk.get(v, (str(v).lower(),))]
        _cand = []
        for b in sorted(brands, key=lambda x: (x.get("lifestyle") != cl, -(x.get("products") or 0))):
            for _s0 in b.get("samples") or []:
                if _s0.get("img") and b["brand"] not in used_b and b["brand"] not in {x[0]["brand"] for x in _cand} and any(k in str(_s0.get("name", "")).lower() for k in _kws):
                    _cand.append((b, _s0))
        bs = _cand[:2]
        used_b |= {b["brand"] for b, _ in bs}
    if _BAGI and _SN.item in ITEMW:   # 12/22 가방 담당: 경쟁사 사진은 품목 단어가 상품명에 든 상품만(없으면 사진 없이)
        for b, _ in bs:
            used_b.discard(b["brand"])
        _inc, _exc = ITEMW[_SN.item]
        _ok = lambda nm: any(k in nm for k in _inc) and not any(k in nm for k in _exc)
        _cand = []
        for b in sorted(brands, key=lambda x: (x.get("lifestyle") != cl, -(x.get("products") or 0))):
            for _s0 in b.get("samples") or []:
                if _s0.get("img") and b["brand"] not in used_b and b["brand"] not in {x[0]["brand"] for x in _cand} and _ok(str(_s0.get("name", "")).lower()):
                    _cand.append((b, _s0))
        bs = _cand[:2]
        used_b |= {b["brand"] for b, _ in bs}
    if _SN.item == "ETC":   # 12/22 기타 ACC: 시장 추가 카드의 경쟁사 사진은 그 디자인(Headband·Bag Charm 등) 단어가 상품명에 든 상품 사진만(착용 후기 사진 /reviews/ 제외)(없으면 사진 없이, 다른 품목 그대로)
        for b, _ in bs:
            used_b.discard(b["brand"])
        _EK = {"Headband": ("headband", "hair band", "hairband", "헤어밴드", "헤드밴드", "发箍"), "Bag Charm": ("keyring", "key ring", "keychain", "키링", "charm", "挂件"),
               "Claw Clip": ("claw", "집게", "抓夹"), "Barrette": ("barrette", "바레트", "핀"), "Hair Tie": ("hair tie", "헤어끈", "发圈"), "Scrunchie": ("scrunchie", "스크런치")}
        _kws = [k for v in (ad.get("spec") or {}).values() for k in _EK.get(v, (str(v).lower(),))]
        _cand = []
        for b in sorted(brands, key=lambda x: (x.get("lifestyle") != cl, -(x.get("products") or 0))):
            for _s0 in b.get("samples") or []:
                if _s0.get("img") and b["brand"] not in used_b and b["brand"] not in {x[0]["brand"] for x in _cand} and "/reviews/" not in str(_s0.get("img", "")) and any(k in str(_s0.get("name", "")).lower() for k in _kws):
                    _cand.append((b, _s0))
        bs = _cand[:2]
        used_b |= {b["brand"] for b, _ in bs}
    fill = []
    if _SN.item in ("SBC", "HAT", "BNE") and not bs:   # 12/22 모자: 그 사양 상품명이 든 경쟁사 사진이 없으면 다른 상품 사진 대신 안내 한 줄
        fill = [f"<div class=adn style='display:flex;align-items:center;justify-content:center;padding:12px;font-size:12px;color:#667;background:#f3f5f8;border-radius:8px;text-align:center'>수집한 경쟁사 사진 가운데 상품명에 {e(spec)}가 드러난 상품이 없어 사진을 붙이지 않았습니다</div>"]
    btiles = "".join(fill) + "".join(tile(s.get("img", ""), f"경쟁사 · {b['brand']}", "", "", {"title": f"{b['brand']} · {s.get('name','')}", "img": s.get("img", ""), "link": s.get("url", ""),
                                                                           "rows": [["브랜드", b["brand"]], ["경쟁사 라이프스타일", b["lifestyle"]], ["상품명", s.get("name", "")]]}, "b", "c") for b, s in bs)
    if _HCP:
        _k = next((f"{ax}:{v}|{x['comp_lifestyle'].split('#')[0]}" for ax, v in (ad.get("spec") or {}).items() for x in ad.get("gaps", []) if x.get("comp_lifestyle")), "")
        if _k in _HCP:
            btiles = _hcp_tiles(_k, 2)
    _ri = (ref.get("img", "") or _cad(ref.get("part", ""))) if _SN.item in ("SBC", "HAT", "BNE") else (_cad(ref.get("part", "")) or ref.get("img", ""))  # 12/22 모자: 도식(CAD)이 확대된 선 그림이라 쇼핑몰 썸네일 먼저 · 12/21 쇼핑몰 썸네일이 코디 컷(WP 팬츠 자리에 야구 점퍼)인 경우가 있어 상품 도식 먼저
    rtile = tile(_ri, f"MLB {_SN.sales} 참고 모델", "", "", {"title": f"{ref.get('part','')} {ref.get('name','')}", "img": _ri,
                                                             "rows": [["품번", ref.get("part", "")], [f"{_SN.sales} 판매율", f"{ref.get('st','-')}%"], [f"{_SN.sales} 판매", f"{num(ref.get('sale') or 0)}pcs"], [AX["fit"], ref.get("fit", "")]]}, "b", "w")
    if _SN.item == "ETC" and not ref.get("part"):   # 12/22 기타 ACC: 같은 디자인의 MLB 참고 모델이 없으면 사진 대신 한 줄(다른 품목 그대로)
        rtile = "<div class='note' style='align-self:center;padding:12px'>참고할 MLB 모델 없음</div>"
    trial = " · ".join(f"{RN[r]} {num(tr[r]['total'])}pcs" for r in ("KOR", "CHN") if r in tr)
    gl = f"{AX.get(gm['axis'], gm['axis'])} {gm['value']} — 시장 {gm['mkt']:.1f}% · MLB {_SN.plan} {gm['mlb28']:.1f}%" if gm else ""
    cards.append(f"<div class=ad><div class=adh><b>{e(ad['lifestyle'])} × {e(ad['fit'])}</b><em>+{ad['n']}개</em></div><div class=ads>{e(spec)}</div>"
                 f"<div class=adi>{btiles}{rtile}</div><div class=adg>{e(gl)}</div><div class=adq>시험 물량 <b>{e(trial)}</b></div></div>")
_BAGCSS = ("<style>.adbag:not(.adw) .adi{grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr}.adbag:not(.adw) .adi>:last-child{grid-column:1/-1}"
           ".adbag .tl .ph{background:#fff}.adbag .tl .ph img,.adbag .tl.b .ph img{object-fit:contain;object-position:50% 50%}</style>")   # 12/22 가방 담당
n_add = sum(a["n"] for a in G["adds"])
import re as _re
LTW = (_re.search(r"(\d+)주", G.get("lead_note") or "") or [None, None])[1]
ADW = ' adw' if len(cards) <= 2 else ''
if _BAGI:   # 12/22 가방 담당: 카드 3개면 사진을 위 2장·아래 1장으로, 사진은 잘리지 않게 contain(가방만)
    ADW += " adbag"
P4 = page(4, f"시장 추가 모델 {n_add}개 / 경쟁 브랜드 상품과 MLB {_SN.sales} 참고 모델", hl(
    f"라이프스타일마다 시장 비중이 MLB 비중보다 크게 높은 라벨이 있기 때문에, {_SN.plan}에는 그 라벨로 시장 추가 모델 {n_add}개를 시험 물량만큼 더하고 팔리면 리오더합니다",
    [f"시장 추가 모델 {n_add}개"]),
    (_BAGCSS if _BAGI else "") + f"<div class='ads5{ADW}' style='grid-template-columns:repeat({len(cards)},1fr)'>{''.join(cards)}</div><div class=note>시험 물량은 가장 가까운 MLB {_SN.sales} 모델의 주간 판매량에 리드타임 주수를 곱한 값입니다. {(e(f'{IKO} 리드타임 {LTW}주로 계산했습니다.') if (_SN.acc_group in ('SHOES', 'BAG') or _SN.item in ('SBC', 'HAT', 'BNE')) else e(f'{IKO} 리드타임은 확인이 필요해 지금은 {LTW}주로 계산했습니다.')) if LTW else e(G.get('lead_note', ''))}</div>",
    e(hd[2].lstrip("· ")), SRC)
if not cards:  # 시장 추가 모델이 없는 품목: 빈 카드 판 대신 이유 한 줄
    P4 = page(4, "시장 추가 모델 0개", hl(
        ("시장 자료가 없어 MLB보다 시장 비중이 높은 라벨을 찾을 수 없기 때문에" if NOMKT else "라이프스타일 안에서도 시장 비중이 MLB 비중보다 크게 높은 라벨이 없기 때문에") + f", {_SN.plan}에는 시장 추가 모델과 시험 물량을 두지 않습니다",
        ["시장 추가 모델과 시험 물량을 두지 않습니다"]),
        f"<div class=note>{_SN.plan} 시장 추가 모델은 0개입니다. {_SN.plan} 모델 {cat['models_to']}개는 모두 {_SN.base_ord} 모델이고, 물량은 {_SN.base_ord}와 {_SN.sales}·{_SN.ly} 판매율 판정으로 정했습니다.</div>",
        e(HD(2) or _key3), SRC)

if not cards and getattr(_SN, "acc", False) and G.get("acc_signal"):   # 12/22 용품(ACC) 시범: 시장 추가(두 출처)가 없고 경쟁사 한 출처 신호만 있으면 신호 카드(경쟁사 상품 사진 · MLB 참고 모델 · 시험 상한)로(의류 그대로)
    _KW = {"nylon_shell": ("nylon", "나일론"), "Five-panel Cap": ("camp", "캠프", "5패널", "five", "5-panel", "파이브")}
    _VK = {"nylon_shell": "나일론 소재", "Five-panel Cap": "Five-panel Cap"}
    _sc = []
    for _g in G["acc_signal"]:
        _kw = _KW.get(_g["value"], (str(_g["value"]).lower(),))
        _pool, _seen, _more = [], set(), []
        for _b in sorted(brands, key=lambda x: -float(x.get("products") or 0)):
            for _s in _b.get("samples") or []:
                if _s.get("img") and any(k in str(_s.get("name", "")).lower() for k in _kw):
                    if _b["brand"] not in _seen:
                        _pool.append((_b, _s)); _seen.add(_b["brand"])
                    elif _s.get("img") not in {x[1].get("img") for x in _pool + _more}:
                        _more.append((_b, _s))
        _ncomp = 2 if _g.get("ref") else 3   # 참고할 MLB 모델이 없으면 경쟁사 상품 3장(같은 브랜드 다른 상품으로 채움)
        _pool = (_pool + _more)[:_ncomp]
        _bt = "".join(tile(_s.get("img", ""), f"경쟁사 · {_b['brand']}", "", "", {"title": f"{_b['brand']} · {_s.get('name','')}", "img": _s.get("img", ""), "link": _s.get("url", ""),
                                                                               "rows": [["브랜드", _b["brand"]], ["상품명", _s.get("name", "")]]}, "b", "c") for _b, _s in _pool)
        if _HCP and f"{_g['axis']}:{_g['value']}" in _HCP:   # 12/22 모자: 신호가 나온 출처의 라벨 맞은 사진
            _bt = _hcp_tiles(f"{_g['axis']}:{_g['value']}", _ncomp)
        _rf = _g.get("ref") or {}
        _ri = (_rf.get("img", "") or _cad(_rf.get("part", ""))) if _rf else ""   # 용품 도식(CAD)은 확대된 선 그림이라 쇼핑몰 썸네일 먼저
        _rt = tile(_ri, f"MLB {_SN.sales} 참고 모델", "", "", {"title": f"{_rf.get('part','')} {_rf.get('name','')}", "img": _ri,
                                                         "rows": [["품번", _rf.get("part", "")], [f"{_SN.sales} 판매율", f"{_rf.get('st','-')}%"], [f"{_SN.sales} 판매", f"{num(_rf.get('sale') or 0)}pcs"]]}, "b", "w") if _rf else ""
        _nimg = _bt.count("<img") + (1 if _rf else 0)
        if _nimg < 3:   # 12/22: 라벨이 맞는 시장 사진이 모자라면 다른 상품 사진으로 채우지 않고 빈 칸에 안내 한 줄(인용 사진 일치 규칙)
            _bt += f"<div class=adn style='display:flex;align-items:center;justify-content:center;padding:12px;font-size:12px;color:#667;background:#f3f5f8;border-radius:8px;text-align:center'>라벨이 맞는 시장 사진이 {_bt.count('<img')}장뿐이라 다른 상품 사진으로 채우지 않았습니다</div>"
        _tr = _g.get("trial") or {}
        _q = (" · ".join(f"{RN[r]} {num(_tr[r]['total'])}pcs" for r in ("KOR", "CHN") if r in _tr)) or "참고할 MLB 모델이 없어 계산하지 않음"
        _ma = _g.get("mkt_all") or {}
        _sh = f"경쟁사 {_ma.get('경쟁사', _g['mkt']):.1f}% · 인스타 {_ma.get('인스타', 0):.1f}% · RED {_ma.get('RED', 0):.1f}% · MLB {_SN.plan} {_g['mlb28']:.1f}%"
        _sc.append(f"<div class=ad><div class=adh><b>{e(_VK.get(_g['value'], _g['value'].replace('_', ' ') if _SN.item in ('SBC', 'HAT', 'BNE') else _g['value']))}</b><em>신호</em></div><div class=ads>{e(_sh)}</div>"
                   f"<div class=adi>{_bt}{_rt}</div><div class=adq>시험 상한 <b>{e(_q)}</b></div></div>")
    _adw = " adw" if len(_sc) <= 2 else ""
    _srcs = list(dict.fromkeys(_g.get("src", "경쟁사") for _g in G["acc_signal"]))   # 12/22 모자: 신호 출처가 경쟁사가 아니면 그 출처 이름으로
    _src_t = "경쟁사 한 출처" if _srcs == ["경쟁사"] else f"{'·'.join(_srcs)} 가운데 한 출처"
    _put_t = "넣는다면 시험 상한 안에서 넣습니다" if any(_g.get("ref") for _g in G["acc_signal"]) else "참고할 MLB 모델이 없어 물량 없이 후보로 둡니다"
    P4 = page(4, f"시장 신호 {len(_sc)}개 — " + ("신호가 나온 출처의 사진" if _HCP else f"경쟁사 상품과 MLB {_SN.sales} 참고 모델"), hl(
        f"{_src_t}에서만 MLB보다 10%p 이상 많은 구성이 있기 때문에, {_SN.plan}에는 시장 추가 모델 대신 {len(_sc)}개 신호를 결정에 올리고 {_put_t}",
        [f"{len(_sc)}개 신호를 결정에 올리고"]),
        f"<div class='ads5{_adw}' style='grid-template-columns:repeat({len(_sc)},1fr)'>{''.join(_sc)}</div>"
        f"<div class=note>시험 상한 = MLB {_SN.sales} 참고 모델의 판매 시즌 창 판매 ÷ 판매 주수 × {IKO} 리드타임 {LTW}주. 시장 추가 모델은 경쟁사·인스타·RED 가운데 두 출처 이상에서 MLB보다 10%p 이상 많을 때만 둡니다.</div>",
        e((f"두 출처 이상에서 MLB보다 많은 {(lambda t: t + ('은' if _re.search(r'(Hat|Cap|Panel)$', t) else '는'))('·'.join(g['value'].replace('_', ' ') for g in G['overall_gaps']))} 참고할 MLB 모델이 없어 시장 추가 모델로 두지 않고, {_src_t} 신호 {len(_sc)}개와 함께 PART 05 결정에서 정합니다."
           if G.get("overall_gaps") and not G.get("adds") and (_SN.item in ("SBC", "HAT", "BNE") or _BAGI) else
           f"두 출처 이상에서 MLB보다 많은 구성이 없어 시장 추가 모델은 두지 않고, {_src_t} 신호 {len(_sc)}개는 PART 05 결정에서 정합니다.")), SRC)

if not cards and _NOPRE and ITEM in ("PD", "FD") and G.get("adds_dropped"):   # 12/21 FW PD·FD: 시장 계산이 낸 모델을 27F RAW 중복으로 뺐으면 그 이유와 같은 사양의 RAW 모델 사진(다른 품목 그대로)
    _dr = G["adds_dropped"]
    _sr = [c for d in _dr for c in d.get("same_raw", [])]
    _dl = "·".join(f"{d['lifestyle']} {'·'.join(d.get('spec', {}).values())} {d['fit']} 모델 {d['n']}개" for d in _dr)
    _tl = [tile(M27.get(c, {}).get("img", ""), f"{_SN.base} RAW", M27.get(c, {}).get("name", c), f"{c} · {M27.get(c, {}).get('lifestyle', '')} × {M27.get(c, {}).get('fit', '')}", info27(c), "s") for c in _sr[:4]]
    P4 = page(4, "시장 추가 모델 없음", hl(
        f"시장 비교 계산이 낸 {_dl}는 같은 사양의 {_SN.base} RAW 모델 {len(_sr)}개가 이미 있기 때문에, {_SN.plan}에는 시장 추가 모델과 시험 물량을 두지 않습니다",
        ["시장 추가 모델과 시험 물량을 두지 않습니다"]),
        f"<div class=ey>같은 사양의 {_SN.base} RAW 모델 {len(_sr)}개</div><div class=g4 style='grid-template-columns:repeat(4,1fr)'>{''.join(_tl)}</div>"
        f"<div class=note>{_SN.plan} 모델 {cat['models_to']}개는 모두 {_SN.base} RAW 모델이고, {_SN.base_ord}가 없어 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다.</div>",
        e(HD(2) or _key3), SRC)

if _BAGI and not cards and not G.get("acc_signal"):   # 12/22 가방 담당: 시장 추가 0개 판에 비교한 라벨과 시장·MLB 비중 표(gap 자료 값만), 후보 이유 한 단락(가방만)
    _NS = G.get("adds_nosize") or []
    _nsk = {(a["lifestyle"], g_["axis"], g_["value"]) for a in _NS for g_ in a["gaps"]}
    _rw, _sk = [], set()
    for _x in sorted(G.get("ls_gaps") or [], key=lambda x: -x["gap"]):
        _k = (_x["mlb_lifestyle"], _x["axis"], _x["value"])
        if _k not in _sk:
            _sk.add(_k); _rw.append(_x)
    _rw = _rw[:9]
    _lv = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())
    _tr = "".join(
        f"<tr><td>{e(_x['mlb_lifestyle'])}</td><td>{e(AX.get(_x['axis'], _x['axis']))}</td><td><b>{e(_lv(_x['value']))}</b></td>"
        f"<td class=n>{_x['mkt']:.1f}%</td><td class=n>{_x['mlb28']:.1f}%</td><td class=n>{_x['gap']:+.1f}%p</td>"
        f"<td>{e('·'.join(dict.fromkeys(['경쟁사'] + list(_x.get('confirm') or []))))}</td>"
        f"<td>{'후보(참고 모델 없음)' if (_x['mlb_lifestyle'], _x['axis'], _x['value']) in _nsk or _x.get('confirm') else '한 출처만 · 넣지 않음'}</td></tr>" for _x in _rw)
    _tbl = ("<style>.bgt{width:100%;border-collapse:collapse;font-size:13px}.bgt th{background:#16324a;color:#fff;font-weight:700;padding:7px 8px;text-align:left}"
            ".bgt td{padding:6px 8px;border-bottom:1px solid #e3e8ef}.bgt td.n{text-align:right;font-variant-numeric:tabular-nums}.bgt tr:nth-child(even) td{background:#f6f8fb}</style>"
            f"<table class=bgt><thead><tr><th>MLB 라이프스타일</th><th>축</th><th>라벨</th><th>경쟁사 시장 비중</th><th>MLB {_SN.plan} 비중</th><th>차이</th><th>10%p 넘게 확인된 출처</th><th>결과</th></tr></thead><tbody>{_tr}</tbody></table>")
    if _NS:
        _nm = ", ".join(f"{a['lifestyle']} {_lv(max(a['gaps'], key=lambda g_: g_['gap'])['value'])}" for a in _NS)
        _para = (f"시장 추가 기준은 시장 비중이 MLB {_SN.plan} 비중보다 10%p 넘게 크고, 경쟁사·인스타·RED 가운데 두 출처 이상에서 확인되는 것입니다. "
                 f"이 기준을 넘은 구성은 {_nm} {len(_NS)}개입니다. 시험 물량은 가장 가까운 MLB {_SN.sales} 모델의 주간 판매에 리드타임 주수를 곱해 정하는데, "
                 f"이 구성들은 같은 라이프스타일·디자인의 MLB {_SN.sales} 판매 모델이 없어 시험 물량을 정할 수 없습니다. 그래서 {_SN.plan}에는 시장 추가 모델을 넣지 않고 후보로만 둡니다.")
        _h = (f"두 출처 이상에서 MLB보다 시장 비중이 10%p 넘게 큰 구성이 {len(_NS)}개 있지만 시험 물량을 계산할 MLB {_SN.sales} 참고 모델이 없기 때문에, {_SN.plan}에는 시장 추가 모델 없이 후보로만 둡니다", [f"후보로만 둡니다"])
        _eb = f"시장 추가 모델 0개 · 후보 {len(_NS)}개 / 비교한 라벨과 시장·MLB 비중"
    else:
        _para = (f"시장 추가 기준은 시장 비중이 MLB {_SN.plan} 비중보다 10%p 넘게 크고, 경쟁사·인스타·RED 가운데 두 출처 이상에서 확인되는 것입니다. "
                 f"표의 라벨은 모두 한 출처에서만 차이가 났기 때문에 기준을 넘은 라벨이 없고, {_SN.plan}에는 시장 추가 모델을 넣지 않습니다.")
        _h = (f"두 출처 이상에서 기준을 넘은 라벨이 없기 때문에, {_SN.plan}에는 시장 추가 모델을 넣지 않습니다", ["시장 추가 모델을 넣지 않습니다"])
        _eb = "시장 추가 모델 0개 / 비교한 라벨과 시장·MLB 비중"
    P4 = page(4, _eb, hl(*_h),
              f"<div style='display:flex;flex-direction:column;gap:12px'>{_tbl}<div class=note style='font-size:13.5px;line-height:1.6;color:#2b3a4d'>{e(_para)}</div></div>",
              e(f"{_SN.plan} 시장 추가 모델은 0개입니다. " + (f"두 출처에서 확인된 구성 {len(_NS)}개는 MLB {_SN.sales} 참고 모델이 없어 물량 없이 후보로만 둡니다." if _NS else "두 출처 이상에서 기준을 넘은 라벨이 없습니다.")), SRC)

# ── 05 DNA · 컬러 ───────────────────────────────────────
ds = G["dna_sum"]
fb = sorted(ds["fail_by_item"].items(), key=lambda x: -x[1])
mx = max([v for _, v in fb] or [1])
dn = "".join(bar(e(k.replace(' · ', ' 기준 · ', 1)), v, mx, f"{v}개", "lo") for k, v in fb) or f"<p class=sm>{_SN.plan} 기본 구성 모델 가운데 DNA 기준에 어긋난 모델이 없습니다.</p>"
bad = [d for d in G["dna"] if any(not c.get("ok", True) for c in d.get("checks", []))]
dph = "".join(tile(d.get("img", ""), " · ".join(c["item"] for c in d["checks"] if not c.get("ok", True)), d["code"], d.get("lifestyle", ""), info27(d["code"]), "s", "c") for d in bad[:4])
mls = " · ".join(f"{k} {v}개" for k, v in ds["models_by_ls"].items())
p5a = (f"<div class=proof><div class=ey>라이프스타일별 DNA 기준과, 그 기준에 어긋난 {_SN.plan} 기본 구성 모델 수</div>{dn}<div class=g4s>{dph}</div>"
       f"<p class=sm>{_SN.plan} 기본 구성 {G['n28_base']}개: {e(mls)}</p>" + (f"<p>{e(HD(3))}</p>" if HD(3) else "")
       + (f"<p>물량을 늘리는 모델 중 {nw}개는 DNA 기준과 다릅니다. {_SN.plan}에서는 이 {nw}개의 사양 변경을 {_SN.chk1} 판매율을 보고 정합니다.</p>" if (nw := len(A['bridge'].get('dna_watch') or {})) else "") + "</div>")
fp = C["color"]["fam_plan"]
cb = []
for r in ("KOR", "CHN"):
    rr = "".join(f"<div class=cr><span><i class='sw sw-{e(x['family'])}'></i>{e(x['family'])}</span><div class=tr><i class=a style='width:{x['pct27']:.1f}%'></i></div><b class=m>{x['pct27']:.1f}%</b><i class=arw>→</i>"
                 f"<div class=tr><i class=b style='width:{x['pct28']:.1f}%'></i></div><b class='{'up' if x['pct28'] > x['pct27'] + 0.4 else ('dn' if x['pct28'] < x['pct27'] - 0.4 else '')}'>{x['pct28']:.1f}%</b></div>"
                 for x in (fp.get(r) or [])[:5])
    if not rr:  # 그 지역 27S 발주가 없으면 컬러 비중도 없다
        continue
    cb.append(f"<h5>{RN[r]} <small>{_SN.plan} 유지 모델의 {_SN.base_ord} → {_SN.plan} 추천</small></h5>{rr}")
p5b = f"<div class=proof><div class=ey>컬러 계열별 물량 비중</div>{''.join(cb)}</div>"
tu = C["color"]["top_units"]


def cu(u, r, b):
    return tile(u.get("img", ""), f"{RN[r]} · {u['st']:.1f}%", u["color"], f"입고 {num(u.get('stor') or 0)}pcs",
                {"title": u.get("name", ""), "img": u.get("img", ""), "rows": [["품번", u["part"]], ["컬러", u["color"]], [f"{_SN.sales} 판매율", f"{u['st']:.1f}%"], ["입고", f"{num(u.get('stor') or 0)}pcs"], ["판매", f"{num(u.get('sale') or 0)}pcs"]]}, "s", b)


_top = {(u["part"], u["color"]) for r in ("KOR", "CHN") for u in tu.get(r, [])}
up_t = "".join(cu(u, r, "w") for r in ("KOR", "CHN") for u in tu.get(r, [])[:2])
lo_t = "".join(cu(u, r, "c") for r in ("KOR", "CHN") for u in [x for x in tu.get(r + "_low", []) if (x["part"], x["color"]) not in _top][:2])
p5c = (f"<div class=proof><div class=ey>{_SN.sales} 판매율 상위 컬러 단위 (입고 1,000pcs 이상)</div><div class=g4s>{up_t}</div>"
       + (f"<div class=ey style='margin-top:6px'>하위 컬러 단위</div><div class=g4s>{lo_t}</div>" if lo_t else "") + "</div>")
KR = "KOR" if fp.get("KOR") else "CHN"   # 한국 27S 발주가 없는 품목은 중국 컬러로 문장을 만든다
_NOCOL = _NOPRE and not (fp.get("KOR") or fp.get("CHN"))   # 12/21 FW WS·DR·TR 등: 27F 선발주가 없으면 컬러 계열 비중도 없다 → 5쪽 제목을 따로 쓴다(다른 품목 그대로)
kor = {"family": "", "pct27": 0.0, "pct28": 0.0} if _NOCOL else fp[KR][0]
BOTH_HI = any(kor["family"] in d.get("why", "") and f"{_SN.sales}·{_SN.ly} 모두" in d.get("why", "") and "높았" in d.get("why", "") for d in A["decisions"])
_mh = next((st["modify_how"] for st in A["bridge"]["steps"] if st.get("modify_how")), {})
n_dna = sum("DNA 사양 변경" in v for v in _mh.values())
SAME5 = f"{kor['pct28']:.1f}" == f"{kor['pct27']:.1f}"


def _colkey():  # 컬러 결정이 없는 품목: 그래서 칸에 지역별 컬러 비중 변화를 한 줄로
    out = []
    for r in ("KOR", "CHN"):
        xs = fp.get(r) or []
        if not xs:
            continue
        ch = [x for x in xs if f"{x['pct28']:.1f}" != f"{x['pct27']:.1f}"]
        if ch:
            out.append(f"{_SN.plan} {RN[r]} 컬러 계열 비중은 " + ", ".join(f"{x['family']} {x['pct27']:.1f}%에서 {x['pct28']:.1f}%로" for x in ch[:3]) + f" 바뀌고 나머지 계열은 {_SN.base_ord}와 같습니다.")
        else:
            out.append(f"{_SN.plan} {RN[r]} 컬러 계열 비중은 {_SN.base_ord}와 같습니다(" + ", ".join(f"{x['family']} {x['pct28']:.1f}%" for x in xs[:3]) + ").")
    return " ".join(out)


P5 = page(5, "DNA 기준 점검 / 컬러 계열 물량", hl(
    (f"DNA 기준과 사양이 다른 모델이 {n_dna}개 있고 " if n_dna else "") + (f"{RN[KR]} {kor['family']}이 {_SN.sales}·{_SN.ly} 두 해 모두 잘 팔렸기 때문에, {_SN.plan}에서는 " if BOTH_HI else (f"{_SN.sales}·{_SN.ly} 판매율 판정을 적용해도 {RN[KR]} {kor['family']} 물량 비중이 {_SN.base_ord}와 같기 때문에, {_SN.plan}에서 " if SAME5 else f"{_SN.sales}·{_SN.ly} 판매율 판정으로 계산한 {RN[KR]} {kor['family']} 비중이 {_SN.base_ord}와 다르기 때문에, {_SN.plan}에서는 ")) + ("이 모델의 사양을 바꾸고 " if n_dna else "")
    + (f"{RN[KR]} {kor['family']} 물량 비중을 {kor['pct28']:.1f}%로 그대로 둡니다" if SAME5 and not BOTH_HI else f"{RN[KR]} {kor['family']} 물량 비중을 {_SN.base_ord} {kor['pct27']:.1f}%에서 {_SN.plan} {kor['pct28']:.1f}%로 " + ("올립니다" if kor['pct28'] > kor['pct27'] else ("내립니다" if kor['pct28'] < kor['pct27'] else "그대로 둡니다"))),
    ["이 모델의 사양을 바꾸고", f"{kor['pct28']:.1f}%"]),
    f"<div class=c3e>{p5a}{p5b}{p5c}</div>",
    e(next((d["why"] for d in A["decisions"] if "black" in d["question"] or "컬러" in d["question"]), "") or _colkey()), SRC)
# 12/25 R112: 본문 결정 칸이 계산식 값 대신 기준 시즌 발주 수준을 권하는 품목(ne_assets/deck_color_keep27.json).
# 제목이 계산식 값으로 "올립니다/내립니다"라고 나오면 결정과 반대가 되므로, 두 값을 함께 적는다.
_K27 = json.loads((Path(__file__).resolve().parent / "ne_assets" / "deck_color_keep27.json").read_text(encoding="utf-8"))
if STEM in _K27 and not _NOCOL and not SAME5:
    P5 = page(5, "DNA 기준 점검 / 컬러 계열 물량", hl(
        f"계산식으로는 {RN[KR]} {kor['family']} 비중이 {kor['pct28']:.1f}%로 나오지만 본문 결정 칸에서 {_SN.base_ord} 수준을 권하기 때문에, {_SN.plan}에서는 {RN[KR]} {kor['family']} 물량 비중을 {kor['pct27']:.1f}%로 두는 안을 권합니다",
        [f"{kor['pct27']:.1f}%"]),
        f"<div class=c3e>{p5a}{p5b}{p5c}</div>",
        e(next((d["why"] for d in A["decisions"] if "black" in d["question"] or "컬러" in d["question"]), "") or _colkey()), SRC)
if _NOCOL:
    P5 = page(5, "DNA 기준 점검 / 컬러 계열 물량", hl(
        (f"DNA 기준과 사양이 다른 모델이 {n_dna}개 있고 " if n_dna else "") + f"{_SN.base} RAW 모델에 아직 {_SN.base_ord}가 없어 컬러 계열 비중도 없기 때문에, {_SN.plan}에서는 " + ("이 모델의 사양을 바꾸고 " if n_dna else "") + f"컬러 계열 비중을 {_SN.chk1} 컬러별 판매율을 보고 본발주 때 정합니다",
        ["이 모델의 사양을 바꾸고", "본발주 때 정합니다"]),
        f"<div class=c3e>{p5a}{p5c}</div>", e(_colkey() or (A["summary"][-1]["text"] if A.get("summary") else "")), SRC)

# ── 06 28S 구성 매트릭스 (원문 PART 04 ② 라벨 조합별 구성과 같은 라이프스타일 × 핏 판) ─────────
import re
REM = {c for st in A["bridge"]["steps"] for c in (st.get("remove") or [])}
KEEP = [c for c in ROWS if c not in REM and c in M27]
GROW = set(A["bridge"].get("grow") or [])
TAGN = {"grow": "늘림", "spec": "사양 변경(판매 근거)", "dna": "DNA 사양 변경(DNA 기준만)", "add": "시장 추가"}


def tag_of(c):
    v = _mh.get(c, "")
    if c in GROW:
        return "grow"
    if v.startswith("사양 변경(판매 근거)"):
        return "spec"
    if "DNA 사양 변경" in v:
        return "dna"
    return ""


def ls_base(v):
    return v.split("(")[0]


lss = [l["value"] for l in LS]
fits = sorted({M27[c]["fit"] for c in M27} | {a["fit"] for a in G["adds"]})
cell27 = {}
for c in M27:
    cell27[(M27[c]["lifestyle"], M27[c]["fit"])] = cell27.get((M27[c]["lifestyle"], M27[c]["fit"]), 0) + 1
cell28 = {}
for c in KEEP:
    cell28.setdefault((M27[c]["lifestyle"], M27[c]["fit"]), []).append(c)
adds_c = {}
for a in G["adds"]:
    adds_c.setdefault((ls_base(a["lifestyle"]), a["fit"]), []).append(a)
CELLS = C["own"].get("cells") or {}
ls_st = {l["value"]: (re.search(fr"{_SN.sales} \S+ 전체 판매율은 ([\d.]+)%", l.get("why", "")) or [None, None])[1] for l in LS}
fit28 = {f: sum(len(cell28.get((l, f), [])) + sum(a["n"] for a in adds_c.get((l, f), [])) for l in lss) for f in fits}
fit27 = {f: sum(cell27.get((l, f), 0) for l in lss) for f in fits}
hdr = "<div class=mxh></div>" + "".join(f"<div class=mxh><b>{e(l)}</b> {next(x['models_to'] for x in LS if x['value'] == l)}개<small>{_SN.base} {next(x['models_base'] for x in LS if x['value'] == l)}개" + (f" · {_SN.sales} 판매율 {ls_st[l]}%" if ls_st.get(l) else "") + "</small></div>" for l in lss)
body = ""
for f in fits:
    body += f"<div class=mxr><b>{e(f)}</b><span>{_SN.plan} {fit28[f]}개</span><small>{_SN.base} {fit27[f]}개</small></div>"
    for l in lss:
        ks = sorted(cell28.get((l, f), []), key=lambda c: ("grow", "spec", "dna", "").index(tag_of(c)))
        ad = adds_c.get((l, f), [])
        n28 = len(ks) + sum(a["n"] for a in ad)
        ce = CELLS.get(f"{l} × {f}") or {}
        st = (ce.get("st") or {}).get("ALL")
        th = ""
        for a in ad:
            th += f"<i class='mxa' title='{e(a['lifestyle'])} × {e(a['fit'])}'>+{a['n']}</i>"
        for c in ks:  # 한 판에 맞춤: 칸의 모델을 전부 그린다(크기는 JS가 칸에 맞춰 줄임)
            t = tag_of(c)
            inf = info27(c)
            inf["rows"] = [[f"{_SN.plan} 판단", TAGN.get(t, f"{_SN.base}대로 유지")]] + ([["바꾸는 사양", _mh[c]]] if c in _mh else []) + inf["rows"]
            th += (f"<figure class='tl mxt {t}' data-info=\"{info_attr(inf)}\"><div class=ph><img loading=lazy referrerpolicy=no-referrer src='{html.escape(M27[c].get('img', ''))}' data-alt='' alt='' onerror='imgFail(this)'></div></figure>")
        cnt = {}
        for c in ks:
            if tag_of(c):
                cnt[tag_of(c)] = cnt.get(tag_of(c), 0) + 1
        if ad:
            cnt["add"] = sum(a["n"] for a in ad)
        chips = "".join(f"<em class='mc {k}'>{TAGN[k].split('(')[0]} {v}</em>" for k, v in cnt.items())
        body += (f"<div class='mxc{' empty' if not n28 else ''}'><div class=mxk><b>{n28}개</b><small>{_SN.base} {cell27.get((l, f), 0)}개" + (f" · {_SN.sales} {st}%" if st is not None else "") + f"</small><span class=mxg>{chips}</span></div>"
                 f"<div class=mxi data-n='{len(ks) + len(ad)}'>{th}</div></div>")
_rowmax = {f: max([len(cell28.get((l, f), [])) + len(adds_c.get((l, f), [])) for l in lss] or [1]) for f in fits}
ROWFR = " ".join(f"{max(2.6, _rowmax[f] ** 0.6):.2f}fr" for f in fits)  # 모델이 많은 핏 줄을 더 높게
leg = "".join(f"<span><i class='lg {k}'></i>{v}</span>" for k, v in TAGN.items()) + f"<span><i class='lg'></i>{_SN.base}대로 유지</span>"
ncnt = {k: sum(1 for c in KEEP if tag_of(c) == k) for k in ("grow", "spec", "dna")}
n_keep_only = len(KEEP) - sum(ncnt.values())
fadd = sorted({a["fit"] for a in G["adds"]})
fup = max(fits, key=lambda f: fit28[f] - fit27[f])
S6 = (f"시장 추가 모델 {n_add}개가 모두 {'·'.join(fadd)} 칸에 들어가기 때문에, {_SN.plan}에는 {fup} 칸 모델을 {_SN.base} {fit27[fup]}개에서 {fit28[fup]}개로 늘립니다", [f"{fit27[fup]}개에서 {fit28[fup]}개로 늘립니다"])
if not n_add:  # 시장 추가 모델이 없는 품목
    fdn = min(fits, key=lambda f: fit28[f] - fit27[f])
    S6 = ((f"{_SN.plan}에는 시장 추가 모델이 없고 {_SN.base_ord} 모델에서 빼는 모델도 없기 때문에, 핏별 {_SN.plan} 모델 수는 {_SN.base_ord}와 같습니다", [f"{_SN.base_ord}와 같습니다"]) if fit28[fdn] == fit27[fdn]
          else (f"{_SN.plan}에는 시장 추가 모델이 없고 {_SN.base_ord} 모델 {len(REM)}개를 빼기 때문에, {_SN.plan} {fdn} 칸 모델은 {_SN.base} {fit27[fdn]}개에서 {fit28[fdn]}개로 줄어듭니다", [f"{fit27[fdn]}개에서 {fit28[fdn]}개로 줄어듭니다"]))
P6 = page(6, f"{_SN.plan} 구성 매트릭스 / 라이프스타일 × 핏", hl(*S6),
    f"<div class=mxlg>{leg}<small>한 판에 맞춤: 칸마다 모델 사진을 빠짐없이 모두 넣고 크기만 줄였습니다. 사진을 누르면 모델별 {_SN.plan} 판단과 {_SN.base_ord}·{_SN.plan} 물량이 나옵니다. 칸의 판매율은 그 칸 {_SN.sales} 모델의 전체 판매율입니다.</small></div>"
    f"<div class=mx style='grid-template-columns:120px repeat({len(lss)},1fr);grid-template-rows:auto {ROWFR}'>{hdr}{body}</div>",
    e(f"{_SN.plan} 모델 {len(KEEP) + n_add}개 중 {'본발주 우선 후보는' if (_SN.fw and not cat.get('volume_pct')) else '물량을 늘리는 모델은'} {ncnt['grow']}개, 판매 근거로 사양을 바꾸는 모델은 {ncnt['spec']}개" + (f"(그중 {n_dna - ncnt['dna']}개는 DNA 사양도 바꿈)" if n_dna > ncnt['dna'] else "") + f", DNA 기준으로만 사양을 바꾸는 모델은 {ncnt['dna']}개, 시장 추가 모델은 {n_add}개이고, 나머지 {n_keep_only}개는 {_SN.base}대로 유지합니다."), SRC)

# ── 07 28S 물량 · 결정 ──────────────────────────────────
kb = "".join(f"<div><b>{num(reg[r]['volume_to'])}</b><span>{_SN.plan} {e(RN.get(r) or reg[r].get('name', r))} 물량(pcs)<br><em>{_SN.base_ord} {num(reg_vb(r) if r != 'ETC' else reg[r].get('volume_base', 0))} · {(format(reg[r]['volume_pct'], '+.1f') + '%') if reg[r].get('volume_pct') is not None else '시즌 입고 없음'}</em></span></div>" for r in ("KOR", "CHN", "ETC") if r in reg)
kb += f"<div><b>{num(cat['volume_to'])}</b><span>{_SN.plan} 전체 물량(pcs)<br><em>{_SN.base_ord} {num(cat['volume_base'])} · {cat['volume_pct']:+.1f}%</em></span></div>"
lr = "".join(f"<tr><td><b>{e(l['value'])}</b></td>" + "".join(f"<td class=r>{num(lsr_vb(l, r))}</td><td class=r><b>{num(((l.get('regions') or {}).get(r) or {}).get('volume_to') or 0)}</b></td>" for r in ("KOR", "CHN")) + "</tr>" for l in LS)
lr += f"<tr><td colspan=5 class=sm2>라이프스타일 표는 한국·중국 물량이고, {e(ETC.get('name', '기타'))} {num(ETC['volume_to'])}pcs를 더하면 전체 {num(cat['volume_to'])}pcs입니다.</td></tr>" if ETC else ""
inc = []
for code, q in ROWS.items():
    m = M27.get(code) or {}
    d = (q.get("KOR", 0) + q.get("CHN", 0)) - ((m.get("ord_kor") or 0) + (m.get("ord_chn") or 0))
    if d > 0:
        inc.append((d, code, q, m))
inc.sort(key=lambda x: -x[0])
it = "".join(tile(m.get("img", ""), f"+{num(d)}pcs", m.get("name", code),
                  " · ".join(f"{RN[r]} {num(m.get(o) or 0)}→{num(q.get(r, 0))}" for r, o in (("KOR", "ord_kor"), ("CHN", "ord_chn")) if (m.get(o) or 0) or q.get(r, 0)), info27(code), "s", "w")
             for d, code, q, m in inc[:4])
p6a = (f"<div><div class='kpi k4'>{kb}</div><table class=nt><tr><th>라이프스타일</th><th class=r>한국 {_SN.base}</th><th class=r>한국 {_SN.plan}</th><th class=r>중국 {_SN.base}</th><th class=r>중국 {_SN.plan}</th></tr>{lr}</table>"
       + (f"<div class=ey2>{_SN.plan} 물량이 가장 많이 늘어나는 {_SN.base_ord} 모델</div><div class='g4s tall'>{it}</div>" if it else "") + "</div>")  # 늘어나는 27S 모델이 없으면 제목째 숨긴다
dc = "".join(f"<div class=dc><div class=dq><em>결정 {i}</em>{e(d['question'])}</div><div class=dr>권고 · <b>{e(d['recommend'])}</b></div><p>{e(d['why'])}</p></div>" for i, d in enumerate(A["decisions"], 1))
P7 = page(7, f"{_SN.plan} 물량 {num(cat['volume_to'])}pcs / 결정 {len(A['decisions'])}개", hl(
    (f"{_SN.base} RAW 모델에 아직 {_SN.base_ord}가 없기 때문에, {_SN.plan} {IKO} 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정하고(시험 물량 상한은 따로), MD는 결정 {len(A['decisions'])}개를 확인해야 합니다" if _NOPRE
     else f"제외 후보가 없어 옮길 물량이 없기 때문에, {_SN.plan} {IKO} 물량은 지금 {_SN.base_ord} {num(cat['volume_to'])}pcs이고(시험 물량 상한은 따로), MD는 결정 {len(A['decisions'])}개를 확인해야 합니다" if (_SN.fw and not cat.get("volume_pct"))
     else f"모델마다 {_SN.base_ord}에 {_SN.sales}·{_SN.ly} 판정을 적용하고 시험 물량을 더했기 때문에, {_SN.plan} {IKO} 물량은 {num(cat['volume_to'])}pcs이고, MD는 결정 {len(A['decisions'])}개를 확인해야 합니다" if n_add
     else f"{_SN.plan} {IKO}에는 시장 추가 시험 물량이 없기 때문에, {_SN.plan} 물량은 모델마다 {_SN.base_ord}에 {_SN.sales}·{_SN.ly} 판정만 적용한 {num(cat['volume_to'])}pcs이고, MD는 결정 {len(A['decisions'])}개를 확인해야 합니다"),
    [f"{num(cat['volume_to'])}pcs"]),
    f"<div class=c2 style='grid-template-columns:1fr 1.15fr'>{p6a}<div class=dcs>{dc}</div></div>", e(HD(4) or A["summary"][-1]["text"]), SRC)

_ms = [re.match(r"(\d{4})-(\d{2})$", x["when"].strip()) for x in pt["action_plan"][1:] if "리드타임" not in x.get("what", "")]  # 확정 단계 뒤 점검 월(리드타임 단계 제외)
_ms = [m for m in _ms if m]
CHK_WHEN = (f"{_ms[0].group(1)}년 {int(_ms[0].group(2))}~{int(_ms[-1].group(2))}월" if len(_ms) > 1 and _ms[0].group(1) == _ms[-1].group(1) else (f"{_ms[0].group(1)}년 {int(_ms[0].group(2))}월" if _ms else f"{_SN.base} 판매가 쌓인 뒤"))

# ── 08 일정 · 주의 ──────────────────────────────────────
_ND = len(A["decisions"])
_LD = next((i for i, d in enumerate(A["decisions"], 1) if "리드타임" in d.get("question", "")), None)


def ref_fix(x):  # 12/21 일정의 '결정 n'을 덱의 실제 결정 번호에 맞춘다(리드타임 단계는 리드타임 결정 번호, 범위는 1~결정 수)
    r = str(x.get("ref") or "")
    if "리드타임" in x.get("what", "") and _re.search(r"결정 \d", r):
        return f"결정 {_LD}" if _LD else "—"
    m = _re.fullmatch(r"결정 (\d+)~(\d+)", r)
    if m:
        return (f"결정 1~{_ND}" if _ND > 1 else "결정 1") if _ND else "—"
    m = _re.fullmatch(r"결정 (\d+)", r)
    if m and int(m.group(1)) > _ND:
        return "—"
    return r


road = "".join(f"<div class='rs {'now' if i == 0 else ''}'><small>STEP 0{i+1}</small><b>{e(x['when'])}</b><em>{e(x['who'])}</em><p>{e(x['what'])}</p><small>{e(ref_fix(x))}</small></div>" for i, x in enumerate(pt["action_plan"]))
rk7 = "".join(f"<tr><td>{e(x['what'])}</td><td>{e(x['check'])}</td><td>{e(x['then'])}</td></tr>" for x in pt["risks"])
rl = "".join(f"<li>{e(N['rules'][i])}</li>" for i in (0, 1, 4) if i < len(N["rules"]))
dg = "".join(f"<li>{e(x)}</li>" for x in A["data_gaps"])
P8 = page(8, f"{_SN.plan} 확정까지 일정 / 다시 확인할 조건", hl(
    (f"시장 추가 모델과 사양 변경은 {_SN.sales} 마감 판매로 다시 확인해야 하기 때문에, {_SN.plan} 본발주 물량은 {_SN.chk1} 판매율을 보고 확정합니다" if _SN.fw else
     f"시장 추가 모델과 컬러·지역 이동은 {_SN.base} 판매로 다시 확인해야 하기 때문에, {_SN.plan} 발주 물량은 {CHK_WHEN} {_SN.base} 판매율을 보고 확정합니다" if n_add
     else f"{_SN.plan} 구성은 {_SN.base} 판매로 다시 확인해야 하기 때문에, {_SN.plan} 발주 물량은 {CHK_WHEN} {_SN.base} 판매율을 보고 확정합니다"), [f"{_SN.chk1} 판매율을 보고 확정합니다" if _SN.fw else f"{_SN.base} 판매율을 보고 확정합니다"]),
    f"<div class=road>{road}</div><div class=c2 style='grid-template-columns:1.2fr 1fr'><div>"
    + (f"<h5 class=h5>다시 확인할 조건</h5><table class=nt><tr><th>무엇을</th><th>무엇으로 확인하나</th><th>그다음</th></tr>{rk7}</table>" if rk7 else "")
    + f"<h5 class=h5 style='margin-top:12px'>이 발표의 판정 기준</h5><ul class=ul>{rl}</ul></div><div class=proof><div class=ey>자료의 한계</div><ul class=ul>{dg}</ul></div></div>",
    e(A["headline"]), SRC)

CSS = (V3 / "scripts/ne_assets/deck_v7.css").read_text(encoding="utf-8")
JS = (V3 / "scripts/ne_assets/deck_v7.js").read_text(encoding="utf-8")
out = V3 / "new/deck" / f"{STEM}_deck.html"
out.parent.mkdir(parents=True, exist_ok=True)
DOC = (f"""<!doctype html><html lang=ko><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>MLB {_SN.plan} {e(IKO)} | {_SN.plan} 프레젠테이션 요약</title><style>{CSS}</style></head><body>
{P1}{P2}{P3}{P4}{P5}{P6}{P7}{P8}
<div id=md hidden><div class=mb><div class=mh><b id=mt></b><a id=mx>✕</a></div><div id=mc></div></div></div>
<script>{JS}</script></body></html>""")
if _SN.fw and ITEM in ("PT", "WP", "SK", "DP"):   # 12/21 PT·WP·SK·DP FW: 시장 디자인 라벨 Title Case · "Track Pants 트레이닝 팬츠" 같은 겹친 품목명 정리(다른 품목 그대로)
    DOC = _re.sub(r"(Pants|Skirt|Jeans|Trousers) " + _re.escape(IKO), r"\1", DOC)
    DOC = _re.sub(r"(\d+)개 중 \1개를 유지하고", r"\1개를 모두 유지하고", DOC)
    if not C["verdict_count"].get("확대 후보"):
        DOC = DOC.replace(f"{_SN.sales}·{_SN.ly} 판매율 판정으로 늘릴 모델을 고르고 ", f"{_SN.sales}·{_SN.ly} 판매율로 늘리거나 뺄 모델은 없고 ")
    DOC = DOC.replace("A Line Tailored Cloth · Sheath Skirt", "Tailored Cloth 조직 Sheath Skirt").replace(f"× A Line {IKO} ", "× A Line Skirt ")
    for _o, _n in (("track pants", "Track Pants"), ("sweatpants", "Sweatpants"), ("cargo pants", "Cargo Pants"), ("wide-leg pants", "Wide-Leg Pants"),
                   ("pleated skirt", "Pleated Skirt"), ("a line skirt", "A Line Skirt"), ("skater skirt", "Skater Skirt"), ("jeans", "Jeans"),
                   ("capri pants", "Capri Pants"), ("culottes", "Culottes"), ("crop pants", "Crop Pants"), ("sheath skirt", "Sheath Skirt"), ("skort", "Skort"),
                   ("cargo skirt", "Cargo Skirt"), ("wrap skirt", "Wrap Skirt"), ("accordion skirt", "Accordion Skirt"), ("dirndl skirt", "Dirndl Skirt"), ("kilt", "Kilt")):
        DOC = _re.sub(r"(?<=[>\s(·:'])" + _re.escape(_o) + r"(?=[<\s·,):'])", _n, DOC)
if _SN.fw and ITEM == "FD":   # 12/22 FD FW: 시장 조직·디자인 라벨 Title Case(다른 품목 그대로)
    for _o, _n in (("teddy bear coat", "Teddy Bear Coat"), ("shearling coat", "Shearling Coat"), ("fur coat", "Fur Coat"), ("hoodie", "Hoodie"),
                   ("fur", "Fur"), ("fleece", "Fleece"), ("sherpa", "Sherpa"), ("shearling", "Shearling")):
        DOC = _re.sub(r"(?<=[>\s(·:'])" + _re.escape(_o) + r"(?=[<\s·,):'])", _n, DOC)
if _SN.fw:   # 12/22 FW 공통: 시장 라벨 소문자 → Title Case(품목 사전 대신 gap·팩 라벨 값으로), 기장 표기는 보고서와 같게 '기본 기장(엉덩이)'
    import ne_season as _nsn
    for _o, _n in _nsn.market_titles(STEM).items():
        DOC = _re.sub(r"(?<=[>\s(·:'\"])" + _re.escape(_o) + r"(?=[<\s·,):'\"])", _n, DOC)
    DOC = DOC.replace("숏(엉덩이) 기장", "기본 기장(엉덩이)").replace("숏(엉덩이)", "기본 기장(엉덩이)")
if STEM in ("SOX", "ETC"):   # 12/22 양말·기타 ACC FW: 물량 비교 기준은 27F 선발주가 아니라 26F 시즌 입고(선발주 없음), 0pcs 지역 문구 정리(다른 품목 그대로)
    DOC = _re.sub(r"27F 선발주 0 · \+0\.0%", "26F 입고 없음", DOC)
    DOC = _re.sub(r"27F 선발주 ([\d,]+) · ", r"26F 입고 \1 · ", DOC)
    DOC = DOC.replace("27FW 물량이 가장 많이 늘어나는 27F 선발주 모델", "27FW 물량이 가장 많이 늘어나는 27F RAW 모델").replace(" 27F 이니셜 진행 한국·중국 0pcs", " 27F 이니셜 진행 없음")
    DOC = (DOC.replace(", 중국 0pcs이고,", "이고(중국은 26F 판매가 없어 물량 없음),").replace(", 중국 0pcs입니다", "입니다").replace(" · 중국 0pcs", ""))
if STEM.split("_")[0] == "ETC":   # 12/22 기타 ACC: 빈 칸 값(× TBA)과 옛 범주 이름 겹침을 뺀다(다른 품목 그대로)
    DOC = DOC.replace(" × TBA", "").replace("기타 ACC ACC·KEYRING", "기타 ACC").replace("TBA Headband", "Headband")
    DOC = _re.sub(r"시장 추가 모델 (\d+)개가 모두 TBA 칸에 들어가기 때문에, (\S+)에는 TBA 칸 모델을", r"시장 추가 모델 \1개가 더해지기 때문에, \2에는 모델을", DOC)
    _addd = {(a.get("spec") or {}).get("design") for a in G.get("adds") or []}
    if "Headband" not in _addd:   # 3쪽 Headband는 전체 비교에서만 빈칸이고 라이프스타일 안 추가 묶음에 들지 않음 → '넣습니다' 대신 결정
        DOC = (DOC.replace("이 라벨을 시장 추가 모델에 넣습니다", "이 라벨의 시험 여부를 결정에 올립니다")
               .replace("그중 Headband 디자인을 라이프스타일별 시장 추가 모델에 넣습니다.", "Headband는 라이프스타일 안 비교에서 추가 묶음에 들지 않아 시험 여부를 결정에 올립니다.")
               .replace(f">{_SN.plan} 추가<", ">결정 대상<"))
if STEM.split("_")[0] == "SOX":   # 12/22 양말: 칸 길이(Knee)와 디자인 이름(Knee-high Socks)이 겹쳐 쓰인 것을 한 번만(다른 품목 그대로)
    DOC = DOC.replace("Knee Knee-high Socks", "Knee-high Socks")
if _BAGI:   # 12/22 가방 담당: 크기 칸이 없는 파우치 등의 'TBA' 칸 이름을 화면에 쓰지 않음
    DOC = DOC.replace(" × TBA", "")
out.write_text(DOC, encoding="utf-8")
pres =V3 / "site_round/presentations" / f"{STEM}_summary.html"
pres.parent.mkdir(parents=True, exist_ok=True)
pres.write_text(DOC, encoding="utf-8")
print("ok", out, pres)
