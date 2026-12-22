"""Pictures of the first-person hands in the poses fp_hands_pose.py solved, and the sheets made of them.

Run (headless bpy):  python art/scripts/fp_hands_views.py [--only 7,8]     -> out/fp/shot_<n>.png
                     python art/scripts/fp_hands_views.py --sheets         -> out/fp/grey_*.png (needs Pillow, no Blender)
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "fp"
SIZE = 900
SHOTS = {7: ("open", "backs"), 8: ("open", "palms"), 9: ("open", "thumb"), 10: ("fist", "thumb"), 11: ("point", "thumb"),
         12: ("pinch", "thumb"), 13: ("grip", "thumb"), 14: ("open", "elbow")}
NAMES = {7: "backs", 8: "palms", 9: "open", 10: "fist", 11: "point", 12: "pinch", 13: "grip", 14: "elbow end"}
SHEETS = {"grey_hands": (3, [7, 8, 14]), "grey_poses": (3, [9, 10, 11, 12, 13])}


def sheets():
    from PIL import Image, ImageDraw
    for name, (across, shots) in SHEETS.items():
        rows = (len(shots) + across - 1) // across
        sheet = Image.new("RGB", (across * SIZE, rows * (SIZE + 30)), "white")
        for k, n in enumerate(shots):
            path = OUT / f"shot_{n}.png"
            x, y = (k % across) * SIZE, (k // across) * (SIZE + 30)
            if path.exists():
                sheet.paste(Image.open(path).convert("RGB"), (x, y + 30))
            ImageDraw.Draw(sheet).text((x + 10, y + 8), f"{n}: {NAMES[n]}", fill="black")
        sheet.save(OUT / f"{name}.png")
        print("SHEET", OUT / f"{name}.png")


class Studio:
    """The pair as two meshes to pose directly, the stand-in disc and a camera."""

    def __init__(self):
        import bpy
        import common
        import fp_hands as fh
        import fp_hands_pose as fp
        self.bpy, self.common, self.fp = bpy, common, fp
        frame, skins, rig, mesh = fh.build("grey")
        bpy.data.objects.remove(mesh)
        bpy.data.objects.remove(rig)
        self.arms = {side: fp.Arm(frame, side, skin) for side, skin in skins.items()}
        self.objects = {side: self.mesh(f"arm_{side}", skin.verts, [f[0] for f in skin.faces],
                                        [frame.look["colors"][f[2]] for f in skin.faces]) for side, skin in skins.items()}
        self.stand = []
        self.scene = scene = bpy.context.scene
        camera = bpy.data.cameras.new("c")
        self.camera = bpy.data.objects.new("c", camera)
        scene.collection.objects.link(self.camera)
        scene.camera = self.camera
        self.light(scene)
        scene.view_settings.view_transform = "Standard"
        scene.render.resolution_x = scene.render.resolution_y = SIZE
        scene.render.image_settings.file_format = "PNG"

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

    def grip_handle(self):
        """The 3 cm handle the grip pose closes on."""
        from mathutils import Vector
        fp, arm = self.fp, self.arms["l"]
        at = fp.handle_point(arm, arm.head["hand_l"])
        self.stand.append(self.tube("held", at - Vector((0, fp.HANDLE_LEN / 2, 0)), Vector((0, 1, 0)), fp.HANDLE_R, fp.HANDLE_LEN,
                                    "grey_suit", 16))

    def pose(self, side, pose):
        points = self.arms[side].points(pose)
        for i, v in enumerate(self.objects[side].data.vertices):
            v.co = points[i]
        self.objects[side].data.update()
        return points

    def load(self, shot):
        """Pose the hands for a shot; returns the points to frame."""
        from mathutils import Matrix
        name, view = SHOTS[shot]
        self.clear()
        for obj in self.objects.values():
            obj.matrix_world = Matrix()
            obj.hide_render = False
        data = json.loads((OUT / "poses_poses.json").read_text(encoding="utf-8"))
        pose = self.fp.unpacked(data[name])
        points = self.pose("l", pose)
        if name == "grip":
            self.grip_handle()
        if view in ("backs", "palms"):
            return self.side_by_side(pose, points)
        self.objects["r"].hide_render = True
        arm = self.arms["l"]
        if view == "elbow":
            return [points[i] for i in arm.verts_of("arm") if arm.skin.weights[i].get("lowerarm_l", 0) > .99
                    and points[i].x < arm.head["lowerarm_l"].x + .11]
        return [points[i] for i in range(len(points)) if arm.skin.verts[i].x > arm.head["hand_l"].x - .03]

    def clear(self):
        for obj in self.stand:
            self.bpy.data.objects.remove(obj)
        self.stand = []

    def render(self, name):
        self.scene.render.filepath = str((OUT / f"{name}.png").absolute())
        self.bpy.ops.render.render(write_still=True)
        print("SHOT", self.scene.render.filepath)

    def side_by_side(self, pose, points):
        """Both hands, fingers up the picture, a hand's width apart."""
        from mathutils import Matrix, Vector
        both = {"l": points, "r": self.pose("r", self.fp.mirrored_pose(pose))}
        framed = []
        for side, sgn in (("l", 1), ("r", -1)):
            wrist = self.arms[side].head[f"hand_{side}"]
            move = (Matrix.Translation(Vector((-sgn * .092, -.07, 0))) @ Matrix.Rotation(math.radians(90 * sgn), 4, "Z")
                    @ Matrix.Translation(-wrist))
            self.objects[side].matrix_world = move
            framed += [move @ p for i, p in both[side].items() if self.arms[side].skin.verts[i].x * sgn > wrist.x * sgn - .04]
        return framed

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

    def shoot(self, shot):
        from mathutils import Vector
        points = self.load(shot)
        view = SHOTS[shot][1]
        self.camera.data.clip_start, self.camera.data.clip_end = .01, 20
        z, y = Vector((0, 0, 1)), Vector((0, 1, 0))
        direction, up = {"backs": (z, y), "palms": (-z, y), "thumb": (Vector((.15, -1, .3)), z),
                         "elbow": (Vector((-.8, -.6, .45)), z)}[view]
        self.frame(points, direction, up, 1.15)
        self.render(f"shot_{shot}")


def main(argv):
    if "--sheets" in argv:
        sheets()
        return
    studio = Studio()
    wanted = [int(n) for n in argv[argv.index("--only") + 1].split(",")] if "--only" in argv else list(SHOTS)
    for shot in wanted:
        studio.shoot(shot)


if __name__ == "__main__":
    main(sys.argv[1:])
