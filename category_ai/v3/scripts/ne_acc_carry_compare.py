"""12/26 용품 이월 재고 정의·시험 상한 비교 — 메모리에서만 다시 계산한다(계산·화면·원고 파일은 쓰지 않음). 기록: agent/R119_ACC_CARRYOVER.md

  NE_PACKS=<v3>/new/r79/override/packs python -X utf8 scripts/ne_acc_carry_compare.py <STEM> <결과.json>
환경 변수: NE_ACC_CARRY=season(이월 새 정의) · NE_ACC_TRIAL=1(판매 기록 없는 기준 모델 시험 상한). 둘 다 없으면 지금 규칙.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import acc_v2_attach as V2  # noqa: E402
import ne_acc_period as AP  # noqa: E402
import ne_calc as C  # noqa: E402
import scale as SC  # noqa: E402

stem, out = sys.argv[1], sys.argv[2]
pack = json.loads((ROOT / "new/r79/override/packs" / f"{stem}.json").read_text(encoding="utf-8"))
cat = pack["internal"]["scale"]["category"]
src = cat["acc_v2"]["source_cache"]
cache = json.loads((ROOT / src).read_text(encoding="utf-8"))
cat["acc_v2"] = dict(V2.build_v2(pack, cache), source_cache=src)
C._CAX = SC.cell_axis(pack)
o, S, LY, NY = C.own(pack, stem.split("_")[0])
A = AP.compute(stem, pack)
AP.apply(cat["acc_v2"], A)
M = C.models27_acc(o, NY, pack)
P = C.plan_acc(M, pack, stem)
al = P["acc"]["alloc"]
Path(out).write_text(json.dumps(dict(
    stem=stem, total=al["total"], stor_cy=al["stor_cy"], vs=al["vs_stor_pct"], region_F=al["region_F"], rows=al["rows"], plan=P["rows"],
    models=[{k: m[k] for k in ("code", "name", "lifestyle", "fit", "verdict", "ord_kor", "ord_chn", "ord_sea")} for m in M],
    styles=cat["acc_v2"]["styles"]), ensure_ascii=False), encoding="utf-8")
