"""Power and implant gadgets (SG_): the hand cells, the block cell, the cell charger, the implant injector and the two implants.

Run:  blender --python art/scripts/gadget_power.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

TRIM, GREY, LIME, RUBBER = "office_dark", "metal_galv", "hi_vis", "rubber"
BLUE, YELLOW, ACCENT = "truck_blue", "paint_yellow", "basket_orange"   # case colors and the block cell's latch tips
CYAN, GREEN, SCREEN, AMBER, RED = "glow_cyan", "glow_green", "screen", "glow_amber", "glow_red"
GOLD, COPPER, DARK, BLACK = "gold", "copper", "metal_dark", "black"
WHITE, TEAL, GLASS, CUSHION = "enamel_white", "trailer_teal", "clear_glass", "fabric_red"

PIECES, piece = kit.lib.registry()


def _front(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the front."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, 0, 1), outline, marks, depth)


def _back(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the back."""
    kit.slab(p, colour, centre, (-1, 0, 0), (0, 0, 1), outline, marks, depth)


def _panel(colour, width, height, cut=0.0):
    """The outline of a plate about its middle."""
    return kit.oblong(colour, 0.0, 0.0, width, height, cut)[1]


# ---- hand cells ---------------------------------------------------------------------------------------------------------------------

CELL_X, CELL_R = 0.034, 0.025


def _hand_cell(p, x, body, bars):
    """One slim cell: shoe, contact ring, body with its slot window and label, contact ring, cap and terminal."""
    at = (x, 0.0, 0.0)
    turn = pi / 12
    kit.turned(p, [(0.0, 0.022), (0.004, CELL_R), (0.015, CELL_R)], RUBBER, origin=at, n=12, phase=turn)
    kit.turned(p, [(0.013, 0.0235), (0.022, 0.0235)], COPPER, origin=at, n=12, phase=turn)
    kit.turned(p, [(0.02, CELL_R), (0.088, CELL_R)], body, origin=at, n=12, phase=turn)
    kit.turned(p, [(0.086, 0.0235), (0.095, 0.0235)], COPPER, origin=at, n=12, phase=turn)
    kit.turned(p, [(0.093, CELL_R), (0.1, CELL_R), (0.105, 0.019)], RUBBER, origin=at, n=12, phase=turn)
    kit.turned(p, [(0.103, 0.011), (0.115, 0.0105), (0.119, 0.007)], GREY, origin=at, n=8)
    marks = [kit.oblong(BLACK, 0.0, 0.0, 0.0115, 0.052, 0.002)]
    marks += [kit.oblong(colour, 0.0, -0.018 + 0.012 * i, 0.008, 0.008) for i, colour in enumerate(bars) if colour]
    _front(p, TRIM, (x, -0.0262, 0.054), _panel(TRIM, 0.0175, 0.06, 0.004), marks, depth=0.004)
    _back(p, LIME, (x, 0.0255, 0.054), _panel(LIME, 0.0125, 0.046, 0.003), kit.bar_marks(BLACK, 0.0, 0.0, 0.008, 0.03, 4), depth=0.003)


@piece("HandCell01")
def hand_cells():
    """Hand cells, two, 0.12 x 0.05 x 0.12. Two cells r 0.025 side by side, each with a rubber shoe and cap, two copper contact rings,
    a slot window with charge bars and a terminal; the left one is charged, the right one spent and dark; a rubber clip joins them."""
    p = kit.Prop("SG_HandCell_01")
    _hand_cell(p, -CELL_X, BLUE, (GREEN, GREEN, GREEN, GREEN))
    _hand_cell(p, CELL_X, DARK, (RED, None, None, None))
    kit.chip(p, RUBBER, (-0.0115, -0.0065, 0.036), (0.0115, 0.0065, 0.082), 0.004, plane="y")
    p.emit("light", "Charge", pos=(-CELL_X, -0.032, 0.054), colour="cool", range=0.3, intensity=0.3, flicker=False, when="on",
           shape="point")
    return p


# ---- block cell ---------------------------------------------------------------------------------------------------------------------

LUG_Y, LUG_Z = 0.018, 0.197


def _block_body(p):
    """The cut-corner block on four rubber feet, with its lit windows, side latches, terminals and vent."""
    kit.block(p, YELLOW, (-0.102, -0.074, 0.016), (0.102, 0.074, 0.185), cut=0.028)
    for x in (-0.078, 0.078):
        for y in (-0.052, 0.052):
            kit.chip(p, RUBBER, (x - 0.028, y - 0.026, 0.0), (x + 0.028, y + 0.026, 0.028), 0.012)
    window = [kit.oblong(BLACK, 0.0, 0.0, 0.11, 0.074, 0.01), *kit.bar_marks(CYAN, -0.008, 0.0, 0.074, 0.05, 4, share=0.66, upright=True),
              kit.oblong(CYAN, 0.042, 0.0, 0.008, 0.022)]
    _front(p, TRIM, (0.0, -0.0765, 0.1), _panel(TRIM, 0.134, 0.098, 0.018), window, depth=0.005)
    _back(p, TRIM, (0.0, 0.0765, 0.1), _panel(TRIM, 0.134, 0.098, 0.018), window, depth=0.005)
    for side in (-1, 1):
        x = side * 0.104
        kit.chip(p, TRIM, (x - 0.005, -0.026, 0.085), (x + 0.005, 0.026, 0.108), 0.003, plane="x")
        kit.chip(p, TRIM, (x - 0.005, -0.02, 0.138), (x + 0.005, 0.02, 0.172), 0.003, plane="x")
        clip = [(-0.016, 0.096), (0.016, 0.096), (0.013, 0.152), (-0.013, 0.152)]
        kit.prism(p, GREY, clip, x + side * 0.004 - 0.003, x + side * 0.004 + 0.003, bevel=0.001, plane="x")
        kit.turned(p, [(-0.019, 0.0062), (0.019, 0.0062)], ACCENT, origin=(x + side * 0.006, 0.0, 0.1), axis=(0, 1, 0), n=4)


def _block_top(p):
    """The deck with its two terminal posts, the vent slots and the handle's lugs."""
    kit.chip(p, TRIM, (-0.074, -0.06, 0.183), (0.074, 0.06, 0.191), 0.016)
    for x, ring in ((-0.038, "label_red"), (0.038, BLACK)):
        at = (x, -0.033, 0.0)
        kit.turned(p, [(0.189, 0.021), (0.196, 0.021)], ring, origin=at, n=8)
        kit.turned(p, [(0.194, 0.0145), (0.21, 0.013), (0.215, 0.009)], COPPER, origin=at, n=8)
    kit.fins(p, GREY, (0.0, 0.028, 0.1925), (0.0, 0.012, 0.0), 3, (0.08, 0.005, 0.005))
    for side in (-1, 1):
        x = side * 0.086
        kit.chip(p, TRIM, (x - 0.011, LUG_Y - 0.014, 0.176), (x + 0.011, LUG_Y + 0.014, 0.205), 0.007, plane="x")


def _block_handle(p):
    """The bail with its grip, which folds to the back."""
    with p.part("Handle", pivot=(0.0, LUG_Y, LUG_Z), kind="hinge", axis="x", limit=-72):
        path = [(-0.087, LUG_Y, LUG_Z), (-0.087, LUG_Y, 0.232), (-0.066, LUG_Y, 0.25), (0.066, LUG_Y, 0.25), (0.087, LUG_Y, 0.232),
                (0.087, LUG_Y, LUG_Z)]
        kit.sweep(p, GREY, path, 0.0078, n=4)
        for side in (-1, 1):
            kit.disc(p, ACCENT, (side * 0.092, LUG_Y, LUG_Z), 0.0095, 0.016, axis=(1, 0, 0), n=6)
        kit.turned(p, [(-0.058, 0.011), (-0.048, 0.0155), (0.048, 0.0155), (0.058, 0.011)], RUBBER, origin=(0.0, LUG_Y, 0.25),
                   axis=(1, 0, 0), n=8)


@piece("BlockCell01")
def block_cell():
    """Block cell with a handle, 0.22 x 0.16 x 0.26. Cut-corner block 0.204 x 0.148 x 0.17 on four rubber feet; lit charge windows
    front and back; a clip latch on each side; two copper terminals and a vent on top; folding handle with a grip 0.031 thick."""
    p = kit.Prop("SG_BlockCell_01")
    _block_body(p)
    _block_top(p)
    _block_handle(p)
    p.emit("light", "Window", pos=(0.0, -0.082, 0.1), colour="cool", range=0.6, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- cell charger -----------------------------------------------------------------------------------------------------------------

WELL_X = (-0.119, -0.043, 0.033, 0.109)
WELL_Y, DECK_Z = 0.012, 0.07
LOADS = ((RED,), (AMBER, AMBER), (GREEN, GREEN, GREEN, GREEN))


def _dock(p):
    """The dock with its sloped front, the four socket collars, a lamp before each, the vents and the empty well's contacts."""
    side = [(-0.082, 0.0), (0.063, 0.0), (0.069, 0.008), (0.069, DECK_Z - 0.008), (0.061, DECK_Z), (-0.038, DECK_Z), (-0.082, 0.028)]
    kit.prism(p, TRIM, side, -0.157, 0.147, bevel=0.006, plane="x")
    slope = Vector((0.0, 0.044, 0.042)).normalized()
    for x, lamp in zip(WELL_X, (RED, AMBER, GREEN, BLACK)):
        kit.ring_solid(p, [GREY, GREY, DARK, DARK], (x, WELL_Y, 0.0), (0, 0, 1),
                       [(DECK_Z - 0.002, 0.035), (0.092, 0.0335), (0.092, 0.03), (DECK_Z - 0.002, 0.03)], n=10)
        marks = [kit.dot_mark(BLACK, 0.0, 0.0, 0.0115, 8), kit.dot_mark(lamp, 0.0, 0.0, 0.008, 8)]
        kit.slab(p, GREY, (x, -0.0612, 0.0505), (1, 0, 0), slope, _panel(GREY, 0.032, 0.028, 0.007), marks, depth=0.006)
    for dx in (-0.01, 0.01):
        kit.chip(p, COPPER, (WELL_X[3] + dx - 0.0045, WELL_Y - 0.01, DECK_Z - 0.001), (WELL_X[3] + dx + 0.0045, WELL_Y + 0.01, 0.079),
                 0.002, plane="y")
    _back(p, GREY, (-0.04, 0.0705, 0.036), _panel(GREY, 0.14, 0.034, 0.008), kit.bar_marks(BLACK, 0.0, 0.0, 0.11, 0.022, 7,
                                                                                          upright=True))
    kit.slab(p, LIME, (-0.1585, -0.004, 0.036), (0, -1, 0), (0, 0, 1), _panel(LIME, 0.064, 0.03, 0.006),
             kit.bar_marks(BLACK, 0.0, 0.0, 0.044, 0.018, 3, upright=True), depth=0.004)


def _charger_cell(p, k, bars):
    """One of the cells in its socket, showing its charge; it lifts out."""
    x = WELL_X[k]
    at = (x, WELL_Y, 0.0)
    with p.part(f"Cell{k + 1}", pivot=(x, WELL_Y, DECK_Z), kind="slide", axis="z", limit=0.04):
        kit.turned(p, [(DECK_Z - kit.SEAT, 0.0265), (0.078, 0.028), (0.168, 0.028)], [COPPER, BLUE], origin=at, n=10)
        kit.turned(p, [(0.166, 0.0295), (0.182, 0.0295), (0.19, 0.022)], RUBBER, origin=at, n=10)
        kit.turned(p, [(0.188, 0.012), (0.2, 0.0115), (0.204, 0.008)], GREY, origin=at, n=6)
        marks = [kit.oblong(BLACK, 0.0, 0.0, 0.0125, 0.058, 0.002)]
        marks += [kit.oblong(colour, 0.0, -0.0195 + 0.013 * i, 0.0095, 0.0095) for i, colour in enumerate(bars)]
        _front(p, TRIM, (x, WELL_Y - 0.0288, 0.131), _panel(TRIM, 0.019, 0.066, 0.004), marks, depth=0.004)


def _lead(p):
    """The cable out of the back, round to its plug lying on the desk."""
    lead = [(0.11, 0.066, 0.028), (0.127, 0.087, 0.012), (0.157, 0.09, 0.008), (0.171, 0.064, 0.008), (0.169, 0.014, 0.0085)]
    kit.cable(p, RUBBER, lead, 0.0062, plug=RUBBER, plug_radius=0.0085)
    kit.chip(p, WHITE, (0.156, -0.026, 0.0), (0.182, 0.016, 0.022), 0.006, plane="y")
    for x in (0.163, 0.175):
        kit.chip(p, GOLD, (x - 0.0022, -0.046, 0.006), (x + 0.0022, -0.024, 0.016), 0.001, plane="x")


@piece("CellCharger01")
def cell_charger():
    """Cell charger, 0.34 x 0.20 x 0.20. Dock 0.30 x 0.15 x 0.07 with a sloped front; four socket collars, three with cells r 0.028
    (one bar, two bars, full) that lift out and the fourth showing its contacts; a lamp before each; cable and plug at the right."""
    p = kit.Prop("SG_CellCharger_01")
    _dock(p)
    for k, bars in enumerate(LOADS):
        _charger_cell(p, k, bars)
    _lead(p)
    p.emit("light", "Lamps", pos=(0.033, -0.07, 0.055), colour="cool", range=0.5, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- implant injector -----------------------------------------------------------------------------------------------------------

LIFT = 0.025                     # m: what a grip long enough for a hand adds under the injector's barrel
BORE_Z, BORE_R = 0.106 + LIFT, 0.0095   # m: the middle of the barrel and its bore


def _injector_grip(p):
    """The cell in the foot, the grip, the trigger and its guard."""
    kit.chip(p, WHITE, (-0.027, -0.012, 0.0), (0.027, 0.066, 0.026), 0.012)
    for side in (-1, 1):
        kit.slab(p, TEAL, (side * 0.0278, 0.027, 0.013), (0, side, 0), (0, 0, 1), _panel(TEAL, 0.05, 0.016, 0.004),
                 [kit.oblong(GREEN, 0.0, 0.0, 0.032, 0.007)], depth=0.004)
    kit.grip(p, TEAL, (0.0, 0.016, 0.092 + LIFT), (0.0, 0.033, 0.022), 0.03, 0.036, ridges=3)
    kit.trigger_guard(p, WHITE, (0.0, -0.032, 0.088 + LIFT), (0.0, 0.024, 0.045 + LIFT), radius=0.0042)
    blade = [(-0.017, 0.088), (-0.004, 0.088), (-0.003, 0.07), (0.003, 0.057), (-0.006, 0.056), (-0.015, 0.071)]
    kit.prism(p, LIME, [(y, z + LIFT) for y, z in blade], -0.0048, 0.0048, bevel=0.0012, plane="x")


def _injector_body(p):
    """The barrel, the needle in its short guard and the dose marks on the sides."""
    ahead = (0, -1, 0)
    # a bored tube: the plunger's piston rides inside it
    wall = [(0.0, BORE_R), (0.0, 0.018), (0.009, 0.0265), (0.072, 0.0265), (0.084, 0.0265), (0.094, 0.021), (0.104, 0.019),
            (0.104, BORE_R)]
    kit.ring_solid(p, [WHITE, WHITE, WHITE, TEAL, WHITE, WHITE, WHITE, DARK], (0.0, 0.055, BORE_Z), ahead, wall, n=12, phase=pi / 12)
    kit.turned(p, [(0.0, 0.0155), (0.009, 0.0155), (0.024, 0.009)], [GREY, GREY], origin=(0.0, -0.046, BORE_Z), axis=ahead, n=10)
    kit.turned(p, [(0.0, 0.0026), (0.012, 0.0024), (0.022, 0.0006)], GREY, origin=(0.0, -0.067, BORE_Z), axis=ahead, n=6)
    for side in (-1, 1):
        dose = [kit.oblong(TEAL, 0.0, 0.0, 0.058, 0.02, 0.005),
                *kit.bar_marks(WHITE, 0.0, 0.0, 0.046, 0.01, 5, share=0.35, upright=True)]
        kit.slab(p, TEAL, (side * 0.0268, 0.012, BORE_Z), (0, side, 0), (0, 0, 1), _panel(TEAL, 0.064, 0.024, 0.006), dose, depth=0.004)


def _vial(p):
    """The glass vial standing on top, with its lit fluid."""
    at = (0.0, -0.004, 0.0)
    kit.turned(p, [(0.128 + LIFT, 0.0175), (0.14 + LIFT, 0.0175)], TEAL, origin=at, n=10)
    kit.turned(p, [(0.14 + LIFT, 0.0095), (0.158 + LIFT, 0.0095)], CYAN, origin=at, n=8)
    kit.turned(p, [(0.138 + LIFT, 0.0145), (0.161 + LIFT, 0.0145), (0.166 + LIFT, 0.01)], GLASS, origin=at, n=8)
    kit.turned(p, [(0.163 + LIFT, 0.0125), (0.171 + LIFT, 0.0125), (0.174 + LIFT, 0.008)], GREY, origin=at, n=8)


@piece("Injector01")
def implant_injector():
    """Implant injector, 0.06 x 0.18 x 0.20. Cell foot; grip 0.03 x 0.036, 0.095 long, with trigger and guard; barrel r 0.0265 along Y with dose
    marks; glass vial with lit fluid upright on top; needle in a short guard in front; plunger with a thumb disc at the back, which
    slides in."""
    p = kit.Prop("SG_Injector_01")
    _injector_grip(p)
    _injector_body(p)
    _vial(p)
    with p.part("Plunger", pivot=(0.0, 0.055, BORE_Z), kind="slide", axis="y", limit=-0.016):
        kit.turned(p, [(0.036, 0.0065), (0.087, 0.0065)], GREY, origin=(0.0, 0.0, BORE_Z), axis=(0, 1, 0), n=8)
        kit.turned(p, [(0.034, BORE_R + kit.SEAT), (0.041, BORE_R + kit.SEAT)], RUBBER, origin=(0.0, 0.0, BORE_Z), axis=(0, 1, 0),
                   n=12, phase=pi / 12)
        kit.disc(p, LIME, (0.0, 0.0885, BORE_Z), 0.019, 0.008, axis=(0, 1, 0), n=10, bevel=0.002)
    p.emit("light", "Vial", pos=(0.0, -0.004, 0.15 + LIFT), colour="cool", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- nerve implant in its case --------------------------------------------------------------------------------------------------

LID_Y, LID_Z = 0.032, 0.029


def _implant_case(p):
    """The case's tray with its latch, side strips and hinge barrels, and the cushion."""
    kit.block(p, DARK, (-0.064, -0.039, 0.0), (0.064, 0.029, 0.028), cut=0.012)
    kit.prism(p, CUSHION, kit.chamfered(0.0, -0.008, 0.053, 0.0245, 0.01), 0.025, 0.0325, bevel=0.003)
    kit.chip(p, GOLD, (-0.012, -0.043, 0.012), (0.012, -0.037, 0.027), 0.003, plane="y")
    _front(p, GOLD, (-0.038, -0.0395, 0.013), _panel(GOLD, 0.024, 0.009, 0.002), depth=0.003)
    _front(p, GOLD, (0.038, -0.0395, 0.013), _panel(GOLD, 0.024, 0.009, 0.002), depth=0.003)
    for x in (-0.042, 0.042):
        kit.chip(p, DARK, (x - 0.01, 0.024, 0.012), (x + 0.01, 0.034, LID_Z - 0.001), 0.002, plane="x")
        kit.disc(p, GOLD, (x, LID_Y, LID_Z), 0.0048, 0.022, axis=(1, 0, 0), n=6)


def _chip(p):
    """The implant: a chip with a gold frame, a lit eye and six curled legs down into the cushion."""
    mid = -0.008
    kit.prism(p, BLACK, kit.chamfered(0.0, mid, 0.022, 0.022, 0.008), 0.038, 0.049, bevel=0.0025)
    top = [kit.oblong(GOLD, 0.0, 0.0, 0.031, 0.031, 0.008), kit.dot_mark(BLACK, 0.0, 0.0, 0.0115, 8)]
    kit.slab(p, BLACK, (0.0, mid, 0.0498), (1, 0, 0), (0, 1, 0), _panel(BLACK, 0.036, 0.036, 0.01), top, depth=0.002)
    kit.ball(p, RED, (0.0, mid, 0.05), 0.0085, n=8, squash=0.8)
    for side in (-1, 1):
        for y, splay in ((-0.015, -0.006), (0.0, 0.0), (0.015, 0.006)):
            path = [(side * 0.018, mid + y, 0.043), (side * 0.032, mid + y + splay * 0.6, 0.05),
                    (side * 0.043, mid + y + splay, 0.042), (side * 0.043, mid + y + splay, 0.032),
                    (side * 0.035, mid + y + splay, 0.031)]
            kit.sweep(p, GREY, path, (0.0034, 0.0032, 0.0028, 0.0024, 0.0012), n=4)


def _implant_lid(p):
    """The lid: walls, top, the nerve chart inside and a gold badge outside."""
    with p.part("Lid", pivot=(0.0, LID_Y, LID_Z), kind="hinge", axis="x", limit=-90, rest=-90):
        kit.disc(p, DARK, (0.0, LID_Y, LID_Z), 0.0048, 0.064, axis=(1, 0, 0), n=6)
        kit.chip(p, DARK, (-0.028, 0.022, 0.0305), (0.028, LID_Y, 0.037), 0.001, plane="x")
        outer = kit.chamfered(0.0, -0.008, 0.064, 0.034, 0.012)
        kit.lib.frame(p, DARK, outer, kit.chamfered(0.0, -0.008, 0.056, 0.026, 0.008), 0.0292, 0.06, plane="z")
        kit.prism(p, DARK, kit.chamfered(0.0, -0.008, 0.065, 0.035, 0.0125), 0.058, 0.065, bevel=0.002)
        chart = [kit.wave_mark(CYAN, 0.0, 0.004, 0.084, 0.026, 0.0035), kit.oblong(GREEN, -0.02, -0.018, 0.034, 0.005),
                 kit.oblong(GOLD, 0.028, -0.018, 0.016, 0.005)]
        kit.slab(p, SCREEN, (0.0, -0.008, 0.0565), (1, 0, 0), (0, -1, 0), _panel(SCREEN, 0.114, 0.054, 0.006), chart, depth=0.004)
        kit.slab(p, GOLD, (0.0, -0.008, 0.067), (1, 0, 0), (0, 1, 0), _panel(GOLD, 0.046, 0.03, 0.009),
                 [kit.dot_mark(DARK, 0.0, 0.0, 0.009, 8)], depth=0.003)


@piece("Implant01")
def nerve_implant():
    """Nerve implant in its case, 0.13 x 0.10 x 0.10. Tray 0.128 x 0.074 x 0.028 with latch and hinge; cushion; chip 0.044 square with a
    lit eye and six curled legs; lid with a nerve chart inside, open 90 degrees."""
    p = kit.Prop("SG_Implant_01")
    _implant_case(p)
    _chip(p)
    _implant_lid(p)
    p.emit("light", "Eye", pos=(0.0, -0.005, 0.058), colour="warm", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


# ---- eye implant on a stand -------------------------------------------------------------------------------------------------------

EYE_Z, EYE_R = 0.087, 0.03
# the cup's fingers as (radius, height): the front one stops under the lens, the two behind reach higher
FRONT_FINGER = ((0.009, 0.042), (0.025, 0.053), (0.029, 0.064), (0.027, 0.069))
SIDE_FINGER = ((0.009, 0.042), (0.025, 0.053), (0.0325, 0.064), (0.0315, 0.092))


def _stand(p):
    """The base with its lit ring, the stem and the three-finger cup."""
    kit.turned(p, [(0.0, 0.031), (0.005, 0.033), (0.011, 0.029)], DARK, n=14)
    kit.torus(p, CYAN, (0.0, 0.0, 0.009), 0.026, 0.0028, n=14, m=4)
    kit.turned(p, [(0.009, 0.014), (0.017, 0.009), (0.038, 0.008), (0.045, 0.015), (0.05, 0.012)], [GOLD, GOLD, GOLD, DARK], n=10)
    for degrees, finger in ((-90, FRONT_FINGER), (30, SIDE_FINGER), (150, SIDE_FINGER)):
        c, s = cos(degrees * pi / 180), sin(degrees * pi / 180)
        path = [(c * r, s * r, z) for r, z in finger]
        kit.sweep(p, GOLD, path, (0.0062, 0.0055, 0.0048, 0.0034), n=5)


def _eyeball(p):
    """The metal eye: ball, seam band, lens ring and lit iris, and the plug at the back."""
    ahead = (0, -1, 0)
    centre = (0.0, 0.0, EYE_Z)
    shares = (-0.95, -0.72, -0.38, 0.0, 0.38, 0.72, 0.9)
    profile = [(s * EYE_R, (1.0 - s * s) ** 0.5 * EYE_R) for s in shares]
    kit.turned(p, profile, GREY, origin=centre, axis=ahead, n=12, caps=(DARK, DARK))
    kit.torus(p, DARK, centre, EYE_R - 0.0008, 0.0022, axis=(1, 0, 0), n=14, m=4)
    kit.turned(p, [(0.022, 0.02), (0.033, 0.019), (0.0355, 0.0155)], [GOLD, GOLD], origin=centre, axis=ahead, n=12,
               caps=(GOLD, BLACK))
    kit.torus(p, CYAN, (0.0, -0.0358, EYE_Z), 0.0095, 0.0027, axis=ahead, n=10, m=4)
    kit.turned(p, [(0.034, 0.0052), (0.0385, 0.0035)], "navy", origin=centre, axis=ahead, n=8)
    kit.turned(p, [(0.024, 0.0125), (0.03, 0.0125), (0.034, 0.0075)], [COPPER, COPPER], origin=centre, axis=(0, 1, 0), n=8)


def _wires(p):
    """Three wires from the plug down into sockets on the base."""
    for x, colour in ((-0.016, "label_red"), (0.0, "label_blue"), (0.016, "paint_yellow")):
        path = [(x * 0.3, 0.032, EYE_Z), (x * 0.8, 0.0345, 0.07), (x, 0.032, 0.04), (x, 0.022, 0.009)]
        kit.sweep(p, colour, path, 0.0024, n=4)
        kit.turned(p, [(0.008, 0.0048), (0.017, 0.004)], DARK, origin=(x, 0.022, 0.0), n=6)


@piece("Implant02")
def eye_implant():
    """Eye implant on a stand, 0.07 x 0.07 x 0.12. Base r 0.033 with a lit ring; stem; three gold fingers holding a metal eyeball
    r 0.03 with a lens ring and lit iris; plug at the back with three wires into sockets on the base."""
    p = kit.Prop("SG_Implant_02")
    _stand(p)
    _eyeball(p)
    _wires(p)
    p.emit("light", "Iris", pos=(0.0, -0.04, EYE_Z), colour="cool", range=0.3, intensity=0.4, flicker=False, when="on", shape="point")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
