"""The elevated railway (docs/assets/briefs/elevated.md): pieces that join end to end, room for traffic under it and for trains on it, columns out of the
way of the crossing, platforms level with the cars' floor, and no holes, flicker or loose parts."""

import json
import re
import unittest
from math import hypot, pi
from pathlib import Path

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_flush_marks import triangles
from tools import catalog_elevated as catalog
from tools import paints

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
BRIEF = ROOT / "docs/assets/briefs/elevated.md"
ROW = re.compile(r"^\| (G[RV]_\w+) \| [^|]+ \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
SWATCHES = [name for name, _ in paints.palette_entries()]
GLASS, STEEL = SWATCHES.index("curtain_dark"), SWATCHES.index("metal_galv")
TRACK, FAR, CROSSING = "GR_ElevatedTrack_01", "GR_ElevatedTrackFar_01", "GR_ElevatedCrossing_01"
CORNER, STATION, CAB, MIDDLE = "GR_ElevatedCorner_01", "GR_ElevatedStation_01", "GV_ElevatedCar_01", "GV_ElevatedCar_02"
LENGTHS = {TRACK: 12.0, FAR: 12.0, CROSSING: 36.0, STATION: 36.0}
MOST = {TRACK: 1250, FAR: 340, CROSSING: 3500, CORNER: 4600, STATION: 7500, CAB: 1000, MIDDLE: 1000}
RAIL, CLEAR, COLUMN, CENTRE, EDGE, FLOOR = 6.6, 4.6, 7.0, 2.1, 3.62, 7.65
RADIUS, PIVOT = 22.0, 5.13              # the sizes agreed with the game that runs the trains
VIEWS = [(0.3 + 0.785 * k, 0.12 if k % 2 else 0.6) for k in range(8)]
BACKS, MARK = 0.0015, 0.07


def points(tris):
    return {tuple(round(c, 3) for c in p) for _, tri in tris for p in tri}


def clipped(tri, low, high):
    """What is left of a triangle inside a box: its corners there, and the points where its edges pass through the sides."""
    poly = list(tri)
    for axis in range(3):
        for limit, sign in ((low[axis], 1), (high[axis], -1)):
            out = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = sign * (a[axis] - limit), sign * (b[axis] - limit)
                if da > 0:
                    out.append(a)
                if da * db < 0:
                    out.append(tuple(p + (q - p) * da / (da - db) for p, q in zip(a, b)))
            poly = out
    return poly


def inside(tris, low, high):
    return [tuple(round(c, 2) for c in p) for _, tri in tris for p in clipped(tri, low, high)]


class Elevated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_ELEVATED}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}
        cls.points = {aid: points(tris) for aid, tris in cls.tris.items()}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def rails(self, aid, swatch=STEEL):
        return points([(s, tri) for s, tri in self.tris[aid] if s == swatch])

    def test_they_are_what_the_brief_lists(self):
        rows = {m[1]: m for m in ROW.finditer(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_ELEVATED))
        for aid, row in rows.items():
            with self.subTest(aid):
                wide, tall, deep = self.assets[aid]["size"]
                for want, got in zip(row.groups()[1:4], (wide, deep, tall)):
                    self.assertAlmostEqual(float(want), got, delta=0.06)
                self.assertEqual(int(row[5].replace(",", "")), self.assets[aid]["triangles"])
                self.assertLessEqual(self.assets[aid]["triangles"], MOST[aid])

    def test_the_rails_of_every_piece_meet(self):
        """The four rails end at the same places and height on every straight piece, and on both ends of the corner."""
        want = {(round(side * CENTRE + rail * 0.7175 + d, 2), RAIL) for side in (-1, 1) for rail in (-1, 1) for d in (-0.05, 0.05)}
        for aid, long in LENGTHS.items():
            for end in (-long / 2, long / 2):
                got = {(round(x, 2), y) for x, y, z in self.rails(aid) if abs(z - end) < 0.002 and y == RAIL}
                self.assertEqual(got, want, aid)
        rails = self.rails(CORNER)
        self.assertEqual({(round(x, 2), y) for x, y, z in rails if abs(z - 22.0) < 0.002 and y == RAIL}, want)
        self.assertEqual({(round(z, 2), y) for x, y, z in rails if abs(x - 22.0) < 0.002 and y == RAIL}, want)

    def test_the_steel_ends_where_the_piece_does(self):
        """Nothing of a track runs into the next piece, and the girders under the rails reach its end."""
        for aid, long in LENGTHS.items():
            with self.subTest(aid):
                self.assertAlmostEqual(max(z for _, _, z in self.points[aid]), long / 2, delta=0.002)
                self.assertAlmostEqual(min(z for _, _, z in self.points[aid]), -long / 2, delta=0.002)

    def test_there_is_room_to_drive_under(self):
        """Between the columns nothing hangs lower than CLEAR, but for the knees beside the columns."""
        for aid in (TRACK, FAR, CROSSING, STATION):
            with self.subTest(aid):
                self.assertFalse(inside(self.tris[aid], (1.51 - COLUMN, 0.0, -20.0), (COLUMN - 1.51, CLEAR - 0.001, 20.0)))
                legs = {round(abs(p[0]), 1) for p in self.points[aid] if 0.5 < p[1] < 3.0 and abs(p[0]) < 10.0}
                self.assertTrue(all(abs(x - COLUMN) < 0.36 for x in legs), legs)

    def test_columns_keep_off_the_crossing(self):
        """A crossing street is up to 20 m wide, its crosswalks end 15 m from its middle; the corner's columns stand on sidewalks or the free line."""
        self.assertFalse([p for p in self.points[CROSSING] if p[1] < 3.0 and abs(p[2]) < 15.2])
        for x, y, z in self.points[CORNER]:
            if y < 3.0:
                sidewalk = abs(x) > 10.0 and abs(z) > 10.0
                line = (abs(abs(x) - COLUMN) < 0.7 and z > 15.0) or (abs(abs(z) - COLUMN) < 0.7 and x > 15.0)
                self.assertTrue(sidewalk or line, (x, y, z))

    def test_the_stairs_come_down_on_the_sidewalk(self):
        feet = [p for p in self.points[STATION] if p[1] < 0.2 and abs(p[0]) > 7.5]
        self.assertTrue(feet)
        self.assertTrue(all(10.1 <= abs(x) <= 11.45 for x, _, _ in feet), sorted({abs(x) for x, _, _ in feet}))

    def test_trains_fit(self):
        """A car on either track touches neither the other track's train, nor a platform, nor anything of the structure above the rails."""
        for car in (CAB, MIDDLE):
            half = max(abs(x) for x, _, _ in self.points[car])
            self.assertLess(half, CENTRE)
            low = max(abs(x) for x, y, _ in self.points[car] if y < FLOOR - RAIL + 0.1)
            self.assertLess(CENTRE + low, EDGE)
            self.assertAlmostEqual(min(y for _, y, _ in self.points[car]), 0.0, delta=0.02)
            self.assertAlmostEqual(self.assets[car]["size"][2], 15.0, delta=0.01)
            for aid, long in LENGTHS.items():
                self.assertFalse(inside(self.tris[aid], (-CENTRE - half, RAIL + 0.1, -long), (CENTRE + half, RAIL + 3.8, long)), aid)
        self.assertAlmostEqual(min(x for x, y, _ in self.points[STATION] if x > 0 and y == FLOOR), EDGE, delta=0.002)

    def test_there_is_room_under_the_corner(self):
        """Under the corner both streets and the whole crossing between their columns are free."""
        for low, high in (((-5.2, 15.0), (5.2, 30.0)), ((15.0, -5.2), (30.0, 5.2)), ((-9.0, -9.0), (9.0, 9.0))):
            self.assertFalse(inside(self.tris[CORNER], (low[0], 0.0, low[1]), (high[0], CLEAR - 0.001, high[1])))

    def test_the_cars_overhang_fits_the_corner(self):
        """On the curve a car's middle swings in and its ends swing out; what stands beside the tracks is clear of both, and so is the other train."""
        half = max(abs(x) for x, _, _ in self.points[CAB])
        long = max(abs(z) for x, _, z in self.points[CAB] if abs(x) > 1.2)
        inner, outer = ((radius ** 2 - PIVOT ** 2) ** 0.5 for radius in (RADIUS - CENTRE, RADIUS + CENTRE))
        least, most = inner - half, hypot(outer + half, long)
        self.assertLess(hypot(inner + half, long), outer - half)
        beside = [hypot(x - RADIUS, z - RADIUS) for x, y, z in self.points[CORNER] if y > RAIL + 0.1]
        self.assertTrue(beside)
        self.assertFalse([r for r in beside if least - 0.05 < r < most + 0.05], (least, most))

    def test_windows_are_upright_rectangles(self):
        for aid in (STATION, CAB, MIDDLE):
            glass = [tri for s, tri in self.tris[aid] if s == GLASS]
            self.assertTrue(glass)
            for one, two in zip(glass[::2], glass[1::2]):
                corners = {tuple(round(c, 3) for c in p) for tri in (one, two) for p in tri}
                self.assertEqual(len(corners), 4, aid)
                self.assertEqual(len({y for _, y, _ in corners}), 2, aid)
                self.assertEqual(len({(x, z) for x, _, z in corners}), 2, aid)

    def test_no_backs_of_faces_show(self):
        def check(aid, tris):
            solid = [tri for _, tri in tris]
            step = max(self.assets[aid]["size"]) / 150
            for turn, tilt in VIEWS:
                share, where = holes(solid, turn % (2 * pi), tilt, step)
                self.assertLessEqual(share, BACKS, f"{turn:.1f} round, {tilt} up: {where}")
        self.each(check)

    def test_no_two_colours_lie_in_one_plane(self):
        self.each(lambda aid, tris: self.assertFalse(flicker(tris)))

    def test_nothing_floats(self):
        near, touching.TOL = touching.TOL, MARK
        try:
            def check(_, tris):
                pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in tris])
                self.assertFalse([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)])
            self.each(check)
        finally:
            touching.TOL = near


if __name__ == "__main__":
    unittest.main()
