"""More desk chairs (art/scripts/desk_chairs.py; docs/assets/briefs/desk-chairs.md), as the browser describes them.

Plain data like catalog_pet_things.py; catalog.py merges BUILD_CHAIRS, ASSETS_CHAIRS and PAINTS_CHAIRS at its end.
"""

CHAIR = "office desk chair seat workspace cubicle"
CREAM, BLACK, GOLD, NAVY, DARK, WHITE = "cream", "black", "gold", "navy", "alien_dark", "enamel_white"
OAK, CHROME, CUSHION, SHELL = "wood_dark", "metal_galv", "Cushion", "Shell"
YELLOW, GREY, RED, LEATHER, ORANGE, PINK, BRIGHT_RED, DARK_GREY = "paint_yellow", "office_grey", "fabric_red", "leather_brown", "food_orange", "fabric_pink", "label_red", "office_dark"
GRAY_CLOTH, BLUE, GREEN, VIOLET = "fabric_grey", "siding_blue", "book_green", "alien_violet"

# (id, name, tags)
_ROWS = (
    ("GO_Chair_Shell_01", "Molded shell chair", "fifties retro plastic swivel casters yellow"),
    ("GO_Chair_Steno_01", "Secretary's chair", "fifties retro steno typist swivel casters green"),
    ("GO_Chair_Windsor_01", "Windsor chair", "wooden spindles hoop arms traditional"),
    ("GO_Chair_Wingback_01", "Wingback chair", "upholstered buttons armchair swivel casters green classic"),
    ("GO_Chair_Peacock_01", "Rattan peacock chair", "wicker cane fan seventies boho"),
    ("GO_Chair_Saddle_01", "Saddle stool", "stool ergonomic posture leather swivel casters"),
    ("GO_Chair_Egg_01", "Hatched egg chair", "pod shell broken yellow swivel casters fun"),
    ("GO_Chair_Cloud_01", "Cloud chair", "sky puffy white blue swivel casters fun"),
    ("GO_Chair_Throne_01", "Throne", "king queen royal gold velvet crown fantasy"),
    ("GO_Chair_Cat_01", "Cat chair", "cat ears paws cute swivel casters grey pink"),
    ("GO_Chair_Hover_01", "Hover chair", "future neon floating glow science-fiction"),
    ("GO_Chair_Pilot_01", "Pilot's seat", "future spaceship cockpit harness controls science-fiction"),
)

BUILD_CHAIRS = {"desk_chairs": {"script": "desk_chairs.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_CHAIRS = {aid: {"name": name, "type": "furniture/office/chair", "tags": f"{CHAIR} {tags} new", "group": "go-chair-desk"} for aid, name, tags in _ROWS}


def _colours(base, parts, **presets):
    return {"base": base, "parts": parts, "presets": {name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


PAINTS_CHAIRS = {
    "GO_Chair_Shell_01": _colours("Yellow", {SHELL: YELLOW, "Pad": "linen"}, Red=(BRIGHT_RED, CREAM), Teal=("trailer_teal", CREAM), White=(WHITE, ORANGE), Black=(BLACK, GRAY_CLOTH)),
    "GO_Chair_Steno_01": _colours("Green", {"Seat and back": "siding_green", "Foot": GREY}, Red=(RED, CHROME), Brown=(LEATHER, BLACK), Blue=(BLUE, CREAM)),
    "GO_Chair_Windsor_01": _colours("Oak", {"Chair": "log"}, Black=(BLACK,), White=(WHITE,), Green=(GREEN,)),
    "GO_Chair_Wingback_01": _colours("Green", {"Cover": "fabric_green", "Foot": OAK, "Buttons and column": GOLD}, Red=(RED, BLACK, GOLD), Navy=(NAVY, OAK, GOLD), Gray=(GRAY_CLOTH, BLACK, CHROME), Mustard=("fabric_mustard", OAK, "copper")),
    "GO_Chair_Peacock_01": _colours("Red cushion", {"Cane and drum": "hay", "Rim and arms": "log", CUSHION: RED, "Woven middle": "straw"}, Green_cushion=("hay", "log", GREEN, "straw"),
                                    White=(WHITE, WHITE, PINK, CREAM), Black=(BLACK, "metal_dark", "fabric_mustard", DARK_GREY)),
    "GO_Chair_Saddle_01": _colours("Brown", {"Seat": LEATHER, "Base": CHROME}, Black=(BLACK, CHROME), Cream=(CREAM, OAK), Blue=("fabric_blue", DARK_GREY)),
    "GO_Chair_Egg_01": _colours("Yellow inside", {SHELL: "egg_white", "Inside": YELLOW, "Cushions": "golden", "Base": "log"}, Brown_egg=("egg_brown", CREAM, ORANGE, OAK), Blue_egg=("egg_blue", CREAM, BLUE, GREY), Dragon_egg=(GREEN, "alien_green", "pine", BLACK)),
    "GO_Chair_Cloud_01": _colours("White", {"Seat and small cloud": WHITE, "Large cloud": "label_white", "Base and back bar": "tile_blue"}, Storm=(GRAY_CLOTH, DARK_GREY, YELLOW), Sunset=(PINK, ORANGE, VIOLET), Blue=(BLUE, "wing_blue", WHITE)),
    "GO_Chair_Throne_01": _colours("Gold and red", {"Gilding": GOLD, "Velvet and jewels": "cloth_red"}, Gold_and_blue=(GOLD, "book_blue"), Silver_and_violet=(CHROME, VIOLET), Iron_and_black=("metal_dark", BLACK)),
    "GO_Chair_Cat_01": _colours("Gray", {"Fur": "fur_grey", "Ears and toes": PINK, "Base and back bar": GREY}, Orange=("orange_cat", CREAM, GREY), White=(WHITE, PINK, "pink"), Brown=("teddy", CREAM, DARK_GREY)),
    "GO_Chair_Hover_01": _colours("White", {SHELL: "label_white", "Cushions and plates": DARK}, Black=(BLACK, DARK_GREY), Violet=(VIOLET, "shadow"), Red=(BRIGHT_RED, BLACK)),
    "GO_Chair_Pilot_01": _colours("Gray", {SHELL: GREY, "Cushions": DARK, "Harness": ORANGE}, White=(WHITE, NAVY, BRIGHT_RED), Olive=("fabric_green", LEATHER, CREAM), Black=(BLACK, RED, YELLOW)),
}
