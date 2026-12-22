"""The sea animals' rig: one smooth-skinned mesh, an armature whose bones all point up (so every rest matrix has the same orientation), and the clips.

Bones: Root > Body > the spine chain nose to tail, with each fin a chain from the spine bone at its root. A pose is written as rotations and shifts in the
armature's own axes (Pose), so no view layer update is needed between a parent and its child.
"""

from bisect import bisect_right
from math import atan, pi, radians, sin

import bpy
from mathutils import Matrix, Quaternion, Vector

import common
import sea_tidy
from sea_shapes import V

ROOT, BODY_BONE = "Root", "Body"
BONE_SHARE = 0.05                    # of the length, how long every bone is
FPS = 24
ROOT_BLEND = 0.15                    # of a limb's span, where the spine's weights give way to the limb's
CLEARANCE = 0.0005                   # metres, how far above the floor the lowest frame is put
SHELLS = {}                          # mesh name -> [(shell name, kind, on, first vertex, end vertex, first face, end face)]


# ----------------------------------------------------------------------------------------------------------------------
# Skins
# ----------------------------------------------------------------------------------------------------------------------
def frame(direction, down):
    """The rotation that takes X to the direction and -Z to `down` (made square to it)."""
    a = Vector(direction).normalized()
    b = -Vector(down)
    b = (b - a * a.dot(b)).normalized()
    return Matrix((a, b.cross(a), b)).transposed()


def swing(rest, rest_down, now, now_down):
    """The rotation that carries a direction and its underside from where they rest to where they should be."""
    return (frame(now, now_down) @ frame(rest, rest_down).inverted()).to_quaternion()


def rigid(bone):
    return lambda co: {bone: 1.0}


def between(centres, names, value):
    """Weights of the two entries whose centres lie round value, linear."""
    i = bisect_right(centres, value)
    if i == 0:
        return {names[0]: 1.0}
    if i == len(centres):
        return {names[-1]: 1.0}
    k = (value - centres[i - 1]) / (centres[i] - centres[i - 1])
    return {names[i - 1]: 1.0 - k, names[i]: k}


class Spine:
    """The chain nose to tail: bones Spine0.. with pivots at the shares `ss` (the last bone ends at 1)."""

    def __init__(self, sea, ss, axis_z):
        self.sea, self.ss = sea, list(ss)
        self.names = [f"Spine{i}" for i in range(len(ss))]
        self.z = [axis_z(s) for s in ss]
        ends = self.ss[1:] + [1.0]
        self.centres = [sea.pt(0, (a + b) / 2, 0).y for a, b in zip(self.ss, ends)]
        parent = BODY_BONE
        for name, s, z in zip(self.names, self.ss, self.z):
            sea.bones.append((name, sea.pt(0, s, z), parent))
            parent = name

    def skin(self, co):
        return between(self.centres, self.names, co.y)

    def bone_at(self, s):
        return self.names[max(0, bisect_right(self.ss, s) - 1)]


def limb(sea, name, points, parent, base_skin):
    """A chain of len(points) - 1 bones from the root points[0] to the tip points[-1], and its skin: the vertices at the root keep base_skin's weights,
    blend into the first bone over the first 15 % of the span, then run along the chain."""
    names = [name if len(points) == 2 else f"{name}{i}" for i in range(len(points) - 1)]
    for i, bone in enumerate(names):
        sea.bones.append((bone, points[i], parent))
        parent = bone
    span = points[-1] - points[0]
    centres = [(points[i] + points[i + 1] - 2 * points[0]).dot(span) / (2 * span.length_squared) for i in range(len(names))]

    def skin(co):
        u = (co - points[0]).dot(span) / span.length_squared
        if u >= ROOT_BLEND:
            return between(centres, names, u)
        k = max(0.0, u / ROOT_BLEND)
        out = {b: w * (1.0 - k) for b, w in base_skin(co).items()}
        out[names[0]] = out.get(names[0], 0.0) + k
        return out

    return skin


# ----------------------------------------------------------------------------------------------------------------------
# Building
# ----------------------------------------------------------------------------------------------------------------------
def finish(sea):
    """(mesh, rig, coll) from a Sea: lowest point put on the floor, the faces painted, vertex groups from the skins."""
    coll = common.fresh_collection(sea.name)
    lift = _floor(sea)
    sea_tidy.tidy(sea.shells, lift)
    mesh, weights, ranges = _mesh(coll, sea, lift)
    _groups(mesh, sea, weights)
    rig = _armature(coll, sea, lift)
    mesh.parent = rig
    mesh.modifiers.new("Armature", "ARMATURE").object = rig
    SHELLS[mesh.name] = ranges
    return mesh, rig, coll


def static(sea):
    """(mesh, coll) of a Sea that does not move (shells, corals): no rig, its lowest point on the floor."""
    coll = common.fresh_collection(sea.name)
    lift = _floor(sea)
    sea_tidy.tidy(sea.shells, lift)
    mesh, _, ranges = _mesh(coll, sea, lift)
    SHELLS[mesh.name] = ranges
    return mesh, coll


def _floor(sea):
    """The shift that puts the lowest point on the floor and, for a centred model, the middle of its box over the origin."""
    xs, ys, zs = zip(*(v for sh in sea.shells for v in sh.verts))
    if not sea.centred:
        return V((0, 0, -min(zs)))
    return V((-(max(xs) + min(xs)) / 2, -(max(ys) + min(ys)) / 2, -min(zs)))


def _mesh(coll, sea, lift):
    verts, faces, colours, weights, ranges = [], [], [], [], []
    for sh in sea.shells:
        first, first_face = len(verts), len(faces)
        if sh.skin:
            weights.extend(sh.skin(v) for v in sh.verts)
        verts.extend(v + lift for v in sh.verts)
        faces.extend([i + first for i in f] for f in sh.faces)
        colours.extend(sh.colours)
        ranges.append((sh.name, sh.kind, sh.on, first, len(verts), first_face, len(faces)))
    me = bpy.data.meshes.new(common.name_prefix() + sea.name)
    me.from_pydata(verts, [], faces)
    _paint(me, colours)
    mesh = bpy.data.objects.new(common.name_prefix() + sea.name, me)
    coll.objects.link(mesh)
    return mesh, weights, ranges


def _paint(me, colours):
    me.materials.append(common.palette_material())
    uv = me.uv_layers.new(name="UVMap").data
    for poly in me.polygons:
        poly.use_smooth = False
        idx = common.swatch_index(colours[poly.index])
        col, row = idx % common.GRID, idx // common.GRID
        for li in poly.loop_indices:
            uv[li].uv = ((col + 0.5) / common.GRID, 1.0 - (row + 0.5) / common.GRID)


def _groups(mesh, sea, weights):
    groups = {name: mesh.vertex_groups.new(name=name) for name in [ROOT, BODY_BONE] + [b[0] for b in sea.bones]}
    for i, w in enumerate(weights):
        total = sum(w.values())
        for bone, value in w.items():
            if value > 1e-4:
                groups[bone].add([i], value / total, "REPLACE")


def _armature(coll, sea, lift):
    name = f"{common.name_prefix()}{sea.name}_Rig"
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    coll.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    size = BONE_SHARE * sea.length
    zs = [v.z for sh in sea.shells for v in sh.verts]
    middle = V((0, 0, (max(zs) - min(zs)) / 2))
    bones = [(ROOT, V(), None), (BODY_BONE, middle, ROOT)] + [(n, head + lift, parent) for n, head, parent in sea.bones]
    for bone, head, parent in bones:
        eb = arm.edit_bones.new(bone)
        eb.head, eb.tail, eb.roll = head, head + V((0, 0, size)), 0.0
        eb.use_connect = False
        if parent:
            eb.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


# ----------------------------------------------------------------------------------------------------------------------
# Poses and clips
# ----------------------------------------------------------------------------------------------------------------------
class Pose:
    """One frame: per bone a rotation and a shift, both in the armature's axes."""

    def __init__(self):
        self.rot, self.shift = {}, {}

    def turn(self, bone, axis, degrees):
        q = Quaternion(Vector(axis).normalized(), radians(degrees))
        self.rot[bone] = q @ self.rot.get(bone, Quaternion())

    def move(self, bone, shift):
        self.shift[bone] = self.shift.get(bone, Vector()) + Vector(shift)

    def apply(self, rig):
        for pb in rig.pose.bones:
            rest = pb.bone.matrix_local.to_3x3()
            back = rest.inverted()
            turn = self.rot.get(pb.name, Quaternion()).to_matrix()
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Matrix(back @ turn @ rest).to_quaternion()
            pb.location = back @ self.shift.get(pb.name, Vector())
            pb.scale = (1, 1, 1)


def wave(pose, t, spine, axis, amp, waves):
    """A travelling wave whose centre line is h(s, t) = amp(s) sin(2 pi t - 2 pi waves s): Body follows the head, each spine bone takes the slope to the
    next pivot. axis "x" bends sideways (fish), "z" up and down (mammals)."""
    length = spine.sea.length

    def h(s):
        return amp(s) * sin(2 * pi * t - 2 * pi * waves * s)

    sideways = axis == "x"
    pose.move(BODY_BONE, (h(spine.ss[0]), 0, 0) if sideways else (0, 0, h(spine.ss[0])))
    ends = spine.ss[1:] + [1.0]
    before = 0.0
    for name, a, b in zip(spine.names, spine.ss, ends):
        angle = atan((h(b) - h(a)) / ((b - a) * length)) * 180 / pi
        pose.turn(name, (0, 0, 1) if sideways else (1, 0, 0), (before - angle) if sideways else (angle - before))
        before = angle


def envelope(size):
    """The wave's height along the body: small at the head, `size` metres at the tail."""
    return lambda s: size * (0.1 - 0.35 * s + 1.25 * s * s)


def key_clips(rig, clips):
    for name, pose, frames, fps in clips:
        key_clip(rig, name, pose, frames, fps)


def frame_pose(pose, frame, frames, lift=0.0):
    """The Pose of a frame (frame frames + 1 is frame 1)."""
    p = Pose()
    pose(p, ((frame - 1) % frames) / frames)
    p.move(BODY_BONE, (0, 0, lift))
    return p


def lowest(mesh):
    """The lowest point of the evaluated mesh."""
    ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    low = min((ev.matrix_world @ v.co).z for v in me.vertices)
    ev.to_mesh_clear()
    return low


def _lift(rig, pose, frames):
    mesh = next(o for o in rig.children if o.type == "MESH")
    low = 0.0
    for frame in range(1, frames + 1):
        frame_pose(pose, frame, frames).apply(rig)
        bpy.context.view_layer.update()
        low = min(low, lowest(mesh))
    return CLEARANCE - low if low < 0 else 0.0


def key_clip(rig, name, pose, frames, fps):
    """One looping action keyed on every bone, raised by one constant amount if anything would go below the floor, then parked on the rig (stash_clip)."""
    lift = _lift(rig, pose, frames)
    action = bpy.data.actions.new(name)
    rig.animation_data_create()
    rig.animation_data.action = action
    for frame in range(1, frames + 2):
        frame_pose(pose, frame, frames, lift).apply(rig)
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    Pose().apply(rig)
    return common.stash_clip(rig, action, name, fps=fps)
