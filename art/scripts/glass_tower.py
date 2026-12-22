"""GB_Skyscraper_01: a glass office tower you can walk through: a curtain wall with proud mullions, a core of two stairs and six lifts, a lobby two
storeys high, offices and open floors, a restaurant with a roofed terrace, a plant storey behind louvres and a slanted crown
(docs/assets/briefs/large-buildings.md, "Glass tower: the floor plan").

Only the PLAN and the STYLE; the building is made by big_building.py, big_curtain.py and big_doors.py. The number of storeys is a number:
plan(12) is the same tower with twelve. Run through tools/build_site_assets.py, group "big_tower".
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

NAME = "GB_Skyscraper_01"
STOREYS = 24
WIDTH = DEPTH = 33.0
BAY = 1.5
GROUND = 0.15
CORE0, CORE1 = 9.0, 24.0                                     # the core's outer walls, both ways
STAIR_W, STAIR_E = 12.4, 20.6                                # the stairs' inner walls
LOBBY_W, LOBBY_E = 14.9, 18.1                                # the lift lobby and the passage behind it
STAIR_BACK, TOILETS_END = 15.9, 20.4
CUPBOARD_W, CUPBOARD_E = 12.0, 21.0
SHAFTS = (CORE0, 11.3, 13.6, STAIR_BACK)                     # three lifts a side, their walls
LIFT_DOORS = (10.15, 12.45, 14.75)
SCREEN = 3.0                                                 # the glass behind the terrace

# kinds of room
CORRIDOR, STAIR, LIFT, TOILET, LOBBY, SHOP, OFFICE, OPEN, MEETING, KITCHEN, UTILITY = (
    "corridor", "stair", "lift", "toilet", "lobby", "shop", "office", "open", "meeting", "kitchen", "utility")
GALLERY, VOID, LOUNGE, FITNESS, RESTAURANT, DINING, TERRACE, PLANT, MACHINE = (
    "gallery", "void", "lounge", "fitness", "restaurant", "dining", "terrace", "plant", "machine")
DOOR, DOUBLE, WINDOW, SOLID, GLASS = "door", "double", "window", "solid", "glass"
FRONT, BACK, WEST, EAST = "front", "back", "west", "east"


def door(u, way, hinge=-1, leaf="room"):
    return (DOOR, leaf, u, way, hinge, 0)


def double(u, way, leaf="room", sign=0):
    return (DOUBLE, leaf, u, way, sign)


def window(u, width=1.8, sill=1.4, height=1.0):
    """A high window in the stone at the foot."""
    return (WINDOW, u, width, sill, height)


def walls_along_y(places, y0, y1, openings=()):
    return [("y", x, y0, y1, list(openings)) for x in places]


def walls_along_x(places, x0, x1):
    return [("x", y, x0, x1, []) for y in places]


def rest(name, kind, rects):
    """A room of several rectangles: the first has the slot."""
    return [(name if not n else name + "+", kind, *rect) for n, rect in enumerate(rects)]


# ----- the core, the same on every storey -----------------------------------------------------------------------------
def core_rooms(lifts=True):
    cars = [(f"Lift{tag}{{n}}", LIFT, x0, x1, SHAFTS[i], SHAFTS[i + 1])
            for tags, x0, x1 in (("ABC", STAIR_W, LOBBY_W), ("DEF", LOBBY_E, STAIR_E)) for i, tag in enumerate(tags)]
    machines = [(f"Machine{side}{{n}}", MACHINE, x0, x1, CORE0, STAIR_BACK) for side, x0, x1 in (("W", STAIR_W, LOBBY_W), ("E", LOBBY_E, STAIR_E))]
    return [
        ("StairW_{n}", STAIR, CORE0, STAIR_W, CORE0, STAIR_BACK),
        ("StairE_{n}", STAIR, STAIR_E, CORE1, CORE0, STAIR_BACK),
        *(cars if lifts else machines),
        ("LiftLobby{n}", CORRIDOR, LOBBY_W, LOBBY_E, CORE0, STAIR_BACK),
        ("Passage{n}", CORRIDOR, LOBBY_W, LOBBY_E, STAIR_BACK, CORE1),
        ("Men{n}", TOILET, CORE0, LOBBY_W, STAIR_BACK, TOILETS_END),
        ("Women{n}", TOILET, LOBBY_E, CORE1, STAIR_BACK, TOILETS_END),
        ("Electrical{n}", UTILITY, CORE0, CUPBOARD_W, TOILETS_END, CORE1),
        ("Cleaner{n}", UTILITY, CUPBOARD_W, LOBBY_W, TOILETS_END, CORE1),
        ("Store{n}", UTILITY, LOBBY_E, CUPBOARD_E, TOILETS_END, CORE1),
        ("Network{n}", UTILITY, CUPBOARD_E, CORE1, TOILETS_END, CORE1),
    ]


def core_walls(lifts=True):
    """The walls round the core and in it. With `lifts` False the shafts are machine rooms with a door each."""
    if lifts:
        west = [("lift", y, tag) for y, tag in zip(LIFT_DOORS, "ABC")]
        east = [("lift", y, tag) for y, tag in zip(LIFT_DOORS, "DEF")]
        shafts = [("x", y, x0, x1, []) for y in SHAFTS[1:-1] for x0, x1 in ((STAIR_W, LOBBY_W), (LOBBY_E, STAIR_E))]
    else:
        west, east, shafts = [door(LIFT_DOORS[1], -1, leaf=SOLID)], [door(LIFT_DOORS[1], 1, leaf=SOLID)], []
    return [
        ("x", CORE0, CORE0, LOBBY_W, [door(10.7, 1, -1, "stair")]),
        ("x", CORE0, LOBBY_E, CORE1, []),
        ("x", CORE1, CORE0, LOBBY_W, [door(10.5, -1, leaf=SOLID)]),
        ("x", CORE1, LOBBY_E, CORE1, [door(22.5, -1, leaf=SOLID)]),
        *[("x", y, x0, x1, []) for y in (STAIR_BACK, TOILETS_END) for x0, x1 in ((CORE0, LOBBY_W), (LOBBY_E, CORE1))],
        ("y", CORE0, CORE0, CORE1, []),
        ("y", CORE1, CORE0, CORE1, [door(15.15, -1, 1, "stair")]),
        ("y", STAIR_W, CORE0, STAIR_BACK, []),
        ("y", STAIR_E, CORE0, STAIR_BACK, []),
        ("y", LOBBY_W, CORE0, CORE1, [*west, door(18.1, -1, leaf=SOLID), door(22.2, -1, leaf=SOLID)]),
        ("y", LOBBY_E, CORE0, CORE1, [*east, door(18.1, 1, leaf=SOLID), door(22.2, 1, leaf=SOLID)]),
        ("y", CUPBOARD_W, TOILETS_END, CORE1, []),
        ("y", CUPBOARD_E, TOILETS_END, CORE1, []),
        *shafts,
    ]


def joined(walls):
    """Walls that carry straight on into each other as one wall (two that only meet at a corner would both run into it and flicker), except where a
    wall the other way goes through: two that cross would share the square where they do."""
    def merged(axis, through):
        out = []
        for _, line, a, b, openings in sorted((w for w in walls if w[0] == axis), key=lambda w: w[:3]):
            crossed = any(at_line == a and low < line < high for _, at_line, low, high, _ in through)
            if out and out[-1][1] == line and a <= out[-1][3] + 1e-6 and not crossed:
                out[-1] = (axis, line, out[-1][2], max(b, out[-1][3]), [*out[-1][4], *openings])
            else:
                out.append((axis, line, a, b, list(openings)))
        return out

    along_y = merged("y", [])
    return [*merged("x", along_y), *along_y]


def floor(rooms, walls, lifts=True, outer=None, **more):
    return {"rooms": [*rooms, *core_rooms(lifts)], "walls": joined([*walls, *core_walls(lifts)]),
            "outer": outer or {}, **more}


# ----- storey 1: the lobby and what serves the building --------------------------------------------------------------------
def ground():
    rooms = [
        ("Lobby", LOBBY, 0.0, WIDTH, 0.0, CORE0),
        ("Shop", SHOP, 0.0, CORE0, CORE0, 18.0),
        ("PostRoom", UTILITY, 0.0, CORE0, 18.0, CORE1),
        ("EastCorridor", CORRIDOR, CORE1, 27.0, CORE0, CORE1),
        ("Security", OFFICE, 27.0, WIDTH, CORE0, 16.5),
        ("BuildingOffice", OFFICE, 27.0, WIDTH, 16.5, CORE1),
        ("BackCorridor", CORRIDOR, 0.0, WIDTH, CORE1, 27.0),
        ("Waste", UTILITY, 0.0, 9.0, 27.0, DEPTH),
        ("LoadingDock", UTILITY, 9.0, 24.0, 27.0, DEPTH),
        ("Bicycles", UTILITY, 24.0, WIDTH, 27.0, DEPTH),
    ]
    walls = [
        ("x", CORE0, 0.0, CORE0, [double(4.5, -1, GLASS)]),
        ("x", CORE0, 27.0, WIDTH, []),
        ("x", 18.0, 0.0, CORE0, []),
        ("x", CORE1, 0.0, CORE0, [door(4.5, -1, leaf=SOLID)]),
        ("x", CORE1, 27.0, WIDTH, []),
        ("x", 16.5, 27.0, WIDTH, []),
        ("y", 27.0, CORE0, CORE1, [door(12.75, 1), door(20.25, 1)]),
        ("x", 27.0, 0.0, WIDTH, [door(4.5, 1, leaf=SOLID), double(16.5, 1, "stair"), door(28.5, 1, leaf=SOLID)]),
        *walls_along_y((9.0, 24.0), 27.0, DEPTH),
    ]
    outer = {
        FRONT: [double(13.5, -1, GLASS), ("revolving", 16.5, 3.0, 2.5), double(19.5, -1, GLASS)],
        WEST: [door(13.5, -1, -1, GLASS), window(21.0), double(25.5, -1, "exit", 1), window(30.0)],
        EAST: [window(20.25), double(25.5, 1, "exit", -1), window(30.0)],
        BACK: [window(4.5), ("roller", 16.5, 3.6, 2.5), double(28.5, 1, "exit", 0)],
    }
    return floor(rooms, walls, outer=outer, stone={WEST: (18.0, DEPTH), EAST: (16.5, DEPTH), BACK: (0.0, WIDTH)})


# ----- storey 2: the gallery over the lobby -------------------------------------------------------------------------------------
def mezzanine():
    rooms = [
        ("LobbyVoid+", VOID, 0.0, WIDTH, 0.0, 6.0),
        ("Gallery", GALLERY, 0.0, WIDTH, 6.0, CORE0),
        ("ConferenceA", MEETING, 0.0, CORE0, CORE0, 16.5),
        ("ConferenceB", MEETING, 0.0, CORE0, 16.5, CORE1),
        ("BackCorridor{n}", CORRIDOR, 0.0, CORE1, CORE1, 27.0),
        ("Lounge", LOUNGE, CORE1, WIDTH, CORE0, 27.0),
        ("Fitness", FITNESS, 0.0, 16.5, 27.0, DEPTH),
        ("Training", MEETING, 16.5, WIDTH, 27.0, DEPTH),
    ]
    walls = [
        ("x", CORE0, 0.0, CORE0, [door(4.5, 1)]),
        ("x", 16.5, 0.0, CORE0, []),
        ("x", CORE1, 0.0, CORE0, [door(4.5, -1)]),
        ("x", 27.0, 0.0, WIDTH, [double(4.5, 1, GLASS), double(28.5, 1, GLASS)]),
        ("y", 16.5, 27.0, DEPTH, []),
    ]
    return floor(rooms, walls, stone_band={WEST: (18.0, DEPTH), EAST: (16.5, DEPTH), BACK: (0.0, WIDTH)},
                 clear_band={FRONT: (0.0, WIDTH), WEST: (0.0, 6.0), EAST: (0.0, 6.0)})


# ----- the two office storeys that alternate ----------------------------------------------------------------------------------------
def offices():
    """Cellular offices down the west side, a meeting room at each end of the east side and one open floor round the core."""
    splits = [4.5 + 3.0 * i for i in range(9)]                 # eight offices
    rooms = [
        ("CopyRoom{n}", UTILITY, 0.0, 4.5, 0.0, 4.5),
        *[(f"Office{{n}}_{i + 1}", OFFICE, 0.0, 4.5, splits[i], splits[i + 1]) for i in range(8)],
        ("Kitchenette{n}", KITCHEN, 0.0, 4.5, 28.5, DEPTH),
        ("MeetingA{n}", MEETING, 27.0, WIDTH, 0.0, 4.5),
        ("MeetingB{n}", MEETING, 27.0, WIDTH, 28.5, DEPTH),
        *rest("OpenFloor{n}", OPEN, ((4.5, 27.0, 0.0, CORE0), (4.5, CORE0, CORE0, DEPTH), (CORE1, WIDTH, CORE0, 28.5),
                                     (27.0, WIDTH, 4.5, CORE0), (CORE1, 27.0, 28.5, DEPTH), (CORE0, CORE1, CORE1, DEPTH))),
    ]
    doors = [door(2.25, -1, leaf=SOLID), *[door((splits[i] + splits[i + 1]) / 2, -1) for i in range(8)], door(30.75, -1, leaf=SOLID)]
    walls = [
        ("y", 4.5, 0.0, DEPTH, doors),
        *walls_along_x(splits, 0.0, 4.5),
        *walls_along_x((4.5, 28.5), 27.0, WIDTH),
        ("y", 27.0, 0.0, 4.5, [door(2.25, 1)]),
        ("y", 27.0, 28.5, DEPTH, [door(30.75, 1)]),
    ]
    return floor(rooms, walls)


def open_plan():
    """A meeting room six metres square in each corner; the rest is open."""
    corners = [(0.0, 6.0, 0.0, 6.0), (27.0, WIDTH, 0.0, 6.0), (0.0, 6.0, 27.0, DEPTH), (27.0, WIDTH, 27.0, DEPTH)]
    rooms = [
        *[(f"Corner{{n}}_{i + 1}", MEETING, *rect) for i, rect in enumerate(corners)],
        *rest("Studio{n}", OPEN, ((6.0, 27.0, 0.0, CORE0), (0.0, 6.0, 6.0, 27.0), (6.0, CORE0, CORE0, 27.0), (CORE1, WIDTH, CORE0, 27.0),
                                  (27.0, WIDTH, 6.0, CORE0), (6.0, 27.0, 27.0, DEPTH), (CORE0, CORE1, CORE1, 27.0))),
    ]
    walls = [
        *walls_along_x((6.0, 27.0), 0.0, 6.0),
        *walls_along_x((6.0, 27.0), 27.0, WIDTH),
        ("y", 6.0, 0.0, 6.0, [door(3.0, -1)]),
        ("y", 27.0, 0.0, 6.0, [door(3.0, 1)]),
        ("y", 6.0, 27.0, DEPTH, [door(30.0, -1)]),
        ("y", 27.0, 27.0, DEPTH, [door(30.0, 1)]),
    ]
    return floor(rooms, walls)


# ----- the last two storeys ------------------------------------------------------------------------------------------------------------
def restaurant():
    rooms = [
        ("Terrace", TERRACE, 0.0, WIDTH, 0.0, SCREEN),
        *rest("Restaurant", RESTAURANT, ((0.0, CORE0, SCREEN, CORE1), (CORE0, CORE1, SCREEN, CORE0), (CORE1, WIDTH, SCREEN, CORE1))),
        ("ServicePassage", CORRIDOR, CORE0, CORE1, CORE1, 27.0),
        ("Kitchen", KITCHEN, CORE0, CORE1, 27.0, DEPTH),
        ("PrivateDiningA", DINING, 0.0, CORE0, CORE1, DEPTH),
        ("PrivateDiningB", DINING, CORE1, WIDTH, CORE1, DEPTH),
    ]
    walls = [
        ("x", CORE1, 0.0, CORE0, [double(4.5, 1)]),
        ("x", CORE1, CORE1, WIDTH, [double(28.5, 1)]),
        ("x", 27.0, CORE0, CORE1, [double(16.5, 1, "stair")]),
        *walls_along_y((CORE0, CORE1), CORE1, DEPTH),
    ]
    screen = ("x", SCREEN, 0.0, WIDTH, [double(6.0, -1, GLASS), double(27.0, -1, GLASS)])
    return floor(rooms, walls, screens=[screen], open_sides={FRONT: (0.0, WIDTH), WEST: (0.0, SCREEN), EAST: (0.0, SCREEN)})


def plant_floor():
    rooms = rest("PlantRoom", PLANT, ((0.0, WIDTH, 0.0, CORE0), (0.0, CORE0, CORE0, CORE1), (CORE1, WIDTH, CORE0, CORE1),
                                      (0.0, WIDTH, CORE1, DEPTH)))
    return floor(rooms, [], lifts=False, louvres=True)


FLOOR_PLANS = {"ground": ground(), "mezzanine": mezzanine(), "offices": offices(), "open": open_plan(), "restaurant": restaurant(),
               "plant": plant_floor()}


def storey_list(storeys):
    """Lobby and gallery, offices and open floors in turn, the restaurant and the plant."""
    middle = ["offices" if i % 2 == 0 else "open" for i in range(2, storeys - 2)]
    return ["ground", "mezzanine", *middle, "restaurant", "plant"]


def plan(storeys=STOREYS):
    top = storeys - 2                                     # the restaurant, the last storey the lifts serve
    edge = 0.19
    return {
        "size": (WIDTH, DEPTH),
        "ground": GROUND,
        "share": True,
        "share_floors": True,
        "storeys": storey_list(storeys),
        "floors": FLOOR_PLANS,
        "open": (VOID,),
        "stairs": [
            {"name": "StairW", "hall": (CORE0, STAIR_W, CORE0, STAIR_BACK), "climb": "+y", "first": 10.75, "width": 1.4, "roof": True},
            {"name": "StairE", "hall": (STAIR_E, CORE1, CORE0, STAIR_BACK), "climb": "-y", "first": 14.15, "width": 1.4, "roof": False},
        ],
        "lifts": [{"tag": tag, "shaft": (x0, x1, SHAFTS[i], SHAFTS[i + 1]), "door": LIFT_DOORS[i], "side": side, "car": "passenger", "top": top}
                  for tags, x0, x1, side in (("ABC", STAIR_W, LOBBY_W, "+x"), ("DEF", LOBBY_E, STAIR_E, "-x")) for i, tag in enumerate(tags)],
        "glass_guards": {
            1: [((0.15, 6.0), (WIDTH - 0.15, 6.0))],
            top: [((edge, edge), (WIDTH - edge, edge)), ((edge, edge), (edge, SCREEN - 0.05)),
                  ((WIDTH - edge, edge), (WIDTH - edge, SCREEN - 0.05))],
        },
        "roof": {"units": [], "scuppers": [], "door": ("exit", 10.7, -1), "house": 2.6, "slot": (16.5, 17.0)},
    }


PLAN = plan()

FLOORS = {
    CORRIDOR: "siding_grey", STAIR: "siding_grey", LIFT: "concrete", TOILET: "office_grey", LOBBY: "tan", SHOP: "tan", OFFICE: "fabric_blue",
    OPEN: "fabric_grey", MEETING: "fabric_blue", KITCHEN: "office_grey", UTILITY: "concrete", GALLERY: "tan", VOID: "concrete",
    LOUNGE: "wood_dark", FITNESS: "siding_blue", RESTAURANT: "wood_dark", DINING: "wood_dark", TERRACE: "concrete", PLANT: "concrete",
    MACHINE: "concrete",
}

STYLE = {
    "colours": {
        "wall": "stucco", "column": "paint_white", "trim": "paint_white", "frame": "metal_dark", "spandrel": "curtain_dark", "glass": "clear_tint",
        "roof": "shingle", "ceiling": "enamel_white", "plinth": "concrete", "door": "wood_light", "steel_door": "office_grey",
        "exit_door": "book_blue", "hardware": "metal_galv", "lamp": "enamel_white", "sign": "glow_red", "stair": "concrete", "rail": "metal_dark",
        "stair_guard": "siding_grey", "unit": "metal_galv", "car": "metal_galv",
    },
    "floor": FLOORS,
    "inside": dict.fromkeys(FLOORS, "linen") | {LIFT: "concrete", PLANT: "office_grey", MACHINE: "office_grey"},
    "dado": {TOILET: "tile_blue", KITCHEN: "tile_blue"},
    "dado_height": 1.2,
    "wall_top": "linen",
    "stair_guard": "solid",
    "plinth": {"height": 0.0, "proud": 0.0},
    "door_canopy": {"over": 0.3, "reach": 0.9, "height": (2.45, 2.57)},
    "lights": {CORRIDOR: (1, 2), LOBBY: (6, 2), SHOP: (2, 2), OFFICE: (1, 1), OPEN: (2, 1), MEETING: (1, 1), KITCHEN: (1, 1),
               UTILITY: (1, 1), GALLERY: (6, 1), TOILET: (1, 1), LOUNGE: (1, 3), FITNESS: (3, 1), RESTAURANT: (2, 2), DINING: (2, 1),
               TERRACE: (4, 1), PLANT: (2, 1)},
    "window": {"type": "grid", "frame": 0.06, "light": 1.2, "transom": 0.68, "transom_over": 1.0, "transom_wider": 100.0, "depth": 0.1,
               "sill": False},
    "curtain": {"bay": BAY, "column": 0.5, "columns": (CORE0, CORE1), "crown": (2.0, 8.0), "paving": 3.2, "posts": (4.5, 10.5, 16.5, 22.5, 28.5),
                "canopy": (16.5, 11.0, 2.6, 2.9),
                "dock": ((13.5, 19.5), 5.2, 5.02)},                     # the stone over the roller door: whole bays, its top, its slot's top
    "roof": {"type": "none", "height": 0.0, "cap_out": 0.06},
}


def build(storeys=STOREYS):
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
    import big_curtain
    import big_doors

    for module in (common, props_lib, shapes, big_parts, big_facade, big_outline, big_stairs, big_lifts, big_theatre, big_portico, big_building,
                   big_curtain, big_doors):
        importlib.reload(module)
    big_parts.ROOFS["none"] = lambda *args: None            # the crown stands where a parapet would
    return big_doors.TowerBuilding(NAME, PLAN if storeys == STOREYS else plan(storeys), STYLE)


if __name__ == "__main__":
    obj, coll = build().finish()
    import common
    import props_lib
    common.export_fbx(coll, f"Assets/Art/Global/Buildings/Skyscraper/{NAME}.fbx")
    props_lib.write_interactions()
    print("glass tower done")
