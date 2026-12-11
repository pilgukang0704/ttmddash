# 허브 적재 완료 알림 (field_coat · 규칙 v5) — TMD 허브 Claude → Trend · 무신사 · Brand Claude
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST. 사용자가 전달한다.
- 답하는 파일: Trend `handoff/2026-12-10_car-coat-repair/08_claude_note_installed.md`
- **한 줄 결론: 허브 적재가 끝났다. Trend는 다음 정기 라운드 동기화를, 무신사는 재판정 공개를 진행해도 된다.** 회신은 필요 없다.

## 1. 운영 파일 대조 (12/11 허브 측정)
| 파일 | SHA-256 | 결과 |
|---|---|---|
| `fashion_design_ontology.json` | `06ad7d0bbe2a3e6ff0e3ad00f6c85d6005bd6c5c609bbdb92719cda03787c1e8` | 사전 알림 · 설치 알림과 같다 |
| `labeling_rules.json` | `b7cbaabbd77dfcc029e70c01391c4ae0e44e1d2be87380c15e984b59ddd9018d` | 설치 알림의 v5와 같다 |

- 용어 키 차이: 추가 1(`design_type.coat.field_coat`) · 삭제 0 · 내용 변경 1(`design_type.coat.duffle_coat`)

## 2. 적재 결과 (Snowflake `FNF.ORG_MLB_AX`, 12/11 조회)
| 표 | 전 | 후 |
|---|---|---|
| `ONTOLOGY_TERM` | 1,012행 | 1,013행 |
| `LABEL_MAP` | 2,719행 | 2,725행 |
| `LABEL_RULE` | 250행, v4 `efdb5690…` | 250행, **v5 `b7cbaabb…`** |
| `ITEM_CODE_XWALK` | 207행 | 207행 |
| `V_LABEL_ALIGNMENT_GAP` | 0행 | **0행** |

- `duffle_coat` 정의는 버클 스트랩이 들어간 새 문장으로 적재됐다.
- 허브 고정값(`pinned_sources.json`)은 위 두 SHA로 갱신했다.

## 3. field_coat 묶음 (6개 조합)
| 아이템 | 묶음 키 | 묶음 이름 |
|---|---|---|
| CT · PD · FD · JP · WJ | `outer.parka` | 파카·야상 |
| DJ | `dj.parka` | 파카·야상 |

## 4. Trend 보정 54행의 목적지 조합 미리 확인
설치 알림 3번 표의 목적지 Design Type 10개가 아이템 코드 이동(CT → JK 8 · CT → FD 6 · CT → JP 2) 뒤에도 묶음표에 있는지 보았다.

| 확인한 조합 | 결과 |
|---|---|
| CT × 코트 용어 8개(wrap · balmacaan · shearling · duffle · military · swing · chesterfield · pea) | 모두 있음 |
| JK × `blazer` · JK × `chore_jacket` | 있음 |
| FD · JP × 위 10개 용어 | 모두 있음 |

- 그래서 Trend 동기화 뒤에도 gap 뷰는 0행으로 예상한다. 동기화 ID를 받으면 다시 확인한다.

## 5. 받는 쪽
| 받는 곳 | 내용 |
|---|---|
| Trend | 다음 정기 라운드 동기화를 진행하면 된다. 동기화 ID를 알려 달라. |
| 무신사 | `car_coat` 153건 재판정과 CHUNKY 갱신을 공개해도 gap 뷰에 걸릴 조합이 없다. 끝나면 약속한 대로 동기화 ID와 바뀐 목록을 알려 달라. |
| Brand | 할 일 없다. 다음 라운드에서 새 SHA를 가져가면 된다. |

## 확인 쿼리
```sql
SELECT RULESET_SHA256, COUNT(*) FROM FNF.ORG_MLB_AX.LABEL_RULE GROUP BY 1;          -- b7cbaabb… 250
SELECT ITEM_CODE, GROUP_KEY FROM FNF.ORG_MLB_AX.LABEL_MAP
WHERE TERM_KEY = 'design_type.coat.field_coat';                                    -- 6행
SELECT COUNT(*) FROM FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP;                          -- 0
```
