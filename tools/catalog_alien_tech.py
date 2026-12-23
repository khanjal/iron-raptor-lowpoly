"""Alien devices (art/scripts/alien_dev_*.py; docs/assets/briefs/alien-devices.md): how they are built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_ALIEN_TECH, ASSETS_ALIEN_TECH and PAINTS_ALIEN_TECH.
"""

INSECTOID = "sci-fi/insectoid-tech/"
NORDIC = "sci-fi/nordic-tech/"
ENERGY = "sci-fi/energy-tech/"
GREY = "sci-fi/grey-tech/"
REPTILIAN = "sci-fi/reptilian-tech/"
SHADOW = "sci-fi/shadow-tech/"
COMMON_TAGS = "sci-fi alien device"
# section names used by several models
VEINS, STONES, INNER = "Leaf veins", "Touch stones", "Inner shell"
RESIN = "Cells and resin"

BUILD_ALIEN_TECH, ASSETS_ALIEN_TECH, PAINTS_ALIEN_TECH = {}, {}, {}


def _group(name, script, tags, rows):
    """One build group. Each row is (id, name, type, extra tags, variant group or None); `tags` go on every model of the group."""
    BUILD_ALIEN_TECH[name] = {"script": script, "ids": [row[0] for row in rows]}
    for aid, label, type_, extra, group in rows:
        words = f"{COMMON_TAGS} {tags} {extra}".split()
        ASSETS_ALIEN_TECH[aid] = {"name": label, "type": type_, "tags": " ".join(dict.fromkeys(words)), "group": group}


_group("alien_dev_nordic", "alien_dev_nordic.py", "nordic", (
    ("AD_NordicConsole_01", "Nordic harp console", NORDIC + "console", "new harp lyre strings leaf desk light", None),
    ("AD_NordicBed_01", "Nordic healing bed", NORDIC + "bed", "new healing leaf medical arches light", None),
    ("AD_NordicLamp_01", "Nordic leaf lamp", NORDIC + "lamp", "new leaf lamp light drop floor", None),
    ("AD_NordicMedallion_01", "Nordic medallion in a case", NORDIC + "medallion", "new medallion amulet sun leaf case chain", None),
    ("AD_NordicGate_01", "Nordic leaf gateway", NORDIC + "gateway", "new leaf portal door arch light", None),
))

_group("alien_dev_insectoid", "alien_dev_insectoid.py", "insectoid", (
    ("AD_InsectoidCradle_01", "Insectoid egg cradle", INSECTOID + "cradle", "new egg larva hive nest light", None),
    ("AD_InsectoidConsole_01", "Insectoid cell console", INSECTOID + "console", "new hive honeycomb cells shell legs desk light", None),
    ("AD_InsectoidResinJar_01", "Insectoid resin sample jar", INSECTOID + "jar", "new resin amber seed pod specimen lid", None),
    ("AD_InsectoidStinger_01", "Insectoid stinger injector", INSECTOID + "injector", "new sting syringe handheld tool claw", None),
    ("AD_InsectoidBeacon_01", "Insectoid hive beacon", INSECTOID + "beacon", "new hive comb wings signal light", None),
))

_group("alien_dev_energy", "alien_dev_energy.py", "energy being", (
    ("AD_EnergyLamp_01", "Energy light cradle", ENERGY + "lamp", "new crystal ribs flame floor light", None),
    ("AD_EnergyVessel_01", "Energy traveling vessel", ENERGY + "vessel", "new flask flame lantern carry glass lid", None),
    ("AD_EnergyConsole_01", "Energy light harp", ENERGY + "console", "new harp lyre rods crystal horns", None),
    ("AD_EnergyShard_01", "Energy hand shard", ENERGY + "shard", "new crystal handheld wand tool grip", None),
    ("AD_EnergyGate_01", "Energy flame gateway", ENERGY + "gateway", "new crystal flames portal door arch light", None),
))

_group("alien_dev_grey", "alien_dev_grey.py", "grey", (
    ("AD_GreyTable_01", "Grey examination table", GREY + "table", "new medical exam bed lamp arm tools egg", None),
    ("AD_GreyConsole_01", "Grey palm console", GREY + "console", "new hand pad egg screen terminal", None),
    ("AD_GreyProbe_01", "Grey probe in its rest", GREY + "probe", "new handheld medical tool bead egg cup", None),
    ("AD_GreyCase_01", "Grey sample egg", GREY + "case", "new vials specimen case lid glass", None),
    ("AD_GreyPod_01", "Grey sleeping egg", GREY + "pod", "new sleep stasis capsule sleeper glass", None),
))

_group("alien_dev_reptilian", "alien_dev_reptilian.py", "reptilian", (
    ("AD_ReptilianConsole_01", "Reptilian war console", REPTILIAN + "console", "new levers map desk fangs scales stone", None),
    ("AD_ReptilianBrazier_01", "Reptilian signal brazier", REPTILIAN + "brazier", "new fire bowl coals flame fangs signal", None),
    ("AD_ReptilianIncubator_01", "Reptilian egg warmer", REPTILIAN + "incubator", "new eggs nest heat hood trough stones", None),
    ("AD_ReptilianBlaster_01", "Reptilian claw-guard blaster", REPTILIAN + "blaster", "new weapon gun claws fangs stand handheld", None),
    ("AD_ReptilianGate_01", "Reptilian stepped gateway", REPTILIAN + "gateway", "new portal door steps fangs scales light", None),
))

_group("alien_dev_shadow", "alien_dev_shadow.py", "shadow entity", (
    ("AD_ShadowLantern_01", "Shadow dark lantern", SHADOW + "lantern", "new thorns shard slit carry handle light", None),
    ("AD_ShadowCoffin_01", "Shadow rest coffin", SHADOW + "coffin", "new thorns mirror lid sarcophagus sleep", None),
    ("AD_ShadowConsole_01", "Shadow broken-mirror console", SHADOW + "console", "new mirror shards thorns desk slit", None),
    ("AD_ShadowGate_01", "Shadow thorn gateway", SHADOW + "gateway", "new thorns portal door arch slit light", None),
))


def _preset(parts, swatches):
    """One preset. A section of two swatches (a tuple in `parts`) takes a pair: the second repaints its second swatch."""
    chosen, also = {}, {}
    for (section, built), new in zip(parts.items(), swatches):
        if isinstance(built, tuple) and isinstance(new, tuple):
            chosen[section], also[built[1]] = new
        else:
            chosen[section] = new
    return {"set": chosen, "also": also} if also else {"set": chosen}


def _paint(aid, base, parts, **presets):
    """The PAINTS entry of `aid`: `parts` is {name: swatch as built}, a preset is its swatches in that order, underscores in its
    name read as spaces."""
    PAINTS_ALIEN_TECH[aid] = {"base": base, "parts": parts, "presets": {
        name.replace("_", " "): _preset(parts, swatches) for name, swatches in presets.items()}}


# the family's houses: frame, trim, inlay, light, stones
NORDIC_BUILT = ("enamel_white", "alien_gold", "siding_blue", "glow_white", "glow_cyan")
NORDIC_HOUSES = {
    "Silver": ("metal_galv", "porcelain", "office_grey", "glow_white", "glow_cyan"),
    "Green": ("fabric_green", "copper", "linen", "glow_white", "glow_green"),
    "Navy": ("navy", "alien_gold", "book_blue", "glow_white", "glow_violet"),
    "Rose": ("pink", "copper", "egg_white", "glow_white", "glow_amber"),
    "Unlit": ("enamel_white", "alien_gold", "siding_blue", "alien_dark", "screen"),
}
for _aid, _frame, _inlay, _stones in (("AD_NordicConsole_01", "Frame", VEINS, STONES),
                                      ("AD_NordicBed_01", "Shell", "Soft leaf", STONES),
                                      ("AD_NordicLamp_01", "Stems", VEINS, "Touch stone"),
                                      ("AD_NordicMedallion_01", "Case", "Lining", "Disc gem"),
                                      ("AD_NordicGate_01", "Leaves", VEINS, STONES)):
    _paint(_aid, "White and gold", dict(zip((_frame, "Trim", _inlay, "Light", _stones), NORDIC_BUILT)), **NORDIC_HOUSES)
_paint("AD_InsectoidCradle_01", "Green shell", {"Shell": "beetle_green", INNER: "leaf_dark", "Claws": "horn_cream", "Larva": "cream", RESIN: "glow_amber"},
       Rust=("rust", "rust_dark", "horn_cream", "cream", "glow_amber"),
       Blue=("book_blue", "navy", "office_grey", "alien_grey", "glow_cyan"),
       Bone=("tan", "fabric_brown", "dark_brown", "egg_white", "glow_amber"),
       Violet=("alien_violet", "grape_purple", "horn_cream", "alien_grey", "glow_green"))
# the family's houses: shell, inner shell, claws, light
INSECTOID_HOUSES = {
    "Rust": ("rust", "rust_dark", "horn_cream", "glow_amber"),
    "Blue": ("book_blue", "navy", "office_grey", "glow_cyan"),
    "Bone": ("tan", "fabric_brown", "dark_brown", "glow_amber"),
    "Violet": ("alien_violet", "grape_purple", "horn_cream", "glow_green"),
    "Unlit": ("beetle_green", "leaf_dark", "horn_cream", "screen"),
}
PAINTS_ALIEN_TECH["AD_InsectoidCradle_01"]["presets"]["Unlit"] = {"set": {
    "Shell": "beetle_green", INNER: "leaf_dark", "Claws": "horn_cream", "Larva": "cream", RESIN: "screen"}}
for _aid, _claws, _light in (("AD_InsectoidConsole_01", "Claws", "Cells"), ("AD_InsectoidResinJar_01", "Claws", RESIN),
                             ("AD_InsectoidStinger_01", "Claws and sting", "Sac"),
                             ("AD_InsectoidBeacon_01", "Claws", "Comb")):
    _paint(_aid, "Green shell", {"Shell": "beetle_green", INNER: "leaf_dark", _claws: "horn_cream", _light: "glow_amber"},
           **INSECTOID_HOUSES)

# the family's houses: ribs, rib stripes, crystal, crystal tips, deep faces
ENERGY_BUILT = ("metal_galv", "truck_blue", "glow_cyan", "glow_white", "water_blue")
ENERGY_HOUSES = {
    "Violet": ("paint_white", "alien_violet", "glow_violet", "glow_white", "clear_violet"),
    "Amber": ("paint_white", "rust_dark", "glow_amber", "glow_white", "food_orange"),
    "Green": ("metal_galv", "roof_green", "glow_green", "glow_white", "tile_green"),
    "Graphite": ("office_dark", "black", "glow_cyan", "glow_white", "book_blue"),
    "Unlit": ("metal_galv", "truck_blue", "screen", "office_grey", "office_dark"),
}
for _aid, _ribs, _crystal in (("AD_EnergyLamp_01", "Ribs", "Crystals"), ("AD_EnergyVessel_01", "Ribs and loop", "Flame"),
                              ("AD_EnergyConsole_01", "Horns", "Crystals and rods"), ("AD_EnergyShard_01", "Ribs", "Crystal"),
                              ("AD_EnergyGate_01", "Ribs", "Crystals")):
    _paint(_aid, "Silver and blue", dict(zip((_ribs, "Stripes and base", _crystal, "Bright tips", "Deep facets"), ENERGY_BUILT)),
           **ENERGY_HOUSES)

# the family's houses: shell, seams and legs, pad, light
GREY_BUILT = ("alien_grey", "office_dark", "siding_grey", "glow_green")
GREY_HOUSES = {
    "White": ("porcelain", "office_grey", "metal_galv", "glow_cyan"),
    "Graphite": ("office_dark", "black", "metal_dark", "glow_green"),
    "Sand": ("linen", "fabric_brown", "tan", "glow_amber"),
    "Blue": ("siding_blue", "navy", "office_grey", "glow_white"),
    "Unlit": ("alien_grey", "office_dark", "siding_grey", "screen"),
}
for _aid, _shell, _pad in (("AD_GreyTable_01", "Shell", "Pad and feet"), ("AD_GreyConsole_01", "Shell", "Palm pad"),
                           ("AD_GreyProbe_01", "Handle and cup", "Feet and base"), ("AD_GreyCase_01", "Shell", "Lining and feet"),
                           ("AD_GreyPod_01", "Shell", "Bed and feet")):
    _paint(_aid, "Sage", dict(zip((_shell, "Seams and legs", _pad, "Lights"), GREY_BUILT)), **GREY_HOUSES)

# the family's houses: hide, scales, gold, fangs, then the darker hide, the footing and the two lights
REPTILIAN_HOUSES = {
    "Sand": ("tan", "fabric_brown", "copper", "egg_white", "fabric_brown", "dark_brown", "glow_amber", "glow_red"),
    "Black": ("alien_dark", "metal_dark", "copper", "horn_cream", "metal_dark", "black", "glow_amber", "glow_red"),
    "Red": ("barn_red", "rust", "gold", "horn_cream", "book_red", "dark_brown", "glow_amber", "glow_red"),
    "Teal": ("trailer_teal", "roof_green", "alien_gold", "linen", "roof_green", "navy", "glow_amber", "glow_red"),
    "Unlit": ("leaf_dark", "fabric_green", "alien_gold", "horn_cream", "pine", "rust_dark", "screen", "screen"),
}
# the stonework is one section: the hide, its darker blocks and the footing, which each house colors apart
STONEWORK = ("leaf_dark", "pine", "rust_dark")


def _paint_reptilian(aid, lights):
    """The Reptilian sections; `lights` are the glow swatches this model has."""
    parts = {"Stonework": STONEWORK, "Scales": "fabric_green", "Bands": "alien_gold", "Fangs": "horn_cream", "Lights": lights}
    presets = {}
    for name, (hide, scales, gold, fangs, deep, footing, amber, red) in REPTILIAN_HOUSES.items():
        also = {"pine": deep, "rust_dark": footing}
        if "glow_red" in lights:
            also["glow_red"] = red
        presets[name] = {"set": dict(zip(parts, (hide, scales, gold, fangs, amber))), "also": also}
    PAINTS_ALIEN_TECH[aid] = {"base": "Green and gold", "parts": parts, "presets": presets}


for _aid in ("AD_ReptilianConsole_01", "AD_ReptilianBrazier_01", "AD_ReptilianIncubator_01"):
    _paint_reptilian(_aid, ("glow_amber", "glow_red"))
for _aid in ("AD_ReptilianBlaster_01", "AD_ReptilianGate_01"):
    _paint_reptilian(_aid, "glow_amber")

# the family's houses: plates, thorns, edges, deep faces, slit
SHADOW_BUILT = ("alien_dark", "shadow", "metal_dark", "black", "glow_white")
SHADOW_HOUSES = {
    "Purple": ("grape_purple", "navy", "alien_violet", "shadow", "glow_violet"),
    "Dark red": ("book_red", "dark_brown", "barn_red", "shadow", "glow_red"),
    "Navy": ("navy", "screen", "book_blue", "shadow", "glow_cyan"),
    "Gray": ("office_grey", "office_dark", "siding_grey", "screen", "glow_white"),
    "Unlit": ("alien_dark", "shadow", "metal_dark", "black", "screen"),
}
for _aid in ("AD_ShadowLantern_01", "AD_ShadowCoffin_01", "AD_ShadowConsole_01", "AD_ShadowGate_01"):
    _paint(_aid, "Black", dict(zip(("Plates", "Thorns", "Edges", "Deep facets", "Slit"), SHADOW_BUILT)), **SHADOW_HOUSES)

# handheld map scanners (docs/assets/briefs/map-scanners.md): one hold by the rim, one outline per race
_group("alien_scanners", "alien_scanners.py", "new map scanner handheld tablet disc light", tuple(
    (f"AD_{race}MapScanner_01", f"{race} map scanner", kind + "map-scanner", extra, "ad-map-scanner")
    for race, kind, extra in (
        ("Grey", GREY, "grey lens"),
        ("Nordic", NORDIC, "nordic wings feathers"),
        ("Reptilian", REPTILIAN, "shield horns"),
        ("Insectoid", INSECTOID, "carapace jaws legs beetle"),
        ("Shadow", SHADOW, "shards broken mirror"),
        ("Energy", ENERGY, "ring segments crystal"))))

SCREEN, BLACK, NAVY, MAP_FACE = "screen", "black", "navy", "Map face"

_paint("AD_GreyMapScanner_01", "Sage",
       {"Shell": "alien_grey", "Rests and buttons": "metal_dark", MAP_FACE: SCREEN, "Ring light": "glow_green"},
       White=("porcelain", "office_dark", NAVY, "glow_cyan"),
       Graphite=("office_dark", "label_white", SCREEN, "glow_green"),
       Sand=("linen", "dark_brown", "dark_brown", "glow_amber"),
       Blue=("siding_blue", NAVY, NAVY, "glow_white"),
       Unlit=("alien_grey", "metal_dark", SCREEN, "alien_dark"))

_paint("AD_NordicMapScanner_01", "White",
       {"Wings": "enamel_white", "Edges": "alien_gold", "Underside and keys": "truck_blue", MAP_FACE: NAVY, "Ring light": "glow_white"},
       Silver=("metal_galv", "porcelain", "office_dark", SCREEN, "glow_cyan"),
       Green=("fabric_green", "copper", "linen", "roof_green", "glow_green"),
       Navy=(NAVY, "alien_gold", "egg_white", SCREEN, "glow_violet"),
       Rose=("pink", "copper", "dark_brown", "book_red", "glow_amber"),
       Unlit=("enamel_white", "alien_gold", "truck_blue", NAVY, "alien_dark"))

_paint("AD_ReptilianMapScanner_01", "Green",
       {"Shield": ("leaf_dark", "pine"), "Bands": "alien_gold", "Horns and keys": "horn_cream", MAP_FACE: SCREEN, "Slits": "glow_amber"},
       Sand=(("tan", "fabric_brown"), "copper", "dark_brown", SCREEN, "glow_amber"),
       Black=(("alien_dark", "metal_dark"), "copper", "horn_cream", BLACK, "glow_amber"),
       Red=(("barn_red", "book_red"), "gold", "horn_cream", SCREEN, "glow_amber"),
       Teal=(("trailer_teal", "roof_green"), "alien_gold", "linen", NAVY, "glow_amber"),
       Unlit=(("leaf_dark", "pine"), "alien_gold", "horn_cream", SCREEN, "alien_dark"))

_paint("AD_InsectoidMapScanner_01", "Green",
       {"Shell": "beetle_green", "Inner plates": "leaf_dark", "Jaws and keys": "horn_cream", MAP_FACE: SCREEN, "Lit cells": "glow_amber"},
       Rust=("rust", "rust_dark", "cream", SCREEN, "glow_amber"),
       Blue=("book_blue", NAVY, "egg_white", BLACK, "glow_cyan"),
       Tan=("tan", "fabric_brown", "dark_brown", SCREEN, "glow_amber"),
       Violet=("alien_violet", "grape_purple", "horn_cream", NAVY, "glow_green"),
       Unlit=("beetle_green", "leaf_dark", "horn_cream", SCREEN, "alien_dark"))

_paint("AD_ShadowMapScanner_01", "Black",
       {"Shards": ("alien_dark", "shadow"), "Broken edges": "siding_grey", "Rests and buttons": "porcelain", "Pool": BLACK,
        "Slit": "glow_white"},
       Purple=(("grape_purple", NAVY), "alien_violet", "egg_white", "shadow", "glow_violet"),
       Red=(("book_red", "dark_brown"), "barn_red", "linen", "shadow", "glow_red"),
       Navy=((NAVY, SCREEN), "book_blue", "label_white", "shadow", "glow_cyan"),
       Gray=(("office_dark", "metal_dark"), "office_grey", "label_white", SCREEN, "glow_white"),
       Unlit=(("alien_dark", "shadow"), "siding_grey", "porcelain", BLACK, "office_dark"))

_paint("AD_EnergyMapScanner_01", "Silver",
       {"Ring and ribs": "metal_galv", "Segments and back": "truck_blue", "Rests and buttons": NAVY, MAP_FACE: SCREEN,
        "Lights": "glow_cyan"},
       White=("porcelain", "alien_violet", "grape_purple", NAVY, "glow_violet"),
       Gold=("alien_gold", "rust_dark", "dark_brown", SCREEN, "glow_amber"),
       Green=("siding_green", "roof_green", "pine", BLACK, "glow_green"),
       Graphite=("office_dark", BLACK, "label_white", NAVY, "glow_cyan"),
       Unlit=("metal_galv", "truck_blue", NAVY, SCREEN, "office_grey"))
