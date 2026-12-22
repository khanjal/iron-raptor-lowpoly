"""GB_MobileHome_Single_02: a 1970s single-wide, 19.4 x 4.9 m: metal in two tones with a stripe, a bowed metal roof and a big end window."""

from house_plan import (BACK, BATH, BATH_LEAF, EAST, FRONT, FRONT_LEAF, HALL, K_OUTER, KITCHEN, LIVING, ROOM, WEST, door, opening,
                        window)
from house_building import K_WAINSCOT
from mobile_building import mobile, mobile_style

NAME = "GB_MobileHome_Single_02"

FLOOR = {
    "rooms": [
        ("Living", LIVING, 0.0, 5.0, 0.0, 4.7), ("Kitchen", KITCHEN, 5.0, 8.4, 0.0, 4.7), ("Hall", HALL, 8.4, 15.8, 3.34, 4.7),
        ("Bedroom2", ROOM, 8.4, 11.2, 0.0, 3.34), ("Bath", BATH, 11.2, 13.1, 0.0, 3.34), ("Bedroom3", ROOM, 13.1, 15.8, 0.0, 3.34),
        ("Bedroom1", ROOM, 15.8, 19.2, 0.0, 4.7),
    ],
    "walls": [
        ("y", 5.0, 0.0, 4.7, [opening(2.35, 3.0)]),
        ("y", 8.4, 0.0, 3.34, []),
        ("x", 3.34, 8.4, 15.8, [door(9.8, -1, -1), door(12.15, -1, -1, BATH_LEAF), door(14.45, -1, -1)]),
        ("y", 11.2, 0.0, 3.34, []), ("y", 13.1, 0.0, 3.34, []),
        ("y", 15.8, 0.0, 4.7, [door(4.0, 1, 1)]),
    ],
    K_OUTER: {
        FRONT: [window(1.6, 1.2, 1.05, 0.9), door(3.6, 1, -1, FRONT_LEAF), window(6.7, 1.2, 1.05, 0.9), window(9.8, 1.2, 1.05, 0.9),
                window(12.15, 0.6, 1.4, 0.6), window(14.45, 1.2, 1.05, 0.9), window(17.5, 1.2, 1.05, 0.9)],
        BACK: [window(2.5, 1.2, 1.05, 0.9), door(6.6, -1, 1, FRONT_LEAF), window(17.5, 1.2, 1.05, 0.9)],
        WEST: [window(2.35, 2.4, 0.9, 1.05, "picture")],
        EAST: [window(2.35, 0.9, 1.05, 0.9)],
    },
}

PLAN = mobile((19.2, 4.7), FLOOR, {"kind": "bow", "rise": 0.38, "over": 0.08}, porch_steps=[(FRONT, 3.6), (BACK, 6.6)], board=None,
              skirt_panel=10.5, **{K_WAINSCOT: 0.76})
STYLE = mobile_style({"wall": "paint_white", "trim": "metal_galv", "roof": "office_grey", "front_door": "rust", "plinth": "tan",
                      "stone": "rust", "step": "metal_galv", "rail": "metal_dark"}, inside="wallpaper")
