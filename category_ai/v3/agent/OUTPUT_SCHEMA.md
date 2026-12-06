# 결과 틀 — `analysis/<ITEM>.json`

UTF-8 JSON 한 개. 화면(build_site.py)이 이 구조를 그대로 그린다. 키 이름을 바꾸지 않는다.

```jsonc
{
  "item": "DJ",
  "as_of": "2026-11-22",              // pack meta.sales_week
  "analyst": "Claude Code",           // 또는 "Codex"
  "headline": "verdict.do 와 같은 문장",
  "verdict": {                         // 화면 맨 위 결론 3줄 (필수)
    "do": "무엇을 한다 — 27F ○○은 N개에서 M개로 줄이고(늘리고), ~한다 (50자 안팎)",
    "because": "가장 강한 판매 근거. 숫자 + 비교 기준(작년 같은 주·평균 등)",
    "watch": "놓치면 안 되는 위험(지역 차이·표본 등)"
  },
  "glossary": [{"axis": "라이프스타일", "value": "Sportive", "ko": "스포티브", "means": "야구·스포츠 로고 무드"}],   // 분석에 나온 라벨 값 전부 (3-H ②)
  "situation": {                       // 1막. 현재 상황 종합 (필수) — 화면 맨 위 제목이 situation.headline
    "headline": "지금 상황 한 문장(숫자 1~2개, 50자 이내 — 규칙서 3-E ①). 화면 맨 위 첫 줄",
    "why": [                           // '지금' 줄의 사실마다 이유와 근거 (규칙서 3-F ⑨) — 필수 2~3개
      {"fact": "다운 판매량이 작년 같은 주보다 15.7% 적다", "reason": "왜 그런지 한 문장(원인 — 사실 반복 금지)",
       "basis": ["근거 한 줄(숫자+비교 기준, 출처 A)", "근거 한 줄(출처 B — 사내 판매 밖 자료 1개 이상)"], "evidence": [Evidence]}
    ],
    "region_view": {                   // 한국·중국 분리 진단 (규칙서 3-F ①) — 필수
      "headline": "한국과 중국이 어디서 같고 어디서 갈렸나 한 문장",
      "both": "둘 다 잘 팔린 라벨(라벨 이름+값, 각 지역 판매율과 지역 평균)",
      "korea": "한국에서만 잘 팔린 라벨", "china": "중국에서만 잘 팔린 라벨", "weak": "둘 다 약한 라벨",
      "growth": "지역별 작년 같은 주 대비 판매량을 MLB 의류 전체와 비교한 한 문장",
      "evidence": [Evidence]           // 6개 이상. internal.axes.<축>/<값>/kor_st·chn_st·kor_idx·chn_idx, internal.brand_region…
    },
    "points": [                        // 출처별 진단 6~9개. source 순서: 자사 판매 → 지역 → 라벨 → 한국 시장 → 중국 시장 → 경쟁사 → SNS → VOC
      {"source": "자사 판매|지역|라벨|한국 시장|중국 시장|경쟁사|SNS|VOC",
       "title": "결론형 제목(30자 안팎)", "text": "2~3문장, 숫자 포함",
       "numbers": [{"label": "한국 판매율", "value": "13.6%", "compare": "작년 같은 주 19.2%"}],   // 2~4개
       "images": [{"label": "브랜드·상품명", "img": "pack에 있는 이미지 주소", "url": "링크"}],    // 한국 시장·경쟁사·SNS는 3~6장 필수
       "keys": [{"tag": "가격|기능|날씨·시점|컬러|겉감·소재|핏·기장|충전재|채널|수요", "text": "35자 안팎, 숫자 포함"}],   // 한국 시장·중국 시장·경쟁사 3~5개 (3-G ⑤)
       "why": "이 결론이 왜 그런지 한 문장 + 근거 출처(괄호)",   // 필수
       "products": ["3ADJB8066"],     // 자사 판매·지역·라벨은 26F 품번 3~6개 필수(사진 카드로 나옴)
       "evidence": [Evidence]}          // 2개 이상. 경쟁사는 pack 근거 + web 근거 둘 다
    ]
  },
  "news": [                            // 기사로 본 시장 8~12건 (규칙서 3-E ③). 한국·중국·글로벌 각 2건 이상
    {"region": "한국|중국|글로벌", "topic": "시장|경쟁사|가격|소재·상품|날씨·시점|소비자",
     "date": "2026-11", "fact": "무슨 일(기사 숫자 그대로)", "meaning": "MLB에 뜻하는 것(구성·가격·시점 중 무엇을 바꾸나)",
     "links": ["R1", "P2"], "evidence": [{"src": "web", "ref": "[3]"}]}
  ],
  "directions": {                      // 2막. 차기 시즌 방향성 (필수)
    "dna_fit": [{"axis": "② 여성 × 몸매 보완", "dna_says": "DNA 문서가 말하는 것(짧은 인용)", "sales_shows": "26F 판매·시장 숫자가 보여 준 것", "plan_27f": "그래서 27F에 무엇을 몇 개·어떻게", "evidence": [Evidence]}],   // 2~4개, brand_dna 근거 포함, 판정 칸 없음 (3-H ③)
    "region_split": {"한국": "…에 집중(35자 이내, 라벨 이름 포함)", "중국": "…에 집중"},   // 규칙서 3-F ②
    "answer_terms": [{"term": "기본형", "means": "무드 Active · 로고 작음 · 장식 없음"}],    // 답에 나온 유형 말 풀이 (3-F ③)
    "answer": "다음 시즌 답 한 문장 — 45자 이내(규칙서 3-E ①). 화면 맨 위 둘째 줄",
    "headline": "이 시장에서 어떤 자리를 잡을지 — 어디서, 무엇으로 이기나 (규칙서 3-D, 90자 안팎. '무엇을 줄인다'의 나열 금지)",
    "logic": [                         // 헤드라인의 근거 3~4줄. 서로 다른 출처 3개 이상, 외부 출처 1개 이상
      {"source": "자사 판매|지역|라벨|한국 시장|중국 시장|경쟁사|SNS|VOC|전략·회의", "text": "근거 한 줄(숫자 + 비교 기준)", "evidence": [Evidence]}
    ],
    "giveup": "이 방향을 택해서 하지 않는 것(버리는 선택) 한 문장",
    "items": [                         // 4~6개
      {"id": "R1", "move": "늘린다|줄인다|새로 넣는다|지킨다|나눈다", "dna": "연결된 DNA 축 이름",
       "title": "여성 경량 슬림 숏을 늘린다", "text": "왜 그런지 2~3문장",
       "support": {                    // 여섯 출처 모두 적는다
         "자사 판매": {"sign": "같은 방향|반대|엇갈림|자료 없음", "text": "한 줄 + 숫자", "evidence": [Evidence]},
         "한국 시장": {"sign": "...", "text": "...", "evidence": []},
         "경쟁사":   {"sign": "...", "text": "...", "evidence": []},
         "SNS":     {"sign": "...", "text": "...", "evidence": []},
         "VOC":     {"sign": "...", "text": "...", "evidence": []},
         "전략·회의": {"sign": "...", "text": "...", "evidence": []}
       },
       "images": [{"label": "", "img": "", "url": ""}],   // 선택: 방향을 보여 주는 참고 사진 2~4장
       "plan_ids": ["P1"]}
    ]
  },
  "insights": [                        // AI 판단 5~8개 (필수) — 자료를 겹쳐야 보이는 것
    {"id": "I1", "type": "숨은 승자|숨은 위험|시장 공백|자료 간 충돌|지역 차이|시점|가격|조합",
     "title": "결론형 제목", "observe": "관찰(숫자)", "interpret": "해석", "counter": "반론·다른 설명", "conclusion": "그래서 무엇을 한다",
     "confidence": "높음|중간|낮음", "confidence_why": "한 줄",
     "sources": ["자사 판매", "경쟁사"],          // 2개 이상: 자사 판매·한국 시장·중국 시장·경쟁사·SNS·VOC·전략·회의
     "styles": ["관련 품번"], "images": [{"label": "", "img": "", "url": ""}], "evidence": [Evidence]}
  ],
  "strategy": {
    "lines_axis": "PRDT_WEIGHT",       // 라인을 나눈 pack 라벨 축 key — 화면의 '판매량 변화 나눠 보기'가 이 축으로 나온다
    "lines": [                         // 라인별 전략 2~4개 (3-G ②) — DJ: 경량·스탠다드·헤비
      {"line": "헤비", "verdict": "늘린다|지킨다|줄인다|바꾼다", "now": "누적 + 최근 3주 흐름(작년 같은 주 대비)", "why": "원인",
       "plan": {"models_now": 22, "models_reco": 14, "spec": "남기고 강화할 사양", "price": "가격대", "timing": "언제 → 언제(날짜)", "region": "한국/중국"},
       "products": ["3ADJB2766"], "dna": "DNA 축", "evidence": [Evidence]}
    ],                        // 구성 전체의 전략 (필수)
    "portfolio": [                     // 기준 구성의 모든 품번을 역할 하나에 배정(빠짐·중복 없이)
      {"role": "핵심|성장|시험|정리", "name": "묶음 이름", "labels": "라벨 조합", "region": "공통|한국 우선|중국 우선",
       "why": "2문장", "styles": ["기준 구성 품번"], "add_names": ["bridge add 의 name"], "plan_ids": ["P1"], "evidence": [Evidence]}
    ],
    "region": {"korea": {"text": "지금 상황", "do": ["할 일 1", "할 일 2", "할 일 3"], "evidence": [Evidence]},
               "china": {"text": "", "do": [], "evidence": []}},
    "price": {"text": "2~3문장", "bands": [{"band": "25만원 미만", "mlb": "우리 구성(모델 수·비중)", "market": "시장(무신사·경쟁사)", "note": "판단"}], "evidence": [Evidence]},
    "timing": {"text": "출고·리오더·서브시즌 2~4문장", "evidence": [Evidence]},
    "color_material": {"text": "2~3문장", "keep": ["지킬 것"], "add": ["넣을 것"], "drop": ["뺄 것"], "images": [], "evidence": [Evidence]},
    "scenarios": [{"name": "보수안|권고안|공격안", "models": 60, "what": "무엇이 다른가", "upside": "얻는 것", "risk": "위험"}]
  },
  "summary": [                         // 핵심 3~5개. 화면 맨 위
    {"text": "결론 문장", "strength": "강|중|약", "evidence": [Evidence]}
  ],
  "kpis": [                            // 숫자 카드 4~6개 (pack 값 그대로)
    {"label": "26F 판매율(TTL)", "value": "16.2%", "sub": "25F 같은 주 17.5%", "tone": "neg|pos|neu", "evidence": [Evidence]}
  ],
  "sales": {                           // 1. 현재 판매 진단
    "text": "3~5문장",
    "by_region": [{"region": "KOR", "text": "...", "evidence": [Evidence]}],
    "drivers": [{"text": "끌고 가는 것", "styles": ["품번"], "evidence": [Evidence]}],
    "drags":   [{"text": "막는 것",   "styles": ["품번"], "evidence": [Evidence]}]
  },
  "labels": [                          // 2. 라벨 효율 (판매율이 크게 갈리는 축 위주 4~7개. 통계값은 문장에 쓰지 않는다)
    {"axis": "PRDT_WEIGHT", "axis_name": "중량 등급", "finding": "...", "certainty": "확실|조건부|신호",
     "winners": ["Light"], "losers": ["Heavy"], "evidence": [Evidence]}
  ],
  "plan_check": [                      // 3. 27F RAW 구성 점검
    {"axis": "LENGTH_NM", "value": "Semi Crop", "status": "정합|점검|입력 보완", "text": "...", "evidence": [Evidence]}
  ],
  "market": {                          // 4. 시장·경쟁사
    "korea": {"text": "...", "evidence": [Evidence]},
    "china": {"text": "...", "evidence": [Evidence]},
    "competitors": [{"brand": "Bosideng", "region": "CN", "move": "무엇을 했나", "number": "수치", "so_what": "MLB에 주는 의미", "evidence": [Evidence]}]
  },
  "sns": {"text": "...", "signals": [{"text": "...", "evidence": [Evidence]}]},
  "voc": {
    "china": [{"theme": "핏", "text": "한국어 요약 (원문: 显臃肿)", "evidence": [Evidence]}],
    "korea": [{"theme": "보온", "text": "...", "evidence": [Evidence]}]
  },
  "common_axes": [                     // 7. 공통 기준 비교에서 읽은 것
    {"axis": "기장", "text": "...", "evidence": [Evidence]}
  ],
  "gaps": [                            // 8. 부족한 점 3~7개
    {"id": "G1", "type": "시장 공백|과잉 구성|전략-RAW 불일치|품질·VOC|입력 공백",
     "title": "짧은 제목", "text": "2~3문장", "severity": "상|중|하",
     "styles_27f": ["27F 품번"], "evidence": [Evidence]}
  ],
  "next_plan": [                       // 9. 차기 구성 제안 4~8개
    {"id": "P1", "action": "확대|유지|축소|신규|점검",
     "name": "우리말 짧은 제목 (예: 여성 경량 슬림 숏) — 필수, 화면 제목",
     "target": "라벨 조합 (예: WOMEN'S × Slim × Semi Crop × Light) — 화면에선 작게",
     "plain": "쉬운 말 두 문장(100자 안팎). 왜 + 무엇을 몇 개. 개수는 bridge의 이 제안 증감과 같게 — 필수",
     "models_now": 9, "models_reco": 13,          // 27F RAW 현재 모델 수 → 권고(정수). 모르면 null
     "why": "근거 요약 2문장", "risk": "리스크 1문장", "gap_ids": ["G1"],
     "styles_27f": ["해당 27F 품번"], "refs": [{"label": "참고 상품/게시물", "img": "이미지 URL", "url": "링크"}],
     "strength": "강|중|약", "evidence": [Evidence]}
  ],
  "bridge": {                          // 9-1. 모델 수 다리표: 27F RAW 총수 → 권고 총수 (제안끼리 겹치는 품번을 두 번 세지 않는다)
    "start": 74, "end": 60,             // start = 27F RAW 모델 수(pack ny_n), end = 권고 총 모델 수
    "steps": [                          // 단계별 증감. start + Σdelta = end 이어야 함(검증기 검사)
      {"label": "헤비 베이직 롱 정리", "delta": -3, "plan_id": "P3", "remove": ["27F 품번"], "add_note": "신규면 무엇을"},
      {"label": "여성 경량 슬림 신규", "delta": 2, "plan_id": "P1", "add_note": "설명",
       "add": [{"name": "신규 모델 이름", "like": "닮은 기존 품번(사진·라벨을 빌림)", "labels": {"PRDT_WEIGHT": "Light"}}]},   // delta + 이면 add 개수 = delta (매트릭스에 놓는 용도)
      {"label": "구스 90:10 사양 전환", "delta": 0, "plan_id": "P6", "modify": ["27F 품번"], "modify_note": "구스 90:10으로 변경"}
    ]
  },
  "decisions": [                       // 10. 담당자 결정 항목 3~5개
    {"id": "D1", "question": "질문", "options": ["A안", "B안"], "recommend": "A안", "why": "1줄", "plan_ids": ["P1"]}
  ],
  "data_gaps": ["판단을 막은 데이터 공백(무엇을 채우면 좋아지는지)"],
  "derived": [                         // 직접 계산한 숫자(검증기가 다시 계산)
    {"name": "Light 모델 증가", "expr": "21-18", "value": 3}
  ]
}
```

## Evidence
```jsonc
{"src": "pack", "ref": "internal.axes.PRDT_WEIGHT/Light/cy_idx", "value": "1.56"}
{"src": "pack", "ref": "internal.summary.KOR.cy.st", "value": "13.6"}
{"src": "pack", "ref": "market.musinsa.category_share/경량 패딩/패딩 베스트", "value": "25.0"}
{"src": "web",  "ref": "[12]", "value": "Bosideng 상반기 매출 +2.0%"}
```
- pack ref: JSON 경로를 `.`로, 목록 안 행은 `/값/필드`로 (axes는 key, rows는 value 기준). 검증기가 실제 값을 찾아 `value`와 맞는지 본다.
- 자유 경로가 어려우면 `{"src":"pack","ref":"md:<섹션 번호>","value":"..."}`도 허용(검증기는 그 숫자가 pack 안에 있는지만 본다).
- 문장(`text`·`why` 등)에 쓴 숫자는 전부 pack·web 파일·derived 중 하나에 있어야 한다(검증기 검사).


## 11차 추가 칸 (규칙서 3-I)
- `cites: ["mu:5401055", "ct:…", "ig:…"]` — 시장 상품 인용. 넣을 수 있는 곳: situation.why[], situation.points[], situation.region_view, directions.items[], strategy.lines[], next_plan[], insights[].
- `trace: [{"from": "판매|한국과 중국|한국 시장|중국 시장|경쟁사|SNS|VOC|MLB DNA|기사|AI 판단 I3", "note": "어떤 발견을 어떻게 썼나"}]` — strategy.lines[], next_plan[] 에 2개 이상.
- bridge.steps[].add[].`ref_market: ["mu:…"]` — 새 모델이 겨냥하는 시장 상품 1~3개. modify 품번은 `modify_ref: {"<품번>": ["mu:…"]}` (선택).

## 13차 추가 칸 (규칙서 3-K)
- bridge.steps[].`remove_why: {"<품번>": "이 품번을 빼는 이유(가격·리딩 예상 품번·발주 예상·라벨 판매율·지역·VOC, 40자 이상)"}` — remove 의 모든 품번
- bridge.steps[].`modify_how: {"<품번>": "무엇을 무엇으로 왜, 가격은"}` — modify 의 모든 품번
- bridge.steps[].add[].`why: "왜 넣나 + 겨냥 가격·물량"`
- strategy.lines[].plan.`volume: "주력 | 소물량 시험 | 고가 소물량 + 이유"`
