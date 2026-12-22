"""Camping (art/scripts/camp_fire.py, camp_cook.py, camp_gear.py, camp_seats.py; docs/assets/briefs/camping.md): how the models are
built, described and painted.

Plain data like catalog_street.py; catalog.py merges BUILD_CAMP, ASSETS_CAMP and PAINTS_CAMP at its end. A further camping group
adds its rows with `_group` and its colours to PAINTS_CAMP.
"""

FIRE = "camping/fire/"
COOK = "camping/cooking/"
LIGHT = "camping/light/"
GEAR = "camping/gear/"
SEAT = "camping/seating/"
TABLE = "camping/tables/"
COMMON_TAGS = "camping camp campsite outdoor"

BUILD_CAMP, ASSETS_CAMP, PAINTS_CAMP = {}, {}, {}


def _group(name, script, tags, rows):
    """One build group. Each row is (id, name, type, extra tags, variant group or None); `tags` go on every model of the group."""
    BUILD_CAMP[name] = {"script": script, "ids": [row[0] for row in rows]}
    for aid, label, type_, extra, group in rows:
        words = f"{COMMON_TAGS} {tags} {extra}".split()
        ASSETS_CAMP[aid] = {"name": label, "type": type_, "tags": " ".join(dict.fromkeys(words)), "group": group}


_group("camp_fire", "camp_fire.py", "fire campfire", (
    ("CP_FireRing_01", "Fire ring, laid", FIRE + "ring", "new stone wood unlit firepit", "cp-fire-ring"),
    ("CP_FireRing_02", "Fire ring, burning", FIRE + "ring", "new stone flames burning light sound night firepit", "cp-fire-ring"),
    ("CP_FireRing_03", "Fire ring, embers", FIRE + "ring", "weathered stone embers coals glowing light sound night", "cp-fire-ring"),
    ("CP_FireRing_04", "Fire ring, cold ashes", FIRE + "ring", "weathered stone ash burnt-out cold", "cp-fire-ring"),
    ("CP_FireRing_05", "Fire ring, empty", FIRE + "ring", "weathered stone empty stones", "cp-fire-ring"),
    ("CP_FireLay_01", "Fire lay, tepee", FIRE + "lay", "new wood kindling unlit tipi", "cp-fire-lay"),
    ("CP_FireLay_02", "Fire lay, log cabin", FIRE + "lay", "new wood kindling unlit", "cp-fire-lay"),
    ("CP_FireLay_03", "Fire lay, star", FIRE + "lay", "new wood kindling unlit logs", "cp-fire-lay"),
    ("CP_FireTripod_01", "Cooking tripod with pot", FIRE + "tripod", "weathered pot chain cauldron cooking", None),
    ("CP_FireGrate_01", "Folding fire grill", FIRE + "grate", "new grill grate metal folding cooking", None),
    ("CP_FirePit_01", "Park fire ring with grate", FIRE + "pit", "weathered steel grill park swinging firepit", None),
    ("CP_MarshmallowStick_01", "Marshmallow sticks", FIRE + "stick", "new marshmallow toasting food picnic", None),
))

_group("camp_cook", "camp_cook.py", "cooking kitchen picnic", (
    ("CP_Stove_01", "Canister stove", COOK + "stove", "new burner backpacking gas", "cp-stove"),
    ("CP_Stove_02", "Two-burner stove", COOK + "stove", "new burner case lid gas", "cp-stove"),
    ("CP_GasCanister_01", "Gas canister, squat", COOK + "canister", "new fuel backpacking", "cp-canister"),
    ("CP_GasCanister_02", "Gas bottle, green", COOK + "canister", "new fuel propane", "cp-canister"),
    ("CP_CampKettle_01", "Camp kettle", COOK + "kettle", "weathered enamel bail coffee water", None),
    ("CP_CampPot_01", "Camp pot with lid", COOK + "pot", "weathered enamel bail lid", "cp-pot"),
    ("CP_CampPot_02", "Nesting pot set", COOK + "pot", "new backpacking nested", "cp-pot"),
    ("CP_FryingPan_01", "Cast iron pan", COOK + "pan", "weathered skillet iron", "cp-pan"),
    ("CP_FryingPan_02", "Folding handle pan", COOK + "pan", "new skillet folding", "cp-pan"),
    ("CP_MessKit_01", "Mess kit", COOK + "mess-kit", "new tin plate cutlery", None),
    ("CP_EnamelMug_01", "Enamel mug", COOK + "mug", "weathered enamel cup coffee", "cp-mug"),
    ("CP_EnamelMug_02", "Enamel mugs, hanging", COOK + "mug", "weathered enamel cups pair", "cp-mug"),
    ("CP_EnamelPlate_01", "Enamel plate with cutlery", COOK + "plate", "weathered enamel fork knife spoon", None),
    ("CP_WaterJug_01", "Water jug with tap", COOK + "water-jug", "new water container drinking", None),
))

_group("camp_gear", "camp_gear.py", "hiking gear", (
    ("CP_LanternGas_01", "Gas lantern", LIGHT + "lantern", "new lamp light night mantle", "cp-lantern"),
    ("CP_LanternElectric_01", "Electric lantern", LIGHT + "lantern", "new lamp light night battery led", "cp-lantern"),
    ("CP_LanternElectric_02", "Electric lantern, folded", LIGHT + "lantern", "new lamp light night battery collapsed", "cp-lantern"),
    ("CP_Headlamp_01", "Headlamp", LIGHT + "headlamp", "new torch light night strap", None),
    ("CP_Hatchet_01", "Hatchet", GEAR + "hatchet", "new tool wood chopping", None),
    ("CP_FoldingSaw_01", "Folding saw", GEAR + "saw", "new tool wood blade", None),
    ("CP_Canteen_01", "Canteen", GEAR + "canteen", "weathered water bottle cloth", "cp-canteen"),
    ("CP_Canteen_02", "Metal water bottle", GEAR + "canteen", "new water bottle steel", "cp-canteen"),
    ("CP_Compass_01", "Compass", GEAR + "compass", "new navigation orienteering lid", None),
    ("CP_Map_01", "Trail map, open", GEAR + "map", "new navigation paper orienteering", "cp-map"),
    ("CP_Map_02", "Trail map, folded", GEAR + "map", "new navigation paper orienteering", "cp-map"),
    ("CP_Binoculars_01", "Binoculars", GEAR + "binoculars", "new optics birdwatching", None),
    ("CP_TrekkingPoles_01", "Trekking poles", GEAR + "poles", "new walking pair", "cp-stick"),
    ("CP_WalkingStick_01", "Walking stick", GEAR + "poles", "weathered wood walking staff", "cp-stick"),
    ("CP_BearCanister_01", "Bear canister", GEAR + "canister", "new food storage wildlife", None),
    ("CP_Clothesline_01", "Clothesline with towels", GEAR + "clothesline", "weathered towels pegs washing laundry", None),
    ("CP_Carabiner_01", "Carabiner", GEAR + "carabiner", "new climbing clip metal", None),
    ("CP_TentPegs_01", "Tent pegs and mallet", GEAR + "pegs", "new stakes hammer tent", None),
))

_group("camp_seats", "camp_seats.py", "furniture picnic", (
    ("CP_CampChair_01", "Quad camp chair", SEAT + "chair", "new folding chair seat arms", "cp-chair"),
    ("CP_CampChair_02", "Low beach chair", SEAT + "chair", "new folding chair seat beach", "cp-chair"),
    ("CP_CampChair_03", "Director's chair", SEAT + "chair", "weathered folding chair seat wood canvas", "cp-chair"),
    ("CP_CampStool_01", "Tripod stool", SEAT + "stool", "weathered folding stool seat canvas", None),
    ("CP_LogBench_01", "Log bench", SEAT + "bench", "weathered log wood rustic seat", "cp-bench"),
    ("CP_LogBench_02", "Split log bench", SEAT + "bench", "weathered log wood rustic seat", "cp-bench"),
    ("CP_FoldingTable_01", "Folding table", TABLE + "folding", "new table portable", "cp-table"),
    ("CP_FoldingTable_02", "Roll-top table", TABLE + "folding", "new table portable slats", "cp-table"),
    ("CP_PicnicTable_01", "Picnic table", TABLE + "picnic", "weathered table bench wood park", None),
))


# ----- colour templates -------------------------------------------------------------------------------------------------------------

def _paint(ids, base, parts, **presets):
    """Give each of `ids` (without CP_) the same PAINTS entry: `parts` is {name: swatch as built}, a preset is its swatches in that
    order, underscores in its name read as spaces."""
    for aid in ids.split():
        PAINTS_CAMP[f"CP_{aid}"] = {"base": base, "parts": parts, "presets": {
            name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


# enamelware: blue, white, red and green bodies
_paint("CampKettle_01", "Blue", {"Body": "truck_blue", "Rim and foot": "navy"}, White=("enamel_white", "navy"),
       Red=("label_red", "rust_dark"), Green=("tractor_green", "leaf_dark"))
_paint("CampPot_01", "Cream and green", {"Body": "tractor_green", "Inside": "enamel_white", "Rim": "navy"},
       Blue=("truck_blue", "enamel_white", "navy"), Red=("label_red", "enamel_white", "rust_dark"),
       White=("paint_white", "enamel_white", "navy"))
_paint("EnamelMug_01", "White", {"Body": "enamel_white", "Rim": "navy"}, Blue=("truck_blue", "navy"), Red=("label_red", "rust_dark"),
       Green=("tractor_green", "leaf_dark"))
_paint("EnamelPlate_01", "White", {"Plate": "enamel_white", "Rim": "navy"}, Blue=("truck_blue", "navy"), Red=("label_red", "rust_dark"),
       Green=("tractor_green", "leaf_dark"))
_paint("WaterJug_01", "Blue", {"Jug": "truck_blue", "Label": "label_blue"}, White=("paint_white", "truck_blue"),
       Red=("label_red", "rust_dark"), Green=("tractor_green", "leaf_dark"))
_paint("GasCanister_02", "Green", {"Bottle": "tractor_green", "Label": "label_white"}, Blue=("truck_blue", "label_white"),
       Red=("label_red", "label_white"))
_paint("Stove_02", "Green", {"Case": "tractor_green", "Label": "label_white"}, Blue=("truck_blue", "label_white"),
       Red=("label_red", "label_white"), Grey=("office_grey", "label_white"))

# lanterns, bottles and other gear
_paint("LanternGas_01", "Green", {"Tank and cap": "tractor_green", "Pump knob": "label_red"}, Red=("label_red", "black"),
       Blue=("truck_blue", "label_red"), Black=("black", "label_red"))
_paint("LanternElectric_01 LanternElectric_02", "Blue", {"Body": "truck_blue", "Button": "basket_orange"},
       Red=("label_red", "label_white"), Green=("tractor_green", "basket_orange"), Orange=("basket_orange", "black"))
_paint("Canteen_01", "Green", {"Cover": "fabric_green", "Strap": "dark_brown"}, Tan=("tan", "dark_brown"), Blue=("fabric_blue", "black"),
       Red=("cloth_red", "black"))
_paint("Canteen_02", "Red", {"Body": "label_red", "Band": "paint_white"}, Blue=("truck_blue", "paint_white"),
       Green=("tractor_green", "paint_white"), Black=("black", "metal_galv"))
_paint("Compass_01", "Green", {"Case": "fabric_green"}, Red=("label_red",), Blue=("truck_blue",), Black=("black",))
_paint("Carabiner_01", "Red", {"Frame": "label_red"}, Blue=("truck_blue",), Green=("tractor_green",), Black=("black",))
_paint("FoldingSaw_01", "Orange", {"Grip": "basket_orange"}, Red=("label_red",), Yellow=("paint_yellow",), Green=("tractor_green",))
_paint("Clothesline_01", "Red and blue", {"Blue towel": "truck_blue", "Red towel": "label_red", "White stripes": "paint_white",
                                          "Cream stripes": "lamp_shade"},
       Green_and_tan=("tractor_green", "tan", "paint_white", "lamp_shade"),
       Orange_and_grey=("basket_orange", "fabric_grey", "paint_white", "lamp_shade"))

# chair cloth: blue, red, green, grey and tan
_CLOTH = {"Blue": "truck_blue", "Red": "barn_red", "Green": "fabric_green", "Grey": "fabric_grey", "Tan": "tan"}


def _cloth(ids, base, extra=None):
    """Chair cloth templates for `ids`: the cloth as built is `base`; `extra` is (part, swatch) for a second cloth that stays."""
    keep = dict([extra] if extra else [])
    others = {name: (swatch, *keep.values()) for name, swatch in _CLOTH.items() if name != base}
    _paint(ids, base, {"Cloth": _CLOTH[base], **keep}, **others)


_cloth("CampChair_01", "Blue")
_cloth("CampChair_03", "Green")
_cloth("CampStool_01", "Tan")
_paint("CampChair_02", "Red stripe", {"Stripe": "barn_red", "Cloth": "tan"}, Blue_stripe=("truck_blue", "linen"),
       Green_stripe=("fabric_green", "tan"), Grey=("fabric_grey", "hair_grey"))

# timber: new and weathered
_paint("PicnicTable_01", "New", {"Boards": "wood_light", "Frame": "wood_dark"}, Weathered=("wood_grey", "dead_wood"),
       Stained=("wood_dark", "dark_brown"), Painted_green=("fabric_green", "leaf_dark"))
_paint("FoldingTable_01", "New", {"Top": "wood_light", "Legs": "metal_dark"}, Weathered=("wood_grey", "metal_dark"),
       Dark=("wood_dark", "black"))
_paint("FoldingTable_02", "New", {"Pale slats": "wood_light", "Dark slats": "wood_dark"}, Weathered=("wood_grey", "dead_wood"),
       Painted_green=("fabric_green", "leaf_dark"))
_paint("LogBench_01 LogBench_02", "Brown bark", {"Bark": "bark", "Light bark": "log", "Sawn wood": "wood_light"},
       Weathered=("dead_wood", "wood_grey", "linen"), Birch=("linen", "label_white", "wood_light"),
       Dark=("dark_brown", "leather_brown", "tan"))
_paint("WalkingStick_01", "Brown", {"Wood": "log", "Peeled wood": "wood_light"}, Weathered=("wood_grey", "linen"),
       Dark=("dark_brown", "tan"))

# fires: wood by its colour, rings by their stone
_paint("FireLay_01 FireLay_02 FireLay_03", "Brown wood", {"Bark": "bark", "Split wood": "log", "Kindling": "straw"},
       Weathered=("dead_wood", "wood_grey", "hay"), Birch=("linen", "wood_light", "straw"), Dark=("dark_brown", "leather_brown", "hay"))
_STONE = {"Stones": "rock", "Pale stones": "concrete"}
_paint("FireRing_01 FireRing_02 FireRing_03 FireRing_04 FireRing_05", "Granite", _STONE, Sandstone=("tan", "stucco"),
       Slate=("shingle", "fabric_grey"), River_stone=("hair_grey", "linen"), Red_stone=("terracotta", "tan_uniform"))
