"""The shared bird builder: a perched bird on a rig of its own, from a species dict in centimetres (birds_forest.py).

    build(species)          -> (mesh object, rig object, collection), folded at rest
    wing_pose(rig, amount)  -> the wings from folded (0) to open (1)

The bird faces -Y, its feet on z = 0, the origin midway between them. The trunk and neck are one skin weighted to Hips, Spine and Neck; the head is a part of its own whose
round lower rim sits inside the neck's top, so it can turn a long way without a gap. Each wing is three bones (upper arm, forearm, hand), each with rigid feather plates.
A plate is drawn once as rows of points across the bird's side (folded, curved round the flank); the open pose is the bone rotation that lays it out to the side, kept
on the rig as the custom property "open_pose" (bone -> quaternion relative to the folded rest).

A species dict (all sizes cm; letters are keys of "colours"):
    name, colours
    trunk      rings (z, y centre, half width, front depth, back depth), bottom to top; trunk_marks: (z, x, half width, half height, letter), x > 0 mirrored
    head       the same rings for the head; face: a list of (corners [(x, z)], letter) cut into the face from the front; face_mirror repeats them at -x
    eyes       {"x", "z", "r", "pupil"}; bill: rings (y from the face, z, half width, half depth); tufts: stations (x, y, z, half width, half depth)
    wings      shoulder (x, y, z), bones: per bone (length, folded direction (dy, dz), open direction (dx, dy)); plates: (bone, layer, rows)
    tail       base (y, z), tip (y, z), feathers (bone, x, width, layer, bands)
    legs       x, top, foot_z, radius; toes: (bone, angle from forward in degrees, length)
"""

import json
import math

import bmesh
import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

import common
import pet_shapes as ps
import quadruped_rig

CM = 0.01
TRUNK_SIDES = 10
HEAD_SIDES = 10
ROUND = 2.3                              # the rings' superellipse power
PLATE = 0.5                              # a wing plate's thickness at its leading edge
WING_BONES = ("Wing1", "Wing2", "Wing3")

HIERARCHY = {"Root": None, "Hips": "Root", "Spine": "Hips", "Neck": "Spine", "Head": "Neck", "Wing1_L": "Spine", "Wing2_L": "Wing1_L", "Wing3_L": "Wing2_L",
             "Tail": "Hips", "TailL": "Tail", "TailR": "Tail", "LegUpper_L": "Hips", "LegLower_L": "LegUpper_L", "Foot_L": "LegLower_L", "Toes_L": "Foot_L", "HindToes_L": "Foot_L"}


def _cm(*v):
    return Vector(v) * CM


# ---- rings, the trunk and the head -----------------------------------------------------------------------------------------------------------------------------
def ring_points(row, sides, flat_front=None):
    """One ring of the trunk or head: an even number of points, mirrored left to right, the front and back faces flat across. flat_front: the front is cut off
    at this y (a flat face)."""
    z, yc, w, front, back = row
    out = []
    for k in range(sides):
        t = -math.pi / 2 + (k + 0.5) * math.tau / sides
        c, s = math.cos(t), math.sin(t)
        x = w * math.copysign(abs(c) ** (2 / ROUND), c)
        y = yc + (front if s < 0 else back) * math.copysign(abs(s) ** (2 / ROUND), s)
        if flat_front is not None:
            y = max(y, flat_front)
        out.append(_cm(x, y, z))
    return out


def surface_x(rings, y, z):
    """The half width of the trunk at (y, z), 0 past its front and back."""
    z = max(rings[0][0], min(rings[-1][0], z))
    a, b = next((a, b) for a, b in zip(rings, rings[1:]) if a[0] <= z <= b[0])
    f = (z - a[0]) / (b[0] - a[0])
    _, yc, w, front, back = [p + (q - p) * f for p, q in zip(a, b)]
    u = abs(y - yc) / (front if y < yc else back)
    return w * max(0.0, 1 - u ** ROUND) ** (1 / ROUND)


def flank_x(sp, y, layer):
    """The x of a wing plate at y: every layer is a plane parallel to the flank, toeing in towards the tail, so that a plate stays flat when the wing opens."""
    w = sp["wings"]
    return w["x"] - w["toe"] * y + layer


def _normal(sp, side):
    return Vector((side, sp["wings"]["toe"], 0)).normalized()


def _loft_painted(p, bm, rings, letters):
    """Loft rings in one colour, caps included, and remember the letters on the faces so patches can be cut in."""
    p.begin()
    p.loft(bm, rings, [letters] * (len(rings) - 1), letters * 2)


def _stamp(p, bm):
    layer = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[layer] = ord(letter)
    return layer


def _cut(bm, layer, outline, letter):
    """Cut a flat outline [(x, z) in cm] into the surface as seen from the front."""
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    mid_x = sum(x for x, _ in outline) / len(outline)
    mid_z = sum(z for _, z in outline) / len(outline)
    _, normal = ps.on_surface(tree, (mid_x, 0.0, mid_z), (0, -1, 0))
    normal = Vector((normal.x, min(normal.y, -0.5), normal.z)).normalized()
    corners = []
    for x, z in outline:
        hit = tree.ray_cast(_cm(x, -100, z), Vector((0, 1, 0)))[0]
        corners.append(hit if hit is not None else _cm(x, -9, z))
    ps.emboss(bm, layer, [(corners, letter)], normal, 0.001)


def _cut_all(p, bm, patches):
    layer = _stamp(p, bm)
    for outline, letter in patches:
        _cut(bm, layer, outline, letter)
    p.queue = [chr(face[layer]) for face in bm.faces]


def mirrored_outline(outline):
    return [(-x, z) for x, z in reversed(outline)]


def _dash(z, x, hw, hh):
    """A bar of the chest's barring: a flat hexagon."""
    return [(x - hw, z), (x - hw * 0.3, z + hh), (x + hw, z), (x + hw * 0.3, z - hh)]


def _trunk_patches(sp):
    out = list(sp.get("trunk_patches", ()))
    for z, x, hw, hh, letter in sp.get("trunk_marks", ()):
        out.append((_dash(z, x, hw, hh), letter))
        if x > 0:
            out.append((mirrored_outline(_dash(z, x, hw, hh)), letter))
    return out


def _face_patches(sp):
    out = []
    for outline, letter, mirror in sp.get("face", ()):
        out.append((outline, letter))
        if mirror:
            out.append((mirrored_outline(outline), letter))
    return out


def _trunk(p, sp):
    def build(bm):
        _loft_painted(p, bm, [ring_points(r, TRUNK_SIDES) for r in sp["trunk"]], sp["trunk_letter"])
        _paint_back(p, bm, sp)
        _cut_all(p, bm, _trunk_patches(sp))
    return build


def _paint_back(p, bm, sp):
    """The back is another colour: the faces whose normal looks back or up-back."""
    bm.normal_update()
    for i, face in enumerate(bm.faces):
        c = face.calc_center_median() / CM
        yc = _ring_y(sp["trunk"], c.z)
        if c.y > yc + sp["back_from"]:
            p.queue[i] = sp["back_letter"] if (i // TRUNK_SIDES) % 3 != 1 else sp["back_block"]


def _ring_y(rings, z):
    z = max(rings[0][0], min(rings[-1][0], z))
    a, b = next((a, b) for a, b in zip(rings, rings[1:]) if a[0] <= z <= b[0])
    return a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0])


def _head(p, sp):
    def build(bm):
        _loft_painted(p, bm, [ring_points(r, HEAD_SIDES, sp["face_y"]) for r in sp["head"]], sp["head_letter"])
        bm.normal_update()
        for i, face in enumerate(bm.faces):
            c = face.calc_center_median() / CM
            if c.y > sp["head_back_y"]:
                p.queue[i] = sp["back_letter"]
        _cut_all(p, bm, _face_patches(sp))
    return build


# ---- eyes, bill, tufts ----------------------------------------------------------------------------------------------------------------------------------------
def _oval(centre, rx, rz, n, y):
    return [Vector((centre[0] + rx * math.cos(math.tau * (i + 0.5) / n), y, centre[1] + rz * math.sin(math.tau * (i + 0.5) / n))) * CM for i in range(n)]


def _eyes(p, sp):
    e, face_y = sp["eyes"], sp["face_y"]

    def build(bm):
        p.begin()
        for s in (-1, 1):
            c = (s * e["x"], e["z"])
            ring = _oval(c, e["r"] + 0.55, e["r"] + 0.55, 8, face_y + 0.3)
            rim = _oval(c, e["r"], e["r"], 8, face_y - 0.02)
            p.loft(bm, [ring, rim], [e["ring_letter"]], "  ")
            mid = _oval(c, e["r"] * 0.86, e["r"] * 0.86, 8, face_y - 0.20)
            pup = _oval(c, e["pupil"], e["pupil"], 8, face_y - 0.42)
            p.loft(bm, [rim, mid, pup], [e["letter"], e["letter"]], "  ")
            p.loft(bm, [pup, _oval(c, e["pupil"] * 0.12, e["pupil"] * 0.12, 8, face_y - 0.55)], [e["pupil_letter"]], " " + e["pupil_letter"])
            g = (s * e["x"] + 0.45, e["z"] + 0.5)
            p.loft(bm, [_oval(g, 0.36, 0.36, 4, face_y - 0.42), _oval(g, 0.20, 0.20, 4, face_y - 0.62)], [e["glint"]], " " + e["glint"])
    return build


def _box_ring(y, z, hw, hd):
    return [_cm(-hw, y, z), _cm(0, y - hd * 0.5, z + hd), _cm(hw, y, z), _cm(0, y + hd, z - hd * 0.4)]


def _bill(p, sp):
    def build(bm):
        p.begin()
        rings = [_box_ring(sp["face_y"] + y, z, hw, hd) for y, z, hw, hd in sp["bill"]]
        p.loft(bm, rings, [sp["bill_letter"]] * (len(rings) - 1), sp["bill_letter"] * 2)
    return build


def _tufts(p, sp):
    def build(bm):
        p.begin()
        for s in (-1, 1):
            rings = [[_cm(s * x + dx, y + dy, z) for dx, dy in ((-hw, 0), (0, -hd), (hw, 0), (0, hd))] for x, y, z, hw, hd in sp["tufts"]]
            p.loft(bm, rings, [sp["tuft_letter"]] * (len(rings) - 1), sp["tuft_letter"] * 2)
    return build


# ---- wings -----------------------------------------------------------------------------------------------------------------------------------------------------
def wing_joints(sp, side):
    """The folded joints of a wing (cm): the shoulder, elbow, wrist and hand tip, and each bone's folded direction."""
    y, z = sp["wings"]["shoulder"]
    layer = sp["wings"]["hinge"]
    at = [Vector((side * flank_x(sp, y, layer), y, z))]
    frames = []
    for length, (dy, dz), _ in sp["wings"]["bones"]:
        a = Vector((-side * sp["wings"]["toe"] * dy, dy, dz)).normalized()
        end = at[-1] + a * length
        end.x = side * flank_x(sp, end.y, layer)
        at.append(end)
        frames.append(a)
    return at, frames


def _plate_point(sp, side, y, z, layer, sunk):
    """A point of a plate at (y, z) on the plane of `layer`; sunk: its inner face reaches into the trunk."""
    x = flank_x(sp, y, layer)
    if y < 0:                                                           # the leading corner is drawn in against the chest, not left standing off it
        x = min(x, max(surface_x(sp["trunk"], y, z), 5.0) + layer * 0.7 + 0.6)
    if sunk:
        x = min(x, max(surface_x(sp["trunk"], y, z) - 0.6, 2.0))
    return Vector((side * x, y, z))


def _plate(p, bm, sp, side, plate):
    """One feather plate: rows of (y, z) across the side of the bird, from the leading edge to the trailing edge. bands: a letter per strip."""
    layer, rows, bands = plate["layer"], plate["rows"], plate["bands"]
    top, under = [], []
    for i, row in enumerate(rows):
        thick = PLATE * (1.0 - 0.6 * i / (len(rows) - 1))
        top.append([bm.verts.new(_plate_point(sp, side, y, z, layer + thick / 2, False) * CM) for y, z in row])
        under.append([bm.verts.new(_plate_point(sp, side, y, z, layer - thick / 2, i == 0 and plate.get("root", False)) * CM) for y, z in row])
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            for skin in (top, under):
                p.face(bm, (skin[i][j], skin[i][j + 1], skin[i + 1][j + 1], skin[i + 1][j]), bands[i])
    n, m = len(rows), len(rows[0])
    edge = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
    for (i0, j0), (i1, j1) in zip(edge, edge[1:] + edge[:1]):
        p.face(bm, (top[i0][j0], top[i1][j1], under[i1][j1], under[i0][j0]), bands[min(i0, i1, len(bands) - 1)])


def _wing_part(p, sp, side, plate):
    def build(bm):
        p.begin()
        _plate(p, bm, sp, side, plate)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return build


def open_rotations(sp, rig, side):
    """Each wing bone's local quaternion that takes the folded rest to the open wing."""
    _, frames = wing_joints(sp, side)
    out, parent = {}, Quaternion()
    suffix = "L" if side > 0 else "R"
    for name, a, (_, _, (dx, dy)) in zip(WING_BONES, frames, sp["wings"]["bones"]):
        bone = f"{name}_{suffix}"
        folded = _frame(a, _normal(sp, side))
        laid = _frame(Vector((side * dx, dy, 0)).normalized(), Vector((0, 0, 1 if name == "Wing2" else -1)))
        world = (laid @ folded.transposed()).to_quaternion()
        rest = rig.data.bones[bone].matrix_local.to_quaternion()
        out[bone] = rest.inverted() @ parent.inverted() @ world @ rest
        parent = world
    return out


def _frame(along, normal):
    """A right-handed frame: along the bone, its chord and the plate's normal, as matrix columns."""
    from mathutils import Matrix
    n = (normal - along * along.dot(normal)).normalized()
    b = n.cross(along).normalized()
    return Matrix((along, b, n)).transposed()


def wing_pose(rig, amount):
    """Open the wings: 0 folded (the rest pose), 1 spread."""
    for bone, quat in json.loads(rig["open_pose"]).items():
        b = rig.pose.bones[bone]
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = Quaternion().slerp(Quaternion(quat), amount)


# ---- tail, legs, toes ------------------------------------------------------------------------------------------------------------------------------------------
def _tail_part(p, sp, feather):
    base, tip = Vector((0, *sp["tail"]["base"])), Vector((0, *sp["tail"]["tip"]))
    along = tip - base
    up = Vector((0, -along.z, along.y)).normalized()                    # the tail's upper face looks up and back
    if up.z < 0:
        up.negate()

    def build(bm):
        p.begin()
        rows = []
        for t, share in ((0.0, 0.7), (0.4, 0.95), (0.75, 1.0), (1.0, 0.62)):
            c = base + along * t + up * feather["layer"] + Vector((feather["x"] * (0.4 + 0.6 * t), 0, 0))
            half = feather["width"] / 2 * share
            thick = up * (2.6 - 1.8 * t)
            rows.append([(c + Vector((-half, 0, 0)) + thick * 0.4) * CM, (c + Vector((half, 0, 0)) + thick * 0.4) * CM,
                         (c + Vector((half, 0, 0)) - thick) * CM, (c + Vector((-half, 0, 0)) - thick) * CM])
        p.loft(bm, rows, list(feather["bands"]), feather["bands"][0] + feather["bands"][-1])
    return build


def _round_ring(c, r, n=6):
    return [_cm(c[0] + r * math.cos(math.tau * (i + 0.5) / n), c[1] + r * math.sin(math.tau * (i + 0.5) / n), c[2]) for i in range(n)]


def _leg(p, sp, side):
    g = sp["legs"]

    def build(bm):
        p.begin()
        x, r = side * g["x"], g["radius"]
        rings = [_round_ring((x * 0.9, 0.4, g["top"]), r * 1.2), _round_ring((x, 0.2, g["top"] * 0.55), r), _round_ring((x, 0.0, 3.0), r * 0.8), _round_ring((x, -0.2, g["foot_z"]), r * 0.68)]
        p.loft(bm, rings, [g["letter"]] * 3, g["letter"] * 2)
    return build


def _toe(p, sp, side, toe):
    g = sp["legs"]
    _, angle, length = toe
    a = math.radians(angle)

    def build(bm):
        p.begin()
        d = Vector((side * math.sin(a), -math.cos(a), 0))
        across = Vector((-d.y, d.x, 0))
        root = Vector((side * g["x"], 0.0, g["foot_z"]))
        stations = ((0.0, g["foot_z"], 0.85), (length, 0.75, 0.55))
        rings = []
        for along, z, w in stations:
            c = root + d * along
            c.z = z
            rings.append([(c + across * w) * CM, (c + Vector((0, 0, w * 0.9))) * CM, (c - across * w) * CM, (c - Vector((0, 0, w * 0.75))) * CM])
        p.loft(bm, rings, [g["toe_letter"]], " " + g["toe_letter"])
        end = root + d * length
        nail = root + d * (length + g["talon"])
        claw = [[(end + across * 0.4) * CM, _cm(end.x, end.y, 1.15), (end - across * 0.4) * CM, _cm(end.x, end.y, 0.4)],
                [_cm(nail.x, nail.y, 0.05) + across * s * CM * 0.04 + Vector((0, 0, dz * CM)) for s, dz in ((1, 0.02), (0, 0.04), (-1, 0.02), (0, -0.05))]]
        p.loft(bm, claw, [g["claw_letter"]], " " + g["claw_letter"])
    return build


# ---- the whole bird --------------------------------------------------------------------------------------------------------------------------------------------
def skeleton(sp):
    """Bone positions in metres (the left side; quadruped_rig mirrors the _L ones)."""
    at, _ = wing_joints(sp, 1)
    hand_end = at[3]
    g, tail = sp["legs"], sp["tail"]
    base, tip = Vector((0, *tail["base"])), Vector((0, *tail["tip"]))
    mid = base.lerp(tip, 0.5)
    x = g["x"]
    bones = {"Root": ((0, 0, 0), (0, -3, 0)), "Hips": sp["spine"][0], "Spine": sp["spine"][1], "Neck": sp["spine"][2], "Head": sp["spine"][3],
             "Wing1_L": (at[0], at[1]), "Wing2_L": (at[1], at[2]), "Wing3_L": (at[2], hand_end),
             "Tail": (base, mid), "TailL": (base + Vector((2, 0, 0)), mid + Vector((2.6, 0, 0))), "TailR": (base + Vector((-2, 0, 0)), mid + Vector((-2.6, 0, 0))),
             "LegUpper_L": ((x * 0.9, 0.4, g["top"]), (x, 0.1, g["top"] * 0.55)), "LegLower_L": ((x, 0.1, g["top"] * 0.55), (x, -0.2, g["foot_z"])),
             "Foot_L": ((x, -0.2, g["foot_z"]), (x, -1.2, g["foot_z"] - 0.3)), "Toes_L": ((x, -0.8, g["foot_z"]), (x, -4.6, 0.7)), "HindToes_L": ((x, 0.8, g["foot_z"]), (x, 4.6, 0.7))}
    return {name: (Vector(h) * CM, Vector(t) * CM) for name, (h, t) in bones.items()}


def _part(name, p, build, coll, weights):
    """One mesh part, painted from the painter's letters and weighted by `weights(z in cm) -> {bone: weight}` or one bone's name."""
    bm = bmesh.new()
    build(bm)
    obj = common.new_mesh_object(name, bm, coll, "paint_white")
    common.paint_faces(obj, p.next)
    groups = {}
    for v in obj.data.vertices:
        share = {weights: 1.0} if isinstance(weights, str) else weights(v.co.z / CM)
        for bone, w in share.items():
            if w > 0:
                group = groups.get(bone) or obj.vertex_groups.new(name=bone)
                groups[bone] = group
                group.add([v.index], w, "REPLACE")
    return obj


def _trunk_weights(sp):
    lo, mid, hi = sp["blend"]

    def share(z):
        if z <= mid:
            f = max(0.0, min(1.0, (z - lo) / (mid - lo)))
            return {"Hips": 1 - f, "Spine": f}
        f = max(0.0, min(1.0, (z - mid) / (hi - mid)))
        return {"Spine": 1 - f, "Neck": f}
    return share


def _leg_weights(sp, side):
    split, s = sp["legs"]["top"] * 0.55, "L" if side > 0 else "R"
    return lambda z: {f"LegUpper_{s}": 1.0} if z > split else {f"LegLower_{s}": 1.0}


def _parts(p, sp, coll, name):
    parts = [_part(f"{name}_body", p, _trunk(p, sp), coll, _trunk_weights(sp)),
             _part(f"{name}_head", p, _head(p, sp), coll, "Head"), _part(f"{name}_eyes", p, _eyes(p, sp), coll, "Head"),
             _part(f"{name}_bill", p, _bill(p, sp), coll, "Head"), _part(f"{name}_tufts", p, _tufts(p, sp), coll, "Head")]
    for side, s in ((1, "L"), (-1, "R")):
        for i, plate in enumerate(sp["wings"]["plates"]):
            parts.append(_part(f"{name}_wing{i}_{s}", p, _wing_part(p, sp, side, plate), coll, f"{plate['bone']}_{s}"))
        parts.append(_part(f"{name}_leg_{s}", p, _leg(p, sp, side), coll, _leg_weights(sp, side)))
        for i, toe in enumerate(sp["legs"]["toes"]):
            parts.append(_part(f"{name}_toe{i}_{s}", p, _toe(p, sp, side, toe), coll, f"{toe[0]}_{s}"))
    for i, feather in enumerate(sp["tail"]["feathers"]):
        parts.append(_part(f"{name}_tail{i}", p, _tail_part(p, sp, feather), coll, feather["bone"]))
    return parts


def build(sp):
    """Build the bird; returns (mesh object, rig object, collection). Exports nothing."""
    name = f"GN_{sp['name']}"
    common.setup_scene()
    coll = common.fresh_collection(name)
    rig = quadruped_rig.build(f"{name}_Rig", skeleton(sp), coll, HIERARCHY)
    p = ps.Painter(sp["colours"])
    mesh = common.join(_parts(p, sp, coll, name), name)
    quadruped_rig.bind(mesh, rig)
    bpy.context.view_layer.update()
    opened = {}
    for side in (1, -1):
        opened.update(open_rotations(sp, rig, side))
    rig["open_pose"] = json.dumps({bone: list(q) for bone, q in opened.items()})
    return mesh, rig, coll
