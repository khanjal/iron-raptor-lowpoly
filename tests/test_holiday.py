"""The holiday set: the string light pieces join, nothing on a tree floats, closed solids face outward, and lights have markers."""
import json
import unittest

from tests import touching
from tests.glbrig import cross, dot, sub
from tests.test_furniture_hinges import ROOT, triangles

MODELS = ROOT / "site" / "models"
IDS = [f"GD_{stem}_{n:02d}" for stem, count in (("Sleigh", 1), ("StringLights", 3), ("Wreath", 2), ("ChristmasTree", 2),
                                                 ("Snowman", 2), ("Present", 2)) for n in range(1, count + 1)]
# the Halloween, Easter and party models
NEW_IDS = [f"GD_{stem}_{n:02d}" for stem, count in (("Witch", 1), ("Pumpkin", 4), ("PumpkinHead", 1), ("PaperBat", 3), ("Cobweb", 1),
                                                    ("Egg", 6), ("EggBasket", 1), ("Bunting", 1), ("PaperHeart", 3), ("PartyHat", 3),
                                                    ("PaperCrown", 1)) for n in range(1, count + 1)] + ["FM_Scarecrow_02"]
CARVED = tuple(f"GD_Pumpkin_{n:02d}" for n in (1, 2, 3))
ON_THE_FLOOR = tuple(f"GD_Pumpkin_{n:02d}" for n in range(1, 5)) + tuple(f"GD_Egg_{n:02d}" for n in range(1, 7)) + (
    "GD_PumpkinHead_01", "FM_Scarecrow_02", "GD_EggBasket_01", "GD_PaperHeart_03")
ON_THE_WALL = ("GD_PaperBat_01", "GD_PaperBat_03", "GD_Cobweb_01")
HEAD_AT = (0.0, 0.0, 1.57)          # where the pumpkin head goes on the scarecrow (art/scripts/holiday_pumpkin.py)
TREES = ("GD_ChristmasTree_01", "GD_ChristmasTree_02")
# each string piece's couplers: (where its outer face is, which way it looks), in Blender space
JOINTS = {"GD_StringLights_01": (((-1.0, 0, 0), (-1, 0, 0)), ((1.0, 0, 0), (1, 0, 0))),
          "GD_StringLights_02": (((-0.5, 0, 0), (-1, 0, 0)), ((0, -0.5, 0), (0, -1, 0))),
          "GD_StringLights_03": (((0, 0, 0), (-1, 0, 0)),),
          "GD_Bunting_01": (((-1.0, 0, 0), (-1, 0, 0)), ((1.0, 0, 0), (1, 0, 0)))}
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
        for aid in IDS + NEW_IDS:
            for role, tris in model(aid, ["Bulbs", "Lights", "Lid", "Glow"]).items():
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


def hits(start, way, tris):
    """Whether a ray from `start` along `way` meets any of the triangles."""
    for a, b, c in tris:
        e1, e2 = sub(b, a), sub(c, a)
        across = cross(way, e2)
        det = dot(e1, across)
        if abs(det) < 1e-12:
            continue
        off = sub(start, a)
        u = dot(off, across) / det
        other = cross(off, e1)
        v = dot(way, other) / det
        if u >= 0 and v >= 0 and u + v <= 1 and dot(e2, other) / det > 1e-6:
            return True
    return False


def unjoined(pieces):
    """The indices of the pieces that no chain of touching pieces joins to the first."""
    joined, rest = [0], set(range(1, len(pieces)))
    for here in joined:                                                     # grows as it is walked
        for other in sorted(rest):
            if touching.meet(pieces[here].box, pieces[other].box) and touching.touching(pieces[here], pieces[other]):
                rest.remove(other)
                joined.append(other)
    return sorted(rest)


def every(aid):
    return [t for tris in model(aid, ["Lid", "Glow"]).values() for t in tris]


class Halloween(unittest.TestCase):
    def test_the_new_models_stay_in_their_budget(self):
        for aid in NEW_IDS:
            self.assertTrue(200 <= len(every(aid)) <= 2000, f"{aid}: {len(every(aid))} triangles")

    def test_the_witch_is_light_enough_for_the_distance(self):
        self.assertLess(len(every("GD_Witch_01")), 800)

    def test_a_carved_pumpkin_lets_its_candle_out(self):
        eye = {"GD_Pumpkin_01": (-0.052, -0.13, 0.155), "GD_Pumpkin_02": (-0.06, -0.13, 0.162),
               "GD_Pumpkin_03": (-0.052, -0.13, 0.158)}
        for aid in CARVED:
            light = markers(aid)["Light_Candle"]["position"]
            way = sub(eye[aid], light)
            clear = tuple(c + 0.3 * w for c, w in zip(light, way))                  # past the flame the light sits in
            self.assertFalse(hits(clear, way, every(aid)), f"{aid}: the left eye is not cut through")
            self.assertTrue(hits(light, (0, 1, 0), every(aid)), f"{aid}: no wall behind the candle")
            self.assertTrue(model(aid, ["Lid"])["Lid"], f"{aid}: no lid of its own")

    def test_nothing_floats(self):
        """Every piece leads to what carries the model: the floor, the wall behind it, or (for what hangs or is worn) one another."""
        for aid in NEW_IDS:
            pieces = [piece for role, tris in model(aid, ["Lid", "Glow"]).items() for piece in touching.split(role, tris)]
            mount = touching.FLOOR if aid in ON_THE_FLOOR else touching.WALL if aid in ON_THE_WALL else None
            loose = touching.loose(pieces, mount) if mount else unjoined(pieces)
            self.assertEqual([(pieces[i].group, pieces[i].box[0]) for i in loose], [], f"{aid}: pieces touching nothing")

    def test_the_witch_holds_together_without_her_broom_stick(self):
        """A hand, boot or buckle that only meets the broom is not on her: without the stick there are two clusters, she and the bristles."""
        pieces = touching.split("", every("GD_Witch_01"))
        stick = max(pieces, key=lambda p: p.box[1][1] - p.box[0][1])
        rest = [p for p in pieces if p is not stick]
        clusters = 0
        while rest:
            loose = unjoined(rest)
            rest, clusters = [rest[i] for i in loose], clusters + 1
        self.assertEqual(clusters, 2)

    def test_the_glow_stays_inside_the_pumpkin(self):
        for aid in CARVED:
            lowest = min(p[2] for tri in model(aid, ["Glow"])["Glow"] for p in tri)
            self.assertGreater(lowest, 0.015, f"{aid}: the lit inside comes through the base")

    def test_no_straw_comes_through_the_basket(self):
        straws = [p for p in touching.split("", every("GD_EggBasket_01")) if len(p.faces) == 8]
        self.assertGreater(len(straws), 10)
        for straw in straws:
            for face in straw.faces:
                for x, y, z in face.tri:
                    self.assertTrue(z > 0.087 or (x * x + y * y) ** 0.5 < 0.094, f"a straw at {(x, y, z)}")

    def test_the_candle_lights_its_own_part(self):
        for aid in CARVED:
            light = markers(aid)["Light_Candle"]
            self.assertEqual((light["part"], light["shine"]), ("Glow", 1.0), f"{aid}: the viewer would bleach the glow")
            self.assertTrue(model(aid, ["Glow"])["Glow"], f"{aid}: no lit part")

    def test_the_pumpkin_head_covers_the_scarecrows_head(self):
        head = every("GD_PumpkinHead_01")
        corners = {p for tri in every("FM_Scarecrow_01") for p in tri if 1.6 < p[2] < 1.82 and p[0] ** 2 + p[1] ** 2 < 0.16 ** 2}
        self.assertTrue(corners)
        for corner in corners:
            start = sub(corner, HEAD_AT)
            out = (start[0], start[1], 0.0) if abs(start[0]) + abs(start[1]) > 1e-6 else (0.0, 1.0, 0.0)
            self.assertTrue(hits(start, out, head), f"the sack head pokes out at {corner}")


if __name__ == "__main__":
    unittest.main()
