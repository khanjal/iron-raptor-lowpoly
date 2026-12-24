"""The FBX post-pass (tools/fbx_slim.py) and common.apply_rig_scale on a small scaled, animated rig with a shape key and a spinning part, written by
aliens.export and read back, and what a failed write leaves behind.
Needs Blender's Python (bpy): skipped without it (python -m unittest tests.test_fbx_slim)."""
import importlib.util
import math
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

HAVE_BPY = importlib.util.find_spec("bpy") is not None
SCRIPTS = Path(__file__).resolve().parents[1] / "art" / "scripts"
SCALE = 1.5                            # the rig's object scale, which the export applies
LIFT = 0.1                             # how far the shape key raises the top, before that scale
FRAMES = 30
TOLERANCE = 0.001                      # metres between a vertex of the slimmed file and of the baked one


@unittest.skipUnless(HAVE_BPY, "needs Blender's Python (bpy)")
class FbxSlim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bpy
        sys.path.insert(0, str(SCRIPTS))
        import common
        import aliens
        sys.path.insert(0, str(SCRIPTS.parents[1] / "tools"))
        import fbx_slim
        cls.bpy, cls.common, cls.slimmer = bpy, common, fbx_slim
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = common.GLB_FPS
        with tempfile.TemporaryDirectory() as tmp:
            common.configure(out=tmp, formats="fbx")
            slim = common.slim_fbx
            try:
                coll = cls.fixture()
                common.slim_fbx = lambda path: None                          # first as Blender bakes it
                path = aliens.export(coll, "Fixture")
                baked = Path(tmp) / "baked.fbx"
                shutil.copy(path, baked)
                common.slim_fbx = slim
                path = aliens.export(coll, "Fixture")
            finally:
                common.slim_fbx = slim
                common.configure(reset=True)
            cls.data, cls.raw = path.read_bytes(), baked.read_bytes()
            cls.folder = Path(tmp).name.encode()
            cls.baked, _ = cls.read(baked)
            cls.poses, cls.lift = cls.read(path)

    @classmethod
    def fixture(cls):
        """A box on two bones, the second turning, moving and back again, with a shape key that raises the top."""
        bpy, common = cls.bpy, cls.common
        coll = common.fresh_collection("Fixture")
        rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
        coll.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        low = rig.data.edit_bones.new("low")
        low.head, low.tail = (0, 0, 0), (0, 0, 0.5)
        high = rig.data.edit_bones.new("high")
        high.head, high.tail, high.parent = (0, 0, 0.5), (0, 0, 1.0), low
        spin = rig.data.edit_bones.new("spin")
        spin.head, spin.tail, spin.parent = (0, 0, 1.0), (0, 0, 1.3), low
        bpy.ops.object.mode_set(mode="OBJECT")

        mesh = bpy.data.meshes.new("Body")
        corners = [(x, y, z) for z in (0.0, 0.5, 1.0) for x, y in ((-0.1, -0.1), (0.1, -0.1), (0.1, 0.1), (-0.1, 0.1))]
        faces = [(a + i, a + (i + 1) % 4, a + 4 + (i + 1) % 4, a + 4 + i) for a in (0, 4) for i in range(4)]
        shard = [(0.4, -0.05, 1.1), (0.5, -0.05, 1.1), (0.5, 0.05, 1.1), (0.4, 0.05, 1.1)]     # off the spinning bone's axis
        mesh.from_pydata(corners + shard, [], faces + [(3, 2, 1, 0), (8, 9, 10, 11), (12, 13, 14, 15)])
        mesh.uv_layers.new()
        mesh.materials.append(common.palette_material())
        body = bpy.data.objects.new("Body", mesh)
        coll.objects.link(body)
        body.parent = rig
        body.modifiers.new("Armature", "ARMATURE").object = rig
        body.vertex_groups.new(name="low").add(range(4), 1.0, "REPLACE")
        body.vertex_groups.new(name="high").add(range(4, 12), 1.0, "REPLACE")
        body.vertex_groups.new(name="spin").add(range(12, 16), 1.0, "REPLACE")
        body.shape_key_add(name="Basis", from_mix=False)
        key = body.shape_key_add(name="Raised", from_mix=False)
        for i in range(8, 12):
            key.data[i].co.z += LIFT
        key.value = 0.0

        bone = rig.pose.bones["high"]
        bone.rotation_mode = "XYZ"
        for frame in range(1, FRAMES + 1):
            turn = math.sin(2 * math.pi * (frame - 1) / (FRAMES - 1))
            bone.rotation_euler = (0.6 * turn, 0, 0)
            bone.location = (0.05 * turn, 0, 0)
            bone.keyframe_insert("rotation_euler", frame=frame)
            bone.keyframe_insert("location", frame=frame)
            spinner = rig.pose.bones["spin"]
            spinner.rotation_mode = "XYZ"
            spinner.rotation_euler = (0, 2 * math.pi * (frame - 1) / (FRAMES - 1), 0)          # one full turn
            spinner.keyframe_insert("rotation_euler", frame=frame)
        common.stash_clip(rig, rig.animation_data.action, "Sway", fps=common.GLB_FPS).mute = False
        rig.scale = (SCALE,) * 3
        common.apply_rig_scale(coll)
        bpy.context.view_layer.update()
        return coll

    @classmethod
    def read(cls, path):
        """Every vertex in the world on every frame, and how far the shape key moves the ones it moves."""
        bpy = cls.bpy
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = cls.common.GLB_FPS
        bpy.ops.import_scene.fbx(filepath=str(path), anim_offset=0.0)
        body = next(o for o in sc.objects if o.type == "MESH")
        poses = []
        for frame in range(FRAMES + 1):
            sc.frame_set(frame)
            posed = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            poses.append([posed.matrix_world @ v.co for v in posed.data.vertices])
        basis, raised = body.data.shape_keys.key_blocks[:2]
        turn = body.matrix_world.to_3x3()
        moves = [(turn @ (b.co - a.co)).length for a, b in zip(basis.data, raised.data)]
        return poses, [m for m in moves if m > 1e-5]

    def test_no_folder_of_this_computer_is_in_the_file(self):
        self.assertIn(self.folder, self.raw)                                 # or this test would prove nothing
        for part in (self.folder, str(Path.home()).encode(), Path.home().as_posix().encode()):
            self.assertNotIn(part, self.data)
        self.assertIn(b"../Palette/" + self.common.PALETTE_PNG.encode(), self.data)

    def test_every_frame_has_the_baked_pose(self):
        worst = max((a - b).length for was, now in zip(self.baked, self.poses) for a, b in zip(was, now))
        self.assertLess(worst, TOLERANCE)
        moved = max((a - b).length for a, b in zip(self.poses[1], self.poses[FRAMES // 4]))
        self.assertGreater(moved, 0.1)                                       # the clip was read back, not a still pose
        self.assertLess(len(self.data), len(self.raw))

    def test_a_full_turn_is_not_read_as_standing_still(self):
        travelled = sum((now[12] - was[12]).length for was, now in zip(self.poses[1:], self.poses[2:]))
        self.assertGreater(travelled, 2 * math.pi * 0.4)                     # once round, at no less than its distance from the axis

    def fail_on(self, target, name):
        """Slim a copy of the baked file in place with one step failing: the error is raised and neither that file nor a temporary one stays."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Fixture.fbx"
            path.write_bytes(self.raw)
            with mock.patch.object(target, name, side_effect=self.cut_off), self.assertRaisesRegex(RuntimeError, "Fixture.fbx failed, removed"):
                self.slimmer.slim(path)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    @staticmethod
    def cut_off(*args):
        if isinstance(args[0], str):                                         # the writer: leave half a file behind
            Path(args[0]).write_bytes(b"Kaydara")
        raise OSError("disk full")

    def test_a_failed_write_leaves_no_file(self):
        from io_scene_fbx import encode_bin
        self.fail_on(encode_bin, "write")

    def test_a_failed_slimming_leaves_no_file(self):
        self.fail_on(self.slimmer, "slim_tree")

    def test_the_shape_key_is_scaled_with_the_mesh(self):
        self.assertEqual(len(self.lift), 4)
        for move in self.lift:
            self.assertAlmostEqual(move, LIFT * SCALE, delta=1e-4)


if __name__ == "__main__":
    unittest.main()
