"""A rail crossing, a street name post, two small signs on stakes and a flag pole (docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_signs_more".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, inset, lathe, skin
from fresh_signs import stroke
from fresh_street import _bolts
from mathutils import Vector

GALV, IRON = "metal_galv", "metal_dark"
BOLT = BELL = IRON
RED, WHITE, YELLOW, BLACK, GREEN, NAVY = "label_red", "label_white", "paint_yellow", "black", "tractor_green", "navy"
POLE, BALL, ROPE, STAKE = "metal_galv", "golden", "linen", "wood_light"

PIECES, piece = lib.registry()


def _leaf(p, base, outline, at, thick, marks, edge, inner=()):
    """A thin plate painted alike on both faces: `at(u, v, w)` places a point w towards the front. Walls are left out along the
    upright lines u in `inner`, where another leaf carries on."""
    points, tris = inlay.triangulate(outline, marks)
    used = {}
    for i, j, k, mid in tris:
        colour = inlay.paint_at(mid, base, marks)
        inlay.face(p, colour, [at(*points[n], thick / 2) for n in (i, j, k)])
        inlay.face(p, colour, [at(*points[n], -thick / 2) for n in (k, j, i)])
        for a, b in ((i, j), (j, k), (k, i)):
            used[(a, b)] = True
    for side in used:
        a, b = side
        (au, av), (bu, bv) = points[a], points[b]
        shared = abs(au - bu) < 1e-6 and any(abs(au - cut) < 1e-6 for cut in inner)
        if (b, a) not in used and not shared:
            mu, mv = (au + bu) / 2, (av + bv) / 2
            out = at(mu + bv - av, mv - bu + au, 0) - at(mu, mv, 0)
            inlay.face_towards(p, edge, [at(au, av, thick / 2), at(bu, bv, thick / 2), at(bu, bv, -thick / 2),
                                         at(au, av, -thick / 2)], out)


def _bolt(p, x, z, front, radius=0.022):
    lathe(p, BOLT, [(front - 0.01, radius), (front + 0.002, radius)], centre=(x, z), axis="y", n=6)


def _crossbuck(p, zc):
    """Two white boards with a black edge line, crossed at right angles, one just in front of the other."""
    for deg, front in ((45, -0.082), (-45, -0.101)):
        c, s = cos(radians(deg)), sin(radians(deg))
        place = inlay.plane((0, front, zc), (c, 0, s), (-s, 0, c))
        inlay.slab(p, BLACK, inlay.rect(-0.61, -0.115, 0.61, 0.115), place, 0.02,
                   [(WHITE, inlay.rect(-0.592, -0.097, 0.592, 0.097))], back_colour=WHITE)
    block(p, IRON, (-0.05, -0.063, zc - 0.1), (0.05, -0.03, zc + 0.1))
    for dz in (-0.11, 0.0, 0.11):
        _bolt(p, 0.0, zc + dz, -0.101)


def _crossing_lamp(p, x, z):
    """A red lamp: dark backing disc, the housing behind, the lens in front under its hood."""
    lathe(p, BLACK, [(-0.072, 0.18), (-0.058, 0.18)], centre=(x, z), axis="y", n=20)
    lathe(p, IRON, [(-0.06, 0.09), (0.025, 0.09), (0.06, 0.055)], centre=(x, z), axis="y", n=12)
    lathe(p, RED, [(-0.094, 0.07), (-0.086, 0.095), (-0.07, 0.095)], centre=(x, z), axis="y", n=14)
    angles = [radians(-20 + 220 * k / 9) for k in range(10)]
    outer = [(x + 0.118 * cos(a), z + 0.118 * sin(a)) for a in angles]
    inner = [(x + 0.108 * cos(a), z + 0.108 * sin(a)) for a in angles]
    inlay.ribbon(p, BLACK, outer, inner, -0.2, -0.07, lambda u, up, y: Vector((u, y, up)))


@piece("RailCrossing")
def rail_crossing():
    """A railway crossing post: crossed boards, two red lamps on a crossarm and a bell on top."""
    p = Prop("GR_RailCrossing_01")
    lathe(p, GALV, [(0.0, 0.14), (0.035, 0.14)], n=12)
    _bolts(p, IRON, [(x, y) for x in (-0.08, 0.08) for y in (-0.08, 0.08)], 0.035, 0.018)
    lathe(p, GALV, [(0.03, 0.06), (3.28, 0.06)], n=12)
    lathe(p, BELL, [(3.27, 0.065), (3.29, 0.09), (3.33, 0.085), (3.37, 0.058), (3.393, 0.024), (3.4, 0.008)], n=14)
    _crossbuck(p, 2.72)
    lathe(p, IRON, [(-0.34, 0.025), (0.34, 0.025)], centre=(0.0, 1.95), axis="x", n=8)
    lathe(p, IRON, [(1.9, 0.072), (2.0, 0.072)], n=12)
    for x in (-0.34, 0.34):
        _crossing_lamp(p, x, 1.95)
    return p


def _blade(p, z0, along):
    """One blank street name blade, green with a white edge line on both faces."""
    u = Vector(along)
    normal = u.cross(Vector((0, 0, 1)))
    marks = [(WHITE, inlay.rect(-0.365, z0 + 0.01, 0.365, z0 + 0.14)), (GREEN, inlay.rect(-0.353, z0 + 0.022, 0.353, z0 + 0.128))]
    _leaf(p, GREEN, inlay.rect(-0.375, z0, 0.375, z0 + 0.15), lambda a, b, w: u * a + Vector((0, 0, b)) + normal * w, 0.008,
          marks, GREEN)


@piece("StreetSign")
def street_sign():
    """A street name post: two blank blades crossed one over the other."""
    p = Prop("GR_StreetSign_01")
    lathe(p, GALV, [(0.0, 0.08), (0.025, 0.08)], n=12)
    lathe(p, GALV, [(0.02, 0.035), (2.67, 0.035)], n=12)
    block(p, IRON, (-0.045, -0.045, 2.66), (0.045, 0.045, 2.712), cut=0.006)
    _blade(p, 2.7, (1, 0, 0))
    block(p, IRON, (-0.035, -0.035, 2.838), (0.035, 0.035, 2.862), cut=0.004)
    _blade(p, 2.85, (0, 1, 0))
    return p


def _stake(p, top):
    """A short square stake with a point, its front face at y 0."""
    def ring(half, z):
        return [(-half, 0.012 - half * 0.7, z), (half, 0.012 - half * 0.7, z), (half, 0.012 + half * 0.7, z),
                (-half, 0.012 + half * 0.7, z)]

    skin(p, STAKE, [ring(0.002, 0.0), ring(0.0172, 0.07), ring(0.0172, top)])


def _small_sheet(p, base, outline, marks, screws):
    inlay.slab(p, base, outline, inlay.plane((0, -0.0055, 0), (1, 0, 0), (0, 0, 1)), 0.006, marks, back_colour=GALV)
    for z in screws:
        _bolt(p, 0.0, z, -0.0055, 0.007)


def _hand(cz):
    """An open hand held up: palm, four fingers and the thumb."""
    palm = [(-0.031, cz - 0.056), (0.026, cz - 0.056), (0.034, cz - 0.008), (-0.03, cz - 0.008)]
    polys = [palm]
    for x, top in ((-0.024, 0.047), (-0.007, 0.062), (0.01, 0.056), (0.027, 0.038)):
        polys += stroke([(x, cz - 0.012), (x, cz + top)], 0.012)
    return polys + stroke([(-0.022, cz - 0.04), (-0.054, cz - 0.004)], 0.015)


@piece("YardSign")
def yard_sign():
    """A no trespassing sign on a stake: a raised open hand in a red ring with a bar."""
    p = Prop("GR_Sign_Yard_01")
    cz = 0.475
    _stake(p, 0.597)
    marks = [(RED, inlay.regular(32, 0.109, 0.0, cz)), (WHITE, inlay.regular(32, 0.089, 0.0, cz))]
    marks += [(BLACK, poly) for poly in _hand(cz)]
    marks.append((RED, stroke([(-0.067, cz + 0.067), (0.067, cz - 0.067)], 0.012)[0]))
    _small_sheet(p, WHITE, lib.chamfered(0, cz, 0.18, 0.125, 0.015), marks, (cz - 0.117, cz + 0.117))
    return p


# the radiation symbol as drawn in 10 CFR 20.1901: a disc of radius A, blades from 1.5 A to 5 A, one of them straight down
TREFOIL = 0.0132


def _blade_of_trefoil(cz, heading):
    """A blade 60 degrees wide about `heading` degrees."""
    inside, outside = 1.5 * TREFOIL, 5 * TREFOIL
    angles = [radians(heading - 30 + 60 * k / 6) for k in range(7)]
    outer = [(outside * cos(a), cz + outside * sin(a)) for a in angles]
    return outer + [(inside * cos(a), cz + inside * sin(a)) for a in angles[::-1]]


@piece("WarningSign")
def warning_sign():
    """A radiation warning on a stake: a black trefoil on a yellow triangle."""
    p = Prop("GR_Sign_Warning_01")
    z0, half = 0.32, 0.18
    top = z0 + half * 3 ** 0.5
    centre = z0 + half / 3 ** 0.5
    outline = [(-half, z0), (half, z0), (0.0, top)]
    _stake(p, 0.581)
    marks = [(BLACK, inset(outline, 0.006)), (YELLOW, inset(outline, 0.02)), (BLACK, inlay.regular(20, TREFOIL, 0.0, centre))]
    marks += [(BLACK, _blade_of_trefoil(centre, heading)) for heading in (270, 30, 150)]
    _small_sheet(p, YELLOW, outline, marks, (z0 + 0.03, top - 0.06))
    return p


# the flag: fly length, hoist height, hoist's edge and foot
FLY, HOIST, FLAG_X, FLAG_Z = 1.52, 0.91, 0.088, 4.99
CANTON = 0.4 * FLY
STRIPE = HOIST / 13


def _wave(u):
    return 0.1 * (u / FLY) * sin(2 * pi * 1.2 * u / FLY)


def _flag_marks():
    """Seven red stripes on white, the blue canton at the hoist over the top seven, fifty stars in rows of six and five."""
    marks = [(RED, inlay.rect(0, HOIST - (i + 1) * STRIPE, FLY, HOIST - i * STRIPE)) for i in range(0, 13, 2)]
    marks.append((NAVY, inlay.rect(0, HOIST - 7 * STRIPE, CANTON, HOIST)))
    for row in range(9):
        v = HOIST - (row + 1) * 7 * STRIPE / 10
        for k in range(1 + row % 2, 12, 2):
            u = k * CANTON / 12
            marks.append((WHITE, [(u, v - 0.017), (u + 0.014, v), (u, v + 0.017), (u - 0.014, v)]))
    return marks


def _flag(p):
    """The waving flag in upright strips, each flat, so that the folds are sharp and nothing twists."""
    cuts = [CANTON * k / 12 for k in (0, 1.5, 3.5, 5.5, 7.5, 9.5, 12)]
    cuts += [CANTON + (FLY - CANTON) * k / 7 for k in range(1, 8)]
    marks = _flag_marks()
    for low, high in zip(cuts, cuts[1:]):
        clipped = [(colour, inlay.clip(poly, (low, 0.0), (high, HOIST))) for colour, poly in marks]
        clipped = [(colour, poly) for colour, poly in clipped if len(poly) > 2 and abs(lib.area(poly)) > 1e-6]

        def at(u, v, w, a=low, b=high):
            y = _wave(a) + (_wave(b) - _wave(a)) * (u - a) / (b - a)
            return Vector((FLAG_X + u, y - w, FLAG_Z + v))

        _leaf(p, WHITE, inlay.rect(low, 0.0, high, HOIST), at, 0.006, clipped, WHITE, cuts[1:-1])


@piece("FlagPole")
def flag_pole():
    """A tapered flag pole with a ball top, the halyard from the truck down to a cleat, and the flag clipped to it."""
    p = Prop("GR_FlagPole_01")
    lathe(p, POLE, [(0.0, 0.13), (0.03, 0.13), (0.05, 0.08), (0.12, 0.062)], n=16)
    _bolts(p, IRON, [(0.103 * cos(a), 0.103 * sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], 0.03, 0.014)
    lathe(p, POLE, [(0.1, 0.055), (5.99, 0.03)], n=12)
    lathe(p, POLE, [(5.95, 0.037), (5.995, 0.037)], n=12)
    ball = [(6.045 + 0.055 * sin(radians(a)), max(0.055 * cos(radians(a)), 0.006)) for a in range(-90, 91, 22)]
    ball[-1] = (6.1, 0.006)
    lathe(p, BALL, ball, n=12)
    block(p, IRON, (0.025, -0.012, 5.945), (0.085, 0.012, 5.968))
    inlay.bar(p, ROPE, [(0.072, 0.0, 5.95), (0.078, 0.0, 1.34)], 0.006)
    block(p, IRON, (0.04, -0.016, 1.28), (0.074, 0.016, 1.34), cut=0.004)
    inlay.bar(p, IRON, [(0.08, 0.0, 1.22), (0.08, 0.0, 1.4)], 0.01)
    _flag(p)
    for z in (FLAG_Z + 0.025, FLAG_Z + HOIST - 0.025):
        block(p, IRON, (0.064, -0.012, z - 0.018), (0.098, 0.012, z + 0.018), cut=0.003)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
