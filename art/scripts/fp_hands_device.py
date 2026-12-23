"""The first-person hands on the map scanner: the left hand at its rim or carrying it from below, the right forefinger on the map. The
device's GLB and the grip markers in its .interactions.json place everything; the files are only read. The device is Blender axes: z up, the
holder looking from -Y, the origin in the middle of the map's surface.

The device is the map scanner, a disk-shaped handheld from the game these hands were drawn for. It is not one of this library's models and is
not in the repository: export its GLB, with the .interactions.json of its grip markers (Grip_RimLeft among them) beside it, from the game's
asset folder into out/fp/in/ (which is not tracked).

Run (headless bpy):  python art/scripts/fp_hands_device.py --device out/fp/in/<map scanner>.glb [--rim 0.013] [--under] [--retap] [--render-only]
                         -> art/data/fp_hand_poses.json, out/fp/scanner_{eyes,front,thumb}.png or out/fp/under_{eyes,front,below}.png
                     python art/scripts/fp_hands_device.py --sheet | --under-sheet   -> out/fp/new_scanner*.png (needs Pillow, no Blender)
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands_views as base       # noqa: E402  (the path comes first)
import skin_measure                 # noqa: E402

OUT, SIZE = base.OUT, base.SIZE
MAP_R = 0.100
RIM_THICK = 0.013                                    # the rim at the thumb rests: a parameter of the hold
WRIST_BEND, DEEPEST = "wrist bend", "deepest mm"                             # names of the printed numbers
THUMB_BALL, KNUCKLES = "thumb ball", "under the knuckles"                    # regions of the hand
VIEWS = {"eyes": "from the eyes", "front": "from the front, over the far rim", "thumb": "the thumb on the rim"}


class Device:
    """A device in front of the Grey's eyes: its meshes, its map's frame, its grip markers and a signed distance to it."""

    def __init__(self, path, studio, distance=.32, look_down=42, tilt=42):
        import bpy
        from mathutils import Matrix, Vector
        from mathutils.bvhtree import BVHTree
        a, t = math.radians(look_down), math.radians(tilt)
        self.c = Vector((0, -math.cos(a), -math.sin(a))) * distance
        self.n = Vector((0, math.sin(t), math.cos(t)))
        self.u = Vector((0, math.cos(t), -math.sin(t)))           # in the map, toward the viewer
        self.s = Vector((1, 0, 0))                                 # in the map, toward the viewer's left
        self.top = 0.0
        self.turn = Matrix((self.n.cross(self.u), -self.u, self.n)).transposed()
        self.markers = json.loads(path.with_suffix(".interactions.json").read_text(encoding="utf-8"))["emitters"]
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        made = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        place = Matrix.Translation(self.c) @ self.turn.to_4x4()
        verts, faces = [], []
        for obj in [o for o in made if o.type == "MESH"]:
            obj.data.transform(place @ obj.matrix_world)
            obj.parent, obj.matrix_world = None, Matrix()
            for p in obj.data.polygons:
                p.use_smooth = False
            if obj.name.startswith("Glow"):
                self.glow(obj)
            base = len(verts)
            verts += [v.co.copy() for v in obj.data.vertices]
            faces += [[base + i for i in p.vertices] for p in obj.data.polygons]
        self.tree = BVHTree.FromPolygons(verts, faces)
        studio.stand = made

    @staticmethod
    def glow(obj):
        import bpy
        material = bpy.data.materials.new("lit")
        material.use_nodes = True
        shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value = (.02, .10, .07, 1)
        shader.inputs["Emission Color"].default_value = (.12, .85, .40, 1)
        shader.inputs["Emission Strength"].default_value = 1.0
        obj.data.materials.clear()
        obj.data.materials.append(material)
        for p in obj.data.polygons:
            p.material_index = 0

    def local(self, point):
        """A point given in the device's own axes."""
        from mathutils import Vector
        return self.c + self.turn @ Vector(point)

    def at(self, u=0.0, s=0.0, up=0.0):
        return self.c + self.u * u + self.s * s + self.n * up

    def radial(self, p):
        v = p - self.c
        return (v - self.n * v.dot(self.n)).length

    def height(self, p):
        return (p - self.c).dot(self.n)

    def face(self, p):
        at, normal, _i, dist = self.tree.find_nearest(p)
        return -dist if dist < .012 and (p - at).dot(normal) < 0 else dist


# ------------------------------------------------------------------------------------------------ the hold at the rim
def rim_goal(fp, arm, device, rest):
    """The thumb's pad in the dished rest, its tip toward the map but not on it."""
    end, pads, whole = fp.tip_end(arm, "thumb"), arm.verts_of("thumb3"), arm.digit_verts("thumb")

    def goal(thumb, chain):
        tip, joint = thumb[end], chain[f"thumb_03_{arm.side}"][1]
        pad = fp.centre_of(thumb[i] for i in pads)
        over = min(device.face(thumb[i]) for i in pads)
        inward = max(0.0, MAP_R + .004 - device.radial(tip)) + max(0.0, device.radial(tip) - device.radial(joint) + .012)
        below = max(0.0, .004 - device.height(tip)) + max(0.0, .008 - device.height(joint))
        sunk = fp.depth(device.face, {i: thumb[i] for i in whole})
        return (abs(over - fp.CONTACT) * 300 + (pad - rest - device.n * .006).length * 70 + inward * 250 + below * 150 + sunk * 1200)

    return goal


def hold_rim(fp, arm, device, rim=RIM_THICK):
    rest = device.local(device.markers["Grip_RimLeft"]["position"])
    goal = rim_goal(fp, arm, device, rest)
    thumb = arm.digit_verts("thumb")
    body = arm.verts_of("palm", "arm")

    def place(q):
        ru, rs, lift, yaw = q[:4]
        along = -(device.u * math.cos(math.radians(yaw)) + device.s * math.sin(math.radians(yaw)))
        pose = arm.rest()
        missing = arm.reach(device.at(ru, rs, lift), arm.hand_turn(along, -device.n), pose)
        arm.thumb(pose, q[4:])
        return pose, missing

    def cost(q):
        pose, missing = place(q)
        chain = arm.chain(pose)
        sunk = fp.depth(device.face, arm.points(pose, body, chain))
        return missing * 4000 + arm.strain(pose) * .05 + sunk * 900 + goal(arm.points(pose, thumb, chain), chain)

    limits = [(.02, .14), (.08, .19), (-.055, -.008), (20, 85), (-45, 85), (-60, 80), (-80, 80), (-15, 80), (-15, 80)]
    under = -(rim + .012)                                   # the wrist starts this far below the rest
    starts = ([.08, .14, under, 55, 40, 0, 0, 30, 30], [.10, .13, under - .004, 40, 20, 30, 40, 20, 30], [.06, .15, under + .002, 68, 60, -20, -30, 30, 20])
    best, _v = min((fp.climb(cost, start, limits, 1000, .12, seed) for seed, start in enumerate(starts)), key=lambda r: r[1])
    pose, _missing = place(best)
    for digit in arm.frame.look["fingers"]:
        fp.flat_finger(arm, pose, digit, device.face)
    return pose


def covered(device, eye, arm, points):
    """Percent of the 0.20 map that this arm hides from the eye."""
    from mathutils.bvhtree import BVHTree
    found = BVHTree.FromPolygons([points[i] for i in range(len(points))], [ids for ids, _p, _r in arm.skin.faces])
    total = hidden = 0
    for i in range(-30, 31):
        for j in range(-30, 31):
            x, y = i * MAP_R / 30, j * MAP_R / 30
            if x * x + y * y > MAP_R ** 2:
                continue
            total += 1
            ray = device.at(x, y, .001) - eye
            hidden += found.ray_cast(eye, ray.normalized(), ray.length)[0] is not None
    return 100 * hidden / total


# ------------------------------------------------------------------------------------------------ the tapping hand and the pictures
def sheet():
    from PIL import Image, ImageDraw
    whole = Image.new("RGB", (len(VIEWS) * SIZE, SIZE + 30), "white")
    pen = ImageDraw.Draw(whole)
    for n, (view, label) in enumerate(VIEWS.items()):
        whole.paste(Image.open(OUT / f"scanner_{view}.png"), (n * SIZE, 30))
        pen.text((n * SIZE + 10, 8), label, fill="black", font_size=18)
    whole.save(OUT / "new_scanner.png")
    print("SHEET", OUT / "new_scanner.png")


def tapper(arm):
    """The pointing hand on the right, and the index tip's place from the wrist in the rest directions."""
    import fp_hands_pose as fp
    solved = fp.saved()["point"]
    pose = dict(arm.rest(), local=fp.mirrored_pose(fp.unpacked(solved))["local"])
    arm.finger(pose, "index", (6, 10, 8))
    end = fp.tip_end(arm, "index")
    return pose, arm.points(pose, [end])[end] - arm.head[f"hand_{arm.side}"]


# ------------------------------------------------------------------------------------------------ the tapping hand, its wrist easy
EASY = {"center": ((0, 0), 35), "map far edge": ((-.096, 0), 45), "map near edge": ((.096, 0), 45),
        "map left edge": ((0, .096), 45), "map right edge": ((0, -.096), 45)}       # (toward the viewer, toward the left), wrist degrees


def tap(fp, arm, base, disc, target, others, limit):
    """The forefinger on the map at target: the hand flat over the map, the forefinger reaching ahead and down, the elbow out and forward,
    the wrist bent at most limit degrees. Returns (pose, numbers)."""
    from mathutils import Vector
    goal = disc.at(*target, disc.top)
    flat = goal - arm.shoulder
    flat = (flat - disc.n * flat.dot(disc.n)).normalized()
    end = fp.tip_end(arm, "index")
    finger = set(arm.verts_of("index3"))
    rest_ids = [i for i in range(len(arm.skin.verts)) if i not in finger]
    every = range(len(arm.skin.verts))
    crossing = {}                               # the forefinger bent too far runs into the thumb; by whole degrees

    def into_thumb(root):
        if root not in crossing:
            pose = dict(base, local=dict(base["local"]))
            arm.finger(pose, "index", (root, 10, 8))
            crossing[root] = len(skin_measure.crossing(fp.posed(arm, pose), arm.shape.faces, fp.thumb_faces(arm)))
        return crossing[root]

    def place(q, fine=False):
        yaw, pitch, roll, root, phi = q
        along = fp.rot(disc.n, yaw) @ flat
        side = along.cross(disc.n).normalized()
        along = fp.rot(side, -pitch) @ along
        back = fp.rot(along, roll) @ (disc.n - along * disc.n.dot(along)).normalized()
        turn = arm.hand_turn(along, back)
        pose = dict(base, local=dict(base["local"]))
        arm.finger(pose, "index", (root, 10, 8))
        probe = dict(arm.rest(), local=pose["local"])
        tip = arm.points(probe, [end])[end] - arm.head[f"hand_{arm.side}"]
        wrist = goal - turn @ tip
        missing = fp.elbow_pose(arm, wrist, turn, phi, pose)
        for _ in range(4 if fine else 0):
            low = fp.lowest(disc.face, arm.points(pose))
            if abs(low - fp.CONTACT) < 2e-4:
                break
            wrist += disc.n * (fp.CONTACT - low)
            missing = fp.elbow_pose(arm, wrist, turn, phi, pose)
        return pose, missing

    def cost(q):
        pose, missing = place(q)
        points = arm.points(pose, every)
        crowd = sum(max(0.0, .012 - (points[i] - p).length) for i in points for p in others[::9])
        clear = min(disc.face(points[i]) for i in rest_ids)
        elbow = pose["elbow"] - arm.shoulder
        out, ahead = elbow.x * arm.sgn, -elbow.y
        return (missing * 6000 + max(0.0, fp.wrist_bend(arm, pose) - (limit - 4)) * .6 + fp.wrist_bend(arm, pose) * .004
                + fp.depth(disc.face, points, .0012) * 200 + max(0.0, .006 - clear) * 200 + crowd * 3
                + max(0.0, .05 - out) * 4 + max(0.0, .05 - ahead) * 3 + max(0.0, elbow.z - .03) * 8
                + q[1] * .002 + abs(q[0] - arm.sgn * -30) * .001 + abs(q[2]) * .001 + q[3] * .001 + bool(into_thumb(round(q[3]))) * 50)

    limits = [(-70, 70), (0, 45), (-45, 45), (-5, 55), (-70, 110)]
    starts = ([30, 15, 0, 20, 10], [20, 5, 10, 35, 40], [45, 25, -10, 10, -20])
    best, _v = min((fp.climb(cost, start, limits, 260, .17, seed) for seed, start in enumerate(starts)), key=lambda r: r[1])
    pose, missing = place(best, True)
    points = arm.points(pose)
    elbow = pose["elbow"] - arm.shoulder
    numbers = {WRIST_BEND: round(fp.wrist_bend(arm, pose)), "out of reach mm": round(missing * 1000, 1),
               "fingertip mm": round(min(disc.face(points[i]) for i in finger) * 1000, 2),
               DEEPEST: round(min(map(disc.face, fp.surface(arm, points))) * 1000, 2),
               "rest of the hand clear mm": round(min(disc.face(points[i]) for i in rest_ids) * 1000, 1),
               "elbow from the shoulder mm (out, ahead, up)": [round(v * 1000) for v in (elbow.x * arm.sgn, -elbow.y, elbow.z)]}
    return pose, numbers


def taps(fp, arm, device, left):
    """The tapping hand at every point of the map; returns the pose at its middle."""
    base_pose, _tip = tapper(arm)
    others, out = list(left.values()), {}
    for name, (target, limit) in EASY.items():
        out[name], numbers = tap(fp, arm, base_pose, device, target, others, limit)
        print(f"TAP {name}: {numbers}", flush=True)
    return out["center"]


def shoot(studio, device, left, right):
    from mathutils import Vector
    arm = studio.arms["l"]
    points = studio.pose("l", left)
    studio.pose("r", right)
    studio.side_light(1)
    z, camera = Vector((0, 0, 1)), studio.camera.data
    for view in VIEWS:
        studio.objects["r"].hide_render = view == "thumb"
        camera.clip_start, camera.clip_end, camera.sensor_width, camera.sensor_fit = .01, 20, 36, "AUTO"
        if view == "thumb":
            near = [points[i] for i in arm.digit_verts("thumb")]
            studio.frame(near, device.s * 1.0 + device.n * .35 + device.u * .45, device.n, 2.2)
        else:
            camera.lens = 18 / math.tan(math.radians(34 if view == "front" else 50) / 2)
            eye = device.at(-.40, 0, .17) if view == "front" else Vector()
            studio.aim(eye, device.c, z)
        studio.render(f"scanner_{view}")


# ------------------------------------------------------------------------------------------------ carried flat, from below
TILTS = (15, 20, 25, 30)                              # degrees of the device toward the eyes


def under_gap(device):
    """The room under the device at a point, m: negative once the point is up inside it."""
    def gap(p):
        v = p - device.c
        height = v.dot(device.n)
        flat = device.c + v - device.n * height
        hit = device.tree.ray_cast(flat - device.n * .2, device.n, .3)[0]
        dist = device.tree.find_nearest(p)[3]
        return -dist if hit is not None and height > (hit - device.c).dot(device.n) and height < .002 else dist
    return gap


def regions(arm):
    """The vertices of the palm's heel, of the ball of the thumb and of the hand under the knuckles."""
    wrist = arm.head["hand_l"]
    palm = arm.verts_of("palm", "arm")
    low = [i for i in palm if arm.skin.verts[i].z < wrist.z - .004]
    heel = [i for i in low if -.004 < arm.skin.verts[i].x - wrist.x < .024 and arm.skin.verts[i].y - wrist.y > -.008]
    ball = [i for i in low if .012 < arm.skin.verts[i].x - wrist.x < .055 and wrist.y - arm.skin.verts[i].y > .012] + arm.verts_of("thumb1")
    knuckles = [i for i in low if .055 < arm.skin.verts[i].x - wrist.x < .095]
    return {"heel": heel, THUMB_BALL: ball, KNUCKLES: knuckles}


def flatten_thumb(fp, arm):
    """The thumb's angles that spread it out to the side with nothing of it standing further out than the palm."""
    wrist = arm.head["hand_l"]
    ids = sorted(set(regions(arm)[THUMB_BALL]) | set(arm.digit_verts("thumb")))
    index = arm.head["index_01_l"] + (arm.head["index_01_l"] - wrist)
    end = fp.tip_end(arm, "thumb")

    def cost(angles):
        pose = arm.rest()
        arm.thumb(pose, angles)
        points = arm.points(pose, ids)
        out = 0.0
        for p in points.values():                           # the palm's plane: 15.6 mm under the heel, 10 mm under the knuckles
            plane = wrist.z - .0156 + .0056 * min(1.0, max(0.0, (p.x - wrist.x - .014) / .064))
            out += max(0.0, plane - p.z)
        return out * 100 + max(0.0, .085 - (points[end] - index).length) * 40

    bounds = [(-60, 60), (-45, 70), (-55, 55), (0, 25), (0, 25)]
    found = [fp.climb(cost, start, bounds, 600, .18, seed) for seed, start in enumerate(([0, 0, 0, 8, 8], [-30, -20, 20, 10, 10], [-20, 20, -30, 5, 5]))]
    best = min(found, key=lambda r: r[1])[0]
    print("FLAT THUMB", [round(a) for a in best], round(cost(best), 2))
    return best


def carry(fp, arm, device):
    """The left hand palm up under the device; returns (pose, cost, numbers)."""
    from mathutils import Vector
    gap, parts = under_gap(device), regions(arm)
    near = [i for i, v in enumerate(arm.skin.verts) if v.x > arm.head["lowerarm_l"].x + .02]

    flat_thumb = flatten_thumb(fp, arm)

    def place(q):
        yaw, back_of, aside, pitch, roll = q
        along = -(device.u * math.cos(math.radians(yaw)) + device.s * math.sin(math.radians(yaw)))
        side = along.cross(-device.n).normalized()
        along = fp.rot(side, pitch) @ along
        back = fp.rot(along, roll) @ (-device.n - along * (-device.n).dot(along)).normalized()
        turn = arm.hand_turn(along, back)
        flat = -along + device.n * along.dot(device.n)
        wrist = device.c + flat.normalized() * back_of + side * aside
        low, high = -.09, -.02
        hand = parts["heel"] + parts[THUMB_BALL] + parts[KNUCKLES]
        pose = arm.rest()
        arm.thumb(pose, flat_thumb)
        for _ in range(11):
            mid = (low + high) / 2
            arm.reach(wrist + device.n * mid, turn, pose)
            if min(map(gap, arm.points(pose, hand).values())) < fp.CONTACT:
                high = mid
            else:
                low = mid
        missing = arm.reach(wrist + device.n * low, turn, pose, lambda trial: max(0, abs(arm.angles(trial)[0]) - 30))
        return pose, missing

    def cost(q):
        pose, missing = place(q)
        points = arm.points(pose, near)
        bend, aside, _elbow = arm.angles(pose)
        touch = sum(max(0.0, min(gap(points[i]) for i in parts[k] if i in points)) for k in ("heel", KNUCKLES) if any(i in points for i in parts[k]))
        sunk = sum(max(0.0, -gap(p) - .0008) for p in points.values())
        arm.finger(pose, "middle", (12, 6, 5))                  # the fingers nearly straight: their tips are to reach the underside so
        reach = abs(min(map(gap, arm.points(pose, arm.verts_of("middle3")).values())) - fp.CONTACT)
        knuckle = arm.chain(pose)["middle_01_l"][1] - device.c
        off = (knuckle - device.n * knuckle.dot(device.n)).length
        return (missing * 5000 + max(0, abs(bend) - 50) * .5 + abs(bend) * .02 + max(0, abs(aside) - 28) * .3 + touch * 2000
                + reach * 600 + sunk * 800 + max(0.0, off - .035) * 300)

    limits = [(5, 75), (.02, .09), (-.025, .025), (-30, 14), (-14, 14)]
    starts = ([35, .048, 0, -8, 0], [55, .055, .005, -14, 5], [20, .045, -.005, -4, -5])
    best, value = min((fp.climb(cost, start, limits, 300, .15, seed) for seed, start in enumerate(starts)), key=lambda r: r[1])
    pose, missing = place(best)
    # the fingers: the root joint turns toward the disk until the finger touches it
    flex = {}
    for digit, spread in zip(("index", "middle", "ring"), (-8, 0, 8)):
        ids = arm.digit_verts(digit)
        low, high = -30.0, 45.0
        for _ in range(12):
            mid = (low + high) / 2
            arm.finger(pose, digit, (mid, 6, 5), spread)
            if min(map(gap, arm.points(pose, ids).values())) < fp.CONTACT:
                high = mid
            else:
                low = mid
        arm.finger(pose, digit, (low, 6, 5), spread)
        flex[digit] = round(low)
    thumb = arm.digit_verts("thumb")
    ball, pad = arm.verts_of("thumb1"), arm.verts_of("thumb3")
    index = arm.points(pose, [fp.tip_end(arm, "index")])[fp.tip_end(arm, "index")]

    def thumb_cost(angles):
        arm.thumb(pose, angles)
        points = arm.points(pose, thumb + [fp.tip_end(arm, "thumb")])
        sunk = sum(max(0.0, -gap(p) - .0008) for p in arm.points(pose, thumb + parts[THUMB_BALL]).values())
        spread = (points[fp.tip_end(arm, "thumb")] - index).length
        return (abs(min(gap(points[i]) for i in pad) - fp.CONTACT) * 800 + abs(min(gap(points[i]) for i in ball) - fp.CONTACT) * 300
                + sunk * 800 + max(0.0, .085 - spread) * 40 + (angles[3] + angles[4]) * .002)

    bounds = [(-60, 60), (-45, 70), (-55, 55), (0, 25), (0, 25)]
    found = [fp.climb(thumb_cost, start, bounds, 700, .18, seed) for seed, start in enumerate(([0, 0, 0, 8, 8], [-20, -20, 20, 10, 10], [25, -10, -25, 5, 5]))]
    arm.thumb(pose, min(found, key=lambda r: r[1])[0])
    points = arm.points(pose)
    contacts = {k: round(min(gap(points[i]) for i in ids) * 1000, 2) for k, ids in parts.items()}
    contacts |= {f"{d} tip": round(min(gap(points[i]) for i in arm.verts_of(f"{d}3")) * 1000, 2) for d in ("thumb", "index", "middle", "ring")}
    bend, aside, elbow = arm.angles(pose)
    knuckle = arm.chain(pose)["middle_01_l"][1] - device.c
    numbers = {WRIST_BEND: round(bend), "wrist aside": round(aside), "elbow": round(elbow), "out of reach mm": round(missing * 1000, 1),
               "middle root from center mm": round((knuckle - device.n * knuckle.dot(device.n)).length * 1000),
               "yaw": round(best[0]), "finger root flex": flex, "contacts mm": contacts,
               DEEPEST: round(min(map(gap, fp.surface(arm, points))) * 1000, 2)}
    return pose, value, numbers


def under(path, retap=False):
    """Solve the carried pose at each tilt, keep the one with the least wrist bend that fits, tap the map and take the pictures."""
    import bpy
    from mathutils import Vector
    import fp_hands_views as views
    studio = views.Studio()
    fp = studio.fp
    arm = studio.arms["l"]

    def load(tilt):
        for obj in studio.stand:
            bpy.data.objects.remove(obj)
        studio.stand = []
        return Device(path, studio, tilt=tilt)

    if retap:
        data = fp.saved()["under"]
        tilt, left = data["tilt"], fp.unpacked(data["l"])
    else:
        tried = []
        for tilt in TILTS:
            pose, value, numbers = carry(fp, arm, load(tilt))
            print("UNDER tilt", tilt, round(value, 2), numbers, flush=True)
            worst = max(max(0.0, v) for v in numbers["contacts mm"].values())
            tried.append((abs(numbers[WRIST_BEND]) + worst * 3 - min(0, numbers[DEEPEST] + 1) * 10, tilt, pose, numbers))
        _score, tilt, left, numbers = min(tried, key=lambda t: t[0])
        print("UNDER chosen tilt", tilt, numbers)
    device = load(tilt)
    right = taps(fp, studio.arms["r"], device, arm.points(left))
    print(f"UNDER map covered from the eyes: carrying hand {covered(device, Vector(), arm, arm.points(left)):.1f} %, "
          f"tapping hand {covered(device, Vector(), studio.arms['r'], studio.arms['r'].points(right)):.1f} %")
    fp.keep("under", {"tilt": tilt, "l": fp.packed(left), "r": fp.packed(right)})
    studio.pose("l", left)
    studio.pose("r", right)
    studio.side_light(1)
    z, camera = Vector((0, 0, 1)), studio.camera.data
    for view in ("eyes", "front", "below"):
        studio.objects["r"].hide_render = view == "below"
        camera.clip_start, camera.clip_end, camera.sensor_width, camera.sensor_fit = .01, 20, 36, "AUTO"
        camera.lens = 18 / math.tan(math.radians({"eyes": 55, "front": 42, "below": 40}[view]) / 2)
        eye = {"eyes": Vector(), "front": device.at(-.42, 0, .12), "below": device.at(.08, .24, -.28)}[view]
        studio.aim(eye, device.c, z)
        studio.render(f"under_{view}")


def under_sheet():
    from PIL import Image, ImageDraw
    labels = {"under_eyes": "under: from the eyes", "under_front": "under: from the front",
              "under_below": "under: from below and the side", "scanner_eyes": "rim hold (before): from the eyes"}
    whole = Image.new("RGB", (2 * SIZE, 2 * (SIZE + 30)), "white")
    pen = ImageDraw.Draw(whole)
    for n, (name, label) in enumerate(labels.items()):
        x, y = n % 2 * SIZE, n // 2 * (SIZE + 30)
        whole.paste(Image.open(OUT / f"{name}.png"), (x, y + 30))
        pen.text((x + 10, y + 8), label, fill="black", font_size=18)
    whole.save(OUT / "new_scanner_under.png")
    print("SHEET", OUT / "new_scanner_under.png")


def main(argv):
    if "--under-sheet" in argv:
        under_sheet()
        return
    if "--under" in argv:
        under(Path(argv[argv.index("--device") + 1]).resolve(), "--retap" in argv)
        return
    if "--sheet" in argv:
        sheet()
        return
    import fp_hands_views as views
    rim = float(argv[argv.index("--rim") + 1]) if "--rim" in argv else RIM_THICK
    studio = views.Studio()
    fp = studio.fp
    device = Device(Path(argv[argv.index("--device") + 1]).resolve(), studio)
    if "--render-only" in argv or "--retap" in argv:
        data = fp.saved()["rim"]
        left, right = fp.unpacked(data["l"]), fp.unpacked(data["r"])
    else:
        left, right = hold_rim(fp, studio.arms["l"], device, rim), None
    if "--render-only" not in argv:
        right = taps(fp, studio.arms["r"], device, studio.arms["l"].points(left))
        fp.keep("rim", {"l": fp.packed(left), "r": fp.packed(right)})
    shoot(studio, device, left, right)


if __name__ == "__main__":
    main(sys.argv[1:])
