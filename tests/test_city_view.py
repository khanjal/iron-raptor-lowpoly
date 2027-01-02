"""The view from a high window (tools/catalog_city.py): the sizes of the brief, light enough for a whole city, painted from the palette alone, right side
out, nothing floating, and the far vehicles passing for their near ones."""

import itertools
import json
import unittest
from pathlib import Path

from tests import farlod, touching
from tests.fastskin import Skinning
from tests.glbflicker import flicker
from tests.glbrig import accessor, read
from tests.peoplerig import Skinned
from tests.test_farm_clips import HEN_STRAY, lowest_of_all, toe_states
from tests.test_flush_marks import triangles
from tests.test_wild_clips import SINK, placed, stays
from tools import catalog_city

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
WINGS = {("Wing_L", "hinge"), ("Wing_R", "hinge")}
MOVING = {"GN_GullFlying_01": WINGS, "GN_PigeonFlying_01": WINGS, "GN_HawkFlying_01": WINGS, "GB_TowerCrane_01": {("Jib", "spin")}}
RIGGED = "GN_Pigeon_01"
AFLOAT = {"GN_GullFlying_01", "GN_PigeonFlying_01", "GN_HawkFlying_01", "GV_AirlinerFar_01"}           # nothing under them
BUDGET = {"NT_Cloud": 400, "NT_Palm": 150, "GB_Roof": 1000, "GB_TowerCrane": 1500, RIGGED: 800}
OTHERS = 650
# id: (width, height, length) in metres, glTF axes
SIZES = {
    "GV_SedanFar_01": (1.93, 1.50, 4.96), "GV_TaxiFar_01": (1.93, 1.72, 4.96), "GV_VanFar_01": (2.04, 2.26, 5.74), "GV_PickupFar_01": (2.06, 1.82, 5.70),
    "GV_CityBusFar_01": (2.63, 3.16, 12.02), "GV_BoxTruckFar_01": (2.50, 3.38, 7.62), "GV_FerryFar_01": (9.0, 9.6, 32.0), "GV_TugFar_01": (7.2, 8.75, 20.1),
    "GV_SailboatFar_01": (3.2, 12.75, 9.8), "GV_AirlinerFar_01": (34.84, 11.15, 38.0), "NT_Cloud_01": (30.2, 7.14, 15.5), "NT_Cloud_02": (59.9, 9.18, 19.9),
    "NT_Cloud_03": (48.1, 17.34, 22.7), "GN_GullFlying_01": (1.35, 0.128, 0.635), "GN_PigeonFlying_01": (0.66, 0.086, 0.365),
    "GN_HawkFlying_01": (1.24, 0.164, 0.565), RIGGED: (0.13, 0.236, 0.321), "GB_RoofWaterTower_01": (3.9, 8.2, 3.87), "GB_RoofUnit_01": (2.3, 2.14, 5.1),
    "GB_RoofMast_01": (1.8, 11.96, 1.8), "GB_TowerCrane_01": (5.0, 49.5, 55.6), "NT_StreetTreeFar_01": (6.25, 8.95, 6.27),
    "NT_PalmFar_01": (3.59, 12.0, 3.52), "NT_PalmFar_02": (5.65, 7.0, 5.68),
}
PAIRS = (("GV_Sedan_01", "GV_SedanFar_01"), ("GV_Taxi_Yellow_01", "GV_TaxiFar_01"), ("GV_Van_01", "GV_VanFar_01"), ("GV_Pickup_01", "GV_PickupFar_01"))


def budget(aid):
    return next((most for start, most in BUDGET.items() if aid.startswith(start)), OTHERS)


def mesh_pieces(path):
    """The triangles of a GLB by connected piece, corners welded by position and each mesh on its own."""
    doc, blob = read(path)
    for mesh in doc["meshes"]:
        tris = []
        for prim in mesh["primitives"]:
            spots = accessor(doc, blob, prim["attributes"]["POSITION"])
            order = [i[0] for i in accessor(doc, blob, prim["indices"])]
            tris += [tuple(tuple(round(c, 4) for c in spots[i]) for i in order[k:k + 3]) for k in range(0, len(order), 3)]
        yield from welded_pieces(tris)


def welded_pieces(tris):
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            a = parent[a]
        return a
    for a, b, c in tris:
        parent[find(a)] = find(b)
        parent[find(b)] = find(c)
    pieces = {}
    for tri in tris:
        pieces.setdefault(find(tri[0]), []).append(tri)
    return pieces.values()


def volume(tris):
    """Six times the signed volume: negative when the faces look inward."""
    ox, oy, oz = tris[0][0]
    total = 0.0
    for tri in tris:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = [(x - ox, y - oy, z - oz) for x, y, z in tri]
        total += ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)
    return total


def head_at(model, skin, key, head):
    points = placed(model, skin, "Peck", key)
    return [points[i] for i in head]


def adrift(pieces):
    """The pieces that nothing joins to the longest one, the body of what flies."""
    joined, seen = [max(range(len(pieces)), key=lambda i: pieces[i].box[1][1] - pieces[i].box[0][1])], {}
    rest = set(range(len(pieces))) - set(joined)
    for here in joined:                                                     # grows as it is walked
        found = [other for other in sorted(rest) if touching.joins(pieces, here, other, frozenset(), seen)]
        rest.difference_update(found)
        joined.extend(found)
    return sorted(rest)


class CityView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog_city.ASSETS_CITY}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets if aid != RIGGED}

    def test_sizes_and_budgets(self):
        self.assertEqual(set(SIZES), set(self.assets))
        for aid, asset in self.assets.items():
            with self.subTest(aid):
                self.assertLessEqual(asset["triangles"], budget(aid))
                for want, got in zip(SIZES[aid], asset["size"]):
                    self.assertAlmostEqual(got, want, delta=max(0.004, want * 0.03))

    def test_they_stand_on_the_ground(self):
        for aid in self.tris:
            with self.subTest(aid):
                if aid not in AFLOAT:
                    self.assertAlmostEqual(min(p[1] for _, tri in self.tris[aid] for p in tri), 0.0, delta=0.002)

    def test_right_side_out(self):
        """Every closed piece has its faces outward: a car body drawn inside out looks nearly right until the light is on the other side."""
        for aid in self.tris:
            with self.subTest(aid):
                self.assertFalse([len(piece) for piece in mesh_pieces(MODELS / f"{aid}.glb") if volume(piece) < 0])

    def test_no_two_colours_lie_in_one_plane(self):
        for aid in self.tris:
            with self.subTest(aid):
                self.assertFalse(flicker(self.tris[aid]))

    def test_nothing_floats(self):
        """Every piece leads to the ground, or to the body of what flies."""
        for aid in self.tris:
            with self.subTest(aid):
                pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in self.tris[aid]])
                self.assertFalse(adrift(pieces) if aid in AFLOAT else touching.loose(pieces, touching.FLOOR))

    def test_moving_parts_and_clips(self):
        for aid, asset in self.assets.items():
            with self.subTest(aid):
                self.assertEqual({(name, p["kind"]) for name, p in asset["parts"].items()}, MOVING.get(aid, set()))
        self.assertEqual(self.assets[RIGGED]["clips"], ["Idle", "Walk", "Peck"])

    def test_wings_beat_as_mirror_images(self):
        for aid in [a for a, parts in MOVING.items() if parts == WINGS]:
            with self.subTest(aid):
                asset = self.assets[aid]
                left, right = asset["parts"]["Wing_L"], asset["parts"]["Wing_R"]
                self.assertAlmostEqual(left["limit"], -right["limit"])
                self.assertAlmostEqual(left["pivot"][0], -right["pivot"][0])

    def test_far_vehicles_pass_for_the_near_ones(self):
        for near, far in PAIRS:
            with self.subTest(far):
                got = farlod.compare(near, far)
                self.assertLess(got["colour"], 0.05, got)
                self.assertLess(got["area"], 0.05, got)
                self.assertGreater(got["overlap"], 0.85, got)

    def test_the_pigeon_keeps_its_feet_on_the_ground(self):
        model = Skinned(ROOT / "site" / self.assets[RIGGED]["glb"])
        for clip in self.assets[RIGGED]["clips"]:
            self.assertGreaterEqual(lowest_of_all(model, clip, step=3), -SINK, clip)
        for clip in ("Idle", "Peck"):
            states = toe_states(model, clip)
            for foot in states[0]:
                run, = stays(states, foot)
                self.assertEqual(len(run), len(states) - 1, f"{clip}: {foot} leaves the floor")
                for way in (0, 1):
                    self.assertLessEqual(max(abs(gone) for gone in itertools.accumulate(step[way] for step in run)), HEN_STRAY)

    def test_the_pigeon_walks_at_its_speed_and_pecks_the_ground(self):
        """A planted toe goes back as fast as gaits.json says, and the beak comes down to the ground."""
        model = Skinned(ROOT / "site" / self.assets[RIGGED]["glb"])
        gait = self.assets[RIGGED]["gaits"]["Walk"]
        states = toe_states(model, "Walk")
        step = gait["speed"] * gait["seconds"] / len(states)
        for foot in ("Foot_L", "Foot_R"):
            low = [k for k in range(len(states)) if all(min(p[1] for p in states[i % len(states)][foot]) < 0.002 for i in (k, k + 1))]
            self.assertGreaterEqual(len(low), len(states) // 3)
            for k in low:
                here, there = states[k][foot], states[(k + 1) % len(states)][foot]
                self.assertAlmostEqual(here[0][2] - there[0][2], step, delta=0.002)
        head = [i for i, bone in enumerate(model.lead) if bone == "Head"]
        skin = Skinning(model.points, model.held, head)
        low = min(p[1] for key in range(model.model.keys("Peck")) for p in head_at(model, skin, key, head))
        self.assertTrue(-0.001 <= low <= 0.006, low)


if __name__ == "__main__":
    unittest.main()
