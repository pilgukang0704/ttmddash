# Brand 19번 보고서 사진 검수

- 검수일: 2026-12-27, 검수: Claude 서브에이전트(읽기 전용)
- 대상: `Brand_crawling/handoff/2026-12-24_label-standard/19_codex_report.md`, `audit-followup-brand/rows.json`(2,959행), `audit-followup-brand/ambiguous.json`(507행)
- 사진 묶음: `C:\Users\AC1122\AppData\Local\Temp\claude\s\218880700387\scratchpad\brand_review\` (`index.json`·`index_rest.json`에 칸 번호와 상품 ID가 있다)

## 결론

표시명, 스포츠 브라, 총괄 승인 99행은 그대로 통과한다. 쇼츠, 플리스, 퍼, 패딩·라이너는 틀린 행만 고치면 통과한다. 플랫폼 밑창의 `platform_nonchunky` 293행과 `performance_chunky` 734행은 다시 판정시켜야 한다. 보류 507행도 가운데 상당수는 사진으로 가를 수 있어 다시 봐야 한다.

Codex는 사진을 실제로 열었다. 다만 한 장에 사진 32칸(칸 너비 약 160px)을 넣은 묶음으로 보았다. 세션 기록을 보면 신발은 묶음 네 장, 약 128켤레를 연 뒤 8~30초 만에 번호 범위로 값을 적었다(예: `"yes":"513-582"`). 근거 문장은 행마다 쓴 것이 아니라 묶음별 고정 문장을 스크립트로 붙인 것이다. 그래서 같은 모델이 색에 따라 다른 값을 받는 일이 생겼다.

## 종류별 결과

"뽑아 본 수"는 사진을 연 행 수다. 오류율은 틀림을 뽑아 본 수로 나눈 값이며, 판단 어려움은 넣지 않았다.

| 종류 | 대상 | 변경 | 유지 | 보류(사진 없음 포함) | 변경 행의 근거 문장 종류 | 뽑아 본 수 | 맞음 | 틀림 | 판단 어려움 | 오류율 | 판정 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 쇼츠 | 86 | 86 | 0 | 0 | 1 | 전수 규칙 대조 | 84 | 2 | 0 | 2.3% | 틀린 행만 고치면 통과 |
| 스포츠 브라 | 5 | 5 | 0 | 0 | 1 | 전수 규칙 대조 | 5 | 0 | 0 | 0% | 그대로 통과 |
| 표시명 | 1,236 | 1,236 | 0 | 0 | 1 | 전수 규칙 대조 | 1,236 | 0 | 0 | 0% | 그대로 통과 |
| 총괄 승인 99행 | 99 | 99 | 0 | 0 | 45 | 전수 값 대조 | 99 | 0 | 0 | 0% | 그대로 통과 |
| `FD`의 옛 용어 | 237 | 102 | 0 | 135 | 3 | 102(전부) | 91 | 4 | 7 | 3.9% | 틀린 행만 고치면 통과 |
| `FD` 밖 플리스 | 12 | 1 | 0 | 11 | 1 | 1 | 1 | 0 | 0 | 0% | 변경 1행 통과, 보류는 다시 판정 |
| `fleece_jacket` 소재 누락 | 2 | 2 | 0 | 0 | 1 | 2 | 2 | 0 | 0 | 0% | 그대로 통과 |
| `teddy_bear_coat`와 퍼 | 62 | 35 | 0 | 27 | 3 | 35(전부) | 28 | 1 | 6 | 2.9% | 틀린 행만 고치면 통과 |
| `PD`의 `puffer_jacket` | 109 | 52 | 0 | 57 | 2 | 52(전부) | 48 | 0 | 4 | 0% | 어려운 4행만 정하면 통과 |
| `DJ`의 `quilted_liner_jacket` | 21 | 11 | 0 | 10 | 1 | 11(전부) | 8 | 2 | 1 | 18.2% | 틀린 행만 고치면 통과 |
| 후드 집업 | 17 | 0 | 0 | 17 | 없음 | 0 | - | - | - | - | 규칙 결정 필요 |
| 봄버 | 32 | 2 | 0 | 30 | 2 | 2 | 2 | 0 | 0 | 0% | 변경 2행 통과, 보류는 규칙 결정 필요 |
| 플랫폼: `CHUNKY`로 옮김 | 293 가운데 | 37 | - | - | 1 | 37(전부) | 34 | 0 | 3 | 0% | 아래와 함께 다시 판정 |
| 플랫폼: 속성만 지움 | 293 가운데 | 167 | - | 89 | 1 | 40 | 35 | 2 | 3 | 5.0% | 다시 판정시켜야 함 |
| `CHUNKY`→`RUNNER` | 734 가운데 | 225 | - | 129 | 1 | 40 | 18 | 2 | 20 | 5.0% | 다시 판정시켜야 함 |
| `CHUNKY` 유지 | 734 가운데 | - | 380 | - | 1 | 40 | 36 | 0 | 4 | 0% | 경계 모델만 다시 판정 |
| 플랫폼 속성 없는 `CHUNKY` | 12 | 11 | 0 | 1 | 2 | 11(전부) | 5 | 6 | 0 | 54.5% | 틀린 행만 고치면 통과 |
| 추가 폐기 속성 | 2 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | 0% | 그대로 통과 |

총괄 승인 99행은 18번 판정 파일(`retired_attr_118_decisions.json`)의 전후 값과 모두 같고, 사용자 결정을 기다리던 19행은 들어 있지 않다. 이 99행의 사진은 이번에 다시 보지 않았다.

## 플랫폼 밑창을 다시 판정해야 하는 까닭

측면 사진 48개에서 발끝 쪽 25% 지점의 밑창 두께를 신발 길이로 나눠 눈금으로 읽었다(`Y_fore1.jpg`, `Y_fore2.jpg`). 읽기 오차는 1%포인트 안팎이다.

| 구간 | 모델(괄호는 Codex 값) |
|---|---|
| 12% 이상, 두껍다 | Cloudmonster, Cloudsurfer Max, Cloudboom Max, Vomero Plus·Premium, Zoom Fly 6, EVO SL, Ultra Glide 4 (모두 `CHUNKY`, Ultra Glide 4의 검은색 한 행만 `OUTDOOR`) |
| 10~11.5%, 경계 | Boston 13·CloudSolo·Pegasus Plus 2·Adistar 3 (`CHUNKY`) / Cloudsurfer Next·Cloudrunner 3·Cloudrunner 3 Max·Cloudrise·Cloudboom Echo 3·Winflo 12·Aero Blaze 4 (`RUNNER`) / Ultraboost 5X·Adios Pro 4 (둘로 갈림) |
| 9.5% 이하, 얇다 | Pegasus 42, Structure 26, Structure Plus, Cloudrunner 2, Cloudsurfer 2, Duramo Speed, P-6000 (모두 `RUNNER`) |

- `CHUNKY`로 옮긴 37행의 밑창은 대체로 실제로 두껍다. `RUNNER`로 되돌린 행 가운데 9.5% 이하 모델도 맞다.
- 문제는 경계 구간이다. 두께가 같은데 On Running·Nike·Salomon은 `RUNNER`, Boston 13·CloudSolo·Adistar 3은 `CHUNKY`가 됐다. 상품명으로 세면 경계 모델은 144행이고, `RUNNER`·`OUTDOOR` 쪽이 115행, `CHUNKY` 쪽이 29행이다.
- 같은 모델이 색에 따라 갈렸다. Adistar BYD 2는 흰색이 `CHUNKY`, 검은색 두 개가 `RUNNER`이다. Ultra Glide 4는 5개가 `CHUNKY`, 검은색 하나가 `OUTDOOR`이다. Ultraboost 5X는 3개와 2개로, Adios Pro 4는 1개와 2개로 갈렸다. 사진 32칸 묶음에서 어두운 밑창을 얇게 본 것으로 보인다.
- 보류도 갈린다. Vomero 18은 29행이 보류이고 한 행만 `RUNNER`이다. Pegasus 42는 36행이 `RUNNER`이고 한 행이 보류이다.

다시 시킬 때의 방법: 상품이 아니라 모델 단위로 대표 측면 사진 하나를 크게(칸 너비 450px 이상) 보고 정한 뒤 모든 색에 같은 값을 준다. 앞발 두께 12% 이상은 `CHUNKY`, 9.5% 이하는 플랫폼 없음으로 두고, 그 사이 모델은 대표 사진으로 사용자 결정 화면에 올린다. 이 숫자는 검수자의 제안이며 확정된 기준이 아니다.

## 틀린 행

검수 표본과 같은 모델 대조에서 찾은 행을 모두 적었다. 표본 밖에서 찾은 행도 있어 위 표의 틀림 수보다 많다.

| 상품 ID | 상품 | 전 값 | Codex 값 | 검수 값 | 까닭 |
|---|---|---|---|---|---|
| `0ca9140212874c34` | Adidas 스피드테크 스윔 재머 | SW/biker_shorts | LG/biker_shorts | SW/biker_shorts 유지 | 상품명이 수영복(스윔 재머)이다. `biker_shorts`의 허용 아이템에 `SW`가 있다. |
| `8a1aafb417dee41a` | Adidas 솔리드 스윔 재머 | SW/biker_shorts | LG/biker_shorts | SW/biker_shorts 유지 | 상품명이 수영복(스윔 재머)이다. `biker_shorts`의 허용 아이템에 `SW`가 있다. |
| `88a2c468ceafd781` | Foeto [4TH] SOFY FLEECE HOODIE ZIP-UP - WINE | FD/hood_zip_up | TR/hood_zip_up | FD/fleece_jacket | 겉면이 두껍고 무광인 폴라플리스이고 테두리에 바인딩이 있다. 매끈한 스웨트가 아니다. |
| `c74e1852053105b7` | Foeto [10TH] SOFY FLEECE HOODIE ZIP-UP - PINK | FD/hood_zip_up | TR/hood_zip_up | FD/fleece_jacket | 겉면이 두껍고 무광인 폴라플리스이고 테두리에 바인딩이 있다. 매끈한 스웨트가 아니다. |
| `1a6bcb5309f3721b` | Vuori Alpine Jacket / Blue Haze | FD/zip_front_jacket | JP/zip_front_jacket | FD/fleece_jacket | 겉면에 보아 뭉치가 뚜렷하다. 같은 모델 Army 색은 Codex도 FD/fleece_jacket으로 옮겼다. |
| `f1221c5d5009ef58` | TTUDEMENT TEDDY FUR JUMPER DARK BROWN | FD/zip_front_jacket | FD/fleece_jacket | FD/fur_jacket | 두 색 털 가닥과 광택이 보이는 인조 퍼이고 기장이 힙이다. |
| `ec32c8de12dba21c` | The Barnnet Patti Fur Half Coat_Ivory | FD/teddy_bear_coat | FD/teddy_bear_coat | FD/fur_coat | 길고 곱슬한 털 가닥이 보이고 밑단이 힙 아래로 내려온다. 소재는 fur를 유지한다. |
| `8078165e162a302a` | Matin Kim MIX QUILTED LIGHT DOWN JUMPER IN PURPLE | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | DJ/puffer_jacket | 다이아몬드 칸이 크게 부풀어 있다. 라이너가 아니다. |
| `92b45f0b61adbfd4` | Matin Kim MIX QUILTED LIGHT DOWN JUMPER IN KHAKI | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | DJ/puffer_jacket | 다이아몬드 칸이 크게 부풀어 있다. 라이너가 아니다. |
| `179cb76d3e97b165` | Nike 나이키 에어맥스 뮤즈 | CHUNKY/low_top_sneaker | CHUNKY/low_top_sneaker (platform) | SNEAKERS/low_top_sneaker, platform 없음 | 앞발의 두꺼워 보이는 부분은 갑피에 박음질한 패드이고 그 아래 밑창은 신발 길이의 6% 안팎으로 얇다. 두꺼운 곳은 뒤꿈치뿐이다. |
| `4af86c3d93932b8b` | Nike 나이키 에어맥스 뮤즈 | CHUNKY/low_top_sneaker | CHUNKY/low_top_sneaker (platform) | SNEAKERS/low_top_sneaker, platform 없음 | 앞발의 두꺼워 보이는 부분은 갑피에 박음질한 패드이고 그 아래 밑창은 신발 길이의 6% 안팎으로 얇다. 두꺼운 곳은 뒤꿈치뿐이다. |
| `5011018075a9b916` | Nike 나이키 에어맥스 뮤즈 SE | CHUNKY/low_top_sneaker | CHUNKY/low_top_sneaker (platform) | SNEAKERS/low_top_sneaker, platform 없음 | 앞발의 두꺼워 보이는 부분은 갑피에 박음질한 패드이고 그 아래 밑창은 신발 길이의 6% 안팎으로 얇다. 두꺼운 곳은 뒤꿈치뿐이다. |
| `734c1afb2f2792dc` | Nike 나이키 에어맥스 뮤즈 | CHUNKY/low_top_sneaker | CHUNKY/low_top_sneaker (platform) | SNEAKERS/low_top_sneaker, platform 없음 | 앞발의 두꺼워 보이는 부분은 갑피에 박음질한 패드이고 그 아래 밑창은 신발 길이의 6% 안팎으로 얇다. 두꺼운 곳은 뒤꿈치뿐이다. |
| `748701b1687eeb37` | Nike 나이키 에어맥스 뮤즈 SE | CHUNKY/low_top_sneaker | CHUNKY/low_top_sneaker (platform) | SNEAKERS/low_top_sneaker, platform 없음 | 앞발의 두꺼워 보이는 부분은 갑피에 박음질한 패드이고 그 아래 밑창은 신발 길이의 6% 안팎으로 얇다. 두꺼운 곳은 뒤꿈치뿐이다. |
| `d0e4305dc1d54316` | Nike 나이키 에어맥스 뮤즈 | CHUNKY/low_top_sneaker | CHUNKY/low_top_sneaker (platform) | SNEAKERS/low_top_sneaker, platform 없음 | 앞발의 두꺼워 보이는 부분은 갑피에 박음질한 패드이고 그 아래 밑창은 신발 길이의 6% 안팎으로 얇다. 두꺼운 곳은 뒤꿈치뿐이다. |
| `e571a00bd0924a4c` | Adidas Y-3 가젤 | LINER/court_sneaker (platform) | LINER/court_sneaker | CHUNKY/court_sneaker (platform) | 앞발부터 뒤꿈치까지 두꺼운 밑창이 이어진다. platform을 지우면 안 된다. |
| `386c31ebce5c0e2d` | Adidas 아디제로 아디오스 프로 4 | RUNNER/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) | 같은 모델 `0a9ddf6e2bf18879`를 Codex가 CHUNKY로 옮겼고 앞발 두께도 같다(약 11.5%). |
| `90cb26d6b97353d0` | Adidas Y-3 아디오스 프로 4 | RUNNER/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) | 같은 모델 `0a9ddf6e2bf18879`를 Codex가 CHUNKY로 옮겼고 앞발 두께도 같다(약 11.5%). |
| `3e0185c6614c5be5` | Salomon 울트라 글라이드 4 | OUTDOOR/trail_runner (platform) | OUTDOOR/trail_runner | CHUNKY/trail_runner (platform) | 같은 모델의 다른 색 5개를 Codex가 CHUNKY로 옮겼다. 앞발 두께가 약 13%로 두껍다. |
| `26835bfcbd678e76` | Adidas 아디스타 BYD 2 | CHUNKY/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) 유지 | 같은 모델의 흰색 `791540415c017118`은 CHUNKY로 옮겼다. 검은색만 RUNNER가 됐다. |
| `f9ebd267caea533c` | Adidas 아디스타 BYD 2 러닝화 | CHUNKY/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) 유지 | 같은 모델의 흰색 `791540415c017118`은 CHUNKY로 옮겼다. 검은색만 RUNNER가 됐다. |
| `0179a62639c158f4` | Adidas 울트라부스트 5X | CHUNKY/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) 유지 | 같은 모델의 밝은 색 3개는 CHUNKY로 유지했다. 모델 안에서 값이 갈리면 안 된다. |
| `4018706d9a9f0b2e` | Adidas 울트라부스트 5X | CHUNKY/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) 유지 | 같은 모델의 밝은 색 3개는 CHUNKY로 유지했다. 모델 안에서 값이 갈리면 안 된다. |
| `f46028d462ee0590` | Adidas Adistar HRMY 신발 | CHUNKY/performance_runner (platform) | RUNNER/performance_runner | CHUNKY/performance_runner (platform) 유지 | 앞발 두께가 약 11.5%로 CHUNKY로 옮긴 Adistar 3(약 10.5%)보다 두껍다. |

## 판단이 어려운 변경 행 (신발 제외)

총괄이나 사용자가 정할 때까지 전 값을 유지하는 편이 안전하다. 신발의 어려운 행은 위 경계 모델 표를 따른다.

| 상품 ID | 상품 | 전 값 | Codex 값 | 까닭 |
|---|---|---|---|---|
| `c481bae0765dd1b1` | MO&Co Zip Up Teddy Fleece Coat | FD/zip_front_jacket | FD/fleece_jacket | 짧고 곱슬한 가닥이 보여 fleece_jacket과 fur_jacket의 경계다. |
| `c94e30704c11909a` | MO&Co Faux Shearling Quilted Jacket | FD/zip_front_jacket | FD/fleece_jacket | 짧고 곱슬한 가닥이 보여 fleece_jacket과 fur_jacket의 경계다. |
| `05e4e013f851933e` | Foeto TEDDY HIGHNECK MUSTANG - BROWN | FD/zip_front_jacket | FD/fleece_jacket | 결이 눕고 광택이 있어 fur_jacket일 수 있다. |
| `8a08e21bc1322f8f` | Alo Yoga Polar Fleece Take Note Jacket - Ivory | FD/snap_front_jacket | FD/fleece_jacket | 허리를 묶은 긴 기장이라 앞여밈과 기장을 확인하기 어렵다. |
| `e468b36ee905a7c0` | Miu Miu 코튼 플리스 집업 후디 | FD/hood_zip_up | TR/hood_zip_up | 겉면이 폴라플리스인지 매끈한 스웨트인지 이 크기에서 가르기 어렵다. 같은 형태의 지퍼 재킷 `플리스 지퍼 재킷`은 FD로 옮겼다. |
| `e842a0da5a0d42c3` | Adidas FLEECE FZ | FD/zip_front_jacket | FD/fleece_jacket | 겉면이 매끈한 편이라 폴라플리스인지 확인이 필요하다. |
| `43079ad3483a9b03` | Arc'teryx 커버트 카디건 여성 | FD/zip_front_jacket | FD/fleece_jacket | 겉면이 매끈한 편이라 폴라플리스인지 확인이 필요하다. |
| `f693fa0aa64cf17f` | Alo Yoga Faux Fur Cropped Amore Jacket - Rich Bordeaux | FD/teddy_bear_coat | FD/fur_jacket | 겉면이 짧고 무광이라 보아(fleece_jacket)로도 보인다. |
| `10ee840b802888f5` | Foeto COLUMN FUR JACKET - DARK BROWN | FD/teddy_bear_coat | FD/fur_jacket | 밑단이 힙과 허벅지 중간 사이다. 비슷한 기장을 재킷과 코트로 나눴다. |
| `2bc696513766d86f` | Foeto MUFFY FUR JACKET - BEIGE | FD/teddy_bear_coat | FD/fur_coat | 밑단이 힙과 허벅지 중간 사이다. 비슷한 기장을 재킷과 코트로 나눴다. |
| `729c63290105d670` | Foeto [3RD] COLUMN FUR JACKET - LIGHT BEIGE | FD/teddy_bear_coat | FD/fur_jacket | 밑단이 힙과 허벅지 중간 사이다. 비슷한 기장을 재킷과 코트로 나눴다. |
| `c27dc511437cbe99` | MO&Co Contrast Detail Fuzzy Coat | FD/teddy_bear_coat | FD/fur_jacket | 밑단이 힙과 허벅지 중간 사이다. 비슷한 기장을 재킷과 코트로 나눴다. |
| `a42c5e7070006224` | MO&Co Midi Length Fuzzy Coat | FD/teddy_bear_coat | FD/fur_coat | 힙 아래 기장의 짧고 고른 인조 퍼라 기준표 정의로는 teddy_bear_coat일 수 있다. |
| `82027020b0db9918` | New Balance UNI 플라잉77 슈퍼라이트 스텐드넥 경량 패딩 자켓 | PD/puffer_jacket | DJ/puffer_jacket | 이름이 슈퍼라이트 경량 패딩이다. 칸은 떠 있지만 얇다. 지시문의 "얇은 경량 패딩은 PD"를 따르면 PD다. |
| `ecf106c3af46ed13` | New Balance UNI 플라잉77 슈퍼라이트 스텐드넥 경량 패딩 자켓 | PD/puffer_jacket | DJ/puffer_jacket | 이름이 슈퍼라이트 경량 패딩이다. 칸은 떠 있지만 얇다. 지시문의 "얇은 경량 패딩은 PD"를 따르면 PD다. |
| `91c2da8e463b06b4` | New Balance UNI 플라잉77 슈퍼라이트 스텐드넥 경량 패딩 자켓 | PD/puffer_jacket | DJ/puffer_jacket | 이름이 슈퍼라이트 경량 패딩이다. 칸은 떠 있지만 얇다. 지시문의 "얇은 경량 패딩은 PD"를 따르면 PD다. |
| `a4a0c8ad94eed71f` | New Balance UNI 플라잉77 슈퍼라이트 스텐드넥 경량 패딩 자켓 | PD/puffer_jacket | DJ/puffer_jacket | 이름이 슈퍼라이트 경량 패딩이다. 칸은 떠 있지만 얇다. 지시문의 "얇은 경량 패딩은 PD"를 따르면 PD다. |
| `152f69317c0c7832` | MO&Co Fur Collar Quilted Down Jacket | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 앞판은 납작하지만 소매 칸이 부풀어 있다. |

## 보류 행

| 종류 | 보류(사진 있음) | 열어 본 수 | 사진으로 가를 수 있음 | 비고 |
|---|---:|---:|---:|---|
| `FD`의 옛 용어 | 131 | 20 | 13 | 겉면과 앞여밈이 뚜렷한 상품도 보류했다. 다시 판정 |
| `FD` 밖 플리스 | 11 | 11 | 6 | 다시 판정. 나머지는 충전재가 든 플리스와 혼합 소재다 |
| `teddy_bear_coat`와 퍼 | 26 | 20 | 9 | 퍼인지는 대부분 보인다. 남는 문제는 기장이다 |
| `PD`의 `puffer_jacket` | 57 | 20 | 7 | 누빔이 없는 충전 재킷은 보류가 맞다 |
| `DJ`의 `quilted_liner_jacket` | 10 | 10 | 8 | 같은 모델의 어두운 색만 보류한 행이 있다 |
| 후드 집업 | 17 | 17 | 1 | 데님 후드 4행과 누빔 없는 충전 후드는 사진이 아니라 아이템 규칙이 정해져야 풀린다 |
| 봄버 | 29 | 20 | 0 | 봄버 형태는 보인다. 충전재가 든 봄버를 어느 아이템에 둘지가 남은 문제다. 보류 사유 문장이 이를 말하지 않는다 |
| 플랫폼 스니커즈 | 68 | 20 | 7 | 모델 단위로 다시 판정 |
| `CHUNKY`의 `performance_runner` | 119 | 20 | 3 | 모델 단위로 다시 판정. 나머지는 대체로 경계 두께다 |
| 플랫폼 속성 없는 `CHUNKY` | 1 | 1 | 0 | 위에서 찍은 사진이라 보류가 맞다 |
| 추가 폐기 속성 | 1 | 1 | 0 | 탱크톱이 잘려 보류가 맞다 |

보류 사유는 종류마다 같은 문장 하나다. 사유에 적힌 단서가 실제로는 사진에 보이는 행이 많다. 사진으로 가를 수 있는 행은 다음과 같다.

| 상품 ID | 상품 | 지금 값 | 검수 값 | 까닭 |
|---|---|---|---|---|
| `654b3cd06cd5f930` | Dunst [설윤 PICK] UNISEX ZIP-UP FLEECE SWEATSHIRT BLUE NAVY_UD | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `8b1001dfde8d068a` | Alo Yoga Foxy Sherpa Jacket - Black | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `ae1e01838c0797f8` | Moncler 테디 집업 셔츠 재킷 | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `d31b76e9c6a84ee1` | Dunst UNISEX ZIP-UP FLEECE SWEATSHIRT BLACK_UDJU6D135BK | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `13dd3cc91b7c31b2` | Dunst UNISEX ZIP-UP FLEECE SWEATSHIRT CHOCO BROWN_UDJU6D135W | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `b972ca1c1f8263fc` | Bittercells Eden Fleece Jacket-Navy | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `7e7a4f1572f45b74` | Adanola Cropped Hooded Fleece - Mink Brown | FD/hood_zip_up | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `ca218e234e86a7d8` | Matin Kim HEAVY FLEECE COLOR BLOCK JUMPER IN MIX | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `e6626f0ba6c1df20` | Miu Miu 플리스 지퍼 재킷 | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `1117eaadf7e5434f` | Alo Yoga Sherpa Hideaway Jacket - Espresso | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `35b0eb4310cf6037` | KOLON SPORT 남성 폴라텍 알파 다이렉트 스탠드넥 UL 재킷 | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `35edd2ede03b332f` | Alo Yoga Sherpa Edge Bomber - Brownstone | FD/zip_front_jacket | FD/fleece_jacket | 겉면의 폴라플리스·보아와 앞여밈이 보인다. |
| `ea466a6405eff502` | Vuori Women's Beach Fleece Full Zip / Lilac Breeze | FD/zip_front_jacket | JP/zip_front_jacket | 같은 모델 2개를 Codex가 JP로 옮겼다. |
| `0de4e8edc68a14a8` | Alo Yoga Polar Fleece Alpine Full Zip Jacket - Bone | JP/zip_front_jacket | FD/fleece_jacket | 겉면이 폴라플리스·보아이고 앞이 열린다. 같은 모델의 다른 행은 FD로 옮긴 것이 있다. |
| `2f7b445319921217` | Alo Yoga Sherpa Avenue Full Zip Jacket - Black | JP/zip_front_jacket | FD/fleece_jacket | 겉면이 폴라플리스·보아이고 앞이 열린다. 같은 모델의 다른 행은 FD로 옮긴 것이 있다. |
| `4a9c1f37e05a7662` | Alo Yoga Polar Fleece Alpine Full Zip Jacket - Black | JP/zip_front_jacket | FD/fleece_jacket | 겉면이 폴라플리스·보아이고 앞이 열린다. 같은 모델의 다른 행은 FD로 옮긴 것이 있다. |
| `511e06e576f98149` | Alo Yoga Polar Fleece Alpine Fur Full Zip Jacket - Black | JP/zip_front_jacket | FD/fleece_jacket | 겉면이 폴라플리스·보아이고 앞이 열린다. 같은 모델의 다른 행은 FD로 옮긴 것이 있다. |
| `796a70bd2d37240e` | Dunst UNISEX BOA FLEECE BLOUSON CAMEL BEIGE_UDJU6D137CM | JP/blouson_jacket | FD/fleece_jacket | 겉면이 폴라플리스·보아이고 앞이 열린다. 같은 모델의 다른 행은 FD로 옮긴 것이 있다. |
| `de41e6a48f84d142` | Dunst UNISEX BOA FLEECE BLOUSON DARK BROWN_UDJU6D137W3 | JP/blouson_jacket | FD/fleece_jacket | 겉면이 폴라플리스·보아이고 앞이 열린다. 같은 모델의 다른 행은 FD로 옮긴 것이 있다. |
| `dce95421b2d29039` | TTUDEMENT FAUX FUR SHORT JACKET_BEIGE | FD/teddy_bear_coat | FD/fur_jacket | 털 가닥이 뚜렷하고 기장이 힙 이하다. |
| `e3eada6a29eb81aa` | Raive Mix Fur Short Jacket in L/Beige VF6WJB22-90 | FD/teddy_bear_coat | FD/fur_jacket | 털 가닥이 뚜렷하고 기장이 힙 이하다. |
| `7059870d7a89a378` | MO&Co Cropped Fit Faux Fur Coat | FD/teddy_bear_coat | FD/fur_jacket | 털 가닥이 뚜렷하고 기장이 힙 이하다. |
| `63e32520d4199ac2` | Alo Yoga Majestic Faux Fur Jacket - Multi Fox | FD/teddy_bear_coat | FD/fur_jacket | 털 가닥이 뚜렷하고 기장이 힙 이하다. |
| `b3125d451cde3ba3` | CELINE coat IN fluffy wool | FD/teddy_bear_coat | FD/fur_jacket | 털 가닥이 뚜렷하고 기장이 힙 이하다. |
| `abb5407fadf018e4` | Alo Yoga Majestic Faux Fur Bomber Jacket - Toasted Caramel M | FD/teddy_bear_coat | FD/fur_jacket | 털 가닥이 뚜렷하고 기장이 힙 이하다. |
| `c52a226f7ab4efd2` | Raive Fluffy Half Fur Jacket VF6WJB21_2color | FD/teddy_bear_coat | FD/fur_coat | 곱슬한 가닥이 뚜렷하고 힙 아래로 내려온다. |
| `2ce19d88e2d09e6e` | Prada Aspen coat | FD/teddy_bear_coat | FD/teddy_bear_coat 유지 | 고른 짧은 파일의 힙 아래 코트다. |
| `90030c47385b6b72` | MO&Co Faux Shearling Lapel Coat | FD/teddy_bear_coat | FD/teddy_bear_coat 유지 | 고른 짧은 파일의 힙 아래 코트다. |
| `4b19c1b15b047cb1` | On Running All-Day Puffer Jacket Lilac | PD/puffer_jacket | DJ/puffer_jacket | 몸판과 소매가 크게 부풀어 있다. 1·2·20번은 같은 모델의 다른 색을 DJ로 옮겼다. |
| `b88a1d466be69ede` | On Running All-Day Puffer Jacket Nutmeg | PD/puffer_jacket | DJ/puffer_jacket | 몸판과 소매가 크게 부풀어 있다. 1·2·20번은 같은 모델의 다른 색을 DJ로 옮겼다. |
| `73e107d7e44a2eb6` | Alo Yoga Stage Sweater Puffer - Black | PD/puffer_jacket | DJ/puffer_jacket | 몸판과 소매가 크게 부풀어 있다. 1·2·20번은 같은 모델의 다른 색을 DJ로 옮겼다. |
| `8fe84c3acbaedbff` | Alo Yoga Stretch Woven Street Puffer - Black | PD/puffer_jacket | DJ/puffer_jacket | 몸판과 소매가 크게 부풀어 있다. 1·2·20번은 같은 모델의 다른 색을 DJ로 옮겼다. |
| `affbfe1e3bfcc76a` | Vuori Echo Insulated Jacket 3.0 / Hunter Green | PD/puffer_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `80f70492984ba2c7` | Vuori Echo Insulated Jacket 3.0 / Truffle | PD/puffer_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `e7d36a4546148e16` | Vuori Echo Insulated Jacket 3.0 / Ink | PD/puffer_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `09bb5209d9e84a25` | MO&Co Contrast Trim Goose Down Jacket | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `5f88d724986bf604` | MO&Co Fur Collar Down Jacket | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `cf0f043f503de412` | MO&Co Reversible Quilted Down Jacket | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `546af2f3baf502ca` | Moncler Eclal 쇼트 다운 재킷 | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 낮고 납작한 누빔이다. |
| `062e3bc8126f39b2` | New Balance WOMEN 액티브 라이트 다운 | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 같은 모델의 밝은 색 4개를 PD로 옮겼다. 어두운 색만 보류했다. |
| `8fe4dfac44e35a81` | New Balance UNI 액티브 라이트 다운 자켓 | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 같은 모델의 밝은 색 4개를 PD로 옮겼다. 어두운 색만 보류했다. |
| `abfd0b65cce2bac9` | New Balance WOMEN 액티브 라이트 다운 | DJ/quilted_liner_jacket | PD/quilted_liner_jacket | 같은 모델의 밝은 색 4개를 PD로 옮겼다. 어두운 색만 보류했다. |
| `8cc45a22af8547b7` | Matin Kim MIX QUILTED LIGHT DOWN JUMPER IN BLACK | DJ/quilted_liner_jacket | DJ/puffer_jacket | 칸이 부풀어 있다. 같은 모델의 두 색도 DJ/puffer_jacket이 맞다. |
| `184238859b8ffdf3` | Vuori Chilled Out Full Zip / Olive | PD/hood_zip_up | TR/hood_zip_up | 충전이 없는 매끈한 스웨트 원단의 후드 집업이다. |
| `69ff350b19c9e8c5` | Salomon 에어로 글라이드 4 그래블 W | OUTDOOR/trail_runner (platform) | CHUNKY/trail_runner (platform) | 앞발 밑창이 두껍다. 측면이 그대로 보인다. |
| `e3656cc03b159043` | Salomon 에어로 글라이드 4 그래블 | OUTDOOR/trail_runner (platform) | CHUNKY/trail_runner (platform) | 앞발 밑창이 두껍다. 측면이 그대로 보인다. |
| `09a2667b70a183ad` | Adidas 아디제로 evo sl zip | RUNNER/performance_runner (platform) | CHUNKY/performance_runner (platform) | 같은 밑창의 다른 행을 CHUNKY로 판정했다. |
| `afa833239b697c43` | Adidas 아디제로 보스턴 13 W | RUNNER/performance_runner (platform) | CHUNKY/performance_runner (platform) | 같은 밑창의 다른 행을 CHUNKY로 판정했다. |
| `59cb9769b9a5fc95` | Adidas 하이퍼부스트 엣지 러닝화 | RUNNER/performance_runner (platform) | CHUNKY/performance_runner (platform) | 같은 밑창의 다른 행을 CHUNKY로 판정했다. |
| `54c668a1e76b8199` | Nike 나이키 ACG 페가수스 트레일 | OUTDOOR/trail_runner (platform) | 지금 아이템 유지, platform 삭제 | 같은 모델의 다른 행에서 platform을 지웠다. |
| `6725c1a366f62005` | Nike 나이키 줌 스카이론 11 | RUNNER/retro_runner (platform) | 지금 아이템 유지, platform 삭제 | 같은 모델의 다른 행에서 platform을 지웠다. |
| `21cf15a4a2cc5982` | Salomon 에어로 글라이드 4 W | CHUNKY/performance_runner (platform) | CHUNKY/performance_runner (platform) 유지 | 앞발 밑창이 두껍다. 측면이 그대로 보인다. |
| `80be3bf3036b51b7` | Salomon 에어로 글라이드 4 | CHUNKY/performance_runner (platform) | CHUNKY/performance_runner (platform) 유지 | 앞발 밑창이 두껍다. 측면이 그대로 보인다. |
| `7e0192eded93641a` | Loewe 라이트스프레이 클라우드몬스터 스니커즈 | CHUNKY/performance_runner (platform) | CHUNKY/performance_runner (platform) 유지 | 앞발 밑창이 두껍다. 측면이 그대로 보인다. |

## 기계 수정 대조

- 쇼츠 86행은 `hot_pants` 32행과 `booty_shorts` 23행이 `SM`, `dolphin_shorts` 29행이 `SP`, `biker_shorts` 2행이 `LG`로 갔다. `LABEL_RULE`의 `routing.shorts_routes` 문장과 고정 기준표의 `reporting_item_key`에 맞는다. 문장에는 `booty_shorts`가 따로 없고 기준표가 `SM`으로 보낸다. 수영복 2행은 틀린 행으로 적었다.
- `SM`으로 간 행 가운데 13행은 상품명이 타이츠·바이커 쇼츠·레깅스다. Design Type이 `biker_shorts`라면 `LG`가 맞다. Design Type은 이번 범위가 아니므로 오류로 세지 않았고, 다음 점검 거리로 남긴다.
- `dolphin_shorts`가 `SM`인 비공개 1행은 감사 수에 따로 적힌 행이라 변경안에 없다. 같은 규칙이 적용되므로 다음 후보에서 함께 고치는 편이 좋다.
- 표시명 1,236행은 고정 기준표의 `label`과 모두 같고, Snowflake에서 다시 센 불일치 수(공개 1,159, 비공개 77)와도 맞는다.
- 스포츠 브라 5행은 `ONTOLOGY_TERM`의 허용 아이템이 `TO` 하나라 맞다.

## 범위 확인

`rows.json` 2,959행의 전후 값을 열별로 대조했다. 상품 ID 중복은 없다. 표시명 행은 표시명만, 쇼츠와 스포츠 브라 행은 아이템만 바뀌었다. 사진 판정 행에서 바뀐 열은 아이템, Design Type(표시명 포함), `sole_type`, `visible_material`, `fit`, `silhouette`뿐이고 각 검사의 대상 열과 맞는다. 유지·보류 행의 값은 바뀌지 않았다. 지시 범위 밖의 변경은 찾지 못했다.

## 검수의 한계

사진은 상품마다 대표 사진 한 장만 보았다. 플랫폼 속성만 지운 167행, `CHUNKY`→`RUNNER` 225행, `CHUNKY` 유지 380행은 40행씩만 보았으므로 표본 밖에 틀린 행이 더 있을 수 있다. 보류 행도 표본만 보았다.
