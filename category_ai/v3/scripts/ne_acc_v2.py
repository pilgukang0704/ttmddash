"""12/22 용품 새 판 v2 화면 — 용품은 용품대로(agent/NE_ACC_V2_PLAN.md). ne_acc_r84.fix 마지막에 부른다(용품 페이지만).

  · PART 01 을 '용품 기간 판매 진단'으로 바꾼다: ① 기간 판매 vs 전년 같은 기간(주별 흐름) ② 라이프스타일 × 칸 ③ 모델 ④ 리오더·재고 ⑤ 한국·중국 + 결론
  · PART 03 을 '용품 DNA·회의'로 바꾼다: MLB_DNA 용품 구간 원문(cache/dna_acc/<STEM>.json) + 원고(analysis/new/<STEM>.json acc_v2.dna)의 판매 대조·반영
  · 맨 위 Lifestyle 막대의 호조 = 새 판정(주평균 기간 판매 + 재고 주수)으로(window.__ACCHOT, build_site 가 읽음)
  · 의류와 비교하는 문장·'소진율'을 고친다.
숫자는 review/new/<STEM>_accp.json(ne_acc_period)·<STEM>_calc.json 에서만. 원고 문장은 analysis/new/<STEM>.json 의 acc_v2(없으면 계산값으로 만든 기본 문장).
원고 acc_v2 키: s1~s5(각 {"head": 제목 문장, "note": 해석 1~2문장}), end(결론), p1_q(PART 질문), dna_head, dna:[{"src","says","shows","plan"}], dna_end
"""
import datetime as dt
import html as H
import json
import re
from pathlib import Path

from ne_season import SN as _SN

ROOT = Path(__file__).resolve().parents[1]
RK = {"KOR": "한국", "CHN": "중국", "SEA": "동남아 등"}
n0 = lambda v: f"{int(round(v or 0)):,}"
f1 = lambda v: "—" if v is None else f"{v:.1f}"
E = lambda s: H.escape(str(s or ""), quote=False)


def md(d):
    d = dt.date.fromisoformat(d)
    return f"{d.month}/{d.day}"


def cmp_txt(cy, ly, end="많습니다", end_less="적습니다"):
    """전년보다 2배 이상이면 'n.n배', 아니면 'x.x% 많/적' — 100% 넘는 증감 숫자를 그대로 쓰지 않는다."""
    if not ly:
        return "와 비교할 전년 판매가 없습니다" if end.endswith("다") else "(전년 판매 없음)"
    if cy >= 2 * ly:
        return f"의 {cy / ly:.1f}배{'입니다' if end.endswith('다') else '이고'}"
    g = (cy / ly - 1) * 100
    return f"보다 {abs(g):.1f}% {end if g >= 0 else end_less}"


def updown(g, a="많고", b="적고"):
    return a if (g or 0) >= 0 else b


def _load(stem):
    rv = ROOT / "review/new"
    A = json.loads((rv / f"{stem}_accp.json").read_text(encoding="utf-8"))
    C = json.loads((rv / f"{stem}_calc.json").read_text(encoding="utf-8"))
    nf = ROOT / "analysis/new" / f"{stem}.json"
    N = json.loads(nf.read_text(encoding="utf-8")) if nf.exists() else {}
    df = ROOT / "cache/dna_acc" / f"{stem}.json"
    D = json.loads(df.read_text(encoding="utf-8")) if df.exists() else {"rows": []}
    pk = json.loads((ROOT / "new/r79/override/packs" / f"{stem}.json").read_text(encoding="utf-8"))
    ax = {a["key"]: a["name"] for a in pk["internal"].get("axes") or []}
    axn = (ax.get(A["cell_axis"]) or "세부 라벨").split("(")[0].strip()
    vf = ROOT / "analysis/new/acc_v2" / f"{stem}.json"   # 품목 분석 원고(에이전트) — 원고 생성기를 다시 돌려도 남게 따로 둔다
    T = json.loads(vf.read_text(encoding="utf-8")) if vf.exists() else (N.get("acc_v2") or {})
    A["_img"] = {s["part_cd"]: s.get("img") for s in pk["internal"]["styles"]["cy_all"] if s.get("img")}   # 모델 표 사진(사진 우선)
    return A, C, _times(T), D, axn, N


_END = {"습니다": "입니다", "고": "이고", "으며": "이며", "아": "여서", "은": "인"}


def _times(o):
    """원고의 'A보다 593.5% 많습니다'(증가가 100% 이상) → 'A의 6.9배입니다' — 100% 넘는 증감을 배수로(계산은 1 + n/100)."""
    if isinstance(o, dict):
        return {k: _times(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_times(v) for v in o]
    if isinstance(o, str):
        return re.sub(r"보다 (\d{3,}(?:\.\d)?)% 많(습니다|고|으며|아|은)",
                      lambda m: f"의 {1 + float(m.group(1)) / 100:.1f}배{_END[m.group(2)]}", o)
    return o


def windows(A, r="KOR"):
    R = A["regions"][r]["window"]
    start = "9/1" if _SN.fw else "3/1"
    cy = f"{start}~{md(R['cy'][1])}" + (", 전주까지" if not A["closed"] else "")
    ly = f"{start}~{md(R['ly_same'][1])}"
    return cy, ly


CSS = """<style id="accv2css">
#accv2 .ah{font-size:12.5px;color:#6b7280;margin:4px 0 10px}
#accv2 table.at{width:100%;border-collapse:collapse;font-size:13px;margin:8px 0 4px}
#accv2 table.at th,#accv2 table.at td{border-bottom:1px solid #eef0f3;padding:6px 8px;text-align:right;white-space:nowrap}
#accv2 table.at th:first-child,#accv2 table.at td:first-child{text-align:left;white-space:normal}
#accv2 table.at th{color:#6b7280;font-weight:600;background:#f8fafc}
#accv2 .cl{display:inline-block;padding:1px 7px;border-radius:9px;font-size:11.5px;font-weight:700}
#accv2 .cl.h{background:#dcfce7;color:#166534}#accv2 .cl.b{background:#f1f5f9;color:#475569}#accv2 .cl.d{background:#fee2e2;color:#991b1b}
#accv2 .wk{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:10px 0}
#accv2 .wk .bx{border:1px solid #e5e7eb;border-radius:10px;padding:10px 12px;background:#fff}
#accv2 .wk .lg{font-size:12px;color:#6b7280}#accv2 .wk .lg i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin:0 4px 0 8px}
#accv2 .kg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:10px 0}
#accv2 .kg .k{border:1px solid #e5e7eb;border-radius:10px;padding:10px 12px;background:#fff}
#accv2 .kg .k .l{font-size:12px;color:#6b7280}#accv2 .kg .k .v{font-size:20px;font-weight:800;margin:2px 0}#accv2 .kg .k .s{font-size:12px;color:#6b7280}
#accv2 table.at.tx td,#accv2 table.at.tx th{text-align:left;white-space:normal;vertical-align:top;line-height:1.55}
#accv2 .mm{display:flex;gap:10px;align-items:center}#accv2 .mm img{width:56px;height:56px;object-fit:cover;border-radius:8px;border:1px solid #eef0f3;background:#f8fafc;flex:none}
#accv2 .sub{color:#6b7280;font-size:12px}
#accv2 .scr{overflow-x:auto}
@media(max-width:900px){#accv2 .wk,#accv2 .kg{grid-template-columns:minmax(0,1fr)}}
</style>"""


def cls_tag(c):
    k = {"호조": "h", "보통": "b", "부진": "d"}.get(c, "b")
    return f'<span class="cl {k}">{E(c or "—")}</span>'


def svg_week(W, key_cy="cy", key_ly="ly"):
    ys = [x[key_cy] or 0 for x in W] + [x[key_ly] or 0 for x in W]
    mx = max(ys + [1])
    w, h, pad = 520, 150, 6
    n = max(1, len(W) - 1)
    pt = lambda i, v: f"{pad + i * (w - 2 * pad) / n:.1f},{h - pad - (v or 0) / mx * (h - 2 * pad):.1f}"
    cy = " ".join(pt(i, x[key_cy]) for i, x in enumerate(W))
    ly = " ".join(pt(i, x[key_ly]) for i, x in enumerate(W))
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="150" preserveAspectRatio="none" role="img">'
            f'<polyline points="{ly}" fill="none" stroke="#9ca3af" stroke-width="2" stroke-dasharray="5 4"/>'
            f'<polyline points="{cy}" fill="none" stroke="#1d4ed8" stroke-width="2.5"/></svg>')


def build_p1(stem, A, C, T, axn):
    S, LY, PL = _SN.sales, _SN.ly, _SN.plan
    cyw, lyw = windows(A)
    RG = A["regions"]
    K, Ch = RG["KOR"], RG["CHN"]
    it = lambda R: R["item"]
    sale = lambda R: (it(R)["cy"] or {}).get("sale") or 0
    lsale = lambda R: (it(R)["ly_same"] or {}).get("sale") or 0
    g = lambda R: it(R)["growth"]
    out = []

    # ① 기간 판매
    def gtxt(R, end=False):
        if g(R) is None:
            return f"{n0(sale(R))}pcs입니다(전년 같은 기간 판매 없음)" if end else f"{n0(sale(R))}pcs(전년 같은 기간 판매 없음)"
        return f"{n0(sale(R))}pcs로 {LY} 같은 기간 {n0(lsale(R))}pcs{cmp_txt(sale(R), lsale(R), '많' + ('습니다' if end else '고'), '적' + ('습니다' if end else '고'))}"
    h1 = T.get("s1", {}).get("head") or f"{S} 기간 판매({cyw})는 한국 {gtxt(K)}, 중국은 {gtxt(Ch, True)}"
    comp = []
    for r in ("KOR", "CHN"):
        R = RG[r]
        if it(R)["models_ly"] < 3 or (lsale(R) and sale(R) / lsale(R) > 4):
            comp.append(f"{RK[r]}은 {LY} 같은 기간 판매 모델이 {it(R)['models_ly']}개, {S}는 {it(R)['models_cy']}개라 증감은 구성 차이가 큽니다")
    kp = []
    for r in ("KOR", "CHN"):
        R = RG[r]; a = it(R)["cy"] or {}
        kp.append(f'<div class="k"><div class="l">{RK[r]} {S} 기간 판매({cyw})</div><div class="v">{n0(sale(R))}pcs</div>'
                  f'<div class="s">{LY} 같은 기간({lyw}) {n0(lsale(R))}pcs · {("+" if (g(R) or 0) >= 0 else "")}{f1(g(R))}%</div></div>')
    for r in ("KOR", "CHN"):
        R = RG[r]; a = it(R)["cy"] or {}
        kp.append(f'<div class="k"><div class="l">{RK[r]} 최근 4주 판매</div><div class="v">{n0(it(R)["last4"])}pcs</div>'
                  f'<div class="s">{LY} 같은 4주 {n0(it(R)["last4_ly"])}pcs · 재고 주수 {f1(a.get("woc"))}주 · 판매율(보조) {f1(a.get("st"))}%</div></div>')
    pts = []
    for r in ("KOR", "CHN"):
        R = RG[r]; a = it(R)["cy"] or {}
        if not a:
            continue
        lg = it(R)["last4_growth"]
        pts.append(f"{RK[r]} 모델 한 주당 판매는 {f1(a.get('wk_avg'))}pcs이고, 최근 4주 판매 {n0(it(R)['last4'])}pcs는 {LY} 같은 4주 {n0(it(R)['last4_ly'])}pcs"
                   + cmp_txt(it(R)['last4'] or 0, it(R)['last4_ly'] or 0) + ".")
    if A["closed"]:
        pts.append(f"{S}는 마감 시즌이라 기간 판매는 창 끝({md(K['window']['cy'][1])}) 기준입니다.")
    else:
        pts.append(f"{S}는 진행 중이라 전주({md(K['window']['cy'][1])})까지 판매를 {LY} 같은 주차({md(K['window']['ly_same'][1])})까지와 비교합니다. 동남아 등은 자료가 1주 늦어 한 주 앞 기준입니다.")
    wk = "".join(f'<div class="bx"><b>{RK[r]} 주별 판매</b><div class="lg"><i style="background:#1d4ed8"></i>{S}<i style="background:#9ca3af"></i>{LY} 같은 주차</div>{svg_week(RG[r]["weekly"])}</div>' for r in ("KOR", "CHN"))
    out.append(f'''<div class="sec" id="a1s1"><h3 class="sec-h"><span class="sk">①</span>{E(h1)}</h3>
<p class="sec-d">{E(T.get("s1", {}).get("note") or "")}</p>
<div class="kg">{"".join(kp)}</div><ul class="sec-pt">{"".join(f"<li>{E(x)}</li>" for x in pts + comp)}</ul>
<details class="sec-ev"><summary>주별 판매 흐름 — {S} vs {LY} 같은 주차</summary><div class="wk">{wk}</div></details></div>''')

    # ② 라이프스타일 × 칸
    def tbl(R, rows, key):
        tot = sale(R)
        tr = []
        for o in rows:
            a, b = o.get("cy") or {}, o.get("ly_same") or {}
            if not a and not b:
                continue
            nm = o["lifestyle"] if key == "l" else f'{o["lifestyle"]} × {o["cell"]}'
            gr = o.get("growth")
            tr.append(f'<tr><td>{E(nm)}</td><td>{n0(a.get("sale"))}</td><td>{f1(o.get("share"))}%</td><td>{n0(b.get("sale"))}</td>'
                      f'<td>{("—" if gr is None else ("+" if gr >= 0 else "") + f1(gr) + "%")}</td><td>{a.get("n", 0)}</td><td>{f1(a.get("wk_avg"))}</td><td>{f1(a.get("woc"))}</td><td>{cls_tag(a.get("class")) if a else "—"}</td><td class="sub">{f1(a.get("st"))}%</td></tr>')
        return (f'<div class="scr"><table class="at"><tr><th>{"라이프스타일" if key == "l" else "칸(라이프스타일 × " + E(axn) + ")"}</th><th>기간 판매</th><th>비중</th><th>{LY} 같은 기간</th><th>증감</th><th>모델</th>'
                f'<th>모델 한 주당 판매</th><th>재고 주수</th><th>판정</th><th>판매율(보조)</th></tr>{"".join(tr)}</table></div>')
    cK = [o for o in K["cells"] if o.get("cy")]
    top = max(cK, key=lambda o: o["cy"]["sale"] or 0) if cK else None
    fast = max([o for o in cK if (o["cy"].get("n") or 0) >= 1], key=lambda o: o["cy"].get("wk_avg") or 0) if cK else None
    h2 = T.get("s2", {}).get("head") or (
        (f"라이프스타일 × {axn} 칸 — 한국 기간 판매의 {f1(top['share'])}%는 {top['lifestyle']} × {top['cell']} 칸이었고, 모델 한 주당 판매는 {fast['lifestyle']} × {fast['cell']} 칸이 {f1(fast['cy']['wk_avg'])}pcs로 가장 많았습니다")
        if top and fast else f"라이프스타일 × {axn} 칸별 기간 판매")
    out.append(f'''<div class="sec" id="a1s2"><h3 class="sec-h"><span class="sk">②</span>{E(h2)}</h3>
<p class="sec-d">{E(T.get("s2", {}).get("note") or "")}</p>
<p class="ah">판정 = 모델 한 주당 기간 판매가 같은 품목·지역 스타일 가운데값(한국 {f1(K["medians"]["wk_avg"])}pcs · 중국 {f1(Ch["medians"]["wk_avg"])}pcs) 이상이고 재고 주수가 가운데값(한국 {f1(K["medians"]["woc"])}주 · 중국 {f1(Ch["medians"]["woc"])}주) 미만이면 호조, 둘 다 반대면 부진입니다. 판매율은 보조로만 적습니다.</p>
<details class="sec-ev" open><summary>한국 — 라이프스타일 · 칸</summary>{tbl(K, K["lifestyles"], "l")}{tbl(K, K["cells"], "c")}</details>
<details class="sec-ev"><summary>중국 — 라이프스타일 · 칸</summary>{tbl(Ch, Ch["lifestyles"], "l")}{tbl(Ch, Ch["cells"], "c")}</details></div>''')

    # ③ 모델
    def mtab(r, k=10):
        xs = [s for s in A["styles"] if r in s["regions"]]
        xs.sort(key=lambda s: -(s["regions"][r]["sale"] or 0))
        IM = A.get("_img") or {}
        tr = "".join(f'<tr><td><div class="mm">{(chr(60) + "img src=" + chr(34) + E(IM[s["part_cd"]]) + chr(34) + " loading=lazy referrerpolicy=no-referrer" + chr(62)) if IM.get(s["part_cd"]) else ""}<div>{E(s["prdt_nm"])}({E(s["part_cd"])})<br><span class="sub">{E(s["lifestyle"])} × {E(s["cell"])}</span></div></div></td><td>{n0(m["sale"])}</td><td>{m["weeks"]}</td><td>{f1(m["wk_avg"])}</td>'
                     f'<td>{f1(m["woc"]) if not m.get("no_recent_sale") else "판매 없음"}</td><td>{n0(m.get("carry_sale"))}</td><td>{cls_tag(m["class"])}</td><td class="sub">{f1(m["st"])}%</td></tr>'
                     for s in xs[:k] for m in [s["regions"][r]])
        return (f'<div class="scr"><table class="at"><tr><th>모델(품번)</th><th>기간 판매</th><th>판매 주수</th><th>주평균 판매</th><th>재고 주수</th><th>이월 재고 판매</th><th>판정</th><th>판매율(보조)</th></tr>{tr}</table></div>')
    xs = sorted([s for s in A["styles"] if "KOR" in s["regions"]], key=lambda s: -(s["regions"]["KOR"]["sale"] or 0))
    t1 = xs[0] if xs else None
    hotK = sum(1 for s in A["styles"] if (s["regions"].get("KOR") or {}).get("class") == "호조")
    hotC = sum(1 for s in A["styles"] if (s["regions"].get("CHN") or {}).get("class") == "호조")
    tshare = (t1["regions"]["KOR"]["sale"] / sale(K) * 100) if t1 and sale(K) else None
    h3 = T.get("s3", {}).get("head") or (f"모델 — 한국 기간 판매 1위 {t1['prdt_nm']}({t1['part_cd']})는 {n0(t1['regions']['KOR']['sale'])}pcs로 한국 기간 판매의 {f1(tshare)}%였고, 호조 모델은 한국 {hotK}개 · 중국 {hotC}개입니다" if t1 else "모델별 기간 판매")
    chg = A.get("class_changes") or []
    out.append(f'''<div class="sec" id="a1s3"><h3 class="sec-h"><span class="sk">③</span>{E(h3)}</h3>
<p class="sec-d">{E(T.get("s3", {}).get("note") or "")}</p>
<details class="sec-ev" open><summary>한국 기간 판매 상위 10개 모델</summary>{mtab("KOR")}</details>
<details class="sec-ev"><summary>중국 기간 판매 상위 10개 모델</summary>{mtab("CHN")}</details>
<p class="ah">이월 재고 판매 = 창 시작 재고(전 시즌 품번)에서 팔린 몫(추정). 판정 기준을 판매율에서 주평균 기간 판매로 바꾸면서 판정이 바뀐 스타일·지역은 {len(chg)}건입니다.</p></div>''')

    # ④ 리오더·재고
    I = C["plan"]["acc"].get("init") or {}
    lost = {r: sum((s["regions"].get(r) or {}).get("lost") or 0 for s in A["styles"]) for r in ("KOR", "CHN")}
    lwk = {r: sum(1 for s in A["styles"] if (s["regions"].get(r) or {}).get("out_weeks")) for r in ("KOR", "CHN")}
    ltxt = (f"품절 손실(재고가 최근 4주 평균 판매보다 적었던 주에 못 판 수량, 추정)은 한국 {n0(lost['KOR'])}pcs({lwk['KOR']}개 모델) · 중국 {n0(lost['CHN'])}pcs({lwk['CHN']}개 모델)입니다."
            if lost["KOR"] or lost["CHN"] else "재고가 최근 4주 평균 판매보다 적었던 주가 없어, 품절로 못 판 수량은 한국·중국 모두 없습니다.")
    rows4, pts4 = [], []
    for r in ("KOR", "CHN"):
        x = I.get(r) or {}
        sl = x.get("sell") or {}
        a = it(RG[r])["cy"] or {}
        if not x.get("init"):
            continue
        rows4.append(f'<tr><td>{RK[r]}</td><td>{n0(x.get("init"))}</td><td>{n0(x.get("re"))}</td><td>{f1(x.get("re_share"))}%</td><td>{n0(sale(RG[r]))}</td>'
                     f'<td>{f1(sl.get("last"))}%</td><td>{(str(sl["wk_100"]) + "주차") if sl.get("wk_100") else "—"}</td><td>{f1(a.get("woc"))}</td><td>{n0(lost[r])}</td></tr>')
        pts4.append(f"{RK[r]} 기간 판매는 이니셜 대비 {f1(sl.get('last'))}%(이니셜 {n0(x.get('init'))}pcs)이고, 리오더는 이니셜+리오더의 {f1(x.get('re_share'))}%입니다"
                    + (f"({sl['wk_100']}주차에 이니셜을 넘었습니다)." if sl.get("wk_100") else "."))
    h4 = T.get("s4", {}).get("head") or (pts4[0].rstrip(".") if pts4 else "리오더·재고")
    out.append(f'''<div class="sec" id="a1s4"><h3 class="sec-h"><span class="sk">④</span>{E(h4)}</h3>
<p class="sec-d">{E(T.get("s4", {}).get("note") or "")}</p>
<ul class="sec-pt">{"".join(f"<li>{E(x)}</li>" for x in pts4[1:])}<li>용품은 리오더를 이어 가므로 이니셜 대비 판매는 100%를 넘을 수 있습니다. 판매율(입고 대비)과는 다른 지표입니다.</li>
<li>{E(ltxt)}</li></ul>
<div class="scr"><table class="at"><tr><th>지역</th><th>이니셜</th><th>리오더</th><th>리오더 비중</th><th>기간 판매</th><th>이니셜 대비 판매</th><th>이니셜을 넘은 주</th><th>재고 주수</th><th>품절 손실</th></tr>{"".join(rows4)}</table></div></div>''')

    # ⑤ 한국·중국
    tc = lambda R: max([o for o in R["cells"] if o.get("cy")], key=lambda o: o["cy"]["sale"] or 0, default=None)
    k1, c1 = tc(K), tc(Ch)
    h5 = T.get("s5", {}).get("head") or (
        f"한국·중국 — 한국 기간 판매는 {LY} 같은 기간{cmp_txt(sale(K), lsale(K), '많고', '적고')}, 중국은{cmp_txt(sale(Ch), lsale(Ch))}"
        + (f". 판매 1위 칸은 한국 {k1['lifestyle']} × {k1['cell']}, 중국 {c1['lifestyle']} × {c1['cell']}입니다" if k1 and c1 else ""))
    tr5 = []
    for r in ("KOR", "CHN"):
        R_ = RG[r]; a = it(R_)["cy"] or {}; c = tc(R_)
        hot = sum(1 for s in A["styles"] if (s["regions"].get(r) or {}).get("class") == "호조")
        tr5.append(f'<tr><td>{RK[r]}</td><td>{n0(sale(R_))}</td><td>{n0(lsale(R_))}</td><td>{("—" if g(R_) is None else ("+" if g(R_) >= 0 else "") + f1(g(R_)) + "%")}</td>'
                   f'<td>{it(R_)["models_cy"]}개 ({LY} {it(R_)["models_ly"]}개)</td><td>{f1(a.get("wk_avg"))}</td><td>{f1(a.get("woc"))}</td><td>{hot}개</td>'
                   f'<td>{E(c["lifestyle"] + " × " + c["cell"]) if c else "—"}<br><span class="sub">{f1(c["share"]) if c else "—"}%</span></td><td class="sub">{f1(a.get("st"))}%</td></tr>')
    out.append(f'''<div class="sec" id="a1s5"><h3 class="sec-h"><span class="sk">⑤</span>{E(h5)}</h3>
<p class="sec-d">{E(T.get("s5", {}).get("note") or "")}</p>
<div class="scr"><table class="at"><tr><th>지역</th><th>기간 판매</th><th>{LY} 같은 기간</th><th>증감</th><th>판매 모델</th><th>모델 한 주당 판매</th><th>재고 주수</th><th>호조 모델</th><th>판매 1위 칸(비중)</th><th>판매율(보조)</th></tr>{"".join(tr5)}</table></div></div>''')
    end = T.get("end") or ""
    if end:
        out.append(f'<div id="a1end" class="sec"><h3 class="sec-h">판매 진단 결론</h3><p class="sec-d">{E(end)}</p></div>')
    q = T.get("p1_q") or f"{cyw} 기간에 무엇이 얼마나 팔렸고, {LY} 같은 기간과 무엇이 달랐나?"
    title = f"{S} 기간 판매 리뷰 — {cyw}, {LY} 같은 기간 대비"
    return title, q, "\n".join(out)


def build_p3(stem, A, C, T, D):
    rows = T.get("dna") or []
    src = D.get("rows") or []
    if rows:
        tr = "".join(f'<tr><td>{E(x.get("src"))}</td><td>{E(x.get("says"))}</td><td>{E(x.get("shows"))}</td><td>{E(x.get("plan"))}</td></tr>' for x in rows)
        tb = f'<div class="scr"><table class="at tx"><tr><th style="width:16%">회의(날짜)</th><th>회의가 말한 것</th><th>판매가 보여 준 것</th><th>{_SN.plan} 반영</th></tr>{tr}</table></div>'
    elif src:
        tr = "".join(f'<tr><td>{E(x["dt"])} {E(x["meeting"])}{(" · " + E(x["section"])) if x["section"] else ""}</td><td>{E(" ".join(x["lines"][:3]))}</td></tr>' for x in src[:8])
        tb = f'<div class="scr"><table class="at tx"><tr><th style="width:22%">회의(날짜)</th><th>회의가 말한 것</th></tr>{tr}</table></div>'
    else:
        tb = f'<p class="sec-d">회장님 주간회의 기록(2026년 1~12월)에 이 품목을 다룬 용품 구간이 없습니다. 그래서 이 페이지는 DNA 대조 없이 판매·시장 근거로만 정했습니다.</p>'
    head = T.get("dna_head") or (f"용품 회의 — {D.get('n_hit', 0)}개 구간이 이 품목을 다뤘고, 판매와 나란히 놓았습니다" if src else "용품 회의 — 이 품목을 다룬 구간이 없습니다")
    raw = "".join(f'<li><b>{E(x["dt"])} {E(x["meeting"])}{(" · " + E(x["section"])) if x["section"] else ""}</b> — {E(" / ".join(x["lines"][:4]))}</li>' for x in src[:10])
    end = T.get("dna_end") or ""
    return (f'''<div class="sec" id="a3s1"><h3 class="sec-h"><span class="sk">①</span>{E(head)}</h3>
<p class="ah">출처 = 회장님 주간회의 기록 중 {E({"HEADWEAR": "모자", "SHOES": "신발", "BAG": "가방", "ETC_ACC": "기타 용품"}.get(D.get("group"), "용품"))} 구간(상품·실적·상품 운영·시장·브랜드 전략 주제만, AI 개발 이야기 제외).</p>
{tb}{f'<details class="sec-ev"><summary>회의 원문 요지 {min(len(src), 10)}개</summary><ul class="sec-pt">{raw}</ul></details>' if src else ''}</div>'''
            + (f'<div id="a3end" class="sec"><h3 class="sec-h">용품 DNA·회의 결론</h3><p class="sec-d">{E(end)}</p></div>' if end else ""))


# 의류와 비교하는 문장·소진율 — HTML 원문(자료 JSON 포함)과 화면 글자 모두
TEXT_FIX = [
    (r"ACC는 의류 전체 아이템과 비교하는 표가 없고\(이 카테고리만 있음\), 중국 지사 스타일 카드는 의류 전용 — 지사 주간 리포트의", "중국 지사 주간 리포트의"),
    (r"(?:용품|가방|신발)은 의류 DNA 사양 기준(?:\(그래픽·핏·소재\))?을 쓰지 않기 때문에, ", "용품 DNA는 회의 원문으로 대조하기 때문에, "),
    (r"(?:용품|신발)은 의류처럼 라벨값 하나씩 평균과 비교하지 않고, ", ""),
    (r"'(\d\d[SF]) 기간 판매율'과 '재고 주수", r"'\1 주평균 기간 판매'와 '재고 주수"),
    (r"판매율이 가운데값 이상이고 재고 주수가", "주평균 기간 판매가 가운데값 이상이고 재고 주수가"),
    (r"판매율이 가운데값보다 낮고 재고 주수가", "주평균 기간 판매가 가운데값보다 적고 재고 주수가"),
    (r" 전용 라벨 기준이 아직 없어 의류 공통 라벨 기준으로 계산했습니다\(RAW의 아이템별 구분 칸 두 개는 아이템마다 뜻이 달라 쓰지 않았고, 가격대는 넓은 구간으로 묶었습니다\)",
     " 라벨은 RAW 공통 라벨 칸으로 계산했습니다(아이템마다 뜻이 다른 구분 칸 두 개는 쓰지 않았고, 가격대는 넓은 구간으로 묶었습니다)"),
    (r"공통 기준표에는 의류 축\(핏·기장\)만 있어 신발 굽 높이를 시장과 같은 기준으로 비교하지 못했습니다\.", "시장 비교 표에 굽 높이 기준이 없어, 굽 높이는 시장과 같은 기준으로 비교하지 못했습니다."),
    (r"공통 기준 표\(핏 슬림·레귤러·여유, 기장 크롭~롱\)는 의류 축이라 햇에는 MLB·무신사·인스타·경쟁사 값이 모두 비어 있습니다\.", "핏·기장 비교 표는 햇에 맞는 값이 없어 쓰지 않았습니다."),
    (r"라이프스타일 정의를 [^.<\"]*? 라벨 기준으로 옮겨 (\S+) 모델을 하나씩 점검했습니다\.", r"용품 회의 원문(회장님 주간회의 기록)과 판매를 나란히 놓고 \1 구성을 점검했습니다."),
    (r"라이프스타일 정의를 \S+ 라벨 기준으로 옮겨 모델마다 확인했습니다\. Sportive는 DNA 정의가 얇아 점검하지 않았습니다\. DNA 수치\(27FW 전략서\)는 방향 비교로만 씁니다\.", "용품 회의 원문(회장님 주간회의 기록)과 판매를 나란히 놓고 모델마다 확인했습니다."),
    (r"(\d+)주 소진으로", r"\1주 이니셜 대비 판매로"), (r"(\d+)주 소진도", r"\1주 이니셜 대비 판매도"), (r"(\d+)주 소진을", r"\1주 이니셜 대비 판매를"),
    (r"(\d+)주 (한국 |중국 )?소진 (\d)", r"\1주 \2이니셜 대비 판매 \3"), (r"(\S+) 소진 (\d+\.\d%)", r"\1 이니셜 대비 판매 \2"), (r"50% 소진 (\d+)주", r"이니셜 대비 판매 50% 도달 \1주"),
    (r"(\d+)주 소진(?=\s|$)", r"\1주 이니셜 대비 판매"),
    (r"재고가 소진되어", "재고가 다 팔려"), (r"물량이 소진됐습니다", "물량이 다 팔렸습니다"), (r" 소진을 늦췄습니다", " 판매 속도를 늦췄습니다"),
    (r"소진 곡선", "이니셜 대비 판매 곡선"), (r"주별 소진", "주별 이니셜 대비 판매"),
    (r"소진율은", "이니셜 대비 판매는"), (r"소진율이", "이니셜 대비 판매가"), (r"소진율을", "이니셜 대비 판매를"), (r"소진율과", "이니셜 대비 판매와"),
    (r"소진율", "이니셜 대비 판매"),
    (r"(\d+)주 소진은 느렸습니다", r"\1주 이니셜 대비 판매는 느렸습니다"), (r"소진은", "이니셜 대비 판매는"), (r"소진이", "이니셜 대비 판매가"),
    (r"소진 속도", "이니셜 대비 판매 속도"),
    (r"(\d+)주 소진 ", r"\1주 이니셜 대비 판매 "),
]


def text_fix(s):
    for a, b in TEXT_FIX:
        s = re.sub(a, b, s)
    return s


def fix(html, js, stem):
    A, C, T, D, axn, N = _load(stem)
    title, q, p1 = build_p1(stem, A, C, T, axn)
    p3 = build_p3(stem, A, C, T, D)
    html = text_fix(html)
    js = text_fix(js)
    # 맨 위 Lifestyle 막대의 호조(build_site 가 window.__ACCHOT 를 읽는다)
    by = {}
    for s in A["styles"]:
        if any((s["regions"].get(r) or {}).get("class") == "호조" for r in ("KOR", "CHN")):
            by[s["lifestyle"]] = by.get(s["lifestyle"], 0) + 1
    hot = dict(by=by, n=sum(by.values()), rule=f"한국·중국 중 한 곳 이상에서 모델 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만인 {_SN.sales} 모델")
    html = html.replace("<head>", "<head><script>window.__ACCHOT=" + json.dumps(hot, ensure_ascii=False) + ";</script>", 1)
    P1 = json.dumps(p1, ensure_ascii=False).replace("</", "<\\/")
    P3 = json.dumps(p3, ensure_ascii=False).replace("</", "<\\/")
    TF = json.dumps([[a, b] for a, b in TEXT_FIX], ensure_ascii=False).replace("</", "<\\/")
    js += CSS + ("<script>(function(){var P1=" + P1 + ",P3=" + P3 + ",T1=" + json.dumps(title, ensure_ascii=False) + ",Q1=" + json.dumps(q, ensure_ascii=False) + ",TF=" + TF + ";"
                 "function fx(root){var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),n;while((n=w.nextNode())){var t=n.nodeValue,u=t;TF.forEach(function(p){u=u.replace(new RegExp(p[0],'g'),p[1].replace(/\\\\(\\d)/g,'$$$1'));});if(u!==t)n.nodeValue=u;}}"
                 "function go(){var c1=document.getElementById('c1');if(!c1||c1.dataset.accv2)return;c1.dataset.accv2='1';"
                 "var ph=c1.querySelector('.ph');if(ph){var h=ph.querySelector('h2');if(h)h.textContent=T1;var q=ph.querySelector('.pq');if(q)q.textContent=Q1;}"
                 "['c1s1','c1s2','c1s3','c1s4','c1lab','v2s','subsec','end_sales'].forEach(function(id){var e=document.getElementById(id);if(e)e.remove();});"
                 "var box=document.createElement('div');box.id='accv2';box.innerHTML=P1;(ph||c1.firstChild).insertAdjacentElement('afterend',box);"
                 "var c4=document.getElementById('c4');if(c4){var p4=c4.querySelector('.ph');if(p4){var h4=p4.querySelector('h2');if(h4)h4.textContent='용품 DNA·회의와 '+" + json.dumps(_SN.plan, ensure_ascii=False) + "+' 구성';var q4=p4.querySelector('.pq');if(q4)q4.textContent='용품 회의에서 이 품목에 대해 무엇을 말했고, 판매는 무엇을 보여 줬나?';}"
                 "[].slice.call(c4.children).forEach(function(e){if(e!==p4&&!e.classList.contains('rsA'))e.remove();});var b3=document.createElement('div');b3.id='accv2';b3.innerHTML=P3;(p4||c4.firstChild).insertAdjacentElement('afterend',b3);}"
                 "fx(document.body);document.body.setAttribute('data-accv2','1');}"
                 "var t0=Date.now(),iv=setInterval(function(){if(document.body.getAttribute('data-r84')==='1'||Date.now()-t0>12000){clearInterval(iv);try{go();}catch(e){console.error(e);}}},20);"
                 "document.addEventListener('toggle',function(){setTimeout(function(){fx(document.body);},60);},true);})();</script>")
    return html, js
