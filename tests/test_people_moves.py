"""The gaits: each plays at the speed the manifest says, with its planted feet still on the ground that goes back and no foot under it."""

import json
import math
import statistics
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402

WALKS = ("Walk", "WalkFast", "CrouchWalk", "CarryWalk")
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


RUNS = ("Jog", "PlayerWalk", "Run", "Sprint")


def of_hands(model):
    return [i for i, bone in enumerate(model.lead) if bone.startswith(("hand", "index", "middle", "ring", "pinky", "thumb"))]


def nearest_hand_to_head(model, clip, key):
    """Metres from the nearest corner of a hand to the nearest corner of the head."""
    matrices = model.pose(clip, key)
    head = [model.moved(matrices, i) for i, bone in enumerate(model.lead) if bone == "Head" or bone.startswith("Eye")]
    return min(math.dist(a, b) for a in (model.moved(matrices, i) for i in of_hands(model)) for b in head)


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
    @classmethod
    def setUpClass(cls):
        cls.people = [(asset, Skinned(ROOT / "site" / asset["glb"])) for asset in PEOPLE]

    def test_no_hand_comes_near_the_head(self):
        for asset, model in self.people:
            for clip in model.model.clips:
                with self.subTest(asset["id"], clip=clip):
                    keys = model.model.keys(clip)
                    nearest = min(nearest_hand_to_head(model, clip, k) for k in range(0, keys, max(1, keys // 16)))
                    self.assertGreater(nearest, .05, "a hand at the face")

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
                    self.assertAlmostEqual(asset["gaits"][clip]["speed"], stated[clip] * scale_of(model), delta=.01)
                    self.assertAlmostEqual(stance_speed(model, clip) / stated[clip], 1.0, delta=.03)

    def test_planted_feet_keep_pace_and_stay_above_the_floor(self):
        for asset, model in self.people:
            scale = scale_of(model)
            for clip in GAITS:
                with self.subTest(asset["id"], clip=clip):
                    states = soles(model, clip)
                    lowest = min(p[1] for s in states for foot in s.values() for p in foot)
                    self.assertGreaterEqual(lowest, -.005, "a foot goes through the floor")
                    self.assertLess(slide(states, asset["gaits"][clip]["speed"] / RATE), .01, "a planted foot slides")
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
