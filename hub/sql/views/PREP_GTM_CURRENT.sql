-- PREP_GTM_CURRENT: 생성기 build_view_sql.py 가 만든 파일. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.PREP_GTM_CURRENT (
    UPLOAD_ID              COMMENT '업로드 회차 ID(UUID). 업로드 버튼 1회 = 1개 ID',
    SOURCE_KEY             COMMENT '원천 구분 키. GTM 캘린더 매크로 = MLB_GTM_CALENDAR',
    BRD_CD                 COMMENT '브랜드 코드 (M = MLB)',
    SESN                   COMMENT '시즌 코드 (예: 27S, 27F, 28S)',
    SEASON_LABEL           COMMENT '시즌 시트명 (27SS, 27SS 2nd TS, 27FW, 27FW 2nd TS, 28SS, 28SS 2nd TS, Spot)',
    TEAM_CD                COMMENT '파이프라인 코드: outer, inner, bottom, sweater, denim, headwear, bag, shoes, acc_etc / common = 시즌 기준일정(공통)',
    TEAM_NM                COMMENT '파이프라인 표시명 (Outer ... Shoes, ACC_ETC, 시즌 기준일정)',
    LANE_CD                COMMENT '입력 블록 코드. 파이프라인 행은 TEAM_CD와 같고, 공통 일정은 shared_<TRACK_CD>',
    LANE_NM                COMMENT '입력 블록 이름 (공통 일정 구역명 등)',
    FUNCTION_NM            COMMENT '담당 기능: Team, MD, Design, Fabric, Sourcing, Chn / SEA, Cate Oper / MKT',
    EVENT_DATE             COMMENT '일정 날짜 (시즌 시트 A열 날짜)',
    WEEK_START_DATE        COMMENT 'EVENT_DATE가 속한 주의 월요일',
    TASK_TEXT              COMMENT '업무 내용. 셀 안 줄바꿈 한 줄 = 1행',
    DATE_NOTE              COMMENT '날짜 비고 (현재 미사용)',
    SOURCE_SHEET           COMMENT '원천 엑셀 시트명',
    SOURCE_CELL            COMMENT '원천 엑셀 셀 주소 (예: DV120)',
    SOURCE_ROW             COMMENT '원천 엑셀 행 번호',
    SOURCE_COL             COMMENT '원천 엑셀 열 번호 (ACC_ETC = 126~138)',
    HEADER_TEXT            COMMENT '원천 열 머리글 (파이프라인/기능)',
    FILL_COLOR             COMMENT '원천 셀 배경색 #RRGGBB (노랑 #FFF2CC 등은 가안 표시)',
    FONT_BOLD              COMMENT '원천 셀 굵게 여부',
    SOURCE_FILE            COMMENT '업로드에 사용한 파일명. 별도 프로세스 업로드라 임시 사본명 snapshot.xlsm 으로 기록됨',
    SOURCE_URL             COMMENT '원본 통합문서 SharePoint 주소',
    UPLOADED_AT            COMMENT '업로드 시각 (TIMESTAMP_NTZ, UTC 기준 값. 한국 시간 = +9시간)',
    TASK_ID                COMMENT '업무 고유 ID. 업로드 회차가 바뀌어도 같은 업무는 같은 ID 유지',
    END_DATE               COMMENT '종료일 (현재 EVENT_DATE와 동일한 하루 일정)',
    IS_DONE                COMMENT '완료 체크 여부 (셀 체크박스)',
    IS_DRAFT               COMMENT '가안 여부 (노란 입력)',
    TRACK_CD               COMMENT '일정 트랙: MAIN, SECOND(2nd TS), SECOND_2, MAIN_ADD, MAIN_NEW, Q2',
    MILESTONE              COMMENT '주요 마일스톤 구분 (수주회, 품평, 품평1차, 품평2차). 해당 없으면 빈 값',
    ORIGIN_KIND            COMMENT '일정 출처 유형: USER(직접 입력), EXCEL, REFERENCE_DRAFT, REFERENCE_EXPANSION, PIPELINE_SPLIT, HTML_TABLE, HTML_NOTE',
    ORIGIN_REF             COMMENT '출처 근거 설명 (최대 2,000자)',
    ORIGINAL_SEASON_LABEL  COMMENT '최초 자료상의 시즌 라벨 (예: 28SS 가안, 27SS 원본 전개)',
    COMPLETION_STATUS      COMMENT '완료 상태 텍스트 (완료 / 완료 미확인)'
)
COPY GRANTS
COMMENT = '[용도] MLB GTM 캘린더(시즌별 파이프라인·기능별 업무 일정)의 현재 최신본. 일정 조회는 이 뷰를 쓴다. [1행 =] 업무 셀 안 한 줄(TASK_TEXT 1개). 같은 업무는 TASK_ID 가 회차와 무관하게 유지. [포함 조건] SOURCE_KEY 별 가장 최근 업로드 회차(UPLOADED_AT 최신, 같으면 UPLOAD_ID 큰 값) 전체 스냅샷만. 과거 회차 이력은 원본 PREP_GTM. [주의] UPLOADED_AT 은 UTC 값(한국 시간 = +9시간). 노란 셀(IS_DRAFT)은 가안. TEAM_CD = common 은 시즌 공통 기준일정. [조인 키] SESN(27S·27F·28S) → 사내 시즌 코드 / TEAM_CD → 파이프라인(outer·inner·bottom·…). [갱신] SharePoint ''MLB GTM Calendar_macro.xlsm'' 매크로 업로드 버튼 1회마다. [원본] FNF.ORG_MLB_AX.PREP_GTM'
AS
/*
  GTM 캘린더 업로드 이력(PREP_GTM)에서 원천(SOURCE_KEY)별 최신 업로드 회차만 남긴다.
  2026-12 정리: 동작은 이전 정의와 같고, 줄 정리 + 뷰·컬럼 설명만 추가.
*/
SELECT
    g.UPLOAD_ID,
    g.SOURCE_KEY,
    g.BRD_CD,
    g.SESN,
    g.SEASON_LABEL,
    g.TEAM_CD,
    g.TEAM_NM,
    g.LANE_CD,
    g.LANE_NM,
    g.FUNCTION_NM,
    g.EVENT_DATE,
    g.WEEK_START_DATE,
    g.TASK_TEXT,
    g.DATE_NOTE,
    g.SOURCE_SHEET,
    g.SOURCE_CELL,
    g.SOURCE_ROW,
    g.SOURCE_COL,
    g.HEADER_TEXT,
    g.FILL_COLOR,
    g.FONT_BOLD,
    g.SOURCE_FILE,
    g.SOURCE_URL,
    g.UPLOADED_AT,
    g.TASK_ID,
    g.END_DATE,
    g.IS_DONE,
    g.IS_DRAFT,
    g.TRACK_CD,
    g.MILESTONE,
    g.ORIGIN_KIND,
    g.ORIGIN_REF,
    g.ORIGINAL_SEASON_LABEL,
    g.COMPLETION_STATUS
FROM FNF.ORG_MLB_AX.PREP_GTM AS g
QUALIFY DENSE_RANK() OVER (
    PARTITION BY g.SOURCE_KEY
    ORDER BY g.UPLOADED_AT DESC, g.UPLOAD_ID DESC
) = 1;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.PREP_GTM_CURRENT TO ROLE S_R_ORG_MLB_AX;
