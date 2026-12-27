"""The farm animals' resting clips (tools/build_site_assets.py adds them after their own clips): LieDown (once, from the standing Idle pose to
the sleeping one), Sleep (a loop, on the breastbone, slightly on one hip) and GetUp (once, back to Idle), for the cow, horse, goat, sheep and pig.

Each species is a row of SPECIES: the order it goes down and gets up in (the times in DOWN and UP), how it lies, and how long each clip lasts.
The lying pose is measured from the rig: the trunk is dropped (and tipped) until the breast and the belly are on the floor, the legs are folded
to the floor, and the neck is bent until the muzzle rests on it. A moving pose is a table of numbers (a "state") mixed between keys and posed by
build(). Legs are worked as two angles each, seen from the side (the upper bone and the lower, from straight down, positive forward), so that
a planted leg and a folded one can be mixed, and a knee or hock is kept on top of the floor.

The cattle and the pig go down front first; the cow, goat and sheep get up hind end first, the horse and the pig front first (the pig sits on
its haunches on the way). Lengths are metres, angles degrees (positive pitch lowers the front), times shares of the clip.
"""

import functools
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import clip_gallop as gallop
import clip_kit as kit
import clips_farm_hip as hip
import clips_dog_rest as dog
import clips_wild

FRONT = ("LF", "RF")
HIND = ("LH", "RH")
FEET = gallop.FEET
TRUNK = ("Hips", "Spine", "Chest")
TAIL = clips_wild.TAIL
RATE = 60
BREATHS = 2
SPECIES = {
    # fold: per leg (dx of the middle joint from the leg's top, m; dx of the hoof from the middle joint, m; the lower bone's angle from straight
    # down, positive forward). The upper bone's angle is whatever puts the middle joint on the floor.
    "cow": {"step": 1.0, "seconds": (3.6, 7.0, 4.3), "hind": {"LH": (35.0, 0.85, 0.95), "RH": (58.0, 0.95, 1.05)}, "udder_forward": 0.066, "udder_out": -0.012, "level": 0.065, "order": "cattle", "roll": 15.5, "back": 0.0, "knee": 0.075, "hock": 0.019,
            "fold": {"LF": (0.0, 0.02, -97.0), "RF": (0.01, -0.02, -97.0), "LH": (-0.07, -0.08, 94.0), "RH": (-0.17, -0.05, 96.0)},
            "gaze": -52.0, "split": 0.55, "yaw": -23.0, "udder": True, "breath": 0.016},
    "horse": {"step": 1.1, "seconds": (3.4, 7.0, 4.6), "hind": {"LH": (35.0, 0.85, 0.95), "RH": (35.0, 0.95, 1.05)}, "order": "horse", "roll": 14.0, "back": 0.0, "knee": 0.06, "hock": 0.075,
              "fold": {"LF": (0.0, 0.01, -97.0), "RF": (0.01, -0.01, -97.0), "LH": (-0.07, -0.08, 94.0), "RH": (-0.17, -0.05, 96.0)},
              "gaze": -48.0, "split": 0.55, "yaw": -8.0, "udder": False, "breath": 0.014},
    "goat": {"step": 0.45, "seconds": (3.2, 7.0, 4.3), "hind": {"LH": (40.0, 0.85, 0.95), "RH": (40.0, 0.95, 1.05)}, "order": "cattle", "roll": 14.0, "back": 0.0, "knee": 0.04, "hock": 0.045,
             "fold": {"LF": (0.0, 0.02, -97.0), "RF": (0.005, -0.02, -97.0), "LH": (-0.035, -0.045, 94.0), "RH": (-0.09, -0.028, 96.0)},
             "gaze": -30.0, "split": 0.55, "yaw": -14.0, "udder": False, "breath": 0.016},
    "sheep": {"swing": 0.0, "tail_held": 0.2, "tail_up": 50.0, "step": 0.4, "seconds": (3.2, 7.0, 3.8), "hind": {"LH": (40.0, 0.42, 0.5), "RH": (40.0, 0.48, 0.55)}, "order": "cattle", "roll": 12.0, "back": 0.0, "knee": 0.045, "hock": 0.045, "settle": 0.002,
              "fold": {"LF": (0.0, 0.052, -97.0), "RF": (0.005, -0.068, -97.0), "LH": (-0.035, -0.045, 94.0), "RH": (-0.09, -0.028, 96.0)},
              "gaze": -45.0, "split": 0.55, "yaw": -14.0, "udder": False, "breath": 0.016},
    "pig": {"level": 0.058, "step": 0.4, "seconds": (2.6, 7.0, 3.0), "hind": {"LH": (40.0, 0.75, 0.85), "RH": (40.0, 0.75, 0.85)}, "order": "pig", "roll": 12.0, "back": 0.0, "knee": 0.055, "hock": 0.035,
            "fold": {"LF": (0.0, 0.02, -97.0), "RF": (0.005, -0.02, -97.0), "LH": (-0.05, -0.05, 94.0), "RH": (-0.11, -0.03, 96.0)},
            "gaze": -25.0, "yaw": -12.0, "udder": False, "breath": 0.016},
}
_STATES = {}
_MEASURES = {}


# ===== the rig's measures =========================================================================================

def _units(rig, metres):
    return metres / rig.matrix_world.to_scale().z


def _lowest(rig, legs, bones=None):
    return _units(rig, legs.skin.lowest(bones))


class Measures:
    """What a rig's pose needs: the trunk's vertices (front and back halves, for resting them on the floor) and the legs' lengths."""

    def __init__(self, rig, legs):
        kit.reset(rig)
        skin = legs.skin
        names = skin.names
        lead = [names[i] for i in skin.dominant]
        co = skin.co[:, :3]
        belly = min(co[i][2] for i, bone in enumerate(lead) if bone == "Spine")
        trunk = [bone in TRUNK or "Upper_" in bone for bone in lead]
        top = rig.data.bones
        self.shoulder = (top["FrontUpper_L"].head_local + top["FrontUpper_R"].head_local) / 2
        self.hip = (top["HindUpper_L"].head_local + top["HindUpper_R"].head_local) / 2
        middle = (self.shoulder.y + self.hip.y) / 2
        import numpy as np
        self.front = np.array([t and co[i][1] < middle for i, t in enumerate(trunk)]) & skin.plain
        self.back = np.array([t and co[i][1] >= middle for i, t in enumerate(trunk)]) & skin.plain
        self.length = abs(self.shoulder.y - self.hip.y)
        self.udder_low = min((co[i][2] for i, bone in enumerate(lead) if bone == "Udder"), default=None)
        self.belly = belly
        self.half = max(abs(co[i][0]) for i, bone in enumerate(lead) if bone in ("Hips", "Spine"))
        self.legs = {}
        for foot in FEET:
            upper, lower, paw = legs.feet[foot]["chain"]
            heads = [top[n].head_local.copy() for n in (upper, lower, paw)]
            self.legs[foot] = {"chain": (upper, lower, paw), "L1": (heads[1] - heads[0]).length, "L2": (heads[2] - heads[1]).length,
                               "ankle": heads[2], "rest": heads}

    def lows(self, skin):
        z = skin.world()[:, 2]
        return float(z[self.front].min()), float(z[self.back].min())


def measures(rig):
    key = (rig.name, rig.as_pointer())
    if key not in _MEASURES:
        _MEASURES[key] = Measures(rig, gallop.legs_of(rig))
    return _MEASURES[key]


# ===== the stifle =================================================================================================
# The rigs these five are built with have two bones from hip to hoof behind the hip (HindUpper to the hock, HindLower to the hoof). A leg cannot fold
# under the belly like that, so a third is added here: HindShin_L/R, from the stifle to the hock, between the two. It is added after the other clips are
# keyed and they do not key it, so they pose every vertex as before.

SHIN = "HindShin_{}"
INFLUENCES = 4                          # the bones a point can follow in a GLB
STIFLE = 0.14                  # how far forward of the hip-to-hock line the stifle stands, as a share of that line
SPLIT = (0.3, 0.35)            # along hip to hock, where the thigh's weights start going to the shin, and over how much of it


def _split(rig):
    """Cut each HindUpper in two at the stifle: the bone and, by position along the leg, its weights."""
    if SHIN.format("L") in rig.data.bones:
        return
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bones, ends = rig.data.edit_bones, {}
    for side in "LR":
        hip, hock = bones[f"HindUpper_{side}"].head.copy(), bones[f"HindLower_{side}"].head.copy()
        shin = bones.new(SHIN.format(side))
        shin.head, shin.tail, shin.roll = hip.lerp(hock, 0.5) + Vector((0.0, -STIFLE * (hock - hip).length, 0.0)), hock, 0.0
        shin.parent = bones[f"HindUpper_{side}"]
        bones[f"HindLower_{side}"].parent = shin
        ends[side] = (hip, hock)
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in rig.children_recursive:
        if obj.type == "MESH":
            for side, (hip, hock) in ends.items():
                _share_weights(obj, rig.matrix_world.inverted() @ obj.matrix_world, side, hip, hock - hip)
    gallop._MEASURED.pop((rig.name, rig.as_pointer()), None)          # measured before the bone was there


def _share_weights(obj, to_rig, side, hip, axis):
    upper = obj.vertex_groups.get(f"HindUpper_{side}")
    if upper is None:
        return
    shin = obj.vertex_groups.new(name=SHIN.format(side))
    for v in obj.data.vertices:
        weight = next((g.weight for g in v.groups if g.group == upper.index), 0.0)
        if weight <= 0.0:
            continue
        along = (to_rig @ v.co - hip).dot(axis) / axis.length_squared
        share = min(1.0, max(0.0, (along - SPLIT[0]) / SPLIT[1]))
        if sum(g.weight > 0.0 for g in v.groups) >= INFLUENCES:
            share = round(share)            # no room for one more bone: the export would drop another, and every clip would move the point
        upper.add([v.index], weight * (1.0 - share), "REPLACE")
        shin.add([v.index], weight * share, "REPLACE")


def _joint(top, end, l1, l2, pole):
    """The middle joint of two bones of lengths l1 and l2 from `top` towards `end`, bent towards `pole`."""
    line = end - top
    d = min(max(line.length, abs(l1 - l2) * 1.001), (l1 + l2) * 0.9999)
    line.normalize()
    along = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    out = pole - line * pole.dot(line)
    return top + line * along + out.normalized() * math.sqrt(max(0.0, l1 * l1 - along * along))


def _aim(rig, name, child, target):
    """Turn a bone, the shortest way, so that the head of `child` lies towards `target`."""
    kit.update()
    bone = rig.pose.bones[name]
    head = bone.head.copy()
    turn = (rig.pose.bones[child].head - head).rotation_difference(target - head).to_matrix().to_4x4()
    bone.matrix = Matrix.Translation(head) @ turn @ Matrix.Translation(-head) @ bone.matrix
    kit.update()


def _hind_folded(rig, m, sp, s, foot, top, planted, reach, a, c):
    """The hip-to-hock length, the hock and the hoof joint of a hind leg `w` of the way to lying: the thigh forward along the flank, the hock under it
    and the cannon on the floor ahead of the hock."""
    info, w = m.legs[foot], s[f"{foot}_w"]
    l1, l2 = info["L1"], info["L2"]
    forward, out_hock, out_hoof = sp["hind"][foot]
    sign = 1.0 if info["rest"][0].x > 0 else -1.0
    radius = _units(rig, sp["hock"] + s[f"{foot}_rise"])
    drop = top.z - radius
    # the hock on the floor `forward` degrees ahead of the hip: the leg shortens, stifle and hock bending together, until it does
    folded = min(l1, max(0.42 * l1, drop / math.cos(math.radians(forward))))
    down = math.degrees(math.acos(max(-1.0, min(1.0, drop / folded))))
    length = reach + (folded - reach) * w
    a += (down - a) * w
    floor = min(radius, planted.z + (radius - planted.z) * w)
    # a hock that would be under the floor comes up by the leg shortening; turning it instead could jump from behind the hip to ahead of it
    length = max(0.42 * l1, min(length, (top.z - floor) / max(0.05, math.cos(math.radians(a)))))
    off = info["rest"][1].x - info["rest"][0].x
    dx = off * (1 - w) + (sign * max(abs(top.x), m.half * out_hock) - top.x) * w
    hock = top + _direction(a, math.sqrt(max(1e-9, length * length - dx * dx)))
    hock.x = top.x + dx
    short = math.sqrt(max(1e-9, l2 * l2 - ((info["rest"][2].x - info["rest"][1].x) * (1 - w)) ** 2))
    c += (sp["fold"][foot][2] - c) * w
    limit = max(-1.0, min(1.0, (hock.z - floor) / short))
    if math.cos(math.radians(c)) > limit:
        c = math.degrees(math.acos(limit))
    ankle = hock + _direction(max(c, a), short)
    ankle.x = planted.x + (sign * max(abs(top.x), m.half * out_hoof) - planted.x) * w
    return length, hock, planted + (ankle - planted) * min(1.0, w * 3.0), max(c, a)


def _hind_leg(rig, m, sp, s, foot):
    """One hind leg, hip, stifle, hock and hoof. Returns how far (m) the hoof missed where it was to go."""
    info, w, step = m.legs[foot], s[f"{foot}_w"], sp["step"]
    upper, lower, paw = info["chain"]
    shin = SHIN.format(upper[-1])
    kit.update()
    top = rig.pose.bones[upper].head.copy()
    l1, l2 = info["L1"], info["L2"]
    planted = info["ankle"] + Vector((0.0, _units(rig, s[f"{foot}_y"] * step), _units(rig, s[f"{foot}_up"] * step)))
    # a hip brought down towards its planted hoof shortens the leg a little at the stifle too, not at the hock alone
    reach = l1 * min(1.0, max(0.8, (planted - top).length / (info["ankle"] - info["rest"][0]).length))
    a, c = _planted_angles(dict(info, L1=reach), top, planted, True)
    if w > 0.0:
        length, hock, ankle, c = _hind_folded(rig, m, sp, s, foot, top, planted, reach, a, c)
    else:
        off = info["rest"][1].x - info["rest"][0].x
        length, ankle = reach, planted.copy()
        hock = top + _direction(a, math.sqrt(max(1e-9, reach * reach - off * off)))
        hock.x = top.x + off
    ankle.z += _units(rig, s[f"{foot}_lift"] * step - s[f"{foot}_drop"] * w)
    length = min(l1, max(length, (ankle - top).length - l2 * 0.999))
    sign = 1.0 if info["rest"][0].x > 0 else -1.0
    # the hock stays behind (below) the line from hip to hoof and the stifle ahead of (above) the line from hip to hock, however those lines point
    line = (ankle - top).normalized()
    hock = _joint(top, ankle, length, l2, Vector(((hock.x - top.x) / l1, -line.z, line.y)))
    line = (hock - top).normalized()
    rest = [rig.data.bones[n].head_local for n in (upper, shin, lower)]
    thigh, gaskin = (rest[1] - rest[0]).length, (rest[2] - rest[1]).length
    radius = _units(rig, sp["hock"])
    ahead, out = Vector((0.0, line.z, -line.y)).normalized(), Vector((sign, 0.0, 1.0))
    stifle = _joint(top, hock, thigh, gaskin, ahead + Vector((sign * 0.35 * w, 0.0, 0.0)))
    if stifle.z < radius:                                          # a stifle that would be under the floor turns up and out, just far enough
        low, high = 0.0, 4.0
        for _ in range(12):
            middle = (low + high) / 2
            under = _joint(top, hock, thigh, gaskin, ahead + out * middle).z < radius
            low, high = (middle, high) if under else (low, middle)
        stifle = _joint(top, hock, thigh, gaskin, ahead + out * high)
    _aim(rig, upper, shin, stifle)
    _aim(rig, shin, lower, hock)
    _aim(rig, lower, paw, ankle)
    turned = -c * w * s[f"{foot}_toe"] + s[f"{foot}_curl"]
    rotation = Matrix.Rotation(math.radians(turned), 3, "X") @ rig.data.bones[paw].matrix_local.to_3x3()
    hoof = rig.pose.bones[paw]
    hoof.matrix = Matrix.Translation(hoof.head.copy()) @ rotation.to_4x4()
    kit.update()
    return (hoof.head - ankle).length * rig.matrix_world.to_scale().z


# ===== posing a state =============================================================================================

def _body(rig, m, s):
    """The trunk: the shoulders `fd` and the hips `hd` lower than standing (the trunk is tipped by the difference), moved `back` and rolled
    onto the left hip by `roll` degrees."""
    pitch = math.degrees(math.atan2(s["fd"] - s["hd"], m.length))
    clips_wild.hips_about(rig, m.hip, pitch, (0.0, _units(rig, s["back"]), -_units(rig, s["hd"])))
    if s["roll"]:
        kit.turn(rig, "Hips", y=s["roll"])
    if s["flex"]:
        kit.turn(rig, "Chest", x=s["flex"])
    return pitch


def _from_down(vector):
    """The angle of a direction from straight down, positive forward (-Y), seen from the side."""
    return math.degrees(math.atan2(-vector.y, -vector.z))


def _direction(angle, length):
    """A side-plane step of `length` at `angle` from straight down, positive forward."""
    a = math.radians(angle)
    return Vector((0.0, -math.sin(a) * length, -math.cos(a) * length))


def _planted_angles(info, top, ankle, hind):
    """The upper and lower angles of a leg from `top` to `ankle`, the knee bent forward and the hock back."""
    l1, l2 = info["L1"], info["L2"]
    reach = ankle - top
    d = min(max(math.hypot(reach.y, reach.z), abs(l1 - l2) * 1.001), (l1 + l2) * 0.999)
    line = _from_down(reach)
    bend = math.degrees(math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))))
    a = line - bend if hind else line + bend
    middle = top + _direction(a, l1)
    return a, _from_down(ankle - middle)


def _folded(rig, info, sp, s, foot, top, planted, a, c):
    """The two angles, the middle joint and the hoof joint of a leg `w` of the way from planted to folded, the joints held on top of the floor."""
    hind, w, l1, l2 = foot in HIND, s[f"{foot}_w"], info["L1"], info["L2"]
    dx_fold, dxf_fold, c_fold = sp["fold"][foot]
    radius = _units(rig, sp["hock" if hind else "knee"] + s[f"{foot}_rise"])
    dx = (info["rest"][1].x - info["rest"][0].x) * (1 - w) + _units(rig, dx_fold) * w
    dxf = (info["rest"][2].x - info["rest"][1].x) * (1 - w) + _units(rig, dxf_fold) * w
    short1, short2 = math.sqrt(max(1e-9, l1 * l1 - dx * dx)), math.sqrt(max(1e-9, l2 * l2 - dxf * dxf))
    # the knee or hock on the floor, wherever the shoulder or hip is: the knee as far forward as it must be, the hock as far back
    on_floor = math.degrees(math.acos(max(-1.0, min(1.0, (top.z - radius) / short1))))
    a, c = a + (on_floor * (-1.0 if hind else 1.0) - a) * w, c + (c_fold - c) * w
    least = max(-1.0, min(1.0, (top.z - radius) / short1))
    if math.cos(math.radians(a)) > least:
        a = math.degrees(math.acos(least)) * (-1.0 if hind else 1.0)
    middle = top + _direction(a, short1)
    middle.x = top.x + dx
    floor = min(radius, planted.z + (radius - planted.z) * w)
    limit = max(-1.0, min(1.0, (middle.z - floor) / short2))
    if math.cos(math.radians(c)) > limit:
        c = math.degrees(math.acos(limit)) * (1.0 if hind else -1.0)
    c = max(c, a) if hind else min(c, a)                        # a knee bends forward, a hock back, whatever was held off the floor
    ankle = middle + _direction(c, short2)
    beside = top.x + _units(rig, dx_fold + dxf_fold)               # to the side only as far as it is folded: a hoof coming to stand arrives where it stands
    ankle.x = planted.x + (beside - planted.x) * w
    ankle = planted + (ankle - planted) * min(1.0, w * 3.0)     # nearly unfolded, the hoof is where a standing one goes: no jump at w = 0
    return a, c, middle, ankle


def _leg(rig, legs, m, sp, s, foot):
    """One leg: planted at its rest place (moved by the state's offsets), folded to the floor, or between the two by `w`."""
    if foot in HIND:
        return _hind_leg(rig, m, sp, s, foot)
    info, hind = m.legs[foot], False
    upper, lower, paw = info["chain"]
    kit.update()
    top = rig.pose.bones[upper].head.copy()
    w, l1 = s[f"{foot}_w"], info["L1"]
    step = sp["step"]                                                                        # the keys are written for a cow's legs
    planted = info["ankle"] + Vector((0.0, _units(rig, s[f"{foot}_y"] * step), _units(rig, s[f"{foot}_up"] * step)))
    a, c = _planted_angles(info, top, planted, hind)
    if w > 0.0:
        a, c, middle, ankle = _folded(rig, info, sp, s, foot, top, planted, a, c)
    else:                                                                   # a planted hoof goes exactly where it stands
        middle, ankle = top + _direction(a, math.sqrt(max(1e-9, l1 * l1 - (info["rest"][1].x - info["rest"][0].x) ** 2))), planted.copy()
        middle.x = info["rest"][1].x + top.x - info["rest"][0].x
    ankle.z += _units(rig, s[f"{foot}_lift"] * step - s[f"{foot}_drop"] * w)
    # where the joint is meant to be, leaning a little to the side a knee or hock always takes: a leg that is nearly straight must not pick a side
    line = (ankle - top).normalized()
    out = middle - top
    side = Vector((0.0, line.z, -line.y)).normalized() * (-1.0 if hind else 1.0)
    out = (out - line * out.dot(line)) * w                    # a standing or stepping leg has no say: only a folded one
    out -= side * min(0.0, out.dot(side))
    pole = side * (0.2 * l1) + out
    parent = rig.pose.bones[upper].parent                       # plant() reads the pole as at rest, turned with the hips or chest
    carried = parent.matrix.to_3x3().normalized() @ parent.bone.matrix_local.to_3x3().normalized().inverted()
    pole = carried.inverted() @ pole
    turned = -c * w * s[f"{foot}_toe"] + s[f"{foot}_curl"]
    rotation = Matrix.Rotation(math.radians(turned), 3, "X") @ rig.data.bones[paw].matrix_local.to_3x3()
    return kit.plant(rig, upper, lower, paw, ankle, foot_rotation=rotation, pole=pole)


def _neck(rig, s, pitch):
    """The neck bent down by `neck` degrees and turned `yaw`, the head left at `gaze` degrees from the level whatever the trunk does."""
    kit.turn(rig, "Neck1", x=s["neck"] * s["split"], z=s["yaw"])
    kit.turn(rig, "Neck2", x=s["neck"] * (1.0 - s["split"]), z=s["yaw"] * 0.5)
    bone = rig.data.bones["Head"]
    along = bone.tail_local - bone.head_local
    rest = math.degrees(math.atan2(along.z, -along.y))
    level = rest - s["gaze"] - pitch - s["flex"] - s["neck"]
    kit.turn(rig, "Head", x=level * s["level"])


def _tail(rig, s):
    kit.turn(rig, "Tail1", z=s["swing"])
    for i, name in enumerate(TAIL):
        dog._tilt(rig, name, -s[f"tail{i}"])


def _ears(rig, s):
    clips_wild.ears(rig, (s["ear"], 0.0), (s["ear"], 0.0))


def _udder(rig, sp, s):
    """The udder pushed up into the belly as far as the floor asks; lying, it goes forward and out to the side that is up, beside the thigh, on the floor."""
    if "Udder" not in rig.data.bones:
        return
    lying_down = min(s["LH_w"], s["RH_w"])
    if lying_down > 0.0:
        kit.turn(rig, "Udder", shift=(-_units(rig, sp["udder_out"]) * lying_down, -_units(rig, sp["udder_forward"]) * lying_down, 0.0))
    low = _lowest(rig, gallop.legs_of(rig), ["Udder"])
    kit.turn(rig, "Udder", shift=(0.0, 0.0, -low * (1.0 if low < 0.0 else lying_down)))


def _lids(rig, shut):
    """Shut both eyelids `shut` of the way, as the farm animals' lids run ("ahead": the slide goes a little ahead of the turn)."""
    if "eyelid_turn" not in rig:
        return
    share = min(1.0, max(0.0, shut))
    for name in ("eyelid_l", "eyelid_r"):
        turn = Matrix.Rotation(math.radians(rig["eyelid_turn"] * share), 4, "X")
        slide = rig["eyelid_shift"] * share * share * (3.0 - 2.0 * share)      # the manifest's slide: these lids' bones are longer than it
        rig.pose.bones[name].matrix_basis = Matrix.Translation((0.0, slide, 0.0)) @ turn


def build(rig, sp, s):
    """Pose the (reset) rig as the state s."""
    legs, m = gallop.legs_of(rig), measures(rig)
    pitch = _body(rig, m, s)
    missed = {foot: _leg(rig, legs, m, sp, s, foot) for foot in FEET}
    _neck(rig, s, pitch)
    _tail(rig, s)
    _ears(rig, s)
    _udder(rig, sp, s)
    _lids(rig, s["lids"])
    kit.update()
    return missed


# ===== the standing and lying states ==============================================================================

def _blank():
    s = dict.fromkeys(("fd", "hd", "back", "roll", "flex", "neck", "yaw", "gaze", "level", "swing", "tail0", "tail1", "tail2", "ear", "lids",
                       "breath"), 0.0)
    s["split"] = 0.7
    for foot in FEET:
        s.update({f"{foot}_w": 0.0, f"{foot}_y": 0.0, f"{foot}_up": 0.0, f"{foot}_lift": 0.0, f"{foot}_curl": 0.0, f"{foot}_toe": 1.0, f"{foot}_rise": 0.0, f"{foot}_drop": 0.0})
    return s


LEVEL = 0.03                    # metres the hips may lie lower than the shoulders


def _rest_trunk(rig, sp, m, s):
    """Lower the shoulders and the hips until the front half and the back half of the trunk are on the floor."""
    legs = gallop.legs_of(rig)
    for _ in range(40):
        kit.reset(rig)
        build(rig, sp, s)
        front, back = m.lows(legs.skin)
        if max(abs(front), abs(back)) < 0.0005:
            break
        s["fd"] += front * 0.6
        # the thighs no longer lie out behind to prop the hips up: the hips come no lower than level with the shoulders, the back does not sag
        s["hd"] = min(s["hd"] + back * 0.6, s["fd"] + sp.get("level", LEVEL))
    s["fd"] += sp.get("settle", 0.0)                        # the wool's edges between the measured points
    kit.reset(rig)


def _rest_head(rig, sp, s, floor=0.004):
    """The neck bent until the muzzle is `floor` metres over the floor (bisection), or as far as it goes."""
    legs = gallop.legs_of(rig)

    def low(angle):
        kit.reset(rig)
        build(rig, sp, dict(s, neck=angle))
        return legs.skin.lowest(["Head"])

    start, end = -50.0, 110.0
    step = start
    while step < end and low(step) > floor:
        step += 5.0
    a, b = max(start, step - 5.0), min(step, end)
    for _ in range(9):
        middle = (a + b) / 2
        a, b = (middle, b) if low(middle) > floor else (a, middle)
    s["neck"] = a
    kit.reset(rig)


def _lay_tail(rig, sp, s):
    """Each tail bone turned down until it lies on the floor (or as far as it goes), and swung clear of the legs."""
    legs = gallop.legs_of(rig)
    s["tail0"] = s["tail1"] = s["tail2"] = 0.0
    for i, name in enumerate(TAIL):
        def low(angle, index=i):
            kit.reset(rig)
            build(rig, sp, dict(s, **{f"tail{index}": angle}))
            return legs.skin.lowest(TAIL[index:])

        angle = 0.0
        while angle < 75.0 and low(angle) > 0.004:
            angle += 5.0
        while angle > -40.0 and low(angle) < 0.0:
            angle -= 2.0
        s[f"tail{i}"] = angle
    kit.reset(rig)


def lying(rig, key):
    """The sleeping pose's state, solved once."""
    at = (rig.name, rig.as_pointer())
    if at not in _STATES:
        sp, m = SPECIES[key], measures(rig)
        s = _blank()
        s.update({"split": sp.get("split", 0.7), "back": sp["back"], "roll": sp["roll"], "gaze": sp["gaze"], "level": 1.0, "yaw": sp["yaw"], "lids": 1.0, "swing": sp.get("swing", -22.0), "ear": 14.0})
        for foot in FEET:
            s[f"{foot}_w"] = 1.0
        s["fd"] = s["hd"] = m.shoulder.z - m.belly
        _rest_trunk(rig, sp, m, s)
        kit.reset(rig)
        build(rig, sp, s)
        # lying, the body is as far back as brings the folded forefeet to where they stood: they stay planted while the knees go down round them
        went = [rig.pose.bones[m.legs[foot]["chain"][2]].head.y - m.legs[foot]["ankle"].y for foot in FRONT]
        s["back"] -= sum(went) / len(went) * rig.matrix_world.to_scale().z
        kit.reset(rig)
        build(rig, sp, s)
        print("REPORT %s trunk rests: front %.3f, back %.3f" % (rig.name, *m.lows(gallop.legs_of(rig).skin)))
        kit.reset(rig)
        _rest_head(rig, sp, s)
        print(f"REPORT {rig.name} lying: shoulders {s['fd']:.2f} m down, hips {s['hd']:.2f}, neck bent {s['neck']:.0f} deg")
        _lay_tail(rig, sp, s)
        s["tail0"] -= sp.get("tail_up", 0.0)                   # held clear of the hind legs folded beside it
        kit.reset(rig)
        before = (s["fd"], s["hd"])
        _clear(rig, sp, s, build(rig, sp, s))
        _rest_trunk(rig, sp, m, s)                             # a leg held up off the floor may have taken the breast with it
        _clear(rig, sp, s, build(rig, sp, s))                  # baked in: the lying pose is the same for Sleep and for the clips into and out of it
        for _ in range(4):                                     # a folded hoof rests on the floor, it does not hang over it
            legs = gallop.legs_of(rig)
            kit.reset(rig)
            build(rig, sp, s)
            high = {foot: legs.skin.lowest([legs.feet[foot]["chain"][2]]) for foot in FEET}
            if max(high.values()) <= 0.004:
                break
            for foot, over in high.items():
                if over > 0.004:
                    s[f"{foot}_drop"] += over - 0.002
            kit.reset(rig)
            _clear(rig, sp, s, build(rig, sp, s))
        kit.reset(rig)
        build(rig, sp, s)
        print("REPORT", rig.name, "hooves over the floor", {f: round(float(gallop.legs_of(rig).skin.lowest([gallop.legs_of(rig).feet[f]["chain"][2]])), 3) for f in FEET})
        print("REPORT %s trunk lifted clearing: %.3f, %.3f" % (rig.name, before[0] - s["fd"], before[1] - s["hd"]))
        kit.reset(rig)
        _STATES[at] = s
    return _STATES[at]


# ===== the ways down and up =======================================================================================
# A key is (time, {field: (share of the lying state, or an added amount)}). Fields not named stay as they were at the key before; "share"
# fields are shares of the way from standing to lying, the others are added amounts.

SHARED = ("fd", "hd", "back", "roll", "neck", "yaw", "gaze", "level", "swing", "tail0", "tail1", "tail2", "ear", "lids",
          "LF_w", "RF_w", "LH_w", "RH_w")


def _both(name, value, feet=FRONT):
    return {f"{foot}_{name}": value for foot in feet}


def _keys(order, way):
    """The keys of a way down ("down") or up ("up"), for one order of going down and getting up."""
    front_w = functools.partial(_both, "w")
    if way == "down":
        lower = [(0.00, {}), (0.14, {"neck": 0.08, "level": 0.5, "gaze": 0.2})]
        knees = [(0.30, {**front_w(0.45), "fd": 0.6, "neck": 0.05}),
                 (0.40, {**front_w(1.0), "fd": 0.95, "hd": 0.05, "neck": 0.08, "back": 0.25, "tail0": 0.2})]
        rump = [(0.54, {"hd": 0.45, "roll": 0.2, "back": 0.5, "tail0": 0.4}),             # hooves planted while the hips carry weight
                (0.64, {"hd": 0.72, "roll": 0.45, **front_w(0.4, HIND), "LH_lift": 0.08, "RH_lift": 0.08, "back": 0.7, "tail0": 0.6}),
                (0.78, {"level": 1.0, "hd": 0.95, "fd": 1.0, "roll": 0.9, **front_w(1.0, HIND), "LH_lift": 0.0, "RH_lift": 0.0, "back": 1.0, "tail0": 1.0, "tail1": 0.7, "tail2": 0.5, "swing": 1.0})]
        settle = [(0.90, {"hd": 1.0, "roll": 1.0, "neck": 0.9, "tail1": 1.0, "tail2": 1.0, "ear": 1.0, "yaw": 0.8, "gaze": 1.0, "lids": 0.55}),
                  (1.00, {"neck": 1.0, "yaw": 1.0, "lids": 1.0, "gaze": 1.0})]
        if order == "horse":
            # feet together under it, then the knees, then the hindquarters
            lower = [(0.00, {}), (0.07, {"neck": 0.2, "gaze": 0.3, "level": 1.0, "LH_y": -0.06, "LH_lift": 0.09, "RF_y": 0.04, "RF_lift": 0.07}),
                     (0.14, {"LH_y": -0.12, "LH_lift": 0.0, "RF_y": 0.08, "RF_lift": 0.0}),
                     (0.21, {"RH_y": -0.06, "RH_lift": 0.09, "LF_y": 0.04, "LF_lift": 0.07}),
                     (0.28, {"RH_y": -0.12, "RH_lift": 0.0, "LF_y": 0.08, "LF_lift": 0.0, "neck": 0.25})]
            knees = [(0.42, {**front_w(0.55), "fd": 0.45, "neck": 0.45}),
                     (0.56, {**front_w(1.0), "fd": 0.92, "hd": 0.08, "neck": 0.40, "back": 0.25})]
            rump = [(0.66, {"hd": 0.55, "roll": 0.2, "back": 0.6, "tail0": 0.4}),
                    (0.73, {"hd": 0.76, "roll": 0.45, **front_w(0.4, HIND), "LH_lift": 0.08, "RH_lift": 0.08, "tail0": 0.6}),
                    (0.84, {"hd": 0.96, "fd": 1.0, "roll": 0.9, **front_w(1.0, HIND), "LH_lift": 0.0, "RH_lift": 0.0, "back": 1.0, "tail0": 1.0, "tail1": 0.8, "tail2": 0.6, "swing": 1.0})]
            settle = [(0.93, {"hd": 1.0, "roll": 1.0, "neck": 0.9, "tail1": 1.0, "tail2": 1.0, "ear": 1.0, "yaw": 0.8, "gaze": 1.0, "lids": 0.6}),
                      (1.00, {"neck": 1.0, "yaw": 1.0, "lids": 1.0, "gaze": 1.0})]
        return lower + knees + rump + settle
    # up, from the lying state (all shares 1) to standing (all 0)
    wake = [(0.00, {}), (0.08, {"lids": 0.0}), (0.18, {"neck": 0.2, "yaw": 0.0, "gaze": 0.3, "ear": 0.0})]
    if order == "cattle":
        # a lunge forward, the hind end up while the knees stay down, then the front legs one at a time
        hind = [(0.28, {"neck": 0.15, "gaze": 0.0, "level": 0.3, "roll": 0.5, "back": 0.6, **front_w(0.5, HIND), "LH_lift": 0.08, "RH_lift": 0.08, "swing": 0.3}),
                (0.41, {"hd": 0.75, "roll": 0.2, **front_w(0.0, HIND), "LH_lift": 0.0, "RH_lift": 0.0, "back": 0.4, "neck": 0.25, "tail0": 0.5, "tail1": 0.1, "tail2": 0.0, "swing": 0.0}),
                (0.50, {"hd": 0.4, "roll": 0.0, "back": 0.25, "tail0": 0.3, "tail1": 0.0}),       # hooves planted, the hips go up
                (0.60, {"hd": 0.0, "back": 0.1, "neck": 0.3, "tail0": 0.0})]
        # one forefoot set on the floor ahead, the shoulders up onto it, the other one, then each stepped back to its place
        front = [(0.72, {"LF_w": 0.0, "LF_y": -0.26, "LF_lift": 0.12, "neck": 0.45, "fd": 0.8}),
                 (0.765, {"LF_lift": 0.0, "fd": 0.62}),
                 (0.825, {"RF_w": 0.0, "RF_y": -0.22, "RF_lift": 0.12, "fd": 0.3, "neck": 0.3}),
                 (0.865, {"RF_lift": 0.0, "fd": 0.17, "back": 0.0, "neck": 0.1}),
                 (0.89, {"LF_y": -0.11, "LF_lift": 0.12}),
                 (0.915, {"LF_y": 0.0, "LF_lift": 0.0}),
                 (0.94, {"RF_y": -0.11, "RF_lift": 0.12}),
                 (0.97, {"RF_y": 0.0, "RF_lift": 0.0, "fd": 0.0, "neck": 0.0}),      # every hoof home before the pose eases into Idle's
                 (1.00, {"gaze": 0.0, "level": 0.0})]
    elif order == "horse":
        # both forelegs stretched out ahead, the chest up on them, the hind hooves gathered under and a push from behind
        hind = [(0.24, {**front_w(0.45), **_both("y", -0.12), **_both("lift", 0.12), "roll": 0.5, "neck": 0.05}),
                (0.39, {**front_w(0.0), **_both("y", -0.22), **_both("lift", 0.0), "fd": 0.45, "roll": 0.35, "neck": -0.05}),
                (0.50, {"fd": 0.03, "roll": 0.2, "neck": -0.12, "back": 0.9})]
        front = [(0.62, {**front_w(0.0, HIND), "LH_lift": 0.05, "RH_lift": 0.05, "hd": 0.75, "roll": 0.0, "fd": 0.03, "tail0": 0.5, "tail1": 0.2, "tail2": 0.0, "swing": 0.0}),
                 (0.68, {"LH_lift": 0.0, "RH_lift": 0.0}),
                 (0.82, {"hd": 0.0, "fd": 0.1, "back": 0.0, "neck": 0.2, "tail0": 0.0, "tail1": 0.0}),
                 (0.855, {"LF_y": -0.13, "LF_lift": 0.11}),
                 (0.89, {"LF_y": 0.0, "LF_lift": 0.0}),
                 (0.92, {"RF_y": -0.13, "RF_lift": 0.11}),
                 (0.952, {"RF_y": 0.0, "RF_lift": 0.0, "neck": 0.0, "fd": 0.0}),
                 (1.00, {"gaze": 0.0, "level": 0.0})]
    else:
        # the pig: forelegs out, sitting on its haunches, then the hind end
        hind = [(0.30, {**front_w(0.45), "roll": 0.6, "neck": 0.15}),
                (0.46, {**front_w(0.0), "fd": 0.02, "roll": 0.3, "neck": -0.1}),
                (0.56, {"fd": 0.0, "roll": 0.0, "neck": -0.1})]
        front = [(0.68, {**front_w(0.5, HIND), "LH_lift": 0.08, "RH_lift": 0.08, "hd": 0.85, "back": 0.6, "tail1": 0.0, "tail2": 0.0, "swing": 0.0}),
                 (0.76, {**front_w(0.0, HIND), "LH_lift": 0.0, "RH_lift": 0.0, "hd": 0.7, "back": 0.5, "tail0": 0.4}),
                 (0.90, {"hd": 0.0, "back": 0.0, "tail0": 0.0}),
                 (1.00, {"neck": 0.0, "gaze": 0.0, "level": 0.0})]
    return wake + hind + front


def _table(order, way, lie):
    """[(time, state)] of a way: the keys' shares turned into the values of the pose."""
    base = _blank()
    base["split"] = lie["split"]
    base.update({f"{foot}_drop": lie[f"{foot}_drop"] for foot in FEET})
    start = dict(base, **{k: lie[k] for k in lie}) if way == "up" else base
    shares = {name: (1.0 if way == "up" else 0.0) for name in SHARED}
    held = dict(start)
    out = []
    for time, changes in _keys(order, way):
        for name, value in changes.items():
            if name in shares:
                shares[name] = value
            else:
                held[name] = value
        state = dict(held)
        for name in SHARED:
            state[name] = base[name] + (lie[name] - base[name]) * shares[name]
        out.append((time, state))
    if way == "down":
        out[-1] = (out[-1][0], dict(lie))                  # the last key is the lying pose itself, with the last touches it was given
    return out


# ===== the clips ==================================================================================================

def _clear_leg(legs, sp, s, foot, missed, late):
    """One leg of _clear_legs. Whether anything changed."""
    found = False
    end = "fd" if foot in FRONT else "hd"
    if s[f"{foot}_w"] <= 0.0 and s[f"{foot}_lift"] <= 0.02 and missed > 0.002:
        s[end] += missed * 1.5
        found = True
    paw = -legs.skin.lowest([legs.feet[foot]["chain"][2]])
    if paw > 0.0015:                                        # a hoof turned on its toe: lift it, holding its joint up does not move it
        s[f"{foot}_lift"] += paw / sp["step"]
        found = True
    under = -legs.skin.lowest(list(legs.feet[foot]["chain"]) + ([SHIN.format(foot[0])] if foot in HIND else []))
    if under > 0.001:
        s[f"{foot}_rise"] += under
        if s[f"{foot}_w"] < 0.5 or (late and under > 0.004):
            s[end] -= under * 0.5
        found = True
    return found


def _clear_legs(legs, sp, s, missed, late):
    """Hold up a folded leg that is under the floor; where a planted hoof is out of its leg's reach, or a leg under the floor will not come up, let
    the shoulders or the hips give. Whether anything changed."""
    found = False
    for foot in FEET:
        found = _clear_leg(legs, sp, s, foot, missed[foot], late) or found             # every leg is looked at
    return found


def _clear_rest(legs, s):
    """Raise a head or a tail that is under the floor, and lift a trunk that is. Whether anything changed."""
    found = False
    if -legs.skin.lowest(["Head"]) > 0.001:
        s["neck"] -= 4.0
        found = True
    if -legs.skin.lowest(list(TAIL)) > 0.001:
        s["tail0"] -= 3.0
        s["tail1"] -= 3.0
        found = True
    under = -legs.skin.lowest(list(TRUNK))
    if under > 0.001:
        s["fd"] -= under
        s["hd"] -= under
        found = True
    return found


def _held_near(s, start, step):
    """Keep the corrections small: a few centimetres and degrees from what the keys ask, so that one key cannot fly off from the next."""
    for name, most in (("fd", 0.1 * step), ("hd", 0.1 * step), ("neck", 20.0), ("tail0", 30.0), ("tail1", 30.0)):
        s[name] = min(max(s[name], start[name] - most), start[name] + most)
    for foot in FEET:
        for name in ("rise", "lift"):
            s[f"{foot}_{name}"] = min(s[f"{foot}_{name}"], start[f"{foot}_{name}"] + 0.1)


def _clear(rig, sp, s, missed):
    """Posed, a part may be a little under the floor between two good poses, or a hoof out of reach: put that right and pose again. Changes s."""
    legs = gallop.legs_of(rig)
    start = dict(s)
    for turn in range(24):
        found = _clear_legs(legs, sp, s, missed, turn > 5)
        found = _clear_rest(legs, s) or found
        if not found:
            under = -legs.skin.lowest(None)
            if -0.008 <= under <= 0.001:                # something is on the floor and nothing under it
                return
            s["fd"] -= under
            s["hd"] -= under
        _held_near(s, start, sp["step"])
        kit.reset(rig)
        missed = build(rig, sp, s)


def _idle(rig):
    """The standing pose the clips start and end on."""
    return kit.clip_pose(rig, "Idle", 0.0)


def _blend_idle(rig, idle, share):
    if share <= 0.0:
        return
    clips_wild.blend(rig, idle, share)


# ----- key poses and the curves between them ----------------------------------------------------------------------
# A moving clip is its keys, each solved and kept clear of the floor once, and smooth curves between them: for the trunk, neck and tail, for each
# hoof and for where each knee and hock points. The legs are then worked from those. Nothing is corrected on a single frame, so nothing can jump.

PARAMS = ("fd", "hd", "back", "roll", "flex", "neck", "yaw", "gaze", "level", "swing", "tail0", "tail1", "tail2", "ear", "lids", "split")
KNELT = 0.4                     # a foreleg folded this far is down on its knee
_SOLVED = {}


def _leg_record(rig, m, foot):
    """Where the hoof of the posed rig is, how it is turned, and the way the leg's middle joints stand from its top."""
    bones = rig.pose.bones
    upper, lower, paw = m.legs[foot]["chain"]
    turned = bones[paw].matrix.to_3x3().normalized() @ rig.data.bones[paw].matrix_local.to_3x3().normalized().inverted()
    out = {f"{foot}_hoof": tuple(bones[paw].head), f"{foot}_turn": (math.atan2(turned[2][1], turned[1][1]),),
           f"{foot}_mid": tuple(bones[lower].head - bones[upper].head)}
    if foot in HIND:
        out[f"{foot}_stifle"] = tuple(bones[SHIN.format(foot[0])].head - bones[upper].head)
        out[f"{foot}_length"] = ((bones[lower].head - bones[upper].head).length,)
    return out


def _record(rig, m, s):
    """What the posed rig is made of at a key: {name: tuple of floats}."""
    bones = rig.pose.bones
    out = {name: (s[name],) for name in PARAMS}
    for foot in FEET:
        out.update(_leg_record(rig, m, foot))
        out[f"{foot}_knelt"] = (1.0 if foot in FRONT and s[f"{foot}_w"] >= KNELT else 0.0,)
    for name in TAIL:
        out[name] = tuple(bones[name].rotation_quaternion)
    out["udder"] = tuple(bones["Udder"].location) if "Udder" in bones else (0.0,)
    return out


def _solve(rig, sp, s):
    """A key pose: built, kept clear of the floor, and read off."""
    s = dict(s)
    kit.reset(rig)
    _clear(rig, sp, s, build(rig, sp, s))
    got = _record(rig, measures(rig), s)
    kit.reset(rig)
    return got


def _spline(times, values, t):
    """The monotone cubic through `values` at `times` (Fritsch and Carlson): smooth, never past a key, and still where two keys are alike."""
    if t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    i = next(i for i in range(len(times) - 1) if t <= times[i + 1])
    out = []
    for n in range(len(values[0])):
        def slope(k):
            if k in (0, len(times) - 1):
                return 0.0
            h0, h1 = times[k] - times[k - 1], times[k + 1] - times[k]
            d0, d1 = (values[k][n] - values[k - 1][n]) / h0, (values[k + 1][n] - values[k][n]) / h1
            if d0 * d1 <= 0.0:
                return 0.0
            return 3.0 * (h0 + h1) / ((2.0 * h1 + h0) / d0 + (h1 + 2.0 * h0) / d1)
        h = times[i + 1] - times[i]
        u = (t - times[i]) / h
        out.append(values[i][n] * (1 + 2 * u) * (1 - u) ** 2 + slope(i) * h * u * (1 - u) ** 2
                   + values[i + 1][n] * u * u * (3 - 2 * u) + slope(i + 1) * h * u * u * (u - 1))
    return tuple(out)


PLANTED = (0.035, 0.012)      # a hoof that would shift no farther than this, along the floor and up (m), has not been picked up: it stays


def _plant(rig, records):
    """From the standing end on, a hoof that a key pose would only nudge is left where it was, so that it does not creep."""
    along, up = (_units(rig, v) for v in PLANTED)
    for before, got in zip(records, records[1:-1]):          # the sleeping pose, at the far end, is not touched
        for foot in FEET:
            one, two = before[f"{foot}_hoof"], got[f"{foot}_hoof"]
            if math.dist(one[:2], two[:2]) < along and abs(one[2] - two[2]) < up and not got[f"{foot}_knelt"][0]:
                got.update({f"{foot}_{part}": before[f"{foot}_{part}"] for part in ("hoof", "turn")})


def _key_record(rig, sp, way, time, state, lie, rest):
    """The record of one key pose of a way."""
    state = dict(state)
    if way == "up" and "tail_held" in sp:          # this tail stays where it lies until the hind legs are out from beside it
        state["swing"] = lie["swing"] * (1.0 - gallop.smooth((time - sp["tail_held"]) / 0.15))
    got = _solve(rig, sp, state)
    if (way == "down" and time >= 1.0) or (way == "up" and time <= 0.0):
        got = rest
    for foot in FRONT:                             # down on its knee, a foreleg is where it lies asleep: the knee does not move
        if got[f"{foot}_knelt"][0]:
            got.update({f"{foot}_{part}": rest[f"{foot}_{part}"] for part in ("hoof", "turn", "mid")})
    if time == (0.0 if way == "down" else 1.0):    # standing, the legs are the Idle pose's own
        got.update(_stood(rig, measures(rig)))
    return got


def _same_side(got, before):
    """A turn and its negative are the same: take the one near the key before."""
    for name in TAIL:
        if sum(a * b for a, b in zip(got[name], before[name])) < 0.0:
            got[name] = tuple(-a for a in got[name])


def _keys_solved(way, key, rig):
    """(the key times, the record of each, the lying record) of a way, solved once."""
    at = (rig.name, rig.as_pointer(), way)
    if at not in _SOLVED:
        sp = SPECIES[key]
        lie = lying(rig, key)
        rest = _solve(rig, sp, lie)
        times, records = [], []
        for time, state in _table(sp["order"], way, lie):
            got = _key_record(rig, sp, way, time, state, lie, rest)
            if records:
                _same_side(got, records[-1])
            times.append(time)
            records.append(got)
        _plant(rig, records if way == "down" else records[::-1])
        _SOLVED[at] = (times, records, rest)
    return _SOLVED[at]


def _knees(rig, m, rest):
    """Where each knee lies asleep (armature space): the floor point it is pinned to while down."""
    at = (rig.name, rig.as_pointer(), "knees")
    if at not in _SOLVED:
        kit.reset(rig)
        _pose(rig, rest, None)
        _SOLVED[at] = {foot: rig.pose.bones[m.legs[foot]["chain"][1]].head.copy() for foot in FRONT}
        kit.reset(rig)
    return _SOLVED[at]


def _place_body(rig, m, got, pins):
    """The trunk of a record, moved so that a knee that is down stays where it is: the shoulder goes round it."""
    s = {name: got[name][0] for name in PARAMS}
    s["neck"] -= got.get("neck_up", 0.0)
    fore, hind = got.get("fore_up", 0.0), got.get("hind_up", 0.0)
    kit.reset(rig)
    pitch = _body(rig, m, s)
    weights = {foot: got[f"{foot}_knelt"][0] for foot in FRONT} if pins else {}
    total = sum(weights.values())
    if total > 1e-6:
        move = Vector((0.0, 0.0, 0.0))
        for foot, weight in weights.items():
            upper = m.legs[foot]["chain"][0]
            out = rig.pose.bones[upper].head - pins[foot]
            out.x = 0.0
            aside = rig.pose.bones[upper].head.x - pins[foot].x
            length = math.sqrt(max(1e-9, m.legs[foot]["L1"] ** 2 - aside * aside))
            move += (out.normalized() * length - out) * weight / total
        move *= max(weights.values()) * rig.matrix_world.to_scale().z
        s["back"] += move.y
        s["fd"] -= move.z
        s["hd"] -= move.z
    if total > 1e-6 or fore or hind:
        s["fd"] -= fore
        s["hd"] -= hind
        kit.reset(rig)
        pitch = _body(rig, m, s)
    return s, pitch


def _front_leg(rig, m, got, foot, pins):
    info = m.legs[foot]
    upper, lower, paw = info["chain"]
    kit.update()
    top = rig.pose.bones[upper].head.copy()
    ankle, l1, l2 = Vector(got[f"{foot}_hoof"]), info["L1"], info["L2"]
    line = (ankle - top).normalized()
    pole = Vector(got[f"{foot}_mid"])
    down = got[f"{foot}_knelt"][0]
    if pins and down > 0.0:
        pole = pole.lerp(pins[foot] - top, down)
    knee = _joint(top, ankle, l1, l2, pole + Vector((0.0, line.z, -line.y)) * (0.2 * l1))     # always a little forward: it cannot turn over
    _aim(rig, upper, lower, knee)
    _aim(rig, lower, paw, ankle)


def _rear_leg(rig, m, got, foot):
    info = m.legs[foot]
    upper, lower, paw = info["chain"]
    shin = SHIN.format(upper[-1])
    kit.update()
    top = rig.pose.bones[upper].head.copy()
    ankle, l1, l2 = Vector(got[f"{foot}_hoof"]), info["L1"], info["L2"]
    length = min(l1, max(got[f"{foot}_length"][0], (ankle - top).length - l2 * 0.999, 0.42 * l1))
    line = (ankle - top).normalized()
    hock = _joint(top, ankle, length, l2, Vector(got[f"{foot}_mid"]) + Vector((0.0, -line.z, line.y)) * (0.2 * l1))
    line = (hock - top).normalized()
    rest = [rig.data.bones[n].head_local for n in (upper, shin, lower)]
    stifle = _joint(top, hock, (rest[1] - rest[0]).length, (rest[2] - rest[1]).length,
                    Vector(got[f"{foot}_stifle"]) + Vector((0.0, line.z, -line.y)) * (0.45 * l1))
    _aim(rig, upper, shin, stifle)
    _aim(rig, shin, lower, hock)
    _aim(rig, lower, paw, ankle)


def _soles(rig, m, foot):
    """A hoof's points from its joint, as at rest (armature space)."""
    at = (rig.name, rig.as_pointer(), foot, "sole")
    if at not in _SOLVED:
        skin = gallop.legs_of(rig).skin
        paw = m.legs[foot]["chain"][2]
        number = skin.names.index(paw)
        _SOLVED[at] = [Vector(skin.co[i][:3]) - m.legs[foot]["ankle"] for i, bone in enumerate(skin.dominant) if bone == number]
    return _SOLVED[at]


def _off_the_floor(rig, m, got, foot):
    """The record's hoof joint, raised as far as its turned hoof would reach under the floor (softly, so that the path stays smooth)."""
    turn = got[f"{foot}_turn"][0]
    rotation = Matrix.Rotation(turn, 3, "X")
    least = -min((rotation @ point).z for point in _soles(rig, m, foot))
    x, y, z = got[f"{foot}_hoof"]
    soft = _units(rig, 0.006) * min(1.0, abs(turn) * 4.0)
    return (x, y, 0.5 * (z + least + math.hypot(z - least, soft)))


def _pose(rig, got, pins):
    """The (reset) rig posed as a record, or as what lies between records."""
    m = measures(rig)
    s, pitch = _place_body(rig, m, got, pins)
    got = dict(got, **{f"{foot}_hoof": _off_the_floor(rig, m, got, foot) for foot in FEET})
    for foot in FEET:
        x, y, z = got[f"{foot}_hoof"]
        got[f"{foot}_hoof"] = (x, y, z + _units(rig, got.get(f"{foot}_up", 0.0)))
    _legs(rig, m, got, pins)
    _neck(rig, s, pitch)
    for name in TAIL:
        rig.pose.bones[name].rotation_quaternion = Quaternion(got[name]).normalized()
    _ears(rig, s)
    if "Udder" in rig.pose.bones:
        rig.pose.bones["Udder"].location = got["udder"]
        kit.update()
        if got.get("udder_up", 0.0):
            kit.turn(rig, "Udder", shift=(0.0, 0.0, _units(rig, got["udder_up"])))
    _lids(rig, s["lids"])
    kit.update()
    return got


def _legs(rig, m, got, pins):
    """The four legs by IK to their hoofs, and the hoofs turned."""
    for foot in FEET:
        if foot in FRONT:
            _front_leg(rig, m, got, foot, pins)
        else:
            _rear_leg(rig, m, got, foot)
        paw = m.legs[foot]["chain"][2]
        rotation = Matrix.Rotation(got[f"{foot}_turn"][0], 3, "X") @ rig.data.bones[paw].matrix_local.to_3x3()
        hoof = rig.pose.bones[paw]
        kit.update()
        hoof.matrix = Matrix.Translation(hoof.head.copy()) @ rotation.to_4x4()
    kit.update()


def _stood(rig, m):
    """The legs' record of the Idle rest pose."""
    at = (rig.name, rig.as_pointer(), "stood")
    if at not in _SOLVED:
        idle = _idle(rig)
        kit.reset(rig)
        _blend_idle(rig, idle, 1.0)
        kit.update()
        _SOLVED[at] = {name: value for foot in FEET for name, value in _leg_record(rig, m, foot).items()}
        kit.reset(rig)
    return _SOLVED[at]


def _blend_legs(rig, m, idle, share):
    """The legs alone, `share` of the way to the Idle pose."""
    if share <= 0.0:
        return
    bones = {name for foot in FEET for name in m.legs[foot]["chain"]} | {SHIN.format(side) for side in "LR"}
    kept = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones if pb.name not in bones}
    _blend_idle(rig, idle, share)
    for name, basis in kept.items():
        rig.pose.bones[name].matrix_basis = basis
    kit.update()


def _curve(rig, key, way, t, more):
    """The rig posed as it is at `t` of a way, with what `more` adds to stay on top of the floor."""
    times, records, rest = _keys_solved(way, key, rig)
    pins = _knees(rig, measures(rig), rest)
    got = {name: _spline(times, [r[name] for r in records], t) for name in records[0]}
    got.update(more)
    standing = 1.0 - gallop.smooth(t / 0.08) if way == "down" else gallop.smooth((t - 0.82) / 0.18)
    m = measures(rig)
    if standing > 0.0:                               # the hoofs go straight to where they stand: a blend of turns alone would swing them
        for name, value in _stood(rig, m).items():
            got[name] = tuple((1.0 - standing) * a + standing * b for a, b in zip(got[name], value))
    idle = _idle(rig)
    kit.reset(rig)
    posed = _pose(rig, got, pins)
    if standing > 0.0:
        _blend_idle(rig, idle, standing)
        _legs(rig, m, posed, pins)
        _blend_legs(rig, m, idle, gallop.smooth((standing - 0.7) / 0.3))


# The floor: whatever still dips under it between the key poses is lifted by a curve of its own, which rises and falls over 2 * EASE keys, never
# on a single one. One curve for the hoofs, one each for the head (by the neck) and the udder, one for everything else (the whole trunk).
EASE, FOOT_EASE, CLEAR, PASSES, MUZZLE = 12, 10, 0.001, 6, 0.004
FLAT, STEP, CREEP = 0.006, 0.03, 0.005       # a point of a hoof this low that has gone this far since it came down slides: lift it this high (m)
HEAD = ("Neck2", "Head", "Ear", "eyelid")
FORE = ("Chest", "Neck1", "FrontUpper", "FrontLower")


def _parts(skin, paws):
    """{what a lift is called: which vertices ask for it}."""
    names = [skin.names[i] if i < len(skin.names) else "" for i in skin.dominant]
    groups = {f"{foot}_up": [n == paws[foot] for n in names] for foot in FEET}
    groups["neck_up"] = [n.startswith(HEAD) for n in names]
    groups["udder_up"] = [n == "Udder" for n in names]
    trunk = [not any(g[i] for g in groups.values()) for i in range(len(names))]
    groups["fore_up"] = [t and n.startswith(FORE) for t, n in zip(trunk, names)]
    groups["hind_up"] = [t and not n.startswith(FORE) for t, n in zip(trunk, names)]
    return {name: np.array(which) & skin.plain for name, which in groups.items() if any(which)}


def _eased(need, ease):
    """A smooth curve nowhere under `need`: the greatest within `ease` keys, averaged twice over half as far."""
    half = ease // 2
    out = np.array([need[max(0, i - ease):i + ease + 1].max() for i in range(len(need))])
    for _ in range(2):
        out = np.convolve(np.pad(out, half, mode="edge"), np.ones(2 * half + 1) / (2 * half + 1), mode="valid")
    return out


def _sliding(height, hoofs, before):
    """Which hoofs have a point that is on the floor and has moved since it came down (flat or tipped on its toe), and where each point came down."""
    landed, out = {}, []
    for foot, mine in hoofs.items():
        now = height[mine]
        down = now[:, 2] < FLAT
        first = now[:, :2].copy()
        if before:
            stayed = down & before[foot][0]
            first[stayed] = before[foot][1][stayed]
        landed[foot] = (down, first)
        if down.any() and float(np.linalg.norm(now[down, :2] - first[down], axis=1).max()) > CREEP:
            out.append(foot)
    return out, landed


def _measure(rig, key, way, curves, parts, hoofs, per, need):
    """Pose every key of a way with its lifts and add to `need` what is still under the floor or slides."""
    skin = gallop.legs_of(rig).skin
    n = len(need["hind_up"]) - 1
    before = None
    for i in range(n + 1):
        _curve(rig, key, way, i / n, {part: float(curves[part][i]) for part in parts})
        height = skin.world()
        for part, which in parts.items():
            under = -CLEAR - float(height[which, 2].min())
            if under > 0.0:
                need[part][i] += under * per[part]
        sliding, before = _sliding(height, hoofs, before)
        for foot in sliding:
            need[f"{foot}_up"][i] = max(need[f"{foot}_up"][i], STEP)


def _put_down(height, parts, asleep):
    """A hoof that the trunk's lift has left just off the floor, asleep, is set back on it."""
    for foot in FEET:
        part = f"{foot}_up"
        gap = float(height[parts[part], 2].min())
        if 0.002 < gap < 0.03:
            asleep[part] -= gap - 0.001


def _lift_curve(need, asleep, way, ease):
    """The eased lift of one part: what the sleeping pose asks at that end of the way, nothing at the standing end."""
    if way == "up":
        return _lift_curve(need[::-1], asleep, "down", ease)[::-1]
    out = asleep + _eased(np.maximum(need - asleep, 0.0), ease)
    keys = np.arange(len(out))
    lying = np.clip(keys[::-1] / EASE, 0.0, 1.0)
    standing = np.clip(keys / float(EASE), 0.0, 1.0)
    lying, standing = (x * x * (3.0 - 2.0 * x) for x in (lying, standing))
    return (asleep + (out - asleep) * lying) * standing


def _lifts(key, rig):
    """({way: {part: curve}}, the lift asleep), measured on the posed skin at every key until nothing is under the floor or slides."""
    at = (rig.name, rig.as_pointer(), "lifts")
    if at in _SOLVED:
        return _SOLVED[at]
    skin = gallop.legs_of(rig).skin
    m = measures(rig)
    parts = _parts(skin, {foot: m.legs[foot]["chain"][2] for foot in FEET})
    hoofs = {foot: np.flatnonzero(parts[f"{foot}_up"]) for foot in FEET}
    seconds = dict(zip(("down", "rest", "up"), SPECIES[key]["seconds"]))
    reach = rig.data.bones["Head"].tail_local - rig.data.bones["Neck1"].head_local
    per = dict.fromkeys(parts, 1.0)
    per["neck_up"] = math.degrees(1.0 / (reach.length * rig.matrix_world.to_scale().z))       # degrees of neck a metre of muzzle takes
    need = {way: {part: np.zeros(round(seconds[way] * RATE) + 1) for part in parts} for way in ("down", "up")}
    # what the sleeping pose itself asks: the end of the way down, as it lies
    asleep = dict.fromkeys(parts, 0.0)
    for _ in range(3):
        _curve(rig, key, "down", 1.0, asleep)
        height = skin.world()
        for part, which in parts.items():
            asleep[part] += max(0.0, -CLEAR - float(height[which, 2].min())) * per[part]
        muzzle = float(height[parts["neck_up"], 2].min())             # and the muzzle still rests on it
        asleep["neck_up"] -= max(0.0, muzzle - MUZZLE) * per["neck_up"]
        _put_down(height, parts, asleep)
    for turn in range(PASSES + 1):
        curves = {way: {part: _lift_curve(need[way][part], asleep[part], way, FOOT_EASE if part[:2] in FEET else EASE) for part in parts} for way in need}
        if turn < PASSES:
            for way in need:
                _measure(rig, key, way, curves[way], parts, hoofs, per, need[way])
    kit.reset(rig)
    _SOLVED[at] = (curves, asleep)
    return _SOLVED[at]


# ----- onto the hip and off it ------------------------------------------------------------------------------------
# The way down ends, and the way up begins, between the pose on the breast alone (where the curves above end) and the pose on one hip (clips_farm_hip).

ROLL_EASE = 8


def _ends(key, rig):
    """(the snapshot on the breast alone, the one on the hip)."""
    at = (rig.name, rig.as_pointer(), "ends")
    if at not in _SOLVED:
        _times, _records, rest = _keys_solved("down", key, rig)
        curves, _asleep = _lifts(key, rig)
        m = measures(rig)
        _curve(rig, key, "down", 1.0, {part: float(c[-1]) for part, c in curves["down"].items()})
        one = hip.snapshot(rig, m)
        kit.reset(rig)
        hip.rolled(rig, SPECIES[key], hip.HIP[key], one["basis"])
        two = hip.snapshot(rig, m)
        kit.reset(rig)
        _SOLVED[at] = (one, two)
    return _SOLVED[at]


def _roll_lifts(key, rig):
    """{part: curve} over the roll, nothing at either end: what keeps the way between the two poses on top of the floor."""
    at = (rig.name, rig.as_pointer(), "roll")
    if at in _SOLVED:
        return _SOLVED[at]
    one, two = _ends(key, rig)
    skin, m = gallop.legs_of(rig).skin, measures(rig)
    parts = _parts(skin, {foot: m.legs[foot]["chain"][2] for foot in FEET})
    skin_of = [skin.names[i] if i < len(skin.names) else "" for i in skin.dominant]
    for foot in FEET:                                          # a leg's lower bones ask for their own hoof's lift
        upper, lower, paw = m.legs[foot]["chain"]
        mine = (lower, paw) if foot in FRONT else (lower, paw, SHIN.format(upper[-1]))
        parts[f"{foot}_up"] = np.array([n in mine for n in skin_of]) & skin.plain
    legs_or_tail = np.array([n.startswith("Tail") for n in skin_of])
    for foot in FEET:
        legs_or_tail |= parts[f"{foot}_up"]
    parts["trunk_up"] = (parts.pop("fore_up") | parts.pop("hind_up")) & ~legs_or_tail
    per = dict.fromkeys(parts, 1.0)
    reach = rig.data.bones["Head"].tail_local - rig.data.bones["Neck1"].head_local
    per["neck_up"] = math.degrees(1.0 / (reach.length * rig.matrix_world.to_scale().z))
    n = round(hip.HIP[key]["seconds"] * RATE)
    need = {part: np.zeros(n + 1) for part in parts}
    curves = {part: np.zeros(n + 1) for part in parts}
    for _ in range(PASSES):
        for i in range(n + 1):
            kit.reset(rig)
            hip.mix(rig, m, one, two, gallop.smooth(i / n), {part: float(c[i]) for part, c in curves.items()})
            height = skin.world()
            for part, which in parts.items():
                under = -CLEAR - float(height[which, 2].min())
                if under > 0.0:
                    need[part][i] += under * per[part]
        ramp = np.clip(np.minimum(np.arange(n + 1), np.arange(n + 1)[::-1]) / float(ROLL_EASE), 0.0, 1.0)
        curves = {part: _eased(need[part], ROLL_EASE) * ramp * ramp * (3.0 - 2.0 * ramp) for part in parts}
    kit.reset(rig)
    _SOLVED[at] = curves
    return curves


def _roll(key, rig, x):
    """The rig `x` (0 to 1, in time) of the way onto the hip."""
    one, two = _ends(key, rig)
    curves = _roll_lifts(key, rig)
    lifts = {part: float(np.interp(x, np.linspace(0.0, 1.0, len(c)), c)) for part, c in curves.items()}
    kit.reset(rig)
    hip.mix(rig, measures(rig), one, two, gallop.smooth(x), lifts)


def moving(way, key, rig, t):
    """LieDown or GetUp at `t`: the curves between the key poses, then the roll onto the hip (first the roll off it, getting up)."""
    base = SPECIES[key]["seconds"][0 if way == "down" else 2]
    extra = hip.HIP[key]["seconds"]
    at = t * (base + extra)
    curves, _asleep = _lifts(key, rig)
    if way == "down" and at > base:
        _roll(key, rig, min(1.0, (at - base) / extra))
    elif way == "up" and at < extra:
        _roll(key, rig, 1.0 - at / extra)
    else:
        u = min(1.0, max(0.0, (at if way == "down" else at - extra) / base))
        _curve(rig, key, way, u, {part: float(np.interp(u, np.linspace(0.0, 1.0, len(c)), c)) for part, c in curves[way].items()})
    if way == "up":                                            # the eyes open first, while it is still coming off the hip
        _lids(rig, 1.0 - gallop.smooth(at / (0.7 * extra)))
        kit.update()


def _breathe(rig, rise):
    """The ribs and back rise; the belly, legs and head stay."""
    kit.turn(rig, "Spine", shift=(0.0, 0.0, rise))
    for name in ("FrontUpper_L", "FrontUpper_R", "Neck1"):
        kit.turn(rig, name, shift=(0.0, 0.0, -rise))


def sleep(key, rig, t):
    _roll(key, rig, 1.0)                                       # the pose LieDown ends on, to the last bone
    rise = SPECIES[key]["breath"] * (0.5 - 0.5 * math.cos(2 * math.pi * BREATHS * t))
    _breathe(rig, _units(rig, rise))


def _table_of(key):
    down, rest, up = SPECIES[key]["seconds"]
    extra = hip.HIP[key]["seconds"]
    return {
        "LieDown": (functools.partial(moving, "down", key), down + extra, RATE, False),
        "Sleep": (functools.partial(sleep, key), rest, RATE, True),
        "GetUp": (functools.partial(moving, "up", key), up + extra, RATE, False),
    }


def add(key, rig):
    """Key a farm animal's resting clips (any other animal is left as it was)."""
    if key in SPECIES:
        _split(rig)
        clips_wild.add(key, rig, {key: _table_of(key)})
