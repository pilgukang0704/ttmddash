# 새 세션 이어받기 (12/8)

## ★ 새 세션 첫 할 일 (사용자 12/8 지시)
"새 세션 열면 오늘 고친 걸 다 빌드하고 내가 검수하게 하자"
1. 남은 27페이지 카드 보강보다 **먼저** 빌드합니다. 오늘 고친 것 전부(Category 구성 전략 64p · 라벨 RAW · 카드 보강 37p)를 build_site.py와 build_group_site.py로 빌드합니다.
2. qa_layout과 check_page를 돌려 깨진 곳만 고칩니다.
3. 사용자에게 검수 링크를 드립니다.
   - 주소: `v3/WP.html`(정식)이나 `v3/rounds/Rnn/`. `v3/proto/`는 거절된 접기 시제품이라 쓰지 않습니다.
   - 게시해서 보여 줄지, 로컬 서버로 보여 줄지 짧게 묻습니다.
4. 사용자가 직접 검수합니다. 검수 의견을 반영한 뒤 남은 27페이지 카드 보강으로 넘어갑니다.

## ★★ R44 작업 중 (12/8 오후) — 사용자 교정 지시 3건 누적, 미게시
지시 요지(메모리 feedback-action-words-and-length-by-role.md에 기준 저장):
1. Category 고정문형('넓히고·고쳐 다시 키웁니다') 금지 → 행동 종류(act) + 비교 기준. '칸' → '라벨 조합'. 코드 공통 제목도.
2. Product(Strategy 3) 카드 = 27F RAW 대조(card.raw_status: 신규 추가/사양 변경/유지, raw, raw_diff, carry, gap, change, market, trial).
3. 헤드라인 1문장 + 근거 1~2문장, 상단·Category 중복 제거. PART 01 관찰→비교→행동, 상세는 detail(펼침). 200·90자 하한은 경고(검토 신호)로 내림.
4. (최신) PART 05 선택 충돌 차단(스커트 '전체 7개 + 중국 9개'), 첫 화면 핵심 판단 2~3개(발견→제안→지금 결정/확인 후 확정 + 근거·결정 링크), 상단 상품 분류 = PART 04 모델 수, WP 중국 여성 스트링 = 시착 후보, PART 01~05 질문별 정리, 마지막 '지금 결정/확인 후/담당자·기한' 요약·복사.
한 것:
- 도구: scripts/action_check.py(검토 문장 찾기, --md review/action_check_r44), scripts/product_digest.py(상품별 RAW·변화표 대조 → review/product_src/).
- build_site.py: 상단 요약(헤드+desc, brief_headline보다 category 우선, 라이프스타일 줄 '늘립니다/비슷하게 둡니다', 신규 줄 = raw_status 기준), Category 제목 '지역 평균보다 잘/덜 팔린 라벨 조합'·할 일 칩(act)·'늘리는 조건', Product 3묶음 렌더(CARD3), PART 01 detail 펼침, '칸'→'라벨 조합' 93곳(빈칸·세 칸·MLB 칸·외부 칸·신뢰도 칸 제외). 백업 plan/build_site_before_r44.py.
- validate_analysis.py: 짧음 → 경고, plan_top 카드 있으면 '신규 추가 수 = 변화표 추가 수' 규칙(카드 없으면 기존 1~5묶음).
- TR·WP·SK 분석 교정: plan/r44_trwpsk_edit.py(백업 plan/backup_1208_r44/에서 다시 적용, 반복 안전). 오류 0.
- 발견: SK '신규로 넣을 것' 4개 전부 RAW 모델(변화표 추가 0) → 유지·사양 변경으로 표시. TR Category에 27F 품번 3FTRS0176에 26F 실적(한국 49.5%)이 붙어 있던 오류 수정(3FTRB0366). WP 신규 2개는 RAW 3AWPS0374·3FWPS0274와 라벨 5개 동일 → 시험 제안.
- (12/8 오후 추가) build_site.py: dec_logic(모든 선택지 조합 → 모델 수·물량(기존 계산식 재계산)·충돌 이유, P.decx) + PART 05 JS(전체 구성 먼저·충돌 차단·복원 재검사·'지금 결정/확인 후/담당자·기한' 정리·복사) + 첫 화면 #ptK 핵심 판단(layout.keys) + 파트 질문 + 상품 카드 id(p3-…)·확인 후 확정 줄 + 상황 카드 id(sit-N). 백업 plan/build_site_before_r44b.py.
- validate: layout.keys 규칙, 시험 카드 confirm.by 필수. 시험 도구: review/dec_test.py(SK 충돌), review/flow_test.py(첫 화면 링크), review/dec_check.py(권고 조합·이름-계산).
- TR·WP·SK 완료·검증 → 전/후 정리 review/r44/TRWPSK.md. 지시서 agent/R44_DIRECTIVE.md(CATEGORY_STRATEGY head 꼴 폐기 표시).
- 61페이지 에이전트 확대 진행: 1차 5개 그룹(A DJ JP WJ PD DK DV DP FD / B TS SWT MT DR PT BNE BGX WS / C TR_28S WP_28S SK_28S DK_28S DP_28S DR_28S JP_28S WJ_28S / D MT_28S PT_28S SWT_28S TS_28S WS_28S OP_28S DS_28S SM_28S / E SMS_28S SP_28S TO_28S RS_28S PQ_28S CHK_28S ETC ETC_28S), 2차 3개 그룹(F HD HD_28S SBC SBC_28S UBC UBC_28S HAT_28S / G HOB HOB_28S POU_28S LNR LNR_28S SNK SNK_28S RUN_28S / H TOB TOB_28S SOX SOX_28S CRB CRB_28S). 페이지별 기록 review/r44/<ST>.md, 편집 스크립트 plan/r44_edit/<ST>.py.
다음: 에이전트 결과 검수 → 전체 빌드 → 전 페이지 flow_test·dec_check·action_check → 게시는 사용자 승인 후(R44).

## ★ 상태: R43 게시 확인 (12/8) — 다음 = 사용자 검수 의견 받기
- 라운드: **R43** (`rounds/R43_2026-12-08_구성전략_라벨RAW_카드보강/`)
  - 라운드: https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/rounds/R43/index.html
  - 현재본: https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/index.html (예: …/v3/WP.html)
  - 목록: https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/rounds/index.html (맨 위 V3-R43, 메모 포함)
- 대상 확정(R42 사본 대비): 바뀐 페이지 68 = 카테고리 64 + GRP 4. index는 R42와 같음. 게시는 site/ 69개 전부.
- 원격 확인(직접 받아서 대조):
  - 69페이지 현재본·R43 사본 모두 200, 현재본은 로컬 site/와 바이트 동일.
  - 카테고리 64 + GRP_HEADWEAR = R43에만 있는 문장 1개씩 현재본·라운드 모두 있음(예: WP "…Curved Wide를 늘리고 중국은 파라슈트 주력을 지킵니다", SOX "…12~1월에 팔리는 길이입니다").
  - GRP_BAG·GRP_ETC_ACC·GRP_SHOES = 구성 전략 CSS(.cs/.csd) 반영 확인.
  - 기준일 문구 67/67 일치(MT는 '기준' 문구 없음).
  - 존댓말 깨짐 R42 300곳 → 현재본 0 · 라운드 0.
  - 목록의 R43 링크 69개 전부 열림.
  - 확인 스크립트: scratchpad verify_remote.py·verify_phrase.py (세션 임시 폴더, 지워질 수 있음).
- 게시 때 경고: 인용 사진 깨짐 0, 화면이 숨기는 자료 사진 깨짐 107(무신사 404·CAD 403) — 기존 경고, 이번에 손대지 않음.
- 이번 범위에 남은 것(순서대로):
  1. 사용자 검수 의견 반영(R43 링크로 검수 중)
  2. 남은 27p 카드 보강 G2·G4·G8(아래 표, '짧음' 건수: TS 8·DP 8·ETC 8·MT 7·SK 7·JP 7·SOX 7·SOX_28S 11 등)
  3. 물량 계산식 '점진적 총량 증가' 여부 — 사용자 답 대기
  4. 뜻이 여럿인 한글 라벨 경고 138곳(스트레치·플리스·기모 등, 오류 아님) · GRP 제목 크기 qa 경고(그룹 개요 고유 디자인)
  5. 코드 커밋·푸시는 지시 있을 때만(polite_fix.py 수정 포함)

## 12/8 새 세션 진행 (1·2단계 끝 → R43 게시)
- 전체 빌드 완료(site/ 64p + GRP 4p). check_page 64p 문제 0(경고 = 비교용 시즌 글자뿐), qa_layout 64p 문제 0(GRP 4p는 제목 크기만 — 그룹 개요 고유 디자인, 오늘 변경 아님).
- 존댓말 변환 깨짐 복구: '약하입니다·필요하입니다' 등 → '~합니다', '차입니다·사입니다·길입니다(SOX)·니하입니다' → '차이·사이·길이·니하이입니다'. 64파일 약 300곳. 원본 plan/backup_1208_polite_hai/. polite_fix.py 규칙도 고침(NOUN_I·'하').
- validate: 남은 ✗는 미착수 27p(G2·G4·G8)의 '짧음'뿐.

## 끝난 것
- **Category 구성 전략**: 64페이지 모두 끝났습니다. layout.category(head·desc·grow·fix·path)가 들어갔고 검사 오류는 0입니다. 지시서는 agent/CATEGORY_STRATEGY.md입니다.
- **build_site.py Category 화면**:
  - CSHEAD는 구성 전략 → Insight → 결정 근거 → 물량 → 한국·중국 순서로 보여 줍니다.
  - "한국과 중국은 이렇게 다르게 팔렸습니다"는 PART 01 ③으로 묶었습니다.
  - 용어 사전의 "우리말" 칸은 뺐습니다.
- **본문 한글 라벨 → RAW 영어**:
  - scripts/ko_label_raw.py로 1,600여 곳을 바꿨습니다. 원본은 plan/backup_1208_ko/에 있습니다.
  - 검사는 scripts/ko_label_check.py로 하며 validate_analysis에 연결했습니다. 1:1 라벨은 오류, 뜻이 여럿인 말(기모·스트레치·플리스·애슬레져)은 경고입니다.
- **카드 최소 분량 검사**: validate_analysis에 넣었습니다. situation.points의 text는 3문장·200자 이상, why는 2문장·90자 이상이어야 합니다.
- **category_digest.py**: 용품 v1 칸에 소진 속도 배수를 표시합니다.

## 카드 보강 (agent/SITUATION_EXPAND.md) — 8묶음
| 묶음 | 페이지 | 상태 |
|---|---|---|
| G1 | WP PD WJ PT FD DV DK DJ | **완료**(오류 0 확인, WP 7장 전부 새로 씀). 약한 카드: PD 중국 시장(26F 중국 판매 없음)·PD·DV SNS 표본 작음 |
| G3 | SP_28S SK_28S SM_28S RS_28S HD_28S DP_28S DK_28S JP_28S | **완료**(오류 0 확인). 약한 카드: 반팔 맨투맨·데님 재킷 중국 시장·SNS(자료 없음), 28S VOC 중국 자료 없음 |
| G5 | HAT_28S UBC_28S UBC SBC SBC_28S BNE POU_28S | **완료**(오류 0 확인). 확인 필요: HAT_28S UPF 해석·SBC VOC 치수표 실행안(directions 밖)·UBC Q핏 동일 상품 여부 |
| G6 | BGX CRB CRB_28S HOB HOB_28S TOB TOB_28S | **완료**(오류 0 확인). 팩에 없는 숫자는 빼서 일부 카드 약함, 호보백의 "애슬레져"(상품명 줄임말) 23곳 처리 방향 미정 |
| G7 | SNK SNK_28S LNR LNR_28S RUN_28S SMS_28S CHK_28S | **완료**(오류 0 확인). 약한 카드: SMS_28S 지역 카드 이니셜 % 팩 근거 없음, 시장·SNS 카드 일부 품번 없음 |
| G2 | TS DP SK MT JP HD WS DR SWT TR | **미착수** |
| G4 | MT_28S DR_28S WJ_28S DS_28S WS_28S TR_28S TO_28S SWT_28S PT_28S PQ_28S TS_28S WP_28S OP_28S | **미착수** |
| G8 | SOX SOX_28S ETC ETC_28S | **미착수** |

**남은 페이지 확인**: 아래를 돌려 '짧음'이 0이 아닌 페이지만 다시 맡깁니다. 에이전트당 6~8페이지, 기본 모델, 동시 5개까지입니다.
```
for s in <STEM…>; do echo "$s $(python -X utf8 scripts/validate_analysis.py $s 2>&1 | grep -c '짧음')"; done
```

## 그다음 순서
1. 64페이지 모두 다음 세 가지를 확인합니다.
   - validate 오류 0
   - `python -X utf8 scripts/ko_label_check.py <STEM…>`의 1:1 라벨 0
   - 페이지별 남은 건수 표로 '짧음' 0
2. 전체를 빌드합니다. `scripts/build_site.py`와 `scripts/build_group_site.py`를 돌립니다. build_pack.py는 단독으로 돌리지 않습니다.
3. qa_layout과 check_page를 돌리고, details를 모두 펼친 상태로 캡처해 시각 검수합니다. 우븐 팬츠 PART 01과 Category를 먼저 봅니다.
4. 새 라운드로 게시합니다(`scripts/publish.py --label --note`). 라운드 백업은 snapshot_round.py로 합니다.
5. 로컬 미리보기 서버는 12/8 종료함. 검수 때 필요하면 site/ 에서 python -m http.server 8765 --bind 127.0.0.1 로 다시 켭니다.

## 사용자에게 받을 답
- 물량 계산식을 "점진적 총량 증가"로 바꿀지 정해 주셔야 합니다. 지금은 우븐 팬츠 −12.1%처럼 총량을 줄이는 페이지가 많습니다.
- 코드 커밋·푸시는 지시가 있을 때만 합니다. 공개 저장소이므로 analysis·packs·site 등은 올리지 않습니다.

## ★★★ 12/8 기준 기록(ledger) 시범 — R44와 별도
- 기준서·결과·남은 문제: agent/LEDGER_STANDARD.md (새 세션은 여기부터)
- 새 파일: scripts/ledger.py · plan/ledger_seed_1208.py · analysis/ledger/{TR,WP,SK,HOB}.json · review/ledger_test.py · site_ledger/ (게시 안 함)
- 바꾼 공유 파일: scripts/build_site.py(LEDGER_JS, --ledger 일 때만 · 백업 plan/build_site_before_ledger.py) · scripts/weekly_update.py(⑦ 보고서에 기록 영향 표)
- 검사: `python -X utf8 scripts/ledger.py check TR WP SK HOB` 오류 0 · `review/ledger_test.py` 통과

## ★★★ 12/8 R44 게시 확인 — rounds/R44 (현재본 69 = 로컬, 라운드본 69 = 로컬·목록 링크만 다름, 목록 맨 위 R44)
- 전체 빌드 오류 0 · validate 오류는 HAT_28S 1건(검사기 충돌: hero 3~6개 vs 27S RAW 2개) · action_check 오류 0 · dec_check 불일치 0 · flow_test 링크 606개 보임·JS 오류 0·헤드 1회 64p
- drop_check 실패: DP D1 '31개' 1건(3ADPA0474 확인 조건이 '바시티 후속과 비교' — 판단 수정 필요, 그대로 둠)
- 12/8 확인 목록 items 추가: FD·JP·JP_28S·SM_28S layout (백업 plan/backup_1208_keyitems/)

## ★★★ 12/8 R45 화면 시범 (사용자 검토 대기 — 승인 전 공통 적용·게시 금지)
- 지시: 첫 화면 = 카테고리 권고 한 문장 + 핵심 판단(제목→근거→다음 행동→상태), 파트 제목 아래 결론, PART 02 판단을 바꾼 근거 표+대표 자료 1개, PART 03 반영/조정, PART 04 RAW→권고·추가/변경/제외, PART 05 질문→AI 권고→선택지
- 코드: scripts/build_site.py UI45_JS (`--ui45 --out site_ui45` 일 때만, site/ 금지) · 백업 plan/build_site_before_r45ui.py
- 자료: layout.ui (plan/r45ui_seed.py — TR·WP·HOB·SK, 숫자는 그 페이지 analysis 에 있는 값만 검사) · 백업 plan/backup_1208_r45ui/
- 검토 주소: https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/pilot/r45ui/ (전후 비교 96장) · 캡처 review/r45ui/{before,after}
- 1100px 사이드바가 본문을 덮던 문제도 시범 CSS에서 고침(기본 화면엔 아직 없음)
- review/drop_check·dec_test·flow_test: SITE_DIR 환경변수로 다른 폴더 검사 가능(기본 site)

## R46 가독성 2차 시범 (12/8, 승인 대기 — 게시본 교체·전체 적용 금지)
- 대상: DJ·WJ·SWT·TS_28S·WJ_28S·WP_28S. 자료 plan/r46ui/<ST>.json → `plan/r46ui_seed.py` 가 layout.ui 에 씀(검사: 숫자 출처·키 상태·Product 카드 id 전부·사진 품번/역할). 백업 plan/backup_1208_r46ui/.
- 코드: build_site.py UI45_JS 에 추가(--ui45 빌드만): Product 대표 사진(역할 표시 판매 근거/현재 RAW/시장 사양 참고/기존 판매 모델/참고 상품, 몰 썸네일 600px) | 바꿀 것 제목 21px → 실적 숫자 → 확정 조건, 배지·라벨·가장 가까운 RAW·전체 사진은 '근거 상세' 접힘. 첫 화면 핵심 판단 사진(ui.keys[].img), PART 01 판매 수량 칸(ui.kpi)·판매율 비교 기준, PART 02 '사진에서 볼 것'(market.look), PART 05 0개 상태 숨김, ui.rename(바람막이 — 화면 열 때 바꿈, 시장 카드·외부 링크 제외). 백업 plan/build_site_before_r46ui.py.
- 지시서 agent/R46_PILOT_BRIEF.md, 자료 보기 plan/r46ui_dump.py(사진 주소 전체 출력 — 잘린 주소로 404 오판 주의).
- 검수: 6페이지 사진 108장 1440·1100 로드 OK, drop/dec/flow 시험 오류 0. 비교·시범 https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/pilot/r46ui/index.html
- 승인 시 할 일: rename 을 analysis 문장 자체로 옮길지 결정, 나머지 페이지 ui 자료 작성.

## R47 WJ F/W 한 페이지 시범 (12/8, 승인 대기)
- 검토: https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/pilot/r47wj/WJ.html (site_r47wj/WJ.html, 원격 = 로컬 확인)
- 빌드: `python -X utf8 scripts/build_site.py WJ --ui47 --out site_r47wj` (WJ_28S 같이 생기면 지움). --ui47 = ui45 + window.__U47 → UI45_JS `// 10. R47` 블록.
- 자료: plan/r47wj/WJ.json → plan/r47wj_seed.py → layout.ui.v47 (백업 plan/backup_1208_r47wj/). 빌더 백업 plan/build_site_before_r47wj.py.
- 순서: Summary 3문장 → Lifestyle(모델 수 결론 → 모델 → 물량) → PART 01 ①~④ 왜/그래서 + ⑤ 라벨 조합 리뷰(옛 Category) + 27F 구성 방향 → PART 02 출처 5개 기본 화면 → PART 03 방향 5가지(나온 곳 링크) → PART 04 Product(신규 1·주력 4·기타 2) → 구성.
- 공통 수정(모든 빌드): 티몰 사진 http://g.search*.alicdn.com → https://img.alicdn.com (https 페이지에서 깨지던 문제). 게시본 R44는 다시 빌드 전까지 그대로 깨져 있음.
- 주력 선정 기준: agent/MAIN_PRODUCT_RULE.md (28S 적용).
- review/flow_test.py 는 #ptK(핵심 판단) 링크 시험이라 시범본에선 해당 없음 — 시범 확인은 scratchpad chk47.py(링크 8/8·복사·사진).

## R48 (12/8) WJ 시범 — 표기 원본 교정 · PART 02 제자리 펼침 · PART 03 첫 줄 RAW
- 재현 순서(백업 plan/backup_1208_r48wj/에서 시작): `plan/r48wj_names.py --write` → `plan/r48wj_post.py` → `plan/r47wj_seed.py WJ` → `build_site.py WJ --ui47 --out site_r47wj` (WJ_28S.html 삭제).
- 원본 교정: analysis/WJ.json·layout/WJ.json·plan/r47wj/WJ.json 256문장. 상품 = '커브 바람막이', 같은 모델 라벨값 = ' × ', '칸'→'라벨 조합', '우븐 재킷'→'바람막이', '막았다·모자랐다' 단정 → 관측 결과. diff: plan/r48wj_names_diff.txt. 검사기 ✗ 8→7(새 오류 0).
- directions.dna_fit[0].products = RAW 4개(3AWJO0274·3AWJO0374·3FWJO0274·3FWJO0374) — site/ 다음 빌드에도 반영됨.
- v47 화면: PART 02 출처마다 대표 카드(180px·사진 240px·같은 줄 시작, plan market[].pick/ref_market) + 바로 아래 '전체 자료 펼치기'(아래쪽 fold 내용을 옮겨 옴, 제자리 열고 닫힘). PART 03 첫 줄 '27F 스타일' = 현재 RAW 사진 + 현재 Semi Over → 제안 Over → p3-<품번>.
- 남은 것: DNA 2~4행 27F 스타일 비어 있음 · 25F 같은 주 42.8/43.6 자료 충돌 · R44 게시본 티몰 사진(재빌드 전까지 깨짐) · 전체 카테고리 확대는 사용자 WJ 검토 후.

## R49 (12/8) WJ 시범 — 지역 카드 간격 · PART 02 큰 헤드라인·레퍼런스 5장 · Product 주력 먼저
- 재현: 백업 plan/backup_1208_r48wj/ → `r48wj_names.py --write` → `r48wj_post.py` → `r49wj_post.py` → `r47wj_seed.py WJ` → `build_site.py WJ --ui47 --out site_r47wj`.
- 원본: 나머지 22개 판매 비중 26.0%→26.4%(89,135pcs 분모) · 같은 모델 사양 'Over × 2L × Lining × Standard' 등 19문장 · VOC 대상 라벨 ' × '(v47 화면만) · 3 In 1 문장 '전체' 지역 표기.
- 화면: 지역 카드 아래 네 카드 간격 20px·가로 16px(1100px 2열) · PART 02 market[].head/sub(21px/19px) · 대표 사진 5장(1440 한 줄) · 티몰 '상위 14개 중 사진 확인 12개'(사진 없는 adidas 2개) · Product 순서 주력→신규→기타, 주력 카드 = 왼쪽 현재 27F RAW·변경 사항 | 오른쪽 26F 전작 판매 근거.
- 검사기 남은 ✗ 4개: ui.keys(핵심 판단 — 시범 화면에서 제거됨) 3개 · ui.rename 정규식 오탐 1개 → 시범 화면 영향 없음, site/ 정식 빌드에는 keys 블록이 보이므로 확대 전 정리.
- R49 추가(12/8): 핵심 판단 블록 정리 — ui.keys[0] 제목 '커브 바람막이 4개의 핏을…', ui.keys[1]·layout 문장의 'WJ 평균 47.9%' → '바람막이 전체 평균 47.9%'(지역 표기), '3AWJB0164의 커브 바람막이의' 겹 조사 정리, ui.rename 정규식 '다'를 \uB2E4로(같은 뜻, 검사기 오탐 해소). WJ 검사기 ✗ 0.
- 정식 빌드(site/)에만 남은 것: '27F 우븐 재킷 물량'·'우븐 재킷만의 특징'(계산 문구 — v47 이름 바꾸기로만 고침), VOC '대상 라벨' ' · ' 연결(v47 화면만 ' × '). 확대 때 렌더러 쪽에서 정리 필요.
- R49 마무리(12/8): 렌더러 NAME_FIX={"WJ"} — 화면 아이템 이름 meta.display_name(ITEMS '바람막이')·VOC 대상 라벨 meta.label_join ' × ' (다른 아이템은 WJ 검토 후 NAME_FIX에 추가; 팩 item_name과 ITEMS가 다른 아이템 40여 페이지). PART 02 1100px 대표 카드 4장(5번째는 '전체 자료' 안 '대표 사진 더 보기'). 주력 카드 제목 = 상품명 → 품번(보조). VOC '디자인이 새롭지 않습니다' 줄 숫자가 R34(12/7)부터 0으로 바뀐 것 R33 원문으로 복원(1위·1개·1건) — 다른 아이템에도 같은 0 치환이 있는지 확대 전 점검 필요.
- R50(12/8, WJ 파일럿만): '전체·자세히·상세' 링크 제자리 펼침(build_site.py v47 블록 (7) R50, 백업 plan/build_site_before_r50wj.py). 판매 전체 자료(#salesT)·한국·중국 전체(#regv)·전체 출처 목록(#market + 부록 '웹 출처' 사본)은 페이지 로드 때 버튼 아래 상자로 옮김 → 아래쪽 같은 접힘 제거. PART 04 '이유 자세히'·'자세히' 6개, PART 05 '이 제안 자세히 보기' 10개는 제안 카드를 빌려 와 펼치고 닫으면 원래 자리로. '지역 전략 n'·'제안 n' 교차 참조, PART 03 방향 목록→R카드, 파트 메뉴, PART 03→04 상품 링크는 이동 유지. 검사 스크립트 scratchpad r50.py.
- R51(12/8): 교차 참조('지역 전략 n'·'제안 n'·PART 03 방향 목록→R카드·R→P·P→G)도 제자리 펼침(표 안 링크는 바로 아래 줄). data-go 칩·파트 메뉴·PART 03→04 상품·'모델 수 변화표'는 이동 유지. 백업 plan/build_site_before_r51wj.py. 1100px R5 한 곳 21px 밀림 남음.
- R52(12/8): PART 02 경쟁사 기본 화면에 .keys(핏·기장/가격/기능/수요 + [30][32]) 복구, 전체 자료 = 비교 전문(문단·숫자·MLB Slim 2 대 티몰 3·자세한 근거·근거 숫자 19개 펼침). 대표 사진 = r49wj_post.py MORE2(섹션별 +2~3) · 화면 폭 기준 카드 수 n=max(4,floor((W+14)/214)) → 1100=4·1440=5·1900=7, 남는 카드는 '대표 사진 더 보기'. 백업 plan/r49wj_post_before_r52.py.

## R53 (12/9) — PART 02 근거 기본 화면 · 그래서 연결 · 전체 카테고리 새 라운드
- 렌더러(scripts/build_site.py, 백업 plan/build_site_before_r53.py): 시장 카드 = 관측 제목 → 근거 줄(keys/numbers) → 출처 → 왜? → 그래서 <계획 시즌>에는 → 대표 사진(FIT 4/5/7) → 전체 자료(기본 화면에 없는 본문·수치·품번 비교·근거 숫자표·원문). layout.ui 없는 페이지도 --ui47 이면 분석에서 자동(auto_picks, SPL).
  - FULL 자료는 카드 번호가 아니라 출처 이름(경쟁사·한국 시장·중국 시장·SNS·VOC)으로 찾음, 자사 판매·지역 카드도 출처 이름으로.
  - VOC 사진은 analysis.voc 의 styles 품번으로 채움.
  - 계획 파일에 그 카드가 있고 so 가 없으면 '일부러 비움' → 원문 그래서를 넣지 않음.
- 카드별 why·so: plan/r53/<ST>.json (63페이지, 에이전트 5개 작성, agent/R53_BRIEF.md) → plan/r53_seed.py 가 검사 뒤 analysis layout.ui.v47.market 에 기록(백업 plan/backup_1208_r53/). WJ 는 기존 파이프라인(r49wj_post) 그대로.
- so 비운 카드 7: TR_28S i4, RS_28S i6, WS_28S i5, ETC i4, DR_28S i4 (이어지는 권고 없음) + OP_28S i2, WJ_28S i4, HD i5 (내가 연결 약해 뺌).
- 빌드: scripts/build_site.py --ui47 --out site_r53 (주간 weekly_update ⑥ 에도 추가) → 64 페이지 + index/GRP 복사. WJ 는 파이프라인 후 WJ 만 다시 빌드.
- 게시: s3 …/pilot/r53/ 69파일, 원격=로컬 확인. site/ 공식본은 그대로.
- 남은 예외: 대표 사진 4장 미만 카드(시장 상품 자체가 적음) — RS_28S 경쟁사·SNS·VOC 0~1장, 그 외 16페이지 일부 카드 2~3장. 자료 충돌 보고: TR 트랙탑 47.7/48.0, FD 크롭 5/2, MT 반집업 7/5, CRB 12→10/8, WP_28S Outdoor/Feminine 표기.

## R54 (12/9) — PART 02 근거 복원 · 티몰 제목 · 주간 새 화면 검사 → 공식 게시
- 공식 게시(사용자 지시 "파일럿 말고 기존 링크로"): `publish.py --site site_round --rid R54` → v3/ 현재본 69파일 + rounds/R54, 원격=로컬 확인. 로컬 저장 rounds/R54_2026-12-09_…
- 새 라운드 화면 폴더는 이제 고정 이름 `site_round/`(라운드 이름 site_round/_ROUND.txt). site_r53 은 R53 검토본으로만 남음.
- 렌더러 중복 정리(build_site.py, 백업 plan/build_site_before_r54.py): 숫자가 기본 화면에 있어도 기간·비교·지역·예외·해석·품번 말이 새로 붙으면 남김, 라벨 표기 차(슬림/Slim·여유/Semi Over·숏/엉덩이)는 같은 말로, 다음 시즌 권고 문장은 '그래서'가 있으면 뺌, 인용 링크 유지(innerHTML 문장 단위). 페이지별 펼침 문장은 v47.market[].full(분석 원본) — WJ 경쟁사만 plan/r49wj_post.py FULL.
- 티몰 상세 제목 = '티몰 <페이지 표시명> 상위 상품 N개 중 사진 확인 M개' (N = 팩 market_items 중 중국 티몰 수 sp.cn_total, M = 화면 figure 수, 사진 깨지면 __u7rm 이 다시 셈). 표시명 없으면 '티몰 상위 상품'.
- 주간(weekly_update ⑥): site/ 빌드는 그대로 + site_round 빌드(먼저 파일 삭제 → 실패면 '새 라운드 build 실패', 검사 안 함) → check_page --site site_round --txt review/weekly/<주>/page_round → 전주 비교 기준 history/<지난주>/site_round(+page_round), 없으면 기존 site/ 로 하고 보고에 '구조 다름, 첫 실행' 표기. ① 사본이 site_round 도 복사. 보고 표에 '새 라운드 build'·'비교 기준' 열.
- check_page.py --site/--txt, page_text.py --site/--out, check_images.main(site_dir), publish.py --site/--rid 추가.
- 시험: DJ 원본 so 에 시험 문장 → site_round/DJ.html → page_round 글 → DJ_page_diff.md '+' 줄 확인 후 되돌림. 빌드 실패 모의(analysis 깨뜨림) → 실패 기록·검사 안 함 확인 후 복구. 시험 기록 plan/backup_r54_weekly/(state·주 폴더 원래대로).
- 렌더러 JS 안의 alicdn 주소 문자열이 이미지 검사기에 '인용 사진 깨짐'으로 잡혀 'https:'+'//img.alicdn.com…' 로 나눔.
- 남은 예외: 사진 4장 미만 카드 17페이지(RS_28S 가장 적음), PART 03·04 링크 1100 21px·지역 전략 칸 간격(R53과 같음), TR_28S VOC 원문 '편하입니다' 오타, 자료 충돌 5건(R53 절).

## R55 (12/9 공식 게시 — v3/ + rounds/R55)
- 기준: agent/CATEGORY_DASHBOARD_MASTER_DIRECTIVE.md. 64p 적용표 review/r55_table.md.
- × 표기: 후보 찾기 plan/r55_xlabel.py <화면 글 폴더> → review/r55_xlabel/<ST>.json, 판정 기록 <ST>_fixed.json·<ST>_keep.json, 지시서 agent/R55_XLABEL_BRIEF.md. 후보 2,160 → 788(남김 731 기록 · 조합 나열 경계). 백업 plan/backup_1209_r55x/.
- PART 01: plan/r55/<ST>.json(c1 4개·labels) → plan/r55_seed.py. 검사 오류 수정 지시서 agent/R55_VFIX_BRIEF.md(v47 오류 106→0). WJ 는 plan/r47wj/WJ.json 을 layout v47 에 직접 맞춤.
- 렌더러: 첫 화면 게이트(u47w) · PART 02 지표명 열(.kl/.kv, --kw) · .duo 줄바꿈(1100 넘침) · 열고 닫을 때 링크 위치 고정(keep) · 대상 라벨 LJ(축 다르면 ×) · '칸별 구성 —' → '라벨 조합별 구성 —'(21p 원본).
- 중국 VOC: 6p(DJ TR SWT MT_28S SWT_28S WJ_28S) situation.points[5] VOC + v47.market i=5. PM_SNK 는 FNF.CN_AX 권한 없음(주간 계정으로 VOC 수집 불가). review/r55_voc_check.json.
- 남은 것: check_page '첫 화면 volume_to 안 보임' 62p(R54와 같음 — Summary 우선 화면과 규칙 불일치), 'n배' 5건·validate 9건(R54부터), Summary 3문장의 내용 순서(①판매 ②강화 조합·신규 ③Lifestyle)는 개수만 확인, 렌더러 조립 문구 일부(빼는 것 목록 등) 원본 이름 그대로.

## R56 (12/9) — WJ 기준 누락 전수 점검 · DJ 재작성 (게시 대기)
- 발견: WJ 방식(Summary ①판매→②강화 조합·신규→③Lifestyle, Lifestyle 굵은 결론, PART 01 ⑤ 결론 줄, PART 03 방향·나온 곳·27F 모델 사진, PART 04 주력 선정 기준·좌RAW/우전작·카드 사진)은 원본 v47 항목(summary·life·lab_lead·c1_dir·dirs·dna_row·prod)이 있을 때만 그려진다. R55까지 WJ 한 페이지에만 있었다.
- 전수 점검표: review/r56_wj_audit.md (64p, 렌더 후 DOM). WJ·DJ 0건, 나머지 62p 각 11~13건. 주력 전작 판매율 미달·전작 없음 49p(용품 품번 형식은 검출 누락 가능 — 확인 필요), '칸' 표현 28p, PART 03 반영/조정 상자 없음 54p.
- DJ: plan/r56/DJ.json → plan/r56_seed.py DJ --txt <page_text 폴더>. 주력 = Outdoor × Light(26F 판매 25.0%·판매율 32.1% > 평균 22.0%) 전작 확인 RAW 3개 3ADJO1176←3ADJB8066 · 3ADJO1076←3ADJB0466 · 3ADJO9176←3ADJB0166. 3ADJA0476(전작 20.4% < 22.0%)·3ADJO2076·3ADJA0176은 '그 밖의 확인'.
  analysis/DJ.json plan_top.hero 에 1076·9176 카드 추가, 0476 '주력으로 두되'→'주력에서 빼', PART 01 ① 그래서·개요 '주력 4개' 맞춤(plan/r55/DJ.json 도). 렌더러: dna_row.fx[품번].
- 백업 plan/backup_1209_r56/. DJ 검사: WJ 점검 0 · 분석 검사 기존 1건(cards title) · PART 01 OK · 링크 81 dead 0 · 3너비 넘침 0.
- 남은 일: 공식·R56 게시(사용자 승인 필요 — 자동 게시 차단됨), 62페이지 같은 틀 작성(에이전트 ≤5·하위 작업 금지), '칸' rename 공통화 검토.

## 12/9 — 티몰 경쟁사 丰潮 API 전환 (R57 게시 대기)
- 기록: review/r57_china_api.md (기준일·범위·남은 차이·검수). 백업: plan/backup_1209_cnapi/.
- 순서: scripts/china_api.py → china_api_attach.py <ST…> → china_api_refs.py <ST…> → 문장 숫자 교체(plan/backup_1209_cnapi/*_cn_*.py, pick_stat_fix.py) → validate → build_site --ui47 --out site_round.
- 다음 주: 새 창이 나오면 china_api.py 가 새 판만 받음. research/china_model_map.json 에 verified 모델을 늘려야 합산이 늘어남.
- 미승인: R57 게시 · V_LABEL_ALIGNMENT_GAP Snowflake 적용(파일만 수정) · 62페이지 WJ 재작성(사용자 DJ 확인 대기).
