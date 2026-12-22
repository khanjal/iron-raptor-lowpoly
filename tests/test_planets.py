"""The Earth by day and by night and the Moon (art/scripts/planets.py), read from the built GLBs: closed surfaces, their parts, land and sea where they
belong and the triangle limits."""
import json
import math
import struct
import unittest
from collections import Counter
from pathlib import Path

from tests.test_flush_marks import triangles

MODELS = Path(__file__).resolve().parent.parent / "site" / "models"
DAY, NIGHT, MOON = "SP_Earth_Day_01", "SP_Earth_Night_01", "SP_Moon_01"
CLOUDS = "Clouds"
LAND = {"Florida": (28, -81.7), "Italy": (42.5, 12.8), "Horn of Africa": (8, 47), "India": (20, 78), "Japan": (36, 138.3),
        "Great Britain": (52.5, -1.5), "Baja California": (28, -113.8), "New Zealand": (-43.7, 171), "Greenland": (72, -40),
        "Australia": (-25, 134)}
SEA = {"North Atlantic": (30, -45), "Pacific": (0, -140), "Indian Ocean": (-30, 80), "Gulf of Mexico": (25, -90),
       "Mediterranean": (34.5, 19), "Hudson Bay": (59, -86), "Arabian Sea": (15, 65), "Sea of Japan": (40, 134),
       "North Sea": (56.5, 3), "Tasman Sea": (-40, 160)}
LAND_FROM = 0.99            # sea faces are at 0.986 m, land at 1 m; a flat face sags a little below both


def nodes(mid):
    raw = (MODELS / f"{mid}.glb").read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
    return {n.get("name") for n in doc["nodes"] if "mesh" in n}


def part(mid, name):
    """The triangles of one mesh node of a model."""
    return [t for _, t in triangles(MODELS / f"{mid}.glb", without=nodes(mid) - {name})]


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
    la, lo = math.radians(lat), math.radians(lon)
    d = (math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))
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


class Planets(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(nodes(DAY), {DAY, CLOUDS})
        self.assertEqual(nodes(NIGHT), {NIGHT, CLOUDS, "CityLights"})
        self.assertEqual(nodes(MOON), {MOON})

    def test_every_surface_is_closed(self):
        for mid in (DAY, NIGHT, MOON):
            for name in nodes(mid):
                with self.subTest(model=mid, part=name):
                    self.assertEqual(open_edges(part(mid, name)), [])

    def test_known_places_are_land_and_sea(self):
        for mid in (DAY, NIGHT):
            body = part(mid, mid)
            for places, wanted in ((LAND, True), (SEA, False)):
                for place, at in places.items():
                    with self.subTest(model=mid, place=place):
                        self.assertEqual(reach(body, *at) > LAND_FROM, wanted)

    def test_clouds_clear_the_land(self):
        for mid in (DAY, NIGHT):
            lowest = min(math.dist((0, 0, 0), p) for t in part(mid, CLOUDS) for p in t)
            self.assertGreater(lowest, 1.012)

    def test_sizes_and_triangle_limits(self):
        for mid in (DAY, NIGHT):
            total = len(triangles(MODELS / f"{mid}.glb"))
            self.assertTrue(3000 <= total <= 5000, f"{mid} has {total} triangles")
        moon = triangles(MODELS / f"{MOON}.glb")
        self.assertLessEqual(len(moon), 2500)
        radius = max(math.dist((0, 0, 0), p) for _, t in moon for p in t)
        self.assertAlmostEqual(radius, 0.277, delta=0.008)


if __name__ == "__main__":
    unittest.main()
