"""The glass tower's plan and file: the storeys between those walked are copies, the plan makes a tower of any height, the guards, the triangles, the
colours and the glass. Standard library only."""
import sys
import unittest
from pathlib import Path

from tests import test_big_buildings as big
from tests.glbrig import read
from tests.test_big_tower import CX, CY, GROUND, NAME, RISE, STOREYS, floor_z, subset
from tests.test_outdoor_doors import MODELS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art" / "scripts"))
import glass_tower  # noqa: E402

TRIANGLES, STORED, BYTES = 200000, 45000, 5 * 1024 * 1024
SWATCH_TINT = 156


class Stairs(big.Stairs):
    IDS = (NAME,)

    def test_risers_treads_and_headroom(self):
        for flight in self.flights():
            self.check_flights(flight)

    def flights(self):
        building = big.loaded(NAME)
        return big.stairs_of(subset(building, (0, 1, 2, 3))) + big.stairs_of(subset(building, (22, 23, STOREYS)))


class Guards(big.Guards):
    IDS = (NAME,)

    def test_no_child_falls_through_a_guard(self):
        flights = Stairs().flights()
        self.assertTrue(flights)
        for flight in flights:
            self.check_stair(flight, flight.name.endswith(f"_{STOREYS}"))

    def test_the_gallery_and_the_terrace_are_guarded(self):
        building = big.loaded(NAME)
        for k, y in ((1, 6.0), (STOREYS - 2, 0.19)):
            z = floor_z(k)
            tris = building.near((-CX, y - CY - 0.2, z + 0.2), (CX, y - CY + 0.2, z + 0.9), ())
            self.assertLessEqual(big.along_x(tris, 0.4 - CX, 32.6 - CX, y - CY, z + big.AT_WAIST), big.OPENING, f"storey {k + 1}")


class Panes(big.PanesAndStoreys):
    IDS = (NAME,)
    GLASS = {SWATCH_TINT}

    def test_every_storey_has_windows_of_glass(self):
        doc, _ = read(MODELS / (NAME + ".glb"))
        names = [m["name"] for m in doc["materials"]]
        nodes = {n.get("name"): n for n in doc["nodes"]}
        for storey in big.manifest_entry(NAME)["storeys"][:-2]:          # the plant storey has louvres
            glass = [p for p in big.primitives(doc, nodes[storey["node"]]) if names[p["material"]] == big.GLASS_MATERIAL]
            self.assertTrue(glass, storey["name"])


def contents():
    """For every storey node of the GLB: its floor's mesh and place, and those of its walls, stairs and doors."""
    doc, _ = read(MODELS / (NAME + ".glb"))
    by_name = {n.get("name"): n for n in doc["nodes"]}

    def place(node, rise):
        x, y, z = node.get("translation", (0, 0, 0))
        return node.get("mesh"), round(x, 3), round(y - rise, 3), round(z, 3)

    out = []
    for k in range(STOREYS):
        node = by_name[f"Storey{k + 1}"]
        base = node.get("translation", (0, 0, 0))[1]
        held = [doc["nodes"][c] for c in node.get("children", ())]
        out.append((node["mesh"], base, sorted(place(c, 0.0) for c in held)))
    return doc, out


class Copies(unittest.TestCase):
    def test_storeys_3_to_22_are_two_storeys_ten_times_over(self):
        _, storeys = contents()
        for k in range(4, STOREYS - 2):
            self.assertEqual(storeys[k - 2][2], storeys[k][2], f"walls, stairs or doors of storey {k + 1}")
            self.assertAlmostEqual(floor_z(k), storeys[k][1], 3, f"storey {k + 1}")
            if k > 4:
                self.assertEqual(storeys[k - 2][0], storeys[k][0], f"floor of storey {k + 1}")

    def test_the_two_office_storeys_differ(self):
        _, storeys = contents()
        self.assertNotEqual(storeys[2][2], storeys[3][2])


class Plan(unittest.TestCase):
    def check(self, storeys):
        plan = glass_tower.plan(storeys)
        keys = plan["storeys"]
        self.assertEqual(storeys, len(keys))
        self.assertEqual(["ground", "mezzanine"], keys[:2])
        self.assertEqual(["restaurant", "plant"], keys[-2:])
        self.assertTrue(all(a != b for a, b in zip(keys[2:-2], keys[3:-2])))
        self.assertTrue(all(lift["top"] == storeys - 2 for lift in plan["lifts"]))
        self.assertEqual({1, storeys - 2}, set(plan["glass_guards"]))
        for k, key in enumerate(keys):
            names = [r[0].format(n=k + 1) for r in plan["floors"][key]["rooms"] if not r[0].endswith("+")]
            self.assertEqual(len(names), len(set(names)), f"storey {k + 1}")

    def test_any_number_of_storeys_from_the_same_plan(self):
        for storeys in (12, STOREYS, 40):
            self.check(storeys)


class Limits(unittest.TestCase):
    def test_triangles_and_file_size(self):
        doc, _ = read(MODELS / (NAME + ".glb"))

        def triangles(mesh):
            return sum(doc["accessors"][p["indices"]]["count"] // 3 for p in doc["meshes"][mesh]["primitives"])

        used = [n["mesh"] for n in doc["nodes"] if "mesh" in n]
        self.assertLessEqual(sum(map(triangles, used)), TRIANGLES)
        self.assertLessEqual(sum(map(triangles, set(used))), STORED)
        self.assertLess((MODELS / (NAME + ".glb")).stat().st_size, BYTES)

    def test_at_least_five_colour_templates(self):
        entry = big.manifest_entry(NAME)
        self.assertGreaterEqual(len(entry["paints"]), 6)
        self.assertIn("Window glass", [p["part"] for p in entry["paintable"]])
        self.assertEqual(floor_z(STOREYS), GROUND + STOREYS * RISE)


if __name__ == "__main__":
    unittest.main()
