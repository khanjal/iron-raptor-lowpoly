"""The people's hands: never flat, closed round what they carry, and the two hand slots."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402


def scale_of(model):
    """The rig's uniform size (1: an adult)."""
    return next((node["scale"][0] for node in model.model.doc["nodes"] if node.get("name", "").endswith("_Rig") and "scale" in node), 1.0)


FINGERS = ("index", "middle", "ring", "pinky")
CLOSED = {"Idle": (25, 75), "Look": (25, 75), "Walk": (25, 75), "WalkFast": (25, 75), "Crouch": (25, 75), "CrouchWalk": (25, 75),
          "Jog": (25, 110), "PlayerWalk": (25, 110), "Run": (25, 110), "Sprint": (25, 110), "Carry": (85, 130), "CarryWalk": (85, 130), "CrouchCarry": (85, 130)}


def curl(model, clip, side):
    """The mean angle between a finger's first and last segment in the middle of the clip."""
    matrices = model.pose(clip, model.model.keys(clip) // 2)

    def joint(name):
        return glbrig.apply(matrices[model.model.names.index(name)], model.at(name))

    angles = []
    for finger in FINGERS:
        a, b, c, d = (joint(f"{finger}_{part}_{side}") for part in ("01", "02", "03", "04_leaf"))
        first, last = glbrig.sub(b, a), glbrig.sub(d, c)
        size = math.sqrt(glbrig.dot(first, first) * glbrig.dot(last, last))
        angles.append(math.degrees(math.acos(max(-1.0, min(1.0, glbrig.dot(first, last) / size)))))
    return sum(angles) / len(angles)


class PeopleHands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = [(asset, Skinned(ROOT / "site" / asset["glb"])) for asset in PEOPLE]

    def test_no_flat_hand_and_a_closed_one_round_what_is_carried(self):
        for asset, model in self.people:
            wanted = [(clip, side, *CLOSED[clip]) for clip in CLOSED for side in "lr"]
            wanted += [("CarryOne", "r", *CLOSED["Carry"]), ("CarryOne", "l", *CLOSED["Idle"])]
            for clip, side, low, high in wanted:
                with self.subTest(asset["id"], clip=clip, side=side):
                    self.assertTrue(low <= curl(model, clip, side) <= high, f"the fingers close {curl(model, clip, side):.0f} degrees")

    def test_the_rest_hand_is_flat_so_the_check_can_tell(self):
        _asset, model = self.people[0]
        rest = {name: glbrig.apply(glbrig.times(model.world[name], [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]), (0, 0, 0)) for name in model.model.names}
        first, last = glbrig.sub(rest["index_02_l"], rest["index_01_l"]), glbrig.sub(rest["index_04_leaf_l"], rest["index_03_l"])
        cos = glbrig.dot(first, last) / math.sqrt(glbrig.dot(first, first) * glbrig.dot(last, last))
        self.assertLess(math.degrees(math.acos(max(-1.0, min(1.0, cos)))), CLOSED["Idle"][0])

    def test_hand_slots_are_last_unweighted_in_the_palm_and_point_forward(self):
        for asset, model in self.people:
            with self.subTest(asset["id"]):
                names = model.model.names
                self.assertEqual(names[-2:], ["HandSlot_L", "HandSlot_R"])
                held = {names[bone] for skin in model.held for bone, _share in skin}
                self.assertFalse(held & {"HandSlot_L", "HandSlot_R"})
                scale = scale_of(model)
                for side in "LR":
                    name = f"HandSlot_{side}"
                    self.assertTrue(model.under(f"hand_{side.lower()}", name))
                    matrices = model.pose("Idle", 0)
                    at = glbrig.apply(matrices[names.index(name)], model.at(name))
                    world = glbrig.times(matrices[names.index(name)], model.world[name])
                    ahead = [world[i][1] for i in range(3)]
                    self.assertGreater(ahead[2] / math.sqrt(sum(c * c for c in ahead)), .9, "a held thing does not point forward")
                    near = min(math.dist(at, p) for p in model.skinned(matrices))
                    self.assertGreater(near, .008 * scale, "the slot is in the skin")
                    self.assertLess(near, .06 * scale, "the slot is away from the hand")

if __name__ == "__main__":
    unittest.main()
