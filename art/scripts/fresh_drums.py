"""Drums, a propane cylinder, a fuel can and a rain barrel, drawn from scratch (docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_drums".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, frame, inset, prism, sweep

GALV = "metal_galv"
IRON = "metal_dark"
BLACK = "black"
BLUE = "truck_blue"
RUST = "rust"
RUST_DARK = "rust_dark"
BRASS = "golden"
WHITE = "paint_white"
PETROL = "cloth_red"
YELLOW = "paint_yellow"
BARREL = "roof_green"

PIECES, piece = lib.registry()

SIDES = 16
DRUM_WALL = 0.284
CHIME = 0.292
HOOP = 0.294
HEAD_Z = 0.862
TOP = 0.88


def _drum_outer():
    """(z, radius) up the outside of a 55 gallon drum: chime, two rolling hoops, chime."""
    out = [(0.0, 0.286), (0.006, CHIME), (0.022, CHIME), (0.03, DRUM_WALL)]
    for z in (0.30, 0.59):
        out += [(z - 0.018, DRUM_WALL), (z - 0.008, HOOP), (z + 0.008, HOOP), (z + 0.018, DRUM_WALL)]
    return out + [(0.85, DRUM_WALL), (0.858, CHIME), (0.874, CHIME), (TOP, 0.288)]


def _bungs(p, centre_z):
    """The two plugs of a closed head, each a flange and a raised nut."""
    for x, r in ((-0.19, 0.035), (0.19, 0.018)):
        inlay.turned(p, GALV, [(centre_z - 0.002, r), (centre_z + 0.006, r), (centre_z + 0.008, r * 0.9)], 8, centre=(x, 0))
        inlay.turned(p, IRON, [(centre_z + 0.006, r * 0.55), (centre_z + 0.013, r * 0.5)], 6, centre=(x, 0))


@piece("Drum")
def drum():
    """A closed 55 gallon drum."""
    p = Prop("GC_Drum_01")
    profile = _drum_outer() + [(TOP, 0.28), (HEAD_Z, 0.278)]
    inlay.turned(p, BLUE, profile, SIDES)
    _bungs(p, HEAD_Z)
    return p


def _lid_points(turn):
    """The lid stood on edge (axis along x, its skirt towards -x), as (x, radius) rings."""
    rings = [(-0.02, 0.289), (-0.02, 0.297), (0.006, 0.297), (0.006, 0.0)]
    return [[(x, r * sin(2 * pi * k / 24 + turn), r * cos(2 * pi * k / 24 + turn)) for k in range(24)] for x, r in rings]


def _leaner(tilt):
    """How the loose lid sits: tipped `tilt` radians about Y, its foot on the floor, its top against the drum's right side."""
    def tipped(pt):
        x, y, z = pt
        return (x * cos(tilt) - z * sin(tilt), y, x * sin(tilt) + z * cos(tilt))

    probe = [tipped((x, r * sin(2 * pi * k / 24), r * cos(2 * pi * k / 24))) for x, r in ((-0.026, 0.303), (0.006, 0.297), (-0.02, 0.297), (-0.01, 0.3065)) for k in range(24)]
    lift = -min(q[2] for q in probe)
    profile = _drum_outer()

    def wall(z):
        for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * ((z - z0) / (z1 - z0) if z1 > z0 else 1)
        return 0.0

    shift = max((wall(q[2] + lift) ** 2 - q[1] ** 2) ** 0.5 - q[0] for q in probe if abs(q[1]) < wall(q[2] + lift))

    def place(pt):
        q = tipped(pt)
        return (q[0] + shift, q[1], q[2] + lift)
    return place


@piece("DrumOpen")
def drum_open():
    """An open-head drum: hollow with a rolled rim, its lid with the clamp ring and lever leaning against its side."""
    p = Prop("GC_Drum_Open_01")
    profile = _drum_outer() + [(0.894, 0.29), (0.894, 0.278), (0.874, 0.276), (0.015, 0.276)]
    inlay.turned(p, BLACK, profile, SIDES)
    place = _leaner(radians(15))
    rows = [[place(q) for q in row] for row in _lid_points(0.0)]
    centre = place((0.006, 0, 0))
    inside = place((-0.004, 0, 0))
    for a, b in zip(rows[:3], rows[1:3]):
        for k in range(24):
            inlay.face(p, BLACK, [a[k], b[k], b[(k + 1) % 24], a[(k + 1) % 24]])
    under = [place((-0.004, 0.289 * sin(2 * pi * k / 24), 0.289 * cos(2 * pi * k / 24))) for k in range(24)]
    for k in range(24):
        j = (k + 1) % 24
        inlay.face(p, BLACK, [rows[2][k], centre, rows[2][j]])
        inlay.face(p, BLACK, [under[k], under[j], inside])
        inlay.face(p, BLACK, [rows[0][k], rows[0][j], under[j], under[k]])
    band = [place((-0.01, 0.300 * sin(2 * pi * k / 24), 0.300 * cos(2 * pi * k / 24))) for k in range(24)]
    sweep(p, GALV, band, 0.006, n=4, closed=True)
    lever = [(-0.012, 0.3 * sin(a), 0.3 * cos(a)) for a in (radians(40), radians(52), radians(64), radians(76))]
    sweep(p, GALV, [place((x - 0.008, y * 1.035, z * 1.035)) for x, y, z in lever], 0.007, n=4)
    for x, y, z in (lever[0], lever[-1]):
        sweep(p, IRON, [place((x, y * 0.99, z * 0.99)), place((x - 0.01, y * 1.05, z * 1.05))], 0.009, n=4)
    return p


def _gauss(value, width):
    return 2.718281828 ** -((value / width) ** 2)


def _angle_gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def _crease(angle, z):
    """How deep the front-left crease is here: a slanting fold between the hoops."""
    across = _angle_gap(angle, 228)
    line = z - (0.445 + 0.0022 * ((angle - 228 + 180) % 360 - 180))
    return 0.04 * _gauss(across, 34) * _gauss(line, 0.05)


def _dent(angle, z):
    """How far in the dented drum's wall is at this angle and height."""
    behind = 0.018 * _gauss(_angle_gap(angle, 70), 28) * _gauss(z - 0.43, 0.09)
    return _crease(angle, z) + behind


def _wall_radius(z):
    profile = _drum_outer()
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * ((z - z0) / (z1 - z0) if z1 > z0 else 1)
    return 0.28


def _dented_point(angle, z, radius=None):
    """A point of the dented drum's wall: on the sixteen-sided section, dented, the top chime pushed in above the crease."""
    r = _wall_radius(z) if radius is None else radius
    step = 360 / SIDES
    r *= cos(pi / SIDES) / cos(radians(angle % step - step / 2))
    r -= _dent(angle, z)
    if z > 0.82:
        push = _gauss(_angle_gap(angle, 228), 30)
        r -= 0.035 * push
        z -= 0.026 * push
    return (r * cos(radians(angle)), r * sin(radians(angle)), z)


ARC = radians(1) * DRUM_WALL                      # m of wall per degree: the unrolled wall's horizontal unit


def _unrolled(points):
    return [(a * ARC, z) for a, z in points]


def _rust_patches():
    """Connected patches on the unrolled wall, as (colour, [(angle, height)]) with slanted, uneven outlines."""
    foot = [(360, 0.052), (338, 0.078), (317, 0.046), (287, 0.064), (262, 0.096), (243, 0.058), (214, 0.074), (188, 0.04), (161, 0.069),
            (137, 0.051), (108, 0.088), (86, 0.047), (57, 0.066), (31, 0.043), (0, 0.052)]
    deep = [(360, 0.02), (318, 0.033), (271, 0.018), (249, 0.045), (206, 0.022), (150, 0.031), (101, 0.04), (52, 0.019), (0, 0.02)]
    marks = [(RUST, [(0, 0.0), (360, 0.0)] + foot), (RUST_DARK, [(0, 0.0), (360, 0.0)] + deep)]
    for hoop, angle, wide, drop in ((0.59, 205, 22, 0.13), (0.59, 278, 14, 0.075), (0.59, 40, 16, 0.09), (0.30, 250, 24, 0.115),
                                    (0.30, 320, 14, 0.08), (0.30, 120, 18, 0.1)):
        marks.append((RUST, [(angle - wide, hoop - 0.012), (angle - wide * 0.3, hoop - 0.028), (angle - 2, hoop - drop),
                             (angle + 3, hoop - drop * 0.55), (angle + wide * 0.4, hoop - 0.032), (angle + wide, hoop - 0.006),
                             (angle + wide * 0.7, hoop + 0.014), (angle - wide * 0.6, hoop + 0.011)]))
    marks.append((RUST, [(190, 0.352), (207, 0.384), (226, 0.421), (244, 0.459), (266, 0.507), (259, 0.534), (238, 0.501), (222, 0.466),
                         (204, 0.434), (192, 0.398)]))
    marks.append((RUST_DARK, [(204, 0.39), (222, 0.423), (241, 0.468), (252, 0.497), (236, 0.482), (218, 0.446), (207, 0.418)]))
    marks.append((RUST, [(214, 0.853), (236, 0.846), (251, 0.868), (238, 0.879), (221, 0.876)]))
    return marks


def _dented_wall(p):
    """The wall as one painted surface: a grid fine enough for the dents, the rust patches cut into it."""
    angles = sorted({360 * k / SIDES for k in range(SIDES + 1)} | {213.75, 236.25})
    heights = sorted({z for z, _ in _drum_outer()} | {0.37, 0.41, 0.445, 0.48, 0.515, 0.70, 0.78})
    cells = [(BLUE, _unrolled([(a0, z0), (a1, z0), (a1, z1), (a0, z1)]))
             for a0, a1 in zip(angles, angles[1:]) for z0, z1 in zip(heights, heights[1:])]
    patches = [(colour, _unrolled(poly)) for colour, poly in _rust_patches()]
    outline = _unrolled([(0, 0.0), (360, 0.0), (360, TOP), (0, TOP)])
    points, tris = inlay.triangulate(outline, cells + patches)
    for i, j, k, mid in tris:
        inlay.face(p, inlay.paint_at(mid, BLUE, patches), [_dented_point(points[n][0] / ARC, points[n][1]) for n in (i, j, k)])
    return angles


@piece("DrumDented")
def drum_dented():
    """A dented, rusty drum: a deep crease in the front left, a shallow dent behind, the top chime pushed in, rust where the paint broke."""
    p = Prop("GC_Drum_Dented_01")
    angles = _dented_wall(p)[:-1]
    rings = [[_dented_point(a, z, r) for a in angles] for z, r in ((TOP, None), (TOP, 0.28), (HEAD_Z, 0.278))]
    inlay.shell(p, rings, lambda i, k: BLUE, caps=(None, BLUE))
    inlay.turned(p, RUST_DARK, [(0.0, 0.285), (0.001, 0.284)], SIDES)
    _bungs(p, HEAD_Z)
    return p


@piece("Propane")
def propane_tank():
    """A 20 lb propane cylinder: foot ring, rounded body with a weld band, a collar open at the front round a brass valve and hand wheel."""
    p = Prop("GC_PropaneTank_01")
    step = [radians(22.5 * k) for k in range(17)]
    inlay.lattice(p, WHITE, step[:-1] + [step[-1]], [0.0, 0.045], lambda a, z, w: ((0.11 - 0.006 * w) * cos(a), (0.11 - 0.006 * w) * sin(a), z),
                  lambda i, j: True, wrap=True)
    body = [(0.03, 0.06), (0.042, 0.11), (0.062, 0.143), (0.092, 0.155), (0.181, 0.155), (0.182, 0.159), (0.198, 0.159), (0.199, 0.155),
            (0.29, 0.155), (0.318, 0.142), (0.337, 0.108), (0.345, 0.055)]
    inlay.turned(p, WHITE, body, SIDES)
    degrees_round = [315 + 15 * k for k in range(19)]
    levels = [0.33, 0.395, 0.432, 0.455]

    def collar(a, z, w):
        r = 0.105 - 0.006 * w
        return (r * cos(radians(a)), r * sin(radians(a)), z)

    def kept(i, j):
        mid = (degrees_round[i] + 7.5) % 360
        return not (j == 1 and min(_angle_gap(mid, 0), _angle_gap(mid, 180)) < 25)

    inlay.lattice(p, WHITE, degrees_round, levels, collar, kept)
    inlay.turned(p, BRASS, [(0.34, 0.022), (0.362, 0.022), (0.364, 0.016), (0.398, 0.016)], 8)
    block(p, BRASS, (-0.022, -0.022, 0.364), (0.022, 0.022, 0.396), cut=0.006)
    lib.tube(p, BRASS, "y", [(-0.066, 0.013, 0.013, 0, 0.38), (-0.02, 0.013, 0.013, 0, 0.38)], n=8)
    lib.tube(p, IRON, "y", [(-0.074, 0.009, 0.009, 0, 0.38), (-0.064, 0.009, 0.009, 0, 0.38)], n=8)
    inlay.turned(p, IRON, [(0.396, 0.006), (0.424, 0.006)], 6)
    wheel = [(0.036 * cos(2 * pi * k / 10), 0.036 * sin(2 * pi * k / 10), 0.425) for k in range(10)]
    sweep(p, BLACK, wheel, 0.006, n=4, closed=True)
    for a, b in (((-0.034, 0, 0.425), (0.034, 0, 0.425)), ((0, -0.034, 0.425), (0, 0.034, 0.425))):
        sweep(p, BLACK, [a, b], 0.0045, n=4)
    inlay.turned(p, BLACK, [(0.418, 0.01), (0.434, 0.01)], 8)
    return p


@piece("FuelCan")
def fuel_can():
    """A 5 gallon plastic fuel can: cut-cornered body with a sunk panel each side, a moulded handle, a filler neck with its long spout."""
    p = Prop("GC_FuelCan_01")
    side = chamfered(0, 0.15, 0.18, 0.15, 0.035)
    prism(p, PETROL, side, -0.112, 0.112, plane="x")
    for x0, x1 in ((0.111, 0.12), (-0.12, -0.111)):
        frame(p, PETROL, side, inset(side, 0.032), x0, x1, bevel=0.003, plane="x")
    grip = chamfered(0.035, 0.32, 0.098, 0.04, 0.022)
    hole = chamfered(0.035, 0.3175, 0.072, 0.0205, 0.01)
    frame(p, PETROL, grip, hole, -0.022, 0.022, bevel=0.005, plane="x")
    inlay.turned(p, PETROL, [(0.296, 0.036), (0.312, 0.036), (0.316, 0.03)], 10, centre=(0, -0.112))
    inlay.turned(p, BLACK, [(0.31, 0.032), (0.33, 0.032)], 10, centre=(0, -0.112))
    spout = [(0, -0.112, 0.325), (0, -0.122, 0.348), (0, -0.148, 0.362), (0, -0.215, 0.372)]
    inlay.bar(p, BLACK, spout, [0.019, 0.017, 0.015, 0.013], n=8)
    sweep(p, YELLOW, [(0, -0.207, 0.3709), (0, -0.24, 0.3758)], 0.0165, n=8)
    inlay.turned(p, BLACK, [(0.296, 0.016), (0.308, 0.016), (0.312, 0.012)], 8, centre=(0, 0.14))
    return p


BARREL_PROFILE = [(0.0, 0.248), (0.022, 0.262), (0.11, 0.28), (0.12, 0.29), (0.14, 0.291), (0.15, 0.286), (0.29, 0.298), (0.30, 0.308),
                  (0.32, 0.309), (0.33, 0.301), (0.45, 0.305), (0.60, 0.299), (0.61, 0.307), (0.63, 0.306), (0.64, 0.295), (0.79, 0.276),
                  (0.80, 0.284), (0.82, 0.282), (0.83, 0.27), (0.875, 0.26)]


@piece("RainBarrel")
def rain_barrel():
    """A rain barrel: bulged and ribbed, a domed lid with a sunk mesh inlet and a handle, a brass tap low on the front, an overflow stub."""
    p = Prop("GC_RainBarrel_01")
    inlay.turned(p, BARREL, BARREL_PROFILE, 14)
    lid = [ring for ring in ((0.868, 0.27), (0.888, 0.268), (0.912, 0.19), (0.918, 0.125), (0.914, 0.112), (0.894, 0.108))]
    rings = [inlay.ring(14, r, z) for z, r in lid]
    inlay.shell(p, rings, lambda i, k: BARREL, caps=(BARREL, BLACK))
    for k in range(4):
        a = pi * k / 4 + 0.2
        sweep(p, IRON, [(-0.114 * cos(a), -0.114 * sin(a), 0.907), (0.114 * cos(a), 0.114 * sin(a), 0.907)], 0.004, n=4)
    inlay.turned(p, IRON, [(0.898, 0.022), (0.913, 0.02)], 8)
    inlay.bar(p, BARREL, [(-0.06, 0.19, 0.89), (-0.05, 0.19, 0.918), (0.05, 0.19, 0.918), (0.06, 0.19, 0.89)], 0.009, n=6)
    lib.tube(p, BRASS, "y", [(-0.29, 0.016, 0.016, 0, 0.1), (-0.255, 0.016, 0.016, 0, 0.1)], n=8)
    lib.tube(p, BRASS, "y", [(-0.33, 0.021, 0.021, 0, 0.1), (-0.288, 0.021, 0.021, 0, 0.1)], n=8)
    inlay.bar(p, BRASS, [(0, -0.318, 0.096), (0, -0.338, 0.088), (0, -0.34, 0.056)], 0.012, n=8)
    inlay.turned(p, BRASS, [(0.11, 0.007), (0.135, 0.007)], 6, centre=(0, -0.31))
    block(p, IRON, (-0.035, -0.32, 0.133), (0.035, -0.30, 0.144), cut=0.004)
    lib.tube(p, BLACK, "x", [(0.262, 0.026, 0.026, 0, 0.765), (0.315, 0.026, 0.026, 0, 0.765)], n=8)
    lib.tube(p, BLACK, "x", [(0.305, 0.031, 0.031, 0, 0.765), (0.33, 0.031, 0.031, 0, 0.765)], n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
