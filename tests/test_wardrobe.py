"""The wardrobe bodies: every garment in every body, one body's list as good as another's, swatches no two slots share, and sizes a game can carry."""

import collections
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import catalog_wardrobe  # noqa: E402
import check_site  # noqa: E402
import glbrig  # noqa: E402
from test_people_thumbs import joined  # noqa: E402

LIST = json.loads((ROOT / "site" / "wardrobe.json").read_text(encoding="utf-8"))
GARMENTS = LIST["garments"]
SLOTS = [row["slot"] for row in LIST["slots"]]
ENTRIES = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["type"] == catalog_wardrobe.TYPE}
FILE_LIMIT, WORN_LIMIT = 4_500_000, 4700           # bytes of a body with its closet, triangles of one dressed person
GRID = 16
HAND = {"lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky"}
HEM, SIDEWAYS = .45, .004                          # below every skirt, and how far the seat may move a bare leg sideways there, metres


def read(body):
    raw = (ROOT / "site" / "models" / f"{body}.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + length]), raw[28 + length:], len(raw)


def shown(wears):
    """The meshes to show for an outfit, {slot: mesh}: under a jacket with sleeves a top is shown by its second mesh."""
    garment = {g["mesh"]: g for g in GARMENTS}
    sleeved = garment.get(wears.get("Outer"), {}).get("sleeves")
    return [garment[mesh].get("under", mesh) if sleeved else mesh for mesh in wears.values()]


class Wardrobe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.glbs = {body["id"]: read(body["id"]) for body in LIST["bodies"]}

    def meshes(self, body):
        doc = self.glbs[body][0]
        return {node["name"]: doc["meshes"][node["mesh"]] for node in doc["nodes"] if "mesh" in node}

    def test_the_list_names_the_bodies_of_the_catalog(self):
        self.assertEqual([body["id"] for body in LIST["bodies"]], list(catalog_wardrobe.BODIES.values()))
        self.assertEqual(set(ENTRIES), set(catalog_wardrobe.BODIES.values()))

    def test_every_body_has_every_garment_and_nothing_else(self):
        listed = {LIST["body"]["mesh"], *(g["mesh"] for g in GARMENTS), *(g["under"] for g in GARMENTS if "under" in g)}
        for body in self.glbs:
            self.assertEqual(set(self.meshes(body)), listed, body)

    def test_every_mesh_has_the_seated_shape(self):
        for body in self.glbs:
            for name, mesh in self.meshes(body).items():
                self.assertEqual(mesh.get("extras", {}).get("targetNames"), ["Seated"], f"{body}: {name}")

    def test_the_clips_are_the_three_a_desk_needs(self):
        for body, (doc, _binary, _size) in self.glbs.items():
            self.assertEqual({clip["name"] for clip in doc["animations"]}, {"Idle", "Walk", "Sit"}, body)

    def test_a_file_stays_small(self):
        for body, (_doc, _binary, size) in self.glbs.items():
            self.assertLessEqual(size, FILE_LIMIT, body)

    def test_a_dressed_person_stays_light(self):
        for body, (doc, _binary, _size) in self.glbs.items():
            count = {name: check_site.mesh_triangles(doc, mesh) for name, mesh in self.meshes(body).items()}
            for outfit in LIST["outfits"]:
                self.assertLessEqual(count["Body"] + sum(count[mesh] for mesh in shown(outfit["wears"])), WORN_LIMIT, f"{body}: {outfit['label']}")

    def test_the_weights_of_every_point_add_up(self):
        for body, (doc, binary, _size) in self.glbs.items():
            for name, mesh in self.meshes(body).items():
                rows = glbrig.accessor(doc, binary, mesh["primitives"][0]["attributes"]["WEIGHTS_0"])
                self.assertTrue(all(abs(sum(row) - 1.0) < 1e-6 for row in rows), f"{body}: {name}")

    def body_mesh(self, body):
        """The body's own mesh: (points, the bone each follows most, the swatch of each, the triangles)."""
        doc, binary, _size = self.glbs[body]
        names = [doc["nodes"][node]["name"] for node in doc["skins"][0]["joints"]]
        primitive = self.meshes(body)[LIST["body"]["mesh"]]["primitives"][0]
        at, joints, weights, uvs = (glbrig.accessor(doc, binary, primitive["attributes"][name]) for name in ("POSITION", "JOINTS_0", "WEIGHTS_0", "TEXCOORD_0"))
        leads = [names[max(zip(ws, js))[1]] for js, ws in zip(joints, weights)]
        index = [i[0] for i in glbrig.accessor(doc, binary, primitive["indices"])]
        return at, leads, [int(v * GRID) * GRID + int(u * GRID) for u, v in uvs], [index[k:k + 3] for k in range(0, len(index), 3)]

    def test_every_finger_has_a_nail(self):
        nail = next(row["swatch"] for row in LIST["body"]["colors"] if row["part"] == "Nails")
        ends = {f"{digit}_03_{side}" for digit in ("thumb", "index", "middle", "ring", "pinky") for side in "lr"}
        for body in self.glbs:
            _at, leads, swatches, faces = self.body_mesh(body)
            nails = [{leads[i] for i in face} for face in faces if swatches[face[0]] == nail]
            self.assertEqual(sorted(bone for bones in nails for bone in bones), sorted([*ends, *ends]), body)          # two triangles each

    def test_a_hand_is_one_closed_skin(self):
        for body in self.glbs:
            self.assertEqual(joined(ROOT / "site" / "models" / f"{body}.glb"), {"l", "r"}, body)
            at, leads, _swatches, faces = self.body_mesh(body)
            spot = [tuple(round(c, 5) for c in point) for point in at]
            faces = [[spot[i] for i in face] for face in faces if all(leads[i].split("_")[0] in HAND for i in face)]
            skin = {spot[i] for i, lead in enumerate(leads) if lead.startswith("middle_03")}
            grown = 0
            while len(skin) > grown:                        # all that hangs together with a fingertip, and not the arm it is stuck in
                grown = len(skin)
                skin.update(point for face in faces if skin.intersection(face) for point in face)
            edges = collections.Counter(frozenset(edge) for face in faces if skin.issuperset(face) for edge in zip(face, face[1:] + face[:1]))
            self.assertTrue(edges, body)
            self.assertEqual({count for count in edges.values()}, {2}, body)

    def test_a_beard_moves_with_the_head_only(self):
        beards = [g["mesh"] for g in GARMENTS if g["slot"] == "Beard"]
        self.assertTrue(beards)
        for body, (doc, binary, _size) in self.glbs.items():
            head = next(k for k, node in enumerate(doc["skins"][0]["joints"]) if doc["nodes"][node]["name"] == "Head")
            for name in beards:
                attributes = self.meshes(body)[name]["primitives"][0]["attributes"]
                joints, weights = (glbrig.accessor(doc, binary, attributes[key]) for key in ("JOINTS_0", "WEIGHTS_0"))
                held = {j for row, share in zip(joints, weights) for j, w in zip(row, share) if w > 0}
                self.assertEqual(held, {head}, f"{body}: {name}")

    def test_no_two_slots_share_a_swatch(self):
        owner = {row["swatch"]: "Body" for row in LIST["body"]["colors"]}
        for garment in GARMENTS:
            for row in garment["colors"]:
                slot = "Body" if garment["slot"] in ("Hair", "Beard") and row["part"] == "Hair" else garment["slot"]          # (one swatch paints them all)
                self.assertEqual(owner.setdefault(row["swatch"], slot), slot, f"{garment['label']}: {row['part']}")

    def test_a_garment_is_drawn_in_its_listed_colors(self):
        skin = next(row["swatch"] for row in LIST["body"]["colors"] if row["part"] == "Skin")
        for body, (doc, binary, _size) in self.glbs.items():
            meshes = self.meshes(body)
            for garment in GARMENTS:
                coordinates = glbrig.accessor(doc, binary, meshes[garment["mesh"]]["primitives"][0]["attributes"]["TEXCOORD_0"])
                drawn = {int(u * GRID) + GRID * int(v * GRID) for u, v in coordinates}
                self.assertEqual(drawn - {skin}, {row["swatch"] for row in garment["colors"]} - {skin}, f"{body}: {garment['mesh']}")

    def test_sitting_down_leaves_the_bare_legs_their_width(self):
        for body, (doc, binary, _size) in self.glbs.items():
            meshes = self.meshes(body)
            for garment in (g for g in GARMENTS if g["slot"] == "Bottom"):
                primitive = meshes[garment["mesh"]]["primitives"][0]
                at = glbrig.accessor(doc, binary, primitive["attributes"]["POSITION"])
                moved = glbrig.accessor(doc, binary, primitive["targets"][0]["POSITION"])
                most = max((abs(step[0]) for point, step in zip(at, moved) if point[1] < HEM), default=0.0)
                self.assertLess(most, SIDEWAYS, f"{body}: {garment['mesh']}")

    def test_outfits_dress_the_whole_person(self):
        slot_of = {g["mesh"]: g["slot"] for g in GARMENTS}
        empty = {g["mesh"]: g["without"] for g in GARMENTS if "without" in g}
        needed = {row["slot"] for row in LIST["slots"] if row["none"] is None}
        for outfit in LIST["outfits"]:
            wears = outfit["wears"]
            self.assertLessEqual(needed, set(wears), outfit["label"])
            self.assertLessEqual(set(wears), set(SLOTS), outfit["label"])
            self.assertTrue(all(slot_of[mesh] == slot for slot, mesh in wears.items()), outfit["label"])
            self.assertFalse({slot for mesh in wears.values() for slot in empty.get(mesh, ())} & set(wears), outfit["label"])
        labels = [outfit["label"] for outfit in LIST["outfits"]]
        self.assertLessEqual({body["starts"] for body in LIST["bodies"]}, set(labels))

    def test_the_site_shows_the_same_choices(self):
        for body in LIST["bodies"]:
            starts = next(outfit["wears"] for outfit in LIST["outfits"] if outfit["label"] == body["starts"])
            label = {row["slot"]: row["label"] for row in LIST["slots"]}
            groups = ENTRIES[body["id"]]["options"]
            self.assertEqual([(g["name"], g["none"]) for g in groups], [(row["label"], row["none"]) for row in LIST["slots"]])
            for slot, group in zip(SLOTS, groups):
                of_slot = [g for g in GARMENTS if g["slot"] == slot]
                self.assertEqual([(c["name"], c["node"], c.get("tucked"), c.get("covers", False), c.get("without", [])) for c in group["choices"]],
                                 [(g["label"], g["mesh"], g.get("under"), g.get("sleeves", False), [label[s] for s in g.get("without", [])]) for g in of_slot])
                self.assertEqual(group["default"], next((g["label"] for g in of_slot if g["mesh"] == starts.get(slot)), None))


if __name__ == "__main__":
    unittest.main()
