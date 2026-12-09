"""공통 틀 글(layout) 쓰기용 자료 요약 — analysis 에서 섹션별로 필요한 키만 뽑아 review/layout_src/<STEM>.md 로 쓴다.

사용: python -X utf8 scripts/layout_digest.py DJ DK ...
  글쓴이(에이전트)는 analysis 전체 대신 이 파일만 읽는다(토큰 절약). 숫자는 여기 있는 값만 옮긴다.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DROP = {"evidence", "ref", "refs", "src", "img", "imgs", "url", "urls", "links", "plan_ids", "answer_refs", "media_url", "thumb", "photo", "photos", "ids", "trace", "derived"}

# (화면 자리, analysis 경로들)
SLOTS = [
    ("PART 01 ① 전체 판매·판매율 변화", ["headline", "summary", "kpis", "situation.headline", "situation.so_what", "situation.why"]),
    ("PART 01 ② 잘 팔린 것 / 막힌 것", ["sales.text", "sales.drivers", "sales.drags", "situation.points"]),
    ("PART 01 ③ 한국과 중국", ["sales.by_region", "situation.region_view", "strategy.region"]),
    ("PART 01 ④ 가격·출고·컬러·소재 리뷰  /  PART 04 ④ 계획 시즌 결정", ["strategy.price", "strategy.timing", "strategy.color_material"]),
    ("PART 03 ① DNA 축", ["directions.dna_fit"]),
    ("PART 03 ② 계획 시즌 방향", ["directions.headline", "directions.answer", "directions.logic", "directions.giveup", "directions.items"]),
    ("PART 03 ③ 회의·사내 분석 대조 (없으면 dna 는 2개)", ["directions.cross_checks"]),
    ("PART 04 ① 라인별 방향", ["strategy.lines", "plan_top.lifestyles"]),
    ("PART 04 ②③ 칸별 구성·모델 목록", ["plan_top.headline", "plan_top.category", "plan_top.new", "plan_top.hero", "strategy.portfolio"]),
    ("PART 04 ⑤ 세 가지 시나리오", ["strategy.scenarios"]),
]


def get(a, path):
    for k in path.split("."):
        if not isinstance(a, dict):
            return None
        a = a.get(k)
    return a


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in DROP and v not in (None, "", [], {})}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def main(stems):
    od = ROOT / "review" / "layout_src"
    od.mkdir(parents=True, exist_ok=True)
    for st in stems:
        a = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
        pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
        se = (pk.get("meta") or {}).get("seasons") or {}
        out = [f"# {st} — layout 자료 (판매 시즌 {se.get('sales', '?')} · 계획 시즌 {se.get('plan', '?')} · 비교 {se.get('ly', '')})",
               f"아이템: {(pk.get('meta') or {}).get('item_name', '')}", ""]
        for slot, paths in SLOTS:
            out.append(f"## {slot}")
            for p in paths:
                v = get(a, p)
                if v in (None, "", [], {}):
                    continue
                out.append(f"### {p}")
                out.append(json.dumps(strip(v), ensure_ascii=False, separators=(",", ":")))
            out.append("")
        f = od / f"{st}.md"
        f.write_text("\n".join(out), encoding="utf-8")
        print(f"{st}: {f.relative_to(ROOT)} {len(f.read_text(encoding='utf-8')):,}자")


if __name__ == "__main__":
    main(sys.argv[1:])
