"""Stunning, firing and shielding gadgets (SG_): the stun baton and pistol, the beam pistol and rifle, two launchers, a forearm shield.

Run:  blender --python art/scripts/gadget_beams.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle. All are
toy-like props of our own design.
"""

import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

ORANGE, TRIM, GREY, LIME, RUBBER = "basket_orange", "office_dark", "metal_galv", "hi_vis", "rubber"
DARK, BLACK, GOLD, COPPER, LEATHER = "metal_dark", "black", "gold", "copper", "leather_brown"
WHITE, TEAL, YELLOW, BLUE, SCREEN = "enamel_white", "trailer_teal", "paint_yellow", "truck_blue", "screen"
CYAN, GREEN, AMBER, VIOLET, GLASS = "glow_cyan", "glow_green", "glow_amber", "glow_violet", "clear_cyan"
AHEAD = (0, -1, 0)

PIECES, piece = kit.lib.registry()


# ---- shared -------------------------------------------------------------------------------------------------------------------------

def _front(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the front."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, 0, 1), outline, marks, depth)


def _back(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the back."""
    kit.slab(p, colour, centre, (-1, 0, 0), (0, 0, 1), outline, marks, depth)


def _side(p, way, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to +X (`way` 1) or -X (-1)."""
    kit.slab(p, colour, centre, (0, way, 0), (0, 0, 1), outline, marks, depth)


def _panel(colour, width, height, cut=0.004):
    return kit.oblong(colour, 0.0, 0.0, width, height, cut)[1]


def _along(p, profile, colours, y, z, x=0.0, n=12, caps=None, phase=0.0):
    """A turned solid whose axis points to the front from (x, y, z); profile distances run forward."""
    kit.turned(p, profile, colours, origin=(x, y, z), axis=AHEAD, n=n, caps=caps, phase=phase)


def _trigger(p, colour, y, under, limit=0.005):
    """A trigger hanging from the flat underside at height `under`; it slides back."""
    top = under + kit.SEAT
    blade = [(y - 0.007, top), (y + 0.007, top), (y + 0.004, under - 0.014), (y + 0.006, under - 0.03), (y - 0.001, under - 0.03),
             (y - 0.006, under - 0.016)]
    with p.part("Trigger", pivot=(0.0, y, under), kind="slide", axis="y", limit=limit):
        kit.prism(p, colour, blade, -0.0045, 0.0045, bevel=0.0012, plane="x")


def _hand_grip(p, colour, cap, top, bottom, foot=None):
    """A pistol grip with a cap on its end; with `foot`, a wider rubber shoe that stands on the floor."""
    kit.grip(p, colour, top, bottom, 0.032, 0.04, ridges=2)
    x, y, z = bottom
    if foot:
        kit.chip(p, foot, (x - 0.024, y - 0.028, 0.0), (x + 0.024, y + 0.028, z + 0.004), 0.008)
    else:
        kit.chip(p, cap, (x - 0.019, y - 0.023, z - 0.008), (x + 0.019, y + 0.023, z + 0.004), 0.005)


# ---- stun baton ---------------------------------------------------------------------------------------------------------------------

def _baton_foot(p):
    """The charging socket the baton stands in, with its lit contact."""
    kit.turned(p, [(0.0, 0.033), (0.006, 0.036), (0.022, 0.036), (0.04, 0.027)], [DARK, DARK, COPPER], n=10)
    _front(p, DARK, (0.0, -0.0362, 0.014), _panel(DARK, 0.016, 0.014, 0.003), [kit.oblong(GREEN, 0.0, 0.0, 0.01, 0.006)])


def _baton_grip(p):
    """Pommel, ribbed grip with its wrist loop, thumb button and cell collar."""
    kit.turned(p, [(0.034, 0.022), (0.056, 0.023), (0.062, 0.018)], [YELLOW, YELLOW], n=8)
    ribs = [(0.06 + 0.021 * i, 0.0195 if i % 2 else 0.0172) for i in range(7)]
    kit.turned(p, ribs, RUBBER, n=8)
    loop = [(0.02, 0.0, 0.056), (0.033, 0.0, 0.066), (0.035, 0.0, 0.1), (0.028, 0.0, 0.112), (0.016, 0.0, 0.06)]
    kit.sweep(p, LEATHER, loop, 0.0032, n=4)
    kit.turned(p, [(0.184, 0.019), (0.19, 0.023), (0.214, 0.023), (0.22, 0.019)], [DARK, DARK, DARK], n=8)
    kit.chip(p, LIME, (-0.006, -0.0265, 0.192), (0.006, -0.02, 0.212), 0.002, plane="y")
    _back(p, DARK, (0.0, 0.0245, 0.202), _panel(DARK, 0.016, 0.022, 0.003), kit.bar_marks(GREEN, 0.0, 0.0, 0.01, 0.015, 2), depth=0.004)


def _baton_shaft(p):
    """Round guard, dark shaft and the copper winding with its two ties."""
    kit.turned(p, [(0.217, 0.022), (0.222, 0.034), (0.236, 0.035), (0.243, 0.022)], [YELLOW, YELLOW, YELLOW], n=10)
    kit.turned(p, [(0.24, 0.0125), (0.47, 0.0125)], DARK, n=8)
    kit.coil(p, COPPER, (0.0, 0.0), (0.0138, 0.0138), (0.256, 0.444), 4, 0.0038, per_turn=8)
    for low in (0.25, 0.438):
        kit.turned(p, [(low, 0.0172), (low + 0.012, 0.0172)], GOLD, n=8)


def _baton_head(p):
    """The insulated head, the two prongs and the spark between them."""
    head = [(0.462, 0.016), (0.47, 0.024), (0.479, 0.018), (0.488, 0.025), (0.502, 0.02)]
    kit.turned(p, head, [WHITE, DARK, DARK, WHITE], n=10)
    for way in (-1, 1):
        prong = [(way * 0.016, 0.0, 0.496), (way * 0.032, 0.0, 0.51), (way * 0.032, 0.0, 0.536), (way * 0.016, 0.0, 0.549)]
        kit.sweep(p, GREY, prong, (0.0085, 0.0075, 0.0065, 0.004), n=5)
        kit.ball(p, GOLD, (way * 0.0305, 0.0, 0.529), 0.0085, n=5)
    kit.spark(p, (-0.029, 0.0, 0.529), (0.029, 0.0, 0.529), 11, colour=CYAN, radius=0.0062, kinks=5, jitter=0.011)


@piece("StunBaton01")
def stun_baton():
    """Stun baton, 0.07 x 0.07 x 0.55. Socket foot r 0.036 with a lit contact; yellow pommel; ribbed grip r 0.02 from z 0.06 to 0.19 with a
    leather wrist loop; cell collar with button and charge window; round guard r 0.035; dark shaft wound with copper; white insulator
    head; two prongs to z 0.55 with a spark between them."""
    p = kit.Prop("SG_StunBaton_01")
    _baton_foot(p)
    _baton_grip(p)
    _baton_shaft(p)
    _baton_head(p)
    kit.lamp(p, "Spark", (0.0, 0.0, 0.53), flicker=True)
    p.emit("sound", "Buzz", pos=(0.0, 0.0, 0.53), event="zap", loop=True, loudness=0.3, when="on")
    return p


# ---- stun pistol ----------------------------------------------------------------------------------------------------------------------

def _stun_stand(p):
    """The low stand: oval base, the socket round the grip's foot and the forked rest under the body."""
    kit.turned(p, [(0.0, 0.03), (0.01, 0.033), (0.016, 0.028)], [TEAL, WHITE], origin=(0.0, -0.002, 0.0), n=10, squash=2.6)
    kit.chip(p, TEAL, (-0.023, 0.028, 0.012), (0.023, 0.084, 0.034), 0.008)
    kit.turned(p, [(0.012, 0.011), (0.096, 0.008)], WHITE, origin=(0.0, -0.064, 0.0), n=6)
    for way in (-1, 1):
        kit.sweep(p, TEAL, [(0.0, -0.064, 0.092), (way * 0.02, -0.064, 0.1), (way * 0.03, -0.064, 0.126)], 0.006, n=6)


def _stun_body(p):
    """The rounded body with its teal waist, three top vents and the charge gauge on each side."""
    profile = [(-0.072, 0.024), (-0.06, 0.034), (-0.012, 0.036), (0.02, 0.036), (0.056, 0.03), (0.064, 0.026)]
    _along(p, profile, [WHITE, WHITE, TEAL, WHITE, WHITE], 0.0, 0.14, n=10, phase=pi / 10, caps=(TEAL, TEAL))
    kit.fins(p, TEAL, (0.0, 0.002, 0.176), (0.0, 0.018, 0.0), 2, (0.03, 0.007, 0.012))
    for way in (-1, 1):
        marks = [kit.oblong(SCREEN, 0.0, 0.0, 0.046, 0.016, 0.003), *kit.bar_marks(GREEN, -0.004, 0.0, 0.03, 0.01, 3, upright=True),
                 kit.dot_mark(AMBER, 0.017, 0.0, 0.004, 6)]
        _side(p, way, TEAL, (way * 0.0365, 0.03, 0.14), _panel(TEAL, 0.054, 0.024, 0.006), marks, depth=0.008)


def _stun_barrel(p):
    """The fat ribbed barrel, the two forks and the spark between their tips."""
    ribs = [(0.0, 0.022)]
    for i in range(3):
        low = 0.006 + 0.016 * i
        ribs += [(low, 0.028), (low + 0.009, 0.028), (low + 0.011, 0.021)]
    colours = [TEAL if i % 3 == 0 else WHITE for i in range(len(ribs) - 1)]
    _along(p, ribs, colours, -0.064, 0.14, n=8, caps=(TEAL, BLACK))
    for way in (-1, 1):
        fork = [(way * 0.013, -0.108, 0.14), (way * 0.021, -0.128, 0.14), (way * 0.014, -0.152, 0.14)]
        kit.sweep(p, GREY, fork, (0.007, 0.0064, 0.004), n=4)
        kit.ball(p, COPPER, (way * 0.0175, -0.14, 0.14), 0.0072, n=4)
    kit.spark(p, (-0.016, -0.141, 0.14), (0.016, -0.141, 0.14), 5, colour=CYAN, radius=0.0036, kinks=5, jitter=0.006)


def _stun_cell(p):
    """The cell pack lying across the back, with its lit bands and end caps."""
    cell = [(-0.031, 0.017), (-0.026, 0.023), (-0.009, 0.023), (0.009, 0.023), (0.026, 0.023), (0.031, 0.017)]
    kit.turned(p, cell, [GREY, TEAL, GREEN, TEAL, GREY], origin=(0.0, 0.078, 0.14), axis=(1, 0, 0), n=8)


@piece("StunPistol01")
def stun_pistol():
    """Stun pistol, 0.07 x 0.26 x 0.19 (Clinic). Oval stand with a socket for the grip and a forked post; grip 0.034 x 0.098 with trigger
    and guard; rounded white body r 0.035 with a teal waist, vents and side gauges; cell pack across the back; ribbed barrel; two
    copper-tipped forks with a spark."""
    p = kit.Prop("SG_StunPistol_01")
    _stun_stand(p)
    _hand_grip(p, TEAL, GREY, (0.0, 0.044, 0.116), (0.0, 0.058, 0.022))
    _stun_body(p)
    _stun_barrel(p)
    _stun_cell(p)
    kit.chip(p, TEAL, (-0.012, -0.008, 0.098), (0.012, 0.024, 0.108), 0.003, plane="x")
    kit.trigger_guard(p, TEAL, (0.0, -0.022, 0.112), (0.0, 0.044, 0.058))
    _trigger(p, LIME, 0.006, 0.098)
    kit.lamp(p, "Forks", (0.0, -0.142, 0.14), flicker=True)
    return p


# ---- beam pistol ------------------------------------------------------------------------------------------------------------------------

BEAM_Z = 0.148                  # m: the line of the crystal


def _beam_stand(p):
    """The workshop stand: a plank base and two posts, one under the grip and one under the cage."""
    kit.chip(p, "wood_dark", (-0.036, -0.11, 0.0), (0.036, 0.1, 0.016), 0.01)
    kit.turned(p, [(0.012, 0.011), (0.116, 0.007)], DARK, origin=(0.0, -0.066, 0.0), n=8)
    kit.chip(p, DARK, (-0.02, -0.074, 0.11), (0.02, -0.058, 0.122), 0.004, plane="y")
    kit.chip(p, DARK, (-0.022, 0.03, 0.012), (0.022, 0.086, 0.028), 0.006)


def _beam_receiver(p):
    """The box behind the cage, its mismatched side plates and the dial on the back."""
    kit.block(p, DARK, (-0.029, 0.022, 0.12), (0.029, 0.108, 0.174), cut=0.01)
    for way, colour, width in ((1, COPPER, 0.062), (-1, GOLD, 0.05)):
        marks = [kit.oblong(VIOLET, 0.0, 0.0, width * 0.4, 0.01)]
        _side(p, way, colour, (way * 0.0315, 0.064, 0.146), _panel(colour, width, 0.038, 0.006), marks, depth=0.005)
    dial = [*kit.ring_marks(GOLD, SCREEN, 0.0, 0.0, 0.019, 0.004, n=10), ("glow_amber", [(-0.002, -0.002), (0.011, 0.008), (0.0, 0.004)])]
    _back(p, GOLD, (0.0, 0.112, 0.147), kit.circle(10, 0.023), dial, depth=0.008)


def _beam_cage(p):
    """Two end rings, four bars and the lit crystal in the middle."""
    for y in (0.024, -0.082):
        _along(p, [(-0.008, 0.028), (-0.004, 0.035), (0.004, 0.035), (0.008, 0.028)], [GOLD, GOLD, GOLD], y, BEAM_Z, n=8,
               caps=(COPPER, COPPER))
    for k in range(4):
        a = pi / 4 + k * pi / 2
        x, z = 0.028 * cos(a), BEAM_Z + 0.028 * sin(a)
        kit.lib.rod(p, COPPER, (x, 0.022, z), (x, -0.08, z), 0.0052, n=4)
    kit.crystal(p, VIOLET, (0.0, 0.02, BEAM_Z), AHEAD, 0.019, 0.099, n=5, waist=0.45, tip=0.2)


def _beam_nose(p):
    """The flared nozzle with its front lens."""
    nose = [(0.0, 0.022), (0.022, 0.019), (0.05, 0.036), (0.058, 0.036), (0.058, 0.029), (0.045, 0.02)]
    _along(p, nose, [GOLD, COPPER, GOLD, GOLD, DARK], -0.086, BEAM_Z, n=10, caps=(GOLD, DARK))
    _along(p, [(0.0, 0.017), (0.012, 0.013), (0.017, 0.006)], VIOLET, -0.128, BEAM_Z, n=8)


def _beam_extras(p):
    """Three swept cooling fins, strap wraps on the grip and the feed pipe from the grip's butt to the back."""
    for i, y in enumerate((0.04, 0.062, 0.084)):
        top = 0.19 + 0.008 * i
        kit.prism(p, COPPER, [(y - 0.007, 0.17), (y + 0.007, 0.17), (y + 0.017, top), (y + 0.006, top)], -0.022, 0.022, bevel=0.0015,
                  plane="x")
    for share in (0.3, 0.62):
        y, z = 0.082 - 0.016 * share, 0.036 + 0.092 * share
        kit.chip(p, GOLD, (-0.018, y - 0.025, z - 0.006), (0.018, y + 0.025, z + 0.006), 0.009, plane="z")
    pipe = [(0.0, 0.092, 0.034), (0.0, 0.122, 0.05), (0.0, 0.128, 0.098), (0.0, 0.102, 0.13)]
    kit.cable(p, COPPER, pipe, 0.0062, n=5)


@piece("BeamPistol01")
def beam_pistol():
    """Beam pistol, 0.08 x 0.32 x 0.21 (Salvage). Plank stand with two posts; wrapped grip 0.034 x 0.1; receiver with copper and gold
    plates and a back dial; four-bar cage r 0.035 round a violet crystal; flared nozzle with a lens; three fins; feed pipe."""
    p = kit.Prop("SG_BeamPistol_01")
    _beam_stand(p)
    _hand_grip(p, LEATHER, DARK, (0.0, 0.064, 0.128), (0.0, 0.082, 0.028))
    _beam_receiver(p)
    _beam_cage(p)
    _beam_nose(p)
    _beam_extras(p)
    kit.trigger_guard(p, GOLD, (0.0, -0.002, 0.122), (0.0, 0.062, 0.066))
    kit.chip(p, DARK, (-0.012, 0.012, 0.102), (0.012, 0.044, 0.124), 0.003)
    _trigger(p, COPPER, 0.025, 0.102)
    kit.lamp(p, "Crystal", (0.0, -0.03, BEAM_Z))
    return p


# ---- beam rifle ----------------------------------------------------------------------------------------------------------------------------

BARREL_Z, TUBE_Z = 0.17, 0.228


def _rifle_receiver(p):
    """The receiver block with a cell window on the left, a vent on the right and a cell latch under the back."""
    kit.block(p, YELLOW, (-0.032, -0.06, 0.135), (0.032, 0.15, 0.2), cut=0.012)
    window = [kit.oblong(SCREEN, 0.0, 0.0, 0.09, 0.03, 0.005), *kit.bar_marks(GREEN, -0.01, 0.0, 0.055, 0.018, 3, upright=True),
              kit.oblong(AMBER, 0.031, 0.0, 0.01, 0.018)]
    _side(p, -1, TRIM, (-0.0345, 0.045, 0.168), _panel(TRIM, 0.11, 0.042, 0.008), window, depth=0.005)
    vents = kit.bar_marks(BLACK, 0.0, 0.0, 0.08, 0.026, 3, upright=True)
    _side(p, 1, TRIM, (0.0345, 0.045, 0.168), _panel(TRIM, 0.11, 0.042, 0.008), vents, depth=0.005)
    kit.chip(p, TRIM, (-0.024, 0.098, 0.12), (0.024, 0.142, 0.14), 0.006)


def _rifle_front(p):
    """The eight-sided barrel shroud, the barrel and the muzzle collar with its lit ring."""
    shroud = [(0.0, 0.022), (0.008, 0.027), (0.06, 0.027), (0.07, 0.022), (0.215, 0.022), (0.228, 0.027), (0.245, 0.027)]
    _along(p, shroud, [TRIM, YELLOW, TRIM, TRIM, TRIM, YELLOW], -0.052, BARREL_Z, n=8, phase=pi / 8, caps=(TRIM, TRIM))
    _along(p, [(0.0, 0.0135), (0.09, 0.012)], GREY, -0.29, BARREL_Z, n=8)
    muzzle = [(0.0, 0.019), (0.006, 0.03), (0.018, 0.03), (0.026, 0.025), (0.04, 0.03), (0.042, 0.019), (0.03, 0.01)]
    _along(p, muzzle, [TRIM, YELLOW, CYAN, CYAN, TRIM, BLACK], -0.373, BARREL_Z, n=8, caps=(TRIM, BLACK))
    _side(p, -1, GREY, (-0.0235, -0.19, BARREL_Z), _panel(GREY, 0.08, 0.018), kit.bar_marks(BLACK, 0.0, 0.0, 0.064, 0.01, 3,
                                                                                               upright=True), depth=0.005)


def _rifle_tube(p):
    """The glass tube along the top with its lit core, the end caps and the brackets that carry it."""
    _along(p, [(0.0, 0.019), (0.37, 0.019)], GLASS, 0.11, TUBE_Z, n=8)
    kit.lib.rod(p, CYAN, (0.0, 0.116, TUBE_Z), (0.0, -0.266, TUBE_Z), 0.0075, n=6)
    for y in (0.114, -0.264):
        _along(p, [(-0.012, 0.018), (-0.008, 0.024), (0.008, 0.024), (0.012, 0.018)], [GREY, TRIM, GREY], y, TUBE_Z, n=8)
        kit.chip(p, TRIM, (-0.011, y - 0.01, 0.185), (0.011, y + 0.01, 0.212), 0.004)
    for y in (0.035, -0.11):
        _along(p, [(0.0, 0.0235), (0.014, 0.0235)], TRIM, y + 0.007, TUBE_Z, n=8)
        kit.chip(p, TRIM, (-0.009, y - 0.006, 0.185), (0.009, y + 0.006, 0.212), 0.003)


def _rifle_sight(p):
    """The sight tube on two posts over the glass."""
    kit.chip(p, TRIM, (-0.006, 0.031, 0.247), (0.006, 0.041, 0.272), 0.002)
    kit.chip(p, TRIM, (-0.007, 0.082, 0.19), (0.007, 0.096, 0.272), 0.002)
    _along(p, [(0.0, 0.016), (0.03, 0.019), (0.036, 0.0135), (0.096, 0.0135), (0.11, 0.021)], [YELLOW, YELLOW, TRIM, TRIM], 0.108, 0.282, n=8, caps=(SCREEN, SCREEN))


def _rifle_stock(p):
    """The skeleton stock: two struts, a cheek rest, the butt pad and the heel post down to the floor."""
    kit.lib.rod(p, TRIM, (0.0, 0.14, 0.184), (0.0, 0.392, 0.184), 0.012, n=6)
    kit.lib.rod(p, TRIM, (0.0, 0.13, 0.148), (0.0, 0.392, 0.074), 0.01, n=6)
    kit.chip(p, YELLOW, (-0.02, 0.22, 0.19), (0.02, 0.33, 0.21), 0.008, plane="y")
    kit.lib.rod(p, GREY, (0.0, 0.3, 0.184), (0.0, 0.3, 0.098), 0.007, n=6)
    kit.chip(p, RUBBER, (-0.022, 0.378, 0.052), (0.022, 0.405, 0.212), 0.012, plane="x")
    kit.turned(p, [(0.004, 0.0085), (0.06, 0.0085)], GREY, origin=(0.0, 0.392, 0.0), n=6)
    kit.turned(p, [(0.0, 0.018), (0.011, 0.012)], RUBBER, origin=(0.0, 0.392, 0.0), n=6)


def _rifle_bipod(p):
    """Two splayed legs on a yoke under the shroud; they fold forward."""
    y, z = -0.225, 0.138
    kit.chip(p, TRIM, (-0.009, y - 0.012, 0.14), (0.009, y + 0.012, 0.152), 0.003)
    with p.part("Bipod", pivot=(0.0, y, z), kind="hinge", axis="x", limit=-78):
        kit.disc(p, GREY, (0.0, y, z), 0.0085, 0.028, axis=(1, 0, 0), n=8)
        for way in (-1, 1):
            foot = (way * 0.033, y - 0.008, 0.008)
            kit.lib.rod(p, GREY, (way * 0.01, y, z), foot, 0.0062, n=6)
            kit.chip(p, RUBBER, (foot[0] - 0.01, foot[1] - 0.012, 0.0), (foot[0] + 0.01, foot[1] + 0.012, 0.012), 0.004)


@piece("BeamRifle01")
def beam_rifle():
    """Beam rifle, 0.09 x 0.82 x 0.31 (Ranger). Receiver 0.064 x 0.21 x 0.065 with cell window and vent; grip and foregrip 0.11; trigger
    and guard; eight-sided shroud, barrel and lit muzzle collar; glass tube with a lit core on four brackets; sight on two posts; skeleton
    stock with a butt pad and heel post; folding bipod."""
    p = kit.Prop("SG_BeamRifle_01")
    _rifle_receiver(p)
    _rifle_front(p)
    _rifle_tube(p)
    _rifle_sight(p)
    _rifle_stock(p)
    _hand_grip(p, RUBBER, TRIM, (0.0, 0.07, 0.142), (0.0, 0.094, 0.036))
    _hand_grip(p, RUBBER, TRIM, (0.0, -0.13, 0.155), (0.0, -0.13, 0.05))
    kit.trigger_guard(p, TRIM, (0.0, 0.004, 0.14), (0.0, 0.074, 0.092))
    _trigger(p, LIME, 0.034, 0.135)
    _rifle_bipod(p)
    kit.lamp(p, "Core", (0.0, -0.07, TUBE_Z))
    return p


# ---- net launcher ----------------------------------------------------------------------------------------------------------------------------

NET_Z = 0.17
MOUTH_Y = -0.085
# (forward of MOUTH_Y, radius, share of the four lobes) up the outside and back down the inside
BELL = [(0.0, 0.046, 0.0), (0.07, 0.069, 0.6), (0.145, 0.088, 1.0), (0.165, 0.088, 1.0), (0.165, 0.076, 1.0), (0.08, 0.059, 0.8),
        (0.014, 0.034, 0.0)]
BELL_COLOURS = (ORANGE, ORANGE, LIME, LIME, TRIM, TRIM, TRIM)
LOBE = 0.14


def _bell(p, n=16):
    """The wide four-lobed mouth, one closed shell."""
    rings = [[(r * (1 + LOBE * share * cos(4 * a)) * cos(a), MOUTH_Y - t, NET_Z + r * (1 + LOBE * share * cos(4 * a)) * sin(a))
              for a in (2 * pi * k / n for k in range(n))] for t, r, share in BELL]
    shell = kit.nat.Shell()
    made = [[shell.vert(Vector(pt)) for pt in ring] for ring in rings]
    for i, (a, b) in enumerate(zip(made, made[1:] + made[:1])):
        for k in range(n):
            shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), BELL_COLOURS[i])
    shell.commit(p)


def _net(p):
    """The folded net: a bundle in the throat, crossed cords before it and a weight in each lobe."""
    kit.ball(p, "straw", (0.0, -0.165, NET_Z), 0.058, n=8, squash=0.55, axis=AHEAD)
    y = MOUTH_Y - 0.125
    for off in (-0.032, 0.0, 0.032):
        reach = 0.068 if off else 0.082
        kit.lib.rod(p, "linen", (-reach, y, NET_Z + off), (reach, y, NET_Z + off), 0.0038, n=4)
        kit.lib.rod(p, "linen", (off, y - 0.002, NET_Z - reach), (off, y - 0.002, NET_Z + reach), 0.0038, n=4)
    for k in range(4):
        a = k * pi / 2
        spot = (0.066 * cos(a), MOUTH_Y - 0.128, NET_Z + 0.066 * sin(a))
        kit.turned(p, [(-0.018, 0.008), (-0.008, 0.019), (0.008, 0.019), (0.019, 0.007)], [DARK, DARK, LIME], origin=spot, axis=AHEAD,
                   n=6, caps=(DARK, LIME))


def _launcher_breech(p):
    """The round breech, the receiver behind it with a gauge and a vent, and the sight."""
    breech = [(0.0, 0.034), (0.012, 0.044), (0.05, 0.044), (0.056, 0.048), (0.076, 0.048), (0.082, 0.044), (0.172, 0.044)]
    _along(p, breech, [TRIM, ORANGE, ORANGE, LIME, ORANGE, ORANGE], 0.08, NET_Z, n=10, caps=(TRIM, TRIM))
    kit.block(p, TRIM, (-0.036, 0.066, 0.132), (0.036, 0.165, 0.208), cut=0.012)
    gauge = [*kit.ring_marks(GREY, SCREEN, 0.0, 0.0, 0.022, 0.004, n=10), ("glow_amber", [(-0.002, -0.002), (0.012, 0.009), (0.0, 0.004)])]
    _side(p, -1, GREY, (-0.04, 0.115, 0.17), kit.circle(10, 0.027), gauge, depth=0.008)
    _side(p, 1, GREY, (0.0385, 0.115, 0.17), _panel(GREY, 0.062, 0.044, 0.008), kit.bar_marks(BLACK, 0.0, 0.0, 0.046, 0.028, 4),
          depth=0.005)
    kit.chip(p, TRIM, (-0.008, -0.006, 0.208), (0.008, 0.026, 0.232), 0.004, plane="x")
    kit.torus(p, TRIM, (0.0, 0.01, 0.252), 0.021, 0.005, axis=AHEAD, n=8, m=4)
    kit.ball(p, AMBER, (0.0, 0.01, 0.252), 0.0055, n=5)
    kit.lib.rod(p, TRIM, (0.0, 0.01, 0.23), (0.0, 0.01, 0.252), 0.003, n=4)


def _gas_bottle(p):
    """The bottle under the breech, held by two straps, with its neck into the receiver."""
    bottle = [(0.0, 0.018), (0.012, 0.031), (0.08, 0.031), (0.094, 0.02), (0.106, 0.011)]
    _along(p, bottle, [GREY, GREY, GREY, GOLD], 0.055, 0.098, n=8, caps=(GREY, GOLD))
    kit.cable(p, RUBBER, [(0.0, -0.047, 0.098), (0.038, -0.052, 0.104), (0.046, -0.02, 0.14), (0.04, 0.01, 0.16)], 0.006)
    for y in (-0.008, 0.032):
        kit.ring_solid(p, [TRIM], (0.0, y, 0.098), AHEAD, [(-0.006, 0.029), (0.006, 0.029), (0.006, 0.035), (-0.006, 0.035)], n=8)
        kit.chip(p, TRIM, (-0.009, y - 0.006, 0.128), (0.009, y + 0.006, 0.14), 0.002)


def _shoulder(p, colour, y, z, low, high):
    """A tube back from (y - 0.085, z) to a rubber pad."""
    kit.lib.rod(p, colour, (0.0, y - 0.09, z), (0.0, y, z), 0.014, n=6)
    kit.chip(p, RUBBER, (-0.026, y - 0.008, low), (0.026, y + 0.016, high), 0.01, plane="x")


@piece("NetLauncher01")
def net_launcher():
    """Net launcher, 0.21 x 0.50 x 0.27 (Ranger). Four-lobed mouth r 0.1 with a folded net, cords and four weights in it; round breech;
    receiver with gauge and vent; ring sight; two grips on rubber shoes; trigger and guard; strapped gas bottle with a hose; shoulder
    pad."""
    p = kit.Prop("SG_NetLauncher_01")
    _bell(p)
    _net(p)
    _launcher_breech(p)
    _gas_bottle(p)
    _hand_grip(p, RUBBER, TRIM, (0.0, 0.128, 0.138), (0.0, 0.145, 0.02), foot=TRIM)
    _hand_grip(p, RUBBER, TRIM, (0.0, -0.064, 0.138), (0.0, -0.064, 0.02), foot=TRIM)
    kit.trigger_guard(p, TRIM, (0.0, 0.066, 0.136), (0.0, 0.126, 0.086))
    _trigger(p, LIME, 0.09, 0.132)
    _shoulder(p, GREY, 0.232, 0.17, 0.11, 0.215)
    kit.lamp(p, "Sight", (0.0, 0.01, 0.252), "warm")
    return p


# ---- grapple launcher ----------------------------------------------------------------------------------------------------------------------------

LINE_Z = 0.165
DRUM = (0.07, 0.045, 0.15)      # m: the middle of the cable drum


def _grapple_barrel(p):
    """The copper barrel with gold bands, its flared muzzle and the guide eye for the cable."""
    barrel = [(0.0, 0.032), (0.06, 0.032), (0.064, 0.037), (0.078, 0.037), (0.082, 0.032), (0.21, 0.032), (0.232, 0.044),
              (0.248, 0.044), (0.248, 0.03), (0.21, 0.02)]
    _along(p, barrel, [COPPER, GOLD, GOLD, GOLD, COPPER, GOLD, GOLD, DARK, BLACK], 0.075, LINE_Z, n=10, caps=(DARK, BLACK))
    kit.chip(p, DARK, (-0.007, -0.128, 0.192), (0.012, -0.112, 0.205), 0.002)
    kit.torus(p, GOLD, (0.012, -0.12, 0.211), 0.009, 0.0038, axis=AHEAD, n=8, m=4)


def _hook(p):
    """The three-fluke hook standing out of the muzzle."""
    kit.lib.rod(p, GREY, (0.0, -0.14, LINE_Z), (0.0, -0.212, LINE_Z), 0.012, n=6)
    kit.ball(p, GREY, (0.0, -0.212, LINE_Z), 0.018, n=6)
    for k in range(3):
        a = pi / 2 + 2 * pi * k / 3
        path = [(r * cos(a), y, LINE_Z + r * sin(a)) for r, y in ((0.008, -0.208), (0.036, -0.222), (0.057, -0.208), (0.062, -0.17))]
        kit.sweep(p, GREY, path, (0.01, 0.0095, 0.008, 0.0018), n=6)


def _grapple_body(p):
    """The receiver with two leather straps, a gauge on the left and a ring sight on top."""
    kit.block(p, DARK, (-0.036, 0.055, 0.132), (0.036, 0.17, 0.198), cut=0.012)
    for y in (0.072, 0.146):
        kit.chip(p, LEATHER, (-0.04, y - 0.009, 0.128), (0.04, y + 0.009, 0.202), 0.012, plane="y")
    dial = [*kit.ring_marks(GOLD, SCREEN, 0.0, 0.0, 0.019, 0.004, n=10), ("glow_amber", [(-0.002, -0.002), (0.011, 0.008), (0.0, 0.004)])]
    _side(p, -1, GOLD, (-0.0405, 0.109, 0.166), kit.circle(10, 0.023), dial, depth=0.008)
    kit.lib.rod(p, GOLD, (0.0, 0.11, 0.195), (0.0, 0.11, 0.236), 0.0045, n=6)
    kit.torus(p, GOLD, (0.0, 0.11, 0.246), 0.014, 0.004, axis=AHEAD, n=8, m=4)


def _drum(p):
    """The open drum on its axle: two spoked flanges, the wound cable and the crank."""
    x, y, z = DRUM
    kit.lib.rod(p, DARK, (0.03, y, z), (x - 0.025 + kit.SEAT, y, z), 0.009, n=6)
    kit.chip(p, DARK, (0.022, y - 0.016, z - 0.016), (0.038, y + 0.03, z + 0.016), 0.005, plane="x")
    with p.part("Drum", pivot=DRUM, kind="spin", axis="x", limit=360):
        kit.disc(p, GOLD, DRUM, 0.017, 0.05, axis=(1, 0, 0), n=8)
        for way in (-1, 1):
            at = x + way * 0.021
            kit.torus(p, COPPER, (at, y, z), 0.047, 0.0058, axis=(1, 0, 0), n=10, m=4)
            for k in range(3):
                a = 2 * pi * k / 3 + pi / 2
                kit.lib.rod(p, COPPER, (at, y, z), (at, y + 0.047 * cos(a), z + 0.047 * sin(a)), 0.0046, n=4)
        winding = [(-0.018, 0.028), (-0.012, 0.035), (-0.006, 0.029), (0.0, 0.035), (0.006, 0.029), (0.012, 0.035), (0.018, 0.028)]
        kit.turned(p, winding, RUBBER, origin=DRUM, axis=(1, 0, 0), n=10)
        kit.chip(p, GREY, (x + 0.025, y - 0.008, z - 0.04), (x + 0.033, y + 0.008, z + 0.008), 0.004, plane="x")
        kit.turned(p, [(0.0, 0.006), (0.003, 0.0095), (0.02, 0.0095)], [LEATHER, LEATHER], origin=(x + 0.028, y, z - 0.034),
                   axis=(1, 0, 0), n=8)


@piece("GrappleLauncher01")
def grapple_launcher():
    """Grapple launcher, 0.16 x 0.46 x 0.26 (Salvage). Copper barrel r 0.032 with a flared muzzle; three-fluke hook standing out of it;
    receiver with straps, gauge and ring sight; open cable drum r 0.053 at the right with a crank, its cable over a guide eye to the
    hook; two grips on rubber shoes; trigger; shoulder pad."""
    p = kit.Prop("SG_GrappleLauncher_01")
    _grapple_barrel(p)
    _hook(p)
    _grapple_body(p)
    _drum(p)
    line = [(DRUM[0], DRUM[1], DRUM[2] + 0.0395), (0.045, -0.04, 0.205), (0.012, -0.12, 0.211), (0.0, -0.18, 0.219), (0.0, -0.205, 0.172)]
    kit.cable(p, RUBBER, line, 0.0048)
    _hand_grip(p, LEATHER, DARK, (0.0, 0.126, 0.138), (0.0, 0.144, 0.018), foot=DARK)
    _hand_grip(p, LEATHER, DARK, (0.0, -0.07, 0.14), (0.0, -0.07, 0.018), foot=DARK)
    kit.trigger_guard(p, GOLD, (0.0, 0.062, 0.136), (0.0, 0.124, 0.086))
    kit.lib.rod(p, COPPER, (0.0, 0.09, 0.136), (0.0, 0.09, 0.108), 0.005, n=6)
    _shoulder(p, COPPER, 0.222, 0.168, 0.11, 0.214)
    return p


# ---- forearm shield ------------------------------------------------------------------------------------------------------------------------------

SHIELD_Y = -0.04                 # m: the plane of the field
ARM_Z = 0.067                    # m: the line of the forearm, resting on its straps
# the outline of the field, up from the emitter and round: (x, z)
FIELD = [(-0.17, 0.13), (0.17, 0.13), (0.3, 0.27), (0.35, 0.46), (0.35, 0.71), (0.25, 0.78), (0.0, 0.8), (-0.25, 0.78),
         (-0.35, 0.71), (-0.35, 0.46), (-0.3, 0.27)]
CELL_R = 0.066                   # m: a cell's corner from its middle; the comb's pitch is CELL_PITCH
CELL_PITCH = 0.0762
# the cells of the comb by row: (height of the row's middle, the middles across it in half pitches)
COMB = ((0.205, (-2, 0, 2)), (0.319, (-3, -1, 1, 3)), (0.433, (-4, -2, 0, 2, 4)), (0.548, (-3, -1, 1, 3)),
        (0.662, (-4, -2, 0, 2, 4)))


def _field(p):
    """The tall shield of light: a clear sheet rising from the emitter, a honeycomb of cells standing through it, a lit edge."""
    kit.light_sheet(p, FIELD, SHIELD_Y, colour=GLASS, thick=0.005)
    half = CELL_PITCH * sqrt(3) / 2
    for z, row in COMB:
        for step in row:
            x = step * half
            cell = [(x + CELL_R * sin(k * pi / 3), z + CELL_R * cos(k * pi / 3)) for k in range(6)]
            kit.prism(p, "clear_cyan", cell, SHIELD_Y - 0.006, SHIELD_Y + 0.006, plane="y")
    edge = [(x, SHIELD_Y, z) for x, z in FIELD[1:] + FIELD[:1]]          # both ends run into the emitter
    kit.sweep(p, CYAN, edge, 0.0095, n=3)


def _emitter(p):
    """The bar along the arm that throws the field up: its lit slot, three lenses in front and the power pod behind."""
    kit.block(p, BLUE, (-0.21, -0.072, 0.07), (0.21, -0.005, 0.135), cut=0.012)
    kit.block(p, CYAN, (-0.178, SHIELD_Y - 0.01, 0.132), (0.178, SHIELD_Y + 0.01, 0.141))
    for x in (-0.12, 0.0, 0.12):
        kit.turned(p, [(0.0, 0.024), (0.01, 0.022), (0.018, 0.011)], [GREY, CYAN], origin=(x, -0.07, 0.102), axis=AHEAD, n=6,
                   caps=(GREY, CYAN))
    kit.block(p, BLUE, (-0.06, -0.012, 0.102), (0.06, 0.032, 0.162), cut=0.012)
    window = [kit.oblong(SCREEN, 0.0, 0.0, 0.074, 0.028, 0.004), *kit.bar_marks(GREEN, 0.0, 0.0, 0.062, 0.018, 3, upright=True)]
    _back(p, TRIM, (0.0, 0.0345, 0.132), _panel(TRIM, 0.088, 0.042, 0.008), window, depth=0.005)


def _brace(p):
    """The back plate, the upright handle at its end and two closed straps with their pads, which it rests on."""
    kit.block(p, TRIM, (-0.17, -0.025, 0.028), (0.23, 0.02, 0.106), cut=0.014)
    for z in (0.033, 0.101):
        kit.lib.rod(p, GREY, (-0.135, 0.012, z), (-0.135, 0.066, z), 0.012, n=6)
    ribs = [(0.009 + 0.02887 * i, 0.019 if i % 2 else 0.017) for i in range(5)]
    kit.turned(p, ribs, RUBBER, origin=(-0.135, 0.064, 0.0), n=6)
    for x in (0.035, 0.175):
        kit.ring_solid(p, [LEATHER], (x, 0.062, ARM_Z), (1, 0, 0),
                       [(-0.022, 0.056), (0.022, 0.056), (0.022, ARM_Z), (-0.022, ARM_Z)], n=8)
        kit.block(p, GOLD, (x - 0.013, 0.122, ARM_Z - 0.014), (x + 0.013, 0.134, ARM_Z + 0.014))
    kit.block(p, RUBBER, (0.0, 0.012, 0.006), (0.21, 0.09, 0.024))


@piece("ShieldEmitter01")
def shield_emitter():
    """Forearm shield, 0.72 x 0.21 x 0.81. A forearm mount lying on its two straps, an upright handle at one end; along its front an
    emitter bar with three lenses and a lit slot, a power pod behind; up out of the slot a tall see-through shield of honeycomb cells
    of light with a lit edge."""
    p = kit.Prop("SG_ShieldEmitter_01")
    _field(p)
    _emitter(p)
    _brace(p)
    kit.lamp(p, "Shield", (0.0, -0.06, 0.205))
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
