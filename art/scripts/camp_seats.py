"""Camp seats and tables: folding chairs, a tripod stool, log benches, folding tables and a picnic table.

Run:  blender --python art/scripts/camp_seats.py
Sizes and parts are in docs/assets/briefs/camping.md. Front is -Y. The tubes of a folding frame pass side by side and are pinned
where they cross; cloth is a closed sheet 6 mm thick that sags between its seams.
"""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camp_cook as cook
import camp_fire as fire
import camp_lib as cloth
import fresh_lib as lib
import nature_lib as nat
import nature_wood as wood
from fresh_lib import Prop, block, prism
from mathutils import Vector

FRAME, STEEL, PAD = "metal_dark", "metal_galv", "rubber"
BLUE, GREEN, RED, CANVAS = "truck_blue", "fabric_green", "barn_red", "tan"
PINE, OAK, BARK = "wood_light", "wood_dark", "bark"
UP = Vector((0, 0, 1))
THICK = 0.006

PIECES, piece = lib.registry()


def _cross(p, first, second, radius, colour=FRAME, n=6, bolt=True):
    """Two rods, each (low, high), crossing in one upright plane: they pass side by side, just touching, pinned where they cross."""
    a, b, c, d = (Vector(v) for v in (*first, *second))
    way = (b - a).cross(d - c).normalized()
    shift = way * (radius * 0.96)
    cloth.tube(p, colour, [a + shift, b + shift], radius, n=n)
    cloth.tube(p, colour, [c - shift, d - shift], radius, n=n)
    if bolt:
        t = _meet(a, b, c, d)
        at = a.lerp(b, t)
        cloth.tube(p, STEEL, [at + way * radius * 2.3, at - way * radius * 2.3], radius * 0.55, n=6)
    return a.lerp(b, _meet(a, b, c, d))


def _meet(a, b, c, d):
    """How far along a-b the two rods cross."""
    u, v, w = b - a, d - c, a - c
    uu, uv, vv = u.dot(u), u.dot(v), v.dot(v)
    return (uv * v.dot(w) - vv * u.dot(w)) / (uu * vv - uv * uv)


def _foot(p, x, y, radius=0.022):
    cook.turned(p, [(0.0, radius), (0.014, radius), (0.024, radius * 0.6)], [PAD, PAD], n=8, centre=(x, y), caps=(PAD, PAD))


def _joint(p, at, half=0.018):
    x, y, z = at
    block(p, PAD, (x - half, y - half, z - half), (x + half, y + half, z + half), cut=0.006)


def _sling(p, colour, corners, sag, way=(0, 0, -1), inside=None, stripe=None, cells=(4, 4)):
    """A panel of cloth between four corners (low left, low right, high right, high left), bellying `sag` along `way`."""
    nu, nv = cells
    sheet = cloth.Cloth()
    sheet.grid(cloth.panel(corners, nu, nv, sag, way), lambda i, j: stripe if stripe and j in (0, nu - 1) else colour)
    sheet.commit(p, thick=THICK, inside=inside, up=inside is None)


# ---- chairs ------------------------------------------------------------------------------------------------------------------------

@piece("CampChair01")
def quad_chair():
    """A quad-fold camp chair: crossed tubes on all four sides, a sling seat, a sling back and cloth arms."""
    p = Prop("CP_CampChair_01")
    feet = {(s, f): Vector((0.34 * s, 0.25 * f, 0.016)) for s in (-1, 1) for f in (-1, 1)}
    tops = {(s, f): Vector((0.29 * s, 0.22 * f, 0.48)) for s in (-1, 1) for f in (-1, 1)}
    for f in (-1, 1):
        _cross(p, (feet[-1, f], tops[1, f]), (feet[1, f], tops[-1, f]), 0.0095)
    for s in (-1, 1):
        _cross(p, (feet[s, -1], tops[s, 1]), (feet[s, 1], tops[s, -1]), 0.0095)
    for key, at in feet.items():
        _foot(p, at.x, at.y, 0.028)
        _joint(p, tops[key])
    seat = [tops[-1, -1], tops[1, -1], tops[1, 1], tops[-1, 1]]
    _sling(p, BLUE, seat, 0.048)

    def back(s, z):
        t = (z - 0.48) / 0.45
        return Vector(((0.29 + 0.012 * t) * s, 0.22 + 0.09 * t, z))

    for s in (-1, 1):
        cloth.tube(p, FRAME, [back(s, 0.48), back(s, 0.93)], 0.011, n=6)
        cloth.tube(p, PAD, [back(s, 0.915), back(s, 0.936)], 0.0135, n=6)
        head = Vector((0.405 * s, -0.215, 0.645))
        cloth.tube(p, FRAME, [tops[s, -1], head], 0.0095, n=6)
        _joint(p, head, 0.014)
        rear = back(s, 0.66)
        wide = Vector((0.036, 0, 0))
        _sling(p, BLUE, [head - wide, head + wide, rear + wide * 0.6, rear - wide * 0.6], 0.014, cells=(2, 3))
    _sling(p, BLUE, [back(-1, 0.6), back(1, 0.6), back(1, 0.91), back(-1, 0.91)], 0.04, way=(0, 1, 0), inside=(0, 2.0, 0.75),
           cells=(4, 3))
    return p


@piece("CampChair02")
def low_chair():
    """A low beach-style chair: a crossed frame on each side, a sling seat and back, flat wooden arms."""
    p = Prop("CP_CampChair_02")
    for s in (-1, 1):
        x = 0.28 * s
        low_f, low_b = Vector((x, -0.27, 0.016)), Vector((x, 0.27, 0.016))
        top_f, top_b = Vector((x, -0.23, 0.26)), Vector((x, 0.19, 0.25))
        _cross(p, (low_f, top_b), (low_b, top_f), 0.011)
        for at in (low_f, low_b):
            _foot(p, at.x, at.y, 0.027)
        for at in (top_f, top_b):
            _joint(p, at, 0.02)
        head = Vector((x, -0.23, 0.42))
        high = Vector((x, 0.36, 0.74))
        cloth.tube(p, FRAME, [top_f, head], 0.01, n=6)
        cloth.tube(p, FRAME, [top_b, high], 0.012, n=6)
        cloth.tube(p, PAD, [high.lerp(top_b, 0.03), high.lerp(top_b, -0.012)], 0.0145, n=6)
        rest = top_b.lerp(high, (0.425 - 0.25) / 0.49)
        block(p, PINE, (x - 0.032, -0.265, 0.418), (x + 0.032, rest.y + 0.008, 0.44), cut=0.007)

    def back(s, z):
        return Vector((0.28 * s, 0.19 + 0.17 * (z - 0.25) / 0.49, z))

    for y in (-0.27, 0.27):
        cloth.tube(p, FRAME, [(-0.28, y, 0.016), (0.28, y, 0.016)], 0.01, n=6)
    seat = [(-0.28, -0.23, 0.26), (0.28, -0.23, 0.26), (0.28, 0.19, 0.25), (-0.28, 0.19, 0.25)]
    _sling(p, RED, seat, 0.02, stripe=CANVAS)
    _sling(p, RED, [back(-1, 0.33), back(1, 0.33), back(1, 0.72), back(-1, 0.72)], 0.035, way=(0, 1, 0), inside=(0, 2.0, 0.5),
           stripe=CANVAS)
    return p


@piece("CampChair03")
def director_chair():
    """A director's chair: wooden side frames joined by crossed boards, a canvas seat and back band and wooden arms."""
    p = Prop("CP_CampChair_03")
    for s in (-1, 1):
        x = 0.27 * s
        block(p, OAK, (x - 0.022, -0.25, 0.0), (x + 0.022, 0.25, 0.04), cut=0.008)
        block(p, OAK, (x - 0.019, -0.219, 0.035), (x + 0.019, -0.181, 0.66), cut=0.006)
        block(p, OAK, (x - 0.019, 0.181, 0.035), (x + 0.019, 0.219, 0.9), cut=0.008)
        block(p, PINE, (x - 0.037, -0.26, 0.652), (x + 0.037, 0.21, 0.678), cut=0.008)
        block(p, OAK, (x - 0.034 * s - 0.016, -0.2, 0.445), (x - 0.034 * s + 0.016, 0.2, 0.475), cut=0.006)
    for y in (-0.2, 0.2):
        _cross(p, (Vector((-0.255, y, 0.03)), Vector((0.236, y, 0.455))), (Vector((0.255, y, 0.03)), Vector((-0.236, y, 0.455))),
               0.012, colour=OAK)
    seat = [(-0.222, -0.19, 0.466), (0.222, -0.19, 0.466), (0.222, 0.19, 0.466), (-0.222, 0.19, 0.466)]
    _sling(p, GREEN, seat, 0.035)
    band = [(-0.258, 0.2, 0.72), (0.258, 0.2, 0.72), (0.258, 0.2, 0.87), (-0.258, 0.2, 0.87)]
    _sling(p, GREEN, band, 0.03, way=(0, 1, 0), inside=(0, 2.0, 0.8), cells=(4, 2))
    return p


@piece("CampStool01")
def stool():
    """A tripod stool: three legs passing each other in a ring, with a triangle of canvas on their tops."""
    p = Prop("CP_CampStool_01")
    lash, radius = 0.25, 0.012
    axes = fire.tripod_poles(0.2, lash, radius, extra=0.82)
    for low, high in axes:
        cloth.tube(p, OAK, [low, high], radius, n=7)
        _foot(p, low.x, low.y, 0.018)
    tops = [high for _, high in axes]
    at = [low.lerp(high, lash / high.z) for low, high in axes]
    reach = max(Vector((v.x, v.y)).length for v in at)
    cook.torus(p, STEEL, (0, 0, lash), reach + radius * 0.8, 0.0055, n=12, m=5)
    middle = sum(tops, Vector()) / 3 - UP * 0.02
    sheet = cloth.Cloth()
    steps = 4
    for k in range(3):
        a, b = tops[k], tops[(k + 1) % 3]
        rim = [a.lerp(b, i / max(1, steps)) for i in range(steps + 1)]
        for i, point in enumerate(rim):
            rim[i] = point + (middle - point).normalized() * 0.018 * sin(pi * i / max(1, steps))
        half = [point.lerp(middle, 0.5) - UP * 0.012 for point in rim]
        for i in range(steps):
            sheet.face((rim[i], rim[i + 1], half[i + 1], half[i]), CANVAS)
            sheet.face((half[i], half[i + 1], middle), CANVAS)
    sheet.commit(p, thick=THICK, up=True)
    for top in tops:
        _joint(p, top - UP * 0.004, 0.017)
    return p


# ---- log benches -------------------------------------------------------------------------------------------------------------------

def _sawn_end(shell, index, n):
    wood.growth_rings(shell, index, wood.end_bands(n, mid=8, core=6), PINE, shift=(0.0, 0.01, -0.012))


@piece("LogBench01")
def log_bench():
    """A fallen log with its top hewn flat to sit on."""
    p = Prop("CP_LogBench_01")
    n, seat = 14, 0.45
    path = [(-0.8, 0.0, 0.248), (-0.45, 0.012, 0.245), (0.0, -0.008, 0.25), (0.4, 0.006, 0.245), (0.8, 0.0, 0.248)]
    rings = wood.wood_rings(path, (0.275, 0.263, 0.258, 0.265, 0.27), n, 700, rough=0.06)
    for ring in rings:
        for pt in ring:
            pt.z = min(max(pt.z, 0.0), seat)
    hewn = {(seg, k) for seg in range(len(rings) - 1) for k in range(n)
            if all(rings[s][c % max(1, n)].z > seat - 0.001 for s in (seg, seg + 1) for c in (k, k + 1))}
    bark = wood.strips(n, len(rings) - 1, 701)
    shell = nat.Shell().loft(rings, lambda seg, k: PINE if (seg, k) in hewn else bark(seg, k), caps=(BARK, BARK))
    total = len(shell.faces)
    _sawn_end(shell, total - 2, n)
    _sawn_end(shell, total - 1, n)
    shell.commit(p)
    return p


@piece("LogBench02")
def split_bench():
    """Half a split log, flat side up, on two sawn rounds."""
    p = Prop("CP_LogBench_02")
    top, radius = 0.46, 0.175
    def section(x, wide):
        round_ = [Vector((x, cos(pi + pi * i / 8) * radius * wide, top + sin(pi + pi * i / 8) * radius * wide)) for i in range(9)]
        return round_ + [Vector((x, radius * wide * 0.34, top)), Vector((x, -radius * wide * 0.34, top))]

    rings = [section(x, wide) for x, wide in ((-0.75, 0.97), (-0.36, 1.02), (0.0, 0.99), (0.38, 1.03), (0.75, 0.96))]

    def split_colour(seg, k):
        if k >= 8:
            return PINE
        return BARK if (seg + k) % 3 else "log"

    shell = nat.Shell().loft(rings, split_colour, caps=(PINE, PINE))
    shell.commit(p)
    for x in (-0.48, 0.48):
        sides = wood.wood_rings([(x, 0.0, z) for z in (0.0, 0.15, 0.3)], (0.152, 0.14, 0.144), 12, 710 + int(x * 10), rough=0.06)
        for pt in sides[0]:
            pt.z = 0.0
        for pt in sides[-1]:
            pt.z = 0.3
        strip = wood.strips(12, 2, 712)
        stump = nat.Shell().loft(sides, strip, caps=(BARK, BARK))
        _sawn_end(stump, len(stump.faces) - 1, 12)
        stump.commit(p)
    return p


# ---- tables ------------------------------------------------------------------------------------------------------------------------

def _table_end(p, x):
    """The crossed legs at one end of the folding table, with feet and the cleat under the top; returns where they cross."""
    joint = _cross(p, (Vector((x, -0.26, 0.016)), Vector((x, 0.23, 0.668))),
                   (Vector((x, 0.26, 0.016)), Vector((x, -0.23, 0.668))), 0.011)
    for y in (-0.26, 0.26):
        _foot(p, x - 0.0106 if (y < 0) else x + 0.0106, y, 0.024)
    block(p, FRAME, (x - 0.025, -0.265, 0.655), (x + 0.025, 0.265, 0.678), cut=0.004)
    return joint


@piece("FoldingTable01")
def folding_table():
    """A folding table: a flat top on a crossed pair of legs at each end, tied by a stretcher."""
    p = Prop("CP_FoldingTable_01")
    block(p, PINE, (-0.45, -0.3, 0.675), (0.45, 0.3, 0.7), cut=0.006)
    cross = [_table_end(p, x) for x in (-0.37, 0.37)]
    cloth.tube(p, FRAME, cross, 0.009, n=6)
    return p


def _table_side(p, y):
    """One side of the roll-top table: its rail, the crossed legs under it and their feet; returns where the legs cross."""
    block(p, FRAME, (-0.43, y - 0.018, 0.61), (0.43, y + 0.018, 0.635), cut=0.004)
    joint = _cross(p, (Vector((-0.39, y, 0.016)), Vector((0.36, y, 0.615))),
                   (Vector((0.39, y, 0.016)), Vector((-0.36, y, 0.615))), 0.011)
    for x, side in ((-0.39, 1), (0.39, -1)):
        _foot(p, x, y + 0.0106 * side, 0.024)
    return joint


@piece("FoldingTable02")
def roll_table():
    """A roll-top table: separate slats on two rails over a crossed frame at the front and the back."""
    p = Prop("CP_FoldingTable_02")
    count, wide, gap = 11, 0.072, 0.008
    start = -(count * wide + (count - 1) * gap) / 2
    for i in range(count):
        x = start + i * (wide + gap)
        block(p, PINE if i % 2 else OAK, (x, -0.3, 0.632), (x + wide, 0.3, 0.65), cut=0.005)
    cross = [_table_side(p, y) for y in (-0.24, 0.24)]
    cloth.tube(p, FRAME, cross, 0.009, n=6)
    return p


def _end_frame(p, s):
    """One end of the picnic table: bearer, top cleat, splayed legs with their bolts and a brace."""
    inner, outer = sorted((0.63 * s, 0.67 * s))
    block(p, OAK, (inner, -0.74, 0.32), (outer, 0.74, 0.412), cut=0.006)
    block(p, OAK, (inner, -0.36, 0.63), (outer, 0.36, 0.72), cut=0.006)
    x0, x1 = sorted((0.668 * s, 0.712 * s))
    for f in (-1, 1):
        leg = [(0.52 * f, 0.0), (0.64 * f, 0.0), (0.32 * f, 0.72), (0.2 * f, 0.72)]
        prism(p, OAK, leg, x0, x1, bevel=0.006, plane="x")
        for z in (0.355, 0.675):
            y = (0.58 - 0.32 * z / 0.72) * f
            face, out = (x1, 1) if s > 0 else (x0, -1)
            cook.tube(p, STEEL, [(face - 0.002 * out, y, z), (face + 0.008 * out, y, z)], 0.012, n=8)
    low, high = Vector((0.635 * s, 0.0, 0.39)), Vector((0.24 * s, 0.0, 0.722))
    side = (high - low).normalized().cross(Vector((0, 1, 0))) * 0.022
    brace = [low + side, high + side, high - side, low - side]
    prism(p, OAK, [(v.x, v.z) for v in brace], -0.045, 0.045, bevel=0.005, plane="y")


@piece("PicnicTable01")
def picnic_table():
    """A wooden picnic table with its two benches on a pair of splayed end frames."""
    p = Prop("CP_PicnicTable_01")
    for i in range(5):
        y = -0.366 + i * 0.148
        block(p, PINE, (-0.915, y, 0.718), (0.915, y + 0.14, 0.76), cut=0.008)
    for s in (-1, 1):
        block(p, PINE, (-0.915, min(0.48 * s, 0.62 * s), 0.41), (0.915, max(0.48 * s, 0.62 * s), 0.45), cut=0.008)
        block(p, PINE, (-0.915, min(0.63 * s, 0.76 * s), 0.41), (0.915, max(0.63 * s, 0.76 * s), 0.45), cut=0.008)
    for s in (-1, 1):
        _end_frame(p, s)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
