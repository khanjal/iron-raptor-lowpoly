"""Which people and aliens can be worn as a VR body: eleven measured points per GLB (docs/assets/briefs/vr.md). Standard library only; the GLB reading is
tests/glbrig.py's.

    python tools/vr_check.py [ids...] [--json PATH]

Positions are meters, glTF axes (+y up, +z forward, +x the model's left)."""
import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import glbrig  # noqa: E402

# Joint names by role, for the people rig (GP_) and the alien rigs (GA_); the first present wins. {s} is l/r for people, {S} is L/R for aliens.
ROLES = {
    "neck": ("neck_01", "Neck"),
    "head": ("Head",),
    "shoulder": ("clavicle_{s}", "Shoulder_{S}"),
    "upper": ("upperarm_{s}", "UpperArm_{S}", "Arm_{S}", "UpperF_{S}"),
    "lower": ("lowerarm_{s}", "Fore_{S}", "LowerF_{S}"),
    "hand": ("hand_{s}", "Hand_{S}", "HandF_{S}"),
    "slot": ("HandSlot_{S}",),
}
EYES = (("Eye_L", "Eye_R"), ("Eye",))
SIDES = ("L", "R")
FINGER = re.compile(r"^(thumb|index|middle|ring|pinky|finger\d)_(\d\d)(_leaf)?_([lr])$", re.IGNORECASE)     # index_01_l and Finger1_01_L

HIDE_CLEARANCE = 0.10        # m: nothing may remain this close to the eye point once the head is hidden
WRIST_TURN = 90              # degrees, both ways
# The share of its distance from the forearm's axis the wrist skin keeps. One joint turning 90 degrees leaves a half-and-half blended ring at 0.707, so
# such a ring just passes; a forearm twist joint that shares the turn does better.
WRIST_KEEP = 0.70
WRIST_MIN_RADIUS = 0.005     # m: nearer the axis than this, a ratio is noise
MIN_FINGERS = 2              # besides the thumb
MIN_MOVING = 2               # joints with skin in a digit
# A front limb that walks is a leg, not an arm (the Crawlers' UpperF/LowerF/HandF): at rest its hand's skin reaches the floor.
LEG_CLEARANCE = 0.15         # m above the model's lowest point; a hand lower than this is a foot
FLOOR = 0.02                 # m: the lowest point's distance from y=0
ORIGIN_OFF = 0.05            # m: how far the origin may be from between the feet
FEET_BAND = 0.05             # m: the points this near the lowest one are the feet
HEIGHT = (0.9, 2.7)          # m; the top is an ordinary ceiling
# A body without foot joints may float: its lowest point up to FLOAT_MAX above the floor, its origin under the head (else the hips or core).
FOOT = re.compile(r"^(foot|ball)_", re.IGNORECASE)
FLOAT_MAX = 0.30             # m
FLOAT_OFF = 0.15             # m, in x and in z
CENTERS = ("Head", "Hips", "pelvis", "Core")
SCALE_OFF = 1e-4
# Finger roots and the fist. Lengths are for an adult's hand (wrist joint to middle knuckle ADULT_KNUCKLE) and scale with the model's.
ADULT_KNUCKLE = 0.11         # m
BEND = (70, 75, 45)          # degrees toward the palm at a digit's first, second and third joint
ROOT_OUT = 0.003             # m: how far a finger's root may stand out of the hand's own surface
OPEN_OUT = 0.0005            # m: an uncapped root ring this far out can be seen into
RING = 0.003                 # m: points this close along the digit are one ring
TIP_GAP = 0.008              # m: a closed fingertip's distance from the palm
TIP_IN = 0.003               # m: and how far it may sink into it
THUMB_GAP = 0.008            # m: the closed thumb's tip segment from the index or middle finger
THUMB_LIE = 0.005            # m: the thumb's segment before the tip from the fingers or palm, past its first third
FIST_CLIP = "Fist"
ARM_LEVEL = 45               # degrees from level
MIRROR_OFF = 0.005           # m
POINTS = ("neck", "eyes", "head_hides", "arms", "wrist_twist", "fingers", "finger_roots", "fist", "grip", "floor_scale", "rest_pose")
ADVICE = ("rest_pose",)
FINGERWORK = {"fingers", "finger_roots", "fist"}             # what the level for hands without fingers may lack


@dataclass
class Rig:
    """One body: a mesh with its joints."""
    parent: dict              # joint -> parent joint (or None)
    at: dict                  # joint -> rest position
    points: list
    shares: list              # per point ((joint, weight), ...)
    faces: list
    groups: list = field(default_factory=list)          # the points of each primitive
    scales: list = field(default_factory=list)          # [x, y, z] scales, not all 1, of the nodes above the skin
    fist: Optional[dict] = None                                   # joint -> skin matrix at the end of the Fist clip, if there is one

    def under(self, root, joint):
        """Whether `joint` is `root` or hangs from it."""
        while joint is not None and joint != root:
            joint = self.parent.get(joint)
        return joint == root

    def weight(self, i, root):
        return sum(w for joint, w in self.shares[i] if self.under(root, joint))

    def held(self, joint):
        return any(j == joint for shares in self.shares for j, _w in shares)

    def subtree(self, root):
        return {j for j in self.parent if self.under(root, j)}

    def lowest(self):
        return min(p[1] for p in self.points)


def result(passed, note, short=None, **measures):
    return {"pass": bool(passed), "note": note, "short": short or ("ok" if passed else "NO"), **measures}


def role(rig, name, side="L"):
    for pattern in ROLES[name]:
        joint = pattern.format(s=side.lower(), S=side)
        if joint in rig.parent:
            return joint
    return None


def under_arms(rig):
    """The joints of both arms: from the upper arm down, or from the lower arm in a pair of hands."""
    joints = set()
    for side in SIDES:
        top = role(rig, "upper", side) or role(rig, "lower", side)
        joints |= rig.subtree(top) if top else set()
    return joints


def walks(rig, hand):
    """Whether the limb ending in `hand` stands on the floor (see LEG_CLEARANCE). Arms with no body and no feet have no floor."""
    arms_only = under_arms(rig)
    if all(j in arms_only for shares in rig.shares for j, _w in shares):
        return False
    subtree = rig.subtree(hand)
    ys = [p[1] for p, shares in zip(rig.points, rig.shares) if any(j in subtree for j, _w in shares)]
    return bool(ys) and min(ys) - rig.lowest() < LEG_CLEARANCE


def arm(rig, side):
    """{role: joint or None} for one side; a walking limb is no arm at all."""
    found = {r: role(rig, r, side) for r in ("shoulder", "upper", "lower", "hand")}
    if found["hand"] and walks(rig, found["hand"]):
        return dict.fromkeys(found)
    return found


def neck(rig):
    n, h = role(rig, "neck"), role(rig, "head")
    if not (n and h):
        return result(False, "no %s joint" % ("neck" if not n else "head"))
    if not rig.under(n, h):
        return result(False, "the neck is not above the head in the chain")
    empty = [j for j in (n, h) if not rig.held(j)]
    return result(not empty, "no skin on " + ", ".join(empty) if empty else "neck and head joints hold skin")


def eye_point(rig):
    for names in EYES:
        if all(n in rig.parent for n in names):
            return tuple(sum(c) / len(names) for c in zip(*(rig.at[n] for n in names)))
    return None


def head_points(rig):
    head = role(rig, "head")
    return {i for i in range(len(rig.points)) if rig.weight(i, head) > 0.5} if head else set()


def eyes(rig):
    point, head = eye_point(rig), role(rig, "head")
    if point is None or head is None:
        return result(False, "no eye joints" if head else "no head joint")
    offset = [round(a - b, 3) for a, b in zip(point, rig.at[head])]
    ys = [rig.points[i][1] for i in head_points(rig)]
    ahead = offset[2] > 0
    level = bool(ys) and min(ys) <= point[1] <= max(ys)
    wrong = "is off the height of" if ahead else "is not ahead of"
    note = "offset from head joint %s" % offset if ahead and level else "eye point %s the head" % wrong
    return result(ahead and level, note, point=[round(c, 3) for c in point], offset=offset)


def segment_distance(p, a, b):
    ab, ap = glbrig.sub(b, a), glbrig.sub(p, a)
    length = glbrig.dot(ab, ab)
    t = max(0.0, min(1.0, glbrig.dot(ap, ab) / length)) if length else 0.0
    return math.dist(p, tuple(a[k] + t * ab[k] for k in range(3)))


def triangle_distance(p, tri):
    """The distance from p to the nearest point of the triangle."""
    a, b, c = tri
    normal = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
    size = glbrig.dot(normal, normal)
    if size:
        off = glbrig.dot(glbrig.sub(p, a), normal) / size
        foot = tuple(p[k] - off * normal[k] for k in range(3))
        inside = all(glbrig.dot(glbrig.cross(glbrig.sub(v, u), glbrig.sub(foot, u)), normal) >= 0 for u, v in ((a, b), (b, c), (c, a)))
        if inside:
            return math.dist(p, foot)
    return min(segment_distance(p, u, v) for u, v in ((a, b), (b, c), (c, a)))


def own_part(rig, head):
    whole = [g for g in rig.groups if g <= head]
    return bool(whole) and set().union(*whole) == head


def head_hides(rig):
    joint, point = role(rig, "head"), eye_point(rig)
    head = head_points(rig)
    if not head or point is None:
        return result(False, "no head skin or eye point")
    how = "own part" if own_part(rig, head) else "by joint"
    arms = {role(rig, r, s) for r in ("shoulder", "upper", "lower", "hand") for s in SIDES} - {None}
    if how == "by joint" and any(rig.under(joint, j) for j in arms):
        return result(False, "arm joints hang below the head")
    left = [f for f in rig.faces if not all(i in head for i in f)]
    near = min((triangle_distance(point, [rig.points[i] for i in f]) for f in left), default=math.inf)
    short = "%.2fm" % near
    ok = near >= HIDE_CLEARANCE
    return result(ok, "%s; nearest remaining face %s from the eyes" % (how, short), short if ok else "NO " + short, how=how, clearance=round(near, 3))


def arms(rig):
    notes, missing = [], []
    for side in SIDES:
        found = arm(rig, side)
        if role(rig, "hand", side) and not found["hand"]:
            notes.append("front limb %s walks" % side)
        chain = [found[r] for r in ("upper", "lower", "hand")]
        missing += ["%s %s" % (r, side) for r in ("upper", "lower", "hand") if not found[r]]
        if all(chain) and not (rig.under(chain[0], chain[1]) and rig.under(chain[1], chain[2])):
            missing.append("chain " + side)
        if not found["shoulder"]:
            notes.append("no shoulder %s (optional)" % side)
        elif found["upper"] and not rig.under(found["shoulder"], found["upper"]):
            missing.append("chain " + side)
    note = "; ".join((["missing " + ", ".join(missing)] if missing else []) + notes) or "shoulder to hand on both sides"
    return result(not missing, note, missing=missing)


def turned(point, origin, axis, angle):
    """`point` turned by `angle` radians about the line through origin along the unit vector `axis`."""
    v = glbrig.sub(point, origin)
    cos, sin = math.cos(angle), math.sin(angle)
    side, along = glbrig.cross(axis, v), glbrig.dot(axis, v) * (1 - cos)
    return tuple(origin[k] + v[k] * cos + side[k] * sin + axis[k] * along for k in range(3))


def from_axis(point, origin, axis):
    v = glbrig.sub(point, origin)
    along = glbrig.dot(v, axis)
    return math.sqrt(max(0.0, glbrig.dot(v, v) - along * along))


def spans(rig, hand_w, fore_w):
    """What joins hand and forearm: the blended points, and the edges of triangles that have skin of both."""
    blended = {i for i in hand_w if hand_w[i] > 0 and fore_w[i] > 0}
    edges = set()
    for f in rig.faces:
        if any(hand_w[i] > 0 for i in f) and any(fore_w[i] > 0 for i in f):
            edges |= {tuple(sorted(e)) for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
    return blended, edges


def kept(rig, hand_w, joined, origin, axis):
    """The least share of its distance from the axis any blended point or edge middle keeps, the hand turned WRIST_TURN both ways."""
    blended, edges = joined
    pairs = [(i, i) for i in blended] + sorted(edges)
    least = 1.0
    for sign in (1, -1):
        angle = math.radians(sign * WRIST_TURN)

        def moved(i):
            p, w = rig.points[i], hand_w[i]
            t = turned(p, origin, axis, angle)
            return tuple(p[k] * (1 - w) + t[k] * w for k in range(3))

        for a, b in pairs:
            rest = from_axis(tuple((x + y) / 2 for x, y in zip(rig.points[a], rig.points[b])), origin, axis)
            if rest >= WRIST_MIN_RADIUS:
                after = from_axis(tuple((x + y) / 2 for x, y in zip(moved(a), moved(b))), origin, axis)
                least = min(least, after / rest)
    return least


def wrist_side(rig, side):
    """(passed, short note) for one wrist."""
    found = arm(rig, side)
    hand, lower = found["hand"], found["lower"]
    if not (hand and lower):
        return False, "no hand joint"
    origin = rig.at[hand]
    line = glbrig.sub(origin, rig.at[lower])
    length = math.sqrt(glbrig.dot(line, line))
    axis = tuple(c / length for c in line)
    points = range(len(rig.points))
    hand_w = {i: rig.weight(i, hand) for i in points}
    fore_w = {i: rig.weight(i, lower) - hand_w[i] for i in points}
    joined = spans(rig, hand_w, fore_w)
    if joined[0] or joined[1]:
        share = kept(rig, hand_w, joined, origin, axis)
        return share >= WRIST_KEEP, "keeps %.2f" % share
    return inside_cuff(rig, hand_w, fore_w, origin, axis)


def inside_cuff(rig, hand_w, fore_w, origin, axis):
    """Separate shells: the hand turns inside the sleeve if it reaches into it."""
    def along(i):
        return glbrig.dot(glbrig.sub(rig.points[i], origin), axis)

    hand = [along(i) for i in hand_w if hand_w[i] > 0.5]
    sleeve = [along(i) for i in fore_w if fore_w[i] > 0.5]
    if not (hand and sleeve):
        return False, "no hand or forearm skin"
    overlap = round((max(sleeve) - min(hand)) * 1000)
    return overlap >= 0, "cuff %dmm" % overlap


def wrist_twist(rig):
    sides = {s: wrist_side(rig, s) for s in SIDES}
    ok = all(passed for passed, _n in sides.values())
    notes = [n for _p, n in sides.values()]
    short = notes[0] if notes[0] == notes[1] else "/".join(n.split()[-1] for n in notes)
    twist = any("twist" in j.lower() for j in rig.parent)
    note = "L %s, R %s; %s forearm twist joint" % (notes[0], notes[1], "a" if twist else "no")
    return result(ok, note, short if ok else "NO " + short, twist_joint=twist)


def digits(rig, hand):
    """{digit: [(number, is leaf, joint)] sorted} below the hand."""
    found = {}
    for joint in rig.subtree(hand):
        match = FINGER.match(joint)
        if match:
            found.setdefault(match[1].lower(), []).append((int(match[2]), bool(match[3]), joint))
    return {name: sorted(chain) for name, chain in found.items()}


def chain_length(rig, chain):
    return sum(math.dist(rig.at[a[2]], rig.at[b[2]]) for a, b in zip(chain, chain[1:]))


def hand_digits(rig, side):
    """(digits that move, pinch possible) for one hand."""
    hand = arm(rig, side)["hand"]
    found = digits(rig, hand) if hand else {}
    moving = {name: chain for name, chain in found.items() if sum(1 for _n, leaf, j in chain if not leaf and rig.held(j)) >= MIN_MOVING}
    thumb = moving.get("thumb")
    others = [c for n, c in sorted(moving.items()) if n != "thumb"]
    if not (thumb and others):
        return moving, False
    first = moving.get("index", others[0])
    reach = chain_length(rig, thumb) + chain_length(rig, first)
    return moving, reach >= math.dist(rig.at[thumb[0][2]], rig.at[first[0][2]])


def fingers(rig):
    hands = [hand_digits(rig, s) for s in SIDES]
    counts = [len(moving) for moving, _p in hands]
    ok = all("thumb" in moving and len(moving) - 1 >= MIN_FINGERS for moving, _p in hands)
    pinch = all(p for _m, p in hands)
    short = "%d" % counts[0] if counts[0] == counts[1] else "%d/%d" % tuple(counts)
    note = "digits L %d, R %d; pinch %s" % (counts[0], counts[1], "possible" if pinch else "not possible")
    return result(ok, note, short if ok else "NO " + short, digits=counts, pinch=pinch)


def unit(v):
    length = math.sqrt(glbrig.dot(v, v))
    return tuple(c / length for c in v) if length else (0.0, 0.0, 0.0)


def mean(points):
    return tuple(sum(c) / len(points) for c in zip(*points))


def place(point):
    return tuple(round(c, 5) for c in point)


def shells(rig):
    """The connected surfaces, as (point numbers, faces); points in one place are one."""
    root = {}

    def find(a):
        while root.setdefault(a, a) != a:
            root[a] = root[root[a]]
            a = root[a]
        return a

    for f in rig.faces:
        root[find(place(rig.points[f[1]]))] = find(place(rig.points[f[0]]))
        root[find(place(rig.points[f[2]]))] = find(place(rig.points[f[0]]))
    found = {}
    for f in rig.faces:
        points, faces = found.setdefault(find(place(rig.points[f[0]])), (set(), []))
        points.update(f)
        faces.append(f)
    return list(found.values())


def open_points(rig, faces):
    """The points on an edge only one of the faces has."""
    edges = {}
    for f in faces:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            edges.setdefault(frozenset((place(rig.points[a]), place(rig.points[b]))), []).append((a, b))
    return {i for found in edges.values() if len(found) == 1 for i in found[0]}


def lead(rig, i):
    """The joint that holds most of point i."""
    return max(rig.shares[i], key=lambda s: s[1])[0]


@dataclass
class Hand:
    """One hand's parts. A surface is (faces, closed)."""
    chains: dict             # digit -> [(number, is leaf, joint)]
    size: float              # against an adult's
    palmar: tuple            # out of the palm
    surface: list            # the hand's own surface: palm, ball of the thumb
    tubes: dict              # digit -> (point numbers, faces) for a digit that is a shell of its own


def hand_frame(rig, hand, chains):
    """(size, palmar) from the joints: the thumb starts on the palm's side of the plane of the other digits' roots."""
    roots = [rig.at[c[0][2]] for name, c in sorted(chains.items()) if name != "thumb"]
    knuckle = rig.at[chains["middle"][0][2]] if "middle" in chains else mean(roots)
    forward = unit(glbrig.sub(mean(roots), rig.at[hand]))
    first = chains.get("index", chains.get("middle"))
    last = chains.get("pinky", chains.get("ring", chains.get("middle")))
    across = glbrig.sub(rig.at[last[0][2]], rig.at[first[0][2]]) if first and last and first != last else glbrig.sub(roots[-1], roots[0])
    normal = unit(glbrig.cross(forward, across))
    if glbrig.dot(glbrig.sub(rig.at[chains["thumb"][0][2]], rig.at[hand]), normal) < 0:
        normal = tuple(-c for c in normal)
    return math.dist(rig.at[hand], knuckle) / ADULT_KNUCKLE, normal


def last_joint(rig, chain):
    """The farthest joint of a digit that holds skin, its leaf tip aside."""
    return next((joint for _n, leaf, joint in reversed(chain) if not leaf and rig.held(joint)), None)


def parts_of_hand(rig, hand, chains, found):
    """(surface, tubes): a shell with skin of one digit's last joint is that digit's own; the rest of the hand's shells are its surface."""
    last = {name: last_joint(rig, chain) for name, chain in chains.items()}
    under = rig.subtree(hand)
    surface, tubes = [], {}
    for points, faces in found:
        joints = {j for i in points for j, _w in rig.shares[i]}
        if not joints & under:
            continue
        holds = [name for name, joint in last.items() if joint in joints]
        if len(holds) == 1:
            tubes[holds[0]] = (points, faces)
        elif holds:                               # digits and palm in one mesh: the faces the hand joint holds are the palm
            surface.append(([f for f in faces if all(lead(rig, i) == hand for i in f)], False))
        else:
            surface.append((faces, not open_points(rig, faces)))
    return surface, tubes


def hand_of(rig, side, found):
    """The Hand of one side, or None without a thumb and another digit."""
    hand = arm(rig, side)["hand"]
    chains = digits(rig, hand) if hand else {}
    if "thumb" not in chains or len(chains) < 2 or any(len(c) < 2 for c in chains.values()):
        return None
    surface, tubes = parts_of_hand(rig, hand, chains, found)
    return Hand(chains, *hand_frame(rig, hand, chains), surface, tubes)


def hands_of(rig):
    found = shells(rig)
    return [hand_of(rig, side, found) for side in SIDES]


def posed(rig, matrices):
    """The points moved by the joints' skin matrices (joints without one stay)."""
    out = []
    for p, shares in zip(rig.points, rig.shares):
        moved = [(glbrig.apply(matrices[j], p) if j in matrices else p, w) for j, w in shares]
        total = sum(w for _m, w in moved)
        out.append(tuple(sum(m[k] * w for m, w in moved) / total for k in range(3)))
    return out


def inside(point, triangles):
    crossings = (glbrig.hit(point, glbrig.RAY, t) for t in triangles)
    return sum(1 for t in crossings if t is not None and t > 0.0) % 2 == 1


def stands_out(point, surfaces):
    """The distance of a point from (triangles, closed) surfaces, negative inside a closed one."""
    best = math.inf
    for faces, closed in surfaces:
        near = min((triangle_distance(point, t) for t in faces), default=math.inf)
        best = min(best, -near if closed and inside(point, faces) else near)
    return best


def triangles(points, faces):
    return [[points[i] for i in f] for f in faces]


def turn_matrix(origin, axis, angle):
    """Three rows of four: the turn by `angle` radians about the line through origin along `axis`."""
    at = turned((0, 0, 0), origin, axis, angle)
    columns = [glbrig.sub(turned(e, origin, axis, angle), at) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    return [[columns[0][i], columns[1][i], columns[2][i], at[i]] for i in range(3)]


def direction(rig, chain):
    return unit(glbrig.sub(rig.at[chain[1][2]], rig.at[chain[0][2]]))


def bend(rig, hands):
    """Every digit bent toward its palm by BEND."""
    matrices = {}
    for hand in hands:
        for chain in hand.chains.values():
            axis = unit(glbrig.cross(direction(rig, chain), hand.palmar))
            matrix = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0]]
            for k, (_n, leaf, joint) in enumerate(chain):
                if not leaf and k < len(BEND):
                    matrix = glbrig.times(matrix, turn_matrix(rig.at[joint], axis, math.radians(BEND[k])))
                matrices[joint] = matrix
    return matrices


def along_digit(rig, chain, points):
    """How far each point lies along the digit from its first joint."""
    start, along = rig.at[chain[0][2]], direction(rig, chain)
    return {i: glbrig.dot(glbrig.sub(rig.points[i], start), along) for i in points}


def root_points(rig, chain, points):
    """The digit's root ring and whatever is behind its first joint, held by the hand or that joint."""
    where = along_digit(rig, chain, points)
    reach = max(min(where.values()) + RING, -RING)          # the first ring, and all that is clearly behind the joint
    beyond = {c[2] for c in chain[1:]}
    return [i for i in points if where[i] <= reach and lead(rig, i) not in beyond]


def root_out(rig, hand, name, moved):
    """(how far the digit's root stands out behind or above its knuckle, whether an open ring shows) in one pose."""
    chain, (points, faces) = hand.chains[name], hand.tubes[name]
    start, along = rig.at[chain[0][2]], direction(rig, chain)
    surfaces = [(triangles(moved, f), closed) for f, closed in hand.surface]
    bare = open_points(rig, faces)
    worst, seen = 0.0, False
    for i in root_points(rig, chain, points):
        off = glbrig.sub(moved[i], start)
        if glbrig.dot(off, along) <= 0 or glbrig.dot(off, hand.palmar) < 0:          # else it is the finger itself leaving the palm
            out = stands_out(moved[i], surfaces)
            worst = max(worst, out)
            seen = seen or (i in bare and out > OPEN_OUT)
    return worst, seen


def finger_roots(rig):
    hands = hands_of(rig)
    if not all(hands):
        return result(False, "no fingers")
    if any(h.tubes and not h.surface for h in hands):
        return result(False, "no palm surface to hold the fingers", "NO palm")
    poses = [rig.points, posed(rig, bend(rig, hands))]
    measured = [(root_out(rig, h, name, moved), ROOT_OUT * h.size) for h in hands for name in h.tubes for moved in poses]
    worst = max((out for (out, _s), _a in measured), default=0.0)
    bare = any(seen for (_o, seen), _a in measured)
    ok = not bare and all(out <= allowed for (out, _s), allowed in measured)
    short = "%.0fmm%s" % (worst * 1000, " open" if bare else "")
    note = "roots stand out %.1f mm of %.1f allowed%s" % (worst * 1000, ROOT_OUT * hands[0].size * 1000, "; an open root ring shows" if bare else "")
    return result(ok, note, short if ok else "NO " + short, out_mm=round(worst * 1000, 1), open=bare)


def digit_skin(rig, hand, name):
    """(point numbers, faces) of one digit: its own shell, else what its joints hold."""
    if name in hand.tubes:
        return hand.tubes[name]
    joints = {c[2] for c in hand.chains[name]}
    faces = [f for f in rig.faces if any(lead(rig, i) in joints for i in f)]
    return {i for f in faces for i in f if lead(rig, i) in joints}, faces


def fingertips(rig, hand, moved):
    """(the widest gap, the deepest sinking) of the closed fingertips against the palm."""
    surfaces = [(triangles(moved, f), closed) for f, closed in hand.surface]
    nearest = []
    for name, chain in hand.chains.items():
        points = digit_skin(rig, hand, name)[0]
        if name == "thumb" or not points:
            continue
        where = along_digit(rig, chain, points)
        tip = max(where.values()) - RING
        nearest.append(min(stands_out(moved[i], surfaces) for i in points if where[i] >= tip))
    return max(nearest, default=math.inf), max((-n for n in nearest), default=0.0)


def thumb_lies(rig, hand, moved):
    """(gap from the thumb's tip segment to the index or middle finger, whether it is outside them, away from the palm)."""
    last = last_joint(rig, hand.chains["thumb"])
    points, faces = digit_skin(rig, hand, "thumb")
    segment = [i for i in points if lead(rig, i) == last]
    thumb = [(triangles(moved, [f for f in faces if all(i in segment for i in f)]), False)]
    others = [n for n in ("index", "middle") if n in hand.chains] or sorted(n for n in hand.chains if n != "thumb")[:1]
    gap, under = math.inf, []
    for name in others:
        other_points, other_faces = digit_skin(rig, hand, name)
        surface = [(triangles(moved, other_faces), False)]
        near = [stands_out(moved[i], surface) for i in segment] + [stands_out(moved[i], thumb) for i in other_points if thumb[0][0]]
        gap = min([gap] + near)
        under += [moved[i] for i in other_points if lead(rig, i) == hand.chains[name][1][2]]
    if not (segment and under):
        return math.inf, False
    outside = glbrig.dot(glbrig.sub(mean([moved[i] for i in segment]), mean(under)), hand.palmar) >= 0
    return max(gap, 0.0), outside


def thumb_along(rig, hand, moved):
    """How far the thumb's segment before the tip stays from the fingers and palm: the worse of its middle and outer thirds."""
    moving = [c[2] for c in hand.chains["thumb"] if not c[1]]
    if len(moving) < 2:
        return 0.0
    joint, above = moving[-2], moving[-1]
    start, end = (glbrig.apply(rig.fist[j], rig.at[j]) if j in rig.fist else rig.at[j] for j in (joint, above))
    axis = glbrig.sub(end, start)
    length = glbrig.dot(axis, axis)
    points = [i for i in digit_skin(rig, hand, "thumb")[0] if lead(rig, i) == joint]
    surfaces = [(triangles(moved, digit_skin(rig, hand, n)[1]), False) for n in hand.chains if n != "thumb"]
    surfaces += [(triangles(moved, f), closed) for f, closed in hand.surface]
    thirds = {}
    for i in points:
        third = int(3 * glbrig.dot(glbrig.sub(moved[i], start), axis) / length)
        if third >= 1:
            near = stands_out(moved[i], surfaces)
            thirds[min(third, 2)] = min(near, thirds.get(min(third, 2), math.inf))
    return max(0.0, max(thirds.values(), default=math.inf))


def closed_hand(rig, hand, moved):
    """(gap, sinking, thumb gap, thumb outside, the thumb's lie, faults) of one hand in the Fist pose."""
    gap, deep = fingertips(rig, hand, moved)
    thumb, outside = thumb_lies(rig, hand, moved)
    lie = thumb_along(rig, hand, moved)
    hanging = thumb > THUMB_GAP * hand.size or lie > THUMB_LIE * hand.size or not outside
    bad = (("tips", gap > TIP_GAP * hand.size), ("sunk", deep > TIP_IN * hand.size), ("thumb", hanging))
    return gap, deep, thumb, outside, lie, [word for word, wrong in bad if wrong]


def fist(rig):
    if rig.fist is None:
        return result(False, "no Fist clip", "NO clip")
    hands = hands_of(rig)
    if not all(hands):
        return result(False, "no fingers")
    moved = posed(rig, rig.fist)
    gaps, sinks, thumbs, outsides, lies, faults = zip(*(closed_hand(rig, h, moved) for h in hands))
    gap, sink, thumb, outside, lie = max(gaps), max(0.0, *sinks), max(thumbs), all(outsides), max(lies)
    bad = sorted({word for words in faults for word in words})
    short = "tips %.0f thumb %.0fmm" % (gap * 1000, thumb * 1000)
    note = "fingertips %.1f mm from the palm, %.1f mm into it; thumb %.1f mm from the fingers, %s them, segment before the tip %.1f mm" % (
        gap * 1000, sink * 1000, thumb * 1000, "outside" if outside else "behind", lie * 1000)
    return result(not bad, note, "NO %s (%s)" % (",".join(bad), short) if bad else short, tip_mm=round(gap * 1000, 1),
                  sink_mm=round(sink * 1000, 1), thumb_mm=round(thumb * 1000, 1), thumb_outside=outside,
                  lie_mm=round(lie * 1000, 1), faults=bad)


def palm(rig, hand):
    """The middle of the palm: between the hand joint and the middle of the fingers' first joints."""
    roots = [chain[0][2] for name, chain in digits(rig, hand).items() if name != "thumb"]
    if not roots:
        return rig.at[hand]
    knuckles = [sum(c) / len(roots) for c in zip(*(rig.at[j] for j in roots))]
    return tuple((a + b) / 2 for a, b in zip(rig.at[hand], knuckles))


def grip(rig):
    problems, gaps = [], []
    for side in SIDES:
        slot, hand = role(rig, "slot", side), arm(rig, side)["hand"]
        if not slot:
            problems.append("no HandSlot_" + side)
        elif not (hand and rig.under(hand, slot)):
            problems.append("HandSlot_%s is not under a hand joint" % side)
        else:
            gaps.append(math.dist(rig.at[slot], palm(rig, hand)))
    if problems:
        return result(False, "; ".join(problems))
    short = "%dmm" % round(max(gaps) * 1000)
    return result(True, "slot %s from the palm" % short, short, distance=round(max(gaps), 3))


def stance(rig, low):
    """The problems with how the body meets the floor and the origin: by its feet, or for a body with no foot joint, by its head."""
    problems = []
    if any(FOOT.match(j) for j in rig.parent):
        if abs(low) > FLOOR:
            problems.append(("low %.2f" % low, "lowest point at y=%.3f" % low))
        feet = [p for p in rig.points if p[1] <= low + FEET_BAND]
        xs, zs = [p[0] for p in feet], [p[2] for p in feet]
        if not (abs(max(xs) + min(xs)) / 2 <= ORIGIN_OFF and min(zs) - ORIGIN_OFF <= 0 <= max(zs) + ORIGIN_OFF):
            problems.append(("origin", "origin not between the feet"))
        return problems
    if not -FLOOR <= low <= FLOAT_MAX:
        problems.append(("low %.2f" % low, "lowest point at y=%.3f" % low))
    center = next((j for j in CENTERS if j in rig.at), None)
    if center is None or max(abs(rig.at[center][0]), abs(rig.at[center][2])) > FLOAT_OFF:
        problems.append(("origin", "origin not under the %s" % (center or "head, hips or core")))
    return problems


def scaling(scales):
    """(problem or None, note or None): a uniform scale is how a body's height is set, an uneven one distorts."""
    uneven = [s for s in scales if max(s) - min(s) > SCALE_OFF * max(map(abs, s))]
    if uneven:
        return ("uneven", "uneven armature node scale %s" % [round(c, 3) for c in uneven[0]]), None
    size = math.prod(s[0] for s in scales)
    if abs(size - 1) <= SCALE_OFF:
        return None, None
    return None, "armature scale x%.2f: a thing parented to a hand slot takes this scale, so give it the inverse" % size


def floor_scale(rig):
    low, high = rig.lowest(), max(p[1] for p in rig.points)
    problems = stance(rig, low)
    if not HEIGHT[0] <= high - low <= HEIGHT[1]:
        problems.append(("h %.2f" % (high - low), "height %.2f m" % (high - low)))
    uneven, scaled = scaling(rig.scales)
    if uneven:
        problems.append(uneven)
    notes = [p[1] for p in problems] or ["on the floor, height %.2f m" % (high - low)]
    if low > FLOOR and not any(FOOT.match(j) for j in rig.parent):
        notes.append("floats %.2f m" % low)
    if scaled:
        notes.append(scaled)
    short = "NO " + ",".join(p[0] for p in problems) if problems else "%.2fm" % (high - low)
    return result(not problems, "; ".join(notes), short, height=round(high - low, 3), scale=round(math.prod(s[0] for s in rig.scales), 3))


def arm_angle(rig, side):
    """Degrees the arm (upper arm joint to hand joint) is off level, or None; an arm pointing inward counts as 180."""
    found = arm(rig, side)
    if not (found["upper"] and found["hand"]):
        return None
    line = glbrig.sub(rig.at[found["hand"]], rig.at[found["upper"]])
    if line[0] * (1 if side == "L" else -1) <= 0:
        return 180.0
    return abs(math.degrees(math.asin(line[1] / math.sqrt(glbrig.dot(line, line)))))


def mirror_error(rig):
    worst = 0.0
    for joint, at in rig.at.items():
        other = re.sub(r"_([lL])$", lambda m: "_r" if m[1] == "l" else "_R", joint)
        if other != joint and other in rig.at:
            worst = max(worst, math.dist((-at[0], at[1], at[2]), rig.at[other]))
    return worst


def rest_pose(rig):
    angles = [arm_angle(rig, s) for s in SIDES]
    off = mirror_error(rig)
    if None in angles:
        return result(False, "no arms to measure", advice=True)
    ok = max(angles) <= ARM_LEVEL and off <= MIRROR_OFF
    short = "%ddeg" % round(max(angles))
    note = "arms %s off level; mirrored within %.1f mm" % (short, off * 1000)
    return result(ok, note, short if ok else "NO " + short, advice=True, angle=round(max(angles), 1), mirror_mm=round(off * 1000, 1))


CHECKS = {"neck": neck, "eyes": eyes, "head_hides": head_hides, "arms": arms, "wrist_twist": wrist_twist, "fingers": fingers, "grip": grip,
          "floor_scale": floor_scale, "rest_pose": rest_pose, "finger_roots": finger_roots, "fist": fist}


def level(points):
    """(level, the required points that fail)."""
    missing = [n for n in POINTS if n not in ADVICE and not points[n]["pass"]]
    if not missing:
        return "body", missing
    if "fingers" in missing and set(missing) <= FINGERWORK:           # hands without fingers; with fingers, a poor fist is never tagged
        return "no-fingers", missing
    return None, missing


def measure(rigs):
    """The result for a model's bodies (one per outfit): a point passes only if it passes on every one."""
    every = [{name: CHECKS[name](r) for name in POINTS} for r in rigs]
    points = {name: next((o[name] for o in every if not o[name]["pass"]), every[0][name]) for name in POINTS}
    found, missing = level(points)
    return {"points": points, "level": found, "missing": missing}


def joint_positions(model):
    """Where each joint starts, from its inverse bind matrix (rotation and one uniform scale)."""
    out = {}
    for name, m in zip(model.names, model.inverse):
        scale = sum(m[0][j] ** 2 for j in range(3))
        out[name] = tuple(-sum(m[j][i] * m[j][3] for j in range(3)) / scale for i in range(3))
    return out


def joint_parents(model):
    name_of = dict(zip(model.joints, model.names))

    def above(node):
        node = model.parent.get(node)
        while node is not None and node not in name_of:
            node = model.parent.get(node)
        return name_of.get(node)

    return {name: above(node) for node, name in name_of.items()}


def node_scales(model):
    """The [x, y, z] scales, not all 1, of the nodes above the skeleton and of the mesh nodes."""
    nodes = model.doc["nodes"]
    todo = [i for i, n in enumerate(nodes) if "mesh" in n]
    node = model.parent.get(model.joints[0])
    while node is not None:
        todo.append(node)
        node = model.parent.get(node)
    return [nodes[i]["scale"] for i in todo if any(abs(s - 1) > SCALE_OFF for s in nodes[i].get("scale", ()))]


def load(path):
    """A Rig for every mesh of the GLB (each outfit is a mesh)."""
    model = glbrig.Model(Path(path))
    parent, at, scales = joint_parents(model), joint_positions(model), node_scales(model)
    closed = None
    if FIST_CLIP in model.clips:
        closed = dict(zip(model.names, model.pose(FIST_CLIP, model.keys(FIST_CLIP) - 1)))
    rigs = []
    for mesh in model.doc["meshes"]:
        welded, points, shares, faces, groups = {}, [], [], [], []
        for prim in mesh["primitives"]:
            made = model._faces(prim, welded, points, shares)
            faces += made
            groups.append({i for f in made for i in f})
        named = [tuple((model.names[j], w) for j, w in s) for s in shares]
        rigs.append(Rig(parent, at, points, named, faces, groups, scales, closed))
    return rigs


def check(path):
    """{"points": {name: {"pass", "note", ...}}, "level": "body" | "no-fingers" | None, "missing": [...]}."""
    return measure(load(path))


def table(results):
    head = ["id"] + list(POINTS) + ["level"]
    rows = [head] + [[name] + [r["points"][p]["short"] for p in POINTS] + [r["level"] or "-"] for name, r in results.items()]
    widths = [max(len(row[i]) for row in rows) for i in range(len(head))]
    return "\n".join("  ".join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip() for row in rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("ids", nargs="*", help="model ids (default: every GP_ and GA_ model in site/models)")
    parser.add_argument("--json", type=Path, help="also write the results to this file")
    args = parser.parse_args(argv)
    models = ROOT / "site" / "models"
    ids = args.ids or sorted(p.stem for p in models.glob("G[AP]_*.glb"))
    results = {i: check(models / (i + ".glb")) for i in ids}
    print(table(results))
    if args.json:
        args.json.write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
