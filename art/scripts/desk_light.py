"""Lamps, camera lights and a fan (desk_gear.py builds them). Lit parts are glow swatches; each has a Light marker where the light is."""

from math import cos, pi, sin

import fresh_lib as lib
from decor_shapes import paint, recolour
from desk_kit import UP, Prop, arc, disc, move, piece, placed, turn
from fresh_lib import block, chamfered, lathe, prism, skin, sweep

BLACK, DARK, STEEL, BRASS, WHITE, WARM, COLD = "black", "metal_dark", "metal_galv", "gold", "paint_white", "glow_warm", "glow_white"
GLASS = "glass_green"


def lit(p, name, pos, colour="warm", reach=3.0, shape="point", aim=None, traits=("power", "blackout")):
    """The light marker of a lamp and what the game may do with it."""
    info = {"colour": colour, "range": reach, "intensity": 1.0, "flicker": False, "when": "on", "shape": shape}
    if aim:
        info["aim"] = list(aim)
    p.emit("light", name, pos=pos, **info)
    p.trait(*traits)


def _joint(p, colour, at, radius=0.011, half=0.014):
    x, y, z = at
    lathe(p, colour, [(x - half, radius * 0.8), (x - half + 0.002, radius), (x + half - 0.002, radius), (x + half, radius * 0.8)], centre=(y, z), axis="x", n=10)


@piece("LampArchitect")
def lamp_architect():
    """An architect's lamp: two pairs of arms with springs on a round foot, a cone shade that looks down in front."""
    p = Prop("GO_Lamp_Architect_01")
    paint_colour = "cloth_red"
    lathe(p, paint_colour, [(0.0, 0.072), (0.003, 0.076), (0.014, 0.076), (0.022, 0.060)], centre=(0, 0.060), n=16)
    lathe(p, STEEL, [(0.021, 0.012), (0.045, 0.010)], centre=(0, 0.060), n=10)
    low, elbow, tip = (0, 0.060, 0.050), (0, 0.128, 0.265), (0, -0.045, 0.430)
    for a, b in ((low, elbow), (elbow, tip)):
        for x in (-0.009, 0.009):
            sweep(p, paint_colour, [(x, a[1], a[2]), (x, b[1], b[2])], 0.0042, n=4)
        ends = [tuple(u + (v - u) * t for u, v in zip(a, b)) for t in (0.10, *(0.14 + 0.05 * k for k in range(7)), 0.48)]
        sweep(p, STEEL, ends, [0.0016, *(0.0052 - 0.0020 * (k % 2) for k in range(7)), 0.0016], n=4)      # the coils show
        for pin in (ends[0], ends[-1]):                                                             # what the spring hooks on to
            lathe(p, STEEL, [(-0.011, 0.0028), (0.011, 0.0028)], centre=pin[1:], axis="x", n=6)
    for at in (low, elbow, tip):
        _joint(p, STEEL, at)
    with placed(p, move(0, tip[1], tip[2]), turn(-24, "X")):
        lathe(p, paint_colour, [(0.022, 0.012), (0.018, 0.018), (-0.030, 0.022), (-0.040, 0.030), (-0.100, 0.066), (-0.100, 0.063), (-0.042, 0.0275), (-0.034, 0.019)], n=14)
        recolour(p, paint_colour, WHITE, lambda c, normal: c.z < -0.0405 and normal.x * c.x + normal.y * c.y < 0)
        lathe(p, WARM, [(-0.034, 0.012), (-0.050, 0.013), (-0.064, 0.021), (-0.078, 0.019), (-0.085, 0.008)], n=10)
    lit(p, "Bulb", (0, tip[1] - 0.030, tip[2] - 0.070), shape="spot", aim=(0, -0.41, -0.91))
    return p


@piece("LampBanker")
def lamp_banker():
    """A banker's lamp: a green glass trough shade, white inside, on a brass stem and a round foot, with a pull chain."""
    p = Prop("GO_Lamp_Banker_01")
    lathe(p, BRASS, [(0.0, 0.072), (0.004, 0.0762), (0.012, 0.0762), (0.018, 0.060), (0.026, 0.030), (0.036, 0.014), (0.060, 0.010), (0.072, 0.015), (0.084, 0.010),
                     (0.262, 0.008)], n=18)
    zc, half = 0.272, 0.133
    outer, inner = arc(0.064, 0, 180, 8, 0, zc), arc(0.060, 180, 0, 8, 0, zc)
    section = [(y, z + (z - zc) * 0.22) for y, z in outer + inner]
    prism(p, GLASS, section, -half, half, plane="x")
    recolour(p, GLASS, WHITE, lambda c, normal: abs(normal.x) < 0.5 and normal.y * c.y + normal.z * (c.z - zc) < 0)
    for s in (-1, 1):
        end = [(y, z + (z - zc) * 0.22) for y, z in arc(0.0632, 0, 180, 8, 0, zc)]
        prism(p, GLASS, end, *sorted((s * half, s * (half - 0.004))), plane="x")
    lathe(p, BRASS, [(-0.137, 0.010), (-0.132, 0.010)], centre=(0, zc + 0.030), axis="x", n=10)
    lathe(p, BRASS, [(0.132, 0.010), (0.137, 0.010)], centre=(0, zc + 0.030), axis="x", n=10)
    lathe(p, BRASS, [(0.255, 0.014), (0.300, 0.014), (0.330, 0.008), (0.346, 0.008), (0.349, 0.014), (0.356, 0.006)], n=10)
    lathe(p, WARM, [(-0.085, 0.006), (-0.078, 0.013), (0.078, 0.013), (0.085, 0.006)], centre=(0, 0.288), axis="x", n=8)
    sweep(p, BRASS, [(0.0, 0.0, 0.270), (0.062, 0.0, 0.270)], 0.0020, n=4)                          # the switch arm under the tube
    sweep(p, BRASS, [(0.060, 0.0, 0.270), (0.060, 0.0, 0.205)], 0.0012, n=4)
    lathe(p, BRASS, [(0.207, 0.002), (0.203, 0.005), (0.193, 0.005), (0.190, 0.002)], centre=(0.060, 0.0), n=8)
    lit(p, "Bulb", (0, 0, 0.270))
    return p


@piece("LampBar")
def lamp_bar():
    """A slim LED lamp: a flat foot with touch keys, a thin upright and a long arm lit underneath."""
    p = Prop("GO_Lamp_Bar_01")
    prism(p, DARK, chamfered(0, 0.065, 0.075, 0.060, 0.016), 0.0, 0.014, bevel=0.003)
    paint(p, DARK, [(STEEL, disc(0.006, 10, x, 0.025)) for x in (-0.022, 0.022)] + [(COLD, disc(0.006, 10, 0.0, 0.025))], view=UP, where=lambda c: c.z > 0.0135)
    prism(p, DARK, chamfered(0, 0.100, 0.014, 0.006, 0.002), 0.012, 0.386)
    _joint(p, STEEL, (0, 0.100, 0.386), 0.011, 0.018)
    with placed(p, move(0, 0.100, 0.386), turn(3, "X")):
        prism(p, DARK, chamfered(0, -0.118, 0.018, 0.124, 0.006), -0.006, 0.006, bevel=0.002)
        paint(p, DARK, [(COLD, [(-0.012, -0.236), (0.012, -0.236), (0.012, -0.040), (-0.012, -0.040)])], view=(0, 0, -1), where=lambda c: c.z < -0.0055)
    lit(p, "Strip", (0, -0.030, 0.370), colour="cool", shape="spot")
    return p


@piece("LampMushroom")
def lamp_mushroom():
    """A mushroom lamp: a wide dome over a flared stem in one glossy color, the light under the dome."""
    p = Prop("GO_Lamp_Mushroom_01")
    colour = "food_orange"
    lathe(p, colour, [(0.0, 0.066), (0.004, 0.070), (0.012, 0.068), (0.050, 0.040), (0.110, 0.030), (0.174, 0.034)], n=18)
    dome = [(0.158, 0.105), (0.164, 0.110), (0.190, 0.106), (0.222, 0.088), (0.246, 0.056), (0.256, 0.020)]
    lathe(p, colour, [*dome[::-1], (0.160, 0.101), (0.186, 0.098), (0.196, 0.094)], n=18)
    lathe(p, WARM, [(0.172, 0.032), (0.172, 0.0990), (0.184, 0.0990)], n=18)
    lathe(p, STEEL, [(0.0180, 0.0045), (0.0285, 0.0038)], centre=(0.0, -0.0585), n=8)
    lit(p, "Bulb", (0, 0, 0.165))
    return p


# ===== Lights for a camera ==========================================================================================
def _round_foot(p, radius, top, n=18):
    lathe(p, BLACK, [(0.0, radius - 0.004), (0.003, radius), (0.012, radius), (0.017, radius - 0.010)], n=n)
    lathe(p, DARK, [(0.016, 0.009), (top * 0.55, 0.009)], n=10)
    lathe(p, BLACK, [(top * 0.55 - 0.012, 0.013), (top * 0.55 + 0.008, 0.013)], n=10)
    lathe(p, STEEL, [(top * 0.55, 0.006), (top, 0.006)], n=8)


@piece("RingLight")
def ring_light():
    """A ring light on a round foot: the ring lit in front, a phone clip in the middle of it."""
    p = Prop("GO_RingLight_01")
    zc, outer, inner, n = 0.352, 0.127, 0.096, 20
    _round_foot(p, 0.078, 0.240, 14)
    block(p, BLACK, (-0.013, -0.018, 0.214), (0.013, 0.011, 0.240), cut=0.003)
    with placed(p, move(0, -0.029, 0)):                                # the ring hangs in front of its pole
        rim = [(u, zc + v) for u, v in disc(outer, n)], [(u, zc + v) for u, v in disc(inner, n)]
        lib.frame(p, BLACK, *rim, 0.000, 0.022, bevel=0.003, plane="y")
        lit_ring = [(u, zc + v) for u, v in disc(outer - 0.0045, n)], [(u, zc + v) for u, v in disc(inner + 0.0045, n)]
        lib.frame(p, COLD, *lit_ring, -0.003, 0.002, plane="y")
        sweep(p, DARK, [(0, 0.014, zc - inner - 0.004), (0, 0.016, zc - 0.060), (0, 0.006, zc - 0.030)], 0.0038, n=6)
        block(p, BLACK, (-0.014, -0.006, zc - 0.052), (0.014, 0.008, zc - 0.018), cut=0.003)
        for z in (zc - 0.052, zc + 0.030):
            block(p, BLACK, (-0.018, -0.018, z - 0.004), (0.018, 0.006, z + 0.004), cut=0.002)
        for x in (-0.010, 0.010):
            sweep(p, STEEL, [(x, 0.001, zc - 0.024), (x, 0.001, zc + 0.030)], 0.0022, n=5)
    lit(p, "Ring", (0, -0.040, zc), colour="cool", shape="spot", aim=(0, -1, 0))
    return p


@piece("LightPanel")
def light_panel():
    """A flat light panel in a tilting fork on a round foot, with a dial and a status light behind."""
    p = Prop("GO_LightPanel_01")
    _round_foot(p, 0.075, 0.215)
    zc, w, h = 0.315, 0.125, 0.090
    fork = [(-w - 0.012, zc + 0.006), (-w - 0.012, 0.214), (w + 0.012, 0.214), (w + 0.012, zc + 0.006), (w + 0.007, zc + 0.006), (w + 0.007, 0.219), (-w - 0.007, 0.219),
            (-w - 0.007, zc + 0.006)]
    prism(p, STEEL, fork, -0.007, 0.007, plane="y")
    for s in (-1, 1):
        lathe(p, BLACK, [(s * (w - 0.003), 0.006), (s * (w + 0.0125), 0.006), (s * (w + 0.0125), 0.012), (s * (w + 0.021), 0.010)], centre=(0, zc), axis="x", n=10)
    with placed(p, move(0, 0, zc), turn(8, "X")):
        prism(p, BLACK, chamfered(0, 0, w, h, 0.010), -0.011, 0.013, bevel=0.003, plane="y")
        paint(p, BLACK, [(COLD, chamfered(0, 0, w - 0.010, h - 0.010, 0.006))], where=lambda c: c.y < -0.0105)
        block(p, DARK, (-0.040, 0.012, -0.050), (0.040, 0.022, 0.030), cut=0.003)
        lathe(p, STEEL, [(0.0215, 0.011), (0.030, 0.011), (0.031, 0.009)], centre=(0.018, -0.020), axis="y", n=10)
        lathe(p, "glow_green", [(0.0215, 0.003), (0.0232, 0.003)], centre=(-0.022, 0.014), axis="y", n=6)
    lit(p, "Panel", (0, -0.020, zc), colour="cool", shape="spot", aim=(0, -0.99, -0.14))
    return p


# ===== Fan ==========================================================================================================
def _blade(p, colour, angle, y, zc):
    """One fan blade: a broad paddle, pitched, thin, from the hub outwards."""
    with placed(p, move(0, 0, zc), turn(angle, "Y")):
        rows = []
        for t, wide in ((0.014, 0.010), (0.030, 0.024), (0.052, 0.031), (0.066, 0.024)):
            rows.append([(t, y + 0.006, wide * 0.6), (t, y - 0.008, -wide), (t, y - 0.010, -wide), (t, y + 0.004, wide * 0.6)])
        skin(p, colour, rows)


@piece("DeskFan")
def desk_fan():
    """A small desk fan: four blades in a round wire cage, a motor behind, a tilting neck on a foot with three keys."""
    p = Prop("GO_DeskFan_01")
    with placed(p, move(0, -0.012, 0)):
        colour, zc, r = "trailer_teal", 0.190, 0.084
        lathe(p, colour, [(0.0, 0.070), (0.004, 0.074), (0.014, 0.072), (0.026, 0.050)], centre=(0, 0.012), n=14)
        prism(p, colour, chamfered(0, 0.030, 0.016, 0.011, 0.004), 0.018, 0.150)
        for x, key_colour in ((-0.018, WHITE), (0.0, WHITE), (0.018, "glow_green")):
            block(p, key_colour, (x - 0.006, -0.043, 0.021), (x + 0.006, -0.033, 0.0295))
        lathe(p, colour, [(0.008, 0.022), (0.014, 0.030), (0.046, 0.028), (0.060, 0.016)], centre=(0, zc), axis="y", n=10)
        block(p, colour, (-0.013, 0.020, 0.140), (0.013, 0.040, 0.172))
        for y, radius in ((-0.032, 0.0035), (0.006, 0.0035)):
            ring = [(u, y, zc + v) for u, v in disc(r, 16)]
            sweep(p, STEEL, ring, radius, n=4, closed=True)
        for k in range(8):
            a = 2 * pi * k / 8
            c, s = cos(a), sin(a)
            path = [(d * c, y, zc + d * s) for d, y in ((0.012, -0.044), (0.055, -0.043), (r, -0.032), (r, 0.006), (0.024, 0.012))]
            sweep(p, STEEL, path, 0.0013, n=3)
        lathe(p, colour, [(-0.0475, 0.012), (-0.0455, 0.017), (-0.0415, 0.017)], centre=(0, zc), axis="y", n=10)
        lathe(p, DARK, [(0.010, 0.008), (-0.006, 0.008), (-0.008, 0.016), (-0.026, 0.016), (-0.030, 0.010)], centre=(0, zc), axis="y", n=10)
        for k in range(4):
            _blade(p, WHITE, 90 * k + 20, -0.015, zc)
    p.trait("power", "noisy")
    return p
