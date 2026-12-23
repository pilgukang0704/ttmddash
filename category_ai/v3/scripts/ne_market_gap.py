"""R79 2단계(시장 빈칸 → 추가)·3단계(DNA 점검 → 바꾸기·보완) 계산.

입력: packs/{STEM}.json, review/new/{STEM}_calc.json, research/ne/color27_{ITEM}.json
출력: research/ne/gap_{STEM}.json

규칙(사용자 12/18 확정)
- 시장 쪽은 경쟁사(상품 수 가중)·인스타·RED 세 출처. 무신사·티몰은 담당 에이전트 작업 뒤 추가(지금은 제외).
- SNS·브랜드는 가장 많은 라벨로 말한다(라벨 비중 순).
- 빈칸 = 시장 비중 10% 이상인데 MLB 28S 기본 구성(27S 발주 모델 − 제외) 모델 비중이 10%p 이상 낮음, 두 출처 이상.
- 추가 모델 수 = 차이(%p, 조건을 만족한 출처 중 가장 작은 차이) × 28S 모델 수 ÷ 100, 반올림, 최소 1 · 최대 3.
- 추가 물량 = 시험 상한: 가까운 MLB 26S 모델의 지역 판매 ÷ 판매 주수 × 리드타임 주수.
- DNA 수치는 방향 비교만(FW 숫자는 쓰지 않음).
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json, re, sys, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM = sys.argv[1] if len(sys.argv) > 1 else "TS_28S"
ITEM = STEM.split("_")[0]
LEAD_WEEKS = 12          # 생산 리드타임 주수 — 확인 필요(사용자 미정, 아이템 공통 임시값)
if _SN.acc:              # 12/22 ACC: 용품 리드타임 주수(사용자 12/7 확정: 모자 12 · 가방 14 · 신발 16 · 기타 12) = 목표 재고 주수
    LEAD_WEEKS = _SN.lead_weeks
MKT_MIN, GAP_MIN = 10.0, 10.0
RESIDUAL = {("mat", "jersey"), ("neck", "crew_neck")}   # 기본값(나머지 값) — MLB가 조직감·변형 넥을 넣어 생긴 차이라 빈칸으로 보지 않음

P = json.load(open((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{STEM}.json", encoding="utf-8"))
C = json.load(open(ROOT / "review" / "new" / f"{STEM}_calc.json", encoding="utf-8"))
COL = json.load(open(ROOT / "research" / "ne" / f"color27_{ITEM}{_SN.c27_tag}.json", encoding="utf-8"))

ST = P["internal"]["styles"]
NY = {s["part_cd"]: s for s in ST["ny_all"]}
CY = ST["cy_all"]
ROWS = C["plan"]["rows"]
BASE = [k for k, v in ROWS.items() if (v.get("KOR") or 0) + (v.get("CHN") or 0) > 0 and k in NY]
if _SN.fw:   # 12/21 A2 FW: 기본 구성 = 27F RAW 전체(선발주 여부와 무관) − 제외 후보 − 라벨 미입력(라이프스타일 TBA) 모델
    BASE = [m["code"] for m in C["models27"] if m["verdict"] != "제외 후보" and m["code"] in NY
            and ((NY[m["code"]].get("labels") or {}).get("lifestyle") or "TBA") != "TBA"]
if _SN.acc:   # 12/22 ACC: 어느 지역이든 발주된 스타일은 구성됨(동남아 등만 발주해도) → 기본 구성 = 기준 구성 RAW − 제외 후보 − 라이프스타일 TBA
    BASE = [m["code"] for m in C["models27"] if m["verdict"] != "제외 후보" and m["code"] in NY
            and ((NY[m["code"]].get("labels") or {}).get("lifestyle") or "TBA") != "TBA"]
N28 = len(BASE)

# ---------- MLB 라벨 → 시장 라벨 대응 ----------
FIT = {"Slim": "슬림", "Regular": "레귤러", "Comfortable": "레귤러", "Semi Over": "여유(세미오버+)", "Over": "여유(세미오버+)", "Loose": "여유(세미오버+)"}
MAT = {"Single Jersey": "jersey", "Double Knit": "jersey", "Tricot": "jersey", "Rib": "ribbed_knit", "Pointelle": "openwork_knit",
       "Mesh": "mesh", "Waffle": "waffle", "Jacquard": "jacquard"}
NECK = {"TBA": "crew_neck", "Off Shoulder": "off_the_shoulder", "Square Neck": "square_neckline", "V Neck": "v_neck",
        "Boat Neck": "boat_neck", "U Neck": "scoop_neck", "Henley Neck": "henley"}
GRAPHIC_TEE = {"Graphics", "Big&Mega Logo", "New Year", "Monotive", "Monogram Big Lux"}
FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Semi Over"}   # 시장 레귤러 = MLB Comfortable(26S Regular 핏은 판매율이 낮고 Comfortable이 주력)
NOTE = {
    "len": "MLB 기장 라벨이 비어 있으면(TBA) 기본 기장 = 숏(엉덩이)으로 봅니다.",
    "neck": "MLB 넥 라벨이 비어 있으면(TBA) crew_neck으로 봅니다.",
    "design": "raglan·ringer·Football Jersey·Lightweight Jersey Top·Peplum·Mock-Neck은 MLB 라벨이 없어 사진 확인이 필요합니다.",
}


def lab(s, k):
    return (s.get("labels") or {}).get(k) or "TBA"


def m_fit(s): return FIT.get(lab(s, "FIT_INFO1"))
def m_len(s): return "크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") else "숏(엉덩이)"
def m_mat(s): return MAT.get(lab(s, "WEAVE"), lab(s, "WEAVE"))
def m_neck(s): return NECK.get(lab(s, "NECK_TYPE"), lab(s, "NECK_TYPE"))
def m_sleeve(s): return {"Short Sleeve": "short_length", "Long Sleeve": "wrist_length"}.get(lab(s, "TYPE"))


def m_design(s):
    if lab(s, "NECK_TYPE") == "Henley Neck":
        return "henley shirt"
    if lab(s, "GRAPHIC") in GRAPHIC_TEE:
        return "Graphic Tee"
    if lab(s, "gender") == "WOMEN'S" and lab(s, "FIT_INFO1") == "Slim" and lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") and lab(s, "TYPE") == "Short Sleeve":
        return "Baby Tee"
    return "classic t-shirt"


def m_pattern(s):
    g, d, z = lab(s, "GRAPHIC"), lab(s, "GRAPHIC_DETAIL"), lab(s, "GFX_SIZE")
    if g == "Stripe" or "Stripe" in d:
        return "stripe"
    if z == "Small":
        return "plain_pattern"
    if "Letter" in d:
        return "letters_numbers"
    if z == "Allover·Stripe":
        return "allover_print"
    return "graphic_print"


# 12/20 MT·HD·TR·PT — 아이템별 디자인·핏·기장 대응(시장 VLM 라벨 이름 그대로)
FIT_PT = {"Wide": "여유(세미오버+)", "Semi Wide": "여유(세미오버+)", "Curved Wide": "여유(세미오버+)", "Flare": "여유(세미오버+)",
          "Straight": "레귤러", "Comfortable": "레귤러", "Regular": "레귤러", "Slim": "슬림", "Jogger": "슬림"}
MAT_SW = {"French Terry": "jersey", "Double Knit": "jersey", "Tricot": "jersey", "Plain": "jersey", "Rib": "ribbed_knit", "Waffle": "waffle",
          "Jacquard": "jacquard", "Pique": "jersey", "Seersucker": "jersey"}


def m_design_mt(s):
    n = lab(s, "NECK_TYPE")
    if _SN.fw and n in ("Half Zip", "Mock Neck"):   # 12/21 MT FW: 27F RAW 넥 표기 Half Zip(26F는 Half Zip Up)·Mock Neck도 디자인으로(28S 그대로)
        return {"Half Zip": "Half Zip Sweatshirt", "Mock Neck": "Mock-Neck Sweatshirt"}[n]
    return {"Half Zip Up": "Half Zip Sweatshirt", "Collar": "Collared Sweatshirt", "Open Collar": "Collared Sweatshirt",
            "V Neck": "V-Neck Sweatshirt"}.get(n, "Crewneck Sweatshirt")


def m_design_tr(s):
    return "Hood Zip-up" if lab(s, "NECK_TYPE") == "Hood" or "후드" in (s.get("prdt_nm") or "") else "track jacket"


def m_design_pt(s):
    nm = s.get("prdt_nm") or ""
    if lab(s, "FIT_INFO1") == "Flare" or "플레어" in nm:
        return "Flared Pants"
    if "조거" in nm:
        return "Jogger Pants"
    if "트랙" in nm:
        return "track pants"
    return "sweatpants"


MAPS = {"fit": m_fit, "len": m_len, "mat": m_mat, "neck": m_neck, "sleeve": m_sleeve, "design": m_design, "pattern": m_pattern}
if ITEM in ("MT", "HD", "TR", "PT"):
    MAPS["mat"] = lambda s: MAT_SW.get(lab(s, "WEAVE"), lab(s, "WEAVE"))
    MAPS.pop("sleeve")
    MAPS.pop("neck")   # MLB 넥 라벨(Round·Hood)과 시장 넥 라벨(crew_neck·v_neck)의 뜻이 달라 비교하지 않음
    if ITEM == "MT":
        MAPS["design"] = m_design_mt
    elif ITEM == "HD":
        MAPS.pop("design")   # 시장·MLB 모두 hoodie 100%
    elif ITEM == "TR":
        MAPS["design"] = m_design_tr
    else:
        MAPS["design"] = m_design_pt
        MAPS["fit"] = lambda s: FIT_PT.get(lab(s, "FIT_INFO1"))
        MAPS.pop("len")      # MLB 팬츠는 모두 긴 기장이라 비교하지 않음
        MAPS.pop("pattern")
        FIT_BACK = {"슬림": "Slim", "레귤러": "Straight", "여유(세미오버+)": "Semi Wide"}
# 12/21 SWT(스웨터) — 시장 니트 조직·디자인 라벨에 맞춤
MAT_SWT = {"Pique": "fine_knit", "Tuck Stitch": "fine_knit", "Jacquard": "fine_knit", "Etc": "fine_knit", "Rib": "ribbed_knit",
           "Pointelle": "openwork_knit", "Crochet": "crochet", "Cable": "chunky_knit"}


def m_design_swt(s):
    nm, nk, ty = str(s.get("prdt_nm") or ""), lab(s, "NECK_TYPE"), lab(s, "TYPE")
    if "가디건" in nm or "카디건" in nm:
        return "Zip Cardigan" if "Zip" in str(nk) else "Button-front Cardigan"
    if nk in ("Collar", "Open Collar"):
        return "Polo Sweater"
    if nk == "Half Zip Up":
        return "Half-zip Sweater"
    if nk == "Zip Up":
        return "Zip Cardigan"
    if nk in ("Y Neck", "V Neck"):
        return "V-neck Sweater"
    if ty == "Short Sleeve":
        return "Short-sleeve Sweater"
    return "Crewneck Sweater" if nk in ("Round", "Rib Neck") else "Knit Pullover"


if ITEM == "SWT":
    MAPS["mat"] = lambda s: MAT_SWT.get(lab(s, "WEAVE"), "fine_knit")
    MAPS["design"] = m_design_swt
    MAPS.pop("neck")     # 넥은 디자인(폴로·브이넥·카디건)으로 비교
    MAPS.pop("sleeve")   # 12/21 시장 소매 라벨이 없어(경쟁사·인스타 0) 비교표가 비고, Sleeveless 모델은 값이 비어 화면 조립이 멈춤
# 12/21 이너 확대 품목 — 시장 라벨(경쟁사·인스타) 어휘에 맞춤
def _nm(s):
    return str(s.get("prdt_nm") or "")


if ITEM == "TO":
    MAPS.pop("sleeve"); MAPS.pop("neck")
    MAPS["design"] = lambda s: "halter top" if lab(s, "NECK_TYPE") == "Halter Neck" else ("camisole" if lab(s, "NECK_TYPE") == "U Neck" else "Sleeveless Top")
elif ITEM == "PQ":
    MAPS.pop("sleeve"); MAPS.pop("neck")
    MAPS["mat"] = lambda s: {"Rib": "ribbed_knit", "Jacquard": "fine_knit", "Pointelle": "fine_knit"}.get(lab(s, "WEAVE"), "jersey")
    MAPS["design"] = lambda s: "rugby shirt" if "럭비" in _nm(s) else "polo shirt"
elif ITEM == "DR":
    MAPS.pop("mat"); MAPS.pop("neck")          # 시장 데님 셔츠 조직 = denim 100%
    MAPS["design"] = lambda s: "Utility Shirt" if re.search("워크|유틸|포켓", _nm(s)) else "Button-up Shirt"
elif ITEM == "OP":
    MAPS.pop("len"); MAPS.pop("neck"); MAPS.pop("sleeve")   # MLB 원피스 기장 라벨 대부분 비어 있음
    MAPS["mat"] = lambda s: {"Rib": "ribbed_knit", "Jacquard": "fine_knit", "Plain": "plain_woven"}.get(lab(s, "WEAVE"), "jersey")
    MAPS["design"] = lambda s: ("Tennis Dress" if lab(s, "NECK_TYPE") in ("Collar", "Open Collar") else
                                "Tank Dress" if lab(s, "TYPE") == "Sleeveless" else "shift dress")
elif ITEM == "WS":
    MAPS.pop("mat"); MAPS.pop("neck")          # 시장 셔츠 조직 대부분 plain_woven
    MAPS["design"] = lambda s: "Utility Shirt" if re.search("셔켓|셔캣|워크|유틸", _nm(s)) else "Button-up Shirt"
# 12/21 SM(우븐 반바지) — 기본 대응은 티셔츠용(기장 숏·classic t-shirt·crew_neck)이라 반바지 어휘로 바꾼다. 다른 품목 결과는 그대로.
if ITEM == "SM":
    _SM_SHELL = {"N100", "N/p/sp", "P100"}
    MAPS.pop("neck"); MAPS.pop("sleeve")
    MAPS["fit"] = lambda s: {"Comfortable": "레귤러", "Bermuda": "레귤러", "Dolphin": "레귤러", "Capri": "슬림", "Loose": "여유(세미오버+)",
                             "Balloon": "여유(세미오버+)", "A Line": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: "롱(무릎+)" if lab(s, "LENGTH_NM") in ("6 Length", "Bermuda", "Capri") else "미드(허벅지)"   # 3~5부·Dolphin = 허벅지 기장
    MAPS["mat"] = lambda s: "nylon_shell" if lab(s, "FABRIC_BLEND") in _SM_SHELL else "plain_woven"
    MAPS["design"] = lambda s: ("cargo shorts" if "카고" in _nm(s) or lab(s, "TYPE") == "카고" else
                                "bermuda shorts" if "버뮤다" in _nm(s) or lab(s, "LENGTH_NM") == "Bermuda" else
                                "Boxer Shorts" if "트렁크" in _nm(s) else "bloomers" if "벌룬" in _nm(s) else
                                "Tailored Shorts" if re.search("치노|턱|린넨|시어서커", _nm(s)) else
                                "Running Shorts" if lab(s, "FABRIC_BLEND") in _SM_SHELL else "Tailored Shorts")
    MAPS["pattern"] = lambda s: ("stripe" if "스트라이프" in _nm(s) else "graphic_print" if re.search("모노그램|메가로고", _nm(s)) else "plain_pattern")
    FIT_BACK = {"슬림": "Capri", "레귤러": "Comfortable", "여유(세미오버+)": "Loose"}
    NOTE["len"] = "MLB 3~5부·Dolphin 기장은 미드(허벅지), 6부·Bermuda·Capri 기장은 롱(무릎+)으로 봅니다."
# 12/21 SP(니트 반바지) — 기본 대응은 티셔츠용(기장 숏·classic t-shirt·crew_neck·graphic_print)이라 니트 반바지 어휘로 바꾼다. 다른 품목 결과는 그대로.
if ITEM == "SP":
    MAPS.pop("neck"); MAPS.pop("sleeve")
    MAPS["fit"] = lambda s: {"Comfortable": "레귤러", "Bermuda": "레귤러", "Dolphin": "레귤러", "Capri": "슬림", "Loose": "여유(세미오버+)",
                             "Balloon": "여유(세미오버+)", "A Line": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: "롱(무릎+)" if lab(s, "LENGTH_NM") in ("6 Length", "Bermuda", "Capri") else "미드(허벅지)"   # 3~5부·Dolphin = 허벅지 기장
    MAPS["mat"] = lambda s: {"Rib": "ribbed_knit", "Waffle": "waffle", "Jacquard": "jacquard", "Crochet": "openwork_knit",
                             "Double knit(mesh)": "mesh"}.get(lab(s, "WEAVE"), "jersey")   # French Terry·Double Knit·Tricot·Pique = 시장 jersey
    MAPS["design"] = lambda s: ("Dolphin Shorts" if "돌핀" in _nm(s) or lab(s, "LENGTH_NM") == "Dolphin" else
                                "bermuda shorts" if "버뮤다" in _nm(s) or lab(s, "LENGTH_NM") == "Bermuda" else
                                "cargo shorts" if "카고" in _nm(s) else "Running Shorts" if re.search("러닝|트랙", _nm(s)) else "lounge shorts")
    MAPS["pattern"] = lambda s: ("stripe" if "스트라이프" in _nm(s) else "letters_numbers" if re.search("레터링|바시티", _nm(s)) else
                                 "graphic_print" if re.search("모노그램|메가로고|빅럭스", _nm(s)) else "plain_pattern")
    FIT_BACK = {"슬림": "Capri", "레귤러": "Comfortable", "여유(세미오버+)": "Loose"}
    NOTE["len"] = "MLB 3~5부·Dolphin 기장은 미드(허벅지), 6부·Bermuda·Capri 기장은 롱(무릎+)으로 봅니다."
    NOTE["design"] = "MLB 반바지 디자인은 품명(돌핀·버뮤다·카고·러닝·트랙)으로 나눴고, 나머지는 lounge shorts로 봅니다. Basketball Shorts는 MLB 품명에 없어 사진 확인이 필요합니다."
# 12/21 WP(우븐 팬츠) — 기본 대응은 티셔츠용(기장 숏·classic t-shirt·graphic_print)이라 팬츠 어휘로 바꾼다. 다른 품목 결과는 그대로.
if ITEM == "WP":
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("len"); MAPS.pop("pattern")   # 팬츠는 모두 긴 기장, MLB 패턴 라벨 없음
    MAPS.pop("mat")   # MLB 혼용 라벨(N/p/sp·Cotton Blend)로는 시장 조직 라벨(plain_woven·tailored_cloth·nylon_shell)을 가를 수 없음
    MAPS["fit"] = lambda s: {"Straight": "레귤러", "Comfortable": "레귤러", "Slim": "슬림"}.get(lab(s, "FIT_INFO1"), "여유(세미오버+)")
    MAPS["design"] = lambda s: ("cargo pants" if "카고" in _nm(s) else "Parachute Pants" if "파라슈트" in _nm(s) else
                                "track pants" if "트랙" in _nm(s) else "Jogger Pants" if "조거" in _nm(s) else
                                "Chino Pants" if "치노" in _nm(s) else "Pleated Trousers" if "턱" in _nm(s) else
                                "Carpenter Pants" if "카펜터" in _nm(s) else "Barrel-leg Pants" if "배럴" in _nm(s) else
                                "Technical Pants" if lab(s, "FUNCTION_G") not in ("TBA", "기능 없음") else "Chino Pants")
    FIT_BACK = {"슬림": "Slim", "레귤러": "Straight", "여유(세미오버+)": "Wide"}
# 12/21 DP(데님 팬츠) — 시장 디자인은 jeans 100%, 조직은 denim 100%라 비교하지 않고, 핏·기장·패턴을 진바지 어휘로 본다. 다른 품목 결과는 그대로.
if ITEM == "DP":
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("design"); MAPS.pop("mat")
    MAPS["fit"] = lambda s: {"Straight": "레귤러", "Comfortable": "레귤러", "Bermuda": "레귤러", "Regular": "레귤러", "Slim": "슬림",
                             "Skinny": "슬림"}.get(lab(s, "FIT_INFO1"), "여유(세미오버+)")   # Wide·Curved Wide·Mega Wide·Flare·Loose·Balloon = 여유
    MAPS["len"] = lambda s: "미드(허벅지)" if lab(s, "LENGTH_NM") in ("Micro", "4 Length", "5 Length") else "롱(무릎+)"
    MAPS["pattern"] = lambda s: ("graphic_print" if re.search("모노그램|메가그램|그래픽|메가로고", _nm(s)) else
                                 "letters_numbers" if re.search("레터링|바시티", _nm(s)) else "plain_pattern")   # 27S 그래픽 세부 칸(Allover Print)이 베이직 모델에도 적혀 있어 상품명으로 가름
    FIT_BACK = {"슬림": "Slim", "레귤러": "Straight", "여유(세미오버+)": "Wide"}
    NOTE["len"] = "MLB 마이크로·4~5부 기장은 미드(허벅지), 나머지(Full·Long·6부·Bermuda)는 롱(무릎+)으로 봅니다."
# 12/21 DS(데님 스커트) — 시장 조직은 denim 100%라 비교하지 않고, 핏·기장·디자인을 스커트 어휘로 본다. 다른 품목 결과는 그대로.
if ITEM == "DS":
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("mat"); MAPS.pop("pattern")   # 패턴은 RED 2건뿐
    MAPS["fit"] = lambda s: {"H Line": "슬림", "A Line": "레귤러", "Comfortable": "레귤러"}.get(lab(s, "FIT_INFO1"), "여유(세미오버+)")   # Pleats·Flare = 여유
    MAPS["len"] = lambda s: "롱(무릎+)" if lab(s, "LENGTH_NM") in ("Long", "Midi") else "미드(허벅지)"   # Mini = 허벅지 기장
    MAPS["design"] = lambda s: ("Pleated Skirt" if "플리츠" in _nm(s) or lab(s, "FIT_INFO1") == "Pleats" else
                                "A Line Skirt" if lab(s, "FIT_INFO1") in ("A Line", "Comfortable") else "skater skirt" if lab(s, "FIT_INFO1") == "Flare" else
                                "cargo skirt" if "카고" in _nm(s) else "wrap skirt" if "랩" in _nm(s) else
                                "Column Skirt" if lab(s, "LENGTH_NM") in ("Long", "Midi") else "sheath skirt")   # 실루엣(플리츠·A Line·Flare) 먼저, H Line만 상품명(카고·랩)으로
    FIT_BACK = {"슬림": "H Line", "레귤러": "A Line", "여유(세미오버+)": "Pleats"}
    NOTE["len"] = "MLB Mini 기장은 미드(허벅지), Midi·Long 기장은 롱(무릎+)으로 봅니다. 인스타·RED 기장 라벨은 상의 기준이라 경쟁사 기장만 봅니다."
    NOTE["design"] = "MLB 스커트 디자인은 실루엣(Pleats·A Line·Flare)으로 먼저 나누고, H Line은 상품명(카고·랩)과 기장으로 나눴습니다. A-line Skirt는 A Line Skirt, Box Pleat Skirt는 Pleated Skirt로 합쳤습니다."
# 12/21 SK(우븐 스커트) — 기본 대응은 티셔츠용(classic t-shirt·숏 기장·graphic_print·Plain 조직)이라 스커트 어휘로 바꾼다.
# 시장 디자인 표기 통일과 인스타·RED 기장 제외는 아래 DS 조건에 SK를 함께 넣어 같이 쓴다. 다른 품목 결과는 그대로.
if ITEM == "SK":
    _SK_SHELL = {"N100", "N/p/sp", "P100", "N/P"}
    MAPS.pop("neck"); MAPS.pop("sleeve")
    MAPS["fit"] = lambda s: {"H Line": "슬림", "A Line": "레귤러", "Comfortable": "레귤러"}.get(lab(s, "FIT_INFO1"), "여유(세미오버+)")   # Balloon·Flare·Pleats·Loose = 여유
    MAPS["len"] = lambda s: "롱(무릎+)" if lab(s, "LENGTH_NM") in ("Long", "Midi") else "미드(허벅지)"   # Mini·Micro = 허벅지 기장
    MAPS["mat"] = lambda s: ("jersey" if lab(s, "FABRIC_BLEND") == "Jersey" or lab(s, "WEAVE") in ("Double Knit", "French Terry") else
                             "nylon_shell" if lab(s, "FABRIC_BLEND") in _SK_SHELL else "plain_woven")   # 나일론·폴리 우븐 = nylon_shell, 면 혼방 = plain_woven
    MAPS["design"] = lambda s: ("skort" if re.search("스코트|치마바지", _nm(s)) else "cargo skirt" if "카고" in _nm(s) else
                                "Pleated Skirt" if "플리츠" in _nm(s) or lab(s, "FIT_INFO1") == "Pleats" else "Tiered Skirt" if "티어드" in _nm(s) else
                                "Bubble Skirt" if re.search("벌룬|버블", _nm(s)) else "wrap skirt" if re.search("랩스커트|랩스코트|랩 스커트", _nm(s)) else
                                "skater skirt" if lab(s, "FIT_INFO1") == "Flare" else
                                ("Column Skirt" if lab(s, "LENGTH_NM") in ("Long", "Midi") else "sheath skirt") if lab(s, "FIT_INFO1") == "H Line" else "A Line Skirt")
    MAPS["pattern"] = lambda s: ("check" if "체크" in _nm(s) else "polka_dot" if "도트" in _nm(s) else
                                 "graphic_print" if re.search("카모|모노그램|프린트", _nm(s)) else "plain_pattern")
    FIT_BACK = {"슬림": "H Line", "레귤러": "A Line", "여유(세미오버+)": "Flare"}
    NOTE["len"] = "MLB Mini·Micro 기장은 미드(허벅지), Midi·Long 기장은 롱(무릎+)으로 봅니다. 인스타·RED 기장 라벨은 상의 기준이라 경쟁사 기장만 봅니다."
    NOTE["design"] = "MLB 스커트 디자인은 상품명(스코트·치마바지·카고·플리츠·티어드·벌룬·랩)으로 먼저 나누고, 나머지는 핏(Flare = skater skirt, H Line = Column·sheath skirt, A Line = A Line Skirt)으로 나눴습니다. A-line Skirt는 A Line Skirt로 합쳤습니다."
    NOTE["mat"] = "MLB 혼용 N/p/sp·N100·P100은 nylon_shell, Cotton Blend는 plain_woven, Jersey·저지는 jersey로 봅니다."
# 12/21 WJ(바람막이) — 기본 대응은 티셔츠용(classic t-shirt·graphic_print)이라 아우터 어휘로 바꾼다. 다른 품목 결과는 그대로.
if ITEM == "WJ":
    MAPS.pop("neck"); MAPS.pop("sleeve")   # MLB 넥은 Hood·Stand Neck, 시장 넥 라벨은 high_neck·v_neck(인스타 8건)이라 뜻이 다르고, 소매는 RED 11건뿐
    MAPS["len"] = lambda s: ("크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") else "미드(허벅지)" if lab(s, "LENGTH_NM") == "Mid" else "숏(엉덩이)")
    MAPS["mat"] = lambda s: {"Satin": "satin", "Tricot": "jersey"}.get(lab(s, "WEAVE"), "nylon_shell")   # Plain·Ripstop·Dobby·Jacquard·bonding 모두 나일론·폴리 셸
    MAPS["design"] = lambda s: ("anorak" if "아노락" in _nm(s) else "vest" if "베스트" in _nm(s) else "track jacket" if "트랙" in _nm(s) else
                                "Shell Jacket" if re.search(r"3L|고어|3 IN 1", _nm(s)) or lab(s, "TYPE") in ("Gore-tex", "Chong feng yi") else "windbreaker")
    MAPS["pattern"] = lambda s: ("color_block" if lab(s, "GRAPHIC_DETAIL") == "ColorBlocking" or "블러킹" in _nm(s) else
                                 "graphic_print" if lab(s, "GRAPHIC") in ("Monogram Aop", "Monogram Big Lux", "Big&Mega Logo", "New Year") else "plain_pattern")
    NOTE["len"] = "MLB Crop·Semi Crop 기장은 크롭(허리선), Mid 기장은 미드(허벅지), 나머지(Short)는 숏(엉덩이)으로 봅니다."
    NOTE["mat"] = "MLB 바람막이는 Plain·Ripstop 모두 나일론·폴리 셸이라 nylon_shell로 보고, 시장 ripstop도 nylon_shell에 합쳤습니다. Satin은 satin, Tricot은 jersey로 봅니다."
    NOTE["design"] = "MLB 바람막이 디자인은 상품명으로 나눴습니다. 아노락 = anorak, 베스트 = vest, 트랙 = track jacket, 3L·고어·3 IN 1(작업지시서 Gore-tex·Chong feng yi 포함) = Shell Jacket, 나머지(2L 포함) = windbreaker."
    NOTE["pattern"] = "MLB 그래픽 칸의 Small & Medium Logo + Solid는 plain_pattern, ColorBlocking은 color_block, 모노그램·메가로고·뉴이어는 graphic_print로 봅니다."
# 12/21 JP(점퍼) — 기본 대응은 티셔츠용(classic t-shirt·graphic_print·Twill/Plain 조직·Mega Over 핏 빠짐)이라 점퍼 어휘로 바꾼다. 다른 품목 결과는 그대로.
if ITEM == "JP":
    def _jp_mat(s):
        nm, fb = _nm(s), str(lab(s, "FIBER_CONTENT"))
        if "스웨이드" in nm:
            return "suede"
        if "레더" in nm or re.search(r"(100|[6-9]\d)\s*%\s*Polyurethane", fb):
            return "smooth_leather"
        if "저지" in nm:
            return "jersey"
        if "Wool" in fb:
            return "tailored_cloth"
        if re.search(r"(Nylon|Polyester)", fb) and not re.search(r"([5-9]\d|100)(\.\d)?\s*%\s*Cotton", fb):
            return "nylon_shell"
        return "plain_woven"
    MAPS.pop("neck"); MAPS.pop("sleeve")   # 시장(인스타·RED) 넥 라벨이 없고, 소매는 RED만 있음(모두 긴소매)
    MAPS["fit"] = lambda s: {**FIT, "Mega Over": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: ("크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") else "미드(허벅지)" if lab(s, "LENGTH_NM") == "Mid" else "숏(엉덩이)")
    MAPS["mat"] = _jp_mat
    MAPS["design"] = lambda s: {"Baseball": "varsity jacket", "Bomber": "bomber jacket", "Coach": "Coach Jacket",
                                "Harrington": "Harrington Jacket", "Work": "Chore Jacket"}.get(lab(s, "TYPE"), "bomber jacket")
    MAPS["pattern"] = lambda s: ("color_block" if lab(s, "GRAPHIC_DETAIL") == "ColorBlocking" else
                                 "graphic_print" if lab(s, "GRAPHIC") in ("Monogram Aop", "Big&Mega Logo", "New Year") else "plain_pattern")
    FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Over"}   # 27S 점퍼 주력 핏 = Over
    NOTE["fit"] = "MLB Semi Over·Over·Mega Over 핏은 여유(세미오버+), Comfortable 핏은 레귤러로 봅니다."
    NOTE["len"] = "MLB Crop·Semi Crop 기장은 크롭(허리선), Mid 기장은 미드(허벅지), Short 기장은 숏(엉덩이)으로 봅니다."
    NOTE["mat"] = "MLB 점퍼 조직은 상품명과 혼용률로 나눴습니다. 나일론·폴리 원단 = nylon_shell, 신세틱 레더 = smooth_leather, 신세틱 스웨이드 = suede, 면 저지 = jersey, 울 = tailored_cloth, 면 우븐 = plain_woven."
    NOTE["design"] = "MLB 점퍼 디자인은 종류 라벨로 나눴습니다. Baseball = varsity jacket, Bomber = bomber jacket, Coach = Coach Jacket, Harrington = Harrington Jacket, Work = Chore Jacket."
    NOTE["pattern"] = "MLB 그래픽 칸의 Small & Medium Logo + Solid는 plain_pattern, ColorBlocking은 color_block, 모노그램·메가로고·뉴이어는 graphic_print로 봅니다."
if ITEM == "JP" and _SN.fw:   # 12/21 FW JP: FW 팩에는 혼용률 칸이 없고 겉감 칸(SLOT2_NM)이 있어 그것으로 조직을 나눈다(28S JP 결과는 그대로)
    def _jp_mat_fw(s):
        nm, sl = _nm(s), str(lab(s, "SLOT2_NM"))
        if "스웨이드" in nm or sl == "Suede":
            return "suede"
        return {"Leather": "smooth_leather", "Jacquard": "jersey", "Jersey": "jersey", "Wool Blend": "tailored_cloth", "Corduroy": "corduroy",
                "Nylon/Poly": "nylon_shell"}.get(sl, "plain_woven")
    MAPS["mat"] = _jp_mat_fw
    NOTE["mat"] = "MLB 점퍼 조직은 겉감 칸과 상품명으로 나눴습니다. Nylon/Poly = nylon_shell, Leather = smooth_leather, Suede·상품명 스웨이드 = suede, Jacquard·Jersey(모노그램 저지 포함) = jersey, Wool Blend = tailored_cloth, Corduroy = corduroy, Cotton = plain_woven."
# 12/21 DK(데님 재킷) — 기본 대응은 티셔츠용(classic t-shirt·Twill 조직·graphic_print)이라 데님 재킷 어휘로 바꾼다. 다른 품목 결과는 그대로.
# 조직은 MLB·시장 모두 데님이라 비교하지 않고, 패턴(인스타 1건·RED 6건)·소매(RED만)·넥(시장 라벨 없음)도 뺀다.
if ITEM == "DK":
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("mat"); MAPS.pop("pattern")
    MAPS["fit"] = lambda s: {**FIT, "Mega Over": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: "크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") or "크롭" in _nm(s) else "숏(엉덩이)"   # 26S 기장 칸은 TBA라 상품명 '크롭'으로 가름
    MAPS["design"] = lambda s: ("Harrington Jacket" if lab(s, "TYPE") == "Harrington" else "Chore Jacket" if lab(s, "TYPE") == "Work" else
                                "trucker jacket" if lab(s, "TYPE") == "Trucker" or "트러커" in _nm(s) else
                                "Zip-front Jacket" if "집업" in _nm(s) else "Blouson Jacket")
    FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Over"}   # 25S Comfortable 크롭 트러커(3FDKM0151)가 시장 레귤러에 가까움
    NOTE["fit"] = "MLB Over·Mega Over 핏은 여유(세미오버+), Comfortable 핏은 레귤러로 봅니다."
    NOTE["len"] = f"MLB {_SN.sales} 기장 칸이 비어 있어(TBA) Crop 기장이나 상품명에 '크롭'이 있으면 크롭(허리선), 나머지({_SN.base} Regular 포함)는 숏(엉덩이)으로 봅니다."
    NOTE["design"] = "MLB 데님 재킷 디자인은 종류 라벨과 상품명으로 나눴습니다. Trucker·상품명 트러커 = trucker jacket, Harrington = Harrington Jacket, Work = Chore Jacket, 상품명 집업 = Zip-front Jacket, 나머지 Blouson = Blouson Jacket."
# 12/21 DJ(다운 점퍼, FW 시범) — 기본 대응은 티셔츠용(classic t-shirt·jersey)이라 다운 어휘로 바꾼다. DJ는 FW에만 있어 28S 결과는 그대로.
# 넥(시장 라벨 없음)·소매(RED만, 모두 긴소매)·패턴(인스타 1건, 27F 그래픽 칸 전부 TBA)은 비교하지 않는다.
if ITEM == "DJ":
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("pattern", None)
    MAPS["fit"] = lambda s: {**FIT, "Mega Over": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: ("크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") else "미드(허벅지)" if lab(s, "LENGTH_NM") == "Mid"
                            else "롱(무릎+)" if lab(s, "LENGTH_NM") == "Long" else "숏(엉덩이)")
    MAPS["mat"] = lambda s: ("sherpa" if lab(s, "WEAVE") == "Sherpa" or re.search("후리스|플리스|쉐르파|셰르파|보아", _nm(s)) else
                            "corduroy" if "코듀로이" in _nm(s) else "velvet" if re.search("벨벳|벨로아|셔닐", _nm(s)) else
                            "plain_woven" if re.search("코튼|울 |울블렌드|트위드|헤링본", _nm(s)) else "nylon_shell")
    MAPS["design"] = lambda s: ("parka" if re.search("파카|사파리", _nm(s)) else
                               "puffer coat" if lab(s, "LENGTH_NM") in ("Long", "Mid") or re.search("롱|코트", _nm(s)) else "puffer jacket")
    FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Semi Over"}   # 27F 다운 주력 핏 = Semi Over
    NOTE["fit"] = "MLB Semi Over·Over 핏은 여유(세미오버+), Comfortable 핏은 레귤러, Slim은 슬림으로 봅니다."
    NOTE["len"] = "MLB Crop·Semi Crop 기장은 크롭(허리선), Mid는 미드(허벅지), Long은 롱(무릎+), Short는 숏(엉덩이)으로 봅니다."
    NOTE["mat"] = "MLB 다운 겉감은 Plain·Ripstop·Twill·Dobby 모두 나일론·폴리 셸이라 nylon_shell로 보고, 상품명에 후리스·셰르파가 있으면 sherpa, 코듀로이는 corduroy, 벨벳·셔닐은 velvet으로 봅니다."
    NOTE["design"] = "MLB 다운 디자인은 기장과 상품명으로 나눴습니다. 파카·사파리 = parka, Long·Mid 기장이나 상품명 롱·코트 = puffer coat, 나머지 = puffer jacket."
# 12/21 DV(다운 베스트, FW) — DJ와 같은 다운 어휘, 디자인은 시장 조끼 라벨(Puffer Vest 등). DV는 FW에만 있어 28S 결과는 그대로.
if ITEM == "DV" and _SN.fw:
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("pattern", None)
    MAPS["fit"] = lambda s: {**FIT, "Mega Over": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: ("크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") else "미드(허벅지)" if lab(s, "LENGTH_NM") == "Mid" else "숏(엉덩이)")
    MAPS["mat"] = lambda s: ("sherpa" if re.search("후리스|플리스|쉐르파|셰르파|보아", _nm(s)) else "corduroy" if "코듀로이" in _nm(s) else
                            "chunky_knit" if re.search("스웨터|케이블|니트", _nm(s)) else "nylon_shell")
    MAPS["design"] = lambda s: ("Fleece Vest" if re.search("후리스|플리스", _nm(s)) else "Utility Vest" if re.search("포켓|유틸리티", _nm(s)) else "Puffer Vest")
    FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Semi Over"}   # 27F 다운 베스트 RAW는 모두 Semi Over
    NOTE["fit"] = "MLB Semi Over·Over·Mega Over 핏은 여유(세미오버+), Comfortable 핏은 레귤러, Slim은 슬림으로 봅니다."
    NOTE["len"] = "MLB Crop·Semi Crop 기장은 크롭(허리선), Mid는 미드(허벅지), Short는 숏(엉덩이)으로 봅니다."
    NOTE["mat"] = "MLB 다운 베스트 겉감은 Plain·Ripstop·Twill 모두 나일론·폴리 셸이라 nylon_shell로 보고, 상품명에 코듀로이가 있으면 Corduroy, 스웨터·케이블·니트가 있으면 Chunky Knit로 봅니다."
    NOTE["design"] = "MLB 다운 베스트 디자인은 상품명으로 나눴습니다. 후리스·플리스 = Fleece Vest, 포켓·유틸리티 = Utility Vest, 나머지 = Puffer Vest."
# 12/21 PD(패딩 점퍼, FW) — DJ와 같은 다운 어휘. 27F RAW 6개가 모두 에어쉘 경량 패딩이라 퀼팅 이름은 Quilted Liner Jacket, 나머지는 puffer jacket. PD는 FW에만 있어 28S 결과는 그대로.
if ITEM == "PD" and _SN.fw:
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("pattern", None)
    MAPS["fit"] = lambda s: {**FIT, "Mega Over": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["len"] = lambda s: ("크롭(허리선)" if lab(s, "LENGTH_NM") in ("Crop", "Semi Crop") or "크롭" in _nm(s) else "미드(허벅지)" if lab(s, "LENGTH_NM") == "Mid" else "숏(엉덩이)")
    MAPS["mat"] = lambda s: ("sherpa" if re.search("후리스|플리스|쉐르파|셰르파|보아", _nm(s)) else "corduroy" if "코듀로이" in _nm(s) else "nylon_shell")
    MAPS["design"] = lambda s: "Quilted Liner Jacket" if re.search("퀼팅|퀼티드", _nm(s)) else "puffer jacket"
    FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Semi Over"}
    NOTE["fit"] = "MLB Semi Over·Over·Mega Over 핏은 여유(세미오버+), Comfortable·Regular 핏은 레귤러, Slim은 슬림으로 봅니다."
    NOTE["len"] = "MLB Crop·Semi Crop 기장이나 상품명에 '크롭'이 있으면 크롭(허리선), Mid는 미드(허벅지), 나머지는 숏(엉덩이)으로 봅니다."
    NOTE["mat"] = "MLB 패딩 겉감은 Ripstop·Plain 모두 나일론·폴리 셸(에어쉘)이라 Nylon Shell로 봅니다."
    NOTE["design"] = "MLB 패딩 점퍼 디자인은 상품명으로 나눴습니다. 퀼팅 = Quilted Liner Jacket, 나머지 = puffer jacket."
# 12/21 FD(플리스 점퍼, FW) — 기본 대응은 티셔츠용(classic t-shirt)이라 플리스 어휘로 바꾼다. 넥(RED만)·소매(RED만)·패턴(27F 그래픽 칸 비어 있음)은 비교하지 않는다. FD는 FW에만 있어 28S 결과는 그대로.
if ITEM == "FD" and _SN.fw:
    MAPS.pop("neck"); MAPS.pop("sleeve"); MAPS.pop("pattern", None)
    MAPS["fit"] = lambda s: {**FIT, "Mega Over": "여유(세미오버+)"}.get(lab(s, "FIT_INFO1"))
    MAPS["mat"] = lambda s: ("sherpa" if lab(s, "WEAVE") == "Sherpa" or re.search("쉐르파|셰르파|보아|덤블", _nm(s)) else
                            "fur" if lab(s, "SLOT2_NM") == "Fur" or re.search("퍼자켓|퍼 ?재킷|페이크 ?퍼|테디", _nm(s)) else "fleece")
    MAPS["design"] = lambda s: ("Fur Jacket" if lab(s, "SLOT2_NM") == "Fur" or re.search("퍼자켓|퍼 ?재킷|페이크 ?퍼", _nm(s)) else "Shirt Jacket" if re.search("셔켓|셔츠", _nm(s)) else "Hood Zip-up" if "후드" in _nm(s) else
                               "Zip-front Jacket" if "집업" in _nm(s) else "Snap-front Pullover" if re.search("스냅|풀오버|아노락", _nm(s)) else "Zip-front Jacket")
    FIT_BACK = {"슬림": "Slim", "레귤러": "Comfortable", "여유(세미오버+)": "Semi Over"}
    NOTE["fit"] = "MLB Semi Over·Over·Mega Over 핏은 여유(세미오버+), Comfortable 핏은 레귤러, Slim은 슬림으로 봅니다."
    NOTE["mat"] = "MLB 플리스 조직 Sherpa와 상품명 보아·덤블은 Sherpa, Micro Fleece·Jacquard fleece 같은 나머지 플리스는 Fleece, 상품명 퍼·테디는 Fur로 봅니다."
    NOTE["design"] = "MLB 플리스 점퍼 디자인은 상품명으로 나눴습니다. 페이크 퍼 = Fur Jacket, 셔켓 = Shirt Jacket, 후드 집업 = Hood Zip-up, 나머지 집업 = Zip-front Jacket."
# 12/21 PT FW(트레이닝 팬츠 27FW) — 27F RAW 조직은 FW 원단(Fleece·Velour·Brushed 계열)이고 핏에 Loose·Feminine Wide·Slim Flare가 있어 28S 대응표에 없는 값을 시장 라벨로 묶는다. PT_28S 결과는 그대로.
if ITEM == "PT" and _SN.fw:
    _PT_FW_MAT = {"Fleece": "fleece", "Polar Fleece": "fleece", "Fleece (Textured)": "fleece", "Bonding(Fleece)": "fleece", "Velour Fleece": "fleece",
                  "Fleece (Boucle)": "fleece", "Velboa": "fleece", "Velour": "velvet", "Rib": "ribbed_knit", "Fine Rib": "ribbed_knit",
                  "Jacquard": "jacquard", "Solid JQD": "jacquard", "RIB JAQUARD": "jacquard", "Waffle": "waffle", "Twill": "plain_woven"}
    MAPS["mat"] = lambda s: "velvet" if "벨벳" in _nm(s) else _PT_FW_MAT.get(lab(s, "WEAVE"), "jersey")   # French Terry·Double Knit·Brushed Interlock·Tricot = jersey
    MAPS["fit"] = lambda s: {**FIT_PT, "Loose": "여유(세미오버+)", "Feminine Wide": "여유(세미오버+)", "Mega Wide": "여유(세미오버+)", "Slim Flare": "슬림"}.get(lab(s, "FIT_INFO1"))
    NOTE["mat"] = "MLB Fleece·Polar Fleece·Velour Fleece·Velboa 등 기모 플리스 조직은 fleece, Velour와 상품명 벨벳은 velvet, Rib은 ribbed_knit, Jacquard 계열은 jacquard, French Terry·Double Knit·Brushed Interlock·Tricot은 jersey로 봅니다."
    NOTE["fit"] = "MLB Wide·Semi Wide·Curved Wide·Flare·Loose·Feminine Wide 핏은 여유(세미오버+), Straight·Comfortable은 레귤러, Slim Flare는 슬림으로 봅니다."
AXIS_KO ={"fit": "핏", "len": "기장", "mat": "조직", "neck": "넥", "sleeve": "소매", "design": "디자인", "pattern": "패턴", "color": "컬러"}
PAT_GROUP = {"breton_stripe": "stripe", "floral": "graphic_print", "cartoon": "graphic_print", "abstract": "graphic_print",
             "geometric": "graphic_print", "leopard": "graphic_print", "camouflage": "graphic_print", "plaid": "graphic_print"}


def norm(dist, axis=None):
    """라벨 비중을 합계 100으로 맞춘다(인스타·RED는 게시물 하나에 라벨이 여러 개라 합이 100을 넘음)."""
    d = Counter()
    for k, v in (dist or {}).items():
        if axis == "pattern":
            k = PAT_GROUP.get(k, k)
        if axis == "sleeve" and k in ("elbow_length", "three_quarter_length"):
            k = "wrist_length"   # 반팔이 아닌 소매는 긴팔 쪽으로 묶음
        if axis == "mat" and ITEM == "WJ" and k == "ripstop":
            k = "nylon_shell"   # 12/21 WJ: 립스탑은 나일론 셸 조직의 하나(MLB Ripstop도 nylon_shell로 봄)
        d[k] += v or 0
    t = sum(d.values())
    return {k: round(v * 100 / t, 1) for k, v in d.most_common()} if t else {}


if ITEM in ("DS", "SK"):   # 12/21 DS: 시장 디자인 표기 통일(A-line Skirt = A Line Skirt, Box Pleat Skirt = Pleated Skirt). 다른 품목 결과는 그대로. (12/21 SK도 같이 씀)
    _norm0 = norm
    _DS_ALIAS = {"A-line Skirt": "A Line Skirt", "Box Pleat Skirt": "Pleated Skirt"}

    def norm(dist, axis=None):
        d = {}
        for k, v in (dist or {}).items():
            k = _DS_ALIAS.get(k, k) if axis == "design" else k
            d[k] = d.get(k, 0) + (v or 0)
        return _norm0(d, axis)


# ---------- 시장 세 출처 ----------
CW = (P["market"].get("competitors") or {}).get("all_product_weighted") or {}
IG = P["sns"]["season"]
RD = ((P.get("red") or {}).get("season") or {})   # 12/21 RED 자료가 없는 품목(SWT 등)
SRC = {
    "경쟁사": {a: (CW.get(a) or {}).get("dist") for a in ("fit", "len", "mat", "color", "design")},
    "인스타": {a: (IG.get(a) or {}).get("dist") for a in ("len", "mat", "color", "design", "neck", "pattern")},   # 핏은 레귤러가 거의 안 붙어(0.9%) 제외
    "RED": {a: (RD.get(a) or {}).get("dist") for a in ("fit", "len", "mat", "color", "design", "neck", "pattern", "sleeve")},
}
SRC_N = {"경쟁사": {a: (CW.get(a) or {}).get("n") for a in CW}, "인스타": {a: (IG.get(a) or {}).get("labeled_posts") for a in IG},
         "RED": {a: (RD.get(a) or {}).get("labeled_posts") for a in RD if isinstance(RD.get(a), dict)}}

if ITEM in ("DS", "SK"):   # 12/21 DS: 인스타·RED 기장 라벨은 상의 기준(엉덩이·허벅지·무릎)이라 스커트 기장 비교에서 뺌 (12/21 SK도 같이 씀)
    SRC["인스타"]["len"] = None
    SRC["RED"]["len"] = None

# ---------- 12/22 ACC(용품): 시장 라벨(디자인·소재·컬러)로만 비교 — 핏·기장·넥·소매·패턴은 의류 라벨이라 쓰지 않는다 ----------
_CAX = "FIT_INFO1"
if _SN.acc:
    import scale as _SC
    _CAX = _SC.cell_axis(P)
    _ACC_MAT = {"Cotton": "plain_woven", "Corduroy": "corduroy", "Denim": "denim", "Nylon": "nylon_shell", "Polyester": "nylon_shell",
                "Goretex": "nylon_shell", "Fur": "fur", "Wool": "wool", "Mesh": "mesh", "Canvas": "canvas", "Suede": "suede"}

    def _acc_mat(s):
        v = lab(s, "SLOT3_NM")
        if v in _ACC_MAT:
            return _ACC_MAT[v]
        nm = _nm(s)
        for rx, k in (("코듀로이|골덴", "corduroy"), ("데님", "denim"), ("나일론|고어|폴리|우븐 ?나일론", "nylon_shell"), ("퍼|퍼지|플리스|보아", "fur"),
                      ("울|wool", "wool"), ("메쉬|매쉬", "mesh"), ("캔버스", "canvas"), ("스웨이드", "suede")):
            if re.search(rx, nm, re.I):
                return k
        return "plain_woven"

    def _acc_design(s):
        nm = _nm(s)
        if re.search("캠프|5패널|파이브", nm):
            return "Five-panel Cap"
        if re.search("러닝|러너", nm):
            return "Soft-Brim Running Cap"
        return "Dad Cap"
    MAPS = {"mat": _acc_mat, "design": _acc_design}
    NOTE = {"mat": "MLB 소재는 상품 기획 자료의 소재 칸(Cotton·Corduroy·Denim 등)을 시장 소재 라벨로 바꿨고, 칸이 비어 있으면 상품명(코듀로이·데님·나일론·퍼)으로, 그 밖은 plain_woven(면 트윌 같은 평직)으로 봅니다.",
            "design": "MLB 언스트럭처 볼캡은 상품명에 캠프캡이 있으면 Five-panel Cap, 러닝이 있으면 Soft-Brim Running Cap, 나머지는 Dad Cap으로 봅니다."}
    AXIS_KO = {**AXIS_KO, "mat": "소재"}
    RESIDUAL = RESIDUAL | {("mat", "plain_woven"), ("design", "Dad Cap")}   # 기본값(나머지 값) — 언스트럭처 볼캡 기본 원단·형태라 빈칸으로 보지 않음
    if ITEM == "SOX":   # 12/22 양말: MLB 디자인은 길이 칸으로 시장 디자인 라벨에 맞추고, 소재는 MLB 라벨(로고 기법·쿠션)로 시장 조직(ribbed·fine knit)을 가를 수 없어 뺀다(볼캡 결과 그대로)
        def _sox_design(s):
            v, nm = lab(s, _CAX), _nm(s)
            if re.search("루즈|슬라우치", nm):
                return "Slouch Socks"
            return {"Low": "Ankle Socks", "Fake Socks": "No-show Socks", "Knee": "Knee-high Socks"}.get(v, "Crew Socks")
        MAPS = {"design": _sox_design}
        NOTE = {"design": "MLB 양말 디자인은 길이 칸으로 나눴습니다. Low는 Ankle Socks, Fake Socks는 No-show Socks, Knee는 Knee-high Socks, 상품명에 루즈핏이 있으면 Slouch Socks, Mid·Crew·High는 Crew Socks로 봅니다. "
                          "MLB 양말 라벨에는 조직(골지·평편) 칸이 없어 소재는 비교하지 않았습니다."}
        RESIDUAL = RESIDUAL - {("mat", "plain_woven"), ("design", "Dad Cap")}
        for _src in SRC.values():   # 타이츠·레그워머는 양말이 아닌 다른 품목이라 시장 디자인 비중에서 뺀다(분류에 섞인 다른 품목은 자료 단계에서 제외)
            if _src.get("design"):
                _src["design"] = {k: v for k, v in _src["design"].items() if "Tights" not in k and k != "Leg Warmers"}
    if ITEM == "ETC":   # 12/22 기타 ACC(키링·참·헤어 소품): MLB 디자인은 상품명·대상 칸으로 시장 소품 라벨에 맞추고, 시장의 지갑·카드지갑·벨트·넥타이는 다른 품목이라 뺀다. 소재는 시장 소재가 가죽 소품 기준이라 비교하지 않는다(다른 품목 결과 그대로)
        def _etc_design(s):
            nm, tg = _nm(s), (lab(s, "SLOT2_NM") or "")
            if re.search("헤어 ?밴드|헤어밴드", nm):
                return "Headband"
            if re.search("스크런치", nm):
                return "Scrunchie"
            if re.search("반다나", nm):
                return "Bandana"
            if re.search("이어머프|볼끼", nm):
                return "Earmuffs"
            if tg == "Shoes" or re.search("슈레이스|듀브레", nm):
                return "Shoe Charm"
            if tg == "Cap" or re.search("볼캡|비니|크라운|바이저", nm):
                return "Cap Charm"
            return "Bag Charm"
        MAPS = {"design": _etc_design}
        NOTE = {"design": "MLB 기타 ACC 디자인은 상품명과 대상 칸으로 나눴습니다. 키링·참·인형 키링은 Bag Charm(시장의 Keyring·Belt Keychain도 Bag Charm에 합침), 볼캡·비니에 거는 핀·체인은 Cap Charm, 슈레이스·듀브레는 Shoe Charm, 헤어밴드·스크런치·반다나·이어머프는 그 이름 그대로 봅니다. "
                          "시장 라벨 중 지갑·카드지갑·가죽 케이스·벨트·넥타이는 다른 품목이라 비중에서 뺐고, 시장 소재 라벨은 가죽 소품 기준이라 소재는 비교하지 않았습니다."}
        RESIDUAL = RESIDUAL - {("mat", "plain_woven"), ("design", "Dad Cap")}
        _ETC_OUT = {"Wallet", "Card Holder", "Small Leather Case", "Waist Belt", "Chain Belt", "Corset Belt", "Necktie"}
        for _src in SRC.values():
            if _src.get("design"):
                _d0 = {k: v for k, v in _src["design"].items() if k not in _ETC_OUT}
                _bc = sum(_d0.pop(k, 0) or 0 for k in ("Keyring", "Belt Keychain"))   # 시장 Keyring·Belt Keychain은 MLB 키링과 같은 가방 걸이라 Bag Charm에 합친다
                if _bc:
                    _d0["Bag Charm"] = round((_d0.get("Bag Charm") or 0) + _bc, 1)
                _src["design"] = _d0
    if _SN.acc_group == "SHOES":   # 12/22 신발: MLB 디자인은 품목별 상품명 규칙, 소재는 갑피 소재 칸(SLOT2_NM)으로 시장 라벨에 맞춘다(볼캡·양말 결과 그대로)
        _SHOE_MAT = {"Synthetic Leather": "smooth_leather", "Leather": "smooth_leather", "Suede": "suede", "Mesh": "mesh", "Canvas/Cotton": "canvas",
                     "Canvas": "canvas", "Eva": "rubber", "EVA": "rubber", "Rubber": "rubber", "Denim": "denim", "Knit": "ribbed_knit"}

        def _shoe_mat(s):
            v = lab(s, "SLOT2_NM")
            if v in _SHOE_MAT:
                return _SHOE_MAT[v]
            nm = _nm(s)
            for rx, k in (("메쉬|매쉬", "mesh"), ("스웨이드", "suede"), ("캔버스|트윌", "canvas"), ("데님", "denim"), ("니트", "ribbed_knit"),
                          ("젤리", "rubber"), ("새틴", "satin"), ("레더|가죽|\\bLT\\b", "smooth_leather")):
                if re.search(rx, nm):
                    return k
            return "TBA"

        def _shoe_design(s):
            nm = _nm(s)
            if ITEM == "SNK":
                return "Sneakerina" if re.search("메리제인|플랫|발레", nm) else "High-top Sneaker" if re.search("하이", nm) else "Low-top Sneaker"
            if ITEM == "LNR":
                return "Skate Sneaker" if re.search("보드|스케이트", nm) else "High-top Sneaker" if re.search("하이", nm) else "Court Sneaker"
            if ITEM == "RUN":
                return "Trail Runner" if re.search("트레일|아웃도어", nm) else "Retro Runner"
            if ITEM == "SMS":
                return ("Flip-flop" if re.search("플립|쪼리", nm) else "Slide" if re.search("슬라이드", nm) else "Clog" if re.search("클로그", nm)
                        else "Strappy Sandal" if re.search("샌들", nm) else "Mule")
            return None
        MAPS = {"mat": _shoe_mat}
        if ITEM in ("SNK", "LNR", "RUN", "SMS"):
            MAPS["design"] = _shoe_design
        NOTE = {"mat": "MLB 소재는 상품 기획 자료의 갑피 소재 칸(Synthetic Leather = smooth_leather, Suede = suede, Mesh = mesh, Canvas/Cotton = canvas, Eva = rubber)을 시장 소재 라벨로 바꿨고, "
                       "칸이 비어 있거나 Other Fabric이면 상품명(메쉬·스웨이드·트윌·데님·니트·젤리·새틴·LT)으로, 그래도 모르면 TBA로 두고 비교에서 뺐습니다.",
                "design": {"SNK": "MLB 스니커즈 디자인은 상품명으로 나눴습니다. 메리제인·플랫 = Sneakerina, 하이 = High-top Sneaker, 나머지 = Low-top Sneaker.",
                           "LNR": "MLB 라이너 디자인은 상품명으로 나눴습니다. 보드 = Skate Sneaker, 하이 = High-top Sneaker, 나머지 = Court Sneaker.",
                           "RUN": "MLB 러너 디자인은 상품명으로 나눴습니다. 트레일·아웃도어 = Trail Runner, 나머지(위너 청키·커브 러너 등 패션 러너) = Retro Runner.",
                           "SMS": "MLB 썸머 슈즈 디자인은 상품명으로 나눴습니다. 플립 플랍 = Flip-flop, 슬라이드 = Slide, 샌들 = Strappy Sandal, 뮬·마스크(뒤축 없는 신발) = Mule."}.get(ITEM)}
        if "design" not in MAPS:   # 청키 등: 시장 디자인 라벨에 두꺼운 밑창(청키) 구분이 없어 디자인 비교를 하지 않는다
            NOTE["design"] = "시장 디자인 라벨에는 청키(두꺼운 밑창) 구분이 없어, 청키 디자인은 시장과 비교하지 않았습니다."
        RESIDUAL = (RESIDUAL - {("mat", "plain_woven"), ("design", "Dad Cap")}) | {("mat", "TBA")}
    if ITEM in ("SBC", "HAT", "BNE"):   # 12/22 모자(SBC·HAT·BNE): MLB 디자인을 언스트럭처 볼캡 기본값(Dad Cap) 대신 품목 모양으로 시장 디자인 라벨에 맞춘다(UBC·SOX 결과 그대로)
        def _hat_mat(s):
            v = lab(s, "SLOT3_NM")
            if v in _ACC_MAT:
                return _ACC_MAT[v]
            nm = _nm(s)
            for rx, k in (("코듀로이|골덴", "corduroy"), ("데님", "denim"), ("나일론|고어|폴리", "nylon_shell"), ("(?<!겨)울|wool", "wool"),
                          ("메쉬|매쉬", "mesh"), ("캔버스", "canvas"), ("스웨이드", "suede"), ("라탄|스트로|밀짚", "braided_straw")):
                if re.search(rx, nm, re.I):
                    return k
            return "plain_woven"
        if ITEM == "SBC":
            def _hat_design(s):
                return "Five-panel Cap" if re.search("캠프|5패널|파이브", _nm(s)) else "Baseball Cap"
            NOTE = {**NOTE, "design": "MLB 스트럭처 볼캡은 상품명에 캠프캡·5패널이 있으면 Five-panel Cap, 나머지는 Baseball Cap(앞판이 선 볼캡)으로 봅니다.",
                    "mat": NOTE["mat"].replace("(코듀로이·데님·나일론·퍼)", "(코듀로이·데님·나일론·울)")}
            _BASE_D = "Baseball Cap"
            MAPS = {"mat": _hat_mat, "design": _hat_design}
        elif ITEM == "HAT":
            def _hat_design(s):
                v, nm = (lab(s, _CAX) or ""), _nm(s)
                if re.search("썬캡|선캡|바이저", nm):
                    return "Visor"
                if v.startswith("Safari Hat"):
                    return "Wide-brim Sun Hat" if (v.endswith(" W") or "와이드" in nm) else "Boonie Hat"
                return "Bucket Hat"
            NOTE = {**NOTE, "design": "MLB 햇은 핏 칸으로 나눴습니다. Bucket Hat 칸은 Bucket Hat, Safari Hat W(와이드)는 Wide-brim Sun Hat, 나머지 Safari Hat은 Boonie Hat, 상품명에 썬캡·바이저가 있으면 Visor로 봅니다."}
            _BASE_D = "Bucket Hat"
            MAPS = {"mat": _hat_mat, "design": _hat_design}
        else:   # BNE: 비니 모양은 상품명(언커프·노 커프스·노립 = Uncuffed, 이어플랩 = Earflap, 바라클라바), 나머지는 Cuffed Beanie. 조직(립·파인·청키) 칸이 없어 소재는 비교하지 않는다
            def _hat_design(s):
                nm, nk = _nm(s), (lab(s, "NECK_TYPE") or "")
                if nk in ("No-Cuff", "Uncuff"):
                    return "Uncuffed Beanie"
                if nk == "Cuff":
                    return "Cuffed Beanie"
                if re.search("이어플랩|귀달이|트루퍼", nm):
                    return "Earflap Beanie"
                if re.search("바라클라바", nm):
                    return "Balaclava"
                if re.search("언커프|노 ?커프|노립", nm):
                    return "Uncuffed Beanie"
                return "Cuffed Beanie"
            NOTE = {"design": "MLB 비니 디자인은 접단 칸(NECK)이 Cuff면 Cuffed Beanie, No-Cuff·Uncuff면 Uncuffed Beanie로 보고, 그 밖(Animal·Pom·TBA)은 상품명으로 이어플랩은 Earflap Beanie, 노립·언커프는 Uncuffed Beanie, 나머지는 Cuffed Beanie로 봅니다. "
                              "MLB 비니 라벨의 소재 칸은 섬유(Wool Blend·Fleece·Fur·Acrylic)이고 조직(립·파인·청키) 칸이 없어, 시장 조직 라벨과는 비교하지 않았습니다."}
            _BASE_D = "Cuffed Beanie"
            MAPS = {"design": _hat_design}
        RESIDUAL = (RESIDUAL - {("design", "Dad Cap")}) | {("design", _BASE_D)}
    if ITEM in ("CRB", "HOB", "TOB", "POU", "BGX"):   # 12/22 가방(CRB·HOB·TOB·POU·BGX): MLB 디자인을 볼캡 기본값(Dad Cap) 대신 형태 칸(SLOT2_NM)·상품명으로 가방 디자인 라벨에 맞춘다(모자·양말·신발 결과 그대로)
        _BAG_MAT = {"Polyurethan": "smooth_leather", "PU": "smooth_leather", "Leather": "smooth_leather", "Nylon": "nylon_shell", "Polyester": "nylon_shell",
                    "Denim": "denim", "Canvas": "canvas", "Suede": "suede", "Jacquard": "jacquard", "Fleece": "fur", "Fur": "fur", "Mesh": "mesh"}

        def _bag_mat(s):
            v = lab(s, "SLOT3_NM")
            if v in _BAG_MAT:
                return _BAG_MAT[v]
            nm = _nm(s)
            for rx, k in (("데님", "denim"), ("나일론|폴리", "nylon_shell"), ("스웨이드|SD", "suede"), ("캔버스", "canvas"), ("자카드|JQD", "jacquard"),
                          ("보아|퍼|플리스", "fur"), ("PU|레더|가죽|엠보", "smooth_leather")):
                if re.search(rx, nm):
                    return k
            return "TBA"

        def _bag_design(s):
            v, nm = lab(s, "SLOT2_NM") or "", _nm(s)
            if ITEM == "CRB":
                return "Messenger Bag" if (v == "Messenger" or "메신저" in nm) else "Crossbody Bag"
            if ITEM == "HOB":
                if "숄더" in nm:
                    return "Shoulder Bag"
                if v == "Half Moon" or re.search("크레센트|문 ", nm + " "):
                    return "Crescent Bag"
                return "Hobo Bag"
            if ITEM == "TOB":
                if "버킷" in nm:
                    return "Bucket Bag"
                if v == "Duffle" or "보스턴" in nm:
                    return "Bowling Bag"
                if v == "Shopper" or "쇼퍼" in nm:
                    return "Shopper Tote"
                return "Tote Bag"
            if ITEM == "BGX":
                return "Backpack" if (v == "Backpack" or "백팩" in nm) else "Bucket Bag"
            return "Clip-on Pouch"   # POU: MLB 파우치는 모두 키링(고리에 거는 파우치)
        _BAG_NOTE = {"CRB": "MLB 크로스백은 형태 칸이 Messenger이면 Messenger Bag, 나머지는 Crossbody Bag으로 봅니다.",
                     "HOB": "MLB 호보백은 상품명에 숄더백이 있으면 Shoulder Bag, 형태 칸이 Half Moon이거나 상품명에 크레센트·문이 있으면 Crescent Bag, 나머지는 Hobo Bag으로 봅니다.",
                     "TOB": "MLB 토트백은 상품명에 버킷이 있으면 Bucket Bag, 형태 칸이 Duffle이면 Bowling Bag, Shopper이면 Shopper Tote, 나머지는 Tote Bag으로 봅니다.",
                     "BGX": "MLB 버킷백·백팩은 형태 칸이 Backpack이거나 상품명에 백팩이 있으면 Backpack, 나머지는 Bucket Bag으로 봅니다.",
                     "POU": "MLB 파우치는 모두 가방·열쇠고리에 거는 키링이라 Clip-on Pouch로 봅니다. MLB 파우치 라벨의 소재 칸은 종류(볼캡 파우치·미니백)라 시장 소재와는 비교하지 않았습니다."}
        NOTE = {"design": _BAG_NOTE[ITEM]}
        MAPS = {"design": _bag_design}
        if ITEM != "POU":
            MAPS["mat"] = _bag_mat
            NOTE["mat"] = "MLB 소재는 상품 기획 자료의 소재 칸(Polyurethan·PU = smooth_leather, Nylon·Polyester = nylon_shell, Denim = denim, Canvas = canvas, Suede = suede, Jacquard = jacquard)을 시장 소재 라벨로 바꿨고, 칸이 비어 있으면 상품명으로, 그래도 모르면 TBA로 두고 비교에서 뺐습니다."
        RESIDUAL = (RESIDUAL - {("mat", "plain_woven"), ("design", "Dad Cap")}) | {("mat", "TBA")}
    for _src in SRC.values():
        for _a in list(_src):
            if _a not in ("mat", "color", "design"):
                _src[_a] = None

# ---------- MLB 쪽 비중 ----------
def share(models, f):
    c = Counter(f(NY[m]) for m in models)
    t = sum(c.values())
    return {k: round(v * 100 / t, 1) for k, v in c.most_common()}, dict(c)


def color_share(models):
    c = Counter()
    for m in models:
        for x in COL["parts"].get(m, []):
            if (x.get("kor") or 0) + (x.get("chn") or 0) > 0:
                c[x["family"]] += 1
    t = sum(c.values())
    return {k: round(v * 100 / t, 1) for k, v in c.most_common()}, dict(c)


def sale_by(f):
    """26S 판매(cy_all) — 값별 판매 수량 비중과 판매율."""
    agg = defaultdict(lambda: [0.0, 0.0, 0])
    for s in CY:
        v = f(s)
        agg[v][0] += s.get("sale") or 0
        agg[v][1] += s.get("stor") or 0
        agg[v][2] += 1
    ts = sum(a[0] for a in agg.values())
    return {k: {"sale_pct": round(a[0] * 100 / ts, 1), "st": round(a[0] * 100 / a[1], 1) if a[1] else None, "n": a[2]} for k, a in agg.items()}


AVG_ST = round(sum(s.get("sale") or 0 for s in CY) * 100 / sum(s.get("stor") or 0 for s in CY), 1)

axes = {}
for ax in [a for a in ("fit", "len", "mat", "design", "neck", "pattern", "sleeve", "color") if a == "color" or a in MAPS]:
    if ax == "color":
        b, bn = color_share(BASE)
        s27, _ = color_share(list(NY))
        sale = {}
    else:
        b, bn = share(BASE, MAPS[ax])
        s27, _ = share(list(NY), MAPS[ax])
        sale = sale_by(MAPS[ax])
    mk = {src: norm(d.get(ax), ax) for src, d in SRC.items() if d.get(ax)}
    vals = list(dict.fromkeys([*b, *[k for d in mk.values() for k in d]]))
    rows = []
    for v in vals:
        r = {"value": v, "mlb28": b.get(v, 0.0), "mlb28_n": bn.get(v, 0), "mlb27": s27.get(v, 0.0),
             "sale26": sale.get(v), "mkt": {src: d.get(v, 0.0) for src, d in mk.items()}}
        hit = {src: round(m - r["mlb28"], 1) for src, m in r["mkt"].items() if m >= MKT_MIN and m - r["mlb28"] >= GAP_MIN}
        over = {src: round(r["mlb28"] - m, 1) for src, m in r["mkt"].items() if r["mlb28"] - m >= GAP_MIN}
        r["gap_src"], r["over_src"] = hit, over
        if (ax, v) in RESIDUAL:
            hit = {}
        r["status"] = ("기본값(비교 제외)" if (ax, v) in RESIDUAL else "빈칸" if len(hit) >= 2 else "빈칸 신호(한 출처)" if hit else
                       "MLB가 시장보다 많음" if len(over) >= 2 else "비슷함")
        rows.append(r)
    rows.sort(key=lambda r: -max([r["mlb28"], *r["mkt"].values()]))
    top = {src: list(d.items())[:3] for src, d in mk.items()}
    axes[ax] = {"axis_ko": AXIS_KO[ax], "rows": rows, "market_top": top, "note": NOTE.get(ax), "n_src": {s: SRC_N[s].get(ax) for s in mk}}

# ---------- 라이프스타일별(경쟁사 by_lifestyle, 상품 수 가중) ----------
BL = (P["market"].get("competitors") or {}).get("by_lifestyle") or {}
LS_MAP = {"Wellness": ("Wellness", lambda s: lab(s, "lifestyle") == "Wellness"),
          "Premium & Premium sports (Oldmoney)": ("Oldmoney", lambda s: lab(s, "lifestyle") == "Oldmoney"),
          "Sportive street": ("Sportive", lambda s: lab(s, "lifestyle") == "Sportive"),
          "Feminine": ("Street(WOMEN'S)", lambda s: lab(s, "lifestyle") == "Street" and lab(s, "gender") == "WOMEN'S"),
          "Sportive street#street": ("Street(UNISEX)", lambda s: lab(s, "lifestyle") == "Street" and lab(s, "gender") == "UNISEX")}
if ITEM in ("WJ", "DJ") or (ITEM in ("DV", "PD") and _SN.fw):   # 12/21 DV도 같음 · 12/21 WJ·DJ(FW 시범): Outdoor가 주력이고 경쟁사에도 Outdoor 라이프스타일 자료가 있어 비교 칸에 넣음
    LS_MAP["Outdoor"] = ("Outdoor", lambda s: lab(s, "lifestyle") == "Outdoor")
if "Sportive street" in BL:
    BL = {**BL, "Sportive street#street": BL["Sportive street"]}
if _SN.it28 == "DK" and CW:   # 12/21 DK: 경쟁사 Sportive street 데님 재킷 35개 중 33개가 Adidas(트랙 재킷 75.8%)라, MLB Street(UNISEX)(26S·25S 모두 트러커·워크·후드)는 경쟁사 전체(상품 수 가중)와 비교(다른 품목 그대로)
    BL = {**BL, "Sportive street#street": {"products": (CW.get("design") or {}).get("n"), **{a: CW[a] for a in ("fit", "len", "mat", "color", "design") if a in CW}}}
if _SN.acc:   # 12/22 ACC: 용품 성별 라벨은 Unisex 하나라 Street 를 여성·남녀 공용으로 나누지 않는다. Outdoor 도 비교 칸에 넣는다
    LS_MAP = {"Wellness": LS_MAP["Wellness"], "Premium & Premium sports (Oldmoney)": LS_MAP["Premium & Premium sports (Oldmoney)"],
              "Sportive street": LS_MAP["Sportive street"], "Outdoor": ("Outdoor", lambda s: lab(s, "lifestyle") == "Outdoor"),
              "Sportive street#street": ("Street", lambda s: lab(s, "lifestyle") == "Street")}
LS_MAP = {k: v for k, v in LS_MAP.items() if k in BL}   # 12/21 경쟁사 라이프스타일 자료가 없는 품목
if ITEM == "SK":   # 12/21 SK: 스커트는 모두 여성 모델이라 Street(UNISEX) 칸을 두지 않음
    LS_MAP.pop("Sportive street#street", None)
if ITEM == "ETC" and _SN.acc:   # 12/22 기타 ACC: 경쟁사 라이프스타일별 비중에도 물병·속옷·지갑·벨트 같은 다른 품목이 섞여 있어, 소품 라벨만 남기고 컬러(MLB other뿐)는 비교하지 않음(다른 품목 그대로)
    _ETC_KEEP = {"Bag Charm", "Keyring", "Belt Keychain", "Phone Charm", "Headband", "Claw Clip", "Barrette", "Snap Hair Clip", "Scrunchie", "Hair Tie", "Hair Bow",
                 "Bobby Pin", "Hair Clip", "Bandana", "Earmuffs"}
    for _cl in BL:
        _d = (BL[_cl].get("design") or {})
        if _d.get("dist"):
            _d0 = {k: v for k, v in _d["dist"].items() if k in _ETC_KEEP}
            _bc = sum(_d0.pop(k, 0) or 0 for k in ("Keyring", "Belt Keychain", "Phone Charm"))
            if _bc:
                _d0["Bag Charm"] = round((_d0.get("Bag Charm") or 0) + _bc, 1)
            BL[_cl] = {**BL[_cl], "design": {**_d, "dist": _d0}}
        BL[_cl] = {k: v for k, v in BL[_cl].items() if k != "color"}
ls_gaps = []
for cl, (ml, flt) in LS_MAP.items():
    sub = [m for m in BASE if flt(NY[m])]
    for ax in [a for a in ("fit", "len", "mat", "design", "color") if a == "color" or a in MAPS]:
        if ax == "color" and _SN.fw and not any(m in COL["parts"] for m in sub):
            continue   # 12/21 A2 FW: 이 라이프스타일에 선발주(컬러 발주) 모델이 없으면 MLB 컬러 비중을 알 수 없어 비교하지 않음
        mk = norm((BL[cl].get(ax) or {}).get("dist"), ax)
        b, bn = color_share(sub) if ax == "color" else share(sub, MAPS[ax])
        for v, m in mk.items():
            g = round(m - b.get(v, 0.0), 1)
            if ml == "Street(UNISEX)" and (ax, v) in (("len", "크롭(허리선)"), ("design", "Baby Tee")):
                continue   # 크롭·Baby Tee는 여성 모델이 있는 라이프스타일에만
            if m >= MKT_MIN and g >= GAP_MIN and (ax, v) not in RESIDUAL:
                # 두 번째 출처: 인스타·RED 전체에서도 같은 값이 10% 이상이면 확인
                conf = [s for s in ("인스타", "RED") if (norm(SRC[s].get(ax), ax) or {}).get(v, 0) >= MKT_MIN]
                ls_gaps.append({"comp_lifestyle": cl, "mlb_lifestyle": ml, "axis": ax, "value": v, "mkt": m, "mlb28": b.get(v, 0.0),
                                "mlb28_n": bn.get(v, 0), "n_models": len(sub), "gap": g, "confirm": conf,
                                "comp_products": BL[cl]["products"], "comp_top_fit": list(norm(BL[cl]["fit" if not _SN.acc else "design"]["dist"]).items())[0][0]})

# ---------- 추가 모델 ----------
SEASON_END = ((P["meta"].get("seasons") or {}).get("sales_week") or "2026-08-30") if _SN.fw else "2026-08-30"   # 26S 판매 시즌 끝(pack meta sales_week) · 12/21 A2 FW: 진행 중 시즌의 기준 주


def weekly(part):
    """첫 판매 주부터 26S 시즌 끝까지: 판매(25F 창 + 26S 창) ÷ 주수."""
    s = P["internal"]["style_color"]["styles"].get(part)
    out = {}
    if not s:
        return out
    if _SN.acc:   # 12/22 ACC: 연중 품번이라 첫 판매 주부터 세면 이전 시즌 판매가 섞인다 → 판매 시즌 창 판매 ÷ 창 주수(창 시작 또는 첫 판매 주 중 늦은 날부터)
        w0 = _SN.acc_win[0]
        for r in ("KOR", "CHN"):
            sale = sum(((c.get("windows") or {}).get(_SN.sales, {}).get(r, {}).get("sale") or 0) for c in s["colors"])
            f = [((c["regions"].get(r) or {}).get("first_sale_wk")) for c in s["colors"]]
            f = max([w0] + [min(x for x in f if x)] if any(f) else [w0])
            if not sale:
                continue
            n = max(1, round((dt.date.fromisoformat(SEASON_END) - dt.date.fromisoformat(f)).days / 7))
            out[r] = {"sale": int(sale), "weeks": n, "from": f, "to": SEASON_END, "per_wk": round(sale / n, 1),
                      "cap": int(round(sale / n * LEAD_WEEKS))}
        return out
    for r in ("KOR", "CHN"):
        sale = sum(((c.get("windows") or {}).get(w, {}).get(r, {}).get("sale") or 0) for c in s["colors"] for w in (_SN.prev_win, _SN.sales))
        f = [((c["regions"].get(r) or {}).get("first_sale_wk")) for c in s["colors"]]
        f = [x for x in f if x]
        if not sale or not f:
            continue
        f = min(f)
        n = max(1, round((dt.date.fromisoformat(SEASON_END) - dt.date.fromisoformat(f)).days / 7))
        out[r] = {"sale": int(sale), "weeks": n, "from": f, "to": SEASON_END, "per_wk": round(sale / n, 1),
                  "cap": int(round(sale / n * LEAD_WEEKS))}
    return out


def ref_model(ls, fit, ax, v, gender=None):
    def ok(s, lv):
        L = s["labels"]
        if lv >= 1 and ls and L.get("lifestyle") != ls.split("(")[0]:
            return False
        if lv >= 2 and fit and L.get("FIT_INFO1") != fit:
            return False
        if lv >= 3 and ax in MAPS and MAPS[ax](s) != v:
            return False
        if gender and L.get("gender") != gender:
            return False
        return True
    for lv in (3, 2, 1):
        c = [s for s in CY if ok(s, lv) and (s.get("stor") or 0) >= 300]
        if c:
            s = max(c, key=lambda s: s.get("sale") or 0)
            return {"part": s["part_cd"], "name": s["prdt_nm"], "img": s.get("img"), "st": s.get("st"), "sale": s.get("sale"),
                    "match": {3: "같은 칸·같은 값", 2: "같은 칸", 1: "같은 라이프스타일"}[lv]}
    return None


# ---------- 추가 묶음: 라이프스타일마다 하나 ----------
# 라이프스타일 빈칸(경쟁사 + 인스타·RED 확인 1곳 이상)을 모아 한 묶음으로: 핏 빈칸이 있으면 그 핏이 칸, 없으면 경쟁사 그 라이프스타일의 가장 많은 핏.
# 다른 축 빈칸(기장·디자인·조직)은 그 묶음의 사양. 모델 수 = 가장 큰 차이 × 그 라이프스타일 28S 모델 수 ÷ 100(1~3개).
# 전체 빈칸은 그 값의 비중이 MLB보다 높은 라이프스타일에만 붙이고, 어디서도 MLB가 이미 많으면 '라이프스타일 안에서는 이미 많음 → 추가 안 함'.
# 컬러 빈칸은 새 모델이 아니라 기존 모델의 컬러 추가로 따로 둔다.
by_ls = defaultdict(list)
for x in ls_gaps:
    if x["confirm"] and x["axis"] != "color":
        by_ls[x["mlb_lifestyle"]].append(x)
overall = []
for ax, A in axes.items():
    for r in A["rows"]:
        if r["status"] != "빈칸" or ax == "color":
            continue
        g = min(r["gap_src"].values())
        place = []
        for cl, (ml, flt) in LS_MAP.items():
            if ax not in ("fit", "len", "mat", "design"):
                continue
            if (ax, r["value"]) in (("len", "크롭(허리선)"), ("design", "Baby Tee")) and ml == "Street(UNISEX)":
                continue   # 크롭·Baby Tee는 여성 모델이 있는 라이프스타일에만
            mk = norm((BL[cl].get(ax) or {}).get("dist"), ax).get(r["value"], 0)
            sub = [m for m in BASE if flt(NY[m])]
            b, _ = share(sub, MAPS[ax])
            if mk - b.get(r["value"], 0) >= GAP_MIN:
                place.append((ml, mk, b.get(r["value"], 0)))
        if ax == "pattern":   # 경쟁사에 패턴 라벨이 없어 26S MLB 판매가 가장 많은 라이프스타일에 붙임
            c = Counter()
            for s_ in CY:
                if MAPS[ax](s_) == r["value"]:
                    c[lab(s_, "lifestyle")] += s_.get("sale") or 0
            if c:
                top = c.most_common(1)[0][0]
                ml_ = next((ml for cl, (ml, flt) in LS_MAP.items() if ml.split("(")[0] == top and (ml != "Street(WOMEN'S)" or ITEM == "SK")), top)   # 12/21 SK: Street는 모두 여성
                place.append((ml_, None, None))
        overall.append({"axis": ax, "value": r["value"], "gap": g, "gap_src": r["gap_src"], "mlb28": r["mlb28"], "mkt": r["mkt"],
                        "place": place, "result": ("라이프스타일에 붙임" if place else "라이프스타일 안에서는 MLB가 이미 많거나 같음 → 추가 안 함")})
        for ml, mk, b in place:
            by_ls[ml].append({"comp_lifestyle": "(전체)", "mlb_lifestyle": ml, "axis": ax, "value": r["value"], "mkt": mk, "mlb28": b,
                              "gap": g, "n_models": None, "confirm": list(r["gap_src"]), "from_overall": True})

LS_N = {ml: len([m for m in BASE if flt(NY[m])]) for cl, (ml, flt) in LS_MAP.items()}
LS_CL = {ml: cl for cl, (ml, _) in LS_MAP.items()}
adds = []
for ml, xs in by_ls.items():
    if _SN.acc and not LS_N.get(ml) and not any((s_.get("labels") or {}).get("lifestyle") == ml.split("(")[0] for s_ in CY):   # 12/22 용품 v2: 판매 모델도 기획 모델도 없는 라이프스타일엔 시장 추가를 두지 않는다(화면에 그 칸이 없음, ETC_28S Wellness 멈춤)
        continue
    cl = LS_CL[ml]
    fits = sorted([x for x in xs if x["axis"] == "fit"], key=lambda x: -x["gap"])
    if _SN.acc:   # 12/22 ACC: 시장에 핏 라벨이 없다 → 칸 값은 그 라이프스타일 판매 시즌 판매가 가장 많은 칸(볼캡 = 핏 코드)
        _cc = Counter()
        for s_ in CY:
            if lab(s_, "lifestyle") == ml.split("(")[0]:
                _cc[lab(s_, _CAX)] += s_.get("sale") or 0
        fitv = (_cc.most_common(1)[0][0] if _cc else "TBA")
    else:
        fitv = fits[0]["value"] if fits else list(norm(BL[cl]["fit"]["dist"]).items())[0][0]
    spec = {}
    for x in sorted(xs, key=lambda x: -x["gap"]):
        if x["axis"] != "fit" and x["axis"] not in spec:
            spec[x["axis"]] = x["value"]
    if ITEM == "SOX" and _SN.acc:   # 12/22 양말: 시장 디자인이 곧 길이라, 추가 칸의 길이는 디자인에서 정한다(Knee-high Socks → Knee 등, Crew Socks는 그대로)
        fitv = {"Knee-high Socks": "Knee", "Ankle Socks": "Low", "No-show Socks": "Fake Socks", "Crew Socks": "Crew"}.get(spec.get("design"), fitv)
    gmax = max(x["gap"] for x in xs)
    n = max(1, min(3, round(gmax * LS_N[ml] / 100)))
    fit = FIT_BACK.get(fitv) if not _SN.acc else fitv
    gender = "WOMEN'S" if ml == "Street(WOMEN'S)" else "UNISEX" if ml == "Street(UNISEX)" else None
    # 참고 모델: 같은 라이프스타일·핏, 사양이 많이 맞는 26S 모델(판매 많은 순)
    cands = []
    for s_ in CY:
        L = s_["labels"]
        if L.get("lifestyle") != ml.split("(")[0] or (gender and L.get("gender") != gender) or (s_.get("stor") or 0) < 300:
            continue
        sc = (1 if L.get(_CAX) == fit else 0) + 2 * sum(1 for ax, v in spec.items() if ax in MAPS and MAPS[ax](s_) == v)
        both = s_.get("kor_st") is not None and s_.get("chn_st") is not None
        key = (sc, both, (s_.get("st") or 0) >= AVG_ST, s_.get("sale") or 0)
        cands.append((key, s_))
    if ITEM == "ETC" and spec and not any(all(MAPS[ax](s_) == v for ax, v in spec.items() if ax in MAPS) for _, s_ in cands):   # 12/22 기타 ACC: 같은 라이프스타일에 같은 디자인(예: Bag Charm) MLB 모델이 없으면 다른 라이프스타일의 같은 디자인 모델을 참고로, 그것도 없으면 참고 없음(다른 품목 그대로)
        cands = [((0, s_.get("kor_st") is not None and s_.get("chn_st") is not None, (s_.get("st") or 0) >= AVG_ST, s_.get("sale") or 0), s_) for s_ in CY
                 if (s_.get("stor") or 0) >= 300 and all(MAPS[ax](s_) == v for ax, v in spec.items() if ax in MAPS)]
    cands.sort(key=lambda x: x[0], reverse=True)
    best = cands[0] if cands else None
    ref = None
    if best:
        s_ = best[1]
        ref = {"part": s_["part_cd"], "name": s_["prdt_nm"].strip(), "img": s_.get("img"), "st": s_.get("st"), "sale": s_.get("sale"),
               "fit": s_["labels"].get(_CAX), "match_score": best[0][0],
               "spec_match": {ax: MAPS[ax](s_) for ax in spec if ax in MAPS}}
    w, ref_by_region = {}, {}
    for r in ("KOR", "CHN"):
        for key, s_ in cands:
            ww = weekly(s_["part_cd"]).get(r)
            if ww:
                w[r] = {**ww, "part": s_["part_cd"], "name": s_["prdt_nm"].strip(), "st": s_.get("st")}
                break
    adds.append({"lifestyle": ml, "fit": fit, "fit_market": fitv, "spec": spec, "n": n, "gap_max": gmax, "n_ls": LS_N[ml],
                 "rule": f"가장 큰 차이 {gmax}%p × {ml} {_SN.plan} 모델 {LS_N[ml]}개 ÷ 100 → {n}개(1~3개 제한)",
                 "gaps": xs, "ref": ref, "ref_weekly": w,
                 "trial": {r: {"per_model": v["cap"], "total": v["cap"] * n} for r, v in w.items()}})

if ITEM in ("SK", "JP"):   # 12/21 SK·JP: 붙일 자리는 있었지만 시장 추가 묶음 사양에 들어가지 않은 라벨(sheath skirt 등)을 '넣었습니다'로 쓰지 않게(다른 품목 그대로)
    _used = {(k, v) for a_ in adds for k, v in a_["spec"].items()} | {("fit", a_["fit_market"]) for a_ in adds}
    for o in overall:
        if o["result"] == "라이프스타일에 붙임" and (o["axis"], o["value"]) not in _used:
            o["result"] = "붙일 라이프스타일은 있었지만, 시장 추가 묶음에는 같은 라이프스타일에서 시장과 차이가 더 큰 라벨을 먼저 넣어 이 라벨은 넣지 않았습니다."

color_adds = []
for r in axes["color"]["rows"]:
    if r["status"] == "빈칸":
        color_adds.append({"value": r["value"], "mlb28": r["mlb28"], "mkt": r["mkt"], "gap_src": r["gap_src"]})
for x in ls_gaps:
    if x["axis"] == "color" and x["confirm"]:
        color_adds.append({"value": x["value"], "lifestyle": x["mlb_lifestyle"], "mlb28": x["mlb28"], "mkt": {"경쟁사(" + x["comp_lifestyle"] + ")": x["mkt"]}, "confirm": x["confirm"]})
if (ITEM in ("PT", "WP", "SK", "DP", "HD", "MT", "SWT", "TS") or _SN.acc) and _SN.fw and not any(m in COL["parts"] for m in BASE):   # 12/22 ACC FW 도 같음   # 12/21 PT·WP·SK·DP FW: 27F 선발주(컬러 발주) 모델이 하나도 없으면 MLB 컬러 비중이 모두 0이라 컬러 비교·컬러 후보를 두지 않음(28S·다른 품목 그대로)
    axes.pop("color", None)
    color_adds = []
if ITEM == "ETC" and _SN.acc and "color" in axes and all(r["value"] == "other" for r in axes["color"]["rows"] if (r.get("mlb28") or 0) > 0):   # 12/22 기타 ACC: MLB 컬러가 모두 other(멀티·소재색)라 시장 컬러와 비교하지 않음(다른 품목 그대로)
    axes.pop("color", None)
    color_adds = []

# ---------- 3단계 DNA 점검 ----------
TEXTURE = {"Jacquard", "Rib", "Pointelle", "Waffle", "Double Knit"}
NEUTRAL = {"cream", "beige", "brown", "navy", "white"}
WELL_COL = {"pink", "beige", "brown"}
s26 = {r["value"]: r for r in P["internal"]["axes"][0]["rows"]} if False else None


def colors_of(m):
    return [x for x in COL["parts"].get(m, []) if (x.get("kor") or 0) + (x.get("chn") or 0) > 0]


FW_SKIP_DNA = {"Slim 핏", "Rib 또는 기능"}   # 12/22 S/S Wellness 기준(Slim·Rib·Cool Touch) — FW에서는 판정하지 않음
FW_SKIPPED = {}
DJ_FLAT = {None, "TBA", "Plain", "Ripstop", "Plain(RP)", "Plain (RP)", "Plain (Tube)", "Interlock (RP)"}
dna = []
for m in BASE:
    s = NY[m]; L = s["labels"]; ls = L.get("lifestyle")
    cols = colors_of(m)
    q = sum((x["kor"] or 0) + (x["chn"] or 0) for x in cols) or 1
    chk = []
    if ls == "Oldmoney" and ITEM == "SWT":   # 12/21 스웨터는 모두 니트 조직 — Plain·Etc 만 조직감 없음, 그래픽 크기 칸이 없어 그래픽 세부로 본다(톤톤 Monogram Aop 는 무그래픽과 같게 봄)
        chk.append(("조직감", L.get("WEAVE") not in (None, "TBA", "Plain", "Etc"), L.get("WEAVE")))
        chk.append(("작은 로고·무그래픽", L.get("GRAPHIC_DETAIL") in ("Front Small Logo", "Front Small Letter/Graphic") or L.get("GRAPHIC") == "Monogram Aop", f"{L.get('GRAPHIC')} · {L.get('GRAPHIC_DETAIL')}"))
    if ls == "Oldmoney" and ITEM != "SWT":
        chk.append(("조직감", (L.get("WEAVE") not in (None, "TBA", "Plain")) if ITEM in ("WP", "SM", "SK") else L.get("WEAVE") in (TEXTURE | {"Crochet"} if ITEM == "SP" else TEXTURE), L.get("WEAVE")))   # 12/21 SP: 크로셰(Crochet)도 조직감   # 12/21 WP·SM 우븐: Twill·Dobby·시어서커 등 Plain 아닌 조직을 조직감으로 봄
        if ITEM not in ("PT", "WP", "SM", "SP", "SK"):   # PT·WP·SM·SP(12/21)는 그래픽 라벨이 비어 있어 로고 크기를 점검하지 않음 · SK(12/21)도 27S 그래픽 칸이 TBA
          chk.append(("작은 로고·무그래픽", L.get("GFX_SIZE") == "Small" or (L.get("GRAPHIC") == "Monogram Aop" and L.get("WEAVE") == "Jacquard"), f"{L.get('GRAPHIC')} · {L.get('GFX_SIZE')}"))
    if ls == "Oldmoney":
        nq = sum((x["kor"] or 0) + (x["chn"] or 0) for x in cols if x["family"] in NEUTRAL)
        chk.append(("뉴트럴 컬러", nq * 100 / q >= 50, f"cream·beige·brown·navy·white 발주 비중 {round(nq * 100 / q, 1)}%"))
    elif ls == "Wellness":
        if ITEM not in ("PT", "WP", "SM", "SP", "SK"):   # SK(12/21) 스커트에는 Slim 핏 값이 없음 · SP(12/21)도 SM처럼 핏 칸에 기장 값이 섞여 Slim 기준을 쓰지 않음 · 팬츠(PT·WP) Wellness는 Flare·Curved Wide가 주력이라 Slim 기준을 쓰지 않음 · SM(12/21)은 핏 칸에 기장 값이 섞여 Slim 기준을 쓰지 않음
            chk.append(("Slim 핏", L.get("FIT_INFO1") == "Slim", L.get("FIT_INFO1")))
        chk.append(("Rib 또는 기능", L.get("WEAVE") == "Rib" or L.get("FUNCTION_G") not in (None, "기능 없음"), f"{L.get('WEAVE')} · {L.get('FUNCTION_G')}"))
        wq = sum((x["kor"] or 0) + (x["chn"] or 0) for x in cols if x["family"] in WELL_COL)
        chk.append(("pink·beige·brown 컬러 있음", wq > 0, f"발주 비중 {round(wq * 100 / q, 1)}%"))
    elif ls == "Street":
        bad = L.get("GRAPHIC_DETAIL") == "Front Graphic" or L.get("GFX_SIZE") == "Graphic·Lettering(중형)"
        chk.append(("Front Graphic·중형 그래픽 아님", not bad, f"{L.get('GRAPHIC_DETAIL')} · {L.get('GFX_SIZE')}"))
    if ITEM == "DP" and ls == "Oldmoney":   # 12/21 DP 데님: 모두 Twill 계열이라 Slub·자카드를 조직감으로, 그래픽 크기 칸이 없어 그래픽 칸(Small & Medium Logo)으로, 데님 기본색 blue도 뉴트럴로 봄
        nq = sum((x["kor"] or 0) + (x["chn"] or 0) for x in cols if x["family"] in NEUTRAL | {"blue"})
        chk = [("조직감", L.get("WEAVE") in ("Slub", "Jacquard", "JACQUARD(BROKEN TWILL)"), L.get("WEAVE")),
               ("작은 로고·무그래픽", L.get("GRAPHIC") == "Small & Medium Logo", L.get("GRAPHIC")),
               ("뉴트럴 컬러", nq * 100 / q >= 50, f"blue·cream·beige·brown·navy·white 발주 비중 {round(nq * 100 / q, 1)}%")]
    if ITEM == "JP" and ls == "Oldmoney":   # 12/21 JP 점퍼: 그래픽 크기 칸이 비어 그래픽 칸(Small & Medium Logo)으로, 조직감은 Twill·Jacquard(KNIT는 신세틱 레더에 붙은 값이라 조직감으로 보지 않음)
        chk[0] = ("조직감", L.get("WEAVE") in ("Twill", "Jacquard"), L.get("WEAVE"))
        chk[1] = ("작은 로고·무그래픽", L.get("GRAPHIC") == "Small & Medium Logo" or (L.get("GRAPHIC") == "Monogram Aop" and L.get("WEAVE") == "Jacquard"), L.get("GRAPHIC"))
    if ITEM == "DK" and _SN.fw and ls == "Oldmoney":   # 12/21 DK FW 데님 재킷: 기본 조직이 Twill이라 JQD·Jacquard·CORDUROY·Slub를 조직감으로 보고, 조직 미입력(TBA)은 점검에서 뺀다(다른 품목 그대로)
        chk = [("조직감", L.get("WEAVE") in ("JQD", "Jacquard", "CORDUROY", "Slub"), L.get("WEAVE")) if c[0] == "조직감" else c
               for c in chk if not (c[0] == "조직감" and L.get("WEAVE") in (None, "TBA"))]
    if _SN.fw:   # 12/21 A2 FW: 27F RAW에 아직 비어 있는 칸(선발주 없는 모델의 컬러·그래픽 TBA)은 '다름'으로 세지 않고 점검에서 뺀다
        chk = [c for c in chk if not (c[0] in ("뉴트럴 컬러", "pink·beige·brown 컬러 있음") and not cols) and not (c[0] == "작은 로고·무그래픽" and str(c[2]).startswith("TBA"))]
    if ITEM == "DJ":   # 12/21 DJ 다운: 겉감 Plain·Ripstop이 아닌 조직(Twill·Dobby·Ottoman·Jacquard 등)을 조직감으로, 기능은 FUNCTION 칸(발수·방풍 등)으로 본다
        chk = [(("조직감", L.get("WEAVE") not in DJ_FLAT, L.get("WEAVE")) if c[0] == "조직감" else
                ("Rib 또는 기능", L.get("FUNCTION") not in (None, "TBA", ""), L.get("FUNCTION")) if c[0] == "Rib 또는 기능" else c) for c in chk]
    if ITEM in ("DV", "PD") and _SN.fw:   # 12/21 DV 다운 베스트: 조직감 = Plain·Ripstop 아닌 겉감 또는 상품명 코듀로이·케이블·스웨터, 기능 = FUNCTION 칸(X = 기능 없음)
        chk = [(("조직감", L.get("WEAVE") not in DJ_FLAT or bool(re.search("코듀로이|케이블|스웨터", _nm(s))), L.get("WEAVE")) if c[0] == "조직감" else
                ("Rib 또는 기능", L.get("FUNCTION") not in (None, "TBA", "", "X"), L.get("FUNCTION")) if c[0] == "Rib 또는 기능" else c) for c in chk]
    if _SN.fw:   # 12/22 FW 공통: 여름(S/S) DNA 기준(Wellness Slim 핏·Rib 또는 Cool Touch 기능)은 FW에서 판정하지 않는다 — 판정에서 뺀 기준은 gap dna_fw_skipped 에 남김
        for c in chk:
            if c[0] in FW_SKIP_DNA:
                FW_SKIPPED[f"{ls} · {c[0]}"] = FW_SKIPPED.get(f"{ls} · {c[0]}", 0) + 1
        chk = [c for c in chk if c[0] not in FW_SKIP_DNA]
    if _SN.acc:   # 12/22 ACC: 의류 DNA 사양(조직감·로고 크기·Slim 핏·Rib·Front Graphic)은 용품에 쓰지 않고, 라이프스타일 컬러 기준만 남긴다
        chk = [c for c in chk if c[0] in ("뉴트럴 컬러", "pink·beige·brown 컬러 있음") and cols]
    func = L.get("FUNCTION_G") not in (None, "기능 없음") if ITEM != "DJ" else L.get("FUNCTION") not in (None, "TBA", "")
    if (ITEM in ("DV", "PD") and _SN.fw) or _SN.fw or _SN.acc:   # 12/22 FW 공통: FW 팩은 RAW FUNCTION 칸만 있다 — X·TBA·빈 값은 기능 없음(DJ가 X를 기능 있음으로 세던 문제 수정)
        func = L.get("FUNCTION") not in (None, "TBA", "", "X")
    dna.append({"code": m, "name": s.get("prdt_nm", "").strip(), "img": s.get("img"), "lifestyle": ls, "fit": L.get("FIT_INFO1"),
                "checks": [{"item": a, "ok": b, "value": c} for a, b, c in chk], "function": func, "function_g": L.get("FUNCTION_G"),
                "qty28": ROWS[m]})

# 26S 판매에서 각 DNA 기준 값의 판매율(근거)
def st_of(flt):
    c = [s for s in CY if flt(s)]
    sa = sum(s.get("sale") or 0 for s in c); so = sum(s.get("stor") or 0 for s in c)
    return {"n": len(c), "st": round(sa * 100 / so, 1) if so else None}


dna_ev = {
    "Oldmoney 조직감": st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and (lab(s, "WEAVE") not in ("TBA", "Plain", "Etc") if ITEM == "SWT" else lab(s, "WEAVE") in TEXTURE)),
    "Oldmoney Single Jersey": st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and lab(s, "WEAVE") == "Single Jersey"),
    "Wellness Slim": st_of(lambda s: lab(s, "lifestyle") == "Wellness" and lab(s, "FIT_INFO1") == "Slim"),
    "Wellness Slim 아님": st_of(lambda s: lab(s, "lifestyle") == "Wellness" and lab(s, "FIT_INFO1") != "Slim"),
    "Street Front Graphic·중형": st_of(lambda s: lab(s, "lifestyle") == "Street" and (lab(s, "GRAPHIC_DETAIL") == "Front Graphic" or lab(s, "GFX_SIZE") == "Graphic·Lettering(중형)")),
    "Street 그 밖": st_of(lambda s: lab(s, "lifestyle") == "Street" and not (lab(s, "GRAPHIC_DETAIL") == "Front Graphic" or lab(s, "GFX_SIZE") == "Graphic·Lettering(중형)")),
    "기능 없음": st_of(lambda s: lab(s, "FUNCTION_G") == "기능 없음"),
    "기능 있음": st_of(lambda s: lab(s, "FUNCTION_G") not in ("TBA", "기능 없음")),
    "Oldmoney 작은 로고": st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and lab(s, "GFX_SIZE") == "Small"),
}
if ITEM == "JP":   # 12/21 JP: 위 DNA 점검과 같은 기준으로 26S 근거를 다시 계산(다른 품목 그대로)
    dna_ev["Oldmoney 조직감"] = st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and lab(s, "WEAVE") in ("Twill", "Jacquard"))
    dna_ev["Oldmoney 작은 로고"] = st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and lab(s, "GRAPHIC") == "Small & Medium Logo")
if ITEM == "DJ":   # 12/21 DJ: 위 DNA 점검과 같은 기준(조직감 = Plain·Ripstop 아닌 겉감, 기능 = FUNCTION 칸)으로 26F 근거
    dna_ev["Oldmoney 조직감"] = st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and lab(s, "WEAVE") not in DJ_FLAT)
    dna_ev["기능 없음"] = st_of(lambda s: lab(s, "FUNCTION") in ("TBA", "X"))   # 12/22 X = 기능 없음
    dna_ev["기능 있음"] = st_of(lambda s: lab(s, "FUNCTION") not in ("TBA", "X"))
if _SN.fw and ITEM not in ("DJ", "DV", "PD"):   # 12/22 FW 공통: FW 팩에는 FUNCTION_G 가 없어 기능 근거가 비었다 → RAW FUNCTION 칸(X·TBA = 기능 없음)
    dna_ev["기능 없음"] = st_of(lambda s: lab(s, "FUNCTION") in ("TBA", "X"))
    dna_ev["기능 있음"] = st_of(lambda s: lab(s, "FUNCTION") not in ("TBA", "X"))
if ITEM in ("DV", "PD") and _SN.fw:   # 12/21 DV: 위 DNA 점검과 같은 기준으로 26F 근거
    dna_ev["Oldmoney 조직감"] = st_of(lambda s: lab(s, "lifestyle") == "Oldmoney" and (lab(s, "WEAVE") not in DJ_FLAT or bool(re.search("코듀로이|케이블|스웨터", _nm(s)))))
    dna_ev["기능 없음"] = st_of(lambda s: lab(s, "FUNCTION") in ("TBA", "X"))
    dna_ev["기능 있음"] = st_of(lambda s: lab(s, "FUNCTION") not in ("TBA", "X"))
fn27 = round(sum(1 for m in NY if lab(NY[m], "FUNCTION_G") not in ("TBA", "기능 없음")) * 100 / len(NY), 1) if ITEM != "DJ" else round(sum(1 for m in NY if lab(NY[m], "FUNCTION") != "TBA") * 100 / len(NY), 1)
if _SN.fw:   # 12/22 FW 공통(옛 DV·PD만): X·TBA = 기능 없음
    fn27 = round(sum(1 for m in NY if lab(NY[m], "FUNCTION") not in ("TBA", "X")) * 100 / len(NY), 1)
if _SN.acc:   # 12/22 ACC: 용품 팩은 RAW FUNCTION 칸(X·TBA = 기능 없음)
    fn27 = round(sum(1 for m in NY if lab(NY[m], "FUNCTION") not in ("TBA", "X")) * 100 / len(NY), 1)
fn28 = round(sum(1 for d in dna if d["function"]) * 100 / len(dna), 1) if dna else 0.0   # 12/22 신발 SNK FW: 27F RAW 라이프스타일이 모두 TBA면 기본 구성이 비어 0으로 나눔 → 0(다른 품목 그대로)
om_plain = [d["code"] for d in dna if d["lifestyle"] == "Oldmoney" and any(c["item"] == "작은 로고·무그래픽" and c["ok"] for c in d["checks"])
            and any(c["item"] == "뉴트럴 컬러" and c["ok"] for c in d["checks"])]
dna_sum = {
    "fail_by_item": Counter(f"{d['lifestyle']} · {c['item']}" for d in dna for c in d["checks"] if not c["ok"]),
    "models_by_ls": Counter(d["lifestyle"] for d in dna),
    "no_function": [d["code"] for d in dna if not d["function"]],
    "function_pct": {f"{_SN.base}": fn27, f"{_SN.plan} 기본": fn28},
    "oldmoney_plain_neutral": om_plain,
    "oldmoney_small_logo": [d["code"] for d in dna if d["lifestyle"] == "Oldmoney" and NY[d["code"]]["labels"].get("GFX_SIZE") == "Small"],
    "evidence_26s": dna_ev,
}
if _SN.fw:
    dna_sum["fw_skipped"] = FW_SKIPPED   # 12/22 FW에서 판정하지 않은 S/S DNA 기준과 그 기준에 걸렸을 모델 수
if ITEM == "JP":
    dna_sum["oldmoney_small_logo"] = [d["code"] for d in dna if d["lifestyle"] == "Oldmoney" and NY[d["code"]]["labels"].get("GRAPHIC") == "Small & Medium Logo"]

adds_nosize = [x for x in adds if not x["trial"]] if _SN.it28 != "TS" else []
adds = [x for x in adds if x["trial"]] if _SN.it28 != "TS" else adds   # 12/20: 참고 모델이 없어 시험 물량을 못 정하는 묶음은 후보로만
if _SN.it28 == "DS":   # 12/21 DS: 모델이 모두 Street(WOMEN'S)라 다른 라이프스타일 컬러 후보는 빼고, 추가하지 않은 빈칸(롱 기장 Column Skirt)은 이유를 적는다(다른 품목 그대로)
    color_adds = [c for c in color_adds if c.get("lifestyle") in (None, "Street(WOMEN'S)")]
    for o in overall:
        if o["axis"] == "fit" and o["value"] == "레귤러":
            o["result"] = "Street × A Line 시험 모델로 넣었습니다(A Line은 레귤러로 봅니다, 이 PART 끝의 시장 추가 모델 카드)."
        if o["axis"] == "design" and o["value"] == "Column Skirt":
            o["result"] = f"롱 기장 디자인이라 넣지 않았습니다. MLB Long 기장 판매율이 {_SN.sales}·{_SN.ly} 모두 DS 평균보다 낮았습니다."
if _SN.it28 == "DK":   # 12/21 DK: MLB 데님 재킷은 26S·25S·27S 모두 Street라 다른 라이프스타일 후보·컬러 후보는 빼고, 전체 빈칸이 어느 시험 모델에 들어갔는지 적는다(다른 품목 그대로)
    adds_nosize = [x for x in adds_nosize if x["lifestyle"].startswith("Street")]
    color_adds = [c for c in color_adds if c.get("lifestyle") is None or c["lifestyle"].startswith("Street")]
    _dk_res = {("fit", "레귤러"): "Street(UNISEX) 시험 모델을 Comfortable 핏 trucker jacket으로 넣었습니다(Comfortable은 레귤러로 봅니다).",
               ("len", "크롭(허리선)"): "Street(WOMEN'S) 시험 모델을 크롭 기장 trucker jacket으로 넣었습니다.",
               ("design", "trucker jacket"): "Street(WOMEN'S)·Street(UNISEX) 시험 모델 2개를 모두 trucker jacket으로 넣었습니다."}
    for o in overall:
        if (o["axis"], o["value"]) in _dk_res:
            o["place"] = [p_ for p_ in o["place"] if p_[0].startswith("Street")]
            o["result"] = _dk_res[(o["axis"], o["value"])]
        elif not o["place"]:
            o["result"] = "시장 전체에서는 빈칸이지만 경쟁사 라이프스타일마다 비중이 10% 미만이라 넣지 않았습니다."
adds_dropped = []
acc_signal = []
if _SN.acc:   # 12/22 ACC 제안 방향 2(시장에 있는데 MLB 구성에 없는 상품): 한 출처에서만 10% 이상인 소재·디자인 값은 시장 추가(두 출처 규칙)에 들지 않으므로
    #            '신호'로 따로 둔다. 시험 물량 상한 = 같은 값의 판매 시즌 MLB 모델(없으면 넣지 않음)의 지역 창 판매 ÷ 창 주수 × 리드타임 주수
    for ax in ("mat", "design"):
        for r in (axes.get(ax) or {}).get("rows") or []:
            if r["status"] != "빈칸 신호(한 출처)" or (ax, r["value"]) in RESIDUAL:
                continue
            src, mk = max(r["gap_src"].items(), key=lambda kv: kv[1])
            refs = sorted([s_ for s_ in CY if MAPS[ax](s_) == r["value"] and (s_.get("stor") or 0) >= 300], key=lambda s_: -(s_.get("sale") or 0))
            ref = refs[0] if refs else None
            w = weekly(ref["part_cd"]) if ref else {}
            acc_signal.append({"axis": ax, "value": r["value"], "src": src, "mkt": r["mkt"].get(src), "mlb28": r["mlb28"], "mkt_all": r["mkt"],
                               "ref": ({"part": ref["part_cd"], "name": ref["prdt_nm"].strip(), "img": ref.get("img"), "st": ref.get("st"), "sale": ref.get("sale"),
                                        "lifestyle": lab(ref, "lifestyle"), "cell": lab(ref, _CAX), "kor_st": ref.get("kor_st"), "chn_st": ref.get("chn_st")} if ref else None),
                               "ref_weekly": w, "trial": {rr: {"per_model": v["cap"], "total": v["cap"]} for rr, v in w.items()},
                               "rule": f"한 출처({src})에서만 시장 비중 10% 이상 · MLB {_SN.plan} 기본 구성 {r['mlb28']}% → 시장 추가(두 출처)에 들지 않아 신호. 시험 상한 = 참고 모델 판매 시즌 창 판매 ÷ 주수 × 리드타임 {LEAD_WEEKS}주"})
if ITEM == "PD" and _SN.fw:   # 12/21 PD FW: 시장 추가 칸과 같은 라이프스타일·핏·기장의 27F RAW 모델이 이미 3개 이상이면 'MLB에 없던 구성'이 아니라 추가하지 않고 기록만 남긴다(다른 품목 그대로)
    _same = lambda a: [m for m in NY if lab(NY[m], "lifestyle") == a["lifestyle"] and MAPS["fit"](NY[m]) == a["fit_market"] and all(MAPS[k](NY[m]) == v for k, v in (a.get("spec") or {}).items() if k in MAPS)]
    adds_dropped = [dict(a, same_raw=_same(a)) for a in adds if len(_same(a)) >= 3]
    adds = [a for a in adds if len(_same(a)) < 3]
out = {"stem": STEM, "adds_nosize": adds_nosize, "n28_base": N28, "lead_weeks": LEAD_WEEKS, "lead_note": (f"{_SN.type1} 리드타임 주수 {LEAD_WEEKS}주(용품 {_SN.acc_group} 목표 재고 주수, 사용자 12/7 확정)" if _SN.acc else f"{ITEM} 리드타임 주수는 확인 필요(임시 12주)"),
       "rules": {"mkt_min": MKT_MIN, "gap_min": GAP_MIN, "sources": list(SRC), "deferred": "무신사·티몰은 담당 에이전트 작업 뒤 추가"},
       "avg_st26": AVG_ST, "axes": axes, "ls_gaps": ls_gaps, "overall_gaps": overall, "adds": adds, "color_adds": color_adds, "dna": dna, "dna_sum": dna_sum}
if adds_dropped:
    out["adds_dropped"] = adds_dropped
if _SN.acc:
    out["acc_signal"] = acc_signal
dst = ROOT / "research" / "ne" / f"gap_{STEM}.json"
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda o: dict(o))
print("written", dst, "base", N28, "adds", len(adds))
