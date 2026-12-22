"""The alien ship's trophies and trophy cases, read from their GLBs and interactions.json. Standard library only."""
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import paints  # noqa: E402
from tests.test_flush_marks import triangles  # noqa: E402

MODELS = ROOT / "site" / "models"
CASES = sorted(p.stem for p in MODELS.glob("SF_TrophyCa*.glb"))
TROPHIES = sorted(p.stem for p in MODELS.glob("SF_Trophy*.glb") if p.stem not in CASES)
TALL = "SF_TrophyStop_01"                  # stands on the floor, on the clod it was pulled up with, not in a niche
SLIM = ("SF_TrophyCow_01", "SF_TrophyCorn_01", "SF_TrophyHat_01", "SF_TrophyHat_02")          # the first four keep their narrower limit
NICHE = tuple(model for model in TROPHIES if model != TALL)


def points(model):
    """(x, height, z) of every corner of a model as exported."""
    return [position for _, position, _, _ in paints.read_vertices(MODELS / f"{model}.glb")]


def entry(model):
    return json.loads((MODELS / f"{model}.interactions.json").read_text(encoding="utf-8"))


def reach(model, above):
    """How far across a model is above the height `above`, about its middle."""
    return 2 * max(math.hypot(x, z) for x, y, z in points(model) if y > above)


def crosses(p, q, tri):
    """Whether the segment p-q passes through a triangle (touching its plane does not count)."""
    a, b, c = tri
    u, v, d = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)], [q[i] - p[i] for i in range(3)]
    h = (d[1] * v[2] - d[2] * v[1], d[2] * v[0] - d[0] * v[2], d[0] * v[1] - d[1] * v[0])
    det = sum(u[i] * h[i] for i in range(3))
    if abs(det) < 1e-12:
        return False
    s = [p[i] - a[i] for i in range(3)]
    k = sum(s[i] * h[i] for i in range(3)) / det
    w = (s[1] * u[2] - s[2] * u[1], s[2] * u[0] - s[0] * u[2], s[0] * u[1] - s[1] * u[0])
    m = sum(d[i] * w[i] for i in range(3)) / det
    t = sum(v[i] * w[i] for i in range(3)) / det
    return k >= 0 and m >= 0 and k + m <= 1 and 0 < t < 1


def box(tri):
    return [min(p[i] for p in tri) for i in range(3)], [max(p[i] for p in tri) for i in range(3)]


def boxes_meet(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


def boxed(tris):
    return [(tri, box(tri)) for tri in tris]


def collide(ours, theirs):
    """Whether any triangle of `ours` passes through one of `theirs` (each with its box): an edge of either crossing the face of the other."""
    around = box([p for tri in ours for p in tri])
    near = [(tri, bounds) for tri, bounds in theirs if boxes_meet(bounds, around)]
    for tri in ours:
        bounds = box(tri)
        for other, other_bounds in near:
            if boxes_meet(bounds, other_bounds) and (any(crosses(tri[i - 1], tri[i], other) for i in range(3))
                                                     or any(crosses(other[i - 1], other[i], tri) for i in range(3))):
                return True
    return False


class Trophies(unittest.TestCase):
    def test_every_trophy_fits_a_niche_on_its_round_foot(self):
        self.assertTrue(NICHE)
        for model in NICHE:
            pts = points(model)
            self.assertLessEqual(max(y for _, y, _ in pts), 0.36, model)
            self.assertLessEqual(reach(model, 0.033), 0.201 if model in SLIM else 0.281, model)
            self.assertAlmostEqual(2 * max(math.hypot(x, z) for x, y, z in pts if y < 0.001), 0.14, 2, model)

    def test_the_tall_trophy_stays_within_its_place(self):
        self.assertLessEqual(max(y for _, y, _ in points(TALL)), 1.0)
        self.assertLessEqual(reach(TALL, -1), 0.55)

    def test_every_trophy_has_rank_metal_to_paint(self):
        gold = [name for name, _ in paints.palette_entries()].index("gold")
        for model in TROPHIES:
            self.assertIn(gold, {swatch for _, _, _, swatch in paints.read_vertices(MODELS / f"{model}.glb")}, model)

    def test_every_trophy_stands_clear_of_every_case(self):
        # a trophy is set on the front niche of each ring (all six are alike, and that one faces the way the trophy does), lifted a
        # hair off the shelf, and none of its triangles may pass through a wall, post, lamp or shelf
        stands = {model: [tri for _, tri in triangles(MODELS / f"{model}.glb")] for model in NICHE}
        for case in CASES:
            furniture = boxed(tri for _, tri in triangles(MODELS / f"{case}.glb"))
            for spot, slot in entry(case)["slots"].items():
                if not spot.endswith("_1"):
                    continue
                x, y, z = slot["position"]                    # Blender's axes; glTF is (x, z, -y)
                niche = box([(x - 0.15, z, -y - 0.15), (x + 0.15, z + 0.37, 0.15 - y)])
                walls = [(tri, bounds) for tri, bounds in furniture if boxes_meet(bounds, niche)]
                for model, stand in stands.items():
                    placed = [[(px + x, py + z + 0.0015, pz - y) for px, py, pz in tri] for tri in stand]
                    self.assertFalse(collide(placed, walls), f"{model} in {case} niche {spot}")

    def test_a_trophy_through_a_wall_is_caught(self):
        wall = boxed([((0.0, 0.0, -1.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))])
        self.assertTrue(collide([((-0.1, 0.2, 0.0), (0.1, 0.2, 0.0), (0.1, 0.3, 0.0))], wall))
        self.assertFalse(collide([((0.1, 0.2, 0.0), (0.2, 0.2, 0.0), (0.2, 0.3, 0.0))], wall))


class Cases(unittest.TestCase):
    def test_nothing_sticks_out_where_a_carried_box_passes(self):
        self.assertEqual(len(CASES), 16)
        for model in CASES:
            self.assertLessEqual(max(math.hypot(x, z) for x, y, z in points(model) if y < 1.2), 0.501, model)      # (read_vertices rounds to 1 mm)

    def test_every_niche_rides_on_its_ring(self):
        for model in CASES:
            rings = 3 if "Carousel" in model else int(model[-2:])
            slots = entry(model)["slots"]
            self.assertEqual({name: slot["part"] for name, slot in slots.items() if name not in ("Top", "Plaque")},
                             {f"{r}_{n}": f"Ring{r}" for r in range(1, rings + 1) for n in range(1, 7)}, model)
            self.assertEqual(slots["Top"]["part"], "Honor", model)
            self.assertIn("Plaque", slots, model)

    def test_every_niche_and_the_top_have_a_lamp_of_their_own(self):
        for model in CASES:
            data = entry(model)
            nodes = {where[0] for where, _, _, _ in paints.read_vertices(MODELS / f"{model}.glb")}
            lamps = {f"Lamp_Niche_{name}" for name in data["slots"] if name not in ("Top", "Plaque")} | {"Lamp_Top"}
            self.assertEqual({node for node in nodes if node.startswith("Lamp_")}, lamps, model)
            self.assertEqual(set(data["surfaces"]), lamps, model)
            self.assertFalse(lamps & set(data["parts"]), f"{model}: a lamp is not a moving part")

    def test_a_carousel_niche_declared_hidden_is_behind_the_cover(self):
        for model in (m for m in CASES if "Carousel" in m):
            data = entry(model)
            for name, (first, last) in data["hidden"].items():
                x, y, _ = data["slots"][name]["position"]          # Blender's axes: +Y is the back
                rest = math.degrees(math.atan2(y, x))
                for turn in (first, last):
                    middle = (rest + turn) % 360
                    # the whole 60 degree sector lies within the cover's 95 degrees either side of the back
                    self.assertLessEqual(abs(middle - 90) + 30, 95.2, f"{model} {name} at {turn}")
            for ring in (1, 2, 3):
                spans = [data["hidden"][f"{ring}_{n}"] for n in range(1, 7)]
                fewest = min(sum((turn - a) % 360 <= (b - a) % 360 for a, b in spans) for turn in range(360))
                self.assertGreaterEqual(fewest, 2, f"{model} ring {ring}")


if __name__ == "__main__":
    unittest.main()
