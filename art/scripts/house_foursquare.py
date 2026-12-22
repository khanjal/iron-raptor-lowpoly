"""GB_House_Foursquare_01: an American foursquare, a 9.0 x 9.0 m cube of two storeys under a pyramid roof with one dormer, a porch across the front."""

from house_plan import (BACK, BATH, BATH_LEAF, DINING, EAST, FRONT, FRONT_LEAF, HALL, K_GROUND, K_OUTER, K_UPPER, KITCHEN, LIVING, ROOM, STAIR,
                        WEST, door, opening, plan, stair, style, window)

NAME = "GB_House_Foursquare_01"
FLOOR = 0.54


def _low(u, width=1.0):
    return window(u, width, 0.7, 1.5)


def _high(u, width=0.9):
    return window(u, width, 0.7, 1.4)


def _ground():
    return {
        "rooms": [
            ("Entry", HALL, 0.0, 4.4, 0.0, 3.25), ("Hall", STAIR, 0.0, 4.4, 3.25, 5.55), ("Living", LIVING, 4.4, 8.8, 0.0, 5.0),
            ("Dining", DINING, 4.4, 8.8, 5.0, 8.8), ("Kitchen", KITCHEN, 0.0, 4.4, 5.55, 8.8),
        ],
        "walls": [
            ("x", 3.25, 0.0, 4.4, [opening(3.85, 0.9, 2.2)]),
            ("x", 5.55, 0.0, 4.4, [door(3.85, 1, -1)]),
            ("y", 4.4, 0.0, 8.8, [opening(1.65, 1.8), door(7.0, 1, -1)]),
            ("x", 5.0, 4.4, 8.8, [opening(6.6, 2.0)]),
        ],
        K_OUTER: {
            FRONT: [_low(1.1), door(2.95, 1, 1, FRONT_LEAF), _low(5.6), _low(7.5)],
            BACK: [window(1.4, 1.0, 1.1, 1.0), door(3.2, -1, 1, FRONT_LEAF), window(6.6, 1.6, 0.8, 1.3)],
            WEST: [window(1.6, 0.9, 0.8, 1.3), window(7.2, 0.9, 1.0, 1.1)],
            EAST: [window(1.6, 0.9, 0.8, 1.3), window(3.6, 0.9, 0.8, 1.3), window(6.9, 1.4, 0.8, 1.3)],
        },
    }


def _upper():
    return {
        "rooms": [
            ("Bedroom1", ROOM, 0.0, 4.4, 0.0, 3.25), ("Landing", STAIR, 0.0, 4.4, 3.25, 5.55), ("Bedroom2", ROOM, 0.0, 4.4, 5.55, 8.8),
            ("Landing+", HALL, 4.4, 5.5, 3.5, 5.3), ("Bedroom3", ROOM, 4.4, 8.8, 0.0, 3.5), ("Bedroom4", ROOM, 4.4, 8.8, 5.3, 8.8),
            ("Bath2", BATH, 5.5, 8.8, 3.5, 5.3),
        ],
        "walls": [
            ("x", 3.25, 0.0, 4.4, [door(3.85, -1, -1)]),
            ("x", 5.55, 0.0, 4.4, [door(3.85, 1, -1)]),
            ("y", 4.4, 0.0, 3.5, []), ("y", 4.4, 5.3, 8.8, []),
            ("x", 3.5, 4.4, 8.8, [door(4.95, -1, 1)]),
            ("x", 5.3, 4.4, 8.8, [door(4.95, 1, 1)]),
            ("y", 5.5, 3.5, 5.3, [door(4.4, 1, -1, BATH_LEAF)]),
        ],
        K_OUTER: {
            FRONT: [_high(1.2), _high(3.0), _high(5.6), _high(7.6)],
            BACK: [_high(1.5), _high(3.0), _high(6.6)],
            WEST: [_high(1.6), _high(7.2)],
            EAST: [_high(1.8), window(4.4, 0.6, 1.3, 0.8), _high(7.0)],
        },
    }


PORCH = {"x": (-0.1, 8.9), "depth": 2.3, "posts": [0.12, 2.0, 3.95, 6.35, 8.68], "post": "square", "steps": (2.95, 1.5), "roof": "shed",
         "over": 0.3, "slope": 0.26, "beam": 2.45}
DORMER = {"face": 0.75, "wall": 0.12, "outer": 1.6, "plate": 2.1, "sill": 1.15, "head": 1.9, "glass": 0.9, "pitch": 0.55, "over": 0.15,
          "slab": 0.1}
PLAN = plan((8.8, 8.8), FLOOR, {K_GROUND: _ground(), K_UPPER: _upper()}, [K_GROUND, K_UPPER],
            {"kind": "hip", "slope": 0.62, "over": 0.5, "dormer": DORMER, "dormers": [(4.4, False)]},
            stairs=[stair("Hall", (0.0, 4.4, 3.25, 5.55), "-x", 3.0)],
            porch_steps=[(BACK, 3.2)], porch=PORCH)
STYLE = style(FLOOR, {"wall": "siding_yellow", "trim": "paint_white", "roof": "roof_red", "front_door": "fabric_brown", "plinth": "rock",
                      "post": "enamel_white", "deck": "wood_grey"}, inside="linen")
