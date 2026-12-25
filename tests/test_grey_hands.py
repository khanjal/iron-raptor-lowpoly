"""The light cage hand on the six Greys: it comes out of the arm or cuff with no step and no gap, and never goes through the clothes or the body.

The carry and crouch clips bend the wrist by up to a right angle, and the hand is a rigid shell of its own, so its end behind the wrist cannot stay
behind the arm's end plane. Instead it is closed and stays within the arm's own half thickness of the wrist joint: a ball joint."""

import collections
import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import GREYS, ROOT, Skinned, surfaces  # noqa: E402
from test_people_transitions import pressed_points, pressed_share  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from vr_check import triangle_distance as distance  # noqa: E402

FINGERS = ("thumb", "index", "middle", "ring", "pinky")
KEYS = 5                  # keys sampled in each clip
CLEAR = .012              # past the wrist joint by this: hand and not the wrist, which meets the arm on purpose
SIDES = ("l", "r")


def unit(v):
    size = math.hypot(*v)
    return tuple(c / size for c in v)


def along(model, side, point):
    """How far a point of the rest pose is past the wrist, along the forearm."""
    wrist = model.at(f"hand_{side}")
    return glbrig.dot(glbrig.sub(point, wrist), unit(glbrig.sub(wrist, model.at(f"lowerarm_{side}"))))


def hand_surfaces(model, side):
    """(the hand's own surfaces, the arm and cuff surfaces it may meet), as sets of point numbers."""
    hands, arms = [], []
    for found in surfaces(model, lambda i: i):
        leads = {model.lead[i] for i in found}
        if any(n.startswith(FINGERS) and n.endswith(f"_{side}") for n in leads):
            hands.append(found)
        elif f"lowerarm_{side}" in leads and max(along(model, side, model.points[i]) for i in found) > -.05:
            arms.append(found)
    return hands, arms


def round_point(model, i):
    return tuple(round(c, 5) for c in model.points[i])


def sampled(model):
    for clip in model.model.clips:
        keys = model.model.keys(clip)
        for key in sorted({round(n * (keys - 1) / (KEYS - 1)) for n in range(KEYS)}):
            yield clip, key, model.pose(clip, key)


def near(box, tri):
    return all(min(p[k] for p in tri) <= box[1][k] and max(p[k] for p in tri) >= box[0][k] for k in range(3))


def crossings(edges, faces, points):
    """How many of the edges go through one of the faces."""
    ends = [points[i] for edge in edges for i in edge]
    box = [tuple(pick(p[k] for p in ends) for k in range(3)) for pick in (min, max)]
    close = [tri for tri in (tuple(points[i] for i in face) for face in faces) if near(box, tri)]
    found = 0
    for a, b in edges:
        way = glbrig.sub(points[b], points[a])
        found += any(0 < (glbrig.hit(points[a], way, tri) or 0) < 1 for tri in close)
    return found


def shown(model, clip, key):
    """The model as seen at a key: the pressed shape on as far as the clip has it."""
    model.mesh_number = 0
    share = pressed_share(model.model, 0, clip, key)
    if not share:
        return model
    seen = copy.copy(model)
    seen.points = [tuple(a + (b - a) * share for a, b in zip(p, q)) for p, q in zip(model.points, pressed_points(model))]
    return seen


class GreyHands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {pid: Skinned(ROOT / "site" / "models" / f"{pid}.glb") for pid in GREYS}

    def test_each_side_has_its_slot_and_one_hand(self):
        for pid, model in self.models.items():
            with self.subTest(pid):
                self.assertLessEqual({"HandSlot_L", "HandSlot_R"}, set(model.model.names))
                for side in SIDES:
                    self.assertEqual(len(hand_surfaces(model, side)[0]), 1)

    def test_no_hand_goes_through_cloth_or_body(self):
        for pid, model in self.models.items():
            for side in SIDES:                 # (left out: the whole cuff and the last 64 to 103 mm of the forearm, whose faces end at the wrist)
                hand = hand_surfaces(model, side)[0][0]
                beyond = {i for i in hand if along(model, side, model.points[i]) > CLEAR}
                edges = {tuple(sorted(e)) for f in model.faces if f[0] in hand for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])) if set(e) <= beyond}
                self.assertGreater(len(edges), 100)
                wrist = hand_surfaces(model, side)[1]
                own = {i for arm in wrist for i in arm}
                others = [f for f in model.faces if f[0] not in hand                                   # (their long faces run up to the wrist, which bends into them)
                          and not (f[0] in own and max(along(model, side, model.points[i]) for i in f) > -.02)]
                for clip, key, pose in sampled(model):
                    with self.subTest(f"{pid} {side} {clip} {key}"):
                        self.assertEqual(crossings(edges, others, shown(model, clip, key).skinned(pose)), 0)

    def test_the_hand_is_a_closed_shell(self):
        for pid, model in self.models.items():
            for side in SIDES:
                hand = hand_surfaces(model, side)[0][0]
                edges = collections.Counter(frozenset((round_point(model, f[n]), round_point(model, f[(n + 1) % 3]))) for f in model.faces if f[0] in hand for n in range(3))
                self.assertEqual([e for e, count in edges.items() if count != 2], [], pid)

    def test_the_wrist_stays_shut_in_every_clip(self):
        for pid, model in self.models.items():
            for side in SIDES:
                hands, arms = hand_surfaces(model, side)
                last = max(along(model, side, model.points[i]) for arm in arms for i in arm)                   # the ring the hand comes out of
                ends = [model.points[i] for arm in arms for i in arm if along(model, side, model.points[i]) > last - .001]
                wrist, way = model.at(f"hand_{side}"), unit(glbrig.sub(model.at(f"hand_{side}"), model.at(f"lowerarm_{side}")))
                thick = min(math.hypot(*glbrig.cross(glbrig.sub(p, wrist), way)) for p in ends)
                behind = min(along(model, side, p) for p in ends)                                       # the dome: what lies behind the arm's end
                lining = [i for i in hands[0] if along(model, side, model.points[i]) < behind - .001]
                self.assertGreaterEqual(len(lining), 6, pid)
                bone = model.model.names.index(f"lowerarm_{side}")
                for clip, key, pose in sampled(model):
                    points = model.skinned(pose)
                    joint = glbrig.apply(pose[bone], wrist)
                    with self.subTest(f"{pid} {side} {clip} {key}"):
                        self.assertLess(max(math.dist(points[i], joint) for i in lining), thick + .0005)

    def test_the_first_ring_lies_on_the_arm(self):
        for pid, model in self.models.items():
            for side in SIDES:
                hands, arms = hand_surfaces(model, side)
                ring = [model.points[i] for i in hands[0] if abs(along(model, side, model.points[i])) < .004]
                walls = [tuple(model.points[i] for i in f) for arm in arms for f in model.faces if f[0] in arm]
                on = [p for p in ring if min(distance(p, tri) for tri in walls) < .0006]
                self.assertGreaterEqual(len(on), 8, pid)


if __name__ == "__main__":
    unittest.main()
