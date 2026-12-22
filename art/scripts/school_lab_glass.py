"""The small science things: glassware, burners, the still, a microscope, balances, goggles, specimens, physics toys, models,
the fair volcano and board, a telescope, the seedling rack and a skull.

Run:  blender --python art/scripts/school_lab_glass.py
Sizes and parts are in docs/assets/briefs/school.md. Front is -Y; bench things stand on z = 0. Glass is `clear_glass` with a real
wall and rim, liquids stand clear of the wall, and graduations are colour in the glass; there is no text.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as ds
import fresh_inlay as inlay
import fresh_lib as lib
import school_lib as school
from fresh_lib import Prop, block, prism
from mathutils import Matrix, Vector

GLASS, MARK, IRON, STEEL, DARK, RUBBER = "clear_glass", "paint_white", "metal_dark", "metal_galv", "black", "rubber"
BRASS, CORK, WOOD, WOOD_DARK, PAPER = "gold", "crust", "wood_light", "wood_dark", "paper"
RED, BLUE, GREEN, YELLOW, ORANGE, PURPLE = "label_red", "label_blue", "apple_green", "paint_yellow", "basket_orange", "grape_purple"
LEAF, GRASS = "plant_green", "grass"
CYAN = "clear_cyan"
SKY = "tile_blue"
CRIMSON = "fabric_red"
GLOW = "glow_amber"
LIGHT = "light"
GRAY = "office_grey"
FROG = "pear_green"
TAN = "tan"
EARTH = "fabric_brown"
POINT = "point"
HINGE = "hinge"
BONE, DARK_HOLE, TOOTH = "horn_cream", "shadow", "egg_white"

PIECES, piece = school.registry()


# ---- glass and liquid ---------------------------------------------------------------------------------------------------------------

def vessel(p, profile, centre=(0.0, 0.0), n=14, spout=0.0, colour=GLASS):
    """A hollow turned vessel: (z, radius) pairs up the outside, over the rim, down the inside to a tiny last ring on its floor.
    With `spout`, the lip is pulled out to the left near the top."""
    top = max(z for z, _ in profile)
    rings = []
    for z, r in profile:
        ring = [list(q) for q in inlay.ring(n, r, z, *centre)]
        if spout and z > top - 0.012:
            ring[n // 2][0] -= spout * (z - top + 0.012) / 0.012
        rings.append(ring)
    lib.skin(p, colour, rings)


def liquid(p, colour, profile, centre=(0.0, 0.0), n=14):
    lib.lathe(p, colour, profile, centre=centre, n=n)


def marks(p, zs, half, long=0.45):
    """Graduation lines on the front of a vessel: short and long in turn."""
    lines = []
    for i, z in enumerate(zs):
        w = half * (1.0 if i % 2 else long)
        lines.append((MARK, inlay.rect(-w, z - 0.0009, w, z + 0.0009)))
    ds.paint(p, GLASS, lines, view=(0, -1, 0), where=lambda c: c.y < 0)


def beaker(p, centre, r, h, colour, level):
    t = 0.0022
    vessel(p, [(0.0, r - 0.004), (0.004, r), (h - 0.004, r), (h, r + 0.0025), (h - 0.001, r - t), (0.006, r - t), (0.006, 0.0006)],
           centre=centre, spout=0.007)
    liquid(p, colour, [(0.0068, r - t - 0.001), (h * level, r - t - 0.001)], centre=centre)
    lines = []
    for i in range(1, 6):
        w, z = (0.011 if i % 2 == 0 else 0.006), h * (0.14 * i + 0.05)
        lines.append((MARK, inlay.rect(centre[0] - w, z - 0.0009, centre[0] + w, z + 0.0009)))
    ds.paint(p, GLASS, lines, view=(0, -1, 0), where=lambda c: c.y < centre[1] - r * 0.6 and abs(c.x - centre[0]) < r)


@piece("Beaker01")
def beaker_set():
    """Three beakers of falling size, each with a spout, graduations and a different colored water."""
    p = Prop("SL_Beaker_01")
    for x, y, r, h, colour, level in ((-0.075, 0.01, 0.045, 0.115, BLUE, 0.55), (0.02, -0.01, 0.036, 0.09, GREEN, 0.7),
                                      (0.095, 0.008, 0.027, 0.066, ORANGE, 0.45)):
        beaker(p, (x, y), r, h, colour, level)
    return p


@piece("Beaker02")
def beaker_single():
    """One beaker with red water and a glass stirring rod leaning on its lip."""
    p = Prop("SL_Beaker_02")
    beaker(p, (0.0, 0.0), 0.045, 0.115, RED, 0.6)
    lib.rod(p, CYAN, (-0.012, 0.004, 0.0105), (0.066, 0.004, 0.165), 0.0035, n=8)
    return p


@piece("Flask01")
def flask_conical():
    """A conical flask with yellow liquid, a short neck and a rolled rim."""
    p = Prop("SL_Flask_01")
    vessel(p, [(0.0, 0.048), (0.006, 0.054), (0.108, 0.0175), (0.138, 0.0175), (0.142, 0.021), (0.146, 0.019), (0.141, 0.0148),
               (0.108, 0.0148), (0.01, 0.05), (0.006, 0.047), (0.006, 0.0006)])
    liquid(p, YELLOW, [(0.0072, 0.046), (0.01, 0.0482), (0.052, 0.0334)])
    for k, z in enumerate((0.035, 0.055, 0.075)):
        w = 0.006 + 0.003 * (k % 2)
        ds.paint(p, GLASS, [(MARK, inlay.rect(-w, z - 0.0009, w, z + 0.0009))], view=(0, -1, 0), where=lambda c: c.y < -0.012)
    return p


def _bulb(cz, r, neck, top, lats=(-90, -62, -34, -6, 22, 50, 70)):
    """The profile of a round flask: the ball, the neck and rim, and back down inside, `t` thick."""
    t = 0.0022
    outer = [(cz + r * sin(radians(a)), max(r * cos(radians(a)), 0.004)) for a in lats]
    mouth = [(top - 0.004, neck), (top, neck + 0.0035), (top - 0.002, neck - t)]
    inner = [(cz + (r - t) * sin(radians(a)), max((r - t) * cos(radians(a)), 0.0006)) for a in lats[::-1]]
    return outer + mouth + inner


def _bulb_liquid(p, colour, cz, r, centre=(0.0, 0.0)):
    inner = r - 0.0032
    profile = [(cz + inner * sin(radians(a)), max(inner * cos(radians(a)), 0.0006)) for a in (-88, -55, -20, 6)]
    liquid(p, colour, profile, centre=centre, n=12)


def cork_ring(p, z0):
    lib.lathe(p, CORK, [(z0, 0.026), (z0, 0.043), (z0 + 0.004, 0.047), (z0 + 0.014, 0.047), (z0 + 0.018, 0.043), (z0 + 0.018, 0.031),
                        (z0 + 0.012, 0.027)], n=14, wrap=True)


@piece("Flask02")
def flask_round():
    """A round-bottomed flask with purple liquid sitting on a cork ring."""
    p = Prop("SL_Flask_02")
    cork_ring(p, 0.0)
    vessel(p, _bulb(0.0535, 0.048, 0.0135, 0.17))
    _bulb_liquid(p, PURPLE, 0.0535, 0.048)
    return p


@piece("Flask03")
def flask_volumetric():
    """A volumetric flask: a pear bulb on a flat foot, a long thin neck with its one mark and a stopper."""
    p = Prop("SL_Flask_03")
    vessel(p, [(0.0, 0.03), (0.004, 0.036), (0.03, 0.048), (0.058, 0.043), (0.085, 0.02), (0.1, 0.0095), (0.212, 0.0095), (0.216, 0.0125),
               (0.214, 0.0072), (0.1, 0.0072), (0.085, 0.0175), (0.058, 0.0405), (0.03, 0.0455), (0.006, 0.033), (0.006, 0.0006)])
    liquid(p, SKY, [(0.0072, 0.032), (0.03, 0.0443), (0.058, 0.0393), (0.085, 0.0163), (0.1, 0.0061), (0.15, 0.0061)])
    ds.paint(p, GLASS, [(MARK, inlay.rect(-0.012, 0.149, 0.012, 0.153))], view=(0, -1, 0), where=lambda c: c.y < -0.004)
    lib.lathe(p, CRIMSON, [(0.2135, 0.0066), (0.217, 0.0085), (0.219, 0.014), (0.234, 0.012), (0.236, 0.007)], n=8)
    return p


@piece("TestTubes01")
def test_tubes():
    """A wooden rack with six test tubes standing through holes in its top board, each filled to a different height."""
    p = Prop("SL_TestTubes_01")
    xs = [-0.0825 + 0.033 * k for k in range(6)]
    block(p, WOOD_DARK, (-0.115, -0.032, 0.0), (0.115, 0.032, 0.014), cut=0.005)
    for s in (-1, 1):
        block(p, WOOD_DARK, (s * 0.108 - 0.006, -0.024, 0.012), (s * 0.108 + 0.006, 0.024, 0.086), cut=0.002)
    inlay.slab(p, WOOD, inlay.rect(-0.116, -0.03, 0.116, 0.03), inlay.plane((0, 0, 0.096), (1, 0, 0), (0, 1, 0)), 0.012,
               holes=[lib.circle(8, 0.0108, x, 0.0) for x in xs])
    levels = ((RED, 0.1), (ORANGE, 0.075), (YELLOW, 0.125), (GREEN, 0.06), (BLUE, 0.11), (PURPLE, 0.09))
    for x, (colour, level) in zip(xs, levels):
        vessel(p, [(0.0135, 0.004), (0.017, 0.0085), (0.024, 0.0102), (0.163, 0.0102), (0.166, 0.0122), (0.165, 0.0086), (0.025, 0.0086),
                   (0.02, 0.0068), (0.0165, 0.0006)], centre=(x, 0.0), n=8)
        liquid(p, colour, [(0.0178, 0.0028), (0.022, 0.0062), (0.028, 0.0077), (level, 0.0077)], centre=(x, 0.0), n=8)
    return p


@piece("Cylinder01")
def graduated_cylinder():
    """A graduated cylinder on a hexagon foot, with a spout, many marks and green liquid."""
    p = Prop("SL_Cylinder_01")
    lib.lathe(p, BLUE, [(0.0, 0.052), (0.01, 0.052), (0.02, 0.03)], n=6)
    vessel(p, [(0.018, 0.018), (0.022, 0.024), (0.285, 0.024), (0.29, 0.027), (0.288, 0.0215), (0.028, 0.0215), (0.028, 0.0006)],
           spout=0.009)
    liquid(p, GREEN, [(0.029, 0.0203), (0.175, 0.0203)])
    marks(p, [0.05 + 0.017 * i for i in range(13)], 0.0095)
    return p


# ---- burners, stands and the still -------------------------------------------------------------------------------------------------

def burner(p, at, hose_to, part=True):
    """A Bunsen burner at (x, y): a heavy base, the gas nipple, the barrel with its air hole under a turning collar, and a hose
    from the nipple down to the floor, trailing to `hose_to` (x, y). Returns the height of the mouth."""
    x, y = at
    lib.lathe(p, IRON, [(0.0, 0.038), (0.006, 0.04), (0.012, 0.028), (0.024, 0.012)], centre=at, n=12)
    lib.lathe(p, STEEL, [(0.02, 0.0068), (0.125, 0.0068), (0.128, 0.0082), (0.133, 0.0082), (0.1325, 0.0055), (0.11, 0.0055)],
              centre=at, n=10)
    lib.rod(p, BRASS, (x, y, 0.027), (x + 0.034, y, 0.027), 0.0048, n=8)
    hx, hy = hose_to
    path = [(x + 0.028, y, 0.027), (x + 0.05, y, 0.026), (x + 0.068, y, 0.012), (x + 0.085, y + 0.006, 0.0068), (hx, hy, 0.0068)]
    school.bent_tube(p, ORANGE, path, 0.0068, bend=0.02, n=6, seg=1)

    def collar():
        lib.lathe(p, BRASS, [(0.033, 0.0092), (0.052, 0.0092), (0.052, 0.0076), (0.033, 0.0076)], centre=at, n=10, wrap=True)
        ds.paint(p, BRASS, [(DARK, inlay.rect(x - 0.0028, 0.037, x + 0.0028, 0.048))], view=(0, -1, 0), where=lambda c: c.y < y - 0.006)
    if part:
        with p.part("Collar", pivot=(x, y, 0.042), kind="spin", axis="z", limit=360):
            collar()
    else:
        collar()
    return 0.133


def flame(p, at, z):
    """A closed flame: a blue cone with an amber tip."""
    lib.lathe(p, "wing_blue", [(z - 0.002, 0.0045), (z + 0.008, 0.0095), (z + 0.03, 0.0085), (z + 0.046, 0.0052)], centre=at, n=8)
    lib.lathe(p, GLOW, [(z + 0.046, 0.0052), (z + 0.062, 0.0028), (z + 0.074, 0.0003)], centre=at, n=8)


@piece("BunsenBurner01")
def bunsen():
    """A Bunsen burner with its hose."""
    p = Prop("SL_BunsenBurner_01")
    burner(p, (0.0, 0.0), (0.16, 0.035))
    return p


@piece("BunsenBurner02")
def bunsen_lit():
    """The burner lit: a blue and amber flame and its light."""
    p = Prop("SL_BunsenBurner_02")
    mouth = burner(p, (0.0, 0.0), (0.16, 0.035))
    flame(p, (0.0, 0.0), mouth)
    p.emit(LIGHT, "Flame", pos=(0.0, 0.0, mouth + 0.04), colour="flame", range=1.2, intensity=0.5, flicker=True, when="on",
           shape=POINT)
    return p


def stand(p, x, y, height):
    """A retort stand: a flat heavy foot and its rod at (x, y)."""
    block(p, IRON, (x - 0.065, y - 0.075, 0.0), (x + 0.065, y + 0.045, 0.014), cut=0.006)
    lib.rod(p, STEEL, (x, y + 0.02, 0.013), (x, y + 0.02, height), 0.0055, n=8)
    lib.pin(p, IRON, (x, y + 0.02), 0.009, 0.0125, 0.022, n=6)


def clamp(p, rod_at, grip, radius, across=None):
    """A boss on the rod at `rod_at`, an arm to `grip` and two corked jaws that close round a tube of `radius`: from its sides for an
    upright neck, or along `across` for a sloping jacket."""
    a, g = Vector(rod_at), Vector(grip)
    block(p, IRON, (a.x - 0.012, a.y - 0.012, a.z - 0.013), (a.x + 0.012, a.y + 0.012, a.z + 0.013), cut=0.003)
    lib.rod(p, DARK, (a.x + 0.009, a.y, a.z), (a.x + 0.022, a.y, a.z), 0.0035, n=6)
    lib.pin(p, DARK, (a.x + 0.024, a.y), 0.006, a.z - 0.004, a.z + 0.004, n=6)
    way = Vector((g.x - a.x, g.y - a.y, 0)).normalized()
    side = Vector(across) if across else Vector((-way.y, way.x, 0))
    heel = g - way * (radius + 0.012)
    lib.rod(p, STEEL, a, heel, 0.0045, n=6)
    lib.rod(p, IRON, heel - side * (radius + 0.004), heel + side * (radius + 0.004), 0.005, n=6)
    for s in (-1, 1):
        jaw = side * s * (radius + 0.0035)
        lib.rod(p, IRON, heel + jaw, g + jaw + way * radius * 0.6, 0.0035, n=6)
        lib.rod(p, CORK, g + jaw * 0.82 - way * radius * 0.6, g + jaw * 0.82 + way * radius * 0.5, 0.0046, n=6)


def gauze_ring(p, rod_at, centre, z, radius):
    """A support ring held from the rod, with a square of wire gauze on it."""
    x, y = centre
    lib.sweep(p, IRON, [(x + radius * cos(2 * pi * k / 14), y + radius * sin(2 * pi * k / 14), z) for k in range(14)], 0.004, n=6,
              closed=True)
    lib.rod(p, IRON, (rod_at[0], rod_at[1], z), (x, y + radius, z), 0.004, n=6)
    block(p, IRON, (rod_at[0] - 0.01, rod_at[1] - 0.01, z - 0.011), (rod_at[0] + 0.01, rod_at[1] + 0.01, z + 0.011), cut=0.002)
    half = radius * 1.02
    for k in range(-2, 3):
        u = k * half / 2.4
        block(p, STEEL, (x + u - 0.0009, y - half, z + 0.0028), (x + u + 0.0009, y + half, z + 0.0046))
        block(p, STEEL, (x - half, y + u - 0.0009, z + 0.0042), (x + half, y + u + 0.0009, z + 0.006))


@piece("RetortStand01")
def retort_stand():
    """A retort stand holding a round flask by its neck over a lit burner, the flask resting on a gauze on its ring."""
    p = Prop("SL_RetortStand_01")
    stand(p, 0.0, 0.075, 0.46)
    mouth = burner(p, (0.0, 0.0), (0.17, -0.02), part=False)
    flame(p, (0.0, 0.0), mouth)
    z = 0.214
    gauze_ring(p, (0.0, 0.095), (0.0, 0.0), z, 0.045)
    cz = z + 0.006 + 0.05
    vessel(p, _bulb(cz, 0.05, 0.0135, cz + 0.125))
    _bulb_liquid(p, BLUE, cz, 0.05)
    clamp(p, (0.0, 0.095, cz + 0.085), (0.0, 0.0, cz + 0.085), 0.0135)
    p.emit(LIGHT, "Flame", pos=(0.0, 0.0, mouth + 0.04), colour="flame", range=1.2, intensity=0.5, flicker=True, when="on",
           shape=POINT)
    return p


@piece("Distillation01")
def distillation():
    """A still: a flask on a gauze over a burner, its side arm through a water-jacketed condenser with two hoses, and a receiving
    flask under the far end, held by two stands whose clamps grip the neck and the jacket."""
    p = Prop("SL_Distillation_01")
    fx, z = -0.2, 0.214
    stand(p, fx, 0.085, 0.45)
    stand(p, 0.02, 0.105, 0.36)
    mouth = burner(p, (fx, 0.0), (fx - 0.13, -0.05), part=False)
    flame(p, (fx, 0.0), mouth)
    gauze_ring(p, (fx, 0.105), (fx, 0.0), z, 0.045)
    cz = z + 0.056
    vessel(p, _bulb(cz, 0.05, 0.0135, cz + 0.12, lats=(-90, -55, -20, 20, 55)), centre=(fx, 0.0), n=12)
    _bulb_liquid(p, "leather_brown", cz, 0.05, centre=(fx, 0.0))
    lib.lathe(p, RUBBER, [(cz + 0.116, 0.0105), (cz + 0.122, 0.0165), (cz + 0.14, 0.0145)], centre=(fx, 0.0), n=8)
    clamp(p, (fx, 0.105, cz + 0.095), (fx, 0.0, cz + 0.095), 0.0135)
    start, end = Vector((fx + 0.008, 0.0, cz + 0.07)), Vector((0.19, 0.0, 0.165))
    d = (end - start).normalized()
    lib.rod(p, CYAN, start, end, 0.0055, n=8)
    j0, j1 = start.lerp(end, 0.2), start.lerp(end, 0.82)
    side = Vector((0, 1, 0))
    up = d.cross(side)
    rings = []
    for s, r in ((0.0, 0.008), (0.012, 0.02), ((j1 - j0).length - 0.012, 0.02), ((j1 - j0).length, 0.008)):
        rings.append([j0 + d * s + (side * cos(2 * pi * k / 10) + up * sin(2 * pi * k / 10)) * r for k in range(10)])
    lib.skin(p, GLASS, rings)
    for t, to in ((0.1, (-0.04, -0.09)), (0.9, (0.12, -0.11))):
        root = j0.lerp(j1, t)
        hose = [root + Vector((0, -0.016, 0)), root + Vector((0, -0.045, -0.004)), Vector((to[0], to[1] + 0.01, 0.05)),
                Vector((to[0], to[1], 0.0062)), Vector((to[0] + 0.07, to[1] - 0.02, 0.0062))]
        school.bent_tube(p, ORANGE, hose, 0.0062, bend=0.04, n=5, seg=1)
    mid = start.lerp(end, 0.5)
    clamp(p, (0.02, 0.125, mid.z), (mid.x, 0.0, mid.z), 0.02, across=(-d.z, 0.0, d.x))
    lib.rod(p, CYAN, end - d * 0.004, (end.x + 0.012, 0.0, 0.11), 0.005, n=8)
    rx = end.x + 0.012
    vessel(p, [(0.0, 0.042), (0.006, 0.048), (0.095, 0.0155), (0.12, 0.0155), (0.124, 0.019), (0.122, 0.013), (0.095, 0.013),
               (0.006, 0.043), (0.006, 0.0006)], centre=(rx, 0.0), n=10)
    liquid(p, SKY, [(0.0072, 0.041), (0.03, 0.033)], centre=(rx, 0.0), n=10)
    return p


# ---- instruments --------------------------------------------------------------------------------------------------------------------

@piece("Microscope01")
def microscope():
    """A student's microscope: horseshoe foot, stage with two clips over a mirror, a leaning arm, one inclined tube with its
    eyepiece, a nosepiece with two objectives and a coarse knob on each side."""
    p = Prop("SL_Microscope_01")
    foot = [(-0.07, -0.075), (-0.035, -0.075), (-0.035, -0.02), (0.035, -0.02), (0.035, -0.075), (0.07, -0.075), (0.07, 0.055),
            (0.045, 0.08), (-0.045, 0.08), (-0.07, 0.055)]
    prism(p, IRON, foot, 0.0, 0.022, bevel=0.005)
    block(p, IRON, (-0.022, 0.035, 0.02), (0.022, 0.066, 0.095), cut=0.006)
    arm = [(0.038, 0.085), (0.066, 0.085), (0.092, 0.16), (0.08, 0.245), (0.03, 0.285), (0.006, 0.262), (0.046, 0.232), (0.056, 0.168)]
    prism(p, BLUE, arm, -0.017, 0.017, bevel=0.004, plane="x")
    inlay.slab(p, DARK, inlay.rect(-0.055, -0.058, 0.055, 0.045), inlay.plane((0, 0, 0.118), (1, 0, 0), (0, 1, 0)), 0.01,
               holes=[lib.circle(10, 0.012, 0.0, -0.022)])
    block(p, IRON, (-0.016, 0.038, 0.093), (0.016, 0.062, 0.11))
    for s in (-1, 1):
        lib.pin(p, STEEL, (s * 0.036, 0.012), 0.004, 0.117, 0.127, n=6)
        lib.sweep(p, STEEL, [(s * 0.036, 0.012, 0.1235), (s * 0.026, -0.012, 0.1235), (s * 0.02, -0.032, 0.1195)], 0.0022, n=4)
    block(p, CYAN, (-0.03, -0.034, 0.1178), (0.03, -0.01, 0.1202))
    lib.sweep(p, IRON, [(-0.031, -0.022, 0.066), (-0.031, -0.022, 0.044), (0.0, -0.022, 0.02), (0.031, -0.022, 0.044),
                        (0.031, -0.022, 0.066)], 0.004, n=6)
    lib.pin(p, IRON, (0.0, -0.022), 0.006, 0.004, 0.022, n=6)
    block(p, IRON, (-0.008, -0.024, 0.006), (0.008, 0.01, 0.014))
    lib.sweep(p, STEEL, [(0.0, -0.0245, 0.0635), (0.0, -0.019, 0.0685)], 0.027, n=12)
    for s in (-1, 1):
        lib.rod(p, IRON, (s * 0.025, -0.022, 0.066), (s * 0.033, -0.022, 0.066), 0.0045, n=6)
    lower, upper = Vector((0.0, -0.022, 0.175)), Vector((0.0, -0.075, 0.305))
    d = (upper - lower).normalized()
    lib.sweep(p, STEEL, [lower, upper], 0.0165, n=10)
    lib.sweep(p, DARK, [upper - d * 0.004, upper + d * 0.026], [0.0125, 0.0125], n=10)
    lib.sweep(p, DARK, [upper + d * 0.024, upper + d * 0.036], [0.017, 0.015], n=10)
    block(p, BLUE, (-0.012, -0.036, 0.21), (0.012, 0.062, 0.245), cut=0.004)
    lib.pin(p, IRON, (0.0, -0.022), 0.022, 0.163, 0.177, n=12)
    for x, z in ((-0.009, 0.14), (0.009, 0.147)):
        lib.sweep(p, BRASS, [(x * 0.7, -0.022, 0.166), (x * 1.3, -0.022, z)], [0.0075, 0.005], n=8)
    for s, name in ((-1, "KnobLeft"), (1, "KnobRight")):
        with p.part(name, pivot=(s * 0.02, 0.068, 0.175), kind="spin", axis="x", limit=360):
            lib.lathe(p, DARK, [(s * 0.016, 0.008), (s * 0.026, 0.008)][::s], centre=(0.068, 0.175), axis="x", n=8)
            lib.tube(p, DARK, "x", [(t, 0.02, 0.02, 0.068, 0.175) for t in sorted((s * 0.0255, s * 0.038))], n=14, flute=0.9)
    return p


@piece("Balance01")
def triple_beam():
    """A triple beam balance: a long base, a steel pan on its cradle, the knife stand, three beams each with a sliding rider and the
    pointer post with its zero mark."""
    p = Prop("SL_Balance_01")
    block(p, GRAY, (-0.2, -0.062, 0.0), (0.2, 0.062, 0.028), cut=0.014)
    for x in (-0.175, 0.175):
        block(p, RUBBER, (x - 0.012, -0.058, 0.0), (x + 0.012, 0.058, 0.004))
    for s in (-1, 1):
        prism(p, IRON, [(-0.077, 0.026), (-0.033, 0.026), (-0.046, 0.108), (-0.064, 0.108)], s * 0.028, s * 0.036, bevel=0.002,
              plane="y")
    lib.rod(p, STEEL, (-0.055, -0.042, 0.1), (-0.055, 0.042, 0.1), 0.0042, n=8)
    lib.pin(p, IRON, (-0.142, 0.0), 0.013, 0.026, 0.1, n=10)
    lib.lathe(p, STEEL, [(0.098, 0.012), (0.103, 0.05), (0.11, 0.056), (0.115, 0.056), (0.114, 0.052), (0.107, 0.047), (0.106, 0.0006)],
              centre=(-0.142, 0.0), n=16)
    block(p, IRON, (-0.142, -0.007, 0.072), (-0.05, 0.007, 0.082))
    block(p, IRON, (-0.062, -0.026, 0.0935), (-0.048, 0.026, 0.1063), cut=0.003)
    rows = ((-0.02, 0.112, 0.09, "Rider1"), (0.0, 0.102, 0.02, "Rider2"), (0.02, 0.092, 0.115, "Rider3"))
    for y, z, at, name in rows:
        block(p, IRON, (-0.052, y - 0.003, z - 0.004), (0.172, y + 0.003, z + 0.004))
        ticks = [(MARK, inlay.rect(-0.02 + 0.019 * k, z - 0.002, -0.0175 + 0.019 * k, z + 0.004)) for k in range(10)]
        ds.paint(p, IRON, ticks, view=(0, -1, 0), where=lambda c, y=y: abs(c.y - y + 0.003) < 0.001)
        block(p, IRON, (-0.047, y - 0.0035, z - 0.006), (-0.038, y + 0.0035, z + 0.006))
        with p.part(name, pivot=(at, y, z), kind="slide", axis="x", limit=0.05):
            lib.frame(p, BRASS, lib.chamfered(y, z - 0.001, 0.0065, 0.0105, 0.002), lib.chamfered(y, z, 0.0032, 0.0042, 0.0008),
                      at - 0.007, at + 0.007, plane="x")
    block(p, IRON, (0.17, -0.024, 0.089), (0.182, 0.024, 0.115), cut=0.002)
    lib.sweep(p, RED, [(0.18, 0.0, 0.102), (0.194, 0.0, 0.102)], [0.004, 0.0008], n=4)
    prism(p, GRAY, [(0.186, 0.026), (0.199, 0.026), (0.199, 0.132), (0.194, 0.132)], -0.012, 0.012, plane="y")
    ds.paint(p, GRAY, [(DARK, inlay.rect(-0.01, 0.1008, 0.01, 0.1032))], view=(-1, 0, 0), where=lambda c: c.x > 0.17)
    return p


def _pan(p, x, z, weight):
    """A pan hung by a ring and three wires, `z` its hanger's height."""
    floor = z - 0.13
    lib.lathe(p, BRASS, [(floor - 0.004, 0.02), (floor, 0.052), (floor + 0.01, 0.06), (floor + 0.008, 0.054), (floor + 0.003, 0.048),
                         (floor + 0.0025, 0.0006)], centre=(x, 0.0), n=14)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        lib.rod(p, STEEL, (x, 0.0, z - 0.0095), (x + 0.056 * cos(a), 0.056 * sin(a), floor + 0.008), 0.0016, n=4)
    lib.sweep(p, STEEL, [(x + 0.008 * cos(2 * pi * k / 8), 0.0, z - 0.002 + 0.008 * sin(2 * pi * k / 8)) for k in range(8)], 0.0022,
              n=4, closed=True)
    if weight:
        lib.lathe(p, IRON, [(floor + 0.002, 0.018), (floor + 0.028, 0.016), (floor + 0.03, 0.006), (floor + 0.038, 0.008)],
                  centre=(x, 0.0), n=10)


@piece("Balance02")
def two_pan():
    """A two-pan balance: foot, column with its scale, a beam that swings on the pivot with a pointer, and two pans that hang level."""
    p = Prop("SL_Balance_02")
    block(p, WOOD_DARK, (-0.14, -0.07, 0.0), (0.14, 0.07, 0.03), cut=0.012)
    lib.lathe(p, BRASS, [(0.028, 0.026), (0.04, 0.012), (0.27, 0.008)], n=10)
    block(p, BRASS, (-0.012, -0.006, 0.255), (0.012, 0.012, 0.285), cut=0.003)
    scale = [(-0.05, 0.05), (0.05, 0.05), (0.038, 0.068), (-0.038, 0.068)]
    inlay.slab(p, PAPER, scale, inlay.plane((0, -0.012, 0), (1, 0, 0), (0, 0, 1)), 0.006,
               marks=[(DARK, inlay.rect(0.012 * k - 0.001, 0.056, 0.012 * k + 0.001, 0.067)) for k in range(-2, 3)])
    pivot = (0.0, -0.012, 0.27)
    lib.rod(p, IRON, (0.0, -0.02, 0.27), (0.0, 0.0, 0.27), 0.004, n=8)
    with p.part("Beam", pivot=pivot, kind=HINGE, axis="y", limit=12):
        prism(p, BRASS, [(-0.16, 0.264), (-0.02, 0.26), (0.0, 0.258), (0.02, 0.26), (0.16, 0.264), (0.16, 0.272), (0.0, 0.284),
                         (-0.16, 0.272)], -0.022, -0.016, bevel=0.0015, plane="y")
        lib.sweep(p, DARK, [(0.0, -0.019, 0.262), (0.0, -0.019, 0.066)], [0.0035, 0.0012], n=4)
        for s in (-1, 1):
            lib.rod(p, BRASS, (s * 0.155, -0.02, 0.268), (s * 0.155, 0.004, 0.268), 0.0035, n=6)
    for s, name, weight in ((-1, "PanLeft", True), (1, "PanRight", False)):
        with p.part(name, pivot=(s * 0.155, 0.0, 0.268), kind=HINGE, axis="y", limit=-12, on="Beam"):
            _pan(p, s * 0.155, 0.268, weight)
    return p


@piece("Goggles01")
def goggles():
    """Safety goggles lying on the desk: a soft frame with two clear lenses, side vents and the elastic strap looped behind."""
    p = Prop("SL_Goggles_01")
    outline = [(-0.088, 0.012), (-0.082, 0.004), (-0.03, 0.004), (-0.014, 0.014), (0.0, 0.02), (0.014, 0.014), (0.03, 0.004),
               (0.082, 0.004), (0.088, 0.012), (0.088, 0.052), (0.078, 0.062), (-0.078, 0.062), (-0.088, 0.052)]
    lens = [(0.012, 0.028), (0.032, 0.014), (0.072, 0.014), (0.078, 0.026), (0.078, 0.046), (0.068, 0.052), (0.022, 0.052), (0.012, 0.044)]
    holes = [lib.counter_clockwise([(s * u, v) for u, v in lens]) for s in (-1, 1)]
    for s in (-1, 1):
        pane = [(s * (0.045 + (u - 0.045) * 1.04), 0.033 + (v - 0.033) * 1.05 - 0.004) for u, v in lens]
        lib.prism(p, GLASS, lib.counter_clockwise(pane), -0.0345, -0.032, plane="y")
    inlay.slab(p, BLUE, outline, inlay.plane((0, -0.038, -0.004), (1, 0, 0), (0, 0, 1)), 0.012, holes=holes)
    for s in (-1, 1):
        side = [(-0.03, 0.0), (0.014, 0.008), (0.014, 0.05), (-0.03, 0.058)]
        x = sorted((s * 0.074, s * 0.09))
        lib.prism(p, BLUE, side, x[0], x[1], bevel=0.003, plane="x")
        for k in range(3):
            block(p, DARK, (s * 0.089 - 0.0025, -0.02 + 0.01 * k, 0.018), (s * 0.089 + 0.0025, -0.015 + 0.01 * k, 0.038))
    strap = [(0.084, 0.008), (0.1, 0.04), (0.072, 0.082), (0.02, 0.092), (-0.04, 0.086), (-0.096, 0.052), (-0.084, 0.008)]
    lib.skin(p, "black_b", [[(u - 0.002, v, 0.0), (u + 0.002, v, 0.0), (u + 0.002, v, 0.016), (u - 0.002, v, 0.016)] for u, v in strap])
    return p


# ---- specimens and physics ------------------------------------------------------------------------------------------------------------

def _jar(p, x, r, h, lid):
    vessel(p, [(0.0, r - 0.006), (0.006, r), (h - 0.012, r), (h, r - 0.008), (h + 0.008, r - 0.008), (h + 0.008, r - 0.011),
               (h - 0.002, r - 0.011), (h - 0.014, r - 0.003), (0.006, r - 0.003), (0.006, 0.0006)], centre=(x, 0.0), n=12)
    liquid(p, "clear_water", [(0.0072, r - 0.0045), (h - 0.022, r - 0.0045)], centre=(x, 0.0), n=12)
    lib.lathe(p, lid, [(h + 0.002, r - 0.006), (h + 0.022, r - 0.006), (h + 0.026, r - 0.012)], centre=(x, 0.0), n=12)
    front = [[(x + (r + 0.0006) * cos(radians(a)), (r + 0.0006) * sin(radians(a)), z) for a in (-116, -90, -64)] for z in (0.012, 0.032)]
    p.quads(PAPER, front, thick=0.001, facing=(0, -1, 0))


def _blob(p, colour, centre, rx, ry, rz, n=8):
    x, y, z = centre
    lib.tube(p, colour, "z", [(z - rz, rx * 0.45, ry * 0.45, x, y), (z - rz * 0.4, rx, ry, x, y),
                              (z + rz * 0.45, rx * 0.95, ry * 0.95, x, y),
                              (z + rz, rx * 0.4, ry * 0.4, x, y)], n=n)


@piece("SpecimenJars01")
def specimen_jars():
    """Three labelled jars with lids in clear fluid: a frog, a coiled snake and a fish."""
    p = Prop("SL_SpecimenJars_01")
    _jar(p, -0.11, 0.05, 0.14, IRON)
    _blob(p, FROG, (-0.11, 0.0, 0.074), 0.017, 0.012, 0.026)
    _blob(p, FROG, (-0.11, -0.002, 0.108), 0.014, 0.011, 0.011)
    for s in (-1, 1):
        lib.rod(p, FROG, (-0.11 + s * 0.012, 0.0, 0.088), (-0.11 + s * 0.031, -0.004, 0.064), 0.0045, n=5)
        lib.sweep(p, FROG, [(-0.11 + s * 0.01, 0.0, 0.055), (-0.11 + s * 0.035, -0.006, 0.05), (-0.11 + s * 0.016, -0.004, 0.03),
                                    (-0.11 + s * 0.03, -0.006, 0.012)], 0.0052, n=5)
        _blob(p, DARK, (-0.11 + s * 0.007, -0.012, 0.114), 0.0028, 0.0028, 0.0028, n=6)
    _jar(p, 0.005, 0.044, 0.11, CRIMSON)
    coil = [(0.005 + (0.028 - 0.0004 * k) * cos(k * pi / 5), (0.028 - 0.0004 * k) * sin(k * pi / 5), 0.018 + 0.0027 * k) for k in range(22)]
    lib.sweep(p, TAN, coil, [0.0025 + 0.0045 * min(k, 14) / 14 for k in range(22)], n=6)
    _blob(p, TAN, coil[-1], 0.008, 0.008, 0.007)
    _jar(p, 0.108, 0.038, 0.16, IRON)
    lib.tube(p, ORANGE, "z", [(0.035, 0.002, 0.002, 0.108, 0.0), (0.06, 0.016, 0.008, 0.108, 0.0), (0.09, 0.019, 0.01, 0.108, 0.0),
                              (0.112, 0.009, 0.006, 0.108, 0.0), (0.12, 0.003, 0.003, 0.108, 0.0)], n=8)
    prism(p, ORANGE, [(0.108, 0.114), (0.124, 0.138), (0.108, 0.13), (0.092, 0.138)], -0.0015, 0.0015, plane="y")
    _blob(p, DARK, (0.112, -0.009, 0.052), 0.003, 0.003, 0.003, n=6)
    lib.rod(p, CYAN, (0.108, 0.002, 0.116), (0.108, 0.002, 0.163), 0.0014, n=4)
    return p


def _clip(p, centre, turn):
    cx, cy = centre
    c, s = cos(radians(turn)), sin(radians(turn))
    loop = [(-0.016, -0.005), (0.013, -0.005), (0.016, 0.0), (0.013, 0.005), (-0.012, 0.005), (-0.014, 0.001), (0.008, 0.001)]
    lib.sweep(p, STEEL, [(cx + u * c - v * s, cy + u * s + v * c, 0.0016) for u, v in loop], 0.0016, n=4)


@piece("Magnet01")
def magnet():
    """A horseshoe magnet lying on the desk, its steel poles bare, with a few paper clips drawn up to them."""
    p = Prop("SL_Magnet_01")
    outer = [(0.05 * cos(radians(a)), 0.02 + 0.05 * sin(radians(a))) for a in range(0, 181, 20)]
    inner = [(0.022 * cos(radians(a)), 0.02 + 0.022 * sin(radians(a))) for a in range(180, -1, -20)]
    prism(p, RED, [(0.05, -0.035)] + outer + [(-0.05, -0.035), (-0.022, -0.035)] + inner + [(0.022, -0.035)], 0.0, 0.022, bevel=0.003)
    for s in (-1, 1):
        prism(p, STEEL, inlay.rect(s * 0.036 - 0.0142, -0.066, s * 0.036 + 0.0142, -0.0345), 0.0, 0.022, bevel=0.003)
    _clip(p, (-0.038, -0.079), 100)
    _clip(p, (-0.018, -0.083), 62)
    _clip(p, (0.047, -0.082), 115)
    _clip(p, (0.012, -0.1), 8)
    return p


@piece("PrismStand01")
def prism_stand():
    """A glass prism on a small turntable, a white card beside it showing the spread of colours."""
    p = Prop("SL_PrismStand_01")
    block(p, IRON, (-0.11, -0.055, 0.0), (0.11, 0.055, 0.012), cut=0.01)
    lib.pin(p, STEEL, (-0.05, 0.0), 0.007, 0.01, 0.066, n=10)
    lib.lathe(p, DARK, [(0.064, 0.03), (0.072, 0.034), (0.076, 0.032)], centre=(-0.05, 0.0), n=14)
    tri = [(-0.05 + 0.036 * cos(radians(a)), 0.036 * sin(radians(a))) for a in (90, 210, 330)]
    prism(p, GLASS, tri, 0.0755, 0.135, bevel=0.0015)
    stripes = [(colour, inlay.rect(0.025, 0.022 + 0.011 * k, 0.095, 0.033 + 0.011 * k))
               for k, colour in enumerate((PURPLE, BLUE, GREEN, YELLOW, ORANGE, RED))]
    inlay.slab(p, MARK, inlay.rect(0.018, 0.0105, 0.102, 0.1), inlay.plane((0, 0.012, 0), (1, 0, 0), (0, 0, 1)), 0.008, marks=stripes)
    lib.rod(p, "glow_white", (-0.108, -0.01, 0.105), (-0.072, -0.002, 0.105), 0.0022, n=4)
    block(p, DARK, (-0.11, -0.022, 0.01), (-0.094, 0.0, 0.114), cut=0.003)
    return p


def _sphere(p, colour, centre, r, n=10):
    x, y, z = centre
    profile = [(z + r * sin(radians(a)), r * cos(radians(a))) for a in (-90, -55, -18, 18, 55, 90)]
    profile[0], profile[-1] = (z - r, r * 0.04), (z + r, r * 0.04)
    lib.lathe(p, colour, profile, centre=(x, y), n=n)


@piece("Pendulum01")
def pendulum():
    """Newton's cradle: a base, two bent rails and five steel balls, each on a V of threads; the end balls swing."""
    p = Prop("SL_Pendulum_01")
    block(p, WOOD_DARK, (-0.11, -0.075, 0.0), (0.11, 0.075, 0.024), cut=0.01)
    top, rail_y, r = 0.19, 0.055, 0.017
    for y in (-rail_y, rail_y):
        school.bent_tube(p, STEEL, [(-0.092, y, 0.022), (-0.092, y, top), (0.092, y, top), (0.092, y, 0.022)], 0.0048, bend=0.022, n=8)
    for k in range(5):
        x = (k - 2) * (2 * r - 0.0004)

        def ball(x=x):
            _sphere(p, GRAY, (x, 0.0, 0.075), r, n=12)
            lib.pin(p, IRON, (x, 0.0), 0.0035, 0.075 + r - 0.002, 0.075 + r + 0.005, n=6)
            for y in (-rail_y, rail_y):
                lib.rod(p, "linen", (x, y, top), (x, 0.0, 0.075 + r + 0.003), 0.0008, n=4)
        if k in (0, 4):
            name, limit = ("BallLeft", 40) if k == 0 else ("BallRight", -40)
            with p.part(name, pivot=(x, 0.0, top), kind=HINGE, axis="y", limit=limit):
                ball()
        else:
            ball()
    return p


@piece("StaticGlobe01")
def static_globe():
    """A static generator: a base with a switch and a pulley knob, an insulating column with its belt, a big steel dome, and a
    wand with a small ball standing by it."""
    p = Prop("SL_StaticGlobe_01")
    block(p, BLUE, (-0.11, -0.095, 0.0), (0.11, 0.095, 0.075), cut=0.016)
    block(p, RED, (-0.07, -0.103, 0.03), (-0.042, -0.092, 0.05), cut=0.004)
    lib.lathe(p, DARK, [(-0.106, 0.012), (-0.092, 0.015)], centre=(0.045, 0.04), axis="y", n=10)
    lib.lathe(p, IRON, [(0.073, 0.055), (0.09, 0.048), (0.096, 0.04)], n=14)
    lib.lathe(p, "clear_white", [(0.092, 0.031), (0.3, 0.031), (0.3, 0.028), (0.092, 0.028)], n=12, wrap=True)
    block(p, CRIMSON, (-0.012, -0.004, 0.09), (0.012, 0.004, 0.305))
    lib.lathe(p, IRON, [(0.292, 0.036), (0.31, 0.045)], n=14)
    profile = [(0.41 + 0.11 * sin(radians(a)), 0.11 * cos(radians(a))) for a in (-70, -52, -30, -8, 14, 36, 58, 76)]
    lib.lathe(p, STEEL, profile + [(0.521, 0.004)], n=18)
    lib.pin(p, IRON, (0.17, -0.02), 0.035, 0.0, 0.014, n=12)
    lib.rod(p, "clear_white", (0.17, -0.02, 0.012), (0.17, -0.02, 0.3), 0.007, n=8)
    lib.rod(p, STEEL, (0.17, -0.02, 0.3), (0.156, -0.015, 0.355), 0.004, n=6)
    _sphere(p, STEEL, (0.156, -0.015, 0.365), 0.022)
    p.emit("switch", "Switch", pos=(-0.056, -0.103, 0.04), controls=[], action="toggle", by=["human", "alien"])
    return p


# ---- models on stands ----------------------------------------------------------------------------------------------------------------

@piece("DNA01")
def dna():
    """A double helix of ten rungs on a base: two backbones and base pairs in four colours."""
    p = Prop("SL_DNA_01")
    lib.lathe(p, IRON, [(0.0, 0.085), (0.018, 0.085), (0.026, 0.07)], n=16)
    lib.pin(p, STEEL, (0.0, 0.0), 0.005, 0.02, 0.47, n=8)
    r, z0, step, turn = 0.068, 0.06, 0.043, radians(36)
    pairs = ((RED, YELLOW), (BLUE, GREEN), (GREEN, BLUE), (YELLOW, RED), (RED, YELLOW))
    for k in range(10):
        a, z = turn * k, z0 + step * k
        end = Vector((r * cos(a), r * sin(a), z))
        low, high = pairs[k % 5]
        lib.rod(p, low, (0.0, 0.0, z), end, 0.008, n=6)
        lib.rod(p, high, (0.0, 0.0, z), (-end.x, -end.y, z), 0.008, n=6)
    for s, colour in ((1, MARK), (-1, SKY)):
        path = [(s * r * cos(turn * t / 2), s * r * sin(turn * t / 2), z0 + step * t / 2) for t in range(-1, 20)]
        lib.sweep(p, colour, path, 0.0095, n=6)
        lib.rod(p, colour, path[0], (path[0][0] * 0.8, path[0][1] * 0.8, 0.022), 0.006, n=6)
    lib.lathe(p, STEEL, [(0.466, 0.01), (0.48, 0.008), (0.486, 0.002)], n=8)
    return p


@piece("Molecule01")
def molecule():
    """A ball and stick model of a small molecule (two carbons, an oxygen and six hydrogens) on a wooden foot."""
    p = Prop("SL_Molecule_01")
    lib.lathe(p, WOOD, [(0.0, 0.07), (0.016, 0.07), (0.024, 0.056)], n=16)
    carbons = (Vector((-0.06, 0.0, 0.17)), Vector((0.025, 0.0, 0.205)))
    oxygen = Vector((0.11, 0.0, 0.17))
    lib.rod(p, STEEL, (-0.028, 0.0, 0.02), carbons[0], 0.005, n=8)
    hydrogens = ((0, (-0.11, -0.05, 0.195)), (0, (-0.11, 0.05, 0.195)), (0, (-0.075, 0.0, 0.095)), (1, (0.022, -0.065, 0.245)),
                 (1, (0.022, 0.065, 0.245)))
    bonds = [(carbons[0], carbons[1]), (carbons[1], oxygen), (oxygen, Vector((0.145, 0.0, 0.225)))]
    bonds += [(carbons[i], Vector(h)) for i, h in hydrogens]
    for a, b in bonds:
        lib.rod(p, GRAY, a, b, 0.007, n=6)
    for c in carbons:
        _sphere(p, DARK, c, 0.031, n=12)
    _sphere(p, RED, oxygen, 0.029, n=12)
    for end in [Vector((0.145, 0.0, 0.225))] + [Vector(h) for _, h in hydrogens]:
        _sphere(p, MARK, end, 0.02, n=10)
    return p


@piece("Atom01")
def atom():
    """An atom model on a stand: a nucleus of protons and neutrons, three tilted orbits and an electron on each."""
    p = Prop("SL_Atom_01")
    mid = Vector((0.0, 0.0, 0.24))
    lib.lathe(p, IRON, [(0.0, 0.075), (0.014, 0.075), (0.024, 0.05)], n=16)
    lib.pin(p, STEEL, (0.0, 0.0), 0.005, 0.02, 0.22, n=8)
    spots = ((0.0, 0.0, -0.02), (0.019, 0.0, 0.0), (-0.01, 0.017, 0.0), (-0.01, -0.017, 0.0), (0.01, 0.012, 0.018), (-0.015, 0.0, 0.018),
             (0.01, -0.014, 0.018))
    for k, at in enumerate(spots):
        _sphere(p, RED if k % 2 else GRAY, mid + Vector(at), 0.017, n=8)
    for k, (tilt, spin) in enumerate(((68, 0), (68, 60), (68, 120))):
        turn = Matrix.Rotation(radians(spin), 3, "Z") @ Matrix.Rotation(radians(tilt), 3, "Y")
        ring = [mid + turn @ Vector((0.13 * cos(2 * pi * i / 24), 0.13 * sin(2 * pi * i / 24), 0.0)) for i in range(24)]
        lib.sweep(p, BRASS, ring, 0.0038, n=4, closed=True)
        _sphere(p, BLUE, ring[(5 + 8 * k) % 24], 0.013, n=8)
    low = min((mid + Matrix.Rotation(radians(68), 3, "Y") @ Vector((0.13, 0, 0))).z, mid.z)
    lib.pin(p, STEEL, (0.0, 0.0), 0.008, low - 0.004, low + 0.012, n=8)
    for spin in (0, 60, 120):                                           # an arm from the stem to the foot of each orbit
        foot = Matrix.Rotation(radians(spin), 3, "Z") @ Matrix.Rotation(radians(68), 3, "Y") @ Vector((0.13, 0.0, 0.0))
        lib.rod(p, STEEL, (0.0, 0.0, low + 0.004), mid + foot, 0.0035, n=6)
    return p


# ---- the fair --------------------------------------------------------------------------------------------------------------------------

def _house(p, x, y, turn, wall, roof):
    c, s = cos(radians(turn)), sin(radians(turn))

    def at(u, v):
        return (x + u * c - v * s, y + u * s + v * c)

    prism(p, wall, [at(-0.028, -0.02), at(0.028, -0.02), at(0.028, 0.02), at(-0.028, 0.02)], 0.028, 0.062)
    base = [at(-0.034, -0.026), at(0.034, -0.026), at(0.034, 0.026), at(-0.034, 0.026)]
    ridge = [at(-0.034, -0.001), at(0.034, -0.001), at(0.034, 0.001), at(-0.034, 0.001)]
    lib.skin(p, roof, [[(u, v, 0.061) for u, v in base], [(u, v, 0.088) for u, v in ridge]])


def _tree(p, x, y, high):
    lib.pin(p, "bark", (x, y), 0.006, 0.028, 0.05, n=6)
    lib.lathe(p, LEAF, [(0.046, 0.026), (0.046 + high, 0.001)], centre=(x, y), n=7)


@piece("Volcano01")
def volcano():
    """A papier-mache volcano on a painted board: a lumpy cone with an open crater full of lava, a run of it down the front into a
    pool, a river, and a little village with trees."""
    p = Prop("SL_Volcano_01")
    river = [(-0.3, -0.12), (-0.18, -0.14), (-0.12, -0.2), (-0.09, -0.225), (-0.14, -0.225), (-0.2, -0.17), (-0.3, -0.16)]
    inlay.slab(p, GRASS, lib.chamfered(0.0, 0.0, 0.33, 0.235, 0.02), inlay.plane((0, 0, 0.03), (1, 0, 0), (0, 1, 0)), 0.03,
               marks=[("water_blue", river)], back_colour=WOOD)
    rng = Random(4)
    n, cx, cy = 16, 0.06, 0.035
    levels = ((0.028, 0.18), (0.07, 0.135), (0.13, 0.095), (0.19, 0.066), (0.235, 0.048), (0.228, 0.038), (0.19, 0.022))
    rings = []
    for i, (z, r) in enumerate(levels):
        lump = [rng.uniform(0.9, 1.08) if i < 4 else rng.uniform(0.94, 1.06) for _ in range(n)]
        ragged = 0.009 if i == 4 else 0.0
        rings.append([(cx + r * q * cos(2 * pi * k / n), cy + r * q * sin(2 * pi * k / n), z + rng.uniform(-ragged, ragged))
                      for k, q in enumerate(lump)])
    runs = {0: (10, 11, 12), 1: (10, 11), 2: (11,), 3: (11, 12)}

    def paint(i, k):
        if i >= 4:
            return RED if i == 4 else GLOW
        return RED if k in runs[i] else EARTH
    inlay.shell(p, rings, paint, caps=(EARTH, GLOW))
    low = rings[0]
    pool = [low[10][:2], (cx - 0.1, cy - 0.2), (cx - 0.05, cy - 0.235), (cx + 0.02, cy - 0.215), low[13][:2], low[12][:2], low[11][:2]]
    prism(p, RED, pool, 0.029, 0.037, bevel=0.003)
    _house(p, -0.23, 0.04, 10, MARK, "roof_red")
    _house(p, -0.19, 0.14, -20, "enamel_cream", "roof_green")
    _house(p, -0.19, -0.06, 30, "enamel_cream", "roof_red")
    for x, y, high in ((-0.27, 0.12, 0.05), (-0.13, 0.19, 0.062), (-0.28, -0.04, 0.042), (0.28, -0.17, 0.055), (0.29, 0.17, 0.048)):
        _tree(p, x, y, high)
    return p


def _poster(p, colour, place, rect_marks, size):
    w, h = size
    inlay.slab(p, colour, inlay.rect(-w / 2, 0.0, w / 2, h), place, 0.014, marks=rect_marks, back_colour=TAN)


def _lines(x0, x1, top, count, step=0.022, colour=IRON):
    return [(colour, inlay.rect(x0, top - step * k - 0.007, x1 - (0.04 if k % 3 == 2 else 0.0), top - step * k)) for k in range(count)]


@piece("FairBoard01")
def fair_board():
    """A three-fold display board: a title band, pictures, a bar chart and lines of writing, the wings turned forward."""
    p = Prop("SL_FairBoard_01")
    w, h = 0.44, 0.6
    center = [(YELLOW, inlay.rect(-0.18, 0.49, 0.18, 0.555)), (IRON, inlay.rect(-0.14, 0.512, 0.14, 0.532)),
              (SKY, inlay.rect(-0.18, 0.24, 0.18, 0.455))]
    chart = inlay.rect(-0.17, 0.04, 0.17, 0.2)
    center.append((PAPER, chart))
    center += [(colour, inlay.rect(-0.14 + 0.075 * k, 0.055, -0.095 + 0.075 * k, 0.055 + high))
               for k, (colour, high) in enumerate(((RED, 0.05), (ORANGE, 0.08), (GREEN, 0.11), (PURPLE, 0.135)))]
    mountain = (EARTH, [(-0.11, 0.256), (0.11, 0.256), (0.025, 0.39), (-0.025, 0.39)])
    plume = (ORANGE, [(-0.022, 0.392), (0.022, 0.392), (0.05, 0.43), (-0.045, 0.425)])
    center += [mountain, plume]
    _poster(p, BLUE, inlay.plane((0, 0, 0), (1, 0, 0), (0, 0, 1)), center, (w, h))
    half = 0.2
    for s in (-1, 1):
        u = Vector((cos(radians(35)), s * -sin(radians(35)), 0))
        hinge = Vector((s * (w / 2 + 0.002), -0.002, 0))
        origin = hinge + u * s * half / 2
        wing = [(YELLOW, inlay.rect(-0.08, 0.5, 0.08, 0.545)), (PAPER, inlay.rect(-0.082, 0.29, 0.082, 0.47))]
        wing += _lines(-0.068, 0.07, 0.45, 7)
        wing += [(MARK, inlay.rect(-0.082, 0.05, 0.082, 0.26)), (SKY if s < 0 else GRASS, inlay.rect(-0.068, 0.07, 0.068, 0.24))]
        wing.append((YELLOW if s < 0 else RED, lib.circle(8, 0.042, 0.0, 0.155)))
        _poster(p, BLUE, inlay.plane(origin, u, (0, 0, 1)), wing, (half, h))
        lib.rod(p, GRAY, hinge + Vector((0, 0.007, 0.0)), hinge + Vector((0, 0.007, h)), 0.0075, n=6)
    return p


# ---- telescope, plant rack and skull ----------------------------------------------------------------------------------------------------

@piece("Telescope01")
def telescope():
    """A refractor on a tripod: braced legs, a fork head, the tube with its dew shield and lens, a finder on top and a focuser with a
    diagonal eyepiece."""
    p = Prop("SL_Telescope_01")
    head = 0.9
    feet = [(0.36 * cos(radians(a)), 0.36 * sin(radians(a))) for a in (90, 210, 330)]
    for x, y in feet:
        lib.sweep(p, WOOD, [(x, y, 0.012), (x * 0.09, y * 0.09, head)], 0.016, n=6)
        lib.pin(p, RUBBER, (x, y), 0.019, 0.0, 0.03, n=8)
        lib.rod(p, IRON, (x * 0.52, y * 0.52, 0.445), (0.0, 0.0, 0.445), 0.006, n=6)
    lib.pin(p, IRON, (0.0, 0.0), 0.02, 0.43, 0.46, n=8)
    lib.lathe(p, IRON, [(head - 0.04, 0.05), (head + 0.02, 0.055), (head + 0.035, 0.035)], n=12)
    pivot = Vector((0.0, 0.0, head + 0.1))
    for s in (-1, 1):
        lib.sweep(p, IRON, [(s * 0.03, 0.0, head + 0.025), (s * 0.068, 0.0, head + 0.05), (s * 0.068, 0.0, head + 0.11)], 0.012, n=6)
    d = Vector((0.0, -cos(radians(28)), sin(radians(28))))
    up = Vector((0.0, sin(radians(28)), cos(radians(28))))
    with p.part("Tube", pivot=pivot, kind=HINGE, axis="x", limit=-30):
        def along(colour, a, b, ra, rb, lift=0.0, n=14):
            lib.sweep(p, colour, [pivot + d * a + up * lift, pivot + d * b + up * lift], [ra, rb], n=n)
        lib.rod(p, STEEL, (-0.072, 0.0, pivot.z), (0.072, 0.0, pivot.z), 0.012, n=8)
        along(MARK, -0.28, 0.3, 0.047, 0.047)
        lib.sweep(p, IRON, [pivot + d * a for a in (-0.02, 0.02)], 0.052, n=14)
        lib.skin(p, DARK, [[pivot + d * a + (Vector((1, 0, 0)) * cos(2 * pi * k / 14) + up * sin(2 * pi * k / 14)) * r for k in range(14)]
                           for a, r in ((0.29, 0.053), (0.4, 0.057), (0.4, 0.051), (0.315, 0.047))])
        along(GLASS, 0.305, 0.318, 0.045, 0.045)
        along(DARK, -0.31, -0.275, 0.05, 0.05)
        along(STEEL, -0.36, -0.305, 0.02, 0.02, n=10)
        along(IRON, -0.385, -0.355, 0.024, 0.024, n=10)
        lib.sweep(p, IRON, [pivot + d * -0.372, pivot + d * -0.372 + up * 0.06], 0.017, n=10)
        lib.sweep(p, DARK, [pivot + d * -0.372 + up * 0.055, pivot + d * -0.372 + up * 0.085], [0.014, 0.019], n=10)
        lib.rod(p, DARK, pivot + d * -0.335 + Vector((-0.04, 0, 0)), pivot + d * -0.335 + Vector((0.04, 0, 0)), 0.006, n=8)
        for s in (-1, 1):
            at = pivot + d * -0.335 + Vector((s * 0.04, 0, 0))
            lib.sweep(p, DARK, [at, at + Vector((s * 0.014, 0, 0))], 0.016, n=10)
        along(DARK, -0.16, 0.03, 0.016, 0.016, lift=0.082, n=8)
        along(GLASS, 0.03, 0.036, 0.015, 0.015, lift=0.082, n=8)
        for a in (-0.13, -0.01):
            lib.rod(p, IRON, pivot + d * a + up * 0.044, pivot + d * a + up * 0.07, 0.006, n=6)
    return p


def _seedling(p, x, y, z, rng):
    high = rng.uniform(0.045, 0.085)
    top = Vector((x + rng.uniform(-0.008, 0.008), y, z + high))
    lib.rod(p, "corn_leaf", (x, y, z - 0.006), top, 0.0028, n=5)
    turn = rng.uniform(0, pi)
    for k, (lift, long) in enumerate(((0.0, 0.03), (0.0, 0.03), (-0.022, 0.024), (-0.022, 0.024))):
        a = turn + pi * (k % 2) + (pi / 2 if k > 1 else 0.0)
        base = top + Vector((0, 0, lift))
        tip = base + Vector((cos(a) * long, sin(a) * long, 0.012))
        side = Vector((-sin(a), cos(a), 0)) * long * 0.32
        mid = base.lerp(tip, 0.55)
        lib.skin(p, LEAF, [[base + Vector((0, 0, d)), mid + side + Vector((0, 0, d)), tip + Vector((0, 0, d)),
                            mid - side + Vector((0, 0, d))] for d in (0.0, 0.0016)])


@piece("PlantLight01")
def plant_light():
    """A seedling rack: a tray of six pots with leafy seedlings under a hood lamp held on two uprights."""
    p = Prop("SL_PlantLight_01")
    open_w, open_d = 0.25, 0.11
    block(p, IRON, (-0.29, -0.13, 0.0), (0.29, 0.13, 0.016), cut=0.01)
    lib.frame(p, "office_dark", lib.chamfered(0, 0, open_w + 0.008, open_d + 0.008, 0.01),
              lib.chamfered(0, 0, open_w, open_d, 0.006), 0.0155, 0.042)
    rng = Random(8)
    for i in range(3):
        for j in range(2):
            x, y = -0.16 + 0.16 * i, -0.052 + 0.104 * j
            lib.lathe(p, "terracotta", [(0.015, 0.027), (0.08, 0.038), (0.082, 0.042), (0.093, 0.042), (0.093, 0.034), (0.078, 0.033)],
                      centre=(x, y), n=10)
            liquid(p, "dirt", [(0.077, 0.0335), (0.086, 0.0335)], centre=(x, y), n=10)
            _seedling(p, x, y, 0.086, rng)
    for s in (-1, 1):
        school.bent_tube(p, STEEL, [(s * 0.272, 0.0, 0.015), (s * 0.272, 0.0, 0.33), (s * 0.22, 0.0, 0.33)], 0.008, bend=0.035, n=8)
    hood = [(-0.085, 0.3), (-0.035, 0.345), (0.035, 0.345), (0.085, 0.3), (0.07, 0.3), (0.028, 0.328), (-0.028, 0.328), (-0.07, 0.3)]
    lib.prism(p, BLUE, hood, -0.24, 0.24, plane="x")
    for s in (-1, 1):
        lib.prism(p, BLUE, [(-0.085, 0.3), (-0.035, 0.345), (0.035, 0.345), (0.085, 0.3)], s * 0.238, s * 0.25, plane="x")
    lib.tube(p, "glow_white", "x", [(-0.232, 0.014, 0.014, 0.0, 0.315), (0.232, 0.014, 0.014, 0.0, 0.315)], n=8)
    p.emit(LIGHT, "Lamp", pos=(0.0, 0.0, 0.295), colour="cool", range=1.5, intensity=0.8, flicker=False, when="on", shape=POINT)
    p.emit("switch", "Switch", pos=(0.272, -0.01, 0.2), controls=["Lamp"], action="toggle", by=["human", "alien"])
    return p


# The cranium and face in one surface: rows of points from the upper gum to the crown, each row's right half from the middle of the
# face round to the middle of the back (x, y, z).
SKULL_ROWS = (
    ((0, -.090, 0), (.013, -.088, 0), (.024, -.081, 0), (.031, -.068, .002), (.033, -.052, .006), (.030, -.030, .022), (.028, 0, .038),
     (.022, .030, .042), (0, .040, .040)),
    ((0, -.089, .020), (.013, -.086, .020), (.026, -.079, .020), (.037, -.066, .020), (.042, -.050, .022), (.046, -.022, .034),
     (.044, .012, .045), (.033, .052, .043), (0, .068, .040)),
    ((0, -.087, .030), (.013, -.085, .028), (.030, -.077, .030), (.048, -.068, .034), (.056, -.050, .036), (.056, -.018, .042),
     (.056, .022, .055), (.040, .070, .050), (0, .088, .050)),
    ((0, -.084, .054), (.012, -.081, .054), (.032, -.080, .050), (.052, -.076, .056), (.066, -.056, .054), (.062, -.016, .060),
     (.064, .030, .068), (.046, .079, .068), (0, .098, .068)),
    ((0, -.084, .078), (.009, -.083, .076), (.032, -.081, .076), (.056, -.074, .076), (.062, -.052, .078), (.060, -.018, .082),
     (.070, .030, .088), (.051, .083, .090), (0, .102, .090)),
    ((0, -.087, .097), (.011, -.087, .099), (.032, -.090, .104), (.054, -.080, .098), (.061, -.055, .100), (.064, -.018, .104),
     (.073, .030, .108), (.052, .082, .110), (0, .101, .110)),
    ((0, -.086, .115), (.013, -.086, .115), (.031, -.084, .118), (.050, -.074, .116), (.060, -.052, .118), (.067, -.016, .122),
     (.074, .030, .126), (.052, .077, .128), (0, .094, .128)),
    ((0, -.076, .142), (.015, -.075, .142), (.031, -.070, .142), (.046, -.060, .142), (.056, -.042, .143), (.065, -.012, .146),
     (.069, .028, .148), (.048, .068, .149), (0, .084, .149)),
    ((0, -.056, .163), (.014, -.054, .163), (.028, -.049, .163), (.040, -.040, .163), (.049, -.027, .163), (.056, -.006, .165),
     (.058, .024, .166), (.040, .054, .166), (0, .066, .166)),
    ((0, -.030, .176), (.010, -.029, .176), (.019, -.026, .176), (.027, -.020, .177), (.033, -.012, .177), (.037, 0, .178),
     (.038, .018, .178), (.026, .036, .178), (0, .043, .178)),
)
SKULL_CROWN = (0, .006, .183)


def _hollow(p, rim, lip, depth):
    """A hollow in the face: bone from the surface's rim to the lip and a short way in, then dark walls running back to a floor."""
    mid = sum(lip, Vector()) / len(lip)
    inner = [mid.lerp(q, 0.85) + Vector((0, depth * 0.45, 0)) for q in lip]
    deep = [mid.lerp(q, 0.55) + Vector((0, depth, 0)) for q in lip]
    for i in range(len(rim)):
        j = (i + 1) % len(rim)
        inlay.face(p, BONE, [rim[i], rim[j], lip[j], lip[i]])
        inlay.face(p, BONE, [lip[i], lip[j], inner[j], inner[i]])
        inlay.face(p, DARK_HOLE, [inner[i], inner[j], deep[j], deep[i]])
    inlay.face(p, DARK_HOLE, deep)


def _cranium(p, lift):
    """The braincase and face as one dome, with the two eye sockets and the nose as hollows in it."""
    up = Vector((0, 0, lift))
    rings = []
    for half in SKULL_ROWS:
        right = [Vector(q) + up for q in half]
        rings.append(right + [Vector((-q.x, q.y, q.z)) for q in right[-2:0:-1]])
    eyes, nose = ((1, 2, 3), (13, 14, 15)), (15, 0, 1)
    holes = {(3, 1), (3, 2), (4, 1), (4, 2), (3, 13), (3, 14), (4, 13), (4, 14), (2, 15), (2, 0)}
    for i in range(len(rings) - 1):
        for k in range(16):
            if (i, k) not in holes:
                inlay.face(p, BONE, [rings[i][k], rings[i][(k + 1) % 16], rings[i + 1][(k + 1) % 16], rings[i + 1][k]])
    crown, under = Vector(SKULL_CROWN) + up, sum(rings[0], Vector()) / 16
    for k in range(16):
        inlay.face(p, BONE, [rings[-1][k], rings[-1][(k + 1) % 16], crown])
        inlay.face(p, BONE, [under, rings[0][(k + 1) % 16], rings[0][k]])
    for cols in eyes:
        rim = ([rings[3][k] for k in cols] + [rings[4][cols[2]]] + [rings[5][k] for k in cols[::-1]] + [rings[4][cols[0]]])
        mid = sum(rim, Vector()) / 8
        _hollow(p, rim, [mid.lerp(q, 0.76 if i in (0, 2, 4, 6) else 0.9) for i, q in enumerate(rim)], 0.03)
    rim = [rings[2][k] for k in nose] + [rings[3][k] for k in nose[::-1]]
    lip = [Vector((x, y, z)) + up for x, y, z in ((-.010, -.0852, .032), (0, -.0868, .035), (.010, -.0852, .032), (.0045, -.0835, .050),
                                                  (0, -.084, .056), (-.0045, -.0835, .050))]
    _hollow(p, rim, lip, 0.018)


def _mandible(p, lift):
    """The lower jaw: a U of bone with the chin forward, and on each side the upright that meets the skull below the ear hole."""
    right = [(.047, .002, -.038, -.014), (.041, -.034, -.044, -.022), (.031, -.067, -.048, -.022), (.017, -.089, -.052, -.022)]
    path = right + [(0, -.0932, -.054, -.022)] + [(-x, y, low, high) for x, y, low, high in right[::-1]]
    rings = []
    for x, y, low, high in path:
        out = Vector((x, y + .040, 0)).normalized() * .0055
        rings.append([(x + out.x, y + out.y, lift + low), (x + out.x, y + out.y, lift + high), (x - out.x, y - out.y, lift + high),
                      (x - out.x, y - out.y, lift + low)])
    lib.skin(p, BONE, rings)
    for s in (-1, 1):
        steps = ((-.038, -.018, .010, .047), (-.012, -.012, .014, .048), (.020, -.004, .017, .050), (.043, .005, .019, .050))
        lib.skin(p, BONE, [[(s * (x - .0048), y0, lift + z), (s * (x + .0048), y0, lift + z), (s * (x + .0048), y1, lift + z),
                            (s * (x - .0048), y1, lift + z)] for z, y0, y1, x in steps])
        lib.prism(p, BONE, [(-.012, lift - .020), (-.030, lift - .020), (-.024, lift + .022)], *sorted((s * .042, s * .049)), plane="x")


def _teeth(p, lift):
    arc = ((.0056, -.0880), (.0145, -.0860), (.0219, -.0810), (.0277, -.0732), (.0312, -.0637), (.0322, -.0545))
    for s in (-1, 1):
        for i, (x, y) in enumerate(arc):
            before, after = arc[max(i - 1, 0)], arc[min(i + 1, 5)]
            run = Vector((after[0] - before[0], after[1] - before[1], 0)).normalized() * .0041
            back = Vector((-run.y, run.x, 0)).normalized() * .006
            a, b = Vector((x, y, 0)) - run, Vector((x, y, 0)) + run
            outline = lib.counter_clockwise([(s * q.x, q.y) for q in (a, b, b + back - run * 0.45, a + back + run * 0.45)])
            for low, high in ((-.0105, .0015), (-.0232, -.0111)):
                prism(p, TOOTH, outline, lift + low, lift + high)
    # a strip of bone set back behind both rows, so nothing shows through between two teeth
    path = [(-x, y) for x, y in arc[::-1]] + [(0.0, arc[0][1] - .0002)] + list(arc)
    rings = []
    for x, y in path:
        inward = Vector((-x, -.050 - y, 0)).normalized()
        front, back = Vector((x, y, 0)) + inward * .0028, Vector((x, y, 0)) + inward * .0048
        rings.append([(front.x, front.y, lift - .0250), (back.x, back.y, lift - .0250), (back.x, back.y, lift + .0008),
                      (front.x, front.y, lift + .0008)])
    lib.skin(p, BONE, rings)


@piece("Skull01")
def skull():
    """The classroom skull: a domed cranium with hollow sockets, cheek arches, ear holes, teeth and jaw, on a peg over a wooden base."""
    p = Prop("SL_Skull_01")
    lift = 0.106
    _cranium(p, lift)
    _mandible(p, lift)
    _teeth(p, lift)
    for s in (-1, 1):
        arch = [(s * .060, -.060, lift + .053), (s * .072, -.036, lift + .057), (s * .072, -.004, lift + .061),
                (s * .059, .016, lift + .066)]
        lib.sweep(p, BONE, arch, .0052, n=6)
        lib.sweep(p, BONE, [(s * .048, .036, lift + .050), (s * .047, .033, lift + .033)], [.011, .0048], n=6)
        lib.rod(p, DARK_HOLE, (s * .054, .030, lift + .060), (s * .0645, .030, lift + .060), .0062, n=8)
    lib.lathe(p, WOOD_DARK, [(0.0, 0.085), (0.014, 0.085), (0.024, 0.072), (0.032, 0.066), (0.036, 0.058)], centre=(0.0, 0.012), n=18)
    lib.pin(p, BRASS, (0.0, 0.012), 0.0085, 0.032, lift + 0.046, n=10)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
