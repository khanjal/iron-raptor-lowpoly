"""The walk-through mobile homes: what tests/house_checks.py asks of a house, and what only a mobile home has to do (docs/assets/briefs/trailer-park.md).

Doorways for a game character with their leaves open, halls and ceilings, a wide walker from the ground to every room, the crawl space behind the
loose skirt panel, no light through the shell and, on the oldest home, the wheels and hitch behind the skirt. One module per home
(tests/test_mobile_*.py). Positions are in Blender space (X right, Y back, Z up), metres. Standard library only.
"""
import functools
import importlib
import itertools
import math
import sys
from pathlib import Path

from tests import building_checks as checks
from tests import house_checks as house
from tests import test_big_buildings as big
from tests import test_ship_shut as ships
from tests import walk
from tests.test_outdoor_doors import MODELS

SCRIPTS = Path(__file__).resolve().parents[1] / "art" / "scripts"
KIND = "MobileHome"
PANEL = "SkirtPanel"
BACK_DOOR, MAIN_DOOR = "BackDoor", "MainDoor"
BACK = "back"
K_SIZE, K_GROUND, ALONG_X = "size", "ground", "x"

FACE = 0.1                                  # the outer face of the walls from their centre line
SKIRT_DEPTH = (-0.06, 0.001)                # where the skirt's sheet and rails lie, outwards from that face
SKIRT_TOP = 0.70                            # the skirt ends under the floor's slab: 0.95 - 0.25
PANEL_X_SPAN = 0.65                         # how far beside the panel's middle its opening is looked for

OUTSIDE_WIDE, OUTSIDE_HIGH = 1.2, 2.2
ROOM_WIDE = 1.0
WALKER = 1.0
WALKER_HIGH = 2.15                          # the doors are 2.20 high
STANDING = 2.3
STEP_OVER = 0.2                             # what is this low over the floor is stepped over
RISE_MAX = 0.205
ON_STAIRS = 0.6                             # on the steps the treads ahead stand this high inside the walker's width
CRAWLER, CRAWL_LOW, CRAWL_HIGH = 0.6, 0.045, 0.545        # over the fallen panel, under the beams
CRAWL_OPENING = (0.9, 0.6)
HOLE = 0.01                                 # between the samples of the shut skirt: two by two clear ones are an opening
HALL_WIDE, BASEBOARD, CEILING_MIN = 1.2, 0.012, 2.4
EYE = 1.7
STAIR_RAIL, STAIR_FOOT = 0.85, 1.02        # a deck stair's handrails from its middle, and how far out their last post stands
RAIL_TOP = 0.9                              # a deck's rail over its boards
LATTICE = 0.1
COLUMN = 0.005                              # between the columns a doorway is measured with
TOLERANCE = 0.002
SINGLE_LIMITS, DOUBLE_LIMITS = (8000, 14000), (0, 17000)


# ----- the plans ----------------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def plan(model):
    _, _, size, number = model.split("_")
    if str(SCRIPTS) not in sys.path:
        sys.path.append(str(SCRIPTS))
    return importlib.import_module(f"mobile_{size.lower()}{int(number)}").PLAN


house.PLAN_LOADERS[KIND] = plan


# ----- doorways ------------------------------------------------------------------------------------------------------------
def column_clear(near, opening, u):
    """Whether a line through the wall meets nothing at u along it, anywhere from the floor to the head; opening as building_checks takes it."""
    axis, line, thick, _, _, floor, head = opening
    along, across = (0, 1) if axis == ALONG_X else (1, 0)
    reach = thick + 0.06
    way = [0.0, 0.0, 0.0]
    way[across] = 1.0
    for k in range(int((head - 0.028) / 0.05) + 2):
        z = floor + min(0.02 + k * 0.05, head - 0.008)
        origin, middle = [0.0, 0.0, z], [0.0, 0.0, z]
        origin[along], origin[across] = u, line - reach / 2
        middle[along], middle[across] = u, line
        if any(checks.hit(t, origin, way, reach) is not None for t in near(middle, reach / 2 + 0.01)):
            return False
    return True


def clear_opening(near, opening):
    """(the widest clear width in the doorway, its middle along the wall) up to the opening's head."""
    u0, u1 = opening[3] - 0.03, opening[4] + 0.03
    best, run = (0.0, (u0 + u1) / 2), []
    for k in range(int((u1 - u0) / COLUMN) + 1):
        u = u0 + k * COLUMN + 0.0007
        if column_clear(near, opening, u):
            run.append(u)
            if run[-1] - run[0] > best[0]:
                best = (run[-1] - run[0], (run[0] + run[-1]) / 2)
        else:
            run = []
    return best


def _leaf_opening(model, building, role):
    """The plan's opening the shut leaf of `role` stands in."""
    points = [p for t in building.shut[role] for p in t]
    at = [(min(p[k] for p in points) + max(p[k] for p in points)) / 2 for k in range(2)]
    for opening in house.openings_of(model):
        axis, line, thick, u0, u1 = opening[:5]
        along, across = (0, 1) if axis == ALONG_X else (1, 0)
        if abs(at[across] - line) < thick / 2 + 0.1 and u0 - 0.1 < at[along] < u1 + 0.1:
            return opening
    raise AssertionError(f"{model}: {role} stands in no opening of the plan")


def is_outside(model, opening):
    depth = plan(model)[K_SIZE][1]
    return opening[0] == ALONG_X and math.isclose(abs(opening[1]), depth / 2, abs_tol=0.01)


def doors_of(building):
    return [role for role in building.parts if role != PANEL]


@functools.lru_cache(maxsize=None)
def doorways(model):
    """{door: (outside, the clear width, its middle, the opening)} with that door's own leaf open."""
    building = big.loaded(model)
    out = {}
    for role in doors_of(building):
        opening = _leaf_opening(model, building, role)
        outside = is_outside(model, opening)
        height = OUTSIDE_HIGH if outside else WALKER_HIGH
        near = checks.bucketed(building.body + building.wide[role])
        width, middle = clear_opening(near, (*opening[:6], height))
        out[role] = (outside, width, middle, opening)
    return out


# ----- halls and ceilings --------------------------------------------------------------------------------------------------
def face_distance(near, at, across, far=2.0):
    """Between the faces met on both sides of `at` along the axis `across`."""
    total = 0.0
    for sign in (-1.0, 1.0):
        way = [0.0, 0.0, 0.0]
        way[across] = sign
        found = (checks.hit(t, at, way, far) for t in near(at, far))
        total += min((d for d in found if d is not None), default=far)
    return total


def _shifted_rect(model, room):
    width, depth = plan(model)[K_SIZE]
    x0, x1, y0, y1 = room[2:]
    return (x0 - width / 2, x1 - width / 2), (y0 - depth / 2, y1 - depth / 2)


def _rooms_of_plan(model):
    return plan(model)["floors"][K_GROUND]["rooms"]


def hall_stations(model, rect):
    """(the axis across the hall, its middle line, the places along it away from every doorway in its long walls)."""
    across = 1 if rect[0][1] - rect[0][0] >= rect[1][1] - rect[1][0] else 0
    along = 1 - across
    doors = [(o[3] - 0.17, o[4] + 0.17) for o in house.openings_of(model)
             if o[0] == "xy"[along] and min(abs(o[1] - edge) for edge in rect[across]) < 0.15]
    low, high = rect[along]
    found = [low + 0.15 + 0.05 * k + 0.0013 for k in range(int((high - low - 0.3) / 0.05) + 1)]
    return across, sum(rect[across]) / 2, [u for u in found if not any(a < u < b for a, b in doors)]


def hall_widths(model, above):
    """[(hall, the narrowest between its faces at `above` over the floor, the number of places measured)]."""
    near = checks.bucketed(big.loaded(model).body)
    out = []
    for room in _rooms_of_plan(model):
        if room[1] != "hall":
            continue
        across, middle, stations = hall_stations(model, _shifted_rect(model, room))
        found = []
        for u in stations:
            at = [0.0, 0.0, plan(model)[K_GROUND] + above]
            at[across], at[1 - across] = middle + 0.0007, u
            found.append(face_distance(near, at, across))
        out.append((room[0], min(found, default=0.0), len(found)))
    return out


def lowest_ceiling(heights, rect, floor, inset=0.3):
    """The lowest thing over head in the rect, from the floor; 0 where there is nothing."""
    found = []
    for x, y in itertools.product(*(checks._spaced(a + inset, b - inset, 0.2) for a, b in rect)):
        over = [z for z, _ in heights(x + 0.0113, y + 0.0071) if z > floor + 0.5]
        found.append(min(over) - floor if over else 0.0)
    return min(found)


# ----- walking ------------------------------------------------------------------------------------------------------------
class Band:
    """What of the triangles lies between two heights, seen from above and asked of a rectangle."""
    CELL = 0.5

    def __init__(self, tris, low, high):
        self.cells = {}
        for tri in tris:
            poly = walk._clip(walk._clip(list(tri), 2, low, True), 2, high, False)
            if poly:
                box = [(min(p[k] for p in poly), max(p[k] for p in poly)) for k in (0, 1)]
                for key in self._keys(box):
                    self.cells.setdefault(key, []).append((box, poly))

    def _keys(self, box):
        return itertools.product(*(range(int(a // self.CELL), int(b // self.CELL) + 1) for a, b in box))

    def blocked(self, rect):
        """Whether anything reaches into the rectangle ((x0, x1), (y0, y1)); touching its edge does not."""
        rect = [(a + 1e-4, b - 1e-4) for a, b in rect]
        for key in self._keys(rect):
            for box, poly in self.cells.get(key, ()):
                if all(box[k][0] < rect[k][1] and box[k][1] > rect[k][0] for k in (0, 1)) and _within(poly, rect):
                    return True
        return False


def _within(poly, rect):
    for axis, (a, b) in enumerate(rect):
        poly = walk._clip(walk._clip(poly, axis, a, True), axis, b, False)
    return bool(poly)


def square(x, y, half, x1=None, y1=None):
    """What a walker `half` wide each side sweeps from (x, y) straight to (x1, y1)."""
    x1, y1 = x if x1 is None else x1, y if y1 is None else y1
    return (min(x, x1) - half, max(x, x1) + half), (min(y, y1) - half, max(y, y1) + half)


def lattice(low, high, extras):
    found = {round(low + LATTICE * k, 3) for k in range(int((high - low) / LATTICE + 1e-6) + 1)}
    return sorted(found | {round(v, 3) for v in extras})


def reached(band, size, lines, start, goals):
    """The names of the goals a square walker `size` wide gets to from `start` over the lines = (xs, ys), in straight legs along the axes: each
    leg is the box it sweeps, tested against the triangles themselves. goals {name: (x, y)}; their places and the start's are on the lines."""
    xs, ys = lines
    half = size / 2
    wanted = {(xs.index(round(x, 3)), ys.index(round(y, 3))): name for name, (x, y) in goals.items()}
    first = xs.index(round(start[0], 3)), ys.index(round(start[1], 3))
    if band.blocked(square(xs[first[0]], ys[first[1]], half)):
        return set()
    seen, todo, found = {first}, [first], set()
    while todo and len(found) < len(wanted):
        i, j = todo.pop()
        if (i, j) in wanted:
            found.add(wanted[i, j])
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if (a, b) not in seen and 0 <= a < len(xs) and 0 <= b < len(ys) and not band.blocked(square(xs[i], ys[j], half, xs[a], ys[b])):
                seen.add((a, b))
                todo.append((a, b))
    return found


def approach(opening, inwards=0.7):
    """A place in the house before an outside door, at the middle (x) its clear width has: opening = (x, the wall's line)."""
    x, line = opening
    return x, line - math.copysign(inwards, line)


def walk_indoors(model):
    """(the goals, those the walker gets to from inside the main door): every room's middle and the inside of the back door."""
    building = big.loaded(model)
    width, depth = plan(model)[K_SIZE]
    floor = plan(model)[K_GROUND]
    found = doorways(model)
    goals = {name: at[:2] for name, at in building.rooms().items()}
    start = approach((found[MAIN_DOOR][2], found[MAIN_DOOR][3][1]))
    goals[BACK_DOOR] = approach((found[BACK_DOOR][2], found[BACK_DOOR][3][1]))
    extras = [[start[0]], [start[1]]]
    for x, y in goals.values():
        extras[0].append(x)
        extras[1].append(y)
    for _, _, middle, opening in found.values():
        along = 0 if opening[0] == ALONG_X else 1
        extras[along].append(middle)
    lines = (lattice(-width / 2 + 0.6, width / 2 - 0.6, extras[0]), lattice(-depth / 2 + 0.6, depth / 2 - 0.6, extras[1]))
    band = Band(building.triangles(lambda role: True), floor + STEP_OVER, floor + WALKER_HIGH)
    return set(goals), reached(band, WALKER, lines, start, goals)


def up_the_steps(model, door):
    """[faults] of the walker going from the ground straight up the steps and in through an outside door."""
    building = big.loaded(model)
    floor = plan(model)[K_GROUND]
    _, _, x, opening = doorways(model)[door]
    line = opening[1]
    tris = building.triangles(lambda role: True)
    heights = checks.columns(tris)
    out = math.copysign(1.0, line)
    bands, here, last, faults = {}, 0.0, line + out * 5.0, []
    for k in range(286):
        y = line + out * (5.0 - 0.02 * k)
        found = [z for z, level in heights(x + 0.0031, y + 0.0017) if level > 0.99 and z <= here + RISE_MAX]
        ground = max(found, default=0.0)
        if here - ground > RISE_MAX:
            faults.append(f"a drop to {ground:.2f} at y {y:.2f}")
        here = ground
        key = round(here, 2)
        if key not in bands:
            bands[key] = Band(tris, here + ON_STAIRS, here + WALKER_HIGH)
        if bands[key].blocked(square(x, last, WALKER / 2, x, y)):
            faults.append(f"something in the way at y {y:.2f}, standing at {here:.2f}")
        last = y
    if abs(here - floor) > 0.02:
        faults.append(f"the steps end at {here:.2f}, not at the floor")
    return faults


# ----- the crawl space and the skirt ---------------------------------------------------------------------------------------
def covered(tris, us, zs):
    """{(i, j)} of the samples us x zs (both rising evenly) that the triangles, as (u, z) triples, cover."""
    out = set()
    if len(us) < 2 or len(zs) < 2:
        return out
    du, dz = us[1] - us[0], zs[1] - zs[0]
    for tri in tris:
        low, high = min(p[1] for p in tri), max(p[1] for p in tri)
        for j in range(max(0, math.ceil((low - zs[0]) / dz)), min(len(zs) - 1, math.floor((high - zs[0]) / dz)) + 1):
            z = zs[j]
            cuts = [p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(tri, tri[1:] + tri[:1])
                    if (p[1] - z) * (q[1] - z) <= 0 and p[1] != q[1]]
            if cuts:
                first = max(0, math.ceil((min(cuts) - us[0]) / du - 1e-6))
                final = min(len(us) - 1, math.floor((max(cuts) - us[0]) / du + 1e-6))
                out.update((i, j) for i in range(first, final + 1))
    return out


def side_of(model, tris, side):
    """[the triangles of one side's skirt as (u, z)]: u is x on the front and back, y on the ends."""
    width, depth = plan(model)[K_SIZE]
    across, sign = {"front": (1, -1), BACK: (1, 1), "west": (0, -1), "east": (0, 1)}[side]
    face = sign * ((depth if across else width) / 2 + FACE)
    out = []
    for tri in tris:
        if all(SKIRT_DEPTH[0] <= (p[across] - face) * sign <= SKIRT_DEPTH[1] for p in tri):
            out.append([(p[1 - across], p[2]) for p in tri])
    return out


def samples(low, high, step):
    return [low + step * k + 0.0037 for k in range(int((high - low - 0.0037) / step) + 1)]


def openings_in(found, us, zs):
    """[(u, z)] where two by two neighbouring samples are clear: an opening at least a step wide and high."""
    out = []
    for i in range(len(us) - 1):
        for j in range(len(zs) - 1):
            if not found & {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}:
                out.append((round(us[i], 2), round(zs[j], 2)))
    return out


def has_opening(found, columns, rows, need):
    """Whether a rectangle of need = (columns, rows) samples is clear among columns x rows of them."""
    wide, high = need
    for low in range(rows - high + 1):
        run = 0
        for i in range(columns):
            run = 0 if any((i, j) in found for j in range(low, low + high)) else run + 1
            if run >= wide:
                return True
    return False


def shut_skirt_openings(model):
    building = big.loaded(model)
    width, depth = plan(model)[K_SIZE]
    tris = building.triangles(lambda role: False)
    out = []
    for side, length in (("front", width), (BACK, width), ("west", depth), ("east", depth)):
        us, zs = samples(-length / 2 - 0.04, length / 2 + 0.04, HOLE), samples(0.0, SKIRT_TOP - 0.003, HOLE)
        out += [(side, *at) for at in openings_in(covered(side_of(model, tris, side), us, zs), us, zs)]
    return out


def panel_x(model):
    return plan(model)["skirt_panel"] - plan(model)[K_SIZE][0] / 2


def panel_opens(model):
    """Whether, with the panel fallen open, CRAWL_OPENING is clear in the back skirt."""
    building = big.loaded(model)
    tris = building.body + building.wide[PANEL]
    step, middle = 0.02, panel_x(model)
    us, zs = samples(middle - PANEL_X_SPAN, middle + PANEL_X_SPAN, step), samples(0.04, SKIRT_TOP, step)
    found = covered(side_of(model, tris, BACK), us, zs)
    return has_opening(found, len(us), len(zs), tuple(round(v / step) for v in CRAWL_OPENING))


def crawl(model):
    """(the goals, those a crawler gets to from outside through the open panel): a place near each end, between the beams."""
    building = big.loaded(model)
    width, depth = plan(model)[K_SIZE]
    start = (panel_x(model), depth / 2 + 1.1)
    goals = {"west end": (-width / 2 + 2.0, 0.0), "east end": (width / 2 - 2.0, 0.0)}
    xs = [start[0], *[g[0] for g in goals.values()]]
    ys = [start[1], 0.0]
    half = CRAWLER / 2
    lines = (lattice(-width / 2 + half, width / 2 - half, xs), lattice(-depth / 2 + half, depth / 2 + 1.1, ys))
    band = Band(building.body + building.wide[PANEL], CRAWL_LOW, CRAWL_HIGH)
    return set(goals), reached(band, CRAWLER, lines, start, goals)


# ----- light, sight and counts ---------------------------------------------------------------------------------------------
def light_leaks(model):
    """{room: the number of lines of sight from its middle that end on nothing}, the doors shut."""
    building = big.loaded(model)
    tris = ships.shut(*ships.load(model))
    floor = plan(model)[K_GROUND]
    out = {}
    for name, at in building.rooms().items():
        found = ships.escapes((at[0] + 0.0131, at[1] + 0.0077, floor + EYE), tris)
        if found:
            out[name] = (len(found), [tuple(round(c, 2) for c in d) for d in found[:3]])
    return out


def first_hit(tris, origin, target, past=0.01):
    """How far along the line from origin towards target the first triangle is met, or None; looked for up to `past` beyond the target."""
    way = [b - a for a, b in zip(origin, target)]
    length = math.sqrt(sum(v * v for v in way))
    way = [v / length for v in way]
    found = (checks.hit(t, origin, way, length + past) for t in tris)
    return min((d for d in found if d is not None), default=None)


def seen(tris, eye, target, near=0.03):
    """Whether the first thing from the eye towards the target is what is at the target."""
    found = first_hit(tris, eye, target, near)
    return found is not None and abs(found - math.dist(eye, target)) <= near


def within(count, limits):
    return limits[0] <= count <= limits[1]


def rail_at(near, x, y, top):
    """Whether something lies at a rail's height, `top`, or stands higher (a post) over the place x, y."""
    start = (x, y, top + 0.3)
    return any(checks.hit(t, start, (0.0, 0.0, -1.0), 0.33) is not None for t in near((x, y, top), 0.35))


class MobileChecks(house.HouseChecks):
    """The checks of one mobile home: a test module's class gives its id as HOUSE."""

    def has_porch_roof(self, model):
        return bool(plan(model).get("porch", {}).get("roof"))

    def roof_rects(self, model):
        """Over the walls nothing lower than the walls' top, out to the eaves nothing lower than half a metre under it."""
        width, depth = plan(model)[K_SIZE]
        over = plan(model)["roof"]["over"]
        top = plan(model)[K_GROUND] + plan(model)["ceiling"]
        walls = ((-width / 2, width / 2), (-depth / 2, depth / 2))
        eaves = tuple((a - 0.05 - over, b + 0.05 + over) for a, b in walls)
        return [(walls, top + 0.05), (eaves, top - 0.5)]

    def doors(self, building):
        return doors_of(building)

    def test_the_house_is_within_its_limits(self):
        for model, _ in self.houses():
            glass, solid = checks.surfaces(model)
            limits = DOUBLE_LIMITS if "_Double_" in model else SINGLE_LIMITS
            count = len(glass) + len(solid)
            self.assertTrue(within(count, limits), f"{model}: {count} triangles, limits {limits}")
            self.assertLessEqual((MODELS / (model + ".glb")).stat().st_size, house.BYTES, model)

    def test_every_doorway_is_wide_enough_for_the_character(self):
        for model, _ in self.houses():
            found = doorways(model)
            self.assertEqual(2, sum(outside for outside, *_ in found.values()), model)
            for role, (outside, width, _, _) in found.items():
                with self.subTest(model=model, door=role):
                    self.assertGreaterEqual(width, OUTSIDE_WIDE if outside else ROOM_WIDE)

    def test_the_halls_are_wide_between_their_faces(self):
        for model, _ in self.houses():
            for above, least in ((0.03, HALL_WIDE - 2 * BASEBOARD), (1.2, HALL_WIDE)):
                for name, width, places in hall_widths(model, above):
                    with self.subTest(model=model, hall=name, above=above):
                        self.assertGreater(places, 0)
                        self.assertGreaterEqual(width, least - TOLERANCE)

    def test_the_ceilings_are_high(self):
        for model, _ in self.houses():
            heights = checks.columns(checks.body_of(model))
            floor = plan(model)[K_GROUND]
            for room in _rooms_of_plan(model):
                with self.subTest(model=model, room=room[0]):
                    self.assertGreaterEqual(lowest_ceiling(heights, _shifted_rect(model, room), floor), CEILING_MIN - TOLERANCE)

    def test_a_wide_walker_gets_from_the_main_door_to_every_room(self):
        """A square 1.0 x 1.0 (more than the capsule of 0.5 radius) 2.15 high, the doors open. tests/walk.py cannot say this: its cells are 0.1,
        a face takes the cell it lies in and a walker 1.0 wide needs ten free ones, so a doorway clear by 1.02 passes or fails by where it
        falls on the grid. Here each straight leg is the box it sweeps, met with the triangles themselves; the places tried are 0.1 apart and
        the middle of every doorway's clear width, so a found way is a real one."""
        for model, _ in self.houses():
            goals, found = walk_indoors(model)
            self.assertEqual(goals, found, model)

    def test_the_walker_gets_up_the_steps_and_in_through_both_doors(self):
        for model, _ in self.houses():
            for door in (MAIN_DOOR, BACK_DOOR):
                with self.subTest(model=model, door=door):
                    self.assertEqual([], up_the_steps(model, door)[:5])

    def test_one_can_stand_in_the_middle_of_every_room(self):
        for model, _ in self.houses():
            floor = plan(model)[K_GROUND]
            band = Band(big.loaded(model).body, floor + STEP_OVER, floor + STANDING)
            for name, at in big.loaded(model).rooms().items():
                with self.subTest(model=model, room=name):
                    self.assertFalse(band.blocked(square(at[0], at[1], WALKER / 2)))

    def test_the_loose_panel_opens_the_crawl_space(self):
        for model, _ in self.houses():
            self.assertTrue(panel_opens(model), model)
            goals, found = crawl(model)
            self.assertEqual(goals, found, model)

    def test_the_shut_skirt_has_no_opening(self):
        for model, _ in self.houses():
            self.assertEqual([], shut_skirt_openings(model)[:8], model)

    def test_a_deck_rail_runs_from_its_post_to_the_wall(self):
        """Looked down on, a side rail has no gap from the inner face of its corner post to the house."""
        for model, _ in self.houses():
            porch = plan(model).get("porch")
            if not porch:
                continue
            width, depth = plan(model)[K_SIZE]
            top = plan(model)[K_GROUND] + RAIL_TOP
            near = checks.bucketed(checks.body_of(model))
            for x in (min(porch["posts"]), max(porch["posts"])):
                gaps = [b for b in range(int(porch["depth"] * 1000) - 360, 0, -5)
                        if not rail_at(near, x - width / 2, -FACE - b / 1000 - depth / 2, top)]
                with self.subTest(model=model, rail=x):
                    self.assertEqual([], gaps, "mm from the wall")

    def test_a_deck_stair_has_handrails_from_post_to_post(self):
        for model, _ in self.houses():
            porch = plan(model).get("porch")
            if not porch:
                continue
            width, depth = plan(model)[K_SIZE]
            floor = plan(model)[K_GROUND]
            near = checks.bucketed(checks.body_of(model))
            edge = -FACE - porch["depth"] - depth / 2
            for side in (-1, 1):
                x = porch["steps"][0] + side * STAIR_RAIL - width / 2
                gaps = [b for b in range(-140, int(STAIR_FOOT * 1000), 10)
                        if not rail_at(near, x, edge - b / 1000, floor + RAIL_TOP - max(b, 0) / 1000 * floor * 0.8 / STAIR_FOOT)]
                with self.subTest(model=model, side=side):
                    self.assertEqual([], gaps, "mm out from the deck's edge")

    def test_no_light_comes_through_the_shell(self):
        for model, _ in self.houses():
            self.assertEqual({}, light_leaks(model), model)


class WheelChecks:
    """The wheels and the hitch behind the skirt, for a home whose plan has "wheels" (mixed into its MobileChecks class)."""
    AXLE, TRACK, HUB, RADIUS = 0.75, 1.44, 0.108, 0.34        # mobile_ground.py's
    BEHIND = 2.2                                              # the skirt's inner face stands further out than this from the middle

    def wheel_centres(self, model):
        first = plan(model)["wheels"] - plan(model)[K_SIZE][0] / 2
        return [(first + k * self.AXLE, side * self.TRACK, self.RADIUS) for k in range(2) for side in (-1, 1)]

    def hitch_points(self, model):
        x = -plan(model)[K_SIZE][0] / 2 + 0.02                # the coupler's outer end
        return [(x, 0.0, 0.5)]

    def test_wheels_and_hitch_are_there(self):
        body = big.loaded(self.HOUSE).body
        for x, y, z in self.wheel_centres(self.HOUSE):
            side = math.copysign(1.0, y)
            face = (x, y + side * self.HUB, z)
            self.assertTrue(seen(body, (x, side * 2.0, z), face), f"no wheel at {x:.2f}, {y:.2f}")
        for x, _, z in self.hitch_points(self.HOUSE):
            self.assertTrue(seen(body, (x + 0.09, -1.0, z), (x + 0.09, -0.07, z)), "no coupler")

    def test_they_are_hidden_with_the_panel_shut(self):
        tris = big.loaded(self.HOUSE).triangles(lambda role: False)
        eyes = [(x, way * 6.0, z) for x in (-2.0, 1.9, 4.0) for way in (-1, 1) for z in (0.2, 1.2, 2.5)]
        eyes += [(-10.0, y, z) for y in (-1.0, 0.0, 1.0) for z in (0.2, 1.2)]
        targets = [(x, y + math.copysign(self.HUB, y), z) for x, y, z in self.wheel_centres(self.HOUSE)] + self.hitch_points(self.HOUSE)
        found = [(eye, at) for eye in eyes for at in targets if seen(tris, eye, at)]
        self.assertEqual([], found[:5])

    def test_a_wheel_is_seen_with_the_panel_off(self):
        """The hitch lies 8 m from the opening, under the other end: it is looked for in the crawl space above, not from outside."""
        body = big.loaded(self.HOUSE).body
        middle = panel_x(self.HOUSE)
        found = [at for at in self.wheel_centres(self.HOUSE) if at[1] > 0 and abs(at[0] - middle) < 0.9
                 and any(seen(body, (at[0] + d, 5.0, at[2]), (at[0] + d, at[1] + self.HUB, at[2])) for d in (-0.1, 0.0, 0.1))]
        self.assertTrue(found)
