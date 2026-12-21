"""12/22 용품(ACC) 새 판 — 새 판 팩(new/r79/override/packs/<STEM>.json)에 기존 용품 물량 규칙(acc_v2)을 붙인다.

공식 팩(packs/<STEM>.json)과 옛 페이지는 건드리지 않는다. 계산 코드는 새로 만들지 않고 scripts/acc_v2_attach.py 를 그대로 쓴다.
  pack.internal.scale.category.acc_v2          기간 판매율 · 재고 주수 · 호조/보통/부진(스타일·칸·라이프스타일) · 목표 재고 주수
  pack.internal.scale.category.acc_v2.alloc_oldplan   옛 페이지 구성(analysis/<STEM>.json plan_top.cells)으로 낸 v2 물량(비교용)
새 판 구성(ne_calc 의 용품 판정)으로 낸 물량은 ne_calc 가 calc.plan.acc 에 쓴다(acc_v2_attach.alloc_v2 에 칸별 모델 수만 넘김).

목표 재고 주수 = 생산 리드타임(plan/acc_groups.json v2_params.target_woc: 모자 12 · 가방 14 · 신발 16 · 기타 12주, 사용자 12/7).
원자료 캐시: cache/acc_v2_<ALIAS>_<판매 시즌>.json(없거나 팩 스타일이 더 많으면 Snowflake SELECT 로 받는다).
  python -X utf8 scripts/ne_acc_pack.py UBC_28S
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import acc_source as AS  # noqa: E402
import acc_v2_attach as V2  # noqa: E402


def main(stem):
    d = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "new/r79/override/packs"
    jf = d / f"{stem}.json"
    pack = json.loads(jf.read_text(encoding="utf-8"))
    if not (pack.get("meta") or {}).get("acc"):
        raise SystemExit(f"{stem}: 용품 팩이 아닙니다(meta.acc 없음)")
    alias = pack["meta"]["acc"]["alias"]
    se = pack["meta"]["seasons"]
    cf = AS.v2_cache_path(alias, se["sales"])
    st_ = pack["internal"]["styles"]
    pc, pl = [s["part_cd"] for s in st_.get("cy_all") or []], [s["part_cd"] for s in st_.get("ly_all") or []]
    cache = json.loads(cf.read_text(encoding="utf-8")) if cf.exists() else None
    if cache and not (set(pc) <= set(cache["meta"]["parts_cy"]) and set(pl) <= set(cache["meta"]["parts_ly"])):
        cache = None
    conn = None
    if cache is None:
        import sf
        conn = sf.connect()
        cache = AS.fetch_v2(conn, alias, se["sales"], se["ly"], pc, pl)
    if "sesn" not in cache["meta"]:
        import sf
        conn = conn or sf.connect()
        cur = conn.cursor()
        ps = sorted(set(pc) | set(pl))
        cur.execute("SELECT PART_CD, MAX(REPLACE(UPPER(TRIM(SESN)),'SS','S')) FROM FNF.PRCS.DB_PRDT WHERE BRD_CD='M' AND PART_CD IN ("
                    + ",".join(["%s"] * len(ps)) + ") GROUP BY 1", ps)
        cache["meta"]["sesn"] = dict(cur.fetchall())
    cf.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    v2 = V2.build_v2(pack, cache)
    v2["source_cache"] = f"cache/{cf.name}"
    try:
        v2["alloc_oldplan"] = V2.alloc_v2(pack, stem, v2)   # 옛 페이지 plan_top.cells(없으면 기준 구성 RAW 칸별 모델 수)
    except SystemExit as e:
        v2["alloc_oldplan"] = None
        print("  (옛 구성 v2 물량 못 냄:", e, ")")
    pack["internal"]["scale"]["category"]["acc_v2"] = v2
    jf.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    c = v2["counts"]
    print(f"[{stem}] acc_v2 붙임 — 칸 {len(v2['cells'])} · 분류 " + " · ".join(f"{V2.REG_KO[r]} {c[r]}" for r in V2.REGS)
          + " · 목표 재고 주수 " + ", ".join(f"{V2.REG_KO[r]} {v2['target_woc'][r]['value']}" for r in V2.REGS))
    if v2.get("alloc_oldplan"):
        a = v2["alloc_oldplan"]
        print(f"  옛 구성 v2 물량 합계 {a['total']} · 판매 시즌 실제 입고 {a['stor_cy']} · 기존 이니셜 기준 {a['old_init_rule']}")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)
