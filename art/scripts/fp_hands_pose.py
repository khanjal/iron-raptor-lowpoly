"""Still poses of the first-person hands (fp_hands.py) and their measurements: open, fist, point, pinch and grip, and the helpers that lay a hand
on a thing (fp_hands_device.py). Everything is solved on the skin itself (linear blend, as an engine does it), so what is measured is what is drawn.

Run (headless bpy):  python art/scripts/fp_hands_pose.py   -> out/fp/poses_poses.json
"""

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands as fh               # noqa: E402  (the path comes first; it brings bpy in, and mathutils with it)
import fp_hands_looks as looks      # noqa: E402
from mathutils import Matrix, Quaternion, Vector                    # noqa: E402
from mathutils.bvhtree import BVHTree                               # noqa: E402

X, Y, Z = fh.X, fh.Y, fh.Z
CONTACT = -0.0005
HANDLE_R, HANDLE_LEN = 0.015, 0.090
FIST = (58, 134, 20)
FIST_LIMITS = [(52, 68), (122, 140), (0, 95)]     # degrees at a rolled finger's three joints
FIST_THUMB = [(-45, 100), (-80, 110), (-130, 130), (-10, 90), (0, 90)]     # opposed: the root turns about its own length too


def basis(d, u):
    d = d.normalized()
    u = (u - d * u.dot(d)).normalized()
    return Matrix((d, u, d.cross(u))).transposed()


def aim(rest_d, rest_u, d, u):
    return (basis(d, u) @ basis(rest_d, rest_u).inverted()).to_quaternion()


def rot(axis, degrees):
    return Quaternion(axis, math.radians(degrees))


def climb(cost, start, limits, rounds, step, seed=1):
    """Random hill climbing within limits."""
    rng = random.Random(seed)
    best, value = list(start), cost(start)
    for _ in range(rounds):
        trial = [min(hi, max(lo, v + (rng.gauss(0, step * (hi - lo)) if rng.random() < .45 else 0.0))) for v, (lo, hi) in zip(best, limits)]
        found = cost(trial)
        if found < value:
            best, value = trial, found
        step = max(.02, step * .996)
    return best, value


# ------------------------------------------------------------------------------------------------ one arm, posed
class Arm:
    """One arm's skin and joints; a pose is {elbow, lower, hand, local}: lower and hand turn the forearm and hand from rest (armature space),
    local turns each digit joint from its parent."""

    def __init__(self, frame, side, skin):
        self.frame, self.side, self.skin = frame, side, skin
        self.sgn = 1 if side == "l" else -1
        self.rest_x = Vector((self.sgn, 0, 0))
        self.head = {n: frame.head(n) for n in looks.joint_names() if n.endswith(f"_{side}")}
        self.shoulder = frame.shoulder[side]
        self.upper = (self.head[f"lowerarm_{side}"] - self.shoulder).length
        self.fore = (self.head[f"hand_{side}"] - self.head[f"lowerarm_{side}"]).length
        self.parts = {}
        for ids, part, _role in skin.faces:
            for i in ids:
                self.parts.setdefault(part, set()).add(i)

    def verts_of(self, *names):
        return sorted(set().union(*(self.parts[n] for n in names)))

    def led_by(self, bone):
        """The vertices that follow this joint more than any other."""
        return [i for i, weight in enumerate(self.skin.weights) if weight and max(weight, key=weight.get) == bone]

    def digit_verts(self, digit, segment=1):
        return self.verts_of(*(f"{digit}{n}" for n in range(segment, 4) if f"{digit}{n}" in self.parts))

    def rest(self):
        return {"elbow": self.head[f"lowerarm_{self.side}"], "lower": Quaternion(), "hand": Quaternion(), "local": {}}

    def chain(self, pose):
        """{bone: (turn, posed head)}."""
        side = self.side
        lower = f"lowerarm_{side}"
        wrist = pose["elbow"] + pose["lower"] @ (self.head[f"hand_{side}"] - self.head[lower])
        out = {lower: (pose["lower"], pose["elbow"]), f"hand_{side}": (pose["hand"], wrist)}
        for digit in looks.DIGITS:
            parent = f"hand_{side}"
            for n in ("01", "02", "03", "04_leaf"):
                name = f"{digit}_{n}_{side}"
                turn, head = out[parent]
                out[name] = (turn @ pose["local"].get(name, Quaternion()), head + turn @ (self.head[name] - self.head[parent]))
                parent = name
        slot = f"HandSlot_{side.upper()}"
        out[slot] = (pose["hand"], wrist + pose["hand"] @ (self.frame.head(slot) - self.head[f"hand_{side}"]))
        return out

    def points(self, pose, ids=None, chain=None):
        """Posed positions of the skin's vertices: {index: point}."""
        chain = chain or self.chain(pose)
        out = {}
        for i in range(len(self.skin.verts)) if ids is None else ids:
            rest, total = self.skin.verts[i], Vector()
            for bone, weight in self.skin.weights[i].items():
                turn, head = chain[bone]
                total += (head + turn @ (rest - self.head[bone])) * weight
            out[i] = total / sum(self.skin.weights[i].values())
        return out

    # -------- digit angles
    def axis(self, digit, toward):
        d = (self.head[f"{digit}_02_{self.side}"] - self.head[f"{digit}_01_{self.side}"]).normalized()
        return d, d.cross(toward).normalized()

    def finger(self, pose, digit, curls, spread=0.0):
        """Curl a finger at its three joints (degrees, toward the palm); spread turns it toward the little finger."""
        d, down = self.axis(digit, -Z)
        _d, out = self.axis(digit, Y)
        for n, angle in enumerate(curls, 1):
            q = rot(down, angle)
            pose["local"][f"{digit}_0{n}_{self.side}"] = rot(out, spread) @ q if n == 1 else q

    def thumb(self, pose, angles):
        """angles: down, toward the little finger, twist at the root, then flex of the two outer joints."""
        d, down = self.axis("thumb", -Z)
        _d, across = self.axis("thumb", Y)
        _d, flex = self.axis("thumb", Vector((0, .7, -.7)))
        a, b, c, f2, f3 = angles
        s = self.side
        pose["local"][f"thumb_01_{s}"] = rot(across, b) @ rot(down, a) @ rot(d, c * self.sgn)
        pose["local"][f"thumb_02_{s}"] = rot(flex, f2)
        pose["local"][f"thumb_03_{s}"] = rot(flex, f3)

    # -------- the whole arm
    def hand_turn(self, along, back):
        return aim(self.rest_x, Z, along, back)

    def angles(self, pose):
        """(wrist bend, wrist sideways, elbow bend) in degrees."""
        d = pose["lower"] @ self.rest_x
        seen = pose["hand"].inverted() @ d
        bend = math.degrees(math.atan2(seen.z, self.sgn * seen.x))
        aside = math.degrees(math.asin(max(-1, min(1, seen.y))))
        elbow = math.degrees((pose["elbow"] - self.shoulder).angle(d))
        return bend, aside, elbow

    def strain(self, pose):
        bend, aside, elbow = self.angles(pose)
        return max(0, abs(bend) - 65) + max(0, abs(aside) - 28) + max(0, elbow - 140)

    def reach(self, wrist, turn, pose, avoid=None):
        """Put the elbow on the shoulder's sphere for this wrist and hand: returns how far (m) the wrist is out of reach."""
        line = wrist - self.shoulder
        length, n = line.length, line.normalized()
        missing = max(0.0, length - (self.upper + self.fore))
        length = min(length, self.upper + self.fore - 1e-5)
        x = (self.upper ** 2 - self.fore ** 2 + length ** 2) / (2 * length)
        radius = math.sqrt(max(self.upper ** 2 - x * x, 0))
        a = n.orthogonal().normalized()
        b = n.cross(a)
        best = None
        for k in range(36):
            phi = k * math.tau / 36
            elbow = self.shoulder + n * x + (a * math.cos(phi) + b * math.sin(phi)) * radius
            d = (wrist - elbow).normalized()
            trial = dict(pose, elbow=elbow, hand=turn, lower=aim(self.rest_x, Z, d, turn @ Z))
            out = self.sgn * (elbow.x - self.shoulder.x)
            cost = self.strain(trial) * 3 + (elbow.z - self.shoulder.z) * 40 - out * 25 + (avoid(trial) if avoid else 0)
            if best is None or cost < best[0]:
                best = (cost, trial)
        pose.update(best[1])
        return missing


def lowest(sdf, points):
    return min(sdf(p) for p in points.values())


def depth(sdf, points, slack=.0008):
    return sum(max(0.0, -sdf(p) - slack) for p in points.values())


# ------------------------------------------------------------------------------------------------ the hand against itself
def tree(arm, points, keep):
    faces = [ids for ids, part, _r in arm.skin.faces if keep(part)]
    ids = sorted({i for f in faces for i in f})
    order = {i: n for n, i in enumerate(ids)}
    return BVHTree.FromPolygons([points[i] for i in ids], [[order[i] for i in f] for f in faces])


def inside(found, p):
    """How deep p is under a surface (0 when outside it or far from it)."""
    at, normal, _i, dist = found.find_nearest(p, .012)
    return dist if at is not None and (p - at).dot(normal) < 0 else 0.0


def family(part):
    return part.rstrip("123")


def apart(a, b):
    """Two parts that should never cross."""
    soft = {"arm", "palm"}
    if a in soft and b in soft:
        return False
    if a in soft or b in soft:
        return (a if b in soft else b)[-1] != "1"
    return family(a) != family(b) or abs(int(a[-1]) - int(b[-1])) > 1


def crossings(arm, pose):
    """(crossing face pairs, deepest vertex in mm) between parts of one hand that should not cross."""
    points = arm.points(pose)
    faces = [(ids, part) for ids, part, _r in arm.skin.faces]
    whole = BVHTree.FromPolygons([points[i] for i in range(len(points))], [ids for ids, _p in faces])
    pairs = [(i, j) for i, j in whole.overlap(whole)
             if i < j and not set(faces[i][0]) & set(faces[j][0]) and apart(faces[i][1], faces[j][1])]
    deepest = 0.0
    for i, j in pairs:
        for a, b in ((i, j), (j, i)):
            other = tree(arm, points, lambda part: part == faces[b][1])
            deepest = max([deepest] + [inside(other, p) for p in [points[v] for v in faces[a][0]] + middles(points, [faces[a][0]])])
    names = sorted({f"{faces[i][1]}/{faces[j][1]}" for i, j in pairs})
    return len(pairs), deepest * 1000, names[:6]


# ------------------------------------------------------------------------------------------------ thumb and fingers
THUMB_LIMITS = [(-45, 75), (-45, 70), (-60, 60), (-15, 70), (-15, 80)]


def middles(points, faces):
    out = []
    for face in faces:
        corners = [points[i] for i in face]
        out.append(sum(corners, Vector()) / len(corners))
        out += [(a + b) / 2 for a, b in zip(corners, corners[1:] + corners[:1])]
    return out


def thumb_search(arm, pose, goal, rounds=300, start=(20, 20, 0, 20, 25), limits=THUMB_LIMITS):
    """Find thumb angles that meet goal(points of the thumb, pose's chain) without the thumb sinking into the rest of the hand."""
    others = arm.points(pose)
    skin = tree(arm, others, lambda part: not part.startswith("thumb") and part != "arm")
    ids = arm.digit_verts("thumb")
    outer = arm.digit_verts("thumb", 2)
    index = set(outer)
    faces = [f for f, _part, _r in arm.skin.faces if set(f) <= index]
    last = max(index) + 1

    def cost(angles):
        arm.thumb(pose, angles)
        chain = arm.chain(pose)
        points = arm.points(pose, ids, chain)
        probes = [points[i] for i in outer] + middles(points, faces)
        crossed = len(skin.overlap(BVHTree.FromPolygons([points.get(i, Vector()) for i in range(last)], faces)))
        sunk = sum(inside(skin, p) for p in probes)
        calm = sum(a * a for a in angles) * 2e-6
        return goal(points, chain) + crossed * .25 + sunk * 60 + max(inside(skin, p) for p in probes) * 600 + calm

    best, _v = min((climb(cost, [min(hi, max(lo, v)) for v, (lo, hi) in zip(s, limits)], limits, rounds, .18, seed)
                    for seed, s in enumerate((start, (40, 40, 30, 30, 40)))), key=lambda r: r[1])
    arm.thumb(pose, best)
    return best


def close_finger(arm, pose, digit, sdf, spread=0.0):
    """Wrap a finger on a surface: each joint from the knuckle out turns until the skin beyond it touches."""
    curls = [0.0, 0.0, 0.0]
    for joint, top in enumerate((95, 110, 80)):
        ids = arm.digit_verts(digit, joint + 1)
        low, high = -25.0 if joint == 0 else 0.0, float(top)
        for _ in range(12):
            mid = (low + high) / 2
            curls[joint] = mid
            arm.finger(pose, digit, curls, spread)
            if lowest(sdf, arm.points(pose, ids)) < CONTACT:
                high = mid
            else:
                low = mid
        curls[joint] = low
        arm.finger(pose, digit, curls, spread)
    return curls


# ------------------------------------------------------------------------------------------------ the five poses
def make_fist(arm, pose, digit, spread):
    """Roll a finger into the hand: its tip in the palm and its middle segment lying as close to the palm as it goes."""
    posed = arm.points(pose)
    palm = tree(arm, posed, lambda part: part == "palm")
    tips, middle = arm.verts_of(f"{digit}3"), arm.verts_of(f"{digit}2")

    def cost(curls):
        arm.finger(pose, digit, curls, spread)
        points = arm.points(pose, arm.digit_verts(digit))
        gap = min(palm.find_nearest(points[i])[3] - 2 * inside(palm, points[i]) for i in tips)
        lies = sorted(palm.find_nearest(points[i])[3] for i in middle)[:len(middle) // 3]
        sunk = sum(inside(palm, p) for p in points.values())
        return abs(gap - CONTACT) * 1500 + sum(lies) / len(lies) * 90 + sunk * 100

    best, _v = climb(cost, FIST, FIST_LIMITS, 220, .2)
    arm.finger(pose, digit, best, spread)


def fingers(arm, pose, curls, spreads=(0, 0, 0)):
    for digit, curl, spread in zip(arm.frame.look["fingers"], curls, spreads):
        arm.finger(pose, digit, curl, spread)


def tip_end(arm, digit):
    """The vertex at the very end of a digit."""
    root = arm.head[f"{digit}_01_{arm.side}"]
    return max(arm.verts_of(f"{digit}3"), key=lambda i: (arm.skin.verts[i] - root).length)


def centre_of(points):
    points = list(points)
    return sum(points, Vector()) / len(points)


WINDOWS = (Vector((0, 1, 0)), Vector((-.15, 1, -.3)).normalized())     # ways of looking in from the thumb's side


def windows(arm, pose, step=.0016):
    """Rays from the thumb's side that pass between the palm and the rolled fingers: the see-through a thumb has to cover."""
    posed = arm.points(pose)
    faces = [ids for ids, part, _r in arm.skin.faces if not part.startswith("thumb")]
    hand = BVHTree.FromPolygons([posed[i] for i in range(len(posed))], faces)
    knuckle = arm.head[f"hand_{arm.side}"].x
    ahead = [p for p in posed.values() if (p.x - knuckle) * arm.sgn > .012]
    out = []
    for d in WINDOWS:
        across = d.cross(Z).normalized()
        up = across.cross(d)
        spans = [(min(p.dot(v) for p in ahead), max(p.dot(v) for p in ahead)) for v in (across, up)]
        for i in range(int((spans[0][1] - spans[0][0]) / step) + 1):
            open_run, under = [], False
            for k in range(int((spans[1][1] - spans[1][0]) / step) + 1):
                start = across * (spans[0][0] + i * step) + up * (spans[1][0] + k * step) - d * .6
                if hand.ray_cast(start, d)[0] is None:
                    if under:
                        open_run.append((start, d))
                else:                                   # closed again from above: what lay between was a window
                    out += open_run
                    open_run, under = [], True
    return out


def see_through(arm, thumb, rays):
    """The share of the windows the thumb leaves open."""
    ids = arm.verts_of("thumb1", "thumb2", "thumb3")
    order = {i: n for n, i in enumerate(ids)}
    faces = [[order[i] for i in f] for f, part, _r in arm.skin.faces if part.startswith("thumb") and set(f) <= order.keys()]
    found = BVHTree.FromPolygons([thumb[i] for i in ids], faces)
    return sum(1 for start, d in rays if found.ray_cast(start, d)[0] is None) / max(1, len(rays))


def thumb_reach(arm, pose, targets, pads):
    """Aim the thumb's three bones from the joint outward at three targets, each pad turned the way `pads` says."""
    side = arm.side
    bones = [f"thumb_0{n}_{side}" for n in ("1", "2", "3")] + [f"thumb_04_leaf_{side}"]
    flex = Vector((0, .7, -.7))
    parent, at = pose["hand"], arm.chain(pose)[bones[0]][1]
    for bone, child, target, pad in zip(bones, bones[1:], targets, pads):
        rest = arm.head[child] - arm.head[bone]
        turn = aim(rest, flex.cross(rest), target - at, pad)
        pose["local"][bone] = parent.inverted() @ turn
        parent, at = turn, at + turn @ rest


def lie_along(arm, thumb, ids, start, stop, surface):
    """The further of the middle and outer thirds of a thumb segment from a surface (as tools/vr_check.py measures it)."""
    axis = stop - start
    thirds = {}
    for i in ids:
        third = min(2, int(3 * (thumb[i] - start).dot(axis) / axis.length_squared))
        if third >= 1:
            thirds[third] = min(surface.find_nearest(thumb[i])[3], thirds.get(third, 1.0))
    return max(thirds.values(), default=1.0)


def thumb_across(arm, pose, first, second):
    """The thumb opposed and laid along the outside of two curled fingers' middle segments: out from its root to the side, then forward on
    the first finger's middle segment and across to the second's."""
    posed = arm.points(pose)
    thick = (arm.frame.look["finger"]["pip"] + arm.frame.look["thumb"]["dip"]) * .9
    mids = [centre_of(posed[i] for i in arm.verts_of(f"{d}2")) for d in (first, second)]
    fingers_under = tree(arm, posed, lambda part: part in (f"{first}2", f"{second}2", f"{first}1", f"{second}1"))
    skin = tree(arm, posed, lambda part: not part.startswith("thumb") and part != "arm")
    segments = [arm.led_by(f"thumb_02_{arm.side}"), arm.led_by(f"thumb_03_{arm.side}")]
    rays = windows(arm, pose)
    x = arm.head[f"hand_{arm.side}"].x + arm.sgn * .045
    wrist = arm.head[f"hand_{arm.side}"].x
    start = [wrist + arm.sgn * .034, mids[0].y - .022, mids[0].z - .008, mids[0].x - arm.sgn * .016, mids[0].y, mids[0].z - thick,
             mids[1].x - arm.sgn * .008, mids[1].y + .004, mids[1].z - thick, .3]
    room = [.014] * 9 + [1.0]

    def shape(found):
        points = [Vector(found[i:i + 3]) for i in (0, 3, 6)]
        pad = Vector((0, found[9], 1))
        thumb_reach(arm, pose, points, (pad, pad, pad))
        return arm.points(pose, arm.digit_verts("thumb"))

    across = tree(arm, posed, lambda part: part == f"{second}2")
    end = tip_end(arm, "thumb")
    joints = [f"thumb_0{n}_{arm.side}" for n in ("2", "3")] + [f"thumb_04_leaf_{arm.side}"]

    def cost(found):
        thumb = shape(found)
        chain = arm.chain(pose)
        low, mid, high = (chain[j][1] for j in joints)
        bend = math.degrees((mid - low).angle(high - mid))
        hook = max(0.0, 22 - bend) + max(0.0, bend - 33)
        lies = lie_along(arm, thumb, segments[0], low, mid, fingers_under) + sum(
            sorted(fingers_under.find_nearest(thumb[i])[3] for i in segments[1])[:len(segments[1]) // 4]) / (len(segments[1]) // 4)
        rest = across.find_nearest(thumb[end])[3]
        askew = 1 - abs((high - mid).normalized().y)             # the last segment runs across the fingers
        probes = list(thumb.values()) + middles(thumb, faces)
        sunk = [inside(skin, p) for p in probes]
        crossed = len(skin.overlap(BVHTree.FromPolygons([thumb.get(i, Vector()) for i in range(last)], faces)))
        under = sum(max(0.0, centre_of(thumb[i] for i in ids).z - mids[0].z + thick * .15) for ids in segments)
        return askew * 12 + hook * .8 + rest * 1500 + lies * 1600 + crossed * .5 + sum(sunk) * 120 + max(sunk) * 3500 + under * 2500 + see_through(arm, thumb, rays) * 25

    outer = set(arm.digit_verts("thumb", 2))
    faces = [f for f, _part, _r in arm.skin.faces if set(f) <= outer]
    last = max(outer) + 1
    limits = [(v - r, v + r) for v, r in zip(start, room)]
    best, value = min((climb(cost, start, limits, 900, .18, seed) for seed in (1, 2, 3, 4)), key=lambda r: r[1])
    thumb = shape(best)
    chain = arm.chain(pose)
    low, mid, high = (chain[j][1] for j in joints)
    print("THUMB last segment off across, degrees", round(math.degrees(math.acos(abs((high - mid).normalized().y)))))
    print("THUMB last joint bend", round(math.degrees((mid - low).angle(high - mid))), "tip from second finger mm",
          round(across.find_nearest(thumb[end])[3] * 1000, 1))
    print("THUMB cost", round(value, 2), "windows", len(rays), "left open", round(see_through(arm, thumb, rays), 2))


def make_pose(arm, name):
    pose = arm.rest()
    first = arm.frame.look["fingers"][0]
    if name == "open":
        fingers(arm, pose, [(-2, 3, 3)] * 3, (-7, 0, 7))
        arm.thumb(pose, (-4, -4, 0, 4, 4))
    elif name == "fist":
        for digit, spread in zip(arm.frame.look["fingers"], (3, 0, -3)):
            make_fist(arm, pose, digit, spread)
        thumb_across(arm, pose, *arm.frame.look["fingers"][:2])
    elif name == "point":
        arm.finger(pose, first, (0, 3, 3))
        for digit in arm.frame.look["fingers"][1:]:
            make_fist(arm, pose, digit, 0)
        thumb_across(arm, pose, *arm.frame.look["fingers"][1:3])
    elif name == "ball":
        hold_ball(arm, pose)
    elif name == "pinch":
        fingers(arm, pose, [(38, 52, 32), (24, 34, 20), (30, 42, 26)], (0, 2, 6))
        pinch(arm, pose, first)
    else:
        grip(arm, pose)
    return pose


def ball_point(arm):
    """Where the middle of a held ball is, in the rest pose's directions: under the palm, at the knuckles."""
    wrist = arm.head[f"hand_{arm.side}"]
    radius, under = arm.frame.look["ball"], arm.frame.look["palm"][-1][3]
    return wrist + Vector((arm.sgn * .068, -.008, -(under + radius - .0005)))


def hold_ball(arm, pose):
    """The fingers and the thumb closed on a ball, touching it."""
    centre, radius = ball_point(arm), arm.frame.look["ball"]

    def sdf(p):
        return (p - centre).length - radius

    for digit, spread in zip(arm.frame.look["fingers"], (-6, 0, 6)):
        close_finger(arm, pose, digit, sdf, spread)
    wrap_thumb(arm, pose, sdf, centre + Vector((0, -radius * .6, -radius * .8)))


def pinch(arm, pose, first):
    end = max(arm.verts_of(f"{first}3"), key=lambda i: (arm.skin.verts[i] - arm.head[f"{first}_01_{arm.side}"]).length)
    pads = arm.verts_of(f"{first}3")
    index = tree(arm, arm.points(pose), lambda part: part == f"{first}3")
    tip = arm.points(pose, [end])[end]
    mine = arm.verts_of("thumb3")

    def goal(thumb, _chain):
        gap = min(index.find_nearest(thumb[i])[3] - 2 * inside(index, thumb[i]) for i in mine)
        mean = sum((thumb[i] for i in mine), Vector()) / len(mine)
        return abs(gap - CONTACT) * 400 + (mean - tip).length * 15

    thumb_search(arm, pose, goal, start=(25, 15, 0, 25, 30))
    return pads


def grip(arm, pose):
    """Closed on a 3 cm handle that runs across the palm at the slot."""
    wrist = arm.head[f"hand_{arm.side}"]
    at = handle_point(arm, wrist)
    sdf = handle_sdf(at, Y)
    for digit in arm.frame.look["fingers"]:
        close_finger(arm, pose, digit, sdf)
    wrap_thumb(arm, pose, sdf, at + Vector((0, -.022, -(HANDLE_R + .006))))


def handle_point(arm, wrist, x=.070):
    """Where a gripped handle's axis crosses the hand, in the rest pose's directions."""
    under = arm.frame.look["palm"][-1][3]
    return wrist + Vector((arm.sgn * x, -.004, -(under + HANDLE_R - .0005)))


def handle_sdf(at, axis):
    def sdf(p):
        v = p - at
        h = v.dot(axis)
        a, b = (v - axis * h).length - HANDLE_R, abs(h) - HANDLE_LEN / 2
        return math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0)
    return sdf


def wrap_thumb(arm, pose, sdf, far_side):
    """Lay the thumb round a gripped handle, its tip making for the side away from the palm."""
    tip = arm.verts_of("thumb3")
    ids = arm.digit_verts("thumb")

    def goal(thumb, _chain):
        near = min(sdf(thumb[i]) for i in tip)
        away = (sum((thumb[i] for i in tip), Vector()) / len(tip) - far_side).length
        sunk = sum(max(0.0, -sdf(thumb[i]) - .0007) for i in ids)
        return abs(near - CONTACT) * 250 + away * 60 + sunk * 900

    return thumb_search(arm, pose, goal, start=(45, 35, 20, 30, 40))


# ------------------------------------------------------------------------------------------------ flat under a thing
def flat_finger(arm, pose, digit, sdf):
    """A finger laid as straight as it can be against the underside of a thing."""
    ids = arm.digit_verts(digit)
    low, high = -45.0, 45.0
    for _ in range(12):
        mid = (low + high) / 2
        arm.finger(pose, digit, (mid, 4, 3))
        if lowest(sdf, arm.points(pose, ids)) < CONTACT:
            high = mid
        else:
            low = mid
    arm.finger(pose, digit, (low, 4, 3))


# ------------------------------------------------------------------------------------------------ tapping
def mirrored_pose(pose):
    """A left arm's pose for the right arm."""
    def flip(q):
        return Quaternion((q.w, q.x, -q.y, -q.z))
    return {"elbow": Vector((-pose["elbow"].x, *pose["elbow"][1:])), "lower": flip(pose["lower"]), "hand": flip(pose["hand"]),
            "local": {name[:-2] + "_r": flip(q) for name, q in pose["local"].items()}}


def tapper(arm):
    """The right hand as a pointing hand, and the index tip's place from the wrist in the rest directions."""
    solved = json.loads((fh.OUT / "poses_poses.json").read_text(encoding="utf-8"))["point"]
    pose = dict(arm.rest(), local=mirrored_pose(unpacked(solved))["local"])
    first = arm.frame.look["fingers"][0]
    arm.finger(pose, first, (6, 10, 8))
    wrist = arm.head[f"hand_{arm.side}"]
    ids = arm.verts_of(f"{first}3")
    end = max(ids, key=lambda i: (arm.skin.verts[i] - arm.head[f"{first}_01_{arm.side}"]).length)
    return pose, arm.points(pose, [end])[end] - wrist


def tap(arm, base, tip, disc, target, others):
    """The forefinger on the disc's face at target (toward the viewer, toward the left); returns (pose, missing mm, gap mm)."""
    goal = disc.at(*target, disc.top)
    flat = goal - arm.shoulder
    flat = (flat - disc.n * flat.dot(disc.n)).normalized()
    hand_ids = [i for i in range(len(arm.skin.verts))]

    def place(q, fine):
        yaw, pitch, roll = q
        along = rot(disc.n, yaw) @ flat
        side = along.cross(disc.n).normalized()
        along = rot(side, -pitch) @ along
        back = rot(along, roll) @ (disc.n - along * disc.n.dot(along)).normalized()
        turn = arm.hand_turn(along, back)
        pose = dict(base, local=dict(base["local"]))
        wrist = goal - turn @ tip
        missing = arm.reach(wrist, turn, pose)
        if fine and not missing:
            for _ in range(4):
                low = lowest(disc.face, arm.points(pose))
                if abs(low - CONTACT) < 2e-4:
                    break
                wrist += disc.n * (CONTACT - low)
                missing = arm.reach(wrist, turn, pose)
        return pose, missing

    def cost(q):
        pose, missing = place(q, False)
        points = arm.points(pose, hand_ids)
        crowd = sum(max(0.0, .012 - (points[i] - p).length) for i in points for p in others[::7]) if others else 0.0
        return (missing * 3000 + arm.strain(pose) * .2 + depth(disc.face, points, .0015) * 150 + crowd * 3
                + abs(q[0] - 35) * .004 + abs(q[1] - 42) * .004 + abs(q[2] - arm.sgn * -15) * .002)

    best, _v = climb(cost, [30, 42, 15], [(-70, 70), (18, 70), (-70, 70)], 140, .2)
    pose, missing = place(best, True)
    ids = arm.verts_of(f"{arm.frame.look['fingers'][0]}3")
    gap = lowest(disc.face, arm.points(pose, ids))
    return pose, missing * 1000, gap * 1000


# ------------------------------------------------------------------------------------------------ running
def packed(pose):
    return {"elbow": list(pose["elbow"]), "lower": list(pose["lower"]), "hand": list(pose["hand"]),
            "local": {k: list(v) for k, v in pose["local"].items()}}


def unpacked(data):
    return {"elbow": Vector(data["elbow"]), "lower": Quaternion(data["lower"]), "hand": Quaternion(data["hand"]),
            "local": {k: Quaternion(v) for k, v in data["local"].items()}}


def arms(race="grey"):
    frame = fh.Frame(looks.LOOKS[race])
    return {side: Arm(frame, side, skin) for side, skin in fh.arm_skins(frame).items()}


def report(label, arm, pose):
    pairs, deep, worst = crossings(arm, pose)
    bend, aside, elbow = arm.angles(pose)
    off = abs((pose["elbow"] - arm.shoulder).length - arm.upper) * 1000
    print(f"ARM {label} {arm.side}: wrist bend {bend:.0f} aside {aside:.0f}, elbow {elbow:.0f} deg, elbow off sphere {off:.2f} mm; "
          f"crossing pairs {pairs}, deepest {deep:.1f} mm {worst}")


def nearest(arm, pose, from_part, keep):
    points = arm.points(pose)
    found = tree(arm, points, keep)
    return min(found.find_nearest(points[i])[3] - 2 * inside(found, points[i]) for i in arm.verts_of(from_part)) * 1000


def measure_pose(arm, name, pose):
    report(name, arm, pose)
    names = arm.frame.look["fingers"]
    if name == "fist":
        gaps = [nearest(arm, pose, f"{d}3", lambda part: part == "palm") for d in names]
        print("FIST fingertip to palm mm:", [round(g, 1) for g in gaps])
    if name == "ball":
        sdf = lambda p: (p - ball_point(arm)).length - arm.frame.look["ball"]
        print("BALL gap mm (under 0: through it):", {d: round(lowest(sdf, arm.points(pose, arm.digit_verts(d))) * 1000, 1)
                                                      for d in (*names, "thumb")})
    if name == "pinch":
        print(f"PINCH gap mm: {nearest(arm, pose, 'thumb3', lambda part: part == names[0] + '3'):.2f}")


def run_poses(pair):
    out = {}
    for name in ("open", "fist", "point", "pinch", "grip", "ball"):
        pose = make_pose(pair["l"], name)
        measure_pose(pair["l"], name, pose)
        out[name] = packed(pose)
    return out


def surface(arm, points):
    """Vertices, edge middles and face centres of the posed skin."""
    out = list(points.values())
    for ids, _p, _r in arm.skin.faces:
        corners = [points[i] for i in ids]
        out.append(sum(corners, Vector()) / len(corners))
        out += [(a + b) / 2 for a, b in zip(corners, corners[1:] + corners[:1])]
    return out


def main():
    pair = arms()
    fh.OUT.mkdir(parents=True, exist_ok=True)
    (fh.OUT / "poses_poses.json").write_text(json.dumps(run_poses(pair)), encoding="utf-8")


if __name__ == "__main__":
    main()
