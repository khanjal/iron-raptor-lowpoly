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
import coatlayers  # noqa: E402
import test_cat_rest as whole  # noqa: E402
from catrest import FOX, FOX_SECONDS  # noqa: E402

NOSE = 0.03                     # metres from the sleeper's nose to its brush
COAT = 0.0014                   # m2 of the coat that nothing sees standing in sight, in another colour than the coat round it: at any key
UNCURLED = 0.0004               # the same while the neck is not curled round
STRAIGHT = {"Idle": (0, 239), "Walk": (0, 50), "Sit": (0, 300), "LieDown": (0, 190), "GetUp": (115, 372)}        # the keys in which it is not
OVER_BACK = 0.004               # metres a hind leg may be higher than the back
ON = 0.004                      # metres between the upper hind paw asleep and the leg it lies on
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
    LID_JUMP = 0.018            # its lids pass the shares at which a splinter of the lash stands clear of the eye in one key (test_dog_eyelids.py)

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

    def check_no_layer_of_the_coat_slides_out_through_another(self, fox):
        coat = coatlayers.Coat(fox)
        with self.subTest("a strip of the back's colour in the white of the chest"):       # of the skin itself, so at every key of every clip
            self.assertEqual(sum(size for *_, size in coat.strip), 0)
        for clip in ("Idle", "Walk", *FOX_SECONDS):
            shown = [coat.showing(fox.place(clip, key)) for key in range(fox.model.model.keys(clip))]
            first, last = STRAIGHT.get(clip, (0, -1))
            for what, limit, keys in (("at all", COAT, shown), ("neck straight", UNCURLED, shown[first:last + 1])):
                worst = max(keys, default=0.0)
                with self.subTest(clip, what=what, key=shown.index(worst) if keys else None):
                    self.assertLessEqual(worst, limit)

    def check_a_hind_leg_is_never_held_up_over_the_back(self, fox):
        back = {i for face in fox.trunk for i in face}
        for clip in catrest.ONCE:
            for foot in catrest.HIND:
                points = [i for bone in catrest.LEGS[foot] for i in fox.led[bone] if i not in back]
                over, key = max((max(p[i][1] for i in points) - max(p[i][1] for i in back), key)
                                for key in range(fox.model.model.keys(clip)) for p in (fox.place(clip, key),))
                with self.subTest(clip, foot=foot, key=key):
                    self.assertLessEqual(over, OVER_BACK)

    def check_asleep_the_upper_hind_paw_lies_on_the_lower_leg(self, fox):
        points = fox.measure("Sleep")["first"]
        under = [[points[i] for i in face] for face in fox.limbs["RH"]]
        self.assertLessEqual(min(catrest._to_skin(points[i], under) for i in fox.led["HindFoot_L"]), ON)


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
