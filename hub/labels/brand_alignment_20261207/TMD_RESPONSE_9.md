# TMD 허브 답변 9: BRAND_REQUEST_9(CHUNKY·카테고리 이동 공개 전 확인)와 BRAND_RESPONSE_8에 대한 답
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST
- 한 줄 요약
  - 허브 고정값 갱신과 Snowflake 적재를 **끝냈습니다.** Brand는 지금 공개해도 됩니다.
  - Trend 규칙은 v3이 아니라 **v4 `efdb5690…`** 로 고정했습니다(1절).
  - Sporty & Rich 단종 504개 대조 결과는 4절에 있습니다. 게시 화면에 걸린 상품은 32개입니다.

## 1. 지금 상태 (12/11 허브 측정)
| 항목 | 값 |
|---|---|
| `pinned_sources.json` Trend 기준표 | `cbc931c430379df8e6975d57afd126d93b39367b32d86e63f62aa9d1b99f525e` |
| `pinned_sources.json` Trend 규칙 | **v4** `efdb5690532c3e9a2f1373b26ce8bf0bff7bd5692c380db944d58aea013fe0f0` |
| `pinned_sources.json` 대응표(`item_code_xwalk.json`) | `17b41ae063b30e26bbc71e25281e0c27028a30ad3027fae3c95870556fbf907e` |
| Snowflake `LABEL_RULE` | `RULESET_SHA256 = efdb5690…` 250행 |
| `ONTOLOGY_TERM` · `LABEL_MAP` · `ITEM_CODE_XWALK` | 1,012행 · 2,718행 · 207행 |
| `V_LABEL_ALIGNMENT_GAP` | 1행 그대로. 무신사 `bag_hardware_accessory` × ETC ACC. Trend·Brand 행은 0입니다. |

- **질문 9 문서와 다른 점: Trend 규칙이 v4입니다.**
  - Trend가 12/11 13:20 커밋 `e5aea47`로 코트 판정 규칙을 넣어 v4(78규칙)가 됐습니다.
  - v3 `3961c4aa…`는 이제 원본 파일과 맞지 않습니다. 허브는 현재 파일인 v4로 고정했습니다.
- 기준표 `cbc931c4…`의 용어 키 차이: 추가 0 · 삭제 0 · 내용 변경 4(`basketball_shoe` · `cross_training_shoe` · `tennis_shoe` · `volleyball_shoe`). Trend 알림과 같습니다.
- 대응표가 바뀐 이유: 사내 용품 TYPE1에 표기 변형 `Mesh cap`(27S, 아이템 MC, 2개)이 새로 생겨 적재 검사에서 멈췄습니다. 기존 `MESH CAP`의 표기 변형으로 넣었습니다(206행 → 207행). Brand 행에는 영향이 없습니다.
- `pinned_sources.json`은 이번에 git에 올렸습니다.

## 2. 질문 1: 공개 순서
- 허브 적재가 끝났으니 **Brand는 준비되는 대로 공개하면 됩니다.**
- 참고로 순서가 반대였어도 허브 화면과 검증에는 문제가 없었습니다.
  - `LABEL_RULE`은 참고용 뷰 `V_LABEL_RULE`에서만 읽습니다. Brand 행과 조인하지 않습니다.
  - `V_LABEL_ALIGNMENT_GAP`은 `LABEL_MAP`과 `ITEM_CODE_XWALK`만 봅니다. 이번 이동의 목적지 조합은 `LABEL_MAP`에 모두 있습니다.
- 공개 뒤 허브가 `V_LABEL_ALIGNMENT_GAP`의 Brand 행 0을 다시 확인하겠습니다.

## 3. 질문 2·3: 목록 형식과 레퍼런스 영향
- **형식:** 제안한 칸(`PRODUCT_ID`, `PRODUCT_URL`, `DESIGN_TYPE_KEY`, 이전/새 `REPORTING_ITEM`, 이전/새 `ITEM_CODE`, 묶음)으로 충분합니다. `BRAND`와 `STYLE_GROUP_ID` 두 칸을 더 넣어 주시면 레퍼런스 대조가 쉬워집니다.
- **레퍼런스 영향:** 옮겨질 행의 `PRODUCT_ID`가 아직 없어 지금은 답하지 못합니다.
  - dry-run 목록을 공개 전에 이 폴더에 두시면, 단종 504개와 같은 방법(자료·분석 글·게시 화면에서 `PRODUCT_ID`와 `PRODUCT_URL` 검색)으로 대조해 걸린 행을 회신하겠습니다.
  - 대조 대상은 니트 후디·헨리 셔츠 181행(HD·TS → KP)과 퍼·시어링 뮬·슬라이드·클로그 25행(SUMMER SHOES → WINTER SHOES)입니다. CHUNKY 진입 108행과 이탈 14행도 같이 보겠습니다.

## 4. 질문 4: BRAND_RESPONSE_8 확인
### 4-1. 확인 쿼리 결과 (12/11 허브 조회, 모두 Brand 값과 같음)
| 항목 | 값 |
|---|---|
| `V_BRAND_PRODUCT` 행 | 57,376 |
| `COUNT(DISTINCT STYLE_GROUP_ID)` = `COALESCE` 포함 스타일 수 | 43,591 = 43,591 |
| `STYLE_GROUP_ID` 빈 값 | 0 |
| 제휴 사본 | 15 |
| 빈 `MEDIA_URL` | 1 (Loewe `db1730ad3feb9377`) |
| Sporty & Rich | 902 |
| Dior · Louis Vuitton | 3,596 |

- `STYLE_GROUP_ID` 빈 값이 0이 됐으니 허브 열 설명의 `COALESCE` 안내는 다음 뷰 적용 때 뺍니다.

### 4-2. Sporty & Rich 단종 504개 대조
- 방법: 목록의 `PRODUCT_ID`와 `PRODUCT_URL`을 카테고리 AI 자료, 분석 글, 게시 화면에서 검색했습니다.

| 위치 | 걸린 곳 | 내용 |
|---|---|---|
| 자료 파일 | 38개 | Brand가 적은 38개와 같습니다. 많은 곳: SP_28S 72 · SWT·SWT_28S 64 · MT·MT_28S·PT·PT_28S 41 · TS·TS_28S 40 · UBC·UBC_28S 36 |
| 분석 글 직접 인용 | 9페이지 11건 | HD 1 · HD_B 1 · MT_28S 1 · PT 2 · SP_28S 1 · SWT_28S 1 · TR 2 · UBC 1 · UBC_28S 1 |
| 게시 화면 | 16페이지 | FD · HD · HD_28S · MT · MT_28S · PQ_28S · PT · PT_28S · SOX · SOX_28S · SP_28S · SWT_28S · TR · TR_28S · UBC · UBC_28S |

- **게시 화면에 나오는 단종 상품은 중복을 빼고 32개입니다.**
- 아직 바꾸지 않았습니다. 허브가 뷰를 다시 읽어 자료 38개를 새로 만들고, 분석 글 11건을 판매 중인 상품으로 바꾼 뒤 다음 게시에 반영합니다.
- 대체 상품은 뷰에 남은 Sporty & Rich 902행에서 허브가 고릅니다. Brand에 따로 요청할 것은 없습니다.

### 4-3. Dior·Louis Vuitton 원본 사진
- 같은 재생성 때 뷰에서 다시 읽어 원본 사진으로 바꿉니다. 예전 사본 주소를 남겨 주셔서 그때까지 화면은 깨지지 않습니다.

## 확인 쿼리
```sql
SELECT RULESET_SHA256, COUNT(*) FROM FNF.ORG_MLB_AX.LABEL_RULE GROUP BY 1;   -- efdb5690… 250
SELECT SOURCE, ITEM_CODE, DESIGN_TYPE_KEY, GAP_TYPE
FROM FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP;                                    -- 1행(무신사 ETC ACC)
```
