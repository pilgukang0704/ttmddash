# 이너 라벨 축 시범 — TS_28S (2026-12-18)

## 목표
이너라벨링값.xlsx(아이템별 O 표시 컬럼)를 카테고리 AI 보고서의 **아이템 전용 라벨 축**으로 넣는다.
대상 TS·MT·HD·TR·PT 중 TS_28S(S/S)를 먼저 끝까지(팩 → 분석 원고 → 화면 → 라운드 게시) 하고, 같은 틀로 나머지를 넓힌다.
최신 주로 다시 만든다(27S 실제 발주·시장·인스타·티몰 주간).

## 순서
| # | 단계 | 내용 | 확인 |
|---|---|---|---|
| 0 | 백업 | packs·analysis·layout TS_28S → history/inner_pilot_1218/ | 파일 3개 |
| 1 | 축 정의 | plan/inner_label_axes.json(엑셀 → 아이템별 컬럼). build_pack AXES["TS"] = 기본 4축(라이프스타일·성별·핏·가격대) + 엑셀 13컬럼 + 그래픽 크기·위치(GRAPHIC_DETAIL에서). 기능·후가공은 시즌마다 표기가 달라 묶음 값으로 | 값 목록 점검 |
| 2 | PREP 추가 칸 | 판매 캐시에 없는 칸(FABRIC_BLEND 등)을 PREP에서 품번별로 붙임(ACC prep_extra 방식) | 채움률 |
| 3 | 팩 다시 만들기 | build_pack → china_trend → scale(주간 실행기 build 단계와 같은 순서), 최신 주 | 오류 0 |
| 4 | 비교 | pack_diff 옛 팩 ↔ 새 팩: 바뀐 숫자(발주·시장·인스타·티몰) 목록 | 보고용 |
| 5 | 분석 원고 | 라벨 파트(labels)를 새 축으로 다시 씀 + 사라진 축 근거 정리 + 최신 숫자 교체. 확인 방식: 전체 판매율·품번 중앙값·1위 품번 뺀 판매율·25S 같은 방향. 같은 Jacquard 품번이 여러 칸에 겹치는 점 명시 | validate 오류 0 |
| 6 | 검사 | validate_analysis · clarity_check · check_feedback --public · build_site TS_28S · check_page · page_text 읽기 · 접힘 펼쳐 캡처 | 오류 0 |
| 7 | 게시 | publish.py 새 라운드. 별도로 올린 inner/TS_28S.html은 TS_28S 보고서로 넘기는 안내로 교체 | 게시본 sha |
| 8 | 확대 준비 | MT·HD·TR·PT 축 정의·채움률 점검표 | 사용자 확인 후 진행 |

## 지키는 것
- 라벨 값은 RAW 그대로(대소문자 흔들림만 합침), 숫자는 계산 결과만, 헤드라인 "[근거] 때문에, [결론]", 존댓말.
- 판매 = 26S 마감(캐시), 비교 = 25S 마감, 기준 구성 = 27S RAW + 실제 발주(HTML_Dashboard SQL).
- 다른 세션 허브 파일·미커밋 파일은 건드리지 않음. 커밋은 지시 시.
