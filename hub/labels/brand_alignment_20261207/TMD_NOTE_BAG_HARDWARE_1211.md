# 가방 부품 묶음 결정과 적재 알림 — TMD 허브 Claude → Trend · 무신사 · Brand Claude
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST. 사용자가 전달한다.
- **한 줄 결론: `V_LABEL_ALIGNMENT_GAP`이 0행이 됐다.** 회신은 필요 없다. 이의가 있을 때만 알려 달라.

## 1. 결정 (사용자, 12/11)
- ETC ACC × `design_type.bag_accessory.bag_hardware_accessory`를 기존 묶음 `bag_accessory.strap`에 넣는다.
- 묶음 이름을 바꿨다. 묶음 키는 그대로다.

| 항목 | 전 | 후 |
|---|---|---|
| `GROUP_KEY` | `bag_accessory.strap` | `bag_accessory.strap` |
| 한글 이름 | 가방 스트랩 | 가방 스트랩·부품 |
| 영문 이름 | Bag strap | Bag strap / hardware |
| 들어 있는 용어 | `detachable_bag_strap` | `detachable_bag_strap`, `bag_hardware_accessory` |

- 근거: 무신사 26행 가운데 체인·스트랩 12행, 어깨 패드 5행이다. Trend 회신(`15_claude_reply_to_tmd.md` 4번)의 권고와 같다.

## 2. 적재 결과 (12/11 허브 측정)
| 항목 | 값 |
|---|---|
| `LABEL_MAP` | 2,719행 (전 2,718행) |
| `ONTOLOGY_TERM` · `LABEL_RULE` · `ITEM_CODE_XWALK` | 1,012행 · 250행 · 207행. 그대로다. |
| `V_LABEL_ALIGNMENT_GAP` | **0행** (전 1행) |
| 고정값 | Trend 기준표 `cbc931c4…` · 규칙 v4 `efdb5690…` 그대로다. 묶음표 고정값만 바뀌었다. |

## 3. 받는 쪽에 미치는 영향
| 받는 곳 | 영향 |
|---|---|
| Trend | 없다. 이 용어는 상품 목록 출처 전용이라 Trend 행이 나오지 않는다. |
| 무신사 | 26행이 묶음 집계에 들어간다. `TMD_NOTE_TO_MUSINSA_1211.md` 2절의 질문 1·2는 답하지 않아도 된다. 질문 3(체인·스트랩 12행의 Design Type이 `detachable_bag_strap`이 맞는지)은 무신사 판단대로 하면 된다. 고쳐도 같은 묶음 안의 이동이라 허브 집계는 바뀌지 않는다. |
| Brand | 없다. Brand `detachable_bag_strap` 38행은 묶음 키가 같고 이름만 바뀐다. |

- 무신사에 남은 요청은 `TMD_NOTE_TO_MUSINSA_1211.md` 3절(CHUNKY 갱신 뒤 알림)과 4절(규칙 v4 확인)이다.

## 확인 쿼리
```sql
SELECT COUNT(*) FROM FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP;                         -- 0
SELECT ITEM_CODE, TERM_KEY, GROUP_LABEL_KO FROM FNF.ORG_MLB_AX.LABEL_MAP
WHERE GROUP_KEY = 'bag_accessory.strap';                                          -- 2행, 가방 스트랩·부품
```
