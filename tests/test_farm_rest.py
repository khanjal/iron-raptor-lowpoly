"""The farm animals' LieDown, Sleep and GetUp: the clips join up and Sleep closes, nothing goes under the floor, asleep the underside
lies on it from chest to hip with the muzzle down, on the way down and up both ends of the body are carried at every moment, a hoof or a knee on the floor
does not slide, no leg goes through another, knees bend forward and hocks back, the head goes no deeper into the body than at rest, the eyes are shut asleep only, and the udder of the cow is pushed up, not through the floor. The legs against each other and against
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
from tests.test_planted_feet import DEEP, tangles  # noqa: E402

FARM = tuple(f"GN_{name}_faceted_01" for name in ("Cow", "Horse", "Goat", "Sheep", "Pig"))
CLIPS = ("LieDown", "Sleep", "GetUp")
SECONDS = {"Cow": (4.4, 7.0, 5.1), "Horse": (4.2, 7.0, 5.4), "Goat": (3.8, 7.0, 4.9), "Sheep": (3.8, 7.0, 4.9), "Pig": (3.8, 7.0, 4.3)}
RATE = 60
SINK = 0.002                   # metres a part may go under the floor
TOUCH = 0.012                  # metres: the breast, the belly and the muzzle are this near it asleep
FLAT = 0.004                   # metres: a sole is flat on the floor when every point of it is this near
SLIDE = 0.007                  # metres a flat sole may move while it stays flat
BEND = 0.01                    # metres a middle joint may be on the wrong side of the line from the leg's top to its hoof
DEEPER = {"Cow": 0.02, "Horse": 0.032, "Goat": 0.01, "Sheep": 0.056, "Pig": 0.044}      # metres the head may go into the neck or a leg beyond rest: just over what these poses reach
AHEAD = {"Pig": 0.01}          # metres the rearmost point of a hind leg is ahead of the rump asleep, at least (3 cm; the pig's short legs 1 cm)
HIND = ("HindUpper", "HindShin", "HindLower", "HindFoot")
UNDERSIDE = {"chest": 0.08, "belly": 0.09, "hip": 0.12}    # metres the underside may stand off the floor asleep, the same for all five
SLICES = {"chest": range(0, 3), "belly": range(3, 7), "hip": range(7, 10)}      # tenths of the way from the chest to the tail's root
PINCH = 0.6            # a face of the tail keeps at least this share of its area
HOCK = 0.06            # metres a folded hock may be over the floor
KNEE = 0.03            # metres a knee that is down may move
ASIDE = 0.05           # metres each hind hoof lies to the side of its hip, at least, asleep
BURIED = 5             # points of a tail that may be inside the rump asleep beyond those that are at rest
LURCH = 0.018          # metres the step of a joint may change from one key to the next, per metre of hip height
# the same for a lid that passes the shares at which a corner of it stands clear of the eye in one key (LEAPS in clips_farm_rest.py)
LID_JUMP = {"GN_Goat_faceted_01": 0.018, "GN_Pig_faceted_01": 0.016}
LEGS = {"Front": "FrontUpper", "Hind": "HindUpper"}
STILL = 0.002
PARTED = 0.045                 # metres the mane may stand further off the neck than at rest
SETTLED = 0.02                 # metres over its height asleep at which an end lies: a sheep whose hip is at 12 cm still has 6 cm to go
TIPPED = 35                    # degrees a hoof that carries may be tipped (the heel up, on the toe)
FOLD = 6                       # degrees a stifle or hock may bend further on the way than asleep
CRUSHED, MOST_CRUSHED = 0.1, 0.06       # a face is crushed under this share of its area; the share of the hind legs' skin that may be
PRESSED = 0.005                # metres a hind leg may go into the udder asleep, and deeper than standing on the way
OUT = 0.01                     # metres the udder may show behind the hind legs, more than it does standing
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


def samples(face, points, steps=8):
    """Points all over a triangle: a low-poly face can span a whole slice of the trunk with no corner in it."""
    a, b, c = (points[i] for i in face[:3])
    for i in range(steps + 1):
        for j in range(steps + 1 - i):
            u, v = i / steps, j / steps
            yield [a[n] * u + b[n] * v + c[n] * (1 - u - v) for n in range(3)]


def underside(model, pose):
    """{section of the trunk: how far (m) its underside, the legs folded under it counted, stands off the floor at its worst}."""
    placed = Skinning(model.points, model.held, range(len(model.points))).place(pose)
    front, rear = (glbrig.apply(pose[model.model.names.index(n)], model.at(n))[2] for n in ("Chest", "Tail1"))
    low = [None] * 10
    for face in model.faces:
        if any(model.lead[i].startswith(("Head", "Neck", "Ear", "eyelid", "Tail")) for i in face):
            continue
        for x, y, z in samples(face, placed):
            n = int((z - front) / (rear - front) * 10)
            if 0 <= n < 10 and (low[n] is None or y < low[n]):
                low[n] = y
    return {name: max((low[n] for n in which if low[n] is not None), default=0.0) for name, which in SLICES.items()}


def rear_edge(placed, faces, row=0.02):
    """{row of height: the rearmost z of the faces in it}, seen from the side."""
    out = {}
    for face in faces:
        points = [placed[i] for i in face]
        for a, b in zip(points, points[1:] + points[:1]):
            low, high = (a, b) if a[1] <= b[1] else (b, a)
            for n in range(math.ceil(low[1] / row), math.floor(high[1] / row) + 1):
                share = (n * row - low[1]) / (high[1] - low[1]) if high[1] > low[1] else 0.0
                z = low[2] + (high[2] - low[2]) * share
                out[n] = min(out.get(n, z), z)
    return out


def udder_behind(model, clip, keys):
    """[how far (m) the udder stands out behind the hind legs and the rump, seen from the side, at each of the keys]."""
    hind = ("Hips", *(f"{piece}_{side}" for piece in HIND for side in "LR"))
    udder, legs = (set(part(model, bones)) for bones in (("Udder",), hind))
    sets = [[f for f in model.faces if set(f) <= which] for which in (udder, legs)]
    skin, out = Skinning(model.points, model.held, sorted(udder | legs)), []
    for key in keys:
        placed = skin.place(model.model.pose(clip, key))
        mine, over = (rear_edge(placed, faces) for faces in sets)
        out.append(max(over[n] - z for n, z in mine.items() if n in over))
    return out


def area(points):
    a, b, c = points[:3]
    u, v = [b[n] - a[n] for n in range(3)], [c[n] - a[n] for n in range(3)]
    return 0.5 * math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def joints(model, matrices, end, side):
    """The posed heads of a leg's three bones."""
    names = [f"{end}{piece}_{side}" for piece in ("Upper", "Lower", "Foot")]
    return [glbrig.apply(matrices[model.model.names.index(n)], model.at(n)) for n in names]


def tilt(model, matrices, bone):
    """How far a hoof is tipped from the way it stands (degrees)."""
    n = model.model.names.index(bone)
    up = [[row[1] for row in at[n][:3]] for at in (matrices, model.model.pose("Idle", 0))]
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(*up)) / (math.hypot(*up[0]) * math.hypot(*up[1]))))))


def hind_bends(model, matrices):
    """[left stifle, left hock, right stifle, right hock]: how far each is bent from straight (degrees)."""
    out = []
    for side in "LR":
        hip, stifle, hock, hoof = (glbrig.apply(matrices[model.model.names.index(f"{piece}_{side}")], model.at(f"{piece}_{side}")) for piece in HIND)
        for a, b, c in ((hip, stifle, hock), (stifle, hock, hoof)):
            u, v = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(b, c)]
            out.append(math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(u, v)) / (math.hypot(*u) * math.hypot(*v)))))))
    return out


def off_line(top, middle, end):
    """How far (m) the middle joint is in front of (+z) the straight line from the top to the end, seen from the side."""
    share = max(0.0, min(1.0, (middle[1] - top[1]) / (end[1] - top[1]))) if abs(end[1] - top[1]) > 1e-6 else 0.5
    return middle[2] - (top[2] + (end[2] - top[2]) * share)


class FarmRest(unittest.TestCase):
    MINE = ("Cow", "Sheep")          # test_farm_rest_rest.py takes the rest, about as long, and the runner runs the two side by side

    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / ASSETS[aid]["glb"]) for aid in FARM if name_of(aid) in cls.MINE}

    def test_every_clip_is_there_and_lasts_as_said(self):
        for aid in self.models:
            with self.subTest(aid):
                self.assertLessEqual(set(CLIPS), set(ASSETS[aid]["clips"]))
                self.assertLessEqual({"LieDown", "GetUp"}, set(ASSETS[aid]["once"]))
                for clip, seconds in zip(CLIPS, SECONDS[name_of(aid)]):
                    self.assertAlmostEqual((self.models[aid].model.keys(clip) - 1) / RATE, seconds, delta=0.05)

    def test_the_clips_join_up_and_sleep_closes(self):
        for aid in self.models:
            model = self.models[aid].model
            with self.subTest(aid):
                same_pose(self, model.pose("Idle", 0), model.pose("LieDown", 0))
                same_pose(self, model.pose("Sleep", 0), model.pose("LieDown", model.keys("LieDown") - 1))
                same_pose(self, model.pose("Sleep", 0), model.pose("Sleep", model.keys("Sleep") - 1))
                same_pose(self, model.pose("Sleep", 0), model.pose("GetUp", 0))
                same_pose(self, model.pose("Idle", 0), model.pose("GetUp", model.keys("GetUp") - 1))

    def test_nothing_goes_under_the_floor(self):
        for aid in self.models:
            model = self.models[aid]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    lows = [skin.lowest(model.model.pose(clip, key)) for key in range(model.model.keys(clip))]
                    self.assertGreaterEqual(min(lows), -SINK, f"under the floor at key {lows.index(min(lows))}")
                    self.assertLessEqual(max(lows), TOUCH, "nothing touches the floor")

    def test_asleep_the_breast_and_muzzle_rest_on_the_floor(self):
        for aid in self.models:
            model = self.models[aid]
            front, back = trunk_halves(model)
            shanks = {model.model.names.index(f"{end}Lower_{side}") for end in ("Front", "Hind") for side in "LR"}
            front, _back = ([i for i in half if not any(bone in shanks and weight > 0.0 for bone, weight in model.held[i])] for half in (front, back))
            for label, points in (("breast", front), ("muzzle", part(model, ("Head",)))):
                skin = Skinning(model.points, model.held, points)
                with self.subTest(aid, part=label):
                    high = max(skin.lowest(model.model.pose("Sleep", key)) for key in range(0, model.model.keys("Sleep"), 30))
                    self.assertLessEqual(high, TOUCH)

    def test_asleep_the_underside_is_down_from_chest_to_hip(self):
        for aid in self.models:
            model = self.models[aid]
            found = underside(model, model.model.pose("Sleep", 0))
            for name, gap in found.items():
                with self.subTest(aid, section=name):
                    self.assertLessEqual(gap, UNDERSIDE[name])

    def test_both_ends_are_carried_all_the_way(self):
        # a front leg or the breast, and a hind leg or the hip, is on the floor at every key: no end of the body floats down or up on nothing
        for aid in self.models:
            model = self.models[aid]
            halves = trunk_halves(model)
            for end, half in zip(("Front", "Hind"), halves):
                legs = [i for i, bone in enumerate(model.lead) if bone.startswith(end)]
                skin = Skinning(model.points, model.held, sorted({*legs, *half}))
                for clip in ("LieDown", "GetUp"):
                    with self.subTest(aid, end=end, clip=clip):
                        gaps = [skin.lowest(model.model.pose(clip, key)) for key in range(model.model.keys(clip))]
                        self.assertLessEqual(max(gaps), TOUCH, f"nothing carries it at key {gaps.index(max(gaps))}")

    def test_what_carries_an_end_can_carry_it(self):
        # an end of the trunk that is off the floor stands on a hoof that is nearly flat, or lies on a knee or a hock: not on a hoof on its side
        for aid in self.models:
            model = self.models[aid]
            for end, half in zip(("Front", "Hind"), trunk_halves(model)):
                legs = [i for i, bone in enumerate(model.lead) if bone.startswith((f"{end}Lower", f"{end}Shin"))]
                rests = Skinning(model.points, model.held, sorted({*legs, *half}))
                hoofs = [(f"{end}Foot_{side}", Skinning(model.points, model.held, part(model, (f"{end}Foot_{side}",)))) for side in "LR"]
                for clip in ("LieDown", "GetUp"):
                    tipped = []
                    for key in range(model.model.keys(clip)):
                        pose = model.model.pose(clip, key)
                        planted = [tilt(model, pose, name) for name, hoof in hoofs if hoof.lowest(pose) <= FLAT]
                        if min(planted, default=180.0) > TIPPED and rests.lowest(pose) > TOUCH:
                            tipped.append(key)
                    with self.subTest(aid, end=end, clip=clip):
                        self.assertEqual([], tipped)

    def test_the_belly_lies_down_with_the_breast_and_the_hip(self):
        # while neither end lies the belly hangs free between the legs; as soon as both do, it has to be down too
        for aid in self.models:
            model = self.models[aid]
            asleep = underside(model, model.model.pose("Sleep", 0))
            down = {end: min(UNDERSIDE[end], asleep[end] + SETTLED) for end in ("chest", "hip")}
            for clip in ("LieDown", "GetUp"):
                gaps = [underside(model, model.model.pose(clip, key)) for key in range(0, model.model.keys(clip), 4)]
                lying = [gap["belly"] for gap in gaps if all(gap[end] <= down[end] for end in down)]
                with self.subTest(aid, clip=clip):
                    self.assertGreater(len(lying), 0)
                    self.assertLessEqual(max(lying), UNDERSIDE["belly"])

    def test_no_hind_leg_folds_further_than_asleep(self):
        for aid in self.models:
            model = self.models[aid]
            most = [bend + FOLD for bend in hind_bends(model, model.model.pose("Sleep", 0))]
            for clip in ("LieDown", "GetUp"):
                bends = [hind_bends(model, model.model.pose(clip, key)) for key in range(model.model.keys(clip))]
                for n, name in enumerate(("left stifle", "left hock", "right stifle", "right hock")):
                    with self.subTest(aid, clip=clip, joint=name):
                        track = [bend[n] for bend in bends]
                        self.assertLessEqual(max(track), most[n], f"key {track.index(max(track))}")

    def test_little_of_the_hind_legs_skin_is_crushed(self):
        # single faces in the fold of a joint pass through nothing in every one of these, asleep too: it is how much of the skin does that counts
        for aid in self.models:
            model = self.models[aid]
            faces = [f for f in model.faces if any(model.lead[i].startswith(HIND) for i in f)]
            areas = [area([model.points[i] for i in f]) for f in faces]
            skin = Skinning(model.points, model.held, sorted({i for f in faces for i in f}))
            for clip in ("LieDown", "GetUp"):
                with self.subTest(aid, clip=clip):
                    for key in range(0, model.model.keys(clip), 3):
                        placed = skin.place(model.model.pose(clip, key))
                        crushed = sum(was for f, was in zip(faces, areas) if area([placed[i] for i in f]) < CRUSHED * was)
                        self.assertLessEqual(crushed / sum(areas), MOST_CRUSHED, f"key {key}")

    def test_no_leg_goes_through_another_on_the_way(self):
        # at every key, which test_planted_feet.py does not look at: a leg passes through another in three or four
        for aid in self.models:
            model = self.models[aid]
            for clip in ("LieDown", "GetUp"):
                with self.subTest(aid, clip=clip):
                    found = tangles(model, clip, range(model.model.keys(clip)))
                    self.assertEqual({}, {pair: worst for pair, worst in found.items() if worst[0] > DEEP})

    def test_the_tail_is_not_pinched(self):
        for aid in self.models:
            model = self.models[aid]
            tail = [f for f in model.faces if all(model.lead[i].startswith("Tail") for i in f)]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            self.assertTrue(tail)
            rest = {face: area([model.points[i] for i in face]) for face in map(tuple, tail)}
            for clip, step in (("Sleep", 420), ("LieDown", 5), ("GetUp", 5)):
                with self.subTest(aid, clip=clip):
                    for key in range(0, model.model.keys(clip), step):
                        placed = skin.place(model.model.pose(clip, key))
                        least = min(area([placed[i] for i in face]) / size for face, size in rest.items() if size > 1e-6)
                        self.assertGreaterEqual(least, PINCH, f"at key {key}")

    def test_asleep_both_hocks_are_down(self):
        for aid in self.models:
            model = self.models[aid]
            for side in "LR":
                both = {f"HindShin_{side}", f"HindLower_{side}"}
                hock = [i for i, held in enumerate(model.held) if both <= {model.model.names[bone] for bone, weight in held if weight > 0.2}]
                with self.subTest(aid, side=side):
                    self.assertLessEqual(Skinning(model.points, model.held, hock).lowest(model.model.pose("Sleep", 0)), HOCK)

    def test_asleep_the_hind_legs_lie_out_to_the_side(self):
        # resting on the left hip, both hind legs point to the right (-x), ahead of the hip; the pig's each to its own side
        for aid in self.models:
            model = self.models[aid]
            pose = model.model.pose("Sleep", 0)
            for side in "LR":
                hip, hoof = (glbrig.apply(pose[model.model.names.index(f"{n}_{side}")], model.at(f"{n}_{side}")) for n in ("HindUpper", "HindFoot"))
                way = 1.0 if aid == FARM[4] and side == "L" else -1.0
                with self.subTest(aid, side=side):
                    self.assertGreaterEqual(way * (hoof[0] - hip[0]), ASIDE, "not to the side")
                    self.assertGreater(hoof[2], hip[2], "not ahead of the hip")

    def test_asleep_the_tail_is_not_in_the_rump(self):
        for aid in self.models:
            model = self.models[aid]
            rump = [f for piece in surfaces(model, lambda i: i) if any(model.lead[i] == "Hips" for i in piece) for f in model.faces if f[0] in piece]
            tail = [i for i in range(len(model.points)) if model.lead[i].startswith("Tail")]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            rest = len(list(depth(model.points, tail, rump)))
            with self.subTest(aid):
                self.assertLessEqual(len(list(depth(skin.place(model.model.pose("Sleep", 0)), tail, rump))), rest + BURIED)

    def test_a_knee_that_is_down_stays_put(self):
        for aid in self.models:
            model = self.models[aid]
            for side in "LR":
                bone = f"FrontLower_{side}"
                for clip, last in (("LieDown", -1), ("GetUp", 0)):
                    knee = [glbrig.apply(model.model.pose(clip, k)[model.model.names.index(bone)], model.at(bone)) for k in range(model.model.keys(clip))]
                    low = min(p[1] for p in knee)
                    down = [p for p in knee if p[1] < low + 0.015]
                    with self.subTest(aid, side=side, clip=clip):
                        self.assertLessEqual(max(math.hypot(p[0] - down[last][0], p[2] - down[last][2]) for p in down), KNEE)

    def test_asleep_the_back_breathes(self):
        for aid in self.models:
            model = self.models[aid]
            mine = part(model, ("Spine",))
            skin = Skinning(model.points, model.held, mine)
            tops = [max(p[1] for p in skin.place(model.model.pose("Sleep", key)) if p) for key in range(0, model.model.keys("Sleep"), 7)]
            with self.subTest(aid):
                self.assertGreaterEqual(max(tops) - min(tops), BREATH)

    def test_asleep_the_lids_have_turned_and_slid_as_the_manifest_says(self):
        for aid in self.models:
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
        for aid in self.models:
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
        for aid in self.models:
            model = self.models[aid]
            most = LURCH * model.at("HindUpper_L")[1]                     # as for an animal 1 m at the hip
            for clip in ("LieDown", "GetUp"):
                with self.subTest(aid, clip=clip):
                    worst = lurches(model, clip)[0]
                    self.assertLessEqual(worst[0], most, f"{worst[1]} at key {worst[2]}")

    def test_no_skin_lurches(self):
        # a bone that flips over about its own length leaves every joint where it was: only the skin round it shows the jump
        for aid in self.models:
            model = self.models[aid]
            most = LURCH * model.at("HindUpper_L")[1]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            for clip in ("LieDown", "GetUp"):
                with self.subTest(aid, clip=clip):
                    a, b = (skin.place(model.model.pose(clip, key)) for key in (0, 1))
                    for key in range(2, model.model.keys(clip)):
                        c = skin.place(model.model.pose(clip, key))
                        over, i = max((math.dist([p + q for p, q in zip(a[i], c[i])], [2 * q for q in b[i]])
                                       - (LID_JUMP.get(aid, most) if model.lead[i].startswith("eyelid") else most), i) for i in range(len(b)))
                        self.assertLessEqual(over, 0.0, f"{model.lead[i]} at key {key - 1}")
                        a, b = b, c

    def test_a_hoof_on_the_floor_does_not_slide(self):
        # flat or tipped on its toe: a point that comes down stays where it came down for as long as it stays down
        for aid in self.models:
            model = self.models[aid]
            for end in ("Front", "Hind"):
                for side in "LR":
                    foot = f"{end}Foot_{side}"
                    skin = Skinning(model.points, model.held, part(model, (foot,)))
                    for clip in CLIPS:
                        with self.subTest(aid, foot=foot, clip=clip):
                            stood, worst, when = {}, 0.0, None
                            for key in range(model.model.keys(clip)):
                                for i, p in enumerate(skin.place(model.model.pose(clip, key))):
                                    if not p or p[1] > FLAT:
                                        stood.pop(i, None)
                                        continue
                                    a = stood.setdefault(i, p)
                                    moved = math.hypot(a[0] - p[0], a[2] - p[2])
                                    if moved > worst:
                                        worst, when = moved, key
                            self.assertLessEqual(worst, SLIDE, f"at key {when}")

    def test_knees_bend_forward_and_hocks_back(self):
        for aid in self.models:
            model = self.models[aid]
            for clip in CLIPS:
                for end, wrong in (("Front", -1.0), ("Hind", 1.0)):
                    for side in "LR":
                        with self.subTest(aid, clip=clip, leg=end + side):
                            worst = max(wrong * off_line(*joints(model, model.model.pose(clip, key), end, side))
                                        for key in range(model.model.keys(clip)))
                            self.assertLessEqual(worst, BEND)

    def test_the_head_goes_little_deeper_than_at_rest(self):
        for aid in self.models:
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    for key, neck, other in head_sinks(self.models[aid], clip, step=6):
                        self.assertLessEqual(max(neck, other), DEEPER[name_of(aid)], f"at key {key}")

    def test_the_eyes_shut_late_stay_shut_and_open_early(self):
        for aid in self.models:
            model, turn = self.models[aid], ASSETS[aid]["eyelids"]["turn"]
            for bone in ("eyelid_l", "eyelid_r"):
                with self.subTest(aid, bone=bone):
                    down, rest, up = (angles(model, clip, bone) for clip in CLIPS)
                    self.assertLess(max(abs(a) for a in down[:int(0.6 * (len(down) - 1))]), 0.5, "shut too soon")
                    self.assertLess(abs(down[-1] - turn), 0.5)
                    self.assertLess(max(abs(a - turn) for a in rest), 0.5)
                    self.assertLess(abs(up[0] - turn), 0.5)
                    self.assertLess(max(abs(a) for a in up[int(0.15 * (len(up) - 1)):]), 0.5, "open late")


class OneAnimal(unittest.TestCase):
    """The cow's udder and the horse's mane."""

    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / ASSETS[aid]["glb"]) for aid in FARM[:2]}

    def test_no_leg_is_inside_the_udder(self):
        model = self.models[FARM[0]]
        udder = set(part(model, ("Udder",)))
        faces = [f for f in model.faces if set(f) <= udder]
        legs = [i for i in range(len(model.points)) if model.lead[i].startswith("Hind")]
        skin = Skinning(model.points, model.held, sorted({*udder, *legs}))
        deepest = lambda clip, key: max(depth(skin.place(model.model.pose(clip, key)), legs, faces).values(), default=0.0)
        rest = deepest("Idle", 0)                                         # the thighs' tops are in the udder's root
        for clip in CLIPS:
            with self.subTest(clip=clip):
                worst = [deepest(clip, key) for key in range(model.model.keys(clip) if clip != "Sleep" else 1)]
                self.assertLessEqual(max(worst), PRESSED if clip == "Sleep" else rest + PRESSED, f"key {worst.index(max(worst))}")

    def test_the_udder_keeps_between_the_thighs(self):
        """The hind legs step under the belly, and an udder that stays with the pelvis is left hanging behind them, under the tail."""
        model = self.models[FARM[0]]
        rest = udder_behind(model, "Idle", (0,))[0]
        for clip in ("LieDown", "GetUp"):
            behind = udder_behind(model, clip, range(model.model.keys(clip)))
            with self.subTest(clip=clip):
                self.assertLessEqual(max(behind), rest + OUT, f"key {behind.index(max(behind))}")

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
