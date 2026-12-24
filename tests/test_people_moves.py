"""The gaits: each plays at the speed the manifest says, with its planted feet still on the ground that goes back and no foot under it."""

import functools
import json
import statistics
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fastskin import Skinning  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402

WALKS = ("Walk", "WalkFast", "CrouchWalk", "CarryWalk")
GAITS = (*WALKS, "Jog", "PlayerWalk", "Run", "Sprint")
RATE = 60                                          # keys a second
DOWN = 0.008                                       # metres at scale 1: a sole this near the floor bears on it
STILL = ("Crouch", "CrouchCarry", "Carry", "CarryOne")
SINK = .002                                        # metres a sole may go under the floor: what a rolling shoe dips between two keys
STRAY = .005                                       # metres a planted foot may creep over one stay: the same roll, along the floor
LIFTED = .002                                      # metres the lower sole may be off the floor in a walk or standing: a shoe's roll between two keys


CARRIAGE = json.loads((ROOT / "art" / "data" / "gaits.json").read_text(encoding="utf-8"))["_carriage"]


def stride_of(asset):
    """The share of the usual step this one takes (1: all of it)."""
    return CARRIAGE.get(asset["id"], {}).get("stride", 1.0)


def scale_of(model):
    """The rig's uniform size (1: an adult)."""
    return next((node["scale"][0] for node in model.model.doc["nodes"] if node.get("name", "").endswith("_Rig") and "scale" in node), 1.0)


@functools.lru_cache(maxsize=None)
def soles(model, clip):
    """[{side: the posed points of that foot, up from its own rest sole}] at each key of the loop (every fourth of a still clip, which is long and slow),
    worked out once for all the tests."""
    feet = {side: [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")] for side in "lr"}
    rest = {side: min(model.points[i][1] for i in own) for side, own in feet.items()}
    skin = Skinning(model.points, model.held, [i for own in feet.values() for i in own])
    out = []
    for key in range(0, model.model.keys(clip) - 1, 4 if clip in STILL else 1):
        points = skin.place(model.pose(clip, key))
        out.append({side: [(points[i][0], points[i][1] - rest[side], points[i][2]) for i in own] for side, own in feet.items()})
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


def stance_speed(model, clip):
    """How fast (m/s at scale 1) the foot on the floor goes back under the body: the median over the stance steps of the sole point that bears,
    timed by the file's own key times. It takes nothing from the generator."""
    times = max((keys for keys, _values in model.model.clips[clip].values()), key=len)
    step, scale = (times[-1] - times[0]) / (len(times) - 1), scale_of(model)
    states, gone = soles(model, clip), []
    for side in "lr":
        for was, now in zip(states, states[1:]):
            a, b = was[side], now[side]
            at = min(range(len(a)), key=lambda i: max(a[i][1], b[i][1]))
            if max(a[at][1], b[at][1]) <= DOWN * scale:
                gone.append((a[at][2] - b[at][2]) / step / scale)
    return statistics.median(gone)


# the finger joints of one hand, and how far (degrees, summed over a finger's two upper joints, the mean of four fingers) each clip closes them
class PeopleMoves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = [(asset, Skinned(ROOT / "site" / asset["glb"])) for asset in PEOPLE]

    def test_every_person_has_every_gait_and_its_speed(self):
        for asset, _model in self.people:
            with self.subTest(asset["id"]):
                self.assertEqual(set(GAITS), set(asset.get("gaits", {})))
                self.assertLessEqual(set(GAITS), set(asset["clips"]))

    def test_the_planted_foot_goes_back_at_the_speed_stated(self):
        stated = json.loads((ROOT / "art" / "data" / "gaits.json").read_text(encoding="utf-8"))["_people"]
        self.assertEqual(set(GAITS), set(stated))
        for asset, model in self.people:
            for clip in GAITS:
                with self.subTest(asset["id"], clip=clip):
                    pace = stated[clip] * stride_of(asset)
                    self.assertAlmostEqual(asset["gaits"][clip]["speed"], pace * scale_of(model), delta=.01)
                    self.assertAlmostEqual(stance_speed(model, clip) / pace, 1.0, delta=.03)

    def test_planted_feet_keep_pace_and_stay_above_the_floor(self):
        for asset, model in self.people:
            scale = scale_of(model)
            for clip in GAITS:
                with self.subTest(asset["id"], clip=clip):
                    states = soles(model, clip)
                    lowest = min(p[1] for s in states for foot in s.values() for p in foot)
                    self.assertGreaterEqual(lowest, -SINK, "a foot goes through the floor")
                    self.assertLessEqual(slide(states, asset["gaits"][clip]["speed"] / RATE), STRAY, "a planted foot slides")
                    for side in "lr":
                        self.assertTrue(any(min(p[1] for p in s[side]) < DOWN for s in states), f"the {side} foot never lands")

    def test_walks_keep_a_foot_down_and_runs_fly(self):
        for asset, model in self.people:
            for clip in GAITS:
                with self.subTest(asset["id"], clip=clip):
                    states = soles(model, clip)
                    lowest = [min(p[1] for foot in s.values() for p in foot) for s in states]
                    if clip in WALKS:
                        self.assertLessEqual(max(lowest), LIFTED, "a walk leaves the floor")
                    else:
                        self.assertGreater(sum(low > DOWN for low in lowest) / len(states), .1)

    def test_still_and_crouched_feet_stand_on_the_floor(self):
        for asset, model in self.people:
            for clip in STILL:
                with self.subTest(asset["id"], clip=clip):
                    states = soles(model, clip)
                    for side in "lr":
                        lows = [min(p[1] for p in s[side]) for s in states]
                        self.assertGreaterEqual(min(lows), -SINK, f"the {side} foot goes through the floor")
                        self.assertLessEqual(max(lows), LIFTED, f"the {side} foot floats")

    def test_seconds_are_the_length_of_the_loop(self):
        for asset, model in self.people:
            for clip, gait in asset["gaits"].items():
                with self.subTest(asset["id"], clip=clip):
                    self.assertAlmostEqual((model.model.keys(clip) - 1) / RATE, gait["seconds"], delta=.001)

if __name__ == "__main__":
    unittest.main()
