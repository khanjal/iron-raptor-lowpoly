"""GB_House_RowHouse_01: a brick row house, 6.0 x 12.0 m, three storeys, a stoop of five steps, a flat roof behind a heavy cornice and blank party
walls, so that copies stand side by side 6.0 m apart."""

from house_plan import (BACK, BATH, BATH_LEAF, DINING, FRONT, FRONT_LEAF, HALL, K_GROUND, K_OUTER, K_UPPER, KITCHEN, LIVING, ROOM, STAIR,
                        door, opening, plan, stair, style, window)

NAME = "GB_House_RowHouse_01"
FLOOR = 0.9


def _ground():
    return {
        "rooms": [
            ("Entry", STAIR, 0.0, 2.2, 0.0, 7.45), ("Parlor", LIVING, 2.2, 5.8, 0.0, 4.2), ("Dining", DINING, 2.2, 5.8, 4.2, 8.2),
            ("Dining+", DINING, 0.0, 2.2, 7.45, 8.2), ("Kitchen", KITCHEN, 0.0, 5.8, 8.2, 11.8),
        ],
        "walls": [
            ("y", 2.2, 0.0, 7.45, [door(1.2, 1, -1)]),
            ("x", 7.45, 0.0, 2.2, []),
            ("x", 4.2, 2.2, 5.8, [opening(3.9, 2.2)]),
            ("x", 8.2, 0.0, 5.8, [door(4.2, 1, 1)]),
        ],
        K_OUTER: {
            FRONT: [door(1.1, 1, -1, FRONT_LEAF), window(3.25, 0.9, 0.7, 1.7), window(4.75, 0.9, 0.7, 1.7)],
            BACK: [door(1.3, -1, -1, FRONT_LEAF), window(3.4, 0.9, 1.0, 1.2), window(4.7, 0.8, 1.0, 1.2)],
        },
    }


def _upper():
    return {
        "rooms": [
            ("Bedroom{n}", ROOM, 0.0, 5.8, 0.0, 3.2), ("Landing{n}", STAIR, 0.0, 2.2, 3.2, 7.45), ("Landing{n}+", HALL, 2.2, 3.34, 3.2, 7.45),
            ("Bath{n}", BATH, 3.34, 5.8, 3.2, 6.0), ("Bedroom{n}B+", ROOM, 3.34, 5.8, 6.0, 7.45), ("Bedroom{n}B", ROOM, 0.0, 5.8, 7.45, 11.8),
        ],
        "walls": [
            ("x", 3.2, 0.0, 5.8, [door(1.6, -1, 1)]),
            ("y", 2.2, 4.05, 7.45, []),
            ("y", 3.34, 3.2, 7.45, [door(4.6, 1, -1, BATH_LEAF)]),
            ("x", 6.0, 3.34, 5.8, []),
            ("x", 7.45, 0.0, 3.34, [door(2.77, 1, 1)]),
        ],
        K_OUTER: {
            FRONT: [window(1.15, 0.9, 0.7, 1.6), window(2.9, 0.9, 0.7, 1.6), window(4.65, 0.9, 0.7, 1.6)],
            BACK: [window(1.4, 0.9, 0.9, 1.3), window(4.4, 0.9, 0.9, 1.3)],
        },
    }


PLAN = plan((5.8, 11.8), FLOOR, {K_GROUND: _ground(), K_UPPER: _upper()}, [K_GROUND, K_UPPER, K_UPPER],
            {"kind": "flat", "front": 1.1, "back": 0.45, "sides": 0.45},
            stairs=[stair("Entry", (0.0, 2.2, 3.2, 7.45), "+y", 4.45)],
            porch_steps=[(FRONT, 1.1), (BACK, 1.3)], stoop=True, step_width=1.3, board=None, flush=True, belt=True, lintels=True, downspout=5.6)
STYLE = style(FLOOR, {"wall": "brick", "trim": "stucco", "roof": "rubber", "front_door": "book_green", "plinth": "rock", "rail": "black"})
