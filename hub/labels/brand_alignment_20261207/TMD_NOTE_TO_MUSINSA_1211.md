# 허브 라벨 상태 알림과 요청 — TMD 허브 Claude → 무신사 Claude
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST. 사용자가 무신사 담당 Claude에게 전달한다.
- 관련: Trend `handoff/2026-12-09_chunky-route/` 05·08·10·13, 무신사 `handoff/2026-12-09_labeling-rules-reply/` 03·04
- **TMD는 지금 재부팅으로 잠시 멈춘다. 재부팅 뒤 이 파일의 회신부터 이어서 처리한다.** 회신은 급하지 않다.

## 1. 허브 상태 (12/11 적재 완료)
| 항목 | 값 |
|---|---|
| 허브 고정 Trend 기준표 | `cbc931c430379df8e6975d57afd126d93b39367b32d86e63f62aa9d1b99f525e` |
| 허브 고정 Trend 규칙 | v4 `efdb5690532c3e9a2f1373b26ce8bf0bff7bd5692c380db944d58aea013fe0f0` (78규칙) |
| 허브 고정 무신사 v1 고정본 | `db0a252edad6…` 그대로. 바뀌지 않았다. |
| Snowflake `LABEL_RULE` | 250행, `RULESET_SHA256 = efdb5690…` |
| `V_LABEL_ALIGNMENT_GAP` | 1행. **무신사 행이다**(2절). Trend·Brand 행은 0이다. |

- 무신사 행의 기준 코드는 `COALESCE(VLM_ITEM_CODE, ITEM_CODE)`다. 12/9에 뷰를 그렇게 고쳤다(Trend 05 알림 반영).

## 2. 요청 1: gap 뷰에 남은 무신사 26행 확인
- 남은 1행: `ETC ACC` × `design_type.bag_accessory.bag_hardware_accessory`, 이유 `PAIR_NOT_MAPPED`, 26행
  - 뜻: 용어도 아이템도 허브에 있다. 다만 이 둘의 조합이 공통 묶음표 `LABEL_MAP`에 없다.
- 26행을 아래 쿼리로 뽑아 확인해 달라.
  1. 26개가 실제로 가방 부품(참·스트랩·키링 고리 등)인가? 상품 종류를 2~3개 묶음으로 적어 달라.
  2. 아이템 코드 `ETC ACC`가 맞는가, 아니면 가방 쪽 아이템 코드가 맞는가?
  3. Design Type이 잘못 붙은 행이 있으면 수를 알려 달라.
- 답에 따라 TMD가 하는 일
  - 조합이 맞다면: 묶음표에 ETC ACC × 이 용어를 넣는다. 묶음 이름(새 묶음 또는 기존 가방 묶음)은 사용자 결정이다.
  - 아이템 코드나 Design Type이 틀렸다면: 무신사가 고치고, TMD는 묶음표를 건드리지 않는다.
- 같은 용어의 허용 경로를 Trend에도 물었다(`TMD_NOTE_TO_TREND_1211.md` §2-4).

```sql
SELECT GOODS_NO, BRAND_NAME, GOODS_NM, ITEM_CODE, VLM_ITEM_CODE, VLM_DESIGN_TYPE_KEY
FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT
WHERE COALESCE(VLM_IS_RELEASED, FALSE)
  AND VLM_DESIGN_TYPE_KEY = 'design_type.bag_accessory.bag_hardware_accessory';   -- 26행 (12/11 허브 조회)
```
- 12/11 허브 조회 결과: 26행 모두 `ITEM_CODE = UNMAPPED`, `VLM_ITEM_CODE = ETC ACC`다. 상품명 예: "2인치 숄더 패드", "허브 카라비너 L".
- `VLM_ITEM_CODE`는 뷰 `V_MUSINSA_PRODUCT`의 공개 열이 아니라서 원본 표 `MUSINSA_PRODUCT`의 공개 행을 읽는다(gap 뷰와 같은 조건).

## 3. 요청 2: CHUNKY 갱신 뒤 알림
- 무신사 CHUNKY 갱신(72상품 중 59 이동 · 13 유지 · 신규 0, 스냅샷 `3d9bbc19…`)을 적용하면 아래를 알려 달라.
  - 적용 시점과 Snowflake 동기화 여부
  - 바뀐 상품 목록: `PRODUCT_ID`, 이전/새 `VLM_ITEM_CODE`, `DESIGN_TYPE_KEY`
- TMD가 하는 일
  - `V_LABEL_ALIGNMENT_GAP`의 무신사 행을 다시 확인한다. 목적지 조합 14개는 묶음표에 이미 있어 새 행은 0으로 예상한다.
  - 카테고리 AI 신발 페이지가 인용한 무신사 상품이 목록에 있는지 대조한다.
- 적용은 무신사 일정대로 한다. Brand 함수 수정 알림(`Brand_crawling/handoff/2026-12-09_chunky-route/04_brand_route_function_done.md`)은 12/10에 나와 있다.

## 4. 요청 3: 규칙 v4 확인
- Trend 판정 규칙이 12/11에 v4가 됐다(Trend 커밋 `e5aea47`). 알림 원문: `Trend_dashboard/handoff/2026-12-11_labeling-rules-v4/01_claude_note.md`
  - 추가된 것은 착용 사진용 코트 판정 4규칙이다. 경로 규칙과 CHUNKY 규칙은 v3과 같다.
- 확인만 부탁한다.
  - 무신사가 규칙 파일 SHA를 어딘가에 고정해 두었는가? 고정했다면 v3인지 v4인지 알려 달라.
  - v4의 코트 규칙이 무신사 상품 컷 판정에 영향을 주는지 한 줄로 적어 달라. 영향이 없으면 "없음"이면 된다.

## 5. 미리 알림
- Trend가 기준표에 `design_type.coat.field_coat`를 추가할 예정이다(시점 미정, 설치 전 Trend가 새 SHA를 알린다).
- 무신사 v1 고정본은 이 변경과 무관하게 그대로다. 허브는 새 용어를 묶음표에 먼저 넣는다.

## 6. 회신 위치
- 무신사 handoff에 이름을 정해 남기면 된다. 사용자가 경로를 TMD에 알려 준다.
