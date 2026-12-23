"""The alien ship's trophies, trophy cases and helm consoles, read from their GLBs and interactions.json. Standard library only."""
import json
import math
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import paints  # noqa: E402
from tests.test_flush_marks import triangles  # noqa: E402

MODELS = ROOT / "site" / "models"
CASES = sorted(p.stem for p in MODELS.glob("SF_TrophyCa*.glb"))
HELMS = sorted(p.stem for p in MODELS.glob("SF_Helm*.glb"))
STANDS = sorted(p.stem for p in MODELS.glob("SF_TrophyStand*.glb"))
TROPHIES = sorted(p.stem for p in MODELS.glob("SF_Trophy*.glb") if p.stem not in CASES + STANDS)
TALL = "SF_TrophyStop_01"                  # stands on its own clod of earth on a tall stand, not in a niche
SLIM = ("SF_TrophyCow_01", "SF_TrophyCorn_01", "SF_TrophyHat_01", "SF_TrophyHat_02")          # the first four keep their narrower limit
NICHE = tuple(model for model in TROPHIES if model != TALL)


def points(model):
    """(x, height, z) of every corner of a model as exported."""
    return [position for _, position, _, _ in paints.read_vertices(MODELS / f"{model}.glb")]


def entry(model):
    return json.loads((MODELS / f"{model}.interactions.json").read_text(encoding="utf-8"))


def reach(model, above):
    """How far across a model is above the height `above`, about its middle."""
    return 2 * max(math.hypot(x, z) for x, y, z in points(model) if y > above)


def crosses(p, q, tri):
    """Whether the segment p-q passes through a triangle (touching its plane does not count)."""
    a, b, c = tri
    u, v, d = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)], [q[i] - p[i] for i in range(3)]
    h = (d[1] * v[2] - d[2] * v[1], d[2] * v[0] - d[0] * v[2], d[0] * v[1] - d[1] * v[0])
    det = sum(u[i] * h[i] for i in range(3))
    if abs(det) < 1e-12:
        return False
    s = [p[i] - a[i] for i in range(3)]
    k = sum(s[i] * h[i] for i in range(3)) / det
    w = (s[1] * u[2] - s[2] * u[1], s[2] * u[0] - s[0] * u[2], s[0] * u[1] - s[1] * u[0])
    m = sum(d[i] * w[i] for i in range(3)) / det
    t = sum(v[i] * w[i] for i in range(3)) / det
    return k >= 0 and m >= 0 and k + m <= 1 and 0 < t < 1


def box(tri):
    return [min(p[i] for p in tri) for i in range(3)], [max(p[i] for p in tri) for i in range(3)]


def boxes_meet(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


def boxed(tris):
    return [(tri, box(tri)) for tri in tris]


def collide(ours, theirs):
    """Whether any triangle of `ours` passes through one of `theirs` (each with its box): an edge of either crossing the face of the other."""
    around = box([p for tri in ours for p in tri])
    near = [(tri, bounds) for tri, bounds in theirs if boxes_meet(bounds, around)]
    for tri in ours:
        bounds = box(tri)
        for other, other_bounds in near:
            if boxes_meet(bounds, other_bounds) and (any(crosses(tri[i - 1], tri[i], other) for i in range(3))
                                                     or any(crosses(other[i - 1], other[i], tri) for i in range(3))):
                return True
    return False


def blender_points(model, node, without=None):
    """The corners of one node of a model, in Blender's axes (+Y back, +Z up) and the model's own coordinates."""
    out = []
    names = [name for name, _ in paints.palette_entries()]
    for where, (x, height, z), _, swatch in paints.read_vertices(MODELS / f"{model}.glb", places=6):
        if where[0] == node and names[swatch] != without:
            dx, dh, dz = where[1] or (0, 0, 0)
            out.append((x + dx, -(z + dz), height + dh))
    return out


def cover_half_angle(model):
    """How far the carousel's cover reaches either side of straight back, in degrees: its inner wall stands 0.488 from the axis, above the base
    (whose claws have corners as far out)."""
    wall = [(x, y) for x, y, height in blender_points(model, "ROOT") if height > 0.3 and abs(math.hypot(x, y) - 0.488) < 0.0015]
    return max(abs((math.degrees(math.atan2(y, x)) - 90 + 180) % 360 - 180) for x, y in wall)


def turned(point, pivot, axis, degrees):
    """`point` turned about the line through `pivot` along `axis` (Rodrigues)."""
    rel = [a - b for a, b in zip(point, pivot)]
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    along = sum(a * b for a, b in zip(rel, axis))
    cross = (axis[1] * rel[2] - axis[2] * rel[1], axis[2] * rel[0] - axis[0] * rel[2], axis[0] * rel[1] - axis[1] * rel[0])
    return tuple(pivot[i] + rel[i] * c + cross[i] * s + axis[i] * along * (1 - c) for i in range(3))


AXES = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}


def pieces(tris):
    """The triangles in groups that hang together by their corners."""
    parent = {}

    def find(p):
        while parent.setdefault(p, p) != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p
    for a, b, c in tris:
        parent[find(b)] = find(a)
        parent[find(c)] = find(a)
    groups = {}
    for tri in tris:
        groups.setdefault(find(tri[0]), []).append(tri)
    return list(groups.values())


def turned_in(tris):
    """How many pieces have a face that looks the other way than its neighbor (both run along their edge in the same direction), or look inward
    as a whole: the volume between the piece and the middle of its rim (of a closed one: its volume) is negative. Either shows as a hole."""
    solid = [tuple(tuple(round(v, 5) for v in p) for p in tri) for tri in tris]
    wrong = 0
    for piece in pieces([tri for tri in solid if len(set(tri)) == 3]):
        edges = Counter((tri[i - 1], tri[i]) for tri in piece for i in range(3))
        rim = [p for edge, n in edges.items() if n != edges[edge[::-1]] for p in edge] or [(0.0, 0.0, 0.0)]
        middle = [sum(p[i] for p in rim) / len(rim) for i in range(3)]
        volume = 0.0
        for tri in piece:
            a, b, c = ([p[i] - middle[i] for i in range(3)] for p in tri)
            volume += a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
        wrong += volume < -1e-9 or any(n - edges[edge[::-1]] > 1 for edge, n in list(edges.items()))
    return wrong


class Trophies(unittest.TestCase):
    def test_no_face_of_a_trophy_looks_inward(self):
        names = [name for name, _ in paints.palette_entries()]
        for model in TROPHIES + STANDS:
            opaque = [tri for swatch, tri in triangles(MODELS / f"{model}.glb") if not names[swatch].startswith("clear_")]
            self.assertEqual(turned_in(opaque), 0, model)

    def test_a_face_turned_inward_is_caught(self):
        a, b, c, d = (0.0, 0.0, 0.0), (0.1, 0.0, 0.0), (0.0, 0.1, 0.0), (0.0, 0.0, 0.1)
        pyramid = [(a, c, b), (a, b, d), (b, c, d), (c, a, d)]
        self.assertEqual(turned_in(pyramid), 0)
        self.assertEqual(turned_in(pyramid[1:] + [(a, b, c)]), 1)                     # one face turned
        self.assertEqual(turned_in([tri[::-1] for tri in pyramid]), 1)                # inside out

    def test_every_trophy_fits_a_niche_on_its_round_foot(self):
        self.assertTrue(NICHE)
        for model in NICHE:
            pts = points(model)
            self.assertLessEqual(max(y for _, y, _ in pts), 0.36, model)
            self.assertLessEqual(reach(model, 0.033), 0.201 if model in SLIM else 0.281, model)
            self.assertAlmostEqual(2 * max(math.hypot(x, z) for x, y, z in pts if y < 0.001), 0.14, 2, model)

    def test_the_tall_trophy_stays_within_its_place(self):
        self.assertLessEqual(max(y for _, y, _ in points(TALL)), 1.0)
        self.assertLessEqual(reach(TALL, -1), 0.55)

    def test_the_tall_trophy_stands_clear_of_every_tall_stand(self):
        self.assertEqual(len(STANDS), 4)
        sign = [tri for _, tri in triangles(MODELS / f"{TALL}.glb")]
        for model in STANDS:
            data = entry(model)
            x, y, z = data["slots"]["Tall"]["position"]
            self.assertEqual(set(data["surfaces"]), {"Lamp_Tall"}, model)
            furniture = boxed(tri for _, tri in triangles(MODELS / f"{model}.glb"))
            self.assertAlmostEqual(max(high for tri, _ in furniture for px, high, pz in tri if math.hypot(px, pz) < 0.28 and high < 0.485), z, 3, model)
            placed = [[(px + x, py + z + 0.0015, pz - y) for px, py, pz in tri] for tri in sign]
            self.assertFalse(collide(placed, furniture), model)
            self.assertLessEqual(max(math.hypot(px, pz) for px, _, pz in points(model)), 0.501, model)

    def test_every_trophy_has_rank_metal_to_paint(self):
        gold = [name for name, _ in paints.palette_entries()].index("gold")
        for model in TROPHIES:
            self.assertIn(gold, {swatch for _, _, _, swatch in paints.read_vertices(MODELS / f"{model}.glb")}, model)

    def test_every_trophy_stands_clear_of_every_case(self):
        # a trophy is set on the front niche of each ring (all six are alike, and that one faces the way the trophy does), lifted a
        # hair off the shelf, and none of its triangles may pass through a wall, post, lamp or shelf
        stands = {model: [tri for _, tri in triangles(MODELS / f"{model}.glb")] for model in NICHE}
        for case in CASES:
            furniture = boxed(tri for _, tri in triangles(MODELS / f"{case}.glb"))
            for spot, slot in entry(case)["slots"].items():
                if not spot.endswith("_1"):
                    continue
                x, y, z = slot["position"]                    # Blender's axes; glTF is (x, z, -y)
                niche = box([(x - 0.15, z, -y - 0.15), (x + 0.15, z + 0.37, 0.15 - y)])
                walls = [(tri, bounds) for tri, bounds in furniture if boxes_meet(bounds, niche)]
                for model, stand in stands.items():
                    placed = [[(px + x, py + z + 0.0015, pz - y) for px, py, pz in tri] for tri in stand]
                    self.assertFalse(collide(placed, walls), f"{model} in {case} niche {spot}")

    def test_a_trophy_through_a_wall_is_caught(self):
        wall = boxed([((0.0, 0.0, -1.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))])
        self.assertTrue(collide([((-0.1, 0.2, 0.0), (0.1, 0.2, 0.0), (0.1, 0.3, 0.0))], wall))
        self.assertFalse(collide([((0.1, 0.2, 0.0), (0.2, 0.2, 0.0), (0.2, 0.3, 0.0))], wall))


class Cases(unittest.TestCase):
    def test_nothing_sticks_out_where_a_carried_box_passes(self):
        self.assertEqual(len(CASES), 16)
        for model in CASES:
            self.assertLessEqual(max(math.hypot(x, z) for x, y, z in points(model) if y < 1.2), 0.501, model)      # (read_vertices rounds to 1 mm)

    def test_every_niche_rides_on_its_ring(self):
        for model in CASES:
            rings = 3 if "Carousel" in model else int(model[-2:])
            slots = entry(model)["slots"]
            self.assertEqual({name: slot["part"] for name, slot in slots.items() if name not in ("Top", "Plaque")},
                             {f"{r}_{n}": f"Ring{r}" for r in range(1, rings + 1) for n in range(1, 7)}, model)
            self.assertEqual(slots["Top"]["part"], "Honor", model)
            self.assertIn("Plaque", slots, model)

    def test_rings_and_the_top_disc_turn_on_their_own_centre(self):
        # half a turn carries every corner onto a corner, so nothing that turns sits off its axis
        for model in CASES:
            data = entry(model)
            for role, part in data["parts"].items():
                corners = set(blender_points(model, role))
                self.assertEqual((part["kind"], part["axis"]), ("spin", "z"), f"{model} {role}")
                for q in corners:
                    at = turned(q, part["pivot"], AXES["z"], 180)
                    self.assertLess(min(math.dist(at, other) for other in corners if abs(other[2] - at[2]) < 0.001), 0.001, f"{model} {role}")

    def test_every_niche_and_the_top_have_a_lamp_of_their_own(self):
        for model in CASES:
            data = entry(model)
            nodes = {where[0] for where, _, _, _ in paints.read_vertices(MODELS / f"{model}.glb")}
            lamps = {f"Lamp_Niche_{name}" for name in data["slots"] if name not in ("Top", "Plaque")} | {"Lamp_Top"}
            self.assertEqual({node for node in nodes if node.startswith("Lamp_")}, lamps, model)
            self.assertEqual(set(data["surfaces"]), lamps, model)
            self.assertFalse(lamps & set(data["parts"]), f"{model}: a lamp is not a moving part")

    def test_a_carousel_niche_declared_hidden_is_behind_the_cover(self):
        for model in (m for m in CASES if "Carousel" in m):
            data = entry(model)
            half = cover_half_angle(model)
            for name, (first, last) in data["hidden"].items():
                x, y, _ = data["slots"][name]["position"]          # Blender's axes: +Y is the back
                rest = math.degrees(math.atan2(y, x))
                for turn in (first, last):
                    middle = (rest + turn) % 360
                    # the whole 60 degree sector lies within the cover, as far round as the model's own wall reaches
                    self.assertLessEqual(abs(middle - 90) + 30, half + 0.2, f"{model} {name} at {turn}")
            for ring in (1, 2, 3):
                spans = [data["hidden"][f"{ring}_{n}"] for n in range(1, 7)]
                fewest = min(sum((turn - a) % 360 <= (b - a) % 360 for a, b in spans) for turn in range(360))
                self.assertGreaterEqual(fewest, 2, f"{model} ring {ring}")


class Helms(unittest.TestCase):
    def test_every_style_has_the_same_controls_screens_and_use_point(self):
        self.assertEqual(len(HELMS), 3)
        for model in HELMS:
            data = entry(model)
            self.assertEqual(set(data["parts"]), {f"Control_{n}" for n in ("Heading", "Height", "Power", "Scanner", "Gear", "Beam")}, model)
            self.assertEqual(set(data["surfaces"]), {"Screen_Heading", "Screen_Ship", "Screen_Scan", "Lamp_Strip"}, model)
            self.assertEqual(data["slots"]["Use"]["position"], [0.0, -0.62, 0.0], model)
            nodes = {where[0] for where, _, _, _ in paints.read_vertices(MODELS / f"{model}.glb")}
            self.assertLessEqual(set(data["surfaces"]) | set(data["parts"]), nodes, model)

    def test_a_turning_control_runs_true(self):
        # one facet round, every corner lands on a corner: nothing wobbles. (The scanner's green pointer is there to be seen turning.)
        for model in HELMS:
            data = entry(model)
            for role, pointer in (("Control_Heading", None), ("Control_Scanner", "glow_green")):
                part = data["parts"][role]
                self.assertEqual(part["kind"], "spin", model)
                corners = blender_points(model, role, without=pointer)
                self.assertGreater(len(corners), 10, f"{model} {role}")
                worst = max(min(math.dist(turned(q, part["pivot"], part["axis"], 36), other) for other in corners) for q in corners)
                self.assertLess(worst, 0.001, f"{model} {role}")

    def test_a_lever_at_its_limit_stays_clear_of_the_desk(self):
        tilt = math.atan2(0.075, 0.45)          # the deck rises from (y -0.40, z 0.860) to (y 0.05, z 0.935): ship_helm.DECK
        for model in HELMS:
            for role in ("Control_Gear", "Control_Height", "Control_Power"):
                part = entry(model)["parts"][role]
                pivot = part["pivot"]
                for x, y, z in blender_points(model, role):
                    at = turned((x, y, z), pivot, AXES[part["axis"]], part["limit"])
                    if math.dist(at, pivot) > 0.05:          # nearer than that is the root of the lever, plugged into its well
                        above = -(at[1] + 0.40) * math.sin(tilt) + (at[2] - 0.860) * math.cos(tilt)
                        self.assertGreater(above, 0.012, f"{model} {role}")


if __name__ == "__main__":
    unittest.main()
