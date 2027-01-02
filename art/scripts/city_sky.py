"""What moves in the sky outside a high window, and what stands on the roofs: clouds, birds on the wing, rooftop pieces, a tower crane, a street tree and two palms.

Run:  blender --python art/scripts/city_sky.py
Sizes and parts are in docs/assets/briefs/city-view.md. A cloud is a flat-bottomed heap of faceted puffs, whiter above than below. A flying bird
has its wings as two hinged parts (Wing_L, Wing_R), so an engine can beat them; the standing pigeon is a rigged bird (biped_bird.py).
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
UP = Vector((0.0, 0.0, 1.0))
WHITE, SHADE, STEEL, DARK = "enamel_white", "siding_grey", "metal_galv", "metal_dark"


# ===== Clouds =====================================================================================================

def puff(p, centre, size, rng, n=7, rows=4):
    """A faceted dome standing on z = 0, its outline a little uneven; the lowest row of faces takes the shade."""
    (cx, cy), (rx, ry, rz) = centre, size
    turn = rng.uniform(0, pi)
    rings = []
    for i in range(rows):
        lift = pi / 2 * i / rows
        rings.append([(cx + rx * cos(lift) * cos(a) * f, cy + ry * cos(lift) * sin(a) * f, rz * sin(lift) * rng.uniform(0.94, 1.06) if i else 0.0)
                      for a, f in ((turn + 2 * pi * (k + 0.5 * (i % 2)) / n, rng.uniform(0.93, 1.07)) for k in range(n))])
    inlay.shell(p, rings, lambda band, k: SHADE if band == 0 else WHITE, (SHADE, None))
    top = Vector((cx, cy, rz * 1.02))
    last = rings[-1]
    for k in range(n):
        inlay.face(p, WHITE, [last[k], last[(k + 1) % n], top])


def cloud(name, seed, puffs):
    p = Prop(name)
    rng = Random(seed)
    for centre, size in puffs:
        puff(p, centre, size, rng)
    return p


@piece("Cloud_01")
def small_cloud():
    return cloud("NT_Cloud_01", 11, (((0.0, 0.0), (9.0, 7.0, 7.0)), ((-9.0, 1.5), (7.0, 6.0, 4.4)), ((8.5, -1.0), (6.5, 5.5, 4.0)), ((3.5, -4.0), (6.0, 4.5, 4.6))))


@piece("Cloud_02")
def long_cloud():
    return cloud("NT_Cloud_02", 23, (((-20.0, 0.0), (9.0, 7.0, 4.0)), ((-10.0, 1.0), (10.0, 8.0, 7.2)), ((2.0, -1.0), (11.0, 9.0, 9.0)), ((13.5, 0.5), (9.5, 8.0, 6.4)),
                                       ((23.0, 0.0), (7.5, 6.0, 3.6)), ((-3.0, -6.0), (8.0, 5.0, 4.8)), ((9.0, -5.5), (7.0, 5.0, 4.0))))


@piece("Cloud_03")
def tall_cloud():
    return cloud("NT_Cloud_03", 37, (((0.0, 0.0), (12.0, 10.0, 17.0)), ((-10.5, 0.5), (9.0, 8.0, 11.0)), ((10.0, 1.0), (9.5, 8.0, 12.5)), ((3.0, -6.5), (8.5, 6.5, 9.5)),
                                       ((-5.0, -6.0), (8.0, 6.0, 7.5)), ((18.0, 0.0), (6.5, 5.5, 5.0)), ((-18.5, 0.0), (6.0, 5.0, 4.4))))


# ===== Birds on the wing ==========================================================================================

def oval_ring(y, half, tall, z, n=6):
    return [(half * cos(2 * pi * k / n), y, z + tall * sin(2 * pi * k / n)) for k in range(n)][::-1]


UNDER = (0, 1, 5)                     # the belly and the two lower sides of an oval_ring body


def bird_body(p, stations, paint, caps):
    """The body from beak to rump through (y, half-width, half-height, z) stations."""
    inlay.shell(p, [oval_ring(*s) for s in stations], paint, caps)


def wing_sheet(p, side, stations, colours, thick, bars=()):
    """One wing as a thin closed solid through (out, leading edge y, trailing edge y, z) stations, with a colour for each stretch of the top, and
    of the underside. `bars` = shares of the way from front to back where dark bars start and end on the top of the inner stretches."""
    above, below = colours
    shares = (0.0, 0.4, *bars)
    rings = []
    for k, (out, lead, trail, z) in enumerate(stations):
        t = thick * (1 - 0.8 * k / (len(stations) - 1))
        across = trail - lead
        top = [(side * out, lead + across * q, z + t * (q / 0.4 if q <= 0.4 else (1 - q) / 0.6)) for q in shares]
        rings.append([*top, (side * out, trail, z), (side * out, lead + across * 0.4, z - t)])
    tops = len(shares)                                                      # the faces 0 to tops - 1 lie on top, the last two below
    flip = -1 if side > 0 else 1
    count = tops + 2

    def paint(band, k):
        k = k if flip > 0 else (count - 2 - k) % count
        if k >= tops:
            return below[band]
        return "office_dark" if bars and band < len(above) - 1 and k >= 2 and k % 2 == 0 and k < tops - 1 else above[band]
    inlay.shell(p, [row[::flip] for row in rings], paint, (above[0], above[-1]))


def tail(p, colours, root, tip, half, z, thick):
    """A flat fan: narrow at the root, `half` wide at the tip, the last part in the second colour."""
    main, end = colours
    mid = root + (tip - root) * 0.72
    grow = half[0] + (half[1] - half[0]) * 0.72
    rings = [[(w, y, z), (0.0, y, z + thick), (-w, y, z), (0.0, y, z - thick)] for w, y in ((half[0], root), (grow, mid), (half[1], tip))]
    inlay.shell(p, [row[::-1] for row in rings], lambda band, k: end if band else main, (main, end))


def wings(p, shoulder, stations, colours, thick=0.012, beat=40.0, bars=()):
    """Both wings, each a part that turns about the line along the body through its shoulder."""
    for side, role in ((1, "Wing_L"), (-1, "Wing_R")):
        with p.part(role, pivot=(side * shoulder[0], shoulder[1], shoulder[2]), kind="hinge", axis="y", limit=-side * beat):
            wing_sheet(p, side, stations, colours, thick, bars)


def eyes(p, y, half, z, size=0.008):
    for side in (-1, 1):
        p.box("black", (side * half, y, z), (size, size * 1.4, size * 1.4))


@piece("GullFlying_01")
def gull():
    """A herring gull gliding: 1.35 m across, white with grey upper wings and black tips."""
    p = Prop("GN_GullFlying_01")
    white, grey = "paint_white", "hair_grey"
    bird_body(p, ((-0.335, 0.004, 0.005, 0.088), (-0.285, 0.014, 0.014, 0.094), (-0.25, 0.034, 0.034, 0.100), (-0.19, 0.036, 0.038, 0.100), (-0.11, 0.058, 0.060, 0.092),
                  (0.00, 0.066, 0.066, 0.088), (0.12, 0.046, 0.046, 0.094), (0.20, 0.022, 0.020, 0.100)),
              lambda band, k: "paint_yellow" if band == 0 else white, ("paint_yellow", white))
    eyes(p, -0.235, 0.031, 0.110)
    tail(p, (white, white), 0.17, 0.30, (0.022, 0.070), 0.100, 0.006)
    wings(p, (0.045, -0.02, 0.115), ((0.035, -0.115, 0.075, 0.112), (0.30, -0.165, 0.035, 0.150), (0.52, -0.085, 0.055, 0.140), (0.675, 0.045, 0.085, 0.118)),
          ((grey, grey, "black"), (white, white, "black")))
    return p


@piece("PigeonFlying_01")
def pigeon_flying():
    """A street pigeon on the wing: 0.66 m across, blue-grey with two dark bars on each wing and a dark tail end."""
    p = Prop("GN_PigeonFlying_01")
    grey, pale, dark = "fabric_blue", "fabric_grey", "office_dark"
    bands = {0: "horn_cream", 1: grey, 2: "fabric_blue", 3: "roof_green"}
    bird_body(p, ((-0.165, 0.003, 0.004, 0.052), (-0.145, 0.009, 0.009, 0.056), (-0.125, 0.020, 0.021, 0.060), (-0.095, 0.022, 0.024, 0.058), (-0.055, 0.042, 0.044, 0.050),
                  (0.00, 0.048, 0.048, 0.049), (0.07, 0.032, 0.032, 0.054), (0.12, 0.016, 0.014, 0.058)),
              lambda band, k: bands.get(band, pale), ("horn_cream", pale))
    eyes(p, -0.117, 0.019, 0.066, 0.006)
    tail(p, (pale, dark), 0.10, 0.20, (0.016, 0.052), 0.058, 0.005)
    wings(p, (0.030, -0.01, 0.070), ((0.022, -0.070, 0.060, 0.068), (0.13, -0.100, 0.050, 0.088), (0.22, -0.065, 0.045, 0.086), (0.33, 0.020, 0.050, 0.074)),
          ((pale, pale, dark), ("paint_white", "paint_white", pale)), thick=0.008, bars=(0.58, 0.68, 0.80, 0.90))
    return p


@piece("HawkFlying_01")
def hawk():
    """A red-tailed hawk soaring: 1.25 m across on broad wings with fingered tips, pale below, a rusty fanned tail."""
    p = Prop("GN_HawkFlying_01")
    brown, pale, tip = "dark_brown", "cream", "black"
    bird_body(p, ((-0.235, 0.004, 0.006, 0.080), (-0.215, 0.015, 0.018, 0.090), (-0.18, 0.034, 0.036, 0.097), (-0.13, 0.042, 0.044, 0.094), (-0.05, 0.068, 0.066, 0.086),
                  (0.05, 0.062, 0.058, 0.088), (0.15, 0.030, 0.026, 0.096)),
              lambda band, k: ("paint_yellow", pale if k in UNDER else brown)[min(band, 1)], ("paint_yellow", brown))
    eyes(p, -0.185, 0.032, 0.108)
    tail(p, ("rust", "rust"), 0.12, 0.33, (0.028, 0.125), 0.096, 0.007)
    wings(p, (0.045, 0.00, 0.112), ((0.035, -0.115, 0.125, 0.110), (0.25, -0.150, 0.115, 0.142), (0.44, -0.115, 0.095, 0.160)), ((brown, brown), (pale, pale)), beat=30.0)
    for side, role in ((1, "Wing_L"), (-1, "Wing_R")):
        with p.part(role):
            for k in range(5):                                                # the open fingers at the wing's end, their roots inside it
                root = Vector((side * 0.42, -0.095 + 0.042 * k, 0.1575))
                a = radians(-22 + 17 * k)
                end = root + Vector((side * cos(a), sin(a), 0.16)) * (0.20 - 0.012 * abs(k - 1))
                across = Vector((-side * sin(a), cos(a), 0.0))
                lib.skin(p, tip, [[here + across * wide, here + UP * 0.003, here - across * wide, here - UP * 0.003]
                                  for here, wide in ((root, 0.017), (root.lerp(end, 0.65), 0.016), (end, 0.003))])
    return p


# ===== On the roofs ===============================================================================================

@piece("WaterTower_01")
def water_tower():
    """A wooden roof tank on a steel stand: 3.6 m across, 8.2 m to the top of its cap."""
    p = Prop("GB_RoofWaterTower_01")
    wood, roof = "wood_grey", "shingle"
    feet = [(sx * 1.35, sy * 1.35) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for x, y in feet:
        p.box(DARK, (x, y, 1.4), (0.18, 0.18, 2.8))
        p.box("concrete", (x, y, 0.1), (0.5, 0.5, 0.2))
    for (x0, y0), (x1, y1) in zip(feet, feet[1:] + feet[:1]):
        lib.rod(p, DARK, (x0, y0, 0.5), (x1, y1, 2.5), 0.045, n=4)
        lib.rod(p, DARK, (x1, y1, 0.5), (x0, y0, 2.5), 0.045, n=4)
        p.box(DARK, ((x0 + x1) / 2, (y0 + y1) / 2, 2.72), (abs(x1 - x0) + 0.14, abs(y1 - y0) + 0.14, 0.16))
    p.box("wood_dark", (0, 0, 2.88), (3.3, 3.3, 0.18))
    lib.lathe(p, wood, [(2.95, 1.72), (6.7, 1.62)], n=14)
    for z in (3.2, 3.9, 4.7, 5.6, 6.4):                                       # iron hoops round the staves
        lib.lathe(p, DARK, [(z - 0.04, 1.745 - 0.0267 * (z - 2.95)), (z + 0.04, 1.745 - 0.0267 * (z - 2.95))], n=14)
    lib.lathe(p, roof, [(6.62, 1.95), (6.74, 1.95), (8.1, 0.12), (8.2, 0.05)], n=14)
    lib.rod(p, DARK, (0, 0, 0.0), (0, 0, 2.9), 0.16, n=6)
    for x in (-0.22, 0.22):
        lib.rod(p, STEEL, (x, -1.95, 0.0), (x, -1.81, 6.5), 0.03, n=4)
        for z, back in ((2.88, -1.6), (4.3, -1.6), (6.2, -1.5)):              # brackets to the deck and the tank
            lib.rod(p, STEEL, (x, -1.95 + 0.14 * z / 6.5, z), (x, back, z), 0.025, n=4)
    for k in range(12):
        z = 0.4 + 0.5 * k
        p.box(STEEL, (0, -1.95 + 0.14 * z / 6.5, z), (0.44, 0.04, 0.04))
    return p


@piece("RoofUnit_01")
def roof_unit():
    """A packaged air-conditioning unit on a curb: 2.2 x 4.2 m, two fans on top, louvres down the sides, a duct into the roof."""
    p = Prop("GB_RoofUnit_01")
    case, vent = "office_grey", "office_dark"
    p.box("concrete", (0, 0, 0.1), (2.3, 4.3, 0.2))
    p.box(case, (0, 0, 1.05), (2.1, 4.0, 1.72))
    for side in (-1, 1):
        for y in (-1.3, 0.0, 1.3):
            p.box(vent, (side * 1.045, y, 1.05), (0.05, 1.1, 1.1))
            for z in (0.65, 0.92, 1.19, 1.46):
                p.box(case, (side * 1.075, y, z), (0.05, 1.14, 0.06))
    for y in (-1.0, 1.0):
        lib.frame(p, vent, lib.circle(12, 0.82, 0, y), lib.circle(12, 0.72, 0, y), 1.88, 2.14)
        p.cyl("black", (0, y, 1.92), 0.74, 0.06, n=12)
        for k in range(2):                                                    # four blades, and the guard's crossed bars over them
            p.box(STEEL, (0, y, 1.99 + 0.035 * k), (1.40, 0.16, 0.03), rot=(0, 0, 90 * k + 20))
            a = radians(90 * k + 50)
            lib.rod(p, vent, (-0.76 * cos(a), y - 0.76 * sin(a), 2.11), (0.76 * cos(a), y + 0.76 * sin(a), 2.11), 0.012, n=4)
    p.box(STEEL, (0, 2.45, 1.2), (1.3, 1.0, 0.9))
    p.box(STEEL, (0, 2.62, 0.42), (1.3, 0.66, 0.84))
    return p


@piece("RoofMast_01")
def roof_mast():
    """A steel mast with dishes and a red lamp on top, 12 m: what stands on a tower's roof."""
    p = Prop("GB_RoofMast_01")
    p.box("concrete", (0, 0, 0.15), (1.8, 1.8, 0.3))
    lib.lathe(p, STEEL, [(0.28, 0.26), (4.0, 0.20), (4.0, 0.14), (8.0, 0.10), (8.0, 0.06), (11.7, 0.04)], n=8)
    for k in range(3):
        a = 2 * pi * k / 3 + 0.5
        lib.rod(p, DARK, (0.8 * cos(a), 0.8 * sin(a), 0.25), (0.1 * cos(a), 0.1 * sin(a), 3.6), 0.035, n=4)
    for z, a, r in ((3.0, -pi / 2, 0.55), (4.6, 0.4, 0.42), (5.6, 2.6, 0.36)):  # dish and its arm
        way = Vector((cos(a), sin(a), 0.0))
        across = Vector((-sin(a), cos(a), 0.0))
        mid = Vector((0, 0, z)) + way * 0.42
        rings = [[mid + way * d + (across * cos(2 * pi * k / 10) + Vector((0, 0, 1)) * sin(2 * pi * k / 10)) * q for k in range(10)]
                 for d, q in ((-0.10, 0.10), (0.06, r), (0.09, r), (0.0, r * 0.3))]
        lib.skin(p, WHITE, rings)
        lib.rod(p, DARK, (0, 0, z), mid - way * 0.06, 0.05, n=5)
    for z in (6.6, 7.3):
        p.box(DARK, (0, 0, z), (1.5, 0.06, 0.06))
        for x in (-0.7, 0.7):
            p.box(WHITE, (x, 0, z), (0.14, 0.12, 0.62))
    p.cyl("glow_red", (0, 0, 11.82), 0.11, 0.28, n=6)
    return p


def lattice_side(p, colour, a, b, c, d, bays, radius):
    """Diagonals that zigzag between two chords, a to b and c to d."""
    a, b, c, d = (Vector(v) for v in (a, b, c, d))
    for k in range(bays):
        t0, t1 = k / bays, (k + 1) / bays
        ends = (a.lerp(b, t0), c.lerp(d, t1)) if k % 2 == 0 else (c.lerp(d, t0), a.lerp(b, t1))
        lib.rod(p, colour, *ends, radius, n=3)


@piece("TowerCrane_01")
def tower_crane():
    """A hammerhead tower crane, 50 m to its apex: a 42 m mast, a 42 m jib and a 14 m counter-jib. The Jib turns with the cab and the load hanging from it."""
    p = Prop("GB_TowerCrane_01")
    paint, w, top = "paint_yellow", 0.9, 42.0
    p.box("concrete", (0, 0, 0.4), (5.0, 5.0, 0.8))
    legs = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for x, y in legs:
        p.box(paint, (x, y, (top + 0.7) / 2), (0.18, 0.18, top - 0.7))
    for (x0, y0), (x1, y1) in zip(legs, legs[1:] + legs[:1]):
        lattice_side(p, paint, (x0, y0, 0.8), (x0, y0, top - 0.1), (x1, y1, 0.8), (x1, y1, top - 0.1), 18, 0.06)
    p.cyl(DARK, (0, 0, top + 0.15), 1.35, 0.7, n=10)
    with p.part("Jib", pivot=(0, 0, top + 0.5), kind="spin", axis="z", limit=360):
        jib(p, paint, top + 0.5)
    return p


def jib(p, paint, z):
    """Everything above the slewing ring at height z: cab, apex, jib towards -Y with its trolley and load, counter-jib with its weights."""
    p.cyl(DARK, (0, 0, z + 0.25), 1.2, 0.5, n=10)
    p.box(WHITE, (1.75, -0.9, z + 1.0), (1.3, 1.9, 2.0))
    p.box("screen", (1.75, -1.2, z + 1.15), (1.34, 1.4, 1.1))
    low = z + 1.0
    for x in (-0.7, 0.7):
        lib.rod(p, paint, (x, 13.6, low), (x, -42.0, low), 0.11, n=4)
        lib.rod(p, paint, (x, 0.5 if x > 0 else -0.5, low - 0.6), (0, 0, z + 7.0), 0.11, n=4)
        lib.rod(p, paint, (x, -0.5 if x > 0 else 0.5, low - 0.6), (0, 0, z + 7.0), 0.11, n=4)
    lib.rod(p, paint, (0, -1.0, low + 1.3), (0, -41.4, low + 1.3), 0.09, n=4)
    for x in (-0.7, 0.7):
        lattice_side(p, paint, (x, -1.0, low), (x, -41.8, low), (0, -1.0, low + 1.3), (0, -41.4, low + 1.3), 22, 0.05)
    lattice_side(p, paint, (-0.7, 13.4, low), (-0.7, -41.8, low), (0.7, 13.4, low), (0.7, -41.8, low), 26, 0.05)
    for y in (-16.0, -33.0, 12.6):
        lib.rod(p, DARK, (0, 0, z + 6.9), (0, y, low + (1.3 if y < 0 else 0.1)), 0.05, n=3)
    p.box("concrete", (0, 11.6, low - 0.7), (1.9, 2.6, 2.3))
    p.box(DARK, (0, -24.0, low - 0.2), (1.7, 1.5, 0.35))                      # trolley, its two ropes, hook block
    for x in (-0.3, 0.3):
        lib.rod(p, DARK, (x, -24.0, low - 0.3), (x * 0.5, -24.0, low - 13.0), 0.03, n=3)
    p.box("cloth_red", (0, -24.0, low - 13.3), (0.6, 0.4, 0.8))


# ===== A street tree ==============================================================================================

@piece("StreetTreeFar_01")
def street_tree():
    """A plane tree for avenues and parks far off: a clear trunk that forks under one broad crown of five lumps, 9 m tall."""
    p = Prop("NT_StreetTreeFar_01")
    lib.sweep(p, "bark", [(0, 0, 0), (0, 0, 2.6), (0.15, 0, 5.4)], [0.27, 0.19, 0.10], n=4)
    for x, y in ((-1.3, 0.4), (1.3, -0.5)):
        lib.sweep(p, "bark", [(0, 0, 2.4), (x, y, 4.8)], [0.13, 0.06], n=3)
    for k, (x, y, z, wide, tall, colour) in enumerate(CROWN):
        rings = [[(x + wide * f * cos(a), y + wide * f * sin(a), z + tall * h) for a in (2 * pi * (j + 0.5 * i) / 6 + k for j in range(6))]
                 for i, (f, h) in enumerate(((0.55, -1.0), (1.0, -0.2), (0.78, 0.55), (0.25, 1.0)))]
        lib.skin(p, colour, rings)
    return p


# (x, y, z of the middle, half-width, half-height, colour) of the lumps of its crown
CROWN = ((-1.5, 0.6, 5.3, 1.9, 1.5, "leaf_dark"), (1.5, 0.7, 5.5, 1.8, 1.6, "leaf_dark"), (0.1, -1.4, 5.2, 1.9, 1.5, "plant_green"), (0.1, 0.2, 7.2, 2.0, 1.75, "grass"),
         (0.3, 1.5, 6.0, 1.5, 1.3, "plant_green"))


# ===== Palms ======================================================================================================

PALM_TRUNK, PALM_LEAVES = "wood_grey", ("grass", "plant_green", "leaf_dark")


def frond(p, colour, start, turn, line, wide):
    """A leaf as a closed sliver of six faces: from `start` out along `turn`, through line[0] to line[1], each (how far out, how much up)."""
    out, across = Vector((cos(turn), sin(turn), 0.0)), Vector((-sin(turn), cos(turn), 0.0))
    mid, tip = (start + out * far + UP * up for far, up in line)
    ring = [mid - across * wide, mid + UP * wide * 0.45, mid + across * wide]
    for end in (start, tip):
        middle = (end + mid + UP * wide * 0.15) / 2                          # inside the half of the leaf on this side of the ring
        for a, b in zip(ring, ring[1:] + ring[:1]):
            p.poly(colour, [end, a, b], away_from=middle)


@piece("PalmFar_01")
def fan_palm():
    """A tall Mexican fan palm far off: a thin trunk, a skirt of dead leaves, and a small round head of stiff fans, 12 m tall."""
    p = Prop("NT_PalmFar_01")
    lib.sweep(p, PALM_TRUNK, [(0, 0, 0), (0, 0, 5.7), (0, 0, 10.9)], [0.3, 0.17, 0.14], n=5)
    lib.lathe(p, "tan_uniform", [(9.4, 0.3), (10.8, 0.52)], n=6)
    top = Vector((0.0, 0.0, 10.75))
    for k, (rise, n) in enumerate(((1.1, 5), (0.35, 6), (-0.45, 5))):        # three rounds of fans: up, out, and hanging
        for i in range(n):
            reach = (0.75, 1.15, 1.0)[k]
            frond(p, PALM_LEAVES[k], top, 2 * pi * (i + k * 0.5) / n + k * 0.3, ((reach, rise * 0.75 + 0.25), (reach * 1.6, rise * 1.1)), 0.42)
    return p


@piece("PalmFar_02")
def date_palm():
    """A date palm far off: a stout trunk and a wide crown of long arching leaves, 7 m tall."""
    p = Prop("NT_PalmFar_02")
    lib.sweep(p, PALM_TRUNK, [(0, 0, 0), (0, 0, 2.4), (0, 0, 4.9)], [0.34, 0.26, 0.25], n=5)
    lib.lathe(p, "tan_uniform", [(4.3, 0.34), (4.95, 0.46)], n=5)
    top = Vector((0.0, 0.0, 4.85))
    for k, (rise, drop, reach, n) in enumerate(((1.95, 2.15, 0.9, 5), (1.15, 0.75, 1.45, 7), (0.25, -0.95, 1.4, 6))):
        for i in range(n):
            frond(p, PALM_LEAVES[k], top, 2 * pi * (i + k * 0.5) / n + k * 0.2, ((reach, rise), (reach * 2.0, drop)), 0.3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
