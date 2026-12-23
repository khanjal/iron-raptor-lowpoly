"""A gallop for any animal on the shared quadruped rig (quadruped_rig.py), built on clip_kit only. A loop, in place.

Use it from a clips_<key>.py:

    import clip_gallop
    def run(rig, t):
        clip_gallop.gallop(rig, t, MY_PARAMS)          # a dict that overrides any of clip_gallop.DEFAULTS
    CLIPS = {"Run": (run, clip_gallop.seconds(MY_PARAMS), 60, True)}

Every length is a share of the rig's own leg length (top of the front leg above the floor, or the hind one, mean of the two), so the same numbers serve a
horse and a cat. Feet are "LF", "RF", "LH", "RH". Times are shares of the stride. Angles are degrees; positive pitch lowers the front.

Each foot is placed by its toe (the front-most vertices of its sole): while down it goes back in a straight line at the body's speed (speed = reach /
(duty / rate)), and lifts its heel late in the stance so the toe leaves last. In the swing it starts and ends with the ground's speed, so it lands without
skidding, clears the floor by `lift`, and folds its wrist or fetlock back by `fold`. The top of a leg slides forward and back with the foot (`slide`); a
leg marked `stiff` also rises and sinks to stay nearly straight while down (a horse's front leg). A two-bone solve (clip_kit.plant) does the rest.
`fold_curve`, `tuck` and `sink` shape the swing and seat the leg's top.

The body: `bob` (height), `pitch`, `flex` (spine arch: positive hunches), `neck` and `head` are (mean, amplitude, peak time), the value being
mean + amplitude * cos(2 pi (t - peak)); `bob2` adds a wave twice as fast. `tail` is the lift of the three tail bones, `tail_wave` their swing.
"""

import math

import numpy as np
from mathutils import Matrix, Vector

import clip_kit as kit

FEET = {"LF": ("Front", "L"), "RF": ("Front", "R"), "LH": ("Hind", "L"), "RH": ("Hind", "R")}
TOE_BAND = 0.03                      # sole vertices within this share of the leg of the floor and of the front-most one are the toe
FITS = 3                             # passes that put the skinned toe exactly on its path (the hoof is partly weighted to the leg above)
DEFAULTS = {                         # a horse: transverse gallop on the right lead, then one gathered flight
    "rate": 2.1,                     # strides a second
    "touchdown": {"LH": 0.0, "RH": 0.13, "LF": 0.28, "RF": 0.43},
    "duty": {"LH": 0.29, "RH": 0.29, "LF": 0.29, "RF": 0.29},
    "reach": {"Front": 0.78, "Hind": 0.78},      # how far a planted toe travels under the body; keep reach / duty the same for all legs
    "centre": {"Front": -0.04, "Hind": -0.04},   # where the middle of the stance is from the rest place (+ is back)
    "width": {"Front": 0.0, "Hind": 0.012},      # set out from the rest place
    "gather": {"Front": 0.0, "Hind": 0.0},       # further out in mid swing (- is in), so that front and hind legs pass beside each other
    "splay": {"Front": 0.0, "Hind": 0.0},        # share of that and of the width that the top of the leg makes itself
    "lift": {"Front": 0.25, "Hind": 0.22},       # the toe's height in mid swing
    "fold": {"Front": 105.0, "Hind": 80.0},      # wrist / fetlock fold in the swing
    "fold_curve": {"Front": ((0.32, 1.0), (0.55, 0.7), (0.85, 0.0)),    # (share of the swing, share of the fold); toe-off and landing are fixed
                   "Hind": ((0.32, 1.0), (0.55, 0.7), (0.85, 0.0))},
    "tuck": {"Front": 0.0, "Hind": 0.0},         # the toe passes this far back of its straight way in mid swing
    "sink": {"Front": 0.0, "Hind": 0.0},         # the top of the leg sits this far down inside the body
    "heel": {"Front": 30.0, "Hind": 30.0},       # heel up at toe-off
    "slide": {"Front": 0.28, "Hind": 0.12},      # share of the toe's travel that the top of the leg makes itself
    "stiff": {"Front": 1.0, "Hind": 0.0},        # 1: the leg stays nearly straight while down
    "pole": {"Front": (0, -1, 0), "Hind": (0, 1, 0)},      # which way the middle joint points
    "shift_limit": 0.16,             # the most a leg's top moves up or down
    "drop": 0.025,                   # the whole body rides this much below its rest height
    "bob": (0.0, 0.028, 0.84),       # highest in the gathered flight
    "bob2": (0.0, 0.0),              # a second, twice a stride: (amplitude, peak time), for a walk or a trot
    "sway": (0.0, 0.0),              # hips against chest once a stride: degrees of (yaw, roll)
    "pitch": (1.0, 4.0, 0.52),       # front lowest as the front legs carry
    "flex": (0.0, 2.0, 0.90),
    "neck": (20.0, 8.0, 0.50),       # the neck reaches out, and nods down as the front legs land
    "head": (-14.0, 5.0, 0.95),
    "ears": -18.0,
    "tail": (42.0, 18.0, 8.0),
    "tail_wave": 5.0,
}


def merged(params):
    """DEFAULTS with the caller's values over them (a dict value is merged key by key)."""
    out = {}
    for key, value in DEFAULTS.items():
        mine = (params or {}).get(key, value)
        out[key] = {**value, **mine} if isinstance(value, dict) else mine
    return out


def seconds(params=None):
    return 1.0 / merged(params)["rate"]


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def wave(t, spec):
    mean, amplitude, peak = spec
    return mean + amplitude * math.cos(2 * math.pi * (t - peak))


class Legs:
    """What the gallop measures once from a rig: each foot's toe and the leg's lengths, all in armature space."""

    def __init__(self, rig):
        kit.reset(rig)
        self.skin = kit.Skin(rig)
        self.to_rig = rig.matrix_world.inverted()
        rest = self.points()
        bones = rig.data.bones
        self.length = sum(bones[f"{end}Upper_L"].head_local.z for end in ("Front", "Hind")) / 2
        self.toe = {}
        self.feet = {}
        for foot, (end, side) in FEET.items():
            chain = tuple(f"{end}{part}_{side}" for part in ("Upper", "Lower", "Foot"))
            index = self.skin.mask([chain[2]]).nonzero()[0]
            sole = index[rest[index, 2] <= rest[index, 2].min() + TOE_BAND * self.length]
            toe = sole[rest[sole, 1] <= rest[sole, 1].min() + TOE_BAND * self.length]
            top, mid, ankle = (bones[n].head_local.copy() for n in chain)
            self.toe[foot] = toe
            self.feet[foot] = {"chain": chain, "end": end, "toe": Vector(rest[toe].mean(axis=0)), "ankle": ankle,
                               "top": top, "bones": (mid - top).length + (ankle - mid).length}

    def points(self):
        """Every vertex in armature space."""
        return self.skin.world() @ np.array(self.to_rig.to_3x3()).T + np.array(self.to_rig.translation)

    def under(self, foot):
        """How far a foot (with the leg above it) is under the floor now, in armature units; 0 when it is not."""
        return -min(0.0, self.skin.lowest(self.feet[foot]["chain"][1:])) * self.to_rig.to_scale().z

    def toe_now(self, foot):
        return Vector(self.points()[self.toe[foot]].mean(axis=0))


_MEASURED = {}


def legs_of(rig):
    key = (rig.name, rig.as_pointer())
    if key not in _MEASURED:
        pose = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
        _MEASURED[key] = Legs(rig)
        for pb in rig.pose.bones:
            pb.matrix_basis = pose[pb.name]
        kit.update()
    return _MEASURED[key]


def body(rig, t, p, legs):
    """Height, pitch, spine, neck, head, ears and tail."""
    twice, peak = p["bob2"]
    lift = legs.length * (wave(t, p["bob"]) + twice * math.cos(4 * math.pi * (t - peak)) - p["drop"])
    yaw, roll = (angle * math.sin(2 * math.pi * t) for angle in p["sway"])
    pitch = wave(t, p["pitch"])
    hips = rig.pose.bones["Hips"]
    head = hips.head.copy()
    ends = [legs.feet[f]["top"] for f in ("LF", "LH")]
    centre = Vector((0.0, (ends[0].y + ends[1].y) / 2, (ends[0].z + ends[1].z) / 2))
    moved = Matrix.Rotation(math.radians(pitch), 3, "X") @ (head - centre) + centre - head
    kit.turn(rig, "Hips", x=pitch, y=roll, z=-yaw, shift=moved + Vector((0, 0, lift)))
    flex = wave(t, p["flex"])
    kit.turn(rig, "Spine", x=flex)
    kit.turn(rig, "Chest", x=flex, y=-roll, z=2 * yaw)
    neck = wave(t, p["neck"])
    kit.turn(rig, "Neck1", x=neck * 0.65 - 2 * flex)
    kit.turn(rig, "Neck2", x=neck * 0.35)
    kit.turn(rig, "Head", x=wave(t, p["head"]))
    for side in "LR":
        kit.turn(rig, f"Ear_{side}", x=p["ears"])
    swing = p["tail_wave"] * math.sin(2 * math.pi * t)
    for i, (name, up) in enumerate(zip(("Tail1", "Tail2", "Tail3"), p["tail"])):
        kit.turn(rig, name, x=up + p["tail_wave"] * math.sin(2 * math.pi * t - 0.9 * (i + 1)), z=swing * (i + 1) / 3)


def toe_path(t, foot, p, legs):
    """(toe offset from rest as (back, up), hoof turn in degrees, stance share 0..1 or None in the swing, swing share) of a foot at time t."""
    end = FEET[foot][0]
    duty = p["duty"][foot]
    span = p["reach"][end] * legs.length
    mid = p["centre"][end] * legs.length
    phase = (t - p["touchdown"][foot]) % 1.0
    heel = p["heel"][end]
    if phase < duty:
        s = phase / duty
        return (mid + span * (s - 0.5), 0.0), heel * smooth((s - 0.55) / 0.45), s, None
    u = (phase - duty) / (1.0 - duty)
    slope = span / duty * (1.0 - duty)                      # the ground's speed, per whole swing
    start, stop = mid + span / 2, mid - span / 2
    u2, u3 = u * u, u * u * u
    back = (start * (2 * u3 - 3 * u2 + 1) + stop * (3 * u2 - 2 * u3)) + slope * (u3 - 2 * u2 + u) + slope * (u3 - u2)
    back += p["tuck"][end] * legs.length * math.sin(math.pi * u) ** 2
    up = p["lift"][end] * legs.length * math.sin(math.pi * u ** 0.8) ** 1.2
    fold = p["fold"][end]
    turn = kit.curve(u, [(0.0, heel), *((at, fold * share) for at, share in p["fold_curve"][end]), (1.0, 0.0)])
    return (back, up), turn, None, u


def _fit(legs, foot, p, back):
    """How far up the top of a leg must move for the leg to reach a planted toe `back` behind its place (armature units)."""
    info = legs.feet[foot]
    end = info["end"]
    across = abs(info["ankle"].y + back - info["top"].y - p["slide"][end] * back)
    longest = 0.99 * info["bones"]
    height = math.sqrt(max(0.0, longest * longest - across * across))
    need = info["ankle"].z + height - info["top"].z + legs.length * p["drop"]
    if need > 0:
        need *= p["stiff"][end]                             # only a stiff leg pushes its top up to stay straight
    elif not p["stiff"][end]:
        need = min(0.0, info["ankle"].z + math.sqrt(max(0.0, (kit.REACH * info["bones"]) ** 2 - across ** 2)) - info["top"].z + legs.length * p["drop"])
    limit = p["shift_limit"] * legs.length
    return max(-limit, min(limit, need))


def _out(foot, p, legs, swing):
    """How far to the side of its rest place the foot is (+ is the animal's left); constant while it is down."""
    end, side = FEET[foot]
    share = p["width"][end] + (0.0 if swing is None else p["gather"][end] * math.sin(math.pi * swing) ** 2)
    return (1.0 if side == "L" else -1.0) * share * legs.length


def _top_shift(legs, foot, p, back, stance, swing):
    end = FEET[foot][0]
    if stance is not None:
        rise = _fit(legs, foot, p, back)
    else:
        span = p["reach"][end] * legs.length
        mid = p["centre"][end] * legs.length
        rise = (_fit(legs, foot, p, mid + span / 2) * (1.0 - smooth(swing / 0.35))
                + _fit(legs, foot, p, mid - span / 2) * smooth((swing - 0.65) / 0.35))
    return Vector((p["splay"][end] * _out(foot, p, legs, swing), p["slide"][end] * back, rise - p["sink"][end] * legs.length))


def place(rig, t, foot, p, legs):
    """Put one foot where it belongs at time t; returns how far the toe missed (armature units)."""
    info = legs.feet[foot]
    end = info["end"]
    (back, up), turn, stance, swing = toe_path(t, foot, p, legs)
    upper, lower, hoof = info["chain"]
    # the top follows the foot; over the swing the body's bob is left in
    kit.turn(rig, upper, shift=_top_shift(legs, foot, p, back, stance, swing))
    goal = info["toe"] + Vector((_out(foot, p, legs, swing), back, up))
    rotation = Matrix.Rotation(math.radians(turn), 3, "X") @ rig.data.bones[hoof].matrix_local.to_3x3()
    target = goal - Matrix.Rotation(math.radians(turn), 3, "X") @ (info["toe"] - info["ankle"])
    for _ in range(FITS):
        kit.plant(rig, upper, lower, hoof, target, foot_rotation=rotation, pole=p["pole"][end])
        miss = goal - legs.toe_now(foot)
        target += miss
    kit.plant(rig, upper, lower, hoof, target, foot_rotation=rotation, pole=p["pole"][end])
    for _ in range(FITS):                                        # a hoof that tips over its toe would dip its other edge into the floor
        under = Vector((0.0, 0.0, legs.under(foot)))
        goal += under
        target += under
        kit.plant(rig, upper, lower, hoof, target, foot_rotation=rotation, pole=p["pole"][end])
    return (goal - legs.toe_now(foot)).length


def gallop(rig, t, params=None):
    """Pose the (reset) rig at time t (0..1) of one stride. Returns {foot: miss of the toe, armature units}."""
    p = merged(params)
    legs = legs_of(rig)
    body(rig, t, p, legs)
    return {foot: place(rig, t, foot, p, legs) for foot in FEET}
