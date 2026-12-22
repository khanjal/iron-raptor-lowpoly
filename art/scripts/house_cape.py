"""GB_House_Cape_01: a one and a half storey Cape Cod, 11.0 x 8.2 m, two dormers in front and one behind, a chimney in the middle."""

from house_plan import (BACK, BATH, BATH_LEAF, DINING, EAST, EAVES, FRONT, FRONT_LEAF, HALL, INNER, K_GROUND, K_OUTER, K_ROOF, KITCHEN, LIVING,
                        PANEL, ROOM, STAIR, WEST, door, style, window)

BEDROOM, LANDING, ENTRY, K_WINDOW = "Bedroom", "Landing", "Entry", "window"
NAME = "GB_House_Cape_01"
WIDTH, DEPTH = 10.8, 8.0
LIVING_END, DINING_START = 4.35, 6.45
STAIR_BACK = 5.5
KITCHEN_START = 4.4
SLOPE, EAVE = 0.9, 0.65               # the roof's rise to run, and its underside's height at the front wall's inner face
LOW = 1.5                             # the walls under the roof
KNEE_FRONT = 0.1 + (LOW - EAVE) / SLOPE - 0.06     # the low wall's middle: its face to the room stands where the slope is LOW high
KNEE_BACK = DEPTH - KNEE_FRONT
HALL_END = 7.45                        # the upper floor's passage beside the stairwell
BATH_DORMER = (LIVING_END + HALL_END) / 2     # the middle of the upper bath
FLOOR = 0.36
BREAST_END = LIVING_END - INNER / 2      # the chimney stands against the living room's inner wall


def front_window(u):
    return window(u, 0.8, 0.75, 1.35, True)


def cape_ground():
    return {
        "rooms": [
            ("Living", LIVING, 0.0, LIVING_END, 0.0, DEPTH),
            (ENTRY, STAIR, LIVING_END, DINING_START, 0.0, STAIR_BACK),
            ("Bath", BATH, LIVING_END, DINING_START, STAIR_BACK, DEPTH),
            ("Dining", DINING, DINING_START, WIDTH, 0.0, KITCHEN_START),
            ("Kitchen", KITCHEN, DINING_START, WIDTH, KITCHEN_START, DEPTH),
        ],
        "walls": [
            ("y", LIVING_END, 0.0, DEPTH, [door(1.7, -1, -1), door(6.6, 1, 1, BATH_LEAF)]),
            ("y", DINING_START, 0.0, DEPTH, [door(1.7, 1, -1)]),
            ("x", KITCHEN_START, DINING_START, WIDTH, [door(7.6, 1, -1)]),
            ("x", STAIR_BACK, LIVING_END, DINING_START, []),
        ],
        K_OUTER: {
            FRONT: [front_window(1.15), front_window(3.2), door(5.4, 1, -1, FRONT_LEAF), front_window(7.6), front_window(9.65)],
            BACK: [window(2.2, 1.0, 0.9, 1.2), window(5.4, 0.6, 1.4, 0.7), door(7.7, -1, -1, FRONT_LEAF), window(9.6, 1.0, 1.0, 1.1)],
            WEST: [window(2.0, 0.8, 0.75, 1.35), window(6.0, 0.8, 0.75, 1.35)],
            EAST: [window(2.2, 0.8, 0.75, 1.35), window(6.2, 0.8, 0.75, 1.35)],
        },
    }


def cape_upper():
    face = INNER / 2
    wall_end = DEPTH - 0.1
    gables = [window(2.7, 0.8, 0.45, 1.05), window(5.3, 0.8, 0.45, 1.05)]
    return {
        "rooms": [
            (BEDROOM + "1", ROOM, 0.0, LIVING_END, KNEE_FRONT, KNEE_BACK),
            (LANDING, STAIR, LIVING_END, DINING_START, KNEE_FRONT, STAIR_BACK),
            (LANDING + "+", HALL, DINING_START, HALL_END, KNEE_FRONT, STAIR_BACK),
            ("Bath2", BATH, LIVING_END, HALL_END, STAIR_BACK, KNEE_BACK),
            (BEDROOM + "2", ROOM, HALL_END, WIDTH, KNEE_FRONT, KNEE_BACK),
            ("EavesW+", EAVES, 0.0, LIVING_END, 0.0, KNEE_FRONT),
            ("EavesWB+", EAVES, 0.0, LIVING_END, KNEE_BACK, DEPTH),
            ("EavesM+", EAVES, LIVING_END, HALL_END, 0.0, KNEE_FRONT),
            ("EavesMB+", EAVES, LIVING_END, HALL_END, KNEE_BACK, DEPTH),
            ("EavesE+", EAVES, HALL_END, WIDTH, 0.0, KNEE_FRONT),
            ("EavesEB+", EAVES, HALL_END, WIDTH, KNEE_BACK, DEPTH),
        ],
        "walls": [
            ("y", LIVING_END, KNEE_FRONT - face, wall_end, [door(2.18, -1, -1)]),
            ("y", HALL_END, KNEE_FRONT - face, wall_end, [door(2.18, 1, -1)]),
            ("y", DINING_START, 2.65, STAIR_BACK - face, []),
            ("x", STAIR_BACK, LIVING_END + face, HALL_END - face, [door(6.9, 1, 1, BATH_LEAF)]),
        ],
        "knee": [
            (KNEE_FRONT, [(0.1, 2.175 - 0.75), (2.175 + 0.75, LIVING_END - face), (LIVING_END + face, HALL_END - face),
                          (HALL_END + face, 8.625 - 0.75), (8.625 + 0.75, WIDTH - 0.1)]),
            (KNEE_BACK, [(0.1, LIVING_END - face), (LIVING_END + face, BATH_DORMER - 0.75), (BATH_DORMER + 0.75, HALL_END - face),
                         (HALL_END + face, WIDTH - 0.1)]),
        ],
        K_OUTER: {WEST: gables, EAST: gables},
    }


PLAN = {
    "size": (WIDTH, DEPTH),
    K_GROUND: FLOOR,
    "ceiling": 2.6,
    "outer_wall": 0.2,
    "inner_wall": INNER,
    "risers": 8,
    "step": (0.18, 0.26),
    "inside_doors": {PANEL: (0.81, 2.03), BATH_LEAF: (0.76, 2.03)},
    "storeys": [K_GROUND, "upper"],
    "floors": {K_GROUND: cape_ground(), "upper": cape_upper()},
    "stairs": [{"name": ENTRY, "hall": (LIVING_END, DINING_START, 0.0, STAIR_BACK), "climb": "+y", "first": 2.65, K_ROOF: False, "width": 0.95}],
    K_ROOF: {
        "gable": {"eave": EAVE, "slope": SLOPE, "flat": 2.4, "thick": 0.2, "over": 0.45, "low": LOW},
        "dormer": {"face": 0.5, "wall": 0.15, K_OUTER: 1.5, "plate": 2.35, "sill": 1.3, "head": 2.2, "glass": 0.8, "pitch": 0.9, "over": 0.15,
                   "slab": 0.1},
        "dormers": [(2.175, False), (8.625, False), (BATH_DORMER, True)],     # (x, whether on the back)
        "knee": KNEE_FRONT + INNER / 2,
        "scuppers": [],
    },
    "chimney": {"breast": {"x": (3.55, BREAST_END), "y": (3.15, 4.85), "niche": (3.55, 4.45, 0.8)},
                "shaft": {"x": (3.55, BREAST_END), "y": (3.55, 4.45)}, "above": 0.85},
    "porch_steps": [(FRONT, 5.4), (BACK, 7.7)],
}
STYLE = style(FLOOR, {"wall": "siding_blue", "trim": "paint_white", K_ROOF: "shingle", "front_door": "book_red", "plinth": "brick"})
