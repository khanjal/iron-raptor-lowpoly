"""The Shadow entity's variations (art/scripts/shadow_variations.py): Brim, Cowl, Wick, Creep and Plume.

Plain data like catalog.py, which merges PEOPLE_SHADOW into its people, and ASSETS_SHADOW and PAINTS_SHADOW at its end.
"""

SHADOW_TYPE, GROUP = "people/alien/shadow", "shadow-entity"
TAGS = "sci-fi alien dark glow horror humanoid new "

PEOPLE_SHADOW = {"brim": "GP_Shadow_02", "cowl": "GP_Shadow_03", "wick": "GP_Shadow_04", "creep": "GP_Shadow_05", "plume": "GP_Shadow_06"}


def _row(name, tags):
    return {"name": name, "type": SHADOW_TYPE, "tags": TAGS + tags, "group": GROUP}


ASSETS_SHADOW = {
    "GP_Shadow_02": _row("Shadow entity, hat man", "tall hat coat brim faceless"),
    "GP_Shadow_03": _row("Shadow entity, hooded", "hood robe cloak monk eyes"),
    "GP_Shadow_04": _row("Shadow entity, small flame", "small child flame cape scarf eyes"),
    "GP_Shadow_05": _row("Shadow entity, crouched", "hunched mane claws faceless"),
    "GP_Shadow_06": _row("Shadow entity, smoke horns", "tall horns smoke tatters faceless"),
}

# as shadow_variations.py paints them, each zone from its darkest planes to the ones open to the sky
DEEP, SECOND = ("shadow", "black", "screen"), ("black_b", "black_c", "rubber_b")
EDGES = {"Torn edges": "navy", "Tips": "curtain_dark", "Light": "glow_cyan"}
CLOTHED = {"Cloth": DEEP, "Body": SECOND, "Hollows": "shoe_black", **EDGES}
BARE = {"Body": DEEP, "Wisps": SECOND, **EDGES}

# name: (the first zone's three tones, torn edges, tips, light)
LOOKS = {
    "Ash": (("rubber", "alien_dark", "metal_dark"), "office_dark", "fur_grey", "glow_white"),
    "Ember": (("shadow", "hair_black", "rubber"), "rust_dark", "book_red", "glow_red"),
    "Dusk": (("shadow", "black", "rubber"), "grape_purple", "alien_violet", "glow_violet"),
    "Mire": (("shadow", "hair_black", "rubber"), "roof_green", "fabric_green", "glow_green"),
    "Unlit": (DEEP, "navy", "curtain_dark", "shoe_black"),
}


def _paint(parts):
    first = next(iter(parts))
    presets = {}
    for name, (tones, edge, tip, light) in LOOKS.items():
        presets[name] = {"set": {first: tones[0], **dict(zip(EDGES, (edge, tip, light)))}, "also": dict(zip(DEEP[1:], tones[1:]))}
    return {"base": "Midnight", "parts": parts, "presets": presets}


PAINTS_SHADOW = {pid: _paint(CLOTHED if key in ("brim", "cowl", "wick") else BARE) for key, pid in PEOPLE_SHADOW.items()}
