-- V_BRAND_PRODUCT: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_BRAND_PRODUCT (
    PRODUCT_ID            COMMENT '정규화된 공식 URL의 SHA-256 앞 16자리',
    BRAND                 COMMENT '공식 브랜드명',
    LIFESTYLE             COMMENT '대시보드 라이프스타일 그룹',
    LIFESTYLE5            COMMENT '허브 5분류(Wellness·Oldmoney·Street·Outdoor·Sportive). BRAND_LIFESTYLE5(Brand 그룹 → 5분류 대응표, 사용자 결정 2026-12-07)에서 브랜드로 붙임. TMD_HUB_SIGNAL.LIFESTYLE5·27F 기획 라이프스타일과 조인할 때 이 열을 쓴다. 대응 없는 그룹이면 NULL(V_LABEL_ALIGNMENT_GAP 에 표시). LIFESTYLE 은 Brand 화면 표기 그대로',
    GENDER_SCOPE          COMMENT '공식 카탈로그 성별 범위',
    CATALOG_SEASON        COMMENT '공식 목록 관측과 기존 기준본으로 확인한 시즌',
    CATALOG_PRESENCE      COMMENT '공식 목록과의 대조 상태. 값: current_new(이번 공식 목록 신규) / current_carryover(이번 공식 목록 이월) / existing_unconfirmed(기존 기준본에 있으나 이번 공식 목록에서 아직 미확인)',
    PRODUCT_NAME          COMMENT '상품명',
    PRODUCT_NAME_KO       COMMENT '한글 상품명',
    PRICE_TEXT            COMMENT '공식 판매가 표시 원문',
    PRICE_VALUE           COMMENT 'PRICE_TEXT 에서 파싱한 해당 통화의 표시 판매가(숫자). 범위·옵션별 가격·가격 미표시·해석 불가 형식은 NULL. 통화가 섞여 있으니 PRICE_CURRENCY 별로 집계. 채움률이 낮은 브랜드: Chanel 17.8%·Aritzia 36.5%·Beneunder 84.5%(원천에 가격이 없거나 범위 가격, 이 브랜드 가격 비교는 주의). 파싱 규칙: Brand_crawling/data/rules/brand_price_parsing.json',
    PRICE_CURRENCY        COMMENT 'PRICE_VALUE 의 ISO 4217 통화 코드(KRW·USD 등). PRICE_VALUE 가 NULL 이면 NULL',
    PRODUCT_URL           COMMENT '공식 상품 페이지 주소',
    IMAGE_URL             COMMENT '공식 상품 이미지 원본 주소',
    MEDIA_URL             COMMENT '검증된 공식 이미지 원본의 CloudFront 주소',
    MEDIA_KIND            COMMENT 'MEDIA_URL 사본의 출처. 값: original(공식 사이트 응답 원본의 사본) / review_rendition(Brand 가 라벨 판정에 쓴 저장 사진, 일부 Dior·LV 는 양옆 검은 여백이 보임 — 화면에 ''판정용 사진'' 표시용) / NULL(사본 없음). 원본으로 바꿀 때는 새 주소에 올리고 MEDIA_URL 만 바뀌며, 한번 공개한 주소는 지우지 않음(Brand 2026-12-07)',
    STYLE_GROUP_ID        COMMENT '확인된 같은 스타일의 사이즈·인심·성별·색상 변형이 공유하는 키. Brand 2026-12-08 추가. 스타일 수는 COUNT(DISTINCT COALESCE(STYLE_GROUP_ID, PRODUCT_ID)) 로 센다 — 이 뷰에 값이 빈 행이 122개(12/8) 있어 COUNT(DISTINCT STYLE_GROUP_ID) 만 쓰면 그만큼 적게 센다. 성별을 나눠 볼 때는 행(PRODUCT_ID)으로 센다',
    DUPLICATE_LISTING_OF  COMMENT '제휴 사본과 동일한 공식 본 상품의 URL. 값은 본 상품의 PRODUCT_URL(PRODUCT_ID 아님) — 본 상품과 조인은 PRODUCT_URL 로 한다. 12/8 Beneunder (AFF-Sale) 15행, 본 상품은 모두 이 뷰에 있고 STYLE_GROUP_ID 도 같다. 상품 수·비중을 셀 때는 DUPLICATE_LISTING_OF IS NULL 인 행만 쓴다',
    PARENT_KIND           COMMENT 'MLB 대분류',
    ITEM_GROUP            COMMENT 'Trend 및 무신사와 비교하는 MLB 중분류',
    ITEM_CODE             COMMENT '온톨로지 라우팅을 적용한 MLB 품목 코드',
    ITEM_LABEL            COMMENT 'MLB 품목 표시명',
    DESIGN_FAMILY         COMMENT 'Design Type 구조 패밀리',
    DESIGN_TYPE           COMMENT '구조 기반 Design Type 키의 마지막 토큰',
    DESIGN_TYPE_LABEL     COMMENT 'Design Type 표시명',
    DESIGN_TYPE_KEY       COMMENT '온톨로지의 축과 패밀리를 포함한 전체 키',
    DESIGN_CONFIDENCE     COMMENT 'Design Type 판정 신뢰도',
    DESIGN_GROUP_KEY      COMMENT '비교용 묶음 키(예: dj.padded_jacket, outer.padded_jacket — 접두어는 묶음표 버전, 같은 DESIGN_GROUP 이름끼리 비교). 허브 비교용 묶음(LABEL_MAP v1). 소스 간 비교·집계는 이 묶음 수준으로 한다(세부 Design Type 은 재판정 일치율이 낮아 참고용). 묶음표가 아직 없는 아이템은 NULL(v1 은 DJ 만)',
    DESIGN_GROUP          COMMENT '비교용 묶음 한글명(패딩 재킷·롱패딩·파카·야상·코트형·재킷형·기타). 허브 비교용 묶음(LABEL_MAP v1). 소스 간 비교·집계는 이 묶음 수준으로 한다(세부 Design Type 은 재판정 일치율이 낮아 참고용). 묶음표가 아직 없는 아이템은 NULL(v1 은 DJ 만)',
    COLOR                 COMMENT 'color_family 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    MATERIAL              COMMENT 'visible_material 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    FIT                   COMMENT 'fit 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    SILHOUETTE            COMMENT 'silhouette 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    GARMENT_LENGTH        COMMENT 'garment_length 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    NECKLINE              COMMENT 'neckline 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    COLLAR_TYPE           COMMENT 'collar_type 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    SLEEVE_LENGTH         COMMENT 'sleeve_length 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    PATTERN               COMMENT 'pattern 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    TOE_SHAPE             COMMENT 'toe_shape 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    HEEL_TYPE             COMMENT 'heel_type 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    BAG_CARRY_STYLE       COMMENT 'bag_carry_style 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    BAG_STRUCTURE         COMMENT 'bag_structure 대표값. 신뢰도 0.65 이상, Brand 확장 용어 포함',
    ATTRIBUTES            COMMENT '모든 관측 축의 용어 키와 신뢰도',
    VISIBLE_EVIDENCE      COMMENT '공식 이미지에서 구조를 뒷받침하는 관찰',
    UNCERTAINTY_NOTES     COMMENT '가림, 화각, 불확실성 등 판정 주석',
    BALLCAP_STRUCTURE     COMMENT '볼캡 구조 판별(Brand 판정 규칙 2026-12-07). 값: UNSTRUCTURED_CONFIRMED(UNSTRUCTURED BALLCAP 이고 UNCERTAINTY_NOTES 에 NOT_VISIBLE: front_panel_support 표시 없음 — 사진으로 부드러운 크라운 확인) / TEXT_HINT_UNSTRUCTURED·TEXT_HINT_STRUCTURED(사진으로는 모르나 상품명·설명 글자에 구조 표현이 있음, 참고 신호) / UNKNOWN(구조 모름: 판정 불가 표시가 있거나 STRUCTURED BALLCAP — 사진으로 구조형이 확인된 경쟁사 볼캡은 0개라 STRUCTURED 는 ''부드러움이 확인되지 않은 볼캡''으로 읽는다) / NULL(볼캡 아님). 구조형 확인 값은 없다. MLB 언스트럭쳐 볼캡과 비교할 때는 UNSTRUCTURED_CONFIRMED ÷ 전체 볼캡을 하한으로 쓴다',
    ROUND_OBSERVATION     COMMENT '라운드 URL 관측 결과. 값: observed_live(이번 라운드 공식 목록·상세에서 확인) / not_observed(목록 범위가 불완전해 확인 못 함, 이전 값 유지) / blocked(사이트 접근 차단) / dead(상품 페이지 없음)',
    OBSERVED_ROUND        COMMENT 'URL 관측 결과를 평가한 라운드',
    FIRST_SEEN_AT         COMMENT '동기화가 확인한 최초 카탈로그 시각(한국 시각)',
    LAST_SEEN_AT          COMMENT '공식 목록 또는 초기 운영 카탈로그의 마지막 확인 시각(한국 시각)',
    LOADED_AT             COMMENT 'Snowflake 적재 한국 시각'
)
COPY GRANTS
COMMENT = '[용도] 경쟁·참고 브랜드 공식 온라인 카탈로그 상품을 MLB 아이템·디자인 타입·속성으로 분류한 분석용 목록. [1행 =] 브랜드 공식 상품 URL 1개(PRODUCT_ID). [포함 조건] 공식 사진으로 직접 검수 완료(IS_PHOTO_REVIEWED) + 현재 운영 중(IS_RELEASED)인 상품만. 미검수·이탈 상품은 원본에만 있음. [조인 키] ITEM_CODE·ITEM_GROUP·DESIGN_TYPE_KEY 는 V_TREND_ITEM·V_MUSINSA_* 와 같은 체계. [주의] 속성 컬럼(COLOR 등)은 신뢰도 0.65 이상 대표값 1개, 전체 후보는 ATTRIBUTES(JSON). 가격 숫자는 PRICE_VALUE(통화 PRICE_CURRENCY 가 KRW·USD 로 섞여 있어 통화별로만 집계, Chanel·Beneunder 는 비어 있는 행 많음). 볼캡 구조 비교는 BALLCAP_STRUCTURE(구조형은 사진으로 확인 불가, 비구조형 확인 수만 확정). [갱신] 브랜드 크롤링 에이전트 동기화 때마다(MERGE). [원본] FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT'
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
    b.PRICE_VALUE,
    b.PRICE_CURRENCY,
    b.PRODUCT_URL,
    b.IMAGE_URL,
    b.MEDIA_URL,
    b.MEDIA_KIND,
    b.STYLE_GROUP_ID,
    b.DUPLICATE_LISTING_OF,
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
    CASE WHEN COALESCE(b.ITEM_CODE, '') NOT IN ('STRUCTURED BALLCAP', 'UNSTRUCTURED BALLCAP') THEN NULL
         WHEN b.ITEM_CODE = 'UNSTRUCTURED BALLCAP' AND NOT COALESCE(ARRAY_TO_STRING(b.UNCERTAINTY_NOTES, ' ') ILIKE '%front_panel_support%', FALSE) THEN 'UNSTRUCTURED_CONFIRMED'
         WHEN ARRAY_TO_STRING(b.UNCERTAINTY_NOTES, ' ') ILIKE '%TEXT_HINT: crown_structure=unstructured%' THEN 'TEXT_HINT_UNSTRUCTURED'
         WHEN ARRAY_TO_STRING(b.UNCERTAINTY_NOTES, ' ') ILIKE '%TEXT_HINT: crown_structure=structured%' THEN 'TEXT_HINT_STRUCTURED'
         ELSE 'UNKNOWN' END  AS BALLCAP_STRUCTURE,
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
