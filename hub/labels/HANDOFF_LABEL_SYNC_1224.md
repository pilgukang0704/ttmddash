# 라벨링 엔진 동기화 정리 — 새 세션 인계 (2026-12-24)

- 작성: TMD Claude, 2026-12-24
- 사용자 요청(12/24): Trend·TMD·Brand·무신사·티몰 등 라벨링 엔진을 쓰는 에이전트끼리 맞추는 일과 변경 사항을 주고받는 방식을 한 번에 정리한다.
- 이 문서는 새 세션이 처음 읽을 파일이다. 아래 "지금 상태"는 12/24에 파일을 훑어 적었고, 숫자는 새 세션에서 다시 조회해 확인한다.

## 1. 라벨링 엔진을 쓰는 에이전트

| 에이전트 | 폴더 | 받는·보내는 알림 폴더 | 라벨링 엔진과의 관계 |
|---|---|---|---|
| Trend | `Trend_dashboard/` | `Trend_dashboard/handoff/` | 기준표(ontology)·라벨링 규칙의 원본을 만든다. Snowflake `IG_TREND_POST`·`IG_TREND_ITEM`에 올린다 |
| TMD 허브(이 저장소) | `Total_Merchandising_Dashboard/hub/labels/` | `hub/labels/brand_alignment_20261207/` | 원본 SHA를 `pinned_sources.json`에 고정하고, 묶음표(label_map_v4)를 만들어 Snowflake `LABEL_MAP`·`LABEL_RULE`·`ONTOLOGY_TERM`에 적재한다. `V_LABEL_ALIGNMENT_GAP`으로 어긋남을 본다 |
| 카테고리 AI(이 저장소) | `category_ai/v3/` | — | 허브 뷰와 무신사·Brand·Trend 자료를 읽어 페이지를 만든다. 라벨이 바뀌면 자료·인용을 다시 대조한다 |
| Brand | `Brand_crawling/` | `Brand_crawling/handoff/` | 경쟁 브랜드 상품을 같은 기준표로 판정해 공개한다 |
| 무신사 | `Musinsa_rank/` | `Musinsa_rank/handoff/` | 무신사 상품을 VLM으로 판정한다. 규칙 버전은 Trend 새 버전에 한 번에 맞춘다 |
| 티몰 | `Musinsa_rank/Tmall_rank/` | `Musinsa_rank/Tmall_rank/handoff/` | 티몰 상품 판정. 12/21에 Trend 규칙 알림(`2026-12-21_trend-rules/`)을 받았다 |
| RedNote | `Rednote_dashboard/` | `Rednote_dashboard/handoff/` | 샤오훙수 자료. Trend 규칙 v7 알림 대상이다 |

## 2. 지금 주고받는 방식과 문제

- 각 에이전트가 자기 `handoff/날짜_주제/` 폴더에 알림 파일을 쓰고, 사용자가 받는 쪽 에이전트에게 파일 경로를 직접 전달한다.
- 문제 1: 받는 쪽이 어느 알림을 처리했는지 한곳에 남지 않는다. 처리 여부는 각자의 회신 파일이나 메모리에만 있다.
- 문제 2: 기준 버전(기준표 SHA·규칙 버전)이 에이전트마다 다르게 적혀 있다. 예: Brand 문서에는 규칙 v3, 무신사 문서에는 v2, 허브 고정값은 v6(`a1042aa5…`), Trend 최신은 v7(`b8bf2811…`).
- 문제 3: 사용자가 알림을 일일이 옮겨야 한다.

## 3. 처리 안 된 알림 (12/24 기준)

1. **Trend → TMD (`Trend_dashboard/handoff/2026-12-21_agent-notices/01_to_tmd.md`)**
   - ① 확인 조회: `IG_TREND_POST`·`IG_TREND_ITEM`의 최신 SYNC_ID가 `20261221_071344`이고 행 수가 POST 5,298·ITEM 190,919인지 조회해 Trend에 알린다. 읽기 전용이다.
   - ② 규칙 v7 반영: `load_label_tables.py --pin`으로 `trend_rules`를 `b8bf28119ddd942953ad3d9fe1d063aaffb31fc1cbb35277d290a4689dd9d3d1`로 바꾸고 `--apply`로 LABEL_RULE을 다시 적재한다. 규칙 수는 82개에서 90개로 는다. 카테고리 AI 작업이 끝나 지금 해도 된다. 끝나면 GAP 0을 확인하고 커밋한다.
   - ③ 다음 Trend sync에는 Base 교체 4건(DJ→PD 1, TOTE BAG→HOBO BAG 1, SUMMER SHOES→DRESS SHOES 2)이 들어온다. 새 SYNC_ID 알림이 오면 GAP을 확인하고 카테고리 AI 페이지 인용을 대조한다.
2. 무신사·Brand·RedNote·티몰이 규칙 v7 알림을 처리했는지는 각 폴더의 최신 회신 파일에서 확인해야 한다(확인 필요).
3. Brand 라이프스타일 정의(`Brand_crawling/handoff/2026-12-15_lifestyle-definition/`)가 TMD에 반영돼야 하는지 확인 필요.

## 4. 새 세션에서 할 일 (순서도)

```
[각 handoff 폴더의 12/11 이후 파일 읽기]
        ↓
[에이전트별 "지금 쓰는 기준 버전" 표 만들기 — 기준표 SHA · 규칙 버전 · 마지막 sync ID]
        ↓
[처리 안 된 알림 목록 만들기]
        ↓
[TMD가 할 일 먼저 처리 — 규칙 v7 고정·적재 · Trend sync 확인 · GAP 조회]
        ↓
[주고받는 방식 정리안 → 사용자 확인]
   예: 공용 게시판 파일 하나(누가 무엇을 바꿨는지·받는 곳·처리 여부)
       + 기준 버전을 Snowflake 한 표에서 읽기
        ↓
[각 에이전트에 보낼 알림 파일 작성 → 사용자가 전달]
```

## 5. 확인 도구

- `python hub/labels/load_label_tables.py` (인자 없음 = 확인만), `--pin`, `--apply`
- `python hub/labels/build_label_map_v4.py`
- Snowflake 조회: `FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP`, `LABEL_RULE`, `LABEL_MAP`, `ONTOLOGY_TERM`, `IG_TREND_POST`·`IG_TREND_ITEM`의 SYNC_ID. 조회만 한다.

## 6. 지킬 것

- 다른 에이전트 저장소의 파일은 읽기만 한다. 알림은 이 폴더나 그쪽이 정한 handoff 폴더 규칙대로 쓴다.
- Snowflake는 SELECT만 쓴다. 적재는 `load_label_tables.py --apply`로만 한다.
- 다른 세션이 쓰는 미커밋 파일(`hub/README.md`, `hub/plan/`, `hub/portal/`, `hub/registry/*`, `FNF_DATA_PROJECT_CONTEXT.md`, `hub/sql/views/*`)은 건드리지 않는다.
- 커밋·푸시는 사용자가 말할 때만 한다.
