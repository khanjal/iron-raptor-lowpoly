"""What common.export_fbx writes, on a small fixture read back from the file, and what _measure measures. Needs Blender's Python (bpy): skipped without it, so run it
there after changing the exporter (python -m unittest tests.test_fbx_export)."""
import importlib.util
import math
import sys
import tempfile
import unittest
from pathlib import Path

HAVE_BPY = importlib.util.find_spec("bpy") is not None
SCRIPTS = Path(__file__).resolve().parents[1] / "art" / "scripts"
ROTTEN = "Rotten"                      # the choice that is not shown first


@unittest.skipUnless(HAVE_BPY, "needs Blender's Python (bpy)")
class FbxExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bpy
        sys.path.insert(0, str(SCRIPTS))
        import common
        cls.bpy, cls.common = bpy, common
        bpy.ops.wm.read_factory_settings(use_empty=True)
        cls.coll = bpy.data.collections.new("Fixture")
        bpy.context.scene.collection.children.link(cls.coll)
        body = cls.box("Body", None, (0, 0, 0), 0)
        door = cls.box("Door", body, (0.4, -0.3, 0.5), 30)
        pull = cls.box("Pull", door, (0.2, -0.1, 0.1), 20)                 # a part on a part
        cls.box("Ring", pull, (0.05, -0.02, -0.03), 10)                    # and on that one
        for name, default in (("Fresh", True), (ROTTEN, False)):
            choice = cls.box(name, body, (0, 0, 2 if default else 5), 0)
            choice["option_group"], choice["option"], choice["option_default"], choice["option_order"] = "Condition", name, default, int(not default)
        bpy.context.view_layer.update()
        cls.before = cls.bounds(cls.coll.all_objects)
        with tempfile.TemporaryDirectory() as tmp:
            common.configure(out=tmp, formats="fbx")
            try:
                path = common.export_fbx(cls.coll, "Fixture.fbx", sockets=False)
            finally:
                common.configure(reset=True)
            cls.kept = sorted(o.name for o in cls.coll.all_objects)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.fbx(filepath=str(path))
        bpy.context.view_layer.update()
        cls.after = cls.bounds(bpy.context.scene.objects)

    @classmethod
    def box(cls, name, parent, location, turn):
        mesh = cls.bpy.data.meshes.new(name)
        corners = [(x, y, z) for x in (-0.1, 0.1) for y in (-0.05, 0.05) for z in (0.0, 0.2)]
        mesh.from_pydata(corners, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        obj = cls.bpy.data.objects.new(name, mesh)
        cls.coll.objects.link(obj)
        obj.parent, obj.location, obj.rotation_euler = parent, location, (0, 0, math.radians(turn))
        return obj

    @staticmethod
    def bounds(objects):
        out = {}
        for o in objects:
            if o.type == "MESH":
                pts = [o.matrix_world @ v.co for v in o.data.vertices]
                out[o.name] = [round(f(p[i] for p in pts), 4) for f in (min, max) for i in range(3)]
        return out

    def test_parts_on_parts_keep_their_places(self):
        for name in ("Body", "Door", "Pull", "Ring", "Fresh"):
            for was, now in zip(self.before[name], self.after[name]):
                self.assertAlmostEqual(was, now, delta=0.001, msg=name)

    def test_only_the_choice_shown_first_is_written(self):
        self.assertNotIn(ROTTEN, self.after)
        self.assertIn(ROTTEN, self.kept)                                  # and it is back in the collection

    def test_shape_keys_are_written_at_the_meshs_scale(self):
        """A shape key read back from the file moves its vertex as far, and the same way, as the mesh says."""
        bpy = self.bpy
        coll = bpy.data.collections.new("Shaped")
        bpy.context.scene.collection.children.link(coll)
        mesh = bpy.data.meshes.new("Shaped")
        mesh.from_pydata([(0, 0, 0), (1, 0, 0), (0, 0, 2)], [], [(0, 1, 2)])
        obj = bpy.data.objects.new("Shaped", mesh)
        coll.objects.link(obj)
        obj.shape_key_add(name="Basis")
        obj.shape_key_add(name="S").data[2].co = (0, .5, 2)
        with tempfile.TemporaryDirectory() as tmp:
            self.common.configure(out=tmp, formats="fbx")
            try:
                path = self.common.export_fbx(coll, "Shaped.fbx", sockets=False)
            finally:
                self.common.configure(reset=True)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.fbx(filepath=str(path))
        bpy.context.view_layer.update()
        back = next(o for o in bpy.context.scene.objects if o.type == "MESH")
        key = back.data.shape_keys.key_blocks[1]
        for was, now in zip((0, 0, 2), back.matrix_world @ back.data.vertices[2].co):
            self.assertAlmostEqual(was, now, delta=.001)
        for was, now in zip((0, .5, 2), back.matrix_world @ key.data[2].co):
            self.assertAlmostEqual(was, now, delta=.001)

    def test_a_turned_mesh_is_measured_from_its_vertices(self):
        bpy = self.bpy
        mesh = bpy.data.meshes.new("Diamond")
        mesh.from_pydata([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)], [], [(0, 1, 2, 3)])
        obj = bpy.data.objects.new("Diamond", mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.rotation_euler = (0, 0, math.radians(45))
        bpy.context.view_layer.update()
        _, lo, hi = self.common._measure([obj])
        self.assertAlmostEqual(hi[0] - lo[0], math.sqrt(2), delta=1e-4)      # its own box, turned, is twice as wide as that
        bpy.data.objects.remove(obj, do_unlink=True)


if __name__ == "__main__":
    unittest.main()
