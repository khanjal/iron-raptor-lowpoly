"""GB_House_Ranch_01: a long, low ranch house with its garage, 18.0 x 8.6 m, one storey under a hipped roof, brick to the sills."""

from house_plan import (BACK, BATH, BATH_LEAF, DINING, EAST, FRONT, FRONT_LEAF, GARAGE, HALL, K_GROUND, K_OUTER, KITCHEN, LIVING, ROOM, WEST,
                        door, opening, plan, style, window)

NAME = "GB_House_Ranch_01"
FLOOR = 0.18


def _ground():
    return {
        "rooms": [
            ("Bedroom1", ROOM, 0.0, 3.6, 0.0, 3.7), ("Bedroom2", ROOM, 3.6, 6.8, 0.0, 3.7), ("Hall", HALL, 0.0, 6.8, 3.7, 4.9),
            ("Bedroom3", ROOM, 0.0, 3.2, 4.9, 8.4), ("Bath", BATH, 3.2, 5.0, 4.9, 8.4), ("Bath2", BATH, 5.0, 6.8, 4.9, 8.4),
            ("Living", LIVING, 6.8, 13.6, 0.0, 4.9), ("Kitchen", KITCHEN, 6.8, 13.6, 4.9, 8.4), ("Garage", GARAGE, 13.6, 17.8, 0.0, 8.4),
        ],
        "walls": [
            ("x", 3.7, 0.0, 6.8, [door(2.9, -1, 1), door(4.3, -1, -1)]),
            ("x", 4.9, 0.0, 6.8, [door(2.3, 1, 1), door(4.1, 1, -1, BATH_LEAF), door(5.9, 1, -1, BATH_LEAF)]),
            ("y", 3.6, 0.0, 3.7, []), ("y", 3.2, 4.9, 8.4, []), ("y", 5.0, 4.9, 8.4, []),
            ("y", 6.8, 0.0, 8.4, [opening(4.3, 1.06, 2.2)]),
            ("x", 4.9, 6.8, 13.6, [opening(10.2, 2.4)]),
            ("y", 13.6, 0.0, 8.4, [door(6.4, 1, -1)]),
        ],
        K_OUTER: {
            FRONT: [window(1.8, 1.2, 0.95, 1.25, True), window(5.2, 1.2, 0.95, 1.25, True), door(7.75, 1, -1, FRONT_LEAF),
                    window(10.9, 2.4, 0.9, 1.3, "picture"), ("garage", 15.7, 2.7, 2.1)],
            BACK: [window(1.6, 1.0, 1.0, 1.1, True), window(4.1, 0.6, 1.4, 0.7), window(5.9, 0.6, 1.4, 0.7), window(8.4, 1.2, 1.1, 1.0),
                   door(10.3, -1, -1, FRONT_LEAF), window(12.3, 1.0, 1.0, 1.1)],
            WEST: [window(1.8, 1.0, 0.95, 1.25, True), window(4.3, 0.6, 1.3, 0.8), window(6.6, 1.0, 0.95, 1.25, True)],
            EAST: [window(6.0, 0.8, 1.3, 0.8)],
        },
    }


PORCH = {"x": (6.7, 8.8), "depth": 1.4, "posts": [6.85, 8.65], "post": "square", "steps": (7.75, 1.6), "roof": "gable", "over": 0.3,
         "slope": 0.34, "beam": 2.3, "rail": False}
# the fireplace stands on the living room's east wall, its chimney over it
FIRE = {"x": (13.04, 13.54), "y": (1.6, 3.2), "niche": (2.0, 2.8, 0.8)}
STACK = {"x": (13.05, 13.53), "y": (2.05, 2.75), "above": 0.45}
PLAN = plan((17.8, 8.4), FLOOR, {K_GROUND: _ground()}, [K_GROUND], {"kind": "hip", "slope": 0.42, "over": 0.6, "crosses": [(10.9, 1.9)]},
            porch_steps=[(BACK, 10.3)], wainscot=0.75, porch=PORCH, fireplaces=[FIRE], stacks=[STACK])
STYLE = style(FLOOR, {"wall": "siding_green", "trim": "paint_white", "roof": "fabric_brown", "front_door": "book_blue", "plinth": "brick",
                      "garage": "enamel_cream", "shutter": "book_blue", "post": "paint_white", "deck": "wood_grey"}, inside="linen")
