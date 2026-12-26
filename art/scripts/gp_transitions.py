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
from typing import NamedTuple, Optional

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import common
import gp_seat
import seat_tail
from clip_kit import curve

FPS = 60
SIDES = (("l", 1), ("r", -1))
ARMS = ("upperarm", "lowerarm", "hand")
SPREAD = 4                # keys either side over which a correction is carried, so that nothing jumps
EASE = 6                  # keys over which the arms leave Idle's hanging and come back to it
ON_EDGE = 0.05            # metres the hips are ahead of the seat's front edge when they meet it, so that the thighs never cross it
LEGS = tuple(f"{bone}_{side}" for side in "lr" for bone in ("thigh", "calf", "foot", "ball"))
# the lean of the trunk and how it is shared down the back; the neck and head take some of it back, so the face stays ahead
BACK = (("pelvis", 0.45), ("spine_01", 0.25), ("spine_02", 0.2), ("spine_03", 0.1))
LOOK_BACK = (("neck_01", -0.2), ("Head", -0.35))
SOFT = 0.002              # the weight of keeping to the measured heights against keeping them smooth: about five keys of ease in and out
DIP = 0.002               # metres the smoothed hips may pass under what keeping out of the seat takes
ROUNDS = 20000            # steps of the smoothing
REACH_OVER = 0.2          # armature units over the highest, to read how high the legs let the hips be
FLICK = 0.018             # metres: a hand this much faster in one key than in the keys on both sides flicks
CALM = (4, 9)             # keys either side of a flick that are smoothed in full, and where the smoothing has faded out
DATA = common.REPO / "art" / "data" / "sit_moves.json"


class Move(NamedTuple):
    seconds: float
    start: str                        # the loops it goes from and to
    end: str
    feet: dict                        # "floor" / "dangle" -> side -> (from seconds, to seconds, lift) of its one move from the first place to the last
    y: tuple                          # keys of how far the hips are from the first place to the last, ahead and back; None: on the seat's front edge
    z: tuple                          # the same, up and down: one way only, to or from the seat's height
    lean: tuple                       # degrees forward
    pressed: tuple                    # how flat skirts and coats are pressed (the shape key gp_seat.SHAPE)
    blend: tuple                      # how far every other bone is from the first pose to the last
    hands: tuple                      # how much the hands are on the thighs (0..1)
    head: tuple                       # (time, (yaw, pitch)) of the head, added to the poses'; +yaw to the person's left, +pitch up
    eyes: tuple                       # the same for the eyes
    twist: tuple                      # degrees the chest turns with the head
    events: dict                      # name -> seconds, what a game may want to time a sound or a chair to
    through: bool = False             # the hips go on through the middle key of y instead of stopping at it
    legs_up: Optional[float] = None   # from when (sitting down) or until when (getting up) short legs may be raised; None: while the hips are down


# Sitting down: a glance back at the seat, then the hips down in one curve onto the seat's front edge while the trunk leans out over the standing feet, the
# hands to the thighs; then the hips slide back along the seat, the trunk comes upright, and only then do the feet move to where Sit has them.
SIT_DOWN = Move(
    seconds=1.6, start="Idle", end="Sit",
    feet={"floor": {"l": (1.2, 1.38, 0.022), "r": (1.38, 1.56, 0.022)}, "dangle": {"l": (1.3, 1.55, 0.0), "r": (1.32, 1.57, 0.0)}},
    y=((0.34, 0.0), (1.0, None), (1.42, 1.0)),
    z=((0.36, 0.0), (1.0, 1.0)),
    lean=((0.2, 0.0), (0.72, 44.0), (1.05, 30.0), (1.5, 0.0)),
    pressed=((0.4, 0.0), (0.85, 1.0)),
    blend=((0.45, 0.0), (1.52, 1.0)),
    hands=((0.45, 0.0), (0.9, 1.0), (1.6, 1.0)),
    head=((0.04, (0.0, 0.0)), (0.32, (62.0, -18.0)), (0.5, (62.0, -18.0)), (0.82, (0.0, 0.0))),
    eyes=((0.0, (0.0, 0.0)), (0.16, (24.0, -12.0)), (0.5, (20.0, -12.0)), (0.7, (0.0, 0.0))),
    twist=((0.1, 0.0), (0.36, 18.0), (0.52, 16.0), (0.82, 0.0)),
    events={"seat": 1.0},
)
# Getting up: the hips slide forward along the seat to its edge with the hands on the thighs while the feet come down, then a lean out over them and up in
# one curve as the knees straighten.
STAND_UP = Move(
    seconds=1.6, start="Sit", end="Idle",
    feet={"floor": {"l": (0.04, 0.22, 0.022), "r": (0.22, 0.4, 0.022)}, "dangle": {"l": (0.04, 0.34, 0.0), "r": (0.06, 0.36, 0.0)}},
    y=((0.24, 0.0), (0.72, None), (1.32, 1.0)),
    z=((0.6, 0.0), (1.54, 1.0)),
    lean=((0.2, 0.0), (0.8, 44.0), (1.36, 3.0), (1.56, 0.0)),
    pressed=((0.95, 1.0), (1.35, 0.0)),
    blend=((0.8, 0.0), (1.48, 1.0)),
    hands=((0.0, 1.0), (0.84, 1.0), (1.26, 0.0)),
    head=((0.0, (0.0, 0.0)), (0.3, (0.0, -12.0)), (0.75, (0.0, -6.0)), (1.25, (0.0, 0.0))),
    eyes=((0.0, (0.0, 0.0)), (0.2, (0.0, -10.0)), (0.8, (0.0, 0.0))),
    twist=((0.0, 0.0), (1.6, 0.0)),
    events={"off": 0.68},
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


def _on_edge(rig, move, ends, fit):
    """How far along their way, from the first place to the last, the hips are when they are on the seat's front edge."""
    standing, sitting = (ends[0], ends[1]) if move.end == "Sit" else (ends[1], ends[0])
    near, far = (-end["hip"].y * rig.scale.x for end in (standing, sitting))     # metres ahead of the root
    edge = fit["chair"] - fit["offset"] + gp_seat.SEAT_FRONT + ON_EDGE
    share = max(0.2, min(1.0, (edge - near) / (far - near))) if far != near else 1.0
    return share if move.end == "Sit" else 1.0 - share


def through(s, way):
    """As curve() for three keys, but going on through the middle one instead of stopping at it."""
    (start, from_), (middle, at), (end, to) = way
    before, after = (at - from_) / (middle - start), (to - at) / (end - middle)
    pace = 2.0 * before * after / (before + after) if before * after > 0 else 0.0
    if s <= start or s >= end:
        return from_ if s <= start else to
    (t0, p0, v0), (t1, p1, v1) = ((start, from_, 0.0), (middle, at, pace)) if s < middle else ((middle, at, pace), (end, to, 0.0))
    span = t1 - t0
    u = (s - t0) / span
    return ((2 * u ** 3 - 3 * u * u + 1) * p0 + (u ** 3 - 2 * u * u + u) * span * v0
            + (3 * u * u - 2 * u ** 3) * p1 + (u ** 3 - u * u) * span * v1)


def _hips(rig, gp, move, ends, s, fit):
    a, b = ends
    edge = _on_edge(rig, move, ends, fit) if fit else 0.5
    way = [(at, edge if value is None else value) for at, value in move.y]
    y = through(s, way) if move.through else curve(s, way)
    z = curve(s, list(move.z))
    hip = Vector((0.0, a["hip"].y + (b["hip"].y - a["hip"].y) * y, a["hip"].z + (b["hip"].z - a["hip"].z) * z))
    gp.turn(rig, "pelvis", shift=hip - rig.pose.bones["pelvis"].head)


def _legs(rig, gp, move, ends, s, fit, extra):
    """Put the feet where they are at s. extra: {"lift": [left, right], "push": [left, right]} raises and advances the ankles (armature units); None:
    find them (and how far the hips have to rise) so that nothing passes through the seat, and return all three."""
    a, b = ends
    dangle = bool(fit) and fit["dangle"]
    moved = {side: _foot(move.feet["dangle" if dangle else "floor"][side], a["ankle"][side], b["ankle"][side], s) for side, _ in SIDES}
    toe = fit["toe"] if fit else 0.0
    sitting = {side: found[1] if move.end == "Sit" else 1.0 - found[1] for side, found in moved.items()}
    ankles = {side: found[0] for side, found in moved.items()}
    if extra:
        for n, (side, _) in enumerate(SIDES):
            ankles[side].z += extra["lift"][n]
            ankles[side].y -= extra["push"][n]
    _within_reach(rig, gp, ankles, dangle)

    def plant():
        for side, _ in SIDES:
            gp.plant_foot(rig, side, ankles[side], toe * sitting[side])

    plant()
    if extra or not fit:
        return None
    from_, until = (move.z[-1][0] if move.legs_up is None else move.legs_up), (move.z[0][0] if move.legs_up is None else move.legs_up)
    on_seat = s >= from_ if move.end == "Sit" else s <= until
    return _ride_over(rig, gp, fit, curve(s, list(move.pressed)), ankles, (dangle and on_seat, sitting), plant)


def _ride_over(rig, gp, fit, pressed, ankles, feet, plant):
    """Clear the seat: calves of feet on the move go forward; once short legs are on the seat their ankles rise (the knees level the thighs); else the
    hips rise. feet: (the ankles may rise, side -> how far each foot is from standing). Returns {"hips", "lift", "push"}, armature units."""
    may_lift, sitting = feet
    body = gp_seat.Body(rig)
    body.press(pressed)
    chair = fit["chair"] - fit["offset"]
    found = {"hips": 0.0, "lift": [0.0, 0.0], "push": [0.0, 0.0]}
    for turn in range(14):
        deep = [gp_seat.calf_in(body, chair, sgn) if 0.01 < sitting[side] else 0.0 for side, sgn in SIDES]
        rise = gp_seat.short_of(rig, body, chair)
        if rise <= 0.001 and max(deep) <= 0.001:
            break
        up = 1.5 * max(0.0, rise) / rig.scale.x
        legs = may_lift and turn < 8
        for n, (side, _) in enumerate(SIDES):
            forward = max(0.0, deep[n]) / rig.scale.x
            found["push"][n] += forward
            ankles[side].y -= forward
            if legs:
                found["lift"][n] += up
                ankles[side].z += up
        if not legs and rise > 0.001:
            found["hips"] += up
            gp.turn(rig, "pelvis", shift=(0.0, 0.0, up))
        plant()
    return found


def _ease(rig, posed, share):
    """Beside Idle the arms come only `share` of the way from hanging to where keeping out of the body puts them, so that they do not jump there."""
    if share >= 1.0:
        return
    for name, turn in posed.items():
        pb = rig.pose.bones[name]
        pb.rotation_quaternion = turn.slerp(pb.rotation_quaternion.copy(), share)
    bpy.context.view_layer.update()


def _hands(rig, move, s, fit, extra):
    """The hands on their way to or from the thighs. extra: {"clear": [left, right], "up": [left, right]} as measured before; None: find them, kept
    out of the belly, the legs and the seat, and return them."""
    weight = curve(s, list(move.hands))
    arms = None if extra else gp_seat.Arms(rig, curve(s, list(move.pressed)))
    found = {"clear": [0.0, 0.0], "up": [0.0, 0.0]}
    for n, side in enumerate("lr"):
        posed = {name: rig.pose.bones[name].rotation_quaternion.copy() for name in (f"{bone}_{side}" for bone in ARMS)}
        deep = gp_seat.depths(rig)[n]
        if extra:
            gp_seat.lay_hand(rig, side, deep, weight, extra["clear"][n], extra["up"][n], place=fit["arm"][n])
        else:
            found["clear"][n], found["up"][n] = gp_seat.keep_hand_out(rig, arms, side, deep, weight, fit["chair"] - fit["offset"], fit["arm"][n])
        _ease(rig, posed, min(1.0, (s if move.start == "Idle" else move.seconds - s) * FPS / EASE))
    return found


def _body(rig, gp, move, ends, s, fit, height=None):
    """Everything but the legs and arms' last word, with the hips at `height` (armature units) where given."""
    gp.reset(rig)
    _upper(rig, gp, move, ends, s)
    _hips(rig, gp, move, ends, s, fit)
    if height is not None:
        gp.turn(rig, "pelvis", shift=(0.0, 0.0, height - rig.pose.bones["pelvis"].head.z))


def _spread(values):
    """Never less than the values, and no jumps: the largest within SPREAD keys, then averaged over as many."""
    wide = [max(values[max(0, k - SPREAD):k + SPREAD + 1]) for k in range(len(values))]
    return [sum(part) / len(part) for part in (wide[max(0, k - SPREAD):k + SPREAD + 1] for k in range(len(wide)))]


def key_times(move):
    """(the seconds of each key of a move, how much of a correction each key gets: down to nothing at the Sit end; _ease sees to Idle's)."""
    keys = round(move.seconds * FPS)
    return [k / keys * move.seconds for k in range(keys + 1)], [min(1.0, (keys - k if move.end == "Sit" else k) / EASE) for k in range(keys + 1)]


def ride_table(rig, gp, move, ends, fit):
    """What keeping out of the seat takes at every key of a move, smoothed over the whole of it: how far the feet are lifted and pushed, and the
    hips' height."""
    at, ramp = key_times(move)
    keys = len(at) - 1
    heights, legs = [], []
    for s in at:
        _body(rig, gp, move, ends, s, fit)
        legs.append(_legs(rig, gp, move, ends, s, fit, None))
        heights.append(rig.pose.bones["pelvis"].head.z)
    table = _smoothed(legs, ("lift", "push"), ramp)
    best = 0.0
    for k in range(keys, -1, -1) if move.end == "Sit" else range(keys + 1):          # the hips never turn back
        best = heights[k] = max(best, heights[k])
    reach = []                                                                       # as high as each key's planted legs let the hips be
    for k, s in enumerate(at):
        _body(rig, gp, move, ends, s, fit, max(heights) + REACH_OVER)
        _legs(rig, gp, move, ends, s, fit, {part: [table[part][n][k] for n in (0, 1)] for part in ("lift", "push")})
        reach.append(rig.pose.bones["pelvis"].head.z)
    table["height"] = _eased(heights, reach, rig.scale.x, move.end == "Idle")
    return table


def _table(rig, gp, move, ends, fit):
    """What keeping out of the seat and the body takes at every key of a move, kept on the rig: first the feet and the hips, then the hands round the
    body as they leave it."""
    name = f"move_{move.end}"
    if name in rig:
        return json.loads(rig[name])
    table = ride_table(rig, gp, move, ends, fit)
    at, ramp = key_times(move)
    heights, hands, arms = table["height"], [], []
    for k, s in enumerate(at):
        _body(rig, gp, move, ends, s, fit, heights[k])
        _legs(rig, gp, move, ends, s, fit, {part: [table[part][n][k] for n in (0, 1)] for part in ("lift", "push")})
        hands.append(_hands(rig, move, s, fit, None))
    table.update(_smoothed(hands, ("clear", "up"), ramp))
    for k, s in enumerate(at):
        _body(rig, gp, move, ends, s, fit, heights[k])
        _legs(rig, gp, move, ends, s, fit, {part: [table[part][n][k] for n in (0, 1)] for part in ("lift", "push")})
        _hands(rig, move, s, fit, {part: [table[part][n][k] for n in (0, 1)] for part in ("clear", "up")})
        arms.append({side: (list(rig.pose.bones[f"hand_{side}"].head * rig.scale.x),
                            [list(rig.pose.bones[f"{bone}_{side}"].rotation_quaternion) for bone in ARMS]) for side, _ in SIDES})
    table["arm"] = _calmed(arms)
    rig[name] = json.dumps(table)
    return table


def _hull(values, first, last):
    """The least concave line over values[first..last]: never under them, with no flat stretch before a jump."""
    corners = []
    for k in range(first, last + 1):
        while len(corners) > 1:
            (a, va), (b, vb) = corners[-2], corners[-1]
            if (vb - va) * (k - a) > (values[k] - va) * (b - a):
                break
            corners.pop()
        corners.append((k, values[k]))
    out = list(values)
    for (a, va), (b, vb) in zip(corners, corners[1:]):
        for k in range(a, b + 1):
            out[k] = va + (vb - va) * (k - a) / (b - a)
    return out


def _eased(heights, reach, scale, rising):
    """The hips' heights with no jolt: the smoothest curve that keeps near them and no higher than the legs reach. Rising, one even rise in place of
    a jump and a wait."""
    want = np.array(heights) * scale
    if rising:
        first = int(np.argmax(want > want[0] + 0.002))
        last = int(np.argmax(want >= want[0] + 0.6 * (want[-1] - want[0])))
        want = np.array(_hull(list(want), max(0, first - 1), max(first, last)))
    high = np.minimum(np.array(reach) * scale, want.max())
    low = np.minimum(want - DIP, high)
    for end in (0, 1, -2, -1):
        low[end] = high[end] = min(want[end], high[end])
    now = ahead = np.clip(want, low, high)
    pace = 1.0
    for _ in range(ROUNDS):
        bend = np.diff(ahead, 2)
        slope = SOFT * (ahead - want)
        slope[:-2] += bend
        slope[1:-1] -= 2.0 * bend
        slope[2:] += bend
        step = np.clip(ahead - slope / (16.0 + SOFT), low, high)
        faster = (1.0 + math.sqrt(1.0 + 4.0 * pace * pace)) / 2.0
        ahead, now, pace = step + (pace - 1.0) / faster * (step - now), step, faster
    return [float(h) / scale for h in now]


def _flicks(places):
    """The keys after which a hand is much faster than just before and just after."""
    steps = [math.dist(a, b) for a, b in zip(places, places[1:])]
    return [k for k in range(1, len(steps) - 1) if min(steps[k] - steps[k - 1], steps[k] - steps[k + 1]) > FLICK]


def _mean_turn(turns):
    """The mean of quaternions that are near each other."""
    total = Vector((0.0,) * 4)
    for turn in turns:
        q = Vector(turn)
        total += q if q.dot(Vector(turns[0])) >= 0 else -q
    return list(Quaternion(total[:]).normalized())                  # (a four-long Vector normalizes three of them only)


def _calmed(arms):
    """side -> (key -> the arm's turns) for the keys round a hand's flick, smoothed over a few more keys; the other keys are left as they are."""
    out, last = {}, len(arms) - 1
    for side, _ in SIDES:
        found = {}
        for flick in _flicks([key[side][0] for key in arms]):
            for k in range(max(1, flick - CALM[1]), min(last, flick + CALM[1] + 1)):
                share = min(1.0, (CALM[1] - abs(k - flick)) / (CALM[1] - CALM[0]))
                found[k] = max(share, found.get(k, 0.0))
        calm = {}
        for k, share in found.items():
            near = min(CALM[0], k, last - k)
            turns = []
            for bone in range(len(ARMS)):
                own = Quaternion(arms[k][side][1][bone])
                mean = Quaternion(_mean_turn([arms[i][side][1][bone] for i in range(k - near, k + near + 1)]))
                turns.append(list(own.slerp(mean, share)))
            calm[str(k)] = turns
        out[side] = calm
    return out


def _smoothed(found, parts, ramp):
    """{part: [left, right] over the keys} of what was found key by key, spread out, and eased to nothing at the Sit end."""
    return {part: [[v * r for v, r in zip(_spread([key[part][n] for key in found]), ramp)] for n in (0, 1)] for part in parts}


def _as_made_by(rig, t, move):
    """(move, t) as this rig makes it: what tails, hoods and short hips change."""
    if "back_up" in rig and move.start == "Sit":
        move, t = SIT_DOWN, 1.0 - t                    # gets up as it sat down, run backwards
    if "glance" in rig and move.end == "Sit":
        move = move._replace(head=tuple((at, (yaw * rig["glance"], pitch * rig["glance"])) for at, (yaw, pitch) in move.head))
    if "tail_line" in rig and move.end == "Sit":
        move = move._replace(hands=TAIL_HANDS)
    if "early_hands" in rig and move.end == "Idle":
        move = move._replace(hands=EARLY_OFF)
    return move, t


def play(rig, t, gp, move):
    """Pose the rig at t (0..1) of a move."""
    move, t = _as_made_by(rig, t, move)
    fit = gp_seat.fit(rig, gp)
    behind = fit["offset"] / rig.scale.x if fit else 0.0
    ends = _snapshot(rig, gp, move.start, behind), _snapshot(rig, gp, move.end, behind)
    s = t * move.seconds
    if fit:
        table = _table(rig, gp, move, ends, fit)
        k = round(t * (len(table["height"]) - 1))
        now = {part: [table[part][n][k] for n in (0, 1)] for part in ("lift", "push", "clear", "up")}
        _body(rig, gp, move, ends, s, fit, table["height"][k])
        _legs(rig, gp, move, ends, s, fit, now)
        _hands(rig, move, s, fit, now)
        for side, _ in SIDES:
            for bone, turn in zip(ARMS, table["arm"][side].get(str(k), ())):
                rig.pose.bones[f"{bone}_{side}"].rotation_quaternion = turn
        bpy.context.view_layer.update()
    else:
        _body(rig, gp, move, ends, s, fit)
        _legs(rig, gp, move, ends, s, fit, None)
    gp.look_to(rig, curve(s, list(move.head)), curve(s, list(move.eyes)))
    if fit:
        seat_tail.pose(rig, tail_share(move, t), fit["offset"] - fit["chair"])


TAIL_OUT = 0.62             # seconds a tail takes to swing aside, or back
TAIL_EVEN = 0.3             # how much of its way goes at an even pace, the rest gathering and losing speed: a swing all of the latter has a faster tip
TAIL_HANDS = ((0.1, 0.0), (0.65, 1.0), (1.6, 1.0))      # sitting down, their hands go to the thighs sooner: hanging, a forearm is where the tail goes

EARLY_OFF = ((0.0, 1.0), (0.3, 1.0), (1.1, 0.0))        # getting up, early_hands leave the lap this much sooner


def moves_of(rig):
    """MOVES as this rig makes them, for record()."""
    if "back_up" not in rig:
        return MOVES
    return {**MOVES, "StandUp": STAND_UP._replace(events={"off": round(SIT_DOWN.seconds - SIT_DOWN.events["seat"], 2)})}


def tail_share(move, t):
    """How far a tail has swung to where it sits, at t (0..1) of a move: aside before the hips are near the chair, and back once they have left it."""
    u = min(1.0, (t if move.end == "Sit" else 1.0 - t) * move.seconds / TAIL_OUT)
    return TAIL_EVEN * u + (1.0 - TAIL_EVEN) * u * u * (3.0 - 2.0 * u)


def pressed(clip, t, back_up=False):
    """How flat the seat of a skirt or coat is at t (0..1) of a clip. back_up: of one who gets up as it sat down, backwards."""
    if back_up and clip == "StandUp":
        clip, t = "SitDown", 1.0 - t
    if clip in MOVES:
        move = MOVES[clip]
        return curve(t * move.seconds, list(move.pressed))
    return 1.0 if clip in ("Sit", "LieDown", "Sleep", "GetUp") else 0.0      # sitting and lying (gp_lie.py)


def clips(gp):
    """{name: (pose(rig, t), frames)} as gp_clips.CLIPS has them; gp: gp_clips' own names."""
    return {name: (lambda rig, t, move=move: play(rig, t, gp, move), round(move.seconds * FPS)) for name, move in MOVES.items()}


def record(rig, who, moves=None):
    """Write what a game needs about this person's sitting into art/data/sit_moves.json, under its model id. moves: its own, where not MOVES."""
    fit = gp_seat.read(rig)
    data = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    data[who] = {"offset": round(fit["offset"], 5), "seat": gp_seat.SEAT_TOP, "chair": round(fit["chair"], 4), "dangle": fit["dangle"],
                 "events": {name: move.events for name, move in (moves or MOVES).items()}}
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
