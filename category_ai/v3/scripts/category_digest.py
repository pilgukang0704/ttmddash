"""STRATEGY 1 Category(상품 구성 전략) 글쓰기용 자료 요약 — review/category_src/<STEM>.md (12/8 사용자 지시).

사용: python -X utf8 scripts/category_digest.py WP ETC ...
  글쓴이(에이전트)는 이 파일만 읽는다. 숫자는 여기 있는 값만 옮긴다.
  칸 표 = 계산식(build_site.plan_alloc / plan_alloc_v2)이 쓰는 칸별 판매율·지역 평균·배수·물량 그대로.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_site as B  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "review" / "category_src"


def g(a, path, d=None):
    for k in path.split("."):
        if not isinstance(a, dict):
            return d
        a = a.get(k)
    return d if a is None else a


def n(v):
    if v is None:
        return "–"
    if isinstance(v, float) and abs(v) < 1000 and v != int(v):
        return f"{v:.1f}"
    return f"{v:,.0f}" if isinstance(v, (int, float)) else str(v)


def cells_v1(al, pt_cells):
    mt = {(c.get("lifestyle"), c.get("fit")): c for c in pt_cells or []}
    rows = []
    for ls, L in (al.get("life") or {}).items():
        if ls.startswith("_"):
            continue
        for fit, c in ((L or {}).get("cells") or {}).items():
            k = c.get("calc") or {}
            m = mt.get((ls, fit)) or {}
            reg = []
            for r, nm in (("KOR", "한국"), ("CHN", "중국")):
                q = k.get(r)
                if not q:
                    continue
                if q.get("speed") is not None and q.get("st") is None:   # 용품 v1: 판매율 대신 소진 속도 배수(1 이상 = 빠른 칸)
                    reg.append(f"{nm} 판매 {n(q.get('sale'))}pcs · 소진 속도 배수 {q.get('speed')}(1 이상 = 평균보다 빠름) · 모델 {n(q.get('n'))}개 · "
                               f"27 물량 {n(c.get(r))}pcs · 방식 {str(q.get('how') or '')[:2]}")
                    continue
                idx = q.get("idx") if q.get("idx") is not None else q.get("signal_idx")
                tag = "" if q.get("idx") is not None else "(신호만)"
                reg.append(f"{nm} 판매율 {n(q.get('st'))}% · 지역 평균 {n(q.get('avg'))}% · 평균 대비 {idx if idx is not None else '–'}배{tag} · "
                           f"출발 {n(q.get('base'))}pcs({q.get('base_kind') or ''}) → 27 물량 {n(c.get(r))}pcs · 방식 {str(q.get('how') or '')[:2]}")
            rows.append((ls, fit, m.get("models_to"), m.get("regions"), reg))
    out = ["| 칸(라이프스타일 × 핏) | 계획 모델 | 지역별 판매율 · 배수 · 물량 |", "|---|---|---|"]
    for ls, fit, mto, rg, reg in rows:
        out.append(f"| {ls} × {fit} | {n(mto)}개 {json.dumps(rg, ensure_ascii=False) if rg else ''} | {'<br>'.join(reg) or '판매 이력 없음'} |")
    return out


def cells_v2(al):
    rows = (al.get("v2") or {}).get("rows") or []
    out = ["| 칸 | 지역 | 분류 | 기간 판매율 | 재고 주수 | 판매 시즌 입고 | 계획 물량 | 모델(판매 시즌 → 계획) |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r.get('lifestyle')} × {r.get('cell')} | {r.get('region')} | {r.get('cls') or '–'} | {n(r.get('st'))}% | {n(r.get('woc'))} | "
                   f"{n(r.get('stor_cy'))} | {n(r.get('vol'))} | {n(r.get('n'))} → {n(r.get('m'))} |")
    return out


def digest(st):
    a = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
    p = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    a = B.load_layout(st, a) if hasattr(B, "load_layout") else a
    se = g(p, "meta.seasons", {}) or {}
    v2 = B.acc_v2_of(p)
    al = B.plan_alloc_v2(p, a, st) if v2 else B.plan_alloc(p, a)
    T = a.get("plan_top") or {}
    C = T.get("category") or {}
    SC = g(p, "internal.scale.category", {}) or {}
    L = []
    L.append(f"# {st} — {g(p, 'meta.item_name', '')} · 판매 시즌 {se.get('sales')} (전년 {se.get('ly')}) → 계획 {se.get('plan')}")
    L.append("")
    L.append("## 1. 카테고리 전체 (숫자는 이 값만)")
    for r, nm in (("KOR", "한국"), ("CHN", "중국")):
        o = g(SC, f"regions.{r}", {}) or {}
        L.append(f"- {nm}: {se.get('sales')} 판매율 {n(o.get('st_cy'))}% · 예상 마감 {n(o.get('est_close_st'))}% · {se.get('ly')} 마감 {n(o.get('ly_close_st'))}% · 입고 {n(o.get('stor_cy'))}pcs")
    L.append(f"- 전체 {se.get('sales')} 판매율 {n(SC.get('st_cy'))}% · 예상 마감 {n(SC.get('est_close_st'))}% · {se.get('ly')} 마감 {n(SC.get('ly_close_st'))}%")
    L.append(f"- 모델: {se.get('sales')} {n(C.get('models_from'))}개 · 현재 구성 {n(C.get('models_base'))}개 → AI {n(C.get('models_to'))}개")
    L.append(f"- 물량(결과 — 헤드라인에 쓰지 않음): {n(C.get('volume_from') or C.get('volume_base'))} → {n(C.get('volume_to'))}pcs ({n(C.get('volume_pct'))}%)")
    for k, v in (C.get("reasons") or {}).items():
        L.append(f"- 이유 {k}: {v}")
    L.append("")
    L.append("## 2. 칸별 판매 (호조 = 지역 평균 이상·배수 1 이상, 부진 = 평균 아래)")
    L += cells_v2(al) if v2 else cells_v1(al, T.get("cells"))
    L.append("")
    L.append("## 3. 판매를 끈 것 / 막은 것")
    for k in ("sales.drivers", "sales.drags"):
        for x in g(a, k, []) or []:
            L.append(f"- [{k.split('.')[1]}] " + (x if isinstance(x, str) else json.dumps({kk: vv for kk, vv in x.items() if kk not in ('evidence', 'refs')}, ensure_ascii=False))[:400])
    L.append("")
    L.append("## 4. 라인별 방향 (strategy.lines)")
    for x in g(a, "strategy.lines", []) or []:
        P0 = x.get("plan") or {}
        L.append(f"- **{x.get('line')}** [{x.get('verdict')}] {str(x.get('why') or '')[:300]} | 남길 것: {str(P0.get('spec') or '')[:250]} | 모델 {P0.get('models_now')} → {P0.get('models_reco')}")
    L.append("")
    L.append("## 5. 27F 방향 (directions.items)")
    for x in g(a, "directions.items", []) or []:
        L.append(f"- [{x.get('move')}] {x.get('title')}: {str(x.get('text') or '')[:300]}")
    L.append("")
    L.append("## 6. Insight (plan_top.insights_top)")
    for x in T.get("insights_top") or []:
        L.append(f"- ({x.get('type')}) {x.get('text') or x.get('title')} → {x.get('so') or ''}")
    L.append("")
    L.append("## 7. 그대로 두는 티어(겹치지 않게 참고만): 라이프스타일 · 신규")
    for x in T.get("lifestyles") or []:
        L.append(f"- {x.get('value')}: 모델 {x.get('models_base')} → {x.get('models_to')} · {str(x.get('why') or '')[:120]}")
    for x in T.get("new") or []:
        L.append(f"- 신규 {x.get('name')} {x.get('count')}개 ({x.get('lifestyle')})")
    L.append("")
    L.append("## 8. 지금 화면의 Category 헤드라인(바꿀 대상)")
    L.append(f"- recommend_headline: {C.get('recommend_headline') or '(없음 — 물량 자동 문장)'}")
    L.append(f"- brief_headline(맨 위 한 줄): {T.get('brief_headline') or '(없음)'}")
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{st}.md"
    f.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{f.relative_to(ROOT)}  {len(f.read_text(encoding='utf-8')):,}자")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        digest(s)
