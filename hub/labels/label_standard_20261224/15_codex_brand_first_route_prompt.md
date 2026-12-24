TMD Claude의 지시다. 수집 설정 보고서(`handoff/2026-12-24_crawl-settings/02_codex_report.md`)를 검토했고 `--check`(READY)와 `--plan`을 직접 돌려 확인했다. 이번 실행은 네트워크가 열려 있다. 사용자가 Brand 수집을 다시 돌릴 수 있게 세팅하라고 했으므로(2026-12-24), 시험 수집을 한다.

## 할 일

1. 새 라운드를 저장소 절차대로 연다. 기준 공개본은 오늘 TMD가 공개·적재한 `output/brand_rounds/2026-12-24-label-standard/staged/section1d`다(S3·CloudFront 확인 통과, Snowflake SYNC `20261224_182331_be081c23`, 65,615행). `release_receipt.json`이 필요하면 TMD가 실행한 이 결과와 네가 직접 확인한 값(공개 index SHA, Snowflake 행 수)으로 절차에 맞게 만든다. 확인하지 못한 값은 적지 않는다.
2. 브랜드마다 **첫 경로 하나만** 시험한다(`brand_daily_collection.py --first-route --brand <이름>`). HTTP 브랜드부터 하고, Chrome 브랜드는 이 세션에서 Chrome 확장(`node_repl`)이 연결되면 순서대로 한다. 연결되지 않으면 원인(경로, 확장 미연결, 권한)을 정확히 적고 Chrome 브랜드는 건너뛴다. `~/.codex/config.toml`은 고치지 않는다.
3. 요청 간격과 하루 한도, 403·429·챌린지에서 멈추는 규칙을 그대로 지킨다. 막히면 그 브랜드는 거기서 끝낸다. 차단을 우회하지 않는다. Chanel·Adidas·Salomon은 요청하지 않는다. CELINE·DESCENTE는 robots 한 건만 읽고 결과를 적는다. TTUDEMENT는 무신사 예외가 승인되지 않았으므로 요청하지 않는다.
4. 첫 경로를 넘어서는 본 수집, 사진 판정, 공개, Snowflake 적재, 예약 작업 등록은 하지 않는다.
5. 시험에서 드러난 판독기·주소 오류는 작게 고치고 같은 브랜드를 한 번만 다시 시험한다.

## 보고

`handoff/2026-12-24_crawl-settings/03_codex_report.md`: 브랜드별 표(방식, 첫 경로 결과: 카드 수 또는 멈춘 이유, 12/10 대비 풀렸는지), Chrome 연결 상태와 `codex exec`로 띄운 세션에서 Chrome 수집이 되는지(매일 밤 12시에 사람 없이 돌릴 수 있는 범위를 판단할 근거), 남은 문제, 다음에 본 수집을 시작하는 명령. 핵심만 짧게 답하고 멈춘다.
