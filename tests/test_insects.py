"""The insects and arachnids keep their anatomy: rigged, on the floor, within budget, and the ant and caterpillar with the moving parts their GLBs carry."""
import json
import struct
import unittest
from pathlib import Path

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"


MANIFEST = MODELS.parent / "manifest.json"
GROUP_TYPES = ("animals/insect", "animals/arachnid")
FLOOR = 0.0005                   # metres: GLB rounding, not a sunk foot


def document(model_id):
    data = (MODELS / f"{model_id}.glb").read_bytes()
    length = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + length])


def node_names(model_id):
    return [n.get("name", "") for n in document(model_id)["nodes"]]


def lowest(model_id):
    """The lowest point of the rest pose (glTF is Y up)."""
    doc = document(model_id)
    positions = (prim["attributes"]["POSITION"] for mesh in doc["meshes"] for prim in mesh["primitives"])
    return min(doc["accessors"][i]["min"][1] for i in positions)


def group():
    assets = json.loads(MANIFEST.read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a["type"].startswith(GROUP_TYPES)]


class Ant(unittest.TestCase):
    def test_six_legs_three_per_side_and_two_antennae(self):
        names = node_names("GN_Ant_01")
        for side in "LR":
            self.assertEqual(sorted(n for n in names if n.startswith(f"Leg_{side}")), [f"Leg_{side}{i}" for i in range(3)])
        self.assertEqual(sorted(n for n in names if n.startswith("Antenna_")), ["Antenna_L", "Antenna_R"])


class Group(unittest.TestCase):
    def test_every_one_is_rigged_with_an_idle_and_a_way_of_moving(self):
        for a in group():
            with self.subTest(a["id"]):
                self.assertTrue(a["rigged"])
                self.assertIn("Idle", a["clips"])
                self.assertTrue(set(a["clips"]) & {"Walk", "Fly", "Hop"}, a["clips"])

    def test_every_one_stands_on_the_floor(self):
        for a in group():
            with self.subTest(a["id"]):
                self.assertLess(abs(lowest(a["id"])), FLOOR)

    def test_small_creatures_stay_cheap(self):
        for a in group():
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], 720)


class Caterpillar(unittest.TestCase):
    def test_head_and_ten_to_thirteen_body_segments(self):
        names = node_names("GN_Caterpillar_01")
        self.assertIn("Head", names)
        segs = sorted(int(n[3:]) for n in names if n.startswith("Seg") and n[3:].isdigit())
        # Seg0 is the body the others move against and is not a bone: Seg1..SegN are all there, with no gap
        self.assertEqual(segs, list(range(1, len(segs) + 1)))
        self.assertTrue(10 <= len(segs) + 1 <= 13, f"{len(segs) + 1} body segments")


if __name__ == "__main__":
    unittest.main()
