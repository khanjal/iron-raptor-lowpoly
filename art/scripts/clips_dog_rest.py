"""The dogs' resting clips (tools/build_site_assets.py adds them after their gaits): Sit (a loop), LieDown (once, from Idle to the sleeping pose) and
Sleep (a loop), for every dog on the quadruped rig.

One set of poses serves all breeds, measured from each rig: its leg lengths, rest places and the skin's lowest points. A pose is a small table of
numbers (a "state": where the hips are, how the trunk is tipped, where each paw is, how the neck, head and tail are turned); states are mixed to move
between them and posed by build(). The body is set down on its lowest point, then the legs are solved: the front paws decide how high the shoulders are
(the forelegs stay straight, having no elbow bone), and the hind toes stay at their rest place while the dog goes down.

Lengths are shares of the leg, angles degrees (positive pitch lowers the front), times shares of the clip. BREED holds the few numbers a breed changes.
"""

import functools
import math

from mathutils import Matrix, Vector

import clip_gallop as gallop
import clip_kit as kit
import clips_wild

FRONT = ("LF", "RF")
HIND = ("LH", "RH")
TRUNK = ("Hips", "Spine", "Chest")
TAIL = clips_wild.TAIL
SIDE = {"LF": 1.0, "RF": -1.0, "LH": 1.0, "RH": -1.0}
SECONDS = {"Sit": 5.0, "LieDown": 2.2, "Sleep": 5.0}
BREATHS = {"Sit": 3, "Sleep": 2}
STRAIGHT = 0.998                       # of the front leg's length: how far the shoulder stands from a planted paw
BASE = {
    # sitting: `sit_pitch` tips the nose up, `sit_spine` and `sit_chest` add to it
    "sit_pitch": 40.0, "sit_spine": 5.0, "sit_chest": 4.0, "sit_forward": 0.0, "sit_toe": -0.20, "sit_knee_out": 0.1, "sit_hind_out": 0.09,
    "sit_neck": 0.55, "sit_long": 1.0,          # how much of the trunk's tip the neck takes back; `long` stretches the neck
    # lying: the shoulders end `lie_shoulder` under where the trunk alone would put them; the hips move `lie_back` behind their rest place
    "lie_back": 0.20, "lie_shoulder": 0.17, "lie_front_out": 0.20, "lie_elbows_out": 0.11, "lie_long": 1.06,
    "lie_hind_out": 0.09, "lie_knee_out": 0.25, "lie_head": 6.0,
    "paw_follow": 0.55, "hind_turn": -4.0, "sit_knee_up": 0.1,
    "lie_spine": 0.0, "lie_chest": 0.0,  # the spine and chest bent down (degrees) to lower a deep-chested dog's brisket
    "step_ears": 0.0,                   # how far long ears are turned out while the forelegs step
}
BREED = {
    "dog_beagle": {"step_ears": 40.0, "lie_front_out": 0.27, "lie_elbows_out": 0.15},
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
    for name, side in zip(clips_wild.EARS, (-1.0, 1.0)):                    # the tips turned out sideways by `ear_out`
        kit.turn(rig, name, y=side * s["ear_out"])
    _clear_ears(rig, legs)


# ===== making the states ==========================================================================================

def _blank():
    s = dict.fromkeys(("pitch", "spine", "chest", "back", "up", "breath", "front_out", "straight", "toe_y", "hind_out", "hind_turn", "knee_out",
                       "neck", "head", "look", "ear_l", "ear_r", "elbows_out", "rump", "ear_out", "knee_up", "paw_follow"), 0.0)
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


def _sleep(rig, legs, p, lie):
    """Lying with the head sunk until the chin rests on the floor (bisection of the neck)."""
    s = dict(lie, head=p["lie_head"], ear_l=-34.0, ear_r=-34.0)
    low, high = 0.0, 170.0
    for _ in range(14):
        s["neck"] = (low + high) / 2
        kit.reset(rig)
        build(rig, s)
        if _lowest(rig, legs, ["Head"]) > 0.0005:
            low = s["neck"]
        else:
            high = s["neck"]
    s["neck"] = low
    kit.reset(rig)
    return s


def states(rig, key):
    """{name: state} of one rig: sit (the loop), down (hind end on the floor, front paws still planted), lie and sleep."""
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
    _STATES[at] = {"sit": sit_state, "down": down, "lie": lie, "sleep": _sleep(rig, legs, p, lie)}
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


def sleep(key, rig, t):
    base = states(rig, key)["sleep"]
    kit.reset(rig)
    legs = gallop.legs_of(rig)
    breath = 0.5 - 0.5 * math.cos(2 * math.pi * BREATHS["Sleep"] * t)
    s = dict(base, breath=0.012 * legs.length * breath, ear_r=base["ear_r"] + 18.0 * _flicks(t, (0.62,)))
    build(rig, s)
    _lift_clear(rig, legs, s)


def _phase(t, start, end):
    return gallop.smooth((t - start) / (end - start))


def lie_down(key, rig, t):
    found = states(rig, key)
    idle = kit.clip_pose(rig, "Idle", 0.0)
    kit.reset(rig)
    seated, lie, asleep = found["down"], found["lie"], found["sleep"]
    s = mix(_blank(), seated, _phase(t, 0.04, 0.42))
    s = mix(s, lie, _phase(t, 0.42, 0.76))
    for foot, start in (("LF", 0.36), ("RF", 0.56)):                        # the front paws walk out one after the other, lifted
        step = _phase(t, start, start + 0.20)
        s[f"{foot}_y"] = seated[f"{foot}_y"] + (lie[f"{foot}_y"] - seated[f"{foot}_y"]) * step
        s[f"{foot}_lift"] = 0.07 * math.sin(math.pi * step) ** 2
    sink = _phase(t, 0.74, 0.98)                                            # the head stays up while the body goes down, then sinks
    for name in ("neck", "head", "ear_l", "ear_r", "long"):
        s[name] = s[name] + (asleep[name] - s[name]) * sink
    s["neck"] -= 16.0 * clips_wild.pulse(t, 0.64, 0.24)                     # and is held clear of the paws as they step
    s["ear_out"] = _numbers(key)["step_ears"] * clips_wild.pulse(t, 0.64, 0.24)       # long ears swing clear of the stepping forelegs
    build(rig, s)
    _lift_clear(rig, gallop.legs_of(rig), s)
    clips_wild.blend(rig, idle, 1.0 - _phase(t, 0.0, 0.14))


def _lift_clear(rig, legs, s):
    """Between two poses that rest on the floor a part can be a little under it: raise the hips by that much and solve again."""
    for _ in range(6):
        under = -_lowest(rig, legs, None)
        if under < _units(rig, 0.0008):
            return
        s["up"] += (under + _units(rig, 0.001)) / legs.length
        kit.reset(rig)
        build(rig, s)


def _table(key):
    return {
        "Sit": (functools.partial(sit, key), SECONDS["Sit"], 30, True),
        "LieDown": (functools.partial(lie_down, key), SECONDS["LieDown"], 30, False),
        "Sleep": (functools.partial(sleep, key), SECONDS["Sleep"], 30, True),
    }


def add(key, rig):
    """Key a dog's resting clips (an animal that is no dog is left as it was)."""
    if key.startswith("dog_"):
        clips_wild.add(key, rig, {key: _table(key)})
