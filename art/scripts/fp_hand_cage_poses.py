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
# A thumb across the front leaves the curl open to the side (the bones are too short), so it is the loose fist: the thumb lies along the side of the first bent finger
# and shuts its curl, the end on that finger's middle joint. Where the thumb's last joint and its end go: share along the finger's middle
# bone, then millimeters from there.
THUMB_AT = {"fist": ((.83, (-2, -13, 2)), (0, (2, -7, -10))), "point": ((.83, (-2, -14, 0)), (0, (1, -6, -8)))}
TWIST = 32
THUMB_LIMITS = [(-70, 60), (-30, 90), (-60, 60), (0, 60), (0, 62)]
THUMB_STARTS = ((-15, 0, 0, 5, 20), (-5, 8, 20, 30, 48), (-20, 10, 0, 35, 45), (0, 15, 50, 30, 35), (-30, 40, 30, 30, 30), (-16, 30, 7, 13, 24))


# After that solve the thumb's two outer joints bend on together, by as much (degrees, at most) as keeps the skin clear of the fingers.
MORE, CLEAR = 20, 1.0           # CLEAR: mm of skin inside skin allowed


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
        self.sights = [fist.Sight(arm, posed, way, .0025) for way in fist.VIEWS]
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
    curled = [d for d in cage.GREY["fingers"] if name == "fist" or d != "index"]
    if name == "point":
        arm.finger(pose, "index", (0, 3, 3))
    print(name, "last joints", {digit: curl(arm, pose, digit) for digit in curled})
    Beside(arm, pose, curled[0], THUMB_AT[name]).solve()
    hook(arm, pose)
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
