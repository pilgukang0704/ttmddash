# PART 01 상황 카드 보강 지시서 (12/8 사용자 지시)

## 왜 (사용자 말)
- "wp에 part1의 자사판매 지역판매의 설명들도 너무 짧고"
- 트레이닝(TR) 카드는 숫자 3~4개·비교 기준·대표 모델(품번)·27F에 하는 일까지 들어 300~450자입니다. 다른 페이지는 2문장·80~150자라 읽는 사람이 "그래서 왜, 무엇을"을 알 수 없습니다.

## 대상
`analysis/<STEM>.json` 의 `situation.points[*]` 의 `text` 와 `why` 만 고칩니다. `title`·`source`·`keys`·`products` 는 그대로 둡니다(제목이 새 글과 어긋날 때만 해석형 문장으로 다듬기). `evidence` 는 **덧붙이기만** 합니다. 다른 키는 건드리지 않습니다.

## 순서 (페이지마다)
```
python -X utf8 scripts/validate_analysis.py <STEM> 2>&1 | grep -E "^\[|✗"      ← 무엇이 짧은지 확인
python -X utf8 -c "import json;a=json.load(open('analysis/<STEM>.json',encoding='utf8'));print(json.dumps(a['situation'],ensure_ascii=False,indent=1))"
python -X utf8 scripts/category_digest.py <STEM>   → review/category_src/<STEM>.md (칸별 판매율·지역·드라이버, 숫자 찾기용)
research/<STEM>_web.md 는 시장·경쟁사·SNS 카드에 필요한 부분만 grep 으로
```
- 본보기: TR 카드 — `python -X utf8 -c "import json;[print(p['source'],'|',p['text'],'\n  W:',p['why']) for p in json.load(open('analysis/TR.json',encoding='utf8'))['situation']['points']]"`
- 파일 전체를 여러 번 읽지 않습니다. situation 과 필요한 팩 경로만 봅니다.
- JSON은 `json.load` → 고치기 → `json.dump(ensure_ascii=False, indent=1)`.

## 카드 모양
**text — 3~5문장, 250~450자 (검사기 최소: 3문장·200자)**
1. 핵심 사실: 숫자 + 비교 기준(전년 같은 주·카테고리 평균·다른 지역). "26F 11월 29일 Street 전체 판매율은 45.3%로 전년 같은 주 40.6%보다 올랐습니다."
2. 그 사실을 나누는 두 번째 사실: 어느 라벨값·지역·시점에서 갈렸나.
3. 대표 모델: 상품명(품번, 판매율) 1~2개. 시장 카드는 대표 상품·브랜드·가격.
4. 그래서 27F에 하는 일 한 문장. 페이지의 `directions`·`layout.category`(grow/fix)와 같은 방향입니다. 서로 어긋나는 결론을 새로 만들지 않습니다.

**why — 2~3문장, 90자 이상**
- "이유는 ~ 때문으로 봅니다" + 받쳐 주는 근거(VOC·기사[n]·경쟁사·시점) 또는 반대 사례, 그리고 출처.
- 시점 착시를 점검합니다. 출시일이 다르면 같은 주 판매율을 그대로 비교하지 않는다고 적습니다.

## 숫자 규칙 (가장 중요)
- 숫자는 다음 세 곳에서만 가져옵니다. 지어내거나 어림하지 않습니다.
  1. 그 카드 `evidence` 의 value
  2. 팩 `packs/<STEM>.json` 의 값. 쓸 때 evidence 에 `{"src":"pack","ref":"internal.…","value":…,"label":"무엇 · 어느 시즌(단위)","source":"MLB 판매"}` 를 덧붙입니다.
  3. `research/<STEM>_web.md` 의 기사·시장 숫자. 문장에 [n] 번호를 붙입니다.
- 판매율 기준(전체 누적·12/6 누적·예상 마감)을 문장에 밝힙니다. 수량 단위는 pcs 입니다.
- text 의 숫자는 8개 이하로 씁니다. 표를 옮기지 말고, 주장을 받치는 숫자만 씁니다.

## 문장 규칙
- 존댓말(~입니다·~봅니다)로 씁니다. 반말(~다·~음)은 쓰지 않습니다.
- **라벨값은 RAW 영어 그대로** 씁니다. 평직 → Plain 조직, 트윌 → Twill, 곡선형 → Curved Wide, 나일론 → Nylon, 기모 → Brushed(그 페이지 RAW 값일 때), 아웃도어 라인 → Outdoor, 공용 → UNISEX, 큰 로고 → Big&Mega Logo. 처음 나오는 어려운 라벨은 괄호로 짧게 풀어도 됩니다(TR 본보기처럼). 중국어만 번역합니다.
- 상품명은 상품명 그대로 두고 품번을 붙입니다. 용품은 세 글자 코드 대신 TYPE1 이름을 씁니다.
- 통계 용어·약어(η²·지수·TTL 등)는 쓰지 않습니다. 할인 제안도 하지 않습니다.
- 모호한 동사(검토·고려·대응·물량을 모으)를 쓰지 않습니다. "n개에서 m개로"처럼 구체적으로 씁니다.
- 의인화하지 않습니다. 주어는 라벨값·상품·지역입니다.

## 끝내기 전 확인 (페이지마다 모두 0)
```
python -X utf8 scripts/validate_analysis.py <STEM> 2>&1 | grep -E "^\[|✗"       ← 오류 0
python -X utf8 scripts/ko_label_check.py <STEM>                                   ← 1:1 라벨(Street·Plain·Nylon 등) 0
```
보고: 페이지별 오류 수와, 숫자가 모자라 약하게 쓴 카드(어느 카드·왜)만 짧게 적습니다.
