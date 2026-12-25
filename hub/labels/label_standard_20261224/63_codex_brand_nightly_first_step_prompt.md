# Brand 정기 수집 — 첫 단계가 막힌 문제 수정 (2026-12-25 총괄)

13번 보고서대로 총괄이 19:31에 예약 작업을 다시 시작했다. 수집은 19:32에 `END INTERRUPTED sent=0`으로 끝났다. 세션은 `output/brand_rounds/2026-12-24/nightly_sessions/ec550091e477400083a475c440c846af`이다.

## 원인
수집을 맡은 Codex의 자동 승인 검토가 첫 `nightly.step()` 호출을 거절했다. 거절 이유는 이렇다: "The user authorized another step only while the prior status is SLICE_COMPLETE, but the prior result showed no status, so proceeding lacks the required prerequisite."
고친 지시문의 "Keep calling nightly.step() while it returns SLICE_COMPLETE" 문장이 첫 단계에도 조건을 건 것으로 읽혔다. 준비 호출(`startNightlyCollection`)은 상태를 돌려주지 않는다. Codex 기록은 `~/.codex/sessions/2026/12/25/rollout-2026-12-25T19-31-19-*.jsonl`에 있다.

## 할 일
1. `scripts/brand_nightly_collection.ps1` 지시문을 고친다. 준비 호출이 오류 없이 끝나면 첫 `nightly.step()`을 부르는 것이 승인된 절차라고 분명히 적고, 그 뒤로는 상태가 `SLICE_COMPLETE`인 동안 반복한다고 적는다. 13번에서 넣은 HTTP·CDN 워커 설명은 그대로 둔다.
2. 지시문의 다른 문장도 같은 식으로 첫 호출이나 마무리 호출(`nightly.finish()`)을 막을 수 있는지 읽어 보고, 있으면 함께 고친다.
3. 이번 실행이 남긴 상태를 확인하고, 다음 실행이 이어받을 수 있는지 사전 점검으로 확인한다.
4. 수집은 시작하지 않는다. 총괄이 예약 작업을 다시 시작한다. 공개와 Snowflake 적재도 하지 않는다. 사이트 차단 기준과 요청 제외 브랜드는 그대로 둔다.

보고서는 `handoff/2026-12-24_label-standard/15_codex_report.md`에 쉬운 한국어로 짧게 쓴다.
