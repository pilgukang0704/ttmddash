# 독립 감사에서 나온 어긋남 정리 — 출처별 Codex 지시서

- 작성: claude(TMD 총괄), 2026-12-27
- 근거: `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\70_independent_audit_1227.md`(먼저 읽는다. 자기 출처의 절과 "출처 사이" 절만 읽으면 된다)

**사용자 지시(2026-12-27)**: 라벨 정합성 검토를 다 될 때까지 끝까지 한다. 사진 판정은 Codex가 하고 총괄이 지시하고 검토한다.

허브 점검 뷰는 폐기 속성만 보여 준다. 기준표와 적재 값을 직접 대조했더니 키 이름은 모두 맞지만, 같은 옷을 출처마다 다른 아이템이나 다른 용어로 넣은 곳이 있었다. 이 지시서는 그 가운데 규칙이 이미 정해져 있어 지금 고칠 수 있는 것만 다룬다. 사용자 결정이 필요한 것(`track_pants`, `parka`, `mule` 등의 아이템 배정)은 손대지 않는다.

## 공통 규칙 (사용자 확정)

- 겉면이 폴라플리스나 보아(뽀글이)이고 앞이 열리는 자켓·후드 집업은 아이템 `FD`, Design Type `fleece_jacket`이다. 머리로 뒤집어써 입는 풀오버는 `FD`가 아니라 `MT`나 `HD`다.
- 겉면이 일반 스웨트 원단이고 안쪽만 기모인 옷은 `FD`가 아니다. 소재 라벨 `visible_material.fleece`가 붙어 있다는 것만으로 `FD`로 옮기지 않는다. 사진에서 겉면을 본다.
- 털이 길게 누운 퍼(인조 포함)는 `fur_jacket`·`fur_coat`이다. 짧고 곱슬한 보아 파일은 퍼가 아니다. `teddy_bear_coat`에 소재 `fur`가 붙은 행은 사진으로 둘 중 무엇인지 가른다.
- 뒷모습이나 흐린 사진은 앞쪽 단서가 있으면 채우고, 없으면 정하지 않는다.
- 기준표·규칙 파일·판정 엔진은 바꾸지 않는다. 새 용어를 만들지 않는다. 이번에 다루는 열 외의 라벨은 바꾸지 않는다.
- 사진만으로 가를 수 없는 행은 억지로 정하지 않는다. 지금 값을 그대로 두고 `ambiguous.json`에 식별자, 사진 경로, 후보 값, 까닭을 남긴다. 총괄이 사용자 결정 화면으로 만든다.
- 감사의 행 수는 2026-12-27 Snowflake 기준이다. 실제 자료에서 다시 세어 다르면 까닭을 적고 실제 수로 진행한다.

## Brand

정기 수집과 자동 공개가 돌고 있을 수 있다. 로그로 끝난 것을 확인하기 전에는 후보를 만들지 않고 판정과 표 작성까지만 한다.

1. 기계 수정: 쇼츠 86행을 `routing.shorts_routes`대로, `TK × top_shirt.sports_bra` 비공개 5행을 `TO`로, 표시명 1,236행을 기준표 표시명으로 바꾼다.
2. 사진 재판정:
   - `FD`인데 Design Type이 옛 용어인 237행(`zip_front_jacket` 169, `hood_zip_up` 42, `snap_front_jacket` 14, `blouson_jacket` 4 등). 겉면이 폴라플리스·보아이면 `fleece_jacket`으로, 아니면 아이템을 규칙에 맞게 되돌린다.
   - 소재가 `fleece`·`sherpa`인 앞여밈 자켓인데 `FD`가 아닌 12행, `fleece_jacket`인데 소재가 빈 2행.
   - `teddy_bear_coat`에 소재 `fur`인 62행.
   - `puffer_jacket`이 `PD`인 109행(`routing.puffer_vs_liner`의 충전 부피 기준), `quilted_liner_jacket`이 `DJ`인 행, `hood_zip_up`이 `TR`·`FD`가 아닌 17행, `bomber_jacket`이 `DJ`·`PD`·`FD`인 행.
   - 플랫폼 밑창: `sole_type.platform`이 붙었는데 `CHUNKY`가 아닌 293행, `CHUNKY`인데 `sole_type.platform`이 없는 12행, `performance_runner`가 `CHUNKY`인 행. 다른 출처는 `performance_runner`의 93~100%를 `RUNNER`로 넣는다. 밑창 두께를 사진으로 다시 보고 규칙 `routing.chunky_sneaker_platform`대로 속성과 아이템을 함께 맞춘다. 기계로 한쪽에 맞추지 않는다.
   - 69번 지시서 밖의 공개 폐기 속성 2행(`91359ace9062667f`, `bf6c3b996c65c253`).
3. 69번 지시서의 99행과 이번 결과를 한 후보로 묶는다. 공개와 적재는 하지 않는다. 총괄이 사진을 대조한 뒤 실행한다.
4. 보고: `handoff/2026-12-24_label-standard/19_codex_report.md`.

## 무신사

1. 기계 수정: 폐기 Design Type 비공개 3행(`flight_jacket`은 `bomber_jacket`, `sheath_skirt`는 `column_skirt`).
2. 사진 재판정: 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 `FD`가 아닌 공개 86행, `teddy_bear_coat`에 소재 `fur`인 공개 20행.
3. MLB 라벨 대응 표는 이번에 손대지 않는다(사용자 결정 대기).
4. 결과를 후보로 만들고 검사한다. 공개와 Snowflake 적재는 하지 않는다. 총괄이 검토한 뒤 지시한다.
5. 보고: `handoff/2026-12-27_audit-followup/01_codex_report.md`.

## RedNote

1. 사진 재판정: 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 `FD`가 아닌 75행, `teddy_bear_coat`에 소재 `fur`인 58행.
2. 결과를 다음 게시 후보로 만들고 공개 검증기까지 돌린다. 게시와 Snowflake 적재는 하지 않는다. 총괄이 검토한 뒤 지시한다.
3. 보고: `handoff/2026-12-27_audit-followup/01_codex_report.md`.

## Trend

1. 사진 재판정: 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 `FD`가 아닌 177행, `teddy_bear_coat`에 소재 `fur`인 321행.
2. 수정은 `vlm_flow.py`가 허용하는 정정 경로로만 한다. 사용자 확정·승인·확인 대기 63행의 값은 바꾸지 않는다(대상에 들어 있으면 빼고 목록에 적는다). 새 수집은 하지 않는다.
3. 결과를 공개 후보로 만들고 공개 validator까지 돌린다. S3 공개와 Snowflake 적재는 하지 않는다. 총괄이 검토한 뒤 지시한다.
4. 보고: `handoff/2026-12-27_audit-followup/01_codex_report.md`.

## 보고서에 넣을 것 (공통)

- 항목별 처리 수: 바꿈, 그대로 둠(지금 값이 맞음), 애매함.
- 행별 전후 값과 사진 경로가 든 파일 위치. 총괄이 사진 묶음을 만들어 대조할 수 있게 사진의 로컬 경로를 넣는다.
- 후보 경로와 검사 결과(바뀐 행이 대상 안에만 있는지, 새 어휘 불일치 0, 수 감소 없음).
- 총괄이 실행할 공개·적재 명령.
- 끝나면 지시서 사본과 보고서를 로컬 커밋한다(푸시 금지).
