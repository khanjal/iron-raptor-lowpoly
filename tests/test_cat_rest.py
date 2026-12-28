"""The cats' Sit, LieDown, Sleep and GetUp, measured at every key of the GLBs (tests/catrest.py): each starts where the one before ends, a paw that carries
the cat stands still and one that steps is lifted, something carries both ends of the body, no leg goes through the body, no wrist folds up, nothing
jumps. Lengths are for a grown cat; the kitten's are smaller by as much as it is. Every other cat: test_cat_rest_rest.py takes the others."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catrest  # noqa: E402
from catrest import CATS, ONCE, SECONDS  # noqa: E402

RATE = 60                       # keys a second in the GLB
SINK = 0.002                    # metres a part may go under the floor
HOVER = 0.002                   # metres the lowest part of the cat may be over the floor
JUMP = 0.006                    # metres the speed of any point of a grown cat may change from one key to the next
SLIP = 0.002                    # metres a paw may move, all told, while any of it presses on the floor
CLEAR, CLEAR_SMALL = 0.008, 0.005         # metres a step lifts the whole paw off the floor: a grown cat, the kitten
IN_TRUNK = 5.0                  # percent of a hind leg's skin that may be in the trunk: where the thigh and the belly press together
SHOULDER = 19.0                 # and of a foreleg's, counted against standing: it has no elbow, so a lifted paw pushes the top of the leg up into the chest
THROUGH = 0.010                 # metres one leg may reach into its neighbour
POKES = 0.002                   # metres the end of a foreleg may stand out of the chest of a sleeper
THIGH = 0.018                   # metres the top of a folded thigh may stand farther out of the flank than at the worst key of Walk or Sit
IN_LEG = 8.0                    # percent of a hind leg's skin that may be in the other one, folded on each other
IN_HEAD = 5.0                   # percent of a leg's skin that may be in the head resting on it, and none of a paw's
WRIST = 90.0                    # degrees a foreleg's wrist may fold
TOUCH = 0.01                    # metres: a part this near the floor rests on it
STILL = 0.002
SLIDE = 0.003                   # metres a resting paw may move


class CatRest(unittest.TestCase):
    HALF = 0
    LASTING = SECONDS
    LID_JUMP = JUMP

    def each(self, check):
        """check(cat) for this module's cats, one cat in memory at a time."""
        for aid in CATS[self.HALF::2]:
            with self.subTest(aid):
                check(catrest.cat(aid))

    def limit(self, cat, what, most, clips=tuple(SECONDS)):
        for clip in clips:
            value, key = cat.measure(clip)["worst"][what]
            self.assertLessEqual(value, most, f"{cat.aid} {clip} key {key}: {what}")

    def test_every_cat(self):
        """One pass over each cat, all its checks as sub-tests, so that no cat is measured twice."""
        checks = [getattr(self, name) for name in dir(self) if name.startswith("check_")]
        self.assertGreater(len(checks), 10)

        def all_of_them(cat):
            for check in checks:
                with self.subTest(cat.aid, check=check.__name__):
                    check(cat)

        self.each(all_of_them)

    def check_every_clip_is_there_and_lasts_as_said(self, cat):
        asset = catrest.ASSETS[cat.aid]
        self.assertLessEqual(set(SECONDS), set(asset["clips"]))
        self.assertLessEqual(set(ONCE), set(asset.get("once", ())))
        for clip, seconds in self.LASTING.items():
            self.assertAlmostEqual((cat.model.model.keys(clip) - 1) / RATE, seconds, delta=0.05)

    def check_each_clip_starts_where_the_one_before_ends(self, cat):
        def same(first, second, what):
            self.assertLessEqual(max(math.dist(a, b) for a, b in zip(first, second)), STILL, what)

        sit, down, asleep, up = (cat.measure(clip) for clip in SECONDS)
        same(sit["last"], sit["first"], "Sit closes")
        same(down["first"], sit["first"], "Sit to LieDown")
        same(down["last"], asleep["first"], "LieDown to Sleep")
        same(asleep["last"], asleep["first"], "Sleep closes")
        same(up["first"], asleep["first"], "Sleep to GetUp")
        same(up["last"], cat.idle, "GetUp to Idle")

    def check_nothing_jumps(self, cat):
        self.limit(cat, "jump", JUMP * cat.size)
        self.limit(cat, "lid jump", self.LID_JUMP * cat.size)

    def check_the_cat_is_on_the_floor(self, cat):
        self.limit(cat, "under the floor", SINK)
        self.limit(cat, "over the floor", HOVER)

    def check_something_carries_each_end_of_the_body(self, cat):
        self.limit(cat, "front end in the air", 0)
        self.limit(cat, "hind end in the air", 0)

    def check_paws_that_carry_stand_still(self, cat):
        for clip in SECONDS:
            for foot, slip in cat.measure(clip)["slip"].items():
                self.assertLessEqual(slip, SLIP, f"{clip} {foot}")

    def check_a_step_is_lifted(self, cat):
        clear = CLEAR if cat.size == 1.0 else CLEAR_SMALL
        for clip in ONCE:
            for foot, steps in cat.measure(clip)["steps"].items():
                self.assertTrue(steps, f"{clip} {foot} takes no step")
                self.assertGreaterEqual(min(steps), clear, f"{clip} {foot}")

    def check_no_leg_goes_through_the_body(self, cat):
        self.limit(cat, "hind leg in the trunk", IN_TRUNK)
        self.limit(cat, "front leg in the trunk", SHOULDER)
        self.limit(cat, "hind legs in each other", IN_LEG)

    def check_no_leg_goes_through_its_neighbour(self, cat):
        self.limit(cat, "forelegs through each other", THROUGH)
        self.limit(cat, "hind legs through each other", THROUGH)
        self.limit(cat, "a foreleg and a hind leg through each other", THROUGH)

    def check_asleep_the_forepaws_are_flat_and_the_shoulders_in_the_chest(self, cat):
        for foot in catrest.FRONT:
            asleep = cat.measure("Sleep")["first"]
            with self.subTest(foot):
                self.assertTrue(cat.stands(asleep, foot), "lies on its edge")
            with self.subTest(foot, end="shoulder"):
                self.assertLessEqual(cat.shoulder_out(asleep, foot), POKES)

    def check_the_shoulders_stay_in_the_chest(self, cat):
        """No farther out than at the worst key of its Walk."""
        self.limit(cat, "shoulder out of the chest", cat.in_use(catrest.FRONT), ("LieDown", "Sleep", "GetUp"))

    def check_the_hips_stay_in_the_body(self, cat):
        """The joint is in it at every key. A thigh folded up stands farther out of the flank at its top than in Walk or Sit, by so much and no more."""
        self.limit(cat, "hip joint out of the body", 0.0)
        self.limit(cat, "top of a thigh out of the body", cat.in_use(catrest.HIND) + THIGH * cat.size)

    def check_paws_legs_and_neck_against_the_head(self, cat):
        self.limit(cat, "paw in the head", 0.0)
        self.limit(cat, "leg in the head", IN_HEAD)
        self.limit(cat, "neck in the head", cat.measure("Sleep")["worst"]["neck in the head"][0], ONCE)           # curled up it is drawn into the head

    def check_no_wrist_folds_up(self, cat):
        self.limit(cat, "wrist", WRIST)

    def check_asleep_the_hips_and_waist_lie_on_the_floor(self, cat):
        for bone in ("Hips", "Spine"):
            self.assertLessEqual(cat.low(cat.measure("Sleep")["first"], (bone,)), TOUCH, bone)

    def check_resting_paws_do_not_slide(self, cat):
        for clip in ("Sit", "Sleep"):
            self.assertLessEqual(cat.measure(clip)["paws moved"], SLIDE, clip)

    def test_a_paw_that_turns_on_the_spot_is_caught(self):
        """One of its points stands still, so the paw does not travel; the others are dragged round it."""
        toes = [(0.0, 0.0, 0.0), (0.03, 0.0, 0.0), (0.0, 0.0, 0.03)]
        paw = catrest.Paw(range(3), 1.0)
        for degrees in range(11):
            c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
            paw.key([(c * x + s * z, y, c * z - s * x) for x, y, z in toes], True)
        self.assertGreater(paw.most_slip, 2 * SLIP)


if __name__ == "__main__":
    unittest.main()
