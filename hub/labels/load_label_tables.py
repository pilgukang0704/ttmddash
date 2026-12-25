"""공통 라벨 사전 테이블 적재: FNF.ORG_MLB_AX.ONTOLOGY_TERM, LABEL_MAP.

- ONTOLOGY_TERM: Fashion Ontology Engine 용어(라벨 이름) 1개 = 1행. 고정본 v1(무신사·경쟁사 판정 기준)과
  Trend 현재 기준표(live)를 합쳐 TERM_KEY 별 1행, 어느 쪽에 있는지 플래그로 표시.
- LABEL_MAP: 허브 비교용 묶음표(label_map_v1.json). (ITEM_CODE, TERM_KEY) 1개 = 1행.
  뷰에서 ITEM_CODE + DESIGN_TYPE_KEY 로 조인해 DESIGN_GROUP 을 붙인다.
- LABEL_RULE(12/09): 사진 → 라벨 판정 규칙 1개 = 1행. 원천 Trend_dashboard/data/taxonomy/labeling_rules.json
  + 필수 속성 축(required_axis)은 Trend 기준표 attribute_contract·routes 에서 아이템별로 생성(체크 코드와 같은 규칙).
- ITEM_CODE_XWALK(12/09): 대시보드 ITEM_CODE ↔ 사내 아이템 코드(PRCS.DB_PRDT.ITEM). 원천 item_code_xwalk.json.
  브랜드(BRD_CD) 전개는 뷰 V_ITEM_CODE_MAP.

  ../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py            # 확인만
  ../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py --apply    # 생성·적재·검증
  ../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py --pin      # (12/09) 원본 SHA 고정값 갱신 — TMD 쪽에서만

원본 고정(12/09, Trend 알림 03_claude_note_to_tmd.md §1): 원본 6종(Trend 기준표·규칙, 무신사 v1, Brand 확장, label_map, xwalk)의
기대 SHA 를 pinned_sources.json 에 둔다. 확인만 하는 실행은 원본별 일치 여부와 용어 키 차이를 출력하고, --apply 는 하나라도 다르면 멈춘다.
고정값은 Trend 알림을 받은 TMD 쪽이 차이를 확인한 뒤 --pin 으로 갱신·커밋한다.
적재는 <표>_NEW 에 채워 행 수를 확인한 뒤 SWAP 한다(중간 실패 시 기존 표 유지).

접속은 hub/sql/views/apply_views.py 와 같다(ORG_MLB_AX 서비스 계정, S_RW_ORG_MLB_AX 전환 시도).
테이블은 매번 CREATE OR REPLACE(전체 재적재). 원천은 JSON 파일이라 이력은 Git 에 남는다.
"""
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
F = HUB.parents[1]  # FNF_DATA
V1 = F / "Musinsa_rank/data/trend_contract_v1/fashion_design_ontology.json"
LIVE = F / "Trend_dashboard/data/taxonomy/fashion_design_ontology.json"
# Brand 확장 용어(12/7 TMD_REQUEST 2-1): 정본은 Brand 저장소. 내보내기 파일이 있으면 그것, 없으면 확장 파일들을 직접 읽는다.
BRAND_EXPORT = F / "Brand_crawling/data/rules/brand_extension_terms_export.json"
BRAND_EXT_GLOB = F / "Brand_crawling/data/taxonomy"
MAPS = sorted(HERE.glob("label_map_v*.json"))  # v1=DJ, v2=PD·FD … 아이템이 겹치면 FAIL(중복 검사)
RULES = F / "Trend_dashboard/data/taxonomy/labeling_rules.json"
XWALK = HERE / "item_code_xwalk.json"
PIN = HERE / "pinned_sources.json"
SCHEMA = "FNF.ORG_MLB_AX"
READ_ROLE = "S_R_ORG_MLB_AX"
RULE_TYPES = {"principle", "scope", "confidence", "not_visible", "vocab_gap", "routing", "confusion_pair",
              "required_axis", "aggregation"}
TERM_ROLES = {"preferred", "alternative", "fallback", "forbidden_substitute"}

TERM_COLS = [
    ("TERM_KEY", "VARCHAR", "라벨 용어 전체 키(축.계열.이름). 각 소스 테이블의 DESIGN_TYPE_KEY·ATTRIBUTES 의 term_key 와 같은 값"),
    ("AXIS", "VARCHAR", "라벨 축. design_type(디자인 타입) 또는 속성 축(color_family·garment_length·fit·visible_material 등)"),
    ("FAMILY", "VARCHAR", "Design Type 의 구조 계열(jacket·coat·pants·shoe·bag 등). 속성 축은 NULL"),
    ("TERM_NAME", "VARCHAR", "키의 마지막 토큰(소스 테이블의 DESIGN_TYPE·COLOR 등 대표값 컬럼과 같은 표기)"),
    ("LABEL", "VARCHAR", "영문 표시명"),
    ("ALIASES", "ARRAY", "같은 뜻으로 인정하는 별칭 목록"),
    ("DEFINITION", "VARCHAR", "시각 판정 정의(사진에서 무엇이 보여야 이 라벨인지)"),
    ("ALLOWED_ITEM_KEYS", "ARRAY", "이 Design Type 이 붙을 수 있는 MLB 아이템 키 목록(속성 축은 NULL)"),
    ("BROADER_TERM_KEY", "VARCHAR", "상위 용어 키(있을 때만)"),
    ("IS_RETIRED", "BOOLEAN", "신규 판정에서 쓰지 않는 폐기 용어 여부(과거 행을 읽기 위해 보존)"),
    ("REPLACEMENT_TERM_KEY", "VARCHAR", "폐기 용어의 대체 용어 키"),
    ("IN_CONTRACT_V1", "BOOLEAN", "옛 고정본 v1 에 있는 용어. v1 은 2026-12-24 까지 무신사·경쟁사 판정에 쓴 기준표이고, 지금은 무신사도 Trend 현재 기준표(v8)를 쓴다. 과거 행을 읽기 위해 남긴 표시"),
    ("IN_LIVE", "BOOLEAN", "Trend 현재 기준표(인스타 트렌드 판정)에 있는 용어"),
    ("IN_BRAND_EXT", "BOOLEAN", "Brand 확장 용어(경쟁사 카탈로그 전용, 정본은 Brand_crawling)에 있는 용어"),
    ("CONTRACT_V1_SHA256", "VARCHAR", "적재에 쓴 옛 고정본 v1 기준표 파일 SHA-256(과거 행 읽기용)"),
    ("LIVE_SHA256", "VARCHAR", "적재에 쓴 Trend 현재 기준표 파일 SHA-256"),
    ("BRAND_EXT_SHA256", "VARCHAR", "적재에 쓴 Brand 확장 용어 묶음의 SHA-256(내보내기 파일 또는 확장 파일들 합)"),
    ("LOADED_AT", "TIMESTAMP_NTZ", "적재 시각(UTC)"),
]
MAP_COLS = [
    ("LABEL_MAP_ID", "VARCHAR", "묶음표 ID(tmd_label_map_v1=DJ, v2=PD·FD …)"),
    ("LABEL_MAP_VERSION", "NUMBER", "묶음표 버전"),
    ("ITEM_CODE", "VARCHAR", "MLB 아이템 코드. 소스 테이블 ITEM_CODE 와 조인(같은 용어도 아이템마다 묶음이 다를 수 있음)"),
    ("AXIS", "VARCHAR", "라벨 축(v1 은 design_type 만)"),
    ("TERM_KEY", "VARCHAR", "Design Type 전체 키. 소스 테이블 DESIGN_TYPE_KEY(무신사는 VLM_DESIGN_TYPE_KEY)와 조인"),
    ("TERM_LABEL", "VARCHAR", "Design Type 영문 표시명"),
    ("GROUP_KEY", "VARCHAR", "비교용 묶음 키(예: dj.padded_jacket, outer.padded_jacket). 키 접두어는 묶음표 버전, 같은 한글명 = 같은 묶음 구성"),
    ("GROUP_LABEL_KO", "VARCHAR", "비교용 묶음 한글명(예: 패딩 재킷·롱패딩·파카·야상)"),
    ("GROUP_LABEL_EN", "VARCHAR", "비교용 묶음 영문명"),
    ("GROUP_DESCRIPTION", "VARCHAR", "묶음 설명(무엇을 같은 묶음으로 보는지)"),
    ("IS_OBSERVED", "BOOLEAN", "실제 판정에서 나온 용어(FALSE = 미리 배정한 초안, 관측되면 재검토)"),
    ("LABEL_MAP_SHA256", "VARCHAR", "원본 label_map JSON 파일 SHA-256"),
    ("LOADED_AT", "TIMESTAMP_NTZ", "적재 시각(UTC)"),
]
TERM_COMMENT = ("[용도] 공통 라벨 사전. Fashion Ontology Engine 의 라벨 이름·정의·별칭. "
                "[1행 =] 라벨 용어 1개(TERM_KEY). [포함 조건] 고정본 v1 + Trend 현재 기준표 + Brand 확장 용어 합집합. "
                "[조인 키] TERM_KEY → V_TREND_ITEM·V_BRAND_PRODUCT.DESIGN_TYPE_KEY / V_MUSINSA_PRODUCT.VLM_DESIGN_TYPE_KEY. "
                "[갱신] hub/labels/load_label_tables.py 수동 재적재. [원본] Trend_dashboard 온톨로지 JSON")
MAP_COMMENT = ("[용도] 허브 비교용 묶음표(라벨 표준화 결과). 세부 Design Type 을 기획 단위 묶음으로 모은다. "
               "[1행 =] 아이템 코드 × Design Type 1개. [집계 규칙] 소스 간 비교·집계는 GROUP_KEY 수준(세부 용어 재판정 일치율이 낮음). "
               "[조인 키] (ITEM_CODE, TERM_KEY) → 소스 뷰 (ITEM_CODE, DESIGN_TYPE_KEY). "
               "[갱신] hub/labels/label_map_v*.json 변경 시 재적재. [원본] hub/labels/label_map_v*.json (v1=DJ, v2=PD·FD, v3=나머지 전부, v4=Brand 경쟁사 정렬)")


RULE_COLS = [
    ("RULE_ID", "VARCHAR", "규칙 키(유형.범위.이름). 예 pair.bag.backpack_vs_shoulder · axis.required.OUTER.CT.fit"),
    ("RULE_TYPE", "VARCHAR", "principle(일반 원칙) · scope(라벨 대상 범위) · confidence(신뢰도 기준) · not_visible(가려짐 처리) · "
                             "vocab_gap(맞는 용어 없음) · routing(아이템 키 결정) · confusion_pair(혼동 쌍 구분법) · "
                             "required_axis(아이템별 필수 속성 축) · aggregation(집계 규칙)"),
    ("STAGE", "VARCHAR", "적용 단계: base(아이템 나누기·아이템 키) · detail(Design Type·속성) · both"),
    ("ITEM_GROUPS", "ARRAY", "적용 아이템 그룹(V_TREND_ITEM.ITEM_GROUP 값: OUTER·INNER·BOTTOM·Shoes·Bag·Headwear·Acc_etc). ITEM_CODES 와 둘 다 NULL 이면 전체 적용"),
    ("ITEM_CODES", "ARRAY", "적용 아이템 코드(ITEM_CODE). 필터: ARRAY_CONTAINS('TS'::VARIANT, ITEM_CODES)"),
    ("AXIS", "VARCHAR", "관련 라벨 축(design_type·fit·garment_length…). NULL = 축 무관"),
    ("RULE_TEXT", "VARCHAR", "규칙 본문(한국어). 판정 기준 원문 요약"),
    ("DECIDING_FEATURE", "VARCHAR", "사진에서 무엇을 보고 가르는가"),
    ("FALLBACK", "VARCHAR", "결정 특징이 안 보일 때 할 일(상위 용어 / NOT_VISIBLE: / VOCAB_GAP: / PAIR_DIFFERS: 메모)"),
    ("TERM_KEYS", "ARRAY", "규칙에 나오는 용어 키 목록(ONTOLOGY_TERM.TERM_KEY). LATERAL FLATTEN 으로 조인. 상세는 TERMS"),
    ("TERMS", "ARRAY", "용어별 역할 [{term_key, role, condition}]. role: preferred(조건이 보이면 이 용어) · alternative(짝 용어) · "
                       "fallback(결정 특징이 안 보일 때) · forbidden_substitute(대신 쓰면 안 되는 용어)"),
    ("REQUIRED_AXIS_GROUP", "ARRAY", "required_axis 행: 이 중 하나만 채우면 되는 축 묶음(예 collar_type|lapel_type|hood_presence.present)"),
    ("ENFORCEMENT", "VARCHAR", "check = base-check·detail-check 가 자동 거부 / judgment = 라벨러 판단(검사 없음)"),
    ("EVIDENCE", "VARCHAR", "규칙의 근거(감사·블라인드 재판정 결과 등)"),
    ("DECIDED_ON", "DATE", "사용자 결정일"),
    ("SOURCE_DOC", "VARCHAR", "원문 위치(Trend_dashboard 파일 경로)"),
    ("SOURCE_ANCHOR", "VARCHAR", "원문 안의 절 제목·상수"),
    ("RULESET_VERSION", "NUMBER", "labeling_rules.json 버전"),
    ("RULESET_SHA256", "VARCHAR", "적재에 쓴 labeling_rules.json SHA-256"),
    ("CONTRACT_SHA256", "VARCHAR", "required_axis 행을 만든 Trend 기준표 SHA-256"),
    ("LOADED_AT", "TIMESTAMP_NTZ", "적재 시각(UTC)"),
]
XWALK_COLS = [
    ("MAP_ID", "VARCHAR", "행 키: ITEM_CODE>ITEM:값 또는 ITEM_CODE>TYPE1:값 (없는 쪽은 -)"),
    ("ITEM_CODE", "VARCHAR", "대시보드 공통 아이템 코드(V_TREND_ITEM·V_BRAND_PRODUCT·V_MUSINSA_* 의 ITEM_CODE). NULL = 대시보드 대응 없는 사내 아이템"),
    ("ITEM_GROUP", "VARCHAR", "대시보드 아이템 그룹(OUTER·INNER·BOTTOM·Shoes·Bag·Headwear·Acc_etc)"),
    ("ITEM_CODE_LABEL", "VARCHAR", "대시보드 아이템 표시명"),
    ("CODE_SYSTEM", "VARCHAR", "사내 코드 체계: ITEM(PRCS.DB_PRDT.ITEM, 브랜드 공통) · TYPE1(PRCS.DB_PRDT.TYPE1, MLB 용품 분류 — 용품의 대표 대응, 12/09 사용자 결정)"),
    ("ITEM", "VARCHAR", "사내 아이템 코드(CODE_SYSTEM=ITEM 행). NULL = TYPE1 행 또는 사내 대응 없음"),
    ("TYPE1", "VARCHAR", "MLB 용품 TYPE1 원문 값(CODE_SYSTEM=TYPE1 행, 표기 변형 포함 예 UnstructuredBallCap·Unstructured BallCap)"),
    ("MAP_ROLE", "VARCHAR", "primary(ITEM_CODE 의 대표 사내 코드 1개: 의류=ITEM, 용품=TYPE1) · secondary(함께 들어오는 사내 코드, 용품의 ITEM 대응 포함) · none(대응 없음)"),
    ("MATCH_TYPE", "VARCHAR", "exact(1:1) · many_to_one(여러 ITEM_CODE → 같은 사내 코드) · one_to_many(ITEM_CODE → 여러 사내 코드) · no_match (같은 CODE_SYSTEM 안에서 셈)"),
    ("MAP_BASIS", "VARCHAR", "type1_same_name(TYPE1 값이 대시보드 아이템과 같은 이름·표기 변형) · same_code(같은 코드·같은 뜻) · musinsa_mlb_style_item(무신사 MLB 상품에서 실제 관측) · product_name_check(사내 상품명으로 확인) · item_name(사내 아이템명이 같은 뜻) · name_draft(확인 안 된 초안) · none"),
    ("IS_CONFIRMED", "BOOLEAN", "확정 여부(name_draft = FALSE). 확정 집계만 하려면 TRUE 만"),
    ("NOTE", "VARCHAR", "대응 설명·조건(사내 아이템명, 대응 없는 이유)"),
    ("XWALK_VERSION", "NUMBER", "item_code_xwalk.json 버전"),
    ("XWALK_SHA256", "VARCHAR", "적재에 쓴 item_code_xwalk.json SHA-256"),
    ("LOADED_AT", "TIMESTAMP_NTZ", "적재 시각(UTC)"),
]
RULE_COMMENT = ("[용도] 라벨링 방법(사진 → 라벨 판정 기준). Trend VLM 라벨이 어떤 규칙으로 정해졌는지 확인. "
                "[1행 =] 판정 규칙 1개(RULE_ID). required_axis 행은 아이템 코드 × 필수 축 묶음 1개. "
                "[조인 키] TERM_KEYS(LATERAL FLATTEN) → ONTOLOGY_TERM.TERM_KEY / ITEM_CODES → 각 소스 ITEM_CODE. 용어 정의까지 붙인 조회는 V_LABEL_RULE. "
                "[주의] 운영 절차(수집·커밋·배포)는 없음. ENFORCEMENT=check 는 자동 검사로 거부되는 규칙. "
                "[갱신] hub/labels/load_label_tables.py 수동 재적재. [원본] Trend_dashboard/data/taxonomy/labeling_rules.json + fashion_design_ontology.json attribute_contract")
XWALK_COMMENT = ("[용도] 대시보드 아이템 코드 ↔ 사내 코드 대응표. 의류는 사내 아이템(ITEM), 용품은 MLB TYPE1 이 대표(12/09 사용자 결정), "
                 "용품의 ITEM 대응은 TYPE1 없는 브랜드용 보조. [1행 =] ITEM_CODE × 사내 코드 1개(CODE_SYSTEM 별, 대응 없음 행 포함). "
                 "[조인 키] ITEM_CODE → V_TREND_ITEM·V_BRAND_PRODUCT·V_MUSINSA_* / ITEM → FNF.PRCS.DB_PRDT.ITEM / TYPE1 → FNF.PRCS.DB_PRDT.TYPE1. "
                 "브랜드(BRD_CD)별 전개는 V_ITEM_CODE_MAP. [주의] MAP_BASIS=name_draft 는 확인 안 된 초안(IS_CONFIRMED=FALSE). "
                 "1:N 은 MAP_ROLE=primary 로 1개만 고를 것. [갱신] hub/labels/item_code_xwalk.json 변경 시 재적재. [원본] hub/labels/item_code_xwalk.json")
GROUP_OF_MID = {"Outer": "OUTER", "Inner": "INNER", "Bottom": "BOTTOM"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def brand_ext_terms():
    """Brand 확장 용어 {key: term}, sha. 내보내기 파일(terms 목록) 우선."""
    if BRAND_EXPORT.exists():
        d = json.loads(BRAND_EXPORT.read_text(encoding="utf-8"))
        return {t["key"]: t for t in d["terms"]}, sha(BRAND_EXPORT)
    out, h = {}, hashlib.sha256()
    for p in sorted(BRAND_EXT_GLOB.glob("*extension*.json")):
        h.update(p.read_bytes())
        for t in json.loads(p.read_text(encoding="utf-8")).get("terms", []):
            out.setdefault(t["key"], t)
    return out, h.hexdigest()


def term_digest(terms):
    """{용어 키: 내용 SHA 앞 12자} — 고정값과 비교해 추가·삭제·변경 키를 찾는다."""
    return {k: hashlib.sha256(json.dumps(t, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
            for k, t in sorted(terms.items())}


def current_sources():
    """원본 6종의 현재 SHA 와 용어 키 요약."""
    v1, live = (json.loads(p.read_text(encoding="utf-8")) for p in (V1, LIVE))
    bxt, sb = brand_ext_terms()
    mh = hashlib.sha256()
    for p in MAPS:
        mh.update(p.name.encode("utf-8"))
        mh.update(p.read_bytes())
    return {
        "sha": {"trend_ontology": sha(LIVE), "trend_rules": sha(RULES), "musinsa_v1": sha(V1),
                "brand_ext": sb, "label_maps": mh.hexdigest(), "item_code_xwalk": sha(XWALK)},
        "label_map_files": [p.name for p in MAPS],
        "terms": {"trend_ontology": term_digest({t["key"]: t for t in live["terms"]}),
                  "musinsa_v1": term_digest({t["key"]: t for t in v1["terms"]}),
                  "brand_ext": term_digest(bxt)},
    }


def check_pin(cur_src):
    """고정값과 비교. 다른 원본 이름 목록을 돌려준다(고정 파일이 없으면 ['(고정 없음)'])."""
    if not PIN.exists():
        print(f"! 고정 파일 없음: {PIN.name} — --pin 으로 만든다")
        return ["(고정 없음)"]
    pin = json.loads(PIN.read_text(encoding="utf-8"))
    bad = []
    for name, now_sha in cur_src["sha"].items():
        want = pin["sha"].get(name)
        same = want == now_sha
        print(f"{'OK ' if same else 'NG '} 원본 {name:<16} 고정 {str(want)[:12]} · 현재 {now_sha[:12]}")
        if not same:
            bad.append(name)
    if pin.get("label_map_files") != cur_src["label_map_files"]:
        print(f"   label_map 파일 목록: 고정 {pin.get('label_map_files')} · 현재 {cur_src['label_map_files']}")
    for name, now_terms in cur_src["terms"].items():
        old = pin.get("terms", {}).get(name, {})
        add = sorted(set(now_terms) - set(old))
        rem = sorted(set(old) - set(now_terms))
        chg = sorted(k for k in set(old) & set(now_terms) if old[k] != now_terms[k])
        if add or rem or chg:
            print(f"   {name} 용어 키: 추가 {len(add)} · 삭제 {len(rem)} · 내용 변경 {len(chg)}")
            for lab, ks in (("추가", add), ("삭제", rem), ("변경", chg)):
                if ks:
                    print(f"     {lab}: {', '.join(ks[:15])}{' …' if len(ks) > 15 else ''}")
    return bad


def write_pin(cur_src):
    cur_src = dict(cur_src, pinned_at=datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"),
                   note="TMD 쪽에서만 갱신(load_label_tables.py --pin). Trend 알림의 새 SHA 와 같은지 확인 후 커밋.")
    PIN.write_text(json.dumps(cur_src, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"고정값 저장: {PIN}")
    for name, v in cur_src["sha"].items():
        print(f"   {name:<16} {v}")


def term_rows(now):
    v1, live = (json.loads(p.read_text(encoding="utf-8")) for p in (V1, LIVE))
    v1t = {t["key"]: t for t in v1["terms"]}
    lvt = {t["key"]: t for t in live["terms"]}
    bxt, sb = brand_ext_terms()
    s1, sl = sha(V1), sha(LIVE)
    rows = []
    for key in sorted(set(v1t) | set(lvt) | set(bxt)):
        t = lvt.get(key) or v1t.get(key) or bxt[key]
        rows.append(dict(
            TERM_KEY=key, AXIS=t["axis"], FAMILY=t.get("family"), TERM_NAME=key.split(".")[-1],
            LABEL=t.get("label"), ALIASES=t.get("aliases") or [], DEFINITION=t.get("definition"),
            ALLOWED_ITEM_KEYS=t.get("allowed_item_keys"), BROADER_TERM_KEY=t.get("broader_term_key"),
            IS_RETIRED=bool(t.get("retired_for_new_decisions")), REPLACEMENT_TERM_KEY=t.get("replacement_term_key"),
            IN_CONTRACT_V1=key in v1t, IN_LIVE=key in lvt, IN_BRAND_EXT=key in bxt,
            CONTRACT_V1_SHA256=s1, LIVE_SHA256=sl, BRAND_EXT_SHA256=sb, LOADED_AT=now))
    return rows


def map_rows(now):
    rows = []
    for path in MAPS:
        m = json.loads(path.read_text(encoding="utf-8"))
        groups = {g["group_key"]: g for g in m["groups"]}
        s = sha(path)
        per_item = m["scope"].get("item_terms")  # v3: 아이템마다 Trend 후보만
        for item in m["scope"]["item_codes"]:
            for t in m["terms"]:
                if per_item is not None and t["term_key"] not in per_item[item]:
                    continue
                if "items" in t and item not in t["items"]:  # v4: 용어마다 아이템 지정
                    continue
                g = groups[t["group_key"]]
                rows.append(dict(
                    LABEL_MAP_ID=m["label_map_id"], LABEL_MAP_VERSION=m["version"], ITEM_CODE=item,
                    AXIS=m["scope"]["axis"], TERM_KEY=t["term_key"], TERM_LABEL=t["term_label"],
                    GROUP_KEY=g["group_key"], GROUP_LABEL_KO=g["label_ko"], GROUP_LABEL_EN=g["label_en"],
                    GROUP_DESCRIPTION=g["description"], IS_OBSERVED=t["observed"], LABEL_MAP_SHA256=s, LOADED_AT=now))
    return rows


def term_resolver(term_keys):
    """'axis.term' 전체 키는 그대로, design_type 이름(마지막 토큰)은 design_type.*.이름 으로 푼다."""
    by_name = {}
    for k in term_keys:
        if k.startswith("design_type."):
            by_name.setdefault(k.split(".")[-1], []).append(k)

    def resolve(name):
        if name in term_keys:
            return name
        hits = by_name.get(name, [])
        if len(hits) != 1:
            sys.exit(f"FAIL 규칙 용어를 사전에서 하나로 못 찾음: {name} → {hits}")
        return hits[0]
    return resolve


def rule_rows(now, term_keys):
    rs = json.loads(RULES.read_text(encoding="utf-8"))
    live = json.loads(LIVE.read_text(encoding="utf-8"))
    s_rules, s_live = sha(RULES), sha(LIVE)
    resolve = term_resolver(term_keys)
    rows, seen = [], set()

    def add(**r):
        if r["RULE_ID"] in seen:
            sys.exit(f"FAIL RULE_ID 중복: {r['RULE_ID']}")
        if r["RULE_TYPE"] not in RULE_TYPES:
            sys.exit(f"FAIL 알 수 없는 RULE_TYPE: {r['RULE_ID']} {r['RULE_TYPE']}")
        seen.add(r["RULE_ID"])
        base = dict.fromkeys(c for c, _, _ in RULE_COLS)
        base.update(RULESET_VERSION=rs["version"], RULESET_SHA256=s_rules, CONTRACT_SHA256=s_live, LOADED_AT=now)
        base.update(r)
        rows.append(base)

    for r in rs["rules"]:
        terms = []
        for spec in r.get("terms", []):
            name, role, cond = (list(spec) + [None])[:3]
            if role not in TERM_ROLES:
                sys.exit(f"FAIL 용어 역할 {role}: {r['id']}")
            terms.append({"term_key": resolve(name), "role": role, "condition": cond})
        groups = r.get("item_groups") or ([r["item_group"]] if r.get("item_group") else None)
        add(RULE_ID=r["id"], RULE_TYPE=r["type"], STAGE=r["stage"], ITEM_GROUPS=groups, ITEM_CODES=r.get("item_codes"),
            AXIS=r.get("axis"), RULE_TEXT=r["rule"], DECIDING_FEATURE=r.get("deciding_feature"), FALLBACK=r.get("fallback"),
            TERM_KEYS=list(dict.fromkeys(t["term_key"] for t in terms)) or None, TERMS=terms or None,
            ENFORCEMENT=r["enforcement"], EVIDENCE=r.get("evidence"), DECIDED_ON=r.get("decided_on"),
            SOURCE_DOC=rs["sources"][r["source"]], SOURCE_ANCHOR=r.get("anchor"))

    # 아이템별 필수 속성 축(v2). 체크 코드(fashion_design_pipeline.attribute_requirements_v2)와 같은 규칙:
    # 아이템 후보에 그 축이 있을 때만 필수, 묶음 안의 축 하나만 채우면 된다.
    sys.path.insert(0, str(F / "Trend_dashboard/scripts"))
    from fashion_design_pipeline import attribute_requirements_v2
    for key, route in sorted(live["routes"].items()):
        mid = route["mid_category"]
        offered = set(route.get("candidate_axes") or [])
        group = GROUP_OF_MID.get(mid, mid)
        for req in attribute_requirements_v2({}, key, mid):
            avail = [v for v in req if v.split(".")[0] in offered]
            if not avail:
                continue
            sw = key == "SW"
            add(RULE_ID=f"axis.required.{key}.{'|'.join(avail)}", RULE_TYPE="required_axis", STAGE="detail",
                ITEM_GROUPS=[group], ITEM_CODES=[key], AXIS=avail[0].split(".")[0],
                RULE_TEXT=(f"{key} 의 핵심 아이템은 {' 또는 '.join(avail)} 를 채워야 한다(v2 필수 축). "
                           + ("수영복 예외: 보드쇼츠·트렁크는 silhouette·garment_length, 래시가드·탱키니·원피스 수영복은 "
                              "neckline·sleeve_length·garment_length 도 필수. " if sw else "")
                           + "가려졌으면 'NOT_VISIBLE: <축> <이유>'. 색·패턴은 필수 축을 채우지 않는다."),
                FALLBACK="NOT_VISIBLE: <axis> <reason>",
                TERM_KEYS=[v for v in avail if "." in v] or None,
                TERMS=[{"term_key": v, "role": "preferred", "condition": "이 값이 관측될 때만 묶음 충족"} for v in avail if "." in v] or None,
                REQUIRED_AXIS_GROUP=avail, ENFORCEMENT="check", DECIDED_ON="2026-11-26",
                SOURCE_DOC="Trend_dashboard/scripts/fashion_design_pipeline.py",
                SOURCE_ANCHOR="attribute_requirements_v2 / attribute_contract.required_axes")
    for r in rows:
        for t in r["TERM_KEYS"] or []:
            if t not in term_keys:
                sys.exit(f"FAIL 규칙 용어가 사전에 없음: {r['RULE_ID']} {t}")
    return rows


def xwalk_rows(now):
    x = json.loads(XWALK.read_text(encoding="utf-8"))
    live = json.loads(LIVE.read_text(encoding="utf-8"))["routes"]
    s = sha(XWALK)
    codes = [e["item_code"] for e in x["items"]]
    missing = sorted(set(live) - set(codes))
    extra = sorted(set(codes) - set(live))
    if missing or extra or len(codes) != len(set(codes)):
        sys.exit(f"FAIL 대응표 ITEM_CODE 가 기준표 아이템과 다름: 빠짐 {missing} · 없는 코드 {extra}")
    t1 = x.get("type1_map", {})
    acc = {k for k, r in live.items() if r["parent_kind"] != "Apparel"}
    if set(t1) - set(live):
        sys.exit(f"FAIL TYPE1 대응의 ITEM_CODE 가 기준표에 없음: {sorted(set(t1) - set(live))}")
    if set(t1) - acc:
        sys.exit(f"FAIL TYPE1 대응은 용품만: {sorted(set(t1) - acc)}")
    t1_owner = {}
    for code, vals in t1.items():
        for v in vals:
            if v in t1_owner:
                sys.exit(f"FAIL TYPE1 값이 두 아이템에 있음: {v}")
            t1_owner[v] = code
    per_item = {}
    for e in x["items"]:
        for m in e["map"]:
            per_item.setdefault(m[0], set()).add(e["item_code"])
    rows = []
    confirmed = ("type1_same_name", "same_code", "musinsa_mlb_style_item", "product_name_check", "item_name")

    def row(code, system, value, role, mtype, basis, note):
        mid = live[code]["mid_category"] if code else None
        rows.append(dict(MAP_ID=f"{code or '-'}>{system}:{value or '-'}", ITEM_CODE=code,
                         ITEM_GROUP=GROUP_OF_MID.get(mid, mid) if mid else None,
                         ITEM_CODE_LABEL=live[code]["base_item_label"] if code else None, CODE_SYSTEM=system,
                         ITEM=value if system == "ITEM" else None, TYPE1=value if system == "TYPE1" else None,
                         MAP_ROLE=role, MATCH_TYPE=mtype, MAP_BASIS=basis, IS_CONFIRMED=basis in confirmed,
                         NOTE=note, XWALK_VERSION=x["version"], XWALK_SHA256=s, LOADED_AT=now))
    for e in x["items"]:
        code, maps = e["item_code"], e["map"]
        vals = t1.get(code, [])
        for i, v in enumerate(vals):
            row(code, "TYPE1", v, "primary" if i == 0 else "secondary", "one_to_many" if len(vals) > 1 else "exact",
                "type1_same_name", "MLB 용품 TYPE1" + ("" if i == 0 else " 표기 변형·하위 라인"))
        if sum(m[1] == "primary" for m in maps) > 1:
            sys.exit(f"FAIL primary 2개 이상: {code}")
        if not maps:
            if not vals:
                row(code, "ITEM", None, "none", "no_match", "none", e.get("note"))
            continue
        for m in maps:
            item, role, basis = m[:3]
            if vals and role == "primary":
                role = "secondary"  # 용품은 TYPE1 이 대표, ITEM 은 TYPE1 없는 브랜드용 보조
            note = " · ".join(filter(None, [m[3] if len(m) > 3 else None, e.get("note") if m[1] == "primary" else None])) or None
            mtype = "one_to_many" if len(maps) > 1 else ("many_to_one" if len(per_item[item]) > 1 else "exact")
            row(code, "ITEM", item, role, mtype, basis, note)
    for u in x["unmapped_company_items"]:
        if u["item"] in per_item:
            sys.exit(f"FAIL 대응 없음으로 적은 사내 아이템이 대응표에 있음: {u['item']}")
        row(None, "ITEM", u["item"], "none", "no_match", "none", u["reason"])
    for u in x.get("type1_excluded", []):
        if u["type1"] in t1_owner:
            sys.exit(f"FAIL 제외로 적은 TYPE1 이 대응표에 있음: {u['type1']}")
        row(None, "TYPE1", u["type1"], "none", "no_match", "none", u["reason"])
    return rows


def q(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"


def ddl(name, cols, comment, pk):
    body = ",\n".join(f"  {c} {t} COMMENT {q(d)}" for c, t, d in cols)
    return f"CREATE OR REPLACE TABLE {SCHEMA}.{name} (\n{body},\n  PRIMARY KEY ({', '.join(pk)})\n) COMMENT = {q(comment)}"


def load(cur, name, cols, rows, chunk=200):
    exprs = []
    for c, t, _ in cols:
        exprs.append(f"v:{c}" if t in ("ARRAY",) else f"v:{c}::{t}")
    for i in range(0, len(rows), chunk):
        part = rows[i:i + chunk]
        values = ",".join(["(%s)"] * len(part))
        cur.execute(f"INSERT INTO {SCHEMA}.{name} ({', '.join(c for c, _, _ in cols)}) "
                    f"SELECT {', '.join(exprs)} FROM (SELECT PARSE_JSON(column1) AS v FROM VALUES {values})",
                    [json.dumps(r, ensure_ascii=False) for r in part])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--pin", action="store_true", help="현재 원본 SHA 를 pinned_sources.json 에 고정(TMD 쪽에서만)")
    a = ap.parse_args()
    src = current_sources()
    if a.pin:
        if a.apply:
            sys.exit("FAIL --pin 과 --apply 를 함께 쓰지 않는다. 고정값을 커밋한 뒤 --apply 를 따로 실행")
        write_pin(src)
        return
    pin_bad = check_pin(src)
    now = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")
    terms, maps = term_rows(now), map_rows(now)
    keys = {r["TERM_KEY"] for r in terms}
    missing = sorted({r["TERM_KEY"] for r in maps} - keys)
    if missing:
        sys.exit(f"FAIL 묶음표 용어가 사전에 없음: {missing}")
    dup = len(maps) - len({(r["ITEM_CODE"], r["TERM_KEY"]) for r in maps})
    if dup:
        sys.exit(f"FAIL 묶음표 (ITEM_CODE, TERM_KEY) 중복 {dup}")
    print(f"ONTOLOGY_TERM {len(terms)}행 (v1 {sum(r['IN_CONTRACT_V1'] for r in terms)} · live {sum(r['IN_LIVE'] for r in terms)}) "
          f"· Brand 확장 {sum(r['IN_BRAND_EXT'] for r in terms)} "
          f"· LABEL_MAP {len(maps)}행 (묶음 {len({r['GROUP_KEY'] for r in maps})})")
    rules, xw = rule_rows(now, keys), xwalk_rows(now)
    by_type = {}
    for r in rules:
        by_type[r["RULE_TYPE"]] = by_type.get(r["RULE_TYPE"], 0) + 1
    print(f"LABEL_RULE {len(rules)}행 {by_type}")
    print(f"ITEM_CODE_XWALK {len(xw)}행 (확정 {sum(r['IS_CONFIRMED'] for r in xw)} · 초안 "
          f"{sum(r['MAP_BASIS'] == 'name_draft' for r in xw)} · 대응 없음 {sum(r['MATCH_TYPE'] == 'no_match' for r in xw)})")
    if not a.apply:
        print("확인만 함. --apply 로 Snowflake 생성·적재" + (f" — 단, 원본 고정값과 달라 --apply 는 멈춤: {pin_bad}" if pin_bad else ""))
        return
    if pin_bad:
        sys.exit(f"FAIL 원본이 고정값과 다름: {pin_bad}. Trend 알림의 새 SHA 와 대조 후 TMD 쪽에서 --pin 갱신·커밋하고 다시 실행")

    sys.path.insert(0, str(HUB / "sql/views"))
    sys.path.insert(0, str(HUB))
    from apply_views import use_org_account
    use_org_account()
    import sf
    con = sf.connect()
    cur = con.cursor()
    try:
        try:
            cur.execute("USE ROLE S_RW_ORG_MLB_AX")
        except Exception as ex:
            print(f"! S_RW_ORG_MLB_AX 전환 실패, 기본 역할 사용: {ex}")
        print("접속:", cur.execute("SELECT CURRENT_USER(), CURRENT_ROLE()").fetchone())
        prcs = {r[0] for r in cur.execute("SELECT DISTINCT ITEM FROM FNF.PRCS.DB_PRDT").fetchall()}
        bad = sorted({r["ITEM"] for r in xw if r["ITEM"]} - prcs)
        if bad:
            sys.exit(f"FAIL 대응표 사내 아이템이 PRCS.DB_PRDT 에 없음: {bad}")
        left = sorted(prcs - {r["ITEM"] for r in xw})
        if left:
            print(f"! 대응표에 없는 사내 아이템(새 코드?): {left}")
        t1s = {r[0] for r in cur.execute("SELECT DISTINCT TYPE1 FROM FNF.PRCS.DB_PRDT "
                                         "WHERE PARENT_PRDT_KIND_CD = 'A' AND TYPE1 IS NOT NULL").fetchall()}
        mine = {r["TYPE1"] for r in xw if r["TYPE1"]}
        if t1s - mine:
            sys.exit(f"FAIL 대응표에 없는 용품 TYPE1: {sorted(t1s - mine)}")
        if mine - t1s:
            print(f"! PRCS 에 없는 TYPE1(표기 변경?): {sorted(mine - t1s)}")
        ok = True
        for name, cols, rows, comment, pk in (
                ("ONTOLOGY_TERM", TERM_COLS, terms, TERM_COMMENT, ["TERM_KEY"]),
                ("LABEL_MAP", MAP_COLS, maps, MAP_COMMENT, ["ITEM_CODE", "TERM_KEY"]),
                ("LABEL_RULE", RULE_COLS, rules, RULE_COMMENT, ["RULE_ID"]),
                ("ITEM_CODE_XWALK", XWALK_COLS, xw, XWALK_COMMENT, ["MAP_ID"])):
            # 12/09: <표>_NEW 에 채워 행 수 확인 뒤 SWAP — 중간 실패 시 기존 표가 그대로 남는다
            tmp = f"{name}_NEW"
            cur.execute(ddl(tmp, cols, comment, pk))
            load(cur, tmp, cols, rows)
            cur.execute(f"GRANT SELECT ON TABLE {SCHEMA}.{tmp} TO ROLE {READ_ROLE}")
            n = cur.execute(f"SELECT COUNT(*) FROM {SCHEMA}.{tmp}").fetchone()[0]
            good = n == len(rows)
            ok &= good
            print(f"{'OK ' if good else 'NG '} {name:<14} 행 {n:,} (기대 {len(rows):,})")
            if not good:
                print(f"   {tmp} 를 남기고 기존 {name} 는 그대로 둔다")
                continue
            exists = cur.execute(f"SHOW TABLES LIKE '{name}' IN SCHEMA {SCHEMA}").fetchall()
            if exists:
                cur.execute(f"ALTER TABLE {SCHEMA}.{tmp} SWAP WITH {SCHEMA}.{name}")
                cur.execute(f"DROP TABLE {SCHEMA}.{tmp}")
            else:
                cur.execute(f"ALTER TABLE {SCHEMA}.{tmp} RENAME TO {SCHEMA}.{name}")
        print("완료" if ok else "확인 필요 항목 있음")
    finally:
        con.close()


if __name__ == "__main__":
    main()
