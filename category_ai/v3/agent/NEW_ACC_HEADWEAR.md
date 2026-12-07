# 12/6 ACC 모자(HEADWEAR) 4페이지 — NEW_SS_1206.md · NEW_ACC_PILOT.md 의 추가 지시

기본 지시는 `agent/NEW_SS_1206.md`(읽는 순서·분석→결론·토큰 효율·지켜야 할 것·보고)와 `agent/NEW_ACC_PILOT.md`(ACC 관점 3-AA, 그룹 칸 축, VLM 필요 축, **계산식 R32 절**)를 그대로 따른다. `agent/NEW_1206B.md` 의 '검사'·'주간 갱신 대비'·'결정 선택지 물량', `agent/NEW_1206C.md` 의 '작은 아이템 원칙'도 적용한다. 아래만 다르다.

## 대상
| 페이지 | 시즌 | 묶은 절 | 참고(형식·해석만, 숫자 재사용 금지) |
|---|---|---|---|
| UBC 언스트럭쳐 볼캡 F/W | 26F 판매(진행 중) → 27F RAW → 27F 기획 | – | analysis/UBC_28S.json, research/UBC_28S_web.md |
| SBC 스트럭쳐 볼캡 F/W | 같음 | – | analysis/SBC_28S.json, research/SBC_28S_web.md |
| BNE 비니·방한모 F/W | 같음 | 방한모(WTC) | – |
| HAT_28S 햇·선캡·메쉬캡·비니 S/S | 26S 판매(마감) → 27S RAW → 28S 기획 | 선캡(SUC)·메쉬캡(MSC)·S/S 비니(BNE) | analysis/UBC_28S.json |

- 그룹·하위 카테고리 정의 `plan/acc_groups.json`, 그룹 개요 `analysis/GRP_HEADWEAR.json`(모자 안에서 이 카테고리의 비중·판단 — 페이지 결론이 개요 카드와 다르면 이유를 밝힌다).
- 웹 조사는 `research/<STEM>_web.md` 에 새로 모은다(S/S 조사 파일은 고치지 말고 F/W 에 맞는 기사만 가져다 인용 가능).

## F/W(UBC·SBC·BNE) — 진행 중 시즌
- 26F 판매 창은 9~2월이고 팩은 11/29 기준(26주 중 약 13주). **시점 착시 점검을 반드시 쓴다** — 비니·방한모는 12~1월이 성수기라 누적 판매율로 마감을 단정하지 않는다. 전년 같은 주(25F) 대비로 비교한다.
- ACC 물량 비교 기준 = 26F 이니셜 오더(3-AA). 계산식의 '이니셜 ÷ 판매' 비율은 진행 중 판매로 나눈 값이라 마감 때보다 크다 — 지역 합계는 26F 이니셜과 같아지고(칸 배분만 판매 비중으로 바뀜) 이 점을 문장에 밝힌다. 27F 이니셜 진행분(plan_init)은 팩에 없다 — 없다고 쓴다.
- 27F RAW 가 기준 구성이다(UBC 15 · SBC 3 · BNE 15스타일).

## 묶은 절 (BNE 의 방한모, HAT_28S 의 선캡·메쉬캡·S/S 비니)
- 사용자 결정: 묶은 페이지 안에서도 하위 카테고리마다 판매·모델·결론을 따로 쓴다. 분석 JSON 에 `sub_sections` 배열을 넣는다:
  `{"key":"SUC","title":"선캡","sales":"…","models":"…","conclusion":"…","evidence":[{"ref":"acc.sections.SUC.sales_by_region.TTL.st","note":"…"}]}`
- 자료: 팩 `acc.sections.<KEY>`(지역별 판매·전년, 모델 수, 이니셜·리오더·소진, 라벨). 칸 계산식(물량)은 부모 카테고리(햇·비니)만 — 묶은 절의 물량은 계산식이 없으니 pcs 권고를 만들지 않는다(이니셜·리오더 실적과 방향만).
- HAT_28S: 27S RAW 는 햇 2스타일뿐 — 선캡·메쉬캡·S/S 비니의 27S 구성은 팩 `acc.sections.*.models.base_raw` 로 확인해서 쓴다.

## 끝난 뒤
작성자 최종 재검토(review/<STEM>.json final_check, open 0)까지 마치고 보고. 독립 재검토는 지휘자가 따로 돌린다. 화면 틀(렌더러)이 지금 정리 중이라 build_site 결과가 조금씩 바뀔 수 있다 — 검사(check_page)는 마지막에 다시 돌린다. 렌더러 문제는 고치지 말고 목록으로만.
