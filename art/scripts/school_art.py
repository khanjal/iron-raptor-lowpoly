"""The art room: easels, a tilting art table, paints and brushes, a pottery wheel and kiln, a drying rack, a bust, a paper
cutter and rack, children's pots and pictures, a wooden mannequin and a small loom.

Run:  blender --python art/scripts/school_art.py
Sizes are in docs/assets/briefs/school.md. Front is -Y, floor at z = 0; the pictures on their cord are a wall piece (back at
y = 0, origin in the middle of the mount). Pictures and stains are cut into faces, never stood on them.
Each piece is built from what carries it outward: an easel's ledge carries the canvas and its mast the clamp, a table's frame
carries the hinged top, the wheel head carries the pot, a cord carries its pegs and the pegs their paper.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as deco
import school_lib as lib
from mathutils import Vector

kit, cloth, fl = lib.kit, lib.cloth, lib.lib
block, prism, lathe, sweep = lib.block, fl.prism, fl.lathe, fl.sweep
PIECES, piece = lib.registry()

WOOD, OAK, BEECH, STEEL, DARK, BLACK = "wood_light", "wood_dark", "tan", "metal_galv", "metal_dark", "black"
PAPER, RED, BLUE, GREEN, YELLOW, ORANGE = "paper", "label_red", "label_blue", "apple_green", "paint_yellow", "food_orange"
SKY, VIOLET, PINK, BROWN, WHITE, CLAY = "water_blue", "alien_violet", "pink", "brown_coat", "paint_white", "terracotta"
HINGE = "hinge"
DEEP_GREEN, BRICK, STONE = "tractor_green", "horn_cream", "stucco"


class Lean:
    """A plane leaning back `tilt` degrees from upright, standing on the line y = `y0`: x across, s up the slope, f out to the front."""

    def __init__(self, tilt, y0):
        self.a, self.y0 = tilt * pi / 180, y0
        self.out = Vector((0, -cos(self.a), sin(self.a)))

    def at(self, x, s, f=0.0):
        return Vector((x, self.y0 + s * sin(self.a), s * cos(self.a))) + self.out * f

    def slab(self, p, colour, x0, x1, s0, s1, f0, f1):
        """A board lying in the plane, from f0 (behind) to f1 (in front)."""
        outline = [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]
        kit.painted(p, colour, outline, [], lambda u, v: self.at(u, v, f1), self.out, depth=tuple(self.out * (f0 - f1)))

    def picture(self, p, colour, size, marks, f0, f1):
        """A canvas or sheet with `marks` drawn on its front; size is (x0, x1, s0, s1)."""
        x0, x1, s0, s1 = size
        outline = [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]
        kit.painted(p, colour, outline, marks, lambda u, v: self.at(u, v, f1), self.out, depth=tuple(self.out * (f0 - f1)))


def _box(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _scene(cu, cv, s):
    """A landscape in flat shapes, about 0.5 x 0.65 m at s = 1."""
    def at(u, v):
        return (cu + u * s, cv + v * s)

    return [(SKY, _box(cu - 0.26 * s, cu + 0.26 * s, cv - 0.05 * s, cv + 0.33 * s)),
            (YELLOW, lib.dot(*at(0.13, 0.22), 0.065 * s, n=10)),
            (WHITE, kit.oval(*at(-0.1, 0.2), 0.09 * s, 0.035 * s, n=9)),
            (DEEP_GREEN, [at(-0.26, -0.05), at(-0.26, 0.06), at(-0.11, 0.13), at(0.06, -0.01), at(0.16, -0.05)]),
            (GREEN, [at(-0.04, -0.05), at(0.14, 0.09), at(0.26, 0.03), at(0.26, -0.05)]),
            (ORANGE, _box(cu - 0.26 * s, cu + 0.26 * s, cv - 0.33 * s, cv - 0.051 * s)),
            (SKY, [at(-0.04, -0.051), at(0.03, -0.051), at(0.17, -0.33), at(-0.05, -0.33)])]


def _house(cu, cv, s):
    """A child's house, sun and flower."""
    def at(u, v):
        return (cu + u * s, cv + v * s)

    return [(RED, _box(cu - 0.13 * s, cu + 0.05 * s, cv - 0.13 * s, cv + 0.02 * s)),
            (BROWN, [at(-0.16, 0.021), at(0.08, 0.021), at(-0.04, 0.13)]),
            (SKY, _box(cu - 0.1 * s, cu - 0.05 * s, cv - 0.055 * s, cv - 0.005 * s)),
            (OAK, _box(cu - 0.02 * s, cu + 0.025 * s, cv - 0.129 * s, cv - 0.04 * s)),
            (YELLOW, lib.dot(*at(0.13, 0.12), 0.045 * s, n=9)),
            (GREEN, lib.line(at(0.13, -0.13), at(0.13, -0.035), 0.014 * s)),
            (VIOLET, lib.dot(*at(0.13, -0.02), 0.032 * s, n=7)),
            (GREEN, _box(cu - 0.18 * s, cu + 0.18 * s, cv - 0.165 * s, cv - 0.131 * s))]


def _person(cu, cv, s):
    """A stick person with a big smile beside a balloon."""
    def at(u, v):
        return (cu + u * s, cv + v * s)

    marks = [(PINK, lib.dot(*at(-0.05, 0.07), 0.055 * s, n=10)), (BLUE, [at(-0.1, -0.08), at(0.0, -0.08), at(-0.05, 0.012)])]
    for a, b in (((-0.075, -0.08), (-0.09, -0.15)), ((-0.025, -0.08), (-0.01, -0.15)), ((-0.07, -0.02), (-0.13, 0.015)),
                 ((-0.03, -0.02), (0.035, 0.02))):
        marks.append((BLACK, lib.line(at(*a), at(*b), 0.012 * s)))
    marks += [(BLACK, lib.line(at(0.04, 0.02), at(0.09, 0.08), 0.007 * s)),
              (RED, kit.oval(*at(0.095, 0.12), 0.045 * s, 0.055 * s, n=9)),
              (RED, lib.line(at(-0.075, 0.05), at(-0.025, 0.05), 0.012 * s))]
    return marks


# ---- easels -----------------------------------------------------------------------------------------------------------------------

def _easel_frame(p, lean):
    for side in (-1, 1):
        sweep(p, WOOD, [lean.at(side * 0.36, 0.022), lean.at(side * 0.05, 1.7)], 0.027, n=4)
        fl.block(p, DARK, (side * 0.36 - 0.035, lean.y0 - 0.035, 0.0), (side * 0.36 + 0.035, lean.y0 + 0.045, 0.028), cut=0.008)
        for s in (0.3, 0.45, 0.6, 0.9):
            x = side * (0.36 - 0.31 * (s - 0.022) / 1.678)
            sweep(p, OAK, [lean.at(x, s, -0.01), lean.at(x, s, 0.052)], 0.011, n=6)
    lean.slab(p, WOOD, -0.33, 0.33, 0.39, 0.45, -0.012, 0.028)
    lean.slab(p, WOOD, -0.034, 0.034, 0.4, 1.86, -0.006, 0.034)
    lean.slab(p, WOOD, -0.085, 0.085, 1.63, 1.73, -0.04, 0.02)


def _easel_ledge(p, lean):
    """The ledge the canvas stands on, with its lip, and the clamp that holds the canvas at the top."""
    lean.slab(p, OAK, -0.37, 0.37, 0.69, 0.73, -0.02, 0.11)
    lean.slab(p, OAK, -0.365, 0.365, 0.72, 0.755, 0.094, 0.115)
    lean.slab(p, OAK, -0.075, 0.075, 1.505, 1.56, 0.02, 0.095)
    sweep(p, BLACK, [lean.at(0, 1.533, 0.085), lean.at(0, 1.533, 0.125)], 0.022, n=8)


@piece("Easel01")
def studio_easel():
    """A studio easel: two front legs with adjusting pegs, a ledge, a mast with a top clamp and a hinged back leg."""
    p = lib.Prop("SL_Easel_01")
    lean = Lean(9, -0.22)
    _easel_frame(p, lean)
    _easel_ledge(p, lean)
    lean.picture(p, PAPER, (-0.3, 0.3, 0.729, 1.51), _scene(0.0, 1.12, 1.05), 0.033, 0.072)
    pivot = lean.at(0, 1.66, -0.065)
    kit.disc(p, DARK, pivot, 0.018, 0.14, n=8, axis="x")
    block(p, DARK, (-0.05, pivot.y - 0.035, pivot.z - 0.02), (-0.035, pivot.y, pivot.z + 0.02))
    block(p, DARK, (0.035, pivot.y - 0.035, pivot.z - 0.02), (0.05, pivot.y, pivot.z + 0.02))
    with p.part("Leg", pivot=pivot, kind=HINGE, axis="x", limit=-24):
        cloth.tube(p, WOOD, [pivot, Vector((0, 0.55, 0.012))], 0.022, n=6)
        kit.disc(p, DARK, pivot, 0.028, 0.068, n=8, axis="x")
    return p


KID_TILT, KID_APEX = 15 * pi / 180, 1.12


class Side:
    """One face of the child's A-frame easel: `sign` -1 is the front; v runs down from the hinge, f out of the face."""

    def __init__(self, sign):
        self.sign = sign
        self.out = Vector((0, sign * cos(KID_TILT), sin(KID_TILT)))

    def at(self, x, v, f=0.0):
        return Vector((-self.sign * x, self.sign * (0.03 - v * sin(KID_TILT)), KID_APEX + v * cos(KID_TILT))) + self.out * f


def _kid_legs(p, side):
    for x in (-0.34, 0.34):
        cloth.tube(p, BEECH, [side.at(x, 0.02), side.at(x, -(KID_APEX - 0.004) / cos(KID_TILT))], 0.022, n=6)


def _paint_pot(p, x, y, z, colour):
    """A pot hung by its rim in a hole of the tray."""
    lathe(p, colour, [(z - 0.075, 0.028), (z - 0.001, 0.037), (z - 0.001, 0.047), (z + 0.016, 0.047), (z + 0.016, 0.033),
                      (z - 0.016, 0.029)], centre=(x, y), n=10)


def _kid_tray(p, side, colours):
    low = side.at(0, -0.72, 0.0)
    y0 = low.y
    y1 = low.y + side.sign * 0.135
    pot_y = low.y + side.sign * 0.078
    holes = [(None, lib.dot(x, pot_y, 0.039, n=10)) for x in (-0.18, 0.0, 0.18)]
    outline = _box(-0.33, 0.33, min(y0, y1), max(y0, y1))
    kit.painted(p, BEECH, outline, holes, lambda u, v: (u, v, low.z), (0, 0, 1), depth=(0, 0, -0.022))
    for x, colour in zip((-0.18, 0.0, 0.18), colours):
        _paint_pot(p, x, pot_y, low.z, colour)


def _kid_face(p, side, marks, colours):
    _kid_legs(p, side)
    board = _box(-0.33, 0.33, -0.66, -0.06)
    sheet = [(PAPER, _box(-0.28, 0.28, -0.6, -0.11)), *marks, (DARK, _box(-0.07, 0.07, -0.135, -0.095))]
    kit.painted(p, RED, board, sheet, lambda u, v: side.at(u, v, 0.028), side.out, depth=tuple(-side.out * 0.02))
    _kid_tray(p, side, colours)


@piece("Easel02")
def child_easel():
    """A two-sided easel for small children: a painting on each face and a tray of three paint pots in holes under each."""
    p = lib.Prop("SL_Easel_02")
    _kid_face(p, Side(-1), _house(0.0, -0.36, 1.25), (RED, YELLOW, BLUE))
    kit.disc(p, DARK, (0, 0, KID_APEX), 0.022, 0.74, n=8, axis="x")
    with p.part("Leg", pivot=(0, 0, KID_APEX), kind=HINGE, axis="x", limit=-12):
        _kid_face(p, Side(1), _person(0.0, -0.36, 1.45), (GREEN, VIOLET, ORANGE))
    return p


# ---- art table --------------------------------------------------------------------------------------------------------------------

def _table_frame(p):
    for x in (-0.54, 0.54):
        for y in (-0.29, 0.29):
            block(p, OAK, (x - 0.032, y - 0.032, 0.0), (x + 0.032, y + 0.032, 0.712), cut=0.009)
        block(p, OAK, (x - 0.018, -0.28, 0.63), (x + 0.018, 0.28, 0.7))
        block(p, OAK, (x - 0.018, -0.28, 0.16), (x + 0.018, 0.28, 0.2))
    for y in (-0.29, 0.29):
        block(p, OAK, (-0.53, y - 0.016, 0.64), (0.53, y + 0.016, 0.699))
    block(p, WOOD, (-0.53, -0.16, 0.19), (0.53, 0.16, 0.215), cut=0.006)


def _stains():
    spots = ((-0.38, 0.12, 0.07, 0.045, RED), (-0.3, 0.07, 0.025, 0.025, RED), (0.05, -0.13, 0.09, 0.05, BLUE),
             (0.36, 0.17, 0.055, 0.07, YELLOW), (0.29, 0.1, 0.022, 0.022, YELLOW), (-0.12, 0.21, 0.04, 0.028, GREEN),
             (0.44, -0.16, 0.045, 0.03, VIOLET), (-0.45, -0.2, 0.03, 0.035, ORANGE), (0.16, 0.06, 0.018, 0.018, BLUE))
    marks = []
    for x, y, rx, ry, colour in spots:
        wobble = [(x + rx * cos(2 * pi * k / 9) * (1 + 0.3 * sin(3 * k)), y + ry * sin(2 * pi * k / 9) * (1 + 0.25 * cos(2 * k)))
                  for k in range(9)]
        marks.append((colour, wobble))
    return marks


@piece("ArtTable01")
def art_table():
    """A stained art table whose top tilts up at the back on a hinge along the front edge."""
    p = lib.Prop("SL_ArtTable_01")
    _table_frame(p)
    for x in (-0.5, 0.5):
        block(p, DARK, (x - 0.045, -0.36, 0.69), (x + 0.045, -0.3, 0.713))
    pivot = (0.0, -0.355, 0.72)
    with p.part("Top", pivot=pivot, kind=HINGE, axis="x", limit=38):
        kit.painted(p, WOOD, _box(-0.6, 0.6, -0.355, 0.355), _stains(), lambda u, v: (u, v, 0.755), (0, 0, 1),
                    depth=(0, 0, -0.036))
        block(p, OAK, (-0.6, -0.352, 0.753), (0.6, -0.325, 0.772), cut=0.006)
        for x in (-0.5, 0.5):
            kit.disc(p, DARK, (x, -0.349, 0.714), 0.012, 0.075, n=8, axis="x")
    return p


# ---- paints and brushes -----------------------------------------------------------------------------------------------------------

PANS = ((RED, ORANGE, YELLOW, GREEN, DEEP_GREEN, SKY), (BLUE, VIOLET, PINK, BROWN, BLACK, WHITE))


def _brush(p, a, b, handle, radius=0.0055, hair=BROWN):
    """A paint brush from the end of its handle `a` to the tip of its hair `b`."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    ferrule, tuft = b - way * 0.045, b - way * 0.027
    sweep(p, handle, [a, ferrule], [radius * 0.6, radius], n=6)
    sweep(p, STEEL, [ferrule - way * 0.003, tuft], radius * 1.12, n=6)
    sweep(p, hair, [tuft - way * 0.002, b - way * 0.012, b], [radius * 1.05, radius * 1.3, radius * 0.25], n=6)


@piece("PaintBox01")
def paint_box():
    """A watercolor tin with two rows of pans, a brush in its groove and a lid with mixing wells that rests open."""
    p = lib.Prop("SL_PaintBox_01")
    outline = kit.rrect(-0.15, 0.15, -0.1, 0.1, 0.018, seg=1)
    fl.prism(p, BLACK, outline, 0.0, 0.008, bevel=0.003)
    fl.frame(p, BLACK, outline, kit.rrect(-0.14, 0.14, -0.09, 0.09, 0.01, seg=1), 0.006, 0.028)
    for row, y in enumerate((0.052, 0.002)):
        for i, colour in enumerate(PANS[row]):
            x = -0.115 + i * 0.046
            block(p, WHITE, (x - 0.02, y - 0.022, 0.006), (x + 0.02, y + 0.022, 0.018))
            block(p, colour, (x - 0.015, y - 0.017, 0.016), (x + 0.015, y + 0.017, 0.022))
    _brush(p, (-0.125, -0.057, 0.014), (0.125, -0.057, 0.014), RED, radius=0.0065)
    for x in (-0.07, 0.07):
        block(p, WHITE, (x - 0.007, -0.069, 0.006), (x + 0.007, -0.045, 0.0105))
    pivot = (0.0, 0.103, 0.029)
    with p.part("Lid", pivot=pivot, kind=HINGE, axis="x", limit=-112, rest=-100):
        wells = [(STEEL, kit.rrect(x - 0.036, x + 0.036, -0.06, 0.055, 0.015, seg=1)) for x in (-0.09, 0.0, 0.09)]
        kit.painted(p, WHITE, outline, wells, lambda u, v: (u, v, 0.028), (0, 0, -1), depth=(0, 0, 0.004))
        fl.prism(p, WHITE, kit.rrect(-0.14, 0.14, -0.09, 0.09, 0.01, seg=1), 0.0305, 0.0318)   # the floor of the wells
        fl.prism(p, BLUE, outline, 0.0315, 0.043, bevel=0.004)
        kit.disc(p, STEEL, pivot, 0.0055, 0.22, n=8, axis="x")
    return p


def _bottle(p, x, y, colour):
    lathe(p, colour, [(0.0, 0.032), (0.01, 0.038), (0.135, 0.038), (0.165, 0.016), (0.178, 0.016)], centre=(x, y), n=8)
    lathe(p, WHITE, [(0.04, 0.0388), (0.105, 0.0388)], centre=(x, y), n=8)
    lathe(p, DARK, [(0.175, 0.021), (0.214, 0.011)], centre=(x, y), n=8)


@piece("PaintBottles01")
def paint_bottles():
    p = lib.Prop("SL_PaintBottles_01")
    for i, colour in enumerate((RED, YELLOW, BLUE, DEEP_GREEN, VIOLET)):
        _bottle(p, -0.172 + i * 0.086, 0.012 * (i % 2), colour)
    return p


@piece("Palette01")
def palette():
    """A wooden palette with a thumb hole through it, blobs of paint round its rim and a brush lying across."""
    p = lib.Prop("SL_Palette_01")
    outline = [(-0.19, 0.0), (-0.175, 0.07), (-0.11, 0.12), (-0.02, 0.137), (0.08, 0.125), (0.16, 0.085), (0.19, 0.02),
               (0.17, -0.055), (0.11, -0.095), (0.055, -0.078), (0.02, -0.085), (-0.01, -0.12), (-0.08, -0.13), (-0.155, -0.08)]
    hole = (None, kit.oval(0.09, -0.028, 0.03, 0.022, n=10))
    kit.painted(p, WOOD, outline, [hole], lambda u, v: (u, v, 0.012), (0, 0, 1), depth=(0, 0, -0.012))
    spots = ((-0.145, 0.015, RED), (-0.12, 0.068, ORANGE), (-0.065, 0.098, YELLOW), (0.005, 0.104, GREEN),
             (0.07, 0.088, BLUE), (0.128, 0.052, VIOLET), (-0.12, -0.055, WHITE))
    for x, y, colour in spots:
        deco.blob(p, colour, (x, y, 0.011), (0.025, 0.021, 0.011), n=8, rings=2)
    _brush(p, (-0.14, -0.1, 0.0205), (0.13, 0.085, 0.0205), BLUE, radius=0.0075, hair=RED)
    return p


@piece("BrushJar01")
def brush_jar():
    """A clear jar of water with brushes standing in it, hair up, leaning on its rim."""
    p = lib.Prop("SL_BrushJar_01")
    lathe(p, "clear_glass", [(0.0, 0.052), (0.008, 0.06), (0.135, 0.06), (0.142, 0.064), (0.15, 0.064), (0.15, 0.056),
                             (0.012, 0.055)], n=12)
    lathe(p, "clear_water", [(0.01, 0.054), (0.065, 0.054)], n=12)
    brushes = ((0.2, RED, BROWN, 0.29), (1.45, BLUE, BLACK, 0.31), (2.5, YELLOW, BROWN, 0.265), (3.7, GREEN, "straw", 0.3),
               (5.0, ORANGE, BLACK, 0.275))
    for i, (turn, handle, hair, length) in enumerate(brushes):
        out = Vector((cos(turn), sin(turn), 0))
        foot = -out * 0.032 + Vector((-out.y * 0.011, out.x * 0.011, 0.018 + 0.0017 * i))
        rim = out * 0.051 + Vector((0, 0, 0.148))
        _brush(p, foot, foot + (rim - foot).normalized() * length, handle, hair=hair)
    return p


# ---- pottery wheel and kiln -------------------------------------------------------------------------------------------------------

def _wheel_base(p):
    lathe(p, BLUE, [(0.22, 0.15), (0.24, 0.18), (0.4, 0.19), (0.42, 0.16)], n=10)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        out = Vector((cos(a), sin(a), 0))
        cloth.tube(p, DARK, [out * 0.12 + Vector((0, 0, 0.3)), out * 0.3 + Vector((0, 0, 0.0))], 0.026, n=8)
    lathe(p, STEEL, [(0.405, 0.2), (0.415, 0.29), (0.53, 0.335), (0.545, 0.335), (0.545, 0.315), (0.53, 0.31), (0.44, 0.27),
                     (0.44, 0.025)], n=14)
    block(p, DARK, (0.3, -0.25, 0.0), (0.45, -0.05, 0.03), cut=0.012)
    prism(p, STEEL, [(-0.24, 0.028), (-0.07, 0.028), (-0.07, 0.075), (-0.24, 0.045)], 0.32, 0.43, bevel=0.006, plane="x")
    lib.bent_tube(p, BLACK, [(0.38, -0.07, 0.015), (0.34, 0.08, 0.012), (0.2, 0.09, 0.012), (0.12, 0.06, 0.28)], 0.01,
                  bend=0.07)


def _wheel_pot(p):
    profile = ((0.488, 0.075, 0.0), (0.51, 0.095, 0.002), (0.57, 0.112, 0.006), (0.63, 0.09, 0.004), (0.68, 0.058, 0.0),
               (0.72, 0.072, -0.003), (0.72, 0.058, -0.003), (0.68, 0.044, 0.0), (0.62, 0.075, 0.003), (0.53, 0.085, 0.002))
    fl.skin(p, CLAY, [[(cu + u, v, z) for u, v in fl.oval(14, r, r)] for z, r, cu in profile])
    for z, r, cu in ((0.55, 0.108, 0.0046), (0.602, 0.102, 0.0052)):
        lathe(p, BROWN, [(z - 0.004, r - 0.003), (z, r + 0.004), (z + 0.004, r - 0.003)], centre=(cu, 0), n=14)


@piece("PotteryWheel01")
def pottery_wheel():
    """An electric wheel in its splash pan, the head and the pot on it turning together, with a foot pedal and cord."""
    p = lib.Prop("SL_PotteryWheel_01")
    _wheel_base(p)
    with p.part("Wheel", pivot=(0, 0, 0.47), kind="spin", axis="z", limit=360):
        lathe(p, DARK, [(0.435, 0.035), (0.47, 0.035)], n=10)
        lathe(p, STEEL, [(0.462, 0.2), (0.468, 0.21), (0.492, 0.21)], n=16)
        _wheel_pot(p)
    return p


def _octagon(radius, z, centre_y=0.0):
    return [Vector((u, v + centre_y, z)) for u, v in fl.oval(8, radius, radius, phase=pi / 8)]


def _kiln_body(p):
    """The steel jacket and the thick brick wall round the open chamber, the courses of brick in two colors."""
    outer = [(0.24, 0.43), (0.26, 0.45), (0.34, 0.45), (0.37, 0.45), (0.55, 0.45), (0.58, 0.45), (0.8, 0.45), (0.82, 0.438)]
    inner = [(0.82, 0.41), (0.82, 0.3), (0.72, 0.3), (0.6, 0.3), (0.48, 0.3), (0.37, 0.3)]
    colours = [STEEL, STEEL, DARK, STEEL, DARK, STEEL, STEEL, STEEL, BRICK, BRICK, BEECH, BRICK, BEECH,
               BRICK, STEEL]
    rings = [_octagon(r, z) for z, r in outer + inner]
    kit.skin(p, rings, colours[:len(rings) - 1] + [STEEL, BRICK])
    for x in (-0.28, 0.28):
        for y in (-0.28, 0.28):
            block(p, DARK, (x - 0.025, y - 0.025, 0.0), (x + 0.025, y + 0.025, 0.25))
        block(p, DARK, (x - 0.018, -0.28, 0.08), (x + 0.018, 0.28, 0.115))


def _kiln_inside(p):
    for x, y in ((-0.17, -0.1), (0.17, -0.1), (0.0, 0.18)):
        lathe(p, BRICK, [(0.365, 0.028), (0.54, 0.028)], centre=(x, y), n=6)
    fl.skin(p, STONE, [_octagon(0.255, z) for z in (0.535, 0.56)])
    for x, y, colour in ((-0.09, -0.04, CLAY), (0.1, 0.04, "tile_blue")):
        lathe(p, colour, [(0.558, 0.045), (0.6, 0.07), (0.66, 0.05), (0.685, 0.058), (0.685, 0.044), (0.62, 0.055),
                          (0.575, 0.03)], centre=(x, y), n=10)


@piece("Kiln01")
def kiln():
    """A top-loading kiln: brick-lined chamber with a shelf of pots, a thick hinged lid and a control box."""
    p = lib.Prop("SL_Kiln_01")
    _kiln_body(p)
    _kiln_inside(p)
    block(p, DARK, (0.39, -0.12, 0.42), (0.49, 0.12, 0.72), cut=0.015)
    for z, colour in ((0.66, RED), (0.58, WHITE), (0.49, BLACK)):
        kit.disc(p, colour, (0.49, 0.0, z), 0.024, 0.022, n=10, axis="x")
    for z in (0.48, 0.67):
        kit.disc(p, BLACK, (0.0, -0.416, z), 0.028, 0.012, n=8)
    apothem = 0.45 * cos(pi / 8)
    pivot = (0.0, apothem + 0.012, 0.842)
    for x in (-0.11, 0.11):
        block(p, DARK, (x - 0.025, apothem - 0.03, 0.76), (x + 0.025, apothem + 0.02, 0.835))
    with p.part("Lid", pivot=pivot, kind=HINGE, axis="x", limit=-100):
        rings = [_octagon(r, z) for z, r in ((0.821, 0.4), (0.83, 0.438), (0.85, 0.45), (0.9, 0.45), (0.92, 0.42))]
        kit.skin(p, rings, [BRICK, STEEL, DARK, STEEL, BRICK, STEEL])
        kit.disc(p, DARK, pivot, 0.018, 0.32, n=8, axis="x")
        lib.bent_tube(p, BLACK, [(-0.09, -apothem + 0.03, 0.9), (-0.09, -apothem - 0.055, 0.905),
                                 (0.09, -apothem - 0.055, 0.905), (0.09, -apothem + 0.03, 0.9)], 0.017, bend=0.035)
    return p


# ---- drying rack and paper --------------------------------------------------------------------------------------------------------

def _abstract(cu, cv, seed):
    """A painting that lies flat: a few blobs and a band."""
    palette_ = (RED, BLUE, YELLOW, GREEN, VIOLET, ORANGE)
    a, b, c = (palette_[(seed + k) % 6] for k in (0, 2, 3))
    return [(a, kit.oval(cu - 0.09, cv + 0.02, 0.09, 0.08, n=9)), (b, [(cu + 0.0, cv - 0.11), (cu + 0.2, cv - 0.09),
            (cu + 0.1, cv + 0.11)]), (c, lib.line((cu - 0.21, cv - 0.12), (cu + 0.2, cv + 0.12), 0.03))]


def _rack_shelf(p, z):
    for y in (-0.21, 0.21):
        sweep(p, STEEL, [(-0.34, y, z), (0.34, y, z)], 0.0065, n=4)
    for x in (-0.24, -0.08, 0.08, 0.24):
        sweep(p, STEEL, [(x, -0.21, z), (x, 0.21, z)], 0.0045, n=4)


@piece("DryingRack01")
def drying_rack():
    """A floor rack of wire shelves with paintings drying on some of them."""
    p = lib.Prop("SL_DryingRack_01")
    for x in (-0.34, 0.34):
        for y in (-0.21, 0.21):
            block(p, DARK, (x - 0.014, y - 0.014, 0.056), (x + 0.014, y + 0.014, 1.14))
            lib.caster(p, x, y, 0.062, radius=0.026)
        block(p, DARK, (x - 0.012, -0.2, 1.115), (x + 0.012, 0.2, 1.14))
    for k in range(9):
        _rack_shelf(p, 0.14 + k * 0.117)
    for k, dx, dy in ((1, -0.03, 0.02), (3, 0.04, -0.01), (6, -0.02, -0.02), (8, 0.02, 0.01)):
        z = 0.14 + k * 0.117 + 0.0045
        kit.painted(p, PAPER, _box(dx - 0.27, dx + 0.27, dy - 0.18, dy + 0.18), _abstract(dx, dy, k),
                    lambda u, v, z=z: (u, v, z + 0.005), (0, 0, 1), depth=(0, 0, -0.005))
    return p


@piece("PaperCutter01")
def paper_cutter():
    """A guillotine: a ruled board, a fixed steel edge and a long blade arm pivoting at the far corner."""
    p = lib.Prop("SL_PaperCutter_01")
    lines = [(DARK, _box(-0.19 + k * 0.07 - 0.0018, -0.19 + k * 0.07 + 0.0018, -0.2, 0.17)) for k in range(6)]
    lines += [(DARK, _box(-0.2, 0.19, -0.16 + k * 0.07 - 0.0018, -0.16 + k * 0.07 + 0.0018)) for k in range(5)]
    for x in (-0.19, 0.19):
        for y in (-0.19, 0.19):
            block(p, BLACK, (x - 0.022, y - 0.022, 0.0), (x + 0.022, y + 0.022, 0.012))
    kit.painted(p, WOOD, _box(-0.23, 0.22, -0.23, 0.23), lines, lambda u, v: (u, v, 0.04), (0, 0, 1), depth=(0, 0, -0.03))
    block(p, OAK, (-0.23, 0.18, 0.038), (0.19, 0.215, 0.054), cut=0.005)
    block(p, STEEL, (0.196, -0.227, 0.038), (0.2225, 0.227, 0.047))
    pivot = (0.225, 0.205, 0.056)
    block(p, DARK, (0.19, 0.185, 0.03), (0.219, 0.228, 0.062), cut=0.006)
    with p.part("Blade", pivot=pivot, kind=HINGE, axis="x", limit=-65):
        prism(p, DARK, [(-0.235, 0.036), (-0.12, 0.028), (0.03, 0.03), (0.225, 0.045), (0.225, 0.068), (-0.235, 0.068)],
              0.218, 0.228, plane="x")
        sweep(p, DARK, [(0.223, -0.22, 0.058), (0.223, -0.3, 0.072)], 0.012, n=6)
        sweep(p, RED, [(0.223, -0.27, 0.067), (0.223, -0.36, 0.083)], 0.022, n=8)
        kit.disc(p, STEEL, pivot, 0.016, 0.022, n=8, axis="x")
    return p


def _roll(p, colour, y, z):
    """A roll of colored paper on a dowel, its cardboard core showing at both ends."""
    stations = ((-0.45, 0.024), (-0.45, 0.075), (0.45, 0.075), (0.45, 0.033), (0.466, 0.033), (0.466, 0.022), (-0.466, 0.022),
                (-0.466, 0.033), (-0.45, 0.033))
    rings = [kit.ring("x", x, kit.oval(y, z, r, r, n=12)) for x, r in stations[:-1]]
    kit.skin(p, rings, [colour, colour, colour, BEECH, BEECH, BEECH, BEECH, BEECH], loop=True)
    sweep(p, DARK, [(-0.51, y, z), (0.51, y, z)], 0.023, n=8)


@piece("PaperRack01")
def paper_rack():
    """A floor rack that holds five wide rolls of colored paper one above another."""
    p = lib.Prop("SL_PaperRack_01")
    for x in (-0.51, 0.51):
        block(p, OAK, (x - 0.025, -0.24, 0.0), (x + 0.025, 0.24, 0.06), cut=0.012)
        block(p, OAK, (x - 0.02, -0.04, 0.05), (x + 0.02, 0.04, 1.07), cut=0.01)
        for y in (-0.15, 0.15):
            sweep(p, OAK, [(x, y, 0.05), (x, 0.02 * (1 if y > 0 else -1), 0.3)], 0.018, n=4)
    block(p, OAK, (-0.5, -0.018, 0.06), (0.5, 0.018, 0.1))
    for k, colour in enumerate((BLUE, RED, DEEP_GREEN, YELLOW, "paint_white")):
        _roll(p, colour, 0.0, 0.2 + k * 0.195)
    return p


# ---- children's pots and pictures -------------------------------------------------------------------------------------------------

def _child_pot(p, at, height, radii, colours, lean):
    """A pinch pot: uneven rings leaning to one side, hollow, with a painted band."""
    x, y = at
    body, band = colours
    levels = ((0.0, radii[0]), (0.3, radii[1]), (0.55, radii[1] * 0.98), (0.75, radii[2]), (1.0, radii[3]))
    inner = ((1.0, radii[3] - 0.01), (0.55, radii[1] - 0.012), (0.18, radii[0] - 0.008))

    def ring(t, r, k):
        bumps = [1 + 0.09 * sin(2.3 * i + k * 1.7) for i in range(10)]
        top = 0.008 * t if t > 0.9 else 0.0
        return [Vector((x + lean * t + r * bumps[i] * cos(2 * pi * i / 10), y + r * bumps[i] * sin(2 * pi * i / 10),
                        height * t + top * sin(i * 1.3 + k))) for i in range(10)]

    rings = [ring(t, r, 0) for t, r in levels] + [ring(t, r, 0) for t, r in inner]
    kit.skin(p, rings, [body, band, body, body, body, body, body, body, body])


@piece("ClayPots01")
def clay_pots():
    """Five lopsided pots made by children, glazed in different colors."""
    p = lib.Prop("SL_ClayPots_01")
    _child_pot(p, (-0.14, 0.03), 0.12, (0.042, 0.064, 0.042, 0.05), (CLAY, YELLOW), 0.012)
    _child_pot(p, (0.0, -0.04), 0.065, (0.05, 0.062, 0.062, 0.066), ("tile_blue", WHITE), -0.006)
    _child_pot(p, (0.135, 0.05), 0.09, (0.035, 0.052, 0.042, 0.055), ("tile_green", DEEP_GREEN), -0.016)
    _child_pot(p, (0.02, 0.1), 0.14, (0.04, 0.05, 0.028, 0.038), ("fabric_brown", BEECH), 0.018)
    _child_pot(p, (0.14, -0.08), 0.045, (0.03, 0.042, 0.044, 0.048), (PINK, VIOLET), 0.008)
    return p


def _cord_z(x):
    """The height of the sagging cord at x."""
    return 0.2 - 0.09 * (1 - (x / 0.82) ** 2)


def _hung(p, x, marks_of, colour):
    """A sheet hung by two pegs, tipped to follow the cord."""
    half, tall = 0.15, 0.36
    slope = (_cord_z(x + 0.11) - _cord_z(x - 0.11)) / 0.22
    norm = (1 + slope * slope) ** 0.5
    along = Vector((1 / norm, 0, slope / norm))
    down = Vector((slope / norm, 0, -1 / norm))
    top = Vector((x, -0.02, (_cord_z(x + 0.11) + _cord_z(x - 0.11)) / 2 + 0.003))

    def place(u, v):
        return top + along * u + down * (-v)

    marks = marks_of(0.0, -tall / 2, 0.82)
    kit.painted(p, colour, _box(-half, half, -tall, 0.0), marks, place, (0, -1, 0), depth=(0, 0.003, 0))
    for u in (-0.11, 0.11):
        at = top + along * u
        cz = _cord_z(at.x)
        block(p, WOOD, (at.x - 0.011, -0.03, cz - 0.03), (at.x + 0.011, -0.008, cz + 0.03))
        block(p, STEEL, (at.x - 0.013, -0.0315, cz - 0.004), (at.x + 0.013, -0.007, cz + 0.004))


@piece("KidsArt01")
def kids_art():
    """Children's pictures pegged on a cord that sags between two wall pins."""
    p = lib.Prop("SL_KidsArt_01")
    for x in (-0.82, 0.82):
        kit.disc(p, RED, (x, -0.022, 0.2), 0.022, 0.016, n=10)
        kit.disc(p, DARK, (x, -0.008, 0.2), 0.008, 0.016, n=8)
    xs = [-0.82 + 1.64 * k / 10 for k in range(11)]
    sweep(p, DARK, [(x, -0.018, _cord_z(x)) for x in xs], 0.0048, n=5)
    for x, marks_of, colour in ((-0.57, _house, PAPER), (-0.19, _person, "egg_blue"), (0.19, _scene_small, PAPER),
                                (0.57, _house, "lamp_shade")):
        _hung(p, x, marks_of, colour)
    return p


def _scene_small(cu, cv, s):
    return _scene(cu, cv, s * 0.48)


# ---- mannequin, loom and bust ---------------------------------------------------------------------------------------------------

def _ball(p, at, r):
    deco.blob(p, BEECH, at, (r, r, r), n=6, rings=2)


def _limb(p, a, b, r0, r1):
    """A turned wooden limb between two ball joints: swelling in the middle, its ends sunk in the balls."""
    a, b = Vector(a), Vector(b)
    mid = a.lerp(b, 0.4)
    sweep(p, WOOD, [a.lerp(b, 0.08), mid, a.lerp(b, 0.92)], [r0 * 0.8, r0, r1], n=6)


def _arm(p, side, elbow, wrist, hand):
    shoulder = Vector((side * 0.052, 0.0, 0.332))
    _ball(p, shoulder, 0.016)
    _limb(p, shoulder, elbow, 0.0145, 0.0095)
    _ball(p, elbow, 0.0105)
    _limb(p, elbow, wrist, 0.012, 0.0072)
    _ball(p, wrist, 0.0075)
    sweep(p, WOOD, [wrist, Vector(wrist).lerp(Vector(hand), 0.5), hand], [0.006, 0.0115, 0.004], n=6)


def _leg(p, side, knee, ankle, toe):
    hip = Vector((side * 0.027, 0.0, 0.212))
    _ball(p, hip, 0.018)
    _limb(p, hip, knee, 0.019, 0.012)
    _ball(p, knee, 0.0125)
    _limb(p, knee, ankle, 0.0145, 0.008)
    _ball(p, ankle, 0.0085)
    prism(p, WOOD, [(ankle[1] + 0.012, ankle[2] - 0.016), (toe, ankle[2] - 0.016), (toe, ankle[2] - 0.008),
                    (ankle[1], ankle[2] + 0.004), (ankle[1] + 0.012, ankle[2])], ankle[0] - 0.012, ankle[0] + 0.012,
          bevel=0.003, plane="x")


@piece("Mannequin01")
def mannequin():
    """A jointed wooden drawing figure, walking and waving, held on a rod over a turned base."""
    p = lib.Prop("SL_Mannequin_01")
    lathe(p, OAK, [(0.0, 0.085), (0.012, 0.09), (0.022, 0.075), (0.03, 0.03)], n=12)
    sweep(p, DARK, [(0.0, 0.035, 0.02), (0.0, 0.035, 0.2), (0.0, 0.008, 0.215)], 0.0055, n=6)
    lathe(p, WOOD, [(0.196, 0.022), (0.21, 0.038), (0.23, 0.036), (0.245, 0.02)], n=8)
    _ball(p, (0, 0, 0.252), 0.019)
    fl.tube(p, WOOD, "z", [(0.262, 0.022, 0.018, 0, 0), (0.29, 0.042, 0.027, 0, 0), (0.33, 0.052, 0.03, 0, 0),
                           (0.348, 0.038, 0.022, 0, 0)], n=8)
    _ball(p, (0, 0, 0.354), 0.012)
    deco.blob(p, WOOD, (0.0, -0.004, 0.393), (0.027, 0.029, 0.037), n=8, rings=3, rot=(8, 0, 0))
    _arm(p, -1, (-0.095, 0.0, 0.265), (-0.112, -0.035, 0.205), (-0.118, -0.055, 0.17))
    _arm(p, 1, (0.112, -0.01, 0.335), (0.125, -0.02, 0.41), (0.128, -0.03, 0.455))
    _leg(p, -1, (-0.034, -0.042, 0.135), (-0.038, -0.052, 0.052), -0.095)
    _leg(p, 1, (0.034, 0.02, 0.132), (0.04, 0.066, 0.062), 0.028)
    return p


def _loom_frame(p, lean):
    for x in (-0.22, 0.22):
        lean.slab(p, WOOD, x - 0.022, x + 0.022, 0.03, 0.56, -0.018, 0.018)
        block(p, OAK, (x - 0.028, lean.y0 - 0.05, 0.0), (x + 0.028, 0.2, 0.038), cut=0.008)
        sweep(p, OAK, [lean.at(x, 0.34, -0.01), (x, 0.17, 0.02)], 0.016, n=4)
    for s in (0.09, 0.52):
        lean.slab(p, OAK, -0.25, 0.25, s - 0.022, s + 0.022, -0.02, 0.022)


def _shuttle(p, lean):
    outline = [(-0.15, 0.335), (-0.085, 0.31), (0.085, 0.31), (0.15, 0.335), (0.085, 0.36), (-0.085, 0.36)]
    kit.painted(p, BEECH, outline, [(RED, _box(-0.07, 0.07, 0.321, 0.349))], lambda u, v: lean.at(u, v, 0.042), lean.out,
                depth=tuple(-lean.out * 0.016))


@piece("Loom01")
def loom():
    """A small table loom: warp threads strung between two beams, a part-woven striped cloth and a shuttle."""
    p = lib.Prop("SL_Loom_01")
    lean = Lean(14, -0.08)
    _loom_frame(p, lean)
    for k in range(17):
        x = -0.168 + k * 0.021
        sweep(p, "linen", [lean.at(x, 0.09, 0.025), lean.at(x, 0.52, 0.025)], 0.0032, n=3)
    stripes = [(colour, _box(-0.18, 0.18, s, s + h)) for colour, s, h in
               ((RED, 0.118, 0.028), (YELLOW, 0.158, 0.014), (BLUE, 0.19, 0.035), (RED, 0.236, 0.012))]
    lean.picture(p, "cream", (-0.176, 0.176, 0.105, 0.265), stripes, 0.02, 0.033)
    _shuttle(p, lean)
    sweep(p, RED, [lean.at(-0.14, 0.335, 0.036), lean.at(-0.19, 0.3, 0.036), lean.at(-0.175, 0.255, 0.031)], 0.004, n=4)
    for x in (-0.254, 0.254):
        kit.disc(p, DARK, lean.at(x, 0.52, 0.0), 0.028, 0.02, n=10, axis="x")
    return p


# The head is one mesh. Each row is a level: (z, half widths of the six front columns from the middle out, their y, how far the
# skull reaches back). The columns carry the planes of the face: nose ridge and flank, eye socket, cheek and jaw.
HEAD = (
    (0.338, (0, 0.012, 0.022, 0.030, 0.037, 0.044), (-0.066, -0.064, -0.056, -0.045, -0.026, 0.0), 0.022),       # under the chin
    (0.350, (0, 0.012, 0.023, 0.036, 0.047, 0.055), (-0.083, -0.080, -0.068, -0.054, -0.032, 0.004), 0.036),     # chin
    (0.361, (0, 0.011, 0.022, 0.039, 0.053, 0.061), (-0.075, -0.074, -0.070, -0.058, -0.036, 0.006), 0.046),     # under the lip
    (0.368, (0, 0.011, 0.023, 0.041, 0.055, 0.064), (-0.083, -0.080, -0.071, -0.061, -0.039, 0.006), 0.051),     # lower lip
    (0.3745, (0, 0.012, 0.025, 0.043, 0.057, 0.066), (-0.076, -0.076, -0.072, -0.063, -0.042, 0.006), 0.055),    # mouth line
    (0.381, (0, 0.011, 0.023, 0.044, 0.059, 0.068), (-0.084, -0.081, -0.073, -0.065, -0.044, 0.006), 0.059),     # upper lip
    (0.392, (0, 0.015, 0.023, 0.046, 0.062, 0.070), (-0.079, -0.078, -0.074, -0.068, -0.047, 0.006), 0.065),     # under the nose
    (0.399, (0, 0.0155, 0.023, 0.047, 0.063, 0.071), (-0.110, -0.094, -0.075, -0.069, -0.049, 0.006), 0.069),    # nose tip
    (0.419, (0, 0.010, 0.019, 0.036, 0.056, 0.073), (-0.099, -0.088, -0.072, -0.072, -0.058, 0.006), 0.076),     # under the eye
    (0.431, (0, 0.009, 0.018, 0.035, 0.054, 0.074), (-0.094, -0.084, -0.067, -0.063, -0.056, 0.006), 0.079),     # eye socket
    (0.443, (0, 0.009, 0.019, 0.036, 0.055, 0.074), (-0.089, -0.081, -0.070, -0.069, -0.062, 0.005), 0.081),     # upper socket
    (0.451, (0, 0.010, 0.021, 0.038, 0.056, 0.074), (-0.089, -0.088, -0.086, -0.081, -0.064, 0.004), 0.080),     # brow edge
    (0.474, (0, 0.013, 0.026, 0.042, 0.058, 0.072), (-0.084, -0.083, -0.079, -0.072, -0.057, 0.004), 0.075),     # forehead
    (0.497, (0, 0.012, 0.024, 0.038, 0.048, 0.056), (-0.067, -0.067, -0.063, -0.055, -0.042, 0.004), 0.060),     # hairline
    (0.512, (0, 0.006, 0.012, 0.018, 0.024, 0.030), (-0.032, -0.031, -0.029, -0.025, -0.019, 0.004), 0.036))     # crown
BACK = (30, 60, 90, 120, 150)


ARCH_Z, ARCH = 0.451, (0.0, 0.0, 0.003, 0.002, -0.003, -0.006)


def _ring(z, xs, ys, deep):
    """The sixteen points of one level: the right half of the face, round the back of the skull, the left half."""
    side, mid = xs[-1], ys[-1]
    rise = ARCH if abs(z - ARCH_Z) < 0.001 else (0.0,) * len(xs)
    right = [Vector((x, y, z + up)) for x, y, up in zip(xs, ys, rise)]
    back = [Vector((side * cos(a * pi / 180), mid + deep * sin(a * pi / 180), z)) for a in BACK]
    left = [Vector((-x, y, z + up)) for x, y, up in zip(xs[:0:-1], ys[:0:-1], rise[:0:-1])]
    return right + back + left


def _eye(p, x):
    """A closed eye: an almond bump sitting in its hollow, its rim sunk in the head."""
    outline = ((-0.0148, 0.0), (-0.0075, -0.0056), (0.0035, -0.0062), (0.0148, 0.0), (0.0035, 0.0058), (-0.0075, 0.0052))
    turn = 1 if x > 0 else -1
    rings = [[Vector((x + turn * u * k, y, 0.4315 + v * k)) for u, v in outline] for y, k in ((-0.056, 1.0), (-0.0665, 1.0),
                                                                                              (-0.0745, 0.45))]
    fl.skin(p, WHITE, rings)


# hair grows from the head's own levels: (row of HEAD, how far from the middle of the face it starts: 0 nose ... 8 nape)
HAIRLINE = ((7, 7), (8, 6), (9, 6), (10, 6), (11, 6), (12, 5), (13, 3), (14, 0))
FACE_SIDE = 8                                               # the point of a ring that is at the middle of the back


def _hair_ring(row, start):
    """One head level pushed out in locks where there is hair and pulled just inside the skull where there is face."""
    ring = []
    for k, point in enumerate(_ring(*HEAD[row])):
        from_front = min(k, 2 * FACE_SIDE - k)
        out = Vector((point.x, point.y - 0.006, 0)).normalized()
        lock = 0.011 if k % 2 else 0.0055                   # every other point stands out further: combed locks
        ring.append(point + out * (lock if from_front >= start else -0.005))
    return ring


def _hair(p):
    """Hair from a low nape to a high hairline, and a bun centered at the back, sunk in by a third."""
    rings = [_hair_ring(row, start) for row, start in HAIRLINE]
    crown = sum(rings[-1], Vector()) / len(rings[-1])
    rings.append([crown.lerp(point, 0.45) + Vector((0, 0, 0.008)) for point in rings[-1]])
    fl.skin(p, WHITE, rings)
    deco.blob(p, WHITE, (0.0, 0.099, 0.43), (0.038, 0.03, 0.036), n=10, rings=4)


def _head(p):
    fl.skin(p, WHITE, [_ring(*row) for row in HEAD])
    for x in (-0.028, 0.028):
        _eye(p, x)
    for side in (-1, 1):
        deco.blob(p, WHITE, (side * 0.073, 0.012, 0.415), (0.009, 0.017, 0.027), n=8, rings=3)
    _hair(p)


# the levels of the shoulders and chest: (z, half width, half depth)
CHEST = ((0.125, 0.07, 0.04), (0.165, 0.11, 0.06), (0.22, 0.158, 0.072), (0.252, 0.15, 0.068), (0.278, 0.09, 0.055),
         (0.295, 0.046, 0.042))


def _level_front(x, w, d):
    """The front of one chest level at `x`."""
    spots = ((0.0, -d), (0.36 * w, -d), (0.8 * w, -0.68 * d), (w, -0.1 * d))
    for (x0, y0), (x1, y1) in zip(spots, spots[1:]):
        if abs(x) <= x1:
            return y0 + (y1 - y0) * (abs(x) - x0) / (x1 - x0)
    return spots[-1][1]


def _chest_front(x, z):
    """Where the chest's surface is at (x, z), between the two levels round z."""
    for low, high in zip(CHEST, CHEST[1:]):
        if z <= high[0]:
            t = max(z - low[0], 0.0) / (high[0] - low[0])
            a, b = _level_front(x, low[1], low[2]), _level_front(x, high[1], high[2])
            return a + (b - a) * t
    return _level_front(x, CHEST[-1][1], CHEST[-1][2])


def _drape(p):
    """One fold of cloth from shoulder to shoulder, lying on the chest and dipping in the middle."""
    rings = []
    for k in range(-6, 7):
        x = 0.022 * k
        middle = 0.197 + 0.055 * (k / 6) ** 2
        half = 0.017 - 0.007 * abs(k) / 6
        spots = ((half, -0.002), (half * 0.45, -0.0085), (-half * 0.2, -0.004), (-half, -0.008), (-half * 1.25, -0.0015),
                 (-half, 0.008), (half, 0.008))
        stands, tuck = (0.15, 0.004) if abs(k) == 6 else (1.0, 0.0)       # the two ends run into the shoulders
        rings.append([Vector((x, _chest_front(x, middle + dz) + dy * stands + tuck, middle + dz)) for dz, dy in spots])
    fl.skin(p, WHITE, rings)


@piece("PlasterBust01")
def plaster_bust():
    """A plaster bust of nobody in particular: shoulders, neck and a head modeled in planes, on a turned socle, all one white."""
    p = lib.Prop("SL_PlasterBust_01")
    block(p, WHITE, (-0.085, -0.075, 0.0), (0.085, 0.075, 0.035), cut=0.012)
    lathe(p, WHITE, [(0.03, 0.07), (0.045, 0.072), (0.06, 0.045), (0.1, 0.042), (0.115, 0.062), (0.13, 0.064)], n=14)
    fl.skin(p, WHITE, [_chest_ring(z, w, -d, d) for z, w, d in CHEST])
    lathe(p, WHITE, [(0.28, 0.034), (0.31, 0.038), (0.37, 0.037)], centre=(0.0, 0.008), n=10)
    _drape(p)
    _head(p)
    return p


def _chest_ring(z, w, front, back):
    """Ten points of one chest level."""
    deep = back - front
    spots = ((-0.36, 0.0), (0.36, 0.0), (0.8, 0.16), (1.0, 0.45), (0.92, 0.74), (0.5, 0.97), (-0.5, 0.97), (-0.92, 0.74),
             (-1.0, 0.45), (-0.8, 0.16))
    return [Vector((u * w, front + v * deep, z)) for u, v in spots]


if __name__ == "__main__":
    lib.run(PIECES, "School")
