"""The caged first-person hands holding the slate (AD_GreySlate_01), a flat handheld display, at its two lower side edges: each thumb laid
on the front of the frame, pointing inward and up, fingers spread behind. The model's GLB is only read; its empties Grip_L and Grip_R are
the places of the hold.

Run (headless bpy):  python art/scripts/fp_hand_cage_slate.py [--device out/fp/in/final/AD_GreySlate_01.glb] [--render-only]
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
DEVICE = OUT / "in" / "final" / "AD_GreySlate_01.glb"
HALF = (.220, .140)                                 # half the slate's width and height
SCREEN = (.180, .110)                               # half the screen's: the thumbs stay outside it
DISTANCES = (.34, .32, .30, .28, .26)               # m from the eyes, the farthest that the hold works at is taken
LOOK_DOWN = 14                                      # degrees: its middle a little below eye height
BEND = 40                                           # degrees the wrist may bend
AT = (-.015, .010)                                  # the middle of the thumb's last segment from the grip: (toward the middle, up)
LAST = .029                                         # m: the thumb's last bone
THUMB = [(-60, 75), (-45, 80), (-70, 70), (-12, 60), (-12, 65)]
VIEWS = {"eyes": "from the eyes", "above": "from the front and above", "behind": "from behind: the fingers", "thumb": "the left thumb"}


class Model:
    """The slate's meshes in its own axes (x to the viewer's right, y back, z up), its grips and a signed distance to it."""

    def __init__(self, path):
        import bpy
        from mathutils import Matrix
        from mathutils.bvhtree import BVHTree
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        made = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        self.grips = {o.name: o.matrix_world.translation.copy() for o in made if o.name.startswith("Grip_")}
        self.objects = [o for o in made if o.type == "MESH"]
        self.trees, self.boxes = [], []
        for obj in self.objects:
            obj.data.transform(obj.matrix_world)
            obj.parent, obj.matrix_world = None, Matrix()
            verts = [v.co.copy() for v in obj.data.vertices]
            self.trees.append(BVHTree.FromPolygons(verts, [list(f.vertices) for f in obj.data.polygons]))
            self.boxes.append([(min(v[k] for v in verts), max(v[k] for v in verts)) for k in range(3)])
        for obj in made:
            if obj.type != "MESH":
                bpy.data.objects.remove(obj)

    @staticmethod
    def within(tree, p):
        """Whether p is inside a closed mesh: the majority of three rays cross it an odd number of times."""
        from mathutils import Vector
        odd = 0
        for way in ((.13, -1, .07), (.09, .21, 1), (1, .11, .17)):
            way, start, hits = Vector(way).normalized(), p, 0
            while hits < 40:
                at = tree.ray_cast(start, way)[0]
                if at is None:
                    break
                hits, start = hits + 1, at + way * 1e-6
            odd += hits % 2
        return odd >= 2

    def distance(self, p):
        near, inside = 1.0, 0.0
        for tree, box in zip(self.trees, self.boxes):
            gap = tree.find_nearest(p)[3]
            near = min(near, gap)
            if gap > inside and all(low <= v <= high for v, (low, high) in zip(p, box)) and self.within(tree, p):
                inside = gap
        return -inside if inside else near


class Slate:
    """The slate before the eyes, tilted to face them. Its place's axes: across (toward the viewer's left), up, out (toward the viewer)."""

    def __init__(self, model, distance):
        from mathutils import Vector
        a = math.radians(LOOK_DOWN)
        self.model, self.distance = model, distance
        self.c = Vector((0, -math.cos(a), -math.sin(a))) * distance
        self.s = Vector((1, 0, 0))
        self.n = -self.c.normalized()
        self.u = Vector((0, -math.sin(a), math.cos(a)))
        grip = model.grips["Grip_L"]
        self.grip = (-grip.x, grip.z, -grip.y)
        self.front = self.surface_at(self.grip[0] + AT[0], self.grip[1] + AT[1])
        self.back = -self.surface_at(self.grip[0] - .04, self.grip[1], back=True)

    def at(self, across, up, out=0.0):
        return self.c + self.s * across + self.u * up + self.n * out

    def local(self, p):
        v = p - self.c
        return v.dot(self.s), v.dot(self.u), v.dot(self.n)

    def surface_at(self, across, up, back=False):
        """How far out the front face (or the back face) stands at a place."""
        from mathutils import Vector
        start, way = Vector((-across, .5 if back else -.5, up)), Vector((0, -1 if back else 1, 0))
        hits = [hit.y for hit in (t.ray_cast(start, way)[0] for t in self.model.trees) if hit is not None]
        if not hits:
            return self.grip[2]                         # past the outline: the edge's own depth
        return max(hits) if back else -min(hits)

    def face(self, p):
        """Signed distance to the slate."""
        from mathutils import Vector
        a, b, c = self.local(p)
        return self.model.distance(Vector((-a, -c, b)))

    def over_screen(self, p):
        """How far (m) a point in front of the slate stands in over the screen from the frame."""
        a, b, c = self.local(p)
        return max(0.0, min(SCREEN[0] - abs(a), SCREEN[1] - abs(b))) if c > self.front - .010 else 0.0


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


def place(fp, arm, slate, q):
    """The left hand at q: the wrist from the grip (across, up, out), the hand's way (up, behind, roll), the elbow and the thumb's angles."""
    across, up, out, rise, back, roll, phi = q[:7]
    r, k = math.radians(rise), math.radians(back)
    along = (-slate.s * math.cos(r) + slate.u * math.sin(r)) * math.cos(k) - slate.n * math.sin(k)
    normal = fp.rot(along, roll) @ (-slate.n - along * (-slate.n).dot(along)).normalized()
    pose = arm.rest()
    wrist = slate.at(slate.grip[0] + across, slate.grip[1] + up, slate.grip[2] + out)
    missing = elbow_pose(fp, arm, wrist, arm.hand_turn(along, normal), phi, pose)
    arm.thumb(pose, q[7:12])
    return pose, missing


def thumb_off(fp, arm, slate, pose, shift):
    """How the thumb's last bone misses lying on the frame, pointing inward and up at 45 degrees: (m at its joint, m at its end,
    radians off the direction, the pad's turn from the face)."""
    from mathutils import Vector
    chain = arm.chain(pose)
    turn, joint = chain["thumb_03_l"]
    tip = chain["thumb_04_leaf_l"][1]
    middle = (slate.grip[0] + AT[0] + shift[0], slate.grip[1] + AT[1] + shift[1])
    half = LAST / 2 * math.sqrt(.5)
    ends = []
    for sign, radius in ((1, .0056), (-1, .0044)):              # the joint, outward and below; the end, inward and above
        across, up = middle[0] + sign * half, middle[1] - sign * half
        ends.append(slate.at(across, up, slate.surface_at(across, up) + radius))
    want = (slate.u - slate.s).normalized()
    pad = turn @ Vector((0, -.7, -.7)).normalized()
    return (joint - ends[0]).length, (tip - ends[1]).length, (tip - joint).angle(want), pad.dot(-slate.n)


def thumb_aim(fp, arm, slate, pose, shift):
    """The cost of thumb_off."""
    low, high, angle, pad = thumb_off(fp, arm, slate, pose, shift)
    return low * 400 + high * 500 + angle * 9 + max(0.0, .8 - pad) * 3


def arm_cost(fp, arm, slate, q, body):
    """The arm, palm and thumb: within reach, the wrist easy, the finger roots behind, the thumb laid on the frame."""
    pose, missing = place(fp, arm, slate, q)
    shift = q[12:14]
    chain = arm.chain(pose)
    bend = wrist_bend(arm, pose)
    points = arm.points(pose, body, chain)
    dists = [slate.face(p) for p in points.values()]
    cost = missing * 6000 + max(0.0, bend - (BEND - 3)) * .6 + bend * .004 + sum(max(0.0, -d - .001) for d in dists) * 240
    cost += max(0.0, -min(dists) - .001) * 300 + max(map(slate.over_screen, points.values())) * 300
    for digit in arm.frame.look["fingers"]:
        a, _b, c = slate.local(chain[f"{digit}_01_l"][1])
        cost += abs(c - (slate.back - .010)) * 90 + max(0.0, a - slate.grip[0] + .004) * 150
    elbow = pose["elbow"] - arm.shoulder
    cost += max(0.0, elbow.z - .02) * 8 + max(0.0, -elbow.x * arm.sgn) * 20
    return cost + thumb_aim(fp, arm, slate, pose, shift) + abs(shift[1]) * 15


def fingers(fp, arm, slate, pose):
    """Each finger closed on the back, spread as wide as still lays it there."""
    for digit, way in zip(arm.frame.look["fingers"], (-1, 0, 1)):
        tries = []
        for spread in (12, 9, 6):
            curls = fp.close_finger(arm, pose, digit, slate.face, way * spread)
            gaps = [min(map(slate.face, arm.points(pose, arm.verts_of(f"{digit}{n}")).values())) for n in (1, 2, 3)]
            sunk = sum(max(0.0, -slate.face(p) - .0009) for p in arm.points(pose, arm.digit_verts(digit)).values())
            miss = abs(gaps[2] - fp.CONTACT) * 4 + abs(gaps[1] - fp.CONTACT) + sunk * 5 + (12 - spread) * 1e-5
            tries.append((miss, list(curls), way * spread))
        _v, curls, spread = min(tries, key=lambda t: t[0])
        arm.finger(pose, digit, curls, spread)


def thirds(fp, arm, slate, pose, points):
    """The gap of each third of the thumb's last segment to the slate."""
    chain = arm.chain(pose)
    start, stop = chain["thumb_03_l"][1], chain["thumb_04_leaf_l"][1]
    axis = stop - start
    out = [1.0, 1.0, 1.0]
    for i in arm.verts_of("thumb3"):
        third = min(2, max(0, int(3 * (points[i] - start).dot(axis) / axis.length_squared)))
        out[third] = min(out[third], slate.face(points[i]))
    return out


def thumb(fp, arm, slate, pose, angles, shift):
    """The thumb's skin settled on the frame from the angles the bones gave."""
    posed = arm.points(pose)
    rest = fp.tree(arm, posed, lambda part: not part.startswith("thumb") and part not in ("arm", "palm"))
    ids = arm.digit_verts("thumb")
    outer = [f for f, part, _r in arm.skin.faces if part in ("thumb2", "thumb3")]

    def cost(angles):
        arm.thumb(pose, angles)
        points = arm.points(pose, ids)
        probes = [points[i] for i in ids] + fp.middles(points, outer)
        dists = [slate.face(p) for p in probes]
        sunk = sum(max(0.0, -d - .0008) for d in dists) + max(0.0, -min(dists) - .0009) * 40
        into = max(fp.inside(rest, p) for p in probes)
        lie = sum(abs(g - fp.CONTACT) for g in thirds(fp, arm, slate, pose, points))
        return (thumb_aim(fp, arm, slate, pose, shift) + lie * 500 + max(map(slate.over_screen, probes)) * 400 + sunk * 150
                + max(0.0, into - .0008) * 600)

    best, value = min((fp.climb(cost, angles, THUMB, 450, step, seed) for seed, step in enumerate((.05, .12, .2))), key=lambda r: r[1])
    arm.thumb(pose, best)
    return value


def solve(fp, arm, model):
    body = (arm.verts_of("palm", "arm") + arm.verts_of("thumb1"))[::2]
    shape = [(-.02, .09), (-.10, .04), (-.04, .07), (-15, 75), (-10, 65), (-80, 80), (-100, 100)]
    limits = shape + THUMB + [(-.006, .003), (-.04, .06)]
    starts = [q + [0, 0, 0, 15, 15, 0, 0] for q in ([.04, -.04, .02, 35, 25, 0, -20], [.05, -.06, .03, 50, 35, 20, -50],
                                                    [.03, -.03, .0, 20, 15, -30, 10], [.05, -.05, .01, 45, 30, 40, 40],
                                                    [.07, -.05, .02, 5, 35, 0, -20], [.08, -.03, .03, -5, 45, -20, -40])]
    found = None
    for distance in DISTANCES:
        slate = Slate(model, distance)

        def cost(q, slate=slate):
            return arm_cost(fp, arm, slate, q, body)

        first = starts if found is None else [q for q, _v in found[:3]] + starts[-3:]
        found = sorted((fp.climb(cost, start, limits, 1100, .14, seed) for seed, start in enumerate(first)), key=lambda r: r[1])
        pose, missing = place(fp, arm, slate, found[0][0])
        low, high, angle, _pad = thumb_off(fp, arm, slate, pose, found[0][0][12:])
        print(f"SLATE at {distance} m: out of reach {missing * 1000:.1f} mm, wrist bend {wrist_bend(arm, pose):.0f}, thumb joint "
              f"{low * 1000:.0f} mm, end {high * 1000:.0f} mm, {math.degrees(angle):.0f} deg off, cost {found[0][1]:.2f}", flush=True)
        if missing < .0005 and wrist_bend(arm, pose) <= BEND and max(low, high) < .007 and angle < math.radians(15):
            break
    tries = []
    for q, value in found[:3]:
        pose, missing = place(fp, arm, slate, q)
        fingers(fp, arm, slate, pose)
        worth = thumb(fp, arm, slate, pose, q[7:12], q[12:])
        points = arm.points(pose)
        low = min(map(slate.face, fp.surface(arm, points)))
        gaps = sum(abs(min(map(slate.face, (points[i] for i in arm.verts_of(f"{d}3")))) - fp.CONTACT) for d in arm.frame.look["fingers"])
        total = value + worth + gaps * 300 + max(0.0, -low - .001) * 3000
        print("SLATE try thumb", round(worth, 2), "tip gaps", round(gaps * 1000, 1), "deepest", round(low * 1000, 2), "total",
              round(total, 2), flush=True)
        tries.append((total, pose, q[12:]))
    _v, pose, shift = min(tries, key=lambda t: t[0])
    return slate, pose, shift


def ease(fp, arm, slate, pose):
    """Draw the hand off the slate, a little at a time, until no point of its skin stands more than 1 mm in it."""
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


def measure(fp, arm, slate, pose, shift):
    points = arm.points(pose)
    digits = arm.frame.look["fingers"]
    mm = {d: round(min(map(slate.face, (points[i] for i in arm.verts_of(f"{d}3")))) * 1000, 2) for d in ("thumb", *digits)}
    mm["palm and arm"] = round(min(map(slate.face, (points[i] for i in arm.verts_of("palm", "arm")))) * 1000, 2)
    chain = arm.chain(pose)
    along = chain["thumb_04_leaf_l"][1] - chain["thumb_03_l"][1]
    angle = math.degrees(math.atan2(along.dot(slate.u), -along.dot(slate.s)))
    pad = [slate.local(points[i]) for i in arm.verts_of("thumb3")]
    pairs, deep, _worst = fp.crossings(arm, pose)
    print(f"SLATE distance {slate.distance} m, wrist bend {wrist_bend(arm, pose):.0f} deg; gaps mm {mm}; thumb thirds "
          f"{[round(g * 1000, 2) for g in thirds(fp, arm, slate, pose, points)]}; thumb points {angle:.0f} deg up from inward, "
          f"last segment across {min(p[0] for p in pad) * 1000:.0f}..{max(p[0] for p in pad) * 1000:.0f} mm (screen 180, edge 220), "
          f"over the screen {max(slate.over_screen(points[i]) for i in arm.digit_verts('thumb')) * 1000:.1f} mm; "
          f"deepest {min(map(slate.face, fp.surface(arm, points))) * 1000:.2f} mm; hand in itself {deep:.1f} mm ({pairs} pairs)")
    middle = (slate.grip[0] + AT[0] + shift[0], slate.grip[1] + AT[1] + shift[1])
    d, tall = slate.distance, math.tan(math.radians(32.5))

    def fill(at):
        return f"{HALF[0] / at / (tall * 1.6) * 100:.0f} % of the width, {HALF[1] / at / tall * 100:.0f} % of the height"

    print(f"SLATE grip (across, up, out mm) {[round(v * 1000, 1) for v in slate.grip]}, front {slate.front * 1000:.1f}, back "
          f"{slate.back * 1000:.1f}; thumb wanted at {[round(v * 1000) for v in middle]}, shift {[round(v * 1000, 1) for v in shift]} mm; "
          f"upper arm off {abs((pose['elbow'] - arm.shoulder).length - arm.upper) * 1000:.2f} mm; 65 deg tall 16:10 view: {fill(d)}; "
          f"at 0.42 m {fill(.42)}", flush=True)


def stand(slate):
    """The model set at the slate's place."""
    from mathutils import Matrix
    turn = Matrix((-slate.s, -slate.n, slate.u)).transposed()
    for obj in slate.model.objects:
        obj.matrix_world = Matrix.Translation(slate.c) @ turn.to_4x4()


def shoot(studio, slate, left):
    from mathutils import Vector
    fp, arm = studio.fp, studio.arms["l"]
    stand(slate)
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
    path = Path(argv[argv.index("--device") + 1]).resolve() if "--device" in argv else DEVICE
    studio = views.CageStudio()
    fp, arm = studio.fp, studio.arms["l"]
    model = Model(path)
    if "--render-only" in argv:
        data = json.loads(SAVED.read_text(encoding="utf-8"))
        slate, left, shift = Slate(model, data["distance"]), fp.unpacked(data["l"]), data["shift"]
    else:
        slate, left, shift = solve(fp, arm, model)
    ease(fp, arm, slate, left)
    SAVED.write_text(json.dumps({"distance": slate.distance, "shift": shift, "l": fp.packed(left), "r": fp.packed(fp.mirrored_pose(left))}),
                     encoding="utf-8")
    measure(fp, arm, slate, left, shift)
    shoot(studio, slate, left)


if __name__ == "__main__":
    main(sys.argv[1:])
