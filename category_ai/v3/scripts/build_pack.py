"""카테고리 AI 분석 — ① 자료 묶음(pack) 만들기. 숫자는 전부 여기서 계산한다(AI는 인용만).

사용:  venv_py311\\Scripts\\python.exe -X utf8 Total_Merchandising_Dashboard\\category_ai\\scripts\\build_pack.py --items DJ,TR
       (다른 시즌)  ... build_pack.py --items TR --sales 26S --ly 25S --plan 28S   ← 먼저 fetch_season.py 로 자료를 받아 둔다

시즌 (전부 선택, 안 주면 지금까지와 같은 기본 시즌 — 아래 DEFAULT)
  --sales 판매 근거 시즌   --ly 비교(전년) 시즌   --plan 기획(방향을 잡을) 시즌   --base 기준 구성 시즌
  · 기획 시즌 RAW에 그 아이템이 있으면 → 기준 구성 = 기획 시즌 RAW (지금까지와 같음)
  · 없으면 → 그 앞 해 같은 계절 RAW 중 가장 최근 것(예: 28S 기획이면 27S), 그것도 없으면 판매 시즌 실적 스타일
  · pack 의 'ny' 자리(ny_all·ny_n·ny_style_pct …)에는 이 '기준 구성'이 들어간다. 어느 시즌이 들어갔는지는 meta.seasons 에 적는다.

입력
  사내   기본 시즌: pilgu/Category_analysis_detail/cache/rows_<주차>.pkl (카테고리 분석 주간 캐시: 스타일별 판매+RAW 라벨,
         차기 시즌 RAW 기획, 중국 VOC)
         그 밖의 시즌: category_ai/cache/rows_<판매시즌>_<주차>.pkl (fetch_season.py 가 Snowflake에서 받아 둔 것)
         + Snowflake DASHFF.PREP_PRDT_PLAN(가격·유사 스타일)
  시장   ORG_MLB_AX.MUSINSA_RANKING/PRODUCT(+27FW 매트릭스의 무신사 VLM 라벨 csv), BRAND_CATALOG_PRODUCT
  SNS    ORG_MLB_AX.IG_TREND_ITEM/POST
  방향   ORG_MLB_AX.MLB_DNA · KEY_MEETING_NOTE, strategy/ny_direction_<기획시즌>.json (없으면 생략)
출력
  packs/<ITEM>.json · .md (기본 시즌)  /  packs/<ITEM>_<기획시즌>.json · .md (그 밖, 예: packs/TR_28S.json)
  .json = 화면·검증용 전체, .md = 에이전트가 읽는 요약표
"""
import argparse, collections, datetime as dt, glob, json, math, pickle, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                               # category_ai (V3: 스크립트는 v3/scripts, 자료는 category_ai 그대로)
F = ROOT.parents[1]                                  # FNF_DATA
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT.parent / "hub"))
sys.path.insert(0, str(ROOT / "v2/scripts"))
import score as V2S                                   # noqa: E402  (라벨 이름 통일: HOODED·Hood → Hood 등)
import labels as L                                   # noqa: E402
import fetch_season as FS                            # noqa: E402  (시즌 계산 · 다른 시즌 자료 받기)
import acc_source as AS                              # noqa: E402  (ACC 카테고리: PREP 시즌·3~8월 창 판매)

CAT = F / "pilgu/Category_analysis_detail"
MATRIX = F / "Report/Kick_off/MLB_27FW_Matrix_freshskin"
# 기본 시즌 = 카테고리 분석 주간 캐시가 다루는 시즌. 시즌 이름을 직접 적는 곳은 여기 한 군데뿐이다.
DEFAULT = {"sales": "26F", "ly": "25F", "plan": "27F"}
FX_BY_YEAR = {25: 190, 26: 210}                      # 카테고리 분석과 같은 환율(CNY→KRW), 시즌 연도별

# 아래 값들은 set_seasons()·build() 가 실행할 때 채운다(함수들은 실행 시점의 값을 읽는다)
CY, LY = DEFAULT["sales"], DEFAULT["ly"]             # 판매 시즌 · 비교 시즌
PLAN = DEFAULT["plan"]                               # 기획 시즌
NY = DEFAULT["plan"]                                 # 'ny' 자리에 들어가는 기준 구성 시즌(기획 RAW가 있으면 기획 시즌과 같음)
NY_LBL = NY                                          # 글에 쓰는 기준 구성 이름(실적이면 '26S 실적'처럼)
FX_CY, FX_LY = FX_BY_YEAR[26], FX_BY_YEAR[25]
_W = FS.season_windows(CY)
MKT_FROM, MKT_TO = _W["mkt_from"], _W["mkt_to"]      # 무신사 랭킹을 보는 기간(판매 시즌을 따라감, 끝난 시즌이면 가장 최근 26주)
MKT_MODE = "판매 시즌"
IG_SEASON_FROM, IG_SEASON_TO = _W["ig_from"], _W["ig_to"]
SALES_CLOSED = False                                 # 판매 시즌이 끝났는지


def fx_for(sesn):
    """시즌 연도의 환율. 표에 없는 해는 가장 가까운 해 값을 쓰고 그 사실을 돌려준다 → (환율, 정확한지)"""
    y = FS.parse_season(sesn)[0]
    if y in FX_BY_YEAR:
        return FX_BY_YEAR[y], True
    near = min(FX_BY_YEAR, key=lambda k: abs(k - y))
    return FX_BY_YEAR[near], False


def set_seasons(sales, ly, plan):
    """판매·비교·기획 시즌을 정하고, 시장 자료를 보는 기간도 판매 시즌에 맞춘다."""
    global CY, LY, PLAN, NY, NY_LBL, FX_CY, FX_LY, MKT_FROM, MKT_TO, IG_SEASON_FROM, IG_SEASON_TO, _SRC
    CY, LY, PLAN = FS.norm_season(sales), FS.norm_season(ly), FS.norm_season(plan)
    NY = NY_LBL = PLAN
    FX_CY, FX_LY = fx_for(CY)[0], fx_for(LY)[0]
    w = FS.season_windows(CY)
    MKT_FROM, MKT_TO, IG_SEASON_FROM, IG_SEASON_TO = w["mkt_from"], w["mkt_to"], w["ig_from"], w["ig_to"]
    global MKT_MODE
    MKT_MODE = "판매 시즌"
    # 판매 시즌이 이미 끝났으면(예: 28S 기획 = 26S 판매) 시장 자료는 '가장 최근 26주(지난여름+가을)'로 본다 — 사용자 지시 2026-12-01:
    # "무신사, 브랜드, 중국, 인스타 등 가장 최근 데이터를 참고해야. 내년 SS는 가장 최근의 가을과 여름을 기준으로"
    today = dt.date.today()
    # 2026-12-03 사용자 지시: S/S 아이템은 가을·겨울 자료를 쓰면 안 된다 → S/S 판매 시즌은 그 시즌 창(3~8월) 그대로. 최근 26주는 F/W 등 그 밖에만.
    if FS.season_close(CY) < today and not str(CY).endswith("S"):
        MKT_FROM = IG_SEASON_FROM = (today - dt.timedelta(weeks=26)).isoformat()
        MKT_TO = IG_SEASON_TO = today.isoformat()
        MKT_MODE = "가장 최근 26주"
    _SRC = None
    _SRC_BY.clear()


def is_default():
    return (CY, LY, PLAN) == (DEFAULT["sales"], DEFAULT["ly"], DEFAULT["plan"])

ITEM_NAME = {"SWT": "스웨터 (가디건 KC + 풀오버 KP)", "DJ": "다운 점퍼 (Down Jumper)", "TR": "트레이닝 집업 (Training zip-up)", "TS": "티셔츠 (T-shirt)", "WP": "우븐 팬츠 (Woven Pants)", "HD": "후드 티셔츠 (Hoodie)",
             "UBC": "언스트럭처 볼캡 (Unstructured Ball Cap)", "MT": "맨투맨 (Sweatshirt)", "PT": "니트·트레이닝 팬츠 (Pants)",
             "WJ": "우븐 재킷 (Woven Jacket · 바람막이)", "JP": "점퍼 (Jumper · 바시티·봄버)", "DP": "데님 팬츠 (Denim Pants)",
             "SM": "우븐 반바지 (Woven Shorts)", "SP": "니트 반바지 (Knit Shorts · 스웨트 쇼츠)", "PQ": "카라 티셔츠 (Polo · 피케)",
             "OP": "원피스 (One-piece · Dress)", "SK": "스커트 (Skirt)", "TO": "탑 · 나시 티셔츠 (Top · Sleeveless)", "DR": "데님 셔츠 (Denim Shirt)",
             "WS": "우븐 셔츠 (Woven Shirt · 셔캣)", "DS": "데님 스커트 (Denim Skirt · 진스커트)", "DV": "다운 베스트 (Down Vest · 패딩 조끼)",
             "PD": "패딩 점퍼 (Padded Jumper · 경량·커브 패딩)", "FD": "플리스 점퍼 (Fleece Jumper · 후리스·뽀글이·페이크퍼)",
             "DK": "데님 재킷 (Denim Jacket · 트러커)", "RS": "반팔 맨투맨 (Short-sleeve Sweatshirt)",
             # 12/6 2차 ACC 24페이지(plan/acc_groups.json pages — 묶음 페이지 이름은 item_name 이 pages[].title_ko 로 바꾼다) · 절 하위 카테고리
             "SBC": "스트럭쳐 볼캡 (Structured Ball Cap)", "HAT": "햇 (Hat · 버킷·사파리)", "BNE": "비니 (Beanie)",
             "HOB": "호보백 (Hobo Bag)", "CRB": "크로스백 (Cross Bag)", "TOB": "토트백 (Tote Bag)", "BGX": "버킷백·백팩 (Bucket Bag · Backpack)",
             "SNK": "스니커즈 (Sneakers)", "LNR": "라이너 (Liner)", "RUN": "러너 (Runner)", "CHK": "청키 (Chunky)", "SMS": "여름 신발 (Summer Shoes · 샌들·슬리퍼·뮬)",
             "SOX": "양말 (Socks)", "POU": "파우치 (Pouch)", "ETC": "기타 소품 (Etc Acc · 키링·참·헤어 액세서리)",
             "SUC": "선캡 (Sun Cap)", "MSC": "메쉬캡 (Mesh Cap)", "WTC": "방한모 (Winter Cap)", "CBC": "클래식 볼캡 (Classic Ball Cap · CP66·CP77)",
             "BKB": "버킷백 (Bucket Bag)", "BPK": "백팩 (Backpack)", "ODR": "아웃도어 (Outdoor Shoes)", "WTS": "방한화 (Winter Shoes)",
             "SGL": "선글라스 (Sunglasses)", "MUF": "머플러 (Muffler)"}
GROUP = {"DJ": "outer_down", "TR": "tops_neck"}
# V3: 여러 아이템을 한 묶음으로 보는 그룹 — 전략서 '스웨터' = KC 가디건 + KP 풀오버(26F 30모델 = 전략서 26F 30M)
CODES = {"SWT": ["KC", "KP"]}
CN_KEY = {"SWT": "KC&KP"}
KIND_KO = {"KC": "가디건", "KP": "풀오버"}


_FIT_CANON = {"SLIM": "Slim", "REGULAR": "Regular", "COMFORTABLE": "Comfortable", "SEMI OVER": "Semi Over", "OVER": "Over",
              "MEGA OVER": "Mega Over", "LOOSE": "Loose", "OFF SHOULDER": "Off Shoulder"}


_LIFE_CANON = {"STREET": "Street", "SPORTIVE": "Sportive", "WELLNESS": "Wellness", "OLDMONEY": "Oldmoney", "OUTDOOR": "Outdoor", "DAILY": "Daily"}


def fix_life(d):
    """라이프스타일 라벨 대소문자 통일(sportive → Sportive) — 같은 라벨이 둘로 갈라지지 않게. 아는 값만 바꾼다."""
    v = d.get("lifestyle")
    if isinstance(v, str):
        c = _LIFE_CANON.get(" ".join(v.split()).upper())
        if c and c != v:
            d["lifestyle"] = c
    return d


def fix_fit(d):
    """R15: RAW 핏 값 정리 — 대소문자 통일(SLIM→Slim), 핏에 섞여 들어온 기장(Slim Semi Crop → 핏 Slim + 기장 Semi Crop).
    원래 값은 FIT_RAW 에 남긴다. 기장 칸이 비어 있을 때만 기장을 채운다."""
    fix_life(d)
    v = d.get("FIT_INFO1")
    if not isinstance(v, str) or not v.strip():
        return d
    raw = " ".join(v.split())
    m = re.match(r"^(.*?)\s+(semi\s+crop|crop)$", raw, re.I)
    fit, ln = (m.group(1), "Semi Crop" if m.group(2).lower().startswith("semi") else "Crop") if m else (raw, None)
    fit = _FIT_CANON.get(fit.upper(), fit)
    if fit != raw:
        d["FIT_RAW"] = raw
        d["FIT_INFO1"] = fit
        if ln and L.norm(d.get("LENGTH_NM")) == L.TBA:
            d["LENGTH_NM"] = ln
    return d


def mine(code, item):
    return code in CODES.get(item, [item])


def item_in(item):
    """시장 표(무신사·인스타·경쟁사)의 ITEM_CODE 목록. ACC 는 그 표들이 쓰는 이름(예: UNSTRUCTURED BALLCAP)으로 바꿔 준다."""
    cs = AS.MKT_CODES.get(item) or CODES.get(item, [item])
    return "(" + ",".join(["%s"] * len(cs)) + ")", list(cs)


DNA_KW = {"MT": ["MT", "맨투맨", "스웨트셔츠", "크루넥"], "PT": ["PT", "트랙팬츠", "조거", "트레이닝 팬츠", "니트팬츠"], "WJ": ["WJ", "바람막이", "윈드", "우븐 재킷", "아노락"], "JP": ["JP", "점퍼", "바시티", "봄버", "블루종"], "DP": ["DP", "데님", "청바지"],
          "SWT": ["스웨터", "니트", "가디건", "풀오버", "KC", "KP"], "DJ": ["DJ", "다운", "패딩", "구스", "덕다운", "경량"], "TR": ["TR", "트레이닝", "트랙", "집업", "져지"], "TS": ["TS", "티셔츠", "반팔", "긴팔", "그래픽 티"], "WP": ["WP", "팬츠", "우븐", "나일론", "와이드", "카고"], "HD": ["HD", "후드", "후디", "스웨트"],
          "UBC": ["볼캡", "캡", "모자", "CP"],
          "SM": ["SM", "반바지", "쇼츠", "우븐 반바지", "버뮤다", "카고 반바지"], "SP": ["SP", "반바지", "쇼츠", "스웨트 쇼츠", "트레이닝 반바지"], "PQ": ["PQ", "카라", "피케", "폴로", "카라 티셔츠"],
          "OP": ["OP", "원피스", "드레스"], "SK": ["SK", "스커트", "치마"], "TO": ["TO", "나시", "슬리브리스", "민소매", "탱크탑", "크롭"],
          "DR": ["DR", "데님셔츠", "데님 셔츠", "청남방"], "WS": ["WS", "셔츠", "우븐 셔츠", "셔캣", "남방"], "DS": ["DS", "데님 스커트", "데님스커트", "청치마", "진스커트"],
          "DV": ["DV", "다운 베스트", "패딩 베스트", "패딩 조끼", "베스트"],
          "PD": ["PD", "패딩", "패디드", "경량 패딩", "커브", "퀼팅"], "FD": ["FD", "플리스", "후리스", "뽀글이", "보아", "페이크퍼", "무톤"],
          "DK": ["DK", "데님 재킷", "데님 자켓", "청자켓", "트러커"], "RS": ["RS", "반팔 맨투맨", "반팔 스웨트", "반소매 스웨트셔츠"]}
# 위 표에 없는 아이템은 '공통 축'(AXES_COMMON)으로 만든다 — 숫자는 나오지만 아이템 전용 축(충전재·소재 묶음 등)은 없다.

# 분석 축: (key, 이름, 값 함수(row, item) )
def _ax(col):
    return lambda r, it: L.norm(r.get(col))


AXES = {
    "DJ": [
        ("lifestyle", "라이프스타일", _ax("lifestyle")),
        ("gender", "성별", _ax("gender")),
        ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
        ("LENGTH_NM", "기장", _ax("LENGTH_NM")),
        ("NECK_TYPE", "넥 타입", _ax("NECK_TYPE")),
        ("TYPE", "퀼팅/패널 타입", _ax("TYPE")),
        ("PRDT_WEIGHT", "중량 등급", _ax("PRDT_WEIGHT")),
        ("DOWN_NM", "충전재", _ax("DOWN_NM")),
        ("SLOT2_NM", "솜털:깃털 비율", _ax("SLOT2_NM")),
        ("FILL_BAND", "충전량대", lambda r, it: L.fill_band(r.get("FILL_WEIGHT"))),
        ("DENIER_BAND", "겉감 데니어대", lambda r, it: L.denier_band(r.get("DENIER_YARN"))),
        ("GU", "표면 광택", _ax("GU")),
        ("RA_BAND", "터치감(Ra)", lambda r, it: L.ra_band(r.get("RA"))),
        ("WEAVE", "겉감 조직", _ax("WEAVE")),
        ("FUNCTION_G", "기능성", lambda r, it: L.function_dj(r.get("FUNCTION"))),
        ("SLOT1_NM", "발열 안감", _ax("SLOT1_NM")),
        ("GRAPHIC", "로고 유형", _ax("GRAPHIC")),
        ("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")),
        ("PRICE_BAND", "가격대(정가)", lambda r, it: L.price_band(it, r.get("tag_price"))),
    ],
    "SWT": [
        ("ITEM_KIND", "아이템(가디건/풀오버)", lambda r, it: KIND_KO.get(r.get("item") or str(r.get("part_cd") or "")[2:4], L.TBA)),
        ("lifestyle", "라이프스타일", _ax("lifestyle")),
        ("gender", "성별", _ax("gender")),
        ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
        ("LENGTH_NM", "기장", lambda r, it: V2S.norm("LENGTH_NM", L.norm(r.get("LENGTH_NM"))) if L.norm(r.get("LENGTH_NM")) != L.TBA else L.TBA),
        ("NECK_TYPE", "넥 타입", lambda r, it: V2S.norm("NECK_TYPE", L.norm(r.get("NECK_TYPE"))) if L.norm(r.get("NECK_TYPE")) != L.TBA else L.TBA),
        ("TYPE", "소매", _ax("TYPE")),
        ("WEAVE", "조직(묶음)", lambda r, it: V2S.norm("WEAVE", L.norm(r.get("WEAVE"))) if L.norm(r.get("WEAVE")) != L.TBA else L.TBA),
        ("PRDT_WEIGHT", "중량 등급", _ax("PRDT_WEIGHT")),
        ("GRAPHIC", "로고·패턴", _ax("GRAPHIC")),
        ("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")),
        ("PRICE_BAND", "가격대(정가)", lambda r, it: price_band_common(r.get("tag_price"))),
    ],
    "TR": [
        ("lifestyle", "라이프스타일", _ax("lifestyle")),
        ("gender", "성별", _ax("gender")),
        ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
        ("NECK_TYPE", "넥/여밈 타입", _ax("NECK_TYPE")),
        ("LENGTH_NM", "기장", _ax("LENGTH_NM")),
        ("TEXTURE", "소재 묶음", lambda r, it: L.texture_tr(r.get("SLOT2_NM"), r.get("WEAVE"))),
        ("SLOT2_NM", "소재 타입(원값)", _ax("SLOT2_NM")),
        ("RA_BAND", "터치감/텍스처(Ra)", lambda r, it: L.ra_band(r.get("RA"))),
        ("PRDT_WEIGHT", "중량 등급", _ax("PRDT_WEIGHT")),
        ("FUNCTION_G", "기능성", lambda r, it: L.function_tr(r.get("FUNCTION"))),
        ("SLOT1_NM", "시즌 구분", _ax("SLOT1_NM")),
        ("GRAPHIC", "로고 유형", _ax("GRAPHIC")),
        ("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")),
        ("PRICE_BAND", "가격대(정가)", lambda r, it: L.price_band(it, r.get("tag_price"))),
    ],
}
def price_band_common(p):
    """전용 가격대 구간이 없는 아이템용(만 원 단위 넓은 구간)."""
    k = f0(p) / 10000
    if not k:
        return L.TBA
    for cut, lab in ((5, "<5만"), (8, "5~7만"), (10, "8~9만"), (15, "10~14만"), (20, "15~19만")):
        if k < cut:
            return lab
    return "≥20만"


def price_band_acc(p):
    """ACC(모자) 가격대 — 정가 3~5만 원대라 1만 원 안팎 좁은 구간."""
    k = f0(p) / 10000
    if not k:
        return L.TBA
    for cut, lab in ((3.5, "<3.5만"), (4, "3.5~3.9만"), (4.5, "4~4.4만"), (5, "4.5~4.9만")):
        if k < cut:
            return lab
    return "≥5만"


AXES_COMMON = [
    ("lifestyle", "라이프스타일", _ax("lifestyle")),
    ("gender", "성별", _ax("gender")),
    ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
    ("LENGTH_NM", "기장", _ax("LENGTH_NM")),
    ("NECK_TYPE", "넥 타입", _ax("NECK_TYPE")),
    ("TYPE", "디자인 타입", _ax("TYPE")),
    ("PRDT_WEIGHT", "중량 등급", _ax("PRDT_WEIGHT")),
    ("WEAVE", "조직", _ax("WEAVE")),
    ("SLOT1_NM", "슬롯1(아이템별 의미 다름)", _ax("SLOT1_NM")),
    ("SLOT2_NM", "슬롯2(아이템별 의미 다름)", _ax("SLOT2_NM")),
    ("GRAPHIC", "로고 유형", _ax("GRAPHIC")),
    ("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")),
    ("PRICE_BAND", "가격대(정가)", lambda r, it: price_band_common(r.get("tag_price"))),
]


# ── 12/18 이너 라벨 축(이너라벨링값.xlsx — 아이템별 O 표시 컬럼). 시범 TS, 이어서 MT·HD·TR·PT ──
#  plan/inner_label_axes.json 이 원본. 판매 캐시 줄에 없는 칸은 load_internal 에서 PREP 품번별 값으로 붙인다(INNER_COLS).
INNER_SPEC = json.loads((Path(__file__).resolve().parents[1] / "plan/inner_label_axes.json").read_text(encoding="utf-8"))
_NE_ON = {x.strip() for x in __import__("os").environ.get("NE_INNER", "").split(",") if x.strip()}   # 12/20 새 판: 공식 팩은 그대로 두고 --out-dir 시험 팩에만 이너 축
INNER_COLS = {it: v["cols"] for it, v in INNER_SPEC["items"].items() if v.get("axes_on") or it in _NE_ON}
# 12/21 엑셀 O 표시가 없는 품목: plan/label_pick.json 점수표(ne_label_pick.picked)로 고른 PREP 칸 — 라벨값은 RAW 그대로(대소문자·쉼표 공백만 정리)
import ne_label_pick as _NLP  # noqa: E402
_PICK = {it: _NLP.picked(f"{it}_28S") for it in _NE_ON if it not in INNER_SPEC["items"]}
INNER_COLS.update({it: (cols or ["LENGTH_NM"]) for it, cols in _PICK.items()})


def _upper_canon(v):
    """대소문자만 다른 RAW 표기를 하나로(SINGLE JERSEY → Single Jersey, TENTER → Tenter). 'V NECK ' 공백도 정리."""
    s = L.norm(v)
    if s == L.TBA or not s.isupper() or len(s) <= 3:
        return s
    return " ".join(w if len(w) <= 2 else w.capitalize() for w in s.split())


def fb_band(v):
    """원단 중량(g/㎡ 숫자) 구간."""
    n = L._num(L.norm(v))
    if not n:
        return L.TBA
    for cut, lab in ((180, "<180g"), (200, "180~199g"), (220, "200~219g"), (240, "220~239g")):
        if n < cut:
            return lab
    return "≥240g"


def function_ts(v):
    """기능 — 시즌마다 적는 방식이 달라(25S 'Cool Touch, Quick Drying' 묶음, 27S UV(40+)·(50+)) 기능 조합으로 묶는다."""
    s = L.norm(v).upper()
    if s == L.TBA:
        return L.TBA
    if s == "X":
        return "기능 없음"
    f = [n for k, n in (("COOL", "Cool Touch"), ("UV", "UV-Protection"), ("QUICK", "Quick drying"), ("BACTER", "Anti-Bacterial")) if k in s]
    return " + ".join(f) if f else "기타"


def finishing_g(v):
    """후가공 — 26S는 공정 하나('Tenter'), 27S는 여러 공정을 이어 씀('PD+ENZYME+COOLING') → 주 공정 하나로 묶는다.
    우선순위: 효소·바이오 워싱 > 유연(Soft·Creamy) > 형태 고정(Tenter·Compact·Setting) > 기타."""
    s = L.norm(v).upper()
    if s in (L.TBA, "X", "NONE"):
        return "없음"
    if re.search(r"ENZYME|BIO", s):
        return "Enzyme·Bio 워싱"
    if re.search(r"SOFT|CREAMY", s):
        return "Soft 유연 가공"
    if re.search(r"TENTER|COMPACT|SETTING|SHAPING", s):
        return "Tenter·Compact 형태 고정"
    return "기타(Print·Bleach 등)"


def weight_group(pw, band):
    """12/18 R78 — 제품 무게감 + 원단 중량을 묶는다. 26S TS는 두 칸이 거의 짝지어 움직인다(Mid Light↔200~219g, Mid↔220~239g)."""
    pw = (pw or "").strip()
    if pw == "Light" or band == "<180g":
        return "Light(180g 미만·Light)"
    if pw == "Heavy" or band == "≥240g":
        return "Heavy(240g 이상·Heavy)"
    if pw == "Mid Light" or band in ("180~199g", "200~219g"):
        return "가벼운 쪽(Mid Light·219g 이하)"
    if pw == "Mid" or band == "220~239g":
        return "무거운 쪽(Mid·220~239g)"
    return L.TBA


def gfx_pos(gd):
    s = L.norm(gd).upper()
    if s == L.TBA:
        return L.TBA
    if s.startswith("FRONT") or s == "BASIC SMALL LOGO":
        return "Front"
    if s.startswith("BACK"):
        return "Back"
    if "ALLOVER" in s or "STRIPE" in s or "MONOGRAM" in s:
        return "Allover"
    return "위치 미표기"


def gfx_size(gd, g):
    s = f"{L.norm(gd)} {L.norm(g)}".upper()
    if "ALLOVER" in s or "AOP" in s or "STRIPE" in s:
        return "Allover·Stripe"
    if "BIG" in s or "MEGA" in s:
        return "Big·Mega"
    if "SMALL" in s:
        return "Small"
    return "Graphic·Lettering(중형)"


INNER_AXES = {}
INNER_AXES["TS"] = [
    ("lifestyle", "라이프스타일", _ax("lifestyle")),
    ("gender", "성별", _ax("gender")),
    ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
    ("LENGTH_NM", "기장", _ax("LENGTH_NM")),          # 기존 공통 축 유지(크롭 판단에 씀)
    ("TYPE", "반팔/긴팔", _ax("TYPE")),
    ("GRAPHIC", "그래픽", _ax("GRAPHIC")),
    ("GRAPHIC_DETAIL", "그래픽 세부", _ax("GRAPHIC_DETAIL")),
    ("GFX_SIZE", "그래픽 크기", lambda r, it: gfx_size(r.get("GRAPHIC_DETAIL"), r.get("GRAPHIC"))),
    ("GFX_POS", "그래픽 위치", lambda r, it: gfx_pos(r.get("GRAPHIC_DETAIL"))),
    ("FB_BAND", "원단 중량(g)", lambda r, it: fb_band(r.get("FB_WEIGHT"))),
    ("PRDT_WEIGHT", "제품 무게감", _ax("PRDT_WEIGHT")),
    ("WEIGHT_GROUP", "무게 묶음", lambda r, it: weight_group(r.get("PRDT_WEIGHT"), fb_band(r.get("FB_WEIGHT")))),   # 12/18 R78: 무게감·중량을 한 축으로
    ("WEAVE", "조직", lambda r, it: _upper_canon(r.get("WEAVE"))),
    ("FABRIC_BLEND", "혼용", lambda r, it: _upper_canon(r.get("FABRIC_BLEND"))),
    ("STRECH", "스트레치", _ax("STRECH")),
    ("SHEER", "비침", _ax("SHEER")),
    ("FUNCTION_G", "기능", lambda r, it: function_ts(r.get("FUNCTION"))),
    ("FINISHING_G", "후가공(주 공정)", lambda r, it: finishing_g(r.get("FINISHING"))),
    ("WASHED", "워싱(빈티지)", lambda r, it: _upper_canon(r.get("WASHED"))),
    ("NECK_TYPE", "넥 타입", lambda r, it: _upper_canon(r.get("NECK_TYPE"))),
    ("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")),  # 기존 공통 축 유지. 슬롯1·2(아이템별 의미 다름)만 뺌
    ("PRICE_BAND", "가격대(정가)", lambda r, it: price_band_common(r.get("tag_price"))),
]



# ═══ 12/20 새 판 MT·HD·TR·PT 이너 축(엑셀 O 컬럼) — 26S 모델이 13~28개라 값은 구간·주 공정으로 묶는다
def fb_band_sw(v):
    """스웨트·팬츠 원단 중량(g/㎡) 구간."""
    n = L._num(L.norm(v))
    if not n:
        return L.TBA
    for cut, lab in ((260, "<260g"), (300, "260~299g"), (340, "300~339g")):
        if n < cut:
            return lab
    return "≥340g"


def yarn_band(v):
    """원사 굵기 — 면 번수(30S·32S/1)는 수로, 데니어(75D·125D)는 필라멘트로."""
    s = L.norm(v).upper()
    if s == L.TBA or s in ("0", "X"):
        return L.TBA
    if re.search(r"\d\s*D\b|\dD$", s) or s.endswith("D"):
        return "필라멘트(D)"
    m = re.search(r"(\d{2,3})", s)
    if not m:
        return L.TBA
    n = int(m.group(1))
    return "20~26수(굵은 실)" if n <= 26 else ("30~32수" if n <= 32 else "40수 이상(가는 실)")


def weave_sw(v):
    s = L.norm(v)
    if s == L.TBA:
        return s
    u = s.upper()
    if "SEERSUCKER" in u:
        return "Seersucker"
    if "PIQUE" in u:
        return "Pique"
    return _upper_canon(s)


def finishing_sw(v):
    """후가공 주 공정 — TS 묶음에 기모(Peach·Brushed)와 염색 가공(PD·YD·Double Dye)을 더한다."""
    s = L.norm(v).upper()
    if s in (L.TBA, "X", "NONE", "0"):
        return "없음"
    if re.search(r"ENZYME|BIO", s):
        return "Enzyme·Bio 워싱"
    if re.search(r"PEACH|BRUSH", s):
        return "Brushed 기모"
    if re.search(r"SOFT|CREAMY", s):
        return "Soft 유연 가공"
    if re.search(r"TENTER|COMPACT|SETTING|SHAPING", s):
        return "Tenter·Compact 형태 고정"
    if re.search(r"\bPD\b|YD|DYE", s):
        return "염색 가공(PD·YD)"
    return "기타(Bleach·WR 등)"


def function_sw(v):
    s = L.norm(v).upper()
    if s == L.TBA:
        return L.TBA
    if s == "X":
        return "기능 없음"
    f = [n for k, n in (("COOL", "Cool Touch"), ("UV", "UV-Protection"), ("QUICK", "Quick drying"), ("WATER", "Water repellent"),
                         ("BACTER", "Anti-Bacterial")) if k in s]
    return " + ".join(f) if f else "기타"


def blend_g(v):
    """원단 혼용 묶음 — 스판 혼방 / 면 100 / 면·폴리 / 합성."""
    s = L.norm(v).upper().replace(" ", "")
    if s == L.TBA.upper():
        return L.TBA
    if "SP" in s:
        return "스판 혼방(Span)"
    if s in ("C100",):
        return "C100"
    if s in ("C/P", "CP"):
        return "C/P"
    return "합성·기타(P100·Viscose 등)"


def _sw_axes(item):
    gfx = item != "PT"
    ax = [("lifestyle", "라이프스타일", _ax("lifestyle")), ("gender", "성별", _ax("gender")), ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
          ("LENGTH_NM", "기장", _ax("LENGTH_NM"))]
    if gfx:
        ax += [("GRAPHIC", "그래픽", _ax("GRAPHIC")), ("GRAPHIC_DETAIL", "그래픽 세부", _ax("GRAPHIC_DETAIL")),
               ("GFX_SIZE", "그래픽 크기", lambda r, it: gfx_size(r.get("GRAPHIC_DETAIL"), r.get("GRAPHIC"))),
               ("GFX_POS", "그래픽 위치", lambda r, it: gfx_pos(r.get("GRAPHIC_DETAIL")))]
    else:
        pass   # PT: 26S 그래픽 세부 칸에 원단 이름이 적혀 있어 축에서 뺌(12/20)
    ax += [("FB_BAND", "원단 중량(g)", lambda r, it: fb_band_sw(r.get("FB_WEIGHT"))),
           ("PRDT_WEIGHT", "제품 무게감", _ax("PRDT_WEIGHT")),
           ("WEAVE", "조직", lambda r, it: weave_sw(r.get("WEAVE"))),
           ("SLOT2_NM", "원단 종류", lambda r, it: weave_sw(r.get("SLOT2_NM"))),
           ("YARN_BAND", "원사 굵기", lambda r, it: yarn_band(r.get("DENIER_YARN"))),
           ("RA", "텍스처(터치감)", lambda r, it: _upper_canon(r.get("RA"))),
           ("STRECH", "스트레치", _ax("STRECH")),
           ("FINISHING_G", "후가공(주 공정)", lambda r, it: finishing_sw(r.get("FINISHING"))),
           ("WASHED", "워싱(빈티지)", lambda r, it: _upper_canon(r.get("WASHED"))),
           ("FUNCTION_G", "기능", lambda r, it: function_sw(r.get("FUNCTION"))),
           ("SLOT1_NM", "시즌감", lambda r, it: _upper_canon(r.get("SLOT1_NM"))),
           ("UPF", "UPF", lambda r, it: _upper_canon(r.get("UPF"))),
           ("FABRIC_BLEND", "혼용", lambda r, it: blend_g(r.get("FABRIC_BLEND")))]
    if item in ("TR", "PT"):
        ax += [("SHEER", "비침", _ax("SHEER"))]
    if item != "PT":
        ax += [("NECK_TYPE", "넥 타입", lambda r, it: _upper_canon(r.get("NECK_TYPE")))]
    ax += [("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")),
           ("PRICE_BAND", "가격대(정가)", lambda r, it: price_band_common(r.get("tag_price")))]
    return ax


for _it in ("MT", "HD", "TR", "PT"):
    INNER_AXES[_it] = _sw_axes(_it)


def _raw_canon(v):
    s = _upper_canon(v)
    return re.sub(r"\s*,\s*", ", ", s) if isinstance(s, str) else s


def _pick_axes(item):
    ax = [("lifestyle", "라이프스타일", _ax("lifestyle")), ("gender", "성별", _ax("gender")), ("FIT_INFO1", "핏", _ax("FIT_INFO1")),
          ("LENGTH_NM", "기장", _ax("LENGTH_NM"))]
    for c in _PICK[item]:
        if c == "LENGTH_NM":
            continue
        if c == "FUNCTION":
            ax.append(("FUNCTION_G", "기능", lambda r, it: function_sw(r.get("FUNCTION"))))
        else:
            ax.append((c, c, (lambda col: (lambda r, it: _raw_canon(r.get(col))))(c)))
    ax += [("LIFESTYLE2_NM", "무드", _ax("LIFESTYLE2_NM")), ("PRICE_BAND", "가격대(정가)", lambda r, it: price_band_common(r.get("tag_price")))]
    return ax


for _it in _PICK:
    INNER_AXES[_it] = _pick_axes(_it)

AXES["UBC"] = [a if a[0] != "PRICE_BAND" else ("PRICE_BAND", "가격대(정가)", lambda r, it: price_band_acc(r.get("tag_price"))) for a in AXES_COMMON]


# ═══ ACC 그룹 축(12/6 2차) — plan/acc_groups.json groups.*.axes(하위 카테고리 axes 가 있으면 그것). PREP 칸 뜻이 그룹마다 다르다(가방 NECK_TYPE=경도 등)
ACC_LEGACY = set() if __import__("os").environ.get("NE_ACC") else {"UBC_28S"}  # 12/22 새 판 용품(ne_run_front.sh 가 NE_ACC=1): UBC_28S 도 그룹 축(챙 길이 등) — 공식 팩(packs/)은 그대로                           # 완료 페이지(STEM): 기존 축(공통 축 + ACC 가격대) 그대로 — UBC_28S 팩 불변. UBC F/W 는 그룹 축


def acc_grouped(item, stem=None):
    return AS.is_acc(item) and (stem or out_stem(item)) not in ACC_LEGACY and bool(AS.sub_cfg(item).get("group"))


def _canon(v):
    """대소문자만 다른 값을 하나로(MINI·Mini → Mini, Over volume → Over Volume). 섞인 표기(Zip-top)는 그대로."""
    s = L.norm(v)
    if s == L.TBA:
        return s
    return " ".join(w.capitalize() if len(w) > 2 and (w.isupper() or w.islower()) else w for w in s.split())


def brim_band(v):
    """챙 길이(cm) 구간. cm 숫자가 아니면 원래 값."""
    s = L.norm(v)
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*cm", s.lower()) if s != L.TBA else None
    if not m:
        return _canon(v)
    x = float(m.group(1))
    return "<5cm" if x < 5 else ("5~5.9cm" if x < 6 else "≥6cm")


def sole_of(v):
    """FIBER_CONTENT 글의 'Sole :' 뒤 → 밑창 소재 묶음. 글에 밑창이 없으면 TBA."""
    m = re.search(r"sole\s*[:：]\s*([^,\n]+?)(?:\s{2,}|,|$)", str(v or ""), re.I)
    if not m:
        return L.TBA
    s = m.group(1).lower()
    has = lambda *k: any(x in s for x in k)
    if has("eva") and has("rubber", "고무"):
        return "EVA+고무"
    if has("rubber", "고무"):
        return "고무"
    for k, lab in (("eva", "EVA"), ("tpu", "TPU"), ("phylon", "파이론"), ("pu", "PU"), ("tpr", "TPR")):
        if k in s:
            return lab
    return _canon(m.group(1))


def price_band_small(p):
    """양말·소품 가격대(정가 1~3만 원대)."""
    k = f0(p) / 10000
    if not k:
        return L.TBA
    for cut, lab in ((1, "<1만"), (2, "1~1.9만"), (3, "2~2.9만"), (5, "3~4.9만")):
        if k < cut:
            return lab
    return "≥5만"


def _acc_axis_fn(a):
    col, fn = a["col"], a.get("fn")
    if fn == "brim_cm":
        return lambda r, it: brim_band(r.get(col))
    if fn == "sole":
        return lambda r, it: sole_of(r.get(col))
    if fn in ("price_acc", "price_common", "price_small"):
        band = {"price_acc": price_band_acc, "price_common": price_band_common, "price_small": price_band_small}[fn]
        return lambda r, it: band(r.get("tag_price"))
    return lambda r, it: _canon(r.get(col))


def acc_axes_cfg(item):
    return AS.sub_cfg(item).get("axes") or AS.group_cfg(item)[1].get("axes") or []


def acc_axes(item):
    return [(a["key"], a["name"], _acc_axis_fn(a)) for a in acc_axes_cfg(item) if a.get("col")]


def inner_on(item):
    """12/18 사용자: 이너 라벨 축은 S/S 시즌 페이지부터(F/W 는 기존 축 유지)."""
    return item in INNER_COLS and item in INNER_AXES and str(CY).endswith("S")


def axes_for(item):
    if inner_on(item):
        return INNER_AXES[item]
    if acc_grouped(item):
        return acc_axes(item)
    return AXES.get(item) or AXES_COMMON


def _labels(item, s):
    """스타일 목록의 라벨 — 의류·UBC 는 LABEL_COLS 원값, ACC 그룹 아이템은 그룹 축 값(정리된 값)을 덧붙인다."""
    d = {c: L.norm(s.get(c)) for c in LABEL_COLS if c not in ("FABRIC_NM", "FIBER_CONTENT")}
    if acc_grouped(item):
        for k, _, fn in acc_axes(item):
            d[k] = fn(s, item)
    if inner_on(item):                               # 12/18 이너 라벨 축 값(정리된 값)도 품번 라벨에
        for k, _, fn in INNER_AXES[item]:
            d[k] = fn(s, item)
    return d


LABEL_COLS = ["lifestyle", "gender", "FIT_INFO1", "LENGTH_NM", "NECK_TYPE", "TYPE", "PRDT_WEIGHT", "DOWN_NM", "SLOT2_NM",
              "FILL_WEIGHT", "DENIER_YARN", "GU", "RA", "WEAVE", "FUNCTION", "SLOT1_NM", "GRAPHIC", "LIFESTYLE2_NM",
              "FABRIC_NM", "FIBER_CONTENT", "sub_sesn"]


def rnd(x, n=1):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), n)


def pct(a, b):
    return None if not b else 100.0 * a / b


def f0(x):
    try:
        v = float(x or 0)
        return 0.0 if math.isnan(v) else v
    except (TypeError, ValueError):
        return 0.0


# ═══ 사내 ═══════════════════════════════════════════════════════
def latest_cache():
    fs = sorted(CAT.glob("cache/rows_20[0-9][0-9]-*.pkl"))   # 12/21: rows_SS_·rows_SS27_ 같은 다른 시즌 파일이 같은 폴더에 생겨 날짜 이름만 고름
    if not fs:
        raise SystemExit("카테고리 분석 캐시 없음")
    return fs[-1], fs[-1].stem.split("_", 1)[1]


_SRC = None
_SRC_BY = {}                                          # 자료 묶음 캐시(의류는 '' , ACC 는 짧은 이름)
_ACC_BASE = None                                     # ACC: --base 로 준 기준 구성 시즌(없으면 기획 시즌)
_ACC = None                                          # 지금 만드는 아이템이 ACC 면 짧은 이름(예: UBC), 아니면 None


def source():
    """판매·RAW·컬러·VOC 줄을 한 모양으로 읽는다(한 번만 읽어 둔다).
    기본 시즌 → 카테고리 분석 주간 캐시(33칸 묶음) / 그 밖 → fetch_season.py 가 만든 category_ai/cache 파일."""
    global _SRC
    if _ACC:                                         # ACC: PREP 시즌 + 3~8월(F/W 9~2월) 창 판매 — Snowflake 에서 그때 받는다(캐시 파일 없음)
        if _ACC not in _SRC_BY:
            import sf
            conn = sf.connect()
            try:
                d = AS.fetch_acc(conn, _ACC, CY, LY, _ACC_BASE or PLAN, PLAN)
            finally:
                conn.close()
            m = d["meta"]
            _SRC_BY[_ACC] = dict(kind=f"acc_source(Snowflake 직접, {m['scope']})", path="(Snowflake)", wk=m["cy_wk"], kor=d["kor"], chn=d["chn"],
                                 sea=d["sea"], raw=dict(d["raw"]), color=d["color"], voc=d["voc"], closed=m["closed"],
                                 voc_status=m["voc_status"], ly_wk=m["ly_wk"], acc=m["acc"], acc_cat=_ACC)
        return _SRC_BY[_ACC]
    if _SRC is not None:
        return _SRC
    if (CY, LY) == (DEFAULT["sales"], DEFAULT["ly"]):
        path, wk = latest_cache()
        r = pickle.load(open(path, "rb"))
        if not any(x["sesn"] == CY for x in r[17]):
            raise SystemExit(f"카테고리 분석 캐시에 {CY} 줄이 없음 — fetch_season.py --sales {CY} 로 받아 주세요")
        ny_rows = r[21]
        ny_sesn = FS.norm_season(ny_rows[0]["sesn"]) if ny_rows else DEFAULT["plan"]
        sea_rows = sea_close_guard(r[31], path)
        _SRC = dict(kind="카테고리 분석 주간 캐시", path=str(path), wk=wk, kor=r[17], chn=r[19], sea=sea_rows,
                    raw={ny_sesn: ny_rows}, color=r[6], voc=r[23], closed=False, voc_status="ok", ly_wk=None)
    else:
        path = FS.latest_cache(CY)
        if not path:
            raise SystemExit(f"{CY} 자료 없음 — 먼저 실행: fetch_season.py --sales {CY} --ly {LY} --plan {PLAN}")
        d = pickle.load(open(path, "rb"))
        m = d["meta"]
        if m["ly"] != LY:
            raise SystemExit(f"{path.name} 의 비교 시즌은 {m['ly']} — --ly {LY} 로 다시 받아 주세요(fetch_season.py)")
        _SRC = dict(kind="fetch_season(Snowflake 직접)", path=str(path), wk=m["cy_wk"], kor=d["kor"], chn=d["chn"], sea=d["sea"],
                    raw=dict(d["raw"]), color=d["color"], voc=d["voc"], closed=m["closed"], voc_status=m["voc_status"],
                    ly_wk=m["ly_wk"])
    return _SRC


def raw_rows(conn, sesn):
    """한 시즌의 RAW 스타일 줄(의류 전체). 받아 둔 게 없으면 Snowflake에서 그때 확인한다."""
    src = source()
    import os as _os
    if _os.environ.get("FRESH_RAW") and not src.get("acc_cat") and not src.get(f"_fresh_{sesn}"):   # 12/6: 주간 캐시가 오래돼 RAW 새 품번(ADD)이 빠질 때
        print(f"  RAW {sesn}: FRESH_RAW — Snowflake 에서 새로 받음")
        src["raw"][sesn] = FS.fetch_raw(conn, sesn)
        src[f"_fresh_{sesn}"] = True
    if sesn not in src["raw"]:
        print(f"  RAW {sesn}: 받아 둔 자료에 없어 Snowflake에서 확인")
        src["raw"][sesn] = AS.fetch_acc_raw(conn, src["acc_cat"], sesn) if src.get("acc_cat") else FS.fetch_raw(conn, sesn)
    return src["raw"][sesn]


def resolve_base(conn, item, base_arg=None):
    """'ny' 자리에 넣을 기준 구성을 정한다 → (시즌, 'RAW'|'실적', RAW 줄 목록|None, 기획 시즌 RAW 있음?)
    1) 기획 시즌 RAW에 이 아이템이 있으면 그것  2) 없으면 --base 로 준 시즌, 그다음 앞 해 같은 계절 RAW를 최근 순으로
    3) 다 없으면 판매 시즌 실적 스타일"""
    plan_rows = [x for x in raw_rows(conn, PLAN) if mine(x["item"], item)]
    if plan_rows:
        return PLAN, "RAW", plan_rows, True
    if base_arg and FS.norm_season(base_arg) == CY:
        return CY, "실적", None, False
    cands = [FS.norm_season(base_arg)] if base_arg else []
    y_plan, y_sales = FS.parse_season(PLAN)[0], FS.parse_season(CY)[0]
    for i in range(1, min(y_plan - y_sales, 6)):
        cands.append(FS.shift_season(PLAN, -i))
    for c in dict.fromkeys(cands):
        if c in (PLAN, CY):
            continue
        rows = [x for x in raw_rows(conn, c) if mine(x["item"], item)]
        if rows:
            return c, "RAW", rows, False
    return CY, "실적", None, False


def prep_inner(conn, item, sesns, cols):
    """{(시즌, PART_CD): {칸: 값}} — 품번의 컬러 줄 중 가장 많은 값(MODE). 이너 라벨 축용. SELECT 만."""
    if not all(re.fullmatch(r"[A-Z0-9_]+", c) for c in cols):
        raise SystemExit(f"PREP 칸 이름이 이상함: {cols}")
    sel = ", ".join(f'MODE(NULLIF(TRIM(p."{c}"::string),\'\'))' for c in cols)
    cur = conn.cursor()
    cur.execute(f"SELECT REPLACE(UPPER(TRIM(p.SESN)),'SS','S'), p.PART_CD, {sel} FROM FNF.DASHFF.PREP_PRDT_PLAN p "
                f"WHERE p.BRD_CD='M' AND p.ITEM IN ({','.join(['%s'] * len(CODES.get(item, [item])))}) AND REPLACE(UPPER(TRIM(p.SESN)),'SS','S') IN ({','.join(['%s'] * len(sesns))}) GROUP BY 1, 2",
                list(CODES.get(item, [item])) + list(sesns))   # 12/21 SWT = KC+KP
    return {(se, pc): dict(zip(cols, v)) for se, pc, *v in cur.fetchall()}


def load_internal(conn, item, base_arg=None):
    global NY, NY_LBL
    src = source()
    wk = src["wk"]
    reg_src = {"KOR": src["kor"], "CHN": src["chn"], "SEA": src["sea"]}
    base, base_kind, ny_rows, plan_has_raw = resolve_base(conn, item, base_arg)
    NY = base
    NY_LBL = base if base_kind == "RAW" else f"{base} 실적"
    voc = src["voc"]

    # PREP: 가격 · 유사 스타일 · 발주(기준 구성 시즌) · 이미지
    sesns = sorted({LY, CY, NY, PLAN})
    cur = conn.cursor()
    # 의류 = 품목 코드(ITEM) · ACC = 카테고리(CATEGORY, 대소문자·공백 무시) 로 이 아이템 스타일을 고른다
    if _ACC:
        sel_where, sel_args = AS._prep_where(_ACC, sesns, "p"), ()
    else:
        cs = CODES.get(item, [item])
        sel_where = "p.BRD_CD='M' AND p.ITEM IN (" + ",".join(["%s"] * len(cs)) + ") AND p.SESN IN (" + ",".join(["%s"] * len(sesns)) + ")"
        sel_args = (*cs, *sesns)                     # 스웨터 = KC+KP (그룹 이름 SWT 로 찾으면 0건 — R07 수정)
    cur.execute(f"""SELECT SESN, PART_CD, MAX(TAG_PRICE), MAX(TAG_PRICE_CHN), MAX(NULLIF(TRIM(SIMILAR_STYLE_CD),'')),
                          SUM(ORD_QTY_KOR), SUM(ORD_QTY_CHN), SUM(ORD_QTY_GVL), MAX(PRDT_NM), MAX(IMG_URL),
                          MAX(LAUNCH_KOR), MAX(NEW_RUNNING), MAX(FOCUS), MAX(SHOP_LEVEL), COUNT(DISTINCT COLOR_CD)
                   FROM FNF.DASHFF.PREP_PRDT_PLAN p WHERE {sel_where}
                   GROUP BY 1,2""", sel_args)
    prep = {}
    for s, p, tp, tpc, sim, ok, oc, og, nm, img, lk, nr, fc, sl, nc in cur.fetchall():
        prep[(s, p)] = dict(tag_price=f0(tp) or None, tag_price_chn=f0(tpc) or None, similar=sim, ord_kor=f0(ok),
                            ord_chn=f0(oc), ord_gvl=f0(og), prep_nm=nm, prep_img=img, launch_kor=str(lk) if lk else None,
                            new_running=nr, focus=fc, shop_level=sl, n_colors=nc)

    styles = {}
    for reg, rows in reg_src.items():
        for x in rows:
            if not mine(x["item"], item) or x["sesn"] not in (CY, LY):
                continue
            k = (x["sesn"], x["part_cd"])
            s = styles.setdefault(k, {"part_cd": x["part_cd"], "sesn": x["sesn"], "prdt_nm": x["prdt_nm"],
                                      "img": x.get("prdt_img") or x.get("cad_path"), "cad": x.get("cad_path"),
                                      **{c: x.get(c) for c in LABEL_COLS}, "reg": {}})
            fx = FX_CY if x["sesn"] == CY else FX_LY
            amt_mul = fx if reg == "CHN" else 1
            if x["sesn"] == CY:
                m = dict(ord=f0(x["cy_ord_qty"]), stor=f0(x["cy_stor_qty"]), sale=f0(x["cy_ac_sale_qty"]),
                         wk=f0(x["cy_wk_qty"]), amt=f0(x["cy_ac_sale_amt"]) * amt_mul)
            else:
                m = dict(ord=f0(x["ly_ord_qty"]), stor=f0(x["ly_stor_qty"]), sale=f0(x["ly_ac_sale_qty"]),
                         wk=f0(x["ly_wk_qty"]), amt=f0(x["ly_ac_sale_amt"]) * amt_mul,
                         cl_sale=f0(x["ly_cl_ac_sale_qty"]), cl_stor=f0(x["ly_cl_stor_qty"]),
                         cl_amt=f0(x["ly_cl_ac_sale_amt"]) * amt_mul)
            s["reg"][reg] = m
    for (sesn, p), s in styles.items():
        s.update(prep.get((sesn, p), {}))
        fix_fit(s)
        t = collections.Counter()
        for m in s["reg"].values():
            t.update(m)
        s["reg"]["TTL"] = dict(t)
        tt = s["reg"]["TTL"]
        s["st"] = pct(tt.get("sale", 0), tt.get("stor", 0))
        s["cl_st"] = pct(tt.get("cl_sale", 0), tt.get("cl_stor", 0)) if sesn == LY else None
    ny = []
    if base_kind == "RAW":
        for x in ny_rows:
            d = {"part_cd": x["part_cd"], "sesn": NY, "prdt_nm": x["prdt_nm"], "img": x.get("prdt_img") or x.get("cad_path"),
                 "cad": x.get("cad_path"), **{c: x.get(c) for c in LABEL_COLS}}
            d.update(prep.get((NY, x["part_cd"]), {}))
            ny.append(fix_fit(d))
    else:
        # 기준으로 삼을 RAW가 없음 → 판매 시즌에 실제 입고된 스타일을 기준 구성으로 쓴다
        for (sesn, p), s in styles.items():
            if sesn == CY and s["reg"]["TTL"].get("stor", 0) > 0:
                ny.append({k: v for k, v in s.items() if k not in ("reg", "st", "cl_st")})
    if inner_on(item):                               # 12/18 이너 라벨 축: 엑셀 지정 칸을 PREP 품번별 값으로(판매 캐시 줄에 없는 칸 포함)
        ex = prep_inner(conn, item, sesns, INNER_COLS[item])
        for s in list(styles.values()) + ny:
            for c, v in (ex.get((s["sesn"], s["part_cd"])) or {}).items():
                s[c] = v
    if acc_grouped(item):                            # 그룹 축 칸 중 스타일 줄(LABEL_COLS)에 없는 것(FABRIC_BLEND·UPF·SLOT3_NM·WASHED·FINISHING …)
        need = [a["col"] for a in acc_axes_cfg(item) if a.get("col") and a["col"] not in LABEL_COLS and a["col"] != "tag_price"]
        ex = AS.prep_extra(conn, _ACC, sesns, list(AS.EXTRA_COLS) + need)
        for s in list(styles.values()) + ny:
            s.update(ex.get((s["sesn"], s["part_cd"])) or {})
    for s in list(styles.values()) + ny:
        s["tag_price"] = s.get("tag_price")
    parts = {s["part_cd"] for s in styles.values()} | {d["part_cd"] for d in ny}
    voc_rows = [v for v in voc if v["part_cd"] in parts]
    info = dict(base=base, base_kind=base_kind, plan_has_raw=plan_has_raw, source=src["kind"], voc_status=src["voc_status"],
                closed=src["closed"], ly_wk=src["ly_wk"])
    return wk, styles, ny, voc_rows, info


def summarize(styles):
    out = {}
    for reg in ("TTL", "KOR", "CHN", "SEA"):
        cy = collections.Counter()
        ly = collections.Counter()
        ncy = nly = 0
        for s in styles.values():
            m = s["reg"].get(reg)
            if not m:
                continue
            if s["sesn"] == CY:
                cy.update(m)
                ncy += m.get("stor", 0) > 0
            else:
                ly.update(m)
                nly += m.get("cl_stor", 0) > 0
        out[reg] = {
            "cy": {"styles": ncy, "ord": cy["ord"], "stor": cy["stor"], "sale": cy["sale"], "wk": cy["wk"],
                   "amt_mkrw": rnd(cy["amt"] / 1e6, 0), "st": rnd(pct(cy["sale"], cy["stor"]))},
            "ly_same_week": {"stor": ly["stor"], "sale": ly["sale"], "st": rnd(pct(ly["sale"], ly["stor"])),
                             "amt_mkrw": rnd(ly["amt"] / 1e6, 0)},
            "ly_close": {"styles": nly, "stor": ly["cl_stor"], "sale": ly["cl_sale"], "st": rnd(pct(ly["cl_sale"], ly["cl_stor"])),
                         "amt_mkrw": rnd(ly["cl_amt"] / 1e6, 0)},
            "sale_yoy_same_week_pct": rnd(pct(cy["sale"] - ly["sale"], ly["sale"])),
            "amt_yoy_same_week_pct": rnd(pct(cy["amt"] - ly["amt"], ly["amt"])),
        }
    return out


def eta2(points):
    """points: [(group, value, weight)] — 판매율 차이를 이 축이 얼마나 설명하는지(가중 η²)."""
    pts = [(g, v, w) for g, v, w in points if v is not None and w > 0]
    W = sum(w for _, _, w in pts)
    if W == 0 or len({g for g, _, _ in pts}) < 2:
        return None
    mu = sum(v * w for _, v, w in pts) / W
    sst = sum(w * (v - mu) ** 2 for _, v, w in pts)
    by = collections.defaultdict(lambda: [0.0, 0.0])
    for g, v, w in pts:
        by[g][0] += v * w
        by[g][1] += w
    ssb = sum(b[1] * (b[0] / b[1] - mu) ** 2 for b in by.values())
    return rnd(ssb / sst, 3) if sst else None


def axis_tables(item, styles, ny, strategy):
    cy = [s for s in styles.values() if s["sesn"] == CY and s["reg"]["TTL"].get("stor", 0) > 0]
    ly = [s for s in styles.values() if s["sesn"] == LY and s["reg"]["TTL"].get("cl_stor", 0) > 0]
    tot = lambda rows, k, reg="TTL": sum(s["reg"].get(reg, {}).get(k, 0) for s in rows)
    cy_st_avg = pct(tot(cy, "sale"), tot(cy, "stor"))
    ly_st_avg = pct(tot(ly, "cl_sale"), tot(ly, "cl_stor"))
    ly_sw_avg = pct(tot(ly, "sale"), tot(ly, "stor"))
    kor_avg = pct(tot(cy, "sale", "KOR"), tot(cy, "stor", "KOR"))
    chn_avg = pct(tot(cy, "sale", "CHN"), tot(cy, "stor", "CHN"))
    out = []
    for key, name, fn in axes_for(item):
        g = collections.defaultdict(lambda: {"cy": [], "ly": [], "ny": []})
        for s in cy:
            g[fn(s, item)]["cy"].append(s)
        for s in ly:
            g[fn(s, item)]["ly"].append(s)
        for s in ny:
            g[fn(s, item)]["ny"].append(s)
        rows = []
        for val, d in g.items():
            c, l, n = d["cy"], d["ly"], d["ny"]
            st = pct(tot(c, "sale"), tot(c, "stor"))
            kst = pct(tot(c, "sale", "KOR"), tot(c, "stor", "KOR"))
            cst = pct(tot(c, "sale", "CHN"), tot(c, "stor", "CHN"))
            lst = pct(tot(l, "cl_sale"), tot(l, "cl_stor"))
            lsw = pct(tot(l, "sale"), tot(l, "stor"))          # 비교 시즌 같은 주차(시즌 진행률 보정용)
            row = dict(
                value=val,
                cy_n=len(c), cy_style_pct=rnd(pct(len(c), len(cy))), cy_stor_pct=rnd(pct(tot(c, "stor"), tot(cy, "stor"))),
                cy_sale_pct=rnd(pct(tot(c, "sale"), tot(cy, "sale"))), cy_st=rnd(st),
                cy_idx=rnd(st / cy_st_avg, 2) if st is not None and cy_st_avg else None,
                kor_idx=rnd(kst / kor_avg, 2) if kst is not None and kor_avg else None,
                chn_idx=rnd(cst / chn_avg, 2) if cst is not None and chn_avg else None,
                ly_n=len(l), ly_style_pct=rnd(pct(len(l), len(ly))), ly_cl_sale_pct=rnd(pct(tot(l, "cl_sale"), tot(ly, "cl_sale"))),
                ly_cl_st=rnd(lst), ly_cl_idx=rnd(lst / ly_st_avg, 2) if lst is not None and ly_st_avg else None,
                ly_sw_st=rnd(lsw), ly_sw_idx=rnd(lsw / ly_sw_avg, 2) if lsw is not None and ly_sw_avg else None,
                sw_progress_pct=rnd(pct(lsw, lst)) if lsw is not None and lst else None,
                ny_n=len(n), ny_style_pct=rnd(pct(len(n), len(ny))),
                kor_st=rnd(kst), chn_st=rnd(cst),
                kor_n=sum(1 for x in c if x["reg"].get("KOR", {}).get("stor", 0) > 0),
                chn_n=sum(1 for x in c if x["reg"].get("CHN", {}).get("stor", 0) > 0),
                kor_ly_sw_st=rnd(pct(tot(l, "sale", "KOR"), tot(l, "stor", "KOR"))),
                chn_ly_sw_st=rnd(pct(tot(l, "sale", "CHN"), tot(l, "stor", "CHN"))),
            )
            row["d_ny_cy_pp"] = rnd((row["ny_style_pct"] or 0) - (row["cy_style_pct"] or 0))
            row["signal"] = _signal(row)
            rows.append(row)
        rows.sort(key=lambda r: (r["value"] == L.TBA, -(r["cy_sale_pct"] or 0), -(r["ny_style_pct"] or 0)))
        tba_cy = next((r["cy_style_pct"] for r in rows if r["value"] == L.TBA), 0) or 0
        tba_ny = next((r["ny_style_pct"] for r in rows if r["value"] == L.TBA), 0) or 0
        if ny and tba_ny >= 50:
            # 기준 구성의 절반 이상이 미입력이면 구성 변화(확대·축소)를 판정하지 않는다 — 판매 강약만 남긴다
            n_in = sum(r["ny_n"] or 0 for r in rows if r["value"] != L.TBA)
            for r in rows:
                if r["value"] == L.TBA or str(r["signal"]).startswith(("표본 적음", "신규")):
                    continue
                i = r["cy_idx"] or 0
                base = "판매 강함" if i >= 1.15 else ("판매 약함" if i <= 0.85 else "판매 평균권")
                r["signal"] = f"{base} · {NY_LBL} 판정 보류(입력 {n_in}/{len(ny)})"
        out.append(dict(key=key, name=name, rows=rows,
                        eta2_cy=eta2([(fn(s, item), s["st"], s["reg"]["TTL"]["stor"]) for s in cy]),
                        tba_cy_pct=tba_cy, tba_ny_pct=tba_ny,
                        usable=tba_cy < 50 and tba_ny < 50))
    # 전략서 라이프스타일 목표
    if strategy and strategy.get("mix"):
        for a in out:
            if a["key"] == "lifestyle":
                for r in a["rows"]:
                    r["strategy_from"] = strategy["mix"]["from"].get(r["value"])
                    r["strategy_to"] = strategy["mix"]["to"].get(r["value"])
                    if r["strategy_to"] is not None and r["ny_style_pct"] is not None:
                        r["ny_vs_strategy_pp"] = rnd(r["ny_style_pct"] - r["strategy_to"])
    return out, dict(cy_st_avg=rnd(cy_st_avg), ly_cl_st_avg=rnd(ly_st_avg), ly_sw_st_avg=rnd(ly_sw_avg), kor_st_avg=rnd(kor_avg), chn_st_avg=rnd(chn_avg))


def _signal(r):
    """판매 시즌 실적 × 기준 구성(NY_LBL) 변화 판정. 표본 작으면 판정 보류."""
    if r["value"] == L.TBA:
        return "RAW 미입력"
    if (r["cy_n"] or 0) < 3 or (r["cy_stor_pct"] or 0) < 3:
        if (r["ny_n"] or 0) >= 3 and (r["cy_n"] or 0) == 0:
            return f"신규({CY} 없음)"
        return "표본 적음"
    idx, d = r["cy_idx"] or 0, r["d_ny_cy_pp"] or 0
    if idx >= 1.15 and d >= 3:
        return f"정합: 잘 팔림 → {NY_LBL} 확대"
    if idx >= 1.15 and d <= -3:
        return f"점검: 잘 팔리는데 {NY_LBL} 축소"
    if idx <= 0.85 and d >= 3:
        return f"점검: 판매 약한데 {NY_LBL} 확대"
    if idx <= 0.85 and d <= -3:
        return f"정합: 판매 약함 → {NY_LBL} 축소"
    if idx >= 1.15:
        return "강세 유지"
    if idx <= 0.85:
        return "약세 유지"
    return "평균권"


STYLE_DESC = F / "Report/HTML_Dashboard/json"


def style_desc_cards(item):
    """주간 대시보드 Style Description(mlb_style_card_pipeline.py) 최신 JSON에서 이 아이템 카드만 — 화면의 스타일 카드용.
    판매 시즌 파일이 없으면 빈 dict."""
    fs = sorted(STYLE_DESC.glob(f"style_description_{CY}_*.json"))
    if not fs:  # 12/4: 26S 처럼 전체 파일이 없으면 아이템 전용 파일(style_cards_<시즌>_<아이템>_*.json)
        fs = sorted(STYLE_DESC.glob(f"style_cards_{CY}_{item}_*.json"))
    if not fs:
        return {}, None
    d = json.loads(fs[-1].read_text(encoding="utf-8"))
    keep = ("style", "name", "name_eng", "sub_sesn", "tag_kr", "tag_cn", "domain", "fit", "fabric", "vendor", "composition", "lifestyle",
            "launch_kor", "launch_chn", "launch_gvl", "sale_dt_1st", "img", "img_cad")
    out = {}
    for c in d.get("cards") or []:
        if not mine(c.get("item"), item) or c.get("kind") != "apparel":
            continue
        cols = []
        for g in ((c.get("global") or {}).get("colors") or []):
            row = {"color": g.get("color")}
            for rg in ("kr", "cn", "sea"):
                b = g.get(rg) or {}
                row[rg] = {k: b.get(k) for k in ("ord", "inb", "ac", "stock", "wk", "wk1", "wk2")}
            cols.append(row)
        out[c["style"]] = {**{k: c.get(k) for k in keep}, "colors": cols}
    return out, dict(file=fs[-1].name, cy_wk=(d.get("meta") or {}).get("cy_wk"))


def change_decomp(item, styles, axes_keys=None):
    """판매량 변화(판매 시즌 vs 비교 시즌 같은 주)를 라벨 값 × 지역으로 나누고,
    각 칸을 '입고 효과'((올해 입고 − 작년 입고) × 작년 판매율)와 '판매율 효과'(올해 입고 × (올해 판매율 − 작년 판매율))로 쪼갠다.
    최근 한 주 판매도 작년 같은 주와 비교한다."""
    cy = [x for x in styles.values() if x["sesn"] == CY]
    ly = [x for x in styles.values() if x["sesn"] == LY]
    REGS = ("TTL", "KOR", "CHN")

    def agg(rows, reg):
        st = sum(x["reg"].get(reg, {}).get("stor", 0) for x in rows)
        sl = sum(x["reg"].get(reg, {}).get("sale", 0) for x in rows)
        wk = sum(x["reg"].get(reg, {}).get("wk", 0) for x in rows)
        return st, sl, wk

    def cell(c_rows, l_rows, reg):
        cs, cq, cw = agg(c_rows, reg)
        ls, lq, lw = agg(l_rows, reg)
        lr = lq / ls if ls else 0
        cr = cq / cs if cs else 0
        return dict(cy_stor=cs, ly_stor=ls, cy_sale=cq, ly_sale=lq, diff=cq - lq,
                    stor_effect=round((cs - ls) * lr), rate_effect=round(cs * (cr - lr)),
                    cy_st=rnd(pct(cq, cs)), ly_st=rnd(pct(lq, ls)), cy_wk=cw, ly_wk=lw,
                    wk_vs_ly=rnd(pct(cw - lw, lw)) if lw else None)
    total = {rg: cell(cy, ly, rg) for rg in REGS}
    out = []
    for key, name, fn in axes_for(item):
        if axes_keys and key not in axes_keys:
            continue
        vals = collections.defaultdict(lambda: ([], []))
        for x in cy:
            vals[fn(x, item)][0].append(x)
        for x in ly:
            vals[fn(x, item)][1].append(x)
        if L.TBA in vals and (len(vals[L.TBA][0]) > len(cy) / 2 or len(vals[L.TBA][1]) > len(ly) / 2):
            continue                                    # 미입력이 절반 넘는 축은 분해하지 않는다
        rows = []
        for v, (c_rows, l_rows) in vals.items():
            r = {"value": v, "cy_n": len(c_rows), "ly_n": len(l_rows)}
            for rg in REGS:
                r[rg] = cell(c_rows, l_rows, rg)
                td = total[rg]["diff"]
                r[rg]["diff_share"] = rnd(pct(r[rg]["diff"], td)) if td else None
                tw = total[rg]["cy_wk"]
                r[rg]["wk_share"] = rnd(pct(r[rg]["cy_wk"], tw)) if tw else None
                tq = total[rg]["cy_sale"]
                r[rg]["sale_share"] = rnd(pct(r[rg]["cy_sale"], tq)) if tq else None
            rows.append(r)
        rows.sort(key=lambda r: r["TTL"]["diff"])
        out.append(dict(key=key, name=name, rows=rows))
    return dict(rule=f"판매량 변화 = {CY} 누적 판매 − {LY} 같은 주 누적 판매. 입고 효과 = (올해 입고 − 작년 입고) × 작년 판매율, "
                     f"판매율 효과 = 올해 입고 × (올해 판매율 − 작년 판매율). 두 효과의 합 = 변화. 최근 한 주 = 기준 주 한 주 판매 vs 작년 같은 주 한 주",
                total=total, axes=out)


def recent_weeks(item, styles, cards):
    """라벨 값별 최근 3주 판매(이번 주·전주·전전주, 스타일 카드 자료)와 작년 같은 주 한 주 판매 — 지금 무엇이 팔리기 시작했나"""
    if not cards:
        return None
    cy = [x for x in styles.values() if x["sesn"] == CY]

    def w3(code, rg):
        c = cards.get(code)
        if not c:
            return (0, 0, 0)
        t = [0, 0, 0]
        for col in c["colors"]:
            regs = ("kr", "cn", "sea") if rg == "TTL" else ({"KOR": ("kr",), "CHN": ("cn",)}[rg])
            for r_ in regs:
                b = col.get(r_) or {}
                t[0] += b.get("wk") or 0
                t[1] += b.get("wk1") or 0
                t[2] += b.get("wk2") or 0
        return tuple(t)
    out = []
    for key, name, fn in axes_for(item):
        g = collections.defaultdict(list)
        for x in cy:
            g[fn(x, item)].append(x)
        rows = []
        for v, xs in g.items():
            if v == L.TBA:
                continue
            r = {"value": v, "n": len(xs)}
            for rg in ("TTL", "KOR", "CHN"):
                a = [w3(x["part_cd"], rg) for x in xs]
                r[rg] = dict(wk=sum(t[0] for t in a), wk1=sum(t[1] for t in a), wk2=sum(t[2] for t in a))
            rows.append(r)
        tot = {rg: sum(r[rg]["wk"] for r in rows) for rg in ("TTL", "KOR", "CHN")}
        tot2 = {rg: sum(r[rg]["wk2"] for r in rows) for rg in ("TTL", "KOR", "CHN")}
        for r in rows:
            for rg in ("TTL", "KOR", "CHN"):
                r[rg]["share_now"] = rnd(pct(r[rg]["wk"], tot[rg])) if tot[rg] else None
                r[rg]["share_2wk_ago"] = rnd(pct(r[rg]["wk2"], tot2[rg])) if tot2[rg] else None
        rows.sort(key=lambda r: -r["TTL"]["wk"])
        out.append(dict(key=key, name=name, rows=rows))
    return dict(rule="최근 3주 = 기준 주(이번 주)·1주 전·2주 전 한 주 판매 수량(주간 대시보드 스타일 카드 자료). share_now = 이번 주 판매 중 비중", axes=out)


def china_weekly(item):
    """중국 지사 주간 리포트에서 뽑은 자료(cache/china_weekly.json, scripts/china_weekly.py 가 만든다) 중 이 아이템 몫.
    중국 시장 판단의 1순위 자료다(기사보다 앞)."""
    p = ROOT / "cache/china_weekly.json"
    if not p.exists():
        return None, {}
    d = json.loads(p.read_text(encoding="utf-8"))
    strip = lambda h: re.sub(r"<[^>]+>", "", str(h or "")).replace("&nbsp;", " ").replace("&yen;", "¥").strip()
    key = CN_KEY.get(item, item)
    out = dict(source=d["_meta"]["source"], week=d["_meta"]["week"], period=d["_meta"].get("meta"))
    cb, cbw = d.get("CAT_B") or {}, d.get("CAT_B_W") or {}
    out["brand_rank_month"] = {seg: (cb.get(seg) or {}).get(key) for seg in ("all", "feminine", "sportive") if (cb.get(seg) or {}).get(key)}
    w = (cbw.get(key) or {})
    out["brand_rank_week"] = {seg: w.get(seg) for seg in ("all", "feminine", "sportive") if w.get(seg)}
    for k in ("brand_rank_month", "brand_rank_week"):
        for seg, rows in out[k].items():
            out[k][seg] = [dict(rank=r.get("rank"), name=r.get("name"), last_rank=r.get("lr"), sales_cny=r.get("s"), share_pct=round((r.get("share") or 0) * 100, 1), yoy=r.get("yoy")) for r in rows[:20]]
    cats = lambda arr: next((dict(sales=r.get("sales"), ly=r.get("ly"), yoy=r.get("yoy"), share=r.get("share")) for r in (arr or []) if r.get("cat") == key), None)
    out["market_cat_month"] = cats(d.get("ALL_NEW_D"))
    out["market_cat_week"] = cats(d.get("ALL_NEW_D_W"))
    out["mlb_cat_month"] = cats(d.get("MLB_FW26_D"))
    out["mlb_cat_week"] = cats(d.get("MLB_FW26_D_W"))
    out["insights"] = [dict(title=strip(x.get("ttl")), body=strip(x.get("body"))[:900]) for x in (d.get("INSIGHT_M") or []) + (d.get("INSIGHT_W") or [])]
    items = {}
    comp = []
    for b in (d.get("COMP_TOP5_DATA") or {}).get(key) or []:
        prods = []
        for i, pr in enumerate(b.get("products") or []):
            iid = "cn:" + (re.search(r"id=(\d+)", pr.get("link") or "") or [None, f"{b['name']}-{i}"])[1]
            items[iid] = dict(id=iid, src="중국 티몰", name=pr.get("name"), brand=b.get("name"), img=pr.get("img") or None, url=pr.get("link"),
                              price=round(pr["ref"] * FX_CY) if pr.get("ref") else None, price_cny=pr.get("ref"), qty=pr.get("qty"),
                              labels={"tags": pr.get("tags") or []})
            prods.append(dict(id=iid, name=pr.get("name"), price_cny=pr.get("ref"), qty=pr.get("qty"), tags=pr.get("tags")))
        comp.append(dict(brand=b.get("name"), units=b.get("total"), products=prods))
    out["comp_top5"] = comp
    vk = [c.lower() for c in CODES.get(item, [item])][::-1]          # 스웨터: 풀오버(kp) 먼저, 가디건(kc)은 voc_extra
    v = (d.get("FW_VOCSEC") or {}).get(f"{vk[0]}{CY[:2]}fw") or (d.get("FW_VOCSEC") or {}).get(f"{vk[0]}26fw")
    if v:
        out["voc"] = {k: v.get(k) for k in ("cat", "season", "fetched", "n_resp", "n_styles", "n_shops", "cat_overall", "cat_low", "overview", "cat_dim")}
        out["voc"]["cross"] = [dict(key=c.get("key"), label=c.get("label"), rows=[{kk: r.get(kk) for kk in ("val", "n_styles", "all") if kk in r} for r in (c.get("rows") or [])[:12]]) for c in (v.get("cross") or [])]
        out["voc"]["kind"] = KIND_KO.get(vk[0].upper(), vk[0].upper())
    for extra in vk[1:]:
        v2 = (d.get("FW_VOCSEC") or {}).get(f"{extra}{CY[:2]}fw") or (d.get("FW_VOCSEC") or {}).get(f"{extra}26fw")
        if v2:
            out.setdefault("voc_extra", []).append({**{k: v2.get(k) for k in ("cat", "season", "fetched", "n_resp", "n_styles", "n_shops", "cat_overall", "cat_low", "overview", "cat_dim")},
                                                    "kind": KIND_KO.get(extra.upper(), extra.upper())})
    return out, items


def china_weekly_acc(item):
    """④ 중국 지사 주간 리포트의 티몰 ACC 표(ACC_ALL_CAT_* 시장 · ACC_MLB_CAT_* MLB · ACC_BRAND_<cat>_M 브랜드) 중 이 카테고리(acc_source.TMALL_CAT).
    → (자료, 상품 dict, 자료 없음 이유|None). 리포트는 26FW(W39~)뿐이라 S/S 페이지에는 쓰지 않는다(S/S 에 가을·겨울 자료 금지)."""
    if FS.parse_season(CY)[1] == "S":
        return None, {}, "자료 없음 — 중국 지사 리포트의 티몰 ACC 표는 26FW 시장(W39~)뿐이라 S/S 판매 창(3~8월) 자료가 아님(S/S 페이지에 가을·겨울 자료 금지)"
    cat = AS.TMALL_CAT.get(item)
    if item == "BGX":
        cat = None                                   # 묶음 페이지: 절(BKB·BPK)마다 따로 읽는다
    p = ROOT / "cache/china_weekly.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    if not cat:
        return None, {}, f"자료 없음 — 티몰 ACC 표에 이 카테고리 칸이 없음(티몰 ACC 표에 {disp(item)} 없음)"
    if not d.get("ACC_ALL_CAT_M"):
        return None, {}, "자료 없음 — cache/china_weekly.json 에 ACC 표가 없음(scripts/china_weekly.py 를 다시 돌린다)"
    strip = lambda h: re.sub(r"<[^>]+>", "", str(h or "")).replace("&nbsp;", " ").replace("&yen;", "¥").strip()
    row = lambda arr: next((dict(sales=r.get("s"), ly=r.get("ly"), yoy=r.get("yoy"), share=r.get("share")) for r in (arr or []) if r.get("cat") == cat), None)
    g = AS.sub_cfg(item).get("group")
    gk = AS.TMALL_GROUP_KEY.get(g)
    bk = AS.TMALL_BRAND_KEY.get(cat, cat.replace(" ", "_"))
    brands = lambda rows: [dict(rank=r.get("rank"), name=r.get("name"), sales_cny=r.get("s"), share_pct=r.get("share"), yoy=r.get("yoy")) for r in (rows or [])[:20]]
    out = dict(source=d["_meta"]["source"], week=d["_meta"]["week"], period=d["_meta"].get("meta"), tmall_cat=cat, kind="ACC",
               market_cat_month=row(d.get("ACC_ALL_CAT_M")), market_cat_week=row(d.get("ACC_ALL_CAT_W")),
               mlb_cat_month=row(d.get("ACC_MLB_CAT_M")), mlb_cat_week=row(d.get("ACC_MLB_CAT_W")),
               brand_rank_month={"cat": brands(d.get(f"ACC_BRAND_{bk}_M"))} if d.get(f"ACC_BRAND_{bk}_M") else {},
               group_brand_rank={"month": brands(d.get(f"ACC_{gk}_BRAND_M")), "week": brands(d.get(f"ACC_{gk}_BRAND_W"))} if gk else {},
               insights=[dict(title=strip(x.get("ttl")), body=strip(x.get("body"))[:900]) for x in (d.get("ACC_INSIGHT_M") or []) + (d.get("ACC_INSIGHT_W") or [])],
               note="티몰 ACC 표(월·주). 볼캡은 구조 구분 없이 BALLCAP, 선캡·메쉬캡은 SUMMER CAP, 방한모→FW ETC 는 추정. 상품 사진 표는 없음(브랜드 순위만)")
    return out, {}, None


def acc_group_meta(item, styles, ny, pack, cw_why):
    """② 그룹 라벨 축별 채움률(판매 시즌·비교 시즌·기준 구성) — 0% 축은 'VLM 필요'로 표시만 한다(값을 만들지 않음). ⑤ 이니셜 오더 묶음 축."""
    g, G = AS.group_cfg(item)
    cy = [s for s in styles.values() if s["sesn"] == CY and s["reg"]["TTL"].get("stor", 0) > 0]
    ly = [s for s in styles.values() if s["sesn"] == LY and (s["reg"]["TTL"].get("cl_stor") or 0) > 0]
    fill = lambda rows, fn: (rnd(pct(sum(1 for s in rows if fn(s, item) != L.TBA), len(rows))) if rows else None)
    axes = []
    for a in acc_axes_cfg(item):
        if not a.get("col"):
            axes.append(dict(key=a["key"], name=a["name"], col=None, status="VLM 필요 — PREP 칸 없음", note=a.get("note")))
            continue
        fn = _acc_axis_fn(a)
        fs, fl, fb = fill(cy, fn), fill(ly, fn), fill(ny, fn)
        vals = collections.Counter(fn(s, item) for s in cy + ny if fn(s, item) != L.TBA)
        st = "ok"
        if not fs and not fb:
            st = "VLM 필요 — 판매 시즌·기준 구성 모두 0%"
        elif not fb and ny:
            st = f"VLM 필요 — 기준 구성({NY_LBL}) 0%"
        elif not fs:
            st = f"VLM 필요 — 판매 시즌({CY}) 0%"
        axes.append(dict(key=a["key"], name=a["name"], col=a["col"], fill_sales=fs, fill_ly=fl, fill_base=fb, n_values=len(vals),
                         top=[[v, n] for v, n in vals.most_common(6)], status=st, **({"note": a["note"]} if a.get("note") else {})))
    # 칸 축(라이프스타일 × ?) 자동 선정(12/6 사용자: 핏 대신 판매와 가장 밀접한 라벨, 자료가 충분한 것).
    #  자료 충분 = 판매 시즌 채움 80% 이상 · 기준 구성 채움 80% 이상(기준 구성이 있을 때) · 모델 2개 이상인 값이 2개 이상이고 그 값들이 채워진 모델의 70% 이상.
    #  밀접 = 그 값들로 나눴을 때 판매율 차이를 얼마나 설명하는지(입고 가중 η², 모델 2개 이상인 값만) — 가장 큰 축. 같으면 채움률 높은 축.
    by_key = {a["key"]: a for a in acc_axes_cfg(item) if a.get("col")}
    cands = []
    for a in axes:
        if not a.get("col") or a["key"] in ("lifestyle", "gender", "PRICE_BAND"):
            continue
        fn = _acc_axis_fn(by_key[a["key"]])
        cnt = collections.Counter(fn(s, item) for s in cy if fn(s, item) != L.TBA)
        big = {v for v, n in cnt.items() if n >= 2}
        cov = pct(sum(cnt[v] for v in big), sum(cnt.values()))
        why = []
        if (a.get("fill_sales") or 0) < 80:
            why.append(f"판매 시즌 채움 {a.get('fill_sales')}%")
        if ny and (a.get("fill_base") or 0) < 80:
            why.append(f"기준 구성 채움 {a.get('fill_base')}%")
        if len(big) < 2:
            why.append("모델 2개 이상인 값이 2개 미만")
        elif (cov or 0) < 70:
            why.append(f"모델 2개 이상 값의 비중 {rnd(cov)}%")
        e = eta2([(fn(s, item), s["st"], s["reg"]["TTL"]["stor"]) for s in cy if fn(s, item) in big]) if len(big) >= 2 else None
        cands.append(dict(key=a["key"], name=a["name"], eta2=e, fill_sales=a.get("fill_sales"), fill_base=a.get("fill_base"),
                          values=len(cnt), values_2plus=len(big), ok=not why, why=" · ".join(why) or "충분"))
    good = sorted([c for c in cands if c["ok"] and c["eta2"] is not None], key=lambda c: (-c["eta2"], -(c["fill_base"] or 0), -(c["fill_sales"] or 0)))
    oa = G.get("order_axis") or "auto"
    if oa != "auto":                                 # 12/6 사용자: 그룹 고정 축(모자=핏·가방=크기·신발=굽 높이), 자동 선정은 참고 후보로만
        fx = next((a for a in axes if a["key"] == oa), None)
        fc = next((c for c in cands if c["key"] == oa), {})
        order = (dict(key=fx["key"], name=fx["name"], eta2=fc.get("eta2"), why="그룹 고정 축(acc_groups.json) — 아래 후보는 판매율 차이를 가르는 라벨 참고용")
                 if fx else dict(key=None, name=None, why=f"그룹 고정 축 {oa} 없음 → 라이프스타일만"))
    else:
        pick = good[0] if good else None
        order = (dict(key=pick["key"], name=pick["name"], eta2=pick["eta2"],
                      why=f"자동 선정 — 자료 충분한 축 {len(good)}개 중 판매율 차이 설명력(입고 가중 η²) 최대 {pick['eta2']}")
                 if pick else dict(key=None, name=None, why="자료 충분한 그룹 축 없음 → 라이프스타일만"))
    order["candidates"] = sorted(cands, key=lambda c: (not c["ok"], -(c["eta2"] or 0)))
    pg = AS.page_cfg(out_stem(item)) or {}
    return dict(group=g, group_name=G.get("name_ko"), sub=item, sub_name=AS.sub_cfg(item).get("name_ko"), page=pg.get("stem"),
                title=pg.get("title_ko"), status=pg.get("status"), axes=axes, order_axis=order,
                vlm_needed=[a["name"] for a in axes if a["status"] != "ok"],
                china_weekly=cw_why or "있음 — pack.china_weekly(티몰 ACC 표)",
                rule="축 = plan/acc_groups.json groups.*.axes(하위 카테고리 axes 우선). 'VLM 필요' 축은 값을 만들지 않고 표시만.")


def acc_sections(conn, stem):
    """묶음 페이지의 절(plan/acc_groups.json pages[].sections) — 하위 카테고리별 판매·모델·이니셜/리오더·라벨 요약. 모양 = section_schema."""
    pg = AS.page_cfg(stem)
    if not pg or not pg.get("sections"):
        return None
    import build_group_pack as GP
    out = {}
    for s in pg["sections"]:
        print(f"  [절 {s['key']}] {s['sub']} {s['sales']}→{s['base']}")
        out[s["key"]] = GP.sub_summary(conn, s["sub"], s["sales"], s["ly"], s["base"], ref_raw=s.get("ref_raw"), why=s.get("why"))
    return out


def brand_dna():
    """MLB 브랜드 DNA 큰 방향성(DNA/01_MLB_DNA_큰방향성.md)을 절(###, 없으면 ##) 단위로 — 근거 경로 brand_dna/D01 …"""
    p = ROOT.parent / "DNA/01_MLB_DNA_큰방향성.md"
    if not p.exists():
        return None
    txt = p.read_text(encoding="utf-8")
    out, cur, h2 = [], None, ""
    for ln in txt.splitlines():
        m2, m3 = re.match(r"^## (.+)", ln), re.match(r"^### (.+)", ln)
        if m2 or m3:
            if cur and cur["text"].strip():
                out.append(cur)
            if m2:
                h2 = m2.group(1).strip()
            cur = {"key": f"D{len(out) + 1:02d}", "name": (h2 + " › " + m3.group(1).strip()) if m3 else h2, "text": ""}
            continue
        if cur is not None:
            cur["text"] += ln + "\n"
    if cur and cur["text"].strip():
        out.append(cur)
    for i, c in enumerate(out):
        c["key"] = f"D{i + 1:02d}"
        c["text"] = c["text"].strip()
    return dict(source="Total_Merchandising_Dashboard/DNA/01_MLB_DNA_큰방향성.md (회장님 주간회의 W24~W40 Top-down 요약)", sections=out)


def region_compare(axes, avg, min_n=2):
    """라벨 값마다 한국·중국 판매율을 각자 평균과 비교해 네 칸으로 나눈다.
    강함 = 그 지역 평균의 1.10배 이상, 약함 = 0.90배 이하. 그 지역에서 팔린 스타일이 min_n개 미만이면 '표본 적음'."""
    def lv(i):
        if i is None:
            return None
        return "강" if i >= 1.10 else ("약" if i <= 0.90 else "평균")
    out = []
    for a in axes:
        if not a.get("usable", True):
            continue
        for r in a["rows"]:
            if r["value"] == L.TBA:
                continue
            k, c = lv(r.get("kor_idx")), lv(r.get("chn_idx"))
            small = (r.get("kor_n") or 0) < min_n or (r.get("chn_n") or 0) < min_n
            if k is None or c is None:
                continue
            if k == "강" and c == "강":
                q = "둘 다 강함"
            elif k == "약" and c == "약":
                q = "둘 다 약함"
            elif k == "강" and c != "강":
                q = "한국만 강함"
            elif c == "강" and k != "강":
                q = "중국만 강함"
            else:
                continue
            out.append(dict(axis=a["key"], axis_name=a["name"], value=r["value"], quad=q, small_sample=small,
                            kor_st=r.get("kor_st"), chn_st=r.get("chn_st"), kor_idx=r.get("kor_idx"), chn_idx=r.get("chn_idx"),
                            kor_n=r.get("kor_n"), chn_n=r.get("chn_n"), kor_ly_sw_st=r.get("kor_ly_sw_st"),
                            chn_ly_sw_st=r.get("chn_ly_sw_st"), ny_n=r.get("ny_n")))
    order = {"둘 다 강함": 0, "한국만 강함": 1, "중국만 강함": 2, "둘 다 약함": 3}
    out.sort(key=lambda x: (order[x["quad"]], x["small_sample"], -abs((x["kor_idx"] or 1) - (x["chn_idx"] or 1))))
    return dict(rule="강함 = 그 지역 평균 판매율의 1.10배 이상, 약함 = 0.90배 이하. 평균은 한국·중국 각자의 이 아이템 평균",
                kor_avg=avg.get("kor_st_avg"), chn_avg=avg.get("chn_st_avg"), rows=out)


def region_top(styles, n=6):
    """지역별 판매 수량 상위 스타일(그 지역 판매율과 함께) — 화면의 자사 상품 카드용"""
    cy = [x for x in styles.values() if x["sesn"] == CY]
    out = {}
    for reg in ("KOR", "CHN"):
        rows = [x for x in cy if x["reg"].get(reg, {}).get("stor", 0) > 0]
        rows.sort(key=lambda x: -x["reg"][reg].get("sale", 0))
        out[reg] = [dict(part_cd=x["part_cd"], prdt_nm=x["prdt_nm"], sale=x["reg"][reg].get("sale"),
                         st=rnd(pct(x["reg"][reg].get("sale", 0), x["reg"][reg].get("stor", 0)))) for x in rows[:n]]
    return out


def brand_region(item):
    """MLB 의류 전체 아이템의 한국·중국 숫자(같은 판매 주차) — 이 아이템의 중국 비중·지역 성장이 특별한지 보는 기준"""
    src = source()
    agg = {}
    for reg in ("KOR", "CHN", "SEA"):
        for x in src[reg.lower()]:
            if x["sesn"] not in (CY, LY):
                continue
            a = agg.setdefault(item if mine(x["item"], item) else x["item"], {r: collections.Counter() for r in ("KOR", "CHN", "SEA")})
            if x["sesn"] == CY:
                a[reg].update(dict(stor=f0(x["cy_stor_qty"]), sale=f0(x["cy_ac_sale_qty"])))
            else:
                a[reg].update(dict(ly_stor=f0(x["ly_stor_qty"]), ly_sale=f0(x["ly_ac_sale_qty"])))
    rows = []
    tot = {r: collections.Counter() for r in ("KOR", "CHN", "SEA")}
    for it, a in agg.items():
        sale = sum(a[r]["sale"] for r in a)
        if sale < 3000:
            continue
        for r in a:
            tot[r].update(a[r])
        rows.append(dict(item=it, sale=sale, chn_share=rnd(pct(a["CHN"]["sale"], sale)),
                         kor_st=rnd(pct(a["KOR"]["sale"], a["KOR"]["stor"])), chn_st=rnd(pct(a["CHN"]["sale"], a["CHN"]["stor"])),
                         kor_sale_vs_ly=rnd(pct(a["KOR"]["sale"] - a["KOR"]["ly_sale"], a["KOR"]["ly_sale"])) if a["KOR"]["ly_sale"] else None,
                         chn_sale_vs_ly=rnd(pct(a["CHN"]["sale"] - a["CHN"]["ly_sale"], a["CHN"]["ly_sale"])) if a["CHN"]["ly_sale"] else None))
    rows.sort(key=lambda r: -r["sale"])
    all_sale = sum(tot[r]["sale"] for r in tot)
    brand = dict(chn_share=rnd(pct(tot["CHN"]["sale"], all_sale)),
                 kor_sale_vs_ly=rnd(pct(tot["KOR"]["sale"] - tot["KOR"]["ly_sale"], tot["KOR"]["ly_sale"])),
                 chn_sale_vs_ly=rnd(pct(tot["CHN"]["sale"] - tot["CHN"]["ly_sale"], tot["CHN"]["ly_sale"])))
    me = next((r for r in rows if r["item"] == item), None)
    shares = sorted(r["chn_share"] or 0 for r in rows)
    return dict(note=f"{CY} 의류 아이템(판매 3,000장 이상) 같은 주차 기준. 판매 수량 기준 중국 비중과 지역별 작년 같은 주 대비 판매량 증감",
                brand=brand, this=me, items=rows,
                chn_share_median=shares[len(shares) // 2] if shares else None,
                chn_share_rank=(sorted([r["chn_share"] or 0 for r in rows], reverse=True).index(me["chn_share"] or 0) + 1) if me else None,
                n_items=len(rows))


def style_lists(item, styles, ny):
    cy = [s for s in styles.values() if s["sesn"] == CY and s["reg"]["TTL"].get("stor", 0) > 0]
    min_stor = 500 if item == "DJ" else 300
    big = [s for s in cy if s["reg"]["TTL"]["stor"] >= min_stor]

    def brief(s):
        t = s["reg"]["TTL"]
        return dict(part_cd=s["part_cd"], prdt_nm=s["prdt_nm"], img=s["img"], tag_price=s.get("tag_price"),
                    stor=t.get("stor"), sale=t.get("sale"), wk=t.get("wk"), st=rnd(s["st"]),
                    kor_st=rnd(pct(s["reg"].get("KOR", {}).get("sale", 0), s["reg"].get("KOR", {}).get("stor", 0))),
                    chn_st=rnd(pct(s["reg"].get("CHN", {}).get("sale", 0), s["reg"].get("CHN", {}).get("stor", 0))),
                    chn_sale_share=rnd(pct(s["reg"].get("CHN", {}).get("sale", 0), t.get("sale", 0))),
                    labels=_labels(item, s),
                    fabric=s.get("FABRIC_NM"), tag_price_chn=s.get("tag_price_chn"), n_colors=s.get("n_colors"),
                    reg={r: {k: s["reg"].get(r, {}).get(k) for k in ("stor", "sale")} for r in ("KOR", "CHN", "SEA")})

    def brief_ly(s):   # 작년(비교 시즌) 마감 실적 — 적중률 계산용
        t = s["reg"]["TTL"]
        return dict(part_cd=s["part_cd"], prdt_nm=s["prdt_nm"], tag_price=s.get("tag_price"), tag_price_chn=s.get("tag_price_chn"),
                    n_colors=s.get("n_colors"), cl_stor=t.get("cl_stor"), cl_sale=t.get("cl_sale"), cl_st=rnd(s.get("cl_st")),
                    reg={r: {"cl_stor": s["reg"].get(r, {}).get("cl_stor"), "cl_sale": s["reg"].get(r, {}).get("cl_sale")} for r in ("KOR", "CHN", "SEA")},
                    labels=_labels(item, s))
    top = sorted(big, key=lambda s: -(s["st"] or 0))[:10]
    bottom = sorted(big, key=lambda s: (s["st"] or 0))[:10]
    best_qty = sorted(cy, key=lambda s: -s["reg"]["TTL"].get("sale", 0))[:10]
    # 기준 구성: 유사 스타일 성과 연결
    by_part = {(s["sesn"], s["part_cd"]): s for s in styles.values()}
    ny_list = []
    for d in ny:
        sim = d.get("similar")
        ref = None
        if sim:
            for code in re.split(r"[,/\s]+", sim):
                code = code.strip()
                for ses in (CY, LY):
                    s = by_part.get((ses, code)) or next((v for (ss, p), v in by_part.items() if ss == ses and code and code in p), None)
                    if s:
                        ref = dict(part_cd=s["part_cd"], sesn=ses, st=rnd(s["st"] if ses == CY else s["cl_st"]),
                                   sale=s["reg"]["TTL"].get("sale" if ses == CY else "cl_sale"), prdt_nm=s["prdt_nm"])
                        break
                if ref:
                    break
        ny_list.append(dict(part_cd=d["part_cd"], prdt_nm=d["prdt_nm"], img=d["img"], tag_price=d.get("tag_price"),
                            ord_kor=d.get("ord_kor"), ord_chn=d.get("ord_chn"), similar=sim, similar_ref=ref,
                            tag_price_chn=d.get("tag_price_chn"), n_colors=d.get("n_colors"), ord_gvl=d.get("ord_gvl"), launch_kor=d.get("launch_kor"),
                            labels=_labels(item, d),
                            fabric=d.get("FABRIC_NM")))
    return dict(min_stor_for_rank=min_stor, top_st=[brief(s) for s in top], bottom_st=[brief(s) for s in bottom],
                best_qty=[brief(s) for s in best_qty], cy_all=[brief(s) for s in sorted(cy, key=lambda s: -s["reg"]["TTL"].get("sale", 0))],
                ly_all=[brief_ly(s) for s in styles.values() if s["sesn"] == LY and (s["reg"]["TTL"].get("cl_stor") or 0) > 0],
                ny_all=ny_list)


def color_table(item):
    rows = [x for x in source()["color"] if mine(x["item"], item)]
    g = collections.defaultdict(lambda: collections.Counter())
    for x in rows:
        g[L.color_family(x["color_cd"])].update(dict(sale=f0(x["cy_ac_sale_qty"]), stor=f0(x["cy_stor_qty"]), ly_sale=f0(x["ly_ac_sale_qty"])))
    ts = sum(c["sale"] for c in g.values())
    tst = sum(c["stor"] for c in g.values())
    avg = pct(ts, tst)
    out = []
    for k, c in g.items():
        st = pct(c["sale"], c["stor"])
        out.append(dict(value=k, sale_pct=rnd(pct(c["sale"], ts)), stor_pct=rnd(pct(c["stor"], tst)), st=rnd(st),
                        idx=rnd(st / avg, 2) if st is not None and avg else None))
    return sorted(out, key=lambda x: -(x["sale_pct"] or 0))


_VOC_EMPTY = {"无", "没有", "沒有", "暂无", "無", "没", "无无", "无。", "没有。", "/", "-", "null", "none", "无意见", "没有意见", "暂时没有"}


def _voc_txt(s):
    """'无/没有'(없음) 같은 빈 답은 의견 없음으로 처리."""
    t = (s or "").strip().strip("。.,，!！ ")
    return "" if not t or t.lower() in _VOC_EMPTY else t


def voc_summary(voc_rows, styles):
    if not voc_rows:
        return None
    lab = {s["part_cd"]: s for s in styles.values()}
    dims = collections.defaultdict(lambda: {"n": 0, "good": 0, "bad": 0, "score": [], "bad_txt": collections.Counter(), "good_txt": collections.Counter()})
    by_style = collections.defaultdict(lambda: {"n": 0, "bad": 0})
    dates = []
    for v in voc_rows:
        d = dims[v["dimension"]]
        d["n"] += 1
        dates.append(str(v["dt"]))
        g, b = _voc_txt(v.get("good_raw")), _voc_txt(v.get("bad_raw"))
        d["good"] += bool(g)
        d["bad"] += bool(b)
        if v.get("dimension_score") is not None:
            d["score"].append(f0(v["dimension_score"]))
        if b:
            d["bad_txt"][b[:40]] += 1
        if g:
            d["good_txt"][g[:40]] += 1
        by_style[v["part_cd"]]["n"] += 1
        by_style[v["part_cd"]]["bad"] += bool(b)
    out_d = []
    for k, d in dims.items():
        out_d.append(dict(dimension=k, n=d["n"], good=d["good"], bad=d["bad"], bad_rate=rnd(pct(d["bad"], d["good"] + d["bad"])),
                          avg_score=rnd(statistics.mean(d["score"]), 2) if d["score"] else None,
                          top_bad=d["bad_txt"].most_common(8), top_good=d["good_txt"].most_common(5)))
    out_d.sort(key=lambda x: -x["n"])
    # 라벨별 불만율(스타일 라벨과 연결)
    by_label = {}
    for col in ("FIT_INFO1", "LENGTH_NM", "PRDT_WEIGHT", "lifestyle", "DOWN_NM", "NECK_TYPE", "gender"):
        c = collections.defaultdict(lambda: [0, 0])
        for p, s in by_style.items():
            if p in lab:
                v = L.norm(lab[p].get(col))
                c[v][0] += s["n"]
                c[v][1] += s["bad"]
        rows = [dict(value=k, n=v[0], bad_rate=rnd(pct(v[1], v[0]))) for k, v in c.items() if v[0] >= 10]
        if len(rows) >= 2:
            by_label[col] = sorted(rows, key=lambda r: -(r["bad_rate"] or 0))
    worst = sorted([(p, s) for p, s in by_style.items() if s["n"] >= 6], key=lambda x: -x[1]["bad"] / x[1]["n"])[:8]
    return dict(rows=len(voc_rows), styles=len(by_style), period=[min(dates), max(dates)], dimensions=out_d, by_label=by_label,
                worst_styles=[dict(part_cd=p, prdt_nm=lab.get(p, {}).get("prdt_nm"), n=s["n"], bad_rate=rnd(pct(s["bad"], s["n"])))
                              for p, s in worst])


# ═══ 시장(무신사) ═══════════════════════════════════════════════
REVIEW_THEMES = {
    "DJ": {"보온": ["따뜻", "보온", "춥", "추위", "훈훈"], "무게": ["가볍", "가벼", "무겁", "무거"],
           "핏·사이즈": ["사이즈", "핏", "크게", "작게", "오버", "정사이즈", "품"], "기장": ["기장", "길이", "짧", "길어"],
           "광택·소재": ["광", "재질", "원단", "소재", "바스락", "부스럭"], "털빠짐": ["털빠", "털 빠", "깃털", "털날"],
           "가성비·가격": ["가성비", "가격", "비싸", "저렴", "할인"], "색상": ["색", "컬러", "색감"],
           "마감·품질": ["마감", "박음질", "퀄리티", "품질", "실밥", "불량"], "모자·카라": ["모자", "후드", "카라", "퍼"]},
    "TR": {"보온·두께": ["따뜻", "보온", "두께", "두껍", "얇"], "보풀": ["보풀"], "핏·사이즈": ["사이즈", "핏", "크게", "작게", "오버", "정사이즈", "품"],
           "기장": ["기장", "길이", "짧", "크롭"], "촉감·소재": ["부드", "촉감", "까슬", "원단", "소재", "재질", "쫀쫀"],
           "색상": ["색", "컬러", "색감"], "가성비·가격": ["가성비", "가격", "비싸", "저렴", "할인"],
           "마감·품질": ["마감", "박음질", "퀄리티", "품질", "실밥", "불량", "지퍼"], "셋업·코디": ["셋업", "세트", "코디", "바지"]},
}


REVIEW_THEMES_COMMON = {
    "핏·사이즈": ["사이즈", "핏", "크게", "작게", "오버", "정사이즈", "품"], "기장": ["기장", "길이", "짧", "크롭"],
    "촉감·소재": ["부드", "촉감", "까슬", "원단", "소재", "재질"], "두께·계절감": ["두께", "두껍", "얇", "시원", "덥", "따뜻"],
    "색상": ["색", "컬러", "색감"], "가성비·가격": ["가성비", "가격", "비싸", "저렴", "할인"],
    "마감·품질": ["마감", "박음질", "퀄리티", "품질", "실밥", "불량"], "세탁·변형": ["세탁", "줄어", "늘어", "보풀", "이염"],
}
VLM_FILES = 0                                        # 읽은 무신사 VLM 라벨 파일 수(0이면 한계에 적는다)


def load_vlm_musinsa():
    """27FW 매트릭스 폴더의 무신사 VLM 라벨(FW용 자산). 없거나 못 읽으면 빈 표로 넘어간다."""
    global VLM_FILES
    out = {}
    VLM_FILES = 0
    try:
        import pandas as pd
        fs = sorted(glob.glob(str(MATRIX / "data/vlm_labeling/musinsa_labeled_vlm_full26*.csv"))) + \
            glob.glob(str(MATRIX / "data/vlm_labeling/musinsa_labeled_vlm_full.csv"))
        VLM_FILES = len(fs)
        for f in fs:
            d = pd.read_csv(f, dtype=str)
            for _, x in d.iterrows():
                out[str(x["product_code"])] = {k: x.get(k) for k in ("lifestyle", "fit", "length2_nm", "prdt_weight", "down_nm", "weave", "gender")}
    except Exception as e:  # noqa: BLE001
        print("  VLM csv 읽기 실패:", e)
    return out


def market_musinsa(conn, item):
    cur = conn.cursor()
    cur.execute("""SELECT PERIOD_DATE::string, GF, CATEGORY_TITLE, RANK, ITEM_RANK, GOODS_NO, GOODS_NAME, BRAND_NAME,
                          NORMAL_PRICE, FINAL_PRICE, FINAL_DISCOUNT, REVIEW_COUNT, REVIEW_SCORE, IMAGE_URL
                   FROM FNF.ORG_MLB_AX.MUSINSA_RANKING
                   WHERE ITEM_CODE IN """ + item_in(item)[0] + """ AND PERIOD_TYPE='weekly' AND PERIOD_DATE >= %s""", (*item_in(item)[1], MKT_FROM))
    # 끝 날짜는 SQL이 아니라 여기서 거른다: 같은 주·같은 상품의 순위가 같을 때 '먼저 온 줄'이 남는데,
    # SQL 글자를 바꾸면 줄 순서가 달라져 기본 시즌 숫자가 흔들린다(실제로 확인됨).
    rows = [r for r in cur.fetchall() if r[0][:10] <= MKT_TO]
    cur.execute("SELECT MIN(PERIOD_DATE)::string, MAX(PERIOD_DATE)::string FROM FNF.ORG_MLB_AX.MUSINSA_RANKING WHERE PERIOD_TYPE='weekly'")
    table_range = list(cur.fetchone())               # 표 전체에 자료가 있는 기간(한계 문구용, pack 에는 넣지 않는다)
    gfs = collections.Counter(r[1] for r in rows)
    weeks = sorted({r[0] for r in rows})
    # 같은 주·같은 상품은 가장 좋은 순위 1번만(카테고리·성별 필터 중복 제거). 점수 = 21 - 순위
    best = {}
    for pdte, gf, cat, rank, irank, g, nm, br, npx, fpx, disc, rc, rs, img in rows:
        k = (pdte, g)
        if k not in best or rank < best[k]["rank"]:
            best[k] = dict(week=pdte, gf=gf, cat=cat, rank=int(rank), goods=str(g), name=nm, brand=br, normal=f0(npx),
                           price=f0(fpx), disc=f0(disc), rc=f0(rc), rs=f0(rs), img=img)
    goods = {}
    for b in best.values():
        g = goods.setdefault(b["goods"], dict(goods=b["goods"], name=b["name"], brand=b["brand"], img=b["img"], weeks=0,
                                               points=0, best_rank=99, price=[], normal=b["normal"], cats=collections.Counter(),
                                               reviews=0, score=None, first=b["week"], last=b["week"]))
        g["weeks"] += 1
        g["points"] += 21 - b["rank"]
        g["best_rank"] = min(g["best_rank"], b["rank"])
        g["price"].append(b["price"])
        g["cats"][b["cat"]] += 1
        g["reviews"] = max(g["reviews"], b["rc"])
        g["score"] = b["rs"] or g["score"]
        g["first"], g["last"] = min(g["first"], b["week"]), max(g["last"], b["week"])
    vlm = load_vlm_musinsa()
    # 12/5: Snowflake MUSINSA_PRODUCT 의 무신사 VLM 라벨(독립 재판정 관문 통과분 VLM_IS_RELEASED) — 시즌 무관 디자인·핏·소재·깃·컬러·패턴
    VLMQ = {"design": "VLM_DESIGN_TYPE_LABEL", "vfit": "VLM_FIT", "silhouette": "VLM_SILHOUETTE", "vlen": "VLM_GARMENT_LENGTH",
            "mat": "VLM_MATERIAL", "collar": "VLM_COLLAR_TYPE", "neckline": "VLM_NECKLINE", "color": "VLM_COLOR", "pattern": "VLM_PATTERN"}
    ids_ = [g for g in goods if str(g).isdigit()]
    if ids_:
        cur.execute(f"SELECT GOODS_NO::string, {', '.join(VLMQ.values())} FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT "
                    f"WHERE VLM_IS_RELEASED AND GOODS_NO IN ({','.join(ids_)})")
        for r in cur.fetchall():
            d = {k: v for k, v in zip(VLMQ, r[1:]) if v not in (None, "", "nan")}
            if d:
                vlm[str(r[0])] = {**(vlm.get(str(r[0])) or {}), **d}
    # 12/5 사용자: 무신사 분류가 잘못 묶은 다른 아이템(TR 분류 속 바람막이·쉘·패딩)은 시장 신호가 아니다 → 분석 전에 뺀다.
    # 사진 라벨(VLM)이 그 아이템이 아니라고 본 상품 + 이름이 분명히 다른 아이템인 상품. 이름에 '트랙·트레이닝·져지'가 있으면 남긴다.
    # 아이템별 규칙: hard = 이름만으로 무조건 뺌 / soft = 사진 라벨(VLM) 또는 이름이 다른 아이템인데 keep 이름이 없을 때 뺌
    RULES = {
        "TR": dict(hard_n=r"패딩|패디드|다운|윈드브레이커|원드브레이커|바람막이|캔버스",
                   soft_d={"windbreaker", "puffer jacket", "Shell Jacket", "Zip-front Jacket", "Fur Jacket"},
                   soft_n=r"쉘 ?재킷|쉘 ?자켓", keep=r"트랙|트레이닝|져지|저지|스웨트|후디|집업|ZIP|[Zz]ip"),
        "SWT": dict(soft_d={"Fur Jacket", "Fur Coat", "puffer jacket", "Quilted Liner Jacket"}, soft_n=r"패딩|다운|퀼팅", keep=r"니트|KNIT|[Kk]nit"),
        "TS": dict(soft_d={"windbreaker", "Hood Zip-up", "Polo Sweater", "Crewneck Sweatshirt", "Half Zip Sweatshirt"},
                   soft_n=r"니트|맨투맨|후드|집업|윈드", keep=r"티셔츠|롱슬리브|롱 슬리브|반팔티|긴팔티|반소매|긴소매|[Tt]-?[Ss]hirt|[Tt]ee"),
        "HD": dict(hard_n=r"집업|풀 ?집|[Zz]ip", soft_d={"Hood Zip-up"}, keep=r"후드|후디|[Hh]ood"),
        "MT": dict(hard_n=r"후드|후디|풀집", soft_d={"Hood Zip-up", "hoodie", "classic t-shirt", "Graphic Tee"}, keep=r"맨투맨|스웨트|스웻|[Ss]weat"),
        "PT": dict(hard_n=r"쇼츠|반바지|숏 ?팬츠", soft_d={"cargo pants", "Parachute Pants", "bermuda shorts"}, soft_n=r"카고|파라슈트",
                   keep=r"트랙|트레이닝|스웨트|스웻|조거|[Ss]weat|[Jj]ogger"),
        "WJ": dict(hard_n=r"플리스|[Ff]leece|FLEECE|패딩|다운|와플|WAFFLE|니트",
                   soft_d={"puffer jacket", "Half Zip Sweatshirt", "hoodie", "classic military jacket", "Quilted Liner Jacket", "bomber jacket", "Zip-front Jacket"},
                   keep=r"바람막이|윈드|아노락|코치|나일론|[Ww]ind|ANORAK|[Aa]norak|쉘|3L"),
        "JP": dict(hard_n=r"코트|패딩|다운", soft_d={"Car Coat", "puffer jacket"}),
        "DP": dict(hard_n=r"쇼츠|숏 ?팬츠|반바지|스커트", soft_d={"Hot Pants", "bermuda shorts", "skort", "cargo shorts"}, keep=r"데님|청바지|[Dd]enim|[Jj]ean"),
        # 12/6 S/S 새 아이템: 우븐 반바지(SM)·니트 반바지(SP)·카라 티셔츠(PQ)
        "SM": dict(hard_n=r"데님|청바지|레깅스|바이커", soft_d={"capri pants", "Palazzo Pants", "skort", "Biker Shorts"}, keep=r"반바지|쇼츠|숏 ?팬츠|버뮤다|[Ss]horts"),
        "SP": dict(hard_n=r"데님|청바지|레깅스|바이커", soft_d={"skort", "Biker Shorts"}, keep=r"반바지|쇼츠|숏 ?팬츠|버뮤다|[Ss]horts"),
        "PQ": dict(hard_n=r"니트|스웨터|[Kk]nit", soft_d={"Polo Sweater", "Draped Jersey Top", "Utility Shirt", "Corset Top", "Button-up Shirt"}, keep=r"카라|피케|폴로|[Pp]olo|PK|럭비|[Rr]ugby"),
        # 12/6 새 아이템 8페이지: S/S 원피스(OP)·스커트(SK)·탑(TO)·데님셔츠(DR)·우븐셔츠(WS)·진스커트(DS), F/W 다운베스트(DV)·우븐셔츠(WS)
        # 무신사 분류: OP=맥시/미디/미니원피스 · SK=미니/미디/롱스커트 · TO=민소매 티셔츠 · DR·WS=셔츠/블라우스·상의 · DS=미디/롱/미니스커트 · DV=베스트·경량 패딩/패딩 베스트
        "OP": dict(hard_n=r"셋업|투피스|점프 ?수트|점프슈트", soft_d={"Dungarees / Overalls"}, soft_n=r"오버롤|스커트", keep=r"원피스|드레스|[Dd]ress"),
        "SK": dict(hard_n=r"데님|[Dd]enim|청치마|원피스|드레스|레깅스", soft_d={"bodycon dress", "slip dress"}, keep=r"스커트|치마|[Ss]kirt"),
        "TO": dict(hard_n=r"브라|반팔|반소매|니트|[Kk]nit|런닝|속옷|언더웨어|이너웨어|A-?셔츠|원피스|드레스",
                   soft_d={"undershirt", "bodycon dress", "slip dress", "henley shirt"}, keep=r"나시|슬리브리스|민소매|탱크|[Tt]ank|[Ss]leeveless|홀터|크롭"),
        "DR": dict(hard_n=r"트러커|[Tt]rucker|원피스|드레스|팬츠|청바지", soft_d={"denim jacket", "trucker jacket"}, soft_n=r"재킷|자켓|[Jj]acket", keep=r"셔츠|[Ss]hirts?"),
        "WS": dict(hard_n=r"데님|[Dd]enim|청남방|니트|[Kk]nit|원피스|드레스|베스트",
                   soft_d={"Blouse", "halter top", "camisole", "peasant top", "Sleeveless Top", "Wrap Top", "Crewneck Sweater"}, soft_n=r"블라우스|탑",
                   keep=r"셔츠|셔캣|셔켓|남방|[Ss]hirt"),
        "DS": dict(hard_n=r"팬츠|쇼츠|원피스|드레스|스코트", soft_d={"skort"}, keep=r"데님|[Dd]enim|청치마|진 ?스커트"),
        "DV": dict(hard_n=r"니트|[Kk]nit|플리스|[Ff]leece|후리스|양털|보아", soft_d={"Sweater Vest", "Fleece Vest", "Knit Vest", "Tailored Vest"},
                   keep=r"다운|패딩|퍼프|푸퍼|[Pp]uffer|[Dd]own|덕|구스|경량"),
        # 12/6 소형 의류 7페이지: F/W 패딩 점퍼(PD)·플리스 점퍼(FD)·데님 재킷(DK)·데님셔츠(DR)·스커트(SK), S/S 반팔 맨투맨(RS_28S)·데님 재킷(DK_28S)
        # 무신사 분류: PD=숏/롱패딩·경량 패딩·블루종·스타디움 등 섞임 → 충전재 이름 있는 상품만(다운/패딩 구분은 RAW 기준이라 다운 이름도 남김), 베스트·코트·플리스·가죽은 뺌
        #             FD=무스탕/퍼·플리스/뽀글이 → 니트·코트·가디건·베스트·패딩·가죽 뺌 · DK=트러커 재킷 → 셔츠(DR)·청바지·트랙탑(TR) 뺌 · RS=맨투맨/스웨트 → 긴팔·후드·집업 뺌
        "PD": dict(hard_n=r"베스트|조끼|[Vv]est|VEST|코트|[Cc]oat|COAT|플리스|[Ff]leece|FLEECE|뽀글|레더|가죽|[Ll]eather|LEATHER|데님|[Dd]enim|트러커",
                   soft_n=r".", keep=r"패딩|패디드|[Pp]add|PADD|퍼프|푸퍼|[Pp]uff|PUFF|다운|[Dd]own|DOWN|덕 ?다운|구스|[Gg]oose|인슐레이|[Ii]nsulat|INSULAT|프리마로프트|[Pp]rima[Ll]oft|PRIMALOFT|"
                                     r"퀼팅|퀼티드|퀼트|[Qq]uilt|QUILT|경량|씬라이트|써마 ?핏|세륨|아톰|눕시|온볼|온 ?자켓|[Tt]hermal|THERMAL"),
        "FD": dict(hard_n=r"니트|[Kk]nit|KNIT|코트|[Cc]oat|COAT|가디건|베스트|조끼|[Vv]est|VEST|패딩|패디드|다운|[Dd]own|퍼프|푸퍼|[Pp]uffer|레더|가죽|[Ll]eather|램스킨|[Ll]ambskin|스웨이드|[Ss]uede",
                   soft_n=r".", keep=r"플리스|후리스|뽀글|보아|[Bb]oa|BOA|[Ff]leece|FLEECE|퍼|[Ff]ur|FUR|[Ff]aux|FAUX|시어링|쉐르파|[Ss]herpa|[Ss]hear|SHEAR|무스탕|무톤|[Mm]outon|MOUTON|"
                                     r"테디|[Tt]eddy|TEDDY|신칠라|파일|[Pp]ile|폴라텍|폴라(?!티)|[Pp]olartec|레트로-?X|양털|덤블|[Dd]umble|플러피|[Ff]luffy|FLUFFY"),
        "DK": dict(hard_n=r"셔츠|[Ss]hirt|SHIRT|남방|청바지|팬츠|[Pp]ants|[Jj]eans|스커트|원피스|트랙 ?탑|트랙 ?재킷|[Tt]rack|TRACK|베스트|조끼",
                   soft_n=r".", keep=r"데님|[Dd]enim|DENIM|트러커|트럭커|[Tt]rucker|TRUCKER|청자켓|셀비지|[Ss]elvedge|SELVEDGE"),
        "RS": dict(hard_n=r"긴팔|긴소매|롱 ?슬리브|[Ll]ong ?[Ss]leeve|후드|후디|[Hh]ood|집업|[Zz]ip", soft_n=r".",
                   keep=r"반팔|반소매|숏 ?슬리브|[Ss]hort ?[Ss]leeve|하프 ?슬리브"),
        "UBC": dict(soft_d={"Neck Flap Cap", "Newsboy Cap"}, soft_n=r"쉴드|반다나|플랩|헌팅", keep=r"볼캡|[Bb]all ?[Cc]ap"),
    }.get(item) or {k: (set(v) if k == "soft_d" else v) for k, v in ((AS.sub_cfg(item).get("musinsa_filter") or {}) if acc_grouped(item) else {}).items()}
    HARD = re.compile(RULES["hard_n"]) if RULES.get("hard_n") else None
    NOT_ITEM = RULES.get("soft_d", set())
    NOT_NAME = re.compile(RULES["soft_n"]) if RULES.get("soft_n") else None
    KEEP_NAME = re.compile(RULES.get("keep") or r"(?!x)x")
    dropped = []
    for g in list(goods.values()):
        d_ = (vlm.get(g["goods"]) or {}).get("design")
        nm_ = g["name"] or ""
        hard = bool(HARD and HARD.search(nm_))
        if not hard and KEEP_NAME.search(nm_):
            continue
        if hard or (d_ in NOT_ITEM) or (NOT_NAME and NOT_NAME.search(nm_)):
            dropped.append(dict(goods=g["goods"], name=nm_, brand=g["brand"], points=g["points"], why=d_ or "이름"))
            del goods[g["goods"]]
            best = {k: b for k, b in best.items() if b["goods"] != g["goods"]}
    market_musinsa.dropped = dropped
    P = sum(g["points"] for g in goods.values()) or 1
    for g in goods.values():
        g["price"] = statistics.median(g["price"]) if g["price"] else None
        g["cat"] = g["cats"].most_common(1)[0][0]
        del g["cats"]
        g["share_pct"] = rnd(pct(g["points"], P))
        g["vlm"] = vlm.get(g["goods"])
        g["url"] = f"https://www.musinsa.com/products/{g['goods']}"
    brands = collections.defaultdict(lambda: {"points": 0, "goods": 0, "best": 99, "prices": []})
    for g in goods.values():
        b = brands[g["brand"]]
        b["points"] += g["points"]
        b["goods"] += 1
        b["best"] = min(b["best"], g["best_rank"])
        if g["price"]:
            b["prices"].append(g["price"])
    _is_mlb = lambda b: "mlb" in str(b or "").lower() or "엠엘비" in str(b or "")
    mlb_goods = [g for g in goods.values() if _is_mlb(g["brand"])]
    brand_rows = sorted([dict(brand=k, share_pct=rnd(pct(v["points"], P)), goods=v["goods"], best_rank=v["best"],
                              median_price=rnd(statistics.median(v["prices"]), -3) if v["prices"] else None)
                         for k, v in brands.items()], key=lambda x: -x["share_pct"])
    # 가격 분포(점수 가중)
    wp = sorted([(g["price"], g["points"]) for g in goods.values() if g["price"]])
    def wq(q):
        acc, tot = 0, sum(w for _, w in wp)
        for p, w in wp:
            acc += w
            if acc >= q * tot:
                return p
    cat_share = collections.Counter()
    for g in goods.values():
        cat_share[g["cat"]] += g["points"]
    # 월별 카테고리 비중(기장·경량 흐름)
    month_cat = collections.defaultdict(collections.Counter)
    for b in best.values():
        month_cat[b["week"][:7]][b["cat"]] += 21 - b["rank"]
    # VLM 라벨 분포(점수 가중, 라벨 있는 상품만)
    vdist = {}
    for col, fn in (("fit", L.fit_raw), ("length2_nm", L.len_raw), ("lifestyle", L.norm), ("prdt_weight", L.norm), ("down_nm", L.norm), ("weave", L.norm)):
        c = collections.Counter()
        cov = 0
        for g in goods.values():
            v = (g["vlm"] or {}).get(col)
            vv = fn(v) if v is not None else L.TBA
            if vv != L.TBA:
                c[vv] += g["points"]
                cov += g["points"]
        if cov:
            vdist[col] = dict(coverage_pct=rnd(pct(cov, P)), dist={k: rnd(pct(v, cov)) for k, v in c.most_common()})
    for col in ("design", "vfit", "silhouette", "vlen", "mat", "collar", "neckline", "color", "pattern"):   # 12/5 Snowflake VLM(원값)
        c = collections.Counter()
        cov = 0
        for g in goods.values():
            v = (g["vlm"] or {}).get(col)
            if v:
                c[v] += g["points"]
                cov += g["points"]
        if cov:
            vdist["vlm_" + col] = dict(coverage_pct=rnd(pct(cov, P)), goods=sum(1 for g in goods.values() if (g["vlm"] or {}).get(col)),
                                       dist={k: rnd(pct(v, cov)) for k, v in c.most_common()})
    # 12/5: 무신사 분류(cat) × VLM 디자인 — 라벨이 붙은 몫이 분류마다 달라 VLM 비중만 보면 착시(라벨 편중)
    xc = collections.defaultdict(collections.Counter)
    for g in goods.values():
        xc[g["cat"]][(g["vlm"] or {}).get("design") or "라벨 없음"] += g["points"]
    vdist["vlm_design_by_cat"] = {c: dict(points=sum(v.values()), labeled_pct=rnd(pct(sum(n for k, n in v.items() if k != "라벨 없음"), sum(v.values()))),
                                          design_pct_of_labeled={k: rnd(pct(n, sum(m for kk, m in v.items() if kk != "라벨 없음"))) for k, n in v.most_common() if k != "라벨 없음"})
                                  for c, v in xc.items()}
    top = sorted(goods.values(), key=lambda g: -g["points"])
    reviews = musinsa_reviews(conn, item, [g["goods"] for g in top[:120]])
    market_musinsa.table_range = table_range
    all_goods = [dict(id="mu:" + str(g["goods"]), src="무신사", name=g["name"], brand=g["brand"], img=g["img"], url=g["url"], price=g.get("price"),
                      normal=g.get("normal"), points=g.get("points"), best_rank=g.get("best_rank"), weeks=g.get("weeks"),
                      labels={k: v for k, v in (g.get("vlm") or {}).items() if v and str(v) not in ("nan", "TBA")}) for g in top]
    return dict(all_goods=all_goods, weeks=len(weeks), period=[weeks[0], weeks[-1]] if weeks else None, gf_values=dict(gfs), goods=len(goods),
                mlb_in_ranking=len(mlb_goods), mlb_share_pct=rnd(pct(sum(g["points"] for g in mlb_goods), P)) if mlb_goods else 0, brands=brand_rows[:25], top_goods=[{k: v for k, v in g.items()} for g in top[:40]],
                price_q={"p25": wq(.25), "p50": wq(.5), "p75": wq(.75)} if wp else None,
                category_share={k: rnd(pct(v, P)) for k, v in cat_share.most_common()},
                month_category_share={m: {k: rnd(pct(v, sum(c.values()))) for k, v in c.most_common(6)} for m, c in sorted(month_cat.items())},
                vlm_dist=vdist, reviews=reviews,
                excluded_not_item=dict(goods=len(dropped), points=sum(x["points"] for x in dropped),
                                       note="무신사 분류에는 있으나 사진 라벨·이름으로 다른 아이템(바람막이·쉘·패딩 등)인 상품 — 분석에서 뺌", rows=dropped))


def musinsa_reviews(conn, item, goods_ids):
    if not goods_ids:
        return None
    cur = conn.cursor()
    ids = ",".join(str(int(g)) for g in goods_ids)
    cur.execute(f"SELECT GOODS_NO, BRAND_NAME, REVIEWS FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT WHERE GOODS_NO IN ({ids})")
    themes = REVIEW_THEMES.get(item) or REVIEW_THEMES_COMMON
    stat = {t: {"n": 0, "grade": [], "low": [], "high": [], "goods": collections.Counter(), "ggr": collections.defaultdict(list)} for t in themes}
    total = 0
    seen = set()                                     # 컬러 옵션 상품끼리 같은 후기를 공유 → 후기 번호로 중복 제거
    for g, br, rv in cur.fetchall():
        try:
            arr = json.loads(rv) if isinstance(rv, str) else (rv or [])
        except Exception:  # noqa: BLE001
            continue
        for x in arr:
            txt = (x.get("content") or "").replace("\n", " ").strip()
            key = x.get("no") or txt[:60]
            if not txt or key in seen:
                continue
            seen.add(key)
            total += 1
            gr = x.get("grade")
            for t, kws in themes.items():
                if any(k in txt for k in kws):
                    s = stat[t]
                    s["n"] += 1
                    if gr is not None:
                        s["grade"].append(float(gr))
                    s["goods"][g] += 1
                    if gr is not None:
                        s["ggr"][g].append(float(gr))
                    snip = f"[{br}·{gr}점] {txt[:110]}"
                    (s["low"] if (gr or 5) <= 3 else s["high"]).append(snip)
    out = []
    for t, s in stat.items():
        out.append(dict(theme=t, mentions=s["n"], mention_pct=rnd(pct(s["n"], total)),
                        avg_grade=rnd(statistics.mean(s["grade"]), 2) if s["grade"] else None,
                        low_grade_n=len(s["low"]), low_samples=s["low"][:4], high_samples=s["high"][:3],
                        goods=[dict(id=f"mu:{g}", n=n, avg_grade=rnd(statistics.mean(s["ggr"][g]), 2) if s["ggr"][g] else None)
                               for g, n in s["goods"].most_common(4)]))   # 이 주제를 가장 많이 말한 상품(화면 카드용, R07)
    return dict(reviews=total, goods=len(goods_ids), themes=sorted(out, key=lambda x: -x["mentions"]))


# ═══ SNS(인스타) ════════════════════════════════════════════════
def sns_ig(conn, item):
    cur = conn.cursor()
    cur.execute("""SELECT i.POST_ID, i.PUBLISHED_DATE::string, i.USERNAME, i.DESIGN_TYPE_LABEL, i.IS_DESIGN_TREND_ELIGIBLE,
                          i.FIT, i.GARMENT_LENGTH, i.COLLAR_TYPE, i.NECKLINE, i.MATERIAL, i.COLOR, i.PATTERN, i.REGION_HINT,
                          i.MEDIA_URL, i.PERMALINK, p.ENGAGEMENT_TOTAL, p.LIKE_COUNT, p.ACCOUNT_FOLLOWERS
                   FROM FNF.ORG_MLB_AX.IG_TREND_ITEM i LEFT JOIN FNF.ORG_MLB_AX.IG_TREND_POST p ON p.POST_ID=i.POST_ID
                   WHERE i.ITEM_CODE IN """ + item_in(item)[0] + """ AND i.IS_RELEASED""", item_in(item)[1])
    rows = cur.fetchall()
    posts = {}
    for pid, d, u, dtl, elig, fit, ln, col, neck, mat, colr, pat, reg, media, link, eng, like, fol in rows:
        p = posts.setdefault(pid, dict(post=pid, date=d, user=u, design=set(), fit=set(), len=set(), collar=set(), neck=set(),
                                       mat=set(), color=set(), pattern=set(), region=reg, media=media, link=link,
                                       eng=f0(eng), like=f0(like), followers=f0(fol)))
        if elig and dtl:
            p["design"].add(dtl)
        for k, v in (("fit", fit), ("len", ln), ("collar", col), ("neck", neck), ("mat", mat), ("color", colr), ("pattern", pat)):
            if v:
                p[k].add(v)
    allp = list(posts.values())
    season = [p for p in allp if IG_SEASON_FROM <= p["date"][:10] <= IG_SEASON_TO]   # 판매 시즌 기간
    before = [p for p in allp if p["date"] < IG_SEASON_FROM]                         # 그 이전(비교용)

    def dist(ps, k, fn=None):
        c = collections.Counter()
        n = 0
        for p in ps:
            vals = {fn(v) if fn else v for v in p[k]} - {L.TBA}
            if vals:
                n += 1
                c.update(vals)
        return dict(labeled_posts=n, dist={k2: rnd(pct(v, n)) for k2, v in c.most_common(10)}) if n else None

    def eng_med(ps, k, fn=None):
        c = collections.defaultdict(list)
        for p in ps:
            for v in {fn(v) if fn else v for v in p[k]} - {L.TBA}:
                c[v].append(p["eng"])
        return {k2: rnd(statistics.median(v), 0) for k2, v in c.items() if len(v) >= 5}

    monthly = collections.defaultdict(collections.Counter)
    for p in allp:
        for dsg in p["design"] or {"(디자인 미분류)"}:
            monthly[p["date"][:7]][dsg] += 1
    res = dict(posts=len(allp), season_posts=len(season), before_posts=len(before), accounts=len({p["user"] for p in allp}),
               period=[min(p["date"] for p in allp), max(p["date"] for p in allp)] if allp else None,
               monthly_posts={m: dict(c) for m, c in sorted(monthly.items())},
               region=dict(collections.Counter(p["region"] or "미표기" for p in season)),
               season={}, before={}, eng_median_season={})
    for k, fn in (("design", None), ("fit", L.fit_ext), ("len", L.len_ext), ("collar", None), ("neck", None), ("mat", None), ("color", None), ("pattern", None)):
        res["season"][k] = dist(season, k, fn)
        res["before"][k] = dist(before, k, fn)
        res["eng_median_season"][k] = eng_med(season, k, fn)
    if item == "TR":
        res["season"]["tr_type"] = dist(season, "design", L.tr_type_ext)
        res["before"]["tr_type"] = dist(before, "design", L.tr_type_ext)
        res["season"]["tr_mat"] = dist(season, "mat", L.tr_mat_ext)
    top = sorted(season, key=lambda p: -p["eng"])[:12]
    res["all_posts"] = [dict(id="ig:" + str(p["post"]), src="인스타", name=f"@{p['user']} · {p['date']}", brand=p["user"], img=p["media"], url=p["link"],
                             eng=p["eng"], date=p["date"], followers=p.get("followers"), labels=dict(design=sorted(p["design"]), fit=sorted(p["fit"]), len=sorted(p["len"]),
                                                                      mat=sorted(p["mat"]), color=sorted(p["color"])))
                        for p in sorted(season, key=lambda q: -(q["eng"] or 0))]
    res["top_posts"] = [dict(date=p["date"], user=p["user"], eng=p["eng"], link=p["link"], media=p["media"],
                             design=sorted(p["design"]), fit=sorted(p["fit"]), len=sorted(p["len"]), mat=sorted(p["mat"]),
                             color=sorted(p["color"])) for p in top]
    return res


# ═══ 경쟁사 카탈로그 ════════════════════════════════════════════
def _krw(txt):
    s = str(txt or "")
    if "$" in s or "USD" in s.upper():
        m = re.search(r"\$\s?([\d,]+(?:\.\d+)?)", s) or re.search(r"([\d,]+(?:\.\d+)?)\s*USD", s, re.I)
        return (float(m.group(1).replace(",", "")) * 1400, "USD") if m else (None, None)
    m = re.search(r"([\d]{1,3}(?:[,.]\d{3})+|\d{5,})", s)
    return (float(re.sub(r"[,.]", "", m.group(1))), "KRW") if m else (None, None)


def competitors(conn, item):
    cur = conn.cursor()
    cur.execute("""SELECT PRODUCT_ID, BRAND, LIFESTYLE, PRODUCT_NAME, PRICE_TEXT, CATALOG_SEASON, IS_RELEASED, IMAGE_URL, MEDIA_URL,
                          PRODUCT_URL, DESIGN_TYPE_LABEL, COLOR, MATERIAL, FIT, GARMENT_LENGTH, COLLAR_TYPE, NECKLINE, PATTERN, GENDER_SCOPE
                   FROM FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT WHERE ITEM_CODE IN """ + item_in(item)[0] + """ AND IS_PHOTO_REVIEWED""", item_in(item)[1])
    prods = {}
    for r in cur.fetchall():
        pid = r[0]
        if pid in prods:
            continue
        price, cur_ = _krw(r[4])
        prods[pid] = dict(brand=r[1], lifestyle=r[2], name=r[3], price_krw=price, price_ccy=cur_, season=r[5], released=r[6],
                          img=r[8] or r[7], url=r[9], design=r[10], color=r[11], mat=r[12], fit=L.fit_ext(r[13]), len=L.len_ext(r[14]),
                          collar=r[15], neck=r[16], pattern=r[17], gender=r[18])
    P = list(prods.values())

    def dist(ps, k):
        c = collections.Counter(p[k] for p in ps if p[k] and p[k] != L.TBA)
        n = sum(c.values())
        return dict(n=n, dist={a: rnd(pct(b, n)) for a, b in c.most_common(8)}) if n else None
    brands = []
    for b, ps in sorted(collections.groupby(sorted(P, key=lambda p: p["brand"]), key=lambda p: p["brand"]) if False else
                        [(k, [p for p in P if p["brand"] == k]) for k in sorted({p["brand"] for p in P})], key=lambda x: -len(x[1])):
        prices = [p["price_krw"] for p in ps if p["price_krw"] and p["price_ccy"] == "KRW"]
        brands.append(dict(brand=b, lifestyle=ps[0]["lifestyle"], products=len(ps), season26=sum(1 for p in ps if (p["season"] or "") == FS.season_label(CY)),
                           median_krw=rnd(statistics.median(prices), -3) if prices else None,
                           design=dist(ps, "design"), color=dist(ps, "color"), mat=dist(ps, "mat"), fit=dist(ps, "fit"), len=dist(ps, "len"),
                           samples=[dict(name=p["name"], img=p["img"], url=p["url"], price=p["price_krw"], ccy=p["price_ccy"]) for p in ps[:4]]))
    by_ls = {}
    for ls in sorted({p["lifestyle"] for p in P if p["lifestyle"]}):
        ps = [p for p in P if p["lifestyle"] == ls]
        by_ls[ls] = dict(products=len(ps), brands=sorted({p["brand"] for p in ps}), fit=dist(ps, "fit"), len=dist(ps, "len"),
                         mat=dist(ps, "mat"), color=dist(ps, "color"), design=dist(ps, "design"))
    if item == "TR":
        for p in P:
            p["tr_type"] = L.tr_type_ext(p["design"])
            p["tr_mat"] = L.tr_mat_ext(p["mat"])

    def brand_equal(k):
        """브랜드마다 같은 무게(상품 많은 Moncler 등이 분포를 끌어가지 않게) — 브랜드별 분포의 평균."""
        per = []
        for b in {p["brand"] for p in P}:
            d = dist([p for p in P if p["brand"] == b], k)
            if d:
                per.append(d["dist"])
        if not per:
            return None
        keys = {kk for d in per for kk in d}
        return dict(n=len(per), dist={kk: rnd(sum(d.get(kk, 0) for d in per) / len(per)) for kk in sorted(keys, key=lambda x: -sum(d.get(x, 0) for d in per))})
    keys = ["fit", "len", "mat", "color", "design"] + (["tr_type", "tr_mat"] if item == "TR" else [])
    allx = {k: brand_equal(k) for k in keys}
    allx_raw = {k: dist(P, k) for k in keys}
    all_products = [dict(id="ct:" + str(pid), src="브랜드", name=p["name"], brand=p["brand"], img=p["img"], url=p["url"], price=p["price_krw"] if p["price_ccy"] == "KRW" else None,
                         lifestyle=p["lifestyle"], season=p["season"], labels={k: p[k] for k in ("design", "fit", "len", "mat", "color", "gender") if p.get(k) and p[k] != L.TBA})
                    for pid, p in prods.items()]
    return dict(all_products=all_products, products=len(P), brands=brands, by_lifestyle=by_ls, all=allx, all_product_weighted=allx_raw,
                note="브랜드 공식몰 카탈로그(사진 검수 완료분), 11/23~25 수집. 분포 'all'은 브랜드 동일 가중(브랜드별 분포 평균) — 상품 수 많은 브랜드 쏠림 방지")


# ═══ 방향(DNA·전략) ═════════════════════════════════════════════
def dna(conn, item):
    cur = conn.cursor()
    acc_kw = AS.sub_cfg(item).get("dna_kw") if (item not in DNA_KW and acc_grouped(item)) else None   # 12/6 2차: ACC 하위 카테고리별 낱말(acc_groups.json)
    kws = DNA_KW.get(item) or acc_kw or [item]
    acc_hit = lambda ln: any(re.search(rf"(^|[^A-Za-z]){re.escape(k)}([^A-Za-z]|$)", ln, re.I) if k.isascii() else k in ln for k in kws)
    acc_drop = re.compile(AS.sub_cfg(item)["dna_drop"]) if acc_kw and AS.sub_cfg(item).get("dna_drop") else None
    cond = " OR ".join(["SECTION_TEXT ILIKE %s"] * len(kws))
    cur.execute(f"""SELECT d.END_DT::string, d.SECTION_TITLE, d.DOMAIN_CODE, d.SECTION_TEXT, d.NOTE_ID, k.SOURCE_URL
                    FROM FNF.ORG_MLB_AX.MLB_DNA d LEFT JOIN FNF.ORG_MLB_AX.KEY_MEETING_NOTE k ON k.NOTE_ID=d.NOTE_ID
                    WHERE d.END_DT >= '2026-06-01' AND ({cond}) ORDER BY d.END_DT DESC""", [f"%{k}%" for k in kws])
    out = []
    for e, t, dom, txt, nid, src in cur.fetchall():
        # 이 아이템이 실제로 언급된 줄만 뽑는다(전체 문단은 길다)
        lines = [ln.strip("- ").strip() for ln in (txt or "").splitlines() if ln.strip()]
        hit = [ln for ln in lines if any(k in ln for k in kws)]
        if item == "TR":
            hit = [ln for ln in hit if re.search(r"(^|[^A-Z])TR([^A-Z]|$)|트레이닝|트랙|집업|져지", ln)]
        elif acc_kw:                                 # ACC: 영문 낱말은 따로 쓰인 것만(대소문자 무시), 다른 물건 낱말(라이너 재킷 등)이 있는 줄은 뺀다
            hit = [ln for ln in lines if acc_hit(ln) and not (acc_drop and acc_drop.search(ln))]
        elif item not in DNA_KW:                     # 전용 낱말이 없는 아이템: 코드가 낱말로 따로 쓰인 줄만(PANTS 속 'TS' 제외)
            hit = [ln for ln in hit if re.search(rf"(^|[^A-Za-z]){re.escape(item)}([^A-Za-z]|$)", ln)]
        if hit:
            out.append(dict(week_end=e, title=t, domain=dom, lines=hit[:6], note_id=nid, source=src))
    return out


def strategy(item):
    """기획 시즌 전략서(strategy/ny_direction_<기획시즌>.json). 파일이 없으면 None — 한계에 적는다."""
    f = CAT / f"strategy/ny_direction_{PLAN}.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    for g in d["groups"].values():
        if any(c in g.get("items", []) for c in CODES.get(item, [item])):
            return {**g, "meta": d["meta"]}
    return None


# ═══ 공통 기준 비교(라벨 갭) ═════════════════════════════════════
# 사람이 직접 써 둔 메모(그 시즌 조합일 때만 그대로 쓴다). 그 밖에는 숫자를 계산해 넣는다.
LEN_NOTE_FIXED = {("TR", "26F", "27F"): "TR RAW 기장은 26F 44%·27F 84%가 미입력(0/TBA) → 참고만"}


def common_axes(item, styles, ny, mkt, ig, comp, axis_tbl=None):
    cy = [s for s in styles.values() if s["sesn"] == CY and s["reg"]["TTL"].get("stor", 0) > 0]

    def mlb_dist(rows, fn, weight=None):
        c = collections.Counter()
        for s in rows:
            v = fn(s)
            if v != L.TBA:
                c[v] += weight(s) if weight else 1
        n = sum(c.values())
        return {k: rnd(pct(v, n)) for k, v in c.items()} if n else {}
    sale_w = lambda s: s["reg"]["TTL"].get("sale", 0)
    la = next((a for a in (axis_tbl or []) if a["key"] == "LENGTH_NM"), None)
    len_note = LEN_NOTE_FIXED.get((item, CY, NY)) or (
        f"{disp(item)} RAW 기장 미입력(0/TBA): {CY} {la['tba_cy_pct']}% · {NY_LBL} {la['tba_ny_pct']}%"
        + (" → 참고만" if max(la["tba_cy_pct"], la["tba_ny_pct"]) >= 30 else "") if la else "RAW 기장 기준")
    axes = []

    def add(name, buckets, f_raw, mk=None, igk=None, cpk=None, note=None):
        cy_sale = mlb_dist(cy, f_raw, sale_w)
        cy_models = mlb_dist(cy, f_raw)
        ny_models = mlb_dist(ny, f_raw)
        st = {}
        for b in buckets:
            rows = [s for s in cy if f_raw(s) == b]
            stor = sum(s["reg"]["TTL"].get("stor", 0) for s in rows)
            st[b] = rnd(pct(sum(s["reg"]["TTL"].get("sale", 0) for s in rows), stor)) if stor else None
        axes.append(dict(axis=name, buckets=buckets, mlb_26f_sale=cy_sale, mlb_26f_models=cy_models, mlb_26f_st=st,
                         mlb_27f_models=ny_models, musinsa=mk, instagram=igk, competitors=cpk, note=note))
    fit_ig = (ig["season"].get("fit") or {}).get("dist")
    len_ig = (ig["season"].get("len") or {}).get("dist")
    add("핏", L.FIT_B, lambda s: L.fit_raw(s.get("FIT_INFO1")),
        mk=(mkt["vlm_dist"].get("fit") or {}).get("dist"), igk=fit_ig, cpk=(comp["all"].get("fit") or {}).get("dist"),
        note="외부 라벨은 relaxed(여유)와 oversized를 잘 구분하지 못해 세미오버 이상을 한 묶음으로 비교")
    if item == "DJ":
        add("기장", L.LEN_B, lambda s: L.len_raw(s.get("LENGTH_NM")),
            mk=(mkt["vlm_dist"].get("length2_nm") or {}).get("dist"), igk=len_ig, cpk=(comp["all"].get("len") or {}).get("dist"),
            note="사내 Short(엉덩이 위) = 외부 hip_length로 대응. 무신사는 상위 상품 VLM 라벨(라벨 있는 상품만)")
    elif item == "TR":
        add("넥 타입(후드 여부)", ["후드 집업", "비후드(트랙·스탠드넥)"], lambda s: L.tr_type_raw(s.get("NECK_TYPE")),
            mk=None, igk=(ig["season"].get("tr_type") or {}).get("dist"), cpk=(comp["all"].get("tr_type") or {}).get("dist"),
            note="외부는 디자인 타입(Hood Zip-up / track jacket)으로 나눔")
        mat_b = ["벨벳·벨루어", "기모·플리스", "니트 라이크", "립", "저지(더블니트·테리 포함)", "우븐·나일론(트랙)"]
        add("소재", mat_b, lambda s: L.tr_mat_raw_bucket(L.texture_tr(s.get("SLOT2_NM"), s.get("WEAVE"))),
            mk=None, igk=(ig["season"].get("tr_mat") or {}).get("dist"), cpk=(comp["all"].get("tr_mat") or {}).get("dist"),
            note="외부 jersey는 더블니트·테리를 구분하지 못함 → 한 묶음")
        add("기장", L.LEN_B, lambda s: L.len_raw(s.get("LENGTH_NM")), mk=(mkt["vlm_dist"].get("length2_nm") or {}).get("dist"),
            igk=len_ig, cpk=(comp["all"].get("len") or {}).get("dist"), note=len_note)
    else:
        add("기장", L.LEN_B, lambda s: L.len_raw(s.get("LENGTH_NM")), mk=(mkt["vlm_dist"].get("length2_nm") or {}).get("dist"),
            igk=len_ig, cpk=(comp["all"].get("len") or {}).get("dist"), note=len_note)
    return axes


# ═══ 마크다운 요약(에이전트 입력) ════════════════════════════════
def md_table(rows, cols):
    head = "| " + " | ".join(c[1] for c in cols) + " |\n|" + "---|" * len(cols) + "\n"
    body = ""
    for r in rows:
        vals = []
        for k, _ in cols:
            v = r.get(k) if isinstance(r, dict) else None
            vals.append("" if v is None else (f"{v:,.0f}" if isinstance(v, (int, float)) and abs(v) >= 1000 else str(v)))
        body += "| " + " | ".join(vals) + " |\n"
    return head + body


def _ig_labels(p):
    """인스타 기간 이름: (시즌 기간, 그 이전, 표 머리용 짧은 이름)"""
    ss = p["meta"]["seasons"]
    a, b = ss["windows"]["instagram"]
    per = (p.get("sns") or {}).get("period")
    if b >= p["meta"]["built_at"][:10]:              # 기간이 아직 안 끝남 → 'n월 이후'
        season, short = f"{int(a[5:7])}월 이후", f"{int(a[5:7])}월~"
    else:
        season, short = f"{a}~{b}", f"{int(a[5:7])}~{int(b[5:7])}월"
    if per and per[0][:4] == a[:4] and int(a[5:7]) > 1:
        m0, m1 = int(per[0][5:7]), int(a[5:7]) - 1
        before = f"{m0}~{m1}월" if m0 < m1 else f"{m1}월"
    else:
        before = f"{a} 이전"
    return season, before, short


def write_md(p):
    it = p["meta"]["item"]
    ss = p["meta"]["seasons"]
    cy, ly, plan, nyl = ss["sales"], ss["ly"], ss["plan"], ss["base_label"]
    fx = p["meta"]["fx"]
    ig_season, ig_before, ig_short = _ig_labels(p)
    o = [f"# 자료 묶음 — {it} {p['meta']['item_name']}"]
    if ss["sales_closed"]:
        o.append(f"- 판매 기준주: {p['meta']['sales_week']} ({cy} 마감 시즌 — 마감 주 누적) · {ly}도 마감 주({ss['ly_week']}) 기준이라 '같은 주'와 '마감' 값이 같다")
    else:
        o.append(f"- 판매 기준주: {p['meta']['sales_week']} ({cy} 진행 중, 시즌 마감 {p['meta']['cy_season_end']}) · {ly}는 같은 주차와 마감({ss['ly_close'][5:]}) 두 기준")
    o.append(f"- 판매율 = 누적 판매 ÷ 누적 입고(수량). TTL = KOR+CHN+SEA 수량 합, 금액은 CHN×{fx['cy']}({cy})/{fx['ly']}({ly})")
    if ss["plan_has_raw"]:
        o.append(f"- {nyl}는 RAW 기획 스타일 수(모델 수) 기준 구성비(발주 미확정). 숫자는 이 파일에 있는 것만 인용한다.")
    else:
        o.append(f"- 기획 시즌: {plan} — RAW가 아직 없다 → 출발점(기준 구성) = 가장 최근 구성인 **{nyl}**"
                 + ("(RAW 스타일 수 기준)" if ss["base_kind"] == "RAW" else "(판매 시즌에 실제 입고된 스타일)")
                 + f". 아래 표의 '{nyl}' 열이 그 기준 구성이다. 숫자는 이 파일에 있는 것만 인용한다.")
        o.append(f"- {ss['note']}")
    o.append("")
    o.append("## 1. 현재 판매 요약 (지역별)")
    rows = []
    for reg, v in p["internal"]["summary"].items():
        rows.append(dict(reg=reg, styles=v["cy"]["styles"], stor=v["cy"]["stor"], sale=v["cy"]["sale"], st=v["cy"]["st"],
                         ly_st=v["ly_same_week"]["st"], yoy=v["sale_yoy_same_week_pct"], amt=v["cy"]["amt_mkrw"],
                         amt_yoy=v["amt_yoy_same_week_pct"], ly_cl_st=v["ly_close"]["st"]))
    o.append(md_table(rows, [("reg", "지역"), ("styles", f"{cy} 스타일"), ("stor", "입고"), ("sale", "판매"), ("st", "판매율%"),
                             ("ly_st", f"{ly} 같은주 판매율%"), ("yoy", "판매량 YoY%"), ("amt", "판매액(백만원)"), ("amt_yoy", "판매액 YoY%"),
                             ("ly_cl_st", f"{ly} 마감 판매율%")]))
    a = p["internal"]["avg"]
    o.append(f"{cy} 평균 판매율 TTL {a['cy_st_avg']}% · KOR {a['kor_st_avg']}% · CHN {a['chn_st_avg']}% / {ly} 마감 {a['ly_cl_st_avg']}%\n")
    o.append(f"## 2. 라벨 축별: {cy} 판매 × {nyl} 구성 (지수 = 그 값의 판매율 ÷ 평균, 갈림 정도 = 이 기준으로 판매율이 얼마나 갈리나 0~1, 순서 정하는 용도 — 화면 문장에 쓰지 말 것)")
    for ax in p["internal"]["axes"]:
        o.append(f"### {ax['name']} ({ax['key']}) — 갈림 정도 {ax['eta2_cy']} · RAW 미입력 {cy} {ax['tba_cy_pct']}% / {nyl} {ax['tba_ny_pct']}%"
                 + ("" if ax["usable"] else " ⚠ 미입력 많아 판단 제한"))
        cols = [("value", "값"), ("cy_n", f"{cy} n"), ("cy_style_pct", f"{cy} 모델%"), ("cy_sale_pct", f"{cy} 판매%"), ("cy_st", "판매율%"),
                ("cy_idx", "지수"), ("kor_idx", "KOR지수"), ("chn_idx", "CHN지수"), ("ly_sw_st", f"{ly}같은주%"), ("ly_sw_idx", f"{ly}같은주지수"),
                ("ly_cl_st", f"{ly}마감%"), ("ly_cl_idx", f"{ly}마감지수"), ("ny_n", f"{nyl} n"),
                ("ny_style_pct", f"{nyl} 모델%"), ("d_ny_cy_pp", f"{nyl}-{cy} pp"), ("signal", "판정")]
        if ax["key"] == "lifestyle":
            cols[-1:-1] = [("strategy_to", "전략 목표%"), ("ny_vs_strategy_pp", f"{nyl}-목표 pp")]
        o.append(md_table(ax["rows"], cols))
    import scale as SC
    o.append(SC.md_section(p))
    import label_cuts as LC
    o.append(LC.md_section(p))
    o.append("## 3. 컬러 계열 (KOR, 색상코드 추정 매핑)")
    o.append(md_table(p["internal"]["color"], [("value", "계열"), ("sale_pct", "판매%"), ("stor_pct", "입고%"), ("st", "판매율%"), ("idx", "지수")]))
    sl = p["internal"]["styles"]
    for k, title in (("top_st", f"판매율 상위(입고 {sl['min_stor_for_rank']}↑)"), ("bottom_st", "판매율 하위"), ("best_qty", "판매량 상위")):
        o.append(f"## 4. 스타일 — {title}")
        rows = [dict(s, **{"lbl": " / ".join(f"{v}" for c, v in s["labels"].items() if c in ("lifestyle", "FIT_INFO1", "LENGTH_NM", "NECK_TYPE", "PRDT_WEIGHT", "DOWN_NM", "GU", "SLOT2_NM", "gender"))}) for s in sl[k]]
        o.append(md_table(rows, [("part_cd", "품번"), ("prdt_nm", "상품명"), ("tag_price", "정가"), ("stor", "입고"), ("sale", "판매"), ("st", "판매율%"),
                                 ("kor_st", "KOR%"), ("chn_st", "CHN%"), ("chn_sale_share", "CHN판매비중%"), ("lbl", "라벨")]))
    o.append(f"## 5. {nyl} RAW 기획 스타일 (유사 스타일 성과 연결)" if ss["base_kind"] == "RAW"
             else f"## 5. {nyl} 스타일 = 기준 구성 (RAW 없음 → 판매 시즌에 실제 입고된 스타일)")
    rows = []
    for s in sl["ny_all"]:
        ref = s.get("similar_ref") or {}
        rows.append(dict(part_cd=s["part_cd"], prdt_nm=s["prdt_nm"], tag_price=s["tag_price"],
                         lbl=" / ".join(v for c, v in s["labels"].items() if c in ("lifestyle", "FIT_INFO1", "LENGTH_NM", "NECK_TYPE", "PRDT_WEIGHT", "DOWN_NM", "SLOT2_NM", "gender")),
                         sim=f"{ref.get('part_cd')}({ref.get('sesn')}) 판매율 {ref.get('st')}%" if ref else (s.get("similar") or "")))
    o.append(md_table(rows, [("part_cd", "품번"), ("prdt_nm", "상품명"), ("tag_price", "정가"), ("lbl", "라벨"), ("sim", "유사 스타일 성과")]))
    v = p.get("voc_chn")
    if v:
        o.append(f"## 6. 중국 VOC ({v['rows']}건, {v['styles']}스타일, {v['period'][0]}~{v['period'][1]}) — 원문 중국어")
        o.append(md_table(v["dimensions"], [("dimension", "항목"), ("n", "건수"), ("good", "칭찬"), ("bad", "불만"), ("bad_rate", "불만율%"), ("avg_score", "평균점수")]))
        for d in v["dimensions"][:10]:
            if d["top_bad"]:
                o.append(f"- {d['dimension']} 불만 상위: " + " · ".join(f"{t}({n})" for t, n in d["top_bad"][:6]))
        for col, rows in v["by_label"].items():
            o.append(f"- 라벨별 불만율 {col}: " + ", ".join(f"{r['value']} {r['bad_rate']}%(n{r['n']})" for r in rows))
        o.append("- 불만율 높은 스타일: " + ", ".join(f"{w['part_cd']} {w['prdt_nm']} {w['bad_rate']}%(n{w['n']})" for w in v["worst_styles"]))
        o.append("")
    m = p["market"]["musinsa"]
    o.append(f"## 7. 무신사 랭킹 (주간 TOP20, {m['period']}, {m['weeks']}주, 상품 {m['goods']}개, 점수=21-순위 합) — " + (f"MLB 상품 {m['mlb_in_ranking']}개 진입(점수 점유 {m.get('mlb_share_pct')}%)" if m.get("mlb_in_ranking") else "MLB 상품 랭킹 진입 0건"))
    o.append(md_table(m["brands"][:15], [("brand", "브랜드"), ("share_pct", "점수 점유%"), ("goods", "상품 수"), ("best_rank", "최고 순위"), ("median_price", "중위 판매가")]))
    o.append(f"- 가격(점수 가중) 25%/50%/75%: {m['price_q']}")
    o.append(f"- 세부 카테고리 점유: {m['category_share']}")
    o.append(f"- 월별 세부 카테고리 점유: {m['month_category_share']}")
    o.append(f"- 상위 상품 VLM 라벨 분포(점수 가중): {m['vlm_dist']}")
    o.append(md_table(m["top_goods"][:20], [("brand", "브랜드"), ("name", "상품"), ("price", "판매가"), ("normal", "정가"), ("best_rank", "최고순위"),
                                            ("weeks", "진입 주"), ("share_pct", "점유%"), ("reviews", "후기 수"), ("cat", "세부 카테고리")]))
    if m.get("reviews"):
        o.append(f"### 무신사 후기 주제 (상위 {m['reviews']['goods']}개 상품 후기 {m['reviews']['reviews']}건 — 경쟁 상품 고객 목소리)")
        o.append(md_table(m["reviews"]["themes"], [("theme", "주제"), ("mentions", "언급"), ("mention_pct", "비율%"), ("avg_grade", "평균 평점"), ("low_grade_n", "3점 이하")]))
        for t in m["reviews"]["themes"][:8]:
            if t["low_samples"]:
                o.append(f"- {t['theme']} 낮은 평점 예: " + " / ".join(t["low_samples"][:2]))
    g = p["sns"]
    o.append(f"## 8. 인스타 트렌드 ({g['period']}, 게시물 {g['posts']} · {ig_season} {g['season_posts']} · 계정 {g['accounts']})")
    o.append(f"- 월별 게시물(디자인 타입): {g['monthly_posts']}")
    for k in g["season"]:
        o.append(f"- {k} {ig_season}: {g['season'][k]} | {ig_before}: {g['before'].get(k)}")
    o.append(f"- 반응 중앙값({ig_season}, 값별): {g['eng_median_season']}")
    c = p["market"]["competitors"]
    o.append(f"## 9. 경쟁사 카탈로그 ({c['products']}개 상품) — {c['note']}")
    o.append(md_table(c["brands"], [("brand", "브랜드"), ("lifestyle", "라이프스타일"), ("products", "상품"), ("season26", FS.season_label(cy)), ("median_krw", "중위가(원)")]))
    for b in c["brands"][:12]:
        o.append(f"- {b['brand']}: 디자인 {b['design'] and b['design']['dist']} · 핏 {b['fit'] and b['fit']['dist']} · 기장 {b['len'] and b['len']['dist']} · 소재 {b['mat'] and b['mat']['dist']} · 컬러 {b['color'] and b['color']['dist']}")
    o.append(f"- 라이프스타일별: " + json.dumps({k: {kk: (vv['dist'] if isinstance(vv, dict) and 'dist' in vv else vv) for kk, vv in v.items() if kk != 'brands'} for k, v in c["by_lifestyle"].items()}, ensure_ascii=False))
    o.append("## 10. 공통 기준 비교 (같은 버킷, %)")
    for ax in p["common_axes"]:
        o.append(f"### {ax['axis']} — {ax['note']}")
        rows = []
        for b in ax["buckets"]:
            rows.append(dict(b=b, a=ax["mlb_26f_sale"].get(b), m=ax["mlb_26f_models"].get(b), st=ax["mlb_26f_st"].get(b), n=ax["mlb_27f_models"].get(b),
                             mk=(ax["musinsa"] or {}).get(b), ig=(ax["instagram"] or {}).get(b), cp=(ax["competitors"] or {}).get(b)))
        o.append(md_table(rows, [("b", "버킷"), ("a", f"MLB {cy} 판매%"), ("m", f"{cy} 모델%"), ("st", f"{cy} 판매율%"), ("n", f"{nyl} 모델%"), ("mk", "무신사%"), ("ig", f"인스타({ig_short})%"), ("cp", "경쟁사%")]))
    s = p["strategy"]
    if s:
        o.append(f"## 11. {s['meta'].get('label') or plan} 카테고리 전략서 ({s['meta']['source']})")
        o.append(f"- 규모 {s['size']} ({s['size_sub']}) · 핵심: {s['thesis']}")
        o.append(f"- 라이프스타일 구성 목표 from {s['mix']['from']} → to {s['mix']['to']}")
        for b in s["bullets"]:
            o.append(f"- {re.sub('<[^>]+>', '', b)}")
        o.append(f"- 회의 코멘트({s['say_when']}): {s['say']}")
        for t in s.get("todo", []):
            o.append(f"- 할 일: {t}")
    o.append("## 12. MLB DNA · 회의 원문 (이 아이템 언급 줄, 최신순)")
    for d in p["dna"][:30]:
        o.append(f"- [{d['week_end']}] {d['title']} ({d['domain']}): " + " / ".join(d["lines"]))
    cw = p.get("china_weekly")
    if cw:
        o.append(f"\n## 12-I. 중국 지사 주간 리포트 (china_weekly) — {cw['source']} · {cw['week']} · **중국 시장 판단의 1순위 자료(기사보다 앞)**")
        mm, mw = cw.get("market_cat_month") or {}, cw.get("mlb_cat_month") or {}
        o.append(f"- 티몰 FW 신상 시장 이 카테고리(최근 4주): 매출 {mm.get('sales')} 위안, 작년 대비 {mm.get('yoy')}% / MLB {mw.get('sales')} 위안, 작년 대비 {mw.get('yoy')}% · 최근 1주: 시장 {(cw.get('market_cat_week') or {}).get('yoy')}% · MLB {(cw.get('mlb_cat_week') or {}).get('yoy')}%")
        for seg, rows in (cw.get("brand_rank_month") or {}).items():
            o.append(f"### 티몰 브랜드 순위 — {seg} (최근 4주)")
            o.append(md_table(rows[:15], [("rank", "순위"), ("name", "브랜드"), ("last_rank", "작년 순위"), ("share_pct", "점유%"), ("yoy", "작년比%")]))
        o.append("### 티몰 경쟁사 상위 상품 (cites 에 cn: id 로 인용)")
        for b in cw.get("comp_top5") or []:
            o.append(f"- **{b['brand']}** (주간 {b['units']}장): " + " / ".join(f"{x['id']} {x['name'][:30]} {x['price_cny']}위안 {x['qty']}장 [{', '.join(x.get('tags') or [])}]" for x in b["products"]))
        o.append("### 중국 시장 인사이트(지사)")
        for x in cw.get("insights") or []:
            o.append(f"- {x['title']}: {x['body'][:400]}")
        v = cw.get("voc")
        if v:
            o.append(f"### MLB 상품 VOC (지사 매장 조사) — 응답 {v.get('n_resp')}건 · 스타일 {v.get('n_styles')}개 · 매장 {v.get('n_shops')}곳 · {v.get('fetched')}")
            o.append("```json\n" + json.dumps({k: v.get(k) for k in ("cat_overall", "cat_low", "overview")}, ensure_ascii=False)[:6000] + "\n```")
        for v2 in cw.get("voc_extra") or []:
            o.append(f"### MLB 상품 VOC — {v2.get('kind')} (지사 매장 조사) — 응답 {v2.get('n_resp')}건 · 스타일 {v2.get('n_styles')}개 · 매장 {v2.get('n_shops')}곳")
            o.append("```json\n" + json.dumps({k: v2.get(k) for k in ("cat_overall", "cat_low", "overview")}, ensure_ascii=False)[:6000] + "\n```")
    mi = p.get("market_items") or {}
    if mi:
        cnt = collections.Counter(v["src"] for v in mi.values())
        o.append(f"\n## 12-H. 시장 상품 목록 (market_items) — 무신사 {cnt.get('무신사', 0)} · 브랜드 크롤링 {cnt.get('브랜드', 0)} · 인스타 {cnt.get('인스타', 0)}")
        o.append("- 문장에서 시장·경쟁사·SNS 상품을 말할 때 `cites`에 이 id를 단다(화면에 사진·이름·링크 카드로 나온다). 찾기: `python -X utf8 scripts/find_market.py <ITEM> --q 경량 --price-max 200000 --src 무신사`")
        for src in ("무신사", "브랜드", "인스타"):
            xs = [v for v in mi.values() if v["src"] == src][:25]
            o.append(md_table([{"id": v["id"], "브랜드": v.get("brand"), "이름": (v.get("name") or "")[:40], "가격": v.get("price"),
                                "라벨": " · ".join(f"{k}:{'/'.join(x) if isinstance(x, list) else x}" for k, x in (v.get("labels") or {}).items() if x)[:90]} for v in xs],
                              [(k, k) for k in ["id", "브랜드", "이름", "가격", "라벨"]]))
    bd = p.get("brand_dna")
    if bd:
        o.append(f"\n## 0. MLB 브랜드 DNA 큰 방향성 (brand_dna/Dnn) — {bd['source']}\n**분석의 기준선이다. 헤드라인·방향·전략이 이 방향의 어느 축을 이 아이템에서 어떻게 구현하는지(또는 판매 숫자가 어디서 어긋나는지) 밝힌다.**")
        for c in bd["sections"]:
            o.append(f"### [{c['key']}] {c['name']}\n{c['text']}")
    cd = p["internal"].get("change_decomp")
    if cd:
        o.append(f"\n## 12-E. 판매량 변화 분해 (internal.change_decomp) — {cd['rule']}")
        for rg, nm in (("TTL", "전체"), ("KOR", "한국"), ("CHN", "중국")):
            t = cd["total"][rg]
            o.append(f"- {nm}: 판매 {t['ly_sale']:.0f} → {t['cy_sale']:.0f}장(변화 {t['diff']:+.0f}) = 입고 효과 {t['stor_effect']:+.0f} + 판매율 효과 {t['rate_effect']:+.0f} · 입고 {t['ly_stor']:.0f}→{t['cy_stor']:.0f} · 판매율 {t['ly_st']}→{t['cy_st']}% · 최근 한 주 {t['ly_wk']:.0f}→{t['cy_wk']:.0f}장({t['wk_vs_ly']}%)")
        for ax in cd["axes"]:
            o.append(f"### {ax['name']} ({ax['key']})")
            o.append(md_table([{"값": r["value"], "올해스타일": r["cy_n"], "작년스타일": r["ly_n"],
                                 **{f"{nm}변화": r[rg]["diff"] for rg, nm in (("TTL", "전체"), ("KOR", "한국"), ("CHN", "중국"))},
                                 "전체변화중비중%": r["TTL"]["diff_share"], "입고효과": r["TTL"]["stor_effect"], "판매율효과": r["TTL"]["rate_effect"],
                                 "판매율작년→올해": f"{r['TTL']['ly_st']}→{r['TTL']['cy_st']}", "한국판매율": f"{r['KOR']['ly_st']}→{r['KOR']['cy_st']}",
                                 "중국판매율": f"{r['CHN']['ly_st']}→{r['CHN']['cy_st']}", "최근한주작년→올해": f"{r['TTL']['ly_wk']:.0f}→{r['TTL']['cy_wk']:.0f}",
                                 "누적판매비중%": r["TTL"]["sale_share"], "이번주판매비중%": r["TTL"]["wk_share"]} for r in ax["rows"]],
                               [(k, k) for k in ["값", "올해스타일", "작년스타일", "전체변화", "한국변화", "중국변화", "전체변화중비중%", "입고효과", "판매율효과",
                                                 "판매율작년→올해", "한국판매율", "중국판매율", "최근한주작년→올해", "누적판매비중%", "이번주판매비중%"]]))
    rw = p["internal"].get("recent_weeks")
    if rw:
        o.append(f"\n## 12-F. 최근 3주 흐름 (internal.recent_weeks) — {rw['rule']}")
        for ax in rw["axes"]:
            o.append(f"### {ax['name']} ({ax['key']})")
            o.append(md_table([{"값": r["value"], "스타일": r["n"], "2주전": r["TTL"]["wk2"], "1주전": r["TTL"]["wk1"], "이번주": r["TTL"]["wk"],
                                 "이번주비중%": r["TTL"]["share_now"], "2주전비중%": r["TTL"]["share_2wk_ago"],
                                 "한국3주": f"{r['KOR']['wk2']}→{r['KOR']['wk1']}→{r['KOR']['wk']}", "중국3주": f"{r['CHN']['wk2']}→{r['CHN']['wk1']}→{r['CHN']['wk']}"} for r in ax["rows"]],
                               [(k, k) for k in ["값", "스타일", "2주전", "1주전", "이번주", "이번주비중%", "2주전비중%", "한국3주", "중국3주"]]))
    sc = p.get("style_cards") or {}
    if sc.get("cards"):
        o.append(f"\n## 12-G. 스타일 카드 (style_cards) — 주간 대시보드 Style Description {sc['source']['file']} · 출시일·혼용률·컬러×지역 발주/입고/판매/재고/최근 3주 · {len(sc['cards'])}개")
        o.append(md_table([{"품번": k, "이름": v["name"], "출시(한국)": v.get("launch_kor"), "출시(중국)": v.get("launch_chn"), "정가": v.get("tag_kr"), "협력사": v.get("vendor")}
                           for k, v in sc["cards"].items()], [(k, k) for k in ["품번", "이름", "출시(한국)", "출시(중국)", "정가", "협력사"]]))
    rc = p["internal"].get("region_compare")
    if rc:
        o.append(f"\n## 12-B. 한국·중국 대조 — 라벨 값별 (internal.region_compare)\n- {rc['rule']} · 한국 평균 {rc['kor_avg']}% · 중국 평균 {rc['chn_avg']}%")
        o.append(md_table([dict(칸=x["quad"], 축=x["axis_name"], 값=x["value"], 한국판매율=x["kor_st"], 한국배=x["kor_idx"], 한국스타일=x["kor_n"],
                                 중국판매율=x["chn_st"], 중국배=x["chn_idx"], 중국스타일=x["chn_n"], 한국작년같은주=x["kor_ly_sw_st"],
                                 중국작년같은주=x["chn_ly_sw_st"], 기준구성모델=x["ny_n"], 표본적음="예" if x["small_sample"] else "")
                            for x in rc["rows"]], [(k, k) for k in ["칸", "축", "값", "한국판매율", "한국배", "한국스타일", "중국판매율", "중국배", "중국스타일", "한국작년같은주", "중국작년같은주", "기준구성모델", "표본적음"]]))
    br = p["internal"].get("brand_region")
    if br and br.get("this"):
        b, t = br["brand"], br["this"]
        o.append(f"\n## 12-C. MLB 전체 아이템 기준값 (internal.brand_region) — {br['note']}")
        o.append(f"- 이 아이템 중국 비중 {t['chn_share']}% · 의류 {br['n_items']}개 아이템 중 {br['chn_share_rank']}위 · 아이템 중간값 {br['chn_share_median']}% · MLB 의류 전체 {b['chn_share']}%")
        o.append(f"- 작년 같은 주 대비 판매량: 이 아이템 한국 {t['kor_sale_vs_ly']}% · 중국 {t['chn_sale_vs_ly']}% / MLB 의류 전체 한국 {b['kor_sale_vs_ly']}% · 중국 {b['chn_sale_vs_ly']}%")
        o.append("- **중국 비중이 높다는 말은 아이템 중간값보다 뚜렷이 높을 때만 쓴다.** 한국·중국 성장은 MLB 전체와 비교해 이 아이템이 더 좋은지·나쁜지로 쓴다.")
        o.append(md_table(br["items"][:20], [("item", "아이템"), ("sale", "판매량"), ("chn_share", "중국 비중%"), ("kor_st", "한국 판매율%"), ("chn_st", "중국 판매율%"), ("kor_sale_vs_ly", "한국 작년比%"), ("chn_sale_vs_ly", "중국 작년比%")]))
    rt = p["internal"].get("region_top")
    if rt:
        o.append("\n## 12-D. 지역별 판매 수량 상위 스타일 (internal.region_top)")
        for reg, nm in (("KOR", "한국"), ("CHN", "중국")):
            o.append(f"- {nm}: " + " · ".join(f"{x['prdt_nm']}({x['part_cd']}) {x['sale']:.0f}장 판매율 {x['st']}%" for x in rt.get(reg, [])))
    o.append("\n## 13. 데이터 한계\n" + "\n".join(f"- {n}" for n in p["meta"]["limits"]))
    return "\n".join(o)


# ═══ main ═══════════════════════════════════════════════════════
def disp(item):
    """12/7 화면 글자용 이름: ACC = DB_PRDT TYPE1(세 글자 코드 금지), 의류 = 한국어 이름"""
    try:
        import build_site as _bs
        t = _bs.ACC_TYPE1.get(out_stem(item)) or _bs.ACC_TYPE1.get(item)
        if t:
            return t
        return _bs.ITEMS.get(item) or ITEM_NAME.get(item) or item
    except Exception:
        return ITEM_NAME.get(item) or item


def item_name(conn, item):
    """아이템 이름. 표(ITEM_NAME)에 없으면 상품 마스터의 이름을 쓴다."""
    if acc_grouped(item):                            # ACC 페이지 이름 = acc_groups.json pages[].title_ko(묶음 페이지는 절 이름까지)
        pg = AS.page_cfg(out_stem(item))
        if pg:
            return f"{re.sub(r' (S/S|F/W)(?= |$)', '', pg['title_ko'])} ({pg['title_en']})"
    if item in ITEM_NAME:
        return ITEM_NAME[item]
    cur = conn.cursor()
    cur.execute("""SELECT ITEM_NM, COUNT(DISTINCT PART_CD) FROM FNF.PRCS.DB_PRDT WHERE BRD_CD='M' AND ITEM=%s AND SESN=%s
                   AND ITEM_NM IS NOT NULL GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 1""", (item, CY))
    nm = (cur.fetchone() or [None])[0]               # 그 아이템에서 스타일이 가장 많은 이름
    return f"{nm} ({item})" if nm else item


def _weeks_between(a, b):
    return max(0, (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days // 7 + 1)


def build_limits(item, info, ny, st, mkt, ig, comp):
    """데이터 한계 문구. 기본 시즌에서 모든 자료가 정상일 때는 예전과 같은 10줄이 나온다."""
    today = dt.date.today().isoformat()
    no_price = bool(ny) and not any(d.get("tag_price") for d in ny)
    price_note = f" ({disp(item)} {NY} 정가 미입력)" if no_price else ""
    lim = []
    if info["closed"]:
        lim.append(f"{CY}는 마감 시즌 — 판매율은 마감 주({source()['wk']}) 누적 기준. {LY}도 마감 주({info['ly_wk']}) 기준이라 "
                   "'같은 주' 값과 '마감' 값이 같다(시즌 진행 보정 불필요)")
    else:
        lim.append(f"{CY}는 시즌 진행 중(기준주 이후 판매가 남음) — 판매율은 {LY} 같은 주차와 비교해야 공정")
    if info["plan_has_raw"]:
        lim.append(f"{NY}는 RAW 입력 진행 중 — 스타일 수(모델 수) 기준, 발주량은 미확정" + price_note)
    elif info["base_kind"] == "RAW":
        lim.append(f"기획 시즌 {PLAN}: 기획 원장(RAW)에 {disp(item)} 스타일이 아직 없음 → 가장 최근 구성인 {NY} RAW {len(ny)}스타일을 "
                   f"기준 구성으로 사용. {PLAN} 기획 자체의 숫자는 없음" + price_note)
    else:
        lim.append(f"기획 시즌 {PLAN}: RAW에 {disp(item)} 스타일이 없고 앞 시즌 RAW도 쓰지 않음(없거나 --base 로 판매 시즌 지정) → {CY}에 실제 입고된 {len(ny)}스타일을 기준 구성으로 사용"
                   f"(기준 구성 = {CY} 실적, 판매 시즌과 구성이 같아 변화 값은 0)")
    if mkt.get("mlb_in_ranking"):
        lim.append(f"MLB 상품 {mkt['mlb_in_ranking']}개가 무신사 랭킹에 들어 있음(점수 점유 {mkt.get('mlb_share_pct')}%) → 무신사는 우리 상품을 포함한 '한국 온라인 시장 수요' 참고 지표")
    else:
        lim.append("MLB 상품은 무신사 랭킹에 없음(입점 채널 아님) → 무신사는 '한국 온라인 시장 수요' 참고 지표")
    lim.append("무신사 이미지 라벨은 상위 상품 일부만 있음(커버리지 표기)")
    lim.append("인스타 트렌드 게시물은 수집 계정 기준(전체 시장 아님), 외부 라벨에 후드·광택 축 없음")
    lim.append("경쟁사 카탈로그는 11/23~25 수집 1회분, 브랜드별 상품 수 편차 큼")
    if info["voc_status"] == "ok":
        lim.append("중국 VOC는 카테고리 분석이 모은 스타일(판매 상위 위주)만, 원문 중국어")
    else:
        lim.append("중국 VOC — " + re.sub(r"\s*\((?:FNF\.)?[A-Z_]+\.[A-Z_.]+\)", "", str(info["voc_status"])))
    lim.append("컬러는 한국 기준, 색상 코드 3~4번째 글자로 색 계열 추정")
    lim.append("MLB 자사 한국 고객 후기(VOC) 자료는 데이터베이스에 없음 → 한국 VOC는 무신사 경쟁 상품 후기로 대체")
    # ── 여기부터는 해당될 때만 붙는 줄 ──
    if not all(fx_for(x)[1] for x in (CY, LY)):
        lim.append(f"환율표에 없는 연도 → 가장 가까운 해 환율 사용(CHN×{FX_CY}/{FX_LY})")
    tr = getattr(market_musinsa, "table_range", None) or [None, None]
    expect = _weeks_between(MKT_FROM, min(MKT_TO, today))
    if mkt["weeks"] == 0:
        lim.append(f"무신사 랭킹 표에는 {tr[0]}~{tr[1]} 자료만 있음 → {CY} 기간({MKT_FROM}~{MKT_TO}) 자료 없음(무신사 항목 비어 있음)")
    elif mkt["weeks"] < expect * 0.5:
        lim.append(f"무신사 랭킹 표에는 {tr[0]}~{tr[1]} 자료만 있음 → {CY} 기간({MKT_FROM}~{MKT_TO}) 약 {expect}주 중 "
                   f"{mkt['period'][0]}~{mkt['period'][1]} {mkt['weeks']}주만 반영(시즌 일부)")
    if VLM_FILES == 0:
        lim.append("무신사 이미지 라벨 파일(27FW 매트릭스 폴더)을 찾지 못함 → 무신사 핏·기장 분포 비어 있음")
    elif mkt["goods"] and not mkt["vlm_dist"]:
        lim.append("무신사 이미지 라벨 파일(27FW 매트릭스용)에 이 기간 상위 상품이 없음 → 무신사 핏·기장 분포 비어 있음")
    if info["closed"]:
        lim.append(f"인스타는 {IG_SEASON_FROM}~{IG_SEASON_TO} 게시물 {ig['season_posts']}건을 {CY if MKT_MODE == '판매 시즌' else '가장 최근 26주'} 기간으로, 그 이전 {ig['before_posts']}건을 비교로 사용"
                   f"(수집 전체 {ig['period']}, 2026-08 이전은 수집량이 적음)")
        n_ss = sum(b["season26"] for b in comp["brands"])
        lim.append(f"경쟁사 카탈로그는 지금(2026-11) 팔고 있는 상품 — {CY} 당시 자료가 아님. {FS.season_label(CY)} 표기 상품은 {comp['products']}개 중 {n_ss}개")
    if ig["season_posts"] == 0:
        lim.append(f"인스타 {CY} 기간({IG_SEASON_FROM}~{IG_SEASON_TO}) 게시물 없음")
    if st is None:
        lim.append(f"{PLAN} 카테고리 전략서 없음 → 전략서 목표와의 비교는 하지 않음")
    if _ACC:
        a = source()["acc"]
        lim.append(f"ACC({a['category']}) — 어느 시즌 스타일인지는 기획 원장(RAW)의 시즌·카테고리로만 정함(상품 마스터 시즌은 대부분 26N, 연중). 판매 창 {a['window_cy'][0]}~{a['window_cy'][1]}"
                   f"(비교 {a['window_ly'][0]}~{a['window_ly'][1]}): 시즌 판매 = 창 끝 주 누적 − 창 직전 주({a['cy_pre_wk']}) 누적, 입고는 창 끝 주까지 누적(이월 스타일은 이전 해 입고 포함)")
        lim.append(("ACC 판매율 = 시즌 창(9~2월) 판매 ÷" if str(CY).endswith("F") else "ACC 판매율 = 시즌 창(3~8월) 판매 ÷") + " (창 시작 시점 남은 수량 + 창 안 입고) — 분모 = 창 끝 주 누적 입고 − 창 직전 주 누적 판매(시즌 판매 이상으로 보정, 근사값)")
        lim.append("ACC는 의류 전체 아이템과 비교하는 표가 없고(이 카테고리만 있음), 중국 지사 스타일 카드는 의류 전용 — 지사 주간 리포트의 티몰 ACC 표는 F/W(26FW)만 있음")
        if not mkt["goods"]:
            lim.append(f"무신사 랭킹에 {'·'.join(item_in(item)[1])} 자료 없음(이 기간) → 무신사 항목 비어 있음")
        if not comp["products"]:
            lim.append("경쟁사 카탈로그에 이 카테고리 상품 없음")
        if ig["season_posts"] == 0 and not ig.get("before_posts"):
            lim.append("인스타 트렌드 게시물에 이 카테고리 없음")
    if item not in AXES:
        lim.append(f"{disp(item)}은(는) 전용 분석 축이 아직 없어 공통 축으로 계산(슬롯1·2는 아이템마다 뜻이 다름, 가격대는 넓은 구간)")
    return lim


def out_stem(item):
    """파일 이름: 기본 시즌은 <ITEM>, 그 밖은 <ITEM>_<기획시즌>"""
    if is_default():
        return item
    if PLAN == DEFAULT["plan"]:                      # 기획 시즌은 기본인데 판매 시즌이 다름 → 기본 파일을 덮지 않게 구분
        return f"{item}_{PLAN}_{CY}"
    return f"{item}_{PLAN}"


def sea_close_guard(rows, path):
    """12/7: 주간 캐시의 동남아 전년 마감(ly_cl_*) 값이 2배로 들어온 주가 있다(카테고리 분석 SEA SQL 이 동남아 1주 미룸(+7일)을 하면서
    전년 기준주+12주 날짜가 전년 마감주와 겹치면 마감주 줄이 두 번 더해짐). 전년 마감 값은 지난 일이라 바뀌지 않으므로,
    바로 앞 주 캐시에 같은 품번 값이 있으면 그 값을 쓴다(다르면 경고)."""
    prev = [f for f in sorted(CAT.glob("cache/rows_*.pkl")) if f.name < Path(path).name and re.fullmatch(r"rows_\d{4}-\d\d-\d\d\.pkl", f.name)]
    if not prev:
        return rows
    keys = ("ly_cl_ac_sale_qty", "ly_cl_ac_sale_amt", "ly_cl_stor_qty")
    hist = collections.defaultdict(list)          # 앞 4주 캐시 + 이번 주 → 품번마다 가장 많이 나온 값(한 주만 튄 값은 버림)
    for f in prev[-4:]:
        try:
            for x in pickle.load(open(f, "rb"))[31]:
                hist[(x["sesn"], x["part_cd"])].append(tuple(round(float(x.get(k) or 0)) for k in keys))
        except Exception:
            continue
    out, n = [], 0
    for x in rows:
        cur = tuple(round(float(x.get(k) or 0)) for k in keys)
        h = hist.get((x["sesn"], x["part_cd"]))
        if h:
            mode = collections.Counter(h + [cur]).most_common(1)[0][0]
            if mode != cur and h.count(mode) >= 2:
                x = dict(x, **dict(zip(keys, mode)))
                n += 1
        out.append(x)
    if n:
        print(f"  ⚠ 동남아 전년 마감 값 {n}줄이 앞 주들 캐시와 달라 앞 주 값으로 맞춤 — 카테고리 분석 SEA SQL 확인 필요")
    return out


def build(item, conn, base_arg=None, out_dir=None):
    global SALES_CLOSED, _ACC, _ACC_BASE
    _ACC = item if AS.is_acc(item) else None         # ACC 카테고리면 PREP 시즌·3~8월 창 방식으로 읽는다
    _ACC_BASE = FS.norm_season(base_arg) if base_arg else None
    print(f"[{item}] 사내")
    wk, styles, ny, voc_rows, info = load_internal(conn, item, base_arg)
    SALES_CLOSED = info["closed"]
    if not any(s["sesn"] == CY and s["reg"]["TTL"].get("stor", 0) > 0 for s in styles.values()):
        raise SystemExit(f"[{item}] {CY}에 입고된 스타일이 없음 — 이 아이템은 {CY} 판매 근거가 없습니다")
    st = strategy(item)
    axes, avg = axis_tables(item, styles, ny, st)
    print(f"[{item}] 시장·SNS·경쟁사·DNA")
    mkt = market_musinsa(conn, item)
    ig = sns_ig(conn, item)
    comp = competitors(conn, item)
    cy_end = FS.season_close(CY).isoformat()
    ly_close = FS.season_close(LY).isoformat()
    if info["plan_has_raw"]:
        note = f"{CY} 판매({'마감' if info['closed'] else '진행 중'}) × {PLAN} RAW 구성"
    else:
        note = (f"{PLAN} RAW 없음 → {CY} 판매({'마감' if info['closed'] else '진행 중'})·{LY} 비교를 근거로, "
                f"가장 최근 구성({NY_LBL}{' RAW' if info['base_kind'] == 'RAW' else ''})에서 출발해 {PLAN} 방향을 잡는다")
    seasons = dict(sales=CY, ly=LY, plan=PLAN, plan_has_raw=info["plan_has_raw"], base=NY, base_kind=info["base_kind"],
                   base_label=NY_LBL, base_n=len(ny), sales_closed=info["closed"], sales_week=wk,
                   ly_week=info["ly_wk"] or (dt.date.fromisoformat(wk) - dt.timedelta(days=364)).isoformat(), ly_close=ly_close,
                   windows={"musinsa": [MKT_FROM, MKT_TO], "instagram": [IG_SEASON_FROM, IG_SEASON_TO], "mode": MKT_MODE},
                   source=info["source"], note=note)
    pack = dict(
        meta=dict(item=item, item_name=item_name(conn, item), cy=CY, ly=LY, ny=NY, sales_week=wk, cy_season_end=cy_end,
                  built_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), fx={"cy": FX_CY, "ly": FX_LY},
                  limits=build_limits(item, info, ny, st, mkt, ig, comp), seasons=seasons,
                  **({"acc": source()["acc"]} if _ACC else {})),
        strategy=st,
        internal=dict(summary=summarize(styles), avg=avg, axes=axes, color=color_table(item), styles=style_lists(item, styles, ny)),
        voc_chn=voc_summary(voc_rows, styles),
        market=dict(musinsa=mkt, competitors=comp),
        sns=ig,
        dna=dna(conn, item),
    )
    if acc_grouped(item):                            # 12/6: 칸 축(order_axis)을 scale 보다 먼저 정한다
        cw_acc = china_weekly_acc(item)
        pack["meta"]["acc_group"] = acc_group_meta(item, styles, ny, pack, cw_acc[2])
    pack["common_axes"] = common_axes(item, styles, ny, mkt, ig, comp, axes)
    pack["internal"]["region_compare"] = region_compare(axes, avg)
    pack["internal"]["region_top"] = region_top(styles)
    pack["internal"]["brand_region"] = brand_region(item)
    cards, cinfo = style_desc_cards(item)
    pack["internal"]["change_decomp"] = change_decomp(item, styles)
    # 12/5: 마감된 판매 시즌(예: 26S 8/30 마감)은 지금 몇 주 판매가 시즌 흐름이 아니다 → 최근 3주 흐름은 진행 중 시즌에만
    pack["internal"]["recent_weeks"] = None if info.get("closed") else recent_weeks(item, styles, cards)
    pack["style_cards"] = dict(source=cinfo, cards=cards)
    import label_cuts as LC
    pack["internal"]["label_cuts"] = LC.label_cuts(item, pack, axes_for(item))
    import real_orders as RO   # R12: 실제 발주(HTML_Dashboard SQL)·네이버 검색량 — PREP 발주는 참고(prep_ord_*)로만
    RO.apply_to_pack(pack, conn)
    import scale as SC
    pack["internal"]["scale"] = SC.scale(pack)   # 큰 그림 규모(규칙서 3-R)
    pack["brand_dna"] = brand_dna()
    mi = {}
    for x in (mkt.pop("all_goods", None) or []) + (comp.pop("all_products", None) or []) + (ig.pop("all_posts", None) or []):
        mi[x["id"]] = x
    if acc_grouped(item):                            # ④ ACC: 티몰 ACC 표(F/W 만) · ② 그룹 축 채움 · 묶음 절
        cw, cn_items, cw_why = cw_acc
        secs = acc_sections(conn, out_stem(item))
        if secs:
            pack["acc"] = dict(sections=secs, schema="plan/acc_groups.json section_schema")
    else:
        cw, cn_items = china_weekly(item)
    if cw:
        pack["china_weekly"] = cw
        mi.update(cn_items)
    pack["market_items"] = mi
    out = Path(out_dir) if out_dir else ROOT / "v3/packs"
    out.mkdir(parents=True, exist_ok=True)
    stem = out_stem(item)
    (out / f"{stem}.json").write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    (out / f"{stem}.md").write_text(write_md(pack), encoding="utf-8")
    print(f"[{item}] {out.name}/{stem}.json · .md 저장  (판매 {CY} · 비교 {LY} · 기획 {PLAN} · 기준 구성 {NY_LBL} {len(ny)}스타일)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", default="DJ,TR", help="의류 품목 코드(DJ,TR …) 또는 ACC:<카테고리>(예: ACC:UnstructuredBallCap → 짧은 이름 UBC)")
    ap.add_argument("--sales", default=DEFAULT["sales"], help="판매 근거 시즌")
    ap.add_argument("--ly", help="비교(전년) 시즌 — 기본: 판매 시즌의 전년")
    ap.add_argument("--plan", default=None, help="기획 시즌 — 기본: 판매 시즌의 다음 해")
    ap.add_argument("--base", help="기준 구성 시즌 — 기본: 기획 시즌(RAW가 없으면 자동으로 가장 최근 구성)")
    ap.add_argument("--out-dir", help="저장 폴더(시험용). 기본: category_ai/packs")
    a = ap.parse_args()
    sales = FS.norm_season(a.sales)
    set_seasons(sales, a.ly or FS.shift_season(sales, -1), a.plan or FS.shift_season(sales, 1))
    import sf
    conn = sf.connect()
    try:
        for it in a.items.split(","):
            it = it.strip()
            build(AS.parse_item(it) or it, conn, a.base, a.out_dir)     # ACC:UnstructuredBallCap → UBC
    finally:
        conn.close()


if __name__ == "__main__":
    main()
