"""Buildings seen from outside: walls with real window openings at a few triangles a window (city_blocks.py, town_street.py, city_types.py, city_abroad.py).

A building is a `Block`: a footprint, corner by corner counter-clockwise, and a `Side` for each of its walls. On a side, u runs to the right as
you look at the wall, v up from the ground and `out` towards you, in metres; out 0 is the wall's face. `Side.grid` makes a wall with openings out of
upright strips and level bands that overlap in one plane and one colour, so a wall costs 6 triangles a strip and 2 a pane, whatever its height.

Every pane is one flat rectangle in PANE, joined to nothing and used for nothing else, so that an engine can find the windows and light them.
Nothing is behind them: these are shells. Front is -Y, the origin is on the ground in the middle of the footprint.
"""

from math import cos, pi, radians, sin

import fresh_inlay as inlay
import fresh_lib as lib
from mathutils import Vector

PANE = "curtain_dark"                                                        # the windows, and nothing but the windows
GAP = 0.06                                                                   # m between a pane and the bars in front of it
WHITE, CREAM, STONE, DARK, BLACK, STEEL = "paint_white", "cream", "stucco", "metal_dark", "black", "metal_galv"
ROOF, TAR, CONCRETE, GREY, BRICK, WOOD = "fabric_grey", "shingle", "concrete", "office_grey", "brick", "dark_brown"
GREEN, RED, BLUE, GOLD, BROWN, SLATE = "roof_green", "cloth_red", "truck_blue", "gold", "fabric_brown", "grey_suit"
WARM, AMBER, GLOW_RED = "glow_warm", "glow_amber", "glow_red"


def rect(w, d, cx=0.0, cy=0.0):
    """A footprint w wide and d deep: its sides come out as front, right, back, left."""
    return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]


def only(colour, *cells):
    """A `fill` for Side.grid: `colour` in the openings listed as (column, row), panes in the rest."""
    return lambda i, j: colour if (i, j) in cells else None


def bays(u0, u1, n, wide):
    """n openings `wide` across, each in the middle of its share of the wall from u0 to u1."""
    share = (u1 - u0) / n
    return [(u0 + share * (k + 0.5) - wide / 2, u0 + share * (k + 0.5) + wide / 2) for k in range(n)]


def storeys(z, n, height, sill, tall):
    """n rows of openings, one a storey, from `sill` above each floor and `tall` high."""
    return [(z + height * k + sill, z + height * k + sill + tall) for k in range(n)]


class Side:
    """One wall, from corner a to corner b of a footprint that runs counter-clockwise."""

    def __init__(self, p, a, b):
        self.p = p
        self.a = Vector((a[0], a[1], 0.0))
        run = Vector((b[0] - a[0], b[1] - a[1], 0.0))
        self.wide = run.length
        self.u = run / self.wide
        self.n = Vector((self.u.y, -self.u.x, 0.0))

    def at(self, u, v, out=0.0):
        return self.a + self.u * u + self.n * out + Vector((0.0, 0.0, v))

    def face(self, colour, points):
        inlay.face(self.p, colour, [self.at(*q) for q in points])

    def quad(self, colour, across, up, out=0.0):
        (u0, u1), (v0, v1) = across, up
        self.face(colour, [(u0, v0, out), (u1, v0, out), (u1, v1, out), (u0, v1, out)])

    def slab(self, colour, across, up, out, back=0.0, edges="lrtb"):
        """A plate standing off the wall from `back` to `out`: its front and the edges asked for (left, right, top, bottom, k for its back).

        A cornice that reaches back over the top of the wall has a back, and is made a hair wider than the wall, so that its ends do not lie in the side walls."""
        (u0, u1), (v0, v1) = across, up
        if back < 0.0 < out and "t" in edges and "b" in edges:
            edges, back = edges + "k", back - 0.02                          # clear of the inside of a parapet
        if back < 0.0 < out and u0 <= 0.0 and u1 >= self.wide - 0.001:
            u0, u1 = u0 - 0.02, u1 + 0.02
        self.quad(colour, (u0, u1), up, out)
        rims = {"t": [(u0, v1, out), (u1, v1, out), (u1, v1, back), (u0, v1, back)], "b": [(u0, v0, back), (u1, v0, back), (u1, v0, out), (u0, v0, out)],
                "r": [(u1, v0, out), (u1, v0, back), (u1, v1, back), (u1, v1, out)], "l": [(u0, v0, back), (u0, v0, out), (u0, v1, out), (u0, v1, back)],
                "k": [(u1, v0, back), (u0, v0, back), (u0, v1, back), (u1, v1, back)]}
        for edge in edges:
            self.face(colour, rims[edge])

    def wall(self, colour, v0, v1, across=None):
        self.quad(colour, across or (0.0, self.wide), (v0, v1))

    def strips(self, colour, cols, up, span, out, back):
        """The upright parts of a wall: what is left of `span` between the openings."""
        cuts = [span[0], *[x for pair in cols for x in pair], span[1]]
        last = len(cols)
        for k in range(last + 1):
            a, b = cuts[2 * k], cuts[2 * k + 1]
            if b - a > 1e-4:
                self.slab(colour, (a, b), up, out, back, ("l" if k else "") + ("r" if k < last else ""))

    def grid(self, colour, up, cols, rows, depth=0.22, span=None, band=None, band_out=0.0, fill=None, bars=None, out=0.0):
        """A wall from up[0] to up[1] with an opening at every meeting of `cols` and `rows`, each closed by a pane `depth` behind the face.

        band, band_out   another colour and a deeper plane for the level parts (the spandrels between a tower's piers)
        fill             (column, row) -> a colour for a door instead of a pane, (colour,) for a blind panel, "" for nothing at all, None for a pane
        bars             (colour, kind) for the bars in front of each pane: rail (a sash's meeting rail), post, cross"""
        span = span or (0.0, self.wide)
        back = out - depth
        self.strips(colour, cols, up, span, out, back)
        self.bands(band or colour, (cols[0][0], cols[-1][1]), rows, up, (out + band_out, back))
        for i, across in enumerate(cols):
            for j, tall in enumerate(rows):
                self.opening(across, tall, back, fill(i, j) if fill else None, bars)

    def bands(self, colour, across, rows, up, planes):
        """The level parts of a wall: what is left of `up` between the rows of openings. planes = (out, back)."""
        cuts = [up[0], *[z for pair in rows for z in pair], up[1]]
        for k in range(len(rows) + 1):
            a, b = cuts[2 * k], cuts[2 * k + 1]
            if b - a > 1e-4:
                self.slab(colour, across, (a, b), *planes, ("b" if k else "") + ("t" if k < len(rows) else ""))

    def opening(self, across, up, out, colour=None, bars=None):
        if colour is None:
            self.pane(across, up, out, bars)
        elif isinstance(colour, tuple):
            self.quad(colour[0], across, up, out)
        elif colour:
            self.door(colour, across, up, out)

    def pane(self, across, up, out=0.0, bars=None):
        self.quad(PANE, across, up, out)
        if not bars:
            return
        colour, kind = bars
        mid_u, mid_v, half = sum(across) / 2, sum(up) / 2, 0.035
        if kind in ("rail", "cross"):
            self.quad(colour, across, (mid_v - half, mid_v + half), out + GAP)
        if kind in ("post", "cross"):
            self.quad(colour, (mid_u - half, mid_u + half), up, out + GAP + 0.01)

    def door(self, colour, across, up, out=0.0):
        """A door leaf filling an opening, its upper half a pane."""
        u0, u1 = across
        low, high = up
        self.quad(colour, across, up, out)
        rim = min(0.16, (u1 - u0) * 0.18)
        self.quad(PANE, (u0 + rim, u1 - rim), (low + (high - low) * 0.45, high - rim), out + GAP)

    def heads(self, colour, cols, v0, v1, out=0.1, wider=0.12, edges="lrtb"):
        """A lintel, hood or sill over or under every opening of one row."""
        for a, b in cols:
            self.slab(colour, (a - wider, b + wider), (v0, v1), out, 0.0, edges)

    def frames(self, colour, cols, row, wide=0.12, out=0.06):
        """A flat frame standing proud round every opening of one row."""
        for a, b in cols:
            for across, up, edges in (((a - wide, a), row, "lr"), ((b, b + wide), row, "lr"), ((a - wide, b + wide), (row[1], row[1] + wide), "lrtb")):
                self.slab(colour, across, up, out, 0.0, edges)

    def awning(self, colour, across, top, drop=0.8, out=1.2, stripes=None, valance=0.22):
        """A canvas awning: a slope from the wall, its two ends and a hanging edge; with `stripes`, every other panel in that colour."""
        u0, u1 = across
        low = top - drop
        count = max(2, round((u1 - u0) / 0.6)) if stripes else 1
        for k in range(count):
            a, b = u0 + (u1 - u0) * k / count, u0 + (u1 - u0) * (k + 1) / count
            paint = stripes if stripes and k % 2 else colour
            self.face(paint, [(a, low, out), (b, low, out), (b, top, 0.0), (a, top, 0.0)])
            self.face(paint, [(a, top, 0.0), (b, top, 0.0), (b, low - 0.02, out - 0.03), (a, low - 0.02, out - 0.03)])
            self.slab(paint, (a, b), (low - valance, low), out, out - 0.03, "b")
            self.face(paint, [(b, low - valance, out - 0.03), (a, low - valance, out - 0.03), (a, low, out - 0.03), (b, low, out - 0.03)])
        for u, turn in ((u0, 1), (u1, -1)):
            self.face(colour, [(u, low - valance, 0.3), (u, low - valance, out), (u, low, out), (u, top, 0.0)][::turn])
            self.face(colour, [(u, low - valance, 0.3), (u, low - valance, out), (u, low, out), (u, top, 0.0)][::-turn])

    def balcony(self, colour, across, floor, out=1.3, rail=1.0, thick=0.14, deck=CONCRETE):
        """A balcony with a closed front: a tub with its deck inside."""
        u0, u1 = across
        t = 0.08
        self.slab(colour, across, (floor - thick, floor + rail), out, 0.0, "lrb")
        self.face(colour, [(u1 - t, floor, out - t), (u0 + t, floor, out - t), (u0 + t, floor + rail, out - t), (u1 - t, floor + rail, out - t)])
        self.face(colour, [(u0 + t, floor, out - t), (u0 + t, floor, 0.0), (u0 + t, floor + rail, 0.0), (u0 + t, floor + rail, out - t)])
        self.face(colour, [(u1 - t, floor, 0.0), (u1 - t, floor, out - t), (u1 - t, floor + rail, out - t), (u1 - t, floor + rail, 0.0)])
        self.face(deck, [(u0 + t, floor, out - t), (u1 - t, floor, out - t), (u1 - t, floor, 0.0), (u0 + t, floor, 0.0)])
        self.face(colour, [(u0, floor + rail, out), (u1, floor + rail, out), (u1 - t, floor + rail, out - t), (u0 + t, floor + rail, out - t)])
        for a, b in ((u0, u0 + t), (u1 - t, u1)):
            self.face(colour, [(a, floor + rail, out - t), (b, floor + rail, out - t), (b, floor + rail, 0.0), (a, floor + rail, 0.0)])

    def railing(self, colour, across, floor, out, rail=0.95, posts=0, bars=3, ends=True):
        """An open iron railing: level bars along the front and the two ends, and upright posts."""
        u0, u1 = across
        for k in range(bars):
            v = floor + rail * (k + 1) / bars
            self.beam(colour, (u0, v, out), (u1, v, out), 0.03)
            for u in (u0, u1) if ends else ():
                self.beam(colour, (u, v, out), (u, v, 0.0), 0.03)
        for k in range(posts):
            u = u0 + (u1 - u0) * k / (posts - 1)
            self.beam(colour, (u, floor, out), (u, floor + rail, out), 0.03)

    def beam(self, colour, a, b, radius, n=3):
        lib.rod(self.p, colour, self.at(*a), self.at(*b), radius, n=n)

    def box(self, colour, across, up, out, back=0.0):
        """A closed box standing off the wall."""
        (u0, u1), (v0, v1) = across, up
        base = [self.at(u0, v0, out), self.at(u1, v0, out), self.at(u1, v0, back), self.at(u0, v0, back)]
        lib.skin(self.p, colour, [base, [q + Vector((0, 0, v1 - v0)) for q in base]])

    def column(self, colour, u, up, radius, out, n=8, taper=0.85, cap=True):
        """A round column with a square base and capital."""
        v0, v1 = up
        mid = self.at(u, 0.0, out)
        foot = 0.5 * radius if cap else 0.0
        lib.lathe(self.p, colour, [(v0 + foot, radius), (v1 - foot, radius * taper)], centre=(mid.x, mid.y), n=n, phase=pi / n)
        if cap:
            wide = radius * 1.25
            self.box(colour, (u - wide, u + wide), (v0, v0 + foot), out + wide, out - wide)
            self.box(colour, (u - wide, u + wide), (v1 - foot, v1), out + wide, out - wide)

    def gable(self, colour, across, v, rise, out=0.0, back=None, soffit=None):
        """A pediment or gable end: a triangle facing you, and with `back` the solid behind it."""
        u0, u1 = across
        mid = (u0 + u1) / 2
        front = [(u0, v, out), (u1, v, out), (mid, v + rise, out)]
        if back is None:
            self.face(colour, front)
            return
        rear = [(u, h, back) for u, h, _ in front]
        lib.skin(self.p, soffit or colour, [[self.at(*q) for q in front], [self.at(*q) for q in rear]])


class Block:
    """A footprint standing from z up, with a Side for every wall."""

    def __init__(self, p, points):
        self.p = p
        self.points = lib.counter_clockwise(points)
        self.sides = [Side(p, a, b) for a, b in zip(self.points, self.points[1:] + self.points[:1])]

    def loop(self, out, z):
        """The footprint moved `out` outwards, at height z."""
        return [(x, y, z) for x, y in (lib.inset(self.points, -out) if out else self.points)]

    def ring(self, colour, profile):
        """A course all the way round through (out, z) pairs from the bottom up: a cornice, a ledge, a mansard roof."""
        rings = [self.loop(*pair) for pair in profile]
        for low, high in zip(rings, rings[1:]):
            for k in range(len(low)):
                j = (k + 1) % len(low)
                inlay.face(self.p, colour, [low[k], low[j], high[j], high[k]])

    def lid(self, colour, z, out=0.0, up=True):
        loop = self.loop(out, z)
        inlay.face(self.p, colour, loop if up else loop[::-1])

    def parapet(self, colour, z, tall, roof=ROOF, thick=0.3, cap=None, over=0.05, cap_tall=0.14):
        """The flat roof at z, sunk `tall` behind the walls, which go on up to z + tall; a coping on top."""
        self.lid(roof, z, -thick)
        top = z + tall
        self.ring(cap or colour, [(0.0, top - cap_tall), (over, top - cap_tall), (over, top), (-thick, top)])
        self.ring(colour, [(-thick, top), (-thick, z)])

    def cornice(self, colour, z, tall, out):
        """A cornice that steps out twice under a flat top, closed back to the wall."""
        self.ring(colour, [(0.0, z), (out * 0.35, z), (out * 0.35, z + tall * 0.45), (out * 0.85, z + tall * 0.7), (out, z + tall * 0.7), (out, z + tall), (0.0, z + tall)])

    def ledge(self, colour, z, tall, out):
        self.ring(colour, [(0.0, z), (out, z), (out, z + tall), (0.0, z + tall)])


def building(name, points):
    """A new Prop and its main Block."""
    p = lib.Prop(name)
    return p, Block(p, points)


def brackets(side, colour, n, z, tall, out, wide=0.16, span=None, edges="lrb"):
    """Small blocks under a cornice, open at the top where it covers them."""
    u0, u1 = span or (0.0, side.wide)
    for a, b in bays(u0, u1, n, wide):
        side.slab(colour, (a, b), (z, z + tall), out, 0.0, edges)


def gable_roof(p, colour, size, z, rise, over=0.4, along="y", thick=0.16, wall=None, centre=(0.0, 0.0), ends=None):
    """A pitched roof on a body w by d: two slabs over the eaves, the ridge along `along`, and the gable ends in `wall`.

    `ends` is how far it hangs over the gables, where that is not as far as over the eaves: nothing between party walls."""
    w, d = size if along == "y" else size[::-1]
    cx, cy = centre

    def place(u, v, h):
        return Vector((cx + u, cy + v, h)) if along == "y" else Vector((cx - v, cy + u, h))
    half, far = w / 2, d / 2 + (over if ends is None else ends)
    drop = rise * over / half
    for s in (-1, 1):
        inner = [(s * (half + over), z - drop), (0.0, z + rise), (0.0, z + rise + thick), (s * (half + over), z - drop + thick)]
        lib.skin(p, colour, [[place(u, v, h) for u, h in inner] for v in (-far, far)])
    if wall:
        for v, turn in ((-d / 2, 1), (d / 2, -1)):
            inlay.face(p, wall, [place(-half, v, z), place(half, v, z), place(0.0, v, z + rise)][::turn])


def hip_roof(block, colour, z, rise, over=0.5, run=None, thick=0.2, soffit=WHITE):
    """A hipped roof over a Block: up from eaves that hang over, to a flat or a point `run` in from the walls."""
    block.ring(soffit, [(0.0, z), (over, z), (over, z + thick)])
    block.ring(colour, [(over, z + thick), (-run, z + rise)])
    block.lid(colour, z + rise, -run)


def dormer(side, colour, u, v, size, set_back, deep, roof=TAR, frame=None, bars=None, peak=0.0):
    """A dormer with an upright pane: a box that comes out of a sloping roof, `set_back` behind the wall's face and `deep` into the roof."""
    wide, tall = size
    a, b, front, rear = u - wide / 2, u + wide / 2, -set_back, -set_back - deep
    side.grid(frame or colour, (v, v + tall), [(a + 0.14, b - 0.14)], [(v + 0.16, v + tall - 0.14)], 0.1, span=(a, b), bars=bars, out=front)
    side.face(colour, [(b, v, front), (b, v, rear), (b, v + tall, rear), (b, v + tall, front)])
    side.face(colour, [(a, v, rear), (a, v, front), (a, v + tall, front), (a, v + tall, rear)])
    if peak:
        side.gable(roof, (a - 0.1, b + 0.1), v + tall, peak, front + 0.12, rear)
    else:
        side.box(roof, (a - 0.1, b + 0.1), (v + tall, v + tall + 0.12), front + 0.12, rear)


def steps(side, colour, across, n, rise, run, out=0.0, top=None):
    """A solid flight of n steps down from height `top` (n * rise), coming out from `out`."""
    top = top or n * rise
    for k in range(n):
        height = top - rise * k
        side.slab(colour, across, (0.0, height), out + run * (k + 1), out + run * k, "lrt")


def tank(p, centre, z, size=(1.7, 3.4), legs=2.6, wood="wood_grey"):
    """A wooden roof tank on a steel stand."""
    (x, y), (r, tall) = centre, size
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p.box(DARK, (x + sx * r * 0.65, y + sy * r * 0.65, z + legs / 2), (0.2, 0.2, legs))
    p.box(DARK, (x, y, z + legs), (r * 1.7, r * 1.7, 0.2))
    lib.lathe(p, wood, [(z + legs + 0.1, r), (z + legs + tall, r * 0.94)], centre=centre, n=10)
    lib.lathe(p, TAR, [(z + legs + tall - 0.05, r * 1.12), (z + legs + tall + 0.05, r * 1.12), (z + legs + tall + 1.2, 0.08)], centre=centre, n=10)


def hut(p, colour, lo, hi, door=None, roof=TAR):
    """A roof hut for a stair or a lift motor: plain walls, a thin overhanging roof and a steel door on the side facing -Y."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    lib.block(p, colour, lo, (x1, y1, z1 - 0.1))
    lib.block(p, roof, (x0 - 0.12, y0 - 0.12, z1 - 0.1), (x1 + 0.12, y1 + 0.12, z1))
    if door:
        mid = (x0 + x1) / 2
        lib.block(p, door, (mid - 0.5, y0 - 0.06, z0), (mid + 0.5, y0 + 0.1, z0 + 2.1))


def cooler(p, centre, z, size=(2.4, 3.6, 1.7)):
    """A roof air-conditioning unit: a box on a curb with two dark fan openings on top."""
    (x, y), (w, d, h) = centre, size
    p.box(DARK, (x, y, z + 0.1), (w * 0.9, d * 0.9, 0.2))
    p.box(GREY, (x, y, z + 0.2 + h / 2), (w, d, h))
    for s in (-1, 1):
        lib.lathe(p, "office_dark", [(z + 0.1 + h, w * 0.34), (z + 0.35 + h, w * 0.34)], centre=(x, y + s * d * 0.24), n=8)


def mast(p, centre, z, tall, lamp=True):
    """A thin aerial in two lengths with a red lamp on top."""
    x, y = centre
    lib.lathe(p, STEEL, [(z, 0.22), (z + tall * 0.55, 0.14), (z + tall * 0.55, 0.08), (z + tall, 0.05)], centre=centre, n=6)
    if lamp:
        p.box(GLOW_RED, (x, y, z + tall + 0.1), (0.3, 0.3, 0.3))


def turn(points, centre, angle):
    """Plan points turned about a centre."""
    c, s = cos(angle), sin(angle)
    return [(centre[0] + (x - centre[0]) * c - (y - centre[1]) * s, centre[1] + (x - centre[0]) * s + (y - centre[1]) * c) for x, y in points]


def quarter(r, start, n=4):
    """Points round a quarter circle about the origin, counter-clockwise from `start` degrees."""
    return [(r * cos(radians(start + 90 * k / n)), r * sin(radians(start + 90 * k / n))) for k in range(n + 1)]


LETTERS = {                                                                  # strokes on a 3 x 5 grid: (x0, y0, x1, y1)
    "H": ((0, 0, 1, 5), (2, 0, 3, 5), (1, 2, 2, 3)), "O": ((0, 0, 1, 5), (2, 0, 3, 5), (1, 0, 2, 1), (1, 4, 2, 5)), "T": ((0, 4, 3, 5), (1, 0, 2, 4)),
    "E": ((0, 0, 1, 5), (1, 0, 3, 1), (1, 2, 2.6, 3), (1, 4, 3, 5)), "L": ((0, 0, 1, 5), (1, 0, 3, 1)), "P": ((0, 0, 1, 5), (1, 4, 3, 5), (2, 2, 3, 4), (1, 2, 2, 3)),
    "M": ((0, 0, 0.8, 5), (2.2, 0, 3, 5), (0.8, 3.6, 2.2, 4.6), (1.15, 2.4, 1.85, 3.6)), "C": ((0, 0, 1, 5), (1, 0, 3, 1), (1, 4, 3, 5)),
    "A": ((0, 0, 1, 5), (2, 0, 3, 5), (1, 4, 2, 5), (1, 2, 2, 3)), "G": ((0, 0, 1, 5), (1, 0, 3, 1), (1, 4, 3, 5), (2, 1, 3, 2.6)), "F": ((0, 0, 1, 5), (1, 4, 3, 5), (1, 2, 2.6, 3)), "I": ((1, 0, 2, 5),),
    "N": ((0, 0, 0.9, 5), (2.1, 0, 3, 5), (0.9, 2.6, 1.5, 4.2), (1.5, 0.8, 2.1, 2.6)), "S": ((0, 0, 3, 1), (2, 1, 3, 3), (0, 2, 2, 3), (0, 3, 1, 5), (1, 4, 3, 5)),
}


def word(side, colour, text, u, v, tall, out, back, upright=False, free=False):
    """A plain word in block letters standing off a wall, from its left end, or stacked from the top down; `free` letters have backs."""
    unit = tall / 5
    for k, letter in enumerate(text):
        left, low = (u, v - k * tall * 1.2) if upright else (u + k * unit * 3.8, v)
        for x0, y0, x1, y1 in LETTERS[letter]:
            side.slab(colour, (left + x0 * unit, left + x1 * unit), (low + y0 * unit, low + y1 * unit), out, back, "lrtbk" if free else "lrtb")
