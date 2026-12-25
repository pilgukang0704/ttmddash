# 사용자 결정 — v8 시험 판정 41장 (2026-12-25)

사용자가 `review/trend_v8_blind.html`에서 사진 41장을 보고 고른 결과다. 번호는 Trend `outputs/label_standard_v8_20261224/phase3_blind/user_review.json`의 행 번호와 같다.

## 1. 보아와 곱슬 퍼의 경계 — 가안 확정

사용자가 10장 모두 새 판정이 맞다고 골랐다. 가안이 규칙으로 확정됐다.

- 털 가닥이 낱낱이 보이지 않고 광택이 없는 뽀글이(보아·폴라플리스)는 플리스다. 힙 길이까지는 `FD / fleece_jacket`, 긴 코트는 `FD / teddy_bear_coat`.
- 곱슬한 털 가닥이 낱낱이 보이거나 광택이 보이면 퍼다. 힙 길이까지는 `FD / fur_jacket`, 그보다 길면 `FD / fur_coat`.
- 긴 보아 코트의 아이템은 CT가 아니라 FD다(38, 45번).

| 번호 | 확정값 |
|---|---|
| 5, 14, 30, 32, 63 | FD / fleece_jacket |
| 38, 45 | FD / teddy_bear_coat |
| 10 | FD / fur_coat |
| 67, 77 | FD / fur_jacket |

## 2. 사용자가 새 판정을 받아들이지 않은 7장

| 번호 | 새 판정 | 사용자 확정값 | 새 판정이 틀린 까닭 |
|---|---|---|---|
| 1 | CT / car_coat | JP / blouson_jacket (기존) | 앞과 밑단이 가려진 사진에서 코트로 옮겼다 |
| 2 | JP / biker_jacket | JP / zip_front_jacket (기존) | 비대칭 앞판 하나로 라이더로 읽었다 |
| 16 | FD / shearling_coat | CT / car_coat (기존) | 목에 보이는 파일만으로 시어링으로 읽었다. 안감 연결은 확인하지 못했다 |
| 65 | MT / 비움 | MT / half_zip_sweatshirt (기존) | 가려졌다는 이유로 기존 값을 비웠다 |
| 58 | SK / skort | DS / a_line_skirt | 스커트 아래 비친 하의를 스코트 구조로 읽었다. 데님 스커트이고 A라인이다 |
| 71 | CT / polo_coat | CT / overcoat | 라펠이 머리카락에 가렸는데 폴로 코트로 읽었다. 못 가르면 overcoat다 |
| 79 | CT / overcoat | CT / balmacaan_coat | 세운 칼라와 단순한 단추 여밈의 발마칸을 overcoat로 뭉갰다 |

## 3. 나머지 24장

사용자가 새 판정이 맞다고 골랐다. 4번(어깨에 걸친 겉옷, 비움), 23번(밑단이 화면 밖인 코트, 디자인 비움), 55번(여밈 끝이 가려진 플리스, 디자인 비움), 25번(`SK / a_line_skirt`), 53번(`DP / wide_leg_jeans`)이 여기에 든다.

## 4. 이 결정에서 뽑은 판정 원칙 (TMD Claude의 해석)

아래는 사용자가 직접 한 말이 아니고, 위 7장에서 TMD Claude가 읽은 공통점이다.

1. 일부가 가려진 사진에서 기존 디자인을 다른 아이템군으로 옮기지 않는다. 옮기려면 그 디자인의 구조 단서가 사진에 분명히 보여야 한다(1, 2, 16, 58번).
2. 기존 값과 부딪히는 단서가 보이지 않으면 기존 값을 둔다. 가려졌다는 이유만으로 기존 값을 비우지 않는다(65번).
3. 코트는 구체 유형의 단서가 보이면 그 유형으로 적는다(79번 발마칸). 단서가 가려져 못 가르면 overcoat다(71번).

## 5. 가짜 레이어드 상의 묶음 (2026-12-25, `review/rednote_mock_layered_top.html`)

- 사용자가 `mock_layered_top`을 허브 묶음 `top_shirt.blouse`(블라우스·패션 상의)에 넣기로 했다. 허브 묶음표 생성기 `build_label_map_v4.py`에 반영하고 Snowflake `LABEL_MAP`을 다시 적재했다(2,741행). TO와 DR 두 품목에 같이 들어간다.
- 사용자가 RedNote 사진 2장(`6a899eb90000000028026256_03`, `6a899eb90000000028026256_04`)은 가짜 레이어드 상의가 아니라고 표시했다. RedNote에서 사진을 다시 판정한다.
