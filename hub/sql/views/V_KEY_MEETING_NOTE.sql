-- V_KEY_MEETING_NOTE: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_KEY_MEETING_NOTE (
    NOTE_ID        COMMENT '원본 Teams 게시글 식별자이며 기본키. MLB_DNA.NOTE_ID와 연결.',
    END_DT         COMMENT '기준 주차 종료일(일요일)',
    WEEK_START     COMMENT '기준 주차 시작일(월요일) = END_DT - 6일. V_TREND_*.WEEK_START 와 같은 기준',
    ISO_YEAR       COMMENT '기준 주차 ISO 연도. V_TREND_*·V_MUSINSA_RANKING(주간)의 ISO_YEAR 와 조인',
    ISO_WEEK       COMMENT '기준 주차 ISO 주차. V_TREND_*·V_MUSINSA_RANKING(주간)의 ISO_WEEK 와 조인',
    POSTED_AT      COMMENT '원본 Teams 게시 시각. 업무 기준 주차는 END_DT로 관리.',
    SOURCE_URL     COMMENT '원본 Teams 게시글 링크.',
    SECTION_COUNT  COMMENT '이 게시글에서 나온 MLB DNA 구간 수(V_MLB_DNA 행 수)',
    DOMAIN_CODES   COMMENT '이 게시글 구간들의 업무 주제 코드 목록(중복 제거 배열). 값 뜻은 V_MLB_DNA.DOMAIN_CODE',
    BODY_TEXT      COMMENT '게시글 전체 원문. (AI 요약문 X)'
)
COPY GRANTS
COMMENT = '[용도] 회장님 Key Meeting Note(Teams) 게시글 전체 원문. 회의 전체 맥락 확인·출처 추적용. [1행 =] 게시글 1개(NOTE_ID), 주차(END_DT)당 보통 1개. [포함 조건] 원본 전체. [주의] BODY_TEXT 는 원문 전체(평균 약 4,500자, AI 요약 아님). 주제·품목별 검색은 구간 단위인 V_MLB_DNA 가 편함. [조인 키] NOTE_ID → V_MLB_DNA / ISO_YEAR·ISO_WEEK → V_TREND_*·V_MUSINSA_RANKING. [갱신] 주간 Key Meeting Note 정제 시. [원본] FNF.ORG_MLB_AX.KEY_MEETING_NOTE'
AS
/*
  Key Meeting Note 게시글 원문 + 주차 키 + 이 게시글의 DNA 구간 수·주제 목록.
*/
SELECT
    n.NOTE_ID,
    n.END_DT,
    DATEADD(DAY, -6, n.END_DT)    AS WEEK_START,
    YEAROFWEEKISO(n.END_DT)       AS ISO_YEAR,
    WEEKISO(n.END_DT)             AS ISO_WEEK,
    n.POSTED_AT,
    n.SOURCE_URL,
    COALESCE(s.SECTION_COUNT, 0)  AS SECTION_COUNT,
    s.DOMAIN_CODES,
    n.BODY_TEXT
FROM FNF.ORG_MLB_AX.KEY_MEETING_NOTE AS n
LEFT JOIN (
    SELECT NOTE_ID, COUNT(*) AS SECTION_COUNT, ARRAY_AGG(DISTINCT DOMAIN_CODE) AS DOMAIN_CODES
    FROM FNF.ORG_MLB_AX.MLB_DNA
    GROUP BY NOTE_ID
) AS s
  ON s.NOTE_ID = n.NOTE_ID;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_KEY_MEETING_NOTE TO ROLE S_R_ORG_MLB_AX;
