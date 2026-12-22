"""The gaits: each plays at the speed the manifest says, with its planted feet still on the ground that goes back and no foot under it."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402

WALKS = ("Walk", "WalkFast")
GAITS = (*WALKS, "Jog", "PlayerWalk", "Run", "Sprint")
RATE = 60                                          # keys a second
DOWN = 0.008                                       # metres at scale 1: a sole this near the floor bears on it


def scale_of(model):
    """The rig's uniform size (1: an adult)."""
    return next((node["scale"][0] for node in model.model.doc["nodes"] if node.get("name", "").endswith("_Rig") and "scale" in node), 1.0)


def soles(model, clip):
    """[{side: the posed points of that foot, up from its own rest sole}] at each key of the loop."""
    feet = {side: [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")] for side in "lr"}
    rest = {side: min(model.points[i][1] for i in own) for side, own in feet.items()}
    out = []
    for key in range(model.model.keys(clip) - 1):
        matrices = model.pose(clip, key)
        out.append({side: [(p[0], p[1] - rest[side], p[2]) for p in (model.moved(matrices, i) for i in own)] for side, own in feet.items()})
    return out


def slide(states, pace):
    """The furthest (metres) a planted foot's contact strays from ground going back `pace` a key, over one stay on the floor."""
    worst = 0.0
    for side in "lr":
        x = z = 0.0
        for was, now in zip(states, states[1:]):
            a, b = was[side], now[side]
            at = min(range(len(a)), key=lambda i: max(a[i][1], b[i][1]))
            if max(a[at][1], b[at][1]) > DOWN:
                x = z = 0.0
                continue
            x, z = x + b[at][0] - a[at][0], z + b[at][2] - a[at][2] + pace
            worst = max(worst, abs(x), abs(z))
    return worst


class PeopleMoves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = [(asset, Skinned(ROOT / "site" / asset["glb"])) for asset in PEOPLE]

    def test_every_person_has_every_gait_and_its_speed(self):
        for asset, _model in self.people:
            with self.subTest(asset["id"]):
                self.assertEqual(set(GAITS), set(asset.get("gaits", {})))
                self.assertTrue(set(GAITS) <= set(asset["clips"]))

    def test_planted_feet_keep_pace_and_stay_above_the_floor(self):
        for asset, model in self.people:
            scale = scale_of(model)
            for clip in GAITS:
                with self.subTest(asset["id"], clip=clip):
                    states = soles(model, clip)
                    lowest = min(p[1] for s in states for foot in s.values() for p in foot)
                    self.assertGreaterEqual(lowest, -.005, "a foot goes through the floor")
                    self.assertLess(slide(states, asset["gaits"][clip] * scale / RATE), .01, "a planted foot slides")
                    for side in "lr":
                        self.assertTrue(any(min(p[1] for p in s[side]) < DOWN for s in states), f"the {side} foot never lands")

    def test_walks_keep_a_foot_down_and_runs_fly(self):
        for asset, model in self.people:
            for clip in GAITS:
                with self.subTest(asset["id"], clip=clip):
                    states = soles(model, clip)
                    flying = sum(min(p[1] for foot in s.values() for p in foot) > DOWN for s in states) / len(states)
                    if clip in WALKS:
                        self.assertEqual(flying, 0.0)
                    else:
                        self.assertGreater(flying, .1)


if __name__ == "__main__":
    unittest.main()
