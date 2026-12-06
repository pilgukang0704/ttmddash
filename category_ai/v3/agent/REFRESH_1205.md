# 12/5 카테고리 갱신 작업 지시 (TR_28S 기준으로 끌어올리기)

작업 폴더: `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3` (python 은 `python -X utf8`).
기준 결과물: `analysis/TR_28S.json` + `site/TR_28S.html` — 사용자가 "훨씬 좋아졌다"고 확인한 수준. 이 수준(섹션 구성·문장 틀·VOC 행동·사진 인용·근거 표기)에 맞춘다.

## 이미 끝난 것 (다시 하지 말 것)
- 팩 재생성 완료: `packs/<STEM>.json` 은 12/5 최신 Snowflake 자료(무신사 사진 라벨 VLM 포함) + china_trend + scale 반영본. 옛 팩은 `rounds/<STEM>_pack_before1205c.json`.
- 무신사 시장 자료에서 **다른 아이템이 잘못 섞인 상품은 이미 뺐다** (`market.musinsa.excluded_not_item`). 이건 분류 오류이지 시장 신호가 아니다 → **리포트에 '무신사 분류에 ○○가 섞여 있다' 같은 내용을 쓰지 않는다.** 빠진 상품(mu:번호)을 인용하던 곳은 남은 상품으로 바꾼다.
- 바뀐 곳 목록: `review/<STEM>_refresh.md` (라벨 변경·근거 숫자 변경·사라진 근거).

## 순서 (분석 → 결론. 결론을 먼저 정하지 않는다)
1. `agent/RULES_DIGEST.md` 와 `agent/OUTPUT_SCHEMA.md` 를 읽는다. 필요하면 `agent/CATEGORY_ANALYST.md`(전체 작성 절차), `agent/READER_REVIEW.md`.
2. 시작 전 백업: `cp analysis/<STEM>.json rounds/<STEM>_before_refresh1205.json`
3. `python -X utf8 scripts/sync_numbers.py <STEM>` — 근거 값과 같은 카드 글 속 숫자를 새 팩 값으로 바꾼다(기록 review/<STEM>_sync.txt).
   - **주의: 근거(evidence)로 안 걸린 글 속 숫자(예: 후기 '(280건)', 평점, 합계)는 안 바뀐다.** 바뀐 카드의 글을 팩과 직접 대조해 고친다.
   - 숫자가 바뀌어 **방향(평균 위/아래, 늘림/줄임, 순위)이 달라진 카드는 자료를 다시 보고 분석→결론을 새로 쓴다.** 그대로 두지 않는다.
4. `python -X utf8 scripts/validate_analysis.py <STEM>` 오류를 0으로 만든다. 오류 종류별 처리:
   - 값 불일치 → 팩 값으로(글도 같이).
   - 인용 사진 모양 불일치 → 사진을 실제로 본다(`market_items[id].img` URL 을 내려받아 PIL 로 여러 장 붙여 한 장으로 만들어 Read 로 보기 — 토큰 절약). 문장과 맞으면 `review/<STEM>_photo_check.json` 에 `{"id":..,"ok":true,"why":..}` 로 기록(검사기가 그 id 는 넘어감). 안 맞으면 문장이 말하는 바로 그 모양의 상품으로 바꾼다. 형식은 `review/TR_28S_photo_check.json` 참고.
   - VOC 형식(action/do/labels/styles) → TR_28S 의 voc 처럼 '불만 → 다음 시즌에 무엇을 어떻게 고칠지', 대상 라벨값·품번을 붙인다.
   - 분량·빠진 섹션(core 모드) → 아래 '전체 작성' 참고.
   - 신규(plan_top new) 형식 → TR_28S 의 plan_top 신규 항목 형식을 따른다.
5. `python -X utf8 scripts/build_site.py <STEM>` → `python -X utf8 scripts/check_page.py <STEM>`. 이번 작업으로 생긴 check_page 오류는 고친다(예전부터 있던 내부 경로 표시·회의 자료 S3 경로 오류는 보고만).
6. 끝으로 페이지 텍스트를 한 번 읽어 사람 눈으로 검토(READER_REVIEW.md 기준): 숫자가 문장끼리 맞는지, 결론이 분석에서 나오는지, 어려운 말·약어·내부 이름이 없는지.

## 전체 작성 (core 모드 페이지만: HD, UBC_28S)
- 지금 글은 섹션이 빠진 core 모드라 게시 불가. `agent/CATEGORY_ANALYST.md` 절차대로 TR_28S 와 같은 full 구성으로 다시 쓴다(기존 글의 맞는 내용은 살린다). 웹 조사 자료는 `research/<STEM>_web.md`(없으면 G_HOODIE_FW_web.md / G_CAP_SS_web.md).
- 물량 숫자는 `scripts/scale.py --alloc <STEM>` 등 계산식 결과만 쓴다. 임의 배분 금지.
- UBC(용품): S/S 3~8월 창, 카테고리 이름은 PREP CATEGORY(언스트럭쳐 볼캡), 발주는 acc_orders 자료.

## 지켜야 할 것
- 숫자는 팩·계산식에서만. DS LAB 근거 금지. 화면 문구는 쉬운 한국어, 온전한 문장, 'n배'는 무엇의 무엇 대비인지. 통계 약어 금지. 'PREP' 대신 'RAW'.
- 결론 한 줄 → 이유 → 전략 순서의 문장 틀은 TR_28S 를 본뜬다. 판매 극대화 물량(잘 팔린 칸을 늘림), 한국/중국 차이를 분명히.
- **수정 금지:** `scripts/` 아래 파일(고쳐야 하면 무엇을 왜 고쳐야 하는지 보고만), 다른 STEM 의 파일, `analysis/WP.json`·`analysis/TR_codex.json`, 상위 폴더 `hub/`. git commit 금지, 게시(publish.py) 금지. 백그라운드 감시 셸 금지.
- 끝나면 보고(한국어, 짧게): validate 오류/경고 수, 결론이 바뀐 카드와 이유, 사진 교체 수, 고치지 못한 것, scripts 수정이 필요한 점.
