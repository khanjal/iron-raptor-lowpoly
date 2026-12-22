"""Talking gadgets (SG_): communicators, the ear piece and translators.

Run:  blender --python art/scripts/gadget_talk.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit

ORANGE, TRIM, GREY, LIME, RUBBER = "basket_orange", "office_dark", "metal_galv", "hi_vis", "rubber"
WHITE, TEAL, BLUE, BLACK = "enamel_white", "trailer_teal", "label_blue", "black"
CYAN, GREEN, AMBER, SCREEN = "glow_cyan", "glow_green", "glow_amber", "screen"
OLIVE = "fabric_green"

PIECES, piece = kit.lib.registry()


def _face_front(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the front."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, 0, 1), outline, marks, depth)


def _face_back(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the back."""
    kit.slab(p, colour, centre, (-1, 0, 0), (0, 0, 1), outline, marks, depth)


def _corners(p, half_x, half_y, spans):
    """Short rubber bumpers standing proud of the upright corners, one for each (from, to) height in `spans`."""
    for x in (-half_x, half_x):
        for y in (-half_y, half_y):
            for low, high in spans:
                kit.chip(p, RUBBER, (x - 0.006, y - 0.006, low), (x + 0.006, y + 0.006, high), 0.0025)


# ---- swing-arm communicator ----------------------------------------------------------------------------------------------------------

def _slab_face(p):
    """Round screen, two keys and the speaker slots."""
    marks = [*kit.ring_marks(GREY, SCREEN, 0.0, 0.028, 0.021, 0.004, n=12), kit.wave_mark(CYAN, 0.0, 0.028, 0.028, 0.016, 0.003),
             *kit.bar_marks(BLACK, 0.0, -0.033, 0.034, 0.034, 4)]
    _face_front(p, TRIM, (0.0, -0.0195, 0.07), kit.oblong(TRIM, 0, 0, 0.046, 0.112, 0.01)[1], marks, depth=0.005)
    for x, colour in ((-0.01, LIME), (0.01, ORANGE)):
        kit.disc(p, colour, (x, -0.0205, 0.069), 0.0062, 0.005, axis=(0, 1, 0), n=8)


def _slab_side(p):
    """The bare left side's cell latch and vent."""
    marks = kit.bar_marks(BLACK, 0.0, -0.01, 0.011, 0.028, 3)
    kit.slab(p, TRIM, (-0.0305, 0.0, 0.07), (0, -1, 0), (0, 0, 1), kit.oblong(TRIM, 0, 0, 0.016, 0.054, 0.004)[1], marks, depth=0.004)
    kit.chip(p, LIME, (-0.0345, -0.0065, 0.098), (-0.027, 0.0065, 0.112), 0.002, plane="x")
    kit.chip(p, GREY, (-0.033, -0.0045, 0.109), (-0.027, 0.0045, 0.118), 0.0015, plane="x")


def _mic_arm(p):
    """The microphone arm on the right side; it swings from stowed, up, to down and forward."""
    kit.disc(p, TRIM, (0.0298, 0.0, 0.05), 0.0086, 0.0044, axis=(1, 0, 0), n=10)
    with p.part("MicArm", pivot=(0.032, 0.0, 0.05), kind="hinge", axis="x", limit=135):
        kit.disc(p, GREY, (0.0357, 0.0, 0.05), 0.0095, 0.008, axis=(1, 0, 0), n=10)
        kit.chip(p, GREY, (0.0325, -0.0065, 0.05), (0.0385, 0.0065, 0.124), 0.0025)
        kit.disc(p, LIME, (0.0385, 0.0, 0.05), 0.004, 0.006, axis=(1, 0, 0), n=8)
        kit.turned(p, [(-0.009, 0.0065), (-0.005, 0.009), (0.008, 0.009), (0.011, 0.006)], [LIME, RUBBER, RUBBER],
                   origin=(0.0418, 0.0, 0.127), axis=(0, -1, 0), n=8, caps=(RUBBER, BLACK))


@piece("Communicator01")
def swing_arm_communicator():
    """Swing-arm communicator, 0.075 x 0.05 x 0.17. Upright slab 0.056 x 0.034 x 0.14 with proud rubber corners, round screen, keys and
    speaker slots, a cell latch and vent on the left, a cell panel behind, a stub aerial on top, and a microphone arm hinged low on its right side."""
    p = kit.Prop("SG_Communicator_01")
    kit.block(p, ORANGE, (-0.028, -0.017, 0.0), (0.028, 0.017, 0.14), cut=0.009)
    _corners(p, 0.025, 0.015, ((0.0, 0.024), (0.12, 0.142)))
    _slab_face(p)
    _slab_side(p)
    _face_back(p, TRIM, (0.0, 0.0188, 0.07), kit.oblong(TRIM, 0, 0, 0.036, 0.074, 0.006)[1],
               [kit.oblong(LIME, 0.0, 0.024, 0.022, 0.008), *kit.bar_marks(GREY, 0.0, -0.01, 0.026, 0.036, 4)])
    kit.turned(p, [(0.137, 0.0095), (0.147, 0.0085), (0.149, 0.0058), (0.168, 0.005)], [TRIM, TRIM, RUBBER], origin=(-0.013, 0.0, 0.0),
               n=8)
    kit.ball(p, LIME, (-0.013, 0.0, 0.169), 0.0072, n=6)
    kit.chip(p, GREEN, (0.006, -0.006, 0.138), (0.018, 0.006, 0.1435), 0.002)
    _mic_arm(p)
    p.emit("light", "Screen", pos=(0.0, -0.022, 0.098), colour="cool", range=0.3, intensity=0.3, flicker=False, when="on", shape="point")
    return p


# ---- field radio ----------------------------------------------------------------------------------------------------------------------

def _radio_face(p):
    """Speaker grille, channel screen and keys in front; cell pack and belt clip behind."""
    grille = [kit.oblong(GREY, 0.0, 0.052, 0.05, 0.052, 0.008), *kit.bar_marks(BLACK, 0.0, 0.052, 0.04, 0.042, 5),
              kit.oblong(SCREEN, 0.0, 0.0, 0.05, 0.03, 0.004), kit.wave_mark(GREEN, -0.006, 0.0, 0.03, 0.018, 0.003),
              kit.oblong(AMBER, 0.016, 0.0, 0.008, 0.016), *kit.key_marks(LIME, 0.0, -0.044, 0.05, 0.034, 3, 2)]
    _face_front(p, TRIM, (0.0, -0.0285, 0.098), kit.oblong(TRIM, 0, 0, 0.062, 0.166, 0.012)[1], grille, depth=0.005)
    kit.case(p, TRIM, (-0.031, 0.02, 0.014), (0.031, 0.031, 0.098), 0.004)
    kit.chip(p, LIME, (-0.009, 0.028, 0.072), (0.009, 0.0345, 0.092), 0.003, plane="x")
    kit.chip(p, GREY, (-0.009, 0.024, 0.122), (0.009, 0.032, 0.17), 0.003, plane="x")


def _radio_sides(p):
    """The talk bar on the left and the carrying loop on the right."""
    kit.chip(p, TRIM, (-0.044, -0.015, 0.082), (-0.038, 0.015, 0.158), 0.004, plane="x")
    kit.chip(p, LIME, (-0.049, -0.011, 0.09), (-0.042, 0.011, 0.15), 0.004, plane="x")
    loop = [(0.038, 0.0, 0.17), (0.053, 0.0, 0.166), (0.057, 0.0, 0.152), (0.057, 0.0, 0.114), (0.053, 0.0, 0.102), (0.038, 0.0, 0.098)]
    kit.sweep(p, GREY, loop, 0.0046, n=4)
    for z in (0.098, 0.17):
        kit.chip(p, TRIM, (0.037, -0.008, z - 0.008), (0.045, 0.008, z + 0.008), 0.003, plane="x")


def _radio_top(p):
    """The channel knob and the blade aerial in its yoke."""
    kit.turned(p, [(0.186, 0.015), (0.1906, 0.015)], GREY, origin=(0.019, 0.0, 0.0), n=8)
    with p.part("Knob", pivot=(0.019, 0.0, 0.19), kind="spin", axis="z", limit=360):
        kit.turned(p, [(0.1906 - kit.SEAT, 0.0125), (0.211, 0.0125), (0.214, 0.009)], [RUBBER, RUBBER], origin=(0.019, 0.0, 0.0), n=8,
                   flute=0.86, caps=(RUBBER, TRIM))
        kit.chip(p, LIME, (0.017, -0.012, 0.2125), (0.021, 0.002, 0.2165), 0.001)
    kit.case(p, TRIM, (-0.033, -0.011, 0.187), (-0.007, 0.011, 0.199), 0.004)
    for x in (-0.0285, -0.0115):
        kit.chip(p, TRIM, (x - 0.0022, -0.007, 0.196), (x + 0.0022, 0.007, 0.212), 0.003, plane="x")
    with p.part("Aerial", pivot=(-0.02, 0.0, 0.205), kind="hinge", axis="x", limit=-90):
        kit.disc(p, GREY, (-0.02, 0.0, 0.205), 0.0058, 0.0127, axis=(1, 0, 0), n=8)
        blade = [(-0.0255, 0.206), (-0.0145, 0.206), (-0.014, 0.22), (-0.0105, 0.232), (-0.0145, 0.318), (-0.0255, 0.318),
                 (-0.0295, 0.232), (-0.026, 0.22)]
        kit.prism(p, RUBBER, blade, -0.0032, 0.0032, plane="y")
        kit.prism(p, LIME, [(-0.026, 0.314), (-0.014, 0.314), (-0.0155, 0.334), (-0.02, 0.34), (-0.0245, 0.334)], -0.0042, 0.0042,
                  plane="y")


@piece("Communicator02")
def field_radio():
    """Field radio, 0.10 x 0.06 x 0.34. Thick handset 0.076 x 0.052 x 0.19 with rubber corners, grille, screen and keys; talk bar on the
    left, carrying loop on the right, cell pack and clip behind; channel knob (spins) and a blade aerial that folds back."""
    p = kit.Prop("SG_Communicator_02")
    kit.block(p, OLIVE, (-0.039, -0.027, 0.0), (0.039, 0.027, 0.19), cut=0.012)
    _corners(p, 0.035, 0.023, ((0.0, 0.03), (0.168, 0.191)))
    _radio_face(p)
    _radio_sides(p)
    _radio_top(p)
    p.emit("light", "Screen", pos=(0.0, -0.035, 0.098), colour="cool", range=0.3, intensity=0.3, flicker=False, when="on", shape="point")
    return p


# ---- collar clip ------------------------------------------------------------------------------------------------------------------------

BADGE = [(-0.019, 0.0), (0.019, 0.0), (0.025, 0.006), (0.025, 0.04), (0.019, 0.052), (0.008, 0.058), (-0.008, 0.058), (-0.019, 0.052),
         (-0.025, 0.04), (-0.025, 0.006)]


def _clip_front(p):
    """The rounded body with its band, speaker mesh and lit bar."""
    kit.prism(p, WHITE, BADGE, -0.014, -0.001, bevel=0.0025, plane="y")
    band = [(x * 1.05, z * 1.02) for x, z in BADGE]
    kit.prism(p, TEAL, band, -0.0095, -0.0055, plane="y")
    holes = [kit.dot_mark(BLACK, 0.0, 0.0, 0.0022, 6)]
    for k in range(6):
        holes.append(kit.dot_mark(BLACK, 0.0085 * cos(pi * k / 3), 0.0085 * sin(pi * k / 3), 0.0022, 6))
    _face_front(p, TEAL, (0.0, -0.0155, 0.034), kit.circle(16, 0.0165), [kit.dot_mark(GREY, 0.0, 0.0, 0.0135, 16), *holes], depth=0.0035)
    _face_front(p, TRIM, (0.0, -0.0155, 0.0105), kit.oblong(TRIM, 0, 0, 0.034, 0.01, 0.003)[1],
                [kit.oblong(CYAN, 0.0, 0.0, 0.028, 0.0052)], depth=0.0035)


def _clip_jaws(p):
    """The fixed pad and the sprung jaw behind it."""
    kit.chip(p, TEAL, (-0.015, -0.002, 0.004), (0.015, 0.003, 0.018), 0.0015, plane="x")
    for x in (-0.012, 0.012):
        kit.chip(p, TEAL, (x - 0.0028, -0.002, 0.034), (x + 0.0028, 0.009, 0.046), 0.002, plane="x")
    with p.part("Jaw", pivot=(0.0, 0.006, 0.04), kind="hinge", axis="x", limit=22, rest=14):
        kit.disc(p, GREY, (0.0, 0.006, 0.04), 0.0042, 0.0187, axis=(1, 0, 0), n=8)
        lever = [(0.0038, 0.006), (0.0055, 0.003), (0.0082, 0.006), (0.009, 0.04), (0.0115, 0.056), (0.0082, 0.058), (0.0055, 0.042)]
        kit.prism(p, GREY, lever, -0.0088, 0.0088, bevel=0.0008, plane="x")


@piece("Communicator03")
def collar_clip():
    """Collar clip communicator, 0.05 x 0.03 x 0.06. Rounded white body with a teal band, speaker mesh and lit bar in front; spring clip
    behind: a fixed pad and a jaw on a pin, standing a little open."""
    p = kit.Prop("SG_Communicator_03")
    _clip_front(p)
    _clip_jaws(p)
    p.emit("light", "Bar", pos=(0.0, -0.018, 0.0105), colour="cool", range=0.15, intensity=0.3, flicker=False, when="on", shape="point")
    return p


# ---- ear piece ---------------------------------------------------------------------------------------------------------------------

def _ear_stand(p):
    """The charging foot with its lit seam, the post and the peg the hook hangs on."""
    kit.turned(p, [(0.0, 0.041), (0.007, 0.043), (0.011, 0.043), (0.018, 0.03)], [TEAL, CYAN, WHITE], n=16, squash=0.76,
               caps=(TEAL, WHITE))
    kit.turned(p, [(0.016, 0.008), (0.026, 0.0052), (0.092, 0.0048)], [TEAL, WHITE], origin=(0.0, 0.014, 0.0), n=8)
    kit.lib.rod(p, WHITE, (0.0, 0.017, 0.0873), (0.0, -0.008, 0.0873), 0.0045, n=8)
    kit.ball(p, TEAL, (0.0, -0.009, 0.0877), 0.0052, n=8)


def _ear_hook(p):
    """The hook, the cell pod behind the ear, the bud and the boom microphone."""
    turns = [-25 + 230 * i / 10 for i in range(11)]
    path = [(0.027 * cos(a * pi / 180), -0.002, 0.0695 + 0.027 * sin(a * pi / 180)) for a in turns]
    kit.sweep(p, WHITE, path, 0.0058, n=8)
    pod = [(-0.0235, -0.002, 0.064), (-0.027, -0.002, 0.052), (-0.025, -0.002, 0.036), (-0.02, -0.002, 0.026)]
    kit.sweep(p, TEAL, pod, (0.0065, 0.0105, 0.0095, 0.0045), n=8)
    kit.turned(p, [(-0.008, 0.009), (-0.004, 0.013), (0.006, 0.013), (0.009, 0.009)], [WHITE, TEAL, WHITE],
               origin=(0.027, -0.002, 0.055), axis=(1, 0, 0), n=12)
    kit.ball(p, RUBBER, (0.0168, -0.002, 0.055), 0.0075, n=8, axis=(1, 0, 0))
    kit.sweep(p, GREY, [(0.029, -0.008, 0.052), (0.031, -0.02, 0.04), (0.022, -0.029, 0.033), (0.01, -0.031, 0.031)], 0.003, n=6)
    kit.ball(p, TRIM, (0.008, -0.031, 0.031), 0.0068, n=8, axis=(1, 0, 0))
    kit.ball(p, CYAN, (0.0365, -0.002, 0.055), 0.0042, n=6, axis=(1, 0, 0))


@piece("EarPiece01")
def ear_piece():
    """Ear hook on its charging stand, 0.09 x 0.07 x 0.10. Oval foot with a lit seam, post and peg; the hook r 0.027 hangs on the peg with
    a cell pod at one end, a bud at the other and a boom microphone reaching forward."""
    p = kit.Prop("SG_EarPiece_01")
    _ear_stand(p)
    _ear_hook(p)
    p.emit("light", "Foot", pos=(0.0, 0.0, 0.009), colour="cool", range=0.25, intensity=0.3, flicker=False, when="on", shape="point")
    return p


# ---- two-way translator ------------------------------------------------------------------------------------------------------------

TALK_Z = 0.108


def _horn(p, side):
    """One horn, its mouth dark inside its blue lip."""
    profile = [(0.03, 0.013), (0.04, 0.0135), (0.05, 0.02), (0.064, 0.033), (0.064, 0.027), (0.05, 0.01)]
    kit.turned(p, profile, [WHITE, TEAL, TEAL, BLUE, TRIM], origin=(0.0, 0.0, TALK_Z), axis=(side, 0, 0), n=12, caps=(WHITE, BLACK))


def _talk_body(p):
    """The round body with its screen in two halves, speaker behind, button and lamp on top."""
    profile = [(-0.027, 0.03), (-0.018, 0.041), (0.018, 0.041), (0.027, 0.034)]
    kit.turned(p, profile, [WHITE, WHITE, WHITE], origin=(0.0, 0.0, TALK_Z), axis=(0, -1, 0), n=14)
    half = [(0.029 * cos(a * pi / 180), 0.029 * sin(a * pi / 180)) for a in (90, 112, 135, 158, 180, 202, 225, 248, 270)]
    marks = [(TEAL, half), (BLUE, [(-x, -z) for x, z in half]), kit.wave_mark(CYAN, -0.0145, 0.0, 0.022, 0.018, 0.003),
             kit.wave_mark(GREEN, 0.0145, 0.0, 0.022, 0.018, 0.003), kit.oblong(WHITE, 0.0, 0.0, 0.0034, 0.057)]
    _face_front(p, TRIM, (0.0, -0.0295, TALK_Z), kit.circle(14, 0.0305), marks, depth=0.005)
    kit.ring_solid(p, [TEAL], (0.0, 0.0, TALK_Z), (0, -1, 0), [(0.025, 0.029), (0.032, 0.0295), (0.032, 0.035), (0.025, 0.036)], n=14)
    slots = ((-0.016, 0.024), (-0.008, 0.038), (0.0, 0.042), (0.008, 0.038), (0.016, 0.024))
    holes = [kit.oblong(BLACK, 0.0, v, w, 0.0042) for v, w in slots]
    _face_back(p, GREY, (0.0, 0.0285, TALK_Z), kit.circle(12, 0.027), holes)
    kit.turned(p, [(0.146, 0.012), (0.153, 0.011)], TEAL, n=10)
    kit.ball(p, AMBER, (0.0, 0.0, 0.154), 0.0072, n=6)


@piece("Translator01")
def two_way_translator():
    """Two-way translator, 0.12 x 0.10 x 0.16. Round foot, short neck, round body r 0.041 with a screen in two halves, a horn pointing
    left and another right, speaker behind and a lamp on top."""
    p = kit.Prop("SG_Translator_01")
    kit.turned(p, [(0.0, 0.047), (0.006, 0.05), (0.011, 0.047), (0.022, 0.018)], [WHITE, TEAL, WHITE], n=14)
    kit.turned(p, [(0.019, 0.013), (0.042, 0.0095), (0.072, 0.012)], [WHITE, WHITE], n=10)
    kit.turned(p, [(0.038, 0.0125), (0.048, 0.0125)], BLUE, n=10)
    _talk_body(p)
    for side in (-1, 1):
        _horn(p, side)
    p.emit("light", "Screen", pos=(0.0, -0.035, TALK_Z), colour="cool", range=0.4, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- translator collar -----------------------------------------------------------------------------------------------------------------

NECK_X, NECK_Y = 0.076, 0.066   # m: the middle of the band, an oval round the neck


def _arc(p, colour, first, last, inner, outer, low, high, steps=9):
    """A piece of the oval band from `first` to `last` degrees, from `inner` to `outer` off its middle and from low to high."""
    cut = min(outer - inner, high - low) * 0.25
    section = [(inner, low + cut), (inner, high - cut), (inner + cut, high), (outer - cut, high), (outer, high - cut), (outer, low + cut),
               (outer - cut, low), (inner + cut, low)]
    rings = []
    for i in range(steps + 1):
        a = (first + (last - first) * i / steps) * pi / 180
        rings.append([((NECK_X + off) * cos(a), (NECK_Y + off) * sin(a), z) for off, z in section])
    kit.loft(p, rings, colour)


def _half_band(p, first, last, pad):
    """One side of the band: the shell, its lit line, a blue back section and a soft pad inside."""
    _arc(p, WHITE, first, last, -0.0065, 0.0065, 0.0, 0.034)
    _arc(p, CYAN, first + 8, last - 8, 0.0052, 0.0082, 0.0135, 0.0205)
    _arc(p, BLUE, pad - 14, pad + 14, -0.0078, 0.0074, 0.001, 0.035, steps=3)
    _arc(p, TEAL, pad - 26, pad + 26, -0.0105, -0.005, 0.008, 0.026, steps=3)


def _throat(p):
    """The speaker at the throat."""
    kit.block(p, WHITE, (-0.031, -0.081, 0.0), (0.017, -0.058, 0.052), cut=0.008)
    marks = [kit.oblong(GREY, 0.0, 0.004, 0.034, 0.03, 0.006), *kit.bar_marks(BLACK, 0.0, 0.004, 0.026, 0.022, 4),
             kit.oblong(CYAN, 0.0, -0.017, 0.026, 0.005)]
    _face_front(p, TEAL, (-0.007, -0.0825, 0.027), kit.oblong(TEAL, 0, 0, 0.04, 0.046, 0.008)[1], marks)
    kit.turned(p, [(0.05, 0.009), (0.057, 0.0075)], BLUE, origin=(-0.007, -0.069, 0.0), n=10)


@piece("Translator02")
def translator_collar():
    """Translator collar, 0.17 x 0.15 x 0.06. An oval band 0.166 x 0.146, 0.034 high, lying flat: the speaker box at the throat on the
    left half, a hinge barrel at the back, the right half swung open a little, a lit line round both."""
    p = kit.Prop("SG_Translator_02")
    _half_band(p, 95, 262, 180)
    _throat(p)
    kit.turned(p, [(0.0, 0.0095), (0.037, 0.0095), (0.042, 0.006)], [GREY, BLUE], origin=(0.0, NECK_Y, 0.0), n=10, caps=(GREY, BLUE))
    with p.part("HalfRight", pivot=(0.0, NECK_Y, 0.017), kind="hinge", axis="z", limit=35, rest=14):
        _half_band(p, -73, 85, 0)
        kit.disc(p, TEAL, (0.076 * cos(-73 * pi / 180), 0.066 * sin(-73 * pi / 180), 0.017), 0.0078, 0.03, n=8)
    p.emit("light", "Line", pos=(0.0, -0.083, 0.011), colour="cool", range=0.3, intensity=0.3, flicker=False, when="on", shape="point")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
