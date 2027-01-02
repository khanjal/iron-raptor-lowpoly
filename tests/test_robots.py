"""The office robots (docs/assets/briefs/office-robots.md): machines on the people's skeleton, mirrored, on their feet, and ready to be dressed."""
import json
import re
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog_robots

from tests import glbrig
from tools import paints

IDS = tuple(catalog_robots.ROBOTS.values())
CLIPS = {"Idle", "Walk", "Sit"}
TRIANGLES = 5500
# the bones between which something soft is shared; every other part keeps its shape
SOFT = {"pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head"}
TOES = ({"foot_l", "ball_l"}, {"foot_r", "ball_r"})
WEAR = {"hat", "brow", "ears", "top", "lobes", "face", "neck", "hang", "chest", "back", "wrist"}
NUMBERS = {name: number for number, (name, _) in enumerate(paints.palette_entries())}
LIGHTS = ("Eyes", "Lights", "Visor", "Seams")
MOMENTS = ((None, 0), ("Walk", .25), ("Sit", 0))         # clip, share of its length


class Robot:
    """A robot's GLB: its nodes, and the points of each mesh with the bones that hold them."""

    def __init__(self, aid):
        self.doc, blob = glbrig.read(ROOT / "site" / "models" / f"{aid}.glb")
        self.nodes = {node["name"]: node for node in self.doc["nodes"]}
        self.points, self.holds, self.swatches, self.triangles = defaultdict(list), defaultdict(list), defaultdict(set), 0
        for node in self.doc["nodes"]:
            if "mesh" not in node:
                continue
            bones = [self.doc["nodes"][joint]["name"] for joint in self.doc["skins"][node["skin"]]["joints"]]
            for prim in self.doc["meshes"][node["mesh"]]["primitives"]:
                at = {key: glbrig.accessor(self.doc, blob, index) for key, index in prim["attributes"].items()}
                self.triangles += self.doc["accessors"][prim["indices"]]["count"] // 3
                self.points[node["name"]] += at["POSITION"]
                held = [{bones[j]: w for j, w in zip(joints, weights) if w > .001} for joints, weights in zip(at["JOINTS_0"], at["WEIGHTS_0"])]
                self.holds[node["name"]] += held
                for (u, v), bone in zip(at["TEXCOORD_0"], held):
                    self.swatches[int(v * 16) * 16 + int(u * 16)] |= set(bone)


class Robots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.robots = {aid: Robot(aid) for aid in IDS}
        cls.manifest = {asset["id"]: asset for asset in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]}
        cls.wear = json.loads((ROOT / "art" / "data" / "wear_points.json").read_text(encoding="utf-8"))

    def test_it_has_the_clips_of_a_desk_and_is_light(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                self.assertEqual({clip["name"] for clip in robot.doc["animations"]}, CLIPS)
                self.assertLessEqual(robot.triangles, TRIANGLES)

    def test_parts_keep_their_shape(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                for held in (held for mesh in robot.holds.values() for held in mesh):
                    self.assertAlmostEqual(sum(held.values()), 1, places=2)
                    self.assertTrue(len(held) == 1 or set(held) <= SOFT or set(held) in TOES, held)

    def test_sitting_bends_no_part(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                self.assertFalse([mesh["name"] for mesh in robot.doc["meshes"] for prim in mesh["primitives"] if prim.get("targets")])

    def test_it_stands_on_the_floor_and_is_mirrored(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                points = robot.points[aid]
                self.assertAlmostEqual(min(y for _x, y, _z in points), 0, delta=.002)
                self.assertAlmostEqual(min(x for x, _y, _z in points), -max(x for x, _y, _z in points), delta=.002)

    def test_every_limb_has_its_mirror_image(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                limbs = defaultdict(list)
                for point, held in zip(robot.points[aid], robot.holds[aid]):
                    limbs[max(held, key=held.get)].append(point)
                left = [bone for bone in limbs if re.search("_[lL]$", bone)]
                self.assertGreater(len(left), 10)
                for bone in left:
                    here, there = limbs[bone], limbs[bone[:-1] + ("R" if bone.endswith("L") else "r")]
                    mirrored = {(round(-x, 3), round(y, 3), round(z, 3)) for x, y, z in there}
                    self.assertEqual(len(here), len(there), bone)
                    self.assertTrue(all(any(abs(a - x) + abs(b - y) + abs(c - z) < .004 for a, b, c in mirrored) for x, y, z in here), bone)

    def test_no_part_is_loose(self):
        for aid, _robot in self.robots.items():
            with self.subTest(aid):
                model, seen = glbrig.Model(ROOT / "site" / "models" / f"{aid}.glb"), {}
                for clip, share in MOMENTS:
                    posed = glbrig.Posed(model, model.pose(clip, share * model.keys(clip) if clip else 0))
                    self.assertEqual([model.names[model.parts[i].bone] for i in glbrig.loose(posed, seen)], [], clip)

    def test_what_stands_on_its_head_can_be_hidden(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                crest = f"{aid}_Crest"
                self.assertEqual({bone for held in robot.holds[crest] for bone in held}, {"Head"})
                self.assertGreater(max(y for _x, y, _z in robot.points[crest]), max(y for _x, y, _z in robot.points[aid]))
                self.assertEqual([choice["node"] for option in self.manifest[aid]["options"] for choice in option["choices"]], [crest])

    def test_the_eyes_look_forward(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                eyes = [point for point, held in zip(robot.points[aid], robot.holds[aid]) if set(held) & {"Eye_L", "Eye_R"}]
                head = [point for point, held in zip(robot.points[aid], robot.holds[aid]) if "Head" in held]
                self.assertTrue(eyes)
                self.assertGreater(min(z for _x, _y, z in eyes), .8 * max(z for _x, _y, z in head))

    def test_everything_worn_has_a_place(self):
        for aid, _robot in self.robots.items():
            with self.subTest(aid):
                self.assertEqual(set(self.wear[aid]), WEAR)

    def test_every_part_has_a_color_of_its_own(self):
        for aid, robot in self.robots.items():
            with self.subTest(aid):
                parts = catalog_robots.PAINTS_ROBOTS[aid]["parts"]
                self.assertEqual(len(set(parts.values())), len(parts))
                for part, name in parts.items():
                    self.assertIn(NUMBERS[name], robot.swatches, part)
                self.assertTrue(set(parts) & set(LIGHTS))
                for preset in catalog_robots.PAINTS_ROBOTS[aid]["presets"].values():
                    self.assertEqual(len(set(preset["set"].values())), len(parts))
                    self.assertNotEqual(preset["set"].get("Visor"), "glow_white")           # the eyes on it
                self.assertTrue(all(parts[part].startswith("glow_") for part in set(parts) & set(LIGHTS)))


if __name__ == "__main__":
    unittest.main()
