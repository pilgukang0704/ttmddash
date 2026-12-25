# 무신사 MLB 핏 — 사용자 결정 반영 (dry-run까지)

사용자가 06 보고서의 애매한 핏 43조합에 답했다. 결정 파일은 `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\49_user_decisions_musinsa_fit.json`이다. 무신사 공통 라벨 `fit.regular`는 MLB `Comfortable`, `fit.relaxed`는 `Semi Over`, `fit.oversized`는 `Over`로 대응한다.

## 할 일

1. `fit_ambiguous.json`의 43조합에 사용자 결정을 적용한다. 사용자가 고른 MLB 값이 그 품목의 후보(`mlb_candidates`, 곧 그 품목 기획표에 있는 원문)에 있으면 그 원문 표기 그대로 `FIT_INFO1`에 넣고 상태를 `mapped`로 바꾼다. 후보에 없으면 그 조합은 값을 넣지 않고 지금 상태로 두며, 보고서에 품목·공통 라벨값·상품 수·후보를 적는다. 억지로 가까운 값을 고르지 않는다.
2. 이 대응은 사용자 확인값이다. 46번에서 만든 승인 설정과 같은 방식으로 설정 파일에 고정해, 이후 미리보기와 새로 들어오는 상품에도 같은 대응이 적용되게 한다.
3. 기존에 값이 있는 `FIT_INFO1` 1,959행과 다른 칼럼 행은 바꾸지 않는다. 추가·삭제는 0행이어야 한다.
4. dry-run, 테스트, Snowflake 읽기 검증까지 한다. 실제 적재는 하지 않는다. TMD가 검토한 뒤 실행한다.

## 보고서

`handoff/2026-12-24_mlb-label-load/08_codex_report.md`에 적는다: 품목별 채우는 행 수, 값별 행 수, 후보에 없어 남긴 조합 표, 변경·추가·삭제 행 수, 검증 결과, TMD가 실행할 적재 명령(run-dir과 SHA 포함). 문장은 주어와 목적어를 갖춘 쉬운 한국어로 쓰고, 라벨값은 원문 표기 그대로 적는다.
