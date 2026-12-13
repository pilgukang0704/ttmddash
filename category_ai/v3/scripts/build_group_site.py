"""ACC 그룹 개요 화면 — analysis/GRP_<GROUP>.json + packs/GRP_<GROUP>.json → site/GRP_<GROUP>.html

사용: python -X utf8 scripts/build_group_site.py GRP_HEADWEAR [GRP_BAG ...]
 - 디자인은 build_site.py 의 CSS(카테고리 보고서 톤)를 그대로 가져다 쓴다(build_site.py 는 고치지 않는다).
 - 표(비중 · 시장 · 상시 모델)는 팩 숫자로 그리고, 글은 analysis 에서 가져온다. 서버에서 다 그린 정적 HTML(스크립트 없음).
 - 하위 페이지 링크는 같은 폴더의 <STEM>.html. 상태가 '완료'가 아니면 링크 대신 '준비 중 · 시범 작성 중' 표시.
지시서: agent/GROUP_OVERVIEW.md
"""
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site as bs  # noqa: E402  (CSS · PCS_JS 재사용)

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
E = html.escape
GROUP_EN = {"HEADWEAR": "Headwear", "BAG": "Bag", "SHOES": "Shoes", "ETC_ACC": "Etc Acc"}
SEASON_KEY = {"SS": ("26S", "27S", "S/S", "28S"), "FW": ("26F", "27F", "F/W", "27F")}

GX_CSS = """
.gx-top{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:16px}
.gx-hl{background:#1d2a5b;color:#fff;border-radius:20px;padding:20px 22px}
.gx-hl .s{font:700 13px Outfit,sans-serif;letter-spacing:.16em;color:#9fb4ff}
.gx-hl .k{display:inline-block;font-size:11.5px;font-weight:700;border-radius:99px;padding:2px 9px;margin:12px 0 4px;background:rgba(255,255,255,.12);color:#cdd8ff}
.gx-hl .k.nx{background:#3b5bdb;color:#fff}
.gx-hl p{margin:0;font-size:15.5px;line-height:1.7;color:#eef2ff}.gx-hl p.next{font-weight:700;color:#fff}
.gx-ins{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin-top:14px}
.gx-ins .card{padding:14px 16px!important;font-size:14px;line-height:1.65}.gx-ins b{display:block;font-size:12px;color:#3b5bdb;margin-bottom:4px}
.gx-tw{overflow-x:auto;background:#fff;border-radius:18px;box-shadow:0 12px 28px rgba(0,0,0,.05);padding:6px 14px 10px}
.gx-t th{white-space:nowrap}.gx-t th small{display:block;font-weight:500;color:#a19c94;font-size:10.5px}
.gx-t td.nm{font-weight:700}.gx-t td.nm small{display:block;font-weight:500;color:#8a8580;font-size:11.5px}
.gx-t tr.tot td{font-weight:700;background:#f4f6fb}.gx-t td.sep,.gx-t th.sep{border-left:2px solid #e3e5ec}
.gx-t td.wr{white-space:normal;text-align:left;min-width:320px;line-height:1.55}
.gx-t .na{color:#bbb}.gx-t .up{color:#3b5bdb;font-weight:700}.gx-t .dn{color:#d6336c;font-weight:700}
.gx-bar{position:relative;width:150px;height:18px;background:#f1f3f8;border-radius:6px;overflow:hidden;display:inline-block;vertical-align:middle}
.gx-bar i{position:absolute;left:0;height:8px;border-radius:4px}.gx-bar i.s{top:1px;background:#1d2a5b}.gx-bar i.r{top:9px;background:#7c9cff}
.gx-lg{font-size:12px;color:#6b6660;margin:6px 0 0}.gx-lg i{display:inline-block;width:12px;height:8px;border-radius:3px;margin:0 4px 0 10px;vertical-align:middle}
.gx-v{display:inline-block;font-size:11.5px;font-weight:700;border-radius:99px;padding:2px 9px;white-space:nowrap}
.gx-v.v1{background:#fff0f3;color:#d6336c}.gx-v.v2{background:#eef2ff;color:#3b5bdb}.gx-v.v3{background:#f1f3f5;color:#555}.gx-v.v4{background:#f8f9fa;color:#999}
.gx-txt{margin:14px 0 0;padding:0;list-style:none}.gx-txt li{background:#fff;border-radius:14px;padding:11px 16px;margin:0 0 8px;line-height:1.7;font-size:14.5px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.gx-end{margin-top:14px;border-left:4px solid #3b5bdb;background:#eef2ff;border-radius:0 14px 14px 0;padding:12px 16px;font-size:15px;line-height:1.7}
.gx-end b{display:block;font-size:12px;letter-spacing:.12em;color:#3b5bdb;margin-bottom:2px}
.gx-h3{font-size:17px;margin:22px 0 8px}
.gx-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px}
.gx-card{background:#fff;border-radius:20px;box-shadow:0 12px 28px rgba(0,0,0,.05);padding:18px 20px;display:flex;flex-direction:column;gap:8px}
.gx-card h3{margin:0;font-size:18px}.gx-card h3 small{font-size:12.5px;color:#8a8580;font-weight:500;margin-left:6px}
.gx-act{display:inline-block;font-size:11.5px;font-weight:700;border-radius:99px;padding:2px 10px;margin-left:6px;vertical-align:middle}
.gx-act.a-확대{background:#3b5bdb;color:#fff}.gx-act.a-유지{background:#e7f5ff;color:#1c7ed6}.gx-act.a-축소{background:#fff0f3;color:#d6336c}.gx-act.a-점검{background:#fff9db;color:#e67700}
.gx-card p{margin:0;line-height:1.7;font-size:14.5px}.gx-card q{display:block;font-size:13.5px;color:#3a3a3c;background:#f4f6fb;border-radius:10px;padding:8px 12px;quotes:none}
.gx-lk{display:flex;flex-wrap:wrap;gap:6px;margin-top:auto}.gx-lk a,.gx-lk span{font-size:12.5px;padding:5px 11px;border-radius:99px;border:1px solid #d6dcf0;text-decoration:none!important}
.gx-lk a{background:#fff;color:#3b5bdb!important;font-weight:600}.gx-lk a:hover{background:#eef2ff}.gx-lk span{background:#f8f9fa;color:#8a8580}.gx-lk span b{font-weight:700;color:#6b6660;margin-left:4px}
.gx-dec{background:#fff;border-radius:20px;box-shadow:0 12px 28px rgba(0,0,0,.05);padding:18px 20px;margin-bottom:12px}
.gx-dec h3{margin:0 0 10px;font-size:16.5px;line-height:1.5}.gx-dec h3 span{color:#3b5bdb;margin-right:6px}
.gx-opts{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}.gx-opts span{font-size:13.5px;padding:6px 12px;border-radius:12px;border:1px solid #dde2ee;background:#fafbfe}
.gx-opts span.rec{border:2px solid #3b5bdb;background:#eef2ff;font-weight:700}.gx-opts span.rec:after{content:' 권고';font-size:11px;color:#3b5bdb}
.gx-dec p{margin:0;font-size:14px;line-height:1.7;color:#3a3a3c}
.gx-ev{font-size:12px;color:#6b6660;margin:6px 0 0;padding-left:18px}.gx-ev code{font-size:11.5px;color:#2a5aab}
@media(max-width:900px){.gx-top{grid-template-columns:1fr}main{margin-left:0!important}.side{display:none}}
"""


def fnum(v):
    return '<span class="na">–</span>' if v is None else f"{v:,.0f}"


def fpct(v, dp=1):
    return '<span class="na">–</span>' if v is None else f"{v:.{dp}f}%"


def fchg(v):
    if v is None:
        return '<span class="na">–</span>'
    return f'<span class="{"up" if v > 0 else "dn" if v < 0 else ""}">{"+" if v > 0 else ""}{v:.1f}%</span>'


def ev_list(evs):
    if not evs:
        return ""
    li = "".join(f'<li><code>{E(str(e.get("ref", "")))}</code> = {E(str(e.get("value", "")))}{" (하위 페이지)" if e.get("src") == "page" else ""}</li>' for e in evs)
    return f'<details class="fold"><summary><span>근거</span>팩 경로 {len(evs)}개</summary><ul class="gx-ev">{li}</ul></details>'


def txt_list(items):
    return '<ul class="gx-txt">' + "".join(f"<li>{E(x.get('text', ''))}</li>" for x in items or []) + "</ul>"


def endbox(t, label="결론"):
    return f'<div class="gx-end"><b>{label}</b>{E(t)}</div>' if t else ""


def part(n, pid, title, question, body):
    return (f'<section class="rsec part" id="{pid}"><div class="ph"><span class="pn">PART {n:02d}</span><h2>{E(title)}</h2>'
            f'<p class="pq">{E(question)}</p></div>{body}</section>')


def sub_order(p):
    tot = lambda b: sum((s.get("sales_by_region") or {}).get("TTL", {}).get("sale") or 0 for s in b["seasons"].values())
    return sorted(p["subs"], key=lambda b: -tot(b))


def share_row(p, sk, sub):
    return next((r for r in p["share"][sk]["rows"] if r["sub"] == sub), {})


def _fw_week():
    """F/W 진행 중 판매 누적 주(MM/DD) — ACC F/W 페이지 팩의 sales_week 중 가장 최근 (12/7: 11/29 고정 문구 대신)"""
    ws = []
    for f in (bs.ROOT / "packs").glob("*.json"):
        if f.stem.startswith("GRP_") or f.stem.endswith("_28S"):
            continue
        try:
            se = json.loads(f.read_text(encoding="utf-8")).get("meta", {}).get("seasons") or {}
        except Exception:
            continue
        if se.get("sales_closed") is False and se.get("sales_week"):
            ws.append(se["sales_week"])
    w = max(ws) if ws else ""
    return f"{int(w[5:7])}/{int(w[8:10])}" if w else ""


FW_WK = _fw_week()
GROUP_TXT = {  # 그룹별 화면 문구(12/7: 모자 고정 문구가 다른 그룹에 나오던 것)
    "HEADWEAR": dict(name="모자", always="상시 모델 — 클래식 볼캡 CP66 · CP77", always_ex=" (상시 모델 CP66 · CP77 제외)"),
    "BAG": dict(name="가방", always="상시 모델", always_ex=""),
    "SHOES": dict(name="신발", always="상시 모델", always_ex=""),
    "ETC_ACC": dict(name="기타 ACC", always="상시 모델", always_ex=""),
}


def gtxt(p, k):
    g = (p.get("meta") or {}).get("group")
    d = GROUP_TXT.get(g) or dict(name=(p.get("meta") or {}).get("name_ko") or g, always="상시 모델", always_ex="")
    return d[k]


def share_table(p):
    head = ('<tr><th rowspan="2">하위 카테고리</th>'
            + "".join(f'<th class="sep" colspan="6">{lab}</th>' for lab in ("26S 판매 (마감) → 27S RAW", f"26F 판매 (진행 중 · {FW_WK} 누적) → 27F RAW")) + "</tr><tr>"
            + "".join('<th class="sep">입고<small>pcs · 비중</small></th><th>판매<small>pcs · 비중</small></th><th>판매율</th><th>모델</th><th>RAW 모델<small>비중</small></th><th>리오더<small>비중</small></th>' for _ in range(2)) + "</tr>")
    rows = []
    for b in sub_order(p):
        cells = ""
        for sk, rk in (("26S", "27S"), ("26F", "27F")):
            s = b["seasons"].get(sk) or {}
            t = (s.get("sales_by_region") or {}).get("TTL") or {}
            r = share_row(p, sk, b["sub"])
            m = (s.get("models") or {}).get("sales")
            if not t.get("stor"):
                cells += f'<td class="sep"><span class="na">–</span></td><td><span class="na">–</span></td><td><span class="na">–</span></td><td>{m or 0}</td><td>{b["raw_models"].get(rk, 0)}<small> · {fpct(r.get("raw_models_pct"))}</small></td><td><span class="na">–</span></td>'
                continue
            cells += (f'<td class="sep">{fnum(t["stor"])}<small> · {fpct(r.get("stor_pct"))}</small></td><td>{fnum(t["sale"])}<small> · {fpct(r.get("sale_pct"))}</small></td>'
                      f'<td>{fpct(t.get("st"))}</td><td>{m}</td><td>{b["raw_models"].get(rk, 0)}<small> · {fpct(r.get("raw_models_pct"))}</small></td><td>{fpct(r.get("re_share"))}</td>')
        rows.append(f'<tr><td class="nm">{E(b["name_ko"])}<small>{E(bs.sub_type1(b["sub"]))}</small></td>{cells}</tr>')
    tot = ""
    for sk in ("26S", "26F"):
        s = p["share"][sk]
        tot += f'<td class="sep">{fnum(s["stor"])}</td><td>{fnum(s["sale"])}</td><td>{fpct(s["st"])}</td><td>{s["models_stocked"]}</td><td>{s["raw_models"]}</td><td></td>'
    rows.append(f'<tr class="tot"><td class="nm">합계<small>상시 모델 제외</small></td>{tot}</tr>')
    return f'<div class="gx-tw"><table class="gx-t"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'


VCLS = {"구성 > 판매": "v1", "구성 < 판매": "v2", "비슷": "v3", "판매 없음": "v4"}


def shift_table(p, an, key):
    sk, rk, lab, nxt = SEASON_KEY[key]
    blk = (an.get("shift") or {}).get(key) or {}
    rows = []
    for r in blk.get("rows") or []:
        sr = share_row(p, sk, r["sub"])
        name = next((b["name_ko"] for b in p["subs"] if b["sub"] == r["sub"]), r["sub"])
        sp, rp = sr.get("sale_pct") or 0, sr.get("raw_models_pct") or 0
        mx = max([x.get("sale_pct") or 0 for x in p["share"][sk]["rows"]] + [x.get("raw_models_pct") or 0 for x in p["share"][sk]["rows"]] + [1])
        bar = f'<span class="gx-bar"><i class="s" style="width:{sp / mx * 100:.1f}%"></i><i class="r" style="width:{rp / mx * 100:.1f}%"></i></span>'
        rows.append(f'<tr><td class="nm">{E(name)}<small>{E(bs.sub_type1(r["sub"]))}</small></td><td>{fpct(sr.get("stor_pct"))}</td><td>{fpct(sr.get("sale_pct"))}</td><td>{fpct(sr.get("models_pct"))}</td>'
                    f'<td>{fpct(sr.get("raw_models_pct"))}</td><td>{bar}</td><td><span class="gx-v {VCLS.get(r.get("verdict"), "v3")}">{E(r.get("verdict", ""))}</span></td><td class="wr">{E(r.get("text", ""))}</td></tr>')
    head = (f'<tr><th>하위 카테고리</th><th>{sk} 입고 비중</th><th>{sk} 판매 비중</th><th>{sk} 모델 비중</th><th>{rk} RAW 모델 비중</th><th>판매 vs RAW</th><th>판정</th><th style="text-align:left">읽기</th></tr>')
    lg = f'<p class="gx-lg">막대: <i style="background:#1d2a5b"></i>{sk} 판매 비중 <i style="background:#7c9cff"></i>{rk} RAW 모델 비중 · 판정은 판매 비중 대비 RAW 모델 비중{(" · 26F 는 진행 중(" + FW_WK + " 누적)") if sk == "26F" else ""}</p>'
    evs = [e for r in blk.get("rows") or [] for e in r.get("evidence") or []]
    return (f'<h3 class="gx-h3">{lab} — {sk} 판매 → {rk} RAW 구성 → {nxt}</h3><div class="gx-tw"><table class="gx-t"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>{lg}'
            + endbox(blk.get("conclusion"), f"{lab} 결론") + ev_list(evs))


def market_table(p, key):
    sk = SEASON_KEY[key][0]
    rows = []
    sold = lambda b: (((b["seasons"].get(sk) or {}).get("sales_by_region") or {}).get("TTL") or {}).get("stor")
    subs = [b for b in sub_order(p) if (b["seasons"].get(sk) or {}).get("market") and sold(b)]   # 그 시즌 판매가 없는 칸은 비중 합에서 뺀다(글의 합계와 같게)
    off = [b for b in sub_order(p) if (b["seasons"].get(sk) or {}).get("market") and not sold(b)]
    tm = sum(((b["seasons"][sk]["market"].get("musinsa") or [0, 0])[1] or 0) for b in subs)
    ti = sum(((b["seasons"][sk]["market"].get("ig") or [0, 0])[1] or 0) for b in subs)
    for b in subs:
        s = b["seasons"][sk]
        mk = s.get("market") or {}
        mu, ig = (mk.get("musinsa") or [None, None])[1], (mk.get("ig") or [None, None])[1]
        sr = share_row(p, sk, b["sub"])
        extra = ""
        if key == "FW":
            mt = b.get("market_trend") or {}
            t = s.get("tmall") or {}
            extra = (f'<td class="sep">{fchg((mt.get("musinsa") or {}).get("chg_pct"))}</td><td>{fchg((mt.get("instagram") or {}).get("chg_pct"))}</td>'
                     f'<td class="sep">{E(t.get("cat") or "")}</td><td>{fchg((t.get("market_month") or {}).get("yoy"))}</td><td>{fchg((t.get("mlb_month") or {}).get("yoy"))}</td>')
        rows.append(f'<tr><td class="nm">{E(b["name_ko"])}<small>{E(bs.sub_type1(b["sub"]))}</small></td><td>{fpct(sr.get("sale_pct"))}</td>'
                    f'<td class="sep">{fnum(mu)}</td><td>{fpct(mu / tm * 100 if tm and mu is not None else None)}</td><td>{fnum(ig)}</td><td>{fpct(ig / ti * 100 if ti and ig is not None else None)}</td>{extra}</tr>')
    head = (f'<tr><th>하위 카테고리</th><th>{sk} MLB 판매 비중</th><th class="sep">무신사 랭킹 상품</th><th>비중</th><th>인스타 게시물</th><th>비중</th>'
            + ('<th class="sep">무신사 최근 4주<small>그 전 4주 대비</small></th><th>인스타 최근 8주<small>그 전 8주 대비</small></th><th class="sep">티몰 칸</th><th>티몰 시장<small>월 · 작년 대비</small></th><th>티몰 MLB<small>월 · 작년 대비</small></th>' if key == "FW" else "")
            + "</tr>")
    tot = f'<tr class="tot"><td class="nm">합계</td><td></td><td class="sep">{fnum(tm)}</td><td></td><td>{fnum(ti)}</td><td></td>{"<td class=sep></td><td></td><td class=sep></td><td></td><td></td>" if key == "FW" else ""}</tr>'
    note = ("S/S 창: 인스타 2/1~8/31 · 무신사 랭킹은 2026-08-06 부터(8월분). 최근 증감·티몰은 F/W 자료라 S/S 에 쓰지 않음." if key == "SS"
            else "F/W 창: 무신사 8/1~ · 인스타 9/1~ · 최근 증감은 11월 기준 · 티몰은 중국 지사 26FW 주간 리포트(W48) 월 매출. 비중은 표 안 하위 카테고리 합 대비.")
    if key == "FW":
        g = p.get("tmall_group") or {}
        note += f" 티몰 {gtxt(p, 'name')} 전체: 시장 {((g.get('market_month') or {}).get('yoy') or 0):+.1f}% · MLB {((g.get('mlb_month') or {}).get('yoy') or 0):+.1f}%(월 · 작년 대비)."
    if off:
        note += " 이 시즌 MLB 판매가 없는 칸은 표·합계에서 뺐다: " + " · ".join(f'{b["name_ko"]}(무신사 {((b["seasons"][sk]["market"].get("musinsa") or [0, 0])[1])}개 · 인스타 {((b["seasons"][sk]["market"].get("ig") or [0, 0])[1])}개)' for b in off) + "."
    return f'<div class="gx-tw"><table class="gx-t"><thead>{head}</thead><tbody>{"".join(rows)}{tot}</tbody></table></div><p class="gx-lg">{E(note)}</p>'


def always_table(p):
    rows = []
    for code, ao in (p.get("always_on") or {}).items():
        for sk, s in ao["seasons"].items():
            for rg, lab in (("KOR", "한국"), ("CHN", "중국"), ("SEA", "동남아"), ("TTL", "전체")):
                st = (s.get("stor") or {}).get(rg) or {}
                o = (s.get("orders") or {}).get(rg) or {}
                ly = (s.get("ly") or {}).get(rg) or {}
                lyst = ly.get("cl_st") if sk.endswith("S") else ly.get("sw_st")
                rows.append(f'<tr{" class=tot" if rg == "TTL" else ""}><td class="nm">{E(sk)} {lab}<small>{"마감" if sk.endswith("S") else f"진행 중 · {FW_WK} 누적"}</small></td><td>{fnum(st.get("stor"))}</td><td>{fnum(st.get("sale"))}</td><td>{fpct(st.get("st"))}</td>'
                            f'<td>{fpct(lyst)}</td><td class="sep">{fnum(o.get("init"))}</td><td>{fnum(o.get("re"))}</td><td>{fpct(o.get("re_share"))}</td></tr>')
        raw = ao.get("raw_models") or {}
        rows.append(f'<tr><td class="nm" colspan="8" style="font-weight:500">RAW 모델 — 27S {raw.get("27S", 0)}개 · 27F {raw.get("27F", 0)}개 ({E(ao.get("name_ko", code))})</td></tr>')
    head = '<tr><th>시즌 · 지역</th><th>입고</th><th>판매</th><th>판매율</th><th>작년 판매율<small>S/S 마감 · F/W 같은 주</small></th><th class="sep">이니셜</th><th>리오더</th><th>리오더 비중</th></tr>'
    return f'<div class="gx-tw"><table class="gx-t"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'


def cards_html(p, an):
    names = {b["sub"]: b["name_ko"] for b in p["subs"]}
    out = []
    for c in an.get("cards") or []:
        lk = ""
        for x in c.get("links") or []:
            if x.get("status") == "완료" and x.get("stem"):
                lk += f'<a href="{E(x["stem"])}.html">{E(x.get("label", x["stem"]))} ↗</a>'
            elif x.get("status") == "이 페이지":
                lk += f'<a href="#{E(x.get("anchor") or "")}">{E(x.get("label", ""))} ↓</a>'
            else:
                lk += f'<span>{E(x.get("label", ""))}<b>{E(x.get("status", ""))}</b></span>'
        q = f'<q>하위 페이지 결론: “{E(c["page_quote"])}”</q>' if c.get("page_quote") else ""
        out.append(f'<div class="gx-card" id="card_{E(c["sub"])}"><h3>{E(names.get(c["sub"], c["sub"]))}<small>{E(bs.sub_type1(c["sub"]))}</small><span class="gx-act a-{E(c.get("action", ""))}">{E(c.get("action", ""))}</span></h3>'
                   f'<p>{E(c.get("line", ""))}</p>{q}<div class="gx-lk">{lk}</div></div>')
    return f'<div class="gx-cards">{"".join(out)}</div>' + ev_list([e for c in an.get("cards") or [] for e in c.get("evidence") or []])


def side(p, an, stem):
    items = []
    for c in an.get("cards") or []:
        for x in c.get("links") or []:
            if x.get("stem") and all(x["stem"] != i[0] for i in items):
                items.append((x["stem"], x.get("label", ""), x.get("status", "")))
    li = "".join((f'<a class="sidei" href="{E(s)}.html">{E(bs.stem_code(s))}<small>{E(l)}</small></a>' if st == "완료"
                  else f'<a class="sidei" style="opacity:.55;pointer-events:none">{E(bs.stem_code(s))}<small>{E(l)} · {E(st)}</small></a>') for s, l, st in items)
    return (f'<aside class="side"><a class="brand" href="index.html" title="전체 카테고리" style="display:block;text-decoration:none">MLB CATEGORY<b>AI 분석 보고서</b></a>'
            f'<div class="grp">GROUP OVERVIEW</div><a class="sidei on" href="{E(stem)}.html">{E(stem)}<small>{E(p["meta"]["name_ko"])} 그룹 개요</small></a>'
            f'<div class="grp">하위 페이지</div>{li}'
            f'<div class="grp">바로가기</div><div class="tb"><a href="index.html">전체 카테고리</a><a href="rounds/index.html">라운드별 기록</a></div></aside>')


def page(stem, an, p, overview="", members=()):
    menu = side(p, an, stem)
    if overview and members:
        menu = ('<button type="button" id="sideToggle" class="stg" aria-label="사이드바 접기">◀</button>'
                '<aside class="side side2"><a class="brand" href="index.html" title="전체 카테고리" '
                'style="display:block;text-decoration:none">MLB CATEGORY<b>AI 분석 보고서</b></a>'
                + bs.side_html(stem, members)
                + '<div class="foot"><a href="rounds/index.html">라운드별 기록 ↗</a>'
                '<a href="index.html">전체 카테고리 ↗</a></div></aside>')
    intro, market = overview if overview else ("", "")
    g = p["meta"]["group"]
    hl = an.get("top") or {}
    tops = ""
    for key in (("FW", "SS") if overview else ("SS", "FW")):
        sk, rk, lab, nxt = SEASON_KEY[key]
        h = hl.get(key) or {}
        if overview:
            tops += (f'<div class="gx-hl"><div class="s">{lab} · {sk} 판매 → {rk} RAW → {nxt} 제안</div>'
                     f'<p class="next">{E(h.get("next", ""))}</p>'
                     f'<details class="brief-more"><summary>{sk} 판매 근거</summary><p>{E(h.get("now", ""))}</p></details></div>')
            continue
        tops += (f'<div class="gx-hl"><div class="s">{lab} · {sk} 판매 → {rk} RAW → {nxt}</div><span class="k">지금 · {sk}{" (진행 중)" if sk == "26F" else ""}</span>'
                 f'<p>{E(h.get("now", ""))}</p><span class="k nx">다음 시즌 · {nxt}</span><p class="next">{E(h.get("next", ""))}</p></div>')
    ins = "".join(f'<div class="card"><b>{E(x.get("type", ""))}</b>{E(x.get("text", ""))}</div>' for x in an.get("insights") or [])
    sh = an.get("share") or {}
    mk = an.get("market") or {}
    ao = an.get("always_on") or {}
    extra = "".join(f'<div id="{E(x.get("id", ""))}"><h3 class="gx-h3">{E(x.get("title", ""))}</h3>{txt_list(x.get("text"))}{endbox(x.get("conclusion"))}'
                    f'{ev_list([e for t in x.get("text") or [] for e in t.get("evidence") or []])}</div>' for x in an.get("extra_sections") or [])
    decs = "".join(f'<div class="gx-dec"><h3><span>{E(d.get("id", ""))}</span>{E(d.get("question", ""))}</h3><div class="gx-opts">'
                   + "".join(f'<span class="{"rec" if o == d.get("recommend") else ""}">{E(o)}</span>' for o in d.get("options") or [])
                   + f'</div><p>{E(d.get("why", ""))}</p></div>' for d in an.get("decisions") or [])
    der = "".join(f'<tr><td>{E(d.get("name", ""))}</td><td><code>{E(d.get("expr", ""))}</code></td><td>{d.get("value")}</td></tr>' for d in an.get("derived") or [])
    n = 0

    def nx():
        nonlocal n
        n += 1
        return n
    body = "".join([
        part(nx(), "c1", "하위 카테고리 비중 표", f"26 판매 · 27 RAW 구성에서 하위 카테고리가 {gtxt(p, 'name')} 안 몇 %인가{gtxt(p, 'always_ex')}",
             share_table(p) + txt_list(sh.get("reading")) + endbox(sh.get("conclusion")) + ev_list([e for t in sh.get("reading") or [] for e in t.get("evidence") or []])),
        part(nx(), "c2", "비중 이동 — 판매 비중 vs RAW 구성 비중", "판매보다 구성이 큰 칸과 작은 칸은",
             shift_table(p, an, "SS") + shift_table(p, an, "FW")),
        part(nx(), "c3", "시장 비교 — 무신사 · 인스타 · 티몰", "시장에서 보이는 비중은 MLB 판매 비중과 같은가",
             market + "".join(f'<h3 class="gx-h3">{SEASON_KEY[k][2]} — {SEASON_KEY[k][0]} 시즌 창</h3>' + market_table(p, k) + txt_list((mk.get(k) or {}).get("text"))
                     + endbox((mk.get(k) or {}).get("conclusion"), f"{SEASON_KEY[k][2]} 결론") + ev_list([e for t in (mk.get(k) or {}).get("text") or [] for e in t.get("evidence") or []]) for k in ("SS", "FW"))),
        part(nx(), "c4", gtxt(p, "always"), "구성 분석 없이 물량 · 판매율 · 이니셜/리오더만",
             always_table(p) + txt_list(ao.get("text")) + endbox(ao.get("conclusion")) + ev_list([e for t in ao.get("text") or [] for e in t.get("evidence") or []])
             + (f'<h3 class="gx-h3" style="margin-top:34px">개요 절</h3>{extra}' if extra else "")),
        part(nx(), "c5", "하위 카테고리별 결론과 페이지", "한 줄 결론 · 세부 구성과 물량은 하위 페이지에서", cards_html(p, an)),
        part(nx(), "c6", "결정할 것", "파란 테두리가 권고안 · 하위 카테고리 사이 비중과 상시 모델 운영만", decs),
    ])
    lim = "".join(f"<li>{E(x.get('text', ''))}</li>" for x in an.get("limits") or [])
    chips = '<a class="ch" href="#top">결론</a>' + "".join(f'<a class="ch" href="#c{i}">{i} {t}</a>' for i, t in enumerate(("비중 표", "비중 이동", "시장", "상시 모델", "하위 카테고리", "결정"), 1)) + '<a class="ch" href="#apx">자료 한계</a>'
    return f"""<!doctype html><html lang="ko" data-theme="light" style="color-scheme:light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(stem)} 카테고리 AI 시트 — {E(p["meta"]["name_ko"])} 그룹 개요</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>{bs.CSS}{GX_CSS}{(bs.BRIEF_CSS + OVERVIEW_CSS) if overview else ""}</style></head><body data-tab="t1" class="{'u47' if overview else ''}">
{menu}
<main>
<nav class="cnav" aria-label="바로가기">{chips}</nav>
<div class="mt mtr">26 판매 × 27 RAW 구성 × 시장 · 기준 {E(an.get("as_of", ""))} · 그룹 개요(하위 카테고리 사이 비중)</div>
<div class="rhead"><div class="bc">ACC / {E(g)} / GROUP OVERVIEW · 26 판매 → 27 RAW 구성 → 다음 시즌(28S · 27F)</div>
<h1><span class="cd">[GRP]</span> {E(GROUP_EN.get(g, g))}<small>{E(p["meta"]["name_ko"])} 그룹 개요</small></h1></div>
<section class="rsec" id="top" style="margin-top:0"><div class="sh"><span class="n">STRATEGY</span><h2 class="sx">27F · 28S</h2></div>
{intro}
<div class="gx-top">{tops}</div>{f'<div class="gx-ins">{ins}</div>' if ins else ""}{ev_list((hl.get("SS") or {}).get("evidence", []) + (hl.get("FW") or {}).get("evidence", []))}</section>
{body}
<section class="rsec apx" id="apx"><div class="sh"><span class="n">APPENDIX</span><h2>자료 한계 · 계산식</h2></div>
<ul class="gx-txt">{lim}</ul>
<details class="fold"><summary><span>계산식</span>차이 · 비율 · 합 {len(an.get("derived") or [])}개</summary><div class="gx-tw" style="box-shadow:none"><table class="gx-t"><thead><tr><th>이름</th><th>식</th><th>값</th></tr></thead><tbody>{der}</tbody></table></div></details>
<p class="note">자료: {E(p["meta"].get("source", ""))} · 규칙: {E(p["meta"].get("rule", ""))} · 팩 생성 {E(p["meta"].get("built_at", ""))}</p></section>
</main></body></html>"""


OVERVIEW_CSS = """
#ptH{background:#1d2a5b;color:#fff;font-weight:700;line-height:1.6}
.brief-item{text-decoration:none;min-width:0}
body.u47 .gx-hl{color:#1d2a5b;background:white}
body.u47 .gx-hl .s{letter-spacing:.03em;color:#51607c;margin-bottom:10px}
body.u47 .gx-hl p{color:#384660}
body.u47 .gx-hl p.next{color:#192649}
body.u47 #c3>.ph .pq{display:none}
.mk-row{grid-template-columns:106px minmax(0,1fr)}
.mk-row a{overflow-wrap:anywhere}
.mk-panel{background:#fff;border-radius:18px}
@media(max-width:640px){.mk-row{grid-template-columns:86px minmax(0,1fr)}}
"""


def write_overviews(out,items,markets):
    from market_panel import GROUP_EXAMPLES, group_overview, COMPARE_CSS, COMPARE_JS
    for stem in GROUP_EXAMPLES:
        an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
        pack = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
        intro = group_overview(stem,pack,items,markets)
        body = page(stem,an,pack,intro,items).replace("</head>", "<style>"+COMPARE_CSS+"</style></head>")
        navigation = """<script>
        if(matchMedia('(max-width:900px)').matches){
          document.querySelector('nav.cnav').insertAdjacentHTML('afterbegin','<a class="ch" href="index.html">전체 목록</a>');
        }
        """ + bs.SIDE_TOGGLE_JS + bs.SIDE_NAV_JS + "</script>"
        body = body.replace("</body>", navigation + bs.PCS_JS + bs.POLITE_JS + COMPARE_JS + "</body>")
        (out / f"{stem}.html").write_text(body,encoding="utf-8")


def main(stems):
    SITE.mkdir(exist_ok=True)
    for stem in stems or ["GRP_HEADWEAR"]:
        an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
        p = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
        (SITE / f"{stem}.html").write_text(page(stem, an, p).replace("</body>", bs.PCS_JS + bs.POLITE_JS + "</body>"), encoding="utf-8")
        print(f"[{stem}] site/{stem}.html")


if __name__ == "__main__":
    main(sys.argv[1:])
