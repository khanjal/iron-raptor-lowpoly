"""Asleep, a farm animal rests on one hip: the breast stays upright, the hindquarters roll to the left through the back and lie on the floor, the
hind legs point to the other side (a pig's to both sides) and the tail falls down the rump and lies out on the floor. LieDown ends by rolling onto
the hip and GetUp begins by coming off it; this file holds that pose and that last part of the way. The numbers per animal are in HIP."""

import math
import numpy as np
from mathutils import Matrix, Quaternion, Vector
import clip_gallop as gallop
import clip_kit as kit

# seconds: the roll onto the hip (and off it). pitch: nose down; bend: the hindquarters down; sag: the middle of the back down; croll, hroll: how far
# the breast and the hips are rolled (degrees). hind: per side (the hock aside, as a share of the trunk's half width there; splay: each leg to its
# own side). udder: (aside, forward) in m.
HIP = {
    "cow": {"seconds": 0.8, "pitch": -5.5, "bend": 7.0, "sag": -5.0, "croll": 4.0, "hroll": 24.0, "hind": (0.2, 1.15),
            "udder": (0.1, 0.25)},
    "horse": {"seconds": 0.8, "pitch": 1.0, "bend": 23.3, "sag": 5.0, "croll": 4.0, "hroll": 23.9, "hind": (0.2, 1.15)},
    "goat": {"seconds": 0.6, "pitch": 2.0, "bend": 27.8, "sag": 5.0, "croll": 3.0, "hroll": 19.0, "hind": (0.2, 1.15)},
    "sheep": {"seconds": 0.8, "pitch": 3.0, "bend": 11.4, "sag": 5.0, "croll": 3.0, "hroll": 19.0, "hind": (0.2, 1.1)},
    "pig": {"seconds": 0.6, "pitch": -3.0, "bend": 5.9, "sag": -5.0, "croll": 0.0, "hroll": 0.0, "hind": (1.2, 1.2), "splay": True},
}
FRONT, HIND = ("LF", "RF"), ("LH", "RH")
TRUNK_BONES = ("Chest", "Spine", "Hips")
FLOOR_BONES = TRUNK_BONES + ("HindUpper", "HindShin")
BREAST_BONES = ("Chest", "Spine")
SHIN = "HindShin_{}"
NECK_MOST = 18.0              # degrees the neck may be turned further to keep the muzzle on the floor
_CACHE = {}


def _rest():
    """The resting module (it imports this one)."""
    import clips_farm_rest
    return clips_farm_rest


def verts(rig, *prefixes):
    """World vertices whose heaviest bone starts with one of the prefixes."""
    skin = gallop.legs_of(rig).skin
    which = np.array([(skin.names[i] if i < len(skin.names) else "").startswith(prefixes) for i in skin.dominant]) & skin.plain
    return skin.world()[which]


def _low(rig, *prefixes):
    return float(verts(rig, *prefixes)[:, 2].min())


def _breast(rig):
    """The lowest point of the breast: the skin of the front half of the trunk and the forearms' tops that no knee or hock bends."""
    at = (rig.name, rig.as_pointer(), "breast")
    if at not in _CACHE:
        skin = gallop.legs_of(rig).skin
        bones = rig.data.bones
        middle = (bones["FrontUpper_L"].head_local.y + bones["HindUpper_L"].head_local.y) / 2
        mine = ("Chest", "Spine", "Hips", "FrontUpper_L", "FrontUpper_R")
        names = [skin.names[i] if i < len(skin.names) else "" for i in skin.dominant]
        shanks = [skin.names.index(f"{end}Lower_{side}") for end in ("Front", "Hind") for side in "LR"]
        bent = (np.isin(skin.index, shanks) & (skin.weight > 0.0)).any(axis=1)
        _CACHE[at] = np.array([n in mine for n in names]) & skin.plain & ~bent & (skin.co[:, 1] < middle)
    return float(gallop.legs_of(rig).skin.world()[_CACHE[at], 2].min())


def _drop(rig, metres):
    kit.turn(rig, "Hips", shift=(0.0, 0.0, -_rest()._units(rig, metres)))


def _turn_paw(rig, paw, world):
    """Turn a hoof to the rotation `world` (3x3), where it is."""
    kit.update()
    hoof = rig.pose.bones[paw]
    hoof.matrix = Matrix.Translation(hoof.head.copy()) @ world.to_4x4()
    kit.update()


def _fore(rig, m, front, rise, sink=None):
    """The forelegs as they lay: each knee and hoof where it was, `rise` (armature units) higher."""
    fr = _rest()
    for foot, (knee, hoof) in front.items():
        upper, lower, paw = m.legs[foot]["chain"]
        kit.update()
        top = rig.pose.bones[upper].head.copy()
        up = Vector((0.0, 0.0, rise[foot]))
        at = hoof.translation + up - Vector((0.0, 0.0, sink[foot] if sink else 0.0))
        joint = fr._joint(top, at, m.legs[foot]["L1"], m.legs[foot]["L2"], knee + up - top)
        fr._aim(rig, upper, lower, joint)
        fr._aim(rig, lower, paw, at)
        _turn_paw(rig, paw, hoof.to_3x3())


def _hind(rig, m, sp, hip_of, side, rise=0.0, knee=0.0, sink=0.0):
    """One hind leg laid to the side: the hock on the floor beside the belly, the cannon forward from it, the hoof on its front."""
    fr = _rest()
    foot = side + "H"
    upper, lower, paw = m.legs[foot]["chain"]
    shin = SHIN.format(side)
    bones = rig.data.bones
    rest = [bones[n].head_local for n in (upper, shin, lower, paw)]
    thigh, gaskin, cannon = [(b - a).length for a, b in zip(rest, rest[1:])]
    hip = rig.pose.bones[upper].head.copy()
    r = fr._units(rig, sp["hock"])
    share = hip_of["hind"][0 if side == "L" else 1]
    z = r + rise
    body = verts(rig, *TRUNK_BONES)
    down = hip.z - z
    ahead_of_hip = (thigh + gaskin) * 0.2                      # the hock lies by the rump, the stifle out ahead of it
    scale = rig.matrix_world.to_scale().z

    def outside(y, part):
        near = body[np.abs(body[:, 1] - y * scale) < 0.12 * sp["step"] + 0.03]
        left = hip_of.get("splay") and side == "L"
        edge = (near[:, 0].max() if left else near[:, 0].min()) if len(near) else 0.0
        return float(edge) / scale * part

    most = math.sqrt(max(1e-9, (thigh + gaskin) ** 2 * 0.8 - down * down - ahead_of_hip ** 2))
    clear = fr._units(rig, 0.12 * sp["step"] + 0.06)          # the upper leg is out to the side, whatever the belly's width there
    aim = outside(hip.y - ahead_of_hip, share)
    if side == "R" and not hip_of.get("splay"):
        aim = min(aim, hip.x - clear)
    dx = max(-most, min(most, aim - hip.x))
    hock = Vector((hip.x + dx, hip.y - ahead_of_hip, z))
    hoof_z = max(m.legs[foot]["ankle"].z, r * 0.9) + rise - sink
    dz = hoof_z - hock.z
    level = math.sqrt(max(0.0, cannon * cannon - dz * dz))
    aim = outside(hock.y - cannon * 0.6, share + 0.1)
    if side == "R" and not hip_of.get("splay"):
        aim = min(aim, hip.x - clear * 1.5)
    aside = max(-level * 0.92, min(level * 0.92, aim - hock.x))
    ahead = math.sqrt(max(0.0, level * level - aside * aside))
    ankle = hock + Vector((aside, -ahead, dz))
    # the stifle lies over to the other side from the resting hip and a little forward, never under the floor
    out = Vector((0.4 if hip_of.get("splay") and side == "L" else -0.4, -1.0, 0.0))
    stifle = fr._joint(hip, hock, thigh, gaskin, out)
    least = 2 * r + knee
    if stifle.z < least:
        low, high = 0.0, 1.0
        for _ in range(14):
            middle = (low + high) / 2
            under = fr._joint(hip, hock, thigh, gaskin, out.lerp(Vector((out.x, out.y, 1.0)), middle)).z < least
            low, high = (middle, high) if under else (low, middle)
        stifle = fr._joint(hip, hock, thigh, gaskin, out.lerp(Vector((out.x, out.y, 1.0)), high))
    fr._aim(rig, upper, shin, stifle)
    fr._aim(rig, shin, lower, hock)
    fr._aim(rig, lower, paw, ankle)
    turned = Matrix.Rotation(-math.atan2(-aside, ahead), 3, "Z") @ Matrix.Rotation(math.radians(-80), 3, "X")
    _turn_paw(rig, paw, turned @ bones[paw].matrix_local.to_3x3())


def _point(rig, name, target):
    kit.update()
    bone = rig.pose.bones[name]
    head = bone.head.copy()
    turn = (bone.tail - head).rotation_difference(target - head).to_matrix().to_4x4()
    bone.matrix = Matrix.Translation(head) @ turn @ Matrix.Translation(-head) @ bone.matrix
    kit.update()


def _tail(rig, m):
    """The first two tail bones fall behind the rump, the last lies out along the floor, turned round the hip."""
    fr = _rest()
    bones, rest = rig.pose.bones, rig.data.bones
    lens = [(rest[b].head_local - rest[a].head_local).length for a, b in (("Tail1", "Tail2"), ("Tail2", "Tail3"))] + [rest["Tail3"].length]
    kit.update()
    rump = verts(rig, "Hips", "HindUpper", "HindShin")
    scale = rig.matrix_world.to_scale().z
    floor = fr._units(rig, 0.07)
    for name, length in (("Tail1", lens[0]), ("Tail2", lens[1])):
        head = bones[name].head.copy()
        for angle in range(-30, 71, 5):
            way = Vector((0.0, math.sin(math.radians(angle)), -math.cos(math.radians(angle))))
            clear = True
            for share in (0.35, 0.7, 1.0):
                p = (head + way * length * share) * scale
                near = rump[(np.abs(rump[:, 2] - p.z) < 0.08 * scale * lens[0] / 0.3) & (np.abs(rump[:, 0] - p.x) < 0.25 * m.half * scale)]
                if len(near) and p.y < float(near[:, 1].max()) + 0.01:
                    clear = False
            if clear:
                break
        target = head + way * length
        if target.z < floor:
            down = max(0.0, head.z - floor)
            level = math.sqrt(max(0.0, length * length - down * down))
            target = head + Vector((-math.sin(math.radians(75)) * level, math.cos(math.radians(75)) * level, -down))
        _point(rig, name, target)
    head = bones["Tail3"].head.copy()
    fall = max(-lens[2], min(lens[2], head.z - fr._units(rig, 0.03)))
    flat = math.sqrt(max(0.0, lens[2] ** 2 - fall ** 2))
    turn = math.radians(105.0)
    _point(rig, "Tail3", head + Vector((-math.sin(turn) * flat, math.cos(turn) * flat, -fall)))
    for _ in range(3):
        low = _low(rig, "Tail3")
        if abs(low - 0.002) < 0.002:
            break
        _point(rig, "Tail3", bones["Tail3"].tail.copy() + Vector((0, 0, -fr._units(rig, low - 0.002))))


def _muzzle(rig):
    """The neck turned (no more than NECK_MOST) until the muzzle rests on the floor again."""
    skin = gallop.legs_of(rig).skin
    total = 0.0
    for _ in range(10):
        low = skin.lowest(["Head", "Neck2"])
        if abs(low - 0.004) < 0.003:
            break
        reach = (rig.data.bones["Head"].tail_local - rig.data.bones["Neck1"].head_local).length * rig.matrix_world.to_scale().z
        step = max(-NECK_MOST, min(NECK_MOST, total + math.degrees((low - 0.004) / reach))) - total
        if abs(step) < 0.1:
            break
        kit.turn(rig, "Neck1", x=step)
        total += step


def _udder(rig, hip_of):
    """The udder on the floor under the belly, between it and the thigh on top."""
    if "Udder" not in rig.data.bones:
        return
    fr = _rest()
    rig.pose.bones["Udder"].location = (0, 0, 0)
    kit.update()
    aside, forward = hip_of["udder"]
    kit.turn(rig, "Udder", shift=(fr._units(rig, aside), -fr._units(rig, forward), 0.0))
    kit.turn(rig, "Udder", shift=(0.0, 0.0, -fr._units(rig, _low(rig, "Udder") - 0.002)))


def _fold_legs(rig, m, sp, hip_of, front, low):
    _fore(rig, m, front, {foot: low for foot in front})
    for side in "LR":
        _hind(rig, m, sp, hip_of, side, low)


def rolled(rig, sp, hip_of, start):
    """The pose resting on the hip, made from `start`, the {bone: matrix_basis} of the pose on the breast alone."""
    fr = _rest()
    m = fr.measures(rig)
    for name, basis in start.items():
        rig.pose.bones[name].matrix_basis = basis
    kit.update()
    front = {f: (rig.pose.bones[m.legs[f]["chain"][1]].head.copy(), rig.pose.bones[m.legs[f]["chain"][2]].matrix.copy()) for f in FRONT}
    extra, bend, sag = hip_of["hroll"] - hip_of["croll"], hip_of["bend"], hip_of["sag"]
    roll = sp["roll"] - hip_of["croll"]
    kit.turn(rig, "Hips", y=-roll)                       # the trunk as a whole only as far over as the breast stays
    kit.turn(rig, "Hips", x=hip_of["pitch"])
    kit.turn(rig, "Hips", x=-bend)
    kit.turn(rig, "Hips", y=extra)
    for name in ("Spine", "Chest"):
        kit.turn(rig, name, x=bend / 2 + (sag if name == "Spine" else -sag))
        kit.turn(rig, name, y=-extra / 2)
    scale = rig.matrix_world.to_scale().z
    low = _low(rig, *TRUNK_BONES) / scale
    for _ in range(2):
        _fold_legs(rig, m, sp, hip_of, front, low)
        low = _low(rig, *FLOOR_BONES) / scale

    def pressed():                                              # the breast on the floor, and nothing of the belly in it (tune pitch for level)
        return min(_breast(rig), _low(rig, *BREAST_BONES))

    _drop(rig, pressed() - 0.002)
    rise, fore, knee, sink = {"L": 0.0, "R": 0.0}, {f: 0.0 for f in FRONT}, {"L": 0.0, "R": 0.0}, {"L": 0.0, "R": 0.0}
    low_paw = {f: 0.0 for f in FRONT}                           # a forehoof that would hang is brought down to the floor
    for _ in range(10):
        _fore(rig, m, front, fore, low_paw)
        for side in "LR":
            _hind(rig, m, sp, hip_of, side, rise[side], knee[side], sink[side])
        for f in FRONT:
            under = min(_low(rig, "FrontLower_" + f[0]), _low(rig, "FrontFoot_" + f[0]))
            if under < -0.003:
                fore[f] = min(0.12 / scale, fore[f] - under / scale)
            over = _low(rig, "FrontFoot_" + f[0])
            if over > 0.004 and fore[f] == 0.0 and not hip_of.get("splay"):
                low_paw[f] += (over - 0.002) / scale
        for side in "LR":
            under = min(_low(rig, "HindShin_" + side), _low(rig, "HindLower_" + side), _low(rig, "HindFoot_" + side))
            if under < -0.001:
                rise[side] -= under / scale
            under = _low(rig, "HindUpper_" + side)
            if under < -0.003:                                  # the thigh lies flat on the floor, not in it
                knee[side] = min(0.15 / scale, knee[side] - under / scale)
            over = _low(rig, "HindFoot_" + side)
            if over > 0.004:                                    # the hoof rests on the floor, it does not hang over it
                sink[side] += (over - 0.002) / scale
        over = pressed()
        if abs(over - 0.002) > 0.003:
            _drop(rig, over - 0.002)
    _fore(rig, m, front, fore, low_paw)
    for side in "LR":
        _hind(rig, m, sp, hip_of, side, rise[side], knee[side], sink[side])
    _tail(rig, m)
    _muzzle(rig)
    _udder(rig, hip_of)
    kit.update()


# ===== the way onto the hip =======================================================================================

def snapshot(rig, m):
    """What the roll needs of a posed rig: every bone's basis, where each leg's joints are and how each hoof is turned."""
    kit.update()
    bones = rig.pose.bones
    out = {"basis": {pb.name: pb.matrix_basis.copy() for pb in bones}, "joints": {}, "paw": {}}
    for foot in FRONT + HIND:
        upper, lower, paw = m.legs[foot]["chain"]
        chain = [upper] + ([SHIN.format(upper[-1])] if foot in HIND else []) + [lower, paw]
        out["joints"][foot] = (chain, [bones[n].head.copy() for n in chain])
        out["paw"][foot] = bones[paw].matrix.to_3x3().normalized()
    return out


def _clear_tail(rig):
    """A tail bone that the way between two poses takes under the floor is turned up onto it."""
    fr = _rest()
    for name in ("Tail2", "Tail3") * 4:                       # turning a tip up raises its lowest point by less than asked
        low = _low(rig, name)
        if low < -0.001:
            _point(rig, name, rig.pose.bones[name].tail.copy() + Vector((0.0, 0.0, fr._units(rig, -low))))


def mix(rig, m, one, two, u, lifts):
    """The rig `u` of the way from one snapshot to the other, with what `lifts` adds to keep it on top of the floor."""
    fr = _rest()
    for name, basis in one["basis"].items():
        rig.pose.bones[name].matrix_basis = basis.lerp(two["basis"][name], u)
    kit.update()
    if lifts.get("trunk_up"):
        kit.turn(rig, "Hips", shift=(0.0, 0.0, fr._units(rig, lifts["trunk_up"])))
    if lifts.get("neck_up"):
        kit.turn(rig, "Neck1", x=-lifts["neck_up"])
    if lifts.get("udder_up"):
        kit.turn(rig, "Udder", shift=(0.0, 0.0, fr._units(rig, lifts["udder_up"])))
    for foot in FRONT + HIND:
        chain, before = one["joints"][foot]
        after = two["joints"][foot][1]
        goal = [a.lerp(b, u) for a, b in zip(before, after)]
        goal[-1] = before[-1].lerp(after[-1], gallop.smooth((u - 0.2) / 0.6))       # a hoof moves only while it is carried
        up = lifts.get(f"{foot}_up", 0.0)
        if (after[-1] - before[-1]).length * rig.matrix_world.to_scale().z > 0.02:
            up += 0.04 * gallop.smooth(u / 0.2) * gallop.smooth((1.0 - u) / 0.2)
        goal[-1] = goal[-1] + Vector((0.0, 0.0, fr._units(rig, up)))
        kit.update()
        if abs(up) > 1e-5 or 0.0 < u < 1.0:                             # the middle joint works for the hoof
            top = rig.pose.bones[chain[-3]].head if foot in HIND else rig.pose.bones[chain[0]].head
            if foot in HIND:
                top = goal[1]
            pole = goal[-2] - top
            goal[-2] = fr._joint(top.copy(), goal[-1], (before[-2] - before[-3]).length, (before[-1] - before[-2]).length, pole)
            if 0.0 < u < 1.0:                                           # and is never below its way from one pose to the other
                goal[-2].z = max(goal[-2].z, before[-2].lerp(after[-2], u).z)
        for i, name in enumerate(chain[:-1]):
            fr._aim(rig, name, chain[i + 1], goal[i + 1])
        turned = one["paw"][foot].to_quaternion().slerp(two["paw"][foot].to_quaternion(), u)
        _turn_paw(rig, chain[-1], turned.to_matrix())
    if 0.0 < u < 1.0:
        _clear_tail(rig)
    kit.update()
