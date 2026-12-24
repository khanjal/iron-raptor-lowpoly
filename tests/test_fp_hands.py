"""The hands' data and joint names (art/scripts/fp_hands_looks.py), the hand drawn from them (cage_hands.py, no Blender) and the built pair's
markers. How the skin looks is checked by looking."""

import dataclasses
import json
import math
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import cage_hands                   # noqa: E402  (the path comes first)
import fp_hands_looks as looks      # noqa: E402
import skin_measure                 # noqa: E402
import vr_check                     # noqa: E402
from tests import glbrig            # noqa: E402

SKELETON = json.loads((ROOT / "art" / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))["bones"]


def mirror(point):
    return -point[0], point[1], point[2]


class JointNames(unittest.TestCase):
    def test_the_bodies_names_in_their_order_with_the_slots_last(self):
        names = looks.joint_names()
        ours = [b["name"] for b in SKELETON if b["name"] in names]
        self.assertEqual(names[:-2], ours)
        self.assertEqual(names[-2:], ["HandSlot_L", "HandSlot_R"])
        self.assertEqual(len(names), len(set(names)))


class Data(unittest.TestCase):
    def test_every_race_names_palette_colours_and_covers_its_fingers(self):
        common = (ROOT / "art" / "scripts" / "common.py").read_text(encoding="utf-8")
        for race, look in looks.LOOKS.items():
            with self.subTest(race):
                for colour in look["colors"].values():
                    self.assertIn(f'("{colour}",', common)


def joints_of(fingers):
    """The skeleton's left joints at full size, as cage_hands.hand() takes them (the skeleton is z up, x out along the arm)."""
    named = {b["name"]: tuple(b["head"]) for b in SKELETON}
    wanted = ["lowerarm_l", "hand_l"] + [f"{d}_{n}_l" for d in (*fingers, "thumb") for n in ("01", "02", "03", "04_leaf")]
    return {n: named[n] for n in wanted}


class Hands(unittest.TestCase):
    GREY = looks.LOOKS["grey"]

    def make(self, detail, **changes):
        look = dict(self.GREY, size=1.45, **changes)
        return cage_hands.hand(joints_of(look["fingers"]), look, detail)

    def check_weights(self, skin):
        names = set(looks.joint_names())
        for weight in skin.weights:
            self.assertLessEqual(set(weight), names)
            self.assertAlmostEqual(sum(weight.values()), 1.0, places=6)

    def test_the_arm_and_hand_close_in_both_details_and_point_out(self):
        for detail in ("full", "light"):
            with self.subTest(detail):
                skin = self.make(detail)
                self.assertEqual(cage_hands.open_edges(skin), [])
                self.assertGreater(cage_hands.volume(skin), 0)
                self.assertEqual(set(skin.flat), {"forearm", "hand"})
                self.check_weights(skin)

    def test_the_bodies_hand_is_open_in_one_ring_at_the_wrist(self):
        skin = self.make("light", arm=False)
        self.assertTrue(300 <= len(skin.faces) <= 350, len(skin.faces))
        rim = {frozenset(pair) for pair in zip(skin.wrist, skin.wrist[1:] + skin.wrist[:1])}
        self.assertEqual(set(cage_hands.open_edges(skin)), rim)
        self.check_weights(skin)

    def test_a_fitted_wrist_reaches_into_the_arm_and_turns_with_the_hand(self):
        skin = self.make("light", arm=False, wrist=(10, 9))
        self.assertTrue(300 <= len(skin.faces) <= 350, len(skin.faces))
        rim = {frozenset(pair) for pair in zip(skin.wrist, skin.wrist[1:] + skin.wrist[:1])}
        self.assertEqual(set(cage_hands.open_edges(skin)), rim)
        joint = joints_of(self.GREY["fingers"])["hand_l"]
        self.assertTrue(all(skin.verts[i][0] < joint[0] - .015 for i in skin.wrist))
        self.assertTrue(all("lowerarm_l" not in weight for weight in skin.weights))
        for axis, half in ((1, .010), (2, .009)):
            values = [skin.verts[i][axis] for i in skin.wrist]
            self.assertAlmostEqual((max(values) - min(values)) / 2, half * .65 * 1.45, places=6)
        self.check_weights(skin)

    def test_light_holds_the_volume_of_full(self):
        light, full = (cage_hands.volume(self.make(d, arm=False)) for d in ("light", "full"))
        self.assertAlmostEqual(light / full, 1.0, delta=.02)

    def test_other_counts_of_fingers(self):
        for fingers in (("index", "middle", "ring", "pinky"), ("index", "ring")):
            with self.subTest(fingers):
                skin = self.make("light", fingers=fingers, arm=False)
                self.assertEqual(len(cage_hands.open_edges(skin)), 2 * (len(fingers) + 1))
                self.assertTrue(all(any(f"{d}_03_l" in w for w in skin.weights) for d in fingers))

    def test_the_right_hand_mirrors_the_left(self):
        left = self.make("light", arm=False)
        right = cage_hands.mirrored(left)
        self.assertEqual([(-x, y, z) for x, y, z in left.verts], right.verts)
        self.assertGreater(cage_hands.volume(right), 0)
        self.assertTrue(all(name.endswith("_r") for weight in right.weights for name in weight))


GLB = ROOT / "site" / "models" / "FP_Grey_01.glb"
PAIRS = [ROOT / "site" / "models" / f"FP_Grey_0{n}.glb" for n in range(1, 7)]
POSES = ROOT / "art" / "data" / "fp_hand_poses.json"
CREASE = .25    # the least area share of a finger's triangle in the Fist: it is shut inside a fully closed crease, where none sees it
ONE_HANDED = ("HoldRim", "HoldUnder", "Tap", "Raise", "Lower")      # the slate is in one hand: every other clip does the same with both
OUT_AXIS = (0.0, 1.0, 0.0)       # where Blender's local +Z lands in a glTF node (Y up)
TIP_AXIS = (0.0, 0.0, -1.0)      # and its local +Y, toward the fingertips


def read_glb(path):
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + length]), data[28 + length:]


def rotate(q, v):
    x, y, z, w = q
    t = (2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0]))
    return (v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0])


def placed(nodes, parents, i, v, axis=OUT_AXIS):
    """A node's own point v and direction axis, carried up the chain to the file's space."""
    point, turn = v, axis
    while i is not None:
        node = nodes[i]
        r = node.get("rotation", (0, 0, 0, 1))
        point = tuple(a + b for a, b in zip(rotate(r, point), node.get("translation", (0, 0, 0))))
        turn = rotate(r, turn)
        i = parents.get(i)
    return point, turn


def triangles_of(gltf, blob):
    def read(index, form, width):
        accessor = gltf["accessors"][index]
        view = gltf["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        size = struct.calcsize(form)
        stride = view.get("byteStride", size * width)
        return [struct.unpack_from("<" + form[-1] * width, blob, start + n * stride) for n in range(accessor["count"])]

    for mesh in gltf["meshes"]:
        for part in mesh["primitives"]:
            points = read(part["attributes"]["POSITION"], "f", 3)
            kind = {5121: "B", 5123: "H", 5125: "I"}[gltf["accessors"][part["indices"]]["componentType"]]
            order = [n[0] for n in read(part["indices"], kind, 1)]
            for k in range(0, len(order), 3):
                yield [points[n] for n in order[k:k + 3]]


def area_normal(triangle):
    """A triangle's normal, twice its area long."""
    a, b, c = triangle
    u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def pad_normal(triangles, at, out):
    """The area-weighted normal of the triangles within 8 mm of a point that face its axis's side."""
    normals = [area_normal(tri) for tri in triangles if math.dist([sum(c) / 3 for c in zip(*tri)], at) < .008]
    return [sum(c) for c in zip(*(n for n in normals if sum(p * q for p, q in zip(n, out)) > 0))]

class HeldBall(unittest.TestCase):
    def test_the_hold_wraps_the_ball_with_every_pad_on_it(self):
        model, rig = glbrig.Model(GLB), vr_check.load(GLB)[0]
        matrices = dict(zip(model.names, model.pose("Hold", 0)))
        moved = vr_check.posed(rig, matrices)
        joints = vr_check.joint_positions(model)
        offset = json.loads(POSES.read_text(encoding="utf-8"))["ball"]["ball_at"]
        radius = looks.LOOKS["grey"]["ball"]
        lead = [max(shares, key=lambda s: s[1])[0] for shares in rig.shares]
        x, y, z = joints["hand_l"]                                      # the ball is the left hand's; the right mirrors it
        at = (x + offset[0], y + offset[2], z - offset[1])              # Blender's offset in a glTF file's axes
        at = tuple(sum(row[k] * at[k] for k in range(3)) + row[3] for row in matrices["hand_l"])
        gaps = [math.dist(p, at) - radius for p in moved]
        for digit in ("index", "middle", "ring", "thumb"):
            pad = min(g for g, bone in zip(gaps, lead) if bone in (f"{digit}_03_l", f"{digit}_04_leaf_l"))
            self.assertTrue(-.001 <= pad <= .001, f"{digit} pad {pad * 1000:.2f} mm")
        self.assertGreaterEqual(min(g for g, p in zip(gaps, moved) if p[0] > 0), -.001, "sunk in the ball")
        for digit in ("index", "middle", "ring"):
            first, second, third = (matrices[f"{digit}_0{n}_l"] for n in (1, 2, 3))
            with self.subTest(digit):
                self.assertTrue(24 <= turned(first, second) <= 46, "middle joint")
                self.assertTrue(9 <= turned(second, third) <= 26, "end joint")


def turned(one, other):
    """Degrees a joint is turned against the joint before it, from their skinning matrices."""
    trace = sum(one[i][j] * other[i][j] for i in range(3) for j in range(3))
    return math.degrees(math.acos(max(-1.0, min(1.0, (trace - 1) / 2))))


class Markers(unittest.TestCase):
    def test_the_six_nodes_hang_from_their_joints_with_z_out_of_the_surface(self):
        for path in PAIRS:
            with self.subTest(path.stem):
                self.check_nodes(path)

    def check_nodes(self, path):
        gltf, blob = read_glb(path)
        nodes = gltf["nodes"]
        parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", ())}
        named = {node.get("name"): i for i, node in enumerate(nodes)}
        joints = set(gltf["skins"][0]["joints"])
        self.assertEqual([nodes[j]["name"] for j in gltf["skins"][0]["joints"]], looks.joint_names())     # the slots last, as the bodies have them
        triangles = list(triangles_of(gltf, blob))
        for name, joint in looks.MARKERS:
            with self.subTest(name):
                i = named[name]
                self.assertNotIn(i, joints)
                self.assertEqual(joint, nodes[parents[i]]["name"])
                at, out = placed(nodes, parents, i, (0.0, 0.0, 0.0))
                nearest = min(triangles, key=lambda tri: vr_check.triangle_distance(at, tri))
                self.assertLessEqual(vr_check.triangle_distance(at, nearest), .001 + 1e-6)      # on the skin, within 1 mm
                if name.startswith("Tip_"):                # a fingertip's axis is its end's own, not one triangle's
                    normal = pad_normal(triangles, at, out)
                else:
                    normal = area_normal(nearest)
                cosine = sum(p * q for p, q in zip(normal, out)) / math.hypot(*normal)
                self.assertGreater(cosine, math.cos(math.radians(5)))
                _at, ahead = placed(nodes, parents, i, (0.0, 0.0, 0.0), TIP_AXIS)
                self.assertGreater(ahead[0], .9)        # the left arm runs along +x

    def test_the_markers_lie_along_the_arm_in_order(self):
        for path in PAIRS:
            with self.subTest(path.stem):
                self.check_order(path)

    def check_order(self, path):
        gltf, _blob = read_glb(path)
        nodes = gltf["nodes"]
        parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", ())}
        named = {node.get("name"): i for i, node in enumerate(nodes)}
        along = [placed(nodes, parents, named[name], (0.0, 0.0, 0.0))[0][0] for name, _joint in looks.MARKERS[:4]]
        tips = [placed(nodes, parents, named[name], (0.0, 0.0, 0.0))[0][0] for name, _joint in looks.MARKERS[4:]]
        self.assertEqual(sorted(along), along)          # elbow to hand, out along +x
        self.assertGreater(min(tips), along[-1])


def shape_key(matrices, side):
    """One side's joints as its hand sees them: poses that differ only in where the whole arm is have one shape, and nothing that is measured
    (crossing, fold, area) sees the difference."""
    hand = matrices[f"hand_{side}"]
    turn = [[hand[j][i] for j in range(3)] for i in range(3)]
    back = [turn[i] + [-sum(turn[i][j] * hand[j][3] for j in range(3))] for i in range(3)]
    return side, tuple(round(v, 5) + 0.0 for name, matrix in sorted(matrices.items()) if name.endswith(f"_{side}") for row in glbrig.times(back, matrix) for v in row)


class Skin:
    """One hand of the built pair, ready to be measured in any pose; a shape already measured is not measured again."""

    def __init__(self, rig, side):
        self.rig, self.side = rig, side
        self.kept, faces = skin_measure.weld(rig.points, rig.faces)
        rest = [rig.points[i] for i in self.kept]
        self.shape = skin_measure.Shape(rest, [f for f in faces if rest[f[0]][0] * (1 if side == "l" else -1) > 0])
        fingers = [max(shares, key=lambda s: s[1])[0].startswith(("index", "middle", "ring")) for shares in rig.shares]
        self.inner = [n for n, face in enumerate(self.shape.faces) if any(fingers[self.kept[i]] for i in face)]
        self.outer = sorted(set(range(len(self.shape.faces))) - set(self.inner))
        self.seen = {}

    def joints(self):
        """The joints that move this side's skin."""
        return {joint for face in self.shape.faces for i in face for joint, _share in self.rig.shares[self.kept[i]]}

    def measure(self, matrices):
        """(crossing pairs, largest fold, smallest area share on the fingers, smallest elsewhere)."""
        key = shape_key(matrices, self.side)
        if key not in self.seen:
            moved = vr_check.posed(self.rig, matrices)
            points = [moved[i] for i in self.kept]
            pairs, fold, _share = self.shape.measure(points)
            self.seen[key] = pairs, fold, min(self.shape.shares(points, self.inner)), min(self.shape.shares(points, self.outer))
        return self.seen[key]


class Clips(unittest.TestCase):
    def test_raise_ends_and_lower_starts_on_the_rim_hold(self):
        model = glbrig.Model(GLB)
        held = model.pose("HoldRim", 0)
        for clip, key in (("Raise", model.keys("Raise") - 1), ("Lower", 0)):
            with self.subTest(clip):
                for joint, one, other in zip(model.names, model.pose(clip, key), held):
                    gap = max(abs(p - q) for row, same in zip(one, other) for p, q in zip(row, same))
                    self.assertLess(gap, 1e-4, joint)

    def test_no_clip_folds_a_hand_through_or_back_on_itself(self):
        model, rig = glbrig.Model(GLB), vr_check.load(GLB)[0]
        for side in ("l", "r"):
            skin = Skin(rig, side)
            self.assertEqual({joint for joint in skin.joints() if not joint.endswith("_" + side)}, set())     # or shape_key would miss a mover
            for clip in model.clips:
                for step in range(2 * model.keys(clip) - 1):        # every key and halfway between
                    pairs, fold, creased, share = skin.measure(dict(zip(model.names, model.pose(clip, step / 2))))
                    with self.subTest(clip=clip, side=side, key=step / 2):
                        self.assertEqual(pairs, 0, "crossing triangles")
                        self.assertLessEqual(fold, skin_measure.FOLD)
                        self.assertGreaterEqual(share, skin_measure.AREA)
                        self.assertGreaterEqual(creased, CREASE if clip == "Fist" else skin_measure.AREA)

    def test_a_finger_folded_back_is_caught(self):
        model, rig = glbrig.Model(GLB), vr_check.load(GLB)[0]
        matrices = dict(zip(model.names, model.pose("Open", 0)))
        skin = Skin(rig, "l")
        pairs, fold, _creased, _share = skin.measure(matrices)
        self.assertEqual(pairs, 0)
        self.assertLessEqual(fold, skin_measure.FOLD)
        bend = vr_check.turn_matrix(rig.at["index_02_l"], (0.0, 1.0, 0.0), math.radians(150))        # curled right back, into the palm
        for number in ("02", "03", "04_leaf"):
            matrices[f"index_{number}_l"] = glbrig.times(matrices[f"index_{number}_l"], bend)
        pairs, fold, _creased, _share = skin.measure(matrices)
        self.assertGreater(pairs, 0)
        self.assertGreater(fold, skin_measure.FOLD)

    def test_the_right_hand_is_the_left_mirrored(self):
        model, rig = glbrig.Model(GLB), vr_check.load(GLB)[0]
        left = [i for i, p in enumerate(rig.points) if p[0] > 0]
        right = [i for i, p in enumerate(rig.points) if p[0] < 0]
        self.assertEqual(len(left), len(right))
        pair = {i: min(right, key=lambda j: math.dist(rig.points[j], mirror(rig.points[i]))) for i in left}
        self.assertEqual(len(set(pair.values())), len(right))
        poses = [("rest", None, 0)] + [(c, c, k) for c in model.clips if c not in ONE_HANDED for k in range(model.keys(c))]
        for name, clip, key in poses:
            points = rig.points if clip is None else vr_check.posed(rig, dict(zip(model.names, model.pose(clip, key))))
            with self.subTest(clip=name, key=key):
                self.assertLess(max(math.dist(points[j], mirror(points[i])) for i, j in pair.items()), 1e-5)

    def test_no_finger_hooks_its_end_joint_but_in_the_fist(self):
        model = glbrig.Model(GLB)
        for clip in model.clips:
            if clip == "Fist":
                continue
            for key in range(model.keys(clip)):
                matrices = dict(zip(model.names, model.pose(clip, key)))
                for side in ("l", "r"):
                    for digit in ("index", "middle", "ring"):
                        first, second, third = (matrices[f"{digit}_0{n}_{side}"] for n in (1, 2, 3))
                        with self.subTest(clip=clip, digit=digit, side=side, key=key):
                            self.assertLessEqual(turned(second, third), turned(first, second) * 2 / 3 + 2)


# rest x, from the wrist, past which the skin is not under the sleeve's mouth
COVERED = {"FP_Grey_03": -.040, "FP_Grey_04": -.064, "FP_Grey_05": -.040, "FP_Grey_06": -.100}
TWO_HANDED = ("HoldRim", "HoldUnder", "HoldSlate", "Tap", "Raise", "Lower")


def parts_of(rig):
    """The mesh's closed pieces as face lists, the largest first: the two hands, then any sleeves."""
    top = list(range(len(rig.points)))

    def find(i):
        while top[i] != i:
            top[i] = top[top[i]]
            i = top[i]
        return i

    for face in rig.faces:
        for i in face[1:]:
            top[find(i)] = find(face[0])
    pieces = {}
    for face in rig.faces:
        pieces.setdefault(find(face[0]), []).append(face)
    return sorted(pieces.values(), key=len, reverse=True)


def middle(points):
    return tuple(sum(c) / len(points) for c in zip(*points))


class Family(unittest.TestCase):
    """The pairs of the other five Greys: the plain Grey's hands and movements, their own colors and sleeves."""

    @classmethod
    def setUpClass(cls):
        cls.manifest = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]}

    def test_each_body_and_its_hands_name_each_other_and_show_the_same_presets(self):
        for n in range(1, 7):
            body, hands = self.manifest[f"GP_Grey_0{n}"], self.manifest[f"FP_Grey_0{n}"]
            with self.subTest(n):
                self.assertEqual((body["hands"], hands["body"]), (hands["id"], body["id"]))
                self.assertEqual(sorted(hands["variants"]), [f"FP_Grey_0{k}" for k in range(1, 7) if k != n])
                swatches = {p["swatch"]: p["part"] for p in body.get("paintable", [])}
                for part in hands["paintable"]:
                    self.assertEqual(swatches.get(part["swatch"]), part["part"])
                theirs = {p["name"]: p["swap"] for p in body.get("paints", [])}
                ours = {p["name"]: p["swap"] for p in hands.get("paints", [])}
                self.assertEqual(list(ours), list(theirs))
                for name, swap in ours.items():
                    self.assertLessEqual(swap.items(), theirs[name].items(), name)

    def test_joints_clips_and_poses_are_the_plain_pairs(self):
        plain = glbrig.Model(GLB)
        for path in PAIRS[1:]:
            model = glbrig.Model(path)
            with self.subTest(path.stem):
                self.assertEqual((model.names, list(model.clips)), (plain.names, list(plain.clips)))
                for clip in [None, *plain.clips]:
                    for key in range(plain.keys(clip) if clip else 1):
                        for one, other in zip(model.pose(clip, key), plain.pose(clip, key)):
                            self.assertLess(max(abs(p - q) for a, b in zip(one, other) for p, q in zip(a, b)), 1e-5, (clip, key))

    def test_the_skin_is_the_plain_pairs_and_the_sleeves_keep_to_the_budget(self):
        def shape(rig, piece):
            return sorted(sorted(tuple(round(c, 5) for c in rig.points[i]) for i in face) for face in piece)

        plain = vr_check.load(GLB)[0]
        hands = sorted(shape(plain, piece) for piece in parts_of(plain))
        for path in PAIRS[1:]:
            rig = vr_check.load(path)[0]
            pieces = parts_of(rig)
            with self.subTest(path.stem):
                self.assertEqual(sorted(shape(rig, piece) for piece in pieces[:2]), hands)
                self.assertEqual(len(pieces), 4 if path.stem in COVERED else 2)
                self.assertTrue(2500 <= len(rig.faces) <= 4200, len(rig.faces))

    def test_no_clip_takes_the_skin_or_the_other_hand_through_a_sleeve(self):
        for name, mouth in COVERED.items():
            path = ROOT / "site" / "models" / f"{name}.glb"
            with self.subTest(name):
                self.check_sleeves(glbrig.Model(path), vr_check.load(path)[0], mouth)

    def check_sleeves(self, model, rig, mouth):
        wrist = vr_check.joint_positions(model)["hand_l"]
        pieces = parts_of(rig)
        side_of = [("l" if rig.points[piece[0][0]][0] > 0 else "r") for piece in pieces]
        hands = {side: piece for side, piece in zip(side_of[:2], pieces[:2])}
        sleeves = {side: piece for side, piece in zip(side_of[2:], pieces[2:])}
        covered, pushed, shares = {}, [], []
        for side, faces in hands.items():
            under = sorted({i for face in faces for i in face if abs(rig.points[i][0]) - wrist[0] < mouth})
            covered[side] = under
            for i in under:                                             # a point 1 mm further out (a hair along, so no ray runs in the plane of a ring), moved with the skin's own weights
                x, y, z = rig.points[i]
                length = math.hypot(y - wrist[1], z - wrist[2]) or 1.0
                pushed.append((x + .00005, y + (y - wrist[1]) / length * .001, z + (z - wrist[2]) / length * .001))
                shares.append(rig.shares[i])
        order = covered["l"] + covered["r"]
        outward = dataclasses.replace(rig, points=pushed, shares=shares)
        for clip in [None, *model.clips]:
            for key in range(model.keys(clip) if clip else 1):
                matrices = dict(zip(model.names, model.pose(clip, key)))
                moved, further = vr_check.posed(rig, matrices), dict(zip(order, vr_check.posed(outward, matrices)))
                for side, sleeve in sleeves.items():
                    cloth = [[moved[i] for i in face] for face in sleeve]
                    with self.subTest(clip=clip, key=key, side=side):
                        bare = sum(1 for i in covered[side]
                                   if not any((glbrig.hit(moved[i], tuple(b - a for a, b in zip(moved[i], further[i])), t) or -1.0) > 0 for t in cloth))
                        self.assertEqual(bare, 0, "skin through the cloth")
                        if clip in TWO_HANDED:
                            other = hands["r" if side == "l" else "l"]
                            box = [(min(c), max(c)) for c in zip(*(p for t in cloth for p in t))]
                            near = [p for p in (moved[i] for i in {i for f in other for i in f}) if all(lo <= v <= hi for v, (lo, hi) in zip(p, box))]
                            self.assertFalse(any(vr_check.inside(p, cloth) for p in near), "the other hand in the sleeve")


if __name__ == "__main__":
    unittest.main()
