"""The bushes and hedges (art/scripts/farm_bushes.py): within budget, no gap to look through at a crouching player, hedge pieces that
reach both ends, and distant versions that pass for the near ones."""
import unittest
from itertools import product
from math import cos, pi, sin

from tests import farlod
from tests.glbrig import hit, read
from tests.test_furniture_hinges import ROOT
from tests.test_nature import closed, coloured, has_leaves, solids, welded

BUSHES = ("Bush_01", "Bush_02", "Bush_03")
HEDGES = {"Hedge_01": 1.25, "Hedge_02": 2.0}
NAMES = (*BUSHES, *HEDGES)
EYE, AWAY, BEHIND = 1.65, 5.0, 0.55
# from each side: (towards the looker, across), glTF axes
FRONT_AND_BACK = (((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (-1, 0, 0)))
ENDS = (((1, 0, 0), (0, 0, -1)), ((-1, 0, 0), (0, 0, 1)))
CLOSE, TINT, OVERLAP = 0.05, 0.07, 0.85       # outline and area cast the shadow; a flat outline's colour is looser


CORNERS = tuple(((x * 0.7071, 0, z * 0.7071), (z * 0.7071, 0, -x * 0.7071)) for x in (-1, 1) for z in (-1, 1))


def far_of(name):
    kind, number = name.split("_")
    return f"NT_{kind}Far_{number}"


def triangles(aid):
    return coloured(ROOT / "site" / "models" / f"{aid}.glb")[0]


def gaps(tris, ways):
    """The sight lines from a standing player's eye to a crouching one behind (1 m wide, up to 1 m) that nothing stops."""
    found = []
    for (toward, across), i, j in product(ways, range(11), range(9)):
        u, y = i / 10 - 0.5, 0.03 + j * 0.97 / 8
        target = tuple(across[k] * u - toward[k] * BEHIND + (y if k == 1 else 0.0) for k in range(3))
        origin = tuple(across[k] * u + toward[k] * AWAY + (EYE if k == 1 else 0.0) for k in range(3))
        way = tuple(t - o for t, o in zip(target, origin))
        if not any(0 < (hit(origin, way, tri) or -1) < 1 for tri in tris):
            found.append((toward, round(u, 2), round(y, 2)))
    return found


def showing(tris):
    """The share of what is seen of a model below 1 m, from eight sides, that is one of its closed forms and not a leaf."""
    faces = [(tri, closed(part)) for part in solids(welded(tris)) for tri in part]
    inside = seen = 0
    for turn, i, j in product(range(8), range(15), range(10)):
        toward = (cos(turn * pi / 4), 0.0, sin(turn * pi / 4))
        across = (-toward[2], 0.0, toward[0])
        u, y = (i - 7) / 10, 0.08 + j / 10
        origin = tuple(toward[k] * AWAY + across[k] * u + (y if k == 1 else 0.0) for k in range(3))
        way = tuple(-v for v in toward)
        hits = [(at, core) for tri, core in faces if (at := hit(origin, way, tri)) and at > 0]
        if hits:
            seen += 1
            inside += min(hits)[1]
    return inside / seen


class Bushes(unittest.TestCase):
    def test_budgets_and_leaves(self):
        for name in NAMES:
            hedge = name in HEDGES
            with self.subTest(name):
                self.assertLessEqual(len(triangles(f"NT_{name}")), 900 if hedge else 800)
                self.assertLessEqual(len(triangles(far_of(name))), 100 if hedge else 80)
                self.assertTrue(has_leaves(ROOT / "site" / "models" / f"NT_{name}.glb"))
                self.assertEqual(len(read(ROOT / "site" / "models" / f"NT_{name}.glb")[0]["meshes"]), 1)

    def test_leaves_cover_the_form_inside(self):
        for name in NAMES:
            with self.subTest(name):
                self.assertLess(showing(triangles(f"NT_{name}")), 0.26 if name in HEDGES else 0.17)

    def test_a_form_with_few_leaves_shows(self):
        parts = solids(welded(triangles("NT_Bush_01")))
        few = [tri for i, part in enumerate(parts) if closed(part) or i % 3 == 0 for tri in part]
        self.assertGreater(showing(few), 0.17)

    def test_no_gap_to_look_through(self):
        for name in NAMES:
            with self.subTest(name):
                self.assertEqual(gaps(triangles(f"NT_{name}"), FRONT_AND_BACK + (() if name in HEDGES else ENDS + CORNERS)), [])

    def test_a_grass_clump_leaves_gaps(self):
        self.assertTrue(gaps(triangles("NT_CarrotRow_01"), FRONT_AND_BACK))

    def test_hedges_are_as_high_as_said_and_reach_both_ends(self):
        for name, high in HEDGES.items():
            points = [p for tri in triangles(f"NT_{name}") for p in tri]
            with self.subTest(name):
                self.assertAlmostEqual(max(p[1] for p in points), high, delta=0.02)
                self.assertAlmostEqual(min(p[0] for p in points), -1.0, delta=1e-4)
                self.assertAlmostEqual(max(p[0] for p in points), 1.0, delta=1e-4)

    def test_no_sky_under_the_top_of_the_tall_hedge(self):
        tris = triangles("NT_Hedge_02")
        slits = [(x, y) for x in ((i - 39) / 40 for i in range(79)) for y in (1.6 + j * 0.02 for j in range(16))
                 if not any(0 < (hit((x, y, 5.0), (0.0, 0.0, -1.0), tri) or -1) for tri in tris)]
        self.assertEqual(slits, [])

    def test_bushes_differ_in_height_and_the_flowering_one_is_in_flower(self):
        highs = [max(p[1] for tri in triangles(f"NT_{name}") for p in tri) for name in BUSHES]
        for high, wanted in zip(highs, (1.38, 1.52, 1.66)):
            self.assertAlmostEqual(high, wanted, delta=0.08)
        for name in BUSHES:
            xs = [p[0] for tri in triangles(f"NT_{name}") for p in tri]
            self.assertTrue(1.2 <= max(xs) - min(xs) <= 1.6, (name, max(xs) - min(xs)))
        parts = solids(welded(triangles("NT_Bush_03")))
        self.assertTrue(25 <= sum(len(part) == 4 and closed(part) for part in parts) <= 30)

    def test_distant_versions_pass_for_the_near_ones(self):
        for name in NAMES:
            with self.subTest(name):
                got = farlod.compare(f"NT_{name}", far_of(name))
                self.assertLess(got["colour"], TINT, got)
                self.assertLess(got["area"], CLOSE, got)
                self.assertGreater(got["overlap"], OVERLAP, got)


if __name__ == "__main__":
    unittest.main()
