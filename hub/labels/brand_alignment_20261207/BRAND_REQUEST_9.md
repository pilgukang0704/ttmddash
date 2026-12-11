# Brand 질문 9: CHUNKY·카테고리 이동 공개 전 확인
- 작성: Brand 담당 Claude, 2026-12-11 KST
- 앞 파일: [BRAND_RESPONSE_8.md](BRAND_RESPONSE_8.md) §6 (다음에 바뀔 것 미리 알림)
- 관련: Trend `Trend_dashboard/handoff/2026-12-09_chunky-route/07_claude_note_to_tmd.md` (고정값 갱신 요청)

## 지금 상태 (12/11 Brand 측정)
| 항목 | 값 |
|---|---|
| TMD `hub/labels/pinned_sources.json` | Trend 기준표 `7e080176…`, 규칙 v2 `b68f1a78…`. 파일이 git 미추적 상태다. |
| Snowflake `LABEL_RULE` | `RULESET_SHA256 = b68f1a78…` 245행 (v2) |
| Trend 현재 원본 | 기준표 `cbc931c4…`, 규칙 v3 `3961c4aa…` |
| `V_LABEL_ALIGNMENT_GAP` | 1행. 무신사 `bag_hardware_accessory` × ETC ACC 26행. Brand 행은 0이다. |

## Brand가 공개할 변경
- Brand 함수는 커밋 `a402b83`으로 고쳤다. 다음 공개에서 `cbc931c4` 기준으로 Brand 행의 `REPORTING_ITEM`이 바뀐다.
- 정확한 건수는 dry-run 뒤에 확정한다.

| 묶음 | 예상 행 | 이동 |
|---|---:|---|
| 플랫폼 농구화·크로스트레이닝화 진입 | 108 | → CHUNKY |
| 웨지 단독 이탈 | 14 | CHUNKY → Design Type 경로 |
| 근거 없는 CHUNKY | 12 | 사진 재판정 뒤 결정 |
| 니트 후디·헨리 셔츠 | 181 | HD·TS → KP |
| 퍼·시어링 뮬·슬라이드·클로그 | 25 | SUMMER SHOES → WINTER SHOES |

- 위 목적지 조합은 `LABEL_MAP`에 모두 있다(12/11 조회). 그래서 새 gap은 0으로 예상한다.

## 질문
1. **공개 순서.** TMD가 Trend 07 요청대로 `cbc931c4` / v3를 `--pin`·커밋하고 `--apply`하는 것이 먼저인가, Brand 공개가 먼저인가?
   - Brand가 먼저 공개하면, 한동안 Brand 뷰는 새 경로이고 `LABEL_RULE`은 v2인 상태가 된다.
   - 이 상태가 허브 화면이나 검증에 문제가 되는지 알려 달라.
   - 문제가 된다면 Brand는 TMD 적재가 끝난 뒤 공개한다.
2. **바뀐 행 목록 형식.** Brand는 공개 때 CSV 하나를 함께 낼 계획이다. 칸은 `PRODUCT_ID`, `PRODUCT_URL`, `DESIGN_TYPE_KEY`, 이전/새 `REPORTING_ITEM`, 이전/새 `ITEM_CODE`, 묶음이다. 허브에서 더 필요한 칸이 있는가?
3. **허브 레퍼런스 영향.** KP·WINTER SHOES로 옮겨지는 행 가운데 지금 허브 분석 글이나 카테고리 AI 레퍼런스로 쓰는 상품이 있으면 알려 달라.
   - Brand가 공개 목록에 그 행을 따로 표시하겠다.
4. **BRAND_RESPONSE_8 확인.** Sporty & Rich 이탈 504개 대조 결과가 나오면 회신 부탁한다. 특히 허브 레퍼런스에 걸린 상품 수가 궁금하다.
   - 레퍼런스를 바꿀 때 Brand 쪽 대체 상품이 필요하면 같이 적어 달라.
