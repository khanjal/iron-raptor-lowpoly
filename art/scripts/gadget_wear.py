"""Projectors and wrist gear (SG_): the pocket and tripod holo projectors, the wrist computer and the forearm unit.

Run:  blender --python art/scripts/gadget_wear.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

TRIM, GREY, LIME, RUBBER, BLACK = "office_dark", "metal_galv", "hi_vis", "rubber", "black"
CYAN, GREEN, AMBER, WHITE, BEAM = "glow_cyan", "glow_green", "glow_amber", "glow_white", "clear_cyan"
YELLOW, ORANGE, BLUE, SCREEN = "paint_yellow", "basket_orange", "truck_blue", "screen"
GOLD, COPPER, DARK, LEATHER = "gold", "copper", "metal_dark", "leather_brown"

PIECES, piece = kit.lib.registry()


def _rect(colour, width, height, cut=0.0):
    """The outline of a plate about its middle."""
    return kit.oblong(colour, 0.0, 0.0, width, height, cut)[1]


def _side_plate(p, colour, x, way, centre, size, marks=()):
    """A painted plate on a side, looking toward +X (way 1) or -X (-1); `centre` is (y, z) and `size` (width, height)."""
    kit.slab(p, colour, (x, centre[0], centre[1]), (0, way, 0), (0, 0, 1), _rect(colour, size[0], size[1], 0.003), marks)


# ---- pocket projector: a globe --------------------------------------------------------------------------------------------------------

GLOBE_Z, GLOBE_R = 0.232, 0.066


def _puck(p):
    """The puck: rubber foot, case with a cut shoulder, lens in a ring, keys and a cell window in front, vents behind."""
    profile = [(0.0, 0.062), (0.007, 0.07), (0.012, 0.067), (0.034, 0.067), (0.048, 0.052)]
    kit.turned(p, profile, [RUBBER, RUBBER, YELLOW, TRIM], n=12, phase=pi / 12, caps=(RUBBER, TRIM))
    kit.ring_solid(p, GREY, (0.0, 0.0, 0.0), (0, 0, 1), [(0.044, 0.034), (0.056, 0.031), (0.056, 0.022), (0.044, 0.022)], n=12)
    kit.turned(p, [(0.044, 0.024), (0.053, 0.023), (0.06, 0.012)], [CYAN, CYAN], n=12, caps=(CYAN, WHITE))
    marks = kit.bar_marks(GREEN, 0.0, 0.0, 0.026, 0.01, 3, share=0.65, upright=True)
    kit.slab(p, BLACK, (0.0, -0.0665, 0.023), (1, 0, 0), (0, 0, 1), _rect(BLACK, 0.032, 0.018, 0.004), marks)
    for way in (-1, 1):
        kit.disc(p, GREY, (way * 0.0335, -0.058, 0.023), 0.0075, 0.012, axis=(way * 0.5, -0.866, 0.0), n=8)
    kit.slab(p, GREY, (0.0, 0.0665, 0.023), (-1, 0, 0), (0, 0, 1), _rect(GREY, 0.034, 0.018, 0.003),
             kit.bar_marks(BLACK, 0.0, 0.0, 0.026, 0.012, 3, upright=True))


def _wire_globe(p):
    """A wire globe of meridians and parallels on its axis, with a solid lit heart, standing in the top of the beam."""
    centre = (0.0, 0.0, GLOBE_Z)
    for k in range(3):
        a = pi * k / 3 + pi / 12
        kit.torus(p, CYAN, centre, GLOBE_R, 0.0022, axis=(cos(a), sin(a), 0.0), n=18, m=3)
    for lat in (-0.6, 0.0, 0.6):
        kit.torus(p, CYAN, (0.0, 0.0, GLOBE_Z + GLOBE_R * sin(lat)), GLOBE_R * cos(lat), 0.0022, n=18, m=3)
    kit.turned(p, [(-GLOBE_R - 0.002, 0.0028), (GLOBE_R + 0.002, 0.0028)], CYAN, origin=centre, n=4)
    for side in (-1, 1):
        kit.ball(p, WHITE, (0.0, 0.0, GLOBE_Z + side * GLOBE_R), 0.006, n=6)
    kit.ball(p, WHITE, centre, 0.022, n=8)
    kit.torus(p, AMBER, centre, 0.034, 0.0026, axis=(0.45, 0.0, 1.0), n=14, m=3)
    for way in (-1, 1):
        kit.sweep(p, AMBER, [centre, (way * 0.031, 0.0, GLOBE_Z - way * 0.014)], 0.0018, n=3)


@piece("HoloProjector01")
def pocket_projector():
    """Pocket projector, 0.14 x 0.14 x 0.30. Puck r 0.07 x 0.048 with lens ring, keys, cell window and vents; see-through cone of light
    from the lens (z 0.052-0.175); wire globe r 0.066 about z 0.232 with a solid heart and its ring."""
    p = kit.Prop("SG_HoloProjector_01")
    _puck(p)
    kit.turned(p, [(0.055, 0.019), (0.176, 0.052)], BEAM, n=12)
    _wire_globe(p)
    p.emit("light", "Globe", pos=(0.0, 0.0, GLOBE_Z), colour="cool", range=1.0, intensity=0.7, flicker=True, when="on", shape="point")
    return p


# ---- tripod projector: a terrain map --------------------------------------------------------------------------------------------------

HUB_Z, FOOT_R = 0.39, 0.29
SHEET_Z, SHEET_HALF = 0.648, 0.25
# (x, y, radius, height) of the hills on the map
HILLS = ((-0.11, 0.09, 0.105, 0.072), (-0.015, 0.14, 0.07, 0.045), (0.12, -0.075, 0.095, 0.058), (-0.13, -0.13, 0.062, 0.03),
         (0.15, 0.13, 0.055, 0.026))


def _tripod(p):
    """Three legs of two sections with collars and rubber feet, the centre column, and stays from a sleeve on it to each leg."""
    kit.turned(p, [(0.204, 0.014), (0.49, 0.018)], GREY, n=8)
    kit.turned(p, [(HUB_Z - 0.03, 0.028), (HUB_Z, 0.045), (HUB_Z + 0.025, 0.03)], [TRIM, ORANGE], n=12)
    kit.turned(p, [(0.2, 0.02), (0.215, 0.028), (0.245, 0.02)], [TRIM, TRIM], n=8)
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        out = Vector((cos(a), sin(a), 0.0))
        top = out * 0.032 + Vector((0, 0, HUB_Z))
        foot = out * FOOT_R + Vector((0, 0, 0.012))
        middle = top.lerp(foot, 0.55)
        kit.sweep(p, TRIM, [top, middle], 0.016, n=6)
        kit.sweep(p, GREY, [middle, foot], 0.011, n=6)
        kit.sweep(p, ORANGE, [top.lerp(foot, 0.51), top.lerp(foot, 0.59)], 0.021, n=6)
        kit.turned(p, [(0.0, 0.026), (0.01, 0.026), (0.024, 0.013)], RUBBER, origin=out * FOOT_R, n=8)
        kit.sweep(p, GREY, [out * 0.018 + Vector((0, 0, 0.222)), top.lerp(foot, 0.45)], 0.0065, n=5)


def _head(p):
    """The head with its screen and dial in front, vents behind, and three lenses on top."""
    profile = [(0.48, 0.05), (0.5, 0.088), (0.55, 0.088), (0.565, 0.072)]
    kit.turned(p, profile, [TRIM, ORANGE, TRIM], n=12, phase=pi / 12, caps=(TRIM, TRIM))
    marks = [kit.oblong(SCREEN, -0.01, 0.0, 0.038, 0.028), kit.wave_mark(CYAN, -0.01, 0.0, 0.03, 0.018, 0.003),
             kit.dot_mark(LIME, 0.022, 0.0, 0.008, 8)]
    kit.slab(p, BLACK, (0.0, -0.0868, 0.525), (1, 0, 0), (0, 0, 1), _rect(BLACK, 0.064, 0.038, 0.006), marks)
    kit.slab(p, GREY, (0.0, 0.0868, 0.525), (-1, 0, 0), (0, 0, 1), _rect(GREY, 0.052, 0.034, 0.005),
             kit.bar_marks(BLACK, 0.0, 0.0, 0.04, 0.026, 3))
    kit.disc(p, GREY, (0.091, 0.0, 0.525), 0.02, 0.016, axis=(1, 0, 0), n=10, bevel=0.003)
    kit.disc(p, LIME, (0.101, 0.0, 0.525), 0.008, 0.008, axis=(1, 0, 0), n=8)
    kit.chip(p, GREY, (-0.096, -0.018, 0.507), (-0.082, 0.018, 0.542), 0.006, plane="x")
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        x, y = 0.04 * cos(a), 0.04 * sin(a)
        kit.turned(p, [(0.56, 0.023), (0.586, 0.021)], GREY, origin=(x, y, 0.0), n=8)
        kit.turned(p, [(0.583, 0.015), (0.592, 0.009)], CYAN, origin=(x, y, 0.0), n=8)


def _hill(p, x, y, radius, height):
    """One solid hill in three bands of light, its corners knocked about."""
    base = SHEET_Z + 0.009
    rings = []
    for share, wide, turn in ((0.0, 1.0, 0.0), (0.4, 0.68, 0.3), (0.75, 0.4, 0.1), (1.0, 0.1, 0.35)):
        rings.append([Vector((x + radius * wide * (1.0 if k % 2 else 0.82) * cos(2 * pi * k / 8 + turn),
                              y + radius * wide * (1.0 if k % 2 else 0.82) * sin(2 * pi * k / 8 + turn),
                              base + height * share)) for k in range(8)])
    kit.loft(p, rings, [GREEN, CYAN, WHITE], caps=(GREEN, WHITE))


def _map(p):
    """The see-through sheet with a grid and a river in it, the hills and the marker pinned on the highest."""
    grid = [kit.oblong(CYAN, off, 0.0, 0.004, 0.42) for off in (-0.16, 0.0, 0.16)]
    grid += [kit.oblong(CYAN, 0.0, off, 0.42, 0.004) for off in (-0.16, 0.16)]
    kit.slab(p, BEAM, (0.0, 0.0, SHEET_Z + 0.012), (1, 0, 0), (0, 1, 0), _rect(BEAM, 2 * SHEET_HALF, 2 * SHEET_HALF, 0.03), grid,
             depth=0.012)
    for hill in HILLS:
        _hill(p, *hill)
    x, y, _, height = HILLS[0]
    top = SHEET_Z + 0.009 + height
    kit.lib.rod(p, AMBER, (x, y, top - 0.004), (x, y, top + 0.02), 0.0035, n=4)
    kit.turned(p, [(top + 0.016, 0.003), (top + 0.043, 0.022), (top + 0.053, 0.008)], [AMBER, AMBER], origin=(x, y, 0.0), n=4)


@piece("HoloProjector02")
def tripod_projector():
    """Tripod projector, 0.55 x 0.50 x 0.78. Three two-section legs with feet at r 0.29 and stays to a sleeve on the column; head r 0.088
    with screen, vents and three lenses; a see-through beam opening from the lenses to a sheet 0.50 square at z 0.65-0.66, which carries
    five solid hills and a marker."""
    p = kit.Prop("SG_HoloProjector_02")
    _tripod(p)
    _head(p)
    kit.turned(p, [(0.59, 0.075), (SHEET_Z + 0.003, 0.31)], BEAM, n=4, phase=pi / 4)
    _map(p)
    p.emit("light", "Map", pos=(0.0, 0.0, 0.7), colour="cool", range=1.5, intensity=0.8, flicker=True, when="on", shape="point")
    return p


# ---- cuffs -----------------------------------------------------------------------------------------------------------------------------

GAP_FROM, GAP_TO = -55, 235     # degrees: the arc a cuff covers; the rest, underneath, is where the arm goes in
ARC = 0.819                     # sin 55: how far below its centre a cuff's ends reach, as a share of its half height


def _cuff(p, colours, ends, grow=0.0, wall=0.007, inset=0.0, steps=10):
    """An open band round the arm along Y. `ends` are (y, half width, half height, centre z) of its two ends, measured outside; `grow`
    makes it stand proud of that (a strap) and `inset` narrows the arc by that many degrees at each end. `colours` is one name per step round the arc, or one name."""
    rings = []
    start, stop = GAP_FROM + inset, GAP_TO - inset
    for i in range(steps + 1):
        a = (start + (stop - start) * i / steps) * pi / 180
        outer, inner = [], []
        for y, half_w, half_h, zc in ends:
            outer.append(Vector(((half_w + grow) * cos(a), y, zc + (half_h + grow) * sin(a))))
            inner.append(Vector(((half_w - wall) * cos(a), y, zc + (half_h - wall) * sin(a))))
        rings.append([outer[0], outer[1], inner[1], inner[0]])
    first = colours if isinstance(colours, str) else colours[0]
    kit.loft(p, rings, colours, caps=(first, first))


# ---- wrist computer ---------------------------------------------------------------------------------------------------------------------

WRIST_A, WRIST_B = 0.041, 0.034  # m: half width and height of the cuff, outside
WRIST_Z = WRIST_B * ARC
WRIST_HINGE = (0.0, 0.041, 0.0715)


def _wrist_case(p):
    """The cuff with rubber ends, side plates with cell window and buttons, the deck with its keys and the hinge lugs."""
    _cuff(p, [RUBBER, *[BLUE] * 8, RUBBER], ((-0.05, WRIST_A, WRIST_B, WRIST_Z), (0.05, WRIST_A, WRIST_B, WRIST_Z)))
    for way in (-1, 1):
        x = way * WRIST_A
        kit.chip(p, TRIM, (x - 0.004, -0.032, WRIST_Z - 0.012), (x + 0.004, 0.032, WRIST_Z + 0.014), 0.006, plane="x")
    _side_plate(p, BLACK, WRIST_A + 0.0048, 1, (0.0, WRIST_Z), (0.046, 0.016),
                kit.bar_marks(GREEN, 0.0, 0.0, 0.036, 0.009, 4, share=0.65, upright=True))
    for y in (-0.014, 0.014):
        kit.disc(p, LIME, (-WRIST_A - 0.004, y, WRIST_Z), 0.0065, 0.007, axis=(1, 0, 0), n=8)
    kit.chip(p, TRIM, (-0.037, -0.047, 0.056), (0.037, 0.047, 0.067), 0.006)
    keys = [*kit.key_marks(GREY, 0.0, -0.01, 0.056, 0.044, 4, 3), kit.oblong(LIME, 0.0, -0.041, 0.05, 0.007),
            kit.dot_mark(GREEN, 0.023, 0.022, 0.0035, 8)]
    kit.slab(p, BLACK, (0.0, 0.0, 0.0682), (1, 0, 0), (0, 1, 0), _rect(BLACK, 0.066, 0.09, 0.006), keys, depth=0.003)
    for x in (-0.026, 0.026):
        kit.chip(p, GREY, (x - 0.005, 0.035, 0.064), (x + 0.005, 0.048, 0.0745), 0.003, plane="x")


def _wrist_screen(p):
    """The flip-up screen: it stands open over the keys."""
    with p.part("Screen", pivot=WRIST_HINGE, kind="hinge", axis="x", limit=-68, rest=-68):
        kit.disc(p, GREY, WRIST_HINGE, 0.0045, 0.064, axis=(1, 0, 0), n=8)
        kit.chip(p, BLUE, (-0.038, -0.022, 0.0705), (0.038, 0.04, 0.0775), 0.008)
        marks = [kit.oblong(SCREEN, 0.0, 0.0, 0.064, 0.048), kit.wave_mark(CYAN, 0.0, 0.01, 0.054, 0.018, 0.0032),
                 *kit.bar_marks(GREEN, -0.014, -0.012, 0.028, 0.012, 3, share=0.6), kit.dot_mark(AMBER, 0.017, -0.012, 0.0065, 8)]
        kit.slab(p, TRIM, (0.0, 0.007, 0.0694), (1, 0, 0), (0, -1, 0), _rect(TRIM, 0.07, 0.054, 0.005), marks, depth=0.002)
        kit.slab(p, TRIM, (0.0, 0.007, 0.0785), (1, 0, 0), (0, 1, 0), _rect(TRIM, 0.052, 0.038, 0.006),
                 [kit.oblong(LIME, 0.0, 0.0, 0.04, 0.008), kit.dot_mark(CYAN, 0.0, 0.012, 0.004, 8)], depth=0.002)


@piece("WristUnit01")
def wrist_computer():
    """Wrist computer, 0.09 x 0.10 x 0.07 shut. C cuff 0.082 x 0.068 outside (arm room 0.068 x 0.054) with the gap below; side plates
    with cell window and two buttons; deck with keys on top; screen hinged at the back, standing open 68 degrees."""
    p = kit.Prop("SG_WristUnit_01")
    _wrist_case(p)
    _wrist_screen(p)
    p.emit("light", "Screen", pos=(0.0, 0.02, 0.1), colour="cool", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- forearm unit ---------------------------------------------------------------------------------------------------------------------------

STRAP = 0.004                    # m: how far a strap stands proud of the bracer
FRONT_END = (-0.118, 0.041, 0.034)
BACK_END = (0.118, 0.055, 0.045)
CELLS = (-0.014, 0.02, 0.054)    # m: where the three cells lie, along the arm
DISH_HINGE = (0.0, -0.094, 0.078)


def _bracer_at(y):
    """(y, half width, half height, centre z) of the bracer at y; the centre is set so that its straps stand on the floor."""
    share = (y - FRONT_END[0]) / (BACK_END[0] - FRONT_END[0])
    half_w, half_h = (a + (b - a) * share for a, b in zip(FRONT_END[1:], BACK_END[1:]))
    return y, half_w, half_h, (half_h + STRAP) * ARC


def _top(y):
    """The height of the bracer's back at y."""
    _, _, half_h, zc = _bracer_at(y)
    return zc + half_h


def _bracer(p):
    """The tapering leather bracer, its two straps with buckles and the copper bands at both ends."""
    _cuff(p, LEATHER, (_bracer_at(FRONT_END[0]), _bracer_at(BACK_END[0])), inset=1.0)
    for y in (-0.062, 0.082):
        _cuff(p, DARK, (_bracer_at(y - 0.011), _bracer_at(y + 0.011)), grow=STRAP, wall=0.0045)
        _, half_w, _, zc = _bracer_at(y)
        kit.chip(p, GOLD, (half_w, y - 0.014, zc - 0.012), (half_w + STRAP + 0.005, y + 0.014, zc + 0.012), 0.005, plane="x")
    for y0 in (FRONT_END[0] - 0.002, BACK_END[0] - 0.008):
        _cuff(p, COPPER, (_bracer_at(y0), _bracer_at(y0 + 0.01)), grow=0.002, wall=0.005, inset=2.0)
    _, half_w, _, zc = _bracer_at(0.012)
    rivets = [kit.dot_mark(COPPER, u, v, 0.004, 6) for u in (-0.033, 0.033) for v in (-0.01, 0.01)]
    slope = (BACK_END[1] - FRONT_END[1]) / (BACK_END[0] - FRONT_END[0])     # the plate lies along the taper
    kit.slab(p, GREY, (-half_w - 0.001, 0.012, zc), (slope, -1, 0), (0, 0, 1), _rect(GREY, 0.082, 0.032, 0.003), rivets)


def _cells(p):
    """Three cells across the arm in a row, each on its saddle with a lit band."""
    for y in CELLS:
        z = _top(y) + 0.0095
        kit.chip(p, DARK, (-0.022, y - 0.009, z - 0.016), (0.022, y + 0.009, z - 0.006), 0.003, plane="x")
        profile = [(-0.032, 0.008), (-0.028, 0.012), (-0.017, 0.012), (-0.007, 0.012), (0.007, 0.012), (0.017, 0.012),
                   (0.028, 0.012), (0.032, 0.008)]
        bands = [GOLD, GOLD, COPPER, GREEN, COPPER, GOLD, GOLD]
        kit.turned(p, profile, bands, origin=(0.0, y, z), axis=(1, 0, 0), n=8, caps=(GOLD, GOLD))


def _keys(p):
    """The key plate by the wrist, lying along the slope, and the lugs of the dish."""
    front, back = Vector((0.0, -0.093, _top(-0.093) + 0.0015)), Vector((0.0, -0.036, _top(-0.036) + 0.0015))
    along = back - front
    keys = [*kit.key_marks(GOLD, 0.0, -0.004, 0.038, 0.032, 3, 3), kit.oblong(AMBER, 0.0, 0.019, 0.03, 0.006)]
    kit.slab(p, BLACK, (front + back) / 2, (1, 0, 0), along, _rect(BLACK, 0.05, along.length, 0.006), keys, depth=0.006)
    for x in (-0.017, 0.017):
        kit.chip(p, GREY, (x - 0.004, DISH_HINGE[1] - 0.007, _top(DISH_HINGE[1]) - 0.004),
                 (x + 0.004, DISH_HINGE[1] + 0.007, DISH_HINGE[2] + 0.005), 0.003, plane="x")


def _dish(p):
    """The little dish on its arm: folded it lies over the keys, raised it looks ahead."""
    x, y, z = DISH_HINGE
    centre = (x, y + 0.024, z)
    with p.part("Dish", pivot=DISH_HINGE, kind="hinge", axis="x", limit=88, rest=88):
        kit.disc(p, GREY, DISH_HINGE, 0.0045, 0.044, axis=(1, 0, 0), n=8)
        kit.sweep(p, GREY, [DISH_HINGE, (x, y + 0.013, z + 0.001)], 0.0045, n=5)
        bowl = [(-0.004, 0.008), (0.004, 0.021), (0.008, 0.021), (0.002, 0.008)]
        kit.ring_solid(p, [COPPER, GOLD, DARK, DARK], centre, (0, 0, 1), bowl, n=12)
        kit.turned(p, [(-0.0045, 0.01), (0.0035, 0.01)], DARK, origin=centre, n=8)
        kit.lib.rod(p, GREY, centre, (centre[0], centre[1], z + 0.016), 0.0025, n=4)
        kit.ball(p, CYAN, (centre[0], centre[1], z + 0.018), 0.006, n=6)


def _coil_post(p):
    """The wound copper coil by the elbow and the lead from it along the side to the dish."""
    y = 0.096
    foot = _top(y) - 0.004
    kit.turned(p, [(foot, 0.012), (foot + 0.024, 0.01), (foot + 0.027, 0.006)], [DARK, GOLD], origin=(0.0, y, 0.0), n=8)
    kit.coil(p, COPPER, (0.0, y), (0.0128, 0.012), (foot + 0.007, foot + 0.02), 3, 0.0024, per_turn=7, n=3)
    path = [(0.008, y, foot + 0.009), (0.036, 0.062, _top(0.062) - 0.009), (0.035, -0.03, _top(-0.03) - 0.004),
            (0.024, -0.082, _top(-0.082) - 0.001), (0.016, DISH_HINGE[1], _top(DISH_HINGE[1]))]
    kit.cable(p, RUBBER, path, 0.0038, n=5)


@piece("WristUnit02")
def forearm_unit():
    """Forearm unit, 0.12 x 0.24 x 0.12. Leather bracer tapering from 0.082 wide at the wrist (arm room 0.068 x 0.054) to 0.11; two
    straps with buckles; riveted side plate; three cells on saddles; key plate; dish on a hinge by the wrist, raised; copper coil by the
    elbow with a lead to the dish."""
    p = kit.Prop("SG_WristUnit_02")
    _bracer(p)
    _cells(p)
    _keys(p)
    _dish(p)
    _coil_post(p)
    p.emit("light", "Cells", pos=(0.0, CELLS[1], _top(CELLS[1]) + 0.03), colour="cool", range=0.4, intensity=0.3, flicker=True,
           when="on", shape="point")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
