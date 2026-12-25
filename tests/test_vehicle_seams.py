"""A shut vehicle door shows no daylight, meets its neighbours and lies flush with them.

Rays go in from outside through a band across each upright seam of a door, at five heights, square on and 30 degrees to each side,
and must meet something within 10 cm of the door's skin. Square rays across the same seams below the belt find a door that stops
short of its frame or stands proud of the body. Seen from the side, the cab's shell (its glass counts only where glass really is)
must leave no enclosed opening between windscreen, pillars, roof, doors and sill.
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


CELL = 0.003                                        # m, the grid the side view is drawn on
SHELL = (0.6, 1.0)                                  # m from the middle: a car cab's side walls, without the mirrors (a truck's: to its tyres)
STEP = 0.002                                        # m between the square rays across a seam
RECESS = 0.012                                      # m behind the door's skin that counts as a gap
WIDEST_GAP = 0.016                                  # m, the widest shut line
PROUD = 0.006                                       # m the door may stand in front of or behind its neighbour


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


def covered(tris):
    """The cells of the side view (y, z) that some triangle covers."""
    got = set()
    for t in tris:
        (_, y0, z0), (_, y1, z1), (_, y2, z2) = t
        det = (y1 - y0) * (z2 - z0) - (y2 - y0) * (z1 - z0)
        if abs(det) < 1e-12:
            continue
        for i in range(int(min(y0, y1, y2) // CELL), int(max(y0, y1, y2) // CELL) + 1):
            y = (i + 0.5) * CELL
            for k in range(int(min(z0, z1, z2) // CELL), int(max(z0, z1, z2) // CELL) + 1):
                z = (k + 0.5) * CELL
                u = ((y - y0) * (z2 - z0) - (y2 - y0) * (z - z0)) / det
                v = ((y1 - y0) * (z - z0) - (y - y0) * (z1 - z0)) / det
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                    got.add((i, k))
    return got


def around(cell):
    i, k = cell
    return (i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)


def flood(start, free):
    """The cells of `free` reachable from `start`."""
    seen = set(start)
    todo = list(seen)
    while todo:
        for cell in around(todo.pop()):
            if cell in free and cell not in seen:
                seen.add(cell)
                todo.append(cell)
    return seen


def openings(got, low, high):
    """The groups of uncovered cells walled in all round, within the box of cells low..high."""
    free = {(i, k) for i in range(low[0], high[0] + 1) for k in range(low[1], high[1] + 1)} - got
    edge = [c for c in free if c[0] in (low[0], high[0]) or c[1] in (low[1], high[1])]
    free -= flood(edge, free)
    out = []
    while free:
        group = flood([next(iter(free))], free)
        free -= group
        out.append(group)
    return out


def slits(got, low, high):
    """The uncovered runs, two cells or wider, between covered cells along the rows low..high: daylight beside a pillar, even where
    the gap also leaks out below."""
    out = []
    for k in range(low[1], high[1] + 1):
        row = [i for i in range(low[0], high[0] + 1) if (i, k) in got]
        out.extend((a + 1, k) for a, b in zip(row, row[1:]) if b - a > 2)
    return out


def through_cab(parts, ajar):
    """[(side, y, z)] of enclosed openings in a side of the cab near its doors, seen square from the side."""
    shell = [t for role, tris in parts.items() if not role.startswith("Wheel") for t in tris]
    found = []
    outer = max([SHELL[1]] + [abs(p[0]) + 0.02 for role, tris in parts.items() if role.startswith("Wheel") for t in tris for p in t])
    for side, sign in (("L", 1), ("R", -1)):
        doors = [role for role in ("Door_F" + side, "Door_R" + side) if role in parts]
        if not doors or ajar & set(doors):
            continue
        got = covered([t for t in shell if all(SHELL[0] < sign * p[0] < outer for p in t)])
        points = [p for role in doors for t in parts[role] for p in t]
        ys, zs = [p[1] for p in points], [p[2] for p in points]
        low = int((min(ys) - 0.25) // CELL), int((min(zs) - 0.2) // CELL)
        high = int((max(ys) + 0.25) // CELL), int((max(zs) + 0.2) // CELL)
        for group in openings(got, low, high):
            y, z = min(i for i, _ in group) * CELL, min(k for _, k in group) * CELL
            near = z < max(zs) + 0.005 and max(k for _, k in group) * CELL > min(zs) - 0.008 and min(ys) - 0.05 < y < max(ys) + 0.05
            if len(group) > 1 and near:
                found.append((side, round(y, 3), round(z, 3)))
        rise = max(zs) - min(zs)
        window = slits(got, (int((min(ys) - 0.06) // CELL), int((min(zs) + 0.7 * rise) // CELL)),
                       (int(max(ys) // CELL), int((max(zs) - 0.03) // CELL)))
        found.extend((side, round(i * CELL, 3), round(k * CELL, 3)) for i, k in window)
    return found


def skin_at(tris, y, z, sign):
    """How far out from the middle the first surface is, seen square from the side."""
    hits = [t for tri in tris if (t := hit((2.0 * sign, y, z), (-sign, 0.0, 0.0), tri)) is not None]
    return 2.0 - min(hits) if hits else None


def misfit(door, every, sign):
    """[(what, height, edge)] of the seams below the belt where the door stops short of its neighbour or stands proud of it."""
    zs = [p[2] for t in door for p in t]
    found = []
    for edge, skin, z in seams(door, 1, (0, sign)):
        if z > min(zs) + 0.46 * (max(zs) - min(zs)):
            continue
        way = 1 if edge == max(p[1] for p in cut(door, z)) else -1
        near = [t for t in every if min(p[2] for p in t) <= z <= max(p[2] for p in t) and max(sign * p[0] for p in t) > 0.5]
        seen = [skin_at(near, edge + way * k * STEP, z, sign) for k in range(-8, 26)]
        back = [None if x is None else sign * skin - x for x in seen]       # how far behind the door's skin, from 16 mm inside its edge
        inside, outside = back[0], back[20]
        run = 0
        for depth in back[5:]:
            if depth is not None and depth <= RECESS:
                if run:
                    break
            else:
                run += 1
        if run * STEP > WIDEST_GAP and (back[-1] is None or back[-1] < 0.04):
            found.append(("short", round(z, 3), round(edge, 3)))
        elif inside is not None and outside is not None and outside < 0.04 and abs(inside - outside) > PROUD:
            found.append(("proud", round(z, 3), round(edge, 3)))
    return found


def model(asset):
    """One vehicle's parts by role, and the roles of the doors left hanging open."""
    roles = set(asset["parts"])
    parts = {role: [upright(t) for t in tris] for role, tris in triangles(ROOT / "site" / asset["glb"], roles).items()}
    return parts, {role for role, part in asset["parts"].items() if part.get("rest")}


def misfits(parts, ajar):
    every = [t for tris in parts.values() for t in tris]
    return [(role, *fault) for role in ("Door_FL", "Door_FR", "Door_RL", "Door_RR") if role in parts and not ajar
            for fault in misfit(parts[role], every, 1 if role.endswith("L") else -1)]


class VehicleSeams(unittest.TestCase):
    def test_doors_meet_the_body_and_lie_flush(self):
        for asset in vehicles():
            with self.subTest(asset["id"]):
                self.assertEqual(misfits(*model(asset)), [])

    def test_no_daylight_beside_pillars_or_under_doors(self):
        for asset in vehicles():
            with self.subTest(asset["id"]):
                self.assertEqual(through_cab(*model(asset)), [])

    def test_the_checks_catch_a_short_a_proud_and_a_missing_part(self):
        sedan = next(a for a in vehicles() if a["id"] == "GV_Sedan_01")
        parts, ajar = model(sedan)
        door = parts["Door_FL"]
        front, back = min(p[1] for t in door for p in t), max(p[1] for t in door for p in t)
        short = [tuple((p[0], front + (p[1] - front) * (back - front - 0.03) / (back - front), p[2]) for p in t) for t in door]
        proud = [tuple((p[0] + 0.01, p[1], p[2]) for p in t) for t in door]
        for what, changed in (("short", short), ("proud", proud)):
            with self.subTest(what):
                self.assertIn(what, [fault[1] for fault in misfits(dict(parts, Door_FL=changed), ajar)])
        with self.subTest("door window gone"):
            below = [t for t in door if max(p[2] for p in t) < 1.0]
            self.assertTrue(through_cab(dict(parts, Door_FL=below), ajar))


class VehicleDaylight(unittest.TestCase):
    def test_shut_doors_show_no_daylight(self):
        assets = vehicles()
        self.assertTrue(assets)
        for asset in assets:
            with self.subTest(asset["id"]):
                self.assertEqual(daylight(asset), [])


if __name__ == "__main__":
    unittest.main()
