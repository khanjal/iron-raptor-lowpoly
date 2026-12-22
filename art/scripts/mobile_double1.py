"""GB_MobileHome_Double_01: a double-wide, 16.6 x 8.4 m: two halves with a seam, a low gable along the length, a gabled porch and shutters."""

from house_plan import BACK, BATH, BATH_LEAF, EAST, FRONT, FRONT_LEAF, HALL, K_OUTER, KITCHEN, LIVING, ROOM, WEST, door, opening, window
from mobile_building import mobile, mobile_style

NAME = "GB_MobileHome_Double_01"

FLOOR = {
    "rooms": [
        ("Bedroom1", ROOM, 0.0, 5.0, 0.0, 4.72), ("Bath", BATH, 0.0, 2.6, 4.72, 8.2), ("Utility", ROOM, 2.6, 5.0, 4.72, 8.2),
        ("Living", LIVING, 5.0, 11.2, 0.0, 4.72), ("Kitchen", KITCHEN, 5.0, 11.2, 4.72, 8.2), ("Hall", HALL, 11.2, 13.3, 3.4, 4.72),
        ("Bedroom2", ROOM, 11.2, 16.4, 0.0, 3.4), ("Bath2", BATH, 11.2, 13.3, 4.72, 8.2), ("Bedroom3", ROOM, 13.3, 16.4, 3.4, 8.2),
    ],
    "walls": [
        ("x", 4.72, 0.0, 5.0, [door(1.3, 1, -1, BATH_LEAF)]),
        ("y", 2.6, 4.72, 8.2, []),
        ("y", 5.0, 0.0, 8.2, [door(3.9, -1, -1), door(5.6, -1, -1)]),
        ("x", 4.72, 5.0, 11.2, [opening(8.1, 3.4)]),
        ("y", 11.2, 0.0, 3.4, []), ("y", 11.2, 4.72, 8.2, []),
        ("x", 3.4, 11.2, 16.4, [door(12.3, -1, -1)]),
        ("x", 4.72, 11.2, 13.3, [door(12.3, 1, -1, BATH_LEAF)]),
        ("y", 13.3, 3.4, 8.2, [door(4.06, 1, -1)]),
    ],
    K_OUTER: {
        FRONT: [window(2.5, 1.2, 1.05, 0.95, True), door(6.4, 1, -1, FRONT_LEAF), window(9.6, 1.2, 1.05, 1.0, True),
                window(13.8, 1.2, 1.05, 0.95, True)],
        BACK: [window(1.3, 0.6, 1.4, 0.6), door(3.4, -1, -1, FRONT_LEAF), window(4.565, 0.65, 1.4, 0.6), window(8.1, 1.2, 1.05, 0.95, True),
               window(12.25, 0.6, 1.4, 0.6), window(14.85, 1.0, 1.05, 0.95, True)],
        WEST: [window(2.36, 1.2, 1.05, 0.95, True)],
        EAST: [window(1.7, 1.0, 1.05, 0.95, True), window(6.3, 1.0, 1.05, 0.95, True)],
    },
}

PORCH = {"x": (5.3, 7.9), "depth": 1.8, "posts": [5.43, 7.77], "post": "square", "steps": (6.4, 1.5), "roof": "gable", "over": 0.2,
         "slope": 0.3, "beam": 2.75, "rail": True, "open": True, "back": 1.8}
PLAN = mobile((16.4, 8.2), FLOOR, {"kind": "gable", "ridge": "x", "slope": 0.3, "over": 0.25}, porch=PORCH, porch_steps=[(BACK, 3.4)],
              board=0.2, skirt_panel=9.5, halves=[2.05, 6.15], seam=True, plain_doors=[BACK], vents={FRONT: [2.0, 14.0], BACK: [1.6, 14.0]},
              lamps=[(FRONT, 7.4), (BACK, 2.45)], ac=(FRONT, 13.8), meter=(EAST, 3.4))
STYLE = mobile_style({"wall": "siding_blue", "shutter": "navy", "trim": "paint_white", "roof": "shingle", "front_door": "barn_red",
                      "step": "wood_grey"})
