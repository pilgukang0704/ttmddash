-- V_MLB_DNA: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_MLB_DNA (
    SECTION_ID         COMMENT '구간 식별자. NOTE_ID:SECTION_ORDER 형식이며 기본키.',
    NOTE_ID            COMMENT '소속 게시글 식별자. KEY_MEETING_NOTE.NOTE_ID에 연결.',
    SECTION_ORDER      COMMENT '게시글 내 구간 순서.',
    END_DT             COMMENT '기준 주차 종료일(일요일)',
    WEEK_START         COMMENT '기준 주차 시작일(월요일) = END_DT - 6일. V_TREND_*.WEEK_START 와 같은 기준',
    ISO_YEAR           COMMENT '기준 주차 ISO 연도. V_TREND_*·V_MUSINSA_RANKING(주간)의 ISO_YEAR 와 조인',
    ISO_WEEK           COMMENT '기준 주차 ISO 주차. V_TREND_*·V_MUSINSA_RANKING(주간)의 ISO_WEEK 와 조인',
    POSTED_AT          COMMENT '원본 Teams 게시 시각. 업무 기준 주차는 END_DT로 관리.',
    SECTION_TITLE      COMMENT '목차 번호를 제거한 원문 제목. 상위·하위 제목은 /로 구분.',
    DOMAIN_CODE        COMMENT '구간의 핵심 업무 주제 코드. BRAND_STRATEGY(브랜드 전략), PERFORMANCE(실적), MARKET_TREND(시장 동향), PRODUCT(상품), MARKETING(마케팅), RETAIL(매장), PRODUCT_OPERATIONS(상품 운영), DATA_AI(데이터·AI), OTHER(기타) 중 1개.',
    DOMAIN_NAME        COMMENT 'DOMAIN_CODE 한글명(브랜드 전략·실적·시장 동향·상품·마케팅·매장·상품 운영·데이터·AI·기타)',
    CATEGORY_CODES     COMMENT '관련 제품군 코드 배열. OUTER, INNER, BOTTOM, SHOES, BAG, HEADWEAR, ACC_ETC, ALL(-> 전사·브랜드 공통 내용).. 다른 뷰의 ITEM_GROUP(OUTER·INNER·BOTTOM·Headwear·Shoes·Bag·Acc_etc)과는 대소문자가 달라 UPPER(ITEM_GROUP) 로 비교. 필터 예: ARRAY_CONTAINS(''OUTER''::VARIANT, CATEGORY_CODES)',
    SUBCATEGORY_CODES  COMMENT '관련 사내 세부 품목 코드 배열. 특정 품목을 지정하지 않으면 빈 배열 [].. MLB 품번 아이템 코드(DJ·TR·WJ 등). 일부는 V_TREND_ITEM·V_MUSINSA_*·V_BRAND_PRODUCT 의 ITEM_CODE 와 같은 값이고, 에이전트 분류에 없는 세부 코드도 있음',
    SECTION_TEXT       COMMENT '해당 구간의 원문 본문. (AI 요약문 X)',
    ATTACHMENTS        COMMENT '구간 관련 첨부 목록. [{file_name: 원본 파일명, url: 기존 OneDrive/SharePoint 링크}] 형식이며 연결된 첨부가 없으면 [].',
    ATTACHMENT_COUNT   COMMENT 'ATTACHMENTS 첨부 개수(없으면 0)',
    SOURCE_URL         COMMENT '원본 Teams 게시글 링크.'
)
COPY GRANTS
COMMENT = '[용도] 회장님 Key Meeting Note(Teams) 게시글을 주제별 구간으로 나눈 MLB DNA 원문. 주차·업무 주제·제품군·품목으로 회의 내용을 찾을 때 사용. [1행 =] 게시글 안 구간 1개(SECTION_ID = NOTE_ID:SECTION_ORDER). [포함 조건] 원본 전체. [주의] SECTION_TEXT 는 원문(AI 요약 아님). 한 구간이 여러 제품군·품목에 걸칠 수 있어 CATEGORY_CODES·SUBCATEGORY_CODES 는 배열(LATERAL FLATTEN 또는 ARRAY_CONTAINS 로 필터). CATEGORY_CODES 의 ALL 은 전사·브랜드 공통 내용. [조인 키] NOTE_ID → V_KEY_MEETING_NOTE(게시글 전체 원문) / ISO_YEAR·ISO_WEEK → V_TREND_*·V_MUSINSA_RANKING / SUBCATEGORY_CODES 값 → 다른 뷰 ITEM_CODE. [갱신] 주간 Key Meeting Note 정제 시. [원본] FNF.ORG_MLB_AX.MLB_DNA + KEY_MEETING_NOTE'
AS
/*
  MLB DNA 구간에 게시 시각·원문 링크·주차 키·주제 한글명·첨부 개수를 붙임.
  게시글 전체 원문(BODY_TEXT)은 길어서 V_KEY_MEETING_NOTE 에 따로 둠.
*/
SELECT
    d.SECTION_ID,
    d.NOTE_ID,
    d.SECTION_ORDER,
    d.END_DT,
    DATEADD(DAY, -6, d.END_DT)              AS WEEK_START,
    YEAROFWEEKISO(d.END_DT)                 AS ISO_YEAR,
    WEEKISO(d.END_DT)                       AS ISO_WEEK,
    n.POSTED_AT,
    d.SECTION_TITLE,
    d.DOMAIN_CODE,
    CASE d.DOMAIN_CODE WHEN 'BRAND_STRATEGY' THEN '브랜드 전략' WHEN 'PERFORMANCE' THEN '실적' WHEN 'MARKET_TREND' THEN '시장 동향' WHEN 'PRODUCT' THEN '상품' WHEN 'MARKETING' THEN '마케팅' WHEN 'RETAIL' THEN '매장' WHEN 'PRODUCT_OPERATIONS' THEN '상품 운영' WHEN 'DATA_AI' THEN '데이터·AI' WHEN 'OTHER' THEN '기타' END  AS DOMAIN_NAME,
    d.CATEGORY_CODES,
    d.SUBCATEGORY_CODES,
    d.SECTION_TEXT,
    d.ATTACHMENTS,
    COALESCE(ARRAY_SIZE(d.ATTACHMENTS), 0)  AS ATTACHMENT_COUNT,
    n.SOURCE_URL
FROM FNF.ORG_MLB_AX.MLB_DNA AS d
LEFT JOIN FNF.ORG_MLB_AX.KEY_MEETING_NOTE AS n
  ON n.NOTE_ID = d.NOTE_ID;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_MLB_DNA TO ROLE S_R_ORG_MLB_AX;
