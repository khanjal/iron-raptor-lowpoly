"""The campsite's own fixtures: posts, signs, an information board, a food locker, a tent pad, a water tap and a trail camera
(docs/assets/briefs/camping.md, Site).

Run:  blender --python art/scripts/camp_site.py
Front is -Y, the ground is z = 0. Signs are blank; markings are colour in the surface.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from camp_lib import Cloth, tube
from fresh_lib import Prop, block, lathe, prism
from mathutils import Vector

WOOD, END, PALE, BARK = "log", "wood_dark", "wood_light", "bark"
STEEL, DARK, BLACK, WHITE, PAPER = "metal_galv", "metal_dark", "black", "label_white", "paper"
LOCKER, ROOF, GREEN = "office_dark", "roof_green", "fabric_green"
HINGE = "hinge"

PIECES, piece = lib.registry()


def _post(p, x, height, half, band=None, mark=None, y=0.0):
    """A square post with its front face in three strips. `band` (z0, z1, colour) is painted right round, `mark` on the front strip."""
    strip = half * 0.4
    plan = ((-half, -half), (-strip, -half), (strip, -half), (half, -half), (half, half), (-half, half))
    low, high, paint = band or mark or (height * 0.4, height * 0.6, WOOD)
    levels = (0.0, low, high, height - half * 0.5)
    rings = [[Vector((x + u, y + v, z)) for u, v in plan] for z in levels]
    rings.append([Vector((x + u * 0.6, y + v * 0.6, height)) for u, v in plan])

    def colour(segment, k):
        painted = segment == 1 and (band or (mark and k == 1))
        return paint if painted else WOOD
    nat.Shell().loft(rings, colour, caps=(END, PALE)).commit(p)


def _face_plate(p, xs, zs, y, paint, thick):
    """A flat board face made of cells, so its markings are colour in the surface; its back lies `thick` behind y."""
    cloth = Cloth()
    cloth.grid([[Vector((x, y, z)) for x in xs] for z in zs], paint)
    cloth.commit(p, thick, inside=(0, y + 1.0, (zs[0] + zs[-1]) / 2))


@piece("SitePost01")
def numbered_post():
    """A pitch post with its number painted on a white plate."""
    p = Prop("CP_SitePost_01")
    _post(p, 0.0, 1.0, 0.06)
    cells = {(2, 1), (2, 2), (1, 2), (0, 2)}
    _face_plate(p, (-0.085, -0.04, 0.012, 0.042, 0.085), (0.68, 0.715, 0.8, 0.835, 0.87), -0.07,
                lambda i, j: BLACK if (i, j) in cells else WHITE, 0.012)
    return p


@piece("SitePost02")
def plain_post():
    """A pitch post with no plate, a painted band near its head."""
    p = Prop("CP_SitePost_02")
    _post(p, 0.0, 1.0, 0.06, band=(0.78, 0.86, WHITE))
    return p


def _arrow_board(p, z, way):
    """A blank board on the front of the post, one end cut to a point toward `way`."""
    outline = [(-0.27 * way, z - 0.09), (0.34 * way, z - 0.09), (0.45 * way, z), (0.34 * way, z + 0.09), (-0.27 * way, z + 0.09)]
    prism(p, PALE, outline, -0.092, -0.056, bevel=0.006, plane="y")
    for x in (-0.03, 0.03):
        lathe(p, DARK, [(-0.098, 0.012), (-0.09, 0.012)], centre=(x, z), axis="y", n=8)


@piece("TrailSign01")
def arrow_sign():
    """A trail post with one arrow board."""
    p = Prop("CP_TrailSign_01")
    _post(p, 0.0, 1.35, 0.06)
    _arrow_board(p, 1.12, 1)
    return p


@piece("TrailSign02")
def two_boards():
    """A trail post with two arrow boards pointing opposite ways."""
    p = Prop("CP_TrailSign_02")
    _post(p, 0.0, 1.45, 0.06)
    _arrow_board(p, 1.23, 1)
    _arrow_board(p, 0.98, -1)
    return p


@piece("TrailSign03")
def routed_board():
    """A low board on two short posts with a border routed round it."""
    p = Prop("CP_TrailSign_03")
    for x in (-0.5, 0.5):
        _post(p, x, 0.58, 0.055)
    block(p, END, (-0.57, -0.084, 0.17), (0.57, -0.05, 0.49), cut=0.008)

    def paint(i, j):
        groove = (i in (1, 3) and 0 < j < 4) or (i == 2 and j in (1, 3))
        return PALE if groove else END
    _face_plate(p, (-0.555, -0.51, -0.485, 0.485, 0.51, 0.555), (0.185, 0.21, 0.235, 0.425, 0.45, 0.475), -0.089, paint, 0.008)
    return p


@piece("InfoBoard01")
def info_board():
    """A roofed notice board on two legs with blank sheets pinned to it."""
    p = Prop("CP_InfoBoard_01")
    for x in (-0.68, 0.68):
        _post(p, x, 1.99, 0.05)
    block(p, END, (-0.66, -0.012, 0.82), (0.66, 0.032, 1.72))
    for z0, z1 in ((0.78, 0.84), (1.7, 1.76)):
        block(p, PALE, (-0.66, -0.035, z0), (0.66, 0.04, z1))
    sheets = {(1, 1): PAPER, (1, 3): WHITE, (3, 1): WHITE, (3, 3): PAPER, (2, 5): PAPER}
    _face_plate(p, (-0.63, -0.55, -0.22, -0.14, 0.18, 0.27, 0.55, 0.63), (0.84, 0.92, 1.24, 1.32, 1.62, 1.7), -0.02,
                lambda i, j: sheets.get((i, j), GREEN), 0.012)
    for x, z in ((-0.385, 1.215), (0.02, 1.215), (-0.385, 1.595), (0.02, 1.595), (0.41, 1.44)):
        lathe(p, "label_red", [(-0.03, 0.012), (-0.018, 0.012)], centre=(x, z), axis="y", n=8)
    gable = [(-0.3, 1.9), (0.0, 2.08), (0.3, 1.9), (0.3, 1.87), (0.0, 2.04), (-0.3, 1.87)]
    prism(p, ROOF, gable, -0.85, 0.85, plane="x")
    tube(p, END, [(-0.84, 0, 2.078), (0.84, 0, 2.078)], 0.022, n=6)
    for x in (-0.68, 0.68):
        block(p, END, (x - 0.035, -0.27, 1.875), (x + 0.035, 0.27, 1.915))
    return p


def _locker_case(p):
    """The steel case, open in front: floor, roof, back, sides, centre post and a shelf, on four feet."""
    for x in (-0.54, 0.54):
        for y in (-0.3, 0.3):
            block(p, DARK, (x - 0.05, y - 0.05, 0.0), (x + 0.05, y + 0.05, 0.085))
    block(p, LOCKER, (-0.603, -0.36, 0.08), (0.603, 0.383, 0.11))
    block(p, LOCKER, (-0.63, -0.39, 0.9), (0.63, 0.41, 0.95), cut=0.012)
    block(p, LOCKER, (-0.597, 0.355, 0.107), (0.597, 0.38, 0.902))
    for s in (-1, 1):
        block(p, LOCKER, (min(s * 0.575, s * 0.6), -0.357, 0.105), (max(s * 0.575, s * 0.6), 0.36, 0.902))
    block(p, DARK, (-0.02, -0.34, 0.11), (0.02, -0.31, 0.9))
    block(p, STEEL, (-0.578, -0.3, 0.49), (0.578, 0.358, 0.51))


@piece("FoodLocker01")
def food_locker():
    """A bear-proof steel locker: two doors on outside hinges with latch handles, a shelf inside."""
    p = Prop("CP_FoodLocker_01")
    _locker_case(p)
    for s, role in ((-1, "DoorLeft"), (1, "DoorRight")):
        hinge = (s * 0.586, -0.37, 0.5)      # the middle of the knuckles
        with p.part(role, pivot=hinge, kind=HINGE, axis="z", limit=110 * s):
            block(p, STEEL, (min(s * 0.004, s * 0.5752), -0.368, 0.115), (max(s * 0.004, s * 0.5752), -0.3567, 0.895), cut=0.004)
            block(p, DARK, (min(s * 0.03, s * 0.12), -0.386, 0.48), (max(s * 0.03, s * 0.12), -0.366, 0.53))
            for z in (0.24, 0.76):
                block(p, DARK, (min(s * 0.46, s * 0.578), -0.376, z - 0.022), (max(s * 0.46, s * 0.578), -0.366, z + 0.022))
                lathe(p, DARK, [(z - 0.05, 0.016), (z + 0.05, 0.016)], centre=(s * 0.586, -0.37), n=8)
    return p


def _gravel(p, rng):
    """The raked fill: large uneven facets of one grey, a fifth of them in a near shade, flat to within 1.5 cm."""
    across, along = 6, 5

    def point(i, j):
        x, y = -1.7 + 3.4 * j / max(1, across), -1.4 + 2.8 * i / max(1, along)
        if 0 < i < along and 0 < j < across:
            x, y = x + rng.uniform(-0.15, 0.15), y + rng.uniform(-0.17, 0.17)
        return Vector((x, y, rng.uniform(0.074, 0.089)))
    rows = [[point(i, j) for j in range(across + 1)] for i in range(along + 1)]
    facets = []
    for low, high in zip(rows, rows[1:]):
        for a, b, c, d in zip(low, low[1:], high[1:], high):
            facets.extend(((a, b, c), (a, c, d)) if rng.random() < 0.5 else ((a, b, d), (b, c, d)))
    shaded = set(rng.sample(range(len(facets)), len(facets) // 5))
    cloth = Cloth()
    for k, corners in enumerate(facets):
        cloth.face(corners, "concrete" if k in shaded else "rock")
    cloth.commit(p, 0.12, up=True)


def _pebbles(p, rng, count):
    """Loose stones kicked up against the timber."""
    for k in range(count):
        side, way = (k % 2) * 2 - 1, k // 2 % 2
        if way:
            x, y = rng.uniform(-1.6, 1.6), side * rng.uniform(1.28, 1.34)
        else:
            x, y = side * rng.uniform(1.58, 1.64), rng.uniform(-1.25, 1.25)
        size, tall = rng.uniform(0.022, 0.042), rng.uniform(0.014, 0.028)
        lathe(p, rng.choice(("concrete", "fur_grey")), [(0.07, size), (0.09 + tall, size * 0.45)], centre=(x, y), n=4)


@piece("TentPad01")
def tent_pad():
    """A raised gravel pitch in a timber edge: 3.6 x 3.0, enough for every tent up to the cabin."""
    p = Prop("CP_TentPad_01")
    for s in (-1, 1):
        block(p, WOOD, (-1.8, min(s * 1.38, s * 1.5), 0.0), (1.8, max(s * 1.38, s * 1.5), 0.1), cut=0.012)
        block(p, END, (min(s * 1.68, s * 1.8), -1.39, 0.0), (max(s * 1.68, s * 1.8), 1.39, 0.098), cut=0.012)
        for t in (-1, 1):
            lathe(p, DARK, [(0.09, 0.025), (0.108, 0.025)], centre=(s * 1.6, t * 1.44), n=4)
    rng = Random(7)
    _gravel(p, rng)
    _pebbles(p, rng, 20)
    return p


@piece("TrailMarker01")
def trail_marker():
    """A waymark post with a painted blaze."""
    p = Prop("CP_TrailMarker_01")
    _post(p, 0.0, 1.1, 0.05, mark=(0.82, 0.98, "label_blue"))
    return p


@piece("WaterTap01")
def water_tap():
    """A standpipe strapped to a post, its tap over a drain with a grate."""
    p = Prop("CP_WaterTap_01")
    lathe(p, "concrete", [(0.0, 0.32), (0.05, 0.3), (0.05, 0.2), (0.025, 0.19)], centre=(0.0, -0.1), n=12)
    lathe(p, "fur_grey", [(0.0, 0.2), (0.03, 0.2)], centre=(0.0, -0.1), n=12)
    for k in range(-2, 3):
        x = k * 0.06
        block(p, DARK, (x - 0.01, -0.28, 0.028), (x + 0.01, -0.08, 0.044))
    _post(p, 0.0, 0.92, 0.06, y=0.08)
    tube(p, STEEL, [(0, -0.008, 0.02), (0, -0.008, 0.76)], 0.028, n=8)
    for z in (0.25, 0.62):
        block(p, DARK, (-0.045, -0.04, z - 0.02), (0.045, 0.024, z + 0.02))
    tube(p, "copper", [(0, -0.008, 0.73), (0, -0.09, 0.73), (0, -0.14, 0.71), (0, -0.15, 0.66)], 0.022, n=8)
    tube(p, "copper", [(0, -0.075, 0.73), (0, -0.075, 0.8)], 0.012, n=6)
    for a, b in (((-0.05, -0.075, 0.8), (0.05, -0.075, 0.8)), ((0, -0.125, 0.803), (0, -0.025, 0.803))):
        tube(p, "label_red", [a, b], 0.01, n=6)
    p.emit("sound", "Water", pos=(0.0, -0.15, 0.66), event="tap_water", loop=True, loudness=0.2, when="on")
    p.emit("switch", "Tap", pos=(0.0, -0.075, 0.8), controls=["Water"], action="toggle", by=["human", "alien"])
    p.trait("noisy")
    return p


def _strap(p, z, radius):
    """A webbing band right round the trunk."""
    n = 16
    section = ((radius - 0.004, z - 0.02), (radius + 0.008, z - 0.02), (radius + 0.008, z + 0.02), (radius - 0.004, z + 0.02))
    angles = [2 * pi * (k + 0.5) / max(1, n) for k in range(n)]
    rings = [[Vector((r * cos(a), r * sin(a), h)) for r, h in section] for a in angles]
    lib.skin(p, BLACK, rings, cap=False, wrap=True)


@piece("TrailCamera01")
def trail_camera():
    """A trail camera strapped round a cut trunk: lens, sensor window and flash panel on a camouflage case."""
    p = Prop("CP_TrailCamera_01")
    lib.sweep(p, BARK, [(0, 0, 0.0), (0, 0, 0.1), (0, 0, 1.2)], [0.12, 0.095, 0.085], n=10)
    lathe(p, PALE, [(1.195, 0.075), (1.208, 0.07)], n=10)
    _strap(p, 0.9, 0.0875)
    block(p, GREEN, (-0.065, -0.165, 0.8), (0.065, -0.085, 1.0), cut=0.018)
    for x0, z0, x1, z1 in ((-0.05, 0.93, -0.005, 0.965), (0.01, 0.82, 0.05, 0.85), (-0.045, 0.83, -0.02, 0.875)):
        block(p, "bark", (x0, -0.168, z0), (x1, -0.158, z1))
    lathe(p, BLACK, [(-0.185, 0.026), (-0.16, 0.03)], centre=(0.0, 0.89), axis="y", n=10)
    lathe(p, "screen", [(-0.19, 0.014), (-0.18, 0.016)], centre=(0.0, 0.89), axis="y", n=8)
    block(p, DARK, (-0.035, -0.17, 0.935), (0.035, -0.16, 0.975))
    lathe(p, WHITE, [(-0.17, 0.016), (-0.16, 0.016)], centre=(0.02, 0.83), axis="y", n=8)
    p.trait("power", "possess")
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
