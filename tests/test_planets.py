"""The Earth by day and by night and the Moon (art/scripts/planets.py), read from the built GLBs: closed surfaces, their parts, land and sea where they
belong and the triangle limits."""
import json
import math
import runpy
import struct
import unittest
from collections import Counter
from pathlib import Path

from tests.test_flush_marks import triangles

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "site" / "models"
MANIFEST = ROOT / "site" / "manifest.json"
DAY, NIGHT, MOON = "SP_Earth_Day_01", "SP_Earth_Night_01", "SP_Moon_01"
CLOUDS = "Clouds"
BANDS = (CLOUDS, "Clouds_B", "Clouds_C")
STORMS = {"Storm_N_01": (45, -155), "Storm_N_02": (19, -58), "Storm_N_03": (21, 132), "Storm_S_01": (-34, 86)}
WEATHER = {*BANDS, *STORMS}
LAND = {"Florida": (28, -81.7), "Italy": (42.5, 12.8), "Horn of Africa": (8, 47), "India": (20, 78), "Japan": (36, 138.3),
        "Great Britain": (52.5, -1.5), "Baja California": (28, -113.8), "New Zealand": (-43.7, 171), "Greenland": (72, -40),
        "Australia": (-25, 134)}
SEA = {"North Atlantic": (30, -45), "Pacific": (0, -140), "Indian Ocean": (-30, 80), "Gulf of Mexico": (25, -90),
       "Mediterranean": (34.5, 19), "Hudson Bay": (59, -86), "Arabian Sea": (15, 65), "Sea of Japan": (40, 134),
       "North Sea": (56.5, 3), "Tasman Sea": (-40, 160)}
SEA_AT, LAND_STEP = 0.9965, 0.0065    # sea faces are at SEA_AT, land at 1 m; the highest land stands LAND_STEP above the sea


def nodes(mid):
    raw = (MODELS / f"{mid}.glb").read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
    return {n.get("name") for n in doc["nodes"] if "mesh" in n}


def part(mid, name):
    """The triangles of one mesh node of a model."""
    return [t for _, t in triangles(MODELS / f"{mid}.glb", without=nodes(mid) - {name})]


def direction(lat, lon):
    """The way to a latitude and longitude in glTF axes (y north, longitude 0 towards +z)."""
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))


def lowest(tris):
    """The least distance from the center to the faces, sampled over each (a flat face sags between its corners)."""
    steps = [(i / 8, j / 8) for i in range(9) for j in range(9 - i)]
    return min(math.dist((0, 0, 0), [a[k] * u + b[k] * v + c[k] * (1 - u - v) for k in range(3)]) for a, b, c in tris for u, v in steps)


def arm_turns(tris, at):
    """For each arm of a storm mesh, how far its far end has turned about the center from its near end, seen from above (radians, negative: clockwise).
    The arms are the islands of the mesh besides the eye (the one nearest the middle); at is the storm's middle."""
    islands = []
    for t in tris:
        keys = {tuple(round(c, 4) for c in p) for p in t}
        touching = [i for i in islands if i & keys]
        for i in touching:
            keys |= i
            islands.remove(i)
        islands.append(keys)
    out = [c / math.hypot(*at) for c in at]
    east = (out[2] / math.hypot(out[0], out[2]), 0.0, -out[0] / math.hypot(out[0], out[2]))
    north = (out[1] * east[2] - out[2] * east[1], out[2] * east[0] - out[0] * east[2], out[0] * east[1] - out[1] * east[0])
    flat = [[tuple(sum((p[k] - at[k]) * axis[k] for k in range(3)) for axis in (east, north)) for p in i] for i in islands]
    arms = sorted(flat, key=lambda pts: max(math.hypot(*p) for p in pts))[1:]
    turns = []
    for pts in arms:
        pts.sort(key=lambda p: math.hypot(*p))
        angles = [math.atan2(y, x) for x, y in pts]
        steps = max(1, len(pts) // 6)
        means = [math.atan2(*(sum(f(a) for a in angles[i:i + steps]) for f in (math.sin, math.cos))) for i in range(0, len(pts), steps)]
        turns.append(sum((b - a + math.pi) % math.tau - math.pi for a, b in zip(means, means[1:])))
    return turns


def open_edges(tris):
    """Edges that are not walked once each way by the triangles around them."""
    used = Counter()
    for t in tris:
        keys = [tuple(round(c, 4) for c in p) for p in t]
        for a, b in zip(keys, keys[1:] + keys[:1]):
            used[(a, b)] += 1
    return [e for e, n in used.items() if n != 1 or used[(e[1], e[0])] != 1]


def reach(tris, lat, lon):
    """How far from the centre the surface is at a latitude and longitude (glTF axes: y north, longitude 0 towards +z)."""
    d = direction(lat, lon)
    far = 0.0
    for a, b, c in tris:
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        facing = sum(n[i] * d[i] for i in range(3))
        if facing <= 0:
            continue
        t = sum(n[i] * a[i] for i in range(3)) / facing
        w = [d[i] * t - a[i] for i in range(3)]
        uu, uv, vv = (sum(x[i] * y[i] for i in range(3)) for x, y in ((u, u), (u, v), (v, v)))
        wu, wv = sum(w[i] * u[i] for i in range(3)), sum(w[i] * v[i] for i in range(3))
        det = uu * vv - uv * uv
        s, r = (vv * wu - uv * wv) / det, (uu * wv - uv * wu) / det
        if s >= -1e-6 and r >= -1e-6 and s + r <= 1 + 1e-6:
            far = max(far, t)
    return far


def islands(tris):
    """The triangles of each piece of a mesh (pieces share no point)."""
    out = []
    for t in tris:
        keys, held = {tuple(round(c, 4) for c in p) for p in t}, [t]
        for other in [o for o in out if o[0] & keys]:
            keys |= other[0]
            held += other[1]
            out.remove(other)
        out.append((keys, held))
    return [held for _, held in out]


def apart_2d(a, b):
    """True when an edge of one of two flat triangles has all of the other on its far side."""
    for one, other in ((a, b), (b, a)):
        for k in range(3):
            (x, y), (x2, y2), (x3, y3) = one[k], one[(k + 1) % 3], one[(k + 2) % 3]
            nx, ny = y - y2, x2 - x
            inner = math.copysign(1.0, nx * (x3 - x) + ny * (y3 - y))
            if all((nx * (px - x) + ny * (py - y)) * inner <= 1e-9 for px, py in other):
                return True
    return False


def cuts(one, other):
    """True when two pieces cover the same ground, seen from the center of the globe."""
    at = [sum(p[k] for t in one for p in t) for k in range(3)]
    at = [c / math.hypot(*at) for c in at]
    b = other[0][0]
    if sum(x * y for x, y in zip(at, b)) / math.dist((0, 0, 0), b) < math.cos(math.radians(26)):
        return False
    east = (at[2] / math.hypot(at[0], at[2]), 0.0, -at[0] / math.hypot(at[0], at[2]))
    north = (at[1] * east[2] - at[2] * east[1], at[2] * east[0] - at[0] * east[2], at[0] * east[1] - at[1] * east[0])

    def flat(t):
        return [tuple(sum(x * y for x, y in zip(p, axis)) / sum(x * y for x, y in zip(p, at)) for axis in (east, north)) for p in t]

    mine = [flat(t) for t in one]
    return any(not apart_2d(a, b) for b in (flat(t) for t in other) for a in mine
               if abs((a[0][0] - a[1][0]) * (a[0][1] - a[2][1]) - (a[0][1] - a[1][1]) * (a[0][0] - a[2][0])) > 1e-7
               and abs((b[0][0] - b[1][0]) * (b[0][1] - b[2][1]) - (b[0][1] - b[1][1]) * (b[0][0] - b[2][0])) > 1e-7)


def stands_on_land(tris, lat, lon):
    """True when the outermost face at a place has all its corners above the sea (a flat face sags, so its own height does not tell)."""
    far, corners = max((reach([t], lat, lon), t) for t in tris)
    return far > 0 and min(math.dist((0, 0, 0), p) for p in corners) > (SEA_AT + 1.0) / 2


class Planets(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(nodes(DAY), {DAY, *WEATHER})
        self.assertEqual(nodes(NIGHT), {NIGHT, *WEATHER, "CityLights"})
        self.assertEqual(nodes(MOON), {MOON})

    def test_every_surface_is_closed(self):
        for mid in (DAY, NIGHT, MOON):
            for name in nodes(mid) - {"CityLights"}:              # the lights are flat dots, see below
                with self.subTest(model=mid, part=name):
                    self.assertEqual(open_edges(part(mid, name)), [])

    def test_known_places_are_land_and_sea(self):
        for mid in (DAY, NIGHT):
            body = part(mid, mid)
            for places, wanted in ((LAND, True), (SEA, False)):
                for place, at in places.items():
                    with self.subTest(model=mid, place=place):
                        self.assertEqual(stands_on_land(body, *at), wanted)

    def test_the_land_is_low(self):
        for mid in (DAY, NIGHT):
            with self.subTest(model=mid):
                radii = {round(math.dist((0, 0, 0), p), 4) for tri in part(mid, mid) for p in tri}
                self.assertAlmostEqual(min(radii), SEA_AT, delta=0.0002)
                self.assertLessEqual(max(radii) - min(radii), LAND_STEP)

    def test_storms_are_small(self):
        for name, (lat, lon) in STORMS.items():
            d = direction(lat, lon)
            far = max(math.degrees(math.acos(min(1.0, sum(a * b for a, b in zip(d, p)) / math.dist((0, 0, 0), p)))) for t in part(DAY, name) for p in t)
            with self.subTest(storm=name):
                self.assertGreaterEqual(far, 3.0)
                self.assertLessEqual(far, 5.2)

    def test_city_lights_are_small_flat_round_dots(self):
        dots = []
        for t in part(NIGHT, "CityLights"):
            keys = {tuple(round(c, 5) for c in p) for p in t}
            for other in [d for d in dots if d & keys]:
                keys |= other
                dots.remove(other)
            dots.append(keys)
        self.assertGreater(len(dots), 420)
        for dot in dots:
            corners = list(dot)
            middle = [sum(c[k] for c in corners) / len(corners) for k in range(3)]
            self.assertGreaterEqual(len(corners), 6)
            across = 2 * max(math.dist(middle, c) for c in corners)
            self.assertTrue(0.0019 <= across <= 0.0072, across)
            up = [m / math.hypot(*middle) for m in middle]
            heights = [sum((c[k] - middle[k]) * up[k] for k in range(3)) for c in corners]
            self.assertLess(max(heights) - min(heights), 0.0012)          # flat: it lies on its face of the ground

    def test_cloud_patches_of_a_set_keep_apart(self):
        for mid in (DAY, NIGHT):
            for name in BANDS:
                patches = islands(part(mid, name))
                cut = sum(cuts(a, b) for i, a in enumerate(patches) for b in patches[i + 1:])
                with self.subTest(model=mid, part=name):
                    self.assertEqual(cut, 0)

    def test_clouds_clear_the_land(self):
        for mid in (DAY, NIGHT):
            for name in BANDS:
                self.assertGreater(lowest(part(mid, name)), 1.009)          # the mountains stand 1.002 m out

    def test_storms_ride_above_every_band(self):
        """Apart in distance from the center, so nothing cuts at any turn of the bands or the storms."""
        for mid in (DAY, NIGHT):
            top = max(math.dist((0, 0, 0), p) for name in BANDS for t in part(mid, name) for p in t)
            for name in STORMS:
                with self.subTest(model=mid, storm=name):
                    self.assertGreater(lowest(part(mid, name)), top)

    def test_each_storm_turns_on_its_own_outward_axis(self):
        for mid in (DAY, NIGHT):
            raw = (MODELS / f"{mid}.glb").read_bytes()
            doc = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
            found = {n["name"]: n for n in doc["nodes"] if n.get("name") in STORMS}
            entry = next(a for a in json.loads(MANIFEST.read_text(encoding="utf-8"))["assets"] if a["id"] == mid)
            for name, (lat, lon) in STORMS.items():
                with self.subTest(model=mid, storm=name):
                    x, y, z, w = found[name]["rotation"]
                    up = (2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x))      # the node's own +Y: Blender's +Z
                    at = found[name]["translation"]
                    for k, want in enumerate(direction(lat, lon)):
                        self.assertAlmostEqual(up[k], want, places=3)
                        self.assertAlmostEqual(at[k] / math.hypot(*at), want, places=3)
                    self.assertEqual(entry["parts"][name]["kind"], "spin")
                    self.assertAlmostEqual(entry["parts"][name]["axis"][1], 1 if lat > 0 else -1)
            groups = {g["name"]: g for g in entry["options"]}
            self.assertEqual([c["node"] for c in groups[CLOUDS]["choices"]], list(BANDS))
            self.assertEqual((groups[CLOUDS]["default"], groups[CLOUDS]["none"], groups["Storms"]["default"]), ("A", "None", "On"))
            storms = groups["Storms"]["choices"][0]
            self.assertEqual(set(STORMS), {storms["node"], *storms["with"]})

    def test_storms_wind_the_way_real_ones_do(self):
        places = runpy.run_path(str(ROOT / "art" / "scripts" / "planet_places.py"))
        for lat, lon, radius, turn in places["CYCLONES"]:
            for spine in places["cyclone"]((lat, lon), radius, turn):
                east = [(lo - lon) * math.cos(math.radians(lat)) for _, lo, _ in spine]
                north = [la - lat for la, _, _ in spine]
                # the sign of each step round the eye, seen from above: negative is clockwise
                steps = [x * ny - y * nx for x, y, nx, ny in zip(east, north, east[1:], north[1:])]
                with self.subTest(storm=(lat, lon)):
                    self.assertTrue(all((s < 0) == (lat > 0) for s in steps))

    def test_the_built_storms_wind_the_way_real_ones_do(self):
        for mid in (DAY, NIGHT):
            for name, (lat, lon) in STORMS.items():
                turns = arm_turns(part(mid, name), [c * 1.024 for c in direction(lat, lon)])
                with self.subTest(model=mid, storm=name):
                    self.assertEqual(len(turns), 2)
                    for turn in turns:
                        self.assertGreater(-turn if lat > 0 else turn, math.pi / 2)

    def test_sizes_and_triangle_limits(self):
        for mid in (DAY, NIGHT):
            total = len(triangles(MODELS / f"{mid}.glb", without=set(BANDS[1:])))      # what is shown at once
            self.assertGreaterEqual(total, 3000, mid)
            self.assertLessEqual(total, 7350 if mid == NIGHT else 6300, mid)      # the weather and the lights are many
        moon = triangles(MODELS / f"{MOON}.glb")
        self.assertLessEqual(len(moon), 2500)
        radius = max(math.dist((0, 0, 0), p) for _, t in moon for p in t)
        self.assertAlmostEqual(radius, 0.277, delta=0.008)


if __name__ == "__main__":
    unittest.main()
