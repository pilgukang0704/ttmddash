"""카테고리별 WJ 기준 워크플로 만들기(12/9) — wj_standard_check 결과로 페이지마다 해야 할 단계를 review/wj_rollout/<ST>.md 에 쓴다.
기준 문서: agent/ANALYSIS_GUIDE_WJ.md §3.
python -X utf8 scripts/wj_rollout_plan.py [ST…]   → review/wj_rollout/<ST>.md · review/wj_rollout/_index.md
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import wj_standard_check as W   # noqa: E402

PART = {"F/W": "① F/W 의류", "S/S": "② S/S 의류", "ACC": "③ 용품"}


def group(r):
    return "ACC" if r["acc"] else ("S/S" if r["st"].endswith("_28S") else "F/W")


def china_ok(st):
    try:
        import china_api_attach as C
        return C.scope(st)
    except Exception as e:   # 범위 판정 실패는 '확인 필요'
        return None, f"확인 필요({e.__class__.__name__})"


def steps(r):
    """12/9 개정: 코드 단계는 scripts/wj_pipeline.py 가 순서대로 돌린다(사람이 명령을 고르지 않음). 구성 판은 작성 뒤에 계산."""
    st, miss, g = r["st"], r["missing"], group(r)
    out = [f"코드(작성 전) — `python -X utf8 scripts/wj_pipeline.py pre {st}` = 0 기준선 → 1 중국 API(F/W 의류) → 3 × 자동 교정"]
    w = []
    if any("지역 카드" in m for m in miss):
        w.append("PART 01 ③ 지역 카드(가이드 §2.2 · situation 맨 뒤에 추가)")
    if any("Product" in m for m in miss):
        w.append(f"PART 04 Product — `plan/r56/{st}.json`(예시 plan/r56/DJ.json: summary·life·lab_lead·c1_dir·dirs·dna_row·prod)")
    if any("v47.c1" in m or "v47.labels" in m or "v47.market" in m for m in miss):
        w.append(f"PART 01·02 왜?·그래서 — `plan/r55/{st}.json`(c1·labels·market)")
    if any("티몰" in m for m in miss):
        w.append("티몰 판매량 '주간·한 주' 표기 → 丰潮 API 최근 4주·최신 1주")
    w.append("× 남김 판정 · 바뀐 티몰 숫자 문장 교정(같은 상품 ID의 API 값만)")
    out.append("4 작성(에이전트) — " + " · ".join(w) + " · **모델 수·빼는 품번(plan_top·bridge)은 바꾸지 않는다**(구성 판이 이 값을 따름 — 바꿔야 하면 이유를 보고)")
    out.append(f"코드(작성 뒤) — `python -X utf8 scripts/wj_pipeline.py post {st}` = 5 합치기(r55 → 공식 빌드 → 화면 글 → r56) → 2 구성 판(F/W 의류, 페이지 권고 기준) → 6 검사(validate 기준선 이하 · 완비) → 7 공식 빌드(site_round)·3폭 자동 검수 → 최종 관문")
    out.append("확인 — 상태표 review/wj_rollout/_status.md 최종 ✓ · 로컬 URL(site_round)로 사용자 확인")
    out.append("게시 — 사용자 승인 후 snapshot_round · publish --site site_round --rid Rnn")
    return out


def main():
    if "--no-round" not in sys.argv:
        sys.argv.append("--no-round")   # 지시서는 원본 기준(화면 최신 여부는 실행기가 본다)
    sts = [x for x in sys.argv[1:] if not x.startswith("--")] or sorted(p.stem for p in (ROOT / "analysis").glob("*.json") if not p.stem.startswith(("_", "GRP_")) and not p.stem.endswith("_codex") and p.stem not in ("HD_A", "HD_B"))   # HD_A·HD_B = 12/4 옛 시험본(build_site·publish 에서도 제외)
    od = ROOT / "review/wj_rollout"; od.mkdir(parents=True, exist_ok=True)
    rows = []
    for st in sts:
        r = W.check(st)
        if not r:
            continue
        g = group(r)
        body = [f"# {st} — WJ 기준 워크플로 ({PART[g]})", "", "기준: agent/ANALYSIS_GUIDE_WJ.md", "",
                "## 빠진 항목", *(f"- {m}" for m in r["missing"] or ["없음 — 완비"]), "", "## 단계", *(f"- {s}" for s in steps(r))]
        (od / f"{st}.md").write_text("\n".join(body) + "\n", encoding="utf-8")
        rows.append((g, st, len(r["missing"]), " · ".join(r["missing"])))
    idx = ["# WJ 기준 적용 — 카테고리별 워크플로 목록", "", "| 묶음 | 페이지 | 빠짐 | 빠진 항목 |", "|---|---|---|---|"]
    for g, st, n, m in sorted(rows, key=lambda x: ("F/W S/S ACC".split().index(x[0]), x[1])):
        idx.append(f"| {PART[g]} | [{st}]({st}.md) | {n} | {m or '완비'} |")
    (od / "_index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    print(f"{len(rows)}개 페이지 워크플로 → {od}")


if __name__ == "__main__":
    main()
