"""Idle, Walk and Peck for a bird on the biped-bird rig (biped_bird.py), keyed with clip_kit (tools/build_site_assets.py calls key() for each).

A species is a row of BIRDS. Lengths are armature units (the hen is drawn large and exported at 0.8 through the rig, so a metre in the GLB is 1.25 here),
angles degrees (positive pitch lowers the front), times shares of the clip. The hock that shows is the joint at the head of the Foot bone, pointing back; the
foot is planted by that joint. Idle and Peck start and end on the same pose.
"""

import functools
import math

from mathutils import Matrix, Vector

import clip_kit as kit
import clips_wild

SIDES = ("L", "R")
NECK = ("Neck1", "Neck2")
KNEE_FORWARD = (0, -1, 0)                 # the way the knee points (LegUpper to LegLower, hidden in the body), as in the rest pose
FITS = 3                                  # passes that lift a foot out of the floor
SOLVE = 5                                 # secant steps that put the head where it belongs
SEARCH = 16                               # halvings that bring the beak to the floor


class Bird:
    """What is measured once from a rig: the ankles, the hips' place, the skin, the beak's tip."""

    def __init__(self, rig):
        kit.reset(rig)
        self.skin = kit.Skin(rig)
        self.size = rig.matrix_world.to_scale().z
        bones = rig.data.bones
        self.ankle = {s: bones[f"Foot_{s}"].head_local.copy() for s in SIDES}
        self.hips = (bones["LegUpper_L"].head_local + bones["LegUpper_R"].head_local) / 2
        self.head = bones["Head"].head_local.copy()
        points = self.skin.world()
        head = self.skin.mask(["Head"]).nonzero()[0]
        self.beak = head[points[head, 1] <= points[head, 1].min() + 0.004 * self.size]
        self.bend = {}

    def beak_height(self):
        return float(self.skin.world()[self.beak, 2].min())


_MEASURED = {}


def measured(rig):
    key = (rig.name, rig.as_pointer())
    if key not in _MEASURED:
        _MEASURED[key] = Bird(rig)
    return _MEASURED[key]


def body(rig, bird, pitch=0.0, drop=0.0, side=0.0, roll=0.0):
    """Tip the body about the hips, sink it, shift it sideways and lean it (positive roll: toward the left)."""
    clips_wild.hips_about(rig, bird.hips, pitch, (side, 0.0, -drop))
    if roll:
        kit.turn(rig, "Hips", y=roll)


def foot(rig, bird, side, ahead=0.0, lift=0.0, fold=0.0, droop=0.0, clear=0.0, sink=0.0, tuck=0.0):
    """Put a foot's hock `ahead` of and `lift` above its rest place. The sole is flat at `fold` 0; at 1 the foot turns with the shank above it (the
    skin at the ankle belongs partly to both, so a foot turned by itself would come apart), `droop` degrees more. No part of it is left lower than `clear`
    above the floor. `sink` and `tuck` (armature units) move
    the top of the leg down and inward, so that the thigh stays in the body."""
    upper, lower, sole = f"LegUpper_{side}", f"LegLower_{side}", f"Foot_{side}"
    if sink or tuck:
        kit.turn(rig, upper, shift=(-tuck if side == "L" else tuck, 0.0, -sink))
    target = bird.ankle[side] + Vector((0.0, -ahead, lift))
    rest = rig.data.bones[sole].matrix_local.to_3x3()
    missed = kit.plant(rig, upper, lower, sole, target, pole=KNEE_FORWARD)
    turn = fold * _tilt(rig, lower, sole) + droop
    rotation = Matrix.Rotation(math.radians(turn), 3, "X") @ rest
    for _ in range(FITS):
        missed = kit.plant(rig, upper, lower, sole, target, foot_rotation=rotation, pole=KNEE_FORWARD)
        under = max(0.0, clear - bird.skin.lowest([sole, lower]) / bird.size)
        if under <= 0.0:
            break
        target.z += under
    return missed


def _tilt(rig, lower, sole):
    """How far (degrees about X) the shank has turned from rest."""
    now = rig.pose.bones[sole].head - rig.pose.bones[lower].head
    rest = rig.data.bones[sole].head_local - rig.data.bones[lower].head_local
    return math.degrees(math.atan2(now.y, -now.z) - math.atan2(rest.y, -rest.z))


def stand(rig, bird, sink=0.0):
    for side in SIDES:
        foot(rig, bird, side, sink=sink)


def tail(rig, lift, swing=0.0):
    kit.turn(rig, "Tail1", x=lift, z=swing)
    kit.turn(rig, "Tail2", x=lift * 0.4, z=swing * 0.6)


# ===== Idle =======================================================================================================

def idle(p, rig, t):
    """Slight breathing, the head turning and tilting in jerks with holds between, one flick of the tail."""
    bird = measured(rig)
    breath = math.sin(2 * math.pi * p["breaths"] * t)
    kit.turn(rig, "Spine", x=0.7 * breath)
    for side in SIDES:
        kit.turn(rig, f"Wing1_{side}", y=(1.0 if side == "L" else -1.0) * -0.8 * breath)
    yaw, tilt, nod = (kit.curve(t, p[name]) for name in ("yaw", "tilt", "nod"))
    kit.turn(rig, "Neck1", x=-0.7 * breath)
    kit.turn(rig, "Neck2", x=nod * 0.3, z=yaw * 0.4)
    kit.turn(rig, "Head", x=nod * 0.7, y=tilt, z=yaw * 0.6)
    flick = clips_wild.pulse(t, p["flick"], 0.03)
    tail(rig, 16.0 * flick, 9.0 * clips_wild.pulse(t, p["flick"] + 0.025, 0.025))
    stand(rig, bird)


# ===== Walk =======================================================================================================

def stride(p):
    """How far a planted foot goes back (armature units): the ground's speed over the stance."""
    return p["speed"] * p["seconds"] * p["duty"]


def step_path(p, phase):
    """(ahead, lift, fold) of a foot at `phase` of its stride: down while phase < duty, then carried forward."""
    duty, travel = p["duty"], stride(p)
    if phase < duty:
        return travel * (0.5 - phase / duty), 0.0, 0.0
    u = (phase - duty) / (1.0 - duty)
    slope = travel / duty * (1.0 - duty)                 # the ground's speed, per whole swing
    u2, u3 = u * u, u * u * u
    back = travel / 2 * (2 * u3 - 3 * u2 + 1) - travel / 2 * (3 * u2 - 2 * u3) + slope * (u3 - 2 * u2 + u) + slope * (u3 - u2)
    lift = p["lift"] * math.sin(math.pi * u ** 0.8) ** 1.2
    fold = kit.curve(u, [(0.0, 0.0), (0.25, 1.0), (0.7, 0.8), (1.0, 0.0)])
    return -back, lift, fold


def head_offset(p, t):
    """How far behind its middle place the head is (armature units): it stays with the ground for part of each step, then is thrust forward."""
    travel = p["speed"] * p["seconds"] / 2               # the body's way in one step
    far = p["bob"]
    hold = 2 * far / travel                              # the share of the step the head stands still in the world
    s = (t * 2 + p["thrust"]) % 1.0
    if s < hold:
        return -far + 2 * far * s / hold
    u = (s - hold) / (1.0 - hold)
    slope = 2 * far / hold * (1.0 - hold)
    u2, u3 = u * u, u * u * u
    return far * (2 * u3 - 3 * u2 + 1) - far * (3 * u2 - 2 * u3) + slope * (u3 - 2 * u2 + u) + slope * (u3 - u2)


def neck_bend(rig, angle):
    """Turn the two neck bones by `angle` (positive: forward and down), the head staying level."""
    held = {n: rig.pose.bones[n].matrix_basis.copy() for n in (*NECK, "Head")}
    kit.turn(rig, "Neck1", x=angle)
    kit.turn(rig, "Neck2", x=angle * 0.3)
    kit.turn(rig, "Head", x=-angle * 1.3)
    return held


def head_to(rig, y):
    """Bring the head to `y` (armature space) by bending the neck."""
    low, high = -5.0, 5.0
    found = []
    for angle in (low, high):
        held = neck_bend(rig, angle)
        found.append(rig.pose.bones["Head"].head.y)
        for name, matrix in held.items():
            rig.pose.bones[name].matrix_basis = matrix
        kit.update()
    angle = low + (y - found[0]) / (found[1] - found[0]) * (high - low)
    neck_bend(rig, angle)


def walk(p, rig, t):
    """Two steps in place: the planted feet go back at the ground's speed, the head is held and thrust once a step, the body leans over the foot."""
    bird = measured(rig)
    mid = p["duty"] / 2                                  # the left foot is in the middle of its stance
    over = math.cos(2 * math.pi * (t - mid))
    body(rig, bird, pitch=p["pitch"], drop=p["drop"] - p["rise"] * math.cos(4 * math.pi * (t - mid)), side=p["sway"] * over, roll=p["roll"] * over)
    kit.turn(rig, "Spine", y=-p["roll"] * 0.6 * over)
    head_to(rig, bird.head.y + head_offset(p, t))
    kit.turn(rig, "Head", y=-p["roll"] * 0.4 * over)
    tail(rig, 4.0 * math.cos(4 * math.pi * (t - mid)), 4.0 * over)
    for side, offset in zip(SIDES, (0.0, 0.5)):
        ahead, lift, fold = step_path(p, (t - offset) % 1.0)
        phase = (t - offset) % 1.0
        swung = max(0.0, phase - p["duty"]) / (1.0 - p["duty"])
        foot(rig, bird, side, ahead, lift, fold, p["droop"] * fold, p["clear"] * math.sqrt(max(0.0, math.sin(math.pi * swung))), tuck=p["tuck"])


# ===== Peck =======================================================================================================

def _dip(rig, bird, p, down, bend):
    """The body tipped, the neck bent by `bend` and the head pointed at the floor, all by the share `down`."""
    body(rig, bird, pitch=p["pitch"] * down, drop=p["drop"] * down)
    kit.turn(rig, "Neck1", x=bend * p["split"])
    kit.turn(rig, "Neck2", x=bend * (1.0 - p["split"]))
    kit.turn(rig, "Head", x=p["gaze"] * down - p["pitch"] * down - bend)


def beak_bend(rig, bird, p):
    """The bend of the neck that puts the beak's tip p["clear"] metres above the floor with the body fully tipped (bisection)."""
    if "peck" not in bird.bend:
        low, high = 0.0, 140.0
        for _ in range(SEARCH):
            mid = (low + high) / 2
            kit.reset(rig)
            _dip(rig, bird, p, 1.0, mid)
            if bird.beak_height() > p["clear"]:
                low = mid
            else:
                high = mid
        bird.bend["peck"] = low
        kit.reset(rig)
        _dip(rig, bird, p, 1.0, low)
        print(f"REPORT {rig.name} peck neck bend {low:.0f} deg, beak {bird.beak_height() * 1000:.1f} mm")
    return bird.bend["peck"]


def peck(p, rig, t):
    """The body tips forward, three quick pecks, up again and a short pause."""
    bird = measured(rig)
    full = beak_bend(rig, bird, p)
    kit.reset(rig)
    down = kit.curve(t, p["down"])
    back = kit.curve(t, p["again"])                      # the neck drawn back between the pecks
    _dip(rig, bird, p, down, full * down - p["back"] * back)
    tail(rig, -p["tail"] * down, 0.0)
    stand(rig, bird, p["sink"] * down)


# ===== the table ==================================================================================================

HEN_IDLE = {
    "breaths": 3,
    "yaw": [(0.0, 0.0), (0.12, 0.0), (0.14, 38.0), (0.29, 38.0), (0.31, 12.0), (0.44, 12.0), (0.46, -42.0), (0.62, -42.0), (0.64, 0.0), (1.0, 0.0)],
    "tilt": [(0.0, 0.0), (0.20, 0.0), (0.22, 16.0), (0.29, 16.0), (0.31, 0.0), (0.52, 0.0), (0.54, -18.0), (0.62, -18.0), (0.64, 0.0),
             (0.84, 0.0), (0.86, 10.0), (0.93, 10.0), (0.95, 0.0), (1.0, 0.0)],
    "nod": [(0.0, 0.0), (0.66, 0.0), (0.68, 16.0), (0.74, 16.0), (0.76, -8.0), (0.90, -8.0), (0.92, 0.0), (1.0, 0.0)],
    "flick": 0.78,
}
HEN_WALK = {"speed": 0.4375, "seconds": 25 / 60, "duty": 0.6, "lift": 0.022, "droop": 10.0, "pitch": 0.0, "drop": 0.002, "rise": 0.001,
            "sway": 0.008, "roll": 3.0, "bob": 0.026, "thrust": 0.0, "clear": 0.014, "tuck": 0.012}
HEN_PECK = {"pitch": 39.0, "sink": -0.006, "drop": 0.022, "split": 0.85, "gaze": 84.0, "clear": 0.002, "back": 30.0, "tail": 12.0,
            "down": [(0.0, 0.0), (0.04, 0.0), (0.24, 1.0), (0.68, 1.0), (0.88, 0.0), (1.0, 0.0)],
            "again": [(0.0, 0.0), (0.24, 0.0), (0.27, 0.0), (0.33, 1.0), (0.39, 0.0, "in"), (0.45, 1.0, "out"), (0.51, 0.0, "in"), (0.58, 0.8, "out"),
                      (0.68, 0.3), (0.88, 0.0), (1.0, 0.0)]}

# a pigeon is drawn at twice its size: it steps quickly, its head held and thrust further for its length, and bows low to peck
PIGEON_WALK = {**HEN_WALK, "speed": 0.50, "seconds": 20 / 60, "duty": 0.58, "lift": 0.016, "sway": 0.010, "bob": 0.030, "clear": 0.008, "tuck": 0.006}
PIGEON_PECK = {**HEN_PECK, "pitch": 34.0, "drop": 0.014, "tail": 6.0}


def _bird(idle_p, walk_p, peck_p):
    """The clips of one species: {clip: (pose, seconds, keys a second)}."""
    return {
        "Idle": (functools.partial(idle, idle_p), 6.0, 30),
        "Walk": (functools.partial(walk, walk_p), walk_p["seconds"], 60),
        "Peck": (functools.partial(peck, peck_p), 3.0, 60),
    }


CLIPS = {"chicken_hen": _bird(HEN_IDLE, HEN_WALK, HEN_PECK), "pigeon": _bird(HEN_IDLE, PIGEON_WALK, PIGEON_PECK)}


def key(species, rig, clip):
    """Key one of the species' clips on its rig."""
    pose, seconds, fps = CLIPS[species][clip]
    kit.key_clip(rig, clip, pose, seconds, fps=fps)
