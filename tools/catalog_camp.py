"""Camping (art/scripts/camp_fire.py, camp_cook.py, camp_gear.py, camp_seats.py,
camp_sleep.py, camp_fishing.py,
camp_shelter.py, camp_site.py; docs/assets/briefs/camping.md): how the models are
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
SLEEP = "camping/sleeping/"
FISH = "camping/fishing/"
SHELTER = "camping/shelter/"
SITE = "camping/site/"
BOATS = "camping/boats/"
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


_group("camp_sleep", "camp_sleep.py", "sleeping bed night tent", (
    ("CP_SleepingBag_01", "Sleeping bag, rolled", SLEEP + "bag", "new rolled stuffed straps", "cp-sleeping-bag"),
    ("CP_SleepingBag_02", "Mummy bag, closed", SLEEP + "bag", "new mummy quilted down hood", "cp-sleeping-bag"),
    ("CP_SleepingBag_03", "Mummy bag, open", SLEEP + "bag", "new mummy quilted unzipped lining", "cp-sleeping-bag"),
    ("CP_SleepingBag_04", "Rectangular bag", SLEEP + "bag", "new quilted flannel square", "cp-sleeping-bag"),
    ("CP_FoamMat_01", "Foam mat, flat", SLEEP + "mat", "new foam pad ridged", "cp-foam-mat"),
    ("CP_FoamMat_02", "Foam mat, rolled", SLEEP + "mat", "new foam pad rolled straps", "cp-foam-mat"),
    ("CP_AirMattress_01", "Double air mattress", SLEEP + "mattress", "new inflatable airbed double valve", None),
    ("CP_Cot_01", "Folding cot", SLEEP + "cot", "new camp bed folding canvas", None),
    ("CP_CampPillow_01", "Camp pillow", SLEEP + "pillow", "new cushion headrest", "cp-pillow"),
    ("CP_CampPillow_02", "Rolled jacket pillow", SLEEP + "pillow", "weathered coat jacket cushion", "cp-pillow"),
))

_group("camp_fishing", "camp_fishing.py", "fishing angling lake river", (
    ("CP_FishingRod_01", "Spinning rod", FISH + "rod", "new reel lure pole", "cp-fishing-rod"),
    ("CP_FishingRod_02", "Fly rod", FISH + "rod", "new reel fly pole", "cp-fishing-rod"),
    ("CP_FishingRod_03", "Cane pole with bobber", FISH + "rod", "weathered bamboo float hook pole", "cp-fishing-rod"),
    ("CP_TackleBox_01", "Tackle box, open", FISH + "tackle-box", "new lures tray lid hooks", None),
    ("CP_LandingNet_01", "Landing net", FISH + "net", "new catch hoop mesh", None),
    ("CP_BaitBucket_01", "Bait pail with worms", FISH + "bait", "weathered tin bucket worms soil", None),
    ("CP_Creel_01", "Wicker creel", FISH + "creel", "weathered basket catch lid strap", None),
    ("CP_RodHolder_01", "Bank stick rod rest", FISH + "rod-rest", "new holder spike fork", None),
    ("CP_Lures_01", "Lures on a board", FISH + "lures", "new spoon spinner plug hooks float", None),
    ("CP_Paddle_01", "Canoe paddle", FISH + "paddle", "new canoe boat oar wood", None),
    ("CP_LifeJacket_01", "Life jacket", FISH + "life-jacket", "new buoyancy vest boat safety", None),
))


_group("camp_shelter", "camp_shelter.py", "shelter tent camping-ground", (
    ("CP_TentDome_01", "Dome tent", SHELTER + "tent", "new dome door flap", "cp-tent"),
    ("CP_TentDome_02", "Dome tent with porch", SHELTER + "tent", "new dome porch door flap", "cp-tent"),
    ("CP_TentRidge_01", "Ridge tent", SHELTER + "tent", "new a-frame scout door flaps", "cp-tent"),
    ("CP_TentSolo_01", "One-person tunnel tent", SHELTER + "tent", "new tunnel backpacking small door", "cp-tent"),
    ("CP_TentCabin_01", "Family cabin tent", SHELTER + "tent", "new family large windows door", "cp-tent"),
    ("CP_TentWall_01", "Canvas wall tent", SHELTER + "tent", "weathered canvas hunting outfitter doors stove", "cp-tent"),
    ("CP_TentCollapsed_01", "Collapsed tent", SHELTER + "tent", "damaged fallen broken abandoned", "cp-tent"),
    ("CP_TentTorn_01", "Torn tent", SHELTER + "tent", "damaged ripped abandoned storm", "cp-tent"),
    ("CP_Tarp_01", "Lean-to tarp", SHELTER + "tarp", "new lean-to rain cover", "cp-tarp"),
    ("CP_Tarp_02", "Diamond tarp", SHELTER + "tarp", "new rain cover ridge rope", "cp-tarp"),
    ("CP_ScreenHouse_01", "Screen house", SHELTER + "screen-house", "new mesh gazebo bug insect door", None),
    ("CP_Canopy_01", "Pop-up canopy", SHELTER + "canopy", "new gazebo shade awning market", None),
    ("CP_Hammock_01", "Hammock on posts", SHELTER + "hammock", "new striped swing relax", "cp-hammock"),
    ("CP_Hammock_02", "Camping hammock with fly", SHELTER + "hammock", "new backpacking rain fly trees", "cp-hammock"),
))

_group("camp_site", "camp_site.py", "site campground park", (
    ("CP_SitePost_01", "Pitch post, numbered", SITE + "post", "weathered number wood marker", "cp-site-post"),
    ("CP_SitePost_02", "Pitch post, plain", SITE + "post", "weathered wood marker", "cp-site-post"),
    ("CP_TrailSign_01", "Trail arrow sign", SITE + "sign", "weathered wood arrow trail waymark", "cp-trail-sign"),
    ("CP_TrailSign_02", "Trail sign, two arrows", SITE + "sign", "weathered wood arrows junction", "cp-trail-sign"),
    ("CP_TrailSign_03", "Low trail sign", SITE + "sign", "weathered wood routed entrance", "cp-trail-sign"),
    ("CP_InfoBoard_01", "Information board", SITE + "info-board", "weathered notice map roof", None),
    ("CP_FoodLocker_01", "Food locker", SITE + "food-locker", "new steel bear-proof storage doors", None),
    ("CP_TentPad_01", "Gravel tent pad", SITE + "tent-pad", "new pitch gravel timber", None),
    ("CP_TrailMarker_01", "Trail marker post", SITE + "marker", "weathered blaze waymark wood", None),
    ("CP_WaterTap_01", "Camp water tap", SITE + "water-tap", "weathered standpipe drinking faucet", None),
    ("CP_TrailCamera_01", "Trail camera on a stump", SITE + "camera", "new wildlife game camera", None),
))


_group("camp_lake", "camp_lake.py", "lake boating shore", (
    ("CP_Canoe_01", "Canoe", BOATS + "canoe", "new boat paddle seats sit water", "cp-canoe"),
    ("CP_CanoeStored_01", "Canoe turned over on logs", BOATS + "canoe", "weathered boat stored upside-down logs", "cp-canoe"),
    ("CP_BoatRamp_01", "Boat ramp with dock", BOATS + "ramp", "weathered slipway launch concrete dock jetty pier riprap", None),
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
       Red=("label_red", "label_white"), Gray=("office_grey", "label_white"))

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
_paint("Clothesline_01", "Red and blue", {"Right towel": "truck_blue", "Left towel": "label_red", "Left towel stripe": "paint_white",
                                          "Right towel stripe": "lamp_shade"},
       Green_and_tan=("tractor_green", "tan", "paint_white", "lamp_shade"),
       Orange_and_grey=("basket_orange", "fabric_grey", "paint_white", "lamp_shade"))

# chair cloth: blue, red, green, grey and tan
_CLOTH = {"Blue": "truck_blue", "Red": "barn_red", "Green": "fabric_green", "Gray": "fabric_grey", "Tan": "tan"}


def _cloth(ids, base, extra=None):
    """Chair cloth templates for `ids`: the cloth as built is `base`; `extra` is (part, swatch) for a second cloth that stays."""
    keep = dict([extra] if extra else [])
    others = {name: (swatch, *keep.values()) for name, swatch in _CLOTH.items() if name != base}
    _paint(ids, base, {"Cloth": _CLOTH[base], **keep}, **others)


_cloth("CampChair_01", "Blue")
_cloth("CampChair_03", "Green")
_cloth("CampStool_01", "Tan")
_paint("CampChair_02", "Red stripe", {"Stripe": "barn_red", "Cloth": "tan"}, Blue_stripe=("truck_blue", "linen"),
       Green_stripe=("fabric_green", "tan"), Gray=("fabric_grey", "hair_grey"))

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
_paint("WalkingStick_01", "Brown", {"Stick": "log", "Peeled wood": "wood_light"}, Weathered=("wood_grey", "linen"),
       Dark=("dark_brown", "tan"))

# fires: wood by its colour, rings by their stone
_paint("FireLay_01", "Brown wood", {"Bark": "bark", "Split wood": "log", "Kindling": "fabric_brown"},
       Weathered=("dead_wood", "wood_grey", "fur_grey"), Birch=("linen", "wood_light", "fabric_brown"),
       Dark=("dark_brown", "leather_brown", "bark"))
_paint("FireLay_02 FireLay_03", "Brown wood", {"Bark": "bark", "Split wood": "log", "Kindling": "straw"},
       Weathered=("dead_wood", "wood_grey", "hay"), Birch=("linen", "wood_light", "straw"), Dark=("dark_brown", "leather_brown", "hay"))
_STONE = {"Stones": "rock", "Pale stones": "concrete"}
_paint("FireRing_01 FireRing_02 FireRing_03 FireRing_04 FireRing_05", "Granite", _STONE, Sandstone=("tan", "stucco"),
       Slate=("shingle", "fabric_grey"), River_stone=("hair_grey", "linen"), Red_stone=("terracotta", "tan_uniform"))

# sleeping: bags in orange, green, blue, tan canvas and grey; the other soft things follow
TAN_CANVAS = "Tan canvas"
_TENT = {"Orange": "basket_orange", "Green": "fabric_green", "Blue": "fabric_blue", TAN_CANVAS: "tan", "Gray": "fabric_grey"}
for _number, _built in (("01", "Orange"), ("02", "Blue"), ("03", "Green"), ("04", TAN_CANVAS)):
    _paint(f"SleepingBag_{_number}", _built, {"Bag": _TENT[_built]},
           **{name: (swatch,) for name, swatch in _TENT.items() if name != _built})
_paint("FoamMat_01 FoamMat_02", "Yellow", {"Foam": "tennis_yellow"}, Blue=("fabric_blue",), Green=("fabric_green",),
       Orange=("basket_orange",), Gray=("fabric_grey",))
_paint("AirMattress_01", "Blue", {"Top": "fabric_blue", "Sides": "fabric_grey"}, Green=("fabric_green", "fabric_grey"),
       Tan_canvas=("tan", "leather_brown"), Orange=("basket_orange", "fabric_grey"), Gray=("fabric_grey", "office_dark"))
_paint("Cot_01", "Green", {"Canvas": "fabric_green", "Edges": "office_dark"}, Blue=("fabric_blue", "navy"),
       Tan_canvas=("tan", "leather_brown"), Orange=("basket_orange", "office_dark"), Gray=("fabric_grey", "office_dark"))
_paint("CampPillow_01", "Blue", {"Case": "fabric_blue"}, Green=("fabric_green",), Orange=("basket_orange",),
       Tan_canvas=("tan",), Gray=("fabric_grey",))
_paint("CampPillow_02", "Green", {"Jacket": "fabric_green"}, Blue=("fabric_blue",), Orange=("basket_orange",),
       Gray=("fabric_grey",))

# fishing: rods, the tackle box, the life jacket and the paddle in their shop colours
_paint("FishingRod_01", "Blue", {"Blank": "book_blue"}, Black=("black",), Red=("label_red",), Green=("tractor_green",))
_paint("FishingRod_02", "Green", {"Blank": "roof_green"}, Burgundy=("barn_red",), Blue=("truck_blue",), Black=("black",))
_paint("FishingRod_03", "Bamboo", {"Cane": "straw", "Joints": "wood_dark"}, Dark=("tan", "dark_brown"),
       Weathered=("wood_grey", "dead_wood"))
_paint("TackleBox_01", "Green", {"Box": "tractor_green"}, Red=("label_red",), Blue=("truck_blue",), Gray=("fabric_grey",))
_paint("LifeJacket_01", "Orange", {"Vest": "basket_orange", "Band": "hi_vis"}, Red=("label_red", "paint_white"),
       Yellow=("paint_yellow", "paint_white"), Blue=("truck_blue", "hi_vis"))
_paint("Paddle_01", "New", {"Shaft and blade": "wood_light", "Grip": "wood_dark", "Tip": "label_red"},
       Weathered=("wood_grey", "dead_wood", "rust_dark"), Blue_tip=("wood_light", "wood_dark", "truck_blue"),
       Green_tip=("wood_light", "wood_dark", "tractor_green"))

# shelters: cloth in orange, green, blue, tan canvas and grey


def _tent(ids, base, parts, second):
    """Tent cloth templates: `parts` is (first part, second part) with the swatches as built in `base`; each other colour takes the
    first part and `second` the second, unless that would leave both alike."""
    names, built = zip(*parts.items())
    presets = {}
    for name, swatch in _TENT.items():
        if name != base:
            presets[name] = (swatch, "cream" if swatch == second else second)
    _paint(ids, base, dict(zip(names, built)), **presets)


_tent("TentDome_01 TentCollapsed_01", "Orange", {"Fly": "basket_orange", "Panel": "cream"}, "cream")
_tent("TentDome_02", "Green", {"Fly": "fabric_green", "Panel": "tan"}, "tan")
_tent("TentRidge_01", "Blue", {"Walls": "fabric_blue", "Doors": "cream"}, "cream")
_tent("TentTorn_01", "Green", {"Walls": "fabric_green", "Door": "cream"}, "cream")
_tent("TentCabin_01", "Green", {"Walls": "fabric_green", "Roof and door": "tan"}, "tan")
_paint("TentSolo_01", "Mustard", {"Fly": "fabric_mustard", "Door": "fabric_grey"},
       **{name: (swatch, "office_dark" if swatch == "fabric_grey" else "fabric_grey") for name, swatch in _TENT.items()})
_paint("TentWall_01", TAN_CANVAS, {"Walls": "tan", "Roof and doors": "cream"},
       **{name: (swatch, "cream") for name, swatch in _TENT.items() if name != TAN_CANVAS})
_paint("Tarp_01", "Blue", {"Tarp": "label_blue", "Edge": "cream"},
       **{name: (swatch, "cream") for name, swatch in _TENT.items() if name != "Blue"})
_paint("Tarp_02", "Green", {"Tarp": "fabric_green"}, **{name: (swatch,) for name, swatch in _TENT.items() if name != "Green"})
_paint("ScreenHouse_01", "Green", {"Skirt": "fabric_green", "Roof edge": "tan", "Roof": "cream"},
       Orange=("basket_orange", "tan", "cream"), Blue=("fabric_blue", "truck_blue", "cream"),
       Tan_canvas=("tan", "leather_brown", "cream"), Gray=("fabric_grey", "office_dark", "paint_white"))
_paint("Canopy_01", "Blue", {"Top": "truck_blue", "Valance": "cream"}, Red=("label_red", "cream"), Green=("fabric_green", "cream"),
       Orange=("basket_orange", "cream"), Gray=("fabric_grey", "paint_white"), Tan_canvas=("tan", "cream"))
_paint("Hammock_01", "Orange", {"Stripe": "basket_orange", "Cloth": "cream", "Posts": "log"},
       Green=("fabric_green", "cream", "log"), Blue=("fabric_blue", "linen", "wood_grey"),
       Tan_canvas=("leather_brown", "tan", "wood_light"), Gray=("fabric_grey", "linen", "wood_grey"))
_paint("Hammock_02", "Green", {"Bed": "fabric_green", "Stripes": "tan", "Fly": "label_blue"},
       Orange=("basket_orange", "cream", "fabric_grey"), Blue=("fabric_blue", "cream", "truck_blue"),
       Gray=("fabric_grey", "linen", "office_dark"), Tan_canvas=("tan", "cream", "fabric_green"))

# the campsite's timber, new and weathered, and its steel
_paint("SitePost_01 SitePost_02 TrailMarker_01 WaterTap_01", "Brown", {"Post": "log"}, New=("wood_light",),
       Weathered=("wood_grey",), Dark=("dark_brown",))
_paint("TrailSign_01 TrailSign_02", "Brown", {"Post": "log", "Board": "wood_light"}, New=("wood_light", "straw"),
       Weathered=("wood_grey", "linen"), Dark=("dark_brown", "tan"))
_paint("TrailSign_03", "Brown", {"Posts": "log", "Board": "wood_dark", "Routed edge": "wood_light"},
       New=("wood_light", "tan", "linen"), Weathered=("wood_grey", "dead_wood", "linen"))
_paint("InfoBoard_01", "Green roof", {"Posts": "log", "Frame": "wood_dark", "Roof": "roof_green"},
       New=("wood_light", "tan", "roof_green"), Weathered=("wood_grey", "dead_wood", "fabric_grey"),
       Red_roof=("log", "wood_dark", "barn_red"))
_paint("TentPad_01", "Brown", {"Timber": "log", "End timber": "wood_dark"}, New=("wood_light", "tan"),
       Weathered=("wood_grey", "dead_wood"))
_paint("FoodLocker_01", "Dark grey", {"Case": "office_dark"}, Green=("tractor_green",), Brown=("dark_brown",),
       Gray=("office_grey",))
_paint("TrailCamera_01", "Green", {"Case": "fabric_green"}, Brown=("leather_brown",), Tan=("tan",), Gray=("fabric_grey",))

# canoes: the outside, the inside, the gunwales, the woodwork (seats, yoke, end decks and ribs)
_paint("Canoe_01 CanoeStored_01", "Green", {"Outside": "roof_green", "Inside": "tan_uniform", "Gunwales": "wood_dark",
       "Woodwork": "teddy"}, Red=("label_red", "tan_uniform", "wood_dark", "teddy"),
       Blue=("truck_blue", "tan_uniform", "wood_dark", "teddy"), Aluminum_gray=("metal_galv", "office_grey", "metal_dark", "teddy"),
       Wood=("teddy", "wood_light", "wood_dark", "tan"))
# the dock: new wood as built, or gone gray
_paint("BoatRamp_01", "New wood", {"Dock planks": ("teddy", "wood_grey"), "Dock frame": "wood_dark"},
       Weathered_wood=("wood_grey", "dead_wood"))
