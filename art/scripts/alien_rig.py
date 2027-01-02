"""Rigs and clips for the alien races: a body drawn bone by bone, posed by maths and keyed as looping clips.

A Body is a props_lib.Prop whose moving parts are bones. Geometry drawn inside `with body.bone(name, parent, head)` follows that bone,
geometry outside follows the main bone. The mesh is one object skinned rigidly (a joint ball hides each bend).

A pose function gets a Pose and t (0..1 over the loop). Rotations are about the armature's axes through a bone's head: turn() adds to the
parent's, aim() sets them outright, reach() solves a two-bone limb so its end lands on a target.
"""

import importlib
from contextlib import contextmanager
from math import pi, radians, sin, sqrt

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

import common
import props_lib

ROOT = "Root"
SIDES = (("L", 1), ("R", -1))          # the two sides of a body, and which way x goes on each


def walking(idle, walk, run):
    """The clips of a race on its feet, each given as (move, frames)."""
    return [("Idle", *idle), ("Walk", *walk), ("Run", *run)]


def hovering(idle, hover, dash):
    """The clips of a race off the floor, each given as (move, frames)."""
    return [("Idle", *idle), ("Hover", *hover), ("Dash", *dash)]
FPS = 24

HINGE = 0.8                 # a limb whose bending axis is this close to side-to-side swings as a hinge


class Body:
    def __init__(self, name, main, head):
        importlib.reload(props_lib)
        self.name = name
        self.main = main
        self.p = props_lib.Prop(name)
        self.bones = {ROOT: (None, Vector((0, 0, 0))), main: (ROOT, Vector(head))}
        self.soft = {}                  # part name -> fn(point) giving {bone: weight}, for cloth that stretches between bones

    @contextmanager
    def bone(self, name, parent, head):
        """Everything drawn inside follows bone `name`, a child of `parent` that turns about `head`. A bone may be empty (a jaw marker)."""
        self.bones.setdefault(name, (parent, Vector(head)))
        if name == self.main:
            yield self.p
            return
        with self.p.part(name, pivot=self.bones[name][1]):
            yield self.p

    def empty(self, name, parent, head):
        """A bone with nothing drawn on it, which only cloth or a marker follows."""
        with self.bone(name, parent, head) as prop:
            return prop

    def head(self, name):
        return self.bones[name][1].copy()


class Pose:
    """The pose of one frame: rotations and shifts per bone, resolved parents first."""

    def __init__(self, bones):
        self.bones = bones
        self.local = {}
        self.fixed = {}
        self.moved = {}

    def turn(self, name, x=0.0, y=0.0, z=0.0):
        q = Euler((radians(x), radians(y), radians(z)), "XYZ").to_quaternion()
        self.local[name] = q @ self.local.get(name, Quaternion())

    def aim(self, name, quat):
        self.fixed[name] = quat

    def shift(self, name, by):
        self.moved[name] = self.moved.get(name, Vector((0, 0, 0))) + Vector(by)

    def rot(self, name):
        if name in self.fixed:
            return self.fixed[name]
        parent = self.bones[name][0]
        base = self.rot(parent) if parent else Quaternion()
        return base @ self.local.get(name, Quaternion())

    def head(self, name):
        parent, rest = self.bones[name]
        own = self.moved.get(name, Vector((0, 0, 0)))
        if parent is None:
            return rest + own
        return self.head(parent) + self.rot(parent) @ (rest - self.bones[parent][1]) + own

    def point(self, name, rest_point):
        """Where a point that rides on bone `name` is in this pose."""
        return self.head(name) + self.rot(name) @ (Vector(rest_point) - self.bones[name][1])

    @staticmethod
    def _bend(base, way, rest_way, rest_side):
        """Which way the joint sticks out. A limb that bends fore and aft swings like a hinge, so it never flings out sideways when the
        foot passes far in front or behind; a splayed limb keeps pointing its joint the way it did at rest."""
        axis = rest_way.cross(rest_side)
        if abs(axis.x) > HINGE:
            axis = base @ axis
            return (axis - way * axis.dot(way)).normalized().cross(way)
        side = base @ rest_side
        return (side - way * side.dot(way)).normalized()

    def flare(self, upper, lower, end, degrees):
        """Swing a solved limb's middle joint round the line from its root to its end, which both stay where they are."""
        about = Quaternion((self.head(end) - self.head(upper)).normalized(), radians(degrees))
        for bone in (upper, lower):
            self.aim(bone, about @ self.rot(bone))

    def reach(self, upper, lower, end, target):
        """Turn `upper` and `lower` so that the head of `end` lands on `target`; the joint keeps bending the way it does at rest."""
        a, b, c = (self.bones[n][1] for n in (upper, lower, end))
        hip = self.head(upper)
        l1, l2 = (b - a).length, (c - b).length
        line = Vector(target) - hip
        far = line.length
        if far > (l1 + l2) * 0.999:
            raise ValueError(f"{upper}: the target is {far:.3f} m away, the limb reaches {l1 + l2:.3f} m")
        way = line / far
        rest_way = (c - a).normalized()
        rest_side = ((b - a) - rest_way * (b - a).dot(rest_way)).normalized()
        base = self.rot(self.bones[upper][0])
        side = self._bend(base, way, rest_way, rest_side)
        x = (l1 * l1 - l2 * l2 + far * far) / (2.0 * far)
        knee = hip + way * x + side * sqrt(max(l1 * l1 - x * x, 0.0))
        normal, rest_normal = way.cross(side), rest_way.cross(rest_side)
        self.aim(upper, _frame(knee - hip, normal) @ _frame(b - a, rest_normal).inverted())
        self.aim(lower, _frame(Vector(target) - knee, normal) @ _frame(c - b, rest_normal).inverted())


def _frame(along, normal):
    """The rotation whose X axis is `along` and whose Y axis is `normal`."""
    x = Vector(along).normalized()
    y = Vector(normal)
    y = (y - x * y.dot(x)).normalized()
    z = x.cross(y)
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z))).to_quaternion()


def smooth(u):
    return u * u * (3.0 - 2.0 * u)


def step(phase, stride, lift, duty=0.6):
    """A foot's offset from its rest place over one stride (phase 0..1): planted it moves back (+Y) at one steady speed, then swings forward.
    Returns (offset, how far through the swing it is: 0 while planted)."""
    phase %= 1.0
    if phase < duty:
        return Vector((0.0, -stride / 2.0 + stride * phase / duty, 0.0)), 0.0
    u = (phase - duty) / (1.0 - duty)
    return Vector((0.0, stride / 2.0 - stride * smooth(u), lift * sin(pi * u))), u


def plant(pose, legs, t, stride, lift, duty=0.6, toe=25.0):
    """Walk the legs [(upper, lower, foot, phase offset)]: each foot keeps its rest attitude while planted and tips as it swings."""
    for upper, lower, foot, offset in legs:
        by, u = step(t + offset, stride, lift, duty)
        pose.reach(upper, lower, foot, pose.bones[foot][1] + by)
        pose.aim(foot, Euler((radians(toe * sin(pi * u)), 0.0, 0.0), "XYZ").to_quaternion())


def stand(pose, legs):
    """Keep every foot where it is at rest, whatever the body above does."""
    for upper, lower, foot, _ in legs:
        pose.reach(upper, lower, foot, pose.bones[foot][1])
        pose.aim(foot, Quaternion())


# ----------------------------------------------------------------------------------------------------------------------
# The rig and its clips
# ----------------------------------------------------------------------------------------------------------------------

def _spread(mesh, part, weigh):
    """Share the vertices of one part out between the bones `weigh` names (four at most, as the file holds)."""
    group = mesh.vertex_groups[part]
    mine = [v.index for v in mesh.data.vertices if any(g.group == group.index for g in v.groups)]
    group.remove(mine)
    for i in mine:
        best = sorted(weigh(mesh.data.vertices[i].co).items(), key=lambda kv: -kv[1])[:4]
        total = sum(w for _, w in best if w > 0.02)
        for bone, w in best:
            if w > 0.02:
                mesh.vertex_groups[bone].add([i], w / total, "REPLACE")


def _armature(body, coll):
    arm = bpy.data.armatures.new(f"{body.name}_Rig")
    rig = bpy.data.objects.new(f"{body.name}_Rig", arm)
    coll.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for name, (parent, head) in _ordered(body.bones):
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = head, head + Vector((0.0, 0.0, 0.08))
        if parent:
            eb.parent = made[parent]
        made[name] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.bones:
        b.use_deform = True
    return rig


def _ordered(bones):
    """The bones with every parent before its children."""
    done, todo = [], list(bones.items())
    seen = set()
    while todo:
        name, (parent, head) = todo.pop(0)
        if parent is None or parent in seen:
            done.append((name, (parent, head)))
            seen.add(name)
        else:
            todo.append((name, (parent, head)))
    return done


def rig(body):
    """Finish the Body as one skinned mesh with its armature, in a collection of its own: (mesh, rig, coll)."""
    obj, coll = body.p.finish()
    props_lib.INTERACTIONS.pop(body.name, None)                     # the parts are bones, not doors
    bpy.context.view_layer.update()
    pieces = [o for o in coll.all_objects if o.type == "MESH" and o.parent is obj]
    for o in pieces:
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    for o in [obj] + pieces:
        role = body.main if o is obj else common.plain(o.name)
        o.vertex_groups.new(name=role).add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    mesh = common.join([obj] + pieces, body.name)
    for name in body.bones:
        if name not in mesh.vertex_groups:
            mesh.vertex_groups.new(name=name)
    for name, weigh in body.soft.items():
        _spread(mesh, name, weigh)
    armature = _armature(body, coll)
    mesh.parent = armature
    mesh.modifiers.new("Armature", "ARMATURE").object = armature
    return mesh, armature, coll


def _channels(pose, bones, rest):
    """Blender's pose channels (rotation, location) of every bone for this pose."""
    posed = {name: Matrix.Translation(pose.head(name)) @ pose.rot(name).to_matrix().to_4x4() @ Matrix.Translation(-head) @ rest[name]
             for name, (_, head) in bones.items()}
    out = {}
    for name, (parent, _) in bones.items():
        above = posed[parent] @ rest[parent].inverted() @ rest[name] if parent else rest[name]
        loc, quat, _ = (above.inverted() @ posed[name]).decompose()
        out[name] = (quat, loc)
    return out


def key_clip(body, armature, name, move, frames, loop=True):
    """One looping action (its last key equals its first; without `loop` it ends where `move` ends) on every bone, parked on the rig as the clip `name`. `frames` is its length at
    FPS; it is keyed at the file's own rate, so that no key of the file is guessed between two poses (a fast foot would dip)."""
    keys = round(frames * common.GLB_FPS / FPS)
    rest = {b.name: b.matrix_local.copy() for b in armature.data.bones}
    action = bpy.data.actions.new(name)
    armature.animation_data_create()
    armature.animation_data.action = action
    last = {}
    for frame in range(1, keys + 2):
        pose = Pose(body.bones)
        move(pose, ((frame - 1) % keys if loop else frame - 1) / keys)
        for bone, (quat, loc) in _channels(pose, body.bones, rest).items():
            if bone in last and last[bone].dot(quat) < 0.0:
                quat.negate()
            last[bone] = quat
            pb = armature.pose.bones[bone]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = quat
            pb.location = loc
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    for pb in armature.pose.bones:
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
    return common.stash_clip(armature, action, name, fps=common.GLB_FPS)


def build(maker):
    """Run a model's maker (it returns a Body and its clips [(name, pose function, frames)]): (mesh, rig, coll), rigged and animated."""
    body, clips = maker()
    mesh, armature, coll = rig(body)
    for name, move, frames in clips:
        key_clip(body, armature, name, move, frames)
    return mesh, armature, coll


def wave(t, times=1, lag=0.0):
    """A sine that closes over the loop: `times` cycles per loop, `lag` of a cycle behind."""
    return sin(2.0 * pi * (times * t - lag))
