"""The five variations of the Shadow entity: the first Shadow's skeleton and clips, nothing under the floor, no leg through the cloth, light to be seen from
in front and from behind, and an outline of their own."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402
from test_people_cloth import garment  # noqa: E402
from test_people_skirts import leg_edges, piercings  # noqa: E402

FIRST, GREY = "GP_Shadow_01", "GP_Grey_01"
ROBED = ("GP_Shadow_02", "GP_Shadow_03", "GP_Shadow_04")
FIVE = (*ROBED, "GP_Shadow_05", "GP_Shadow_06")
SINK = -.002            # how far a sole may press into the floor
LEVELS = 40             # heights at which an outline is measured
APART = .07             # how far two outlines differ where they differ most, as a part of the height: people who only wear other clothes reach .065
ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]}


def model_of(person):
    return Skinned(ROOT / "site" / "models" / f"{person}.glb")


def lowest(model, clip):
    """The lowest place of the whole model over a clip, at every second key."""
    moving = Skinning(model.points, model.held, range(len(model.points)))
    return min(moving.lowest(model.pose(clip, key)) for key in range(0, model.model.keys(clip), 2))


def reach(points, faces, axis):
    """The outline as [(least, most) along the axis] at LEVELS heights from the floor to the top, both as parts of the height."""
    top = max(p[1] for p in points)
    spans = [[0.0, 0.0] for _ in range(LEVELS)]
    for face in faces:
        for a, b in zip(face, (face[1], face[2], face[0])):
            (low, start), (high, end) = sorted((points[i][1], points[i][axis]) for i in (a, b))
            for level in range(max(0, int(low / top * LEVELS)), min(LEVELS, int(high / top * LEVELS) + 1)):
                height = (level + .5) / LEVELS * top
                if low <= height < high:
                    at = (start + (end - start) * (height - low) / (high - low)) / top
                    spans[level] = [min(spans[level][0], at), max(spans[level][1], at)]
    return spans


def outline(person):
    """The outline from the front and from the side, standing."""
    model = model_of(person)
    points = model.skinned(model.pose("Idle", 0))
    return [value for axis in (0, 2) for span in reach(points, model.faces, axis) for value in span]


def lit_ways(model):
    """Which ways the model's lit faces look: +1 to the front, -1 to the back."""
    ways = set()
    for face, swatch in zip(model.faces, model.swatches):
        if swatch.startswith("glow_"):
            a, b, c = (model.points[i] for i in face)
            across = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
            if abs(across[2]) > .3 * sum(v * v for v in across) ** .5:
                ways.add(1 if across[2] > 0 else -1)
    return ways


def apart(one, other):
    """The mean difference of two outlines over the tenth of their places where they differ most: a hat or a hump is a small part of the height."""
    gaps = sorted((abs(a - b) for a, b in zip(one, other)), reverse=True)
    most = gaps[:len(gaps) // 10]
    return sum(most) / len(most)


class ShadowVariations(unittest.TestCase):
    def test_they_share_the_first_shadows_bones_and_clips(self):
        first = model_of(FIRST).model
        for person in FIVE:
            with self.subTest(person):
                rig = model_of(person).model
                self.assertEqual(rig.names, first.names)
                self.assertEqual({clip: rig.keys(clip) for clip in rig.clips}, {clip: first.keys(clip) for clip in first.clips})

    def test_nothing_goes_through_the_floor(self):
        for person in FIVE:
            model = model_of(person)
            for clip in model.model.clips:
                with self.subTest(person, clip=clip):
                    self.assertGreaterEqual(lowest(model, clip), SINK)

    def test_no_leg_goes_through_the_cloth(self):
        for person in ROBED:
            with self.subTest(person):
                model = model_of(person)
                cloth, legs = garment(model, "shadow")
                self.assertGreater(len(cloth), 100)
                self.assertEqual(piercings(model, cloth, leg_edges(model, cloth, legs)), {})

    def test_each_has_its_own_outline(self):
        shapes = {person: outline(person) for person in (FIRST, GREY, *FIVE)}
        for person in FIVE:
            for other in set(shapes) - {person}:
                with self.subTest(person, other=other):
                    self.assertGreater(apart(shapes[person], shapes[other]), APART)

    def test_other_clothes_alone_are_not_another_outline(self):
        self.assertLess(apart(outline("GP_Farmer_01"), outline("GP_Deputy_01")), APART)

    def test_each_shows_light_from_in_front_and_from_behind(self):
        for person in FIVE:
            with self.subTest(person):
                self.assertEqual(lit_ways(model_of(person)), {1, -1})

    def test_they_keep_to_their_triangles_and_paints(self):
        for person in FIVE:
            with self.subTest(person):
                self.assertTrue(2000 <= ASSETS[person]["triangles"] <= 2500, ASSETS[person]["triangles"])
                self.assertEqual([p["name"] for p in ASSETS[person]["paints"]], ["Midnight", "Ash", "Ember", "Dusk", "Mire", "Unlit"])


if __name__ == "__main__":
    unittest.main()
