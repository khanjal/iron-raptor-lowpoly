"""The walk-through buildings, read straight from their GLBs and interactions.json. Standard library only.

A person can walk from outside to every room, the roof and the lift car with the doors open, and to none with them shut; every door swings or
slides without crossing anything, shuts without daylight and opens wide enough; the stairs are stairs; panes are see-through and each storey's
node holds its own doors.
"""
import functools
import json
import unittest

from tests import walk
from tests.glbrig import accessor, hit, read
from tests.test_outdoor_doors import MODELS, box, crossing_steps, daylight, load, posed

# names used over and over in the plan and the style
K_NODES, K_PIVOT, K_POSITION, K_STOREYS = "nodes", "pivot", "position", "storeys"

ROOT = MODELS.parent
IDS = ("GB_SchoolWing_01",)
CAR = "LiftCar"
CAR_DOOR = "LiftCarDoor"
CLEAR = 0.8
RISER_MAX = 0.178
TREAD_MIN = 0.279
HEADROOM = 2.03
SHUT = 0.0051
ROOM = "Room_"
GLASS_MATERIAL = "GlobalPaletteGlass"
GLASS_SWATCH = 133
GRID = 16


@functools.lru_cache(maxsize=None)
def loaded(model):
    """A building, read once for all the tests."""
    return Building(model)


def manifest_entry(model):
    assets = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return next(a for a in assets if a["id"] == model)


def slots_of(model):
    return json.loads((MODELS / (model + ".interactions.json")).read_text(encoding="utf-8"))["slots"]


class Building:
    def __init__(self, model):
        self.model = model
        self.parts, self.body, self.spec = load(model)
        self.slots = slots_of(model)

    def triangles(self, is_open):
        """Everything, with the doors for which is_open(role) says so posed open; a lift car stays at the first floor."""
        out = list(self.body)
        for role, tris in self.parts.items():
            wide = 1.0 if role != CAR and is_open(role) else 0.0
            out += posed(tris, self.spec[role], wide)
        return out

    def rooms(self):
        return {name: slot[K_POSITION] for name, slot in self.slots.items() if name.startswith(ROOM)}


def is_main(role):
    return role.startswith("MainDoor")


class Walk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buildings = [loaded(model) for model in IDS]
        cls.still = {b.model: walk.Grid(b.body) for b in cls.buildings}

    def grid(self, building, is_open):
        """The body's grid, made once, with the parts added as posed."""
        return self.still[building.model].plus(building.triangles(is_open)[len(building.body):])

    def outside(self, building, grid):
        """A place in front of the main doors, on the ground."""
        leaves = [building.spec[r][K_PIVOT] for r in building.spec if is_main(r)]
        x = sum(p[0] for p in leaves) / len(leaves)
        return x, grid.y0 + 0.5, 0.0

    def test_every_room_is_reached_with_the_doors_open(self):
        for building in self.buildings:
            grid = self.grid(building, lambda role: True)
            found = grid.flood(self.outside(building, grid))
            missed = [name for name, at in building.rooms().items() if not grid.reaches(found, at)]
            self.assertEqual([], missed, building.model)

    def test_no_room_is_reached_with_the_doors_shut(self):
        for building in self.buildings:
            grid = self.grid(building, lambda role: False)
            found = grid.flood(self.outside(building, grid))
            reached = [name for name, at in building.rooms().items() if grid.reaches(found, at)]
            self.assertEqual([], reached, building.model)

    def test_each_end_exit_leads_outside(self):
        for building in self.buildings:
            grid = self.grid(building, lambda role: not is_main(role))
            found = grid.flood(building.slots["Room_Corridor1"][K_POSITION])
            exits = [e[K_PIVOT] for r, e in building.spec.items() if r.startswith("Exit")]
            self.assertTrue(exits)
            for x, y, _ in exits:
                beyond = (x + (1.0 if x > 0 else -1.0), y, 0.0)
                self.assertTrue(grid.reaches(found, beyond, near=1.0), f"{building.model}: no way out at {beyond}")


def stem(role):
    return role[:-2] if role.endswith(("_L", "_R")) else role


def doors(building):
    """{doorway: the roles of its leaves} of every hinged or sliding leaf (the car itself is not one)."""
    out = {}
    for role in building.parts:
        if role != CAR:
            out.setdefault(stem(role), []).append(role)
    return out


def others(building, role, fraction_of=None):
    """The body and every part but `role`, shut unless fraction_of says otherwise."""
    out = list(building.body)
    for other, tris in building.parts.items():
        if other != role:
            out += posed(tris, building.spec[other], (fraction_of or {}).get(other, 0.0))
    return out


def near_swing(part, entry, tris, pad=0.3):
    """The triangles that lie where the part passes, to keep the crossing check quick."""
    low, high = box([p for f in (0.0, 0.25, 0.5, 0.75, 1.0) for t in posed(part, entry, f) for p in t])
    return [t for t in tris if all(min(p[k] for p in t) < high[k] + pad and max(p[k] for p in t) > low[k] - pad for k in range(3))]


def clip_band(tri, axis, low, high):
    poly = list(tri)
    for bound, above in ((low, True), (high, False)):
        poly = walk._clip(poly, axis, bound, above) if poly else poly
    return poly


def widest_free(taken, low, high):
    """The widest stretch of low..high that no interval of `taken` covers."""
    best, edge = 0.0, low
    for start, end in sorted(taken):
        best = max(best, min(start, high) - edge)
        edge = max(edge, end)
    return max(best, high - edge)


def passage_span(tri, u, low, wall):
    """What a triangle takes of a doorway's width from knee to head height, or None; `wall` = (normal axis, middle) keeps to the wall's depth."""
    poly = clip_band(tri, 2, low + 0.1, low + 1.9)
    if poly and wall:
        poly = clip_band(poly, wall[0], wall[1] - 0.15, wall[1] + 0.15)
    return (min(p[u] for p in poly), max(p[u] for p in poly)) if poly else None


def opened_with(building, roles):
    """The doors that open along with these: the lift car waits at the first floor, so its doors and the landing's open as one."""
    together = ("Lift1", CAR_DOOR)
    if stem(roles[0]) not in together:
        return roles
    return [r for r in building.parts if stem(r) in together]


def clear_width(building, roles):
    """The widest free way through a doorway with its leaves open."""
    shut = [p for role in roles for t in posed(building.parts[role], building.spec[role], 0.0) for p in t]
    low, high = box(shut)
    normal = 0 if high[0] - low[0] < high[1] - low[1] else 1
    u, middle = 1 - normal, (low[normal] + high[normal]) / 2
    wide = {role: 1.0 for role in opened_with(building, roles)}
    leaves = [t for role in roles for t in posed(building.parts[role], building.spec[role], 1.0)]
    wall = [t for t in others(building, None, wide) if t not in leaves]
    spans = [passage_span(t, u, low[2], (normal, middle)) for t in wall] + [passage_span(t, u, low[2], None) for t in leaves]
    taken = [s for s in spans if s and s[1] > low[u] and s[0] < high[u]]
    return widest_free(taken, low[u] - 0.02, high[u] + 0.02)


class Doors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buildings = [loaded(model) for model in IDS]

    def test_a_door_crosses_nothing_on_its_way(self):
        for building in self.buildings:
            for role, tris in building.parts.items():
                if role == CAR or role.startswith(CAR_DOOR):
                    continue
                entry = building.spec[role]
                partners = {other: 1.0 for other in building.parts if other != role and stem(other) == stem(role)}
                for state in ({}, partners):
                    close = near_swing(tris, entry, others(building, role, state))
                    self.assertEqual([], crossing_steps(tris, close, entry), f"{building.model} {role}")

    def test_the_lift_car_and_its_doors_cross_nothing(self):
        for building in self.buildings:
            self.check_car(building)
            for role in (r for r in building.parts if r.startswith(CAR_DOOR)):
                tris, own = building.parts[role], building.spec[role]
                self.assertEqual([], crossing_steps(tris, near_swing(tris, own, others(building, role)), own), f"{building.model} {role}")

    def check_car(self, building):
        riding = [r for r in building.parts if r.startswith(CAR)]
        entry = building.spec[CAR]
        car = [t for r in riding for t in building.parts[r]]
        rest = [t for r, tris in building.parts.items() if r not in riding for t in tris]
        self.assertEqual([], crossing_steps(car, near_swing(car, entry, building.body + rest), entry), building.model)

    def test_a_shut_door_leaves_no_daylight(self):
        for building in self.buildings:
            for role in building.parts:
                if role == CAR:
                    continue
                part = posed(building.parts[role], building.spec[role], 0.0)
                close = near_swing(building.parts[role], building.spec[role], others(building, role))
                self.assertLess(daylight(part, close), SHUT, f"{building.model} {role}")

    def test_an_open_door_leaves_room_to_pass(self):
        for building in self.buildings:
            for name, roles in doors(building).items():
                close = Building.__new__(Building)
                close.__dict__.update(building.__dict__)
                shut = [t for role in roles for t in building.parts[role]]
                close.body = near_swing(shut, building.spec[roles[0]], building.body, pad=1.0)
                self.assertGreaterEqual(clear_width(close, roles), CLEAR, f"{building.model} {name}")


def step_sized(tri, x, y_from, z):
    """Whether a triangle is an upward level face as wide as a step with its middle in x = (low, high), within a stair's run and landing past
    y_from and at a height in z = (low, high)."""
    normal = walk._normal(tri)
    if not normal or normal[2] < 0.99 or max(p[0] for p in tri) - min(p[0] for p in tri) < 1.0:
        return False
    cx, cy = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
    return x[0] < cx < x[1] and y_from < cy < y_from + 4.6 and z[0] - 0.01 < tri[0][2] < z[1] + 0.01


def level_faces(tris, x, y_from, z):
    return [t for t in tris if step_sized(t, x, y_from, z)]


def ceiling_over(tris, x, y, z):
    """The height of the first thing above (x, y, z)."""
    best = float("inf")
    for tri in tris:
        normal = walk._normal(tri)
        if normal and abs(normal[2]) > 0.01 and walk._inside(tri, x, y):
            offset = sum(normal[k] * tri[0][k] for k in range(3))
            height = (offset - normal[0] * x - normal[1] * y) / normal[2]
            if height > z + 0.05:
                best = min(best, height)
    return best


FLIGHT_WIDTH = 1.45
RUN = 11 * 0.28
OPENING = 0.12
AT_WAIST = 0.55
EVERY = 0.01


def widest_opening(tris, start, step, count, direction):
    """The longest stretch of a guard line with nothing across it: rays from `start` moved by `step`, `direction` long."""
    end = [start[k] + step[k] * count for k in range(3)]
    low = [min(start[k], end[k], start[k] + direction[k], end[k] + direction[k]) - 0.01 for k in range(3)]
    high = [max(start[k], end[k], start[k] + direction[k], end[k] + direction[k]) + 0.01 for k in range(3)]
    near = [t for t in tris if all(min(p[k] for p in t) <= high[k] and max(p[k] for p in t) >= low[k] for k in range(3))]
    worst = run = 0
    for n in range(count + 1):
        origin = [start[k] + step[k] * n for k in range(3)]
        crossed = any(0.0 <= d <= 1.0 for d in (hit(origin, direction, t) for t in near) if d is not None)
        run = 0 if crossed else run + 1
        worst = max(worst, run)
    return worst * EVERY


def along_x(tris, x0, x1, y, z):
    """A level guard line from x0 to x1 near y."""
    return widest_opening(tris, (x0, y - 0.1, z), (EVERY, 0.0, 0.0), int((x1 - x0) / EVERY), (0.0, 0.2, 0.0))


class Guards(unittest.TestCase):
    def test_no_child_falls_through_a_guard(self):
        for model in IDS:
            building = loaded(model)
            stairs = {name: slot for name, slot in building.slots.items() if name.startswith("Room_Stair")}
            self.assertTrue(stairs)
            for name, slot in stairs.items():
                self.check_stair(building, name, slot)

    def check_stair(self, building, name, slot):
        (x, y, z), (width, depth, _) = slot["position"], slot["size"]
        x0, x1 = x - width / 2, x + width / 2
        first = y + depth / 2
        treads = level_faces(building.body, (x0, x1), first - 0.02, (z + 0.1, z + 3.9))
        a1, b0 = x0 + FLIGHT_WIDTH, x1 - FLIGHT_WIDTH
        if z > 1.0:                                     # the floor's open edge; with no flight up, the whole of its side too
            self.narrow(along_x(building.body, a1 if treads else x0, b0, first - 0.035, z + AT_WAIST), f"{name} floor edge")
        if not treads:
            return
        rising = [t for t in treads if sum(p[0] for p in t) / 3 < x]
        falling = [t for t in treads if t not in rising]
        self.check_flight(building, f"{name} flight up", rising, first, (x, a1 - 0.12))
        self.check_flight(building, f"{name} flight back", falling, first, (x, b0 + 0.12))
        landing = max(t[0][2] for t in rising) + 0.165
        self.narrow(along_x(building.body, a1, b0, first + RUN + 0.04, landing + AT_WAIST), f"{name} landing")
        if name.endswith("_2"):                         # the stair that goes on to the roof: the edge up there
            self.narrow(along_x(building.body, x0, b0, first - 0.035, z + 3.96 + AT_WAIST), f"{name} roof edge")

    def check_flight(self, building, name, treads, first, across):
        """Along the well side of a flight at the height of a child's waist over each step."""
        for tread in {round(t[0][2], 3) for t in treads}:
            own = [p for t in treads if round(t[0][2], 3) == tread for p in t]
            low, high = max(min(p[1] for p in own), first + 0.03), min(max(p[1] for p in own), first + RUN - 0.03)
            if high > low:
                start, direction = (across[0], low, tread + AT_WAIST), (across[1] - across[0], 0.0, 0.0)
                count = int((high - low) / EVERY)
                self.narrow(widest_opening(building.body, start, (0.0, EVERY, 0.0), count, direction), f"{name} at {tread}")

    def narrow(self, opening, where):
        self.assertLessEqual(opening, OPENING, where)


class Stairs(unittest.TestCase):
    def test_risers_treads_and_headroom(self):
        for model in IDS:
            building = loaded(model)
            storey = manifest_entry(model)[K_STOREYS]
            self.assertGreater(len(storey), 2)
            for name, slot in building.slots.items():
                if name.startswith("Room_Stair"):
                    self.check_flights(building, name, slot)

    def check_flights(self, building, name, slot):
        (x, y, z), (width, depth, _) = slot[K_POSITION], slot["size"]
        hall = (x - width / 2, x + width / 2)
        first = y + depth / 2 - 0.02
        faces = level_faces(building.body, hall, first, (z + 0.1, z + 3.9))           # above the floor it starts on
        if not faces:                                          # the top of a stair that goes no further
            return
        heights = sorted({round(t[0][2], 3) for t in faces} | {round(z, 3), round(z + 3.96, 3)})
        for low, high in zip(heights, heights[1:]):
            self.assertLessEqual(high - low, RISER_MAX, f"{name} riser at {high}")
        for t in faces:
            reach = max(p[1] for p in t) - min(p[1] for p in t)
            self.assertGreaterEqual(reach, TREAD_MIN, f"{name} tread at {t[0][2]}")
            cx, cy = sum(p[0] for p in t) / 3, min(sum(p[1] for p in t) / 3, first + 4.3)     # not inside the back wall
            self.assertGreaterEqual(ceiling_over(building.body, cx, cy, t[0][2]) - t[0][2], HEADROOM, f"{name} headroom at {cx:.2f} {cy:.2f}")


def primitives(doc, node):
    for child in node.get("children", ()):
        yield from primitives(doc, doc[K_NODES][child])
    if "mesh" in node:
        yield from doc["meshes"][node["mesh"]]["primitives"]


def swatches(doc, binary, prim):
    return {int(u * GRID) + GRID * int(v * GRID) for u, v in accessor(doc, binary, prim["attributes"]["TEXCOORD_0"])}


def child_names(doc, node):
    return {doc[K_NODES][c].get("name") for c in node.get("children", ())}


class PanesAndStoreys(unittest.TestCase):
    def test_every_pane_is_see_through(self):
        for model in IDS:
            doc, binary = read(MODELS / (model + ".glb"))
            names = [m["name"] for m in doc["materials"]]
            for mesh in doc["meshes"]:
                for prim in mesh["primitives"]:
                    found = swatches(doc, binary, prim)
                    if names[prim["material"]] == GLASS_MATERIAL:
                        self.assertEqual({GLASS_SWATCH}, found, mesh.get("name"))
                    else:
                        self.assertNotIn(GLASS_SWATCH, found, mesh.get("name"))

    def test_each_storey_holds_its_own_doors(self):
        for model in IDS:
            doc, _ = read(MODELS / (model + ".glb"))
            nodes = {n.get("name"): n for n in doc[K_NODES]}
            storeys = [s["node"] for s in manifest_entry(model)[K_STOREYS]]
            floors = [nodes[name].get("translation", (0, 0, 0))[1] for name in storeys]
            self.assertEqual(sorted(floors), floors)
            held = {name: child_names(doc, nodes[name]) for name in storeys}
            for role, entry in loaded(model).spec.items():
                if not role.startswith(CAR):
                    own = max(i for i, floor in enumerate(floors) if floor <= entry[K_PIVOT][2] + 0.01)
                    self.assertIn(role, held[storeys[own]], f"{model}: {role}")

    def test_every_storey_has_windows_of_glass(self):
        for model in IDS:
            doc, _ = read(MODELS / (model + ".glb"))
            names = [m["name"] for m in doc["materials"]]
            nodes = {n.get("name"): n for n in doc[K_NODES]}
            for storey in manifest_entry(model)[K_STOREYS][:-1]:
                glass = [p for p in primitives(doc, nodes[storey["node"]]) if names[p["material"]] == GLASS_MATERIAL]
                self.assertTrue(glass, f"{model} {storey['name']}")


if __name__ == "__main__":
    unittest.main()
