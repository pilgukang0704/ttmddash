# MCP와 AX Link 앱 업데이트 점검표

사용자가 MCP 에이전트 세션에서 직접 진행한다. TMD 총괄은 `MLB_AX_MCP` 폴더를 고치지 않고 Snowflake 쪽 준비 상태만 확인한다.

## 12월 27일 17시 기준 차이

MCP가 지금 보여 주는 자료는 12월 25일 19시 12분에 뽑은 것이다.

| 뷰 | MCP | Snowflake |
|---|---:|---:|
| `V_TREND_POST` | 5,174 | 5,235 |
| `V_TREND_ITEM` | 179,433 | 180,449 |
| `V_XHS_TREND_POST` | 3,082 | 3,133 |
| `V_XHS_TREND_ITEM` | 87,531 | 88,697 |
| `V_BRAND_PRODUCT` | 57,275 | 57,330 |
| `V_LABEL_ALIGNMENT_CHECK` | 없음 | 353 |

행 수가 같은 뷰도 값은 달라졌을 수 있다. 예를 들어 `V_LABEL_RULE`은 473행 그대로지만 규칙이 v9로 바뀌었다.

## MCP에서 할 일

1. `export_views.py`를 실행한다. 이 스크립트는 뷰 이름을 Snowflake에서 매번 읽으므로 새 뷰도 함께 뽑힌다.
2. 새 뷰 `V_LABEL_ALIGNMENT_CHECK`가 생겼고 `V_MUSINSA_PRODUCT_MLB_LABEL`과 `V_TMALL_PRODUCT_MLB_LABEL`에 `MLB_VALUE_NORM` 칼럼이 늘었으므로 AX Link 앱 재료는 `make_data.py --schema`로 만든다. 표 정의 파일은 새 번호로 추가한다.
3. 앱에 새 구조를 반영한 뒤 자료를 올린다. 앱은 칼럼 구성이 다르면 적재를 멈춘다.
4. `list_views`에서 새 뷰와 기준 시각이 보이는지, 52주차 게시물이 조회되는지 확인한다.

## 시작해도 되는 조건

- [ ] Trend 52주차 마감 라운드 적재
- [ ] RedNote 52주차 마감 게시와 적재
- [ ] Brand Nike 239건과 12월 28일 자정 수집분 처리
- [ ] 12월 28일 아침 정기 작업: 티몰 06:30, 무신사 06:50, GTM 07:10, TMD 허브 07:30
- [x] 무신사와 티몰 MLB 라벨 뷰에 `MLB_VALUE_NORM` 칼럼 추가(12월 27일 적용). 남은 칼럼 변경 작업 없음
- [x] 라벨 규칙 v10의 새 속성은 기존 `ATTRIBUTES` 칼럼에 들어가므로 칼럼 변경 없음(Trend 08 보고서)
- [ ] `V_LABEL_ALIGNMENT_CHECK`와 `V_LABEL_ALIGNMENT_GAP` 최종 확인

