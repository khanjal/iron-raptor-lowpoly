"""The six Greys sit down, sit and get up. What the people are held to (tests/test_people_transitions.py, which takes the Greys in too) and, on every
key of every one of the six: the thighs level and the back upright on the seat, the feet down or hanging side by side, no vertex that jumps or flicks,
the hips no more sharply moved than the people's, a foot on the floor still, and in the carry clips no finger skin folded past the hands' limit."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import GREYS, ROOT, Skinned  # noqa: E402
from test_grey_hands import hand_surfaces  # noqa: E402
from test_people_feet import foot_faults  # noqa: E402
sys.path.insert(0, str(ROOT / "art" / "scripts"))
import skin_measure  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from vr_check import triangle_distance as distance  # noqa: E402

MOVES = ("SitDown", "StandUp")
CARRIES = ("Carry", "CarryWalk", "CrouchCarry", "CarryOne")
JOLT = .004            # metres a key squared the hips may change their step: a touch-down takes several keys
PALM = .010           # metres a sitting palm may be from the thigh or the cloth under it: a resting hand rests on something
BEYOND = .045          # metres a vertex may move in a key more than the hips do (a turning head or reaching arm; the people's reach .058)
FLICK = .018           # metres a vertex may go one way and straight back in the next key (the people's moves reach .012 where they turn)
LEVEL = 10.0           # degrees a sitting thigh may be off level
UPRIGHT = 10.0         # degrees the trunk may lean further, sitting, than standing
FLOOR = .012           # metres a sole may be over the floor and stand on it


def path(pid):
    return ROOT / "site" / "models" / f"{pid}.glb"


def joint(model, clip, key, bone):
    return glbrig.apply(model.pose(clip, key)[model.model.names.index(bone)], model.at(bone))


def pelvis_jolt(model, clip):
    """The largest change of the hips' step from one key to the next."""
    at = [joint(model, clip, k, "pelvis") for k in range(model.model.keys(clip))]
    return max(math.dist([2 * b for b in mid], [a + c for a, c in zip(before, after)]) for before, mid, after in zip(at, at[1:], at[2:]))


def lean(model, clip):
    low, high = joint(model, clip, 0, "pelvis"), joint(model, clip, 0, "neck_01")
    return math.degrees(math.atan2(high[2] - low[2], high[1] - low[1]))


def jumps(model, clip):
    """(the most a vertex outruns the hips in a key, the largest step a vertex takes and takes straight back)."""
    over, flick, before, step = 0.0, 0.0, None, None
    for key in range(model.model.keys(clip)):
        now = model.skinned(model.pose(clip, key))
        hips = joint(model, clip, key, "pelvis")
        if before:
            moved = [glbrig.sub(p, q) for p, q in zip(now, before[0])]
            general = math.dist(hips, before[1])
            over = max(over, max(math.hypot(*m) for m in moved) - general)
            if step:
                flick = max([flick, *(min(math.hypot(*a), math.hypot(*b)) for a, b in zip(step, moved) if glbrig.dot(a, b) < 0)])
            step = moved
        before = now, hips
    return over, flick


def worst_fold(model, side, clip):
    """The largest fold (degrees) of a hand's skin that has grown past its fold at rest, over every key."""
    own = hand_surfaces(model, side)[0][0]
    kept, faces = skin_measure.weld(model.points, [f for f in model.faces if f[0] in own])
    shape = skin_measure.Shape([model.points[i] for i in kept], faces)
    worst = 0.0
    for key in range(model.model.keys(clip)):
        posed = model.skinned(model.pose(clip, key))
        worst = max([worst, *shape.folds([posed[i] for i in kept])])
    return worst


def palm_gaps(model, side):
    """How far (metres) the nearest point of one sitting palm is from the body or cloth under it, at the start of Sit."""
    points = model.skinned(model.pose("Sit", 0))
    arm = tuple(f"{name}_{side}" for name in ("lowerarm", "hand")) + tuple(f"{f}_0{k}_{side}" for f in ("thumb", "index", "middle", "ring", "pinky")
                                                                          for k in (1, 2, 3, 4))
    palm = [points[i] for i, bone in enumerate(model.lead) if bone == f"hand_{side}"]
    low, high = ([pick(p[k] for p in palm) + way * PALM for k in range(3)] for pick, way in ((min, -2), (max, 2)))
    under = [tri for tri in (tuple(points[i] for i in f) for f in model.faces if not any(model.lead[i] in arm for i in f))
             if all(min(p[k] for p in tri) <= high[k] and max(p[k] for p in tri) >= low[k] for k in range(3))]
    return min((distance(p, tri) for p in palm for tri in under), default=1.0)


class GreysSit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {pid: Skinned(path(pid)) for pid in GREYS}

    def test_all_six_have_the_clips(self):
        for pid, model in self.models.items():
            self.assertLessEqual({*MOVES, "Sit", *CARRIES}, set(model.model.clips), pid)

    def test_the_thighs_are_level_and_the_back_upright(self):
        for pid, model in self.models.items():
            with self.subTest(pid):
                for side in "lr":
                    hip, knee = (joint(model, "Sit", 0, f"{bone}_{side}") for bone in ("thigh", "calf"))
                    self.assertLess(abs(math.degrees(math.atan2(knee[1] - hip[1], knee[2] - hip[2]))), LEVEL, side)
                self.assertLess(lean(model, "Sit") - lean(model, "Idle"), UPRIGHT)

    def test_the_feet_are_down_or_hang_side_by_side(self):
        for pid, model in self.models.items():
            with self.subTest(pid):
                posed = model.skinned(model.pose("Sit", 0))
                soles = []
                for side in "lr":
                    own = [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")]
                    soles.append(min(posed[i][1] for i in own) - min(model.points[i][1] for i in own))
                self.assertGreaterEqual(min(soles), -.003)
                if max(soles) > FLOOR:                                   # they hang
                    ankles = [joint(model, "Sit", 0, f"foot_{side}") for side in "lr"]
                    hips = [joint(model, "Sit", 0, f"thigh_{side}") for side in "lr"]
                    self.assertLess(abs(soles[0] - soles[1]), .01)
                    self.assertLess(abs(ankles[0][0] - ankles[1][0]), 1.2 * abs(hips[0][0] - hips[1][0]))

    def test_no_vertex_jumps_or_flicks(self):
        for pid, model in self.models.items():
            for clip in MOVES:
                with self.subTest(pid, clip=clip):
                    over, flick = jumps(model, clip)
                    self.assertLessEqual(over, BEYOND)
                    self.assertLessEqual(flick, FLICK)

    def test_sitting_the_palms_rest_on_something(self):
        for pid, model in self.models.items():
            palms = {side: palm_gaps(model, side) for side in "lr"}
            for side, gap in palms.items():
                with self.subTest(pid, side=side):
                    self.assertLessEqual(gap, PALM)

    def test_the_hips_are_eased(self):
        for pid, model in self.models.items():
            for clip in MOVES:
                with self.subTest(pid, clip=clip):
                    self.assertLessEqual(pelvis_jolt(model, clip), JOLT)

    def test_a_foot_on_the_floor_does_not_slide(self):
        for pid, model in self.models.items():
            for clip in MOVES:
                with self.subTest(pid, clip=clip):
                    sunk, _lifted, slid = foot_faults(model, clip)
                    self.assertGreaterEqual(sunk, -.002)
                    self.assertLessEqual(slid, .005)

    def test_no_finger_folds_hard_round_a_load(self):
        for pid, model in self.models.items():
            for side in "lr":
                for clip in CARRIES:
                    with self.subTest(pid, side=side, clip=clip):
                        self.assertLessEqual(worst_fold(model, side, clip), skin_measure.FOLD)


if __name__ == "__main__":
    unittest.main()
