-- V_MUSINSA_PRODUCT_MLB_LABEL: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_MUSINSA_PRODUCT_MLB_LABEL (
    GOODS_NO          COMMENT '무신사 상품 번호. V_MUSINSA_PRODUCT·V_MUSINSA_RANKING 의 GOODS_NO 와 연결',
    MLB_COLUMN        COMMENT 'MLB 기획표(RAW) 칼럼 이름. 예: FIT_INFO1, LENGTH_NM, NECK_TYPE, TYPE, GRAPHIC, FUNCTION, LIFESTYLE1_NM',
    ITEM_CODE         COMMENT '라벨을 정할 때 쓴 MLB 아이템 코드',
    PLAN_KIND         COMMENT '비교한 기획표 중분류(Outer·Inner·Bottom·Shoes·Bag·Headwear·Acc_etc). 하나로 정해지지 않으면 NULL',
    PLAN_ITEM_CODES   COMMENT '비교한 기획표 아이템 코드. 그 아이템에 값이 없어 다른 아이템의 표기를 빌린 경우 빌린 아이템도 포함. 용품과 세트는 NULL',
    COLUMN_MEANING    COMMENT '이 아이템에서 그 기획표 칼럼이 뜻하는 것. 같은 칼럼도 아이템마다 뜻이 다름(예: NECK_TYPE 은 상의에서는 넥, 신발에서는 다른 뜻)',
    SOURCE_COLUMN     COMMENT '값을 가져온 원본 칸. 여러 칸을 썼으면 쉼표로 연결',
    SOURCE_VALUE      COMMENT '무신사 사진 판정(VLM) 원본 값. 없으면 NULL',
    MLB_VALUE         COMMENT '옮긴 MLB 기획값. 그 아이템의 기획표 원문 표기 그대로(대소문자 포함). 기능성(FUNCTION)은 여러 값을 쉼표와 공백으로 연결. LABEL_STATE 가 mapped 가 아니면 NULL',
    LABEL_STATE       COMMENT '값의 상태. mapped=MLB 기획값으로 옮겨짐 / photo=사진을 봐야 정할 수 있음(값 없음) / unknown=원본 값이 미상 / no_attr=사진 판정에 그 속성이 없음 / empty=대응표에서 비우기로 한 값 / other_item=그 아이템이 쓰지 않는 값 / unmapped=짝이 되는 MLB 기획값이 없음 / not_applicable=그 아이템에 쓰지 않는 칸 / base_zero=기획표가 보통 이 값을 0으로 두는 경우(빈칸이 맞음) / no_rule=대응 규칙이 아직 없음. 값이 있는 행만 쓰려면 LABEL_STATE = ''mapped''',
    VALUE_USE         COMMENT '값의 쓰임. label=라벨로 써도 되는 값 / compare_only=비교 참고용(예: T몰 라이프스타일)',
    MAP_VERSION       COMMENT '대응표 버전',
    PLAN_FETCHED_AT   COMMENT 'MLB 기획표를 조회한 시각(KST)',
    SOURCE_AS_OF      COMMENT '무신사 사진 판정 시각(UTC)',
    ORIGIN_ITEM_CODE  COMMENT 'MUSINSA_PRODUCT.ITEM_CODE 의 원래 분류(사진 판정으로 아이템이 바뀌기 전 값)',
    FIRST_SEEN_AT     COMMENT '이 행을 처음 적재한 시각(KST)',
    CHANGED_AT        COMMENT '라벨 내용이 마지막으로 바뀐 시각(KST)',
    LOADED_AT         COMMENT '마지막 적재 시각(KST)',
    MLB_VALUE_NORM    COMMENT 'MLB_VALUE 를 대문자로 바꾸고 앞뒤 공백을 뺀 값. 같은 뜻인데 대소문자나 공백만 다른 값(예: Semi Over 와 SEMI OVER)을 한 값으로 셀 때 사용. 화면에 보여 줄 표기는 MLB_VALUE'
)
COPY GRANTS
COMMENT = '[용도] 무신사 상품의 사진 판정(VLM) 결과를 MLB 기획표 칼럼값으로 옮긴 표. MLB 기획 라벨 기준으로 무신사 시장을 비교할 때 사용. [1행 =] 상품 1개(GOODS_NO) × 기획표 칼럼 1개(MLB_COLUMN). [포함 조건] 사진 판정이 공개된 의류(수영복·UNMAPPED·보호 목록 상품 제외)의 해당 칼럼 전체(빈 값 포함). 용품은 없음. [주의] 값이 있는 행만 쓰려면 LABEL_STATE = ''mapped''. 같은 칼럼도 아이템마다 뜻이 다르므로 ITEM_CODE·COLUMN_MEANING 을 함께 볼 것. MLB_VALUE 는 그 아이템의 기획표(RAW) 원문 표기 그대로라 아이템이 다르면 같은 뜻도 표기가 다를 수 있음(예: TS 는 BOAT NECK). 여러 아이템을 함께 셀 때는 MLB_VALUE_NORM 으로 묶을 것. 애매한 대응은 억지로 옮기지 않고 비워 둠(LABEL_STATE 로 이유 구분). 핏·그래픽·라이프스타일은 대부분 LABEL_STATE = photo(사진을 봐야 정할 수 있어 값 없음). [조인 키] GOODS_NO → V_MUSINSA_PRODUCT·V_MUSINSA_RANKING / ITEM_CODE → 다른 뷰 ITEM_CODE. [갱신] 무신사 랭킹 에이전트가 적재(MERGE). [원본] FNF.ORG_MLB_AX.MUSINSA_PRODUCT_MLB_LABEL'
AS
/*
  무신사 상품 × MLB 기획표 칼럼 라벨. 뺀 컬럼: MAP_SHA256·RULES_SHA256·ROW_HASH·ONTOLOGY_SHA256(내부 추적).
*/
SELECT
    l.GOODS_NO,
    l.MLB_COLUMN,
    l.ITEM_CODE,
    l.PLAN_KIND,
    l.PLAN_ITEM_CODES,
    l.COLUMN_MEANING,
    l.SOURCE_COLUMN,
    l.SOURCE_VALUE,
    l.MLB_VALUE,
    l.LABEL_STATE,
    l.VALUE_USE,
    l.MAP_VERSION,
    l.PLAN_FETCHED_AT,
    l.SOURCE_AS_OF,
    l.ORIGIN_ITEM_CODE,
    l.FIRST_SEEN_AT,
    l.CHANGED_AT,
    l.LOADED_AT,
    UPPER(TRIM(l.MLB_VALUE))  AS MLB_VALUE_NORM
FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT_MLB_LABEL AS l;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_MUSINSA_PRODUCT_MLB_LABEL TO ROLE S_R_ORG_MLB_AX;
