"""The houses, each a plan and a style of house_building.House (docs/assets/briefs/small-buildings.md). Run through tools/build_site_assets.py,
group "houses".

GB_House_Cape_01: a one and a half storey Cape Cod, 11.0 x 8.2 m, front -Y. The plan's x and y are wall centre lines. The other houses have a
script of their own each (house_ranch.py and so on).
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import shapes
import big_parts
import big_facade
import big_outline
import big_stairs
import big_lifts
import big_portico
import big_building
import house_parts
import house_roof
import house_trim
import house_caps
import house_porch
import house_building
import house_plan
import house_ranch
import house_bungalow
import house_colonial
import house_foursquare
import house_rowhouse

# names used over and over in the plans and the styles
K_GROUND, K_HEIGHT, K_WINDOW = "ground", "height", "window"
ROOM, STAIR, HALL, BATH, KITCHEN, DINING, LIVING, EAVES = "room", "stair", "hall", "bath", "kitchen", "dining", "living", "eaves"
BEDROOM, LANDING, ENTRY = "Bedroom", "Landing", "Entry"
DOOR, PANEL, BATH_LEAF, FRONT_LEAF = "door", "panel", "bath", "front"
FRONT, BACK, WEST, EAST = "front", "back", "west", "east"
K_ROOF, K_OUTER = "roof", "outer"
for _m in (common, props_lib, shapes, big_parts, big_facade, big_outline, big_stairs, big_lifts, big_portico, big_building, house_parts, house_roof,
           house_trim, house_caps, house_porch,
           house_building, house_plan, house_ranch, house_bungalow, house_colonial, house_foursquare, house_rowhouse):
    importlib.reload(_m)

CAPE = "GB_House_Cape_01"
WIDTH, DEPTH = 10.8, 8.0
LIVING_END, DINING_START = 4.35, 6.45
STAIR_BACK = 5.5
KITCHEN_START = 4.4
SLOPE, EAVE = 0.9, 0.65               # the roof's rise to run, and its underside's height at the front wall's inner face
LOW = 1.5                             # the walls under the roof
KNEE_FRONT = 0.1 + (LOW - EAVE) / SLOPE - 0.06     # the low wall's middle: its face to the room stands where the slope is LOW high
KNEE_BACK = DEPTH - KNEE_FRONT
HALL_END = 7.45                        # the upper floor's passage beside the stairwell
BATH_DORMER = (LIVING_END + HALL_END) / 2     # the middle of the upper bath
INNER = 0.12
BREAST_END = LIVING_END - INNER / 2      # the chimney stands against the living room's inner wall


def door(u, way, hinge, leaf=PANEL):
    return (DOOR, leaf, u, way, hinge, 0)


def window(u, width, sill, height, shutters=False):
    return (K_WINDOW, u, width, sill, height) + ((True,) if shutters else ())


def front_window(u):
    return window(u, 0.8, 0.75, 1.35, True)


def cape_ground():
    return {
        "rooms": [
            ("Living", LIVING, 0.0, LIVING_END, 0.0, DEPTH),
            (ENTRY, STAIR, LIVING_END, DINING_START, 0.0, STAIR_BACK),
            ("Bath", BATH, LIVING_END, DINING_START, STAIR_BACK, DEPTH),
            ("Dining", DINING, DINING_START, WIDTH, 0.0, KITCHEN_START),
            ("Kitchen", KITCHEN, DINING_START, WIDTH, KITCHEN_START, DEPTH),
        ],
        "walls": [
            ("y", LIVING_END, 0.0, DEPTH, [door(1.7, -1, -1), door(6.6, 1, 1, BATH_LEAF)]),
            ("y", DINING_START, 0.0, DEPTH, [door(1.7, 1, -1)]),
            ("x", KITCHEN_START, DINING_START, WIDTH, [door(7.6, 1, -1)]),
            ("x", STAIR_BACK, LIVING_END, DINING_START, []),
        ],
        K_OUTER: {
            FRONT: [front_window(1.15), front_window(3.2), door(5.4, 1, -1, FRONT_LEAF), front_window(7.6), front_window(9.65)],
            BACK: [window(2.2, 1.0, 0.9, 1.2), window(5.4, 0.6, 1.4, 0.7), door(7.7, -1, -1, FRONT_LEAF), window(9.6, 1.0, 1.0, 1.1)],
            WEST: [window(2.0, 0.8, 0.75, 1.35), window(6.0, 0.8, 0.75, 1.35)],
            EAST: [window(2.2, 0.8, 0.75, 1.35), window(6.2, 0.8, 0.75, 1.35)],
        },
    }


def cape_upper():
    face = INNER / 2
    wall_end = DEPTH - 0.1
    gables = [window(2.7, 0.8, 0.45, 1.05), window(5.3, 0.8, 0.45, 1.05)]
    return {
        "rooms": [
            (BEDROOM + "1", ROOM, 0.0, LIVING_END, KNEE_FRONT, KNEE_BACK),
            (LANDING, STAIR, LIVING_END, DINING_START, KNEE_FRONT, STAIR_BACK),
            (LANDING + "+", HALL, DINING_START, HALL_END, KNEE_FRONT, STAIR_BACK),
            ("Bath2", BATH, LIVING_END, HALL_END, STAIR_BACK, KNEE_BACK),
            (BEDROOM + "2", ROOM, HALL_END, WIDTH, KNEE_FRONT, KNEE_BACK),
            ("EavesW+", EAVES, 0.0, LIVING_END, 0.0, KNEE_FRONT),
            ("EavesWB+", EAVES, 0.0, LIVING_END, KNEE_BACK, DEPTH),
            ("EavesM+", EAVES, LIVING_END, HALL_END, 0.0, KNEE_FRONT),
            ("EavesMB+", EAVES, LIVING_END, HALL_END, KNEE_BACK, DEPTH),
            ("EavesE+", EAVES, HALL_END, WIDTH, 0.0, KNEE_FRONT),
            ("EavesEB+", EAVES, HALL_END, WIDTH, KNEE_BACK, DEPTH),
        ],
        "walls": [
            ("y", LIVING_END, KNEE_FRONT - face, wall_end, [door(2.18, -1, -1)]),
            ("y", HALL_END, KNEE_FRONT - face, wall_end, [door(2.18, 1, -1)]),
            ("y", DINING_START, 2.65, STAIR_BACK - face, []),
            ("x", STAIR_BACK, LIVING_END + face, HALL_END - face, [door(6.9, 1, 1, BATH_LEAF)]),
        ],
        "knee": [
            (KNEE_FRONT, [(0.1, 2.175 - 0.75), (2.175 + 0.75, LIVING_END - face), (LIVING_END + face, HALL_END - face),
                          (HALL_END + face, 8.625 - 0.75), (8.625 + 0.75, WIDTH - 0.1)]),
            (KNEE_BACK, [(0.1, LIVING_END - face), (LIVING_END + face, BATH_DORMER - 0.75), (BATH_DORMER + 0.75, HALL_END - face),
                         (HALL_END + face, WIDTH - 0.1)]),
        ],
        K_OUTER: {WEST: gables, EAST: gables},
    }


CAPE_PLAN = {
    "size": (WIDTH, DEPTH),
    K_GROUND: 0.36,
    "ceiling": 2.6,
    "outer_wall": 0.2,
    "inner_wall": INNER,
    "risers": 8,
    "step": (0.18, 0.26),
    "inside_doors": {PANEL: (0.81, 2.03), BATH_LEAF: (0.76, 2.03)},
    "storeys": [K_GROUND, "upper"],
    "floors": {K_GROUND: cape_ground(), "upper": cape_upper()},
    "stairs": [{"name": ENTRY, "hall": (LIVING_END, DINING_START, 0.0, STAIR_BACK), "climb": "+y", "first": 2.65, K_ROOF: False, "width": 0.95}],
    K_ROOF: {
        "gable": {"eave": EAVE, "slope": SLOPE, "flat": 2.4, "thick": 0.2, "over": 0.45, "low": LOW},
        "dormer": {"face": 0.5, "wall": 0.15, K_OUTER: 1.5, "plate": 2.35, "sill": 1.3, "head": 2.2, "glass": 0.8, "pitch": 0.9, "over": 0.15,
                   "slab": 0.1},
        "dormers": [(2.175, False), (8.625, False), (BATH_DORMER, True)],     # (x, whether on the back)
        "knee": KNEE_FRONT + INNER / 2,
        "scuppers": [],
    },
    "chimney": {"breast": {"x": (3.55, BREAST_END), "y": (3.15, 4.85), "niche": (3.55, 4.45, 0.8)},
                "shaft": {"x": (3.55, BREAST_END), "y": (3.55, 4.45)}, "above": 0.85},
    "porch_steps": [(FRONT, 5.4), (BACK, 7.7)],
}

FLOOR = "tan"
INSIDE_WALLS = "wallpaper"
CAPE_STYLE = {
    "colours": {
        "wall": "siding_blue", "trim": "paint_white", K_ROOF: "shingle", "front_door": "book_red", "plinth": "brick", "chimney": "brick",
        "shutter": "roof_green", "sash": "label_white", "inside": INSIDE_WALLS, "door": "wood_light", "frame": "wood_light",
        "ceiling": "porcelain", "glass": "clear_glass", "hardware": "metal_galv", "lamp": "lamp_shade", "stair": FLOOR, "rail": "dark_brown",
        "stone": "concrete", "soot": "black", "stair_riser": "white_b",
    },
    "floor": dict.fromkeys((ROOM, STAIR, HALL, BATH, KITCHEN, DINING, LIVING, EAVES), FLOOR),
    "inside": dict.fromkeys((ROOM, STAIR, HALL, BATH, KITCHEN, DINING, LIVING, EAVES), INSIDE_WALLS),
    "dado": {},
    "dado_height": 1.2,
    "wall_top": INSIDE_WALLS,
    "plinth": {K_HEIGHT: 0.36, "proud": 0.04},
    "lights": {},
    K_WINDOW: {"type": "grid", "frame": 0.05, "depth": 0.12},
}

HOUSES = {CAPE: (CAPE_PLAN, CAPE_STYLE)}
HOUSES.update({m.NAME: (m.PLAN, m.STYLE) for m in (house_ranch, house_bungalow, house_colonial, house_foursquare, house_rowhouse)})


def build(name=CAPE):
    return house_building.House(name, *HOUSES[name])


if __name__ == "__main__":
    for _name in HOUSES:
        if common.wanted(_name):
            obj, coll = build(_name).finish()
            common.export_fbx(coll, f"Assets/Art/Global/Buildings/House/{_name}.fbx")
    props_lib.write_interactions()
    print("houses done")
