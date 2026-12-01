-- V_TREND_POST: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_TREND_POST (
    POST_ID                  COMMENT 'Instagram 미디어 ID(게시물 키). IG_TREND_ITEM.POST_ID와 조인',
    USERNAME                 COMMENT '인스타그램 계정명(@ 제외)',
    ACCOUNT_NAME             COMMENT '프로필 표시 이름',
    ACCOUNT_FOLLOWERS        COMMENT '계정 팔로워 수(최신 프로필 기준)',
    PERMALINK                COMMENT '게시물 링크',
    MEDIA_TYPE               COMMENT 'IMAGE / VIDEO / CAROUSEL_ALBUM',
    MEDIA_PRODUCT_TYPE       COMMENT 'FEED / REELS 등',
    PUBLISHED_AT_KST         COMMENT '게시 시각(KST)',
    PUBLISHED_DATE           COMMENT '게시일(KST)',
    ISO_YEAR                 COMMENT '게시 주 ISO 연도(KST, 월요일 시작). MUSINSA_RANKING.ISO_YEAR와 조인',
    ISO_WEEK                 COMMENT '게시 주 ISO 주차. MUSINSA_RANKING.ISO_WEEK와 조인',
    WEEK_START               COMMENT '게시 주 월요일(KST)',
    CAPTION                  COMMENT '게시물 캡션 원문',
    LIKE_COUNT               COMMENT '좋아요 수(METRICS_OBSERVED_AT 시점 최신값)',
    COMMENTS_COUNT           COMMENT '댓글 수(최신값)',
    VIEW_COUNT               COMMENT '조회 수(영상만, 없으면 NULL)',
    ENGAGEMENT_TOTAL         COMMENT 'LIKE_COUNT + COMMENTS_COUNT. 반응 합계는 이 테이블에서 계산',
    ENGAGEMENT_RATE          COMMENT 'ENGAGEMENT_TOTAL / 수집 시 팔로워 수',
    FOLLOWERS_AT_COLLECTION  COMMENT '반응 수치 수집 시 계정 팔로워 수',
    METRICS_OBSERVED_AT      COMMENT '반응 수치 관측 시각(KST). 원천에 없으면 NULL',
    METRICS_HISTORY          COMMENT '반응 수치 이력 [{observed_at, like_count, comments_count, view_count, followers}]. 관측 시각이 바뀔 때마다 추가',
    ASSET_COUNT_TOTAL        COMMENT '캐러셀 전체 이미지 수(6번째 이후 포함)',
    ASSET_COUNT_LABELED      COMMENT '라벨 대상 이미지 수(캐러셀 제한 이전 게시물은 5 초과 가능)',
    ASSET_COUNT_SKIPPED      COMMENT '캐러셀 5장 제한으로 라벨하지 않은 이미지 수',
    ASSET_COUNT_FASHION      COMMENT '최종 판정 결과 아이템이 1개 이상인 이미지 수',
    COVER_MEDIA_URL          COMMENT '대표(첫) 이미지 CloudFront URL(S3 보관 전이면 NULL)',
    ASSETS                   COMMENT '이미지 목록 [{asset_id, asset_index, media_type, base_status, detail_status, is_label_final, item_count, is_archived, s3_object_key, media_url, source_sha256, source_bytes, width, height, is_released}]',
    ITEM_CODES               COMMENT '게시물에 나온 집계용 아이템 코드 목록(최종 라벨, 중복 제거)',
    DESIGN_TYPES             COMMENT '게시물에 나온 트렌드 대상 디자인 타입 목록(중복 제거)',
    LOADED_AT                COMMENT 'Snowflake 적재 시각(KST)'
)
COPY GRANTS
COMMENT = '[용도] 트렌드 대시보드가 모니터링하는 인스타그램 계정의 게시물과 반응 수치. [1행 =] 게시물 1개(POST_ID). [포함 조건] 모든 이미지 라벨이 확정(IS_LABEL_FINAL)되고 공개 대시보드에 포함(IS_RELEASED)된 게시물만. [조인 키] POST_ID → V_TREND_ITEM.POST_ID / ISO_YEAR·ISO_WEEK → V_MUSINSA_RANKING(주간). [주의] 반응 합계(좋아요·댓글)는 이 뷰에서 SUM 한다. LIKE_COUNT 등은 METRICS_OBSERVED_AT 시점 최신값. [갱신] 트렌드 에이전트 동기화 때마다(MERGE, 빠진 게시물은 삭제). [원본] FNF.ORG_MLB_AX.IG_TREND_POST'
AS
/*
  트렌드 대시보드(Trend_dashboard) 게시물 중 라벨 확정·공개분만.
  뺀 컬럼: LABEL_STAGE·IS_LABEL_FINAL·IS_RELEASED(조건으로 고정)·SYNC_ID.
*/
SELECT
    p.POST_ID,
    p.USERNAME,
    p.ACCOUNT_NAME,
    p.ACCOUNT_FOLLOWERS,
    p.PERMALINK,
    p.MEDIA_TYPE,
    p.MEDIA_PRODUCT_TYPE,
    p.PUBLISHED_AT_KST,
    p.PUBLISHED_DATE,
    p.ISO_YEAR,
    p.ISO_WEEK,
    p.WEEK_START,
    p.CAPTION,
    p.LIKE_COUNT,
    p.COMMENTS_COUNT,
    p.VIEW_COUNT,
    p.ENGAGEMENT_TOTAL,
    p.ENGAGEMENT_RATE,
    p.FOLLOWERS_AT_COLLECTION,
    p.METRICS_OBSERVED_AT,
    p.METRICS_HISTORY,
    p.ASSET_COUNT_TOTAL,
    p.ASSET_COUNT_LABELED,
    p.ASSET_COUNT_SKIPPED,
    p.ASSET_COUNT_FASHION,
    p.COVER_MEDIA_URL,
    p.ASSETS,
    p.ITEM_CODES,
    p.DESIGN_TYPES,
    p.LOADED_AT
FROM FNF.ORG_MLB_AX.IG_TREND_POST AS p
WHERE p.IS_LABEL_FINAL
  AND p.IS_RELEASED;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_TREND_POST TO ROLE S_R_ORG_MLB_AX;
