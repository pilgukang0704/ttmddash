# 74. 기준표와 묶음표 정리안

2026-12-27에 조회한 값으로 썼다. 이 문서는 계획이며 표와 원본 파일은 바꾸지 않았다. 근거 감사 보고서는 같은 폴더의 `70_independent_audit_1227.md`다.

"바로 적용 가능"은 사용자 결정이 있어 답이 정해진 것이다. 티몰 코드만은 사용자 결정 대신 공통 코드와 이름이 같은지로 나눴다. "쓰는 행"은 네 출처의 비공개 행까지 센 수다.

| 대상 | 전체 | 바로 적용 가능 | 결정 필요 |
|---|---:|---:|---:|
| `LABEL_MAP`의 폐기 용어 조합 | 27 | 22 | 5 |
| `LABEL_MAP`의 허용 아이템 밖 조합 | 52 | 12 | 40 |
| `LABEL_MAP`에 빠진 조합 | 1 | 0 | 1 |
| `fleece_jacket`의 임시 문구 | 2곳 | 2곳 | 0 |
| `ITEM_CODE_XWALK`에 없는 티몰 코드 | 27 | 16 | 11 |

## 1. 폐기 용어 조합 27건

"제외"는 `LABEL_MAP`에 싣지 않는다는 뜻이다. `JP × flight_jacket` 1행과 `SK × sheath_skirt` 2행은 무신사 비공개 행이 아직 쓴다. `72_codex_audit_followup_prompt.md`의 기계 수정이 끝난 뒤 제외한다.

| 번호 | 아이템 | 용어 | 지금 값(파일 · 묶음) | 바꿀 값 | 까닭 | 쓰는 행 | 구분 |
|---:|---|---|---|---|---|---:|---|
| 1 | CT | `design_type.coat.greatcoat` | v3 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 2 | DJ | `design_type.coat.greatcoat` | v1 · `dj.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 3 | FD | `design_type.coat.greatcoat` | v2 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 4 | JP | `design_type.coat.greatcoat` | v3 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 5 | PD | `design_type.coat.greatcoat` | v2 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 6 | WJ | `design_type.coat.greatcoat` | v3 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 7 | CT | `design_type.coat.topcoat` | v3 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 8 | DJ | `design_type.coat.topcoat` | v1 · `dj.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 9 | FD | `design_type.coat.topcoat` | v2 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 10 | JP | `design_type.coat.topcoat` | v3 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 11 | PD | `design_type.coat.topcoat` | v2 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 12 | WJ | `design_type.coat.topcoat` | v3 · `outer.coat_shape` | 제외 | 사용자 결정 9번: 쓰지 않는다. 대체 용어 없음 | 0 | 바로 적용 가능 |
| 13 | DD | `design_type.dress.chemise_dress` | v4 · `dress.casual` | 제외. `shift_dress` 조합이 이미 있음(권고) | 기준표가 폐기하고 대체 용어를 두었다. 사용자 결정 기록은 찾지 못했다 | 0 | 결정 필요 |
| 14 | OP | `design_type.dress.chemise_dress` | v4 · `dress.casual` | 제외. `shift_dress` 조합이 이미 있음(권고) | 기준표가 폐기하고 대체 용어를 두었다. 사용자 결정 기록은 찾지 못했다 | 0 | 결정 필요 |
| 15 | DD | `design_type.dress.cheongsams` | v4 · `dress.fitted` | 제외. `qipao_dress` 조합이 이미 있음(권고) | 기준표가 폐기하고 대체 용어를 두었다. 사용자 결정 기록은 찾지 못했다 | 0 | 결정 필요 |
| 16 | OP | `design_type.dress.cheongsams` | v4 · `dress.fitted` | 제외. `qipao_dress` 조합이 이미 있음(권고) | 기준표가 폐기하고 대체 용어를 두었다. 사용자 결정 기록은 찾지 못했다 | 0 | 결정 필요 |
| 17 | DJ | `design_type.jacket.flight_jacket` | v1 · `dj.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 18 | DK | `design_type.jacket.flight_jacket` | v3 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 19 | FD | `design_type.jacket.flight_jacket` | v2 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 20 | JK | `design_type.jacket.flight_jacket` | v3 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 21 | JP | `design_type.jacket.flight_jacket` | v3 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 1 | 바로 적용 가능 |
| 22 | PD | `design_type.jacket.flight_jacket` | v2 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 23 | TR | `design_type.jacket.flight_jacket` | v3 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 24 | WJ | `design_type.jacket.flight_jacket` | v3 · `outer.jacket_shape` | 제외. `bomber_jacket` 조합이 이미 있음 | 사용자 결정 1번: `bomber_jacket`로 합친다 | 0 | 바로 적용 가능 |
| 25 | OP | `design_type.jumpsuit.pinafore_dress` | v4 · `jumpsuit.overall` | 제외. `jumper_dress` 조합이 이미 있음(권고) | 기준표가 폐기하고 대체 용어를 두었다. 사용자 결정 기록은 찾지 못했다 | 0 | 결정 필요 |
| 26 | DS | `design_type.skirt.sheath_skirt` | v3 · `skirt.straight` | 제외. `column_skirt` 조합이 이미 있음 | 사용자 결정 12번: `column_skirt`로 합친다 | 0 | 바로 적용 가능 |
| 27 | SK | `design_type.skirt.sheath_skirt` | v3 · `skirt.straight` | 제외. `column_skirt` 조합이 이미 있음 | 사용자 결정 12번: `column_skirt`로 합친다 | 2 | 바로 적용 가능 |

## 2. 허용 아이템 밖 조합 52건

52건 모두 쓰는 행이 0행이다. 그래서 제외해도 라벨이 연결을 잃지 않는다. TP 27건은 하나로 묶어 결정하면 된다.

| 번호 | 아이템 | 용어 | 지금 값(파일 · 묶음) | 바꿀 값 | 까닭 | 쓰는 행 | 구분 |
|---:|---|---|---|---|---|---:|---|
| 1 | DK | `design_type.jacket.snap_front_jacket` | v4 · `outer.jacket_shape` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: JP, PD, FD, DJ | 0 | 결정 필요 |
| 2 | DR | `design_type.top_shirt.button_front_shirt` | v4 · `top_shirt.shirt` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: WS | 0 | 결정 필요 |
| 3 | DRESS SHOES | `design_type.shoe.sandal_boot` | v4 · `shoe.boot` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: CHUNKY, SUMMER SHOES | 0 | 결정 필요 |
| 4 | ETC ACC | `design_type.bag.small_drawstring_pouch` | v4 · `bag.pouch` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: POUCH | 0 | 결정 필요 |
| 5 | ETC ACC | `design_type.bag_accessory.bag_charm` | v4 · `bag_accessory.charm` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: KEYRING | 0 | 결정 필요 |
| 6 | ETC ACC | `design_type.scarf_belt.neck_gaiter` | v4 · `scarf_belt.scarf` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: MUFFLER | 0 | 결정 필요 |
| 7 | FD | `design_type.scarf_belt.neck_gaiter` | v4 · `scarf_belt.scarf` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: MUFFLER | 0 | 결정 필요 |
| 8 | FD | `design_type.sweater.half_zip_sweater` | v4 · `sweater.collar` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: KP | 0 | 바로 적용 가능 |
| 9 | FD | `design_type.top_shirt.classic_t_shirt` | v4 · `top_shirt.tee` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: HD, MT, RS, TS, TO, PQ, TK, WS, DR, BS | 0 | 바로 적용 가능 |
| 10 | FD | `design_type.top_shirt.collared_sweatshirt` | v4 · `top_shirt.sweatshirt` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: MT | 0 | 바로 적용 가능 |
| 11 | FD | `design_type.top_shirt.crewneck_sweatshirt` | v4 · `top_shirt.sweatshirt` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: HD, MT, RS, TS, TO, PQ, TK, WS, DR, BS | 0 | 바로 적용 가능 |
| 12 | FD | `design_type.top_shirt.hoodie` | v4 · `top_shirt.hoodie` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: HD, MT, RS, KP, TS, TO, PQ, TK, WS, DR, BS | 0 | 바로 적용 가능 |
| 13 | FD | `design_type.top_shirt.mockneck_sweatshirt` | v4 · `top_shirt.sweatshirt` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: HD, MT, RS, TS, TO, PQ, TK, WS, DR, BS | 0 | 바로 적용 가능 |
| 14 | FD | `design_type.top_shirt.mockneck_tee` | v4 · `top_shirt.tee` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: TS | 0 | 바로 적용 가능 |
| 15 | FD | `design_type.top_shirt.raglan_t_shirt` | v4 · `top_shirt.tee` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: HD, MT, RS, TS, TO, PQ, TK, WS, DR, BS | 0 | 바로 적용 가능 |
| 16 | FD | `design_type.top_shirt.v_neck_sweatshirt` | v4 · `top_shirt.sweatshirt` | 제외 | 사용자 결정: 플리스라도 머리로 입는 옷은 FD가 아니다. 허용 아이템: HD, MT, RS, TS, TO, PQ, TK, WS, DR, BS | 0 | 바로 적용 가능 |
| 17 | LG | `design_type.shorts.skort` | v3 · `shorts.short` | 제외 | 사용자 결정: `skort`의 아이템은 SK다. 허용 아이템: SK | 0 | 바로 적용 가능 |
| 18 | LINER | `design_type.shoe.tennis_shoe` | v4 · `shoe.sneaker` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: CHUNKY, SNEAKERS | 0 | 결정 필요 |
| 19 | SM | `design_type.pants.culottes` | v4 · `pants.wide` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 20 | SM | `design_type.shorts.skort` | v3 · `shorts.short` | 제외 | 사용자 결정: `skort`의 아이템은 SK다. 허용 아이템: SK | 0 | 바로 적용 가능 |
| 21 | SNEAKERS | `design_type.shoe.molded_recovery_slip_on` | v4 · `shoe.sandal` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: CHUNKY, SUMMER SHOES | 0 | 결정 필요 |
| 22 | SP | `design_type.shorts.skort` | v3 · `shorts.short` | 제외 | 사용자 결정: `skort`의 아이템은 SK다. 허용 아이템: SK | 0 | 바로 적용 가능 |
| 23 | SUN CAP | `design_type.headwear.neck_flap_cap` | v4 · `headwear.bucket_sun` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: ETC CAP | 0 | 결정 필요 |
| 24 | TK | `design_type.top_shirt.basketball_jersey` | v4 · `top_shirt.sleeveless` | 제외(권고) | 규칙 `top_by_sleeve`: 민소매 저지는 TO, 소매가 있으면 TS. 사용자 결정 기록은 확인 필요. 허용 아이템: TS, TO, DR | 0 | 결정 필요 |
| 25 | TO | `design_type.top_shirt.button_front_shirt` | v4 · `top_shirt.shirt` | 제외(권고) | 기준표의 허용 아이템에 없고 쓰는 행도 없다. 사용자 결정 기록은 찾지 못했다. 허용 아이템: WS | 0 | 결정 필요 |
| 26 | TP | `design_type.pants.barrel_leg_pants` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 27 | TP | `design_type.pants.camo_pants` | v3 · `pants.cargo` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 28 | TP | `design_type.pants.capri_pants` | v3 · `pants.crop` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 29 | TP | `design_type.pants.cargo_pants` | v3 · `pants.cargo` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 30 | TP | `design_type.pants.carpenter_pants` | v3 · `pants.cargo` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 31 | TP | `design_type.pants.chino_pants` | v3 · `pants.slacks` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 32 | TP | `design_type.pants.cigarette_pants` | v3 · `pants.slacks` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 33 | TP | `design_type.pants.crop_pants` | v3 · `pants.crop` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 34 | TP | `design_type.pants.culottes` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 35 | TP | `design_type.pants.harem_pants` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 36 | TP | `design_type.pants.hip_huggers_pants` | v3 · `pants.crop` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 37 | TP | `design_type.pants.jeans` | v3 · `pants.denim` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 38 | TP | `design_type.pants.jodhpur` | v3 · `pants.fitted` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 39 | TP | `design_type.pants.jogger_pants` | v3 · `pants.jogger` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 40 | TP | `design_type.pants.leggings` | v3 · `pants.fitted` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 41 | TP | `design_type.pants.pajama_pants` | v3 · `pants.jogger` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 42 | TP | `design_type.pants.palazzo_pants` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 43 | TP | `design_type.pants.paperbag_waist_pants` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 44 | TP | `design_type.pants.parachute_pants` | v3 · `pants.cargo` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 45 | TP | `design_type.pants.peg_pants` | v3 · `pants.slacks` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 46 | TP | `design_type.pants.pleated_trousers` | v3 · `pants.slacks` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 47 | TP | `design_type.pants.puddle_pants` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 48 | TP | `design_type.pants.sailor_pants` | v3 · `pants.wide` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 49 | TP | `design_type.pants.stirrup_pants` | v3 · `pants.fitted` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 50 | TP | `design_type.pants.sweatpants` | v3 · `pants.jogger` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 51 | TP | `design_type.pants.tailored_trousers` | v3 · `pants.slacks` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |
| 52 | TP | `design_type.pants.track_pants` | v3 · `pants.jogger` | 제외(권고) | 기준표에 TP의 용어 목록이 비어 있다. 27건을 모두 빼면 `LABEL_MAP`에 TP 행이 남지 않는다. 허용 아이템: PT, WP, DP, LG | 0 | 결정 필요 |

## 3. 빠진 조합 1건

| 아이템 | 용어 | 지금 값 | 바꿀 값(권고) | 까닭 | 쓰는 행 | 구분 |
|---|---|---|---|---|---:|---|
| CP | `design_type.headwear.ball_cap` | Brand 전용 용어의 허용 아이템에만 있고 `LABEL_MAP`에는 없음 | 용어를 폐기하고 대체 용어를 `design_type.headwear.baseball_cap`으로 둠 | CP는 기준표의 아이템이 아니고, `build_label_map_v4.py`도 CP를 뺀다. Brand 용어 파일이 제안한 공통 용어가 `baseball_cap`이다 | 0 | 결정 필요 |

## 4. `fleece_jacket`의 임시 문구

사용자는 2026-12-25에 보아와 퍼의 경계를 확정했다(`30`번 문서 1절). 뜻은 그대로 두고 "확인 전"이라는 말만 뺀다. 두 파일은 Trend가 고친다.

| 위치 | 지금 값 | 바꿀 값 | 구분 |
|---|---|---|---|
| `fashion_design_ontology.json`의 `design_type.jacket.fleece_jacket` 정의 | `Provisional visual boundary pending user confirmation: matte pile with …` | `Visual boundary: matte pile with …` | 바로 적용 가능 |
| `labeling_rules.json`의 `rules[89]`(플리스·퍼·시어링 규칙) | `사용자 확인 전 가안: 개별 털 가닥 없이 …` | `개별 털 가닥 없이 …` | 바로 적용 가능 |

## 5. 티몰 코드 27종

이 코드를 `ITEM_CODE_XWALK`에 바로 넣을 수는 없다. `load_label_tables.py`의 `xwalk_rows()`가 `item_code_xwalk.json`의 코드 집합과 기준표의 아이템 집합이 같은지 검사하고, 다르면 적재를 멈춘다. 티몰 코드와 공통 코드를 잇는 파일 `hub/labels/tmall_item_code_map.json`과 허브 표를 새로 만드는 안을 권고한다. 표를 새로 만드는 일은 결정이 필요하다. 이 안을 쓰면 `75_gap_view_v2.sql`의 `TMALL_ITEM_NOT_MAPPED` 검사도 새 표를 읽게 고친다.

지금 값은 27종 모두 "대응 없음"이다. 행 수는 `TMALL_LABEL_SHARE` 기준이다.

| 번호 | 티몰 코드 | 행 수 | 바꿀 값 | 까닭 | 구분 |
|---:|---|---:|---|---|---|
| 1 | `Acc_etc:ALL` | 1,831 | 대응 없음(권고) | 한 아이템이 아니라 분류 전체의 합계다 | 결정 필요 |
| 2 | `BL` | 565 | `WS`(후보) | MLB 라벨 대응 규칙이 BL에 WS 기획표를 쓴다. 아이템 대응으로도 쓸지는 정하지 않았다 | 결정 필요 |
| 3 | `Bag:ALL` | 700 | 대응 없음(권고) | 한 아이템이 아니라 분류 전체의 합계다 | 결정 필요 |
| 4 | `Bag:BACKPACK` | 565 | `BACKPACK` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 5 | `Bag:BUCKET BAG` | 279 | `BUCKET BAG` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 6 | `Bag:CROSS BAG` | 451 | `CROSS BAG` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 7 | `Bag:HIPSACK` | 318 | `HIPSACK` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 8 | `Bag:HOBO BAG` | 329 | `HOBO BAG` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 9 | `Bag:TOTE BAG` | 350 | `TOTE BAG` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 10 | `FU` | 386 | 대응 없음(권고) | 모피는 코트·재킷·소품으로 갈린다. 사내 대응표도 같은 까닭으로 비워 두었다 | 결정 필요 |
| 11 | `Headwear:ALL` | 1,365 | 대응 없음(권고) | 한 아이템이 아니라 분류 전체의 합계다 | 결정 필요 |
| 12 | `Headwear:BALLCAP` | 898 | 정하지 않음 | 티몰 값에는 스트럭쳐·언스트럭쳐 구분이 없어 `STRUCTURED BALLCAP`과 `UNSTRUCTURED BALLCAP` 가운데 하나를 고를 수 없다 | 결정 필요 |
| 13 | `Headwear:BEANIE` | 572 | `BEANIE` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 14 | `Headwear:ETC` | 338 | `ETC CAP`(후보) | 이름은 비슷하지만 담긴 모자가 같은지 확인 필요 | 결정 필요 |
| 15 | `Headwear:HAT` | 588 | `HAT` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 16 | `Headwear:SUMMER CAP` | 509 | 정하지 않음 | 같은 이름의 공통 코드가 없다. `SUN CAP`이나 `HAT`과 같은지 확인 필요 | 결정 필요 |
| 17 | `Headwear:WINTER CAP` | 253 | `WINTER CAP` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 18 | `SET` | 1,241 | 대응 없음(권고) | 상하의가 한 상품이라 아이템 코드 하나로 옮길 수 없다 | 결정 필요 |
| 19 | `Shoes:ALL` | 1,334 | 대응 없음(권고) | 한 아이템이 아니라 분류 전체의 합계다 | 결정 필요 |
| 20 | `Shoes:CHUNKY` | 438 | `CHUNKY` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 21 | `Shoes:LINER` | 546 | `LINER` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 22 | `Shoes:OUTDOOR` | 798 | `OUTDOOR` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 23 | `Shoes:PERFORMANCE SHOES` | 374 | `RUNNER` 또는 `OUTDOOR`(후보) | 공통 코드에 같은 이름이 없다. 담긴 신발 확인 필요 | 결정 필요 |
| 24 | `Shoes:RUNNER` | 711 | `RUNNER` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 25 | `Shoes:SNEAKERS` | 749 | `SNEAKERS` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 26 | `Shoes:SUMMER SHOES` | 436 | `SUMMER SHOES` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |
| 27 | `Shoes:WINTER SHOES` | 459 | `WINTER SHOES` | 앞의 분류 이름을 떼면 공통 아이템 코드와 글자가 같다 | 바로 적용 가능 |

## 6. 고칠 파일과 스크립트

| 할 일 | 위치 |
|---|---|
| 묶음표 생성 | `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\build_label_map.py`(v1~v3), `build_label_map_v4.py`(v4) |
| 기준표 4종 적재 | 같은 폴더 `load_label_tables.py`. 기본 실행은 확인만 하고, `--pin`은 원본 SHA를 고정하고, `--apply`는 적재한다 |
| 원본 SHA 고정값 | 같은 폴더 `pinned_sources.json` |
| 기준표와 규칙 원본 | `C:\Users\AC1122\Desktop\FNF_DATA\Trend_dashboard\data\taxonomy\fashion_design_ontology.json`, `labeling_rules.json`(Trend가 고친다) |
| Brand 전용 용어 | `C:\Users\AC1122\Desktop\FNF_DATA\Brand_crawling\data\rules\brand_extension_terms_export.json`(Brand가 고친다) |
| 뷰 적용과 검증 | `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\sql\views\apply_views.py` |

`label_map_v1.json`~`v4.json`은 고치지 않는다. 무신사의 `tools\release_dj_vlm.py`가 `label_map_v1.json`을 공개 영수증의 근거 파일로 쓴다. 이 파일이 바뀌면 영수증과 맞지 않게 된다. 대신 `hub/labels/label_map_exclusions.json`에 뺄 조합을 적고, `load_label_tables.py`의 `map_rows()`가 그 조합을 건너뛰게 한다. 제외 파일도 SHA 고정 대상에 넣는다.

## 7. 적용 순서

1. 무신사 비공개 3행을 `72`번 지시서대로 고치고, 폐기 용어를 쓰는 행이 0행인지 센다.
2. 사용자가 "결정 필요" 항목을 정한다. 정하지 않은 항목은 제외 파일에 넣지 않는다.
3. Trend가 `fleece_jacket` 문구 2곳을 고치고 새 SHA를 알린다. Brand가 `ball_cap`을 결정대로 고친다.
4. TMD가 제외 파일을 만들고 `load_label_tables.py`를 고친 뒤, 확인만 하는 기본 실행으로 행 수를 본다. "바로 적용 가능"만 넣으면 `LABEL_MAP`은 2,741행에서 2,707행이 된다. 1절과 2절을 모두 넣으면 2,662행이 된다.
5. `--pin`으로 SHA를 고정하고 커밋한 다음 `--apply`로 적재한다. 두 옵션은 한 번에 쓸 수 없다.
6. `apply_views.py`의 확인 실행으로 뷰 행 수를 대조하고, `V_LABEL_ALIGNMENT_GAP`에 `PAIR_NOT_MAPPED`나 `ITEM_NOT_IN_MAP`이 새로 생기지 않았는지 본다.
7. 티몰 코드 대응은 앞 단계와 따로 진행한다. 새 표를 만들기로 정한 뒤 `00_WORKPLAN.md` 7절의 순서(DDL 파일, 뷰, 대조, 안내)를 따른다.
