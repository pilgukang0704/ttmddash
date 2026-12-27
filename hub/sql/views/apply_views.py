"""ORG_MLB_AX 뷰 생성·검증 (서비스 계정 SVC_ORG_MLB_AX 로 실행).

  venv_py311\\Scripts\\python.exe -X utf8 Total_Merchandising_Dashboard\\hub\\sql\\views\\apply_views.py            # 확인만(실행 안 함)
  venv_py311\\Scripts\\python.exe -X utf8 Total_Merchandising_Dashboard\\hub\\sql\\views\\apply_views.py --apply    # 생성 + 검증

- 접속: hub/sf.py. 계정·역할·키 경로는 Brand_crawling/.env 의 SNOWFLAKE_SVC_* 를 쓴다(ORG_MLB_AX 전용 서비스 계정).
- 소유 역할을 기존 객체와 같게 하려고 S_RW_ORG_MLB_AX 로 전환을 먼저 시도한다.
- 검증: 뷰 행 수 = 원본 조건 행 수 / 읽기 역할 S_R_ORG_MLB_AX SELECT 권한 / 모든 컬럼 설명 존재.
"""
import argparse, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = HERE.parents[1]
F = HUB.parents[1]  # FNF_DATA
ORDER = ["V_BRAND_PRODUCT", "V_TREND_POST", "V_TREND_ITEM", "V_MUSINSA_RANKING", "V_MUSINSA_PRODUCT", "PREP_GTM_CURRENT",
         "V_MLB_DNA", "V_KEY_MEETING_NOTE", "V_LABEL_ALIGNMENT_GAP", "V_LABEL_ALIGNMENT_CHECK", "V_LABEL_RULE", "V_ITEM_CODE_MAP",
         "V_TMALL_PRODUCT_MLB_LABEL", "V_MUSINSA_PRODUCT_MLB_LABEL"]
EXPECT = {  # 뷰 이름: 원본에서 같은 조건으로 센 행 수
    "V_TMALL_PRODUCT_MLB_LABEL": "SELECT COUNT(*) FROM TMALL_PRODUCT_MLB_LABEL",
    "V_MUSINSA_PRODUCT_MLB_LABEL": "SELECT COUNT(*) FROM MUSINSA_PRODUCT_MLB_LABEL",
    "V_BRAND_PRODUCT": "SELECT COUNT(*) FROM BRAND_CATALOG_PRODUCT WHERE IS_PHOTO_REVIEWED AND IS_RELEASED",
    "V_TREND_POST": "SELECT COUNT(*) FROM IG_TREND_POST WHERE IS_LABEL_FINAL AND IS_RELEASED",
    "V_TREND_ITEM": "SELECT COUNT(*) FROM IG_TREND_ITEM i JOIN IG_TREND_POST p ON p.POST_ID = i.POST_ID "
                    "WHERE i.IS_LABEL_FINAL AND i.IS_RELEASED AND p.IS_RELEASED",
    "V_MUSINSA_RANKING": "SELECT COUNT(*) FROM MUSINSA_RANKING",
    "V_MUSINSA_PRODUCT": "SELECT COUNT(*) FROM MUSINSA_PRODUCT",
    "PREP_GTM_CURRENT": "SELECT COUNT(*) FROM (SELECT 1 FROM PREP_GTM QUALIFY DENSE_RANK() OVER (PARTITION BY SOURCE_KEY "
                        "ORDER BY UPLOADED_AT DESC, UPLOAD_ID DESC) = 1)",
    "V_MLB_DNA": "SELECT COUNT(*) FROM MLB_DNA",
    "V_KEY_MEETING_NOTE": "SELECT COUNT(*) FROM KEY_MEETING_NOTE",
    # 손으로 쓴 감시 뷰(12/7): 같은 조건을 소스 뷰에서 다시 센다
    "V_LABEL_ALIGNMENT_GAP": "SELECT (SELECT COUNT(*) FROM (SELECT DISTINCT s.SRC, s.ITEM_CODE, s.K FROM ("
                             "SELECT 'B' SRC, ITEM_CODE, DESIGN_TYPE_KEY K FROM V_BRAND_PRODUCT UNION ALL "
                             "SELECT 'T', ITEM_CODE, DESIGN_TYPE_KEY FROM V_TREND_ITEM UNION ALL "
                             "SELECT 'X', ITEM_CODE, DESIGN_TYPE_KEY FROM V_XHS_TREND_ITEM UNION ALL "
                             "SELECT 'M', COALESCE(VLM_ITEM_CODE, ITEM_CODE), VLM_DESIGN_TYPE_KEY FROM MUSINSA_PRODUCT WHERE VLM_IS_RELEASED) s "
                             "LEFT JOIN LABEL_MAP m ON m.ITEM_CODE = s.ITEM_CODE AND m.TERM_KEY = s.K "
                             "LEFT JOIN ONTOLOGY_TERM t ON t.TERM_KEY = s.K "   # 12/24 폐기 용어·허용 밖 아이템
                             "WHERE s.K IS NOT NULL AND (m.TERM_KEY IS NULL OR t.IS_RETIRED OR (ARRAY_SIZE(t.ALLOWED_ITEM_KEYS) > 0 "
                             "AND NOT ARRAY_CONTAINS(s.ITEM_CODE::VARIANT, t.ALLOWED_ITEM_KEYS))))) "
                             "+ (SELECT COUNT(*) FROM (SELECT DISTINCT a.SRC, v.VALUE:term_key::VARCHAR K FROM ("   # 12/24 속성 축
                             "SELECT 'B' SRC, ATTRIBUTES A FROM V_BRAND_PRODUCT UNION ALL SELECT 'T', ATTRIBUTES FROM V_TREND_ITEM "
                             "UNION ALL SELECT 'X', ATTRIBUTES FROM V_XHS_TREND_ITEM UNION ALL "
                             "SELECT 'M', VLM_ATTRIBUTES FROM MUSINSA_PRODUCT WHERE VLM_IS_RELEASED) a, "
                             "LATERAL FLATTEN(INPUT => a.A) x, LATERAL FLATTEN(INPUT => x.VALUE) v) k "
                             "WHERE k.K IS NOT NULL AND NOT EXISTS (SELECT 1 FROM ONTOLOGY_TERM t WHERE t.TERM_KEY = k.K AND NOT COALESCE(t.IS_RETIRED, FALSE))) "
                             "+ (SELECT COUNT(DISTINCT LIFESTYLE, BRAND) FROM V_BRAND_PRODUCT b "   # 12/7 라이프스타일 대응 없음 행
                             "WHERE NOT EXISTS (SELECT 1 FROM BRAND_LIFESTYLE5 l WHERE l.BRAND = b.BRAND AND l.LIFESTYLE5 IS NOT NULL)) "
                             "+ (SELECT COUNT(*) FROM (SELECT DISTINCT s.SRC, s.ITEM_CODE FROM ("   # 12/9 사내 아이템 대응 없음 행
                             "SELECT 'B' SRC, ITEM_CODE FROM V_BRAND_PRODUCT UNION ALL SELECT 'T', ITEM_CODE FROM V_TREND_ITEM "
                             "UNION ALL SELECT 'X', ITEM_CODE FROM V_XHS_TREND_ITEM "
                             "UNION ALL SELECT 'M', IFF(VLM_IS_RELEASED, COALESCE(VLM_ITEM_CODE, ITEM_CODE), ITEM_CODE) FROM MUSINSA_PRODUCT) s WHERE s.ITEM_CODE IS NOT NULL AND s.ITEM_CODE <> 'UNMAPPED' "
                             "AND NOT EXISTS (SELECT 1 FROM ITEM_CODE_XWALK x WHERE x.ITEM_CODE = s.ITEM_CODE)))",
    # 12/27 규칙 점검 뷰: 같은 조합이 두 번 나오지 않는지 센다
    "V_LABEL_ALIGNMENT_CHECK": "SELECT COUNT(*) FROM (SELECT DISTINCT SOURCE, ITEM_CODE, DESIGN_TYPE_KEY, GAP_TYPE FROM V_LABEL_ALIGNMENT_CHECK)",
    # 12/9 라벨링 방법·사내 아이템 대응(손으로 쓴 뷰)
    "V_LABEL_RULE": "SELECT SUM(GREATEST(COALESCE(ARRAY_SIZE(TERMS), 0), 1)) FROM LABEL_RULE",
    "V_ITEM_CODE_MAP": "SELECT COUNT(*) FROM ITEM_CODE_XWALK x LEFT JOIN (SELECT DISTINCT BRD_CD, ITEM FROM FNF.PRCS.DB_PRDT) b "
                       "ON x.CODE_SYSTEM = 'ITEM' AND b.ITEM = x.ITEM LEFT JOIN (SELECT DISTINCT BRD_CD, TYPE1 FROM FNF.PRCS.DB_PRDT "
                       "WHERE PARENT_PRDT_KIND_CD = 'A' AND TYPE1 IS NOT NULL) t ON x.CODE_SYSTEM = 'TYPE1' AND t.TYPE1 = x.TYPE1",
}


def use_org_account():
    env = F / "Brand_crawling/.env"
    vals = {}
    for line in env.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip("'\"")
    os.environ.setdefault("TMD_SF_USER", vals["SNOWFLAKE_SVC_USER"])
    os.environ.setdefault("TMD_SF_ROLE", vals["SNOWFLAKE_SVC_ROLE"])
    os.environ.setdefault("TMD_SF_P8_PATH", vals["SNOWFLAKE_SVC_P8_PATH"])


def statements(view):
    text = (HERE / f"{view}.sql").read_text(encoding="utf-8")
    return [s.strip() for s in text.split(";\n") if s.strip() and not all(l.startswith("--") for l in s.strip().splitlines())]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--only", nargs="*", default=ORDER)
    a = ap.parse_args()

    use_org_account()
    sys.path.insert(0, str(HUB))
    import sf
    con = sf.connect()
    cur = con.cursor()
    try:
        try:
            cur.execute("USE ROLE S_RW_ORG_MLB_AX")
        except Exception as ex:
            print(f"! S_RW_ORG_MLB_AX 전환 실패, 기본 역할 사용: {ex}")
        print("접속:", cur.execute("SELECT CURRENT_USER(), CURRENT_ROLE()").fetchone())
        if not a.apply:
            for v in a.only:
                print(f"- {v}: 문장 {len(statements(v))}개 (실행 안 함, --apply 로 실행)")
            return
        ok = True
        for v in a.only:
            for s in statements(v):
                cur.execute(s)
            n_view = cur.execute(f"SELECT COUNT(*) FROM {v}").fetchone()[0]
            n_src = cur.execute(EXPECT[v]).fetchone()[0]
            miss = cur.execute("SELECT COUNT_IF(COMMENT IS NULL OR COMMENT = ''), COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS "
                               "WHERE TABLE_SCHEMA = 'ORG_MLB_AX' AND TABLE_NAME = %s", (v,)).fetchone()
            grants = cur.execute(f"SHOW GRANTS ON VIEW {v}").fetchall()
            read_ok = any(g[1] == "SELECT" and g[5] == "S_R_ORG_MLB_AX" for g in grants)
            owner = next((g[5] for g in grants if g[1] == "OWNERSHIP"), "?")
            good = n_view == n_src and miss[0] == 0 and read_ok
            ok &= good
            print(f"{'OK ' if good else 'NG '} {v:<20} 행 {n_view:>7,} (원본 조건 {n_src:,}) · 설명 없는 컬럼 {miss[0]}/{miss[1]} "
                  f"· 읽기권한 {'있음' if read_ok else '없음'} · 소유 {owner}")
        print("완료" if ok else "확인 필요 항목 있음")
    finally:
        con.close()


if __name__ == "__main__":
    main()
