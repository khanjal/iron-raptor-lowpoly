"""The six Greys are one race with six bodies: the same hands and bones, but each its own height, head and build."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import GREYS, ROOT, Skinned  # noqa: E402

FINGERS = ("thumb", "index", "middle", "ring", "pinky")


def finger_points(model):
    """The corners of the left fingers from the wrist, in units of the distance from the shoulder to the wrist: the same for bodies of any size."""
    wrist, shoulder = model.at("hand_l"), model.at("upperarm_l")
    size = math.dist(wrist, shoulder)
    return sorted(tuple(round((a - b) / size, 3) for a, b in zip(p, wrist)) for p, lead in zip(model.points, model.lead) if lead.startswith(FINGERS) and lead.endswith("_l"))


def build(model):
    """(the head's width and height, how far it is carried in front of the hips, the widest part of the shoulders and of the hips), as parts of the height."""
    tall = max(p[1] for p in model.points)
    head = [p for p, lead in zip(model.points, model.lead) if lead == "Head"]
    wide = [2 * max(abs(p[0]) for p, lead in zip(model.points, model.lead) if lead in bones) / tall for bones in (("spine_03",), ("pelvis",))]
    ahead = (max(p[2] for p in head) - model.at("pelvis")[2]) / tall                        # from the bone: a sash or a skirt would hide a stoop
    return (2 * max(abs(p[0]) for p in head) / tall, (max(p[1] for p in head) - min(p[1] for p in head)) / tall, ahead, *wide)


class GreyFamily(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {pid: Skinned(ROOT / "site" / "models" / f"{pid}.glb") for pid in GREYS}

    def test_all_have_the_same_hands(self):
        first = finger_points(self.models[GREYS[0]])
        self.assertGreater(len(first), 50)
        for pid in GREYS[1:]:
            with self.subTest(pid):
                own = finger_points(self.models[pid])
                self.assertEqual(len(own), len(first))
                self.assertLess(max(math.dist(p, q) for p, q in zip(own, first)), .004)

    def test_all_have_the_same_bones_and_clips(self):
        first = self.models[GREYS[0]].model
        for pid in GREYS[1:]:
            with self.subTest(pid):
                self.assertEqual(self.models[pid].model.names, first.names)
                self.assertEqual(list(self.models[pid].model.clips), list(first.clips))

    def test_no_two_have_the_same_body(self):
        bodies = {pid: build(model) for pid, model in self.models.items()}
        for n, one in enumerate(GREYS):
            for other in GREYS[n + 1:]:
                with self.subTest(f"{one} and {other}"):
                    self.assertGreater(max(abs(a - b) for a, b in zip(bodies[one], bodies[other])), .03)


if __name__ == "__main__":
    unittest.main()
