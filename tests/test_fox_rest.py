"""The fox's Sit, LieDown, Sleep and GetUp, held to all that test_cat_rest.py holds the cats to, and its brush, which goes through neither the body, the head
nor a leg. Clips broken on purpose show that the measures see what they are there for."""

import functools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catrest  # noqa: E402
import test_cat_rest as whole  # noqa: E402
from catrest import FOX, FOX_SECONDS  # noqa: E402

NOSE = 0.03                     # metres from the sleeper's nose to its brush
SPAN = 14                       # keys of a clip that a broken one is measured over


class Broken(catrest.Cat):
    """The fox with some bones, and what hangs from them, moved in a stretch of its clips. `spoil(key)`: metres (sideways, up, ahead)."""

    def __init__(self, bones, spoil):
        self.moved, self.spoil = bones, None
        super().__init__(FOX)
        self.spoil = spoil

    def pose(self, clip, key):
        matrices = super().pose(clip, key)
        if self.spoil is None or clip != "GetUp":
            return matrices
        by = self.spoil(key)
        return [[[*row[:3], row[3] + d] for row, d in zip(m, by)] if name in self.moved else m for name, m in zip(self.model.model.names, matrices)]


class FoxRest(whole.CatRest):
    LASTING = FOX_SECONDS

    def each(self, check):
        with self.subTest(FOX):
            check(catrest.cat(FOX))

    def check_the_brush_goes_through_nothing(self, fox):
        for what in ("body", "head", "a leg"):
            self.limit(fox, f"brush through {what}", 0)
            self.limit(fox, f"brush inside {what}", 0)

    def check_asleep_the_brush_lies_against_the_nose(self, fox):
        points = fox.measure("Sleep")["first"]
        nose = max(fox.led["Head"], key=lambda i: fox.idle[i][2])
        near = min(math.dist(points[nose], points[i]) for face in fox.brush for i in face)
        self.assertLessEqual(near, NOSE)


class BrokenClips(unittest.TestCase):
    """GetUp ends on the standing pose: the same measures over its last keys, once as it is and once spoiled."""

    @staticmethod
    @functools.lru_cache(maxsize=None)
    def worst(bones=(), spoil=None):
        fox = Broken(bones, spoil or (lambda _key: (0.0, 0.0, 0.0)))
        last = fox.model.model.keys("GetUp") - 1
        found, paws = catrest.Worst(), {foot: catrest.Paw(fox.led[catrest.LEGS[foot][2]], fox.size) for foot in catrest.LEGS}
        for key in range(last - SPAN, last + 1):
            matrices = fox.pose("GetUp", key)
            points = fox.skin.place(matrices)
            fox._carried(points, paws, found, key)
            fox._insides(points, matrices, found, key)
        return {**{what: value for what, (value, _key) in found.found.items()}, "slip": max(paw.most_slip for paw in paws.values())}

    def test_as_it_is_it_passes(self):
        worst = self.worst()
        self.assertLessEqual(worst["slip"], whole.SLIP)
        for what in ("front end in the air", "hind end in the air", "brush through body", "brush through head", "brush through a leg", "paw in the head"):
            self.assertEqual(worst[what], 0, what)

    def test_a_sliding_paw_is_caught(self):
        self.assertGreater(self.worst(("FrontFoot_L",), lambda key: (0.0, 0.0, 0.0005 * (key % 100)))["slip"], whole.SLIP)

    def test_a_fox_off_the_floor_is_caught(self):
        legs = tuple(bone for bones in catrest.LEGS.values() for bone in bones)
        worst = self.worst(legs, lambda _key: (0.0, 0.02, 0.0))
        self.assertEqual((worst["front end in the air"], worst["hind end in the air"]), (1, 1))

    def test_a_brush_in_the_body_is_caught(self):
        worst = self.worst(catrest.TAIL, lambda _key: (0.0, 0.0, 0.2))
        self.assertGreater(worst["brush through body"] + worst["brush inside body"], 0)

    def test_a_leg_in_the_head_and_one_through_the_other_are_caught(self):
        self.assertGreater(self.worst(catrest.LEGS["LF"], lambda _key: (0.0, 0.25, 0.15))["leg in the head"], whole.IN_HEAD)
        self.assertGreater(self.worst(catrest.LEGS["LF"], lambda _key: (-0.08, 0.0, 0.0))["forelegs through each other"], whole.THROUGH)

    def test_a_shoulder_out_of_the_chest_is_caught(self):
        fox = catrest.cat(FOX)
        self.assertGreater(self.worst(catrest.LEGS["LF"], lambda _key: (0.0, 0.0, 0.05))["shoulder out of the chest"], fox.in_use(catrest.FRONT))


if __name__ == "__main__":
    unittest.main()
