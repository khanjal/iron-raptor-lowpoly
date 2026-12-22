"""tools/vr_check.py: each point passes and fails for the reason meant, on a small made-up rig; a few facts of real GLBs."""

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import vr_check as vr  # noqa: E402

SKELETON = [("neck_01", None, (0, 1.45, 0)), ("Head", "neck_01", (0, 1.55, 0)), ("Eye_L", "Head", (0.05, 1.70, 0.1)),
            ("Eye_R", "Head", (-0.05, 1.70, 0.1))]
for side, sign in (("l", 1), ("r", -1)):
    SKELETON += [("clavicle_" + side, None, (sign * 0.05, 1.4, 0)), ("upperarm_" + side, "clavicle_" + side, (sign * 0.2, 1.4, 0)),
                 ("lowerarm_" + side, "upperarm_" + side, (sign * 0.45, 1.4, 0)), ("hand_" + side, "lowerarm_" + side, (sign * 0.72, 1.4, 0))]
    for digit, (xs, y, z) in {"thumb": ((0.77, 0.80, 0.825), 1.39, 0.07), "index": ((0.83, 0.86, 0.885), 1.4, 0.03),
                              "middle": ((0.83, 0.86, 0.885), 1.4, 0.0)}.items():
        above = "hand_" + side
        for n, x in enumerate(xs, 1):
            name = "%s_0%d_%s" % (digit, n, side)
            SKELETON.append((name, above, (sign * x, y, z)))
            above = name
PLACES = {joint: at for joint, _above, at in SKELETON}
END = 0.02                   # a digit's tip lies this far beyond its last joint


class Build:
    """A made-up body: a head, a floor piece, and on each side a sleeve that overlaps a box of a palm with three digits, each a capped tube of its own
    that starts inside the palm. `back`: how far behind its first joint a finger starts; `thick`: half its width."""

    def __init__(self, sleeve_end=0.73, hand_start=0.71, head_reach=0.15, floor=0.0, back=0.015, thick=0.008, capped=True):
        self.points, self.shares, self.faces = [], [], []
        self.triangle("neck_01", (-0.1, floor, -0.1), (0.1, floor, -0.1), (0, floor, 0.1))
        self.triangle("neck_01", (-0.1, 1.45, 0), (0.1, 1.45, 0), (0, 1.5, 0))
        z = 0.1 + head_reach
        self.triangle("Head", (-0.1, 1.55, z), (0.1, 1.55, z), (0, 1.85, z))
        for side, sign in (("l", 1), ("r", -1)):
            self.triangle("lowerarm_" + side, (sign * 0.5, 1.44, 0), (sign * sleeve_end, 1.44, 0), (sign * 0.5, 1.36, 0))
            self.palm = len(self.points)
            self.loft([self.ring(sign * x, 1.4, 0.0175, 0.025, 0.0625) for x in (hand_start, 0.84)], [("hand_" + side, 1.0)] * 2, True)
            for digit in ("thumb", "index", "middle"):
                names = ["%s_0%d_%s" % (digit, n, side) for n in (1, 2, 3)]
                (x1, y, z), x2, x3 = PLACES[names[0]], PLACES[names[1]][0], PLACES[names[2]][0]
                behind = back if digit != "thumb" else 0.015
                xs = (x1 - sign * behind, x2, x3, x3 + sign * END)
                skins = [(names[0], 1.0), (names[0], names[1]), (names[1], names[2]), (names[2], 1.0)]
                self.loft([self.ring(x, y, z, thick, thick) for x in xs], skins, capped)

    @staticmethod
    def ring(x, y, z, half_y, half_z):
        return [(x, y + half_y, z - half_z), (x, y + half_y, z + half_z), (x, y - half_y, z + half_z), (x, y - half_y, z - half_z)]

    def loft(self, rings, skins, capped):
        """A square tube; a skin is (joint, 1.0) or two joints that share a ring half and half."""
        first = len(self.points)
        for ring, (a, b) in zip(rings, skins):
            self.points += ring
            self.shares += [((a, 1.0),) if b == 1.0 else ((a, 0.5), (b, 0.5))] * 4
        quads = [(first + 4 * r + k, first + 4 * r + (k + 1) % 4, first + 4 * r + 4 + (k + 1) % 4, first + 4 * r + 4 + k)
                 for r in range(len(rings) - 1) for k in range(4)]
        if capped:
            last = first + 4 * (len(rings) - 1)
            quads += [tuple(range(first, first + 4)), tuple(range(last, last + 4))]
        for a, b, c, d in quads:
            self.faces += [(a, b, c), (a, c, d)]

    def triangle(self, joint, *corners):
        first = len(self.points)
        self.points += corners
        self.shares += [((joint, 1.0),)] * 3
        self.faces.append((first, first + 1, first + 2))

    def rig(self, drop=(), add=(), **changes):
        parent = {j: p for j, p, _a in SKELETON if j not in drop}
        at = {j: a for j, _p, a in SKELETON if j not in drop}
        for joint, above, place in add:
            parent[joint], at[joint] = above, place
        rig = vr.Rig(parent, at, self.points, self.shares, self.faces)
        for name, value in changes.items():
            setattr(rig, name, value)
        return rig


def slots(parent="hand_"):
    return [("HandSlot_%s" % s, parent + s.lower(), (sign * 0.76, 1.37, 0)) for s, sign in (("L", 1), ("R", -1))]


def closed_fist(rig, thumb_drop=0.0, loop=False):
    """`rig` with a Fist pose that lays the fingertips under the palm and the thumb along under the index finger. `loop`: only the thumb's
    tip comes to the finger, and the segment before it hangs below."""
    thumb = (-0.065, -0.043 - thumb_drop, -0.04)
    below = (0, -0.05, 0) if loop else thumb
    moves = {"thumb_01": below, "thumb_02": below, "thumb_03": thumb}
    moves.update({"%s_0%d" % (d, n): (-0.125, -0.035, 0) for d in ("index", "middle") for n in (1, 2, 3)})
    rig.fist = {"%s_%s" % (d, side): [[1, 0, 0, sign * x], [0, 1, 0, y], [0, 0, 1, z]]
                for side, sign in (("l", 1), ("r", -1)) for d, (x, y, z) in moves.items()}
    return rig


def wrist_rig(weights, sides):
    """A tube along +x from the elbow to past the wrist; `weights` gives the hand's share of each ring."""
    points, shares, faces = [], [], []
    for r, weight in enumerate(weights):
        for k in range(sides):
            a = math.tau * k / sides
            points.append((0.5 + 0.03 * r, 1.4 + 0.04 * math.cos(a), 0.04 * math.sin(a)))
            shares.append(tuple((j, w) for j, w in (("lowerarm_l", 1 - weight), ("hand_l", weight)) if w > 0))
    for r in range(len(weights) - 1):
        for k in range(sides):
            a, b = sides * r + k, sides * r + (k + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    base = Build().rig()
    return vr.Rig(base.parent, base.at, points + [(0, 0, 0)], shares + [(("neck_01", 1.0),)], faces)


class Points(unittest.TestCase):
    def setUp(self):
        self.good = closed_fist(Build().rig(add=slots()))

    def test_a_good_body_is_ready(self):
        out = vr.measure([self.good])
        self.assertEqual(("body", []), (out["level"], out["missing"]), out["points"])
        self.assertTrue(out["points"]["rest_pose"]["pass"])

    def test_neck_must_be_above_the_head_and_hold_skin(self):
        self.assertFalse(vr.neck(Build().rig(drop=("neck_01",)))["pass"])
        self.good.parent["Head"] = None
        self.assertIn("above", vr.neck(self.good)["note"])

    def test_eye_point_is_the_middle_ahead_of_and_level_with_the_head(self):
        found = vr.eyes(self.good)
        self.assertEqual([0.0, 1.7, 0.1], found["point"])
        self.assertEqual([0.0, 0.15, 0.1], found["offset"])
        for place, word in (((0.0, 1.7, -0.1), "ahead"), ((0.0, 2.5, 0.1), "height")):
            self.good.at["Eye_L"] = self.good.at["Eye_R"] = place
            self.assertIn(word, vr.eyes(self.good)["note"])

    def test_hidden_head_must_leave_nothing_in_front_of_the_eyes(self):
        self.assertEqual("by joint", vr.head_hides(self.good)["how"])
        near = Build(head_reach=0.2)                                     # a collar of the body 5 cm before the eyes
        near.triangle("neck_01", (-0.1, 1.6, 0.15), (0.1, 1.6, 0.15), (0, 1.8, 0.15))
        found = vr.head_hides(near.rig())
        self.assertFalse(found["pass"])
        self.assertAlmostEqual(0.05, found["clearance"], 3)

    def test_head_that_is_a_part_of_its_own_and_arms_below_the_head(self):
        head = vr.head_points(self.good)
        self.assertEqual("own part", vr.head_hides(Build().rig(groups=[head]))["how"])
        self.good.parent["upperarm_l"] = "Head"
        self.assertFalse(vr.head_hides(self.good)["pass"])

    def test_arms_need_the_chain_but_not_a_shoulder(self):
        found = vr.arms(Build().rig(drop=("clavicle_l",)))
        self.assertTrue(found["pass"])
        self.assertIn("no shoulder L", found["note"])
        self.assertEqual(["hand L"], vr.arms(Build().rig(drop=("hand_l",)))["missing"])
        self.good.parent["lowerarm_l"] = None
        self.assertFalse(vr.arms(self.good)["pass"])

    def test_a_front_limb_that_walks_is_no_arm(self):
        walking = Build()
        walking.triangle("hand_l", (0.7, 0.05, 0), (0.72, 0.05, 0), (0.7, 0.07, 0))
        found = vr.arms(walking.rig())
        self.assertFalse(found["pass"])
        self.assertIn("front limb L walks", found["note"])

    def test_wrist_twist_of_one_blended_ring_collapses_and_a_gradual_one_does_not(self):
        one_ring = vr.wrist_side(wrist_rig((0, 0, 0.5, 1, 1), 8), "L")
        gradual = vr.wrist_side(wrist_rig((0, 0.25, 0.5, 0.75, 1), 32), "L")
        self.assertFalse(one_ring[0], one_ring)
        self.assertTrue(gradual[0], gradual)

    def test_separate_shells_turn_inside_the_cuff_only_if_the_hand_reaches_in(self):
        self.assertEqual("L cuff 20mm, R cuff 20mm; no forearm twist joint", vr.wrist_twist(self.good)["note"])
        self.assertFalse(vr.wrist_twist(Build(sleeve_end=0.7).rig())["pass"])
        self.assertFalse(vr.wrist_twist(Build().rig(drop=("hand_l", "hand_r")))["pass"])

    def test_fingers_need_a_thumb_and_two_with_two_moving_joints(self):
        found = vr.fingers(self.good)
        self.assertEqual(([3, 3], True), (found["digits"], found["pinch"]))
        self.assertFalse(vr.fingers(Build().rig(drop=("thumb_01_l", "thumb_02_l", "thumb_03_l")))["pass"])
        self.assertFalse(vr.fingers(Build().rig(drop=("index_02_r", "index_03_r")))["pass"])

    def test_finger_roots_that_stay_in_the_palm(self):
        found = vr.finger_roots(self.good)
        self.assertTrue(found["pass"], found["note"])

    def test_finger_roots_that_stand_out(self):
        for flaw in ({"back": 0.045}, {"thick": 0.03}):                      # a spike behind the knuckle when bent; a step at rest
            found = vr.finger_roots(Build(**flaw).rig())
            self.assertFalse(found["pass"], (flaw, found["note"]))
            self.assertGreater(found["out_mm"], 3)
        self.assertTrue(vr.finger_roots(Build(back=0.045, capped=False).rig())["open"])

    def test_fingers_that_grow_out_of_the_palm_cannot_stand_out(self):
        body = Build(back=0.045)
        for side in ("l", "r"):                                            # a face from the hand's palm to each of its digits
            palm = next(i for i, s in enumerate(body.shares) if s == (("hand_" + side, 1.0),) and abs(body.points[i][0]) == 0.84)
            for digit in ("thumb", "index", "middle"):
                tip = next(i for i, s in enumerate(body.shares) if s == (("%s_03_%s" % (digit, side), 1.0),))
                body.faces.append((palm, tip, tip + 1))
        found = vr.finger_roots(body.rig())
        self.assertTrue(found["pass"], found["note"])

    def test_the_fist_closes(self):
        found = vr.fist(self.good)
        self.assertTrue(found["pass"], found["note"])

    def test_a_fist_that_is_missing_open_or_with_a_hanging_thumb(self):
        self.assertEqual("no Fist clip", vr.fist(Build().rig())["note"])
        still = Build().rig()
        still.fist = {}
        self.assertIn("tips", vr.fist(still)["faults"])
        self.assertEqual(["thumb"], vr.fist(closed_fist(Build().rig(), thumb_drop=0.03))["faults"])

    def test_a_thumb_that_loops_under_the_fingers_is_no_fist(self):
        found = vr.fist(closed_fist(Build().rig(), loop=True))
        self.assertEqual(["thumb"], found["faults"], found["note"])
        self.assertGreater(found["lie_mm"], vr.THUMB_LIE * 1000)
        # the first-person Grey's looped thumb, as recorded: 6.9 mm from the fingers at hand size 0.763
        self.assertGreater(0.0069, vr.THUMB_LIE * 0.763)

    def test_a_pair_of_hands_without_a_body_does_not_walk(self):
        hands = Build()
        body = [f for f in hands.faces if all(hands.shares[i][0][0] in ("neck_01", "Head") for i in f)]
        keep = sorted({i for f in hands.faces if f not in body for i in f})
        place = {old: new for new, old in enumerate(keep)}
        rig = hands.rig()
        pair = vr.Rig(rig.parent, rig.at, [hands.points[i] for i in keep], [hands.shares[i] for i in keep],
                      [tuple(place[i] for i in f) for f in hands.faces if f not in body])
        self.assertFalse(vr.walks(pair, "hand_l"))
        self.assertTrue(vr.arms(pair)["pass"], vr.arms(pair)["note"])

    def test_without_a_fist_clip_there_is_no_level(self):
        out = vr.measure([Build().rig(add=slots())])
        self.assertEqual((None, ["fist"]), (out["level"], out["missing"]))

    def test_grip_slots_hang_from_the_hands(self):
        self.assertTrue(vr.grip(self.good)["pass"])
        self.assertFalse(vr.grip(Build().rig())["pass"])
        self.assertIn("not under", vr.grip(Build().rig(add=slots("lowerarm_")))["note"])

    def test_floor_height_origin_and_scale(self):
        self.assertTrue(vr.floor_scale(self.good)["pass"])
        feet = [("foot_l", None, (0.1, 0.1, 0))]
        self.assertIn("lowest", vr.floor_scale(Build(floor=0.1).rig(add=feet))["note"])
        scaled = vr.floor_scale(Build().rig(scales=[[0.69] * 3]))
        self.assertEqual((True, 0.69), (scaled["pass"], scaled["scale"]))
        self.assertIn("give it the inverse", scaled["note"])
        self.assertFalse(vr.floor_scale(Build().rig(scales=[[0.69, 0.8, 0.69]]))["pass"])
        moved = [(x + 1, y, z) for x, y, z in self.good.points]
        self.assertIn("origin", vr.floor_scale(Build().rig(points=moved, add=feet))["note"])
        tall = [(x, y * 2, z) for x, y, z in self.good.points]
        self.assertIn("height", vr.floor_scale(Build().rig(points=tall))["note"])

    def test_a_body_without_feet_may_float_and_is_centered_on_its_head(self):
        def floating(height):
            body = Build(floor=height)                      # lift everything that was at the floor
            return body.rig()

        found = vr.floor_scale(floating(0.25))
        self.assertTrue(found["pass"], found["note"])
        self.assertIn("floats 0.25 m", found["note"])
        self.assertFalse(vr.floor_scale(floating(0.35))["pass"])
        off = floating(0.25)
        off.at["Head"] = (0.0, 1.55, 0.2)
        self.assertIn("origin not under the Head", vr.floor_scale(off)["note"])

    def test_rest_pose_is_advice(self):
        self.good.at["hand_l"] = (0.3, 0.9, 0)
        found = vr.rest_pose(self.good)
        self.assertEqual((False, True), (found["pass"], found["advice"]))


class Levels(unittest.TestCase):
    def test_levels(self):
        def points(*failed):
            return {name: {"pass": name not in failed} for name in vr.POINTS}

        self.assertEqual(("body", []), vr.level(points("rest_pose")))
        self.assertEqual(("no-fingers", ["fingers"]), vr.level(points("fingers")))
        self.assertEqual(("no-fingers", ["fingers", "finger_roots", "fist"]), vr.level(points("fingers", "finger_roots", "fist")))
        self.assertEqual((None, ["fist"]), vr.level(points("fist")))
        self.assertEqual((None, ["fingers", "grip"]), vr.level(points("fingers", "grip")))


class RealModels(unittest.TestCase):
    @staticmethod
    def bodies(name):
        return vr.load(ROOT / "site" / "models" / (name + ".glb"))

    def test_the_farmer_has_five_digits_and_the_grey_four(self):
        for name, count in (("GP_Farmer_01", 5), ("GP_Grey_01", 4)):
            for rig in self.bodies(name):
                self.assertEqual([count, count], vr.fingers(rig)["digits"], name)

    def test_the_phase_entity_has_no_arms(self):
        self.assertFalse(vr.arms(self.bodies("GA_PhaseEntity_01")[0])["pass"])


if __name__ == "__main__":
    unittest.main()
