"""The break room (art/scripts/break_room.py, docs/assets/briefs/break-room.md): everything stands on its foot, holds together and does not flicker, and the
foosball table's rods can spin and slide without a player meeting the field, a wall or the next rod's players (standard library only)."""
import json
import math
import unittest

from tests.glbflicker import flicker
from tests.test_carried import extent, pieces
from tests.test_flush_marks import MODELS, triangles
from tools.catalog_break_room import ASSETS_BREAK_ROOM

TABLE = "GH_Foosball_01"
LIMITS = {TABLE: 6500}                                              # triangles; 800 for everything else
SLIDE = 0.05                                                        # metres: how far the brief lets a game slide a rod
FIELD, INNER, END = 0.705, 0.340, 0.630                             # the field's height, and half of it each way
RADIUS = 0.0172                                                     # the ball's


class BreakRoom(unittest.TestCase):
    def test_each_stands_on_its_foot_within_the_budget(self):
        for name in ASSETS_BREAK_ROOM:
            with self.subTest(name):
                tris = triangles(MODELS / f"{name}.glb")
                self.assertLessEqual(len(tris), LIMITS.get(name, 800))
                self.assertAlmostEqual(extent([p for _swatch, tri in tris for p in tri])[1][0], 0.0, delta=0.0005)

    def test_nothing_floats(self):
        for name in ASSETS_BREAK_ROOM:
            with self.subTest(name):
                self.assertEqual(pieces(name), 1)

    def test_nothing_flickers(self):
        for name in ASSETS_BREAK_ROOM:
            with self.subTest(name):
                self.assertEqual(flicker(triangles(MODELS / f"{name}.glb")), [])


class Foosball(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = json.loads((MODELS / f"{TABLE}.interactions.json").read_text(encoding="utf-8"))["parts"]
        cls.rods = {role: part["pivot"][0] for role, part in cls.parts.items() if role.startswith("Rod")}
        every = set(triangles(MODELS / f"{TABLE}.glb"))
        # A rod's players are what it has more than 2 cm off its own middle: the grip and the end cap are thinner than that.
        cls.players = {x: [p for _swatch, tri in every - set(triangles(MODELS / f"{TABLE}.glb", {role})) for p in tri if math.hypot(p[0] - x, p[1] - 0.79) > 0.02]
                       for role, x in cls.rods.items()}

    def test_eight_rods_spin(self):
        self.assertEqual(len(self.rods), 8)
        self.assertEqual({self.parts[r]["kind"] for r in self.rods}, {"spin"})

    def test_players_spin_clear_of_the_field_the_ends_and_each_other(self):
        reach = {x: max(math.hypot(p[0] - x, p[1] - 0.79) for p in points) for x, points in self.players.items()}
        xs = sorted(reach)
        for x in xs:
            with self.subTest(x=x):
                self.assertLess(reach[x], 0.79 - FIELD - 0.005)             # over the field
                self.assertGreater(reach[x], 0.79 - FIELD - 2 * RADIUS)     # and low enough to kick the ball
                self.assertLess(abs(x) + reach[x], END)
        for a, b in zip(xs, xs[1:]):
            self.assertLess(reach[a] + reach[b], b - a)

    def test_rods_can_slide(self):
        for x, points in self.players.items():
            with self.subTest(x=x):
                self.assertLess(max(abs(p[2]) for p in points) + SLIDE, INNER - 0.004)


if __name__ == "__main__":
    unittest.main()
