"""Sensing gadgets (SG_): scanners, the medical scanner, trackers and their tags, scanner goggles.

Run:  blender --python art/scripts/gadget_sense.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

ORANGE, TRIM, GREY, LIME, RUBBER = "basket_orange", "office_dark", "metal_galv", "hi_vis", "rubber"
CYAN, GREEN, SCREEN, AMBER = "glow_cyan", "glow_green", "screen", "glow_amber"
WHITE, TEAL, GOLD, COPPER, LEATHER = "enamel_white", "trailer_teal", "gold", "copper", "leather_brown"
BLACK, DARK, GLASS, RED = "black", "metal_dark", "clear_glass", "glow_red"
BLUE = "truck_blue"
SCREEN_FLOOR = 0.0385           # m: the underside of the folding scanner's shut lid
UNDER = 0.14                    # m: the flat underside of the scanner's body

PIECES, piece = kit.lib.registry()


def _body(p):
    """The block of the scanner: a cut-corner shell between two rubber bumper rings, side panels and fins."""
    kit.prism(p, ORANGE, kit.chamfered(0.0, 0.178, 0.04, 0.038, 0.014), -0.055, 0.075, bevel=0.006, plane="y")
    outer, inner = kit.chamfered(0.0, 0.178, 0.047, 0.044, 0.018), kit.chamfered(0.0, 0.178, 0.037, 0.035, 0.012)
    for y in (-0.052, 0.054):
        kit.lib.frame(p, RUBBER, outer, inner, y, y + 0.015, plane="y")
    for side in (-1, 1):
        marks = [*kit.bar_marks(TRIM, -0.008, 0.0, 0.03, 0.028, 2, upright=True), kit.oblong(LIME, 0.02, 0.0, 0.01, 0.028)]
        kit.slab(p, GREY, (side * 0.0425, 0.009, 0.178), (0, side, 0), (0, 0, 1), kit.oblong(GREY, 0, 0, 0.064, 0.042, 0.008)[1], marks,
                 depth=0.005)
    kit.fins(p, TRIM, (0.0, -0.028, 0.2185), (0.0, 0.014, 0.0), 4, (0.046, 0.006, 0.009))


def _dish(p):
    """The eight-sided dish on its neck, with the glowing pip held in front of it on three struts."""
    ahead = (0, -1, 0)
    kit.turned(p, [(0.0, 0.026), (0.018, 0.023), (0.03, 0.015)], [TRIM, GREY], origin=(0, -0.05, 0.178), axis=ahead, n=8)
    bowl = [(0.0, 0.019), (0.008, 0.035), (0.022, 0.05), (0.032, 0.05), (0.032, 0.043), (0.02, 0.029), (0.015, 0.013)]
    kit.turned(p, bowl, [TRIM, ORANGE, LIME, LIME, GREY, GREY], origin=(0, -0.072, 0.178), axis=ahead, n=8, phase=pi / 8,
               caps=(TRIM, TRIM))
    for k in range(3):
        angle = pi / 2 + 2 * pi * k / 3
        rim = (0.045 * cos(angle), -0.101, 0.178 + 0.045 * sin(angle))
        kit.lib.rod(p, GREY, rim, (0.003 * cos(angle), -0.128, 0.178 + 0.003 * sin(angle)), 0.0035, n=4)
    kit.ball(p, CYAN, (0, -0.129, 0.178), 0.012, n=6, axis=ahead)


def _screen(p):
    """The screen on the back, tilted up to the user, on its wedge."""
    kit.prism(p, TRIM, [(0.05, 0.204), (0.07, 0.162), (0.093, 0.189), (0.072, 0.222), (0.05, 0.222)], -0.03, 0.03, plane="x")
    marks = [kit.oblong(SCREEN, 0.0, 0.006, 0.064, 0.036, 0.004), kit.wave_mark(CYAN, 0.0, 0.004, 0.054, 0.026, 0.004),
             kit.oblong(LIME, -0.016, -0.021, 0.018, 0.008), kit.oblong(ORANGE, 0.016, -0.021, 0.018, 0.008)]
    kit.slab(p, TRIM, (0.0, 0.083, 0.222), (-1, 0, 0), (0, -0.8, 0.6), kit.oblong(TRIM, 0, 0, 0.08, 0.06, 0.009)[1], marks, depth=0.016)
    kit.turned(p, [(0.21, 0.008), (0.232, 0.008), (0.234, 0.0045), (0.25, 0.004)], [TRIM, TRIM, RUBBER], origin=(0.027, 0.036, 0), n=6)


def _handle(p):
    """Grip, the cell in its foot, the guard and the trigger, which slides back."""
    kit.case(p, TRIM, (-0.032, -0.028, 0.0), (0.032, 0.076, 0.046), 0.01)
    kit.grip(p, RUBBER, (0.0, 0.013, 0.152), (0.0, 0.035, 0.04), 0.032, 0.04, ridges=3)
    kit.chip(p, LIME, (-0.012, -0.033, 0.012), (0.012, -0.024, 0.034), 0.004, plane="y")
    for side in (-1, 1):
        kit.slab(p, RUBBER, (side * 0.0335, 0.024, 0.023), (0, side, 0), (0, 0, 1), kit.oblong(RUBBER, 0, 0, 0.056, 0.028)[1],
                 [kit.oblong(GREEN, 0.0, 0.0, 0.04, 0.014)], depth=0.004)
    kit.trigger_guard(p, TRIM, (0, -0.049, 0.146), (0, 0.018, 0.097))
    top = UNDER + kit.SEAT
    blade = [(-0.033, top), (-0.019, top), (-0.022, 0.127), (-0.019, 0.111), (-0.026, 0.111), (-0.031, 0.126)]
    with p.part("Trigger", pivot=(0.0, -0.026, UNDER), kind="slide", axis="y", limit=0.005):
        kit.prism(p, LIME, blade, -0.005, 0.005, bevel=0.0015, plane="x")


@piece("Scanner01")
def pistol_scanner():
    """Pistol-grip scanner, 0.10 x 0.24 x 0.25. Cell foot 0.064 x 0.104 x 0.046 on the floor; raked grip 0.032 x 0.04 up into the body;
    body 0.08 x 0.13 x 0.076 (z 0.14-0.216); dish r 0.05 in front with the pip at y -0.13; screen 0.08 x 0.06 tilted on the back; trigger
    under the body 0.02 ahead of the grip, inside its guard."""
    p = kit.Prop("SG_Scanner_01")
    _body(p)
    _dish(p)
    _screen(p)
    _handle(p)
    p.emit("light", "Sensor", pos=(0.0, -0.13, 0.178), colour="cool", range=0.6, intensity=0.5, flicker=False, when="on", shape="point")
    return p


# ---- shared by the pieces below ---------------------------------------------------------------------------------------------------

def _face_up(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks up."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, 1, 0), outline, marks, depth)


def _face_down(p, colour, centre, outline, marks=(), depth=0.003):
    """A painted plate inside a shut lid; its second axis is up on the screen once the lid is open."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, -1, 0), outline, marks, depth)


def _face_front(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the front."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, 0, 1), outline, marks, depth)


def _knuckle(p, centre, radius, width, colour=GREY):
    """One barrel of a hinge that runs along X."""
    kit.disc(p, colour, centre, radius, width, axis=(1, 0, 0), n=6)


# ---- folding scanner ----------------------------------------------------------------------------------------------------------------

def _folder_case(p):
    """Lower case with the nine keys, the dial, the status strip, side vent and cell window, and the fixed hinge barrels."""
    kit.case(p, ORANGE, (-0.055, -0.052, 0.0), (0.055, 0.05, 0.034), 0.012, bumper=RUBBER, proud=0.004)
    _face_up(p, TRIM, (0.0, -0.002, 0.0348), kit.oblong(TRIM, 0, 0, 0.09, 0.086, 0.01)[1],
             [kit.oblong(GREEN, 0.0, 0.034, 0.066, 0.007)])
    for column in range(3):
        for row in range(3):
            x, y = -0.032 + column * 0.015, -0.034 + row * 0.015
            kit.block(p, LIME if (column, row) == (2, 0) else GREY, (x - 0.0055, y - 0.0055, 0.0335), (x + 0.0055, y + 0.0055, 0.0368))
    kit.turned(p, [(0.034, 0.0135), (0.037, 0.012)], RUBBER, origin=(0.026, -0.019, 0.0), n=8)
    kit.chip(p, LIME, (0.0245, -0.0305, 0.0362), (0.0275, -0.018, 0.0378), 0.001)
    kit.slab(p, GREY, (-0.0565, 0.0, 0.017), (0, -1, 0), (0, 0, 1), kit.oblong(GREY, 0, 0, 0.056, 0.022, 0.004)[1],
             kit.bar_marks(BLACK, 0.0, 0.0, 0.044, 0.014, 3, upright=True), depth=0.005)
    kit.slab(p, TRIM, (0.0565, 0.0, 0.017), (0, 1, 0), (0, 0, 1), kit.oblong(TRIM, 0, 0, 0.056, 0.022, 0.004)[1],
             [kit.oblong(CYAN, 0.0, 0.0, 0.04, 0.01)], depth=0.005)
    _face_front(p, TRIM, (0.0, -0.0535, 0.018), kit.oblong(TRIM, 0, 0, 0.06, 0.02, 0.005)[1],
                [kit.dot_mark(BLACK, -0.014, 0.0, 0.0055, 6)])
    for side in (-1, 1):
        kit.chip(p, TRIM, (side * 0.036 - 0.011, 0.046, 0.024), (side * 0.036 + 0.011, 0.0535, 0.042), 0.002, plane="x")
        _knuckle(p, (side * 0.036, 0.052, 0.042), 0.0065, 0.024)


def _folder_lid(p):
    """The lid: screen inside, stripe outside and the two sensor eyes past its free edge."""
    with p.part("Lid", pivot=(0.0, 0.052, 0.042), kind="hinge", axis="x", limit=-118, rest=-118):
        _knuckle(p, (0.0, 0.052, 0.042), 0.0065, 0.047, TRIM)
        kit.block(p, ORANGE, (-0.052, -0.062, SCREEN_FLOOR), (0.052, 0.049, 0.05), cut=0.01)
        marks = [kit.oblong(SCREEN, 0.0, 0.0, 0.08, 0.074, 0.006), *kit.ring_marks(GREEN, SCREEN, -0.016, 0.01, 0.019, 0.003, n=8),
                 kit.dot_mark(LIME, -0.012, 0.015, 0.004, 6), kit.wave_mark(CYAN, 0.0, -0.021, 0.066, 0.018, 0.004),
                 *kit.bar_marks(CYAN, 0.021, 0.012, 0.024, 0.024, 2)]
        _face_down(p, TRIM, (0.0, -0.006, 0.037), kit.oblong(TRIM, 0, 0, 0.092, 0.088, 0.008)[1], marks)
        _face_up(p, TRIM, (0.0, -0.006, 0.0512), kit.oblong(TRIM, 0, 0, 0.076, 0.064, 0.012)[1],
                 kit.bar_marks(LIME, 0.0, 0.0, 0.056, 0.036, 2, share=0.4), depth=0.003)
        for side in (-1, 1):
            x = side * 0.031
            kit.turned(p, [(0.035, 0.0135), (0.043, 0.0145), (0.058, 0.0105)], [LIME, TRIM],
                       origin=(x, -0.0715, 0.0), n=8, caps=(BLACK, ORANGE))
            kit.turned(p, [(0.03, 0.003), (0.033, 0.008), (0.036, 0.007)], CYAN, origin=(x, -0.0715, 0.0), n=6)


@piece("Scanner02")
def folding_scanner():
    """Folding scanner, 0.12 x 0.17 x 0.15 open. Lower case 0.11 x 0.10 x 0.034 with rubber corners, nine keys and a dial on top;
    hinge barrels across the back; lid with the screen inside and two round sensor eyes past its free edge, open 118 degrees."""
    p = kit.Prop("SG_Scanner_02")
    _folder_case(p)
    _folder_lid(p)
    p.emit("light", "Screen", pos=(0.0, 0.06, 0.1), colour="cool", range=0.5, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- hoop wand ----------------------------------------------------------------------------------------------------------------------

HOOP_Z, HOOP_R = 0.35, 0.068


def _hoop_point(degrees, radius=HOOP_R, y=0.0):
    a = degrees * pi / 180
    return (radius * cos(a), y, HOOP_Z + radius * sin(a))


def _wand_hoop(p):
    """The hoop, open at the top, with a ball on each tip and six lit pips on the inside."""
    path = [_hoop_point(120 + 30 * i) for i in range(11)]
    kit.sweep(p, WHITE, path, 0.012, n=8)
    for degrees in (120, 420):
        kit.ball(p, TEAL, _hoop_point(degrees), 0.0148, n=5)
    for degrees in (150, 190, 232, 308, 350, 390):
        kit.turned(p, [(-0.007, 0.002), (0.0, 0.0075), (0.007, 0.002)], CYAN,
                   origin=_hoop_point(degrees, HOOP_R - 0.0112), axis=(0, 1, 0), n=6)
    for degrees in (170, 370):
        kit.sweep(p, TEAL, [_hoop_point(degrees - 8), _hoop_point(degrees + 8)], 0.0134, n=6)
    kit.turned(p, [(0.262, 0.0105), (0.272, 0.017), (0.29, 0.016)], [TEAL, TEAL], n=10)


def _wand_readout(p):
    """The small readout on the neck, with its vent behind."""
    kit.block(p, WHITE, (-0.03, -0.014, 0.172), (0.03, 0.012, 0.232), cut=0.009)
    marks = [kit.oblong(SCREEN, 0.0, 0.004, 0.042, 0.036, 0.004), kit.wave_mark(CYAN, 0.0, 0.009, 0.036, 0.018, 0.003),
             kit.oblong(GREEN, -0.009, -0.008, 0.014, 0.005), kit.oblong(WHITE, 0.01, -0.008, 0.01, 0.005)]
    _face_front(p, TEAL, (0.0, -0.0155, 0.202), kit.oblong(TEAL, 0, 0, 0.05, 0.05, 0.008)[1], marks)
    kit.slab(p, TEAL, (0.0, 0.0135, 0.202), (-1, 0, 0), (0, 0, 1), kit.oblong(TEAL, 0, 0, 0.038, 0.038, 0.007)[1],
             kit.bar_marks(TRIM, 0.0, 0.0, 0.028, 0.024, 3), depth=0.004)


@piece("Scanner03")
def hoop_wand():
    """Hoop wand, 0.16 x 0.05 x 0.42. Oval foot; grip 0.038 thick with a ribbed teal sleeve and a button; slim neck through a readout;
    a hoop r 0.068, open at the top, with six lit pips inside it."""
    p = kit.Prop("SG_Scanner_03")
    kit.turned(p, [(0.0, 0.043), (0.008, 0.045), (0.014, 0.042), (0.022, 0.024)], [TEAL, TEAL, WHITE], n=12, squash=0.6)
    kit.turned(p, [(0.018, 0.015), (0.034, 0.018), (0.128, 0.019), (0.146, 0.013), (0.156, 0.011)], WHITE, n=10)
    sleeve = [(0.038 + 0.021 * i, 0.0208 if i % 2 else 0.0192) for i in range(5)]
    kit.turned(p, sleeve, TEAL, n=10)
    kit.chip(p, LIME, (-0.007, -0.0225, 0.127), (0.007, -0.015, 0.141), 0.003, plane="y")
    kit.turned(p, [(0.15, 0.0095), (0.268, 0.0085)], GREY, n=8)
    _wand_readout(p)
    _wand_hoop(p)
    p.emit("light", "Pips", pos=(0.0, 0.0, HOOP_Z), colour="cool", range=0.6, intensity=0.5, flicker=False, when="on", shape="point")
    return p


# ---- medical scanner ------------------------------------------------------------------------------------------------------------------

def _bio_shell(p):
    """The palm shell: a slanted front with the heart trace, a groove on top between two cheeks, sides and back."""
    side = [(-0.052, 0.0), (0.048, 0.0), (0.056, 0.012), (0.056, 0.028), (0.044, 0.04), (-0.028, 0.04), (-0.059, 0.016), (-0.059, 0.008)]
    kit.prism(p, WHITE, side, -0.041, 0.041, bevel=0.006, plane="x")
    for x in (-0.027, 0.027):
        cheek = [(-0.022, 0.038), (0.046, 0.038), (0.038, 0.051), (-0.012, 0.051)]
        kit.prism(p, WHITE, cheek, x - 0.009, x + 0.009, bevel=0.003, plane="x")
    up = (0.0, 0.031, 0.024)
    marks = [kit.oblong(SCREEN, 0.0, 0.0, 0.06, 0.028, 0.004), kit.wave_mark(RED, -0.005, 0.0, 0.044, 0.022, 0.0035),
             kit.dot_mark(CYAN, 0.023, 0.007, 0.0035)]
    kit.slab(p, TEAL, (0.0, -0.0448, 0.0292), (1, 0, 0), up, kit.oblong(TEAL, 0, 0, 0.068, 0.031, 0.005)[1], marks, depth=0.005)
    for x in (-1, 1):
        kit.slab(p, TEAL, (x * 0.0425, 0.004, 0.02), (0, x, 0), (0, 0, 1), kit.oblong(TEAL, 0, 0, 0.078, 0.014, 0.004)[1], depth=0.004)
    kit.slab(p, GREY, (0.0, 0.0572, 0.019), (-1, 0, 0), (0, 0, 1), kit.oblong(GREY, 0, 0, 0.05, 0.018, 0.004)[1],
             kit.bar_marks(TRIM, 0.0, 0.0, 0.038, 0.01, 4, upright=True), depth=0.004)


def _bio_strap(p):
    """The band the hand slips under, anchored in the shell's sides."""
    arch = [(-0.047, 0.012), (-0.045, 0.06), (-0.028, 0.074), (0.028, 0.074), (0.045, 0.06), (0.047, 0.012),
            (0.039, 0.012), (0.038, 0.057), (0.025, 0.067), (-0.025, 0.067), (-0.038, 0.057), (-0.039, 0.012)]
    kit.prism(p, TEAL, arch, -0.002, 0.026, bevel=0.0015, plane="y")
    for x in (-1, 1):
        kit.chip(p, GREY, (x * 0.046 - 0.003, 0.001, 0.016), (x * 0.046 + 0.003, 0.023, 0.03), 0.003, plane="x")


def _bio_probe(p):
    """The barrel probe in the groove, its lens lit; it draws out to the front."""
    with p.part("Probe", pivot=(0.0, 0.0, 0.051), kind="slide", axis="y", limit=-0.035):
        ahead = (0, -1, 0)
        body = [(-0.048, 0.01), (-0.043, 0.0125), (0.03, 0.0125), (0.033, 0.0145), (0.047, 0.0145), (0.051, 0.012)]
        kit.turned(p, body, [WHITE, WHITE, TEAL, TEAL, GREY], origin=(0.0, 0.0, 0.0524), axis=ahead, n=12, caps=(TEAL, GREY))
        kit.ball(p, CYAN, (0.0, -0.051, 0.0524), 0.009, n=8, squash=0.65, axis=ahead)
        kit.chip(p, LIME, (-0.004, -0.026, 0.063), (0.004, -0.012, 0.067), 0.0015)


@piece("BioScanner01")
def medical_scanner():
    """Medical scanner, 0.09 x 0.12 x 0.07. Palm shell 0.082 x 0.115 x 0.04 with a slanted screen (heart trace) in front; two cheeks on
    top make the groove the probe (r 0.0125, lit lens) lies in and draws out of; a hand strap arches over both."""
    p = kit.Prop("SG_BioScanner_01")
    _bio_shell(p)
    _bio_probe(p)
    _bio_strap(p)
    p.emit("light", "Lens", pos=(0.0, -0.056, 0.053), colour="cool", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- two-handed tracker ----------------------------------------------------------------------------------------------------------------

DIAL_Z = 0.103


def _sweep_screen(p):
    """The round screen: range rings, cross lines, the sweep and two returns."""
    wedge = [(0.0, 0.0)] + [(0.058 * cos(a * pi / 180), 0.058 * sin(a * pi / 180)) for a in (30, 60, 90)]
    marks = [*kit.ring_marks(GREEN, SCREEN, 0.0, 0.0, 0.062, 0.0045, n=12), ("glow_green", wedge),
             *kit.ring_marks(GREEN, SCREEN, 0.0, 0.0, 0.034, 0.005, n=12), kit.oblong(GREEN, -0.045, 0.0, 0.018, 0.0036),
             kit.oblong(GREEN, 0.0, -0.045, 0.0036, 0.018), kit.dot_mark(AMBER, -0.022, 0.028, 0.0065, 6),
             kit.dot_mark(AMBER, 0.026, -0.02, 0.0045, 6)]
    _face_front(p, SCREEN, (0.0, -0.0335, DIAL_Z), kit.circle(16, 0.072), marks, depth=0.006)
    kit.ring_solid(p, [RUBBER], (0.0, 0.0, DIAL_Z), (0, -1, 0), [(0.026, 0.068), (0.04, 0.07), (0.04, 0.079), (0.026, 0.084)], n=16)


def _yoke(p, side):
    """One upright grip with its foot, its thumb button and the two arms to the body."""
    x = side * 0.14
    kit.grip(p, RUBBER, (x, 0.0, 0.14), (x, 0.0, 0.024), 0.032, 0.036, ridges=2)
    kit.chip(p, TRIM, (x - 0.021, -0.024, 0.0), (x + 0.021, 0.024, 0.028), 0.008)
    kit.chip(p, TRIM, (x - 0.02, -0.023, 0.136), (x + 0.02, 0.023, 0.156), 0.008)
    kit.turned(p, [(0.154, 0.0075), (0.163, 0.006)], LIME if side > 0 else ORANGE, origin=(x, -0.006, 0.0), n=6)
    for start, end in ((0.15, 0.146), (0.05, 0.022)):
        kit.sweep(p, ORANGE, [(side * 0.064, 0.0, start), (side * 0.1, 0.0, end), (side * 0.124, 0.0, end)], 0.01, n=4)


def _fan_aerial(p):
    """The fan of ribs on top."""
    foot = (0.0, 0.176)
    rim = [(0.064 * cos(a * pi / 180), foot[1] + 0.064 * sin(a * pi / 180)) for a in (40, 73, 107, 140)]
    kit.prism(p, GREY, [(-0.014, foot[1]), (0.014, foot[1])] + rim, -0.003, 0.003, plane="y")
    for x, z in rim:
        kit.lib.rod(p, TRIM, (0.0, 0.0, foot[1]), (x, 0.0, z), 0.0058, n=4)
        kit.chip(p, LIME, (x - 0.006, -0.006, z - 0.006), (x + 0.006, 0.006, z + 0.006), 0.003, plane="y")
    kit.case(p, TRIM, (-0.022, -0.014, 0.178), (0.022, 0.014, 0.198), 0.006)


@piece("Tracker01")
def two_handed_tracker():
    """Two-handed tracker, 0.32 x 0.09 x 0.24. Round body r 0.086 with the sweep screen in front and a cell pack behind; two upright
    grips at x +-0.14 on arms, standing on their feet, thumb buttons on top; fan aerial above."""
    p = kit.Prop("SG_Tracker_01")
    profile = [(-0.028, 0.07), (-0.016, 0.085), (0.022, 0.085), (0.03, 0.078)]
    kit.turned(p, profile, [ORANGE, ORANGE, ORANGE], origin=(0.0, 0.0, DIAL_Z), axis=(0, -1, 0), n=16, caps=(TRIM, TRIM))
    _sweep_screen(p)
    kit.case(p, TRIM, (-0.045, 0.022, DIAL_Z - 0.045), (0.045, 0.05, DIAL_Z + 0.04), 0.01)
    kit.slab(p, GREY, (0.0, 0.0515, DIAL_Z), (-1, 0, 0), (0, 0, 1), kit.oblong(GREY, 0, 0, 0.064, 0.062, 0.008)[1],
             [*kit.bar_marks(BLACK, 0.0, 0.012, 0.048, 0.028, 3), kit.oblong(GREEN, 0.0, -0.019, 0.042, 0.009)], depth=0.004)
    kit.chip(p, LIME, (-0.012, 0.046, DIAL_Z + 0.033), (0.012, 0.055, DIAL_Z + 0.047), 0.003, plane="x")
    for side in (-1, 1):
        _yoke(p, side)
    _fan_aerial(p)
    p.emit("light", "Screen", pos=(0.0, -0.045, DIAL_Z), colour="cool", range=0.5, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- pointer tracker ----------------------------------------------------------------------------------------------------------------

EYE_Y = -0.002                  # m: the middle of the pointer's bowl


def _ticks():
    """Twelve degree ticks and the north mark on the dial."""
    out = []
    for k in (0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11):
        a = 2 * pi * k / 12
        u, v = (cos(a), sin(a)), (-sin(a), cos(a))
        inner = 0.022 if k % 3 == 0 else 0.0255
        out.append(("paper", [(u[0] * r + v[0] * w, u[1] * r + v[1] * w)
                            for r, w in ((inner, -0.0009), (0.0295, -0.0009), (0.0295, 0.0009), (inner, 0.0009))]))
    out.append((LIME, [(-0.0045, 0.019), (0.0045, 0.019), (0.0, 0.029)]))
    return out


def _bowl(p):
    """Brass bowl wound with copper, degree ring, dial, needle post, side crown and the fixed half of the hinge."""
    at = (0.0, EYE_Y, 0.0)
    kit.turned(p, [(0.0, 0.031), (0.007, 0.0365), (0.027, 0.042), (0.037, 0.042)], [DARK, GOLD, GOLD], origin=at, n=14)
    kit.coil(p, COPPER, (0.0, EYE_Y), (0.0374, 0.042), (0.011, 0.025), 2, 0.0026, per_turn=14)
    kit.ring_solid(p, [DARK], at, (0, 0, 1), [(0.035, 0.0305), (0.04, 0.0305), (0.04, 0.0415), (0.035, 0.0415)], n=14)
    _face_up(p, "navy", (0.0, EYE_Y, 0.0385), kit.circle(14, 0.031), _ticks(), depth=0.004)
    kit.turned(p, [(0.037, 0.0035), (0.0445, 0.0018)], GREY, origin=at, n=6)
    kit.disc(p, COPPER, (0.045, EYE_Y, 0.021), 0.0095, 0.012, axis=(1, 0, 0), n=8, bevel=0.002)
    kit.chip(p, GOLD, (-0.0168, 0.033, 0.026), (0.0168, 0.041, 0.038), 0.002, plane="x")
    for x in (-0.0115, 0.0115):
        _knuckle(p, (x, 0.04, 0.039), 0.0042, 0.009, GOLD)


def _pointer(p):
    """The arrow on its needle, which spins."""
    with p.part("Arrow", pivot=(0.0, EYE_Y, 0.046), kind="spin", axis="z", limit=360):
        head = [(0.0, -0.0235), (0.009, -0.008), (0.0028, -0.009), (0.0022, 0.014), (-0.0022, 0.014), (-0.0028, -0.009), (-0.009, -0.008)]
        kit.prism(p, RED, [(x, y + EYE_Y) for x, y in head], 0.045, 0.048, plane="z")
        kit.prism(p, DARK, [(x, y + EYE_Y) for x, y in ((-0.006, 0.013), (0.006, 0.013), (0.006, 0.022), (-0.006, 0.022))],
                  0.0448, 0.0482)
        kit.turned(p, [(0.0442, 0.0042), (0.05, 0.0032)], COPPER, origin=(0.0, EYE_Y, 0.0), n=8)


def _pointer_lid(p):
    """The domed brass lid with a mirror inside, standing open."""
    with p.part("Lid", pivot=(0.0, 0.04, 0.039), kind="hinge", axis="x", limit=-90, rest=-90):
        _knuckle(p, (0.0, 0.04, 0.039), 0.0042, 0.0136, DARK)
        kit.chip(p, GOLD, (-0.006, 0.03, 0.0409), (0.006, 0.041, 0.046), 0.0015, plane="x")
        section = [(0.061, 0.005), (0.06, 0.024), (0.053, 0.0315), (0.0405, 0.033), (0.0405, 0.037), (0.053, 0.0355), (0.06, 0.028),
                   (0.0645, 0.005)]
        kit.ring_solid(p, [GOLD], (0.0, EYE_Y, 0.0), (0, 0, 1), section, n=14)
        sight = [*kit.ring_marks(GOLD, "navy", 0.0, 0.0, 0.019, 0.003, n=10), kit.dot_mark(GOLD, 0.0, 0.0, 0.004, 6),
                 *(kit.oblong("paper", x, z, 0.003, 0.003) for x, z in ((0.0, 0.0095), (0.0095, 0.0), (0.0, -0.0095), (-0.0095, 0.0)))]
        kit.slab(p, GREY, (0.0, EYE_Y, 0.0573), (1, 0, 0), (0, -1, 0), kit.circle(14, 0.025), sight, depth=0.003)
        kit.turned(p, [(0.062, 0.013), (0.067, 0.009)], COPPER, origin=(0.0, EYE_Y, 0.0), n=10)


@piece("Tracker02")
def pointer_tracker():
    """Pointer tracker, 0.10 x 0.10 x 0.11. Brass bowl r 0.042 wound with copper wire, degree ring and dial, arrow on a needle under a
    glass dome, crown on the side, domed lid hinged at the back and standing open."""
    p = kit.Prop("SG_Tracker_02")
    _bowl(p)
    _pointer(p)
    kit.turned(p, [(0.039, 0.0312), (0.046, 0.029), (0.053, 0.021), (0.0565, 0.007)], GLASS, origin=(0.0, EYE_Y, 0.0), n=12)
    _pointer_lid(p)
    p.emit("light", "Arrow", pos=(0.0, EYE_Y, 0.047), colour="warm", range=0.3, intensity=0.3, flicker=False, when="on", shape="point")
    return p


# ---- tags and their case ------------------------------------------------------------------------------------------------------------

TAG_X = (-0.066, -0.022, 0.022, 0.066)
TAG_Y = -0.003


def _tag(p, x):
    """One limpet tag in its well: a domed body on three hooked legs, with a lit eye."""
    kit.turned(p, [(0.023, 0.013), (0.031, 0.0155), (0.041, 0.0125), (0.047, 0.0065)], [DARK, GREY, LIME], origin=(x, TAG_Y, 0.0), n=8)
    kit.ball(p, RED, (x, TAG_Y, 0.0475), 0.0052, n=6)
    for degrees in (90, 210, 330):
        c, s = cos(degrees * pi / 180), sin(degrees * pi / 180)
        path = [(x + c * r, TAG_Y + s * r, z) for r, z in ((0.011, 0.034), (0.02, 0.0425), (0.0235, 0.037))]
        kit.sweep(p, LIME, path, (0.0032, 0.0028, 0.0018), n=4)


def _tag_base(p):
    """The case: tray, deck with four wells, corner bumpers, latch and hinge."""
    kit.block(p, TRIM, (-0.097, -0.052, 0.0), (0.097, 0.046, 0.024), cut=0.012)
    wells = [(None, kit.circle(10, 0.019, x, 0.0)) for x in TAG_X]
    _face_up(p, BLUE, (0.0, TAG_Y, 0.036), kit.oblong(BLUE, 0, 0, 0.19, 0.094, 0.011)[1], wells, depth=0.013)
    for x in (-0.092, 0.092):
        for y in (-0.047, 0.041):
            kit.chip(p, RUBBER, (x - 0.01, y - 0.01, 0.0), (x + 0.01, y + 0.01, 0.022), 0.005)
    kit.chip(p, LIME, (-0.014, -0.058, 0.01), (0.014, -0.05, 0.028), 0.004, plane="y")
    for x in (-0.065, 0.065):
        kit.chip(p, TRIM, (x - 0.011, 0.042, 0.018), (x + 0.011, 0.053, 0.039), 0.002, plane="x")
        _knuckle(p, (x, 0.05, 0.039), 0.0055, 0.024)
    _knuckle(p, (0.0, 0.05, 0.039), 0.003, 0.13)


def _map_marks():
    """The map on the lid's screen: two stretches of land, a grid, the tags' places."""
    land = [(-0.075, -0.026), (-0.04, -0.031), (-0.012, -0.012), (-0.022, 0.014), (-0.052, 0.022), (-0.076, 0.006)]
    other = [(0.014, -0.004), (0.046, -0.024), (0.074, -0.01), (0.068, 0.026), (0.03, 0.028)]
    marks = [kit.oblong(SCREEN, 0.0, 0.0, 0.162, 0.066, 0.006), ("fabric_green", land), ("fabric_green", other)]
    marks += [kit.oblong(TEAL, x, -0.001, 0.005, 0.005) for x in (-0.006, 0.002, 0.01)]
    marks += kit.ring_marks("paper", "fabric_green", 0.056, 0.01, 0.0105, 0.002, n=10)
    marks += [kit.dot_mark(RED, u, v, 0.0045, 8) for u, v in ((-0.048, -0.004), (-0.002, 0.02), (0.04, -0.01), (0.056, 0.01))]
    return marks


def _tag_lid(p):
    """The lid: walls, top, the map inside and two stripes outside."""
    with p.part("Lid", pivot=(0.0, 0.05, 0.039), kind="hinge", axis="x", limit=-105, rest=-105):
        for x in (-0.03, 0.03):
            _knuckle(p, (x, 0.05, 0.039), 0.0055, 0.03, TRIM)
            kit.chip(p, BLUE, (x - 0.012, 0.04, 0.04), (x + 0.012, 0.05, 0.052), 0.002, plane="x")
        outer = kit.chamfered(0.0, -0.004, 0.0955, 0.047, 0.012)
        inner = kit.chamfered(0.0, -0.004, 0.089, 0.04, 0.008)
        kit.lib.frame(p, BLUE, outer, inner, 0.0375, 0.057, plane="z")
        kit.prism(p, BLUE, kit.chamfered(0.0, -0.004, 0.097, 0.048, 0.012), 0.055, 0.063, bevel=0.002)
        _face_down(p, TRIM, (0.0, -0.004, 0.0535), kit.oblong(TRIM, 0, 0, 0.17, 0.074, 0.006)[1], _map_marks())
        for x in (-0.052, 0.052):
            kit.chip(p, LIME, (x - 0.012, -0.046, 0.062), (x + 0.012, 0.038, 0.0655), 0.004)


@piece("TrackerTags01")
def tag_case():
    """Tag case, 0.20 x 0.15 x 0.13 open. Tray and deck 0.19 x 0.10 with four wells, a limpet tag in each (three legs, lit eye); latch in
    front; lid with a map screen inside, open 105 degrees."""
    p = kit.Prop("SG_TrackerTags_01")
    _tag_base(p)
    for x in TAG_X:
        _tag(p, x)
    _tag_lid(p)
    p.emit("light", "Map", pos=(0.0, 0.05, 0.09), colour="cool", range=0.5, intensity=0.3, flicker=False, when="on", shape="point")
    return p


# ---- scanner goggles ------------------------------------------------------------------------------------------------------------------

LENS_Z = 0.0396                 # m: the middle of both lens tubes; the big rim's flat rests on the floor
BIG_X, SMALL_X = -0.04, 0.042
BAND_PATH = [(-0.07, -0.04, 0.04), (-0.081, 0.0, 0.031), (-0.072, 0.045, 0.019), (-0.044, 0.075, 0.012), (0.0, 0.086, 0.012),
             (0.044, 0.075, 0.012), (0.072, 0.045, 0.019), (0.08, 0.0, 0.031), (0.067, -0.04, 0.04)]


def _strap(p, colour, path, thick, tall):
    """A flat band standing on edge along a path."""
    points = [Vector(q) for q in path]
    rings = []
    for i, here in enumerate(points):
        along = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        side = Vector((-along.y, along.x, 0.0)).normalized() * (thick / 2)
        up = Vector((0.0, 0.0, tall / 2))
        rings.append([here + side - up, here + side + up, here - side + up, here - side - up])
    kit.loft(p, rings, colour)


def _lens_tube(p, x, profile, colours, ring, lens):
    """One lens tube pointing to the front: the body, the lit ring deep in it and the glass over that."""
    ahead = (0, -1, 0)
    origin = (x, -0.028, LENS_Z)
    end = profile[-1][0]
    kit.turned(p, profile, colours, origin=origin, axis=ahead, n=12, phase=pi / 12, caps=(BLACK, "navy"))
    kit.torus(p, ring, (x, -0.028 - end, LENS_Z), lens * 0.55, 0.0022, axis=ahead, n=7, m=4)
    kit.turned(p, [(end - 0.002, lens), (end + 0.003, lens * 0.82), (end + 0.0065, lens * 0.45)], "clear_cyan", origin=origin,
               axis=ahead, n=12,
               phase=pi / 12)


def _goggle_tubes(p):
    """The wide tube with its side dial and the long tube wound with copper, joined by a bridge."""
    wide = [(0.0, 0.034), (0.014, 0.037), (0.018, 0.031), (0.046, 0.033), (0.05, 0.041), (0.064, 0.041)]
    _lens_tube(p, BIG_X, wide, [LEATHER, LEATHER, COPPER, GOLD, GOLD], CYAN, 0.033)
    long = [(0.0, 0.029), (0.014, 0.031), (0.017, 0.025), (0.058, 0.026), (0.06, 0.033), (0.072, 0.033)]
    _lens_tube(p, SMALL_X, long, [LEATHER, LEATHER, DARK, GOLD, GOLD], AMBER, 0.026)
    for y in (-0.057, -0.072):
        kit.torus(p, COPPER, (SMALL_X, y, LENS_Z), 0.027, 0.0035, axis=(0, 1, 0), n=10, m=4)
    kit.chip(p, DARK, (-0.011, -0.056, 0.04), (0.022, -0.04, 0.052), 0.004, plane="y")
    kit.disc(p, DARK, (BIG_X - 0.04, -0.055, LENS_Z), 0.014, 0.018, axis=(1, 0, 0), n=10, bevel=0.003)
    kit.disc(p, GOLD, (BIG_X - 0.049, -0.055, LENS_Z), 0.007, 0.004, axis=(1, 0, 0), n=8)


def _goggle_band(p):
    """The leather band, closed at the back with a buckle."""
    _strap(p, LEATHER, BAND_PATH, 0.006, 0.024)
    kit.lib.frame(p, GOLD, kit.chamfered(0.0, 0.0135, 0.016, 0.0135, 0.004), kit.chamfered(0.0, 0.0135, 0.008, 0.007, 0.002), 0.082,
                  0.092, plane="y")
    for x in (-0.066, 0.064):
        kit.disc(p, GOLD, (x, -0.036, 0.04), 0.009, 0.013, axis=(1, 0, 0), n=6)


def _goggle_filter(p):
    """The amber filter on the long tube, which flips up."""
    pivot = (SMALL_X, -0.098, 0.078)
    kit.chip(p, DARK, (SMALL_X - 0.014, -0.099, 0.069), (SMALL_X - 0.007, -0.09, 0.081), 0.002, plane="x")
    kit.chip(p, DARK, (SMALL_X + 0.007, -0.099, 0.069), (SMALL_X + 0.014, -0.09, 0.081), 0.002, plane="x")
    with p.part("Filter", pivot=pivot, kind="hinge", axis="x", limit=-110):
        _knuckle(p, pivot, 0.0042, 0.0148, GOLD)
        kit.sweep(p, GOLD, [pivot, (SMALL_X, -0.114, 0.075), (SMALL_X, -0.114, 0.066)], 0.0032, n=4)
        kit.torus(p, GOLD, (SMALL_X, -0.114, LENS_Z), 0.028, 0.0038, axis=(0, 1, 0), n=9, m=4)
        kit.disc(p, "clear_violet", (SMALL_X, -0.114, LENS_Z), 0.027, 0.004, axis=(0, 1, 0), n=10)


@piece("Goggles01")
def scanner_goggles():
    """Scanner goggles, 0.17 x 0.19 x 0.09. A wide lens tube r 0.041 with a side dial, a long narrow one wound with copper, a bridge,
    an amber filter hinged over the long one, and a leather band round to a buckle at the back, lying on the floor."""
    p = kit.Prop("SG_Goggles_01")
    _goggle_tubes(p)
    _goggle_band(p)
    _goggle_filter(p)
    p.emit("light", "Lenses", pos=(BIG_X, -0.095, LENS_Z), colour="cool", range=0.3, intensity=0.3, flicker=False, when="on",
           shape="point")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
