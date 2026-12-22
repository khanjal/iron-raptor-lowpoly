"""The walk-through buildings, read straight from their GLBs and interactions.json. Standard library only.

A person can walk from outside to every room, the roof and the lift cars with the doors open, and to none with them shut; every door swings or
slides without crossing anything, shuts without daylight and opens wide enough; the stairs are stairs; panes are see-through and each storey's
node holds its own doors. The classes here run on the school wing; test_big_hospital.py, test_big_university.py and test_big_tower*.py run them
again on the others.
"""
import copy
import functools
import json
import unittest

from tests import walk
from tests.glbrig import accessor, hit, read
from tests.test_outdoor_doors import MODELS, box, crossing_steps, daylight, load, posed

# names used over and over in the plan and the style
K_NODES, K_PIVOT, K_POSITION, K_STOREYS = "nodes", "pivot", "position", "storeys"

ROOT = MODELS.parent
SCHOOL = ("GB_SchoolWing_01",)
# what the tests must know of each building's stairs: which way each climbs (the start of its slot's name -> the plan direction of across the hall
# and of up the first flight), a flight's width and its risers
UP_Y = ((1, 0), (0, 1))
CLIMB, WIDTH, RISERS = "climb", "width", "risers"
STAIRS = {"GB_SchoolWing_01": {CLIMB: {"Room_Stair": UP_Y}, WIDTH: 1.45, RISERS: 12},
          "GB_Hospital_01": {CLIMB: {"Room_StairW": ((0, 1), (-1, 0)), "Room_StairE": ((0, -1), (1, 0))}, WIDTH: 1.8, RISERS: 13},
          "GB_UniversityHall_01": {CLIMB: {"Room_Stair": UP_Y}, WIDTH: 1.45, RISERS: 13},
          "GB_Skyscraper_01": {CLIMB: {"Room_StairW": UP_Y, "Room_StairE": ((-1, 0), (0, -1))}, WIDTH: 1.4, RISERS: 12}}
# the doorways to the street of each building that are not named Exit*
STREET_DOORS = {"GB_SchoolWing_01": ("MainDoor",), "GB_Hospital_01": ("MainDoor", "WaitingDoor", "Ambulance"), "GB_UniversityHall_01": ("MainDoor",),
                "GB_Skyscraper_01": ("MainDoorE", "MainDoorW", "RevolvingDoor", "DockDoor", "DoorShop", "DoorBicycles")}
CORRIDORS = ("Room_Corridor1", "Room_BackCorridor", "Room_EastCorridor")
CAR = "LiftCar"
CAR_DOOR = "LiftCarDoor"
CLEAR = 0.8
RISER_MAX = 0.178
TREAD_MIN = 0.279
HEADROOM = 2.03
SHUT = 0.0051
CUT = 2.9                 # the ceiling over a storey's floor, where the storeys above are cut off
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
    CELL = 2.0

    def __init__(self, model):
        self.model = model
        self.parts, self.body, self.spec = load(model)
        self.slots = slots_of(model)
        self.shut = {role: posed(tris, self.spec[role], 0.0) for role, tris in self.parts.items()}
        self._tiles = {}
        for owner, tris in ((None, self.body), *self.shut.items()):
            for tri in tris:
                low, high = box(tri)
                for tile in self._over(low, high):
                    self._tiles.setdefault(tile, []).append((owner, tri, low, high))

    def triangles(self, is_open):
        """Everything, with the doors for which is_open(role) says so posed open; a lift car stays at the first floor."""
        out = list(self.body)
        for role, tris in self.parts.items():
            out += posed(tris, self.spec[role], 1.0) if self.spec[role]["kind"] != "lift" and is_open(role) else self.shut[role]
        return out

    def near(self, low, high, without=()):
        """The body and the shut parts (but those of `without`) whose boxes reach into the box low..high."""
        found = {}
        for tile in self._over(low, high):
            for owner, tri, a, b in self._tiles.get(tile, ()):
                if owner not in without and all(a[k] < high[k] and b[k] > low[k] for k in range(3)):
                    found[id(tri)] = tri
        return list(found.values())

    def _over(self, low, high):
        """The squares of the plan that the box low..high reaches into."""
        for i in range(int(low[0] // self.CELL), int(high[0] // self.CELL) + 1):
            for j in range(int(low[1] // self.CELL), int(high[1] // self.CELL) + 1):
                yield i, j

    def rooms(self):
        return {name: slot[K_POSITION] for name, slot in self.slots.items() if name.startswith(ROOM)}

    def cars(self):
        return [role for role, entry in self.spec.items() if entry["kind"] == "lift"]


def is_main(role):
    return role.startswith("MainDoor")


class Walk(unittest.TestCase):
    IDS = SCHOOL

    @classmethod
    def setUpClass(cls):
        cls.buildings = [loaded(model) for model in cls.IDS]
        cls.still = {b.model: walk.Grid(b.body).plus([]) for b in cls.buildings}      # ready: each plus is quick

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
            missed = [name for name, at in building.rooms().items() if not grid.reaches(found, at, level=walk.ON_FLOOR)]
            self.assertEqual([], missed, building.model)

    def test_no_room_is_reached_with_the_doors_shut(self):
        for building in self.buildings:
            grid = self.grid(building, lambda role: False)
            found = grid.flood(self.outside(building, grid))
            reached = [name for name, at in building.rooms().items() if grid.reaches(found, at)]
            self.assertEqual([], reached, building.model)

    def test_each_exit_leads_outside_on_its_own(self):
        for building in self.buildings:
            body = self.still[building.model]
            self.assertEqual([], dead_exits(building, body), building.model)


def outer_doorways(building):
    """The doorways to the street: every Exit, and the others STREET_DOORS lists."""
    names = {stem(role) for role in building.parts if building.spec[role]["kind"] != "lift"}
    return sorted(n for n in names if n.startswith("Exit") or n in STREET_DOORS[building.model])


def dead_exits(building, still):
    """The exits that do not lead to the street with only their own leaves open, every other door to the street shut and the doors indoors open;
    "shut in" instead if the street is reached with all of them shut (a doorway to it is missing from STREET_DOORS). still = the body's grid."""
    outer = outer_doorways(building)
    inner = still.plus([
        t for role in building.parts if stem(role) not in outer
        for t in (posed(building.parts[role], building.spec[role], 1.0) if building.spec[role]["kind"] != "lift" else building.shut[role])])
    start = next(building.slots[name]["position"] for name in CORRIDORS if name in building.slots)
    leaves = [role for role in building.parts if stem(role) in outer]

    def gets_out(open_one):
        grid = inner.plus([t for role in leaves
                           for t in (posed(building.parts[role], building.spec[role], 1.0) if stem(role) == open_one else building.shut[role])])
        return grid.reaches(grid.flood(start), (0.0, grid.y0 + 0.5, 0.0))

    if gets_out(None):
        return ["shut in"]
    exits = [name for name in outer if name.startswith("Exit")]
    return [name for name in exits if not gets_out(name)] if exits else ["no exit"]


def box_tris(x, y, z):
    """The twelve triangles of a box over the ranges x, y, z."""
    corners = [(x[i], y[j], z[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    faces = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [tuple(corners[n] for n in tri) for f in faces for tri in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]


class TheTestsSeeFaults(unittest.TestCase):
    def test_a_room_without_its_floor_is_not_reached(self):
        walls = box_tris((-3.0, -2.9), (-3.0, 3.0), (0.0, 2.5))
        room = (0.0, 0.0, 0.15)
        for floor, expected in ((box_tris((-2.0, 2.0), (-2.0, 2.0), (0.0, 0.15)), True), ([], False)):
            grid = walk.Grid(walls + floor).plus([])
            found = grid.flood((0.0, grid.y0 + 0.5, 0.0))
            self.assertEqual(expected, grid.reaches(found, room, level=walk.ON_FLOOR))

    def test_a_blocked_exit_is_found(self):
        building = copy.copy(loaded(SCHOOL[0]))
        x, y, z = building.spec["ExitEast_L"][K_PIVOT]
        building.body = building.body + box_tris((x + 0.3, x + 0.4), (y - 2.0, y + 2.0), (0.0, 2.6))
        building.body += box_tris((x, x + 0.4), (y - 2.0, y - 1.9), (0.0, 2.6)) + box_tris((x, x + 0.4), (y + 1.9, y + 2.0), (0.0, 2.6))
        self.assertEqual(["ExitEast"], dead_exits(building, walk.Grid(building.body)))


def stem(role):
    return role[:-2] if role.endswith(("_L", "_R")) else role


def doors(building):
    """{doorway: the roles of its leaves} of every hinged or sliding leaf (a car itself is not one)."""
    out = {}
    for role in building.parts:
        if building.spec[role]["kind"] != "lift":
            out.setdefault(stem(role), []).append(role)
    return out


def swept_box(part, entry, pad):
    """The box a part passes through, `pad` wider all round."""
    low, high = box([p for f in (0.0, 0.25, 0.5, 0.75, 1.0) for t in posed(part, entry, f) for p in t])
    return [v - pad for v in low], [v + pad for v in high]


def near_swing(building, role, partners=(), pad=0.3):
    """What lies where the part passes, to keep the crossing check quick; partners are leaves posed open with it."""
    low, high = swept_box(building.parts[role], building.spec[role], pad)
    out = building.near(low, high, (role, *partners))
    for other in partners:
        out += posed(building.parts[other], building.spec[other], 1.0)
    return out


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
    """The doors that open along with these: a lift car waits at the first floor, so its doors and the landing's there open as one."""
    for car in building.cars():
        tag = car[len(CAR):]
        together = (f"Lift{tag}1", CAR_DOOR + tag)
        if stem(roles[0]) in together:
            return [r for r in building.parts if stem(r) in together]
    return roles


def opened(building, roles):
    """The triangles of these parts, all open."""
    return [t for role in sorted(roles) for t in posed(building.parts[role], building.spec[role], 1.0)]


def clear_width(building, roles):
    """The widest free way through a doorway with its leaves open."""
    shut = [p for role in roles for t in building.shut[role] for p in t]
    low, high = box(shut)
    normal = 0 if high[0] - low[0] < high[1] - low[1] else 1
    u, middle = 1 - normal, (low[normal] + high[normal]) / 2
    wide = opened_with(building, roles)
    leaves = opened(building, roles)
    around = building.near([v - 1.5 for v in low], [v + 1.5 for v in high], tuple(wide))
    around += opened(building, set(wide) - set(roles))
    spans = [passage_span(t, u, low[2], (normal, middle)) for t in around] + [passage_span(t, u, low[2], None) for t in leaves]
    taken = [s for s in spans if s and s[1] > low[u] and s[0] < high[u]]
    return widest_free(taken, low[u] - 0.02, high[u] + 0.02)


class Doors(unittest.TestCase):
    IDS = SCHOOL

    @classmethod
    def setUpClass(cls):
        cls.buildings = [loaded(model) for model in cls.IDS]

    def test_a_door_crosses_nothing_on_its_way(self):
        for building in self.buildings:
            for role in building.parts:
                if not role.startswith(CAR):
                    self.check_door(building, role)

    def check_door(self, building, role):
        partners = [other for other in building.parts if other != role and stem(other) == stem(role)]
        for state in ([], partners) if partners else ([],):
            close = near_swing(building, role, state)
            self.assertEqual([], crossing_steps(building.parts[role], close, building.spec[role]), f"{building.model} {role}")

    def test_the_lift_cars_and_their_doors_cross_nothing(self):
        for building in self.buildings:
            self.assertTrue(building.cars())
            for car in building.cars():
                self.check_car(building, car)
            for role in (r for r in building.parts if r.startswith(CAR_DOOR)):
                tris, own = building.parts[role], building.spec[role]
                self.assertEqual([], crossing_steps(tris, near_swing(building, role), own), f"{building.model} {role}")

    def check_car(self, building, car):
        riding = [car, *[r for r in building.parts if stem(r) == CAR_DOOR + car[len(CAR):]]]
        entry = building.spec[car]
        moving = [t for r in riding for t in building.parts[r]]
        low, high = box([p for f in (0.0, 1.0) for t in posed(moving, entry, f) for p in t])
        rest = building.near([v - 0.3 for v in low], [v + 0.3 for v in high], tuple(riding))
        self.assertEqual([], crossing_steps(moving, rest, entry), f"{building.model} {car}")

    def test_an_open_door_stays_below_the_ceiling_cut(self):
        """With the storeys above taken off, nothing of a door may stick up out of the storey it is in."""
        for building in self.buildings:
            for role in building.parts:
                entry = building.spec[role]
                if entry["kind"] != "lift":
                    top = max(p[2] for t in posed(building.parts[role], entry, 1.0) for p in t)
                    self.assertLessEqual(top - entry[K_PIVOT][2], CUT, f"{building.model} {role}")

    def test_a_shut_door_leaves_no_daylight(self):
        for building in self.buildings:
            for role in building.parts:
                if building.spec[role]["kind"] == "lift":
                    continue
                close = near_swing(building, role)
                self.assertLess(daylight(building.shut[role], close), SHUT, f"{building.model} {role}")

    def test_an_open_door_leaves_room_to_pass(self):
        for building in self.buildings:
            for name, roles in doors(building).items():
                self.assertGreaterEqual(clear_width(building, roles), CLEAR, f"{building.model} {name}")


def step_sized(tri, x, y, z):
    """Whether a triangle is an upward level face as wide as a step with its middle in x = (low, high), y = (low, high) and at a height in z."""
    normal = walk._normal(tri)
    if not normal or normal[2] < 0.99 or max(p[0] for p in tri) - min(p[0] for p in tri) < 1.0:
        return False
    cx, cy = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
    return x[0] < cx < x[1] and y[0] < cy < y[1] and z[0] - 0.01 < tri[0][2] < z[1] + 0.01


class Flight:
    """A stair hall of one storey in its own axes: x across the hall, y up the first flight, with what is in and round it."""

    def __init__(self, building, name, slot):
        spec = STAIRS[building.model]
        du, dv = next(axes for start, axes in spec[CLIMB].items() if name.startswith(start))

        def turned(p):
            return (p[0] * du[0] + p[1] * du[1], p[0] * dv[0] + p[1] * dv[1], p[2])

        x, y, z = turned(slot[K_POSITION])
        width, depth = slot["size"][:2] if dv[0] == 0 else slot["size"][1::-1]
        self.name, self.z, self.width = name, z, spec[WIDTH]
        self.x0, self.x1, self.first = x - width / 2, x + width / 2, y + depth / 2
        self.run = (spec[RISERS] - 1) * 0.28
        self.rise = 2 * spec[RISERS] * 0.165
        at = slot[K_POSITION]
        reach = self.run + 4.0
        close = building.near((at[0] - reach, at[1] - reach, z - 0.5), (at[0] + reach, at[1] + reach, z + self.rise + 3.0), tuple(building.parts))
        self.tris = [tuple(turned(p) for p in t) for t in close]
        self.faces = [t for t in self.tris if step_sized(t, (self.x0, self.x1), (self.first - 0.02, self.first + self.run + 1.6),
                                                         (z + 0.1, z + self.rise - 0.06))]


def stairs_of(building):
    return [Flight(building, name, slot) for name, slot in building.slots.items() if name.startswith("Room_Stair")]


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


OPENING = 0.12
AT_WAIST = 0.55
EVERY = 0.01


def crosses(tris, origin, direction):
    """Whether the ray meets a triangle within its own length."""
    return any(d is not None and 0.0 <= d <= 1.0 for d in (hit(origin, direction, t) for t in tris))


def widest_opening(tris, start, step, count, direction):
    """The longest stretch of a guard line with nothing across it: rays from `start` moved by `step`, `direction` long."""
    end = [start[k] + step[k] * count for k in range(3)]
    low = [min(start[k], end[k], start[k] + direction[k], end[k] + direction[k]) - 0.01 for k in range(3)]
    high = [max(start[k], end[k], start[k] + direction[k], end[k] + direction[k]) + 0.01 for k in range(3)]
    near = [t for t in tris if all(min(p[k] for p in t) <= high[k] and max(p[k] for p in t) >= low[k] for k in range(3))]
    worst = run = 0
    for n in range(count + 1):
        origin = [start[k] + step[k] * n for k in range(3)]
        run = 0 if crosses(near, origin, direction) else run + 1
        worst = max(worst, run)
    return worst * EVERY


def along_x(tris, x0, x1, y, z):
    """A level guard line from x0 to x1 near y."""
    return widest_opening(tris, (x0, y - 0.1, z), (EVERY, 0.0, 0.0), int((x1 - x0) / EVERY), (0.0, 0.2, 0.0))


class Guards(unittest.TestCase):
    IDS = SCHOOL

    def test_no_child_falls_through_a_guard(self):
        for model in self.IDS:
            flights = stairs_of(loaded(model))
            self.assertTrue(flights)
            for flight in flights:
                self.check_stair(flight, flight.name.endswith(f"_{len(manifest_entry(model)[K_STOREYS]) - 1}"))

    def check_stair(self, flight, top):
        x0, x1, z, first, treads = flight.x0, flight.x1, flight.z, flight.first, flight.faces
        a1, b0 = x0 + flight.width, x1 - flight.width
        if z > 1.0:                                     # the floor's open edge; with no flight up, the whole of its side too
            self.narrow(along_x(flight.tris, a1 if treads else x0, b0, first - 0.035, z + AT_WAIST), f"{flight.name} floor edge")
        if not treads:
            return
        middle = (x0 + x1) / 2
        rising = [t for t in treads if sum(p[0] for p in t) / 3 < middle]
        falling = [t for t in treads if t not in rising]
        self.check_flight(flight, f"{flight.name} flight up", rising, (middle, a1 - 0.12))
        self.check_flight(flight, f"{flight.name} flight back", falling, (middle, b0 + 0.12))
        landing = max(t[0][2] for t in rising) + 0.165
        self.narrow(along_x(flight.tris, a1, b0, first + flight.run + 0.04, landing + AT_WAIST), f"{flight.name} landing")
        if top:                                         # the stair that goes on to the roof: the edge up there
            self.narrow(along_x(flight.tris, x0, b0, first - 0.035, z + flight.rise + AT_WAIST), f"{flight.name} roof edge")

    def check_flight(self, flight, name, treads, across):
        """Along the well side of a flight at the height of a child's waist over each step."""
        first = flight.first
        for tread in {round(t[0][2], 3) for t in treads}:
            own = [p for t in treads if round(t[0][2], 3) == tread for p in t]
            low, high = max(min(p[1] for p in own), first + 0.03), min(max(p[1] for p in own), first + flight.run - 0.03)
            if high > low:
                start, direction = (across[0], low, tread + AT_WAIST), (across[1] - across[0], 0.0, 0.0)
                count = int((high - low) / EVERY)
                self.narrow(widest_opening(flight.tris, start, (0.0, EVERY, 0.0), count, direction), f"{name} at {tread}")

    def narrow(self, opening, where):
        self.assertLessEqual(opening, OPENING, where)


class Stairs(unittest.TestCase):
    IDS = SCHOOL

    def test_risers_treads_and_headroom(self):
        for model in self.IDS:
            self.assertGreater(len(manifest_entry(model)[K_STOREYS]), 2)
            for flight in stairs_of(loaded(model)):
                self.check_flights(flight)

    def check_flights(self, flight):
        faces, name = flight.faces, flight.name
        if not faces:                                          # the top of a stair that goes no further
            return
        heights = sorted({round(t[0][2], 3) for t in faces} | {round(flight.z, 3), round(flight.z + flight.rise, 3)})
        for low, high in zip(heights, heights[1:]):
            self.assertLessEqual(high - low, RISER_MAX, f"{name} riser at {high}")
        for t in faces:
            reach = max(p[1] for p in t) - min(p[1] for p in t)
            self.assertGreaterEqual(reach, TREAD_MIN, f"{name} tread at {t[0][2]}")
            cx, cy = sum(p[0] for p in t) / 3, min(sum(p[1] for p in t) / 3, flight.first + flight.run + 1.2)     # not inside the back wall
            self.assertGreaterEqual(ceiling_over(flight.tris, cx, cy, t[0][2]) - t[0][2], HEADROOM, f"{name} headroom at {cx:.2f} {cy:.2f}")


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
    IDS = SCHOOL
    GLASS = {GLASS_SWATCH}            # the see-through swatches a building's panes use

    def test_every_pane_is_see_through(self):
        for model in self.IDS:
            doc, binary = read(MODELS / (model + ".glb"))
            names = [m["name"] for m in doc["materials"]]
            for mesh in doc["meshes"]:
                for prim in mesh["primitives"]:
                    found = swatches(doc, binary, prim)
                    if names[prim["material"]] == GLASS_MATERIAL:
                        self.assertTrue(found and found <= self.GLASS, mesh.get("name"))
                    else:
                        self.assertFalse(found & self.GLASS, mesh.get("name"))

    def test_each_storey_holds_its_own_doors(self):
        for model in self.IDS:
            doc, _ = read(MODELS / (model + ".glb"))
            nodes = {n.get("name"): n for n in doc[K_NODES]}
            storeys = [s["node"] for s in manifest_entry(model)[K_STOREYS]]
            floors = [nodes[name].get("translation", (0, 0, 0))[1] for name in storeys]
            self.assertEqual(sorted(floors), floors)
            held = {name: child_names(doc, nodes[name]) for name in storeys}
            self.check_held(model, [held[name] for name in storeys], floors)

    def check_held(self, model, held, floors):
        for role, entry in loaded(model).spec.items():
            if not role.startswith(CAR):
                own = max(i for i, floor in enumerate(floors) if floor <= entry[K_PIVOT][2] + 0.01)
                self.assertIn(role, held[own], f"{model}: {role}")

    def test_every_storey_has_windows_of_glass(self):
        for model in self.IDS:
            doc, _ = read(MODELS / (model + ".glb"))
            names = [m["name"] for m in doc["materials"]]
            nodes = {n.get("name"): n for n in doc[K_NODES]}
            for storey in manifest_entry(model)[K_STOREYS][:-1]:
                glass = [p for p in primitives(doc, nodes[storey["node"]]) if names[p["material"]] == GLASS_MATERIAL]
                self.assertTrue(glass, f"{model} {storey['name']}")


if __name__ == "__main__":
    unittest.main()
