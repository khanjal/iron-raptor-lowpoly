"""Stripes, checks and coach lines on the road vehicles are paint: flush in the panel, never a raised block. And every hip marker sits
the same height above its cushion. Read from the exported GLBs, without Blender.
"""
import unittest

from tests.test_flush_marks import LIMIT, MODELS, patches, stands_off, triangles
from tests.test_vehicle_seams import hit, model, upright, vehicles_all
from tests.test_vehicles import VEHICLES, slots
from tools import paints

# (model, colour, box): the patches of the colour that lie wholly in the box are marks. box: |x|, y, z as (low, high), Blender's axes.
MARKS = (
    ("GV_Ambulance_White_01", "cloth_red", ((0.9, 1.05), (-2.8, 2.69), (0.7, 1.65))),
    ("GV_Taxi_Yellow_01", "black", ((0.8, 1.0), (-0.9, 2.4), (0.645, 0.795))),
    ("GV_Taxi_Neon_01", "black", ((0.8, 1.0), (-0.83, 0.79), (0.44, 0.66))),
    ("GV_ParcelVan_01", "truck_blue", ((0.8, 1.15), (-1.61, 3.21), (1.91, 2.11))),
    ("GV_PanelVan_Fifties_01", "enamel_cream", ((0.6, 1.0), (0.83, 2.17), (1.35, 1.67))),
    ("GV_MilkTruck_Fifties_01", "trailer_teal", ((0.6, 1.0), (0.80, 1.10), (1.33, 1.81))),
    ("GV_BoxTruck_Fifties_01", "roof_green", ((1.0, 1.2), (-0.71, 3.61), (1.61, 1.87))),
    ("GV_FlyingVan_01", "enamel_white", ((0.6, 1.0), (-0.41, 1.91), (1.51, 1.81))),
    ("GV_Tractor_01", "paint_white", ((0.49, 0.53), (-1.75, -0.55), (1.37, 1.44))),
)
HIP = (0.06, 0.095)                                 # m of a hip marker above the cushion under it


def inside(patch, box):
    """Whether a patch (glTF coordinates) lies wholly in the box."""
    for tri in patch:
        for x, y, z in upright(tri):
            if not all(low - 1e-4 <= v <= high + 1e-4 for v, (low, high) in zip((abs(x), y, z), box)):
                return False
    return True


def raised(tris, swatch, box):
    """How far each mark of the swatch in the box stands off the other colours."""
    others = [t for s, t in tris if s != swatch]
    return [stands_off(patch, others) for patch in patches([t for s, t in tris if s == swatch]) if inside(patch, box)]


def block(low, high):
    """The triangles of a box, given in glTF coordinates."""
    c = [(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]
    faces = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [tri for a, b, d, e in faces for tri in ((c[a], c[b], c[d]), (c[a], c[d], c[e]))]


def heights(aid):
    """{seat: how far its hip marker is above the first surface under it}."""
    asset = next(a for a in vehicles_all() if a["id"] == aid)
    every = [t for tris in model(dict(asset, parts=asset.get("parts") or {}))[0].values() for t in tris]
    out = {}
    for name, seat in slots(aid).items():
        if name.startswith("Seat_"):
            drops = [t for tri in every if (t := hit(seat["position"], (0.0, 0.0, -1.0), tri)) is not None]
            out[name] = round(min(drops), 3) if drops else None
    return out


class VehicleMarks(unittest.TestCase):
    def test_marks_lie_flush(self):
        names = [name for name, _ in paints.palette_entries()]
        for aid, colour, box in MARKS:
            with self.subTest(model=aid, colour=colour):
                found = raised(triangles(MODELS / f"{aid}.glb"), names.index(colour), box)
                self.assertTrue(found, "no such mark on the model")
                self.assertLessEqual(max(found), LIMIT)

    def test_a_raised_stripe_is_caught(self):
        names = [name for name, _ in paints.palette_entries()]
        aid, colour, box = MARKS[0]
        swatch = names.index(colour)
        tris = triangles(MODELS / f"{aid}.glb")
        stripe = [(swatch, t) for t in block((0.98, 1.50, -1.0), (0.99, 1.56, -0.2))]       # 10 mm proud, with sides
        self.assertGreater(max(raised(tris + stripe, swatch, box)), LIMIT)


class HipMarkers(unittest.TestCase):
    def test_every_hip_is_the_same_height_above_its_cushion(self):
        for aid in VEHICLES:
            for seat, height in heights(aid).items():
                with self.subTest(model=aid, seat=seat):
                    self.assertIsNotNone(height)
                    self.assertTrue(HIP[0] <= height <= HIP[1], height)


if __name__ == "__main__":
    unittest.main()
