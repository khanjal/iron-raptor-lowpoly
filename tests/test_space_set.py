"""The space set (art/scripts/space_set.py), read from the built GLBs: every thing is there, at its size and within its triangle limit, with its
moving parts and lamps as nodes of the right names on the right sides, and every part swinging through its travel without entering the body."""
import json
import math
import struct
import unittest
from pathlib import Path

from tests.test_flush_marks import paints, triangles

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
STATION, SATELLITE = "SP_Station_01", "SP_Satellite_01"
PROBE, SPUTNIK = "SP_Probe_Voyager_01", "SP_Satellite_Sputnik_01"
HUBBLE, WEBB, CAR = "SP_Telescope_Hubble_01", "SP_Telescope_Webb_01", "SP_CarAstronaut_01"
ROVER, ASTRONAUT = "SP_Rover_01", "SP_Astronaut_01"
PLANETS = {"SP_Earth_Day_01", "SP_Earth_Night_01", "SP_Moon_01"}
ASSETS = {a["id"]: a for a in json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
          if a["id"].startswith("SP_") and a["id"] not in PLANETS}
LAMPS = {STATION: {"Lamp_Port", "Lamp_Starboard"}, SATELLITE: {"Lamp_Blink"}, CAR: {"Lamp_Head_L", "Lamp_Head_R"}}
MOVES = {HUBBLE: {"Door", "Panel_L", "Panel_R", "Dish_1", "Dish_2"}, SATELLITE: {"Panel_L", "Panel_R", "Dish"},
         WEBB: {"Sunshield", "SecondMirror"}, PROBE: {"Dish", "RecordDisc", "Boom"},
         SPUTNIK: {f"Aerial_{k}" for k in range(1, 5)},
         STATION: {f"Array_{k}{end}" for k in range(1, 5) for end in "AB"} | {"Radiator_1", "Radiator_2"},
         ROVER: {"Head", "Dish"}, ASTRONAUT: {"Arm_R"}, "SP_CowBubble_01": {"Cow"}}
# the longest side in meters, from the brief (docs/assets/briefs/space-set.md)
SIZES = {HUBBLE: 20.7, WEBB: 21.2, PROBE: 18.2, SPUTNIK: 2.72, STATION: 109, ROVER: 3.0, SATELLITE: 14.1, "SP_Rock_01": 1.75,
         "SP_Rock_02": 6.2, "SP_Rock_03": 9.8, "SP_RockCluster_01": 6.6, "SP_Junk_Panel_01": 2.47, "SP_Junk_Bolt_01": 0.15,
         "SP_Junk_Tank_01": 1.96, "SP_RocketStage_01": 12.7, "SP_Glove_01": 0.365, ASTRONAUT: 2.08, CAR: 4.12, "SP_CowBubble_01": 3.24,
         "SP_Comet_01": 19.1, "SP_Duck_01": 0.112}
# nodes whose size the brief gives: (width, height, depth) as the GLB lies, None where the brief says nothing
PART_SIZES = {(HUBBLE, HUBBLE): (None, None, 13.45), (HUBBLE, "Door"): (3.1, None, None),
              (HUBBLE, "Panel_L"): (None, None, 2.45), (HUBBLE, "Panel_R"): (None, None, 2.45),
              (HUBBLE, "Dish_1"): (1.3, None, None), (HUBBLE, "Dish_2"): (1.3, None, None),
              (PROBE, "Dish"): (3.66, 3.66, None), (PROBE, "RecordDisc"): (0.3, None, 0.3), (PROBE, "Boom"): (13.3, None, None),
              (ROVER, ROVER): (2.73, None, 3.0), (WEBB, "Sunshield"): (14.2, None, 21.2),
              (STATION, "Array_1A"): (None, None, 35.75), (SATELLITE, "Panel_L"): (None, None, 1.8)}
WHOLE_SIZES = {ROVER: (2.73, 2.2, 3.0)}
# their origin is where they turn, not their middle: the probe's dish, the ball, the flat part of the bent panel
OFF_CENTER = {PROBE, SPUTNIK, "SP_Junk_Panel_01"}
STEPS = 6


def document(mid):
    raw = (SITE / "models" / f"{mid}.glb").read_bytes()
    return json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])


def nodes(mid):
    return {n["name"] for n in document(mid)["nodes"] if "mesh" in n}


def node_triangles(mid, name):
    """The triangles of one node of a model."""
    return triangles(SITE / "models" / f"{mid}.glb", without=nodes(mid) - {name})


def columns(tris):
    return list(zip(*(p for _, corners in tris for p in corners)))


def extents(tris):
    return [max(c) - min(c) for c in columns(tris)]


def centre(tris):
    return [(max(c) + min(c)) / 2 for c in columns(tris)]


def off_middle(mid):
    """How far the middle of a model is from its origin, along the axis where that is most."""
    return max(abs(v) for v in centre(triangles(SITE / "models" / f"{mid}.glb")))


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def crossing(p, q, tri):
    """Where the segment pq goes through the triangle, or None."""
    a, b, c = tri
    way, e1, e2 = sub(q, p), sub(b, a), sub(c, a)
    n = cross(way, e2)
    det = dot(e1, n)
    if abs(det) < 1e-12:
        return None
    s = sub(p, a)
    u = dot(s, n) / det
    m = cross(s, e1)
    v = dot(way, m) / det
    t = dot(e2, m) / det
    if u < 0 or v < 0 or u + v > 1 or not 0.001 < t < 0.999:
        return None
    return tuple(p[i] + way[i] * t for i in range(3))


def box(tri):
    return [(min(c), max(c)) for c in zip(*tri)]


def meet(a, b):
    return all(a[i][0] <= b[i][1] and b[i][0] <= a[i][1] for i in range(3))


def contacts(part, body):
    """The points where the edges of either go through a face of the other; `body` is [(triangle, box)]."""
    out = []
    whole = box([p for tri in part for p in tri])
    near = [(t, b) for t, b in body if meet(whole, b)]
    for tri in part:
        mine = box(tri)
        for other, theirs in near:
            if meet(mine, theirs):
                hits = [crossing(tri[i - 1], tri[i], other) for i in range(3)] + [crossing(other[i - 1], other[i], tri) for i in range(3)]
                out += [h for h in hits if h]
    return out


def turned(point, pivot, axis, degrees):
    """`point` turned about the line through `pivot` along `axis`."""
    k = [v / math.hypot(*axis) for v in axis]
    v = sub(point, pivot)
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    side, along = cross(k, v), dot(k, v) * (1 - c)
    return tuple(pivot[i] + v[i] * c + side[i] * s + k[i] * along for i in range(3))


def from_axis(point, pivot, axis):
    return math.hypot(*cross(sub(point, pivot), axis)) / math.hypot(*axis)


def entries(mid, role):
    """The angles of a part's travel at which it goes into the body: anywhere farther from its axis than its joint at rest reaches."""
    spec = ASSETS[mid]["parts"][role]
    part = [tri for _, tri in node_triangles(mid, role)]
    body = [(tri, box(tri)) for _, tri in triangles(SITE / "models" / f"{mid}.glb", without={role})]
    pivot, axis = spec["pivot"], spec["axis"]
    joint = max((from_axis(p, pivot, axis) for p in contacts(part, body)), default=0.0) + 0.02 * SIZES[mid]
    bad = []
    for step in range(1, STEPS + 1):
        angle = spec["limit"] * step / STEPS
        moved = [tuple(turned(p, pivot, axis, angle) for p in tri) for tri in part]
        if any(from_axis(p, pivot, axis) > joint for p in contacts(moved, body)):
            bad.append(round(angle))
    return bad


class SpaceSet(unittest.TestCase):
    def test_all_are_there(self):
        self.assertEqual(21, len(ASSETS))

    def test_triangle_limits(self):
        for mid in ASSETS:
            with self.subTest(model=mid):
                self.assertLessEqual(len(triangles(SITE / "models" / f"{mid}.glb")), 3000 if mid == STATION else 1200)

    def test_the_glb_has_these_nodes_and_no_others(self):
        for mid in ASSETS:
            with self.subTest(model=mid):
                self.assertEqual({mid} | MOVES.get(mid, set()) | LAMPS.get(mid, set()), nodes(mid))

    def test_left_is_plus_x_and_right_is_minus_x(self):
        for mid in ASSETS:
            for name in nodes(mid):
                sign = 1 if name.endswith(("_L", "_Port")) else -1 if name.endswith(("_R", "_Starboard")) else 0
                if sign:
                    with self.subTest(model=mid, node=name):
                        self.assertGreater(sign * centre(node_triangles(mid, name))[0], 0.2)

    def test_the_port_lamp_is_red(self):
        red = [n for n, _ in paints.palette_entries()].index("glow_red")
        self.assertIn(red, {swatch for swatch, _ in node_triangles(STATION, "Lamp_Port")})
        self.assertNotIn(red, {swatch for swatch, _ in node_triangles(STATION, "Lamp_Starboard")})

    def test_the_arm_turns_at_the_shoulder(self):
        self.assertLess(abs(ASSETS[ASTRONAUT]["parts"]["Arm_R"]["pivot"][0]), 0.3)

    def test_sizes_are_the_briefs(self):
        for mid, asset in ASSETS.items():
            with self.subTest(model=mid):
                self.assertAlmostEqual(1.0, max(asset["size"]) / SIZES[mid], delta=0.03)
        for mid, wanted in WHOLE_SIZES.items():
            for got, want in zip(ASSETS[mid]["size"], wanted):
                with self.subTest(model=mid, side=want):
                    self.assertAlmostEqual(1.0, got / want, delta=0.03)

    def test_each_part_is_the_briefs_size(self):
        for (mid, name), wanted in PART_SIZES.items():
            for axis, got, want in zip("xyz", extents(node_triangles(mid, name)), wanted):
                if want:
                    with self.subTest(model=mid, node=name, axis=axis):
                        self.assertAlmostEqual(1.0, got / want, delta=0.03)

    def test_no_part_swings_into_the_body(self):
        for mid, asset in ASSETS.items():
            for role in asset.get("parts", {}):
                with self.subTest(model=mid, part=role):
                    self.assertEqual([], entries(mid, role))

    def test_the_hubble_door_shuts_on_the_mouth(self):
        spec = ASSETS[HUBBLE]["parts"]["Door"]
        shut = [(s, tuple(turned(p, spec["pivot"], spec["axis"], spec["limit"]) for p in tri)) for s, tri in node_triangles(HUBBLE, "Door")]
        x, y, z = centre(shut)
        self.assertLess(math.hypot(x, y), 0.15)          # over the middle of the mouth, which is at the front (+Z here)
        self.assertGreater(z, 6.8)
        self.assertLess(extents(shut)[2], 0.2)

    def test_the_origin_is_near_the_middle(self):
        for mid, asset in ASSETS.items():
            with self.subTest(model=mid):
                self.assertEqual(mid in OFF_CENTER, off_middle(mid) > 0.15 * max(asset["size"]))


if __name__ == "__main__":
    unittest.main()
