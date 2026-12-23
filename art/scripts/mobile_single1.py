"""GB_MobileHome_Single_01: a 1990s single-wide, 18.2 x 4.9 m: lap siding, a shingled low gable, shutters and a wooden deck with a rail."""

from house_plan import BACK, BATH, BATH_LEAF, EAST, FRONT, FRONT_LEAF, HALL, K_OUTER, KITCHEN, LIVING, ROOM, WEST, door, opening, window
from mobile_plan import mobile, mobile_style

NAME = "GB_MobileHome_Single_01"

FLOOR = {
    "rooms": [
        ("Bedroom1", ROOM, 0.0, 3.6, 0.0, 4.7), ("Hall", HALL, 3.6, 6.2, 0.0, 1.36), ("Bath", BATH, 3.6, 6.2, 1.36, 4.7),
        ("Living", LIVING, 6.2, 11.6, 0.0, 4.7), ("Kitchen", KITCHEN, 11.6, 14.4, 0.0, 4.7), ("Bedroom2", ROOM, 14.4, 18.0, 0.0, 4.7),
    ],
    "walls": [
        ("y", 3.6, 0.0, 4.7, [door(0.68, -1, 1)]),
        ("x", 1.36, 3.6, 6.2, [door(4.9, 1, -1, BATH_LEAF)]),
        ("y", 6.2, 1.36, 4.7, []),
        ("y", 11.6, 0.0, 4.7, [opening(2.35, 2.6)]),
        ("y", 14.4, 0.0, 4.7, [door(1.2, 1, -1)]),
    ],
    K_OUTER: {
        FRONT: [window(1.8, 1.2, 1.05, 0.95, True), door(7.4, -1, -1, FRONT_LEAF), window(10.0, 1.2, 1.05, 1.0, True),
                window(13.0, 1.0, 1.05, 0.95, True), window(16.2, 1.2, 1.05, 0.95, True)],
        BACK: [window(1.8, 1.2, 1.05, 0.95, True), window(4.9, 0.6, 1.4, 0.6), window(8.4, 1.2, 1.05, 1.0, True),
               door(12.6, -1, 1, FRONT_LEAF), window(16.2, 1.2, 1.05, 0.95, True)],
        WEST: [window(2.35, 1.0, 1.05, 0.95, True)],
        EAST: [window(2.35, 1.0, 1.05, 0.95, True)],
    },
}

DECK = {"x": (6.3, 9.9), "depth": 2.2, "posts": [6.43, 9.77], "post": "square", "steps": (7.4, 1.6), "roof": None, "beam": 1.12, "rail": True,
        "open": True, "wall_posts": True}
PLAN = mobile((18.0, 4.7), FLOOR, {"kind": "gable", "ridge": "x", "slope": 0.23, "over": 0.25}, porch=DECK, porch_steps=[(BACK, 12.6)],
              board=0.2, skirt_panel=9.0, vents={FRONT: [2.2, 15.8], BACK: [2.2, 15.8]}, lamps=[(FRONT, 8.35), (BACK, 13.55)],
              ac=(WEST, 2.35), meter=(EAST, 4.0))
STYLE = mobile_style({"wall": "cream", "shutter": "roof_green", "trim": "paint_white", "roof": "fabric_brown", "front_door": "book_green",
                      "step": "wood_grey"})
