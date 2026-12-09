# 카테고리 AI 공통 분석 기준 — 제안별 기준 기록(ledger) (12/8 시범)

새 세션은 이 문서 → `scripts/ledger.py` 머리말 → `plan/ledger_seed_1208.py` 순서로 읽고 이어간다.
R44 문구 교정(agent/R44_DIRECTIVE.md)과는 별도 작업이다. analysis 본문·팩·site/ 는 고치지 않고, 새 파일(analysis/ledger/, site_ledger/)에만 쓴다.

## 1. 왜 — 지금 같은 판단이 여러 곳에 손으로 적혀 있다 (12/8 조사)

| 무엇 | 지금 저장 위치 (같은 내용을 직접 씀) | 연결 방식 |
|---|---|---|
| 판매 근거 | pack internal.* → analysis situation.points[].evidence{ref,value} · numbers(화면용 숫자) · 본문 | ref 는 검증됨, numbers·본문 숫자는 글 |
| 상품 제안 | plan_top.new/hero(+card) · bridge.steps(remove/add/modify) · proposals(ACC v2) · layout.keys(첫 화면) · layout.category(head·act) · headline | 이름·글로만 이어짐 |
| 모델 수 | bridge.start/end · plan_top.cells.models_to · 결정 선택지 이름 'n개' · options_detail.effect · Category head · keys 제안 글 | 서로 대조 없음(검사기가 일부만) |
| 제외 대상 | bridge.remove(품번) · options_detail.drop(이름+품번, 12/8) · options_detail.cells(라벨 조합 개수만) · effect 글 | 화면이 이름 앞부분으로 지움(actTrim) |
| 결정 범위 | dec_logic 이 질문 글에서 '중국·한국·몇'을 찾아 추정 | 글 추정 |
| 지역 | plan_top.cells.regions(라벨 조합 단위 개수) · '한국 전용' 글 | 품번 단위 기록 없음 |
| 확인·할 일 | card.confirm{by,hold,who,when} · keys{by,hold} · options_detail.actions | 같은 조건을 두 곳에 씀 |
| 물량 | scale.alloc / acc_v2.alloc_v2(계산식) · effect 글의 pcs | 글 속 pcs 를 정규식으로 대조(V2_EFF) |
| 주간 | weekly_update → pack_diff → impact_map(분석 경로별 등급) → change_bundle | 분석 '문장' 단위 — 제안·결정 단위 아님 |

## 2. 기준 기록 한 페이지 = `analysis/ledger/<STEM>.json`

```
models    권고 구성의 품번 → 지역 ["KOR","CHN"] | ["*"](품번별 지역 미정). RAW 에서 변화표가 뺀 품번은 없음, 추가는 "ADD:<id>"
attrs     품번 → {ls 라이프스타일, cell 핏·크기}      names 품번 → 화면 이름
decisions [{id, scope: total|KOR|CHN|LS:<v>|LS:<v>@CHN|CELL:<ls>|<cell>, start?, options:[{label(분석 decisions 그대로), count?, ops:{remove:[품번], set:{품번:[지역]}, cells_only?}}]}]
proposals [{id, kind, models, when: present|absent|{regions}, requires:{결정:[선택지]}, basis:[{code, season}], evidence:[{ref,value}], spec:{axis,raw,from,sale,to},
            class(상대 호조), condition(보충 발주), compare, region, raw_change, confirm{by,hold,who,when}, decisions, card(화면 앵커), key(첫 화면 번호), aliases, src(분석 경로), tests}]
actions   [{dec, option, when, who, what, items:[{prop,text}], groups, lead, join, tail, props, follow}]
keys      [{i: 첫 화면 핵심 판단 번호, props:[제안 id]}]
```

### 규칙(바꾼 기준)
1. **선택지 = 품번 연산.** 계산 범위(scope)·개수(count)·빼는 품번(remove)·지역(set)을 데이터로 적는다. 질문·선택지 글에서 범위나 제외 대상을 추정하지 않는다. 품번을 특정할 수 없는 선택지만 `cells_only`(기존 라벨 조합 계산)로 두고 검수 경고로 남긴다.
2. **선택 결과 계산은 하나.** 고른 결정만으로 충돌을 보고(같은 품번을 서로 다르게 두거나, 'n개'가 결과와 다름), 미선택 결정은 결정 순서대로 AI 권고 → 다른 안 → '적용 안 함'으로 맞춘다. 전체 구성 결정(first)·`start` 결정의 'n개'는 출발 구성이라 대조하지 않는다(뒤 결정이 바꾼 수는 결과 줄에).
3. **제안의 생사 = 품번 상태.** 화면의 핵심 판단·상품 카드·모델 수(구성 줄)·확인 후 확정·담당자·복사문이 모두 같은 계산 결과를 읽는다. 빠진 제안은 카드·핵심 판단을 흐리게 하고 '지금 선택(결정 n '…')으로 빠짐'을 붙인다.
4. **제외 상품** = 제안의 품번이 지금 선택에서 빠진 것(지역만 바뀐 것은 아님). 빠진 상품은 확인·할 일에서 빠지되, 빼기를 고른 그 결정의 할 일은 그 상품을 이름으로 부를 수 있다.
5. **상품별 할 일은 상품을 따른다**(`follow`): 그 상품이 남아 있으면 고른 안과 상관없이 남기고(같은 글은 한 번만), 여러 품번을 묶은 문장은 `items/groups` 로 품번별로 쪼갠다.
6. **판단 종류를 섞지 않는다.**
   - 상대 판매 호조 = 같은 카테고리·지역 스타일 가운데값 기준 분류(acc_v2 class)만 근거로 쓴다.
   - 보충 발주 = 목표 재고 주수(팩 target_woc, 사용자 값) 조건만 쓴다. 지금 재고 주수로 '지금이면 보충/보충 안 함'을 계산해 적는다.
   - 사양 변경 = RAW 라벨(from)과 판매 품번 라벨(to)을 팩에서 대조한다.
7. **물량은 기존 계산식**(scale.alloc / acc_v2.alloc_v2)이 같은 조합을 계산했고, 그 모델 수가 기록과 같을 때만 보여 준다. 안별 물량을 더하지 않는다.
8. 숫자는 팩 경로(ref)로만 둔다. 글에만 있는 숫자는 검수 때 경로를 찾아 붙인다(TR 62.0% → internal.label_cuts.TEXTURE.더블니트.st).

## 3. 도구
| 명령 | 하는 일 |
|---|---|
| `python -X utf8 plan/ledger_seed_1208.py [ST]` | 시범 4페이지 기록 만들기(결정적 — 두 번 돌려도 같음). RAW·권고 구성·선택지 이름·할 일 글은 자동, 품번 연산·연결은 이 파일에 손으로 |
| `python -X utf8 scripts/ledger.py check ST…` | 자동 검수: 시즌·RAW 수·변화표 빼기/추가 = 기록 · 근거 값 = 팩 · 근거 품번 시즌 · 지역 · 사양(라벨) · 호조 분류 · 보충 조건 · 모든 조합의 충돌 · 기록 모델 수 ↔ 계산식(cells) · 빠진 상품의 할 일 잔존 · 계산식 실패 = 보류 |
| `python -X utf8 scripts/build_site.py ST --ledger --out site_ledger` | 기록을 실은 화면(시범). site/ 에는 쓰지 않음(막혀 있음) |
| `python -X utf8 review/ledger_test.py [ST]` | 화면 JS 계산 = 파이썬 계산(전 조합·결정 하나씩) · 네 사례 · 화면 = 복사 |
| `python -X utf8 scripts/ledger.py impact ST --old history/<지난주>/packs/ST.json [--bundle review/weekly/<주>/ST_weekly.json] [--apply]` | 주간: 바뀐 근거 → 연결된 제안·결정·첫 화면 판단만, 판단 뒤집힘(tests)·근거 경로 없음 → 보류, 첫 화면·Category·헤드라인에 남은 이전 판단 후보. --apply 는 근거 값·'다시 볼 것'·보류 표시만(같은 입력 두 번째는 적용 0) |
| `scripts/weekly_update.py` ⑦ | 기록이 있는 페이지는 보고서에 '기준 기록 영향' 표를 붙인다 |

## 4. 시범 결과 (12/8)
- 기록: TR 11 제안·30 할 일(조합 243) · WP 16·11(48) · SK 10·10(27) · HOB 7·11(16). `ledger.py check` 4페이지 오류 0.
- 화면 JS = 파이썬: 전 조합 334개 모델 수·충돌 수, 결정 하나씩 43경우 결정 상태·할 일 모두 같음.
- TR: 26F 3FTRB0164(판매율 70.1%, WEAVE Double Knit) → 27F RAW 3FTRA0174(WEAVE Brushed Interlock) → 원단 Double Knit 제안(결정 2 권고에서만 살아 있음). 근거 = 품번 판매율·TR 평균 50.3%·TEXTURE 더블니트 62.0% vs 기모·플리스 37.2%. 결정 2 'RAW 그대로' → 카드·핵심 판단 1 흐림, 원단 할 일 빠짐, 되돌리면 복원.
- WP: 결정 1 'UNISEX 1개만 신규' → 여성 스트링 카드·핵심 판단 2 흐림, 시착 확인·견본 할 일 빠짐, 다른 결정 할 일 4줄 그대로, UNISEX 카고 수주 확인 남음. 결정 5 할 일의 'UNISEX 카고 국내 배정' 부분은 결정 1 '두 신규 모두 보류'면 빠짐(검수가 찾은 잔존).
- SK: Oldmoney 0개(결정 1 '7개') → 구성 줄 '12 → 7개(한국 7·중국 5) · 더 빼는 것 3FSKA0574·3FSKA5176', 카드 2장·핵심 판단 3 흐림, 확인·할 일·복사에 Oldmoney 없음. Oldmoney 1개(결정 3 '1개') → '12 → 8개 · 3FSKA5176', 스웨이드만 빠지고 플리츠 벨트 미니 사양 할 일은 남음(상품을 따르는 할 일). 새로고침 유지, 되돌리면 복원.
- HOB: 상대 판매 호조(팩 class 세 지역 '호조', 가운데값 기준) · 사양 개선(탈착 크로스 스트랩) · 컬러 추가 · 보충 발주(목표 14주, 지금 재고 주수 한국 21.6·중국 30.6·동남아 등 15.8 → 지금이면 보충 안 함)가 서로 다른 기록. '이월하지 않는다' → 넷 다 빠짐.
- 주간: TR·SK 11/29 → 12/06 시뮬레이션에서 근거 바뀐 제안·다시 볼 결정·핵심 판단만 찾음, 같은 입력 두 번째 적용 0(결과 해시 같음). TR 판매율을 TR 평균 아래로 바꾼 팩으로 돌리면 3FTRA0174 제안 보류 + 핵심 판단·Category 글을 잔존 후보로 냄.
- 회귀: site/ 기본 빌드(기록 없음)는 그대로 — drop_check·SK 스웨이드·TR 링크 통과.

## 5. 전체 확대 전에 남은 문제
1. 품번 단위 지역 계획이 없다: WP 결정 5처럼 라벨 조합 개수만 있는 선택지는 제외 품번을 적지 못한다(`cells_only` 경고). 확대 전에 지역 배정을 품번으로 적는 단계가 필요.
2. 기존 계산식(cells)과 기록이 다른 곳: HOB 결정 4 '중국 2개로'는 cells 가 Mini 를 지역 0인 채 1개로 세어 8개, 기록은 7개 → 그 조합 물량은 화면에 내지 않음. cells 쪽을 고칠지 결정 필요.
3. 뒤 결정의 선택지 이름에 절대 개수('중국 6개')가 있으면 앞 결정이 바뀔 때 '적용 안 됨'이 된다(SK 결정 1 '7개' → 결정 2). 이름을 연산('한국 전용 3개 유지')으로 쓰는 편이 낫다.
4. 연결(품번 연산·할 일 쪼개기·제안 종류)은 페이지마다 손으로 적는다(시범 4페이지 seed 파일 315줄 — 공통 함수 포함). 분석 에이전트가 기록을 같이 쓰도록 지시서·검사기에 넣어야 확대 가능.
5. 글(카드·핵심 판단·Category·헤드라인)은 아직 기록에서 생성하지 않는다 — 화면은 '살아 있음/빠짐'·개수·할 일·확인만 기록을 따른다. 주간 잔존 검사는 후보만 낸다.
6. 기록은 분석 decisions 이름에 묶여 있어 이름이 바뀌면 check 가 '다시 만들 것'을 낸다(seed 다시 실행).
7. 카드 confirm 에 보류 조건(hold)이 빠진 제안이 SK 4·WP 2·TR 1 (경고).
8. validate_analysis 는 아직 기록을 읽지 않는다(검수는 ledger.py check 따로).
