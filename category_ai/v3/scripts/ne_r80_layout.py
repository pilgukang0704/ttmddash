"""R80 — R79 검토본에 '3단계 피라미드' 배치를 얹는다(로컬 검토본, 게시 전).
입력  new/r79/<STEM>_r79.html (ne_merge_r79.py 결과)
      new/r79/override/analysis/<STEM>.json, research/ne/gap_<STEM>.json (숫자는 여기서만 읽는다)
출력  new/r79/<STEM>_r80.html
바꾸는 곳(R79 교체 스크립트가 끝난 뒤 실행):
  맨 위 결론(#ptH) 바로 아래 → KPI 카드 4개 + 3단계 상자(유지·확대 → 시장 추가 → DNA 맞춤)
  PART 앞 띠 → 1단계 근거(#c1) · 2단계 근거(#c3) · 3단계 근거(#c4) · 결과(#c5) · 실행(#c7)
  시장 추가 카드(#neAdd) → #c5에서 2단계 근거(#c3) 끝으로 옮김
  위쪽 메뉴(.cnav) → 새 순서 이름
  PART는 펼친 채 둔다(전부 접기는 12/7 사용자 거부). 안쪽 접힘은 닫힌 채 시작.
  python scripts/ne_r80_layout.py TS_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = html.escape


def main(stem):
    src = ROOT / "new/r79" / f"{stem}_r79.html"
    base = src.read_text(encoding="utf-8")
    ov = json.loads((ROOT / "new/r79/override/analysis" / f"{stem}.json").read_text(encoding="utf-8"))
    g = json.loads((ROOT / "research/ne" / f"gap_{stem}.json").read_text(encoding="utf-8"))
    b = ov["bridge"]
    c = ov["plan_top"]["category"]
    R = c["regions"]
    hl = " ".join(ov["r79_headline"])
    n27, n28 = b["start"], b["end"]
    n_cut = sum(len(s["remove"]) for s in b["steps"] if s.get("remove"))
    n_noord = sum(len(s["remove"]) for s in b["steps"] if s.get("remove") and "발주가 없는" in s.get("label", ""))
    n_keep = n27 - n_cut
    n_grow = len(b["grow"])
    m_move = re.search(r"지역을 옮길 모델은 (\d+)개", hl)
    n_move = int(m_move.group(1)) if m_move else None
    mh = next((s for s in b["steps"] if s.get("modify")), {}).get("modify_how") or {}   # 12/21 DNA 사양 변경 모델이 없는 품목(DR 등)
    n_dna = sum("DNA 사양 변경" in v for v in mh.values())
    m_st = re.search(r"앞판 중형 그래픽 Street 모델 (\d+)개", hl)
    n_street = int(m_st.group(1)) if m_st else sum("앞판 중형" in v for v in mh.values())
    ev = g["dna_sum"]["evidence_26s"]
    st_front, st_rest = ev["Street Front Graphic·중형"]["st"], ev["Street 그 밖"]["st"]
    n_watch = len(b.get("dna_watch") or {})
    adds = g["adds"]
    n_add = sum(x["n"] for x in adds)
    n_set = len(adds)
    tk = sum((x["trial"].get("KOR") or {}).get("total", 0) for x in adds)
    tc = sum((x["trial"].get("CHN") or {}).get("total", 0) for x in adds)
    v27, v28, vp = c["volume_base"], c["volume_to"], c["volume_pct"]
    kp, cp = R["KOR"]["volume_pct"], R["CHN"]["volume_pct"]
    _nopre = _SN.nopre or (_SN.fw and not v27)   # 12/22 FW 공통: 품목 목록 대신 선발주 합계   # 12/21 DV·PD·FD도 같음 ·   # 12/21 FW WS·DR·TR: 27F 선발주가 한 모델도 없음(물량 증감 비율 None) — 다른 품목 그대로
    if _nopre:
        vp, kp, cp = vp or 0, kp or 0, cp or 0
    lead = g["lead_weeks"]
    assert n_keep + n_add == n28, (n_keep, n_add, n28)

    # 12/22 FW 공통: 틀 문장을 센 값으로 — 두 해 높았던 사양이 없으면 '있기 때문에'를 쓰지 않고, 'Sportive를 뺀 n묶음'은 실제로 센 수로
    _base_w = f"{_SN.base} RAW"
    _vol_w = (f"{_SN.base_ord}가 없어 {_SN.plan} 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다." if _nopre
              else f"옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.")
    if n_grow:
        _fw_s1 = f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 사양의 {_base_w} 모델 {n_grow}개가 있기 때문에, 그 모델을 {_SN.plan} {'본발주 우선 후보' if _nopre else '늘릴 후보'}로 둡니다. {_vol_w}"
    elif n_cut:
        _fw_s1 = f"판매율이 두 해 모두 낮은 조합에만 해당하는 {_base_w} 모델 {n_cut}개가 있기 때문에, 그 모델을 {_SN.plan}에서 빼고 나머지 {n_keep}개를 유지합니다. {_vol_w}"
    else:
        _fw_s1 = f"{_SN.sales}·{_SN.ly} 두 해 판매율로 늘리거나 뺄 근거가 있는 {_base_w} 모델이 없기 때문에, {_base_w} 모델 {n27}개를 {_SN.plan}에 모두 유지합니다. {_vol_w}"
    _ns = [x for x in adds if x["lifestyle"].split("(")[0] != "Sportive"]
    if not adds:
        _fw_s3 = "시장 추가 모델이 없어 DNA 기준으로 정할 시장 추가 사양은 없습니다."
    elif len(_ns) == len(adds):
        _fw_s3 = f"시장 추가 모델 {len(adds)}묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."
    elif _ns:
        _fw_s3 = f"시장 추가 모델 중 Sportive를 뺀 {len(_ns)}묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다."
    else:
        _fw_s3 = "시장 추가 모델은 Sportive 묶음뿐이고, Sportive는 DNA 정의가 얇아 시장 근거로만 정했습니다."

    def pct_word(p):
        return f"{abs(p)}% {'늘어납니다' if p > 0 else '줄어듭니다'}"

    kpi = [
        (f"{_SN.plan} 모델 수", f"{n28}개", f"MLB는 {_SN.base_ord} 모델 {n27}개 중 {n_keep}개를 {_SN.plan}에 유지하고, 시장 추가 모델 {n_add}개를 더합니다."),
        (f"{_SN.plan} 물량", f"{v28:,.0f}pcs", f"{_SN.plan} 물량은 {_SN.base_ord} {v27:,.0f}pcs보다 {abs(vp)}% {'많습니다' if vp > 0 else '적습니다'}. " + (f"한국 물량은 {abs(kp)}% {'늘고' if kp > 0 else '줄고'}, " if kp is not None else f"한국은 {_SN.sales} 입고가 없어 비교하지 않고, ") + (f"중국 물량은 {pct_word(cp)}." if cp is not None else f"중국은 {_SN.sales} 입고가 없어 비교하지 않습니다.")),   # 12/22 신발 CHK_28S: 입고 없는 지역(값 있는 품목 그대로)
        ("시장 추가 모델", f"{n_add}개", f"시장 추가 모델은 {n_set}묶음이고, 시험 물량은 한국 {tk:,}pcs, 중국 {tc:,}pcs입니다."),
        ("DNA 사양 변경 모델", f"{n_dna}개", (f"DNA 사양을 바꾸는 모델 {n_dna}개 중 {n_street}개는 앞판 중형 그래픽이 있는 Street 모델입니다." if n_street and n_street < n_dna or (n_street and stem.startswith("TS_")) else f"DNA 사양을 바꾸는 모델은 앞판 중형 그래픽이 있는 Street 모델 {n_street}개입니다." if n_street else f"DNA 기준과 다른 사양이라 {_SN.plan}에 사양을 바꾸는 모델은 {n_dna}개입니다.")),
    ]
    if _SN.fw and not vp:   # 12/21 FW: 27F 선발주만 있고 옮길 물량이 없으면 "0.0% 적습니다" 대신 같다고 쓴다
        kpi[1] = (kpi[1][0], kpi[1][1], f"{_SN.plan} 물량은 지금 {_SN.base_ord} {v27:,.0f}pcs와 같습니다. 선발주가 없는 모델의 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다.")
        if _nopre:
            kpi[1] = (kpi[1][0], "본발주 때 결정", f"{_SN.base} RAW 모델에는 아직 {_SN.base_ord}가 없습니다. {_SN.plan} 물량은 {_SN.chk1} 판매율을 보고 본발주 때 정합니다.")
    kpi_h = "".join(f"<div class=nk><div class=nkl>{E(a)}</div><div class=nkv>{E(v)}</div><div class=nks>{E(s)}</div></div>" for a, v, s in kpi)
    steps = [
        ("s1", "1단계 · 유지·확대", "#c1",
         (f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 라벨 조합이 있기 때문에, MLB는 그 조합의 모델을 {_SN.plan}에도 유지하고 물량을 늘립니다." if stem.startswith("TS_")
          else f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 라벨값이 있기 때문에, MLB는 그 라벨값의 모델을 {_SN.plan}에도 유지하고 물량을 늘립니다." if (b.get("grow_qty", 1) or 0) > 0
          else _fw_s1 if _SN.fw
          else f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {_SN.plan}에 유지합니다. 제외 모델이 없어 옮겨 올 물량이 없으므로 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."),
         [f"MLB는 {_SN.base_ord} 모델 {n27}개 중 {n_keep}개를 {_SN.plan}에 유지합니다.",
          *([f"유지하는 모델 중 물량을 늘릴 모델은 {n_grow}개이고, 지역을 옮길 모델은 {n_move}개입니다."] if stem.startswith("TS_") else
            [f"유지하는 모델 중 늘릴 후보 모델은 {n_grow}개입니다."] + ([f"지역을 옮길 모델은 {n_move}개입니다."] if n_move else [])),
          *([f"판매율이 낮은 조합에만 해당하는 모델 {n_cut - n_noord}개와 {_SN.base_ord}가 0pcs인 모델 {n_noord}개는 {_SN.plan}에서 뺍니다."] if stem.startswith("TS_") else
            ([f"판매율이 낮은 조합에만 해당하는 모델 {n_cut - n_noord}개는 {_SN.plan}에서 뺍니다."] if n_cut - n_noord else [f"{_SN.plan}에서 빼는 {_SN.base} 모델은 없습니다."]) + ([f"{_SN.base_ord}가 0pcs인 모델 {n_noord}개도 뺍니다."] if n_noord else []))],
         "근거 보기 — PART 01 판매"),
        ("s2", "2단계 · 시장 추가", "#c3",
         f"경쟁사·인스타·RED에 많은 구성이 MLB {_SN.plan} 기본 구성에는 적기 때문에, MLB는 그 구성의 모델을 {_SN.plan}에 더합니다.",
         [f"MLB는 라이프스타일별로 한 묶음씩(Street는 WOMEN'S와 UNISEX로 나눠) {n_set}묶음, 모두 {n_add}개를 더합니다." if stem.startswith("TS_") else f"MLB는 {n_set}묶음({', '.join(x['lifestyle'] for x in adds)}), 모두 {n_add}개를 더합니다.",
          f"시장 추가 시험 물량은 한국 {tk:,}pcs, 중국 {tc:,}pcs이고, 시험 모델이 팔리면 리오더합니다.",
          f"시험 물량은 리드타임 {lead}주로 계산했고, 이 리드타임은 확인이 필요합니다."],
         "근거 보기 — PART 02 시장 비교와 추가 모델"),
        ("s3", "3단계 · DNA 맞춤", "#c4",
         (f"Street 앞판 중형 그래픽 모델의 {_SN.sales} 판매율이 {st_front}%로 나머지 Street 모델 {st_rest}%보다 낮기 때문에, MLB는 DNA 기준과 다른 모델의 사양을 바꿉니다." if n_street and st_front is not None and st_rest is not None and st_front < st_rest
          else ((f"DNA 기준과 다른 늘림 모델 {n_watch}개가 있기 때문에, MLB는 그 사양 변경을 {_SN.base} 판매율을 보고 정합니다." if n_watch else f"{_SN.plan} 유지 모델이 모두 DNA 기준에 맞기 때문에, MLB는 사양을 바꾸지 않습니다.") if stem[:3] in ("DR_", "WS_") and n_dna == 0
          else f"{_SN.plan} 모델 중 {n_dna}개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에, MLB는 이 모델들의 사양을 바꿉니다.")),
         [f"MLB는 유지하는 {_SN.base} 모델 중 {n_dna}개의 사양을 DNA 기준에 맞춰 바꿉니다.",
          *([f"그중 Street 모델 {n_street}개는 앞판 중형 그래픽을 등판·작은 로고·자수로 바꿉니다."] if n_street else []),
          *([f"물량을 늘리는 모델 중 {n_watch}개는 DNA 기준과 다릅니다. MLB는 이 {n_watch}개의 사양 변경을 {_SN.chk1} 판매율을 보고 정합니다."] if n_watch or stem.startswith("TS_") else []),
          (_fw_s3 if _SN.fw else f"MLB는 시장 추가 모델 {n_set}묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다." if stem[:3] in ("DR_", "WS_") and not any(x["lifestyle"] == "Sportive" for x in adds)
           else f"MLB는 시장 추가 모델 중 Sportive를 뺀 {n_set - 1}묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.")],
         "근거 보기 — PART 03 DNA 점검"),
    ]
    if _SN.fw:   # 12/22 FW 공통: 0개 틀 문장을 '없다'로, 같은 수는 '모두'로(센 값 기준)
        _fx = [(f"유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "두 해 판매 근거로 늘릴 후보 모델은 없습니다."),
               (f"MLB는 유지하는 {_SN.base} 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.", f"유지하는 {_SN.base} RAW 모델 중 DNA 기준과 다른 사양의 모델은 없습니다."),
               (f"{_SN.plan} 모델 중 0개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에, MLB는 이 모델들의 사양을 바꿉니다.",
                f"{_SN.plan} 유지 모델 중 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양의 모델이 없기 때문에, 사양을 바꾸지 않습니다."),
               (f"MLB는 {_SN.base_ord} 모델 {n27}개 중 {n27}개를 {_SN.plan}에 유지합니다.", f"{_SN.base} RAW 모델 {n27}개를 모두 {_SN.plan}에 유지합니다."),
               (f"MLB는 {_SN.base_ord} 모델 {n27}개 중 {n_keep}개를 {_SN.plan}에 유지합니다.", f"{_SN.base} RAW 모델 {n27}개에서 제외 후보 {n_cut}개를 빼고 {n_keep}개를 {_SN.plan}에 유지합니다."),
               ("MLB는 ", "")]
        _f = lambda s: [s := s.replace(o, n) for o, n in _fx][-1]
        steps = [(c_, k_, h_, _f(hh), [_f(x) for x in li_], a_) for c_, k_, h_, hh, li_, a_ in steps]
        kpi = [(a_, v_, _f(s_)) for a_, v_, s_ in kpi]
        if not n_dna:
            kpi[3] = (kpi[3][0], kpi[3][1], f"{_SN.plan} 유지 모델 중 DNA 기준과 다른 사양의 모델은 없습니다.")
        if not n_add:
            kpi[2] = (kpi[2][0], "없음", "시장 추가 모델은 두지 않습니다. 이유는 PART 02 시장 비교에 있습니다.")
            _dr = g.get("adds_dropped") or []
            steps[1] = (steps[1][0], steps[1][1], steps[1][2],
                        (f"시장 계산이 낸 구성({', '.join(x['lifestyle'] + ' × ' + x['fit'] for x in _dr)})과 같은 사양의 {_SN.base} RAW 모델이 이미 있기 때문에, {_SN.plan}에 시장 추가 모델을 두지 않습니다."
                         if _dr else f"시장 비교에서 {_SN.base} RAW에 적은 구성을 찾지 못했기 때문에, {_SN.plan}에 시장 추가 모델을 두지 않습니다."),
                        ["시장 비교 근거는 PART 02에 있습니다."], steps[1][5])
        kpi_h = "".join(f"<div class=nk><div class=nkl>{E(a)}</div><div class=nkv>{E(v)}</div><div class=nks>{E(s)}</div></div>" for a, v, s in kpi)
    if stem.startswith("RS_") and n_add == 0:   # 12/21 RS 짧은 판: 시장 추가·DNA 변경 0개일 때 "0묶음()"·"-1묶음" 문장 대신(다른 품목 그대로)
        steps[1] = (steps[1][0], steps[1][1], steps[1][2], f"티몰·RED·인스타·경쟁사 자료가 없기 때문에, MLB는 {_SN.plan}에 시장 추가 모델을 두지 않습니다.",
                    ["네이버 검색과 무신사 상품 1개만 있어, 시장에 많은데 MLB에 없던 구성을 판정할 수 없습니다."], steps[1][5])
        steps[2] = (steps[2][0], steps[2][1], steps[2][2], f"{_SN.plan} 유지 모델 2개가 DNA 기준과 다른 사양이 아니기 때문에, MLB는 사양을 바꾸지 않습니다.",
                    [f"Outdoor 고프코어 모델은 {_SN.sales}에 없던 라이프스타일이라, {_SN.chk1} 한국 판매율로 다시 판단합니다."], steps[2][5])
    st_h = ""
    for i, (cls, k, href, h, li, a) in enumerate(steps):
        if i:
            st_h += "<div class=nar>→</div>"
        st_h += (f"<div class='nb {cls}'><div class=nbk>{E(k)}</div><p class=nbh>{E(h)}</p><ul>"
                 + "".join(f"<li>{E(x)}</li>" for x in li) + f"</ul><a class=nba href='{href}'>{E(a)} ↓</a></div>")
    story = (f"<div id=neStory><div class=nsk>{_SN.plan} {stem.split('_')[0]} 한눈에 보기</div><div class=nkr>{kpi_h}</div>"
             f"<div class=nsk>{_SN.plan} 구성은 세 단계로 짰습니다</div><div class=nfl>{st_h}</div>"
             f"<p class=nsn>라이프스타일별 {_SN.base} 대비 {_SN.plan} 모델 수는 바로 아래 Lifestyle 막대에 있고, 모델마다의 판정은 PART 04 매트릭스에 있습니다.</p></div>")
    bands = {
        "c1": ("s1", "step1", "1단계 근거 · 유지·확대", f"이 PART는 MLB {_SN.sales} 판매와 {_SN.base_ord}에서 판매율이 높았던 라벨 조합과 한국·중국의 차이를 보여 줍니다."),
        "c3": ("s2", "step2", "2단계 근거 · 시장 추가", "이 PART는 시장에 많은데 MLB에 없던 구성을 찾고, 그 구성으로 더할 모델 카드를 끝에 보여 줍니다."),
        "c4": ("s3", "step3", "3단계 근거 · DNA 맞춤", "이 PART는 1단계와 2단계의 모델을 DNA 기준으로 점검하고, 사양을 바꿀 모델을 보여 줍니다."),
        "c5": ("s4", "result", f"결과 · {_SN.plan} 구성", f"이 PART는 세 단계를 거친 {_SN.plan} 모델 수와 물량을 라이프스타일별로 보여 줍니다."),
        "c7": ("s5", "act", "실행 · 결정할 것", "이 PART에는 담당자가 정할 선택지를 모았습니다."),
    }
    nav = [("#top", f"{_SN.plan} 큰 전략"), ("#step1", "1단계 유지·확대"), ("#step2", "2단계 시장 추가"), ("#step3", "3단계 DNA 맞춤"),
           ("#result", f"결과 · {_SN.plan} 구성"), ("#act", "결정할 것"), ("#apx", "부록")]
    frag = dict(story=story, bands=bands, nav=nav)
    css = """
#neStory{margin:0 0 22px}.nsk{font-size:12.5px;font-weight:800;letter-spacing:.08em;color:#1d2a5b;margin:14px 0 8px}
.nkr{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.nk{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:12px 14px}
.nkl{font-size:12.5px;font-weight:700;color:#6b7280}.nkv{font-family:Outfit,sans-serif;font-size:28px;font-weight:800;color:#1d2a5b;margin:2px 0 4px}.nks{font-size:12.5px;line-height:1.55;color:#4b5563}
.nfl{display:grid;grid-template-columns:1fr 22px 1fr 22px 1fr;align-items:stretch}.nar{display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;color:#9ca3af}
.nb{background:#fff;border:1px solid #e5e7eb;border-top:5px solid #15803d;border-radius:14px;padding:12px 14px;display:flex;flex-direction:column}
.nb.s2{border-top-color:#2563eb}.nb.s3{border-top-color:#b42318}.nbk{font-size:13px;font-weight:800;color:#15803d}.nb.s2 .nbk{color:#2563eb}.nb.s3 .nbk{color:#b42318}
.nbh{font-size:15px;font-weight:700;line-height:1.55;margin:6px 0 8px;color:#111827}.nb ul{margin:0 0 10px;padding-left:18px;font-size:13.5px;line-height:1.6;color:#374151;flex:1}
.nba{font-size:13px;font-weight:700;color:#1d2a5b;text-decoration:none}.nba:hover{text-decoration:underline}.nsn{font-size:13px;color:#6b7280;margin:10px 0 0}
.nband{display:flex;gap:12px;align-items:baseline;flex-wrap:wrap;margin:34px 0 10px;padding:10px 16px;border-radius:12px;background:#f0fdf4;border-left:6px solid #15803d;scroll-margin-top:60px}
.nband b{font-size:17px;color:#14532d}.nband span{font-size:13.5px;color:#374151}.nband.s2{background:#eff6ff;border-left-color:#2563eb}.nband.s2 b{color:#1e3a8a}
.nband.s3{background:#fef3f2;border-left-color:#b42318}.nband.s3 b{color:#7a271a}.nband.s4,.nband.s5{background:#f3f4f6;border-left-color:#1d2a5b}.nband.s4 b,.nband.s5 b{color:#1d2a5b}
@media(max-width:900px){.nkr{grid-template-columns:repeat(2,1fr)}.nkv{font-size:20px;overflow-wrap:anywhere}.nfl{grid-template-columns:1fr}.nar{transform:rotate(90deg);height:24px}}
"""
    js = """
<script type="application/json" id="neR80">""" + json.dumps(frag, ensure_ascii=False).replace("</", "<\\/") + """</script>
<style>""" + css + f"""</style>
<script>
(function(){{
  function run(){{
    var F=JSON.parse(document.getElementById('neR80').textContent);
    var H=document.getElementById('ptH'); if(H&&!document.getElementById('neStory')){{ var w=document.createElement('div'); w.innerHTML=F.story; H.after(w.firstChild); }}
    var add=document.getElementById('neAdd'), c3=document.getElementById('c3'); if(add&&c3) c3.appendChild(add);
    document.querySelectorAll('#neMkt li').forEach(function(e){{ e.innerHTML=e.innerHTML.replace('(아래 PART 04)','(이 PART 끝의 시장 추가 모델 카드)'); }});
    Object.keys(F.bands).forEach(function(id){{ var s=document.getElementById(id), v=F.bands[id]; if(!s||document.getElementById(v[1])) return;
      var d=document.createElement('div'); d.className='nband '+v[0]; d.id=v[1]; d.innerHTML='<b></b><span></span>'; d.firstChild.textContent=v[2]; d.lastChild.textContent=v[3]; s.before(d); }});
    ['c3','c5'].forEach(function(id){{ var n=0; document.querySelectorAll('#'+id+' .sec-h .sk').forEach(function(e){{ n++; e.textContent='①②③④⑤⑥⑦⑧⑨⑩⑪⑫'[n-1]||n; }}); }});
    var nav=document.querySelector('.cnav'); if(nav){{ var a0=nav.querySelector('a'); var cls=a0?a0.className:'ch'; nav.querySelectorAll('a').forEach(function(a){{ a.remove(); }});
      F.nav.forEach(function(x){{ var a=document.createElement('a'); a.className=cls.replace(/\\bon\\b/,'').trim(); a.href=x[0]; a.textContent=x[1]; nav.appendChild(a); }}); }}
    function src(root){{ root.querySelectorAll('td').forEach(function(td){{ var t=td.textContent.trim(); if(!/^calc\\./.test(t)) return;
        td.textContent=/^calc\\.plan\\.rows/.test(t)?'모델별 물량 계산의 합계':/^calc\\.plan/.test(t)?'지역별 물량 계산 결과':/^calc\\.own\\.(avg|ly_avg)/.test(t)?'MLB 판매율 평균 계산':/^calc\\.own\\.combos/.test(t)?'MLB 라벨 조합별 판매 계산':/^calc\\.own/.test(t)?'MLB 라벨값별 판매 계산':/^calc\\.color/.test(t)?'MLB 컬러별 판매·발주 계산':'계산 결과'; }});
      root.querySelectorAll('td').forEach(function(td){{ var t=td.textContent.trim(), m=t.match(/^(한국|중국) {_SN.plan} 제안\\(pcs\\)$/); if(m) td.textContent=m[1]+' {_SN.plan} 제안 — 시장 추가 시험 물량을 더하기 전(pcs)'; }}); }}
    var tw=document.createTreeWalker(document.querySelector('main')||document.body, NodeFilter.SHOW_TEXT), nd; while((nd=tw.nextNode())){{ if(nd.nodeValue.indexOf('scripts/')>=0) nd.nodeValue=nd.nodeValue.replace(/\s*\(계산 스크립트 scripts\/[\w.]+\)/,''); }}
    src(document); document.addEventListener('toggle', function(ev){{ if(ev.target.open) src(ev.target); }}, true);
    document.querySelectorAll('details[open]').forEach(function(d){{ d.open=false; }});
  }}
  var n=0; (function wait(){{ var ok=document.getElementById('neAdd')&&document.getElementById('neMkt')&&document.querySelector('#ptH .hl0')&&document.documentElement.getAttribute('data-u47done')==='1'; if(ok||n>500){{ setTimeout(run,30); }} else {{ n++; setTimeout(wait,30); }} }})();
}})();
</script>
"""
    out = base.replace("</body>", js + "</body>")
    of = ROOT / "new/r79" / f"{stem}_r80.html"
    of.write_text(out, encoding="utf-8")
    print("ok", of, f"{len(out):,}자", dict(n28=n28, keep=n_keep, add=n_add, grow=n_grow, move=n_move, dna=n_dna, street=n_street, watch=n_watch, tk=tk, tc=tc, v28=v28))


if __name__ == "__main__":
    main(sys.argv[1])
