# 12/6 S/S 새 카테고리 작성 지시 (26S 판매 → 27S 구성(RAW) → 28S 기획)

작업 폴더: `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3` (python 은 `..\..\..\venv_py311\Scripts\python.exe -X utf8`, PowerShell).
대상(각 에이전트는 받은 STEM 만): WP_28S · WJ_28S · SM_28S(우븐 반바지) · MT_28S · PT_28S · SP_28S(니트 반바지) · DP_28S · PQ_28S(카라 티셔츠) · JP_28S · HD_28S

## 이미 준비된 것 (다시 하지 말 것)
- `packs/<STEM>.json`·`.md`: 12/6 Snowflake 자료(26S 판매 8/30 마감, 25S 비교, 27S RAW·27S 실제 발주, 무신사 VLM, 인스타, 경쟁사, 네이버, 26S 스타일 카드, 중국 주간 흐름) + scale. 무신사에 섞인 다른 아이템은 이미 뺐다 — 리포트에 '분류에 섞였다'는 말을 쓰지 않는다.
- 물량 계산식은 R26 규칙(늘린 모델·새 칸은 그 지역·라이프스타일 가운데 모델 깊이만큼, `scripts/scale.py` 맨 위 NEW_DEPTH_RULE)이다. `scripts/` 는 고치지 않는다.

## 순서 — 분석 → 결론 (결론을 먼저 정하지 않는다)
1. 읽기(생략 금지): `AGENTS.md` → `agent/CATEGORY_ANALYST.md` 전체 → `agent/RULES_DIGEST.md` → `agent/OUTPUT_SCHEMA.md` → `agent/REFRESH_1205.md`(사진 확인·VOC 형식 부분) → `agent/READER_REVIEW.md`.
2. 기준 결과물(S/S): `analysis/TR_28S.json`(사용자가 "훨씬 좋아졌다"고 확인한 수준)과 `analysis/SWT_28S.json`. 같은 아이템의 F/W 페이지 `analysis/<ITEM>.json`(WP·WJ·MT·PT·DP·JP·HD)이 있으면 라벨 해석·경쟁사 맥락 참고만(숫자는 S/S 팩에서). 통째로 읽지 말고 필요한 섹션만 python 으로 골라 본다.
3. `packs/<STEM>.md`(요약서)를 먼저 읽고 자료를 전부 훑는다. 원본 json 은 필요한 칸만.
4. S/S 규칙: 비교 기준 = 27S 발주(RAW, 실제 발주). 26S 는 8/30 마감 시즌(마감 판매율). 시장·인스타 자료는 S/S 판매 창(pack meta.seasons.windows) 안 자료만, 중국 지사 FW 주간 리포트는 '지금 중국 시장 분위기'로만.
5. 웹 조사: `research/<STEM>_web.md` 를 만든다(형식은 `research/TR_28S_web.md`, '## 출처 목록' [n] 번호). 2026 S/S 실적·2027 S/S 트렌드, 한국·중국 경쟁사(무신사 상위 브랜드·나이키·아디다스·뉴발란스·디스커버리·코오롱 등 해당 아이템), 최근 기사 20~40개. 같은 아이템 F/W 조사(`research/<ITEM>_web.md`)에서 쓸 수 있는 것은 가져와도 된다(S/S 에 맞는 것만).
6. 물량은 `python -X utf8 scripts/scale.py --alloc <STEM>` 결과만(plan_top.cells 를 채운 뒤).
7. `analysis/<STEM>.json` 작성 → `scripts/validate_analysis.py <STEM>` 오류 0 → `scripts/build_site.py <STEM>` → `scripts/check_page.py <STEM>` 문제 0 → `scripts/check_images.py <STEM>` 깨진 이미지 0(분석에 인용한 사진이 깨졌으면 사진 확인표 ok 인 다른 사진으로 바꾼다).
8. 인용 사진은 직접 본다: 후보 여러 장을 PIL 로 한 장에 붙여 Read(토큰 절약). 결과는 `review/<STEM>_photo_check.json`(형식: `review/TR_28S_photo_check.json`).
9. READER_REVIEW.md 기준으로 페이지 글(`review/<STEM>_page.txt`, page_text.py)을 처음 보는 담당자 눈으로 다시 읽고 고친다. `review/<STEM>.json` final_check 도 이 판 기준으로. 최종 재검토는 고친 곳만이 아니라 **페이지 글 전체**를 다시 읽고 매기며(페이지 글은 page_text.py 결과 한 번만 읽으면 된다), 앞선 open 의 해결 기록은 지우지 말고 남긴다.
10. **독립 재검토(표준 단계, 생략 금지):** 작성자 재검토(9)가 끝나면 **다른 에이전트**가 `agent/INDEPENDENT_REVIEW_1206.md` 대로 페이지 전체를 처음 보는 눈으로 다시 보고, `READER_REVIEW.md` '사실 대조 체크리스트'를 팩·`scale.py --alloc` 과 python 으로 대조한다. 결과는 `review/<STEM>.json` 의 `final_check_independent_1206`(scores·고친 곳·pcs 대조·open). 12/6 독립 재검토는 작성자 검토를 통과한 10개 페이지에서 사실 오류 86건을 찾았다(`review/_independent_findings_1206.md`). 게시는 이 단계 open 0 뒤에만.

## 토큰 효율 (사용자 12/6: "전체를 여러 번 읽는 무식한 방법 말고 파트를 나눠 똑똑하게, 품질은 낮추지 말고")
- **규칙서는 한 번만 전부 읽는다.** 읽으면서 이 아이템에 필요한 규칙 번호·요점을 `review/<STEM>_notes.md` 에 짧게 적어 두고, 이후에는 그 메모와 필요한 절만 grep 으로 다시 본다. 같은 파일 전체를 두 번 읽지 않는다.
- **팩 요약서(.md)는 목차(`## ` 줄)부터 grep → 파트 단위로 offset/limit 읽기.** 원본 pack json 은 python 으로 필요한 키만 뽑는다(전체 출력 금지, 목록은 상위 n개만).
- **기준 페이지(TR_28S·SWT_28S)는 지금 쓰는 섹션만** python 으로 그 키를 뽑아 본다. 통째 읽기 금지.
- **analysis json 은 섹션별로 써서 python 으로 합친다**(dict 갱신). 고칠 때도 파일 전체를 다시 쓰거나 다시 읽지 말고 해당 키만 바꾼다.
- **검사기 출력은 ✗·△ 줄만** 걸러 본다(`| Select-String "✗|△"`). 고친 뒤 같은 검사를 다시 돌릴 때도 마찬가지.
- 사진은 여러 장을 PIL 로 한 장에 붙여 한 번에 본다. 웹 조사 결과는 research 파일에 바로 적고 대화에 길게 붙이지 않는다.
- 품질 기준(분량 문턱·전 섹션·근거 수·사진 확인·독자 검토)은 그대로다 — 줄이는 것은 '다시 읽기'와 '불필요한 출력'뿐이다.

## 지켜야 할 것
- 숫자는 팩·계산식에서만. DS LAB 근거 금지. 할인 제안 금지. 쉬운 한국어 온전한 문장, 'n배'는 무엇의 무엇 대비인지. 'PREP' 대신 'RAW'. 영어 라벨 그대로, 중국어만 번역. 상품을 가리키면 이름(품번).
- 판매 극대화(잘 팔린 칸을 '많이 실었다'고 줄이지 않음), 한국/중국 따로 진단.
- **수정 금지:** `scripts/`, 다른 STEM 파일, `analysis/WP.json`·`TR_codex.json`, 상위 `hub/`. git commit·게시(publish.py)·백그라운드 감시 셸 금지.
- `build_site.py <STEM>` 은 다른 에이전트와 동시에 돌 수 있다 — 자기 STEM 만 넘긴다.

## 끝나면 한국어로 짧게 보고
validate 오류/경고, check_page, 결론 한 줄(28S 물량 = 27S 발주 대비 %, 모델 27S RAW n → 28S m, 한국/중국), 사진 확인 수, 웹 출처 수, 한계, scripts 수정이 필요한 점.
