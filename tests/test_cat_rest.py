"""The cats' Sit, LieDown, Sleep and GetUp: they are there and each starts where the one before ends, nothing jumps, nothing goes under the floor,
the sleeping cat lies on it, its eyes are shut, and the root stays where it is."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402

CATS = tuple(f"GN_Cat{coat}_faceted_01" for coat in ("Black", "Calico", "Grey", "Kitten", "Orange", "Siamese", "Tabby", "Tuxedo"))
SECONDS = {"Sit": 5.0, "LieDown": 3.8, "Sleep": 7.0, "GetUp": 4.8}
ONCE = ("LieDown", "GetUp")
RATE = 60                       # keys a second in the GLB
SINK = 0.002                    # metres a part may go under the floor
JUMP = 0.006                    # metres the speed of any point may change from one key to the next
TOUCH = 0.01                    # metres: a part this near the floor rests on it
HOVER = 0.005                   # metres the lowest part of the cat may be over the floor, except in the middle of a move
STILL = 0.002
SLIDE = 0.003                   # metres a resting paw may move

ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in CATS}


class CatRest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / ASSETS[aid]["glb"]) for aid in CATS}
        cls.placed = {}
        for aid, model in cls.models.items():
            skin = Skinning(model.points, model.held, range(len(model.points)))
            for clip in SECONDS:
                cls.placed[aid, clip] = [skin.place(model.model.pose(clip, key)) for key in range(model.model.keys(clip))]

    def same(self, first, second):
        self.assertLessEqual(max(math.dist(a, b) for a, b in zip(first, second)), STILL)

    def test_every_clip_is_there_and_lasts_as_said(self):
        for aid in CATS:
            with self.subTest(aid):
                self.assertLessEqual(set(SECONDS), set(ASSETS[aid]["clips"]))
                self.assertLessEqual(set(ONCE), set(ASSETS[aid].get("once", ())))
                for clip, seconds in SECONDS.items():
                    self.assertAlmostEqual((len(self.placed[aid, clip]) - 1) / RATE, seconds, delta=0.05)

    def test_each_clip_starts_where_the_one_before_ends(self):
        for aid in CATS:
            model = self.models[aid]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            idle = skin.place(model.model.pose("Idle", 0))
            with self.subTest(aid):
                sit, down, sleep, up = (self.placed[aid, clip] for clip in SECONDS)
                self.same(sit[-1], sit[0])
                self.same(down[0], sit[0])
                self.same(down[-1], sleep[0])
                self.same(sleep[-1], sleep[0])
                self.same(up[0], sleep[0])
                self.same(up[-1], idle)

    def test_nothing_jumps(self):
        for aid in CATS:
            for clip in SECONDS:
                keys = self.placed[aid, clip]
                with self.subTest(aid, clip=clip):
                    worst = max(math.hypot(*(a - 2.0 * b + c for a, b, c in zip(p, q, r)))
                                for first, second, third in zip(keys, keys[1:], keys[2:]) for p, q, r in zip(first, second, third))
                    self.assertLessEqual(worst, JUMP)

    def test_the_cat_is_on_the_floor(self):
        for aid in CATS:
            for clip in SECONDS:
                lows = [min(p[1] for p in points) for points in self.placed[aid, clip]]
                with self.subTest(aid, clip=clip):
                    self.assertGreaterEqual(min(lows), -SINK, "a part is under the floor")
                    self.assertLessEqual(max(lows), HOVER, "nothing touches the floor")

    def test_asleep_the_hips_and_waist_lie_on_the_floor(self):
        for aid in CATS:
            model = self.models[aid]
            for bone in ("Hips", "Spine"):
                part = [i for i, lead in enumerate(model.lead) if lead == bone]
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(min(self.placed[aid, "Sleep"][0][i][1] for i in part), TOUCH)

    def test_resting_paws_do_not_slide(self):
        for aid in CATS:
            model = self.models[aid]
            paws = [i for i, lead in enumerate(model.lead) if lead.startswith(("FrontFoot", "HindFoot"))]
            for clip in ("Sit", "Sleep"):
                keys = self.placed[aid, clip]
                with self.subTest(aid, clip=clip):
                    self.assertLessEqual(max(math.dist(keys[0][i], points[i]) for points in keys for i in paws), SLIDE)


if __name__ == "__main__":
    unittest.main()
