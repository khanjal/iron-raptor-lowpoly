"""One arm of the first-person pair, posed, and the helpers that lay a hand on a thing: used by the solvers (fp_hands_free.py,
fp_hands_device.py, fp_hands_slate.py) and by the clips of fp_hands.py. Everything is worked on the skin itself (linear blend, as an engine does
it), so what is measured is what is drawn. The solved poses are kept in art/data/fp_hand_poses.json.
"""

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
# the path comes first; fp_hands brings bpy in, and mathutils with it
import fp_hands as fh               # noqa: E402
import fp_hands_looks as looks      # noqa: E402
import skin_measure                 # noqa: E402
from mathutils import Matrix, Quaternion, Vector                    # noqa: E402
from mathutils.bvhtree import BVHTree                               # noqa: E402

X, Y, Z = fh.X, fh.Y, fh.Z
CONTACT = -0.0005
END = .66                                   # a finger's end joint bends at most this share of its middle joint
HANDLE_R, HANDLE_LEN = 0.015, 0.090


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
        self.shape = skin_measure.Shape(skin.verts, [tuple(ids) for ids, _p, _r in skin.faces])
        self.parts = {}
        for ids, part, _role in skin.faces:
            for i in ids:
                self.parts.setdefault(part, set()).add(i)
        thumb = set(self.digit_verts("thumb"))              # the thumb's faces and the web's, on their own: quick to measure
        web = [tuple(ids) for ids, _p, _r in skin.faces if thumb & set(ids)]
        self.web_ids = sorted({i for face in web for i in face})
        self.web = skin_measure.Shape(skin.verts, web)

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
        _, down = self.axis(digit, -Z)
        _, out = self.axis(digit, Y)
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
            other = tree(arm, points, lambda part, wanted=faces[b][1]: part == wanted)
            deepest = max([deepest] + [inside(other, p) for p in [points[v] for v in faces[a][0]] + middles(points, [faces[a][0]])])
    names = sorted({f"{faces[i][1]}/{faces[j][1]}" for i, j in pairs})
    return len(pairs), deepest * 1000, names[:6]


# ------------------------------------------------------------------------------------------------ thumb and fingers
THUMB_LIMITS = [(-45, 75), (-45, 70), (-60, 60), (-15, 70), (-15, 80)]


def posed(arm, pose):
    """Every point of the posed skin, in the skin's order."""
    points = arm.points(pose)
    return [points[i] for i in range(len(arm.skin.verts))]


def thumb_faces(arm):
    """The faces the thumb's joints shape: the thumb and the web to the palm."""
    ids = set(arm.digit_verts("thumb"))
    return {n for n, (face, _part, _role) in enumerate(arm.skin.faces) if ids & set(face)}


def skin_cost(arm, pose, cross_too=True):
    """What the thumb and its web lose of their shape in this pose (see skin_measure). Without crossing only those faces are posed."""
    if cross_too:
        return arm.shape.cost(posed(arm, pose), thumb_faces(arm))
    return arm.web.cost(arm.points(pose, arm.web_ids), None, False)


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
        deep = max(inside(skin, p) for p in probes)
        return goal(points, chain) + crossed * .25 + sunk * 60 + deep * 600 + calm + skin_cost(arm, pose)

    best, _v = min((climb(cost, [min(hi, max(lo, v)) for v, (lo, hi) in zip(s, limits)], limits, rounds, .18, seed)
                    for seed, s in enumerate((start, (40, 40, 30, 30, 40)))), key=lambda r: r[1])
    arm.thumb(pose, best)
    return best


def close_finger(arm, pose, digit, sdf, spread=0.0):
    """Wrap a finger on a surface: the knuckle turns until the skin touches, then the two outer joints together, the end joint always END of
    the middle one, so that no finger hooks."""
    curls = [0.0, 0.0, 0.0]
    for joint, top in enumerate((95, 100)):
        ids = arm.digit_verts(digit, joint + 1)
        low, high = -25.0 if joint == 0 else 0.0, float(top)
        for _ in range(12):
            mid = (low + high) / 2
            curls[joint] = mid
            curls[2] = curls[1] * END
            arm.finger(pose, digit, curls, spread)
            if lowest(sdf, arm.points(pose, ids)) < CONTACT:
                high = mid
            else:
                low = mid
        curls[joint] = low
        curls[2] = curls[1] * END
        arm.finger(pose, digit, curls, spread)
    return curls


# ------------------------------------------------------------------------------------------------ the elbow by its angle
def elbow_pose(arm, wrist, turn, phi, pose):
    """The elbow at angle phi of its circle round the line from the shoulder to the wrist; returns how far the wrist is out of reach."""
    line = wrist - arm.shoulder
    length, n = line.length, line.normalized()
    missing = max(0.0, length - (arm.upper + arm.fore))
    length = max(min(length, arm.upper + arm.fore - 1e-5), abs(arm.upper - arm.fore) + 1e-4)
    x = (arm.upper ** 2 - arm.fore ** 2 + length ** 2) / (2 * length)
    radius = math.sqrt(max(arm.upper ** 2 - x * x, 0))
    out = Vector((arm.sgn, 0, 0))
    a = (out - n * out.dot(n)).normalized()             # phi 0: the elbow straight out to the side
    b = n.cross(a)
    elbow = arm.shoulder + n * x + (a * math.cos(math.radians(phi)) + b * math.sin(math.radians(phi)) * arm.sgn) * radius
    d = (wrist - elbow).normalized()
    pose.update(elbow=elbow, hand=turn, lower=aim(arm.rest_x, Z, d, turn @ Z))
    return missing


def wrist_bend(arm, pose):
    """Degrees between the forearm and the hand."""
    return math.degrees((pose["lower"] @ arm.rest_x).angle(pose["hand"] @ arm.rest_x))


# ------------------------------------------------------------------------------------------------ digits against things
def tip_end(arm, digit):
    """The vertex at the very end of a digit."""
    root = arm.head[f"{digit}_01_{arm.side}"]
    return max(arm.verts_of(f"{digit}3"), key=lambda i: (arm.skin.verts[i] - root).length)


def centre_of(points):
    points = list(points)
    return sum(points, Vector()) / len(points)


def handle_sdf(at, axis):
    """The signed distance to a handle: its middle at, along axis."""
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


# ------------------------------------------------------------------------------------------------ kept poses
def mirrored_pose(pose):
    """A left arm's pose for the right arm."""
    def flip(q):
        return Quaternion((q.w, q.x, -q.y, -q.z))
    return {"elbow": Vector((-pose["elbow"].x, *pose["elbow"][1:])), "lower": flip(pose["lower"]), "hand": flip(pose["hand"]),
            "local": {name[:-2] + "_r": flip(q) for name, q in pose["local"].items()}}


def packed(pose):
    return {"elbow": list(pose["elbow"]), "lower": list(pose["lower"]), "hand": list(pose["hand"]),
            "local": {k: list(v) for k, v in pose["local"].items()}}


def unpacked(data):
    return {"elbow": Vector(data["elbow"]), "lower": Quaternion(data["lower"]), "hand": Quaternion(data["hand"]),
            "local": {k: Quaternion(v) for k, v in data["local"].items()}}


def saved():
    """The solved poses kept in the project."""
    return json.loads(fh.POSES.read_text(encoding="utf-8")) if fh.POSES.exists() else {}


def keep(name, value):
    """Write one solved pose (or hold) among the others."""
    poses = saved() | {name: value}
    fh.POSES.write_text(json.dumps(poses, indent=None, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


def surface(arm, points):
    """Vertices, edge middles and face centres of the posed skin."""
    out = list(points.values())
    for ids, _p, _r in arm.skin.faces:
        corners = [points[i] for i in ids]
        out.append(sum(corners, Vector()) / len(corners))
        out += [(a + b) / 2 for a, b in zip(corners, corners[1:] + corners[:1])]
    return out
