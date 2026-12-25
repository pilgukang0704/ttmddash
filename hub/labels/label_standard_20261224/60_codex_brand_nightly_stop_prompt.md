# Brand 정기 수집이 9분 만에 멈춘 원인 확인과 수정 (2026-12-25 총괄)

## 일어난 일
- 사용자가 정기 수집을 지금 돌리라고 해서 총괄이 19:10에 예약 작업 `Brand_Nightly_Collection`을 시작했다.
- 수집은 19:19에 `END INTERRUPTED sent=15`로 끝났다. 세션은 `output/brand_rounds/2026-12-24/nightly_sessions/efe57a3a496442b0be5f392a964fec18`이다.
- 수집을 맡은 Codex의 마지막 말: "The supplied launcher queued an On Running CDN worker outside the Chrome-only scope. The worker stopped locally before downloading any media." `chrome.jsonl`의 19:18 줄에 `CDN_DISPATCH`(On Running, QUEUED)가 있다.
- 같은 날 07:00~14:14 실행은 `TIME_WINDOW_COMPLETE sent=793`으로 끝까지 돌았다.

## 할 일
1. `CDN_DISPATCH`가 승인된 수집 흐름에 들어 있는지 코드와 `AGENTS.md`, 저장된 브랜드별 중지 기준으로 확인한다. 07:00 실행에서도 같은 일이 있었는지 그 세션의 `chrome.jsonl`로 확인한다.
2. 승인된 흐름이 맞으면, `scripts/brand_nightly_collection.ps1`의 지시문이 이 동작을 승인된 흐름으로 분명히 말하게 고친다. 수집을 맡은 Codex가 "Use only this connected browser transport" 문장과 부딪힌다고 보고 멈추지 않게 한다. 승인된 흐름이 아니면 실행기가 그 작업을 띄우지 않게 고치고 이유를 보고서에 적는다.
3. 이번에 멈추면서 On Running 작업이나 다른 상태 파일이 어중간하게 남았는지 확인하고, 남았으면 다음 실행이 이어받을 수 있게 정리한다.
4. 테스트를 돌리고 `scripts/brand_nightly_collection_control.py preflight`가 `READY`인지 확인한다.
5. 고친 뒤 직접 수집을 시작하지 않는다. 총괄이 예약 작업을 다시 시작한다.

## 지킬 것
- 사이트 차단을 우회하지 않는다. 403·429·챌린지·로그인 화면에서 멈추는 기준은 그대로 둔다. Chanel·Adidas·Salomon·TTUDEMENT·DESCENTE는 요청하지 않는다.
- 공개, Snowflake 적재, 예약 작업 등록·변경은 하지 않는다.
- 보고서는 `handoff/2026-12-24_label-standard/13_codex_report.md`에 쉬운 한국어로 쓴다. 원인, 고친 파일, 테스트 결과, 총괄이 다음에 할 일을 적는다.
