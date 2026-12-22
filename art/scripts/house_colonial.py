"""GB_House_Colonial_01: a two storey colonial, 11.6 x 8.6 m, five windows across, the door in the middle under a small pediment, a side gable
between two end chimneys."""

from house_plan import (BACK, BATH, BATH_LEAF, DINING, EAST, FRONT, FRONT_LEAF, HALL, K_GROUND, K_OUTER, K_UPPER, KITCHEN, LIVING, ROOM, STAIR,
                        WEST, door, plan, stair, style, window)

NAME = "GB_House_Colonial_01"
FLOOR = 0.36
ACROSS = (1.05, 2.95, 8.45, 10.35)


def _front(u):
    return window(u, 0.8, 0.75, 1.4, True)


def _plain(u, width=0.8):
    return window(u, width, 0.75, 1.4)


def _ground():
    return {
        "rooms": [
            ("Living", LIVING, 0.0, 4.6, 0.0, 5.0), ("Study", ROOM, 0.0, 4.6, 5.0, 8.4), ("Entry", STAIR, 4.6, 6.8, 0.0, 5.0),
            ("Bath", BATH, 4.6, 6.8, 5.0, 8.4), ("Dining", DINING, 6.8, 11.4, 0.0, 4.4), ("Kitchen", KITCHEN, 6.8, 11.4, 4.4, 8.4),
        ],
        "walls": [
            ("y", 4.6, 0.0, 8.4, [door(1.15, -1, -1)]),
            ("y", 6.8, 0.0, 8.4, [door(1.15, 1, -1), door(6.2, -1, 1, BATH_LEAF)]),
            ("x", 5.0, 0.0, 4.6, [door(2.0, 1, -1)]),
            ("x", 5.0, 4.6, 6.8, []),
            ("x", 4.4, 6.8, 11.4, [door(8.0, 1, -1)]),
        ],
        K_OUTER: {
            FRONT: [*[_front(u) for u in ACROSS], door(5.7, 1, -1, FRONT_LEAF)],
            BACK: [_plain(1.5), _plain(3.3), window(5.7, 0.6, 1.4, 0.7), door(8.6, -1, -1, FRONT_LEAF), window(10.3, 1.0, 1.0, 1.2)],
            WEST: [_plain(1.6), _plain(6.8)],
            EAST: [_plain(1.6), _plain(6.8)],
        },
    }


def _upper():
    return {
        "rooms": [
            ("Bedroom1", ROOM, 0.0, 4.6, 0.0, 4.2), ("Bedroom2", ROOM, 0.0, 4.6, 4.2, 8.4), ("Landing", STAIR, 4.6, 6.8, 0.0, 5.0),
            ("Landing+", HALL, 6.8, 7.92, 0.0, 5.0), ("Landing++", HALL, 4.6, 7.92, 5.0, 6.2), ("Bath2", BATH, 4.6, 7.92, 6.2, 8.4),
            ("Bath3", BATH, 7.92, 11.4, 0.0, 1.9), ("Bedroom3", ROOM, 7.92, 11.4, 1.9, 4.9), ("Bedroom4", ROOM, 7.92, 11.4, 4.9, 8.4),
        ],
        "walls": [
            ("y", 4.6, 0.0, 8.4, [door(1.15, -1, -1), door(5.6, -1, 1)]),
            ("y", 6.8, 1.6, 5.0, []),
            ("x", 5.0, 4.6, 6.8, []),
            ("x", 6.2, 4.6, 7.92, [door(5.7, 1, -1, BATH_LEAF)]),
            ("y", 7.92, 0.0, 8.4, [door(0.95, 1, -1, BATH_LEAF), door(3.0, 1, -1), door(5.6, 1, -1)]),
            ("x", 4.2, 0.0, 4.6, []), ("x", 1.9, 7.92, 11.4, []), ("x", 4.9, 7.92, 11.4, []),
        ],
        K_OUTER: {
            FRONT: [*[_front(u) for u in ACROSS], _front(5.7)],
            BACK: [_plain(1.5), _plain(3.3), window(6.3, 0.6, 1.4, 0.7), _plain(9.6)],
            WEST: [_plain(1.6), _plain(6.8)],
            EAST: [_plain(2.45), _plain(6.8)],
        },
    }


PLAN = plan((11.4, 8.4), FLOOR, {K_GROUND: _ground(), K_UPPER: _upper()}, [K_GROUND, K_UPPER],
            {"kind": "gable", "ridge": "x", "slope": 0.7, "over": 0.4},
            stairs=[stair("Entry", (4.6, 6.8, 0.0, 5.0), "+y", 2.0)],
            porch_steps=[(FRONT, 5.7), (BACK, 8.6)], pediment=True, board=0.24,
            chimneys=[{"side": side, "y": y, "depth": 0.45, "above": 0.7} for side, y in ((WEST, (3.6, 4.6)), (EAST, (3.05, 4.05)))],
            fireplaces=[{"x": (10.79, 11.3), "y": (3.45, 4.75), "niche": (3.7, 4.5, 0.8), "west": True},
                        {"x": (10.79, 11.3), "y": (2.9, 4.2), "niche": (3.15, 3.95, 0.75)}])
STYLE = style(FLOOR, {"wall": "enamel_white", "trim": "paint_white", "roof": "metal_dark", "front_door": "navy", "plinth": "brick",
                      "shutter": "pine"})
