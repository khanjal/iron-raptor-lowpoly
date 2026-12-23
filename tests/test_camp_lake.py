"""The campground's lake gear: the canoe's lines, skin, seats and places, the same canoe on its logs, and the ramp with its dock and
riprap (brief: docs/assets/briefs/campground-lake.md)."""
import functools
import unittest

from tests import building_checks as checks
from tests import test_big_buildings as big
from tests import test_nature
from tests import test_paints
from tests.test_camp_lookout import bounded, overlaps
from tests.test_outdoor_doors import MODELS

CANOE, STORED, RAMP = "CP_Canoe_01", "CP_CanoeStored_01", "CP_BoatRamp_01"
CEILINGS = {CANOE: 1200, STORED: 1500, RAMP: 3500}
HULL, INSIDE, TRIM, WOOD, LOG, PILE = "roof_green", "tan_uniform", "wood_dark", "teddy", "wood_light", "wood_dark"
STONES, PLANKS = ("rock", "fur_grey"), ("teddy", "wood_grey")
PILE_ENDS, SLAB, CLEAT = {PILE, "hair_blond"}, "office_grey", {"metal_dark"}
LOGS_AT = 1.3
CLEAR = 0.03
WIDE, DOCK_X, HEAD = 2.25, (2.75, 4.25), -2.0


@functools.lru_cache(maxsize=None)
def coloured(model):
    """((swatch name, triangle), ...) of a model, z up."""
    triangles, cells = test_nature.coloured(MODELS / (model + ".glb"))
    return tuple((test_paints.ENTRIES[row * 16 + column][0], tuple((x, -z, y) for x, y, z in tri))
                 for tri, (column, row) in zip(triangles, cells))


def of(model, *names):
    return [tri for name, tri in coloured(model) if name in names]


@functools.lru_cache(maxsize=None)
def shells(model):
    """[(its swatches, its triangles)] of the separate solids."""
    welded = test_nature.welded([tri for _, tri in coloured(model)])
    colour_of = dict(zip(welded, (name for name, _ in coloured(model))))
    return [({colour_of[tri] for tri in part}, part) for part in test_nature.solids(welded)]


def span(tris, axis):
    values = [p[axis] for tri in tris for p in tri]
    return min(values), max(values)


def slice_of(tris, x, half=0.02):
    """The points of the triangles within `half` of x."""
    return [p for tri in tris for p in bounded(tri, [(0, x - half, x + half)])]


def moved(tris, by):
    return [tuple(tuple(p[k] + by[k] for k in range(3)) for p in tri) for tri in tris]


def level_fault(tris):
    """How much higher one end of the keel lies than the other, 1.5 from the middle."""
    return abs(min(p[2] for p in slice_of(tris, 1.5)) - min(p[2] for p in slice_of(tris, -1.5)))


def log_gap(rails, logs, x):
    """How far the gunwales are over the log at x (negative: into it)."""
    return min(p[2] for p in slice_of(rails, x)) - max(p[2] for p in slice_of(logs, x))


def wall(tris, x, z):
    """The thickness of each wall that a line across the boat at (x, z) meets, from the outside to the inside."""
    hits = sorted(t * 2.0 for t in (checks.hit(tri, (x, -1.0, z), (0.0, 2.0, 0.0), 1.0) for tri in tris) if t is not None)
    return [round(b - a, 4) for a, b in zip(hits[::2], hits[1::2])] if len(hits) == 4 else []


def hangers():
    """The four straps of each seat: the short upright solids of the trim."""
    return [part for names, part in shells(CANOE) if names == {TRIM} and span(part, 0)[1] - span(part, 0)[0] < 0.028
            and span(part, 2)[1] - span(part, 2)[0] > 0.05]


def unheld(straps):
    """The straps that do not touch both a gunwale and a seat's bar."""
    rails = [test_nature.Solid(part) for names, part in shells(CANOE) if names == {TRIM} and span(part, 0)[1] - span(part, 0)[0] > 4]
    bars = [test_nature.Solid(part) for names, part in shells(CANOE) if names == {WOOD}]
    return [part for part in straps if not all(any(test_nature.touches(test_nature.Solid(part), other) for other in group)
                                              for group in (rails, bars))]


def in_box(tris, box):
    return [tri for tri in tris if overlaps(tri, box)]


def declared(slot):
    """The box a slot declares: its position is the middle of its bottom, its size is along the model's axes; less 1 mm all round,
    so that what only touches it is not in it."""
    (x, y, z), (long, wide, high) = slot["position"], slot["size"]
    return (x - long / 2 + 0.001, x + long / 2 - 0.001), (y - wide / 2 + 0.001, y + wide / 2 - 0.001), (z + 0.001, z + high)


def paddle_at(slot, sink=0.0):
    """The real paddle's triangles, lying in its slot."""
    glass, solid = checks.surfaces("CP_Paddle_01")
    x, y, z = slot["position"]
    return moved(glass + solid, (x, y, z - sink))


def paddle_in_hull(slot, sink=0.0):
    """The canoe's triangles that run into the box of the paddle's parts, each part on its own."""
    tris = [tri for _, tri in coloured(CANOE)]
    parts = test_nature.solids(test_nature.welded(paddle_at(slot, sink)))
    return [tri for part in parts for tri in in_box(tris, [(low + 0.001, high - 0.001) for low, high in (span(part, k) for k in range(3))])]


def samples(tris, step):
    """Points (x, y) under which or over which to measure: a grid, and every corner just inside its triangle."""
    (x0, x1), (y0, y1) = span(tris, 0), span(tris, 1)
    grid = [(x0 + step * i, y0 + step * j) for i in range(int((x1 - x0) / step) + 1) for j in range(int((y1 - y0) / step) + 1)]
    corners = [tuple(p[k] + 0.001 * (sum(q[k] for q in tri) / 3 - p[k]) for k in range(2)) for tri in tris for p in tri]
    return grid + [(x, y) for x, y in corners if x0 <= x <= x1 and y0 <= y <= y1]


def rest_gap(slot, sink=0.0):
    """The smallest height of the real paddle's underside over the canoe's floor and ribs, measured straight up (negative: into them)."""
    paddle = paddle_at(slot, sink)
    under, floor = checks.columns(paddle, 0.1), checks.columns([tri for _, tri in coloured(CANOE) if span([tri], 2)[1] < 0.2], 0.1)
    gaps = []
    for x, y in samples(paddle, 0.004):
        low = under(x, y)
        below = [h for h, _ in floor(x, y) if h < slot["position"][2] + 0.03]
        if low and below:
            gaps.append(low[0][0] - max(below))
    return min(gaps)


def surface(y):
    """The ramp's top at y: 13 % down from the head."""
    return 0.0 if y >= HEAD else 0.13 * (y - HEAD)


def rises(tris):
    """The greatest step of the way from the head onto the dock, every 2 cm."""
    heights = checks.columns(tris)
    last, worst = 0.0, 0.0
    for n in range(151):
        here = max((h for d in (-0.012, 0.0, 0.012) for h, level in heights(3.5031, -1.0 - 0.02 * n + d)      # over the planks' joints
                    if level > 0.99 and h < 0.5), default=-9.0)
        worst, last = max(worst, abs(here - last)), here
    return worst


def piles():
    return [part for names, part in shells(RAMP) if names == PILE_ENDS]          # round, with sawn ends


def short_piles(found, lift=0.0):
    """The piles that stop over the slab's underside, which is the bed."""
    return [part for part in found if span(part, 2)[0] + lift > surface(sum(span(part, 1)) / 2) - 0.25]


def stones():
    return [part for names, part in shells(RAMP) if names <= set(STONES)]


def unbedded(found, lift=0.0):
    """The stones that hang over the bed: their lowest point above the ramp's height there."""
    return [part for part in found if span(part, 2)[0] + lift > surface(sum(span(part, 1)) / 2) + 0.03]


def unjoined(raised=(), by=0.0):
    """The parts, stones aside, that no chain of touching parts joins to the slab or to a pile standing in the bed. The parts whose
    swatches are in `raised` are lifted by `by` first (the controls)."""
    parts = [(names, moved(part, (0.0, 0.0, by if names in raised else 0.0))) for names, part in shells(RAMP) if not names <= set(STONES)]
    solids = [test_nature.Solid(part) for _, part in parts]
    joined = [i for i, (names, part) in enumerate(parts) if SLAB in names or (PILE_ENDS == names and not short_piles([part]))]
    left = set(range(len(parts))) - set(joined)
    while joined:
        one = joined.pop()
        near = {i for i in left if test_nature.touches(solids[one], solids[i]) or test_nature.touches(solids[i], solids[one])}
        left -= near
        joined += near
    return [parts[i][0] for i in sorted(left)]


def cleats():
    """(the solids of the cleats on the dock's side by the ramp, those on its far side)."""
    found = [part for names, part in shells(RAMP) if names == CLEAT]
    middle = sum(DOCK_X) / 2
    return [p for p in found if span(p, 0)[1] < middle], [p for p in found if span(p, 0)[0] > middle]


def walk_between(near, far):
    """The clear way across the dock between its two sides' cleats."""
    return min(span(part, 0)[0] for part in far) - max(span(part, 0)[1] for part in near)


def stray(found, by=0.0):
    """The stones that lie on the ramp or past the dock's side; `by` moves them across first (the control)."""
    out = []
    for part in found:
        xs = [p[0] + by for tri in part for p in tri]
        on_ramp = min(abs(x) for x in xs) < WIDE or min(xs) < 0 < max(xs)
        under_dock = max(xs) > DOCK_X[0] - 0.05 or (min(xs) > 0 and span(part, 1)[1] > HEAD)
        if on_ramp or under_dock:
            out.append(part)
    return out


class Canoe(unittest.TestCase):
    def test_its_size(self):
        tris = [tri for _, tri in coloured(CANOE)]
        self.assertAlmostEqual(4.9, span(tris, 0)[1] - span(tris, 0)[0], delta=0.03)
        self.assertAlmostEqual(0.9, span(of(CANOE, HULL), 1)[1] - span(of(CANOE, HULL), 1)[0], delta=0.03)
        self.assertAlmostEqual(0.36, max(p[2] for p in slice_of(of(CANOE, TRIM), 0.0)), delta=0.03)
        self.assertAlmostEqual(0.54, span(of(CANOE, TRIM), 2)[1], delta=0.03)

    def test_it_rests_level_on_the_ground(self):
        hull = of(CANOE, HULL)
        self.assertAlmostEqual(0.0, span(hull, 2)[0], delta=0.002)
        self.assertLess(level_fault(hull), 0.003)
        tilted = [tuple((p[0], p[1], p[2] + 0.02 * p[0]) for p in tri) for tri in hull]
        self.assertGreater(level_fault(tilted), 0.03)

    def test_the_hull_is_closed_and_has_a_thickness(self):
        closed = [part for names, part in shells(CANOE) if HULL in names]
        self.assertEqual(1, len(closed))
        self.assertEqual([], test_nature.surface_faults(closed))
        for x in (-1.0, 0.3, 1.6):
            with self.subTest(x):
                found = wall(closed[0], x, 0.2)
                self.assertEqual(2, len(found))
                self.assertTrue(all(0.015 < t < 0.04 for t in found), found)
        self.assertEqual([], wall(of(CANOE, HULL), 0.3, 0.2))          # the control: the outer skin alone

    def test_the_seats_hang_from_the_gunwales(self):
        straps = hangers()
        self.assertEqual(8, len(straps))
        self.assertEqual([], unheld(straps))
        self.assertEqual(8, len(unheld([moved(part, (0.0, 0.0, -0.08)) for part in straps])))

    def test_a_person_fits_on_each_seat(self):
        slots = big.slots_of(CANOE)
        tris = [tri for _, tri in coloured(CANOE)]
        for name in ("Seat1", "Seat2"):
            with self.subTest(name):
                slot = slots[name]
                x, y, z = slot["position"]
                self.assertEqual(90, slot["facing"])                    # to the bow
                self.assertGreaterEqual(slot["size"][1], 0.38)          # room for the hips
                self.assertEqual([], in_box(tris, declared(slot)))
                self.assertTrue(in_box(tris, declared({**slot, "position": (x, y, z - 0.02)})))      # the control: down into the seat
                long, _, high = slot["size"]
                self.assertTrue(in_box(tris, declared({**slot, "size": (long, 0.7, high)})))         # the control: into the gunwales

    def test_the_paddles_rest_on_the_ribs(self):
        slots = big.slots_of(CANOE)
        for name in ("Paddle1", "Paddle2"):
            with self.subTest(name):
                self.assertEqual(0, slots[name]["facing"])
                self.assertEqual([], paddle_in_hull(slots[name]))
                self.assertTrue(paddle_in_hull(slots[name], 0.04))
                gap = rest_gap(slots[name])
                self.assertTrue(0.0 <= gap <= 0.002, gap)
                self.assertGreater(rest_gap(slots[name], -0.015), 0.002)    # the control: held up
                self.assertLess(rest_gap(slots[name], 0.01), 0.0)           # the control: pushed down


class Stored(unittest.TestCase):
    def test_the_gunwales_rest_on_both_logs(self):
        rails, logs = of(STORED, TRIM), of(STORED, LOG)
        for x in (-LOGS_AT, LOGS_AT):
            with self.subTest(x):
                self.assertTrue(-0.015 <= log_gap(rails, logs, x) <= 0.002, log_gap(rails, logs, x))
                self.assertGreater(log_gap(rails, moved(logs, (0.0, 0.0, -0.03)), x), 0.002)

    def test_the_boat_hangs_clear_of_the_ground(self):
        boat = of(STORED, HULL, INSIDE, TRIM)
        self.assertGreaterEqual(span(boat, 2)[0], CLEAR)
        self.assertLess(span(moved(boat, (0.0, 0.0, -0.01)), 2)[0], CLEAR)     # the control: let down a centimetre


class Ramp(unittest.TestCase):
    def test_the_ramp_ends_under_the_water(self):
        self.assertAlmostEqual(-1.3, min(p[2] for p in slice_of(of(RAMP, "office_grey"), 0.0, 0.5)) + 0.25, delta=0.01)

    def test_the_dock_is_level_and_a_step_from_the_head(self):
        boards = [part for names, part in shells(RAMP) if names <= set(PLANKS)]
        self.assertEqual({-0.25, -0.125}, {round(span(part, 2)[1], 3) for part in boards})
        walked = [tri for _, tri in coloured(RAMP)]
        self.assertLessEqual(rises(walked), 0.2)
        without = [tri for part in (p for _, p in shells(RAMP) if round(span(p, 2)[1], 3) != -0.125) for tri in part]
        self.assertGreater(rises(without), 0.2)

    def test_the_walk_between_the_cleats_is_wide(self):
        near, far = cleats()
        self.assertEqual((4, 4), (len(near), len(far)))                     # two cleats a side, each of two solids
        self.assertGreaterEqual(walk_between(near, far), 1.2)
        self.assertLess(walk_between([moved(part, (0.05, 0.0, 0.0)) for part in near], far), 1.2)
        boards = [test_nature.Solid(part) for names, part in shells(RAMP) if names <= set(PLANKS)]
        bases = [part for part in near + far if span(part, 2)[0] < -0.249]
        self.assertEqual(4, len(bases))
        self.assertTrue(all(any(test_nature.touches(test_nature.Solid(part), board) for board in boards) for part in bases))

    def test_the_piles_reach_the_bed(self):
        found = piles()
        self.assertEqual(10, len(found))
        self.assertEqual([], short_piles(found))
        self.assertEqual(10, len(short_piles(found, 0.3)))

    def test_no_stone_lies_on_the_ramp_or_the_dock(self):
        found = stones()
        self.assertGreater(len(found), 50)
        self.assertEqual([], stray(found))
        self.assertTrue(stray(found, 0.3))

    def test_the_stones_are_bedded_and_the_rest_is_joined(self):
        self.assertEqual([], unbedded(stones()))
        self.assertTrue(unbedded(stones(), 0.3))
        self.assertEqual([], unjoined())
        self.assertEqual([CLEAT] * 8, unjoined([CLEAT], 0.05))                    # all four cleats, each of two solids
        self.assertEqual(24 + 11 + 8 + 3, len(unjoined([{name} for name in PLANKS], 0.05)))     # the boards, and the cleats and bumpers they carry


class All(unittest.TestCase):
    def test_no_two_colours_lie_in_one_plane(self):
        for model in CEILINGS:
            with self.subTest(model):
                self.assertEqual([], checks.flickering(model)[:8])

    def test_they_are_within_their_budgets(self):
        for model, ceiling in CEILINGS.items():
            with self.subTest(model):
                self.assertLessEqual(len(coloured(model)), ceiling)


if __name__ == "__main__":
    unittest.main()
