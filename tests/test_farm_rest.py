"""The farm animals' LieDown, Sleep and GetUp: the clips join up and Sleep closes, nothing goes under the floor, asleep the breast and the belly
rest on it with the muzzle down, a hoof that stands flat does not slide, knees bend forward and hocks back, the head goes no deeper into the body
than at rest, the eyes are shut asleep only, and the udder of the cow is pushed up, not through the floor. The legs against each other and against
the floor are also measured by tests/test_planted_feet.py, which takes every clip."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import glbrig  # noqa: E402
from aliendepth import _nearest  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402
from tests.test_dog_eyelids import angles  # noqa: E402
from tests.test_dog_rest import depth, head_sinks, part, same_pose  # noqa: E402

FARM = tuple(f"GN_{name}_faceted_01" for name in ("Cow", "Horse", "Goat", "Sheep", "Pig"))
CLIPS = ("LieDown", "Sleep", "GetUp")
SECONDS = {"Cow": (3.6, 7.0, 4.2), "Horse": (3.4, 7.0, 4.6), "Goat": (3.2, 7.0, 3.8), "Sheep": (3.2, 7.0, 3.8), "Pig": (2.6, 7.0, 3.0)}
RATE = 60
SINK = 0.002                   # metres a part may go under the floor
TOUCH = 0.012                  # metres: the breast, the belly and the muzzle are this near it asleep
FLAT = 0.004                   # metres: a sole is flat on the floor when every point of it is this near
SLIDE = 0.007                  # metres a flat sole may move while it stays flat
BEND = 0.01                    # metres a middle joint may be on the wrong side of the line from the leg's top to its hoof
DEEPER = {"Cow": 0.02, "Horse": 0.032, "Goat": 0.01, "Sheep": 0.056, "Pig": 0.044}      # metres the head may go into the neck or a leg beyond rest: just over what these poses reach
AHEAD = {"Pig": 0.01}          # metres the rearmost point of a hind leg is ahead of the rump asleep, at least (3 cm; the pig's short legs 1 cm)
HIND = ("HindUpper", "HindShin", "HindLower", "HindFoot")
BELLY = {"Cow": 0.095, "Pig": 0.04}     # metres the hind end of the trunk stays up: the udder and the folded thighs are under a cow's, a pig's is all but down
HOCK = 0.06            # metres a folded hock may be over the floor
KNEE = 0.03            # metres a knee that is down may move
SPLAY = 25.0           # degrees a folded hind leg may point out from the line of the body
BURIED = 5             # points of a tail that may be inside the rump asleep beyond those that are at rest
LURCH = 0.018          # metres the step of a joint may change from one key to the next, per metre of hip height
LEGS = {"Front": "FrontUpper", "Hind": "HindUpper"}
STILL = 0.002
PARTED = 0.045                 # metres the mane may stand further off the neck than at rest
BREATH = 0.008                 # metres the back rises in Sleep, at least

ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in FARM}


def name_of(aid):
    return aid.split("_")[1]


def trunk_halves(model):
    """(the points of the front half of the trunk, of the back half): what the hips, spine, chest and the upper legs hold."""
    mine = part(model, ("Hips", "Spine", "Chest", "FrontUpper_L", "FrontUpper_R", "HindUpper_L", "HindUpper_R",
                        "HindShin_L", "HindShin_R"))
    middle = (model.at("FrontUpper_L")[2] + model.at("HindUpper_L")[2]) / 2
    return [i for i in mine if model.points[i][2] > middle], [i for i in mine if model.points[i][2] <= middle]


def moved_points(model, clip):
    """{name: its place at every key} of every joint, hoof joint among them, and of the tip of the head and of the tail."""
    names = model.model.names
    tips = {bone: max(part(model, (bone,)), key=lambda i: math.dist(model.points[i], model.at(bone))) for bone in ("Head", "Tail3")}
    out = {}
    for key in range(model.model.keys(clip)):
        matrices = model.model.pose(clip, key)
        for n, name in enumerate(names):
            out.setdefault(name, []).append(glbrig.apply(matrices[n], model.at(name)))
        for bone, i in tips.items():
            out.setdefault(f"{bone} tip", []).append(glbrig.apply(matrices[names.index(bone)], model.points[i]))
    return out


def lurches(model, clip):
    """[(how much the step changes from one key to the next in metres, the joint, the key)], the worst first."""
    out = []
    for name, p in moved_points(model, clip).items():
        for k in range(1, len(p) - 1):
            out.append((math.dist([a + c for a, c in zip(p[k - 1], p[k + 1])], [2 * b for b in p[k]]), name, k))
    return sorted(out, reverse=True)


def soles(model, foot):
    """The points of a hoof that are on the floor at rest."""
    mine = part(model, (foot,))
    low = min(model.points[i][1] for i in mine)
    return [i for i in mine if model.points[i][1] < low + 0.003]


def joints(model, matrices, end, side):
    """The posed heads of a leg's three bones."""
    names = [f"{end}{piece}_{side}" for piece in ("Upper", "Lower", "Foot")]
    return [glbrig.apply(matrices[model.model.names.index(n)], model.at(n)) for n in names]


def off_line(top, middle, end):
    """How far (m) the middle joint is in front of (+z) the straight line from the top to the end, seen from the side."""
    share = max(0.0, min(1.0, (middle[1] - top[1]) / (end[1] - top[1]))) if abs(end[1] - top[1]) > 1e-6 else 0.5
    return middle[2] - (top[2] + (end[2] - top[2]) * share)


class FarmRest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / ASSETS[aid]["glb"]) for aid in FARM}

    def test_every_clip_is_there_and_lasts_as_said(self):
        for aid in FARM:
            with self.subTest(aid):
                self.assertLessEqual(set(CLIPS), set(ASSETS[aid]["clips"]))
                self.assertLessEqual({"LieDown", "GetUp"}, set(ASSETS[aid]["once"]))
                for clip, seconds in zip(CLIPS, SECONDS[name_of(aid)]):
                    self.assertAlmostEqual((self.models[aid].model.keys(clip) - 1) / RATE, seconds, delta=0.05)

    def test_the_clips_join_up_and_sleep_closes(self):
        for aid in FARM:
            model = self.models[aid].model
            with self.subTest(aid):
                same_pose(self, model.pose("Idle", 0), model.pose("LieDown", 0))
                same_pose(self, model.pose("Sleep", 0), model.pose("LieDown", model.keys("LieDown") - 1))
                same_pose(self, model.pose("Sleep", 0), model.pose("Sleep", model.keys("Sleep") - 1))
                same_pose(self, model.pose("Sleep", 0), model.pose("GetUp", 0))
                same_pose(self, model.pose("Idle", 0), model.pose("GetUp", model.keys("GetUp") - 1))

    def test_nothing_goes_under_the_floor(self):
        for aid in FARM:
            model = self.models[aid]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    lows = [skin.lowest(model.model.pose(clip, key)) for key in range(model.model.keys(clip))]
                    self.assertGreaterEqual(min(lows), -SINK, f"under the floor at key {lows.index(min(lows))}")
                    self.assertLessEqual(max(lows), TOUCH, "nothing touches the floor")

    def test_asleep_the_breast_belly_and_muzzle_rest_on_the_floor(self):
        for aid in FARM:
            model = self.models[aid]
            front, back = trunk_halves(model)
            shanks = {model.model.names.index(f"{end}Lower_{side}") for end in ("Front", "Hind") for side in "LR"}
            front, back = ([i for i in half if not any(bone in shanks and weight > 0.0 for bone, weight in model.held[i])] for half in (front, back))
            for label, points in (("breast", front), ("belly", back), ("muzzle", part(model, ("Head",)))):
                skin = Skinning(model.points, model.held, points)
                with self.subTest(aid, part=label):
                    high = max(skin.lowest(model.model.pose("Sleep", key)) for key in range(0, model.model.keys("Sleep"), 30))
                    self.assertLessEqual(high, BELLY.get(name_of(aid), TOUCH) if label == "belly" else TOUCH)

    def test_asleep_both_hocks_are_down(self):
        for aid in FARM:
            model = self.models[aid]
            for side in "LR":
                both = {f"HindShin_{side}", f"HindLower_{side}"}
                hock = [i for i, held in enumerate(model.held) if both <= {model.model.names[bone] for bone, weight in held if weight > 0.2}]
                with self.subTest(aid, side=side):
                    self.assertLessEqual(Skinning(model.points, model.held, hock).lowest(model.model.pose("Sleep", 0)), HOCK)

    def test_asleep_the_hind_legs_lie_along_the_body(self):
        for aid in FARM:
            model = self.models[aid]
            pose = model.model.pose("Sleep", 0)
            for side in "LR":
                hip, hock, hoof = (glbrig.apply(pose[model.model.names.index(f"{n}_{side}")], model.at(f"{n}_{side}")) for n in ("HindUpper", "HindLower", "HindFoot"))
                for label, (one, two) in (("thigh", (hip, hock)), ("cannon", (hock, hoof))):
                    with self.subTest(aid, side=side, part=label):
                        self.assertLessEqual(math.degrees(math.atan2(abs(two[0] - one[0]), abs(two[2] - one[2]))), SPLAY)

    def test_asleep_the_tail_is_not_in_the_rump(self):
        for aid in FARM:
            model = self.models[aid]
            rump = [f for piece in surfaces(model, lambda i: i) if any(model.lead[i] == "Hips" for i in piece) for f in model.faces if f[0] in piece]
            tail = [i for i in range(len(model.points)) if model.lead[i].startswith("Tail")]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            rest = len(list(depth(model.points, tail, rump)))
            with self.subTest(aid):
                self.assertLessEqual(len(list(depth(skin.place(model.model.pose("Sleep", 0)), tail, rump))), rest + BURIED)

    def test_a_knee_that_is_down_stays_put(self):
        for aid in FARM:
            model = self.models[aid]
            for side in "LR":
                bone = f"FrontLower_{side}"
                knee = [glbrig.apply(model.model.pose("LieDown", k)[model.model.names.index(bone)], model.at(bone)) for k in range(model.model.keys("LieDown"))]
                low = min(p[1] for p in knee)
                down = [p for p in knee if p[1] < low + 0.015]
                with self.subTest(aid, side=side):
                    self.assertLessEqual(max(math.hypot(p[0] - down[-1][0], p[2] - down[-1][2]) for p in down), KNEE)

    def test_no_leg_is_inside_the_udder(self):
        model = self.models[FARM[0]]
        udder = set(part(model, ("Udder",)))
        faces = [f for f in model.faces if set(f) <= udder]
        legs = [i for i in range(len(model.points)) if model.lead[i].startswith("Hind")]
        skin = Skinning(model.points, model.held, range(len(model.points)))
        self.assertEqual([], list(depth(skin.place(model.model.pose("Sleep", 0)), legs, faces)))

    def test_asleep_the_back_breathes(self):
        for aid in FARM:
            model = self.models[aid]
            mine = part(model, ("Spine",))
            skin = Skinning(model.points, model.held, mine)
            tops = [max(p[1] for p in skin.place(model.model.pose("Sleep", key)) if p) for key in range(0, model.model.keys("Sleep"), 7)]
            with self.subTest(aid):
                self.assertGreaterEqual(max(tops) - min(tops), BREATH)

    def test_asleep_the_lids_have_turned_and_slid_as_the_manifest_says(self):
        for aid in FARM:
            model = self.models[aid].model
            for bone in ("eyelid_l", "eyelid_r"):
                node = model.joints[model.names.index(bone)]
                rest = model.doc["nodes"][node]["translation"]
                with self.subTest(aid, bone=bone):
                    for key in model.clips["Sleep"][(node, "translation")][1]:
                        self.assertAlmostEqual(math.dist(key, rest), ASSETS[aid]["eyelids"]["shift"], delta=0.0002)
                    for turn in angles(model=self.models[aid], clip="Sleep", bone=bone):
                        self.assertAlmostEqual(turn, ASSETS[aid]["eyelids"]["turn"], delta=0.5)

    def test_asleep_no_hind_leg_trails_behind_the_rump(self):
        for aid in FARM:
            model = self.models[aid]
            rump = Skinning(model.points, model.held, part(model, ("Hips",)))
            behind = [(side, tuple(f"{piece}_{side}" for piece in HIND)) for side in "LR"]
            if aid == FARM[0]:
                behind.append(("udder", ("Udder",)))
            for label, bones in behind:
                skin = Skinning(model.points, model.held, part(model, bones))
                with self.subTest(aid, part=label):
                    for key in range(0, model.model.keys("Sleep"), 30):
                        pose = model.model.pose("Sleep", key)
                        back, end = (min(p[2] for p in s.place(pose) if p) for s in (skin, rump))
                        self.assertGreaterEqual(back - end, AHEAD.get(name_of(aid), 0.03))
                    if label == "udder":
                        self.assertLessEqual(skin.lowest(model.model.pose("Sleep", 0)), TOUCH, "the udder hangs free")

    def test_no_joint_lurches(self):
        for aid in FARM:
            model = self.models[aid]
            most = LURCH * model.at("HindUpper_L")[1]                     # as for an animal 1 m at the hip
            for clip in ("LieDown", "GetUp"):
                with self.subTest(aid, clip=clip):
                    worst = lurches(model, clip)[0]
                    self.assertLessEqual(worst[0], most, f"{worst[1]} at key {worst[2]}")

    def test_a_flat_hoof_does_not_slide(self):
        for aid in FARM:
            model = self.models[aid]
            for end in ("Front", "Hind"):
                for side in "LR":
                    foot = f"{end}Foot_{side}"
                    sole = soles(model, foot)
                    skin = Skinning(model.points, model.held, sole)
                    for clip in CLIPS:
                        with self.subTest(aid, foot=foot, clip=clip):
                            stood, worst = None, 0.0
                            for key in range(model.model.keys(clip)):
                                points = [p for p in skin.place(model.model.pose(clip, key)) if p]
                                if max(p[1] for p in points) > FLAT:
                                    stood = None
                                    continue
                                stood = stood or points
                                worst = max(worst, max(math.hypot(a[0] - b[0], a[2] - b[2]) for a, b in zip(stood, points)))
                            self.assertLessEqual(worst, SLIDE)

    def test_knees_bend_forward_and_hocks_back(self):
        for aid in FARM:
            model = self.models[aid]
            for clip in CLIPS:
                for end, wrong in (("Front", -1.0), ("Hind", 1.0)):
                    for side in "LR":
                        with self.subTest(aid, clip=clip, leg=end + side):
                            worst = max(wrong * off_line(*joints(model, model.model.pose(clip, key), end, side))
                                        for key in range(model.model.keys(clip)))
                            self.assertLessEqual(worst, BEND)

    def test_the_head_goes_little_deeper_than_at_rest(self):
        for aid in FARM:
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    for key, neck, other in head_sinks(self.models[aid], clip, step=6):
                        self.assertLessEqual(max(neck, other), DEEPER[name_of(aid)], f"at key {key}")

    def test_the_eyes_shut_late_stay_shut_and_open_early(self):
        for aid in FARM:
            model, turn = self.models[aid], ASSETS[aid]["eyelids"]["turn"]
            for bone in ("eyelid_l", "eyelid_r"):
                with self.subTest(aid, bone=bone):
                    down, rest, up = (angles(model, clip, bone) for clip in CLIPS)
                    self.assertLess(max(abs(a) for a in down[:int(0.7 * (len(down) - 1))]), 0.5, "shut too soon")
                    self.assertLess(abs(down[-1] - turn), 0.5)
                    self.assertLess(max(abs(a - turn) for a in rest), 0.5)
                    self.assertLess(abs(up[0] - turn), 0.5)
                    self.assertLess(max(abs(a) for a in up[int(0.15 * (len(up) - 1)):]), 0.5, "open late")

    def test_the_mane_stays_on_the_neck(self):
        model = self.models["GN_Horse_faceted_01"]
        pieces = surfaces(model, lambda i: i)
        coat = max(pieces, key=len)
        skin_faces = [f for f in model.faces if f[0] in coat]
        mane = sorted(set().union(*(p for p in pieces if p is not coat and model.lead[min(p)].startswith("Neck"))))
        skin = Skinning(model.points, model.held, range(len(model.points)))

        def gaps(points):
            near = [tuple(points[i] for i in f) for f in skin_faces]
            return [min(_nearest(points[i], *t) for t in near) for i in mane]

        rest = gaps(model.points)
        for clip, key in (("Sleep", 0), ("LieDown", None), ("GetUp", None)):
            keys = (key,) if key is not None else range(0, model.model.keys(clip), 20)
            with self.subTest(clip=clip):
                worst = max(b - a for k in keys for a, b in zip(rest, gaps(skin.place(model.model.pose(clip, k)))))
                self.assertLessEqual(worst, PARTED)

    def test_the_udder_stays_put_in_every_other_clip(self):
        model = self.models["GN_Cow_faceted_01"].model
        node = model.joints[model.names.index("Udder")]
        for clip in ("Idle", "Walk", "Graze", "Run"):
            moves = model.clips[clip].get((node, "translation"))
            if moves:
                with self.subTest(clip=clip):
                    first = moves[1][0]
                    for value in moves[1]:
                        self.assertLessEqual(math.dist(value, first), STILL)


if __name__ == "__main__":
    unittest.main()
