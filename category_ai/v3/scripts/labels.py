"""라벨 표준화 · 공통 기준(크로스워크).

- 사내 RAW 라벨 표기 통합(대소문자·동의어·'0' → TBA). 값 추론·수정은 하지 않는다.
- 분석용 묶음 축(데니어대, 충전량대, 가격대, 텍스처군 …)
- 외부(무신사 VLM · 인스타 · 경쟁사 카탈로그) 라벨 → 사내와 같은 버킷으로 매핑
"""
import re

TBA = "TBA"
_BLANK = {"", "0", "/", "`", "NAN", "NONE", "NULL", "-", "N/A"}

# 같은 뜻 다른 표기(27F RAW 대문자 입력 등) → 26F 표기
SYNONYM = {
    "HOODED": "Hood", "HOOD": "Hood",
    "STAND NECK": "Stand Neck", "HIGH NECK": "High Neck", "FUNNEL NECK": "Funnel Neck",
    "BOMBER NECK": "Bomber Neck", "COLLAR NECK": "Collar", "COLLAR": "Collar", "RIB NECK": "Rib Neck",
    "GOOSE": "Goose", "DUCK": "Duck", "CROP": "Crop", "SEMI CROP": "Semi Crop",
    "SMALL & MEDIUM LOGO": "Small & Medium Logo", "DOUBLE KNIT": "Double Knit",
    "WATER REPELLENT": "Water Repellent", "RIB": "Rib",
    "TWILL": "Twill", "SLUB": "Slub", "SHINE": "Shine",   # 12/6: 27F RAW 조직이 대문자라 26F 값과 이어지지 않음(DR)
}


def norm(v):
    if v is None:
        return TBA
    s = " ".join(str(v).split())
    if s.upper() in _BLANK:
        return TBA
    return SYNONYM.get(s.upper(), s)


def _num(s):
    m = re.search(r"(\d+(?:\.\d+)?)", str(s or ""))
    return float(m.group(1)) if m else None


# ── 분석용 묶음 축 ────────────────────────────────────────────
def denier_band(v):
    s = norm(v)
    if s == TBA or "D" not in s.upper():
        return TBA if s == TBA else "기타(가죽 등)"
    n = _num(s)
    if n is None:
        return TBA
    if n <= 15:
        return "≤15D 초경량"
    if n <= 30:
        return "20~30D 경량"
    if n <= 55:
        return "40~55D 표준"
    return "≥63D 두꺼움"


def fill_band(v):
    n = _num(norm(v))
    if n is None:
        return TBA
    if n < 100:
        return "<100g"
    if n < 150:
        return "100~149g"
    if n < 200:
        return "150~199g"
    return "≥200g"


def ra_band(v):
    s = norm(v)
    m = re.search(r"Lv\s*(\d+)", s, re.I)
    if not m:
        return TBA
    n = int(m.group(1))
    return "Lv1~2 매끈" if n <= 2 else ("Lv3 약한 텍스처" if n == 3 else "Lv4+ 텍스처")


def function_dj(v):
    s = norm(v).upper()
    if s == TBA:
        return TBA
    if s == "X":
        return "기능 없음"
    if "WATERPROOF" in s:
        return "방수 포함"
    if "WINDPROOF" in s and "REPELLENT" in s:
        return "발수+방풍"
    if "REPELLENT" in s:
        return "발수"
    if "WINDPROOF" in s:
        return "방풍"
    return "기타"


def function_tr(v):
    s = norm(v).upper()
    if s == TBA:
        return TBA
    if s == "X":
        return "기능 없음"
    if "테스트" in s or "TEST" in s or "의뢰" in s:
        return "기능 테스트 중"
    if "WARMTH" in s and "ANTI" in s:
        return "보온+항균/정전기"
    if "WARMTH" in s or "INFRARED" in s:
        return "보온"
    if "ANTI" in s:
        return "항균/정전기"
    if "COOL" in s:
        return "냉감"
    return "기타"


def texture_tr(slot2, weave):
    """TR 소재 묶음 — SLOT2_NM(소재 타입) 우선, 없으면 WEAVE."""
    s = f"{norm(slot2)} {norm(weave)}".lower()
    if s.strip() in ("tba tba", ""):
        return TBA
    for key, lab in [(("velvet", "velour", "velboa"), "벨벳·벨루어"),
                     (("fleece", "brushed", "sherpa", "bonding(fleece)"), "기모·플리스"),
                     (("tricot",), "트리코(트랙)"),
                     (("jacquard",), "자카드"),
                     (("knit like", "sweater like"), "니트 라이크"),
                     (("waffle",), "와플"),
                     (("rib",), "립"),
                     (("terry",), "프렌치테리"),
                     (("double knit", "interlock"), "더블니트"),
                     (("washing",), "워싱"),
                     (("twill",), "트윌(우븐)")]:
        if any(k in s for k in key):
            return lab
    return "기타"


def price_band(item, p):
    try:
        p = float(p)
    except (TypeError, ValueError):
        return TBA
    if not p or p != p:
        return TBA
    k = p / 1000
    if item == "DJ":
        cuts = [(250, "<25만"), (300, "25~29만"), (350, "30~34만"), (450, "35~44만")]
        top = "≥45만"
    else:
        cuts = [(140, "<14만"), (170, "14~16만"), (200, "17~19만")]
        top = "≥20만"
    for c, lab in cuts:
        if k < c:
            return lab
    return top


# 색상 코드(예: 50BKS) 3~4번째 글자 → 색 계열. 코드 체계 추정 매핑(정확한 색상명 마스터 없음)
COLOR2 = {
    "BK": "black", "WH": "white", "CR": "white", "IV": "white", "OW": "white",
    "NY": "navy", "BR": "brown", "CM": "brown", "GR": "grey", "CG": "grey", "MG": "grey", "SV": "silver",
    "LG": "grey", "DG": "grey", "BL": "blue", "LB": "blue", "SB": "blue", "IN": "blue", "DB": "blue",
    "PK": "pink", "LP": "pink", "BG": "beige", "SA": "beige", "OA": "beige", "KA": "green", "MT": "green",
    "GN": "green", "OL": "green", "RD": "red", "BU": "red", "WN": "red", "YL": "yellow", "OR": "orange",
    "PU": "purple", "LV": "purple", "VL": "purple",
}


def color_family(color_cd):
    s = str(color_cd or "")
    return COLOR2.get(s[2:4].upper(), "other") if len(s) >= 4 else "other"


# ── 공통 기준(사내 ↔ 외부) ─────────────────────────────────────
FIT_B = ["슬림", "레귤러", "여유(세미오버+)"]
LEN_B = ["크롭(허리선)", "숏(엉덩이)", "미드(허벅지)", "롱(무릎+)"]


def fit_raw(v):
    s = norm(v).upper()
    if s == "SLIM":
        return "슬림"
    if s in ("COMFORTABLE", "REGULAR"):
        return "레귤러"
    if s in ("SEMI OVER", "OVER", "MEGA OVER", "LOOSE"):
        return "여유(세미오버+)"
    return TBA


def fit_ext(v):
    s = str(v or "").lower()
    if s in ("slim", "bodycon"):
        return "슬림"
    if s in ("regular", "regular_fit"):
        return "레귤러"
    if s in ("relaxed", "oversized", "cropped_boxy"):
        return "여유(세미오버+)"
    return TBA


def len_raw(v):
    s = norm(v).upper()
    if s in ("CROP", "SEMI CROP"):
        return "크롭(허리선)"
    if s == "SHORT":
        return "숏(엉덩이)"
    if s == "MID":
        return "미드(허벅지)"
    if s == "LONG":
        return "롱(무릎+)"
    return TBA


def len_ext(v):
    s = str(v or "").lower()
    if s in ("cropped", "waist"):
        return "크롭(허리선)"
    if s in ("hip_length", "above_the_hip_length"):
        return "숏(엉덩이)"
    if s in ("upper_thigh", "mid_thigh"):
        return "미드(허벅지)"
    if s in ("knee_length", "above_the_knee_length", "below_the_knee_length", "midi", "ankle", "maxi"):
        return "롱(무릎+)"
    return TBA


def tr_type_raw(neck):
    return "후드 집업" if norm(neck) == "Hood" else ("비후드(트랙·스탠드넥)" if norm(neck) != TBA else TBA)


def tr_type_ext(design_label):
    s = str(design_label or "").lower()
    if "hood" in s:
        return "후드 집업"
    if "track" in s or "jacket" in s:
        return "비후드(트랙·스탠드넥)"
    return TBA


def tr_mat_ext(v):
    s = str(v or "").lower()
    return {"velvet": "벨벳·벨루어", "fleece": "기모·플리스", "sherpa": "기모·플리스", "terry": "프렌치테리",
            "ribbed_knit": "립", "fine_knit": "니트 라이크", "chunky_knit": "니트 라이크", "openwork_knit": "니트 라이크",
            "jersey": "저지(더블니트·테리 포함)", "nylon_shell": "우븐·나일론(트랙)", "plain_woven": "우븐·나일론(트랙)",
            "satin": "우븐·나일론(트랙)"}.get(s, TBA if not s else "기타")


def tr_mat_raw_bucket(texture):
    """사내 TR 소재 묶음 → 외부와 비교 가능한 버킷(외부 'jersey'는 더블니트·테리를 구분 못 함)"""
    return {"더블니트": "저지(더블니트·테리 포함)", "프렌치테리": "저지(더블니트·테리 포함)",
            "와플": "저지(더블니트·테리 포함)", "워싱": "저지(더블니트·테리 포함)",
            "트리코(트랙)": "우븐·나일론(트랙)", "트윌(우븐)": "우븐·나일론(트랙)", "자카드": "니트 라이크"}.get(texture, texture)
