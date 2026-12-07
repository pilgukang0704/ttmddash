-- V_BRAND_PRODUCT: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_BRAND_PRODUCT (
    PRODUCT_ID         COMMENT '정규화된 공식 URL의 SHA-256 앞 16자리',
    BRAND              COMMENT '공식 브랜드명',
    LIFESTYLE          COMMENT '대시보드 라이프스타일 그룹',
    LIFESTYLE5         COMMENT '허브 5분류(Wellness·Oldmoney·Street·Outdoor·Sportive). BRAND_LIFESTYLE5(Brand 그룹 → 5분류 대응표, 사용자 결정 2026-12-07)에서 브랜드로 붙임. TMD_HUB_SIGNAL.LIFESTYLE5·27F 기획 라이프스타일과 조인할 때 이 열을 쓴다. 대응 없는 그룹이면 NULL(V_LABEL_ALIGNMENT_GAP 에 표시). LIFESTYLE 은 Brand 화면 표기 그대로',
    GENDER_SCOPE       COMMENT '공식 카탈로그 성별 범위',
    CATALOG_SEASON     COMMENT '공식 목록 관측과 기존 기준본으로 확인한 시즌',
    CATALOG_PRESENCE   COMMENT '공식 목록과의 대조 상태. 값: current_new(이번 공식 목록 신규) / current_carryover(이번 공식 목록 이월) / existing_unconfirmed(기존 기준본에 있으나 이번 공식 목록에서 아직 미확인)',
    PRODUCT_NAME       COMMENT '상품명',
    PRODUCT_NAME_KO    COMMENT '한글 상품명',
    PRICE_TEXT         COMMENT '공식 판매가 표시 원문',
    PRODUCT_URL        COMMENT '공식 상품 페이지 주소',
    IMAGE_URL          COMMENT '공식 상품 이미지 원본 주소',
    MEDIA_URL          COMMENT '검증된 공식 이미지 원본의 CloudFront 주소',
    PARENT_KIND        COMMENT 'MLB 대분류',
    ITEM_GROUP         COMMENT 'Trend 및 무신사와 비교하는 MLB 중분류',
    ITEM_CODE          COMMENT '온톨로지 라우팅을 적용한 MLB 품목 코드',
    ITEM_LABEL         COMMENT 'MLB 품목 표시명',
    DESIGN_FAMILY      COMMENT 'Design Type 구조 패밀리',
    DESIGN_TYPE        COMMENT '구조 기반 Design Type 키의 마지막 토큰',
    DESIGN_TYPE_LABEL  COMMENT 'Design Type 표시명',
    DESIGN_TYPE_KEY    COMMENT '온톨로지의 축과 패밀리를 포함한 전체 키',
    DESIGN_CONFIDENCE  COMMENT 'Design Type 판정 신뢰도',
    DESIGN_GROUP_KEY   COMMENT '비교용 묶음 키(예: dj.padded_jacket, outer.padded_jacket — 접두어는 묶음표 버전, 같은 DESIGN_GROUP 이름끼리 비교). 허브 비교용 묶음(LABEL_MAP v1). 소스 간 비교·집계는 이 묶음 수준으로 한다(세부 Design Type 은 재판정 일치율이 낮아 참고용). 묶음표가 아직 없는 아이템은 NULL(v1 은 DJ 만)',
    DESIGN_GROUP       COMMENT '비교용 묶음 한글명(패딩 재킷·롱패딩·파카·야상·코트형·재킷형·기타). 허브 비교용 묶음(LABEL_MAP v1). 소스 간 비교·집계는 이 묶음 수준으로 한다(세부 Design Type 은 재판정 일치율이 낮아 참고용). 묶음표가 아직 없는 아이템은 NULL(v1 은 DJ 만)',
    COLOR              COMMENT 'color_family 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    MATERIAL           COMMENT 'visible_material 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    FIT                COMMENT 'fit 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    SILHOUETTE         COMMENT 'silhouette 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    GARMENT_LENGTH     COMMENT 'garment_length 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    NECKLINE           COMMENT 'neckline 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    COLLAR_TYPE        COMMENT 'collar_type 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    SLEEVE_LENGTH      COMMENT 'sleeve_length 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    PATTERN            COMMENT 'pattern 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    TOE_SHAPE          COMMENT 'toe_shape 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    HEEL_TYPE          COMMENT 'heel_type 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    BAG_CARRY_STYLE    COMMENT 'bag_carry_style 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    BAG_STRUCTURE      COMMENT 'bag_structure 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    ATTRIBUTES         COMMENT '모든 관측 축의 용어 키와 신뢰도',
    VISIBLE_EVIDENCE   COMMENT '공식 이미지에서 구조를 뒷받침하는 관찰',
    UNCERTAINTY_NOTES  COMMENT '가림, 화각, 불확실성 등 판정 주석',
    ROUND_OBSERVATION  COMMENT '라운드 URL 관측 결과. 값: observed_live(이번 라운드 공식 목록·상세에서 확인) / not_observed(목록 범위가 불완전해 확인 못 함, 이전 값 유지) / blocked(사이트 접근 차단) / dead(상품 페이지 없음)',
    OBSERVED_ROUND     COMMENT 'URL 관측 결과를 평가한 라운드',
    FIRST_SEEN_AT      COMMENT '동기화가 확인한 최초 카탈로그 시각(한국 시각)',
    LAST_SEEN_AT       COMMENT '공식 목록 또는 초기 운영 카탈로그의 마지막 확인 시각(한국 시각)',
    LOADED_AT          COMMENT 'Snowflake 적재 한국 시각'
)
COPY GRANTS
COMMENT = '[용도] 경쟁·참고 브랜드 공식 온라인 카탈로그 상품을 MLB 아이템·디자인 타입·속성으로 분류한 분석용 목록. [1행 =] 브랜드 공식 상품 URL 1개(PRODUCT_ID). [포함 조건] 공식 사진으로 직접 검수 완료(IS_PHOTO_REVIEWED) + 현재 운영 중(IS_RELEASED)인 상품만. 미검수·이탈 상품은 원본에만 있음. [조인 키] ITEM_CODE·ITEM_GROUP·DESIGN_TYPE_KEY 는 V_TREND_ITEM·V_MUSINSA_* 와 같은 체계. [주의] 속성 컬럼(COLOR 등)은 신뢰도 0.65 이상 대표값 1개, 전체 후보는 ATTRIBUTES(JSON). 가격은 표시 원문(PRICE_TEXT)이라 숫자 집계 불가. [갱신] 브랜드 크롤링 에이전트 동기화 때마다(MERGE). [원본] FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT'
AS
/*
  브랜드 크롤링 에이전트(Brand_crawling) 결과 중 분석에 써도 되는 상품만.
  뺀 컬럼: 이미지 해시·S3 키·릴리스 폴더·온톨로지 해시·SYNC_ID·LABEL_METHOD(내부 추적용).
*/
SELECT
    b.PRODUCT_ID,
    b.BRAND,
    b.LIFESTYLE,
    bl.LIFESTYLE5,
    b.GENDER_SCOPE,
    b.CATALOG_SEASON,
    b.CATALOG_PRESENCE,
    b.PRODUCT_NAME,
    b.PRODUCT_NAME_KO,
    b.PRICE_TEXT,
    b.PRODUCT_URL,
    b.IMAGE_URL,
    b.MEDIA_URL,
    b.PARENT_KIND,
    b.ITEM_GROUP,
    b.ITEM_CODE,
    b.ITEM_LABEL,
    b.DESIGN_FAMILY,
    b.DESIGN_TYPE,
    b.DESIGN_TYPE_LABEL,
    b.DESIGN_TYPE_KEY,
    b.DESIGN_CONFIDENCE,
    lm.GROUP_KEY       AS DESIGN_GROUP_KEY,
    lm.GROUP_LABEL_KO  AS DESIGN_GROUP,
    b.COLOR,
    b.MATERIAL,
    b.FIT,
    b.SILHOUETTE,
    b.GARMENT_LENGTH,
    b.NECKLINE,
    b.COLLAR_TYPE,
    b.SLEEVE_LENGTH,
    b.PATTERN,
    b.TOE_SHAPE,
    b.HEEL_TYPE,
    b.BAG_CARRY_STYLE,
    b.BAG_STRUCTURE,
    b.ATTRIBUTES,
    b.VISIBLE_EVIDENCE,
    b.UNCERTAINTY_NOTES,
    b.ROUND_OBSERVATION,
    b.OBSERVED_ROUND,
    b.FIRST_SEEN_AT,
    b.LAST_SEEN_AT,
    b.LOADED_AT
FROM FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT AS b
LEFT JOIN FNF.ORG_MLB_AX.LABEL_MAP AS lm
  ON lm.ITEM_CODE = b.ITEM_CODE
 AND lm.TERM_KEY = b.DESIGN_TYPE_KEY
LEFT JOIN FNF.ORG_MLB_AX.BRAND_LIFESTYLE5 AS bl
  ON bl.BRAND = b.BRAND
WHERE b.IS_PHOTO_REVIEWED
  AND b.IS_RELEASED;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_BRAND_PRODUCT TO ROLE S_R_ORG_MLB_AX;
