"""The campground washhouse: a walker 1 m wide gets into every stall and shower, the doors are wide and swing free, there is room to pass an
open one, and nothing of the stalls shows from outside (brief: docs/assets/briefs/campground-buildings.md)."""
import functools
import itertools
import math
import unittest

from tests import building_checks as checks
from tests import house_checks
from tests import inworkers
from tests import test_big_buildings as big
from tests import walk
from tests.test_camp_cabin import capsule, looked
from tests.test_camp_lookout import bucketed, inside, overlaps

MODEL = "GB_Bathhouse_01"
FLOOR = 0.05
HALF_W, HALF_D, WALL = 6.7, 3.8, 0.15
FRONT, LEAF, JAMB = 4.79, 1.25, 0.13
STARTS = (-1.05, 0.51, 2.07)             # where the stalls begin along y
SHOWERS = ((0.61, 2.08), (2.18, 3.65))
ENTRANCE = 4.15
HALVES = (("Men", -1), ("Women", 1))
STALL_DOORS = [(f"Door{who}{n}", way, a) for who, way in HALVES for n, a in enumerate(STARTS, 1)]
STEP_MAX = 0.2


def places():
    """{name: (x, y, z)} of where the walker should get to."""
    out = {"utility": (0.0, 0.0, FLOOR)}
    for who, way in HALVES:
        out[f"{who} hall"] = (way * 3.4, -2.0, FLOOR)
        for n, a in enumerate(STARTS, 1):
            out[f"Door{who}{n}"] = (way * 5.6, a + 0.76, FLOOR)
        for n, (a, b) in enumerate(SHOWERS, 1):
            out[f"{who} shower {n}"] = (way * 1.6, (a + b) / 2, FLOOR)
    return out


def reached():
    """{the door left shut, "" none: the places the walker gets to from the porch}."""
    house = big.loaded(MODEL)
    out = {}
    with capsule():
        still = walk.Grid(house.body).plus([]).index()
        for shut in ("", *[door for door, _, _ in STALL_DOORS]):
            grid = still.plus(house.triangles(lambda role, shut=shut: role != shut)[len(house.body):])
            found = grid.flood((0.0, -4.6, FLOOR))
            out[shut] = {name for name, at in places().items() if grid.reaches(found, at, level=walk.ON_FLOOR)}
    return out


def openings():
    """{doorway: (axis, line, thick, from, to, floor, head)}: 1.2 wide, at the middle of its frame."""
    out = {f"{who} entrance": ("x", WALL / 2 - HALF_D, WALL, way * ENTRANCE - 0.6, way * ENTRANCE + 0.6, FLOOR, 2.2)
           for who, way in HALVES}
    out["utility"] = ("x", HALF_D - WALL / 2, WALL, -0.6, 0.6, FLOOR, 2.2)
    for door, way, a in STALL_DOORS:
        middle = a + JAMB + 0.04 + 0.6
        out[door] = ("y", way * (FRONT + 0.02), 0.04, middle - 0.6, middle + 0.6, FLOOR, 2.2)
    return out


def doorways():
    """{doorway: whether it is clear somewhere within 8 cm of its middle}, every leaf open."""
    near = checks.bucketed(big.loaded(MODEL).triangles(lambda role: True))
    return {name: any(not checks._block(near, (axis, line, thick, low + k / 100, high + k / 100, floor, head)) for k in range(-8, 9))
            for name, (axis, line, thick, low, high, floor, head) in openings().items()}


def leaf_boxes(door, way):
    """The leaf and its handle as boxes from the hinge: what has to swing free."""
    if door == "DoorUtility":
        return (((0.004, 1.285), (-0.045, 0.0), (0.006, 2.23)),)
    leaf, handle = (0.004, 0.034), (-0.028, 0.062)
    if way < 0:
        leaf, handle = (-0.034, -0.004), (-0.062, 0.028)
    return ((leaf, (0.0, LEAF), (0.27, 1.93)), (handle, (1.12, 1.17), (0.98, 1.04)))


def turned(tri, pivot, angle):
    """The triangle as the door sees it once it has turned by `angle`."""
    cos, sin = math.cos(angle), math.sin(angle)
    return [((p[0] - pivot[0]) * cos + (p[1] - pivot[1]) * sin, (p[1] - pivot[1]) * cos - (p[0] - pivot[0]) * sin, p[2] - pivot[2])
            for p in tri]


def swings():
    """[(door, degrees)] where the leaf or its handle runs into anything, every 5 degrees; the other doors shut and open."""
    house = big.loaded(MODEL)
    out = []
    for door, way in [*[(d, w) for d, w, _ in STALL_DOORS], ("DoorUtility", 1)]:
        pivot, limit = house.spec[door]["pivot"], house.spec[door]["limit"]
        others = [t for role in house.parts if role != door for t in (*house.shut[role], *house.wide[role])]
        around = [t for t in (*house.body, *others) if all(min(abs(p[k] - pivot[k]) for p in t) < 1.6 for k in (0, 1))]
        for step in range(19):
            angle = math.radians(limit) * step / 18
            local = [turned(t, pivot, angle) for t in around]
            for box in leaf_boxes(door, way):
                if any(overlaps(t, [(low + 0.003, high - 0.003) for low, high in box]) for t in local):
                    out.append((door, step * 5))
                    break
    return out


def peeps():
    """[(eye, target)]: the looks from outside that get to the inside of a stall or a shower (the right half; the left mirrors it)."""
    house = big.loaded(MODEL)
    near = checks.bucketed(house.triangles(lambda role: False), 1.0)
    eyes = [*itertools.product((0.3, 1.6, 6.3, 7.6), (-4.2, -5.0), (1.2, 1.65)),
            *itertools.product((0.0, 2.0, 3.4, 4.2, 5.0, 6.4, 8.0, 11.0), (-6.5, -10.0), (1.2, 1.65))]
    targets = [*[(5.6, a + 0.76, z) for a in STARTS for z in (0.9, 1.6)], *[(1.6, (a + b) / 2, z) for a, b in SHOWERS for z in (0.9, 1.6)]]
    return [(eye, target) for eye, target in itertools.product(eyes, targets) if not hidden(near, eye, target)]


def hidden(near, eye, target):
    way = [b - a for a, b in zip(eye, target)]
    steps = int(math.dist(eye, target) / 0.8) + 1
    seen = set()
    for n in range(steps + 1):
        at = [a + w * n / steps for a, w in zip(eye, way)]
        for tri in near(at, 0.45) - seen:
            if checks.hit(tri, eye, way, 1.0) is not None:
                return True
            seen.add(tri)
    return False


def beside():
    """[(door, what stands there)] in the 1.1 m strip past each stall door's tip, open, along the whole row of stalls."""
    near = bucketed(big.loaded(MODEL).triangles(lambda role: True))
    tip = FRONT - LEAF - 0.02
    out = []
    for door, way, _ in STALL_DOORS:
        strip = tuple(sorted((way * (tip - 1.1), way * tip)))
        found = inside(near, (strip, (-1.07, 3.65), (FLOOR + 0.05, 2.0)))
        if found:
            out.append((door, found[:2]))
    return out


def flicker():
    return checks.flickering(MODEL)[:8]


@functools.lru_cache(maxsize=None)
def looks():
    """The slow looks, side by side in worker processes."""
    inworkers.WORKERS = min(8, inworkers.WORKERS)
    works = (flicker, reached, doorways, swings, peeps, beside)
    return dict(zip(works, inworkers.each(looked, works)))


class Bathhouse(unittest.TestCase):
    def test_the_walker_gets_into_every_stall_and_shower(self):
        self.assertEqual(set(places()), looks()[reached][""])

    def test_a_shut_stall_door_shuts_its_stall(self):
        for door, _, _ in STALL_DOORS:
            with self.subTest(door):
                self.assertEqual(set(places()) - {door}, looks()[reached][door])

    def test_every_doorway_is_clear_with_its_leaf_open(self):
        """1.20 wide and 2.20 high: the entrances, the utility door and the stall doors."""
        for name, fits in looks()[doorways].items():
            with self.subTest(name):
                self.assertTrue(fits)

    def test_every_door_swings_free(self):
        self.assertEqual([], looks()[swings][:8])

    def test_there_is_room_to_pass_an_open_stall_door(self):
        self.assertEqual([], looks()[beside])

    def test_nothing_of_the_stalls_shows_from_outside(self):
        self.assertEqual([], looks()[peeps][:8])

    def test_every_room_has_a_floor_and_a_ceiling(self):
        self.assertEqual([], checks.uncovered_rooms(MODEL, house_checks.rooms_of(MODEL))[:8])

    def test_the_roof_has_no_holes(self):
        porches = [(tuple(sorted((way * 2.4, way * 5.9))), (-5.6, -HALF_D)) for _, way in HALVES]
        for rect, lowest in [(((-HALF_W, HALF_W), (-HALF_D, HALF_D)), 2.8), *[(porch, 2.4) for porch in porches]]:
            self.assertEqual([], checks.roof_holes(MODEL, rect, lowest)[:8])

    def test_the_windows_are_see_through(self):
        self.assertEqual([], checks.blind_panes(MODEL))

    def test_no_two_colours_lie_in_one_plane(self):
        self.assertEqual([], looks()[flicker])

    def test_no_step_is_higher_than_a_stride(self):
        heights = checks.columns(checks.body_of(MODEL))
        for x in (-ENTRANCE, ENTRANCE):
            last = 0.0
            for n in range(226):
                here = max((h for h, level in heights(x + 0.003, -7.0 + 0.02 * n) if level > 0.99 and h < 1.0), default=0.0)
                self.assertLessEqual(abs(here - last), STEP_MAX)
                last = here
            self.assertAlmostEqual(FLOOR, last, delta=0.01)

    def test_it_is_within_its_budget(self):
        self.assertLessEqual(len(big.loaded(MODEL).triangles(lambda role: False)), 16000)
