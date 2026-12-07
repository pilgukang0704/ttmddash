"""BRAND_LIFESTYLE5 적재: 브랜드 1개 = 1행, 허브 5분류(LIFESTYLE5).

LIFESTYLE5_DECISION.md(2026-12-07): 브랜드별 배정이 아니라 Brand 그룹 단위 대응.
  BRAND_LIFESTYLE5 = Brand_crawling/data/rules/brand_lifestyle_current.json(브랜드 → 그룹)
                     ⋈ hub/labels/lifestyle5_group_map.json(그룹 → LIFESTYLE5)
대응표에 없는 그룹의 브랜드도 행은 남기고 LIFESTYLE5 = NULL(V_LABEL_ALIGNMENT_GAP 에서 '확인 필요').

  ../../../venv_py311/Scripts/python.exe -X utf8 load_brand_lifestyle5.py            # 확인만
  ../../../venv_py311/Scripts/python.exe -X utf8 load_brand_lifestyle5.py --apply    # 생성·적재·검증
"""
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
F = HUB.parent.parent
BRAND_FILE = F / "Brand_crawling/data/rules/brand_lifestyle_current.json"
MAP_FILE = HERE / "lifestyle5_group_map.json"
sys.path.insert(0, str(HERE))
from load_label_tables import SCHEMA, READ_ROLE, ddl, load, sha  # noqa: E402

COLS = [
    ("BRAND", "VARCHAR", "브랜드(V_BRAND_PRODUCT.BRAND 와 같은 표기)"),
    ("BRAND_GROUP", "VARCHAR", "Brand 대시보드 브랜드 그룹(V_BRAND_PRODUCT.LIFESTYLE, 화면 표기). 정본 = Brand 저장소 brand_lifestyle_current.json"),
    ("LIFESTYLE5", "VARCHAR", "허브 5분류: Wellness / Oldmoney / Street / Outdoor / Sportive. 그룹이 대응표에 없으면 NULL"),
    ("ACTIVE_ROWS", "NUMBER", "Brand 파일 기준 공개 행 수(참고)"),
    ("BRAND_ROUND_DATE", "VARCHAR", "Brand 파일의 라운드 날짜"),
    ("BRAND_FILE_SHA256", "VARCHAR", "적재에 쓴 brand_lifestyle_current.json 해시"),
    ("MAP_FILE_SHA256", "VARCHAR", "적재에 쓴 lifestyle5_group_map.json 해시"),
    ("LOADED_AT", "TIMESTAMP_NTZ", "적재 시각(UTC)"),
]
COMMENT = ("[용도] 경쟁 브랜드 → 허브 5분류 LIFESTYLE5. [1행 =] 브랜드 1개. [규칙] Brand 그룹 → LIFESTYLE5 대응표"
           "(Premium & Premium sports (Oldmoney)→Oldmoney · Wellness→Wellness · Outdoor→Outdoor · Sportive street→Sportive · Feminine→Street, 사용자 결정 2026-12-07). "
           "[갱신] hub/labels/load_brand_lifestyle5.py 전체 재적재. [원본] Brand_crawling brand_lifestyle_current.json + hub/labels/lifestyle5_group_map.json")


def rows(now):
    b = json.loads(BRAND_FILE.read_text(encoding="utf-8"))
    m = json.loads(MAP_FILE.read_text(encoding="utf-8"))["map"]
    bs, ms = sha(BRAND_FILE), sha(MAP_FILE)
    return [dict(BRAND=x["brand"], BRAND_GROUP=x.get("brand_group"), LIFESTYLE5=m.get(x.get("brand_group")),
                 ACTIVE_ROWS=x.get("active_rows"), BRAND_ROUND_DATE=b.get("round_date"),
                 BRAND_FILE_SHA256=bs, MAP_FILE_SHA256=ms, LOADED_AT=now) for x in b["brands"]]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true"); a = ap.parse_args()
    now = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")
    rs = rows(now)
    if len(rs) != len({r["BRAND"] for r in rs}):
        sys.exit("FAIL 브랜드 중복")
    miss = [(r["BRAND"], r["BRAND_GROUP"]) for r in rs if not r["LIFESTYLE5"]]
    cnt = {}
    for r in rs:
        cnt[r["LIFESTYLE5"]] = cnt.get(r["LIFESTYLE5"], 0) + 1
    print(f"브랜드 {len(rs)} · 배정 {len(rs) - len(miss)} · " + " · ".join(f"{k} {v}" for k, v in sorted(cnt.items(), key=lambda kv: str(kv[0]))))
    for b, g in miss:
        print(f"  대응 없음: {b} (그룹 {g!r})")
    if not a.apply:
        return print("확인만 함. --apply 로 Snowflake 생성·적재")
    sys.path.insert(0, str(HUB / "sql/views")); sys.path.insert(0, str(HUB))
    from apply_views import use_org_account
    use_org_account()
    import sf
    con = sf.connect(); cur = con.cursor()
    try:
        try:
            cur.execute("USE ROLE S_RW_ORG_MLB_AX")
        except Exception as ex:
            print(f"! S_RW_ORG_MLB_AX 전환 실패, 기본 역할 사용: {ex}")
        cur.execute(ddl("BRAND_LIFESTYLE5", COLS, COMMENT, ["BRAND"]))
        load(cur, "BRAND_LIFESTYLE5", COLS, rs)
        cur.execute(f"GRANT SELECT ON TABLE {SCHEMA}.BRAND_LIFESTYLE5 TO ROLE {READ_ROLE}")
        n = cur.execute(f"SELECT COUNT(*) FROM {SCHEMA}.BRAND_LIFESTYLE5").fetchone()[0]
        print(f"{'OK' if n == len(rs) else 'NG'} BRAND_LIFESTYLE5 행 {n} (기대 {len(rs)})")
    finally:
        con.close()


if __name__ == "__main__":
    main()
