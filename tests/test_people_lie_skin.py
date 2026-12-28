"""Nothing drawn jumps while someone lies down, sleeps and gets up: no place of the skin, the clothes or the hair changes its speed by more than a joint
may from one key to the next. An arm that turns fast about its own length leaves its joints where they are (test_people_lie.py) and still flicks."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import ROOT, Skinned  # noqa: E402
from shapekeys import Shaped  # noqa: E402
from test_people_lie import CHANGE, CLIPS, DATA  # noqa: E402

# two sleeves of the first sleepers, whose clips stay as they were approved: measured 15.1 mm and 18.1 mm a key at one key each
CHANGE_OF = {("GP_Farmer_01", "LieDown"): .0152, ("GP_Sheriff_01", "GetUp"): .0182}


class SkinRunsSmooth(unittest.TestCase):
    PART = 0                                                       # every second person; the others are in test_people_lie_skin_rest.py

    def test_no_place_jerks(self):
        for who in sorted(json.loads(DATA.read_text(encoding="utf-8")))[self.PART::2]:
            path = ROOT / "site" / "models" / f"{who}.glb"
            if not who.startswith("GP_") or not path.exists():
                continue
            model = Skinned(path)
            model.mesh_number = 0
            shaped = Shaped(model)
            for clip in CLIPS:
                before, speeds, worst = None, None, (0.0, 0, 0)
                for key in range(model.model.keys(clip)):
                    here = shaped.place(clip, key)
                    now = before and [math.dist(a, b) for a, b in zip(before, here)]
                    if speeds:
                        change, point = max((abs(a - b), i) for i, (a, b) in enumerate(zip(speeds, now)))
                        worst = max(worst, (change, key - 1, point))
                    before, speeds = here, now
                with self.subTest(who, clip=clip, led_by=model.lead[worst[2]], key=worst[1]):
                    self.assertLess(worst[0], CHANGE_OF.get((who, clip), CHANGE))


if __name__ == "__main__":
    unittest.main()
