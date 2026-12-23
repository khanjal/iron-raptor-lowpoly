"""Extra clips for the bear and the white-tailed deer (tools/build_site_assets.py adds them after Idle and Walk): Graze, Alert and Bolt for the three
deer, Run, Eat and RearUp for the bear.

Lengths are measured from the rig (leg length, rest places, the skin's lowest point); angles, times and shares are written here. Angles are degrees,
positive pitch lowers the front; times are shares of the clip. The one-shot starts and ends on Idle's first pose.
"""

import functools
import math

from mathutils import Matrix, Vector

import clip_gallop as gallop
import clip_kit as kit

FRONT = ("LF", "RF")
HIND = ("LH", "RH")
TAIL = ("Tail1", "Tail2", "Tail3")
EARS = ("Ear_L", "Ear_R")
NECK = ("Neck1", "Neck2")
MUZZLE = ("Head",)
POLES = {"LF": (0, -1, 0), "RF": (0, -1, 0), "LH": (0, 1, 0), "RH": (0, 1, 0)}
MISS = 0.002                             # metres a standing foot may miss its place by
_BEND = {}


def pulse(t, at, width):
    """1 at `at`, falling to 0 at `width` to either side, round the loop."""
    d = abs((t - at + 0.5) % 1.0 - 0.5)
    return gallop.smooth(1.0 - d / width)


def hips_about(rig, point, pitch, shift=(0.0, 0.0, 0.0)):
    """Pitch the whole body about a point (armature space), then move it."""
    head = rig.pose.bones["Hips"].head.copy()
    moved = Matrix.Rotation(math.radians(pitch), 3, "X") @ (head - point) + point - head
    kit.turn(rig, "Hips", x=pitch, shift=moved + Vector(shift))


def top_of(rig, legs, foot):
    return rig.pose.bones[legs.feet[foot]["chain"][0]].head.copy()


def put(rig, legs, foot, target, turn=0.0):
    """Plant a foot's ankle at target (armature space), the sole turned by `turn` about X."""
    upper, lower, hoof = legs.feet[foot]["chain"]
    rotation = Matrix.Rotation(math.radians(turn), 3, "X") @ rig.data.bones[hoof].matrix_local.to_3x3()
    return kit.plant(rig, upper, lower, hoof, target, foot_rotation=rotation, pole=POLES[foot])


def stand(rig, legs, ahead):
    """All four feet flat on the floor, each `ahead` (share of the leg) in front of its rest place; a place out of the leg's reach is an error (the
    foot would hang in the air)."""
    for foot in gallop.FEET:
        place = legs.feet[foot]["ankle"] + Vector((0.0, -ahead.get(foot, 0.0) * legs.length, 0.0))
        missed = put(rig, legs, foot, place)
        if missed > MISS:
            raise ValueError(f"{rig.name}: {foot} stands {missed * 1000:.0f} mm short of its place")


def tail(rig, lift, swing=(0.0, 0.0, 0.0)):
    for name, up, side in zip(TAIL, lift, swing):
        kit.turn(rig, name, x=up, z=side)


def ears(rig, left, right):
    """Each ear as (forward lean, turn about the vertical)."""
    for name, (lean, yaw) in zip(EARS, (left, right)):
        kit.turn(rig, name, x=lean, z=yaw)


def blend(rig, pose, weight):
    """Bring every bone `weight` of the way to pose ({bone: (quaternion, location)})."""
    if weight <= 0.0:
        return
    for pb in rig.pose.bones:
        rotation, location = pose[pb.name]
        pb.rotation_quaternion = pb.rotation_quaternion.slerp(rotation, weight)
        pb.location = pb.location.lerp(location, weight)
    kit.update()


# ===== head down: grazing and eating ==============================================================================

def lengthen(rig, name, factor):
    """Move a bone out along its parent, so that the parent is `factor` times as long (the skin between them reaches out)."""
    pb = rig.pose.bones[name]
    kit.turn(rig, name, shift=(pb.head - pb.parent.head) * (factor - 1.0))


def neck_down(rig, p, bend, nod=0.0, yaw=0.0):
    """The neck bent down by `bend` in an arc, and the head left looking down at p["gaze"] (degrees from the level), `nod` further down."""
    kit.turn(rig, "Neck1", x=bend * p["split"], z=yaw)
    lengthen(rig, "Neck2", p["long"])
    kit.turn(rig, "Neck2", x=bend * (1.0 - p["split"]), z=yaw * 0.5)
    lengthen(rig, "Head", p["long"])
    bone = rig.data.bones["Head"]
    along = bone.tail_local - bone.head_local
    rest = math.degrees(math.atan2(along.z, -along.y))
    kit.turn(rig, "Head", x=rest - p["gaze"] - p["pitch"] - p["chest"] - bend + nod)


def lowered_body(rig, legs, p):
    """The front dipped (pitch about the hips, chest bent) on four planted feet."""
    hips = (top_of(rig, legs, "LH") + top_of(rig, legs, "RH")) / 2
    hips_about(rig, hips, p["pitch"], (0.0, 0.0, -p["drop"] * legs.length))
    kit.turn(rig, "Chest", x=p["chest"])
    stand(rig, legs, p["ahead"])


def reach_down(rig, p):
    """The bend of the neck that brings the muzzle to p["muzzle"] metres above the floor (bisection)."""
    key = (rig.name, rig.as_pointer(), p["muzzle"])
    if key in _BEND:
        return _BEND[key]
    legs = gallop.legs_of(rig)
    lowered_body(rig, legs, p)
    held = {n: rig.pose.bones[n].matrix_basis.copy() for n in (*NECK, "Head")}
    low, high = 0.0, 150.0
    for _ in range(14):
        mid = (low + high) / 2
        for name, matrix in held.items():
            rig.pose.bones[name].matrix_basis = matrix
        kit.update()
        neck_down(rig, p, mid)
        if legs.skin.lowest(MUZZLE) > p["muzzle"]:
            low = mid
        else:
            high = mid
    _BEND[key] = (low + high) / 2
    print(f"REPORT {rig.name} neck bend {_BEND[key]:.0f} deg, muzzle {legs.skin.lowest(MUZZLE) * 1000:.0f} mm")
    kit.reset(rig)
    return _BEND[key]


def graze(p, rig, t):
    bend = reach_down(rig, p)
    kit.reset(rig)
    legs = gallop.legs_of(rig)
    # three short tearing pulls, then chewing, then one more pull
    tug = pulse(t, 0.10, 0.035) + pulse(t, 0.18, 0.035) + pulse(t, 0.27, 0.04) + 0.8 * pulse(t, 0.80, 0.05)
    side = pulse(t, 0.10, 0.04) - pulse(t, 0.18, 0.04) + pulse(t, 0.27, 0.045) - 0.7 * pulse(t, 0.80, 0.06)
    chewing = gallop.smooth((t - 0.38) / 0.08) * gallop.smooth((0.74 - t) / 0.08)
    chew = chewing * (0.5 - 0.5 * math.cos(2 * math.pi * p.get("chews", 20) * t))
    lowered_body(rig, legs, p)
    grind = p.get("grind", 0.0) * chewing * math.sin(2 * math.pi * p.get("chews", 20) * t)          # the jaws go round: a small turn once a chew
    neck_down(rig, p, bend - 3.0 * tug - 5.0 * chewing - 0.8 * chew, nod=-7.0 * tug + p.get("chew_nod", 4.0) * chew,
              yaw=p.get("aside", 0.0) + 7.0 * side + 2.5 * math.sin(2 * math.pi * t))
    kit.turn(rig, "Head", z=grind)
    flick = pulse(t, 0.58, 0.09)
    ears(rig, (10.0 - 34.0 * flick - p.get("ear_back", 0.0), -30.0 * flick), (10.0 - p.get("ear_back", 0.0), 0.0))
    swish = pulse(t, 0.66, 0.08) * math.sin(2 * math.pi * 9 * (t - 0.66))
    tail(rig, (10.0 * pulse(t, 0.66, 0.09), 0.0, 0.0), (22.0 * swish, 25.0 * swish, 30.0 * swish))


def eat(p, rig, t):
    bend = reach_down(rig, p)
    kit.reset(rig)
    legs = gallop.legs_of(rig)
    lift = gallop.smooth((t - 0.58) / 0.1) * gallop.smooth((0.88 - t) / 0.1)
    busy = 1.0 - lift
    chew = 0.5 - 0.5 * math.cos(2 * math.pi * 10 * t)
    tug = pulse(t, 0.14, 0.05) + pulse(t, 0.36, 0.05)
    side = pulse(t, 0.14, 0.06) - pulse(t, 0.36, 0.06)
    gulp = pulse(t, 0.75, 0.06)
    lowered_body(rig, legs, p)
    neck_down(rig, p, bend - p["swallow"] * lift - 2.5 * chew * busy - 3.0 * tug, nod=5.0 * chew * busy - 5.0 * tug - 14.0 * lift + 9.0 * gulp,
              yaw=3.0 * math.sin(2 * math.pi * t) + 5.0 * side)
    flick = pulse(t, 0.48, 0.07)
    ears(rig, (-6.0 - 14.0 * flick, 0.0), (-6.0, 0.0))
    tail(rig, (0.0, 0.0, 0.0), (6.0 * math.sin(2 * math.pi * t), 0.0, 0.0))


# ===== Alert ======================================================================================================

def alert(p, rig, t):
    legs = gallop.legs_of(rig)
    breath = math.sin(2 * math.pi * 2 * t)
    kit.turn(rig, "Chest", x=0.5 * breath)
    stand(rig, legs, {})
    look = kit.curve(t, [(0.0, 0.0), (0.56, 0.0), (0.64, 1.0), (0.80, 1.0), (0.90, 0.0), (1.0, 0.0)])
    neck1, neck2, head = p["raise"]
    kit.turn(rig, "Neck1", x=neck1 - 0.3 * breath, z=4.0 * look)
    kit.turn(rig, "Neck2", x=neck2, z=3.0 * look)
    kit.turn(rig, "Head", x=head, z=5.0 * look)
    back = kit.curve(t, [(0.0, 0.0), (0.20, 0.0), (0.27, 1.0), (0.40, 1.0), (0.48, 0.0), (1.0, 0.0)])
    ears(rig, (22.0 - 48.0 * back, -18.0 - 30.0 * back), (22.0, 18.0))
    tail(rig, (p["tail"], 12.0, 4.0))


# ===== Bolt and Run ===============================================================================================

def bolt(params, rig, t):
    gallop.gallop(rig, t, params)


# ===== RearUp =====================================================================================================

def _hang(rig, legs, foot):
    """A front leg bent before the chest, the paw drooping; returns where its ankle is and how far the paw is turned."""
    side = 1.0 if foot == "LF" else -1.0
    upper, lower, hoof = legs.feet[foot]["chain"]
    kit.turn(rig, upper, x=54.0, y=-4.0 * side)
    kit.turn(rig, lower, x=-38.0)
    kit.turn(rig, hoof, x=78.0)
    ankle = rig.pose.bones[hoof].head.copy()
    turn = rig.pose.bones[hoof].matrix.to_3x3().normalized() @ rig.data.bones[hoof].matrix_local.to_3x3().normalized().inverted()
    return ankle, math.degrees(turn.to_euler("XYZ").x)


def _front_leg(rig, legs, foot, lifted):
    """lifted 0: planted at rest; 1: hanging. The paw comes to its place before it touches down, so it does not skid."""
    ankle, turn = _hang(rig, legs, foot)
    rest = legs.feet[foot]["ankle"]
    along = lifted * lifted * (3.0 - 2.0 * lifted)
    target = rest + Vector(((ankle.x - rest.x) * along, (ankle.y - rest.y) * along, (ankle.z - rest.z) * lifted))
    for name in legs.feet[foot]["chain"]:
        pb = rig.pose.bones[name]
        pb.matrix_basis.identity()
    kit.update()
    for _ in range(3):                                           # a tipped paw near the floor is lifted clear of it
        put(rig, legs, foot, target, turn=turn * lifted)
        target += Vector((0.0, 0.0, legs.under(foot)))


def rear_up(p, rig, t):
    idle = kit.clip_pose(rig, "Idle", 0.0)
    kit.reset(rig)
    legs = gallop.legs_of(rig)
    length = legs.length
    up = kit.curve(t, [(0.0, 0.0), (0.10, 0.0), (0.19, 0.08, "in"), (0.38, 1.04, "out"), (0.45, 1.0), (0.72, 1.0), (0.87, 0.0, "in"), (1.0, 0.0)])
    sit = kit.curve(t, [(0.0, 0.0), (0.18, 1.0), (0.38, 0.7), (0.74, 0.7), (0.89, 0.6), (0.95, 0.0), (1.0, 0.0)])
    hips = (top_of(rig, legs, "LH") + top_of(rig, legs, "RH")) / 2
    hips_about(rig, hips, -p["pitch"] * up, (0.0, p["back"] * length * sit, -p["sink"] * length * sit))
    kit.turn(rig, "Spine", x=-p["spine"] * up)
    kit.turn(rig, "Chest", x=-p["spine"] * up)
    for foot in HIND:
        put(rig, legs, foot, legs.feet[foot]["ankle"])
    lifted = kit.curve(t, [(0.0, 0.0), (0.17, 0.0), (0.36, 1.0), (0.73, 1.0), (0.89, 0.0, "in"), (1.0, 0.0)])
    for foot in FRONT:
        _front_leg(rig, legs, foot, lifted)
    total = (p["pitch"] + 2 * p["spine"]) * up
    look = kit.curve(t, [(0.0, 0.0), (0.42, 0.0), (0.50, 1.0), (0.55, 1.0), (0.64, -1.0), (0.69, -1.0), (0.76, 0.0), (1.0, 0.0)])
    sniff = (pulse(t, 0.50, 0.02) + pulse(t, 0.545, 0.02) + pulse(t, 0.64, 0.02) + pulse(t, 0.685, 0.02))
    settle = pulse(t, 0.91, 0.06)
    kit.turn(rig, "Neck1", x=total * 0.34 + 6.0 * settle, z=13.0 * look)
    kit.turn(rig, "Neck2", x=total * 0.26, z=10.0 * look)
    kit.turn(rig, "Head", x=total * 0.36 - 7.0 * sniff, z=14.0 * look)
    ears(rig, (14.0 * up, 0.0), (14.0 * up, 0.0))
    still = kit.curve(t, [(0.0, 1.0), (0.10, 0.0), (0.95, 0.0), (1.0, 1.0)])
    blend(rig, idle, still)
    for foot in gallop.FEET if 0.0 < still < 1.0 else ():        # half way between two poses that stand on the floor, a paw is a little under it
        under = legs.under(foot)
        if under > 0.0:
            put(rig, legs, foot, rig.pose.bones[legs.feet[foot]["chain"][2]].head + Vector((0.0, 0.0, under)))


# ===== the table ==================================================================================================

def _deer(graze_p, alert_p, bolt_p):
    return {
        "Graze": (functools.partial(graze, graze_p), 5.0, 30, True),
        "Alert": (functools.partial(alert, alert_p), 4.0, 30, True),
        "Bolt": (functools.partial(bolt, bolt_p), gallop.seconds(bolt_p), 60, True),
    }


GRAZE = {"pitch": 3.0, "drop": 0.002, "chest": 10.0, "ahead": {"LF": 0.22, "RF": -0.33}, "split": 0.74, "long": 1.24, "gaze": -82.0, "muzzle": 0.02}
ALERT = {"raise": (-20.0, -6.0, 8.0), "tail": 55.0}
BOLT = {
    "rate": 2.4,
    "touchdown": {"LH": 0.0, "RH": 0.07, "LF": 0.44, "RF": 0.53},
    "duty": {"LH": 0.18, "RH": 0.18, "LF": 0.18, "RF": 0.18},
    "reach": {"Front": 0.98, "Hind": 0.98},
    "centre": {"Front": -0.08, "Hind": -0.16},
    "width": {"Front": -0.02, "Hind": 0.13},
    "lift": {"Front": 0.30, "Hind": 0.32},
    "fold": {"Front": 88.0, "Hind": 70.0},
    "slide": {"Front": 0.24, "Hind": 0.14},
    "drop": 0.04,
    "bob": (0.02, 0.075, 0.90),
    "pitch": (0.0, 7.0, 0.50),
    "flex": (0.0, 4.0, 0.88),
    "neck": (16.0, 4.0, 0.50),
    "head": (-14.0, 5.0, 0.95),
    "ears": -26.0,
    "tail": (112.0, 48.0, 14.0),
    "tail_wave": 9.0,
}
# short in the body, so its legs gather further past each other than the grown deer's
FAWN_BOLT = dict(BOLT, rate=2.9, gather={"Front": -0.03, "Hind": 0.04}, splay={"Front": 0.6, "Hind": 0.7})
BEAR_RUN = {
    "rate": 1.95,
    "touchdown": {"LH": 0.0, "RH": 0.11, "LF": 0.39, "RF": 0.45},
    "duty": {"LH": 0.16, "RH": 0.16, "LF": 0.16, "RF": 0.16},
    "reach": {"Front": 0.82, "Hind": 0.82},
    "centre": {"Front": -0.06, "Hind": -0.10},
    "width": {"Front": -0.05, "Hind": 0.14},                # the hind paws land outside and ahead of the front ones
    "gather": {"Front": -0.06, "Hind": 0.04},
    "splay": {"Front": 0.4, "Hind": 0.5},
    "lift": {"Front": 0.09, "Hind": 0.14},
    "fold": {"Front": 40.0, "Hind": 30.0},
    "heel": {"Front": 26.0, "Hind": 26.0},
    "slide": {"Front": 0.26, "Hind": 0.14},
    "stiff": {"Front": 0.5, "Hind": 0.0},
    "drop": 0.05,
    "bob": (0.0, 0.045, 0.88),
    "pitch": (2.0, 6.0, 0.48),
    "flex": (1.0, 7.0, 0.90),
    "neck": (20.0, 7.0, 0.55),
    "head": (-14.0, 6.0, 0.98),
    "ears": -10.0,
    "tail": (8.0, 4.0, 0.0),
    "tail_wave": 3.0,
}
EAT = {"pitch": 0.8, "drop": 0.0, "chest": 4.0, "ahead": {"RF": 0.11, "LF": -0.07}, "split": 0.6, "long": 1.24, "gaze": -80.0, "muzzle": 0.045, "swallow": 17.0}
REAR = {"pitch": 70.0, "spine": 9.0, "back": 0.09, "sink": 0.04}

CLIPS = {
    "deer_doe": _deer(GRAZE, ALERT, BOLT),
    "deer_buck": _deer(GRAZE, ALERT, BOLT),
    "deer_fawn": _deer(GRAZE, ALERT, FAWN_BOLT),
    "bear": {
        "Run": (functools.partial(bolt, BEAR_RUN), gallop.seconds(BEAR_RUN), 60, True),
        "Eat": (functools.partial(eat, EAT), 4.0, 30, True),
        "RearUp": (functools.partial(rear_up, REAR), 4.5, 60, False),
    },
}


def add(key, rig, table=None):
    """Key the species' own clips (from `table`, default CLIPS) after its Idle and Walk. A rig cannot mix Euler and quaternion clips, so the old ones
    are converted; a species with none of its own is left as it was."""
    mine = (CLIPS if table is None else table).get(key)
    if not mine:
        return
    for name, (pose, seconds, fps, loop) in mine.items():
        kit.key_clip(rig, name, pose, seconds, fps=fps, loop=loop)
    kit.quaternions(rig)
