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
