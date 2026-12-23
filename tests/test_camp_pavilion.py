"""The picnic pavilion with its real tables: a walker 1 m wide comes in between any two posts and passes between the rows, nothing overhead
is low, every brace ends in a timber, and the fire is an option (brief: docs/assets/briefs/campground-buildings.md)."""
import functools
import itertools
import json
import math
import unittest

from tests import building_checks as checks
from tests import inworkers
from tests import test_big_buildings as big
from tests import test_nature
from tests import test_paints
from tests import walk
from tests.test_camp_cabin import capsule, firewood_foot, lies_on, looked
from tests.test_camp_lookout import cross, ends, sloped
from tests.test_outdoor_doors import MODELS

MODEL = "GB_Pavilion_01"
TABLE = "CP_PicnicTable_01"
FLOOR = 0.05
POSTS_X, POST_Y = (-5.2, -1.73, 1.73, 5.2), 3.55
COLUMNS = (-3.47, 0.0, 3.47)            # the middles of the tables
AISLE, PIER_GAP, FIRE_GAP = 1.2, 1.15, 1.2
HEAD = 2.3
HEARTH_TOP = 0.35                       # the floor of the two fireboxes
HEARTH = (5.05, 0.0, FLOOR)             # the spot before the fireplace
NARROW_ROWS = 1.15                      # rows this far from the middle leave less than a walker's width
# between every two posts that have a way between them: the long sides, the west end, the two sides of the fireplace
STARTS = (*[(x, y, 0.0) for x, y in itertools.product(COLUMNS, (-4.8, 4.8))], (-6.5, 0.0, 0.0), (7.6, -2.2, 0.0), (7.6, 2.2, 0.0))


@functools.lru_cache(maxsize=None)
def table_model():
    glass, solid = checks.surfaces(TABLE)
    return tuple(glass + solid)


def tables(rows=None):
    """The triangles of a real table in each slot; rows: put them this far from the middle instead."""
    out = []
    for name, slot in big.loaded(MODEL).slots.items():
        x, y, z = slot["position"]
        y = y if rows is None else math.copysign(rows, y)
        out.append((name, [tuple((p[0] + x, p[1] + y, p[2] + z) for p in tri) for tri in table_model()]))
    return out


def rect(tris):
    """((x0, x1), (y0, y1)) of the triangles."""
    return tuple((min(p[k] for t in tris for p in t), max(p[k] for t in tris for p in t)) for k in (0, 1))


def apart(a, b):
    """The distance between two rectangles of the plan."""
    return math.hypot(*(max(a[k][0] - b[k][1], b[k][0] - a[k][1], 0.0) for k in (0, 1)))


def gaps(rows=None):
    """(the aisle between the rows, the least room between a table and a stone pier, the least between a table and the fireplace)."""
    body = big.loaded(MODEL).body
    boards = [rect(tris) for _, tris in tables(rows)]
    aisle = min(y[0] for _, y in boards if y[0] > 0) - max(y[1] for _, y in boards if y[1] < 0)
    piers = []
    for x, y in itertools.product(POSTS_X, (-POST_Y, POST_Y)):
        stones = [t for t in body if all(abs(p[0] - x) < 0.4 and abs(p[1] - y) < 0.4 and FLOOR + 0.01 < p[2] < 0.7 for p in t)]
        piers.append(rect(stones))
    hearth = min(p[0] for t in body for p in t if p[0] > 5.4 and abs(p[1]) < 1.0 and 0.1 < p[2] < 2.0)
    return aisle, min(apart(t, p) for t in boards for p in piers), hearth - max(x[1] for x, _ in boards)


def reached(rows=None):
    """{where the walker starts: the spots it gets to}: before the fireplace and the middle of the aisle at each table."""
    spots = [HEARTH, *[(x, 0.0, FLOOR) for x in COLUMNS]]
    with capsule():
        grid = walk.Grid([*big.loaded(MODEL).body, *[t for _, tris in tables(rows) for t in tris]]).plus([]).index()
        out = {}
        for start in STARTS:
            found = grid.flood(start)
            out[start] = [spot for spot in spots if grid.reaches(found, spot, level=walk.ON_FLOOR)]
    return out


def narrow():
    return reached(NARROW_ROWS)


def solids():
    """The closed solids of the model: [(colour name, corners, triangles)], z up."""
    triangles, cells = test_nature.coloured(MODELS / (MODEL + ".glb"))
    boss, rows = {}, []

    def find(k):
        while boss.setdefault(k, k) != k:
            boss[k] = boss[boss[k]]
            k = boss[k]
        return k
    for tri, (column, row) in zip(triangles, cells):
        colour = test_paints.ENTRIES[row * 16 + column][0]
        here = [(x, -z, y) for x, y, z in tri]
        keys = [(colour, *(round(v, 3) for v in p)) for p in here]
        for other in keys[1:]:
            boss[find(other)] = find(keys[0])
        rows.append((keys[0], here))
    out = {}
    for key, tri in rows:
        out.setdefault(find(key), []).append(tri)
    return [(root[0], sorted({tuple(round(v, 3) for v in p) for t in tris for p in t}), tris) for root, tris in out.items()]


def lowest_overhead(pieces):
    """The height over the floor of the lowest thing that hangs or spans overhead (the fireplace and its chimney stand on the ground, and
    the switch box is on its post, at hand height)."""
    at = json.loads((MODELS / (MODEL + ".interactions.json")).read_text(encoding="utf-8"))["emitters"]["Switch_Pavilion"]["position"]
    return min(min(p[2] for p in corners) for _, corners, _ in pieces
               if min(p[2] for p in corners) > 1.0 and min(p[0] for p in corners) < 5.5 and any(math.dist(p, at) > 0.1 for p in corners)) - FLOOR


def within(point, tris, slack=0.02):
    """Whether the point lies in the convex solid of these triangles."""
    centre = [sum(p[k] for t in tris for p in t) / (3 * len(tris)) for k in range(3)]
    for a, b, c in tris:
        normal = cross(*[[q[k] - a[k] for k in range(3)] for q in (b, c)])
        length = math.hypot(*normal)
        if length < 1e-9:
            continue
        side = 1 if sum(n * (m - v) for n, m, v in zip(normal, centre, a)) < 0 else -1
        if side * sum(n * (q - v) for n, q, v in zip(normal, point, a)) / length > slack:
            return False
    return True


def loose_ends():
    """(how many braces and struts were checked, [the ends that are in no other piece])."""
    pieces = solids()
    checked, loose = 0, []
    for colour, corners, _ in pieces:
        if colour != "wood_dark" or len(corners) != 8:
            continue
        (a, _), (b, _) = ends(corners)
        if sloped(a, b):
            checked += 1
            loose += [tuple(round(v, 2) for v in end) for end in (a, b)
                      if not any(other != corners and within(end, tris) for _, other, tris in pieces)]
    return checked, loose


def flicker():
    return checks.flickering(MODEL)[:8]


@functools.lru_cache(maxsize=None)
def looks():
    """The slow looks, side by side in worker processes."""
    inworkers.WORKERS = min(8, inworkers.WORKERS)
    works = (flicker, reached, narrow, loose_ends)
    return dict(zip(works, inworkers.each(looked, works)))


class Pavilion(unittest.TestCase):
    def test_the_walker_reaches_the_fireplace_and_the_aisle_from_every_side(self):
        for start, spots in looks()[reached].items():
            with self.subTest(start):
                self.assertEqual(4, len(spots), spots)

    def test_the_walking_check_catches_a_narrow_aisle(self):
        for start, spots in looks()[narrow].items():
            with self.subTest(start):
                self.assertNotIn((COLUMNS[1], 0.0, FLOOR), spots)

    def test_the_gaps_between_tables_piers_and_fireplace(self):
        aisle, pier, hearth = gaps()
        self.assertGreaterEqual(aisle, AISLE)
        self.assertGreaterEqual(pier, PIER_GAP)
        self.assertGreaterEqual(hearth, FIRE_GAP)
        self.assertLess(gaps(NARROW_ROWS)[0], 1.0)

    def test_nothing_overhead_is_low(self):
        pieces = solids()
        self.assertGreaterEqual(lowest_overhead(pieces), HEAD)
        bar = ("wood_dark", [(0.0, 0.0, 2.2), (1.0, 0.1, 2.3)], [])
        self.assertLess(lowest_overhead([*pieces, bar]), HEAD)

    def test_every_brace_and_strut_ends_in_a_timber(self):
        checked, loose = looks()[loose_ends]
        self.assertEqual([], loose)
        self.assertEqual(28, checked)               # 12 along the plates, 8 to the ties, 8 struts

    def test_the_flames_are_an_option_hidden_at_first(self):
        fire = big.manifest_entry(MODEL)["options"][0]
        self.assertEqual(("Fire", "Out", ["Out", "Burning"]), (fire["name"], fire["default"], [c["name"] for c in fire["choices"]]))
        emitters = json.loads((MODELS / (MODEL + ".interactions.json")).read_text(encoding="utf-8"))["emitters"]
        for name in ("Light_Fire1", "Light_Fire2"):
            self.assertEqual(["Fire", "Burning"], emitters[name]["option"])

    def test_the_firewood_lies_on_the_hearth(self):
        """The logs are there with the fire out and burning alike."""
        foot = firewood_foot(MODEL)
        self.assertTrue(lies_on(foot, HEARTH_TOP), foot)
        self.assertFalse(lies_on(HEARTH_TOP + 0.017, HEARTH_TOP))

    def test_each_table_slot_takes_the_real_table_as_it_faces(self):
        (x0, x1), (y0, y1) = rect(table_model())
        for name, slot in big.loaded(MODEL).slots.items():
            with self.subTest(name):
                self.assertEqual(0, slot["facing"])
                self.assertAlmostEqual(x1 - x0, slot["size"][0], delta=0.01)
                self.assertAlmostEqual(y1 - y0, slot["size"][1], delta=0.01)

    def test_no_two_colours_lie_in_one_plane(self):
        self.assertEqual([], looks()[flicker])

    def test_it_is_within_its_budget(self):
        glass, solid = checks.surfaces(MODEL)
        self.assertLessEqual(len(glass) + len(solid), 6000)
