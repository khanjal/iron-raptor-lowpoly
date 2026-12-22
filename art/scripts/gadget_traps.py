"""Thrown and set devices (SG_): the stun ball, foam canister and throwing disc, the snare ring, the trip beam and the noise lure.

Run:  blender --python art/scripts/gadget_traps.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle. All are
toy-like props of our own design.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

ORANGE, TRIM, GREY, LIME, RUBBER = "basket_orange", "office_dark", "metal_galv", "hi_vis", "rubber"
DARK, BLACK, GOLD, COPPER, SCREEN = "metal_dark", "black", "gold", "copper", "screen"
YELLOW, TEAL, OLIVE, KHAKI, BLUE = "paint_yellow", "trailer_teal", "fabric_green", "khaki_dark", "truck_blue"
CYAN, GREEN, AMBER, RED = "glow_cyan", "glow_green", "glow_amber", "glow_red"
AHEAD = (0, -1, 0)

PIECES, piece = kit.lib.registry()


def _face(p, colour, centre, u, v, outline, marks=(), depth=0.004):
    kit.slab(p, colour, centre, u, v, outline, marks, depth)


def _panel(colour, width, height, cut=0.004):
    return kit.oblong(colour, 0.0, 0.0, width, height, cut)[1]


# ---- stun ball -----------------------------------------------------------------------------------------------------------------------

def _ball_body(p):
    """The ball on its flat foot, cut by the lit equator, with a charge window in front and a vent behind."""
    kit.turned(p, [(0.0, 0.019), (0.006, 0.022), (0.011, 0.018)], [TRIM, TRIM], n=12)
    ball = [(0.004, 0.016), (0.013, 0.029), (0.029, 0.0345), (0.033, 0.036), (0.043, 0.036), (0.047, 0.0345), (0.06, 0.027),
            (0.07, 0.015)]
    kit.turned(p, ball, [BLUE, BLUE, TRIM, AMBER, TRIM, BLUE, BLUE], n=12, phase=pi / 12, caps=(TRIM, TRIM))
    window = [kit.oblong(SCREEN, 0.0, 0.0, 0.022, 0.012, 0.002), *kit.bar_marks(GREEN, 0.0, 0.0, 0.017, 0.007, 3, upright=True)]
    _face(p, GREY, (0.0, -0.0345, 0.022), (1, 0, 0), (0, 0, 1), _panel(GREY, 0.03, 0.018, 0.004), window, depth=0.008)
    _face(p, GREY, (0.0, 0.0345, 0.022), (-1, 0, 0), (0, 0, 1), _panel(GREY, 0.028, 0.018, 0.004),
          kit.bar_marks(BLACK, 0.0, 0.0, 0.02, 0.012, 3), depth=0.008)


def _ball_top(p):
    """The fuse cap, the ring pin through it and the lever down the side."""
    kit.turned(p, [(0.064, 0.0155), (0.079, 0.0145), (0.083, 0.01)], [GREY, GREY], n=10, caps=(GREY, TRIM))
    kit.lib.rod(p, GOLD, (0.0, -0.01, 0.075), (0.0, -0.021, 0.075), 0.003, n=6)
    kit.torus(p, GOLD, (0.0, -0.029, 0.075), 0.01, 0.0024, axis=(1, 0, 0), n=10, m=4)
    pivot = (-0.012, 0.0, 0.085)
    kit.chip(p, GREY, (-0.009, -0.008, 0.08), (-0.001, 0.008, 0.087), 0.002, plane="y")
    with p.part("Lever", pivot=pivot, kind="hinge", axis="y", limit=50):
        kit.disc(p, GREY, pivot, 0.0042, 0.019, axis=(0, 1, 0), n=8)
        strap = [(-0.01, 0.089), (-0.026, 0.085), (-0.042, 0.064), (-0.043, 0.026), (-0.0385, 0.026), (-0.037, 0.062), (-0.024, 0.08),
                 (-0.01, 0.082)]
        kit.prism(p, LIME, strap, -0.0085, 0.0085, bevel=0.001, plane="y")


@piece("Grenade01")
def stun_ball():
    """Stun ball, 0.08 x 0.07 x 0.105. Flat foot; ball r 0.036 with a lit equator, charge window in front and vent behind; fuse cap with
    a ring pin; lever hinged at the cap and running down the left side."""
    p = kit.Prop("SG_Grenade_01")
    _ball_body(p)
    _ball_top(p)
    kit.ball(p, AMBER, (0.0, 0.0, 0.086), 0.0075, n=8)
    p.emit("light", "Band", pos=(0.0, 0.0, 0.038), colour="warm", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- foam canister ---------------------------------------------------------------------------------------------------------------------

GLASS_WALL = [(0.028, 0.0235), (0.04, 0.0265), (0.092, 0.0265), (0.104, 0.022)]


def _canister_caps(p):
    """The two caps and the three guard bars that hold the glass between them."""
    kit.turned(p, [(0.0, 0.025), (0.005, 0.0305), (0.024, 0.0305), (0.032, 0.026)], [YELLOW, TRIM, YELLOW], n=12, caps=(TRIM, TRIM))
    kit.turned(p, [(0.099, 0.025), (0.106, 0.03), (0.119, 0.03), (0.126, 0.022)], [YELLOW, YELLOW, YELLOW], n=12, caps=(TRIM, TRIM))
    for k in range(3):
        a = pi / 6 + 2 * pi * k / 3
        x, y = 0.0275 * cos(a), 0.0275 * sin(a)
        kit.lib.rod(p, TRIM, (x, y, 0.025), (x, y, 0.108), 0.0034, n=4)


def _canister_nozzles(p):
    """Three nozzles round the top cap."""
    for k in range(3):
        a = -pi / 2 + 2 * pi * k / 3
        way = (cos(a), sin(a), 0.0)
        kit.turned(p, [(0.026, 0.0055), (0.031, 0.0055), (0.035, 0.008)], [GREY, GREY], origin=(0.0, 0.0, 0.113), axis=way, n=8,
                   caps=(GREY, BLACK))


@piece("Grenade02")
def foam_canister():
    """Foam canister, 0.07 x 0.07 x 0.15. Base cap r 0.03; glass body of lit green foam with bubbles, held by three bars; top cap with three
    nozzles; knurled twist top with a bar handle."""
    p = kit.Prop("SG_Grenade_02")
    _canister_caps(p)
    kit.fill(p, "glow_green", GLASS_WALL, 0.0015, 0.029, 0.088, n=12)
    kit.bubbles(p, "egg_white", [(0.008, -0.006, 0.089), (-0.01, 0.002, 0.09), (0.001, 0.011, 0.089), (-0.002, -0.012, 0.088)], 0.0065)
    kit.glass(p, GLASS_WALL, n=12)
    _canister_nozzles(p)
    kit.turned(p, [(0.124, 0.012), (0.128, 0.012)], GREY, n=8)
    with p.part("Top", pivot=(0.0, 0.0, 0.128), kind="spin", axis="z", limit=360):
        kit.turned(p, [(0.128 - kit.SEAT, 0.0185), (0.14, 0.0185), (0.143, 0.013)], [TRIM, TRIM], n=16, flute=0.86)
        kit.chip(p, LIME, (-0.022, -0.0045, 0.1415), (0.022, 0.0045, 0.151), 0.0025, plane="y")
    return p


# ---- throwing disc ------------------------------------------------------------------------------------------------------------------------

def _polar(radius, degrees, z=None):
    x, y = radius * cos(radians(degrees)), radius * sin(radians(degrees))
    return (x, y) if z is None else (x, y, z)


def _blade(p, base):
    """One swept blade from the ring, with its lit leading edge and a raised charge cell."""
    outline = [_polar(0.024, base - 45), _polar(0.052, base - 36), _polar(0.083, base + 6), _polar(0.052, base + 14),
               _polar(0.025, base + 50)]
    kit.prism(p, GREY, outline, 0.0, 0.016, bevel=0.0045)
    edge = [_polar(0.049, base - 36, 0.008), _polar(0.067, base - 14, 0.008), _polar(0.082, base + 5, 0.008)]
    kit.sweep(p, CYAN, edge, (0.004, 0.0046, 0.0025), n=4)
    cell = [_polar(0.033, base - 20), _polar(0.055, base - 14), _polar(0.059, base + 1), _polar(0.036, base + 14)]
    kit.prism(p, BLUE, cell, 0.012, 0.024, bevel=0.0035)
    lamp = _polar(0.047, base - 4, 0.0235)
    kit.disc(p, AMBER, lamp, 0.0065, 0.005, n=8, bevel=0.001)


@piece("Grenade03")
def throwing_disc():
    """Throwing disc, 0.14 x 0.13 x 0.03. A finger ring r 0.024 in the middle; three swept blades to r 0.083, each with a lit leading
    edge and a raised charge cell with a lamp; lies flat."""
    p = kit.Prop("SG_Grenade_03")
    kit.torus(p, RUBBER, (0.0, 0.0, 0.012), 0.025, 0.0085, n=18, m=8)
    for k in range(3):
        _blade(p, 90 + 120 * k)
    p.emit("light", "Rim", pos=(0.0, 0.0, 0.02), colour="cool", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- snare ring --------------------------------------------------------------------------------------------------------------------------

RING_R, HINGE_Z = 0.19, 0.043
PETAL_UP = 56                   # degrees from flat, leaning out: half open


def _snare_floor(p):
    """The low ring, the lit floor inside it and the pressure plate's marks."""
    kit.ring_solid(p, [RUBBER, TRIM, OLIVE, TRIM], (0.0, 0.0, 0.0), (0, 0, 1),
                   [(0.0, 0.148), (0.0, 0.215), (0.036, 0.2), (0.036, 0.158)], n=12)
    marks = [*kit.ring_marks(CYAN, SCREEN, 0.0, 0.0, 0.13, 0.018, n=12), *kit.ring_marks(CYAN, SCREEN, 0.0, 0.0, 0.075, 0.014, n=12),
             kit.dot_mark(AMBER, 0.0, 0.0, 0.035, 8)]
    _face(p, TRIM, (0.0, 0.0, 0.016), (1, 0, 0), (0, 1, 0), kit.circle(12, 0.153), marks, depth=0.016)


def _petal_frame(degrees):
    """(out, tangent, along the petal, its inner face's normal) for the petal at `degrees`."""
    a, up = radians(degrees), radians(PETAL_UP)
    out = Vector((cos(a), sin(a), 0.0))
    tangent = out.cross(Vector((0, 0, 1)))
    along = out * cos(up) + Vector((0, 0, sin(up)))
    face = Vector((0, 0, cos(up))) - out * sin(up)
    return out, tangent, along, face


def _petal(p, number, degrees):
    """One jaw petal with two teeth on its inner face, hinged on the ring; it snaps inward."""
    out, tangent, along, face = _petal_frame(degrees)
    hinge = out * RING_R + Vector((0.0, 0.0, HINGE_Z))
    for way in (-1, 1):
        lug = hinge + tangent * (way * 0.043)
        kit.disc(p, GREY, lug, 0.014, 0.012, axis=tangent, n=6)
    with p.part(f"Petal{number}", pivot=tuple(hinge), kind="hinge", axis=tuple(round(v, 6) for v in tangent), limit=74):
        kit.disc(p, TRIM, hinge, 0.01, 0.076, axis=tangent, n=6)
        rings = []
        for length, wide, thick, curl in ((0.0, 0.072, 0.014, 0.0), (0.075, 0.108, 0.015, -0.01), (0.15, 0.07, 0.012, -0.004),
                                          (0.215, 0.008, 0.008, 0.022)):
            mid = hinge + along * length + face * curl
            rings.append([mid - tangent * (wide / 2) - face * (thick / 2), mid + tangent * (wide / 2) - face * (thick / 2),
                          mid + tangent * (wide / 2) + face * (thick / 2), mid - tangent * (wide / 2) + face * (thick / 2)])
        kit.loft(p, rings, [KHAKI, KHAKI, OLIVE], caps=(KHAKI, OLIVE))
        for length, side, curl in ((0.07, 0.0, -0.01), (0.145, 0.0, -0.005)):
            root = hinge + along * length + tangent * side + face * curl
            kit.turned(p, [(0.0, 0.016), (0.044, 0.0015)], GREY, origin=root, axis=face, n=4)


def _pedal(p):
    """The foot pedal in the gap at the front, with its sprung treadle and the pull cable to the ring."""
    kit.chip(p, TRIM, (-0.055, -0.35, 0.0), (0.055, -0.252, 0.02), 0.012)
    treadle = [(-0.345, 0.048), (-0.342, 0.058), (-0.265, 0.032), (-0.268, 0.022)]
    kit.prism(p, LIME, treadle, -0.044, 0.044, bevel=0.003, plane="x")
    for y in (-0.306,):
        z = 0.058 - (y + 0.342) * 0.338
        kit.lib.rod(p, BLACK, (-0.034, y, z), (0.034, y, z), 0.0045, n=4)
    kit.lib.rod(p, GREY, (0.0, -0.33, 0.014), (0.0, -0.33, 0.05), 0.009, n=6)
    kit.disc(p, GREY, (0.0, -0.265, 0.024), 0.008, 0.1, axis=(1, 0, 0), n=6)
    lead = [(0.0, -0.258, 0.012), (0.026, -0.24, 0.01), (-0.014, -0.222, 0.012), (0.0, -0.198, 0.02)]
    kit.cable(p, RUBBER, lead, 0.008, n=4)


@piece("SnareRing01")
def snare_ring():
    """Snare trap, 0.62 x 0.61 x 0.23. Low ring r 0.215 with a lit floor; six petals 0.215 long with teeth, hinged on the ring between
    lugs and standing half open; a foot pedal in the gap at the front with a pull cable to the ring."""
    p = kit.Prop("SG_SnareRing_01")
    _snare_floor(p)
    for number, degrees in enumerate((0, 60, 120, 180, 240, 300), 1):
        _petal(p, number, degrees)
    _pedal(p)
    p.emit("light", "Floor", pos=(0.0, 0.0, 0.03), colour="cool", range=0.8, intensity=0.5, flicker=False, when="on", shape="point")
    return p


# ---- trip beam -----------------------------------------------------------------------------------------------------------------------------

POST_X = 0.7
BEAM_HEIGHTS = (0.33, 0.43, 0.53)


def _post(p, way):
    """One stake: a round foot, the rod with its clamp collar and a tall head with three emitters facing the other post."""
    x = way * POST_X
    kit.turned(p, [(0.0, 0.06), (0.012, 0.06), (0.028, 0.022)], [TRIM, TRIM], origin=(x, 0.0, 0.0), n=8)
    kit.turned(p, [(0.02, 0.017), (0.285, 0.015)], GREY, origin=(x, 0.0, 0.0), n=6)
    kit.chip(p, LIME, (x - 0.022, -0.022, 0.15), (x + 0.022, 0.022, 0.175), 0.008)
    kit.chip(p, ORANGE, (x - 0.042, -0.038, 0.27), (x + 0.042, 0.038, 0.57), 0.014)
    for z in (0.263, 0.556):
        kit.chip(p, TRIM, (x - 0.049, -0.045, z), (x + 0.049, 0.045, z + 0.022), 0.015)
    for z in BEAM_HEIGHTS:
        kit.turned(p, [(0.034, 0.024), (0.056, 0.018)], TRIM, origin=(x, 0.0, z), axis=(-way, 0, 0), n=6,
                   caps=(TRIM, RED))
    kit.turned(p, [(0.574, 0.022), (0.6, 0.014)], RED, origin=(x, 0.0, 0.0), n=6, caps=(TRIM, RED))
    vents = kit.bar_marks(BLACK, 0.0, 0.0, 0.036, 0.09, 2)
    _face(p, TRIM, (x + way * 0.044, 0.0, 0.43), (0, way, 0), (0, 0, 1), _panel(TRIM, 0.052, 0.14, 0.01), vents, depth=0.006)
    lamps = [kit.dot_mark(GREEN, 0.0, v - 0.43, 0.012, 4) for v in BEAM_HEIGHTS]
    _face(p, GREY, (x, -0.0405, 0.43), (1, 0, 0), (0, 0, 1), _panel(GREY, 0.038, 0.24, 0.008), lamps, depth=0.006)
    _face(p, GREY, (x, 0.0405, 0.43), (-1, 0, 0), (0, 0, 1), _panel(GREY, 0.038, 0.14, 0.008), [kit.oblong(LIME, 0.0, 0.0, 0.016, 0.09)],
          depth=0.006)


def _battery(p):
    """The battery box beside the left post, with its lead up into the stake."""
    kit.case(p, OLIVE, (-0.625, -0.045, 0.0), (-0.51, 0.045, 0.09), 0.014)
    for y in (-0.025, 0.025):
        kit.disc(p, COPPER, (-0.57, y, 0.092), 0.01, 0.012, n=6)
    charge = [kit.oblong(SCREEN, 0.0, 0.0, 0.066, 0.034, 0.004), *kit.bar_marks(GREEN, 0.0, 0.0, 0.054, 0.022, 3, upright=True)]
    _face(p, TRIM, (-0.567, -0.047, 0.046), (1, 0, 0), (0, 0, 1), _panel(TRIM, 0.082, 0.05, 0.008), charge, depth=0.005)
    lead = [(-0.57, 0.025, 0.094), (-0.6, 0.032, 0.14), (-0.655, 0.022, 0.13), (-0.694, 0.004, 0.11)]
    kit.cable(p, RUBBER, lead, 0.009, n=5)


@piece("TripBeam01")
def trip_beam():
    """Trip beam posts, 1.50 x 0.12 x 0.60. Two stakes 1.4 apart with tall heads that face each other (three emitters, lamps,
    vents, a warning lamp on top); three thin red beams between them; a battery box and lead at the left foot."""
    p = kit.Prop("SG_TripBeam_01")
    for way in (-1, 1):
        _post(p, way)
    for z in BEAM_HEIGHTS:
        kit.lib.rod(p, RED, (-POST_X + 0.053, 0.0, z), (POST_X - 0.053, 0.0, z), 0.0065, n=4)
    _battery(p)
    p.emit("light", "Beams", pos=(0.0, 0.0, 0.43), colour="warm", range=1.2, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- noise lure ------------------------------------------------------------------------------------------------------------------------

HORN_Z = 0.232


def _lure_legs(p):
    """Three squat legs with rubber feet."""
    for a in (90, 210, 330):
        kit.sweep(p, GREY, [_polar(0.04, a, 0.105), _polar(0.085, a, 0.075), _polar(0.105, a, 0.012)], (0.014, 0.012, 0.009), n=5)
        u, v = _polar(0.106, a)
        kit.turned(p, [(0.0, 0.02), (0.01, 0.019), (0.018, 0.01)], [RUBBER, RUBBER], origin=(u, v, 0.0), n=6)


def _lure_drum(p):
    """The clockwork drum with its speaker grille in front and the wind-up key behind."""
    kit.turned(p, [(0.078, 0.05), (0.09, 0.07), (0.14, 0.07), (0.153, 0.055)], [TRIM, BLUE, TRIM], n=12, caps=(TRIM, TRIM))
    kit.turned(p, [(0.151, 0.012), (0.163, 0.012)], GREY, n=8)
    grille = [kit.dot_mark(GOLD, 0.0, 0.0, 0.024, 12), *kit.bar_marks(BLACK, 0.0, 0.0, 0.032, 0.032, 4)]
    _face(p, TRIM, (0.0, -0.071, 0.115), (1, 0, 0), (0, 0, 1), _panel(TRIM, 0.058, 0.048, 0.01), grille, depth=0.008)
    dial = [*kit.ring_marks(GOLD, SCREEN, 0.0, 0.0, 0.017, 0.004, n=10), kit.dot_mark(AMBER, 0.0, 0.0, 0.006, 6)]
    _face(p, GOLD, (-0.0715, 0.0, 0.118), (0, -1, 0), (0, 0, 1), kit.circle(10, 0.021), dial, depth=0.008)
    _face(p, TRIM, (0.0715, 0.0, 0.118), (0, 1, 0), (0, 0, 1), _panel(TRIM, 0.036, 0.036, 0.008),
          kit.bar_marks(BLACK, 0.0, 0.0, 0.026, 0.024, 3), depth=0.008)
    kit.lib.rod(p, COPPER, (0.0, 0.062, 0.115), (0.0, 0.102, 0.115), 0.007, n=8)
    for way in (-1, 1):
        kit.torus(p, COPPER, (way * 0.02, 0.108, 0.115), 0.018, 0.0065, axis=AHEAD, n=8, m=4)


def _horn(p):
    """The bent horn on its turntable."""
    with p.part("Horn", pivot=(0.0, 0.0, 0.163), kind="spin", axis="z", limit=360):
        kit.turned(p, [(0.163 - kit.SEAT, 0.036), (0.172, 0.036), (0.176, 0.026)], [GOLD, GOLD], n=12)
        neck = [(0.0, 0.0, 0.172), (0.0, 0.0, 0.186), (0.0, 0.026, 0.204), (0.0, 0.026, 0.222), (0.0, 0.006, HORN_Z), (0.0, -0.02, HORN_Z)]
        kit.sweep(p, GOLD, neck, (0.017, 0.017, 0.017, 0.018, 0.02, 0.022), n=8)
        flare = [(0.012, 0.022), (0.045, 0.029), (0.075, 0.045), (0.098, 0.072), (0.104, 0.074), (0.103, 0.064), (0.08, 0.036),
                 (0.05, 0.018)]
        kit.turned(p, flare, [GOLD, GOLD, GOLD, COPPER, COPPER, TRIM, BLACK], origin=(0.0, 0.0, HORN_Z), axis=AHEAD, n=10,
                   caps=(GOLD, BLACK))
        kit.disc(p, AMBER, (0.0, 0.04, 0.212), 0.009, 0.01, axis=(0, 1, 0), n=6)


@piece("Lure01")
def noise_lure():
    """Noise lure, 0.22 x 0.23 x 0.31. Squat tripod; clockwork drum r 0.07 with a speaker grille, a dial, a side vent and a wind-up key; a bent
    brass horn r 0.074 on a turntable that turns."""
    p = kit.Prop("SG_Lure_01")
    _lure_legs(p)
    _lure_drum(p)
    _horn(p)
    p.emit("sound", "Noise", pos=(0.0, -0.11, HORN_Z), event="mobile_ring", loop=True, loudness=0.8, when="on")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
