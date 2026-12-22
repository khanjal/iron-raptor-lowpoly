"""GB_RangerCabin_01: floors, roof, panes, faces, doorways 1.20 x 2.20 clear with the leaf open, and a walker 1.0 m wide to every room over
steps of 0.20 at most (docs/assets/briefs/campground-buildings.md)."""
import contextlib
import json
import unittest

from tests import building_checks as checks
from tests import house_checks
from tests import test_big_buildings as big
from tests import walk
from tests.test_outdoor_doors import MODELS

MODEL = "GB_RangerCabin_01"
HALF_W, HALF_D, FLOOR = 4.5, 3.3, 0.36
TRIANGLES, BYTES = 15500, 1_500_000
STEP_MAX = 0.2
# the player's capsule is 1.0 m wide. walk.py's height bins put 0.40 in the bin of a 0.36 floor, so what stops the walker starts a little
# higher here; how far it may step is walk.STEP, which stays 0.2, and test_no_step_is_higher_than_a_stride measures the steps themselves
WIDE, KNEE = 1.0, 0.42
# (axis of the wall, its line, the doorway's middle along it, its thickness), in the model's coordinates
MAIN, BACK = "MainDoor", "BackDoor"
DOORWAYS = {MAIN: ("x", -HALF_D, 0.0, 0.2), BACK: ("x", HALF_D, -3.0, 0.2), "DoorBunk": ("y", 1.0, -0.6, 0.12),
            "DoorBath": ("y", 1.0, 1.4, 0.12)}
ROOMS = ("Room_Office", "Room_Bunk", "Room_Bath")


@contextlib.contextmanager
def capsule():
    size, knee = walk.SIZE, walk.KNEE
    walk.SIZE, walk.KNEE = WIDE, KNEE
    try:
        yield
    finally:
        walk.SIZE, walk.KNEE = size, knee


def reached(is_open):
    """The rooms the wide walker gets to from the ground before the porch."""
    house = big.loaded(MODEL)
    with capsule():
        grid = walk.Grid(house.body).plus([]).index().plus(house.triangles(is_open)[len(house.body):])
        found = grid.flood((house.spec[MAIN]["pivot"][0] + 0.6, grid.y0 + 0.5, 0.0))
        return {name for name, at in house.rooms().items() if grid.reaches(found, at, level=walk.ON_FLOOR)}


class RangerCabin(unittest.TestCase):
    def test_every_room_has_a_floor_and_a_ceiling(self):
        self.assertEqual([], checks.uncovered_rooms(MODEL, house_checks.rooms_of(MODEL))[:8])

    def test_the_roof_has_no_holes(self):
        for rect, lowest in (((-HALF_W, HALF_W), (-HALF_D, HALF_D)), 3.0), (((-5.15, 5.15), (-5.95, 3.95)), 2.3):
            self.assertEqual([], checks.roof_holes(MODEL, rect, lowest)[:8])

    def test_the_windows_are_see_through(self):
        self.assertEqual([], checks.blind_panes(MODEL))

    def test_no_two_colours_lie_in_one_plane(self):
        self.assertEqual([], checks.flickering(MODEL)[:8])

    def test_every_doorway_is_clear_with_its_leaf_open(self):
        """1.20 wide and 2.20 high somewhere within 8 cm of the frame's middle (an open leaf takes its thickness at the hinge)."""
        opened = big.loaded(MODEL).triangles(lambda role: True)
        for door, (axis, line, middle, thick) in DOORWAYS.items():
            with self.subTest(door):
                fits = [shift for shift in (k / 100 for k in range(-8, 9))
                        if not checks.blocked_doorways(MODEL, [(axis, line, thick, middle + shift - 0.6, middle + shift + 0.6, FLOOR, 2.2)], opened)]
                self.assertTrue(fits)

    def test_the_walker_reaches_every_room(self):
        self.assertEqual(set(ROOMS), reached(lambda role: True))

    def test_each_door_shuts_off_what_it_should(self):
        self.assertEqual(set(), reached(lambda role: False))
        for door, rooms in (("DoorBunk", {"Room_Bunk"}), ("DoorBath", {"Room_Bath"}), (BACK, set())):
            with self.subTest(door):
                self.assertEqual(set(ROOMS) - rooms, reached(lambda role, door=door: role != door))

    def test_no_step_is_higher_than_a_stride(self):
        """The ground under a line from outdoors in through each outside door, every 2 cm."""
        heights = checks.columns(checks.body_of(MODEL))
        for door, x, start, end in ((MAIN, 0.0, -7.0, -2.5), (BACK, -3.0, 6.0, 2.5)):
            with self.subTest(door):
                last, rises = 0.0, []
                for n in range(int(abs(end - start) / 0.02) + 1):
                    y = start + (0.02 if end > start else -0.02) * n
                    here = max((h for h, level in heights(x + 0.003, y) if level > 0.99 and h < 1.0), default=0.0)
                    rises.append(abs(here - last))
                    last = here
                self.assertLessEqual(max(rises), STEP_MAX)
                self.assertAlmostEqual(last, FLOOR, delta=0.01)

    def test_the_flames_are_an_option_hidden_at_first(self):
        fire = big.manifest_entry(MODEL)["options"][0]
        self.assertEqual(("Fire", "Out", ["Out", "Burning"]), (fire["name"], fire["default"], [c["name"] for c in fire["choices"]]))
        emitters = json.loads((MODELS / (MODEL + ".interactions.json")).read_text(encoding="utf-8"))["emitters"]
        self.assertEqual(["Fire", "Burning"], emitters["Light_Fire"]["option"])

    def test_the_beams_leave_headroom(self):
        heights = checks.columns(checks.body_of(MODEL))
        for x, y in ((x / 2 - 3.5, y) for x in range(9) for y in (-2.0, -0.75, 0.75, 2.0)):      # the office, clear of the mantel
            with self.subTest((x, y)):
                above = min(h for h, _ in heights(x + 0.013, y + 0.013) if h > FLOOR + 0.5)
                self.assertGreaterEqual(above - FLOOR, 2.3)

    def test_it_is_within_its_budget(self):
        glass, solid = checks.surfaces(MODEL)
        self.assertLessEqual(len(glass) + len(solid), TRIANGLES)
        self.assertLessEqual((MODELS / (MODEL + ".glb")).stat().st_size, BYTES)


if __name__ == "__main__":
    unittest.main()
