# A2 시즌 분리 + FW 시범(DJ) 지시서 — 12/21

작업 폴더: C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3
Python: C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8

## 목표
새 판(new edition) 파이프라인은 28S 의류 20페이지에서 완성됐다. 사용자가 FW 의류 18개·용품 25개까지 전부 새 판으로 바꾸라고 결정했다(FW 시범 확인 단계 없이 진행). 이 일은 두 부분이다.

1. **A2 시즌 분리**: 새 판 스크립트에 박힌 시즌 글자(25S·26S·27S·28S, 파일 이름 `_28S`)를 자료 묶음(팩)의 `meta.seasons`에서 읽게 바꾼다.
2. **FW 시범 DJ**: DJ(다운 점퍼) FW 페이지를 새 판으로 만든다. 이후 FW 17개는 원고 작성 에이전트들이 이 틀을 그대로 쓴다.

## 반드시 먼저 읽을 것
- agent/NE_FULL_ROLLOUT_PLAN.md: 1절 비교표, 5절 A 공통 준비, 6절 FW 시범, 진행 기록
- agent/NE_WRITER_BRIEF.md: 원고 규칙 전부. 12/21 추가 규칙과 발표본 검사 절도 읽는다.
- scripts/ne_run_front.sh, ne_run_stem.sh, ne_run_tail.sh: 단계 순서
- 팩 비교: packs/DJ.json(FW, meta.seasons: sales 26F 진행 중·ly 25F·base 27F RAW 81개·plan 27F) vs new/r79/override/packs/TR_28S.json(28S)

## FW 시즌의 뜻 (사용자 결정, 바꾸지 않는다)
- 판매 26F는 진행 중이고 2027-02 말에 마감한다. 판정은 26F 같은 주 판매율로 하고, 비교에는 25F 같은 주와 25F 마감을 함께 쓴다. 진행 중 시즌을 마감 시즌과 그대로 비교하지 않는다.
- 출발 구성은 27F RAW다. 지금 나간 27F 발주는 **선발주**이고 확정 결과로 따로 나누지 않는다.
- 제안 대상은 **27FW 방향**이다. 화면 표기는 출발 구성 "27F 선발주", 제안 "27FW"를 권장한다. 다만 더 자연스러운 표기가 있으면 한 번 정해 모든 FW 페이지에 같게 쓴다.
- 물량 규칙은 28S와 같다(낮은 조합에서 높은 조합으로 옮김, +50% 상한, 시험 상한).
- 시장·인스타·RED 창은 판매 시즌 창이다(팩 meta.seasons.windows).

## A2 방법
- 시즌 매핑은 한 곳(예: scripts/ne_season.py)에 둔다. 스템 → 팩 → {sales, ly, base, plan, 표기 문구, 파일 이름 접미사}.
- FW 스템 이름은 "DJ"처럼 접미사가 없다(site_round/DJ.html). 28S는 "DJ_28S" 꼴이다. 새 판 산출물 이름 규칙(new/r79/<STEM>_r84.html, presentations/<STEM>_summary.html, research/ne/*_<STEM>.json)을 접미사 없는 스템에서도 겹치지 않게 맞춘다. 예를 들어 FW DJ와 28S DJ_28S는 서로 다른 파일이어야 한다.
- FW용 팩은 new/r79/override/packs/<STEM>.json을 front 단계가 만들게 한다. build_pack 인자는 --items DJ --sales 26F.
- 데이터 키(25S/26S 같은 팩 키)와 화면 글자를 구분해서 바꾼다.

## 회귀 검사 (A2 합격 조건)
- 시즌 분리 전에 28S 20페이지의 현재 산출물을 history/ne_a2_before/에 복사해 둔다. 대상은 site_round/<STEM>.html, site_round/presentations/<STEM>_summary.html, new/r79/<STEM>_r84.html이다.
- 바꾼 뒤 각 28S 스템마다 ne_run_tail을 다시 돌린다. TS_28S에는 ne_run_stem을 돌리지 않는다. override를 다시 쓰지 않는 tail 단계만 돌린다. 결과가 바이트 단위로 같아야 한다.
- 바이트가 다르면 원인을 고친다. 빌드 시각 같은 의도된 차이만 허용하고, 허용한 차이는 목록으로 남긴다.

## DJ 시범
1. ne_run_front(FW 판), ne_calc, ne_color27(27F RAW), ne_market_gap(DJ 단어), red_trend, 티몰 순서로 돌린다. 먼저 `scripts/ne_qa/item_dicts.py`에 DJ 단어를 넣는다(ne_deck_v7 ITEMW·IKO, ne_r79_override IKO, ne_pres_entry IKO).
2. 원고 scripts/ne_write_DJ.py → analysis/new/DJ.json. 문장은 계산 파일만 읽어 만든다. FW는 매주 다시 돌리므로 숫자를 문장에 손으로 적지 않는다.
3. ne_run_stem, review/new/spec_DJ.json을 만들고 insight_spec에 합친다. insight_spec.json을 고치기 전에 history/insight_spec.json.bak_1221_DJ로 백업한다. 그다음 ne_run_tail을 돌린다.
4. 이야기 틀: 26F 판매가 지금 어떤가(25F 같은 주와 비교) → 27F 선발주 RAW가 그것을 반영했는가 → 27FW 방향(무엇을 늘리고 줄일까).
5. 옛 FW 페이지(site_round/DJ.html)에 있던 주간 결정(D 신호) 칸이 새 판에서 사라지지 않게 한다. 둘 자리는 정해서 보고한다.
6. build_site가 FW 스템을 새 판으로 site_round/DJ.html에 넣게 연결한다. 메인 목록의 FW 줄 숫자와 프레젠테이션 버튼도 연결한다(ne_pres_entry, ne_index_fix).
7. 검사: `scripts/ne_qa/review.py DJ`가 문제 0이어야 한다(FW 스템 이름을 받게 고친다). `scripts/ne_qa/status.py`에서 DJ 줄이 전부 ○여야 한다. 발표본 3·4쪽을 `scripts/ne_qa/deckshot.py`로 캡처해서 직접 보고 다운 점퍼 사진인지 확인한다. 접힘을 전부 펼친 전체 글을 읽는다.

## 문장 규칙
- humanizer-kr를 지킨다. 주어와 목적어를 쓰고, 번역투를 쓰지 않는다. 헤드라인은 "[근거] 때문에 [결론]" 꼴로 쓰고, 합니다체를 쓴다.
- 라벨값은 RAW 영어 그대로 쓴다. 필드 코드와 snake_case를 화면에 쓰지 않는다.
- "n배"는 무엇의 무엇 대비인지 쓴다. 의인화하지 않는다.

## 하지 말 것
- 게시하지 않는다(publish.py, s3). git을 쓰지 않는다.
- TS_28S에 ne_run_stem을 돌리지 않는다.
- 다른 세션의 hub 파일을 건드리지 않는다.
- 스크립트를 바꾸기 전에 history/<파일>.bak_1221_a2로 백업한다.

## 보고 (한국어)
1. A2에서 바꾼 파일
2. 회귀 결과: 20페이지 바이트 비교, 허용한 차이
3. FW 표기 결정
4. DJ 판단 요약(수치 포함)
5. 검사 결과와 화면에서 확인한 것
6. FW 17개 원고 작성 에이전트에게 줄 추가 규칙(NE_WRITER_BRIEF.md에 "FW" 절로 직접 추가한다)
7. 남은 문제
