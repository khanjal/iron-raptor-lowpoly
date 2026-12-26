"""The hand of the people kit: a palm with a knuckle line, four fingers and a thumb, each finger three segments weighted to the skeleton's own finger
joints, and the hand poses those joints can hold (wave, point, fist, thumbs-up, Vulcan salute, a grip). A glove is the same hand a little larger.

The joint positions are art/data/ual_skeleton.json's; the T-pose hand is palm down, its width along y (the thumb at the front, -y)."""

import json
import math
from pathlib import Path

from mathutils import Quaternion, Vector

from fresh_mesh import ellipse

SKELETON = json.loads((Path(__file__).resolve().parents[1] / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))
BONES = {bone["name"]: bone for bone in SKELETON["bones"]}
FINGERS = ("index", "middle", "ring", "pinky")
DIGITS = ("thumb", *FINGERS)
# half thickness at the base and at the tip
RADIUS = {"thumb": (.0230, .0150), "index": (.0147, .0112), "middle": (.0152, .0115), "ring": (.0145, .0110), "pinky": (.0131, .0102)}
CURL = (0.0, -.003, -.009, -.017)          # the rest mesh droops a little, so an idle hand is not a rake
TUCK = (0.0, .010, .022, .032)             # and its thumb lies closer to the hand than the joints do
THUMB_SHORT = .05                          # the thumb's mesh ends this far from its last joint to the skeleton's leaf
FINGER_SHORT = .55                         # and a finger's this far
SPREAD = {"index": -.005, "middle": -.001, "ring": .007, "pinky": .010}     # the meshes stand a little further apart than the joints
KNUCKLE = 1.22                             # the thumb's middle joint stands out by this
ACROSS, UP, ALONG = (0, 1, 0), (0, 0, 1), (1, 0, 0)


def joints(digit, sgn):
    """The four points of a digit of one hand: its three joints and its tip."""
    side = "l" if sgn > 0 else "r"
    points = [Vector(BONES[f"{digit}_0{n}_l"]["head"]) for n in (1, 2, 3)]
    points.append(Vector(BONES[f"{digit}_04_leaf_l"]["head"]))
    return [Vector((sgn * p.x, p.y, p.z)) for p in points], [f"{digit}_0{n}_{side}" for n in (1, 2, 3)]


def digit_mesh(f, digit, sgn, colour, thick):
    """One finger or the thumb: a four-sided tube with a ring at each joint and a blunt tip."""
    points, bones = joints(digit, sgn)
    base, tip = RADIUS[digit]
    if digit == "thumb":
        points[3] = points[2].lerp(points[3], THUMB_SHORT)
        points = [p + Vector((0, d, 0)) for p, d in zip(points, TUCK)]
    else:
        points[3] = points[2].lerp(points[3], FINGER_SHORT)
        points = [p + Vector((0, SPREAD[digit], d)) for p, d in zip(points, CURL)]
    start = points[0] + (points[0] - points[1]) * (.12 if digit == "thumb" else .30)          # inside the palm
    path = [start, points[1], points[2], points[3]]
    weights = [{bones[0]: 1.0}, {bones[0]: .5, bones[1]: .5}, {bones[1]: .5, bones[2]: .5}, {bones[2]: 1.0}]
    f.s.part()
    rows = []
    for k, (point, weight) in enumerate(zip(path, weights)):
        along = (path[min(k + 1, 3)] - path[max(k - 1, 0)]).normalized()
        across = along.cross(Vector(UP)).normalized()
        up = across.cross(along).normalized()
        r = (base + (tip - base) * k / 3) * thick[0] * (KNUCKLE if digit == "thumb" and k == 2 else 1.0) + thick[1]
        rows.append([f.s.vert(q, weight) for q in ellipse(point, r, r * .92, 4, across, up)])
    for low, high in zip(rows, rows[1:]):
        for k in range(4):
            f.s.face((low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]), colour)
    f.s.face(rows[-1][::-1], colour)
    if digit == "pinky":                        # the one root that can stand outside a narrow palm
        f.s.face(rows[0], colour)


def web(skin, side, sgn, colour, root, size):
    """The ball of the thumb: a solid from inside the palm (at root) to the thumb's middle joint, weighted to the hand at one end and to the thumb at the
    other, so the thumb grows out of the palm in every pose. size: the radius at the palm and at the joint."""
    points, bones = joints("thumb", sgn)
    start = Vector((sgn * root[0], root[1], root[2]))
    end = points[1] + Vector((0, TUCK[1], 0))
    along = (end - start).normalized()
    across = along.cross(Vector(UP)).normalized()
    up = across.cross(along).normalized()
    ends = ((start, size[0], {f"hand_{side}": 1.0}), (end, size[1], {bones[0]: .5, bones[1]: .5}))
    skin.loft([ellipse(q, r, r * .9, 4, across, up) for q, r, _w in ends], colour, lambda _p, i: ends[i][2])


def hand(f, side, sgn, colour, ease=0.0):
    """A whole hand on a figure; ease > 0 makes it a glove."""
    k = f.factor["forearm"] * (.90 if f.base == "woman" else 1.0)
    # palm: x, centre y, half width, half thickness
    rows = [(.722, .065, .030, .028), (.775, .064, .046, .025), (.832, .068, .053, .019), (.866, .071, .052, .012)]
    rings = [ellipse((sgn * x, y, 1.440), w * (.5 + .5 * k) + ease, t * k + ease, 6, ACROSS, UP, power=.7, turn=0) for x, y, w, t in rows]
    f.s.loft(rings, colour, f"hand_{side}")
    for digit in DIGITS:
        digit_mesh(f, digit, sgn, colour, (k, ease))
    web(f.s, side, sgn, colour, (.752, .055, 1.438), (.024 * k + ease, .022 * k + ease))


# ------------------------------------------------------------------------------------------------ poses
def aim(curl, spread=0.0):
    """A finger segment's direction for the left hand: curled down by curl degrees, turned toward the little finger by spread."""
    c, s = math.radians(curl), math.radians(spread)
    return Vector((math.cos(c) * math.cos(s), math.cos(c) * math.sin(s), -math.sin(c)))


def _bent(direction, degrees):
    """A segment's direction curled down by so many degrees more."""
    way = direction.normalized()
    return aim(math.degrees(math.asin(max(-1.0, min(1.0, -way.z)))) + degrees, math.degrees(math.atan2(way.y, way.x)))


def finger(curls, spread=0.0):
    return [aim(c, spread) for c in curls]


CURLED = (68, 142, 188)
STRAIGHT = (-2, 0, 2)
TUCKED = [Vector((.80, -.05, -.60)), Vector((.45, .75, -.48)), Vector((.15, .98, -.12))]      # the thumb across the curled fingers
# name -> (roll of the hand about the arm in degrees, the three directions of each digit)
POSES = {
    "open": (0, {"thumb": [Vector((.84, -.53, -.10))] * 3, "index": finger(STRAIGHT, -11), "middle": finger(STRAIGHT, -4),
                 "ring": finger(STRAIGHT, 7), "pinky": finger(STRAIGHT, 15)}),
    "point": (0, {"thumb": TUCKED, "index": finger(STRAIGHT), "middle": finger(CURLED), "ring": finger(CURLED), "pinky": finger(CURLED)}),
    "fist": (0, {"thumb": TUCKED, **{name: finger(CURLED) for name in FINGERS}}),
    "thumbs_up": (-90, {"thumb": [Vector((.45, -.89, 0)), Vector((.18, -.98, 0)), Vector((.05, -1.0, 0))],
                        **{name: finger(CURLED) for name in FINGERS}}),
    "vulcan": (0, {"thumb": [Vector((.80, -.60, -.08))] * 3, "index": finger(STRAIGHT, -13), "middle": finger(STRAIGHT, -9),
                   "ring": finger(STRAIGHT, 13), "pinky": finger(STRAIGHT, 17)}),
    "grip": (0, {"thumb": [Vector((.62, -.30, -.72)), Vector((.62, .20, -.76)), Vector((.40, .55, -.73))],
                 **{name: finger((34, 92, 138)) for name in FINGERS}}),
    "rest": (0, {"thumb": [Vector((.50, -.36, .79))] * 3, "index": finger((0, 2, 5), -6), "middle": finger((0, 2, 5), -2),
                 "ring": finger((0, 3, 6), 3), "pinky": finger((0, 3, 6), 8)}),          # flat on something, the fingers barely curved
    "grip_grey": (0, {"thumb": [Vector((.62, -.30, -.72)), Vector((.62, .20, -.76)), Vector((.40, .55, -.73))],      # the Greys' cage hand: the same hold,
                      **{name: finger((42, 78, 146)) for name in FINGERS}}),                                               # its bend shared so no root folds
    "lie_grey": (0, {"thumb": [Vector((.76, -.62, .42)), Vector((.66, -.75, .24)), Vector((.55, -.83, .10))], "index": finger((2, 6, 12), -4),
                     "middle": finger((2, 6, 12), -1), "ring": finger((3, 7, 14), 3), "pinky": finger((4, 9, 16), 7)}),      # flat, lying on a lap
    "relaxed": (0, {"thumb": [Vector((.74, -.62, -.26)), Vector((.76, -.50, -.41)), Vector((.72, -.40, -.56))], "index": finger((12, 32, 48), -3),
                    "middle": finger((15, 37, 55), -1), "ring": finger((18, 42, 62), 3), "pinky": finger((21, 47, 68), 6)}),
}


def turn(pose_bone, rotation):
    """Rotate a pose bone by a rotation given in the rest pose's armature space."""
    rest = pose_bone.bone.matrix_local.to_quaternion()
    pose_bone.rotation_mode = "QUATERNION"
    pose_bone.rotation_quaternion = rest.inverted() @ rotation @ rest


def pose(rig, name):
    """Put both hands of a rig into one of POSES."""
    roll = POSES[name][0]
    for side, sgn in (("l", 1), ("r", -1)):
        turn(rig.pose.bones[f"hand_{side}"], Quaternion((1, 0, 0), math.radians(roll)))
        close(rig, sgn, name)


def close(rig, sgn, name, bend=None):
    """Put the digits of one hand into one of POSES; the hand itself is left as it is. bend: digit -> degrees it is curled further than the pose, (all of it, further beyond the
    knuckle's segment)."""
    for digit, directions in POSES[name][1].items():
        points, bones = joints(digit, sgn)
        reached = Quaternion()
        for n, (start, end, direction, bone) in enumerate(zip(points, points[1:], directions, bones)):
            if bend and digit in bend:
                direction = _bent(direction, bend[digit][0] + (bend[digit][1] if n else 0.0))
            wanted = Vector((sgn * direction.x, direction.y, direction.z)).normalized()
            turned = (end - start).normalized().rotation_difference(wanted)
            turn(rig.pose.bones[bone], reached.inverted() @ turned)
            reached = turned
