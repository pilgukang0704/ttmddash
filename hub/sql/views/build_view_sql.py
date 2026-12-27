"""ORG_MLB_AX 사업부 공개용 뷰 SQL 생성기.

- 원본 테이블의 컬럼 설명(_base_comments.json, INFORMATION_SCHEMA 에서 받은 값)을 그대로 뷰 컬럼 설명으로 옮긴다.
- 뷰에서 새로 만든 컬럼·뜻을 보탠 컬럼만 여기서 설명을 직접 쓴다.
- 결과: 같은 폴더의 <뷰이름>.sql (뷰 1개 = 파일 1개). 실행은 apply_views.py.

  python -X utf8 hub/sql/views/build_view_sql.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / "_base_comments.json").read_text(encoding="utf-8"))
SCHEMA = "FNF.ORG_MLB_AX"
READ_ROLE = "S_R_ORG_MLB_AX"


def q(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"


def col(name, expr=None, comment=None, src=None, extra=None):
    """name: 뷰 컬럼명 / expr: SELECT 식 / src: (원본테이블, 원본컬럼) 설명을 가져올 곳 / extra: 원본 설명 뒤에 덧붙일 말"""
    return dict(name=name, expr=expr, comment=comment, src=src, extra=extra)


def build(view, table, alias, cols, comment, frm, where=None, qualify=None, header=None):
    lines = []
    for c in cols:
        src_t, src_c = c["src"] or (table, c["name"])
        base = (BASE.get(src_t, {}).get(src_c) or {}).get("comment")
        text = c["comment"] or base
        if not text:
            raise SystemExit(f"{view}.{c['name']}: 설명 없음")
        if c["extra"]:
            text = f"{text}. {c['extra']}"
        c["text"] = text
        c["expr"] = c["expr"] or f"{alias}.{c['name']}"
    w = max(len(c["name"]) for c in cols)
    plain = lambda c: c["expr"].split(".", 1)[-1] == c["name"] and c["expr"].count(".") == 1
    ew = max([len(c["expr"]) for c in cols if not plain(c) and len(c["expr"]) <= 40] or [0])
    col_list = ",\n".join(f"    {c['name']:<{w}}  COMMENT {q(c['text'])}" for c in cols)
    sel = []
    for c in cols:
        if plain(c):
            sel.append(f"    {c['expr']}")
        else:
            sel.append(f"    {c['expr']:<{ew}}  AS {c['name']}")
    body = ",\n".join(sel)
    sql = [
        f"-- {view}: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.",
        f"CREATE OR REPLACE VIEW {SCHEMA}.{view} (",
        col_list,
        ")",
        "COPY GRANTS",
        f"COMMENT = {q(comment)}",
        "AS",
        "/*",
        *[f"  {h}" for h in (header or [])],
        "*/",
        "SELECT",
        body,
        frm,
    ]
    if where:
        sql.append(where)
    if qualify:
        sql.append(qualify)
    sql[-1] += ";"
    sql += ["", f"GRANT SELECT ON VIEW {SCHEMA}.{view} TO ROLE {READ_ROLE};", ""]
    (HERE / f"{view}.sql").write_text("\n".join(sql), encoding="utf-8")
    print(f"{view}.sql  ({len(cols)} cols)")


def same(table, names, **extras):
    return [col(n, src=(table, n), extra=extras.get(n)) for n in names]


ATTR_AXES = ["COLOR", "MATERIAL", "FIT", "SILHOUETTE", "GARMENT_LENGTH", "NECKLINE", "COLLAR_TYPE",
             "SLEEVE_LENGTH", "PATTERN", "TOE_SHAPE", "HEEL_TYPE", "BAG_CARRY_STYLE"]

# 공통 라벨 묶음(LABEL_MAP, hub/labels/load_label_tables.py 로 적재). (ITEM_CODE, TERM_KEY) 가 키라 조인해도 행이 늘지 않는다.
LM = "LABEL_MAP"
GROUP_NOTE = ("허브 비교용 묶음(LABEL_MAP v1). 소스 간 비교·집계는 이 묶음 수준으로 한다(세부 Design Type 은 재판정 일치율이 낮아 참고용). "
              "묶음표가 아직 없는 아이템은 NULL(v1 은 DJ 만)")


def group_cols(alias="lm", gate=None):
    wrap = (lambda e: f"IFF({gate}, {e}, NULL)") if gate else (lambda e: e)
    return [col("DESIGN_GROUP_KEY", wrap(f"{alias}.GROUP_KEY"), comment=f"비교용 묶음 키(예: dj.padded_jacket, outer.padded_jacket — 접두어는 묶음표 버전, 같은 DESIGN_GROUP 이름끼리 비교). {GROUP_NOTE}"),
            col("DESIGN_GROUP", wrap(f"{alias}.GROUP_LABEL_KO"), comment=f"비교용 묶음 한글명(패딩 재킷·롱패딩·파카·야상·코트형·재킷형·기타). {GROUP_NOTE}")]


def group_join(alias, key_col, item_expr=None):
    # 무신사는 VLM이 다른 아이템으로 재배정한 상품(예: PD 안 패딩 조끼 -> DV)을 그 아이템 묶음표로 붙인다.
    item_expr = item_expr or f"{alias}.ITEM_CODE"
    return f"\nLEFT JOIN {SCHEMA}.{LM} AS lm\n  ON lm.ITEM_CODE = {item_expr}\n AND lm.TERM_KEY = {alias}.{key_col}"

# ── 1. 브랜드 크롤링 ─────────────────────────────────────
T = "BRAND_CATALOG_PRODUCT"
# 12/7 BRAND_RESPONSE_3 2절: 가격 숫자 열. 채움률(원본 BRAND_CATALOG_PRODUCT 기준) 전체 96.3%, 낮은 브랜드 Chanel 17.8%·Aritzia 36.5%·Beneunder 84.5%.
BRAND_PRICE_VALUE = ("PRICE_TEXT 에서 파싱한 해당 통화의 표시 판매가(숫자). 범위·옵션별 가격·가격 미표시·해석 불가 형식은 NULL. "
                     "통화가 섞여 있으니 PRICE_CURRENCY 별로 집계. 채움률이 낮은 브랜드: Chanel 17.8%·Aritzia 36.5%·Beneunder 84.5%"
                     "(원천에 가격이 없거나 범위 가격, 이 브랜드 가격 비교는 주의). 파싱 규칙: Brand_crawling/data/rules/brand_price_parsing.json")
BRAND_PRICE_CURRENCY = "PRICE_VALUE 의 ISO 4217 통화 코드(KRW·USD 등). PRICE_VALUE 가 NULL 이면 NULL"
# 12/7 BRAND_RESPONSE_3 1-2절: 볼캡 구조 판별. 사진으로 구조형(앞판 보강)이 확인된 상품은 0개라 STRUCTURED 품목 코드는 '구조 모름'으로 읽는다.
_NOTES = "ARRAY_TO_STRING(b.UNCERTAINTY_NOTES, ' ')"
BALLCAP_STRUCTURE_SQL = "\n         ".join([
    "CASE WHEN COALESCE(b.ITEM_CODE, '') NOT IN ('STRUCTURED BALLCAP', 'UNSTRUCTURED BALLCAP') THEN NULL",
    f"WHEN b.ITEM_CODE = 'UNSTRUCTURED BALLCAP' AND NOT COALESCE({_NOTES} ILIKE '%front_panel_support%', FALSE) THEN 'UNSTRUCTURED_CONFIRMED'",
    f"WHEN {_NOTES} ILIKE '%TEXT_HINT: crown_structure=unstructured%' THEN 'TEXT_HINT_UNSTRUCTURED'",
    f"WHEN {_NOTES} ILIKE '%TEXT_HINT: crown_structure=structured%' THEN 'TEXT_HINT_STRUCTURED'",
    "ELSE 'UNKNOWN' END"])
BALLCAP_STRUCTURE_NOTE = (
    "볼캡 구조 판별(Brand 판정 규칙 2026-12-07). 값: UNSTRUCTURED_CONFIRMED(UNSTRUCTURED BALLCAP 이고 UNCERTAINTY_NOTES 에 "
    "NOT_VISIBLE: front_panel_support 표시 없음 — 사진으로 부드러운 크라운 확인) / TEXT_HINT_UNSTRUCTURED·TEXT_HINT_STRUCTURED"
    "(사진으로는 모르나 상품명·설명 글자에 구조 표현이 있음, 참고 신호) / UNKNOWN(구조 모름: 판정 불가 표시가 있거나 STRUCTURED BALLCAP — "
    "사진으로 구조형이 확인된 경쟁사 볼캡은 0개라 STRUCTURED 는 '부드러움이 확인되지 않은 볼캡'으로 읽는다) / NULL(볼캡 아님). "
    "구조형 확인 값은 없다. MLB 언스트럭쳐 볼캡과 비교할 때는 UNSTRUCTURED_CONFIRMED ÷ 전체 볼캡을 하한으로 쓴다")
build(
    "V_BRAND_PRODUCT", T, "b",
    same(T, ["PRODUCT_ID", "BRAND", "LIFESTYLE"])
    + [col("LIFESTYLE5", "bl.LIFESTYLE5",
           comment="허브 5분류(Wellness·Oldmoney·Street·Outdoor·Sportive). BRAND_LIFESTYLE5(Brand 그룹 → 5분류 대응표, 사용자 결정 2026-12-07)에서 브랜드로 붙임. "
                   "TMD_HUB_SIGNAL.LIFESTYLE5·27F 기획 라이프스타일과 조인할 때 이 열을 쓴다. 대응 없는 그룹이면 NULL(V_LABEL_ALIGNMENT_GAP 에 표시). LIFESTYLE 은 Brand 화면 표기 그대로")]
    + same(T, ["GENDER_SCOPE", "CATALOG_SEASON"])
    + [col("CATALOG_PRESENCE", src=(T, "CATALOG_PRESENCE"),
           extra="값: current_new(이번 공식 목록 신규) / current_carryover(이번 공식 목록 이월) / existing_unconfirmed(기존 기준본에 있으나 이번 공식 목록에서 아직 미확인)")]
    + same(T, ["PRODUCT_NAME", "PRODUCT_NAME_KO", "PRICE_TEXT"])
    + [col("PRICE_VALUE", src=(T, "PRICE_VALUE"), comment=BRAND_PRICE_VALUE),
       col("PRICE_CURRENCY", src=(T, "PRICE_CURRENCY"), comment=BRAND_PRICE_CURRENCY)]
    + same(T, ["PRODUCT_URL", "IMAGE_URL", "MEDIA_URL"])
    + [col("MEDIA_KIND", src=(T, "MEDIA_KIND"),
           comment=("MEDIA_URL 사본의 출처. 값: original(공식 사이트 응답 원본의 사본) / review_rendition(Brand 가 라벨 판정에 쓴 저장 사진, "
                    "일부 Dior·LV 는 양옆 검은 여백이 보임 — 화면에 '판정용 사진' 표시용) / NULL(사본 없음). "
                    "원본으로 바꿀 때는 새 주소에 올리고 MEDIA_URL 만 바뀌며, 한번 공개한 주소는 지우지 않음(Brand 2026-12-07)"))]
    # 12/8 BRAND_RESPONSE_6 1절: 스타일 묶음 열. 허브 결정 = 두 열 다 노출, 행은 그대로(사본 행도 남김), 값은 원본 그대로.
    + [col("STYLE_GROUP_ID", src=(T, "STYLE_GROUP_ID"),
           extra=("Brand 2026-12-08 추가. 스타일 수는 COUNT(DISTINCT STYLE_GROUP_ID) 로 센다 — "
                  "이 뷰에 값이 빈 행은 0개다(12/11 확인). 성별을 나눠 볼 때는 행(PRODUCT_ID)으로 센다")),
       col("DUPLICATE_LISTING_OF", src=(T, "DUPLICATE_LISTING_OF"),
           extra=("값은 본 상품의 PRODUCT_URL(PRODUCT_ID 아님) — 본 상품과 조인은 PRODUCT_URL 로 한다. "
                  "12/8 Beneunder (AFF-Sale) 15행, 본 상품은 모두 이 뷰에 있고 STYLE_GROUP_ID 도 같다. "
                  "상품 수·비중을 셀 때는 DUPLICATE_LISTING_OF IS NULL 인 행만 쓴다"))]
    + same(T, ["PARENT_KIND", "ITEM_GROUP", "ITEM_CODE", "ITEM_LABEL",
               "DESIGN_FAMILY", "DESIGN_TYPE", "DESIGN_TYPE_LABEL", "DESIGN_TYPE_KEY", "DESIGN_CONFIDENCE"])
    + group_cols()
    + same(T, ATTR_AXES + ["BAG_STRUCTURE", "ATTRIBUTES", "VISIBLE_EVIDENCE", "UNCERTAINTY_NOTES"])
    + [col("BALLCAP_STRUCTURE", BALLCAP_STRUCTURE_SQL, comment=BALLCAP_STRUCTURE_NOTE)]
    + [col("ROUND_OBSERVATION", src=(T, "ROUND_OBSERVATION"),
           extra="값: observed_live(이번 라운드 공식 목록·상세에서 확인) / not_observed(목록 범위가 불완전해 확인 못 함, 이전 값 유지) / blocked(사이트 접근 차단) / dead(상품 페이지 없음)")]
    + same(T, ["OBSERVED_ROUND", "FIRST_SEEN_AT", "LAST_SEEN_AT", "LOADED_AT"]),
    comment=("[용도] 경쟁·참고 브랜드 공식 온라인 카탈로그 상품을 MLB 아이템·디자인 타입·속성으로 분류한 분석용 목록. "
             "[1행 =] 브랜드 공식 상품 URL 1개(PRODUCT_ID). "
             "[포함 조건] 공식 사진으로 직접 검수 완료(IS_PHOTO_REVIEWED) + 현재 운영 중(IS_RELEASED)인 상품만. 미검수·이탈 상품은 원본에만 있음. "
             "[조인 키] ITEM_CODE·ITEM_GROUP·DESIGN_TYPE_KEY 는 V_TREND_ITEM·V_MUSINSA_* 와 같은 체계. "
             "[주의] 속성 컬럼(COLOR 등)은 신뢰도 0.65 이상 대표값 1개, 전체 후보는 ATTRIBUTES(JSON). 가격 숫자는 PRICE_VALUE(통화 PRICE_CURRENCY 가 KRW·USD 로 섞여 있어 통화별로만 집계, Chanel·Beneunder 는 비어 있는 행 많음). "
             "볼캡 구조 비교는 BALLCAP_STRUCTURE(구조형은 사진으로 확인 불가, 비구조형 확인 수만 확정). "
             "[갱신] 브랜드 크롤링 에이전트 동기화 때마다(MERGE). [원본] FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT"),
    frm=f"FROM {SCHEMA}.{T} AS b" + group_join("b", "DESIGN_TYPE_KEY") + f"\nLEFT JOIN {SCHEMA}.BRAND_LIFESTYLE5 AS bl\n  ON bl.BRAND = b.BRAND",
    where="WHERE b.IS_PHOTO_REVIEWED\n  AND b.IS_RELEASED",
    header=["브랜드 크롤링 에이전트(Brand_crawling) 결과 중 분석에 써도 되는 상품만.",
            "뺀 컬럼: 이미지 해시·S3 키·릴리스 폴더·온톨로지 해시·SYNC_ID·LABEL_METHOD(내부 추적용)."],
)

# ── 2. 트렌드 게시물 ─────────────────────────────────────
T = "IG_TREND_POST"
build(
    "V_TREND_POST", T, "p",
    same(T, ["POST_ID", "USERNAME", "ACCOUNT_NAME", "ACCOUNT_FOLLOWERS", "PERMALINK", "MEDIA_TYPE", "MEDIA_PRODUCT_TYPE",
             "PUBLISHED_AT_KST", "PUBLISHED_DATE", "ISO_YEAR", "ISO_WEEK", "WEEK_START", "CAPTION",
             "LIKE_COUNT", "COMMENTS_COUNT", "VIEW_COUNT", "ENGAGEMENT_TOTAL", "ENGAGEMENT_RATE",
             "FOLLOWERS_AT_COLLECTION", "METRICS_OBSERVED_AT", "METRICS_HISTORY",
             "ASSET_COUNT_TOTAL", "ASSET_COUNT_LABELED", "ASSET_COUNT_SKIPPED", "ASSET_COUNT_FASHION",
             "COVER_MEDIA_URL", "ASSETS", "ITEM_CODES", "DESIGN_TYPES", "LOADED_AT"]),
    comment=("[용도] 트렌드 대시보드가 모니터링하는 인스타그램 계정의 게시물과 반응 수치. "
             "[1행 =] 게시물 1개(POST_ID). "
             "[포함 조건] 모든 이미지 라벨이 확정(IS_LABEL_FINAL)되고 공개 대시보드에 포함(IS_RELEASED)된 게시물만. "
             "[조인 키] POST_ID → V_TREND_ITEM.POST_ID / ISO_YEAR·ISO_WEEK → V_MUSINSA_RANKING(주간). "
             "[주의] 반응 합계(좋아요·댓글)는 이 뷰에서 SUM 한다. LIKE_COUNT 등은 METRICS_OBSERVED_AT 시점 최신값. "
             "[갱신] 트렌드 에이전트 동기화 때마다(MERGE, 빠진 게시물은 삭제). [원본] FNF.ORG_MLB_AX.IG_TREND_POST"),
    frm=f"FROM {SCHEMA}.{T} AS p",
    where="WHERE p.IS_LABEL_FINAL\n  AND p.IS_RELEASED",
    header=["트렌드 대시보드(Trend_dashboard) 게시물 중 라벨 확정·공개분만.",
            "뺀 컬럼: LABEL_STAGE·IS_LABEL_FINAL·IS_RELEASED(조건으로 고정)·SYNC_ID."],
)

# ── 3. 트렌드 아이템 ─────────────────────────────────────
T, P = "IG_TREND_ITEM", "IG_TREND_POST"
POST_NOTE = "게시물 단위 값이라 같은 게시물의 아이템 행마다 반복됨. 아이템 행을 그대로 SUM 하면 중복 합산되므로 POST_ID 로 중복 제거 후 합산하거나 V_TREND_POST 사용"
build(
    "V_TREND_ITEM", T, "i",
    same(T, ["ITEM_ID", "POST_ID", "ASSET_ID", "ASSET_INDEX", "USERNAME"])
    + [col("ACCOUNT_NAME", "p.ACCOUNT_NAME", src=(P, "ACCOUNT_NAME")),
       col("ACCOUNT_FOLLOWERS", "p.ACCOUNT_FOLLOWERS", src=(P, "ACCOUNT_FOLLOWERS"))]
    + same(T, ["PUBLISHED_DATE", "ISO_YEAR", "ISO_WEEK", "WEEK_START", "PERMALINK", "MEDIA_URL",
               "PRESENTATION_CONTEXT", "SUBJECT_REF", "REGION_HINT", "PHYSICAL_ITEM_REF",
               "PARENT_KIND", "ITEM_GROUP", "ITEM_CODE", "ITEM_LABEL", "IS_CORE", "BASE_ITEM_CODE", "BASE_ITEM_CONFIDENCE",
               "DESIGN_FAMILY", "DESIGN_TYPE", "DESIGN_TYPE_LABEL", "DESIGN_TYPE_KEY", "DESIGN_CONFIDENCE",
               "IS_DESIGN_TREND_ELIGIBLE", "IS_NOT_VISIBLE"])
    + group_cols()
    + same(T, ATTR_AXES + ["ATTRIBUTES", "VISIBLE_EVIDENCE", "UNCERTAINTY_NOTES"])
    + [col("POST_LIKE_COUNT", "p.LIKE_COUNT", src=(P, "LIKE_COUNT"), extra=POST_NOTE),
       col("POST_COMMENTS_COUNT", "p.COMMENTS_COUNT", src=(P, "COMMENTS_COUNT"), extra=POST_NOTE),
       col("POST_ENGAGEMENT_TOTAL", "p.ENGAGEMENT_TOTAL", src=(P, "ENGAGEMENT_TOTAL"), extra=POST_NOTE),
       col("POST_ENGAGEMENT_RATE", "p.ENGAGEMENT_RATE", src=(P, "ENGAGEMENT_RATE"), extra="게시물 단위 값(아이템 행마다 반복)")]
    + same(T, ["LOADED_AT"]),
    comment=("[용도] 인스타그램 게시물 이미지 속 패션 아이템 단위 라벨(아이템·디자인 타입·색·소재 등) + 계정·게시물 반응을 붙인 트렌드 분석용 뷰. "
             "[1행 =] 이미지 속 물리 아이템 1개(ITEM_ID). 신발 한 켤레는 2행일 수 있음(PHYSICAL_ITEM_REF). "
             "[포함 조건] 라벨 확정(IS_LABEL_FINAL) + 공개 릴리스 포함(IS_RELEASED) 아이템만. "
             "[집계 규칙] 트렌드 수 = COUNT(DISTINCT POST_ID) (캐러셀·신발 중복 제거). 디자인 트렌드는 IS_DESIGN_TREND_ELIGIBLE = TRUE 만. POST_* 반응 컬럼은 행마다 반복되므로 그대로 SUM 금지. "
             "[조인 키] POST_ID → V_TREND_POST / ITEM_CODE·ITEM_GROUP·DESIGN_TYPE_KEY → V_BRAND_PRODUCT·V_MUSINSA_* / ISO_YEAR·ISO_WEEK → V_MUSINSA_RANKING. "
             "[갱신] 트렌드 에이전트 동기화 때마다. [원본] FNF.ORG_MLB_AX.IG_TREND_ITEM + IG_TREND_POST"),
    frm=f"FROM {SCHEMA}.{T} AS i\nJOIN {SCHEMA}.{P} AS p\n  ON p.POST_ID = i.POST_ID" + group_join("i", "DESIGN_TYPE_KEY"),
    where="WHERE i.IS_LABEL_FINAL\n  AND i.IS_RELEASED\n  AND p.IS_RELEASED",
    header=["트렌드 대시보드 아이템 라벨에 게시물 계정·반응을 미리 붙임(사업부가 조인 없이 바로 사용).",
            "뺀 컬럼: SEPARATION_EVIDENCE·ONTOLOGY_ID·ROUTE_SET_ID·SYNC_ID·IS_LABEL_FINAL·IS_RELEASED(내부 추적·조건 고정)."],
)

# ── 4. 무신사 랭킹 ───────────────────────────────────────
T, MP = "MUSINSA_RANKING", "MUSINSA_PRODUCT"
build(
    "V_MUSINSA_RANKING", T, "r",
    same(T, ["PERIOD_TYPE", "PERIOD", "PERIOD_DATE", "ISO_YEAR", "ISO_WEEK", "GF"])
    + [col("GF_NAME", "CASE r.GF WHEN 'A' THEN '전체' WHEN 'M' THEN '남성' WHEN 'F' THEN '여성' END",
           comment="성별 구분 한글명(GF: A=전체, M=남성, F=여성). 전체(A) 순위는 남성·여성을 합친 별도 순위라 A·M·F 를 함께 더하지 말 것")]
    + same(T, ["CATEGORY_CODE", "CATEGORY_TITLE", "PARENT_CATEGORY_CODE", "PARENT_CATEGORY_TITLE"])
    + [col("CATEGORY_LEVEL", "IFF(LENGTH(r.CATEGORY_CODE) = 3, '대분류', '소분류')",
           comment="카테고리 단계(CATEGORY_CODE 3자리=대분류, 6자리=소분류). 같은 상품이 대분류·소분류 순위에 모두 나올 수 있으므로 집계 시 한 단계만 고를 것")]
    + same(T, ["RANK", "GOODS_NO", "GOODS_NAME", "BRAND", "BRAND_NAME", "IS_MLB", "MLB_PRDT_CD",
               "ITEM_GROUP", "ITEM_CODE", "ITEM_NAME", "ITEM_RANK",
               "NORMAL_PRICE", "PRICE", "COUPON_PRICE", "FINAL_PRICE", "SALE_RATE", "FINAL_DISCOUNT",
               "REVIEW_COUNT", "REVIEW_SCORE", "IS_SOLD_OUT", "PRICE_OBSERVED_AT", "IMAGE_URL"])
    + [col("STYLE_NO", "mp.STYLE_NO", src=(MP, "STYLE_NO")),
       col("SEASON_YEAR", "mp.SEASON_YEAR", src=(MP, "SEASON_YEAR"), extra="상품 최신 상세 기준(MUSINSA_PRODUCT)"),
       col("SEASON", "mp.SEASON", src=(MP, "SEASON"), extra="상품 최신 상세 기준(MUSINSA_PRODUCT)")]
    + same(T, ["BADGES", "CLASSIFICATION_VERSION", "CRAWLED_AT", "LOADED_AT"]),
    comment=("[용도] 무신사 주간·월간 랭킹 TOP20(카테고리·성별·기간별 원래 순위)에 같은 기간 가격과 MLB 아이템 분류를 붙인 시장 랭킹 분석용 뷰. "
             "[1행 =] 기간(PERIOD_TYPE·PERIOD) × 성별(GF) × 카테고리(CATEGORY_CODE) × 순위(RANK) 1칸. "
             "[포함 조건] 원본 전체(필터 없음). 대시보드 아이템 TOP20 만 보려면 ITEM_RANK IS NOT NULL. MLB 상품만은 IS_MLB = TRUE. "
             "[주의] 주간 PERIOD 는 무신사 기준 목요일. 대분류·소분류(CATEGORY_LEVEL)와 전체·남·녀(GF) 순위가 겹치므로 상품 수를 셀 때 한 조합만 고르거나 COUNT(DISTINCT GOODS_NO). "
             "[조인 키] GOODS_NO → V_MUSINSA_PRODUCT / MLB_PRDT_CD → 사내 PRDT_CD / ITEM_CODE → V_TREND_ITEM·V_BRAND_PRODUCT / ISO_YEAR·ISO_WEEK → V_TREND_*. "
             "[갱신] 무신사 랭킹 에이전트 주간 실행(MERGE, 기간별 누적). [원본] FNF.ORG_MLB_AX.MUSINSA_RANKING + MUSINSA_PRODUCT"),
    frm=f"FROM {SCHEMA}.{T} AS r\nLEFT JOIN {SCHEMA}.{MP} AS mp\n  ON mp.GOODS_NO = r.GOODS_NO",
    header=["무신사 랭킹 에이전트(Musinsa_rank) 랭킹 + 상품 품번·시즌.",
            "뺀 컬럼: CONTENT(무신사 기획 콘텐츠 원본 JSON). 필요하면 원본 MUSINSA_RANKING 사용."],
)

# ── 5. 무신사 상품 ───────────────────────────────────────
T = "MUSINSA_PRODUCT"
build(
    "V_MUSINSA_PRODUCT", T, "p",
    same(T, ["GOODS_NO", "GOODS_NM", "GOODS_NM_ENG", "STYLE_NO", "BRAND", "BRAND_NAME", "BRAND_NAME_ENG",
             "IS_MLB", "MLB_PRDT_CD", "MLB_STYLE_ITEM", "ITEM_GROUP", "ITEM_CODE", "ITEM_NAME", "ITEM_BASIS",
             "CAP_TYPE", "CAP_BASIS", "CAP_SERIES", "GENDERS", "SEASON_YEAR", "SEASON",
             "CAT1_CODE", "CAT1_TITLE", "CAT2_CODE", "CAT2_TITLE", "BASE_CATEGORY_PATH", "MATERIAL_TEXT"])
    + [col("NORMAL_PRICE", "p.PRICE:normalPrice::NUMBER", comment="정상가(원). 상세 수집 시점(FETCHED_AT) 값, PRICE JSON 의 normalPrice"),
       col("SALE_PRICE", "p.PRICE:salePrice::NUMBER", comment="판매가(원). 상세 수집 시점 값, PRICE JSON 의 salePrice"),
       col("COUPON_PRICE", "p.PRICE:couponPrice::NUMBER", comment="쿠폰 적용가(원). 상세 수집 시점 값, PRICE JSON 의 couponPrice"),
       col("FINAL_PRICE", "p.PRICE:finalPrice::NUMBER", comment="최종가(원). 상세 수집 시점 값, PRICE JSON 의 finalPrice"),
       col("FINAL_DISCOUNT_RATE", "p.PRICE:finalDiscount::NUMBER", comment="최종 할인율(%). 상세 수집 시점 값, PRICE JSON 의 finalDiscount. 기간별 가격은 V_MUSINSA_RANKING")]
    + same(T, ["REVIEW_TOTAL", "REVIEW_SCORE", "SNAP_TOTAL", "PHOTO_TOTAL", "THUMBNAIL_URL", "IMAGES", "LABELS", "MATERIAL",
               "FIRST_RANKED_DATE", "LAST_RANKED_DATE", "BEST_RANK", "RANKED_PERIODS", "RANKING_RECORD",
               "FETCHED_AT", "LOADED_AT"])
    + [col("VLM_IS_RELEASED", "COALESCE(p.VLM_IS_RELEASED, FALSE)",
           comment="사진 판정 라벨 공개 여부. TRUE 인 행만 VLM_* 라벨 값이 보이고, FALSE(미판정·판정 보류·독립 재판정 관문 전)는 VLM_* 가 NULL. "
                   "라벨 집계는 WHERE VLM_IS_RELEASED 로 거른다")]
    + group_cols(gate="p.VLM_IS_RELEASED")
    + [col(f"VLM_{n}", f"IFF(p.VLM_IS_RELEASED, p.VLM_{n}, NULL)", comment=f"{d}. 공개 행만 값, 나머지 NULL")
       for n, d in [
           ("DESIGN_FAMILY", "사진 판정 Design Type 구조 계열(jacket·coat 등). V_BRAND_PRODUCT.DESIGN_FAMILY 와 같은 체계"),
           ("DESIGN_TYPE", "사진 판정 Design Type 이름(키의 마지막 토큰). V_BRAND_PRODUCT.DESIGN_TYPE 과 같은 체계, 세부 용어라 비교·집계는 DESIGN_GROUP 권장"),
           ("DESIGN_TYPE_LABEL", "사진 판정 Design Type 영문 표시명"),
           ("DESIGN_TYPE_KEY", "사진 판정 Design Type 전체 키. V_TREND_ITEM·V_BRAND_PRODUCT.DESIGN_TYPE_KEY, ONTOLOGY_TERM.TERM_KEY 와 조인"),
           ("DESIGN_CONFIDENCE", "Design Type 판정 확신도(0.60~1.00)"),
           ("COLOR", "대표 사진 색 계열 대표값(신뢰도 0.65 이상). 다색 상품은 대표 사진 한 장의 색만"),
           ("MATERIAL", "사진에 보이는 겉감 외관 대표값(혼용률·충전재 아님). 원본 MATERIAL(무신사 핏 체크박스)과 다른 컬럼"),
           ("FIT", "착용 사진 기준 핏 대표값. 보통 핏 용어가 기준표에 없어 relaxed 또는 NULL 뿐이라 핏 비교에는 부적합"),
           ("SILHOUETTE", "실루엣 대표값"),
           ("GARMENT_LENGTH", "신체 기준 기장 대표값(착용·마네킹 사진에서만, 상품컷은 NULL)"),
           ("NECKLINE", "네크라인 대표값"),
           ("COLLAR_TYPE", "칼라 형태 대표값"),
           ("SLEEVE_LENGTH", "소매 기장 대표값"),
           ("PATTERN", "패턴 대표값"),
           ("TOE_SHAPE", "신발 앞코 형태 대표값"),
           ("HEEL_TYPE", "굽 형태 대표값"),
           ("BAG_CARRY_STYLE", "가방 착용 방식 대표값"),
           ("BAG_STRUCTURE", "가방 형태 유지 정도 대표값"),
           ("ATTRIBUTES", "관측한 모든 속성 축의 용어 키와 신뢰도(JSON). V_BRAND_PRODUCT.ATTRIBUTES 와 같은 구조"),
           ("VISIBLE_EVIDENCE", "판정 근거(사진에서 보인 구조, 상품명 충전재 문구는 'name:' 으로 표시)"),
           ("IMAGE_URL", "판정에 쓴 대표 사진 주소"),
           ("RELEASE_BASIS", "공개 관문 종류. design_group_v1 = 허브 묶음표 v1 기준 무작위 독립 재판정 95% 이상"),
           ("LABELED_AT", "판정 시각(UTC)"),
       ]],
    comment=("[용도] 무신사 랭킹에 한 번이라도 오른 상품의 최신 상세(브랜드·시즌·카테고리·소재·가격·리뷰)와 MLB 아이템 분류, 상품 사진 판정 라벨(VLM_*, Fashion Ontology Engine 기준). "
             "[1행 =] 무신사 상품 1개(GOODS_NO). "
             "[포함 조건] 원본 전체. 사진 라벨은 공개(VLM_IS_RELEASED) 행만 값이 있음. "
             "[집계 규칙] 디자인 비교는 WHERE VLM_IS_RELEASED 후 DESIGN_GROUP 으로 묶는다. 아이템은 ITEM_CODE(충전재 기준 MLB 분류) 사용. "
             "[주의] 가격·리뷰 수는 상세 수집 시점(FETCHED_AT) 1회 값. 기간별 순위·가격은 V_MUSINSA_RANKING. 상세 원문·스냅·사진 후기 원문(DETAIL·SNAPS·REVIEWS)은 용량이 커서 원본 MUSINSA_PRODUCT 에만 있음. "
             "MATERIAL(무신사 핏 체크박스)과 VLM_MATERIAL(사진 겉감)은 다른 값. "
             "[조인 키] GOODS_NO → V_MUSINSA_RANKING / MLB_PRDT_CD → 사내 PRDT_CD / ITEM_CODE·VLM_DESIGN_TYPE_KEY·DESIGN_GROUP_KEY → V_TREND_ITEM·V_BRAND_PRODUCT. "
             "[갱신] 무신사 랭킹 에이전트 주간 실행(MERGE). 사진 라벨은 별도 판정 후 동기화. [원본] FNF.ORG_MLB_AX.MUSINSA_PRODUCT + LABEL_MAP"),
    frm=f"FROM {SCHEMA}.{T} AS p" + group_join("p", "VLM_DESIGN_TYPE_KEY", "COALESCE(p.VLM_ITEM_CODE, p.ITEM_CODE)"),
    header=["무신사 랭킹 에이전트 상품 상세. PRICE JSON 을 숫자 컬럼으로 풀어 둠.",
            "사진 판정 라벨(VLM_*)은 공개 행만 보이게 IFF 로 가림. 묶음은 LABEL_MAP 조인((ITEM_CODE, TERM_KEY) 키라 행 수 불변).",
            "뺀 컬럼: PRICE(풀어 씀)·DETAIL·SNAPS·REVIEWS(대용량 원문)·REVIEWS_FETCHED_AT·ESSENTIAL_FETCHED_AT,",
            "  VLM_ITEM_CODE(규칙 보정 중)·VLM_UNCERTAINTY_NOTES·VLM_LABEL_METHOD·VLM_IS_PHOTO_REVIEWED·VLM_SOURCE_IMAGE_SHA256·VLM_ONTOLOGY_SHA256(내부 추적)."],
)

# ── 6. GTM 최신본 (기존 뷰 정리, 이름·동작 그대로) ─────
T = "PREP_GTM"
GTM_COLS = ["UPLOAD_ID", "SOURCE_KEY", "BRD_CD", "SESN", "SEASON_LABEL", "TEAM_CD", "TEAM_NM", "LANE_CD", "LANE_NM",
            "FUNCTION_NM", "EVENT_DATE", "WEEK_START_DATE", "TASK_TEXT", "DATE_NOTE", "SOURCE_SHEET", "SOURCE_CELL",
            "SOURCE_ROW", "SOURCE_COL", "HEADER_TEXT", "FILL_COLOR", "FONT_BOLD", "SOURCE_FILE", "SOURCE_URL",
            "UPLOADED_AT", "TASK_ID", "END_DATE", "IS_DONE", "IS_DRAFT", "TRACK_CD", "MILESTONE", "ORIGIN_KIND",
            "ORIGIN_REF", "ORIGINAL_SEASON_LABEL", "COMPLETION_STATUS"]
build(
    "PREP_GTM_CURRENT", T, "g",
    same(T, GTM_COLS),
    comment=("[용도] MLB GTM 캘린더(시즌별 파이프라인·기능별 업무 일정)의 현재 최신본. 일정 조회는 이 뷰를 쓴다. "
             "[1행 =] 업무 셀 안 한 줄(TASK_TEXT 1개). 같은 업무는 TASK_ID 가 회차와 무관하게 유지. "
             "[포함 조건] SOURCE_KEY 별 가장 최근 업로드 회차(UPLOADED_AT 최신, 같으면 UPLOAD_ID 큰 값) 전체 스냅샷만. 과거 회차 이력은 원본 PREP_GTM. "
             "[주의] UPLOADED_AT 은 UTC 값(한국 시간 = +9시간). 노란 셀(IS_DRAFT)은 가안. TEAM_CD = common 은 시즌 공통 기준일정. "
             "[조인 키] SESN(27S·27F·28S) → 사내 시즌 코드 / TEAM_CD → 파이프라인(outer·inner·bottom·…). "
             "[갱신] SharePoint 'MLB GTM Calendar_macro.xlsm' 매크로 업로드 버튼 1회마다. [원본] FNF.ORG_MLB_AX.PREP_GTM"),
    frm=f"FROM {SCHEMA}.{T} AS g",
    qualify="QUALIFY DENSE_RANK() OVER (\n    PARTITION BY g.SOURCE_KEY\n    ORDER BY g.UPLOADED_AT DESC, g.UPLOAD_ID DESC\n) = 1",
    header=["GTM 캘린더 업로드 이력(PREP_GTM)에서 원천(SOURCE_KEY)별 최신 업로드 회차만 남긴다.",
            "2026-12 정리: 동작은 이전 정의와 같고, 줄 정리 + 뷰·컬럼 설명만 추가."],
)

# ── 7. MLB DNA (Key Meeting Note 주제별 구간) ─────────────
T, N = "MLB_DNA", "KEY_MEETING_NOTE"
WEEK_COLS = lambda a: [
    col("WEEK_START", f"DATEADD(DAY, -6, {a}.END_DT)", comment="기준 주차 시작일(월요일) = END_DT - 6일. V_TREND_*.WEEK_START 와 같은 기준"),
    col("ISO_YEAR", f"YEAROFWEEKISO({a}.END_DT)", comment="기준 주차 ISO 연도. V_TREND_*·V_MUSINSA_RANKING(주간)의 ISO_YEAR 와 조인"),
    col("ISO_WEEK", f"WEEKISO({a}.END_DT)", comment="기준 주차 ISO 주차. V_TREND_*·V_MUSINSA_RANKING(주간)의 ISO_WEEK 와 조인"),
]
build(
    "V_MLB_DNA", T, "d",
    same(T, ["SECTION_ID", "NOTE_ID", "SECTION_ORDER", "END_DT"])
    + WEEK_COLS("d")
    + [col("POSTED_AT", "n.POSTED_AT", src=(N, "POSTED_AT"))]
    + same(T, ["SECTION_TITLE", "DOMAIN_CODE"])
    + [col("DOMAIN_NAME",
           "CASE d.DOMAIN_CODE WHEN 'BRAND_STRATEGY' THEN '브랜드 전략' WHEN 'PERFORMANCE' THEN '실적' "
           "WHEN 'MARKET_TREND' THEN '시장 동향' WHEN 'PRODUCT' THEN '상품' WHEN 'MARKETING' THEN '마케팅' "
           "WHEN 'RETAIL' THEN '매장' WHEN 'PRODUCT_OPERATIONS' THEN '상품 운영' WHEN 'DATA_AI' THEN '데이터·AI' "
           "WHEN 'OTHER' THEN '기타' END",
           comment="DOMAIN_CODE 한글명(브랜드 전략·실적·시장 동향·상품·마케팅·매장·상품 운영·데이터·AI·기타)")]
    + [col("CATEGORY_CODES", src=(T, "CATEGORY_CODES"),
           extra="다른 뷰의 ITEM_GROUP(OUTER·INNER·BOTTOM·Headwear·Shoes·Bag·Acc_etc)과는 대소문자가 달라 UPPER(ITEM_GROUP) 로 비교. 필터 예: ARRAY_CONTAINS('OUTER'::VARIANT, CATEGORY_CODES)"),
       col("SUBCATEGORY_CODES", src=(T, "SUBCATEGORY_CODES"),
           extra="MLB 품번 아이템 코드(DJ·TR·WJ 등). 일부는 V_TREND_ITEM·V_MUSINSA_*·V_BRAND_PRODUCT 의 ITEM_CODE 와 같은 값이고, 에이전트 분류에 없는 세부 코드도 있음")]
    + same(T, ["SECTION_TEXT", "ATTACHMENTS"])
    + [col("ATTACHMENT_COUNT", "COALESCE(ARRAY_SIZE(d.ATTACHMENTS), 0)", comment="ATTACHMENTS 첨부 개수(없으면 0)"),
       col("SOURCE_URL", "n.SOURCE_URL", src=(N, "SOURCE_URL"))],
    comment=("[용도] 회장님 Key Meeting Note(Teams) 게시글을 주제별 구간으로 나눈 MLB DNA 원문. 주차·업무 주제·제품군·품목으로 회의 내용을 찾을 때 사용. "
             "[1행 =] 게시글 안 구간 1개(SECTION_ID = NOTE_ID:SECTION_ORDER). "
             "[포함 조건] 원본 전체. "
             "[주의] SECTION_TEXT 는 원문(AI 요약 아님). 한 구간이 여러 제품군·품목에 걸칠 수 있어 CATEGORY_CODES·SUBCATEGORY_CODES 는 배열(LATERAL FLATTEN 또는 ARRAY_CONTAINS 로 필터). CATEGORY_CODES 의 ALL 은 전사·브랜드 공통 내용. "
             "[조인 키] NOTE_ID → V_KEY_MEETING_NOTE(게시글 전체 원문) / ISO_YEAR·ISO_WEEK → V_TREND_*·V_MUSINSA_RANKING / SUBCATEGORY_CODES 값 → 다른 뷰 ITEM_CODE. "
             "[갱신] 주간 Key Meeting Note 정제 시. [원본] FNF.ORG_MLB_AX.MLB_DNA + KEY_MEETING_NOTE"),
    frm=f"FROM {SCHEMA}.{T} AS d\nLEFT JOIN {SCHEMA}.{N} AS n\n  ON n.NOTE_ID = d.NOTE_ID",
    header=["MLB DNA 구간에 게시 시각·원문 링크·주차 키·주제 한글명·첨부 개수를 붙임.",
            "게시글 전체 원문(BODY_TEXT)은 길어서 V_KEY_MEETING_NOTE 에 따로 둠."],
)

build(
    "V_KEY_MEETING_NOTE", N, "n",
    same(N, ["NOTE_ID", "END_DT"])
    + WEEK_COLS("n")
    + same(N, ["POSTED_AT", "SOURCE_URL"])
    + [col("SECTION_COUNT", "COALESCE(s.SECTION_COUNT, 0)", comment="이 게시글에서 나온 MLB DNA 구간 수(V_MLB_DNA 행 수)"),
       col("DOMAIN_CODES", "s.DOMAIN_CODES", comment="이 게시글 구간들의 업무 주제 코드 목록(중복 제거 배열). 값 뜻은 V_MLB_DNA.DOMAIN_CODE")]
    + same(N, ["BODY_TEXT"]),
    comment=("[용도] 회장님 Key Meeting Note(Teams) 게시글 전체 원문. 회의 전체 맥락 확인·출처 추적용. "
             "[1행 =] 게시글 1개(NOTE_ID), 주차(END_DT)당 보통 1개. "
             "[포함 조건] 원본 전체. "
             "[주의] BODY_TEXT 는 원문 전체(평균 약 4,500자, AI 요약 아님). 주제·품목별 검색은 구간 단위인 V_MLB_DNA 가 편함. "
             "[조인 키] NOTE_ID → V_MLB_DNA / ISO_YEAR·ISO_WEEK → V_TREND_*·V_MUSINSA_RANKING. "
             "[갱신] 주간 Key Meeting Note 정제 시. [원본] FNF.ORG_MLB_AX.KEY_MEETING_NOTE"),
    frm=(f"FROM {SCHEMA}.{N} AS n\nLEFT JOIN (\n    SELECT NOTE_ID, COUNT(*) AS SECTION_COUNT, ARRAY_AGG(DISTINCT DOMAIN_CODE) AS DOMAIN_CODES\n"
         f"    FROM {SCHEMA}.{T}\n    GROUP BY NOTE_ID\n) AS s\n  ON s.NOTE_ID = n.NOTE_ID"),
    header=["Key Meeting Note 게시글 원문 + 주차 키 + 이 게시글의 DNA 구간 수·주제 목록."],
)


# ── 8. MLB 기획 라벨 (T몰·무신사 상품에 MLB 기획표 칼럼값을 옮긴 표, 12/24) ─────
MLB_COLS = ["MLB_COLUMN", "ITEM_CODE", "PLAN_KIND", "PLAN_ITEM_CODES", "COLUMN_MEANING", "SOURCE_COLUMN", "SOURCE_VALUE",
            "MLB_VALUE", "LABEL_STATE", "VALUE_USE", "MAP_VERSION", "PLAN_FETCHED_AT", "SOURCE_AS_OF"]
MLB_TAIL = ["FIRST_SEEN_AT", "CHANGED_AT", "LOADED_AT"]
# 사용자 결정(12/27 value_variant): 원문 MLB_VALUE 는 그대로 두고 표기를 맞춘 칼럼을 맨 뒤에 더한다
MLB_NORM = [col("MLB_VALUE_NORM", "UPPER(TRIM(l.MLB_VALUE))",
                comment="MLB_VALUE 를 대문자로 바꾸고 앞뒤 공백을 뺀 값. 같은 뜻인데 대소문자나 공백만 다른 값(예: Semi Over 와 SEMI OVER)을 한 값으로 셀 때 사용. 화면에 보여 줄 표기는 MLB_VALUE")]
MLB_NOTE = ("[주의] 값이 있는 행만 쓰려면 LABEL_STATE = 'mapped'. 같은 칼럼도 아이템마다 뜻이 다르므로 ITEM_CODE·COLUMN_MEANING 을 함께 볼 것. "
            "MLB_VALUE 는 그 아이템의 기획표(RAW) 원문 표기 그대로라 아이템이 다르면 같은 뜻도 표기가 다를 수 있음(예: TS 는 BOAT NECK). 여러 아이템을 함께 셀 때는 MLB_VALUE_NORM 으로 묶을 것. "
            "애매한 대응은 억지로 옮기지 않고 비워 둠(LABEL_STATE 로 이유 구분). ")
T = "TMALL_PRODUCT_MLB_LABEL"
build(
    "V_TMALL_PRODUCT_MLB_LABEL", T, "l",
    same(T, ["PRDT_ID"] + MLB_COLS + MLB_TAIL) + MLB_NORM,
    comment=("[용도] T몰 TOP20 경쟁사 상품의 원본 속성(丰潮)을 MLB 기획표 칼럼값으로 옮긴 표. MLB 기획 라벨 기준으로 T몰 시장을 비교할 때 사용. "
             "[1행 =] 상품 1개(PRDT_ID) × 기획표 칼럼 1개(MLB_COLUMN). "
             "[포함 조건] T몰 TOP20 의류와 용품의 해당 칼럼 전체(빈 값 포함). "
             + MLB_NOTE + "라이프스타일(LIFESTYLE1_NM)은 VALUE_USE = compare_only(비교 참고용). "
             "[조인 키] PRDT_ID → TMALL_RANKING.PRDT_ID / ITEM_CODE → 다른 뷰 ITEM_CODE. "
             "[갱신] 무신사·티몰 랭킹 에이전트가 적재(MERGE, 이전 상품 보존). [원본] FNF.ORG_MLB_AX.TMALL_PRODUCT_MLB_LABEL"),
    frm=f"FROM {SCHEMA}.{T} AS l",
    header=["T몰 상품 × MLB 기획표 칼럼 라벨. 뺀 컬럼: MAP_SHA256·RULES_SHA256·ROW_HASH(내부 추적)."],
)
T = "MUSINSA_PRODUCT_MLB_LABEL"
build(
    "V_MUSINSA_PRODUCT_MLB_LABEL", T, "l",
    same(T, ["GOODS_NO"] + MLB_COLS + ["ORIGIN_ITEM_CODE"] + MLB_TAIL) + MLB_NORM,
    comment=("[용도] 무신사 상품의 사진 판정(VLM) 결과를 MLB 기획표 칼럼값으로 옮긴 표. MLB 기획 라벨 기준으로 무신사 시장을 비교할 때 사용. "
             "[1행 =] 상품 1개(GOODS_NO) × 기획표 칼럼 1개(MLB_COLUMN). "
             "[포함 조건] 사진 판정이 공개된 의류(수영복·UNMAPPED·보호 목록 상품 제외)의 해당 칼럼 전체(빈 값 포함). 용품은 없음. "
             + MLB_NOTE + "핏·그래픽·라이프스타일은 대부분 LABEL_STATE = photo(사진을 봐야 정할 수 있어 값 없음). "
             "[조인 키] GOODS_NO → V_MUSINSA_PRODUCT·V_MUSINSA_RANKING / ITEM_CODE → 다른 뷰 ITEM_CODE. "
             "[갱신] 무신사 랭킹 에이전트가 적재(MERGE). [원본] FNF.ORG_MLB_AX.MUSINSA_PRODUCT_MLB_LABEL"),
    frm=f"FROM {SCHEMA}.{T} AS l",
    header=["무신사 상품 × MLB 기획표 칼럼 라벨. 뺀 컬럼: MAP_SHA256·RULES_SHA256·ROW_HASH·ONTOLOGY_SHA256(내부 추적)."],
)
