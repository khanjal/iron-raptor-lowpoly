"""The office eras (art/scripts/office_eras.py, docs/assets/briefs/office-eras.md): each model fits where the plain one was, hangs together,
faces outward, does not flicker, and what glows has a light in it."""
import json
import sys
import unittest

from tests import touching
from tests.glbflicker import flicker
from tests.glbrig import cross, dot, sub
from tests.test_flush_marks import triangles as painted
from tests.test_furniture_hinges import ROOT, triangles

sys.path.insert(0, str(ROOT / "tools"))
import catalog_eras  # noqa: E402
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"
EVERY = tuple(catalog_eras.ASSETS_ERAS)
CHAIRS = ("GO_Chair_Fifties_01", "GO_Chair_Future_01")
COMPUTERS = ("GO_Workstation_Fifties_01", "GO_Workstation_Future_01")
PANELS = tuple(f"GO_Cubicle_Panel_{kind}_Future_01" for kind in ("High", "Low", "Glass"))
LAMPS = ("GD_CeilingLamp_Saucer_01", "GD_CeilingLamp_Bars_01")
SIGNS = tuple(f"GD_NeonSign_{kind}_01" for kind in ("Noodles", "Skyline", "Fish"))
WALL = ("GD_Frame_Atomic_01", "GD_Frame_Atomic_02") + SIGNS
LIT = {**dict.fromkeys(SIGNS, "Tubes"), **dict.fromkeys(LAMPS + PANELS + ("GO_Desk_Future_01",), "Light")}
SEAT, ARM = 0.53, 0.697                  # GO_Chair_Office_01: the tops of the seat and of the arm pads
PICTURE, MIDDLE, GLASS = (0.520, 0.296), 0.345, 0.069           # GO_Workstation_01: the picture's size, its middle's height, its front face


def turned(tri):
    """A triangle of a GLB in Blender space (x right, y back, z up)."""
    return tuple((p[0], -p[2], p[1]) for p in tri)


def model(aid, entry):
    """{part or "": triangles} in Blender space."""
    return {role: [turned(tri) for tri in tris] for role, tris in triangles(MODELS / f"{aid}.glb", set(entry["parts"])).items()}


def top_at(tris, x, y, reach):
    """The highest corner or face middle near (x, y) below 0.72 m."""
    spots = [p for tri in tris for p in (*tri, tuple(sum(c) / 3 for c in zip(*tri)))]
    return max((p[2] for p in spots if abs(p[0] - x) < reach and abs(p[1] - y) < 0.12 and p[2] < 0.72), default=-1.0)


def covers(tri, x, z):
    """Whether a triangle, looked at from the front, covers the point (x, z)."""
    turns = [(b[0] - a[0]) * (z - a[2]) - (b[2] - a[2]) * (x - a[0]) for a, b in zip(tri, tri[1:] + tri[:1])]
    return abs(sum(turns)) > 1e-9 and (min(turns) >= 0 or max(turns) <= 0)


class OfficeEras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"]}
        cls.models = {aid: model(aid, cls.assets[aid]) for aid in EVERY}

    def box(self, aid):
        return touching.box_of([p for tris in self.models[aid].values() for tri in tris for p in tri])

    def test_the_chairs_match_the_office_chair(self):
        for aid in CHAIRS:
            with self.subTest(aid):
                tris = self.models[aid][""]
                self.assertAlmostEqual(top_at(tris, 0.0, -0.1, 0.12), SEAT, delta=0.03)
                for hand in (-1, 1):
                    self.assertAlmostEqual(top_at(tris, hand * 0.30, 0.0, 0.03), ARM, delta=0.02)

    def test_the_picture_is_where_the_plain_one_is_and_in_view(self):
        names = {name: k for k, (name, _) in enumerate(paints.palette_entries())}
        for aid in COMPUTERS:
            with self.subTest(aid):
                faces = [(swatch, turned(tri)) for swatch, tri in painted(MODELS / f"{aid}.glb")]
                glass = touching.box_of([p for swatch, tri in faces if swatch == names["screen"] for p in tri])
                self.assertAlmostEqual(glass[0][1], GLASS, delta=0.0005)
                self.assertAlmostEqual((glass[0][2] + glass[1][2]) / 2, MIDDLE, delta=0.002)
                for axis, size in zip((0, 2), PICTURE):
                    self.assertAlmostEqual(glass[1][axis] - glass[0][axis], size, delta=0.01)
                for x in (-0.25, -0.125, 0.0, 0.125, 0.25):
                    for z in (MIDDLE - 0.14, MIDDLE, MIDDLE + 0.14):
                        front = min((min(p[1] for p in tri), swatch) for swatch, tri in faces if covers(tri, x, z))
                        self.assertEqual(front[1], names["screen"], (x, z))

    def test_the_desk_and_the_panels_are_as_large_as_the_plain_ones(self):
        for aid, plain in (("GO_Desk_Future_01", "GO_Desk_Wood_01"), *((aid, aid.replace("_Future", "")) for aid in PANELS)):
            with self.subTest(aid):
                for got, want in zip(self.assets[aid]["size"], self.assets[plain]["size"]):
                    self.assertAlmostEqual(got, want, delta=0.03)

    def test_they_stand_hang_and_touch_the_wall_where_they_should(self):
        for aid in EVERY:
            low, high = self.box(aid)
            held = {**dict.fromkeys(WALL, high[1]), **dict.fromkeys(LAMPS, high[2])}
            self.assertAlmostEqual(held.get(aid, low[2]), 0.0, delta=0.001, msg=aid)

    def test_they_stay_light(self):
        for aid in EVERY:
            self.assertLessEqual(self.assets[aid]["triangles"], 2500 if aid in COMPUTERS else 1500, aid)

    def test_nothing_floats(self):
        for aid in EVERY:
            with self.subTest(aid):
                pieces = [piece for role, tris in self.models[aid].items() for piece in touching.split(role, tris)]
                held = {**dict.fromkeys(WALL, touching.WALL), **dict.fromkeys(LAMPS, (2, 1))}.get(aid, touching.FLOOR)
                self.assertEqual([(pieces[i].group, [round(v, 3) for v in pieces[i].box[0]]) for i in touching.loose(pieces, held)], [])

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

    def test_what_glows_has_a_light_in_it(self):
        self.assertEqual({aid for aid in EVERY if self.assets[aid].get("lights")}, set(LIT))
        for aid, role in LIT.items():
            with self.subTest(aid):
                found = json.loads((MODELS / f"{aid}.interactions.json").read_text(encoding="utf-8"))["emitters"]
                low, high = touching.box_of([p for tri in self.models[aid][role] for p in tri])
                for at in (e["position"] for e in found.values() if e["kind"] == "light"):
                    self.assertTrue(all(low[k] - 0.03 <= at[k] <= high[k] + 0.03 for k in range(3)), (at, low, high))


if __name__ == "__main__":
    unittest.main()
