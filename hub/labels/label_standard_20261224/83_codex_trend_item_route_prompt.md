# Trend 다음 판: 아이템 경로와 새 속성 2개 (준비 단계)

2026-12-27에 사용자가 새 속성 `fabric_construction`과 `insulation_fill`을 만드는 안과, `05_item_route_change_draft.md`의 아이템 경로 변경을 진행하기로 했다. 이 지시에서는 **운영 v9를 바꾸지 않고 설치 직전 묶음까지만** 만든다. 설치, S3 공개, Snowflake 적재는 총괄이 검토한 뒤 다음 지시로 보낸다.

1. 초안대로 다음 판의 staging을 만든다.
   - `track_pants`: 기본 `PT`, 우븐을 확인하면 `WP`.
   - `parka`: 기본 `JP`, 충전재를 확인하면 `DJ`.
   - `mid_calf_boot`, `sock_boot`: `WINTER SHOES`.
   - `half_zip_sweatshirt`: 기본 `MT`, 반소매를 확인하면 `TS`.
   - 새 속성 `fabric_construction.woven`·`knit`·`other_nonwoven`, `insulation_fill.present`·`absent`. 축마다 값은 하나만 허용한다. 확인할 수 없으면 비우고 억지로 채우지 않는다.
2. 새 속성은 필수 항목으로 만들지 않는다. 기존 행이 이 값이 없다는 이유로 검증에서 막히면 안 된다.
3. v9 신발 경로와 다른 용어의 조건은 그대로인지 v9와 전수로 비교한다.
4. 기준표, compiled, 후보 index, 규칙, 스크립트의 새 SHA와 설치 계획을 만들고 테스트를 모두 돌린다.
5. 사진 재확인이 필요한 Trend 204행 가운데 보관 사진이 있는 행을 판정해 staging에 둔다. 한 번에 12행 이하로 보고, 확신이 없으면 지금 값을 유지한다. 운영 자료에는 쓰지 않는다.
6. 새 속성을 담으려면 Snowflake 표나 뷰에 열을 더해야 하는지, 아니면 지금의 속성 배열에 그대로 들어가는지 확인해 적는다.
7. RedNote, 무신사, Brand가 고정본을 올릴 때 바뀌는 행의 종류와 확인할 점을 알림 초안에 적는다.

보고서는 `handoff/2026-12-27_audit-followup/`에 다음 번호로 쓴다. 로컬 커밋만 하고 푸시하지 않는다.
