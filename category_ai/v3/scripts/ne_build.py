"""12/18 새 판 화면 — analysis/new/<STEM>.json + review/new/<STEM>_calc.json + packs/<STEM>.json → new/<STEM>.html (로컬 검토용, 게시 안 함).
숫자 검사: 블록 문장 속 숫자가 그 블록 근거(ev) 값과 하나도 안 맞으면 빌드를 멈춘다(nocheck 블록 제외, 시즌·날짜·연도 숫자 제외).
  python scripts/ne_build.py TS_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
esc = lambda s: html.escape(re.sub(r"·(Heavy|Light)\)", ")", str(s if s is not None else "")))
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\d])")
SKIPNUM = re.compile(r"^\d{2}[SF]$")


def vals(ev):
    out = set()
    for e in ev:
        v = e.get("value")
        if isinstance(v, (int, float)):
            for x in ([v, abs(v)] if e.get("abs") else [v]):
                out |= {f"{x:.1f}", f"{x:,.0f}", f"{round(x)}", f"{x:.2f}", str(x)}
                if float(x).is_integer():
                    out.add(str(int(x)))
    return out


def check(block, where, errs):
    if not isinstance(block, dict) or block.get("nocheck"):
        return
    ev = block.get("ev") or []
    ok = vals(ev)
    for k in ("text", "saw"):
        t = block.get(k) or ""
        t2 = re.sub(r"[0-9][A-Z]{4}[0-9A-Z]{4}|\d+(?:~\d+)?g\b|\d{2}(?:[SF]|FW|SS)(?![A-Za-z0-9])|\d{4}년|\d{1,2}/\d{1,2}|\d+월|\d+%p 이상|\d+%p 넘게|모델 \d+개 이상|PART \d|\d+개·\d+개 조합|2·3개|50%까지", " ", t)
        for m in NUM.finditer(t2):
            n = m.group(1)
            if n not in ok and n.replace(",", "") not in ok:
                errs.append(f"{where}.{k}: 숫자 {n} 근거 없음 | {t[max(0, m.start() - 30):m.end() + 10]}")


def ev_html(ev):
    ev = [e for e in (ev or []) if e.get("label")]
    if not ev:
        return ""
    fv = lambda v: format(v, ",") if isinstance(v, (int, float)) and not isinstance(v, bool) else v
    rows = "".join("<tr><td>" + esc(e["label"]) + "</td><td class=r>" + esc(fv(e["value"])) + "</td><td class=ref>" + esc(e["ref"]) + "</td></tr>" for e in ev if not isinstance(e.get("value"), list))
    return f"<details class=ev><summary>근거 숫자 {len(ev)}개</summary><table>{rows}</table></details>"


def chip(v):
    cls = {"같음": "g", "높음": "g", "확실": "g", "다름": "r", "낮음": "r", "엇갈림": "y", "조건부": "y", "조건부(자사 판매만)": "y", "신호": "n", "자료 없음": "n", "자료 적음": "n", "확인 필요": "y"}.get(v, "n")
    return f"<span class='ch {cls}'>{esc(v)}</span>"


VC = {"제외 후보": "r", "지역 재배정": "y", "확대 후보": "g", "사양 변경": "b", "유지(판단 보류)": "n", "근거 없음": "n", f"{_SN.base_ord} 없음": "n"}
COLN = {"FINISHING_G": "FINISHING(주 공정 묶음)", "WEIGHT_GROUP": "PRDT_WEIGHT(무게 묶음)", "GFX_SIZE": "GRAPHIC 크기(묶음)", "GFX_POS": "GRAPHIC 위치(묶음)", "FUNCTION_G": "FUNCTION(묶음)"}
cn = lambda c: COLN.get(c, c)
_HL = re.compile(r"·(Heavy|Light)\)")
nm = lambda t: _HL.sub(")", str(t))


def build(stem):
    a = json.loads((ROOT / "analysis/new" / f"{stem}.json").read_text(encoding="utf-8"))
    c = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    pack = json.loads(((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json").read_text(encoding="utf-8"))
    O, M, PL, MK = c["own"], c["models27"], c["plan"], c["market"]
    errs = []
    for i, b in enumerate(a["top"]):
        check(b, f"top[{i}]", errs)
    for k in ("intro", "method", "cells_note"):
        check(a["p1"][k], f"p1.{k}", errs)
    for grp in ("singles", "combos", "effects"):
        for i, b in enumerate(a["p1"][grp]):
            check(b, f"p1.{grp}[{i}]", errs)
    for i, b in enumerate(a["p2"]):
        check(dict(text=b["saw"], ev=b["ev"]), f"p2[{i}]", errs)
    for k in ("intro", "qty"):
        check(a["p4"][k], f"p4.{k}", errs)
    for i, b in enumerate(a["p5"]):
        check(b, f"p5[{i}]", errs)
    if errs:
        print("숫자 검사 실패", len(errs))
        print("\n".join(errs[:40]))
        sys.exit(1)

    RN = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}
    H = []
    # 맨 위
    H.append(f"<header id=top><div class=kick>MLB · TS · {_SN.plan} 새 판 · {esc(a['as_of'])} 기준</div><h1>{esc(a['title'])}</h1><ol class=concl>"
             + "".join(f"<li><p>{esc(b['text'])}</p>{ev_html(b.get('ev'))}</li>" for b in a["top"]) + "</ol></header>")
    nav = [("p1", "1 자사 판매"), ("p2", "2 시장"), ("p3", "3 자료 합치기"), ("p4", f"4 {_SN.plan} 구성"), ("p5", "5 결정할 것"), ("apx", "부록")]
    H.append("<nav>" + "".join(f"<a href='#{k}'>{t}</a>" for k, t in nav) + "</nav>")

    # PART 1
    p1 = a["p1"]
    s = [f"<section id=p1><h2><span>PART 1</span>자사 판매 — 한국·중국 두 해 판매로 본 이너 라벨</h2><p class=lead>{esc(p1['intro']['text'])}</p>{ev_html(p1['intro']['ev'])}<p class=note>{esc(p1['method']['text'])}</p>",
         f"<h3>① 라벨값 하나씩 — {_SN.sales}와 {_SN.ly} 마감에서 같은 쪽으로 나온 값</h3><div class=grid>"]
    s += [f"<div class=card><span class=tag>{esc(b['tag'])}</span><p>{esc(b['text'])}</p>{ev_html(b['ev'])}</div>" for b in p1["singles"]]
    s.append("</div>")
    rows = []
    for col, d in O["singles"].items():
        for v, row in d.items():
            cells = []
            hit = False
            for r in ("ALL", "KOR", "CHN"):
                j = row.get(r)
                if j and j["verdict"] == "확실":
                    hit = True
                    cells.append(f"<td class='{ 'up' if j['dir'] == '높음' else 'dn'}'>{j['st']:.1f}% <small>{_SN.ly} {j['ly_st']:.1f}%</small></td>")
                else:
                    cells.append(f"<td class=mut>{(str(j['st']) + '%') if j else '-'}</td>")
            if hit:
                rows.append(f"<tr><td>{esc(cn(col))}</td><td><b>{esc(row['name'])}</b></td>{''.join(cells)}<td class=r>{row['ny_n']}</td></tr>")
    s.append(f"<details class=fold><summary>라벨값 판정표 — 두 해 모두 확인된 값 {len(rows)}개 (초록은 평균보다 높음, 빨강은 낮음, 회색은 판단하지 않은 값)</summary><table class=t><thead><tr><th>컬럼</th><th>값</th><th>전체 {_SN.sales}</th><th>한국 {_SN.sales}</th><th>중국 {_SN.sales}</th><th>{_SN.base} 모델</th></tr></thead><tbody>{''.join(rows)}</tbody></table></details>")
    s.append("<h3>② 조합 — 컬럼 2·3개를 함께 본 결과</h3><div class=grid>")
    s += [f"<div class=card><span class=tag>{esc(b['tag'])}</span><p>{esc(b['text'])}</p>{ev_html(b['ev'])}</div>" for b in p1["combos"] + p1["effects"]]
    s.append("</div>")
    for r in ("ALL", "KOR", "CHN"):
        cf = [f for f in O["combos"][r] if f["verdict"] == "확실"]
        tr = "".join(f"<tr class='{'up' if f['dir'] == '높음' else 'dn'}'><td><b>{esc(f['name'])}</b><div class=mut>{esc(' · '.join(cn(x) for x in f['cols']))}</div></td><td class=r>{f['n']}</td><td class=r>{f['st']:.1f}%</td><td class=r>{f['ex_top_st']:.1f}%</td><td class=r>{f['ly_st']:.1f}% <small>({f['ly_n']}개)</small></td><td class=r>{f['effect']:+.1f}%p</td><td class=r>{f['ny_n']}</td></tr>" for f in cf)
        s.append(f"<details class=fold><summary>{RN[r]} 조합 표 — 두 해 모두 확인된 조합 {len(cf)}개 ({RN[r]} {_SN.sales} 평균 {O['avg'][r]:.1f}% · {_SN.ly} 마감 {O['ly_avg'][r]:.1f}%)</summary><table class=t><thead><tr><th>라벨 조합</th><th>{_SN.sales} 모델</th><th>{_SN.sales} 판매율</th><th>입고 1위 뺀</th><th>{_SN.ly} 마감</th><th>조합 효과</th><th>{_SN.base} 모델</th></tr></thead><tbody>{tr}</tbody></table><p class=note>조합 효과는 실제 판매율에서, 라벨값 하나씩의 평균 대비 차이를 더해 예상한 판매율을 뺀 값입니다. 음수이면 두 사양을 함께 쓴 모델의 판매율이 예상보다 낮았다는 뜻입니다.</p></details>")
    s.append(f"<h3>③ 라이프스타일 × 핏 칸 안 사양</h3><p class=note>{esc(p1['cells_note']['text'])}</p><table class=t><thead><tr><th>칸</th><th>{_SN.sales} 모델</th><th>칸 판매율 전체·한국·중국</th><th>{_SN.base} 모델</th><th>칸 평균과 8%p 이상 다른 사양(모델 3개 이상)</th></tr></thead><tbody>")
    for k, cl in sorted(O["cells"].items(), key=lambda kv: -kv[1]["n"]):
        sp = [x for x in cl["spec"] if x["n"] >= 3]
        seen, items = set(), []
        for x in sp:
            key = (x["region"], x["name"])
            if key in seen:
                continue
            seen.add(key)
            items.append(f"<span class='sp {'up' if x['diff'] > 0 else 'dn'}'>{RN[x['region']]} {esc(x['name'])} {x['st']:.1f}% <small>({x['n']}개, 칸 {x['cell_st']:.1f}%)</small></span>")
        st_ = cl["st"]
        s.append(f"<tr><td><b>{esc(k)}</b></td><td class=r>{cl['n']}</td><td>{st_['ALL']:.1f}% · {st_['KOR']:.1f}% · {st_['CHN']:.1f}%</td><td class=r>{cl['ny_n']}</td><td>{''.join(items) or '<span class=mut>없음</span>'}</td></tr>")
    s.append("</tbody></table></section>")
    H.append("".join(s))

    # PART 2
    s = ["<section id=p2><h2><span>PART 2</span>시장 — 시장 자료 7종을 같은 라벨로 나눠 자사 판정과 비교</h2><div class=mk>"]
    mi = pack["market_items"]
    pics = {"무신사": [v for v in mi.values() if v["src"] == "무신사" and (v.get("labels") or {}).get("design") == "Graphic Tee"][:4],
            "인스타": sorted([v for v in mi.values() if v["src"] == "인스타" and v.get("img")], key=lambda v: -float(v.get("eng") or 0))[:4],
            "RED": [v for v in mi.values() if v["src"] == "RED"][:4],
            "경쟁사": [v for v in mi.values() if v["src"] == "브랜드" and re.search(r"그래픽|로고|레터링", v["name"]) and v.get("img")][:4]}
    for b in a["p2"]:
        im = b.get("imgs")
        if im:
            seen_id, im2 = set(), []
            for x in im:
                if x.get("id") in seen_id:
                    continue
                seen_id.add(x.get("id")); im2.append(x)
            im = im2
        im = im or [dict(img=v.get("img"), name=v.get("name"), brand=v.get("brand"), url=v.get("url")) for v in pics.get(b["src"], [])]
        figs = "".join(f"<figure><img src='{esc(x.get('img') or x.get('main_img_url'))}' onerror=\"this.closest('figure').remove()\"><figcaption>{esc(x.get('brand') or '')} · {esc((x.get('name') or '')[:28])}{(' · ' + format(x['qty'], ',') + '개') if x.get('qty') else ''}</figcaption></figure>" for x in im if x.get("img") or x.get("main_img_url"))
        vd = "".join(f"<span class=vk>{esc(k)} {chip(v)}</span>" for k, v in b["verdict"].items())
        s.append(f"<div class='card mc'><div class=src>{esc(b['src'])}</div><h4>{esc(b['title'])}</h4><div class=vd>{vd}</div>"
                 f"<dl><dt>무엇을 봤나</dt><dd>{esc(b['saw'])}</dd><dt>자사 판정과 비교</dt><dd>{esc(b['compare'])}</dd><dt>{_SN.plan}에 쓰는 곳</dt><dd><b>{esc(b['use'])}</b></dd></dl>"
                 f"{('<div class=pics>' + figs + '</div>') if figs else ''}{ev_html(b['ev'])}</div>")
    s.append("</div></section>")
    H.append("".join(s))

    # PART 3
    srcs = [b["src"] for b in a["p2"]]
    s = [f"<section id=p3><h2><span>PART 3</span>자료 합치기 — 판단마다 자사 판정과 같은 결과를 낸 시장 자료 수</h2><p class=note>자사 판정은 모두 {_SN.sales}와 {_SN.ly} 마감 두 해에서 같은 쪽인 결과입니다. 시장 자료 7개가 같은 결과인지 표시했습니다. 시장 자료 중 같음이 2개 이상이고 다름이 1개 이하이면 '확실', 시장 자료가 없거나 같음·다름이 섞이면 '조건부(자사 판매만)', 다름이 더 많으면 '엇갈림'입니다.</p>",
         "<div class=scx><table class='t syn'><thead><tr><th>판단</th><th>자사</th>" + "".join(f"<th>{esc(x)}</th>" for x in srcs) + f"<th>판정</th><th>{_SN.plan} 행동</th></tr></thead><tbody>"]
    for cl in a["p3"]:
        s.append(f"<tr><td><b>{esc(cl['claim'])}</b></td><td>{esc(cl['own'])}</td>" + "".join(f"<td>{chip(cl['sources'][x])}</td>" for x in srcs) + f"<td>{chip(cl['grade'])}<div class=mut>같음 {cl['same']} · 다름 {cl['diff']}</div></td><td>{esc(cl['action'])}</td></tr>")
    s.append("</tbody></table></div></section>")
    H.append("".join(s))

    # PART 4
    p4 = a["p4"]
    s = [f"<section id=p4><h2><span>PART 4</span>{_SN.plan} 구성 — 라이프스타일 × 핏 칸 안에서 {_SN.base} 모델마다 낸 판정</h2><p class=lead>{esc(p4['intro']['text'])}</p>{ev_html(p4['intro']['ev'])}<p>{esc(p4['qty']['text'])}</p>{ev_html(p4['qty']['ev'])}",
         "<div class=legend>" + "".join(f"<span class='lg {v}'>{esc(k)} {sum(1 for m in M if m['verdict'] == k)}개</span>" for k, v in VC.items()) + "</div>"]
    lss = sorted({m["lifestyle"] for m in M if m["lifestyle"]}, key=lambda x: -sum(1 for m in M if m["lifestyle"] == x))
    fts = sorted({m["fit"] for m in M if m["fit"]}, key=lambda x: -sum(1 for m in M if m["fit"] == x))
    s.append("<div class=scx><table class=mx><thead><tr><th></th>" + "".join(f"<th>{esc(f)}</th>" for f in fts) + "</tr></thead><tbody>")
    for ls in lss:
        s.append(f"<tr><th>{esc(ls)}</th>")
        for ft in fts:
            ms = [m for m in M if m["lifestyle"] == ls and m["fit"] == ft]
            cell = "".join(f"<a class='mi {VC.get(m['verdict'], 'n')}' title='{esc(m['code'])} {esc(m['name'])} · {esc(m['verdict'])} · 한국 {esc(m['KOR']['verdict'])} / 중국 {esc(m['CHN']['verdict'])} · {_SN.base_ord} 한국 {m['ord_kor']:,.0f} · 중국 {m['ord_chn']:,.0f}'><img src='{esc(m['img'])}' onerror=\"this.replaceWith(Object.assign(document.createElement('span'),{{className:'nop',textContent:'사진 없음'}}))\"></a>" for m in ms)
            s.append(f"<td>{('<div class=cnt>' + str(len(ms)) + '개</div>' + cell) if ms else ''}</td>")
        s.append("</tr>")
    s.append(f"</tbody></table></div><p class=note>사진 테두리 색은 판정을 뜻합니다. 사진에 마우스를 올리면 모델 이름, 한국·중국 판정, {_SN.base_ord}가 보입니다.</p>")

    def mtable(ms, extra_h, extra):
        tr = "".join(f"<tr><td><img class=th src='{esc(m['img'])}' onerror=\"this.remove()\"></td><td><b>{esc(m['code'])}</b><div>{esc(m['name'])}</div><div class=mut>{esc(m['lifestyle'])} × {esc(m['fit'])}</div></td><td class=r>{m['ord_kor']:,.0f}</td><td class=r>{m['ord_chn']:,.0f}</td>{extra(m)}</tr>" for m in ms)
        return f"<table class=t><thead><tr><th></th><th>모델</th><th>{_SN.base} 한국 발주</th><th>{_SN.base} 중국 발주</th>{extra_h}</tr></thead><tbody>{tr}</tbody></table>"
    rows = PL["rows"]
    def why(m):
        out = []
        for r, k in (("KOR", "ord_kor"), ("CHN", "ord_chn")):
            if not m[k]:
                out.append(f"<div class=mut>{RN[r]}: {_SN.base_ord} 없음</div>")
                continue
            lows = []
            for x in m[r]["low"]:
                n_ = x.split(" · ", 1)[1]
                if n_ not in [l.split(" (")[0] for l in lows]:
                    lows.append(n_ + (" (TS 전체 기준)" if x.startswith("전체") else ""))
            lows = lows[:2]
            out.append(f"<div class=dn>{RN[r]}: " + esc(" / ".join(lows) or m[r]["verdict"]) + "</div>")
        return "<td>" + "".join(out) + "</td>"
    s.append("<h3>제외 후보</h3>" + mtable([m for m in M if m["verdict"] == "제외 후보"], "<th>낮은 조합(한국 / 중국)</th>", why))
    sh = {x["code"]: x for x in PL["shift"]}
    s.append("<details class=fold><summary>지역 재배정 " + str(len(sh)) + "개 — 높은 지역으로 옮기는 물량</summary>" + mtable([m for m in M if m["verdict"] == "지역 재배정"], f"<th>한국 / 중국 판정</th><th>옮기는 물량</th><th>{_SN.plan} 한국 / 중국</th>",
             lambda m: f"<td>{chip(m['KOR']['verdict'][:2])} / {chip(m['CHN']['verdict'][:2])}</td><td class=r>{RN[sh[m['code']]['frm']]}에서 {RN[sh[m['code']]['to']]}으로 {sh[m['code']]['qty']:,}pcs</td><td class=r>{rows[m['code']]['KOR']:,} / {rows[m['code']]['CHN']:,}</td>") + "</details>")
    s.append("<details class=fold><summary>확대 후보 " + str(sum(1 for m in M if m['verdict'] == '확대 후보')) + "개 — 제외 물량을 받는 모델</summary>" + mtable([m for m in M if m["verdict"] == "확대 후보"], f"<th>높은 조합</th><th>{_SN.plan} 한국 / 중국</th>",
             lambda m: f"<td class=up>{esc(' / '.join((m['KOR']['high'] + m['CHN']['high'])[:2]) or ('라벨값: ' + ' / '.join((m['KOR']['s_high'] + m['CHN']['s_high'])[:2])))}</td><td class=r>{rows[m['code']]['KOR']:,} / {rows[m['code']]['CHN']:,}</td>") + "</details>")
    s.append("<details class=fold><summary>사양을 바꿀 수 있는 모델 " + str(len(PL['change'])) + "개 — 판매율이 높은 조합과 한 값만 다른 모델(다른 판정과 겹침)</summary>" + mtable([m for m in M if m["change"]], "<th>판정</th><th>바꿀 사양</th>",
             lambda m: f"<td>{chip(m['verdict'])}</td><td>" + "<br>".join(sorted({esc(f"{RN[x['region']]} {cn(x['col'])}: {x['frm']} 대신 {x['to']} (근거 조합 {x['combo']})") for x in m['change']})) + "</td>") + "</details>")
    s.append("</section>")
    H.append("".join(s))

    # PART 5 · 부록
    H.append("<section id=p5><h2><span>PART 5</span>결정할 것</h2><ol class=dec>" + "".join(f"<li><p>{esc(b['text'])}</p>{ev_html(b.get('ev'))}</li>" for b in a["p5"]) + "</ol></section>")
    H.append("<section id=apx><h2><span>부록</span>판정 기준 · 자료 한계</h2><details class=fold><summary>판정 기준 " + str(len(a["rules"])) + "개 (계산 스크립트 scripts/ne_calc.py)</summary><ul>" + "".join(f"<li>{esc(r)}</li>" for r in a["rules"]) + "</ul></details>"
             "<details class=fold><summary>자료 한계 " + str(len(a["gaps"])) + "개</summary><ul>" + "".join(f"<li>{esc(g)}</li>" for g in a["gaps"]) + "</ul></details></section>")
    css = """*{box-sizing:border-box}body{margin:0;font-family:Pretendard,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;color:#1d2433;background:#f5f6f8;line-height:1.65}
header,section{max-width:1240px;margin:0 auto;padding:28px 32px}header{padding-top:40px}.kick{font-size:13px;color:#6b7385;letter-spacing:.02em}h1{font-size:28px;margin:6px 0 18px}
ol.concl{margin:0;padding:0;list-style:none;counter-reset:c}ol.concl li{counter-increment:c;background:#fff;border-radius:14px;padding:16px 20px 10px 58px;margin:0 0 10px;position:relative;box-shadow:0 1px 2px rgba(0,0,0,.05)}
ol.concl li:before{content:counter(c);position:absolute;left:18px;top:16px;width:26px;height:26px;border-radius:50%;background:#1d2433;color:#fff;font-weight:700;text-align:center;line-height:26px;font-size:14px}ol.concl p{margin:0;font-size:17px;font-weight:600}
nav{position:sticky;top:0;z-index:5;background:rgba(245,246,248,.95);backdrop-filter:blur(6px);display:flex;gap:8px;justify-content:center;padding:10px;border-bottom:1px solid #e4e7ec}nav a{font-size:13px;text-decoration:none;color:#1d2433;background:#fff;border:1px solid #dde1e8;border-radius:999px;padding:5px 12px}
h2{font-size:22px;margin:18px 0 10px;display:flex;gap:10px;align-items:center}h2 span{font-size:12px;background:#1d2433;color:#fff;border-radius:6px;padding:3px 8px}h3{font-size:17px;margin:26px 0 10px}h4{margin:4px 0 8px;font-size:16px}
.lead{font-size:16px}.note{font-size:13px;color:#5d6576}.mut{color:#8a91a1;font-size:12px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:14px}
.card{background:#fff;border-radius:14px;padding:16px 18px;box-shadow:0 1px 2px rgba(0,0,0,.05)}.card p{margin:8px 0}.tag{font-size:12px;background:#eef1f6;border-radius:6px;padding:2px 8px;color:#3b4456}
details.ev{margin-top:6px;font-size:12px}details.ev summary{cursor:pointer;color:#4b6bfb}details.ev table{width:100%;border-collapse:collapse;margin-top:4px}details.ev td{border-top:1px solid #eef0f4;padding:3px 6px}td.ref{color:#a0a6b4;font-size:11px;word-break:break-all}
details.fold{background:#fff;border-radius:12px;margin:12px 0;padding:10px 14px;box-shadow:0 1px 2px rgba(0,0,0,.05)}details.fold>summary{cursor:pointer;font-weight:600;font-size:14px}
table.t{width:100%;border-collapse:collapse;font-size:13px;background:#fff;margin-top:8px}table.t th{background:#f0f2f6;text-align:left;padding:7px 8px;font-weight:600}table.t td{border-top:1px solid #eef0f4;padding:7px 8px;vertical-align:top}.r{text-align:right;white-space:nowrap}
td.up,tr.up td:first-child b,.up{color:#16794a}td.dn,tr.dn td:first-child b,.dn{color:#b42318}small{color:#8a91a1}
.sp{display:inline-block;margin:2px 4px 2px 0;padding:2px 8px;border-radius:999px;font-size:12px;background:#f4f5f7}.sp.up{background:#e7f6ee}.sp.dn{background:#fdecec}
.mk{display:grid;grid-template-columns:repeat(auto-fill,minmax(540px,1fr));gap:14px}.src{font-size:12px;font-weight:700;color:#fff;background:#4b6bfb;display:inline-block;border-radius:6px;padding:2px 8px}
.mc dl{margin:8px 0}.mc dt{font-size:12px;color:#6b7385;margin-top:8px}.mc dd{margin:2px 0 0}.vd{display:flex;flex-wrap:wrap;gap:6px}.vk{font-size:12px;background:#f4f5f7;border-radius:6px;padding:2px 6px}
.ch{display:inline-block;font-size:12px;border-radius:6px;padding:1px 7px;font-weight:600}.ch.g{background:#e7f6ee;color:#16794a}.ch.r{background:#fdecec;color:#b42318}.ch.y{background:#fff4e0;color:#a15c00}.ch.n{background:#eef0f4;color:#5d6576}.ch.b{background:#e8edff;color:#3049c4}
.pics{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:10px}.pics figure{margin:0}.pics img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:8px;background:#eef0f4}.pics figcaption{font-size:11px;color:#6b7385;line-height:1.35;margin-top:3px}
.scx{overflow-x:auto}table.syn td{min-width:70px}.legend{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.lg{font-size:12px;border-radius:6px;padding:3px 9px;border:2px solid}.lg.r{border-color:#e5484d}.lg.y{border-color:#f5a524}.lg.g{border-color:#30a46c}.lg.b{border-color:#4b6bfb}.lg.n{border-color:#c9ced8}
table.mx{border-collapse:separate;border-spacing:6px;background:transparent}table.mx th{font-size:13px;text-align:left;padding:4px 6px;white-space:nowrap}table.mx td{background:#fff;border-radius:10px;vertical-align:top;padding:6px;min-width:150px}
.cnt{font-size:11px;color:#6b7385;margin-bottom:3px}.mi{display:inline-block;width:46px;height:46px;margin:2px;border-radius:8px;border:3px solid #c9ced8;overflow:hidden;background:#f4f5f7;vertical-align:top}.mi img{width:100%;height:100%;object-fit:contain}
.mi.r{border-color:#e5484d}.mi.y{border-color:#f5a524}.mi.g{border-color:#30a46c}.mi.b{border-color:#4b6bfb}.nop{display:flex;align-items:center;justify-content:center;height:100%;font-size:9px;color:#8a91a1;text-align:center}
img.th{width:54px;height:54px;object-fit:contain;background:#f4f5f7;border-radius:8px}ol.dec li{margin-bottom:10px}ol.dec p{margin:0}pre{white-space:pre-wrap;font-size:12px}"""
    doc = f"<!DOCTYPE html><html lang=ko><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{esc(a['title'])}</title><style>{css}</style></head><body>{''.join(H)}</body></html>"
    od = ROOT / "new"
    od.mkdir(exist_ok=True)
    (od / f"{stem}.html").write_text(doc, encoding="utf-8")
    print("ok", od / f"{stem}.html", f"{len(doc):,}자")


if __name__ == "__main__":
    build(sys.argv[1])
