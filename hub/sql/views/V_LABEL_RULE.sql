-- V_LABEL_RULE: 손으로 쓴 뷰(생성기 대상 아님). 2026-12-09.
-- 라벨링 방법 조회용: LABEL_RULE 의 용어 목록을 펼쳐 ONTOLOGY_TERM 정의를 붙인다. 용어 없는 규칙도 1행.
CREATE OR REPLACE VIEW FNF.ORG_MLB_AX.V_LABEL_RULE (
    RULE_ID             COMMENT '규칙 키(LABEL_RULE.RULE_ID)',
    RULE_TYPE           COMMENT 'principle(일반 원칙) · scope(라벨 대상 범위) · confidence(신뢰도 기준) · not_visible(가려짐 처리) · vocab_gap(맞는 용어 없음) · routing(아이템 키 결정) · confusion_pair(혼동 쌍 구분법) · required_axis(아이템별 필수 속성 축) · aggregation(집계 규칙)',
    STAGE               COMMENT '적용 단계: base(아이템 나누기·아이템 키) · detail(Design Type·속성) · both',
    ITEM_GROUPS         COMMENT '적용 아이템 그룹 배열. ITEM_CODES 와 둘 다 NULL 이면 전체 적용',
    ITEM_CODES          COMMENT '적용 아이템 코드 배열. 필터: ARRAY_CONTAINS(''TS''::VARIANT, ITEM_CODES)',
    IS_GLOBAL           COMMENT '모든 아이템에 적용되는 규칙(ITEM_GROUPS·ITEM_CODES 둘 다 NULL)',
    AXIS                COMMENT '관련 라벨 축(NULL = 축 무관)',
    RULE_TEXT           COMMENT '규칙 본문(한국어)',
    DECIDING_FEATURE    COMMENT '사진에서 무엇을 보고 가르는가',
    FALLBACK            COMMENT '결정 특징이 안 보일 때 할 일',
    REQUIRED_AXIS_GROUP COMMENT 'required_axis 행: 이 중 하나만 채우면 되는 축 묶음',
    ENFORCEMENT         COMMENT 'check = 자동 검사로 거부 / judgment = 라벨러 판단',
    EVIDENCE            COMMENT '규칙 근거',
    DECIDED_ON          COMMENT '사용자 결정일',
    TERM_KEY            COMMENT '규칙에 나오는 용어 1개(ONTOLOGY_TERM.TERM_KEY, 소스 뷰 DESIGN_TYPE_KEY 와 같은 체계). 용어 없는 규칙은 NULL',
    TERM_ROLE           COMMENT 'preferred(조건이 보이면 이 용어) · alternative(짝 용어) · fallback(결정 특징이 안 보일 때) · forbidden_substitute(대신 쓰면 안 되는 용어)',
    TERM_CONDITION      COMMENT '이 용어를 고르는(또는 쓰지 않는) 조건',
    TERM_AXIS           COMMENT '용어의 축(ONTOLOGY_TERM.AXIS)',
    TERM_LABEL          COMMENT '용어 영문 표시명',
    TERM_DEFINITION     COMMENT '용어의 시각 판정 정의(ONTOLOGY_TERM.DEFINITION)',
    TERM_IS_RETIRED     COMMENT '신규 판정에서 쓰지 않는 폐기 용어',
    SOURCE_DOC          COMMENT '원문 위치',
    SOURCE_ANCHOR       COMMENT '원문 절 제목·상수',
    LOADED_AT           COMMENT '규칙 적재 시각(UTC)'
) COMMENT = '[용도] 라벨링 방법 조회. 판정 규칙(LABEL_RULE)에 용어 정의(ONTOLOGY_TERM)를 붙인 것 — "이 Design Type/아이템은 어떻게 판정하나". [1행 =] 규칙 × 규칙에 나오는 용어 1개(용어 없는 규칙은 1행, TERM_KEY NULL). [포함 조건] 전체. [집계 규칙] 규칙 수는 COUNT(DISTINCT RULE_ID). [조인 키] TERM_KEY → V_TREND_ITEM·V_BRAND_PRODUCT.DESIGN_TYPE_KEY / V_MUSINSA_PRODUCT.VLM_DESIGN_TYPE_KEY · ITEM_CODES(ARRAY_CONTAINS) → 소스 ITEM_CODE. [사용 예] 특정 아이템 규칙: WHERE IS_GLOBAL OR ARRAY_CONTAINS(''TS''::VARIANT, ITEM_CODES) OR ARRAY_CONTAINS(''INNER''::VARIANT, ITEM_GROUPS). [갱신] 조회 시 계산(원천 재적재 시 반영). [원본] FNF.ORG_MLB_AX.LABEL_RULE + ONTOLOGY_TERM'
AS
WITH x AS (
    SELECT r.*, f.value:term_key::VARCHAR AS TK, f.value:role::VARCHAR AS TROLE, f.value:condition::VARCHAR AS TCOND
    FROM FNF.ORG_MLB_AX.LABEL_RULE r,
         LATERAL FLATTEN(input => r.TERMS, outer => TRUE) f
)
SELECT x.RULE_ID, x.RULE_TYPE, x.STAGE, x.ITEM_GROUPS, x.ITEM_CODES,
       (x.ITEM_GROUPS IS NULL AND x.ITEM_CODES IS NULL) AS IS_GLOBAL,
       x.AXIS, x.RULE_TEXT, x.DECIDING_FEATURE, x.FALLBACK, x.REQUIRED_AXIS_GROUP, x.ENFORCEMENT, x.EVIDENCE, x.DECIDED_ON,
       x.TK AS TERM_KEY, x.TROLE AS TERM_ROLE, x.TCOND AS TERM_CONDITION,
       t.AXIS AS TERM_AXIS, t.LABEL AS TERM_LABEL, t.DEFINITION AS TERM_DEFINITION, t.IS_RETIRED AS TERM_IS_RETIRED,
       x.SOURCE_DOC, x.SOURCE_ANCHOR, x.LOADED_AT
FROM x
LEFT JOIN FNF.ORG_MLB_AX.ONTOLOGY_TERM t ON t.TERM_KEY = x.TK;

GRANT SELECT ON VIEW FNF.ORG_MLB_AX.V_LABEL_RULE TO ROLE S_R_ORG_MLB_AX;
