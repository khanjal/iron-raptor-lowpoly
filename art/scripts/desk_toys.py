"""Desk toys: a tin robot, a twist puzzle cube, a bobblehead, a wax lamp, a drinking bird, an hourglass, a spring, a sand garden, a wooden burr
puzzle, a pinwheel, a paper crane and dice (docs/assets/briefs/desk-decor.md, with each one's parts and sizes).

Run through tools/build_site_assets.py, group "desk_toys".
"""

from itertools import product
from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as shapes
import desk_lib as desk
import fresh_inlay as inlay
import fresh_lib as lib
import nature_lib as nature
from desk_lib import Vector, polar
from fresh_lib import Prop, chamfered, lathe, prism, sweep

RED, TEAL, YELLOW, WHITE, BLACK, VIOLET, ORANGE = "label_red", "trailer_teal", "paint_yellow", "enamel_white", "black", "alien_violet", "food_orange"
STEEL, DARK, BRASS, OAK, WALNUT, CHERRY = "metal_galv", "metal_dark", "gold", "wood_light", "wood_dark", "rust"
GLASS, WATER, SAND, SKIN, NAVY, PAPER, GLOW = "clear_glass", "clear_water", "horn_cream", "skin", "navy", "paper", "glow_amber"

EYE = "porcelain"                                              # a white of its own for eyes and pips, so a new shirt or die leaves them alone

PIECES, piece = lib.registry()


def ball(p, colour, centre, radius, n=8, rings=3):
    shapes.blob(p, colour, centre, (radius, radius, radius), n=n, rings=rings)


# ===== Robot ========================================================================================================
@piece("TinRobot")
def tin_robot():
    """A tin wind-up robot of the 1950s kind: a boxy teal body with a dial panel, claw hands, big feet, and a key in its back."""
    p = Prop("GD_TinRobot_01")
    for side in (-1, 1):
        x = side * 0.024
        prism(p, RED, chamfered(x, -0.006, 0.019, 0.03, 0.006), 0.0, 0.018, bevel=0.003)
        lib.block(p, STEEL, (x - 0.011, -0.011, 0.016), (x + 0.011, 0.011, 0.05))
        arm = [(side * 0.04, 0.0, 0.101), (side * 0.06, 0.0, 0.1), (side * 0.064, -0.012, 0.07), (side * 0.064, -0.036, 0.062)]
        sweep(p, STEEL, arm, 0.0075, n=6)
        for spread in (-1, 1):
            z = 0.062 + 0.0005 * spread
            sweep(p, RED, [(side * 0.064, -0.034, z), (side * 0.064 + spread * 0.009, -0.043, z), (side * 0.064 + spread * 0.005, -0.055, z)],
                  0.003, n=4)
    body = chamfered(0.0, 0.0, 0.043, 0.028, 0.006)
    prism(p, TEAL, body, 0.046, 0.116, bevel=0.003)
    shapes.paint(p, TEAL, [(DARK, chamfered(0.0, 0.082, 0.03, 0.022, 0.005))])
    shapes.paint(p, DARK, [(WHITE, inlay.regular(8, 0.013, -0.011, 0.084)), (GLOW, inlay.regular(6, 0.0052, 0.015, 0.093)),
                           (YELLOW, inlay.rect(0.008, 0.078, 0.022, 0.083)), (RED, inlay.rect(0.008, 0.068, 0.022, 0.073))])
    shapes.paint(p, WHITE, [(RED, [(-0.013, 0.082), (-0.009, 0.082), (-0.0035, 0.0935)])])
    lathe(p, STEEL, [(0.114, 0.014), (0.125, 0.014)], n=8)
    prism(p, TEAL, chamfered(0.0, 0.0, 0.031, 0.025, 0.006), 0.124, 0.166, bevel=0.003)
    shapes.paint(p, TEAL, [(DARK, inlay.rect(-0.018, 0.132, 0.018, 0.1375))])
    shapes.paint(p, DARK, [(PAPER, inlay.rect(x - 0.0018, 0.132, x + 0.0018, 0.1375)) for x in (-0.012, 0.0, 0.012)])
    for side in (-1, 1):
        lathe(p, GLOW, [(-0.0225, 0.0075), (-0.0295, 0.006)], centre=(side * 0.0135, 0.151), axis="y", n=8)
        lathe(p, RED, [(side * 0.029, 0.009), (side * 0.036, 0.007)], centre=(0.0, 0.147), axis="x", n=8)
    sweep(p, STEEL, [(0.0, 0.0, 0.164), (0.0, 0.0, 0.184)], 0.002, n=4)
    ball(p, RED, (0.0, 0.0, 0.187), 0.0055, n=6, rings=1)
    sweep(p, BRASS, [(0.0, 0.026, 0.085), (0.0, 0.043, 0.085)], 0.0028, n=6)
    for side in (-1, 1):
        prism(p, BRASS, inlay.regular(6, 0.0095, side * 0.0075, 0.085, turn=30.0), 0.0405 - 0.0004 * side, 0.0445 + 0.0004 * side, plane="y")
    return p


# ===== Puzzle cube ==================================================================================================
@piece("PuzzleCube")
def puzzle_cube():
    """A two by two by two twist puzzle with a white body and its own six colours, a few turns in, its top layer part way through another."""
    p = Prop("GD_PuzzleCube_01")
    half = 0.0285
    tiles = _scrambled((0, 1, 2, 0))
    for spot in product((-1, 1), repeat=3):
        a = radians(28.0 if spot[2] > 0 else 0.0)
        low = [half * (q - 1) / 2 for q in spot]
        _cubelet(p, (low[0], low[1], low[2] + half), half, lambda q, c=cos(a), s=sin(a): (q[0] * c - q[1] * s, q[0] * s + q[1] * c, q[2]),
                 {way: colour for (where, way), colour in tiles.items() if where == spot})
    return p


def _scrambled(turns):
    """The tiles of the solved puzzle after a quarter turn of the + layer about each axis in `turns`: {(corner, face it shows on): colour}."""
    solved = {(0, -1, 0): TEAL, (1, 0, 0): ORANGE, (0, 1, 0): VIOLET, (-1, 0, 0): "hi_vis", (0, 0, 1): "fabric_pink", (0, 0, -1): "book_blue"}
    tiles = {(spot, way): colour for spot in product((-1, 1), repeat=3) for way, colour in solved.items()
             if sum(a * b for a, b in zip(spot, way)) > 0}
    for axis in turns:
        j, k = (axis + 1) % 3, (axis + 2) % 3

        def quarter(v, axis=axis, j=j, k=k):
            return tuple({axis: v[axis], j: -v[k], k: v[j]}[i] for i in range(3))
        tiles = {(quarter(spot), quarter(way)) if spot[axis] > 0 else (spot, way): colour for (spot, way), colour in tiles.items()}
    return tiles


def _cubelet(p, lo, size, turn, shown):
    """One corner piece of the twist puzzle from its low corner, bevelled, with a coloured tile cut into each outer face. shown = {face: colour}"""
    gap, cut, tile = 0.0003, 0.0022, 0.0045
    a, b = Vector((lo[0] + gap, lo[1] + gap, lo[2])), Vector((lo[0] + size - gap, lo[1] + size - gap, lo[2] + size - gap))
    mid = (a + b) / 2
    half = (b - a) / 2
    axes = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    corner = {}
    for n in axes:
        u = Vector((0, 0, 1)).cross(n) if abs(n.z) < 0.5 else Vector((1, 0, 0))
        v = n.cross(u)
        hu, hv, hn = (abs(w.dot(half)) for w in (u, v, n))
        place = _turned_plane(mid + n * hn, u, v, turn)
        outline = inlay.rect(-hu + cut, -hv + cut, hu - cut, hv - cut)
        marks = []
        if tuple(n) in shown:
            marks = [(shown[tuple(n)], chamfered(0.0, 0.0, hu - tile, hv - tile, 0.003))]
        inlay.inlay(p, WHITE, outline, place, marks)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            corner[(tuple(round(c) for c in n), tuple(round(c) for c in u * su + v * sv))] = place(su * (hu - cut), sv * (hv - cut))
    _bevels(p, corner, turn(mid))


def _turned_plane(origin, u, v, turn):
    return lambda s, t: Vector(turn(origin + u * s + v * t))


def _bevels(p, corner, mid, colour=WHITE):
    """The chamfers between the six faces of a cubelet and the small triangle at each of its corners. corner: (face, offset) -> point."""
    def at(axis, sign):
        """The corner `sign` of the cubelet as the face across `axis` has it."""
        face = tuple(s if i == axis else 0 for i, s in enumerate(sign))
        return corner[(face, tuple(0 if i == axis else s for i, s in enumerate(sign)))]

    def patch(pts):
        inlay.face_towards(p, colour, pts, sum(pts, Vector()) / len(pts) - Vector(mid))
    for sign in product((-1, 1), repeat=3):
        patch([at(axis, sign) for axis in range(3)])
    for i, (sj, sk) in product(range(3), product((-1, 1), repeat=2)):
        j, k = (i + 1) % 3, (i + 2) % 3
        low, high = (tuple({i: s, j: sj, k: sk}[n] for n in range(3)) for s in (-1, 1))
        patch([at(j, low), at(j, high), at(k, high), at(k, low)])


# ===== Bobblehead ===================================================================================================
@piece("Bobblehead")
def bobblehead():
    """A bobblehead of nobody in particular: an office worker with a huge head on a spring, one hand on the hip and a mug in the other."""
    p = Prop("GD_Bobblehead_01")
    lathe(p, WALNUT, [(0.0, 0.036), (0.004, 0.037), (0.012, 0.032)], n=12)
    floor = 0.012
    for side in (-1, 1):
        prism(p, "dark_brown", chamfered(side * 0.0105, -0.005, 0.0075, 0.0125, 0.003), floor - 0.001, floor + 0.007, bevel=0.0015)
        sweep(p, NAVY, [(side * 0.0105, 0.0, floor + 0.005), (side * 0.009, 0.0, floor + 0.033)], [0.0075, 0.009], n=6)
    rings = ((floor + 0.031, 0.0176, 0.0115), (floor + 0.056, 0.021, 0.0135), (floor + 0.064, 0.012, 0.009))
    lib.tube(p, WHITE, "z", [(z, hx, hy, 0.0, 0.0) for z, hx, hy in rings], n=10)
    lib.tube(p, "dark_brown", "z", [(floor + 0.027, 0.0184, 0.0122, 0.0, 0.0), (floor + 0.0315, 0.0184, 0.0122, 0.0, 0.0)], n=10)
    tie = [(-0.003, floor + 0.061), (0.003, floor + 0.061), (0.0045, floor + 0.042), (0.0, floor + 0.0365), (-0.0045, floor + 0.042)]
    shapes.paint(p, WHITE, [(RED, tie)])
    shoulder = floor + 0.056
    sweep(p, WHITE, [(0.017, 0.0, shoulder), (0.033, 0.0, shoulder - 0.013), (0.0195, -0.004, shoulder - 0.024)], [0.0062, 0.0055, 0.0045], n=5)
    ball(p, SKIN, (0.019, -0.005, shoulder - 0.0245), 0.0052, n=6, rings=1)
    sweep(p, WHITE, [(-0.017, 0.0, shoulder), (-0.027, -0.003, shoulder - 0.019), (-0.0245, -0.018, shoulder - 0.011)], [0.0062, 0.0055, 0.0045], n=5)
    ball(p, SKIN, (-0.0235, -0.021, shoulder - 0.009), 0.0052, n=6, rings=1)
    lathe(p, ORANGE, [(shoulder - 0.014, 0.0052), (shoulder - 0.002, 0.0056), (shoulder - 0.002, 0.0046), (shoulder - 0.004, 0.0044)], centre=(-0.0235, -0.028), n=6)
    handle = [(-0.0285, -0.0275, shoulder - 0.0045), (-0.034, -0.0275, shoulder - 0.008), (-0.028, -0.0275, shoulder - 0.0115)]
    sweep(p, ORANGE, handle, 0.0009, n=3)
    neck = floor + 0.062
    coil = [polar(120.0 * k, 0.0045, neck + 0.0016 * k) for k in range(8)]
    sweep(p, STEEL, coil, 0.0011, n=3)
    with p.part("Head", pivot=(0.0, 0.0, neck + 0.009), axis="x", limit=14.0):
        _big_head(p, neck + 0.042)
    return p


_HEAD = ((-0.034, 0.016, 0.015), (-0.027, 0.0265, 0.024), (-0.006, 0.0325, 0.029), (0.014, 0.0325, 0.029), (0.028, 0.0255, 0.024), (0.034, 0.013, 0.012))


def _big_head(p, z):
    """The head of the bobblehead, centred at height z: one rounded block with painted eyes, brows and smile, hair, ears and a nose."""
    lib.tube(p, SKIN, "z", [(z + h, hx, hy, 0.0, 0.0) for h, hx, hy in _HEAD], n=12, phase=pi / 12)
    eyes, pupils, lines = [], [], []
    for side in (-1, 1):
        x = side * 0.0125
        eyes.append((EYE, inlay.regular(8, 0.0068, x, z + 0.002)))
        pupils.append((BLACK, inlay.regular(6, 0.0036, x - side * 0.001, z + 0.0015)))
        lines.append((WALNUT, [(x - 0.0065, z + 0.011), (x + 0.0065, z + 0.011), (x + 0.005, z + 0.0137), (x - 0.005, z + 0.0137)]))
    smile = [("barn_red", [(-0.011, z - 0.0145), (-0.006, z - 0.0195), (0.006, z - 0.0195), (0.011, z - 0.0145)])]
    shapes.paint(p, SKIN, eyes + lines + smile)
    shapes.paint(p, EYE, pupils, where=lambda c: c.y < -0.015)
    shapes.blob(p, SKIN, (0.0, -0.0295, z - 0.0065), (0.0038, 0.0042, 0.0042), n=6, rings=1)
    for side in (-1, 1):
        lathe(p, SKIN, [(side * 0.0305, 0.007), (side * 0.0375, 0.0045)], centre=(0.002, z - 0.002), axis="x", n=6)
    _hair(p, z)


def _hair(p, z):
    """Short hair laid over the skull: its edge high on the forehead on one side, swept lower to the other, over the ears and down the nape."""
    n, rings = 12, []
    for rise in (0.0, 0.4, 0.75, 1.0):
        ring = []
        for k in range(n):
            a = 2 * pi * k / n + pi / n
            back = (sin(a) + 1) / 2                                # 0 at the forehead, 1 at the nape
            foot = 0.0185 - 0.0065 * cos(a) * (1.0 - back) - 0.032 * min(1.0, back * 1.3) ** 2
            high = foot + (0.0375 - foot) * rise
            wide, deep = _skull(min(high, 0.034))
            loose = 0.006 if 0.0 < rise < 1.0 else 0.0042           # the skull bulges between two rings of hair
            ring.append(((wide + loose) * cos(a), (deep + loose) * sin(a), z + high))
        rings.append(ring)
    lib.skin(p, WALNUT, rings)


def _skull(high):
    """The head's half width and depth at a height above its middle."""
    for (low, wide, deep), (top, wide_top, deep_top) in zip(_HEAD, _HEAD[1:]):
        if high <= top:
            t = (high - low) / (top - low)
            return wide + (wide_top - wide) * t, deep + (deep_top - deep) * t
    return _HEAD[-1][1:]


# ===== Wax lamp =====================================================================================================
@piece("WaxLamp")
def wax_lamp():
    """A motion lamp: a tapered glass of violet liquid between two metal cones, glowing wax rising through it in blobs."""
    p = Prop("GD_WaxLamp_01")
    lathe(p, STEEL, [(0.0, 0.058), (0.006, 0.058), (0.062, 0.036), (0.118, 0.052), (0.124, 0.05)], n=12)
    lathe(p, "clear_violet", [(0.1235, 0.0485), (0.2, 0.043), (0.315, 0.0285)], n=12)
    lathe(p, STEEL, [(0.313, 0.031), (0.319, 0.031), (0.368, 0.021), (0.374, 0.016)], n=12)
    wax = "glow_red"
    lathe(p, wax, [(0.125, 0.041), (0.138, 0.04), (0.151, 0.026), (0.168, 0.0125), (0.182, 0.011), (0.194, 0.0165), (0.206, 0.012)], centre=(0.002, 0.0), n=8)
    shapes.blob(p, wax, (-0.011, -0.008, 0.231), (0.0165, 0.0165, 0.021), n=8)
    shapes.blob(p, wax, (0.012, 0.006, 0.262), (0.0105, 0.0105, 0.0125), n=6, rings=2)
    shapes.blob(p, wax, (-0.004, -0.002, 0.291), (0.0135, 0.0135, 0.012), n=8, rings=2)
    return p


# ===== Drinking bird ================================================================================================
@piece("DrinkingBird")
def drinking_bird():
    """The glass bird that bobs for a drink: red liquid in the lower bulb, a felt head with a beak and a top hat, a tail feather, and a
    stand it swings in over its glass of water. The Bird part tips forward until the beak is in the water."""
    p = Prop("GD_DrinkingBird_01")
    hinge, drink = 0.108, -0.062
    for side in (-1, 1):
        x = side * 0.0275
        sweep(p, TEAL, [(x, 0.022, 0.003), (x, 0.0, 0.05), (x, 0.0, hinge + 0.004)], 0.0035, n=4)
        lib.block(p, TEAL, (x - 0.0055, -0.026, 0.0), (x + 0.0055, 0.03, 0.006))
    lib.block(p, TEAL, (-0.027, 0.018, 0.0005), (0.027, 0.0285, 0.0055))
    with p.part("Bird", pivot=(0.0, 0.0, hinge), axis="x", limit=82.0):
        sweep(p, BRASS, [(-0.0285, 0.0, hinge), (0.0285, 0.0, hinge)], 0.0016, n=4)
        sweep(p, GLASS, [(0.0, 0.0, 0.05), (0.0, 0.0, 0.163)], 0.0045, n=6)
        lathe(p, BRASS, [(hinge - 0.005, 0.0068), (hinge + 0.005, 0.0068)], n=6)
        lathe(p, RED, [(0.018, 0.007), (0.024, 0.0155), (0.034, 0.0195), (0.0405, 0.0185)], n=10)
        lathe(p, GLASS, [(0.0403, 0.0192), (0.0475, 0.0155), (0.054, 0.0065)], n=10)
        sweep(p, RED, [(0.0, 0.0, 0.036), (0.0, 0.0, 0.088)], 0.0026, n=5)
        ball(p, RED, (0.0, 0.0, 0.17), 0.0145, n=8)
        lathe(p, YELLOW, [(-0.011, 0.0055), (-0.033, 0.001)], centre=(0.0, 0.169), axis="y", n=5)
        for side in (-1, 1):
            lathe(p, WHITE, [(side * 0.0105, 0.0046), (side * 0.0148, 0.003)], centre=(-0.0065, 0.1735), axis="x", n=6)
            lathe(p, DARK, [(side * 0.0146, 0.0022), (side * 0.0156, 0.0015)], centre=(-0.0068, 0.1735), axis="x", n=5)
        lathe(p, BLACK, [(0.1795, 0.0165), (0.1825, 0.0165), (0.1825, 0.0105), (0.204, 0.0115)], n=10)
        lathe(p, WHITE, [(0.1824, 0.0112), (0.187, 0.0114)], n=10)
        desk.leaf(p, (ORANGE, None, None), [(0.0, 0.015, 0.03), (0.0, 0.034, 0.042), (0.0, 0.044, 0.068)], [0.003, 0.0095, 0.0012], 0.0012, side=(1, 0, 0))
    glass = ((0.0, 0.0165), (0.1, 0.022), (0.1, 0.0202), (0.006, 0.0148))
    lathe(p, GLASS, glass, centre=(0.0, drink), n=10)
    lathe(p, WATER, [(0.0066, 0.0143), (0.0885, 0.019)], centre=(0.0, drink), n=10)
    return desk.centred(p)


# ===== Hourglass ====================================================================================================
@piece("Hourglass")
def hourglass():
    """A wooden hourglass: two round plates on four turned posts, the sand a third of the way through."""
    p = Prop("GD_Hourglass_01")
    for z in (0.0, 0.148):
        lathe(p, WALNUT, [(z, 0.042), (z + 0.003, 0.045), (z + 0.009, 0.045), (z + 0.012, 0.042)], n=12)
    for k in range(4):
        x, y, _ = polar(90.0 * k + 45.0, 0.036)
        post = ((0.011, 0.0045), (0.04, 0.0036), (0.074, 0.0035), (0.08, 0.0055), (0.086, 0.0035), (0.12, 0.0036), (0.149, 0.0045))
        lathe(p, WALNUT, post, centre=(x, y), n=6)
    half = ((0.0115, 0.018), (0.02, 0.0255), (0.042, 0.0265), (0.062, 0.016), (0.0765, 0.0042))
    top = [(0.16 - z, r) for z, r in reversed(half)]
    lathe(p, GLASS, list(half) + top, n=10)
    lathe(p, SAND, [(0.0125, 0.0165), (0.02, 0.0245), (0.0265, 0.0248), (0.046, 0.002)], n=10)
    lathe(p, SAND, [(0.0455, 0.0011), (0.0845, 0.0011)], n=4)
    lathe(p, SAND, [(0.084, 0.0034), (0.0975, 0.0142), (0.1095, 0.0217), (0.103, 0.004)], n=10)
    return p


# ===== Spring =======================================================================================================
def _spring_path(stack, over, points):
    """The centre line of a spring standing on both its ends: `stack` turns lying close on each foot and `over` turns fanned in half a circle
    between them. Yields (centre, direction along the spring, angle round it)."""
    reach, pitch = 0.05, 0.0038
    height = stack * pitch
    for k in range((2 * stack + over) * points + 1):
        turn = k / points
        if turn <= stack:
            centre, tilt = Vector((-reach, 0.0, turn * pitch)), 0.0
        elif turn >= stack + over:
            centre, tilt = Vector((reach, 0.0, (2 * stack + over - turn) * pitch)), pi
        else:
            tilt = pi * (turn - stack) / over
            centre = Vector((-reach * cos(tilt), 0.0, height + reach * sin(tilt)))
        yield centre, Vector((sin(tilt), 0.0, cos(tilt))), 2 * pi * turn


@piece("SpringToy")
def spring_toy():
    """A rainbow plastic spring standing on both ends in an arch."""
    p = Prop("GD_SpringToy_01")
    wide, thick, radius = 0.0032, 0.0013, 0.033
    colours = (RED, ORANGE, YELLOW, "apple_green", "wing_blue", VIOLET)
    rings = []
    for centre, along, angle in _spring_path(2, 8, 10):
        out = Vector((0.0, 1.0, 0.0)) * sin(angle) + Vector((0.0, 1.0, 0.0)).cross(along) * cos(angle)
        c = centre + out * radius + Vector((0.0, 0.0, thick + 0.0002))
        rings.append([c + out * u + along * v for u, v in ((wide, -thick), (wide, thick), (-wide, thick), (-wide, -thick))])
    last = len(rings) - 2
    inlay.shell(p, rings, lambda band, _: colours[min(5, 6 * band // (last + 1))], caps=(RED, VIOLET))
    return p


# ===== Sand garden ==================================================================================================
@piece("ZenGarden")
def zen_garden():
    """A desktop sand garden: a shallow oak tray of raked sand, three dark stones with rings raked round them, a small rake on the rim."""
    p = Prop("GD_ZenGarden_01")
    hx, hy, rim = 0.145, 0.095, 0.03
    lib.frame(p, WALNUT, chamfered(0, 0, hx, hy, 0.002), chamfered(0, 0, hx - 0.01, hy - 0.01, 0.001), 0.0, rim)
    lib.block(p, WALNUT, (-hx + 0.009, -hy + 0.009, 0.001), (hx - 0.009, hy - 0.009, 0.008))
    level, rows = 0.0175, 17
    step = (2 * hy - 0.0195) / rows
    y0 = -hy + 0.00975
    top = [(y0 + step * k / 2, level + (0.0022 if k % 2 else 0.0)) for k in range(2 * rows + 1)]
    profile = [(y0, 0.007)] + top + [(-y0, 0.007)]
    lib.skin(p, SAND, [[(x, y, z) for y, z in profile] for x in (-hx + 0.00975, hx - 0.00975)])
    groups = ((-0.06, 0.018, 0.022, (0.036, 0.03, 0.03), 4), (0.07, -0.03, 0.018, (0.03, 0.026, 0.02), 9))
    for x, y, inner, size, seed in groups:
        rings = [(level - 0.003, inner + 0.0245)]
        for k in range(3):
            r = inner + 0.0215 - 0.0075 * k
            rings += [(level + 0.0046, r), (level + 0.0024, r - 0.00375)]
        lathe(p, SAND, rings, centre=(x, y), n=12)
        nature.cut_rock(p, (x, y, level), size, seed, 8, colour="rock", top=None)
    nature.cut_rock(p, (-0.036, 0.022, level), (0.017, 0.016, 0.014), 12, 8, colour="rock", top=None)
    _rake(p, rim)
    return p


def _rake(p, rim):
    """A wooden rake lying across the front of the tray between the two groups of stones, its handle on the rim and its teeth down in the sand."""
    head, grip = Vector((0.035, 0.045, 0.0255)), Vector((-0.01, -0.101, rim + 0.0025))
    sweep(p, OAK, [grip, head], 0.0026, n=5)
    along = (head - grip).normalized()
    side = Vector((along.y, -along.x, 0.0)).normalized()
    sweep(p, OAK, [head - side * 0.021, head + side * 0.021], 0.0034, n=4)
    for k in range(5):
        root = head + side * (0.0085 * (k - 2))
        sweep(p, OAK, [root, root - Vector((0.0, 0.0, 0.0085))], 0.0015, n=4)


# ===== Burr puzzle ==================================================================================================
@piece("BurrPuzzle")
def burr_puzzle():
    """The six-piece burr: three crossing pairs of square sticks, each pair in its own wood, locked into one star."""
    p = Prop("GD_BurrPuzzle_01")
    u = 0.0095
    long, mid = 4 * u, 4 * u
    for axis, colour in (("x", OAK), ("y", CHERRY), ("z", WALNUT)):
        for side in (-1, 1):
            stick = chamfered(*((0.0, side * u) if axis != "y" else (side * u, 0.0)), u - 0.0002, u - 0.0002, 0.0013)
            if axis == "x":                                      # drawn in y, z: the pair lies side by side in y
                stick = [(b, a) for a, b in stick]
                prism(p, colour, [(y, z + mid) for y, z in stick], -long, long, bevel=0.0013, plane="x")
            elif axis == "y":                                    # drawn in x, z: one above the other
                prism(p, colour, [(b, a + mid) for a, b in stick], -long, long, bevel=0.0013, plane="y")
            else:                                                # drawn in x, y: side by side in x
                prism(p, colour, [(b, a) for a, b in stick], 0.0, 2 * long, bevel=0.0013)
    return p


# ===== Pinwheel =====================================================================================================
@piece("Pinwheel")
def pinwheel():
    """A paper pinwheel with four folded sails in two colours on a stick, in a round wooden foot. The Wheel part spins."""
    p = Prop("GD_Pinwheel_01")
    hub, size = 0.19, 0.062
    lathe(p, WALNUT, [(0.0, 0.038), (0.005, 0.04), (0.016, 0.036), (0.02, 0.012)], n=12)
    sweep(p, OAK, [(0.0, 0.0, 0.016), (0.0, 0.0, hub + 0.008)], 0.0032, n=6)
    with p.part("Wheel", pivot=(0.0, -0.0115, hub), kind="spin", axis="y", limit=360.0):
        sweep(p, STEEL, [(0.0, 0.0, hub), (0.0, -0.0235, hub)], 0.0012, n=4)
        ball(p, YELLOW, (0.0, -0.0255, hub), 0.005, n=6, rings=1)
        for k in range(4):
            _sail(p, (RED, "tile_blue")[k % 2], Vector((0.0, -0.0075, hub)), 90.0 * k, size)
    return p


def _sail(p, colour, centre, turn, size):
    """A sail: the triangle between two diagonals of the paper, its leading corner curled over and pinned at the hub."""
    a = radians(turn)
    rest, lead = Vector((cos(a), 0.0, sin(a))), Vector((-sin(a), 0.0, cos(a)))
    rows, steps = [], 5
    for i in range(steps + 1):
        t = i / steps
        out = size * 0.52 * sin(pi * t)
        ahead = 0.0004 + 0.0135 * (1 - cos(pi * t)) / 2
        reach = size * (1.0 - t) + 0.001
        rows.append([centre + lead * out + rest * (reach * j / 2) + Vector((0.0, -ahead, 0.0)) for j in range(3)])
    p.quads(colour, rows, thick=0.0006, toward=centre + Vector((0.0, 1.0, 0.0)))


# ===== Paper crane ==================================================================================================
@piece("PaperCrane")
def paper_crane():
    """An origami crane with its wings spread, standing on the base of its folded body."""
    p = Prop("GD_PaperCrane_01")
    body = "fabric_pink"
    ridge, keel = 0.034, 0.0
    front, back = Vector((0.0, -0.03, 0.022)), Vector((0.0, 0.03, 0.022))
    for side in (-1, 1):
        belly = Vector((side * 0.014, 0.0, 0.016))
        foot_a, foot_b, top = Vector((side * 0.004, -0.014, keel)), Vector((side * 0.004, 0.014, keel)), Vector((0.0, 0.0, ridge))
        for tri in ((front, belly, top), (top, belly, back), (front, foot_a, belly), (belly, foot_b, back), (foot_a, foot_b, belly)):
            inlay.face_towards(p, body, tri, (side, 0.0, 0.0))
        for end, foot in ((front, foot_a), (back, foot_b)):
            if side > 0:
                inlay.face_towards(p, body, [end, foot, Vector((-foot.x, foot.y, keel))], (0.0, end.y, -0.5))
        root_a, root_b = Vector((side * 0.003, -0.021, 0.0265)), Vector((side * 0.003, 0.021, 0.0265))
        mid_a, mid_b = Vector((side * 0.04, -0.0155, 0.052)), Vector((side * 0.04, 0.0165, 0.0505))
        tip_a, tip_b = Vector((side * 0.083, -0.003, 0.0565)), Vector((side * 0.083, 0.0005, 0.056))
        p.quads(body, [[root_a, root_b], [mid_a, mid_b], [tip_a, tip_b]], thick=0.0009, facing=(0.0, 0.0, 1.0))
    inlay.face_towards(p, body, [(-0.004, -0.014, keel), (0.004, -0.014, keel), (0.004, 0.014, keel), (-0.004, 0.014, keel)], (0, 0, -1))
    _spike(p, body, [(0.0, -0.02, 0.022), (0.0, -0.058, 0.073)], (0.0075, 0.003))
    _spike(p, body, [(0.0, -0.0565, 0.0735), (0.0, -0.081, 0.0605)], (0.0042, 0.0004))
    _spike(p, body, [(0.0, 0.02, 0.022), (0.0, 0.075, 0.078)], (0.0075, 0.0004))
    return p


def _spike(p, colour, ends, sizes):
    """A narrow folded strip, higher than it is thick, from one point to the other."""
    a, b = Vector(ends[0]), Vector(ends[1])
    way = (b - a).normalized()
    up = Vector((1.0, 0.0, 0.0)).cross(way)
    lib.skin(p, colour, [[here + Vector((1.0, 0.0, 0.0)) * u * r * 0.3 + up * v * r for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]
                         for here, r in zip((a, b), sizes)])


# ===== Dice =========================================================================================================
_PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (1, 1), (-1, 1)],
         5: [(-1, -1), (1, -1), (1, 1), (-1, 1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


def _die(p, colour, pips, centre, turn, numbers, size=0.019):
    """A die standing at `centre`, turned about the upright. numbers = those facing (front, right, top); opposite faces add up to seven."""
    a = radians(turn)
    half, cut, step = size / 2, size * 0.1, size * 0.25

    def spin(q):
        return Vector((centre[0] + q[0] * cos(a) - q[1] * sin(a), centre[1] + q[0] * sin(a) + q[1] * cos(a), q[2] + half))
    front, right, top = numbers
    shown = {(0, -1, 0): front, (0, 1, 0): 7 - front, (1, 0, 0): right, (-1, 0, 0): 7 - right, (0, 0, 1): top, (0, 0, -1): 7 - top}
    corner = {}
    for way, number in shown.items():
        n = Vector(way)
        u = Vector((0, 0, 1)).cross(n) if not way[2] else Vector((1, 0, 0))
        v = n.cross(u)
        place = _turned_plane(n * half, u, v, spin)
        flat = half - cut
        marks = [(pips, inlay.regular(5, size * 0.09, s * step, t * step, turn=15.0)) for s, t in _PIPS[number]]
        inlay.inlay(p, colour, inlay.rect(-flat, -flat, flat, flat), place, marks)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            corner[(way, tuple(round(c) for c in u * su + v * sv))] = place(su * flat, sv * flat)
    _bevels(p, corner, spin(Vector((0, 0, 0))), colour)


@piece("Dice")
def dice():
    """Three dice thrown out of a leather dice cup that stands beside them."""
    p = Prop("GD_Dice_01")
    cup = (-0.028, 0.02)
    lathe(p, "leather_brown", [(0.0, 0.033), (0.004, 0.035), (0.082, 0.038), (0.086, 0.0395), (0.09, 0.038), (0.088, 0.0345), (0.006, 0.0305)], centre=cup, n=9)
    lathe(p, "dark_brown", [(0.0055, 0.0305), (0.0085, 0.0293)], centre=cup, n=9)
    lathe(p, "golden", [(0.072, 0.0378), (0.0722, 0.0385), (0.0748, 0.0386), (0.075, 0.0379)], centre=cup, n=9, wrap=True)
    _die(p, WHITE, BLACK, (0.032, 0.012), 24.0, (2, 3, 1))
    _die(p, RED, EYE, (0.018, -0.03), -17.0, (4, 1, 5))
    _die(p, "book_blue", EYE, (0.052, -0.022), 51.0, (3, 6, 5))
    return desk.centred(p)


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
