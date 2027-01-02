"""Trains and trams for three times (docs/assets/briefs/trains.md): on the rail, as wide as the tracks they share allow, closed, in one piece, with
lamps at the right ends, and doors on the right side and clear of the wheels."""

import json
import re
import unittest
from math import hypot, pi
from pathlib import Path

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import CENTRE, EDGE, FLOOR, PIVOT, RADIUS, RAIL, SWATCHES, VIEWS, clipped, points
from tests.test_flush_marks import triangles
from tools import catalog_rails as catalog

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
BRIEF = ROOT / "docs/assets/briefs/trains.md"
ROW = re.compile(r"^\| `(GV_\w+)` \| [^|]+ \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
WARM, RED, GLASS, BLACK = (SWATCHES.index(name) for name in ("glow_warm", "glow_red", "curtain_dark", "black"))
STEEL = SWATCHES.index("metal_dark")
MOST = 2600
PANE = 0.06                                                 # m: a pane stands this far off what is behind it at most
CITY = ("GV_ElevatedCar_Fifties_01", "GV_ElevatedCar_Neon_01")
WIRED = ("GV_Streetcar_Fifties_01", "GV_Tram_01")
GLIDERS = ("GV_Glider_Neon_01", "GV_Glider_Neon_02")
BOTH_WAYS = 0.25                                            # how far from an end a lamp may be, as a share of the length
SPACING = {"GV_Streamliner_Fifties_01": 20.9, "GV_TrainEngine_01": 24.1, GLIDERS[0]: 24.3}           # from an engine's middle to the next car's
PAIRS = {"GV_Streamliner_Fifties_01": "GV_StreamlinerCoach_Fifties_01", "GV_TrainEngine_01": "GV_TrainCoach_01", GLIDERS[0]: GLIDERS[1]}


def area(tri):
    (ax, ay, az), (bx, by, bz) = ([q - p for p, q in zip(tri[0], tri[k])] for k in (1, 2))
    return hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx) / 2


class Rails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_RAILS}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}
        cls.points = {aid: points(tris) for aid, tris in cls.tris.items()}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def test_they_are_what_the_brief_lists(self):
        rows = {m[1]: m for m in ROW.finditer(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_RAILS))
        self.assertEqual(set(rows), set(self.assets))
        for aid, row in rows.items():
            with self.subTest(aid):
                for want, got in zip(row.groups()[1:4], self.assets[aid]["size"]):
                    self.assertAlmostEqual(float(want), got, delta=0.01)
                self.assertEqual(int(row[5].replace(",", "")), self.assets[aid]["triangles"])
                self.assertLessEqual(self.assets[aid]["triangles"], MOST)

    def test_they_stand_on_the_rail(self):
        """The wheels touch it; only the gliding train hangs a little over it."""
        for aid, pts in self.points.items():
            self.assertAlmostEqual(min(y for _, y, _ in pts), 0.05 if aid in GLIDERS else 0.0, delta=0.02, msg=aid)

    def test_the_city_cars_fit_the_elevated_railway(self):
        """As long as today's car; they clear the platform and, on the corner, the train on the other track."""
        for aid in CITY:
            with self.subTest(aid):
                pts = self.points[aid]
                half, low = max(abs(x) for x, _, _ in pts), max(abs(x) for x, y, _ in pts if y < FLOOR - RAIL + 0.1)
                self.assertLess(half, 1.48)
                self.assertLess(CENTRE + low, EDGE)
                self.assertAlmostEqual(self.assets[aid]["size"][2], 15.0, delta=0.01)
                self.assertLess(max(y for _, y, _ in pts), 3.8)
                inner, outer = ((radius ** 2 - PIVOT ** 2) ** 0.5 for radius in (RADIUS - CENTRE, RADIUS + CENTRE))
                long = max(abs(z) for x, _, z in pts if abs(x) > 1.2)
                self.assertLess(hypot(inner + half, long), outer - half)

    def test_lamps_are_at_the_right_ends(self):
        """Warm light in front (+Z), red at the back. An engine may have red lamps in front too, for when it pushes."""
        def check(aid, tris):
            long = self.assets[aid]["size"][2] / 2
            warm, red = ([sum(z for _, _, z in tri) / 3 for s, tri in tris if s == swatch] for swatch in (WARM, RED))
            if aid not in GLIDERS:
                self.assertTrue(red)
                self.assertLess(min(red), -long * (1 - BOTH_WAYS))
            if "Coach" not in aid:
                self.assertTrue(any(z > long * (1 - BOTH_WAYS) for z in warm))
            self.assertFalse([z for z in warm if z < -long * (1 - BOTH_WAYS)])
            if aid == GLIDERS[0]:
                self.assertTrue(red and min(red) > long * (1 - BOTH_WAYS))
        self.each(lambda aid, tris: check(aid, tris) if aid != GLIDERS[1] else None)

    def test_windows_lie_on_the_body(self):
        """Behind every corner of a pane there is a wall, a door or a dark band, not air beside a sloping nose."""
        def check(_, tris):
            walls = [(tri, [min(c) - PANE for c in zip(*tri)], [max(c) + PANE for c in zip(*tri)]) for s, tri in tris if s != GLASS and area(tri) > 0.03]
            for corner in points([(s, tri) for s, tri in tris if s == GLASS]):
                near = [tri for tri, low, high in walls if all(a <= c <= b for a, c, b in zip(low, corner, high))]
                self.assertTrue(any(clipped(tri, [c - PANE for c in corner], [c + PANE for c in corner]) for tri in near), corner)
        self.each(check)

    def frames(self, aid):
        """Where the dark door frames start low on each side: {side: places along Z}. A model looks along +Z, so its right side is -X."""
        out = {-1: set(), 1: set()}
        for s, tri in self.tris[aid]:
            low = min(y for _, y, _ in tri)
            if s == BLACK and low < 0.5 and all(abs(x) > 1.0 and abs(z) < 9.0 for x, _, z in tri):
                out[1 if tri[0][0] > 0 else -1].add(round(sum(z for _, _, z in tri) / 3, 1))
        return out

    def test_doors_are_on_the_right(self):
        """Where traffic keeps to the right, people get on a streetcar from the sidewalk; the low-floor tram's cabs have their own doors there."""
        doors = self.frames("GV_Streetcar_Fifties_01")
        self.assertTrue(doors[-1])
        self.assertFalse(doors[1])
        doors = self.frames("GV_Tram_01")
        self.assertTrue([z for z in doors[-1] if z > 7.0] and [z for z in doors[1] if z < -7.0])
        self.assertFalse([z for z in doors[-1] if z < -7.0] or [z for z in doors[1] if z > 7.0])

    def test_steps_are_clear_of_the_wheels(self):
        """Under an engine's or a coach's door nothing of a wheel stands behind the steps."""
        for aid, doors in {"GV_Streamliner_Fifties_01": (4.1, -6.75), "GV_StreamlinerCoach_Fifties_01": (-11.6,), "GV_TrainEngine_01": (6.22, -9.6), "GV_TrainCoach_01": (11.2, -11.2)}.items():
            wheel = [z for s, tri in self.tris[aid] for x, y, z in tri if s == STEEL and 0.6 < abs(x) < 0.8 and y < 0.2]
            self.assertTrue(wheel)
            for door in doors:
                self.assertTrue(any(abs(z - door) < 0.35 and y < 0.5 and abs(x) > 1.35 for x, y, z in self.points[aid]), (aid, door))
                self.assertGreater(min(abs(z - door) for z in wheel), 0.33, (aid, door))

    def test_windows_are_upright_rectangles(self):
        def check(_, tris):
            glass = [tri for s, tri in tris if s == GLASS]
            self.assertTrue(glass)
            for one, two in zip(glass[::2], glass[1::2]):
                corners = {tuple(round(c, 3) for c in p) for tri in (one, two) for p in tri}
                self.assertEqual((len(corners), len({y for _, y, _ in corners}), len({(x, z) for x, _, z in corners})), (4, 2, 2))
        self.each(check)

    def test_an_engine_and_its_cars_match(self):
        """The same width to a hand's width, a way through that starts at the same height, and no overlap when they are coupled."""
        for first, second in PAIRS.items():
            one, two = self.assets[first]["size"], self.assets[second]["size"]
            self.assertAlmostEqual(one[0], two[0], delta=0.15)
            self.assertAlmostEqual(one[1], two[1], delta=0.5)
            folds = [[y for s, tri in self.tris[aid] if s == BLACK for x, y, z in tri if z < min(p[2] for p in self.points[aid]) + 0.3 and y > 0.9 - 0.5 * (aid in GLIDERS)]
                     for aid in (first, second)]
            self.assertAlmostEqual(min(folds[0]), min(folds[1]), delta=0.01)
            back, ahead = -min(z for _, _, z in self.points[first]), max(z for _, _, z in self.points[second])
            self.assertLessEqual(back + ahead, SPACING[first])
            self.assertGreater(back + ahead, SPACING[first] - 0.1)

    def test_trams_reach_the_same_wire(self):
        for aid in WIRED:
            self.assertAlmostEqual(self.assets[aid]["size"][1], 5.5, delta=0.02)

    def test_no_backs_of_faces_show(self):
        def check(aid, tris):
            solid, step = [tri for _, tri in tris], max(self.assets[aid]["size"]) / 150
            for turn, tilt in VIEWS:
                share, where = holes(solid, turn % (2 * pi), tilt, step)
                self.assertLessEqual(share, 0.0015, f"{turn:.1f} round, {tilt} up: {where}")
        self.each(check)

    def test_no_two_colours_lie_in_one_plane(self):
        self.each(lambda aid, tris: self.assertFalse(flicker(tris)))

    def test_nothing_floats(self):
        """Every part touches another, without counting the ground as a hold."""
        def check(_, tris):
            pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in tris])
            groups = touching.groups(pieces)
            self.assertEqual(len(groups), 1, [pieces[g[0]].box for g in groups])
        self.each(check)


if __name__ == "__main__":
    unittest.main()
