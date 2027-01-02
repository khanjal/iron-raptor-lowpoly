"""Twelve more desk chairs: a molded shell and a secretary's chair (1950s), a Windsor, a wingback, a rattan peacock chair, a saddle stool, a hatched egg, a cloud, a throne, a cat, and for
the future a hover chair and a pilot's seat (docs/assets/briefs/desk-chairs.md, with each one's parts).

Run:  python art/scripts/desk_chairs.py
Front is -Y, origin on the floor under the middle of the seat. The seat is where GO_Chair_Office_01 has it, and arms end at the height of its pads, as in cube_chairs.py.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
import fresh_lib as lib
import holiday_lib as hol
from cube_lib import Prop
from decor_shapes import paint
from fresh_lib import lathe, sweep
from furniture_shapes import pad
from mathutils import Vector

PIECES, piece = lib.registry()

CHROME, IRON, BLACK, TYRE, GOLD, OAK = "metal_galv", "metal_dark", "black", "rubber", "gold", "wood_dark"
GREY, WHITE, GLOW = "office_grey", "enamel_white", "glow_cyan"
FRONT, BACK = "front", "back"
HUB = (0.0, -0.02)
SEAT, ARM_X, ARM_TOP = 0.53, 0.30, 0.697        # GO_Chair_Office_01: top of the seat, place and height of the arm pads
PLATE = 0.425                                   # the plate under the seat, on top of the column
PALE = "label_white"


def _casters(p, colour, rod=CHROME, reach=0.29, arms=5, plate=PLATE):
    """A star on casters, a column and the plate under the seat."""
    cube.star_base(p, colour, TYRE, HUB, reach, arms=arms, first=-90 if arms == 5 else 45)
    cube.gas_lift(p, colour, rod, HUB, 0.16, plate)
    pad(p, colour, (0, 0, plate), (0.24, 0.22, 0.040), c=0.05, e=0.008)


def scoop(p, colour, line, thick):
    """One bent sheet, seat and back in one: `line` goes from the front edge up the back as (y, height, half width, how far its two edges come towards the sitter)."""
    spine = [Vector((0, y, z)) for y, z, _w, _c in line]
    rings = []
    for k, (_y, _z, half, curl) in enumerate(line):
        way = (spine[min(k + 1, len(line) - 1)] - spine[max(k - 1, 0)]).normalized()
        out = Vector((0, -way.z, way.y))                 # towards the sitter
        front = [spine[k] + Vector((half * u, 0, 0)) + out * curl * v for u, v in ((-1, 1), (-0.80, 0.42), (-0.42, 0.06), (0.42, 0.06), (0.80, 0.42), (1, 1))]
        rings.append(front + [q - out * thick for q in front[::-1]])
    lib.skin(p, colour, [ring[::-1] for ring in rings])


def cushion(p, colour, rows):
    """A plump upright pad: rows from below as (height, half width, front, back)."""
    rings = []
    for z, w, front, back in rows:
        mid = (front + back) / 2
        rings.append([Vector(q) for q in ((-w * 0.80, front, z), (w * 0.80, front, z), (w, mid, z), (w * 0.86, back, z), (-w * 0.86, back, z), (-w, mid, z))])
    lib.skin(p, colour, rings)


# ===== The 1950s ==================================================================================================================
@piece("ChairShell")
def shell():
    """One molded shell on a steel column, its edges rolled up, with a thin pad on the seat."""
    p = Prop("GO_Chair_Shell_01")
    _casters(p, CHROME, arms=4, reach=0.27, plate=0.480)
    scoop(p, "paint_yellow", [(-0.285, 0.470, 0.200, 0.000), (-0.255, 0.495, 0.240, 0.012), (-0.12, 0.505, 0.262, 0.042), (0.06, 0.492, 0.268, 0.066), (0.185, 0.530, 0.262, 0.105),
                              (0.245, 0.640, 0.255, 0.098), (0.285, 0.780, 0.235, 0.060), (0.315, 0.880, 0.185, 0.022), (0.325, 0.915, 0.120, 0.006)], 0.014)
    pad(p, "linen", (0, -0.055, 0.514), (0.28, 0.33, 0.032), c=0.08, e=0.010)
    return p


@piece("ChairSteno")
def steno():
    """A secretary's chair: a round-cornered seat and a small curved pad on a flat spring, four feet on casters."""
    p = Prop("GO_Chair_Steno_01")
    green = "siding_green"
    _casters(p, GREY, arms=4, reach=0.265)
    pad(p, green, (0, -0.025, 0.489), (0.44, 0.42, 0.074), c=0.11, e=0.026, crown=0.008)
    pad(p, CHROME, (0, -0.025, 0.451), (0.450, 0.430, 0.014), c=0.11, e=0.004)
    sweep(p, CHROME, [(0, 0.06, 0.438), (0, 0.225, 0.440), (0, 0.285, 0.490), (0, 0.300, 0.620), (0, 0.288, 0.790)], [0.030, 0.030, 0.028, 0.026, 0.024], n=4)
    lathe(p, BLACK, [(0.315, 0.022), (0.345, 0.022)], centre=(0, 0.66), axis="y", n=8)
    sweep(p, CHROME, [(0, 0.290, 0.660), (0, 0.335, 0.660)], 0.008, n=6)
    rings = []
    for x, lean, k in ((-0.195, 0.055, 0.60), (-0.165, 0.040, 0.92), (-0.07, 0.008, 1), (0.07, 0.008, 1), (0.165, 0.040, 0.92), (0.195, 0.055, 0.60)):
        rings.append([Vector((x, 0.235 - lean + d, 0.790 + 0.085 * k * v)) for d, v in ((0.006, -0.9), (-0.006, -0.4), (-0.006, 0.4), (0.006, 0.9), (0.048, 1), (0.048, -1))])
    lib.skin(p, green, [ring[::-1] for ring in rings])
    return p


# ===== Wood, cloth and cane =======================================================================================================
@piece("ChairWindsor")
def windsor():
    """A hooped back with seven spindles, a hollowed seat, splayed turned legs with stretchers, and bent arms."""
    p = Prop("GO_Chair_Windsor_01")
    wood = "log"

    def outline(k, z):
        pts = [(-0.235, -0.12), (-0.20, -0.235), (-0.08, -0.265), (0.08, -0.265), (0.20, -0.235), (0.235, -0.12), (0.235, 0.175), (0.12, 0.215), (-0.12, 0.215), (-0.235, 0.175)]
        return [Vector((x * k, y * k, z)) for x, y in pts]
    lib.skin(p, wood, [outline(0.88, 0.488), outline(1.0, 0.502), outline(1.0, SEAT - 0.006), outline(0.95, SEAT), outline(0.55, SEAT - 0.014)])
    feet = {}
    for s in (-1, 1):
        for end, (x, y), (u, v) in ((FRONT, (0.15, -0.15), (0.245, -0.255)), (BACK, (0.13, 0.13), (0.215, 0.270))):
            top, foot = Vector((s * x, y, 0.495)), Vector((s * u, v, 0.0036))
            sweep(p, wood, [top, top.lerp(foot, 0.15), top.lerp(foot, 0.38), top.lerp(foot, 0.52), top.lerp(foot, 0.60), top.lerp(foot, 0.78), foot], [0.014, 0.017, 0.026, 0.017, 0.022, 0.020, 0.011], n=6)
            feet[s, end] = top.lerp(foot, 0.57)
        a, b = feet[s, FRONT], feet[s, BACK]
        sweep(p, wood, [a, a.lerp(b, 0.5), b], [0.009, 0.015, 0.009], n=5)
    a, b = (feet[s, FRONT].lerp(feet[s, BACK], 0.5) for s in (-1, 1))
    sweep(p, wood, [a, a.lerp(b, 0.5), b], [0.009, 0.015, 0.009], n=5)

    def hoop(t):                                         # t from 0 to pi, from the right foot over the top to the left one
        high = sin(t) ** 0.75
        return Vector((0.205 * cos(t) * (1 + 0.28 * sin(t)), 0.165 + 0.055 * sin(t) + 0.105 * high, SEAT - 0.012 + 0.520 * high))
    sweep(p, wood, [hoop(pi * k / 14) for k in range(15)], 0.013, n=5)
    for k in range(7):
        t = pi * (k + 2) / 10
        head = hoop(t)
        foot = Vector((head.x * 0.62, 0.185 - 0.25 * (head.x * 0.62) ** 2 * 4, SEAT - 0.012))
        sweep(p, wood, [foot, foot.lerp(head, 0.35), head], [0.006, 0.010, 0.006], n=5)
    for s in (-1, 1):                                    # the arm goes round to the hoop
        arm = [Vector((s * 0.305, -0.165, ARM_TOP - 0.012)), Vector((s * 0.308, -0.04, ARM_TOP - 0.012)), Vector((s * 0.285, 0.10, ARM_TOP - 0.012)), Vector((s * 0.222, 0.234, ARM_TOP - 0.004))]
        rings = []
        for k, here in enumerate(arm):
            side = Vector((1, 0, 0)) if k < 2 else Vector((0.86, s * 0.5, 0))
            wide = (0.034, 0.026, 0.022, 0.018)[k]
            rings.append([here - side * wide - Vector((0, 0, 0.011)), here + side * wide - Vector((0, 0, 0.011)), here + side * wide + Vector((0, 0, 0.011)), here - side * wide + Vector((0, 0, 0.011))])
        lib.skin(p, wood, [ring[::-1] for ring in rings])
        for (x, y), (u, v) in (((0.205, -0.15), (0.305, -0.130)), ((0.212, 0.02), (0.300, 0.030))):
            foot, head = Vector((s * x, y, SEAT - 0.016)), Vector((s * u, v, ARM_TOP - 0.016))
            sweep(p, wood, [foot, foot.lerp(head, 0.45), head], [0.008, 0.015, 0.008], n=5)
    return p


@piece("ChairWingback")
def wingback():
    """A tall buttoned back with two wings, rolled arms and a loose cushion, on a wooden star with casters."""
    p = Prop("GO_Chair_Wingback_01")
    cloth = "fabric_green"
    _casters(p, OAK, GOLD, reach=0.315, plate=0.400)
    lib.block(p, cloth, (-0.345, -0.265, 0.405), (0.345, 0.275, 0.470), cut=0.02)
    pad(p, cloth, (0, -0.040, 0.495), (0.500, 0.510, 0.070), c=0.05, e=0.022, crown=0.004)
    back = [(0.440, 0.300, 0.215, 0.315), (0.620, 0.305, 0.215, 0.330), (0.900, 0.305, 0.240, 0.355), (1.080, 0.290, 0.262, 0.370), (1.170, 0.215, 0.280, 0.372), (1.195, 0.110, 0.300, 0.365)]
    cushion(p, cloth, back)
    for s in (-1, 1):
        wing = []                                        # the wing stands on the arm and ends below the top of the back
        for z, front, x, thick in ((0.660, 0.020, 0.335, 0.050), (0.760, 0.030, 0.345, 0.052), (0.950, 0.055, 0.345, 0.050), (1.065, 0.130, 0.320, 0.044), (1.110, 0.220, 0.290, 0.036)):
            wing.append([Vector((s * (x - thick), front + 0.016, z)), Vector((s * (x - thick * 0.3), front, z)), Vector((s * x, front + 0.016, z)), Vector((s * (x - 0.018), 0.340, z)), Vector((s * (x - 0.020 - thick), 0.300, z))])
        lib.skin(p, cloth, wing if s > 0 else [ring[::-1] for ring in wing])
        lib.block(p, cloth, (min(s * 0.262, s * 0.338), -0.250, 0.455), (max(s * 0.262, s * 0.338), 0.280, 0.660), cut=0.014)
        lathe(p, cloth, [(-0.268, 0.030), (-0.262, 0.044), (0.240, 0.044)], centre=(s * ARM_X, ARM_TOP - 0.042), axis="y", n=8)
        lathe(p, GOLD, [(-0.2735, 0.012), (-0.266, 0.016)], centre=(s * ARM_X, ARM_TOP - 0.042), axis="y", n=6)
    for z, xs in ((0.700, (-0.10, 0.10)), (0.800, (-0.19, 0, 0.19)), (0.900, (-0.10, 0.10)), (1.000, (-0.19, 0, 0.19)), (1.090, (-0.09, 0.09))):
        y = front_at(back, z)
        for x in xs:
            button(p, GOLD, (x, y, z))
    return p


def button(p, colour, at, radius=0.012):
    """A flat round button on a back."""
    x, y, z = at
    lathe(p, colour, [(y - 0.006, radius * 0.6), (y - 0.002, radius), (y + 0.006, radius)], centre=(x, z), axis="y", n=5)


def front_at(rows, z):
    """How far forward the front of a cushion is at a height."""
    for (z0, _w0, y0, _b0), (z1, _w1, y1, _b1) in zip(rows, rows[1:]):
        if z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return rows[-1][2]


@piece("ChairPeacock")
def peacock():
    """A rattan chair with a great fan of a back: a woven drum for a foot, a round cushion, and arms that run out of the fan."""
    p = Prop("GO_Chair_Peacock_01")
    cane = "hay"
    lathe(p, cane, [(0, 0.255), (0.020, 0.262), (0.045, 0.250), (0.22, 0.165), (0.30, 0.165), (0.445, 0.245), (0.480, 0.275), (0.495, 0.275)], n=14)
    for z, r in ((0.030, 0.262), (0.255, 0.170), (0.470, 0.274)):
        lathe(p, "log", [(z - 0.014, r - 0.005), (z, r + 0.013), (z + 0.014, r - 0.005)], n=14, wrap=True)
    lathe(p, "fabric_red", [(0.490, 0.215), (0.500, 0.235), (0.520, 0.235), (SEAT, 0.205)], centre=(0, -0.02), n=14)

    def rim(t, share=1.0):                               # t from 0 (right arm) over the top to pi
        return Vector((0.44 * cos(t) * share, 0.235 + 0.10 * sin(t) * share, 0.66 + 0.76 * sin(t) * share))
    steps = [pi * k / 18 for k in range(19)]
    sweep(p, "log", [rim(t) for t in steps], 0.017, n=5)
    for share, r, first in ((0.80, 0.008, 0.041 * pi), (0.55, 0.008, 0), (0.30, 0.010, 0)):                  # the widest starts where it meets the lowest rib
        sweep(p, cane, [rim(t, share) for t in (first, *steps[2:-2:2], pi - first)], r, n=3)
    for t in steps[1:-1]:
        sweep(p, cane, [Vector((0.06 * cos(t), 0.235, 0.52 + 0.14 * sin(t))), rim(t)], [0.006, 0.007], n=3)
    woven = [rim(t, 0.56) + Vector((0, 0.004, 0)) for t in steps[2:-2:2]] + [Vector((x, 0.239, 0.493)) for x in (-0.085, 0.085)]    # a closely woven middle
    lib.skin(p, "straw", [woven, [q + Vector((0, 0.008, 0)) for q in woven]])
    for s in (-1, 1):
        sweep(p, "log", [(s * 0.44, 0.235, 0.66), (s * 0.405, 0.12, ARM_TOP - 0.018), (s * 0.325, -0.02, ARM_TOP - 0.016), (s * 0.300, -0.13, ARM_TOP - 0.020), (s * 0.285, -0.175, 0.62), (s * 0.255, -0.110, 0.480)], 0.016, n=6)
        sweep(p, cane, [(s * 0.345, 0.02, ARM_TOP - 0.020), (s * 0.262, 0.03, 0.480)], 0.010, n=5)
        sweep(p, cane, [(s * 0.405, 0.12, ARM_TOP - 0.020), (s * 0.235, 0.13, 0.480)], 0.010, n=5)
        sweep(p, "log", [(s * 0.44, 0.235, 0.66), (s * 0.33, 0.225, 0.56), (s * 0.19, 0.185, 0.480)], 0.014, n=5)
    return p


# ===== Today ======================================================================================================================
@piece("ChairSaddle")
def saddle():
    """A stool with a seat like a saddle, high behind and with a horn in front, on a steel star."""
    p = Prop("GO_Chair_Saddle_01")
    _casters(p, CHROME, plate=0.420)
    rings = []
    for y, half, top, low in ((-0.270, 0.045, 0.566, 0.490), (-0.235, 0.078, 0.572, 0.462), (-0.15, 0.115, 0.545, 0.444), (-0.02, 0.170, 0.524, 0.436), (0.09, 0.212, 0.530, 0.440), (0.175, 0.205, 0.560, 0.452), (0.220, 0.160, 0.574, 0.486)):
        rings.append([Vector((x * half, y, z)) for x, z in ((-0.70, low), (0.70, low), (1, top - 0.060), (0.84, top - 0.018), (0.36, top), (-0.36, top), (-0.84, top - 0.018), (-1, top - 0.060))])
    lib.skin(p, "leather_brown", rings)
    sweep(p, BLACK, [(0.08, -0.02, 0.418), (0.20, -0.03, 0.412), (0.245, -0.035, 0.405)], [0.006, 0.006, 0.010], n=5)
    return p


# ===== Pop and play ===============================================================================================================
@piece("ChairEgg")
def egg():
    """A hatched egg: a shell with its top broken off and a jagged edge, yellow inside, on a star with casters."""
    p = Prop("GO_Chair_Egg_01")
    shell_, inside, soft = "egg_white", "paint_yellow", "golden"
    _casters(p, "log", plate=0.400)
    middle, n = Vector((0, 0.045, 0.875)), 13

    def at(down, turn, r):
        """A point of the egg: degrees from straight down, degrees round from the front, share of the size."""
        a, t = radians(down), radians(turn)
        squeeze = 1 - 0.10 * max(0.0, -cos(a))
        return middle + Vector((0.425 * r * sin(a) * squeeze * sin(t), -0.395 * r * sin(a) * squeeze * cos(t), -0.500 * r * cos(a)))
    rows = []                                            # from the bottom to the top: degrees from straight down, half of the opening in front
    for down, gap in ((8, 62), (26, 64), (44, 74), (62, 65), (80, 77), (98, 66), (114, 74), (None, 80)):       # the last row is the jagged edge where the top broke off
        rows.append([[at(down or (126, 148)[k % 2], gap + (360 - 2 * gap) * k / (n - 1), r) for k in range(n)] for r in (1.0, 0.955)])
    for row, after in zip(rows, rows[1:]):
        for k in range(n - 1):
            hol.facet(p, shell_, (row[0][k], after[0][k], after[0][k + 1], row[0][k + 1])[::-1])
            hol.facet(p, inside, (row[1][k], after[1][k], after[1][k + 1], row[1][k + 1]))
        for k, way in ((0, 1), (n - 1, -1)):
            hol.facet(p, shell_, (row[0][k], row[1][k], after[1][k], after[0][k])[::-way])
    lib.skin(p, shell_, [rows[0][1][::-1], rows[0][0][::-1]])
    top_out, top_in = rows[-1]
    for k in range(n - 1):
        hol.facet(p, shell_, (top_out[k], top_in[k], top_in[k + 1], top_out[k + 1])[::-1])
    lib.skin(p, soft, [[Vector((0.250 * k * u, -0.010 + 0.235 * k * v, z)) for u, v in lib.circle(14, 1)] for k, z in ((0.60, 0.415), (0.70, 0.432), (0.95, 0.482), (1, 0.507), (0.96, 0.522), (0.80, SEAT))])
    cushion(p, soft, [(0.585, 0.160, 0.225, 0.322), (0.620, 0.190, 0.212, 0.328), (0.900, 0.195, 0.245, 0.386), (0.950, 0.160, 0.275, 0.386)])
    return p


def lobes(middle, size, count, n=4, deep=0.16):
    """The outline of a cloud: an ellipse whose edge swells into round lobes, flat below. (across, up)"""
    out = []
    for k in range(count * n):
        t = 2 * pi * k / (count * n)
        r = 1 - deep + deep * abs(sin(count * t / 2)) ** 0.7
        out.append((middle[0] + size[0] * r * cos(t), middle[1] + max(size[1] * r * sin(t), -size[1] * 0.62)))
    return out


@piece("ChairCloud")
def cloud():
    """A cloud to sit on: a puffy seat and back with round edges, a smaller cloud in front of the larger one, on a sky blue star with casters."""
    p = Prop("GO_Chair_Cloud_01")
    sky, puff, shade = "tile_blue", WHITE, PALE
    _casters(p, sky, arms=5)
    seat = lobes((0, -0.025), (0.285, 0.265), 9, deep=0.13)
    lib.skin(p, puff, [[Vector((x * k, (y + 0.025) * k - 0.025, z)) for x, y in seat] for z, k in ((0.440, 0.82), (0.462, 0.96), (0.490, 1), (0.515, 0.93), (SEAT, 0.76))])
    sweep(p, sky, [(0, 0.10, 0.430), (0, 0.290, 0.440), (0, 0.345, 0.540), (0, 0.345, 0.760)], [0.030, 0.030, 0.028, 0.026], n=4)
    lib.prism(p, shade, lobes((0.02, 0.850), (0.340, 0.255), 9), 0.255, 0.345, bevel=0.030, plane="y")
    lib.prism(p, puff, lobes((-0.05, 0.770), (0.215, 0.165), 7), 0.212, 0.285, bevel=0.024, plane="y")
    return p


@piece("ChairThrone")
def throne():
    """A gilded throne with red velvet, a pointed back with a crown on it and balls on its posts."""
    p = Prop("GO_Chair_Throne_01")
    velvet = "cloth_red"
    for s in (-1, 1):
        for y, top in ((-0.235, ARM_TOP - 0.030), (0.255, 1.18)):
            x = s * ARM_X
            lib.block(p, GOLD, (x - 0.028, y - 0.028, 0.030), (x + 0.028, y + 0.028, top), cut=0.006)
            lathe(p, GOLD, [(0, 0.032), (0.018, 0.046), (0.044, 0.030)], centre=(x, y), n=8)
        hol.ball(p, GOLD, (s * ARM_X, 0.255, 1.220), 0.046, n=7)
        lib.block(p, GOLD, (s * ARM_X - 0.034, -0.262, ARM_TOP - 0.040), (s * ARM_X + 0.034, 0.250, ARM_TOP - 0.014), cut=0.006)
        pad(p, velvet, (s * ARM_X, -0.005, ARM_TOP - 0.010), (0.056, 0.36, 0.022), c=0.014, e=0.007)
        hol.ball(p, GOLD, (s * ARM_X, -0.262, ARM_TOP - 0.030), 0.040, n=7)
        lib.block(p, GOLD, (s * ARM_X - 0.016, -0.220, 0.400), (s * ARM_X + 0.016, 0.240, 0.470))
    lib.block(p, GOLD, (-0.290, -0.255, 0.395), (0.290, -0.222, 0.475), cut=0.005)
    lib.block(p, GOLD, (-0.290, -0.230, 0.440), (0.290, 0.262, 0.470))
    pad(p, velvet, (0, -0.030, 0.497), (0.520, 0.470, 0.066), c=0.03, e=0.020, crown=0.004)
    gable = [(-0.285, 0.460), (0.285, 0.460), (0.285, 1.150), (0.150, 1.250), (0, 1.300), (-0.150, 1.250), (-0.285, 1.150)]
    lib.prism(p, GOLD, gable, 0.248, 0.282, plane="y")
    inner = [(x * 0.84, 0.870 + (z - 0.870) * 0.86) for x, z in gable]
    lib.prism(p, velvet, inner, 0.222, 0.256, bevel=0.014, plane="y")
    lib.prism(p, GOLD, [(-0.060, 1.265), (0.060, 1.265), (0.105, 1.290), (-0.105, 1.290)], 0.252, 0.278, plane="y")
    for x0, x1, x, z, deep in ((-0.105, -0.020, -0.130, 1.400, 0.013), (-0.070, 0.070, 0, 1.425, 0.015), (0.020, 0.105, 0.130, 1.400, 0.013)):    # three points, a jewel on each
        lib.prism(p, GOLD, [(x0, 1.285), (x1, 1.285), (x, z)], 0.265 - deep, 0.265 + deep, plane="y")
        hol.ball(p, velvet, (x, 0.265, z), 0.017, n=5)
    for x, z in ((-0.14, 0.72), (0.14, 0.72), (0, 0.85), (-0.14, 0.98), (0.14, 0.98), (0, 1.11)):
        button(p, GOLD, (x, 0.222, z))
    return p


@piece("ChairCat")
def cat():
    """A soft chair whose back is a cat's face with two ears; paws for arms, a tail behind."""
    p = Prop("GO_Chair_Cat_01")
    fur, inner = "fur_grey", "fabric_pink"
    _casters(p, GREY)
    pad(p, fur, (0, -0.025, 0.486), (0.50, 0.49, 0.088), c=0.12, e=0.030, crown=0.006)
    sweep(p, GREY, [(0, 0.10, 0.430), (0, 0.285, 0.440), (0, 0.325, 0.540), (0, 0.325, 0.720)], [0.030, 0.030, 0.028, 0.026], n=4)
    face = [(0.265 * cos(2 * pi * k / 16), 0.835 + 0.225 * sin(2 * pi * k / 16)) for k in range(16)]
    lib.prism(p, fur, face, 0.222, 0.315, bevel=0.030, plane="y")
    for s in (-1, 1):
        ear = [(s * 0.075, 1.035), (s * 0.205, 0.960), (s * 0.215, 1.170)]
        lib.prism(p, fur, ear if s > 0 else ear[::-1], 0.245, 0.300, bevel=0.010, plane="y")
        mid = (sum(x for x, _ in ear) / 3, sum(z for _, z in ear) / 3)
        small = [(mid[0] + (x - mid[0]) * 0.52, mid[1] + (z - mid[1]) * 0.52) for x, z in ear]
        paint(p, fur, [(inner, small)], view=(0, -1, 0), where=lambda c: c.y < 0.2455)
    front = {"view": (0, -1, 0), "where": lambda c: c.y < 0.2225}
    marks = [(BLACK, lib.circle(8, 0.026, s * 0.090, 0.870)) for s in (-1, 1)]
    marks += [(inner, [(-0.022, 0.822), (0.022, 0.822), (0, 0.798)])]
    marks += [(BLACK, [(0, 0.790), (0, 0.782), (s * 0.026, 0.766), (s * 0.026, 0.774)][::s]) for s in (-1, 1)]
    marks += [(BLACK, [(s * 0.026, 0.774), (s * 0.026, 0.766), (s * 0.055, 0.784), (s * 0.052, 0.791)][::s]) for s in (-1, 1)]
    for s in (-1, 1):
        for z0, z1 in ((0.820, 0.838), (0.800, 0.796), (0.780, 0.754)):
            marks.append((BLACK, [(s * 0.105, z0 - 0.0025), (s * 0.190, z1 - 0.0025), (s * 0.190, z1 + 0.0025), (s * 0.105, z0 + 0.0025)]))
    paint(p, fur, marks, **front)
    for s in (-1, 1):                                    # arms that end in paws
        sweep(p, fur, [(s * 0.10, 0.04, 0.440), (s * 0.270, 0.05, 0.448), (s * ARM_X, 0.06, 0.52), (s * ARM_X, 0.065, 0.650)], [0.026, 0.028, 0.032, 0.036], n=6)
        pad(p, fur, (s * ARM_X, -0.010, ARM_TOP - 0.028), (0.090, 0.27, 0.056), c=0.012, e=0.016)
        for k in (-1, 0, 1):
            paint(p, fur, [(inner, lib.circle(6, 0.010, s * ARM_X + 0.021 * k, ARM_TOP - 0.030))], view=(0, -1, 0), where=lambda c: c.y < -0.1445)
    sweep(p, fur, [(0.09, 0.19, 0.480), (0.20, 0.300, 0.475), (0.310, 0.325, 0.540), (0.352, 0.320, 0.660), (0.325, 0.310, 0.760), (0.345, 0.305, 0.820)], [0.026, 0.028, 0.028, 0.027, 0.024, 0.014], n=7)
    return p


# ===== The future =================================================================================================================
@piece("ChairHover")
def hover():
    """A seat with nothing under it: a lit ring below it, a lit plate on the floor and a faint beam between them."""
    p = Prop("GO_Chair_Hover_01")
    shade = "alien_dark"
    lathe(p, shade, [(0, 0.255), (0.014, 0.270), (0.026, 0.245), (0.026, 0.205), (0.020, 0.200)], centre=HUB, n=20)
    lathe(p, GLOW, [(0.018, 0.202), (0.024, 0.195)], centre=HUB, n=20)
    lathe(p, "clear_cyan", [(0.020, 0.090), (0.365, 0.060)], centre=HUB, n=14)
    lathe(p, shade, [(0.352, 0.100), (0.365, 0.175), (0.400, 0.205), (0.455, 0.190)], centre=HUB, n=16)
    lathe(p, GLOW, [(0.356, 0.168), (0.366, 0.206), (0.382, 0.216), (0.394, 0.204)], centre=HUB, n=16)
    scoop(p, PALE, [(-0.285, 0.440, 0.180, 0.000), (-0.262, 0.478, 0.235, 0.010), (-0.10, 0.490, 0.262, 0.040), (0.08, 0.480, 0.265, 0.070), (0.200, 0.520, 0.255, 0.080),
                             (0.262, 0.660, 0.250, 0.075), (0.292, 0.900, 0.240, 0.065), (0.318, 1.080, 0.205, 0.045), (0.335, 1.200, 0.130, 0.020)], 0.040)
    pad(p, shade, (0, -0.045, 0.508), (0.400, 0.400, 0.040), c=0.09, e=0.014)
    cushion(p, shade, [(0.600, 0.150, 0.222, 0.262), (0.640, 0.175, 0.210, 0.275), (0.860, 0.178, 0.240, 0.300), (0.920, 0.150, 0.256, 0.305)])
    cushion(p, shade, [(0.985, 0.120, 0.268, 0.315), (1.010, 0.135, 0.258, 0.322), (1.100, 0.120, 0.275, 0.335), (1.125, 0.095, 0.292, 0.335)])
    for s in (-1, 1):                                    # arms like fins, lit along their edge
        lib.skin(p, PALE, [[Vector((s * x, y + a, z)) for a, x, z in ((-0.075, x0, z0), (0.075, x0, z0), (0.075, x1, z1), (-0.075, x1, z1))][::-s] for y, x0, z0, x1, z1 in
                                    ((0.06, 0.235, 0.505, 0.245, 0.540), (0.03, 0.310, 0.560, 0.285, 0.580), (0.02, 0.328, 0.665, 0.285, 0.665))])
        pad(p, shade, (s * ARM_X, -0.015, ARM_TOP - 0.018), (0.080, 0.300, 0.036), c=0.028, e=0.010)
        lib.block(p, GLOW, (min(s * 0.3385, s * 0.3435), -0.130, ARM_TOP - 0.024), (max(s * 0.3385, s * 0.3435), 0.100, ARM_TOP - 0.014))
    return p


@piece("ChairPilot")
def pilot():
    """A spaceship's seat on a heavy foot: a deep bucket with a harness, a head rest between two lit bars, controls on both arms."""
    p = Prop("GO_Chair_Pilot_01")
    shell_, soft = GREY, "alien_dark"
    lathe(p, IRON, [(0, 0.262), (0.022, 0.270), (0.050, 0.250), (0.075, 0.130), (0.110, 0.080), (0.300, 0.072), (0.380, 0.110), (0.430, 0.150)], centre=HUB, n=8, phase=pi / 8)
    lib.block(p, shell_, (-0.275, -0.255, 0.415), (0.275, 0.300, 0.470), cut=0.03)
    pad(p, soft, (0, -0.035, 0.492), (0.460, 0.470, 0.076), c=0.05, e=0.022)
    for s in (-1, 1):
        lib.block(p, soft, (min(s * 0.232, s * 0.271), -0.215, 0.462), (max(s * 0.232, s * 0.271), 0.220, 0.560), cut=0.012)
    cushion(p, shell_, [(0.440, 0.245, 0.262, 0.345), (0.640, 0.290, 0.265, 0.360), (0.980, 0.300, 0.285, 0.385), (1.080, 0.230, 0.300, 0.390), (1.300, 0.175, 0.320, 0.400), (1.345, 0.135, 0.335, 0.390)])
    chest = [(0.520, 0.175, 0.215, 0.275), (0.560, 0.205, 0.205, 0.285), (0.960, 0.215, 0.235, 0.310), (1.030, 0.180, 0.262, 0.315)]
    cushion(p, soft, chest)
    cushion(p, soft, [(1.110, 0.110, 0.268, 0.325), (1.135, 0.130, 0.258, 0.330), (1.245, 0.125, 0.270, 0.340), (1.275, 0.095, 0.292, 0.345)])
    for s in (-1, 1):                                    # sides that hold the sitter, and the harness down to its buckle
        side = []
        for z, reach in ((0.575, 0.045), (0.640, 0), (0.860, 0), (0.955, 0.060)):
            side.append([Vector((s * x, y, z)) for x, y in ((0.200, 0.235), (0.262, 0.150 + reach), (0.288, 0.165 + reach), (0.290, 0.300))][::s])
        lib.skin(p, soft, side)
        strap = [(s * 0.004, 0.590), (s * 0.040, 0.590), (s * 0.150, 0.985), (s * 0.110, 0.985)]
        paint(p, soft, [("food_orange", strap[::s])], view=(0, -1, 0), where=lambda c: c.y < 0.242 and abs(c.x) < 0.18 and 0.54 < c.z < 0.99)
        lib.block(p, GLOW, (min(s * 0.150, s * 0.162), 0.292, 1.110), (max(s * 0.150, s * 0.162), 0.350, 1.290))
        sweep(p, shell_, [(s * 0.262, 0.05, 0.445), (s * 0.315, 0.05, 0.470), (s * 0.318, 0.04, 0.640)], [0.034, 0.036, 0.034], n=4)
        lib.block(p, shell_, (s * ARM_X - 0.048, -0.185, 0.632), (s * ARM_X + 0.048, 0.150, 0.676), cut=0.012)
        pad(p, soft, (s * ARM_X, 0.045, ARM_TOP - 0.013), (0.082, 0.190, 0.026), c=0.022, e=0.008)
    lathe(p, IRON, [(front_at(chest, 0.600) - 0.012, 0.022), (front_at(chest, 0.600) - 0.008, 0.032), (front_at(chest, 0.600) + 0.010, 0.032)], centre=(0, 0.600), axis="y", n=8)
    lathe(p, IRON, [(0.672, 0.030), (0.686, 0.022)], centre=(-ARM_X, -0.152), n=8)
    sweep(p, IRON, [(-ARM_X, -0.152, 0.680), (-ARM_X, -0.158, 0.742)], [0.009, 0.008], n=6)
    hol.ball(p, "glow_red", (-ARM_X, -0.159, 0.756), 0.019, n=8)
    for k, colour in enumerate(("glow_amber", "glow_green", GLOW, "glow_red")):
        x, y = ARM_X - 0.018 + 0.036 * (k % 2), -0.145 + 0.050 * (k // 2)
        lib.block(p, colour, (x - 0.012, y - 0.015, 0.672), (x + 0.012, y + 0.015, 0.684))
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, "Furniture")
