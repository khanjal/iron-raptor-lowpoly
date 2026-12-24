"""The shared bird builder: a perched bird on a rig of its own, from a species dict in centimetres (birds_forest.py).

    build(species)          -> (mesh object, rig object, collection), folded at rest
    wing_pose(rig, amount)  -> the wings from folded (0) to open (1)
    showing(mesh, names)    -> how many vertices of the named bones stand outside the trunk, in the current pose

The bird faces -Y, its feet on z = 0, the origin midway between them. The trunk and neck are one skin weighted to Hips, Spine and Neck, its top ring a ragged collar; the
head is a part of its own whose lower rim is round about the turning axis and sunk in the collar, so it can turn a long way without a gap or a spike.

Each side has two wings in the one mesh:
    folded  a closed shield on the flank (bone WingFold, a child of Spine), shown at rest
    open    one closed wing on Wing1 > Wing2 > Wing3. At rest it is drawn at 1/SCALE size, bones and all, inside the trunk, so nothing of it shows; wing_pose scales
            Wing1 up as the shield shrinks into the body.

A species dict (all sizes cm; letters are keys of "colours"):
    name, colours
    profile    rows (z, y centre, half width, front depth, back depth), bottom to top: the trunk's shape
    bars       (z, height, zigzag, broken columns) per row of barring; bib_z, collar_z: (z, zigzag)
    head       rows like profile; face_from: the rings above this height get a flat face at face_y; face: (outline [(x, z)], letter, mirrored) cut into it
    eyes       {"x", "z", "r", "pupil"}; bill: rings (y from the face, z, half width, half depth); tufts: stations (x, y, z, half width, half depth)
    shield     the folded wing's rows (z, front angle, back angle, lift, notch, letter of the stretch below it); shield_tip: (x, y, z)
    wing       pivot (x, y, z), stations (x, leading y, trailing y, thickness), fingers (base leading y, base trailing y, tip x, tip y), bones (elbow, wrist, tip),
               swept: per bone (yaw, droop, roll) in degrees
    tail       base (y, z), tip (y, z), widths (root, end), letters (one per stretch)
    legs       x, rings (z, y, radius), toes: (bone, angle from forward in degrees, length)
    spine      the four bone lines (Hips, Spine, Neck, Head)
    body_y     how far everything above the legs is moved along Y, so that the feet stand under the body
"""

import json
import math

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

import common
import pet_shapes as ps
import quadruped_rig

CM = 0.01
ROUND = 2.2                              # the rings' superellipse power
# the trunk's points round its axis (degrees; -90 is the front): mirrored, with a flat facet at the front and at the back
TRUNK_ANGLES = (-78, -52, -24, 8, 44, 76, 104, 136, 172, 204, 232, 258)
HEAD_ANGLES = tuple(range(-75, 285, 30))
FRONT_COLUMNS, BACK_COLUMNS = (11, 0, 10, 1, 9), (3, 4, 5, 6, 7)
FRONT_HEAD = (11, 0, 1, 10, 9)
SHOULDER_COLUMNS = (2, 8)                # the trunk's sides: the back's colour comes round to them above the folded wing
FLAT_HALF = ((0.36, 0.0), (0.76, 0.6), (0.98, None), (1.0, None), (0.78, None), (0.30, None))          # a flat face's x shares and how far back of face_y the point is
SIDE_BACK = ((-0.45, 0.0), (0.0, 0.15), (0.0, 0.72), (0.0, 0.98))                                       # the flat ring's side points: shares of (front, back)
SCALE = 10.0                             # the hidden open wing is drawn at 1/SCALE
SWAP, FULL, SHIELD_SMALL, WING_START = 0.1, 0.35, 0.6, 0.65          # wing_pose: the amounts where the swap ends and the wing is full size, and the sizes on the way
FINGER_DROP, FINGER_STEP = -0.2, 0.3        # how far (cm) the first primary lies under the hand, and each under the one before it: no two sheets in one plane
WING_BONES = ("Wing1", "Wing2", "Wing3")
TRUNK_BONES = ("Hips", "Spine", "Neck")
SHIELD_SHARES = (0.0, 0.18, 0.40, 0.62, 0.82, 1.0)                    # across the shield, front to back
SHIELD_LIFT = (-0.6, 0.9, 1.0, 1.0, 0.8, 0.2)                        # the front edge sinks into the breast's feathers
NOTCH = (0, -1, 1, -1, 1, 0)

HIERARCHY = {"Root": None, "Hips": "Root", "Spine": "Hips", "Neck": "Spine", "Head": "Neck", "WingFold_L": "Spine", "Wing1_L": "Spine", "Wing2_L": "Wing1_L", "Wing3_L": "Wing2_L",
             "Tail": "Hips", "TailL": "Tail", "TailR": "Tail", "LegUpper_L": "Hips", "LegLower_L": "LegUpper_L", "Foot_L": "LegLower_L", "Toes_L": "Foot_L", "HindToes_L": "Foot_L"}


def _cm(*v):
    return Vector(v) * CM


# ---- rings, the trunk and the head -----------------------------------------------------------------------------------------------------------------------------
def profile(rows, z):
    """(y centre, half width, front depth, back depth) at height z of a part's rows."""
    z = max(rows[0][0], min(rows[-1][0], z))
    a, b = next((a, b) for a, b in zip(rows, rows[1:]) if a[0] <= z <= b[0])
    f = (z - a[0]) / (b[0] - a[0])
    return tuple(p + (q - p) * f for p, q in zip(a[1:], b[1:]))


def round_point(shape, angle):
    """(x, y) of a rounded ring at an angle: shape = (y centre, half width, front, back)."""
    yc, w, front, back = shape
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    x = w * math.copysign(abs(c) ** (2 / ROUND), c)
    return x, yc + (front if s < 0 else back) * math.copysign(abs(s) ** (2 / ROUND), s)


def flat_ring(shape, face_y):
    """The (x, y) points of a head ring with a flat face: the front flat across at face_y, the back of the head round."""
    yc, w, front, back = shape
    half = []
    for k, (share, step) in enumerate(FLAT_HALF):
        if step is None:
            of_front, of_back = SIDE_BACK[k - 2]
            y = yc + of_front * front + of_back * back
        else:
            y = max(face_y + step, yc - front * (1.0 - 0.12 * k))
        half.append((share * w, y))
    return half + [(-x, y) for x, y in reversed(half)]


def _trunk_rings(sp):
    """(z, zigzag, width share) of every trunk ring, bottom to top, and the kind of each stretch between them: "plain", "bib" or the row of barring's broken columns.
    The last ring turns in under the head, so that the trunk's top is a flat face inside it."""
    rings = [(z, 0.0) for z in sp["trunk_ends"]]
    kinds = ["plain"] * len(rings)
    for z, height, zig, gaps in sp["bars"]:
        rings += [(z - height / 2, zig), (z + height / 2, zig)]
        kinds += [gaps, "plain"]
    kinds[-1] = "plain"
    rings += [sp["bib_z"], sp["collar_z"]]
    kinds += ["bib", "bib"]
    inner_z, share = sp["collar_in"]
    return [*((z, zig, 1.0) for z, zig in rings), (inner_z, 0.0, share)], kinds


def _trunk_ring(sp, z, zig, share):
    out, axis = [], profile(sp["profile"], z)[0]
    for j, angle in enumerate(TRUNK_ANGLES):
        h = z + zig * (-1) ** min(j, len(TRUNK_ANGLES) - 1 - j)
        x, y = round_point(profile(sp["profile"], h), angle)
        out.append(_cm(x * share, axis + (y - axis) * share, h))
    return out


def _trunk_letter(sp, kind, i, j):
    if j in BACK_COLUMNS:
        return sp["back_block"] if (i, min(j, 10 - j)) in sp["blocks"] else sp["back_letter"]
    if kind == "bib" and j in SHOULDER_COLUMNS:
        return sp["back_letter"]
    if kind == "bib" and j in FRONT_COLUMNS:
        return sp["bib_letter"]
    if isinstance(kind, tuple) and j not in kind:
        return sp["bar_letter"]
    return sp["trunk_letter"]


def _trunk(p, sp):
    def build(bm):
        p.begin()
        rings, kinds = _trunk_rings(sp)
        rows = ["".join(_trunk_letter(sp, kind, i, j) for j in range(len(TRUNK_ANGLES))) for i, kind in enumerate(kinds)]
        p.loft(bm, [_trunk_ring(sp, *ring) for ring in rings], rows, sp["trunk_letter"] + sp["back_letter"])
    return build


def _head_letter(sp, z, j):
    """The colour of column j of the head's stretch from height z, before the back's colour is cut in (_cut_back)."""
    return sp["bib_letter"] if z < sp["face_from"] and j in FRONT_HEAD else sp["head_letter"]


def _head_rings(sp):
    out = []
    for z, *shape in sp["head"]:
        flat = z >= sp["face_from"]
        points = flat_ring(shape, sp["face_y"]) if flat else [round_point(shape, a) for a in HEAD_ANGLES]
        out.append([_cm(x, y, z) for x, y in points])
    return out


def _cut_back(p, bm, sp):
    """The back's colour over everything of the head behind a slanting plane (sp["head_edge"]: two points (y, z) of it in the side view): one clean edge."""
    (y0, z0), (y1, z1) = sp["head_edge"]
    at, normal = _cm(0, y0, z0), Vector((0, z0 - z1, y1 - y0)).normalized()
    if normal.y < 0:
        normal.negate()
    layer = bm.faces.layers.int.new("back")
    for face, letter in zip(bm.faces, p.queue):
        face[layer] = ord(letter)
    bmesh.ops.bisect_plane(bm, geom=[*bm.faces, *bm.edges, *bm.verts], plane_co=at, plane_no=normal, dist=0.0005)
    for face in bm.faces:
        if (face.calc_center_median() - at).dot(normal) > 0:
            face[layer] = ord(sp["back_letter"])
    p.queue = [chr(face[layer]) for face in bm.faces]
    bm.faces.layers.int.remove(layer)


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
    layer = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[layer] = ord(letter)
    for outline, letter in patches:
        _cut(bm, layer, outline, letter)
    p.queue = [chr(face[layer]) for face in bm.faces]


def mirrored_outline(outline):
    return [(-x, z) for x, z in reversed(outline)]


def _face_patches(sp):
    out = []
    for outline, letter, mirror in sp.get("face", ()):
        out.append((outline, letter))
        if mirror:
            out.append((mirrored_outline(outline), letter))
    return out


def _head(p, sp):
    def build(bm):
        p.begin()
        rows = ["".join(_head_letter(sp, z, j) for j in range(len(HEAD_ANGLES))) for z, *_ in sp["head"][:-1]]
        p.loft(bm, _head_rings(sp), rows, sp["head_letter"] + sp["back_letter"])
        _cut_back(p, bm, sp)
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
            ring = _oval(c, e["r"] + e["rim"], e["r"] + e["rim"], 8, face_y + 0.3)
            rim = _oval(c, e["r"], e["r"], 8, face_y - 0.05)
            p.loft(bm, [ring, rim], [e["ring_letter"]], "  ")
            pup = _oval(c, e["pupil"], e["pupil"], 8, face_y - 0.40)
            p.loft(bm, [rim, pup], [e["letter"]], " " + e["pupil_letter"])
            g = (s * e["x"] + 0.45, e["z"] + 0.5)
            p.loft(bm, [_oval(g, 0.38, 0.38, 4, face_y - 0.45), _oval(g, 0.22, 0.22, 4, face_y - 0.68)], [e["glint"]], " " + e["glint"])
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
    """Thick wedges of three facets: the inner one dark."""
    def build(bm):
        first = len(bm.faces)
        p.begin()
        for s in (-1, 1):
            rings = [[_cm(s * (x - hw), y + hd * 0.3, z), _cm(s * x, y - hd, z), _cm(s * (x + hw), y + hd * 0.3, z)] for x, y, z, hw, hd in sp["tufts"]]
            p.loft(bm, rings, [sp["tuft_letters"]] * (len(rings) - 1), sp["tuft_letters"][1] * 2)
        bm.faces.ensure_lookup_table()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[first:])
    return build


# ---- the folded wing: a shield on the flank -------------------------------------------------------------------------------------------------------------------
def _radius(sp, z, angle):
    """How far the trunk's surface is from its axis at height z, in the direction `angle`."""
    z = max(sp["profile"][1][0], min(sp["collar_z"][0], z))
    shape = profile(sp["profile"], z)
    yc = shape[0]
    ring = [Vector(round_point(shape, a)) - Vector((0, yc)) for a in TRUNK_ANGLES]
    d = Vector((math.cos(math.radians(angle)), math.sin(math.radians(angle))))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        edge = b - a
        across = d.x * edge.y - d.y * edge.x
        if abs(across) < 1e-9:
            continue
        along = (a.x * edge.y - a.y * edge.x) / across
        share = (a.x * d.y - a.y * d.x) / across
        if along > 0 and -1e-6 <= share <= 1 + 1e-6:
            return along
    return shape[1]


def _flank(sp, side, z, angle, lift):
    """The point `lift` cm outside the trunk's surface at (z, angle)."""
    r = _radius(sp, z, angle) + lift
    yc = profile(sp["profile"], z)[0]
    return Vector((side * r * math.cos(math.radians(angle)), yc + r * math.sin(math.radians(angle)), z))


def _shield_rows(sp, bm, side):
    """The outer sheet's rows and the inner sheet's (its front and back edges only), top to bottom."""
    outer, inner = [], []
    for z, front, back, lift, notch, _ in sp["shield"]:
        angles = [front + (back - front) * s for s in SHIELD_SHARES]
        outer.append([bm.verts.new(_flank(sp, side, z + notch * NOTCH[k], a, lift * SHIELD_LIFT[k]) * CM) for k, a in enumerate(angles)])
        # below the trunk the shield has nothing to sink into: its inner face follows its outer one
        under = -0.6 if z > sp["shield_free"] else lift - 1.0
        inner.append([bm.verts.new(_flank(sp, side, z, a, under) * CM) for a in (front, back)])
    return outer, inner


def _shield(p, sp, side):
    def build(bm):
        p.begin()
        outer, inner = _shield_rows(sp, bm, side)
        x, y, z = sp["shield_tip"]
        tip = bm.verts.new(_cm(side * x, y, z))
        for i in range(len(outer) - 1):
            a, b, ia, ib, letter = outer[i], outer[i + 1], inner[i], inner[i + 1], sp["shield"][i][5]
            for k in range(len(SHIELD_SHARES) - 1):
                p.face(bm, (a[k], a[k + 1], b[k + 1], b[k]), letter)
            p.face(bm, (ia[0], ia[1], ib[1], ib[0]), letter)
            p.face(bm, (a[0], b[0], ib[0], ia[0]), letter)
            p.face(bm, (a[-1], ia[1], ib[1], b[-1]), letter)
        last, low, letter = outer[-1], inner[-1], sp["shield"][-1][5]
        for k in range(len(SHIELD_SHARES) - 1):
            p.face(bm, (last[k], last[k + 1], tip), letter)
        p.face(bm, (low[0], low[1], tip), letter)
        p.face(bm, (last[0], tip, low[0]), letter)
        p.face(bm, (last[-1], low[1], tip), letter)
        p.face(bm, (inner[0][0], *outer[0], inner[0][1]), sp["shield"][0][5])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return build


# ---- the open wing -----------------------------------------------------------------------------------------------------------------------------------------------
def _hidden(sp, side, x, y, z):
    """A point of the open wing (drawn full size, left side) where it rests: shrunk about the pivot, inside the trunk."""
    pivot = Vector(sp["wing"]["pivot"])
    q = pivot + (Vector((x, y, z)) - pivot) / SCALE
    return Vector((side * q.x, q.y, q.z)) * CM


def _wing_z(sp, x):
    return sp["wing"]["pivot"][2] + 0.07 * (x - sp["wing"]["pivot"][0])


def _sheet_ring(sp, bm, side, station):
    """One chord of the wing: the leading edge, two points over and under, and the trailing edge; arched by the station's camber."""
    x, lead, trail, thick = station
    z, chord, arch = _wing_z(sp, x), trail - lead, thick * sp["wing"]["camber"]
    at = [(lead, 0.0), (lead + chord * 0.30, arch + thick * 0.55), (lead + chord * 0.62, arch * 0.75 + thick * 0.45), (trail, -0.1),
          (lead + chord * 0.62, arch * 0.75 - thick * 0.35), (lead + chord * 0.30, arch - thick * 0.45)]
    return [bm.verts.new(_hidden(sp, side, x, y, z + dz)) for y, dz in at]


def _sheet_letters(sp, i):
    """The colours of stretch i: the upper coverts, the greater coverts, the flight feathers; then the three beneath."""
    w = sp["wing"]
    return w["upper"][i] + w["lower"][i]


def _sheet(p, sp, bm, side):
    stations = sp["wing"]["stations"]
    rings = [_sheet_ring(sp, bm, side, s) for s in stations]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        (x0, _, t0, _), (x1, _, t1, _) = stations[i], stations[i + 1]
        letters = _sheet_letters(sp, i)
        mid_x = (x0 + x1) / 2
        mid = bm.verts.new(_hidden(sp, side, mid_x, (t0 + t1) / 2 + sp["wing"]["scallop"], _wing_z(sp, mid_x) - 0.1))           # a point of the scalloped edge
        # both sheets are split along the same lines, so that the lower one never comes through the upper one
        for over, (j1, j2) in enumerate(((1, 2), (5, 4))):
            for triangle, letter in (((a[0], a[j1], b[j1]), 0), ((a[0], b[j1], b[0]), 0), ((a[j1], a[j2], b[j2]), 1), ((a[j1], b[j2], b[j1]), 1),
                                     ((a[j2], a[3], mid), 2), ((a[j2], mid, b[j2]), 2), ((b[j2], mid, b[3]), 2)):
                p.face(bm, triangle, letters[3 * over + letter])
    p.face(bm, rings[0][::-1], sp["wing"]["upper"][0][0])
    p.face(bm, rings[-1], sp["wing"]["upper"][-1][0])


def _finger(p, sp, bm, side, n, finger):
    """One primary's tip, a thin blade: a low ridge above, flat beneath."""
    lead, trail, tx, ty = finger
    bx, middle = sp["wing"]["finger_base"], (lead + trail) / 2

    _, hand_lead, hand_trail, thick = sp["wing"]["stations"][-2]

    def at(x, y, dz):
        across = min(1.0, max(0.0, (y - hand_lead) / (hand_trail - hand_lead)))
        arch = thick * sp["wing"]["camber"] * (1.0 - abs(across - 0.45) / 0.55) * max(0.0, (tx - x) / (tx - bx))            # as the sheet it grows from
        return bm.verts.new(_hidden(sp, side, x, y, _wing_z(sp, x) + arch - FINGER_DROP - FINGER_STEP * n + dz))

    reach = bx + (tx - bx) * 0.62
    shift = (ty - middle) * 0.62
    ring = [at(bx, lead, 0), at(reach, lead + shift + 0.3, 0), at(tx, ty, 0), at(reach, trail + shift - 0.9, 0), at(bx, trail, 0)]
    upper = at(bx + (tx - bx) * 0.4, middle + shift * 0.6, 0.5)
    letter_up, letter_down = sp["wing"]["finger_letters"]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.face(bm, (upper, a, b), letter_up[n % len(letter_up)])
    p.face(bm, ring[::-1], letter_down)                                   # beneath: one face


def _open_wing(p, sp, side):
    def build(bm):
        p.begin()
        _sheet(p, sp, bm, side)
        for n, finger in enumerate(sp["wing"]["fingers"]):
            _finger(p, sp, bm, side, n, finger)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return build


def _wing_weights(sp, side):
    """Weights by how far out along the full-size wing a point is."""
    px = sp["wing"]["pivot"][0]
    (a0, a1), (b0, b1) = sp["wing"]["blend"]
    s = "L" if side > 0 else "R"

    def share(co):
        x = px + (abs(co.x) / CM - px) * SCALE
        first, second = min(1.0, max(0.0, (x - a0) / (a1 - a0))), min(1.0, max(0.0, (x - b0) / (b1 - b0)))
        return {f"Wing1_{s}": 1 - first, f"Wing2_{s}": first * (1 - second), f"Wing3_{s}": second}
    return share


def _turns(side, yaw, droop, roll):
    """The armature-space turn of a wing bone: rolled about the span, then drooped, then swept back."""
    return Matrix.Rotation(math.radians(side * yaw), 3, "Z") @ Matrix.Rotation(math.radians(side * droop), 3, "Y") @ Matrix.Rotation(math.radians(roll), 3, "X")


def swept_rotations(sp, rig, side):
    """Each wing bone's local quaternion that takes the spread wing (the rest's shape) to the swept, half folded one."""
    out, parent = {}, Quaternion()
    s = "L" if side > 0 else "R"
    for name, angles in zip(WING_BONES, sp["wing"]["swept"]):
        bone = f"{name}_{s}"
        world = _turns(side, *angles).to_quaternion()
        rest = rig.data.bones[bone].matrix_local.to_quaternion()
        out[bone] = rest.inverted() @ parent.inverted() @ world @ rest
        parent = world
    return out


def _wing_state(amount):
    """(Wing1's scale, the shield's scale, how far the wing is swept) at an amount of opening. The swap from shield to wing is quick (0 to SWAP); the wing
    then grows to full size and unrolls."""
    a = min(max(amount, 0.0), 1.0)
    swap = min(a / SWAP, 1.0)
    start = SCALE * WING_START
    grown = min(max((a - SWAP) / (FULL - SWAP), 0.0), 1.0)
    wing = 1.0 + (start - 1.0) * swap + (SCALE - start) * grown
    sweep = swap if a <= FULL else 1.0 - (a - FULL) / (1.0 - FULL)
    return wing, 1.0 - (1.0 - SHIELD_SMALL) * swap, sweep


def wing_pose(rig, amount):
    """Open the wings: 0 folded (the rest pose), 1 spread."""
    wing, shield, sweep = _wing_state(amount)
    for bone, quat in json.loads(rig["swept_pose"]).items():
        b = rig.pose.bones[bone]
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = Quaternion().slerp(Quaternion(quat), sweep)
    for s in ("L", "R"):
        rig.pose.bones[f"Wing1_{s}"].scale = (wing,) * 3
        rig.pose.bones[f"WingFold_{s}"].scale = (shield,) * 3


# ---- what shows --------------------------------------------------------------------------------------------------------------------------------------------------
def _inside(tree, q):
    """Whether q is inside the closed surface: an odd number of crossings on the way out."""
    way, hits, at = Vector((0.0123, 0.0317, 1.0)).normalized(), 0, q
    while True:
        found = tree.ray_cast(at, way)[0]
        if found is None:
            return hits % 2 == 1
        hits += 1
        at = found + way * 1e-5


def showing(mesh, names):
    """How many vertices weighted to the named bones stand outside the trunk, in the current pose."""
    bpy.context.view_layer.update()
    ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    moved = [v.co.copy() for v in ev.to_mesh().vertices]
    groups = {g.index: g.name for g in mesh.vertex_groups}
    of = [{groups[g.group] for g in v.groups if g.weight > 0} for v in mesh.data.vertices]
    trunk = [tuple(f.vertices) for f in mesh.data.polygons if all(of[i] <= set(TRUNK_BONES) for i in f.vertices)]
    tree = BVHTree.FromPolygons(moved, trunk)
    return sum(1 for i, bones in enumerate(of) if bones & set(names) and not _inside(tree, moved[i]))


# ---- tail, legs, toes ------------------------------------------------------------------------------------------------------------------------------------------
def _tail_part(p, sp):
    """One fan with thickness, widening to its end, barred."""
    t = sp["tail"]
    base, tip = Vector((0, *t["base"])), Vector((0, *t["tip"]))
    along = tip - base
    up = Vector((0, -along.z, along.y)).normalized()                    # the tail's upper face looks up and back
    if up.z < 0:
        up.negate()

    def build(bm):
        p.begin()
        rings, n = [], len(t["letters"])
        for i in range(n + 1):
            f = i / n
            c = base + along * f
            half = (t["widths"][0] + (t["widths"][1] - t["widths"][0]) * f) / 2
            side = up * (t["thick"][0] + (t["thick"][1] - t["thick"][0]) * f) / 2
            rings.append([(c + Vector((x * half, 0, 0)) + d) * CM for x, d in ((-1, side), (1, side), (1, -side), (-1, -side))])
        p.loft(bm, rings, list(t["letters"]), t["letters"][0] + t["letters"][-1])
    return build


def _round_ring(c, r, n=5):
    return [_cm(c[0] + r * math.cos(math.tau * (i + 0.25) / n), c[1] + r * math.sin(math.tau * (i + 0.25) / n), c[2]) for i in range(n)]


def _leg(p, sp, side):
    g = sp["legs"]

    def build(bm):
        p.begin()
        rings = [_round_ring((side * x, y, z), r) for x, y, z, r in g["rings"]]
        p.loft(bm, rings, [g["letter"]] * (len(rings) - 1), g["letter"] * 2)
    return build


def _toe(p, sp, side, toe):
    g = sp["legs"]
    _, angle, length = toe
    a = math.radians(angle)

    def build(bm):
        p.begin()
        d = Vector((side * math.sin(a), -math.cos(a), 0))
        across = Vector((-d.y, d.x, 0))
        root = Vector((side * g["foot_x"], 0.0, 0.0))
        rings = []
        for along, z, w in ((0.0, 1.3, 1.0), (length, 0.7, 0.6)):
            c = root + d * along + Vector((0, 0, z))
            rings.append([(c + across * w - Vector((0, 0, w * 0.6))) * CM, (c + Vector((0, 0, w * 0.8))) * CM, (c - across * w - Vector((0, 0, w * 0.6))) * CM])
        p.loft(bm, rings, [g["toe_letter"]], " " + g["toe_letter"])
        end, nail = root + d * length, root + d * (length + g["talon"])
        claw = [(end + across * 0.4) * CM, _cm(end.x, end.y, 1.15), (end - across * 0.4) * CM]
        low, point = _cm(end.x, end.y, 0.35), _cm(nail.x, nail.y, 0.0)
        verts = [bm.verts.new(q) for q in (*claw, low, point)]
        for i in range(4):
            p.face(bm, (verts[i], verts[(i + 1) % 4], verts[4]), g["claw_letter"])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return build


# ---- the whole bird --------------------------------------------------------------------------------------------------------------------------------------------
def _wing_bones(sp):
    """The open wing's bones (left), at rest."""
    w = sp["wing"]
    joints = [Vector(w["pivot"]), *(Vector((x, y, _wing_z(sp, x))) for x, y in w["bones"])]
    at = [_hidden(sp, 1, *q) for q in joints]
    return {f"{name}_L": (at[i], at[i + 1]) for i, name in enumerate(WING_BONES)}


def skeleton(sp):
    """Bone positions in metres (the left side; quadruped_rig mirrors the _L ones)."""
    g, tail = sp["legs"], sp["tail"]
    base, tip = Vector((0, *tail["base"])), Vector((0, *tail["tip"]))
    mid = base.lerp(tip, 0.5)
    x, foot = g["foot_x"], g["rings"][-1][2]
    knee = (x, 0.1, g["knee"])
    bones = {"Root": ((0, 0, 0), (0, -3, 0)), "Hips": sp["spine"][0], "Spine": sp["spine"][1], "Neck": sp["spine"][2], "Head": sp["spine"][3],
             "WingFold_L": (sp["shield_pivot"], (sp["shield_pivot"][0], sp["shield_pivot"][1], sp["shield_pivot"][2] - 6)),
             "Tail": (base, mid), "TailL": (base + Vector((2, 0, 0)), mid + Vector((2.6, 0, 0))), "TailR": (base + Vector((-2, 0, 0)), mid + Vector((-2.6, 0, 0))),
             "LegUpper_L": ((x * 0.9, 0.5, g["rings"][0][2]), knee), "LegLower_L": (knee, (x, -0.2, foot)),
             "Foot_L": ((x, -0.2, foot), (x, -1.2, foot - 0.3)), "Toes_L": ((x, -0.8, 1.4), (x, -4.6, 0.7)), "HindToes_L": ((x, 0.8, 1.4), (x, 4.6, 0.7))}
    out = {name: (Vector(h) * CM, Vector(t) * CM) for name, (h, t) in bones.items()}
    out.update(_wing_bones(sp))
    move = Vector((0, sp["body_y"], 0)) * CM
    return {name: (h, t) if name.startswith(("Root", "Leg", "Foot", "Toes", "HindToes")) else (h + move, t + move) for name, (h, t) in out.items()}


def _part(name, p, build, coll, weights):
    """One mesh part, painted from the painter's letters and weighted by `weights(co) -> {bone: weight}` or one bone's name."""
    bm = bmesh.new()
    build(bm)
    obj = common.new_mesh_object(name, bm, coll, "paint_white")
    common.paint_faces(obj, p.next)
    groups = {}
    for v in obj.data.vertices:
        share = {weights: 1.0} if isinstance(weights, str) else weights(v.co)
        for bone, w in share.items():
            if w > 0:
                group = groups.get(bone) or obj.vertex_groups.new(name=bone)
                groups[bone] = group
                group.add([v.index], w, "REPLACE")
    return obj


def _ramp(z, lo, hi):
    return max(0.0, min(1.0, (z - lo) / (hi - lo)))


def _trunk_weights(sp):
    lo, mid, neck, top = sp["blend"]

    def share(co):
        z = co.z / CM
        if z <= mid:
            f = _ramp(z, lo, mid)
            return {"Hips": 1 - f, "Spine": f}
        f = _ramp(z, neck, top)
        return {"Spine": 1 - f, "Neck": f}
    return share


def _leg_weights(sp, side):
    split, s = sp["legs"]["knee"] * CM, "L" if side > 0 else "R"
    return lambda co: {f"LegUpper_{s}": 1.0} if co.z > split else {f"LegLower_{s}": 1.0}


def _tail_weights(co):
    return {"TailL" if co.x > 0 else "TailR": 1.0}


def _moved(obj, y):
    """A part above the legs, moved along Y (cm) once it is weighted (the weights go by height and by distance from the middle)."""
    for v in obj.data.vertices:
        v.co.y += y * CM
    return obj


def _parts(p, sp, coll, name):
    parts = [_part(f"{name}_body", p, _trunk(p, sp), coll, _trunk_weights(sp)),
             _part(f"{name}_head", p, _head(p, sp), coll, "Head"), _part(f"{name}_eyes", p, _eyes(p, sp), coll, "Head"),
             _part(f"{name}_bill", p, _bill(p, sp), coll, "Head"), _part(f"{name}_tufts", p, _tufts(p, sp), coll, "Head"),
             _part(f"{name}_tail", p, _tail_part(p, sp), coll, _tail_weights)]
    for side, s in ((1, "L"), (-1, "R")):
        parts.append(_part(f"{name}_shield_{s}", p, _shield(p, sp, side), coll, f"WingFold_{s}"))
        parts.append(_part(f"{name}_wing_{s}", p, _open_wing(p, sp, side), coll, _wing_weights(sp, side)))
    parts = [_moved(obj, sp["body_y"]) for obj in parts]
    for side, s in ((1, "L"), (-1, "R")):
        parts.append(_part(f"{name}_leg_{s}", p, _leg(p, sp, side), coll, _leg_weights(sp, side)))
        for i, toe in enumerate(sp["legs"]["toes"]):
            parts.append(_part(f"{name}_toe{i}_{s}", p, _toe(p, sp, side, toe), coll, f"{toe[0]}_{s}"))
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
    swept = {}
    for side in (1, -1):
        swept.update(swept_rotations(sp, rig, side))
    rig["swept_pose"] = json.dumps({bone: list(q) for bone, q in swept.items()})
    return mesh, rig, coll
