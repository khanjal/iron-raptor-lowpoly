"""GB_UniversityHall_01: a university hall you can walk through: three storeys, an entrance hall two storeys high behind six columns and a pediment,
a raked lecture theatre in a wing of its own, seminar rooms, laboratories and offices (docs/assets/briefs/large-buildings.md, "University hall:
the floor plan").

The plan and the style of big_building.py. Run through tools/build_site_assets.py, group "big_university".

Where the brief's numbers put a partition of the third storey into a window of the front, the partition moved to the nearest wall pier: the west
laboratory is 12.7 wide, the preparation room 3.1, the east laboratory 11, the meeting room 11.7 and the three front offices 3.15.
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import shapes
import big_parts
import big_facade
import big_outline
import big_stairs
import big_lifts
import big_theatre
import big_portico
import big_building

for _m in (common, props_lib, shapes, big_parts, big_facade, big_outline, big_stairs, big_lifts, big_theatre, big_portico, big_building):
    importlib.reload(_m)

NAME = "GB_UniversityHall_01"
WIDTH, BLOCK_DEPTH, DEPTH = 48.0, 20.6, 33.6              # with the theatre's wing behind the middle
FRONT_END, BACK_START = 8.8, 11.8                         # the corridor's two walls
CORRIDOR_MID = (FRONT_END + BACK_START) / 2
WING = (17.0, 31.0)
MIDDLE = WIDTH / 2
BACK = ("x", BLOCK_DEPTH)                                  # the block's back wall ("back" is the end of the wing)
FRONT = "front"
CONCRETE = "concrete"
OFFICE_GREY = "office_grey"
LAMINATE = "laminate"
K_STAIR = "stair"
K_HEIGHT = "height"
K_WIDTH = "width"
K_GROUND = "ground"

CORRIDOR_NAME = "Corridor{n}"
# kinds of room
CORRIDOR, STAIR, LIFT, TOILET, HALL, GALLERY, SEMINAR, OFFICE, FOYER, THEATRE, VOID, LOUNGE, PROJECTION, LAB, PREP, MEETING, UTILITY, GODS = (
    "corridor", K_STAIR, "lift", "toilet", "hall", "gallery", "seminar", "office", "foyer", "theatre", "void", "lounge", "projection", "lab",
    "prep", "meeting", "utility", "theatre_upper")
DOOR, DOUBLE, WINDOW, GLAZED, OPEN, SUNK = "door", "double", "window", "glazed", "open", "sunk"
SOLID = "solid"

SILL, WINDOW_H = 0.7, 2.0                                  # storeys 1 and 2: the head at 2.7
TOP_SILL, TOP_H = 0.9, 1.7                                 # storey 3 a little shorter (and its sills clear the pediment)
WIDE = 1.4
STAIR_SIDE, BLIND = 14.0, 17.7                             # the stair halls' side walls: a window over the floor landing, short of the
                                                           # flights, and beyond it, where a flight runs along the wall, a blind niche
# the middles of the front's windows: six bays each side of the portico, five between the columns
WEST_BAYS = (1.6, 4.75, 7.9, 11.1, 14.25, 17.4)
EAST_BAYS = tuple(round(WIDTH - u, 2) for u in reversed(WEST_BAYS))
HALL_BAYS = (20.32, 22.16, 24.0, 25.84, 27.68)
COLUMNS = (19.4, 21.24, 23.08, 24.92, 26.76, 28.6)
EXIT_Y = 32.2                                              # the theatre's lower doors, along its side walls


def window(u, width=WIDE, sill=SILL, height=WINDOW_H):
    return (WINDOW, u, width, sill, height)


def tall(u, width=WIDE):
    """A window of the third storey."""
    return window(u, width, TOP_SILL, TOP_H)


def high(u):
    """A toilet's window."""
    return window(u, 1.2, 1.9, 0.6)


def door(u, way, hinge=-1, leaf="room"):
    return (DOOR, leaf, u, way, hinge, 0)


def double(u, way, leaf="room", sign=0):
    return (DOUBLE, leaf, u, way, sign)


def opening(u, width):
    return (OPEN, u, width, 2.4)


def walls_across(places, y0, y1):
    return [("y", x, y0, y1, []) for x in places]


# ----- the services, the same on every storey --------------------------------------------------------------------------
def service_rooms():
    return [
        ("StairW_{n}", STAIR, 0.0, 3.6, BACK_START, BLOCK_DEPTH),
        ("Women{n}", TOILET, 13.0, 17.0, BACK_START, BLOCK_DEPTH),
        ("Men{n}", TOILET, 31.0, 35.0, BACK_START, BLOCK_DEPTH),
        ("Lift", LIFT, 35.0, 37.6, BACK_START, 14.4),
        ("Cleaner{n}", UTILITY, 35.0, 37.6, 14.4, BLOCK_DEPTH),
        ("StairE_{n}", STAIR, 44.4, WIDTH, BACK_START, BLOCK_DEPTH),
    ]


def service_walls():
    return [
        *walls_across((3.6, 13.0, 31.0, 37.6, 44.4), BACK_START, BLOCK_DEPTH),
        ("x", 14.4, 35.0, 37.6, []),
        ("y", 35.0, BACK_START, BLOCK_DEPTH, [door(16.2, 1, leaf=SOLID)]),          # the cleaner's room is reached past the lift
    ]


def service_doors():
    """What the services put into the corridor's back wall."""
    return [double(1.82, 1, K_STAIR, -1), door(15.0, 1, leaf=SOLID), door(33.0, 1, leaf=SOLID), ("lift", 36.3, "A"),
            double(46.18, 1, K_STAIR, -1)]


def side_walls(end, unit):
    """An end wall of the block: two windows to a front room, what ends the corridor and a window to the stair hall."""
    return [unit(2.6), unit(6.2), end, unit(STAIR_SIDE, 1.2)]


def outer(front, back, west_end, east_end, more=None, unit=window):
    return {FRONT: front, BACK: back, "west": side_walls(west_end, unit), "east": side_walls(east_end, unit), **(more or {})}


# ----- storey 1 --------------------------------------------------------------------------------------------------------
def ground():
    rooms = [
        ("SeminarA{n}", SEMINAR, 0.0, 9.5, 0.0, FRONT_END),
        ("SeminarB{n}", SEMINAR, 9.5, 19.0, 0.0, FRONT_END),
        ("EntranceHall", HALL, 19.0, 29.0, 0.0, FRONT_END),
        ("StudentOffice", OFFICE, 29.0, 38.5, 0.0, FRONT_END),
        ("SeminarC{n}", SEMINAR, 38.5, WIDTH, 0.0, FRONT_END),
        (CORRIDOR_NAME, CORRIDOR, 0.0, WIDTH, FRONT_END, BACK_START),
        *service_rooms(),
        ("SeminarD{n}", SEMINAR, 3.6, 13.0, BACK_START, BLOCK_DEPTH),
        ("Foyer", FOYER, *WING, BACK_START, BLOCK_DEPTH),
        ("SeminarE{n}", SEMINAR, 37.6, 44.4, BACK_START, BLOCK_DEPTH),
        ("Theatre", THEATRE, *WING, BLOCK_DEPTH, DEPTH),
    ]
    walls = [
        ("x", FRONT_END, 0.0, WIDTH, [door(8.3, -1, 1), door(10.7, -1), opening(MIDDLE, 9.4), door(30.2, -1), door(39.7, -1)]),
        ("x", BACK_START, 0.0, WIDTH, [*service_doors(), door(8.3, 1), opening(MIDDLE, 12.8), door(41.0, 1)]),
        *walls_across((9.5, 19.0, 29.0, 38.5), 0.0, FRONT_END),
        *walls_across((17.0,), BACK_START, BLOCK_DEPTH),
        *service_walls(),
        ("x", BLOCK_DEPTH, *WING, [door(17.75, -1, -1), door(30.25, -1, 1)]),
    ]
    front = [*[window(u) for u in (*WEST_BAYS, *EAST_BAYS)], *[window(u, 1.0) for u in (20.32, 22.16, 25.84, 27.68)], ("entrance", MIDDLE)]
    back = [window(5.5), window(8.3), window(11.1), high(15.0), high(33.0), window(39.6), window(42.4)]
    exits = {("y", WING[0]): [(SUNK, "exit", EXIT_Y, -1, 1, 0)], ("y", WING[1]): [(SUNK, "exit", EXIT_Y, 1, 1, 0)], "back": []}
    return {"footprint": [(0.0, WIDTH, 0.0, BLOCK_DEPTH), (*WING, BLOCK_DEPTH, DEPTH)], "rooms": rooms, "walls": walls,
            "outer": outer(front, back, double(CORRIDOR_MID, -1, "exit", 1), double(CORRIDOR_MID, 1, "exit", -1), exits)}


# ----- storey 2 --------------------------------------------------------------------------------------------------------
def upper_hall():
    rooms = [
        ("SeminarA{n}", SEMINAR, 0.0, 9.5, 0.0, FRONT_END),
        ("SeminarB{n}", SEMINAR, 9.5, 19.0, 0.0, FRONT_END),
        ("Gallery{n}", GALLERY, 19.0, 29.0, 6.8, FRONT_END),
        ("EntranceVoid+", VOID, 19.0, 29.0, 0.0, 6.8),
        ("SeminarC{n}", SEMINAR, 29.0, 38.5, 0.0, FRONT_END),
        ("SeminarD{n}", SEMINAR, 38.5, WIDTH, 0.0, FRONT_END),
        (CORRIDOR_NAME, CORRIDOR, 0.0, WIDTH, FRONT_END, BACK_START),
        *service_rooms(),
        ("SeminarE{n}", SEMINAR, 3.6, 13.0, BACK_START, BLOCK_DEPTH),
        ("StudyLounge", LOUNGE, *WING, BACK_START, 17.6),
        ("StudyLounge+", LOUNGE, WING[0], 22.0, 17.6, BLOCK_DEPTH),
        ("StudyLounge+", LOUNGE, 26.0, WING[1], 17.6, BLOCK_DEPTH),
        ("Projection", PROJECTION, 22.0, 26.0, 17.6, BLOCK_DEPTH),
        ("SeminarF{n}", SEMINAR, 37.6, 44.4, BACK_START, BLOCK_DEPTH),
        ("TheatreUpper+", GODS, *WING, BLOCK_DEPTH, DEPTH),
    ]
    walls = [
        ("x", FRONT_END, 0.0, WIDTH, [door(8.3, -1, 1), door(10.7, -1), opening(MIDDLE, 9.4), door(30.2, -1), door(39.7, -1)]),
        ("x", BACK_START, 0.0, WIDTH, [*service_doors(), door(8.3, 1), double(19.6, 1), double(28.4, 1), door(41.0, 1)]),
        *walls_across((9.5, 19.0, 29.0, 38.5), 0.0, FRONT_END),
        *walls_across((17.0,), BACK_START, BLOCK_DEPTH),
        *service_walls(),
        ("y", 22.0, 17.6, BLOCK_DEPTH, []),
        ("y", 26.0, 17.6, BLOCK_DEPTH, []),
        ("x", 17.6, 22.0, 26.0, [door(23.0, 1)]),
        ("x", BLOCK_DEPTH, *WING, [(GLAZED, MIDDLE, 2.0, 1.1, 0.9, -1)]),
    ]
    front = [window(u) for u in (*WEST_BAYS, *EAST_BAYS)] + [window(u, 1.0) for u in HALL_BAYS]
    back = [window(5.5), window(8.3), window(11.1), high(15.0), high(33.0), window(39.6), window(42.4)]
    return {"footprint": [(0.0, WIDTH, 0.0, BLOCK_DEPTH), (*WING, BLOCK_DEPTH, DEPTH)], "rooms": rooms, "walls": walls,
            "outer": outer(front, back, window(CORRIDOR_MID, 1.6), window(CORRIDOR_MID, 1.6), {("y", WING[0]): [], ("y", WING[1]): [], "back": []})}


# ----- storey 3 --------------------------------------------------------------------------------------------------------
PREP_WALLS = (12.7, 15.8, 26.76, 38.5)                     # between the front's windows: the laboratories, preparation room and meeting room
FRONT_OFFICES = (38.5, 41.65, 44.8, WIDTH)
LOW_OFFICES = (3.6, 6.73, 9.87, 13.0)
MID_OFFICES = (17.0, 20.5, 24.0, 27.5, 31.0)


def pairs(marks):
    return list(zip(marks, marks[1:]))


def top():
    rooms = [
        ("LaboratoryA", LAB, 0.0, PREP_WALLS[0], 0.0, FRONT_END),
        ("Preparation", PREP, PREP_WALLS[0], PREP_WALLS[1], 0.0, FRONT_END),
        ("LaboratoryB", LAB, PREP_WALLS[1], PREP_WALLS[2], 0.0, FRONT_END),
        ("MeetingA", MEETING, PREP_WALLS[2], PREP_WALLS[3], 0.0, FRONT_END),
        *[(f"Office{i + 1}", OFFICE, a, b, 0.0, FRONT_END) for i, (a, b) in enumerate(pairs(FRONT_OFFICES))],
        (CORRIDOR_NAME, CORRIDOR, 0.0, WIDTH, FRONT_END, BACK_START),
        *service_rooms(),
        *[(f"Office{i + 4}", OFFICE, a, b, BACK_START, BLOCK_DEPTH) for i, (a, b) in enumerate(pairs(LOW_OFFICES))],
        *[(f"Office{i + 7}", OFFICE, a, b, BACK_START, BLOCK_DEPTH) for i, (a, b) in enumerate(pairs(MID_OFFICES))],
        ("MeetingB", MEETING, 37.6, 44.4, BACK_START, BLOCK_DEPTH),
    ]
    offices_front = [door((a + b) / 2, -1) for a, b in pairs(FRONT_OFFICES)]
    offices_back = [door((a + b) / 2, 1) for a, b in (*pairs(LOW_OFFICES), *pairs(MID_OFFICES))]
    walls = [
        ("x", FRONT_END, 0.0, WIDTH, [double(6.3, -1), door(14.25, -1), double(21.2, -1), double(32.6, -1), *offices_front]),
        ("x", BACK_START, 0.0, WIDTH, [*service_doors(), *offices_back, double(41.0, 1)]),
        *walls_across((*PREP_WALLS, *FRONT_OFFICES[1:-1]), 0.0, FRONT_END),
        *walls_across((*LOW_OFFICES[1:-1], 17.0, *MID_OFFICES[1:-1]), BACK_START, BLOCK_DEPTH),
        *service_walls(),
    ]
    front = [tall(u) for u in (*WEST_BAYS, *EAST_BAYS)] + [tall(u, 1.0) for u in HALL_BAYS]
    back = [tall((a + b) / 2, 1.3) for a, b in (*pairs(LOW_OFFICES), *pairs(MID_OFFICES))]
    back += [high(15.0), high(33.0), tall(39.6), tall(42.4)]
    return {"footprint": [(0.0, WIDTH, 0.0, BLOCK_DEPTH)], "rooms": rooms, "walls": walls,
            "outer": outer(front, back, tall(CORRIDOR_MID, 1.6), tall(CORRIDOR_MID, 1.6), unit=tall)}


GROUND = 0.6
RISE = 26 * big_parts.RISER
CEILING = big_building.CEILING
HALL_TOP = GROUND + RISE + CEILING                          # the ceiling of the second storey: the beam on the columns

PILASTER_W, PILASTER_D = 0.5, 0.07
FACE = 0.15                                                 # from a wall's centre line to its face


def pilasters():
    """The theatre wing's three sides, evenly spaced, clear of the two doors and their wells; the back ones run over the corners."""
    end = DEPTH + FACE
    sides = [(u - PILASTER_W / 2, u + PILASTER_W / 2) for u in (23.15, 26.6, 30.05)] + [(end - PILASTER_W, end)]
    back = [(u - PILASTER_W / 2, u + PILASTER_W / 2) for u in (20.5, 24.0, 27.5)]
    back += [(WING[0] - FACE - PILASTER_D, WING[0] - FACE + PILASTER_W), (WING[1] + FACE - PILASTER_W, WING[1] + FACE + PILASTER_D)]
    return {("y", WING[0]): sides, ("y", WING[1]): sides, "back": back}


PLAN = {
    "size": (WIDTH, DEPTH),
    K_GROUND: GROUND,
    "risers": 13,
    "share": True,
    "storeys": [K_GROUND, "upper", "top"],
    "floors": {K_GROUND: ground(), "upper": upper_hall(), "top": top()},
    "stairs": [
        {"name": "StairW", "hall": (0.0, 3.6, BACK_START, BLOCK_DEPTH), "climb": "+y", "first": 15.4, K_WIDTH: 1.45, "roof": False},
        {"name": "StairE", "hall": (44.4, WIDTH, BACK_START, BLOCK_DEPTH), "climb": "+y", "first": 15.4, K_WIDTH: 1.45, "roof": False},
    ],
    "lifts": [{"tag": "A", "shaft": (35.0, 37.6, BACK_START, 14.4), "door": 36.3, "side": "-y", "car": "passenger"}],
    "theatre": {"rect": (*WING, BLOCK_DEPTH, DEPTH), "rows": 10, "row": 0.95, "step": 0.12, "first": 21.35, "aisle": 1.2,
                "ramp": (21.25, 30.85), "exit_y": EXIT_Y},
    "open": (THEATRE, VOID, GODS),
    "porch": {"x": (18.5, 29.5), "out": 2.41, "ramp": 11.3, "ramp_wide": 1.6, "treads": 0.32},
    "portico": {"columns": COLUMNS, "y": -1.85, "radius": 0.3, "beam": (HALL_TOP, HALL_TOP + 0.71), "apex": HALL_TOP + 2.16,
                "span": (18.85, 29.15)},
    # the gallery's edge over the entrance hall
    "guards": {1: [((19.1, 6.84), (28.9, 6.84))]},
    # through the floor's depth: the walls of the entrance hall under the second storey, and the theatre's back wall
    "liners": {1: [("y", 19.0, (0.15, 6.8), 1, HALL), ("y", 29.0, (0.15, 6.8), -1, HALL),
                   ("x", BLOCK_DEPTH, (WING[0] + 0.15, WING[1] - 0.15), 1, THEATRE)]},
    # "top": the level whose floor is the wing's flat roof
    "pilasters": {"sides": pilasters(), "depth": PILASTER_D, "top": 2, "cornice": 0.14},
    "niches": {side: [(k, BLIND, 1.2, *((TOP_SILL, TOP_H) if k == 2 else (SILL, WINDOW_H))) for k in range(3)] for side in ("west", "east")},
    "hatch": {"level": 2, "at": (36.3, BLOCK_DEPTH - 0.15)},
    "roof": {"units": [], "scuppers": [], "door": None},
    "decks": {2: {"units": [(21.0, 30.0), (27.0, 30.0)]}},
}

FLOORS = {
    CORRIDOR: "siding_grey", STAIR: "siding_grey", LIFT: CONCRETE, TOILET: OFFICE_GREY, HALL: "tan", GALLERY: "tan", SEMINAR: LAMINATE,
    OFFICE: "wood_dark", FOYER: "tan", THEATRE: "wood_dark", VOID: CONCRETE, GODS: CONCRETE, LOUNGE: "fabric_blue", PROJECTION: "siding_grey", LAB: OFFICE_GREY,
    PREP: OFFICE_GREY, MEETING: "fabric_blue", UTILITY: CONCRETE,
}

STYLE = {
    "colours": {
        "wall": "stucco", "joint": "wood_grey", "trim": "paint_white", "frame": "metal_dark", "roof": "shingle", "ridge": "metal_dark",
        "ceiling": "enamel_white", "plinth": "fur_grey", "glass": "clear_glass", "door": "wood_light", "steel_door": OFFICE_GREY,
        "exit_door": "book_blue", "hardware": "metal_galv", "lamp": "enamel_white", "sign": "glow_red", STAIR: CONCRETE, "rail": "metal_dark",
        "unit": "metal_galv", "car": "metal_galv", "row": "fabric_brown", "riser": "wood_dark", "nosing": "tan_b", "aisle": "fabric_red",
        "stage": "wood_dark",
    },
    "floor": FLOORS,
    "inside": dict.fromkeys(FLOORS, "linen") | {LIFT: CONCRETE, THEATRE: "wallpaper", GODS: "wallpaper"},
    "dado": {CORRIDOR: "tile_green", HALL: "tile_green", FOYER: "tile_green", TOILET: "tile_blue", PREP: "tile_blue"},
    "dado_height": 1.2,
    "wall_top": "linen",
    "plinth": {K_HEIGHT: 0.95, "proud": 0.04},
    "door_canopy": {"over": 0.3, "reach": 0.9, K_HEIGHT: (2.45, 2.57)},
    "lights": {CORRIDOR: (8, 1), SEMINAR: (2, 2), HALL: (2, 2), GALLERY: (3, 1), VOID: (2, 3), GODS: (2, 3), OFFICE: (1, 2), FOYER: (3, 2),
               LOUNGE: (3, 1), PROJECTION: (1, 1), LAB: (3, 2), PREP: (1, 2), MEETING: (2, 2), TOILET: (1, 2), UTILITY: (1, 1)},
    "window": {"type": "grid", "frame": 0.06, "light": 0.8, "transom": 0.68, "transom_over": 1.0, "transom_wider": 0.5, "depth": 0.14,
               "sill": True, "surround": True},
    "stair_window": {K_WIDTH: WIDE, K_HEIGHT: 1.0, "stone": True},
    "entrance": {"type": "classical", "opening": big_portico.ENTRANCE_OPENING, K_HEIGHT: 2.75, "landing": 4.0},
    "skin": {"courses": (GROUND + RISE - 0.3, 0.43)},
    "strings": {"levels": [1], "cornice": True},
    "cupola": {"base": 1.9, "stage": 1.5},
    "hip": {"over": 0.45, "rise": 4.2, "eave": 0.16},
    "roof": {"type": "parapet", K_HEIGHT: 0.8, "cap_out": 0.08},
}


def build():
    return big_building.Building(NAME, PLAN, STYLE)


if __name__ == "__main__":
    obj, coll = build().finish()
    common.export_fbx(coll, f"Assets/Art/Global/Buildings/UniversityHall/{NAME}.fbx")
    props_lib.write_interactions()
    print("university hall done")
