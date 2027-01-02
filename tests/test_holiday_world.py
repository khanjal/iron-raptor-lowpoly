"""Holidays around the world (art/scripts/holiday_world.py, docs/assets/briefs/holiday.md): everything stands on its foot, holds together and does not
flicker, and the candles of the kinara and the letters of the dreidel are in their right places (standard library only)."""
import json
import unittest

from tests.glbflicker import flicker
from tests.test_attached import _box, _meet, touches
from tests.test_carried import extent
from tests.test_flush_marks import MODELS, triangles
from tools import paints
from tools.catalog_holiday_world import ASSETS_HOLIDAY_WORLD

LIMITS = {"GD_TangerineTree_01": 3500, "GD_Sabzeh_01": 2800}                # triangles; 1600 for everything else
SWATCHES = [name for name, _hex in paints.palette_entries()]
RED, GREEN, BLACK, WHITE, FLAME = (SWATCHES.index(name) for name in ("cloth_red", "tractor_green", "black", "paint_white", "glow_amber"))


def middles(tris, gap=0.004):
    """The middle in x of each run of points that lies apart from the next by more than the gap."""
    xs = sorted({round(p[0], 5) for tri in tris for p in tri})
    runs = [[xs[0]]]
    for a, b in zip(xs, xs[1:]):
        if b - a > gap:
            runs.append([])
        runs[-1].append(b)
    return [(run[0] + run[-1]) / 2 for run in runs]


def shells(tris):
    """The connected pieces of a model, each a list of triangles."""
    groups = []
    for tri in tris:
        corners = {tuple(round(c, 5) for c in p) for p in tri}
        joined = [g for g in groups if g[0] & corners]
        groups = [g for g in groups if not g[0] & corners]
        groups.append((corners.union(*(g[0] for g in joined)), [tri, *(t for g in joined for t in g[1])]))
    return [g[1] for g in groups]


def loose(name):
    """The pieces that nothing connects to the one on the floor, every mesh of the file counted (flames and panes are meshes of their own)."""
    parts = shells([tri for _swatch, tri in triangles(MODELS / f"{name}.glb")])
    boxes = [_box(p) for p in parts]
    first = min(range(len(parts)), key=lambda i: boxes[i][1][0])
    joined, left = [first], set(range(len(parts))) - {first}
    for i in joined:                                                # grows as it is walked
        near = [j for j in left if _meet(boxes[i], boxes[j]) and touches(parts[i], parts[j])]
        joined += near
        left -= set(near)
    return [boxes[j] for j in left]


class HolidayWorld(unittest.TestCase):
    def test_each_stands_on_its_foot_within_the_budget(self):
        for name in ASSETS_HOLIDAY_WORLD:
            with self.subTest(name):
                tris = triangles(MODELS / f"{name}.glb")
                self.assertLessEqual(len(tris), LIMITS.get(name, 1600))
                self.assertAlmostEqual(extent([p for _swatch, tri in tris for p in tri])[1][0], 0.0, delta=0.0005)

    def test_nothing_floats(self):
        for name in ASSETS_HOLIDAY_WORLD:
            with self.subTest(name):
                self.assertEqual(loose(name), [])

    def test_nothing_flickers(self):
        for name in ASSETS_HOLIDAY_WORLD:
            with self.subTest(name):
                self.assertEqual(flicker(triangles(MODELS / f"{name}.glb")), [])


class Tree(unittest.TestCase):
    def test_all_fruit_is_one_color_and_hangs_clear_of_the_envelopes(self):
        names = [(SWATCHES[s], tri) for s, tri in triangles(MODELS / "GD_TangerineTree_01.glb")]
        self.assertEqual({n for n, _tri in names if "orange" in n}, {"basket_orange"})
        fruit = shells([tri for n, tri in names if n == "basket_orange"])
        red = shells([tri for n, tri in names if n == "label_red" and min(p[1] for p in tri) > 0.3])
        self.assertGreaterEqual(len(fruit), 20)
        self.assertGreaterEqual(len(red), 5)
        for paper in red:
            self.assertFalse([1 for ball in fruit if _meet(_box(paper), _box(ball)) and touches(paper, ball)])


class Lights(unittest.TestCase):
    def test_the_candles_stand_red_black_green_from_the_viewers_left(self):
        """Seen from the front (+Z in the file) the viewer's left is -x."""
        tris = triangles(MODELS / "GD_Kinara_01.glb")
        red, black, green = (middles([tri for s, tri in tris if s == colour]) for colour in (RED, BLACK, GREEN))
        self.assertEqual([len(red), len(black), len(green)], [3, 1, 3])
        self.assertLess(max(red), black[0])
        self.assertLess(black[0], min(green))

    def test_every_candle_has_a_flame_of_its_own_over_it(self):
        tris = triangles(MODELS / "GD_Kinara_01.glb")
        flames = middles([tri for s, tri in tris if s == FLAME])
        candles = sorted(x for colour in (RED, BLACK, GREEN) for x in middles([tri for s, tri in tris if s == colour]))
        self.assertEqual(len(flames), 7)
        for flame, candle in zip(flames, candles):
            self.assertAlmostEqual(flame, candle, delta=0.001)
            top = max(p[1] for s, tri in tris if s in (RED, BLACK, GREEN) for p in tri if abs(p[0] - candle) < 0.015)
            burning = [p[1] for s, tri in tris if s == FLAME for p in tri if abs(p[0] - candle) < 0.015]
            self.assertLess(min(burning), top)                            # its foot is in the candle
            self.assertGreater(max(burning), top + 0.015)

    def test_what_burns_gives_light(self):
        for name, part in (("GD_Kinara_01", "Flames"), ("GD_Diya_01", "Flames"), ("GD_Fanous_01", "Glass")):
            with self.subTest(name):
                doc = json.loads((MODELS / f"{name}.interactions.json").read_text(encoding="utf-8"))
                self.assertEqual(doc["parts"][part]["kind"], "lamp")
                self.assertEqual([e["part"] for e in doc["emitters"].values() if e["kind"] == "light"], [part])


# Where each letter has ink and where it has none, on a field from -1 to 1 each way with its head up, as (across, up).
INK = {"nun": (((0.3, 0.0), (-0.3, -0.7)), ((-0.4, 0.0), (-0.4, 0.65))),
       "gimel": (((0.31, 0.0), (-0.2, -0.58)), ((-0.4, 0.3), (0.0, -0.75))),
       "hei": (((0.45, 0.0), (-0.42, -0.3), (-0.4, 0.65)), ((-0.42, 0.42), (0.0, -0.3))),
       "shin": (((0.0, -0.65), (-0.55, 0.0), (-0.05, 0.0), (0.52, 0.0)), ((-0.3, 0.3), (0.25, 0.3)))}


def _inside(p, tri):
    turns = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(tri, tri[1:] + tri[:1])]
    return all(t >= 0 for t in turns) or all(t <= 0 for t in turns)


class Dreidel(unittest.TestCase):
    """Its handle points to -x. Held with the handle up, a side's right hand is the handle crossed with the way it faces."""
    HALF, FIELD = 0.0225, 0.0155
    SIDES = {"nun": (0, 0, 1), "gimel": (0, -1, 0), "hei": (0, 0, -1), "shin": (0, 1, 0)}   # each next letter on the left of the last, as Hebrew is read

    def test_each_side_has_its_letter_the_right_way_round(self):
        letters = [tri for s, tri in triangles(MODELS / "GD_Dreidel_01.glb") if s == WHITE]
        for name, (_x, y, z) in self.SIDES.items():
            right = (0, z, -y)                                            # (-1, 0, 0) x (0, y, z)
            flat = []
            for tri in letters:
                if all(abs((p[1] - self.HALF) * y + p[2] * z - self.HALF) < 1e-4 for p in tri):
                    flat.append([(((p[1] - self.HALF) * right[1] + p[2] * right[2]) / self.FIELD, -p[0] / self.FIELD) for p in tri])
            ink, none = INK[name]
            for spots, wanted in ((ink, True), (none, False)):
                for spot in spots:
                    with self.subTest(name, spot=spot):
                        self.assertEqual(any(_inside(spot, tri) for tri in flat), wanted)


if __name__ == "__main__":
    unittest.main()
