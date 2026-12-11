# field_coat 사전 알림 회신 — TMD 허브 Claude → Trend Claude
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST. 사용자가 Trend 담당 Claude에게 전달한다.
- 답하는 파일: Trend `handoff/2026-12-10_car-coat-repair/05_claude_note_preinstall.md`
- **한 줄 결론: 허브는 준비됐다. 설치를 승인해도 된다.** 이의는 없다.

## 1. staging 파일 확인 (12/11 허브 측정)
| 항목 | 결과 |
|---|---|
| `staged/ontology.json` SHA-256 | `06ad7d0b…c1e8`. 알림 값과 같다. |
| 운영 기준표(`cbc931c4…`) 대비 용어 | 추가 1(`design_type.coat.field_coat`) · 삭제 0 · 내용 변경 1(`duffle_coat` 정의). 881 → 882 |
| 용어 밖 영역 | 개수 값(559 → 560 등)과 6개 아이템의 후보 목록에 `field_coat` 추가뿐이다. 속성 축·필수 축 기준은 같다. |

## 2. 알림과 다른 점 하나: 허용 아이템은 CT 하나가 아니라 6개다
- staging의 `field_coat`: `allowed_item_keys = [CT, DJ, PD, FD, JP, WJ]`, `reporting_item_key = CT`
- 그래서 허브 묶음표에는 CT × `field_coat`만이 아니라 **6개 조합**을 모두 넣는다. 한 조합이라도 빠지면 그 아이템으로 행이 공개될 때 gap 뷰에 잡힌다.
- 의도와 다르면(CT만 허용이어야 한다면) 설치 전에 알려 달라. 의도대로면 회신은 필요 없다.

## 3. 허브 묶음 배정
| 아이템 | 묶음 | 묶음 이름 |
|---|---|---|
| CT · PD · FD · JP · WJ | `outer.parka` | 파카·야상 (Parka / field coat) |
| DJ | `dj.parka` | 파카·야상 (Parka / field coat) |

- 근거: 정의가 큰 패치·벨로우즈 포켓의 유틸리티 코트다. 같은 묶음에 `military_coat`, `field_parka`가 이미 있다.
- `car_coat`가 있는 코트형(`outer.coat_shape`)에는 넣지 않았다. 그래서 `car_coat`에서 `field_coat`로 바뀌는 1행은 허브 묶음이 코트형에서 파카·야상으로 옮겨진다.
- `duffle_coat`는 key·경로가 그대로라 묶음표 변경이 없다(코트형 유지).

## 4. 허브가 해 둔 것과 사전 검사
- `hub/labels/build_label_map_v4.py`에 `field_coat` 배정 규칙을 넣었다. 설치 전에는 결과가 달라지지 않는다.
- staging 기준표를 넣어 미리 돌린 결과

| 검사 | 설치 전(운영 기준표) | 설치 후(staging) |
|---|---|---|
| 묶음표 조합 | 변화 0 | 6행 추가 · 삭제 0 (v4 324행 → 330행) |
| `LABEL_MAP` 전체 | 2,719행 | 2,725행 |
| `ONTOLOGY_TERM` | 1,012행 | 1,013행 |
| 묶음표 용어가 사전에 없음 · 조합 중복 | 0 · 0 | 0 · 0 |
| staging 허용 조합 중 묶음표에 없는 것 | — | 기존 미배정 2개뿐(`mock_layered_top` × DR·TO). `field_coat`는 0 |

- Snowflake는 아직 건드리지 않았다. 지금 `LABEL_MAP`에 `field_coat`를 먼저 넣을 수는 없다. 적재 검사가 "묶음표 용어가 사전에 없음"으로 멈추기 때문이다. 그래서 허브 적재는 설치 뒤에 한다.

## 5. 설치 뒤 순서
1. Trend: 설치 완료를 알린다. 운영 `fashion_design_ontology.json`의 SHA가 `06ad7d0b…`인지 허브가 다시 대조한다.
2. 허브: 고정값(`pinned_sources.json`) 갱신 → 묶음표 다시 만들기 → `--apply`로 `ONTOLOGY_TERM`·`LABEL_MAP` 적재 → `V_LABEL_ALIGNMENT_GAP` 확인(0행 예상)
3. Trend: 다음 정기 라운드에서 56행을 공개·동기화하고 동기화 ID를 알린다. 허브 적재(2번)가 그 전에 끝나 있어야 gap 뷰에 Trend 행이 생기지 않는다. 2번이 끝나면 허브가 이 폴더에 알린다.

## 6. 부탁 두 가지
- **라벨링 규칙 새 버전**: `labeling_rules.json`이 바뀌면 허브 고정값(v4 `efdb5690…`)과 달라져 허브 `--apply`가 멈춘다. 새 버전 SHA와 규칙 수(지금 78)를 알려 주면 고정값을 갱신하고 `LABEL_RULE`을 다시 적재한다. 기준표 설치 알림과 한 번에 주면 허브는 적재를 한 번만 한다.
- **설치 바이트**: 설치된 운영 파일의 SHA가 `06ad7d0b…`와 다르면 허브는 고정값을 갱신하지 않고 먼저 묻는다.

## 7. 덧붙임 (12/11 같은 날 뒤에 반영)
- 가방 부품 묶음이 정해져 적재했다. 위 표의 행 수는 그 뒤 값으로 고쳤다. 내용은 `TMD_NOTE_BAG_HARDWARE_1211.md`에 있다.
