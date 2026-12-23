"""Pictures of the caged first-person hand (fp_hand_cage.py), light from the side so that the form shows.

Run (headless bpy):  python art/scripts/fp_hand_cage_views.py open|poses [panel ...]     -> out/fp/cage_<set>_<n>.png
                     python art/scripts/fp_hand_cage_views.py open|poses --sheet         -> out/fp/new_<set>.png (needs Pillow, no Blender)
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands_views as base       # noqa: E402  (the path comes first)

OUT, SIZE = base.OUT, base.SIZE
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
       ("fist: three-quarter below", "fist", ((.5, -.6, -.6), (0, 0, 1), .06), -1)]}
EYE = {"open": (20, 12, 42), "fist": (30, 15, 38), "point": (30, 12, 32)}     # as fp_hands_views.EYE_TURNS, both hands alike


def sheet(name):
    from PIL import Image, ImageDraw
    panels = PANELS[name]
    rows = (len(panels) + 2) // 3
    whole = Image.new("RGB", (3 * SIZE, rows * (SIZE + 30)), "white")
    pen = ImageDraw.Draw(whole)
    for n, panel in enumerate(panels):
        x, y = n % 3 * SIZE, n // 3 * (SIZE + 30)
        whole.paste(Image.open(OUT / f"cage_{name}_{n}.png"), (x, y + 30))
        pen.text((x + 10, y + 8), panel[0], fill="black", font_size=18)
    whole.save(OUT / f"new_{name}.png")
    print("SHEET", OUT / f"new_{name}.png")


class CageStudio(base.Studio):
    """The same camera and lamps, on the caged hand."""

    def __init__(self):
        import bpy
        import common
        import fp_hand_cage as cage
        import fp_hands as fh
        import fp_hands_pose as fp
        self.bpy, self.common, self.fp, self.fh = bpy, common, fp, fh
        bpy.ops.wm.read_factory_settings(use_empty=True)
        frame = fh.Frame(fh.looks.LOOKS["grey"])
        skins = cage.arm_skins(frame)
        cage.measure(frame, skins)
        self.arms = {side: fp.Arm(frame, side, skin) for side, skin in skins.items()}
        color = frame.look["colors"]["skin"]
        self.objects = {side: self.mesh(f"arm_{side}", skin.verts, [f[0] for f in skin.faces], [color] * len(skin.faces))
                        for side, skin in skins.items()}
        self.solved = json.loads(cage.POSES.read_text(encoding="utf-8"))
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

    def side_light(self, side):
        """A strong key from one side of the camera, the rest low."""
        for lamp, _towards in self.lamps:
            lamp.data.energy = {"key": 3.4, "fill": .9, "rim": .8, "under": .3}[lamp.name]
        self.lamps = [(lamp, (side * .85, .45, .35) if lamp.name == "key" else (-side * .8, .05, .45) if lamp.name == "fill" else towards)
                      for lamp, towards in self.lamps]

    def shoot_panel(self, name, n):
        from mathutils import Matrix, Vector
        _label, pose_name, view, side = PANELS[name][n]
        pose = self.fp.unpacked(self.solved[pose_name])
        self.side_light(side)
        for obj in self.objects.values():
            obj.matrix_world, obj.hide_render = Matrix(), False
        points = self.pose("l", pose)
        self.camera.data.sensor_fit = "AUTO"
        if view == "eye":
            self.pose("r", self.fp.mirrored_pose(pose))
            self.before_eyes(EYE[pose_name])
            self.eyes()
        else:
            self.objects["r"].hide_render = True
            way, up, behind = view
            arm = self.arms["l"]
            seen = [points[i] for i in points if arm.skin.verts[i].x > arm.head["hand_l"].x - behind]
            self.frame(seen, Vector(way), Vector(up), 1.1)
        self.render(f"cage_{name}_{n}")

    def before_eyes(self, turns):
        """Both hands ahead of and below the eyes, fingers away."""
        from mathutils import Matrix, Vector
        x, y, z = base.EYE_HANDS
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
        return
    studio = CageStudio()
    for n in [int(a) for a in argv[1:]] or range(len(PANELS[name])):
        studio.shoot_panel(name, n)


if __name__ == "__main__":
    main(sys.argv[1:])
