"""The cats' Run, measured at every key of the GLBs (tests/catrun.py): a gallop whose paws go back with the ground while they are down, flat and straight, that
flies twice a stride and is carried by a paw the rest of the time, closes, jerks nowhere and draws nothing through anything. Lengths are for a grown cat; what
depends on size is smaller for the kitten. The ground speeds of Walk and Run in art/data/gaits.json are compared with the clips.

    python -m tests.test_cat_run        prints the figures of every cat"""

import copy
import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catrest  # noqa: E402
import catrun  # noqa: E402
from catrest import CATS, FRONT, HIND, LEGS, TAIL  # noqa: E402
from catrun import CORE, RATE, Stride  # noqa: E402

GAITS = json.loads((catrest.ROOT / "art" / "data" / "gaits.json").read_text(encoding="utf-8"))
TABBY = "GN_CatTabby_faceted_01"
FAST = {"GN_CatKitten_faceted_01": 2.4}            # metres a second; the grown cats: GROWN_FAST
GROWN_FAST = 3.5
ORDER = ("LH", "RH", "RF", "LF")                   # as the paws land: a rotary gallop
PACE = 0.03                     # share by which a planted sole may miss the ground's way in one key
WALK_PACE = 0.01                # and by which the speed of Walk in the data may differ from the clip's
ASIDE = LEVEL = 0.002           # metres a planted sole may go sideways, or be off its height at rest
SINK = 0.002                    # metres any point may be under the floor
HALF_PACE = 0.06                # the same halfway between two keys, where a sole goes along a bent line, not a straight one
FLIGHT = 3                      # keys: the longest the cat is off the floor
CLOSES = 0.0005                 # metres between the last key and the first
JERK = {"core": 0.010, "tail": 0.016}              # metres (grown) the step of a point may change from one key to the next
LEG_JERK = 0.95                 # and of a leg's points: this share of the way of the ground in one key, which a landing paw has to take up
TWITCH = 0.015                  # metres a paw may be off the smooth curve through its places two keys before and after: a landing takes 0.013
NOD, BOB = 3.0, 0.012           # degrees and metres (grown) the head may tip and go up and down
FACE = 0.0001                   # metres the lids and the face may differ from Walk's
WRIST = 105.0                   # degrees: about as far as a cat's carpus folds
THROUGH = 0.010                 # metres (grown) one leg may be in another
MORE = {"top of a foreleg out of the body": 0.010, "top of a hind leg out of the body": 0.006,        # metres (grown) more than at the worst key of Walk
        "end of a foreleg out of the body": 0.004, "end of a hind leg out of the body": 0.004}
MOST = {"joint of a foreleg out of the body": 0.0, "joint of a hind leg out of the body": 0.0, "foot of the neck out of the breast": 0.0,
        "leg in the head": 0.0, "paw in the trunk": 0.0, "foreleg in the trunk": 10.0, "hind leg in the trunk": 5.0,      # percent of its points: pressed on the belly
        "tail in the trunk": 0.0, "tail and a leg touch": 0, "a forepaw and a hind paw touch": 0}


def speed_of(aid):
    return FAST.get(aid, GROWN_FAST)


def faults(run, walk, fast):
    """{what is wrong: by how much} of a stride of Run made for `fast` metres a second; walk: the same cat's Walk."""
    size = run.cat.size
    drift = run.drift(fast) if all(run.landings(foot) for foot in LEGS) else {}
    tip, bob = run.level()
    half_along, half_height, half_under = run.between(fast) if drift else (0.0, 0.0, 0.0)
    found = {"footfalls out of order": run.order() != ORDER, "a paw does not land just once": max(abs(len(run.landings(foot)) - 1) for foot in LEGS)}
    held = {"speed": (abs(run.speed() / fast - 1.0) if drift else 1.0, PACE), "paw off the ground's pace": (max((d[0] for d in drift.values()), default=1.0), PACE),
            "paw goes sideways": (max((d[1] for d in drift.values()), default=1.0), ASIDE), "paw off the floor": (max((d[2] for d in drift.values()), default=1.0), LEVEL),
            "off the pace between keys": (half_along, HALF_PACE), "off the floor between keys": (half_height, LEVEL), "under the floor between keys": (half_under, SINK),
            "a paw twitches": (run.twitch(), TWITCH), "under the floor": (run.under(), SINK), "carried by nothing": (max(map(len, run.flights()), default=0), FLIGHT), "does not close": (run.gap(), CLOSES),
            "core jerks": (run.jump(CORE), JERK["core"]), "tail jerks": (run.jump(TAIL), JERK["tail"]),
            "leg jerks": (run.jump([bone for leg in LEGS.values() for bone in leg]), LEG_JERK * fast / RATE),
            "head tips": (tip, NOD), "head bobs": (bob, BOB * size), "face differs from Walk": (run.face(walk), FACE),
            "wrist folds": (max(catrest.fold(pose, run.cat.model.model.names, foot) for pose in run.poses for foot in FRONT), WRIST)}
    walking = walk.tops()
    for what, (value, _key) in run.insides().items():
        limit = walking[what] + MORE[what] * size if what in MORE else MOST.get(what, THROUGH * size)
        held[what] = (value, limit)
    found.update({what: value for what, (value, limit) in held.items() if value > limit + 1e-9})
    return {what: value for what, value in found.items() if value}


class CatRun(unittest.TestCase):
    def test_every_cat(self):
        """One pass over each cat, so that none is read twice."""
        for aid in CATS:
            cat = catrest.cat(aid)
            run, walk = Stride.of(cat, "Run"), Stride.of(cat, "Walk")
            with self.subTest(aid, check="nothing is wrong"):
                self.assertEqual({}, faults(run, walk, speed_of(aid)))
            with self.subTest(aid, check="footfalls"):
                self.check_the_footfalls(run)
            with self.subTest(aid, check="the data's speeds are the clips'"):
                self.check_the_speeds(aid, run, walk)

    def check_the_footfalls(self, run):
        """The hind paws land together, then the forepaws one after the other, each down for three keys at the least; between the pairs the cat flies."""
        first = {foot: run.landings(foot)[0][0] for foot in LEGS}
        self.assertEqual(ORDER, run.order())
        self.assertGreaterEqual(min(len(run.landings(foot)[0]) for foot in LEGS), 3)
        self.assertLessEqual((first["RH"] - first["LH"]) % run.count, 1)
        self.assertIn((first["LF"] - first["RF"]) % run.count, (1, 2, 3))
        self.assertEqual(2, len(run.flights()))

    def check_the_speeds(self, aid, run, walk):
        for clip, stride, within in (("Run", run, PACE), ("Walk", walk, WALK_PACE)):
            said = GAITS[aid][clip]
            self.assertAlmostEqual(1.0, stride.speed() / said["speed"], delta=within, msg=clip)
            self.assertAlmostEqual(said["seconds"], stride.count / RATE, delta=0.0005, msg=clip)
            self.assertEqual(said, catrest.ASSETS[aid]["gaits"][clip])
        self.assertAlmostEqual(GAITS[aid]["Run"]["speed"], speed_of(aid), delta=0.05)


class BrokenRuns(unittest.TestCase):
    """The tabby's Run, spoiled in one way at a time: each has to be found."""

    @classmethod
    def setUpClass(cls):
        cls.cat = catrest.cat(TABBY)
        cls.names = cls.cat.model.model.names
        cls.poses = [cls.cat.pose("Run", key) for key in range(cls.cat.model.model.keys("Run"))]
        cls.halves = [cls.cat.pose("Run", key + 0.5) for key in range(len(cls.poses) - 1)]
        cls.walk = Stride.of(cls.cat, "Walk")

    def spoiled(self, change, keys=None):
        """The names of the faults of the clip with change(bone, matrix) done to every bone at some keys (all, if not said)."""
        poses = copy.deepcopy(self.poses)
        for key in keys if keys is not None else range(len(poses)):
            for bone, matrix in zip(self.names, poses[key]):
                change(bone, matrix)
        return self.found(poses)

    def found(self, poses, halves=None, fast=GROWN_FAST):
        """The names of the faults of these poses; halves: those between them, the clip's own if not said."""
        return set(faults(Stride(self.cat, poses, halves or self.halves), self.walk, fast))

    @staticmethod
    def move(bones, x=0.0, y=0.0, z=0.0):
        def change(bone, matrix):
            if bones is None or bone in bones:
                for row, by in zip(matrix, (x, y, z)):
                    row[3] += by
        return change

    def test_the_clip_as_it_is(self):
        self.assertEqual(set(), self.spoiled(self.move(None)))

    def test_a_cat_in_the_floor(self):
        self.assertLessEqual({"under the floor", "paw off the floor"}, self.spoiled(self.move(None, y=-0.004)))

    def test_a_cat_over_the_floor(self):
        self.assertIn("carried by nothing", self.spoiled(self.move(None, y=0.02)))

    def test_a_paw_that_skates(self):
        self.assertIn("paw off the ground's pace", self.spoiled(self.move(LEGS["LH"], z=0.004), keys=(1,)))
        self.assertIn("paw goes sideways", self.spoiled(self.move(LEGS["LH"], x=0.004), keys=(1,)))

    def test_a_clip_played_backwards(self):
        self.assertLessEqual({"speed", "footfalls out of order"}, self.found(self.poses[::-1], self.halves[::-1]))

    def test_another_speed_than_the_clip_was_made_for(self):
        self.assertLessEqual({"speed", "paw off the ground's pace"}, self.found(self.poses, fast=GROWN_FAST * 1.05))

    def test_a_swinging_paw_that_twitches(self):
        """20 mm up at one key only, whichever key of the swing and whichever paw."""
        whole = Stride(self.cat, self.poses, self.halves)
        for foot in LEGS:
            for key in (key for key in range(1, whole.count) if whole.low[foot][key] > catrun.CONTACT):
                poses = list(self.poses)
                poses[key] = copy.deepcopy(poses[key])
                for bone, matrix in zip(self.names, poses[key]):
                    self.move(LEGS[foot], y=0.02)(bone, matrix)
                with self.subTest(foot=foot, key=key):
                    self.assertGreater(Stride(self.cat, poses).twitch(), TWITCH)

    def test_a_cat_in_the_floor_between_two_keys(self):
        halves = copy.deepcopy(self.halves)
        for bone, matrix in zip(self.names, halves[1]):
            self.move(None, y=-0.002)(bone, matrix)
        self.assertLessEqual({"under the floor between keys", "off the floor between keys"}, self.found(self.poses, halves))

    def test_a_loop_that_does_not_close(self):
        self.assertIn("does not close", self.spoiled(self.move(None, z=0.003), keys=(len(self.poses) - 1,)))

    def test_a_lurch(self):
        self.assertIn("core jerks", self.spoiled(self.move(None, y=0.01), keys=(6,)))

    def test_hind_legs_drawn_through_the_forelegs(self):
        inward = {bone: (-0.03 if foot == "LH" else 0.03) for foot in HIND for bone in LEGS[foot]}

        def change(bone, matrix):
            matrix[0][3] += inward.get(bone, 0.0)

        self.assertLessEqual({"a forepaw and a hind paw touch", "a foreleg and a hind leg in each other"}, self.spoiled(change))

    def test_a_foreleg_like_a_post_before_the_chest(self):
        self.assertLessEqual({"top of a foreleg out of the body", "end of a foreleg out of the body"}, self.spoiled(self.move(LEGS["LF"], z=0.04)))

    def test_a_neck_that_leaves_the_breast(self):
        def change(bone, matrix):
            """Neck1 turned 25 degrees farther down about its own joint."""
            if bone == "Neck1":
                turn = catrun.about_x(self.cat.model.at("Neck1"), 25.0)
                matrix[:] = catrun.glbrig.times(matrix, turn)

        self.assertIn("foot of the neck out of the breast", self.spoiled(change))

    def test_a_tail_between_the_legs(self):
        found = self.spoiled(lambda bone, matrix: self.move(TAIL, y=-0.05, z=0.05)(bone, matrix))
        self.assertTrue({"tail in the trunk", "tail and a leg touch"} & found, found)

    def test_a_shut_eye(self):
        self.assertIn("face differs from Walk", self.spoiled(self.move(("eyelid_l",), y=-0.005)))


def report():
    """Print every cat's figures."""
    for aid in CATS:
        cat = catrest.cat(aid)
        run, walk = Stride.of(cat, "Run"), Stride.of(cat, "Walk")
        drift = run.drift(speed_of(aid))
        print(f"{aid}: Walk {walk.speed():.3f} m/s in {walk.count / RATE:.4f} s, Run {run.speed():.3f} m/s in {run.count / RATE:.4f} s")
        legs = [bone for leg in LEGS.values() for bone in leg]
        print("  paws: {:.2%} off the pace, {:.2f} mm aside, {:.2f} mm off the floor".format(*(max(d[n] for d in drift.values()) * (1, 1000, 1000)[n] for n in range(3))),
              f"flights {run.flights()} under {run.under() * 1000:.2f} mm, closes {run.gap() * 1000:.3f} mm")
        print("  between keys: {:.1%} off the pace, {:.2f} mm off the floor, {:.2f} mm under it".format(*(v * n for v, n in zip(run.between(speed_of(aid)), (1, 1000, 1000)))),
              f"twitch {run.twitch() * 1000:.1f} mm")
        print("  step changes: core {:.1f}, tail {:.1f}, legs {:.1f} mm".format(*(run.jump(bones) * 1000 for bones in (CORE, TAIL, legs))), "head {:.2f} degrees, {:.4f} m".format(*run.level()),
              f"face {run.face(walk) * 1000:.3f} mm, wrist {max(catrest.fold(p, cat.model.model.names, f) for p in run.poses for f in FRONT):.0f} degrees")
        walking = walk.tops()
        for what, (value, key) in run.insides().items():
            if value or what in walking:
                print(f"  {what}: {value:.4f} at key {key}" + (f", in Walk {walking[what]:.4f}" if what in walking else ""))


if __name__ == "__main__":
    if len(sys.argv) > 1 or not math.isfinite(GROWN_FAST):
        unittest.main()
    report()
