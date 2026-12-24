"""The farm yard's props and small structures (props_farm.py, interactive.py and contents.py build them).

Each builder names the real thing it follows. Things that open or carry are hollow and empty, with a slot where a game puts items.
"""

import math
import random

from mathutils import Vector

import common
import props_lib
from shapes import (hinge_barrel, BARK, BLACK, CLOTH_RED, HAY, HINGE, METAL_DARK, METAL_GALV, PAINT_WHITE, RUBBER, WOOD_DARK, WOOD_GREY, WOOD_LIGHT, chamfer_box,
                    disc_y, hull, prism_x, prism_y, tube)

Prop = props_lib.Prop
rod = props_lib.rod
INSIDE = "Inside"


# ===== mailbox ==================================================================================================
def arch_outline(half, base, straight, n=7):
    """The (x, z) outline of a tunnel shape: straight sides under a half circle."""
    pts = [(-half, base), (half, base)]
    for i in range(n):
        a = math.pi * i / (n - 1)
        pts.append((half * math.cos(a), base + straight + half * math.sin(a)))
    return pts


def mailbox_box(p):
    """The hollow arched tin box: a shell of strips, a floor liner and a closed back."""
    outer = arch_outline(0.1, 1.05, 0.1)
    inner = arch_outline(0.088, 1.062, 0.088)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        liner = METAL_DARK
        prism_y(p, liner, [outer[i], outer[j], inner[j], inner[i]], -0.199, 0.188)
    prism_y(p, METAL_DARK, outer, 0.188, 0.2)


def mailbox(ajar=0.0):
    """US rural mailbox: the round-topped tin box with its red flag, on a timber post with a braced arm."""
    p = Prop("GI_Mailbox_01")
    chamfer_box(p, WOOD_DARK, (0, 0.02, 0.515), (0.09, 0.09, 1.03), 0.018)
    chamfer_box(p, WOOD_DARK, (0, 0.0, 1.036), (0.15, 0.36, 0.028), 0.006)
    rod(p, WOOD_DARK, (0, -0.01, 0.78), (0, -0.14, 1.03), 0.05, 0.05)
    mailbox_box(p)
    p.cyl(METAL_GALV, (0.0915, 0.0, 1.2), 0.022, 0.025, n=12, axis="x")     # the flag's hub on the side of the box
    for s in (-1, 1):
        p.box(PAINT_WHITE, (s * 0.101, 0.09, 1.12), (0.004, 0.14, 0.05))
    y, z = -0.1995, 1.042                                                  # the flap's hinge, under the box's front lip
    hinge_barrel(p, METAL_GALV, (-0.1, y, z), (0.1, y, z), 0.008, False, knuckles=5)
    with p.part("Flap", pivot=(0.0, y, z), kind=HINGE, axis="x", limit=90, rest=ajar):
        hinge_barrel(p, METAL_GALV, (-0.1, y, z), (0.1, y, z), 0.008, True, knuckles=5)
        prism_y(p, METAL_DARK, arch_outline(0.104, 1.05, 0.1), -0.212, -0.2)
        p.box(METAL_GALV, (0, -0.217, 1.225), (0.04, 0.012, 0.022))
    with p.part("Flag", pivot=(0.1045, 0.0, 1.2), kind=HINGE, axis="x", limit=90):
        p.cyl(CLOTH_RED, (0.1088, 0.0, 1.2), 0.019, 0.0068, n=12, axis="x")
        p.box(CLOTH_RED, (0.1085, 0.0, 1.268), (0.008, 0.024, 0.13))
        p.box(CLOTH_RED, (0.1085, 0.047, 1.3), (0.0072, 0.08, 0.072))
    p.slot(INSIDE, (0, 0, 1.062), (0.16, 0.34, 0.15))
    return p


# ===== generator ================================================================================================
def roll_cage(p):
    """Two bent-tube side hoops joined by cross tubes, on rubber feet."""
    for x in (-0.425, 0.425):
        loop = [(x, -0.29, 0.1), (x, -0.375, 0.18), (x, -0.375, 0.89), (x, -0.29, 0.975), (x, 0.29, 0.975), (x, 0.375, 0.89),
                (x, 0.375, 0.18), (x, 0.29, 0.1)]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            tube(p, METAL_DARK, [a, b], [0.03, 0.03], n=4)
        for y in (-0.28, 0.28):
            p.box(RUBBER, (x * 0.96, y, 0.045), (0.09, 0.14, 0.09), taper=0.75)
    for y in (-0.31, 0.31):
        tube(p, METAL_DARK, [(-0.425, y, 0.115), (0.425, y, 0.115)], [0.022, 0.022])
    p.box(METAL_DARK, (0, 0, 0.14), (0.8, 0.6, 0.035))


def engine(p):
    """Finned engine block on the left, round alternator on the right, muffler and its stack behind."""
    chamfer_box(p, METAL_DARK, (-0.17, 0.03, 0.37), (0.38, 0.42, 0.44), 0.07)
    for z in (0.31, 0.39, 0.47):
        p.box(METAL_GALV, (-0.17, 0.03, z), (0.41, 0.45, 0.024))
    disc_y(p, BLACK, (-0.17, -0.235, 0.41), 0.155, 0.14)
    disc_y(p, METAL_GALV, (-0.17, -0.31, 0.41), 0.07, 0.03)
    p.cyl(BLACK, (0.2, 0.03, 0.34), 0.17, 0.36, axis="x")
    for x in (0.06, 0.35):
        p.cyl(METAL_GALV, (x, 0.03, 0.34), 0.185, 0.035, axis="x")
    p.box(METAL_DARK, (0.2, 0.03, 0.17), (0.24, 0.3, 0.06))
    chamfer_box(p, METAL_GALV, (0.2, 0.26, 0.57), (0.34, 0.18, 0.17), 0.04)
    p.box(METAL_DARK, (0.2, 0.2, 0.43), (0.07, 0.07, 0.14))
    tube(p, METAL_GALV, [(0.3, 0.3, 0.6), (0.3, 0.355, 0.66), (0.3, 0.355, 1.14)], [0.032, 0.032, 0.032], n=5)
    p.cyl(METAL_DARK, (0.3, 0.355, 1.165), 0.044, 0.07, n=6)


def control_panel(p):
    """The panel with two sockets, a switch and a ready lamp."""
    p.box(METAL_GALV, (0.19, -0.34, 0.52), (0.4, 0.05, 0.22))
    p.box(METAL_DARK, (0.19, -0.27, 0.48), (0.08, 0.12, 0.08))
    for x in (0.08, 0.2):
        p.box(PAINT_WHITE, (x, -0.37, 0.5), (0.085, 0.02, 0.1))
        for dx in (-0.018, 0.018):
            p.box(BLACK, (x + dx, -0.382, 0.51), (0.012, 0.008, 0.034))
    disc_y(p, "glow_cyan", (0.32, -0.37, 0.57), 0.022, 0.02)
    p.box(CLOTH_RED, (0.32, -0.373, 0.48), (0.045, 0.026, 0.06))
    for x in (0.02, 0.37):
        rod(p, METAL_DARK, (x, -0.34, 0.42), (x, -0.31, 0.13), 0.03, 0.03)


def generator():
    """Portable open-frame petrol generator: tube cage, big fuel tank on top, engine with pull start, socket panel."""
    p = Prop("FM_Generator_01")
    roll_cage(p)
    engine(p)
    control_panel(p)
    for y in (-0.29, 0.29):
        p.box(METAL_DARK, (0, y, 0.67), (0.86, 0.05, 0.04))
    for x in (-0.425, 0.425):
        p.box(METAL_DARK, (x, 0, 0.67), (0.045, 0.72, 0.045))
    levels = ((0.33, 0.29, 0.69), (0.39, 0.34, 0.76), (0.39, 0.34, 0.87), (0.31, 0.27, 0.96))
    hull(p, "paint_yellow", [(sx * a, sy * b, c) for a, b, c in levels for sx in (-1, 1) for sy in (-1, 1)])
    p.cyl(BLACK, (-0.14, 0.0, 0.975), 0.065, 0.05, n=8)
    tube(p, BLACK, [(-0.17, -0.3, 0.46), (-0.17, -0.385, 0.62), (-0.17, -0.385, 0.84)], [0.008, 0.008, 0.008], n=4)
    tube(p, RUBBER, [(-0.25, -0.385, 0.84), (-0.09, -0.385, 0.84)], [0.022, 0.022])
    return p


# ===== gate =====================================================================================================
def gate():
    """British five-bar timber field gate: rails closer at the bottom, a long diagonal brace, strap hinges, on a stout post."""
    p = Prop("GI_Gate_01")
    chamfer_box(p, WOOD_GREY, (-1.44, 0, 0.66), (0.14, 0.14, 1.32), 0.02)
    hull(p, WOOD_GREY, [(x, y, 1.31) for x in (-1.51, -1.37) for y in (-0.07, 0.07)] + [(-1.44, 0, 1.4)])
    chamfer_box(p, WOOD_LIGHT, (-1.28, 0, 0.77), (0.11, 0.08, 1.16), 0.015)
    chamfer_box(p, WOOD_LIGHT, (1.35, 0, 0.7), (0.09, 0.07, 1.02), 0.012)
    for z, h in ((0.3, 0.11), (0.45, 0.085), (0.62, 0.085), (0.84, 0.085), (1.12, 0.11)):
        p.box(WOOD_LIGHT, (0.035, 0, z), (2.6, 0.045, h))
    rod(p, WOOD_LIGHT, (-1.25, -0.033, 0.28), (0.06, -0.033, 1.12), 0.035, 0.085)
    rod(p, WOOD_LIGHT, (0.06, -0.036, 1.12), (1.33, -0.036, 0.3), 0.032, 0.085)
    p.box(WOOD_LIGHT, (0.06, -0.047, 0.71), (0.085, 0.026, 0.93))
    for z in (0.3, 1.12):
        p.box(METAL_DARK, (-1.05, -0.056, z), (0.56, 0.014, 0.045))
        p.box(METAL_DARK, (-1.36, -0.05, z), (0.1, 0.03, 0.06))
    p.box(METAL_DARK, (1.335, -0.047, 0.95), (0.13, 0.024, 0.045))
    return p


# ===== wheelbarrow ==============================================================================================
def tray(p):
    """A deep steel tray with a raked nose: four walls, a floor and a rolled rim."""
    top = ((-0.29, -0.43, 0.625), (0.29, -0.43, 0.625), (0.26, 0.42, 0.585), (-0.26, 0.42, 0.585))
    base = ((-0.16, -0.2, 0.34), (0.16, -0.2, 0.34), (0.16, 0.27, 0.32), (-0.16, 0.27, 0.32))
    rim = [Vector(q) for q in top]
    foot = [Vector(q) for q in base]
    in_rim = [Vector((v.x * 0.9, v.y * 0.93, v.z)) for v in rim]
    in_foot = [Vector((v.x * 0.87, v.y * 0.9, v.z + 0.025)) for v in foot]
    for i in range(4):
        j = (i + 1) % 4
        hull(p, METAL_DARK, [rim[i], rim[j], foot[i], foot[j], in_rim[i], in_rim[j], in_foot[i], in_foot[j]])
        tube(p, METAL_GALV, [rim[i], rim[j]], [0.016, 0.016])
    hull(p, METAL_DARK, foot + in_foot)


def wheelbarrow():
    """Contractor's wheelbarrow: deep flared tray with a raked nose over one fat tyre, long timber handles and two legs."""
    p = Prop("GT_Wheelbarrow_01")
    tray(p)
    axle = (0, -0.44, 0.19)
    tyre = [common.ring_x(x, axle[1], axle[2], r, r, n=12) for x, r in ((-0.06, 0.14), (-0.04, 0.19), (0.04, 0.19), (0.06, 0.14))]
    p.loft_rings(RUBBER, tyre)
    p.cyl(METAL_GALV, axle, 0.09, 0.14, n=8, axis="x")
    p.cyl(METAL_DARK, axle, 0.022, 0.3, n=6, axis="x")
    for x in (-0.135, 0.135):
        s = math.copysign(1.0, x)
        rod(p, WOOD_LIGHT, (x, -0.46, 0.19), (x * 1.3, 0.1, 0.31), 0.045, 0.05)
        rod(p, WOOD_LIGHT, (x * 1.3, 0.09, 0.31), (s * 0.27, 0.76, 0.54), 0.045, 0.05)
        tube(p, RUBBER, [(s * 0.262, 0.72, 0.525), (s * 0.28, 0.9, 0.588)], [0.03, 0.03])
        leg = ((x * 1.35, 0.2, 0.34), (x * 1.5, 0.29, 0.02), (x * 1.5, 0.4, 0.02), (x * 1.4, 0.3, 0.38))
        for a, b in zip(leg, leg[1:]):
            tube(p, METAL_DARK, [a, b], [0.018, 0.018])
        tube(p, METAL_DARK, [(x, -0.43, 0.2), (x * 1.1, -0.28, 0.42)], [0.015, 0.015])          # the fork, from the beam to the tray
    tube(p, METAL_DARK, [(-0.205, 0.378, 0.1), (0.205, 0.378, 0.1)], [0.012, 0.012])
    p.slot(INSIDE, (0, 0.03, 0.37), (0.28, 0.42, 0.2))
    return p



# ===== crate ====================================================================================================
def crate_side(p, axis, sign):
    """One framed side of the crate: four planks, two rails and a diagonal brace on the face across `axis`."""
    def at(u, z, out):
        return (u, sign * out, z) if axis else (sign * out, u, z)

    def span(length, thick, height):
        return (length, thick, height) if axis else (thick, length, height)

    for z in (0.085, 0.183, 0.281, 0.379):
        p.box(WOOD_LIGHT, at(0, z, 0.224), span(0.41, 0.026, 0.09))
    for z, high in ((0.03, 0.06), (0.432, 0.06)):
        p.box(WOOD_DARK, at(0, z, 0.239), span(0.4, 0.034, high))
    rod(p, WOOD_DARK, at(-0.19 * sign, 0.07, 0.243), at(0.19 * sign, 0.395, 0.243), 0.05, 0.016)


def grounded(p):
    """The prop on the ground: lowered when all of it hovers, and whatever dips below the ground flattened against it."""
    drop = max(min(v.co.z for bm in p.parts.values() for v in bm.verts), 0.0)
    for bm in p.parts.values():
        for v in bm.verts:
            v.co.z = max(v.co.z - drop, 0.0)
    return p


def crate_lid(p):
    """The crate's lid: three planks and two battens, on a piano hinge along the top of the back."""
    r = 0.012
    y, z = 0.26 + r, 0.4644
    hinge_barrel(p, METAL_DARK, (-0.255, y, z), (0.255, y, z), r, False)
    p.box(METAL_DARK, (0, 0.2578, z - 0.018), (0.5, 0.0038, 0.036))           # the leaf the fixed knuckles are on
    with p.part("Lid", pivot=(0.0, y, z), kind=HINGE, axis="x", limit=-110):
        hinge_barrel(p, METAL_DARK, (-0.255, y, z), (0.255, y, z), r, True)
        for x in (-0.172, 0.0, 0.172):
            p.box(WOOD_LIGHT, (x, 0, 0.4798), (0.17, 0.52, 0.03))
        for by in (-0.19, 0.19):
            p.box(WOOD_DARK, (0, by, 0.495), (0.5, 0.06, 0.01))


def crate():
    """A framed wooden shipping crate: dark corner posts and a diagonal brace on every side, pale planks, a hinged lid."""
    p = Prop("GT_Crate_01")
    p.box(WOOD_LIGHT, (0, 0, 0.022), (0.43, 0.43, 0.03))
    for x in (-0.227, 0.227):
        for y in (-0.227, 0.227):
            chamfer_box(p, WOOD_DARK, (x, y, 0.232), (0.066, 0.066, 0.464), 0.01)
    for axis in (0, 1):
        for sign in (-1, 1):
            crate_side(p, axis, sign)
    crate_lid(p)
    p.slot(INSIDE, (0, 0, 0.037), (0.4, 0.4, 0.4))
    return p


# ===== yard containers ==========================================================================================
def rings(p, colour, levels, n=12, cap=True):
    """A turned solid from (height, radius) pairs."""
    p.loft_rings(colour, [common.ring_z(z, 0, 0, r, r, n=n) for z, r in levels], cap=cap)


def hoop(p, colour, z, radius, height, n=12, sink=0.012):
    """A band round a turned body of that radius."""
    low, high, outer, inner = z - height / 2, z + height / 2, radius + 0.008, radius - sink
    rings(p, colour, ((low, inner), (low, outer), (high, outer), (high, inner), (low, inner)), n=n, cap=False)


def barrel():
    """A coopered cask: bulging staves, three iron hoops and a sunk wooden head."""
    p = Prop("GT_Barrel_01")
    rings(p, WOOD_DARK, ((0.0, 0.24), (0.22, 0.285), (0.45, 0.297), (0.68, 0.285), (0.9, 0.245), (0.9, 0.215), (0.875, 0.215)))
    for z, r in ((0.07, 0.256), (0.27, 0.288), (0.63, 0.288), (0.83, 0.258)):
        hoop(p, METAL_DARK, z, r, 0.045, sink=0.02)
    rings(p, WOOD_LIGHT, ((0.86, 0.222), (0.892, 0.222)))
    p.box(WOOD_DARK, (0, 0, 0.893), (0.012, 0.44, 0.004))
    p.cyl(METAL_DARK, (0.09, 0.02, 0.9), 0.03, 0.02, n=6)
    return p


def milk_can():
    """A galvanised milk churn: straight body, sloped shoulder, narrow neck under a wide mushroom lid, two loop handles."""
    p = Prop("GT_MilkCan_01")
    rings(p, METAL_GALV, ((0.0, 0.15), (0.02, 0.165), (0.38, 0.165), (0.47, 0.09), (0.55, 0.088), (0.565, 0.115), (0.585, 0.115)), n=10)
    for z, r in ((0.05, 0.165), (0.36, 0.165)):
        hoop(p, METAL_GALV, z, r, 0.025, n=10)
    rings(p, METAL_DARK, ((0.58, 0.108), (0.605, 0.07), (0.607, 0.03), (0.63, 0.04)), n=10)
    for s in (-1, 1):
        path = [(s * 0.155, 0, 0.385), (s * 0.183, 0, 0.405), (s * 0.183, 0, 0.475), (s * 0.085, 0, 0.51)]
        tube(p, METAL_DARK, path, [0.011] * 4, n=4)
    return p


def jerrycan():
    """A steel fuel can: flat red body with a pressed cross on each side, a three-bar handle and a capped spout."""
    p = Prop("GT_Jerrycan_01")
    chamfer_box(p, CLOTH_RED, (0, 0, 0.215), (0.34, 0.144, 0.43), 0.022)
    for y in (-0.072, 0.072):
        for s in (-1, 1):
            rod(p, CLOTH_RED, (-0.12 * s, y, 0.07), (0.12 * s, y, 0.34), 0.026, 0.012 + 0.002 * s)
        p.box(CLOTH_RED, (0, y, 0.385), (0.26, 0.012, 0.028))
    for x in (-0.11, -0.04, 0.03):
        p.box(CLOTH_RED, (x, 0, 0.445), (0.022, 0.07, 0.06))
    p.box(CLOTH_RED, (-0.04, 0, 0.484), (0.17, 0.07, 0.022))
    tube(p, CLOTH_RED, [(0.09, 0, 0.41), (0.125, 0, 0.47)], [0.035, 0.03])
    tube(p, BLACK, [(0.122, 0, 0.465), (0.14, 0, 0.497)], [0.036, 0.036])
    return p


def refine(cuts, lo, hi):
    """lo, hi and whatever of `cuts` lies between them, in order."""
    return [lo, *sorted(c for c in cuts if lo < c < hi), hi]


def skin_strip(low, high, side, spans_z, us):
    """The quads of one side of one band of a lofted skin: for each, the fraction along the side, its middle height and its corners."""
    sides = len(low)
    za, zb = low[0].z, high[0].z
    for z0, z1 in spans_z:
        for u0, u1 in zip(us, us[1:]):
            pts = []
            for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1)):
                f = (z - za) / (zb - za)
                a_, b_ = low[side].lerp(low[(side + 1) % sides], u), high[side].lerp(high[(side + 1) % sides], u)
                pts.append(a_.lerp(b_, f))
            yield (u0 + u1) / 2, sum(pts[1:], pts[0]) / 4, pts


def marked_skin(p, rings_, cuts_z, cuts_u, colour_of):
    """A closed lofted skin whose faces are coloured by where they are, so a marking is part of the surface and not a block on it.
    rings_ are loops of points, one per height; every side of them is split at the fractions cuts_u[side] and every band at the heights
    cuts_z, without changing the shape. colour_of(side, fraction, z) picks each face's colour."""
    for low, high in zip(rings_, rings_[1:]):
        heights = refine(cuts_z, low[0].z, high[0].z)
        spans_z = list(zip(heights, heights[1:]))
        for z_span in spans_z:
            for side in range(len(low)):
                for u, mid, pts in skin_strip(low, high, side, (z_span,), refine(cuts_u.get(side, ()), 0.0, 1.0)):
                    p.poly(colour_of(side, u, mid.z), pts, away_from=(0.0, 0.0, mid.z))
    for ring, way in ((rings_[0], -1), (rings_[-1], 1)):
        p.poly(colour_of(0, 0.0, ring[0].z), list(ring), facing=(0, 0, way))


def sack_colour(side, u, z):
    """The red label on the front of the sack, with its white stripe."""
    if side != 7 or not 0.18 < z < 0.36:
        return "cream"
    return PAINT_WHITE if 0.245 < z < 0.295 and 0.15 < u < 0.85 else CLOTH_RED


def feed_sack():
    """A full paper feed sack: a plump belly, a stitched flat top with two ears and a red label."""
    p = Prop("GT_FeedSack_01")
    levels = ((0.0, 0.18, 0.08), (0.06, 0.21, 0.108), (0.26, 0.205, 0.11), (0.45, 0.18, 0.09), (0.57, 0.17, 0.035), (0.6, 0.175, 0.016))
    marked_skin(p, [common.ring_z(z, 0, 0, w, d, n=10, p=3.2) for z, w, d in levels], (0.18, 0.245, 0.295, 0.36), {7: (0.15, 0.85)}, sack_colour)
    for s in (-1, 1):
        hull(p, "cream", [(s * 0.14, -0.012, 0.58), (s * 0.14, 0.012, 0.58), (s * 0.205, 0, 0.65), (s * 0.18, -0.01, 0.57), (s * 0.09, 0, 0.6)])
    p.box(WOOD_DARK, (0, 0, 0.585), (0.33, 0.045, 0.008))
    return p


def stool():
    """A farm stool: a thick round seat on four splayed legs tied by stretchers."""
    p = Prop("GT_Stool_01")
    rings(p, WOOD_LIGHT, ((0.435, 0.155), (0.45, 0.17), (0.478, 0.17), (0.49, 0.155)), n=10)
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for x, y in corners:
        tube(p, WOOD_DARK, [(x * 0.118, y * 0.118, 0.0), (x * 0.075, y * 0.075, 0.45)], [0.022, 0.028], n=5)
    for k, (x, y) in enumerate(corners):
        nx, ny = corners[(k + 1) % 4]
        z = 0.15 + 0.03 * (k % 2)
        at = 0.118 - 0.043 * z / 0.45
        tube(p, WOOD_DARK, [(x * at, y * at, z), (nx * at, ny * at, z)], [0.013, 0.013], n=4)
    return grounded(p)


# ===== hay ======================================================================================================
def straw_tufts(p, x, half_y, top, rng, count=9):
    """Loose stalks sticking out of a bale's end."""
    for _ in range(count):
        y, z = rng.uniform(-half_y, half_y), rng.uniform(0.04, top)
        out = math.copysign(rng.uniform(0.02, 0.04), x)
        base = x - math.copysign(rng.uniform(0.004, 0.02), x)
        hull(p, HAY, [(base, y - 0.02, z), (base, y + 0.02, z), (base, y, z + 0.025), (x + out, y + rng.uniform(-0.02, 0.02), z)])


def hay_square():
    """A small square bale: soft-cornered straw block cinched by two twines, ragged ends."""
    p = Prop("GT_HayBale_Square_01")
    rng = random.Random(3)  # NOSONAR
    for x, w, h in ((-0.285, 0.29, 0.445), (0.0, 0.3, 0.46), (0.285, 0.29, 0.445)):
        chamfer_box(p, HAY, (x, 0, h / 2), (w, 0.444, h), 0.035)
    for x in (-0.142, 0.142):
        p.box(WOOD_DARK, (x, 0, 0.224), (0.022, 0.456, 0.448))
    for x in (-0.425, 0.425):
        straw_tufts(p, x, 0.17, 0.38, rng)
    return p


def hay_round():
    """A big round bale lying on its side: a faceted drum of straw, rolled rings on the end, two net bands."""
    p = Prop("GT_HayBale_Round_01")
    drum = ((-0.605, 0.54), (-0.54, 0.6), (0.54, 0.6), (0.605, 0.54))
    p.loft_rings(HAY, [common.ring_y(y, 0, 0.6, r, r, n=14, p=2.0) for y, r in drum])
    for side in (-1, 1):
        for radius, colour, depth in ((0.42, WOOD_DARK, 0.004), (0.36, HAY, 0.008), (0.22, WOOD_DARK, 0.012), (0.17, HAY, 0.016), (0.05, WOOD_DARK, 0.02)):
            p.cyl(colour, (0, side * (0.595 + depth), 0.6), radius, 0.02, n=14, axis="y")
    for y in (-0.28, 0.28):
        band = [common.ring_y(y + d, 0, 0.6, r, r, n=14, p=2.0) for d, r in ((-0.02, 0.59), (-0.02, 0.608), (0.02, 0.608), (0.02, 0.59), (-0.02, 0.59))]
        p.loft_rings(WOOD_DARK, band, cap=False)
    return grounded(p)


# ===== firewood =================================================================================================
def split_log(p, colour, centre, radius, length, turn=0.0, yaw=0.0, lie=False):
    """A split billet: a wedge-shaped five-sided prism with sawn ends, lying along Y (turned by yaw about the vertical)."""
    cx, cy, cz = centre
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = []
    for end in (-1, 1):
        for k, grow in enumerate((1.12, 0.98, 1.05, 0.9, 1.0)):
            a = math.radians(turn + 72 * k + (54 if lie else 0))
            x, y = radius * grow * math.cos(a), end * length / 2
            pts.append((cx + x * c - y * s, cy + x * s + y * c, cz + radius * grow * math.sin(a)))
    hull(p, colour, pts)


def billet(p, colour, centre, outline, length, yaw=0.0):
    """A split log: the given cross-section (x, z) drawn out along Y and turned by yaw."""
    cx, cy, cz = centre
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = []
    for end in (-1, 1):
        for x, z in outline:
            y = end * length / 2
            pts.append((cx + x * c - y * s, cy + x * s + y * c, cz + z))
    hull(p, colour, pts)


def log_rows(p, rows, radius, length):
    """Stacked billets: `rows` is the count of each row from the bottom. Each is the hexagon of room its place in the stack leaves it,
    with one corner split away, so neighbours touch and never pass through each other."""
    half, side, tip = 0.962 * radius, 0.52 * radius, 1.09 * radius
    for row, count in enumerate(rows):
        for i in range(count):
            x = (i - (count - 1) / 2) * 1.93 * radius
            z = radius * 0.9 + row * radius * 1.62
            colour = WOOD_DARK if (i + row) % 2 else WOOD_LIGHT
            cell = [(half, -side), (half, side), (0.0, tip), (-half, side), (-half, -side), (0.0, -tip if row else -0.9 * radius)]
            split = 2 if i in (0, count - 1) else (2 * i + row) % 5       # the end billets keep their flanks, against the stakes
            cell[split] = (cell[split][0] * 0.72, cell[split][1] * 0.72)
            billet(p, colour, (x, 0.006 * ((i + 2 * row) % 5 - 2), z), cell, length)


def firewood_stack():
    """A cord-wood rack: a rectangular stack of split billets between staked ends."""
    p = Prop("GT_FirewoodStack_01")
    log_rows(p, (8, 7, 8, 7, 8), 0.092, 0.47)
    for x in (-0.77, 0.77):
        for y in (-0.2, 0.2):
            chamfer_box(p, WOOD_GREY, (x, y, 0.45), (0.06, 0.06, 0.9), 0.012)
    for y in (-0.2, 0.2):
        p.box(WOOD_GREY, (0, y, 0.895), (1.6, 0.045, 0.05))
    return grounded(p)


def firewood_triangle():
    """A self-standing triangular pile of billets with a short stake at each foot."""
    p = Prop("GT_FirewoodStack_Triangle_01")
    log_rows(p, (6, 5, 4, 3, 2, 1), 0.085, 0.47)
    for x in (-0.5205, 0.5205):
        chamfer_box(p, WOOD_GREY, (x, 0, 0.3), (0.06, 0.07, 0.6), 0.012)
    return grounded(p)


def firewood_small():
    """A low tapered armful of billets by the door."""
    p = Prop("GT_FirewoodStack_Small_01")
    log_rows(p, (5, 4, 3, 2), 0.085, 0.43)
    return grounded(p)


def firewood_loose():
    """A heap of billets thrown down crosswise, each resting on those below."""
    p = Prop("GT_FirewoodPile_Loose_01")
    rng = random.Random(7)  # NOSONAR
    wide, high = 0.066, 0.058
    hexagon = [(wide, 0.0), (wide / 2, high), (-wide / 2, high), (-wide, 0.0), (-wide / 2, -high), (wide / 2, -high)]
    layers = ((4, 0.0), (3, 90.0), (2, 0.0), (1, 90.0))                     # each layer lies across the one below
    for level, (count, heading) in enumerate(layers):
        for k in range(count):
            off = (k - (count - 1) / 2) * 0.15
            turn = math.radians(heading)
            slide = rng.uniform(-0.03, 0.03)
            centre = (off * math.cos(turn) - slide * math.sin(turn), off * math.sin(turn) + slide * math.cos(turn), high + 2 * high * level)
            colour = WOOD_DARK if (level + k) % 3 == 1 else WOOD_LIGHT
            billet(p, colour, centre, hexagon, rng.uniform(0.36, 0.44), yaw=heading + rng.uniform(-3, 3))
    return grounded(p)


def chopping_block():
    """A barked stump with an axe sunk in its pale top and split billets lying by."""
    p = Prop("GT_ChoppingBlock_01")
    rings(p, BARK, ((0.0, 0.265), (0.06, 0.245), (0.4, 0.235)), n=9)
    rings(p, WOOD_LIGHT, ((0.38, 0.215), (0.408, 0.21)), n=9)
    rings(p, WOOD_DARK, ((0.4, 0.11), (0.41, 0.11)), n=9)
    rings(p, WOOD_LIGHT, ((0.405, 0.075), (0.412, 0.075)), n=9)
    hull(p, METAL_GALV, [(x, y, z) for y in (-0.02, 0.02) for x, z in ((-0.05, 0.5), (0.05, 0.49))]
         + [(x, y, 0.39) for y in (-0.004, 0.004) for x in (-0.085, 0.07)])
    tube(p, WOOD_DARK, [(0.01, 0, 0.47), (0.12, 0, 0.66), (0.24, 0, 0.92)], [0.022, 0.018, 0.025], n=5)
    for x, y, yaw, lie in ((0.52, 0.3, 20, True), (0.68, -0.08, 80, True), (0.46, -0.38, 150, True)):
        split_log(p, WOOD_GREY, (x, y, 0.066), 0.075, 0.38, yaw=yaw, lie=lie)
    return grounded(p)


# ===== fences, posts, houses for animals ========================================================================
def pointed_post(p, colour, x, width, height, y=0.0):
    """A square post with cut corners and a four-sided point."""
    chamfer_box(p, colour, (x, y, (height - 0.07) / 2), (width, width, height - 0.07), 0.014)
    half = width / 2 - 0.004
    hull(p, colour, [(x + a, y + b, height - 0.08) for a in (-half, half) for b in (-half, half)] + [(x, y, height)])


def fence_section():
    """Post-and-rail paddock fence: two pointed posts and three weathered split rails, none quite straight."""
    p = Prop("GI_FenceSection_01")
    for x in (-1.2, 1.2):
        pointed_post(p, WOOD_GREY, x, 0.12, 1.2)
    for z, sag, y in ((0.34, 0.012, 0.02), (0.69, -0.018, 0.028), (1.0, 0.016, 0.022)):
        for x0, x1, z0, z1, deep in ((-1.2, 0.02, z, z - sag, 0.046), (-0.02, 1.2, z - sag, z + 0.004, 0.04)):
            hull(p, WOOD_GREY, [(x, y + d, h + lift) for x, h in ((x0, z0), (x1, z1)) for d in (-deep / 2, deep / 2) for lift in (-0.055, 0.055)])
    return p


def mailbox_post():
    """A roadside mailbox: round-topped steel box with its flag up, on a plain weathered post."""
    p = Prop("GT_MailboxPost_01")
    chamfer_box(p, WOOD_GREY, (0, 0, 0.53), (0.09, 0.09, 1.06), 0.016)
    p.box(WOOD_GREY, (0, 0, 1.055), (0.17, 0.34, 0.026))
    prism_y(p, METAL_DARK, arch_outline(0.115, 1.06, 0.08), -0.2, 0.2)
    prism_y(p, METAL_DARK, arch_outline(0.12, 1.063, 0.08), -0.21, -0.19)
    p.box(METAL_GALV, (0, -0.214, 1.2), (0.04, 0.012, 0.022))
    p.box(METAL_GALV, (0.116, 0.04, 1.15), (0.012, 0.03, 0.03))
    p.box(CLOTH_RED, (0.125, 0.04, 1.19), (0.012, 0.022, 0.13))
    p.box(CLOTH_RED, (0.128, 0.085, 1.225), (0.01, 0.075, 0.07))
    return p


def water_trough():
    """A plank stock trough, wider at the lip than the floor, bound with dark posts that carry it off the ground; empty."""
    p = Prop("FM_WaterTrough_01")
    for s in (-1, 1):
        prism_x(p, WOOD_GREY, [(s * 0.16, 0.12), (s * 0.21, 0.12), (s * 0.27, 0.56), (s * 0.22, 0.56)], -0.77, 0.77)
    prism_x(p, WOOD_GREY, [(-0.2, 0.1), (0.2, 0.1), (0.21, 0.16), (-0.21, 0.16)], -0.76, 0.76)
    for x in (-0.755, 0.755):
        prism_x(p, WOOD_GREY, [(-0.2, 0.11), (0.2, 0.11), (0.26, 0.54), (-0.26, 0.54)], x - 0.03, x + 0.03)
    for x in (-0.66, 0.66):
        for s in (-1, 1):
            rod(p, WOOD_DARK, (x, s * 0.24, 0.02), (x, s * 0.262, 0.6 - 0.03), 0.07, 0.04)
        p.box(WOOD_DARK, (x, 0, 0.075), (0.09, 0.56, 0.07))
    p.slot(INSIDE, (0, 0, 0.16), (1.4, 0.34, 0.38))
    return grounded(p)


def doghouse():
    """A plank kennel: a gable front with an arched doorway, a dark overhanging roof and a name board; empty inside."""
    p = Prop("FM_DogHouse_01")
    p.box(WOOD_LIGHT, (0, 0, 0.025), (0.796, 0.996, 0.05))
    for x in (-0.38, 0.38):
        p.box(WOOD_LIGHT, (x, 0, 0.36), (0.04, 0.96, 0.66))
        p.box(WOOD_DARK, (x * 1.066, 0, 0.36), (0.012, 0.03, 0.64))
        for y in (-0.49, 0.49):
            p.box(WOOD_DARK, (x * 1.02, y, 0.355), (0.06, 0.05, 0.69))
    prism_y(p, WOOD_LIGHT, [(-0.4, 0.69), (0.4, 0.69), (0, 0.95)], -0.5, -0.46)
    prism_y(p, WOOD_LIGHT, [(-0.4, 0.02), (0.4, 0.02), (0.4, 0.69), (0, 0.95), (-0.4, 0.69)], 0.46, 0.5)
    for s in (-1, 1):
        prism_y(p, WOOD_LIGHT, [(s * 0.4, 0.02), (s * 0.17, 0.02), (s * 0.17, 0.4), (s * 0.4, 0.4)], -0.5, -0.46)
        prism_y(p, WOOD_LIGHT, [(s * 0.4, 0.4), (s * 0.17, 0.4), (s * 0.09, 0.51), (0, 0.55), (0, 0.69), (s * 0.4, 0.69)], -0.5, -0.46)
        prism_y(p, "dark_brown", [(s * 0.48, 0.638), (0, 0.948), (0, 0.978), (s * 0.48, 0.688)], -0.58, 0.58)
    p.box(PAINT_WHITE, (0, -0.505, 0.62), (0.28, 0.016, 0.07))
    frame = ((-0.17, 0.035), (-0.17, 0.4), (-0.09, 0.51), (0, 0.55), (0.09, 0.51), (0.17, 0.4), (0.17, 0.035))
    for (x0, z0), (x1, z1) in zip(frame, frame[1:]):
        rod(p, WOOD_DARK, (x0, -0.508, z0), (x1, -0.508, z1), 0.04, 0.022)
    p.box(WOOD_DARK, (0, 0.45, 0.33), (0.7, 0.012, 0.56))
    p.slot(INSIDE, (0, 0, 0.05), (0.7, 0.9, 0.55))
    return grounded(p)


def scarecrow_arm(p, s, rng):
    """One sleeve along the crossbar with straw bursting from its cuff."""
    tube(p, CLOTH_RED, [(s * 0.17, 0, 1.46), (s * 0.38, 0, 1.43), (s * 0.54, 0, 1.45)], [0.085, 0.065, 0.055])
    for _ in range(7):
        y, z = rng.uniform(-0.07, 0.07), rng.uniform(-0.09, 0.07)
        tube(p, HAY, [(s * 0.52, y * 0.3, 1.45 + z * 0.3), (s * 0.64, y, 1.45 + z)], [0.022, 0.004], n=4)


def face_colour(side, u, z):
    """Two button eyes and a straight mouth, the same on each half of the face."""
    if side not in (5, 6):
        return "cream"
    across = u if side == 5 else 1.0 - u                                    # 1 at the middle of the face
    eye = 1.72 < z < 1.758 and 0.35 < across < 0.65
    mouth = 1.652 < z < 1.668 and across > 0.5
    return BLACK if eye or mouth else "cream"


def scarecrow():
    """A field scarecrow: cross pole, red shirt with braces, denim legs, a sack head under a wide hat, straw at every cuff."""
    p = Prop("FM_Scarecrow_01")
    rng = random.Random(5)  # NOSONAR
    tube(p, WOOD_DARK, [(0, 0, 0), (0, 0, 1.75)], [0.045, 0.035])
    tube(p, WOOD_DARK, [(-0.55, 0, 1.45), (0.55, 0, 1.45)], [0.025, 0.025])
    hull(p, CLOTH_RED, [(x, y, z) for z, w, d in ((1.0, 0.17, 0.11), (1.25, 0.16, 0.1), (1.52, 0.23, 0.12), (1.58, 0.12, 0.08))
                        for x in (-w, w) for y in (-d, d)])
    for x in (-0.09, 0.09):
        rod(p, "denim", (x, -0.115, 1.02), (x * 1.3, -0.122, 1.53), 0.045, 0.02)
    p.box("denim", (0, 0, 1.0), (0.36, 0.245, 0.16))
    for s in (-1, 1):
        scarecrow_arm(p, s, rng)
        tube(p, "denim", [(s * 0.09, 0, 1.0), (s * 0.13, -0.01, 0.75), (s * 0.14, 0.01, 0.42)], [0.09, 0.075, 0.065])
        for k in range(5):
            a = math.tau * k / 5
            tube(p, HAY, [(s * 0.14, 0.01, 0.46), (s * 0.14 + 0.06 * math.cos(a), 0.07 * math.sin(a), 0.3)], [0.025, 0.004], n=4)
    head = [common.ring_z(z, 0, 0, r, r, n=8) for z, r in ((1.55, 0.06), (1.62, 0.145), (1.76, 0.155), (1.86, 0.09))]
    marked_skin(p, head, (1.652, 1.668, 1.72, 1.758), {5: (0.35, 0.5, 0.65), 6: (0.35, 0.5, 0.65)}, face_colour)
    rings(p, WOOD_DARK, ((1.83, 0.22), (1.855, 0.23), (1.87, 0.125), (1.98, 0.105), (2.04, 0.06)), n=10)
    hoop(p, CLOTH_RED, 1.885, 0.123, 0.035, n=10)
    p.slot("PumpkinHead", (0, 0, 1.57), (0.45, 0.45, 0.36))     # GD_PumpkinHead_01's origin, pulled over the sack head
    return p


# ===== toolbox ==================================================================================================
YARD = (crate, wheelbarrow, generator, gate, barrel, milk_can, jerrycan, feed_sack, stool, hay_square, hay_round, firewood_stack, firewood_triangle,
        firewood_small, firewood_loose, chopping_block, fence_section, mailbox_post, water_trough, doghouse, scarecrow, mailbox)
