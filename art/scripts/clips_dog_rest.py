"""The dogs' resting clips (tools/build_site_assets.py adds them after their gaits): Sit (a loop), LieDown (once, from Idle to the sleeping pose) and
Sleep (a loop, curled on the right side), for every dog on the quadruped rig.

One set of poses serves all breeds, measured from each rig: its leg lengths, rest places and the skin's lowest points. A pose is a small table of
numbers (a "state": where the hips are, how the trunk is tipped, where each paw is, how the neck, head and tail are turned); states are mixed to move
between them and posed by build(). The body is set down on its lowest point, then the legs are solved: the front paws decide how high the shoulders are
(the forelegs stay straight, having no elbow bone), and the hind toes stay at their rest place while the dog goes down.
Asleep, it is rolled onto its right flank: there the legs, neck and tail are turned about the body's own axes and each is brought down to the floor.

Lengths are shares of the leg, angles degrees (positive pitch lowers the front), times shares of the clip. BREED holds the few numbers a breed changes.
"""

import functools
import math

from mathutils import Euler, Matrix, Vector

import clip_gallop as gallop
import clip_kit as kit
import clips_wild

FRONT = ("LF", "RF")
HIND = ("LH", "RH")
TRUNK = ("Hips", "Spine", "Chest")
TAIL = clips_wild.TAIL
SIDE = {"LF": 1.0, "RF": -1.0, "LH": 1.0, "RH": -1.0}
SECONDS = {"Sit": 5.0, "LieDown": 2.7, "Sleep": 7.0}
BREATHS = {"Sit": 3, "Sleep": 2}
STRAIGHT = 0.998                       # of the front leg's length: how far the shoulder stands from a planted paw
BASE = {
    # sitting: `sit_pitch` tips the nose up, `sit_spine` and `sit_chest` add to it
    "sit_pitch": 40.0, "sit_spine": 5.0, "sit_chest": 4.0, "sit_forward": 0.0, "sit_toe": -0.20, "sit_knee_out": 0.1, "sit_hind_out": 0.09,
    "sit_neck": 0.55, "sit_long": 1.0,          # how much of the trunk's tip the neck takes back; `long` stretches the neck
    # lying: the shoulders end `lie_shoulder` under where the trunk alone would put them; the hips move `lie_back` behind their rest place
    "lie_back": 0.20, "lie_shoulder": 0.17, "lie_front_out": 0.20, "lie_elbows_out": 0.11, "lie_long": 1.06,
    "lie_hind_out": 0.09, "lie_knee_out": 0.25,
    "paw_follow": 0.55, "hind_turn": -4.0, "sit_knee_up": 0.1,
    "lie_spine": 0.0, "lie_chest": 0.0,  # the spine and chest bent down (degrees) to lower a deep-chested dog's brisket
}
BREED = {
    "dog_beagle": {"lie_front_out": 0.27, "lie_elbows_out": 0.15},
    "dog_husky": {"lie_front_out": 0.23, "lie_elbows_out": 0.13},
    "dog_retriever": {"lie_front_out": 0.24, "lie_elbows_out": 0.14},
    "dog_dachshund": {"lie_front_out": 0.24, "lie_elbows_out": 0.13, "sit_pitch": 28.0, "sit_toe": -0.15, "lie_shoulder": 0.10, "lie_back": 0.25},
    "dog_bulldog": {"sit_pitch": 33.0, "sit_toe": -0.18, "lie_spine": 18.0, "lie_chest": 55.0, "sit_neck": 0.30, "sit_long": 1.25,
                    "lie_long": 1.35, "lie_front_out": 0.21, "lie_elbows_out": 0.14},
}
_STATES = {}


# ===== the rig's measures =========================================================================================

def _numbers(key):
    return {**BASE, **BREED.get(key, {})}


def _units(rig, metres):
    """Armature units of a length in metres."""
    return metres / rig.matrix_world.to_scale().z


def _rest(rig, name):
    return rig.data.bones[name].head_local.copy()


def _lowest(rig, legs, bones):
    return _units(rig, legs.skin.lowest(bones))


def _x(angle):
    return Matrix.Rotation(math.radians(angle), 3, "X")


# ===== posing a state =============================================================================================

def _body(rig, legs, s):
    """Tip and move the trunk; the hips are put where s says (height as a share of the leg above the rest place)."""
    hips = (_rest(rig, "HindUpper_L") + _rest(rig, "HindUpper_R")) / 2
    clips_wild.hips_about(rig, hips, s["pitch"], (0.0, s["back"] * legs.length, s["up"] * legs.length))
    drop = s["rump"] * legs.length
    kit.turn(rig, "Hips", shift=(0.0, 0.0, -drop))
    kit.turn(rig, "Spine", x=s["spine"], shift=(0.0, 0.0, drop))
    kit.turn(rig, "Chest", x=s["chest"], shift=(0.0, 0.0, s["breath"]))


def _front(rig, legs, s, foot):
    """A foreleg from its paw: the shoulder is moved so that the leg is straight."""
    upper, lower, paw = legs.feet[foot]["chain"]
    info = legs.feet[foot]
    ankle = info["ankle"] + Vector((SIDE[foot] * s["front_out"] * legs.length, s[f"{foot}_y"] * legs.length, 0.0))
    ankle.z += s[f"{foot}_up"] * legs.length
    top = rig.pose.bones[upper].head.copy()
    reach = STRAIGHT * info["bones"]
    across = math.hypot(ankle.y - top.y, ankle.x - top.x - SIDE[foot] * s["elbows_out"] * legs.length)
    wanted = ankle.z + math.sqrt(max(0.0, reach * reach - across * across)) + s[f"{foot}_raise"] * legs.length
    kit.turn(rig, upper, shift=(SIDE[foot] * s["elbows_out"] * legs.length, 0.0, (wanted - top.z) * s["straight"]))
    target = ankle + Vector((0.0, 0.0, s[f"{foot}_lift"] * legs.length))
    rotation = _x(-s["paw_follow"] * _swung(info, rig.pose.bones[upper].head, ankle)) @ rig.data.bones[paw].matrix_local.to_3x3()
    kit.plant(rig, upper, lower, paw, target, foot_rotation=rotation, pole=(0, -1, 0))


def _swung(info, top, ankle):
    """How many degrees further forward than at rest a foreleg reaches from `top` to `ankle` (never back of it)."""
    ahead = math.atan2(top.y - ankle.y, top.z - ankle.z) - math.atan2(info["top"].y - info["ankle"].y, info["top"].z - info["ankle"].z)
    return max(0.0, math.degrees(ahead))


def _hind(rig, legs, s, foot):
    """A hind leg from its toe: the toe stays where it is put, and the foot turns flat about it."""
    upper, lower, paw = legs.feet[foot]["chain"]
    info = legs.feet[foot]
    turn = s["hind_turn"]
    toe = info["toe"] + Vector((SIDE[foot] * s["hind_out"] * legs.length, s["toe_y"] * legs.length, s[f"{foot}_up"] * legs.length))
    ankle = toe - _x(turn) @ (info["toe"] - info["ankle"])
    rotation = _x(turn) @ rig.data.bones[paw].matrix_local.to_3x3()
    hips = rig.pose.bones["Hips"]
    turned = hips.matrix.to_3x3().normalized() @ hips.bone.matrix_local.to_3x3().normalized().inverted()
    knee = Vector((SIDE[foot] * s["knee_out"], -1.0, s["knee_up"]))            # which way the knee points in the world, however the hips are tipped
    kit.plant(rig, upper, lower, paw, ankle, foot_rotation=rotation, pole=turned.inverted() @ knee)


def _settle(rig, legs, s, foot):
    """Solve a leg, then raise its paw (and a foreleg's shoulder) clear of the floor if the turned sole or the lying leg dips into it."""
    mine = dict(s)
    solve = _front if foot in FRONT else _hind
    solve(rig, legs, mine, foot)
    upper, _, paw = legs.feet[foot]["chain"]
    for _ in range(3):
        under = -_lowest(rig, legs, [paw])
        leg = -_lowest(rig, legs, [upper]) if foot in FRONT else 0.0
        if max(under, leg) < 1e-5:
            return
        mine[f"{foot}_up"] += max(0.0, under) / legs.length
        if foot in FRONT:
            mine[f"{foot}_raise"] += max(0.0, leg) / legs.length
        solve(rig, legs, mine, foot)


def _turn_ear(rig, legs, name, held, angle):
    """Turn the ear from `held` by one of eight ways (out, in, back, forward and between) until it is off the floor; whether one did it."""
    for x, y in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        rig.pose.bones[name].matrix_basis = held
        kit.update()
        kit.turn(rig, name, x=x * angle, y=y * angle)
        if _lowest(rig, legs, [name]) > 0.0:
            return True
    return False


def _clear_ears(rig, legs):
    """A long ear that would go under the floor is turned until it lies on it."""
    for name in clips_wild.EARS:
        if _lowest(rig, legs, [name]) > 0.0:
            continue
        held = rig.pose.bones[name].matrix_basis.copy()
        for angle in range(5, 100, 5):
            if _turn_ear(rig, legs, name, held, angle):
                break


def _neck(rig, s):
    """The neck turned by s["neck"] in an arc, the head left at s["head"] degrees from level (+ nose down) whatever the trunk does."""
    kit.turn(rig, "Neck1", x=s["neck"] * 0.6, z=s["look"] * 0.6, shift=(0.0, 0.0, -s["breath"]))
    clips_wild.lengthen(rig, "Neck2", s["long"])
    kit.turn(rig, "Neck2", x=s["neck"] * 0.4, z=s["look"] * 0.4)
    clips_wild.lengthen(rig, "Head", s["long"])
    kit.turn(rig, "Head", x=s["head"] - s["neck"] - s["pitch"] - s["spine"] - s["chest"])


def _tail(rig, legs, s):
    """The tail turned as s says, then raised until none of it is under the floor."""
    for i, name in enumerate(TAIL):
        kit.turn(rig, name, x=s[f"tail{i}"], z=s[f"swing{i}"])
    for _ in range(20):
        if _lowest(rig, legs, TAIL) > 0.001:
            return
        kit.turn(rig, "Tail1", x=2.0)


def build(rig, s):
    """Pose the (reset) rig as the state s."""
    legs = gallop.legs_of(rig)
    _body(rig, legs, s)
    for foot in gallop.FEET:
        _settle(rig, legs, s, foot)
    _neck(rig, s)
    _tail(rig, legs, s)
    clips_wild.ears(rig, (s["ear_l"], 0.0), (s["ear_r"], 0.0))
    _clear_ears(rig, legs)


# ===== making the states ==========================================================================================

def _blank():
    s = dict.fromkeys(("pitch", "spine", "chest", "back", "up", "breath", "front_out", "straight", "toe_y", "hind_out", "hind_turn", "knee_out",
                       "neck", "head", "look", "ear_l", "ear_r", "elbows_out", "rump", "knee_up", "paw_follow"), 0.0)
    s["long"] = 1.0
    for foot in gallop.FEET:
        s.update({f"{foot}_y": 0.0, f"{foot}_lift": 0.0, f"{foot}_up": 0.0, f"{foot}_raise": 0.0})
    for i in range(3):
        s.update({f"tail{i}": 0.0, f"swing{i}": 0.0})
    return s


def _seat(rig, legs, s, bones):
    """Lower (or raise) the hips until the lowest vertex of `bones` rests on the floor."""
    kit.reset(rig)
    _body(rig, legs, s)
    s["up"] -= _lowest(rig, legs, bones) / legs.length
    kit.reset(rig)


def _level(rig, legs, s):
    """The trunk's pitch with chest and rump at the same height (bisection)."""
    low, high = -60.0, 40.0
    for _ in range(12):
        s["pitch"] = (low + high) / 2
        _seat(rig, legs, s, TRUNK)
        _body(rig, legs, s)
        rump = _lowest(rig, legs, ["Hips"]) - _lowest(rig, legs, ["Chest"])
        kit.reset(rig)
        if rump > 0.0:
            high = s["pitch"]                   # the rump is off the floor: tip the nose up (negative) further
        else:
            low = s["pitch"]
    _seat(rig, legs, s, TRUNK)


def _drop_rump(rig, legs, s):
    """A dog's chest hangs lower than its rump: let the rump's skin down (the Hips bone alone, the spine stays) until both rest on the floor."""
    _level(rig, legs, s)
    for _ in range(4):
        kit.reset(rig)
        _body(rig, legs, s)
        ends = _lowest(rig, legs, ["Hips"]) - _lowest(rig, legs, ["Spine"])
        s["rump"] += ends / legs.length
        _seat(rig, legs, s, TRUNK)


def _turned_tail(rig, name, held, angle):
    rig.pose.bones[name].matrix_basis = held
    kit.update()
    kit.turn(rig, name, x=angle)


def _lay_tail(rig, legs, s):
    """Each tail bone turned as low as it goes without its skin under the floor."""
    kit.reset(rig)
    _body(rig, legs, s)
    for i, name in enumerate(TAIL):
        below = TAIL[i:]
        held = rig.pose.bones[name].matrix_basis.copy()
        angle = 0.0
        step = -4.0 if _lowest(rig, legs, below) > 0.0 else 4.0
        for _ in range(35):
            clear = _lowest(rig, legs, below) > 0.0
            if clear == (step > 0.0):
                break
            angle += step
            _turned_tail(rig, name, held, angle)
        if step < 0.0 and _lowest(rig, legs, below) < 0.0:
            angle -= step
            _turned_tail(rig, name, held, angle)
        s[f"tail{i}"] = angle
    kit.reset(rig)


def _sit(rig, legs, p):
    s = _blank()
    s.update({"pitch": -p["sit_pitch"], "spine": -p["sit_spine"], "chest": -p["sit_chest"], "straight": 1.0, "toe_y": p["sit_toe"],
              "hind_out": p["sit_hind_out"], "hind_turn": p["hind_turn"], "knee_out": p["sit_knee_out"], "knee_up": p["sit_knee_up"],
              "paw_follow": p["paw_follow"], "head": 4.0, "long": p["sit_long"]})
    _seat(rig, legs, s, ["Hips"])
    _body(rig, legs, s)
    top = rig.pose.bones["FrontUpper_L"].head.copy()
    s["back"] = (_rest(rig, "FrontUpper_L").y - top.y) / legs.length + p["sit_forward"]          # the shoulders stay over the front paws
    kit.reset(rig)
    s["neck"] = (p["sit_pitch"] + p["sit_spine"] + p["sit_chest"]) * p["sit_neck"]
    _lay_tail(rig, legs, s)
    return s


def _lie(rig, legs, p):
    s = _blank()
    s.update({"spine": p["lie_spine"], "chest": p["lie_chest"], "back": p["lie_back"], "front_out": p["lie_front_out"], "elbows_out": p["lie_elbows_out"],
              "long": p["lie_long"],
              "hind_out": p["lie_hind_out"], "hind_turn": p["hind_turn"],
              "knee_up": p["sit_knee_up"], "knee_out": p["lie_knee_out"], "straight": 1.0, "paw_follow": p["paw_follow"]})
    _drop_rump(rig, legs, s)
    _body(rig, legs, s)
    info = legs.feet["LF"]
    top = rig.pose.bones["FrontUpper_L"].head.copy()
    wanted = top.z - p["lie_shoulder"] * legs.length
    reach = STRAIGHT * info["bones"]
    ahead = math.sqrt(max(0.0, reach * reach - (wanted - info["ankle"].z) ** 2 - ((s["front_out"] - s["elbows_out"]) * legs.length) ** 2))
    s["LF_y"] = s["RF_y"] = (top.y - ahead - info["ankle"].y) / legs.length
    kit.reset(rig)
    _lay_tail(rig, legs, s)
    return s


def states(rig, key):
    """{name: state} of one rig: sit (the loop), down (hind end on the floor, front paws still planted) and lie (chest down)."""
    at = (rig.name, rig.as_pointer())
    if at in _STATES:
        return _STATES[at]
    p = _numbers(key)
    legs = gallop.legs_of(rig)
    sit_state = _sit(rig, legs, p)
    lie = _lie(rig, legs, p)
    down = dict(sit_state, back=p["lie_back"] * 0.7, toe_y=0.0, hind_out=p["lie_hind_out"] * 0.7, knee_out=p["lie_knee_out"], neck=30.0)
    _seat(rig, legs, down, ["Hips"])
    _lay_tail(rig, legs, down)
    _STATES[at] = {"sit": sit_state, "down": down, "lie": lie}
    kit.reset(rig)
    return _STATES[at]


def mix(a, b, share):
    return {k: a[k] + (b[k] - a[k]) * share for k in a}


# ===== the clips ==================================================================================================

def _flicks(t, at):
    return sum(clips_wild.pulse(t, when, 0.035) for when in at)


def sit(key, rig, t):
    base = states(rig, key)["sit"]
    kit.reset(rig)
    legs = gallop.legs_of(rig)
    breath = math.sin(2 * math.pi * BREATHS["Sit"] * t)
    s = dict(base, breath=0.008 * legs.length * breath, look=4.0 * math.sin(2 * math.pi * t) * clips_wild.pulse(t, 0.3, 0.3),
             neck=base["neck"] - 1.0 * breath, head=base["head"] + 2.0 * math.sin(2 * math.pi * t),
             ear_l=-24.0 * _flicks(t, (0.22, 0.30)), ear_r=-22.0 * _flicks(t, (0.68,)))
    for i, share in enumerate((10.0, 9.0, 8.0)):
        s[f"swing{i}"] = share * math.sin(2 * math.pi * t - 0.7 * i)
    build(rig, s)


def _phase(t, start, end):
    return gallop.smooth((t - start) / (end - start))


def _lift_paws(rig, legs):
    """Half way between two poses that stand on the floor a paw can be a little under it: raise the hips by that much.
    (Planting the legs again twists them, and the keys in between then swing wide.)"""
    under = -_lowest(rig, legs, [legs.feet[foot]["chain"][2] for foot in gallop.FEET])
    if under > 0.0:
        kit.turn(rig, "Hips", shift=(0.0, 0.0, under + _units(rig, 0.0005)))


def _lift_clear(rig, legs, s):
    """Between two poses that rest on the floor a part can be a little under it: raise the hips by that much and solve again."""
    for _ in range(6):
        under = -_lowest(rig, legs, None)
        if under < _units(rig, 0.0008):
            return
        s["up"] += (under + _units(rig, 0.001)) / legs.length
        kit.reset(rig)
        build(rig, s)


# ===== asleep, curled on one side =================================================================================
# The dog is rolled onto its right flank. Trunk, legs, neck and tail are turned about the BODY's axes (x: curl and swing
# fore and aft, positive towards the belly and the tail; y: towards the floor side; z: the neck and tail's way down).

SLEEP_BASE = {
    "roll": -88.0,                      # about the forward axis: negative puts the right flank down
    "spine_curl": 12.0, "chest_curl": 12.0,
    "neck_fold": 56.0, "head_fold": 24.0, "head_flat": 0.6,      # the chin comes towards the chest; how much of its drop the head takes back
    "head_roll": 0.0,                   # the head turned about its own muzzle
    # per leg: (upper, lower, paw) swing in degrees, negative forwards
    "leg_LF": (24.0, 70.0, 24.0), "leg_RF": (32.0, 72.0, 24.0), "leg_LH": (-62.0, 66.0, -50.0), "leg_RH": (-70.0, 68.0, -50.0),
    "front_height": 0.07, "hind_height": 0.08,          # metres: how far over the floor the upper (left) legs lie, on the lower ones
    "tail_curl": -26.0, "tail_swing": 0.0,      # swing: the whole tail from its root, negative towards the paws
    "ear_r": (0.0, 0.0, 0.0),           # how the ear underneath is turned, so that a long one lies clear of the neck
    # the neck and head lowered, and the tail raised, half way through the roll (degrees), to keep them out of the legs
    "via_neck": 0.0, "via_head": 0.0, "via_tail": 0.0, "via_wag": 0.0,      # wag: the tail swung aside
    "start_neck": 0.46, "start_tail": 0.55, "start_LF": 0.60, "start_RF": 0.54, "start_LH": 0.60, "start_RH": 0.52,  # when each part starts to roll over
    # per leg, the way round half way through the roll: (swing, towards the floor side) added to the upper leg, degrees
    "via_LF": (0.0, -30.0), "via_RF": (0.0, 0.0), "via_LH": (0.0, -30.0), "via_RH": (0.0, 0.0),
    "breath": 0.0175,                   # of the chest's depth: how far the ribs rise
}
def _legs_as(lf, rf, lh, rh, front, hind, via_lh=(0.0, -30.0), via_rh=(0.0, 0.0), **more):
    """A breed's own folding and roll: each leg's swings, the heights the upper legs lie at and the hind legs' way round, found by
    searching for the least overlap."""
    return {"leg_LF": lf, "leg_RF": rf, "leg_LH": lh, "leg_RH": rh, "front_height": front, "hind_height": hind,
            "via_LH": via_lh, "via_RH": via_rh, **more}


_CURLED = {"spine_curl": 20.0, "chest_curl": 20.0}
_COLLIE = _legs_as((-22.0, 90.0, -6.0), (-17.0, 72.0, 0.0), (-76.0, 66.0, -50.0), (-74.0, 68.0, -50.0), 0.070, 0.067, (30.0, -30.0), (30.0, 0.0),
                   neck_fold=59.0, head_fold=25.0, ear_r=(40.0, 80.0, 0.0), via_RF=(30.0, 0.0), **_CURLED)
SLEEP_BREED = {
    "dog_collie": _COLLIE, "dog_collie_merle": _COLLIE, "dog_collie_brindle": _COLLIE,
    "dog_bulldog": _legs_as((25.0, 80.0, 20.0), (30.0, 70.0, 20.0), (-85.0, 115.0, -10.0), (-3.0, 70.0, -105.0), 0.088, 0.025, (30.0, -60.0), (30.0, 60.0),
                            via_RF=(0.0, 30.0), start_RH=0.52, neck_fold=20.0, head_fold=18.0, start_neck=0.58),
    "dog_beagle": _legs_as((24.0, 70.0, 0.0), (38.0, 36.0, -28.0), (-62.0, 66.0, -30.0), (-63.0, 68.0, -28.0), 0.047, 0.080, via_rh=(-30.0, 0.0),
                           neck_fold=65.0, head_fold=25.0, ear_r=(-60.0, 0.0, 0.0), tail_curl=-40.0, tail_swing=-60.0, via_RF=(0.0, 30.0), **_CURLED),
    "dog_dachshund": _legs_as((24.0, 70.0, 24.0), (30.0, 72.0, 28.0), (-62.0, 66.0, -84.0), (-80.0, 90.0, -44.0), 0.024, 0.020,
                              neck_fold=50.0, head_fold=5.0, head_flat=0.4, head_roll=20.0, ear_r=(-60.0, 0.0, 0.0),
                              spine_curl=24.0, chest_curl=24.0, tail_curl=-55.0),
    "dog_shepherd": _legs_as((8.0, 80.0, 0.0), (10.0, 70.0, 0.0), (-45.0, 60.0, -14.0), (-75.0, 90.0, 0.0), 0.085, 0.112, (60.0, -30.0),
                             start_LH=0.48, neck_fold=100.0, head_flat=1.3, start_neck=0.46, via_RF=(0.0, 30.0)),
    "dog_husky": _legs_as((5.0, 70.0, 4.0), (5.0, 70.0, 4.0), (-45.0, 70.0, -60.0), (-72.0, 100.0, -25.0), 0.073, 0.045, (30.0, -30.0), (-30.0, 30.0),
                          neck_fold=65.0, head_fold=5.0, head_flat=0.4, tail_curl=-40.0, tail_swing=-120.0, via_RF=(30.0, 0.0), **_CURLED),
    "dog_retriever": _legs_as((-15.0, 70.0, 4.0), (-15.0, 70.0, 4.0), (-25.0, 40.0, -70.0), (-55.0, 80.0, -30.0), 0.085, 0.070, (30.0, -60.0),
                              (-30.0, 0.0), neck_fold=55.0, head_fold=15.0, head_flat=0.5, ear_r=(-70.0, 0.0, 0.0),
                              tail_curl=-45.0, via_RF=(30.0, 0.0), **_CURLED),
    "dog_stray": _legs_as((-5.0, 70.0, 0.0), (-5.0, 75.0, 0.0), (-30.0, 60.0, -50.0), (-50.0, 70.0, -14.0), 0.052, 0.050, (30.0, -30.0), (-30.0, 0.0),
                          neck_fold=48.0, head_fold=38.0, head_flat=0.14, ear_r=(-30.0, 30.0, 0.0), tail_curl=-40.0, tail_swing=-90.0),
}
_SLEEP_STATES = {}


def _about_body(rig, name, roll, x=0.0, y=0.0, z=0.0):
    """Turn a bone about the axes of the rolled body, through the bone's head."""
    pb = rig.pose.bones[name]
    frame = Matrix.Rotation(math.radians(roll), 3, "Y")
    turn = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix()
    at = Matrix.Translation(pb.head.copy())
    pb.matrix = at @ (frame @ turn @ frame.inverted()).to_4x4() @ at.inverted() @ pb.matrix
    kit.update()


def _tilt(rig, name, angle, far=None):
    """Turn a bone up (degrees, about its head) whichever way the line to `far`'s tail (its own, by default) points over the floor."""
    pb = rig.pose.bones[name]
    axis = (rig.pose.bones[far or name].tail - pb.head).cross(Vector((0.0, 0.0, 1.0)))
    if axis.length < 1e-6:
        return
    at = Matrix.Translation(pb.head.copy())
    pb.matrix = at @ Matrix.Rotation(math.radians(angle), 4, axis.normalized()) @ at.inverted() @ pb.matrix
    kit.update()


def _solve(rig, legs, turn_to, bones, height, span, steps=24):
    """The angle in `span` (small to large) at which `turn_to(angle)` first brings the lowest skin of `bones` down to `height` metres."""
    held = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}

    def low(angle):
        for name, basis in held.items():
            rig.pose.bones[name].matrix_basis = basis
        kit.update()
        turn_to(angle)
        return _lowest(rig, legs, bones) - _units(rig, height)

    start, end = span
    before = start
    for i in range(steps + 1):
        angle = start + (end - start) * i / steps
        if low(angle) <= 0.0:
            a, b = before, angle
            for _ in range(10):
                middle = (a + b) / 2
                a, b = (a, middle) if low(middle) <= 0.0 else (middle, b)
            low(a)
            return a
        before = angle
    best = min((start + (end - start) * i / steps for i in range(steps + 1)), key=low)
    low(best)
    return best


def _trunk(rig, legs, q, pitch):
    """Roll, curl and tip the trunk and rest its lowest point on the floor."""
    kit.reset(rig)
    kit.turn(rig, "Hips", y=q["roll"])
    kit.turn(rig, "Hips", x=pitch)
    _about_body(rig, "Spine", q["roll"], x=q["spine_curl"])
    _about_body(rig, "Chest", q["roll"], x=q["chest_curl"])
    kit.turn(rig, "Hips", shift=(0.0, 0.0, -_lowest(rig, legs, list(TRUNK))))


def _pitch(rig, legs, q):
    """The tip at which chest and rump both lie on the floor (bisection)."""
    low, high = -40.0, 40.0
    for _ in range(14):
        middle = (low + high) / 2
        _trunk(rig, legs, q, middle)
        if _lowest(rig, legs, ["Chest"]) > _lowest(rig, legs, ["Hips"]):
            low = middle                        # the chest is up: tip the nose down
        else:
            high = middle
    return (low + high) / 2


def _folded_leg(rig, legs, q, foot, found):
    """One leg drawn in: the lower (right) one rests on the floor, the upper (left) one just over it."""
    upper, lower, paw = legs.feet[foot]["chain"]
    swing = q[f"leg_{foot}"]
    height = 0.0 if foot.startswith("R") else q["front_height" if foot in FRONT else "hind_height"]

    def droop(angle):
        _about_body(rig, upper, q["roll"], y=angle)
        _about_body(rig, upper, q["roll"], x=swing[0])
        _about_body(rig, lower, q["roll"], x=swing[1])
        _about_body(rig, paw, q["roll"], x=swing[2])

    if foot in found:
        droop(found[foot])
    else:
        found[foot] = _solve(rig, legs, droop, [upper, lower, paw], height, (-35.0, 45.0))


def _roll_head(rig, angle):
    """Turn the head about the line its muzzle points along."""
    pb = rig.pose.bones["Head"]
    ahead = (pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3() @ Vector((0.0, -1.0, 0.0))
    at = Matrix.Translation(pb.head.copy())
    pb.matrix = at @ Matrix.Rotation(math.radians(angle), 4, ahead.normalized()) @ at.inverted() @ pb.matrix
    kit.update()


def _folded_neck(rig, legs, q, found):
    def drop(angle):
        _about_body(rig, "Neck1", q["roll"], x=q["neck_fold"] * 0.6, z=-angle * 0.6)
        _about_body(rig, "Neck2", q["roll"], x=q["neck_fold"] * 0.4, z=-angle * 0.4)
        _about_body(rig, "Head", q["roll"], x=q["head_fold"])
        _about_body(rig, "Head", q["roll"], z=angle * q["head_flat"])
        _roll_head(rig, q["head_roll"])

    if "neck" in found:
        drop(found["neck"])
    else:
        found["neck"] = _solve(rig, legs, drop, ["Head"], 0.0, (0.0, 110.0))


def _curled_tail(rig, legs, q, found):
    _about_body(rig, TAIL[0], q["roll"], x=q["tail_swing"])
    for name in TAIL:                   # curled first: each bone is then laid down with the rest of the curl already on it
        _about_body(rig, name, q["roll"], x=q["tail_curl"])
    for i, name in enumerate(TAIL):
        def droop(angle, bone=name):
            _tilt(rig, bone, -angle)

        if name in found:
            droop(found[name])
        else:
            found[name] = _solve(rig, legs, droop, list(TAIL[i:]), 0.0, (-80.0, 80.0))


def _asleep(rig, legs, q, found):
    """Pose the dog asleep; the angles that rest it on the floor are solved once into `found`."""
    if "pitch" not in found:
        found["pitch"] = _pitch(rig, legs, q)
    _trunk(rig, legs, q, found["pitch"])
    _folded_neck(rig, legs, q, found)
    for foot in gallop.FEET:
        _folded_leg(rig, legs, q, foot, found)
    _curled_tail(rig, legs, q, found)
    x, y, z = q["ear_r"]
    _about_body(rig, "Ear_R", q["roll"], x=x, y=y, z=z)
    for name in clips_wild.EARS:                    # an ear still under the floor is turned up until it lies on it
        _raise_chain(rig, legs, (name,))
    under = -_lowest(rig, legs, None)
    if under > _units(rig, 0.0008):
        kit.turn(rig, "Hips", shift=(0.0, 0.0, under))


def _sleep_state(rig, key):
    at = (rig.name, rig.as_pointer())
    if at not in _SLEEP_STATES:
        q = {**SLEEP_BASE, **SLEEP_BREED.get(key, {})}
        found = {}
        _asleep(rig, gallop.legs_of(rig), q, found)
        _SLEEP_STATES[at] = (q, found)
        kit.reset(rig)
    return _SLEEP_STATES[at]


def _chest_depth(rig):
    """How deep the chest is from back to brisket at rest (armature units)."""
    group = {}
    for child in rig.children:
        chest = child.vertex_groups.get("Chest") if child.type == "MESH" else None
        for v in child.data.vertices if chest else ():
            if max(v.groups, key=lambda g: g.weight).group == chest.index:
                group[v.index] = (rig.matrix_world.inverted() @ child.matrix_world @ v.co).z
    return max(group.values()) - min(group.values())


def _breathe(rig, rise):
    """Raise the ribs by `rise`; the floor-side foreleg and the head stay where they are."""
    kit.turn(rig, "Chest", shift=(0.0, 0.0, rise))
    for name in ("FrontUpper_R", "Neck1"):
        kit.turn(rig, name, shift=(0.0, 0.0, -rise))


def sleep(key, rig, t):
    q, found = _sleep_state(rig, key)
    legs = gallop.legs_of(rig)
    _asleep(rig, legs, q, found)
    _breathe(rig, q["breath"] * _chest_depth(rig) * (0.5 - 0.5 * math.cos(2 * math.pi * BREATHS["Sleep"] * t)))
    flick = _flicks(t, (0.62,))
    if flick:
        _about_body(rig, "Ear_L", q["roll"], x=22.0 * flick)


def _pose_of(rig):
    return {pb.name: (pb.matrix_basis.to_quaternion(), pb.matrix_basis.to_translation()) for pb in rig.pose.bones}


def _put_between(rig, first, second, shares):
    """Every bone part of the way from one pose to another; shares(name) says how far."""
    for pb in rig.pose.bones:
        share = shares(pb.name)
        (qa, la), (qb, lb) = first[pb.name], second[pb.name]
        pb.rotation_quaternion = qa.slerp(qb, share)
        pb.location = la.lerp(lb, share)
    kit.update()


def _chest_down(rig, key, t):
    """Stand, sit, then chest down, the front paws walking forward one after the other."""
    found = states(rig, key)
    idle = kit.clip_pose(rig, "Idle", 0.0)
    kit.reset(rig)
    seated, lie = found["down"], found["lie"]
    short = mix(seated, lie, 0.8)
    short["elbows_out"] *= 0.25                      # further out, the tops of the forelegs stand out over the shoulders
    s = mix(_blank(), seated, _phase(t, 0.03, 0.30))
    s = mix(s, short, _phase(t, 0.30, 0.52))
    for foot, start in (("LF", 0.30), ("RF", 0.40)):
        s[f"{foot}_lift"] = 0.06 * math.sin(math.pi * _phase(t, start, start + 0.14)) ** 2
    build(rig, s)
    _lift_clear(rig, gallop.legs_of(rig), s)
    clips_wild.blend(rig, idle, 1.0 - _phase(t, 0.0, 0.10))
    if 0.0 < t < 0.10:
        _lift_paws(rig, gallop.legs_of(rig))


def _raise_chain(rig, legs, bones):
    """Turn a limb or the tail up about its first joint until its skin is off the floor."""
    for _ in range(45):
        if _lowest(rig, legs, list(bones)) > -_units(rig, 0.0008):
            return
        _tilt(rig, bones[0], 2.0, bones[-1])


def _rest_rolling(rig, legs):
    """Mid-roll the trunk stays on the floor, and whatever would go under it is turned up rather than lifting the dog."""
    kit.turn(rig, "Hips", shift=(0.0, 0.0, -_lowest(rig, legs, list(TRUNK))))
    for foot in gallop.FEET:
        _raise_chain(rig, legs, legs.feet[foot]["chain"])
    _raise_chain(rig, legs, TAIL)
    _raise_chain(rig, legs, ("Neck1", "Neck2", "Head"))
    for _ in range(3):
        under = -_lowest(rig, legs, None)
        if under < _units(rig, 0.0008):
            return
        kit.turn(rig, "Hips", shift=(0.0, 0.0, under + _units(rig, 0.0008)))


def _share(legs, q, t, name):
    """How far the named bone is through the roll at t: the trunk first, each leg at its own time, the head last."""
    if name.startswith(("Neck", "Head", "Ear")):
        return _phase(t, q["start_neck"], q["start_neck"] + 0.30)
    if name.startswith("Tail"):
        return _phase(t, q["start_tail"], q["start_tail"] + 0.35)
    foot = next((foot for foot in gallop.FEET if name in legs.feet[foot]["chain"]), None)
    return _phase(t, q[f"start_{foot}"], q[f"start_{foot}"] + 0.30) if foot else _phase(t, 0.52, 0.84)


def _round_the_legs(rig, q, t):
    """Neck, head and tail make way for the legs as they swing over."""
    swell = clips_wild.pulse(t, 0.68, 0.22)
    if swell:
        roll = q["roll"] * _phase(t, 0.52, 0.84)
        _about_body(rig, "Neck1", roll, x=q["via_neck"] * swell)
        _about_body(rig, "Head", roll, x=q["via_head"] * swell)
        _tilt(rig, "Tail1", q["via_tail"] * swell, "Tail3")
        _about_body(rig, "Tail1", roll, x=q["via_wag"] * swell)


def lie_down(key, rig, t):
    """Idle, sit, chest down, then the roll onto the side, the head last."""
    q, found = _sleep_state(rig, key)
    legs = gallop.legs_of(rig)
    if t >= 1.0:
        _asleep(rig, legs, q, found)          # exactly Sleep's first pose
        return
    _chest_down(rig, key, min(t, 0.52))
    if t <= 0.50:
        return
    upright = _pose_of(rig)
    _asleep(rig, legs, q, found)
    lying = _pose_of(rig)

    _put_between(rig, upright, lying, functools.partial(_share, legs, q, t))
    swell = clips_wild.pulse(t, 0.68, 0.20)
    for foot in gallop.FEET:
        swing, down = q[f"via_{foot}"]
        _about_body(rig, legs.feet[foot]["chain"][0], q["roll"] * _phase(t, 0.52, 0.84), x=swing * swell, y=down * swell)
    _round_the_legs(rig, q, t)
    _rest_rolling(rig, legs)


def _table(key):
    # LieDown is keyed at every frame the GLB holds (60 a second): between two 30 a second keys a stepping paw dips into the floor
    return {
        "Sit": (functools.partial(sit, key), SECONDS["Sit"], 30, True),
        "LieDown": (functools.partial(lie_down, key), SECONDS["LieDown"], 60, False),
        "Sleep": (functools.partial(sleep, key), SECONDS["Sleep"], 30, True),
    }


def add(key, rig):
    """Key a dog's resting clips (an animal that is no dog is left as it was)."""
    if key.startswith("dog_"):
        clips_wild.add(key, rig, {key: _table(key)})
