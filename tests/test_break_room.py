"""The break room (art/scripts/break_room.py, docs/assets/briefs/break-room.md): everything stands on its foot, holds together and does not flicker, and the
foosball table's rods can spin and slide without a player meeting the field, a wall or the next rod's players (standard library only)."""
import json
import math
import unittest

from tests.glbflicker import flicker
from tests.test_arcade_paths import Solid, load, samples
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
        cls.own = {role: [p for _swatch, tri in every - set(triangles(MODELS / f"{TABLE}.glb", {role})) for p in tri] for role in cls.rods}
        cls.players = {x: [p for p in cls.own[role] if math.hypot(p[0] - x, p[1] - 0.79) > 0.02] for role, x in cls.rods.items()}

    def test_eight_rods_spin(self):
        self.assertEqual(len(self.rods), 8)
        self.assertEqual({self.parts[r]["kind"] for r in self.rods}, {"spin"})

    def test_players_spin_clear_of_the_field_the_ends_and_each_other(self):
        reach = {x: max(math.hypot(p[0] - x, p[1] - 0.79) for p in points) for x, points in self.players.items()}
        xs = sorted(reach)
        for x in xs:
            with self.subTest(x=x):
                self.assertLess(reach[x], 0.79 - FIELD - 0.005)             # over the field
                self.assertGreater(reach[x], 0.79 - FIELD - RADIUS)         # and low enough to kick the ball
                self.assertLess(abs(x) + reach[x], END)
        for a, b in zip(xs, xs[1:]):
            self.assertLess(reach[a] + reach[b], b - a)

    def test_rods_can_slide(self):
        for x, points in self.players.items():
            with self.subTest(x=x):
                self.assertLess(max(abs(p[2]) for p in points) + SLIDE, INNER - 0.004)

    def test_a_slid_rod_stays_in_both_bearings(self):
        """Nothing thicker than the rod comes to the outside of a wall, so the rod still goes through its bearings."""
        for role, x in self.rods.items():
            outside = [abs(p[2]) for p in self.own[role] if abs(p[2]) > INNER and math.hypot(p[0] - x, p[1] - 0.79) > 0.009]
            with self.subTest(role):
                self.assertGreater(min(outside) - SLIDE, INNER + 0.036 + 0.007)

    def test_a_scored_ball_drops_into_the_pocket_and_comes_out_at_the_back(self):
        solid = Solid(load(TABLE, without=tuple(self.rods)), RADIUS + 0.002)
        for end in (-1, 1):
            for y in (-0.08, 0.0, 0.08):
                path = [(end * x, y, z) for x, z in ((0.55, 0.7225), (0.692, 0.7225), (0.692, 0.6575), (0.78, 0.6575))]
                with self.subTest(end=end, y=y):
                    self.assertEqual([p for p in samples(path) if solid.touching(p, RADIUS)], [])


if __name__ == "__main__":
    unittest.main()
