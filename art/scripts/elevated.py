"""An elevated city railway on a steel frame over the street: straight pieces, a long one over a crossing, a corner, a station and two train cars.

Run:  blender --python art/scripts/elevated.py
Sizes and parts are in docs/assets/briefs/elevated.md. The pieces join end to end: two tracks TRACK either side of the middle, the rails' top at RAIL.
A piece's origin is on the street under the middle of the structure (the corner's is where the middle lines of its two streets cross); a car's is on
top of the rail. Tracks and cars run along Y, so front (-Y) is the way a car looks.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import facade_kit as kit
from facade_kit import AMBER, BLACK, CONCRETE, DARK, GREEN, STEEL, WARM, WHITE, WOOD, Block, Side, bays
from mathutils import Vector

PIECES, piece = lib.registry()
FRAME, TIE, RAILS, BOARDS = "rust_dark", "dark_brown", "metal_galv", "wood_grey"
TRACK, GAUGE, RAIL = 2.1, 0.7175, 6.6                                        # the track's middle, half the gauge, top of the rail
BENT, CLEAR, RADIUS = 7.0, 4.6, 22.0                                         # columns either side, height under the steel, the corner's middle line
WALK = (3.75, 4.55)                                                          # the workers' walk outside each track
TIES, STEEL_TOP = (6.1, 6.32), 6.1
PLATFORM, FLOOR = (3.62, 7.4), 7.65                                          # a platform's edge and back, and its top: level with a car's floor
SIDES = (-1, 1)
CORNER = (22.0 * 1.41421356 - 10.9 * 1.41421356, 22.0 * 1.41421356 + 10.9 * 1.41421356)    # from the turn's centre to the two sidewalk corners


class Line:
    """Where the structure goes: `at(s, off, z)` is a point s along the middle line and `off` to its right."""

    def __init__(self, p, long, radius=None):
        self.p, self.long, self.radius = p, long, radius
        self.cuts = 1 if radius is None else 12

    def at(self, s, off, z):
        if self.radius is None:
            return Vector((off, s - self.long / 2, z))
        step = self.long / self.cuts                                         # on the straight piece the curve is drawn with, so that all parts of it meet
        k = min(int(s / step + 1e-6), self.cuts - 1)
        return self.arc(k * step, off, z).lerp(self.arc((k + 1) * step, off, z), s / step - k)

    def arc(self, s, off, z):
        angle = pi - s / self.radius
        reach = self.radius - off
        return Vector((self.radius + reach * cos(angle), -self.radius + reach * sin(angle), z))

    def square(self, s, d, off, z):
        """A point d further on than s in a straight line, so that what stands across a curve is as thick at its outer end as at its inner one."""
        on = self.at(s + 0.01, 0.0, z) - self.at(s - 0.01, 0.0, z)
        return self.at(s, off, z) + on.normalized() * d

    def bar(self, colour, across, up, along=None):
        """A bar of square section that follows the line, `along` from one end to the other."""
        (a, b), (low, high) = across, up
        section = ((a, low), (b, low), (b, high), (a, high))
        if along:
            mid = sum(along) / 2
            rings = [[self.square(mid, s - mid, off, z) for off, z in section] for s in along]
        else:
            rings = [[self.at(self.long * k / self.cuts, off, z) for off, z in section] for k in range(self.cuts + 1)]
        lib.skin(self.p, colour, rings)

    def rod(self, colour, a, b, radius=0.05, n=4):
        lib.rod(self.p, colour, self.at(*a), self.at(*b), radius, n=n)


def column(line, s, x, arm=0.0):
    """A built-up column on a concrete foot, with a knee up to the girder on the side `arm` points to."""
    line.bar(CONCRETE, (x - 0.35, x + 0.35), (0.0, 0.3), (s - 0.35, s + 0.35))
    line.bar(FRAME, (x - 0.06, x + 0.06), (0.3, CLEAR), (s - 0.2, s + 0.2))
    for d in SIDES:                                                          # its two flanges
        line.bar(FRAME, (x + d * 0.15 - 0.07, x + d * 0.15 + 0.07), (0.3, CLEAR), (s - 0.225, s + 0.225))
    if arm:
        foot = ((x + arm * 0.2, 3.2), (x + arm * 0.2, 3.5), (x + arm * 1.2, CLEAR + 0.05), (x + arm * 1.5, CLEAR + 0.05))
        lib.skin(line.p, FRAME, [[line.square(s, d, off, z) for off, z in foot] for d in (-0.1, 0.1)])


def girder(line, s, across, n):
    """A built-up girder across the line: two flanges, a web, and n stiffeners up each side of it."""
    a, b = across
    line.bar(FRAME, across, (CLEAR, CLEAR + 0.1), (s - 0.27, s + 0.27))
    line.bar(FRAME, across, (CLEAR + 0.1, 5.78), (s - 0.08, s + 0.08))
    line.bar(FRAME, across, (5.78, 5.88), (s - 0.27, s + 0.27))
    for k in range(n):
        x = a + (b - a) * (k + 0.5) / n
        line.bar(FRAME, (x - 0.05, x + 0.05), (CLEAR + 0.1, 5.78), (s - 0.22, s + 0.22))


def bent(line, s):
    """A pair of columns and the girder across them that carries everything."""
    for side in SIDES:
        column(line, s, side * BENT, -side)
    girder(line, s, (-BENT - 0.3, BENT + 0.3), 8)


def tracks(line, walk=True):
    """The long girders, the ties and rails of both tracks, and outside them a walk with a pipe rail."""
    n = round(line.long / 0.75)
    for side in SIDES:
        for rail in SIDES:
            x = side * TRACK + rail * GAUGE
            line.bar(FRAME, (x - 0.05, x + 0.05), (5.0, STEEL_TOP - 0.1))
            line.bar(FRAME, (x - 0.2, x + 0.2), (STEEL_TOP - 0.1, STEEL_TOP))
            line.bar(FRAME, (x - 0.2, x + 0.2), (4.9, 5.0))
            line.bar(RAILS, (x - 0.05, x + 0.05), (TIES[1], RAIL))
        x = side * (TRACK - 1.18)                                            # the rail the trains take their current from
        line.bar(RAILS, (x - 0.06, x + 0.06), (TIES[1] + 0.1, RAIL + 0.08))
        for k in range(1, n, 4):                                             # on a block of insulation every third metre
            s = line.long * (k + 0.5) / n
            line.bar("porcelain", (x - 0.08, x + 0.08), (TIES[1], TIES[1] + 0.12), (s - 0.08, s + 0.08))
    for k in range(n):
        s = line.long * (k + 0.5) / n
        for side in SIDES:
            line.bar(TIE, (side * TRACK - 1.3, side * TRACK + 1.3), TIES, (s - 0.12, s + 0.12))
    if walk:
        for side in SIDES:
            footwalk(line, side)


def footwalk(line, side):
    a, b = sorted(side * x for x in WALK)
    line.bar(BOARDS, (a, b), (6.12, 6.2))
    outer = side * (WALK[1] - 0.06)
    line.bar(FRAME, (outer - 0.06, outer + 0.06), (5.88, 6.12))
    n = round(line.long / 3.0)
    for k in range(n):
        s = line.long * (k + 0.5) / n
        line.rod(FRAME, (s, outer, 6.2), (s, outer, 7.25), 0.035)
        lo, hi = sorted((side * (TRACK + GAUGE), outer))                     # an arm out from the long girder carries the boards
        line.bar(FRAME, (lo, hi), (5.9, 6.09), (s - 0.05, s + 0.05))
    for z in (6.7, 7.25):
        line.bar(FRAME, (outer - 0.03, outer + 0.03), (z - 0.03, z + 0.03))


@piece("ElevatedTrack")
def elevated_track():
    """Twelve metres of elevated railway on one pair of columns; repeat it along the street."""
    p = lib.Prop("GR_ElevatedTrack_01")
    line = Line(p, 12.0)
    bent(line, 6.0)
    tracks(line)
    return p


@piece("ElevatedTrackFar")
def elevated_track_far():
    """The same twelve metres for long rows seen from above: the ties are flat on a closed deck, and the steel is plain bars."""
    p = lib.Prop("GR_ElevatedTrackFar_01")
    line = Line(p, 12.0)
    for side in SIDES:
        x = side * BENT
        pipe(line, FRAME, (x - 0.225, x + 0.225), (0.0, CLEAR), (5.78, 6.22))
        foot = ((x - side * 0.2, 3.2), (x - side * 1.3, CLEAR), (x - side * 0.2, CLEAR))
        lib.skin(p, FRAME, [[line.at(6.0 + d, off, z) for off, z in foot] for d in (-0.1, 0.1)])
        strip(line, TIE, (side * TRACK - 1.3, side * TRACK + 1.3), TIES)
        for k in range(12):
            inlay.face(p, BOARDS, [line.at(k + 0.5 + d, side * TRACK + off, TIES[1] + 0.012) for off, d in ((-1.3, -0.12), (1.3, -0.12), (1.3, 0.12), (-1.3, 0.12))])
        for rail in SIDES:
            x = side * TRACK + rail * GAUGE
            strip(line, FRAME, (x - 0.15, x + 0.15), (4.9, TIES[0]), "lrbfk")
            strip(line, RAILS, (x - 0.05, x + 0.05), (TIES[1], RAIL), "lrtfk")
        x = side * (TRACK - 1.18)
        strip(line, RAILS, (x - 0.06, x + 0.06), (TIES[1], RAIL + 0.08), "lrtfk")
        a, b = sorted(side * x for x in WALK)
        strip(line, BOARDS, (a, b), (5.88, 6.2))
        outer = side * (WALK[1] - 0.06)
        for z in (6.7, 7.25):
            strip(line, FRAME, (outer - 0.03, outer + 0.03), (z - 0.03, z + 0.03), "lrtb")
        for s in (1.5, 4.5, 7.5, 10.5):
            pipe(line, FRAME, (outer - 0.035, outer + 0.035), (6.2, 7.25), (s - 0.035, s + 0.035))
    line.bar(FRAME, (-BENT - 0.3, BENT + 0.3), (CLEAR, 5.88), (5.73, 6.27))
    return p


def strip(line, colour, across, up, edges="lrtbfk"):
    """A bar from end to end of a straight piece: left, right, top, bottom, front and back, as asked for."""
    (a, b), (low, high) = across, up
    faces = {"l": ((a, low, 1), (a, low, 0), (a, high, 0), (a, high, 1)), "r": ((b, low, 0), (b, low, 1), (b, high, 1), (b, high, 0)),
             "t": ((a, high, 0), (b, high, 0), (b, high, 1), (a, high, 1)), "b": ((a, low, 1), (b, low, 1), (b, low, 0), (a, low, 0)),
             "f": ((a, low, 0), (b, low, 0), (b, high, 0), (a, high, 0)), "k": ((b, low, 1), (a, low, 1), (a, high, 1), (b, high, 1))}
    for edge in edges:
        inlay.face(line.p, colour, [line.at(k * line.long, off, z) for off, z, k in faces[edge]])


def pipe(line, colour, across, up, along):
    """An upright with four sides and no ends."""
    (a, b), (low, high), (s0, s1) = across, up, along
    loop = ((a, s0), (b, s0), (b, s1), (a, s1))
    for (x0, t0), (x1, t1) in zip(loop, loop[1:] + loop[:1]):
        inlay.face(line.p, colour, [line.at(t0, x0, low), line.at(t1, x1, low), line.at(t1, x1, high), line.at(t0, x0, high)])


@piece("ElevatedCrossing")
def elevated_crossing():
    """Thirty-six metres in one span, for where a street passes under: columns only near its ends, and a deep girder outside each walk."""
    p = lib.Prop("GR_ElevatedCrossing_01")
    line = Line(p, 36.0)
    for s in (1.5, 34.5):
        bent(line, s)
    tracks(line)
    for side in SIDES:
        x = side * 4.85
        line.bar(FRAME, (x - 0.05, x + 0.05), (4.85, 7.5), (1.0, 35.0))
        for z in (4.75, 7.5):
            line.bar(FRAME, (x - 0.24, x + 0.24), (z, z + 0.1), (1.0, 35.0))
        for k in range(18):
            s = 1.0 + 34.0 * k / 17
            s = min(max(s, 1.05), 34.95)
            line.bar(FRAME, (x - 0.2, x + 0.2), (4.85, 7.5), (s - 0.05, s + 0.05))
    for s in (6.0, 12.0, 18.0, 24.0, 30.0):                                  # floor beams between the two deep girders
        line.bar(FRAME, (-4.8, 4.8), (4.86, 5.7), (s - 0.08, s + 0.08))
    return p


@piece("ElevatedCorner")
def elevated_corner():
    """A quarter turn of elevated railway, from the street in front round to the street on the right, on columns that keep off both roadways

    of the crossing: in its middle a girder reaches right across, from one sidewalk corner to the one opposite."""
    p = lib.Prop("GR_ElevatedCorner_01")
    line = Line(p, RADIUS * pi / 2, RADIUS)
    for s in (2.5, line.long - 2.5):
        bent(line, s)
    mid, near, far = line.long / 2, RADIUS - CORNER[0], RADIUS - CORNER[1]   # one long girder from sidewalk corner to sidewalk corner
    column(line, mid, near, -1)
    column(line, mid, far, 1)
    girder(line, mid, (far - 0.3, near + 0.3), 15)
    tracks(line)
    return p


def flip(side):
    """A turn of the plan about the middle, so that one platform is the other one turned round."""
    return (lambda x, y: (x, y)) if side > 0 else (lambda x, y: (-x, -y))


def box(p, colour, at, lo, hi):
    (x0, y0), (x1, y1) = at(lo[0], lo[1]), at(hi[0], hi[1])
    lib.block(p, colour, (min(x0, x1), min(y0, y1), lo[2]), (max(x0, x1), max(y0, y1), hi[2]))


def beam(p, colour, at, a, b, radius, n=4):
    lib.rod(p, colour, (*at(a[0], a[1]), a[2]), (*at(b[0], b[1]), b[2]), radius, n=n)


def canopy(p, at, y0, y1, outer=1.75):
    """A gull-winged roof of corrugated metal on a row of posts, over one length of a platform; `outer` is how far it reaches towards the back."""
    mid, half, top = 5.7, 1.75, 10.75
    lift = top + 0.35 * outer / half
    section = [(mid - half, top + 0.35), (mid, top), (mid + outer, lift), (mid + outer, lift + 0.1), (mid, top + 0.12), (mid - half, top + 0.45)]
    lib.skin(p, GREEN, [[(*at(x, y), z) for x, z in section] for y in (y0, y1)])
    n = max(2, round((y1 - y0) / 4.5))
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n
        box(p, WHITE, at, (mid - 0.09, y - 0.09, FLOOR), (mid + 0.09, y + 0.09, top + 0.05))
        for d in SIDES:                                                      # curved brackets, as two straight arms
            beam(p, WHITE, at, (mid, y, top - 0.9), (mid + d * 1.1, y, top + 0.2), 0.05)
        box(p, WARM, at, (mid - 0.5, y + 0.3, top - 0.12), (mid + 0.5, y + 0.42, top + 0.03))
        beam(p, WHITE, at, (mid, y, top - 0.06), (mid, y + 0.36, top - 0.06), 0.04)


def platform(p, at):
    """One platform: boards on beams, a pale edge strip, a back rail, three lengths of canopy, and what stands on it."""
    x0, x1 = PLATFORM
    box(p, BOARDS, at, (x0 + 0.5, -18.0, FLOOR - 0.14), (x1, 18.0, FLOOR))
    box(p, AMBER_EDGE, at, (x0, -18.0, FLOOR - 0.14), (x0 + 0.5, 18.0, FLOOR))
    box(p, FRAME, at, (x0 + 0.15, -18.0, FLOOR - 0.5), (x0 + 0.35, 18.0, FLOOR - 0.14))
    for y in (-12.0, -6.0, 0.0, 6.0, 12.0):                                  # cross beams out over the columns
        box(p, FRAME, at, (x0 + 0.35, y - 0.12, FLOOR - 0.45), (x1, y + 0.12, FLOOR - 0.14))
    for y in (-12.0, 0.0, 12.0):
        box(p, FRAME, at, (BENT - 0.15, y - 0.15, 5.88), (BENT + 0.15, y + 0.15, FLOOR - 0.45))
    box(p, FRAME, at, (BENT - 0.1, -18.0, FLOOR - 0.75), (BENT + 0.1, 18.0, FLOOR - 0.45))
    railings(p, at)
    canopy(p, at, -16.0, -HOUSE - 0.6)
    canopy(p, at, HOUSE + 0.6, 16.0)
    canopy(p, at, -HOUSE - 0.6, HOUSE + 0.6, 1.15)                           # before the house, short of its eave
    furniture(p, at, x1)


def railings(p, at):
    """The railing along a platform's back, left open at the house, and at its two ends."""
    x0, x1 = PLATFORM
    for a, b in ((-18.0, -HOUSE), (HOUSE, 18.0)):
        for z in (FLOOR + 0.15, FLOOR + 0.6, FLOOR + 1.1):
            box(p, BLACK, at, (x1 - 0.08, a, z - 0.03), (x1 - 0.02, b, z + 0.03))
        for k in range(8):
            y = a + 0.05 + (b - a - 0.1) * k / 7
            box(p, BLACK, at, (x1 - 0.09, y - 0.03, FLOOR), (x1 - 0.01, y + 0.03, FLOOR + 1.13))
    for y in (-18.0, 17.94):                                                 # the two ends
        for z in (FLOOR + 0.6, FLOOR + 1.1):
            box(p, BLACK, at, (x0 + 1.0, y, z - 0.03), (x1 - 0.09, y + 0.06, z + 0.03))
        box(p, BLACK, at, (x0 + 1.0, y, FLOOR), (x0 + 1.06, y + 0.06, FLOOR + 1.13))


def furniture(p, at, x1):
    """Two benches and four name boards along a platform's back rail."""
    for y in (-10.5, 10.5):
        box(p, WOOD, at, (x1 - 0.75, y - 0.9, FLOOR + 0.42), (x1 - 0.3, y + 0.9, FLOOR + 0.48))
        for d in SIDES:
            box(p, BLACK, at, (x1 - 0.7, y + d * 0.7 - 0.03, FLOOR), (x1 - 0.35, y + d * 0.7 + 0.03, FLOOR + 0.42))
    for y in (-14.5, -7.0, 7.0, 14.5):
        box(p, "label_blue", at, (x1 - 0.15, y - 0.9, FLOOR + 1.5), (x1 - 0.09, y + 0.9, FLOOR + 1.95))
        box(p, WHITE, at, (x1 - 0.17, y - 0.6, FLOOR + 1.68), (x1 - 0.15, y + 0.6, FLOOR + 1.78))
        for d in SIDES:
            box(p, BLACK, at, (x1 - 0.09, y + d * 0.7 - 0.03, FLOOR), (x1 - 0.03, y + d * 0.7 + 0.03, FLOOR + 1.9))


AMBER_EDGE = "paint_yellow"
STAIR = (10.25, 11.35)                                                       # the stairs, on the sidewalk's outer part
HOUSE, HOUSE_BACK = 3.6, 11.6                                                # half the length of the station house, and how far out it reaches


def station_house(p, at):
    """The pressed-metal house between platform and stairs, on legs over the sidewalk: pilasters, big windows, a hipped roof."""
    x0, x1 = PLATFORM[1], HOUSE_BACK
    wall, trim = "enamel_cream", GREEN
    base = [at(x, y) for x, y in ((x0, -HOUSE), (x1, -HOUSE), (x1, HOUSE), (x0, HOUSE))]
    house = Block(p, base)
    low, top = FLOOR - 0.35, FLOOR + 3.3
    house.lid(FRAME, low, up=False)
    front, outer, back, inner = house.sides                                  # front and back open on to the stairs, `outer` looks over the sidewalk
    for side in (front, back):
        cols = ((0.4, 2.2), (2.8, 3.95)) if side is front else ((0.25, 1.4), (2.0, 3.8))
        door = 1 if side is front else 0                                     # the opening on to the stairs
        side.grid(wall, (low, top), cols, [(FLOOR + 0.02, FLOOR + 2.5)], 0.15, fill=kit.only((BLACK,), (door, 0)), bars=(trim, "cross"))
    outer.grid(wall, (low, top), bays(0.3, outer.wide - 0.3, 3, 1.5), [(FLOOR + 0.9, FLOOR + 2.6)], 0.15, bars=(trim, "cross"))
    inner.grid(wall, (low, top), bays(0.3, inner.wide - 0.3, 3, 1.5), [(FLOOR + 0.02, FLOOR + 2.5)], 0.15, fill=kit.only((BLACK,), (1, 0)), bars=(trim, "cross"))
    for side in (outer, inner):
        for k in range(4):
            u = min(max(side.wide * k / 3, 0.14), side.wide - 0.14)
            side.slab(trim, (u - 0.14, u + 0.14), (FLOOR, top - 0.3), 0.08)
    house.ledge(trim, FLOOR - 0.35, 0.25, 0.1)
    house.cornice(trim, top - 0.3, 0.4, 0.35)
    kit.hip_roof(house, GREEN, top + 0.1, 1.3, 0.45, 2.0, 0.12, trim)
    x = x1 - 1.1
    for y in (-HOUSE + 0.4, HOUSE - 0.4):
        box(p, FRAME, at, (x - 0.12, y - 0.12, 0.25), (x + 0.12, y + 0.12, low))
        box(p, CONCRETE, at, (x - 0.3, y - 0.3, 0.0), (x + 0.3, y + 0.3, 0.25))


def stairs(p, at, way):
    """A covered stair from the house down to the sidewalk, along the street: `way` is -1 towards the front."""
    x0, x1 = STAIR
    n, rise = 42, FLOOR / 42                                                 # 18 cm up and 30 cm on at a step
    run = 12.6 / n

    def spot(k):
        return way * (HOUSE + run * k)
    def under(y):
        """The height of the roof's underside over y."""
        return FLOOR + 2.55 - (abs(y) - HOUSE + 0.02) / (run * n + 0.32) * (FLOOR + 0.1)

    def across(y, z):
        return [(*at(x0, y), z), (*at(x1, y), z)]

    def steps(lower, upper, inside):
        """A face of the flight over its whole width, turned away from the point `inside` it."""
        p.poly(DARK, across(*lower) + across(*upper)[::-1], away_from=Vector((*at((x0 + x1) / 2, inside[0]), inside[1])))
    for k in range(n):                                                       # a riser and the tread it leads down to
        z = FLOOR - rise * k
        if k:                                                                # the first one is the wall of the house
            steps((spot(k), z), (spot(k), z - rise), (spot(k) - way, z - 0.5))
        if k < n - 1:
            steps((spot(k), z - rise), (spot(k + 1), z - rise), (spot(k), z - 1.0))
    steps((spot(0), FLOOR - 0.3), (spot(n * (1 - 0.3 / FLOOR)), 0.0), (spot(n / 2), FLOOR / 2 + 1.0))
    for x in (x0, x1):
        board = [(spot(0), FLOOR - 0.42), (spot(n * (1 - 0.42 / FLOOR)), 0.0), (spot(n), 0.0), (spot(n), 0.04), (spot(0), FLOOR + 0.04)]
        rail = [(spot(0), FLOOR + 0.95), (spot(n), 0.95), (spot(n), 1.05), (spot(0), FLOOR + 1.05)]
        for colour, line in ((FRAME, board), (BLACK, rail)):
            lib.skin(p, colour, [[(*at(x + d, y), z) for y, z in line] for d in (-0.05, 0.05)])
        for k in range(0, n + 1, 6):
            y, z = spot(k) - way * 0.04, FLOOR - rise * k
            beam(p, BLACK, at, (x, y, max(0.0, z - 0.2)), (x, y, z + 1.0), 0.03)
        for k in (12, 27, n):                                                # posts for the roof, the lowest down to the sidewalk
            y = spot(k) - way * 0.1
            beam(p, FRAME, at, (x, y, 0.0), (x, y, under(y) + 0.05), 0.06)
    roof = [(spot(0) - way * 0.02, FLOOR + 2.55), (spot(n) + way * 0.3, 2.45), (spot(n) + way * 0.3, 2.57), (spot(0) - way * 0.02, FLOOR + 2.67)]
    lib.skin(p, GREEN, [[(*at(x, y), z) for y, z in roof] for x in (x0 - 0.2, x1 + 0.2)])
    sign = sorted((spot(n) + way * 0.3, spot(n) + way * 0.38))
    box(p, "label_blue", at, (x0 - 0.1, sign[0], 2.3), (x1 + 0.1, sign[1], 2.75))


@piece("ElevatedStation")
def elevated_station():
    """An old station on the elevated railway: two platforms with gull-winged canopies, a pressed-metal house each, and covered stairs to the street."""
    p = lib.Prop("GR_ElevatedStation_01")
    line = Line(p, 36.0)
    for s in (6.0, 18.0, 30.0):
        bent(line, s)
    tracks(line, walk=False)
    for side in SIDES:
        at = flip(side)
        platform(p, at)
        station_house(p, at)
        for way in SIDES:
            stairs(p, at, way)
    return p


# ===== The cars ===================================================================================================

LONG, WIDE, BELT = 7.3, 1.42, (1.85, 2.85)                                   # half a car's length and width, and the upright band the windows are in
PROFILE = ((1.3, 0.98), (1.32, 1.1), (WIDE, BELT[0]), (WIDE, BELT[1]), (1.27, 3.3), (0.85, 3.58), (0.3, 3.66))
DOORS = (-3.05, 3.05)                                                        # the middle of each pair of doors
TRUCKS = (-5.13, 5.13)


def ring(y, narrow=1.0):
    half = [(x * narrow, z) for x, z in PROFILE]
    return [(x, y, z) for x, z in half] + [(-x, y, z) for x, z in half[::-1]]


def truck(p, y):
    """A four-wheeled truck: frames outside the wheels, a beam across."""
    lib.block(p, DARK, (-0.94, y - 0.3, 0.35), (0.94, y + 0.3, 0.98))
    for side in SIDES:
        x = sorted((side * 0.92, side * 1.08))
        lib.block(p, DARK, (x[0], y - 1.45, 0.32), (x[1], y + 1.45, 0.6))
        for d in (-0.99, 0.99):
            lib.lathe(p, "metal_dark", [(side * 0.72 - 0.07, 0.355), (side * 0.72 + 0.07, 0.355)], centre=(y + d, 0.345), axis="x", n=10, phase=pi / 10)
            lib.rod(p, DARK, (-0.95, y + d, 0.355), (0.95, y + d, 0.355), 0.07, n=4)


def collared(side, across, up, out, back):
    """A pane standing off what is behind it, closed round its edge in the dark frame's color."""
    (u0, u1), (v0, v1) = across, up
    for a, b in (((u1, v0), (u0, v0)), ((u1, v1), (u1, v0)), ((u0, v1), (u1, v1)), ((u0, v0), (u0, v1))):
        side.face(BLACK, [(*a, out), (*b, out), (*b, back), (*a, back)])
    side.pane(across, up, out)


def leaf(side, colour, across, high, out, back):
    """A plate on the car's side from the floor up to `high`, bent where the side leans in below the windows, with its edges."""
    low, belt = PROFILE[1][1], BELT[0]
    lean, (a, b) = PROFILE[1][0] - WIDE, across
    front = [(low, lean + out), (belt, out), (high, out)]
    rear = [(low, lean + back), (belt, back), (high, back)]
    for k in (0, 1):
        (v0, o0), (v1, o1), (_, i0), (_, i1) = front[k], front[k + 1], rear[k], rear[k + 1]
        side.face(colour, [(a, v0, o0), (b, v0, o0), (b, v1, o1), (a, v1, o1)])
        side.face(colour, [(a, v1, o1), (a, v1, i1), (a, v0, i0), (a, v0, o0)])
        side.face(colour, [(b, v0, o0), (b, v0, i0), (b, v1, i1), (b, v1, o1)])
    for (v, o), (_, i), turn in ((front[0], rear[0], -1), (front[2], rear[2], 1)):
        side.face(colour, [(a, v, o), (b, v, o), (b, v, i), (a, v, i)][::turn])


def doorway(side, u):
    """A pair of sliding doors with a pane in each, following the car's side where it leans in below the windows."""
    leaf(side, BLACK, (u - 0.74, u + 0.74), BELT[1] + 0.08, 0.01, 0.0)       # a dark frame, and the two leaves on it
    for a, b in ((u - 0.68, u - 0.02), (u + 0.02, u + 0.68)):
        leaf(side, END, (a, b), BELT[1] + 0.05, 0.02, 0.01)
        collared(side, (a + 0.14, b - 0.14), (BELT[0] + 0.02, BELT[1] - 0.05), 0.035, 0.02)
    side.box(WARM, (u - 0.1, u + 0.1), (BELT[1] + 0.1, BELT[1] + 0.16), 0.03, -0.1)


def long_side(side, doors):
    """A long side of a car: two pairs of doors, dark window bands between them, a lit sign over the middle."""
    for y in doors:
        doorway(side, LONG + y)
    spans = ((0.95, LONG + doors[0] - 0.85), (LONG + doors[0] + 0.85, LONG + doors[1] - 0.85), (LONG + doors[1] + 0.85, 2 * LONG - 0.95))
    for (a, b), n in zip(spans, (2, 3, 2)):
        side.slab(BLACK, (a, b), (BELT[0] + 0.03, BELT[1] - 0.05), 0.012)
        for u0, u1 in bays(a, b, n, (b - a) / n - 0.1):
            collared(side, (u0, u1), (BELT[0] + 0.1, BELT[1] - 0.12), 0.024, 0.012)
    side.slab(AMBER, (LONG - 0.75, LONG + 0.75), (BELT[1] - 0.04, BELT[1]), 0.02)


def body(p, cab):
    """A stainless car: the shell, its stripes and side windows, doors, trucks, and a roof with two cooling units."""
    stations = [(-LONG, 0.9), (-LONG + 0.3, 1.0), (LONG - 0.3, 1.0), (LONG, 0.9)]
    last = len(PROFILE) * 2 - 1

    def paint(band, k):
        if k == last:
            return DARK
        if 3 <= k <= last - 5:
            return ROOFING
        return SKIN if band == 1 and k not in (0, last - 1) else END
    rings = [ring(y, narrow) for y, narrow in stations]
    inlay.shell(p, [r[::-1] for r in rings], lambda band, k: paint(band, (last - 1 - k) % (last + 1)), (END, END))
    for side, doors in ((Side(p, (WIDE, -LONG), (WIDE, LONG)), DOORS), (Side(p, (-WIDE, LONG), (-WIDE, -LONG)), DOORS)):
        long_side(side, doors)
    for y in TRUCKS:
        truck(p, y)
    lib.block(p, DARK, (-1.0, -3.2, 0.45), (1.0, 3.2, 0.98))                 # the gear under the floor
    for y in (-3.6, 3.6):
        lib.block(p, ROOFING, (-0.75, y - 1.1, 3.55), (0.75, y + 1.1, 3.8), 0.08)
    for end in SIDES:
        y = sorted((end * LONG, end * (LONG + 0.2)))
        lib.block(p, BLACK, (-0.16, y[0], 0.55), (0.16, y[1], 0.85))
        lib.block(p, BLACK, (-0.1, min(end * (LONG - 0.5), end * LONG), 0.6), (0.1, max(end * (LONG - 0.5), end * LONG), 0.98))
    nose(Side(p, (-1.3, -LONG), (1.3, -LONG)), cab)
    nose(Side(p, (1.3, LONG), (-1.3, LONG)), False)


SKIN, END, ROOFING = STEEL, "office_grey", "fabric_grey"


def nose(side, cab):
    """An end of a car: a door with a pane, and on a cab a dark mask with two windscreens, a lit sign and lamps."""
    mid = side.wide / 2
    if cab:
        side.slab(BLACK, (mid - 1.08, mid + 1.08), (1.8, 3.2), 0.03)
        for a, b in ((mid - 1.0, mid - 0.42), (mid + 0.42, mid + 1.0)):
            collared(side, (a, b), (1.92, 2.8), 0.045, 0.03)
        side.slab(AMBER, (mid - 0.75, mid + 0.75), (2.92, 3.12), 0.045, 0.03)
        for a in (mid - 1.0, mid + 0.68):
            side.box(WARM, (a, a + 0.32), (1.42, 1.58), 0.05, -0.05)
            side.box("glow_red", (a + 0.06, a + 0.26), (1.22, 1.32), 0.05, -0.05)
    side.slab(SKIN, (mid - 0.36, mid + 0.36), (1.0, 2.82), 0.06)
    collared(side, (mid - 0.24, mid + 0.24), (1.95, 2.68), 0.075, 0.06)
    if not cab:
        for a in (mid - 0.5, mid + 0.44):                                    # hand rails beside the door between cars
            side.slab(BLACK, (a, a + 0.06), (1.1, 2.4), 0.08)


@piece("ElevatedCar")
def elevated_car():
    """A stainless-steel train car with a driver's cab in front."""
    p = lib.Prop("GV_ElevatedCar_01")
    body(p, True)
    return p


@piece("ElevatedCarMiddle")
def elevated_car_middle():
    """The same car without a cab, for the middle of a train."""
    p = lib.Prop("GV_ElevatedCar_02")
    body(p, False)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
