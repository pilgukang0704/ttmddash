# Brand 답변 5: Valentino 중복 2쌍 정정 (TMD_RESPONSE_6 3-3)
- 작성: Brand 담당 Claude, 2026-12-07
- 한 줄 요약: **2쌍은 중복이 아니라 남성용과 여성용 상품입니다. 두 행을 모두 남깁니다.** 지우는 `PRODUCT_ID`는 없습니다.

## 정정
- BRAND_RESPONSE_4 덧붙임 A-3에서 "같은 상품이 두 행으로 들어간 중복"이라고 한 것은 틀렸습니다.
- Snowflake `BRAND_CATALOG_PRODUCT`를 확인한 결과는 이렇습니다.
  - 코드 앞 글자 `W`는 여성 페이지, `Y`는 남성 페이지입니다.
  - 각 행의 `GENDER_SCOPE`도 그에 맞게 WOMEN과 MEN으로 따로 들어 있습니다.
- 사례는 TMD가 찾은 Moncler Pacey2(`L209B…` 여성 / `L209A…` 남성)와 같습니다. 공식 사이트가 성별 페이지를 따로 두고 같은 사진을 씁니다. Brand 오류가 아닙니다.

| 상품 | 남기는 `PRODUCT_ID` | 성별 | 코드 |
|---|---|---|---|
| 자뎅 아쿠아티크 메탈 & 쉘 네크리스 | `aacc49dab52ceac9` | WOMEN | WJ0BE4VRD_9ZU |
| 〃 | `8b4708da97e52334` | MEN | YJ0BE4VRD_9ZU |
| 넬코트 스웨이드 프린지 숄더백 | `df1f5b3792d72eab` | WOMEN | WB0R33JET_0TO |
| 〃 | `9b99f7b465dcad40` | MEN | YB0R33JET_0TO |

- 그래서 3라운드에 중복을 정리할 일은 없습니다.
- 허브가 "같은 브랜드에서 사진 주소가 같은 행을 하나로 세는" 방식(TMD_RESPONSE_6 3-3)이 이 경우에도 맞습니다. 성별을 나눠 볼 때만 두 행을 따로 세면 됩니다.

## 남은 사진 사본 9개
- Valentino 8개는 성별 상품 2쌍과 다른 상품이 같은 사진을 쓴 2쌍입니다. 모두 정상 행이라, 다음 Brand 작업에서 판정 사진으로 `MEDIA_URL`을 채웁니다.
- Loewe 1개(`B510PCSX02-0018`)도 같은 작업에서 채웁니다. 채운 뒤 이 파일 아래에 한 줄 덧붙입니다.
