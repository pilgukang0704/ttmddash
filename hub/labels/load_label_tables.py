"""공통 라벨 사전 테이블 적재: FNF.ORG_MLB_AX.ONTOLOGY_TERM, LABEL_MAP.

- ONTOLOGY_TERM: Fashion Ontology Engine 용어(라벨 이름) 1개 = 1행. 고정본 v1(무신사·경쟁사 판정 기준)과
  Trend 현재 기준표(live)를 합쳐 TERM_KEY 별 1행, 어느 쪽에 있는지 플래그로 표시.
- LABEL_MAP: 허브 비교용 묶음표(label_map_v1.json). (ITEM_CODE, TERM_KEY) 1개 = 1행.
  뷰에서 ITEM_CODE + DESIGN_TYPE_KEY 로 조인해 DESIGN_GROUP 을 붙인다.

  ../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py            # 확인만
  ../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py --apply    # 생성·적재·검증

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
SCHEMA = "FNF.ORG_MLB_AX"
READ_ROLE = "S_R_ORG_MLB_AX"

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
    ("IN_CONTRACT_V1", "BOOLEAN", "고정본 v1(무신사·경쟁사 판정 기준표)에 있는 용어"),
    ("IN_LIVE", "BOOLEAN", "Trend 현재 기준표(인스타 트렌드 판정)에 있는 용어"),
    ("IN_BRAND_EXT", "BOOLEAN", "Brand 확장 용어(경쟁사 카탈로그 전용, 정본은 Brand_crawling)에 있는 용어"),
    ("CONTRACT_V1_SHA256", "VARCHAR", "적재에 쓴 고정본 v1 기준표 파일 SHA-256"),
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
    a = ap.parse_args()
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
    if not a.apply:
        print("확인만 함. --apply 로 Snowflake 생성·적재")
        return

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
        ok = True
        for name, cols, rows, comment, pk in (
                ("ONTOLOGY_TERM", TERM_COLS, terms, TERM_COMMENT, ["TERM_KEY"]),
                ("LABEL_MAP", MAP_COLS, maps, MAP_COMMENT, ["ITEM_CODE", "TERM_KEY"])):
            cur.execute(ddl(name, cols, comment, pk))
            load(cur, name, cols, rows)
            cur.execute(f"GRANT SELECT ON TABLE {SCHEMA}.{name} TO ROLE {READ_ROLE}")
            n = cur.execute(f"SELECT COUNT(*) FROM {SCHEMA}.{name}").fetchone()[0]
            good = n == len(rows)
            ok &= good
            print(f"{'OK ' if good else 'NG '} {name:<14} 행 {n:,} (기대 {len(rows):,})")
        print("완료" if ok else "확인 필요 항목 있음")
    finally:
        con.close()


if __name__ == "__main__":
    main()
