"""A shut vehicle door shows no daylight, meets its neighbours and lies flush with them.

Rays go in from outside through a band across each upright seam of a door, at five heights, square on and 30 degrees to each side,
and must meet something within 10 cm of the door's skin. Square rays across the same seams below the belt find a door that stops
short of its frame or stands proud of the body. Seen from the side, the cab's shell (its glass counts only where glass really is)
must leave no enclosed opening between windscreen, pillars, roof, doors and sill.
"""
import functools
import json
import math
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
SHIFT = 1 << 12                                     # the side view's cell i is bit i + SHIFT of its row
MARGIN = 1e-4                                       # m round a ray's box, more than hit()'s tolerance lets a triangle reach past its own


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


def boxed(tris):
    """[(the box round the triangle: low x, y, z, high x, y, z, the triangle)]."""
    return [(tuple(map(min, *t)) + tuple(map(max, *t)), t) for t in tris]


def within(boxes, low, high):
    """Of boxed(), those whose box meets the box low..high: no ray inside that box can hit another."""
    x0, y0, z0 = (v - MARGIN for v in low)
    x1, y1, z1 = (v + MARGIN for v in high)
    return [entry for entry in boxes if (b := entry[0])[0] <= x1 and b[3] >= x0 and b[1] <= y1 and b[4] >= y0 and b[2] <= z1 and b[5] >= z0]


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
    """Whether some ray through the seam meets nothing within DEPTH of the skin. near: boxed() triangles."""
    axis, sign = out
    edge, skin, z = seam
    corner = across == 0 and abs(edge) > 0.5        # a rear door's hinge edge: a ray slanting outwards leaves past the corner, into nothing
    reach = 0.05 + DEPTH
    rays = []
    for offset in BAND:
        for slant in (t for t in SLANTS if not (corner and t * edge > 0)):
            through = [0.0, 0.0, z]
            through[across], through[axis] = edge + offset, skin
            way = [0.0, 0.0, 0.0]
            way[axis], way[across] = -sign, slant
            start = tuple(through[i] - 0.05 * way[i] for i in range(3))
            end = tuple(start[i] + reach * way[i] for i in range(3))
            rays.append((offset, slant, start, way, tuple(map(min, start, end)), tuple(map(max, start, end))))
    close = within(near, tuple(map(min, *(r[4] for r in rays))), tuple(map(max, *(r[5] for r in rays))))
    for offset, slant, start, way, low, high in rays:
        if not any((t := hit(start, way, tri)) is not None and t <= reach for _, tri in within(close, low, high)):
            return offset, slant
    return None


def daylight(asset):
    """[(door, seam height, edge)] of the seams of one vehicle that can be seen through."""
    roles = set(asset["parts"])
    parts, ajar = model(asset)          # ajar: a wreck's doors left hanging open
    every = boxed([t for tris in parts.values() for t in tris])
    found = []
    for role in sorted(roles & set(SIDE_DOORS + REAR_DOORS) - ajar):
        door = parts[role]
        middle = [sum(p[i] for t in door for p in t) / (3 * len(door)) for i in range(2)]
        across, out = (1, (0, 1 if middle[0] > 0 else -1)) if role in SIDE_DOORS else (0, (1, 1))
        for seam in seams(door, across, out):
            near = [(b, t) for b, t in every if b[2] <= seam[2] <= b[5] and b[across] <= seam[0] + 0.12 and b[across + 3] >= seam[0] - 0.12]
            if is_open(near, across, out, seam):
                found.append((role, round(seam[2], 3), round(seam[0], 3)))
    return found


def in_triangle(corners, det, i, z):
    """Whether the middle of cell i, at the height z, is in the triangle of the side view with the corners ((y, z), ...)."""
    (y0, z0), (y1, z1), (y2, z2) = corners
    y = (i + 0.5) * CELL
    u = ((y - y0) * (z2 - z0) - (y2 - y0) * (z - z0)) / det
    v = ((y1 - y0) * (z - z0) - (y - y0) * (z1 - z0)) / det
    return u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6


def row_span(corners, det, z, first, last):
    """(first, last) cell of the row at the height z inside the triangle, among the cells first..last; None if there is none."""
    (y0, z0), (y1, z1), (y2, z2) = corners
    # along the row u, v and 1 - u - v are straight lines in y: each leaves a half line, their overlap is the run of cells
    au, av = (z2 - z0) / det, -(z1 - z0) / det
    bu = (-y0 * (z2 - z0) - (y2 - y0) * (z - z0)) / det
    bv = ((y1 - y0) * (z - z0) + y0 * (z1 - z0)) / det
    low, high = -math.inf, math.inf
    for a, b in ((au, bu + 1e-6), (av, bv + 1e-6), (-au - av, 1 + 1e-6 - bu - bv)):
        if a > 0:
            low = max(low, -b / a)
        elif a < 0:
            high = min(high, -b / a)
    start = max(first, math.floor(max(low / CELL, first - 2.0) - 0.5) - 1)          # a cell to spare at each end, then asked cell by cell
    end = min(last, math.ceil(min(high / CELL, last + 2.0) - 0.5) + 1)
    while start <= end and not in_triangle(corners, det, start, z):
        start += 1
    while end >= start and not in_triangle(corners, det, end, z):
        end -= 1
    return (start, end) if start <= end else None


def covered(tris):
    """{row k: the cells i of the side view (y, z) that some triangle covers, as bits i + SHIFT}."""
    got = {}
    for t in tris:
        corners = tuple((p[1], p[2]) for p in t)
        (y0, z0), (y1, z1), (y2, z2) = corners
        det = (y1 - y0) * (z2 - z0) - (y2 - y0) * (z1 - z0)
        if abs(det) < 1e-12:
            continue
        first, last = int(min(y0, y1, y2) // CELL), int(max(y0, y1, y2) // CELL)
        for k in range(int(min(z0, z1, z2) // CELL), int(max(z0, z1, z2) // CELL) + 1):
            span = row_span(corners, det, (k + 0.5) * CELL, first, last)
            if span:
                got[k] = got.get(k, 0) | ((1 << span[1] - span[0] + 1) - 1) << span[0] + SHIFT
    return got


def runs(bits):
    """(first, last) cell of each unbroken run of bits, in order."""
    while bits:
        lowest = bits & -bits
        run = bits & ~(bits + lowest)
        yield lowest.bit_length() - 1 - SHIFT, run.bit_length() - 1 - SHIFT
        bits ^= run


def openings(got, low, high):
    """The groups of uncovered cells walled in all round (joined edge to edge), within the box of cells low..high:
    [(cells, least i, least k, greatest k)]."""
    box = ((1 << high[0] - low[0] + 1) - 1) << low[0] + SHIFT
    spans, parent, above = [], [], []

    def find(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    for k in range(low[1], high[1] + 1):
        here = []
        for a, b in runs(box & ~got.get(k, 0)):
            n = len(spans)
            spans.append((a, b, k))
            parent.append(n)
            here.append(n)
            for m in above:
                if spans[m][0] <= b and spans[m][1] >= a:
                    parent[find(m)] = find(n)
        above = here
    groups = {}
    for n, span in enumerate(spans):
        groups.setdefault(find(n), []).append(span)
    return [(sum(b - a + 1 for a, b, _ in group), min(a for a, _, _ in group), min(k for _, _, k in group), max(k for _, _, k in group))
            for group in groups.values()
            if not any(a == low[0] or b == high[0] or k in (low[1], high[1]) for a, b, k in group)]


def slits(got, low, high):
    """The uncovered runs, two cells or wider, between covered cells along the rows low..high: daylight beside a pillar, even where
    the gap also leaks out below."""
    box = ((1 << high[0] - low[0] + 1) - 1) << low[0] + SHIFT
    out = []
    for k in range(low[1], high[1] + 1):
        row = list(runs(got.get(k, 0) & box))
        out.extend((b + 1, k) for (_, b), (a, _) in zip(row, row[1:]) if a - b > 2)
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
        for cells, i, k, top in openings(got, low, high):
            y, z = i * CELL, k * CELL
            near = z < max(zs) + 0.005 and top * CELL > min(zs) - 0.008 and min(ys) - 0.05 < y < max(ys) + 0.05
            if cells > 1 and near:
                found.append((side, round(y, 3), round(z, 3)))
        rise = max(zs) - min(zs)
        window = slits(got, (int((min(ys) - 0.06) // CELL), int((min(zs) + 0.7 * rise) // CELL)),
                       (int(max(ys) // CELL), int((max(zs) - 0.03) // CELL)))
        found.extend((side, round(i * CELL, 3), round(k * CELL, 3)) for i, k in window)
    return found


def skin_at(tris, y, z, sign):
    """How far out from the middle the first surface is, seen square from the side. tris: boxed()."""
    y0, y1, z0, z1 = y - MARGIN, y + MARGIN, z - MARGIN, z + MARGIN
    hits = [t for b, tri in tris if b[1] <= y1 and b[4] >= y0 and b[2] <= z1 and b[5] >= z0
            and (t := hit((2.0 * sign, y, z), (-sign, 0.0, 0.0), tri)) is not None]
    return 2.0 - min(hits) if hits else None


def misfit(door, every, sign):
    """[(what, height, edge)] of the seams below the belt where the door stops short of its neighbour or stands proud of it."""
    zs = [p[2] for t in door for p in t]
    found = []
    for edge, skin, z in seams(door, 1, (0, sign)):
        if z > min(zs) + 0.46 * (max(zs) - min(zs)):
            continue
        way = 1 if edge == max(p[1] for p in cut(door, z)) else -1
        near = [(b, t) for b, t in every if b[2] <= z <= b[5] and max(sign * p[0] for p in t) > 0.5]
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
    """One vehicle's parts by role, and the roles of the doors left hanging open. Read once, however many tests ask: not to be changed."""
    parts = read_parts(asset["glb"], tuple(sorted(asset["parts"])))
    return parts, {role for role, part in asset["parts"].items() if part.get("rest")}


@functools.lru_cache(maxsize=None)
def read_parts(glb, roles):
    return {role: [upright(t) for t in tris] for role, tris in triangles(ROOT / "site" / glb, set(roles)).items()}


def misfits(parts, ajar):
    every = boxed([t for tris in parts.values() for t in tris])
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
