# 카테고리 분석 — 요약 규칙서 (full 방식, 2026-12-03 R18 개정 — core 모드 폐지)

> 원본 규칙서 `agent/CATEGORY_ANALYST.md`를 **처음부터 끝까지 읽는다**(R19 — 요약본만 읽어 3-M 라벨값+품번·인용 규칙·인스타 선택 규칙이 빠졌던 사고). 원본과 이 파일이 다르면 **뒤에 쓴 절(3-Z → 3-AA → 이 파일 3-AC·3-AD)이 이긴다**. 요약서 `packs/<STEM>_brief.md`를 먼저 보고, 세부는 `packs/<STEM>.json`을 검색한다.

## 1. 무엇을 만드나
MLB 상품기획 담당자가 **다음 시즌 이 카테고리를 얼마나(물량), 어디를(라이프스타일×핏 조합·한국/중국), 무엇으로(신규·주력) 키우고 줄일지** 한 장으로 결정하게 한다. 권고 + 근거 + 선택지. 결정은 담당자가 한다.
독자는 사람이다: 짧은 것보다 **되묻지 않는 문장**이 우선.

## 2. 숫자 (가장 중요)
1. 숫자는 만들지 않는다. pack·요약서·웹 조사 파일·`scale.py --alloc` 결과에 있는 값만 쓴다. 차이·비율은 `derived`에 계산식을 적는다.
2. **물량은 계산식만**: `plan_top.cells`(라이프스타일 × 핏 조합별 다음 시즌 모델 수, 필요하면 `regions` 한국/중국 모델 수)를 채우고 `python -X utf8 scripts/scale.py --alloc <STEM>` 결과(전체·지역·라이프스타일·조합)를 그대로 쓴다. 임의 장수 금지.
3. 판매 극대화 원칙: 지역 평균보다 잘 팔린 조합에 모델·물량을 싣는다. "지난 시즌 많이 실었으니 줄인다"는 근거가 아니다. 평균 아래 조합에 모델을 늘리려면 외부 근거를 문장에 적는다. 늘린 모델이 물량 증가의 대부분이면 점검 조건(risks)을 단다.
4. 비교 기준: S/S 기획 = 직전 시즌 발주(예: 27S 발주) 대비, F/W(발주 전) = 판매 시즌 입고(예: 26F 입고) 대비. 진행 중 시즌 판매율은 전년 같은 주 또는 예상 마감과 비교하고 기준을 문장에 적는다("11/29 누적", "예상 마감", "25F 마감").
5. 발주 = 실제 발주(HTML_Dashboard SQL, pack에 들어 있음). PREP 수량은 쓰지 않는다. 화면 글에서는 'PREP' 대신 'RAW'.
6. 네이버 검색량은 상위 키워드별로만(합치지 않음). 시장 성장률은 참고만, 물량에 곱하지 않는다.
7. S/S 페이지의 시장·인스타 자료는 그 S/S 시즌 창 자료다(가을·겨울 자료를 S/S 근거로 쓰지 않음). 중국 지사 FW 주간 리포트는 "현재 중국 시장 분위기"로만.
8. 표본: 판매 시즌 모델 3개 미만·입고 비중 3% 미만은 '신호'로만. RAW 미입력 50% 이상 축은 결론에 쓰지 않는다.
9. 근거로 쓰지 않는 자료: 디자인실 DS LAB 공유본(순환 인용).
10. MLB는 할인(마크다운) 정책이 없다 — 재고 해법으로 할인을 제안하지 않는다.

## 3. 문장
- 온전한 문장: 주어 · 시즌 · 지역(한국/중국/전체) · 지표 이름(판매율·입고·발주·판매) · 기준을 모두 넣는다.
- 'n배'는 반드시 "무엇의 X%가 무엇 Y%의 n배". 맨 'n배', 지표 없는 '%' 금지.
- 행동은 "무엇을 몇 개에서 몇 개로"(모델)·"몇 장에서 몇 장으로"(물량). 모호한 동사(보강·강화·최적화) 금지.
- 방향어와 숫자가 맞아야 한다(모델 줄이고 물량 늘면 "모델은 줄이고 물량은 늘린다").
- 영어 라벨·용어는 억지로 한국어로 번역하지 않고 그대로 쓴다. 중국어만 한국어로 번역(사용자 12/4). **라벨값은 RAW 표기 그대로 쓰고, 뜻이 필요하면 한국어 일반 명사만 붙인다**(12/7 재지적): '평직'→'Plain 조직', '커브드·곡선'→'Curved 핏', '기모'→'Brushed', '가을용'→'Fall'. 용어 풀이(ko 필드)도 같은 방식 — 번역어를 ko 에 넣지 않는다. 컬러도 라벨값 그대로(brown·navy, 사용자 12/7). 사내 코드·필드명(cy_st, D07, 'ny')을 글에 쓰지 않는다.
- 상품 1~2개를 가리킬 때는 별칭만 쓰지 말고 품번을 같이("공용 스몰로고 오버 후드(3ATRB0161)") — 페이지 전체. '장수' 대신 'pcs'. 시장 신호 우선순위: SNS → 무신사 랭킹 → 네이버 검색량(사용자 12/4).
- 한 문장 숫자 8개 이하. 품번은 카드에 2개까지.
- **같은 사실은 한 곳에만 자세히**, 다른 곳에서는 짧게 가리킨다(반복하면 고칠 때 모순이 생긴다).

## 4. 쓰는 필드 — full 방식 (R18: core 모드 폐지. 아래 plan_top 틀 + 기존 full 페이지의 모든 섹션)
`analysis/<STEM>.json`:
```
{"item","stem","as_of",   // "mode" 넣지 않음
 "plan_top": {
   "layout":"R13",
   "category": {"volume_to","volume_pct","regions":{KOR,CHN:{volume_to,volume_pct,growth_assumption_pct}},
                "reasons":{"sales","base","sns","comp"}  // 각 90자 이내 한 문장, 결론 숫자 1~2개
                "kr_cn":[{"what","kor","chn","so"}] 3~4줄, "why"(접힘 설명), "evidence":[핵심 숫자 근거 ≤12]},
   "insights_top":[{type,text(≤170자 온전한 문장),so(≤70자, 무엇을 몇→몇)}] ×3,   // 표만 봐선 모르는 것: 숨은 승자·숨은 위험·지역 차이·시점 착시·자료 충돌
   "lifestyles":[{value,models_to,regions{KOR,CHN:{models_to,volume_to,volume_pct}},short(40~60자),why}],
   "cells":[...], "new":[{name,count,lifestyle,fit,regions,why,cites}], "core":[주력 품번 ≤6],
   "risks":[{what,check,then}] 2~3
 },
 "parts": {"sales","region","market","dna","line","plan"} 각 {"conclusion"(한 문장),"strategy":[2~3 문장]},
 "next_plan":[{id,name,plain(두 문장·100자),action,target,models_now,models_reco}],   // 모델 수 변화 = bridge와 일치
 "bridge":[...],   // 모델 수 변화표(빼기·넣기 단계, add/modify)
 "decisions":[{id,question,options[],recommend,why,options_detail:[{label,effect,cells?,actions:[{when,who,what}]}]}] 3~5,
 "verdict":{"do","because","watch"}
}
```
- **그 밖에 full 섹션을 모두 쓴다**(사용자 12/3: 절약형 페이지가 빈약): `headline, summary, kpis, situation(현재 상황 — 출처별 진단·경쟁사·SNS 필수·사진 인용), sales, labels(라벨별 진단), insights(관찰·해석·반론·결론·확신), directions(여섯 출처 대조·answer_refs·cross_checks), strategy(lines·region·price·timing·color·portfolio·scenarios), plan_check, market, sns, voc, news, gaps, data_gaps, common_axes`. 형식과 깊이는 **`analysis/TS.json`(F/W 예시)·`analysis/TS_28S.json`(S/S 예시)** 와 `agent/OUTPUT_SCHEMA.md`를 따른다. 분석 글 전체 9만 자 이상(검증기 '분량' 문턱).
- 근거(evidence): 문장마다 받치는 숫자의 경로(요약서·pack 경로 그대로). 기존 full 페이지처럼 충분히(수백 개) — 단 같은 사실 반복 금지.
- `lifestyles[].why` 첫 문장은 "<기준 구성> n개 → <기획 시즌> m개"로 시작한다(예: "27S RAW 12개 → 28S 10개, …"). `plan_top.core`는 주력 품번 목록.
- `options_detail.label`은 `options` 글자와 똑같이. 권고안은 보통 cells 없음(= 맨 위 계획).

## 5. 순서
1. 요약서 읽기 → 2. cells 정하고 `--alloc` → 3. plan_top·parts·next_plan·bridge·decisions·verdict + full 섹션 작성 → 4. `python -X utf8 scripts/validate_analysis.py <STEM>` 오류 0까지 → 5. `python -X utf8 scripts/check_page.py <STEM>`(자동 점검) 문제 0까지 → 6. `build_site.py <STEM>` 성공. 생성용 임시 스크립트는 scratchpad에.

## 3-AA ACC(용품) 관점 (R18, 2026-12-03 사용자 지시)
- ACC는 수주회(트레이드쇼) 이니셜 오더 뒤 리오더로 채운다. 물량 판단은 '입고를 늘린다'가 아니라 **이니셜 대비 소진 속도·리오더 비중·구성(핏·컬러·가격) 효율**이고, **트렌드(무신사·인스타·검색) 비중을 의류보다 크게** 둔다.
- 이니셜·리오더 = DW_ORD ORD_TYPE × SESN_RUNNING(scripts/acc_orders.py → cache/acc_orders_<ALIAS>_<시즌>.json, 요약서 'ACC 이니셜 오더 관점' 절). 비교 기준 물량 = 판매 시즌 이니셜 오더(scale.acc_attach).
- 다음 시즌 물량 = **이니셜 권고**(scale.alloc_acc): 칸 판매 × 지역 이니셜 커버율 × 소진 속도 배수(0.8~1.25, 모델 1개 칸은 1배). 리오더는 시즌 중 판매 속도로 낸다 — 권고에 넣지 않는다.
- 기획 시즌 이니셜이 진행 중(수주회 전·중)이면 제목·결론에 **두 기준**을 같이 쓴다: '판매 시즌 이니셜 대비 ±%'와 '<기획 시즌> 이니셜 진행(날짜 기준) 대비 ±%'(_plan.vs_plan_init_pct).
- 한국과 중국은 구조가 다르다(예: 볼캡 26S 한국 이니셜 커버율 25%·리오더 비중 70%, 중국 100%·15%) — 지역별로 따로 말한다.
- 볼캡 핏 코드는 처음 나올 때 우리말 이름과 함께(plan/fit_guide.json: S 스탠다드·N 노멀·W 와이드·D 딥·H 힙·Q 스퀘어, 스트럭쳐 A·B·U·R).

## 3-AB 모델 1개 칸 (R18)
- 판매 시즌 모델이 1개뿐인 칸(그 지역)은 판매율·소진 속도 배수를 물량에 곱하지 않고 '신호'로만 쓴다(scale ⑦). 문장에서 '평균의 n배라 늘린다'로 쓰지 말고 '모델 1개라 신호로만 본다'고 쓴다.

## 3-AC VOC는 '언급'이 아니라 '27F 행동'이다 (R19, 사용자 지적 2026-12-04)
사용자: "VOC 같은 경우도 언급되었다가 아니라, VOC를 분석해서 차기 시즌에 개선해야 할 것, 긍정적인 것은 더 강화해야 할 것들을 문장으로 보여줘야."
- `voc.china[]`·`voc.korea[]` 항목마다: `theme`, `text`(무엇이 몇 건·몇 %, 원문 짧게 병기), **`action`: "개선"(불만 → 27F에 고칠 것) | "강화"(칭찬 → 27F에 더 키울 것)**, **`do`**: 27F에 어느 라벨값의 무엇을 무엇으로 바꾸거나 키우는지 온전한 문장(예: "Curved Wide(곡선 와이드) 핏은 27F에 밑위를 n cm 늘린 패턴으로 바꾸고, 대상은 …(3AWPV0464)"), **`labels`**(라벨값 목록)·**`styles`**(적용할 27F RAW 품번 목록), `evidence`.
- 개선·강화를 모두 다룬다(한쪽만 쓰지 않는다). 같은 내용은 strategy·next_plan의 trace(from "VOC")로 이어 붙인다.

## 3-AD 인용 사진은 문장과 같은 모양이어야 한다 (R19, 사용자 지적 2026-12-04)
사용자: "SNS의 넓은 실루엣에 카고 착장이 반응이 높다고 했는데 왜 인스타 첨부 링크들이 넓은 실루엣 사진도 없고 카고 디자인도 없는데?"
- `cites`·`ref_market`·`images`의 상품·게시물은 **문장이 말하는 바로 그 모양**(디자인·핏·기장·소재·컬러 라벨이 문장 단어와 맞는 것)만. 라벨이 맞아도 **사진에서 이 카테고리 상품이 또렷이 보이지 않으면 쓰지 않는다**(상반신 셀카·수영복·전신이 아닌 컷 등).
- 고르는 법: `python -X utf8 scripts/find_market.py <STEM> --src 인스타 --sort recent --max-followers 300000 --label design=cargo` 처럼 라벨·최근·계정 크기로 후보를 뽑고, 그중 고른다. 인스타 기간은 pack `meta.seasons.windows.instagram`(S/S는 S/S 창, F/W는 F/W 창, 판매 시즌이 끝난 뒤 기획이면 최근 26주). 반응 수 순서로 고르지 않는다. 같은 계정은 2회까지.
- 검사: `validate_analysis.py`가 문장 단어와 라벨이 맞는지, 창·계정을 본다. 그다음 `scripts/photo_check.py <STEM>`으로 사진을 내려받아 사람이 눈으로 확인하고 `review/<STEM>_photo_check.json`에 적는다 — ok=false인 인용은 바꿔야 검증을 통과한다.
- 상품은 라벨값이 주어, MLB 모델은 '이름(품번)' 예시로(3-M). 상품 이름만 쓰고 품번을 빼면 검증기가 막는다.

## 3-AE 보고서 공통 틀 글 (12/7, 사용자 확정 = 트레이닝 F/W 시제품)
- 파트마다 섹션은 **헤드라인(결론 한 문장) → 설명(근거 → 마지막 문장 = 그래서, 화면에서 굵게) → 포인트 → 그림 → 근거(접힘)** 순서. 글은 `analysis/layout/<STEM>.json`에만 쓰고 analysis 본문은 고치지 않는다.
- 자리는 고정: PART 01 리뷰 4(가격·출고·컬러·소재 **리뷰**는 PART 01 ④) · PART 03 DNA 2~3 · PART 04 구성 5(④는 같은 네 가지의 **결정**만).
- 쓰는 법·자리별 자료·검사: `agent/LAYOUT_FRAME.md`. 검사기 `validate_analysis.py`(layout 모양·한글 라벨·반말·숫자 출처) + 화면 검수기 `scripts/qa_layout.py`(접힘 전부 펼쳐 깨짐·넘침·카드 잘림·제목 크기).

## 3-AF 본문 전체 존댓말 (12/7 사용자: "HD 보니깐 또 있다. 적용한다.")
- analysis 본문의 모든 설명 문장은 "~합니다·~입니다·~했습니다"로 끝냅니다. "~한다·~이다·~했다"는 쓰지 않습니다(새 틀 글만이 아니라 본문 전체).
- 수량 단위는 pcs입니다("장" 금지).
- 짧은 칸(글자 수 제한)에서 넘치면 문장을 줄입니다. 반말로 되돌리지 않습니다.
- 그대로 두는 것: 판정 값(move: 키운다·줄인다), 기사 제목, 인용 원문, 근거 값(evidence value). 판정 값은 화면에서 "키움·줄임·유지"로 보입니다.
- 검사: `validate_analysis.py`가 반말 끝을 오류로 잡습니다. 고치기: `python -X utf8 scripts/polite_fix.py <STEM>`.
