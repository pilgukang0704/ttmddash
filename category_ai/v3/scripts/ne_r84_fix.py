"""R84 — R83 리뷰에서 나온 빈틈을 메운다(로컬 검토본, 게시 전).

입력  new/r79/<STEM>_r83.html · review/new/<STEM>_calc.json · new/r79/<STEM>_r80.html(빠진 원문 문장 찾기용)
출력  new/r79/<STEM>_r84.html
  python scripts/ne_r84_fix.py TS_28S

R83과 다른 점
  1. 조합 근거 복원 — 26S·25S 두 해 모두 판매율이 높았던 조합 상위 5개를 사진 카드로 PART 01에 넣는다
     (조합 판매율 · 모델 수 · 28S에 남는 모델 수 · 28S 물량 비중). 매트릭스 '늘림' 판정의 근거다.
  2. 컬럼별 순위 ▲▼ 문장 — 비중 변화가 0.5%p 미만인 문장은 접힘으로 옮긴다.
  3. 지역 재배정 9개 — 모델·방향·물량을 PART 04 라이프스타일 블록 끝에 다시 보이게 한다.
  4. 티몰 COMFORTABLE 36.7% 재검토 조건 문장 — R81에서 시장 신호 카드와 함께 빠진 원문을 티몰 카드에 되돌린다.
  5. RED 카드 숫자에 '게시물 기준' 이름을 붙이고, 시장 vs MLB 표 숫자 열을 오른쪽 정렬한다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import os
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def pct(a, b):
    return round(a * 100 / b, 1) if b else 0.0


def main():
    stem = sys.argv[1] if len(sys.argv) > 1 else "TS_28S"
    src = ROOT / "new/r79" / f"{stem}_r83.html"
    calc = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    rows = calc["plan"]["rows"]
    m27 = {m["code"]: m for m in calc["models27"]}
    tot27 = sum((m["ord_kor"] or 0) + (m["ord_chn"] or 0) for m in calc["models27"])
    tot28 = sum(v["KOR"] + v["CHN"] for v in rows.values())

    # 1) 두 해 모두 높은 조합 상위 5개(전체 기준, 모델 3개 이상)
    combos = [c for c in calc["own"]["combos"]["ALL"]
              if c.get("verdict") == "확실" and c.get("dir") == "높음" and c["n"] >= 3 and (c.get("ly_n") or 0) >= 3]
    combos.sort(key=lambda c: -c["st"])
    # 12/21 조합 사진 = 26S 판매 1위 모델 사진(자료 묶음) — 페이지·27S에 없는 모델이면 빈 사진이 됐다(TR 3FTRB1561)
    _pk = {}
    for _f in (Path(os.environ.get("NE_PACKS", ROOT / "new/r79/override/packs"))).glob(f"{stem}*.json"):
        for _m in re.finditer(r'"([0-9A-Z]{9})", "prdt_nm": "[^"]*", "img": "(http[^"]+)"', _f.read_text(encoding="utf-8")):
            _pk.setdefault(_m.group(1), _m.group(2))
    _pimg = lambda code: _pk.get(code, "")
    top = []
    seen = set()
    for c in combos:
        key = frozenset(c["models"])
        if key in seen:
            continue
        seen.add(key)
        ny = [x for x in c.get("ny_codes", []) if x in m27]
        o27 = sum((m27[x]["ord_kor"] or 0) + (m27[x]["ord_chn"] or 0) for x in ny)
        keep = [x for x in ny if rows.get(x, {}).get("KOR", 0) + rows.get(x, {}).get("CHN", 0) > 0]
        q28 = sum(rows[x]["KOR"] + rows[x]["CHN"] for x in keep)
        top.append({"name": c["name"], "n": c["n"], "st": c["st"], "ly_n": c["ly_n"], "ly_st": c["ly_st"],
                    "top": c["top"], "top_pct": c["top_pct"], "ex": c.get("ex_top_st"),
                    "n27": len(ny), "n28": len(keep), "s27": pct(o27, tot27), "s28": pct(q28, tot28),
                    "img27": m27[ny[0]]["img"] if ny else "", "img": _pimg(c["top"])})
        if len(top) == 5:
            break
    print('조합 후보', len(combos))
    avg = calc["own"]["avg"]

    # 3) 지역 재배정
    word = {"KOR": "한국", "CHN": "중국"}
    shift = []
    for s in calc["plan"]["shift"]:
        m = m27.get(s["code"], {})
        shift.append({"code": s["code"], "name": m.get("name", ""), "frm": word[s["frm"]], "to": word[s["to"]],
                      "qty": s["qty"], "ls": m.get("lifestyle", ""), "fit": m.get("fit", ""),
                      "vk": (m.get("KOR") or {}).get("verdict", "").replace("(단독)", ""), "vc": (m.get("CHN") or {}).get("verdict", "").replace("(단독)", "")})
    shift.sort(key=lambda x: -x["qty"])

    # 4) 빠진 원문 문장(R80 화면 글에서 그대로)
    r80 = (ROOT / "new/r79" / f"{stem}_r80.html").read_text(encoding="utf-8")
    m = re.search(r"티몰 8월 티셔츠 판매액에서는 COMFORTABLE 핏 비중이[^<]{0,600}?니다\.(?:[^<]{0,400}?니다\.)?", r80)
    tm_line = m.group(0) if (m and stem.startswith("TS_")) else ""   # TS 전용 문장(다른 품목 화면에도 TS 자료 묶음이 들어 있어 잘못 잡힘)

    data = {"combos": top, "avg": avg, "shift": shift, "tm": tm_line, "item": stem.split("_")[0], **({"fw": True} if _SN.fw and stem == "TS" else {})}   # 12/21 FW TS: 아래 TS 전용 JS 조건(28S)이 FW TS에서 돌지 않게
    html = src.read_text(encoding="utf-8")
    js = JS.replace("__D__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    of = ROOT / "new/r79" / f"{stem}_r84.html"
    # 12/21 사용자: Summary가 사진→옛 라운드→최종 순으로 바뀌어 보인다. build_site 가림막(u47w)은 원래 화면 조립이 끝나면 걷히는데,
    # 새 판 단계(r79~r84)는 그 뒤 0.3~0.6초씩 기다렸다 차례로 돈다 → r84 가 끝날 때까지 두 번째 가림막(neW)을 유지한다(9초 뒤엔 무조건 연다).
    gate = ("<style id=neGate>html.neW body{visibility:hidden!important}html.neW::after{content:'화면을 준비하고 있습니다…';visibility:visible;position:fixed;"
            "top:38%;left:0;right:0;text-align:center;color:#6b7280;font:15px/1.5 system-ui,sans-serif}</style>"
            "<script>(function(){var d=document.documentElement;d.classList.add('neW');var t0=Date.now(),iv=setInterval(function(){var b=document.body;"
            "if((b&&b.getAttribute('data-r84')==='1'&&(!window.__NEINS||b.getAttribute('data-ins')==='1'))||Date.now()-t0>9000){clearInterval(iv);d.classList.remove('neW');}},50);})();</script>")
    if stem.startswith("RS_"):   # 12/21 RS 짧은 판: 늘림·시장 추가·DNA 변경이 모두 0개라 공통 문장이 "0묶음()"·"0개는 입니다"처럼 읽힌다 → 문장 단위로 바꾼다(다른 품목 그대로)
        import re as _re
        for a_, b_ in [
            ("MLB는 0묶음(), 모두 0개를 더합니다.", "티몰·RED·인스타·경쟁사 자료가 없어 시장 추가 모델은 두지 않습니다."),
            ("시장에 많은데 MLB에 없던 구성은 0묶음(), 모두 0개를 시험 물량으로 더합니다.", "티몰·RED·인스타·경쟁사 자료가 없어 시장 추가 모델과 시험 물량은 두지 않습니다."),
            ("시장 추가 모델 0개는 입니다.", "자료가 없어 시장 추가 모델은 정하지 않았습니다."),
            (f"우리 판매·수주에서 판매율이 두 해 모두 높았던 사양의 모델 0개는 늘릴 후보로 두되, 옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.", f"{_SN.base} 모델 2개는 {_SN.sales}·{_SN.ly} 두 해 판매 근거가 없어 늘리지 않고, {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."),
            (f"{_SN.plan} RS는 {_SN.base_ord} 모델 2개 중 2개를 유지하고 시장 추가 모델 0개를 더해 2개로 구성합니다.", f"{_SN.plan} RS는 {_SN.base_ord} 모델 2개를 그대로 유지합니다."),
            (f"{_SN.plan} 라이프스타일별 모델 수는 {_SN.base_ord} 대비 Sportive 1개에서 1개로, Street 0개에서 0개로, Outdoor 1개에서 1개로 바꿉니다.", f"{_SN.plan} 라이프스타일별 모델 수는 {_SN.base_ord}와 같이 Sportive 1개, Outdoor 1개이고 Street 모델은 없습니다."),
            ("Sportive 1개에서 1개. Street 0개에서 0개. Outdoor 1개에서 1개.", f"Sportive 1개, Outdoor 1개로 {_SN.base_ord}와 같습니다. Street 모델은 없습니다."),
            (f"{_SN.plan} 물량은 {_SN.base_ord} 6,190pcs보다 0.0% 적습니다. 한국 물량은 0.0% 줄고, 중국 물량은 0.0% 줄어듭니다.", f"{_SN.plan} 물량은 {_SN.base_ord} 6,190pcs와 같습니다. {_SN.base}처럼 중국 물량은 두지 않습니다."),
            (f"{_SN.plan} 물량은 {_SN.base} 한국 발주 5,600pcs에서 5,600pcs로 0.0% 줄어듭니다. 라이프스타일별 한국 물량 증감(pcs)은 Sportive +0, Street +0, Outdoor +0이고, 그중 시장 추가 시험 물량은 0pcs입니다.", f"{_SN.plan} 한국 물량은 {_SN.base} 한국 발주와 같은 5,600pcs입니다."),
            (f"{_SN.plan} 한국 물량은 {_SN.base} 한국 발주 5,600pcs에서 5,600pcs로, 중국 물량은 {_SN.base} 중국 발주 0pcs에서 0pcs로 정합니다.", f"{_SN.plan} 한국 물량은 {_SN.base} 한국 발주와 같은 5,600pcs이고, 중국 물량은 두지 않습니다."),
            ("DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "DNA 기준과 다른 사양의 모델이 없어 사양은 바꾸지 않습니다."),
            (f"DNA 기준과 다른 사양의 {_SN.plan} RS 모델은 0개입니다.", f"{_SN.plan} RS 모델 2개는 모두 DNA 기준과 다른 사양이 없습니다."),
            ("사양을 바꾸는 모델 0개", "사양을 바꾸는 모델 없음"),
            (f"MLB는 {_SN.base_ord} 모델 2개 중 2개를 {_SN.plan}에 유지하고, 시장 추가 모델 0개를 더합니다.", f"MLB는 {_SN.base_ord} 모델 2개를 {_SN.plan}에 그대로 유지하고, 시장 추가 모델은 두지 않습니다."),
            (f"DNA 기준과 다른 사양이라 {_SN.plan}에 사양을 바꾸는 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꾸는 모델은 없습니다."),
            (f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {_SN.plan}에 유지합니다. 제외 모델이 없어 옮겨 올 물량이 없으므로 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.", f"{_SN.base} 모델 2개 모두 {_SN.sales}에 같은 사양 모델이 없거나 1개뿐이기 때문에, MLB는 {_SN.base_ord} 모델과 물량을 그대로 둡니다."),
            ("유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "두 해 판매 근거가 없어 늘릴 후보 모델은 없습니다."),
            ("시장 추가 모델은 0묶음이고, 시험 물량은 한국 0pcs, 중국 0pcs입니다.", "티몰·RED·인스타·경쟁사 자료가 없어 시장 추가 모델과 시험 물량은 두지 않습니다."),
            (f"Street 모델 수를 {_SN.base_ord} 0개에서 0개로 유지합니다.", f"{_SN.base}에 Street 모델이 없어 {_SN.plan}에 다시 둘지는 PART 05 결정 1에서 정합니다."),
            (f"{_SN.plan} Wellness 모델은 없습니다. 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", f"{_SN.plan} Wellness 모델은 없습니다."),
            ("시장 추가 모델 0개 — 시장에 많은데 MLB에 없던 구성", "시장 추가 모델 — 자료가 없어 두지 않습니다"),
            # 옛 원고(R78) 기사 해석 중 새 판(Street 없음·중국 없음·모델 2개)과 어긋나는 문장
            (f"{_SN.plan} 중국 Street는 {_SN.sales}와 같은 Over 핏을 지킵니다.", f"{_SN.base}·{_SN.plan}에는 중국 물량이 없어 참고로만 둡니다."),
            ("반팔 비중을 줄이라는 회의 방향에 맞춰 모델은 3개로만 둡니다.", f"반팔 비중을 줄이라는 회의 방향에 맞춰 {_SN.plan} 모델은 {_SN.base}와 같은 2개로 둡니다."),
            ("MLB는 반팔 맨투맨 모델을 3개로만 두고 기능 소재를 지킵니다.", f"{_SN.base} 두 모델 모두 Cool Touch·UV 차단 기능 소재입니다."),
            (f"{_SN.plan} Street 우븐 반팔은 이 소재 흐름을 반팔로 가져온 모델입니다.", f"Street 우븐 반팔을 {_SN.plan}에 다시 둘지는 PART 05 결정 1에서 정합니다."),
        ]:
            html = html.replace(a_, b_)
        html = _re.sub(fr"{_SN.plan} 모델 중 0개가 라이프스타일 DNA 기준\(그래픽·핏·소재·컬러\)과 다른 사양이기 때문에,(.{{0,120}}?)이 모델들의 사양을 바꿉니다",
                       fr"{_SN.plan} 유지 모델 2개가 DNA 기준과 다른 사양이 아니기 때문에,\1사양을 바꾸지 않습니다", html, flags=_re.S)
        html = _re.sub(fr"판매율이 두 해 모두 높은 조합을 키우고 시장 빈칸을 채우기 때문에,(.{{0,120}}?){_SN.plan} 모델은 2개에서 2개가 됩니다",
                       fr"판매·시장 근거로 바꿀 모델이 없기 때문에,\g<1>{_SN.plan} 모델은 {_SN.base_ord}와 같은 2개입니다", html, flags=_re.S)
        html = _re.sub(r"시장 추가 0개는 모두\s+칸에 들어갑니다", f"시장 추가 모델 없이 {_SN.base_ord} 2개 그대로입니다", html)
    if stem == "DP_28S":   # 12/21 DP: DNA 변경 0개·모델 수가 같은 라이프스타일 — 공통 문장이 "0개는 바꿉니다"·"21개에서 21개"로 읽힌다(다른 품목 그대로)
        import re as _re
        for a_, b_ in [
            (f"MLB는 유지하는 {_SN.base} 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.", f"MLB는 유지하는 {_SN.base} 모델 25개의 사양을 바꾸지 않습니다. 25개 모두 DNA 기준과 다른 사양이 없습니다."),
            ("MLB는 시장 추가 모델 중 Sportive를 뺀 0묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
             "MLB는 시장 추가 Oldmoney × Straight 모델의 로고·컬러를 Oldmoney DNA 기준에 맞춰 정했습니다."),
            ("사양을 바꾸는 모델 0개", "사양을 바꾸는 모델 없음"),
            ("DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "DNA 기준과 다른 사양의 모델이 없어 사양은 바꾸지 않습니다."),
            (f"DNA 기준과 다른 사양의 {_SN.plan} DP 모델은 0개입니다.", f"{_SN.plan} 기본 구성 25개는 모두 DNA 기준과 다른 사양이 없습니다."),
            ("DNA 기준에 맞춰 사양을 바꿀 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꿀 모델은 없습니다."),
            (f"{_SN.plan} Wellness 모델은 없습니다. 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", f"{_SN.plan} Wellness 모델은 없습니다."),
            ("Street 21개에서 21개. Oldmoney 3개에서 4개. Sportive 1개에서 1개.", f"Street 21개와 Sportive 1개는 {_SN.base_ord}와 같고, Oldmoney 모델은 3개에서 4개로 늘립니다."),
            (f"{_SN.plan} 라이프스타일별 모델 수는 {_SN.base_ord} 대비 Street 21개에서 21개로, Oldmoney 3개에서 4개로, Sportive 1개에서 1개로 바꿉니다.",
             f"{_SN.plan} Street 21개와 Sportive 1개는 {_SN.base_ord}와 모델 수가 같고, Oldmoney 모델은 3개에서 4개로 늘립니다."),
            (f"사양의 모델 8개는 늘릴 후보로 두되, 옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.", f"사양의 모델 8개는 늘릴 후보로 두되, 옮겨 올 물량이 없어 이 모델들의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."),
            ("판매율이 두 해 모두 높은 조합을 키우고 시장 빈칸을 채우기 때문에", "판매율이 두 해 모두 높은 조합을 유지하고 시장 빈칸을 채우기 때문에"),
        ]:
            html = html.replace(a_, b_)
        html = _re.sub(fr"{_SN.plan} 모델 중 0개가 라이프스타일 DNA 기준\(그래픽·핏·소재·컬러\)과 다른 사양이기 때문에,(.{{0,120}}?)이 모델들의 사양을 바꿉니다",
                       fr"{_SN.plan} 기본 구성 25개 모두 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이 없기 때문에,\1사양을 바꾸지 않습니다", html, flags=_re.S)
    if stem == "DS_28S":   # 12/21 DS 짧은 판: 늘림·DNA 변경 0개, 라벨 컬럼 없음(핏·기장만), RED 기장 라벨은 상의 기준 — 공통 문장·빈 칸을 고친다(다른 품목 그대로)
        import re as _re
        for a_, b_ in [
            (f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {_SN.plan}에 유지합니다. 제외 모델이 없어 옮겨 올 물량이 없으므로 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.",
             f"{_SN.base_ord} 모델 6개 모두 {_SN.sales}·{_SN.ly} 두 해 판매 근거가 없어 늘리거나 뺄 근거가 없기 때문에, MLB는 {_SN.base_ord} 모델과 물량을 {_SN.plan}에 그대로 둡니다."),
            ("유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "두 해 판매 근거가 없어 늘릴 후보 모델은 없습니다."),
            (f"우리 판매·수주를 보고 고른 늘릴 후보 모델은 0개입니다. 제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.",
             f"{_SN.base} 모델 6개는 두 해 판매 근거가 없어 늘리지 않고, {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."),
            (f"MLB는 유지하는 {_SN.base} 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.", f"MLB는 유지하는 {_SN.base} 모델 6개의 사양을 바꾸지 않습니다. 6개 모두 DNA 기준과 다른 사양이 없습니다."),
            ("MLB는 시장 추가 모델 중 Sportive를 뺀 0묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
             "시장 추가 Street × A Line 모델의 그래픽·컬러는 Street DNA 기준(그래픽만으로 승부하지 않는 Feminine Street)에 맞춰 정합니다."),
            (f"DNA 기준과 다른 사양이라 {_SN.plan}에 사양을 바꾸는 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꾸는 모델은 없습니다."),
            ("사양을 바꾸는 모델 0개", "사양을 바꾸는 모델 없음"),
            ("DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "DNA 기준과 다른 사양의 모델이 없어 사양은 바꾸지 않습니다."),
            (f"DNA 기준과 다른 사양의 {_SN.plan} DS 모델은 0개입니다.", f"{_SN.plan} DS 모델 6개는 모두 DNA 기준과 다른 사양이 없습니다."),
            ("DNA 기준에 맞춰 사양을 바꿀 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꿀 모델은 없습니다."),
            (f"{_SN.plan} Wellness 모델은 없습니다. 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", f"{_SN.plan} Wellness 모델은 없습니다."),
            (f"우리 판매·수주에서 판매율이 두 해 모두 높았던 사양의 모델 0개는 늘릴 후보로 두되, 옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.",
             f"{_SN.base} 모델 6개는 {_SN.sales}·{_SN.ly} 두 해 판매 근거가 없어 늘리지 않고, {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."),
            ("판매율이 두 해 모두 높은 조합을 키우고 시장 빈칸을 채우기 때문에", f"{_SN.base_ord} 모델을 모두 유지하고 시장 빈칸을 채우기 때문에"),
            (f"한국 {_SN.sales} 판매율 상위 컬러 단위 0개 (입고 1,000pcs 이상)", f"한국 {_SN.sales} 판매율 상위 컬러 단위 — 입고 1,000pcs 이상인 컬러 단위가 없습니다"),
            (f"한국 {_SN.sales} 판매율 상위 컬러 단위 0개 (입고 1,000장 이상)", f"한국 {_SN.sales} 판매율 상위 컬러 단위 — 입고 1,000장 이상인 컬러 단위가 없습니다"),
            ("A Line A Line Skirt 데님 스커트", "A Line 데님 스커트"),
            ("물량 축소의 결과이므로,", "물량 축소의 결과입니다."),
            (" 한국은 판매가 확인된 사양과 컬러를 골라 싣고, 중국은 잘 팔린 핏의 모델 수로 물량을 받습니다.", ""),
        ]:
            html = html.replace(a_, b_)
        html = _re.sub(r"진스커트(?! 가 들어간)", "데님 스커트", html)
        # 시장 추가 A Line 카드의 근거에 섞인 Column Skirt(롱 기장, 추가하지 않음) 문장을 뺀다
        html = _re.sub(r"<li>디자인 Column Skirt 비중은 경쟁사 Feminine[^<]*?<\\/li>", "", html)
        html = _re.sub(fr"(?: / | )?디자인 Column Skirt 비중은 경쟁사 Feminine 상품에서 [\d.]+%이고, MLB Street\(WOMEN(?:'|&#x27;)S\) {_SN.plan} 기본 구성에서는 0\.0%입니다\.", "", html)
        html = html.replace("그래픽은 등판·작은 로고·자수로 냅니다", "그래픽은 작은 로고·자수로 냅니다")
        html = html.replace("우리 판매·수주에서 유지하고 늘릴 모델을 고르고, 시장에 많은데 MLB에 없던 구성을 더한 뒤, DNA 기준에 맞춰 사양을 바꿉니다.", f"우리 판매·수주로 {_SN.base} 모델을 유지할지 정하고, 시장에 많은데 MLB에 없던 구성을 더한 뒤, DNA 기준과 다른 사양이 있는지 점검했습니다. DS는 사양을 바꿀 모델이 없습니다.")   # 같은 품목을 한 이름으로(네이버 키워드 목록의 '진스커트'는 키워드라 그대로)
        html = _re.sub(fr"{_SN.plan} 모델 중 0개가 라이프스타일 DNA 기준\(그래픽·핏·소재·컬러\)과 다른 사양이기 때문에,(.{{0,120}}?)이 모델들의 사양을 바꿉니다",
                       fr"{_SN.plan} 유지 모델 6개가 DNA 기준과 다른 사양이 아니기 때문에,\1사양을 바꾸지 않습니다", html, flags=_re.S)
        # 화면 조립 뒤에 생기는 칸: RED 기장(상의 기준) 표, 라벨 컬럼이 없어 빈 '컬럼별 순위'·'조합 안 컬러' 칸, '이너 라벨' 제목
        js = ("<script>(function(){function f(){var c=document.getElementById('cnm'); if(c){c.querySelectorAll('p.note').forEach(function(p){ if(/^기장 — 착장 아이템/.test(p.textContent.trim())){ var n=p.nextElementSibling; if(n&&n.classList.contains('tw')) n.remove(); p.textContent='기장 — RED 기장 라벨은 상의 기준(엉덩이·허벅지·무릎)이라 스커트 기장 비교에 쓰지 않습니다.'; }});}"
              "var r=document.getElementById('c2r'); if(r&&!r.querySelector('table,.ncard,figure')) r.remove();"
              "document.querySelectorAll('details.brief-more').forEach(function(d){ var s=d.querySelector('summary'); if(s&&/두 해 모두 높았던 조합 안 컬러/.test(s.textContent)&&!d.querySelector('tbody tr')) d.remove(); });"
              "document.querySelectorAll('.sec-h').forEach(function(h){ if(/이너 라벨 컬럼별 순위/.test(h.textContent)){ var sk=h.querySelector('.sk'); h.textContent=h.textContent.replace(/^[①-⑩]?/,'').replace('이너 라벨 컬럼별 순위','핏·기장·상품명 묶음'); if(sk) h.prepend(sk); }});"
              "var ks=document.querySelectorAll('#c1lab .sec-h .sk'); if(ks.length){ var N='①②③④⑤⑥⑦⑧⑨⑩⑪⑫', i0=N.indexOf(ks[0].textContent.trim()); if(i0>=0) ks.forEach(function(k,i){ k.textContent=N.charAt(i0+i)||k.textContent; }); }}"
              "[0,400,1200,2500,5000,8000].forEach(function(t){setTimeout(f,t);}); document.addEventListener('DOMContentLoaded',f);})();</script>") + js
    if stem == "DK_28S":   # 12/21 DK 짧은 판: 늘림·DNA 변경 0개, 시장 추가는 Street 2묶음(Sportive 없음) — 공통 문장이 "0개"·"Sportive를 뺀"으로 읽히는 곳을 고친다(다른 품목 그대로)
        import re as _re
        for a_, b_ in [
            (f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {_SN.plan}에 유지합니다. 제외 모델이 없어 옮겨 올 물량이 없으므로 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.",
             f"{_SN.base_ord} 모델은 Harrington 1개뿐이고 같은 사양의 판매 이력이 없어 늘리거나 뺄 근거가 없기 때문에, MLB는 이 모델을 {_SN.base_ord} 물량 그대로 {_SN.plan}에 둡니다."),
            ("유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "판매 이력이 없어 늘릴 후보 모델은 없습니다."),
            (f"MLB는 유지하는 {_SN.base} 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.", f"MLB는 유지하는 {_SN.base} Harrington의 사양을 바꾸지 않습니다. DNA 기준과 다른 사양이 없습니다."),
            ("MLB는 시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
             "MLB는 시장 추가 Street 2묶음(WOMEN'S·UNISEX)의 그래픽·컬러를 Street DNA 기준(여성은 Feminine Street)에 맞춰 정합니다."),
            (f"DNA 기준과 다른 사양이라 {_SN.plan}에 사양을 바꾸는 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꾸는 모델은 없습니다."),
            ("사양을 바꾸는 모델 0개", "사양을 바꾸는 모델 없음"),
            ("DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "DNA 기준과 다른 사양의 모델이 없어 사양은 바꾸지 않습니다."),
            (f"DNA 기준과 다른 사양의 {_SN.plan} DK 모델은 0개입니다.", f"{_SN.plan} 데님 재킷 모델 3개는 모두 DNA 기준과 다른 사양이 없습니다."),
            ("DNA 기준에 맞춰 사양을 바꿀 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꿀 모델은 없습니다."),
            (f"{_SN.plan} Wellness 모델은 없습니다. 스킨톤(pink·beige·brown) 컬러가 없는 모델 0개는 스킨톤 컬러 추가를 검토합니다.", f"{_SN.plan} Wellness 모델은 없습니다."),
            (f"우리 판매·수주에서 판매율이 두 해 모두 높았던 사양의 모델 0개는 늘릴 후보로 두되, 옮겨 올 물량이 없어 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.",
             f"{_SN.base} Harrington은 판매 이력이 없어 늘리지 않고, {_SN.plan} 물량은 {_SN.base_ord}와 같습니다."),
            ("판매율이 두 해 모두 높은 조합을 키우고 시장 빈칸을 채우기 때문에", f"{_SN.base_ord} 모델을 유지하고 시장 빈칸을 채우기 때문에"),
            ("우리 판매·수주에서 유지하고 늘릴 모델을 고르고, 시장에 많은데 MLB에 없던 구성을 더한 뒤, DNA 기준에 맞춰 사양을 바꿉니다.",
             f"우리 판매·수주로 {_SN.base} 모델을 유지할지 정하고, 시장에 많은데 MLB에 없던 구성을 더한 뒤, DNA 기준과 다른 사양이 있는지 점검했습니다. 데님 재킷은 사양을 바꿀 모델이 없습니다."),
            (f"기능 없는 {_SN.plan} DK 모델 1개는", f"기능 없는 {_SN.base} Harrington은"),
            (f"한국 {_SN.sales} 판매율 상위 컬러 단위 0개 (입고 1,000pcs 이상)", f"한국 {_SN.sales} 판매율 상위 컬러 단위 — 입고 1,000pcs 이상인 컬러 단위가 없습니다"),
            (f"한국 {_SN.sales} 판매율 상위 컬러 단위 0개 (입고 1,000장 이상)", f"한국 {_SN.sales} 판매율 상위 컬러 단위 — 입고 1,000장 이상인 컬러 단위가 없습니다"),
            ("Over trucker jacket · 크롭 데님 재킷", "크롭 기장 Over trucker jacket"),
            ("Comfortable trucker jacket 데님 재킷", "Comfortable 핏 trucker jacket"),
            ("trucker jacket 데님 재킷", "trucker jacket"),
            ("× Over 크롭 기장 Over trucker jacket", "× 크롭 기장 Over trucker jacket"),
            ("× Comfortable Comfortable 핏 trucker jacket", "× Comfortable 핏 trucker jacket"),
            (f"{_SN.plan} DK는", f"{_SN.plan} 데님 재킷은"), (f"{_SN.plan} DK 한눈에 보기", f"{_SN.plan} 데님 재킷 한눈에 보기"), ("DK 전체 45.8%", "데님 재킷 전체 45.8%"),
            ("무신사 DK 랭킹", "무신사 데님 재킷 랭킹"), ("DK 라벨 기준", "데님 재킷 라벨 기준"), ("DK 생산 리드타임", "데님 재킷 생산 리드타임"),
            ("진자켓 스타일이 아직 없음", "데님 재킷 스타일이 아직 없음"), ("진자켓 전용 라벨 기준", "데님 재킷 전용 라벨 기준"),
        ]:
            html = html.replace(a_, b_)
        html = _re.sub(fr"{_SN.plan} 모델 중 0개가 라이프스타일 DNA 기준\(그래픽·핏·소재·컬러\)과 다른 사양이기 때문에,(.{{0,120}}?)이 모델들의 사양을 바꿉니다",
                       fr"{_SN.plan} 데님 재킷 모델 3개가 DNA 기준과 다른 사양이 아니기 때문에,\1사양을 바꾸지 않습니다", html, flags=_re.S)
    if stem == "SK_28S":   # 12/21 SK: DNA 변경 0개·모델 수가 같은 라이프스타일·Sportive 0개 — 공통 문장이 "0개는 바꿉니다"·"4개에서 4개"로 읽히고, RED 기장 라벨은 상의 기준(다른 품목 그대로)
        import re as _re
        SKFIX = [
            (f"MLB는 유지하는 {_SN.base} 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.", f"MLB는 유지하는 {_SN.base} 모델 19개의 사양을 바꾸지 않습니다. 19개 모두 DNA 기준과 다른 사양이 없습니다."),
            ("MLB는 시장 추가 모델 중 Sportive를 뺀 1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.",
             "MLB는 시장 추가 Wellness·Street 2묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다."),
            (f"DNA 기준과 다른 사양이라 {_SN.plan}에 사양을 바꾸는 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꾸는 모델은 없습니다."),
            ("사양을 바꾸는 모델 0개", "사양을 바꾸는 모델 없음"),
            ("DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "DNA 기준과 다른 사양의 모델이 없어 사양은 바꾸지 않습니다."),
            (f"DNA 기준과 다른 사양의 {_SN.plan} SK 모델은 0개입니다.", f"{_SN.plan} SK 기본 구성 19개는 모두 DNA 기준과 다른 사양이 없습니다."),
            ("DNA 기준에 맞춰 사양을 바꿀 모델은 0개입니다.", "DNA 기준과 다른 사양의 모델이 없어 사양을 바꿀 모델은 없습니다."),
            ("판매율이 두 해 모두 높은 조합을 키우고 시장 빈칸을 채우기 때문에", f"판매율이 두 해 모두 높은 조합의 {_SN.base} 모델을 유지하고 시장 빈칸을 채우기 때문에"),
            ("Street 7개에서 10개. Wellness 7개에서 10개. Outdoor 4개에서 4개. Oldmoney 1개에서 1개. Sportive 0개에서 0개.",
             f"Street는 7개에서 10개로, Wellness는 7개에서 10개로 늘리고, Outdoor 4개와 Oldmoney 1개는 {_SN.base_ord}와 같습니다. Sportive 모델은 {_SN.base}에도 {_SN.plan}에도 없습니다."),
            (f"{_SN.plan} 라이프스타일별 모델 수는 {_SN.base_ord} 대비 Street 7개에서 10개로, Wellness 7개에서 10개로, Outdoor 4개에서 4개로, Oldmoney 1개에서 1개로, Sportive 0개에서 0개로 바꿉니다.",
             f"{_SN.plan} Street 모델은 7개에서 10개로, Wellness 모델은 7개에서 10개로 늘리고, Outdoor 4개와 Oldmoney 1개는 {_SN.base_ord}와 모델 수가 같습니다."),
            (f"{_SN.base} Sportive 모델을 빼거나 더할 판매·시장 근거가 없기 때문에, Sportive 모델 수를 {_SN.base_ord} 0개에서 0개로 유지합니다.",
             f"{_SN.sales}·{_SN.base} Sportive 모델이 없고 시장 추가 후보도 참고할 {_SN.sales} 모델이 없기 때문에, {_SN.plan}에도 Sportive 모델을 두지 않습니다."),
            (f"{_SN.base} Sportive 발주 모델은 없고, {_SN.plan} Sportive 모델은 0개로 구성합니다.", f"{_SN.base} Sportive 발주 모델이 없어, {_SN.plan}에도 Sportive 모델을 두지 않습니다."),
            ("DNA Street 기준(", "Street DNA 기준("),
        ]
        for a_, b_ in SKFIX:
            print("SK fix", html.count(a_), a_[:30])
            html = html.replace(a_, b_)
        html = _re.sub(fr"{_SN.plan} 모델 중 0개가 라이프스타일 DNA 기준\(그래픽·핏·소재·컬러\)과 다른 사양이기 때문에,(.{{0,120}}?)이 모델들의 사양을 바꿉니다",
                       fr"{_SN.plan} 기본 구성 19개 모두 DNA 기준과 다른 사양이 없기 때문에,\1사양을 바꾸지 않습니다", html, flags=_re.S)
        js = ("<script>(function(){function f(){var c=document.getElementById('cnm'); if(c){c.querySelectorAll('p.note').forEach(function(p){ if(/^기장 — 착장 아이템/.test(p.textContent.trim())){ var n=p.nextElementSibling; if(n&&n.classList.contains('tw')) n.remove(); p.textContent='기장 — RED 기장 라벨은 상의 기준(엉덩이·허벅지·무릎)이라 스커트 기장 비교에 쓰지 않습니다.'; }});}}"
              "[0,400,1200,2500,5000,8000].forEach(function(t){setTimeout(f,t);}); document.addEventListener('DOMContentLoaded',f);})();</script>") + js
    if stem == "WJ_28S":   # 12/21 WJ: 공통 문장의 'N개 중 N개'·'0.0% 줄어듭니다'·0개 문장, Sportive 이유-결론 어긋남을 고친다(다른 품목 그대로)
        import re as _re
        WJFIX = [
            (f"{_SN.base_ord} 모델 37개 중 31개를", f"{_SN.base_ord} 모델 37개에서 판매율이 두 해 모두 낮은 조합의 모델 6개를 빼고 31개를"),
            (f"{_SN.plan} Wellness 모델 15개 중 DNA 기준과 다른 사양의 모델 8개는", f"{_SN.plan} Wellness 모델 가운데 DNA 기준과 다른 사양의 모델 8개는"),
            ("Outdoor 12개에서 13개. Wellness 13개에서 15개. Sportive 11개에서 10개. Street 1개에서 2개.",
             "Outdoor는 12개에서 13개로, Wellness는 13개에서 15개로, Street는 1개에서 2개로 늘리고, Sportive는 11개에서 10개로 줄입니다."),
            (f"시장에 많은데 MLB Sportive에 없던 Semi Over 바람막이 구성이 있기 때문에({_SN.sales} Sportive 판매율 60.3%, WJ 전체 59.1%), Sportive 모델 수를 {_SN.base_ord} 11개에서 10개로 줄입니다.",
             f"판매율이 두 해 모두 낮은 조합에만 해당하는 Sportive 모델 3개를 빼고, 시장에 많은데 MLB Sportive에 없던 Semi Over 바람막이 2개를 더하기 때문에({_SN.sales} Sportive 판매율 60.3%, WJ 전체 59.1%), Sportive 모델 수는 {_SN.base_ord} 11개에서 10개로 줄어듭니다."),
            ("중국 물량은 0.0% 줄어듭니다", f"중국 물량은 {_SN.base} 중국 발주와 거의 같습니다"),
            ("DNA Street 기준(", "Street DNA 기준("),
        ]
        for a_, b_ in WJFIX:
            print("WJ fix", html.count(a_), a_[:30])
            html = html.replace(a_, b_)
        html = _re.sub(fr"{_SN.base_ord} 모델 (\d+)개 중 (\d+)개를 유지하고 (\d+)개를 빼며", fr"{_SN.base_ord} 모델 \1개에서 \3개를 빼고 \2개를 유지하며", html)
        js = ("<script>(function(){var R=["
              f"[/중국 물량은 0(?:\\.0)?% 줄어듭니다/g,'중국 물량은 {_SN.base} 중국 발주와 거의 같습니다'],"
              "[/라벨 기준 6개 중 2개에서 판매율이 평균보다 높은 라벨의 모델 비중이 늘고, 4개에서는/g,'라벨 기준 6개를 보면, 텍스처(Ra)·원사 굵기 2개에서는 판매율이 평균보다 높은 라벨의 모델 비중이 늘고, 원단 중량·후가공·가격대(정가)·그래픽 세부 4개에서는'],"
              f"[/{_SN.plan} 모델 0개 \\({_SN.base_ord} 0개\\)/g,'{_SN.base} 라벨 표기가 {_SN.sales}와 달라 이 조합으로 잡히는 {_SN.base} 모델 없음'],"
              f"[/물량 비중 {_SN.base} 0\\.0% → {_SN.plan} 0\\.0%/g,'TPU 2L 커브 후속 모델의 중국 물량은 PART 05 결정 2에서 정합니다'],"
              f"[/(한국|중국) 판매율 (1위|꼴찌) (\\S+) 모델 수는 {_SN.base}와 {_SN.plan} 모두 0개이고, \\1 물량에서 차지하는 비중은 {_SN.base_ord} 0\\.0%에서 {_SN.plan} 0\\.0%로 같습니다\\./g,'$1 판매율 $2 $3 모델은 {_SN.base_ord}에도 {_SN.plan} 계획에도 없습니다.'],"
              f"[/{_SN.base_ord} 모델 (\\d+)개 중 (\\d+)개를 유지하고 (\\d+)개를 빼며/g,'{_SN.base_ord} 모델 $1개에서 $3개를 빼고 $2개를 유지하며']];"
              "function f(){var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),n; while((n=w.nextNode())){var t=n.nodeValue,u=t; R.forEach(function(r){u=u.replace(r[0],r[1]);}); if(u!==t) n.nodeValue=u;}}"
              "[0,400,1200,2500,5000,8000].forEach(function(t){setTimeout(f,t);}); document.addEventListener('DOMContentLoaded',f); document.addEventListener('toggle',function(){setTimeout(f,50);},true);})();</script>") + js
    if stem in ("TO_28S", "PQ_28S"):   # 12/21 TO·PQ: 늘릴 후보 0개 — r80 1단계 공통 문장이 '두 해 높았던 사양이 있다'로 읽힘(다른 품목 그대로)
        html = html.replace(f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {_SN.plan}에 유지합니다. 제외 모델이 없어 옮겨 올 물량이 없으므로 {_SN.plan} 물량은 {_SN.base_ord}와 같습니다.",
                            f"{_SN.sales}·{_SN.ly} 두 해 모두 판매율이 높았던 라벨값에 해당하는 {_SN.base} 모델도, 두 해 모두 낮았던 조합에만 해당하는 {_SN.base} 모델도 없기 때문에, MLB는 {_SN.base_ord} 모델을 {_SN.plan}에 유지하고 물량도 {_SN.base_ord}와 같게 둡니다.")
        html = html.replace("유지하는 모델 중 늘릴 후보 모델은 0개입니다.", "두 해 판매 근거가 없어 늘릴 후보 모델은 없습니다.")
    assert html.count("</head>") >= 1
    html = html.replace("</head>", gate + "</head>", 1)
    # 12/21 문장 기준: '조합을 키우고' → 물량을 늘리고(clarity_check 금지 표현)
    for _o, _n in (("높은 조합을 키우고 시장 빈칸을 채우기", "높은 조합의 물량을 늘리고 시장 빈칸을 채우기"),
                   ("높았던 라벨 조합을 키우고 시장에 많은데 MLB에 없던 구성을 채우기", "높았던 라벨 조합의 물량을 늘리고 시장에 많은데 MLB에 없던 구성을 채우기")):
        html = html.replace(_o, _n)
    if _SN.fw:   # 12/21 FW: 27F 모델은 RAW(선발주는 일부 모델만) — "27F 선발주 모델 81개" 같은 글자를 "27F RAW 모델"로
        html = html.replace(f"{_SN.base_ord} 모델 ", f"{_SN.base} RAW 모델 ")
        # 시험 물량은 선발주에 더하지 않은 상한 · 화면 시즌 표기 27F → 27FW(내장 팩 meta.seasons.plan 은 화면 글자에만 쓰임)
        html = html.replace("그중 시장 추가 시험 물량은", "이와 별도로 시장 추가 시험 물량 상한은").replace("시험 물량은 한국", "시험 물량 상한은 한국")
        html = html.replace(f'"plan": "{_SN.base}", "plan_has_raw"', f'"plan": "{_SN.plan}", "plan_has_raw"')
        # 선발주만 있고 옮길 물량이 없으면 "물량을 늘린다"가 아니라 본발주 우선 후보
        html = html.replace(f"{_SN.base} 제안", f"{_SN.plan} 제안")
    if _SN.fw and stem == _SN.stem:   # 12/22 FW 공통: 품목 목록 대신 FW 전체(DJ 포함 — fw_fix·MLB는 정리가 DJ 화면에도 닿게). 선발주 0 문장 규칙(_R)은 아래 total27 조건으로만 ·   # 12/21 WS·DR·TR FW도 같음 · 12/21 HD·MT·SWT·TS·JP도 같음 · 12/21 PT·WP·SK·DP FW: 27F 선발주가 한 모델도 없으면 선발주 기준 물량·모델 문장(0개·0.0%·'선발주와 같습니다')을 RAW·본발주 문장으로(28S·다른 품목 그대로)
        _mv = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))["plan"]["moves"]
        _IKO = {"DJ": "다운 점퍼", "PT": "트레이닝 팬츠", "WP": "우븐 팬츠", "SK": "스커트", "DP": "데님 팬츠", "HD": "후드티", "MT": "맨투맨", "SWT": "스웨터", "TS": "티셔츠", "JP": "점퍼", "WJ": "바람막이", "DK": "데님 재킷", "DV": "다운 베스트", "PD": "패딩 점퍼", "FD": "플리스 점퍼", "WS": "우븐 셔츠", "DR": "데님 셔츠", "TR": "트레이닝 집업", "UBC": "언스트럭처 볼캡", "SOX": "양말", "ETC": "기타 ACC"}.get(stem, getattr(_SN, "acc_ko", None) or stem)
        _B, _P, _BO, _CK = _SN.base, _SN.plan, _SN.base_ord, _SN.chk1
        # 12/22 FW 공통: 화면 경로 표시(breadcrumb)의 품목 코드를 품목 이름으로(APPAREL / BOTTOM / WP → APPAREL / BOTTOM / 우븐 팬츠)
        html = re.sub(fr'(<div class="?bc"?>(?:APPAREL|ACC) / [^/<]+ / ){stem}(?= ·)', lambda m_: m_.group(1) + _IKO, html)
        _R = [[f"(한국|중국) 판매율 (1위|꼴찌) (.+?) 모델 수는 {_B}와 {_P} 모두 \\d+개이고, \\1 물량에서 차지하는 비중은 {_BO} 0\\.0%에서 {_P} 0\\.0%로 같습니다\\.", f"$1 판매율 $2 값은 $3입니다. {_BO}가 없어 물량 비중은 본발주 때 비교합니다."],
              [f"이 컬럼의 1위·꼴찌 값은 {_P} 물량 비중이 {_BO}와 거의 같습니다\\(변화 0\\.5%p 미만\\)\\.", f"{_BO}가 없어 이 컬럼의 {_P} 물량 비중은 본발주 때 비교합니다."],
              [f"{_P} 비중 변화가 0\\.5%p 미만인 값 (\\d+)개", "1위·꼴찌 값 $1개"],
              [f"{_P} 모델 \\d+개 \\({_BO} (\\d+)개\\)", f"{_B} RAW 모델 $1개"],
              [f"물량 비중 {_B} 0\\.0% → {_P} 0\\.0%", f"{_BO}가 없어 물량은 본발주 때 정합니다"],
              [f"{_P} 숫자는 그 조합의 {_BO} 모델 가운데 {_P}에 남는 모델 기준입니다\\.", f"모델 수는 그 조합에 해당하는 {_B} RAW 모델 수입니다."],
              [f"{_P}는 {_B} 라벨 기준 기본 구성 \\d+개로 셉니다\\.", f"{_BO}가 없어 {_P} 물량 비중은 본발주 때 비교합니다."],
              [f"모델 수를 {_BO} (\\d+)개에서", f"모델 수를 {_B} RAW $1개에서"],
              [f"물량 {_BO} 0 → {_P} 제안 0pcs", f"물량 {_BO} 없음 · 본발주 때 결정"],
              ["^(한국|중국) 0pcs$", "$1 본발주 때 결정"], ["^(한국|중국) 0 → 0$", f"$1 {_BO} 없음"], ["^0 → 0$", f"{_BO} 없음"],
              [f"Lifestyle 합계는 한국·중국 0pcs입니다\\. 동남아 등 0pcs를 더하면 전체 0pcs입니다\\.", f"{_BO}가 없어 Lifestyle 물량 합계는 아직 없고, 물량은 {_CK} 판매율을 보고 본발주 때 정합니다."],
              [f"제외 모델이 없어 옮겨 올 물량이 없으므로 {_P} 물량은 {_BO}와 같습니다\\.", f"{_BO}가 아직 없어 {_P} 물량은 {_CK} 판매율을 보고 본발주 때 정합니다."],
              [f"옮겨 올 물량이 없어 {_P} 물량은 {_BO}와 같습니다", f"{_BO}가 없어 물량은 본발주 때 정합니다"],
              [f"{_P} 한국 물량은 {_B} 한국 선발주 0pcs에서 0pcs로, 중국 물량은 {_B} 중국 선발주 0pcs에서 0pcs로 정합니다\\.", f"{_BO}가 없어 {_P} 한국·중국 물량은 {_CK} 판매율을 보고 본발주 때 정합니다."],
              ["유지하는 모델 중 늘릴 후보 모델은", "유지하는 모델 중 본발주 우선 후보 모델은"],
              [f"{_P} (.+?) 물량은 {_BO} 0pcs에서 0pcs로 0% 줄어듭니다\\. 한국 물량은 0% 줄고, 중국 물량은 0% 줄어듭니다\\.", f"{_BO}가 없어 {_P} $1 물량은 {_CK} 판매율을 보고 본발주 때 정합니다."],
              [f"라이프스타일별 모델 수는 {_BO} 대비", f"라이프스타일별 모델 수는 {_B} RAW 대비"],
              ["^(\\S+) 한국 0pcs·중국 0pcs$", "$1 물량은 본발주 때 결정"],
              ["개로 구성합니다\\. 물량은 0pcs입니다\\.", f"개로 구성합니다. 물량은 {_CK} 판매율을 보고 본발주 때 정합니다."],
              ["모델 (\\d+)개\\(한국 0 · 중국 0\\) · 물량 0pcs\\(한국 0 · 중국 0\\)", "모델 $1개 · 물량은 본발주 때 결정"],
              ["^0pcs$", "본발주 때 결정"], ["^한국 0 · 중국 0$", f"{_BO} 없음"],
              [f"물량은 {_BO} 대비 변화입니다", f"물량은 {_BO}가 없어 본발주 때 정합니다"],
              ["이번 권고안에서 운영하지 않음", f"{_BO} 없음"],
              ["판매율이 높은 지역으로 물량을 옮기는 모델 (\\d+)개", "판매율이 높은 지역에 본발주를 더 배정할 후보 모델 $1개"],
              ["중국에서 한국으로 (\\d+)개 모델, 합계 0pcs를 옮기고, 한국에서 중국으로 0개 모델, 합계 0pcs를 옮깁니다\\. 모델 수는 그대로이고 지역 물량만 바뀝니다\\.",
               f"{_BO}가 없어 지금 옮길 물량은 없습니다. 한국 판매율만 높은 $1개 모델은 본발주 때 한국 비중을 높이는 후보로 봅니다."],
              ["중국에서 한국으로 0개 모델, 합계 0pcs를 옮기고, 한국에서 중국으로 (\\d+)개 모델, 합계 0pcs를 옮깁니다\\. 모델 수는 그대로이고 지역 물량만 바뀝니다\\.",
               f"{_BO}가 없어 지금 옮길 물량은 없습니다. 중국 판매율만 높은 $1개 모델은 본발주 때 중국 비중을 높이는 후보로 봅니다."],
              ["중국에서 한국으로 (\\d+)개 모델, 합계 0pcs를 옮기고, 한국에서 중국으로 (\\d+)개 모델, 합계 0pcs를 옮깁니다\\. 모델 수는 그대로이고 지역 물량만 바뀝니다\\.",
               f"{_BO}가 없어 지금 옮길 물량은 없습니다. 한국 판매율이 높은 $1개 모델은 본발주 때 한국 비중을, 중국 판매율이 높은 $2개 모델은 중국 비중을 높이는 후보로 봅니다."],
              ["이라 (한국|중국) 물량 0pcs를 (한국|중국)으로 옮깁니다\\.", "이라 본발주 때 $2 비중을 높이는 후보로 봅니다."],
              [f"(^|[^A-Za-z_0-9]){stem}(?= 평균| 전체|는 |의 | 모델| 한눈에| 랭킹| 라벨| 생산| 입고| 카테고리| 자체| 단독)", f"$1{_IKO}"]] if not (_mv["KOR"]["total27"] or _mv["CHN"]["total27"]) else []
        # 12/22 FW 공통: 선발주가 있는 품목(DJ)도 라이프스타일·지역 칸 하나가 선발주 0이면 같은 틀 문장이 생긴다 → 칸 단위 0 문장 규칙은 FW 전체에
        _R += [[f"물량 {_BO} 0 → {_P} 제안 0pcs", f"물량 {_BO} 없음 · 본발주 때 결정"],
               ["^(한국|중국) 0pcs$", "$1 본발주 때 결정"], ["^(한국|중국) 0 → 0$", f"$1 {_BO} 없음"], ["^0 → 0$", f"{_BO} 없음"], ["^0pcs$", "본발주 때 결정"], [f"^{_B} RAW 모델 0개$", f"{_B} RAW 모델 없음"],
               [f"(^|[^A-Za-z_0-9]){stem}(?= 평균| 전체|는 |의 | 모델| 한눈에| 랭킹| 라벨| 생산| 입고| 카테고리| 자체| 단독)", f"$1{_IKO}"],   # 12/22 품목 코드 → 이름(선발주 있는 DJ에도)
               [f"모델 수를 {_BO} (\\d+)개에서", f"모델 수를 {_B} RAW $1개에서"], [f"모델 수를 {_BO} (\\d+)개 그대로", f"모델 수를 {_B} RAW $1개 그대로"],
               ["Lifestyle 합계는 한국·중국 ([\\d,]+pcs)입니다\\. 동남아 등 0pcs를 더하면 전체 [\\d,]+pcs입니다\\.", "Lifestyle 합계는 한국·중국 $1이고, 동남아 등 다른 지역 물량은 없습니다."],
               ["\\(0\\.0%·한국 0\\.0%·중국 0\\.0%\\)", f"({_BO} 없음)"], ["\\(0\\.0% · 한국 0\\.0% · 중국 0\\.0%\\)", f"({_BO} 없음)"],
               ["(^|[^\\d,])0개에서 0개로", "$1모델 없이"], ["(^|[^\\d,])(\\d+)개에서 \\2개로 유지합니다", "$1$2개 그대로 유지합니다"], ["(^|[^\\d,])(\\d+)개에서 \\2개(로)?", "$1$2개 그대로"],
               # 12/22 표 머리·판정 기준 '1.10배 이상 / 0.90배 이하' → 평균보다 10% 이상 높음·낮음
               ["초록 = 그 지역 평균의 1\\.10배 이상, 빨강 = 0\\.90배 이하", "초록 = 그 지역 평균보다 10% 이상 높음, 빨강 = 그 지역 평균보다 10% 이상 낮음"],
               ["초록 = 평균의 1\\.10배 이상, 빨강 = 평균의 0\\.90배 이하", "초록 = 평균보다 10% 이상 높음, 빨강 = 평균보다 10% 이상 낮음"],
               ["입고 비중 ÷ 모델 수 비중 = ([\\d.]+)배\\(1\\.10배 이상\\)", "입고 비중이 모델 수 비중보다 10% 이상 큼(입고 비중 ÷ 모델 수 비중 $1)"],
               ["입고 비중 ÷ 모델 수 비중 = ([\\d.]+)배\\(0\\.90배 이하\\)", "입고 비중이 모델 수 비중보다 10% 이상 작음(입고 비중 ÷ 모델 수 비중 $1)"],
               ["평균(\\([^)]{0,30}\\))? 대비 1\\.10배 이상인", "평균$1보다 10% 이상 높은"], ["평균(\\([^)]{0,30}\\))? 대비 1\\.10배 이상'", "평균$1보다 10% 이상 높음'"],
               ["평균 대비 1\\.10배 이상이었", "평균보다 10% 이상 높았"], ["평균의 1\\.10배 이상인", "평균보다 10% 이상 높은"],
               ["판매율이 지역 평균의 1\\.10배 이상", "판매율이 지역 평균보다 10% 이상 높음"], ["판매율이 지역 평균의 0\\.90배 이하", "판매율이 지역 평균보다 10% 이상 낮음"],
               ["평균의 1\\.10배 이상", "평균보다 10% 이상 높음"], ["평균의 0\\.90배 이하", "평균보다 10% 이상 낮음"]]
        # 12/22 FW 공통: 기장 표기를 발표본과 같게 '기본 기장(엉덩이)', 시장 라벨 소문자 → Title Case. 화면 글자 노드에서만 바꾼다(끝의 (?=)는 정적 HTML·자료 키를 건드리지 않게 하는 표시)
        import ne_season as _nsn
        _R += [["기본 기장인 숏\\(엉덩이\\)(?=)", "기본 기장(엉덩이)"], ["숏\\(엉덩이\\)(?=)", "기본 기장(엉덩이)"]]
        _R += [["(^|[^A-Za-z-])" + re.escape(o_) + "(?=$|[^A-Za-z-])", "$1" + n_] for o_, n_ in _nsn.market_titles(stem).items()]
        _R += [["MLB는 (\\d+)묶음\\(", "시장 추가 모델은 $1묶음("], ["\\), 모두 (\\d+)개를 더합니다\\.", ") 모두 $1개입니다."],
               ["MLB는 이 (\\d+)개의 사양 변경을", "이 $1개의 사양 변경은"], ["MLB는 무신사가 입점 채널이 아니라", "무신사는 MLB 입점 채널이 아니어서"],
               [", MLB는 ", ", "], ["(^|\\. )MLB는 ", "$1"], ["(Pants|Skirt|Jeans|Trousers) " + _IKO, "$1"],
               [f"{_B} RAW 모델 (\\d+)개 중 \\1개를 유지하고 \\1개로 구성합니다", f"{_B} RAW 모델 $1개를 모두 유지합니다"],
               [f"{_B} RAW 모델 (\\d+)개 중 \\1개를 유지하고,", f"{_B} RAW 모델 $1개를 모두 유지하고,"],
               [f"{_B} RAW 모델 (\\d+)개 중 (\\d+)개를 유지하고 (\\d+)개를 빼며", f"{_B} RAW 모델 $1개에서 $3개를 빼고 $2개를 유지하며"],
               [f"{_B} RAW 모델 (\\d+)개 중 \\1개를 {_SN.plan}에 유지", f"{_B} RAW 모델 $1개를 모두 {_SN.plan}에 유지"],
               [f"{_B} RAW 모델 (\\d+)개 중 (?!\\1개)(\\d+)개를 {_SN.plan}에 유지", f"{_B} RAW 모델 $1개에서 제외 후보를 빼고 $2개를 {_SN.plan}에 유지"],
               ["A Line Tailored Cloth · Sheath Skirt( 스커트)?", "Tailored Cloth 조직 Sheath Skirt"],
               ["(^|[^A-Za-z_])lifestyle (?=[A-Z])", "$1라이프스타일 "], ["FIT_INFO1 (?=[A-Z0-9])", "핏 "], ["SLOT1_NM (?=[A-Z0-9])", "시즌감 "], ["SLOT2_NM (?=[A-Z0-9])", "소재 "],
               ["WEAVE (?=[A-Z0-9])", "조직 "], ["DENIER_YARN (?=[A-Z0-9])", "원사 굵기 "], ["GRAPHIC (?=[A-Z0-9])", "그래픽 "], ["LENGTH_NM (?=[A-Z0-9])", "기장 "], ["FUNCTION (?=[A-Z0-9])", "기능 "],
               ["× A Line 스커트", "× A Line Skirt"], ["\\(A Line 스커트 (\\d+)개\\)", "(A Line Skirt $1개)"]]
        if _R:   # 12/22 FW 공통(옛 HD·MT·SWT·TS만) ·   # 12/21 HD·MT·SWT·TS: JS가 그리는 글자(물량 문장·라벨 기준 표 등)에도 원고 fw_fix 표를 적용(다른 품목 그대로)
            _nf2 = ROOT / "analysis/new" / f"{stem}.json"
            _R += [[re.escape(o_), n_] for o_, n_ in ((json.loads(_nf2.read_text(encoding="utf-8")).get("fw_fix") or []) if _nf2.exists() else [])]
        for _o, _n in _R:   # 정적 글자는 바로 바꾸고(JS가 만드는 글자는 아래 스크립트가 바꿈)
            if not _o.startswith("^") and "(?=" not in _o:
                html = re.sub(_o, _n.replace("$1", r"\1").replace("$2", r"\2").replace("$3", r"\3"), html)
        if _R:
            js = ("<script>(function(){var R=" + json.dumps(_R, ensure_ascii=False) + ".map(function(r){return [new RegExp(r[0],'g'),r[1]];});"
                  "function f(){var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),n; while((n=w.nextNode())){var t=n.nodeValue,u=t; R.forEach(function(r){u=u.replace(r[0],r[1]);}); if(u!==t) n.nodeValue=u;}"
                  f"document.querySelectorAll('span.kv').forEach(function(e){{if(/^물량 {_BO} 0 → {_P} 제안 (0pcs|본발주 때 결정)/.test(e.textContent.trim())) e.textContent='물량 {_BO} 없음 · 본발주 때 결정';}});"
                  f"var rq=/물량 {_BO} 0pcs → .*?\\(0\\.0% · 한국 0\\.0% · 중국 0\\.0%\\)/; document.querySelectorAll('summary,p,div,span').forEach(function(e){{if(rq.test(e.textContent)&&![].some.call(e.children,function(c){{return rq.test(c.textContent);}})) e.textContent=e.textContent.replace(rq,'물량은 {_BO}가 없어 본발주 때 결정');}});document.querySelectorAll('div,p,span,li').forEach(function(e){{var m=e.textContent.trim().match(/^(한국|중국) 0 → 0$/); if(m) e.textContent=m[1]+' {_BO} 없음';}});}}"
                  "[0,400,1200,2500,5000,8000].forEach(function(t){setTimeout(f,t);}); document.addEventListener('DOMContentLoaded',f); document.addEventListener('toggle',function(){setTimeout(f,50);},true);})();</script>") + js
        _nf = ROOT / "analysis/new" / f"{_SN.stem}.json"   # 원고 fw_fix 표(옛 FW 문장의 명확성 금지 표현 교정)를 화면 단계 글에도 적용
        for _o, _n in (json.loads(_nf.read_text(encoding="utf-8")).get("fw_fix") or []) if _nf.exists() else []:
            html = html.replace(_o, _n)   # build_site 옛 FW 표기 "27F 제안" → "27FW 제안"
        _ca = json.loads((ROOT / "new/r79/override/analysis" / f"{_SN.stem}.json").read_text(encoding="utf-8"))["plan_top"]["category"]
        for o_, n_ in () if abs(_ca.get("volume_pct") or 0) >= 0.05 else (("물량을 늘리는 모델 중", "본발주 우선 후보 모델 중"), ("판매가 좋아 물량을 늘리지만", "판매가 좋아 본발주 우선 후보로 두지만"),
                       ("판매율이 두 해 모두 높은 조합의 물량을 늘리고", "판매율이 두 해 모두 높은 조합을 본발주 우선 후보로 두고")):
            html = html.replace(o_, n_)
    if _SN.fw:   # 12/22 FW 공통: 부록 '기사로 본 시장' 표의 '반영된 결정' 열이 모두 비었으면 열을 숨긴다(옛 원고 결정 id라 새 판 결정과 이어지지 않음)
        js += ("<script>(function(){function g(){var t=document.querySelector('#news table.nwx'); if(!t||t.dataset.nd) return; var rows=[].slice.call(t.querySelectorAll('tr')); if(rows.length<2) return;"
               "var h=rows[0].children, ix=-1; for(var i=0;i<h.length;i++){if(h[i].textContent.trim()==='반영된 결정') ix=i;} if(ix<0) return;"
               "var empty=rows.slice(1).every(function(r){var c=r.children[ix]; return !c||!c.textContent.trim();}); if(!empty) return; t.dataset.nd='1';"
               "rows.forEach(function(r){var c=r.children[ix]; if(c) c.remove();}); var cg=t.querySelectorAll('colgroup col'); if(cg[ix]) cg[ix].remove();}"
               "[0,500,1500,3000,6000,9000].forEach(function(s){setTimeout(g,s);}); document.addEventListener('toggle',function(){setTimeout(g,60);},true);})();</script>")
    if _SN.fw:   # 12/22 FW 공통(옛 DV·PD·FD·JP·WJ·DK만) — 화면 자료(D84·window.__D)에도 fw_fix ·   # 12/21 FW DV·PD·FD·JP: 화면 자료(D84 등 js)에 든 옛 문장에도 원고 fw_fix 표를 적용
        _nf = ROOT / "analysis/new" / f"{_SN.stem}.json"
        for _o, _n in (json.loads(_nf.read_text(encoding="utf-8")).get("fw_fix") or []) if _nf.exists() else []:
            js, html = js.replace(_o, _n), html.replace(_o, _n)
        if _SN.nopre:   # 12/22 FW 공통(옛 DV·PD·FD만) · 위 '^0pcs$' 규칙이 kv 칸의 <b>0pcs</b>를 먼저 바꿔 kv 문장 교정이 빠지므로, 바뀐 뒤의 글자로 한 번 더 교정
            js += ("<script>(function(){function g(){document.querySelectorAll('span.kv').forEach(function(e){"
                   f"if(/^물량 {_SN.base_ord} 0 → {_SN.plan} 제안 (0pcs|본발주 때 결정)/.test(e.textContent.trim())) e.textContent='물량 {_SN.base_ord} 없음 · 본발주 때 결정';}});}}"
                   "[0,450,1300,2600,5100,8100].forEach(function(t){setTimeout(g,t);});document.addEventListener('toggle',function(){setTimeout(g,80);},true);})();</script>")
    if _SN.acc:   # 12/22 용품(ACC) 시범: 의류 공통 틀 문장(시장 추가 0묶음·DNA 0개·물량 = 발주와 같음·리드타임 확인 필요·이니셜 오더 → 제안)을 용품 기준으로 — scripts/ne_acc_r84.py(의류 그대로)
        import ne_acc_r84
        html, js = ne_acc_r84.fix(html, js, stem)
    of.write_text(html.replace("</body>", js + "</body>"), encoding="utf-8")
    print("ok", of, "조합", len(top), "재배정", len(shift), "티몰 문장", bool(tm_line))


JS = fr"""
<script>var D84=__D__;</script>
<style>
.r84cb{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:10px 0}}
.r84c{{border:1px solid #e5e7eb;border-top:3px solid #15803d;border-radius:10px;background:#fff;padding:8px;font-size:12.5px;line-height:1.55;min-width:0}}
.r84c button{{width:100%;display:block}}.r84c img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#f3f4f6}}
.r84c b{{display:block;font-size:13px;margin:4px 0;overflow-wrap:anywhere}}.r84c .k{{color:#6b7280}}
.r84sh{{margin:12px 0;font-size:14px;line-height:1.7}}.r84sh li{{margin:2px 0}}
.r84tm{{margin:10px 0 0;padding:10px 12px;background:#f8fafc;border-left:3px solid #2563eb;font-size:13.5px;line-height:1.65}}
#neMkt details.gx table td:not(:first-child),#neMkt details.gx table th:not(:first-child){{text-align:right}}
#neMkt details.gx table td:last-child,#neMkt details.gx table th:last-child{{text-align:left;padding-left:16px}}
@media(max-width:900px){{.r84cb{{grid-template-columns:repeat(2,minmax(0,1fr))}}table.nt,table.nwx{{display:block;overflow-x:auto;max-width:100%}}#neAdd .ac{{grid-template-columns:minmax(0,1fr)}}#neAdd .ac>*{{min-width:0}}.ngrid{{grid-template-columns:minmax(0,1fr)!important}}.ngrid>*{{min-width:0}}}}
</style>
<script>
(function(){{
  function q(s,r){{return Array.prototype.slice.call((r||document).querySelectorAll(s));}}
  function esc(s){{return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');}}
  function f1(x){{return Number(x).toFixed(1);}}
  function n0(x){{return Number(x).toLocaleString('en-US');}}
  function run(){{
    // 1) 조합 근거
    var c2r=document.getElementById('c2r');
    if(c2r&&D84.combos.length){{
      var sec=document.createElement('div'); sec.className='sec'; sec.id='c2k';
      var a=D84.avg||{{}}; var allAvg=(a.ALL!=null?a.ALL:(a.all||''));
      var h='<h3 class="sec-h"><span class="sk">⑥</span>두 해 모두 판매율이 높았던 조합 — {_SN.plan} 매트릭스 \'늘림\'의 근거</h3>';
      h+='<p class="sec-d">컬럼 2·3개를 함께 본 조합 가운데 {_SN.sales}와 {_SN.ly} 마감에서 모두 '+D84.item+' 평균보다 판매율이 높았던 조합을 판매율 순으로 '+D84.combos.length+'개 골랐습니다(조건에 맞는 조합 전부). 두 해 모두 모델이 3개 이상인 조합만 넣었습니다. 사진은 {_SN.sales} 판매가 가장 많은 모델이고, 누르면 그 모델의 판매·발주 실적이 열립니다. {_SN.plan} 숫자는 그 조합의 {_SN.base_ord} 모델 가운데 {_SN.plan}에 남는 모델 기준입니다.</p><div class="r84cb">';
      D84.combos.forEach(function(c){{
        var im=q('img').filter(function(i){{return (i.getAttribute('src')||'').indexOf('M{_SN.sales}'+c.top)>=0;}})[0];
        var src=im?im.getAttribute('src'):(c.img||c.img27);
        h+='<div class="r84c"><button type="button" class="pc r82pc" data-pc="'+esc(c.top)+'"><img loading="lazy" referrerpolicy="no-referrer" src="'+esc(src)+'" alt=""></button>'+
          '<b>'+esc(c.name)+'</b>'+
          '<div>{_SN.sales} 판매율 '+f1(c.st)+'% (모델 '+c.n+'개)</div><div>{_SN.ly} 판매율 '+f1(c.ly_st)+'% (모델 '+c.ly_n+'개)</div>'+
          ({'true' if (_SN.fw and _SN.nopre) else 'false'}?'<div class="k">{_SN.base} RAW 모델 '+(c.n27>0?c.n27+'개':'없음')+'</div><div class="k">{_SN.base_ord}가 없어 물량은 본발주 때 정합니다</div>':   // 12/22 FW 공통: 선발주 0 품목은 처음부터 RAW 기준 글자로(글자 바꾸기 시점에 기대지 않게)
          '<div class="k">{_SN.plan} 모델 '+c.n28+'개 ({_SN.base_ord} '+c.n27+'개)</div><div class="k">물량 비중 {_SN.base} '+f1(c.s27)+'% → {_SN.plan} '+f1(c.s28)+'%</div>')+
          (c.top_pct>=40&&c.ex!=null?'<div class="k">사진 모델이 입고의 '+f1(c.top_pct)+'%이고, 빼면 {_SN.sales} 판매율 '+f1(c.ex)+'%</div>':'')+'</div>';
      }});
      h+='</div>'; sec.innerHTML=h; c2r.after(sec);
      q('#c2c .sk').forEach(function(sk){{ sk.textContent='⑦'; }});
    }}
    // 2) ▲▼ 작은 변화 접기
    q('#c2r .ncard.crc').forEach(function(cd){{
      var small=[]; q('p.r83p',cd).forEach(function(p){{ var m=p.textContent.match(/{_SN.base_ord} ([\d.]+)%에서 {_SN.plan} ([\d.]+)%/); if(m&&Math.abs(parseFloat(m[2])-parseFloat(m[1]))<0.5) small.push(p); }});
      if(!small.length) return;
      var det=document.createElement('details'); det.className='r83more'; det.innerHTML='<summary>{_SN.plan} 비중 변화가 0.5%p 미만인 값 '+small.length+'개</summary>';
      var last=q('p.r83p',cd).pop(); last.after(det); small.forEach(function(p){{ det.appendChild(p); }});
      if(!q('p.r83p',cd).filter(function(p){{return !p.closest('details');}}).length){{ var e=document.createElement('p'); e.className='r83p'; e.textContent='이 컬럼의 1위·꼴찌 값은 {_SN.plan} 물량 비중이 {_SN.base_ord}와 거의 같습니다(변화 0.5%p 미만).'; det.before(e); }}
    }});
    var dd=document.querySelector('#c2r>.sec-d'); if(dd) dd.textContent=dd.textContent.replace('늘었는지 줄었는지 적었습니다.','늘었는지 줄었는지 적었습니다. 비중 변화가 0.5%p 미만인 값은 접어 두었습니다.');
    // 3) 지역 재배정
    var ls=q('#c5 .sec').filter(function(s){{ return /^①라이프스타일별 구성/.test((s.querySelector('.sec-h')||{{textContent:''}}).textContent.trim()); }})[0];
    if(ls&&D84.shift.length){{
      var tk=D84.shift.filter(function(s){{return s.to==='한국';}}), tc=D84.shift.filter(function(s){{return s.to==='중국';}});
      var sum=function(a){{return a.reduce(function(x,s){{return x+s.qty;}},0);}};
      var bx=document.createElement('div'); bx.className='r84sh';
      var li=function(s){{ return '<li>'+esc(s.name)+'('+esc(s.code)+', '+esc(s.ls)+' × '+esc(s.fit)+') — '+s.frm+' 판매율 판정 '+esc(s.frm==='한국'?s.vk:s.vc)+', '+s.to+' 판매율 판정 '+esc(s.to==='한국'?s.vk:s.vc)+'이라 '+s.frm+' 물량 '+n0(s.qty)+'pcs를 '+s.to+'으로 옮깁니다.</li>'; }};
      bx.innerHTML='<b>판매율이 높은 지역으로 물량을 옮기는 모델 '+D84.shift.length+'개</b><p>중국에서 한국으로 '+tk.length+'개 모델, 합계 '+n0(sum(tk))+'pcs를 옮기고, 한국에서 중국으로 '+tc.length+'개 모델, 합계 '+n0(sum(tc))+'pcs를 옮깁니다. 모델 수는 그대로이고 지역 물량만 바뀝니다.</p><ul>'+D84.shift.map(li).join('')+'</ul>';
      ls.appendChild(bx);
    }}
    // 4) 티몰 재검토 조건 문장
    if(D84.item!=='TS'||D84.fw){{ var tw2=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n2; while((n2=tw2.nextNode())){{ if(n2.nodeValue.indexOf('와 같게안')>=0) n2.nodeValue=n2.nodeValue.split('와 같게안').join('와 같은 물량으로 두는 안'); }} }}
    var dk=document.getElementById('deckEntry'); if(dk&&(D84.item!=='TS'||D84.fw)) dk.remove();   // 옛 발표본 진입 카드(새 판과 숫자가 다름)
    var s2=document.getElementById('sit-2');
    if(s2&&D84.tm&&s2.textContent.indexOf('COMFORTABLE 핏 비중이 36.7%')<0){{ var p=document.createElement('p'); p.className='r84tm'; p.textContent=D84.tm; var cols=s2.querySelector('.cols'); (cols||s2.firstChild).after(p); }}
    // 5) RED 카드 기준 이름
    var s7=document.getElementById('sit-7');
    if(s7){{ q('.cols *',s7).forEach(function(e){{ if(e.children.length===0&&/\(RED 시즌 창( 8\/3~8\/31)?\)$/.test(e.textContent.trim())) e.textContent=e.textContent.trim().replace(/\)$/,', 게시물 기준)'); }});
      q('*',s7).forEach(function(e){{ if(e.children.length===0&&/^(핏|기장) — 착장 아이템 \d+개 기준$/.test(e.textContent.trim())) e.textContent=e.textContent.trim().replace('착장 아이템','착장 아이템(게시물 한 장에 여러 개) '); }}); }}
    // 6) 12/21 시장 라벨(경쟁사·인스타·RED 온톨로지)의 밑줄 이름(graphic_print·crew_neck)을 화면 표기(Graphic Print·Crew Neck)로 — 글자 노드만 바꾸고 스크립트·스타일은 건드리지 않는다
    var tw6=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n6, SK6=/\b[a-z]+(?:_[a-z0-9]+)+\b/g;
    while((n6=tw6.nextNode())){{ var pe=n6.parentNode&&n6.parentNode.nodeName; if(pe==='SCRIPT'||pe==='STYLE'||pe==='TEXTAREA') continue; if(SK6.test(n6.nodeValue)){{ SK6.lastIndex=0; n6.nodeValue=n6.nodeValue.replace(SK6,function(w){{ return w.split('_').map(function(x){{ return x.charAt(0).toUpperCase()+x.slice(1); }}).join(' '); }}); }} SK6.lastIndex=0; }}
    // 7) 12/21 'N개에서 N개로 유지합니다'(같은 수) → 'N개 그대로 유지합니다', 0개는 '두지 않습니다' — 조립 문구라 글자 노드에서 고친다
    var tw7=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n7;
    while((n7=tw7.nextNode())){{ var p7=n7.parentNode&&n7.parentNode.nodeName; if(p7==='SCRIPT'||p7==='STYLE'||p7==='TEXTAREA') continue; var v7=n7.nodeValue; if(v7.indexOf('개로 유지')<0&&!/ · [A-Z][A-Z0-9]*_/.test(v7)&&v7.indexOf(' 전체 ')<0&&v7.indexOf('개 중 ')<0) continue;
      v7=v7.replace(/발주 모델 (\d+)개 중 \1개를/g,'발주 모델 $1개를 모두').replace(/^MLB는 (27F RAW 모델 )(\d+)개 중 \2개를/,'$1$2개를 모두').replace(/(모델 )(\d+)개 중 \2개를/g,'$1$2개를 모두').replace(/\({_SN.sales} ([A-Za-z()' ]+?) 판매율 ([\d.]+)%, [A-Z]+ 전체 \2%\)/g,'({_SN.sales} $1 판매율 $2%, 모델 전체가 $1)').replace(/^(무게) · PRDT_WEIGHT\(무게 묶음\)$/,'무게 묶음').replace(/ · [A-Z][A-Z0-9]*_[A-Z0-9_]+(?![a-z])/g,'').replace(/모델 수를 {_SN.base_ord} 0개에서 0개로 유지합니다/g,'모델은 {_SN.base_ord}에 없어 {_SN.plan}에도 두지 않습니다').replace(/(\d+)개에서 \1개로 유지합니다/g,'$1개 그대로 유지합니다'); if(v7!==n7.nodeValue) n7.nodeValue=v7; }}
    q('details').forEach(function(x){{ x.open=false; }});
    document.body.setAttribute('data-r84','1');
  }}
  var t=setInterval(function(){{ if(document.body.getAttribute('data-r83')==='1'){{ clearInterval(t); setTimeout(function(){{ try{{ run(); }}catch(e){{ console.error(e); }} document.body.setAttribute('data-r84','1'); }},30); }} }},30);
}})();
</script>
"""

if __name__ == "__main__":
    main()
