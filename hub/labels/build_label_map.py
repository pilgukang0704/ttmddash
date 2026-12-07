"""LABEL_MAP v1 (비교용 묶음표) 생성·검증.

온톨로지 세부 Design Type -> 허브 비교용 묶음. 무신사·트렌드·경쟁사·자사가 같은 묶음표를 쓴다.
기준표: Trend 현재 기준표(Trend·Brand·무신사 공통, 사용자 2026-12-01).
실행: ../../../venv_py311/Scripts/python.exe -X utf8 build_label_map.py
"""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREND = HERE.parents[2] / "Trend_dashboard"
ONTO = TREND / "data/taxonomy/fashion_design_ontology.json"  # 공통 기준표 = Trend 현재 기준표(사용자 12/1)
CANDIDATES = TREND / "data/review/vlm/_candidates"

# 2026-12-01 사용자 결정: 패딩 재킷/롱패딩은 온톨로지 구성대로 분리, 경량 퀼팅 라이너는 패딩 재킷에 합침.
GROUPS = [
    ("dj.padded_jacket", "패딩 재킷", "Padded jacket",
     "짧은 패딩 재킷. 경량 퀼팅 라이너 포함(사용자 결정 12/1).",
     ["puffer_jacket", "quilted_liner_jacket"]),
    ("dj.padded_coat", "롱패딩", "Padded long coat",
     "칸이 나뉜 패딩 몸판의 긴 코트. 온톨로지 coat 계열 puffer_coat.",
     ["puffer_coat"]),
    ("dj.parka", "파카·야상", "Parka / field coat",
     "후드·유틸리티 디테일의 파카, 피쉬테일, 밀리터리 코트. 겉감이 매끈한 충전 아우터 포함.",
     ["parka", "military_coat", "fishtail_parka", "field_parka"]),
    ("dj.coat_shape", "코트형", "Tailored coat shape",
     "칼라·라펠·단추 여밈 등 코트 구조. 충전재는 상품명·아이템 코드로 판단(맥·발마칸·카·오버·트렌치·더플 등).",
     ["mac_coat", "balmacaan_coat", "overcoat", "topcoat", "car_coat", "trench_coat", "raincoat",
      "duffle_coat", "polo_coat", "chesterfield_coat", "pea_coat", "greatcoat", "wrap_coat",
      "cocoon_coat", "dress_coat", "swing_coat", "cape_coat", "blanket_coat", "duster_coat",
      "opera_coat", "shearling_coat", "teddy_bear_coat", "fur_coat"]),
    ("dj.jacket_shape", "재킷형", "Casual jacket shape",
     "봄버·블루종·유틸리티·쉘·집업 등 패딩 칸이 드러나지 않는 짧은 재킷 구조.",
     ["bomber_jacket", "flight_jacket", "blouson_jacket", "utility_jacket", "field_jacket",
      "zip_front_jacket", "shell_jacket", "hood_zip_up", "anorak", "windbreaker", "coach_jacket",
      "track_jacket", "varsity_jacket", "harrington_jacket", "barn_jacket", "chore_jacket",
      "safari_jacket", "classic_military_jacket", "trucker_jacket", "western_jacket",
      "biker_jacket", "double_rider_jacket", "cafe_racer_jacket", "crop_jacket", "pea_jacket",
      "shirt_jacket", "fur_jacket", "wrap_jacket"]),
    ("dj.other", "기타", "Other",
     "정장·특수 구조. DJ에서 거의 나오지 않음, 관측되면 묶음 재검토.",
     ["blazer", "bolero", "chanel_jacket", "collarless_tweed_jacket", "mao_jacket", "nehru_jacket",
      "norfolk_jacket", "smoking_jacket", "tuxedo_jacket", "kimono", "robe"]),
]
OBSERVED_DJ_PHASE2 = {  # 무신사 DJ 2단계에서 실제 나온 용어(나머지는 초안)
    "puffer_jacket", "quilted_liner_jacket", "puffer_coat", "parka", "military_coat", "fishtail_parka",
    "field_parka", "mac_coat", "overcoat", "car_coat", "trench_coat", "duffle_coat", "bomber_jacket",
    "blouson_jacket", "utility_jacket", "zip_front_jacket", "shell_jacket",
    "balmacaan_coat", "polo_coat", "flight_jacket", "field_jacket", "hood_zip_up",  # 재판정에서 나온 용어
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


# v2 (2026-12-01): PD(패딩)·FD(플리스)는 Trend 후보가 DJ와 같은 아우터 69개 -> 같은 묶음 구조, 키는 outer.*.
# v1(DJ)은 공개 영수증이 SHA로 고정하므로 그대로 둔다(다시 만들어도 바이트 동일해야 함).
OBSERVED_PD = {  # 무신사 PD 판정(12/1, 539건)에서 실제 나온 용어
    "fishtail_parka", "puffer_jacket", "puffer_coat", "varsity_jacket", "hood_zip_up", "bomber_jacket",
    "field_jacket", "parka", "blouson_jacket", "military_coat", "track_jacket", "quilted_liner_jacket",
    "zip_front_jacket", "wrap_coat", "shell_jacket", "harrington_jacket", "car_coat", "utility_jacket",
    "cafe_racer_jacket", "flight_jacket", "anorak", "shearling_coat", "mac_coat", "barn_jacket",
    "trucker_jacket", "collarless_tweed_jacket", "shirt_jacket", "western_jacket", "fur_jacket",
    "duffle_coat", "field_parka",
}
MAPS = [
    dict(out="label_map_v1.json", label_map_id="tmd_label_map_v1", version=1, items=["DJ"], prefix="dj.",
         revision="1.1 (2026-12-01: Trend 현재 기준표 기준으로 전환, DJ 후보 69개)",
         note="Trend 현재 기준표 DJ 후보 69개 전부 묶음 배정. 다른 아이템은 다음 버전에서 추가.",
         observed=OBSERVED_DJ_PHASE2),
    dict(out="label_map_v2.json", label_map_id="tmd_label_map_v2", version=2, items=["PD", "FD"], prefix="outer.",
         revision="2.0 (2026-12-01: PD·FD 추가, 후보가 DJ와 같은 아우터 69개라 v1과 같은 묶음 구조)",
         note="PD(패딩)·FD(플리스) Trend 후보 69개 전부 묶음 배정. 묶음 이름·구성은 v1(DJ)과 같고 키 접두어만 outer.",
         observed=OBSERVED_DJ_PHASE2 | OBSERVED_PD),
]


# v3 (2026-12-01): 나머지 아이템 전부. 사용자 지시 "하네스로 제대로, 사람 손 없이" → 아이템이 끝날 때 Claude 묶음표를
# 기다리지 않게 Trend 후보가 있는 모든 아이템을 미리 배정. 묶음은 온톨로지 family 안에서 기획 단위로 나눈다.
# 아우터(coat·jacket)는 v1/v2와 같은 6묶음(outer.*). 관측되면 재검토(observed=False 초안).
FAMILY_GROUPS = {
    "headwear": [
        ("ballcap", "볼캡", "Ball cap", "챙이 앞으로 나온 패널 캡.", ["baseball_cap", "dad_cap", "trucker_cap", "five_panel_cap"]),
        ("beanie", "비니", "Beanie", "머리에 붙는 니트·저지 모자.", ["cuffed_beanie", "uncuffed_beanie", "skullcap", "knit_bonnet"]),
        ("bucket_sun", "버킷·썬햇", "Bucket / sun hat", "둘레 챙이 있는 캐주얼 햇과 썬캡.", ["bucket_hat", "boonie_hat", "wide_brim_sun_hat", "visor"]),
        ("beret_flat", "베레·헌팅캡", "Beret / flat cap", "베레, 헌팅·뉴스보이, 피셔맨, 캐뎃 캡.", ["beret", "flat_cap", "newsboy_cap", "fisherman_cap", "cadet_cap"]),
        ("winter", "방한모", "Winter hat", "귀덮개·얼굴 덮개가 있는 방한 모자.", ["trapper_hat", "earflap_beanie", "balaclava"]),
        ("dress_hat", "정장 모자", "Dress hat", "페도라·트릴비·카우보이 등 형태 잡힌 모자.", ["fedora", "trilby", "cowboy_hat", "cloche_hat", "pillbox_hat"]),
        ("other", "기타", "Other", "특수 모자.", ["headscarf", "mortarboard", "witch_hat"]),
    ],
    "top_shirt": [
        ("tee", "티셔츠", "T-shirt", "저지 티셔츠류(헨리 포함).", ["baby_tee", "baseball_tee", "classic_t_shirt", "graphic_tee", "muscle_tee", "raglan_t_shirt", "ringer_t_shirt", "undershirt", "henley_shirt"]),
        ("sweatshirt", "맨투맨", "Sweatshirt", "스웨트 소재 풀오버(하프집 포함).", ["crewneck_sweatshirt", "mockneck_sweatshirt", "turtleneck_sweatshirt", "v_neck_sweatshirt", "half_zip_sweatshirt"]),
        ("hoodie", "후드", "Hoodie", "후드 풀오버.", ["hoodie"]),
        ("polo", "카라 티", "Polo / rugby", "니트 칼라 풀오버.", ["polo_shirt", "rugby_shirt"]),
        ("shirt", "셔츠", "Shirt", "우븐 칼라·단추 셔츠.", ["button_up_shirt", "oxford_button_down", "camp_collar_shirt", "bowling_shirt", "western_shirt", "utility_shirt", "sailor_shirt"]),
        ("sleeveless", "민소매", "Sleeveless", "탱크·캐미솔·튜브 등.", ["tank_top", "sleeveless_top", "camisole", "halter_top", "tube_top", "bandeau_top", "bralette", "bustier_top", "corset_top"]),
        ("blouse", "블라우스·패션 상의", "Blouse / fashion top", "블라우스와 디자인 상의.", ["blouse", "peasant_top", "peplum_top", "smock_top", "tie_front_top", "wrap_top", "draped_jersey_top", "cold_shoulder_top", "tunic_top", "bodysuit"]),
    ],
    "sweater": [
        ("crew", "라운드·브이 니트", "Crew / V sweater", "목이 열린 풀오버 니트.", ["crewneck_sweater", "v_neck_sweater", "fisherman_sweater", "short_sleeve_sweater", "off_shoulder_sweater"]),
        ("high_neck", "터틀·목폴라 니트", "High-neck sweater", "목을 감싸는 니트.", ["turtleneck_sweater", "mockneck_sweater"]),
        ("collar", "카라·하프집 니트", "Collar / half-zip sweater", "칼라나 지퍼 여밈 니트.", ["polo_sweater", "half_zip_sweater"]),
    ],
    "cardigan": [
        ("cardigan", "가디건", "Cardigan", "앞여밈 니트.", ["button_front_cardigan", "cropped_cardigan", "shawl_collar_cardigan", "zip_cardigan"]),
        ("long", "롱 가디건", "Long cardigan", "엉덩이 아래로 긴 니트 아우터.", ["longline_cardigan", "coatigan"]),
    ],
    "vest": [
        ("padded", "패딩 조끼", "Puffer vest", "패딩 칸이 있는 조끼.", ["puffer_vest"]),
        ("fleece", "플리스 조끼", "Fleece vest", "플리스 조끼.", ["fleece_vest"]),
        ("knit", "니트 조끼", "Sweater vest", "니트 조끼.", ["sweater_vest"]),
        ("utility", "유틸리티·데님 조끼", "Utility / denim vest", "포켓 중심 조끼와 데님 조끼.", ["utility_vest", "denim_vest"]),
        ("tailored", "정장·롱 조끼", "Tailored / long vest", "웨이스트코트와 롱 조끼.", ["tailored_waistcoat", "longline_vest"]),
    ],
    "pants": [
        ("denim", "데님", "Jeans", "데님 팬츠.", ["jeans"]),
        ("jogger", "조거·트레이닝", "Jogger / track", "밴딩 스포츠·라운지 팬츠.", ["jogger_pants", "sweatpants", "track_pants", "pajama_pants"]),
        ("cargo", "카고·워크", "Cargo / work", "카고·카펜터·카모·파라슈트.", ["cargo_pants", "carpenter_pants", "camo_pants", "parachute_pants"]),
        ("slacks", "슬랙스·치노", "Trousers / chino", "테일러드 바지.", ["chino_pants", "tailored_trousers", "pleated_trousers", "cigarette_pants", "peg_pants"]),
        ("wide", "와이드", "Wide leg", "통이 넓은 바지.", ["palazzo_pants", "culottes", "barrel_leg_pants", "puddle_pants", "sailor_pants", "harem_pants", "paperbag_waist_pants"]),
        ("fitted", "레깅스·밀착", "Leggings / fitted", "다리에 붙는 바지.", ["leggings", "stirrup_pants", "jodhpur"]),
        ("crop", "크롭", "Cropped", "짧은 기장·로우라이즈 바지.", ["capri_pants", "crop_pants", "hip_huggers_pants"]),
    ],
    "shorts": [
        ("sport", "운동 반바지", "Sport shorts", "농구·러닝·바이커·보드.", ["basketball_shorts", "running_shorts", "dolphin_shorts", "biker_shorts", "boardshorts"]),
        ("casual", "캐주얼 반바지", "Casual shorts", "버뮤다·카고·치노 등.", ["bermuda_shorts", "cargo_shorts", "chino_shorts", "roll_up_shorts", "tie_up_shorts", "culotte_shorts"]),
        ("tailored", "슬랙스 반바지", "Tailored shorts", "테일러드 반바지.", ["tailored_shorts"]),
        ("short", "숏팬츠", "Short shorts", "아주 짧은 반바지·스코트.", ["hot_pants", "short_shorts", "booty_shorts", "skort"]),
        ("lounge", "라운지·속옷형", "Lounge shorts", "라운지·박서·트렁크.", ["lounge_shorts", "boxer_shorts", "bloomers", "trunks"]),
    ],
    "swimwear": [
        ("bikini", "비키니", "Bikini", "투피스 수영복.", ["bandeau_bikini", "halter_bikini", "high_waist_bikini", "triangle_bikini", "underwire_bikini", "tankini"]),
        ("one_piece", "원피스 수영복", "One-piece", "원피스 수영복.", ["one_piece_swimsuit", "cutout_swimsuit", "plunge_swimsuit"]),
        ("rash_guard", "래시가드", "Rash guard", "래시가드.", ["rash_guard"]),
    ],
    "skirt": [
        ("pleat", "플리츠", "Pleated", "주름 스커트.", ["pleated_skirt", "accordion_skirt", "box_pleat_skirt", "kilt"]),
        ("flare", "A라인·플레어", "A-line / flare", "아래로 퍼지는 스커트.", ["a_line_skirt", "skater_skirt", "godet_skirt", "flamenco_skirt", "fishtail_skirt", "tulip_skirt"]),
        ("straight", "스트레이트·슬립", "Straight / slip", "몸을 따라 떨어지는 스커트.", ["column_skirt", "sheath_skirt", "hobble_skirt", "slip_skirt", "bias_cut_skirt"]),
        ("volume", "티어드·볼륨", "Tiered / volume", "단·러플·볼륨 스커트.", ["tiered_skirt", "ruffle_skirt", "prairie_skirt", "gypsy_skirt", "dirndl_skirt", "bubble_skirt", "ball_gown_skirt", "tutu_skirt", "rah_rah_skirt", "handkerchief_skirt"]),
        ("utility", "카고·랩", "Cargo / wrap", "카고·유틸리티·랩·사롱.", ["cargo_skirt", "utility_skirt", "wrap_skirt", "sarong_skirt"]),
    ],
    "dress": [
        ("casual", "캐주얼 원피스", "Casual dress", "티·폴로·셔츠·니트형 원피스.", ["t_shirt_dress", "tank_dress", "polo_dress", "tennis_dress", "sweater_dress", "jumper_dress", "sundress", "shirt_dress", "tunic_dress", "kaftan"]),
        ("fitted", "밀착·슬립 원피스", "Fitted / slip dress", "몸에 붙거나 슬립형.", ["bodycon_dress", "sheath_dress", "slip_dress", "tube_dress", "corset_dress", "bustier_dress", "halter_dress", "qipao_dress", "cheongsams", "chemise_dress"]),
        ("flare", "플레어 원피스", "Flare dress", "허리 아래로 퍼지는 원피스.", ["skater_dress", "babydoll_dress", "tea_dress", "prairie_dress", "wrap_dress", "drop_waist_dress", "shift_dress", "blouson_dress"]),
        ("formal", "정장·드레스", "Formal", "블레이저 원피스·가운.", ["blazer_dress", "gown", "academic_gown", "nightgown"]),
    ],
    "jumpsuit": [
        ("jumpsuit", "점프수트", "Jumpsuit", "상하 연결 옷.", ["jumpsuit", "boiler_suit", "catsuit", "romper"]),
        ("overall", "멜빵", "Overall", "멜빵 바지·원피스.", ["dungarees", "pinafore_dress"]),
    ],
    "bag": [
        ("backpack", "백팩", "Backpack", "양어깨 가방.", ["backpack", "drawstring_bag"]),
        ("cross", "크로스·메신저", "Crossbody", "몸에 걸치는 가방.", ["crossbody_bag", "messenger_bag", "camera_bag", "phone_bag", "saddle_bag", "sling_bag"]),
        ("belt", "힙색", "Belt bag", "허리·가슴 벨트 가방.", ["belt_bag"]),
        ("tote", "토트·쇼퍼", "Tote", "손잡이 두 개의 열린 가방.", ["tote_bag", "shopper_tote", "basket_bag", "east_west_bag", "north_south_bag"]),
        ("shoulder", "숄더·호보", "Shoulder / hobo", "어깨에 메는 가방.", ["shoulder_bag", "hobo_bag", "baguette_bag", "crescent_bag", "bucket_bag"]),
        ("travel", "보스턴·더플", "Boston / duffle", "여행·짐 가방.", ["duffle_bag", "bowling_bag", "trunk_bag", "doctor_bag"]),
        ("formal", "핸드백·클러치", "Handbag / clutch", "탑핸들·클러치.", ["top_handle_bag", "satchel_bag", "clutch_bag", "envelope_clutch", "minaudiere", "vanity_case_bag"]),
    ],
    "bag_accessory": [("charm", "키링·참", "Charm", "가방 장식.", ["bag_charm", "belt_keychain"])],
    "shoe": [
        ("sneaker", "스니커즈", "Sneaker", "코트·로우·하이·스케이트.", ["court_sneaker", "low_top_sneaker", "high_top_sneaker", "skate_sneaker", "sock_sneaker", "sneakerina"]),
        ("runner", "러닝화", "Runner", "퍼포먼스·레트로·트레일.", ["performance_runner", "retro_runner", "trail_runner"]),
        ("boot", "부츠", "Boot", "앵클~니하이 부츠.", ["ankle_boot", "chelsea_boot", "combat_boot", "engineer_boot", "knee_high_boot", "mid_calf_boot", "over_the_knee_boot", "riding_boot", "slouch_boot", "sock_boot", "western_boot", "boxing_boot", "rain_boot"]),
        ("winter", "방한화", "Winter boot", "퍼·시어링 부츠.", ["fur_boot", "shearling_boot"]),
        ("sandal", "샌들·슬리퍼", "Sandal / slide", "샌들·슬라이드·뮬·클로그.", ["flip_flop", "slide_sandal", "strappy_sandal", "gladiator_sandal", "fisherman_sandal", "espadrille", "clog", "mule"]),
        ("dress", "구두·로퍼", "Dress shoe / loafer", "옥스퍼드·더비·로퍼.", ["brogue_shoe", "derby_shoe", "oxford_shoe", "monk_strap_shoe", "loafer", "horsebit_loafer", "penny_loafer", "tassel_loafer", "moccasin"]),
        ("flat_heel", "플랫·힐", "Flat / heel", "발레·메리제인·펌프.", ["ballet_flat", "mary_jane", "pump", "slingback", "d_orsay_shoe"]),
    ],
    "hosiery": [
        ("socks", "양말", "Socks", "양말.", ["ankle_socks", "crew_socks", "knee_high_socks", "over_the_knee_socks", "slouch_socks", "tabi_socks"]),
        ("tights", "타이츠", "Tights", "타이츠.", ["fishnet_tights", "opaque_tights", "sheer_tights"]),
        ("warmer", "레그워머", "Leg warmer", "레그워머.", ["leg_warmers"]),
    ],
    "eyewear": [
        ("square", "각진형", "Square", "사각·웨이페어러·브로우·쉴드.", ["rectangular_sunglasses", "wayfarer_sunglasses", "browline_sunglasses", "shield_sunglasses"]),
        ("round", "둥근형", "Round", "라운드·오벌·무테.", ["round_sunglasses", "oval_sunglasses", "rimless_sunglasses"]),
        ("aviator", "보잉", "Aviator", "에비에이터.", ["aviator_sunglasses"]),
        ("cat_eye", "캣아이·버터플라이", "Cat-eye", "위로 올라간 프레임.", ["cat_eye_sunglasses", "butterfly_sunglasses"]),
        ("optical", "안경", "Optical", "도수·패션 안경.", ["optical_glasses"]),
    ],
    "scarf_belt": [
        ("scarf", "머플러·스카프", "Scarf", "목에 두르는 것.", ["blanket_scarf", "infinity_scarf", "long_scarf", "skinny_scarf", "square_scarf", "stole"]),
        ("belt", "벨트", "Belt", "벨트.", ["chain_belt", "corset_belt", "obi_belt", "waist_belt"]),
        ("tie", "타이", "Tie", "보타이.", ["bow_tie"]),
    ],
    "gloves": [
        ("gloves", "장갑", "Gloves", "장갑·벙어리장갑.", ["fingerless_gloves", "knit_gloves", "leather_gloves", "mittens", "opera_gloves"]),
        ("arm", "팔토시", "Arm warmer", "팔토시.", ["arm_warmers"]),
    ],
    "jewellery": [
        ("necklace", "목걸이", "Necklace", "목걸이.", ["beaded_necklace", "chain_necklace", "charm_necklace", "choker_necklace", "lariat_necklace", "pearl_necklace", "pendant_necklace"]),
        ("bracelet", "팔찌", "Bracelet", "팔찌.", ["bangle_bracelet", "beaded_bracelet", "chain_bracelet", "charm_bracelet", "cuff_bracelet", "tennis_bracelet"]),
        ("ring", "반지", "Ring", "반지.", ["band_ring", "eternity_ring", "signet_ring", "stacked_rings", "statement_ring"]),
        ("earring", "귀걸이", "Earring", "귀걸이.", ["drop_earrings", "ear_cuff", "hoop_earrings", "huggie_earrings", "stud_earrings"]),
        ("other", "브로치·시계", "Brooch / watch", "브로치·손목시계.", ["brooch", "wristwatch"]),
    ],
    "hair_accessory": [
        ("clip", "핀·집게", "Clip", "핀·집게.", ["barrette", "claw_clip", "snap_clip"]),
        ("band", "머리띠·끈", "Band", "머리띠·곱창·리본.", ["headband", "scrunchie", "hair_bow", "hair_ribbon"]),
        ("formal", "장식", "Formal", "파시네이터·티아라.", ["fascinator", "tiara"]),
    ],
}
V3_SKIP = {"DJ", "PD", "FD"}  # v1·v2에 있음
CAND_INDEX = CANDIDATES / "index.json"


def build_v3(onto_path, onto):
    by_tail = {t["key"].split(".")[-1]: t for t in onto["terms"] if t["axis"] == "design_type"}
    groups, term_group, errors = {}, {}, []
    outer = [(g.split(".", 1)[1], ko, en, d, ts) for g, ko, en, d, ts in GROUPS]
    for fam, specs in [("outer", outer)] + list(FAMILY_GROUPS.items()):
        for name, ko, en, desc, terms in specs:
            gkey = f"{fam}.{name}"
            groups[gkey] = dict(group_key=gkey, label_ko=ko, label_en=en, description=desc, term_count=len(terms))
            for t in terms:
                if t not in by_tail:
                    errors.append(f"not in ontology: {t}")
                elif by_tail[t]["key"] in term_group:
                    errors.append(f"duplicate {t}")
                else:
                    term_group[by_tail[t]["key"]] = gkey
    for k, t in by_tail.items():
        if t["key"] not in term_group:
            errors.append(f"design_type without group: {t['key']}")
    index = json.loads(CAND_INDEX.read_text(encoding="utf-8"))["files"]
    item_terms, cand_sha = {}, {}
    for item, fname in sorted(index.items()):
        if item in V3_SKIP:
            continue
        doc = json.loads((CANDIDATES / fname).read_text(encoding="utf-8"))
        keys = sorted((d if isinstance(d, str) else d["key"]) for d in doc.get("design_type", []))
        miss = [k for k in keys if k not in term_group]
        if miss:
            errors.append(f"{item} candidates without group: {miss}")
        item_terms[item] = keys
        cand_sha[item] = sha(CANDIDATES / fname)
    if errors:
        sys.exit("FAIL label_map_v3.json\n" + "\n".join(errors))
    used = sorted({k for ks in item_terms.values() for k in ks})
    return {
        "label_map_id": "tmd_label_map_v3",
        "version": 3,
        "revision": "3.0 (2026-12-01: 나머지 아이템 전부 미리 배정 — 하네스가 Claude 대기 없이 공개)",
        "created": "2026-12-01",
        "scope": {"item_codes": sorted(item_terms), "axis": "design_type", "item_terms": item_terms,
                  "note": "아이템마다 Trend 후보 Design Type만 행으로 만든다(item_terms). 묶음은 온톨로지 family 안의 기획 단위. "
                          "아우터는 v1·v2와 같은 6묶음(outer.*). 관측 전 초안 — 판정에서 나오면 observed 갱신·재검토."},
        "ontology_contract": {"path": "Trend_dashboard/data/taxonomy/fashion_design_ontology.json",
                              "ontology_sha256": sha(onto_path), "candidates_sha256": cand_sha},
        "decisions": [
            "2026-12-01 사용자: 패딩 재킷과 롱패딩은 온톨로지 구성(jacket/coat 계열)대로 분리, 경량 퀼팅 라이너는 패딩 재킷",
            "2026-12-01 사용자: 하네스로 사람 손 없이 진행 — 모든 아이템 묶음표를 미리 배정",
            "허브 집계·공개 관문은 묶음 수준, 세부 Design Type은 참고용",
        ],
        "groups": [groups[g] for g in sorted({term_group[k] for k in used})],
        "terms": [{"term_key": k, "term_label": by_tail[k.split(".")[-1]]["label"], "group_key": term_group[k],
                   "observed": False} for k in used],
    }


def build(spec, onto_path, onto):
    by_tail = {t["key"].split(".")[-1]: t for t in onto["terms"] if t["axis"] == "design_type"}
    pre = spec["prefix"]
    seen, errors, rows = {}, [], []
    for gkey, ko, en, desc, terms in GROUPS:
        gkey = pre + gkey.split(".", 1)[1]
        for t in terms:
            if t in seen:
                errors.append(f"duplicate {t}: {seen[t]} / {gkey}")
            seen[t] = gkey
            if t not in by_tail:
                errors.append(f"not in ontology: {t}")
                continue
            rows.append({"term_key": by_tail[t]["key"], "term_label": by_tail[t]["label"],
                         "group_key": gkey, "observed": t in spec["observed"]})
    cand_sha = {}
    for item in spec["items"]:
        doc = json.loads((CANDIDATES / f"{item}.json").read_text(encoding="utf-8"))
        terms = {(d if isinstance(d, str) else d["key"]).split(".")[-1] for d in doc["design_type"]}
        missing = sorted(terms - set(seen))
        if missing:
            errors.append(f"{item} candidates without group: {missing}")
        cand_sha[f"{item.lower()}_candidates_sha256"] = sha(CANDIDATES / f"{item}.json")
    if errors:
        sys.exit(f"FAIL {spec['out']}\n" + "\n".join(errors))
    return {
        "label_map_id": spec["label_map_id"],
        "version": spec["version"],
        "revision": spec["revision"],
        "created": "2026-12-01",
        "scope": {"item_codes": spec["items"], "axis": "design_type", "note": spec["note"]},
        "ontology_contract": {"path": "Trend_dashboard/data/taxonomy/fashion_design_ontology.json",
                              "ontology_sha256": sha(onto_path), **cand_sha},
        "decisions": [
            "2026-12-01 사용자: 패딩 재킷과 롱패딩은 온톨로지 구성(jacket/coat 계열)대로 분리",
            "2026-12-01 사용자: 경량 퀼팅 라이너는 패딩 재킷에 합침",
            "허브 집계·공개 관문은 묶음 수준, 세부 Design Type은 참고용(세부 용어 재판정 일치 82.8%)",
        ],
        "groups": [{"group_key": pre + g.split(".", 1)[1], "label_ko": ko, "label_en": en, "description": d,
                    "term_count": len(t)} for g, ko, en, d, t in GROUPS],
        "terms": rows,
    }


def main():
    onto_path = ONTO
    onto = json.loads(onto_path.read_text(encoding="utf-8"))
    for spec in MAPS:
        out_path = HERE / spec["out"]
        out = build(spec, onto_path, onto)
        out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        rows = out["terms"]
        print(f"OK {out_path.name} items={spec['items']} groups={len(GROUPS)} terms={len(rows)} "
              f"observed={sum(r['observed'] for r in rows)} sha256={sha(out_path)}")
    out_path = HERE / "label_map_v3.json"
    out = build_v3(onto_path, onto)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    rows = sum(len(v) for v in out["scope"]["item_terms"].values())
    print(f"OK {out_path.name} items={len(out['scope']['item_codes'])} groups={len(out['groups'])} "
          f"terms={len(out['terms'])} item_rows={rows} sha256={sha(out_path)}")


if __name__ == "__main__":
    main()
