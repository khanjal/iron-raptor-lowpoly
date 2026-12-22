"""A playable alien's added clips keep its limbs out of its body: thigh, shin, foot, arm, claw and small arm against thorax, head and
abdomen, at every key and half way to the next. (The limbs against each other: test_alien_insectoid.py.)"""
import unittest

from tests import aliendepth, alienlimbs

AID = "GA_Insectoid_01"
CLIPS = ("Scuttle", "Sprint", "Crouch", "CrouchWalk")
LIMBS = ("Thigh_", "Shin_", "Foot_", "UpperArm_", "Fore_", "Arm2_")
BODY = ("Spine", "Head", "Abdomen")
DEEP = 0.009                    # metres: as deep as the joints of its Walk go


class PlayableClear(unittest.TestCase):
    def test_no_limb_sinks_into_the_body(self):
        model = alienlimbs.load(AID)
        names = [model.names[part.bone] for part in model.parts]
        depths = aliendepth.Depths(model, [i for i, n in enumerate(names) if n.startswith(LIMBS)], [i for i, n in enumerate(names) if n in BODY])
        for clip in CLIPS:
            worst = {}
            for k in range(2 * (model.keys(clip) - 1)):
                for (i, j), deep in depths.at(model.pose(clip, k / 2)).items():
                    key = names[i], names[j]
                    worst[key] = max(worst.get(key, 0.0), deep)
            with self.subTest(clip):
                self.assertEqual({key: round(v, 3) for key, v in worst.items() if v > DEEP}, {})


if __name__ == "__main__":
    unittest.main()
