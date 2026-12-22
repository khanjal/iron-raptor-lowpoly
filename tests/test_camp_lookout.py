"""GB_LookoutTower_01: the way up (steps of 0.20 at most, a walker 1.0 m wide, a clear 1.0 x 2.2 tunnel, 1.2 between the rails), guarded edges,
timbers that meet, see-through panes, no flicker and the cab's doorway (docs/assets/briefs/campground-buildings.md)."""
import math
import unittest

from tests import building_checks as checks
from tests import test_big_buildings as big
from tests import test_nature, test_paints
from tests import walk
from tests.test_camp_cabin import capsule
from tests.test_outdoor_doors import MODELS

MODEL = "GB_LookoutTower_01"
TRIANGLES, BYTES = 14000, 1_500_000
FLOOR, RISE, GOING, STEPS = 9.0, 0.1875, 0.28, 12
EDGE = (STEPS - 1) * GOING / 2
NEAR, FAR = 4.70, 6.025                  # the middles of the two lanes
LANES = (FAR, NEAR, FAR, NEAR)
RAILS = {NEAR: (4.05, 5.36), FAR: (5.36, 6.68)}
STEP_MAX = 0.2
# the route from outside the stair's foot into the cab
ROUTE = ((-3.6, FAR), (EDGE, FAR), (2.3, FAR), (2.3, NEAR), (-EDGE, NEAR), (-2.3, NEAR), (-2.3, FAR), (EDGE, FAR), (2.3, FAR), (2.3, NEAR),
         (-EDGE, NEAR), (-2.35, NEAR), (-2.35, 3.0), (0.0, 3.0), (0.0, 1.0))


def overlaps(tri, box):
    """Whether a triangle enters an upright box = ((x0, x1), (y0, y1), (z0, z1)): the separating axis test."""
    centre = [(lo + hi) / 2 for lo, hi in box]
    half = [(hi - lo) / 2 for lo, hi in box]
    points = [[p[k] - centre[k] for k in range(3)] for p in tri]
    if any(min(p[k] for p in points) >= half[k] - 1e-6 or max(p[k] for p in points) <= -half[k] + 1e-6 for k in range(3)):
        return False
    edges = [[points[(i + 1) % 3][k] - points[i][k] for k in range(3)] for i in range(3)]
    units = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for axis in [cross(edges[0], edges[1])] + [cross(u, e) for u in units for e in edges]:
        if sum(abs(v) for v in axis) < 1e-9:
            continue
        reach = sum(half[k] * abs(axis[k]) for k in range(3))
        along = [sum(axis[k] * p[k] for k in range(3)) for p in points]
        if min(along) > reach - 1e-7 or max(along) < -reach + 1e-7:
            return False
    return True


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def inside(tris, box):
    """The triangles that enter the box."""
    return [t for t in tris if overlaps(t, box)]


def flights():
    """(number, foot height, lane's middle, way along x)."""
    return [(k + 1, k * STEPS * RISE, LANES[k], (1, -1)[k % 2]) for k in range(4)]


def stations(step):
    return [n * step for n in range(int(2 * EDGE / step) + 1)]


def bounded(tri, limits):
    """The part of a triangle within limits = [(axis, low, high)]."""
    poly = list(tri)
    for axis, low, high in limits:
        poly = walk._clip(walk._clip(poly, axis, low, True), axis, high, False)
    return poly


def stops(heights):
    """(x, y, floor, the axis across the way) every 0.1 along the route from the ground to the cab."""
    last = 0.0
    for (ax, ay), (bx, by) in zip(ROUTE, ROUTE[1:]):
        across = 1 if abs(bx - ax) > abs(by - ay) else 0
        count = int(math.dist((ax, ay), (bx, by)) / 0.02) + 1
        for n in range(1, count + 1):
            x, y = ax + (bx - ax) * n / count, ay + (by - ay) * n / count
            here = max((h for h, level in heights(x + 0.003, y + 0.003) if level > 0.99 and h < last + 0.5), default=0.0)
            yield x, y, here, across, here - last
            last = here


def free_room(tris, x, y, floor, across):
    """(height, width) free at a stop: the lowest thing over a strip 1.0 wide across the way, and how far apart what is nearest on the two
    sides stands, between a step's height and 2.2."""
    place, along = (x, y), 1 - across
    slab = (along, place[along] - 0.05, place[along] + 0.05)
    height, sides = 9.0, [3.0, 3.0]
    for tri in tris:
        if min(p[along] for p in tri) > slab[2] or max(p[along] for p in tri) < slab[1] or max(p[2] for p in tri) < floor + 0.25:
            continue
        over = bounded(tri, [slab, (across, place[across] - 0.5, place[across] + 0.5), (2, floor + 0.25, floor + 20.0)])
        height = min([height, *[p[2] - floor for p in over]])
        level = [p[across] - place[across] for p in bounded(tri, [slab, (2, floor + 0.25, floor + 2.2)])]
        if level:
            low, high = min(level), max(level)
            if low <= 0.0 <= high:
                sides = [0.0, 0.0]
            elif high < 0.0:
                sides[0] = min(sides[0], -high)
            else:
                sides[1] = min(sides[1], low)
    return height, sum(sides)


def smallest_room(tris, heights):
    """((height, where), (width, where)) of the tightest stops on the way up."""
    tightest = [(9.0, None), (9.0, None)]
    for x, y, floor, across, _ in stops(heights):
        for k, value in enumerate(free_room(tris, x, y, floor, across)):
            if value < tightest[k][0]:
                tightest[k] = (round(value, 3), (round(x, 2), round(y, 2), round(floor, 2)))
    return tightest


def timbers():
    """The solids of the model, one (colour name, corners, whether all its faces are square to the axes) each."""
    triangles, cells = test_nature.coloured(MODELS / (MODEL + ".glb"))
    boss, keys = {}, []

    def find(k):
        while boss.setdefault(k, k) != k:
            boss[k] = boss[boss[k]]
            k = boss[k]
        return k
    for tri, (column, row) in zip(triangles, cells):
        colour = test_paints.ENTRIES[row * 16 + column][0]
        here = [(colour, round(x, 3), round(-z, 3), round(y, 3)) for x, y, z in tri]
        for other in here[1:]:
            boss[find(other)] = find(here[0])
        keys.append(here)
    solids = {}
    for here in keys:
        solid = solids.setdefault(find(here[0]), {"corners": set(), "square": True})
        points = [k[1:] for k in here]
        solid["corners"].update(points)
        normal = cross(*[[points[i][k] - points[0][k] for k in range(3)] for i in (1, 2)])
        length = math.sqrt(sum(v * v for v in normal))
        if length > 1e-9 and max(abs(v) for v in normal) / length < 0.999:
            solid["square"] = False
    return [(root[0], sorted(s["corners"]), s["square"]) for root, s in solids.items()]


def ends(corners):
    """The two ends of a timber of eight corners: (its middle, how wide it is) of each."""
    a, b = max(((p, q) for p in corners for q in corners), key=lambda pair: math.dist(*pair))
    ordered = sorted(corners, key=lambda p: sum((p[k] - a[k]) * (b[k] - a[k]) for k in range(3)))
    return [(tuple(sum(p[k] for p in end) / 4 for k in range(3)), max(math.dist(p, q) for p in end for q in end))
            for end in (ordered[:4], ordered[-4:])]


def sloped(a, b):
    return sum(abs(a[k] - b[k]) > 0.2 for k in range(3)) >= 2


def held(point, solids, own):
    """Whether a point lies in one of the square timbers or boards, not the one it belongs to."""
    return any(square and corners != own and all(min(p[k] for p in corners) - 0.02 <= point[k] <= max(p[k] for p in corners) + 0.02
                                                  for k in range(3)) for _, corners, square in solids)


class Lookout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = big.loaded(MODEL)
        cls.shut, cls.open = cls.model.triangles(lambda role: False), cls.model.triangles(lambda role: True)
        cls.solids = timbers()

    def test_no_step_on_the_way_up_is_higher_than_a_stride(self):
        way = list(stops(checks.columns(self.model.body)))
        self.assertLessEqual(max(abs(stop[4]) for stop in way), STEP_MAX)
        self.assertAlmostEqual(way[-1][2], FLOOR, delta=0.02)

    def test_the_way_up_has_headroom_and_width_everywhere(self):
        """Flights, half landings and their turns, the first step and the arrival on the catwalk."""
        (height, low), (width, narrow) = smallest_room(self.open, checks.columns(self.model.body))
        self.assertGreaterEqual(height, 2.2, low)
        self.assertGreaterEqual(width, 1.2, narrow)

    def test_the_walker_reaches_the_cab(self):
        # its footprint spans two treads of 0.1875, so what stops it starts 0.5 up; the steps themselves are measured above
        with capsule():
            walk.KNEE = 0.5
            grid = walk.Grid(self.model.body).plus([]).index().plus(self.open[len(self.model.body):])
            found = grid.flood((-6.0, FAR, 0.0))
            for spot in ((0.0, 0.8, FLOOR), (0.0, -3.1, FLOOR), (3.1, 0.0, FLOOR)):
                with self.subTest(spot):
                    self.assertTrue(grid.reaches(found, spot, level=walk.ON_FLOOR))

    def test_the_stair_has_a_clear_tunnel_and_width(self):
        for number, foot, lane, way in flights():
            for d in stations(0.1):
                x = (way * (d - EDGE) - 0.05, way * (d - EDGE) + 0.05)
                top = foot + RISE * min(STEPS, int((d + 0.071) / GOING) + 1)
                with self.subTest(flight=number, d=round(d, 2)):
                    self.assertEqual([], inside(self.shut, (x, (lane - 0.5, lane + 0.5), (top + 0.02, top + 2.2)))[:2])
                    self.assertEqual([], inside(self.shut, (x, (lane - 0.6, lane + 0.6), (top + 0.02, top + 1.2)))[:2])
        for side, z, y in ((1, 2.25, (4.2, 6.55)), (-1, 4.5, (4.2, 6.55)), (1, 6.75, (4.2, 6.55)), (-1, FLOOR, (4.2, 5.2))):
            with self.subTest(landing=z):
                box = (tuple(sorted((side * 1.6, side * 3.0))), y, (z + 0.02, z + 2.2))
                self.assertEqual([], inside(self.shut, box)[:2])

    def test_the_catwalk_is_clear_all_round(self):
        """1.5 between the cab's wall and the rail, the door open or shut, and nothing lower than 2.2."""
        long, band = (-3.812, 3.812), (2.312, 3.812)
        away = (-band[1], -band[0])
        for name, x, y in (("front", long, away), ("back", long, band), ("west", away, long), ("east", band, long)):
            for state, tris in (("shut", self.shut), ("open", self.open)):
                with self.subTest(name, door=state):
                    self.assertEqual([], inside(tris, (x, y, (FLOOR + 0.02, FLOOR + 2.2)))[:2])

    def test_every_open_edge_has_a_guard(self):
        def run(a, b, z, low=0.3, high=1.15):
            count = int(math.dist(a, b) / 0.15) + 1
            for n in range(count + 1):
                x, y = (a[k] + (b[k] - a[k]) * n / count for k in range(2))
                with self.subTest(at=(round(x, 2), round(y, 2), z)):
                    self.assertTrue(inside(self.shut, ((x - 0.08, x + 0.08), (y - 0.08, y + 0.08), (z + low, z + high))))
        for a, b in (((-3.86, -3.86), (3.86, -3.86)), ((3.86, -3.86), (3.86, 3.86)), ((-3.86, -3.86), (-3.86, 3.86)),
                     ((-3.86, 3.86), (-3.06, 3.86)), ((-1.64, 3.86), (3.86, 3.86))):
            run(a, b, FLOOR)
        for side, z in ((1, 2.25), (-1, 4.5), (1, 6.75)):
            run((side * 3.1, 4.05), (side * 3.1, 6.68), z)
            for y in (4.05, 6.68):
                run((side * EDGE, y), (side * 3.1, y), z)
        run((-3.1, 3.86), (-3.1, 5.36), FLOOR)
        run((-3.1, 5.36), (-EDGE, 5.36), FLOOR)
        for _, foot, lane, way in flights():
            for d in stations(0.2):
                nose = foot + RISE * (d / GOING + 1)
                for y in RAILS[lane]:
                    run((way * (d - EDGE), y), (way * (d - EDGE), y), nose, 0.4, 1.05)

    def test_every_brace_and_handrail_ends_in_a_timber(self):
        checked = 0
        for colour, corners, _ in self.solids:
            if colour not in ("wood_dark", "teddy") or len(corners) != 8:
                continue
            (a, wide), (b, _) = ends(corners)
            if sloped(a, b) and (colour == "wood_dark" or wide < 0.12):        # teddy and wider: a stringer, not a rail
                checked += 1
                for end in (a, b):
                    with self.subTest(colour, end=tuple(round(v, 2) for v in end)):
                        self.assertTrue(held(end, self.solids, corners))
        self.assertGreater(checked, 80)

    def test_every_shutter_stay_is_fixed_at_both_ends(self):
        stays = []
        for colour, corners, square in self.solids:
            size = [max(p[k] for p in corners) - min(p[k] for p in corners) for k in range(3)]
            if colour == "metal_dark" and square and max(size[:2]) < 0.035 and size[2] > 0.15:
                stays.append((corners, size))
        self.assertEqual(len(stays), 22)
        for corners, _ in stays:
            x, y = (sum(p[k] for p in corners) / len(corners) for k in range(2))
            for z in (min(p[2] for p in corners), max(p[2] for p in corners)):
                with self.subTest(end=(round(x, 2), round(y, 2), round(z, 2))):
                    self.assertTrue(held((x, y, z), self.solids, corners))

    def test_the_windows_are_see_through(self):
        self.assertEqual([], checks.blind_panes(MODEL))

    def test_no_two_colours_lie_in_one_plane(self):
        self.assertEqual([], checks.flickering(MODEL)[:8])

    def test_the_doorway_is_clear_with_the_leaf_open(self):
        fits = [shift for shift in (k / 100 for k in range(-8, 9))
                if not checks.blocked_doorways(MODEL, [("x", 2.24, 0.12, shift - 0.6, shift + 0.6, FLOOR, 2.2)], self.open)]
        self.assertTrue(fits)

    def test_it_is_within_its_budget(self):
        self.assertLessEqual(len(self.shut), TRIANGLES)
        self.assertLessEqual((MODELS / (MODEL + ".glb")).stat().st_size, BYTES)


if __name__ == "__main__":
    unittest.main()
