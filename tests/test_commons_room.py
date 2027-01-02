"""The gym and the game room of an office (art/scripts/commons_room.py, docs/assets/briefs/commons-room.md): nothing that floats or flickers,
a crank that turns clear of everything, a belt that can run on forever, and tables of the real size with every ball where it can lie."""
import json
import re
import sys
import unittest

from tests import touching
from tests.glbflicker import flicker
from tests.test_flush_marks import triangles as painted
from tests.test_furniture_hinges import ROOT, triangles

sys.path.insert(0, str(ROOT / "tools"))
import catalog_commons  # noqa: E402

MODELS = ROOT / "site" / "models"
# id: the side that carries it, how many triangles at most
ALL = {"GS_DeskBike_01": (touching.FLOOR, 1900), "GS_DeskTreadmill_01": (touching.FLOOR, 1400), "GS_DumbbellRack_01": (touching.FLOOR, 2800),
       "GS_WeightBench_01": (touching.FLOOR, 2200), "GS_Kettlebells_01": (touching.FLOOR, 900), "GH_PingPong_01": (touching.FLOOR, 3600),
       "GH_PoolTable_01": (touching.FLOOR, 5800), "GH_CueRack_01": (touching.WALL, 1300),
       "GH_ChessTable_01": (touching.FLOOR, 4600), "GH_PhotoBooth_01": (touching.FLOOR, 2400)}
WOOD = 1                                          # wood_dark in the palette
BALLS = {f"Ball{n}" for n in range(16)}


def span(tris, axis):
    values = [p[axis] for tri in tris for p in tri]
    return min(values), max(values)


def covers(tri, x, z):
    """Whether the triangle, seen from above, lies over the point."""
    sides = [(b[0] - a[0]) * (z - a[2]) - (b[2] - a[2]) * (x - a[0]) for a, b in zip(tri, tri[1:] + tri[:1])]
    return min(sides) >= 0 or max(sides) <= 0


def volume(tris):
    """What a closed piece holds; less than nothing when its faces look inwards."""
    return sum(a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0]) for a, b, c in tris) / 6


class CommonsRoom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"]}
        cls.models = {aid: triangles(MODELS / f"{aid}.glb", set(cls.assets[aid]["parts"])) for aid in ALL}

    def parts(self, aid):
        return self.assets[aid]["parts"]

    def test_every_model_is_here_and_light(self):
        self.assertEqual(set(catalog_commons.ASSETS_COMMONS), set(ALL))
        for aid, (_, most) in ALL.items():
            self.assertLessEqual(self.assets[aid]["triangles"], most, aid)

    def test_nothing_floats(self):
        for aid, (carrier, _) in ALL.items():
            with self.subTest(aid):
                laid = [(role, [tuple((x, -z, y) for x, y, z in tri) for tri in tris]) for role, tris in self.models[aid].items()]
                pieces = [piece for role, tris in laid for piece in touching.split(role, tris)]
                self.assertEqual([pieces[i].box for i in touching.loose(pieces, carrier)], [])

    def test_nothing_is_inside_out(self):
        """An engine that hides the back of a face would show the inside of such a piece, or nothing. Sees only pieces that share no corner with another."""
        for aid in ALL:
            for role, tris in self.models[aid].items():
                for piece in touching.split(role, tris):
                    with self.subTest(aid, role=role, box=piece.box):
                        self.assertGreater(volume([[[v - o for v, o in zip(p, piece.faces[0].tri[0])] for p in f.tri] for f in piece.faces]), -1e-8)

    def test_a_model_is_one_thing(self):
        """Everything that is fixed holds together by itself, not only through the floor."""
        for aid in set(ALL) - {"GS_Kettlebells_01"}:
            with self.subTest(aid):
                pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for tri in self.models[aid][""]])
                joined, rest = [0], set(range(1, len(pieces)))
                for here in joined:                                     # grows as it is walked
                    near = {i for i in rest if touching.meet(pieces[i].box, pieces[here].box) and touching.touching(pieces[i], pieces[here])}
                    joined += sorted(near)
                    rest -= near
                self.assertEqual([pieces[i].box for i in rest], [])

    def test_the_pockets_hang_clear_of_the_wood(self):
        """No leg and no wall of the body stands in one of the six cups, which hang from 0.665 to the cloth."""
        pockets = ((1.134, 0.575), (0.0, 0.593))
        wood = painted(MODELS / "GH_PoolTable_01.glb")
        long = [(a, b) for swatch, tri in wood if swatch == WOOD for a, b in zip(tri, tri[1:] + tri[:1]) if min(a[1], b[1]) < 0.70]
        self.assertTrue(long)
        for a, b in long:
            for k in range(21):
                x, y, z = (p + (q - p) * k / 20 for p, q in zip(a, b))
                if 0.67 < y < 0.735:
                    for px, pz in pockets:
                        self.assertGreater(((abs(x) - px) ** 2 + (abs(z) - pz) ** 2) ** 0.5, 0.0605)

    def test_no_ball_has_the_colour_of_the_cloth(self):
        cloths = {"tractor_green"} | {p["set"]["Cloth"] for p in catalog_commons.PAINTS_COMMONS["GH_PoolTable_01"]["presets"].values()}
        source = (ROOT / "art" / "scripts" / "commons_room.py").read_text(encoding="utf-8")
        balls = set(re.findall(r'"(\w+)"', re.search(r"^BALLS = \((.*)\)$", source, re.M).group(1)))
        self.assertGreater(len(balls), 5)
        self.assertEqual(cloths & balls, set())

    def test_nothing_flickers(self):
        for aid in ALL:
            with self.subTest(aid):
                self.assertEqual(flicker(painted(MODELS / f"{aid}.glb")), [])

    def test_the_crank_turns_clear_of_the_floor_and_the_frame(self):
        model, parts = self.models["GS_DeskBike_01"], self.parts("GS_DeskBike_01")
        self.assertEqual({parts[r]["kind"] for r in ("Crank", "PedalL", "PedalR", "Flywheel")}, {"spin"})
        self.assertEqual([parts[r]["axis"] for r in ("Crank", "Flywheel", "PedalL", "PedalR")], [[-1, 0, 0]] * 2 + [[1, 0, 0]] * 2)
        arm = abs(parts["PedalR"]["pivot"][2] - parts["Crank"]["pivot"][2])
        self.assertAlmostEqual(arm, 0.165, delta=0.001)
        self.assertGreater(parts["Crank"]["pivot"][1] - arm, 0.13)
        beam = max(abs(x) for tri in model[""] for x, y, z in tri if y < 0.5 and abs(z - parts["Crank"]["pivot"][2]) < 0.2)
        for role in ("PedalL", "PedalR"):
            self.assertGreater(min(abs(x) for tri in model[role] for x, _, _ in tri), beam + 0.02)

    def test_the_marks_of_the_belt_stay_on_it_all_the_way(self):
        belt, travel = self.models["GS_DeskTreadmill_01"]["Belt"], self.parts("GS_DeskTreadmill_01")["Belt"]["limit"]
        self.assertGreater(self.parts("GS_DeskTreadmill_01")["Belt"]["axis"][2] * travel, 0)          # towards the walker
        travel = abs(travel)
        rows = sorted({round(sum(p[2] for p in tri) / 3, 2) for tri in belt})
        marks = [rows[0]] + [b for a, b in zip(rows, rows[1:]) if b - a > 0.05]
        for a, b in zip(marks, marks[1:]):
            self.assertAlmostEqual(b - a, travel, delta=0.011)
        front, back = span(belt, 2)
        self.assertLess(front, -0.57)                          # the one in front waits under the cover, which ends at z -0.50
        self.assertGreater(front, -0.80)
        self.assertAlmostEqual(back + travel, 0.81, delta=0.01)          # and the last one goes round the roller

    def test_the_tables_have_the_real_size(self):
        size = self.assets["GH_PingPong_01"]["size"]
        self.assertAlmostEqual(max(size), 2.74, delta=0.002)
        ball = span(self.models["GH_PingPong_01"]["Ball"], 1)
        self.assertAlmostEqual(ball[0], 0.76, delta=0.002)
        self.assertEqual(set(self.parts("GH_PoolTable_01")), BALLS | {"Cue"})
        spots = [self.parts("GH_PoolTable_01")[b]["pivot"] for b in BALLS]
        for i, a in enumerate(spots):
            self.assertTrue(abs(a[0]) < 1.118 and abs(a[2]) < 0.559)
            for b in spots[i + 1:]:
                self.assertGreater(((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5, 0.0571)

    def test_the_chess_men_stand_on_their_squares(self):
        """White at the front, everybody in the right order, and nobody wider than a square."""
        men = self.parts("GH_ChessTable_01")
        self.assertEqual(len(men), 32)
        cell = {role: (round(m["pivot"][0] / 0.055 + 3.5, 3), round(3.5 - m["pivot"][2] / 0.055, 3)) for role, m in men.items()}
        self.assertEqual(len(set(cell.values())), 32)
        order = ("Rook1", "Knight1", "Bishop1", "Queen", "King", "Bishop2", "Knight2", "Rook2")
        for side, home, pawns in (("White", 0, 1), ("Black", 7, 6)):
            self.assertEqual([cell[side + r] for r in order], [(f, home) for f in range(8)])
            self.assertEqual([cell[f"{side}Pawn{n}"] for n in range(1, 9)], [(f, pawns) for f in range(8)])
        for role in men:
            for axis in (0, 2):
                a, b = span(self.models["GH_ChessTable_01"][role], axis)
                self.assertLess(b - a, 0.045, role)
        tall = {role: span(self.models["GH_ChessTable_01"][role], 1)[1] for role in men}
        self.assertEqual(sorted(("King", "Queen", "Bishop1", "Knight1", "Rook1", "Pawn1"), key=lambda r: -tall["White" + r]),
                         ["King", "Queen", "Bishop1", "Knight1", "Rook1", "Pawn1"])

    def test_a_light_square_is_at_everybodys_right_hand(self):
        """So each queen, who stands on the fourth file from the left of White, is on her own colour."""
        fixed = set(self.parts("GH_ChessTable_01"))
        top = [(swatch, tri) for swatch, tri in painted(MODELS / "GH_ChessTable_01.glb", fixed) if all(abs(p[1] - 0.75) < 1e-3 for p in tri)]
        for f in range(8):
            for r in range(8):
                x, z = (f - 3.5) * 0.055 + 0.003, (3.5 - r) * 0.055 + 0.002
                self.assertEqual({swatch == WOOD for swatch, tri in top if covers(tri, x, z)}, {(f + r) % 2 == 0}, (f, r))

    def test_the_curtains_close_the_doorway(self):
        """Slid as far as they go, they reach from behind the front panel to the post, each over the edge of the next; at rest they leave most of it open."""
        model, parts = self.models["GH_PhotoBooth_01"], self.parts("GH_PhotoBooth_01")
        self.assertEqual(set(parts), {"Curtain1", "Curtain2"})
        low, high = span(model["Curtain1"], 1)
        fixed = [p.box for p in touching.split("", model[""]) if abs(p.box[0][1] - low) < 1e-3 and abs(p.box[1][1] - high) < 1e-3]
        self.assertEqual(len(fixed), 1)                          # the third, which stays
        stays = (fixed[0][0][0], fixed[0][1][0])
        slid = sorted(tuple(v + parts[c]["limit"] * parts[c]["axis"][0] for v in span(model[c], 0)) for c in parts)
        self.assertLess(slid[0][0], -0.28 - 0.09)                # as far behind the panel as it hangs away from it, so that nobody looks past it
        self.assertGreater(stays[0], 0.45)
        self.assertGreater(stays[1], 0.93)
        for (_, end), (start, _) in zip(slid, slid[1:] + [stays]):
            self.assertGreater(end, start + 0.02)


if __name__ == "__main__":
    unittest.main()
