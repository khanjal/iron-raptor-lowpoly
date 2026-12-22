"""A shut vehicle door shows no daylight: behind every seam there is a jamb, a return or a neighbour.

Rays go in from outside through a band across each upright seam of a door, at five heights, square on and 30 degrees to each side,
and must meet something within 10 cm of the door's skin.
"""
import json
import unittest

from tests.test_furniture_hinges import ROOT, triangles

DEPTH = 0.10                                        # m behind the skin in which a seam must be closed
BAND = [k * 0.003 for k in range(-4, 5)]            # m across the seam
SLANTS = (-0.58, 0.0, 0.58)                         # sideways run per metre of depth
HEIGHTS = (0.08, 0.25, 0.42, 0.6, 0.8)              # shares of the door's height
SIDE_DOORS = ("Door_FL", "Door_FR", "Door_RL", "Door_RR", "SideDoor")
REAR_DOORS = ("RearDoor_L", "RearDoor_R")


def vehicles_all():
    """The road vehicles, which all have a driver's seat (the cruiser spaceship and the ships are other work)."""
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return [a for a in manifest["assets"] if a["id"].startswith("GV_")]


def vehicles():
    return [a for a in vehicles_all() if set(a.get("parts") or {}) & set(SIDE_DOORS + REAR_DOORS)]


def upright(tri):
    """glTF's (x, y up, z) back to Blender's (x, y back, z up)."""
    return tuple((p[0], -p[2], p[1]) for p in tri)


def cut(tris, z):
    """The points where the triangles' edges cross the height z."""
    out = []
    for a, b, c in tris:
        for p, q in ((a, b), (b, c), (c, a)):
            if (p[2] - z) * (q[2] - z) < 0:
                t = (z - p[2]) / (q[2] - p[2])
                out.append(tuple(p[i] + t * (q[i] - p[i]) for i in range(3)))
    return out


def minus(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def hit(origin, way, tri):
    """How far along the ray the triangle is, or None."""
    a, b, c = tri
    e1, e2 = minus(b, a), minus(c, a)
    p = cross(way, e2)
    det = dot(e1, p)
    if abs(det) < 1e-12:
        return None
    s = minus(origin, a)
    u = dot(s, p) / det
    q = cross(s, e1)
    v = dot(way, q) / det
    if u < -1e-6 or v < -1e-6 or u + v > 1 + 1e-6:
        return None
    t = dot(e2, q) / det
    return t if t > 0 else None


def seams(door, across, out):
    """(the seam's place along the axis `across`, the skin's place along `out[0]`, height) for both upright edges at each height.

    out is (axis, sign): the direction the door faces."""
    axis, sign = out
    zs = [p[2] for t in door for p in t]
    for share in HEIGHTS:
        z = min(zs) + share * (max(zs) - min(zs))
        points = cut(door, z)
        if not points:
            continue
        for edge in (min(p[across] for p in points), max(p[across] for p in points)):
            skin = max(sign * p[axis] for p in points if abs(p[across] - edge) < 0.06)
            yield edge, sign * skin, z


def is_open(near, across, out, seam):
    """Whether some ray through the seam meets nothing within DEPTH of the skin."""
    axis, sign = out
    edge, skin, z = seam
    corner = across == 0 and abs(edge) > 0.5        # a rear door's hinge edge: a ray slanting outwards leaves past the corner, into nothing
    for offset in BAND:
        for slant in (t for t in SLANTS if not (corner and t * edge > 0)):
            through = [0.0, 0.0, z]
            through[across], through[axis] = edge + offset, skin
            way = [0.0, 0.0, 0.0]
            way[axis], way[across] = -sign, slant
            start = tuple(through[i] - 0.05 * way[i] for i in range(3))
            reach = 0.05 + DEPTH
            if not any((t := hit(start, way, tri)) is not None and t <= reach for tri in near):
                return offset, slant
    return None


def daylight(asset):
    """[(door, seam height, edge)] of the seams of one vehicle that can be seen through."""
    roles = set(asset["parts"])
    parts = {role: [upright(t) for t in tris] for role, tris in triangles(ROOT / "site" / asset["glb"], roles).items()}
    every = [t for tris in parts.values() for t in tris]
    found = []
    ajar = {role for role, part in asset["parts"].items() if part.get("rest")}      # a wreck's doors left hanging open
    for role in sorted(roles & set(SIDE_DOORS + REAR_DOORS) - ajar):
        door = parts[role]
        middle = [sum(p[i] for t in door for p in t) / (3 * len(door)) for i in range(2)]
        across, out = (1, (0, 1 if middle[0] > 0 else -1)) if role in SIDE_DOORS else (0, (1, 1))
        for seam in seams(door, across, out):
            near = [t for t in every if min(p[2] for p in t) <= seam[2] <= max(p[2] for p in t)
                    and min(p[across] for p in t) <= seam[0] + 0.12 and max(p[across] for p in t) >= seam[0] - 0.12]
            if is_open(near, across, out, seam):
                found.append((role, round(seam[2], 3), round(seam[0], 3)))
    return found


class VehicleSeams(unittest.TestCase):
    def test_shut_doors_show_no_daylight(self):
        assets = vehicles()
        self.assertTrue(assets)
        for asset in assets:
            with self.subTest(asset["id"]):
                self.assertEqual(daylight(asset), [])


if __name__ == "__main__":
    unittest.main()
