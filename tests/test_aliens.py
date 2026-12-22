"""The alien races together: three of each, rigged with their clips and within budget, told apart by their black shapes, and every race
looked at by its own tests/test_alien_<race>.py (what each model is held to is in tests/aliencheck.py)."""
import json
import re
import unittest
from itertools import combinations
from pathlib import Path

from tests import alienlimbs, glbrig
from tests.test_flush_marks import triangles
from tools import paints

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"
MANIFEST = MODELS.parent / "manifest.json"
RACES = ("energy-being", "insectoid", "crawler", "synthetic-biologic", "signal-intelligence", "watcher", "phase-entity")
TRIANGLES = (1500, 3700)
CELLS = 32                       # the grid a silhouette is drawn on
ALIKE = 0.7                      # two silhouettes may not overlap more than this from both the front and the side


def group():
    assets = json.loads(MANIFEST.read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a["id"].startswith("GA_")]


def race(asset):
    return asset["type"].rsplit("/", 1)[1]


def silhouette(posed, axis):
    """The cells a model covers seen along glTF `axis` (2: from the front, 0: from the side), scaled to fit and centred."""
    flat = 2 - axis
    lo = [min(box[0][k] for box in posed.boxes) for k in (flat, 1)]
    hi = [max(box[1][k] for box in posed.boxes) for k in (flat, 1)]
    scale = (CELLS - 1) / max(hi[0] - lo[0], hi[1] - lo[1])
    shift = [(CELLS - 1 - (hi[k] - lo[k]) * scale) / 2 for k in (0, 1)]
    cells = set()
    for i, part in enumerate(posed.parts):
        for f in range(len(part.faces)):
            tri = [((p[flat] - lo[0]) * scale + shift[0], (p[1] - lo[1]) * scale + shift[1]) for p in posed.triangle(i, f)]
            cells.update(covered(tri))
    return cells


def covered(tri):
    """The grid points inside a triangle of grid coordinates, and the ones its corners fall on."""
    (ax, ay), (bx, by), (cx, cy) = tri
    out = {(round(x), round(y)) for x, y in tri}
    area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if abs(area) < 1e-9:
        return out
    for x in range(int(min(ax, bx, cx)), int(max(ax, bx, cx)) + 2):
        for y in range(int(min(ay, by, cy)), int(max(ay, by, cy)) + 2):
            u = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / area
            v = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / area
            if u >= 0 and v >= 0 and u + v <= 1:
                out.add((x, y))
    return out


class Group(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets = group()
        cls.models = {a["id"]: alienlimbs.load(a["id"]) for a in cls.assets}

    def test_three_of_each_race(self):
        self.assertEqual(sorted(race(a) for a in self.assets), sorted(RACES * 3))

    def test_rigged_with_an_idle_and_two_ways_of_moving_within_budget(self):
        for a in self.assets:
            with self.subTest(a["id"]):
                moving = {"Walk", "Run"} if "Walk" in a["clips"] else {"Hover", "Dash"}
                self.assertTrue(a["rigged"])
                self.assertLessEqual(moving | {"Idle"}, set(a["clips"]))
                self.assertTrue(TRIANGLES[0] <= a["triangles"] <= TRIANGLES[1], a["triangles"])

    def test_every_silhouette_is_its_own(self):
        shapes = {name: [silhouette(glbrig.Posed(m, m.pose()), axis) for axis in (2, 0)] for name, m in self.models.items()}
        for a, b in combinations(shapes, 2):
            with self.subTest(a=a, b=b):
                overlap = [len(x & y) / len(x | y) for x, y in zip(shapes[a], shapes[b])]
                self.assertLess(min(overlap), ALIKE)

    def test_swatches_name_the_colours_the_scripts_ask_for(self):
        """A colour is a place in the palette: appended to by two branches at once, a built model would show another's colour."""
        names = [name for name, _ in paints.palette_entries()]
        asked = set()
        for script in (MODELS.parents[1] / "art" / "scripts").glob("alien_*.py"):
            asked.update(re.findall(r'"([a-z]+(?:_[a-z]+)*)"', script.read_text(encoding="utf-8")))
        for a in self.assets:
            with self.subTest(a["id"]):
                used = {names[swatch] for swatch, _ in triangles(MODELS / f"{a['id']}.glb")}
                self.assertEqual(used - asked, set())

    def test_every_alien_is_looked_at_by_its_race(self):
        tested = {p.stem for p in Path(__file__).parent.glob("test_alien_*.py")}
        self.assertEqual({a["id"].split("_")[1] for a in self.assets}, {line.split('"')[1] for p in tested for line in
                         (Path(__file__).parent / f"{p}.py").read_text(encoding="utf-8").splitlines() if line.startswith('    race = "')})


if __name__ == "__main__":
    unittest.main()
