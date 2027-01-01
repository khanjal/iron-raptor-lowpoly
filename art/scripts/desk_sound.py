"""Speakers, headphones and microphones (desk_gear.py builds them). Grilles, cones and microphones face the user (-Y)."""

from math import cos, pi, sin

import fresh_lib as lib
from decor_shapes import paint
from desk_kit import UP, Prop, arc, disc, move, piece, placed
from fresh_lib import block, chamfered, lathe, prism, skin, sweep

BLACK, DARK, RUBBER, STEEL, GALV = "black", "metal_dark", "rubber", "metal_galv", "office_grey"
WOOD, BRASS, CYAN, VIOLET, GREEN, RED = "wood_light", "gold", "glow_cyan", "glow_violet", "glow_green", "glow_red"


def _cone_floor(p, x, z, radius, front, cone, n=10):
    """The inside of a cone: a funnel seen from the front, from the ring down to the dust cap."""
    rows = [[(x + r * cos(2 * pi * k / n), y, z + r * sin(2 * pi * k / n)) for k in range(n)] for y, r in ((front - 0.0050, radius * 0.86), (front - 0.0008, radius * 0.30))]
    p.quads(cone, rows, wrap=True, facing=(0, -1, 0))


def _speaker(p, cx, lamp):
    w, d, h, foot = 0.056, 0.064, 0.205, 0.006
    for sx in (-1, 1):
        for y in (-0.045, 0.045):
            lathe(p, RUBBER, [(0.0, 0.007), (foot + 0.001, 0.008)], centre=(cx + sx * 0.040, y), n=6)
    block(p, WOOD, (cx - w, -d, foot), (cx + w, d, h), cut=0.004)
    prism(p, BLACK, chamfered(cx, (foot + h) / 2, w - 0.005, (h - foot) / 2 - 0.005, 0.005), -d - 0.004, -d + 0.002, bevel=0.001, plane="y")
    front = -d - 0.004
    for z, r, cone in ((0.072, 0.044, DARK), (0.155, 0.023, DARK)):
        lathe(p, RUBBER, [(front + 0.001, r), (front - 0.005, r), (front - 0.0060, r * 0.87), (front - 0.0004, r * 0.86)],
              centre=(cx, z), axis="y", n=10)
        _cone_floor(p, cx, z, r, front, cone)
        lathe(p, "copper", [(front + 0.0005, r * 0.34), (front - 0.0040, r * 0.24)], centre=(cx, z), axis="y", n=8)
    if lamp:
        lathe(p, STEEL, [(front + 0.001, 0.0065), (front - 0.006, 0.0065), (front - 0.007, 0.0055)], centre=(cx + 0.037, 0.185), axis="y", n=8)
        lathe(p, CYAN, [(front + 0.001, 0.0022), (front - 0.0012, 0.0022)], centre=(cx + 0.037, 0.170), axis="y", n=5)


@piece("SpeakersPair")
def speakers_pair():
    """Two small wooden speakers side by side, each with a woofer and a tweeter; the right one has the volume knob and a light."""
    p = Prop("GO_Speakers_Pair_01")
    _speaker(p, -0.112, False)
    _speaker(p, 0.112, True)
    return p


@piece("Soundbar")
def soundbar():
    """A desktop sound bar: a long cloth front between end caps, touch keys on top and a lit strip."""
    p = Prop("GO_Soundbar_01")
    side = [(-0.036, 0.006), (0.036, 0.006), (0.038, 0.012), (0.036, 0.060), (0.030, 0.066), (-0.026, 0.066), (-0.034, 0.060), (-0.042, 0.012)]
    prism(p, DARK, side, -0.160, 0.160, plane="x")
    for s in (-1, 1):
        prism(p, BLACK, lib.inset(lib.counter_clockwise(side), -0.0015), *sorted((s * 0.159, s * 0.172)), bevel=0.003, plane="x")
        block(p, RUBBER, (s * 0.120 - 0.020, -0.028, 0.0), (s * 0.120 + 0.020, 0.028, 0.0075))
    lean = [(-0.0405, 0.0135), (-0.0345, 0.0575), (-0.0375, 0.0575), (-0.0435, 0.0135)]
    prism(p, "fabric_grey", lean, -0.156, 0.156, plane="x")
    paint(p, "fabric_grey", [(CYAN, [(-0.030, 0.0185), (0.030, 0.0185), (0.030, 0.0210), (-0.030, 0.0210)])], where=lambda c: c.y < -0.0365)
    keys = [(GALV, disc(0.0048, 8, x, 0.002)) for x in (-0.036, -0.012, 0.012, 0.036)]
    paint(p, DARK, keys, view=UP, where=lambda c: c.z > 0.0655)
    return p


@piece("SpeakerPortable")
def speaker_portable():
    """A portable speaker: a cloth barrel between rubber ends with a carrying loop, keys along the top."""
    p = Prop("GO_Speaker_Portable_01")
    z, r = 0.0385, 0.034
    lathe(p, "fabric_blue", [(-0.072, r), (0.072, r)], centre=(0, z), axis="x", n=16)
    for s in (-1, 1):
        ends = [(s * 0.070, r + 0.0035), (s * 0.084, r + 0.0035), (s * 0.090, r - 0.002), (s * 0.090, r - 0.009), (s * 0.086, r - 0.012)]
        lathe(p, RUBBER, ends, centre=(0, z), axis="x", n=16)
        lathe(p, GALV, [(s * 0.085, r - 0.0125), (s * 0.0885, r - 0.015)], centre=(0, z), axis="x", n=12)
    block(p, RUBBER, (-0.045, -0.016, 0.0), (0.045, 0.016, 0.0095), cut=0.002)
    block(p, RUBBER, (-0.036, -0.0075, z + r - 0.004), (0.036, 0.0075, z + r + 0.003), cut=0.002)
    marks = [("paint_white", [(x - 0.004, -0.001), (x + 0.004, -0.001), (x + 0.004, 0.001), (x - 0.004, 0.001)]) for x in (-0.022, 0.022)]
    marks += [("paint_white", [(0.021, -0.004), (0.023, -0.004), (0.023, 0.004), (0.021, 0.004)]), (GREEN, disc(0.0028, 8))]
    paint(p, RUBBER, marks, view=UP, where=lambda c: c.z > z + r + 0.002)
    sweep(p, "cloth_red", [(0.082, 0.026, z + 0.014), (0.103, 0.030, z + 0.010), (0.112, 0.020, z - 0.012), (0.103, 0.014, z - 0.026), (0.084, 0.014, z - 0.022)], 0.003, n=5)
    return p


# ===== Headphones ===================================================================================================
def _headphones(p, top, half, shell, pad, trim, slider=STEEL):
    """Headphones hanging by the band: its top underside at height `top`, the cups `half` from the middle, cushions facing in."""
    zc = top - half * 0.98
    thick = 0.0045
    wide, loops = 0.0155, []
    for x, z in arc(half + thick, 4, 176, 12, 0.0, zc):
        r = ((x * x + (z - zc) ** 2) ** 0.5)
        nx, nz = x / r, (z - zc) / r
        loops.append([(x - nx * thick, -wide, z - nz * thick), (x - nx * thick, wide, z - nz * thick), (x + nx * thick, wide, z + nz * thick),
                      (x + nx * thick, -wide, z + nz * thick)])
    skin(p, shell, loops)
    for s in (-1, 1):
        x = s * (half + 0.004)
        block(p, slider, (x - 0.0028, -0.0085, zc - 0.044), (x + 0.0028, 0.0085, zc + 0.014))                       # the slider into the cup
        cup = [(s * (half - 0.006), 0.034), (s * (half + 0.004), 0.037), (s * (half + 0.014), 0.033), (s * (half + 0.0175), 0.022)]
        cz = zc - 0.058
        rings = [[(u, 0.86 * r * cos(2 * pi * k / 12), cz + 1.06 * r * sin(2 * pi * k / 12)) for k in range(12)] for u, r in cup]
        skin(p, shell, rings)
        cushion = [(s * (half - 0.005), 0.035), (s * (half - 0.018), 0.036), (s * (half - 0.022), 0.031), (s * (half - 0.022), 0.019), (s * (half - 0.015), 0.017)]
        skin(p, pad, [[(u, 0.86 * r * cos(2 * pi * k / 12), cz + 1.06 * r * sin(2 * pi * k / 12)) for k in range(12)] for u, r in cushion])
        plate = [[(u, 0.86 * r * cos(2 * pi * k / 10), cz + 1.06 * r * sin(2 * pi * k / 10)) for k in range(10)] for u, r in ((s * (half + 0.0165), 0.017), (s * (half + 0.0195), 0.014))]
        skin(p, trim, plate)
    return zc


@piece("HeadphoneStand")
def headphone_stand():
    """A wooden stand with a pair of over-ear headphones hung on its saddle."""
    p = Prop("GO_HeadphoneStand_01")
    lathe(p, "wood_dark", [(0.0, 0.064), (0.003, 0.068), (0.014, 0.068), (0.018, 0.063)], n=18)
    lathe(p, STEEL, [(0.0165, 0.011), (0.2545, 0.009)], n=10)
    saddle = [*arc(0.052, 148, 32, 6, 0, 0.2136), *arc(0.040, 32, 148, 6, 0, 0.2136)]
    prism(p, "wood_dark", saddle, -0.021, 0.021, bevel=0.0015, plane="y")
    _headphones(p, 0.2635, 0.078, BLACK, "leather_brown", STEEL)
    return p


@piece("HeadsetStand")
def headset_stand():
    """A gaming headset on a slanted stand with a lit foot: pale shells, a microphone on a stalk from the left cup."""
    p = Prop("GO_HeadphoneStand_02")
    base = chamfered(0, 0, 0.062, 0.075, 0.018)
    prism(p, DARK, base, 0.0, 0.016, bevel=0.003)
    ring = lib.inset(base, 0.008)
    paint(p, DARK, [(VIOLET, [ring[k - 1], ring[k], lib.inset(ring, 0.003)[k], lib.inset(ring, 0.003)[k - 1]]) for k in range(8)], view=UP, where=lambda c: c.z > 0.0155)
    prism(p, DARK, [(0.052, 0.014), (0.030, 0.014), (0.010, 0.235), (0.018, 0.252), (0.030, 0.240)], -0.013, 0.013, bevel=0.002, plane="x")
    with placed(p, move(0, 0.002, 0)):
        saddle = [*arc(0.050, 145, 35, 6, 0, 0.2136), *arc(0.036, 35, 145, 6, 0, 0.2136)]
        prism(p, DARK, saddle, -0.022, 0.024, bevel=0.0015, plane="y")
        zc = _headphones(p, 0.2615, 0.080, "paint_white", BLACK, VIOLET)
        # the wearer's left is the model's left, +X
        sweep(p, BLACK, [(0.090, -0.020, zc - 0.072), (0.090, -0.050, zc - 0.088), (0.080, -0.078, zc - 0.098), (0.064, -0.092, zc - 0.101)], 0.0026, n=6)
        lathe(p, BLACK, [(0.048, 0.005), (0.052, 0.0075), (0.064, 0.0075), (0.068, 0.005)], centre=(-0.092, zc - 0.101), axis="x", n=8)
    return p


# ===== Microphones ==================================================================================================
@piece("MicrophoneDesk")
def microphone_desk():
    """A table microphone: a tall capsule in a swivel fork on a heavy round foot, a mesh head, a dial and a light."""
    p = Prop("GO_Microphone_Desk_01")
    lathe(p, BLACK, [(0.0, 0.058), (0.003, 0.061), (0.011, 0.061), (0.016, 0.052)], n=16)
    lathe(p, STEEL, [(0.015, 0.010), (0.040, 0.009)], n=10)
    prism(p, BLACK, [(-0.043, 0.115), (-0.043, 0.046), (-0.034, 0.036), (0.034, 0.036), (0.043, 0.046), (0.043, 0.115), (0.037, 0.115), (0.037, 0.049), (0.031, 0.043),
                     (-0.031, 0.043), (-0.037, 0.049), (-0.037, 0.115)], -0.010, 0.010, plane="y")
    for s in (-1, 1):
        lathe(p, STEEL, [(s * 0.024, 0.006), (s * 0.0445, 0.006), (s * 0.0445, 0.011), (s * 0.052, 0.011), (s * 0.053, 0.009)], centre=(0, 0.103), axis="x", n=10)
    lathe(p, DARK, [(0.062, 0.024), (0.066, 0.0275), (0.142, 0.0275)], n=16)
    lathe(p, STEEL, [(0.1415, 0.0295), (0.149, 0.0295)], n=16)
    lathe(p, GALV, [(0.1485, 0.0275), (0.186, 0.0275), (0.201, 0.021), (0.208, 0.010)], n=14)
    lines = [(BLACK, [(-0.05, z), (0.05, z), (0.05, z + 0.0025), (-0.05, z + 0.0025)]) for z in (0.156, 0.165, 0.174, 0.183)]
    for side in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0)):
        axis = 1 if side[1] else 0
        paint(p, GALV, lines, view=side, where=lambda c, a=axis, s=sum(side): c[a] * s > abs(c[1 - a]) and c.z < 0.186)
    lathe(p, STEEL, [(-0.0260, 0.0085), (-0.0330, 0.0085), (-0.0345, 0.0070)], centre=(0, 0.090), axis="y", n=10)
    lathe(p, RED, [(-0.0260, 0.0032), (-0.0284, 0.0032)], centre=(0, 0.120), axis="y", n=8)
    return p


@piece("MicrophoneBoom")
def microphone_boom():
    """A studio microphone hanging from a jointed arm on a weighted foot, a round pop screen in front of it."""
    p = Prop("GO_Microphone_Boom_01")
    with placed(p, move(-0.023, -0.019, 0)):
        lathe(p, BLACK, [(0.0, 0.074), (0.003, 0.078), (0.016, 0.078), (0.021, 0.070)], centre=(0.085, 0.055), n=16)
        lathe(p, STEEL, [(0.020, 0.013), (0.055, 0.011)], centre=(0.085, 0.055), n=10)
        foot, elbow, tip = (0.085, 0.055, 0.060), (0.145, 0.085, 0.330), (-0.065, -0.030, 0.410)
        for a, b in ((foot, elbow), (elbow, tip)):
            for dy in (-0.008, 0.008):
                sweep(p, DARK, [(a[0], a[1] + dy, a[2]), (b[0], b[1] + dy, b[2])], 0.0048, n=4)
        for x, y, z in (foot, elbow, tip):
            lathe(p, STEEL, [(y - 0.0165, 0.010), (y - 0.0150, 0.0125), (y + 0.0150, 0.0125), (y + 0.0165, 0.010)], centre=(x, z), axis="y", n=10)
        x, y = tip[0], tip[1]
        sweep(p, STEEL, [(x, y, 0.405), (x, y, 0.372)], 0.006, n=8)
        block(p, STEEL, (x - 0.014, y - 0.010, 0.356), (x + 0.014, y + 0.010, 0.376), cut=0.003)
        with placed(p, move(x, y, 0.0)):
            lathe(p, DARK, [(0.360, 0.020), (0.356, 0.024), (0.290, 0.024)], n=14)
            lathe(p, BRASS, [(0.2905, 0.0262), (0.284, 0.0262)], n=14)
            lathe(p, GALV, [(0.2845, 0.0245), (0.250, 0.0245), (0.238, 0.0185), (0.233, 0.009)], n=14)
            sweep(p, BLACK, [(0.022, 0.0, 0.345), (0.050, -0.016, 0.335), (0.058, -0.046, 0.305), (0.0475, -0.062, 0.268)], 0.0026, n=5)
            lib.frame(p, BLACK, [(u, 0.262 + v) for u, v in disc(0.052, 16)], [(u, 0.262 + v) for u, v in disc(0.046, 16)], -0.066, -0.058, plane="y")
            prism(p, RUBBER, [(u, 0.262 + v) for u, v in disc(0.047, 16)], -0.063, -0.061, plane="y")
    return p
