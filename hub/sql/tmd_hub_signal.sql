-- TMD 허브 테이블 (세로형). 에이전트가 늘어도 컬럼은 그대로, SOURCE 값만 새로 쓴다.
-- P0: 에이전트 상태(METRIC = 'status.*') · P1~: 신호(트렌드·시장·경쟁사·실적 점수)
CREATE TABLE IF NOT EXISTS FNF.ORG_MLB_AX.TMD_HUB_SIGNAL (
  RUN_ID        VARCHAR       COMMENT '허브 실행 ID (YYYYMMDD_HHMM)',
  WEEK_START    DATE          COMMENT 'ISO 주 시작일(월요일)',
  SOURCE        VARCHAR       COMMENT '에이전트 id (hub/registry/agents/<id>.json)',
  ITEM_CODE     VARCHAR       COMMENT 'MLB 아이템 코드 (DJ, JP, RUNNER …)',
  DESIGN_TYPE   VARCHAR       COMMENT '온톨로지 디자인 타입 키 (design_type.jacket.puffer_jacket …)',
  ATTR_AXIS     VARCHAR       COMMENT '온톨로지 속성 축 (silhouette, fit, visible_material …)',
  ATTR_TERM     VARCHAR       COMMENT '온톨로지 속성 값 (cropped, relaxed …)',
  LIFESTYLE5    VARCHAR       COMMENT '27FW 라이프스타일 5분류 (Wellness/Oldmoney/Street/Outdoor/Sportive)',
  REGION        VARCHAR       COMMENT 'KOR / CHN / SEA / TTL',
  METRIC        VARCHAR       COMMENT '지표 이름 (status.state, engagement_wow, top20_count …)',
  VALUE         FLOAT         COMMENT '지표 값',
  DETAIL        VARIANT       COMMENT '부가 정보(JSON)',
  EVIDENCE_URL  VARCHAR       COMMENT '근거 화면 주소',
  LOADED_AT     TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP() COMMENT '적재 시각'
) COMMENT = 'Total Merchandising Agent 허브 — 에이전트 상태와 공통 라벨(아이템·디자인 타입·속성·라이프스타일) 기준 신호';
