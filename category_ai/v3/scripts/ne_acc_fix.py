"""12/22 용품(ACC) 새 판 — ne_r79_override.py 가 만든 화면용 분석 사본(new/r79/override/analysis/<STEM>.json)을 용품 기준으로 고친다.
의류 사본 규칙은 '{기준 구성} 발주 → {다음 시즌} 물량' 비교인데, 용품 물량은 이니셜+리오더를 합한 시즌 전체 칸 계산식이라
비교 기준을 판매 시즌 실제 입고(시즌 전체)로 바꾸고, 옛 이니셜 구성안 문장(가격대 제외·이니셜 권고)을 새 판 문장으로 바꾼다.
숫자는 review/new/<STEM>_calc.json plan.acc 값만 쓴다. ne_r79_override.py 가 _SN.acc 일 때만 부른다(의류는 이 파일을 부르지 않음).
"""
import json
import re

from ne_season import SN as _SN

RN = {"KOR": "한국", "CHN": "중국"}
n0 = lambda v: f"{int(round(v or 0)):,}"


def _pct(a, b):
    return round((a - b) * 100 / b, 1) if b else None


def patch_pack(C, stem):
    """화면 비교 기준(scale.compare·vol_base)을 판매 시즌 실제 입고(시즌 전체)로 바꾼다 — 용품 시범 팩 사본(new/r79/override/packs)만."""
    import json, os
    from pathlib import Path
    d = os.environ.get("NE_PACKS")
    if not d:
        return
    f = Path(d) / f"{stem}.json"
    pk = json.loads(f.read_text(encoding="utf-8"))
    AL = C["plan"]["acc"]["alloc"]
    sc = (pk.setdefault("internal", {})).setdefault("scale", {})
    cat = sc.setdefault("category", {})
    S = _SN.sales
    cp = dict(cat.get("compare") or {})
    cp.setdefault("volume_old", cp.get("volume"))
    cp["volume"] = f"{S} 시즌 입고"
    cp["note"] = f"비교 기준 = {S} 판매 시즌 실제 입고(시즌 전체 = 이니셜 + 리오더)" + ("" if not _SN.nopre else f", {S}는 {_SN.sales_week}까지 들어온 입고") + "."
    cat["compare"] = cp
    cat["vol_base"] = AL["stor_cy"]["total"]
    for r in ("KOR", "CHN"):
        cat.setdefault("regions", {}).setdefault(r, {})["vol_base"] = AL["stor_cy"][r]
    cat.setdefault("etc", {})["vol_base"] = AL["stor_cy"]["SEA"]
    sto = {}
    for x in AL["rows"]:
        if x["region"] in ("KOR", "CHN"):
            sto.setdefault(x["lifestyle"], {}).setdefault(x["region"], 0)
            sto[x["lifestyle"]][x["region"]] += x.get("stor_cy") or 0
    seen = set()
    for x in sc.get("lifestyles") or []:
        seen.add(x.get("value"))
        for r in ("KOR", "CHN"):
            x.setdefault("regions", {}).setdefault(r, {})["vol_base"] = round((sto.get(x.get("value")) or {}).get(r, 0))
    for k, v in sto.items():
        if k not in seen:
            sc.setdefault("lifestyles", []).append({"value": k, "regions": {r: {"vol_base": round(v.get(r, 0))} for r in ("KOR", "CHN")}})
    f.write_text(json.dumps(pk, ensure_ascii=False), encoding="utf-8")


OLD_RX = re.compile(r"이니셜 [\d,]+pcs(?:로 시험|입니다)|시험한다|[\d,]+pcs로 시험합니다|중국에 남겨")


def _mv(C, code):
    r = C["plan"]["rows"].get(code) or {}
    return r.get("KOR") or 0, r.get("CHN") or 0


def _old_plan_text(a, C, vol, sto, S26, PLAN, BASE):
    """옛 이니셜 구성안(가격대 제외·이니셜 시험 물량·Wellness 한국만)에서 넘어온 문장을 새 판 칸 계산식 기준으로 바꾼다."""
    M = {m["code"]: m for m in C["models27"]}
    nls = lambda ls: sum(1 for m in C["models27"] if m["lifestyle"] == ls)
    def vol_of(codes):
        out = []
        for c in codes:
            k, ch = _mv(C, c)
            nm = (M.get(c) or {}).get("name") or c
            seg = " · ".join(x for x in ((f"한국 {n0(k)}pcs" if k else ""), (f"중국 {n0(ch)}pcs" if ch else "")) if x) or "물량 없음"
            out.append(f"{nm}({c}) {seg}")
        return ", ".join(out)
    for x in a.get("insights") or []:
        if not isinstance(x, dict):   # 12/22 신발: 카드가 모두 지워져 안내 문장 한 줄만 남은 경우
            continue
        c0 = x.get("conclusion") or ""
        if not OLD_RX.search(c0):
            continue
        keep = [z for z in re.split(r"(?<=다\.)\s+", c0) if z and not OLD_RX.search(z)]
        codes = list(dict.fromkeys(re.findall(r"3A[A-Z0-9]{6,8}", " ".join(str(x.get(k) or "") for k in ("title", "observe", "conclusion")))))
        codes = [c for c in codes if c in M]
        if codes:
            keep.append(f"{PLAN} 물량은 칸 계산식으로 {vol_of(codes)}입니다.")
        else:
            keep.append(f"{PLAN} 물량은 칸 계산식으로 한국 {n0(C['plan']['acc']['alloc']['total']['KOR'])}pcs, 중국 {n0(C['plan']['acc']['alloc']['total']['CHN'])}pcs입니다.")
        if "Wellness" in c0 and nls("Wellness"):
            keep.append(f"여성 캡은 {BASE} Wellness {nls('Wellness')}개를 유지해 한국 {n0(vol.get(('Wellness', 'KOR'), 0))}pcs, 중국 {n0(vol.get(('Wellness', 'CHN'), 0))}pcs로 냅니다.")
        x["conclusion"] = " ".join(keep)
    st = a.get("strategy") or {}
    for ln in st.get("lines") or []:
        if not isinstance(ln, dict):   # 12/22 모자: 줄이 모두 지워져 안내 문장 한 줄만 남은 경우(HAT_28S)
            continue
        ls = ln.get("line")
        pl = ln.get("plan") or {}
        if isinstance(pl.get("spec"), str):
            t = pl["spec"]
            t = re.sub(rf"{BASE} 모델 (\d+)개 중 \1개를 유지하고 \1개로 구성합니다\.", rf"{BASE} 모델 \1개를 모두 유지합니다.", t)
            t = t.replace("판매율이 두 해 모두 높은 사양의 모델", "칸 등급이 호조인 모델").replace(f"옮겨 올 물량이 없어 {PLAN} 물량은 {_SN.base_ord}와 같습니다.", f"{PLAN} 물량은 칸 계산식으로 정합니다.")
            for r in ("KOR", "CHN"):
                t = re.sub(rf"{RN[r]} 물량은 {_SN.base} {RN[r]} 발주 [\d,]+pcs에서 [\d,]+pcs로 정합니다\.",
                           f"{RN[r]} 물량은 칸 계산식으로 {n0(vol.get((ls, r), 0))}pcs입니다({S26} {RN[r]} 입고 {n0(sto.get((ls, r), 0))}pcs).", t)
            pl["spec"] = t
        if isinstance(pl.get("price"), str):
            pl["price"] = re.sub(r"\s*[\d,~]+원 [^.]*?장식형은 뺍니다\.", "", pl["price"])
            if _SN.base_ord and vol.get((ls, "CHN")):
                pl["price"] = pl["price"].replace(f"중국은 {PLAN}에 내지 않습니다", f"중국은 {BASE}대로 냅니다")
        if isinstance(pl.get("volume"), str):
            for r in ("KOR", "CHN"):
                pl["volume"] = re.sub(rf"\({_SN.base} {RN[r]} 발주 [\d,]+pcs\)", f"({S26} {RN[r]} 입고 {n0(sto.get((ls, r), 0))}pcs)", pl["volume"])
        for tr in ln.get("trace") or []:
            if isinstance(tr.get("note"), str):
                tr["note"] = re.sub(r"한국에만 \d+개를 시험합니다", f"{BASE} {ls} {nls(ls)}개를 한국·중국에 냅니다" if vol.get((ls, "CHN")) else f"{BASE} {ls} {nls(ls)}개를 한국에 냅니다", tr["note"])
    for pf in st.get("portfolio") or []:
        if isinstance(pf.get("why"), str):
            pf["why"] = re.sub(r"Wellness \d+개", f"Wellness {nls('Wellness')}개", pf["why"])
    pr = st.get("price") or {}
    if isinstance(pr.get("text"), str):
        pr["text"] = re.sub(r"[\d,]+원 이상 장식형을 뺍니다\.", f"{BASE} 가격대를 그대로 둡니다.", pr["text"])
    rg = ((a.get("parts") or {}).get("region") or {}).get("strategy")
    if isinstance(rg, list):
        AL = C["plan"]["acc"]["alloc"]
        for i, z in enumerate(rg):
            if isinstance(z, str) and re.search(rf"{_SN.base} 한국 발주 [\d,]+pcs에서", z):
                rg[i] = (f"{PLAN} 물량은 칸 계산식으로 한국 {n0(AL['total']['KOR'])}pcs("
                         + (f"{S26} 한국 입고 대비 {AL['vs_stor_pct']['KOR']:+.1f}%" if AL['vs_stor_pct']['KOR'] is not None else f"{S26} 한국 입고 없음") + "), "   # 12/22 신발 CHK_28S: 한국 입고 없음
                         + (f"중국 {n0(AL['total']['CHN'])}pcs(중국 입고 대비 {AL['vs_stor_pct']['CHN']:+.1f}%)로 정합니다." if AL['vs_stor_pct']['CHN'] is not None
                            else f"중국 {n0(AL['total']['CHN'])}pcs({S26} 중국 입고 없음)로 정합니다." if (AL['total'].get('CHN') or 0) > 0   # 12/22 신발 CHK_28S: 입고 없이 물량만 있는 경우
                            else "중국은 판매 시즌 입고가 없어 물량을 두지 않습니다."))   # 12/22 기타 ACC FW: 중국 입고 없음(값이 있는 품목 그대로)


def _patch_alloc(C):
    """화면 첫 줄 '물량 기준 → 다음 시즌 (한국 n% · 중국 n%)'의 비율을 판매 시즌 입고 대비로 — override alloc 사본만."""
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parents[1] / "new/r79/override/alloc" / f"{_SN.stem}.json"
    if not f.exists():
        return
    al = json.loads(f.read_text(encoding="utf-8"))
    V = C["plan"]["acc"]["alloc"]["vs_stor_pct"]
    pl = (al.get("life") or {}).get("_plan")
    if isinstance(pl, dict):
        pl["vs_base_pct"] = {"KOR": V["KOR"], "CHN": V["CHN"], "ETC": V["SEA"], "total": V["total"]}
        pl["etc_rule"] = "동남아 등 = 칸 계산식(동남아 칸 합)"
        f.write_text(json.dumps(al, ensure_ascii=False, indent=1), encoding="utf-8")


def _drop_str_ev(x):   # 12/22 신발: evidence 목록 안 글자 항목(지워진 근거 자리) 제거
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "evidence" and isinstance(v, list):
                x[k] = [e for e in v if isinstance(e, dict)]
            else:
                _drop_str_ev(v)
    elif isinstance(x, list):
        for v in x:
            _drop_str_ev(v)


def fix(a, C, G, N, P):
    patch_pack(C, _SN.stem)
    if _SN.acc_group == "SHOES":
        _drop_str_ev(a)
        _j = json.dumps(a, ensure_ascii=False).replace('"약한 조합"', '"판매율이 낮은 조합"').replace("약한 조합 모델", "판매율이 낮은 조합 모델")   # 옛 원고 한국·중국 표 줄 이름(clarity '약한')
        a.clear(); a.update(json.loads(_j))
    AC = C["plan"]["acc"]
    AL = AC["alloc"]
    S26, S25, PLAN, BASE = _SN.sales, _SN.ly, _SN.plan, (f"{_SN.base} RAW" if _SN.fw else f"{_SN.base} 발주")
    rows = AL["rows"]
    # 라이프스타일·지역별 칸 물량과 판매 시즌 입고
    vol, sto = {}, {}
    for x in rows:
        k = (x["lifestyle"], x["region"])
        vol[k] = vol.get(k, 0) + (x.get("vol") or 0)
        sto[k] = sto.get(k, 0) + (x.get("stor_cy") or 0)
    if _SN.item in ("SBC", "HAT", "BNE", "CRB", "HOB", "TOB", "POU", "BGX") and not _SN.fw:   # 12/22 모자 28S(가방도 같은 규칙): AI 판단 카드 '그래서'를 원고 insight_so(새 판 문장)로(FW는 ne_r79_override가 이미 바꿈) — 옛 이니셜 숫자(예 '중국 이니셜은 57,948pcs') 제거
        _iso = N.get("insight_so") or {}
        for x in a.get("insights") or []:
            if isinstance(x, dict) and x.get("id") in _iso:
                x["conclusion"] = _iso[x["id"]]["text"]
    pt = a["plan_top"]
    cat = pt["category"]
    # 맨 위 결론
    a["verdict"]["because"] = N["top"][0]["text"]
    for k in a.get("kpis") or []:   # 첫 화면 KPI: 옛 이니셜 권고 → 칸 계산식 물량 · 'n개 중 m개(p%)' 긴 값은 비율만 값으로
        if "이니셜 권고" in (k.get("label") or ""):
            k["label"] = f"{PLAN} 물량(칸 계산식)"
            k["value"] = f"{n0(AL['total']['total'])}pcs"
            k["sub"] = (f"{S26} 시즌 입고 {n0(AL['stor_cy']['total'])}pcs 대비 {AL['vs_stor_pct']['total']:+.1f}%" if AL['vs_stor_pct']['total'] is not None
                        else f"{S26} 시즌 입고 없음(이월 재고로만 판매)")   # 12/22 가방 BGX: 시즌 입고 0
            k["evidence"] = [{"src": "calc", "ref": "plan.acc.alloc.total.total", "value": AL["total"]["total"]}, {"src": "calc", "ref": "plan.acc.alloc.stor_cy.total", "value": AL["stor_cy"]["total"]}]
        m = re.fullmatch(r"(\d+)개 중 (\d+)개\(([\d.]+)%\)", k.get("value") or "")
        if m:
            k["value"] = f"{m.group(3)}%"
            k["sub"] = f"{m.group(1)}개 중 {m.group(2)}개 · " + (k.get("sub") or "")
    a["acc_notes"] = [b["text"] for b in N["top"]] + [b["text"] for b in N.get("p5") or []]   # 핵심 인사이트(ne_insight) 숫자 원천 — 원고 맨 위 결론·결정 문장(화면에 따로 그리지 않음)
    a["verdict"]["watch"] = next((b["text"] for b in N["p5"] if "시험 상한" in b["text"]), N["p5"][-1]["text"])
    cat["why"] = N["p4"]["qty"]["text"]
    cat["recommend_basis"] = N["p4"]["qty"]["text"]   # 물량 계산식·목표 재고 주수(리드타임) — 화면 "물량 계산" 머리 아래 한 단락
    cat["volume_to"] = AL["total"]["total"]
    cat["volume_base"] = AL["stor_cy"]["total"]
    cat["volume_pct"] = AL["vs_stor_pct"]["total"]
    for r in ("KOR", "CHN"):
        g = cat["regions"].get(r)
        if not isinstance(g, dict):
            continue
        g["volume_to"] = AL["total"][r]
        g["volume_base"] = AL["stor_cy"][r]
        g["volume_pct"] = AL["vs_stor_pct"][r]
        up = AL["total"][r] >= AL["stor_cy"][r]
        g["why"] = (f"{PLAN} {RN[r]} 물량은 칸 계산식으로 {n0(AL['total'][r])}pcs이고, {S26} {RN[r]} 시즌 전체 입고 {n0(AL['stor_cy'][r])}pcs보다 "
                    f"{abs(AL['vs_stor_pct'][r] or 0)}% {'많습니다' if up else '적습니다'}. 목표 재고 주수는 리드타임과 같은 {AC['lead_weeks']}주입니다."
                    + (f" {BASE} {RN[r]} 발주 {n0(C['plan']['moves'][r]['total27'])}pcs는 이니셜 진행분이라 시즌 전체 물량과 바로 비교하지 않습니다." if not _SN.fw else ""))
        if AL["vs_stor_pct"][r] is None:   # 12/22 기타 ACC FW: 판매 시즌 입고가 없는 지역(중국)은 비교 대신 이유만(값이 있는 품목 그대로)
            g["why"] = (f"{S26} {RN[r]} 입고가 없어 {PLAN} {RN[r]} 물량은 두지 않았고, 판매 이력을 확인한 뒤 정합니다." if not AL["total"][r]
                        else f"{S26} {RN[r]} 입고가 없어 {PLAN} {RN[r]} 물량 {n0(AL['total'][r])}pcs는 시험 상한으로만 잡았습니다.")
        if isinstance(g.get("tag"), dict):   # 옛 구성안의 가격대 제외 문장 → 새 판(기준 구성 모델 모두 유지)
            g["tag"]["to"] = g["tag"].get("now")
            g["tag"]["why"] = f"{PLAN}는 {BASE} 모델을 모두 유지해 가격대를 바꾸지 않습니다."
    etc = cat["regions"].get("ETC")
    if isinstance(etc, dict):
        etc["volume_to"] = AL["total"]["SEA"]
        etc["volume_base"] = AL["stor_cy"]["SEA"]
        etc["volume_pct"] = AL["vs_stor_pct"]["SEA"]
    # 이니셜 권고 줄(옛 구성안) → 새 판 시즌 전체 물량 줄
    for k in cat.get("kr_cn") or []:
        if re.search("이니셜 권고", k.get("what") or ""):
            k["what"] = f"{PLAN} 칸 계산식 물량(시즌 전체, {S26} 입고 대비)"
            k["kor"] = f"{n0(AL['total']['KOR'])}pcs" + (f" ({AL['vs_stor_pct']['KOR']:+.1f}%)" if AL['vs_stor_pct']['KOR'] is not None else "")   # 12/22 신발: 입고 없음이면 % 생략
            k["chn"] = f"{n0(AL['total']['CHN'])}pcs" + (f" ({AL['vs_stor_pct']['CHN']:+.1f}%)" if AL['vs_stor_pct']['CHN'] is not None else "")
            k["topic"] = f"{PLAN} 물량"
            k["kor_s"] = f"한국 {n0(AL['total']['KOR'])}pcs"
            k["chn_s"] = f"중국 {n0(AL['total']['CHN'])}pcs"
    if isinstance((cat.get("reasons") or {}).get("sns"), str):   # 옛 구성안(Wellness 3개 한국만)의 구성 결정은 빼고 검색 사실만 남긴다
        cat["reasons"]["sns"] = re.sub(r",\s*여성 운동 무드 Wellness[^.]*\.", ".", cat["reasons"]["sns"])
    # 라이프스타일 문장
    for l in pt.get("lifestyles") or []:
        ls = l.get("value")
        first = (l.get("why") or "").split("다. ")[0] + "다." if l.get("why") else ""
        n_to = l.get("models_to") or 0
        up_n = sum(1 for m in C["models27"] if m["lifestyle"] == ls and m["verdict"] == "확대 후보")
        segs = [f"{RN[r]} {n0(vol.get((ls, r), 0))}pcs({S26} {RN[r]} 입고 {n0(sto.get((ls, r), 0))}pcs)" for r in ("KOR", "CHN")
                if not (_SN.item in ("SOX", "ETC") and not vol.get((ls, r)))]   # 12/22 양말·기타 ACC: 물량 0인 지역은 문장에서 빼고 아래에 이유만(다른 용품 그대로)
        _cut = sum(1 for m in C["models27"] if m["lifestyle"] == ls and m["verdict"] == "제외 후보")   # 12/22 신발 LNR_28S: 제외 후보가 있으면 '모두 유지' 대신 센 수(없는 품목 그대로)
        def _keep(n, tail):
            return (f"{PLAN} {ls} 모델은 {BASE} {n}개 중 {n - _cut}개를 유지하고 {_cut}개를 제외 후보로 " + {"고": "두고", "": "둡니다"}[tail]) if _cut else (f"{PLAN} {ls} 모델은 {BASE} {n}개를 모두 유지" + {"고": "하고", "": "합니다"}[tail])
        l["why"] = (first + " " + (_keep(sum(1 for m in C["models27"] if m["lifestyle"] == ls) if _cut else n_to, "") + (f"(확대 후보 {up_n}개)" if up_n else "") + ". " if n_to else f"{BASE}에 {ls} 모델이 없어 {PLAN} 물량도 두지 않습니다. ")
                    + (f"칸 계산식 물량은 " + ", ".join(segs) + "입니다." if n_to else "")).strip()
        _ad = [x_ for x_ in (G.get("adds") or []) if x_.get("lifestyle") == ls]   # 12/22 양말: 시장 추가가 있는 라이프스타일은 기준 구성 수와 시장 추가 시험 상한을 따로 쓴다(시장 추가 없는 품목 그대로)
        if _ad:
            n_to = sum(1 for m in C["models27"] if m["lifestyle"] == ls)
            _tq = {r: sum(((x_.get("trial") or {}).get(r) or {}).get("total", 0) for x_ in _ad) for r in ("KOR", "CHN")}
            _tt = " · ".join(f"{RN[r]} {n0(_tq[r])}pcs" for r in ("KOR", "CHN") if _tq[r])
            l["why"] = (first + " " + (_keep(n_to, "고") + (f"(확대 후보 {up_n}개)" if up_n else "") + ", 칸 계산식 물량은 " + ", ".join(segs) + "입니다. " if n_to else f"{BASE}에 {ls} 모델이 없습니다. ")
                        + f"시장 추가 모델 {sum(x_['n'] for x_ in _ad)}개는 시험 상한({_tt or '참고 모델 판매 없음'})까지만 넣고, 시험 모델이 팔리면 리오더합니다.").strip()
        for r in ("KOR", "CHN"):
            if n_to and not vol.get((ls, r)) and sto.get((ls, r)):
                _sh = [m for m in C["models27"] if m["lifestyle"] == ls and m["verdict"] == "지역 재배정" and (m.get("ord_kor" if r == "KOR" else "ord_chn") or 0) > 0]   # 12/22 양말: 지역 재배정으로 옮긴 모델(재배정 없는 품목 그대로)
                if _sh:
                    l["why"] += f" {BASE} {RN[r]} 발주 모델 {len(_sh)}개는 {RN[r]} 칸이 부진이라 지역 재배정 후보로 보고, {RN[r]} 물량은 두지 않았습니다."
                    continue
                l["why"] += f" {BASE}에 {RN[r]} {ls} 발주가 없어 {RN[r]} 물량은 두지 않습니다."
            if n_to and vol.get((ls, r)) and not sto.get((ls, r)):
                _tr = [x_ for x_ in AL["rows"] if x_["region"] == r and x_["lifestyle"] == ls and x_.get("trial_k")]   # 12/22 양말·기타 ACC: 판매 이력 없는 칸 물량은 시험 상한임을 밝힌다(다른 용품 그대로)
                if _SN.item in ("SOX", "ETC") and _tr and round(sum(x_["vol"] for x_ in _tr)) == round(vol.get((ls, r), 0)):
                    l["why"] += f" {S26}에 {RN[r]} {ls} 입고가 없어 {RN[r]} 물량은 모델당 시험 상한 {n0(_tr[0]['trial_cap'])}pcs × {sum(x_['trial_k'] for x_ in _tr)}개로 잡았습니다."
                    continue
                l["why"] += f" {S26}에 {RN[r]} {ls} 입고가 없어 {RN[r]} 물량은 새로 잡습니다."
        for r in ("KOR", "CHN"):
            rg = (l.get("regions") or {}).get(r)
            if isinstance(rg, dict):
                rg["volume_to"] = round(vol.get((ls, r), 0))
                rg["volume_pct"] = _pct(vol.get((ls, r), 0), sto.get((ls, r), 0))
                if _SN.item in ("SOX", "ETC", "CRB", "HOB", "TOB", "POU", "BGX") and _ad and not vol.get((ls, r)):   # 12/22 양말·기타 ACC: 시장 추가 시험만 있는 지역은 '내지 않음' 대신 시험 물량(물량 합계 밖)을 쓴다(다른 용품 그대로)
                    _q = sum(((x_.get("trial") or {}).get(r) or {}).get("total", 0) for x_ in _ad)
                    if _q:
                        rg["note"] = f"시장 추가 시험 {n0(_q)}pcs(칸 계산식 합계 밖)"
        sg = lambda v: f"{S26} 입고 없음" if v is None else f"{v:+.1f}%"
        if isinstance(l.get("short"), str) and "물량" in l["short"]:
            l["short"] = re.sub(r"물량 .*$", f"물량({S26} 입고 대비) 한국 {sg(_pct(vol.get((ls, 'KOR'), 0), sto.get((ls, 'KOR'), 0)))} · 중국 {sg(_pct(vol.get((ls, 'CHN'), 0), sto.get((ls, 'CHN'), 0)))}", l["short"])
    _old_plan_text(a, C, vol, sto, S26, PLAN, BASE)
    _patch_alloc(C)
    import json as _j
    _t = _j.dumps(a, ensure_ascii=False)
    _bo = ((P.get("internal") or {}).get("scale") or {}).get("category", {}).get("base_order") or {}
    if _bo.get("total"):   # 한눈에 보기 칸의 '기준 구성 발주 대비 n%'(옛 이니셜 진행분 대비) → 판매 시즌 입고 대비
        _o = round((AL["total"]["total"] / _bo["total"] - 1) * 100, 1)
        _t = _t.replace(f"{_SN.base_ord} 대비 {_o:+.1f}%", (f"{S26} 시즌 입고 대비 {AL['vs_stor_pct']['total']:+.1f}%" if AL['vs_stor_pct']['total'] is not None else f"{S26} 시즌 입고 없음")).replace(f"{PLAN} 물량 권고는 이니셜 기준", f"{PLAN} 물량은 이니셜과 리오더를 합한 시즌 전체 기준")
    _nw = sum(1 for m in C["models27"] if m["lifestyle"] == "Wellness")
    if _nw:
        _t = re.sub(r"Wellness \d+개도", f"Wellness {_nw}개도", _t)
    if _SN.item in ("SOX", "ETC"):   # 12/22 양말·기타 ACC: 옛 원고의 '중국은 26S 실제 입고보다 n% 적게'·'한국은 n% 적게 시작합니다'를 현재 계산값으로(다른 용품 그대로)
        for _r, _ko in (("CHN", "중국"), ("KOR", "한국")):
            _p = AL["vs_stor_pct"].get(_r)
            if _p is None:
                continue
            _w = "적게" if _p < 0 else "많게"
            _t = re.sub(rf"({_ko}(?:은| 물량은) {S26} 실제 입고보다 )[\d.]+% (?:적게|많게)", lambda m: f"{m.group(1)}{abs(_p):.1f}% {_w}", _t)
            _t = re.sub(rf"({_ko}은 )[\d.]+% (?:적게|많게)( 시작합니다)", lambda m: f"{m.group(1)}{abs(_p):.1f}% {_w}{m.group(2)}", _t)
    if _SN.item in ("SBC", "HAT", "BNE", "CRB", "HOB", "TOB", "POU", "BGX"):   # 12/22 모자(가방도 같은 규칙): '한국 0pcs(26S 한국 입고 0pcs)' 같은 0pcs 틀 조각을 빼고, 두 지역 모두 0이면 기준 구성에 모델이 없다고 쓴다
        _t = re.sub(r"([A-Za-z]+) 물량은 한국 0pcs\(([^()]*?)\), 중국 0pcs\(([^()]*?)\)입니다\.",
                    lambda m: f"{BASE}에 {m.group(1)} 모델이 없어 {m.group(1)} 물량은 칸 계산식에 들어가지 않았습니다({m.group(2)}, {m.group(3)}). 다시 넣을지는 PART 05 결정에서 정합니다.", _t)
        _t = re.sub(r", (한국|중국) 0pcs\([^()]*?\)", "", _t)
        _t = re.sub(r"(한국|중국) 0pcs\([^()]*?\), ", "", _t)
        _t = re.sub(r" ?칸 계산식 물량은 (한국|중국) 0pcs\([^()]*?\)입니다\.", "", _t)
        _t = re.sub(r"\((\d\d[SF]) (한국|중국) 입고 0pcs\)", r"(\1 \2 입고 없음)", _t)
        _t = re.sub(rf"({S26} ([A-Za-z]+) 모델은 없었습니다\.) {re.escape(BASE)}에 \2 모델이 없어 {PLAN} 물량도 두지 않습니다\.", rf"\1 {BASE}에도 \2 모델이 없어 {PLAN} 물량을 두지 않습니다.", _t)
        _t = re.sub(rf"{re.escape(BASE)}에 ([A-Za-z]+) 모델이 없어 {PLAN} 물량도 두지 않습니다\.", rf"{BASE}에 \1 모델이 없어 칸 계산식 물량은 없습니다. 판매율이 높았던 칸에 \1 모델을 다시 넣을지는 PART 05 결정에서 정합니다.", _t)
    return _j.loads(_t)
