"""Things for a cat or a dog on the floor: a round plush bed, a large bed with a low front, a wicker basket, a cushion with a paw on it, a scratching
post, two bowls on a mat and some toys (docs/assets/briefs/pet-things.md, with sizes and parts).

Run through tools/build_site_assets.py, group "pet_things".
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as shapes
import fresh_inlay as inlay
import fresh_lib as lib
from desk_lib import Vector
from fresh_lib import Prop

PIECES, piece = lib.registry()
BLUE, GREEN, CREAM, RED, LINEN, WEAVE = "fabric_blue", "fabric_green", "cream", "label_red", "linen", "crust"


def loop(rx, ry, z, n=16, dip=0.0):
    """Points round an oval at height z, lower by `dip` in the middle of the front."""
    turns = [2 * pi * k / n for k in range(n)]
    return [(rx * cos(a), ry * sin(a), z - dip * max(0.0, -sin(a)) ** 3) for a in turns]


def paw(u, v, size):
    """The outlines of a paw print: a pad and four toes."""
    pad = [(u + size * x, v + size * y) for x, y in ((-0.42, -0.30), (-0.20, -0.42), (0.20, -0.42), (0.42, -0.30), (0.36, -0.06), (0.14, 0.12), (-0.14, 0.12), (-0.36, -0.06))]
    toes = [[(u + size * (x + rx * cos(2 * pi * k / 8)), v + size * (y + ry * sin(2 * pi * k / 8))) for k in range(8)]
            for x, y, rx, ry in ((-0.50, 0.14, 0.12, 0.17), (-0.18, 0.38, 0.13, 0.19), (0.18, 0.38, 0.13, 0.19), (0.50, 0.14, 0.12, 0.17))]
    return [pad, *toes]


def seat(p, colour, rx, ry, low, top, n=16):
    """A soft round cushion inside a bed, its edge lower than its middle."""
    lib.skin(p, colour, [loop(rx, ry, low, n), loop(rx, ry, top - 0.022, n), loop(rx * 0.86, ry * 0.86, top - 0.006, n), loop(rx * 0.50, ry * 0.50, top, n)])


@piece("PetBedRound")
def pet_bed_round():
    """A round plush bed for a cat or a small dog: a thick ring, a little lower in front, round a pale cushion."""
    p = Prop("GD_PetBedRound_01")
    n = 18
    rings = []
    for k in range(8):                                                                    # once round the ring's own thickness
        a = 2 * pi * k / 8 + pi / 8
        rings.append([(x, y, max(0.0, z)) for x, y, z in loop(0.235 + 0.080 * cos(a), 0.235 + 0.080 * cos(a), 0.072 + 0.078 * sin(a), n, 0.048 * max(0.0, sin(a)))])
    lib.skin(p, "fur_grey", rings, wrap=True)
    seat(p, CREAM, 0.190, 0.190, 0.004, 0.066, n)
    return p


@piece("PetBedLarge")
def pet_bed_large():
    """A bed for a large dog: bolsters along the back and the sides, a low front to step over, and a deep mattress."""
    p = Prop("GD_PetBedLarge_01")
    w, d = 0.575, 0.410
    half = [(0.551, -0.402), (0.567, -0.386), (0.567, 0.332), (0.497, 0.402)]               # corners cut wide behind, hardly in front, where the bolsters end
    lib.prism(p, BLUE, [*half, *[(-x, y) for x, y in reversed(half)]], 0.0, 0.088, bevel=0.012)
    path = [(-w + 0.085, -d + 0.012, 0.100), (-w + 0.085, d - 0.150, 0.130), (-w + 0.150, d - 0.085, 0.132), (w - 0.150, d - 0.085, 0.132), (w - 0.085, d - 0.150, 0.130), (w - 0.085, -d + 0.012, 0.100)]
    lib.sweep(p, BLUE, [Vector(q) for q in path], [0.062, 0.084, 0.086, 0.086, 0.084, 0.062], n=8)
    lib.prism(p, "tan", lib.chamfered(0, -0.050, w - 0.120, d - 0.095, 0.050), 0.050, 0.108, bevel=0.018)
    lib.sweep(p, BLUE, [Vector((-w + 0.12, -d + 0.045, 0.080)), Vector((w - 0.12, -d + 0.045, 0.080))], 0.036, n=8)
    return p


@piece("PetBasket")
def pet_basket():
    """A wicker basket with a dip in front and a red cushion in it."""
    p = Prop("GD_PetBasket_01")
    n = 20
    outside = [(0.245, 0.185, 0.0, 0.0), (0.270, 0.208, 0.038, 0.0), (0.288, 0.224, 0.076, 0.012), (0.300, 0.235, 0.114, 0.035), (0.308, 0.242, 0.152, 0.062), (0.312, 0.246, 0.186, 0.088)]
    rows = [loop(rx, ry, z, n, dip) for rx, ry, z, dip in outside]
    for row, (a, b) in enumerate(zip(rows, rows[1:])):                                    # one strand light, one dark, shifted in the next row
        for k in range(n):
            m = (k + 1) % n
            inlay.face(p, "straw" if (row + k) % 2 else WEAVE, [Vector(a[k]), Vector(a[m]), Vector(b[m]), Vector(b[k])])
    inner = [loop(rx - 0.016, ry - 0.016, z, n, dip) for rx, ry, z, dip in reversed(outside[1:])]
    for a, b in zip(inner, inner[1:]):
        for k in range(n):
            m = (k + 1) % n
            inlay.face(p, WEAVE, [Vector(a[k]), Vector(a[m]), Vector(b[m]), Vector(b[k])])
    lib.sweep(p, "leather_brown", [Vector((x * 0.974, y * 0.968, z)) for x, y, z in rows[-1]], 0.0135, n=6, closed=True)
    lib.skin(p, WEAVE, [loop(0.245, 0.185, 0.0, n), loop(0.250, 0.189, 0.020, n)])
    seat(p, RED, 0.256, 0.194, 0.018, 0.082, n)
    return p


@piece("PetCushion")
def pet_cushion():
    """A flat square cushion with piping round it and a paw on top."""
    p = Prop("GD_PetCushion_01")
    w, d = 0.450, 0.350
    outline = lib.chamfered(0, 0, w, d, 0.085)
    low, high = lib.inset(outline, 0.012), lib.inset(outline, 0.055)
    lib.skin(p, GREEN, [[(u, v, 0.0) for u, v in low], [(u, v, 0.026) for u, v in outline]], cap=False)
    lib.skin(p, GREEN, [[(u, v, 0.030) for u, v in outline], [(u, v, 0.088) for u, v in high]], cap=False)
    inlay.face(p, GREEN, [Vector((u, v, 0.0)) for u, v in reversed(low)])
    inlay.inlay(p, GREEN, high, lambda u, v: Vector((u, v, 0.088)), [(CREAM, mark) for mark in paw(0.0, -0.01, 0.30)])
    lib.sweep(p, CREAM, [Vector((u, v, 0.028)) for u, v in outline], 0.0100, n=6, closed=True)
    return p


@piece("ScratchingPost")
def scratching_post():
    """A scratching post: a carpeted foot, a post wound with rope, a soft top and a ball that hangs from it."""
    p = Prop("GD_ScratchingPost_01")
    lib.prism(p, "teddy", lib.chamfered(0, 0, 0.190, 0.190, 0.030), 0.0, 0.034, bevel=0.007)
    turns = 20
    profile = []
    for k in range(turns):                                                                # rope: one bulge for each turn
        z = 0.032 + 0.560 * k / turns
        profile += [(z, 0.0400), (z + 0.560 / turns * 0.5, 0.0445)]
    lib.lathe(p, "straw", [*profile, (0.592, 0.0400)], n=10)
    lib.lathe(p, "teddy", [(0.588, 0.082), (0.602, 0.092), (0.628, 0.092), (0.644, 0.078)], n=12)
    with p.part("Ball", pivot=(0.072, -0.016, 0.588), kind="hinge", axis="x", limit=30):
        lib.sweep(p, LINEN, [(0.072, -0.016, 0.592), (0.072, -0.016, 0.470)], 0.0014, n=4)
        shapes.blob(p, RED, (0.072, -0.016, 0.450), (0.024, 0.024, 0.024), n=10, rings=3)
    return p


def bowl(p, x, y, colour, inside, top):
    """A bowl that is wider at its foot, so that it cannot be tipped over, filled up to `top`."""
    lib.lathe(p, colour, [(0.003, 0.094), (0.010, 0.096), (0.052, 0.078), (0.056, 0.074), (0.053, 0.070), (0.022, 0.060)], centre=(x, y), n=16)
    lib.lathe(p, inside, [(0.018, 0.058), (top - 0.004, 0.0665), (top, 0.054)], centre=(x, y), n=16)


@piece("PetBowls")
def pet_bowls():
    """A bowl of water and a bowl of dry food on a mat."""
    p = Prop("GD_PetBowls_01")
    lib.prism(p, "grey_suit", lib.chamfered(0, 0, 0.245, 0.140, 0.030), 0.0, 0.005, bevel=0.002)
    bowl(p, -0.115, 0.0, "tile_blue", "water_blue", 0.044)
    bowl(p, 0.115, 0.0, "tile_blue", "leather_brown", 0.046)
    for k in range(11):                                                                   # kibble on top of the heap, and two that fell out
        a, r = 2.4 * k, 0.014 * k ** 0.5
        at = (0.115 + r * cos(a), r * sin(a), 0.048) if k < 9 else (0.030 - 0.030 * (k - 9), -0.100 - 0.012 * (k - 9), 0.010)
        shapes.blob(p, WEAVE if k % 2 else "rust", at, (0.0085, 0.0085, 0.0055), n=6, rings=1)
    return p


def toy_bone(p, x, y, z, turn, colour):
    """A rubber bone: a bar with two knobs at each end."""
    way, side = Vector((cos(turn), sin(turn), 0)), Vector((-sin(turn), cos(turn), 0))
    here = Vector((x, y, z))
    lib.sweep(p, colour, [here - way * 0.050, here + way * 0.050], 0.0150, n=8)
    for end in (-1, 1):
        for flank in (-1, 1):
            shapes.blob(p, colour, tuple(here + way * 0.058 * end + side * 0.0145 * flank), (0.0210, 0.0210, 0.0190), n=8, rings=3)


@piece("PetToys")
def pet_toys():
    """A ball with a stripe, a rubber bone, a knotted rope and a felt mouse."""
    p = Prop("GD_PetToys_01")
    r = 0.034
    for z0, z1, colour in ((-1.0, -0.26, "apple_green"), (-0.26, 0.26, "label_white"), (0.26, 1.0, "apple_green")):
        zs = [z0 + (z1 - z0) * k / 4 for k in range(5)]
        lib.lathe(p, colour, [(r + r * z, max(0.002, r * (1 - z * z) ** 0.5)) for z in zs], centre=(-0.122, 0.030), n=12)
    toy_bone(p, 0.072, -0.060, 0.0190, 0.35, RED)
    rope = [Vector(q) for q in ((-0.030, 0.070, 0.0130), (0.030, 0.088, 0.0130), (0.090, 0.066, 0.0130), (0.140, 0.080, 0.0130))]
    lib.sweep(p, LINEN, rope, 0.0105, n=8)
    for at, toward in ((rope[0], rope[1]), (rope[-1], rope[-2])):
        out = (at - toward).normalized()
        shapes.blob(p, "book_blue", tuple(at + Vector((0, 0, 0.005))), (0.0190, 0.0190, 0.0180), n=8, rings=3)
        for spread in (-0.5, 0.0, 0.5):
            tip = at + out * 0.046 + Vector((-out.y, out.x, 0)) * 0.046 * spread
            lib.sweep(p, LINEN, [at + out * 0.012, Vector((tip.x, tip.y, 0.0060))], [0.0070, 0.0048], n=5)
    body = [(-0.064, -0.0475), (-0.070, -0.050), (-0.084, -0.056), (-0.110, -0.066), (-0.128, -0.073)]
    lib.sweep(p, "fabric_grey", [Vector((x, y, 0.0150 if k < 4 else 0.0120)) for k, (x, y) in enumerate(body)], [0.0040, 0.0110, 0.0160, 0.0120, 0.0030], n=8)
    for flank in (-1, 1):
        shapes.blob(p, "pink", (-0.108 - 0.004 * flank, -0.0655 + 0.0105 * flank, 0.0270), (0.0030, 0.0075, 0.0075), n=8, rings=3)
        shapes.blob(p, "black", (-0.118 - 0.002 * flank, -0.0695 + 0.0055 * flank, 0.0195), (0.0020, 0.0020, 0.0020), n=6, rings=1)
    lib.sweep(p, RED, [Vector(q) for q in ((-0.074, -0.052, 0.0130), (-0.040, -0.034, 0.0030), (-0.020, -0.040, 0.0030), (0.000, -0.026, 0.0030))], 0.0024, n=5)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
