"""GB_Hospital_01: a community hospital you can walk through: four storeys round a service core, two corridors, an emergency wing of one storey and a
helipad on the roof (docs/assets/briefs/large-buildings.md, "Community hospital: the floor plan").

The plan and the style of big_building.py. Run through tools/build_site_assets.py, group "big_hospital".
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
import big_building

for _m in (common, props_lib, shapes, big_parts, big_facade, big_outline, big_stairs, big_lifts, big_building):
    importlib.reload(_m)

SIDING_GREY = "siding_grey"
CONCRETE = "concrete"
OFFICE_GREY = "office_grey"
WOOD_LIGHT = "wood_light"
SIDING_BLUE = "siding_blue"
METAL_GALV = "metal_galv"
TILE_BLUE = "tile_blue"
K_HEIGHT = "height"
K_WIDTH = "width"
K_SHAFT = "shaft"
SOLID = "solid"
K_STAIR = "stair"
K_GROUND = "ground"
K_WARDS = "wards"
K_GLASS = "glass"
NAME = "GB_Hospital_01"
WIDTH, DEPTH, BLOCK = 78.0, 21.0, 60.0          # with the emergency wing; the main block of the upper storeys
MODULE = BLOCK / 14
FRONT, CORE, CORE_END, BACK = 5.6, 8.25, 12.75, 15.4          # the walls along x, front to back
FRONT_MID, BACK_MID = (FRONT + CORE) / 2, (CORE_END + BACK) / 2          # the corridors' middles
CORE_MID = (CORE + CORE_END) / 2
BATH_W, BATH_D = 1.8, 2.2
OUTER = big_building.OUTER
STAIR_FIRST = 5.5                                # the first riser, from the outside wall the stair climbs towards
ENTRY_AT = 6 * MODULE                            # the main doors' middle
BAY, POST = 4.2, 0.36                            # the glass front: four bays between posts, the upper partitions landing behind the posts

# kinds of room
CORRIDOR, CROSS, STAIR, LIFT, TOILET, LOBBY, CAFE, SHOP, OFFICE, WAITING, PHARMACY = (
    "corridor", "cross", K_STAIR, "lift", "toilet", "lobby", "cafe", "shop", "office", "waiting", "pharmacy")
STATION, CLINIC, UTILITY, STAFF, KITCHEN, LAB, XRAY, CONTROL, EXAM, STORE = (
    "station", "clinic", "utility", "staff", "kitchen", "lab", "xray", "control", "exam", "store")
THEATRE, SCRUB, WARD, ENTRY, DAY = "theatre", "scrub", "patient", "entry", "day"
DOOR, DOUBLE, UNEVEN, WINDOW, GLAZED, OPEN, SLIDING = "door", "double", "uneven", "window", "glazed", "open", "sliding"

SILL, WINDOW_H = 0.9, 1.7
WALL_WINDOW = 3.6


def module(i):
    """Where module i (1 to 14) of the front and back rooms begins and ends."""
    return (i - 1) * MODULE, i * MODULE


def span(first, last):
    return module(first)[0], module(last)[1]


def middle(first, last=None):
    return sum(span(first, last or first)) / 2


def window(u, width=WALL_WINDOW, sill=SILL, height=WINDOW_H):
    return (WINDOW, u, width, sill, height)


def door(u, way, hinge=-1, leaf="room"):
    return (DOOR, leaf, u, way, hinge, 0)


def double(u, way, leaf="room", sign=0):
    return (DOUBLE, leaf, u, way, sign)


def wide(u, way, hinge=-1):
    return (UNEVEN, "room", u, way, hinge, 0)


def glazed(u, width, way, sill=1.0, height=1.2):
    return (GLAZED, u, width, sill, height, way)


def opening(u, width):
    return (OPEN, u, width, 2.4)


def front_bays():
    """The four windows of the glass front's upper storey, one to a lobby module, between the posts of the entrance below."""
    return [window(ENTRY_AT + i * BAY, BAY - POST, 0.05, 2.85) for i in (-1.5, -0.5, 0.5, 1.5)]


def walls_across(places, y0, y1):
    return [("y", x, y0, y1, []) for x in places]


# ----- the core, the same on every storey -----------------------------------------------------------------------------
def core_rooms(east_end):
    return [
        ("StairW_{n}", STAIR, 0.0, 7.6, CORE, CORE_END),
        ("CrossW{n}", CROSS, 7.6, 10.25, CORE, CORE_END),
        ("Station{n}", STATION, 10.25, 16.25, CORE, CORE_END),
        ("Medicine{n}", CLINIC, 16.25, 19.25, CORE, CORE_END),
        ("CleanUtility{n}", UTILITY, 19.25, 22.25, CORE, CORE_END),
        ("LiftA", LIFT, 22.25, 24.85, CORE, 10.65),
        ("LiftB", LIFT, 24.85, 27.45, CORE, 10.65),
        ("Electrical{n}", UTILITY, 22.25, 27.45, 10.65, CORE_END),
        ("LiftC", LIFT, 27.45, 29.95, CORE, CORE_END),
        ("LiftD", LIFT, 29.95, 32.45, CORE, CORE_END),
        ("ToiletA{n}", TOILET, 32.45, 35.65, CORE, CORE_END),
        ("ToiletB{n}", TOILET, 35.65, 38.85, CORE, CORE_END),
        ("Cleaner{n}", UTILITY, 38.85, 41.25, CORE, CORE_END),
        ("SoiledUtility{n}", UTILITY, 41.25, 44.25, CORE, CORE_END),
        ("StaffRoom{n}", STAFF, 44.25, 49.75, CORE, CORE_END),
        ("CrossE{n}", CROSS, 49.75, east_end, CORE, CORE_END),
        ("StairE_{n}", STAIR, east_end, BLOCK, CORE, CORE_END),
    ]


def core_walls(front_extra, back_extra, east):
    """front_extra and back_extra: the openings of the wing, which the core's two long walls run on into."""
    front = [opening(13.25, 5.4), door(17.75, 1), ("lift", 23.55, "A"), ("lift", 26.15, "B"), door(34.05, 1, leaf=SOLID),
             door(37.25, 1, 1, leaf=SOLID), door(47.0, 1)]
    back = [door(20.75, -1), door(23.5, -1, leaf=SOLID), ("lift", 28.7, "C"), ("lift", 31.2, "D"), door(40.05, -1, leaf=SOLID),
            door(42.75, -1, 1, leaf=SOLID)]
    return [
        ("x", CORE, 0.0, 7.6, []),
        ("x", CORE_END, 0.0, 7.6, []),
        ("x", CORE, 10.25, 49.75, front),
        ("x", CORE_END, 10.25, 49.75, back),
        ("x", CORE, 52.4, east, front_extra),
        ("x", CORE_END, 52.4, east, back_extra),
        ("x", 10.65, 22.25, 27.45, []),
        ("y", 7.6, CORE, CORE_END, [double(CORE_MID, -1, K_STAIR, 1)]),
        ("y", 52.4, CORE, CORE_END, [double(CORE_MID, 1, K_STAIR, -1)]),
        *walls_across((10.25, 16.25, 19.25, 22.25, 27.45, 29.95, 32.45, 35.65, 38.85, 41.25, 44.25, 49.75), CORE, CORE_END),
        ("y", 24.85, CORE, 10.65, []),
    ]


def ends(storey_openings):
    """The west wall, and the east wall of the block: the corridors' ends and the glazed stair end."""
    return [window(2.8, 2.4), window(CORE_MID, 3.6, 0.2, 2.6), window(18.2, 2.4), *storey_openings]


# ----- storey 1 --------------------------------------------------------------------------------------------------------
def ground():
    bays = [60.0, 63.6, 67.2, 70.8, 74.4, WIDTH]
    rooms = [
        ("Cafe", CAFE, *span(1, 3), 0.0, FRONT),
        ("Shop", SHOP, *module(4), 0.0, FRONT),
        ("Lobby", LOBBY, *span(5, 8), 0.0, FRONT),
        ("Registration", OFFICE, *module(9), 0.0, FRONT),
        ("Waiting", WAITING, *span(10, 11), 0.0, FRONT),
        ("Pharmacy", PHARMACY, *span(12, 13), 0.0, FRONT),
        ("Office", OFFICE, *module(14), 0.0, FRONT),
        ("Triage", EXAM, BLOCK, 64.5, 0.0, FRONT),
        ("WalkInWaiting", WAITING, 64.5, 73.5, 0.0, FRONT),
        ("WingRegistration", OFFICE, 73.5, WIDTH, 0.0, FRONT),
        ("Corridor{n}", CORRIDOR, 0.0, WIDTH, FRONT, CORE),
        *core_rooms(52.4),
        ("Resuscitation", THEATRE, BLOCK, 66.0, CORE, CORE_END),
        ("WingStation", STATION, 66.0, 72.0, CORE, CORE_END),
        ("ExamW1", EXAM, 72.0, 75.0, CORE, CORE_END),
        ("ExamW2", EXAM, 75.0, WIDTH, CORE, CORE_END),
        ("CorridorB{n}", CORRIDOR, 0.0, 75.0, CORE_END, BACK),
        ("AmbulanceVestibule", CROSS, 75.0, WIDTH, CORE_END, BACK),
        ("Kitchen", KITCHEN, *span(1, 2), BACK, DEPTH),
        ("Laboratory", LAB, *span(3, 5), BACK, DEPTH),
        ("XRayA", XRAY, span(6, 7)[0], 24.97, BACK, DEPTH),
        ("XRayControl", CONTROL, 24.97, 26.46, BACK, DEPTH),
        ("XRayB", XRAY, 26.46, span(6, 7)[1], BACK, DEPTH),
        ("CT", XRAY, *span(8, 9), BACK, DEPTH),
        ("ScanWaiting", WAITING, *module(10), BACK, DEPTH),
        ("Exam1", EXAM, *module(11), BACK, DEPTH),
        ("Exam2", EXAM, *module(12), BACK, DEPTH),
        ("Store", STORE, *span(13, 14), BACK, DEPTH),
        *[(f"ExamBay{i + 1}", EXAM, a, b, BACK, DEPTH) for i, (a, b) in enumerate(zip(bays, bays[1:]))],
    ]
    lobby_west, lobby_east = span(5, 8)
    walls = [
        ("x", FRONT, 0.0, lobby_west, [double(10.7, -1), door(13.8, -1), glazed(15.9, 1.8, 1, 0.9, 1.4)]),
        ("x", FRONT, lobby_east, WIDTH, [
            glazed(35.7, 1.6, 1), door(37.5, -1, 1), opening(middle(10, 11), 4.0), glazed(49.6, 2.4, 1), door(54.3, -1, 1),
            door(middle(14), -1), wide(62.25, -1), double(69.0, -1), door(75.75, -1)]),
        *walls_across((span(1, 3)[1], lobby_west, span(10, 11)[0], span(12, 13)[0], span(12, 13)[1], BLOCK, 64.5, 73.5), 0.0, FRONT),
        ("y", lobby_east, 0.0, FRONT, [glazed(2.9, 2.4, -1)]),
        *core_walls([opening(69.0, 5.0), door(76.5, 1)], [double(63.0, -1), opening(69.0, 5.0), door(73.5, -1)], WIDTH),
        ("y", BLOCK, CORE, CORE_END, [], OUTER),                   # the block's end wall above, the stair's back wall here
        *walls_across((66.0, 72.0, 75.0), CORE, CORE_END),
        ("y", 75.0, CORE_END, BACK, [double(BACK_MID, 1, K_GLASS)]),
        ("x", BACK, 0.0, WIDTH, [
            door(6.5, 1), double(middle(3, 5), 1), wide(23.2, 1), door(25.715, 1, leaf=SOLID), wide(28.23, 1, 1), wide(middle(8, 9), 1),
            opening(middle(10), 2.8), door(middle(11), 1), door(middle(12), 1), door(middle(13, 14), 1, leaf=SOLID),
            *[door((a + b) / 2, 1) for a, b in zip(bays, bays[1:])]]),
        *walls_across((span(1, 2)[1], span(3, 5)[1], span(6, 7)[1], span(8, 9)[1], module(10)[1], module(11)[1], module(12)[1], BLOCK, 63.6,
                       67.2, 70.8, 74.4), BACK, DEPTH),
        ("y", 24.97, BACK, DEPTH, [glazed(18.5, 1.4, 1)]),
        ("y", 26.46, BACK, DEPTH, [glazed(18.5, 1.4, -1)]),
    ]
    front = [
        *[window(middle(i)) for i in (1, 2, 3, 4)], *[window(middle(i)) for i in (9, 10, 11, 12, 13, 14)],
        window(62.25, 3.0), window(66.0, 1.8), window(72.0, 1.8), window(75.75, 3.0),
        ("entrance", ENTRY_AT), (SLIDING, 69.0, 1.8, 1, "WaitingDoor"),
    ]
    back = [window(middle(i)) for i in (1, 2, 3, 4, 5, 10, 11, 12, 13, 14)] + [window((a + b) / 2, 2.4) for a, b in zip(bays, bays[1:])]
    west = ends([double(FRONT_MID, -1, "exit", 1), double(BACK_MID, -1, "exit", 1)])
    east = [window(2.8, 2.4), double(FRONT_MID, 1, "exit", -1), window(CORE_MID, 2.4), (SLIDING, BACK_MID, 1.8, 1, "Ambulance"), window(18.2, 2.4)]
    return {"rooms": rooms, "walls": walls, "outer": {"front": front, "back": back, "west": west, "east": east}}


# ----- storeys 2 to 4 --------------------------------------------------------------------------------------------------
def upper(rooms, walls, front, back, east_extra):
    """A storey of the main block: its own front and back rooms round the corridors and the core."""
    every = [
        *rooms,
        ("Corridor{n}", CORRIDOR, 0.0, BLOCK, FRONT, CORE),
        *core_rooms(52.4),
        ("CorridorB{n}", CORRIDOR, 0.0, BLOCK, CORE_END, BACK),
    ]
    corridor_windows = [window(FRONT_MID, 1.6), window(BACK_MID, 1.6)]
    east = [window(CORE_MID, 3.6, 0.2, 2.6), window(18.2, 2.4), *corridor_windows, *east_extra]
    return {"footprint": [(0.0, BLOCK, 0.0, DEPTH)], "rooms": every, "walls": [*walls, *core_walls([], [], BLOCK)],
            "outer": {"front": front, "back": back, "west": ends(corridor_windows), ("y", BLOCK): east}}


def surgery():
    rooms = [
        ("FamilyWaiting", WAITING, *span(1, 2), 0.0, FRONT),
        *[(f"ICU{i - 2}", WARD, *module(i), 0.0, FRONT) for i in range(3, 9)],
        ("Consulting1", EXAM, *module(9), 0.0, FRONT),
        ("Consulting2", EXAM, *module(10), 0.0, FRONT),
        ("Staff1", STAFF, *module(11), 0.0, FRONT),
        ("Staff2", STAFF, *module(12), 0.0, FRONT),
        ("WardOffice", OFFICE, *span(13, 14), 0.0, FRONT),
        ("Theatre1", THEATRE, *span(1, 2), BACK, DEPTH),
        ("Scrub1", SCRUB, *module(3), BACK, DEPTH),
        ("Theatre2", THEATRE, *span(4, 5), BACK, DEPTH),
        ("Scrub2", SCRUB, *module(6), BACK, DEPTH),
        ("Theatre3", THEATRE, *span(7, 8), BACK, DEPTH),
        ("Recovery", WARD, *span(9, 11), BACK, DEPTH),
        ("PreOp", WARD, *span(12, 13), BACK, DEPTH),
        ("SterileSupply", STORE, *module(14), BACK, DEPTH),
    ]
    icu = [o for i in range(3, 9) for o in (wide(module(i)[0] + 1.05, -1), glazed(module(i)[0] + 3.05, 1.6, 1))]
    walls = [
        ("x", FRONT, 0.0, BLOCK, [double(middle(1, 2), -1), *icu, door(middle(9), -1), door(middle(10), -1), door(middle(11), -1),
                                  door(middle(12), -1), door(middle(13, 14), -1)]),
        *walls_across([module(i)[0] for i in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)], 0.0, FRONT),
        ("x", BACK, 0.0, BLOCK, [double(middle(1, 2), 1), door(middle(3), 1), double(middle(4, 5), 1), door(middle(6), 1),
                                 double(middle(7, 8), 1), double(middle(9, 11), 1), double(middle(12, 13), 1), door(middle(14), 1, leaf=SOLID)]),
        ("y", module(3)[0], BACK, DEPTH, [door(18.0, -1)]),
        ("y", module(3)[1], BACK, DEPTH, [door(18.0, 1)]),
        ("y", module(6)[0], BACK, DEPTH, [glazed(18.5, 1.6, 1)]),
        ("y", module(6)[1], BACK, DEPTH, [door(18.0, 1)]),
        *walls_across((module(9)[0], module(12)[0], module(14)[0]), BACK, DEPTH),
    ]
    front = [*[window(middle(i)) for i in (1, 2, 3, 4, 9, 10, 11, 12, 13, 14)], *front_bays()]
    back = [window(middle(i)) for i in (9, 10, 11, 12, 13)]
    return upper(rooms, walls, front, back, [])


def patient_room(number, i, front, side):
    """Module i as a single room with its own toilet: its rooms, walls and window. side: +1 when the toilet is at the module's east end."""
    a, b = module(i)
    bath = (b - BATH_W, b) if side > 0 else (a, a + BATH_W)
    rest = (a, b - BATH_W) if side > 0 else (a + BATH_W, b)
    # y from the outside wall (the room), then the strip by the corridor that the toilet shares
    far, near, wall = ((0.0, FRONT - BATH_D), (FRONT - BATH_D, FRONT), FRONT - BATH_D) if front else (
        (BACK + BATH_D, DEPTH), (BACK, BACK + BATH_D), BACK + BATH_D)
    name = "{n}" + f"{number:02d}"
    rooms = [(name, WARD, a, b, *far), (name + "+", ENTRY, *rest, *near), ("Bath" + name, TOILET, *bath, *near)]
    edge = bath[0] if side > 0 else bath[1]
    walls = [("y", edge, *near, []), ("x", wall, *bath, [door(sum(bath) / 2, 1 if front else -1, side, SOLID)])]
    way = -1 if front else 1
    return rooms, walls, wide(sum(rest) / 2, way, -side), window(middle(i))


def patients(numbers, front, first):
    """The patient rooms on one side, numbered from `first`, the toilets of neighbours back to back."""
    rooms, walls, doors, windows = [], [], [], []
    for number, (i, side) in enumerate(numbers, first):
        room, wall, way_in, pane = patient_room(number, i, front, side)
        rooms += room
        walls += wall
        doors.append(way_in)
        windows.append(pane)
    return rooms, walls, doors, windows


def wards():
    front_rooms, front_walls, front_doors, front_windows = patients(
        [(1, 1), (2, -1), (3, 1), (4, -1), (5, 1), (6, -1), (9, 1), (10, -1), (11, 1), (12, -1), (13, 1), (14, -1)], True, 1)
    back_rooms, back_walls, back_doors, back_windows = patients(
        [(1, 1), (2, -1), (3, 1), (4, -1), (5, 1), (10, 1), (11, -1), (12, 1), (13, -1), (14, 1)], False, 13)
    rooms = [
        *front_rooms,
        ("DayRoom{n}", DAY, *span(7, 8), 0.0, FRONT),
        *back_rooms,
        ("Treatment{n}", CLINIC, *span(6, 7), BACK, DEPTH),
        ("DoctorOffice{n}", OFFICE, *module(8), BACK, DEPTH),
        ("NurseOffice{n}", OFFICE, *module(9), BACK, DEPTH),
    ]
    walls = [
        ("x", FRONT, 0.0, BLOCK, [*front_doors, double(middle(7, 8), -1)]),
        *walls_across([module(i)[1] for i in (1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13)], 0.0, FRONT),
        *front_walls,
        ("x", BACK, 0.0, BLOCK, [*back_doors, double(middle(6, 7), 1), door(middle(8), 1), door(middle(9), 1)]),
        *walls_across([module(i)[1] for i in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13)], BACK, DEPTH),
        *back_walls,
    ]
    front = [*front_windows, window(middle(7)), window(middle(8))]
    back = [*back_windows, *[window(middle(i)) for i in (6, 7, 8, 9)]]
    return upper(rooms, walls, front, back, [window(2.8, 2.4)])


PLAN = {
    "size": (WIDTH, DEPTH),
    K_GROUND: 0.15,
    "risers": 13,
    "share": True,
    "storeys": [K_GROUND, "surgery", K_WARDS, K_WARDS],
    "floors": {K_GROUND: ground(), "surgery": surgery(), K_WARDS: wards()},
    "stairs": [
        {"name": "StairW", "hall": (0.0, 7.6, CORE, CORE_END), "climb": "-x", "first": STAIR_FIRST, K_WIDTH: 1.8, "roof": False},
        {"name": "StairE", "hall": (52.4, BLOCK, CORE, CORE_END), "climb": "+x", "first": BLOCK - STAIR_FIRST, K_WIDTH: 1.8, "roof": True},
    ],
    "lifts": [
        {"tag": "A", K_SHAFT: (22.25, 24.85, CORE, 10.65), "door": 23.55, "side": "-y", "car": "passenger"},
        {"tag": "B", K_SHAFT: (24.85, 27.45, CORE, 10.65), "door": 26.15, "side": "-y", "car": "passenger"},
        {"tag": "C", K_SHAFT: (27.45, 29.95, CORE, CORE_END), "door": 28.7, "side": "+y", "car": "bed"},
        {"tag": "D", K_SHAFT: (29.95, 32.45, CORE, CORE_END), "door": 31.2, "side": "+y", "car": "bed"},
    ],
    # the hospital's sign on the block's end wall over the emergency wing
    "marks": {("y", BLOCK): [(2.8, 6.85, 2.4)]},
    # the glass front two storeys high: one dark field round the glazing of the lobby's modules, the canopy between its two halves
    "panels": {("x", 0.0): [(ENTRY_AT - 8.55, ENTRY_AT + 8.55, 2.9, 7.45),
                            (ENTRY_AT - 8.55, ENTRY_AT - 8.4, 0.15, 2.9), (ENTRY_AT + 8.4, ENTRY_AT + 8.55, 0.15, 2.9)]},
    "roof": {"units": [(44.0, 4.0), (44.0, 17.0), (49.0, 17.0)], "scuppers": [], "door": ("exit", CORE_MID, -1), "slot": (45.0, 10.5),
             "plant": (22.25, 38.85, 6.0, 15.0, 3.3, (30.55, 1.9, 1.8)), "pad": (11.0, 10.5, 6.5)},
    "decks": {1: {"units": [(65.0, 5.0), (72.0, 5.0), (69.0, 17.5)]}},
}

FLOORS = {
    CORRIDOR: SIDING_GREY, CROSS: SIDING_GREY, STAIR: SIDING_GREY, LIFT: CONCRETE, TOILET: OFFICE_GREY, LOBBY: "tan", CAFE: "tan",
    SHOP: "tan", OFFICE: WOOD_LIGHT, WAITING: "tan", PHARMACY: OFFICE_GREY, STATION: SIDING_GREY, CLINIC: SIDING_BLUE,
    UTILITY: CONCRETE, STAFF: WOOD_LIGHT, KITCHEN: OFFICE_GREY, LAB: OFFICE_GREY, XRAY: SIDING_BLUE, CONTROL: SIDING_BLUE,
    EXAM: SIDING_BLUE, STORE: CONCRETE, THEATRE: "siding_green", SCRUB: "siding_green", WARD: "laminate", ENTRY: "laminate", DAY: "tan",
}

STYLE = {
    "colours": {
        "wall": "paint_white", "joint": OFFICE_GREY, "trim": METAL_GALV, "frame": "metal_dark", "roof": "shingle", "ceiling": "enamel_white",
        "plinth": CONCRETE, K_GLASS: "clear_glass", "door": WOOD_LIGHT, "steel_door": OFFICE_GREY, "exit_door": "book_blue",
        "hardware": METAL_GALV, "lamp": "enamel_white", "sign": "glow_red", STAIR: CONCRETE, "rail": "metal_dark", "unit": METAL_GALV,
        "car": METAL_GALV, "accent": "label_red", "mark": "label_white", "mark_field": "book_blue", "pad": SIDING_GREY, "pad_side": CONCRETE,
        "pad_ring": "paint_yellow", "pad_mark": "label_white",
    },
    "floor": FLOORS,
    "inside": dict.fromkeys(FLOORS, "linen") | {LIFT: CONCRETE},
    "dado": {CORRIDOR: TILE_BLUE, CROSS: TILE_BLUE, LOBBY: TILE_BLUE, TOILET: TILE_BLUE, KITCHEN: TILE_BLUE,
             THEATRE: "tile_green", SCRUB: "tile_green"},
    "dado_height": 1.2,
    "wall_top": "linen",
    "plinth": {K_HEIGHT: 0.45, "proud": 0.04},
    "door_canopy": {"over": 0.3, "reach": 0.9, K_HEIGHT: (2.45, 2.57)},
    "lights": {CORRIDOR: (12, 1), CROSS: (1, 2), LOBBY: (4, 2), CAFE: (3, 2), SHOP: (1, 2), OFFICE: (1, 1), WAITING: (2, 1), PHARMACY: (2, 1),
               STATION: (2, 1), CLINIC: (1, 2), UTILITY: (1, 1), STAFF: (2, 1), TOILET: (1, 1), KITCHEN: (2, 1), LAB: (3, 2), XRAY: (1, 2),
               CONTROL: (1, 1), EXAM: (1, 1), STORE: (2, 1), THEATRE: (2, 2), SCRUB: (1, 2), WARD: (1, 1), DAY: (2, 1)},
    "window": {"type": "grid", "frame": 0.06, "light": 1.2, "transom": 0.68, "transom_over": 1.0, "transom_wider": 100.0, "depth": 0.02,
               "sill": False},
    "stair_window": {K_WIDTH: 3.6, K_HEIGHT: 1.2},
    "entrance": {"type": K_GLASS, "opening": 4 * BAY, K_HEIGHT: 2.75, "door": 2 * ((BAY - POST) / 3 + POST / 2), "light": 1.2,
                 "posts": (-BAY, 0.0, BAY), "post": POST, "landing": 9.0},
    # outside doorway -> (width, depth, height over the floor) of its canopy on posts
    "canopies": {"MainDoor": (10.2, 3.8, 3.0), "WaitingDoor": (5.0, 2.6, 2.7), "Ambulance": (6.0, 6.0, 3.3, "accent")},
    "skin": {"step": MODULE / 2, "ribbon": 1.0, "level": True},
    "roof": {"type": "parapet", K_HEIGHT: 0.9, "cap_out": 0.06},
}


def build():
    return big_building.Building(NAME, PLAN, STYLE)


if __name__ == "__main__":
    obj, coll = build().finish()
    common.export_fbx(coll, f"Assets/Art/Global/Buildings/Hospital/{NAME}.fbx")
    props_lib.write_interactions()
    print("hospital done")
