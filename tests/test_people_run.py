"""The jog and the runs: the hips sink in the support and rise in the flight, both feet leave the floor and neither goes under it, no splits, elbows bent."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import SKIRTED, people  # noqa: E402

GROWN_LEG = 0.84                                   # metres, hip to ankle
# Each running clip's limits. rise: how far the hips travel, drop: how far under standing they go (both metres at scale 1.1, the tallest runner; a faster
# run sinks deeper); flying: the part of the cycle with both feet off (the faster, the longer); apart: the widest angle between the thighs, more the
# longer the stride; skirt: the same in a long skirt or a robe, whose stride is shorter so that the cloth is not stretched flat.
LIMITS = {"Jog": {"rise": .095, "drop": .07, "flying": (.10, .35), "apart": 75.0, "skirt": 65.0},
          "PlayerWalk": {"rise": .095, "drop": .07, "flying": (.20, .50), "apart": 75.0, "skirt": 65.0},
          "Run": {"rise": .10, "drop": .085, "flying": (.35, .65), "apart": 93.0, "skirt": 75.0},
          "Sprint": {"rise": .10, "drop": .09, "flying": (.40, .65), "apart": 102.0, "skirt": 82.0}}


def joints(model, matrices, side):
    return {name: glbrig.apply(matrices[model.model.names.index(f"{name}_{side}")], model.at(f"{name}_{side}"))
            for name in ("thigh", "calf", "foot", "upperarm", "lowerarm", "hand")}


def between(a, b):
    """The angle (degrees) between two directions."""
    cos = sum(x * y for x, y in zip(a, b)) / math.hypot(*a) / math.hypot(*b)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def way(a, b):
    return [y - x for x, y in zip(a, b)]


def run_of(model, clip="Jog"):
    """What each key of a running clip shows: the hip's height from standing, each sole's height, the angle between the thighs and the elbows' bend."""
    feet = {side: [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")] for side in "lr"}
    soles = {side: min(model.points[i][1] for i in own) for side, own in feet.items()}
    hip = model.at("thigh_l")[1]
    states = []
    for key in range(model.model.keys(clip) - 1):
        matrices = model.pose(clip, key)
        at = {side: joints(model, matrices, side) for side in "lr"}
        states.append({"hip": (at["l"]["thigh"][1] + at["r"]["thigh"][1]) / 2 - hip,
                       "low": {side: model.lowest(matrices, feet[side]) - soles[side] for side in "lr"},
                       "apart": between(way(at["l"]["thigh"], at["l"]["calf"]), way(at["r"]["thigh"], at["r"]["calf"])),
                       "size": math.dist(model.at("thigh_l"), model.at("foot_l")) / GROWN_LEG,
                       "elbows": [between(way(j["upperarm"], j["lowerarm"]), way(j["lowerarm"], j["hand"])) for j in at.values()]})
    return states


class PeopleJog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        models = people()
        cls.runs = {(name, clip): run_of(model, clip) for name, model in models.items() for clip in LIMITS}

    def test_the_hips_sink_in_the_support_and_rise_in_the_flight(self):
        for (name, clip), states in self.runs.items():
            with self.subTest(name, clip=clip):
                heights = [s["hip"] for s in states]
                size = min(1.0, states[0]["size"])
                rise, drop = LIMITS[clip]["rise"], LIMITS[clip]["drop"]
                self.assertTrue(.06 * size <= max(heights) - min(heights) <= rise, f"rise and fall {max(heights) - min(heights):.3f}")
                self.assertGreaterEqual(min(heights), -drop, "the hips drop")
                lowest = min(states, key=lambda s: s["hip"])
                self.assertLess(min(lowest["low"].values()), .012, "lowest with a foot down")
                highest = max(states, key=lambda s: s["hip"])
                self.assertGreater(min(highest["low"].values()), .008, "highest with both feet off")

    def test_both_feet_leave_the_floor(self):
        for (name, clip), states in self.runs.items():
            with self.subTest(name, clip=clip):
                flying = sum(min(s["low"].values()) > .008 for s in states) / len(states)
                least, most = LIMITS[clip]["flying"]
                self.assertTrue(least <= flying <= most, f"both feet off for {flying:.0%}")

    def test_the_thighs_never_split_and_the_elbows_stay_bent(self):
        for (name, clip), states in self.runs.items():
            with self.subTest(name, clip=clip):
                widest = LIMITS[clip]["skirt" if name.split("#")[0] in SKIRTED else "apart"]
                self.assertLessEqual(max(s["apart"] for s in states), widest, "the thighs")
                bends = [bend for s in states for bend in s["elbows"]]
                self.assertTrue(70 <= min(bends) and max(bends) <= 110, f"elbows {min(bends):.0f} to {max(bends):.0f}")


if __name__ == "__main__":
    unittest.main()
