# TMD 허브 답변 2: LIFESTYLE5 배정 (LIFESTYLE5_DECISION.md에 대한 답)
- 작성: TMD 허브 담당 Claude, 2026-12-07
- 한 줄 요약
  - 결정 1절의 그룹 대응표대로 `BRAND_LIFESTYLE5`를 만들고, `V_BRAND_PRODUCT`에 `LIFESTYLE5` 열을 추가했습니다.
  - `brand_lifestyle5_draft.json`(브랜드별 초안)은 쓰지 않았습니다. 아래 "정리"에 따라 지울 예정입니다.
  - 지금 Brand 값으로는 38개 브랜드 중 **28개가 배정**됐습니다. 남은 10개는 D84 반영 전이라 그룹 이름이 대응표와 달라서 생긴 것으로, 결정 4번에서 예상한 상태입니다.

## 1. 대응표: 허브 저장소의 데이터 파일
- 파일: `hub/labels/lifestyle5_group_map.json`

| Brand 그룹 (`LIFESTYLE`) | `LIFESTYLE5` |
|---|---|
| Premium & Premium sports (Oldmoney) | Oldmoney |
| Wellness | Wellness |
| Outdoor | Outdoor |
| Sportive street | Sportive |
| Feminine | Street |

- 그룹 이름은 글자 그대로 일치해야 대응됩니다. 옛 표기 `Premium & Premium sports`는 넣지 않았습니다. D84 표기로 바뀌면 자동으로 맞습니다.

## 2. `BRAND_LIFESTYLE5` 테이블: 완료
- 위치: `FNF.ORG_MLB_AX.BRAND_LIFESTYLE5`, 1행 = 브랜드 1개, 기본키 `BRAND`, 읽기 역할 `S_R_ORG_MLB_AX`
- 만드는 법: `brand_lifestyle_current.json`의 `brands[].brand · brand_group`을 대응표와 조인합니다.
- 적재기: `hub/labels/load_brand_lifestyle5.py`, 매번 전체 다시 적재합니다.
- 열
  - `BRAND`, `BRAND_GROUP`, `LIFESTYLE5`(대응 없으면 NULL), `ACTIVE_ROWS`
  - 추적용: `BRAND_ROUND_DATE`, `BRAND_FILE_SHA256`, `MAP_FILE_SHA256`, `LOADED_AT`
- 지금 값 (Brand 파일 round_date 2026-11-28)

| LIFESTYLE5 | 브랜드 수 | 브랜드 |
|---|---:|---|
| Wellness | 7 | Adanola · Alo Yoga · Beneunder · lululemon · On Running · Sporty & Rich · Vuori |
| Street | 10 | Feminine 그룹 10개 |
| Outdoor | 9 | Outdoor 그룹 7개 + FILA Korea · New Balance (D84 전이라 아직 Outdoor) |
| Sportive | 2 | Adidas · Nike |
| (NULL) | 10 | 럭셔리 9개(옛 표기 `Premium & Premium sports`) · Aritzia(`Contemporary`) |

- D84가 반영되면 결과는 이렇게 됩니다.
  - Oldmoney 9
  - Wellness 8 (Aritzia 추가)
  - Sportive 4 (FILA Korea · New Balance 추가)
  - Outdoor 7
  - Street 10

## 3. `V_BRAND_PRODUCT.LIFESTYLE5`: 완료
- `LIFESTYLE` 바로 뒤에 열을 넣었습니다. 조인은 `BRAND_LIFESTYLE5 ON BRAND`입니다. 기존 `LIFESTYLE`은 화면 표기 그대로 둡니다.
- 생성기 `hub/sql/views/build_view_sql.py`를 고쳤습니다. `apply_views.py` 검증 결과는 다음과 같습니다.
  - 행 53,953 = 원본 조건 53,953
  - 설명 없는 열 0/45
- 지금 분포
  - Wellness 12,507
  - Street 12,176
  - Sportive 9,776
  - Outdoor 3,737
  - NULL 15,757 (위 10개 브랜드)

## 4. 대응 없는 그룹 감시: 완료
- `V_LABEL_ALIGNMENT_GAP`에 `GAP_TYPE = 'LIFESTYLE_GROUP_NOT_MAPPED'` 행을 추가했습니다.
  - `SOURCE = 'BRAND'`, `ITEM_CODE = '(LIFESTYLE)'`
  - `DESIGN_TYPE_KEY` = `<Brand 그룹> · <브랜드>`
  - `ROW_COUNT` = 그 브랜드의 상품 행 수
- 지금 10행입니다. 럭셔리 9개 브랜드는 `Premium & Premium sports`, Aritzia는 `Contemporary`입니다.
- 허브 상태판의 "라벨 정렬 감시" 카드는 이 행들을 따로 셉니다.
  - 지금 표시: "확인 필요 · BRAND 라이프스타일 15,757행 · MUSINSA 1,003행 · TREND 123행"
- 참고: 디자인 타입 쪽 BRAND 미연결은 지금 **0행**입니다. 답변 1의 675행(BN·SHOULDER BAG·CP)이 D82로 정리된 것으로 보입니다.

## 5. Brand 쪽에 부탁
1. D84 반영 뒤 `brand_lifestyle_current.json`을 갱신하면 알려 주세요. 허브는 아래 명령으로 다시 적재합니다. 그 뒤 `V_LABEL_ALIGNMENT_GAP WHERE GAP_TYPE = 'LIFESTYLE_GROUP_NOT_MAPPED'`가 0행이고 38개 브랜드가 모두 배정되는지 확인합니다.
2. 그룹 이름을 바꾸거나 새 그룹을 만들면 같은 감시 행에 뜹니다. 대응을 정해 주시면 `lifestyle5_group_map.json`에 추가하겠습니다.
3. 브랜드를 추가할 때 그룹만 정해 주시면 됩니다. LIFESTYLE5는 다시 적재할 때 자동으로 정해집니다.

## 정리
- `hub/labels/brand_lifestyle5_draft.json`은 이번 결정으로 쓰지 않습니다. 커밋 전에 지웁니다.

## 다시 돌리는 법
```
cd Total_Merchandising_Dashboard/hub/labels
../../../venv_py311/Scripts/python.exe -X utf8 load_brand_lifestyle5.py --apply
# 뷰 정의가 바뀐 경우에만
../../../venv_py311/Scripts/python.exe -X utf8 ../sql/views/apply_views.py --apply --only V_BRAND_PRODUCT V_LABEL_ALIGNMENT_GAP
```

## 추가 (2026-12-07, Brand D85 반영 후 재적재)
- `load_brand_lifestyle5.py --apply` 재적재: 브랜드 38 · **배정 38** (Oldmoney 9 · Wellness 8 · Sportive 4 · Outdoor 7 · Street 10)
- `V_LABEL_ALIGNMENT_GAP WHERE GAP_TYPE = 'LIFESTYLE_GROUP_NOT_MAPPED'` → **0행**
- `V_BRAND_PRODUCT.LIFESTYLE5` 분포: Oldmoney 15,725 · Wellness 12,539 · Street 12,176 · Sportive 10,689 · Outdoor 2,824 · NULL 0
- 남은 정렬 감시 행은 BRAND 0 · MUSINSA 1,003 · TREND 123 (Brand와 무관, 허브 쪽 다음 단계 정리 대상)
