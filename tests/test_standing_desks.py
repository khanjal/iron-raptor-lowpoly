"""The desks that go up and down (art/scripts/standing_desks.py, docs/assets/briefs/standing-desks.md): tops that match the desks they stand in for,
columns that stay inside each other all the way, nothing that floats, down or up, and nothing that flickers."""
import json
import sys
import unittest

from tests import touching
from tests.glbflicker import flicker
from tests.test_flush_marks import triangles as painted
from tests.test_furniture_hinges import ROOT, triangles

sys.path.insert(0, str(ROOT / "tools"))
import catalog_standing  # noqa: E402

MODELS = ROOT / "site" / "models"
LIFT = "Lift"
# id: the desk whose top it has, how many legs, how many triangles at most
DESKS = {"GO_Desk_Lift_01": ("GO_Desk_Wood_01", 2, 600), "GO_Desk_Lift_Corner_01": ("GO_Cubicle_Worksurface_01", 3, 800),
         "GO_Desk_Lift_L_01": ("GO_Desk_L_01", 3, 800)}


def points(tris):
    return [p for tri in tris for p in tri]


def outline(tris):
    """The corners of the highest face, seen from above, and its height."""
    spots = points(tris)
    top = max(y for _, y, _ in spots)
    return {(round(x, 3), round(z, 3)) for x, y, z in spots if y > top - 0.0005}, top


def near(spots, x, z):
    """The points that belong to the column at (x, z)."""
    return [p for p in spots if abs(p[0] - x) < 0.1 and abs(p[2] - z) < 0.1]


def columns(spots):
    """The middle of each column, from the corners of its top."""
    found = {}
    for x, _, z in spots:
        key = next((k for k in found if abs(k[0] - x) < 0.1 and abs(k[1] - z) < 0.1), (x, z))
        found.setdefault(key, []).append((x, z))
    return [tuple((min(c) + max(c)) / 2 for c in zip(*corners)) for corners in found.values()]


def reach(spots, x, z):
    """How far the widest of the points is from the middle, along x or z."""
    return max(max(abs(p[0] - x), abs(p[2] - z)) for p in spots)


class StandingDesks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"]}
        cls.models = {aid: triangles(MODELS / f"{aid}.glb", {LIFT}) for aid in DESKS}

    def test_every_desk_is_here(self):
        self.assertEqual(set(catalog_standing.ASSETS_STANDING), set(DESKS))
        for aid, (_, _, most) in DESKS.items():
            self.assertLessEqual(self.assets[aid]["triangles"], most)
            self.assertAlmostEqual(min(y for _, y, _ in points(self.models[aid][""])), 0.0, delta=0.0001)

    def test_the_top_is_the_one_it_stands_in_for(self):
        for aid, (twin, _, _) in DESKS.items():
            with self.subTest(aid):
                ours, high = outline(self.models[aid][LIFT])
                theirs, level = outline([tri for tris in triangles(MODELS / f"{twin}.glb", set(self.assets[twin]["parts"])).values() for tri in tris])
                self.assertAlmostEqual(high, level, delta=0.0005)
                self.assertEqual(ours, theirs)

    def test_it_goes_straight_up_and_the_columns_stay_inside_each_other(self):
        for aid in DESKS:
            with self.subTest(aid):
                part = self.assets[aid]["parts"][LIFT]
                self.assertEqual((part["kind"], [abs(v) for v in part["axis"]]), ("slide", [0, 1, 0]))
                travel = part["limit"] * part["axis"][1]
                self.assertGreater(travel, 0.4)
                feet, lift = points(self.models[aid][""]), points(self.models[aid][LIFT])
                collar = max(y for _, y, _ in feet)
                middles = columns([p for p in feet if p[1] > collar - 0.0005])
                self.assertEqual(len(middles), DESKS[aid][1])
                for x, z in middles:
                    thin = near([p for p in lift if p[1] < 0.2], x, z)
                    self.assertLess(reach(thin, x, z), reach(near([p for p in feet if p[1] > 0.5], x, z), x, z) - 0.005)
                    self.assertLess(max(y for _, y, _ in thin) + travel, collar - 0.03)

    def test_nothing_floats_down_or_up(self):
        for aid in DESKS:
            for up in (0.0, self.assets[aid]["parts"][LIFT]["limit"]):
                with self.subTest(aid, up=up):
                    posed = [(role, [tuple((x, -z, y + (up if role else 0.0)) for x, y, z in tri) for tri in tris]) for role, tris in self.models[aid].items()]
                    pieces = [piece for role, tris in posed for piece in touching.split(role, tris)]
                    self.assertEqual([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)], [])

    def test_nothing_flickers(self):
        for aid in DESKS:
            with self.subTest(aid):
                self.assertEqual(flicker(painted(MODELS / f"{aid}.glb")), [])


if __name__ == "__main__":
    unittest.main()
