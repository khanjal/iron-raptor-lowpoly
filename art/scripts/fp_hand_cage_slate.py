"""The caged first-person hands holding the slate, a flat handheld display, at its two lower side edges: thumbs in front on the frame,
fingers behind. The slate is a plain block of the model's size made here; the grip points are parameters, so the model's Grip_L and Grip_R
can be put in (GRIP, or --grip across,up in meters from the slate's middle).

Run (headless bpy):  python art/scripts/fp_hand_cage_slate.py [--grip 0.22,-0.07] [--render-only]
                         -> out/fp/poses_cage_slate.json, out/fp/cage_slate_{eyes,above,behind,thumb}.png and the measurements
                     python art/scripts/fp_hand_cage_slate.py --sheet   -> out/fp/new_slate.png (needs Pillow, no Blender)
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands_views as base       # noqa: E402  (the path comes first)

OUT, SIZE = base.OUT, base.SIZE
SAVED = OUT / "poses_cage_slate.json"
WIDE, HIGH, THICK, CUT = .44, .28, .030, .045       # the block, and the chamfer at its corners
SIDE, EDGE = .035, .028                             # the frame's width at the sides, and over and under the screen
GRIP = (WIDE / 2, -.070)                            # on the side edge, half way through: (across from the middle, up)
DISTANCES = (.42, .38, .35, .32, .30, .28, .26, .24)        # m from the eyes, the farthest that the arms reach is taken
LOOK_DOWN = 14                                      # degrees: its middle a little below eye height
BEND = 40                                           # degrees the wrist may bend
VIEWS = {"eyes": "from the eyes", "above": "from the front and above", "behind": "from behind: the fingers", "thumb": "the left thumb"}


def outline():
    """The block's corners, seen from the front: (across, up)."""
    x, y = WIDE / 2, HIGH / 2
    return [(x - CUT, -y), (x, -y + CUT), (x, y - CUT), (x - CUT, y), (-x + CUT, y), (-x, y - CUT), (-x, -y + CUT), (-x + CUT, -y)]


class Slate:
    """The block before the eyes, tilted to face them. Its own axes: across (toward the viewer's left), up, out (toward the viewer)."""

    def __init__(self, distance):
        from mathutils import Vector
        a = math.radians(LOOK_DOWN)
        self.distance = distance
        self.c = Vector((0, -math.cos(a), -math.sin(a))) * distance
        self.s = Vector((1, 0, 0))
        self.n = -self.c.normalized()
        self.u = Vector((0, -math.sin(a), math.cos(a)))
        self.lines = []
        points = outline()
        for p, q in zip(points, points[1:] + points[:1]):
            length = math.dist(p, q)
            self.lines.append((p, ((q[1] - p[1]) / length, (p[0] - q[0]) / length), ((q[0] - p[0]) / length, (q[1] - p[1]) / length), length))

    def at(self, across, up, out=0.0):
        return self.c + self.s * across + self.u * up + self.n * out

    def local(self, p):
        v = p - self.c
        return v.dot(self.s), v.dot(self.u), v.dot(self.n)

    def face(self, p):
        """Signed distance to the block."""
        a, b, c = self.local(p)
        worst, near = -1.0, 1.0
        for (px, py), (nx, ny), (tx, ty), length in self.lines:
            worst = max(worst, (a - px) * nx + (b - py) * ny)
            along = min(length, max(0.0, (a - px) * tx + (b - py) * ty))
            near = min(near, math.hypot(a - px - tx * along, b - py - ty * along))
        flat, deep = near if worst > 0 else worst, abs(c) - THICK / 2
        return math.hypot(max(flat, 0), max(deep, 0)) + min(max(flat, deep), 0)

    def over_screen(self, p):
        """How far (m) a point in front of the block stands in over the screen from the frame."""
        a, b, c = self.local(p)
        return max(0.0, min(WIDE / 2 - SIDE - abs(a), HIGH / 2 - EDGE - abs(b))) if c > 0 else 0.0


def elbow_pose(fp, arm, wrist, turn, phi, pose):
    """The elbow at angle phi of its circle round the line from the shoulder to the wrist; returns how far the wrist is out of reach."""
    from mathutils import Vector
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
    pose.update(elbow=elbow, hand=turn, lower=fp.aim(arm.rest_x, fp.Z, d, turn @ fp.Z))
    return missing


def wrist_bend(arm, pose):
    """Degrees between the forearm and the hand."""
    return math.degrees((pose["lower"] @ arm.rest_x).angle(pose["hand"] @ arm.rest_x))


def place(fp, arm, slate, grip, q):
    """The left hand at q: the wrist from the grip (across, up, out), the hand's way (up, behind, roll) and the elbow."""
    across, up, out, rise, back, roll, phi = q
    r, k = math.radians(rise), math.radians(back)
    along = (-slate.s * math.cos(r) + slate.u * math.sin(r)) * math.cos(k) - slate.n * math.sin(k)
    normal = fp.rot(along, roll) @ (-slate.n - along * (-slate.n).dot(along)).normalized()
    pose = arm.rest()
    missing = elbow_pose(fp, arm, slate.at(grip[0] + across, grip[1] + up, out), arm.hand_turn(along, normal), phi, pose)
    return pose, missing


def arm_cost(fp, arm, slate, grip, pose, missing, body):
    """The arm and palm alone: within reach, the wrist easy, the finger roots behind the block and the thumb's root where it can get round."""
    chain = arm.chain(pose)
    bend = wrist_bend(arm, pose)
    points = arm.points(pose, body, chain)
    sunk = sum(max(0.0, -slate.face(p) - .001) for p in points.values())
    touch = min(map(slate.face, points.values()))
    cost = missing * 6000 + max(0.0, bend - (BEND - 3)) * .6 + bend * .004 + sunk * 250 + abs(touch - fp.CONTACT) * 150
    for digit, share in zip(arm.frame.look["fingers"], (1, 1, 1)):
        a, _b, c = slate.local(chain[f"{digit}_01_l"][1])
        cost += (abs(c + THICK / 2 + .011) * 120 + max(0.0, a - WIDE / 2 + .012) * 200) * share
    root = chain["thumb_01_l"][1]
    a, _b, c = slate.local(root)
    target = slate.at(grip[0] - .017, grip[1] + .030, THICK / 2 + .007)
    reach = (target - root).length
    cost += max(0.0, WIDE / 2 + .004 - a) * 200 + max(0.0, -.004 - c) * 120 + max(0.0, reach - .070) * 150 + max(0.0, .050 - reach) * 100
    elbow = pose["elbow"] - arm.shoulder
    return cost + max(0.0, elbow.z - .02) * 8 + max(0.0, -elbow.x * arm.sgn) * 20


def fingers(fp, arm, slate, pose):
    """Each finger closed on the back of the block, the spread that lays it closest."""
    for digit, usual in zip(arm.frame.look["fingers"], (-6, 0, 6)):
        ids = arm.digit_verts(digit)
        tries = []
        for spread in (usual, 0, usual * 2):
            curls = fp.close_finger(arm, pose, digit, slate.face, spread)
            points = arm.points(pose, ids)
            gaps = [min(map(slate.face, arm.points(pose, arm.verts_of(f"{digit}{n}")).values())) for n in (1, 2, 3)]
            sunk = sum(max(0.0, -slate.face(p) - .0009) for p in points.values())
            tries.append((sum(abs(g - fp.CONTACT) for g in gaps) + abs(gaps[2] - fp.CONTACT) * 3 + sunk * 5, list(curls), spread))
        _v, curls, spread = min(tries, key=lambda t: t[0])
        arm.finger(pose, digit, curls, spread)


def thumb(fp, arm, slate, grip, pose):
    """The thumb's pad on the frame in front, none of it over the screen. Returns its cost."""
    posed = arm.points(pose)
    rest = fp.tree(arm, posed, lambda part: not part.startswith("thumb") and part not in ("arm", "palm"))
    ids, pads = arm.digit_verts("thumb"), arm.verts_of("thumb3")
    outer = [f for f, part, _r in arm.skin.faces if part in ("thumb2", "thumb3")]
    target = slate.at(grip[0] - .017, grip[1] + .030, THICK / 2 + .006)

    def cost(angles):
        arm.thumb(pose, angles)
        points = arm.points(pose, ids)
        pad = fp.centre_of(points[i] for i in pads)
        probes = [points[i] for i in ids] + fp.middles(points, outer)
        dists = [slate.face(p) for p in probes]
        sunk = sum(max(0.0, -d - .0008) for d in dists) + max(0.0, -min(dists) - .0009) * 40
        into = max(fp.inside(rest, p) for p in probes)
        return (abs(min(slate.face(points[i]) for i in pads) - fp.CONTACT) * 600 + max(0.0, THICK / 2 - slate.local(pad)[2]) * 300
                + (pad - target).length * 15 + max(map(slate.over_screen, probes)) * 400 + sunk * 150 + max(0.0, into - .0008) * 600
                + (angles[3] ** 2 + angles[4] ** 2) * 3e-6)

    bounds = [(-60, 75), (-45, 80), (-60, 60), (-12, 55), (-12, 60)]
    starts = ([0, 0, 0, 10, 10], [-30, 20, 20, 20, 20], [30, 30, -20, 25, 25], [-10, 50, 30, 30, 30], [40, -10, -40, 15, 15])
    found = [fp.climb(cost, start, bounds, 500, .18, seed) for seed, start in enumerate(starts)]
    best, value = min(found, key=lambda r: r[1])
    arm.thumb(pose, best)
    return value


def solve(fp, arm, grip):
    body = arm.verts_of("palm", "arm")
    limits = [(-.01, .09), (-.08, .05), (-.05, .06), (-20, 60), (-10, 55), (-45, 45), (-100, 100)]
    starts = ([.04, -.02, .0, 15, 20, 0, -20], [.05, -.04, .01, 35, 30, 10, -50], [.03, .0, -.01, 0, 15, -10, 10], [.06, -.03, .02, 25, 35, 0, 40])
    for distance in DISTANCES:
        slate = Slate(distance)

        def cost(q, slate=slate):
            pose, missing = place(fp, arm, slate, grip, q)
            return arm_cost(fp, arm, slate, grip, pose, missing, body)

        found = sorted((fp.climb(cost, start, limits, 700, .15, seed) for seed, start in enumerate(starts)), key=lambda r: r[1])
        pose, missing = place(fp, arm, slate, grip, found[0][0])
        print(f"SLATE at {distance} m: out of reach {missing * 1000:.1f} mm, wrist bend {wrist_bend(arm, pose):.0f}, cost {found[0][1]:.2f}", flush=True)
        if missing < .0005 and wrist_bend(arm, pose) <= BEND:
            break
    tries = []
    for q, value in found[:3]:
        pose, missing = place(fp, arm, slate, grip, q)
        fingers(fp, arm, slate, pose)
        worth = thumb(fp, arm, slate, grip, pose)
        points = arm.points(pose)
        low = min(map(slate.face, fp.surface(arm, points)))
        gaps = sum(abs(min(map(slate.face, (points[i] for i in arm.verts_of(f"{d}3")))) - fp.CONTACT) for d in arm.frame.look["fingers"])
        total = value + worth + gaps * 300 + max(0.0, -low - .001) * 3000
        print("SLATE try", [round(v, 3) for v in q], "thumb", round(worth, 2), "tip gaps", round(gaps * 1000, 1), "deepest", round(low * 1000, 2), "total", round(total, 2), flush=True)
        tries.append((total, pose))
    return slate, min(tries, key=lambda t: t[0])[1]


def ease(fp, arm, slate, pose):
    """Draw the hand off the block, a little at a time, until no point of its skin stands more than 1 mm in it."""
    from mathutils import Vector
    step = 1e-5
    for _ in range(8):
        deep = min(fp.surface(arm, arm.points(pose)), key=slate.face)
        value = slate.face(deep)
        if value >= -.00095:
            break
        away = Vector([slate.face(deep + axis * step) - value for axis in (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))]).normalized()
        # the whole arm shifts: well under a millimeter at the shoulder
        pose["elbow"] = pose["elbow"] + away * (-.0009 - value)


def measure(fp, arm, slate, pose):
    points = arm.points(pose)
    mm = {d: round(min(map(slate.face, (points[i] for i in arm.digit_verts(d)))) * 1000, 2) for d in ("thumb", *arm.frame.look["fingers"])}
    mm |= {f"{d} tip": round(min(map(slate.face, (points[i] for i in arm.verts_of(f"{d}3")))) * 1000, 2) for d in ("thumb", *arm.frame.look["fingers"])}
    mm["palm and arm"] = round(min(map(slate.face, (points[i] for i in arm.verts_of("palm", "arm")))) * 1000, 2)
    screen = max(slate.over_screen(points[i]) for i in arm.digit_verts("thumb")) * 1000
    pairs, deep, worst = fp.crossings(arm, pose)
    print(f"SLATE distance {slate.distance} m, wrist bend {wrist_bend(arm, pose):.0f} deg (elbow {arm.angles(pose)[2]:.0f}); gaps mm {mm}; "
          f"deepest {min(map(slate.face, fp.surface(arm, points))) * 1000:.2f} mm; thumb over the screen {screen:.1f} mm; "
          f"hand in itself {deep:.1f} mm ({pairs} pairs {worst})", flush=True)


def block(studio, slate):
    """The plain block and its dark screen."""
    ring = outline()
    n = len(ring)
    verts = [slate.at(a, b, THICK / 2) for a, b in ring] + [slate.at(a, b, -THICK / 2) for a, b in ring]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    made = [studio.mesh("slate", verts, [f[::-1] for f in faces], ["grey_suit"] * len(faces))]
    x, y, c = WIDE / 2 - SIDE, HIGH / 2 - EDGE, .016
    screen = [(x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c), (-x + c, -y)]
    made.append(studio.mesh("screen", [slate.at(a, b, THICK / 2 + .0002) for a, b in screen], [list(range(7, -1, -1))], ["screen"]))
    return made


def shoot(studio, slate, grip, left):
    from mathutils import Vector
    fp, arm = studio.fp, studio.arms["l"]
    studio.stand = block(studio, slate)
    points = studio.pose("l", left)
    studio.pose("r", fp.mirrored_pose(left))
    studio.side_light(1)
    z, camera = Vector((0, 0, 1)), studio.camera.data
    for view in VIEWS:
        studio.objects["r"].hide_render = view == "thumb"
        camera.clip_start, camera.clip_end, camera.sensor_width, camera.sensor_fit = .01, 20, 36, "AUTO"
        if view == "thumb":
            near = [points[i] for i in arm.digit_verts("thumb")]
            studio.frame(near, slate.n * 1.0 + slate.s * .35 + slate.u * .15, slate.u, 1.7)
        else:
            camera.lens = 18 / math.tan(math.radians({"eyes": 90, "above": 50, "behind": 50}[view]) / 2)
            eye = {"eyes": Vector(), "above": slate.at(.22, .30, .50), "behind": slate.at(.16, .10, -.60)}[view]
            studio.aim(eye, slate.c, z)
        studio.render(f"cage_slate_{view}")


def sheet():
    from PIL import Image, ImageDraw
    whole = Image.new("RGB", (2 * SIZE, 2 * (SIZE + 30)), "white")
    pen = ImageDraw.Draw(whole)
    for n, (view, label) in enumerate(VIEWS.items()):
        x, y = n % 2 * SIZE, n // 2 * (SIZE + 30)
        whole.paste(Image.open(OUT / f"cage_slate_{view}.png"), (x, y + 30))
        pen.text((x + 10, y + 8), label, fill="black", font_size=18)
    whole.save(OUT / "new_slate.png")
    print("SHEET", OUT / "new_slate.png")


def main(argv):
    if "--sheet" in argv:
        sheet()
        return
    import fp_hand_cage_views as views
    grip = tuple(float(v) for v in argv[argv.index("--grip") + 1].split(",")) if "--grip" in argv else GRIP
    studio = views.CageStudio()
    fp, arm = studio.fp, studio.arms["l"]
    if "--render-only" in argv:
        data = json.loads(SAVED.read_text(encoding="utf-8"))
        slate, left = Slate(data["distance"]), fp.unpacked(data["l"])
    else:
        slate, left = solve(fp, arm, grip)
    ease(fp, arm, slate, left)
    SAVED.write_text(json.dumps({"distance": slate.distance, "grip": grip, "l": fp.packed(left), "r": fp.packed(fp.mirrored_pose(left))}), encoding="utf-8")
    measure(fp, arm, slate, left)
    off = abs((left["elbow"] - arm.shoulder).length - arm.upper) * 1000
    print(f"SLATE upper arm length off {off:.2f} mm")
    shoot(studio, slate, grip, left)


if __name__ == "__main__":
    main(sys.argv[1:])
