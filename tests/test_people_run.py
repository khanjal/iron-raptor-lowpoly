"""A run: the hips sink in the support and rise in the flight, both feet leave the floor and neither goes under it, no splits, elbows bent."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import SKIRTED, people  # noqa: E402

GROWN_LEG = 0.84                                   # metres, hip to ankle


def joints(model, matrices, side):
    return {name: glbrig.apply(matrices[model.model.names.index(f"{name}_{side}")], model.at(f"{name}_{side}"))
            for name in ("thigh", "calf", "foot", "upperarm", "lowerarm", "hand")}


def between(a, b):
    """The angle (degrees) between two directions."""
    cos = sum(x * y for x, y in zip(a, b)) / math.hypot(*a) / math.hypot(*b)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def way(a, b):
    return [y - x for x, y in zip(a, b)]


def run_of(model):
    """What each key of the run shows: the hip's height from standing, each sole's height, the angle between the thighs and the elbows' bend."""
    feet = {side: [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")] for side in "lr"}
    soles = {side: min(model.points[i][1] for i in own) for side, own in feet.items()}
    hip = model.at("thigh_l")[1]
    states = []
    for key in range(model.model.keys("Run") - 1):
        matrices = model.pose("Run", key)
        at = {side: joints(model, matrices, side) for side in "lr"}
        states.append({"hip": (at["l"]["thigh"][1] + at["r"]["thigh"][1]) / 2 - hip,
                       "low": {side: model.lowest(matrices, feet[side]) - soles[side] for side in "lr"},
                       "apart": between(way(at["l"]["thigh"], at["l"]["calf"]), way(at["r"]["thigh"], at["r"]["calf"])),
                       "size": math.dist(model.at("thigh_l"), model.at("foot_l")) / GROWN_LEG,
                       "elbows": [between(way(j["upperarm"], j["lowerarm"]), way(j["lowerarm"], j["hand"])) for j in at.values()]})
    return states


class PeopleRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {name: run_of(model) for name, model in people().items()}

    def test_the_hips_sink_in_the_support_and_rise_in_the_flight(self):
        for name, states in self.runs.items():
            with self.subTest(name):
                heights = [s["hip"] for s in states]
                size = min(1.0, states[0]["size"])
                self.assertTrue(.06 * size <= max(heights) - min(heights) <= .095, f"rise and fall {max(heights) - min(heights):.3f}")
                self.assertGreaterEqual(min(heights), -.07, "the hips drop")
                lowest = min(states, key=lambda s: s["hip"])
                self.assertLess(min(lowest["low"].values()), .012, "lowest with a foot down")
                highest = max(states, key=lambda s: s["hip"])
                self.assertGreater(min(highest["low"].values()), .008, "highest with both feet off")

    def test_no_foot_goes_under_the_floor_and_both_leave_it(self):
        for name, states in self.runs.items():
            with self.subTest(name):
                self.assertGreaterEqual(min(min(s["low"].values()) for s in states), -.005, "a foot goes through the floor")
                flying = sum(min(s["low"].values()) > .008 for s in states) / len(states)
                self.assertTrue(.10 <= flying <= .35, f"both feet off for {flying:.0%}")

    def test_the_thighs_never_split_and_the_elbows_stay_bent(self):
        for name, states in self.runs.items():
            with self.subTest(name):
                widest = 65.0 if name.split("#")[0] in SKIRTED else 87.0
                self.assertLessEqual(max(s["apart"] for s in states), widest, "the thighs")
                bends = [bend for s in states for bend in s["elbows"]]
                self.assertTrue(70 <= min(bends) and max(bends) <= 110, f"elbows {min(bends):.0f} to {max(bends):.0f}")


if __name__ == "__main__":
    unittest.main()
