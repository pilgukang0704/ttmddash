# 경계 신발 15개 모델 결정 반영 (2026-12-27)

사용자가 경계 신발 15개 모델의 값을 정했다. 결정 파일은 `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\81_user_decisions_shoe_boundary.json`이고, 대상 상품과 선택지 설명은 같은 폴더의 `80_shoe_boundary_decisions.html`에 있다. 두 파일은 읽기만 한다.

## 공통

1. 자기 폴더에 해당하는 절만 따른다. 지시에 없는 행과 속성은 바꾸지 않는다.
2. 바꾼 행은 상품 ID, 전 값, 새 값을 표 파일로 남긴다. 화면에 적힌 상품 수와 실제 대상 행 수가 다르면 까닭을 적는다.
3. 검사를 끄거나 기준을 낮추지 않는다. 검사가 막으면 멈추고 까닭을 보고한다.
4. 로컬 커밋만 하고 푸시하지 않는다. 다른 폴더의 파일은 고치지 않는다.
5. 보고서는 `handoff/2026-12-27_audit-followup/`에 다음 번호로 쓴다. 문장에는 주어와 목적어를 넣고, 숫자에는 무엇의 숫자인지 붙인다.

## 무신사

1. `1494180`, `5880266`, `7538825`, `5110204`, `5189616`은 `CHUNKY`와 `sole_type.platform`으로 바꾼다. Design Type은 유지한다.
2. `5934746`과 `5997066`은 플랫폼 없이 기준 아이템에 둔다. 지금 값이 이미 그러면 바꾸지 않고, 어긋난 `heel_type.platform` 같은 값이 있으면 뗀다.
3. MLB 라벨 표에서 이 상품들의 행이 아이템 변경에 따라 달라지면 함께 다시 계산한다.
4. 검사를 통과하면 정해진 절차로 공개하고 `MUSINSA_PRODUCT`, `MUSINSA_PRODUCT_MLB_LABEL`에 적재한다. 적재 뒤 두 표의 행 수와 `V_LABEL_ALIGNMENT_GAP`의 `NEW_ROW_COUNT`를 확인한다.

## Brand

상품 공개, S3 쓰기, Snowflake 적재는 하지 않는다. 로컬 후보까지만 만든다. `auto_release.on`과 예약 작업의 설정도 바꾸지 않는다.

1. 후보 `output/brand_rounds/2026-12-27-audit-followup/staged/brand-decisions-reconciled`에 결정을 더해 새 후보를 만든다.
   - `CHUNKY / low_top_sneaker / sole_type.platform`: On Cloudtilt Cosmic LOEWE 9개, HYPERBOOST EPHR LT 6개, 클라우드솔로 33개(Loewe 17개, On 16개), DESCENTE 퓨텍트 V3 BOA 2개, 그리고 화면에 표시된 On Cloud Sky 2 1개와 On Cloudswift Youth 1개.
   - `CHUNKY / retro_runner / sole_type.platform`: Valentino 트루 액트 로우탑 2개, 메가라이드 AG 4개.
   - `RUNNER / retro_runner`, 플랫폼 없음: ORKETRO 5개.
   - Cloud Sky 2와 Cloudswift Youth의 나머지 색상은 바꾸지 않는다.
   - 기존 후보에서 쓴 구조, 투영, 자체 감사, 공개 관문, Snowflake 모의 적재를 새 후보에 모두 돌린다.
2. Brand의 기준표와 규칙을 Trend v9로 고정한다. 알림은 `C:\Users\AC1122\Desktop\FNF_DATA\Trend_dashboard\handoff\2026-12-27_audit-followup\03_v9_consumer_notice.md`다. 알림의 SHA를 대조하고, 밤 수집의 사진 판정 지시와 검증기가 v9 신발 규칙을 쓰게 한다. v8로 만든 기준본을 이어받는 검사는 계속 통과해야 한다.
3. 12월 27일 새벽 세션 `9c68df16341b4a76b6d3ac1394132eca`의 Nike 239건을 v9로 다시 정리한다.
   - `CHUNKY / performance_runner` 34건은 사진을 다시 보고 Design Type이 맞으면 `RUNNER`에 두고 플랫폼을 뗀다. 패션 스니커즈에 `performance_runner`가 붙은 행이 있는지 나머지도 모델 단위로 확인한다.
   - `brand_nightly_release.py --what-if`가 멈춘 까닭인 Nike 자체 감사의 열린 항목 14개를 사진으로 해결한다. `color_family` 누락은 값을 채운다. 설명만 붙여 넘기지 않는다.
   - 1번 새 후보를 기준본으로 삼았을 때와 지금 공개본을 기준본으로 삼았을 때 각각 어떤 절차로 공개해야 하는지 적는다. 공개 명령은 실행하지 않는다.
4. 12월 27일 03:02에 밤 수집이 정상 종료했는데 `AUTO_RELEASE` 기록과 `2026-12-27_release.md`가 남지 않은 까닭을 찾는다. 오늘 16:37의 `STOP` 기록은 총괄이 점검 모드로 실행한 것이다. 원인을 증거로 확인했을 때만 고치고, 확인하지 못하면 다음 실행에서 원인을 알 수 있게 기록을 더한다.
5. 오늘 밤 00:00 실행의 사전 점검이 `READY`인지 확인한다. 23시까지 끝내지 못한 일은 멈추고 남은 일을 보고한다.
