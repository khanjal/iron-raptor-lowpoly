"""The people's one-shot clips between two loops: SitDown (Idle to Sit) and StandUp (Sit to Idle). gp_clips.py adds them to its CLIPS.

A move goes from the first key of one loop to the first key of another, so a game can cut from loop to move to loop. It is made from tracks in seconds
(clip_kit.curve): where the hips are between the two places, how far the trunk leans, the head and eyes, how far the other bones are from the first pose
to the last, how much the hands are held on the thighs, and when each foot moves. Another move (lying down, getting into a car) is another Move.

The root never moves. SitDown is played with the root where the person stands, the chair behind, and ends in Sit's pose `offset` behind the root; the game
then moves the root that far back and plays Sit. StandUp is played at the standing root and starts in Sit's pose `offset` behind it. The offset, the chair's
place and the event times of each person are in art/data/sit_moves.json (gp_seat.py measures them).
"""

import json
import math
from typing import NamedTuple

import bpy
from mathutils import Vector

import common
import gp_seat
from clip_kit import curve

FPS = 60
SIDES = (("l", 1), ("r", -1))
LEGS = tuple(f"{bone}_{side}" for side in "lr" for bone in ("thigh", "calf", "foot", "ball"))
# the lean of the trunk and how it is shared down the back; the neck and head take some of it back, so the face stays ahead
BACK = (("pelvis", 0.45), ("spine_01", 0.25), ("spine_02", 0.2), ("spine_03", 0.1))
LOOK_BACK = (("neck_01", -0.2), ("Head", -0.35))
TOE_DOWN = 8.0                        # degrees a hanging foot points down
DATA = common.REPO / "art" / "data" / "sit_moves.json"


class Move(NamedTuple):
    seconds: float
    start: str                        # the loops it goes from and to
    end: str
    feet: dict                        # "floor" / "dangle" -> side -> (from seconds, to seconds, lift) of its one move from the first place to the last
    y: tuple                          # keys of how far the hips are from the first place to the last, ahead and back
    z: tuple                          # the same, up and down
    bump: tuple                       # keys of an extra height (armature units)
    lean: tuple                       # degrees forward
    pressed: tuple                    # how flat skirts and coats are pressed (the shape key gp_seat.SHAPE)
    blend: tuple                      # how far every other bone is from the first pose to the last
    hands: tuple                      # how much the hands are on the thighs (0..1)
    head: tuple                       # (time, (yaw, pitch)) of the head, added to the poses'; +yaw to the person's left, +pitch up
    eyes: tuple                       # the same for the eyes
    twist: tuple                      # degrees the chest turns with the head
    events: dict                      # name -> seconds, what a game may want to time a sound or a chair to


# Sitting down: a glance back at the seat, then the hips back and down while the trunk leans out over the feet, the hands to the thighs, a soft landing,
# the trunk upright with a small settle, and the feet moved out under the knees once the seat has the weight.
SIT_DOWN = Move(
    seconds=1.4, start="Idle", end="Sit",
    feet={"floor": {"l": (0.98, 1.16, 0.022), "r": (1.16, 1.34, 0.022)}, "dangle": {"l": (0.66, 1.16, 0.0), "r": (0.70, 1.20, 0.0)}},
    y=((0.34, 0.0), (1.04, 1.0)),
    z=((0.36, 0.0), (0.66, 0.4), (1.1, 1.0)),
    bump=((0.1, 0.0), (0.3, -0.02), (0.55, 0.0), (1.1, 0.0), (1.2, -0.008), (1.38, 0.0)),
    lean=((0.2, 0.0), (0.72, 44.0), (1.0, 30.0), (1.28, -3.0), (1.4, 0.0)),
    pressed=((0.5, 0.0), (0.95, 1.0)),
    blend=((0.45, 0.0), (1.32, 1.0)),
    hands=((0.45, 0.0), (0.85, 1.0), (1.4, 1.0)),
    head=((0.04, (0.0, 0.0)), (0.32, (62.0, -18.0)), (0.5, (62.0, -18.0)), (0.82, (0.0, 0.0))),
    eyes=((0.0, (0.0, 0.0)), (0.16, (24.0, -12.0)), (0.5, (20.0, -12.0)), (0.7, (0.0, 0.0))),
    twist=((0.1, 0.0), (0.36, 18.0), (0.52, 16.0), (0.82, 0.0)),
    events={"seat": 1.1},
)
# Getting up: the feet drawn back under the knees, a lean out over them with the hands on the thighs, the hips forward off the seat, a push up as the knees
# straighten, and settle.
STAND_UP = Move(
    seconds=1.4, start="Sit", end="Idle",
    feet={"floor": {"l": (0.04, 0.22, 0.022), "r": (0.22, 0.4, 0.022)}, "dangle": {"l": (0.4, 0.9, 0.0), "r": (0.44, 0.94, 0.0)}},
    y=((0.4, 0.0), (1.1, 1.0)),
    z=((0.56, 0.0), (1.2, 1.0)),
    bump=((0.3, 0.0), (0.55, 0.012), (0.8, 0.0), (1.14, 0.0), (1.24, 0.012), (1.38, 0.0)),
    lean=((0.2, 0.0), (0.64, 44.0), (1.18, 3.0), (1.38, 0.0)),
    pressed=((0.55, 1.0), (1.0, 0.0)),
    blend=((0.6, 0.0), (1.28, 1.0)),
    hands=((0.0, 1.0), (0.66, 1.0), (1.06, 0.0)),
    head=((0.0, (0.0, 0.0)), (0.3, (0.0, -12.0)), (0.55, (0.0, -6.0)), (1.05, (0.0, 0.0))),
    eyes=((0.0, (0.0, 0.0)), (0.2, (0.0, -10.0)), (0.6, (0.0, 0.0))),
    twist=((0.0, 0.0), (1.4, 0.0)),
    events={"off": 0.62},
)
MOVES = {"SitDown": SIT_DOWN, "StandUp": STAND_UP}


def _snapshot(rig, gp, clip, behind):
    """One loop's first pose, `behind` (armature units) back from the root: every bone's turn, and where the hips and ankles are."""
    gp.reset(rig)
    gp.CLIPS[clip][0](rig, 0.0)
    bpy.context.view_layer.update()
    pose = rig.pose.bones
    back = Vector((0.0, behind if clip == "Sit" else 0.0, 0.0))
    return {"turns": {pb.name: pb.rotation_quaternion.copy() for pb in pose},
            "hip": pose["pelvis"].head + back,
            "ankle": {s: pose[f"foot_{s}"].head + back for s, _ in SIDES}}


def _foot(window, first, last, s):
    """(the ankle, how far it has gone) at s seconds: still before and after its one move, in a low arc during it."""
    begin, finish, lift = window
    q = max(0.0, min(1.0, (s - begin) / (finish - begin)))
    gone = q * q * (3 - 2 * q)
    at = first.lerp(last, gone)
    at.z += lift * math.sin(math.pi * q) ** 2 + 0.5 * lift * math.sin(math.pi * q)
    return at, gone


def _within_reach(rig, gp, ankles, dangle):
    """Where a leg would have to stretch past straight: lift its foot toward the hip (short legs, off the floor anyway) or lower the pelvis."""
    thigh, shin = gp.leg_parts(rig)
    drop = 0.0
    for side, _ in SIDES:
        hip, ankle = rig.pose.bones[f"thigh_{side}"].head, ankles[side]
        reach = (thigh + shin) * 0.997
        if dangle:
            away = ankle - hip
            if away.length > reach:
                ankles[side] = hip + away * (reach / away.length)
        else:
            flat = math.hypot(ankle.x - hip.x, ankle.y - hip.y)
            drop = max(drop, hip.z - ankle.z - math.sqrt(max(0.0, reach * reach - flat * flat)))
    if drop > 0:
        gp.turn(rig, "pelvis", shift=(0.0, 0.0, -drop))


def _upper(rig, gp, move, ends, s):
    """Everything but the legs and where the hips are: the bones on their way from the first pose to the last, the lean and twist of the trunk."""
    a, b = ends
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


def _hips(rig, gp, move, ends, s):
    a, b = ends
    y, z = curve(s, list(move.y)), curve(s, list(move.z))
    hip = Vector((0.0, a["hip"].y + (b["hip"].y - a["hip"].y) * y, a["hip"].z + (b["hip"].z - a["hip"].z) * z + curve(s, list(move.bump))))
    gp.turn(rig, "pelvis", shift=hip - rig.pose.bones["pelvis"].head)


def _legs(rig, gp, move, ends, s, fit):
    """Put the feet where they are at s, and raise the hips (and hanging feet) until nothing passes through the seat."""
    a, b = ends
    dangle = bool(fit) and fit["dangle"]
    moved = {side: _foot(move.feet["dangle" if dangle else "floor"][side], a["ankle"][side], b["ankle"][side], s) for side, _ in SIDES}
    ankles = {side: found[0] for side, found in moved.items()}
    _within_reach(rig, gp, ankles, dangle)

    def plant():
        for side, _ in SIDES:
            sitting = moved[side][1] if move.end == "Sit" else 1.0 - moved[side][1]
            gp.plant_foot(rig, side, ankles[side], TOE_DOWN * sitting if dangle else 0.0)

    plant()
    if fit:
        _ride_over(rig, gp, fit, curve(s, list(move.pressed)), ankles, plant)


def _ride_over(rig, gp, fit, pressed, ankles, plant):
    """Raise the hips, and with them hanging feet, until nothing from the waist to the knees is in the seat."""
    body = gp_seat.Body(rig)
    body.press(pressed)
    for _ in range(6):
        rise = gp_seat.short_of(rig, body, fit["chair"] - fit["offset"])
        if rise <= 0.001:
            return
        up = 1.2 * rise / rig.scale.x
        gp.turn(rig, "pelvis", shift=(0.0, 0.0, up))
        if fit["dangle"]:                                 # short legs hop up: the knees only come over the edge with the feet off the floor
            for side, _ in SIDES:
                ankles[side].z += up
        plant()


def play(rig, t, gp, move):
    """Pose the rig at t (0..1) of a move."""
    fit = gp_seat.fit(rig, gp)
    behind = fit["offset"] / rig.scale.x if fit else 0.0
    ends = _snapshot(rig, gp, move.start, behind), _snapshot(rig, gp, move.end, behind)
    s = t * move.seconds
    gp.reset(rig)
    _upper(rig, gp, move, ends, s)
    _hips(rig, gp, move, ends, s)
    _legs(rig, gp, move, ends, s, fit)
    weight = curve(s, list(move.hands))
    if weight > 0:
        gp_seat.lay_hands(rig, gp_seat.depths(rig), weight=weight)
    gp.look_to(rig, curve(s, list(move.head)), curve(s, list(move.eyes)))


def record(rig, who):
    """Write what a game needs about this person's sitting into art/data/sit_moves.json, under its model id."""
    fit = gp_seat.read(rig)
    data = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    data[who] = {"offset": round(fit["offset"], 5), "seat": gp_seat.SEAT_TOP, "chair": round(fit["chair"], 4), "dangle": fit["dangle"],
                 "events": {name: move.events for name, move in MOVES.items()}}
    DATA.write_text(json.dumps(dict(sorted(data.items())), indent=1) + "\n", encoding="utf-8", newline="\n")


def pressed(clip, t):
    """How flat the seat of a skirt or coat is at t (0..1) of a clip."""
    if clip in MOVES:
        move = MOVES[clip]
        return curve(t * move.seconds, list(move.pressed))
    return 1.0 if clip == "Sit" else 0.0


def clips(gp):
    """{name: (pose(rig, t), frames)} as gp_clips.CLIPS has them; gp: gp_clips' own names."""
    return {name: (lambda rig, t, move=move: play(rig, t, gp, move), round(move.seconds * FPS)) for name, move in MOVES.items()}
