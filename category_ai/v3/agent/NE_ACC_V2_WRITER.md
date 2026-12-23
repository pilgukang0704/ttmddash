# 용품 v2 품목 원고 에이전트 지시 (12/22)

## 사용자 지시(그대로)
"용품쪽 보는데, DNA도 의류를 언급 자꾸하고, 판매율은 물론 중요하지만 용품은 지속 리오더를 하는거라 판매율은 보조지표로 쓰고 ss 3~8월 FW 9~2월 기간 판매로 이야기 해야하는거야 현재 FW는 전주까지 실적을 전년도와 비교하면서 해야하고, 그러니깐 소진율이 100%를 넘는 계산이 나오는거고, 용품 레포트가 좀 빈약하고 조건이 다른데 의류랑 비교하는 문구가 나와 용품은 용품대로 계산하고 분석해야해 DNA snowflake 테이블 참고해서 용품만 따로 빼서 적용해야하고"

기획서: agent/NE_ACC_V2_PLAN.md (원인 표·순서도·문장 기준). 먼저 읽는다.

## 이미 된 것(내가 함, 다시 하지 않는다)
- 계산: scripts/ne_acc_period.py → review/new/<STEM>_accp.json. 지역별 기간 판매·전년 같은 기간·증감·주별 흐름·라이프스타일/칸/스타일 표, 새 판정(모델 주평균 기간 판매 ≥ 가운데값 & 재고 주수 < 가운데값 = 호조, 둘 다 반대 = 부진). ne_calc.py 가 이 판정을 calc(review/new/<STEM>_calc.json)에 반영한다.
- 연중 품번(26N) 창 밖 판매가 섞이던 오류를 고쳐 물량을 다시 계산했다(변화표 review/new/ACC_V2_change.md).
- DNA: cache/dna_acc/<STEM>.json = Snowflake MLB_DNA 회장님 주간회의 기록에서 용품 구간만 뽑은 원문(날짜·회의·구간·줄). 의류 DEF 정의는 쓰지 않는다.
- 화면: scripts/ne_acc_v2.py 가 PART 01을 '기간 판매 리뷰'(①~⑤ + 결론)로, DNA 파트를 '용품 DNA·회의'로 바꾸고 의류 비교 문장·소진율을 고친다. 숫자 표·KPI·주별 선은 계산값으로 자동으로 그린다. **문장(제목·해석·결론·DNA 대조)은 이 원고 파일에서 읽는다.**
- 공용 원고 생성기(ne_write_acc.py 등)의 의류 비교·판매율 가운데값 판정 문장은 이미 고쳤다.

## 내가 맡긴 일(품목마다)
1. **분석 원고** `analysis/new/acc_v2/<STEM>.json` 작성(아래 형식). 이게 핵심이다 — 지금 용품 보고서가 빈약하다는 지적이 있었다. 계산 파일을 직접 열어 숫자를 보고 분석한다(결론 먼저 정하지 말 것).
2. **맨 위 핵심 인사이트** `analysis/new/acc_v2/<STEM>_insight.json` 작성(아래 형식). 지금은 "판매율 52.2%로 호조"처럼 판매율이 앞에 선다 → 기간 판매·전년 같은 기간·모델 주평균 판매가 앞에 서고 판매율은 괄호 보조로.
3. **품목 원고 스크립트의 판매율 주도 문장 정리**: 내 그룹 품목 스크립트(scripts/ne_write_<IT>.py, ne_write_<IT>_FW.py)와 내 그룹 모듈(아래 표)에서 화면에 나가는 문장 중
   - 판매율이 주어인 판정 문장 → 기간 판매(또는 모델 주평균 기간 판매)가 앞, 판매율은 "(판매율 n%, 보조)" 정도로 뒤에
   - 새 판정과 다른 호조/부진 주장 → accp 등급대로 고친다(판정이 바뀐 칸·모델은 accp 의 class_changes, cells[].cy.class)
   - 의류와 비교하는 말, '소진율'(→ '이니셜 대비 판매'), 필드 이름·코드
   숫자는 b.p/b.n 같은 기존 근거 도구로 calc 경로에서 읽는다(새 숫자를 손으로 쓰지 않는다). 기간 판매 숫자가 calc 에 없으면 ne_acc_v2 화면 표가 이미 보여 주므로, 문장에서는 비교 방향만 말하거나 accp 를 json 으로 읽어 쓴다.
4. 빌드·검사(아래 순서). 오류 0까지.

## 원고 형식 — analysis/new/acc_v2/<STEM>.json
```json
{
 "s1": {"head": "① 제목 문장", "note": "해석 2~4문장"},
 "s2": {"head": "...", "note": "..."},
 "s3": {"head": "...", "note": "..."},
 "s4": {"head": "...", "note": "..."},
 "s5": {"head": "...", "note": "..."},
 "end": "판매 진단 결론 2~4문장 — 진단에서 다음 시즌 구성 방향으로 잇는다",
 "p1_q": "(선택) PART 질문 한 문장",
 "dna_head": "DNA 파트 ① 제목 문장",
 "dna": [{"src": "2026-12-20 28SS 모자 방향성 보고", "says": "회의가 말한 것(요지, 1~2문장)", "shows": "판매가 보여 준 것(accp 숫자)", "plan": "다음 시즌 구성에 반영한 것 / 반영 안 한 것과 이유"}],
 "dna_end": "DNA·회의 결론 1~3문장"
}
```
각 절 분석 내용(빈약하지 않게, 숫자로):
- s1 기간 판매: 한국·중국 기간 판매 vs 전년 같은 기간, **어느 주부터 차이가 벌어졌는지**(weekly 의 cy·ly_week), 최근 4주 흐름(last4 vs last4_ly), FW는 진행 중(전주까지). 전년 판매 모델 수가 적어 증감이 큰 경우(models_ly) "전년 모델 수가 달라 증감은 참고"를 밝힌다.
- s2 라이프스타일 × 칸: 증감을 만든 칸을 pcs 로(예: "한국 감소 29,827pcs 중 Street × D Fit 이 75,567pcs 줄었다" 식, 계산 가능할 때), 모델 한 주당 판매·재고 주수로 호조/부진 이유, 판정이 바뀐 칸.
- s3 모델: 1위 모델의 비중(집중도), 이어지는 품번 vs 새 품번, 이월 재고 판매(carry_sale) 비중, 판매 주수가 짧은데 주평균이 높은 모델.
- s4 리오더·재고: 이니셜·리오더·리오더 비중, 이니셜 대비 판매(100% 넘으면 리오더로 판 것), 이니셜을 넘은 주, 재고 주수, 품절 손실(있을 때만). 다음 시즌 이니셜·리오더 운영에 주는 뜻.
- s5 한국·중국: 두 지역의 증감·1위 칸·주평균이 어떻게 다른지, 다음 시즌 지역 배분에 주는 뜻.
- end: "[근거] 때문에 [결론]합니다" 꼴. 다음 시즌 방향은 페이지에 이미 있는 결정(유지·확대·시장 추가·새 컬러·업그레이드, 물량)과 같은 쪽으로만 — **물량·모델 수 결정은 바꾸지 않는다**(바꿔야 한다고 보면 보고에 적는다). 제안 3방향: 호조 상품 + 새 컬러 · 시장에 있고 MLB에 없는 상품 추가 · 호조 상품 업그레이드.
- dna: cache/dna_acc/<STEM>.json rows 만 출처로(3~6행, 이 품목을 직접 다룬 hit 행 먼저). src 에는 그 행의 날짜(dt)를 꼭 넣는다(검사기가 날짜로 맞춘다). 행이 0개면 "dna": [] 로 두고 dna_head 에 "회의 기록에 이 품목 구간이 없다"를 쓴다. 회의 원문이 다른 품목 이야기면 쓰지 않는다.

## 인사이트 형식 — analysis/new/acc_v2/<STEM>_insight.json
기존 scripts/ne_assets/insight_spec.json 의 그 품목 항목을 읽어 같은 틀로 다시 쓴다(공유 파일은 고치지 않는다 — 내가 나중에 합친다).
```json
{"main": "한 줄 결론(근거 때문에 결론)",
 "items": [{"t": "문장 {a}pcs ...", "v": {"a": ["accp", "regions.KOR.item.cy.sale", "n0"]}, "need": [], "check": []}]}
```
값 종류: `["accp", "<경로>", "n0"|"f1"|"pct"]`(review/new/<STEM>_accp.json; 경로 예 `regions.KOR.item.growth`, `regions.CHN.cells[Street|S Fit].cy.wk_avg`, `regions.KOR.lifestyles[Street].cy.sale`, `styles[3ACPB096N].regions.KOR.sale`; pct = 부호 없는 절댓값, 문장에 많/적을 씀), 기존 `["rx", 정규식, 그룹]`도 된다. items 3개. 판매율은 괄호 보조로만.

## 문장 기준(전부)
- humanizer-kr(~/.claude/skills/humanizer-kr/SKILL.md, 'Korean AI-Writing Tells' 5묶음): 주어·목적어, 숫자에는 "무엇의 무엇", 번역투·명사 나열·의인화 금지, 같은 대상은 같은 단어. audit_korean_text.py 는 실행하지 않는다.
- 존댓말 '합니다'체. 압축 틀·화살표 나열 금지, 온전한 문장.
- 기간 표기: 28S 페이지 "26S 기간 판매(3/1~8/30)" vs "25S 같은 기간"; FW 페이지 "26F 기간 판매(9/1~12/20, 전주까지)" vs "25F 같은 기간". 화면 표가 기간을 이미 보여 주니 문장마다 날짜를 반복하지 않아도 된다.
- 판매율은 보조: 판매율이 주어가 되는 문장을 만들지 않는다. "소진율" 금지 → "이니셜 대비 판매".
- 의류와 비교·의류 기준 언급 금지(용품은 용품대로).
- 라벨값 RAW 영어 그대로(Street, S Fit, black …). 품목 이름은 기존 사이트 한글 이름(언스트럭처 볼캡 등). 필드 이름·코드·snake_case 금지.
- 숫자는 accp·calc·DNA 캐시에 있는 값만(반올림은 소수 1자리까지 그대로). 합·차를 쓸 때는 accp 값으로 계산해 쓰고, 검사기가 못 찾으면 보고에 계산식을 적는다.
- 증감 문장: "n개에서 m개로", "A보다 x% 많습니다/적습니다". 모호한 동사(강했다·키운다) 대신 행동어.

## 그룹 · 품목 · 내가 고쳐도 되는 모듈
| 그룹 | 품목(STEM) | 품목 스크립트 | 고쳐도 되는 그룹 모듈 |
|---|---|---|---|
| 모자 | UBC_28S UBC SBC_28S SBC HAT_28S BNE | ne_write_UBC(.py/_FW) SBC HAT BNE_FW | ne_write_hat_kit.py |
| 신발 | SNK_28S SNK CHK_28S RUN_28S LNR_28S LNR SMS_28S | ne_write_SNK(.py/_FW) CHK RUN LNR(.py/_FW) SMS | ne_write_shoes.py (UBC 원고도 이 파일의 Shoe 를 가져다 쓴다 → 고칠 때는 신발 분기 안에서만, agent/NE_ACC_SHARED_EDITS.md 에 한 줄 기록) |
| 가방 | CRB_28S CRB HOB_28S HOB TOB_28S TOB POU_28S BGX | ne_write_CRB HOB TOB POU (.py/_FW) BGX_FW | ne_write_bag.py |
| 기타 | SOX_28S SOX ETC_28S ETC | ne_write_SOX ETC (.py/_FW) | ne_write_acc_lt.py |
ne_write_acc.py(전 용품 공용)·ne_acc_v2.py·ne_acc_period.py·ne_calc.py·build_site.py·ne_insight.py 는 고치지 않는다. 필요하면 보고에 "무엇을 왜"를 적는다.

## 돌리는 순서(품목마다, 한 품목씩)
```
cd category_ai/v3
export NE_PACKS="$(pwd)/new/r79/override/packs" NE_STEM=<STEM>
PY=C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe
$PY -X utf8 scripts/ne_write_<...>.py            # 품목 원고(28S = ne_write_<IT>.py, FW = ne_write_<IT>_FW.py)
bash scripts/ne_run_stem.sh <STEM> > /tmp/stem_<STEM>.log 2>&1   # 끝 줄 확인, 오류면 로그
$PY -X utf8 scripts/ne_insight.py <STEM>
$PY -X utf8 scripts/ne_qa/acc_check.py <STEM>     # 오류 0
$PY -X utf8 scripts/ne_qa/accshot.py <STEM> <scratch 폴더>   # PART 01·DNA·막대 캡처 + 화면 전체 글
```
- ne_run_tail.sh(발표본·메인 목록)는 돌리지 않는다 — 공유 파일(site_round/index.html)을 고쳐서 내가 끝에 한 번에 돈다.
- 캡처(<STEM>_p1.png, _p3.png)를 직접 보고, <STEM>_acc_text.txt 를 처음부터 끝까지 읽는다(접힘까지 펼친 글). 틀 문장·0개·다른 품목 이름·판매율 주도 문장·의류 언급이 남았는지.
- scripts/ne_qa/review.py <STEM> 도 돌려 "문제 없음"인지 본다(clarity 오류 0).

## 금지
- 게시(publish.py, aws s3)·git·wrangler 금지. Snowflake 는 SELECT 만(필요 없으면 쓰지 않는다).
- 의류 페이지(특히 28S 21개)·다른 그룹 품목 파일을 건드리지 않는다. NE_ALLOW_28S 쓰지 않는다.
- 덮어쓰기 전 history/<파일>.bak_1222_accv2w 백업.
- hub/README.md, hub/plan/, hub/portal/, hub/registry/*, FNF_DATA_PROJECT_CONTEXT.md, docs/, .env, *.p8, venv_py311, browser_profile, .git 는 건드리지 않는다.
- 백그라운드 폴링 감시·로컬 서버 금지(accshot 은 파일로 연다).

## 보고(한국어, humanizer-kr, 짧게)
품목별: acc_check 결과(오류·경고·화면 '판매율' 횟수 전→후), 원고에서 찾은 핵심 발견 2~3개(숫자), 고친 스크립트, 물량·결정을 바꿔야 한다고 본 곳(바꾸지 않음), 남은 문제.
