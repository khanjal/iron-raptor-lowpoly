"""GB_House_Bungalow_01: a Craftsman bungalow, 8.6 x 12.5 m, one storey under a low front gable, a porch with tapered posts on brick piers."""

from house_plan import (BACK, BATH, BATH_LEAF, DINING, EAST, FRONT, FRONT_LEAF, HALL, K_GROUND, K_OUTER, KITCHEN, LIVING, ROOM, WEST,
                        door, opening, plan, style, window)

NAME = "GB_House_Bungalow_01"
FLOOR = 0.54


def _ground():
    return {
        "rooms": [
            ("Living", LIVING, 0.0, 4.6, 0.0, 4.6), ("Dining", DINING, 0.0, 4.6, 4.6, 8.2), ("Kitchen", KITCHEN, 0.0, 4.6, 8.2, 12.3),
            ("Bedroom1", ROOM, 4.6, 8.4, 0.0, 4.2), ("Hall", HALL, 4.6, 5.8, 4.2, 6.3), ("Bath", BATH, 5.8, 8.4, 4.2, 6.3),
            ("Bedroom2", ROOM, 4.6, 8.4, 6.3, 12.3),
        ],
        "walls": [
            ("y", 4.6, 0.0, 12.3, [door(3.2, 1, 1), opening(5.35, 1.2, 2.2)]),
            ("x", 4.2, 4.6, 8.4, []),
            ("y", 5.8, 4.2, 6.3, [door(5.2, 1, 1, BATH_LEAF)]),
            ("x", 6.3, 4.6, 8.4, [door(5.2, 1, 1)]),
            ("x", 4.6, 0.0, 4.6, [opening(2.2, 2.6)]),
            ("x", 8.2, 0.0, 4.6, [door(3.6, 1, 1)]),
        ],
        K_OUTER: {
            FRONT: [window(1.1, 1.2, 0.7, 1.5), door(2.9, 1, -1, FRONT_LEAF), window(6.9, 1.6, 0.8, 1.4)],
            BACK: [window(1.2, 1.2, 1.1, 1.0), door(3.2, -1, 1, FRONT_LEAF), window(6.5, 1.2, 0.9, 1.2)],
            WEST: [window(2.3, 1.4, 0.8, 1.3), window(6.4, 1.4, 0.9, 1.2), window(10.2, 1.0, 1.1, 1.0)],
            EAST: [window(2.1, 1.2, 0.9, 1.3), window(5.25, 0.6, 1.4, 0.7), window(9.3, 1.2, 0.9, 1.2)],
        },
    }


PORCH = {"x": (-0.1, 5.9), "depth": 2.4, "posts": [0.16, 5.64], "post": "tapered", "steps": (2.9, 1.6), "roof": "gable", "over": 0.35,
         "slope": 0.34, "beam": 2.5}
PLAN = plan((8.4, 12.3), FLOOR, {K_GROUND: _ground()}, [K_GROUND], {"kind": "gable", "ridge": "y", "slope": 0.5, "over": 0.55},
            porch_steps=[(BACK, 3.2)], porch=PORCH, brackets=True, attic_window=(4.2, 0.9, 0.55, 0.65))
STYLE = style(FLOOR, {"wall": "fabric_green", "trim": "horn_cream", "roof": "brown_coat", "front_door": "barn_red", "plinth": "brick",
                      "post": "cream", "deck": "wood_grey"})
