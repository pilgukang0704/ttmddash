# Brand 12월 27일 변경 후보 검수

- 검수일: 2026-12-27, 검수: Claude 서브에이전트. `Brand_crawling` 파일은 고치지 않았다.
- 대상: `Brand_crawling/handoff/2026-12-27_audit-followup/`의 변경표와 `staged/brand-decisions` 후보
- 검수하는 동안(11시 29분) Codex가 변경표에서 Mardi Mercredi `91359ace9062667f` 1행을 뺐다. 지금 변경표는 3,004행이고, 나머지 3,004행의 내용은 커밋 `b1787e5`의 변경표와 같다. 11시 30분에 새로 생긴 `staged/brand-decisions-reviewed` 후보는 검수하지 않았다.

## 판정

| 종류 | 행 | 판정 | 고칠 행 |
|---|---:|---|---:|
| 러닝화 용도 규칙 | 1,127 | 틀린 행만 고치면 통과 | 51 |
| 기타 스니커즈 | 58 | 통과 | 0 |
| 규칙 공백 | 34 | 틀린 행만 고치면 통과 | 2 |
| 부츠·반집업·파카 | 28 | 통과 | 0 |
| 20번 검수분 | 1,765 | 통과 | 0 |

여덟 행은 20번 검수분과 다른 종류에 함께 들어 있어서, 표의 행 수를 더하면 변경표의 행 수보다 많다.

## 1. 러닝화 용도 규칙 1,127행

기계 검사는 통과했다. 1,127행의 Design Type은 모두 `performance_runner`(901행) 또는 `trail_runner`(226행)이다. 최종 아이템(`ontology_reporting_item_key`)은 앞의 용어가 `RUNNER`, 뒤의 용어가 `OUTDOOR`로 모두 맞다. 이 행들에서 빠진 속성은 `sole_type.platform` 하나이고, 다른 속성과 Design Type은 바뀌지 않았다. 후보 전체에서 두 용어에 플랫폼이 남은 행은 없다.

사진은 59개 모델을 봤다. 라이프스타일로 의심되는 모델을 먼저 골랐으므로 아래 오류 비율을 1,127행 전체의 오류율로 읽으면 안 된다. 보지 않은 `performance_runner` 모델의 이름도 훑었고, 페가수스·보메로·아디제로·Cloudsurfer 같은 러닝화였다. On 일부와 Adidas 일부는 원본 사진이 200px 또는 383px여서 윤곽만 확인했다.

### 틀린 행 51개

아래 상품은 러닝화가 아닌 라이프스타일 스니커즈다. 같은 모델의 다른 색상이나 같은 협업 신발이 이미 라이프스타일 용어로 분류된 경우가 많고, Dior B35와 CELINE Runner는 갑피 구조와 패션 브랜드 상품이라는 점으로 판정했다.

| 모델 | 행 | 맞는 값 | 상품 ID |
|---|---:|---|---|
| Adidas 메가 고스트라이드 | 5 | `CHUNKY` / `retro_runner` / `sole_type.platform`(변경 전 아이템·플랫폼 유지) | `28f5bebbe091e3cf`, `460e82b90dbdbf73`, `ee74a512134c78db`, `515f5f1bea882107`, `857881cecb1ac479` |
| Adidas 메가라이드 AG | 2 | `retro_runner`. 아이템과 플랫폼은 80번 결정을 따른다 | `af9eae8f70ddbf9c`, `1805a183817e9ae5` |
| Adidas 라이트블레이즈 VISTA | 3 | `CHUNKY` / `low_top_sneaker` / `sole_type.platform`(변경 전 아이템·플랫폼 유지) | `86350bdf2013ec44`, `dcd6653fc9a7e8b1`, `51f64189a2682370` |
| Adidas HYPERBOOST EPHR LT | 2 | `low_top_sneaker`. 아이템과 플랫폼은 80번 결정을 따른다 | `07ad893172326a73`, `b28099ded2e68a58` |
| On Cloudtilt Cosmic LOEWE | 4 | `low_top_sneaker`. 아이템과 플랫폼은 80번 결정을 따른다 | `963cad426d061626`, `8dbf7c1ac8be7516`, `1cb626a9edb30151`, `b8326f8d121e952b` |
| Loewe 클라우드솔로 | 17 | `low_top_sneaker`. 아이템과 플랫폼은 80번 결정을 따른다 | `8ba3be9c36448686`, `11ca71c5b5f1a916`, `a5cd33e2a7aff3d9`, `4a2da978bd270b48`, `72e99ead276ae880`, `8abba590bc8e4a5c`, `05ddf8feec607e05`, `570e69dbd0a6e3bb`, `273e407f05104c35`, `af766afa5a5bdb35`, `adf1986f76fcc12e`, `5a08bdf4a310e33a`, `1af9a48a96df7a2c`, `20857f186b695cd6`, `fdb560fc0c568dec`, `44e48accd666edd8`, `5970bc4973c10c1b` |
| Valentino 트루 액트 | 1 | `retro_runner`. 아이템과 플랫폼은 80번 결정을 따른다 | `d42f536af13bdd74` |
| Dior B35 NXXT | 9 | `CHUNKY` / `retro_runner` / `sole_type.platform`(앞발 밑창 약 12%) | `7bb6c14b0812cea8`, `20657e04a2de32a6`, `0782da25d0a49efa`, `cfe897e7e216c1a9`, `213b384979f5d44f`, `8854cb4c40ba9a53`, `9fabbf2435aa7e0e`, `7cc789af4cb7f539`, `e2ba7ae76c3aa88b` |
| CELINE Runner Sneaker | 8 | `RUNNER` / `retro_runner` / 플랫폼 없음(앞발 밑창 약 8%). Design Type만 바꾼다 | `18b594a6f74c4a06`, `9d2519c2b9f6e1b4`, `39d71c9b7935f2d7`, `13f1b6f582fa5006`, `9788224ee9667c73`, `7ada9caf5eaca198`, `c6c155620ea67133`, `89551b23e7b9f3d8` |

Loewe 클라우드솔로 17행은 이번 변경으로 `RUNNER`가 됐는데, On 사이트의 같은 신발(Cloudsolo LOEWE) 16행은 `CHUNKY` / `low_top_sneaker`이다. 두 브랜드의 값을 함께 맞춰야 한다.

### 확신하기 어려운 행 19개

러닝화 구조와 라이프스타일 용도가 섞여 있어 사진만으로 틀렸다고 말할 수 없다. 이번에는 후보 값을 유지하고, 상품 설명에서 용도를 확인하는 편이 낫다.

- Adidas ADIZERO F50·포모션 F50 7행: `49f45cfd2ef52082`, `42f50e905e3e04a8`, `eece93b6425b0980`, `2cc667b7330bdf24`, `03349a7338b0449d`, `870909b373a8b4a0`, `8734c3658e23c72f`
- Adidas SL 72 PRO 4행: `b9e9ca02f2e63864`, `d99524cc24d34dfc`, `56b1ed2fc2189903`, `5c34da62b36e37a0`
- Adidas Springblade 2행: `33ffcf0b163296aa`, `027c369b68fefb21`
- Loewe 라이트스프레이 클라우드몬스터 2행: `1d7c5b80865b8961`, `7e0192eded93641a`
- Salomon 느바 어드밴스드 3행: `f5d597956ff226f8`, `25846bc005aa7781`, `623aeca8034c1816`
- Adidas Adistar HRMY 1행: `f46028d462ee0590`

### 이번 변경 밖에서 찾은 불일치

- On Cloudmonster 1은 17행이 `RUNNER` / `performance_runner`, 12행이 `CHUNKY` / `low_top_sneaker`이다. 이름과 구조가 같으므로 12행을 `RUNNER` / `performance_runner` / 플랫폼 없음으로 맞춘다: `2eb56169bd8602ee`, `36370a61311f7e82`, `99fa23432a1d883c`, `6a2ba7c153d75380`, `fb9ee0651d62026f`, `aa1b3b7288faa023`, `743442e31df6670f`, `ca2ad5e55d07ab41`, `e01835e687c21ae8`, `feb53cfd1af9c65b`, `bd71def1f3354eb5`, `f57f06acbef9457a`
- On Cloud Sky 2 `d8a415b0e1a624d2`와 Cloudswift Youth `d7c34dd6896685db`는 같은 모델의 다른 색상(각각 7행, 6행)이 `performance_runner`이다. Design Type을 어느 쪽으로 맞출지 확인해야 한다.
- 아래 38행은 이번 변경 전부터 `RUNNER` / `performance_runner`였다. 모두 라이프스타일 레트로 모델이거나 같은 모델의 다른 색상이 라이프스타일 용어다. 다음 묶음에서 모델 단위로 다시 판정해야 한다.
  - Adidas 라이트블레이즈·VISTA 4행: `4c0f69520a182008`, `bda0684ca9b8c861`, `fcdaebcc750706e3`, `75591e3c36263881`
  - Adidas 피치스 메가라이드 F50 1행: `374148e6e4aeb230`
  - Adidas ORKETRO 2행: `c343b2337e782fb9`, `cf56b5156c9ce8d8`
  - Adidas 하이퍼부스트 EPHR 1행: `f3965c0d0b0ee266`
  - Adidas 아디스타 컨트롤 5 11행: `99b018dec13f1bfe`, `5e18860d16e5eb18`, `9199d4a8f324b0b1`, `fc123c9f9508dfe5`, `58e3519435335e86`, `4055243fb8b6d4ff`, `754380d556391798`, `57136e0eacababd2`, `c8d2974c0e508b01`, `dd60f1091cbf6170`, `e7fad020667595b6`
  - Adidas 아디스타 컨트롤 3 4행: `95e2122e806a6d1f`, `c1c7ea8b7fd457e0`, `fd3c0dc24df909fe`, `7de16aba4c0f5c41`
  - Adidas 아디스타 XLG 10행: `c796f289b422dc33`, `1905a4ebfa91ed5f`, `b1bd9680002b2194`, `9748d488c80d4b5d`, `764462c271dec4af`, `c8f66d676faa3ea6`, `a03a48d7d1c655b8`, `ac64a6420aea70e9`, `3ebe96c655f170ff`, `57a45a8e118528a9`
  - Adidas 테크노케이오스 2000 5행: `992768689d021a5f`, `a8c15f367e40d41a`, `41c37ce9cf4f292c`, `b392cd76f721bfa5`, `8131aec1649d54c4`
- Cloudswift 4 AD, Cloudflow 5 AD, Cloudmonster Void, Cloudswift Amp는 이름과 갑피가 러닝화 모델과 다르다. `low_top_sneaker`로 일관되게 분류되어 있어 불일치로 세지 않았다.

## 2. 사진으로 모두 본 120행

**기타 스니커즈 58행**은 통과다. P-6000 13행, 에어맥스 모토 2K 13행, 에어맥스 뮤즈 11행, 보메로 5 7행, 줌 스카이론 11 7행, 에어맥스 90 프리미엄 3행, 테크노케이오스 2000 2행, 스피리테인 2000 1행, 에어맥스 Dn 롬 1행의 앞발 밑창은 두껍지 않다. 에어맥스 뮤즈는 뒤꿈치만 높다. 스카이론 1행은 착용 사진이지만 같은 모델의 옆면 사진과 구조가 같다.

**규칙 공백 34행**에서는 2행이 틀렸다. 겉감과 같은 천으로 만든 스탠드 칼라이므로 기준표의 `harrington_jacket` 정의에 맞는다. 같은 모양의 Moncler Tafoni와 Adidas 플레더 봄버는 이미 `harrington_jacket`으로 바뀌었다.

| 상품 | ID | 후보 값 | 맞는 값 |
|---|---|---|---|
| Moncler Blageon 코듀로이 리버서블 다운 재킷 | `a3bf1481e3aaa898` | `JP` / `bomber_jacket` | `JP` / `harrington_jacket` |
| Vuori Lund Insulated Jacket | `e2e3e0f68a853a7a` | `JP` / `bomber_jacket` | `JP` / `harrington_jacket` |

나머지 32행은 맞다. Moncler + Rick Owens Geocamo는 누빔 칸이 보이고, 후드형 예외 5행은 사진에서 후드가 보인다.

**부츠·반집업·파카 28행**은 통과다. 미드카프 부츠 10행과 삭스 부츠 10행은 `WINTER SHOES`, 긴소매 반집업 4행은 `MT`, 충전재가 있는 파카 4행은 `DJ`로 사용자 결정과 같다. lululemon 신치 웨이스트 파카는 원본이 400×480px라 충전재를 상품명으로 확인했다. Raive Novah Fringe Long Boots와 Dior D-Major 2행은 통이 무릎 가까이 올라와 `mid_calf_boot`가 맞는지 다음에 확인할 만하다. 이번 변경은 이 행들의 아이템만 바꿨다.

## 3. 20번 검수분

- 틀린 2행은 고쳐졌다. `469003bdcfde07a2`와 `28e9871dd0afc9a9`가 모두 `DJ` / `puffer_jacket`이다.
- 어려운 3행 `58b3f2b1e99693c2`, `354614051d7f238e`, `4f783fd3e0acec16`은 변경표에 없어 기존 값을 유지한다.
- 소재를 바꾸려던 28행은 어려운 행에 든 2행을 빼고 26행이 의류 재판정과 함께 적용됐다. 이 밖에 20번 검수분에서 소재만 바뀐 행이 7행 있다.

## 4. 보류한 신발과 결정 화면

`80_shoe_boundary_decisions.html`에 15개 모델을 넣었다. Brand 모델이 9개, 무신사 모델이 6개다. 권고는 `CHUNKY` 7개, 플랫폼 없음 6개, 보류 2개다. Brand 9개 가운데 클라우드솔로는 보류 17개 모델에 없었지만, 두 브랜드의 값이 다르고 두께가 경계여서 추가했다.

보류 17개 모델 가운데 화면에서 뺀 모델은 9개다.

- 사진이 부족한 8개 모델(가장 큰 원본 383px): Adidas HELLSTAR MEGARIDE S2, 메가라이드 S2, 메가 고스트라이드, 라이트블레이즈, 라이트블레이즈 VISTA, Y-3 가젤, Y-3 니짜 로우, 아디스타 컨트롤 5 MJ
- 두께를 정할 필요가 없는 1개 모델: On Cloudmonster 1. 위 1절대로 `performance_runner`로 맞추면 `RUNNER`가 된다.

두께는 발끝에서 신발 길이의 25% 되는 곳을 사진에서 잰 값이고 오차는 약 1%p다. Kave와 RETROCROSS(약 10%), 트루 액트와 맥스코트 SE 퍼지(약 11%)는 기준에 가까워 사용자가 사진을 직접 봐야 한다.
