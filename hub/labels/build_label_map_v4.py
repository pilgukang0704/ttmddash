"""LABEL_MAP v4 생성 (12/7) — Brand 경쟁사 라벨 중 묶음표에 없는 (ITEM_CODE, DESIGN_TYPE_KEY) 조합에 GROUP_KEY 배정.

입력: brand_alignment_20261207/brand_unmapped_pairs.csv (Brand 담당이 Snowflake 에서 뽑은 265개 조합)
출력: label_map_v4.json  — v1~v3 과 겹치지 않는 조합만(기존 묶음 결과는 그대로).

판단 순서(TMD_REQUEST 2-2):
  1) 같은 용어가 v1~v3 에서 이미 묶여 있으면 그 GROUP_KEY (DJ 는 v1 dj.* 체계)
  2) 아니면 아래 RULES(용어 → 묶음). 기존 묶음에 맞으면 기존 묶음, 어디에도 안 맞는 것만 새 묶음(NEW_GROUPS)
품목 코드: BN → BEANIE(Brand 가 고침, D82), CP 1행은 Brand 정정 → 제외, SHOULDER BAG → HOBO BAG(허브 결정, 숄더·호보 묶음).

  python -X utf8 build_label_map_v4.py      # label_map_v4.json 쓰기 + 요약
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "brand_alignment_20261207/brand_unmapped_pairs.csv"
ITEM_RENAME = {"BN": "BEANIE", "SHOULDER BAG": "HOBO BAG"}
ITEM_DROP = {"CP"}

NEW_GROUPS = {
    "top_shirt.jersey": ("유니폼 저지", "Sports jersey", "축구·야구·하키·미식축구 유니폼형 저지."),
    "shoe.hiking": ("등산·트레일화", "Hiking shoe / boot", "등산화·하이킹 부츠."),
    "shoe.sport": ("종목 전용화", "Sport-specific shoe", "골프·축구·풋살·육상 스파이크·야구 터프·복싱·사이클·역도·클라이밍·배구 등 종목 전용 신발."),
    "eyewear.sport": ("고글·랩형", "Wraparound", "얼굴을 감싸는 스포츠 랩형 선글라스."),
    "swimwear.swim_shorts": ("수영 반바지", "Swim shorts", "수영 반바지·재머."),
    "bag.pouch": ("파우치·케이스", "Pouch / case", "파우치·클립 파우치·여행 정리 파우치·노트북 슬리브·하드 케이스."),
    "bag.sport": ("운동 가방", "Sport bag", "골프백·라켓백·요가매트 가방·러닝 하이드레이션 베스트·신발 가방·보틀 캐리어."),
    "bag_accessory.strap": ("가방 스트랩", "Bag strap", "따로 파는 가방 스트랩."),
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
put("bag_accessory.strap", "bag_accessory.detachable_bag_strap")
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
    if miss:
        sys.exit(f"FAIL 배정 없음 {len(miss)}: {miss[:20]}")
    used = {g for _, g in pairs}
    groups = []
    for g in sorted(used):
        if g in NEW_GROUPS:
            ko, en, d = NEW_GROUPS[g]
            groups.append({"group_key": g, "label_ko": ko, "label_en": en, "description": d, "new_in_v4": True})
        else:
            o = gdefs[g]
            groups.append({k: o[k] for k in ("group_key", "label_ko", "label_en", "description")} | {"new_in_v4": False})
    tc = Counter(g for _, g in pairs)
    for g in groups:
        g["term_count"] = tc[g["group_key"]]
    terms = [{"term_key": k, "term_label": e["label"], "group_key": g, "observed": True, "items": sorted(e["items"]),
              "brand_rows": e["n"], "brand_new_rows": e["new"]} for (k, g), e in sorted(pairs.items())]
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
        ],
        "groups": groups, "terms": terms, "skipped": [{"item": a, "term_key": b, "why": c} for a, b, c in skipped],
    }
    (HERE / "label_map_v4.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    n_rows = sum(len(t["items"]) for t in terms)
    print(f"label_map_v4: 용어 {len(terms)} · 행 {n_rows} · 묶음 {len(groups)} (새 {sum(g['new_in_v4'] for g in groups)}) · 제외 {len(skipped)}")
    print("Brand 행 연결:", sum(t["brand_rows"] for t in terms), "/ 신규", sum(t["brand_new_rows"] for t in terms))


if __name__ == "__main__":
    main()
