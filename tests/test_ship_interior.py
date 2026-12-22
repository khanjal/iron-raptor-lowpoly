"""The alien ship's trophies, trophy cases and helm consoles, read from their GLBs and interactions.json. Standard library only."""
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"
CASES = sorted(p.stem for p in MODELS.glob("SF_TrophyCa*.glb"))
HELMS = sorted(p.stem for p in MODELS.glob("SF_Helm*.glb"))
TROPHIES = sorted(p.stem for p in MODELS.glob("SF_Trophy*.glb") if p.stem not in CASES)


def points(model):
    """(x, height, z) of every corner of a model as exported."""
    return [position for _, position, _, _ in paints.read_vertices(MODELS / f"{model}.glb")]


def entry(model):
    return json.loads((MODELS / f"{model}.interactions.json").read_text(encoding="utf-8"))


class Trophies(unittest.TestCase):
    def test_every_trophy_fits_a_niche_on_its_round_foot(self):
        self.assertTrue(TROPHIES)
        for model in TROPHIES:
            pts = points(model)
            self.assertLessEqual(max(y for _, y, _ in pts), 0.36, model)
            self.assertLessEqual(2 * max(math.hypot(x, z) for x, y, z in pts if y > 0.033), 0.201, model)
            self.assertAlmostEqual(2 * max(math.hypot(x, z) for x, y, z in pts if y < 0.001), 0.14, 2, model)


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


class Helms(unittest.TestCase):
    def test_every_style_has_the_same_controls_screens_and_use_point(self):
        self.assertEqual(len(HELMS), 3)
        for model in HELMS:
            data = entry(model)
            self.assertEqual(set(data["parts"]), {f"Control_{n}" for n in ("Heading", "Height", "Power", "Scanner", "Gear", "Beam")}, model)
            self.assertEqual(set(data["surfaces"]), {"Screen_Heading", "Screen_Ship", "Screen_Scan", "Lamp_Strip"}, model)
            self.assertEqual(data["slots"]["Use"]["position"], [0.0, -0.62, 0.0], model)
            nodes = {where[0] for where, _, _, _ in paints.read_vertices(MODELS / f"{model}.glb")}
            self.assertLessEqual(set(data["surfaces"]) | set(data["parts"]), nodes, model)


if __name__ == "__main__":
    unittest.main()
