"""Bins, lights and power-line pieces (interactive.py and props_farm.py register them). The insulators stay where the game hangs its
wires from (see props_farm.py). Parts and sizes are in docs/assets/briefs/appliances-fixtures.md."""

from math import cos, radians, sin

from appliance_kit import hang, BLACK, CHROME, DARK, barrel, block, disc, frame, inset, knuckles, oval, prop, ring, rrect, skin
import props_lib

GREEN = "tractor_green"
RUBBER = "rubber"
POLE = "wood_grey"
TIMBER = "wood_dark"
CHINA = "porcelain"
ARM_Z = 7.45
ARM_FACE = -0.185


# ===== Bins =======================================================================================================
def dumpster(a=0.0):
    """A wheeled steel bin: tapered ribbed tub, a dark rim, fork sleeves on the ends and two black lids."""
    p = prop("GI_Dumpster_01")
    outline = rrect(-0.875, 0.875, -0.43, 0.43, 0.02)
    foot = rrect(-0.855, 0.855, -0.42, 0.42, 0.02)
    hole = rrect(-0.83, 0.83, -0.405, 0.405, 0.01)
    skin(p, [ring("z", 0.14, foot), ring("z", 1.02, outline), ring("z", 1.02, hole), ring("z", 0.188, inset(hole, 0.001))],
         [GREEN, GREEN, DARK, DARK, DARK])
    for x0, x1, y0, y1 in ((-0.89, 0.89, -0.45, -0.405), (-0.89, 0.89, 0.405, 0.45), (-0.89, -0.833, -0.405, 0.405), (0.833, 0.89, -0.405, 0.405)):
        p.box(DARK, ((x0 + x1) / 2, (y0 + y1) / 2, 0.99), (x1 - x0, y1 - y0, 0.065))
    for x in (-0.55, 0.0, 0.55):
        props_lib.rod(p, GREEN, (x, -0.428, 0.2), (x, -0.446, 0.95), w=0.07, h=0.04)
    for s in (-1, 1):
        block(p, DARK, (s * 0.868 - 0.032, -0.25, 0.7), (s * 0.868 + 0.032, 0.25, 0.8), r=0.01, axis="y")
        for y in (-0.31, 0.31):
            p.box(DARK, (s * 0.72, y, 0.145), (0.11, 0.11, 0.03))
            disc(p, RUBBER, (s * 0.72, y, 0.07), 0.07, 0.06, n=12, axis="x")
            disc(p, CHROME, (s * 0.72, y, 0.07), 0.024, 0.072, n=6, axis="x")
    for role, x in (("LidL", -0.45), ("LidR", 0.45)):
        knuckles(p, DARK, "x", (x, 0.453, 1.0413), (x - 0.436, x + 0.436), 0.017, (0, 0, -1), 0.026, length=0.006)
        with p.part(role, pivot=(x, 0.453, 1.0413), axis="x", limit=-115):
            barrel(p, BLACK, "x", (x, 0.453, 1.0413), x - 0.436, x + 0.436, 0.017)
            block(p, BLACK, (x - 0.436, -0.47, 1.025), (x + 0.436, 0.453, 1.059), r=0.012, bev=0.006, axis="z")
            for y in (-0.22, 0.16):
                p.box(BLACK, (x, y, 1.067), (0.72, 0.09, 0.018))
            p.box(DARK, (x, -0.455, 1.07), (0.2, 0.03, 0.02))
    p.slot("Inside", (0, 0, 0.19), (1.6, 0.8, 0.7))
    hang(p, a)
    return p


def trash_can(a=0.0):
    """A galvanised can: ribbed hollow drum, side handles and a domed lid."""
    p = prop("GI_TrashCan_01")
    n = 14
    profile = ((0.0, 0.215), (0.02, 0.232), (0.14, 0.238), (0.155, 0.25), (0.17, 0.239), (0.42, 0.249), (0.435, 0.261), (0.45, 0.25),
               (0.59, 0.257), (0.6, 0.264), (0.6, 0.248), (0.035, 0.215))
    skin(p, [ring("z", z, oval(0, 0, r, r, n=n)) for z, r in profile], CHROME)
    for x in (-0.258, 0.258):
        p.box(DARK, (x, 0, 0.5), (0.024, 0.11, 0.022))
    p.box(DARK, (0, 0.27, 0.591), (0.096, 0.03, 0.016))                                     # the hinge bracket, just under the rim
    knuckles(p, DARK, "x", (0, 0.284, 0.611), (-0.035, 0.035), 0.009, (0, 0, -1), 0.009)
    with p.part("Lid", pivot=(0, 0.284, 0.611), axis="x", limit=-100):
        barrel(p, CHROME, "x", (0, 0.284, 0.611), -0.035, 0.035, 0.009)
        p.box(CHROME, (0, 0.264, 0.611), (0.07, 0.04, 0.012))
        lid = ((0.602, 0.265), (0.618, 0.265), (0.636, 0.17), (0.64, 0.05))
        skin(p, [ring("z", z, oval(0, 0, r, r, n=n)) for z, r in lid], CHROME)
        for x in (-0.045, 0.045):
            p.box(DARK, (x, 0, 0.642), (0.016, 0.03, 0.016))
        p.box(DARK, (0, 0, 0.652), (0.12, 0.034, 0.012))
    p.slot("Inside", (0, 0, 0.04), (0.38, 0.38, 0.5))
    hang(p, a)
    return p


# ===== Lamps ======================================================================================================
def bare_bulb():
    p = prop("GL_BareBulb_01")
    disc(p, BLACK, (0, 0, 0.62), 0.007, 1.16, n=5, axis="z")
    disc(p, BLACK, (0, 0, 1.19), 0.03, 0.02, n=8, axis="z")
    disc(p, DARK, (0, 0, 0.025), 0.026, 0.05, n=8, axis="z")
    disc(p, CHROME, (0, 0, -0.008), 0.02, 0.022, n=8, axis="z")
    glass = ((-0.08, 0.012), (-0.065, 0.031), (-0.045, 0.035), (-0.028, 0.027), (-0.015, 0.015))
    skin(p, [ring("z", z, oval(0, 0, r, r, n=10)) for z, r in glass], "glow_cyan")
    return p


def pole_lamp():
    p = prop("GL_PoleLamp_01")
    skin(p, [ring("z", z, oval(0, 0, r, r, n=8)) for z, r in ((0.0, 0.1), (5.97, 0.07), (6.0, 0.045))], TIMBER)
    disc(p, DARK, (0, -0.42, 5.9), 0.028, 0.78, n=6, axis="y")
    props_lib.rod(p, DARK, (0, -0.06, 5.45), (0, -0.45, 5.89), w=0.025)
    disc(p, DARK, (0, -0.8, 5.89), 0.07, 0.1, n=8, axis="z")
    shade = ((5.68, 0.31), (5.72, 0.3), (5.83, 0.17), (5.87, 0.07))
    skin(p, [ring("z", z, oval(0, -0.8, r, r, n=10)) for z, r in shade], DARK)
    skin(p, [ring("z", z, oval(0, -0.8, r, r, n=10)) for z, r in ((5.52, 0.07), (5.57, 0.15), (5.65, 0.17), (5.695, 0.13))], "glow_cyan")
    disc(p, DARK, (0, -0.075, 1.5), 0.05, 0.03, n=6, axis="y")
    return p


def floodlight_stand():
    """A tripod with a mast and a twin-handled lamp head facing -Y; the head's middle is 3.1 m up."""
    p = prop("GL_FloodlightStand_01")
    for angle in (90, 210, 330):
        x, y = 0.8 * cos(radians(angle)), 0.8 * sin(radians(angle))
        props_lib.rod(p, DARK, (0, 0, 1.15), (x, y, 0.035), w=0.045)
        props_lib.rod(p, CHROME, (0, 0, 0.5), (x * 0.55, y * 0.55, 0.52), w=0.022)
        disc(p, RUBBER, (x, y, 0.018), 0.06, 0.036, n=8, axis="z")
    disc(p, DARK, (0, 0, 1.15), 0.065, 0.16, axis="z")
    disc(p, DARK, (0, 0, 0.5), 0.05, 0.07, axis="z")
    disc(p, CHROME, (0, 0, 1.45), 0.036, 1.9, axis="z")
    disc(p, DARK, (0, 0, 2.0), 0.047, 0.09, axis="z")
    disc(p, CHROME, (0, 0, 2.45), 0.024, 0.9, axis="z")
    p.box(DARK, (0, 0, 2.83), (0.9, 0.06, 0.05))                                            # yoke
    for s in (-1, 1):
        p.box(DARK, (s * 0.44, 0, 2.97), (0.03, 0.06, 0.3))
    block(p, DARK, (-0.42, -0.11, 2.85), (0.42, 0.11, 3.35), r=0.05, bev=0.02)
    frame(p, BLACK, rrect(-0.38, 0.38, 2.89, 3.31, 0.035), rrect(-0.345, 0.345, 2.925, 3.275, 0.025), "y", -0.135, -0.108)
    p.box("paint_white", (0, -0.113, 3.1), (0.7, 0.012, 0.36))
    for x in (-0.12, 0.12):
        p.box(DARK, (x, -0.128, 3.1), (0.022, 0.012, 0.37))
    for k in range(5):                                                                      # cooling fins
        p.box(DARK, (-0.28 + 0.14 * k, 0.14, 3.1), (0.035, 0.09, 0.36))
    return p


# ===== Power line =================================================================================================
def _insulator(p, x, y, z):
    """A pin insulator standing on z: the wire sits 0.17 m above z."""
    disc(p, DARK, (x, y, z + 0.035), 0.016, 0.085, n=6, axis="z")
    profile = ((0.055, 0.04), (0.068, 0.062), (0.105, 0.046), (0.118, 0.03), (0.13, 0.045), (0.152, 0.042), (0.17, 0.02))
    skin(p, [ring("z", z + h, oval(x, y, r, r, n=6)) for h, r in profile], CHINA)


def _skin_at(z):
    """The pole's radius at a height: it tapers, and one corner of its eight faces the street."""
    return 0.17 - 0.06 * z / 8.0


def _pole(p):
    profile = ((0.0, 0.17), (8.0, 0.11))
    skin(p, [ring("z", z, oval(0, 0, r, r, n=8)) for z, r in profile], POLE)
    skin(p, [ring("z", z, oval(0, 0, r, r, n=8)) for z, r in ((0.75, 0.175), (0.78, 0.18), (1.25, 0.173))], TIMBER)
    skin(p, [ring("z", z, oval(0, 0, r, r, n=8)) for z, r in ((7.99, 0.115), (8.045, 0.06))], TIMBER)
    _insulator(p, 0, 0, 8.045)
    props_lib.rod(p, DARK, (0, -_skin_at(1.8) - 0.007, 1.8), (0, -_skin_at(4.2) - 0.007, 4.2), w=0.026, h=0.02)   # ground wire cover
    for z in (2.2, 3.0, 3.8):
        p.box(CHROME, (0, -_skin_at(z) - 0.02, z), (0.055, 0.012, 0.03))
    p.box(CHROME, (0, -_skin_at(5.2) - 0.004, 5.2), (0.11, 0.012, 0.15))                    # pole tag, on the wood


def _arm_along_x(p, z, middle):
    block(p, TIMBER, (-1.0, ARM_FACE - 0.055, z - 0.065), (1.0, ARM_FACE + 0.095, z + 0.065), r=0.022, axis="x")
    for x in ((-0.9, 0.0, 0.9) if middle else (-0.9, 0.9)):
        _insulator(p, x, ARM_FACE, z + 0.065)
    for s in (-1, 1):
        props_lib.rod(p, CHROME, (s * 0.06, ARM_FACE * 0.54, z - 0.75), (s * 0.7, ARM_FACE, z - 0.05), w=0.035, h=0.05)
        disc(p, DARK, (s * 0.7, ARM_FACE - 0.058, z - 0.02), 0.018, 0.016, n=6, axis="y")


def _arm_along_y(p, z):
    block(p, TIMBER, (ARM_FACE - 0.055, -1.0, z - 0.065), (ARM_FACE + 0.095, 1.0, z + 0.065), r=0.022, axis="y")
    for y in (-0.9, 0.9):
        _insulator(p, ARM_FACE, y, z + 0.065)
    for s in (-1, 1):
        props_lib.rod(p, CHROME, (ARM_FACE * 0.54, s * 0.06, z - 0.75), (ARM_FACE, s * 0.7, z - 0.05), w=0.05, h=0.035)


def utility_pole():
    p = prop("GL_UtilityPole_01")
    _pole(p)
    _arm_along_x(p, ARM_Z, False)
    return p


def utility_pole_corner():
    p = prop("GL_UtilityPoleCorner_01")
    _pole(p)
    _arm_along_y(p, ARM_Z)
    _arm_along_x(p, 6.35, True)
    return p


def utility_pole_transformer():
    p = prop("GL_UtilityPoleTransformer_01")
    _pole(p)
    _arm_along_x(p, ARM_Z, False)
    for z in (6.62, 6.3):
        p.box(DARK, (-0.21, 0, z), (0.24, 0.07, 0.05))                                      # hangers
    can = ((6.13, 0.17), (6.16, 0.2), (6.74, 0.2), (6.75, 0.205), (6.79, 0.205), (6.83, 0.15), (6.85, 0.05))
    skin(p, [ring("z", z, oval(-0.5, 0, r, r, n=10)) for z, r in can], CHROME)
    for z in (6.28, 6.6):
        skin(p, [ring("z", z + h, oval(-0.5, 0, 0.204, 0.204, n=10)) for h in (0.0, 0.025)], DARK)
    for y in (-0.08, 0.08):                                                                  # bushings and their leads
        for z, r, h in ((6.85, 0.022, 0.07), (6.885, 0.04, 0.018), (6.915, 0.032, 0.018), (6.94, 0.018, 0.04)):
            disc(p, CHINA, (-0.5, y, z), r, h, n=8, axis="z")
    props_lib.rod(p, BLACK, (-0.5, -0.08, 6.95), (-0.17, -0.04, 7.28), w=0.014)
    p.box(DARK, (0.14, 0, 6.32), (0.1, 0.05, 0.55))                                          # secondary rack
    for z in (6.15, 6.5):
        for x, r, h in ((0.2, 0.026, 0.03), (0.232, 0.042, 0.035), (0.262, 0.03, 0.025)):
            disc(p, CHINA, (x, 0, z), r, h, n=8, axis="x")
    return p


def service_entry():
    """Wall-mounted meter and disconnect with a conduit riser to a weatherhead; origin at the meter box's middle, back on the wall."""
    p = prop("GL_ServiceEntry_01")
    block(p, CHROME, (-0.16, -0.14, -0.22), (0.16, 0.0, 0.22), r=0.02, bev=0.012)
    disc(p, DARK, (0, -0.147, 0.03), 0.118, 0.018, n=14)
    disc(p, CHINA, (0, -0.157, 0.03), 0.088, 0.006, n=14)
    for k in range(4):                                                                       # the meter's little dials
        disc(p, BLACK, (-0.048 + 0.032 * k, -0.161, 0.065), 0.011, 0.004, n=6)
    p.box(DARK, (0, -0.161, 0.0), (0.1, 0.004, 0.022))
    dome = [ring("y", y, oval(0, 0.03, r, r, n=14)) for y, r in ((-0.155, 0.105), (-0.176, 0.092), (-0.184, 0.06))]
    skin(p, dome, "clear_glass")
    block(p, DARK, (-0.06, -0.12, 0.215), (0.06, -0.02, 0.285), r=0.015)
    block(p, CHROME, (-0.13, -0.13, -0.56), (0.13, 0.0, -0.22 - 0.004), r=0.018, bev=0.01)
    block(p, DARK, (-0.022, -0.155, -0.49), (0.022, -0.128, -0.29), r=0.01)
    disc(p, CHROME, (0, -0.07, 1.9), 0.026, 3.3, n=8, axis="z")
    for z in (1.0, 2.3, 3.2):
        p.box(DARK, (0, -0.035, z), (0.08, 0.07, 0.028))
    head = ((3.51, 0.035), (3.56, 0.055), (3.61, 0.052), (3.655, 0.025))
    skin(p, [ring("z", z, oval(0, -0.075, r, r, n=8)) for z, r in head], DARK)
    p.box(DARK, (0, -0.13, 3.6), (0.09, 0.09, 0.06), rot=(35, 0, 0))
    for x in (-0.025, 0.025):
        props_lib.rod(p, BLACK, (x, -0.14, 3.58), (x, -0.17, 3.5), w=0.014)
    return p
