"""The office robots (art/scripts/office_robots.py): characters a player can be, on the people's skeleton with the clips a desk needs.

Plain data like catalog.py, which merges BUILD_ROBOTS, ASSETS_ROBOTS and PAINTS_ROBOTS at its end. Not people/: they have the clips of the wardrobe bodies, not
those of the cast, and no skin or hair."""

GROUP, TYPE = "office-robots", "sci-fi/robots/office-robot"
ROBOTS = {"tin": "GP_Robot_Tin_01", "modern": "GP_Robot_Modern_01", "neon": "GP_Robot_Neon_01"}
TAGS = "robot android machine character adult office rigged sci-fi new "

BUILD_ROBOTS = {"robots": {"kind": "robots", "clips": ["Idle", "Walk", "Sit"], "robots": ROBOTS, "ids": list(ROBOTS.values())}}


def _row(name, tags):
    return {"name": name, "type": TYPE, "tags": TAGS + tags, "group": GROUP}


ASSETS_ROBOTS = {
    ROBOTS["tin"]: _row("Tin robot", "tin retro fifties 1950s dials bellows teal red"),
    ROBOTS["modern"]: _row("Modern robot", "modern assistant screen face white orange"),
    ROBOTS["neon"]: _row("Neon robot", "future cyberpunk neon visor armor dark violet"),
}


def _paint(base, parts, *presets):
    """parts: {name: swatch}; presets: (name, the swatches that take the place of those, in the same order)."""
    return {"base": base, "parts": parts, "presets": {name: {"set": dict(zip(parts, swatches))} for name, swatches in presets}, "chip": "changed"}


PAINTS_ROBOTS = {
    ROBOTS["tin"]: _paint(
        "Teal and red", {"Body": "trailer_teal", "Trim": "enamel_cream", "Hands and feet": "label_red", "Metal joints": "metal_galv", "Rubber sleeves": "rubber", "Eyes": "glow_amber"},
        ("Red and cream", ("barn_red", "enamel_cream", "metal_dark", "metal_galv", "rubber", "glow_amber")),
        ("Silver", ("office_grey", "metal_dark", "label_blue", "metal_galv", "rubber", "glow_red")),
        ("Yellow", ("paint_yellow", "enamel_white", "black", "metal_galv", "rubber", "glow_cyan"))),
    ROBOTS["modern"]: _paint(
        "White and orange", {"Shell": "enamel_white", "Accent": "food_orange", "Joints": "office_dark", "Face": "screen", "Fingertips": "office_grey", "Lights": "glow_cyan"},
        ("Black and green", ("rubber", "apple_green", "office_dark", "screen", "office_grey", "glow_green")),
        ("Blue", ("siding_blue", "enamel_white", "navy", "screen", "office_grey", "glow_white")),
        ("Pink", ("fabric_pink", "enamel_white", "fabric_grey", "screen", "office_grey", "glow_warm"))),
    ROBOTS["neon"]: _paint(
        "Violet", {"Plates": "alien_dark", "Edges": "alien_violet", "Seams": "glow_violet", "Joints": "metal_dark", "Under the plates": "black", "Visor": "glow_cyan"},
        ("Red", ("rubber", "book_red", "glow_red", "metal_dark", "black", "glow_amber")),
        ("Green", ("navy", "book_green", "glow_green", "metal_dark", "black", "glow_amber")),
        ("White", ("paint_white", "fabric_grey", "glow_cyan", "metal_dark", "black", "glow_violet"))),
}
