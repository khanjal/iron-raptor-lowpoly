"""What people hold and read (art/scripts/reading_things.py, docs/assets/briefs/reading-things.md): real sizes, papers that close and turn about the
fold without one leaf going into another, the title on the front page, and nothing that floats, flickers or is inside out."""
from math import atan2, cos, hypot, pi, sin
import json
import sys
import unittest

from tests import touching
from tests.glbflicker import flicker
from tests.glbrig import cross, dot, sub
from tests.test_flush_marks import triangles as painted
from tests.test_furniture_hinges import ROOT, triangles

sys.path.insert(0, str(ROOT / "tools"))
import catalog_reading  # noqa: E402
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"
EVERY = tuple(catalog_reading.ASSETS_READING)
PAPERS = ("GD_Newspaper_Open_01", "GD_Magazine_Open_01")
HOLO = "GD_Tablet_Holo_01"
SIZES = {PAPERS[0]: (0.560, 0.004, 0.380), PAPERS[1]: (0.420, 0.005, 0.275), "GD_Tablet_01": (0.270, 0.007, 0.176),
         HOLO: (0.340, 0.017, 0.204)}
MOST = {PAPERS[0]: 4000, PAPERS[1]: 2500, "GD_Tablet_01": 1000, HOLO: 1000}
HALF, PAGE = "LeftHalf", "Page"
LYING = 0.002                            # a loose leaf has air under it


def turned(tri):
    """A triangle of a GLB in Blender space (x right, y back, z up)."""
    return tuple((p[0], -p[2], p[1]) for p in tri)


def swung(tris, fold, angle):
    """Triangles turned about the fold, which runs along Y at the height `fold`: positive lifts the left side."""
    c, s = cos(angle), sin(angle)
    return [tuple((x * c + (z - fold) * s, y, fold - x * s + (z - fold) * c) for x, y, z in tri) for tri in tris]


def heights(tris):
    low, high = touching.box_of([p for tri in tris for p in tri])
    return low[2], high[2]


class ReadingThings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"]}
        cls.models = {aid: {role: [turned(tri) for tri in tris] for role, tris in triangles(MODELS / f"{aid}.glb", set(cls.assets[aid]["parts"])).items()}
                      for aid in EVERY}

    def test_they_are_the_briefs_size_and_light(self):
        for aid in EVERY:
            with self.subTest(aid):
                for got, want in zip(self.assets[aid]["size"], SIZES[aid]):
                    self.assertAlmostEqual(got, want, delta=0.0011)
                self.assertLessEqual(self.assets[aid]["triangles"], MOST[aid])
                self.assertAlmostEqual(touching.box_of([p for tris in self.models[aid].values() for tri in tris for p in tri])[0][2], 0.0, delta=0.0001)

    def swing(self, aid, role, degrees):
        """A part turned about its own pivot and axis, as the manifest has them, `degrees` in the direction it opens."""
        part = self.assets[aid]["parts"][role]
        self.assertEqual([abs(v) for v in part["axis"]], [0, 0, 1])
        way = -part["axis"][2] * (1 if part["limit"] > 0 else -1)
        return swung(self.models[aid][role], part["pivot"][1], way * degrees * pi / 180)

    def test_a_paper_shuts_and_its_leaf_turns_without_going_into_another(self):
        for aid in PAPERS:
            with self.subTest(aid):
                tris = self.models[aid]
                under, over = heights(tris[""])[1], heights(tris[PAGE])
                self.assertGreater(over[0], under)
                shut = self.swing(aid, HALF, 180)
                self.assertGreater(heights(shut)[0], over[1])
                self.assertGreater(min(x for tri in shut for x, _, _ in tri), -1e-5)
                leaf = self.swing(aid, PAGE, 180)
                self.assertGreater(heights(leaf)[0], heights(tris[HALF])[1])
                self.assertLess(max(x for tri in leaf for x, _, _ in tri), 1e-5)

    def test_opened_together_the_leaf_stays_over_the_left_half(self):
        for aid in PAPERS:
            parts = self.assets[aid]["parts"]
            for k in range(11):
                half, leaf = (self.swing(aid, role, abs(parts[role]["limit"]) * k / 10) for role in (HALF, PAGE))
                # angles about the fold, from the right over the top to the left, of what is well away from it
                fold = parts[HALF]["pivot"][1]
                lean = [[atan2(z - fold, x) % (2 * pi) for tri in tris for x, _, z in tri if hypot(x, z - fold) > 0.1] for tris in (half, leaf)]
                turned_by = [v if v < 1.9 * pi else v - 2 * pi for v in lean[1]]
                self.assertLess(max(turned_by), min(lean[0]), (aid, k))

    def test_the_title_is_behind_the_left_half(self):
        """The biggest letters under the newspaper are left of the fold, and read from below: the T of TOWN is nearest the fold."""
        ink = {name: k for k, (name, _) in enumerate(paints.palette_entries())}["black"]
        letters = [turned(tri) for swatch, tri in painted(MODELS / f"{PAPERS[0]}.glb") if swatch == ink]
        title = [tri for tri in letters if all(abs(z) < 0.0002 and y > 0.136 for _, y, z in tri)]
        self.assertTrue(title)
        self.assertLess(max(x for tri in title for x, _, _ in tri), 0.0)
        spots = [spot for tri in title for spot in tri]
        edge, top = max(x for x, _, _ in spots), max(y for _, y, _ in spots)
        self.assertTrue(all(y > top - 0.008 for x, y, _ in spots if x > edge - 0.003), "only the T's top bar reaches that far, not the R of PAPER")

    def test_nothing_floats(self):
        for aid in EVERY:
            with self.subTest(aid):
                pieces = [piece for role, tris in self.models[aid].items() for piece in touching.split(role, tris)]
                loose = [pieces[i] for i in touching.loose(pieces, touching.FLOOR)]
                self.assertEqual([(p.group, p.box[0]) for p in loose if aid not in PAPERS or p.group != PAGE or p.box[0][2] > 0.005 + LYING], [])

    def test_closed_solids_face_outward(self):
        for aid in EVERY:
            for role, tris in self.models[aid].items():
                for piece in touching.split(role, tris):
                    if piece.closed:
                        start = piece.box[0]
                        volume = sum(dot(sub(a, start), cross(sub(b, start), sub(c, start))) for a, b, c in (f.tri for f in piece.faces))
                        self.assertGreater(volume, 0.0, f"{aid}: a solid at {start} is inside out")

    def test_nothing_flickers(self):
        for aid in EVERY:
            with self.subTest(aid):
                self.assertEqual(flicker(painted(MODELS / f"{aid}.glb")), [])

    def test_the_see_through_tablet_has_a_light_in_each_lit_part(self):
        self.assertEqual([aid for aid in EVERY if self.assets[aid].get("lights")], [HOLO])
        found = json.loads((MODELS / f"{HOLO}.interactions.json").read_text(encoding="utf-8"))["emitters"]
        self.assertEqual({e["part"] for e in found.values() if e["kind"] == "light"}, {"Light", "Picture"})


if __name__ == "__main__":
    unittest.main()
