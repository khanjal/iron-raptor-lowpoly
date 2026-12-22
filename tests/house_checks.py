"""The walk-through houses: every room is walked to from outdoors, doors shut tight and open clear, the cut views are whole, the windows are see-through.

One row of HOUSES per house; tests/test_house_*.py run the checks, a module per house, so that the runner can run them side by side.
Positions are in Blender space (X right, Y back, Z up), metres. Standard library only."""
import functools
import importlib
import sys
from pathlib import Path

from tests import building_checks as checks
from tests import test_big_buildings as big
from tests import test_big_cut as cut
from tests import walk
from tests.glbrig import read
from tests.test_outdoor_doors import MODELS, crossing_steps, daylight, posed

sys.path.append(str(Path(__file__).resolve().parents[1] / "art" / "scripts"))     # the plan modules are plain Python

# behind: door -> the rooms nobody gets into while it alone is shut. cuts: storey node -> height of its cut above its floor.
# stair: the plan box (x, y) over the flights and their landing, and the heights of its treads.
# corners: a point in front of each eave corner's end, and which way it looks. stand: where one stands before each window under the roof.
# roof: the front slope (eave: its underside's height at the wall's inner face, `inner` in from the wall line at y = -half the depth) and the
# dormers' roofs; dormers: (x, -1 front or 1 back). Every row has every key of KEYS: NONE is what a house says for what it has not.
# porch: the posts' places, the deck's height and the beam's underside.


NONE = "none"
KEYS = ("behind", "cuts", "stair", "corners", "stand", "roof", "dormers", "firebox", "newels", "woodwork", "porch", "party")


def rooms_behind(*doors):
    """{door: its room} for doors that are the only way into the room of the same name."""
    return {door: (door.replace("Door", "Room_"),) for door in doors}


def woodwork(half_width, window, base):
    """Two places 0.05 off a west wall inside: the casing beside a window at window = (y, z) and the baseboard at base = (y, z)."""
    return [((0.15 - half_width, y, z), (-1.0, 0.0, 0.0)) for y, z in (window, base)]


# a dormer on the foursquare's hipped roof: its roof dict is as the Cape's
HIP_ROOF = {"eave": 6.754, "slope": 0.62, "inner": 0.1, "thick": 0.1, "depth": 8.8, "half": 0.8, "plate": 8.38, "pitch": 0.55, "slab": 0.1}
HOUSES = {
    "GB_House_Cape_01": {
        "behind": {"DoorBath": ("Room_Bath",), "DoorBedroom1": ("Room_Bedroom1",), "DoorBedroom2": ("Room_Bedroom2",), "DoorBath2": ("Room_Bath2",)},
        "cuts": {"Storey1": 2.6, "Storey2": 1.5},
        "stair": {"x": (-1.05, 1.05), "y": (-1.36, 1.42), "z": (0.5, 3.25)},
        "corners": [((x, way * 4.62, 3.39), (0.0, -way, 0.0)) for x in (-5.945, 5.945) for way in (-1, 1)],
        "stand": [(-3.225, -2.8, 3.24), (3.225, -2.8, 3.24), (0.6, 2.8, 3.24)],
        "roof": {"eave": 3.89, "slope": 0.9, "inner": 0.1, "thick": 0.2, "depth": 8.0, "half": 0.75, "plate": 5.59, "pitch": 0.9, "slab": 0.1},
        "dormers": [(-3.225, -1), (3.225, -1), (0.6, 1)],
        "firebox": [(-1.6, 0.0, 0.41)],
        # newels: a place in each post. woodwork: a point 0.05 off a wall inside and the way to it, where a casing or a baseboard runs
        "newels": [(-0.1075, -1.35, 0.9), (-0.1075, 0.47, 2.3), (0.1075, 0.47, 2.3), (0.1075, -1.35, 3.74)],
        "porch": NONE, "party": NONE,
        "woodwork": [((-5.25, -2.435, 1.76), (-1.0, 0.0, 0.0)), ((-0.5355, -3.85, 1.36), (0.0, -1.0, 0.0)), ((-5.25, -0.5, 0.41), (-1.0, 0.0, 0.0)),
                     ((-5.25, -0.5, 3.29), (-1.0, 0.0, 0.0))],
    },
    "GB_House_Ranch_01": {
        "behind": rooms_behind("DoorBath", "DoorBath2", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3"),
        "cuts": {"Storey1": 2.6},
        "woodwork": woodwork(8.9, (-2.935, 1.73), (-1.4, 0.23)),
        "firebox": [(4.25, -1.8, 0.23)],
        "stair": NONE, "corners": NONE, "stand": NONE, "roof": NONE, "dormers": NONE, "newels": NONE, "party": NONE,
        "porch": {"posts": [(x - 8.9, -5.35) for x in (6.93, 8.57)], "deck": 0.18, "beam": 2.48},
    },
    "GB_House_Bungalow_01": {
        "behind": rooms_behind("DoorBath", "DoorBedroom1", "DoorBedroom2"),
        "cuts": {"Storey1": 2.6},
        "corners": [((x, way * 6.83, 3.2), (0.0, -way, 0.0)) for x in (-4.875, 4.875) for way in (-1, 1)],
        "woodwork": woodwork(4.2, (-4.585, 1.99), (-2.55, 0.59)),
        "stair": NONE, "stand": NONE, "roof": NONE, "dormers": NONE, "firebox": NONE, "newels": NONE, "party": NONE,
        "porch": {"posts": [(-4.04, -8.4), (1.44, -8.4)], "deck": 0.54, "beam": 2.82},
    },
    "GB_House_Colonial_01": {
        "behind": dict(rooms_behind("DoorBath", "DoorBath2", "DoorBath3", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3", "DoorBedroom4",
                                    "DoorStudy"), DoorLiving=("Room_Living", "Room_Study")),
        "cuts": {"Storey1": 2.6, "Storey2": 2.6},
        "stair": {"x": (-1.1, 1.1), "y": (-2.2, 0.7), "z": (0.45, 3.25)},
        "corners": [((x, way * 4.73, 5.89), (0.0, -way, 0.0)) for x in (-6.2, 6.2) for way in (-1, 1)],
        "firebox": [(-5.2, -0.1, 0.41), (5.2, -0.65, 0.41)],
        "woodwork": woodwork(5.7, (-3.035, 1.81), (-1.2, 0.41)) + [((1.21, 0.764, 3.29), (-1.0, 0.0, 0.0))],
        "stand": NONE, "roof": NONE, "dormers": NONE, "porch": NONE, "party": NONE,
        "newels": [(-0.157, -2.2, 1.28), (-0.157, -0.38, 2.54), (0.158, -0.38, 2.72), (0.158, -2.2, 3.98)],
    },
    "GB_House_Foursquare_01": {
        "behind": rooms_behind("DoorBath2", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3", "DoorBedroom4"),
        "cuts": {"Storey1": 2.6, "Storey2": 2.6},
        "stair": {"x": (-4.28, -1.4), "y": (-1.1, 1.1), "z": (0.65, 3.4), "across": 1},
        "roof": HIP_ROOF,
        "dormers": [(0.0, -1)],
        "corners": NONE, "stand": NONE, "firebox": NONE, "party": NONE,
        "newels": [(-1.4, -0.208, 1.46), (-3.22, -0.208, 2.72), (-3.22, 0.207, 2.9), (-1.4, 0.207, 4.16)],
        "woodwork": woodwork(4.4, (-3.285, 1.99), (-1.8, 0.59)) + [((0.036, -0.79, 3.47), (0.0, -1.0, 0.0)), ((0.036, 0.79, 3.47), (0.0, 1.0, 0.0))],
        "porch": {"posts": [(x - 4.4, -6.55) for x in (0.12, 2.15, 4.4, 6.65, 8.68)], "deck": 0.54, "beam": 2.77},
    },
    "GB_House_RowHouse_01": {
        "behind": rooms_behind("DoorBath2", "DoorBath3", "DoorBedroom2", "DoorBedroom2B", "DoorBedroom3", "DoorBedroom3B"),
        "cuts": {"Storey1": 2.6, "Storey2": 2.6, "Storey3": 2.6},
        "stair": {"x": (-2.9, -0.7), "y": (-1.75, 1.5), "z": (1.0, 6.7)},
        "woodwork": [((-0.135, -5.75, 2.4), (0.0, -1.0, 0.0)), ((2.3, -5.75, 0.95), (0.0, -1.0, 0.0)), ((-0.73, 1.66, 0.95), (0.0, -1.0, 0.0))],
        "party": 3.0,
        "corners": NONE, "stand": NONE, "roof": NONE, "dormers": NONE, "firebox": NONE, "porch": NONE,
        "newels": [(-1.918, -1.35, 1.82), (-1.918, 0.47, 3.08), (-1.643, 0.47, 3.26), (-1.643, -1.35, 4.52),
                   (-1.918, -1.35, 4.7), (-1.918, 0.47, 5.96), (-1.643, 0.47, 6.14), (-1.643, -1.35, 7.4)],
    },
}


def mobile_home(behind, porch=NONE, woodwork=NONE):
    """A mobile home's row: one storey with its lower ceiling; no stair, chimney or dormer."""
    return dict(dict.fromkeys(KEYS, NONE), behind=behind, cuts={"Storey1": 2.5}, porch=porch, woodwork=woodwork)


# the mobile homes, checked by tests/mobile_checks.py as well. A room with an outside door of its own is not shut off by its room door
HOUSES.update({
    "GB_MobileHome_Single_01": mobile_home(rooms_behind("DoorBath", "DoorBedroom1", "DoorBedroom2")),
    "GB_MobileHome_Single_02": mobile_home(rooms_behind("DoorBath", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3")),
    "GB_MobileHome_Single_03": mobile_home(rooms_behind("DoorBath")),
    "GB_MobileHome_Double_01": mobile_home(
        dict(rooms_behind("DoorBath", "DoorBath2", "DoorBedroom2", "DoorBedroom3"), DoorBedroom1=("Room_Bedroom1", "Room_Bath")),
        porch={"posts": [(x - 8.2, -5.75) for x in (5.43, 7.77)], "deck": 0.95, "beam": 3.48},
        woodwork=[((3.0, 0.51, 1.0), (0.0, 1.0, 0.0))]),
})
TRIANGLES = {1: 12000, 2: 20000, 3: 20000}          # by the number of storeys
LARGER = {"GB_House_Ranch_01": 14000}                # the ranch's own limit: its garage, porch, gable and chimney
WALL_FACE = -0.1            # the front wall's outer face in the plan
BOARDS_OUT = 0.025          # the most a clapboard stands off it
AHEAD = 1.5                 # how far in front of it a ray at a gable starts
PORCH_GAP = 0.1             # what a porch's roof leaves clear of a window's trim and shutters, seen straight on
SURROUND, SILL, HEAD = 0.09, 0.07, 0.11     # a window's trim beside, under and over it
NEWEL, CAP = 0.09, 0.114                              # a newel post's width and its cap's
BYTES = 1_500_000
HEADROOM = 2.03
CLEAR = 0.85
LEAF = (0.915, 2.13)                                  # big_parts' leaf where the plan names no size
DOOR_GAP, LINING, HEAD_GAP = 0.003, 0.04, 0.007        # and its gaps and lining (big_parts)
STOP = 0.012                                           # how far a frame's stop stands into the opening, behind the leaf
CLIMB = {"+y": ((1, 0), (0, 1)), "-x": ((0, 1), (-1, 0)), "+x": ((0, -1), (1, 0)), "-y": ((-1, 0), (0, -1))}     # big_stairs'
STAIR_AREA = 0.35                                      # how far round a stair's hall the open edges are looked for


@functools.lru_cache(maxsize=None)
def still(model):
    return walk.Grid(big.loaded(model).body).plus([]).index()


PLAN_LOADERS = {}       # the kind in an id (GB_<kind>_...) whose plan is not in house_<name>.py -> plan(model)


def plan_of(model):
    loader = PLAN_LOADERS.get(model.split("_")[1])
    if loader:
        return loader(model)
    return importlib.import_module("house_" + model.split("_")[2].lower()).PLAN


def storey_floors(plan):
    """The height of each storey's floor."""
    return [plan["ground"] + k * 2 * plan["risers"] * plan["step"][0] for k in range(len(plan["storeys"]))]


def _clear(plan, opening):
    """(middle along its wall, half the clear width, head over the floor) of a doorway, an open doorway or a garage door."""
    if opening[0] == "open":
        return opening[1], opening[2] / 2 - LINING, opening[3] - HEAD_GAP - LINING
    if opening[0] == "garage":
        return opening[1], opening[2] / 2 + DOOR_GAP, opening[3]
    width, height = plan.get("inside_doors", {}).get(opening[1], LEAF)
    return opening[2], width / 2 + DOOR_GAP, height + HEAD_GAP


def openings_of(model):
    """The doorways of a house as building_checks takes them."""
    plan = plan_of(model)
    width, depth = plan["size"]
    lines = {"front": ("x", 0.0), "back": ("x", depth), "west": ("y", 0.0), "east": ("y", width)}
    out = []
    for key, floor in zip(plan["storeys"], storey_floors(plan)):
        level = plan["floors"][key]
        holes = [(plan["inner_wall"], axis, line, o) for axis, line, _, _, openings, *_ in level["walls"] for o in openings]
        holes += [(plan["outer_wall"], *lines[side], o) for side, found in level.get("outer", {}).items() for o in found if o[0] != "window"]
        for thick, axis, line, o in holes:
            u, half, head = _clear(plan, o)
            half, head = half - STOP, head - STOP
            u -= (width if axis == "x" else depth) / 2
            line -= (depth if axis == "x" else width) / 2
            out.append((axis, line, thick, u - half, u + half, floor, head))
    return out


def rooms_of(model):
    """The rooms of a house as building_checks takes them, from the slots."""
    found = big.loaded(model).slots
    return [(name, (at[0] - size[0] / 2, at[0] + size[0] / 2), (at[1] - size[1] / 2, at[1] + size[1] / 2), at[2])
            for name, at, size in ((n, s["position"], s["size"]) for n, s in found.items() if n.startswith("Room_"))]


def voids_of(model):
    """The stairwells: no floor there over the ground storey."""
    plan = plan_of(model)
    width, depth = plan["size"]
    return [((x0 - width / 2, x1 - width / 2), (y0 - depth / 2, y1 - depth / 2), floor)
            for x0, x1, y0, y1 in (s["hall"] for s in plan["stairs"]) for floor in storey_floors(plan)[1:]]


def flights_of(model):
    """The flights of every stair of a house as building_checks takes them."""
    plan = plan_of(model)
    width, depth = plan["size"]
    out = []
    for stair in plan["stairs"]:
        du, dv = CLIMB[stair["climb"]]
        x0, x1, y0, y1 = stair["hall"]
        us = [x * du[0] + y * du[1] for x in (x0, x1) for y in (y0, y1)]
        edges = [(min(us), 1), (max(us), -1)]
        sides = []
        for u, inward in edges:
            on_outline = any(abs(u - v) < 1e-6 for v in ((0.0, width) if du[0] else (0.0, depth)) + tuple(-v for v in (width, depth)))
            sides.append(u + inward * plan["outer_wall" if on_outline else "inner_wall"] / 2)
        first = stair["first"] * (dv[0] + dv[1])
        risers, (riser, tread) = plan["risers"], plan["step"]
        run = (risers - 1) * tread
        for floor in storey_floors(plan)[:-1]:
            for u, v, way, low in ((sides[0] + stair["width"] / 2, first, 1, floor),
                                   (sides[1] - stair["width"] / 2, first + run, -1, floor + risers * riser)):
                at = (u * du[0] + v * dv[0] - width / 2, u * du[1] + v * dv[1] - depth / 2)
                out.append({"at": at, "way": (way * dv[0], way * dv[1]), "floor": low, "risers": risers, "riser": riser, "tread": tread,
                            "width": stair["width"]})
    return out


def stair_areas(model):
    plan = plan_of(model)
    width, depth = plan["size"]
    inside = ((0.15, width - 0.15), (0.15, depth - 0.15))
    floors = storey_floors(plan)
    out = []
    for stair in plan["stairs"]:
        x0, x1, y0, y1 = stair["hall"]
        across, deep = ((max(a - STAIR_AREA, lo) - size / 2, min(b + STAIR_AREA, hi) - size / 2)
                        for a, b, (lo, hi), size in ((x0, x1, inside[0], width), (y0, y1, inside[1], depth)))
        out.append((across, deep, (floors[0] + 0.3, floors[-1] + 0.05)))
    return out


def halls_of(model):
    """[(floor, rects, goals)] of the halls and landings of each storey, as building_checks.narrow_passages takes them: the goals are the
    places before each door off them and at the foot and the head of each flight."""
    plan = plan_of(model)
    width, depth = plan["size"]
    out = []
    for k, (key, floor) in enumerate(zip(plan["storeys"], storey_floors(plan))):
        level = plan["floors"][key]
        rects = [room[2:] for room in level["rooms"] if room[1] in ("hall", "stair")]
        goals = [*_door_goals(plan, level, rects), *_stair_goals(plan, k)]
        shift = [((x0 - width / 2, x1 - width / 2), (y0 - depth / 2, y1 - depth / 2)) for x0, x1, y0, y1 in rects]
        out.append((floor, shift, [(name, [(x - width / 2, y - depth / 2) for x, y in points]) for name, points in goals]))
    return out


def _spots(middle, half):
    return [middle + half * k / 8 for k in range(-8, 9)]


def _door_goals(plan, level, rects):
    """(name, points) before every door and open doorway in a wall that bounds a hall, on the hall's side of it, in the plan's coordinates."""
    width, depth = plan["size"]
    lines = {"front": ("x", 0.0), "back": ("x", depth), "west": ("y", 0.0), "east": ("y", width)}
    walls = [(axis, line, plan["inner_wall"], o) for axis, line, _, _, openings, *_ in level["walls"] for o in openings]
    walls += [(*lines[side], plan["outer_wall"], o) for side, found in level.get("outer", {}).items() for o in found if o[0] != "window"]
    for axis, line, thick, o in walls:
        u, half, _ = _clear(plan, o)
        off = thick / 2 + checks.PASSAGE / 2
        points = []
        for way in (-1, 1):
            at = line + way * off
            found = ((v, at) if axis == "x" else (at, v) for v in _spots(u, half))
            points += [(x, y) for x, y in found if any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in rects)]
        if points:
            yield f"{axis} {line} at {u}", points


def _stair_goals(plan, k):
    """(name, points) on storey k where a flight starts or arrives."""
    width, depth = plan["size"]
    for stair in plan["stairs"]:
        du, dv = CLIMB[stair["climb"]]
        x0, x1, y0, y1 = stair["hall"]
        us = [x * du[0] + y * du[1] for x in (x0, x1) for y in (y0, y1)]
        v = stair["first"] * (dv[0] + dv[1]) - checks.PASSAGE / 2
        half = stair["width"] / 2
        starts = [("foot", min(us) + half)] if k < len(plan["storeys"]) - 1 else []
        for name, u in starts + ([("head", max(us) - half)] if k else []):
            yield f"{name} of {stair['name']}", [(a * du[0] + v * dv[0], a * du[1] + v * dv[1]) for a in _spots(u, 0.25)]


def roof_rects(model):
    """[(rect, the lowest a roof may show there)]: over the walls, and out to the edge of the eaves."""
    plan = plan_of(model)
    width, depth = plan["size"]
    roof = plan["roof"]
    kind = roof.get("kind", "rooms")
    over = 0.0 if kind == "flat" else roof.get("over", roof.get("gable", {}).get("over"))
    top = plan["ground"] + len(plan["storeys"]) * 2 * plan["risers"] * plan["step"][0]
    if kind == "rooms":
        top = storey_floors(plan)[-1]
    walls = ((-width / 2, width / 2), (-depth / 2, depth / 2))
    eaves = tuple((a - 0.05 - over, b + 0.05 + over) for a, b in walls) if over else walls
    low = top - 0.05 if kind == "flat" else top + 0.05
    return [(walls, low), (eaves, top - 1.0)]


def flood(model, is_open):
    """The house walked from the ground in front of the main door, with the doors for which is_open(role) says so open."""
    house = big.loaded(model)
    grid = still(model).plus(house.triangles(is_open)[len(house.body):])
    return grid, grid.flood((house.spec["MainDoor"]["pivot"][0] + 0.4, grid.y0 + 0.5, 0.0))


def rooms_reached(model, is_open):
    grid, found = flood(model, is_open)
    return {name for name, at in big.loaded(model).rooms().items() if grid.reaches(found, at, level=walk.ON_FLOOR)}


def first_below(tris, x, y):
    """The height of the first thing under the sky at (x, y)."""
    return max((h for h in (_height(t, x, y) for t in tris) if h is not None), default=0.0)


def _height(tri, x, y):
    n = walk._normal(tri)
    if not n or abs(n[2]) < 0.01 or not walk._inside(tri, x, y):
        return None
    return (sum(n[k] * tri[0][k] for k in range(3)) - n[0] * x - n[1] * y) / n[2]


def squares(tris, size, up):
    """{(x, y, height)} of the flat squares `size` wide that face up (or down)."""
    found = {}
    for tri in tris:
        n = walk._normal(tri)
        if not n or n[2] * (1 if up else -1) < 0.99:
            continue
        low, high = ([f(p[k] for p in tri) for k in range(2)] for f in (min, max))
        if all(abs(high[k] - low[k] - size) < 0.001 for k in range(2)):
            found[tuple(round((low[k] + high[k]) / 2, 3) for k in range(2)) + (round(tri[0][2], 3),)] = tri
    return set(found)


def off_axis(plan):
    """The middles (along y) of the fireplaces that no chimney stands over, each with those of the chimneys on its side."""
    def middle(spec):
        return round(sum(spec["y"]) / 2, 3)

    stacks = {}
    for spec in plan.get("chimneys", []):
        stacks.setdefault(spec["side"], []).append(middle(spec))
    for spec in plan.get("stacks", []):
        stacks.setdefault("east", []).append(middle(spec))
    fires = [("west" if spec.get("west") else "east", middle(spec)) for spec in plan.get("fireplaces", [])]
    if "chimney" in plan:
        fires.append(("middle", middle(plan["chimney"]["breast"])))
        stacks["middle"] = [middle(plan["chimney"]["shaft"])]
    found = [(side, at, stacks.get(side)) for side, at in fires if at not in stacks.get(side, [])]
    return found + [(side, None, at) for side, at in stacks.items() if side not in {side for side, _ in fires}]


def listed(case, key):
    """The places a case names under `key`; none where it says NONE."""
    return [] if case[key] == NONE else case[key]


def stands_on(tris, x, y, z):
    """Whether something to stand on lies within 2 mm of the foot of a newel at (x, y, z)."""
    inset = NEWEL / 2 - 0.005
    for dx, dy in ((0, 0), (-inset, -inset), (inset, -inset), (-inset, inset), (inset, inset)):
        for tri in tris:
            n = walk._normal(tri)
            if n and n[2] > 0.99 and abs(tri[0][2] - z) <= 0.002 and walk._inside(tri, x + dx, y + dy):
                return True
    return False


def valley_points(roof, x, way):
    """(x, y, the height that shows there) just behind and just before the valley of a dormer's roofs, seen from above."""
    for s in (0.1, 0.35, 0.55, 0.74):
        top = roof["plate"] + roof["pitch"] * (roof["half"] - s) + roof["slab"]
        valley = roof["inner"] + (top - roof["thick"] - roof["eave"]) / roof["slope"]        # in from the eave side's wall line
        for side in (-1, 1):
            for step in (0.06, -0.06):
                y = valley + step
                shown = roof["eave"] + roof["slope"] * (y - roof["inner"]) + roof["thick"] if step > 0 else top
                yield x + side * s, way * (roof["depth"] / 2 - y), shown


def front_of(model, x, z):
    """How far in front of the front wall's face the first thing at (x, z) stands, x in the plan's coordinates; None where there is nothing."""
    depth = plan_of(model)["size"][1]
    width = plan_of(model)["size"][0]
    origin = (x - width / 2, WALL_FACE - depth / 2 - AHEAD, z)
    near = [t for t in big.loaded(model).body if min(p[2] for p in t) <= z <= max(p[2] for p in t)]
    low, high = 0.0, AHEAD + 0.01
    if not any(checks.hit(t, origin, (0.0, 1.0, 0.0), high) for t in near):
        return None
    while high - low > 0.002:                                   # the nearest of the hits
        middle = (low + high) / 2
        if any(checks.hit(t, origin, (0.0, 1.0, 0.0), middle) for t in near):
            high = middle
        else:
            low = middle
    return AHEAD - high


def porch_reach(model):
    """((from, to) along the front in the plan's x, its underside, its top) of what a porch holds up over head height, main eave aside."""
    plan = plan_of(model)
    width, depth = plan["size"]
    roof = plan["roof"]
    ahead = WALL_FACE - depth / 2 - roof.get("over", roof.get("gable", {}).get("over", 0.0)) - 0.1      # past the main eave
    found = [p for t in big.loaded(model).body for p in t if p[1] < ahead and plan["ground"] + 1.9 < p[2] < plan["ground"] + 3.8]
    xs, zs = [p[0] + width / 2 for p in found], [p[2] for p in found]
    return (min(xs), max(xs)), min(zs), max(zs)


def front_windows(model):
    """[(from, to, bottom, top)] of every front window with its trim and shutters."""
    plan = plan_of(model)
    for k, key in enumerate(plan["storeys"]):
        z = plan["ground"] + k * 2 * plan["risers"] * plan["step"][0]
        for o in (o for o in plan["floors"][key].get("outer", {}).get("front", []) if o[0] == "window"):
            _, u, width, sill, height = o[:5]
            aside = SURROUND + (width / 2 if o[5:] == (True,) else 0.02)
            yield u - width / 2 - aside, u + width / 2 + aside, z + sill - SILL, z + sill + height + HEAD


class HouseChecks:
    """The checks of one house: a test module's class gives its id as HOUSE."""

    HOUSE = None

    def houses(self):
        return [(self.HOUSE, HOUSES[self.HOUSE])]

    def has_porch_roof(self, model):
        """Whether a porch with a roof of its own stands before it."""
        return "porch" in plan_of(model)

    def roof_rects(self, model):
        return roof_rects(model)

    def doors(self, house):
        """The parts one walks through."""
        return list(house.parts)

    def test_every_case_states_every_key(self):
        for model, case in self.houses():
            self.assertEqual(sorted(KEYS), sorted(case), model)
            self.assertEqual(case["stair"] == NONE, not plan_of(model)["stairs"], model)
            self.assertEqual(case["porch"] == NONE, not self.has_porch_roof(model), model)

    def test_every_room_has_a_floor_and_a_ceiling(self):
        for model, _ in self.houses():
            rooms = rooms_of(model)
            self.assertGreater(len(rooms), 3, model)
            self.assertEqual([], checks.uncovered_rooms(model, rooms, voids_of(model))[:8], model)

    def test_the_roof_has_no_holes(self):
        for model, _ in self.houses():
            for rect, lowest in self.roof_rects(model):
                self.assertEqual([], checks.roof_holes(model, rect, lowest)[:8], model)

    def test_every_hall_and_landing_is_wide_enough(self):
        for model, _ in self.houses():
            for floor, rects, goals in halls_of(model):
                with self.subTest(model=model, floor=round(floor, 2)):
                    self.assertGreater(len(goals), 1, model)
                    self.assertEqual([], checks.narrow_passages(model, floor, rects, goals))

    def test_a_chimney_stands_on_its_fireplace_s_axis(self):
        for model, _ in self.houses():
            self.assertEqual([], off_axis(plan_of(model)), model)

    def test_every_flight_has_a_handrail(self):
        for model, case in self.houses():
            flights = flights_of(model)
            self.assertEqual(case["stair"] == NONE, not flights, model)
            self.assertEqual([], checks.missing_handrails(model, flights), model)

    def test_every_open_edge_has_a_guard(self):
        for model, _ in self.houses():
            self.assertEqual([], checks.open_edges(model, stair_areas(model))[:8], model)

    def test_no_two_colours_lie_in_one_plane(self):
        for model, _ in self.houses():
            self.assertEqual([], checks.flickering(model)[:8], model)

    def test_every_room_is_walked_to_with_the_doors_open(self):
        for model, _ in self.houses():
            self.assertEqual(set(big.loaded(model).rooms()), rooms_reached(model, lambda role: True), model)

    def test_no_room_is_reached_with_the_doors_shut(self):
        for model, _ in self.houses():
            self.assertEqual(set(), rooms_reached(model, lambda role: False), model)

    def test_a_room_is_shut_off_by_its_own_door(self):
        for model, case in self.houses():
            for door, rooms in case["behind"].items():
                with self.subTest(model=model, door=door):
                    reached = rooms_reached(model, lambda role, door=door: role != door)
                    self.assertEqual(set(big.loaded(model).rooms()) - set(rooms), reached)

    def test_nothing_runs_through_a_doorway(self):
        for model, _ in self.houses():
            found = openings_of(model)
            self.assertGreater(len(found), 3, model)
            self.assertEqual([], checks.blocked_doorways(model, found), model)

    def test_the_stair_has_headroom(self):
        for model, case in self.houses():
            if case["stair"] == NONE:
                continue
            body, box = big.loaded(model).body, case["stair"]
            treads = 0
            for tri in body:
                n = walk._normal(tri)
                at = [sum(p[k] for p in tri) / 3 for k in range(3)]
                along = case["stair"].get("across", 0)          # the axis a tread is wide in
                wide = max(p[along] for p in tri) - min(p[along] for p in tri)
                if n and n[2] > 0.99 and wide > 0.8 and all(box[axis][0] < at[k] < box[axis][1] for k, axis in enumerate("xyz")):
                    treads += 1
                    self.assertGreaterEqual(big.ceiling_over(body, at[0], at[1], at[2]) - at[2], HEADROOM, f"{model} at {at}")
            self.assertGreater(treads, 10, model)

    def test_the_eave_corners_are_closed(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for at, way in listed(case, "corners"):
                self.assertTrue(any(checks.hit(t, at, way, 0.05) for t in body), f"{model}: a hole in the corner at {at}")

    def test_a_dormer_roof_ends_in_the_valley(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for dormer in listed(case, "dormers"):
                roof = case["roof"]
                for x, y, shown in valley_points(roof, *dormer):
                    with self.subTest(model=model, at=(round(x, 2), round(y, 2))):
                        self.assertAlmostEqual(shown, first_below(body, x, y), delta=0.03)

    def test_one_can_stand_at_every_window_under_the_roof(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for x, y, z in listed(case, "stand"):
                self.assertGreaterEqual(big.ceiling_over(body, x, y, z) - z, HEADROOM, f"{model} at {x}, {y}")

    def test_the_firebox_has_a_floor(self):
        for model, case in self.houses():
            for x, y, z in listed(case, "firebox"):
                below = [h for h in (_height(t, x, y) for t in big.loaded(model).body) if h is not None and h < z + 0.1]
                self.assertAlmostEqual(z, max(below), delta=0.002, msg=model)

    def test_every_rail_ends_on_a_post(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for x, y, z in listed(case, "newels"):
                self.assertTrue(any(checks.hit(t, (x - 0.06, y, z), (1.0, 0.0, 0.0), 0.02) for t in body), f"{model}: no post at {x}, {y}, {z}")

    def test_every_newel_foot_touches_a_floor_or_a_tread(self):
        for model, case in self.houses():
            if case["stair"] == NONE:
                continue
            body = big.loaded(model).body
            caps = squares(body, CAP, True)
            feet = squares(body, NEWEL, False)
            self.assertGreaterEqual(len(caps), 4, model)
            for x, y, top in caps:
                under = [z for a, b, z in feet if abs(a - x) < 0.005 and abs(b - y) < 0.005 and z < top]
                with self.subTest(model=model, post=(x, y, top)):
                    self.assertTrue(under, "a cap with no post under it")
                    self.assertTrue(stands_on(body, x, y, max(under)), f"nothing under the foot at {max(under)}")

    def test_porch_posts_meet_the_deck_and_the_beam(self):
        for model, case in self.houses():
            if case["porch"] == NONE:
                continue
            body, porch = big.loaded(model).body, case["porch"]
            for x, y in porch["posts"]:
                with self.subTest(model=model, post=(x, y)):
                    heights = [porch["deck"] + 0.005] + [porch["deck"] + 0.1 * k for k in range(1, 30)] + [porch["beam"] - 0.005]
                    for z in (h for h in heights if h < porch["beam"]):
                        near = [t for t in body if min(p[2] for p in t) <= z <= max(p[2] for p in t)]
                        self.assertTrue(any(checks.hit(t, (x, y - 0.5, z), (0.0, 1.0, 0.0), 0.5) for t in near), f"a gap at {z}")
                    self.assertTrue(any(checks.hit(t, (x, y + 0.02, porch["beam"] - 0.02), (0.0, 0.0, 1.0), 0.03) for t in body), "no beam")
                    deck = [h for h in (_height(t, x, y + 0.3) for t in body) if h is not None and h < porch["deck"] + 0.002]
                    self.assertAlmostEqual(porch["deck"], max(deck), delta=0.002)

    def test_a_cross_gable_is_the_front_wall_carried_up(self):
        for model, _ in self.houses():
            plan = plan_of(model)
            top = plan["ground"] + len(plan["storeys"]) * 2 * plan["risers"] * plan["step"][0]
            for x, wide, pitch in plan["roof"].get("crosses", []):
                for step in (-2, -1, 0, 1, 2):
                    across = step * (wide - 0.55) / 2
                    under = top - 0.02 + pitch * (wide - abs(across))              # the gable's soffit at the wall
                    for z in (top - 0.15, top + 0.05, top + 0.1, (top + under) / 2, under - 0.05):
                        with self.subTest(model=model, at=(round(x + across, 2), round(z, 2))):
                            ahead = front_of(model, x + across, z)
                            self.assertIsNotNone(ahead, "no wall")
                            self.assertLess(ahead, BOARDS_OUT, "something stands in front of the gable's face")

    def test_a_porch_roof_keeps_clear_of_the_windows(self):
        for model, _ in self.houses():
            if not self.has_porch_roof(model):
                continue
            (a, b), under, over = porch_reach(model)
            for left, right, bottom, top in front_windows(model):
                with self.subTest(model=model, window=(round(left, 2), round(right, 2), round(bottom, 2))):
                    above = bottom >= over + PORCH_GAP or top <= under - PORCH_GAP
                    beside = right <= a - PORCH_GAP or left >= b + PORCH_GAP
                    covered = left >= a + PORCH_GAP and right <= b - PORCH_GAP
                    self.assertTrue(above or beside or covered, f"the porch roof from {a:.2f} to {b:.2f}")

    def test_party_walls_are_flat_blank_and_on_the_line(self):
        for model, case in self.houses():
            if case["party"] == NONE:
                continue
            line = case["party"]
            glass, solid = checks.surfaces(model)
            self.assertAlmostEqual(line, max(abs(p[0]) for t in solid for p in t), delta=0.001, msg=model)
            self.assertFalse([t for t in glass if max(abs(p[0]) for p in t) > line - 0.3], f"{model}: a window in a side wall")
            for side in (-line, line):
                wall = [t for t in solid if all(abs(p[0] - side) < 0.001 for p in t)]
                flat = [[(p[1], p[2], 0.0) for p in t] for t in wall]
                for y in (-5.8, -3.1, 0.05, 2.7, 5.8):
                    for z in (0.05, 0.93, 2.0, 3.83, 5.2, 6.7, 8.1, 9.4):
                        self.assertTrue(any(walk._inside(t, y, z) for t in flat), f"{model}: a gap at x {side}, y {y}, z {z}")

    def test_windows_and_walls_have_their_woodwork(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for at, way in listed(case, "woodwork"):
                self.assertTrue(any(checks.hit(t, at, way, 0.04) for t in body), f"{model}: a bare wall at {at}")

    def test_shut_doors_leave_no_daylight(self):
        for model, _ in self.houses():
            house = big.loaded(model)
            for role in house.parts:
                with self.subTest(model=model, door=role):
                    self.assertLess(daylight(house.shut[role], big.near_swing(house, role)), big.SHUT)

    def test_doors_swing_clear_of_the_house_and_each_other(self):
        for model, _ in self.houses():
            house = big.loaded(model)
            for role in house.parts:
                for others in ((), tuple(r for r in house.parts if r != role)):
                    with self.subTest(model=model, door=role, others_open=bool(others)):
                        near = big.near_swing(house, role, others)
                        self.assertEqual([], crossing_steps(house.parts[role], near, house.spec[role]))

    def test_an_open_door_leaves_room_to_pass(self):
        for model, _ in self.houses():
            house = big.loaded(model)
            for role in self.doors(house):
                with self.subTest(model=model, door=role):
                    self.assertGreaterEqual(big.clear_width(house, [role]), CLEAR)
                    self.assertGreaterEqual(len(posed(house.parts[role], house.spec[role], 1.0)), 12)

    def test_wall_tops_at_the_cuts_are_whole_and_single(self):
        for model, case in self.houses():
            doc, _ = read(MODELS / (model + ".glb"))
            floors = {n.get("name"): n.get("translation", (0, 0, 0))[1] for n in doc["nodes"]}
            seen = []
            for name, _, tris in cut.storeys(model):
                with self.subTest(model=model, storey=name):
                    missing, double = cut.faults(tris, floors[name] + case["cuts"][name])
                    self.assertEqual(([], []), (missing[:12], double[:12]), f"missing {len(missing)}, doubled {len(double)}")
                seen.append(name)
            self.assertEqual(sorted(case["cuts"]), seen, model)

    def test_every_pane_is_see_through(self):
        for model, _ in self.houses():
            glass, solid = checks.surfaces(model)
            self.assertGreater(len(checks.panes(glass)), 8, model)
            self.assertEqual([], checks.blind_panes(model, (glass, solid)), model)

    def test_the_house_is_within_its_limits(self):
        for model, _ in self.houses():
            limit = LARGER.get(model, TRIANGLES[len(HOUSES[model]["cuts"])])
            self.assertLessEqual(big.manifest_entry(model)["triangles"], limit, model)
            self.assertLessEqual((MODELS / (model + ".glb")).stat().st_size, BYTES, model)
