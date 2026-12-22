"""Sitting poses for vehicles on the shared skeleton (art/data/ual_skeleton.json), for the people builder to make clips from and for the vehicles to be
sized with.

Contract: after the pose the HIP POINT (midway between the two thigh joints) is at the rig's origin, so a person is put into a vehicle by placing their
origin on a Seat_N marker and turning them by the seat's `facing` (degrees about Z from -Y). Each pose is `pose(rig, t)` with t the phase of the loop
(0..1), like the ones in gp_clips, and reads the rig's object scale, so set the scale before posing. Lengths below are real metres from the hip point:
f forward (-Y), u up. LAYOUTS is what a vehicle has to offer: the floor is FLOOR_DROP below the hip point, the wheel and pedals are where the hands and
feet go.
"""

import math

import bpy
from mathutils import Matrix, Vector

import gp_clips

FLOOR_DROP = 0.30                  # floor below the hip point in a car seat ("Drive" and "Ride"); "Upright" ones sit 0.445 above it

# lean: the back from upright (degrees, positive = back); ankle and wrist: (f, u, half spread in x); knee and elbow: which way they point (x out, f, u)
LAYOUTS = {
    "Drive": {"lean": 23, "ankle": (0.70, -0.20, 0.11), "wrist": (0.33, 0.31, 0.15), "knee": (0.15, 0.2, 1.0), "elbow": (0.6, -0.3, -1.0)},
    "Ride": {"lean": 23, "ankle": (0.62, -0.20, 0.12), "wrist": (0.25, 0.07, 0.11), "knee": (0.15, 0.2, 1.0), "elbow": (0.5, -0.8, -0.5)},
    "Upright": {"lean": 6, "ankle": (0.50, -0.34, 0.16), "wrist": (0.33, 0.30, 0.16), "knee": (0.3, 0.3, 1.0), "elbow": (0.7, -0.3, -1.0)},
    "UprightRide": {"lean": 6, "ankle": (0.50, -0.34, 0.14), "wrist": (0.25, 0.10, 0.11), "knee": (0.2, 0.3, 1.0), "elbow": (0.5, -0.8, -0.5)},
    "Bike": {"lean": -18, "ankle": (0.44, -0.44, 0.21), "wrist": (0.30, 0.27, 0.33), "knee": (0.2, 1.0, 0.5), "elbow": (0.8, -0.2, -0.8)},
    "Pillion": {"lean": -8, "ankle": (0.35, -0.44, 0.22), "wrist": (0.34, 0.12, 0.14), "knee": (0.25, 1.0, 0.4), "elbow": (0.8, -0.3, -0.6)},
}
KNEE_SPLIT = ("thigh", "calf", "foot")
ARM = ("upperarm", "lowerarm", "hand")


def _local(side_x, f, u, scale):
    """A point given as metres from the hip point, in armature units."""
    return Vector((side_x, -f, u)) / scale


def _update():
    bpy.context.view_layer.update()


def _aim(rig, bone, child, target):
    """Turn `bone` about its head so that `child`'s head lies towards `target`."""
    pb = rig.pose.bones[bone]
    head = pb.head.copy()
    turn = (rig.pose.bones[child].head - head).rotation_difference(target - head).to_matrix().to_4x4()
    pb.matrix = Matrix.Translation(head) @ turn @ Matrix.Translation(-head) @ pb.matrix
    _update()


def _reach(rig, names, side, target, pole):
    """Two-bone reach: the end joint of names[0..2] goes to `target` (as far as it can), the middle joint bending towards `pole`."""
    upper, lower, end = (f"{n}_{side}" for n in names)
    bones = rig.pose.bones
    root = bones[upper].head.copy()
    a, b = (bones[lower].head - root).length, (bones[end].head - bones[lower].head).length
    to = target - root
    d = min(max(to.length, abs(a - b) + 1e-4), a + b - 1e-4)
    u = to.normalized()
    w = (pole - u * pole.dot(u)).normalized()
    cos = (a * a + d * d - b * b) / (2 * a * d)
    mid = root + (u * cos + w * math.sqrt(max(0.0, 1 - cos * cos))) * a
    _aim(rig, upper, lower, mid)
    _aim(rig, lower, end, root + u * d)


def hip_point(rig):
    return (rig.pose.bones["thigh_l"].head + rig.pose.bones["thigh_r"].head) / 2


def _pose(rig, t, layout):
    spec = LAYOUTS[layout]
    scale = rig.scale.x
    breath = math.sin(4 * math.pi * t)
    lean = spec["lean"]
    gp_clips.turn(rig, "pelvis", x=-lean * 0.7)
    gp_clips.turn(rig, "spine_01", x=-lean * 0.3 + 0.4 * breath)
    gp_clips.turn(rig, "spine_02", x=0.8 * breath)
    gp_clips.turn(rig, "neck_01", x=lean * 0.5)
    gp_clips.turn(rig, "Head", x=lean * 0.45 + 1.0 * breath, z=4.0 * math.sin(2 * math.pi * t))
    gp_clips.turn(rig, "pelvis", shift=tuple(-hip_point(rig)))
    for side, sgn in (("l", 1), ("r", -1)):
        _legs(rig, side, sgn, spec, scale)
        _arms(rig, side, sgn, spec, scale)


def _legs(rig, side, sgn, spec, scale):
    f, u, x = spec["ankle"]
    ax, af, au = spec["knee"]
    _reach(rig, KNEE_SPLIT, side, _local(sgn * x, f, u, scale), Vector((sgn * ax, -af, au)))
    toe = rig.pose.bones[f"ball_{side}"].head
    foot = rig.pose.bones[f"foot_{side}"].head
    flat = Vector((0.0, -0.149, -0.089)).normalized() * (toe - foot).length      # the sole's own slope, so it lies flat
    _aim(rig, f"foot_{side}", f"ball_{side}", foot + flat)


def _arms(rig, side, sgn, spec, scale):
    f, u, x = spec["wrist"]
    ax, af, au = spec["elbow"]
    _reach(rig, ARM, side, _local(sgn * x, f, u, scale), Vector((sgn * ax, -af, au)))
    hand = rig.pose.bones[f"hand_{side}"].head.copy()
    _aim(rig, f"hand_{side}", f"middle_01_{side}", hand + Vector((-sgn * 0.25, -1.0, -0.1)))


def pose_of(layout):
    """The pose function for one layout, taking (rig, t) like the clips in gp_clips."""
    return lambda rig, t: _pose(rig, t, layout)


POSES = {name: pose_of(name) for name in LAYOUTS}
driving = POSES["Drive"]
riding = POSES["Ride"]
