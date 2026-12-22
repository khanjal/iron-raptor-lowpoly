"""The ship parts, tools and debris: salvage a person can carry or a crew can bolt on. Registered into ship_kit.PIECES; ships.py builds and exports them
(SHIP_LIST "parts", "tools", "debris"). Each one is drawn and then fitted to the box the model has always filled: same size, origin and back face.
"""

import math
from math import cos, radians, sin

import bmesh

import props_lib
import ship_engines as eng
from ship_fittings import split_shapes
from ship_kit import (ACID, AMBER, BLACK, CYAN, DARK, GREY, METAL, VIOLET, YELLOW, chain, circle, dome, fit, inlay, piece, polar, put, ring,
                      round_solid, solid, turned_solid, yz_prism)

Prop = props_lib.Prop
rod = props_lib.rod


def made(name, box):
    """A new prop that will be fitted to box (x0, y0, z0, x1, y1, z1)."""
    p = Prop(name)
    fit(p, box)
    return p


# ===== parts =====================================================================================================================

@piece("parts", "PowerCell")
def power_cell():
    """A glowing cylinder in a cage of bars with a carrying handle."""
    p = made("SH_PowerCell_01", (-0.125, -0.108, 0, 0.125, 0.108, 0.405))
    for z in (0.03, 0.31):
        p.cyl(GREY, (0, 0, z), 0.125, 0.06, n=6)
    p.cyl(CYAN, (0, 0, 0.17), 0.075, 0.22, n=8)
    for k in range(3):
        x, y = polar(0.1, 30 + 120 * k)
        p.box(METAL, (x, y, 0.17), (0.025, 0.025, 0.24))
    chain(p, METAL, [(-0.08, 0, 0.34), (-0.06, 0, 0.395), (0.06, 0, 0.395), (0.08, 0, 0.34)], 0.022)
    return p


@piece("parts", "HullPanel")
def hull_panel():
    """A torn-off curved plate with ribs, rivets and a clear porthole over a lit cell."""
    p = made("SH_HullPanel_01", (-0.425, -0.25, 0, 0.425, 0.255, 0.112))
    xs, zs = (-0.42, -0.2, 0.0, 0.2, 0.42), (0.02, 0.055, 0.07, 0.055, 0.02)
    for (x0, z0), (x1, z1) in zip(zip(xs, zs), zip(xs[1:], zs[1:])):
        put(p, solid([[(x0, y, z0), (x1, y, z1), (x1, y, z1 + 0.025), (x0, y, z0 + 0.025)] for y in (-0.25, 0.255)]), GREY)
    for x in (-0.3, 0.3):
        p.box(METAL, (x, 0, 0.022), (0.05, 0.42, 0.044))
    ring(p, METAL, (0, 0, 0.09), 0.08, 0.11, 0.022, n=8)
    p.cyl(CYAN, (0, 0, 0.097), 0.06, 0.006, n=8)
    dome(p, [circle(0.082, 0.096, 8, phase=22.5), circle(0.045, 0.112, 8, phase=22.5)])
    for x in (-0.37, 0.37):
        for y in (-0.2, 0.2):
            p.cyl(DARK, (x, y, 0.06), 0.014, 0.02, n=5)
    return p


@piece("parts", "NavCrystal")
def nav_crystal():
    """A violet crystal held in a three-claw cradle."""
    p = made("SH_NavCrystal_01", (-0.12, -0.107, 0, 0.12, 0.107, 0.6))
    p.cyl(METAL, (0, 0, 0.04), 0.12, 0.08, n=6)
    put(p, round_solid([(0.12, 0.02), (0.26, 0.08), (0.46, 0.065), (0.6, 0.004)], 6), VIOLET)
    for k in range(3):
        deg = 90 + 120 * k
        a, b, c = polar(0.08, deg), polar(0.11, deg), polar(0.05, deg)
        chain(p, METAL, [(a[0], a[1], 0.07), (b[0], b[1], 0.2), (c[0], c[1], 0.27)], 0.026)
    ring(p, CYAN, (0, 0, 0.08), 0.04, 0.07, 0.015, n=6)
    return p


@piece("parts", "EngineCoil")
def engine_coil():
    """A thick wound torus round a glowing core, on two saddle feet."""
    p = made("SH_EngineCoil_01", (-0.3, -0.275, 0, 0.3, 0.275, 0.245))
    eng.antigrav(p, (0, 0, 0.14), 0.22, 10, coil_size=0.075, emitters=False)
    p.cyl(CYAN, (0, 0, 0.13), 0.1, 0.18, n=8)
    p.cyl(METAL, (0, 0, 0.23), 0.13, 0.03, n=8)
    for x in (-0.18, 0.18):
        p.box(GREY, (x, 0, 0.04), (0.09, 0.5, 0.08))
    p.box(GREY, (0, 0, 0.05), (0.36, 0.1, 0.05))
    return p


@piece("parts", "ThrusterNozzle")
def thruster_nozzle():
    """An open bell standing mouth up on its bolted flange."""
    p = made("SH_ThrusterNozzle_01", (-0.3, -0.3, 0, 0.3, 0.3, 0.54))
    p.cyl(METAL, (0, 0, 0.035), 0.24, 0.07, n=10)
    for k in range(8):
        x, y = polar(0.2, k * 45 + 22.5)                             # between the three struts
        p.cyl(DARK, (x, y, 0.08), 0.022, 0.03, n=5)
    p.cyl(GREY, (0, 0, 0.15), 0.12, 0.16, n=8)
    eng.bell(p, (0, 0, 0.22), 0.3, 0.32, axis="z", n=10, skin=GREY)
    for k in range(3):
        x, y = polar(0.17, 90 + 120 * k)
        rod(p, METAL, (x * 1.2, y * 1.2, 0.06), (x, y, 0.32), 0.035)
    return p


@piece("parts", "FuelCanister")
def fuel_canister():
    """A capsule tank with guard hoops, a green sight band and a valve."""
    p = made("SH_FuelCanister_01", (-0.145, -0.145, 0, 0.145, 0.145, 0.54))
    put(p, round_solid([(0.0, 0.09), (0.05, 0.125), (0.41, 0.125), (0.47, 0.06)], 10), GREY)
    for z in (0.09, 0.37):
        ring(p, METAL, (0, 0, z), 0.12, 0.145, 0.03, n=10)
    inlay(p, GREY, ACID, (0, -0.1189, 0.23), (0.04, 0.002, 0.2))
    p.cyl(METAL, (0, 0, 0.49), 0.035, 0.05, n=6)
    p.box(YELLOW, (0, 0, 0.523), (0.11, 0.03, 0.02))
    return p


@piece("parts", "ShieldEmitter")
def shield_emitter():
    """A tripod holding a tilted dish with a focus spike."""
    p = made("SH_ShieldEmitter_01", (-0.156, -0.24, 0, 0.26, 0.24, 0.66))
    for k in range(3):
        x, y = polar(0.22, 120 * k)
        rod(p, METAL, (x, y, 0.01), (0, 0, 0.28), 0.035)
    p.cyl(GREY, (0, 0, 0.34), 0.05, 0.16, n=6)
    put(p, turned_solid([(-0.08, 0.06), (0.0, 0.2), (0.03, 0.24)], (0.02, 0, 0.47), n=10, axis="x"), METAL)
    p.cyl(CYAN, (0.056, 0, 0.47), 0.14, 0.012, n=10, axis="x")
    rod(p, METAL, (0.05, 0, 0.47), (0.19, 0, 0.47), 0.025)
    p.cyl(CYAN, (0.21, 0, 0.47), 0.035, 0.06, n=6, axis="x")
    return p


@piece("parts", "CommsArray")
def comms_array():
    """A mast with a broad dish and two whips."""
    p = made("SH_CommsArray_01", (-0.26, -0.28, 0, 0.26, 0.24, 0.9))
    p.cyl(METAL, (0, 0, 0.04), 0.16, 0.08, n=8)
    rod(p, METAL, (0, 0.02, 0.06), (0, 0.02, 0.68), 0.05)
    put(p, turned_solid([(-0.04, 0.26), (0.0, 0.25), (0.11, 0.05)], (0, -0.12, 0.58), n=10, axis="y"), GREY)
    rod(p, METAL, (0, -0.15, 0.58), (0, -0.28, 0.58), 0.02)
    p.box(AMBER, (0, -0.27, 0.58), (0.04, 0.03, 0.04))
    for x, top in ((-0.12, 0.9), (0.1, 0.8)):
        chain(p, METAL, [(0, 0.02, 0.62), (x, 0.08, 0.68), (x, 0.08, top)], 0.018)
    p.box(CYAN, (0, 0.02, 0.69), (0.064, 0.064, 0.03))
    return p


@piece("parts", "BlackBox")
def black_box():
    """A chamfered yellow recorder with dark stripes, handles and a lamp."""
    p = made("SH_BlackBox_01", (-0.17, -0.116, 0, 0.17, 0.11, 0.24))
    body = [(-0.11, 0.03), (-0.08, 0.0), (0.08, 0.0), (0.11, 0.03), (0.11, 0.17), (0.08, 0.2), (-0.08, 0.2), (-0.11, 0.17)]
    put(p, solid([[(x, y, z) for y, z in body] for x in (-0.15, -0.11, -0.07, 0.07, 0.11, 0.15)]), lambda c, n: BLACK if 0.07 < abs(c.x) < 0.11 else YELLOW)
    for x in (-0.16, 0.16):
        chain(p, METAL, [(x * 0.94, -0.05, 0.08), (x, -0.05, 0.12), (x, 0.05, 0.12), (x * 0.94, 0.05, 0.08)], 0.02)
    inlay(p, YELLOW, METAL, (0, -0.11, 0.1), (0.1, 0.002, 0.08))
    p.cyl(AMBER, (0, 0, 0.22), 0.028, 0.04, n=6)
    return p


@piece("parts", "WarpRingSegment")
def warp_ring():
    """One arc of a drive ring: flanged ends and a glowing slot, standing on a cradle."""
    p = made("SH_WarpRingSegment_01", (-0.467, -0.12, 0, 0.467, 0.12, 0.292))
    degs = (55, 72.5, 90, 107.5, 125)

    def at(deg, r, y):
        return (r * cos(radians(deg)), y, r * sin(radians(deg)) - 0.33)
    for a, b in zip(degs, degs[1:]):
        put(p, solid([[at(d, 0.48, -0.1), at(d, 0.62, -0.1), at(d, 0.62, 0.1), at(d, 0.48, 0.1)] for d in (a, b)]), GREY)
        put(p, solid([[at(d, 0.55, -0.11), at(d, 0.585, -0.11), at(d, 0.585, -0.099), at(d, 0.55, -0.099)] for d in (a + 2, b - 2)]), CYAN)
    for d in (55, 90, 125):
        put(p, solid([[at(e, 0.46, -0.12), at(e, 0.64, -0.12), at(e, 0.64, 0.12), at(e, 0.46, 0.12)] for e in (d - 2.5, d + 2.5)]), METAL)
    for x in (-0.22, 0.22):
        p.box(METAL, (x, 0, 0.06), (0.09, 0.24, 0.12))
    return p


@piece("parts", "LandingLeg")
def landing_leg():
    """A jointed strut on a round foot, sheared off at the top."""
    p = made("SH_LandingLeg_01", (-0.2, -0.173, 0, 0.23, 0.173, 0.8))
    p.cyl(GREY, (0, 0, 0.035), 0.2, 0.07, n=8)
    p.cyl(GREY, (0, 0, 0.1), 0.09, 0.07, n=8)
    rod(p, GREY, (0, 0, 0.1), (0.15, 0, 0.4), 0.09)
    p.cyl(METAL, (0.15, 0, 0.4), 0.07, 0.16, n=8, axis="y")
    rod(p, GREY, (0.15, 0, 0.4), (0.02, 0, 0.72), 0.11)
    rod(p, METAL, (-0.02, 0, 0.12), (0.04, 0, 0.6), 0.04)
    for k, h in enumerate((0.8, 0.75, 0.78)):
        p.box(GREY, (-0.01 + 0.035 * k, -0.03 + 0.03 * k, h - 0.05), (0.03, 0.03, 0.1))
    return p


@piece("parts", "ConsoleModule")
def console_module():
    """A wedge of controls: a sloped lit screen and two rows of keys."""
    p = made("SH_ConsoleModule_01", (-0.3, -0.2, 0, 0.3, 0.2, 0.549))
    put(p, yz_prism([(-0.14, 0), (0.2, 0), (0.2, 0.5), (0.06, 0.5), (-0.2, 0.28), (-0.14, 0.22)], -0.28, 0.28), GREY)
    for x in (-0.29, 0.29):
        p.box(METAL, (x, 0.02, 0.2), (0.025, 0.34, 0.4))
    def slope(y, proud):
        """A point on the sloped face, `proud` m out from it."""
        return (y - 0.6459 * proud, 0.28 + (y + 0.2) * 0.22 / 0.26 + 0.7634 * proud)
    y, z = slope(0.0025, 0.0)
    inlay(p, GREY, CYAN, (0, y, z), (0.44, 0.098, 0.002), rot=(math.degrees(math.atan2(0.22, 0.26)), 0, 0))
    for row, (y, z) in enumerate(((-0.15, 0.335), (-0.09, 0.385))):
        for k in range(5):
            p.box((AMBER, DARK, ACID)[(k + row) % 3], (-0.18 + 0.09 * k, y, z), (0.05, 0.04, 0.025), rot=(40, 0, 0))
    p.box(METAL, (0, 0.14, 0.525), (0.36, 0.05, 0.05))
    return p


@piece("parts", "Beacon")
def beacon():
    """A tripod mast with a caged lamp."""
    p = made("SH_Beacon_01", (-0.2, -0.173, 0, 0.2, 0.173, 1.3))
    for k in range(3):
        x, y = polar(0.2, 120 * k)
        rod(p, GREY, (x, y, 0.01), (0, 0, 0.45), 0.035)
    put(p, round_solid([(0.38, 0.06), (1.02, 0.04)], 6), GREY)
    p.cyl(GREY, (0, 0, 1.05), 0.1, 0.06, n=8)
    p.cyl(AMBER, (0, 0, 1.14), 0.065, 0.12, n=8)
    for k in range(4):
        x, y = polar(0.09, 45 + 90 * k)
        p.box(GREY, (x, y, 1.15), (0.018, 0.018, 0.15))
    p.cyl(GREY, (0, 0, 1.25), 0.11, 0.05, n=8, top_radius=0.04)
    p.cyl(GREY, (0, 0, 1.29), 0.015, 0.03, n=5)
    ring(p, CYAN, (0, 0, 0.7), 0.028, 0.062, 0.04, n=6)
    return p


def specimen(p, z, s):
    """A small green creature curled in the middle of a tank."""
    put(p, turned_solid([(0.0, 0.1 * s), (0.45 * s, 0.4 * s), (0.8 * s, 0.22 * s)], (0, 0, z), n=6), ACID)
    put(p, turned_solid([(0.7 * s, 0.2 * s), (0.95 * s, 0.34 * s), (1.2 * s, 0.14 * s)], (0, 0, z), n=6), ACID)
    for sx in (-1, 1):
        p.box(BLACK, (sx * 0.13 * s, -0.31 * s, z + 0.97 * s), (0.11 * s, 0.05 * s, 0.09 * s))


@piece("parts", "SpecimenJar")
def specimen_jar():
    """A clear jar with a metal lid and foot, something green inside."""
    p = made("SH_SpecimenJar_01", (-0.125, -0.125, 0, 0.125, 0.125, 0.325))
    p.cyl(METAL, (0, 0, 0.025), 0.125, 0.05, n=8)
    p.cyl(METAL, (0, 0, 0.28), 0.115, 0.04, n=8)
    p.cyl(METAL, (0, 0, 0.312), 0.045, 0.026, n=6)
    ring(p, CYAN, (0, 0, 0.05), 0.07, 0.095, 0.008, n=8)
    specimen(p, 0.07, 0.14)
    dome(p, [circle(0.108, z, 8) for z in (0.046, 0.26)])
    return p


@piece("parts", "ContainmentPod")
def containment_pod():
    """A windowed capsule: a clear tank between a heavy base and a domed head, braced by three struts."""
    p = made("SH_ContainmentPod_01", (-0.325, -0.325, 0, 0.325, 0.325, 1.23))
    put(p, round_solid([(0.0, 0.325), (0.16, 0.325), (0.22, 0.26)], 10), GREY)
    put(p, round_solid([(0.98, 0.26), (1.04, 0.3), (1.14, 0.22), (1.2, 0.08)], 10), GREY)
    p.cyl(METAL, (0, 0, 1.215), 0.05, 0.03, n=6)
    for k in range(3):
        x, y = polar(0.27, 90 + 120 * k)
        p.box(METAL, (x, y, 0.6), (0.045, 0.045, 0.8))
    for z in (0.22, 0.975):
        ring(p, CYAN, (0, 0, z), 0.2, 0.245, 0.006, n=10)
    specimen(p, 0.3, 0.45)
    dome(p, [circle(0.25, z, 10) for z in (0.216, 0.984)])              # its edges sunk in base and head
    inlay(p, GREY, AMBER, (0, -0.309, 0.09), (0.12, 0.002, 0.05))
    return p


# ===== tools =====================================================================================================================

@piece("tools", "RepairTool")
def repair_tool():
    """A pistol welder: grip, fat body, tank and a glowing tip."""
    p = made("SH_RepairTool_01", (-0.05, -0.295, 0.0, 0.05, 0.14, 0.19))
    rod(p, METAL, (0, 0.07, 0.01), (0, 0.02, 0.11), 0.05, 0.06)
    put(p, turned_solid([(-0.13, 0.03), (-0.09, 0.05), (0.1, 0.05), (0.14, 0.035)], (0, 0, 0.135), n=8, axis="y"), GREY)
    p.cyl(YELLOW, (0, 0.06, 0.178), 0.024, 0.11, n=6, axis="y")
    p.cyl(METAL, (0, -0.19, 0.135), 0.02, 0.13, n=6, axis="y")
    p.cyl(METAL, (0, -0.25, 0.135), 0.032, 0.02, n=6, axis="y")
    p.cyl(CYAN, (0, -0.278, 0.135), 0.014, 0.035, n=6, axis="y")
    chain(p, METAL, [(0, -0.02, 0.1), (0, -0.04, 0.055), (0, 0.04, 0.045)], 0.012)
    return p


@piece("tools", "Scanner")
def scanner():
    """A handheld reader with a screen and two sensor prongs."""
    p = made("SH_Scanner_01", (-0.07, -0.024, 0, 0.07, 0.02, 0.28))
    put(p, yz_prism([(-0.02, 0.0), (0.02, 0.0), (0.02, 0.08), (-0.02, 0.08)], -0.032, 0.032), METAL)
    p.box(GREY, (0, 0, 0.15), (0.14, 0.038, 0.14))
    inlay(p, GREY, CYAN, (0, -0.019, 0.165), (0.1, 0.002, 0.075))
    for k, colour in enumerate((AMBER, ACID, DARK)):
        p.box(colour, (-0.03 + 0.03 * k, -0.021, 0.105), (0.018, 0.006, 0.018))
    for x in (-0.045, 0.045):
        chain(p, METAL, [(x, 0, 0.21), (x, 0, 0.255), (x * 0.5, 0, 0.275)], 0.012)
    rod(p, METAL, (0, 0, 0.215), (0, 0, 0.255), 0.007)
    p.cyl(CYAN, (0, 0, 0.255), 0.012, 0.012, n=6)
    return p


@piece("tools", "Translator")
def translator():
    """A violet shell of a box with a speaker grille and a stubby aerial."""
    p = made("SH_Translator_01", (-0.065, -0.056, 0, 0.065, 0.056, 0.2))
    put(p, round_solid([(0.0, 0.045), (0.03, 0.065), (0.12, 0.065), (0.155, 0.04)], 8, 22.5), VIOLET)
    for z in (0.05, 0.072, 0.094):
        inlay(p, VIOLET, METAL, (0, -0.065 * cos(radians(22.5)), z), (0.044, 0.002, 0.01))             # the grille is colour in the shell
    p.cyl(CYAN, (0, -0.06, 0.112), 0.012, 0.012, n=8, axis="y")
    rod(p, METAL, (0.02, 0.01, 0.15), (0.03, 0.02, 0.2), 0.012)
    p.cyl(AMBER, (-0.02, 0.0, 0.162), 0.012, 0.014, n=6)
    return p


# ===== debris ====================================================================================================================

def jagged(p, points, lift, thick, colour):
    """A torn plate over plan points, each lifted by its own height."""
    low = [(x, y, z) for (x, y), z in zip(points, lift)]
    bm = solid([low, [(x, y, z + thick) for x, y, z in low]])
    bmesh.ops.triangulate(bm, faces=bm.faces)          # a twisted face has no one front; its triangles do
    put(p, bm, colour)


@piece("debris", "HullShard_A")
def hull_shard_a():
    """A broad torn plate lying bent, one rib still on it."""
    p = made("SH_HullShard_A_01", (-0.507, -0.378, 0.0, 0.504, 0.378, 0.196))
    jagged(p, [(-0.5, -0.1), (-0.22, -0.37), (0.02, -0.2), (0.06, 0.3), (-0.2, 0.36), (-0.32, 0.12)], (0.01, 0.0, 0.05, 0.05, 0.01, 0.02), 0.03, GREY)
    jagged(p, [(0.02, -0.2), (0.36, -0.3), (0.3, -0.04), (0.5, 0.14), (0.14, 0.16), (0.06, 0.3)], (0.05, 0.16, 0.1, 0.17, 0.08, 0.05), 0.026, GREY)
    rod(p, METAL, (-0.4, -0.1, 0.055), (0.02, 0.05, 0.09), 0.04)
    rod(p, METAL, (0.02, 0.05, 0.09), (0.34, 0.08, 0.17), 0.04)
    p.box(CYAN, (-0.18, -0.12, 0.052), (0.16, 0.03, 0.012), rot=(0, -5, 20))
    return p


@piece("debris", "HullShard_B")
def hull_shard_b():
    """A spar of hull stuck upright in the ground."""
    p = made("SH_HullShard_B_01", (-0.258, -0.368, 0.0, 0.258, 0.433, 0.606))
    outline = [(-0.25, 0.0), (0.22, 0.0), (0.14, 0.24), (0.24, 0.36), (0.02, 0.6), (-0.04, 0.36), (-0.2, 0.3)]
    put(p, solid([[(x, z * 0.45 - 0.05, z) for x, z in outline], [(x, z * 0.45 + 0.02, z) for x, z in outline]]), GREY)
    rod(p, METAL, (-0.1, -0.06, 0.02), (0.04, 0.2, 0.5), 0.045)
    for x, y in ((-0.18, -0.3), (0.2, 0.22), (-0.1, 0.4)):
        jagged(p, [(x - 0.07, y - 0.04), (x + 0.06, y - 0.05), (x + 0.02, y + 0.06)], (0.0, 0.0, 0.03), 0.02, DARK)
    return p


@piece("debris", "Cable_Tangle")
def cable_tangle():
    """Loops of ripped cable with bare glowing ends."""
    p = made("SH_CableTangle_01", (-0.336, -0.536, 0, 0.513, 0.536, 0.095))
    runs = ((VIOLET, ((-0.3, -0.5), (0.1, -0.35), (0.3, -0.05), (0.05, 0.18), (-0.25, 0.0), (-0.05, -0.2), (0.45, -0.3))),
            (METAL, ((0.0, 0.52), (-0.2, 0.3), (0.1, 0.02), (0.4, 0.1), (0.32, 0.38), (0.05, 0.28), (-0.3, 0.45))),
            (VIOLET, ((-0.32, -0.25), (0.0, -0.05), (0.2, 0.25), (0.48, 0.48))))
    for k, (colour, points) in enumerate(runs):
        path = [(x, y, 0.025 + 0.025 * ((i + k) % 3)) for i, (x, y) in enumerate(points)]
        chain(p, colour, path, 0.045)
        x, y, z = path[-1]
        p.box(CYAN, (x, y, z), (0.05, 0.05, 0.035))
    p.box(GREY, (0.05, -0.04, 0.03), (0.14, 0.1, 0.06), rot=(0, 0, 30))
    return p


@piece("debris", "ScorchedGround")
def scorched_ground():
    """A ragged star of burnt earth with a darker heart and a few embers."""
    p = made("SH_ScorchedGround_01", (-1.513, -1.513, 0, 1.513, 1.513, 0.017))
    reach = (1.5, 0.85, 1.25, 0.8, 1.45, 0.95, 1.15, 0.75, 1.5, 0.9, 1.3, 0.8, 1.4, 0.95, 1.1, 0.85)
    star = [polar(r, k * 22.5) for k, r in enumerate(reach)]
    p.poly(DARK, [(x, y, 0.0) for x, y in star], facing=(0, 0, -1))
    heart = [polar(0.69, k * 40) for k in range(9)]
    for a, b in zip(star, star[1:] + star[:1]):
        p.poly(DARK, [(*a, 0.0), (*b, 0.0), (*b, 0.006), (*a, 0.006)], away_from=(0, 0, 0.003))
        for colour, piece_ in split_shapes([(0.0, 0.0), a, b], DARK, [(BLACK, heart)]):          # the darker heart is colour in the ground
            p.poly(colour, [(x, y, 0.006) for x, y in piece_], facing=(0, 0, 1))
    for k in range(6):
        x, y = polar(0.35 + 0.13 * (k % 3), k * 61)
        p.box(AMBER, (x, y, 0.009), (0.07, 0.04, 0.006), rot=(0, 0, k * 40))
    return p
