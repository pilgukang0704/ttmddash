TMD Claude의 지시다. 사용자 지시(2026-12-24: 모든 에이전트를 같은 규칙·같은 엔진으로 정렬, 멈추지 말고 끝까지)에 따른 Brand v8 정렬이다. AGENTS.md를 따른다. 네트워크는 쓰지 않는다. 공개와 Snowflake 적재는 TMD가 검토한 뒤 직접 한다.

## 읽을 것

- `C:/Users/AC1122/Desktop/FNF_DATA/Trend_dashboard/handoff/2026-12-24_label-standard-v8/06_v8_consumer_notice.md`
- `C:/Users/AC1122/Desktop/FNF_DATA/Total_Merchandising_Dashboard/hub/labels/label_standard_20261224/16_user_decisions_v8_boundaries.md` (사용자 경계 결정 15개)
- `…/label_standard_20261224/12_user_decisions_brand_culottes.md` (큐롯 2차 결정 17행: `bermuda_shorts` 5행, 와이드 팬츠 5행, `wide_leg_jeans` 1행, 그대로 6행)
- `…/label_standard_20261224/08_user_decisions_brand_ambiguous.md` (1차 결정 중 와이드 용어가 없어 적용하지 못한 7행)

허브가 v8 기준으로 지금 세는 Brand 어긋남:
- 폐기 용어: `sheath_skirt` SK 204행·DS 14행(→ `column_skirt`), `flight_jacket` JP 25행·DJ 1행(→ `bomber_jacket`), `topcoat` CT 8행·`greatcoat` CT 1행(사진 재판정), `chemise_dress` OP 2행(→ `shift_dress`), `pinafore_dress` OP 2행(→ `jumper_dress`)
- 폐기 속성: `silhouette.oversized` 243행(→ `fit.oversized`), `fit.cropped_boxy` 213행, `silhouette.regular_fit` 92행(→ `fit.regular`), `silhouette.curved_fit` 89행, `silhouette.tight_fit` 40행, `silhouette.loose_fit` 12행(→ `fit.relaxed`), `visible_material.metallic` 1행(→ `finish.metallic`)
- 허용되지 않는 조합: `culottes` × SM 7행, `snap_front_jacket` × DK 1행, `basketball_jersey` × TK 1행

## 할 일

1. Brand가 고정해 쓰는 Trend 기준표·규칙·엔진을 v8로 올리고 Brand 확장 용어와 충돌이 없는지 검사한다.
2. 기계 이관: 대체 용어가 정해진 폐기 용어와 폐기 속성을 옮긴다. 대체 값이 없는 폐기 속성(`fit.cropped_boxy`, `silhouette.curved_fit`, `silhouette.tight_fit`)은 v8 기준표에서 같은 뜻을 담는 값이 하나로 정해지는지 확인한다. 하나로 정해지면 옮기고 근거를 적는다. 둘 이상으로 갈리면 옮기지 않고 사용자 결정 목록에 넣는다.
3. 사용자 결정 적용: 큐롯 `bermuda_shorts` 5행, `wide_leg_pants`·`wide_leg_jeans` 13행(1차 7행 + 2차 6행). `culottes` × SM으로 남기기로 한 행은 v8 허용 조합에 맞는지 확인하고, 맞지 않으면 바꾸지 말고 그 사실을 적는다.
4. v8로 풀리는 것: skort × SK, `pull_on_trousers` × PT, 저지의 소매별 TS·TO, `flared_pants` × PT가 v8 허용 조합으로 통과하는지 다시 센다.
5. 사진 재판정: `topcoat` 8행·`greatcoat` 1행. 사용자 경계(테일러드 라펠 `chesterfield_coat`, 무릎 위 `car_coat`, 무릎 아래 `overcoat`, 더블 여밈 + 벨트 `trench_coat`)로 판정한다. 플리스 FD와 MT·HD의 구분이 v8 문장과 맞는지 step1d 결과를 다시 대조한다.
6. 진행 중인 2026-12-24 라운드 수집 결과와 섞이지 않게 한다. 라벨 정리는 직전 공개 후보 `section1d` 위에 새 후보로 만들고, 수집 라운드가 그 후보를 기준으로 삼게 순서를 적는다.
7. 저장소 검증(구조 검사, 투영 검사, 새 테스트)과 Snowflake dry-run 준비까지 한다. TMD가 실행할 공개·적재 명령을 순서대로 적는다. 로컬 커밋은 저장소 규칙을 따른다.
8. `handoff/LABEL_STATUS.json`을 만든다: 고정한 기준표·규칙·엔진 SHA, 규칙 버전, 마지막 공개 시각, 열린 어긋남 수.

## 보고

`handoff/2026-12-24_label-standard/08_codex_report.md`: 고정한 SHA, 이관 행 수(용어별·속성별), 사용자 결정 적용 행 수, 남은 어긋남 예측, 사용자 결정이 필요한 목록(JSON 경로), 검증 결과, 공개·적재 명령. 핵심만 짧게 답하고 멈춘다.
