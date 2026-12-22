"""Functions whose nested conditional expressions became if-chains answer exactly as before: vehicles.wheel_role (which side a wheel is on) and pet_shapes.row_letters (the colour of each plane of an animal's coat)."""

import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art" / "scripts"))

# these scripts import Blender modules at the top but use them only inside functions: import them with stand-ins, then take the stand-ins away again
_stubs = [n for n in ("bpy", "bmesh", "mathutils", "common", "props_lib", "quadruped_rig", "quadruped_builder") if n not in sys.modules]
for _n in _stubs:
    sys.modules[_n] = types.ModuleType(_n)
sys.modules["mathutils"].Vector = lambda *a: a
sys.modules["mathutils"].Matrix = sys.modules["mathutils"].Euler = object
try:
    import pet_shapes
    import vehicles
finally:
    for _n in _stubs:
        sys.modules.pop(_n, None)


class Conditionals(unittest.TestCase):
    def test_wheel_role_names_the_side(self):
        self.assertEqual(vehicles.wheel_role(0.0, 1.234), "Wheel@C@1.23")
        self.assertEqual(vehicles.wheel_role(0.0499, 0.0), "Wheel@C@0.0")
        self.assertEqual(vehicles.wheel_role(0.05, 0.0), "Wheel@L@0.0")
        self.assertEqual(vehicles.wheel_role(0.9, -2.5), "Wheel@L@-2.5")
        self.assertEqual(vehicles.wheel_role(-0.9, -2.5), "Wheel@R@-2.5")
        self.assertEqual(vehicles.wheel_role(-0.05, 2.0), "Wheel@R@2.0")

    def test_a_coat_row_gives_every_plane_a_letter(self):
        self.assertEqual(pet_shapes.row_letters("A", 8), "A" * 8)
        self.assertEqual(pet_shapes.row_letters("A", 6), "A" * 6)
        self.assertEqual(pet_shapes.row_letters("ABCDEFGH", 8), "ABCDEFGH")
        five = pet_shapes.row_letters("TUSLB", 8)                     # top, upper bevel, side, lower bevel, belly: the same on both sides
        self.assertEqual(five, "USLBLSUT")
        self.assertEqual(five[:7], five[6::-1])


if __name__ == "__main__":
    unittest.main()
