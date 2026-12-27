"""The cats' resting clips on the quadruped rig: Sit (upright, tail round the left side), LieDown (from Sit to the curl), Sleep (curled on the right
hip, the spine bent in a C, eyes shut) and GetUp (with a stretch, ending on Idle's first pose).

A pose is a small table. The trunk, neck and head are set outright, bone by bone, as (heading, pitch, roll) in degrees: the bone's turn from rest is
a roll about the body's length, then a pitch (positive lowers the front), then a heading about the vertical (positive turns the nose to the cat's
left). Tail and legs are aimed: (heading, elevation) of the way the bone points. Whatever rests on the floor is brought down to it by bisection.
Lengths are shares of the leg (so the kitten and the siamese use the same table), angles degrees. LieDown and GetUp run smooth curves through a few
such poses.
"""

import math

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

import clip_gallop as gallop
import clip_kit as kit
import clips_wild

TRUNK = ("Hips", "Spine", "Chest")
TAIL_STIR = 14.0                         # degrees the tip of a sitting cat's tail stirs either way
TAIL_FLICK = 9.0                         # and a sleeper's twitches
BRISKET = ("Chest", "Neck1")             # the foot of the neck is the front of the chest's skin
TAIL = ("Tail1", "Tail2", "Tail3")
FRONT = ("LF", "RF")
HIND = ("LH", "RH")

SIT = {
    "hips": -48.0, "spine": -64.0, "chest": -72.0,      # pitch of each, nose up: an upright, rounded back
    "short": 0.86,                          # the trunk drawn together: each joint this share of its rest distance
    "neck": (-34.0, -20.0), "head": 4.0,    # pitch from rest
    "front_in": 2.7,                        # cm: how far from the middle each forepaw stands
    "shoulder_height": 1.0,                 # of its rest height: the shoulder slides back along the chest to it (no elbow to bend)
    "hock_behind": 0.25, "hock_up": 0.07,   # of the leg: the hock behind the forepaw's ankle and above the floor
    "shoulder_in": 0.06, "shoulder_back": 0.1,        # of the leg: the tops of the forelegs sunk into the chest, so that no point of them stands out
    "tuck": 0.2,                           # of the leg: the shank drawn up into the folded thigh, closing the slit between them
    "knee_up": 0.3, "haunch_down": 0.15, "haunch_y": 0.0,
    "hind_out": 0.16, "knee_out": 0.65,     # the hock out from its rest place; how far the knee points out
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
    """Both eyelids `shut` of the way, as the site blinks them: the manifest's turn about +X with the slide along +Y in the second half of it."""
    if "eyelid_turn" not in rig:
        raise ValueError(f"{rig.name} has no eyelid values")
    slide = min(1.0, max(0.0, 2.0 * shut - 1.0))
    for name in ("eyelid_l", "eyelid_r"):
        turn = Matrix.Rotation(math.radians(rig["eyelid_turn"] * shut), 4, "X")
        rig.pose.bones[name].matrix_basis = Matrix.Translation((0.0, rig["eyelid_shift"] * slide, 0.0)) @ turn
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
        _lift(rig, ("Tail2",), angle, (0.0, 0.0, 1.0))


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


def _tail_past_legs(rig, poses, reach):
    """Swing the tail, by an amount smoothed over the clip, wherever it would pass through a hind leg; all to the one side that needs the least."""
    needs = {}
    for sign in (1.0, -1.0):
        found = []
        for pose in poses:
            _wear(rig, pose)
            angle = _clear_of_legs(rig, sign)
            if angle is None:
                break
            found.append(abs(angle))
        else:
            needs[sign] = found
    if not needs:
        raise ValueError(f"{rig.name}: the tail passes through a hind leg whichever way it is swung")
    sign = min(needs, key=lambda s_: sum(needs[s_]))
    if not any(needs[sign]):
        return
    for k, angle in enumerate(_smoothed(needs[sign], reach)):
        if angle > 0.0:
            _wear(rig, poses[k])
            _swing_tail(rig, sign * angle)
            poses[k] = _pose_of(rig)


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
    shoulder = bones["FrontUpper_L"].head_local.z * p["shoulder_height"]
    kit.reset(rig)
    for name in TRUNK:
        if name != "Hips":
            _draw_in(rig, name, p["short"])
        _put(rig, name, _frame(0.0, p[name.lower()], 0.0))
    _ground(rig, legs, ("Hips",))
    # the shoulders let down, back along the chest (straight down would take the tops of the legs out of its front)
    lean = math.tan(math.radians(-p["chest"]))
    for foot in FRONT:
        upper = legs.feet[foot]["chain"][0]
        drop = rig.pose.bones[upper].head.z - shoulder
        side = 1.0 if foot == "LF" else -1.0
        _move(rig, upper, (-side * p["shoulder_in"] * legs.length, drop / lean + p["shoulder_back"] * legs.length, -drop))

    for foot in FRONT:
        upper, lower, paw = legs.feet[foot]["chain"]
        side = 1.0 if foot == "LF" else -1.0
        top = rig.pose.bones[upper].head
        ankle = legs.feet[foot]["ankle"].copy()
        ankle.x = side * p["front_in"] / 3.7 * abs(ankle.x)
        ankle.y = top.y - (legs.feet[foot]["top"].y - legs.feet[foot]["ankle"].y)          # the leg stands as it does at rest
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


def sleep(rig, p=SLEEP):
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


POSES = {"Sit": sit, "Sleep": sleep}


# ===== the poses between ==========================================================================================
# LieDown and GetUp run through a few key poses: each is solved once, whole, and smooth curves run between them. On top of the curves only the planted
# paws are held, and what would dip under the floor is raised by amounts smoothed over the whole clip.

# chest down on all of the belly, forelegs out before it, hocks flat beside: the way into the curl and out of it
SPHINX = {
    "Hips": (0.0, 0.0, 0.0), "Spine": (0.0, 0.0, 0.0), "Chest": (0.0, -2.0, 0.0),
    "Neck1": (0.0, -14.0, 0.0), "Neck2": (0.0, -6.0, 0.0), "Head": (0.0, 2.0, 0.0),
    "LH": {"upper": (22.0, None), "lower": (-184.0, -5.0), "foot": (4.0, -68.0), "height": 0.0, "slide": 0.0},
    "RH": {"upper": (-22.0, None), "lower": (-176.0, -5.0), "foot": (-4.0, -68.0), "height": 0.0, "slide": 0.0},
    "LF": {"upper": (4.0, None), "lower": (2.0, -6.0), "foot": (0.0, -68.0), "height": 0.0, "slide": 0.14},
    "RF": {"upper": (-4.0, None), "lower": (-2.0, -6.0), "foot": (0.0, -68.0), "height": 0.0, "slide": 0.14},
    "tail": ((166.0, None), (132.0, None), (98.0, None)),
    "neck_short": 1.0, "head_rest": 0.72, "lids": 0.0,
}


def _between(a, b, share, **more):
    """A lying table `share` of the way from a to b."""
    def mix(x, y):
        if isinstance(x, dict):
            return {k: mix(x[k], y[k]) for k in x}
        if isinstance(x, (tuple, list)):
            return tuple(mix(i, j) for i, j in zip(x, y))
        if x is None or y is None:
            return None
        return x + (y - x) * share

    return {**mix(a, b), **more}


# standing poses: pitches (positive lowers the front), the hips' height and each pair of paws' places ahead of their own (shares of the leg)
STANDING = {
    "crouch": {"pitch": (4.0, 2.0, 0.0), "drop": 0.30, "front": 0.20, "hind": 0.0, "neck": (-6.0, 0.0), "head": 0.0,
               "tail": ((180.0, 22.0), (180.0, 8.0), (180.0, 14.0))},
    "bow": {"pitch": (17.0, 9.0, 4.0), "drop": 0.06, "front": 0.50, "hind": -0.04, "neck": (-30.0, -14.0), "head": -6.0,
            "tail": ((180.0, 48.0), (180.0, 74.0), (180.0, 96.0))},
    "arch": {"pitch": (-4.0, -2.0, 4.0), "drop": 0.02, "front": 0.12, "hind": -0.08, "neck": (2.0, 2.0), "head": 4.0,
             "tail": ((180.0, 40.0), (180.0, 64.0), (180.0, 88.0))},
}


def standing(rig, p):
    legs = gallop.legs_of(rig)
    kit.reset(rig)
    for name, pitch in zip(TRUNK, p["pitch"]):
        _put(rig, name, _frame(0.0, pitch, 0.0))
    _move(rig, "Hips", (0.0, 0.0, -p["drop"] * legs.length))
    for foot in FRONT + HIND:
        upper, lower, paw = legs.feet[foot]["chain"]
        info = legs.feet[foot]
        ahead = p["front"] if foot in FRONT else p["hind"]
        target = info["ankle"] + Vector((0.0, -ahead * legs.length, 0.0))
        if foot in FRONT:                        # a straight leg with no elbow: the shoulder rides where the leg reaches from
            top = rig.pose.bones[upper].head.copy()
            span = 0.995 * info["bones"]
            flat = Vector((target.x - top.x, target.y - top.y, 0.0)).length
            wanted = target.z + math.sqrt(max(0.0, span * span - flat * flat))
            _move(rig, upper, (0.0, 0.0, min(0.0, wanted - top.z)))
        kit.plant(rig, upper, lower, paw, target, pole=(0.0, -1.0, 0.0))   # both middle joints forward, as at rest
    _put(rig, "Neck1", _frame(0.0, p["neck"][0], 0.0))
    _put(rig, "Neck2", _frame(0.0, p["neck"][1], 0.0))
    _put(rig, "Head", _frame(0.0, p["head"], 0.0))
    for name, way in zip(TAIL, p["tail"]):
        _aim(rig, name, _way(*way))


def _pose_of(rig):
    return {pb.name: (pb.matrix_basis.to_quaternion(), pb.matrix_basis.to_translation()) for pb in rig.pose.bones}


def _wear(rig, pose):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion, pb.location = pose[pb.name]
        pb.scale = (1, 1, 1)
    kit.update()


def _paws(rig, legs):
    """{foot: (where the paw's joint is, how the paw is turned)} now."""
    return {foot: (rig.pose.bones[legs.feet[foot]["chain"][2]].head.copy(), rig.pose.bones[legs.feet[foot]["chain"][2]].matrix.to_quaternion())
            for foot in FRONT + HIND}


def _tangents(times, values):
    """The speed through each key: none at the ends, at a turn or beside a hold; else the gentler of the two sides' mean."""
    out = [0.0] * len(values)
    for i in range(1, len(values) - 1):
        a = (values[i] - values[i - 1]) / (times[i] - times[i - 1])
        b = (values[i + 1] - values[i]) / (times[i + 1] - times[i])
        if a * b > 0.0:
            out[i] = 2.0 * a * b / (a + b)
    return out


class _Curve:
    """A smooth curve through (time, number) keys that never overshoots them."""

    def __init__(self, times, values):
        self.times, self.values, self.speeds = times, values, _tangents(times, values)

    def __call__(self, t):
        times = self.times
        i = 0
        while i < len(times) - 2 and t > times[i + 1]:
            i += 1
        span = times[i + 1] - times[i]
        u = min(1.0, max(0.0, (t - times[i]) / span))
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * self.values[i] + (u3 - 2 * u2 + u) * span * self.speeds[i]
                + (3 * u2 - 2 * u3) * self.values[i + 1] + (u3 - u2) * span * self.speeds[i + 1])


def _curves(times, vectors):
    return [_Curve(times, [v[c] for v in vectors]) for c in range(len(vectors[0]))]


def _continuous(quats):
    out = [quats[0].copy()]
    for q in quats[1:]:
        q = q.copy()
        if q.dot(out[-1]) < 0.0:
            q.negate()
        out.append(q)
    return out


class _Path:
    """The curves of one clip through its key poses: every bone, and each paw's place."""

    def __init__(self, keys):
        times = [k[0] for k in keys]
        self.bones = {name: (_curves(times, _continuous([k[1][name][0] for k in keys])), _curves(times, [k[1][name][1] for k in keys]))
                      for name in keys[0][1]}
        self.paws = {foot: (_curves(times, [k[2][foot][0] for k in keys]), _curves(times, _continuous([k[2][foot][1] for k in keys])))
                     for foot in FRONT + HIND}

    def pose(self, t, later):
        """The bones at t; later(name) says how far behind the clock a bone runs."""
        out = {}
        for name, (turn, place) in self.bones.items():
            at = later(name, t)
            out[name] = (Quaternion([c(at) for c in turn]).normalized(), Vector([c(at) for c in place]))
        return out

    def paw(self, foot, t):
        place, turn = self.paws[foot]
        return Vector([c(t) for c in place]), Quaternion([c(t) for c in turn]).normalized()


def _ramp(t, keys):
    """1 or 0 by (time, value) keys, eased between them."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            return va + (vb - va) * gallop.smooth((t - a) / (b - a))
    return keys[-1][1]


def _pin(rig, legs, foot, place, turn, weight):
    """Turn the paw as its own curve has it (the three bones' curves together can spin it a whole turn on the way) and hold it at `place` by `weight`:
    the whole leg swings about its top and lengthens or draws in there, so that its bend is kept."""
    upper, _, paw = legs.feet[foot]["chain"]
    top, end = rig.pose.bones[upper], rig.pose.bones[paw]
    if weight > 0.0:
        head = top.head.copy()
        now = end.head - head
        want = end.head.lerp(place, weight) - head
        swing = now.rotation_difference(want).to_matrix().to_4x4()
        at = Matrix.Translation(head)
        top.matrix = at @ swing @ at.inverted() @ top.matrix
        kit.update()
        _move(rig, upper, want.normalized() * (want.length - (end.head - top.head).length))
    held = turn.to_matrix().to_4x4()
    held.translation = end.head.copy()
    end.matrix = held
    end.scale = (1, 1, 1)
    kit.update()


def _smoothed(values, reach):
    """No value lower than it was and none far from its neighbours; nothing at the two ends, which are poses of their own."""
    n = len(values)
    peaks = [max(values[max(0, i - reach):i + reach + 1]) for i in range(n)]
    for _ in range(2):
        peaks = [sum(peaks[min(n - 1, max(0, j))] for j in range(i - reach // 2, i + reach // 2 + 1)) / (2 * (reach // 2) + 1) for i in range(n)]
    return [v * gallop.smooth(min(1.0, i / reach, (n - 1 - i) / reach)) for i, v in enumerate(peaks)]


def _lift(rig, bones, angle, axis):
    pb = rig.pose.bones[bones[0]]
    at = Matrix.Translation(pb.head.copy())
    pb.matrix = at @ Matrix.Rotation(angle, 4, axis) @ at.inverted() @ pb.matrix
    kit.update()


def _lift_needed(rig, legs, pose, bones, axis):
    """The smallest turn of the chain about `axis` (radians, up to 1.2) that brings it out of the floor."""
    low, high = 0.0, 1.2
    for _ in range(9):
        middle = (low + high) / 2
        _wear(rig, pose)
        _lift(rig, bones, middle, axis)
        low, high = (middle, high) if _low(rig, legs, list(bones)) < -_units(rig, 0.0005) else (low, middle)
    return high


def _clear(rig, legs, poses, bones, reach):
    """Turn the chain up, about the level axis square to it, by a smoothed amount in every pose where it would be under the floor."""
    needed, axes = [], []
    for pose in poses:
        _wear(rig, pose)
        head = rig.pose.bones[bones[0]].head
        along = rig.pose.bones[bones[-1]].tail - head
        axis = along.cross(Vector((0.0, 0.0, 1.0)))
        axes.append(axis.normalized() if axis.length > 1e-6 else Vector((1.0, 0.0, 0.0)))
        angle = 0.0
        if _low(rig, legs, list(bones)) < -_units(rig, 0.001):
            angle = _lift_needed(rig, legs, pose, bones, axes[-1])
        needed.append(angle)
    if not any(needed):
        return
    for k, angle in enumerate(_smoothed(needed, reach)):
        if angle > 0.0:
            _wear(rig, poses[k])
            _lift(rig, bones, angle, axes[k])
            poses[k] = _pose_of(rig)


def _level(rig, legs, poses, chain, reach):
    """Raise the leg where it would be under the floor, and let it down while nothing of the cat touches, each by a height smoothed over the clip."""
    upper, up, hover = chain[0], [], []
    for pose in poses:
        _wear(rig, pose)
        up.append(max(0.0, -_low(rig, legs, list(chain))))
        hover.append(max(0.0, legs.skin.lowest()))
    up, hover = _smoothed(up, reach), _smoothed(hover, reach)
    for k, pose in enumerate(poses):
        _wear(rig, pose)
        down = min(_units(rig, hover[k]), max(0.0, _low(rig, legs, list(chain))))
        _move(rig, upper, (0.0, 0.0, up[k] - down))
        poses[k] = _pose_of(rig)


# ===== the clips ==================================================================================================

SECONDS = {"Sit": 5.0, "LieDown": 3.8, "Sleep": 7.0, "GetUp": 4.8}
RATE = 60
_MADE = {}


def _key_pose(rig, legs, make):
    make()
    return _pose_of(rig), _paws(rig, legs)


def _keys(rig):
    """The key poses of one rig, solved once: {name: (pose, paws)}."""
    at = (rig.name, rig.as_pointer())
    if at not in _MADE:
        legs = gallop.legs_of(rig)
        idle = kit.clip_pose(rig, "Idle", 0.0)

        def stood():
            _wear(rig, idle)

        sleeping = SLEEP
        made = {
            "stand": _key_pose(rig, legs, stood),
            "sit": _key_pose(rig, legs, lambda: sit(rig)),
            "sphinx": _key_pose(rig, legs, lambda: sleep(rig, SPHINX)),
            "settle": _key_pose(rig, legs, lambda: sleep(rig, _between(SPHINX, sleeping, 0.45, head_rest=0.62, lids=0.0))),
            "curled": _key_pose(rig, legs, lambda: sleep(rig, _between(SPHINX, sleeping, 0.92, head_rest=0.42, lids=0.0))),
            "sleep": _key_pose(rig, legs, lambda: sleep(rig, sleeping)),
            "waking": _key_pose(rig, legs, lambda: sleep(rig, dict(sleeping, head_rest=0.55, lids=0.0))),
            "uncurling": _key_pose(rig, legs, lambda: sleep(rig, _between(SPHINX, sleeping, 0.5, head_rest=0.72, lids=0.0))),
        }
        for name, table in STANDING.items():
            made[name] = _key_pose(rig, legs, lambda table=table: standing(rig, table))
        kit.reset(rig)
        _MADE[at] = made
    return _MADE[at]


# per clip: (share of the clip, key pose, paws taken from that key pose or from an earlier one they stand on)
PLAN = {
    "LieDown": {
        "keys": ((0.0, "sit"), (0.24, "crouch"), (0.45, "sphinx"), (0.66, "settle"), (0.84, "curled"), (1.0, "sleep")),
        # which paws are held to their curve, and when
        "pin": {"LH": ((0.0, 1.0), (0.14, 1.0), (0.30, 0.0)), "RH": ((0.0, 1.0), (0.14, 1.0), (0.30, 0.0)),
                "LF": ((0.0, 1.0), (0.45, 1.0), (0.54, 0.0)), "RF": ((0.0, 1.0), (0.45, 1.0), (0.54, 0.0))},
        "step": {"LF": ((0.04, 0.22), (0.27, 0.43)), "RF": ((0.12, 0.30), (0.31, 0.45))},
    },
    "GetUp": {
        "keys": ((0.0, "sleep"), (0.15, "waking"), (0.31, "uncurling"), (0.45, "sphinx"), (0.60, "crouch"), (0.74, "bow"), (0.88, "arch"), (1.0, "stand")),
        "pin": {"LH": ((0.0, 0.0), (0.33, 0.0), (0.47, 1.0)), "RH": ((0.0, 0.0), (0.33, 0.0), (0.47, 1.0)),
                "LF": ((0.0, 0.0), (0.37, 0.0), (0.45, 1.0)), "RF": ((0.0, 0.0), (0.37, 0.0), (0.45, 1.0))},
        "step": {"LF": ((0.62, 0.73), (0.80, 0.90)), "RF": ((0.66, 0.74), (0.86, 0.96)), "LH": ((0.84, 0.93),), "RH": ((0.90, 0.99),)},
    },
}
STEP_HEIGHT = 0.09          # of the leg: how high a paw is carried in a step


def _later(clip):
    """How far behind the clock a bone runs: in lying down the head comes down last, in getting up it lifts first."""
    def at(name, when):
        ease = math.sin(math.pi * when) ** 2
        if name.startswith("Tail"):
            return when - 0.035 * ease * int(name[-1])
        if name.startswith(("Neck", "Head", "Ear")):
            return when + (-0.04 if clip == "LieDown" else 0.035) * ease
        return when

    return at


def _lid_share(clip, t):
    if clip == "LieDown":
        return gallop.smooth((t - 0.80) / 0.20)
    return 1.0 - gallop.smooth((t - 0.05) / 0.10)


def _hold_paws(rig, legs, path, clip, t):
    """The paws the plan holds at t, each on its curve and lifted while it steps."""
    plan = PLAN[clip]
    for foot in FRONT + HIND:
        place, turn = path.paw(foot, t)
        for a, b in plan["step"].get(foot, ()):
            if a < t < b:
                place.z += STEP_HEIGHT * legs.length * math.sin(math.pi * (t - a) / (b - a)) ** 2
        _pin(rig, legs, foot, place, turn, _ramp(t, plan["pin"][foot]))


def moving(rig, clip):
    """[pose] of a one-shot, a pose for every key at RATE."""
    legs = gallop.legs_of(rig)
    keys, plan = _keys(rig), PLAN[clip]
    path = _Path([(t, *keys[name]) for t, name in plan["keys"]])
    count = round(SECONDS[clip] * RATE)
    later = _later(clip)
    poses = []
    for i in range(count + 1):
        t = i / count
        _wear(rig, path.pose(t, later))
        poses.append(_pose_of(rig))
    # the trunk on the floor where it lies: never under it, by a height smoothed over the clip
    reach = 12
    needed = []
    for pose in poses:
        _wear(rig, pose)
        needed.append(max(0.0, -_low(rig, legs, list(TRUNK) + ["Neck1", "Head", "Neck2"])))
    for k, up in enumerate(_smoothed(needed, reach)):
        _wear(rig, poses[k])
        _move(rig, "Hips", (0.0, 0.0, up))
        _hold_paws(rig, legs, path, clip, k / count)
        lids(rig, _lid_share(clip, k / count))
        poses[k] = _pose_of(rig)
    for foot in FRONT + HIND:
        _level(rig, legs, poses, legs.feet[foot]["chain"], reach)
    for i in (2, 1, 0):
        _clear(rig, legs, poses, TAIL[i:], reach)
    _tail_past_legs(rig, poses, reach)
    return poses


def _breathe(rig, rise):
    """The ribs up by `rise` (metres); the paws and the head stay where they are."""
    by = _units(rig, rise)
    _move(rig, "Chest", (0.0, 0.0, by))
    for name in ("FrontUpper_L", "FrontUpper_R", "Neck1"):
        _move(rig, name, (0.0, 0.0, -by))


def _flick(t, at, width=0.035):
    return clips_wild.pulse(t, at, width)


def sit_loop(rig, t):
    legs = gallop.legs_of(rig)
    _wear(rig, _keys(rig)["sit"][0])
    _breathe(rig, 0.012 * legs.length * (0.5 - 0.5 * math.cos(6 * math.pi * t)))
    for name, share, lag in (("Tail2", 3.0, 0.0), ("Tail3", TAIL_STIR - 3.0, 0.9)):      # the tip of the tail stirs on the floor
        kit.turn(rig, name, z=share * math.sin(2 * math.pi * t - lag) * math.sin(math.pi * t) ** 2)
    kit.turn(rig, "Head", z=3.0 * math.sin(2 * math.pi * t))
    kit.turn(rig, "Ear_R", z=-18.0 * _flick(t, 0.62))


def sleep_loop(rig, t):
    legs = gallop.legs_of(rig)
    _wear(rig, _keys(rig)["sleep"][0])
    _breathe(rig, 0.018 * legs.length * (0.5 - 0.5 * math.cos(4 * math.pi * t)))
    kit.turn(rig, "Ear_L", x=16.0 * _flick(t, 0.60))
    kit.turn(rig, "Tail3", z=TAIL_FLICK * _flick(t, 0.64, 0.06))


def add(key, rig):
    """Key a cat's resting clips after its Idle and Walk (an animal that is no cat is left as it was)."""
    if not key.startswith("cat_"):
        return
    _keys(rig)
    made = {clip: moving(rig, clip) for clip in PLAN}
    for name in ("Sit", "LieDown", "Sleep", "GetUp"):
        if name in made:
            poses = made[name]
            kit.key_clip(rig, name, lambda r, t, poses=poses: _wear(r, poses[round(t * (len(poses) - 1))]), SECONDS[name], fps=RATE, loop=False)
        else:
            loop = sit_loop if name == "Sit" else sleep_loop
            kit.key_clip(rig, name, loop, SECONDS[name], fps=30, loop=True)
    kit.quaternions(rig)
