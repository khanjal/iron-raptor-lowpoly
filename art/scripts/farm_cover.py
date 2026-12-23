"""Cover: clumps of uncut hay, tall weeds and bracken that hide someone crouching, a strip of hay stubble and a light clump of reeds.

Run:  blender --python art/scripts/farm_cover.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. One mesh each, closed solids, everything starting at the ground.
"""

import sys
from math import pi
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_garden_kit as kit
import fresh_lib as lib
import nature_lib as nat
from farm_corn import UP, bearing
from fresh_lib import Prop
from mathutils import Vector

HAY, STRAW, HEADS = "hay", "straw", "tan"
GRASS, PALE_GRASS = "grass", "corn_leaf"
WEED, WEED_DARK, SEED = "corn_green", "leaf_dark", "straw"
FERN, FERN_DARK, FERN_STEM = "corn_green", "leaf_dark", "fabric_brown"
REED, REED_STEM, PLUME = "corn_green", "straw", "fabric_brown"
STUBBLE, GROUND = "straw", "tan_uniform"

PIECES, piece = lib.registry()


def ring_spot(k, count, radius, rng):
    """The k-th of `count` roots spread over a disc, a golden angle apart."""
    angle = k * 2.39996 + rng.uniform(-0.25, 0.25)
    return bearing(angle) * radius * ((k + 0.5) / count) ** 0.5, angle


def sheaf(p, root, angle, height, width, lean, colour):
    """One broad grass blade from the ground: a three-cornered foot and a point, leaning out."""
    root = Vector(root)
    out, side = bearing(angle), bearing(angle + pi / 2) * width / 2
    shell = nat.Shell()
    a, b, c = (shell.vert(q) for q in (root - side, root + side, root + out * width * 0.3))
    end = shell.vert(root + out * lean + UP * height)
    for face in ((a, c, b), (a, b, end), (b, c, end), (c, a, end)):
        shell.face(face, colour)
    shell.commit(p)


def waisted(p, root, angle, shape, colour):
    """One grass blade from a point on the ground, broadest part of the way up: four triangles. `shape` is (height, width, lean,
    the share of the height at which it is broadest)."""
    height, width, lean, waist = shape
    root = Vector(root)
    out, side = bearing(angle), bearing(angle + pi / 2) * width / 2
    middle = root + out * lean * waist * 0.6 + UP * height * waist
    shell = nat.Shell()
    r, a, b, t = (shell.vert(q) for q in (root, middle - side, middle + side + out * width * 0.18, root + out * lean + UP * height))
    for face in ((r, a, b), (t, b, a), (r, t, a), (r, b, t)):
        shell.face(face, colour)
    shell.commit(p)


def grass_clump(p, seed, colours, radius, tall):
    """Tufts of two blades, each from its own spot on the ground, with short blades round the foot and three seed heads."""
    rng = Random(seed)
    spots = [ring_spot(k, 14, radius * 0.74, rng) for k in range(14)]
    for k in range(28):
        at, angle = spots[k // 2]
        shape = (tall * rng.uniform(0.84, 1.0), rng.uniform(0.28, 0.35), rng.uniform(0.02, 0.16), rng.uniform(0.2, 0.42))
        waisted(p, at, angle + pi / 2 * (k % 2) + rng.uniform(-0.6, 0.6), shape, colours[k % len(colours)])
    for k in range(13):
        at, angle = spots[13 - k]
        shape = (tall * rng.uniform(0.24, 0.52), rng.uniform(0.22, 0.3), rng.uniform(0.08, 0.22), rng.uniform(0.25, 0.45))
        waisted(p, at, angle + rng.uniform(-1.2, 1.2), shape, colours[(k + 1) % len(colours)])
    for k in range(3):
        at, angle = ring_spot(k, 3, radius * 0.6, rng)
        low = at + bearing(angle) * 0.08 + UP * tall * rng.uniform(0.82, 0.86)
        kit.bar(p, at, low, 0.008, colours[0])
        kit.tip(p, low - UP * 0.03, low + bearing(angle) * 0.04 + UP * rng.uniform(0.14, 0.2), 0.05, HEADS)


@piece("CoverGrass_01")
def hay_clump():
    p = Prop("NT_CoverGrass_01")
    p.post = kit.centre
    grass_clump(p, 6101, (HAY, STRAW, HAY), 0.62, 1.24)
    return p


@piece("CoverGrass_02")
def meadow_clump():
    p = Prop("NT_CoverGrass_02")
    p.post = kit.centre
    grass_clump(p, 6102, (GRASS, PALE_GRASS, GRASS), 0.6, 1.23)
    return p


def weed_stem(p, root, top, head, rng):
    """A rank stem standing out of the thicket with two leaves and a seed head or a top leaf."""
    kit.bar(p, root, top, 0.015, WEED_DARK)
    turn = rng.uniform(0, 2 * pi)
    for k, share in enumerate((0.58, 0.8)):
        at = root.lerp(top, share)
        angle = turn + 2.6 * k
        long = rng.uniform(0.2, 0.28)
        kit.tip(p, at, at + bearing(angle) * long + UP * rng.uniform(0.04, 0.16), 0.17, WEED, cup=0.35)
    if head:
        kit.tip(p, top - UP * 0.04, top + UP * 0.17, 0.11, SEED, cup=0.5)
    else:
        kit.tip(p, top - UP * 0.04, top + bearing(turn) * 0.1 + UP * 0.13, 0.14, WEED, cup=0.4)


def weeds(p, seed, stems, radius, tall):
    """Stems with seed heads over a thicket of broad upright leaves and big docks leaning out of it."""
    rng = Random(seed)
    for k in range(stems):
        at, angle = ring_spot(k, stems, radius * 0.66, rng)
        top = at + bearing(angle) * rng.uniform(0.04, 0.14) + UP * tall * rng.uniform(0.82, 0.94)
        weed_stem(p, at, top, k % 2 == 0, rng)
    docks = (200 - 20 * stems) // 4
    for k in range(docks):
        at, angle = ring_spot(k, docks, radius * 0.7, rng)
        high = tall * (0.42 + 0.52 * ((k * 7) % docks) / (docks - 1))
        end = at + bearing(angle + rng.uniform(-0.6, 0.6)) * rng.uniform(0.08, 0.26) + UP * high
        kit.tip(p, at, end, rng.uniform(0.42, 0.54), WEED_DARK if k % 2 else WEED, cup=0.3, roll=rng.uniform(-0.9, 0.9))


@piece("CoverWeeds_01")
def corner_weeds():
    p = Prop("NT_CoverWeeds_01")
    p.post = kit.centre
    weeds(p, 6201, 2, 0.52, 1.24)
    return p


@piece("CoverWeeds_02")
def rank_weeds():
    p = Prop("NT_CoverWeeds_02")
    p.post = kit.centre
    weeds(p, 6202, 2, 0.6, 1.24)
    return p


def tent(p, peak, end, half, droop, colour):
    """A triangular spread of leaflets as one closed solid: its wide corners hang below the rib from `peak` to `end`."""
    peak, end = Vector(peak), Vector(end)
    side = (end - peak).cross(UP).normalized() * half
    near = peak.lerp(end, 0.2) - UP * droop
    shell = nat.Shell()
    a, b, c, d = (shell.vert(q) for q in (peak, near - side, near + side, end))
    for face in ((a, b, c), (d, c, b), (a, d, b), (a, c, d)):
        shell.face(face, colour)
    shell.commit(p)


def frond(p, root, angle, reach, high, colour, rng):
    """A bracken frond: a stem up to an arching run of three leaflet spreads, each smaller, so that its edges are notched."""
    root = Vector(root)
    out = bearing(angle)
    bend = root + out * reach * 0.16 + UP * high
    kit.bar(p, root + UP * 0.001, bend, 0.015, FERN_STEM)
    here = bend - out * 0.14
    for k, (half, share) in enumerate(((0.3, 0.42), (0.23, 0.32), (0.14, 0.3))):
        step = out * reach * share
        there = here + step + UP * (0.05 - 0.09 * k + rng.uniform(-0.03, 0.03))
        tent(p, here - out * 0.07, there + out * 0.07, half * rng.uniform(0.9, 1.1), 0.27 - 0.06 * k, colour)
        here = there


def bracken(p, seed, radius, tall):
    rng = Random(seed)
    for k in range(9):
        at, angle = ring_spot(k, 9, radius * 0.4, rng)
        high = tall * (0.3 + 0.68 * ((k * 4) % 9) / 8)
        frond(p, at, angle + rng.uniform(-0.3, 0.3), radius * rng.uniform(0.75, 0.95), high, FERN if k % 3 else FERN_DARK, rng)
    for k in range(5):
        at, angle = ring_spot(k, 5, radius * 0.5, rng)
        sheaf(p, at, angle, tall * rng.uniform(0.68, 0.92), 0.39, 0.12, FERN_DARK)


@piece("CoverBracken_01")
def bracken_tall():
    p = Prop("NT_CoverBracken_01")
    p.post = kit.centre
    bracken(p, 6301, 0.6, 1.22)
    return p


@piece("CoverBracken_02")
def bracken_wide():
    p = Prop("NT_CoverBracken_02")
    p.post = kit.centre
    bracken(p, 6302, 0.62, 1.18)
    return p


@piece("HayStubble_01")
def stubble():
    """Cut stalks in rows on a flat strip of straw-littered ground, 4 m long and 1 m wide."""
    p = Prop("NT_HayStubble_01")
    rng = Random(6501)
    lib.prism(p, GROUND, [(-2.0, -0.5), (2.0, -0.5), (2.0, 0.5), (-2.0, 0.5)], 0.0, 0.012)
    for row in range(3):
        for k in range(15):
            x = -1.87 + 0.267 * k + rng.uniform(-0.04, 0.04)
            y = -0.32 + 0.32 * row + rng.uniform(-0.04, 0.04)
            sheaf(p, (x, y, 0.006), pi / 2 + rng.uniform(-0.4, 0.4), rng.uniform(0.12, 0.18), 0.24, rng.uniform(0.02, 0.06), STUBBLE)
    return p


@piece("ReedsLight_01")
def reeds():
    """About 2 m of reeds for planting in numbers: thin stems, a leaf or two on each and drooping plumes."""
    p = Prop("NT_ReedsLight_01")
    p.post = kit.centre
    rng = Random(6601)
    roots = []
    for k in range(14):
        at, angle = ring_spot(k, 14, 0.42, rng)
        roots.append(at)
        top = at + bearing(angle) * rng.uniform(0.05, 0.28) + UP * rng.uniform(1.45, 1.9)
        kit.bar(p, at + UP * 0.001, top, 0.012, REED_STEM, thin=0.6)
        for j in range(2 if k < 8 else 1):
            root = at.lerp(top, 0.2 + 0.28 * j + rng.uniform(-0.05, 0.05))
            kit.blade(p, root, angle + 2.6 * j + rng.uniform(-0.4, 0.4), (rng.uniform(0.3, 0.45), 0.055, 0.34, 0.14), REED)
        if k % 3 != 2:
            kit.tip(p, top - UP * 0.03, top + bearing(angle) * 0.09 + UP * rng.uniform(0.14, 0.2), 0.07, PLUME, cup=0.5)
        else:
            kit.tip(p, top - UP * 0.04, top + UP * 0.2, 0.035, REED)
    for k in range(16):
        angle = k * 2.1 + rng.uniform(-0.3, 0.3)
        at = roots[k % len(roots)] + bearing(angle) * 0.004
        sheaf(p, at, angle, rng.uniform(0.4, 0.95), 0.07, rng.uniform(0.08, 0.24), REED)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
