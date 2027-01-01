"""The workspace decor set (art/scripts/cube_*.py, docs/assets/briefs/workspace-decor.md): every piece fits where a game puts it, stays light,
hangs together, faces outward, does not flicker, and its lamps have a light in them."""
import json
import sys
import unittest

from tests import touching
from tests.glbflicker import flicker
from tests.glbrig import cross, dot, sub
from tests.test_flush_marks import triangles as painted
from tests.test_furniture_hinges import ROOT, triangles

sys.path.insert(0, str(ROOT / "tools"))
import catalog_cube  # noqa: E402
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"


def ids(stem, *numbers):
    return tuple(f"{stem}_{n:02d}" for n in numbers)


CHAIRS = tuple(f"GO_Chair_{kind}_01" for kind in ("Gaming", "Mesh", "Executive", "Banker", "Ball"))
RUGS = ids("GH_Rug", 5, 6, 7, 8, 9) + ("GO_ChairMat_01",)
FLOOR = CHAIRS + ("GH_BeanBag_01", "GH_Pouf_01", "GI_Fridge_Mini_01", "GH_Shelf_Cube_01", "GH_Table_Record_01", "GO_Cart_01", "GH_Shelf_Ladder_01",
                  "GH_SpaceHeater_01", "GD_Balloons_01")
DESK = ("GD_ChristmasTree_03", "GD_Menorah_01")
LINES = ids("GD_StringLights", 4, 5, 6, 7) + ("GD_PhotoString_01", "GD_TinselGarland_01", "GD_Snowflakes_01", "GD_LeafGarland_01",
                                            "GD_ShamrockGarland_01", "GD_FlowerGarland_01", "GD_BirthdayBanner_01")
WALL = ids("GD_Poster", *range(2, 10)) + ids("GD_Frame_Abstract", 1, 2, 3) + ids("GD_NeonSign", 2, 3) + (
    "GD_Frame_Certificate_01", "GD_HexLights_01", "GD_Dartboard_01", "GD_WallPlanter_01", "GD_WallHanging_01", "GD_LetterBoard_01", "GD_WallFlag_01",
    "GD_Stocking_01", "GH_Shelf_Hex_01")
CEILING = ("GD_PaperLantern_01",)
EVERY = FLOOR + RUGS + DESK + LINES + WALL + CEILING
LAMPS = {**dict.fromkeys(ids("GD_StringLights", 4, 5, 6, 7), "Bulbs"), **dict.fromkeys(ids("GD_NeonSign", 2, 3), "Tubes"), "GD_HexLights_01": "Panels",
         "GD_Menorah_01": "Flames", "GH_SpaceHeater_01": "Lamp"}
# where the last E of COFFEE and the F of FOCUS have ink, and where they have none (x, height)
WRITING = (("GD_Poster_06", "black", (0.1372, -0.1973), (0.1727, -0.1973)), ("GD_Poster_09", "paint_white", (-0.0870, -0.1559), (-0.0652, -0.1559)))
SEAT, ARM = 0.53, 0.697                  # the heights of GO_Chair_Office_01's seat and arm pads: who sits there sits in these


def manifest():
    return {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]}


def model(aid, entry):
    """{part or "": triangles} in Blender space (x right, y back, z up)."""
    found = triangles(MODELS / f"{aid}.glb", set(entry["parts"]))
    return {role: [tuple((p[0], -p[2], p[1]) for p in tri) for tri in tris] for role, tris in found.items()}


def top_at(tris, x, y, reach=0.03):
    """The highest corner or face middle near (x, y) below 0.72 m."""
    spots = [p for tri in tris for p in (*tri, tuple(sum(c) / 3 for c in zip(*tri)))]
    return max((p[2] for p in spots if abs(p[0] - x) < reach and abs(p[1] - y) < 0.12 and p[2] < 0.72), default=None)


def side(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def covers(tri, p):
    """Whether a triangle, looked at along its third axis, covers the point p."""
    turns = [side(tri[i - 1], tri[i], p) for i in range(3)]
    return abs(side(*tri)) > 1e-9 and (min(turns) >= 0 or max(turns) <= 0)


def along_edges(tri, steps=12):
    """Points along the three edges of a triangle."""
    for i in range(3):
        for k in range(steps):
            yield tuple(a + (b - a) * k / steps for a, b in zip(tri[i - 1], tri[i]))


def ground(tris, at):
    """The height of the highest face under (or up to 6 mm over) a point: 1 km down if there is none."""
    found = [-1000.0]
    for tri in tris:
        if covers(tri, at):
            whole = side(*tri)
            z = sum(side(tri[i - 2], tri[i - 1], at) / whole * tri[i][2] for i in range(3))
            if z < at[2] + 0.006:
                found.append(z)
    return max(found)


class Workspace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets = manifest()
        cls.models = {aid: model(aid, cls.assets[aid]) for aid in EVERY}

    def box(self, aid):
        return touching.box_of([p for tris in self.models[aid].values() for tri in tris for p in tri])

    def check_box(self, names, low, high):
        for aid in names:
            with self.subTest(aid):
                got = self.box(aid)
                for axis, name in enumerate("xyz"):
                    self.assertGreaterEqual(got[0][axis], low[axis] - 0.001, name)
                    self.assertLessEqual(got[1][axis], high[axis] + 0.001, name)

    def test_every_model_of_the_set_is_looked_at(self):
        self.assertEqual(set(EVERY), set(catalog_cube.ASSETS_CUBE))

    def test_they_fit_their_places(self):
        self.check_box(FLOOR, (-0.4, -0.4, 0.0), (0.4, 0.4, 1.63))
        self.check_box(RUGS, (-0.65, -0.65, 0.0), (0.65, 0.65, 0.07))
        self.check_box(DESK, (-0.175, -0.15, 0.0), (0.175, 0.15, 0.5))
        self.check_box(WALL, (-0.7, -0.2, -0.41), (0.7, 0.0, 0.35))
        self.check_box(LINES, (-0.7, -0.2, -0.7), (0.7, 0.0, 0.05))

    def test_they_touch_the_floor_and_the_wall(self):
        for aid in FLOOR + RUGS + DESK:
            self.assertAlmostEqual(self.box(aid)[0][2], 0.0, delta=0.001, msg=aid)
        for aid in LINES + WALL:
            self.assertAlmostEqual(self.box(aid)[1][1], 0.0, delta=0.001, msg=aid)

    def test_they_stay_light(self):
        for aid in EVERY:
            self.assertLessEqual(self.assets[aid]["triangles"], 1500 if aid in FLOOR else 1000, aid)

    def test_nothing_floats(self):
        for aid in EVERY:
            with self.subTest(aid):
                pieces = [piece for role, tris in self.models[aid].items() for piece in touching.split(role, tris)]
                if aid in CEILING:                                   # it hangs by the topmost piece
                    top = max(piece.box[1][2] for piece in pieces)
                    loose = touching.loose(pieces, (2, 1)) if top > -1e-6 else list(range(len(pieces)))
                else:
                    loose = touching.loose(pieces, touching.WALL if aid in LINES + WALL else touching.FLOOR)
                self.assertEqual([(pieces[i].group, [round(v, 3) for v in pieces[i].box[0]]) for i in loose], [])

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

    def test_the_chairs_match_the_office_chair(self):
        for aid in CHAIRS:
            with self.subTest(aid):
                tris = self.models[aid][""]
                self.assertAlmostEqual(top_at(tris, 0.0, -0.1, 0.12), SEAT, delta=0.03)
                if aid != "GO_Chair_Ball_01":                        # a ball has no arms
                    for hand in (-1, 1):
                        self.assertAlmostEqual(top_at(tris, hand * 0.30, 0.0), ARM, delta=0.02)

    def test_each_lamp_has_a_light_in_it(self):
        for aid, role in LAMPS.items():
            with self.subTest(aid):
                found = json.loads((MODELS / f"{aid}.interactions.json").read_text(encoding="utf-8"))["emitters"]
                lights = [e["position"] for e in found.values() if e["kind"] == "light"]
                self.assertTrue(lights)
                low, high = touching.box_of([p for tri in self.models[aid][role] for p in tri])
                for at in lights:
                    self.assertTrue(all(low[k] - 0.03 <= at[k] <= high[k] + 0.03 for k in range(3)), (at, low, high))
                    self.assertLess(abs(at[0] - (low[0] + high[0]) / 2), 0.1, "the light is to one side of what glows")

    def test_what_stands_in_a_slot_stands_on_something_and_in_nothing(self):
        for aid in EVERY:
            path = MODELS / f"{aid}.interactions.json"
            slots = json.loads(path.read_text(encoding="utf-8")).get("slots", {}) if path.exists() else {}
            tris = [tri for part in self.models[aid].values() for tri in part]
            for name, slot in slots.items():
                with self.subTest(aid, slot=name):
                    at, size = slot["position"], slot["size"]
                    wires = aid == "GI_Fridge_Mini_01" and name != "ShelfLow"                # one looks between them, off the middle one
                    for u, v in ((0, 0),) if wires else ((0, 0), (-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3)):
                        spot = (at[0] + u * size[0], at[1] + v * size[1], at[2])
                        self.assertLess(at[2] - ground(tris, spot), 0.008)
                    low = [at[0] - size[0] / 2 + 0.004, at[1] - size[1] / 2 + 0.004, at[2] + 0.004]
                    high = [at[0] + size[0] / 2 - 0.004, at[1] + size[1] / 2 - 0.004, at[2] + size[2] - 0.004]
                    inside = [p for tri in tris for p in along_edges(tri) if all(low[k] < p[k] < high[k] for k in range(3))]
                    self.assertEqual(inside, [])

    def test_the_balloons_are_apart(self):
        pieces = touching.split("", self.models["GD_Balloons_01"][""])
        balloons = [q for q in pieces if len(q.faces) > 60]
        ribbons = [q for q in pieces if q.box[1][2] - q.box[0][2] > 0.5]
        self.assertEqual(len(balloons), 5)
        self.assertTrue(ribbons)
        for i, a in enumerate(balloons):
            for b in balloons[:i] + ribbons:
                self.assertFalse(touching.meet(a.box, b.box) and touching.touching(a, b), (a.box, b.box))

    def test_the_writing_reads_from_the_front(self):
        """An E and an F have their stem on the left and are open at the right, above or below the middle bar."""
        for aid, ink, stem, clear in WRITING:
            with self.subTest(aid):
                names = {name: k for k, (name, _) in enumerate(paints.palette_entries())}
                faces = [tri for swatch, tri in painted(MODELS / f"{aid}.glb") if swatch == names[ink]]
                self.assertTrue(any(covers(tri, stem) for tri in faces), "no stem")
                self.assertFalse(any(covers(tri, clear) for tri in faces), "ink where the letter is open")


if __name__ == "__main__":
    unittest.main()
