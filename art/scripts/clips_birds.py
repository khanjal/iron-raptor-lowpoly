"""The owl's clips (tools/build_site_assets.py adds them after bird_kit.build): Idle, TakeOff, Fly, Glide and Land, all in place (the game moves the bird).

Every clip is a curve of one set of pose values (Pose), so TakeOff ends on the very pose Fly starts with, and Land ends on Idle's first. Lengths are metres,
angles degrees; positive pitch lowers the front. The origin is the top of the 6 cm branch the bird grips (along X), between its feet.
"""

import math
from dataclasses import dataclass, replace

from mathutils import Matrix, Vector

import bird_kit
import clip_kit as kit

SIDES = (("L", 1.0), ("R", -1.0))
CENTRE = Vector((0.0, -0.01, 0.25))               # the trunk's middle: the body pitches about it
TUCK = (0.03, 0.045)                              # how far back and up of its perched place a tucked foot is carried, in the body's rest coordinates (m)
GRIP_FRONT, GRIP_HIND = 34.0, 33.0                # degrees the toe bones bend round the branch
CLOSED_FRONT, CLOSED_HIND = 62.0, 55.0
BREATH = 0.0025
OPEN = bird_kit.FULL                              # the smallest amount of opening with the whole wing out: the swap from the shield is one key
NECK_SHARE, CRANE = 0.75, 0.042                   # the neck's share of the head's levelling; how far the head is carried forward in flight
LEVEL = 68.0                                      # the body's pitch in level flight
FLY_RISE = 0.05                                   # how far above its perched place the body flies
DOWN_SHARE = 0.6                                  # of a beat
BEAT = 14 / 60                                    # seconds a wing beat, 4.3 a second (the brief, "Owl: the wing beat")


@dataclass(frozen=True)
class Pose:
    pitch: float = 0.0
    rise: float = 0.0
    ahead: float = 0.0
    breath: float = 0.0
    head_yaw: float = 0.0
    head_lift: float = 0.0                        # keeps the head steady against the body's bob
    crane: float = 0.0                            # the head carried forward, clear of the raised wings (0..1)
    wing: float = 0.0                             # bird_kit.wing_pose's amount: 0, or OPEN..1
    flap: float = 0.0                             # tip up
    lag: float = 0.0                              # the hand's extra flap
    sweep: float = 0.0                            # the whole wing swept back
    flex: float = 0.0                             # the wrist: the forearm forward, the hand back
    tail: float = 0.0                             # the tail raised
    fan: float = 0.0                              # each half of the tail turned outward
    free: float = 0.0                             # 0 the feet on the branch, 1 carried with the body
    reach: float = 0.0                            # a carried foot swung forward (metres)
    front: float = GRIP_FRONT                     # toes bent down
    hind: float = GRIP_HIND


PERCH = Pose()


def _tether(rig, p):
    """How far the body gives way so that its legs reach the feet that hold the branch: nothing once they are free. A leg is all but straight at rest, so a
    body that leans must come forward over its feet."""
    bones = rig.data.bones
    hip, knee, foot = (bones[f"{name}_L"].head_local for name in ("LegUpper", "LegLower", "Foot"))
    at = Matrix.Rotation(math.radians(p.pitch), 3, "X") @ (hip - CENTRE) + CENTRE + Vector((0.0, -p.ahead, p.rise))
    away = at - foot
    level = Vector((0.0, away.y, away.z))
    longest = math.sqrt((kit.REACH * ((knee - hip).length + (foot - knee).length)) ** 2 - away.x ** 2)
    if level.length <= longest:
        return Vector((0.0, 0.0, 0.0))
    return level.normalized() * (longest - level.length) * (1.0 - p.free)


def _body(rig, p):
    head = rig.pose.bones["Hips"].head.copy()
    moved = Matrix.Rotation(math.radians(p.pitch), 3, "X") @ (head - CENTRE) + CENTRE - head
    kit.turn(rig, "Hips", x=p.pitch, shift=moved + Vector((0.0, -p.ahead, p.rise)) + _tether(rig, p))
    kit.turn(rig, "Spine", shift=(0.0, -p.breath, p.breath * 0.6))
    kit.turn(rig, "Neck", x=-NECK_SHARE * p.pitch, shift=(0.0, -CRANE * p.crane, CRANE * 0.3 * p.crane + p.head_lift))
    kit.turn(rig, "Head", x=-(1.0 - NECK_SHARE) * p.pitch)
    kit.turn(rig, "Head", z=p.head_yaw)


def _wings(rig, p):
    bird_kit.wing_pose(rig, p.wing)
    kit.update()
    if p.wing <= 0.0:
        return
    share = (p.wing - OPEN) / (1.0 - OPEN)        # a half folded wing keeps its own shape
    for tag, side in SIDES:
        kit.turn(rig, f"Wing1_{tag}", x=-p.pitch)
        kit.turn(rig, f"Wing1_{tag}", y=-side * p.flap * share, z=side * p.sweep)
        kit.turn(rig, f"Wing2_{tag}", y=-side * p.lag * 0.5, z=-side * p.flex)
        kit.turn(rig, f"Wing3_{tag}", y=-side * p.lag, z=side * p.flex * 1.8)


def _legs(rig, p):
    carry = Matrix.Rotation(math.radians(p.pitch), 3, "X")
    for tag, side in SIDES:
        foot = rig.data.bones[f"Foot_{tag}"]
        perch = foot.head_local.copy()
        local = perch + Vector((0.0, TUCK[0] - p.reach, TUCK[1]))
        carried = carry @ (local - CENTRE) + CENTRE + Vector((0.0, -p.ahead, p.rise))
        rotation = Matrix.Rotation(math.radians(p.pitch * p.free), 3, "X") @ foot.matrix_local.to_3x3()
        kit.plant(rig, f"LegUpper_{tag}", f"LegLower_{tag}", f"Foot_{tag}", perch.lerp(carried, p.free), foot_rotation=rotation, pole=(0.0, -1.0, 0.0))
        kit.turn(rig, f"Toes_{tag}", x=p.front)
        kit.turn(rig, f"HindToes_{tag}", x=-p.hind)


def apply(rig, p):
    _body(rig, p)
    _wings(rig, p)
    _legs(rig, p)
    kit.turn(rig, "Tail", x=p.tail)
    for tag, side in SIDES:
        kit.turn(rig, f"Tail{tag}", z=-side * p.fan)


# ---- the loops ------------------------------------------------------------------------------------------------------------------------------------------------
HEAD_TURN = ((0.0, 0.0), (0.08, 0.0), (0.19, 120.0, "out"), (0.38, 120.0), (0.50, 0.0, "out"), (0.60, 0.0), (0.67, -40.0, "out"), (0.83, -40.0),
             (0.91, 0.0, "out"), (1.0, 0.0))


def idle(t):
    return replace(PERCH, breath=BREATH * (0.5 - 0.5 * math.cos(math.tau * 3 * t)), head_yaw=kit.curve(t, HEAD_TURN))


def _beat(t, top, bottom):
    """The flap angle over a beat: a long downstroke from the top, a quicker upstroke."""
    return kit.curve(t % 1.0, ((0.0, top), (DOWN_SHARE, bottom), (1.0, top)))


def _stroke(t):
    """0 in the downstroke, up to 1 in the middle of the upstroke."""
    return math.sin(math.pi * max(0.0, (t % 1.0 - DOWN_SHARE) / (1.0 - DOWN_SHARE)))


def fly(t):
    up = _stroke(t)
    bob = -0.012 * math.cos(math.pi * kit.curve(t, ((0.0, 0.0), (DOWN_SHARE, 1.0), (1.0, 2.0))))
    lag = 14.0 * math.cos(math.tau * (t - 0.62))
    return Pose(pitch=LEVEL, rise=FLY_RISE + bob, head_lift=-0.7 * bob, crane=1.0, wing=1.0, flap=_beat(t, 42.0, -36.0), lag=lag, sweep=-7.0 + 20.0 * up,
                flex=22.0 * up, tail=-18.0, fan=2.0, free=1.0, front=CLOSED_FRONT, hind=CLOSED_HIND)


def glide(t):
    wave, other = math.sin(math.tau * t), math.sin(math.tau * 2 * t)
    return Pose(pitch=LEVEL, rise=FLY_RISE, crane=1.0, wing=1.0, flap=12.0 + 2.0 * wave, lag=5.0 + 4.0 * other, sweep=-3.0 + 2.0 * wave, tail=-18.0 + 4.0 * other,
                fan=4.0 + 3.0 * wave, free=1.0, front=CLOSED_FRONT, hind=CLOSED_HIND)


# ---- the transitions ------------------------------------------------------------------------------------------------------------------------------------------
def _blend(a, b, s):
    """a's values brought share s of the way to b's."""
    return Pose(**{k: getattr(a, k) + (getattr(b, k) - getattr(a, k)) * s for k in Pose.__dataclass_fields__})


def _keys(t, keys):
    """The pose at time t of keys [(time, Pose)], eased between them."""
    if t >= keys[-1][0]:
        return keys[-1][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return _blend(a, b, kit.curve(t, ((t0, 0.0), (t1, 1.0))))
    return keys[0][1]


CROUCH = replace(PERCH, pitch=26.0, rise=-0.028, tail=8.0)
READY = replace(CROUCH, wing=0.6, flap=20.0, crane=0.5)                # far enough out to hang clear of the legs
RAISE = Pose(crane=1.0, pitch=38.0, rise=-0.006, wing=1.0, flap=42.0, sweep=14.0, tail=-4.0, fan=8.0, front=GRIP_FRONT, hind=GRIP_HIND)
PUSH = Pose(crane=1.0, pitch=55.0, rise=0.03, wing=1.0, flap=8.0, lag=14.0, sweep=-16.0, tail=-14.0, fan=8.0, free=0.35, front=30.0, hind=30.0)
STRUCK = Pose(crane=1.0, pitch=62.0, rise=0.055, wing=1.0, flap=-38.0, lag=12.0, sweep=-10.0, tail=-18.0, fan=5.0, free=1.0, front=CLOSED_FRONT, hind=CLOSED_HIND)
RECOVER = replace(STRUCK, pitch=66.0, flap=5.0, lag=-14.0, sweep=13.0, flex=22.0, fan=3.0)
TAKE_OFF_KEYS = 48
TAKE_OFF = ((0.0, PERCH), (12 / TAKE_OFF_KEYS, CROUCH))
TAKE_OFF_OPEN = tuple((key / TAKE_OFF_KEYS, pose) for key, pose in ((13, READY), (24, RAISE), (30, PUSH), (36, STRUCK), (42, RECOVER), (48, fly(0.0))))


def take_off(t):
    """Crouch, then the wing out between one key and the next, the first full downstroke, and into Fly."""
    if t < TAKE_OFF_OPEN[0][0]:
        return _keys(t, TAKE_OFF)
    return _keys(t, TAKE_OFF_OPEN)


BRAKE_UP = Pose(crane=1.0, pitch=24.0, rise=0.085, wing=1.0, flap=38.0, sweep=2.0, tail=16.0, fan=16.0, free=1.0, reach=0.05, front=-6.0, hind=-6.0)
BRAKE_DOWN = replace(BRAKE_UP, pitch=12.0, rise=0.07, flap=-12.0, lag=14.0, sweep=-34.0, reach=0.07)
BRAKE_AGAIN = replace(BRAKE_UP, pitch=6.0, rise=0.05, flap=36.0, lag=-10.0, reach=0.07, free=0.8)
GRAB = replace(BRAKE_DOWN, pitch=4.0, rise=0.01, flap=-4.0, tail=14.0, free=0.0, reach=0.0, front=GRIP_FRONT, hind=GRIP_HIND)
CLOSING = Pose(crane=0.3, pitch=18.0, rise=-0.022, wing=0.5, flap=10.0, tail=6.0, front=GRIP_FRONT, hind=GRIP_HIND)
FOLDED = replace(CLOSING, wing=0.0, flap=0.0, pitch=16.0)
LAND = ((0.0, fly(0.0)), (0.2, BRAKE_UP), (0.34, BRAKE_DOWN), (0.48, BRAKE_AGAIN), (0.64, GRAB), (0.79, CLOSING))
SETTLE = ((0.8, FOLDED), (1.0, PERCH))


def land(t):
    """Body up, two short braking beats, feet forward and grip, the wing into the shield between one key and the next, settle."""
    if t < SETTLE[0][0]:
        return _keys(t, LAND)
    return _keys(t, SETTLE)


# clip: (pose over t 0..1, seconds, frames a second, loops)
CLIPS = {"Idle": (idle, 8.0, 30, True), "TakeOff": (take_off, TAKE_OFF_KEYS / 60, 60, False), "Fly": (fly, BEAT, 60, True), "Glide": (glide, 3.0, 30, True),
         "Land": (land, 1.2, 60, False)}


def key(rig, clip):
    """Key the named clip on the owl's rig and park it there."""
    pose, seconds, fps, loop = CLIPS[clip]
    kit.key_clip(rig, clip, lambda r, t: apply(r, pose(t)), seconds, fps=fps, loop=loop)
