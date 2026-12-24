"""The holiday set: the string light pieces join, nothing on a tree floats, closed solids face outward, and lights have markers."""
import json
import unittest

from tests import touching
from tests.glbrig import cross, dot, sub
from tests.test_furniture_hinges import ROOT, triangles

MODELS = ROOT / "site" / "models"
IDS = [f"GD_{stem}_{n:02d}" for stem, count in (("Sleigh", 1), ("StringLights", 3), ("Wreath", 2), ("ChristmasTree", 2),
                                                 ("Snowman", 2), ("Present", 2)) for n in range(1, count + 1)]
TREES = ("GD_ChristmasTree_01", "GD_ChristmasTree_02")
# each string piece's couplers: (where its outer face is, which way it looks), in Blender space
JOINTS = {"GD_StringLights_01": (((-1.0, 0, 0), (-1, 0, 0)), ((1.0, 0, 0), (1, 0, 0))),
          "GD_StringLights_02": (((-0.5, 0, 0), (-1, 0, 0)), ((0, -0.5, 0), (0, -1, 0))),
          "GD_StringLights_03": (((0, 0, 0), (-1, 0, 0)),)}
# the part that glows and the markers that stand for it
GLOWING = {"GD_StringLights_01": "Light_Bulbs", "GD_StringLights_02": "Light_Bulbs", "GD_StringLights_03": "Light_Bulbs"}
TREE_GLOWS = ("Light_Lights_Low", "Light_Lights_Middle", "Light_Lights_High")
STAR = (0.0, 0.0, 1.475)


def model(aid, roles=()):
    """{part or "": triangles} in Blender space (the GLB has y up)."""
    found = triangles(MODELS / f"{aid}.glb", set(roles))
    return {role: [tuple((p[0], -p[2], p[1]) for p in tri) for tri in tris] for role, tris in found.items()}


def markers(aid):
    return json.loads((MODELS / f"{aid}.interactions.json").read_text(encoding="utf-8"))["emitters"]


class Strings(unittest.TestCase):
    def test_the_couplers_meet_end_to_end(self):
        for aid, ends in JOINTS.items():
            points = [p for tris in model(aid, ["Bulbs"]).values() for tri in tris for p in tri]
            for at, way in ends:
                near = [p for p in points if sum(v * v for v in sub(p, at)) < 0.04 ** 2]
                self.assertTrue(near, f"{aid}: no coupler at {at}")
                face = [p for p in near if abs(dot(sub(p, at), way)) < 1e-4]
                self.assertGreaterEqual(len(set(face)), 6, f"{aid}: no flat face at {at}")
                self.assertLess(max(dot(sub(p, at), way) for p in near), 1e-4, f"{aid}: reaches past {at}")
                for axis in range(3):
                    middle = (min(p[axis] for p in face) + max(p[axis] for p in face)) / 2
                    self.assertAlmostEqual(middle, at[axis], delta=0.004, msg=f"{aid}: the coupler at {at} is off the line")


class Solids(unittest.TestCase):
    def test_nothing_on_a_tree_floats(self):
        for aid in TREES:
            pieces = [piece for role, tris in model(aid, ["Lights"]).items() for piece in touching.split(role, tris)]
            loose = touching.loose(pieces, touching.FLOOR)
            self.assertEqual([(pieces[i].group, pieces[i].box[0]) for i in loose], [], f"{aid}: pieces touching nothing")

    def test_closed_solids_face_outward(self):
        for aid in IDS:
            for role, tris in model(aid, ["Bulbs", "Lights"]).items():
                for piece in touching.split(role, tris):
                    if not piece.closed:
                        continue
                    start = piece.box[0]
                    volume = sum(dot(sub(a, start), cross(sub(b, start), sub(c, start))) for a, b, c in (f.tri for f in piece.faces))
                    self.assertGreater(volume, 0.0, f"{aid}: a solid at {start} is inside out")

    def test_the_sleigh_stays_light(self):
        self.assertLess(sum(len(t) for t in model("GD_Sleigh_01").values()), 1500)


class Markers(unittest.TestCase):
    def test_each_glowing_group_has_a_light_in_it(self):
        for aid, name in GLOWING.items():
            corners = [p for tri in model(aid, ["Bulbs"])["Bulbs"] for p in tri]
            at = markers(aid)[name]["position"]
            self.assertLess(min(sum(v * v for v in sub(p, at)) for p in corners) ** 0.5, 0.03, f"{aid}: {name} is in no bulb")

    def test_the_trees_lights_are_deep_among_its_bulbs(self):
        corners = [p for tri in model("GD_ChristmasTree_01", ["Lights"])["Lights"] for p in tri]
        for name in TREE_GLOWS:
            at = markers("GD_ChristmasTree_01")[name]["position"]
            self.assertLess((at[0] ** 2 + at[1] ** 2) ** 0.5, 0.12, f"{name} is near the outside")
            self.assertTrue(min(p[2] for p in corners) < at[2] < max(p[2] for p in corners), f"{name} is above or below the lights")

    def test_the_star_has_its_own_light(self):
        self.assertLess(max(abs(v) for v in sub(markers("GD_ChristmasTree_01")["Light_Star"]["position"], STAR)), 0.01)


if __name__ == "__main__":
    unittest.main()
