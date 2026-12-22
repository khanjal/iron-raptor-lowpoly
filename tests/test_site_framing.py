"""A model stands clear of the viewer's buttons and hint (site/framing.js), also a tall one on a small phone (needs Node)."""
import json
import math
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMING = (ROOT / "site" / "framing.js").read_text(encoding="utf-8")
NODE = shutil.which("node")
TAN = math.tan(math.radians(35 / 2))        # the viewer's camera
LENGTH = math.sqrt(0.7 ** 2 + 0.42 ** 2 + 1)
DIR = [0.7 / LENGTH, 0.42 / LENGTH, 1 / LENGTH]
FREE = 0.6                                  # of the height, about a 360 pixel wide phone


@unittest.skipUnless(NODE, "node is not installed")
class Framing(unittest.TestCase):
    def run_js(self, expression):
        script = f"{FRAMING}\nprocess.stdout.write(JSON.stringify({expression}));"
        run = subprocess.run([NODE, "--input-type=module"], input=script, capture_output=True, encoding="utf-8", check=True)
        return json.loads(run.stdout)

    def test_the_buttons_and_the_hint_are_taken_off_the_stage(self):
        self.assertEqual({"top": 45, "bottom": 30}, self.run_js("insets(300, 45, 270)"))
        self.assertEqual({"top": 45, "bottom": 0}, self.run_js("insets(300, 45, 300)"))

    def test_a_very_low_stage_keeps_room_for_the_model(self):
        taken = self.run_js("insets(100, 45, 50)")
        self.assertAlmostEqual(55, taken["top"] + taken["bottom"])

    def test_every_model_fits_the_free_part_from_all_round(self):
        models = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]
        sizes = [m["size"] for m in models]
        tan_h = TAN * 360 / 311
        found = self.run_js(f"{json.dumps(sizes)}.map((s) => fitDistance(s, {json.dumps(DIR)}, {TAN * FREE}, {tan_h}))")
        flat = math.hypot(DIR[0], DIR[2])
        for model, dist in zip(models, found):
            w, h, d = model["size"]
            for turn in range(0, 360, 15):
                for x, z in ((w, d), (w, -d), (-w, d), (-w, -d)):
                    angle = math.atan2(z, x) + math.radians(turn)
                    out, side = math.hypot(x, z) / 2 * math.cos(angle), math.hypot(x, z) / 2 * math.sin(angle)
                    for y in (-h / 2, h / 2):
                        depth = dist * 1.05 - out * flat - y * DIR[1]        # 1.05: the viewer's margin
                        self.assertLessEqual(abs(y * flat - out * DIR[1]), depth * TAN * FREE, model["id"])
                        self.assertLessEqual(abs(side), depth * tan_h, model["id"])

    def test_the_viewer_frames_with_it(self):
        viewer = (ROOT / "site" / "viewer.js").read_text(encoding="utf-8")
        self.assertIn("setViewOffset(w, h, 0, (bottom - top) / 2, w, h)", viewer)
        self.assertIn("fitDistance(home.size", viewer)


if __name__ == "__main__":
    unittest.main()
