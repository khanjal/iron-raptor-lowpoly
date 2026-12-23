"""The real craft of the space set: two telescopes, two probes, the station, a rover and a plain satellite."""

import importlib
from math import cos, radians, sin, sqrt

from mathutils import Vector

import props_lib
import space_kit as kit
importlib.reload(kit)

PANEL_L, PANEL_R = "Panel_L", "Panel_R"
CELL_BROWN, CELL_LINE = "leather_brown", "alien_gold"


def wings(p, root, reach, half, colour=kit.BLUE, line=kit.SILVER, cells=6):
    """A pair of solar wings along X on arms, each a part of its own: root is where the arms leave the body."""
    for side, role in ((1, PANEL_L), (-1, PANEL_R)):
        start = Vector((side * root[0], root[1], root[2]))
        with kit.part(p, role, tuple(start), axis="x"):
            kit.tube(p, kit.DARK, [tuple(start), tuple(start + Vector((side * 1.3, 0, 0)))], [0.09, 0.09], n=6, ends=False)
            middle = start + Vector((side * (1.25 + reach), 0, 0))
            kit.plate(p, tuple(middle), (reach, 0, 0), (0, half, 0), 0.07, (colour, line), cells)


def hubble_door(p, mouth):
    """The aperture door, built open: swinging 105 degrees shuts it on the tube's mouth, in front of everything round the mouth."""
    hinge = Vector((0, mouth - 0.3, 1.58))
    way = Vector((0, -cos(radians(15)), sin(radians(15))))
    across = Vector((1, 0, 0))
    face = way.cross(across)
    with kit.part(p, "Door", tuple(hinge), axis="x", limit=105.0):
        p.loft_rings(kit.SILVER, [kit.ring(hinge + way * 1.55 + face * t, across, way, 1.55, 1.55, 14) for t in (-0.07, 0.07)])
    kit.tube(p, kit.DARK, [(0, mouth, 1.5), tuple(hinge + way * 0.08)], [0.09, 0.09], n=6, ends=False)


def hubble_dish(p, k, up):
    """A dish on its boom, on a stub that holds it off the hull so that it can fold forward along the tube."""
    foot, pivot = (0, 0.6, up * 1.5), (0, 0.6, up * 1.85)
    kit.tube(p, kit.DARK, [foot, pivot], [0.1, 0.1], n=6, ends=False)
    with kit.part(p, f"Dish_{k}", pivot, axis="x", limit=90.0 * up):
        kit.tube(p, kit.DARK, [pivot, (0, 0.6, up * 3.4)], [0.08, 0.08], n=6, ends=False)
        kit.dish(p, kit.WHITE, (0, 0.45, up * 3.55), 0.65, 0.2, (0, -1, 0))


def hubble(name):
    p = props_lib.Prop(name)
    p.loft_rings(kit.SILVER, [kit.ring(Vector((0, y, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), r, r, 14)
                              for y, r in ((-6.6, 1.55), (1.7, 1.55), (1.9, 2.1), (6.0, 2.1), (6.6, 1.6))])
    for y, r, colour in ((-6.62, 1.62, kit.PALE), (-2.8, 1.6, kit.PALE), (1.9, 2.16, kit.DARK), (4.1, 2.14, kit.PALE)):
        p.cyl(colour, (0, y, 0), r, 0.22, n=14, axis="y")
    p.cyl(kit.BLACK, (0, -6.76, 0), 1.3, 0.08, n=14, axis="y")
    hubble_door(p, -6.6)
    wings(p, (1.5, -0.6, 0), 3.8, 1.22, cells=8)
    for k, up in ((1, 1), (2, -1)):
        hubble_dish(p, k, up)
    return p.finish()


def hexagon(p, colour, x, z, flat, front, back):
    """A hexagonal plate facing -Y, a flat side up, `flat` across the flats, between the depths front and back."""
    r = flat / sqrt(3)
    around = [(x + r * cos(radians(60 * k)), z + r * sin(radians(60 * k))) for k in range(6)]
    p.loft_rings(colour, [[Vector((a, y, b)) for a, b in around] for y in (front, back)])


KITE = ((0, -10.6), (2.0, -6.4), (4.0, -3.6), (7.1, -1.2), (7.1, 1.2), (4.0, 3.6), (2.0, 6.4), (0, 10.6),
        (-2.0, 6.4), (-4.0, 3.6), (-7.1, 1.2), (-7.1, -1.2), (-4.0, -3.6), (-2.0, -6.4))


def mirror(p, z0):
    """Eighteen gold hexagons on black backs about the height z0."""
    across = 1.34
    for q in range(-2, 3):
        for r in range(-2, 3):
            if (q, r) != (0, 0) and abs(q + r) <= 2:
                x, z = across * q * sqrt(3) / 2, z0 + across * (r + q / 2)
                hexagon(p, kit.GOLD, x, z, 1.32, 0.0, 0.12)
                hexagon(p, kit.BLACK, x, z, 1.34, 0.12, 0.34)


def webb(name):
    p = props_lib.Prop(name)
    with kit.part(p, "Sunshield", (0, 0, 0), axis="x", limit=10.0):
        for k in range(5):
            z, s = -0.5 * k, 1 - 0.035 * (4 - k)
            colour = kit.PALE if k == 0 else (kit.SILVER, "beard_grey")[k % 2]
            top = [Vector((x * s, y * s, z)) for x, y in KITE]
            p.loft_rings(colour, [top, [q - Vector((0, 0, 0.05)) for q in top]])
        kit.tube(p, kit.DARK, [(0, -0.3, -2.4), (0, -0.3, 0.1)], [0.3, 0.3], n=6, ends=False)
    p.box(kit.GOLD, (0, 0.2, -2.9), (2.8, 2.8, 1.3))
    p.box(kit.DARK, (0, 1.0, 1.0), (1.0, 1.0, 2.2))
    z0 = 4.6
    mirror(p, z0)
    p.box(kit.BLACK, (0, 0.65, z0 - 1.6), (1.6, 0.7, 2.6))
    apex = (0, -6.4, z0)
    with kit.part(p, "SecondMirror", apex, axis="x", limit=30.0):
        kit.disc(p, kit.BLACK, (0, -6.45, z0), 0.55, 0.14, axis="y", n=12)
        kit.disc(p, kit.GOLD, (0, -6.34, z0), 0.4, 0.08, axis="y", n=12)
    for foot in ((-2.35, 0.1, z0 - 2.05), (2.35, 0.1, z0 - 2.05), (0, 0.1, z0 + 3.3)):
        kit.tube(p, kit.DARK, [foot, apex], [0.09, 0.09], n=5, ends=False)
    return p.finish()


def voyager(name):
    p = props_lib.Prop(name)
    kit.tube(p, kit.DARK, [(0, -0.35, 0), (0, -0.55, 0)], [0.12, 0.12], n=6, ends=False)       # holds the dish clear of the bus
    with kit.part(p, "Dish", (0, -0.45, 0), axis="x", limit=15.0):
        kit.dish(p, kit.WHITE, (0, -1.3, 0), 1.83, 0.5, (0, -1, 0), n=20)
        kit.tube(p, kit.DARK, [(0, -0.75, 0), (0, -2.35, 0)], [0.07, 0.07], n=5, ends=False)
        kit.disc(p, kit.PALE, (0, -2.35, 0), 0.25, 0.1, axis="y")
    p.cyl(kit.DARK, (0, -0.1, 0), 0.75, 0.6, n=10, axis="y")
    with kit.part(p, "RecordDisc", (0, -0.1, 0.76), axis="z", limit=360.0):
        kit.disc(p, kit.GOLD, (0, -0.1, 0.75), 0.15, 0.1, n=16)
        kit.disc(p, CELL_BROWN, (0, -0.1, 0.81), 0.05, 0.02, n=12)
    with kit.part(p, "Boom", (0.7, -0.1, 0), axis="z", limit=10.0):
        for dy, dz in ((0.0, 0.17), (0.15, -0.09), (-0.15, -0.09)):
            props_lib.rod(p, kit.SILVER, (0.65, -0.1 + dy, dz), (13.4, -0.1 + dy, dz), 0.07)
        for k in range(11):
            p.box(kit.SILVER, (1.3 + k * 1.15, -0.1, 0), (0.07, 0.36, 0.36))
        for x, size in ((7.0, 0.5), (13.6, 0.75)):
            p.cyl(kit.PALE, (x, -0.1, 0), size / 2, size, n=8, axis="x")
    kit.tube(p, kit.DARK, [(-0.65, -0.1, 0.1), (-3.6, -0.1, 0.9)], [0.09, 0.09], n=5, ends=False)
    p.box(kit.SILVER, (-3.7, -0.1, 0.95), (0.9, 0.7, 0.7))
    p.box(kit.GOLD, (-2.6, -0.1, 0.64), (0.55, 0.55, 0.5))
    foot, way = Vector((-0.5, -0.1, -0.45)), Vector((-1.8, 0, -1.3))
    kit.tube(p, kit.DARK, [tuple(foot), tuple(foot + way * 1.2)], [0.08, 0.08], n=5, ends=False)
    for k in range(3):
        a = foot + way * (0.55 + k * 0.28)
        kit.tube(p, kit.BLACK, [tuple(a), tuple(a + way * 0.19)], [0.24, 0.24], n=8, ends=False)
    for end in ((5.5, 0.12, -6.3), (-4.2, 0.12, -6.3)):
        kit.tube(p, kit.SILVER, [(0, 0.12, -0.6), end], [0.035, 0.035], n=4, ends=False)
    return p.finish()


def sputnik(name):
    p = props_lib.Prop(name)
    kit.globe(p, (0, 0, 0), (0.29, 0.29, 0.29), lambda d: kit.SILVER, n=18, rings=12)
    p.cyl(kit.PALE, (0, 0, 0), 0.297, 0.03, n=18, axis="y")
    for k, (sx, sz, length) in enumerate(((1, 1, 2.9), (-1, 1, 2.4), (1, -1, 2.4), (-1, -1, 2.9)), 1):
        root = Vector((sx * 0.69, -0.24, sz * 0.69)).normalized() * 0.29       # far enough back that the sweep leaves the ball
        way = Vector((sx * 0.42, 1.0, sz * 0.42)).normalized()
        with kit.part(p, f"Aerial_{k}", tuple(root), axis="x", limit=15.0 * sz):        # outward
            kit.tube(p, kit.PALE, [tuple(root), tuple(root + way * 0.3)], [0.035, 0.022], n=6, ends=False)
            kit.tube(p, kit.PALE, [tuple(root + way * 0.3), tuple(root + way * length)], [0.015, 0.011], n=5, ends=False)
    return p.finish()


def module(p, colour, centre, radius, length, axis="y"):
    """A pressurized module with a dark collar at each end."""
    p.cyl(colour, centre, radius, length, n=8, axis=axis)
    at = "xyz".index(axis)
    for way in (-1, 1):
        end = list(centre)
        end[at] += way * length / 2
        p.cyl(kit.DARK, tuple(end), radius * 0.66, 0.7, n=8, axis=axis)


def station_wings(p):
    """The eight solar wings on their joints and the two radiator fans."""
    for k, x in enumerate((-48.0, -33.0, 33.0, 48.0), 1):
        p.box(kit.DARK, (x, 0, 0), (1.8, 5.0, 1.8))
        for way, end in ((-1, "A"), (1, "B")):
            with kit.part(p, f"Array_{k}{end}", (x, way * 2.5, 0), axis="y", limit=90.0):
                p.box(kit.SILVER, (x, way * 20.0, 0), (0.7, 36.0, 0.5))
                p.box(kit.SILVER, (x, way * 4.6, 0), (6.6, 0.5, 0.35))
                for side in (-1, 1):
                    kit.plate(p, (x + side * 3.5, way * 21.5, 0), (0, 16.8, 0), (2.7, 0, 0), 0.14, (CELL_BROWN, CELL_LINE), 6)
    for k, side in ((1, -1), (2, 1)):
        with kit.part(p, f"Radiator_{k}", (side * 14.0, 1.0, 0), axis="x", limit=90.0):
            p.box(kit.SILVER, (side * 14.0, 2.5, 0), (7.6, 3.6, 0.6))
            for j in (-1, 0, 1):
                kit.plate(p, (side * 14.0 + j * 2.7, 12.0, j * 0.9), (0, 8.0, 0), (1.2, 0, 0.32), 0.14, (kit.WHITE, kit.PALE), 4)
                p.box(kit.SILVER, (side * 14.0 + j * 2.7, 4.3, j * 0.45), (0.25, 0.3, 1.3))

def station(name):
    p = props_lib.Prop(name)
    p.box(kit.PALE, (0, 0, 0), (94, 1.6, 1.6))
    for x in range(-40, 41, 16):
        p.box(kit.DARK, (x, 0, 0), (0.5, 2.3, 2.3))
    station_wings(p)
    for y, length, r, colour in ((-22.0, 8.0, 1.7, kit.PALE), (-13.0, 8.5, 2.2, kit.WHITE), (-4.0, 8.0, 2.2, kit.WHITE),
                                 (5.0, 8.5, 2.2, kit.PALE), (14.0, 8.0, 2.0, kit.WHITE), (22.5, 7.5, 1.6, kit.PALE)):
        module(p, colour, (0, y, -2.9), r, length)
    for y, x, length, r in ((-13.0, -7.0, 9.0, 2.1), (-13.0, 7.5, 10.0, 2.1), (5.0, -5.6, 6.0, 1.6), (14.0, 5.6, 6.0, 1.6)):
        module(p, kit.WHITE, (x, y, -2.9), r, length, axis="x")
    module(p, kit.PALE, (7.5, -13.0, 0.2), 1.3, 3.0, axis="z")
    p.cyl(kit.DARK, (0, -4.0, -5.7), 1.4, 1.6, n=8, top_radius=1.0)
    for side, role in ((1, "Lamp_Port"), (-1, "Lamp_Starboard")):
        with kit.lamp(p, role, (side * 52.0, 0, 0)):
            p.box(kit.DARK, (side * 49.9, 0, 0), (3.4, 0.5, 0.5))
            kit.globe(p, (side * 52.0, 0, 0), (0.9, 0.9, 0.9), lambda d, s=side: "glow_red" if s > 0 else "glow_green", n=6, rings=4)
    made = p.finish()
    kit.unlist(name)
    return made


def wheel(p, x, y, z, radius, width):
    """A rover wheel on the X axis with cleats across its tread."""
    teeth = 8
    rows = []
    for dx in (-width / 2, width / 2):
        rows.append([Vector((x + dx, y + r * cos(a), z + r * sin(a)))
                     for k in range(teeth) for a, r in ((radians(k * 360 / teeth), radius), (radians((k + 0.55) * 360 / teeth), radius * 0.86))])
    p.loft_rings(kit.DARK, rows)
    way = 1 if x > 0 else -1          # one hub cap, outward
    p.cyl(kit.PALE, (x + way * (width / 2 + 0.015), y, z), radius * 0.45, 0.05, n=8, axis="x")


def rover_legs(p, side):
    """One side's three wheels on their rocker and bogie."""
    x = side * 0.88
    for y in (-1.23, 0.0, 1.23):
        wheel(p, side * 1.14, y, -0.6, 0.2625, 0.36)
        kit.tube(p, kit.SILVER, [(x, y, -0.55), (side * 0.99, y, -0.6)], [0.07, 0.07], n=4, ends=False)
    hip, bogie = (x, -0.25, 0.1), (x, 0.65, -0.2)
    for a, b in ((hip, (x, -1.23, -0.55)), (hip, bogie), (bogie, (x, 0.0, -0.55)), (bogie, (x, 1.23, -0.55))):
        kit.tube(p, kit.SILVER, [a, b], [0.07, 0.07], n=4, ends=False)
    kit.tube(p, kit.DARK, [(side * 0.75, -0.25, 0.1), (side * 0.95, -0.25, 0.1)], [0.1, 0.1], n=8, ends=False)
    kit.disc(p, kit.DARK, bogie, 0.09, 0.18, axis="x", n=8)


def rover(name):
    p = props_lib.Prop(name)
    p.box(kit.WHITE, (0, 0.0, 0.18), (1.56, 2.2, 0.5))
    p.box(kit.DARK, (0, 0.1, 0.455), (1.36, 1.7, 0.07))
    for side in (-1, 1):
        rover_legs(p, side)
    kit.tube(p, kit.SILVER, [(-0.45, -0.85, 0.4), (-0.45, -0.85, 0.99)], [0.08, 0.065], n=8, ends=False)
    with kit.part(p, "Head", (-0.45, -0.85, 0.98), axis="z", limit=170.0):
        p.box(kit.WHITE, (-0.45, -0.85, 1.158), (0.66, 0.34, 0.36))
        for x, r in ((-0.64, 0.1), (-0.45, 0.055), (-0.26, 0.1)):
            kit.disc(p, kit.BLACK, (x, -1.03, 1.158), r, 0.05, axis="y")
    with kit.part(p, "Dish", (0.45, 0.45, 0.49), axis="z", limit=170.0):
        kit.tube(p, kit.SILVER, [(0.45, 0.45, 0.45), (0.45, 0.45, 0.85)], [0.05, 0.05], n=6, ends=False)
        kit.disc(p, kit.GOLD, (0.45, 0.45, 0.88), 0.34, 0.08, n=6)
    kit.tube(p, kit.SILVER, [(0.35, -1.05, 0.22), (0.48, -1.38, 0.38), (0.1, -1.38, -0.02)], [0.065, 0.06, 0.05], n=6, ends=False)
    p.box(kit.DARK, (0.05, -1.39, -0.08), (0.3, 0.22, 0.24))
    p.cyl(kit.DARK, (0, 1.2, 0.38), 0.22, 0.5, n=10, axis="y", rot=(25, 0, 0))
    for k in (-1, 0, 1):
        p.box(kit.PALE, (0, 1.2 + k * 0.14, 0.38 + k * 0.065), (0.64, 0.05, 0.4), rot=(25, 0, 0))
    return p.finish()


def satellite(name):
    p = props_lib.Prop(name)
    p.box(kit.GOLD, (0, 0, 0), (2.0, 2.0, 2.4))
    for z in (-1.23, 1.23):
        p.box(kit.SILVER, (0, 0, z), (1.7, 1.7, 0.1))
    p.box(kit.PALE, (0, -1.02, 0.45), (1.2, 0.08, 0.9))
    wings(p, (1.0, 0, 0), 2.4, 0.9, cells=6)
    with kit.part(p, "Dish", (0, -1.0, -0.4), axis="x", limit=45.0):
        kit.tube(p, kit.SILVER, [(0, -0.95, -0.4), (0, -1.7, -0.78)], [0.07, 0.07], n=6, ends=False)
        kit.dish(p, kit.WHITE, (0, -1.98, -0.92), 0.9, 0.28, (0, -1, -0.35))
    with kit.lamp(p, "Lamp_Blink", (0, 0, 1.92)):
        kit.globe(p, (0, 0, 1.92), (0.17, 0.17, 0.17), lambda d: "glow_red", n=8, rings=5)
    kit.tube(p, kit.DARK, [(0, 0, 1.25), (0, 0, 1.8)], [0.05, 0.05], n=6, ends=False)
    made = p.finish()
    kit.unlist(name)
    return made
