# 무신사 MLB 라벨 표에 핏 넣기 (스테이징과 dry-run까지)

## 왜 하는가

TMD 카테고리 AI가 무신사 순위 상품을 MLB 기획표 칼럼값으로 묶어 "시장 판매" 근거로 쓴다. 지금 `FNF.ORG_MLB_AX.MUSINSA_PRODUCT_MLB_LABEL`에는 핏 칼럼(`FIT_INFO1`)이 한 행도 없다. 그래서 무신사 근거는 넥·기장·그래픽만 쓸 수 있고, 핏은 티몰 근거만 쓴다. 티몰 표(`TMALL_PRODUCT_MLB_LABEL`)에는 `FIT_INFO1`이 있다.

## 할 일

1. 무신사 상품의 사진 판정 결과에 들어 있는 핏·실루엣 값(공통 라벨 v8의 silhouette·fit 속성)을 아이템별 MLB 기획표의 `FIT_INFO1` 값으로 옮기는 대응표를 만든다. 기존 MLB 라벨 대응(`handoff/2026-12-24_mlb-label-load/`의 대응 규칙과 사용자 결정 `20_user_decisions_mlb_mapping.md` 반영분)과 같은 방식, 같은 파일 구조를 따른다.
2. `MLB_VALUE`는 아이템별 기획표 원문 표기 그대로 쓴다(예: Comfortable, Semi Over, Over, Slim, Wide, Straight). 기획표에 그 아이템의 핏 값 목록이 없으면 그 아이템은 만들지 않는다.
3. 공통 라벨 값 하나가 MLB 핏 값 하나로만 갈 때만 `mapped`로 둔다. 후보가 둘 이상이면 억지로 고르지 않는다. 그 조합은 `ambiguous`로 남기고 `handoff/2026-12-24_mlb-label-load/fit_ambiguous.json`에 아이템, 공통 라벨 값, MLB 후보 값들, 해당 상품 수, 예시 상품 3개(상품 번호와 사진 경로)를 적는다. TMD가 사용자에게 화면으로 보여 주고 정한다.
4. 사진 판정에 핏 값이 없는 상품은 비워 둔다. 새로 사진을 판정하지 않는다. 기존 값을 지우거나 다른 칼럼 행을 바꾸지 않는다.
5. 적재 스크립트의 dry-run까지만 실행한다. `--apply`는 하지 않는다(TMD가 검토한 뒤 실행한다). 표에 새 열은 필요 없다. 새 열이나 새 표가 필요해 보이면 만들지 말고 보고서에 이유를 적는다.

## 보고서

`handoff/2026-12-24_mlb-label-load/06_codex_report.md`에 적는다.

- 아이템별로 `mapped` 행 수와 상품 수, `ambiguous` 조합 수와 상품 수, 핏 값이 없어 비운 상품 수
- 대응표 전체(아이템, 공통 라벨 값, MLB 값)
- dry-run 결과: 더해지는 행 수, 바뀌는 기존 행 수(0이어야 한다), 검사 통과 여부
- TMD가 실행할 적재 명령 한 줄

문장은 주어와 목적어를 갖춘 쉬운 한국어로 쓰고, 라벨값은 원문 영어 표기 그대로 적는다.
