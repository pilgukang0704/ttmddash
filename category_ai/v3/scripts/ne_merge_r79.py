"""새 판 결과를 R78 공식 화면(build_site --ui47) 틀에 끼운다 — 로컬 검토본(게시 전).
입력  new/r79/<STEM>.html   = build_site.py <STEM> --ui47 --out new/r79 결과(R78 화면 그대로)
      new/<STEM>.html       = ne_build_ui.py 결과(새 판 조각)
      new/<STEM>_extra.css  = 새 판 조각용 CSS
      analysis/new/<STEM>.json 의 headline(요점 줄바꿈)
출력  new/r79/<STEM>_r79.html
바꾸는 곳(화면이 그려진 뒤 스크립트로 교체):
  맨 위 결론 상자(#ptH)      → 새 결론(첫 줄 근거 때문에 결론 + 요점 줄)
  PART 01 ⑤ 라벨 조합(#c1lab) → 새 컬럼별 순위 · 라벨값 · 조합 · 칸 · 컬러
  PART 01 R78 이너 라벨 조합·컬럼별 판단(.u7combo · .u7inner) → 지움(새 분석이 대체)
  28S 구성(#c5)               → 새 28S 추천 상품
  결정할 것(#c7)              → 새 결정 4개
  부록(#apx) 맨 앞            → 추천에서 뺀 모델 · 판정 기준 · 자료 한계
  나머지 파트(시장 · DNA·회의)는 R78 그대로 두고 'R78 자료 그대로' 표시
  모든 접힘(details)은 닫힌 상태로 시작
  python scripts/ne_merge_r79.py TS_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


def inner(el):
    return "".join(str(x) for x in el.contents) if el else ""


def main(stem):
    base = (ROOT / "new/r79" / f"{stem}.html").read_text(encoding="utf-8")
    ne = BeautifulSoup((ROOT / "new" / f"{stem}.html").read_text(encoding="utf-8"), "html.parser")
    css = (ROOT / "new" / f"{stem}_extra.css").read_text(encoding="utf-8")
    a = json.loads((ROOT / "analysis/new" / f"{stem}.json").read_text(encoding="utf-8"))
    for d in ne.find_all("details"):
        if d.has_attr("open"):
            del d["open"]
    # 맨 위 결론
    hero = ne.select_one("#ptH")
    lines = a["headline"]["text"].split("\n")
    lead = hero.select_one(".brief-lead")
    lead.clear()
    lead.append(BeautifulSoup(f"<span class=hl0>{html.escape(lines[0])}</span>" + "".join(f"<span class=hl1>{html.escape(x.lstrip('· '))}</span>" for x in lines[1:]), "html.parser"))
    for x in hero.select(".ss27"):
        x.decompose()
    # 근거 숫자: 헤드라인 근거를 앞에
    ev = hero.select_one("details")
    if ev:
        ev.find("summary").string = "근거 숫자"
    # PART 01 뒤쪽(자사 판매 근거) = 새 판 c2 의 소제목 이후 전부
    c2 = ne.select_one("section#c2")
    ph = c2.select_one(".ph")
    lead_p = []
    for x in list(c2.children):
        if x is ph:
            continue
        lead_p.append(str(x))
    labsec = "<div class='sec ne-lab'><h3 class=sec-h><span class=sk>⑤</span>이너 라벨 컬럼별 순위 · 조합 · 컬러 — 새 판 분석</h3></div>" + "".join(lead_p)
    rec = ne.select_one("section#c1")
    dec = ne.select_one("section#c7")
    apx = ne.select_one("section#apx")
    # R79: 시장 비교표 · 시장 추가 카드 · DNA 점검표(research/ne/gap_<STEM>.json, new/r79/override)
    g = json.loads((ROOT / "research/ne" / f"gap_{stem}.json").read_text(encoding="utf-8"))
    ov = json.loads((ROOT / "new/r79/override/analysis" / f"{stem}.json").read_text(encoding="utf-8"))
    pk = json.loads(((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json").read_text(encoding="utf-8"))
    E = html.escape
    IMG = {s["part_cd"]: s.get("img") for k in ("cy_all", "ny_all") for s in pk["internal"]["styles"][k]}
    NM = {s["part_cd"]: (s.get("prdt_nm") or "").strip() for k in ("cy_all", "ny_all") for s in pk["internal"]["styles"][k]}
    VK = {"숏(엉덩이)": "기본 기장(엉덩이)", "크롭(허리선)": "크롭(허리선)", "여유(세미오버+)": "여유(Semi Over·Over)", "레귤러": "레귤러(Comfortable·Regular)", "슬림": "슬림(Slim)"}
    if _SN.fw:   # 12/22 FW 공통: snake_case 시장 라벨(graphic_print)은 화면에 Title Case로(check_page 날것 내부 이름)
        import ne_season as _nsn
        VK.update({k: v for k, v in _nsn.market_titles(stem).items() if "_" in k})
    ST = {"빈칸": "<b class=gp>MLB가 시장보다 적음</b>", "빈칸 신호(한 출처)": "<span class=gs>한 출처에서만 MLB가 적음</span>", "MLB가 시장보다 많음": "<b class=gm>MLB가 시장보다 많음</b>",
          "비슷함": "<span class=gs>비슷함</span>", "기본값(비교 제외)": "<span class=gs>기본값(비교 제외)</span>"}
    SRCS = ["경쟁사", "인스타", "RED"]
    tabs = ""
    for ax in [x for x in ("fit", "len", "design", "pattern", "mat", "neck", "sleeve", "color") if x in g["axes"]]:
        A_ = g["axes"][ax]
        rows = [r for r in A_["rows"] if r["mlb28"] >= 1 or max(r["mkt"].values() or [0]) >= 3][:9]
        rows = [r for r in rows if r["value"] is not None]   # 12/21 RS: 소매 라벨이 비어 값이 None인 줄은 뺀다(값이 있는 품목은 그대로)
        top = " · ".join(f"{s} {E(VK.get(t[0][0], t[0][0]))} {t[0][1]}%" for s, t in A_["market_top"].items() if t)
        th = "".join(f"<th>{s}<small>{A_['n_src'].get(s) or ''}{'개 상품' if s == '경쟁사' else '건 게시물'}</small></th>" for s in SRCS if s in A_["n_src"])
        tr = ""
        for r in rows:
            s26 = r.get("sale26") or {}
            tr += (f"<tr><td><b>{E(VK.get(r['value'], r['value']))}</b></td><td class=r><b>{r['mlb28']}%</b><small>{r['mlb28_n']}{'개 컬러' if ax == 'color' else '개'}</small></td>"
                   f"<td class=r>{(str(s26.get('sale_pct')) + '%') if s26 else '–'}<small>{('판매율 ' + str(s26.get('st')) + '%') if s26 and s26.get('st') is not None else ''}</small></td>"
                   + "".join(f"<td class=r>{r['mkt'].get(s, 0)}%</td>" for s in SRCS if s in A_["n_src"]) + f"<td>{ST.get(r['status'], r['status'])}</td></tr>")
        note = f"<p class=gn>{E(A_['note'])}</p>" if A_.get("note") else ""
        tabs += (f"<details class=gx><summary><b>{E(A_['axis_ko'])}</b> <span class=gt>가장 많은 라벨 — {top}</span></summary>{note}"
                 f"<table class=nt><thead><tr><th>값</th><th>MLB {_SN.plan} 기본 구성<small>{'컬러 수 비중' if ax == 'color' else '모델 비중'}</small></th><th>MLB {_SN.sales} 판매<small>판매 수량 비중</small></th>{th}<th>판정</th></tr></thead><tbody>{tr}</tbody></table></details>")
    RES = {"라이프스타일에 붙임": "라이프스타일별 시장 추가 묶음에 넣었습니다(아래 PART 04).", "라이프스타일 안에서는 MLB가 이미 많거나 같음 → 추가 안 함": "라이프스타일별로 보면 MLB 여성 라이프스타일에 크롭이 이미 시장만큼 있어 추가하지 않습니다." if g["stem"].startswith("TS_") else "라이프스타일별로 보면 MLB에 이 라벨이 이미 시장만큼 있거나 시장 근거가 한 출처뿐이라 추가하지 않습니다."}
    og = "".join(f"<li><b>{E(g['axes'][o['axis']]['axis_ko'])} {E(VK.get(o['value'], o['value']))}</b> — {E(RES.get(o['result'], o['result']))}</li>" for o in g["overall_gaps"])
    ca = "".join(f"<li>{(E(c['lifestyle']) + ' ') if c.get('lifestyle') else ''}<b>{E(c['value'])}</b> 컬러 비중은 MLB {_SN.plan} 컬러 수 기준 {c['mlb28']}%이고, 시장은 " + ", ".join(f"{k} {v}%" for k, v in c["mkt"].items()) + "입니다.</li>" for c in g["color_adds"])
    mkt = (f"<div class='sec ne-mkt' id=neMkt><h3 class=sec-h><span class=sk>①</span>시장 vs MLB — 컬럼별로 가장 많은 라벨 비교</h3>"
           f"<p class=gl>경쟁사(상품 수 기준)·인스타·RED 세 출처의 라벨 비중을 MLB {_SN.plan} 기본 구성({_SN.base_ord} 모델 중 유지 {g['n28_base']}개)과 맞댑니다. "
           f"시장 비중이 {g['rules']['mkt_min']:.0f}% 이상이고 MLB 모델 비중이 그보다 {g['rules']['gap_min']:.0f}%p 이상 낮은 출처가 둘 이상이면 'MLB가 시장보다 적음'으로 판정합니다. 인스타·RED는 게시물 하나에 라벨이 여러 개라 합계 100으로 맞춘 비중입니다. "
           f"인스타 핏 라벨은 레귤러가 거의 붙지 않아 핏 비교에서 뺐습니다. {'무신사·티몰은 담당 에이전트 작업이 끝나면 더합니다.' if g['stem'].startswith('TS_') else '무신사·티몰 자료는 이 비교에 아직 넣지 않았습니다.'}</p>{tabs}"
           f"<h4 class=gh>MLB가 시장보다 적은 라벨을 {_SN.plan}에 반영한 방법</h4><ul class=gu>{og}</ul><h4 class=gh>MLB가 시장보다 적은 컬러 — 새 모델을 더하지 않고 기존 모델에 컬러를 더하는 안으로 봅니다</h4><ul class=gu>{ca}</ul></div>")
    # 시장 추가 카드
    DNA_ADD = {"Wellness": "DNA는 Wellness를 Slim으로 정의하지만 경쟁사 Wellness 상품은 Comfortable 핏이 많아, 핏은 시장을 따르고 Rib·기능 소재와 pink·beige·brown 컬러로 Wellness 기준을 맞춥니다.",
               "Oldmoney": "DNA 기준(조직감·작은 로고·뉴트럴 컬러)에 맞춰 그래픽은 톤온톤 Jacquard로 내고, 컬러는 cream·beige·brown·navy·white 안에서 고릅니다.",
               "Sportive": "Sportive는 DNA 정의가 얇아, 이 묶음의 사양은 시장 근거로만 정했습니다.",
               "Street(WOMEN'S)": "DNA ④에 맞춰 그래픽은 앞판 중형을 피하고 등판·작은 로고·자수로 냅니다.",
               "Street(UNISEX)": "DNA ④에 맞춰 레터링은 앞판 중형 크기를 피하고 작은 크기나 자수로 냅니다."}
    if not g["stem"].startswith("TS_"):   # 12/20 품목 공통: TS 전용 소재(Jacquard·Rib) 문구를 뺀 DNA 맞춤
        DNA_ADD = {"Wellness": "핏은 시장을 따르고, 기능 소재와 pink·beige·brown 컬러로 Wellness 기준을 맞춥니다.",
                   "Oldmoney": "DNA 기준(조직감·작은 로고·뉴트럴 컬러)에 맞춰 로고는 작게 쓰고, 컬러는 cream·beige·brown·navy·white 안에서 고릅니다.",
                   "Sportive": "Sportive는 DNA 정의가 얇아, 이 묶음의 사양은 시장 근거로만 정했습니다.",
                   "Street(WOMEN'S)": "DNA Street 기준(그래픽은 몸의 볼륨 안에서)에 맞춰 그래픽은 등판·작은 로고·자수로 냅니다." if not g["stem"].startswith("PT_") else "DNA Street 기준에 맞춰 그래픽은 작은 로고·자수로 냅니다.",
                   "Street(UNISEX)": "DNA Street 기준(그래픽은 몸의 볼륨 안에서)에 맞춰 그래픽은 작은 크기나 자수로 냅니다." if not g["stem"].startswith("PT_") else "DNA Street 기준에 맞춰 그래픽은 작은 로고·자수로 냅니다."}
    if g["stem"].startswith("WJ_"):   # 12/21 WJ: Outdoor 시장 추가 묶음의 DNA 맞춤 문구(다른 품목 그대로)
        DNA_ADD["Outdoor"] = f"DNA는 고기능 하드쉘을 줄이라고 하므로, Shell Jacket 모양은 따르되 원단은 3L·고어 대신 2L로, 가격은 {_SN.sales} 판매율이 높았던 15~19만 원대로 냅니다."
    cards = ""
    for x in g["adds"]:
        ref = x.get("ref") or {}
        w = x.get("ref_weekly") or {}
        q = " ".join(f"{'한국' if r == 'KOR' else '중국'} 시험 물량은 모델당 {v['cap']:,}pcs입니다. 참고 모델 {E(v['name'])}({v['part']})의 {'한국' if r == 'KOR' else '중국'} 판매 {v['sale']:,}pcs를 판매 주수 {v['weeks']}주로 나누고 리드타임 {g['lead_weeks']}주를 곱했습니다." for r, v in w.items())
        tot = " · ".join(f"{'한국' if r == 'KOR' else '중국'} {v['total']:,}pcs" for r, v in x["trial"].items()) or f"0pcs — 판매를 참고할 {_SN.sales} 모델이 없어 시험 물량은 담당자가 정합니다"
        note_ = next(s_["add_note"] for s_ in ov["bridge"]["steps"] if s_.get("kind") == "market" and x["lifestyle"] in s_["label"] and x["fit"] in s_["label"]).replace("시장 근거: ", "")
        rs = "".join(f"<li>{E(t.strip())}</li>" for t in re.split(r"(?<=다\.)\s*/?\s*", note_) if t.strip())
        img = IMG.get(ref.get("part"))
        cards += (f"<div class=ac><div class=ai>{f'<img src={chr(34)}{E(img)}{chr(34)} loading=lazy referrerpolicy=no-referrer>' if img else ''}<small>{(f'참고 MLB {_SN.sales} 모델<br>' + E(ref.get('name', '')) + '<br>' + E(ref.get('part', '')) + ' · 판매율 ' + str(ref.get('st')) + '%') if ref.get('part') else f'같은 라이프스타일·핏의 {_SN.sales} 모델이 없어 참고 모델이 없습니다'}</small></div>"
                  f"<div class=at><div class=ak>시장 추가 · {E(x['lifestyle'])} × {E(x['fit'])}</div><h4>{E(next(s_['label'] for s_ in ov['bridge']['steps'] if s_.get('kind') == 'market' and x['lifestyle'] in s_['label'] and x['fit'] in s_['label']).replace('시장 추가 — ', ''))}</h4>"
                  f"<ul>{rs}</ul><p class=ad><b>DNA 맞춤</b> {E(DNA_ADD.get(x['lifestyle'], ''))}</p><p class=aq><b>시험 물량 합계</b> {tot}</p><p class=aw>{q} 시험 모델이 팔리면 리오더합니다. 리드타임 {g['lead_weeks']}주는 확인이 필요합니다.</p></div></div>")
    addsec = (f"<div class='sec ne-add' id=neAdd><h3 class=sec-h><span class=sk>①</span>시장 추가 모델 {sum(x['n'] for x in g['adds'])}개 — 시장에 많은데 MLB에 없던 구성</h3>"
              f"<p class=gl>묶음마다 모델 수는 시장과 MLB의 가장 큰 비중 차이(%p)에 그 라이프스타일의 {_SN.plan} 모델 수를 곱하고 100으로 나눠 정했고, 1~3개로 제한했습니다. 시험 물량은 {_SN.base_ord} 총량에 더합니다.</p>{cards}</div>")
    # DNA 점검표
    ds = g["dna_sum"]
    dnm = next((s_ for s_ in ov["bridge"]["steps"] if s_.get("modify")), {"modify": [], "modify_how": {}})   # 12/21 DNA 사양 변경 모델이 없는 품목(DR 등)
    dl = [c_ for c_ in dnm["modify"] if "DNA 사양 변경: " in dnm["modify_how"][c_]]
    th_ = "".join(f"<div class=dm>{f'<img src={chr(34)}{E(IMG.get(c_) or chr(32))}{chr(34)} loading=lazy referrerpolicy=no-referrer>' if IMG.get(c_) else ''}<b>{E(NM.get(c_, c_))}</b><small>{c_}</small><span>{E(dnm['modify_how'][c_].split('DNA 사양 변경: ')[1])}</span></div>" for c_ in dl)
    fails = "".join(f"<tr><td>{E(k.replace(' 아님', ' 피하기').replace(' 있음', ''))}</td><td class=r>{v}</td></tr>" for k, v in ds["fail_by_item"].items())
    watch = ov["bridge"].get("dna_watch") or {}
    wl = "".join(f"<li>{E(NM.get(c_, c_))}({c_}) — {E(h)}</li>" for c_, h in watch.items())
    dnasec = (f"<div class='sec ne-dna' id=neDna><h3 class=sec-h><span class=sk>①</span>DNA 기준 점검 — {_SN.plan} 기본 구성 {g['n28_base']}개</h3>"
              f"<p class=gl>라이프스타일 정의를 {g['stem'].split('_')[0]} 라벨 기준으로 옮겨 모델마다 확인했습니다. Sportive는 DNA 정의가 얇아 점검하지 않았습니다. DNA 수치(27FW 전략서)는 방향 비교로만 씁니다.</p>"
              f"<table class=nt style='max-width:620px'><thead><tr><th>라이프스타일 · DNA 기준</th><th>기준에 맞지 않는 모델 수</th></tr></thead><tbody>{fails}</tbody></table>"
              f"<h4 class=gh>사양을 바꾸는 모델 {len(dl)}개</h4><div class=dg>{th_}</div>"
              + (f"<h4 class=gh>판매가 좋아 물량을 늘리지만 DNA 기준과 다른 모델 {len(watch)}개 — 아래 사양 변경은 {_SN.chk1} 판매율을 보고 정합니다</h4><ul class=gu>{wl}</ul>" if wl else "") + "</div>")
    rec_h = re.sub(fr"{_SN.plan} 추천 모델 (\d+)개", fr"{_SN.base_ord} 모델 중 {_SN.plan}에 유지하는 \1개", inner(rec)).replace(f"{_SN.plan} 추천 상품", f"1단계 — {_SN.base_ord} 모델 판정").replace(f"{_SN.plan} 추천 모델 수", f"{_SN.plan}에 유지하는 {_SN.base} 모델 수")
    for k_ in ("mkt", "add"):
        pass
    fix = lambda h: h.replace("Sportive street#street", "Sportive street 중 스트리트").replace("Premium &amp; Premium sports (Oldmoney)", "Premium &amp; Premium sports").replace("Premium & Premium sports (Oldmoney)", "Premium & Premium sports")
    mkt, addsec = fix(mkt), fix(addsec)
    umf = ROOT / "new/r79/humanize/unmatched.json"
    um = [[x["old"], x["new"]] for x in json.loads(umf.read_text(encoding="utf-8"))] if umf.exists() else []
    if _SN.fw:   # 12/21 FW: 교정표(TS 28S 원문 기준)의 새 문장에 26S·28S 같은 28S 시즌 글자가 든 쌍은 FW 화면에 넣지 않는다
        um = [x for x in um if not re.search(r"2[5-8]S\b|2[5-8]SS|TS|티셔츠|반팔", x[1])]
    frag_um = um
    noord = [s_ for s_ in ov["bridge"]["steps"] if s_.get("remove") and "발주가 없는" in s_.get("label", "")]
    nn = len(noord[0]["remove"]) if noord else 0
    ncut = sum(len(s_["remove"]) for s_ in ov["bridge"]["steps"] if s_.get("remove")) - nn
    frag_noord = f"{_SN.plan}에서 뺀 {_SN.base} 모델은 모두 {ncut + nn}개입니다. 판매율이 낮은 조합에만 해당해 뺀 모델 {ncut}개는 아래 목록에 있고, {_SN.base} 한국·중국 발주가 모두 0pcs라 뺀 모델 {nn}개는 목록에 넣지 않았습니다."
    frag = dict(noord=frag_noord, um=frag_um, hl=ov["r79_headline"], lab=labsec, rec=rec_h, apx=inner(apx), mkt=mkt, add=addsec, dna=dnasec)
    js = """
<script type="application/json" id="neFrag">""" + json.dumps(frag, ensure_ascii=False).replace("</", "<\\/") + """</script>
<style>""" + css + f"""
#ptH .brief-lead .hl0{{display:block;margin-bottom:10px}}
#ptH .brief-lead .hl1{{display:block;font-size:15px;font-weight:600;line-height:1.6;color:#e4eafe;padding-left:14px;position:relative;margin:3px 0}}
#ptH .brief-lead .hl1:before{{content:'';position:absolute;left:2px;top:.7em;width:5px;height:5px;border-radius:50%;background:#9db7f5}}
.ne-mkt,.ne-add,.ne-dna{{margin:10px 0 26px}}.gl{{font-size:14px;color:#4b5563;line-height:1.65;margin:4px 0 12px}}.gn{{font-size:12.5px;color:#8a5a00;margin:6px 0}}
details.gx{{border:1px solid #e5e7eb;border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}}details.gx>summary{{cursor:pointer;font-size:15px}}details.gx .gt{{font-size:13px;color:#4b5563;margin-left:8px}}
.nt small{{display:block;font-size:11px;color:#8a909b;font-weight:400}}.gp{{color:#1d4ed8}}.gm{{color:#b45309}}.gs{{color:#8a909b}}.gh{{font-size:15px;margin:16px 0 6px}}.gu{{margin:0;padding-left:20px;font-size:14px;line-height:1.7}}
.ac{{display:grid;grid-template-columns:150px 1fr;gap:16px;border:1px solid #e5e7eb;border-left:4px solid #2563eb;border-radius:14px;padding:14px;margin:10px 0;background:#fff}}.ai img{{width:150px;aspect-ratio:3/4;object-fit:cover;border-radius:10px;background:#f3f4f6}}.ai small{{display:block;font-size:11.5px;color:#6b7280;margin-top:4px;line-height:1.4}}
.at h4{{margin:2px 0 6px;font-size:17px}}.ak{{font-size:12px;font-weight:800;color:#2563eb}}.at ul{{margin:0 0 6px;padding-left:18px;font-size:14px;line-height:1.6}}.aq{{margin:4px 0;font-size:14px}}.ad{{margin:4px 0;font-size:14px;color:#7a2e0e}}.aw{{margin:2px 0;font-size:12.5px;color:#6b7280}}
.dg{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}}.dm{{border:1px solid #e5e7eb;border-top:3px solid #b42318;border-radius:10px;padding:8px;background:#fff;font-size:12.5px}}.dm img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#f3f4f6}}.dm b{{display:block;font-size:12.5px;margin-top:4px}}.dm small{{color:#8a909b}}.dm span{{display:block;margin-top:4px;color:#7a2e0e}}
.ne-keep{{display:inline-block;margin:6px 0 12px;font-size:12px;font-weight:700;color:#8a5a00;background:#fff4d6;border-radius:6px;padding:3px 9px}}
</style>
<script>
(function(){{
  function apply(){{
    var F=JSON.parse(document.getElementById('neFrag').textContent);
    var BL=document.querySelector('#ptH .brief-lead'); if(BL){{ BL.innerHTML=F.hl.map(function(x,i){{var t=document.createElement('span'); t.className=i?'hl1':'hl0'; t.textContent=i?x.replace(/^·\s*/,''):x; return t.outerHTML;}}).join(''); }}
    var L=document.getElementById('c1lab'); if(L){{var d=document.createElement('div'); d.id='c1lab'; d.innerHTML=F.lab; L.replaceWith(d);}}
    else {{ var C1=document.getElementById('c1'); if(C1){{var d=document.createElement('div'); d.id='c1lab'; d.innerHTML=F.lab; C1.appendChild(d);}} }}   // 12/20: 라벨 조합 칸이 없는 품목 페이지는 PART 01 끝에 붙임
    document.querySelectorAll('#c1 .u7combo, #c1 .u7inner').forEach(function(e){{e.remove();}});
    document.querySelectorAll('#c1 .u7y .s').forEach(function(e){{var b=e.querySelector('b'), sp=e.querySelector('span'); if(b&&sp&&/^{_SN.plan} 제안/.test(b.textContent.trim())){{e.remove();}}}});
    function put(sel, h, where){{var s=document.querySelector(sel); if(!s) return; var w=document.createElement('div'); w.innerHTML=h; var ph=s.querySelector(':scope>.ph'); if(where==='top'&&ph) ph.after(w.firstChild); else s.appendChild(w.firstChild);}}
    put('#c3', F.mkt, 'top'); put('#c4', F.dna, 'top');
    var P5=document.getElementById('c5prod'); if(P5){{ var w=document.createElement('div'); w.id='c5prod'; w.innerHTML=F.add+'<div class="sec ne-rec">'+F.rec+'</div>'; var ph=w.querySelector('.ne-rec .ph'); if(ph) ph.remove(); P5.replaceWith(w); }}
    var BRg=document.getElementById('bridge'); if(BRg){{ BRg.querySelectorAll('small,h4').forEach(function(e){{ e.innerHTML=e.innerHTML.replace('신규 제안','시장 추가'); }}); }}
    document.querySelectorAll('#c5 .ph h2, #c5 .sec-h').forEach(function(e){{ e.innerHTML=e.innerHTML.replace('신규 추가 모델','시장 추가 모델'); }});
    var A=document.getElementById('apx'); if(A){{var w=document.createElement('div'); w.innerHTML=F.apx; var ph=w.querySelector('.ph'); if(ph) ph.remove(); var ph0=A.querySelector('.ph,.sh'); A.insertBefore(w, ph0?ph0.nextSibling:A.firstChild); var nb=document.createElement('p'); nb.className='gl'; nb.textContent=F.noord; w.insertBefore(nb, w.firstChild);}}
    ['c3','c4','c5'].forEach(function(id){{var n=0; document.querySelectorAll('#'+id+' .sec-h .sk').forEach(function(e){{n++; e.textContent='①②③④⑤⑥⑦⑧⑨⑩⑪⑫'[n-1]||n;}});}});
    var sk=0; document.querySelectorAll('#c1 .sec-h .sk').forEach(function(e){{sk++; e.textContent='①②③④⑤⑥⑦⑧⑨⑩⑪⑫'[sk-1]||sk;}});
    var PT=/^([^·]{{1,12}} · |{_SN.plan} 개선\\s*)?({_SN.plan} 구성(과 물량)?은 맨 위 결론과 PART 04에 있습니다\\.|{_SN.plan} 제안은 PART 04에 있습니다\\.)$/, LB=/^({_SN.plan} 제안( · (한국|중국))?|그래서|{_SN.plan} 실행안|{_SN.plan} 개선|시장 분석 결론|라인별 전략|구성 제안|(판매|기사|VOC|한국과 중국|중국 시장) ·)$/;
    Array.from(document.querySelectorAll('main *')).reverse().forEach(function(e){{ if(!e.isConnected||e.closest('#ptH,#c5,#c7')) return; var t=e.textContent.trim(); if(!PT.test(t)) return;
      if(e.tagName==='TD'){{ e.textContent='PART 04'; return; }} var par=e.parentElement; e.remove();
      while(par&&par.tagName!=='MAIN'&&par.tagName!=='SECTION'){{ var r=par.textContent.trim(); if(r===''||LB.test(r)){{ var up=par.parentElement; par.remove(); par=up; }} else break; }} }});
    var tw=document.createTreeWalker(document.querySelector('main')||document.body, NodeFilter.SHOW_TEXT); var nd; while((nd=tw.nextNode())){{ if(nd.nodeValue.indexOf('신규 추가')>=0) nd.nodeValue=nd.nodeValue.replace(/신규 추가/g,'시장 추가'); }}
    function hz(root){{ (F.um||[]).forEach(function(p){{ var o=p[0], n=p[1], o2=o.replace(/\.$/,''), n2=n.replace(/\.$/,'');
        var tw=document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nd, done=false; while((nd=tw.nextNode())){{ var v=nd.nodeValue.replace(/[ \u00a0]{{2,}}/g,' '); if(v.indexOf(o2)>=0){{ nd.nodeValue=v.split(o2).join(n2); done=true; }} }}
        if(done) return; var best=null; root.querySelectorAll('*').forEach(function(e){{ if(e.textContent.indexOf(o2)>=0) best=e; }});
        if(best && best.children.length<=6 && !best.querySelector('img,table,details')){{ best.textContent=best.textContent.split(o2).join(n2); }} }}); }}
    hz(document.querySelector('main')||document.body);
    document.addEventListener('toggle', function(ev){{ if(ev.target.open) hz(ev.target); }}, true);
    window.__hz=hz; var _t=null, mo=new MutationObserver(function(ms){{ if(_t) return; _t=setTimeout(function(){{ _t=null; mo.disconnect(); ms.forEach(function(m){{ m.addedNodes.forEach(function(nd){{ if(nd.nodeType===1) hz(nd); }}); }}); hz(document.querySelector('main')||document.body); mo.observe(document.querySelector('main')||document.body,{{childList:true,subtree:true}}); }},300); }}); mo.observe(document.querySelector('main')||document.body,{{childList:true,subtree:true}});
    document.querySelectorAll('details[open]').forEach(function(d){{d.open=false;}});
  }}
  var n=0; (function wait(){{ if((document.getElementById('c5prod')&&document.documentElement.getAttribute('data-u47done')==='1')||n>500){{ setTimeout(apply,0); }} else {{ n++; setTimeout(wait,30);}} }})();
}})();
</script>
"""
    # 12/21 원래 화면 조립(RUN)이 끝났다는 신호(data-u47done). u47w 는 DOM 준비 3초 뒤에도 걷히므로(안전장치) 무거운 TS 에서는
    # 조립 전에 새 판 단계가 돌아 PART 01 정리가 빠지는 일이 있었다 → 새 판 단계는 이 신호를 기다린다.
    # 12/21 이너 라벨 시범 때 넣은 삽입 스크립트(0.15초마다 #c1 ② 앞에 조합·이너 칸을 끼움)는 새 판에서 어차피 지우는 칸이다.
    # 끼우는 시점이 원래 화면의 칸 번호 매기기보다 앞서면 번호가 밀려 문장 교정·축약이 빗나갔다(TS 6번 중 1번꼴) → 삽입 스크립트를 뺀다.
    INJ = ".u7inner'))return;"
    if INJ in base:
        i = base.find(INJ); s = base.rfind("<script>", 0, i); e = base.find("</script>", i) + len("</script>")
        assert "window.__INNER" in base[s:e] and e - s < 1500, f"{stem}: 이너 삽입 스크립트 범위 확인 필요"
        base = base[:s] + base[e:]
    RUN_END = "document.documentElement.classList.remove('u47w'); };"
    assert base.count(RUN_END) == 1, f"{stem}: RUN 끝 문장 {base.count(RUN_END)}곳"
    base = base.replace(RUN_END, "document.documentElement.classList.remove('u47w'); document.documentElement.setAttribute('data-u47done','1'); };")
    out = base.replace("</body>", js + "</body>")
    of = ROOT / "new/r79" / f"{stem}_r79.html"
    of.write_text(out, encoding="utf-8")
    print("ok", of, f"{len(out):,}자")


if __name__ == "__main__":
    main(sys.argv[1])
