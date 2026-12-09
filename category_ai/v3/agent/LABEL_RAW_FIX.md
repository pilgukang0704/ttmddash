# 기존 분석 글의 한글 라벨 → RAW 라벨값 정리 (12/7 사용자 지시)

사용자: "기존 글 한글 라벨도 같이 RAW로 정리해줘." 라벨값은 RAW 영어 그대로 씁니다(공용 → UNISEX, 큰 로고 → Big&Mega Logo, 여유 핏 → 실제 핏 값, 스트리트 → Street). 번역은 중국어만 합니다.

## 순서 (페이지마다)
```
python -X utf8 scripts/label_raw_fix.py values <STEM>    ← 이 페이지의 RAW 라벨값(축별)
review/label_fix/<STEM>.scan.json 읽기                   ← 후보 자리(path·term·ctx). 같은 문자열이 여러 번 나올 수 있음
review/label_fix/<STEM>.fix.json 쓰기                    ← 바꿀 것만
python -X utf8 scripts/label_raw_fix.py apply <STEM>     ← 적용(원본은 plan/backup_1207_labels/ 에 자동 보관)
python -X utf8 scripts/validate_analysis.py <STEM> 2>&1 | grep -E "^\[|✗"   ← 오류가 적용 전보다 늘지 않아야 함
```
- 적용 전에 `validate_analysis.py <STEM>`의 오류 수를 한 번 적어 둡니다.
- 문장 하나를 다른 fix로 두 번 고칠 때는 두 번째 old에 첫 번째 결과를 반영해야 합니다. 같은 문자열 안의 여러 자리는 **fix 하나로 한꺼번에** 고치는 편이 안전합니다(old = 그 문자열 안에서 한 번만 나오는 넉넉한 조각).

## fix.json
```json
[{"path":"verdict.because","old":"스트리트의 두 지역 판매율은 올랐지만 웰니스와 중국 올드머니는","new":"Street의 두 지역 판매율은 올랐지만 Wellness와 중국 Oldmoney는"}]
```
- `old`는 그 문자열 안에서 **한 번만** 나와야 합니다. `new`는 라벨 말만 바꾸고 **숫자는 그대로** 둡니다(도구가 숫자가 바뀌면 거부합니다).
- 조사를 맞춥니다(Street는/Street가 · Wellness는 · UNISEX는).

## 바꿀 것 (분석가가 쓴 설명 문장 속 라벨)
| 한글 | RAW (페이지 values에 있는 값으로) |
|---|---|
| 스트리트·스트릿(라이프스타일), 웰니스, 올드머니, 스포티브, 아웃도어(라이프스타일), 페미닌 | Street · Wellness · Oldmoney · Sportive · Outdoor · Feminine |
| 공용(성별) | UNISEX |
| 큰 로고·빅로고 / 작은 로고·스몰로고(로고 유형) | Big&Mega Logo / Small & Medium Logo (페이지 값 확인) |
| 곡선 와이드 · 세미 와이드 · 세미 오버 · 오버핏 · 슬림핏 | Curved Wide · Semi Wide · Semi Over · Over · Slim (+ "핏"은 붙여도 됨) |
| 여유 핏 · 넉넉한 핏 · 루즈핏 | 문맥상 가리키는 실제 핏 값(Over·Semi Over·Comfortable·Loose 등). **어느 값인지 문맥으로 확정할 수 없으면 바꾸지 말고 보고**합니다 |
| 평직 · 트윌 · 자카드 · 와플 · 코듀로이 | Plain 조직 · Twill · Jacquard · Waffle · Corduroy |
| 기모 · 쭈리 | 페이지 values의 값(Brushed·Fleece Brushed·French Terry 등)이 문맥상 확실할 때만 |

## 그대로 둘 것 (바꾸지 않음)
- **상품 이름**은 그대로 둡니다.
  - MLB 상품명(대개 바로 뒤에 `(품번)`이 붙음). 예: "베이직 스몰로고 나시 티셔츠(3ATOB0163)"
  - 경쟁사·시장 상품명. 예: "룰루레몬 기모 후드", "아디다스 트윌 트랙탑"
  - 무신사·티몰 상품명
- **인용과 고유한 제목**도 그대로 둡니다: 기사 제목, 인스타 문구, VOC 원문이나 원문 번역, 검색 키워드("청치마" 등).
- **설명 괄호**도 그대로 둡니다. RAW 값 바로 뒤 괄호 안의 풀이가 여기에 해당합니다. 예: "Semi Over(한 치수 넉넉한 핏)", "Sportive(남녀 공용 운동복 무드)"
- **glossary 풀이**도 그대로 둡니다.
- **일반 명사**는 라벨이 아니므로 바꾸지 않습니다. 예: "아웃도어 브랜드", "스트리트 패션 기사"

## 금지
- `analysis/<STEM>.json`은 label_raw_fix.py apply로만 바꿉니다. 직접 편집하지 않고, 다른 파일도 건드리지 않습니다.
- 숫자, 문장 뜻, 품번은 바꾸지 않습니다. 검증기를 고치지 않습니다.

## 보고(짧게)
페이지마다 다음을 적습니다.
- 후보 수, 바꾼 수, 그대로 둔 수(이유별 대략)
- 검증 오류가 적용 전과 같은지
- 확정할 수 없어 남긴 자리(한 줄씩)
