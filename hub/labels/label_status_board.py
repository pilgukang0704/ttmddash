"""라벨 상태판: 각 에이전트의 handoff/LABEL_STATUS.json 과 허브 고정값(pinned_sources.json)을 한 표로 모은다.

  ../../../venv_py311/Scripts/python.exe -X utf8 label_status_board.py      # LABEL_STATUS_BOARD.md 쓰기

읽기만 한다. 다른 저장소 파일은 고치지 않는다. Trend 는 기준의 원본이라 기준표·규칙 파일의 SHA 를 직접 센다.
"""
import hashlib, json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parents[2]
AGENTS = {"RedNote": "Rednote_dashboard", "무신사": "Musinsa_rank", "Brand": "Brand_crawling"}
ONT_KEYS = ("ontology_sha256",)
RULE_KEYS = ("rules_sha256", "labeling_rules_sha256")
VER_KEYS = ("rules_version", "rule_version", "labeling_rules_version")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def pick(d, keys):
    return next((d[k] for k in keys if d.get(k) is not None), None)


def main():
    pin = json.loads((HERE / "pinned_sources.json").read_text(encoding="utf-8"))
    flat = json.dumps(pin)
    ont = sha(F / "Trend_dashboard/data/taxonomy/fashion_design_ontology.json")
    rul = sha(F / "Trend_dashboard/data/taxonomy/labeling_rules.json")
    rules_doc = json.loads((F / "Trend_dashboard/data/taxonomy/labeling_rules.json").read_text(encoding="utf-8"))
    ver = rules_doc.get("version") or rules_doc.get("rules_version")
    rows = [("Trend (원본)", ont, rul, ver, "기준 원본", "")]
    rows.append(("TMD 허브", ont if ont and ont in flat else "고정값 다름", rul if rul and rul in flat else "고정값 다름", ver, "pinned_sources.json", ""))
    for name, folder in AGENTS.items():
        p = F / folder / "handoff/LABEL_STATUS.json"
        if not p.exists():
            rows.append((name, None, None, None, "LABEL_STATUS.json 없음", "")); continue
        d = json.loads(p.read_text(encoding="utf-8"))
        opened = d.get("open_mismatch_count", d.get("open_photo_review_count", ""))
        rows.append((name, pick(d, ONT_KEYS), pick(d, RULE_KEYS), pick(d, VER_KEYS), str(d.get("status", "")), opened))
    out = ["# 라벨 상태판", "", f"만든 시각: {datetime.now():%Y-%m-%d %H:%M} KST. `label_status_board.py`가 각 에이전트의 `handoff/LABEL_STATUS.json`을 읽어 만든다.", "",
           "| 에이전트 | 기준표 SHA | 규칙 SHA | 규칙 버전 | Trend와 같은가 | 상태 | 열린 검토 |", "|---|---|---|---|---|---|---|"]
    for name, o, r, v, st, op in rows:
        same = "같음" if (o == ont and r == rul) else "다름"
        out.append(f"| {name} | `{(o or '-')[:12]}` | `{(r or '-')[:12]}` | {v if v is not None else '-'} | {same} | {st} | {op} |")
    (HERE / "LABEL_STATUS_BOARD.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
