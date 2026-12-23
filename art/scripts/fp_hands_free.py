"""The free first-person hands' poses, solved on the skin: open (relaxed), fist, point, pinch, grip (a 3 cm handle) and a held ball.

Run (headless bpy):  python art/scripts/fp_hands_free.py [open fist point pinch grip ball]   -> art/data/fp_hand_poses.json (those named)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands as fh               # noqa: E402  (the path comes first)
import fp_hands_looks as looks      # noqa: E402
import fp_hands_pose as fp          # noqa: E402
import fp_hands_views as views      # noqa: E402
import skin_measure                 # noqa: E402
from mathutils import Matrix, Vector        # noqa: E402
from mathutils.bvhtree import BVHTree           # noqa: E402

DEEP = .008          # m behind the thumb and forefinger: a look that gets so far between them looks into the hand
BELOW = Vector((-.5, .6, .6)).normalized()           # looking in from three-quarters below, as the fist is pictured
VIEWS = (Vector((0, 1, 0)), Vector((-.15, 1, -.3)).normalized())     # looking in from the thumb's side: level, and as the fist is pictured
OPEN = {"index": ((6, 12, 8), -5), "middle": ((9, 14, 9), 0), "ring": ((13, 17, 11), 5)}      # curls, spread
OPEN_THUMB = (-6, 2, 0, 8, 10)
# The closed hands. The thumb lies along the outside of LAID's finger, nearly straight: it starts from angles found to close the hand (down,
# toward the little finger, twist, then the two outer joints) and its end joint bends little. The fist's fingers start curled with their tips
# on the palm (knuckle, middle joint, end, spread each); Point's two curled fingers bend less at the knuckle, or the web to the straight
# first finger folds back on itself.
LAID = {"fist": "index", "point": "middle"}
# The thumb's segments that pass its finger and lie on it: below a straight first finger only the pad reaches the middle one.
TOUCHING = {"fist": (3, 2), "point": (3,)}
THUMB_RANGE = [(-60, 70), (-30, 90), (-60, 60), (0, 62), (0, 62)]
LAID_RANGE = [(-60, 30), (-30, 60), (-40, 40), (10, 45), (0, 25)]
LAID_START = {"fist": (-24.64, 10.74, -8.81, 22.5, 21.95), "point": (-28.9, 10.6, 39.2, 33.5, 6.2)}
FIST_START = (64.5, 110, 59.94, .62, 56.01, 106.59, 57.63, 2.22, 71.18, 95.88, 59.33, -3.26)
FIST_RANGE = [(45, 85), (85, 110), (10, 60), (-6, 8), (45, 85), (85, 110), (10, 60), (-6, 6), (45, 85), (85, 110), (10, 60), (-8, 6)]
POINT_FINGERS = {"middle": (41, 100, 66, -1.3), "ring": (36, 100, 66, -4)}
HOLLOW = {"fist": .03, "point": .01}     # what a mm2 of hollow costs the thumb: the fist has the more of it to close
CREASE = .25                    # the least area share of a triangle shut inside a fully closed finger's crease
# The held ball: its place from where a resting palm would carry it (x, y, z in m), for each finger the knuckle, the middle and end joints
# and the spread, then the thumb.
BALL_FINGER = [(-10, 80), (25, 45), (10, 25), (-10, 10)]
BALL_LIMITS = [(-.02, .03), (-.015, .015), (-.02, .012)] + BALL_FINGER * 3 + THUMB_RANGE
BALL_START = [0, 0, 0] + [30, 35, 20, 0] * 3 + [45, 35, 20, 30, 40]


class Sight:
    """Parallel rays from one side over the hand past the wrist, and the background they shut in."""

    def __init__(self, arm, points, way, step):
        way = Vector((way.x * arm.sgn, way.y, way.z))
        self.way, self.step = way, step
        self.across = way.cross(fp.Z).normalized()
        self.up = self.across.cross(way)
        wrist = arm.head[f"hand_{arm.side}"].x
        ahead = [p for p in points.values() if (p.x - wrist) * arm.sgn > 0]
        spans = [(min(p.dot(v) for p in ahead), max(p.dot(v) for p in ahead)) for v in (self.across, self.up)]
        self.low = [s[0] - step for s in spans]
        self.size = [int((s[1] - s[0]) / step) + 3 for s in spans]

    def misses(self, found, cells=None):
        """The cells whose ray passes the mesh by."""
        cells = cells if cells is not None else [(i, k) for i in range(self.size[0]) for k in range(self.size[1])]
        out = set()
        for i, k in cells:
            start = self.across * (self.low[0] + i * self.step) + self.up * (self.low[1] + k * self.step) - self.way * .6
            if found.ray_cast(start, self.way)[0] is None:
                out.add((i, k))
        return out

    def shut_in(self, miss):
        """mm2 of the missed cells that do not reach the picture's edge."""
        edge = [c for c in miss if c[0] in (0, self.size[0] - 1) or c[1] in (0, self.size[1] - 1)]
        outside = set(edge)
        while edge:
            i, k = edge.pop()
            for near in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
                if near in miss and near not in outside:
                    outside.add(near)
                    edge.append(near)
        return len(miss - outside) * (self.step * 1000) ** 2


def eye_way(name):
    """The way a ray from the player's eyes runs through a free hand, in the left arm's rest directions."""
    roll, turn, pitch = views.EYE[name]
    placed = (Matrix.Rotation(math.radians(-turn), 3, "Z") @ Matrix.Rotation(math.radians(-pitch), 3, "X")
              @ Matrix.Rotation(math.radians(roll), 3, "Y") @ Matrix.Rotation(math.radians(-90), 3, "Z"))
    return placed.inverted() @ Vector(views.EYE_HANDS).normalized()


def hull(points):
    """The corners, in turn, of the smallest convex outline round 2D points."""
    def half(order):
        out = []
        for p in order:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) <= (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]):
                out.pop()
            out.append(p)
        return out[:-1]

    order = sorted(set(points))
    return half(order) + half(order[::-1])


def hollow(found, faces, points, finger, way, step=.0015):
    """mm2 of the outline round the thumb and the finger, seen along way, where one looks between them past DEEP: into the hand's hollow
    or through it. found is the tree of faces, points the posed points, finger the ids of the two digits."""
    across = way.orthogonal().normalized()
    up = way.cross(across)
    near = sorted(points[i].dot(way) for i in finger)[len(finger) // 2] + DEEP
    edge = hull([(points[i].dot(across), points[i].dot(up)) for i in finger])
    sides = list(zip(edge, edge[1:] + edge[:1]))
    low = [min(p[k] for p in edge) for k in (0, 1)]
    size = [int((max(p[k] for p in edge) - low[k]) / step) + 1 for k in (0, 1)]
    seen = 0
    for i in range(size[0]):
        for k in range(size[1]):
            u, v = low[0] + i * step, low[1] + k * step
            if any((b[0] - a[0]) * (v - a[1]) < (b[1] - a[1]) * (u - a[0]) for a, b in sides):
                continue
            hit, _n, face, _d = found.ray_cast(across * u + up * v - way * .6, way)
            seen += hit is None or (hit.dot(way) > near and not set(faces[face]) <= finger)
    return seen * (step * 1000) ** 2


def relaxed(arm):
    pose = arm.rest()
    for digit, (curls, spread) in OPEN.items():
        arm.finger(pose, digit, curls, spread)
    arm.thumb(pose, OPEN_THUMB)
    return pose


def flaws(arm, points, creased=()):
    """How far the hand (the arm aside) is from the skin's limits: crossing triangles, edges folded past them, triangles squeezed. The
    creased digits' own triangles may be squeezed to CREASE."""
    mine = {n for n, (_ids, part, _role) in enumerate(arm.skin.faces) if part != "arm"}
    inner = {n for n in mine if arm.skin.faces[n][1].rstrip("123") in creased}
    folded = sum(max(0.0, fold - (skin_measure.FOLD - 1)) for fold in arm.shape.folds(points, mine))
    thin = sum(max(0.0, skin_measure.AREA + .005 - share) for share in arm.shape.shares(points, sorted(mine - inner)))
    thin += sum(max(0.0, CREASE + .005 - share) for share in arm.shape.shares(points, sorted(inner)))
    return len(skin_measure.crossing(points, arm.shape.faces, mine)) * 3 + folded * .5 + thin * 100


def curled(arm, pose, angles):
    """The fingers of {digit: (knuckle, middle joint, end, spread)} set in the pose."""
    for digit, (knuckle, middle, end, spread) in angles.items():
        arm.finger(pose, digit, (knuckle, middle, min(end, middle * fp.END)), spread)


def fist_fingers(arm):
    """The fist's three fingers: every tip on the palm, the skin within its limits."""
    digits = arm.frame.look["fingers"]

    def angles(q):
        return {digit: q[n * 4:n * 4 + 4] for n, digit in enumerate(digits)}

    def gaps(q):
        pose = arm.rest()
        curled(arm, pose, angles(q))
        points = fp.posed(arm, pose)
        palm = fp.tree(arm, points, lambda part: part == "palm")
        return points, [min(palm.find_nearest(points[i])[3] - 2 * fp.inside(palm, points[i]) for i in arm.verts_of(f"{d}3")) for d in digits]

    def cost(q):
        points, found = gaps(q)
        off = sum(max(0.0, abs(gap - .0005) - .0004) for gap in found)
        return off * 3000 + flaws(arm, points, digits) + sum(abs(a - b) for a, b in zip(q, FIST_START)) * .002

    best, _value = fp.climb(cost, FIST_START, FIST_RANGE, 1200, .05, 0)
    points, found = gaps(best)
    print("FIST fingers", [round(a) for a in best], "tip gaps mm", [round(g * 1000, 2) for g in found], "flaws",
          round(flaws(arm, points, digits), 2))
    return angles(best)


def openings(arm, name, points, step=.001):
    """{way: (enclosed see-through mm2, hollow mm2)} of a closed hand from the thumb's side, the eyes and three-quarters below."""
    faces = [ids for ids, part, _role in arm.skin.faces if part != "arm"]
    found = BVHTree.FromPolygons(points, faces)
    digits = set(arm.digit_verts("thumb")) | set(arm.digit_verts(arm.frame.look["fingers"][0]))
    hand = {i: points[i] for f in faces for i in f}
    out = {}
    for label, way in (("side", VIEWS[1]), ("eyes", eye_way(name)), ("below", BELOW)):
        sight = Sight(arm, hand, way, step)
        out[label] = (sight.shut_in(sight.misses(found)), hollow(found, faces, points, digits, sight.way, step * 1.5))
    return out


def lying(arm, name, points):
    """How the thumb lies on its finger: (m from the pad, m from the segment before it, m the tip stands past the finger, m the end of the
    thumb is inward of the finger's middle)."""
    digit = LAID[name]
    finger = fp.tree(arm, points, lambda part: part.startswith(digit))
    gaps = [min(finger.find_nearest(points[i])[3] - 2 * fp.inside(finger, points[i]) for i in arm.verts_of(f"thumb{n}")) for n in (3, 2)]
    past = max(points[i].x for i in arm.verts_of("thumb3")) - max(points[i].x for i in arm.digit_verts(digit))
    inward = fp.centre_of(points[i] for i in arm.verts_of("thumb3")).y - fp.centre_of(points[i] for i in arm.verts_of(f"{digit}2")).y
    return gaps[0], gaps[1], past, inward


def closed_cost(arm, name, base, q, creased):
    """The skin kept within its limits, the thumb lying along the outside of its finger, little to look into from any of the three ways."""
    pose = dict(base, local=dict(base["local"]))
    arm.thumb(pose, q)
    points = fp.posed(arm, pose)
    pad, stem, past, inward = lying(arm, name, points)
    off = sum(max(0.0, abs(gap) - .0007) for gap in (pad, stem)[:len(TOUCHING[name])]) * 8000 + max(0.0, past - .0045) * 20000 + max(0.0, inward) * 500
    seen = openings(arm, name, points, .002)
    return (flaws(arm, points, creased) * 10 + off + sum(see * .1 + hole * HOLLOW[name] for see, hole in seen.values())
            + sum(abs(a - b) for a, b in zip(q, LAID_START[name])) * .01)


def closed(arm, name):
    """The fist, or the same with the first finger straight."""
    base = arm.rest()
    if name == "fist":
        fingers, creased = fist_fingers(arm), arm.frame.look["fingers"]
    else:
        fingers, creased = POINT_FINGERS, ()
        arm.finger(base, arm.frame.look["fingers"][0], (0, 3, 2))
    curled(arm, base, fingers)
    starts = (LAID_START[name], (-33, 5, 10, 34, 9))
    found = [fp.climb(lambda q: closed_cost(arm, name, base, q, creased), start, LAID_RANGE, 600, .07, seed)
             for seed, start in enumerate(starts)]
    best = min(found, key=lambda t: t[1])[0]
    pose = dict(base, local=dict(base["local"]))
    arm.thumb(pose, best)
    points = fp.posed(arm, pose)
    print(name, "thumb", [round(a) for a in best], "cost", [round(v, 2) for _q, v in found], "flaws", round(flaws(arm, points, creased), 2),
          "pad, stem, past, inward mm", [round(v * 1000, 2) for v in lying(arm, name, points)],
          "(see-through, hollow) mm2", {k: [round(v) for v in pair] for k, pair in openings(arm, name, points).items()})
    return pose


def resting_ball(arm):
    """Where a ball lies with the palm resting on it, in the rest directions: under the knuckles."""
    at = arm.head["hand_l"] + Vector((.068, -.008, 0))
    palm = [p for i, p in arm.points(arm.rest()).items() if i in arm.parts["palm"]]
    radius, low, high = arm.frame.look["ball"], -.09, -.02          # z from the wrist
    for _ in range(24):
        down = (low + high) / 2
        at.z = arm.head["hand_l"].z + down
        low, high = (low, down) if min((p - at).length for p in palm) - radius < fp.CONTACT else (down, high)
    at.z = arm.head["hand_l"].z + low
    return at


def ball_centre(arm):
    """Where the middle of the held ball is, in the rest directions: as the kept pose has it."""
    return arm.head["hand_l"] + Vector(fp.saved()["ball"]["ball_at"])


class Ball:
    """A ball held in the fingertips and the thumb: the cost of the angles of BALL_LIMITS."""

    def __init__(self, arm):
        self.arm, self.base, self.radius = arm, resting_ball(arm), arm.frame.look["ball"]
        self.faces = [ids for ids, part, _role in arm.skin.faces if part != "arm"]
        self.pads = [arm.verts_of(f"{digit}3") for digit in (*arm.frame.look["fingers"], "thumb")]

    def at(self, q):
        return self.base + Vector(q[:3])

    def pose(self, q):
        pose = self.arm.rest()
        for n, digit in enumerate(self.arm.frame.look["fingers"]):
            knuckle, middle, end, spread = q[3 + n * 4:7 + n * 4]
            self.arm.finger(pose, digit, (knuckle, middle, min(end, middle * fp.END)), spread)
        self.arm.thumb(pose, q[15:])
        return pose

    def contacts(self, q, points):
        """m from the ball of each pad (fingers, then thumb), and the depths past 0.8 mm of everything sunk in it."""
        at, radius = self.at(q), self.radius
        gaps = [min((points[i] - at).length for i in pad) - radius for pad in self.pads]
        probes = [points[i] for f in self.faces for i in f] + [(points[a] + points[b] + points[c]) / 3 for a, b, c in self.faces]
        return gaps, sum(max(0.0, radius - (p - at).length - .0008) for p in probes)

    def cost(self, q, shaped=False):
        arm, at = self.arm, self.at(q)
        points = fp.posed(arm, self.pose(q))
        gaps, sunk = self.contacts(q, points)
        past = sum(max(0.0, points[i].x - at.x - self.radius) + max(0.0, at.z - self.radius - points[i].z) for pad in self.pads for i in pad)
        value = sum(max(0.0, abs(g) - .0007) for g in gaps) * 3000 + sunk * 400 + past * 100
        return value + (flaws(arm, points) if shaped else 0)


def ball(arm):
    """The ball and the hand round it: fingers bent at all three joints, every pad on the ball."""
    held = Ball(arm)
    rough = [fp.climb(held.cost, BALL_START, BALL_LIMITS, 2500, .12, seed) for seed in range(3)]
    best, _value = min(rough, key=lambda t: t[1])
    best, _value = fp.climb(lambda q: held.cost(q, True), best, BALL_LIMITS, 500, .03, 0)
    pose = held.pose(best)
    points = fp.posed(arm, pose)
    gaps, sunk = held.contacts(best, points)
    print("BALL angles", [round(a) for a in best[3:]], "at mm", [round(v * 1000, 1) for v in held.at(best) - arm.head["hand_l"]],
          "pad gaps mm", [round(g * 1000, 2) for g in gaps], "sunk", round(sunk * 1000, 2), "flaws", round(flaws(arm, points), 2))
    pose["ball_at"] = list(held.at(best) - arm.head["hand_l"])
    return pose


def pinched(arm):
    """The first finger bent toward the thumb, the thumb's pad against its tip."""
    pose, first = arm.rest(), arm.frame.look["fingers"][0]
    for digit, curls, spread in zip(arm.frame.look["fingers"], ((38, 52, 32), (24, 34, 20), (30, 42, 26)), (0, 2, 6)):
        arm.finger(pose, digit, curls, spread)
    index = fp.tree(arm, arm.points(pose), lambda part: part == f"{first}3")
    end = fp.tip_end(arm, first)
    tip = arm.points(pose, [end])[end]
    mine = arm.verts_of("thumb3")

    def goal(thumb, _chain):
        gap = min(index.find_nearest(thumb[i])[3] - 2 * fp.inside(index, thumb[i]) for i in mine)
        return abs(gap - fp.CONTACT) * 400 + (fp.centre_of(thumb[i] for i in mine) - tip).length * 15

    fp.thumb_search(arm, pose, goal, start=(25, 15, 0, 25, 30))
    print(f"pinch gap mm {min(index.find_nearest(p)[3] for p in arm.points(pose, mine).values()) * 1000:.2f}")
    return pose


def gripped(arm):
    """Closed on a 3 cm handle that runs across the palm at the slot."""
    pose = arm.rest()
    at = handle_point(arm)
    sdf = fp.handle_sdf(at, fp.Y)
    for digit in arm.frame.look["fingers"]:
        fp.close_finger(arm, pose, digit, sdf)
    fp.wrap_thumb(arm, pose, sdf, at + Vector((0, -.022, -(fp.HANDLE_R + .006))))
    print(f"grip deepest mm {min(map(sdf, fp.surface(arm, arm.points(pose)))) * 1000:.2f}")
    return pose


def handle_point(arm, x=.070):
    """Where a gripped handle's axis crosses the hand, in the rest pose's directions."""
    return arm.head[f"hand_{arm.side}"] + Vector((arm.sgn * x, -.004, -(arm.frame.look["under"] + fp.HANDLE_R - .0005)))


def solve(arm, name):
    made = {"open": relaxed, "ball": ball, "pinch": pinched, "grip": gripped}
    pose = made[name](arm) if name in made else closed(arm, name)
    pairs, deep, worst = fp.crossings(arm, pose)
    print(name, "crossing pairs", pairs, "deepest mm", round(deep, 1), worst, flush=True)
    return pose


def main(argv):
    """The named poses solved again, the others kept."""
    frame = fh.Frame(looks.LOOKS["grey"])
    arm = fp.Arm(frame, "l", fh.arm_skins(frame)["l"])
    for name in argv or ("open", "fist", "point", "pinch", "grip", "ball"):
        pose = solve(arm, name)
        fp.keep(name, fp.packed(pose) | {key: pose[key] for key in ("ball_at",) if key in pose})


if __name__ == "__main__":
    main(sys.argv[1:])
