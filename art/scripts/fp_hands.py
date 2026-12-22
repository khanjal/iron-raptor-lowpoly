"""First-person hands with forearms for close view: one closed skin an arm, built from a race's data in fp_hands_looks.py.

Parts (each arm; the right is the left mirrored), all one surface with shared vertices:
  forearm   elbow tip -> wrist; rounded closed end behind the elbow joint; rings on both sides of the wrist for bending and rolling
  palm      wrist -> knuckles, narrow; its end ring has one eight-sided opening a finger, neighbours sharing the web between them
  fingers   eight-sided, grown from those openings; three rings at each joint, a wider pad, a blunt tip
  thumb     eight-sided, grown from an opening in the palm's thumb side by the wrist; its ball is the first stretch
The rig has the bodies' joint names, order and rolls at the body's real places, with the body's eye point as the origin.

Run (headless bpy):  python art/scripts/fp_hands.py [--only grey]   -> out/fp/<id>.glb
"""

import json
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common                       # noqa: E402  (the path comes first)
import fp_hands_looks as looks      # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "fp"
SKELETON = json.loads((ROOT / "art" / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))["bones"]
BONES = {b["name"]: b for b in SKELETON}
HAND_SLOT = Vector((0.865, 0.064, 1.398))       # as humanoid_rig's, in the skeleton's space
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
FINGER_ANGLES = (135, 90, 45, 0, -45, -90, -135, 180)     # top (thumb side to little side), little side, under, thumb side
THUMB_ANGLES = (225, 180, 135, 90, 45, 0, -45, -90)


def body_scale(body):
    """The uniform scale of a body's armature node, from its GLB."""
    data = (ROOT / "site" / "models" / f"{body}.glb").read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    nodes = json.loads(data[20:20 + size])["nodes"]
    return next(n["scale"][0] for n in nodes if n.get("name") == f"{body}_Rig")


class Frame:
    """The body's joints in the pair's space: the skeleton at the body's size, seen from the eye point."""

    def __init__(self, look):
        self.look = look
        self.scale = body_scale(look["body"])
        self.eye = Vector(look["eye"])
        self.shoulder = {s: Vector((sgn * look["upperarm"][0], *look["upperarm"][1:])) - self.eye for s, sgn in (("l", 1), ("r", -1))}

    def place(self, point):
        return Vector(point) * self.scale - self.eye

    def head(self, name):
        if name == "root":
            return Vector()
        if name.startswith("HandSlot"):
            sgn = 1 if name.endswith("L") else -1
            return self.place((sgn * HAND_SLOT.x, HAND_SLOT.y, HAND_SLOT.z))
        return self.place(BONES[name]["head"])

    def upper_length(self):
        return (self.head("lowerarm_l") - self.shoulder["l"]).length


def parent_of(name):
    if name == "root":
        return None
    if name.startswith("HandSlot"):
        return f"hand_{name[-1].lower()}"
    if name.startswith("lowerarm"):
        return "root"
    return BONES[name]["parent"]


# ------------------------------------------------------------------------------------------------ the left arm's skin
class Skin:
    """Vertices with their weights, faces with a part name and a colour role."""

    def __init__(self):
        self.verts, self.weights, self.faces = [], [], []
        self.flat = {}                          # the display faces: {name: vertex numbers}

    def vert(self, point, weight):
        self.verts.append(Vector(point))
        self.weights.append({k: v for k, v in weight.items() if v > 1e-4})
        return len(self.verts) - 1

    def face(self, ids, part, role="skin"):
        self.faces.append((list(ids), part, role))

    def band(self, low, high, part, creases=()):
        """Quads between two rings of the same count; creases: the corners whose following face is a fold."""
        n = len(low)
        for k in range(n):
            role = "crease" if k in creases else "skin"
            self.face((low[k], low[(k + 1) % n], high[(k + 1) % n], high[k]), part, role)


def mix(a, b, t):
    return {a: 1.0 - t, b: t}


def ellipse_ring(skin, centre, a, b, n_columns, weight):
    """A forearm ring, in the order of the palm's rings: top from the thumb side, little side, under, thumb side."""
    ids = []
    for i in range(n_columns):
        ids.append(math.pi * (1 - (i + 1) / (n_columns + 1)))
    angles = ids + [0.0] + [-math.pi * (i + 1) / (n_columns + 1) for i in range(n_columns)] + [math.pi]
    return [skin.vert(centre + Vector((0, a * math.cos(t), b * math.sin(t))), weight) for t in angles]


def flatten_forearm(skin, frame, rings, columns):
    """Press the top of the forearm's rings between two stations into one plane (the height runs straight from the first to the last)."""
    face, stations = frame.look["display"]["forearm"], frame.look["forearm"]
    wanted = [(t, a, b, ring) for (t, a, b), ring in zip(stations, rings) if face["from"] - 1e-6 <= t <= face["to"] + 1e-6]
    heights = [b * face["height"] for _t, _a, b, _r in wanted]
    elbow, wrist = frame.head("lowerarm_l"), frame.head("hand_l")
    skin.flat["forearm"] = []
    for t, a, _b, ring in wanted:
        share = (t - wanted[0][0]) / (wanted[-1][0] - wanted[0][0])
        axis = elbow.lerp(wrist, t)
        high = elbow.z + (wrist.z - elbow.z) * t + heights[0] + (heights[-1] - heights[0]) * share
        half = min(face["half_width"], a * .95)
        for k, i in enumerate(ring[:columns]):
            skin.verts[i] = Vector((axis.x, axis.y + half * (2 * k / (columns - 1) - 1), high))
            skin.flat["forearm"].append(i)


def forearm(skin, frame, columns):
    """The elbow's rounded end and the forearm up to the wrist; returns its first and last rings."""
    look = frame.look
    elbow, wrist = frame.head("lowerarm_l"), frame.head("hand_l")
    lower = {"lowerarm_l": 1.0}
    first = look["forearm"][0]
    rings = [ellipse_ring(skin, elbow + X * back, first[1] * share, first[2] * share, columns, lower) for back, share in look["elbow_cap"]]
    rings += [ellipse_ring(skin, elbow.lerp(wrist, t), a, b, columns, lower) for t, a, b in look["forearm"]]
    flatten_forearm(skin, frame, rings[len(look["elbow_cap"]):], columns)
    for x, a, b, dy, hand in look["wrist"]:
        rings.append(ellipse_ring(skin, wrist + Vector((x, dy, 0)), a, b, columns, mix("lowerarm_l", "hand_l", hand)))
    tip = skin.vert(elbow + X * look["elbow_tip"], lower)
    for k in range(len(rings[0])):
        skin.face((tip, rings[0][(k + 1) % len(rings[0])], rings[0][k]), "arm")
    for low, high in zip(rings, rings[1:]):
        skin.band(low, high, "arm")
    return rings[-1]


def knuckle_columns(frame):
    """The y of the palm's columns at the knuckles: each finger's edges and middle."""
    look, half = frame.look, frame.look["finger"]["base"]
    mids = [frame.head(f"{d}_01_l").y + look["spread"][d] * .5 for d in look["fingers"]]
    cols = [mids[0] - half]
    for k, y in enumerate(mids):
        cols.append(y)
        cols.append((y + mids[k + 1]) / 2 if k + 1 < len(mids) else y + half)
    return cols


def column_weight(frame, column, share):
    """A palm vertex's weights: the hand, with `share` going to the finger or fingers that column touches."""
    names = frame.look["fingers"]
    near = [column // 2] if column % 2 else [k for k in (column // 2 - 1, column // 2) if 0 <= k < len(names)]
    weight = {"hand_l": 1.0 - share}
    for k in near:
        weight[f"{names[k]}_01_l"] = share / len(near)
    return weight


def arched(frame, column):
    """How much higher a column of the palm runs, after the finger it leads to: the knuckles' arc."""
    names = frame.look["fingers"]
    near = [column // 2] if column % 2 else [k for k in (column // 2 - 1, column // 2) if 0 <= k < len(names)]
    return sum(frame.look["knuckle"]["arc"][names[k]][1] for k in near) / len(near)


def palm_ring(skin, frame, station, cols, columns):
    """One ring of the palm: flat-topped, its columns sliding toward the knuckles', tendons ridged on the back."""
    x, half, top, bottom, dy, share, thenar, heel, cup = station
    wrist = frame.head("hand_l")
    cy = wrist.y + dy
    tendon = frame.look["tendon"] * min(1.0, share * 1.4)
    plain = [cy - half * math.cos(math.pi * (i + 1) / (columns + 1)) for i in range(columns)]
    ys = [p + (k - p) * share for p, k in zip(plain, cols)]
    finger_share = .12 if x > .06 else 0.0

    def height(i, depth):
        u = min(.93, abs(ys[i] - cy) / max(half, 1e-4))
        return depth * (1 - u ** 4) ** .25

    ids = []
    for i in range(columns):
        lift = (tendon if i % 2 else -tendon * .5) + arched(frame, i) * share ** 2
        ids.append(skin.vert(Vector((wrist.x + x, ys[i], wrist.z + height(i, top) + lift)), column_weight(frame, i, finger_share)))
    ids.append(skin.vert(Vector((wrist.x + x, cy + half, wrist.z)), column_weight(frame, columns - 1, finger_share)))
    for i in reversed(range(columns)):
        across = i / (columns - 1)                  # 0 on the thumb's side, 1 on the little finger's
        swell = thenar * max(0.0, 1 - abs(across - .17) * 3) + heel * max(0.0, 1 - abs(across - .85) * 3)
        hollow = cup * max(0.0, 1 - abs(across - .52) * 2.6)
        ids.append(skin.vert(Vector((wrist.x + x, ys[i], wrist.z - height(i, bottom) - swell + hollow)), column_weight(frame, i, finger_share)))
    ids.append(skin.vert(Vector((wrist.x + x, cy - half, wrist.z)), column_weight(frame, 0, finger_share)))
    return ids


def knuckle_ring(skin, frame, cols):
    """The palm's end: the knuckles on an arc and the webs between them. Returns one eight-cornered opening a finger."""
    look, sizes = frame.look, frame.look["knuckle"]
    wrist = frame.head("hand_l")
    joints = [frame.head(f"{d}_01_l") for d in look["fingers"]]
    top, under, mids = [], [], []
    for i, y in enumerate(cols):
        finger = i // 2 if i % 2 else max(0, min(len(joints) - 1, i // 2 - (i == len(cols) - 1)))
        web = 0 < i < len(cols) - 1 and i % 2 == 0
        if web:
            pair = [sizes["arc"][d] for d in look["fingers"][i // 2 - 1:i // 2 + 1]]
            x = (joints[i // 2 - 1].x + joints[i // 2].x) / 2 + sizes["web"] + (pair[0][0] + pair[1][0]) / 2
            z_up, z_down = sizes["web_top"] + (pair[0][1] + pair[1][1]) / 2, sizes["web_under"]
        else:
            forward, higher = sizes["arc"][look["fingers"][finger]]
            x = joints[finger].x + forward
            z_up, z_down = (sizes["crown"] if i % 2 else sizes["valley"]) + higher, sizes["under"]
        weight = column_weight(frame, i, .30 if web else .50)
        top.append(skin.vert(Vector((x, y, wrist.z + z_up)), weight))
        under.append(skin.vert(Vector((x, y, wrist.z - z_down)), weight))
        x_mid = x if web else joints[finger].x + sizes["arc"][look["fingers"][finger]][0]
        mids.append(skin.vert(Vector((x_mid, y, wrist.z)), weight) if i % 2 == 0 else None)
    holes = []
    for k in range(len(joints)):
        a = 2 * k
        holes.append([top[a], top[a + 1], top[a + 2], mids[a + 2], under[a + 2], under[a + 1], under[a], mids[a]])
    loop = top + [mids[-1]] + under[::-1] + [mids[0]]
    return holes, loop


def thumb_hole(skin, palms, columns):
    """Open the palm's thumb side between its first three rings; returns the eight corners of the opening."""
    size = 2 * columns + 2
    side, low, lower = size - 1, size - 2, size - 3
    a, b, c = palms[0], palms[1], palms[2]
    drop = {frozenset((x[i], x[j], y[j], y[i])) for x, y in ((a, b), (b, c)) for i, j in ((lower, low), (low, side))}
    skin.faces = [f for f in skin.faces if frozenset(f[0]) not in drop]
    return [a[lower], a[low], a[side], b[side], c[side], c[low], c[lower], b[lower]]


def digit_stations(frame, digit, sizes, joint_rings=3):
    """The rings past the root of a digit: (centre, half width, weights, fold), then the tip."""
    j = [frame.head(f"{digit}_0{n}_l") for n in (1, 2, 3)]
    leaf = frame.head(f"{digit}_04_leaf_l")
    tip = j[2].lerp(leaf, frame.look["length"].get(digit, 1.0))
    if digit != "thumb":
        spread = frame.look["spread"][digit]
        j = [p + Y * spread * s for p, s in zip(j, (.5, .75, .9))]
        tip = tip + Y * spread
    bones = [f"{digit}_0{n}_l" for n in (1, 2, 3)]
    d = sizes["joint"]
    out = []
    if digit == "thumb":
        out.append((j[0].lerp(j[1], .55), sizes["ball"], {bones[0]: 1.0}, 0))
    else:
        out.append((j[0] + (j[1] - j[0]).normalized() * d * 1.3, sizes["base"], mix("hand_l", bones[0], .9), 0))
    points = (j[0], j[1], j[2])
    for k, size in ((1, sizes["pip"] if digit != "thumb" else sizes["base"]), (2, sizes["dip"] if digit != "thumb" else sizes["pip"])):
        before = (points[k] - points[k - 1]).normalized()
        after = ((points[k + 1] if k < 2 else tip) - points[k]).normalized()
        start = out[-1][0]
        joint = (points[k], size * 1.06, mix(bones[k - 1], bones[k], .5), 1)
        if joint_rings == 1:
            out.append(joint)
            continue
        out.append((start.lerp(points[k] - before * d, .52), size * .93, {bones[k - 1]: 1.0}, 0))      # the waist of the bone
        out.append((points[k] - before * d, size * .94, mix(bones[k - 1], bones[k], .12), 0))
        out.append(joint)
        out.append((points[k] + after * d, size * .92, mix(bones[k - 1], bones[k], .88), 0))
    along = tip - j[2]
    out.append((j[2] + along * .58, sizes["pad"], {bones[2]: 1.0}, 2))
    out.append((j[2] + along * .86, sizes["end"], {bones[2]: 1.0}, 0))
    return out, (tip, {bones[2]: 1.0})


def digit_frame(axis, thumb):
    """The ring's two directions: finger (side, up), thumb (toward the palm's end, toward the thumb's free side)."""
    if thumb:
        u = (X - axis * X.dot(axis)).normalized()
        v = Vector((0, -1, 1))
        v = (v - axis * v.dot(axis) - u * v.dot(u)).normalized()
        return u, v
    u = Z.cross(axis).normalized()
    return u, axis.cross(u).normalized()


def shape_of(angle, half, sizes, fold):
    """A ring corner's place across the digit: folds pinch underneath and stand up on top, pads swell underneath."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    depth = half * sizes["flat"]
    if fold == 1:
        depth += sizes["bulge"] if s > 0.1 else -sizes["crease"] if s < -0.1 else 0.0
    if fold == 2 and s < -0.1:
        depth *= 1.12
    return half * c, depth * s


def swell(skin, low, high, at, muscle):
    """A ring `at` of the way from one ring to the next, filled out to the muscle's thickness, fullest underneath."""
    mids = [skin.verts[a].lerp(skin.verts[b], at) for a, b in zip(low, high)]
    centre = sum(mids, Vector()) / len(mids)
    full = 4 * at * (1 - at)
    out = []
    for point, a, b in zip(mids, low, high):
        spoke = point - centre
        grow_to = max(1.0, muscle["radius"] * (1 - muscle["taper"] * at) / max(spoke.length, 1e-5))
        point = centre + spoke * (1 + (grow_to - 1) * full)
        if spoke.x > 0:                                          # the side toward the fingers: no cut where thumb meets palm
            point += X * muscle["web"] * full * spoke.x / max(spoke.length, 1e-5)
        if spoke.z < 0:
            point -= Z * muscle["belly"] * full
        blend = {k: v * (1 - at) for k, v in skin.weights[a].items()}
        for bone, value in skin.weights[b].items():
            blend[bone] = blend.get(bone, 0.0) + value * at
        out.append(skin.vert(point, blend))
    return out


def ball_of_thumb(skin, low, high, muscle):
    """The muscle from the palm's side up to the thumb's first ring, in several rounded rings."""
    for at in muscle["rings"]:
        ring = swell(skin, low, high, at, muscle) if at < 1 else high
        yield ring


def narrow(skin, opening, ring, part):
    """From an opening's eight corners to a ring of four: three triangles a side."""
    for j in range(4):
        a, b, c = opening[2 * j], opening[2 * j + 1], opening[(2 * j + 2) % 8]
        low, high = ring[j], ring[(j + 1) % 4]
        for ids in ((a, b, low), (b, high, low), (b, c, high)):
            skin.face(ids, part)


def grow(skin, frame, digit, opening, detail):
    """A digit out of an opening's eight corners."""
    thumb = digit == "thumb"
    sizes = frame.look["thumb" if thumb else "finger"]
    step = 8 // detail["sides"]
    angles = (THUMB_ANGLES if thumb else FINGER_ANGLES)[::step]
    stations, (tip, tip_weight) = digit_stations(frame, digit, sizes, detail["joint_rings"])
    centres = [s[0] for s in stations] + [tip]
    low = opening
    for k, (centre, half, weight, fold) in enumerate(stations):
        before = centres[k - 1] if k else frame.head(f"{digit}_01_l")
        u, v = digit_frame((centres[k + 1] - before).normalized(), thumb)
        ring = []
        for angle in angles:
            across, up = shape_of(angle, half, sizes, fold)
            ring.append(skin.vert(centre + u * across + v * up, weight))
        under = (4, 5) if not thumb and fold == 1 and step == 1 else ()
        if not k and step > 1:
            narrow(skin, low, ring, f"{digit}1")
        elif thumb and not k:
            base = low
            for ball in ball_of_thumb(skin, base, ring, sizes["muscle"]):
                skin.band(low, ball, f"{digit}1")
                low = ball
        else:
            skin.band(low, ring, f"{digit}{min(3, (k + 3) // 4 + 1) if detail['joint_rings'] == 3 else min(3, k + 1)}", under)
        low = ring
    end = skin.vert(tip, tip_weight)
    for k in range(len(low)):
        skin.face((low[k], low[(k + 1) % len(low)], end), f"{digit}3")


def flatten_hand(skin, frame, palms, columns):
    """One plane on the back of the hand over its first stations; tendons and knuckles start beyond it."""
    face = frame.look["display"]["hand"]
    stations = frame.look["palm"][:face["stations"]]
    wrist = frame.head("hand_l")
    first, last = stations[0], stations[-1]
    skin.flat["hand"] = []
    for station, ring in zip(stations, palms):
        x, top = station[0], station[2]
        share = (x - first[0]) / (last[0] - first[0])
        for i in ring[:columns]:
            point = skin.verts[i]
            y = max(wrist.y + station[4] - face["half_width"], min(wrist.y + station[4] + face["half_width"], point.y))
            skin.verts[i] = Vector((wrist.x + x, y, wrist.z + first[2] + (last[2] - first[2]) * share))
            skin.flat["hand"].append(i)


def flat_report(skin):
    """{name: (length, width, furthest vertex from one plane) in mm} of each display face."""
    out = {}
    for name, ids in skin.flat.items():
        points = [skin.verts[i] for i in ids]
        xs, ys, zs = ([p[axis] for p in points] for axis in range(3))
        mx, mz = sum(xs) / len(xs), sum(zs) / len(zs)
        slope = sum((x - mx) * (z - mz) for x, z in zip(xs, zs)) / sum((x - mx) ** 2 for x in xs)
        off = max(abs(z - mz - slope * (x - mx)) for x, z in zip(xs, zs))
        out[name] = tuple(round(v * 1000, 2) for v in (max(xs) - min(xs), max(ys) - min(ys), off))
    return out


def left_arm(frame, detail="full"):
    skin = Skin()
    names = frame.look["fingers"]
    columns = 2 * len(names) + 1
    cols = knuckle_columns(frame)
    wrist_ring = forearm(skin, frame, columns)
    palms = [palm_ring(skin, frame, frame.look["palm"][k], cols, columns) for k in looks.DETAIL[detail]["palm"]]
    flatten_hand(skin, frame, palms, columns)
    holes, last = knuckle_ring(skin, frame, cols)
    for low, high in zip([wrist_ring] + palms, palms + [last]):
        skin.band(low, high, "palm")
    opening = thumb_hole(skin, [palms[0], palms[1], palms[2]], columns)
    for digit, hole in zip(names, holes):
        grow(skin, frame, digit, hole, looks.DETAIL[detail])
    grow(skin, frame, "thumb", opening, looks.DETAIL[detail])
    prune(skin)
    return skin


def prune(skin):
    """Drop vertices no face uses, weld nothing."""
    used = sorted({i for ids, _p, _r in skin.faces for i in ids})
    new = {old: n for n, old in enumerate(used)}
    skin.flat = {name: [new[i] for i in ids if i in new] for name, ids in skin.flat.items()}
    skin.verts = [skin.verts[i] for i in used]
    skin.weights = [skin.weights[i] for i in used]
    skin.faces = [([new[i] for i in ids], part, role) for ids, part, role in skin.faces]


def triangles(skin):
    """Cut every quad along its shorter diagonal, so both arms are cut alike."""
    out = []
    for ids, part, role in skin.faces:
        if len(ids) == 4:
            a, b, c, d = ids
            if (skin.verts[a] - skin.verts[c]).length <= (skin.verts[b] - skin.verts[d]).length:
                out += [([a, b, c], part, role), ([a, c, d], part, role)]
            else:
                out += [([a, b, d], part, role), ([b, c, d], part, role)]
        else:
            out.append((ids, part, role))
    skin.faces = out


def mirrored(name):
    return name[:-2] + "_r" if name.endswith("_l") else name


def outward(skin):
    """Turn the faces so that their normals point out (the skin is closed, so one pass of bmesh settles it)."""
    import bmesh
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in skin.verts]
    faces = [bm.faces.new([verts[i] for i in ids]) for ids, _p, _r in skin.faces]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    bm.normal_update()
    bm.verts.index_update()
    skin.faces = [([v.index for v in f.verts], part, role) for f, (_i, part, role) in zip(faces, skin.faces)]
    volume = bm.calc_volume(signed=True)
    bm.free()
    if volume < 0:
        skin.faces = [(ids[::-1], part, role) for ids, part, role in skin.faces]


def arm_skins(frame, detail="full"):
    """{side: Skin}, the right an exact mirror of the left."""
    left = left_arm(frame, detail)
    outward(left)
    triangles(left)
    right = Skin()
    right.verts = [Vector((-v.x, v.y, v.z)) for v in left.verts]
    right.weights = [{mirrored(k): w for k, w in weight.items()} for weight in left.weights]
    right.faces = [(ids[::-1], part, role) for ids, part, role in left.faces]
    return {"l": left, "r": right}


def open_edges(skin):
    """Edges not shared by exactly two faces: none on a closed skin."""
    count = {}
    for ids, _p, _r in skin.faces:
        for a, b in zip(ids, ids[1:] + ids[:1]):
            count[frozenset((a, b))] = count.get(frozenset((a, b)), 0) + 1
    return sum(1 for n in count.values() if n != 2)


# ------------------------------------------------------------------------------------------------ Blender
def rig_object(frame, coll, name):
    """The armature: the pair's joints in order, at the body's places, with the skeleton's rolls."""
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    coll.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for bone in looks.joint_names():
        eb = arm.edit_bones.new(bone)
        eb.head = frame.head(bone)
        if bone.startswith("HandSlot"):
            eb.tail, eb.roll = eb.head + Vector((0, -0.06 * frame.scale, 0)), 0.0
        else:
            spec = BONES[bone]
            eb.tail = eb.head + (Vector(spec["tail"]) - Vector(spec["head"])) * frame.scale
            eb.roll = spec["roll"]
        made[bone] = eb
    for bone, eb in made.items():
        parent = parent_of(bone)
        if parent:
            eb.parent = made[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in arm.bones:
        bone.use_deform = bone.name != "root"
    return obj


def mesh_object(frame, skins, coll, name):
    """Both arms as one mesh with the palette colours and the weights."""
    verts, faces, weights, roles = [], [], [], []
    for side in looks.SIDES:
        skin, base = skins[side], len(verts)
        verts += skin.verts
        weights += skin.weights
        faces += [[i + base for i in ids] for ids, _p, _r in skin.faces]
        roles += [role for _i, _p, role in skin.faces]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    me.materials.append(common.palette_material())
    for p in me.polygons:
        p.use_smooth = False
    common.set_swatch(obj, frame.look["colors"]["skin"])
    paint(obj, frame.look["colors"], roles)
    groups = {}
    for i, weight in enumerate(weights):
        for bone, value in weight.items():
            group = groups.get(bone) or groups.setdefault(bone, obj.vertex_groups.new(name=bone))
            group.add([i], value, "REPLACE")
    return obj


def paint(obj, colors, roles):
    """Point the UVs of each face at its role's swatch."""
    uv = obj.data.uv_layers.active.data
    for poly, role in zip(obj.data.polygons, roles):
        index = common.swatch_index(colors[role])
        spot = ((index % common.GRID + .5) / common.GRID, 1 - (index // common.GRID + .5) / common.GRID)
        for loop in poly.loop_indices:
            uv[loop].uv = spot


def build(race):
    """Make the pair in an empty file; returns (frame, skins, rig, mesh)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(glb=str(OUT), out=str(OUT))
    frame = Frame(looks.LOOKS[race])
    skins = arm_skins(frame)
    ident = frame.look["id"]
    coll = common.fresh_collection(ident)
    rig = rig_object(frame, coll, f"{ident}_Rig")
    mesh = mesh_object(frame, skins, coll, ident)
    mesh.parent = rig
    mesh.modifiers.new("Armature", "ARMATURE").object = rig
    add_markers(rig, frame, skins["l"], coll)
    return frame, skins, rig, mesh


def marker_places(frame, skin):
    """{name: (point, matrix columns x y z)} of looks.MARKERS on the left arm's skin, each found by looking down on it."""
    from mathutils.bvhtree import BVHTree
    surface = BVHTree.FromPolygons(skin.verts, [ids for ids, _p, _r in skin.faces])

    def middle(name, share):
        points = [skin.verts[i] for i in skin.flat[name]]
        low, high = min(p.x for p in points), max(p.x for p in points)
        return low + (high - low) * share, sum(p.y for p in points) / len(points)

    def pad(digit):
        j, leaf = frame.head(f"{digit}_03_l"), frame.head(f"{digit}_04_leaf_l")
        along = j.lerp(leaf, frame.look["length"][digit] * .7)
        return along.x, along.y + frame.look["spread"][digit] + 1e-4

    spots = [middle("forearm", 1 / 6), middle("forearm", .5), middle("forearm", 5 / 6), middle("hand", .5), pad("index"), pad("ring")]
    out = {}
    for (name, _joint), (x, y) in zip(looks.MARKERS, spots):
        at, normal, _face, _distance = surface.ray_cast(Vector((x, y, frame.head("hand_l").z + .2)), -Z)
        forward = (X - normal * X.dot(normal)).normalized()
        out[name] = (at + normal * looks.MARKER_LIFT, (forward.cross(normal), forward, normal))
    return out


def add_markers(rig, frame, skin, coll):
    """The empties of looks.MARKERS, each the child of its bone: plain nodes in the export, never joints."""
    places = marker_places(frame, skin)
    for name, joint in looks.MARKERS:
        at, (x, y, z) = places[name]
        empty = bpy.data.objects.new(name, None)
        coll.objects.link(empty)
        empty.empty_display_type, empty.empty_display_size = "ARROWS", .02
        empty.parent, empty.parent_type, empty.parent_bone = rig, "BONE", joint
        bpy.context.view_layer.update()
        empty.matrix_world = Matrix(((x.x, y.x, z.x, at.x), (x.y, y.y, z.y, at.y), (x.z, y.z, z.z, at.z), (0, 0, 0, 1)))


def pose_rig(rig, arm, pose):
    """Set one arm's bones to a pose of fp_hands_pose and key them."""
    chain = arm.chain(pose)
    for name, (turn, head) in chain.items():
        bone = rig.pose.bones[name]
        rest = bone.bone.matrix_local.to_quaternion()
        parent = parent_of(name)
        above = chain[parent][0] if parent in chain else Quaternion()
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = rest.inverted() @ (above.inverted() @ turn) @ rest
        bone.keyframe_insert("rotation_quaternion", frame=1)
        if name.startswith("lowerarm"):
            bone.location = rest.inverted() @ (head - arm.head[name])
            bone.keyframe_insert("location", frame=1)


def add_clips(rig, frame, skins):
    """One-key clips of the solved poses (Open, Fist, Point, Pinch, Grip, and Hold: a ball in the hand), once solved."""
    import fp_hands_pose as fp
    if not (OUT / "poses_poses.json").exists():
        return []
    arms = {side: fp.Arm(frame, side, skin) for side, skin in skins.items()}
    solved = json.loads((OUT / "poses_poses.json").read_text(encoding="utf-8"))
    clips = {name.title(): (fp.unpacked(solved[name]), fp.mirrored_pose(fp.unpacked(solved[name])))
             for name in ("open", "fist", "point", "pinch", "grip")}
    clips["Hold"] = (fp.unpacked(solved["ball"]), fp.mirrored_pose(fp.unpacked(solved["ball"])))
    for name, poses in clips.items():
        for side, pose in zip(looks.SIDES, poses):
            pose_rig(rig, arms[side], pose)
        common.stash_clip(rig, rig.animation_data.action, name)
    for bone in rig.pose.bones:
        bone.location, bone.rotation_quaternion = (0, 0, 0), (1, 0, 0, 0)
    return list(clips)


def export(race):
    frame, skins, rig, mesh = build(race)
    OUT.mkdir(parents=True, exist_ok=True)
    coll, ident = bpy.data.collections[frame.look["id"]], frame.look["id"]
    common.configure(formats="fbx")                              # the FBX holds the rest pose: written before the clips pose the rig
    print("FBX", common.export_fbx(coll, f"{ident}.fbx", rigged=True, sockets=False, empties=True))
    print("CLIPS", add_clips(rig, frame, skins))
    path = common.export_glb(coll, ident, meta=False, empties=True)
    count = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
    print(f"BUILT {path}: {count} triangles, open edges L {open_edges(skins['l'])} R {open_edges(skins['r'])}, upper arm {frame.upper_length():.4f} m")
    print("DISPLAY (length, width, out of plane) mm", flat_report(skins["l"]))
    light = arm_skins(frame, "light")
    hands = sum(1 for side in light.values() for _ids, part, _r in side.faces if part != "arm")
    print(f"LIGHT hands without forearms: {hands} triangles a pair, open edges L {open_edges(light['l'])}")


def main(argv):
    wanted = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(looks.LOOKS)
    for race in wanted:
        export(race)


if __name__ == "__main__":
    main(sys.argv[1:])
