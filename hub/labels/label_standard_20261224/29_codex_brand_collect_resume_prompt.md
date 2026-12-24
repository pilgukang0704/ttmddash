TMD Claude의 지시다. `09_codex_report.md`를 검토했고 사진 재판정 후보(v8-photo)를 공개·적재했다. 이번 실행은 네트워크와 Chrome을 쓴다(사용자 승인: 2026-12-24). 수집 규칙은 `18_codex_brand_collect_prompt.md`와 AGENTS.md 그대로다. 차단을 우회하지 않고 403·429·챌린지·로그인 화면에서 멈춘다. Chanel·Adidas·Salomon·TTUDEMENT·DESCENTE는 요청하지 않는다.

## TMD가 실행한 결과 (2026-12-25)

- 구조·공개 관문·투영 검사 통과, dry-run `DRY_RUN_PASS`(예측 어긋남 0).
- S3 `S3_LIVE_BYTES_PASS` 42파일, CloudFront `CLOUDFRONT_LIVE_BYTES_PASS` 42파일.
- Snowflake `SYNCED`, upsert 65,617, index SHA 일치. 사후 허브 대조는 `WARNING`이고 남은 조합은 모두 한도 안이다: `silhouette.curved_fit` 89, `silhouette.tight_fit` 39, `fit.cropped_boxy` 18, `silhouette.oversized` 5, `silhouette.regular_fit` 4, `silhouette.loose_fit` 2, `SM × culottes` 2.
- `output/brand_rounds/2026-12-25-label-standard-v8-photo/staged/v8-photo/release_receipt.json`을 보고서의 명령대로 썼다.

## 할 일

1. 수집 기준본을 방금 공개한 v8-photo로 바꾼다. 로컬 커밋과 `handoff/LABEL_STATUS.json`(마지막 공개 시각, 열린 어긋남 159행)을 맞춘다.
2. 판정이 끝난 원본 156건을 보고서에 적은 순서로 원본 보관(S3 왕복·CloudFront 검증)한 뒤 신규 입장 후보로 스테이징한다. 공개와 Snowflake 적재는 하지 않고 TMD가 실행할 명령을 적는다.
3. 2026-12-24 라운드 수집을 이어 간다. 시간 한도 때문에 남은 브랜드부터 한다. Nike는 영수증의 다음 창(12월 26일 00:00 KST) 전에는 요청하지 않는다. 사이트 사정으로 멈춘 브랜드(CELINE, Matin Kim, Dior, Loewe, Adanola, Vuori)는 저장된 정지 근거를 바꾸는 새 사실이 없으면 다시 요청하지 않는다.
4. 이번 실행이 끝나기 전에 Chrome 작업 탭을 닫고, 닫았는지 확인한 결과를 적는다.
5. 매일 밤 12시 실행용 스크립트를 준비한다. Windows 작업 스케줄러가 부를 PowerShell 스크립트 하나(`scripts/` 아래)로, 한 번의 `codex exec`로 그날 수집을 이어 가게 한다. 스크립트는 다음을 지킨다.
   - 암호·키·토큰을 스크립트나 로그에 쓰지 않는다.
   - 이미 도는 수집이 있으면 새로 시작하지 않고 끝낸다.
   - 실행 로그를 날짜별 파일로 남긴다.
   - 공개와 Snowflake 적재는 하지 않는다. 사진 판정까지만 스테이징한다.
   - 작업 스케줄러 등록은 하지 않는다. TMD가 등록한다. 등록에 쓸 실행 파일, 인자, 작업 폴더를 보고서에 적는다. Chrome을 쓰므로 사용자가 로그온한 상태에서만 도는지, 로그온 없이도 도는지 확인한 사실을 적는다.

## 보고

`handoff/2026-12-24_crawl-settings/05_codex_report.md`: 브랜드별 수집 결과 표, 원본 보관 결과, 신규 입장 후보, 밤 12시 스크립트 경로와 등록 정보, TMD가 실행할 명령. 핵심만 짧게 답하고 멈춘다.
