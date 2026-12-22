"""A person walking through a model's triangles: columns on a grid, what they hold as bits of height, and a flood from floor to floor.

Positions are in Blender space (X right, Y back, Z up), metres. A person is SIZE wide and TALL high and steps up or down STEP at most; what is
lower than KNEE above their feet does not stop them (a step), what is between KNEE and their head does.
"""
import bisect
import copy
import math

CELL = 0.1
BIN = 0.05
SIZE = 0.6
TALL = 1.8
STEP = 0.2
KNEE = 0.4
FLAT = 0.7                # a face turned up this far is one to stand on


def _clip(poly, axis, bound, keep_above):
    if not poly:
        return []
    values = [p[axis] for p in poly]
    low, high = min(values), max(values)
    if low >= bound:                                    # wholly on one side: nothing to cut
        return poly if keep_above else []
    if high < bound:
        return [] if keep_above else poly
    out = []
    for i, q in enumerate(poly):
        p = poly[i - 1]
        inside, before = (q[axis] >= bound) == keep_above, (p[axis] >= bound) == keep_above
        if inside != before:
            f = (bound - p[axis]) / (q[axis] - p[axis])
            out.append(tuple(p[n] + (q[n] - p[n]) * f for n in range(3)))
        if inside:
            out.append(q)
    return out


def _normal(tri):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    n = ((by - ay) * (cz - az) - (bz - az) * (cy - ay), (bz - az) * (cx - ax) - (bx - ax) * (cz - az), (bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length > 1e-12 else None


def _inside(tri, x, y):
    signs = []
    for i in range(3):
        (px, py, _), (qx, qy, _) = tri[i - 1], tri[i]
        signs.append((qx - px) * (y - py) - (qy - py) * (x - px))
    return min(signs) >= -1e-9 or max(signs) <= 1e-9


def _bits(low, high):
    """The bits of the height bins between two heights (heights from -1 m up)."""
    first, last = int((low + 1.0) / BIN), int((high + 1.0) / BIN)
    return ((1 << (last - first + 1)) - 1) << first


class Grid:
    """What never moves is added once; copy() then add() the rest, and flood()."""

    def __init__(self, triangles, margin=1.5):
        self.x0 = min(p[0] for t in triangles for p in t) - margin
        self.y0 = min(p[1] for t in triangles for p in t) - margin
        self.nx = int((max(p[0] for t in triangles for p in t) + margin - self.x0) / CELL) + 1
        self.ny = int((max(p[1] for t in triangles for p in t) + margin - self.y0) / CELL) + 1
        self.full = [0] * (self.nx * self.ny)
        self.floors = [{0.0} for _ in range(self.nx * self.ny)]           # the ground is everywhere
        self.blocked = None
        for tri in triangles:
            self._add(tri)

    def plus(self, triangles):
        """A grid holding these as well, ready to walk."""
        other = copy.copy(self)
        other.full = list(self.full)
        other.floors = [set(levels) for levels in self.floors]
        for tri in triangles:
            other._add(tri)
        other.blocked = other._widen()
        other.levels = [sorted(levels) for levels in other.floors]
        return other

    def _span(self, low, high, origin, count):
        """The cells whose middle lies between low and high."""
        return range(max(0, math.ceil((low - origin) / CELL - 0.5 - 1e-6)), min(count - 1, math.floor((high - origin) / CELL - 0.5 + 1e-6)) + 1)

    def _reach(self, tri, axis, origin, count):
        """The cells the triangle's box touches."""
        low, high = min(p[axis] for p in tri), max(p[axis] for p in tri)
        return range(max(0, int((low - origin) / CELL)), min(count - 1, int((high - origin) / CELL)) + 1)

    def _under(self, tri):
        """(column, x, y) of every column whose middle the triangle covers, row by row."""
        for j in self._span(min(p[1] for p in tri), max(p[1] for p in tri), self.y0, self.ny):
            y = self.y0 + (j + 0.5) * CELL
            xs = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(tri, tri[1:] + tri[:1]) if (p[1] - y) * (q[1] - y) <= 0 and p[1] != q[1]]
            if xs:
                for i in self._span(min(xs), max(xs), self.x0, self.nx):
                    yield j * self.nx + i, self.x0 + (i + 0.5) * CELL, y

    def _add(self, tri):
        normal = _normal(tri)
        if not normal:
            return
        level = max(p[2] for p in tri) - min(p[2] for p in tri) < 1e-6
        if not level:
            for i in self._reach(tri, 0, self.x0, self.nx):
                for j in self._reach(tri, 1, self.y0, self.ny):
                    self._upright(j * self.nx + i, tri, i, j)
        if level or normal[2] > FLAT:
            self._flat(tri, normal, level)

    def _flat(self, tri, normal, level):
        offset = sum(normal[k] * tri[0][k] for k in range(3))
        bits = _bits(tri[0][2], tri[0][2]) if level else 0
        for n, x, y in self._under(tri):
            self.full[n] |= bits
            if normal[2] > FLAT:
                self.floors[n].add(round((offset - normal[0] * x - normal[1] * y) / normal[2], 3))

    def _upright(self, n, tri, i, j):
        poly = list(tri)
        for axis, origin, k in ((0, self.x0, i), (1, self.y0, j)):
            for bound, above in ((origin + k * CELL + 1e-4, True), (origin + (k + 1) * CELL - 1e-4, False)):
                poly = _clip(poly, axis, bound, above) if poly else poly
        if poly:
            self.full[n] |= _bits(min(p[2] for p in poly), max(p[2] for p in poly))

    def _widen(self):
        """Every column takes what the columns under a person's width hold."""
        reach = range(-int(SIZE / CELL / 2), int(SIZE / CELL / 2))
        along = [0] * len(self.full)
        for n in range(len(self.full)):
            i = n % self.nx
            for d in reach:
                if 0 <= i + d < self.nx:
                    along[n] |= self.full[n + d]
        out = [0] * len(self.full)
        for n in range(len(out)):
            for d in reach:
                m = n + d * self.nx
                if 0 <= m < len(out):
                    out[n] |= along[m]
        return out

    def column(self, x, y):
        return int((y - self.y0) / CELL) * self.nx + int((x - self.x0) / CELL)

    def stands(self, n, z):
        return not self.blocked[n] & _bits(z + KNEE, z + TALL)

    def flood(self, start):
        """Every (column, floor height) that can be walked to from start = (x, y, z)."""
        first = self.column(start[0], start[1])
        found = {(first, z) for z in self.floors[first] if abs(z - start[2]) <= STEP and self.stands(first, z)}
        todo = list(found)
        while todo:
            n, z = todo.pop()
            for m in self._beside(n):
                levels = self.levels[m]                      # sorted, so a stair hall's many floors are not all looked at
                for h in levels[bisect.bisect_left(levels, z - STEP - 1e-6):bisect.bisect_right(levels, z + STEP + 1e-6)]:
                    if abs(h - z) <= STEP and (m, h) not in found and self.stands(m, h):
                        found.add((m, h))
                        todo.append((m, h))
        return found

    def _beside(self, n):
        i, j = n % self.nx, n // self.nx
        steps = ((i > 0, -1), (i < self.nx - 1, 1), (j > 0, -self.nx), (j < self.ny - 1, self.nx))
        return [n + step for ok, step in steps if ok]

    def reaches(self, found, point, near=0.3):
        """Whether the flood got within `near` of point = (x, y, z)."""
        x, y, z = point
        r = int(near / CELL)
        middle = self.column(x, y)
        around = {middle + dx + dy * self.nx for dx in range(-r, r + 1) for dy in range(-r, r + 1)}
        return any(n in around and abs(h - z) <= 0.25 for n, h in found)
