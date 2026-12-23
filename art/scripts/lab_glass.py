"""Laboratory glass (ML_): the distilling set, flasks, tubes, the retort and burette, the vat, carboy, bottles and chemical shelves.

Run:  blender --python art/scripts/lab_glass.py
Sizes and parts are in docs/assets/briefs/mad-lab.md. Front is -Y, everything stands on z = 0.

Glass is one closed see-through solid; what is in it is a solid of its own colour, clear of the wall (kit.fill). Every vessel is
carried: by a ring on a rod, a tripod, a cork ring, a rack or the board it stands on.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

GLASS, BROWN, GREEN_GLASS, WATER_GLASS = "clear_glass", "clear_brown", "clear_green", "clear_water"
OAK, OAK_DARK, IRON, STEEL, BRASS, COPPER = "wood_light", "wood_dark", "metal_dark", "metal_galv", "gold", "copper"
CORK, RUBBER, BLACK, WHITE, PAPER = "tan", "rubber", "black", "label_white", "enamel_cream"
GREEN, VIOLET, AMBER, CYAN, BLUE, ORANGE = "glow_green", "glow_violet", "glow_amber", "glow_cyan", "water_blue", "food_orange"
WARN, RED, STRAW, PORCELAIN, EMBER, SOOT = "paint_yellow", "label_red", "straw", "porcelain", "glow_red", "shadow"
BOOK_A, BOOK_B, BOOK_C = "fabric_red", "label_blue", "fabric_green"

LIGHT, SOUND, FLAME, BUBBLE = "light", "sound", "Flame", "Bubble"
ACROSS, UPWARD = (1, 0, 0), (0, 0, 1)
POINT = "point"

PIECES, piece = kit.lib.registry()


# ---- glassware ---------------------------------------------------------------------------------------------------------------------

def _vessel(p, profile, origin, colour=GLASS, fluid=None, level=0.0, n=10):
    """A glass of the outline `profile` (height over `origin`, radius) and, with `fluid`, what stands in it up to `level`."""
    kit.glass(p, profile, origin=origin, n=n, colour=colour)
    if fluid:
        kit.fill(p, fluid, profile, 0.001, profile[0][0] + 0.005, level, origin=origin, n=n)


def _round(radius, neck, top, angles=(-68, -34, 6, 46)):
    """The outline of a round-bottom flask about its middle: the ball, the neck up to `top` and its lip."""
    ball = [(radius * sin(radians(a)), radius * cos(radians(a))) for a in angles]
    return ball + [(radius * 0.9, neck), (top - 0.012, neck), (top - 0.008, neck * 1.3), (top, neck * 1.3)]


def _cone(radius, shoulder, neck, top):
    """The outline of a conical flask from its foot: the flat base, the sloping side, the neck and its lip."""
    return [(0.0, radius * 0.9), (0.012, radius), (shoulder, neck), (top - 0.012, neck), (top - 0.008, neck * 1.3), (top, neck * 1.3)]


def _cork(p, x, y, z, radius, height=0.028, colour=CORK):
    """A stopper sunk into the mouth at height z."""
    kit.turned(p, [(z - height * 0.4, radius * 0.85), (z + height * 0.6, radius * 1.15)], colour, origin=(x, y, 0), n=8)


def _cork_ring(p, x, y, big, small):
    """The ring a round-bottom vessel sits in."""
    kit.torus(p, CORK, (x, y, small), big, small, n=12, m=6)


# ---- stands and burners ------------------------------------------------------------------------------------------------------------

def _stand(p, x, y, height, width, depth, forward=0.04):
    """A cast-iron foot, reaching `forward` under the work, its rod at (x, y) and a brass knob on top."""
    p.box(IRON, (x, y - forward + depth / 2, 0.009), (width, depth, 0.018))
    kit.lib.rod(p, STEEL, (x, y, 0.01), (x, y, height), 0.008, n=6)
    kit.turned(p, [(height - 0.008, 0.01), (height + 0.012, 0.012)], BRASS, origin=(x, y, 0), n=6)


def _clamp(p, rod, target, radius, thick=0.007):
    """A ring round what is held at `target`, the arm back to the rod at `rod` (x, y) and the screwed boss on the rod."""
    z = target[2]
    start = Vector((rod[0], rod[1], z))
    way = (start - Vector(target)).normalized()
    kit.lib.rod(p, IRON, start, Vector(target) + way * (radius + thick * 0.4), thick * 0.8, n=4)
    kit.torus(p, IRON, target, radius, thick, n=10, m=4)
    p.box(BRASS, (rod[0], rod[1], z), (0.032, 0.032, 0.036))


def _bunsen(p, x, y, top):
    """A gas burner with its air collar and hose stub, its mouth at `top`; the flame on it is added by the caller."""
    kit.turned(p, [(0.0, 0.042), (0.012, 0.042), (0.024, 0.016), (top - 0.03, 0.012), (top, 0.015)], [BRASS, BRASS, STEEL, STEEL],
               origin=(x, y, 0), n=8)
    kit.disc(p, BRASS, (x, y, 0.045), 0.019, 0.022, n=6)
    kit.lib.rod(p, BRASS, (x, y, 0.02), (x - 0.055, y, 0.016), 0.008, n=4)


def _flame(p, x, y, base, height, radius):
    """A burner's flame with its light."""
    kit.flame(p, (x, y, base - 0.004), height, radius)
    p.emit(LIGHT, FLAME, pos=(x, y - radius, base + height * 0.5), colour="flame", range=1.2, intensity=0.6, flicker=True, when="on",
           shape=POINT)


def _bubbling(p, pos, loudness):
    p.emit(SOUND, BUBBLE, pos=pos, event="bubble", loop=True, loudness=loudness, when="on")


# ---- distilling set ----------------------------------------------------------------------------------------------------------------

def _boiler(p, x):
    """The round flask on its ring stand over the burner."""
    _stand(p, x, 0.11, 0.5, 0.19, 0.31, forward=0.26)
    _bunsen(p, x, 0.0, 0.11)
    _flame(p, x, 0.0, 0.11, 0.085, 0.028)
    _clamp(p, (x, 0.11), (x, 0.0, 0.205), 0.07, 0.008)
    _vessel(p, _round(0.095, 0.024, 0.19), (x, 0, 0.27), fluid=BLUE, level=0.012, n=8)
    _cork(p, x, 0.0, 0.46, 0.027, 0.04)


def _condenser(p, x):
    """The coil standing in its clear jacket between two brass caps, held on the second stand."""
    _stand(p, x, 0.11, 0.56, 0.17, 0.28, forward=0.23)
    kit.lib.rod(p, IRON, (x, 0.11, 0.19), (x, 0.05, 0.19), 0.009, n=4)          # the arm under the lower cap
    p.box(BRASS, (x, 0.11, 0.19), (0.032, 0.032, 0.036))
    kit.glass(p, [(0.19, 0.06), (0.44, 0.06)], origin=(x, 0, 0), n=10)
    for z in (0.19, 0.44):
        kit.disc(p, BRASS, (x, 0, z), 0.066, 0.026, n=8)
    kit.coil(p, COPPER, (x, 0.0), (0.036, 0.036), (0.405, 0.225), 4, 0.0085, per_turn=7, n=3)


@piece("DistillingSet01")
def distilling_set():
    """Distilling set, 0.95 x 0.35 x 0.60. Ring stand and burner at x -0.32 under a round flask r 0.095; copper pipe from its stopper to
    the top of a jacket r 0.06 (z 0.19-0.44) on a second stand at x 0.06, the coil inside; pipe from its foot into a conical receiving
    flask r 0.085 at x 0.35."""
    p = kit.Prop("ML_DistillingSet_01")
    left, mid, right = -0.33, 0.05, 0.36
    _boiler(p, left)
    _condenser(p, mid)
    kit.sweep(p, COPPER, [(left, 0, 0.45), (left, 0, 0.52), (left + 0.04, 0, 0.55), (mid - 0.04, 0, 0.53), (mid, 0, 0.5),
                          (mid, 0, 0.45), (mid + 0.036, 0, 0.405)], 0.012, n=4)
    kit.sweep(p, COPPER, [(mid + 0.036, 0, 0.225), (mid, 0, 0.19), (mid, 0, 0.14), (mid + 0.04, 0, 0.12), (right - 0.06, 0, 0.235),
                          (right, 0, 0.245), (right, 0, 0.17)], 0.011, n=4)
    _vessel(p, _cone(0.09, 0.13, 0.026, 0.2), (right, 0, 0), fluid=CYAN, level=0.06, n=8)
    _cork(p, right, 0.0, 0.2, 0.029)
    _bubbling(p, (left, 0.0, 0.28), 0.25)
    return p


# ---- flasks ------------------------------------------------------------------------------------------------------------------------

@piece("Flasks01")
def flasks():
    """Three flasks, 0.40 x 0.18 x 0.26. A conical flask r 0.075 to 0.2 at x -0.12; a round flask r 0.068 on a cork ring at x 0.025; a
    long-necked pear flask to 0.26 at x 0.145; each with fluid, two of them stoppered."""
    p = kit.Prop("ML_Flasks_01")
    _vessel(p, _cone(0.077, 0.125, 0.022, 0.19), (-0.122, -0.008, 0), fluid=GREEN, level=0.07, n=12)
    _cork(p, -0.122, -0.008, 0.19, 0.025)
    _cork_ring(p, 0.026, 0.005, 0.038, 0.014)
    _vessel(p, _round(0.072, 0.019, 0.15), (0.026, 0.005, 0.084), fluid=VIOLET, level=0.012, n=12)
    pear = [(0.0, 0.028), (0.018, 0.048), (0.048, 0.05), (0.085, 0.028), (0.11, 0.015), (0.238, 0.015), (0.242, 0.021), (0.252, 0.021)]
    _vessel(p, pear, (0.148, -0.015, 0), fluid=AMBER, level=0.052)
    _cork(p, 0.148, -0.015, 0.252, 0.018, 0.022, RUBBER)
    return p


# ---- three-necked flask ------------------------------------------------------------------------------------------------------------

def _tripod(p, height, ring, spread):
    """An iron ring on three splayed legs with round feet."""
    kit.torus(p, IRON, (0, 0, height), ring, 0.008, n=12, m=4)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        top = (ring * cos(a), ring * sin(a), height)
        foot = (spread * cos(a), spread * sin(a), 0.006)
        kit.lib.rod(p, IRON, top, foot, 0.007, n=6)
        kit.disc(p, IRON, (foot[0], foot[1], 0.005), 0.012, 0.01, n=6)


def _side_neck(p, middle, side):
    """One of the slanting necks: the glass tube, its lip and stopper. Returns the mouth."""
    way = Vector((side * 0.68, 0.0, 0.73)).normalized()
    kit.turned(p, [(0.065, 0.017), (0.13, 0.017), (0.134, 0.022), (0.144, 0.022)], GLASS, origin=middle, axis=way, n=8)
    kit.turned(p, [(0.135, 0.016), (0.167, 0.021)], CORK, origin=middle, axis=way, n=8)
    return Vector(middle) + way * 0.16


@piece("Flasks02")
def three_neck_flask():
    """Three-necked flask on a tripod, 0.24 x 0.24 x 0.40. Ring r 0.062 at z 0.17 on three legs; flask r 0.085 about z 0.23 with a
    middle neck to 0.39 and two slanting ones, stoppered; a rubber tube from the right neck to a nozzle on the floor; burner below."""
    p = kit.Prop("ML_Flasks_02")
    middle = (0.0, 0.0, 0.237)
    _tripod(p, 0.175, 0.064, 0.112)
    _bunsen(p, 0.0, 0.0, 0.095)
    _flame(p, 0.0, 0.0, 0.095, 0.064, 0.02)
    _vessel(p, _round(0.086, 0.021, 0.15), middle, fluid=VIOLET, level=0.008, n=12)
    kit.bubbles(p, VIOLET, [(-0.035, -0.03, 0.246), (0.03, -0.045, 0.246), (0.015, 0.035, 0.246)], 0.011)
    _cork(p, 0.0, 0.0, 0.387, 0.023, 0.026)
    _side_neck(p, middle, -1)
    mouth = _side_neck(p, middle, 1)
    kit.cable(p, RUBBER, [mouth, (0.115, -0.01, 0.37), (0.122, -0.03, 0.3), (0.118, -0.055, 0.1), (0.1, -0.08, 0.012),
                          (0.055, -0.105, 0.01)], 0.008)
    kit.lib.rod(p, BRASS, (0.06, -0.102, 0.01), (0.03, -0.12, 0.01), 0.01, n=6)
    _bubbling(p, (0.0, 0.0, 0.25), 0.2)
    return p


# ---- test tubes --------------------------------------------------------------------------------------------------------------------

def _rack(p):
    """The base board with its six dimples, the two end boards and the holed top rail."""
    kit.chip(p, OAK, (-0.15, -0.05, 0.0), (0.15, 0.05, 0.022), 0.012)
    for x in (-0.141, 0.141):
        kit.prism(p, OAK_DARK, [(-0.04, 0.012), (0.04, 0.012), (0.026, 0.142), (-0.026, 0.142)], x - 0.007, x + 0.007, plane="x")
    holes = [kit.dot_mark(OAK_DARK, -0.1125 + 0.045 * i, 0.0, 0.021, 10) for i in range(6)]
    kit.bolts(p, BRASS, [(x, 0, z) for x in (-0.148, 0.148) for z in (0.112, 0.045)], 0.009, 0.008, axis=(1, 0, 0))
    kit.slab(p, OAK, (0, 0, 0.112), ACROSS, (0, 1, 0), kit.oblong(OAK, 0, 0, 0.284, 0.058)[1], holes, depth=0.014)


@piece("TestTubes01")
def test_tubes():
    """Test tube rack, 0.30 x 0.10 x 0.20. Board 0.3 x 0.1, end boards to 0.142, holed rail at z 0.112; six round-bottom tubes r 0.0165
    to 0.19, fluid at six levels in three colours; one tube stoppered."""
    p = kit.Prop("ML_TestTubes_01")
    _rack(p)
    tube = [(0.0, 0.009), (0.014, 0.0168), (0.166, 0.0168), (0.17, 0.021), (0.176, 0.021)]
    levels = ((GREEN, 0.082), (VIOLET, 0.15), (AMBER, 0.06), (GREEN, 0.14), (VIOLET, 0.074), (AMBER, 0.096))
    for i, (colour, level) in enumerate(levels):
        _vessel(p, tube, (-0.1125 + 0.045 * i, 0, 0.02), fluid=colour, level=level, n=8)
    for x in (-0.0675, 0.1125):
        _cork(p, x, 0.0, 0.196, 0.017, 0.022)
    return p


# ---- retort ------------------------------------------------------------------------------------------------------------------------

def _spirit_lamp(p, x):
    """A squat glass lamp of spirit with a brass cap and wick."""
    body = [(0.0, 0.04), (0.012, 0.052), (0.045, 0.048), (0.062, 0.022)]
    _vessel(p, body, (x, 0, 0), fluid=CYAN, level=0.035, n=10)
    kit.turned(p, [(0.056, 0.024), (0.074, 0.02), (0.078, 0.009), (0.09, 0.008)], [BRASS, BRASS, WHITE], origin=(x, 0, 0), n=8)
    _flame(p, x, 0.0, 0.09, 0.09, 0.022)


@piece("Retort01")
def retort():
    """Retort on a stand, 0.50 x 0.22 x 0.42. Stand at x -0.2, ring under a bulb r 0.075 about (-0.085, z 0.25); the beak rises and bends
    down into a small round flask r 0.055 on a cork ring at x 0.155; spirit lamp under the bulb."""
    p = kit.Prop("ML_Retort_01")
    x, z = -0.085, 0.255
    _stand(p, -0.205, 0.07, 0.4, 0.11, 0.18, forward=0.12)
    _clamp(p, (-0.205, 0.07), (x, 0.0, 0.205), 0.057, 0.007)
    _spirit_lamp(p, x)
    bulb = [(0.078 * sin(radians(a)), 0.078 * cos(radians(a))) for a in (-70, -36, 4, 40, 70)] + [(0.082, 0.016)]
    _vessel(p, bulb, (x, 0, z), fluid=ORANGE, level=0.0, n=10)
    beak = [(x, 0, z + 0.05), (x + 0.015, 0, z + 0.108), (x + 0.065, 0, z + 0.14), (x + 0.125, 0, z + 0.11), (x + 0.195, 0, z + 0.015),
            (0.155, 0, 0.14), (0.158, 0, 0.09)]
    kit.sweep(p, GLASS, beak, [0.038, 0.031, 0.025, 0.019, 0.015, 0.011, 0.009], n=6)
    _cork_ring(p, 0.158, 0.0, 0.038, 0.012)
    _vessel(p, _round(0.058, 0.02, 0.105), (0.158, 0, 0.067), fluid=ORANGE, level=-0.012, n=8)
    kit.ball(p, ORANGE, (0.158, 0, 0.09), 0.007, n=6)
    _bubbling(p, (x, 0.0, z), 0.15)
    return p


# ---- burette -----------------------------------------------------------------------------------------------------------------------

def _graduated_tube(p):
    """The long tube with its painted graduations and the column of liquid in it."""
    profile, colours = [(0.285, 0.008), (0.315, 0.021)], [GLASS]
    for i in range(7):
        z = 0.37 + 0.052 * i
        profile += [(z, 0.021), (z + 0.004, 0.021)]
        colours += [GLASS, BLACK]
    profile += [(0.76, 0.021), (0.766, 0.027), (0.78, 0.027)]
    colours += [GLASS, GLASS, GLASS]
    kit.turned(p, profile, colours, n=8, caps=(GLASS, GLASS))
    kit.fill(p, CYAN, [(0.285, 0.008), (0.315, 0.0195), (0.78, 0.0195)], 0.001, 0.318, 0.64, n=8)


def _dish(p):
    """The shallow dish under the tip, and what has dripped into it."""
    _vessel(p, [(0.016, 0.062), (0.022, 0.07), (0.056, 0.076)], (0, 0, 0), fluid=CYAN, level=0.034, n=12)


def _tap(p):
    """The tap's handle, on the front of the brass barrel."""
    kit.disc(p, BRASS, (0.0, -0.044 + kit.SEAT, 0.245), 0.012, 0.016, axis=(0, 1, 0), n=8)
    kit.chip(p, BRASS, (-0.042, -0.058, 0.235), (0.042, -0.048, 0.255), 0.008, plane="y")


@piece("Burette01")
def burette():
    """Burette on a stand, 0.24 x 0.18 x 0.80. Foot 0.24 x 0.18, rod at the back to 0.76, two clamps; graduated tube r 0.021 from z 0.29
    to 0.78; brass tap barrel at 0.245 with a turning handle; glass tip to 0.18 with a hanging drop; dish of liquid below."""
    p = kit.Prop("ML_Burette_01")
    _stand(p, 0.0, 0.07, 0.75, 0.22, 0.18, forward=0.15)
    for z in (0.46, 0.68):
        _clamp(p, (0.0, 0.07), (0.0, 0.0, z), 0.025, 0.007)
    _graduated_tube(p)
    kit.disc(p, BRASS, (0, -0.005, 0.245), 0.019, 0.062, axis=(0, 1, 0), n=10, bevel=0.003)
    kit.lib.rod(p, GLASS, (0, 0, 0.29), (0, 0, 0.25), 0.009, n=8)
    kit.turned(p, [(0.17, 0.004), (0.21, 0.01), (0.232, 0.01)], GLASS, n=8, caps=(GLASS, GLASS))
    kit.turned(p, [(0.142, 0.003), (0.148, 0.008), (0.157, 0.007), (0.172, 0.0035)], CYAN, n=8)
    _dish(p)
    with p.part("Tap", pivot=(0.0, -0.035, 0.245), kind="spin", axis="y", limit=90):
        _tap(p)
    p.emit(SOUND, "Drip", pos=(0.0, 0.0, 0.05), event="tap_water", loop=True, loudness=0.08, when="on")
    return p


# ---- vat ---------------------------------------------------------------------------------------------------------------------------

VAT = [(0.27, 0.22), (0.33, 0.39), (0.46, 0.505), (0.64, 0.525), (0.8, 0.47), (0.86, 0.485), (0.885, 0.555), (0.93, 0.555),
       (0.93, 0.47), (0.865, 0.455)]       # up the outside, over the rim and down to the brew


def _vat_radius(z):
    """The pot's outside radius at height z."""
    for (z0, r0), (z1, r1) in zip(VAT, VAT[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return VAT[-3][1]


def _pot(p):
    """The riveted copper cauldron, brim full: one solid whose top is the brew."""
    colours = [COPPER] * (len(VAT) - 1)
    colours[5] = colours[6] = colours[7] = BRASS
    kit.turned(p, VAT, colours, n=16, caps=(COPPER, GREEN))
    for z, count in ((0.81, 10), (0.47, 6)):
        for k in range(count):
            a = 2 * pi * (k + 0.5) / count
            r = _vat_radius(z) * 0.985
            kit.disc(p, BRASS, (r * cos(a), r * sin(a), z), 0.022, 0.026, axis=(cos(a), sin(a), 0), n=6)
    for side in (-1, 1):
        kit.sweep(p, IRON, [(side * 0.46, -0.07, 0.76), (side * 0.585, -0.06, 0.75), (side * 0.585, 0.06, 0.75),
                            (side * 0.46, 0.07, 0.76)], 0.02, n=6)


def _coals(p):
    """The iron fire tray, a heap of coals, embers and flames licking the pot."""
    kit.disc(p, IRON, (0, 0, 0.025), 0.4, 0.05, n=16, bevel=0.012)
    for k in range(9):
        a = 2 * pi * k / 9
        r = 0.29 if k % 2 else 0.22
        kit.ball(p, EMBER if k % 3 == 0 else SOOT, (r * cos(a), r * sin(a), 0.072), 0.062, n=6, squash=0.7)
    for x, y, height in ((0.0, -0.22, 0.25), (-0.19, -0.1, 0.21), (0.2, -0.08, 0.23), (-0.1, 0.18, 0.22), (0.14, 0.17, 0.2)):
        kit.flame(p, (x, y, 0.055), height, 0.065, lean=(x * 0.25, y * 0.25))


def _legs(p):
    """Three heavy splayed feet."""
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 6
        path = [(r * cos(a), r * sin(a), z) for r, z in ((0.42, 0.45), (0.53, 0.33), (0.5, 0.14), (0.54, 0.03))]
        kit.sweep(p, IRON, path, [0.055, 0.047, 0.035, 0.033], n=6)
        kit.disc(p, IRON, (0.545 * cos(a), 0.545 * sin(a), 0.022), 0.062, 0.044, n=8, bevel=0.01)


def _overflow(p):
    """The run of brew over the rim and down the side, the fat drop at its end and the pool under it."""
    a = radians(-112)
    path = [(0.44, 0.928), (0.548, 0.938), (0.572, 0.905), (0.515, 0.855), (_vat_radius(0.74) + 0.012, 0.74),
            (_vat_radius(0.62) + 0.008, 0.62), (_vat_radius(0.52) + 0.004, 0.52)]
    kit.sweep(p, GREEN, [(r * cos(a), r * sin(a), z) for r, z in path], [0.045, 0.048, 0.042, 0.036, 0.032, 0.024, 0.02], n=5)
    r = path[-1][0]
    end = Vector((r * cos(a), r * sin(a), 0.5))
    kit.turned(p, [(0.45, 0.018), (0.47, 0.034), (0.5, 0.028), (0.535, 0.01)], GREEN, origin=(end.x, end.y, 0), n=6)
    pool = [(end.x + u, end.y + v) for u, v in ((-0.12, 0.0), (-0.06, -0.04), (0.03, -0.035), (0.12, -0.02), (0.08, 0.07),
                                                (0.05, 0.16), (-0.03, 0.11))]
    kit.prism(p, GREEN, pool, 0.0, 0.018, bevel=0.006)


def _paddle(p):
    """The stirring paddle leaning out of the brew."""
    foot, top = Vector((0.08, 0.06, 0.8)), Vector((0.44, 0.3, 1.085))
    kit.lib.rod(p, OAK, foot, top, 0.026, n=8)
    way = (top - foot).normalized()
    kit.turned(p, [(-0.1, 0.035), (0.0, 0.036), (0.02, 0.02)], OAK_DARK, origin=top, axis=way, n=8)


@piece("Vat01")
def vat():
    """Bubbling vat, 1.20 x 1.20 x 1.10. Copper cauldron r 0.555 at the rim z 0.93 on three feet; iron tray r 0.4 with coals and flames;
    brew at z 0.865 with bubbles, a run over the rim to a pool, a paddle to 1.11."""
    p = kit.Prop("ML_Vat_01")
    _pot(p)
    _legs(p)
    _coals(p)
    _overflow(p)
    _paddle(p)
    kit.bubbles(p, GREEN, [(-0.17, -0.2, 0.868), (0.22, -0.16, 0.868), (-0.27, 0.14, 0.868)], 0.105)
    kit.bubbles(p, GREEN, [(0.02, -0.02, 0.87), (0.12, -0.31, 0.868)], 0.06)
    p.emit(LIGHT, "Brew", pos=(0.0, 0.0, 0.945), colour="green", range=2.5, intensity=0.8, flicker=True, when="on", shape=POINT)
    p.emit(LIGHT, FLAME, pos=(0.0, -0.275, 0.15), colour="flame", range=2.0, intensity=0.8, flicker=True, when="on", shape=POINT)
    _bubbling(p, (0.0, 0.0, 0.9), 0.5)
    return p


# ---- carboy ------------------------------------------------------------------------------------------------------------------------

def _crate(p):
    """The slatted crate: floor, four posts, two rows of slats a side and the warning board on the front."""
    kit.chip(p, OAK_DARK, (-0.2, -0.2, 0.0), (0.2, 0.2, 0.035), 0.012)
    for x in (-0.185, 0.185):
        for y in (-0.185, 0.185):
            kit.chip(p, OAK_DARK, (x - 0.022, y - 0.022, 0.02), (x + 0.022, y + 0.022, 0.32), 0.008)
    for z in (0.085, 0.25):
        for side in (-0.2, 0.2):
            kit.chip(p, OAK, (-0.213, side - 0.01, z), (0.213, side + 0.01, z + 0.052), 0.006, plane="y")
            kit.chip(p, OAK, (side - 0.01, -0.195, z + 0.001), (side + 0.01, 0.195, z + 0.051), 0.006, plane="x")
    marks = [kit.triangle_mark(BLACK, 0.0, 0.004, 0.094, 0.084), kit.triangle_mark(WARN, 0.0, 0.002, 0.064, 0.056),
             kit.oblong(BLACK, 0.0, -0.004, 0.009, 0.026)]
    kit.slab(p, WARN, (0.0, -0.217, 0.19), ACROSS, UPWARD, kit.oblong(WARN, 0, 0, 0.12, 0.11, 0.014)[1], marks, depth=0.012)


def _straw(p):
    """Packing straw: a low bed round the foot of the bottle and tufts poking out between the slats."""
    kit.ring_solid(p, STRAW, (0, 0, 0), (0, 0, 1), [(0.033, 0.156), (0.033, 0.192), (0.11, 0.186), (0.135, 0.157)], n=12)
    for k in range(12):
        a = 2 * pi * k / 12 + 0.1
        reach = 0.212 if k % 3 else 0.195
        kit.lib.rod(p, STRAW, (0.155 * cos(a), 0.155 * sin(a), 0.09), (reach * cos(a + 0.3), reach * sin(a + 0.3), 0.14 + 0.05 * (k % 3)),
                    0.006, n=3)


@piece("Carboy01")
def carboy():
    """Acid carboy in a crate, 0.42 x 0.42 x 0.62. Crate 0.4 square with posts to 0.32 and two slats a side; straw bed and tufts; glass bottle
    r 0.155 from the crate floor with a neck to 0.58, stoppered to 0.62; acid to 0.42; warning board on the front."""
    p = kit.Prop("ML_Carboy_01")
    _crate(p)
    body = [(0.033, 0.135), (0.07, 0.158), (0.39, 0.158), (0.45, 0.12), (0.485, 0.05), (0.49, 0.037), (0.565, 0.037),
            (0.57, 0.047), (0.585, 0.047)]
    kit.glass(p, body, origin=(0, 0, 0), n=12)
    kit.fill(p, ORANGE, body, 0.001, 0.04, 0.4, n=12)
    _straw(p)
    kit.turned(p, [(0.575, 0.032), (0.6, 0.042), (0.62, 0.042)], RUBBER, n=8)
    for side in (-1, 1):
        kit.sweep(p, CORK, [(side * 0.205, -0.075, 0.285), (side * 0.218, -0.045, 0.22), (side * 0.218, 0.045, 0.22),
                            (side * 0.205, 0.075, 0.285)], 0.011, n=4)
    return p


# ---- bottles -----------------------------------------------------------------------------------------------------------------------

def _label(p, x, y, z, width, height, ground=WARN):
    """A blank warning label on a flat face at y: a triangle and a band."""
    marks = [kit.triangle_mark(BLACK, 0.0, height * 0.1, width * 0.55, height * 0.55),
             kit.oblong(BLACK, 0.0, -height * 0.33, width * 0.76, height * 0.13)]
    kit.slab(p, ground, (x, y, z), ACROSS, UPWARD, kit.oblong(ground, 0, 0, width, height)[1], marks, depth=0.006)


def _flat_bottle(p, x, y, colour, fluid, half, body, level):
    """A square-shouldered bottle with flat faces: glass, liquid, neck and a stopper."""
    wide, deep = half
    kit.block(p, colour, (x - wide, y - deep, 0.0), (x + wide, y + deep, body), cut=0.012)
    kit.block(p, fluid, (x - wide + 0.006, y - deep + 0.006, 0.006), (x + wide - 0.006, y + deep - 0.006, level))
    kit.turned(p, [(body - 0.006, 0.026), (body + 0.012, 0.015), (body + 0.04, 0.015), (body + 0.046, 0.02)], colour,
               origin=(x, y, 0), n=8)
    kit.turned(p, [(body + 0.04, 0.013), (body + 0.05, 0.019), (body + 0.066, 0.016)], BLACK, origin=(x, y, 0), n=8)


def _banded(p, profile, origin, colour, band, label, fluid=None, level=0.0, n=10):
    """A round bottle with a label painted round it between the two heights in `band`."""
    low, high = band
    colours = [label if low <= (a[0] + b[0]) / 2 <= high else colour for a, b in zip(profile, profile[1:])]
    kit.turned(p, profile, colours, origin=origin, n=n, caps=(colour, colour))
    if fluid:
        kit.fill(p, fluid, profile, 0.001, profile[0][0] + 0.005, level, origin=origin, n=n)


@piece("Bottles01")
def labelled_bottles():
    """Labelled bottles, 0.42 x 0.16 x 0.26. Left to right: a tall green bottle to 0.26, a flat square one with a warning label, a round
    brown one, an open narrow one with its stopper lying beside it, a wide white porcelain jar with a lid."""
    p = kit.Prop("ML_Bottles_01")
    wine = [(0.0, 0.036), (0.008, 0.042), (0.05, 0.042), (0.11, 0.042), (0.15, 0.042), (0.185, 0.016), (0.228, 0.015),
            (0.232, 0.02), (0.242, 0.02)]
    _banded(p, wine, (-0.165, 0.012, 0), GREEN_GLASS, (0.05, 0.11), PAPER, fluid=GREEN, level=0.16)
    _cork(p, -0.165, 0.012, 0.242, 0.017, 0.028)
    _flat_bottle(p, -0.072, -0.012, GLASS, VIOLET, (0.042, 0.032), 0.12, 0.095)
    _label(p, -0.072, -0.0455, 0.058, 0.058, 0.07)
    brown = [(0.0, 0.038), (0.02, 0.056), (0.045, 0.06), (0.075, 0.056), (0.11, 0.02), (0.14, 0.018), (0.145, 0.024), (0.156, 0.024)]
    _banded(p, brown, (0.035, 0.018, 0), BROWN, (0.045, 0.075), WARN, fluid=AMBER, level=0.07, n=9)
    _cork(p, 0.035, 0.018, 0.156, 0.02, 0.028, RED)
    narrow = [(0.0, 0.022), (0.006, 0.027), (0.04, 0.027), (0.09, 0.027), (0.13, 0.027), (0.15, 0.012), (0.18, 0.012),
              (0.186, 0.017), (0.192, 0.017)]
    _banded(p, narrow, (0.107, -0.022, 0), GLASS, (0.04, 0.09), RED, fluid=AMBER, level=0.115, n=8)
    kit.turned(p, [(0.0, 0.016), (0.02, 0.016), (0.022, 0.01), (0.04, 0.012)], CORK, origin=(0.103, -0.0635, 0.017), axis=(1, -0.15, 0),
               n=8)
    kit.turned(p, [(0.0, 0.04), (0.008, 0.045), (0.04, 0.045), (0.07, 0.045), (0.095, 0.045), (0.11, 0.034), (0.118, 0.034)],
               [PORCELAIN, PORCELAIN, BLACK, PORCELAIN, PORCELAIN, PORCELAIN], origin=(0.178, 0.012, 0), n=9)
    kit.turned(p, [(0.114, 0.038), (0.132, 0.036), (0.136, 0.012), (0.156, 0.015)], BRASS, origin=(0.178, 0.012, 0), n=8)
    return p


# ---- spilled and broken ------------------------------------------------------------------------------------------------------------

def _puddle(p, colour, centre, points, high=0.006, z=0.0):
    """A flat pool: an irregular outline about `centre`."""
    outline = [(centre[0] + u, centre[1] + v) for u, v in points]
    kit.prism(p, colour, outline, z, z + high, bevel=high * 0.35)


def _fallen_flask(p):
    """A conical flask on its side, resting on its foot's edge and its lip, with a little left in it."""
    foot, lip, length = 0.088, 0.031, 0.232
    origin = Vector((-0.215, 0.04, foot + 0.002))
    way = Vector((length, -0.07, lip - foot)).normalized()
    profile = [(0.0, foot * 0.88), (0.014, foot), (0.17, 0.026), (length - 0.012, 0.026), (length - 0.008, lip), (length, lip)]
    kit.turned(p, profile, GREEN_GLASS, origin=origin, axis=way, n=12, caps=(GREEN_GLASS, GREEN_GLASS))
    kit.turned(p, [(0.012, 0.035), (0.05, 0.042), (0.12, 0.022)], GREEN, origin=origin - Vector((0, 0, 0.034)), axis=way, n=8)


def _broken_flask(p, centre):
    """The bottom of a flask still standing, its wall ending in teeth, a little liquid left inside."""
    heights = (0.135, 0.07, 0.115, 0.06, 0.092, 0.05, 0.128, 0.062, 0.084, 0.055)
    count = len(heights)

    def ring(radius, z):
        return [(centre[0] + radius * cos(2 * pi * k / count), centre[1] + radius * sin(2 * pi * k / count),
                 z if z is not None else heights[k]) for k in range(count)]

    kit.loft(p, [ring(0.052, 0.0), ring(0.075, 0.03), ring(0.062, None), ring(0.055, None), ring(0.067, 0.032), ring(0.046, 0.012)],
             WATER_GLASS)
    kit.turned(p, [(0.01, 0.052), (0.028, 0.06)], VIOLET, origin=(centre[0], centre[1], 0), n=10)


def _shard(p, points, high, colour):
    """A broken piece lying on the floor, one corner lifted to `high`."""
    lift = (0.0, 0.0, high)
    shape = [Vector((x, y, z)) for (x, y), z in zip(points, lift)]
    kit.loft(p, [shape, [q + Vector((0, 0, 0.009)) for q in shape]], colour)


@piece("Bottles02")
def spilled_bottles():
    """Spilled and broken, 0.55 x 0.40 x 0.18. A conical flask r 0.088 on its side with a green pool from its mouth; the foot of a broken
    flask with a jagged rim to 0.135 over a violet pool; its neck and three shards lying about."""
    p = kit.Prop("ML_Bottles_02")
    _fallen_flask(p)
    _puddle(p, GREEN, (0.0, 0.0), ((0.0, -0.015), (-0.075, -0.115), (-0.07, -0.17), (-0.015, -0.195), (0.09, -0.165),
                                   (0.125, -0.09), (0.055, -0.035)))
    _broken_flask(p, (0.17, 0.09))
    _puddle(p, VIOLET, (0.17, 0.035), ((-0.085, 0.03), (-0.06, -0.05), (0.0, -0.14), (0.075, -0.18), (0.095, -0.05), (0.08, 0.06), (0.0, 0.1)),
            high=0.0045)
    kit.turned(p, [(0.0, 0.026), (0.08, 0.026), (0.086, 0.033), (0.1, 0.033)], WATER_GLASS, origin=(0.17, -0.1, 0.033), axis=(0.85, -0.5, 0),
               n=10, caps=(WATER_GLASS, WATER_GLASS))
    _shard(p, ((0.07, -0.17), (0.14, -0.185), (0.095, -0.12)), 0.022, WATER_GLASS)
    _shard(p, ((0.255, -0.01), (0.285, 0.055), (0.215, 0.025)), 0.028, WATER_GLASS)
    _shard(p, ((-0.1, -0.15), (-0.04, -0.175), (-0.055, -0.115)), 0.016, GREEN_GLASS)
    _cork(p, -0.02, -0.19, 0.011, 0.022, 0.028)
    return p


# ---- chemical shelves --------------------------------------------------------------------------------------------------------------

BOARDS = (0.14, 0.56, 0.98, 1.39)             # the top of each shelf board
BOTTLE = ((0.0, 0.85), (0.02, 1.0), (0.62, 1.0), (0.76, 0.34), (0.94, 0.34), (1.0, 0.46))       # (share of height, of radius)
JAR = ((0.0, 0.86), (0.05, 1.0), (0.82, 1.0), (0.9, 0.78), (1.0, 0.78))


def _ware(p, shape, x, y, z, radius, height, colour, stopper=None, fluid=None, level=0.6, label=None, n=6):
    """One bottle or jar standing at (x, y, z): its outline scaled, a stopper or lid, liquid, a painted label."""
    profile = [(z - 0.002 + h * height, r * radius) for h, r in shape]
    colours = [colour] * (len(profile) - 1)
    if label:
        a, b = profile[1], profile[2]
        low, high = a[0] + (b[0] - a[0]) * 0.3, a[0] + (b[0] - a[0]) * 0.72
        profile[2:2] = [(low, a[1]), (high, a[1])]
        colours = [colour, colour, label, colour] + colours[2:]
    kit.turned(p, profile, colours, origin=(x, y, 0), n=n, caps=(colour, colour))
    if fluid:
        kit.fill(p, fluid, profile, 0.0, z + 0.008, z + height * level, origin=(x, y, 0), n=n)
    if stopper:
        top, mouth = z + height, radius * shape[-1][1]
        kit.turned(p, [(top - 0.012, mouth * 0.8), (top + 0.022, mouth * 1.05)], stopper, origin=(x, y, 0), n=5)


def _books(p, x, z, count, lean=False):
    """A row of books with a band on each spine."""
    at = x
    for i in range(count):
        colour, wide, high = ((BOOK_A, 0.045, 0.25), (BOOK_B, 0.036, 0.22), (BOOK_C, 0.052, 0.27))[i % 3]
        back = 0.006 * (i % 2)
        kit.block(p, colour, (at, back - 0.1, z - 0.003), (at + wide, back + 0.095, z + high))
        kit.slab(p, BRASS, (at + wide / 2, back - 0.102, z + high * 0.75), ACROSS, UPWARD,
                 kit.oblong(BRASS, 0, 0, wide * 0.8, 0.022)[1], depth=0.006)
        at += wide - 0.001
    if lean:
        kit.prism(p, BOOK_B, [(at + 0.07, z - 0.003), (at + 0.11, z + 0.01), (at + 0.03, z + 0.22), (at - 0.006, z + 0.205)],
                  -0.095, 0.095, plane="y")


def _scale(p, x, z):
    """A brass balance: foot, pillar, beam and two hanging pans."""
    kit.chip(p, OAK_DARK, (x - 0.09, -0.08, z - 0.002), (x + 0.09, 0.06, z + 0.025), 0.01)
    kit.lib.rod(p, BRASS, (x, 0, z + 0.02), (x, 0, z + 0.25), 0.012, n=6)
    kit.lib.rod(p, BRASS, (x - 0.14, 0, z + 0.235), (x + 0.14, 0, z + 0.235), 0.008, n=4)
    kit.ball(p, BRASS, (x, 0, z + 0.262), 0.02, n=6)
    for side in (-1, 1):
        end = x + side * 0.135
        kit.turned(p, [(z + 0.075, 0.035), (z + 0.09, 0.062)], BRASS, origin=(end, 0, 0), n=6)
        for dy in (-0.045, 0.045):
            kit.lib.rod(p, BRASS, (end, 0, z + 0.237), (end, dy, z + 0.086), 0.0035, n=3)


def _cabinet(p, height):
    """The two sides, the plank back and the plinth."""
    for x in (-0.53, 0.53):
        kit.chip(p, OAK, (x - 0.022, -0.15, 0.0), (x + 0.022, 0.15, height), 0.01, plane="y")
        side = 1 if x > 0 else -1
        for z, high in ((0.45, 0.62), (height - 0.5, 0.78)):              # a sunk-looking panel low and high on each side
            kit.slab(p, OAK_DARK, (x + side * 0.025, 0.0, z), (0, side, 0), UPWARD, kit.oblong(OAK_DARK, 0, 0, 0.2, high, 0.03)[1],
                     depth=0.006)
    planks = kit.bar_marks(OAK_DARK, 0.0, 0.0, 1.0, height - 0.1, 7, share=0.14, upright=True)
    kit.slab(p, OAK_DARK, (0.0, 0.128, height / 2), ACROSS, UPWARD, kit.oblong(OAK_DARK, 0, 0, 1.04, height - 0.04)[1],
             [(OAK, outline) for _, outline in planks], depth=-0.028)
    kit.chip(p, OAK_DARK, (-0.52, -0.135, 0.0), (0.52, 0.1, 0.07), 0.008, plane="y")


def _board(p, z, rail=True):
    """A shelf board at height z with its brass rail."""
    kit.chip(p, OAK, (-0.515, -0.145, z - 0.028), (0.515, 0.14, z), 0.006, plane="y")
    if rail:
        kit.lib.rod(p, BRASS, (-0.52, -0.14, z + 0.055), (0.52, -0.14, z + 0.055), 0.007, n=4)


def _cornice(p, height):
    """The moulded head with its blank warning plate."""
    kit.chip(p, OAK_DARK, (-0.55, -0.16, height - 0.06), (0.55, 0.16, height - 0.02), 0.012, plane="y")
    kit.chip(p, OAK, (-0.565, -0.17, height - 0.03), (0.565, 0.17, height), 0.012, plane="y")


def _bottom_row(p):
    """Big things low down: two great bottles, two crocks and an acid jar."""
    z = BOARDS[0]
    _ware(p, BOTTLE, -0.38, 0.0, z, 0.095, 0.34, BROWN, CORK, label=WARN, n=7)
    _ware(p, BOTTLE, -0.18, 0.01, z, 0.085, 0.31, GREEN_GLASS, CORK, n=7)
    _ware(p, JAR, 0.04, 0.0, z, 0.095, 0.21, PORCELAIN, BRASS, label=BLACK, n=7)
    _ware(p, JAR, 0.24, -0.01, z, 0.08, 0.17, PORCELAIN, BRASS, label=BLACK, n=7)
    _ware(p, JAR, 0.41, 0.0, z, 0.075, 0.27, GLASS, RUBBER, fluid=ORANGE, n=7)


def _flask_row(p, z, spots):
    """Jars and bottles of liquid: (x, shape, radius, height, liquid)."""
    for x, shape, radius, height, fluid in spots:
        _ware(p, shape, x, 0.0, z, radius, height, GLASS, CORK, fluid=fluid)


@piece("ChemShelf01")
def chem_shelf():
    """Chemical shelf, 1.10 x 0.32 x 1.80. Oak sides and plank back to 1.80, four boards at z 0.14, 0.56, 0.98, 1.39 with brass rails;
    great bottles and crocks below, jars of liquid, a balance, books and small bottles above; cornice."""
    p = kit.Prop("ML_ChemShelf_01")
    _cabinet(p, 1.78)
    for z in BOARDS:
        _board(p, z)
    _cornice(p, 1.8)
    _bottom_row(p)
    _flask_row(p, BOARDS[1], ((-0.4, JAR, 0.075, 0.22, GREEN), (-0.22, BOTTLE, 0.06, 0.28, VIOLET), (-0.06, BOTTLE, 0.05, 0.22, AMBER),
                              (0.4, JAR, 0.065, 0.25, VIOLET)))
    _ware(p, BOTTLE, 0.26, 0.02, BOARDS[1], 0.055, 0.25, BROWN, CORK, label=PAPER)
    _ware(p, JAR, 0.11, 0.0, BOARDS[1], 0.06, 0.13, PORCELAIN, BRASS)
    _scale(p, -0.27, BOARDS[2])
    _books(p, 0.06, BOARDS[2], 6, lean=True)
    for x, shape, radius, height, colour, label in (
            (-0.42, JAR, 0.065, 0.2, PORCELAIN, BLACK), (-0.27, BOTTLE, 0.05, 0.24, GREEN_GLASS, PAPER),
            (0.02, JAR, 0.07, 0.17, PORCELAIN, BLACK),
            (0.19, BOTTLE, 0.055, 0.27, BROWN, WARN), (0.4, BOTTLE, 0.07, 0.3, GREEN_GLASS, None)):
        _ware(p, shape, x, 0.0, BOARDS[3], radius, height, colour, CORK, label=label)
    return p


def _fallen_board(p, high, low):
    """The board off its peg: from `high` on the left side down to `low` on the board below."""
    a, b = Vector(high), Vector(low)
    way = (b - a).normalized()
    normal = Vector((-way.z, 0.0, way.x))
    half = normal * 0.014
    outline = [(q.x, q.z) for q in (a - half, b - half, b + half, a + half)]
    kit.prism(p, OAK, outline, -0.142, 0.138, plane="y")


def _lying(p, x, y, z, turn, radius, length, colour, stopper=CORK):
    """A bottle on its side, its neck pointing `turn` degrees round from +X."""
    way = (cos(radians(turn)), sin(radians(turn)), 0.0)
    profile = [(h * length, r * radius) for h, r in BOTTLE]
    origin = Vector((x, y, z + radius * 0.99))
    kit.turned(p, profile, colour, origin=origin, axis=way, n=8, caps=(colour, colour))
    kit.turned(p, [(length - 0.012, radius * 0.36), (length + 0.022, radius * 0.42)], stopper, origin=origin, axis=way, n=6)


def _spill(p):
    """What ran out of the slid bottles: along the second board, over its edge and across the floor."""
    z = BOARDS[1]
    _puddle(p, GREEN, (0.32, -0.06), ((-0.14, 0.02), (-0.1, -0.09), (0.03, -0.075), (0.14, -0.09), (0.15, 0.03), (-0.02, 0.06)),
            high=0.009, z=z - 0.002)
    kit.sweep(p, GREEN, [(0.32, -0.13, z), (0.32, -0.156, z - 0.012), (0.325, -0.16, z - 0.12), (0.33, -0.165, 0.3),
                         (0.33, -0.17, 0.01)], [0.02, 0.022, 0.012, 0.01, 0.018], n=6)
    _puddle(p, GREEN, (0.3, -0.27), ((-0.2, 0.03), (-0.13, -0.11), (0.02, -0.13), (0.17, -0.07), (0.16, 0.08), (0.04, 0.13),
                                     (-0.09, 0.1)), high=0.012)


def _floor_litter(p):
    """A bottle that survived, the stump of one that did not, and shards."""
    _lying(p, -0.2, -0.3, 0.0, 200, 0.062, 0.24, BROWN)
    _broken_flask(p, (0.17, -0.34))
    _shard(p, ((0.09, -0.33), (0.16, -0.41), (0.17, -0.31)), 0.03, WATER_GLASS)
    _shard(p, ((0.43, -0.29), (0.5, -0.24), (0.41, -0.2)), 0.024, GREEN_GLASS)


@piece("ChemShelf02")
def collapsed_shelf():
    """Chemical shelf, collapsed, 1.10 x 0.60 x 1.70. The same case to 1.70; the third board hangs from the left peg at z 0.98 down to the
    second board; its bottles have slid to the low end and lie there; spill over the edge to a pool, bottle and shards on the floor."""
    p = kit.Prop("ML_ChemShelf_02")
    _cabinet(p, 1.68)
    for z in (BOARDS[0], BOARDS[1], BOARDS[3]):
        _board(p, z)
    _cornice(p, 1.7)
    _bottom_row(p)
    _fallen_board(p, (-0.52, 0.0, 0.975), (0.3, 0.0, 0.568))
    kit.lib.rod(p, BRASS, (-0.52, -0.14, 1.03), (0.12, -0.146, 0.552), 0.007, n=4)          # its rail, torn loose at one end
    _lying(p, 0.26, -0.075, BOARDS[1], -8, 0.066, 0.22, GREEN_GLASS)
    _lying(p, 0.17, 0.07, BOARDS[1], 6, 0.052, 0.21, BROWN)
    _ware(p, JAR, 0.43, 0.06, BOARDS[1], 0.06, 0.2, GLASS, CORK, fluid=VIOLET)
    _ware(p, BOTTLE, -0.36, 0.0, BOARDS[1], 0.06, 0.24, GLASS, CORK, fluid=AMBER)
    _ware(p, JAR, -0.19, 0.0, BOARDS[1], 0.055, 0.12, PORCELAIN, BRASS)
    _books(p, -0.46, BOARDS[3], 4, lean=True)
    for x, shape, radius, height, colour in ((0.0, JAR, 0.07, 0.17, PORCELAIN), (0.19, BOTTLE, 0.055, 0.25, BROWN),
                                             (0.38, BOTTLE, 0.05, 0.2, GREEN_GLASS)):
        _ware(p, shape, x, 0.0, BOARDS[3], radius, height, colour, CORK)
    _spill(p)
    _floor_litter(p)
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
