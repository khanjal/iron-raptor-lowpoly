"""The shapes hanging cloth and long hair take while someone lies down and gets up ("Bed0", "Bed1", ...; art/scripts/lie_fit.py): none is on in any other
clip, no point of what they move jerks, and the upper arm a sleeper leans on does not go far through the ribs behind, which no cloth could go round."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_hair as hair  # noqa: E402
from peoplerig import Skinned, ROOT  # noqa: E402
from shapekeys import Shaped, moved_points, names, shares  # noqa: E402

NORDICS = tuple(f"GP_Nordic_0{n}" for n in range(1, 10))
MOVES = ("LieDown", "GetUp")
ENDS = "Bed0"                   # the one that is on as a move starts and ends, and so changes the cloth from one clip to the next
CHANGE = .015                   # metres the speed of a point may change from one key to the next, and what ENDS may move one by
EVERY = 6                       # keys between two at which the arm is looked at
ROOT_OF_ARM = .09               # metres of the upper arm from the shoulder on that are in the body on anyone
IN_RIBS = .042                  # metres the rest of it may be deeper in the trunk than it is sitting (up to 69 mm before the elbow was swung clear, 40 since)


def bed_shapes(model):
    return [name for name in names(model) if name.startswith("Bed")]


class LyingShapes(unittest.TestCase):
    def test_they_are_on_in_the_two_moves_only(self):
        for person in NORDICS:
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            for clip in model.model.clips:
                last = model.model.keys(clip) - 1
                for key in range(last + 1) if clip in MOVES else {0, last // 2, last}:
                    on = {name: share for name, share in shares(model.model, 0, clip, key).items() if name.startswith("Bed") and share > 1e-4}
                    sitting = (clip, key) in (("LieDown", 0), ("GetUp", last))
                    lying = (clip, key) in (("LieDown", last), ("GetUp", 0))
                    with self.subTest(person, clip=clip, key=key):
                        if clip not in MOVES or lying:
                            self.assertEqual(on, {})
                        elif sitting:
                            self.assertLessEqual(set(on), {ENDS})

    def test_no_point_jerks(self):
        for person in NORDICS:
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            model.mesh_number = 0
            moved = [moved_points(model, name) for name in bed_shapes(model)]
            loose = [i for i, p in enumerate(model.points) if any(math.dist(p, other[i]) > .001 for other in moved)]
            if ENDS in names(model):
                hop = max(math.dist(p, q) for p, q in zip(model.points, moved_points(model, ENDS)))
                with self.subTest(person, clip="from Sit to LieDown"):
                    self.assertLessEqual(hop, CHANGE)
            shaped = Shaped(model, loose)
            for clip in MOVES if loose else ():
                places = [shaped.place(clip, key) for key in range(model.model.keys(clip))]
                speeds = [[math.dist(one[i], two[i]) for i in loose] for one, two in zip(places, places[1:])]
                change, key = max((max(abs(a - b) for a, b in zip(one, two)), key) for key, (one, two) in enumerate(zip(speeds, speeds[1:]), 1))
                with self.subTest(person, clip=clip):
                    self.assertLess(change, CHANGE, f"at key {key}")

    def test_the_arm_leant_on_is_not_through_the_ribs(self):
        for person in NORDICS:
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            model.mesh_number = 0
            if not bed_shapes(model):
                continue
            shoulder = model.at("upperarm_l")
            arm = [i for i, p in enumerate(model.points) if model.lead[i] == "upperarm_l" and math.dist(p, shoulder) > ROOT_OF_ARM]
            still = [moved_points(model, name) for name in names(model)]
            fixed = [all(math.dist(p, other[i]) < 1e-5 for other in still) for i, p in enumerate(model.points)]
            trunk = [f for f in model.faces if all(model.lead[i].startswith(("spine", "pelvis")) and fixed[i] for i in f)]
            shaped = Shaped(model, {i for f in trunk for i in f} | set(arm))

            def depth(clip, key):
                points = shaped.place(clip, key)
                return hair.Solid(points, trunk).depth([points[i] for i in arm])

            sat = depth("LieDown", 0)
            for clip in MOVES:
                found = [(depth(clip, key), key) for key in range(0, model.model.keys(clip), EVERY)]
                with self.subTest(person, clip=clip):
                    self.assertLessEqual(max(found)[0], sat + IN_RIBS, f"at key {max(found)[1]}")


if __name__ == "__main__":
    unittest.main()
