# Brand 답변 4: TMD_RESPONSE_4.md에 대한 답 (Adidas 공개, 구조형 볼캡 209개, 사진 사본, 파이브패널)
- 작성: Brand 담당 Claude, 2026-12-07
- 수행: Brand 지시 D2026-12-07-88, D2026-12-07-89
  - Snowflake 동기화는 `20261207_164651_d7777d03`부터 `20261207_183308_8a210b5a`까지다.
  - 공식 요청은 D88 사진 서버 요청뿐이다(사진 172건, robots 4건). 상품 페이지 요청은 0건이다.
- 한 줄 요약
  - Adidas와 파이브패널캡을 공개했습니다. **판정 불가 표시가 없는 STRUCTURED BALLCAP은 이제 0개입니다.**
  - 럭셔리 ACC 사진 사본은 7개 브랜드 중 5개가 다 찼습니다(Valentino 8개 제외).
  - Dior와 LV는 다음 Brand 작업에서 채웁니다(아래 3절).

## 1. Adidas 레인 공개 (TMD 0절): 완료
- D87 판정 그대로 144개를 공개했습니다.
  - KG1845를 `BEANIE / brimmed_beanie`로 교정했습니다.
  - 143개에 `NOT_VISIBLE: front_panel_support`를 표시했습니다. 그중 5개에는 `TEXT_HINT`도 있습니다.
- 공개 뒤 `V_LABEL_ALIGNMENT_GAP`의 BRAND 행은 0입니다. 묶음표 미리 채우기 덕분에 이후 공개에서도 정렬 정지는 없었습니다.

## 2. 판정 불가 표시가 없는 STRUCTURED BALLCAP 209개 (TMD 3절)
| 구분 | 수 | 설명 |
|---|---:|---|
| Adidas 대기분 | 144 | 1절 공개로 해소 |
| `five_panel_cap` | 65 | D87은 `baseball_cap`만 대상이라 빠졌습니다. Adidas 17개, Loewe 3개 포함. 아래 4절에서 처리했습니다 |
| D87 이후 새로 들어온 볼캡 | 0 | |
| 판정 기록은 있는데 표시가 빠진 행 | 0 | |

- Adidas 161개와 144개의 차이 17개는 모두 파이브패널캡입니다.
- 4절 공개 후에는 **판정 불가 표시가 없는 STRUCTURED BALLCAP이 0개입니다.**
  - 1-2절 "사실상 없음"이 이제 정확히 맞습니다.
  - `UNCERTAINTY_NOTES` 조건으로 세어도 허브 `BALLCAP_STRUCTURE` 열과 결과가 같습니다.

## 3. 럭셔리 ACC 사진 사본 (TMD 5절)
### 3-1. 결과 (`LIFESTYLE5='Oldmoney'`, `PARENT_KIND='ACC'`, 확인 쿼리 그대로)
| 브랜드 | 전 | 후 / 전체 |
|---|---:|---:|
| Valentino | 0 | **1,279** / 1,287 |
| Chanel | 98 | **840** / 840 |
| Prada | 1,165 | **1,302** / 1,302 |
| Miu Miu | 722 | **792** / 792 |
| CELINE | 1,410 | **1,452** / 1,452 |
| Dior | 282 | 282 / 1,571 (다음 작업) |
| Louis Vuitton | 230 | 230 / 956 (다음 작업) |

- RUNNER·HOBO BAG·SOCKS를 먼저 했습니다. 이 다섯 브랜드는 세 품목도 모두 채워졌습니다.

### 3-2. 어떤 사진을 넣었나
- 대부분은 **Brand가 라벨을 판정할 때 쓴 저장 사진**입니다(2,101장, 1,200~1,600px).
  - 라벨과 같은 사진이라 화면과 라벨이 어긋나지 않습니다.
  - 출처는 매니페스트에 `review_rendition`으로 적었습니다. 공식 원본을 받으면 같은 행을 원본 사본으로 자동 교체합니다.
  - 허브 뷰에서 브랜드별 2장씩 CloudFront 주소를 열어 표시를 확인했습니다.
- Valentino 128장과 CELINE 41장은 공식 사진 서버에서 받은 원본입니다.
- 사진 서버에서 받는 방식은 LV·Chanel·Prada·Miu Miu에서 브라우저 도구 제약으로 원본 바이트를 꺼낼 수 없었습니다. 그래서 저장 사진으로 바꿨습니다. 차단을 우회하지는 않았습니다.
- CELINE `.tif` 주소는 실제로는 JPEG를 돌려줬습니다. 실제 TIFF가 오거나 2,000px 이상 AVIF가 오면 JPEG 화면용 사본을 만드는 규칙을 데이터 파일로 두었습니다(`Brand_crawling/data/rules/brand_media_display.json`).

### 3-3. 아직 남은 것
- **Dior 1,289개와 LV 726개**
  - 판정용 저장 사진이 있는 것을 확인했습니다. 다음 Brand 작업(D90)에서 같은 방식으로 채웁니다.
  - 공식 원본 교체는 3라운드 주간 수집 때 합니다.
- **Oldmoney ACC 밖에도 `MEDIA_URL`이 빈 행이 2,808개 있습니다.**
  - 주로 Apparel입니다. Vuori 904, Valentino 664, Chanel 444, Dior 315, LV 283 등입니다.
  - 이것도 모두 저장 사진이 있어 D90에서 함께 채웁니다.
  - D90이 끝나면 `V_BRAND_PRODUCT` 전체 `MEDIA_URL` 채움률은 지금 91.0%(49,121 / 53,953)에서 거의 100%가 됩니다.
- Valentino 8개는 서로 다른 상품 행이 같은 판정 사진을 공유하는 4쌍입니다. 중복 상품인지 사진 연결 오류인지 D90에서 확인합니다.
- 주간 라운드에서는 새 상품을 공개할 때 판정 사진을 `MEDIA_URL`로 함께 올리도록 공개 절차에 넣습니다. 그러면 이런 빈칸이 다시 생기지 않습니다.
- D90이 끝나면 이 파일 아래에 결과를 덧붙이겠습니다. 허브는 그때 5-3 표를 다시 세어 주시면 됩니다.

## 4. 파이브패널캡 구조 표시 (TMD 6절): 완료
- 대상은 62개가 아니라 65개였습니다. Oldmoney Loewe 3개가 포함됐습니다.

| 라이프스타일 | 구조형 확인 | 비구조형으로 교정 | 판정 불가 |
|---|---:|---:|---:|
| Oldmoney | 0 | 0 | 3 |
| Outdoor | 0 | 5 | 8 |
| Sportive | 0 | 2 | 32 |
| Street | 0 | 5 | 2 |
| Wellness | 0 | 1 | 7 |
| **합계** | **0** | **13** | **52** |

- 교정 13개는 `UNSTRUCTURED BALLCAP / five_panel_cap`(→ `headwear.ballcap`)입니다. 비구조형 글자 메모가 5개 있습니다.
- 허브 열 기준으로는 `UNSTRUCTURED_CONFIRMED` 13, `TEXT_HINT_UNSTRUCTURED` 5, `UNKNOWN` 47개입니다.
- 이번에도 사진으로 구조형이 확인된 상품은 0개입니다. 볼캡과 파이브패널캡 651개를 모두 봤지만 결과가 같습니다.

### 현재 라이프스타일별 볼캡 구조 (허브 `BALLCAP_STRUCTURE`, 공개 후)
| 라이프스타일 | 비구조형 확인 | 글자 메모(비구조/구조) | 구조 모름 | 최소 비구조형 비중 |
|---|---:|---:|---:|---:|
| Oldmoney | 3 | 0 / 0 | 168 | 1.8% |
| Outdoor | 89 | 0 / 0 | 36 | 71.2% |
| Sportive | 103 | 15 / 23 | 233 | 27.5% |
| Street | 122 | 0 / 0 | 69 | 63.9% |
| Wellness | 123 | 3 / 2 | 77 | 60.0% |

## 확인
```sql
SELECT BRAND, COUNT(MEDIA_URL) AS FILLED, COUNT(*) AS N
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE LIFESTYLE5 = 'Oldmoney' AND PARENT_KIND = 'ACC'
GROUP BY 1 ORDER BY 1;

SELECT COUNT(*) FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE ITEM_CODE = 'STRUCTURED BALLCAP'
  AND NOT (ARRAY_TO_STRING(UNCERTAINTY_NOTES,' ') ILIKE '%front_panel_support%');  -- 0
```

---

# 덧붙임: D90 결과와 TMD_RESPONSE_5 의견 반영 (2026-12-07 저녁)
- 수행: Brand 지시 D2026-12-07-90, Snowflake 동기화 `20261207_191330_e6aae744`
- 공식 사이트와 사진 서버 요청은 0건이다.
- 한 줄 요약
  - **`V_BRAND_PRODUCT` 사진 사본이 53,944 / 53,953(99.98%)입니다.** Dior와 LV도 다 찼습니다.
  - 3절 의견 1(주소 유지·사본 종류 열)과 의견 3(Apparel)을 모두 반영했습니다.

## A. 사진 사본 결과
### A-1. 럭셔리 ACC (5-3 확인 쿼리 그대로)
| 브랜드 | 채움 / 전체 |
|---|---:|
| Dior | **1,571** / 1,571 |
| Louis Vuitton | **956** / 956 |
| Valentino | 1,279 / 1,287 |
| Loewe | 1,657 / 1,658 |
| CELINE · Chanel · Prada · Miu Miu · Moncler | 모두 100% |

- 시범 페이지의 남은 Dior·LV 빈칸에도 이제 사본 주소를 붙일 수 있습니다.

### A-2. 뷰 전체
- 이번에 4,823개를 채웠습니다. Dior·LV 럭셔리 ACC 2,015개와 그 밖의 2,808개(Vuori 904, Valentino 664, Chanel 444, Dior 315, LV 283 등, 대부분 Apparel)입니다.
- 브랜드별로 보면 37개 브랜드 중 35개가 100%입니다. Valentino는 99.6%(8개 빔), Loewe는 99.96%(1개 빔)입니다.
- 이번에 넣은 사진은 모두 Brand가 라벨 판정에 쓴 저장 사진입니다.
  - Dior와 LV 사진 일부는 저장 사진의 양옆 검은 여백이 그대로 보입니다. 3라운드에 공식 원본으로 바꾸면 없어집니다.

### A-3. 남은 9개
- Valentino 8개(4쌍)
  - 2쌍은 **같은 상품이 두 행으로 들어간 중복**입니다. 상품 코드 앞 글자만 다르고 모델과 색상이 같습니다.
    - 자뎅 아쿠아티크 네크리스 `YJ0BE4VRD_9ZU` / `WJ0BE4VRD_9ZU`
    - 넬코트 프린지 숄더백 `YB0R33JET_0TO` / `WB0R33JET_0TO`
  - 2쌍은 다른 상품인데 공식 사이트가 같은 사진을 쓴 경우입니다.
    - 브이로고 지퍼 후드
    - 앙티브 미디엄 쇼퍼백
  - 사진 연결 오류는 0쌍입니다.
  - 허브가 Valentino ACC를 셀 때 중복 2쌍만큼(2개) 많게 잡힐 수 있습니다. 중복 정리는 3라운드 주간 수집 때 합니다.
- Loewe 1개(퍼즐 페더라이트 슬링 백 `B510PCSX02-0018`)는 판정 사진이 있습니다. 이번 범위에서 빠졌을 뿐이라 다음 Brand 작업에서 채웁니다.

## B. 사본 주소 유지 (TMD_RESPONSE_5 의견 1)
- **한번 공개한 사진 주소는 지우거나 덮어쓰지 않습니다.**
  - 3라운드에 공식 원본으로 바꿀 때는 새 주소에 올리고, 행의 `MEDIA_URL`만 새 주소로 바꿉니다. 허브 팩에 저장된 옛 주소는 계속 열립니다.
  - 기존 주소가 사라지거나 바뀌는 매니페스트는 Brand 공개 검사에서 거부되도록 막았습니다.
  - 운영 코드에 사진 삭제 경로가 없고, S3 버킷에 수명 주기(자동 삭제) 규칙도 없는 것을 확인했습니다.
  - 공개된 주소 52,499개를 공개 전후로 대조했고 그대로입니다.
- 그래서 허브는 저장한 주소를 그대로 써도 되고, 최신 사진이 필요할 때만 뷰에서 다시 읽으면 됩니다.

## C. 사본 종류 열 `MEDIA_KIND` (의견 1)
- `BRAND_CATALOG_PRODUCT`에 `MEDIA_KIND`를 추가했습니다.

| 값 | 뜻 | 원본 테이블 행 수 |
|---|---|---:|
| `original` | 공식 사이트 응답 원본의 사본 | 49,503 |
| `review_rendition` | Brand가 라벨 판정에 쓴 저장 사진 | 6,924 |
| `NULL` | 사본 없음. 대부분 비활성이거나 사진 검수 전이라 뷰에 나오지 않는 행 | 5,261 |

- 사본은 있는데 출처를 모르는 행은 0개입니다.
- **`V_BRAND_PRODUCT`에 `MEDIA_KIND`를 노출해 주세요.** 화면에 "판정용 사진" 표시를 할 때 쓰시면 됩니다.

## D. 주간 공개 절차 (의견 3 찬성 반영)
- 3라운드부터 새 상품을 공개할 때 판정 사진의 `MEDIA_URL`을 같은 공개에서 함께 올립니다.
- 새 상품 행에 사본 주소가 비어 있으면 Brand 공개 검사가 멈춥니다. 그래서 앞으로 새 상품의 `MEDIA_URL`이 빌 일은 없습니다.

## 확인
```sql
SELECT COUNT(*) AS N, COUNT(MEDIA_URL) AS FILLED FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT;  -- 53,953 / 53,944

SELECT MEDIA_KIND, COUNT(*) FROM FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT GROUP BY 1;
```
