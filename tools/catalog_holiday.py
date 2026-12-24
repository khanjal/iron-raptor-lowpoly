"""The holiday set (art/scripts/holiday.py, holiday_sleigh.py, holiday_tree.py; docs/assets/briefs/holiday.md): how the models are
built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_HOLIDAY, ASSETS_HOLIDAY and PAINTS_HOLIDAY at its end.
"""

HOLIDAY = "decor/holiday/"
COMMON_TAGS = "holiday christmas winter festive decoration new"
HALLOWEEN_TAGS = "holiday halloween autumn spooky decoration new"
EASTER_TAGS = "holiday easter spring festive decoration new"
VALENTINE_TAGS = "holiday valentine love festive decoration new"
PARTY_TAGS = "holiday party birthday festive decoration new"

BUILD_HOLIDAY, ASSETS_HOLIDAY, PAINTS_HOLIDAY = {}, {}, {}


def _group(name, script, rows, common=COMMON_TAGS):
    """One build group. Each row is (id, name, kind, extra tags, variant group or None)."""
    BUILD_HOLIDAY[name] = {"script": script, "ids": [row[0] for row in rows]}
    for aid, label, kind, extra, group in rows:
        words = f"{common} {extra}".split()
        ASSETS_HOLIDAY[aid] = {"name": label, "type": HOLIDAY + kind, "tags": " ".join(dict.fromkeys(words)), "group": group}


_group("holiday_sleigh", "holiday_sleigh.py", (
    ("GD_Sleigh_01", "Sleigh with reindeer", "sleigh", "sleigh sled reindeer flying night sky rooftop yard", None),
))

_group("holiday", "holiday.py", (
    ("GD_StringLights_01", "String lights, straight", "string-lights", "lights bulbs cord hanging night modular", "gd-string-lights"),
    ("GD_StringLights_02", "String lights, corner", "string-lights", "lights bulbs cord hanging night modular corner", "gd-string-lights"),
    ("GD_StringLights_03", "String lights, end with plug", "string-lights", "lights bulbs cord hanging night modular plug",
     "gd-string-lights"),
    ("GD_Wreath_01", "Wreath with red bow", "wreath", "fir evergreen berries ribbon door wall red green", "gd-wreath"),
    ("GD_Wreath_02", "Twig wreath with gold bow", "wreath", "twig pinecone ribbon door wall rustic brown gold", "gd-wreath"),
    ("GD_Snowman_01", "Snowman", "snowman", "snow yard top-hat scarf carrot white", "gd-snowman"),
    ("GD_Snowman_02", "Snowman, small", "snowman", "snow yard child cap scarf carrot white", "gd-snowman"),
    ("GD_Present_01", "Wrapped present", "present", "gift box ribbon bow red gold", "gd-present"),
    ("GD_Present_02", "Wrapped present, flat", "present", "gift box ribbon bow green white", "gd-present"),
))

_group("holiday_tree", "holiday_tree.py", (
    ("GD_ChristmasTree_01", "Christmas tree, decorated", "tree", "tree fir baubles ornaments lights star stand indoor green",
     "gd-christmas-tree"),
    ("GD_ChristmasTree_02", "Christmas tree, snowy", "tree", "tree fir snow bare stand outdoor green white", "gd-christmas-tree"),
))

_group("holiday_pumpkin", "holiday_pumpkin.py", (
    ("GD_Pumpkin_01", "Carved pumpkin, friendly", "pumpkin", "jack-o-lantern carved glow candle lid smile orange", "gd-pumpkin"),
    ("GD_Pumpkin_02", "Carved pumpkin, scary", "pumpkin", "jack-o-lantern carved glow candle lid teeth orange", "gd-pumpkin"),
    ("GD_Pumpkin_03", "Carved pumpkin, crooked", "pumpkin", "jack-o-lantern carved glow candle lid orange", "gd-pumpkin"),
    ("GD_Pumpkin_04", "Pumpkin, uncarved", "pumpkin", "whole porch orange", "gd-pumpkin"),
    ("GD_PumpkinHead_01", "Pumpkin head", "pumpkin-head", "scarecrow mask jack-o-lantern orange wearable", None),
    ("FM_Scarecrow_02", "Scarecrow with pumpkin head", "scarecrow", "field straw jack-o-lantern yard", "fm-scarecrow"),
), HALLOWEEN_TAGS)

_group("holiday_halloween", "holiday_halloween.py", (
    ("GD_Witch_01", "Witch on a broom", "witch", "flying night sky silhouette broomstick hat cloak", None),
    ("GD_PaperBat_01", "Paper bat", "paper-bat", "bat cutout wall window black", "gd-paper-bat"),
    ("GD_PaperBat_02", "Paper bats on a string", "paper-bat", "bat cutout hanging string black", "gd-paper-bat"),
    ("GD_PaperBat_03", "Paper bats, wall cluster", "paper-bat", "bat cutout wall flock black", "gd-paper-bat"),
    ("GD_Cobweb_01", "Cobweb corner", "cobweb", "spider web corner wall white", None),
), HALLOWEEN_TAGS)

_group("holiday_eggs", "holiday_eggs.py", (
    ("GD_Egg_01", "Painted egg, stripes", "egg", "easter egg painted pattern stripes", "gd-egg"),
    ("GD_Egg_02", "Painted egg, zigzag", "egg", "easter egg painted pattern zigzag", "gd-egg"),
    ("GD_Egg_03", "Painted egg, dots", "egg", "easter egg painted pattern dots spots", "gd-egg"),
    ("GD_Egg_04", "Painted egg, bands", "egg", "easter egg painted pattern bands", "gd-egg"),
    ("GD_Egg_05", "Painted egg, waves", "egg", "easter egg painted pattern waves", "gd-egg"),
    ("GD_Egg_06", "Painted egg, diamonds", "egg", "easter egg painted pattern diamonds", "gd-egg"),
    ("GD_EggBasket_01", "Basket of painted eggs", "egg", "easter basket straw eggs handle", "gd-egg"),
), EASTER_TAGS)

_group("holiday_party", "holiday_party.py", (
    ("GD_Bunting_01", "Bunting", "bunting", "flags garland cord hanging modular party fete", None),
    ("GD_PaperHeart_01", "Paper heart", "heart", "paper red hanging cutout", "gd-paper-heart"),
    ("GD_PaperHeart_02", "Paper heart garland", "heart", "paper red garland cord hanging", "gd-paper-heart"),
    ("GD_PaperHeart_03", "Heart on a stick", "heart", "paper red stick prop", "gd-paper-heart"),
    ("GD_PartyHat_01", "Party hat, stripes", "party-hat", "cone pompom elastic wearable stripes", "gd-party-hat"),
    ("GD_PartyHat_02", "Party hat, dots", "party-hat", "cone pompom elastic wearable dots", "gd-party-hat"),
    ("GD_PartyHat_03", "Party hat, zigzag", "party-hat", "cone pompom elastic wearable zigzag", "gd-party-hat"),
    ("GD_PaperCrown_01", "Paper crown", "party-hat", "crown gold wearable jewels", "gd-party-hat"),
), PARTY_TAGS)

# the multicolor strings, with every bulb a paint part of its own
_BULBS = tuple(f"{nth} bulbs" for nth in ("First", "Second", "Third", "Fourth", "Fifth"))
_BUILT = ("glow_red", "glow_amber", "glow_green", "glow_cyan", "glow_violet")
for _id in BUILD_HOLIDAY["holiday"]["ids"][:3]:
    PAINTS_HOLIDAY[_id] = {"base": "Multicolor", "parts": dict(zip(_BULBS, _BUILT)),
                           "presets": {name: {"set": dict.fromkeys(_BULBS, swatch)} for name, swatch in
                                       (("Warm white", "glow_warm"), ("Cool white", "glow_white"))}}

_RIBBON = "Ribbon"
PAINTS_HOLIDAY["GD_Present_01"] = {"base": "Red and gold", "parts": {"Paper": "cloth_red", _RIBBON: "gold"},
                                   "presets": {"Blue and silver": {"set": {"Paper": "truck_blue", _RIBBON: "metal_galv"}},
                                               "Green and red": {"set": {"Paper": "tractor_green", _RIBBON: "cloth_red"}}}}
PAINTS_HOLIDAY["GD_Present_02"] = {"base": "Green and white", "parts": {"Paper": "tractor_green", _RIBBON: "paint_white"},
                                   "presets": {"Purple and gold": {"set": {"Paper": "grape_purple", _RIBBON: "gold"}},
                                               "Kraft and red": {"set": {"Paper": "tan", _RIBBON: "cloth_red"}}}}

for _id in ("GD_PaperHeart_01", "GD_PaperHeart_02", "GD_PaperHeart_03"):
    ASSETS_HOLIDAY[_id]["tags"] = " ".join(dict.fromkeys(f"{VALENTINE_TAGS} {ASSETS_HOLIDAY[_id]['tags'].split('new ', 1)[1]}".split()))


def _paint(aid, base, parts, presets):
    """The named paint areas of a model and its colour sets: each set gives one swatch per area, in the areas' order."""
    PAINTS_HOLIDAY[aid] = {"base": base, "parts": parts,
                           "presets": {name: {"set": dict(zip(parts, swatches))} for name, swatches in presets}}


for _number in range(1, 5):
    _paint(f"GD_Pumpkin_{_number:02d}", "Orange", {"Skin": "food_orange", "Stem": "leaf_dark"},
           (("White", ("paint_white", "dead_wood")), ("Green", ("pear_green", "bark"))))
_paint("GD_PumpkinHead_01", "Orange", {"Skin": "food_orange", "Stem": "leaf_dark"},
       (("White", ("paint_white", "dead_wood")), ("Green", ("pear_green", "bark"))))
_WITCH = {"Cloak": "grape_purple", "Hair": "food_orange", "Face and hands": "pear_green", "Stockings": "fabric_green",
          "Band and belt": "alien_violet"}
_paint("GD_Witch_01", "Purple cloak", _WITCH,
       (("All black", ("black",) * len(_WITCH)),
        ("Red cloak", ("fabric_red", "hair_grey", "pear_green", "fabric_green", "black"))))
for _number in range(1, 4):
    _paint(f"GD_PaperBat_{_number:02d}", "Black", {"Bats": "black"}, (("Orange", ("food_orange",)), ("Purple", ("grape_purple",))))
_paint("GD_Cobweb_01", "Grey", {"Threads": "hair_grey"}, (("Black", ("black",)), ("Purple", ("grape_purple",))))

_EGG_SETS = (("Blue", "Stripes"), ("Pink", "Zigzag"), ("Yellow", "Dots"), ("Green", "Bands"), ("White", "Waves"), ("Gold", "Diamonds"))
_EGG_TONES = (("tile_blue", "paint_white", "navy"), ("fabric_pink", "berry_red", "paint_white"), ("lamp_shade", "label_blue"),
              ("tile_green", "paint_white", "grape_purple"), ("paint_white", "water_blue", "food_orange"),
              ("fabric_mustard", "grape_purple", "paint_white"))
for _number, ((_base, _mark), _tones) in enumerate(zip(_EGG_SETS, _EGG_TONES), 1):
    _areas = dict(zip(("Shell", _mark, "Trim lines"), _tones))
    _paint(f"GD_Egg_{_number:02d}", _base, _areas,
           (("Purple", ("alien_violet", "paint_white", "lamp_shade")), ("Red", ("cloth_red", "paint_white", "gold"))))

_paint("GD_EggBasket_01", "Natural", {"Weave": "tan", "Light weave": "cream", "Handle and rim": "wood_dark"},
       (("White", ("hair_grey", "paint_white", "linen")), ("Dark", ("dark_brown", "fabric_brown", "bark"))))
_paint("FM_Scarecrow_02", "Red shirt", {"Shirt": "cloth_red", "Overalls": "denim", "Post and hat": "wood_dark", "Pumpkin head": "food_orange",
                                        "Straw": "hay"},
       (("Blue shirt", ("truck_blue", "denim", "wood_dark", "food_orange", "hay")),
        ("Green shirt, white pumpkin", ("fabric_green", "dark_brown", "wood_dark", "paint_white", "straw"))))
_paint("GD_Bunting_01", "Red, white and blue", {"First flags": "cloth_red", "Second flags": "paint_white", "Third flags": "truck_blue"},
       (("Pastel", ("fabric_pink", "lamp_shade", "tile_blue")), ("Halloween", ("food_orange", "grape_purple", "black"))))
for _number in range(1, 4):
    _paint(f"GD_PaperHeart_{_number:02d}", "Red", {"Hearts": "cloth_red"}, (("Pink", ("fabric_pink",)), ("White", ("paint_white",))))
_paint("GD_PartyHat_01", "Blue and yellow", {"Stripes": "label_blue", "Between stripes": "lamp_shade", "Pompom": "berry_red"},
       (("Green and white", ("tractor_green", "paint_white", "gold")), ("Pink and purple", ("fabric_pink", "grape_purple", "paint_white"))))
_paint("GD_PartyHat_02", "Red and white", {"Cone": "berry_red", "Dots and pompom": "paint_white"},
       (("Blue and yellow", ("label_blue", "lamp_shade")), ("Green and pink", ("tractor_green", "fabric_pink"))))
_paint("GD_PartyHat_03", "Purple, green and gold", {"Outer rows": "grape_purple", "Middle rows": "tile_green", "Pompom and rows": "fabric_mustard"},
       (("Red, white and blue", ("cloth_red", "paint_white", "truck_blue")), ("Halloween", ("black", "food_orange", "gold"))))
_paint("GD_PaperCrown_01", "Gold", {"Band": "gold", "Front and back jewels": "berry_red", "Side jewels": "label_blue"},
       (("Silver", ("metal_galv", "berry_red", "label_blue")), ("Red", ("cloth_red", "gold", "paint_white"))))
