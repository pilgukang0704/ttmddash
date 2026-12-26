# 시험 물량 참고 모델 점검 (R119)

시장 추가 모델의 시험 물량은 참고 모델의 26F(S/S 품목은 26S) 판매로 계산합니다. 참고 모델의 핏이 시험 모델과 다른 묶음을 전 품목 64개에서 찾았습니다. 이 문서의 값은 점검용이고, DJ Sportive 중국만 이번에 바꿨고(표의 DJ Sportive는 바꾼 뒤 값) 다른 묶음은 고치지 않았습니다.

## 읽는 법

- `match_score`는 참고 모델이 시험 모델과 얼마나 같은지 매긴 점수입니다. 핏(칸)이 같으면 1점(용품 일부는 핏 대신 FABRIC_BLEND 칸을 봅니다), 기장 같은 사양이 같으면 사양마다 2점입니다. 그래서 핏이 달라도 사양이 맞으면 2점이나 4점이 됩니다. 이 표는 점수가 낮은 순서로, 같은 점수 안에서는 지금 시험 물량이 큰 순서로 놓았습니다.
- 다시 계산한 값의 산식은 지금 산식과 같습니다. 의류는 지역 판매 ÷ 판매 주수 × 리드타임 12주이고, 용품은 품목별 리드타임 주수를 씁니다.
- 핏이 같은 모델은 지금 규칙의 후보 조건(같은 라이프스타일, Street는 성별까지 같음, 입고 300pcs 이상) 안에서 찾았습니다. 여러 개면 지금 규칙의 정렬 순서(두 지역 판매, 평균 이상 판매율, 판매량)로 첫 모델을 썼습니다. 기장과 성별은 다를 수 있습니다.
- "없음"은 그 지역에서 판매된 같은 핏 모델이 후보 조건 안에 없다는 뜻입니다. 0pcs로 바꾸라는 뜻이 아닙니다.
- 지금 값 0pcs는 R118에서 메모에 맞춰 0으로 둔 칸입니다.

## 요약

- 시장 추가 묶음은 전 품목에 158개입니다. 이 가운데 97개는 한 지역 이상에서 참고 모델의 핏(칸)이 시험 모델과 다릅니다.
- `match_score`가 0인 묶음은 45개이고, 핏이 같은 모델로 다시 계산할 수 있는 묶음은 0개입니다. 지금 규칙은 핏이 같은 후보가 있으면 1점을 주기 때문에, 0점 묶음에는 같은 핏 후보가 없습니다. WP Oldmoney, WP Street, DJ Oldmoney가 여기에 해당합니다. ETC Oldmoney만 핏(칸) 라벨이 비어 있어(TBA) 비교하지 못했습니다.
- 참고 모델의 핏이 다른데 핏이 같은 모델로 다시 계산할 수 있는 묶음은 모두 2점 이상이고, 14개입니다. 사양 1개 일치(2점)가 핏 일치(1점)보다 앞서서 생긴 결과입니다.
- 같은 핏으로 바꾸면 물량이 늘 묶음도 있습니다. TS_28S Sportive는 한국 8,382pcs가 130,932pcs로, 중국 3,531pcs가 236,964pcs로 커집니다. 핏만 맞추는 규칙을 전 품목에 그대로 쓰면 안 됩니다.

## 1. 핏이 같은 모델로 다시 계산할 수 있는 묶음 14개

| match_score | 품목 | 라이프스타일 | 시험 핏(칸) · 모델 수 | 지금 시험 물량 | 지금 참고 모델 · 핏(칸) | 핏(칸)이 같은 모델로 계산한 값 |
|---|---|---|---|---|---|---|
| 2 | MT | Sportive | Comfortable · 3개 | 한국 9,000pcs (3,000pcs × 모델 수)<br>중국 32,988pcs (10,996pcs × 모델 수) | 한국 베이직 스몰로고 맨투맨(3AMTB0164) · Semi Over<br>중국 베이직 스몰로고 맨투맨(3AMTB0164) · Semi Over | 한국 993pcs (331pcs × 3) — 여성 베이직 스포티브 플리스 반집업 맨투맨(3FMTB0266), 판매 359pcs ÷ 13주. 다른 같은 핏 모델: 3FMTV0164 570pcs<br>중국 972pcs (324pcs × 3) — 여성 베이직 스포티브 플리스 반집업 맨투맨(3FMTB0266), 판매 351pcs ÷ 13주 |
| 2 | DJ | Wellness | Comfortable · 3개 | 한국 198pcs (66pcs × 모델 수)<br>중국 14,754pcs (4,918pcs × 모델 수) | 한국 여성 저지믹스 슬림핏 구스 경량패딩(3FDJB7066) · Slim<br>중국 여성 웰니스 후드 구스 숏패딩(3FDJB6266) · Semi Over | 한국 없음<br>중국 12,078pcs (4,026pcs × 3) — 여성 스웨터 믹스 구스 중량패딩(3FDJB7166), 판매 2,684pcs ÷ 8주 |
| 2 | TS | Wellness | Comfortable · 3개 | 한국 1,974pcs (658pcs × 모델 수)<br>중국 6,825pcs (2,275pcs × 모델 수) | 한국 여성 베이직 스몰로고 슬림핏 반팔 티셔츠(3FTSB0164) · Slim<br>중국 여성 베이직 스몰로고 슬림핏 반팔 티셔츠(3FTSB0164) · Slim | 한국 없음<br>중국 1,095pcs (365pcs × 3) — 여성 베이직 스몰로고 컴포터블 크롭 반팔 티셔츠(3FTSB0264), 판매 700pcs ÷ 23주 |
| 2 | PT | Sportive | Semi Wide · 3개 | 한국 2,124pcs (708pcs × 모델 수)<br>중국 5,292pcs (1,764pcs × 모델 수) | 한국 베이직 기모 와이드 커브트랙 팬츠(3APTB0466) · Wide<br>중국 베이직 기모 와이드 커브트랙 팬츠(3APTB0466) · Wide | 한국 1,440pcs (480pcs × 3) — 여성 바시티 골지 세미와이드 팬츠(3FPTV0164), 판매 600pcs ÷ 15주<br>중국 387pcs (129pcs × 3) — 여성 바시티 골지 세미와이드 팬츠(3FPTV0164), 판매 193pcs ÷ 18주. 다른 같은 핏 모델: 3APTB1266 6,612pcs, 3APTB1166 1,647pcs |
| 2 | SP_28S | Street(UNISEX) | Loose · 1개 | 한국 202pcs (202pcs × 모델 수)<br>중국 2,427pcs (2,427pcs × 모델 수) | 한국 베이직 빈티지 데미지 워싱 5부 반바지(3ASPB0963) · Comfortable<br>중국 베이직 메가로고 6부 반바지(3ASPB1063) · Loose | 한국 1,341pcs (1,341pcs × 1) — 베이직 메가로고 6부 반바지(3ASPB1063), 판매 2,906pcs ÷ 26주. 다른 같은 핏 모델: 3ASPB0763 482pcs<br>중국 이미 같은 핏 |
| 2 | SM_28S | Wellness | Loose · 3개 | 한국 567pcs (189pcs × 모델 수)<br>중국 2,193pcs (731pcs × 모델 수) | 한국 여성 스포티브 스트링 초경량 3부 반바지(3FSMB0663) · Comfortable<br>중국 여성 스포티브 스트링 초경량 3부 반바지(3FSMB0663) · Comfortable | 한국 648pcs (216pcs × 3) — 여성 고프코어 글로시 셔링 4부 반바지(3FSMB0363), 판매 433pcs ÷ 24주. 다른 같은 핏 모델: 3FSMV0263 528pcs<br>중국 3,639pcs (1,213pcs × 3) — 여성 고프코어 글로시 셔링 4부 반바지(3FSMB0363), 판매 2,122pcs ÷ 21주. 다른 같은 핏 모델: 3FSMV0263 1,944pcs, 3FSMB0163 6,786pcs |
| 2 | TR_28S | Sportive | Comfortable · 1개 | 한국 850pcs (850pcs × 모델 수)<br>중국 589pcs (589pcs × 모델 수) | 한국 베이직 스몰로고 오버핏 후드집업(3ATRB0161) · Over<br>중국 베이직 스몰로고 오버핏 후드집업(3ATRB0161) · Over | 한국 216pcs (216pcs × 1) — 여성 컬러배색 스포티브 트랙탑(3FTRV1161), 판매 539pcs ÷ 30주<br>중국 1,027pcs (1,027pcs × 1) — 여성 컬러배색 스포티브 트랙탑(3FTRV1161), 판매 2,482pcs ÷ 29주 |
| 3 | TS_28S | Wellness | Comfortable · 3개 | 한국 14,460pcs (4,820pcs × 모델 수)<br>중국 1,113pcs (371pcs × 모델 수) | 한국 여성 베이직 스몰로고 링거 티셔츠(3FTSB0263) · Slim<br>중국 여성 베이직 스몰레터 컴포터블핏 반팔 티셔츠(3FTSB0163) · Comfortable | 한국 3,606pcs (1,202pcs × 3) — 여성 베이직 크롭 컴포터블핏 반팔티셔츠(3FTSB1263), 판매 2,504pcs ÷ 25주. 다른 같은 핏 모델: 3FTSB8463 2,565pcs<br>중국 이미 같은 핏 |
| 3 | SWT_28S | Oldmoney | Comfortable · 3개 | 한국 231pcs (77pcs × 모델 수)<br>중국 2,262pcs (754pcs × 모델 수) | 한국 바시티 턱조직 오픈카라 반팔니트(3AKPV0163) · Over<br>중국 여성 바시티 조직믹스 크루넥 반팔니트(3FKPV1063) · Comfortable | 한국 864pcs (288pcs × 3) — 여성 바시티 케이블 오픈카라 반팔니트(3FKPV1163), 판매 601pcs ÷ 25주<br>중국 이미 같은 핏 |
| 3 | SWT | Sportive | Comfortable · 1개 | 한국 120pcs (120pcs × 모델 수)<br>중국 301pcs (301pcs × 모델 수) | 한국 베이직 스몰 레터링 반집업 스웨터 풀오버(3AKPB0164) · Semi Over<br>중국 여성 바시티 라글란 컬러배색 후드집업 가디건(3FKCV0164) · Comfortable | 한국 573pcs (573pcs × 1) — 여성 바시티 레터링 후드 스웨터 풀오버(3FKPV0164), 판매 716pcs ÷ 15주<br>중국 이미 같은 핏 |
| 4 | TS_28S | Sportive | Comfortable · 3개 | 한국 8,382pcs (2,794pcs × 모델 수)<br>중국 3,531pcs (1,177pcs × 모델 수) | 한국 스포티브 컬시브 등판 레터 반팔 티셔츠(3ATSV0163) · Semi Over<br>중국 스포티브 컬시브 등판 레터 반팔 티셔츠(3ATSV0163) · Semi Over | 한국 130,932pcs (43,644pcs × 3) — 베이직 컴포터블핏 반팔 티셔츠(3ATSB0163), 판매 116,384pcs ÷ 32주<br>중국 236,964pcs (78,988pcs × 3) — 베이직 컴포터블핏 반팔 티셔츠(3ATSB0163), 판매 217,217pcs ÷ 33주 |
| 4 | SWT | Oldmoney | Comfortable · 3개 | 한국 1,329pcs (443pcs × 모델 수)<br>중국 648pcs (216pcs × 모델 수) | 한국 클래식 모노그램 톤톤 가디건(3AKCM0164) · Over<br>중국 베이직 스몰로고 스웨터 풀오버(3AKPB0264) · Semi Over | 한국 1,638pcs (546pcs × 3) — 여성 클래식 모노그램 톤톤 부클 집업 가디건(3FKCM0264), 판매 773pcs ÷ 17주<br>중국 8,661pcs (2,887pcs × 3) — 여성 클래식 모노그램 톤톤 부클 집업 가디건(3FKCM0264), 판매 4,571pcs ÷ 19주. 다른 같은 핏 모델: 3FKPM0164 2,382pcs |
| 4 | WJ | Outdoor | Comfortable · 3개 | 한국 402pcs (134pcs × 모델 수)<br>중국 618pcs (206pcs × 모델 수) | 한국 고프코어 3L 사선 지퍼 바람막이(3AWJB7064) · Semi Over<br>중국 고프코어 3L 사선 지퍼 바람막이(3AWJB7064) · Semi Over | 한국 411pcs (137pcs × 3) — 여성 고프코어 사선 지퍼 3L 바람막이(3FWJB1064), 판매 194pcs ÷ 17주. 다른 같은 핏 모델: 3FWJB7064 309pcs<br>중국 339pcs (113pcs × 3) — 여성 고프코어 사선 지퍼 3L 바람막이(3FWJB1064), 판매 160pcs ÷ 17주. 다른 같은 핏 모델: 3FWJB1066 594pcs |
| 4 | WJ_28S | Outdoor | Comfortable · 3개 | 한국 60pcs (20pcs × 모델 수)<br>중국 348pcs (116pcs × 모델 수) | 한국 고어 윈드스토퍼 2L 바람막이(3AWJB9161) · Over<br>중국 고어 윈드스토퍼 2L 바람막이(3AWJB9161) · Over | 한국 54pcs (18pcs × 3) — 고프코어 패딩 바람막이(3AWJB0961), 판매 51pcs ÷ 34주<br>중국 102pcs (34pcs × 3) — 고프코어 패딩 바람막이(3AWJB0961), 판매 94pcs ÷ 33주. 다른 같은 핏 모델: 3AWJB0863 9,105pcs, 3AWJB1163 2,628pcs |

## 2. `match_score` 0인 묶음 45개

| match_score | 품목 | 라이프스타일 | 시험 핏(칸) · 모델 수 | 지금 시험 물량 | 지금 참고 모델 · 핏(칸) | 핏(칸)이 같은 모델로 계산한 값 |
|---|---|---|---|---|---|---|
| 0 | MT | Street(UNISEX) | Comfortable · 2개 | 한국 2,724pcs (1,362pcs × 모델 수)<br>중국 22,650pcs (11,325pcs × 모델 수) | 한국 모노그램 빈티지 빅럭스 맨투맨(3AMTM0564) · Over<br>중국 모노그램 빈티지 빅럭스 맨투맨(3AMTM0564) · Over | 한국 없음<br>중국 없음 |
| 0 | SM_28S | Sportive | Loose · 2개 | 한국 2,240pcs (1,120pcs × 모델 수)<br>중국 15,398pcs (7,699pcs × 모델 수) | 한국 베이직 스몰로고 코튼터치 우븐 5부 반바지(3ASMB0263) · Comfortable<br>중국 베이직 스몰로고 코튼터치 우븐 5부 반바지(3ASMB0263) · Comfortable | 한국 없음<br>중국 없음 |
| 0 | WP | Street(WOMEN'S) | Straight · 2개 | 한국 1,658pcs (829pcs × 모델 수)<br>중국 8,074pcs (4,037pcs × 모델 수) | 한국 여성 코튼터치 스트링 커브드 와이드 팬츠(3FWPV0164) · Curved Wide<br>중국 여성 코튼터치 스트링 커브드 와이드 팬츠(3FWPV0164) · Curved Wide | 한국 없음<br>중국 없음 |
| 0 | DV | Street(UNISEX) | Comfortable · 1개 | 한국 계산 안 됨<br>중국 7,021pcs (7,021pcs × 모델 수) | 한국 참고 모델 없음<br>중국 메가로고 패딩조끼(3ADVB1066) · Semi Over | 한국 없음<br>중국 없음 |
| 0 | WP | Street(UNISEX) | Straight · 2개 | 한국 2,032pcs (1,016pcs × 모델 수)<br>중국 6,866pcs (3,433pcs × 모델 수) | 한국 베이직 코튼터치 기모 카고 와이드 팬츠(3AWPB0866) · Wide<br>중국 베이직 코튼터치 기모 카고 와이드 팬츠(3AWPB0866) · Wide | 한국 없음<br>중국 없음 |
| 0 | DP | Oldmoney | Straight · 3개 | 한국 528pcs (176pcs × 모델 수)<br>중국 6,072pcs (2,024pcs × 모델 수) | 한국 여성 바시티 커브드 와이드 데님팬츠(3FDPV0164) · Curved Wide<br>중국 여성 바시티 커브드 와이드 데님팬츠(3FDPV0164) · Curved Wide | 한국 없음<br>중국 없음 |
| 0 | WJ_28S | Sportive | Semi Over · 2개 | 한국 952pcs (476pcs × 모델 수)<br>중국 5,522pcs (2,761pcs × 모델 수) | 한국 스포티브 컬시브 로고 블러킹 바람막이(3AWJV0363) · Over<br>중국 클래식 모노그램 엠보 자가드 스포티브 블러킹 바람막이(3AWJM0763) · Over | 한국 없음<br>중국 없음 |
| 0 | JP_28S | Sportive | Comfortable · 2개 | 한국 1,312pcs (656pcs × 모델 수)<br>중국 5,356pcs (2,678pcs × 모델 수) | 한국 나일론 앞 컬시브 바시티자켓(홑겹)(3AJPV0161) · Mega Over<br>중국 나일론 앞 컬시브 바시티자켓(홑겹)(3AJPV0161) · Mega Over | 한국 없음<br>중국 없음 |
| 0 | DJ | Street(UNISEX) | Comfortable · 1개 | 한국 288pcs (288pcs × 모델 수)<br>중국 4,753pcs (4,753pcs × 모델 수) | 한국 메가로고 립스탑 숏패딩(3ADJB3166) · Over<br>중국 메가로고 립스탑 숏패딩(3ADJB3166) · Over | 한국 없음<br>중국 없음 |
| 0 | DP | Street(WOMEN'S) | Straight · 3개 | 한국 588pcs (196pcs × 모델 수)<br>중국 4,518pcs (1,506pcs × 모델 수) | 한국 여성 바시티 빈티지 카고 메가 와이드 데님팬츠(3FDPV0264) · Mega Wide<br>중국 여성 바시티 빈티지 카고 메가 와이드 데님팬츠(3FDPV0264) · Mega Wide | 한국 없음<br>중국 없음 |
| 0 | DV | Sportive | Comfortable · 1개 | 한국 1,001pcs (1,001pcs × 모델 수)<br>중국 4,266pcs (4,266pcs × 모델 수) | 한국 베이직 후드 패딩조끼(3ADVB2066) · Semi Over<br>중국 베이직 후드 패딩조끼(3ADVB2066) · Semi Over | 한국 없음<br>중국 없음 |
| 0 | WS_28S | Street(UNISEX) | Comfortable · 2개 | 한국 472pcs (236pcs × 모델 수)<br>중국 3,982pcs (1,991pcs × 모델 수) | 한국 베이직 코튼 플란넬 체크셔츠(3AWSB1061) · Over<br>중국 베이직 코튼 플란넬 체크셔츠(3AWSB1061) · Over | 한국 없음<br>중국 없음 |
| 0 | TO_28S | Street(UNISEX) | Slim · 1개 | 한국 1,553pcs (1,553pcs × 모델 수)<br>중국 3,915pcs (3,915pcs × 모델 수) | 한국 베이직 스트릿 로고 나시 티셔츠(3ATOB0263) · Over<br>중국 베이직 스트릿 로고 나시 티셔츠(3ATOB0263) · Over | 한국 없음<br>중국 없음 |
| 0 | HD | Wellness | Semi Over · 3개 | 한국 3,081pcs (1,027pcs × 모델 수)<br>중국 2,397pcs (799pcs × 모델 수) | 한국 여성 베이직 스포티브 골지 헨리넥 후드티(3FHDB0364) · Slim<br>중국 여성 베이직 스포티브 골지 헨리넥 후드티(3FHDB0364) · Slim | 한국 없음<br>중국 없음 |
| 0 | WP | Wellness | Straight · 3개 | 한국 531pcs (177pcs × 모델 수)<br>중국 3,036pcs (1,012pcs × 모델 수) | 한국 여성 고프코어 셔링 카고 와이드 플레어 팬츠(3FWPB0264) · Feminine Wide<br>중국 여성 고프코어 셔링 카고 와이드 플레어 팬츠(3FWPB0264) · Feminine Wide | 한국 없음<br>중국 없음 |
| 0 | WS | Street(UNISEX) | Comfortable · 1개 | 한국 486pcs (486pcs × 모델 수)<br>중국 2,914pcs (2,914pcs × 모델 수) | 한국 백레터링 코튼 플란넬 체크셔츠(3AWSB0364) · Over<br>중국 백레터링 코튼 플란넬 체크셔츠(3AWSB0364) · Over | 한국 없음<br>중국 없음 |
| 0 | TR | Street(UNISEX) | Comfortable · 1개 | 한국 528pcs (528pcs × 모델 수)<br>중국 2,641pcs (2,641pcs × 모델 수) | 한국 바시티 빈티지 뉴 빅 레터링 후드집업(3ATRV0164) · Over<br>중국 모노그램 빈티지 빅럭스 후드집업(3ATRM0264) · Over | 한국 없음<br>중국 없음 |
| 0 | ETC | Oldmoney | TBA · 1개 | 한국 2,404pcs (2,404pcs × 모델 수)<br>중국 계산 안 됨 | 한국 미야옹 캣 키링(3AETMC16N) · TBA<br>중국 참고 모델 없음 | 한국 핏 라벨이 비어 비교 불가<br>중국 핏 라벨이 비어 비교 불가 |
| 0 | JP_28S | Oldmoney | Comfortable · 3개 | 한국 372pcs (124pcs × 모델 수)<br>중국 2,358pcs (786pcs × 모델 수) | 한국 클래식 모노그램 후드 저지JQD 자켓(홑겹)(3AJPM0361) · Over<br>중국 클래식 모노그램 후드 저지JQD 자켓(홑겹)(3AJPM0361) · Over | 한국 없음<br>중국 없음 |
| 0 | WP | Oldmoney | Straight · 3개 | 한국 2,289pcs (763pcs × 모델 수)<br>중국 0pcs | 한국 베이직 코듀로이 본딩 기모 커브드 와이드 팬츠(3AWPB4166) · Curved Wide<br>중국 베이직 코듀로이 본딩 기모 커브드 와이드 팬츠(3AWPB4166) · Curved Wide | 한국 없음<br>중국 없음 |
| 0 | SP_28S | Street(WOMEN'S) | Loose · 1개 | 한국 계산 안 됨<br>중국 2,106pcs (2,106pcs × 모델 수) | 한국 참고 모델 없음<br>중국 여성 베이직 데미지 워싱 돌핀 팬츠(3FSPB0663) · Dolphin | 한국 없음<br>중국 없음 |
| 0 | SWT | Street(UNISEX) | Comfortable · 1개 | 한국 계산 안 됨<br>중국 1,830pcs (1,830pcs × 모델 수) | 한국 참고 모델 없음<br>중국 메가그램 스웨터 풀오버(3AKPG0164) · Over | 한국 없음<br>중국 없음 |
| 0 | JP | Street(UNISEX) | Comfortable · 1개 | 한국 계산 안 됨<br>중국 1,604pcs (1,604pcs × 모델 수) | 한국 참고 모델 없음<br>중국 스트릿 빈티지 기모형 코치자켓(3AJPB0866) · Over | 한국 없음<br>중국 없음 |
| 0 | PQ_28S | Street(UNISEX) | Semi Over · 1개 | 한국 계산 안 됨<br>중국 1,441pcs (1,441pcs × 모델 수) | 한국 참고 모델 없음<br>중국 클래식 모노그램 빅럭스 카라 티셔츠(3APQM0363) · Comfortable | 한국 없음<br>중국 없음 |
| 0 | DR | Oldmoney | Comfortable · 1개 | 한국 계산 안 됨<br>중국 976pcs (976pcs × 모델 수) | 한국 참고 모델 없음<br>중국 다이아 컬러 모노그램 자카드 데님셔츠(3ADRM1164) · Over | 한국 없음<br>중국 없음 |
| 0 | TR | Street(WOMEN'S) | Semi Over · 2개 | 한국 606pcs (303pcs × 모델 수)<br>중국 964pcs (482pcs × 모델 수) | 한국 여성 페이크 퍼 트리밍 후드 집업(3FTRB0366) · Slim<br>중국 여성 페이크 퍼 트리밍 후드 집업(3FTRB0366) · Slim | 한국 없음<br>중국 없음 |
| 0 | PT_28S | Street(UNISEX) | Semi Wide · 1개 | 한국 211pcs (211pcs × 모델 수)<br>중국 775pcs (775pcs × 모델 수) | 한국 베이직 빈티지 스티치 쿠퍼스 와이드 팬츠(3APTB1561) · Wide<br>중국 베이직 빈티지 스티치 쿠퍼스 와이드 팬츠(3APTB1561) · Wide | 한국 없음<br>중국 없음 |
| 0 | DJ | Oldmoney | Comfortable · 3개 | 한국 654pcs (218pcs × 모델 수)<br>중국 435pcs (145pcs × 모델 수) | 한국 여성 코듀로이 크롭패딩(3FDJB7266) · Semi Over<br>중국 여성 코듀로이 크롭패딩(3FDJB7266) · Semi Over | 한국 없음<br>중국 없음 |
| 0 | SK | Wellness | A Line · 2개 | 한국 416pcs (208pcs × 모델 수)<br>중국 652pcs (326pcs × 모델 수) | 한국 여성 스포티브 레이스 테이프 벌룬 미니 스커트(3FSKV0164) · Balloon<br>중국 여성 스포티브 레이스 테이프 벌룬 미니 스커트(3FSKV0164) · Balloon | 한국 없음<br>중국 없음 |
| 0 | TO_28S | Wellness | Comfortable · 1개 | 한국 626pcs (626pcs × 모델 수)<br>중국 166pcs (166pcs × 모델 수) | 한국 여성 홀터넥 나시 티셔츠(3FTOB6063) · Slim<br>중국 여성 홀터넥 나시 티셔츠(3FTOB6063) · Slim | 한국 없음<br>중국 없음 |
| 0 | HD_28S | Street(UNISEX) | Comfortable · 1개 | 한국 300pcs (300pcs × 모델 수)<br>중국 614pcs (614pcs × 모델 수) | 한국 엠트릿 등판 레터 후드티(3AHDB0361) · Mega Over<br>중국 엠트릿 등판 레터 후드티(3AHDB0361) · Mega Over | 한국 없음<br>중국 없음 |
| 0 | WS_28S | Oldmoney | Semi Over · 1개 | 한국 계산 안 됨<br>중국 605pcs (605pcs × 모델 수) | 한국 참고 모델 없음<br>중국 모노그램 톤톤 JQD 스트링 반팔 셔츠(3AWSM0263) · Over | 한국 없음<br>중국 없음 |
| 0 | HD_28S | Sportive | Comfortable · 1개 | 한국 572pcs (572pcs × 모델 수)<br>중국 518pcs (518pcs × 모델 수) | 한국 베이직 스몰로고 오버핏 후드티(3AHDB0161) · Over<br>중국 베이직 스몰로고 오버핏 후드티(3AHDB0161) · Over | 한국 없음<br>중국 없음 |
| 0 | DR | Street(WOMEN'S) | Comfortable · 1개 | 한국 계산 안 됨<br>중국 566pcs (566pcs × 모델 수) | 한국 참고 모델 없음<br>중국 여성 메가그램 핫픽스 크롭 데님셔츠(3FDRG2264) · Over | 한국 없음<br>중국 없음 |
| 0 | DR_28S | Oldmoney | Semi Over · 1개 | 한국 303pcs (303pcs × 모델 수)<br>중국 524pcs (524pcs × 모델 수) | 한국 베이직 스몰로고 썸머 텐셀 반팔 데님셔츠(3ADRB1063) · Over<br>중국 베이직 스몰로고 썸머 텐셀 반팔 데님셔츠(3ADRB1063) · Over | 한국 없음<br>중국 없음 |
| 0 | PT | Street(UNISEX) | Semi Wide · 1개 | 한국 257pcs (257pcs × 모델 수)<br>중국 510pcs (510pcs × 모델 수) | 한국 바시티 빈티지 레터링 와이드 팬츠(3APTV0264) · Wide<br>중국 바시티 빈티지 레터링 와이드 팬츠(3APTV0264) · Wide | 한국 없음<br>중국 없음 |
| 0 | SOX | Wellness | Crew · 1개 | 한국 263pcs (263pcs × 모델 수)<br>중국 428pcs (428pcs × 모델 수) | 한국 스포티브 루즈핏 하이삭스(3ASOHB26N) · High<br>중국 스포티브 루즈핏 하이삭스(3ASOHB26N) · High | 한국 없음<br>중국 없음 |
| 0 | DP_28S | Oldmoney | Straight · 1개 | 한국 192pcs (192pcs × 모델 수)<br>중국 360pcs (360pcs × 모델 수) | 한국 여성 베이직 스몰로고 썸머 텐셀 와이드 데님팬츠(3FDPB0963) · Wide<br>중국 여성 베이직 스몰로고 썸머 텐셀 와이드 데님팬츠(3FDPB0963) · Wide | 한국 없음<br>중국 없음 |
| 0 | JP | Street(WOMEN'S) | Comfortable · 1개 | 한국 256pcs (256pcs × 모델 수)<br>중국 335pcs (335pcs × 모델 수) | 한국 여성 페이크 퍼 후드 봄버자켓(3FJPB0566) · Over<br>중국 여성 페이크 퍼 후드 봄버자켓(3FJPB0566) · Over | 한국 없음<br>중국 없음 |
| 0 | WS | Oldmoney | Comfortable · 1개 | 한국 251pcs (251pcs × 모델 수)<br>중국 232pcs (232pcs × 모델 수) | 한국 베이직 스몰로고 코듀로이 셔츠(3AWSB0266) · Over<br>중국 베이직 스몰로고 코듀로이 셔츠(3AWSB0266) · Over | 한국 없음<br>중국 없음 |
| 0 | HD_28S | Wellness | Semi Over · 1개 | 한국 166pcs (166pcs × 모델 수)<br>중국 206pcs (206pcs × 모델 수) | 한국 여성 베이직 슬림핏 와플 후드티(3FHDB1261) · Slim<br>중국 여성 베이직 슬림핏 와플 후드티(3FHDB1261) · Slim | 한국 없음<br>중국 없음 |
| 0 | MT | Street(WOMEN'S) | Semi Over · 1개 | 한국 계산 안 됨<br>중국 123pcs (123pcs × 모델 수) | 한국 참고 모델 없음<br>중국 여성 바시티 스포티브 글리터 그래픽 오프숄더 맨투맨(3FMTV0864) · Over | 한국 없음<br>중국 없음 |
| 0 | JP_28S | Street(WOMEN'S) | Over · 1개 | 한국 121pcs (121pcs × 모델 수)<br>중국 계산 안 됨 | 한국 여성 나일론 크롭 봄버자켓(3FJPB0361) · Mega Over<br>중국 참고 모델 없음 | 한국 없음<br>중국 없음 |
| 0 | SOX | Sportive | Knee · 1개 | 한국 115pcs (115pcs × 모델 수)<br>중국 계산 안 됨 | 한국 기능성 헤리티지 크루 삭스(3ASOCV16N) · Crew<br>중국 참고 모델 없음 | 한국 없음<br>중국 없음 |
| 0 | OP_28S | Street(WOMEN'S) | Comfortable · 1개 | 한국 계산 안 됨<br>중국 114pcs (114pcs × 모델 수) | 한국 참고 모델 없음<br>중국 여성 바시티 빈티지 원피스(3FOPV0763) · Over | 한국 없음<br>중국 없음 |

## 3. 점수는 1점 이상이지만 참고 모델의 핏이 다르고, 같은 핏 모델도 없는 묶음 39개

| match_score | 품목 | 라이프스타일 | 시험 핏(칸) · 모델 수 | 지금 시험 물량 | 지금 참고 모델 · 핏(칸) | 핏(칸)이 같은 모델로 계산한 값 |
|---|---|---|---|---|---|---|
| 1 | TS | Oldmoney | Comfortable · 3개 | 한국 계산 안 됨<br>중국 13,863pcs (4,621pcs × 모델 수) | 한국 참고 모델 없음<br>중국 다이아 모노그램 톤톤 자카드 세미 오버핏 반팔 티셔츠(3ATSM0164) · Semi Over | 한국 없음<br>중국 없음 |
| 1 | DV | Outdoor | Comfortable · 2개 | 한국 1,090pcs (545pcs × 모델 수)<br>중국 9,480pcs (4,740pcs × 모델 수) | 한국 커브 패딩조끼(3ADVB2166) · Semi Over<br>중국 고프코어 경량 패딩조끼(3ADVB0166) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 1 | DJ | Sportive | Comfortable · 3개 | 한국 9,237pcs (3,079pcs × 모델 수)<br>중국 1,743pcs (581pcs × 모델 수) | 한국 베이직 커브패딩(3ADJB2266) · Semi Over<br>중국 여성 클래식 모노그램 톤톤 JQD 구스 크롭패딩(3FDJM7166) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 1 | JP | Oldmoney | Comfortable · 3개 | 한국 627pcs (209pcs × 모델 수)<br>중국 1,596pcs (532pcs × 모델 수) | 한국 빈티지 페이크 레더자켓(3AJPB0664) · Over<br>중국 여성 클래식 모노그램 크롭 저지 JQD 자켓(홑겹)(3FJPM0164) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 2 | TS_28S | Street(UNISEX) | Comfortable · 3개 | 한국 15,558pcs (5,186pcs × 모델 수)<br>중국 75,006pcs (25,002pcs × 모델 수) | 한국 베이직 스트릿 컬러레터 오버핏 반팔 티셔츠(3ATSB1563) · Over<br>중국 베이직 스트릿 컬러레터 오버핏 반팔 티셔츠(3ATSB1563) · Over | 한국 없음<br>중국 없음 |
| 2 | WJ_28S | Wellness | Semi Over · 3개 | 한국 4,065pcs (1,355pcs × 모델 수)<br>중국 22,998pcs (7,666pcs × 모델 수) | 한국 스포티브 초경량 러닝 바람막이(3AWJV7063) · Comfortable<br>중국 스포티브 초경량 러닝 바람막이(3AWJV7063) · Comfortable | 한국 없음<br>중국 없음 |
| 2 | PQ_28S | Wellness | Semi Over · 2개 | 한국 1,860pcs (930pcs × 모델 수)<br>중국 8,084pcs (4,042pcs × 모델 수) | 한국 여성 베이직 오픈카라 슬림핏 카라 티셔츠(3FPQB0663) · Slim<br>중국 여성 베이직 오픈카라 슬림핏 카라 티셔츠(3FPQB0663) · Slim | 한국 없음<br>중국 없음 |
| 2 | TS_28S | Street(WOMEN'S) | Semi Over · 3개 | 한국 2,283pcs (761pcs × 모델 수)<br>중국 5,775pcs (1,925pcs × 모델 수) | 한국 여성 스트릿 그래픽 오프숄더 티셔츠(3FTSB6763) · Over<br>중국 여성 스트릿 그래픽 오프숄더 티셔츠(3FTSB6763) · Over | 한국 없음<br>중국 없음 |
| 2 | TO_28S | Sportive | Comfortable · 1개 | 한국 2,157pcs (2,157pcs × 모델 수)<br>중국 5,076pcs (5,076pcs × 모델 수) | 한국 베이직 스몰로고 나시 티셔츠(3ATOB0163) · Over<br>중국 베이직 스몰로고 나시 티셔츠(3ATOB0163) · Over | 한국 없음<br>중국 없음 |
| 2 | OP_28S | Sportive | Semi Over · 2개 | 한국 1,296pcs (648pcs × 모델 수)<br>중국 3,778pcs (1,889pcs × 모델 수) | 한국 여성 베이직 롱 원피스(3FOPB0163) · Over<br>중국 여성 바시티 우븐 원피스(3FOPV0463) · Comfortable | 한국 없음<br>중국 없음 |
| 2 | TS | Street(UNISEX) | Comfortable · 3개 | 한국 720pcs (240pcs × 모델 수)<br>중국 2,967pcs (989pcs × 모델 수) | 한국 베이직 스트릿 헤비웨이트 레이어드 긴팔 티셔츠(3ATSB1364) · Over<br>중국 베이직 스트릿 헤비웨이트 레이어드 긴팔 티셔츠(3ATSB1364) · Over | 한국 없음<br>중국 없음 |
| 2 | TR_28S | Wellness | Semi Over · 3개 | 한국 804pcs (268pcs × 모델 수)<br>중국 2,619pcs (873pcs × 모델 수) | 한국 여성 스포티브 슬림핏 골지 후드집업(3FTRV1261) · Slim<br>중국 여성 베이직 슬림핏 스텐드넥 집업(3FTRB1261) · Slim | 한국 없음<br>중국 없음 |
| 2 | WJ | Wellness | Semi Over · 3개 | 한국 192pcs (64pcs × 모델 수)<br>중국 2,103pcs (701pcs × 모델 수) | 한국 여성 에슬레저 슬림핏 바람막이(3FWJB7164) · Slim<br>중국 웰니스 기모 후드 바람막이(3AWJB7266) · Comfortable | 한국 없음<br>중국 없음 |
| 2 | OP_28S | Oldmoney | Comfortable · 2개 | 한국 792pcs (396pcs × 모델 수)<br>중국 1,682pcs (841pcs × 모델 수) | 한국 여성 클래식 모노그램 톤톤 자카드 카라 원피스(3FOPM0163) · Slim<br>중국 여성 다이아 모노그램 톤톤 자카드 크루넥 원피스(3FOPM0363) · Slim | 한국 없음<br>중국 없음 |
| 2 | PT_28S | Sportive | Semi Wide · 3개 | 한국 1,380pcs (460pcs × 모델 수)<br>중국 1,224pcs (408pcs × 모델 수) | 한국 베이직 스몰로고 쿨링 와이드 트랙 팬츠(3APTB0563) · Wide<br>중국 베이직 스몰로고 쿨링 와이드 트랙 팬츠(3APTB0563) · Wide | 한국 없음<br>중국 없음 |
| 2 | DJ | Street(WOMEN'S) | Semi Over · 1개 | 한국 90pcs (90pcs × 모델 수)<br>중국 986pcs (986pcs × 모델 수) | 한국 여성 빈티지 크롭패딩(3FDJB3866) · Over<br>중국 여성 빈티지 크롭패딩(3FDJB3866) · Over | 한국 없음<br>중국 없음 |
| 2 | SWT_28S | Wellness | Semi Over · 3개 | 한국 237pcs (79pcs × 모델 수)<br>중국 822pcs (274pcs × 모델 수) | 한국 여성 베이직 후드집업 가디건(3FKCB0261) · Slim<br>중국 여성 베이직 후드집업 가디건(3FKCB0261) · Slim | 한국 없음<br>중국 없음 |
| 2 | MT_28S | Wellness | Semi Over · 1개 | 한국 323pcs (323pcs × 모델 수)<br>중국 484pcs (484pcs × 모델 수) | 한국 여성 베이직 오프숄더 맨투맨(3FMTB1161) · Over<br>중국 여성 베이직 오프숄더 맨투맨(3FMTB1161) · Over | 한국 없음<br>중국 없음 |
| 2 | JP_28S | Street(UNISEX) | Comfortable · 1개 | 한국 46pcs (46pcs × 모델 수)<br>중국 360pcs (360pcs × 모델 수) | 한국 베이직 워싱 미드 워크자켓(홑겹)(3AJPB0661) · Over<br>중국 베이직 워싱 미드 워크자켓(홑겹)(3AJPB0661) · Over | 한국 없음<br>중국 없음 |
| 2 | SOX_28S | Outdoor | Crew · 1개 | 한국 계산 안 됨<br>중국 338pcs (338pcs × 모델 수) | 한국 참고 모델 없음<br>중국 아웃도어 하이 삭스(3ASOH036N) · High | 한국 없음<br>중국 없음 |
| 2 | FD | Street(UNISEX) | Semi Over · 1개 | 한국 계산 안 됨<br>중국 309pcs (309pcs × 모델 수) | 한국 참고 모델 없음<br>중국 리버시블 후리스 집업(3AFDB0466) · Over | 한국 없음<br>중국 없음 |
| 2 | SOX_28S | Street | Crew · 1개 | 한국 48pcs (48pcs × 모델 수)<br>중국 305pcs (305pcs × 모델 수) | 한국 컬러 스트라이프 하이삭스(3ASOH016N) · High<br>중국 컬러 스트라이프 하이삭스(3ASOH016N) · High | 한국 없음<br>중국 없음 |
| 2 | MT_28S | Street(WOMEN'S) | Semi Over · 1개 | 한국 계산 안 됨<br>중국 270pcs (270pcs × 모델 수) | 한국 참고 모델 없음<br>중국 여성 플라워 그래픽 맨투맨(3FMTF1061) · Over | 한국 없음<br>중국 없음 |
| 2 | SWT_28S | Street(UNISEX) | Comfortable · 1개 | 한국 계산 안 됨<br>중국 179pcs (179pcs × 모델 수) | 한국 참고 모델 없음<br>중국 메가그램 스웨터 풀오버(3AKPG0161) · Over | 한국 없음<br>중국 없음 |
| 2 | DK | Street(WOMEN'S) | Comfortable · 2개 | 한국 0pcs<br>중국 166pcs (83pcs × 모델 수) | 한국 여성 바시티 빈티지 후드자켓(3FDKV0264) · Semi Over<br>중국 여성 바시티 빈티지 후드자켓(3FDKV0264) · Semi Over | 한국 없음<br>중국 없음 |
| 2 | DK_28S | Street(UNISEX) | Comfortable · 1개 | 한국 31pcs (31pcs × 모델 수)<br>중국 134pcs (134pcs × 모델 수) | 한국 바시티 레터링 후드 데님 트러커 자켓(3ADKV0461) · Over<br>중국 바시티 레터링 후드 데님 트러커 자켓(3ADKV0461) · Over | 한국 없음<br>중국 없음 |
| 2 | JP_28S | Wellness | Over · 1개 | 한국 73pcs (73pcs × 모델 수)<br>중국 계산 안 됨 | 한국 여성 글로시 셔링 봄버자켓(홑겹)(3FJPB0461) · Mega Over<br>중국 참고 모델 없음 | 한국 없음<br>중국 없음 |
| 3 | JP | Sportive | Comfortable · 2개 | 한국 316pcs (158pcs × 모델 수)<br>중국 3,832pcs (1,916pcs × 모델 수) | 한국 여성 나일론 웰니스 크롭 자켓(3FJPB0464) · Comfortable<br>중국 시그니처 나일론 봄버자켓(홑겹)(3AJPV0164) · Over | 한국 이미 같은 핏<br>중국 없음 |
| 3 | SM_28S | Street(UNISEX) | Comfortable · 2개 | 한국 532pcs (266pcs × 모델 수)<br>중국 2,376pcs (1,188pcs × 모델 수) | 한국 워시드 코튼 핀턱 카고 버뮤다 반바지(3ASMB1163) · Bermuda<br>중국 고프코어 코튼터치 벨트 커브 5부 반바지(3ASMB2363) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 3 | TO_28S | Street(WOMEN'S) | Comfortable · 2개 | 한국 566pcs (283pcs × 모델 수)<br>중국 1,008pcs (504pcs × 모델 수) | 한국 여성 빈티지 슬림 골지 나시 티셔츠(3FTOV0363) · Slim<br>중국 여성 스트릿 로고 크롭 나시 티셔츠(3FTOB0363) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 3 | SWT_28S | Street(WOMEN'S) | Comfortable · 1개 | 한국 0pcs<br>중국 76pcs (76pcs × 모델 수) | 한국 여성 바시티 크로쉐 크롭 스웨터 풀오버(3FKPV0263) · Over<br>중국 여성 바시티 크로쉐 가디건(3FKCV0163) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 4 | TS | Sportive | Comfortable · 3개 | 한국 3,192pcs (1,064pcs × 모델 수)<br>중국 16,080pcs (5,360pcs × 모델 수) | 한국 베이직 스몰로고 세미오버핏 긴팔 티셔츠(3ATSB0264) · Semi Over<br>중국 베이직 스몰로고 세미오버핏 긴팔 티셔츠(3ATSB0264) · Semi Over | 한국 없음<br>중국 없음 |
| 4 | SWT | Wellness | Semi Over · 3개 | 한국 390pcs (130pcs × 모델 수)<br>중국 2,853pcs (951pcs × 모델 수) | 한국 여성 베이직 경량 크루넥 스웨터 풀오버(3FKPB1264) · Slim<br>중국 여성 베이직 경량 크루넥 스웨터 풀오버(3FKPB1264) · Slim | 한국 없음<br>중국 없음 |
| 4 | TR | Wellness | Semi Over · 3개 | 한국 2,385pcs (795pcs × 모델 수)<br>중국 1,053pcs (351pcs × 모델 수) | 한국 여성 바시티 스몰 컬시브 벨벳 트랙탑(3FTRV0166) · Comfortable<br>중국 여성 바시티 스몰 컬시브 벨벳 트랙탑(3FTRV0166) · Comfortable | 한국 없음<br>중국 없음 |
| 4 | TS | Street(WOMEN'S) | Comfortable · 3개 | 한국 1,377pcs (459pcs × 모델 수)<br>중국 1,155pcs (385pcs × 모델 수) | 한국 여성 레오파드 하트 레터링 슬림 세미 크롭 반팔 티셔츠(3FTSN0764) · Slim<br>중국 여성 레이어드 컴포터블핏 긴팔 티셔츠(3FTSB1164) · Comfortable | 한국 없음<br>중국 이미 같은 핏 |
| 4 | TR_28S | Street(UNISEX) | Comfortable · 1개 | 한국 193pcs (193pcs × 모델 수)<br>중국 765pcs (765pcs × 모델 수) | 한국 엠트릿 등판 레터 메가오버핏 후드집업(3ATRB0361) · Mega Over<br>중국 데님라이크 모노그램 빈티지 빅럭스 후드집업(3ATRM0261) · Over | 한국 없음<br>중국 없음 |
| 4 | MT | Wellness | Semi Over · 2개 | 한국 244pcs (122pcs × 모델 수)<br>중국 392pcs (196pcs × 모델 수) | 한국 여성 베이직 스포티브 컷아웃 숄더 맨투맨(3FMTB0464) · Loose<br>중국 여성 베이직 스포티브 컷아웃 숄더 맨투맨(3FMTB0464) · Loose | 한국 없음<br>중국 없음 |
| 4 | MT_28S | Sportive | Semi Over · 1개 | 한국 226pcs (226pcs × 모델 수)<br>중국 146pcs (146pcs × 모델 수) | 한국 여성 시그니처 오프숄더 맨투맨(3FMTV1861) · Over<br>중국 여성 시그니처 오프숄더 맨투맨(3FMTV1861) · Over | 한국 없음<br>중국 없음 |
| 5 | LNR | Street | Height · 1개 | 한국 931pcs (931pcs × 모델 수)<br>중국 13,938pcs (13,938pcs × 모델 수) | 한국 루키 라이너(3ASXS016N) · Semi Low<br>중국 커브 라이너 LT(3ASXL106N) · Height | 한국 없음<br>중국 이미 같은 핏 |

## 4. 참고 모델의 핏이 시험 모델과 같은 묶음 60개

| match_score | 품목 | 라이프스타일 | 시험 핏(칸) · 모델 수 | 지금 시험 물량 |
|---|---|---|---|---|
| 1 | LNR_28S | Street | Height · 1개 | 한국 3,703pcs (3,703pcs × 모델 수)<br>중국 34,437pcs (34,437pcs × 모델 수) |
| 1 | TS_28S | Oldmoney | Comfortable · 3개 | 한국 2,988pcs (996pcs × 모델 수)<br>중국 25,881pcs (8,627pcs × 모델 수) |
| 1 | WP_28S | Sportive | Wide · 1개 | 한국 603pcs (603pcs × 모델 수)<br>중국 8,010pcs (8,010pcs × 모델 수) |
| 1 | SBC | Oldmoney | A Fit · 1개 | 한국 2,998pcs (2,998pcs × 모델 수)<br>중국 7,889pcs (7,889pcs × 모델 수) |
| 1 | TOB_28S | Oldmoney | Large · 2개 | 한국 7,752pcs (3,876pcs × 모델 수)<br>중국 4,142pcs (2,071pcs × 모델 수) |
| 1 | PT | Wellness | Semi Wide · 3개 | 한국 1,551pcs (517pcs × 모델 수)<br>중국 6,306pcs (2,102pcs × 모델 수) |
| 1 | SP_28S | Oldmoney | Loose · 1개 | 한국 계산 안 됨<br>중국 4,917pcs (4,917pcs × 모델 수) |
| 1 | CRB_28S | Oldmoney | Mini · 1개 | 한국 2,105pcs (2,105pcs × 모델 수)<br>중국 3,776pcs (3,776pcs × 모델 수) |
| 1 | SBC | Sportive | B Fit · 1개 | 한국 3,656pcs (3,656pcs × 모델 수)<br>중국 계산 안 됨 |
| 1 | CRB_28S | Street | Mini · 1개 | 한국 2,252pcs (2,252pcs × 모델 수)<br>중국 3,579pcs (3,579pcs × 모델 수) |
| 1 | SNK_28S | Street | Low · 1개 | 한국 414pcs (414pcs × 모델 수)<br>중국 3,070pcs (3,070pcs × 모델 수) |
| 1 | WP_28S | Street(UNISEX) | Wide · 1개 | 한국 503pcs (503pcs × 모델 수)<br>중국 2,949pcs (2,949pcs × 모델 수) |
| 1 | HOB_28S | Wellness | Small · 1개 | 한국 2,751pcs (2,751pcs × 모델 수)<br>중국 259pcs (259pcs × 모델 수) |
| 1 | SK_28S | Wellness | A Line · 3개 | 한국 2,196pcs (732pcs × 모델 수)<br>중국 1,746pcs (582pcs × 모델 수) |
| 1 | MT_28S | Oldmoney | Comfortable · 1개 | 한국 계산 안 됨<br>중국 1,300pcs (1,300pcs × 모델 수) |
| 1 | WP_28S | Wellness | Wide · 1개 | 한국 391pcs (391pcs × 모델 수)<br>중국 1,183pcs (1,183pcs × 모델 수) |
| 1 | WP_28S | Street(WOMEN'S) | Wide · 1개 | 한국 290pcs (290pcs × 모델 수)<br>중국 499pcs (499pcs × 모델 수) |
| 1 | HOB | Street | Small · 1개 | 한국 477pcs (477pcs × 모델 수)<br>중국 416pcs (416pcs × 모델 수) |
| 1 | POU_28S | Sportive | TBA · 1개 | 한국 399pcs (399pcs × 모델 수)<br>중국 288pcs (288pcs × 모델 수) |
| 1 | WP | Sportive | Wide · 1개 | 한국 391pcs (391pcs × 모델 수)<br>중국 230pcs (230pcs × 모델 수) |
| 1 | SK | Street(WOMEN'S) | A Line · 1개 | 한국 274pcs (274pcs × 모델 수)<br>중국 379pcs (379pcs × 모델 수) |
| 1 | POU_28S | Street | TBA · 1개 | 한국 375pcs (375pcs × 모델 수)<br>중국 295pcs (295pcs × 모델 수) |
| 1 | FD | Wellness | Semi Over · 1개 | 한국 355pcs (355pcs × 모델 수)<br>중국 169pcs (169pcs × 모델 수) |
| 1 | HOB | Wellness | Small · 1개 | 한국 250pcs (250pcs × 모델 수)<br>중국 214pcs (214pcs × 모델 수) |
| 1 | BNE | Sportive | Mid Beanie · 1개 | 한국 182pcs (182pcs × 모델 수)<br>중국 계산 안 됨 |
| 1 | WJ_28S | Street(UNISEX) | Comfortable · 1개 | 한국 7pcs (7pcs × 모델 수)<br>중국 계산 안 됨 |
| 3 | LNR_28S | Oldmoney | Height · 1개 | 한국 3,241pcs (3,241pcs × 모델 수)<br>중국 24,030pcs (24,030pcs × 모델 수) |
| 3 | DJ | Outdoor | Comfortable · 3개 | 한국 1,170pcs (390pcs × 모델 수)<br>중국 20,322pcs (6,774pcs × 모델 수) |
| 3 | PQ_28S | Sportive | Comfortable · 3개 | 한국 5,835pcs (1,945pcs × 모델 수)<br>중국 18,714pcs (6,238pcs × 모델 수) |
| 3 | HOB_28S | Oldmoney | Small · 3개 | 한국 9,045pcs (3,015pcs × 모델 수)<br>중국 5,001pcs (1,667pcs × 모델 수) |
| 3 | PT | Oldmoney | Semi Wide · 3개 | 한국 계산 안 됨<br>중국 8,349pcs (2,783pcs × 모델 수) |
| 3 | SP_28S | Sportive | Loose · 3개 | 한국 2,763pcs (921pcs × 모델 수)<br>중국 6,972pcs (2,324pcs × 모델 수) |
| 3 | DS_28S | Street(WOMEN'S) | A Line · 3개 | 한국 975pcs (325pcs × 모델 수)<br>중국 6,552pcs (2,184pcs × 모델 수) |
| 3 | RUN_28S | Street | Ultra Height · 1개 | 한국 1,220pcs (1,220pcs × 모델 수)<br>중국 6,329pcs (6,329pcs × 모델 수) |
| 3 | PQ_28S | Oldmoney | Comfortable · 3개 | 한국 2,070pcs (690pcs × 모델 수)<br>중국 6,120pcs (2,040pcs × 모델 수) |
| 3 | SNK | Wellness | Low · 1개 | 한국 1,625pcs (1,625pcs × 모델 수)<br>중국 5,024pcs (5,024pcs × 모델 수) |
| 3 | RUN_28S | Wellness | Ultra Height · 1개 | 한국 719pcs (719pcs × 모델 수)<br>중국 3,849pcs (3,849pcs × 모델 수) |
| 3 | BNE | Outdoor | Mid Beanie · 1개 | 한국 0pcs<br>중국 2,713pcs (2,713pcs × 모델 수) |
| 3 | MT | Oldmoney | Comfortable · 3개 | 한국 1,899pcs (633pcs × 모델 수)<br>중국 837pcs (279pcs × 모델 수) |
| 3 | SK_28S | Street(WOMEN'S) | A Line · 3개 | 한국 1,899pcs (633pcs × 모델 수)<br>중국 336pcs (112pcs × 모델 수) |
| 3 | TR_28S | Oldmoney | Comfortable · 2개 | 한국 계산 안 됨<br>중국 1,810pcs (905pcs × 모델 수) |
| 3 | CHK_28S | Street | Ultra Height · 2개 | 한국 204pcs (102pcs × 모델 수)<br>중국 1,120pcs (560pcs × 모델 수) |
| 3 | HOB_28S | Street | Small · 1개 | 한국 955pcs (955pcs × 모델 수)<br>중국 596pcs (596pcs × 모델 수) |
| 3 | CRB | Wellness | Mini · 1개 | 한국 672pcs (672pcs × 모델 수)<br>중국 535pcs (535pcs × 모델 수) |
| 3 | CRB_28S | Wellness | Small · 1개 | 한국 521pcs (521pcs × 모델 수)<br>중국 410pcs (410pcs × 모델 수) |
| 3 | TOB_28S | Wellness | Medium · 1개 | 한국 383pcs (383pcs × 모델 수)<br>중국 64pcs (64pcs × 모델 수) |
| 3 | JP | Wellness | Over · 1개 | 한국 335pcs (335pcs × 모델 수)<br>중국 계산 안 됨 |
| 3 | TOB | Wellness | Mini · 1개 | 한국 224pcs (224pcs × 모델 수)<br>중국 296pcs (296pcs × 모델 수) |
| 3 | PT_28S | Street(WOMEN'S) | Semi Wide · 1개 | 한국 203pcs (203pcs × 모델 수)<br>중국 270pcs (270pcs × 모델 수) |
| 3 | SWT_28S | Sportive | Comfortable · 1개 | 한국 229pcs (229pcs × 모델 수)<br>중국 245pcs (245pcs × 모델 수) |
| 3 | DK | Street(UNISEX) | Over · 1개 | 한국 계산 안 됨<br>중국 224pcs (224pcs × 모델 수) |
| 3 | SOX_28S | Sportive | Knee · 1개 | 한국 120pcs (120pcs × 모델 수)<br>중국 63pcs (63pcs × 모델 수) |
| 3 | ETC_28S | Sportive | TBA · 1개 | 한국 92pcs (92pcs × 모델 수)<br>중국 계산 안 됨 |
| 3 | DK_28S | Street(WOMEN'S) | Over · 1개 | 한국 38pcs (38pcs × 모델 수)<br>중국 32pcs (32pcs × 모델 수) |
| 5 | SNK | Street | Semi Low · 1개 | 한국 1,653pcs (1,653pcs × 모델 수)<br>중국 4,821pcs (4,821pcs × 모델 수) |
| 5 | WS | Street(WOMEN'S) | Semi Over · 1개 | 한국 159pcs (159pcs × 모델 수)<br>중국 2,422pcs (2,422pcs × 모델 수) |
| 5 | TR | Sportive | Comfortable · 3개 | 한국 1,854pcs (618pcs × 모델 수)<br>중국 1,521pcs (507pcs × 모델 수) |
| 5 | TR | Oldmoney | Comfortable · 3개 | 한국 1,191pcs (397pcs × 모델 수)<br>중국 564pcs (188pcs × 모델 수) |
| 5 | FD | Street(WOMEN'S) | Semi Over · 1개 | 한국 160pcs (160pcs × 모델 수)<br>중국 82pcs (82pcs × 모델 수) |
| 7 | WJ | Sportive | Comfortable · 1개 | 한국 계산 안 됨<br>중국 618pcs (618pcs × 모델 수) |

## 5. 시장 추가 묶음이 없는 품목 8개

BGX, HAT_28S, PD, RS_28S, SBC_28S, SMS_28S, UBC, UBC_28S

## 계산 확인

- 지금 화면의 참고 모델로 같은 계산을 다시 해 저장된 모델당 상한과 맞는지 봤습니다. 지역별 참고 모델 286칸 가운데 282칸이 맞았고, 맞지 않은 4칸은 R118에서 0pcs로 둔 칸(BNE Outdoor 한국, DK Street(WOMEN'S) 한국, WP Oldmoney 중국, SWT_28S Street(WOMEN'S) 한국)입니다.
