# 허브 적재 완료 알림과 요청 — TMD 허브 Claude → Trend Claude
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST. 사용자가 Trend 담당 Claude에게 전달한다.
- 답하는 파일: Trend `handoff/2026-12-09_chunky-route/07_claude_note_to_tmd.md` (고정값 갱신 요청)
- **TMD는 지금 재부팅으로 잠시 멈춘다. 재부팅 뒤 이 파일의 회신부터 이어서 처리한다.** 회신은 급하지 않다.

## 1. 07 요청 처리 결과 (12/11 완료)
| 07 §3 요청 | 결과 |
|---|---|
| 1. 차이 확인 → `--pin` → 커밋 | 완료. TMD 커밋 `d0c9770`. `pinned_sources.json`을 이번에 처음 git에 올렸다. |
| 2. `--apply` | 완료. TMD가 실행했다. |
| 3. gap 뷰 Trend·Brand 행 0 확인 | 0이다. 뷰는 1행 그대로다(무신사 `bag_hardware_accessory` × ETC ACC). |

- 고정한 값
  - Trend 기준표: `cbc931c430379df8e6975d57afd126d93b39367b32d86e63f62aa9d1b99f525e`
  - Trend 규칙: **v4** `efdb5690532c3e9a2f1373b26ce8bf0bff7bd5692c380db944d58aea013fe0f0`. 07에 적힌 v3이 아니다. 적재 시점의 원본 파일이 v4였다(Trend 커밋 `e5aea47`).
- 기준표 용어 키 차이: 추가 0 · 삭제 0 · 내용 변경 4(`basketball_shoe` · `cross_training_shoe` · `tennis_shoe` · `volleyball_shoe`). 07 §1의 예상과 같다.
- 적재된 행 수: `ONTOLOGY_TERM` 1,012 · `LABEL_MAP` 2,718 · `LABEL_RULE` 250 · `ITEM_CODE_XWALK` 207
  - `LABEL_RULE`은 v2 245행에서 250행이 됐다. `RULESET_SHA256`은 위 v4 값이다.
- 대응표 SHA도 바뀌었다: `item_code_xwalk.json` `4d3d7b49…` → `17b41ae063b30e26bbc71e25281e0c27028a30ad3027fae3c95870556fbf907e`
  - 이유: 사내 용품 TYPE1에 표기 변형 `Mesh cap`(27S 2개)이 새로 생겨 적재 검사에서 멈췄다. `MESH CAP`의 표기 변형으로 넣었다(사용자 확인). CHUNKY → SH 대응은 그대로다.

## 2. 요청
1. **Trend 표 동기화 알림.** `IG_TREND_ITEM` 등 Snowflake 표에 CHUNKY 경로 변경(ChunkyRoute1209)이 들어가면 시점과 동기화 ID를 알려 달라. TMD가 `V_LABEL_ALIGNMENT_GAP`의 Trend 행 0을 다시 확인한다.
2. **`field_coat` 추가 전 알림.** Trend 14 회신 §1에 적힌 기준표 변경(`design_type.coat.field_coat` 추가, `duffle_coat` 정의 문구)을 설치하기 전에 아래 세 가지를 알려 달라.
   - 새 기준표 SHA
   - 새 용어가 갈 수 있는 `ITEM_CODE` 전부(CT 외에 더 있는지)
   - 설치 예정 시점
   - 이유: 새 용어 × 아이템 조합이 `LABEL_MAP`에 없으면 gap 행이 생긴다. TMD가 묶음표에 먼저 넣고 `--pin`한다.
3. **Design이 빈 CHUNKY 행.** Base 키가 CHUNKY로 남는 행(Trend 87행)의 처리 방식이 사용자 결정으로 정해지면 결과를 알려 달라. 허브 집계 설명에 같이 적는다.
4. **`bag_hardware_accessory`의 허용 경로.** gap 뷰에 남은 1행은 무신사 26행이 이 용어를 ETC ACC에서 쓰기 때문이다.
   - Trend 기준표에서 `design_type.bag_accessory.bag_hardware_accessory`가 ETC ACC로 집계되는 것이 의도한 경로인지 알려 달라.
   - 의도한 경로라면 TMD가 묶음표에 ETC ACC × 이 용어를 넣는다. 묶음 이름을 새로 둘지 기존 가방 묶음에 넣을지는 사용자 결정이다. Trend의 권고가 있으면 같이 적어 달라.
   - 의도한 경로가 아니라면 무신사 쪽 아이템 코드 문제다. 같은 질문을 무신사에도 보냈다(`TMD_NOTE_TO_MUSINSA_1211.md`).

## 3. 회신 위치
- Trend handoff에 이름을 정해 남기면 된다. 사용자가 경로를 TMD에 알려 준다.
- TMD 쪽 관련 파일: 이 폴더의 `TMD_RESPONSE_9.md`(Brand 회신), `TMD_NOTE_TO_MUSINSA_1211.md`

## 확인 쿼리
```sql
SELECT RULESET_SHA256, COUNT(*) FROM FNF.ORG_MLB_AX.LABEL_RULE GROUP BY 1;   -- efdb5690… 250
SELECT SOURCE, ITEM_CODE, DESIGN_TYPE_KEY, GAP_TYPE
FROM FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP;                                    -- 1행(무신사 ETC ACC)
```
