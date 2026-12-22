"""Food, cups and small things on a roadside diner's counter. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (E).

Every plate, cup and glass is a hollow turned shell with a thick rim; food rests on the plate or on other food. Parts and what carries
them are listed in each function's docstring, with its paint sections (swatch -> name).
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHINA, STEEL, CHINA_STRIPE = "porcelain", "metal_galv", "cloth_red"
GLASS, WHITE, BLACK, RED = "clear_glass", "paint_white", "black", "label_red"
YELLOW, COFFEE, CRUST, DOUGH = "paint_yellow", "hair_black", "crust", "dough"
CREAM, BERRY, PAPER, GREEN = "cream", "berry_red", "paper", "plant_green"
DARK_GLASS, DARK_FILL, CHOCOLATE = "clear_brown", "dark_brown", "brown_coat"
SINK = 0.0003                                   # how far a thing goes into what carries it, so that the two touch


# ===== Shapes ======================================================================================================
def turn(p, colour, profile, at=(0.0, 0.0), n=12, z=0.0, phase=0.0, flute=1.0, loop=False):
    """A turned solid from (height, radius) pairs; up the outside and down the inside makes a hollow vessel (with `loop` the
    profile closes on itself, a ring-shaped shell with no floor). `colour` may be one per band."""
    bands = [colour] * (len(profile) - 1) if isinstance(colour, str) else list(colour)
    rings = []
    for h, r in profile:
        rings.append([kit.Vector((at[0] + r * (flute if k % 2 else 1.0) * cos(tau * k / n + phase),
                                  at[1] + r * (flute if k % 2 else 1.0) * sin(tau * k / n + phase), z + h)) for k in range(n)])
    kit.skin(p, rings, bands + [bands[-1]] if loop else bands + [bands[0], bands[-1]], loop=loop)


def tinted(profile, low, high):
    """Band colors of a glass profile: brown glass where its contents stand behind it (heights low..high), clear elsewhere."""
    bands = zip(profile, profile[1:])
    return [DARK_GLASS if min(a[0], b[0]) >= low - 1e-6 and max(a[0], b[0]) <= high + 1e-6 else GLASS for a, b in bands]


def ball(p, colour, at, r, n=6, squash=1.0):
    """A small round lump."""
    x, y, z = at
    turn(p, colour, [(-r * squash, r * 0.5), (-r * 0.45 * squash, r), (r * 0.45 * squash, r), (r * squash, r * 0.5)], (x, y), n=n, z=z)


def ring_wire(p, colour, at, r, wire, n=14):
    """A closed wire ring, level."""
    x, y, z = at
    lib.sweep(p, colour, [(x + r * cos(tau * k / n), y + r * sin(tau * k / n), z) for k in range(n)], wire, n=4, closed=True)


def spoon(p, a, b, width=0.01, colour=STEEL):
    """A spoon: a handle from a to the bowl at b."""
    a, b = kit.Vector(a), kit.Vector(b)
    way = (b - a).normalized()
    lib.sweep(p, colour, [a, a + way * 0.015, b - way * width], [0.004, 0.0022, 0.0022], n=4)
    lib.sweep(p, colour, [b - way * width * 1.2, b - way * width * 0.4, b + way * width * 0.6, b + way * width],
              [0.0022, width * 0.7, width * 0.65, width * 0.25], n=6)


def straw(p, a, b, colour=RED, radius=0.0042, pieces=8):
    """A striped straw from a to b."""
    a, b = kit.Vector(a), kit.Vector(b)
    side = (b - a).orthogonal().normalized()
    other = (b - a).normalized().cross(side)
    rings = [[a.lerp(b, i / pieces) + (side * cos(tau * k / 5) + other * sin(tau * k / 5)) * radius for k in range(5)]
             for i in range(pieces + 1)]
    kit.skin(p, rings, [WHITE if i % 2 else colour for i in range(pieces)] + [colour, colour])


def plate(p, at, radius, z=0.0, stripe=CHINA_STRIPE, n=20):
    """A thick diner plate with a colored band on its rim; returns the height of its well."""
    r = radius
    profile = [(0.0, r * 0.62), (0.004, r * 0.7), (0.019, r), (0.024, r - 0.004), (0.024, r - 0.011), (0.022, r - 0.022),
               (0.011, r * 0.72), (0.009, r * 0.66)]
    colours = [CHINA] * 4 + [stripe] + [CHINA] * 2
    turn(p, colours, profile, at, n=n, z=z)
    return z + 0.009 - SINK


def cup(p, at, z, r, h, stripe=CHINA_STRIPE, handle=1, n=14, fill=True):
    """A thick diner cup with a handle on the +x (handle=1) or -x side, filled with coffee."""
    x, y = at
    profile = [(0, r * 0.62), (0.006, r * 0.8), (h * 0.5, r * 0.97), (h * 0.76, r), (h * 0.86, r), (h, r), (h, r - 0.006),
               (h * 0.3, r - 0.009), (0.012, r * 0.6)]
    turn(p, [CHINA] * 3 + [stripe] + [CHINA] * 4, profile, at, n=n, z=z)
    if fill:
        turn(p, COFFEE, [(0.012 - SINK, r * 0.59), (h * 0.3, r - 0.0092), (h * 0.8, r - 0.0072)], at, n=n, z=z)
    s = handle
    lib.sweep(p, CHINA, [(x + s * (r - 0.003), y, z + h * 0.82), (x + s * (r + h * 0.28), y, z + h * 0.76),
                         (x + s * (r + h * 0.3), y, z + h * 0.45), (x + s * (r - 0.006), y, z + h * 0.24)], h * 0.09, n=6)


def shaker(p, at, z, fill, r=0.019, h=0.062):
    """A glass shaker with its contents showing and a domed steel cap with holes; dark contents stand behind brown glass."""
    line = h * 0.6
    profile = [(0, r), (0.006, r * 1.04), (line, r * 0.95), (h * 0.75, r * 0.92), (h, r * 0.8), (h, r * 0.62), (h * 0.75, r * 0.72),
               (line, r * 0.75), (0.008, r * 0.82)]
    turn(p, tinted(profile, 0.0, line) if fill == DARK_FILL else GLASS, profile, at, n=10, z=z)
    turn(p, fill, [(0.008 - SINK, r * 0.8), (h * 0.42, r * 0.75), (h * 0.6, r * 0.73)], at, n=10, z=z)
    turn(p, STEEL, [(h - 0.004, r * 0.88), (h + 0.006, r * 0.9), (h + 0.014, r * 0.66), (h + 0.018, r * 0.45)], at, n=10, z=z)
    x, y = at
    top = z + h + 0.019
    holes = [(BLACK, road.circle(x + dx * r, y + dy * r, r * 0.09, 6)) for dx, dy in ((0, 0), (0.26, 0.14), (-0.26, 0.14), (0, -0.28))]
    kit.painted(p, STEEL, road.circle(x, y, r * 0.45, 10), holes, lambda u, v: (u, v, top), (0, 0, 1), depth=(0, 0, -0.002))


def coffee_pot(p, at, z, handle, side=(1.0, 0.0)):
    """A glass carafe with coffee standing off its wall, a collar in the handle's color and a handle towards `side`."""
    x, y = at
    profile = [(0, 0.052), (0.014, 0.068), (0.052, 0.075), (0.078, 0.0692), (0.092, 0.066), (0.116, 0.045), (0.152, 0.05),
               (0.152, 0.045), (0.116, 0.04), (0.09, 0.061), (0.078, 0.0637), (0.05, 0.07), (0.016, 0.063), (0.005, 0.05)]
    turn(p, tinted(profile, 0.0, 0.078), profile, at, n=12, z=z)
    turn(p, DARK_FILL, [(0.005 - SINK, 0.048), (0.017, 0.0622), (0.05, 0.0692), (0.0777, 0.063)], at, n=12, z=z)
    turn(p, handle, [(0.122, 0.0455), (0.122, 0.052), (0.142, 0.054), (0.142, 0.048)], at, n=12, z=z)
    sx, sy = side
    points = [(x + sx * a, y + sy * a, z + b) for a, b in ((0.05, 0.136), (0.098, 0.142), (0.108, 0.105), (0.098, 0.045), (0.07, 0.035))]
    lib.sweep(p, handle, points, [0.008, 0.01, 0.009, 0.009, 0.006], n=6)
    road.pill(p, handle, (x - sx * 0.047, y - sy * 0.047, z + 0.138), (x - sx * 0.066, y - sy * 0.066, z + 0.147), 0.008, n=6)


# ===== Glasses and pots ============================================================================================
def _swirl(p, at, z, r):
    """Whipped cream: stacked star-shaped turns that twist as they narrow."""
    rings = []
    for i, (h, s) in enumerate(((0.0, 0.92), (0.012, 1.0), (0.018, 0.7), (0.028, 0.74), (0.034, 0.45), (0.045, 0.42), (0.058, 0.08))):
        rings.append([kit.Vector((at[0] + r * s * (0.72 if k % 2 else 1.0) * cos(tau * k / 12 + i * 0.3),
                                  at[1] + r * s * (0.72 if k % 2 else 1.0) * sin(tau * k / 12 + i * 0.3), z + h)) for k in range(12)])
    kit.skin(p, rings, WHITE)


def _shake_glass(p, at, z, fill, straw_colour=RED, top=True, spoon_colour=STEEL):
    """A fluted footed glass, full; with cream, cherry, straw and long spoon when `top`."""
    x, y = at
    profile = [(0, 0.038), (0.006, 0.037), (0.012, 0.011), (0.038, 0.01), (0.05, 0.022), (0.158, 0.0436), (0.16, 0.044),
               (0.172, 0.045), (0.172, 0.04), (0.158, 0.0385), (0.056, 0.019)]
    turn(p, tinted(profile, 0.05, 0.158) if fill == CHOCOLATE else GLASS, profile, at, n=16, z=z, flute=0.94)
    turn(p, fill, [(0.056 - SINK, 0.0182), (0.158, 0.037)], at, n=16, z=z, flute=0.94)
    if not top:
        return
    _swirl(p, at, z + 0.158, 0.037)
    ball(p, BERRY, (x - 0.004, y - 0.004, z + 0.22), 0.012, n=8)
    lib.sweep(p, GREEN, [(x - 0.004, y - 0.004, z + 0.229), (x - 0.002, y - 0.006, z + 0.242), (x + 0.008, y - 0.008, z + 0.25)], 0.0013)
    straw(p, (x - 0.004, y, z + 0.085), (x + 0.04, y - 0.005, z + 0.255), straw_colour)
    spoon(p, (x - 0.05, y + 0.01, z + 0.245), (x - 0.004, y + 0.004, z + 0.075), 0.011, spoon_colour)


def milkshake_strawberry():
    """Footed fluted glass of pink shake; cream swirl on the shake, cherry in the cream, straw and long spoon standing in the glass.

    Paint sections: pink -> Shake; paint_white -> Cream; label_red -> Straw stripes; berry_red -> Cherry; plant_green -> Stem;
    metal_galv -> Spoon; clear_glass -> Glass
    """
    p = kit.prop("RS_Milkshake_01")
    _shake_glass(p, (0.0, 0.0), 0.0, "pink")
    return p


def milkshake_with_cup():
    """A full chocolate shake glass and beside it the steel mixing cup (open, hollow, with what is left in it) on the counter.

    Paint sections: brown_coat -> Shake; clear_brown -> Glass round the shake; clear_glass -> Glass foot and rim; paint_white ->
    Cream; metal_galv -> Mixing cup; label_red -> Straw stripes; berry_red -> Cherry; plant_green -> Stem
    """
    p = kit.prop("RS_Milkshake_02")
    _shake_glass(p, (-0.052, -0.01), 0.0, CHOCOLATE)
    at = (0.055, 0.015)
    turn(p, STEEL, [(0, 0.028), (0.008, 0.032), (0.07, 0.043), (0.17, 0.045), (0.176, 0.049), (0.18, 0.046), (0.17, 0.041),
                    (0.072, 0.04), (0.012, 0.027)], at, n=14)
    turn(p, CHOCOLATE, [(0.012 - SINK, 0.0262), (0.04, 0.0335)], at, n=14)
    return p


# ===== Shakers, pourers, jars ======================================================================================
def salt_pepper():
    """Two glass shakers side by side, steel domed caps with holes.

    Paint sections: clear_glass -> Glass; clear_brown -> Pepper glass; paint_white -> Salt; dark_brown -> Pepper; metal_galv -> Caps;
    black -> Holes
    """
    p = kit.prop("RS_SaltPepper_01")
    shaker(p, (-0.026, 0.0), 0.0, WHITE, r=0.021, h=0.068)
    shaker(p, (0.026, 0.0), 0.0, DARK_FILL, r=0.021, h=0.068)
    return p


def sugar_pourer():
    """A glass pourer with sugar, a steel screw top, a spout and a flap over its mouth on a pin.

    Paint sections: clear_glass -> Glass; paint_white -> Sugar; metal_galv -> Top and spout; metal_dark -> Flap
    """
    p = kit.prop("RS_SugarPourer_01")
    turn(p, GLASS, [(0, 0.033), (0.008, 0.0375), (0.09, 0.033), (0.105, 0.03), (0.105, 0.026), (0.088, 0.029), (0.012, 0.032)], n=14)
    turn(p, WHITE, [(0.012 - SINK, 0.0312), (0.05, 0.03), (0.062, 0.012)], n=14)
    turn(p, STEEL, [(0.1, 0.0335), (0.114, 0.0335), (0.128, 0.022), (0.134, 0.012)], n=14)
    lib.sweep(p, STEEL, [(0, -0.008, 0.128), (0, -0.024, 0.138), (0, -0.038, 0.14)], [0.011, 0.009, 0.007], n=8)
    pivot = (0.0, -0.022, 0.1495)
    for x in (-0.009, 0.009):
        lib.rod(p, STEEL, (x, -0.022, 0.13), (x, -0.022, 0.151), 0.0024, n=4)
    with p.part("Flap", pivot=pivot, axis="x", limit=-55.0):
        lib.rod(p, "metal_dark", (-0.0062, -0.022, 0.1495), (0.0062, -0.022, 0.1495), 0.0022, n=6)
        lib.sweep(p, "metal_dark", [(0, -0.022, 0.1495), (0, -0.033, 0.1495), (0, -0.044, 0.146)], [0.0026, 0.0085, 0.0075], n=6)
    return p


def creamer():
    """A small steel pitcher: hollow body, lip spout, handle, and a lid on a hinge at the handle side.

    Paint sections: metal_galv -> Pitcher; metal_dark -> Lid; cream -> Cream
    """
    p = kit.prop("RS_Creamer_01")
    turn(p, STEEL, [(0, 0.028), (0.006, 0.033), (0.04, 0.038), (0.085, 0.03), (0.092, 0.031), (0.092, 0.027), (0.04, 0.034),
                    (0.008, 0.028)], n=14)
    turn(p, CREAM, [(0.008 - SINK, 0.0272), (0.04, 0.0338), (0.064, 0.0316)], n=14)
    lib.sweep(p, STEEL, [(-0.027, 0, 0.076), (-0.038, 0, 0.084), (-0.047, 0, 0.091)], [0.01, 0.007, 0.002], n=6)
    lib.sweep(p, STEEL, [(0.029, 0, 0.083), (0.056, 0, 0.08), (0.058, 0, 0.042), (0.035, 0, 0.026)], 0.0048, n=6)
    pivot = (0.0322, 0.0, 0.0958)
    with p.part("Lid", pivot=pivot, axis="y", limit=85.0):
        turn(p, "metal_dark", [(0.0917, 0.031), (0.097, 0.03), (0.103, 0.017), (0.104, 0.006)], n=14)
        ball(p, "metal_dark", (0, 0, 0.109), 0.007, n=8)
        lib.rod(p, "metal_dark", (0.0322, -0.007, 0.0958), (0.0322, 0.007, 0.0958), 0.0032, n=6)
    for y in (-0.0108, 0.0108):
        lib.rod(p, STEEL, (0.0322, y - 0.0033, 0.0958), (0.0322, y + 0.0033, 0.0958), 0.0036, n=6)
        lib.rod(p, STEEL, (0.0322, y, 0.0958), (0.027, y, 0.084), 0.0026, n=4)
    return p


def straw_jar():
    """A tall glass jar on a foot; the steel lid slides up and lifts the bundle of striped straws that stand on the jar's floor.

    Paint sections: clear_glass -> Glass; metal_galv -> Lid; label_red -> Straw stripes; paint_white -> Straws
    """
    p = kit.prop("RS_StrawJar_01")
    turn(p, GLASS, [(0, 0.05), (0.012, 0.055), (0.022, 0.047), (0.232, 0.047), (0.232, 0.043), (0.024, 0.043)], n=16)
    with p.part("Lid", pivot=(0, 0, 0.232), kind="slide", axis="z", limit=0.11):
        turn(p, STEEL, [(0.2317, 0.05), (0.242, 0.05), (0.254, 0.026), (0.258, 0.01)], n=16)
        ball(p, STEEL, (0, 0, 0.269), 0.013, n=10)
        turn(p, STEEL, [(0.228, 0.038), (0.2335, 0.038)], n=16)
        spots = [(0.028 * cos(tau * k / 9), 0.028 * sin(tau * k / 9)) for k in range(9)] + [(0.012, 0.004), (-0.01, -0.008), (-0.004, 0.012)]
        for x, y in spots:
            straw(p, (x, y, 0.024 - SINK), (x, y, 0.229), pieces=7)
    return p


def _bottle(p, at, z, colour, r=0.029, h=0.145):
    """A squeeze bottle with a screw cap and a pointed nozzle."""
    turn(p, colour, [(0, r * 0.85), (0.008, r), (h * 0.72, r), (h * 0.86, r * 0.6), (h, r * 0.55)], at, n=12, z=z)
    turn(p, "cap_red" if colour == RED else colour, [(h - 0.002, r * 0.66), (h + 0.016, r * 0.62), (h + 0.02, r * 0.3),
                                                    (h + 0.052, 0.003)], at, n=10, z=z)


def squeeze_bottles():
    """A ketchup and a mustard bottle standing side by side.

    Paint sections: label_red -> Ketchup bottle; cap_red -> Ketchup cap; paint_yellow -> Mustard bottle
    """
    p = kit.prop("RS_SqueezeBottles_01")
    _bottle(p, (-0.035, 0.0), 0.0, RED, r=0.032, h=0.146)
    _bottle(p, (0.035, 0.0), 0.0, YELLOW, r=0.032, h=0.146)
    return p


def _wire_caddy(p, menus):
    """A wire frame on the counter: a rim round a base grid, a ring per bottle and shaker on two legs, and an upright carrying
    handle from end rail to end rail."""
    wire = STEEL
    outer, hole = (kit.rrect(-x, x, -y, y, 0.006, seg=1) for x, y in ((0.1232, 0.0852), (0.1168, 0.0788)))
    for z in (0.004, 0.05):
        kit.frame(p, wire, outer, hole, "z", z - 0.003, z + 0.003, bev=0.001)
    for x in (-0.12, 0.12):
        for y in (-0.082, 0.082):
            lib.rod(p, wire, (x, y, 0.001), (x, y, 0.0495), 0.0031, n=4)
    for x in (-0.075, -0.012, 0.034, 0.05, 0.095, 0.112):
        lib.rod(p, wire, (x, -0.082, 0.004), (x, 0.082, 0.004), 0.0028, n=4)
    for x, colour in ((-0.078, RED), (-0.012, YELLOW)):
        _bottle(p, (x, 0.022), 0.006 - SINK, colour, r=0.029, h=0.135)
        ring_wire(p, wire, (x, 0.022, 0.07), 0.0306, 0.0028)
        for dy in (-0.0306, 0.0306):
            edge = 0.082 if dy > 0 else -0.082
            lib.sweep(p, wire, [(x, 0.022 + dy, 0.07), (x, edge, 0.05)], 0.0028, n=4)
    for x, fill in ((-0.075, WHITE), (-0.012, DARK_FILL)):
        shaker(p, (x, -0.052), 0.006 - SINK, fill)
        ring_wire(p, wire, (x, -0.052, 0.045), 0.0197, 0.0025, n=10)
        lib.rod(p, wire, (x, -0.0717, 0.045), (x, -0.082, 0.05), 0.0025, n=4)
    mid, top = -0.02, 0.235                             # the handle's plane: between the bottles behind and the shakers in front
    for x in (-0.12, 0.12):
        lib.rod(p, wire, (x, mid, 0.0045), (x, mid, 0.0495), 0.0029, n=4)
    lib.sweep(p, wire, [(-0.12, mid, 0.049), (-0.12, mid, 0.155), (-0.068, mid, top - 0.018), (0, mid, top),
                        (0.068, mid, top - 0.018), (0.12, mid, 0.155), (0.12, mid, 0.049)], 0.004, n=5)
    if menus:
        _caddy_menus(p)
    else:
        _caddy_sugar(p)


def _caddy_sugar(p):
    """The sugar packets leaning in an open wire box."""
    for i, colour in enumerate((PAPER, "pink", PAPER, "fabric_blue", PAPER, "pink")):
        y = -0.06 + i * 0.022
        kit.block(p, colour, (0.044, y, 0.006 - SINK), (0.105, y + 0.018, 0.085 + 0.004 * (i % 2)), r=0.004, bev=0.002, axis="y")
    for y in (-0.064, 0.072):
        lib.sweep(p, STEEL, [(0.032, y, 0.004), (0.032, y, 0.055), (0.112, y, 0.055), (0.112, y, 0.004)], 0.0028, n=4)
    for x in (0.032, 0.112):
        lib.rod(p, STEEL, (x, -0.064, 0.055), (x, 0.072, 0.055), 0.0028, n=4)


def _caddy_menus(p):
    """Two menus standing at the back and a stack of napkins under a wire in front of them."""
    for y, colour in ((0.046, "navy"), (0.06, "fabric_red")):
        marks = [(PAPER, road.rect(0.058, 0.17, 0.102, 0.19)), (PAPER, road.rect(0.058, 0.13, 0.102, 0.137)),
                 (PAPER, road.rect(0.058, 0.11, 0.094, 0.117))]
        road.card(p, colour, road.rect(0.044, 0.006 - SINK, 0.114, 0.215), marks, road.face_front(y), road.FRONT, (0, 0.008, 0))
    for i in range(5):
        kit.block(p, PAPER if i % 2 else WHITE, (0.036, -0.066, 0.006 - SINK + i * 0.0108), (0.112, 0.01, 0.017 - SINK + i * 0.0108), r=0.003,
                  bev=0.001, axis="z")
    lib.sweep(p, STEEL, [(0.026, -0.03, 0.004), (0.028, -0.03, 0.062), (0.12, -0.03, 0.062), (0.12, -0.03, 0.05)], 0.0028, n=4)


def caddy_plain():
    """Wire caddy with ketchup and mustard in rings, salt and pepper in rings, sugar packets in a wire box.

    Paint sections: metal_galv -> Wire; label_red -> Ketchup; cap_red -> Ketchup cap; paint_yellow -> Mustard; clear_glass ->
    Glass; clear_brown -> Pepper glass; paint_white -> Salt; paper -> White packets; dark_brown -> Pepper; pink -> Sweetener packets;
    fabric_blue -> Middle packet; black -> Holes
    """
    p = kit.prop("RS_CondimentCaddy_01")
    _wire_caddy(p, menus=False)
    return p


def caddy_menus():
    """The same caddy with two menus and a stack of napkins instead of the sugar.

    Paint sections: metal_galv -> Wire; label_red -> Ketchup; cap_red -> Ketchup cap; paint_yellow -> Mustard; navy -> Front
    menu; fabric_red -> Back menu; paper -> Napkins; clear_glass -> Glass; clear_brown -> Pepper glass; paint_white -> Salt;
    dark_brown -> Pepper; black -> Holes
    """
    p = kit.prop("RS_CondimentCaddy_02")
    _wire_caddy(p, menus=True)
    return p


# ===== Donuts, coins, cups and paper =================================================================================
def donut(p, at, z, icing, r=0.037, thick=0.0175):
    """A ring donut lying on z: cake, icing over its top."""
    x, y = at
    path = [(x + r * cos(tau * k / 8), y + r * sin(tau * k / 8), z + thick * 0.92) for k in range(8)]
    lib.sweep(p, CRUST, path, thick, n=6, closed=True)
    lib.sweep(p, icing, [(a, b, c + thick * 0.45) for a, b, c in path], thick * 0.82, n=5, closed=True)


def donut_stand():
    """A china pedestal plate with five donuts, three below and two stacked on them, under a glass dome with a knob that lifts off.

    Paint sections: porcelain -> Stand; cloth_red -> Rim band; crust -> Donuts; pink -> Strawberry icing; fabric_brown -> Chocolate icing;
    paint_white -> White icing; dough -> Plain icing; clear_glass -> Dome; metal_galv -> Knob
    """
    p = kit.prop("RS_DonutStand_01")
    turn(p, CHINA, [(0, 0.085), (0.012, 0.08), (0.03, 0.032), (0.082, 0.03), (0.098, 0.07)], n=18)
    turn(p, [CHINA, CHINA_STRIPE, CHINA, CHINA], [(0.096, 0.09), (0.102, 0.158), (0.116, 0.16), (0.118, 0.152), (0.112, 0.146)], n=22)
    top = 0.112 - SINK
    for k, icing in enumerate(("pink", "fabric_brown", WHITE)):
        a = tau * k / 3 + 0.3
        donut(p, (0.064 * cos(a), 0.064 * sin(a)), top, icing)
    donut(p, (-0.008, 0.006), top + 0.034, DOUGH)
    donut(p, (0.006, -0.004), top + 0.069, "pink")
    with p.part("Dome", pivot=(0, 0, 0.116), kind="slide", axis="z", limit=0.15):
        turn(p, GLASS, [(0.112 - SINK, 0.132), (0.17, 0.13), (0.215, 0.11), (0.248, 0.074), (0.264, 0.03), (0.265, 0.006),
                        (0.261, 0.006), (0.259, 0.03), (0.243, 0.071), (0.212, 0.106), (0.169, 0.126), (0.112 - SINK, 0.128)], n=20, loop=True)
        turn(p, STEEL, [(0.261, 0.02), (0.27, 0.012), (0.282, 0.012)], n=10)
        ball(p, STEEL, (0, 0, 0.29), 0.016, n=10)
    return p


def _bill(p, x, y, z, lean):
    """A dollar bill standing and leaning across the jar."""
    place = lambda u, v: (x + u + lean * v, y, z + v)
    marks = [("plant_green", road.circle(0.0, 0.045, 0.012, 8)), ("plant_green", road.rect(-0.014, 0.012, 0.014, 0.018))]
    kit.painted(p, "fabric_green", road.rect(-0.021, 0.0, 0.021, 0.08), marks, place, road.FRONT, depth=(0, 0.0015, 0))


def tip_jar():
    """A glass jar with a rolled rim: coins heaped on its floor, bills standing in them and leaning on the wall.

    Paint sections: clear_glass -> Jar; fabric_green -> Bills; plant_green -> Bill print; gold -> Coins; metal_galv -> Silver coins
    """
    p = kit.prop("RS_TipJar_01")
    turn(p, GLASS, [(0, 0.052), (0.008, 0.06), (0.14, 0.06), (0.16, 0.047), (0.172, 0.047), (0.176, 0.05), (0.18, 0.046),
                    (0.174, 0.043), (0.16, 0.043), (0.138, 0.056), (0.01, 0.056)], n=16)
    for k in range(16):
        a = k * 2.4
        r = 0.04 * ((k % 4) / 3.0)
        turn(p, "gold" if k % 3 else STEEL, [(0, 0.012 - 0.0002 * (k // 4)), (0.003 + 0.0004 * k, 0.012)], (r * cos(a), r * sin(a)), n=8, z=0.01 - SINK)
    for x, y, lean in ((-0.015, -0.012, -0.22), (0.014, 0.004, 0.18), (-0.004, 0.022, 0.05)):
        _bill(p, x, y, 0.01 - SINK, lean)
    return p


def coffee_cup():
    """A thick cup full of coffee on a saucer, a spoon lying on the saucer's rim in front.

    Paint sections: porcelain -> Cup and saucer; cloth_red -> Stripes; hair_black -> Coffee; metal_galv -> Spoon
    """
    p = kit.prop("RS_CoffeeCup_01")
    turn(p, [CHINA, CHINA, CHINA, CHINA_STRIPE, CHINA, CHINA], [(0, 0.045), (0.004, 0.052), (0.014, 0.074), (0.0175, 0.071),
                                                               (0.0165, 0.064), (0.0095, 0.048), (0.008, 0.042)], n=20)
    cup(p, (0.0, 0.006), 0.008 - SINK, 0.045, 0.072, handle=1)
    spoon(p, (-0.072, -0.02, 0.022), (-0.02, -0.055, 0.0165), 0.01)
    return p


def _leaf_marks(x0, x1, colour):
    """A menu page's print: a colored header, a dish picture and gray lines."""
    w = x1 - x0
    marks = [(colour, road.rect(x0 + 0.014, 0.096, x1 - 0.014, 0.135)), (PAPER, road.rect(x0 + 0.05, 0.11, x1 - 0.05, 0.121))]
    for i, v in enumerate((0.066, 0.042, 0.018, -0.006, -0.03)):
        marks.append(("hair_grey", road.rect(x0 + 0.02, v, x0 + w * (0.62 - 0.04 * (i % 2)), v + 0.007)))
        marks.append(("metal_dark", road.rect(x1 - 0.045, v, x1 - 0.02, v + 0.007)))
    marks.append(("food_orange", road.circle(x0 + w / 2, -0.085, 0.036, 12)))
    marks.append((CRUST, road.circle(x0 + w / 2, -0.085, 0.022, 10)))
    return marks


def diner_menu():
    """An open folded menu lying flat: two laminated leaves joined by a spine, a cover strip round each, pages printed with bars.

    Paint sections: navy -> Covers; paper -> Pages; label_red -> Headings; hair_grey -> Text lines; metal_dark -> Prices;
    food_orange -> Pictures; crust -> Picture centers
    """
    p = kit.prop("RS_DinerMenu_01")
    for x0, x1 in ((-0.228, -0.003), (0.003, 0.228)):
        kit.block(p, "navy", (x0, -0.152, 0.0), (x1, 0.152, 0.004), r=0.008, bev=0.0015, axis="z")
        kit.painted(p, PAPER, road.rect(x0 + 0.008, -0.142, x1 - 0.008, 0.142), _leaf_marks(x0 + 0.008, x1 - 0.008, RED),
                    lambda u, v: (u, v, 0.0052), (0, 0, 1), depth=(0, 0, -0.0016))
    lib.rod(p, "navy", (0, -0.148, 0.0036), (0, 0.148, 0.0036), 0.0036, n=6)
    return p


def _check(p, x, y, z, angle):
    """A guest check: a paper slip with a red head and ruled lines, turned by `angle`."""
    ca, sa = cos(angle), sin(angle)
    place = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca, z + 0.0012)
    marks = [("label_red", road.rect(-0.03, 0.045, 0.03, 0.058))]
    marks += [("label_blue", road.rect(-0.03, v, 0.03, v + 0.0025)) for v in (0.028, 0.012, -0.004, -0.02, -0.036)]
    marks.append((BLACK, road.rect(0.004, -0.056, 0.03, -0.049)))
    kit.painted(p, PAPER, road.rect(-0.036, -0.065, 0.036, 0.065), marks, place, (0, 0, 1), depth=(0, 0, -0.0012))


def guest_check():
    """A check pad (cardboard back, paper block, top slip) with a pen lying on it, and beside it a small tray with a check and mints.

    Paint sections: fabric_brown -> Pad back; paper -> Checks; label_red -> Check heads; label_blue -> Rules; black -> Tray;
    rubber -> Pen cap; metal_galv -> Pen; paint_white -> Mints; plant_green -> Mint stripes
    """
    p = kit.prop("RS_GuestCheck_01")
    kit.block(p, "fabric_brown", (-0.1, -0.072, 0.0), (-0.016, 0.075, 0.004), r=0.004, bev=0.001, axis="z")
    kit.block(p, PAPER, (-0.095, -0.066, 0.004 - SINK), (-0.021, 0.066, 0.014), r=0.002, bev=0.001, axis="z")
    _check(p, -0.058, 0.0, 0.014 - SINK, 0.0)
    road.pill(p, STEEL, (-0.082, -0.05, 0.0196), (-0.04, 0.035, 0.0196), 0.005, n=6)
    road.pill(p, "rubber", (-0.043, 0.029, 0.0196), (-0.026, 0.064, 0.0196), 0.0056, n=6)
    kit.slab(p, BLACK, kit.rrect(0.004, 0.1, -0.075, 0.075, 0.02, seg=2), "z", 0.0, 0.006, bev=0.002)
    for lo, hi in (((0.004, -0.06), (0.009, 0.06)), ((0.095, -0.06), (0.1, 0.06))):
        kit.block(p, BLACK, (lo[0], lo[1], 0.005), (hi[0], hi[1], 0.012), r=0.001, bev=0.001, axis="z")
    _check(p, 0.052, 0.006, 0.006 - SINK, 0.18)
    for x, y in ((0.03, -0.04), (0.064, -0.05), (0.075, -0.022)):
        turn(p, [WHITE, "plant_green", WHITE], [(0, 0.008), (0.003, 0.012), (0.006, 0.012), (0.009, 0.008)], (x, y), n=8, z=0.006 - SINK)
    return p


# ===== Food ========================================================================================================
def _blob(cx, cy, rx, ry, n=14, seed=0, wobble=0.12):
    """A lumpy round outline."""
    return [(cx + rx * (1 + wobble * sin(3 * k * tau / n + seed) * cos(k * tau / n * 2 + seed)) * cos(tau * k / n),
             cy + ry * (1 + wobble * sin(3 * k * tau / n + seed) * cos(k * tau / n * 2 + seed)) * sin(tau * k / n)) for k in range(n)]


def _egg(p, x, y, z, seed):
    """A fried egg: a ragged white with a raised yolk."""
    kit.slab(p, "egg_white", _blob(x, y, 0.044, 0.04, seed=seed, wobble=0.16), "z", z, z + 0.006, bev=0.003)
    turn(p, YELLOW, [(0.0055, 0.018), (0.011, 0.0175), (0.016, 0.012), (0.018, 0.004)], (x + 0.004, y - 0.003), n=12, z=z)


def _bacon(p, x0, x1, y, z, phase):
    """A wavy strip of bacon: meat, a fat streak and meat, side by side along x."""
    for off, wide, lift, colour in ((-0.011, 0.0094, 0.0, "meat_red"), (-0.0019, 0.0062, 0.0004, "cream"), (0.004, 0.009, 0.0001, "rust_dark")):
        rings = []
        for i in range(9):
            x = x0 + (x1 - x0) * i / 8
            low = z + lift + 0.004 * (1 - cos(i * pi * 0.75 + phase)) * 0.5
            rings.append(kit.ring("x", x, [(y + off, low), (y + off + wide, low), (y + off + wide, low + 0.005), (y + off, low + 0.005)]))
        kit.skin(p, rings, colour)


def breakfast_eggs():
    """A plate with two fried eggs, two strips of bacon and a slice of toast, all resting in the well.

    Paint sections: porcelain -> Plate; cloth_red -> Rim band; egg_white -> Egg whites; paint_yellow -> Yolks; meat_red -> Bacon;
    rust_dark -> Bacon edges; cream -> Bacon fat; crust -> Toast crust; dough -> Toast
    """
    p = kit.prop("RS_Breakfast_01")
    z = plate(p, (0, 0), 0.135)
    _egg(p, -0.038, -0.028, z, 1.0)
    _egg(p, 0.043, -0.032, z, 3.0)
    _bacon(p, -0.072, 0.054, 0.028, z, 0.0)
    _bacon(p, -0.052, 0.07, 0.056, z, 1.4)
    for x, top, colour in ((0.058, 0.01, CRUST), (0.058, 0.01, DOUGH)):
        size = 0.031 if colour == CRUST else 0.025
        outline = kit.rrect(x - size, x + size, 0.018 - size, 0.018 + size, 0.006, 0.014, seg=2)
        low, high = (z, z + top) if colour == CRUST else (z + top - 0.0004, z + top + 0.0022)
        kit.slab(p, colour, outline, "z", low, high, bev=0.001)
    return p


def _pancake(p, x, y, z, r, seed):
    """One pancake: pale sides, a browned top."""
    rings = [kit.ring("z", z + h, _blob(x, y, r * s, r * s, n=18, seed=seed, wobble=0.04))
             for h, s in ((0, 0.93), (0.005, 1.0), (0.01, 0.97), (0.012, 0.86))]
    kit.skin(p, rings, [CRUST, DOUGH, CRUST, DOUGH, CRUST])


def pancake_stack():
    """A plate with four pancakes, syrup pooled on top and running down the sides, and a butter pat melting in it.

    Paint sections: porcelain -> Plate; cloth_red -> Rim band; dough -> Batter; crust -> Browned tops; rust -> Syrup;
    banana_yellow -> Butter
    """
    p = kit.prop("RS_Breakfast_02")
    z = plate(p, (0, 0), 0.135)
    for i, (x, y, r) in enumerate(((0.0, 0.0, 0.082), (0.004, -0.003, 0.079), (-0.004, 0.002, 0.077), (0.002, 0.0, 0.075))):
        _pancake(p, x, y, z + 0.0117 * i, r, i * 1.7)
    top = z + 0.047
    kit.slab(p, "rust", _blob(0.0, 0.0, 0.054, 0.05, n=18, seed=2.0, wobble=0.3), "z", top - 0.001, top + 0.0025, bev=0.001)
    for a, reach, drop in ((-1.9, 0.077, 0.036), (-0.7, 0.078, 0.022), (-2.8, 0.079, 0.046), (0.8, 0.077, 0.03)):
        c, s = cos(a), sin(a)
        path = [(0.04 * c, 0.04 * s, top + 0.001), (0.07 * c, 0.07 * s, top), (reach * c, reach * s, top - 0.006),
                (reach * c * 1.01, reach * s * 1.01, top - drop)]
        lib.sweep(p, "rust", path, [0.008, 0.006, 0.005, 0.0035], n=5)
    kit.slab(p, "banana_yellow", kit.rrect(-0.02, 0.018, -0.016, 0.018, 0.005, seg=1), "z", top + 0.0024, top + 0.014, bev=0.003)
    kit.slab(p, "banana_yellow", _blob(0.008, -0.012, 0.028, 0.022, seed=4.0, wobble=0.25), "z", top + 0.0023, top + 0.0042, bev=0.0008)
    return p


def waffle():
    """A plate with a round waffle: a thin base with a raised rim and a grid of ridges leaving square wells, berries on top.

    Paint sections: porcelain -> Plate; cloth_red -> Rim band; dough -> Wells; crust -> Ridges; berry_red -> Strawberries;
    navy -> Blueberries
    """
    p = kit.prop("RS_Breakfast_03")
    z = plate(p, (0, 0), 0.135)
    r = 0.09
    turn(p, [CRUST, CRUST], [(0, r - 0.004), (0.006, r), (0.009, r - 0.003)], n=24, z=z)
    turn(p, DOUGH, [(0.0088, r - 0.008), (0.0095, r - 0.008)], n=24, z=z)
    ring_wire(p, CRUST, (0, 0, z + 0.012), r - 0.007, 0.006, n=24)
    for i in range(-2, 3):
        at = i * 0.031
        half = ((r - 0.007) ** 2 - at ** 2) ** 0.5
        for lo, hi, ztop in (((at - 0.005, -half), (at + 0.005, half), 0.0165), ((-half, at - 0.005), (half, at + 0.005), 0.016)):
            kit.block(p, CRUST, (lo[0], lo[1], z + 0.009), (hi[0], hi[1], z + ztop), r=0.001, bev=0.002, axis="z")
    step = 0.031
    for x, y, colour, size in ((-step, 0, BERRY, 0.015), (0, step, BERRY, 0.014), (0, 0, BERRY, 0.013), (step, step, "navy", 0.009),
                               (step, -step, "navy", 0.009), (-step, -step, "navy", 0.009), (step, 0, "navy", 0.008)):
        ball(p, colour, (x, y, z + 0.0158 + size * 0.85), size, n=8, squash=0.9)
    return p


def _gravy(p, z):
    """One ribbon of gravy over the three slices: it follows each slice's top and dips into the gaps between them."""
    stations = []                                       # (x, drop below the slice's top, y wander)
    for i, x in enumerate((-0.033, 0.002, 0.037)):
        stations += [(x - 0.0155, 0.0, 0.002 * i), (x - 0.004, 0.0, -0.003 + 0.002 * i), (x + 0.0103, 0.0, 0.002 * i)]
        if i < 2:
            stations.append((x + 0.0145, 0.015, 0.001 + 0.002 * i))
    rings = []
    for x, drop, off in stations:
        shift = -0.002 * sum(1 for edge in (-0.0185, 0.0165) if x > edge) + off * 0.5
        top = [(-0.046 + shift, z + 0.0235 - drop), (-0.028 + shift, z + 0.0298 - drop), (-0.014 + shift, z + 0.0234 - drop)]
        under = [(u, v - 0.0045) for u, v in top]
        rings.append(kit.ring("x", x, under + top[::-1]))
    kit.skin(p, rings, "dark_brown")


def blue_plate():
    """A divided plate: sliced meatloaf with gravy in the front, mash with a gravy well and green peas behind the raised dividers.

    Paint sections: porcelain -> Plate; cloth_red -> Rim band; fabric_brown -> Meatloaf; rust_dark -> Loaf crust; dark_brown ->
    Gravy; cream -> Mash; plant_green -> Peas
    """
    p = kit.prop("RS_BluePlate_01")
    z = plate(p, (0, 0), 0.135)
    for a, wide in ((0.0, 0.0075), (pi, 0.0072), (pi / 2, 0.0069)):
        end = (0.092 * cos(a), 0.092 * sin(a))
        lib.sweep(p, CHINA, [(0, 0, z + 0.004), (end[0], end[1], z + 0.004)], wide, n=4)
        lib.sweep(p, CHINA, [(end[0], end[1], z + 0.004), (end[0] * 1.2, end[1] * 1.2, z + 0.007)], wide - 0.0001, n=4)
    for i, x in enumerate((-0.033, 0.002, 0.037)):
        outline = [(-0.05, z), (-0.052, z + 0.012), (-0.047, z + 0.022), (-0.028, z + 0.028), (-0.012, z + 0.021), (-0.012, z)]
        kit.skin(p, [kit.ring("x", x - 0.016 + d, [(u - 0.002 * i, v) for u, v in outline]) for d in (0, 0.026)],
                 ["fabric_brown", "rust_dark", "rust_dark"])
    _gravy(p, z)
    mash = (-0.047, 0.047)
    turn(p, CREAM, [(0, 0.036), (0.01, 0.035), (0.026, 0.026), (0.03, 0.017), (0.022, 0.009)], mash, n=12, z=z)
    turn(p, "dark_brown", [(0.0215, 0.0092), (0.0265, 0.0142)], mash, n=12, z=z)
    for k in range(17):
        a, r = k * 2.4, 0.0085 * k ** 0.5
        ball(p, GREEN, (0.047 + r * cos(a), 0.048 + r * sin(a), z + 0.0062), 0.0068, n=5)
    for k in range(7):
        a, r = k * 2.4 + 1.0, 0.0085 * k ** 0.5
        ball(p, GREEN, (0.047 + r * cos(a), 0.048 + r * sin(a), z + 0.0162), 0.0068, n=5)
    return p


def _burger(p, at, z):
    """Bun, patty, cheese drooping over it, tomato, ruffled lettuce and a seeded top bun, each on the one under."""
    x, y = at
    turn(p, CRUST, [(0, 0.04), (0.004, 0.047), (0.016, 0.047)], at, n=14, z=z)
    turn(p, "dark_brown", [(0.0158, 0.046), (0.019, 0.053), (0.028, 0.052), (0.031, 0.046)], at, n=11, z=z, flute=0.95)
    cheese = [(0.045 * cos(tau * k / 8) * (1.4 if k % 2 == 0 else 0.9), 0.045 * sin(tau * k / 8) * (1.4 if k % 2 == 0 else 0.9))
              for k in range(8)]
    rings = [[kit.Vector((x + u * s, y + v * s, z + h - (0.012 if k % 2 == 0 and s > 0.7 else 0))) for k, (u, v) in enumerate(cheese)]
             for h, s in ((0.0308, 0.5), (0.031, 1.0), (0.0335, 1.0), (0.034, 0.5))]
    kit.skin(p, rings, YELLOW)
    turn(p, RED, [(0.0338, 0.045), (0.0405, 0.046)], at, n=12, z=z)
    turn(p, "lettuce_heart", [(0.0403, 0.05), (0.043, 0.062), (0.0455, 0.058), (0.047, 0.042)], at, n=18, z=z, flute=0.84)
    turn(p, CRUST, [(0.0465, 0.048), (0.054, 0.05), (0.066, 0.042), (0.074, 0.028), (0.077, 0.012)], at, n=14, z=z)
    for dx, dy, dz in ((0, 0, 0.0772), (0.02, 0.008, 0.0745), (-0.018, 0.012, 0.0745), (0.004, -0.022, 0.0742), (-0.014, -0.014, 0.0752)):
        turn(p, CREAM, [(-0.0008, 0.0035), (0.0015, 0.0024)], (x + dx, y + dy), n=5, z=z + dz)


def _fries(p, at, z):
    """A red carton with fries standing in it."""
    x, y = at
    low = kit.rrect(x - 0.028, x + 0.028, y - 0.016, y + 0.016, 0.006, seg=1)
    high = kit.rrect(x - 0.038, x + 0.038, y - 0.024, y + 0.024, 0.008, seg=1)
    kit.skin(p, [kit.ring("z", z, low), kit.ring("z", z + 0.062, high), kit.ring("z", z + 0.062, kit.inset(high, 0.003)),
                 kit.ring("z", z + 0.006, kit.inset(low, 0.003))], ["cap_red", PAPER, "cap_red", "cap_red", "cap_red"])
    for k in range(14):
        col, row = k % 5, k // 5
        u, v = x - 0.022 + 0.011 * col, y - 0.011 + 0.011 * row
        top = (u + (col - 2) * 0.006, v + (row - 1) * 0.004, z + 0.092 + 0.008 * ((k * 7) % 4))
        lib.sweep(p, "banana_yellow", [(u, v, z + 0.006), top], 0.0046, n=4)


def serving_tray():
    """A round tray with a lipped rim carrying a plate with a burger, a footed shake and a carton of fries.

    Paint sections: tile_blue -> Tray; metal_galv -> Tray rim; porcelain -> Plate; label_blue -> Rim band; crust -> Buns; cream
    -> Seeds; dark_brown -> Patty; paint_yellow -> Cheese; label_red -> Tomato and straw stripes; lettuce_heart -> Lettuce;
    cap_red -> Carton; paper -> Carton label; banana_yellow -> Fries; pink -> Shake; paint_white -> Cream and straw; berry_red
    -> Cherry; plant_green -> Stem; siding_grey -> Spoon; clear_glass -> Glass
    """
    p = kit.prop("RS_ServingTray_01")
    turn(p, [STEEL, STEEL, STEEL, STEEL, STEEL], [(0, 0.182), (0.012, 0.2), (0.022, 0.2), (0.022, 0.192), (0.012, 0.184),
                                                  (0.008, 0.18)], n=28)
    turn(p, "tile_blue", [(0.0078, 0.181), (0.0095, 0.178)], n=28)
    z = 0.0095 - SINK
    well = plate(p, (-0.052, -0.04), 0.108, z=z, stripe="label_blue")
    _burger(p, (-0.052, -0.04), well)
    _fries(p, (0.098, -0.035), z)
    _shake_glass(p, (0.025, 0.11), z, "pink", spoon_colour="siding_grey")
    return p


MODELS = {
    "RS_Milkshake_01": milkshake_strawberry, "RS_Milkshake_02": milkshake_with_cup, "RS_SaltPepper_01": salt_pepper,
    "RS_SugarPourer_01": sugar_pourer, "RS_Creamer_01": creamer, "RS_StrawJar_01": straw_jar, "RS_SqueezeBottles_01": squeeze_bottles,
    "RS_CondimentCaddy_01": caddy_plain, "RS_CondimentCaddy_02": caddy_menus, "RS_DonutStand_01": donut_stand, "RS_TipJar_01": tip_jar,
    "RS_CoffeeCup_01": coffee_cup, "RS_DinerMenu_01": diner_menu, "RS_GuestCheck_01": guest_check, "RS_ServingTray_01": serving_tray,
    "RS_Breakfast_01": breakfast_eggs, "RS_Breakfast_02": pancake_stack, "RS_Breakfast_03": waffle, "RS_BluePlate_01": blue_plate,
}

if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
