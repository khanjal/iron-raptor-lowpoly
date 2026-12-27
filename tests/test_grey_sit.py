"""The six Greys sit down, sit and get up. What the people are held to (tests/test_people_transitions.py, which takes the Greys in too) and, on every
key of every one of the six: the thighs level and the back upright on the seat, the feet down or hanging side by side, no vertex that jumps or flicks,
the hips no more sharply moved than the people's, a foot on the floor still, and in the carry clips no finger skin folded past the hands' limit."""

import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import GREYS, ROOT, Skinned, surfaces  # noqa: E402
from test_grey_hands import hand_surfaces, shown  # noqa: E402
from test_people_feet import foot_faults  # noqa: E402
from test_people_transitions import FOLDER, pressed_points  # noqa: E402
sys.path.insert(0, str(ROOT / "art" / "scripts"))
import skin_measure  # noqa: E402

MOVES = ("SitDown", "StandUp")
CARRIES = ("Carry", "CarryWalk", "CrouchCarry", "CarryOne")
JOLT = .004            # metres a key squared the hips may change their step: a touch-down takes several keys
PALM = (-.005, .010)   # metres the lowest point of a sitting palm may be under, and over, what is straight below it on the thigh or the lap
LAP = (.40, .66)       # where along the thigh, hip to knee, the middle of a resting palm lies: not at the belt or the belly
DIGITS = ("thumb", "index", "middle", "ring")
TIP_OVER = .012        # metres a fingertip may be over the leg or cloth under it; where nothing is under it, it hangs as it likes
DROOP = .04            # metres down: what is further under a finger than this is not under it (the shin, past the knee)
TIP_END = .008         # metres from a finger's far end that are its tip
SPEED = .009           # metres a key: the most a hand, elbow or fingertip changes its speed from one key to the next in a move
BEYOND = .045          # metres a vertex may move in a key more than the hips do (a turning head or reaching arm; the people's reach .058)
FLICK = .018           # metres a vertex may go one way and straight back in the next key (the people's moves reach .012 where they turn)
LEVEL = 10.0           # degrees a sitting thigh may be off level
UPRIGHT = 10.0         # degrees the trunk may lean further, sitting, than standing
HIP = .16              # metres round the hips in which cloth is looked at for folding through itself
THROUGH = .004         # metres both ends of an edge are from a face it goes through, to count: less is two layers lying on each other
LOOSE = {"GP_Grey_04": 41, "GP_Grey_06": 0}       # who wears loose cloth at the hips: how many edges go through it sitting (the elder's: in the crease under
#                                                   the sash, where it does not show; the knee-length coat the medic had at 90a26e0f: 33, and it looked torn)
NOT_CLOTH = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky", "neck", "Head", "foot", "ball")
FLOOR = .012           # metres a sole may be over the floor and stand on it


def path(pid):
    return Path(FOLDER or ROOT / "site" / "models") / f"{pid}.glb"


def joint(model, clip, key, bone):
    return glbrig.apply(model.pose(clip, key)[model.model.names.index(bone)], model.at(bone))


def pelvis_jolt(model, clip):
    """The largest change of the hips' step from one key to the next."""
    return speed_change([joint(model, clip, k, "pelvis") for k in range(model.model.keys(clip))])


def lean(model, clip):
    low, high = joint(model, clip, 0, "pelvis"), joint(model, clip, 0, "neck_01")
    return math.degrees(math.atan2(high[2] - low[2], high[1] - low[1]))


def jumps(model, clip):
    """(the most a vertex outruns the hips in a key, the largest step a vertex takes and takes straight back)."""
    over, flick, before, step = 0.0, 0.0, None, None
    for key in range(model.model.keys(clip)):
        now = shown(model, clip, key).skinned(model.pose(clip, key))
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


def speed_change(track):
    """The largest change of a point's step from one key to the next."""
    return max(math.dist([2 * b for b in mid], [a + c for a, c in zip(before, after)]) for before, mid, after in zip(track, track[1:], track[2:]))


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


def height_under(p, triangles):
    """The height of the highest triangle straight under or over p (y is up), or None."""
    found = None
    for a, b, c in triangles:
        det = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(det) < 1e-10:
            continue
        u = ((b[2] - c[2]) * (p[0] - c[0]) + (c[0] - b[0]) * (p[2] - c[2])) / det
        v = ((c[2] - a[2]) * (p[0] - c[0]) + (a[0] - c[0]) * (p[2] - c[2])) / det
        if u >= 0 and v >= 0 and u + v <= 1:
            height = u * a[1] + v * b[1] + (1 - u - v) * c[1]
            found = height if found is None else max(found, height)
    return found


def lap_under(model, side, points, own):
    """The faces of one thigh and the hips (and the cloth on them) under or over the points `own`."""
    lap = (f"thigh_{side}", f"calf_{side}", "pelvis")
    low, high = ([pick(points[i][k] for i in own) for k in range(3)] for pick in (min, max))
    return [tri for tri in (tuple(points[i] for i in f) for f in model.faces if any(model.lead[i] in lap for i in f))
            if all(min(p[k] for p in tri) <= high[k] and max(p[k] for p in tri) >= low[k] for k in (0, 2))]


def over_lap(points, which, under):
    """How far each of the points `which` is over what is straight below it, where there is something."""
    found = [points[i][1] - top for i in which for top in [height_under(points[i], under)] if top is not None]
    return [gap for gap in found if gap <= DROOP]


def digit(model, side, name):
    """(all of one finger's points, those of its tip)."""
    own = [i for i, bone in enumerate(model.lead) if bone.startswith(name) and bone.endswith(f"_{side}")]
    knuckle = model.at(f"{name}_01_{side}")
    far = max(math.dist(model.points[i], knuckle) for i in own)
    return own, [i for i in own if math.dist(model.points[i], knuckle) > far - TIP_END]


def resting_palm(model, side, points, key):
    """(metres the lowest point of one palm is over the thigh or lap straight below it, how far along the thigh its middle is) at a key of Sit."""
    own = [i for i, bone in enumerate(model.lead) if bone == f"hand_{side}"]
    gaps = over_lap(points, own, lap_under(model, side, points, own))
    hip, knee = (joint(model, "Sit", key, f"{bone}_{side}") for bone in ("thigh", "calf"))
    along = [k - h for k, h in zip(knee, hip)]
    middle = [sum(points[i][k] for i in own) / len(own) for k in range(3)]
    at = sum((m - h) * a for m, h, a in zip(middle, hip, along)) / sum(a * a for a in along)
    return min(gaps, default=1.0), at


def resting_fingers(model, side, points, parts):
    """(the deepest any point of one hand's fingers is in the lap, the highest a fingertip with something under it is over it) at a key of Sit."""
    low, high = 0.0, 0.0
    for own, tip in parts:
        under = lap_under(model, side, points, own)
        low = min([low, *over_lap(points, own, under)])
        high = max(high, min(over_lap(points, tip, under), default=0.0))
    return low, high


def inside_seen(model, side):
    """How many of a grid of level rays from one side (side: -1 or 1 in x) from the hips to behind the knee meet first the back of a face."""
    points = model.skinned(model.pose("Sit", 0))
    pelvis = joint(model, "Sit", 0, "pelvis")
    arm = ("lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")        # a finger's crumpled joint is not cloth, and a wide sleeve has its lining
    near = [[points[i] for i in f] for f in model.faces
            if not any(model.lead[i].startswith(arm) for i in f) and max(points[i][1] for i in f) > pelvis[1] - .11 and min(points[i][1] for i in f) < pelvis[1] + .12]
    seen = 0
    for up in range(-18, 19):
        for ahead in range(-10, 42):
            y, z = pelvis[1] + up * .006, pelvis[2] + ahead * .006
            first = max((found for found in (_met(t, y, z, side) for t in near) if found), default=None)
            seen += first is not None and not first[1]
    return seen


def _met(triangle, y, z, side):
    """(how near the side, whether its front faces it) of where the level ray along x at (y, z) meets the triangle; None where it does not."""
    a, b, c = triangle
    det = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
    if abs(det) < 1e-12:
        return None
    u = ((y - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (z - a[2])) / det
    v = ((b[1] - a[1]) * (z - a[2]) - (y - a[1]) * (b[2] - a[2])) / det
    if u < 0 or v < 0 or u + v > 1:
        return None
    return side * (a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0])), det * side > 0


def folded_through(points, faces, parts):
    """How many edges of a surface go through a face of the same surface that they do not touch, by more than THROUGH at both ends. parts: the number of
    each point's surface."""
    boxes = [[(min(c), max(c)) for c in zip(*(points[i] for i in face))] for face in faces]
    count = 0
    for a, b in sorted({tuple(sorted(pair)) for f in faces for pair in zip(f, (*f[1:], f[0]))}):
        way = glbrig.sub(points[b], points[a])
        span = [(min(c), max(c)) for c in zip(points[a], points[b])]
        for face, box in zip(faces, boxes):
            if parts[a] != parts[face[0]] or a in face or b in face or any(low > s[1] or high < s[0] for (low, high), s in zip(box, span)):
                continue
            tri = [points[i] for i in face]
            if not 0 < (glbrig.hit(points[a], way, tri) or 0) < 1:
                continue
            across = glbrig.cross(glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0]))
            count += min(abs(glbrig.dot(glbrig.sub(points[i], tri[0]), across)) for i in (a, b)) > THROUGH * math.hypot(*across)
    return count


def hip_folds(model, clip, key, jacket=False):
    """folded_through of the cloth round the hips at a key of a clip, the model as `shown` or `sitting` has it. jacket: only what hangs from the chest."""
    points, hips = model.skinned(model.pose(clip, key)), joint(model, clip, key, "pelvis")
    parts = {i: n for n, found in enumerate(surfaces(model, lambda i: tuple(round(c, 5) for c in model.points[i]))) for i in found}
    if jacket:
        hung = {parts[i] for i, bone in enumerate(model.lead) if bone == "spine_03"}
        parts = {i: n if n in hung else None for i, n in parts.items()}
    faces = [f for f in model.faces if parts[f[0]] is not None and not any(model.lead[i].startswith(NOT_CLOTH) for i in f) and min(math.dist(points[i], hips) for i in f) < HIP]
    return folded_through(points, faces, parts)


def sitting(model):
    """The model as it is seen while sitting: with the shape Sit keys fully on (lap and skirt pressed)."""
    model.mesh_number = 0
    seen = copy.copy(model)
    seen.points = pressed_points(model)
    return seen


class GreysSit(unittest.TestCase):
    FIRST = 0          # every other Grey: test_grey_sit_rest.py takes the rest, and the runner runs the two side by side

    @classmethod
    def setUpClass(cls):
        cls.models = {pid: Skinned(path(pid)) for pid in GREYS[cls.FIRST::2]}
        cls.sat = {pid: sitting(model) for pid, model in cls.models.items()}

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

    def test_the_arms_move_evenly(self):
        for pid, model in self.models.items():
            for clip in MOVES:
                keys = range(model.model.keys(clip))
                posed = [model.skinned(model.pose(clip, k)) for k in keys]
                for side in "lr":
                    tip = digit(model, side, "index")[1][0]
                    tracks = {bone: [joint(model, clip, k, f"{bone}_{side}") for k in keys] for bone in ("lowerarm", "hand")}
                    for name, track in (*tracks.items(), ("fingertip", [points[tip] for points in posed])):
                        with self.subTest(pid, clip=clip, side=side, part=name):
                            self.assertLessEqual(speed_change(track), SPEED)

    def test_sitting_the_hands_lie_on_the_thighs(self):
        for pid, model in self.sat.items():
            for side in "lr":
                parts = [digit(model, side, name) for name in DIGITS]
                for key in range(model.model.keys("Sit")):
                    with self.subTest(pid, side=side, key=key):
                        points = model.skinned(model.pose("Sit", key))
                        gap, at = resting_palm(model, side, points, key)
                        self.assertGreaterEqual(gap, PALM[0])
                        self.assertLessEqual(gap, PALM[1])
                        self.assertGreaterEqual(at, LAP[0])
                        self.assertLessEqual(at, LAP[1])
                        deep, high = resting_fingers(model, side, points, parts)
                        self.assertGreaterEqual(deep, PALM[0])
                        self.assertLessEqual(high, TIP_OVER)

    def test_no_robe_or_tunic_shows_its_inside_sitting(self):
        for pid, model in self.sat.items():
            for side in (-1, 1):
                with self.subTest(pid, side=side):
                    self.assertEqual(inside_seen(model, side), 0)

    def test_loose_cloth_does_not_fold_through_itself_at_the_hips(self):
        for pid in self.sat.keys() & LOOSE.keys():
            with self.subTest(pid):
                self.assertLessEqual(hip_folds(self.sat[pid], "Sit", 0), LOOSE[pid])
        model = self.models.get("GP_Grey_06")
        if model is None:                                                   # in the other half
            return
        for clip in ("Walk", "Run", "Crouch", "CrouchWalk"):
            for key in range(0, model.model.keys(clip), 12):
                with self.subTest("GP_Grey_06", clip=clip, key=key):
                    self.assertEqual(hip_folds(model, clip, key, jacket=True), 0)

    def test_a_fold_through_a_layer_is_seen(self):
        wall = [(0.0, 0.0, 0.0), (.1, 0.0, 0.0), (0.0, .1, 0.0), (.03, .03, -.02), (.03, .03, .02), (.2, .2, .02)]
        faces, one = [(0, 1, 2), (3, 4, 5)], dict.fromkeys(range(6), 0)
        self.assertGreater(folded_through(wall, faces, one), 0)
        self.assertEqual(folded_through([(x, y, z + .03) if i > 2 else (x, y, z) for i, (x, y, z) in enumerate(wall)], faces, one), 0)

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
