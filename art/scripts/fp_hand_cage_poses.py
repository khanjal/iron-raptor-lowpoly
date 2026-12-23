"""The caged first-person hand's poses: open (relaxed), fist, point and a held ball, written for fp_hand_cage.py and its pictures.

Run (headless bpy):  python art/scripts/fp_hand_cage_poses.py   -> out/fp/poses_cage.json
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hand_cage as cage         # noqa: E402  (the path comes first)
import fp_hands as fh               # noqa: E402
import fp_hands_fist as fist        # noqa: E402
import fp_hands_pose as fp          # noqa: E402
from mathutils import Vector        # noqa: E402
from mathutils.bvhtree import BVHTree           # noqa: E402

OPEN = {"index": ((6, 12, 8), -5), "middle": ((9, 14, 9), 0), "ring": ((13, 17, 11), 5)}      # curls, spread
OPEN_THUMB = (-6, 2, 0, 8, 10)
CURLS = {"index": (55, 120, 4), "middle": (51, 121, 0), "ring": (46, 124, -4)}      # first two joints, spread
TOUCH = -.0004                                  # m: how far a closed fingertip presses into the palm
# The thumb folds over the front underside of the bent first finger: its two outer joints bent FLEX degrees, its end resting on the middle bones
# of the first two fingers, behind the knuckle line.
FLEX = (25, 42)
CORES = (("01", "02", .0056), ("02", "03", .0054), ("03", "04_leaf", .0046))     # a finger's bones and the thickness kept round each
TWIST = 45
THUMB_LIMITS = [(-70, 60), (-30, 90), (-60, 60), FLEX, FLEX]
THUMB_STARTS = ((-15, 0, 0, 30, 30), (-5, 8, 20, 33, 38), (-20, 10, 0, 35, 40), (0, 15, 30, 30, 35), (-30, 40, 20, 30, 30), (10, 30, 10, 35, 35))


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


def to_bone(p, a, b):
    """How far p is from the bone from a to b."""
    along = b - a
    return (p - a - along * min(1.0, max(0.0, (p - a).dot(along) / along.length_squared))).length


class Fold:
    """The thumb folded over the first of the curled fingers: a cost, in millimetres, of its five angles."""

    def __init__(self, arm, pose, digit):
        self.arm, self.pose = arm, pose
        posed = arm.points(pose)
        fingers = cage.GREY["fingers"]
        near = fingers[fingers.index(digit):][:2]
        self.side = fp.tree(arm, posed, lambda part: part.startswith(digit))
        self.bed = fp.tree(arm, posed, lambda part: part in {f"{d}2" for d in near})
        self.rest = fp.tree(arm, posed, lambda part: part not in ("arm", "palm") and not part.startswith("thumb"))
        bent = [posed[i] for d in near for i in arm.digit_verts(d)]
        self.front = max(p.x * arm.sgn for p in bent)
        self.floor = min(p.z for p in bent)
        chain = arm.chain(pose)
        self.under = (chain[f"{digit}_02_l"][1].y + chain[f"{digit}_03_l"][1].y) / 2      # the finger's own line: the end goes at least this far in
        self.outer = [f for f, part, _r in arm.skin.faces if part in ("thumb2", "thumb3")]
        self.ids = sorted({i for f in self.outer for i in f})
        order = {i: n for n, i in enumerate(self.ids)}
        self.packed = [[order[i] for i in f] for f in self.outer]
        self.sights = [fist.Sight(arm, posed, way, .001) for way in fist.VIEWS]
        self.segment, self.last = arm.led_by("thumb_02_l"), arm.led_by("thumb_03_l")

    def bones(self, angles):
        """The first, quick cost: the thumb's end against the front underside of the bed, and its middle joint beside the finger."""
        self.arm.thumb(self.pose, angles)
        chain = self.arm.chain(self.pose)
        mid, tip = (chain[f"thumb_{n}_l"][1] for n in ("03", "04_leaf"))
        off = abs(self.bed.find_nearest(tip)[3] - .004) + abs(self.side.find_nearest(mid)[3] - .005) + max(0.0, self.under - tip.y)
        return off * 1000 + twisted(angles)

    def parts(self, angles, whole_hand=True):
        arm, pose = self.arm, self.pose
        arm.thumb(pose, angles)
        chain = arm.chain(pose)
        points = arm.points(pose, chain=chain)
        low, mid, tip = (chain[f"thumb_{n}_l"][1] for n in ("02", "03", "04_leaf"))
        thumb = [points[i] for i in self.ids]
        end = [points[i] for i in self.last]
        rest = min(self.bed.find_nearest(p)[3] for p in end)
        press = min(self.side.find_nearest(points[i])[3] for i in self.segment)
        stray = max(self.rest.find_nearest(p)[3] for p in end)
        probes = thumb + fp.middles(points, self.outer)
        cores = [(chain[f"{d}_{a}_l"][1], chain[f"{d}_{b}_l"][1], r) for d in cage.GREY["fingers"] for a, b, r in CORES]
        into = [max(0.0, max(r - to_bone(p, a, b) for a, b, r in cores)) for p in probes]
        sunk = max(into)
        crossed = len(self.rest.overlap(BVHTree.FromPolygons(thumb, self.packed)))
        palm = fp.tree(arm, points, lambda part: part != "arm" and not part.startswith("thumb"))
        lie = fp.lie_along(arm, points, self.segment, low, mid, palm)
        past = max(p.x * arm.sgn for p in thumb) - (self.front - .002)
        hang = self.floor - .006 - min(p.z for p in thumb)
        hole = 0.0
        if whole_hand:
            whole = fp.tree(arm, points, lambda part: part != "arm")
            hole = sum(sight.shut_in(sight.misses(whole)) for sight in self.sights)
        # "lie": tools/vr_check.py allows 5 mm on an adult's hand, less on this smaller one
        return {"rest": rest * 1500, "press": press * 700, "stray": max(0.0, stray * 1000 - 11), "sunk": max(0.0, sunk * 1000 - .7) * 8 + sum(max(0.0, d * 1000 - .7) for d in into) * .3,
                "crossed": crossed * .15, "lie": max(0.0, lie * 1000 - 2.8) * 4,
                "past": max(0.0, past * 1000) * 2, "hang": max(0.0, hang * 1000),
                "beside": max(0.0, self.under - tip.y) * 1000, "hole": max(0.0, hole - 16) * .4, "twist": twisted(angles)}

    def solve(self):
        def cost(angles, whole=True):
            return sum(self.parts(angles, whole).values())

        starts = sorted((fp.climb(self.bones, start, THUMB_LIMITS, 2500, .2, seed) for seed, start in enumerate(THUMB_STARTS)), key=lambda t: t[1])
        tries = [fp.climb(lambda a: cost(a, False), start, THUMB_LIMITS, 600, .14, seed) for seed, (start, _v) in enumerate(starts)]
        tries = [fp.climb(cost, start, THUMB_LIMITS, 250, .05, seed) for seed, (start, _v) in enumerate(sorted(tries, key=lambda t: t[1])[:3])]
        best = min(tries, key=lambda t: t[1])[0]
        cost(best)
        print("THUMB angles", [round(a) for a in best], {k: round(v, 1) for k, v in self.parts(best).items()}, "of", [round(v, 1) for _b, v in tries])


def closed(arm, name):
    """The fist, or the same with the index finger straight."""
    pose = arm.rest()
    curled = [d for d in cage.GREY["fingers"] if name == "fist" or d != "index"]
    if name == "point":
        arm.finger(pose, "index", (0, 3, 3))
    print(name, "last joints", {digit: curl(arm, pose, digit) for digit in curled})
    Fold(arm, pose, curled[0]).solve()
    pairs, deep, worst = fp.crossings(arm, pose)
    print(name, "see-through mm2 (level, pictured)", [round(v) for v in fist.see_through(arm, pose)], "crossing pairs", pairs, round(deep, 1), worst)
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

    for digit, spread in zip(cage.GREY["fingers"], (-6, 0, 6)):
        fp.close_finger(arm, pose, digit, sdf, spread)
    fp.wrap_thumb(arm, pose, sdf, at + Vector((0, -radius * .6, -radius * .8)))
    print("BALL gap mm", {d: round(min(map(sdf, fp.surface(arm, arm.points(pose)) if d == "all" else
                                           arm.points(pose, arm.digit_verts(d)).values())) * 1000, 2) for d in (*cage.GREY["fingers"], "thumb", "all")})
    return pose


def main(argv):
    """The named poses solved again, the others kept."""
    frame = fh.Frame(fh.looks.LOOKS["grey"])
    arm = fp.Arm(frame, "l", cage.arm_skins(frame)["l"])
    poses = json.loads(cage.POSES.read_text(encoding="utf-8")) if cage.POSES.exists() else {}
    for name in argv or ("open", "fist", "point", "ball"):
        poses[name] = fp.packed(relaxed(arm) if name == "open" else ball(arm) if name == "ball" else closed(arm, name))
        cage.POSES.write_text(json.dumps(poses), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
