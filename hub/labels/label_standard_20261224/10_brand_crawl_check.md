# Brand 수집 설정 점검 (2026-12-24, 읽기 전용)

- 조사: TMD Claude가 맡긴 조사 담당(Opus 5.6). Brand 저장소 파일과 3라운드(12/7~12/10) 기록을 읽었다. 수집·네트워크 요청은 하지 않았다. 사이트의 지금 상태는 확인하지 않았다.
- 결론: **세팅을 손봐야 한다.** 3라운드에서 갱신되지 못한 브랜드의 큰 몫은 사이트 차단이 아니라 목록 판독기 설정 누락, Chrome 연결, 85% 관문 때문이다.

## 1. 3라운드 결과 (등록 38개 브랜드)

| 결과 | 수 | 브랜드 |
|---|---:|---|
| 신규 공개 | 11 | New Balance, Alo Yoga, Sporty & Rich, Prada, Mardi Mercredi, lululemon, Valentino, Moncler, Foeto, Kailas, Grove (합계 3,927행) |
| 목록은 읽었으나 신규 공개 0 | 8 | FILA Korea, San San Gear, Beneunder, Bittercells, MO&Co, Louis Vuitton, Aritzia, Adidas |
| 목록을 끝내지 못함 | 19 | Dunst, Matin Kim, The Barnnet, Arc'teryx, Loewe, Miu Miu, KOLON SPORT, Nike, Adanola, Vuori, Blue Monte, Raive, Dior, On Running, TTUDEMENT, Chanel, CELINE, Salomon, DESCENTE |

마지막 수집은 12/10, 마지막 공개는 12/11(CHUNKY 재분류, 새 수집 아님)이다. 오래 멈춘 브랜드: DESCENTE·Salomon(7/25), CELINE(7/26), Adanola(두 라운드 모두 공개 없음).

## 2. 원인

| 원인 | 브랜드 | 설명 |
|---|---|---|
| 판독기·주소 설정 | Dunst, Matin Kim, The Barnnet, Arc'teryx, Loewe, Miu Miu, KOLON SPORT, Vuori, Blue Monte | 사이트는 정상 응답했는데 상품 카드를 0개로 읽었다. 판독기(`adapter`)가 지정되지 않아 기본값으로 읽은 탓이다. 차단 신호는 없었다 |
| Chrome 연결 | Adanola, Nike 등 | 수집 도중 Chrome 연결이 끊겼다 |
| 85% 관문 | Adidas, Aritzia, Dior, LV, MO&Co, Moncler, Prada, Raive, On Running | 직전 상품 수의 85%를 못 읽으면 공개하지 않는다. 단종 상품이 분모에 남아 다음에도 미달하기 쉽다 |
| 원본 사진 저장 | Bittercells(166건), Louis Vuitton(476건) | Chrome이 사진을 보여 주지만 원본을 저장하지 못했다 |
| 사진 크기 기준 | Aritzia(600px), Beneunder(300px), MO&Co(480px) | 짧은 변 640px 기준 미달 |
| 사이트 제한 | Chanel·Adidas(접근 거부), CELINE(403), Salomon·San San Gear·Kailas·Sporty & Rich·MO&Co(429), DESCENTE·On Running(robots 금지) | 사이트가 막았거나 요청이 많다고 답했다 |

## 3. 지금 바로 걸리는 문제

`~/.codex/config.toml`의 Chrome 연결 도구(`node_repl`) 경로가 Codex 앱 `26.1212.2500.0` 폴더를 가리킨다. 조사 담당은 이 파일이 없고 설치본은 `26.1218.5643.0`이라고 보고했다. Codex 앱이 업데이트될 때마다 생기는 문제이고 3라운드에도 같은 일이 있었다. 38개 중 35개 브랜드가 Chrome으로 목록을 읽으므로, 고치지 않으면 수집이 시작되지 않을 가능성이 높다.

## 4. 정기 수집

없다. 예약 작업도 실행용 bat도 없다. 사용자가 승인하고 Codex 창을 열어야 돈다.

## 5. 손볼 것 (효과 순)

| 순서 | 바꿀 것 | 풀리는 브랜드 | 사용자 결정 |
|---|---|---|---|
| 1 | Chrome 연결 도구 경로를 지금 설치본으로 고치고, 라운드 시작 전에 경로를 점검한다 | Chrome을 쓰는 35개의 전제 | 설정 파일 수정 승인 |
| 2 | 카드 0개인 브랜드에 판독기와 페이지 방식을 지정한다. 카드가 0개면 첫 경로에서 멈추게 한다 | Dunst, Matin Kim, The Barnnet, Arc'teryx, Loewe, Miu Miu, KOLON SPORT | 불필요 |
| 3 | 3라운드 전용으로 묶인 "85% 미달이면 신규만 공개, 이탈은 보류"를 모든 라운드에서 쓰게 한다 | Adidas, Aritzia, LV, MO&Co, Moncler, Prada, Raive, Dior | 상시 규칙으로 둘지 |
| 4 | 공식 이미지 주소로 원본을 받는 방식을 1건 시험한 뒤 적용한다 | Bittercells. LV는 별도 | 640px 기준을 낮출지 |
| 5 | 429가 난 사이트의 요청 간격을 2배로 하고, 목록에 값이 있으면 상세를 열지 않는다 | San San Gear, Sporty & Rich, Kailas, MO&Co | 불필요 |
| 6 | Chrome이 끊기면 멈춘 경로부터 잇게 한다 | Nike, Adanola, Vuori, Blue Monte | 불필요 |
| 7 | 막힌 사이트의 방침을 정한다 | Chanel, Adidas, Salomon, CELINE, DESCENTE, On Running, TTUDEMENT | 필요 |
| 8 | 오래된 문서(`AGENTS.md` 규칙 v4, `REBOOT_HANDOFF.md`, `CLAUDE.md`)를 정리한다 | 전체 | 불필요 |

차단을 우회하는 방법은 쓰지 않는다. 요청 간격 준수, 공식 사이트맵·피드, 사용자 Chrome처럼 사이트 규칙 안의 방법만 쓴다.

## 6. 순서

오늘 라벨 작업의 공개가 끝난 뒤 1 → 2 → 3을 고치고, 브랜드마다 첫 경로 하나만 시험한 다음 새 라운드를 연다. Brand 작업 폴더에 라벨 작업의 미커밋 변경이 있어 수집 설정 수정은 그 뒤에 한다.

## 7. 사용자 결정 (2026-12-24)

| 번호 | 결정 | 상태 |
|---|---|---|
| 1 | Chrome 연결 도구 경로를 지금 설치본으로 바꾼다 | **완료.** `~/.codex/config.toml`의 경로 6곳을 26.1212 → 26.1218.5643.0으로 바꿨다. 바꾸기 전 파일은 `config.toml.bak_20261224`로 두었다. 새 경로의 파일이 있는 것까지 확인했고, Chrome이 실제로 연결되는지는 수집을 시험할 때 확인한다 |
| 2 | 85%에 미달해도 신규 상품은 공개한다(상시 규칙) | 수집 설정 작업에서 반영 |
| 3 | 사진 크기 기준(640px)을 낮춰서 받는다 | 수집 설정 작업에서 반영. 낮춘 기준으로 받은 사진은 크기를 기록해 둔다 |
| 4 | CELINE, DESCENTE는 허용된 경로를 다시 찾는다 | 수집 설정 작업에서 조사. 공식 사이트맵, 공식 피드, robots가 허용하는 경로만 본다 |
| 5 | 정기 실행을 한다. 밤 12시쯤 | **매일 밤 12시**(사용자 확정). 설정을 고치고 시험 수집이 통과한 뒤 예약한다 |

수집 설정 작업은 Brand 폴더의 라벨 작업 변경이 공개된 뒤에 시작한다.
