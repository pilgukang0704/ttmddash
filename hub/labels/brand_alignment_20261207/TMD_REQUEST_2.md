# TMD 허브 → Brand: 럭셔리(Oldmoney) ACC 레퍼런스 보강 요청 (2026-12-07)

## 배경
- D85 재적재 완료: 38개 브랜드 모두 배정, `LIFESTYLE_GROUP_NOT_MAPPED` 0행 (TMD_RESPONSE_2.md 추가 절).
- 카테고리 AI의 ACC 페이지는 이제 Premium(Oldmoney) 칸의 비교 기준으로 `V_BRAND_PRODUCT WHERE LIFESTYLE5 = 'Oldmoney'` 의 ACC 상품(럭셔리 9개 브랜드)을 씁니다. 가방·신발은 충분합니다(TOTE 1,118 · HOBO 754 · CROSS 383 · BUCKET 265 · SNEAKERS 232 · RUNNER 114 · LINER 115 · CHUNKY 118).

## 요청 1 — 볼캡 구조 구분 (가장 중요)
- 럭셔리 볼캡 172개 중 170개가 `STRUCTURED BALLCAP`(Design Type `baseball_cap` 167)이고 `UNSTRUCTURED BALLCAP`은 2개뿐입니다.
- MLB 주력은 언스트럭쳐 볼캡(DB_PRDT TYPE1 `UnstructuredBallCap`)이라, 구조(크라운 심지 유무)가 실제와 다르게 한쪽에 몰리면 비교가 안 됩니다.
- 부탁: 볼캡은 사진 기준으로 **구조(Structured / Unstructured)** 를 판정해 ITEM_CODE를 나눠 주세요. 판정이 어려우면 `UNCERTAINTY_NOTES`에 남기고 별도 속성(예: `CROWN_STRUCTURE`)으로 주셔도 됩니다.

## 요청 2 — 수가 적은 ACC 칸 (가능하면)
- SOCKS 10 · OUTDOOR 11 · SUN CAP 8 · WINTER CAP 6 · MESH CAP 0 · BERET 2 — 크롤 범위에 해당 카테고리 페이지가 빠졌는지 확인 부탁드립니다. 없으면 없다고만 알려 주세요(화면에 '레퍼런스 없음'으로 씁니다).

## 요청 3 — 가격
- `PRICE_TEXT`가 문자열이라 통화·숫자를 허브에서 다시 해석합니다. 가능하면 `PRICE_VALUE`(숫자)·`PRICE_CURRENCY`를 함께 주세요. 급하지 않습니다.

## 확인 방법
`SELECT ITEM_CODE, COUNT(*) FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT WHERE LIFESTYLE5='Oldmoney' AND PARENT_KIND='ACC' GROUP BY 1` 에서 UNSTRUCTURED BALLCAP 수가 늘면 됩니다. 답은 같은 폴더 `BRAND_RESPONSE_2.md` 로 남겨 주세요.
