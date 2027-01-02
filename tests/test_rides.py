"""What people on a street ride or push, today and in the street of other times (tools/catalog_rides.py, docs/assets/briefs/rides.md): the brief's sizes and budgets, one piece each,
right side out, no flicker, wheels that roll on the ground, and nothing that turns cuts into what stays. Read from the exported GLBs."""

import json
import unittest
from functools import lru_cache
from math import cos, radians, sin
from pathlib import Path

from tests import farlod, touching
from tests.glbflicker import flicker
from tests.glbrig import accessor, cross, dot, read
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tools.catalog_rides import ASSETS_RIDES, ERA, NEAR, far_id
from tools.paints import palette_entries

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
LEASH = "GD_DogLeash_01"
CRUISER, HOVER = "GV_CruiserBike_01", "GV_HoverScooter_01"
CLOSE = (*NEAR, *ERA)                               # all but the far ones
STANDS_IN = {CRUISER: "GV_CityBike_01", HOVER: "GV_EScooter_01"}                    # whose rider has to fit it too
MOST, MOST_FAR, MOST_CRUISER = 1500, 150, 1650
SIZES = {                                           # (width, height, length) in meters
    "GV_CityBike_01": (0.65, 1.08, 1.82), "GV_EScooter_01": (0.57, 1.21, 1.23), "GV_MobilityScooter_01": (0.58, 1.09, 1.20),
    "GV_Wheelchair_01": (0.64, 0.93, 1.07), "GV_Rollator_01": (0.56, 0.89, 0.63), "GV_Stroller_01": (0.57, 1.07, 0.98), LEASH: (0.024, 0.34, 1.285),
    CRUISER: (0.66, 1.08, 1.82), HOVER: (0.57, 1.10, 1.24),
}
WHEELS = {"GV_CityBike_01": 2, "GV_EScooter_01": 2, "GV_MobilityScooter_01": 3, "GV_Wheelchair_01": 4, "GV_Rollator_01": 4, "GV_Stroller_01": 4, LEASH: 0, CRUISER: 2, HOVER: 0}
CASTERS = ("GV_Wheelchair_01", "GV_Rollator_01", "GV_Stroller_01")
STEERED = {"GV_CityBike_01": 0.74, "GV_EScooter_01": 0.29, "GV_MobilityScooter_01": 0.29, CRUISER: 0.72, HOVER: 0.29}     # the foot of the head tube: what steers may touch the frame there, not below
SEATS = {"GV_CityBike_01": 0.08, "GV_MobilityScooter_01": 0.08, "GV_Wheelchair_01": 0.08, "GV_Rollator_01": 0.08, "GV_Stroller_01": 0.05, CRUISER: 0.08}     # m from the cushion to the hips
HOVERS = 0.110                                      # m from the ground to the lowest part of what hovers
HAND = 0.03                                         # m from the middle of a closed hand to what it holds
LIKE = {"colour": 0.20, "area": 0.20}               # thin tubes are two pixels wide at farlod's 30 m, so looser than the cars' 5%
OVERLAP = 0.60


@lru_cache(maxsize=None)
def manifest():
    doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_RIDES}


@lru_cache(maxsize=None)
def slots(aid):
    return json.loads((MODELS / f"{aid}.interactions.json").read_text(encoding="utf-8"))["slots"]


@lru_cache(maxsize=None)
def nodes(aid):
    """{node: (the nodes above it, its triangles in the model's own space, z up)} for every mesh node."""
    doc, blob = read(MODELS / f"{aid}.glb")
    out, todo = {}, [(i, (), (0.0, 0.0, 0.0)) for i in doc["scenes"][0]["nodes"]]
    while todo:
        i, above, at = todo.pop()
        node = doc["nodes"][i]
        here = tuple(a + b for a, b in zip(at, node.get("translation", (0, 0, 0))))
        todo += [(child, (*above, node["name"]), here) for child in node.get("children", ())]
        if "mesh" in node:
            out[node["name"]] = (above, [tri for prim in doc["meshes"][node["mesh"]]["primitives"] for tri in placed(doc, blob, prim, here)])
    return out


def placed(doc, blob, prim, here):
    spots = [(p[0] + here[0], -(p[2] + here[2]), p[1] + here[1]) for p in accessor(doc, blob, prim["attributes"]["POSITION"])]
    order = [i[0] for i in accessor(doc, blob, prim["indices"])]
    return [tuple(spots[i] for i in order[k:k + 3]) for k in range(0, len(order), 3)]


def pieces(aid):
    return [piece for name, (_, tris) in nodes(aid).items() for piece in touching.split(name, tris)]


def turned(piece, entry, degrees):
    """A piece turned about a part's axis (the manifest's entry, glTF axes)."""
    (ax, ay, az), (px, py, pz) = entry["axis"], entry["pivot"]
    axis, pivot, a = (ax, -az, ay), (px, -pz, py), radians(degrees)

    def spot(p):
        v = tuple(c - o for c, o in zip(p, pivot))
        w, along = cross(axis, v), dot(axis, v) * (1 - cos(a))
        return tuple(o + c * cos(a) + d * sin(a) + n * along for o, c, d, n in zip(pivot, v, w, axis))
    return touching.Piece(piece.group, [tuple(spot(p) for p in face.tri) for face in piece.faces])


def angles(role, entry):
    """Where a part is looked at: a steering part both ways, a caster and a crank all the way round, a wheel within one facet."""
    if entry["kind"] == "hinge":
        ways = (1, -1) if role == "Steering" else (1,)
        return [way * entry["limit"] * k / 5 for way in ways for k in range(1, 6)]
    return (8, 16) if role.startswith("Wheel") else range(20, 360, 20)


def cuts(aid, role):
    """The (degrees, other part) where something that turns with a part meets a piece it did not touch at rest."""
    entry, every = manifest()[aid]["parts"][role], pieces(aid)
    riders = {name for name, (above, _) in nodes(aid).items() if name == role or role in above}
    moving, still = [p for p in every if p.group in riders], [p for p in every if p.group not in riders]
    joint = STEERED.get(aid, 0.0) if role == "Steering" else 0.0
    known = {(i, j) for i, a in enumerate(moving) for j, b in enumerate(still) if a.box[1][2] > joint and touching.meet(a.box, b.box) and touching.touching(a, b)}
    found = []
    for degrees in (0, *angles(role, entry)):
        now = [turned(p, entry, degrees) for p in moving]
        found += [(degrees, moving[i].group, b.group or aid, [round(v, 2) for v in b.box[0]]) for i, a in enumerate(now) for j, b in enumerate(still)
                  if (i, j) not in known and touching.meet(a.box, b.box) and touching.touching(a, b)]
    return found


def gap(point, tris):
    return min(touching.test_attached.distance(point, tri) for tri in tris)


def drop(point, tris):
    """How far under a point the first surface is."""
    x, y, z = point
    best = float("inf")
    for a, b, c in tris:
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) > 1e-9:
            v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / area
            w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / area
            if min(v, w, 1 - v - w) >= 0:
                below = z - (a[2] + v * (b[2] - a[2]) + w * (c[2] - a[2]))
                best = min(best, below) if below > -0.002 else best
    return best


class Rides(unittest.TestCase):
    def test_sizes_and_budgets(self):
        self.assertEqual(set(manifest()), set(ASSETS_RIDES))
        for aid, size in SIZES.items():
            for one, most, slack in ((aid, MOST_CRUISER if aid == CRUISER else MOST, 0.02), (far_id(aid), MOST_FAR, 0.12))[:1 if aid in ERA else 2]:
                with self.subTest(one):
                    self.assertLessEqual(manifest()[one]["triangles"], most)
                    for want, got in zip(size, manifest()[one]["size"]):
                        self.assertAlmostEqual(got, want, delta=max(0.01, want * slack))

    def test_they_stand_on_the_ground_over_their_origin(self):
        for aid, asset in manifest().items():
            with self.subTest(aid):
                points = [p for _, tri in triangles(MODELS / f"{aid}.glb") for p in tri]
                if "Leash" not in aid:
                    self.assertAlmostEqual(min(p[1] for p in points), HOVERS if aid == HOVER else 0.0, delta=0.001)
                for k, most in ((0, 0.004), (2, 0.05)):
                    self.assertAlmostEqual(min(p[k] for p in points) + max(p[k] for p in points), 0.0, delta=2 * most)
                self.assertEqual(asset["type"], ASSETS_RIDES[aid]["type"])

    def test_nothing_floats(self):
        for aid in manifest():
            with self.subTest(aid):
                every = pieces(aid)                 # all of it must hold together: a wheel on the ground is not held by the ground
                self.assertEqual([(every[i].group, every[i].box) for i in adrift(every)], [])

    def test_right_side_out(self):
        for aid in manifest():
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])

    def test_nothing_flickers(self):
        for aid in manifest():
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_every_wheel_turns_on_its_axle_and_touches_the_ground(self):
        for aid, count in WHEELS.items():
            parts = manifest()[aid]["parts"]
            wheels = [name for name in parts if name.startswith("Wheel_")]
            self.assertEqual(len(wheels), count, aid)
            for name in wheels:
                with self.subTest(aid, wheel=name):
                    points = [p for tri in nodes(aid)[name][1] for p in tri]
                    self.assertEqual((parts[name]["kind"], parts[name]["axis"]), ("spin", [1, 0, 0]))
                    self.assertAlmostEqual(min(p[2] for p in points), 0.0, delta=0.001)
                    self.assertAlmostEqual((min(p[2] for p in points) + max(p[2] for p in points)) / 2, parts[name]["pivot"][1], delta=0.006)

    def test_what_steers_takes_its_wheel_along(self):
        for aid in set(STEERED) - {HOVER}:
            self.assertIn("Steering", nodes(aid)["Wheel_Front"][0], aid)
        for aid in CASTERS:
            for side in "LR":
                self.assertIn(f"Caster_{side}", nodes(aid)[f"Wheel_F{side}"][0], aid)

    def test_nothing_that_turns_cuts_into_what_stays(self):
        for aid in CLOSE:
            for role in manifest()[aid]["parts"]:
                with self.subTest(aid, part=role):
                    self.assertEqual(cuts(aid, role), [])

    def test_a_stand_folded_down_reaches_the_ground(self):
        for aid in ("GV_CityBike_01", "GV_EScooter_01", CRUISER):
            entry, (_, tris) = manifest()[aid]["parts"]["Kickstand"], nodes(aid)["Kickstand"]
            self.assertAlmostEqual(turned(touching.Piece("", tris), entry, entry["limit"]).box[0][2], 0.005, delta=0.006, msg=aid)

    def test_hips_and_hands_are_where_they_belong(self):
        for aid in CLOSE:
            tris = [tri for _, part in nodes(aid).values() for tri in part]
            for name, slot in slots(aid).items():
                with self.subTest(aid, slot=name):
                    if name.startswith("Hand"):
                        self.assertLessEqual(gap(slot["position"], tris), HAND if aid != LEASH else 0.06)
                    elif name.startswith("Foot"):
                        self.assertAlmostEqual(drop(slot["position"], tris), 0.0, delta=0.003)
                    elif name == "Seat_1":
                        self.assertAlmostEqual(drop(slot["position"], tris), SEATS[aid], delta=0.015)
                        self.assertEqual(slot.get("facing", 0), 180 if "Rollator" in aid else 0)

    def test_two_feet_do_not_stand_in_each_other(self):
        for aid in CLOSE:
            feet = [slot for name, slot in slots(aid).items() if name.startswith("Foot")]
            if feet:
                (one, two), size = [foot["position"] for foot in feet], feet[0]["size"]
                self.assertTrue(any(abs(one[k] - two[k]) >= size[k] - 0.001 for k in (0, 1)), aid)

    def test_a_rider_fits_what_stands_in(self):
        """The cruiser and the hovering scooter take the places of today's bike and scooter: same hands, hips and feet, a board 3 cm higher."""
        for aid, old in STANDS_IN.items():
            self.assertEqual(set(slots(aid)), set(slots(old)))
            for name, slot in slots(aid).items():
                with self.subTest(aid, slot=name):
                    lift = 0.03 if aid == HOVER and name.startswith("Foot") else 0.0
                    for here, there in zip(slot["position"], (*slots(old)[name]["position"][:2], slots(old)[name]["position"][2] + lift)):
                        self.assertAlmostEqual(here, there, delta=0.001)
                    self.assertEqual(slot["part"], slots(old)[name]["part"])

    def test_the_cruiser_has_no_lit_lamp_behind(self):
        """A bike of the 1950s had a reflector, which shines only when something shines on it."""
        lit = {k for k, (name, _) in enumerate(palette_entries()) if name.startswith("glow")}
        lamps = [tri for colour, tri in triangles(MODELS / f"{CRUISER}.glb") if colour in lit]
        self.assertTrue(lamps)
        self.assertGreater(min(p[2] for tri in lamps for p in tri), 0.5)

    def test_the_far_ones_pass_for_the_near_ones(self):
        for aid in NEAR:
            if aid != LEASH:                        # a strap 2 cm wide covers no pixel there
                with self.subTest(aid):
                    got = farlod.compare(aid, far_id(aid))
                    self.assertGreater(got["overlap"], OVERLAP, got)
                    for name, most in LIKE.items():
                        self.assertLess(got[name], most, got)


if __name__ == "__main__":
    unittest.main()
