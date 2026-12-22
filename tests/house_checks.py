"""The walk-through houses: every room is walked to from outdoors, doors shut tight and open clear, the cut views are whole, the windows are see-through.

One row of HOUSES per house; tests/test_house_*.py run the checks, a module per house, so that the runner can run them side by side.
Positions are in Blender space (X right, Y back, Z up), metres. Standard library only."""
import functools
import importlib
import itertools
import sys
from pathlib import Path

from tests import test_big_buildings as big
from tests import test_big_cut as cut
from tests import walk
from tests.glbrig import accessor, apply, compose, read, times
from tests.test_outdoor_doors import IDENTITY, MODELS, crossing_steps, daylight, posed

sys.path.append(str(Path(__file__).resolve().parents[1] / "art" / "scripts"))     # the plan modules are plain Python

# behind: door -> the rooms nobody gets into while it alone is shut. cuts: storey node -> height of its cut above its floor.
# stair: the plan box (x, y) over the flights and their landing, and the heights of its treads.
# corners: a point in front of each eave corner's end, and which way it looks. stand: where one stands before each window under the roof.
# roof: the front slope (eave: its underside's height at the wall's inner face, `inner` in from the wall line at y = -half the depth) and the
# dormers' roofs; dormers: (x, -1 front or 1 back). A key a house has nothing for is left out.
# porch: the posts' places, the deck's height and the beam's underside.


def rooms_behind(*doors):
    """{door: its room} for doors that are the only way into the room of the same name."""
    return {door: (door.replace("Door", "Room_"),) for door in doors}


def woodwork(half_width, window, base):
    """Two places 0.05 off a west wall inside: the casing beside a window at window = (y, z) and the baseboard at base = (y, z)."""
    return [((0.15 - half_width, y, z), (-1.0, 0.0, 0.0)) for y, z in (window, base)]


HOUSES = {
    "GB_House_Cape_01": {
        "behind": {"DoorBath": ("Room_Bath",), "DoorBedroom1": ("Room_Bedroom1",), "DoorBedroom2": ("Room_Bedroom2",), "DoorBath2": ("Room_Bath2",)},
        "cuts": {"Storey1": 2.6, "Storey2": 1.5},
        "stair": {"x": (-1.05, 1.05), "y": (-1.36, 1.42), "z": (0.5, 3.25)},
        "corners": [((x, way * 4.62, 3.39), (0.0, -way, 0.0)) for x in (-5.945, 5.945) for way in (-1, 1)],
        "stand": [(-3.225, -2.8, 3.24), (3.225, -2.8, 3.24), (0.5, 2.8, 3.24)],
        "roof": {"eave": 3.89, "slope": 0.9, "inner": 0.1, "thick": 0.2, "depth": 8.0, "half": 0.75, "plate": 5.59, "pitch": 0.9, "slab": 0.1},
        "dormers": [(-3.225, -1), (3.225, -1), (0.5, 1)],
        "firebox": [(-1.6, 0.0, 0.41)],
        # newels: a place in each post. woodwork: a point 0.05 off a wall inside and the way to it, where a casing or a baseboard runs
        "newels": [(-0.1075, -1.35, 0.9), (-0.1075, 0.47, 2.3), (0.1075, 0.47, 2.3), (0.1075, -1.35, 3.74)],
        "woodwork": [((-5.25, -2.435, 1.76), (-1.0, 0.0, 0.0)), ((-0.5355, -3.85, 1.36), (0.0, -1.0, 0.0)), ((-5.25, -0.5, 0.41), (-1.0, 0.0, 0.0)),
                     ((-5.25, -0.5, 3.29), (-1.0, 0.0, 0.0))],
    },
    "GB_House_Ranch_01": {
        "behind": rooms_behind("DoorBath", "DoorBath2", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3"),
        "cuts": {"Storey1": 2.6},
        "woodwork": woodwork(8.9, (-2.935, 1.73), (-1.4, 0.23)),
        "firebox": [(4.25, -1.8, 0.23)],
        "porch": {"posts": [(x - 8.9, -5.35) for x in (6.85, 8.65)], "deck": 0.18, "beam": 2.48},
    },
    "GB_House_Bungalow_01": {
        "behind": rooms_behind("DoorBath", "DoorBedroom1", "DoorBedroom2"),
        "cuts": {"Storey1": 2.6},
        "corners": [((x, way * 6.83, 3.2), (0.0, -way, 0.0)) for x in (-4.875, 4.875) for way in (-1, 1)],
        "woodwork": woodwork(4.2, (-4.585, 1.99), (-2.55, 0.59)),
        "porch": {"posts": [(-4.04, -8.4), (1.44, -8.4)], "deck": 0.54, "beam": 2.82},
    },
    "GB_House_Colonial_01": {
        "behind": dict(rooms_behind("DoorBath", "DoorBath2", "DoorBath3", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3", "DoorBedroom4",
                                    "DoorStudy"), DoorLiving=("Room_Living", "Room_Study")),
        "cuts": {"Storey1": 2.6, "Storey2": 2.6},
        "stair": {"x": (-1.1, 1.1), "y": (-2.2, 0.7), "z": (0.45, 3.25)},
        "corners": [((x, way * 4.73, 5.89), (0.0, -way, 0.0)) for x in (-6.2, 6.2) for way in (-1, 1)],
        "firebox": [(-5.2, -0.1, 0.41), (5.2, -0.65, 0.41)],
        "woodwork": woodwork(5.7, (-3.035, 1.81), (-1.2, 0.41)),
    },
    "GB_House_Foursquare_01": {
        "behind": rooms_behind("DoorBath2", "DoorBedroom1", "DoorBedroom2", "DoorBedroom3", "DoorBedroom4"),
        "cuts": {"Storey1": 2.6, "Storey2": 2.6},
        "stair": {"x": (-4.28, -1.4), "y": (-1.1, 1.1), "z": (0.65, 3.4), "across": 1},
        "roof": None,
        "dormers": [(0.0, -1)],
        "woodwork": woodwork(4.4, (-3.285, 1.99), (-1.8, 0.59)),
        "porch": {"posts": [(x - 4.4, -6.55) for x in (0.12, 2.15, 4.4, 6.65, 8.68)], "deck": 0.54, "beam": 2.77},
    },
    "GB_House_RowHouse_01": {
        "behind": rooms_behind("DoorBath2", "DoorBath3", "DoorBedroom2", "DoorBedroom2B", "DoorBedroom3", "DoorBedroom3B"),
        "cuts": {"Storey1": 2.6, "Storey2": 2.6, "Storey3": 2.6},
        "stair": {"x": (-2.9, -0.7), "y": (-1.75, 1.5), "z": (1.0, 6.7)},
        "woodwork": [((-0.135, -5.75, 2.4), (0.0, -1.0, 0.0)), ((2.3, -5.75, 0.95), (0.0, -1.0, 0.0))],
        "party": 3.0,
    },
}
TRIANGLES = {1: 12000, 2: 20000, 3: 20000}          # by the number of storeys
LARGER = {"GB_House_Ranch_01": 14000}                # the ranch's own limit: its garage, porch, gable and chimney
BOARD_AT = 0.05             # a height a baseboard would be met at
# a dormer on the foursquare's hipped roof: its roof dict is as the Cape's
HIP_DORMER = {"eave": 6.754, "slope": 0.62, "inner": 0.1, "thick": 0.1, "depth": 8.8, "half": 0.8, "plate": 8.38, "pitch": 0.55, "slab": 0.1}
NEWEL, CAP = 0.09, 0.114                              # a newel post's width and its cap's
BYTES = 1_500_000
HEADROOM = 2.03
CLEAR = 0.65
GLASS_DEPTH = 0.3
PANE_AREA = 0.05
SEEN_THROUGH = 0.6          # the share of a model's pane samples with nothing solid behind them: the rest meet glazing bars


@functools.lru_cache(maxsize=None)
def still(model):
    return walk.Grid(big.loaded(model).body).plus([]).index()


def plan_of(model):
    return importlib.import_module("house_" + model.split("_")[2].lower()).PLAN


def inner_doorways(floor):
    """(axis, line, middle, half the clear width) of the doorways and open doorways between rooms."""
    for axis, line, _, _, openings, *_ in floor["walls"]:
        for o in openings:
            u, half = (o[1], o[2] / 2 - 0.07) if o[0] == "open" else (o[2], 0.33)
            yield axis, line, u, half


def outer_doorways(floor, size):
    """The same of the outside doors, the garage's included."""
    lines = {"front": ("x", 0.0), "back": ("x", size[1]), "west": ("y", 0.0), "east": ("y", size[0])}
    for side, holes in floor.get("outer", {}).items():
        axis, line = lines[side]
        for o in (o for o in holes if o[0] != "window"):
            u, half = (o[1], o[2] / 2 - 0.05) if o[0] == "garage" else (o[2], 0.4)
            yield axis, line, u, half


def doorways(model):
    """[(axis, the wall's line, its thickness, from, to, floor)] in the plan's coordinates of every doorway and open doorway, shrunk to
    what lies clear inside the frame."""
    plan = plan_of(model)
    out = []
    for k, key in enumerate(plan["storeys"]):
        floor, z = plan["floors"][key], plan["ground"] + k * 2 * plan["risers"] * plan["step"][0]
        found = ((plan["inner_wall"], inner_doorways(floor)), (plan["outer_wall"], outer_doorways(floor, plan["size"])))
        out.extend((axis, line, thick, u - half, u + half, z) for thick, holes in found for axis, line, u, half in holes)
    return out


def crossings(model, doorway):
    """The places in a doorway where something crosses it low over the floor, in Blender space."""
    axis, line, thick, u0, u1, z = doorway
    width, depth = plan_of(model)["size"]
    along, across = (0, 1) if axis == "x" else (1, 0)
    centre = (width / 2, depth / 2)
    reach = thick + 0.06
    near = [t for t in big.loaded(model).body if min(p[2] for p in t) <= z + BOARD_AT <= max(p[2] for p in t)]
    for k in range(5):
        origin = [0.0, 0.0, z + BOARD_AT]
        origin[along] = u0 + (u1 - u0) * k / 4 - centre[along]
        origin[across] = line - reach / 2 - centre[across]
        way = [0.0, 0.0, 0.0]
        way[across] = 1.0
        if any(hit(t, origin, way, reach) for t in near):
            yield tuple(round(v, 2) for v in origin)


def flood(model, is_open):
    """The house walked from the ground in front of the main door, with the doors for which is_open(role) says so open."""
    house = big.loaded(model)
    grid = still(model).plus(house.triangles(is_open)[len(house.body):])
    return grid, grid.flood((house.spec["MainDoor"]["pivot"][0] + 0.4, grid.y0 + 0.5, 0.0))


def rooms_reached(model, is_open):
    grid, found = flood(model, is_open)
    return {name for name, at in big.loaded(model).rooms().items() if grid.reaches(found, at)}


def surfaces(model):
    """(glass triangles, all the others) of everything in the model, shut."""
    doc, binary = read(MODELS / (model + ".glb"))
    glass, solid = [], []

    def visit(index, above):
        node = doc["nodes"][index]
        here = times(above, compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1))))
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            pts = [(x, -z, y) for x, y, z in (apply(here, p) for p in accessor(doc, binary, prim["attributes"]["POSITION"]))]
            order = [i[0] for i in accessor(doc, binary, prim["indices"])]
            into = glass if doc["materials"][prim["material"]]["name"] == big.GLASS_MATERIAL else solid
            into.extend(tuple(pts[i] for i in order[k:k + 3]) for k in range(0, len(order), 3))
        for child in node.get("children", ()):
            visit(child, here)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, IDENTITY)
    return glass, solid


def hit(tri, origin, direction, far):
    """Whether the ray meets the triangle within `far` (and not at its very start)."""
    a, b, c = tri
    u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
    p = _cross(direction, v)
    det = sum(u[k] * p[k] for k in range(3))
    if abs(det) < 1e-12:
        return False
    s = [origin[k] - a[k] for k in range(3)]
    q = _cross(s, u)
    first, second = sum(s[k] * p[k] for k in range(3)) / det, sum(direction[k] * q[k] for k in range(3)) / det
    return first >= 0 and second >= 0 and first + second <= 1 and 0.001 < sum(v[k] * q[k] for k in range(3)) / det < far


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def face_area(tri):
    u, v = [tri[1][k] - tri[0][k] for k in range(3)], [tri[2][k] - tri[0][k] for k in range(3)]
    return sum(c * c for c in _cross(u, v)) ** 0.5 / 2


def bucketed(tris, size=0.5):
    """{cell: the triangles whose box touches it}, so that a ray only meets those near it."""
    cells = {}
    for tri in tris:
        spans = [range(int(min(p[k] for p in tri) // size), int(max(p[k] for p in tri) // size) + 1) for k in range(3)]
        for key in itertools.product(*spans):
            cells.setdefault(key, []).append(tri)
    return lambda at, reach: {t for key in itertools.product(*(range(int((at[k] - reach) // size), int((at[k] + reach) // size) + 1) for k in range(3)))
                              for t in cells.get(key, ())}


def see_through(model):
    """The share of samples on the upright panes with nothing solid within GLASS_DEPTH on either side."""
    glass, solid = surfaces(model)
    near = bucketed(solid)
    clear = total = 0
    for tri in glass:
        n = walk._normal(tri)
        if not n or abs(n[2]) > 0.1 or face_area(tri) < PANE_AREA:       # a pane's thin edges are not looked through
            continue
        for weights in ((0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6), (0.45, 0.45, 0.1)):
            at = [sum(weights[i] * tri[i][k] for i in range(3)) for k in range(3)]
            close = near(at, GLASS_DEPTH)
            total += 1
            clear += not any(hit(t, at, way, GLASS_DEPTH) for way in (n, tuple(-c for c in n)) for t in close)
    return clear / max(1, total)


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


class HouseChecks:
    """The checks of one house: a test module's class gives its id as HOUSE."""

    HOUSE = None

    def houses(self):
        return [(self.HOUSE, HOUSES[self.HOUSE])]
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
            found = doorways(model)
            self.assertGreater(len(found), 3, model)
            for doorway in found:
                with self.subTest(model=model, doorway=doorway):
                    self.assertEqual([], list(crossings(model, doorway)))

    def test_the_stair_has_headroom(self):
        for model, case in self.houses():
            if "stair" not in case:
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
            for at, way in case.get("corners", []):
                self.assertTrue(any(hit(t, at, way, 0.05) for t in body), f"{model}: a hole in the corner at {at}")

    def test_a_dormer_roof_ends_in_the_valley(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for dormer in case.get("dormers", []):
                roof = case["roof"] or HIP_DORMER
                for x, y, shown in valley_points(roof, *dormer):
                    with self.subTest(model=model, at=(round(x, 2), round(y, 2))):
                        self.assertAlmostEqual(shown, first_below(body, x, y), delta=0.03)

    def test_one_can_stand_at_every_window_under_the_roof(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for x, y, z in case.get("stand", []):
                self.assertGreaterEqual(big.ceiling_over(body, x, y, z) - z, HEADROOM, f"{model} at {x}, {y}")

    def test_the_firebox_has_a_floor(self):
        for model, case in self.houses():
            for x, y, z in case.get("firebox", []):
                below = [h for h in (_height(t, x, y) for t in big.loaded(model).body) if h is not None and h < z + 0.1]
                self.assertAlmostEqual(z, max(below), delta=0.002, msg=model)

    def test_every_rail_ends_on_a_post(self):
        for model, case in self.houses():
            body = big.loaded(model).body
            for x, y, z in case.get("newels", []):
                self.assertTrue(any(hit(t, (x - 0.06, y, z), (1.0, 0.0, 0.0), 0.02) for t in body), f"{model}: no post at {x}, {y}, {z}")

    def test_every_newel_foot_touches_a_floor_or_a_tread(self):
        for model, case in self.houses():
            if "stair" not in case:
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
            if "porch" not in case:
                continue
            body, porch = big.loaded(model).body, case["porch"]
            for x, y in porch["posts"]:
                with self.subTest(model=model, post=(x, y)):
                    heights = [porch["deck"] + 0.005] + [porch["deck"] + 0.1 * k for k in range(1, 30)] + [porch["beam"] - 0.005]
                    for z in (h for h in heights if h < porch["beam"]):
                        near = [t for t in body if min(p[2] for p in t) <= z <= max(p[2] for p in t)]
                        self.assertTrue(any(hit(t, (x, y - 0.5, z), (0.0, 1.0, 0.0), 0.5) for t in near), f"a gap at {z}")
                    self.assertTrue(any(hit(t, (x, y + 0.02, porch["beam"] - 0.02), (0.0, 0.0, 1.0), 0.03) for t in body), "no beam")
                    deck = [h for h in (_height(t, x, y + 0.3) for t in body) if h is not None and h < porch["deck"] + 0.002]
                    self.assertAlmostEqual(porch["deck"], max(deck), delta=0.002)

    def test_party_walls_are_flat_blank_and_on_the_line(self):
        for model, case in self.houses():
            if "party" not in case:
                continue
            line = case["party"]
            glass, solid = surfaces(model)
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
            for at, way in case.get("woodwork", []):
                self.assertTrue(any(hit(t, at, way, 0.04) for t in body), f"{model}: a bare wall at {at}")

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
            for role in house.parts:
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

    def test_windows_are_see_through(self):
        for model, _ in self.houses():
            self.assertGreaterEqual(see_through(model), SEEN_THROUGH, model)

    def test_the_house_is_within_its_limits(self):
        for model, _ in self.houses():
            limit = LARGER.get(model, TRIANGLES[len(HOUSES[model]["cuts"])])
            self.assertLessEqual(big.manifest_entry(model)["triangles"], limit, model)
            self.assertLessEqual((MODELS / (model + ".glb")).stat().st_size, BYTES, model)
