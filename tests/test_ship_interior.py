"""The alien ship's trophies, trophy cases and helm consoles, read from their GLBs and interactions.json. Standard library only."""
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"
CASES = sorted(p.stem for p in MODELS.glob("SF_TrophyCa*.glb"))
HELMS = sorted(p.stem for p in MODELS.glob("SF_Helm*.glb"))
TROPHIES = sorted(p.stem for p in MODELS.glob("SF_Trophy*.glb") if p.stem not in CASES)


def points(model):
    """(x, height, z) of every corner of a model as exported."""
    return [position for _, position, _, _ in paints.read_vertices(MODELS / f"{model}.glb")]


def entry(model):
    return json.loads((MODELS / f"{model}.interactions.json").read_text(encoding="utf-8"))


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


class Trophies(unittest.TestCase):
    def test_every_trophy_fits_a_niche_on_its_round_foot(self):
        self.assertTrue(TROPHIES)
        for model in TROPHIES:
            pts = points(model)
            self.assertLessEqual(max(y for _, y, _ in pts), 0.36, model)
            self.assertLessEqual(2 * max(math.hypot(x, z) for x, y, z in pts if y > 0.033), 0.201, model)
            self.assertAlmostEqual(2 * max(math.hypot(x, z) for x, y, z in pts if y < 0.001), 0.14, 2, model)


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
