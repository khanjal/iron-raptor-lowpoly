"""First-person hands drawn as a cage: few hand-placed quads an arm, one level of Catmull-Clark subdivision, flat shaded.

Parts (left arm; the right is mirrored), all one closed skin:
  arm       closed end behind the elbow -> wrist; rings of eight: four points over the top, four under
  palm      wrist -> knuckles, the same eight; its thumb-side quad between two rings is left open for the thumb
  fingers   four-sided, from the knuckle ring; two neighbours share the edge that becomes the web between them
  thumb     four-sided, from the open quad: the ball of the thumb is its first stretch, and the web to the index finger its near side
The joints, rig, colors, markers and export are those of fp_hands.py.

Run (headless bpy):  python art/scripts/fp_hand_cage.py   -> out/fp/FP_Grey_Cage.glb
"""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common                       # noqa: E402  (the path comes first)
import fp_hands as fh               # noqa: E402

IDENT = "FP_Grey_Cage"
POSES = fh.OUT / "poses_cage.json"

# Millimetres from the wrist: (along the arm, toward the thumb, up). A ring is its position along, then its points from the thumb side to the
# little finger's side as (toward the thumb, up): four over the top, four under; last the share of the joint that comes next.
GREY = {
    "fingers": ("index", "middle", "ring"),
    "arm": [  # along, half width, top, under, share of the hand joint
        (-268, 7.0, 6.0, 7.0, 0), (-255, 14.0, 11.6, 13.0, 0), (-216, 17.2, 14.0, 15.6, 0), (-168, 17.4, 14.2, 15.4, 0),
        (-124, 16.4, 13.4, 14.2, 0), (-80, 14.9, 12.2, 12.6, 0), (-44, 13.4, 11.0, 11.0, .35), (-18, 12.6, 10.0, 10.0, .47)],
    # the two middle points of a row stand this share of the half width out; the outer ones this share of the height, over and under
    "arm_square": (.52, 1.06, .78),
    "palm": [
        (0, ((13.4, 8.6), (6.0, 9.4), (-5.2, 9.4), (-12.4, 8.6)), ((12.2, -10.4), (4.6, -11.2), (-4.4, -10.6), (-12.4, -7.8)), .52),
        (14, ((19.6, 5.6), (7.4, 9.4), (-5.8, 9.4), (-14.8, 8.4)), ((13.0, -15.6), (2.4, -13.8), (-6.0, -12.4), (-14.8, -9.4)), .59),
        (52, ((28.2, 6.8), (11.4, 9.2), (-4.6, 9.2), (-18.2, 7.6)), ((18.6, -12.8), (4.6, -9.6), (-6.4, -9.2), (-18.2, -9.2)), 1),
        (67, ((28.6, 6.8), (12.6, 9.2), (-4.2, 9.0), (-19.4, 6.6)), ((25.8, -9.8), (11.0, -10.0), (-4.6, -10.0), (-19.6, -9.2)), 1)],
    # the knuckles: a ring like the palm's
    "knuckle": (78, ((28.8, 7.4), (12.7, 8.2), (-4.2, 8.0), (-19.8, 6.6)), ((27.2, -9.8), (12.0, -10.4), (-4.4, -10.4), (-19.7, -9.4))),
    # the finger roots, thumb side to little side: the outer edge, a web, a web, the outer edge; on the back and in the palm
    "roots": (((86, 28.0, 7.0), (87, 12.7, 8.6), (86, -4.2, 8.4), (84, -19.4, 6.0)),
              ((89, 27.6, -9.2), (90, 12.7, -10.4), (89, -4.2, -10.4), (87, -19.2, -8.8))),
    "bend": (.85, .2),              # share of the hand joint at the knuckle ring and at the finger roots
    # past the root: (joint, share of the way to the next, half width, back, pad)
    "finger": [(1, .56, 6.4, 6.4, 8.6), (2, .0, 6.3, 6.1, 6.5), (2, .5, 5.7, 5.4, 6.5), (3, .0, 5.6, 5.1, 5.4), (3, .52, 5.2, 4.5, 5.4),
               (3, .94, 4.1, 3.2, 4.3), (3, 1.27, 1.7, 1.2, 1.8)],
    # the thumb: (joint, share, toward the index finger, away from it, nail side, pad side)
    "thumb": [(2, .05, 7.8, 7.4, 7.2, 8.4), (2, .52, 6.4, 6.4, 6.0, 6.6), (3, .0, 6.7, 6.7, 5.9, 6.2),
              (3, .45, 6.9, 6.9, 5.4, 6.3), (3, .88, 5.4, 5.4, 4.0, 5.0), (3, 1.18, 2.6, 2.6, 1.7, 2.4)],
    # its first ring, the ball: away from the index finger and toward it on the nail side, then toward it and away on the pad side
    "ball": ((25, 35.5, -16), (51.5, 31.5, -7.5), (49, 19, -20.5), (25.5, 25, -31)),
    "thumb_pad": (0, -.7, -.7),     # where the thumb's pad looks
    "thumb_from": 1,                # the palm ring its open quad starts at
    # share of the thumb's first joint: the open quad's near end, its far end, the ball's four points
    "thumb_hold": (.22, .30, (.82, .56, .66, .84)),
    "display": {"forearm": ((-150, -70), 25, 0), "hand": ((22, 50), 25, 1)},     # (from, to), width, middle toward the thumb
}


# ------------------------------------------------------------------------------------------------ the cage
class Cage:
    """The left arm's cage: points in the hand's millimetres, turned into the rig's space as they are added."""

    def __init__(self, frame, data):
        self.data, self.skin = data, fh.Skin()
        self.wrist = frame.head("hand_l")
        self.joints = {}
        for digit in (*data["fingers"], "thumb"):
            self.joints[digit] = [self.local(frame.head(f"{digit}_{n}_l")) for n in ("01", "02", "03", "04_leaf")]
        self.elbow = self.local(frame.head("lowerarm_l"))

    def local(self, point):
        d = (point - self.wrist) * 1000
        return Vector((d.x, -d.y, d.z))

    def add(self, point, weight):
        x, t, u = point
        return self.skin.vert(self.wrist + Vector((x, -t, u)) / 1000, weight)

    def arm_rings(self):
        square, over, below = self.data["arm_square"]
        rings = []
        for x, half, top, under, share in self.data["arm"]:
            sag = self.elbow.z * min(1.2, x / self.elbow.x)
            across = (half, half * square, -half * square, -half)
            points = [(x, t, sag + top * h) for t, h in zip(across, (over, 1, 1, over))]
            points += [(x, t, sag - under * h) for t, h in zip(across[::-1], (below, 1, 1, below))]
            rings.append([self.add(p, fh.mix("lowerarm_l", "hand_l", share)) for p in points])
        return rings

    def palm_rings(self):
        near, far, _ball = self.data["thumb_hold"]
        start = self.data["thumb_from"]
        rings = []
        for n, (x, top, under, share) in enumerate(self.data["palm"]):
            ring = []
            for k, (t, u) in enumerate((*top, *under[::-1])):
                weight = fh.mix("lowerarm_l", "hand_l", share)
                held = {start: near, start + 1: far}.get(n, 0) if k in (0, 7) else 0
                weight = {bone: w * (1 - held) for bone, w in weight.items()} | {"thumb_01_l": held}
                ring.append(self.add((x, t, u), weight))
            rings.append(ring)
        return rings

    def knuckles(self, last):
        """The faces from the last palm ring to the finger roots, neighbours sharing the web's edge; returns each finger's root ring."""
        digits, (before, after) = self.data["fingers"], self.data["bend"]
        led = [{digits[0]: 1}, *({a: .5, b: .5} for a, b in zip(digits, digits[1:])), {digits[-1]: 1}]

        def row(points, share):
            return [self.add(p, {"hand_l": share} | {f"{digit}_01_l": w * (1 - share) for digit, w in lead.items()}) for p, lead in zip(points, led)]

        x, top, under = self.data["knuckle"]
        knuckle = row([(x, *p) for p in top], before) + row([(x, *p) for p in under], before)[::-1]
        rows = [row(points, after) for points in self.data["roots"]]
        ring = rows[0] + rows[1][::-1]
        self.skin.band(last, knuckle, "palm")
        self.skin.band(knuckle, ring, "palm")
        return {digit: [rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]] for k, digit in enumerate(digits)}

    def spot(self, digit, joint, share):
        """(point, direction, weights) on a digit's line; a point on a joint follows both sides of it."""
        line = self.joints[digit]
        a, b = line[joint - 1], line[joint]
        name = f"{digit}_0{joint}_l"
        weight = {name: 1.0}
        if share < .1:
            weight = fh.mix(f"{digit}_0{joint - 1}_l", name, .5)
        return a.lerp(b, share), (b - a).normalized(), weight

    def finger(self, digit, ring):
        for joint, share, half, back, pad in self.data["finger"]:
            at, along, weight = self.spot(digit, joint, share)
            side = Vector((0, 1, 0))
            side = (side - along * side.dot(along)).normalized()
            up = Vector((0, 0, 1))
            up = (up - along * up.dot(along)).normalized()
            corners = [at + side * half + up * back, at - side * half + up * back, at - side * half - up * pad, at + side * half - up * pad]
            ring = self.step(ring, corners, weight, f"{digit}{joint}")
        self.skin.face(ring, f"{digit}3")

    def thumb(self, ring):
        ball = [self.add(p, fh.mix("hand_l", "thumb_01_l", share)) for p, share in zip(self.data["ball"], self.data["thumb_hold"][2])]
        self.skin.band(ring, ball, "palm")
        ring = ball
        for joint, share, near, away, nail, pad in self.data["thumb"]:
            at, along, weight = self.spot("thumb", joint, share)
            down = Vector(self.data["thumb_pad"])
            down = (down - along * down.dot(along)).normalized()
            side = along.cross(down)
            side *= 1 if side.x > 0 else -1
            corners = [at - side * away - down * nail, at + side * near - down * nail, at + side * near + down * pad, at - side * away + down * pad]
            ring = self.step(ring, corners, weight, f"thumb{joint if share > .1 else joint - 1}")
        self.skin.face(ring, "thumb3")

    def step(self, ring, corners, weight, part):
        new = [self.add(p, weight) for p in corners]
        self.skin.band(ring, new, part)
        return new

    def build(self):
        arm, palm = self.arm_rings(), self.palm_rings()
        a, b, c, d, e, f, g, h = arm[0]
        for quad in ((a, b, g, h), (b, c, f, g), (c, d, e, f)):
            self.skin.face(quad, "arm")
        for low, high in zip(arm, arm[1:] + palm[:1]):
            self.skin.band(low, high, "arm")
        start = self.data["thumb_from"]
        for n, (low, high) in enumerate(zip(palm, palm[1:])):
            for k in range(7 if n == start else 8):
                self.skin.face((low[k], low[(k + 1) % 8], high[(k + 1) % 8], high[k]), "palm")
        for digit, ring in self.knuckles(palm[-1]).items():
            self.finger(digit, ring)
        near, far = palm[start], palm[start + 1]
        self.thumb([near[0], far[0], far[7], near[7]])
        return self.skin


# ------------------------------------------------------------------------------------------------ subdivision
def blend(parts):
    """The weights of a point mixed from [(weights, share)]: the three strongest joints, summing to one."""
    out = {}
    for weights, share in parts:
        for bone, value in weights.items():
            out[bone] = out.get(bone, 0) + value * share
    kept = sorted(out.items(), key=lambda item: -item[1])[:3]
    total = sum(value for _bone, value in kept)
    return {bone: value / total for bone, value in kept}


def subdivide(cage):
    """One level of Catmull-Clark on a closed skin, the weights following the points."""
    skin = fh.Skin()
    around, edges, touching = {}, {}, {}
    for f, (ids, _part, _role) in enumerate(cage.faces):
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edges.setdefault(frozenset((a, b)), []).append(f)
            around.setdefault(a, []).append(f)
    for edge in edges:
        for i in edge:
            touching.setdefault(i, []).append(edge)

    def middle(ids):
        return [(i, 1 / len(ids)) for i in ids]

    def add(shares):
        point = sum((cage.verts[i] * s for i, s in shares), Vector())
        return skin.vert(point, blend([(cage.weights[i], s) for i, s in shares]))

    def scaled(shares, factor):
        return [(i, s * factor) for i, s in shares]

    centers = [middle(ids) for ids, _p, _r in cage.faces]
    for i in range(len(cage.verts)):
        n = len(around[i])
        shares = [(i, (n - 3) / n)]
        for f in around[i]:
            shares += scaled(centers[f], 1 / n ** 2)
        for edge in touching[i]:
            shares += scaled(middle(tuple(edge)), 2 / n ** 2)
        add(shares)
    halves = {edge: add(scaled(middle(tuple(edge)), .5) + [s for f in faces for s in scaled(centers[f], .25)]) for edge, faces in edges.items()}
    for (ids, part, role), center in zip(cage.faces, centers):
        c = add(center)
        for before, i, after in zip(ids[-1:] + ids[:-1], ids, ids[1:] + ids[:1]):
            skin.face((i, halves[frozenset((i, after))], c, halves[frozenset((before, i))]), part, role)
    return skin


def triangles(skin, rounds=5):
    """Cut every quad along the diagonal that folds the surface least against its neighbors, going round until the cuts settle."""
    def normal(ids):
        a, b, c = (skin.verts[i] for i in ids)
        return (b - a).cross(c - a).normalized()

    def cut(ids, way):
        a, b, c, d = ids
        return ((a, b, c), (a, c, d)) if way == 0 else ((b, c, d), (b, d, a))

    quads = [ids for ids, _p, _r in skin.faces]
    options = [[[(t, normal(t)) for t in cut(ids, way)] for way in (0, 1)] for ids in quads]
    chosen = [0 if (skin.verts[q[0]] - skin.verts[q[2]]).length <= (skin.verts[q[1]] - skin.verts[q[3]]).length else 1 for q in quads]
    beside = {}
    for f, ids in enumerate(quads):
        for a, b in zip(ids, ids[1:] + ids[:1]):
            beside.setdefault(frozenset((a, b)), []).append(f)

    def facing(f, way, edge):
        return next(n for t, n in options[f][way] if edge <= set(t))

    def fold(f, way):
        ids = quads[f]
        total = 1 - options[f][way][0][1].dot(options[f][way][1][1])
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edge = frozenset((a, b))
            other = next(g for g in beside[edge] if g != f)
            total += 1 - facing(f, way, edge).dot(facing(other, chosen[other], edge))
        return total

    for _ in range(rounds):
        for f in range(len(quads)):
            chosen[f] = min((0, 1), key=lambda way: fold(f, way))
    skin.faces = [(list(t), part, role) for f, (_i, part, role) in enumerate(skin.faces) for t, _n in options[f][chosen[f]]]


# ------------------------------------------------------------------------------------------------ the pair
def display_patch(skin, wrist, area):
    """The farthest a display area of the skin is from its best plane, mm, looked at from above on a grid."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    (low, high), width, middle = area
    surface = BVHTree.FromPolygons(skin.verts, [ids for ids, _p, _r in skin.faces])
    rows = []
    for x in np.linspace(low, high, 15):
        for t in np.linspace(middle - width / 2, middle + width / 2, 9):
            at = surface.ray_cast(wrist + Vector((x, -t, 90)) / 1000, Vector((0, 0, -1)))[0]
            rows.append((x, t, (at - wrist).z * 1000 if at else -99.0))
    rows = np.array(rows)
    plane = np.c_[rows[:, :2], np.ones(len(rows))]
    off = rows[:, 2] - plane @ np.linalg.lstsq(plane, rows[:, 2], rcond=None)[0]
    return float(np.abs(off).max())


def arm_skins(frame, data=None, detail="full"):
    """{side: Skin}, the right an exact mirror of the left; "light" is the bare cage."""
    data = data or GREY
    left = Cage(frame, data).build()
    if detail == "full":
        left = subdivide(left)
    fh.outward(left)
    triangles(left)
    wrist = frame.head("hand_l")
    for name, ((low, high), width, middle) in data["display"].items():
        left.flat[name] = [i for i, v in enumerate(left.verts) if low - 8 <= (v.x - wrist.x) * 1000 <= high + 8
                           and abs((wrist.y - v.y) * 1000 - middle) <= width / 2 and v.z > wrist.z]
    right = fh.Skin()
    right.verts = [Vector((-v.x, v.y, v.z)) for v in left.verts]
    right.weights = [{fh.mirrored(k): w for k, w in weight.items()} for weight in left.weights]
    right.faces = [(ids[::-1], part, role) for ids, part, role in left.faces]
    return {"l": left, "r": right}


def folded_faces(skin):
    """Face pairs of the resting skin that cross without sharing a point."""
    from mathutils.bvhtree import BVHTree
    faces = [ids for ids, _p, _r in skin.faces]
    tree = BVHTree.FromPolygons(skin.verts, faces)
    return sum(1 for a, b in tree.overlap(tree) if a < b and not set(faces[a]) & set(faces[b]))


def measure(frame, skins):
    """Print the numbers of the left arm's skin."""
    left, wrist = skins["l"], frame.head("hand_l")
    print(f"SKIN {2 * len(left.faces)} triangles the pair, open edges {fh.open_edges(left)}, crossing faces {folded_faces(left)}, "
          f"joints a vertex at most {max(map(len, left.weights))}")
    for name, area in GREY["display"].items():
        print(f"DISPLAY {name}: {display_patch(left, wrist, area):.2f} mm from a plane at most")
    light = arm_skins(frame, detail="light")["l"]
    print(f"LIGHT hand without forearm: {sum(1 for _i, part, _r in light.faces if part != 'arm')} triangles")


def add_clips(rig, frame, skins):
    """One-key clips of the poses in POSES."""
    import fp_hands_pose as fp
    arms = {side: fp.Arm(frame, side, skin) for side, skin in skins.items()}
    solved = json.loads(POSES.read_text(encoding="utf-8")) if POSES.exists() else {}
    for name, packed in solved.items():
        pose = fp.unpacked(packed)
        for side, each in (("l", pose), ("r", fp.mirrored_pose(pose))):
            fh.pose_rig(rig, arms[side], each)
        common.stash_clip(rig, rig.animation_data.action, name.title())
    for bone in rig.pose.bones:
        bone.location, bone.rotation_quaternion = (0, 0, 0), (1, 0, 0, 0)
    return list(solved)


def export():
    """Build the pair in an empty file and write its GLB."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(glb=str(fh.OUT), out=str(fh.OUT))
    frame = fh.Frame(fh.looks.LOOKS["grey"])
    skins = arm_skins(frame)
    coll = common.fresh_collection(IDENT)
    rig = fh.rig_object(frame, coll, f"{IDENT}_Rig")
    mesh = fh.mesh_object(frame, skins, coll, IDENT)
    mesh.parent = rig
    mesh.modifiers.new("Armature", "ARMATURE").object = rig
    fh.add_markers(rig, frame, skins["l"], coll)
    measure(frame, skins)
    print("CLIPS", add_clips(rig, frame, skins))
    print("BUILT", common.export_glb(coll, IDENT, meta=False, empties=True))


if __name__ == "__main__":
    export()
