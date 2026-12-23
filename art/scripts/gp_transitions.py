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
ARMS = ("upperarm", "lowerarm", "hand")
LEGS = tuple(f"{bone}_{side}" for side in "lr" for bone in ("thigh", "calf", "foot", "ball"))
# the lean of the trunk and how it is shared down the back; the neck and head take some of it back, so the face stays ahead
BACK = (("pelvis", 0.45), ("spine_01", 0.25), ("spine_02", 0.2), ("spine_03", 0.1))
LOOK_BACK = (("neck_01", -0.2), ("Head", -0.35))
DATA = common.REPO / "art" / "data" / "sit_moves.json"


class Move(NamedTuple):
    seconds: float
    start: str                        # the loops it goes from and to
    end: str
    feet: dict                        # "floor" / "dangle" -> side -> (from seconds, to seconds, lift) of its one move from the first place to the last
    y: tuple                          # keys of how far the hips are from the first place to the last, ahead and back
    z: tuple                          # the same, up and down
    hop: tuple                        # (y keys, z keys) instead, for legs too short to reach the floor sitting: down to the edge, a push up and back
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
    feet={"floor": {"l": (0.98, 1.16, 0.022), "r": (1.16, 1.34, 0.022)}, "dangle": {"l": (0.74, 1.14, 0.0), "r": (0.76, 1.16, 0.0)}},
    hop=(((0.36, 0.0), (0.74, 0.18), (1.1, 1.0)), ((0.36, 0.0), (0.74, 1.0), (0.92, 1.3), (1.12, 1.0))),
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
    feet={"floor": {"l": (0.04, 0.22, 0.022), "r": (0.22, 0.4, 0.022)}, "dangle": {"l": (0.24, 0.62, 0.0), "r": (0.26, 0.64, 0.0)}},
    hop=(((0.2, 0.0), (0.64, 0.82), (1.1, 1.0)), ((0.2, 0.0), (0.42, -0.05), (0.64, 0.0), (1.22, 1.0))),
    y=((0.4, 0.0), (1.1, 1.0)),
    z=((0.56, 0.0), (1.34, 1.0)),
    bump=((0.3, 0.0), (0.55, 0.012), (0.67, 0.012), (0.85, 0.0), (1.15, -0.008), (1.4, 0.0)),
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
    standing = a if move.start == "Idle" else b
    for pb in rig.pose.bones:
        if pb.name.startswith(ARMS):                          # the arms hang as standing; _hands takes them to the thighs
            pb.rotation_quaternion = standing["turns"][pb.name]
        elif pb.name not in LEGS and pb.name != "pelvis":
            pb.rotation_quaternion = a["turns"][pb.name].slerp(b["turns"][pb.name], share)
    bpy.context.view_layer.update()
    lean, twist = curve(s, list(move.lean)), curve(s, list(move.twist))
    for name, part in BACK:
        gp.turn(rig, name, x=lean * part, z=twist * (0.1 if name == "pelvis" else 0.3))
    for name, part in LOOK_BACK:
        gp.turn(rig, name, x=lean * part)


def _hips(rig, gp, move, ends, s, dangle):
    a, b = ends
    across, up = move.hop if dangle else (move.y, move.z)
    y, z = curve(s, list(across)), curve(s, list(up))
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
            gp.plant_foot(rig, side, ankles[side], fit["toe"] * sitting if fit else 0.0)

    plant()
    if fit:
        airborne = {side: min(1.0, 3.0 * (moved[side][1] if move.end == "Sit" else 1.0 - moved[side][1])) if dangle else 0.0 for side, _ in SIDES}
        _ride_over(rig, gp, fit, curve(s, list(move.pressed)), ankles, airborne, plant)


def _ride_over(rig, gp, fit, pressed, ankles, airborne, plant):
    """Raise the hips, and with them feet that have left the floor, until nothing from the waist to the knees is in the seat."""
    body = gp_seat.Body(rig)
    body.press(pressed)
    for _ in range(10):
        rise = gp_seat.short_of(rig, body, fit["chair"] - fit["offset"])
        if rise <= 0.001:
            return
        up = 2.0 * rise / rig.scale.x                        # the thigh over the front edge rises less than the hip does
        gp.turn(rig, "pelvis", shift=(0.0, 0.0, up))
        for side, _ in SIDES:
            ankles[side].z += up * airborne[side]
        plant()


def _hands(rig, move, s, fit, moment):
    """The hands on their way to or from the thighs, kept out of the belly, the legs and the seat."""
    weight = curve(s, list(move.hands))
    arms = gp_seat.Arms(rig, curve(s, list(move.pressed)))
    for n, side in enumerate("lr"):
        if moment in (0.0, 1.0):                              # the ends are the loops' own poses
            if weight > 0.0:
                gp_seat.lay_hand(rig, side, gp_seat.depths(rig)[n], place=fit["arm"][n])
            continue
        gp_seat.keep_hand_out(rig, arms, side, gp_seat.depths(rig)[n], weight, fit["chair"] - fit["offset"], fit["arm"][n])


def play(rig, t, gp, move):
    """Pose the rig at t (0..1) of a move."""
    fit = gp_seat.fit(rig, gp)
    behind = fit["offset"] / rig.scale.x if fit else 0.0
    ends = _snapshot(rig, gp, move.start, behind), _snapshot(rig, gp, move.end, behind)
    s = t * move.seconds
    gp.reset(rig)
    _upper(rig, gp, move, ends, s)
    _hips(rig, gp, move, ends, s, bool(fit) and fit["dangle"])
    _legs(rig, gp, move, ends, s, fit)
    if fit:
        _hands(rig, move, s, fit, t)
    gp.look_to(rig, curve(s, list(move.head)), curve(s, list(move.eyes)))


def record(rig, who):
    """Write what a game needs about this person's sitting into art/data/sit_moves.json, under its model id."""
    fit = gp_seat.read(rig)
    data = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    data[who] = {"offset": round(fit["offset"], 5), "seat": gp_seat.SEAT_TOP, "chair": round(fit["chair"], 4), "dangle": fit["dangle"],
                 "events": {name: move.events for name, move in MOVES.items()}}
    data["_about"] = ABOUT
    DATA.write_text(json.dumps(dict(sorted(data.items(), key=lambda item: (item[0] != "_about", item[0]))), indent=1) + "\n", encoding="utf-8", newline="\n")


ABOUT = {
    "what": "How each person sits down on a chair and gets up, one entry per model id. Clips SitDown, Sit and StandUp of the model.",
    "units": "metres in the world, at the model's own size (no further scaling), and seconds from the start of the clip",
    "axes": "distances are along the person's facing direction: in the GLB +z is forward (Blender -y); up is +y. Positive means forward.",
    "before": "the person stands with the root on the floor, back to the chair, facing away from it; the chair's centre is (offset - chair) behind the root",
    "offset": "how far BEHIND the standing root the Sit root is. Play SitDown at the standing root; when it ends, move the root back by offset and start Sit. To get up, move the root forward by offset and start StandUp.",
    "chair": "the chair seat's centre, measured forward from the Sit root (negative: behind it)",
    "seat": "the seat top's height above the floor; the measurements hold for a seat 0.42 m wide (x) and 0.404 m deep, with the backrest's face 0.164 m behind its centre",
    "dangle": "true: legs too short to keep the feet down: they leave the floor in SitDown and StandUp; sitting, the toes reach down where they can (nothing to do; it is in the clips)",
    "events": "SitDown seat: the weight reaches the seat. StandUp off: the body leaves the seat.",
}


def pressed(clip, t):
    """How flat the seat of a skirt or coat is at t (0..1) of a clip."""
    if clip in MOVES:
        move = MOVES[clip]
        return curve(t * move.seconds, list(move.pressed))
    return 1.0 if clip == "Sit" else 0.0


def clips(gp):
    """{name: (pose(rig, t), frames)} as gp_clips.CLIPS has them; gp: gp_clips' own names."""
    return {name: (lambda rig, t, move=move: play(rig, t, gp, move), round(move.seconds * FPS)) for name, move in MOVES.items()}
