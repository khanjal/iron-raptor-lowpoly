"""GB_SchoolWing_01: a two-storey red brick school wing you can walk through, one corridor down the middle (docs/assets/briefs/large-buildings.md).

The plan and the style of big_building.py. Run through tools/build_site_assets.py, group "big_school".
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
import big_building

# names used over and over in the plan and the style
K_DEPTH, K_GROUND, K_HEIGHT, K_SOLID, K_STAIR = "depth", "ground", "height", "solid", "stair"
for _m in (common, props_lib, shapes, big_parts, big_facade, big_outline, big_stairs, big_lifts, big_building):
    importlib.reload(_m)

NAME = "GB_SchoolWing_01"
WIDTH, DEPTH = 25.6, 19.8
FRONT_ROOMS_END, CORRIDOR_END = 9.0, 12.2
FIRST_RISER = 14.89
CLASSROOM = "classroom"
TOILET = "toilet"
CORRIDOR = "corridor"
STAIR = K_STAIR
COMMONS = "commons"
STORE = "store"
OFFICE = "office"
BOOKS = "book"
LOBBY = "lobby"
LIFT = "lift"
WINDOW = "window"
BAY = "bay"
DOOR = "door"
DOUBLE = "double"
FRONT, BACK, WEST, EAST = "front", "back", "west", "east"
LINEN = "linen"
GREEN_DADO = "tile_green"
HALL_FLOOR = "siding_grey"
CLASS_FLOOR = "tan"
STEEL = "metal_galv"
DARK = "metal_dark"
STUCCO = "stucco"
CONCRETE = "concrete"
BRICK = "brick"

SILL, WINDOW_H, BAY_W = 0.9, 1.75, 2.4


def bay(u):
    return (BAY, u, BAY_W, SILL, WINDOW_H)


def window(u, width, sill=SILL, height=WINDOW_H):
    return (WINDOW, u, width, sill, height)


def room_door(u, way, hinge, leaf="room"):
    return (DOOR, leaf, u, way, hinge, 0)


def rooms(front_middle, office_name):
    """The rooms of a storey: front, corridor and back bands."""
    stair_x = 3.4
    return [
        ("{n}01", CLASSROOM, 0.0, 9.2, 0.0, FRONT_ROOMS_END),
        (front_middle[0], front_middle[1], 9.2, 13.8, 0.0, FRONT_ROOMS_END),
        (office_name[0], office_name[1], 13.8, 16.4, 0.0, 6.6),
        ("Lift", LIFT, 13.8, 16.4, 6.6, FRONT_ROOMS_END),
        ("{n}02", CLASSROOM, 16.4, WIDTH, 0.0, FRONT_ROOMS_END),
        ("Corridor{n}", CORRIDOR, 0.0, WIDTH, FRONT_ROOMS_END, CORRIDOR_END),
        ("Stair1_{n}", STAIR, 0.0, stair_x, CORRIDOR_END, DEPTH),
        ("{n}03", CLASSROOM, stair_x, 14.0, CORRIDOR_END, DEPTH),
        ("Girls{n}", TOILET, 14.0, 17.1, CORRIDOR_END, DEPTH),
        ("Boys{n}", TOILET, 17.1, 20.2, CORRIDOR_END, DEPTH),
        ("Custodian{n}", STORE, 20.2, 22.2, CORRIDOR_END, DEPTH),
        ("Stair2_{n}", STAIR, 22.2, WIDTH, CORRIDOR_END, DEPTH),
    ]


def walls():
    """The inside walls, the same on both storeys."""
    front_doors = [room_door(0.77, -1, -1), room_door(8.505, -1, 1)]
    return [
        ("x", FRONT_ROOMS_END, 0.0, 9.2, front_doors),
        ("x", FRONT_ROOMS_END, 13.8, WIDTH, [room_door(17.095, -1, -1), room_door(24.83, -1, 1)]),
        ("x", CORRIDOR_END, 0.0, WIDTH, [
            (DOUBLE, K_STAIR, 1.7375, 1, -1),
            room_door(4.095, 1, -1), room_door(13.305, 1, 1),
            room_door(14.695, 1, -1, K_SOLID), room_door(19.505, 1, 1, K_SOLID), room_door(20.895, 1, -1, K_SOLID),
            (DOUBLE, K_STAIR, 23.8625, 1, -1),
        ]),
        ("x", 6.6, 13.8, 16.4, []),
        ("y", 9.2, 0.0, FRONT_ROOMS_END, []),
        ("y", 13.8, 0.0, FRONT_ROOMS_END, [room_door(0.77, 1, -1), ("glazed", 3.5, 2.0, SILL, 1.2, -1), ("lift", 7.8, "")]),
        ("y", 16.4, 0.0, FRONT_ROOMS_END, []),
        ("y", 3.4, CORRIDOR_END, DEPTH, []),
        ("y", 14.0, CORRIDOR_END, DEPTH, []),
        ("y", 17.1, CORRIDOR_END, DEPTH, []),
        ("y", 20.2, CORRIDOR_END, DEPTH, []),
        ("y", 22.2, CORRIDOR_END, DEPTH, []),
    ]


def outer(ground):
    """The openings of the outside walls."""
    middle = ("entrance", 11.5) if ground else window(11.5, 3.2)
    if ground:
        west_end, east_end = (DOUBLE, "exit", 10.6, -1, 1), (DOUBLE, "exit", 10.6, 1, -1)
    else:
        west_end = east_end = window(10.6, 2.2)
    ends = [window(4.5, BAY_W), window(13.6, 1.4)]
    toilets = [window(15.55, 1.2, 1.9, 0.6), window(18.65, 1.2, 1.9, 0.6), window(21.2, 1.2, 1.9, 0.6)]
    return {
        FRONT: [bay(u) for u in (1.7, 4.6, 7.5)] + [middle, window(15.1, 1.5)] + [bay(u) for u in (18.1, 21.0, 23.9)],
        BACK: [bay(u) for u in (5.4, 8.7, 12.0)] + toilets,
        WEST: ends + [west_end],
        EAST: ends + [east_end],
    }


PLAN = {
    "size": (WIDTH, DEPTH),
    K_GROUND: 0.15,
    "storeys": [K_GROUND, "upper"],
    "floors": {
        K_GROUND: {"rooms": rooms(("Lobby", LOBBY), ("Office", OFFICE)), "walls": walls(), "outer": outer(True)},
        "upper": {"rooms": rooms(("Commons", COMMONS), ("BookRoom", BOOKS)), "walls": walls(), "outer": outer(False)},
    },
    "stairs": [
        {"name": "Stair1", "hall": (0.0, 3.4, CORRIDOR_END, DEPTH), "climb": "+y", "first": FIRST_RISER, "roof": False},
        {"name": "Stair2", "hall": (22.2, WIDTH, CORRIDOR_END, DEPTH), "climb": "+y", "first": FIRST_RISER, "roof": True},
    ],
    "lifts": [{"tag": "", "shaft": (13.8, 16.4, 6.6, FRONT_ROOMS_END), "door": 7.8, "side": "-x", "car": "passenger"}],
    "roof": {"units": [(7.0, 16.2), (13.0, 16.2)], "scuppers": [3.15, 14.4, 19.9], "door": ("exit", 24.7, 1), "slot": (12.0, 6.0)},
}

STYLE = {
    "colours": {
        "wall": BRICK, "trim": STUCCO, "frame": DARK, "roof": "shingle", "ceiling": "paint_white", "plinth": CONCRETE, "glass": "clear_glass",
        "door": "wood_light", "steel_door": "office_grey", "exit_door": "book_blue", "hardware": STEEL, "lamp": "enamel_white", "sign": "glow_red",
        K_STAIR: CONCRETE, "rail": DARK, "unit": STEEL, "car": STEEL,
    },
    "floor": {CLASSROOM: CLASS_FLOOR, LOBBY: HALL_FLOOR, COMMONS: HALL_FLOOR, CORRIDOR: HALL_FLOOR, STAIR: HALL_FLOOR, TOILET: "office_grey",
              OFFICE: CLASS_FLOOR, BOOKS: CLASS_FLOOR, STORE: CONCRETE, LIFT: CONCRETE},
    "inside": {CLASSROOM: LINEN, LOBBY: LINEN, COMMONS: LINEN, CORRIDOR: LINEN, STAIR: LINEN, TOILET: LINEN, OFFICE: LINEN, BOOKS: LINEN, STORE: LINEN,
               LIFT: CONCRETE},
    "dado": {LOBBY: GREEN_DADO, COMMONS: GREEN_DADO, CORRIDOR: GREEN_DADO, TOILET: "tile_blue"},
    "dado_height": 1.2,
    "wall_top": LINEN,
    "plinth": {K_HEIGHT: 0.45, "proud": 0.04},
    "door_canopy": {"over": 0.3, "reach": 0.9, K_HEIGHT: (2.45, 2.57)},
    "lights": {CLASSROOM: (2, 2), CORRIDOR: (5, 1), LOBBY: (1, 2), COMMONS: (1, 2), OFFICE: (1, 1), BOOKS: (1, 1), TOILET: (1, 1), STORE: (1, 1)},
    "window": {"type": "grid", "frame": 0.06, "light": 1.2, "transom": 0.68, "transom_over": 1.0, "transom_wider": 1.3, K_DEPTH: 0.24},
    "stair_window": {"width": 2.2, K_HEIGHT: 0.86},
    "entrance": {"type": "portal", "opening": 3.1, K_HEIGHT: 2.75, "pier": 0.5, "reach": 0.45, "canopy": (2.75, 2.9), "canopy_reach": 1.7,
                 "top": 4.3, "landing": 4.6},
    "piers": {"width": 0.4, K_DEPTH: 0.12, "spacing": 3.6},
    "course": {K_DEPTH: 0.15, K_HEIGHT: 0.16},
    "roof": {"type": "parapet", K_HEIGHT: 0.9, "cap_out": 0.15},
}


def build():
    return big_building.Building(NAME, PLAN, STYLE)


if __name__ == "__main__":
    obj, coll = build().finish()
    common.export_fbx(coll, f"Assets/Art/Global/Buildings/SchoolWing/{NAME}.fbx")
    props_lib.write_interactions()
    print("school wing done")
