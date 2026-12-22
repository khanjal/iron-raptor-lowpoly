"""GB_MobileHome_Single_03: an old single-wide of the 1950s or 60s, 13.4 x 4.5 m: two bands of colour, a raised middle roof with small lights."""

from house_plan import BACK, BATH, BATH_LEAF, EAST, FRONT, FRONT_LEAF, HALL, K_OUTER, KITCHEN, LIVING, ROOM, WEST, door, opening, window
from house_building import K_WAINSCOT
from mobile_building import mobile, mobile_style

NAME = "GB_MobileHome_Single_03"
GALV = "metal_galv"

FLOOR = {
    "rooms": [
        ("Kitchen", KITCHEN, 0.0, 3.2, 0.0, 4.3), ("Living", LIVING, 3.2, 7.4, 0.0, 4.3), ("Hall", HALL, 7.4, 9.8, 2.94, 4.3),
        ("Bath", BATH, 7.4, 9.8, 0.0, 2.94), ("Bedroom1", ROOM, 9.8, 13.2, 0.0, 4.3),
    ],
    "walls": [
        ("y", 3.2, 0.0, 4.3, [opening(2.15, 2.6)]),
        ("y", 7.4, 0.0, 2.94, []),
        ("x", 2.94, 7.4, 9.8, [door(8.6, -1, -1, BATH_LEAF)]),
        ("y", 9.8, 0.0, 4.3, [door(3.6, 1, -1)]),
    ],
    K_OUTER: {
        FRONT: [window(1.6, 1.0, 1.05, 0.9), door(4.2, 1, -1, FRONT_LEAF), window(6.2, 1.2, 1.05, 0.9), window(8.6, 0.6, 1.4, 0.6),
                window(11.5, 1.0, 1.05, 0.9)],
        BACK: [window(1.6, 1.0, 1.05, 0.9), window(5.3, 1.2, 1.05, 0.9), door(11.2, -1, 1, FRONT_LEAF), window(12.7, 0.6, 1.05, 0.9)],
        WEST: [window(2.15, 2.2, 1.05, 0.95, "picture")],
        EAST: [window(2.15, 0.9, 1.05, 0.9)],
    },
}

PLAN = mobile((13.2, 4.3), FLOOR, {"kind": "raised", "over": 0.08, "middle": (2.0, 6.6, 0.8, 3.5)}, porch_steps=[(FRONT, 4.2), (BACK, 11.2)],
              board=None, skirt_panel=8.2, **{K_WAINSCOT: 0.82})
STYLE = mobile_style({"wall": "paper", "trim": GALV, "roof": GALV, "front_door": "paint_yellow", "plinth": "trailer_teal",
                      "stone": GALV, "step": "wood_grey", "skirt": "wood_grey", "rail": "metal_dark"}, inside="wallpaper")
