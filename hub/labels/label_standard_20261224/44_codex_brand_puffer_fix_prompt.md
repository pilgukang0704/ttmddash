# Brand 낮 수집 후보 — 충전재 재킷 2행 재판정 (TMD 검토 결과)

TMD Claude가 `handoff/2026-12-24_crawl-settings/daytime_admission_rows.json`의 신규 147행 중 70행을 사진으로 확인했다. 68행은 사진과 맞았다. 아래 2행은 공개 전에 고친다.

| product_id | 지금 값 | 문제 |
|---|---|---|
| `a1e9970d78bc363d` (Sporty & Rich, dustin-vendome-snow-puffer-camel) | `JP / harrington_jacket` | 상품 이름이 Snow Puffer이고 근거에도 "filled-looking body"라고 적었다. 충전재가 든 재킷은 해링턴 재킷이 아니다. |
| `21b28afe5b77be86` (Sporty & Rich, dustin-vendome-snow-puffer-chocolate) | `JP / harrington_jacket` | 같은 스타일의 다른 색. 같은 문제. |

## 할 일

1. 두 행의 원본 사진을 원본 크기로 다시 열고, 공식 상품 페이지의 소재·충전재 표기(저장된 응답 안에 있으면 그것, 없으면 사진과 상품 이름)를 확인한다. 충전재가 다운이면 DJ, 다운이 아닌 충전재면 PD로 정하고, 디자인은 기준표에서 그 품목에 허용된 값 중 사진과 맞는 것을 고른다. 다운인지 아닌지 확인할 수 없으면 억지로 정하지 말고 두 행을 보류 목록으로 옮긴다.
2. 신규 147행과 사진 교체 121행 가운데 "겉에 누빔 칸이 안 보이지만 속이 채워진" 재킷이 JP·TR 등 비충전 품목에 들어간 행이 더 있는지 근거 문장(filled, padded, puffer, quilted, insulated)과 상품 주소(puffer, padded, down)로 찾아 같은 기준으로 다시 본다.
3. 바꾼 행을 반영해 스테이징, 구조 검사, 자체 감사, 투영 검사, Snowflake dry-run을 다시 돌린다. 공개와 적재는 하지 않는다.
4. `handoff/2026-12-24_crawl-settings/07_codex_report.md`에 바꾼 행(이전 값, 새 값, 근거), 추가로 찾은 행, 새 후보 행 수와 index SHA-256, 바뀐 TMD 실행 순서(바뀐 숫자만)를 적는다.

지키는 것: 가려진 사진에서 단서 하나로 다른 품목으로 옮기지 않는다. 기존 값을 비우지 않는다. 다른 행은 건드리지 않는다.
