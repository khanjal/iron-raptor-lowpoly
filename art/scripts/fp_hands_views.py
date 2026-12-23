"""Pictures of the first-person hands, light from the side so that the form shows: the built skin in the kept poses, and the exported GLB in
its clips as the player sees them.

Run (headless bpy):  python art/scripts/fp_hands_views.py open|poses|game [panel ...]   -> out/fp/panel_<set>_<n>.png
                     python art/scripts/fp_hands_views.py glb out/fp/FP_Grey_01.glb      -> out/fp/panel_game_<n>.png, from the file's clips
                     python art/scripts/fp_hands_views.py open|poses|game --sheet      -> out/fp/new_<set>.png (needs Pillow, no Blender)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "fp"
SIZE = 900
EYE_HANDS = (.10, -.45, -.17)     # where the left wrist stands from the player's eyes (mirrored for the right), about 0.5 m away
EYE_FOV = 65
# (label, pose, view or (way to the camera, up, from how far behind the wrist in metres), side the key light comes from)
PANELS = {
    "open": [("from the player's eyes", "open", "eye", 1), ("back", "open", ((0, 0, 1), (1, 0, 0), .10), 1),
             ("palm", "open", ((0, 0, -1), (1, 0, 0), .10), -1), ("thumb side", "open", ((.1, -1, .1), (0, 0, 1), .10), -1),
             ("little finger side", "open", ((.1, 1, .1), (0, 0, 1), .10), 1),
             ("three-quarter", "open", ((.75, -.7, .55), (0, 0, 1), .10), -1), ("whole arm, back", "open", ((0, 0, 1), (0, 1, 0), .3), -1),
             ("three-quarter, palm", "open", ((.5, -.45, -.8), (0, 0, 1), .10), -1),
             ("whole arm, thumb side", "open", ((0, -1, .1), (0, 0, 1), .3), -1),
             ("close: knuckles and webs", "open", ((.55, -.35, .75), (0, 0, 1), -.035), -1),
             ("close: thumb side", "open", ((.1, -1, .1), (0, 0, 1), .01), -1),
             ("close: palm", "open", ((0, -.2, -1), (1, 0, 0), .01), 1)],
    "poses": [(f"{name}: {label}", name, view, light) for name in ("fist", "point") for label, view, light in (
        ("from the player's eyes", "eye", 1), ("thumb side", ((.15, -1, .1), (0, 0, 1), .06), -1),
        ("palm side", ((.1, -.1, -1), (1, 0, 0), .06), -1))]
    + [("fist: front", "fist", ((1, -.3, .1), (0, 0, 1), .06), -1), ("point: three-quarter", "point", ((.6, -.7, .5), (0, 0, 1), .06), -1),
       ("fist: three-quarter below", "fist", ((.5, -.6, -.6), (0, 0, 1), .06), -1),
       ("pinch: thumb side", "pinch", ((.15, -1, .3), (0, 0, 1), .06), -1), ("grip: thumb side", "grip", ((.15, -1, .3), (0, 0, 1), .06), -1)],
    "game": [(label, name, "game", 1) for label, name in (("open", "open"), ("holding the ball", "ball"), ("pointing", "point"), ("fist", "fist"))]}
# (roll about the forearm, turn inward, pitch of the fingers upward) of each hand in the views from the eyes, degrees
EYE = {"open": (20, 12, 42), "fist": (30, 15, 38), "point": (30, 12, 32), "ball": (140, 25, 40)}


def sheet(name):
    from PIL import Image, ImageDraw
    panels = PANELS[name]
    across = 2 if name == "game" else 3
    rows = (len(panels) + across - 1) // across
    whole = Image.new("RGB", (across * SIZE, rows * (SIZE + 30)), "white")
    pen = ImageDraw.Draw(whole)
    for n, panel in enumerate(panels):
        x, y = n % across * SIZE, n // across * (SIZE + 30)
        whole.paste(Image.open(OUT / f"panel_{name}_{n}.png"), (x, y + 30))
        pen.text((x + 10, y + 8), panel[0], fill="black", font_size=18)
    whole.save(OUT / f"new_{name}.png")
    print("SHEET", OUT / f"new_{name}.png")


class Studio:
    """The pair as two meshes to pose directly, a camera and the lamps."""

    def __init__(self):
        import bpy
        import common
        import fp_hands as fh
        import fp_hands_pose as fp
        self.bpy, self.common, self.fp, self.fh = bpy, common, fp, fh
        self.stand = []
        bpy.ops.wm.read_factory_settings(use_empty=True)
        frame = fh.Frame(fh.looks.LOOKS["grey"])
        skins = fh.arm_skins(frame)
        self.arms = {side: fp.Arm(frame, side, skin) for side, skin in skins.items()}
        color = frame.look["colors"]["skin"]
        self.objects = {side: self.mesh(f"arm_{side}", skin.verts, [f[0] for f in skin.faces], [color] * len(skin.faces))
                        for side, skin in skins.items()}
        self.solved = fp.saved()
        self.scene = scene = bpy.context.scene
        self.camera = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
        scene.collection.objects.link(self.camera)
        scene.camera = self.camera
        self.light(scene)
        scene.view_settings.view_transform = "Standard"
        scene.render.resolution_x = scene.render.resolution_y = SIZE
        scene.render.image_settings.file_format = "PNG"
        scene.eevee.taa_render_samples = 16
        self.camera.data.clip_start, self.camera.data.clip_end = .01, 20

    def light(self, scene):
        """EEVEE with a warm key, a cool fill, a rim and a soft bounce that keep their places round the camera; a plain mid-dark ground."""
        engines = [e.identifier for e in self.bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
        self.lamps = []
        for name, towards, energy, color in (("key", (-.55, .65, .55), 3.6, (1.0, .92, .80)), ("fill", (.8, .05, .45), 1.2, (.74, .82, 1.0)),
                                             ("rim", (.35, .7, -.6), 2.0, (1.0, .95, .88)), ("under", (.1, -.9, .25), .7, (.9, .88, .86))):
            lamp = self.bpy.data.lights.new(name, "SUN")
            lamp.energy, lamp.color, lamp.angle = energy, color, math.radians(6)
            lamp.use_shadow = False                                 # flat facets read by their angle alone, without smears
            obj = self.bpy.data.objects.new(name, lamp)
            scene.collection.objects.link(obj)
            self.lamps.append((obj, towards))
        scene.world = self.bpy.data.worlds.new("back")
        ground = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
        ground.inputs["Color"].default_value = (.050, .060, .085, 1)
        ground.inputs["Strength"].default_value = 1.0
        self.common.palette_material().use_backface_culling = True

    def mesh(self, name, verts, faces, colors):
        bpy, common = self.bpy, self.common
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        me.materials.append(common.palette_material())
        for p in me.polygons:
            p.use_smooth = False
        common.set_swatch(obj, colors[0])
        uv = me.uv_layers.active.data
        for poly, color in zip(me.polygons, colors):
            index = common.swatch_index(color)
            for loop in poly.loop_indices:
                uv[loop].uv = ((index % 16 + .5) / 16, 1 - (index // 16 + .5) / 16)
        return obj

    def tube(self, name, start, axis, radius, length, color, sides=24):
        a = axis.orthogonal().normalized()
        b = axis.cross(a)
        ring = [a * math.cos(k * math.tau / sides) * radius + b * math.sin(k * math.tau / sides) * radius for k in range(sides)]
        verts = [start + r for r in ring] + [start + axis * length + r for r in ring]
        faces = [[k, (k + 1) % sides, (k + 1) % sides + sides, k + sides] for k in range(sides)]
        faces += [list(range(sides))[::-1], list(range(sides, 2 * sides))]
        return self.mesh(name, verts, faces, [color] * len(faces))

    def pose(self, side, pose):
        points = self.arms[side].points(pose)
        for i, v in enumerate(self.objects[side].data.vertices):
            v.co = points[i]
        self.objects[side].data.update()
        return points

    def clear(self):
        for obj in self.stand:
            self.bpy.data.objects.remove(obj)
        self.stand = []

    def render(self, name):
        self.scene.render.filepath = str((OUT / f"{name}.png").absolute())
        self.bpy.ops.render.render(write_still=True)
        print("SHOT", self.scene.render.filepath)

    def ball(self, centre, radius, around=20, down=12):
        from mathutils import Vector
        rows = [[centre + Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) * radius
                 for b in (k * math.tau / around for k in range(around))] for a in (math.pi * (j + .5) / down for j in range(down))]
        verts = [v for row in rows for v in row]
        faces = [[j * around + k, (j + 1) * around + k, (j + 1) * around + (k + 1) % around, j * around + (k + 1) % around]
                 for j in range(down - 1) for k in range(around)]
        faces += [list(range(around)), list(range((down - 1) * around, down * around))[::-1]]
        self.stand.append(self.mesh("ball", verts, faces, ["grey_suit"] * len(faces)))

    def eyes(self):
        """The player's own camera: at the origin, the given field of view, looking at the hands."""
        from mathutils import Vector
        data = self.camera.data
        data.sensor_width, data.sensor_fit = 36, "VERTICAL"
        data.sensor_height = 36
        data.lens = 18 / math.tan(math.radians(EYE_FOV / 2))
        self.aim(Vector(), Vector((0, EYE_HANDS[1], EYE_HANDS[2])), Vector((0, 0, 1)))

    def aim(self, position, target, up):
        from mathutils import Matrix, Vector
        back = (position - target).normalized()
        right = up.cross(back).normalized()
        turn = Matrix((right, back.cross(right), back)).transposed()
        self.camera.matrix_world = Matrix.Translation(position) @ turn.to_4x4()
        for lamp, towards in self.lamps:                            # towards: the light's side, seen from the camera
            lamp.rotation_euler = (turn @ Vector(towards)).to_track_quat("Z", "Y").to_euler()

    def frame(self, points, direction, up, margin=1.08):
        """A long lens along direction (model to camera), fitted to the points' picture plane."""
        from mathutils import Vector
        back = direction.normalized()
        right = up.cross(back).normalized()
        top = back.cross(right)
        spans = [(min(p.dot(v) for p in points), max(p.dot(v) for p in points)) for v in (right, top, back)]
        centre = right * sum(spans[0]) / 2 + top * sum(spans[1]) / 2 + back * sum(spans[2]) / 2
        half = max(spans[0][1] - spans[0][0], spans[1][1] - spans[1][0]) / 2 * margin
        data = self.camera.data
        data.lens, data.sensor_width = 135, 36
        self.aim(centre + back * (half * 135 / 18 + Vector((spans[2][1] - spans[2][0], 0, 0)).x / 2), centre, up)

    def side_light(self, side):
        """A strong key from one side of the camera, the rest low."""
        for lamp, _towards in self.lamps:
            lamp.data.energy = {"key": 3.4, "fill": .9, "rim": .8, "under": .3}[lamp.name]
        turned = {"key": (side * .85, .45, .35), "fill": (-side * .8, .05, .45)}
        self.lamps = [(lamp, turned.get(lamp.name, towards)) for lamp, towards in self.lamps]

    def shoot_panel(self, name, n):
        from mathutils import Matrix, Vector
        _label, pose_name, view, side = PANELS[name][n]
        pose = self.fp.unpacked(self.solved[pose_name])
        self.side_light(side)
        for obj in self.objects.values():
            obj.matrix_world, obj.hide_render = Matrix(), False
        points = self.pose("l", pose)
        self.camera.data.sensor_fit = "AUTO"
        self.clear()
        if view == "game":
            other = self.fp.unpacked(self.solved["open"]) if pose_name == "ball" else pose
            self.at_play(pose_name, {"l": points, "r": self.pose("r", self.fp.mirrored_pose(other))})
        elif view == "eye":
            self.pose("r", self.fp.mirrored_pose(pose))
            self.before_eyes(EYE[pose_name])
            self.eyes()
        else:
            self.objects["r"].hide_render = True
            way, up, behind = view
            arm = self.arms["l"]
            seen = [points[i] for i in points if arm.skin.verts[i].x > arm.head["hand_l"].x - behind]
            if pose_name == "grip":
                self.handle()
            self.frame(seen, Vector(way), Vector(up), 1.1)
        self.render(f"panel_{name}_{n}")

    def handle(self):
        """The 3 cm handle the grip closes on."""
        from mathutils import Vector
        import fp_hands_free as free
        fp, arm = self.fp, self.arms["l"]
        at = free.handle_point(arm)
        self.stand.append(self.tube("held", at - Vector((0, fp.HANDLE_LEN / 2, 0)), Vector((0, 1, 0)), fp.HANDLE_R, fp.HANDLE_LEN,
                                    "grey_suit", 16))

    def shoot_file(self, path):
        """The "game" panels from a GLB: its own triangles in its own clips."""
        from mathutils import Matrix
        sys.path.insert(0, str(ROOT))
        from tests import glbrig
        model = glbrig.Model(path)
        parts = {("l" if sum(p[0] for p in part.points) > 0 else "r"): part for part in model.parts}
        color = self.arms["l"].frame.look["colors"]["skin"]

        def posed(side, clip):
            pose, part = model.pose(clip, model.keys(clip) - 1 if clip else 0), parts[side]
            return [(x, -z, y) for x, y, z in (glbrig.skinned(pose, s, p) for s, p in zip(part.shares, part.points))]

        for side, part in parts.items():
            self.bpy.data.objects.remove(self.objects[side])
            self.objects[side] = self.mesh(f"file_{side}", posed(side, None), part.faces, [color] * len(part.faces))
        rest = {side: [v.co.copy() for v in obj.data.vertices] for side, obj in self.objects.items()}
        for n, (_label, pose_name, _view, light) in enumerate(PANELS["game"]):
            self.clear()
            self.side_light(light)
            clip = {"ball": "Hold"}.get(pose_name, pose_name.title())
            both = {}
            for side, obj in self.objects.items():
                obj.matrix_world, obj.hide_render = Matrix(), False
                points = posed(side, "Open" if pose_name == "ball" and side == "r" else clip)
                for v, p in zip(obj.data.vertices, points):
                    v.co = p
                obj.data.update()
                both[side] = {i: v.co.copy() for i, v in enumerate(obj.data.vertices)}
            self.at_play(pose_name, both, rest)
            self.render(f"panel_game_{n}")

    def hands_and_ends(self, both, rest):
        """The posed points of the two hands and of the two elbow ends, in the world; rest says which is which where the arm's own does not."""
        hands, ends = [], []
        for side, points in both.items():
            arm, move = self.arms[side], self.objects[side].matrix_world
            still = rest[side] if rest else arm.skin.verts
            for i, p in points.items():
                along = (still[i].x - arm.head[f"hand_{side}"].x) * arm.sgn
                if along > -.02:
                    hands.append(move @ p)
                elif along < -.23:
                    ends.append(move @ p)
        return hands, ends

    def at_play(self, pose_name, both, rest=None):
        """Both hands from the eyes, the camera narrowed until they fill the picture; the elbow ends fall outside it."""
        from mathutils import Matrix, Vector
        self.before_eyes(EYE[pose_name])
        if pose_name == "ball":
            import fp_hands_free as free
            self.ball(self.objects["l"].matrix_world @ free.ball_centre(self.arms["l"]), self.arms["l"].frame.look["ball"])
        hands, ends = self.hands_and_ends(both, rest)
        if pose_name == "ball":
            hands += [v.co.copy() for v in self.stand[-1].data.vertices]
        spans = [(min(p[k] for p in hands), max(p[k] for p in hands)) for k in range(3)]
        middle = Vector([sum(s) / 2 for s in spans])
        self.aim(Vector(), middle, Vector((0, 0, 1)))
        back = self.camera.matrix_world.inverted()

        def reach(p):
            q = back @ p
            return max(abs(q.x), abs(q.y)) / max(1e-6, -q.z)

        half = max(map(reach, hands)) * 1.08
        data = self.camera.data
        data.sensor_fit, data.sensor_width, data.sensor_height, data.lens = "VERTICAL", 36, 36, 18 / half
        seen = sum((back @ p).z < 0 and reach(p) < half for p in ends)
        print(f"GAME {pose_name}: field {math.degrees(2 * math.atan(half)):.0f} deg, elbow-end points in the picture {seen} of {len(ends)}")

    def before_eyes(self, turns):
        """Both hands ahead of and below the eyes, fingers away."""
        from mathutils import Matrix, Vector
        x, y, z = EYE_HANDS
        roll, turn, pitch = turns
        for side, sgn in (("l", 1), ("r", -1)):
            self.objects[side].matrix_world = (
                Matrix.Translation(Vector((sgn * x, y, z))) @ Matrix.Rotation(math.radians(-turn * sgn), 4, "Z")
                @ Matrix.Rotation(math.radians(-pitch), 4, "X") @ Matrix.Rotation(math.radians(roll * sgn), 4, "Y")
                @ Matrix.Rotation(math.radians(-90 * sgn), 4, "Z") @ Matrix.Translation(-self.arms[side].head[f"hand_{side}"]))


def main(argv):
    name = argv[0]
    if "--sheet" in argv:
        sheet(name)
    elif name == "glb":
        Studio().shoot_file(Path(argv[1]).resolve())
    else:
        studio = Studio()
        for n in [int(a) for a in argv[1:]] or range(len(PANELS[name])):
            studio.shoot_panel(name, n)


if __name__ == "__main__":
    main(sys.argv[1:])
