"""LABEL_MAP v4 생성 (12/7) — Brand 경쟁사 라벨 중 묶음표에 없는 (ITEM_CODE, DESIGN_TYPE_KEY) 조합에 GROUP_KEY 배정.

입력: brand_alignment_20261207/brand_unmapped_pairs.csv (Brand 담당이 Snowflake 에서 뽑은 265개 조합)
출력: label_map_v4.json  — v1~v3 과 겹치지 않는 조합만(기존 묶음 결과는 그대로).

판단 순서(TMD_REQUEST 2-2):
  1) 같은 용어가 v1~v3 에서 이미 묶여 있으면 그 GROUP_KEY (DJ 는 v1 dj.* 체계)
  2) 아니면 아래 RULES(용어 → 묶음). 기존 묶음에 맞으면 기존 묶음, 어디에도 안 맞는 것만 새 묶음(NEW_GROUPS)
품목 코드: BN → BEANIE(Brand 가 고침, D82), CP 1행은 Brand 정정 → 제외, SHOULDER BAG → HOBO BAG(허브 결정, 숄더·호보 묶음).

미리 채우기(12/7 BRAND_RESPONSE_3 3-2): Trend 계약(현재 기준표 live + 고정본 v1)과 Brand 확장 용어의 모든 허용
(품목, 용어) 조합(각 용어의 allowed_item_keys)을 아직 관측 전이라도 묶음에 미리 배정한다(observed=false).
  배정 순서: ① v1~v3 에서 같은 용어의 GROUP_KEY ② RULES(+EXTRA_PAIRS 용어) ③ 같은 family 판단(FAMILY_RULES)
             → 폐기 용어는 대체 용어의 묶음 → 상위 용어(broader_term_key)의 묶음
  기존 배정(v1~v3, 관측된 v4)은 바꾸지 않는다. 어디에도 안 맞으면 넣지 않고 unassigned 목록으로 남긴다.

  python -X utf8 build_label_map_v4.py      # label_map_v4.json 쓰기 + 요약
"""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "brand_alignment_20261207/brand_unmapped_pairs.csv"
F = HERE.parents[2]  # FNF_DATA
# 허용 조합 원천(load_label_tables.py 의 ONTOLOGY_TERM 원천과 같은 파일).
#  live = Trend 현재 기준표. Brand 가 판정에 고정(PIN)한 SHA 7e080176… 과 같은 파일.
#  v1   = 고정본 v1(Brand 기본 모드·무신사 판정 기준). Brand_crawling/data/trend_contract_v1 과 같은 SHA.
#  brand = Brand 확장 용어 내보내기(Brand_crawling 확장 파일 묶음과 키·허용 품목 동일 확인 12/7).
CONTRACTS = [
    ("live", F / "Trend_dashboard/data/taxonomy/fashion_design_ontology.json"),
    ("v1", F / "Musinsa_rank/data/trend_contract_v1/fashion_design_ontology.json"),
    ("brand", F / "Brand_crawling/data/rules/brand_extension_terms_export.json"),
]
ITEM_RENAME = {"BN": "BEANIE", "SHOULDER BAG": "HOBO BAG"}
ITEM_DROP = {"CP"}

# Brand 가 공개 전 정렬 검사에서 막힌 조합을 요청한 것(csv 밖) — (ITEM, TERM_KEY, GROUP_KEY, 라벨, 요청)
EXTRA_PAIRS = [
    ("WINTER CAP", "design_type.headwear.earflap_cap", "headwear.winter", "Earflap Cap", "BRAND_RESPONSE_2 2절(2026-12-07, Valentino 귀덮개 모자)"),
    ("BEANIE", "design_type.headwear.brimmed_beanie", "headwear.beanie", "Brimmed Beanie", "BRAND_RESPONSE_3 3-1(2026-12-07, Adidas 챙 달린 니트 비니)"),
]

NEW_GROUPS = {
    "top_shirt.jersey": ("유니폼 저지", "Sports jersey", "축구·야구·하키·미식축구 유니폼형 저지."),
    "shoe.hiking": ("등산·트레일화", "Hiking shoe / boot", "등산화·하이킹 부츠."),
    "shoe.sport": ("종목 전용화", "Sport-specific shoe", "골프·축구·풋살·육상 스파이크·야구 터프·복싱·사이클·역도·클라이밍·배구 등 종목 전용 신발."),
    "eyewear.sport": ("고글·랩형", "Wraparound", "얼굴을 감싸는 스포츠 랩형 선글라스."),
    "swimwear.swim_shorts": ("수영 반바지", "Swim shorts", "수영 반바지·재머."),
    "bag.pouch": ("파우치·케이스", "Pouch / case", "파우치·클립 파우치·여행 정리 파우치·노트북 슬리브·하드 케이스."),
    "bag.sport": ("운동 가방", "Sport bag", "골프백·라켓백·요가매트 가방·러닝 하이드레이션 베스트·신발 가방·보틀 캐리어."),
    "bag_accessory.strap": ("가방 스트랩·부품", "Bag strap / hardware", "따로 파는 가방 스트랩과 어깨 패드·체인·고리 같은 가방 부품(사용자 결정 12/11)."),
    "small_leather.wallet": ("지갑·카드지갑", "Wallet / card holder", "지갑·카드지갑·동전지갑·여권 지갑·소형 가죽 케이스."),
    "tech.phone": ("폰·디지털 액세서리", "Phone / tech accessory", "폰 케이스·그립·스트랩·암밴드·태블릿 케이스·무선 충전기."),
    "sport.equipment": ("운동 용품", "Sports equipment", "공·매트·보호대·밴드·등산 스틱·수영 용품 등 운동 도구."),
    "lifestyle.drinkware": ("보틀·텀블러", "Drinkware", "물병·텀블러·접이식 컵·소프트 플라스크."),
    "lifestyle.goods": ("생활 잡화", "Lifestyle goods", "향수·핸드크림·립밤·캔들·타월·담요·쿠션·우산·노트·잡지·반려동물 용품·여행 소품 등."),
    "shoe.accessory": ("신발 액세서리", "Shoe accessory", "신발끈·신발끈 참·깔창·골프화 스파이크."),
    "apparel_set.set": ("셋업", "Set", "상하의를 한 상품으로 파는 셋업(트랙수트·라운지 셋·정장)."),
    "underwear.underwear": ("속옷", "Underwear", "브리프·박서·니플 커버."),
    "mask.face": ("마스크", "Face mask", "얼굴 마스크."),
}
RULES = {}
def put(group, *terms):
    for t in terms:
        RULES[t] = group

# 의류
put("outer.jacket_shape", "jacket.snap_front_jacket", "jacket.collarless_button_jacket", "jacket.woven_half_zip_pullover")
put("outer.padded_jacket", "jacket.hybrid_padded_jacket")
put("dress.casual", "dress.utility_dress", "dress.chemise_dress", "dress.trench_dress")
put("dress.formal", "dress.draped_dress")
put("jumpsuit.overall", "jumpsuit.pinafore_dress")
put("top_shirt.shirt", "top_shirt.button_front_shirt", "top_shirt.knit_button_front_shirt", "top_shirt.popover_shirt")
put("top_shirt.tee", "top_shirt.lightweight_jersey_top", "top_shirt.mockneck_tee")
put("top_shirt.blouse", "top_shirt.woven_crewneck_pullover")
put("top_shirt.sweatshirt", "top_shirt.collared_sweatshirt", "top_shirt.sweatshirt")
put("top_shirt.sleeveless", "top_shirt.running_singlet", "top_shirt.basketball_jersey")
put("top_shirt.jersey", "top_shirt.football_jersey", "top_shirt.baseball_jersey", "top_shirt.hockey_jersey", "top_shirt.american_football_jersey")
put("sweater.crew", "sweater.knit_pullover")
put("sweater.collar", "sweater.snap_front_pullover")
put("vest.utility", "vest.technical_vest", "vest.shell_vest", "vest.technical_pullover_vest", "vest.front_opening_vest")
put("vest.knit", "vest.open_front_knit_vest")
put("pants.wide", "pants.flared_pants")
# 12/24 라벨 기준 v8 신설 용어(사용자 결정): 플리스·보아 재킷은 집업·봄버와 같은 재킷형, 와이드 팬츠는 와이드, 와이드 진은 데님
put("outer.jacket_shape", "jacket.fleece_jacket")
put("pants.wide", "pants.wide_leg_pants")
put("pants.denim", "pants.wide_leg_jeans")
put("pants.jogger", "pants.pull_on_trousers")
put("pants.cargo", "pants.technical_pants")
put("pants.slacks", "pants.five_pocket_trousers")
put("skirt.straight", "skirt.draped_skirt")
put("shorts.sport", "shorts.football_shorts", "shorts.muay_thai_shorts")
put("swimwear.bikini", "swimwear.bikini_bottom", "swimwear.bikini_top", "swimwear.bralette_bikini", "swimwear.bra_cup_insert")
put("swimwear.rash_guard", "swimwear.full_coverage_swimwear_set", "swimwear.wetsuit_top")
put("swimwear.swim_shorts", "swimwear.swim_shorts", "swimwear.swim_jammer")
put("underwear.underwear", "underwear.boxer_briefs", "underwear.briefs", "underwear.nipple_covers")
put("apparel_set.set", "apparel_set.activewear_set", "apparel_set.coordinated_top_skirt_set", "apparel_set.loungewear_set",
    "apparel_set.tailored_suit", "apparel_set.tracksuit", "apparel_set.two_piece_dress_set")
# 모자
put("headwear.winter", "headwear.standalone_hood")
put("headwear.dress_hat", "headwear.boater_hat")
put("headwear.other", "headwear.turban")
put("headwear.bucket_sun", "headwear.neck_flap_cap")
put("headwear.ballcap", "headwear.soft_brim_running_cap", "headwear.unstructured_flat_brim_cap")
# 신발
put("shoe.dress", "shoe.boat_shoe")
put("shoe.boot", "shoe.sandal_boot")
put("shoe.hiking", "shoe.hiking_boot", "shoe.hiking_shoe")
put("shoe.sport", "shoe.football_boot", "shoe.golf_shoe", "shoe.rock_climbing_shoe", "shoe.track_spike", "shoe.baseball_turf_shoe",
    "shoe.boxing_shoe", "shoe.cycling_shoe", "shoe.deadlift_shoe", "shoe.futsal_shoe", "shoe.volleyball_shoe", "shoe.weightlifting_shoe")
put("shoe.sneaker", "shoe.basketball_shoe", "shoe.tennis_shoe", "shoe.printed_lattice_sneaker")
put("shoe.runner", "shoe.cross_training_shoe")
put("shoe.sandal", "shoe.molded_recovery_slip_on", "shoe.slingback_sandal", "shoe.sport_sandal", "shoe.waterproof_slip_on")
put("shoe.winter", "shoe.insulated_mule", "shoe.insulated_slip_on", "shoe.snow_boot")
# 잡화
put("gloves.gloves", "gloves.full_finger_gloves", "gloves.full_finger_technical_glove", "gloves.lobster_mittens")
put("hosiery.socks", "hosiery.five_toe_sock", "hosiery.no_show_socks")
put("eyewear.square", "eyewear.polygonal_sunglasses", "eyewear.square_sunglasses")
put("eyewear.sport", "eyewear.wraparound_sunglasses")
put("jewellery.bracelet", "jewellery.bracelet", "jewellery.buckle_strap_bracelet", "jewellery.cord_bracelet", "jewellery.wrap_bracelet")
put("jewellery.other", "jewellery.cufflinks", "jewellery.tie_clip", "jewellery.detachable_charm", "jewellery.modular_pendant_part")
put("scarf_belt.scarf", "scarf_belt.bandana", "scarf_belt.detachable_collar", "scarf_belt.diamond_scarf", "scarf_belt.dickey",
    "scarf_belt.hooded_scarf", "scarf_belt.neck_gaiter", "catalog_accessory.scarf_ring")
put("scarf_belt.tie", "scarf_belt.ascot_tie", "scarf_belt.necktie", "scarf_belt.pocket_square")
put("scarf_belt.belt", "scarf_belt.interchangeable_belt_buckle", "scarf_belt.interchangeable_belt_strap")
put("hair_accessory.clip", "hair_accessory.hair_clip")
put("hair_accessory.band", "hair_accessory.hair_tie")
put("bag_accessory.charm", "catalog_accessory.keyring", "bag_accessory.cord_slider_ornament")
put("bag_accessory.strap", "bag_accessory.detachable_bag_strap", "bag_accessory.bag_hardware_accessory")  # 부품 = 스트랩 묶음(사용자 결정 12/11)
put("mask.face", "catalog_accessory.face_mask")
put("small_leather.wallet", "catalog_accessory.wallet", "catalog_accessory.card_holder", "catalog_accessory.coin_purse",
    "catalog_accessory.passport_holder", "catalog_accessory.small_leather_case", "catalog_accessory.phone_cardholder")
put("tech.phone", "catalog_accessory.phone_case", "catalog_accessory.phone_grip", "catalog_accessory.phone_lanyard",
    "catalog_accessory.phone_armband", "catalog_accessory.tablet_case", "catalog_accessory.wireless_charger")
put("lifestyle.drinkware", "catalog_accessory.rigid_water_bottle", "catalog_accessory.tumbler", "catalog_accessory.collapsible_drinking_cup",
    "catalog_accessory.soft_flask")
put("shoe.accessory", "catalog_accessory.shoelaces", "catalog_accessory.shoelace_charm", "catalog_accessory.shoe_insole",
    "catalog_accessory.golf_cleat")
put("sport.equipment", *[f"catalog_accessory.{x}" for x in (
    "ankle_support arm_sweatband ball_pump basketball bouldering_crash_pad captains_armband climbing_stick_clip emergency_signal_light "
    "exercise_mat foam_roller football golf_ball golf_ball_marker golf_club_headcover hydration_reservoir hydration_reservoir_tube "
    "hydration_sternum_strap hydration_valve_cover_kit jump_rope knee_pad knee_support massage_ball mountaineering_ice_axe "
    "pickleball_paddle resistance_loop_band shin_guard shin_guard_sleeve shin_guard_strap shoe_gaiter surfboard swim_cap "
    "swim_goggle_case swim_nose_clip trekking_pole weightlifting_strap wrist_strap wrist_sweatband yoga_block yoga_cushion "
    "yoga_mat_carrier_strap").split()])
put("lifestyle.goods", *[f"catalog_accessory.{x}" for x in (
    "badge_lanyard beach_accessory_set bottle_identification_band carry_case embroidered_patch hand_cream jewellery_case lip_balm "
    "notebook perfume pet_collar pet_t_shirt pillow portable_electric_fan print_magazine refillable_ice_bag removable_bra_pad "
    "scented_candle sleep_mask throw_blanket towel travel_accessory umbrella valet_tray").split()])
put("bag.travel", "catalog_accessory.rolling_travel_case", "bag.suitcase", "bag.pet_carrier", "bag.soft_cooler_bag")
put("bag.formal", "bag.briefcase", "bag.novelty_bag")
put("bag.backpack", "bag.roll_top_bag")
put("bag.pouch", "bag.small_drawstring_pouch", "bag.attached_flap_pouch", "bag.clip_on_pouch", "bag.laptop_sleeve", "bag.packing_cube",
    "bag.packing_organizer_set", "bag.small_pouch", "bag.small_zip_pouch", "bag.toiletry_bag", "bag.device_sleeve", "bag.hard_case")
put("bag.sport", "bag.golf_bag", "bag.pole_quiver", "bag.racket_bag", "bag.running_hydration_vest", "bag.shoebox_bag",
    "bag.water_bottle_carrier", "bag.yoga_mat_bag")

# ③ 미리 채우기용 같은 family 판단(12/7 BRAND_RESPONSE_3 3-2). 아직 관측 전 조합만 여기로 온다.
FAMILY_RULES = {
    "bag.chest_rig_bag": "bag.belt",                       # 가슴에 고정하는 벨트형 가방 → 힙색(허리·가슴 벨트 가방)
    "catalog_accessory.duvet_cover": "lifestyle.goods",     # 침구 커버 → 생활 잡화(담요·쿠션과 같은 묶음)
    "catalog_accessory.pillowcase": "lifestyle.goods",
    "catalog_accessory.planner": "lifestyle.goods",         # 노트와 같은 묶음
    "dress.hoodie_dress": "dress.casual",                   # 티·스웨트형 원피스
    "dress.sweatshirt_dress": "dress.casual",
    "hair_accessory.bobby_pin": "hair_accessory.clip",
    "headwear.bonnet": "headwear.winter",                   # 귀·뒷머리를 감싸 턱 아래로 묶는 방한모
    "headwear.visor_bonnet": "headwear.winter",
    "headwear.earmuffs": "headwear.winter",                 # 귀덮개(WINTER CAP 품목)
    "headwear.soft_five_panel_cap": "headwear.ballcap",     # five_panel_cap 과 같은 묶음
    "hosiery.arm_sleeve": "gloves.arm",                     # 팔토시(arm_warmers)와 같은 물건
    "pants.climbing_pants": "pants.cargo",                  # technical_pants 와 같은 아웃도어 기능 바지
    "pants.fatigue_pants": "pants.cargo",                   # 카고·워크
    "scarf_belt.keyhole_scarf": "scarf_belt.scarf",
    "scarf_belt.oblong_scarf": "scarf_belt.scarf",
    "shoe.work_boot": "shoe.boot",
    "shorts.fight_shorts": "shorts.sport",                  # muay_thai_shorts 와 같은 묶음
    "swimwear.full_body_wetsuit": "swimwear.rash_guard",    # wetsuit_top 과 같은 묶음
    "top_shirt.volleyball_jersey": "top_shirt.jersey",
    "vest.quilted_liner_vest": "vest.padded",               # 경량 퀼팅 라이너 = 패딩 묶음(사용자 결정 12/1, DJ 와 같은 원칙)
    "top_shirt.mock_layered_top": "top_shirt.blouse",       # 겹쳐 입은 것처럼 만든 디자인 상의 = 블라우스·패션 상의 묶음(사용자 결정 12/25, RedNote 사진 9장 확인)
    "coat.field_coat": "outer.parka",                       # 허벅지 길이 유틸리티 코트 = 파카·야상(Parka / field coat) 묶음. military_coat·field_parka 와 같은 묶음(Trend 12/11 사전 알림, 설치 전 준비)
}
# 억지로 넣지 않은 조합의 이유(미배정 목록에 같이 적는다)
UNASSIGNED_WHY = {}


def main():
    prior = {}   # (item, term) → group (v1~v3)
    tgroup = {}  # term → group (v3, 아이템 무관)
    gdefs = {}
    for f in sorted(HERE.glob("label_map_v[123].json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        for g in m["groups"]:
            gdefs.setdefault(g["group_key"], g)
        per = m["scope"].get("item_terms")
        for it in m["scope"]["item_codes"]:
            for t in m["terms"]:
                if per is None or t["term_key"] in per[it]:
                    prior[(it, t["term_key"])] = t["group_key"]
        if per is not None:
            tgroup.update({t["term_key"]: t["group_key"] for t in m["terms"]})
    rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig")))
    pairs, skipped, miss = {}, [], []
    for r in rows:
        it, key = r["ITEM_CODE"], r["DESIGN_TYPE_KEY"]
        if it in ITEM_DROP:
            skipped.append((it, key, "Brand 정정")); continue
        it = ITEM_RENAME.get(it, it)
        if (it, key) in prior:
            skipped.append((it, key, "기존 묶음 있음")); continue
        short = key.removeprefix("design_type.")
        if it == "DJ":  # v1 체계
            g = {"outer.jacket_shape": "dj.jacket_shape", "outer.padded_jacket": "dj.padded_jacket"}.get(RULES.get(short))
        else:
            g = tgroup.get(key) or RULES.get(short)
        if not g:
            miss.append((it, key)); continue
        e = pairs.setdefault((key, g), {"label": r["label"] or short.split(".")[-1].replace("_", " ").title(), "items": set(), "n": 0, "new": 0})
        e["items"].add(it); e["n"] += int(r["N"]); e["new"] += int(r["NEW_N"])
    for it, key, g, lab, why in EXTRA_PAIRS:
        if (it, key) in prior:
            skipped.append((it, key, "기존 묶음 있음")); continue
        e = pairs.setdefault((key, g), {"label": lab, "items": set(), "n": 0, "new": 0})
        e["items"].add(it)
    if miss:
        sys.exit(f"FAIL 배정 없음 {len(miss)}: {miss[:20]}")

    # ── 미리 채우기: 계약상 허용인데 묶음표에 없는 (품목, 용어) ──
    onto, allowed = {}, defaultdict(set)  # term → 정의(live 우선), (item, term) → 출처들
    for name, path in CONTRACTS:
        for t in json.loads(path.read_text(encoding="utf-8"))["terms"]:
            if t.get("axis") != "design_type":
                continue
            onto.setdefault(t["key"], t)
            for it in t.get("allowed_item_keys") or []:
                allowed[(it, t["key"])].add(name)
    extra_g = {k: g for _, k, g, _, _ in EXTRA_PAIRS}
    have = set(prior) | {(it, k) for (k, _), e in pairs.items() for it in e["items"]}
    known_items = {it for it, _ in have}

    def rule(key):
        short = key.removeprefix("design_type.")
        return tgroup.get(key) or RULES.get(short) or extra_g.get(key)

    def prefill_group(it, key):
        short = key.removeprefix("design_type.")
        if it == "DJ":
            if rule(key):
                g = {"outer.jacket_shape": "dj.jacket_shape", "outer.padded_jacket": "dj.padded_jacket"}.get(rule(key))
                return (g, "②") if g else (None, None)
            g = {"outer.parka": "dj.parka"}.get(FAMILY_RULES.get(short))  # v1 dj.* 체계로 옮김(같은 묶음 구성)
            return (g, "③ family") if g else (None, None)
        if rule(key):
            return rule(key), "①" if key in tgroup else "②"
        if short in FAMILY_RULES:
            return FAMILY_RULES[short], "③ family"
        t = onto[key]
        for how, k2 in (("③ 대체 용어", t.get("replacement_term_key")), ("③ 상위 용어", t.get("broader_term_key"))):
            if k2 and rule(k2):
                return rule(k2), f"{how} {k2.removeprefix('design_type.')}"
        return None, None

    pre, unassigned = {}, []
    for it, key in sorted(set(allowed) - have, key=lambda p: (p[1], p[0])):
        src = sorted(allowed[(it, key)])
        if it not in known_items:
            unassigned.append({"item": it, "term_key": key, "sources": src, "why": "아이템 코드가 묶음표에 없음(Brand 가 다른 코드로 공개)"})
            continue
        g, how = prefill_group(it, key)
        if not g:
            why = UNASSIGNED_WHY.get(key.removeprefix("design_type."), "맞는 묶음 없음")
            unassigned.append({"item": it, "term_key": key, "sources": src, "why": why}); continue
        e = pre.setdefault((key, g), {"label": onto[key].get("label") or key.split(".")[-1].replace("_", " ").title(),
                                      "items": set(), "how": how, "sources": set()})
        e["items"].add(it); e["sources"].update(src)

    used = {g for _, g in pairs} | {g for _, g in pre}
    groups = []
    for g in sorted(used):
        if g in NEW_GROUPS:
            ko, en, d = NEW_GROUPS[g]
            groups.append({"group_key": g, "label_ko": ko, "label_en": en, "description": d, "new_in_v4": True})
        else:
            o = gdefs[g]
            groups.append({k: o[k] for k in ("group_key", "label_ko", "label_en", "description")} | {"new_in_v4": False})
    tc = Counter(g for _, g in pairs) + Counter(g for _, g in pre)
    for g in groups:
        g["term_count"] = tc[g["group_key"]]
    terms = [{"term_key": k, "term_label": e["label"], "group_key": g, "observed": True, "items": sorted(e["items"]),
              "brand_rows": e["n"], "brand_new_rows": e["new"]} for (k, g), e in sorted(pairs.items())]
    terms += [{"term_key": k, "term_label": e["label"], "group_key": g, "observed": False, "items": sorted(e["items"]),
               "prefill_rule": e["how"], "allowed_by": sorted(e["sources"])} for (k, g), e in sorted(pre.items())]
    out = {
        "label_map_id": "tmd_label_map_v4", "version": 4,
        "revision": "4.0 (2026-12-07: Brand 경쟁사 라벨 정렬 — TMD_REQUEST 2-2)", "created": "2026-12-07",
        "scope": {"item_codes": sorted({i for t in terms for i in t["items"]}), "axis": "design_type", "item_terms": None,
                  "note": "용어마다 items 에 적힌 아이템에만 행을 만든다(v1~v3 과 겹치는 조합 없음). observed=TRUE(Brand 판정에서 관측)."},
        "source": str(SRC.relative_to(HERE)),
        "decisions": [
            "2026-12-07 허브: 이미 다른 아이템에 묶인 용어는 같은 GROUP_KEY, 아니면 같은 family 의 기존 묶음, 어디에도 안 맞으면 새 묶음",
            "2026-12-07 허브: 품목 코드 BN→BEANIE(Brand D82), CP 1행 Brand 정정, SHOULDER BAG→HOBO BAG(숄더·호보 묶음, 새 코드 만들지 않음)",
            "2026-12-07 허브: DJ 는 v1 dj.* 묶음 체계를 따른다",
            "2026-12-07 허브: Brand 요청 조합 (WINTER CAP, earflap_cap) → headwear.winter (귀덮개 비니·트래퍼와 같은 묶음)",
            "2026-12-07 허브: Brand 요청 조합 (BEANIE, brimmed_beanie) → headwear.beanie (BRAND_RESPONSE_3 3-1)",
            "2026-12-07 허브: Trend 계약(live·v1)과 Brand 확장의 허용 조합 전부를 미리 배정(observed=false). "
            "순서 ① v1~v3 같은 용어 ② RULES ③ family 판단·대체·상위 용어. 안 맞는 조합은 unassigned (BRAND_RESPONSE_3 3-2)",
        ],
        "prefill_sources": {n: {"path": str(p.relative_to(F)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                            for n, p in CONTRACTS},
        "groups": groups, "terms": terms, "skipped": [{"item": a, "term_key": b, "why": c} for a, b, c in skipped],
        "unassigned": unassigned,
    }
    (HERE / "label_map_v4.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    n_rows = sum(len(t["items"]) for t in terms)
    n_pre = sum(len(t["items"]) for t in terms if not t["observed"])
    print(f"label_map_v4: 용어 {len(terms)} · 행 {n_rows} (관측 {n_rows - n_pre} · 미리 채움 {n_pre}) · 묶음 {len(groups)} "
          f"(새 {sum(g['new_in_v4'] for g in groups)}) · 제외 {len(skipped)}")
    print("Brand 행 연결:", sum(t.get("brand_rows", 0) for t in terms), "/ 신규", sum(t.get("brand_new_rows", 0) for t in terms))
    for t in terms:
        if not t["observed"]:
            print(f"  미리 채움 {t['prefill_rule']:<28} {t['term_key']:<52} → {t['group_key']:<22} {','.join(t['items'])}")
    print(f"미배정 {len(unassigned)}")
    for u in unassigned:
        print(f"  {u['item']:<12} {u['term_key']:<52} {u['why']}")


if __name__ == "__main__":
    main()
