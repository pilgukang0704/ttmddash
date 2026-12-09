-- V_ITEM_CODE_MAP: 손으로 쓴 뷰(생성기 대상 아님). 2026-12-09.
-- 대시보드 ITEM_CODE ↔ 사내 브랜드(BRD_CD) × 사내 코드. 대응표 ITEM_CODE_XWALK 를 사내 상품 마스터 PRCS.DB_PRDT 로 브랜드별 전개.
-- 의류는 ITEM, 용품은 TYPE1(MLB 용품 분류)이 대표. 12/09 사용자 결정.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_ITEM_CODE_MAP (
    ITEM_CODE           COMMENT '대시보드 공통 아이템 코드(V_TREND_ITEM·V_BRAND_PRODUCT·V_MUSINSA_* 의 ITEM_CODE). NULL = 대시보드 대응 없는 사내 코드',
    ITEM_GROUP          COMMENT '대시보드 아이템 그룹(OUTER·INNER·BOTTOM·Shoes·Bag·Headwear·Acc_etc)',
    ITEM_CODE_LABEL     COMMENT '대시보드 아이템 표시명',
    CODE_SYSTEM         COMMENT '사내 코드 체계: ITEM(PRCS.DB_PRDT.ITEM) · TYPE1(PRCS.DB_PRDT.TYPE1, MLB 용품 분류)',
    BRD_CD              COMMENT '사내 브랜드 코드(PRCS.DB_PRDT.BRD_CD: M=MLB 등). 그 브랜드 상품 마스터에 이 코드가 있을 때만 값이 있음. NULL = 어느 브랜드에도 없음(대응 없음 행 포함)',
    ITEM                COMMENT '사내 아이템 코드(ITEM 행). TYPE1 행은 그 TYPE1 상품들의 ITEM 목록이 ITEMS_IN_TYPE1 에 있음',
    TYPE1               COMMENT 'MLB 용품 TYPE1 원문 값(TYPE1 행). 사내 실적과 붙일 때 DB_PRDT.TYPE1 = 이 값',
    ITEM_NM             COMMENT '사내 아이템명(ITEM 행)',
    ITEMS_IN_TYPE1      COMMENT 'TYPE1 행: 이 브랜드에서 이 TYPE1 상품들이 쓰는 사내 ITEM 코드 목록(참고)',
    BRD_ITEM_GROUP      COMMENT '사내 아이템 그룹(PRCS.DB_PRDT.ITEM_GROUP, 이 브랜드 기준)',
    PARENT_PRDT_KIND_CD COMMENT '사내 상위 품목 구분(L=의류, A=용품)',
    BRD_PRDT_COUNT      COMMENT '이 브랜드·코드의 사내 상품(PRDT_CD) 수 — 브랜드에서 얼마나 쓰는 코드인지 참고',
    MAP_ROLE            COMMENT 'primary(ITEM_CODE 의 대표 사내 코드: 의류=ITEM, 용품=TYPE1) · secondary(함께 들어오는 사내 코드) · none(대응 없음)',
    MATCH_TYPE          COMMENT 'exact · many_to_one · one_to_many · no_match',
    MAP_BASIS           COMMENT 'type1_same_name(TYPE1 이 같은 이름·표기 변형) · same_code · musinsa_mlb_style_item(무신사 MLB 상품에서 관측) · product_name_check(사내 상품명으로 확인) · item_name(사내 아이템명이 같은 뜻) · name_draft(확인 안 된 초안) · none',
    IS_CONFIRMED        COMMENT '확정 대응 여부(name_draft = FALSE)',
    IS_BRAND_PRIMARY    COMMENT '이 브랜드에서 이 ITEM_CODE 의 대표 사내 코드 1개. 우선순위: primary → 용품은 TYPE1 → 상품 수 많은 순. MLB 용품은 TYPE1, TYPE1 없는 브랜드는 ITEM 이 대표가 된다',
    NOTE                COMMENT '대응 설명·조건, 대응 없는 이유'
) COMMENT = '[용도] 트렌드·경쟁사·무신사 아이템(ITEM_CODE)을 사내 브랜드·코드와 맞추는 대응표. 의류는 사내 ITEM, 용품은 MLB TYPE1(대시보드 아이템과 같은 체계)이 대표. MLB 실적·GTM·상품 마스터와 조인할 때 사용. [1행 =] ITEM_CODE × 사내 브랜드 × 사내 코드(ITEM 또는 TYPE1). [포함 조건] 대응표 전체(대응 없음 행 포함). [집계 규칙] 브랜드 실적과 1:1 로 붙일 때는 WHERE BRD_CD = ''M'' AND IS_BRAND_PRIMARY 후 CODE_SYSTEM 에 따라 DB_PRDT.ITEM 또는 DB_PRDT.TYPE1 로 조인. 여러 사내 코드를 합칠 때는 IS_BRAND_PRIMARY 조건 없이 IN 조회(같은 상품이 ITEM·TYPE1 양쪽에 걸리므로 한 체계만 쓸 것). [주의] MAP_BASIS = name_draft 는 확인 안 된 초안(IS_CONFIRMED = FALSE). [조인 키] ITEM_CODE → V_TREND_ITEM·V_BRAND_PRODUCT·V_MUSINSA_* / (BRD_CD, ITEM 또는 TYPE1) → FNF.PRCS.DB_PRDT·실적 테이블. [갱신] 조회 시 계산. [원본] FNF.ORG_MLB_AX.ITEM_CODE_XWALK + FNF.PRCS.DB_PRDT'
AS
WITH by_item AS (
    SELECT BRD_CD, ITEM, ANY_VALUE(ITEM_NM) AS ITEM_NM, ANY_VALUE(ITEM_GROUP) AS BRD_ITEM_GROUP,
           ANY_VALUE(PARENT_PRDT_KIND_CD) AS PARENT_PRDT_KIND_CD, COUNT(*) AS BRD_PRDT_COUNT
    FROM FNF.PRCS.DB_PRDT
    GROUP BY BRD_CD, ITEM
), by_type1 AS (
    SELECT BRD_CD, TYPE1, LISTAGG(DISTINCT ITEM, ',') WITHIN GROUP (ORDER BY ITEM) AS ITEMS_IN_TYPE1,
           ANY_VALUE(ITEM_GROUP) AS BRD_ITEM_GROUP, 'A' AS PARENT_PRDT_KIND_CD, COUNT(*) AS BRD_PRDT_COUNT
    FROM FNF.PRCS.DB_PRDT
    WHERE PARENT_PRDT_KIND_CD = 'A' AND TYPE1 IS NOT NULL
    GROUP BY BRD_CD, TYPE1
), j AS (
    SELECT x.*, COALESCE(i.BRD_CD, t.BRD_CD) AS BRD_CD, i.ITEM_NM, t.ITEMS_IN_TYPE1,
           COALESCE(i.BRD_ITEM_GROUP, t.BRD_ITEM_GROUP) AS BRD_ITEM_GROUP,
           COALESCE(i.PARENT_PRDT_KIND_CD, t.PARENT_PRDT_KIND_CD) AS PARENT_PRDT_KIND_CD,
           COALESCE(i.BRD_PRDT_COUNT, t.BRD_PRDT_COUNT) AS BRD_PRDT_COUNT
    FROM FNF.ORG_MLB_AX.ITEM_CODE_XWALK x
    LEFT JOIN by_item i ON x.CODE_SYSTEM = 'ITEM' AND i.ITEM = x.ITEM
    LEFT JOIN by_type1 t ON x.CODE_SYSTEM = 'TYPE1' AND t.TYPE1 = x.TYPE1
)
SELECT ITEM_CODE, ITEM_GROUP, ITEM_CODE_LABEL, CODE_SYSTEM, BRD_CD, ITEM, TYPE1, ITEM_NM, ITEMS_IN_TYPE1, BRD_ITEM_GROUP,
       PARENT_PRDT_KIND_CD, BRD_PRDT_COUNT, MAP_ROLE, MATCH_TYPE, MAP_BASIS, IS_CONFIRMED,
       (ITEM_CODE IS NOT NULL AND BRD_CD IS NOT NULL
        AND ROW_NUMBER() OVER (PARTITION BY ITEM_CODE, BRD_CD
                               ORDER BY IFF(MAP_ROLE = 'primary', 0, 1), IFF(CODE_SYSTEM = 'TYPE1', 0, 1),
                                        BRD_PRDT_COUNT DESC, COALESCE(ITEM, TYPE1)) = 1) AS IS_BRAND_PRIMARY,
       NOTE
FROM j;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_ITEM_CODE_MAP TO ROLE S_R_ORG_MLB_AX;
