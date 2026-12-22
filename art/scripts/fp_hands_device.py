"""The first-person hands holding a map device: the left hand at its rim (hold A) or round its grip (hold B), the right forefinger on the map.
The device's GLB and the grip markers in its .interactions.json place everything; the files are only read. The device is Blender axes: z up, the
holder looking from -Y, the origin in the middle of the map's surface.

Run (headless bpy):  python art/scripts/fp_hands_device.py --device out/fp/in/<device>.glb --hold A|B [--render-only]
                         -> out/fp/poses_device_<hold>.json, out/fp/device_<hold>_{eyes,front,side,free}.png and the measurements
                     python art/scripts/fp_hands_device.py --sheet   -> out/fp/grey_devices.png (needs Pillow, no Blender)
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "fp"
MAP_R, DEVICE_R = 0.100, 0.125
GRIP_LENGTH, GRIP_R = 0.092, 0.0170                   # the pistol grip: its length and mean half thickness
TAPS = {"center": (0, 0), "map far edge": (-.096, 0), "rim far edge": (-.116, 0)}       # (toward the viewer, toward the left)
VIEWS = ("eyes", "front", "side", "free")


def sheet():
    from PIL import Image, ImageDraw
    size = 900
    out = Image.new("RGB", (2 * size, len(VIEWS) * (size + 30)), "white")
    labels = {"eyes": "from the eyes, tapping the middle", "front": "from the front, over the far rim",
              "side": "the holding hand", "free": "from the eyes without the right hand"}
    for across, hold in enumerate("AB"):
        for down, view in enumerate(VIEWS):
            path = OUT / f"device_{hold}_{view}.png"
            x, y = across * size, down * (size + 30)
            if path.exists():
                out.paste(Image.open(path).convert("RGB"), (x, y + 30))
            ImageDraw.Draw(out).text((x + 10, y + 8), f"{hold}: {labels[view]}", fill="black")
    out.save(OUT / "grey_devices.png")
    print("SHEET", OUT / "grey_devices.png")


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


# ------------------------------------------------------------------------------------------------ hold A: the rim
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


def hold_rim(fp, arm, device):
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
    starts = ([.08, .14, -.022, 55, 40, 0, 0, 30, 30], [.10, .13, -.026, 40, 20, 30, 40, 20, 30], [.06, .15, -.02, 68, 60, -20, -30, 30, 20])
    best, _v = min((fp.climb(cost, start, limits, 1000, .12, seed) for seed, start in enumerate(starts)), key=lambda r: r[1])
    pose, _missing = place(best)
    for digit in arm.frame.look["fingers"]:
        fp.flat_finger(arm, pose, digit, device.face)
    return pose


# ------------------------------------------------------------------------------------------------ hold B: the pistol grip
def grip_line(device):
    """(the grip's middle, the way to its free end) in the pair's space."""
    marker = device.markers["Grip_Under"]
    return device.local(marker["position"]), (device.turn @ device_vector(marker["axis"])).normalized()


def device_vector(values):
    from mathutils import Vector
    return Vector(values)


def hold_grip(fp, arm, device):
    middle, axis = grip_line(device)
    wrist0 = arm.head[f"hand_{arm.side}"]
    under = arm.frame.look["palm"][-1][3]
    body = arm.verts_of("palm", "arm")
    palm = [i for i in arm.verts_of("palm") if arm.skin.weights[i].get(f"hand_{arm.side}", 0) > .9]
    out = (device.s - axis * device.s.dot(axis)).normalized()                       # the back of the hand faces away from the grip

    def place(q):
        yaw, shift, clear = q
        back = fp.rot(axis, yaw) @ out
        turn = arm.hand_turn(axis.cross(back), back)
        offset = device_vector((arm.sgn * .070, -.004, -(under + GRIP_R + clear)))
        pose = arm.rest()
        missing = arm.reach(middle + axis * shift - turn @ offset, turn, pose)
        return pose, missing

    def cost(q):
        pose, missing = place(q)
        chain = arm.chain(pose)
        sunk = fp.depth(device.face, arm.points(pose, body, chain))
        touch = fp.lowest(device.face, arm.points(pose, palm, chain))
        return (missing * 4000 + arm.strain(pose) * .03 + sunk * 900 + abs(touch - fp.CONTACT) * 150 + abs(q[1]) * 3)

    limits = [(-90, 90), (-.020, .025), (-.004, .006)]
    best, _v = min((fp.climb(cost, [yaw, .004, 0], limits, 260, .2, seed) for seed, yaw in enumerate((-40, 0, 40))), key=lambda r: r[1])
    print("GRIP hand turned about the grip", round(best[0]), "deg, moved", round(best[1] * 1000), "mm toward the free end")
    pose, _missing = place(best)
    for digit in arm.frame.look["fingers"]:
        fp.close_finger(arm, pose, digit, device.face)
    turn = pose["hand"]
    slot = arm.chain(pose)[f"hand_{arm.side}"][1] + turn @ device_vector((arm.sgn * .070, -.004, -(under + GRIP_R)))
    fp.wrap_thumb(arm, pose, device.face, slot - axis * .022 + turn @ device_vector((0, 0, -(GRIP_R + .006))))
    return pose


# ------------------------------------------------------------------------------------------------ measuring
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


def part_samples(arm, points, part):
    """The corners and face centres of one part of the posed skin."""
    faces = [ids for ids, name, _r in arm.skin.faces if name == part]
    return [points[i] for i in arm.parts[part]] + [sum((points[i] for i in ids[1:]), points[ids[0]].copy()) / len(ids) for ids in faces]


def measure(fp, device, pair, hold, left, right):
    from mathutils import Vector
    arm, points = pair["l"], pair["l"].points(left)
    samples = fp.surface(arm, points)
    print(f"HOLD {hold}: holding hand deepest {min(device.face(p) for p in samples) * 1000:.2f} mm")
    for digit in ("thumb", *arm.frame.look["fingers"]):
        print(f"  contact {digit}: {fp.lowest(device.face, {i: points[i] for i in arm.digit_verts(digit)}) * 1000:.2f} mm")
    for part in sorted(arm.parts):
        deep = min(device.face(p) for p in part_samples(arm, points, part))
        if deep < -.001:
            print(f"  sunk: {part} {deep * 1000:.2f} mm")
    fp.report(hold, arm, left)
    eye = Vector()
    print(f"  map covered from the eyes: holding hand {covered(device, eye, arm, points):.1f} %, "
          f"tapping hand {covered(device, eye, pair['r'], pair['r'].points(right)):.1f} %")
    thumb = [points[i] for i in arm.digit_verts("thumb") if device.height(points[i]) > 0]
    print(f"  thumb comes to {min([device.radial(p) for p in thumb] + [DEVICE_R]) * 1000:.0f} mm from the map's middle (map radius 100)")
    if hold == "B":
        room(fp, arm, device, points)


def room(fp, arm, device, points):
    """How much of the grip is left below the fingers and above them."""
    middle, axis = grip_line(device)
    ids = sorted(set().union(*(arm.digit_verts(d) for d in arm.frame.look["fingers"])))
    along = [(points[i] - middle).dot(axis) for i in ids if device.face(points[i]) < .004]
    if along:
        print(f"  fingers take {(max(along) - min(along)) * 1000:.0f} mm of the {GRIP_LENGTH * 1000:.0f} mm grip; "
              f"spare below them {(GRIP_LENGTH / 2 - max(along)) * 1000:.0f} mm, above {(min(along) + GRIP_LENGTH / 2) * 1000:.0f} mm")


def solve(fp, device, pair, hold):
    left = (hold_rim if hold == "A" else hold_grip)(fp, pair["l"], device)
    base, tip = fp.tapper(pair["r"])
    others = list(pair["l"].points(left).values())
    taps = {}
    for name, target in TAPS.items():
        pose, missing, gap = fp.tap(pair["r"], base, tip, device, target, others)
        low = min(device.face(p) for p in fp.surface(pair["r"], pair["r"].points(pose)))
        print(f"TAP {hold} {name}: missing {missing:.1f} mm, fingertip gap {gap:.2f} mm, deepest of the hand {low * 1000:.2f} mm")
        fp.report(f"{hold} {name}", pair["r"], pose)
        taps[name] = pose
    measure(fp, device, pair, hold, left, taps["center"])
    return left, taps["center"]


def shoot(studio, device, hold, left, right):
    """The four pictures of one hold."""
    from mathutils import Vector
    arm = studio.arms["l"]
    points = studio.pose("l", left)
    studio.pose("r", right)
    z = Vector((0, 0, 1))
    hand = [points[i] for i in range(len(points)) if arm.skin.verts[i].x > arm.head["hand_l"].x - .03]
    for view in VIEWS:
        studio.objects["r"].hide_render = view in ("side", "free")
        camera = studio.camera.data
        camera.clip_start, camera.clip_end, camera.sensor_width = .01, 20, 36
        if view == "side":
            studio.frame(hand, Vector((1 if hold == "A" else -1, .1, -.12)), z, 1.35)
        else:
            camera.lens = 18 / math.tan(math.radians(50 if view == "front" else 65) / 2)
            eye = device.at(-.40, 0, .17) if view == "front" else Vector()
            studio.aim(eye, device.c, z)
        studio.render(f"device_{hold}_{view}")


def main(argv):
    if "--sheet" in argv:
        sheet()
        return
    import fp_hands_views as views
    hold = argv[argv.index("--hold") + 1]
    studio = views.Studio()
    fp = studio.fp
    device = Device(Path(argv[argv.index("--device") + 1]).resolve(), studio)
    saved = OUT / f"poses_device_{hold}.json"
    if "--render-only" in argv:
        data = json.loads(saved.read_text(encoding="utf-8"))
        left, right = fp.unpacked(data["l"]), fp.unpacked(data["r"])
    else:
        left, right = solve(fp, device, studio.arms, hold)
        saved.write_text(json.dumps({"l": fp.packed(left), "r": fp.packed(right)}), encoding="utf-8")
    shoot(studio, device, hold, left, right)


if __name__ == "__main__":
    main(sys.argv[1:])
