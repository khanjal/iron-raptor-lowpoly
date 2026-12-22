"""The walk-through tests of test_big_buildings.py run on the university hall, and what only it has: the dug-in theatre, the hall two storeys high and
the portico. Its doors are in test_big_university_doors.py, to keep each module quick. Standard library only."""
import unittest

from tests import test_big_buildings as big
from tests import walk
from tests.glbrig import accessor, apply, compose, read, times
from tests.test_outdoor_doors import IDENTITY, MODELS, box

UNIVERSITY = ("GB_UniversityHall_01",)
NAME = UNIVERSITY[0]
# plan places (x east, y north from the plan's corner) become model places about the middle of 48 x 33.6
CX, CY = 24.0, 16.8
GROUND, RISE, CEILING = 0.6, 4.29, 2.9
FRONT_FLOOR = GROUND - 1.2
AISLES = (17.75, 30.25)
TRIANGLES, BYTES = 60000, 4 * 1024 * 1024
STOREYS = ("Storey1", "Storey2", "Storey3", "Roof")


def place(x, y, z):
    return x - CX, y - CY, z


class Walk(big.Walk):
    IDS = UNIVERSITY


class Guards(big.Guards):
    IDS = UNIVERSITY


class Stairs(big.Stairs):
    IDS = UNIVERSITY


class PanesAndStoreys(big.PanesAndStoreys):
    IDS = UNIVERSITY


class Theatre(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.building = big.loaded(NAME)
        cls.bare = walk.Grid(cls.building.body).plus([])      # ready: each plus is quick
        cls.grid = cls.bare.plus(cls.building.triangles(lambda role: True)[len(cls.building.body):])

    def reach_from(self, start, points):
        found = self.grid.flood(start)
        return [p for p in points if not self.grid.reaches(found, p)]

    def test_each_rear_door_leads_down_its_aisle_to_the_front_floor(self):
        for x in AISLES:
            way = [place(x, y, GROUND - max(0.0, y - 21.25) / 8) for y in (21.0, 23.0, 25.0, 27.0, 29.0)]
            way.append(place(x, 32.0, FRONT_FLOOR))
            self.assertEqual([], self.reach_from(place(x, 19.5, GROUND), way), f"aisle at x {x}")

    def test_every_row_is_stood_on_and_each_is_lower(self):
        rows = [place(24.0, 21.35 + 0.95 * k + 0.5, GROUND - 0.12 * k) for k in range(10)]
        self.assertEqual([], self.reach_from(place(17.75, 19.5, GROUND), rows))

    def only(self, prefix):
        """The building walked with just the doors that start with `prefix` open."""
        body = len(self.building.body)
        return self.bare.plus(self.building.triangles(lambda role: role.startswith(prefix))[body:])

    def test_each_lower_exit_climbs_its_well_to_the_ground(self):
        for door, x in (("ExitTheatreWest", 13.0), ("ExitTheatreEast", 35.0)):
            grid = self.only(door)                      # the other one shut
            found = grid.flood(place(24.0, 32.0, FRONT_FLOOR))
            self.assertTrue(grid.reaches(found, place(x, 30.0, 0.0)), f"no way out at x {x}")

    def test_the_front_floor_is_shut_off_with_every_door_shut(self):
        grid = self.only("Lift")
        found = grid.flood(place(24.0, 32.0, FRONT_FLOOR))
        for point in (place(13.0, 30.0, 0.0), place(24.0, 15.0, GROUND)):
            self.assertFalse(grid.reaches(found, point), f"walked through a shut door to {point}")


def node_points(model):
    """{node name: the model-space points (Blender axes) of it and its children} of the storey nodes."""
    doc, binary = read(MODELS / (model + ".glb"))
    out = {}

    def visit(index, above, into):
        node = doc["nodes"][index]
        here = times(above, compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1))))
        if node.get("name") in STOREYS:
            into = out.setdefault(node["name"], [])
        if into is not None and "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                into.extend((x, -z, y) for x, y, z in (apply(here, p) for p in accessor(doc, binary, prim["attributes"]["POSITION"])))
        for child in node.get("children", ()):
            visit(child, here, into)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, IDENTITY, None)
    return out


class Portico(unittest.TestCase):
    COLUMNS = (19.4, 21.24, 23.08, 24.92, 26.76, 28.6)
    MIDDLE_Y = -1.85

    @classmethod
    def setUpClass(cls):
        cls.nodes = node_points(NAME)
        cls.root = big.loaded(NAME).body

    def near(self, node, x, reach=0.45):
        cx, cy = x - CX, self.MIDDLE_Y - CY
        return [p for p in self.nodes[node] if abs(p[0] - cx) <= reach and abs(p[1] - cy) <= reach]

    def test_each_column_stands_on_the_platform_and_is_cut_at_the_ceiling(self):
        cut = GROUND + CEILING
        for x in self.COLUMNS:
            low, high = self.near("Storey1", x), self.near("Storey2", x)
            self.assertAlmostEqual(GROUND, min(p[2] for p in low), 3, f"column {x} foot")
            self.assertAlmostEqual(cut, max(p[2] for p in low), 3, f"column {x} top of the first storey's part")
            self.assertAlmostEqual(cut, min(p[2] for p in high), 3, f"column {x} foot of the second storey's part")
            self.assertAlmostEqual(GROUND + RISE + CEILING, max(p[2] for p in high), 3, f"column {x} head under the beam")

    def test_the_platform_is_under_the_columns(self):
        under = [t for t in self.root if walk._normal(t) and walk._normal(t)[2] > 0.99 and abs(t[0][2] - GROUND) < 1e-4]
        for x in self.COLUMNS:
            self.assertTrue(any(walk._inside(t, x - CX, self.MIDDLE_Y - CY) for t in under), f"nothing under the column at {x}")

    def test_the_beam_and_pediment_sit_on_the_columns_and_the_wall(self):
        beam = GROUND + RISE + CEILING
        front = [p for p in self.nodes["Storey3"] if p[1] < -CY - 0.5]
        self.assertAlmostEqual(beam, min(p[2] for p in front), 3)
        self.assertLess(min(p[0] for p in front), self.COLUMNS[0] - CX - 0.3)
        self.assertGreater(max(p[0] for p in front), self.COLUMNS[-1] - CX + 0.3)
        # the pediment's ridge stays under the sill of the windows behind it
        self.assertLess(max(p[2] for p in front), GROUND + 2 * RISE + 0.9 - 0.06)


class TwoStoreys(unittest.TestCase):
    def test_the_hall_is_open_through_the_second_floor_and_guarded(self):
        building = big.loaded(NAME)
        level = GROUND + RISE
        over = [t for t in building.body if walk._normal(t) and walk._normal(t)[2] > 0.99 and abs(t[0][2] - level) < 1e-3]
        self.assertFalse(any(walk._inside(t, 24.0 - CX, 3.0 - CY) for t in over), "a floor across the hall")
        self.assertTrue(any(walk._inside(t, 24.0 - CX, 7.8 - CY) for t in over), "no gallery")
        rails = building.near((19.0 - CX, 6.6 - CY, level + 0.3), (29.0 - CX, 7.1 - CY, level + 0.8), ())
        self.assertLessEqual(big.along_x(rails, 19.2 - CX, 28.8 - CX, 6.84 - CY, level + big.AT_WAIST), big.OPENING)


def faces_at(tris, x, z, y):
    """How many faces that look towards +y lie in the plane y and cover the point (x, z)."""
    found = 0
    for t in tris:
        normal = walk._normal(t)
        if normal and normal[1] > 0.99 and abs(t[0][1] - y) < 1e-4:
            found += walk._inside([(p[0], p[2], 0.0) for p in t], x, z)
    return found


class Joins(unittest.TestCase):
    def test_the_back_wall_beside_the_wing_is_one_wall(self):
        body = big.loaded(NAME).body
        for k in (1, 2):
            z = GROUND + k * RISE - 0.57                                 # in the depth of a floor
            for x in (8.31, 40.17):
                self.assertEqual(1, faces_at(body, x - CX, z, 20.75 - CY), f"two walls in one place at {x}, {z:.2f}")

    def test_no_band_or_plinth_pokes_into_the_theatre(self):
        building = big.loaded(NAME)
        for x in ((17.16, 17.3), (30.7, 30.84)):
            for y, z in (((20.76, 20.9), (GROUND + RISE - 0.1, GROUND + RISE)), ((20.76, 20.78), (GROUND + 0.05, GROUND + 0.3))):
                low, high = place(x[0], y[0], z[0]), place(x[1], y[1], z[1])
                self.assertEqual([], building.near(low, high), f"something in the corner at x {x[0]}, height {z[0]:.2f}")


class Limits(unittest.TestCase):
    def test_triangles_and_file_size(self):
        self.assertLessEqual(big.manifest_entry(NAME)["triangles"], TRIANGLES)
        self.assertLess((MODELS / (NAME + ".glb")).stat().st_size, BYTES)

    def test_the_wall_colours(self):
        self.assertGreaterEqual(len(big.manifest_entry(NAME)["paints"]), 6)          # as built and at least five more

    def test_the_wing_is_dug_in_and_no_deeper_than_the_walk_counts_from(self):
        low, _ = box([p for t in big.loaded(NAME).body for p in t])
        self.assertAlmostEqual(-0.9, low[2], 2)


if __name__ == "__main__":
    unittest.main()
