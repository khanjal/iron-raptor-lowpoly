"""The free first-person hands' poses, solved on the skin: open (relaxed), fist, point, pinch, grip (a 3 cm handle) and a held ball.

Run (headless bpy):  python art/scripts/fp_hands_free.py [open fist point pinch grip ball]   -> art/data/fp_hand_poses.json (those named)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands as fh               # noqa: E402  (the path comes first)
import fp_hands_looks as looks      # noqa: E402
import fp_hands_pose as fp          # noqa: E402
from mathutils import Vector        # noqa: E402
from mathutils.bvhtree import BVHTree           # noqa: E402

VIEWS = (Vector((0, 1, 0)), Vector((-.15, 1, -.3)).normalized())     # looking in from the thumb's side: level, and as the fist is pictured
OPEN = {"index": ((6, 12, 8), -5), "middle": ((9, 14, 9), 0), "ring": ((13, 17, 11), 5)}      # curls, spread
OPEN_THUMB = (-6, 2, 0, 8, 10)
CURLS = {"index": (55, 120, 4), "middle": (51, 121, 0), "ring": (46, 124, -4)}      # first two joints, spread
TOUCH = -.0004                                  # m: how far a closed fingertip presses into the palm
# A thumb across the front leaves the curl open to the side (the bones are too short), so it is the loose fist: the thumb lies along the side of the first bent finger
# and shuts its curl, the end on that finger's middle joint. Where the thumb's last joint and its end go: share along the finger's middle
# bone, then millimeters from there.
THUMB_AT = {"fist": ((.83, (-2, -13, 2)), (0, (2, -7, -10))), "point": ((.83, (-2, -14, 0)), (0, (1, -6, -8)))}
TWIST = 32
THUMB_LIMITS = [(-70, 60), (-30, 90), (-60, 60), (0, 60), (0, 62)]
THUMB_STARTS = ((-15, 0, 0, 5, 20), (-5, 8, 20, 30, 48), (-20, 10, 0, 35, 45), (0, 15, 50, 30, 35), (-30, 40, 30, 30, 30), (-16, 30, 7, 13, 24))


# After that solve the thumb's two outer joints bend on together, by as much (degrees, at most) as keeps the skin clear of the fingers.
MORE, CLEAR = 20, 1.0           # CLEAR: mm of skin inside skin allowed


class Sight:
    """Parallel rays from one side over the hand past the wrist, and the background they shut in."""

    def __init__(self, arm, points, way, step):
        way = Vector((way.x * arm.sgn, way.y, way.z))
        self.way, self.step = way, step
        self.across = way.cross(Z).normalized()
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


def see_through(arm, pose, step=.001):
    """The enclosed see-through of a posed hand from each of the VIEWS, in mm2."""
    points = arm.points(pose)
    found = fp.tree(arm, points, lambda part: part != "arm")
    out = []
    for way in VIEWS:
        sight = Sight(arm, points, way, step)
        out.append(sight.shut_in(sight.misses(found)))
    return out


def relaxed(arm):
    pose = arm.rest()
    for digit, (curls, spread) in OPEN.items():
        arm.finger(pose, digit, curls, spread)
    arm.thumb(pose, OPEN_THUMB)
    return pose


def curl(arm, pose, digit):
    """Roll one finger into the palm: the last joint closes until the tip touches."""
    points = arm.points(pose)
    palm = fp.tree(arm, points, lambda part: part == "palm")
    (first, second, spread), low, high = CURLS[digit], 0.0, 80.0
    tip = arm.verts_of(f"{digit}3")
    for _ in range(12):
        last = (low + high) / 2
        arm.finger(pose, digit, (first, second, last), spread)
        posed = arm.points(pose, tip)
        if min(palm.find_nearest(p)[3] - 2 * fp.inside(palm, p) for p in posed.values()) < TOUCH:
            high = last
        else:
            low = last
    arm.finger(pose, digit, (first, second, low), spread)
    return round(low)


def twisted(angles):
    """What a twist of the thumb's root costs: past TWIST degrees it drags the web outward."""
    return abs(angles[2]) * .03 + max(0.0, abs(angles[2]) - TWIST) * .5


class Beside:
    """The thumb laid along the first of the curled fingers: a cost, in millimeters, of its five angles."""

    def __init__(self, arm, pose, digit, places):
        self.arm, self.pose = arm, pose
        posed = arm.points(pose)
        chain = arm.chain(pose)
        self.finger = fp.tree(arm, posed, lambda part: part == f"{digit}2")
        self.rest = fp.tree(arm, posed, lambda part: part not in ("arm", "palm") and not part.startswith("thumb"))
        self.targets = [chain[f"{digit}_02_l"][1].lerp(chain[f"{digit}_03_l"][1], share) + Vector(off) / 1000 for share, off in places]
        self.outer = [f for f, part, _r in arm.skin.faces if part in ("thumb2", "thumb3")]
        self.ids = sorted({i for f in self.outer for i in f})
        order = {i: n for n, i in enumerate(self.ids)}
        self.packed = [[order[i] for i in f] for f in self.outer]
        self.sights = [Sight(arm, posed, way, .0025) for way in VIEWS]
        self.segment, self.end = arm.led_by("thumb_02_l"), arm.led_by("thumb_03_l")
        bent = [i for d in ("index", "middle") for i in arm.led_by(f"{d}_02_l")]
        self.level = fp.centre_of(posed[i] for i in bent).z          # the thumb's end stays on the palm's side of this

    def bones(self, angles):
        """The first, quick cost: the bones alone against the two targets."""
        self.arm.thumb(self.pose, angles)
        chain = self.arm.chain(self.pose)
        far = [(chain[f"thumb_{n}_l"][1] - target).length * 1000 for n, target in zip(("03", "04_leaf"), self.targets)]
        return sum(far) + sum(max(0.0, a - 45) for a in angles[3:]) * .25 + twisted(angles)

    def parts(self, angles):
        arm, pose = self.arm, self.pose
        arm.thumb(pose, angles)
        chain = arm.chain(pose)
        points = arm.points(pose, chain=chain)
        low, mid, tip = (chain[f"thumb_{n}_l"][1] for n in ("02", "03", "04_leaf"))
        ends = [points[i] for i in self.ids]
        gap = min(self.finger.find_nearest(p)[3] for p in ends)
        probes = [points[i] for i in self.ids] + fp.middles(points, self.outer)
        sunk = max(fp.inside(self.rest, p) for p in probes)
        crossed = len(self.rest.overlap(BVHTree.FromPolygons([points[i] for i in self.ids], self.packed)))
        palm = fp.tree(arm, points, lambda part: part != "arm" and not part.startswith("thumb"))
        lie = fp.lie_along(arm, points, self.segment, low, mid, palm)
        bend = sum(max(0.0, a - 45) for a in angles[3:])
        whole = fp.tree(arm, points, lambda part: part != "arm")
        hole = sum(sight.shut_in(sight.misses(whole)) for sight in self.sights)
        high = fp.centre_of(points[i] for i in self.end).z - self.level
        reach = sum((at - target).length for at, target in zip((mid, tip), self.targets))
        return {"hole": hole * .08, "reach": reach * 400, "gap": gap * 1000, "sunk": max(0.0, sunk * 1000 - .6) * 4, "crossed": crossed * .15,
                "lie": max(0.0, lie * 1000 - 2.5), "high": max(0.0, high * 1000 + 1.5) * 2, "bend": bend * .25, "twist": twisted(angles)}

    def solve(self):
        def cost(angles):
            return sum(self.parts(angles).values())

        starts = sorted((fp.climb(self.bones, start, THUMB_LIMITS, 3000, .2, seed) for seed, start in enumerate(THUMB_STARTS)), key=lambda t: t[1])
        print("THUMB bones", [([round(a) for a in angles], round(value, 1)) for angles, value in starts])
        tries = [fp.climb(cost, start, THUMB_LIMITS, 500, .06, seed) for seed, (start, _v) in enumerate(starts[:3])]
        best = min(tries, key=lambda t: t[1])[0]
        print("THUMB angles", [round(a) for a in best], {k: round(v, 1) for k, v in self.parts(best).items()}, "of", [round(v, 1) for _b, v in tries])


def hook(arm, pose):
    """Bend the thumb's last two joints together, the most (up to MORE degrees) that leaves the hand at most CLEAR mm inside itself."""
    bones = [f"thumb_0{n}_{arm.side}" for n in (2, 3)]
    start = [pose["local"][bone].copy() for bone in bones]
    flex = arm.axis("thumb", Vector((0, .7, -.7)))[1]
    for more in range(MORE, -1, -1):
        for bone, turn in zip(bones, start):
            pose["local"][bone] = turn @ fp.rot(flex, more)
        deep = fp.crossings(arm, pose)[1]
        if deep <= CLEAR or not more:
            break
    end = fp.tip_end(arm, "thumb")
    tip = arm.points(pose, [end])[end]
    palm = arm.points(pose, arm.verts_of("palm"))
    print(f"HOOK {more} deg, deepest {deep:.2f} mm; thumb tip past the knuckle row's thumb edge "
          f"{(min(p.y for p in palm.values()) - tip.y) * 1000:.1f} mm")


def closed(arm, name):
    """The fist, or the same with the index finger straight."""
    pose = arm.rest()
    curled = [d for d in arm.frame.look["fingers"] if name == "fist" or d != "index"]
    if name == "point":
        arm.finger(pose, "index", (0, 3, 3))
    print(name, "last joints", {digit: curl(arm, pose, digit) for digit in curled})
    Beside(arm, pose, curled[0], THUMB_AT[name]).solve()
    hook(arm, pose)
    pairs, deep, worst = fp.crossings(arm, pose)
    print(name, "see-through mm2 (level, pictured)", [round(v) for v in see_through(arm, pose)], "crossing pairs", pairs, round(deep, 1), worst)
    return pose


def ball_centre(arm):
    """Where the middle of a held ball is, in the rest directions: under the knuckles, the palm resting on it."""
    at = arm.head["hand_l"] + Vector((.068, -.008, 0))
    palm = [p for i, p in arm.points(arm.rest()).items() if i in arm.parts["palm"]]
    radius, low, high = arm.frame.look["ball"], -.09, -.02          # z from the wrist
    for _ in range(24):
        down = (low + high) / 2
        at.z = arm.head["hand_l"].z + down
        low, high = (low, down) if min((p - at).length for p in palm) - radius < fp.CONTACT else (down, high)
    at.z = arm.head["hand_l"].z + low
    return at


def ball(arm):
    """Fingers and thumb closed on the ball until they touch it."""
    pose, at, radius = arm.rest(), ball_centre(arm), arm.frame.look["ball"]

    def sdf(p):
        return (p - at).length - radius

    for digit, spread in zip(arm.frame.look["fingers"], (-6, 0, 6)):
        fp.close_finger(arm, pose, digit, sdf, spread)
    fp.wrap_thumb(arm, pose, sdf, at + Vector((0, -radius * .6, -radius * .8)))
    print("BALL gap mm", {d: round(min(map(sdf, fp.surface(arm, arm.points(pose)) if d == "all" else
                                           arm.points(pose, arm.digit_verts(d)).values())) * 1000, 2) for d in (*arm.frame.look["fingers"], "thumb", "all")})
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
        fp.keep(name, fp.packed(solve(arm, name)))


if __name__ == "__main__":
    main(sys.argv[1:])
