"""이너 라벨링 분석 화면 — analysis/inner/<STEM>.json(inner_labels.py 결과) + 아이템별 해설 원고
analysis/inner/<STEM>_text.json 을 한 장짜리 HTML 로 만든다.

사용: python -X utf8 scripts/inner_page.py TS_28S   → site_round/inner/TS_28S.html
해설 원고의 {축:값:필드} 자리는 계산 결과에서 숫자를 그대로 끌어온다(손으로 숫자를 적지 않는다).
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
E = html.escape


def fmt(v, field):
    if v is None:
        return "–"
    if field in ("cy_stor", "cy_sale", "ny_ord", "kor_sale", "chn_sale", "ly_sale"):
        return f"{v:,.0f}"
    if field.endswith("_n"):
        return f"{int(v)}"
    return f"{v:.1f}" if isinstance(v, float) else str(v)


def build(stem):
    d = json.loads((ROOT / f"analysis/inner/{stem}.json").read_text(encoding="utf-8"))
    T = json.loads((ROOT / f"analysis/inner/{stem}_text.json").read_text(encoding="utf-8"))
    ax = {a["key"]: a for a in d["axes"]}
    se = d["seasons"]
    cy, ly, ny = se["cy"], se["ly"], se["ny"]

    def val(axis, value, field):
        for v in ax[axis]["values"]:
            if v["value"] == value:
                return v.get(field)
        raise KeyError(f"{axis}:{value}")

    def fill(s):
        def rep(m):
            a, v, f = m.group(1), m.group(2), m.group(3)
            if a == "T":
                return fmt(d["totals"][v], v)
            return fmt(val(a, v, f), f)
        s = re.sub(r"\{([A-Z_]+|T):([^:{}]+):?([a-z_]*)\}", rep, s)
        return E(s).replace("[[", "<b>").replace("]]", "</b>")

    imgs = {s["part_cd"]: s for s in d["styles_cy"]}
    imgs.update({s["part_cd"]: {**s, "_ny": 1} for s in d["styles_ny"] if s["part_cd"] not in imgs})

    def styles_html(codes):
        out = []
        for c in codes:
            s = imgs.get(c)
            if not s:
                continue
            sub = (f"{cy} 판매율 {s['st']:.1f}% · 입고 {s['stor']:,.0f}장" if "st" in s and s.get("st") is not None
                   else f"{ny} 발주 {s.get('ord', 0):,.0f}장")
            out.append(f'<figure class="sty"><img loading="lazy" src="{E(s.get("img") or "")}" alt="">'
                       f'<figcaption><b>{E(c)}</b><br>{E(s.get("prdt_nm") or "")}<br><span>{sub}</span></figcaption></figure>')
        return f'<div class="stys">{"".join(out)}</div>' if out else ""

    def head(t):
        h = fill(t)
        return h.replace("때문에, ", "때문에,<br>", 1) if len(t) > 45 else h

    # ── 결론 ──
    top = "".join(f"<li>{fill(x)}</li>" for x in T["top"])
    # ── 발견 카드 ──
    secs = []
    for sec in T["sections"]:
        cards = []
        for c in sec["cards"]:
            rows = "".join(f"<li>{fill(x)}</li>" for x in c["why"])
            cards.append(f'<div class="card {c.get("tone", "")}"><div class="tag">{E(c["tag"])}</div>'
                         f'<h3>{head(c["head"])}</h3><ul>{rows}</ul>'
                         + (f'<p class="act"><b>28S 제안</b> {fill(c["act"])}</p>' if c.get("act") else "")
                         + styles_html(c.get("styles", [])) + "</div>")
        secs.append(f'<section id="{sec["id"]}"><div class="eyebrow">{E(sec["eyebrow"])}</div>'
                    f'<h2>{head(sec["head"])}</h2>' + (f'<p class="lead">{fill(sec["lead"])}</p>' if sec.get("lead") else "")
                    + f'<div class="cards">{"".join(cards)}</div></section>')

    # ── 전체 표 ──
    tabs = []
    order = d["cols"] + [k for k in ax if ax[k]["derived"]]
    for k in order:
        a = ax[k]
        body = []
        for v in a["values"]:
            st = v["cy_st"]
            cls = ""
            if v["cy_n"] >= 3 and st is not None:
                cls = "hi" if st >= d["totals"]["cy_st"] + 5 else "lo" if st <= d["totals"]["cy_st"] - 5 else ""
            gap = None
            if v["ny_ord_share"] is not None and v["cy_sale_share"] is not None and (v["cy_n"] or v["ny_n"]):
                gap = v["ny_ord_share"] - v["cy_sale_share"]
            body.append(
                f'<tr class="{cls}"><td class="v">{E(v["value"])}</td>'
                f'<td>{v["cy_n"] or "–"}</td><td>{fmt(v["cy_stor"] or None, "cy_stor")}</td>'
                f'<td class="st">{fmt(st, "x")}</td><td>{fmt(v.get("cy_med_st"), "x")}</td><td>{fmt(v.get("cy_st_ex_top"), "x")}</td>'
                f'<td>{fmt(v["kor_st"], "x")}</td><td>{fmt(v["chn_st"], "x")}</td>'
                f'<td>{fmt(v["cy_sale_share"] if v["cy_n"] else None, "x")}</td>'
                f'<td>{v["ly_n"] or "–"}</td><td>{fmt(v["ly_st"], "x")}</td>'
                f'<td>{v["ny_n"] or "–"}</td><td>{fmt(v["ny_ord_share"] if v["ny_n"] else None, "x")}</td>'
                f'<td class="{"up" if (gap or 0) >= 3 else "dn" if (gap or 0) <= -3 else ""}">'
                f'{"–" if gap is None else f"{gap:+.1f}"}</td></tr>')
        note = T.get("axis_notes", {}).get(k, "")
        tabs.append(
            f'<details {"open" if k in T.get("open_axes", []) else ""}><summary><b>{E(a["name"])}</b>'
            f' <code>{E(k)}</code>{" · 파생" if a["derived"] else ""}<span class="n">{len(a["values"])}개 값</span></summary>'
            + (f'<p class="note">{fill(note)}</p>' if note else "")
            + '<div class="tw"><table><thead><tr><th rowspan="2">값</th>'
            f'<th colspan="8">{cy} 판매(마감)</th><th colspan="2">{ly} 마감</th><th colspan="3">{ny} 실제 발주</th></tr><tr>'
            '<th>품번</th><th>입고(장)</th><th>판매율</th><th>품번 중앙값</th><th>1위 품번 뺀</th><th>한국</th><th>중국</th><th>판매 비중</th>'
            '<th>품번</th><th>판매율</th><th>품번</th><th>발주 비중</th><th>비중 차이</th></tr></thead><tbody>'
            + "".join(body) + "</tbody></table></div></details>")

    quality = "".join(f"<li>{fill(x)}</li>" for x in T["quality"])
    how = "".join(f"<li>{fill(x)}</li>" for x in T["how"])
    nav = "".join(f'<a class="t" href="#{s["id"]}">{E(s["nav"])}</a>' for s in T["sections"])

    doc = f"""<!doctype html><html lang="ko" data-theme="light" style="color-scheme:light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(T["title"])}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
:root{{--bg:#f5f5f7;--card:#fff;--ink:#1d1d1f;--ink2:#6e6e73;--line:#e5e5ea;--blue:#0071e3;--pos:#008a17;--neg:#d70015;--warn:#b25000;--chip:#f0f0f3}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 "Pretendard Variable",Pretendard,-apple-system,"Malgun Gothic",sans-serif;-webkit-font-smoothing:antialiased}}
a{{color:var(--blue);text-decoration:none}}
.nav{{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 85%,transparent);backdrop-filter:blur(18px);border-bottom:1px solid var(--line)}}
.nav .in{{max-width:1180px;margin:auto;padding:10px 16px;display:flex;gap:6px;align-items:center;overflow-x:auto}}
.nav b{{margin-right:8px;white-space:nowrap}}.nav a.t{{white-space:nowrap;padding:6px 14px;border-radius:99px;color:var(--ink2);font-size:14px}}
.nav a.t:hover{{background:var(--chip);color:var(--ink)}}
.hero{{background:radial-gradient(1200px 500px at 70% -10%,#0a3d91 0,transparent 60%),radial-gradient(900px 400px at 0% 120%,#3a1c71 0,transparent 55%),#000;color:#f5f5f7}}
.hero .in{{max-width:1180px;margin:auto;padding:52px 16px 38px}}
.eyebrow{{font-size:13px;letter-spacing:.08em;color:#8e8e93;text-transform:uppercase}}
.hero h1{{font-size:34px;line-height:1.3;margin:10px 0 18px;letter-spacing:-.02em}}
.hero ul{{margin:0;padding-left:20px;display:grid;gap:8px;font-size:17px;max-width:1040px}}.hero ul b{{color:#fff}}
.hero .meta{{margin-top:22px;font-size:13px;color:#a1a1a6}}
main{{max-width:1180px;margin:auto;padding:12px 16px 80px}}
section{{margin-top:44px}}h2{{font-size:24px;line-height:1.4;margin:6px 0 10px;letter-spacing:-.01em}}
.lead{{color:var(--ink2);margin:0 0 16px;max-width:980px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px}}
.card{{background:var(--card);border-radius:18px;padding:20px 22px;border:1px solid var(--line)}}
.card.pos{{border-top:4px solid var(--pos)}}.card.neg{{border-top:4px solid var(--neg)}}.card.warn{{border-top:4px solid var(--warn)}}.card.info{{border-top:4px solid var(--blue)}}
.card .tag{{font-size:12px;color:var(--ink2);font-weight:600}}
.card h3{{font-size:18px;line-height:1.45;margin:6px 0 10px}}
.card ul{{margin:0;padding-left:18px;display:grid;gap:6px}}
.act{{margin:12px 0 0;padding:10px 12px;background:var(--chip);border-radius:10px}}
.stys{{display:flex;gap:10px;margin-top:14px;overflow-x:auto}}
.sty{{margin:0;width:132px;flex:none;font-size:12px;line-height:1.4;color:var(--ink2)}}
.sty img{{width:132px;height:132px;object-fit:contain;background:#fafafa;border-radius:10px;border:1px solid var(--line)}}
.sty b{{color:var(--ink)}}.sty span{{color:var(--ink)}}
details{{background:var(--card);border:1px solid var(--line);border-radius:14px;margin:10px 0;padding:4px 16px}}
summary{{cursor:pointer;padding:10px 0;font-size:16px}}summary code{{font-size:12px;color:var(--ink2);margin-left:6px}}
summary .n{{float:right;color:var(--ink2);font-size:13px}}
.note{{color:var(--ink2);font-size:14px;margin:0 0 8px}}
.tw{{overflow-x:auto;padding-bottom:10px}}
table{{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}}
th,td{{padding:6px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}}
th{{background:var(--chip);font-weight:600;text-align:center}}td.v{{text-align:left;white-space:normal;min-width:190px}}
tr.hi td.st{{color:var(--pos);font-weight:700}}tr.lo td.st{{color:var(--neg);font-weight:700}}
td.up{{color:var(--blue);font-weight:600}}td.dn{{color:var(--warn);font-weight:600}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 22px}}
.box ul{{margin:0;padding-left:18px;display:grid;gap:6px}}
</style></head><body>
<div class="nav"><div class="in"><b>{E(T["nav_title"])}</b>{nav}<a class="t" href="#all">라벨별 전체 표</a><a class="t" href="#quality">자료 상태</a>
<span style="flex:1"></span><a class="t" href="{E(T["back_href"])}">← {E(T["back_label"])}</a></div></div>
<div class="hero"><div class="in"><div class="eyebrow">{E(T["eyebrow"])}</div><h1>{head(T["headline"])}</h1><ul>{top}</ul>
<div class="meta">{E(T["meta"])}</div></div></div>
<main>
<section id="how"><div class="eyebrow">읽는 법</div><h2>{E(T["how_head"])}</h2><div class="box"><ul>{how}</ul></div></section>
{"".join(secs)}
<section id="all"><div class="eyebrow">라벨별 전체 표</div><h2>{E(T["all_head"])}</h2>
<p class="lead">{fill(T["all_lead"])}</p>{"".join(tabs)}</section>
<section id="quality"><div class="eyebrow">자료 상태</div><h2>{E(T["quality_head"])}</h2><div class="box"><ul>{quality}</ul></div></section>
</main></body></html>"""
    out = ROOT / f"site_round/inner/{stem}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print(f"[{stem}] → {out} ({len(doc):,} bytes)")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        build(s)
