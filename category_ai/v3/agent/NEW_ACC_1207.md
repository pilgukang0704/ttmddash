# 12/7 ACC 나머지 17페이지 (BAG · SHOES · ACC ETC) — 작성 지시

사용자 12/7: "가방에 크로스백밖에 없고, 신발도 스니커즈밖에 없다 — 빠진 것 보강". 계획은 이미 확정된 `plan/ACC_GROUP_PLAN.md` 6절·`plan/acc_groups.json` pages(24개) 그대로다. HEADWEAR 4페이지와 시범 3페이지(SBC_28S·CRB_28S·SNK_28S)는 끝났고, 아래 17페이지가 남았다.

## 기본 지시 (그대로 따른다)
- `agent/NEW_SS_1206.md` 전체: 읽는 순서, 분석 → 결론, 토큰 효율, 지켜야 할 것, 보고. 단계 10 독립 재검토는 지휘자가 따로 돌린다. 작성자 재검토(9)까지 하고 보고한다.
- `agent/NEW_ACC_PILOT.md`: ACC 관점 3-AA, 그룹 칸 축, VLM이 필요한 축, 계산식 R32 절.
- `agent/NEW_ACC_HEADWEAR.md`
  - 'F/W 진행 중 시즌'(시점 착시 점검, 26F 이니셜 기준, plan_init 없음)
  - '묶은 절(sub_sections)' 형식과 규칙: 묶은 절은 계산식 pcs 권고를 만들지 않는다.
- `agent/NEW_1206B.md`의 '검사'·'주간 갱신 대비'·'결정 선택지 물량', `agent/NEW_1206C.md`의 '작은 아이템 원칙'
- 기준 결과물(형식·해석 수준만, 숫자 재사용 금지)
  - 가방: `analysis/CRB_28S.json`
  - 신발: `analysis/SNK_28S.json`
  - F/W 진행 중 시즌 쓰는 법: `analysis/UBC.json`·`analysis/BNE.json`(묶은 절 예시)
  - 모두 필요한 키만 python으로 본다.

## 대상 (팩은 12/7에 만들어 두었다: `packs/<STEM>.json`·`.md`. 다시 만들지 않는다)
| 페이지 | 그룹 | 시즌 | 화면 카테고리 표기(DB_PRDT TYPE1) | 묶은 절 sub_sections |
|---|---|---|---|---|
| HOB_28S | BAG | 26S 마감 → 27S RAW → 28S | HOBO BAG | – |
| TOB_28S | BAG | S/S | TOTE BAG · BUCKET BAG | BKB(BUCKET BAG) |
| HOB | BAG | 26F 진행 중 → 27F RAW → 27F | HOBO BAG | – |
| CRB | BAG | F/W | CROSS BAG | – |
| TOB | BAG | F/W | TOTE BAG | – |
| BGX | BAG | F/W | BUCKET BAG · BACKPACK | BKB·BPK |
| LNR_28S | SHOES | S/S | LINER | – |
| RUN_28S | SHOES | S/S | RUNNER · OUTDOOR | ODR(OUTDOOR) |
| CHK_28S | SHOES | S/S (+27F 확대 점검) | CHUNKY | CHK_FW(27F RAW 17모델 확대 점검) |
| SMS_28S | SHOES | S/S | SUMMER SHOES | – |
| SNK | SHOES | F/W | SNEAKERS · RUNNER · WINTER SHOES | RUN·WTS |
| LNR | SHOES | F/W | LINER | – |
| SOX_28S | ACC ETC | S/S | SOCKS | – |
| POU_28S | ACC ETC | S/S | POUCH | – |
| ETC_28S | ACC ETC | S/S | ETC ACC · KEYRING · SUNGLASS | SGL(SUNGLASS) |
| SOX | ACC ETC | F/W | SOCKS | – |
| ETC | ACC ETC | F/W | ETC ACC · KEYRING · POUCH · SUNGLASS · MUFFLER | POU·SGL·MUF |

- 묶은 절의 정의와 자료
  - 정의: `plan/acc_groups.json` subs.<KEY>(prep 카테고리, judge, 묶은 이유 = pages[].sections[].why)
  - 자료: 팩 `acc.sections.<KEY>`. 팩에 그 절 자료가 없으면 없다고 쓴다(만들지 않는다).
- 그룹 라벨 축(형태·크기·소재·스트랩 등)
  - `plan/acc_groups.json` groups.<GROUP>.axes·label_cols를 쓴다. 신발은 SHOES 그룹 정의를 쓴다.
  - PREP 칸이 없는 축(VLM 필요)은 무신사 VLM·사진으로만 보고, 없으면 한계로 쓴다.

## 이번에 새로 지킬 것
1. **카테고리 표기 = PRCS.DB_PRDT TYPE1 그대로(사용자 12/7).**
   - 화면 글에 세 글자 코드(HOB·TOB·BGX·LNR·RUN·CHK·SMS·SOX·POU·ETC·SNK·CRB·UBC·SBC·BNE·BKB·BPK·ODR·WTS·SGL·MUF·SUC·MSC·WTC 등)를 쓰지 않는다.
   - 대신 TYPE1 값(HOBO BAG, CROSS BAG, BUCKET BAG, BACKPACK, RUNNER, OUTDOOR, WINTER SHOES, SUNGLASS, MUFFLER …)을 쓴다.
   - 한국어 일반 명사는 붙여도 된다. 예: "HOBO BAG은 …", "SUMMER SHOES(샌들·슬리퍼·뮬)".
   - sub_sections의 `key`는 내부 키라 그대로 두고, `title`에 TYPE1을 쓴다.
   - derived 이름, evidence note처럼 화면에 보일 수 있는 글자도 같다.
2. **주간 갱신이 결정 조건을 바꾸면 권고를 바꾼다(사용자 12/7).**
   - 결정의 조건이 판매 진행에 달렸으면 조건과 확인 시점을 쓴다. 예: "한국 평균보다 높은 칸만 늘린다 — 12/27 누적에 다시 본다".
   - 다음 주 자료가 조건을 넘으면 권고 자체를 바꾸는 구조로 쓴다.
   - 사용자에게 다시 묻는 '열린 결정'으로 남기지 않는다.
3. 시즌
   - F/W 페이지: 26F 판매 창이 진행 중이다(팩 meta.seasons.sales_week, 12/6 기준). 시점 착시 점검을 반드시 쓰고, 25F 같은 주와 비교한다.
   - S/S 페이지: 26S는 8/30에 마감했다.
   - ACC 시즌 = PREP SESN. 판매 창은 S/S 3~8월, F/W 9~2월이다(acc_source.acc_window).
4. 물량
   - `python -X utf8 scripts/scale.py --alloc <STEM>` 결과만 쓴다. 비교 기준은 3-AA(이니셜 오더)다.
   - 판매 극대화 원칙: 잘 팔린 칸을 줄이지 않는다.
   - 묶은 절은 pcs 권고를 만들지 않는다.
5. 작은 페이지
   - 자료가 얇은 페이지(POU_28S 4스타일, TOB F/W 4스타일 등)도 섹션은 빼지 않는다(절약형 빈약 금지).
   - 근거가 없는 칸은 '자료 없음'과 한계로 쓴다.
6. 웹 조사
   - `research/<STEM>_web.md`를 새로 만든다.
   - 같은 아이템의 S/S·F/W 조사가 이미 있으면(예: `research/CRB_28S_web.md`, `research/SNK_28S_web.md`) 시즌에 맞는 기사만 가져와 인용해도 된다.
   - 경쟁사 기사는 화면에 보이게 활용한다.
7. 그룹 개요 카드와 결론이 다르면 이유를 밝힌다. 그룹 개요(GRP_BAG·GRP_SHOES·GRP_ETC_ACC)는 페이지가 끝난 뒤 따로 만든다.

## 하지 말 것
- `scripts/`, 다른 STEM 파일, `plan/`, `packs/`를 수정하지 않는다. `analysis/WP.json`·`TR_codex.json`·`hub/`도 수정하지 않는다.
- 팩 재생성, git commit·push, publish.py 실행, 백그라운드 감시 셸은 하지 않는다.
- `build_site.py`에는 자기 STEM만 넘긴다. 다른 에이전트와 동시에 돈다.

## 보고 (한국어, 짧게)
페이지마다 다음을 적는다.
- validate·check_page·check_images 결과
- 결론 한 줄: 물량은 비교 기준 대비 %, 모델은 RAW n → m, 한국/중국
- 묶은 절의 결론
- 사진 확인 수, 웹 출처 수
- 한계
- scripts 수정이 필요한 점(목록만)
