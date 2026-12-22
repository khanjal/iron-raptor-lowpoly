"""The shore props (site/models, art/scripts/sea_gear.py, sea_net.py, sea_shore.py): real sizes, floor, origin, budget, clean shells that hang
together, the kelp's sway and the glass. Sizes are those of docs/assets/briefs/sea-life.md."""
import unittest

from tests import glbrig, glbskin
from tests.glbflicker import flicker
from tests.test_sea_life import CENTRE, FLOOR, SAMPLES, SITE, SWATCH, inside_out, middle_off, rows_of, unclean, unit_triangles

# strings used three times or more
K_IDLE = "Idle"

TRIANGLES = 2600
NET_TRIANGLES = 2400
# metres, the longest side of each model (ropes, horns and the buoy's cord included)
LONGEST = {"GN_Pearl_01": .008, "GN_Float_Glass_01": .26, "GN_Float_Cork_01": .31, "GN_Float_Plastic_01": .35, "GN_NetHeap_01": .93,
           "GN_LobsterPot_01": .79, "GN_CrabTrap_01": .62, "GN_MessageBottle_01": .30, "GN_EggCase_01": .185, "GN_Seaweed_Dried_01": .49,
           "GN_Kelp_01": 1.49}
URCHIN, URCHIN_ACROSS = "GN_SeaUrchin_01", .36       # metres across the long spines of a Diadema
RIGGED = "GN_Kelp_01"
GLASS = {"GN_Float_Glass_01": "clear_green", "GN_MessageBottle_01": "clear_glass"}
ROOT = .10                  # metres: below the first bone's top the kelp is holdfast and must not move
STILL = 1e-4                # metres


class Rest(glbskin.Posed):
    """A model without a rig, as it lies."""

    def __init__(self, model):
        self.parts = model.parts
        self.points = [part.points for part in model.parts]
        self.boxes = [([min(c) for c in zip(*points)], [max(c) for c in zip(*points)]) for points in self.points]
        self._faces, self._edges = {}, {}


def points_of(model):
    return [p for part in model.parts for p in part.points]


def sides(model):
    return [max(c) - min(c) for c in zip(*points_of(model))]


class Shore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = rows_of(LONGEST)
        cls.models = {a["id"]: (glbskin.Model if a["rigged"] else glbskin.Static)(SITE / a["glb"]) for a in cls.rows}

    def test_every_prop_is_listed(self):
        self.assertEqual(set(self.models), set(LONGEST))

    def test_real_sizes_and_triangles(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertAlmostEqual(max(sides(self.models[a["id"]])), LONGEST[a["id"]], delta=.05 * LONGEST[a["id"]])
                self.assertLessEqual(a["triangles"], NET_TRIANGLES if a["id"] == "GN_NetHeap_01" else TRIANGLES)

    def test_the_long_spined_urchin_is_its_real_size(self):
        urchin = glbskin.Static(SITE / rows_of([URCHIN])[0]["glb"])
        self.assertAlmostEqual(max(sides(urchin)), URCHIN_ACROSS, delta=.05 * URCHIN_ACROSS)
        self.assertGreaterEqual(min(p[1] for p in points_of(urchin)), -1e-4)

    def test_rests_on_the_floor_under_its_middle(self):
        for name, model in self.models.items():
            with self.subTest(name):
                span = max(sides(model)[k] for k in (0, 2))
                self.assertAlmostEqual(min(p[1] for p in points_of(model)), 0.0, delta=FLOOR * span)
                self.assertLess(max(middle_off(model, span)), CENTRE)

    def test_shells_are_closed_and_nothing_is_loose(self):
        for name, model in self.models.items():
            with self.subTest(name):
                self.assertEqual(inside_out(model), [])
                if name != RIGGED:
                    self.assertEqual(glbrig.loose(Rest(model), {}), [])

    def test_no_slivers_and_nothing_flickers(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                found = unit_triangles(SITE / a["glb"])
                self.assertEqual(unclean(found), (0, False))
                self.assertEqual(flicker(found), [])

    def test_the_kelp_sways_and_closes_its_loop(self):
        model = self.models[RIGGED]
        self.assertEqual(set(model.clips), {K_IDLE})
        keys = model.keys(K_IDLE)
        rest = model.skinned(model.pose(K_IDLE, 0))
        last = model.skinned(model.pose(K_IDLE, keys - 1))
        self.assertLess(_moved(rest, last), STILL)
        seen, far = {}, 0.0
        for key in range(0, keys, max(1, keys // SAMPLES)):
            posed = glbskin.Posed(model, model.pose(K_IDLE, key))
            with self.subTest(key=key):
                self.assertEqual(glbrig.loose(posed, seen), [])
                self.assertLess(_moved(rest, posed.points, lambda p: p[1] < ROOT), STILL)
                self.assertGreater(min(p[1] for shell in posed.points for p in shell), -FLOOR)
            far = max(far, _moved(rest, posed.points))
        self.assertGreater(far, 10 * STILL)

    def test_the_glass_is_see_through(self):
        for name, swatch in GLASS.items():
            with self.subTest(name):
                self.assertIn(SWATCH[swatch], {s for part in self.models[name].parts for s in part.swatches})


def _moved(before, after, only=lambda p: True):
    """How far the point that moved most went, among those that pass `only` before."""
    return max((max(abs(a - b) for a, b in zip(p, q)) for s, t in zip(before, after) for p, q in zip(s, t) if only(p)), default=0.0)


if __name__ == "__main__":
    unittest.main()
