"""The witch on her broom, paper bats and a cobweb for a corner (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_halloween.py
Front is -Y; the witch flies that way. Her origin is on the broom under her, to hang her by; she is drawn to read as a black shape from
the side. The paper is 1.5 mm thick. A single bat and the cluster lie with their backs on y = 0; the string hangs from its origin, and
the cobweb's origin is the corner it is spun in.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
from fresh_lib import Prop
from mathutils import Matrix, Vector

PIECES, piece = lib.registry()

HAT, CLOAK, DRESS, SKINNY, HAIR, BOOT = "shadow", "grape_purple", "black", "pear_green", "food_orange", "rubber"
STICK, BRISTLE, BAND, STOCKING, BUCKLE = "wood_dark", "straw", "alien_violet", "fabric_green", "gold"
PAPER, THREAD, WEB = "black", "metal_dark", "hair_grey"


# ---- the witch -----------------------------------------------------------------------------------------------------------------------

def _broom(p):
    lib.sweep(p, STICK, [(0, -0.88, 0.035), (0, -0.45, 0.0), (0, 0.0, -0.012), (0, 0.50, 0.0)], [0.016, 0.02, 0.022, 0.022], n=5)
    lib.tube(p, BRISTLE, "y", [(y, r, r, 0, 0) for y, r in ((0.46, 0.038), (0.70, 0.095), (0.86, 0.11))], n=7)
    for k in range(7):
        turn = 2 * pi * k / 7
        away = Vector((cos(turn), 0, sin(turn)))
        root = away * 0.07 + Vector((0, 0.82, 0))
        tip = away * (0.155 + 0.03 * (k % 3)) + Vector((0, 1.02 + 0.06 * (k % 2), -0.01))
        lib.sweep(p, BRISTLE, [root, tip], [0.04, 0.002], n=3)


def _cloak(p):
    """A cape flung back from the shoulders: ridge along the middle, sides hanging, a torn lower edge."""
    across = (-1.0, -0.5, 0.0, 0.5, 1.0)
    tail = (0.16, -0.05, 0.22, -0.07, 0.11)
    rows = []
    for i, (y, ridge, wide, drop) in enumerate(((-0.10, 0.475, 0.10, 0.12), (0.14, 0.45, 0.20, 0.27), (0.46, 0.39, 0.23, 0.26),
                                                (0.72, 0.43, 0.25, 0.17))):
        rows.append([(s * wide, y + (tail[j] if i == 3 else 0.0), ridge - drop * s * s - (0.04 if i == 3 and j % 2 else 0.0))
                     for j, s in enumerate(across)])
    p.quads(CLOAK, rows, thick=0.012, facing=(0, 0, 1))


def _body(p):
    lib.sweep(p, DRESS, [(0, 0.04, 0.02), (0, 0.0, 0.2), (0, -0.07, 0.37), (0, -0.12, 0.47)], [0.11, 0.092, 0.115, 0.06], n=5)
    lib.sweep(p, DRESS, [(0, 0.0, 0.15), (0, 0.1, 0.03), (0, 0.24, -0.07)], [0.07, 0.14, 0.17], n=6)
    lib.sweep(p, BAND, [(0, 0.0, 0.2), (0, -0.013, 0.232)], [0.108, 0.108], n=5)
    lib.sweep(p, SKINNY, [(0, -0.11, 0.45), (0, -0.16, 0.55)], 0.033, n=4)


def _limbs(p, side):
    x = side
    lib.sweep(p, DRESS, [(x * 0.1, -0.06, 0.40), (x * 0.17, -0.19, 0.21), (x * 0.035, -0.41, 0.045)], [0.052, 0.04, 0.03], n=4)
    p.box(SKINNY, (x * 0.028, -0.42, 0.035), (0.05, 0.06, 0.055))
    lib.sweep(p, STOCKING, [(x * 0.08, 0.03, 0.04), (x * 0.11, -0.25, 0.0), (x * 0.11, -0.17, -0.27)], [0.065, 0.042, 0.028], n=4)
    lib.sweep(p, BOOT, [(x * 0.11, -0.185, -0.23), (x * 0.11, -0.16, -0.32), (x * 0.11, -0.27, -0.345), (x * 0.11, -0.38, -0.30)],
              [0.036, 0.05, 0.035, 0.004], n=4)


def _head(p):
    hol.ball(p, SKINNY, (0, -0.19, 0.61), 0.092, n=6)
    # the hooked nose and a chin that comes up to meet it
    lib.sweep(p, SKINNY, [(0, -0.25, 0.64), (0, -0.33, 0.625), (0, -0.375, 0.585), (0, -0.37, 0.55)], [0.035, 0.028, 0.019, 0.004],
              n=4)
    lib.sweep(p, SKINNY, [(0, -0.22, 0.555), (0, -0.295, 0.525), (0, -0.34, 0.54)], [0.04, 0.022, 0.003], n=4)


def _hat(p):
    tilt = Matrix.Rotation(radians(-12), 3, "X")
    centre = Vector((0, -0.18, 0.69))

    def at(x, y, z):
        return centre + tilt @ Vector((x, y, z))

    lib.skin(p, HAT, [[at(r * cos(2 * pi * k / 8), r * sin(2 * pi * k / 8), z) for k in range(8)]
                      for r, z in ((0.205, -0.008), (0.21, 0.004), (0.10, 0.018))])
    cone = [at(0, 0, 0.0), at(0, 0.005, 0.11), at(0, 0.035, 0.23), at(0, 0.12, 0.33), at(0, 0.23, 0.34)]
    lib.sweep(p, HAT, cone, [0.108, 0.076, 0.048, 0.026, 0.003], n=6)
    lib.sweep(p, BAND, [at(0, 0.0, 0.022), at(0, 0.002, 0.07)], [0.108, 0.095], n=6)
    # the buckle: on the front of the band, clear of the brim, leaning as the hat does
    lib.skin(p, BUCKLE, [[at(x, y, z) for x, z in ((-0.026, 0.03), (0.026, 0.03), (0.026, 0.064), (-0.026, 0.064))]
                         for y in (-0.097, -0.082)])


def _hair(p):
    for x, z, back, low in ((-0.07, 0.66, 0.30, 0.56), (0.07, 0.66, 0.33, 0.50), (-0.055, 0.59, 0.20, 0.38), (0.055, 0.59, 0.24, 0.42),
                            (0.0, 0.62, 0.42, 0.58)):
        lib.sweep(p, HAIR, [(x * 0.8, -0.16, z), (x * 1.7, 0.05, (z + low) / 2),
                            (x * 2.2, back, low)], [0.032, 0.034, 0.002], n=4)


@piece("Witch")
def witch():
    p = Prop("GD_Witch_01")
    _broom(p)
    _body(p)
    for side in (-1, 1):
        _limbs(p, side)
    _cloak(p)
    _head(p)
    _hair(p)
    _hat(p)
    return p


# ---- paper bats ----------------------------------------------------------------------------------------------------------------------

def _scalloped(tips, dip=0.012, steps=4):
    """A wing's lower edge: an arch from each tip to the next, bowing upwards."""
    out = []
    for (x0, z0), (x1, z1) in zip(tips, tips[1:]):
        for k in range(steps):
            t = k / steps
            out.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t + dip * sin(pi * t)))
    return out + [tips[-1]]


ROOT_LOW, ROOT_HIGH = (0.022, -0.018), (0.022, 0.022)
_UPPER = [ROOT_HIGH, (0.033, 0.034), (0.046, 0.046), (0.062, 0.055), (0.078, 0.058), (0.092, 0.056), (0.108, 0.052), (0.124, 0.045),
          (0.137, 0.035)]
_LOWER = _scalloped(((0.150, 0.018), (0.116, -0.014), (0.076, -0.026), (0.040, -0.034), ROOT_LOW))
WING = _UPPER + _LOWER
BODY = [ROOT_LOW, ROOT_HIGH, (0.016, 0.036), (0.019, 0.062), (0.006, 0.046), (-0.006, 0.046), (-0.019, 0.062), (-0.016, 0.036),
        (-0.022, 0.022), (-0.022, -0.018), (-0.014, -0.042), (-0.007, -0.033), (0.0, -0.047), (0.007, -0.033), (0.014, -0.042)]
THICK = 0.0015


def _bat(p, fold, place):
    """One bat: the wings creased forward by `fold` metres a metre from the body."""
    panels = [BODY, WING, [(-x, z) for x, z in WING]]
    hol.sheet(p, PAPER, panels, thick=THICK, lift=lambda x: -max(0.0, abs(x) - 0.022) * fold, place=place)


def _placed(at, size=1.0, roll=0.0, turn=0.0):
    matrix = Matrix.Rotation(radians(turn), 3, "Z") @ Matrix.Rotation(radians(roll), 3, "Y")

    def place(v):
        return Vector(at) + matrix @ Vector((v.x * size, v.y if abs(v.y) < 0.002 else v.y * size, v.z * size))

    return place


@piece("Bat")
def bat():
    p = Prop("GD_PaperBat_01")
    _bat(p, 0.35, _placed((0, -THICK / 2, 0)))
    return p


@piece("BatString")
def bat_string():
    p = Prop("GD_PaperBat_02")
    lib.sweep(p, THREAD, [(0.014 * sin(2 * pi * k / 8), 0, -0.014 + 0.014 * cos(2 * pi * k / 8)) for k in range(8)], 0.0016, n=3,
              closed=True)
    lib.rod(p, THREAD, (0, 0, -0.027), (0, 0, -0.86), 0.0012, n=3)
    for number, turn in enumerate((14, -26, 8, -12, 30)):
        _bat(p, 0.3, _placed((0, 0, -0.14 - 0.17 * number), 0.66, turn=turn))
    return p


@piece("BatCluster")
def bat_cluster():
    p = Prop("GD_PaperBat_03")
    for x, z, size, roll in ((-0.02, 0.0, 1.0, -12), (0.27, 0.14, 0.72, 20), (-0.28, 0.13, 0.62, -30), (0.22, -0.13, 0.55, 8),
                             (-0.23, -0.12, 0.8, 16), (0.04, 0.22, 0.46, -6), (0.44, 0.0, 0.42, 34)):
        _bat(p, 0.45, _placed((x, -THICK / 2, z), size, roll=roll))
    return p


# ---- cobweb --------------------------------------------------------------------------------------------------------------------------

@piece("Cobweb")
def cobweb():
    p = Prop("GD_Cobweb_01")
    reach = (0.56, 0.50, 0.60, 0.52, 0.58, 0.54)
    ways = [Vector((cos(radians(-18 * k)), 0, sin(radians(-18 * k)))) for k in range(6)]
    back = Vector((0, -0.0022, 0))
    for way, long in zip(ways, reach):
        lib.rod(p, WEB, back + way * 0.004, back + way * long, 0.0024, n=3)
    for ring, share in enumerate((0.2, 0.36, 0.52, 0.69, 0.86)):
        path = [back + ways[0] * reach[0] * share]
        for k in range(1, 6):
            near, far = ways[k - 1] * reach[k - 1] * share, ways[k] * reach[k] * share
            path += [back + (near + far) / 2 * (0.9 - 0.012 * ((ring + k) % 3)), back + far]
        lib.sweep(p, WEB, path, 0.0018, n=3)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
