"""The insects and arachnids keep their anatomy: rigged, the right number of feet, nothing loose or under the floor in any clip, within budget, and the ant
and caterpillar with the moving parts their GLBs carry."""
import json
import struct
import sys
import unittest
from pathlib import Path

from tests import glbrig

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import catalog

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"


MANIFEST = MODELS.parent / "manifest.json"
GROUP_TYPES = ("animals/insect", "animals/arachnid")
FLOOR = 0.00001                  # metres below z = 0 a clip may dip: float rounding only
FOOT = 0.00033                   # metres: a part whose lowest point is this close to the floor at rest is standing on it
SAMPLES = 6                      # poses of each clip looked at for parts coming apart
FEET = {"GN_Caterpillar_01": 16, "GN_Mantis_01": 4}          # the rest: six for an insect (a mantis holds two up), eight for an arachnid


def node_names(model_id):
    data = (MODELS / f"{model_id}.glb").read_bytes()
    length = struct.unpack("<I", data[12:16])[0]
    return [n.get("name", "") for n in json.loads(data[20:20 + length])["nodes"]]


def group():
    assets = json.loads(MANIFEST.read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a["type"].startswith(GROUP_TYPES)]


class Group(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {a["id"]: glbrig.Model(MODELS / f"{a['id']}.glb") for a in group()}

    def test_every_one_is_rigged_with_an_idle_and_a_way_of_moving(self):
        for a in group():
            with self.subTest(a["id"]):
                self.assertTrue(a["rigged"])
                self.assertIn("Idle", a["clips"])
                self.assertTrue(set(a["clips"]) & {"Walk", "Fly", "Hop"}, a["clips"])

    def test_every_one_has_its_species_number_of_feet(self):
        for a in group():
            with self.subTest(a["id"]):
                posed = glbrig.Posed(self.models[a["id"]], self.models[a["id"]].pose())
                feet = sum(1 for low, _ in posed.boxes if low[1] < FOOT)
                self.assertEqual(feet, FEET.get(a["id"], 8 if a["type"].startswith("animals/arachnid") else 6))

    def test_no_part_comes_loose_in_any_clip(self):
        for name, model in self.models.items():
            seen = {}
            poses = [(None, 0)] + [(c, k) for c in model.clips for k in range(0, model.keys(c), max(1, model.keys(c) // SAMPLES))]
            for clip, key in poses:
                with self.subTest(name, clip=clip, key=key):
                    posed = glbrig.Posed(model, model.pose(clip, key))
                    self.assertEqual([(model.names[model.parts[i].bone], i) for i in glbrig.loose(posed, seen)], [])

    def test_nothing_sinks_below_the_floor_in_any_clip(self):
        for name, model in self.models.items():
            for clip in model.clips:
                with self.subTest(name, clip=clip):
                    low = min(model.lowest(model.pose(clip, k)) for k in range(model.keys(clip)))
                    self.assertGreater(low, -FLOOR)

    def test_small_creatures_stay_cheap(self):
        for a in group():
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], 720)


class Crawlers(unittest.TestCase):
    def test_every_walker_and_hopper_has_its_clips(self):
        clips = {a["id"]: a["clips"] for a in group()}
        for name in catalog.CRAWLERS:
            aid = catalog.BUILD["insects"]["critters"][name]
            with self.subTest(name):
                wanted = {"Attack", "Hit", "Death"} | (set() if name in catalog.HOPPERS else {"Run"})
                self.assertEqual(wanted - set(clips[catalog.SITE_IDS.get(aid, aid)]), set())


class Ant(unittest.TestCase):
    def test_six_legs_three_per_side_and_two_antennae(self):
        names = node_names("GN_Ant_01")
        for side in "LR":
            self.assertEqual(sorted(n for n in names if n.startswith(f"Leg_{side}")), [f"Leg_{side}{i}" for i in range(3)])
        self.assertEqual(sorted(n for n in names if n.startswith("Antenna_")), ["Antenna_L", "Antenna_R"])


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
