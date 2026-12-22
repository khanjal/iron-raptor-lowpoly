"""A person walking through a model's triangles: columns on a grid, what they hold as bits of height, and a flood from floor to floor.

Positions are in Blender space (X right, Y back, Z up), metres. A person is SIZE wide and TALL high and steps up or down STEP at most; what is
lower than KNEE above their feet does not stop them (a step), what is between KNEE and their head does.
"""
import bisect
import collections.abc
import copy
import math

CELL = 0.1
ASIDE = 0.0137            # the grid is set this far aside: walls on round numbers lie within cells, not on the line between two
EDGE = 1e-4               # how near the line between two cells an upright face counts in both
BIN = 0.05
SIZE = 0.6
TALL = 1.8
STEP = 0.2
KNEE = 0.4
FLAT = 0.7                # a face turned up this far is one to stand on
ON_FLOOR = 0.02           # how near its own floor a room has to be reached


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
            out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f))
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


def _heights(edges, low, high):
    """The corners of a face's part between two places along it, as heights; edges = (place, height, next place, next height) of its three sides."""
    heights = []
    for pu, pz, qu, qz in edges:
        if low <= qu < high:
            heights.append(qz)
        for bound in (low, high):
            if (pu >= bound) != (qu >= bound):
                heights.append(pz + (qz - pz) * ((bound - pu) / (qu - pu)))
    return heights


def _along(seed, free):
    """The runs of set bits of `free` that hold a bit of `seed` (which is within free)."""
    up = (((free + seed) ^ free) & free) | seed                 # towards higher bits, by the carry of the sum
    down, run, shift = up, free, 1
    while run:
        down |= run & (down >> shift)
        run &= run >> shift
        shift *= 2
    return down


def _arrived(found, goal, z):
    """Whether something of the goal = {row: bits} has been reached at a height within 0.25 of z."""
    return any(abs(h - z) <= 0.25 and found[j][h] & bits for j, bits in goal.items() for h in found[j])


class Grid:
    """What never moves is added once; copy() then add() the rest, and flood()."""

    def __init__(self, triangles, margin=1.5):
        self.x0 = min(p[0] for t in triangles for p in t) - margin - ASIDE
        self.y0 = min(p[1] for t in triangles for p in t) - margin - ASIDE
        self.nx = int((max(p[0] for t in triangles for p in t) + margin - self.x0) / CELL) + 1
        self.ny = int((max(p[1] for t in triangles for p in t) + margin - self.y0) / CELL) + 1
        self.full = [0] * (self.nx * self.ny)
        self.floors = [{0.0} for _ in range(self.nx * self.ny)]           # the ground is everywhere
        self.blocked = None
        self.rows = None                          # [{height: bits of the columns of this row a person can stand in there}], made by the first flood
        self.touched = None                       # the columns a plus() has changed
        for tri in triangles:
            self._add(tri)

    def plus(self, triangles):
        """A grid holding these as well, ready to walk. From a grid that is ready already, only the columns they touch are worked out again."""
        other = copy.copy(self)
        other.full = list(self.full)
        other.floors = list(self.floors)
        other.touched = set()
        for tri in triangles:
            other._add(tri)
        if self.blocked is None:
            other.blocked = other._widen()
            other.levels = [sorted(levels) for levels in other.floors]
            other.rows = None
        else:
            other.blocked = other._spread(list(self.blocked))
            other.levels = list(self.levels)
            for n in other.touched:
                other.levels[n] = sorted(other.floors[n])
            other.rows, other.heights = (None, None) if self.rows is None else other._changed_rows(self)
        return other

    def _own(self, n):
        """Column n is about to change: give this grid its own floors there, not the ones shared with the grid it was made from."""
        if self.touched is not None and n not in self.touched:
            self.touched.add(n)
            self.floors[n] = set(self.floors[n])

    def _spread(self, blocked):
        """blocked with what the touched columns now hold added under every person's width that covers them (nothing is ever taken away)."""
        reach = range(-int(SIZE / CELL / 2), int(SIZE / CELL / 2))
        for m in self.touched:
            i = m % self.nx
            for dx in reach:
                if not 0 <= i - dx < self.nx:
                    continue
                for dy in reach:
                    n = m - dx - dy * self.nx
                    if 0 <= n < len(blocked):
                        blocked[n] |= self.full[m]
        return blocked

    def _span(self, low, high, origin, count):
        """The cells whose middle lies between low and high."""
        return range(max(0, math.ceil((low - origin) / CELL - 0.5 - 1e-6)), min(count - 1, math.floor((high - origin) / CELL - 0.5 + 1e-6)) + 1)

    def _reach(self, tri, axis, origin, count):
        """The cells the triangle's box touches."""
        low, high = min(p[axis] for p in tri), max(p[axis] for p in tri)
        return range(max(0, int((low - origin) / CELL)), min(count - 1, int((high - origin) / CELL)) + 1)

    def _runs(self, tri):
        """(row, y, cells) of every row of columns whose middles the triangle covers."""
        for j in self._span(min(p[1] for p in tri), max(p[1] for p in tri), self.y0, self.ny):
            y = self.y0 + (j + 0.5) * CELL
            xs = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(tri, tri[1:] + tri[:1]) if (p[1] - y) * (q[1] - y) <= 0 and p[1] != q[1]]
            if xs:
                yield j, y, self._span(min(xs), max(xs), self.x0, self.nx)

    def _add(self, tri):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
        if az == bz == cz:                                  # exactly level, as floors and ceilings are: the normal is straight up or down
            turn = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(turn) > 1e-12:
                self._level(tri, _bits(az, az), round(az, 3) if turn > 0 else None)
            return
        normal = _normal(tri)
        if not normal:
            return
        level = max(az, bz, cz) - min(az, bz, cz) < 1e-6
        if not level:
            if ax == bx == cx:                              # most walls: along one axis, so their cells are known without cutting
                self._wall(tri, 0)
            elif ay == by == cy:
                self._wall(tri, 1)
            else:
                self._slanted(tri)
        if level or normal[2] > FLAT:
            self._flat(tri, normal, level)

    def _level(self, tri, bits, height):
        """A level face; height is None for one that looks down, which is not stood on."""
        for j, _, cells in self._runs(tri):
            for n in range(j * self.nx + cells.start, j * self.nx + cells.stop):
                self._own(n)
                self.full[n] |= bits
                if height is not None:
                    self.floors[n].add(height)

    def _flat(self, tri, normal, level):
        offset = sum(normal[k] * tri[0][k] for k in range(3))
        bits = _bits(tri[0][2], tri[0][2]) if level else 0
        for j, y, cells in self._runs(tri):
            for i in cells:
                n, x = j * self.nx + i, self.x0 + (i + 0.5) * CELL
                self._own(n)
                self.full[n] |= bits
                if normal[2] > FLAT:
                    self.floors[n].add(round((offset - normal[0] * x - normal[1] * y) / normal[2], 3))

    def _wall(self, tri, across):
        """A face standing exactly across one axis: its cells are those along it of the line of cells it lies in, so nothing is cut. A face on the
        line between two lines of cells (within EDGE) is in both."""
        along = 1 - across
        origins, counts = (self.x0, self.y0), (self.nx, self.ny)
        c = tri[0][across]
        first, last = (int((c + by - origins[across]) / CELL) for by in (-EDGE, EDGE))
        lines = range(max(0, first), min(counts[across] - 1, last) + 1)
        edges = [(tri[i - 1][along], tri[i - 1][2], tri[i][along], tri[i][2]) for i in range(3)]
        for k in self._reach(tri, along, origins[along], counts[along]):
            heights = _heights(edges, origins[along] + k * CELL + 1e-4, origins[along] + (k + 1) * CELL - 1e-4)
            if heights:
                bits = _bits(min(heights), max(heights))
                for line in lines:
                    n = k * self.nx + line if across == 0 else line * self.nx + k
                    self._own(n)
                    self.full[n] |= bits

    def _slanted(self, tri):
        """A face across both axes: cut into the strip of each column of cells, and the strip into its cells."""
        for i in self._reach(tri, 0, self.x0, self.nx):
            strip = self._between(tri, 0, self.x0, i)
            if strip:
                for j in self._reach(strip, 1, self.y0, self.ny):
                    poly = self._between(strip, 1, self.y0, j)
                    if poly:
                        n = j * self.nx + i
                        self._own(n)
                        self.full[n] |= _bits(min(p[2] for p in poly), max(p[2] for p in poly))

    def _between(self, poly, axis, origin, k):
        """What of the polygon lies in cell k along an axis."""
        poly = _clip(list(poly), axis, origin + k * CELL + 1e-4, True)
        return _clip(poly, axis, origin + (k + 1) * CELL - 1e-4, False) if poly else poly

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

    def index(self):
        """Work out now what a flood walks on; a plus() of this grid then only puts right the rows it changes. Returns the grid."""
        if self.rows is None:
            self.rows, self.heights = self._all_rows(), [None] * self.ny
        return self

    def _all_rows(self):
        nx, blocked, levels = self.nx, self.blocked, self.levels
        ground = _bits(KNEE, TALL)
        rows = []
        for j in range(self.ny):                                # the ground is everywhere: all of a row but what is blocked
            held = blocked[j * nx:(j + 1) * nx]
            free = int("".join(["0" if b & ground else "1" for b in reversed(held)]), 2)
            rows.append({0.0: free} if free else {})
        masks = {}
        for n in [n for n, found in enumerate(levels) if len(found) > 1]:
            held, j, bit = blocked[n], n // nx, 1 << n % nx
            row = rows[j]
            for h in levels[n]:
                if h:
                    mask = masks.get(h)
                    if mask is None:
                        mask = masks[h] = _bits(h + KNEE, h + TALL)
                    if not held & mask:
                        row[h] = row.get(h, 0) | bit
        return rows

    def _changed_rows(self, before):
        """The rows of `before`, and their heights, with the columns where this grid differs from it put right."""
        rows, heights = list(before.rows), list(before.heights)
        changed = {n for n, (now, then) in enumerate(zip(self.blocked, before.blocked)) if now != then}
        own = set()
        for n in changed | self.touched:
            j = n // self.nx
            if j not in own:
                own.add(j)
                rows[j] = dict(rows[j])
                heights[j] = None
            self._put_right(rows[j], n, before.levels[n])
        return rows, heights

    def _put_right(self, row, n, old_levels):
        """Column n's bit in its row: taken from the heights it had, set at those it can be stood at now."""
        bit = 1 << n % self.nx
        for h in old_levels:
            if row.get(h, 0) & bit:
                row[h] &= ~bit
        for h in self.levels[n]:
            if self.stands(n, h):
                row[h] = row.get(h, 0) | bit

    def flood(self, start, until=None):
        """Every (column, floor height) that can be walked to from start = (x, y, z). A row's run of columns at one height is taken at once.
        With `until` = a point, it may stop as soon as reaches(found, until) is true; if it is not, everything has been walked."""
        self.index()
        first = self.column(start[0], start[1])
        j, bit = first // self.nx, 1 << first % self.nx
        todo = {(j, z): bit for z in self.floors[first] if abs(z - start[2]) <= STEP and self.stands(first, z)}
        found = [{} for _ in range(self.ny)]
        goal = None if until is None else self._around(until, 0.3)
        while todo and not (goal and _arrived(found, goal, until[2])):
            wave, todo = todo, {}
            for (j, h), seed in wave.items():
                free = self.rows[j].get(h, 0)
                there = found[j].get(h, 0)
                seed &= free & ~there
                if seed:
                    new = _along(seed, free) & ~there
                    found[j][h] = there | new
                    self._step_on(found, todo, (j, h), new)
        by_height = {}
        for j, row in enumerate(found):
            for h, bits in row.items():
                by_height.setdefault(h, {})[j] = bits
        return Found(self.nx, by_height)

    def _step_on(self, found, todo, at, new):
        """Put in `todo` what the columns just reached at (row, height) lead to: the rows beside at any height near, their own row at another."""
        j, h = at
        wide = new << 1 | new >> 1
        low, high = h - STEP - 1e-6, h + STEP + 1e-6
        for k in range(max(0, j - 1), min(self.ny, j + 2)):
            levels = self.heights[k]                            # sorted, so a stair hall's many floors are not all looked at
            if levels is None:
                levels = self.heights[k] = sorted(self.rows[k])
            row, seen = self.rows[k], found[k]
            for g in levels[bisect.bisect_left(levels, low):bisect.bisect_right(levels, high)]:
                if abs(g - h) <= STEP and (k != j or g != h):
                    bits = (wide if k == j else new) & row[g] & ~seen.get(g, 0)
                    if bits:
                        todo[k, g] = todo.get((k, g), 0) | bits

    def _around(self, point, near):
        """{row: bits of the columns} within `near` of the point."""
        r = int(near / CELL)
        middle = self.column(point[0], point[1])
        around = {}
        for n in {middle + dx + dy * self.nx for dx in range(-r, r + 1) for dy in range(-r, r + 1)}:
            if 0 <= n < self.nx * self.ny:
                around[n // self.nx] = around.get(n // self.nx, 0) | 1 << n % self.nx
        return around

    def reaches(self, found, point, near=0.3, level=0.25):
        """Whether the flood got within `near` of point = (x, y, z), at a height within `level` of z. A room is asked for with ON_FLOOR: the ground
        is everywhere, so a room whose floor is missing is otherwise still "reached" 15 cm under it."""
        z, around = point[2], self._around(point, near)
        return any(abs(h - z) <= level and any(rows.get(j, 0) & bits for j, bits in around.items()) for h, rows in found.rows.items())


class Found(collections.abc.Set):
    """What a flood got to: a set of (column, floor height), held as bits of columns by height and row."""

    def __init__(self, nx, rows):
        self.nx, self.rows = nx, rows

    @classmethod
    def _from_iterable(cls, items):
        return set(items)

    def __contains__(self, item):
        n, h = item
        return bool(self.rows.get(h, {}).get(n // self.nx, 0) >> n % self.nx & 1)

    def __iter__(self):
        for h, rows in self.rows.items():
            for j, bits in rows.items():
                while bits:
                    low = bits & -bits
                    yield j * self.nx + low.bit_length() - 1, h
                    bits ^= low

    def __len__(self):
        return sum(bits.bit_count() for rows in self.rows.values() for bits in rows.values())
