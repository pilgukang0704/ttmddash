"""점수 구성안(v3/plan/<G>.json, V2 score.py·plan.py 결과)을 에이전트가 읽을 요약표로.  → v3/plan/<G>_brief.md"""
import json, sys
from pathlib import Path
V3 = Path(__file__).resolve().parents[1]
AX = {"PRDT_WEIGHT": "중량", "DOWN_NM": "충전재", "ITEM": "아이템", "lifestyle": "라이프스타일", "gender": "성별", "FIT_INFO1": "핏", "LENGTH_NM": "기장", "NECK_TYPE": "넥", "WEAVE": "조직", "GRAPHIC": "그래픽", "TYPE": "타입"}
pc = lambda v: f"{(v - 1) * 100:+.0f}%" if v is not None else "-"
for g in sys.argv[1:] or ["TR", "SWT"]:
    p = json.loads((V3 / f"plan/{g}.json").read_text(encoding="utf-8"))
    bt = json.loads((V3.parent / f"v2/backtest/{g}.json").read_text(encoding="utf-8"))
    o = [f"# 점수 구성안 요약 — {p['name']} ({g}) · 기준 주 {p['week']}",
         "", "이 표는 코드(v2/scripts/score.py·plan.py)가 계산한 **확정 구성**이다. 모델 수·빼기·신규·사양 품번을 바꾸지 않는다. 동의하기 어려우면 `decisions`·`data_gaps`에 'MD 확인'으로 적는다.",
         "", f"- 27F RAW {p['raw_n']}개 → 권장 {p['total']}개(전략서 규모){' · 전략서 2차안 ' + str(p['total_alt']) + '개는 참고' if p.get('total_alt') else ''}",
         f"- 잇기 {p['summary']['keep']} · 빼기 후보 {p['summary']['out']} · 신규 {p['summary']['new']} · 사양 검토 {p['summary']['mod']}",
         ("- 칸 = 라이프스타일 × 중량 3묶음(경량 = Super Light·Light·Mid Light / 스탠다드 / 헤비) — 다운은 거의 다 여유 핏이라 핏 대신 중량으로 칸을 나눈다." if g == "DJ" else "- 칸 = 라이프스타일 × 핏 3묶음(슬림 / 레귤러 = Comfortable / 여유 = Semi Over·Over·Loose).") + " 칸 수요 몫 = 판매 비중(26F 60%·25F 40%) × 판매율 배수 × 핏 시장 배수(0.85~1.15). 권장 수 = 점수 목표와 지금 구성의 중간(절반만 이동). 판매 이력 없는 칸은 MD 구성 그대로.",
         "", "## 신뢰도(사후 검증, 화면에 그대로 나온다)",
         "- 칸 배분: MLB 의류 13개 아이템 × 과거 2구간 = 24번 중 19번, 점수 배분이 실제 MD 구성보다 잘 팔린 칸에 모델을 더 실었다(효과는 평균 +3.9%p로 작다)",
         "- 강한 라벨(스타일 3+·평균과 15%↑ 차이) 21개 중 62%가 다음 시즌에도 같은 방향 / 모델 하나하나 고르기 50%(동전 수준) → 빼기는 'MD 확인 후보'로 쓴다",
         "- 이 아이템 단독: " + " · ".join(f"{'+'.join(x['train'])}→{x['test']} 점수 {x['comp']['ai']} vs MD {x['comp']['md']}" for x in bt),
         "", "## 칸별 구성", "| 라이프스타일 | " + ("중량" if g == "DJ" else "핏") + " | 26F 모델 | 26F 판매 비중 | 26F 판매율(평균 대비) | 25F 판매 비중 | 27F RAW | 권장 | 점수 목표 |", "|---|---|---|---|---|---|---|---|---|"]
    for c in p["cells"]:
        o.append(f"| {c['lifestyle']} | {c['fit']} | {c.get('n26', 0)} | {c.get('share26')}% | {pc(c.get('rel26'))} | {c.get('share25')}% | {c['now']} | **{c['rec']}** | {c['target']} |" + ("" if c["judged"] else " (이력 없음)"))
    o += ["", "## 강한 라벨(점수 근거)", "| 축 | 값 | 점수 | 실제 판매율 | 한국 | 중국 | 스타일 수 |", "|---|---|---|---|---|---|---|"]
    for L in p["labels"]:
        if L["strong"]:
            o.append(f"| {AX.get(L['axis'], L['axis'])} | {L['value']} | {pc(L['final'])} | {pc(L['sales_raw'])} | {pc(L['kor'])} | {pc(L['chn'])} | {L['n']} |")
    acts = p["actions"]
    o += ["", "## 빼기 후보 (bridge.steps[].remove 에 전부, remove_why 필수)"]
    for a in [a for a in acts if a["kind"] == "out"]:
        w = ", ".join(f"{AX.get(x['axis'], x['axis'])} {x['value']}({pc(x['final'])})" for x in a.get("weak") or [])
        o.append(f"- `{a['code']}` {a['name']} — 칸 {a['cell'][0]}×{a['cell'][1]} {a['cell_now']}→{a['cell_rec']}, 칸 안 점수 {a['rank_in_cell']}위 · 모델 점수 {pc(a['score'])}" + (f" · 약한 라벨 {w}" if w else ""))
    o += ["", "## 사양 검토 (bridge.steps[].modify, modify_how 필수)"]
    for a in [a for a in acts if a["kind"] == "mod"]:
        o.append(f"- `{a['code']}` {a['name']} — {AX.get(a['axis'], a['axis'])}: {a['frm']}({pc(a['frm_score'])}) → {a['to']}({pc(a['to_score'])})")
    o += ["", "## 신규 제안 (bridge.steps[].add, 칸마다 개수 그대로. add[].labels 는 아래 모양, ref_market 은 아래 id 중 pack.market_items 에 있는 것 또는 find_market.py 로 찾은 것)"]
    for a in [a for a in acts if a["kind"] == "new"]:
        prof = ", ".join(f"{AX.get(k, k)} {v['value']}({pc(v['final'])})" for k, v in a["profile"].items())
        o.append(f"- 칸 {a['cell'][0]}×{a['cell'][1]} (#{a['idx'] + 1}) — 모양: {prof} · 겨냥 시장 상품 후보: " + ", ".join(f"{r['id']}({r['src']} {r.get('brand') or ''})" for r in a["refs"]) + " · 같은 칸 26F 잘 팔린 MLB: " + ", ".join(f"{r['code']}({r['st']}%)" for r in a["ref26"]))
    (V3 / f"plan/{g}_brief.md").write_text("\n".join(o), encoding="utf-8")
    print(g, len(o), "줄")
