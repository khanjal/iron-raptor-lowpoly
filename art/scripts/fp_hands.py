"""First-person hands with forearms for close view: one closed skin an arm, drawn by cage_hands.py from a race's data in fp_hands_looks.py.

The pair: both arms in one mesh (the right is the left mirrored) on a rig with the bodies' joint names, order and rolls at the body's real places,
the body's eye point as the origin, a HandSlot in each hand and the left arm's display markers. Its clips are the poses kept in
art/data/fp_hand_poses.json (solved by fp_hands_free.py, fp_hands_device.py and fp_hands_slate.py): the free hands Open, Fist, Point, Pinch,
Grip and Hold (a ball), the holds HoldRim, HoldUnder and HoldSlate, and Tap, Raise and Lower made from the rim hold.

Run (headless bpy):  python art/scripts/fp_hands.py [--only grey]   -> out/fp/<id>.glb and .fbx
The site's GLB: python tools/build_site_assets.py --groups fp_hands. Not in any group of build_all.py, which builds into an open file and
out/: run this one directly.
"""

import json
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cage_hands                   # noqa: E402  (the path comes first)
import common                       # noqa: E402
import fp_hands_sleeves             # noqa: E402
import fp_hands_looks as looks      # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "fp"
POSES = ROOT / "art" / "data" / "fp_hand_poses.json"
SKELETON = json.loads((ROOT / "art" / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))["bones"]
BONES = {b["name"]: b for b in SKELETON}
HAND_SLOT = Vector((0.865, 0.064, 1.398))       # as humanoid_rig's, in the skeleton's space
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
PAD = .008                                       # m around a tip marker: the triangles its outward axis is taken from
FREE = {"Open": "open", "Fist": "fist", "Point": "point", "Pinch": "pinch", "Grip": "grip", "Hold": "ball"}     # clip: saved pose
TAP_LIFT, LOWERED = 5, 40       # degrees an arm turns about its shoulder: the finger off the map, the hands put away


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

    def joints(self):
        """The left side's joint places, as cage_hands.hand() takes them."""
        return {n: tuple(self.head(n)) for n in looks.joint_names() if n.endswith("_l")}


def parent_of(name):
    if name == "root":
        return None
    if name.startswith("HandSlot"):
        return f"hand_{name[-1].lower()}"
    if name.startswith("lowerarm"):
        return "root"
    return BONES[name]["parent"]


# ------------------------------------------------------------------------------------------------ the skin
def arm_skins(frame, detail="full"):
    """{side: Skin}, the right an exact mirror of the left; "light" is the bare cage."""
    left = cage_hands.hand(frame.joints(), frame.look, detail)
    skins = {"l": left, "r": cage_hands.mirrored(left)}
    for skin in skins.values():
        skin.verts = [Vector(v) for v in skin.verts]
    return skins


def folded_faces(skin):
    """Face pairs of the resting skin that cross without sharing a point."""
    faces = [ids for ids, _p, _r in skin.faces]
    tree = BVHTree.FromPolygons(skin.verts, faces)
    return sum(1 for a, b in tree.overlap(tree) if a < b and not set(faces[a]) & set(faces[b]))


def display_patch(skin, wrist, area):
    """The farthest a display area of the skin is from its best plane, mm, looked at from above on a grid."""
    import numpy as np
    (low, high), width, middle = area
    surface = BVHTree.FromPolygons(skin.verts, [ids for ids, _p, _r in skin.faces])
    rows = []
    for x in np.linspace(low, high, 15):
        for t in np.linspace(middle - width / 2, middle + width / 2, 9):
            at = surface.ray_cast(wrist + Vector((x, -t, 90)) / 1000, -Z)[0]
            rows.append((x, t, (at - wrist).z * 1000 if at else -99.0))
    rows = np.array(rows)
    plane = np.c_[rows[:, :2], np.ones(len(rows))]
    return float(np.abs(rows[:, 2] - plane @ np.linalg.lstsq(plane, rows[:, 2], rcond=None)[0]).max())


def measure(frame, skins):
    """Print the numbers of the left arm's skin."""
    left, wrist = skins["l"], frame.head("hand_l")
    print(f"SKIN {2 * len(left.faces)} triangles the pair, open edges {len(cage_hands.open_edges(left))}, "
          f"crossing faces {folded_faces(left)}, joints a vertex at most {max(map(len, left.weights))}")
    for name, area in frame.look["shape"]["display"].items():
        print(f"DISPLAY {name}: {display_patch(left, wrist, area):.2f} mm from a plane at most")
    light = cage_hands.hand(frame.joints(), dict(frame.look, arm=False), "light")
    print(f"LIGHT hand without forearm: {len(light.faces)} triangles")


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
    """Both arms as one mesh with the palette colours and the weights. skins: the Skins it is made of, the hands and then any sleeves."""
    verts, faces, weights, roles = [], [], [], []
    for skin in skins:
        base = len(verts)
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
    """Make the pair in an empty file, to be written to out/fp; returns assemble()'s four."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(glb=str(OUT), out=str(OUT))
    return assemble(race)


def assemble(race):
    """Make the pair in the open file, at rest; returns (frame, skins, rig, mesh)."""
    frame = Frame(looks.LOOKS[race])
    skins = arm_skins(frame)
    ident = frame.look["id"]
    coll = common.fresh_collection(ident)
    rig = rig_object(frame, coll, f"{ident}_Rig")
    sleeves = fp_hands_sleeves.sleeves(frame, skins)
    mesh = mesh_object(frame, [part[side] for part in (skins, sleeves) if part for side in looks.SIDES], coll, ident)
    mesh.parent = rig
    mesh.modifiers.new("Armature", "ARMATURE").object = rig
    add_markers(rig, frame, skins["l"], coll, sleeves.get("l"))
    return frame, skins, rig, mesh


def marker_places(frame, skin, sleeve=None):
    """{name: (point, matrix columns x y z)} of looks.MARKERS on the left arm's skin, or on the sleeve where one covers it, each found by
    looking down on it."""
    verts, faces = list(skin.verts), [ids for ids, _p, _r in skin.faces]
    if sleeve:
        faces += [[i + len(verts) for i in ids] for ids, _p, _r in sleeve.faces]
        verts += sleeve.verts
    surface = BVHTree.FromPolygons(verts, faces)

    def middle(name, share):
        points = [skin.verts[i] for i in skin.flat[name]]
        low, high = min(p.x for p in points), max(p.x for p in points)
        return low + (high - low) * share, sum(p.y for p in points) / len(points)

    def pad(digit):
        along = frame.head(f"{digit}_03_l").lerp(frame.head(f"{digit}_04_leaf_l"), .7)
        return along.x, along.y + 1e-4

    def pad_normal(at, digit):
        """The area-weighted normal of the fingertip's upward triangles within PAD of the marker: one triangle leans to a side."""
        total = Vector()
        for ids, part, _role in skin.faces:
            a, b, c = (skin.verts[i] for i in ids)
            across = (b - a).cross(c - a)                   # twice the area long
            if part == f"{digit}3" and across.z > 0 and ((a + b + c) / 3 - at).length < PAD:
                total += across
        return total.normalized()

    spots = [middle("forearm", 1 / 6), middle("forearm", .5), middle("forearm", 5 / 6), middle("hand", .5), pad("index"), pad("ring")]
    out = {}
    for (name, joint), (x, y) in zip(looks.MARKERS, spots):
        at, normal, _face, _distance = surface.ray_cast(Vector((x, y, frame.head("hand_l").z + .2)), -Z)
        if name.startswith("Tip_"):
            normal = pad_normal(at, joint.split("_")[0])
        forward = (X - normal * X.dot(normal)).normalized()
        out[name] = (at + normal * looks.MARKER_LIFT, (forward.cross(normal), forward, normal))
    return out


def add_markers(rig, frame, skin, coll, sleeve=None):
    """The empties of looks.MARKERS, each the child of its bone: plain nodes in the export, never joints."""
    places = marker_places(frame, skin, sleeve)
    for name, joint in looks.MARKERS:
        at, (x, y, z) = places[name]
        empty = bpy.data.objects.new(name, None)
        coll.objects.link(empty)
        empty.empty_display_type, empty.empty_display_size = "ARROWS", .02
        empty.parent, empty.parent_type, empty.parent_bone = rig, "BONE", joint
        bpy.context.view_layer.update()
        empty.matrix_world = Matrix(((x.x, y.x, z.x, at.x), (x.y, y.y, z.y, at.y), (x.z, y.z, z.z, at.z), (0, 0, 0, 1)))


# ------------------------------------------------------------------------------------------------ the clips
def turned(arm, pose, degrees):
    """The whole arm turned about its shoulder, the hand going down for degrees above nothing."""
    turn = Quaternion(X, degrees * 3.141592653589793 / 180)
    return dict(pose, elbow=arm.shoulder + turn @ (pose["elbow"] - arm.shoulder), lower=turn @ pose["lower"], hand=turn @ pose["hand"])


def clip_keys(arms, solved):
    """{clip: [(frame, left pose, right pose)]} from the saved poses."""
    import fp_hands_pose as fp
    out = {}
    for clip, name in FREE.items():
        pose = fp.unpacked(solved[name])
        out[clip] = [(1, pose, fp.mirrored_pose(pose))]
    holds = {name: tuple(fp.unpacked(solved[name][side]) for side in looks.SIDES) for name in ("rim", "under", "slate")}
    (left, touch), (below, under_touch) = holds["rim"], holds["under"]
    hover = turned(arms["r"], touch, -TAP_LIFT)
    low = [turned(arms[side], pose, LOWERED) for side, pose in zip(looks.SIDES, (left, hover))]
    out["HoldRim"] = [(1, left, hover)]
    out["HoldUnder"] = [(1, below, turned(arms["r"], under_touch, -TAP_LIFT))]
    out["HoldSlate"] = [(1, *holds["slate"])]
    out["Tap"] = [(1, left, hover), (7, left, touch), (9, left, touch), (15, left, hover)]           # ends where it starts: it loops
    out["Raise"] = [(1, *low), (13, left, hover)]
    out["Lower"] = [(1, left, hover), (13, *low)]
    return out


def pose_rig(rig, arm, pose, at=1, last=None):
    """Set one arm's bones to a pose of fp_hands_pose and key them at a frame; last keeps each turn on the side of the key before."""
    chain = arm.chain(pose)
    last = {} if last is None else last
    for name, (turn, head) in chain.items():
        bone = rig.pose.bones[name]
        rest = bone.bone.matrix_local.to_quaternion()
        parent = parent_of(name)
        above = chain[parent][0] if parent in chain else Quaternion()
        local = rest.inverted() @ (above.inverted() @ turn) @ rest
        if name in last:
            local.make_compatible(last[name])
        last[name] = local
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = local
        bone.keyframe_insert("rotation_quaternion", frame=at)
        if name.startswith("lowerarm"):
            bone.location = rest.inverted() @ (head - arm.head[name])
            bone.keyframe_insert("location", frame=at)


def add_clips(rig, frame, skins):
    """Every clip of clip_keys on the rig, which is left at rest."""
    import fp_hands_pose as fp
    arms = {side: fp.Arm(frame, side, skin) for side, skin in skins.items()}
    clips = clip_keys(arms, json.loads(POSES.read_text(encoding="utf-8")))
    for name, keys in clips.items():
        last = {}
        for at, *poses in keys:
            for side, pose in zip(looks.SIDES, poses):
                pose_rig(rig, arms[side], pose, at, last)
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
    print(f"BUILT {path}: {count} triangles, upper arm {frame.upper_length():.4f} m")
    measure(frame, skins)


def main(argv):
    wanted = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(looks.LOOKS)
    for race in wanted:
        export(race)


if __name__ == "__main__":
    main(sys.argv[1:])
