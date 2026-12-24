"""Tools for writing animation clips on a built rig: eased keyframe curves, turning bones, fast skinning, grounding, planting feet and keying a clip.

Used by the clips_<key>.py modules that tools/build_clip_samples.py runs (import clip_kit). Needs bpy, mathutils and numpy; curve() is plain maths.

Conventions: the model faces -Y, +X is its left, Z is up, metres. Turning about +X by a positive angle lowers the -Y (front) end. Bone turns, targets and
poles are in ARMATURE space (for a scaled rig, such as the people's, armature units are world units divided by the rig's scale); heights and misses that
these functions take or return are world metres.

A pose function is pose(rig, t): rig is reset when it is called, t runs 0..1 over the clip. Order inside it: turn the body, ground() if the body is to sit
on its lowest point, then plant() the feet (grounding after planting would move the planted feet).
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.append(_HERE)               # appended, not first: a build from another checkout keeps that checkout's own common.py
import common

REACH = 0.999                            # plant() never straightens a limb further than this share of its length
STRAIGHT_LIMB = 0.005                    # a rest bend smaller than this share of the limb's length says nothing about the side: a pole is needed
QUAT = "rotation_quaternion"
EULER = "rotation_euler"


# ===== curves =====================================================================================================

def _ease(x, kind):
    if kind == "lin":
        return x
    if kind == "in":                     # accelerate: falls and strikes
        return x * x
    if kind == "out":                    # decelerate
        return 1.0 - (1.0 - x) * (1.0 - x)
    return x * x * (3.0 - 2.0 * x)       # smoothstep


def _mix(a, b, s):
    if isinstance(a, (tuple, list)):
        return tuple(p + (q - p) * s for p, q in zip(a, b))
    return a + (b - a) * s


def curve(t, keys):
    """The value at time t of keys [(time, value or tuple[, "lin"|"in"|"out"]), ...] in time order: smoothstep between keys unless the LATER key of the
    segment carries another easing (it says how that key is arrived at); held before the first key and after the last."""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            kind = b[2] if len(b) > 2 else ""
            return _mix(a[1], b[1], _ease((t - a[0]) / (b[0] - a[0]), kind))
    return keys[-1][1]


# ===== posing =====================================================================================================

def update():
    bpy.context.view_layer.update()


def turn(rig, name, x=0.0, y=0.0, z=0.0, shift=(0.0, 0.0, 0.0)):
    """Turn the named bone by (x, y, z) degrees about the armature's axes through the bone's current head (its children follow, so call parents first),
    then move it by shift (armature units)."""
    pb = rig.pose.bones[name]
    t = Matrix.Translation(pb.head.copy())
    r = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix().to_4x4()
    m = t @ r @ t.inverted() @ pb.matrix
    m.translation += Vector(shift)
    pb.matrix = m
    update()


def reset(rig):
    """Every pose bone back to rest, in quaternion mode."""
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    update()


def _meshes(rig):
    return [o for o in rig.children_recursive if o.type == "MESH"]


def _influences(obj, vertex, bones):
    """[(bone index, weight)] of a vertex, heaviest first; only deforming bones count."""
    out = []
    for g in vertex.groups:
        name = obj.vertex_groups[g.group].name
        if name in bones and g.weight > 0.0:
            out.append((bones[name], g.weight))
    return sorted(out, key=lambda p: -p[1])


CUT_POINT = "cut_point"            # a vertex attribute: a point cut into a skin for its markings (collie_marks.py)


class Skin:
    """The rig's child meshes, skinned with numpy (the armature modifier's linear blend). Build it once per rig; it reads the current pose on each call."""

    def __init__(self, rig):
        update()
        self.rig = rig
        self.names = [b.name for b in rig.data.bones]
        deform = {b.name: i for i, b in enumerate(rig.data.bones) if b.use_deform}
        self.rest_inv = [b.matrix_local.inverted() for b in rig.data.bones]
        to_rig = rig.matrix_world.inverted()
        co, rows, plain = [], [], []
        for obj in _meshes(rig):
            cut = obj.data.attributes.get(CUT_POINT)
            plain += [not (cut and cut.data[i].value) for i in range(len(obj.data.vertices))]
            m = to_rig @ obj.matrix_world
            for v in obj.data.vertices:
                co.append(m @ v.co)
                if obj.parent_type == "BONE":
                    rows.append([(self.names.index(obj.parent_bone), 1.0)])
                else:
                    rows.append(_influences(obj, v, deform))
        width = max([len(r) for r in rows] + [1])
        still = len(self.names)                                   # an extra matrix, identity, for vertices no bone moves
        self.plain = np.array(plain)
        self.co = np.array([(c.x, c.y, c.z, 1.0) for c in co])
        self.index = np.full((len(rows), width), still)
        self.weight = np.zeros((len(rows), width))
        for i, row in enumerate(rows):
            total = sum(w for _, w in row)
            if not row:
                self.weight[i, 0] = 1.0
            for k, (bone, w) in enumerate(row):
                self.index[i, k], self.weight[i, k] = bone, w / total
        self.dominant = self.index[:, 0]

    def world(self):
        """(n, 3) world positions of every vertex in the current pose."""
        update()
        pose = self.rig.pose.bones
        mats = [np.array(pose[n].matrix @ inv) for n, inv in zip(self.names, self.rest_inv)]
        mats.append(np.eye(4))
        mats = np.array(mats)
        local = np.einsum("nkij,nj->nki", mats[self.index], self.co)
        blended = np.einsum("nki,nk->ni", local, self.weight)
        return (blended @ np.array(self.rig.matrix_world).T)[:, :3]

    def mask(self, bones=None):
        """Which vertices are dominated by the named bones (all of them without names)."""
        if bones is None:
            return np.ones(len(self.co), dtype=bool)
        return np.isin(self.dominant, [self.names.index(b) for b in bones])

    def points(self, bones=None):
        return self.world()[self.mask(bones)]

    def lowest(self, bones=None):
        """The lowest world z, optionally only of the vertices dominated by the named bones. Points cut in for a coat's markings do not count, so that
        a marked coat rests exactly as the plain one does."""
        return float(self.world()[self.mask(bones) & self.plain][:, 2].min())

    def check(self):
        """The largest distance (m) between this skinning and Blender's own evaluated meshes, in the current pose."""
        mine = self.world()
        dg = bpy.context.evaluated_depsgraph_get()
        theirs = []
        for obj in _meshes(self.rig):
            ev = obj.evaluated_get(dg)
            mesh = ev.to_mesh()
            theirs += [ev.matrix_world @ v.co for v in mesh.vertices]
            ev.to_mesh_clear()
        return float(np.linalg.norm(mine - np.array(theirs), axis=1).max())


def ground(rig, skin, root_bone, bones=None, clearance=0.0):
    """Move root_bone straight up or down (world) so that the lowest vertex (of `bones`, or of all) is at z = clearance."""
    drop = clearance - skin.lowest(bones)
    turn(rig, root_bone, shift=rig.matrix_world.to_3x3().inverted() @ Vector((0.0, 0.0, drop)))


# ===== planting ===================================================================================================

def _frame(along, normal):
    """A rotation whose first column is `along` and whose third is `normal` squared up to it."""
    x = along.normalized()
    z = normal - x * normal.dot(x)
    z.normalize()
    return Matrix((x, z.cross(x), z)).transposed()


def _side(direction, hint, spare):
    """The part of `hint` (or of `spare` when hint lies along the line) square to `direction`, as a unit vector."""
    line = direction.normalized()
    for v in (hint, spare, Vector((1, 0, 0)), Vector((0, 1, 0))):
        across = v - line * v.dot(line)
        if across.length > 1e-6 * max(1.0, v.length):
            return across.normalized()
    return line.orthogonal().normalized()


def _delta(pb):
    """How far the bone has turned from rest, in armature space."""
    return pb.matrix.to_3x3().normalized() @ pb.bone.matrix_local.to_3x3().normalized().inverted()


def _set(pb, rotation, head):
    m = rotation.to_4x4()
    m.translation = head
    pb.matrix = m
    pb.scale = (1, 1, 1)
    update()


def _as_matrix(rotation):
    return rotation.to_matrix() if hasattr(rotation, "to_matrix") else rotation.to_3x3()


def plant(rig, upper, lower, foot, target, foot_rotation=None, pole=None):
    """Two-bone IK: turn `upper` and `lower` so the head of `foot` is at `target` (armature space), and give the foot the armature-space orientation
    foot_rotation (3x3 matrix, Quaternion or Euler; default its rest orientation, so a flat sole stays flat).

    The middle joint bends to the side it bends at rest, carried round with the limb's parent (pelvis, chest, clavicle). pole (a direction in armature space
    AS AT REST, carried the same way: a knee points (0, -1, 0), an elbow (0, 1, 0)) overrides, and is required when the limb is straight at rest.
    Pose the parents first. The reach is clamped to 0.999 of the limb. Returns how far (world metres) the foot's head missed the target."""
    up, low, end = (rig.pose.bones[n] for n in (upper, lower, foot))
    if low.parent != up or end.parent != low:
        raise ValueError(f"plant: {upper} - {lower} - {foot} is not a parent chain")
    for pb in (low, end):
        pb.location = (0, 0, 0)
    update()
    r_top, r_mid, r_end = (pb.bone.head_local.copy() for pb in (up, low, end))
    a, b = (r_mid - r_top).length, (r_end - r_mid).length
    r_line = r_end - r_top
    bend = (r_mid - r_top) - r_line.normalized() * (r_mid - r_top).dot(r_line.normalized())
    if pole is None:
        if bend.length < STRAIGHT_LIMB * (a + b):
            raise ValueError(f"plant: {upper} is straight at rest; pass a pole (the way its middle joint bends)")
        pole = bend
    pole = Vector(pole)
    carried = _delta(up.parent) if up.parent else Matrix.Identity(3)
    top = up.head.copy()
    reach = Vector(target) - top
    far = max(abs(a - b) * 1.001, min(reach.length, REACH * (a + b)))
    line = reach.normalized()
    side = _side(line, carried @ pole, carried @ bend)
    angle = math.acos(max(-1.0, min(1.0, (a * a + far * far - b * b) / (2 * a * far))))
    mid = top + (line * math.cos(angle) + side * math.sin(angle)) * a
    normal = line.cross(side)
    r_side = _side(r_line, pole, bend)
    r_normal = r_line.normalized().cross(r_side)
    for pb, rest_vec, new_vec in ((up, r_mid - r_top, mid - top), (low, r_end - r_mid, top + line * far - mid)):
        turned = _frame(new_vec, normal) @ _frame(rest_vec, r_normal).transposed()
        _set(pb, turned @ pb.bone.matrix_local.to_3x3(), pb.head.copy())
    rotation = end.bone.matrix_local.to_3x3() if foot_rotation is None else _as_matrix(foot_rotation)
    _set(end, rotation, end.head.copy())
    world = rig.matrix_world
    return (world @ end.head - world @ Vector(target)).length


# ===== actions ====================================================================================================

def fcurves(action):
    """(the collection, fcurve) of every curve of a (layered or old) action."""
    if hasattr(action, "layers"):
        return [(bag.fcurves, fc) for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    return [(action.fcurves, fc) for fc in action.fcurves]


def _clip_strip(rig, clip):
    for track in rig.animation_data.nla_tracks if rig.animation_data else []:
        if track.name == clip:
            return track.strips[0]
    raise KeyError(f"the rig has no clip called {clip}")


def _channels(action):
    """{(bone, property): {index: fcurve}} of the bone curves of an action."""
    out = {}
    for _, fc in fcurves(action):
        if fc.data_path.startswith('pose.bones["'):
            bone, prop = fc.data_path[len('pose.bones["'):].split('"].')
            out.setdefault((bone, prop), {})[fc.array_index] = fc
    return out


def _values(channel, frame, default):
    return [channel[i].evaluate(frame) if i in channel else d for i, d in enumerate(default)]


def _rotation(channels, bone, frame):
    if (bone, EULER) in channels:
        return Euler(_values(channels[(bone, EULER)], frame, (0, 0, 0)), "XYZ").to_quaternion()
    return Quaternion(_values(channels.get((bone, QUAT), {}), frame, (1, 0, 0, 0)))


def clip_pose(rig, clip="Idle", t=0.0):
    """{bone: (quaternion, location)} of an already keyed clip at t (0..1), without posing anything: what a one-shot starts from (Idle at t = 0)."""
    action = _clip_strip(rig, clip).action
    first, last = action.frame_range
    frame = first + (last - first) * t
    channels = _channels(action)
    return {pb.name: (_rotation(channels, pb.name, frame), Vector(_values(channels.get((pb.name, "location"), {}), frame, (0, 0, 0)))) for pb in rig.pose.bones}


def _linear(action):
    for _, fc in fcurves(action):
        for point in fc.keyframe_points:
            point.interpolation = "LINEAR"


def _key_scales(rig, scales):
    """Scale keys [(frame, {bone: scale})], only for the bones some frame scales: a clip that scales nothing gets no scale curves."""
    scaled = {name for _, pose in scales for name, s in pose.items() if max(abs(v - 1.0) for v in s) > 1e-6}
    for frame, pose in scales:
        for name in scaled:
            pb = rig.pose.bones[name]
            pb.scale = pose[name]
            pb.keyframe_insert("scale", frame=frame)


def _key(rig, frames):
    """Insert {frame: {bone: (quaternion, location or None)}} into the rig's current action, the quaternion signs kept continuous."""
    before = {}
    for frame, pose in frames:
        for name, (q, loc) in pose.items():
            pb = rig.pose.bones[name]
            q = q.copy()
            if name in before and q.dot(before[name]) < 0:
                q.negate()
            before[name] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert(QUAT, frame=frame)
            if loc is not None:
                pb.location = loc
                pb.keyframe_insert("location", frame=frame)


def key_clip(rig, name, pose, seconds, fps=30, loop=True):
    """Key pose(rig, t) on every bone at every frame and park the action on the rig as the clip `name` (common.stash_clip). A loop takes t = (i % n) / n for
    i = 0..n, so the last key is the first; a one-shot takes t = i / n, so it ends at t = 1."""
    count = max(1, round(seconds * fps))
    taken, scales = [], []
    for i in range(count + 1):
        if loop and i == count:
            taken.append(taken[0])
            scales.append(scales[0])
            break
        reset(rig)
        pose(rig, i / count)
        update()
        taken.append({pb.name: (pb.rotation_quaternion.copy() if pb.rotation_mode == "QUATERNION" else pb.matrix_basis.to_quaternion(),
                                pb.location.copy()) for pb in rig.pose.bones})
        scales.append({pb.name: pb.scale.copy() for pb in rig.pose.bones})
    reset(rig)
    action = bpy.data.actions.new(name)
    rig.animation_data_create()
    rig.animation_data.action = action
    _key(rig, [(i + 1, p) for i, p in enumerate(taken)])
    _key_scales(rig, [(i + 1, p) for i, p in enumerate(scales)])
    if loop:                                                      # exactly the first key again, whatever sign continuity made of it
        for _, fc in fcurves(action):
            fc.keyframe_points[-1].co.y = fc.keyframe_points[0].co.y
    _linear(action)
    track = common.stash_clip(rig, action, name, fps=fps)
    reset(rig)
    return track


def _to_quaternions(rig, action, fps):
    """Replace an action's Euler curves by quaternion ones, keyed at every time the GLB will sample."""
    channels = _channels(action)
    bones = sorted({bone for bone, prop in channels if prop == EULER})
    first, last = action.frame_range
    step = fps / common.GLB_FPS
    count = round((last - first) / step)
    frames = [(first + i * step, {b: (_rotation(channels, b, first + i * step), None) for b in bones}) for i in range(count + 1)]
    for holder, fc in fcurves(action):
        if fc.data_path.endswith(EULER):
            holder.remove(fc)
    rig.animation_data.action = action
    _key(rig, frames)
    _linear(action)
    rig.animation_data.action = None


def quaternions(rig):
    """Turn every clip on the rig that was keyed in Euler angles (the quadruped scripts) into quaternions, then reset. A bone has one rotation mode for
    all its clips, so a rig that mixes the two exports the others' rotations as nothing: call this before exporting."""
    reset(rig)
    for track in rig.animation_data.nla_tracks if rig.animation_data else []:
        for strip in track.strips:
            if any(fc.data_path.endswith(EULER) for _, fc in fcurves(strip.action)):
                _to_quaternions(rig, strip.action, common.GLB_FPS / strip.scale)
    reset(rig)
