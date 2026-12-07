# Total Merchandising Agent — 허브

FNF_DATA의 에이전트들을 한 페이지로 모으고(P0), 공통 라벨로 연결해 차기 시즌 제안까지 만드는(P1~P3) 총괄 에이전트.

- 포털: https://static-dashff.fnf.co.kr/mlb_ax/total_merchandising_agent/index.html
- 통합 계획: https://static-dashff.fnf.co.kr/mlb_ax/total_merchandising_agent/plan/index.html
- 허브 테이블: `FNF.ORG_MLB_AX.TMD_HUB_SIGNAL` (`sql/tmd_hub_signal.sql`)
- 매주 월 07:30 작업 스케줄러 `TMD_hub_weekly` → `run_hub_weekly.bat` (로그 `log/hub_run.log`)

> CloudFront는 폴더 주소(`.../`)에 index.html을 붙여주지 않는다. 링크는 항상 `.../index.html`.

## 실행
```
venv_py311\Scripts\python.exe -X utf8 Total_Merchandising_Dashboard\hub\hub_run.py                               # 포털만 만들기(로컬 확인)
venv_py311\Scripts\python.exe -X utf8 Total_Merchandising_Dashboard\hub\hub_run.py --capture --snowflake --publish # 매주 실행과 동일
```

## 에이전트 추가 = 등록 카드 한 장
`registry/agents/<id>.json` 파일 하나를 추가하면 다음 실행 때 포털·상태판·허브 테이블에 들어간다.

| 필드 | 뜻 | 예 |
|---|---|---|
| `id` · `name` · `team` | 식별자 · 화면 이름 · 담당 팀 | `sourcing_quality` · 통합 품질관리 · 소싱 |
| `group` | `guide` / `market` / `internal` / `plan` / `team` | `team` |
| `cadence` | `weekly`(스케줄러) / `manual` / `fixed` / `received` / `realtime` | `weekly` |
| `task` · `schedule` | 작업 스케줄러 이름 · 표시 시간 (weekly일 때) | `Musinsa_rank_weekly` · 월 06:50 |
| `url` | `{"type":"fixed","value":...}` 또는 해시 배포 주소 `{"type":"log_hash","log":"<로그 glob>","project":"<pages 프로젝트>"}` | |
| `freshness` | 갱신 시각을 볼 파일 `{"glob": "..."}` 또는 `{"log": "..."}` (FNF_DATA 기준 경로) | |
| `stale_days` | 이 일수가 지나면 "확인 필요" | 8 |
| `img` | `auto`(매주 캡처) / `파일명.jpg`(portal/img 고정) / `none` | `auto` |
| `keys` | 허브 연결 키: `ITEM_CODE` `ISO_WEEK` `DESIGN_TYPE` `ATTR_TERM` `LIFESTYLE5` | |
| `output` · `hub` | 결과물 위치 · 허브에 주는 것/받는 것 | |

## 구성
- `hub_run.py` 상태 수집 → 캡처 → 포털(`portal/`) → Snowflake → S3
- `sf.py` Snowflake 서비스 계정 접속(비밀값은 Report/HTML_Dashboard/.env · Musinsa_rank/.env에서 읽음, 복사 안 함)
- `portal/` 생성물(index.html · status/latest.json · registry/agents.json · reports/weekly-ai-report.html · img/)
- 계획서 원본은 `_build/hub_plan/` (`publish_s3.py`로 plan/ 에 올림)
