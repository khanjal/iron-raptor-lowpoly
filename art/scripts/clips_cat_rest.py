"""The cats' resting clips on the quadruped rig: Sit (upright, tail round the left side), LieDown (from Sit to the curl), Sleep (curled on the right
hip, the spine bent in a C, eyes shut) and GetUp (with a stretch, ending on Idle's first pose).

Sit and Sleep are small tables, solved here. The trunk, neck and head are set outright, bone by bone, as (heading, pitch, roll) in degrees: the bone's
turn from rest is a roll about the body's length, then a pitch (positive lowers the front), then a heading about the vertical (positive turns the nose to
the cat's left). Tail and legs are aimed: (heading, elevation) of the way the bone points. Whatever rests on the floor is brought down to it by bisection.
Lengths are shares of the leg (so the kitten and the siamese use the same table), angles degrees. LieDown and GetUp are worked out from the paws, without
Blender, in cat_rest_moves.py from the plans in cat_rest_plans.py, and put on the rig here.

The fox, whose skeleton is the same, gets the same four clips here by the same moves: its two poses (fox_rest_ends.py) and its plan (fox_rest_plans.py) are its own.
"""

import functools
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import cat_body
import cat_rest_moves as moves
import clip_gallop as gallop
import clip_kit as kit
import clips_wild
import fox_rest_ends
import fox_rest_plans
import pet_lids
from cat_rest_plans import plan_of

TRUNK = ("Hips", "Spine", "Chest")
TAIL_STIR = 14.0                         # degrees the tip of a sitting cat's tail stirs either way
TAIL_FLICK = 9.0                         # and a sleeper's twitches
BRISKET = ("Chest", "Neck1")             # the foot of the neck is the front of the chest's skin
TAIL = ("Tail1", "Tail2", "Tail3")
FRONT = ("LF", "RF")
HIND = ("LH", "RH")

SIT = {
    "hips": -36.0, "spine": -48.0, "chest": -52.0,      # pitch of each, nose up: the back slopes from the shoulders to the floor
    "short": 0.94,                          # the trunk drawn together: each joint this share of its rest distance
    "neck": (-28.0, -14.0), "head": 4.0,    # pitch from rest
    "front_in": 2.7,                        # cm: how far from the middle each forepaw stands
    "shoulder_height": 1.0,                 # of its rest height: the shoulder slides back along the chest to it (no elbow to bend)
    "hock_behind": 0.25, "hock_up": 0.07,   # of the leg: the hock behind the forepaw's ankle and above the floor
    "shoulder_in": 0.05, "shoulder_back": 0.08,        # of the leg: the tops of the forelegs sunk into the chest, so that no point of them stands out
    "tuck": 0.12,                           # of the leg: the shank drawn up into the folded thigh, closing the slit between them
    "knee_up": 0.4, "haunch_down": 0.13, "haunch_y": 0.0,
    "hind_out": 0.13, "knee_out": 0.55,     # the hock out from its rest place; how far the knee points out
    "foot_turn": -10.0,                     # the foot turned from rest about the side axis: the paw flat on the floor
    "tail": ((118.0, None), (42.0, None), (-22.0, None)),        # None: the elevation that lays it on the floor
}

SLEEP = {
    # (heading, pitch, roll)
    "Hips": (-62.0, 0.0, -52.0), "Spine": (-26.0, 0.0, -46.0), "Chest": (18.0, -4.0, -28.0),
    "Neck1": (62.0, 5.0, -24.0), "Neck2": (108.0, 30.0, -18.0), "Head": (138.0, 14.0, -16.0),
    # legs: (heading, elevation) of the upper bone, the lower one and the foot; None: solved so that the leg rests at `height`
    "LH": {"upper": (-2.0, None), "lower": (-236.0, -6.0), "foot": (-12.0, -8.0), "height": 0.012, "slide": 0.0},
    "RH": {"upper": (8.0, None), "lower": (-232.0, -3.0), "foot": (-4.0, -4.0), "height": 0.0, "slide": 0.0},
    "LF": {"upper": (84.0, None), "lower": (104.0, -8.0), "foot": (132.0, -8.0), "height": 0.006, "slide": 0.20},
    "RF": {"upper": (80.0, None), "lower": (96.0, -6.0), "foot": (122.0, -8.0), "height": 0.0, "slide": 0.20},
    "tail": ((76.0, None), (12.0, None), (-48.0, None)),
    "neck_short": 0.78,                     # the neck drawn into the shoulders: a curled cat shows none
    "head_rest": 0.23,                      # of the leg: how far the head's lowest point lies above the floor, on the paws
    "lids": 1.0,
}

# the kitten is built otherwise (a big head, short legs): solved for it on its own, so that no leg end shows, no paw is in the head
SLEEP_KITTEN = {
    "Hips": (-62.0, 0.0, -52.0),
    "Spine": (-26.0, 0.0, -46.0),
    "Chest": (6.2, -13.8, -26.0),
    "Neck1": (50.0, 6.9, -26.3),
    "Neck2": (104.2, 32.3, -24.7),
    "Head": (131.0, 4.8, -27.2),
    "LH": {"upper": (-2.0, None), "lower": (-236.0, -6.0), "foot": (-12.0, -8.0), "height": 0.012, "slide": 0.0},
    "RH": {"upper": (8.0, None), "lower": (-232.0, -3.0), "foot": (-4.0, -4.0), "height": 0.0, "slide": 0.0},
    "LF": {"upper": (72.0, None), "lower": (76.4, -8.0), "foot": (120.0, -8.0), "height": 0.006, "slide": 0.234},
    "RF": {"upper": (52.0, None), "lower": (99.3, -6.0), "foot": (119.4, -8.0), "height": 0.0, "slide": 0.139},
    "tail": ((76.0, None), (12.0, None), (-48.0, None)),
    "neck_short": 0.659,
    "head_rest": 0.256,
    "lids": 1.0,
}


# ===== turning bones ==============================================================================================

def _frame(heading, pitch, roll):
    return (Matrix.Rotation(math.radians(heading), 3, "Z") @ Matrix.Rotation(math.radians(pitch), 3, "X")
            @ Matrix.Rotation(math.radians(roll), 3, "Y"))


def _way(heading, elevation):
    """A unit vector: heading 0 is forward (-Y), 90 the cat's left (+X), 180 back."""
    h, e = math.radians(heading), math.radians(elevation)
    return Vector((math.cos(e) * math.sin(h), -math.cos(e) * math.cos(h), math.sin(e)))


def _put(rig, name, rotation):
    """The bone given this armature-space turn from rest, at the head it has now."""
    pb = rig.pose.bones[name]
    m = (rotation @ pb.bone.matrix_local.to_3x3()).to_4x4()
    m.translation = pb.head.copy()
    pb.matrix = m
    pb.scale = (1, 1, 1)
    kit.update()


def _aim(rig, name, way):
    """Turn the bone by the least angle so that it points along `way`."""
    pb = rig.pose.bones[name]
    now = pb.matrix.to_3x3().normalized() @ Vector((0.0, 1.0, 0.0))
    turn = now.rotation_difference(way).to_matrix().to_4x4()
    at = Matrix.Translation(pb.head.copy())
    pb.matrix = at @ turn @ at.inverted() @ pb.matrix
    pb.scale = (1, 1, 1)
    kit.update()


def _move(rig, name, shift):
    pb = rig.pose.bones[name]
    m = pb.matrix.copy()
    m.translation += Vector(shift)
    pb.matrix = m
    kit.update()


def _units(rig, metres):
    return metres / rig.matrix_world.to_scale().z


def _low(rig, legs, bones=None):
    """The lowest skin of the bones, armature units."""
    return _units(rig, legs.skin.lowest(bones))


def _ground(rig, legs, bones=TRUNK):
    _move(rig, "Hips", (0.0, 0.0, -_low(rig, legs, list(bones))))


def _held(rig):
    return {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}


def _restore(rig, held):
    for name, basis in held.items():
        rig.pose.bones[name].matrix_basis = basis
    kit.update()


def _bisect(rig, turn, value, low, high, steps=22):
    """The x in [low, high] where value() crosses zero after turn(x), scanning from `low` for the first change of sign (else the x nearest zero)."""
    held = _held(rig)

    def at(x):
        _restore(rig, held)
        turn(x)
        return value()

    xs = [low + (high - low) * i / steps for i in range(steps + 1)]
    before, sign = xs[0], at(xs[0]) > 0.0
    best = (abs(at(xs[0])), xs[0])
    for x in xs[1:]:
        v = at(x)
        best = min(best, (abs(v), x))
        if (v > 0.0) != sign:
            a, b = before, x
            for _ in range(12):
                middle = (a + b) / 2
                a, b = (middle, b) if (at(middle) > 0.0) == sign else (a, middle)
            at((a + b) / 2)
            return (a + b) / 2
        before = x
    at(best[1])
    return best[1]


def _lay_tail(rig, legs, ways, floor=0.0008):
    """Each tail bone aimed; where its elevation is None, the one that brings the rest of the tail down to the floor."""
    for name, (heading, elevation) in zip(TAIL, ways):           # first all level, so that no bone is solved against a curl still to come
        _aim(rig, name, _way(heading, elevation or 0.0))
    for i, (name, (heading, elevation)) in enumerate(zip(TAIL, ways)):
        if elevation is not None:
            continue

        def turn(e, i=i, name=name, heading=heading):
            _aim(rig, name, _way(heading, e))
            for later, (way, fixed) in zip(TAIL[i + 1:], ways[i + 1:]):
                _aim(rig, later, _way(way, fixed or 0.0))

        _bisect(rig, turn, lambda i=i: _low(rig, legs, list(TAIL[i:])) - _units(rig, floor), -75.0, 40.0)


def lids(rig, shut):
    """Both eyelids `shut` of the way."""
    if "eyelid_turn" not in rig:
        raise ValueError(f"{rig.name} has no eyelid values")
    pet_lids.shut(rig, shut)
    kit.update()


# ===== the tail beside the legs ====================================================================================

def _faces(obj, mesh, starts):
    """The mesh's faces whose every point follows a bone named in `starts` more than any other."""
    names = [group.name for group in obj.vertex_groups]
    lead = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in mesh.vertices]
    return [list(face.vertices) for face in mesh.polygons if all(lead[i].startswith(starts) for i in face.vertices)]


def _crossing(rig):
    """Whether a face of the tail and one of a hind lower leg or paw cross, as posed now."""
    graph = bpy.context.evaluated_depsgraph_get()
    for obj in (o for o in rig.children_recursive if o.type == "MESH"):
        posed = obj.evaluated_get(graph)
        mesh = posed.to_mesh()
        points = [v.co.copy() for v in mesh.vertices]
        tail, legs = (_faces(obj, mesh, starts) for starts in (("Tail",), ("HindLower", "HindFoot")))
        posed.to_mesh_clear()
        if tail and legs and BVHTree.FromPolygons(points, tail).overlap(BVHTree.FromPolygons(points, legs)):
            return True
    return False


def _swing_tail(rig, angle):
    """The tail past its first bone turned about the vertical."""
    if angle:
        pb = rig.pose.bones["Tail2"]
        at = Matrix.Translation(pb.head.copy())
        pb.matrix = at @ Matrix.Rotation(angle, 4, "Z") @ at.inverted() @ pb.matrix
        kit.update()


def _clear_of_legs(rig, sign, spread=(0.0,)):
    """The smallest swing to `sign`'s side (radians) with which the tail crosses no hind leg, also `spread` either way of it; None if none does."""
    held = _held(rig)
    for step in range(31):
        angle = sign * math.radians(3.0 * step)
        clear = True
        for more in spread:
            _restore(rig, held)
            _swing_tail(rig, angle + more)
            clear = clear and not _crossing(rig)
        _restore(rig, held)
        if clear:
            return angle
    return None


def _tail_round(rig, stir):
    """Swing a held pose's tail clear of the hind legs, also while it stirs `stir` degrees either way."""
    spread = math.radians(stir)
    found = [a for a in (_clear_of_legs(rig, sign, (-spread, 0.0, spread)) for sign in (1.0, -1.0)) if a is not None]
    if not found:
        raise ValueError(f"{rig.name}: no way round the hind leg for the tail")
    _swing_tail(rig, min(found, key=abs))


# ===== sitting ====================================================================================================

def _draw_in(rig, name, share):
    pb = rig.pose.bones[name]
    _move(rig, name, (pb.head - pb.parent.head) * (share - 1.0))


def _tuck(rig, upper, lower, paw, by):
    """Draw the shank `by` towards the middle of the thigh; the paw stays where it is."""
    thigh, shank = rig.pose.bones[upper], rig.pose.bones[lower]
    way = (thigh.head + shank.head) / 2 - (shank.head + rig.pose.bones[paw].head) / 2
    way.x = 0.0                                 # sideways it stays, or the knee comes in front of the foreleg
    at = rig.pose.bones[paw].head.copy()
    _move(rig, lower, way.normalized() * by)
    _move(rig, paw, at - rig.pose.bones[paw].head)


def sit(rig, p=SIT):
    legs = gallop.legs_of(rig)
    bones = rig.data.bones
    kit.reset(rig)
    for name in TRUNK:
        if name != "Hips":
            _draw_in(rig, name, p["short"])
        _put(rig, name, _frame(0.0, p[name.lower()], 0.0))
    _ground(rig, legs, ("Hips",))
    # each foreleg hangs straight from where the chest carries its shoulder: as it stands at rest, its top at the rest height or drawn up into the chest
    for foot in FRONT:
        upper, lower, paw = legs.feet[foot]["chain"]
        info = legs.feet[foot]
        side = 1.0 if foot == "LF" else -1.0
        carried = rig.pose.bones[upper].head.copy()
        top = Vector((info["top"].x - side * p["shoulder_in"] * legs.length, carried.y + p["shoulder_back"] * legs.length,
                      info["top"].z * p["shoulder_height"]))
        _move(rig, upper, top - carried)
        ankle = info["ankle"].copy()
        ankle.x = side * p["front_in"] / 3.7 * abs(ankle.x)
        ankle.y = top.y - (info["top"].y - info["ankle"].y)
        kit.plant(rig, upper, lower, paw, ankle, pole=(0, -1, 0))
        _move(rig, upper, (0.0, 0.0, max(0.0, -_low(rig, legs, [paw]))))
    # everything over the forepaws' rest places
    wanted = legs.feet["LF"]["ankle"].y
    _move(rig, "Hips", (0.0, wanted - rig.pose.bones["FrontFoot_L"].head.y, 0.0))

    for foot in HIND:
        upper, lower, paw = legs.feet[foot]["chain"]
        side = 1.0 if foot == "LH" else -1.0
        info = legs.feet[foot]
        target = Vector((info["ankle"].x + side * p["hind_out"] * legs.length, wanted + p["hock_behind"] * legs.length, p["hock_up"] * legs.length))
        rotation = Matrix.Rotation(math.radians(p["foot_turn"]), 3, "X") @ bones[paw].matrix_local.to_3x3()
        hips = rig.pose.bones["Hips"]
        turned = hips.matrix.to_3x3().normalized() @ hips.bone.matrix_local.to_3x3().normalized().inverted()
        pole = turned.inverted() @ Vector((side * p["knee_out"], -1.0, p["knee_up"]))
        _move(rig, upper, (0.0, p["haunch_y"] * legs.length, -p["haunch_down"] * legs.length))

        def place(up, target=target, upper=upper, lower=lower, paw=paw, rotation=rotation, pole=pole):
            kit.plant(rig, upper, lower, paw, target + Vector((0.0, 0.0, up)), foot_rotation=rotation, pole=pole)

        _bisect(rig, place, lambda paw=paw, lower=lower: _low(rig, legs, [paw, lower]), -0.08 * legs.length, 0.5 * legs.length)
        _tuck(rig, upper, lower, paw, p["tuck"] * legs.length)

    _put(rig, "Neck1", _frame(0.0, p["neck"][0], 0.0))
    _put(rig, "Neck2", _frame(0.0, p["neck"][1], 0.0))
    _put(rig, "Head", _frame(0.0, p["head"], 0.0))
    _lay_tail(rig, legs, p["tail"])
    _tail_round(rig, TAIL_STIR)


# ===== asleep =====================================================================================================

def _leg(rig, legs, foot, p):
    """One leg of the curled cat: aimed by the table, the upper bone's elevation solved so that the leg rests at its height."""
    upper, lower, paw = legs.feet[foot]["chain"]
    spec = p[foot]
    held = _held(rig)

    def pose(elevation):
        _aim(rig, upper, _way(spec["upper"][0], elevation))
        if spec["slide"]:
            way = _way(spec["upper"][0], elevation)
            _move(rig, upper, -way * spec["slide"] * legs.length)
        _aim(rig, lower, _way(*spec["lower"]))
        _aim(rig, paw, _way(*spec["foot"]))

    _restore(rig, held)
    _bisect(rig, pose, lambda: _low(rig, legs, [upper, lower, paw]) - _units(rig, spec["height"]), -55.0, 50.0)


def _sleeping(rig):
    return SLEEP_KITTEN if "Kitten" in rig.name else SLEEP


def sleep(rig, p=None):
    p = p or _sleeping(rig)
    legs = gallop.legs_of(rig)

    kit.reset(rig)
    for name in TRUNK:
        _put(rig, name, _frame(*p[name]))
    _put(rig, "Neck1", _frame(*p["Neck1"]))
    _ground(rig, legs, ("Spine",))
    # the rump and the chest tipped down (or up) until they rest as the waist does
    for name, bones, sign in (("Hips", ("Hips",), -1.0), ("Chest", BRISKET, 1.0)):
        h, x, r = p[name]

        def tip(by, name=name, h=h, x=x, r=r, sign=sign):
            _put(rig, name, _frame(h, x + sign * by, r))
            if name == "Chest":
                _put(rig, "Neck1", _frame(*p["Neck1"]))
            if name == "Hips":                       # what is carried by the hips moves; the waist is grounded again
                _ground(rig, legs, ("Spine",))

        _bisect(rig, tip, lambda bones=bones: _low(rig, legs, list(bones)) - _units(rig, 0.001), -30.0, 40.0)
    _ground(rig, legs, ("Spine",))
    for _ in range(12):                              # what the tipping left off the floor: the rump's and the chest's skin let down
        down = _low(rig, legs, ["Hips"]) - _units(rig, 0.001)
        _move(rig, "Hips", (0.0, 0.0, -down))
        _move(rig, "Spine", (0.0, 0.0, down))
        _move(rig, "Chest", (0.0, 0.0, -(_low(rig, legs, list(BRISKET)) - _units(rig, 0.001))))
    _ground(rig, legs, TRUNK + ("Neck1",))

    for name in ("Neck2", "Head"):
        pb = rig.pose.bones[name]
        _move(rig, name, (pb.head - pb.parent.head) * (p["neck_short"] - 1.0))
        _put(rig, name, _frame(*p[name]))

    def nod(by):
        for name, share in (("Neck2", 1.0), ("Head", 0.55)):
            h, x, r = p[name]
            _put(rig, name, _frame(h, x + share * by, r))

    _bisect(rig, nod, lambda: _low(rig, legs, ["Head", "Neck2"]) - p["head_rest"] * legs.length, -50.0, 60.0)
    for foot in ("RH", "LH", "RF", "LF"):
        _leg(rig, legs, foot, p)
    _lay_tail(rig, legs, p["tail"])
    lids(rig, p["lids"])
    under = -_low(rig, legs, None)
    if under > _units(rig, 0.0015):
        _move(rig, "Hips", (0.0, 0.0, under))
    _tail_round(rig, TAIL_FLICK)


# ===== the poses between ==========================================================================================

SECONDS = {"Sit": 5.0, "LieDown": 4.8, "Sleep": 7.0, "GetUp": 5.4}
FOX = {
    "seconds": {"Sit": 5.0, "LieDown": fox_rest_plans.DOWN["seconds"], "Sleep": 7.0, "GetUp": fox_rest_plans.UP["seconds"]},
    "stir": 5.0, "flick": 3.0,           # degrees the tip of its brush stirs, sitting, and twitches, asleep: it lies against the hind paw and the nose
    "lids": {"LieDown": (0.8655, 1.0), "GetUp": (0.0455, 0.1455)},          # as SHUTS and OPENS
    # shares shut between which a lid goes from one key to the next: from 22 to 36% a splinter of the lash stands out of the head clear of the eye
    "leap": (0.21, 0.38),
}
RATE = 60
WAYS = {"LieDown": "down", "GetUp": "up"}
SHUTS, OPENS = (0.80, 1.0), (0.05, 0.15)            # shares of LieDown in which the eyes shut, and of GetUp in which they open


def body_of(rig):
    """The rig and its skin as cat_body wants them."""
    skin, bones = kit.Skin(rig), rig.data.bones
    held = np.where(skin.index < len(skin.names), skin.index, 0)          # the slots a point does not use point past the last bone
    parents = [skin.names.index(b.parent.name) if b.parent else -1 for b in bones]
    return cat_body.Body(skin.names, parents, [b.head_local for b in bones], skin.co[:, :3], held, skin.weight)


def taken(rig, body):
    """The pose the rig is in now, as numbers."""
    kit.update()
    bones = [rig.pose.bones[name] for name in body.names]
    turns = [np.array((pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3().normalized()) for pb in bones]
    return cat_body.Pose.of(body, turns, [pb.head for pb in bones])


def wear(rig, pose, shut=0.0):
    """Pose the rig, its eyelids `shut` of the way."""
    placed = {}
    for name in pose.body.names:
        matrix = (Matrix(pose.turn(name).tolist()) @ rig.data.bones[name].matrix_local.to_3x3()).to_4x4()
        matrix.translation = pose.at(name)
        placed[name] = matrix
    for pb in rig.pose.bones:
        rest, now = pb.bone.matrix_local, placed[pb.name]
        if pb.parent:
            rest, now = pb.parent.bone.matrix_local.inverted() @ rest, placed[pb.parent.name].inverted() @ now
        basis = rest.inverted() @ now
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion, pb.location, pb.scale = basis.to_quaternion(), basis.to_translation(), (1, 1, 1)
    lids(rig, shut)


def standing(rig):
    """Idle's first pose."""
    kit.reset(rig)
    for name, (turn, place) in kit.clip_pose(rig, "Idle", 0.0).items():
        rig.pose.bones[name].rotation_quaternion, rig.pose.bones[name].location = turn, place


def _fox_ways(rig):
    """{clip: the Moves that make it} of the fox."""
    standing(rig)
    stand = taken(rig, body_of(rig))
    kit.reset(rig)
    ends = fox_rest_ends.ends(stand)
    return {clip: moves.Moves(stand.body, ends, fox_rest_plans.PLANS[way], way) for clip, way in WAYS.items()}


def ways(key, rig):
    """{clip: the Moves that make it} of one cat."""
    body, plan, ends = body_of(rig), plan_of(key), {}
    for name, make in (("sit", sit), ("sleep", sleep), ("stand", standing)):
        make(rig)
        ends[name] = taken(rig, body)
    kit.reset(rig)
    ends["sleep"] = moves.laid(ends["sleep"], plan)
    return {clip: moves.Moves(body, ends, plan, way) for clip, way in WAYS.items()}


# ===== the clips ==================================================================================================

def _lid_share(clip, t, lids, leap=None):
    """How far shut the lids are. `leap` (from, to): shares no key has; the way before and after them is drawn out to fill the time."""
    start, end = lids[clip]
    share = gallop.smooth((t - start) / (end - start))
    share = share if clip == "LieDown" else 1.0 - share
    if leap is None:
        return share
    low, high = leap
    kept = 1.0 - (high - low)
    return share * kept + (high - low if share * kept > low else 0.0)


def _breathe(rig, rise):
    """The ribs up by `rise` (metres); the paws and the head stay where they are."""
    by = _units(rig, rise)
    _move(rig, "Chest", (0.0, 0.0, by))
    for name in ("FrontUpper_L", "FrontUpper_R", "Neck1"):
        _move(rig, name, (0.0, 0.0, -by))


def _flick(t, at, width=0.035):
    return clips_wild.pulse(t, at, width)


def sit_loop(rig, pose, t, stir=TAIL_STIR):
    wear(rig, pose)
    _breathe(rig, 0.012 * pose.body.leg * (0.5 - 0.5 * math.cos(6 * math.pi * t)))
    for name, share, lag in (("Tail2", 3.0, 0.0), ("Tail3", stir - 3.0, 0.9)):      # the tip of the tail stirs on the floor
        kit.turn(rig, name, z=share * math.sin(2 * math.pi * t - lag) * math.sin(math.pi * t) ** 2)
    kit.turn(rig, "Head", z=3.0 * math.sin(2 * math.pi * t))
    kit.turn(rig, "Ear_R", z=-18.0 * _flick(t, 0.62))


def sleep_loop(rig, pose, t, flick=TAIL_FLICK):
    wear(rig, pose, 1.0)
    _breathe(rig, 0.018 * pose.body.leg * (0.5 - 0.5 * math.cos(4 * math.pi * t)))
    kit.turn(rig, "Ear_L", x=16.0 * _flick(t, 0.60))
    kit.turn(rig, "Tail3", z=flick * _flick(t, 0.64, 0.06))


def add(key, rig):
    """Key the resting clips of a cat or the fox after its Idle and Walk (any other animal is left as it was)."""
    if key == "fox":
        _key(rig, _fox_ways(rig), FOX["seconds"], FOX["stir"], FOX["flick"], FOX["lids"], FOX["leap"])
    elif key.startswith("cat_"):
        _key(rig, ways(key, rig), SECONDS, TAIL_STIR, TAIL_FLICK, {"LieDown": SHUTS, "GetUp": OPENS})


def _key(rig, made, lasting, stir, flick, lids, leap=None):
    """Key the four clips: `made` {clip: the Moves of LieDown and of GetUp}, `lasting` {clip: seconds}, how far the tail stirs and twitches in degrees,
    `lids` {clip: the shares of it in which they move}, `leap` as _lid_share takes it."""
    down = made["LieDown"]
    loops = {"Sit": (functools.partial(sit_loop, stir=stir), down.pose(0.0)), "Sleep": (functools.partial(sleep_loop, flick=flick), down.pose(down.seconds))}
    for name, seconds in lasting.items():
        if name in loops:
            loop, pose = loops[name]
            kit.key_clip(rig, name, lambda r, t, loop=loop, pose=pose: loop(r, pose, t), seconds, fps=30, loop=True)
        else:
            way = made[name]
            kit.key_clip(rig, name, lambda r, t, way=way, name=name: wear(r, way.pose(t * way.seconds), _lid_share(name, t, lids, leap)), seconds, fps=RATE, loop=False)
    kit.quaternions(rig)
