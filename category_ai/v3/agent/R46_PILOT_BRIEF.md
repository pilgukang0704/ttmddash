# R46 가독성 2차 시범 — 페이지 자료 쓰기 지시서 (12/8)

목표: 한 페이지의 `plan/r46ui/<ST>.json` 을 쓴다. 이 자료는 `--ui45` 시범 빌드에서만 화면에 쓰인다(게시 화면 site/ 는 그대로).
견본 = `plan/r46ui/WJ.json` (먼저 통째로 읽고 같은 수준·같은 말투로 쓴다).

## 읽을 것 (이 순서, 토큰 아끼기: 통째로 여러 번 읽지 말 것)
1. `python -X utf8 plan/r46ui_dump.py <ST>` — 핵심 판단·Category·시장 카드·방향·결정·Product 카드·사진 후보(품번·시즌·사진 주소·판매율)를 한 번에 보여 준다.
2. `plan/r46ui/WJ.json` — 견본.
3. 필요하면 `analysis/<ST>.json` 의 해당 키만 골라 읽는다(숫자 확인용).

## 쓸 것 (스키마)
```
{ "keys": [ {title, why, next, tag, cond?, img?:{code, role}} ...],   // layout.keys 와 같은 수·같은 순서
  "parts": {sales, market, dna, plan},                                // 각 파트 제목 아래 결론 1~2문장
  "market": [ {i, area, ev, change, look?} ...],                       // PART 02 '판단을 바꾼 근거' 3~4행
  "dna": {adopt:[...], adjust:[...]},                                  // PART 03 반영 / 조정 (제목처럼 읽히는 짧은 문장)
  "cards": { "<Product 카드 id>": {title, fact, cond?, photo:{...}, cmp?:[...]} } }  // dump 의 PRODUCT CARDS 전부
```
- `keys[i]`
  - title: 굵은 행동 제목(무엇을 어떻게 바꾸는가). 예: "2L 커브 바람막이 4개의 핏을 Semi Over에서 Over로 바꿉니다", 시험이면 "… — 견본 시착".
  - why: 판단을 바꾼 숫자 + 대표 품번(이름(품번)), 비교 기준(무엇 대비) 포함. 한 문장.
  - next: 다음 행동(어느 품번·지역·몇 개).
  - tag: layout.keys[i].state 가 '지금 결정'이면 "지금 결정", 아니면 확인 방법에 맞게 "시착 후 확정"/"수주 후 확정"/"판매 확인 후 확정"/"확인 후 확정".
  - cond: 확인 후 확정 항목만 — 보류 조건 한 문장(layout.keys[i].hold 를 짧게).
  - img: 판단 이해에 사진이 도움될 때만(키 3개 중 1~2개). code = 그 판단의 대표 품번, role = "판매 근거 · <핵심 수치>" 또는 "현재 RAW · <바꿀 점>".
- `cards["p3-…"]` (dump 의 `p3-new0`, `p3-<품번>` 그대로. 빠지면 검사 실패)
  - title: "무엇을 어느 상품에서 바꾸는가" — 가장 크게 보인다. 형식: "<상품 이름>(<RAW 품번>) — <바꿀 점>" / 신규는 "<지역·용도> <상품> — <핵심 사양> 견본 시착" 등.
  - fact: 판단을 바꾼 실적 숫자(전작 이름·품번·판매율·비교 기준) 1~2문장. card.carry/gap/change 에서 가져온다.
  - cond: card.confirm 이 있으면 확정·보류 조건 한 문장.
  - photo: 대표 사진 1장. {code 또는 mk, role, stat?, look}
    - role 은 다음 다섯 가지만: "판매 근거"(26F 판매 품번) / "현재 RAW"(27F RAW 품번) / "시장 사양 참고"(시장 상품 mk) / "기존 판매 모델" / "참고 상품". 새 견본 사진은 없다 — 견본·확정품처럼 읽히게 쓰지 말 것.
    - stat: 사진 옆 핵심 숫자(예 "중국 판매율 62.4%"). look: 사진에서 볼 것(핏·기장이면 전신 실루엣, 포켓·넥·안감이면 그 부위).
    - 우선순위: 바꾸는 근거가 된 26F 판매 품번(판매 근거) → 없으면 27F RAW 품번(현재 RAW).
  - cmp: 비교가 사양 차이를 보여 줄 때만 0~2장. 보통 "현재 RAW" 1장(무엇이 달라지는지 look 에 적음). 사진으로 안 보이는 사양(원단·중량)은 look 에 "(사진으로는 보이지 않음)"이라고 쓰고 fact 문장으로 설명. 시장 사진(mk)은 dump 카드의 cites 안에서만 고른다.
- `market[]`: i = dump 의 MARKET CARDS 번호 중 자사 판매·지역·라벨이 아닌 것. area(핏/기장/가격/소재 등), ev(시장 숫자), change(그래서 27F에 바꾼 것), look(사진에서 볼 것, 선택).
- `kpi`(선택): PART 01 에서 판매 수량과 판매율이 다른 방향으로 움직이면 판매 수량 칸 1개 `[{"l":"<시즌> 전체 판매 수량(날짜)","v":"n pcs","s":"전년 같은 주 대비 …","tone":"neg 또는 pos"}]` (WJ.json 참고).
- `parts`: sales = 무엇이 팔렸고 왜(판매량·판매율이 다른 방향이면 둘 다), market = 시장 자료가 무엇을 바꿨나, dna = 반영/조정 요약, plan = RAW n개 → 권고 m개(더하고 빼는 것).
- F/W 바람막이(WJ·WJ_28S)만 우리 카테고리 이름을 '바람막이'로: `"rename"` 을 WJ.json 과 똑같이 넣는다. 다른 페이지는 rename 넣지 않는다.

## 규칙 (어기면 검사·검토에서 돌려보냄)
- 숫자는 그 페이지 analysis·layout 에 이미 있는 값만(검사기가 잡는다). 새 계산·반올림 바꾸기 금지.
- 라벨값은 RAW 영어 그대로(Over, Semi Crop, Brushed, Double Knit…). 중국어만 한국어로.
- 상품을 가리키면 이름(품번). 존댓말(~합니다). 의인화·모호한 동사(보강·강화·최적화) 금지. 할인 제안 금지.
- 첫 화면(keys)·Category·Product 사이 같은 문장 되풀이 금지 — keys 는 판단, cards 는 상품별 변경.
- analysis·layout·pack 을 직접 고치지 않는다(seed 가 layout.ui 만 쓴다). 게시·git 금지. `site/` 에 빌드 금지.

## 확인 (끝나기 전에 전부)
1. `python -X utf8 plan/r46ui_seed.py <ST>` → "검사: 통과".
2. 사진 주소 확인: 쓴 모든 code 의 사진 주소(dump 출력)를 `curl -s -o /dev/null -w '%{http_code}'` 로 200 확인. 200 이 아니면 다른 품번(같은 판단의 다른 근거 품번 또는 RAW 품번)으로 바꾼다.
3. `python -X utf8 scripts/build_site.py <ST> --ui45 --out site_r46` (오류 없이 끝나야 함).
4. 마지막 메시지: 바꾼 카드 수, 대표 사진 고른 이유 한 줄씩, 남은 문제(숫자가 없어 못 쓴 것, 사진이 없는 카드).
