"""The shapes hanging cloth and long hair take while someone lies down and gets up ("Bed0", "Bed1", ...; art/scripts/lie_fit.py): none is on in any other
clip nor at a move's two ends, and the arm a sleeper leans on does not go far through the ribs behind, which no cloth could go round."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_capes as capes  # noqa: E402
import test_people_hair as hair  # noqa: E402
from peoplerig import Skinned, ROOT  # noqa: E402
from shapekeys import Shaped, moved_points, names, shares  # noqa: E402

NORDICS = tuple(f"GP_Nordic_0{n}" for n in range(1, 10) if n not in (5, 7))          # 05 and 07 do not lie down yet (NOTES.md)
MOVES = ("LieDown", "GetUp")
EVERY = 6                       # keys between two at which the arm is looked at
ROOT_OF_ARM = .09               # metres of the upper arm from the shoulder on that are in the body on anyone
TOP = .10                      # metres from the top of a cape down that is its shoulders
SLIT = .03                      # metres apart that the two halves of a cape are side by side at rest
OPENS = .030                    # metres that slit may open further than it does sitting
# metres the top may stand further off the body than standing or sitting (222 mm when one slid off)
CAPED = {"GP_Nordic_08": .030}
IN_RIBS = .020                  # metres the rest of it may be deeper in the trunk than it is sitting (17.5 mm measured, on GP_Nordic_01)
# A chest so wide that the arm is 48 mm deeper in it walking than sitting: held to the deepest that each place is standing, walking or sitting (24 mm more
# measured, at one point near the shoulder under the plate). The plate
# on that shoulder goes into the plate on the chest where the arm comes forward (58 mm at GetUp 90), one plate under the other; seen from no side.
WIDE_CHEST = "GP_Nordic_06"
WIDE_IN, PLATE_IN = .025, .060


def on_plate(model, arm):
    """Which places of an arm belong to a piece of armour on it: a piece that does not hang together with the elbow."""
    same = {}
    for a, b, c in ([tuple(round(v, 4) for v in model.points[i]) for i in face] for face in model.faces):
        for p, q in ((a, b), (b, c)):
            while same.get(p, p) != p:
                p = same[p]
            while same.get(q, q) != q:
                q = same[q]
            same[max(p, q)] = min(p, q)
            same.setdefault(min(p, q), min(p, q))
    out = {}
    for i in arm:
        p = tuple(round(v, 4) for v in model.points[i])
        while same[p] != p:
            p = same[p]
        out[i] = p
    elbow = out[min(arm, key=lambda i: math.dist(model.points[i], model.at("lowerarm_l")))]
    return [out[i] != elbow for i in arm]


class LyingShapes(unittest.TestCase):
    def test_they_are_on_in_the_two_moves_only(self):
        for person in NORDICS:
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            for clip in model.model.clips:
                last = model.model.keys(clip) - 1
                for key in range(last + 1) if clip in MOVES else {0, last // 2, last}:
                    on = {name: share for name, share in shares(model.model, 0, clip, key).items() if name.startswith("Bed") and share > 1e-4}
                    with self.subTest(person, clip=clip, key=key):
                        if clip not in MOVES or key in (0, last):           # a move begins and ends exactly as Sit and Sleep have the cloth
                            self.assertEqual(on, {})

    def test_a_cape_stays_on_the_shoulders(self):
        """A cape that is pushed clear of an arm may not come off the shoulders, nor its two halves part."""
        for person, off_more in CAPED.items():
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            model.mesh_number = 0
            cloth = {i for face in capes.cape_of(model) for i in face}
            high = max(model.points[i][1] for i in cloth)
            top = [i for i in cloth if model.points[i][1] > high - TOP]
            body = [f for f in model.faces if not cloth & set(f) and all(model.lead[i].startswith(hair.BODY) for i in f)]
            pairs = [(i, j) for i in cloth for j in cloth if model.points[i][0] > 0 > model.points[j][0] and math.dist(model.points[i], model.points[j]) < SLIT]
            shaped = Shaped(model, cloth | {i for f in body for i in f})

            def measured(clip, key):
                """(how far the furthest of its top is from the body, how wide the slit is)."""
                points = shaped.place(clip, key)
                tris = [[points[i] for i in f] for f in body]
                return max(min(hair.distance(points[i], tri) for tri in tris) for i in top), max((math.dist(points[i], points[j]) for i, j in pairs), default=0.0)

            sat = [max(both) for both in zip(measured("Sit", 0), measured("Idle", 0))]
            for clip in MOVES:
                found = [measured(clip, key) for key in range(0, model.model.keys(clip), 2)]
                with self.subTest(person, clip=clip, what="top"):
                    self.assertLessEqual(max(off for off, _wide in found), sat[0] + off_more)
                with self.subTest(person, clip=clip, what="slit"):
                    self.assertLessEqual(max(wide for _off, wide in found), sat[1] + OPENS)

    def test_the_arm_leant_on_is_not_through_the_ribs(self):
        """Every place of the upper arm, what is worn on it and the forearm, against how deep that place is in the trunk sitting."""
        for person in NORDICS:
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            model.mesh_number = 0
            shoulder = model.at("upperarm_l")
            arm = [i for i, p in enumerate(model.points) if model.lead[i] in ("upperarm_l", "lowerarm_l") and math.dist(p, shoulder) > ROOT_OF_ARM]
            still = [moved_points(model, name) for name in names(model)]
            fixed = [all(math.dist(p, other[i]) < 1e-5 for other in still) for i, p in enumerate(model.points)]
            trunk = [f for f in model.faces if all(model.lead[i].startswith(("spine", "pelvis")) and fixed[i] for i in f)]
            shaped = Shaped(model, {i for f in trunk for i in f} | set(arm))

            def depths(clip, key):
                points = shaped.place(clip, key)
                solid = hair.Solid(points, trunk)
                return [solid.depth([points[i]]) for i in arm]

            sat, plate = depths("LieDown", 0), [False] * len(arm)
            if person == WIDE_CHEST:
                plate = on_plate(model, arm)
                sat = [max(at) for at in zip(sat, depths("Idle", 0), *(depths("Walk", key) for key in range(0, model.model.keys("Walk"), EVERY)))]
            for clip in MOVES:
                found = [(deep - was, key, worn) for key in range(0, model.model.keys(clip), EVERY) for deep, was, worn in zip(depths(clip, key), sat, plate)]
                for worn, most in ((False, WIDE_IN if person == WIDE_CHEST else IN_RIBS), (True, PLATE_IN)):
                    deep, key, _worn = max((one for one in found if one[2] == worn), default=(0.0, 0, worn))
                    with self.subTest(person, clip=clip, plate=worn):
                        self.assertLessEqual(deep, most, f"at key {key}")


if __name__ == "__main__":
    unittest.main()
