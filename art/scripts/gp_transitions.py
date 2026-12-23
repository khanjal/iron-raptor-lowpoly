"""The people's one-shot clips between two loops: SitDown (Idle to Sit) and StandUp (Sit to Idle). gp_clips.py adds them to its CLIPS.

A move starts on the first key of one loop and ends on the first key of another, exactly, so a game can cut from loop to move to loop. It is made from
tracks in seconds (clip_kit.curve): where the hips are, how far the trunk leans, the head and eyes, how far the other bones are from the first pose to
the last, how much the hands are held on the thighs, and the steps of each foot. The root never moves: where the two loops have the feet in different
places, the move takes real steps. Another move (lying down, getting into a car, a work action) is another Move with its own tracks.

What the game has to know (at a person's own size): Sit has its hips 0.04 behind the root and its soles about 0.35 m (adults; 0.24 the child) ahead of
where Idle has them. Its seat is under the hips, so a chair goes at the root facing the person's way, and SitDown steps forward out of it before sitting.
"""

import math
from typing import NamedTuple

import bpy
from mathutils import Matrix, Vector

import clip_kit
from clip_kit import curve

FPS = 60
SIDES = (("l", 1), ("r", -1))
LEGS = tuple(f"{bone}_{side}" for side in "lr" for bone in ("thigh", "calf", "foot", "ball"))
ARMS = ("upperarm", "lowerarm", "hand")
# the lean of the trunk and how it is shared down the back; the neck and head take some of it back, so the face stays ahead
BACK = (("pelvis", 0.45), ("spine_01", 0.25), ("spine_02", 0.2), ("spine_03", 0.1))
LOOK_BACK = (("neck_01", -0.2), ("Head", -0.35))
ON_THIGH = 0.5                        # the part of the way from hip to knee where a wrist rests
THIGH_DEEP = (0.095, 0.125)           # from the thigh's bone to where the wrist lies on it, armature units: trousers, a long skirt


class Move(NamedTuple):
    seconds: float
    start: str                        # the loops it goes from and to
    end: str
    seated: str                       # which of the two sits
    steps: dict                       # side -> [(from seconds, to seconds, part of the way from the first place to the last, lift)]
    hips: tuple                       # keys of (x armature units), (y: named places) and (z: named places); see _hip
    lean: tuple                       # degrees forward
    blend: tuple                      # how far every other bone is from the first pose to the last
    hands: tuple                      # how much the hands are on the thighs (0..1)
    head: tuple                       # (time, (yaw, pitch)) of the head, added to the poses'; +yaw to the person's left, +pitch up
    eyes: tuple                       # the same for the eyes
    twist: tuple                      # degrees the chest turns with the head
    over: tuple = (0.0, 0.0)          # where the hips stand over the feet: (y from the ankles, z from standing height), armature units


# Sitting down: a glance back at the seat, two steps out to where the feet will be, then the hips back and down while the trunk leans out over the
# feet, the hands to the thighs, and the trunk comes upright with a small settle.
SIT_DOWN = Move(
    seconds=1.4, start="Idle", end="Sit", seated="Sit",
    steps={"l": [(0.14, 0.40, 1.0, 0.055)], "r": [(0.40, 0.66, 1.0, 0.055)]},
    hips=(((0.06, 0.0), (0.2, -0.035), (0.34, -0.03), (0.48, 0.035), (0.6, 0.02), (0.75, 0.0)),
          ((0.14, "start"), (0.40, "mid"), (0.68, "over"), (1.16, "end")),
          ((0.1, "start"), (0.3, "dip"), (0.66, "dip"), (1.14, "end"), (1.24, "settle"), (1.4, "end"))),
    lean=((0.0, 0.0), (0.5, 4.0), (0.93, 46.0), (1.28, -3.0), (1.4, 0.0)),
    blend=((0.45, 0.0), (1.32, 1.0)),
    hands=((0.55, 0.0), (0.88, 1.0), (1.05, 1.0), (1.36, 0.0)),
    head=((0.04, (0.0, 0.0)), (0.34, (62.0, -16.0)), (0.56, (62.0, -16.0)), (0.86, (0.0, 0.0))),
    eyes=((0.0, (0.0, 0.0)), (0.16, (24.0, -10.0)), (0.56, (20.0, -10.0)), (0.74, (0.0, 0.0))),
    twist=((0.1, 0.0), (0.4, 18.0), (0.58, 16.0), (0.88, 0.0)),
    over=(0.03, -0.012),
)
# Getting up: the feet drawn back under the knees, a lean out over them with the hands on the thighs, a push up as the knees straighten and the hips come
# forward, then a step back to where Idle stands, and settle.
STAND_UP = Move(
    seconds=1.4, start="Sit", end="Idle", seated="Sit",
    steps={"l": [(0.04, 0.24, 0.42, 0.03), (0.94, 1.15, 1.0, 0.045)], "r": [(0.24, 0.44, 0.42, 0.03), (1.15, 1.36, 1.0, 0.045)]},
    hips=(((0.02, 0.0), (0.14, -0.02), (0.34, 0.02), (0.5, 0.0), (0.92, 0.0), (1.03, -0.035), (1.14, 0.0), (1.25, 0.035), (1.38, 0.0)),
          ((0.46, "start"), (0.96, "over"), (1.34, "end")),
          ((0.14, "start"), (0.55, "lift"), (1.02, "rise"), (1.36, "end"))),
    lean=((0.12, 0.0), (0.6, 44.0), (1.14, 3.0), (1.36, 0.0)),
    blend=((0.6, 0.0), (1.28, 1.0)),
    hands=((0.08, 0.0), (0.4, 1.0), (0.66, 1.0), (1.02, 0.0)),
    head=((0.0, (0.0, 0.0)), (0.3, (0.0, -12.0)), (0.55, (0.0, -6.0)), (1.05, (0.0, 0.0))),
    eyes=((0.0, (0.0, 0.0)), (0.2, (0.0, -10.0)), (0.6, (0.0, 0.0))),
    twist=((0.0, 0.0), (1.4, 0.0)),
    over=(0.04, -0.014),
)


def _snapshot(rig, gp, clip):
    """One loop's first pose: every bone's turn, and where the hips and ankles are."""
    gp.reset(rig)
    gp.CLIPS[clip][0](rig, 0.0)
    bpy.context.view_layer.update()
    pose = rig.pose.bones
    return {"turns": {pb.name: pb.rotation_quaternion.copy() for pb in pose},
            "hip": pose["pelvis"].head.copy(),
            "ankle": {s: pose[f"foot_{s}"].head.copy() for s, _ in SIDES}}


def _foot(steps, first, last, s):
    """The ankle at s seconds: still between its steps, over the floor in a low arc during one."""
    was = 0.0
    for begin, finish, to, lift in steps:
        if s < begin:
            break
        if s < finish:
            q = (s - begin) / (finish - begin)
            at = first.lerp(last, was + (to - was) * q * q * (3 - 2 * q))
            at.z += lift * math.sin(math.pi * q) ** 2 + 0.012 * math.sin(math.pi * q)
            return at
        was = to
    return first.lerp(last, was)


def _hip(move, a, b, s):
    """Where the pelvis starts at s seconds. The named places: the first and last pose's; "over" the feet where they stand in between; "mid", half way
    there; "dip", a little lower than at first; "settle", a little lower than at last; "rise", the standing height over the feet;
    "lift", a little higher than at first, as the trunk leans out and the hips roll off the back of the seat."""
    sitting, standing = (a, b) if move.start == move.seated else (b, a)
    feet = (sitting["ankle"]["l"].y + sitting["ankle"]["r"].y) / 2
    if move.start == move.seated:                              # drawn back first: the feet are that part of the way to where they end
        feet += (standing["ankle"]["l"].y - sitting["ankle"]["l"].y) * move.steps["l"][0][2]
    over = feet + move.over[0]
    named_y = {"start": a["hip"].y, "end": b["hip"].y, "over": over, "mid": (a["hip"].y + over) / 2}
    named_z = {"start": a["hip"].z, "end": b["hip"].z, "dip": a["hip"].z - 0.03, "settle": b["hip"].z - 0.014,
               "rise": standing["hip"].z + move.over[1], "lift": a["hip"].z + 0.046}
    xs, ys, zs = move.hips
    return Vector((curve(s, list(xs)), curve(s, [(t, named_y[n]) for t, n in ys]), curve(s, [(t, named_z[n]) for t, n in zs])))


def _within_reach(rig, gp, ankles):
    """Lower the pelvis where a leg would have to stretch past straight to keep its foot."""
    thigh, shin = gp.leg_parts(rig)
    drop = 0.0
    for side, _ in SIDES:
        hip, ankle = rig.pose.bones[f"thigh_{side}"].head, ankles[side]
        flat = math.hypot(ankle.x - hip.x, ankle.y - hip.y)
        high = ankle.z + math.sqrt(max(0.0, ((thigh + shin) * 0.997) ** 2 - flat * flat))
        drop = max(drop, hip.z - high)
    if drop > 0:
        gp.turn(rig, "pelvis", shift=(0.0, 0.0, -drop))


def _hands(rig, weight):
    """Lay the palms on the thighs, fingers to the knees, `weight` of the way from where the blended arms have them."""
    names = [f"{bone}_{side}" for side, _ in SIDES for bone in ARMS]
    free = {name: rig.pose.bones[name].rotation_quaternion.copy() for name in names}
    for side, sgn in SIDES:
        thigh, knee = rig.pose.bones[f"thigh_{side}"].head, rig.pose.bones[f"calf_{side}"].head
        along = (knee - thigh).normalized()
        out = Vector((0.0, along.z, -along.y)).normalized()                       # off the top of a level thigh, the front of a hanging one
        wrist = thigh.lerp(knee, ON_THIGH) + out * THIGH_DEEP[bool(rig.get("skirted"))]
        flat = Matrix.Rotation(math.radians(14), 3, "X") @ Matrix.Rotation(math.radians(-sgn * 80), 3, "Z")
        clip_kit.plant(rig, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", wrist,
                       flat @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3(), (sgn, 1.0, 0.0))
    for name, turn in free.items():
        pb = rig.pose.bones[name]
        pb.rotation_quaternion = turn.slerp(pb.rotation_quaternion.copy(), weight)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def play(rig, t, gp, move):
    """Pose the rig at t (0..1) of a move."""
    a, b = _snapshot(rig, gp, move.start), _snapshot(rig, gp, move.end)
    s = t * move.seconds
    gp.reset(rig)
    share = curve(s, list(move.blend))
    for pb in rig.pose.bones:
        if pb.name not in LEGS and pb.name != "pelvis":
            pb.rotation_quaternion = a["turns"][pb.name].slerp(b["turns"][pb.name], share)
    bpy.context.view_layer.update()
    lean, twist = curve(s, list(move.lean)), curve(s, list(move.twist))
    for name, part in BACK:
        gp.turn(rig, name, x=lean * part, z=twist * (0.1 if name == "pelvis" else 0.3))
    for name, part in LOOK_BACK:
        gp.turn(rig, name, x=lean * part)
    gp.turn(rig, "pelvis", shift=_hip(move, a, b, s) - rig.pose.bones["pelvis"].head)
    ankles = {side: _foot(move.steps[side], a["ankle"][side], b["ankle"][side], s) for side, _ in SIDES}
    _within_reach(rig, gp, ankles)
    for side, _ in SIDES:
        gp.plant_foot(rig, side, ankles[side])
    weight = curve(s, list(move.hands))
    if weight > 0:
        _hands(rig, weight)
    gp.look_to(rig, curve(s, list(move.head)), curve(s, list(move.eyes)))


MOVES = {"SitDown": SIT_DOWN, "StandUp": STAND_UP}


def clips(gp):
    """{name: (pose(rig, t), frames)} as gp_clips.CLIPS has them; gp: gp_clips' own names."""
    return {name: (lambda rig, t, move=move: play(rig, t, gp, move), round(move.seconds * FPS)) for name, move in MOVES.items()}
