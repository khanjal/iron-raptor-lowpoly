"""The people's arms: hands off the face and out of the legs, low when running and carrying, and a crouched walk's foot clear of the floor."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402
from test_people_moves import scale_of, soles  # noqa: E402
from test_people_skirts import pierced  # noqa: E402

RUNS = ("Jog", "PlayerWalk", "Run", "Sprint")
PASSING = .01            # metres: rolling over to get up, a hand may pass close by the head (and a hat pushed over the face), but not touch it


def of_hands(model):
    return [i for i, bone in enumerate(model.lead) if bone.startswith(("hand", "index", "middle", "ring", "pinky", "thumb"))]


def nearest_hand_to_head(model, clip, key):
    """Metres from the nearest corner of a hand to the nearest corner of the head; 1 when no corner of a hand is within a hand's breadth of the head's
    box, which spares measuring every pair."""
    matrices = model.pose(clip, key)
    head = [model.moved(matrices, i) for i, bone in enumerate(model.lead) if bone == "Head" or bone.startswith("Eye")]
    low, high = [min(c) - .1 for c in zip(*head)], [max(c) + .1 for c in zip(*head)]
    near = [p for p in (model.moved(matrices, i) for i in of_hands(model)) if all(a <= v <= b for a, v, b in zip(low, p, high))]
    return min((math.dist(p, q) for p in near for q in head), default=1.0)


def hand_over_shoulder(model, clip, key):
    """Metres the highest corner of a hand stands over its shoulder joint."""
    matrices = model.pose(clip, key)
    names = model.model.names
    over = []
    for side in "lr":
        shoulder = glbrig.apply(matrices[names.index(f"upperarm_{side}")], model.at(f"upperarm_{side}"))[1]
        over += [model.moved(matrices, i)[1] - shoulder for i in of_hands(model) if model.lead[i].endswith(f"_{side}")]
    return max(over)


class PeopleArms(unittest.TestCase):
    WHOSE = PEOPLE[::2]          # every other one: test_people_arms_rest.py takes the others, and the runner runs the two side by side

    @classmethod
    def setUpClass(cls):
        cls.people = [(asset, Skinned(ROOT / "site" / asset["glb"])) for asset in cls.WHOSE]

    def test_no_hand_comes_near_the_head(self):
        for asset, model in self.people:
            for clip in model.model.clips:
                with self.subTest(asset["id"], clip=clip):
                    keys = model.model.keys(clip)
                    nearest = min(nearest_hand_to_head(model, clip, k) for k in range(0, keys, max(1, keys // 16)))
                    self.assertGreater(nearest, PASSING if clip == "GetUp" else .05, "a hand at the face")

    def test_a_running_hand_stays_below_the_shoulder(self):
        for asset, model in self.people:
            for clip in RUNS:
                with self.subTest(asset["id"], clip=clip):
                    keys = model.model.keys(clip)
                    self.assertLessEqual(max(hand_over_shoulder(model, clip, k) for k in range(0, keys, 2)), .001)          # level with it at most

    def test_hands_that_carry_stay_below_the_chin(self):
        for asset, model in self.people:
            chin = [i for i, bone in enumerate(model.lead) if bone == "Head"]
            for clip in ("Carry", "CarryWalk", "CrouchCarry"):
                with self.subTest(asset["id"], clip=clip):
                    for key in range(0, model.model.keys(clip), 8):
                        matrices = model.pose(clip, key)
                        self.assertLess(max(model.moved(matrices, i)[1] for i in of_hands(model)), min(model.moved(matrices, i)[1] for i in chin))

    def test_a_crouched_walk_lifts_the_swinging_foot_clear(self):
        for asset, model in self.people:
            with self.subTest(asset["id"]):
                states = soles(model, "CrouchWalk")
                for side in "lr":
                    high = max(min(p[1] for p in s[side]) for s in states) / scale_of(model)
                    self.assertTrue(.03 <= high <= .06, f"the {side} sole passes {100 * high:.1f} cm over the floor")

    def test_a_hand_raised_to_the_face_is_caught(self):
        _asset, model = self.people[0]
        names = model.model.names
        matrices = model.pose("Idle", 0)
        hand = glbrig.apply(matrices[names.index("hand_l")], model.at("hand_l"))
        head = glbrig.apply(matrices[names.index("Head")], model.at("Head"))
        lift = [h - a for h, a in zip(head, hand)]
        raised = [list(map(list, m)) for m in matrices]
        for i, name in enumerate(names):
            if model.under("hand_l", name):
                for axis in range(3):
                    raised[i][axis][3] += lift[axis]
        posed = [model.moved(raised, i) for i in of_hands(model)]
        face = [model.moved(raised, i) for i, bone in enumerate(model.lead) if bone == "Head"]
        self.assertLess(min(math.dist(a, b) for a in posed for b in face), .05)

    def test_no_crouched_hand_goes_into_a_leg(self):
        for asset, model in self.people:
            legs = [f for f in model.faces if all(model.lead[i].startswith(("thigh", "calf")) for i in f)]
            hands = set(of_hands(model))
            edges = sorted({(min(a, b), max(a, b)) for f in model.faces for a, b in zip(f, (f[1], f[2], f[0])) if a in hands and b in hands})
            for clip in ("Crouch", "CrouchWalk"):
                with self.subTest(asset["id"], clip=clip):
                    keys = model.model.keys(clip) - 1
                    self.assertEqual(max(pierced(model, legs, edges, model.pose(clip, k)) for k in range(0, keys, max(1, keys // 30) if clip == "Crouch" else 1)), 0)

if __name__ == "__main__":
    unittest.main()
