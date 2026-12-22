"""Shadow Entity devices (AD_Shadow*): jagged black thorns, broken-mirror plates and one bright slit that does the work.

Run:  blender --python art/scripts/alien_dev_shadow.py
Sizes and parts are in docs/assets/briefs/alien-devices.md. Front is -Y, floor pieces stand on z = 0.
Near black all over, so every plane of a thorn or a shard takes the next of four dark tones and the facets read.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

DARK, BLACK, EDGE, SHEEN, LIGHT = "shadow", "black", "alien_dark", "metal_dark", "glow_white"
THORN = (DARK, EDGE, BLACK)
MIRROR = (SHEEN, DARK, EDGE, BLACK, EDGE)

PIECES, piece = kit.lib.registry()


# ---- shapes the family shares ------------------------------------------------------------------------------------------------------

def _thorn(p, points, radius, n=4, tones=THORN, turn=0.4):
    """A jagged thorn along `points`: thick at the root, a point at the end, each side of it a different dark."""
    pts = [Vector(q) for q in points]
    last = len(pts) - 1
    rings = []
    for i, here in enumerate(pts):
        way = pts[min(i + 1, last)] - pts[max(i - 1, 0)]
        wide = radius * (1.0 - 0.88 * (i / last) ** 1.2)
        rings.append(kit.ring_at(here, way, wide, n, phase=turn + 0.35 * i))
    colours = [[tones[(k + segment) % len(tones)] for k in range(n)] for segment in range(last)]
    shell = kit.nat.Shell()
    made = [[shell.vert((pt.x, pt.y, max(pt.z, 0.0))) for pt in ring] for ring in rings]     # a root on the floor stands flat
    for segment, (a, b) in enumerate(zip(made, made[1:])):
        for k in range(n):
            shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), colours[segment][k])
    shell.face(made[0], tones[0])
    shell.face(made[-1], tones[0])
    shell.commit(p)


def _shard(p, origin, u, v, outline, depth, tones=MIRROR, peak=(0.0, 0.0), shift=0):
    """A broken plate: the `outline` in the (u, v) plane at `origin`, ridged to `depth` before and behind `peak`, every facet the
    next dark tone."""
    origin, u, v = Vector(origin), Vector(u).normalized(), Vector(v).normalized()
    out = u.cross(v)
    shell = kit.nat.Shell()
    rim = [shell.vert(origin + u * a + v * b) for a, b in outline]
    mid = origin + u * peak[0] + v * peak[1]
    front, back = shell.vert(mid + out * depth), shell.vert(mid - out * depth)
    n = len(rim)
    for k in range(n):
        shell.face((rim[k], rim[(k + 1) % n], front), tones[(k + shift) % len(tones)])
        shell.face((rim[k], rim[(k + 1) % n], back), tones[(k + shift + 2) % len(tones)])
    shell.commit(p)


def _slit(p, centre, long, wide, deep, up=(0.0, 0.0, 1.0), out=(0.0, -1.0, 0.0)):
    """The slit of light: a thin pointed blade standing `deep` out of the face it is set in, both ways."""
    up, out = Vector(up).normalized(), Vector(out).normalized()
    u = up.cross(out).normalized()
    centre = Vector(centre)
    shell = kit.nat.Shell()
    ends = [shell.vert(centre + up * long / 2), shell.vert(centre - up * long / 2)]
    ridge = [shell.vert(centre + u * wide / 2), shell.vert(centre + out * deep), shell.vert(centre - u * wide / 2),
             shell.vert(centre - out * deep)]
    for end in ends:
        for k in range(4):
            shell.face((ridge[k], ridge[(k + 1) % 4], end), LIGHT)
    shell.commit(p)


# ---- dark lantern ------------------------------------------------------------------------------------------------------------------

def _lantern_foot(p):
    """Three hooked thorns it stands on and the jagged collar over them."""
    for k in range(3):
        a = radians(-90 + 120 * k + 12)
        out = Vector((cos(a), sin(a), 0.0))
        path = [out * 0.03 + Vector((0, 0, 0.11)), out * 0.1 + Vector((0, 0, 0.1)), out * 0.125 + Vector((0, 0, 0.04)),
                out * 0.135]
        _thorn(p, path, 0.034)
    kit.turned(p, [(0.07, 0.04), (0.1, 0.092), (0.125, 0.08), (0.14, 0.05)], [EDGE, SHEEN, DARK], n=7, caps=(BLACK, DARK))


def _lantern_cage(p):
    """Five uneven thorns from the foot collar up round the shard into the head, each with a barb."""
    for k, (bulge, spur) in enumerate(((0.122, 0.045), (0.1, 0.028), (0.13, 0.05), (0.11, 0.035), (0.118, 0.028))):
        a = radians(-54 + 72 * k)
        out = Vector((cos(a), sin(a), 0.0))
        side = Vector((-out.y, out.x, 0.0))
        path = [out * 0.075 + Vector((0, 0, 0.115)), out * bulge + side * 0.012 + Vector((0, 0, 0.2)),
                out * (bulge * 0.9) - side * 0.014 + Vector((0, 0, 0.31)), out * 0.03 + Vector((0, 0, 0.41))]
        kit.sweep(p, (SHEEN, EDGE)[k % 2], path, (0.016, 0.013, 0.012, 0.011), n=4)
        _thorn(p, [path[1], path[1] + out * spur * 0.6 + Vector((0, 0, 0.015)), path[1] + out * spur + Vector((0, 0, 0.065))], 0.015)


@piece("Lantern01")
def lantern():
    """Dark lantern, 0.30 x 0.30 x 0.60. Three hooked thorn feet; jagged collar; black shard 0.26 tall with a white slit on two faces; five
    uneven cage thorns with barbs; head with a spike; a hooked bail with a hand grip on two pins that swings."""
    p = kit.Prop("AD_ShadowLantern_01")
    _lantern_foot(p)
    outline = [(0.0, -0.13), (0.058, -0.045), (0.043, 0.035), (0.066, 0.075), (0.008, 0.15), (-0.032, 0.075), (-0.062, 0.02),
               (-0.044, -0.06)]
    _shard(p, (0.0, 0.0, 0.26), (1, 0, 0), (0, 0, 1), outline, 0.044, tones=(BLACK, DARK, EDGE))
    _slit(p, (0.0, 0.0, 0.265), 0.22, 0.032, 0.055)
    _lantern_cage(p)
    kit.turned(p, [(0.39, 0.035), (0.405, 0.062), (0.43, 0.045), (0.45, 0.02)], [EDGE, SHEEN, DARK], n=7, caps=(BLACK, DARK))
    _thorn(p, [(0.0, 0.0, 0.44), (0.012, 0.0, 0.48), (-0.004, 0.0, 0.515)], 0.018)
    pivot = (0.0, 0.0, 0.42)
    for side in (-1, 1):
        kit.disc(p, SHEEN, (side * 0.066, 0.0, 0.42), 0.012, 0.036, axis=(1, 0, 0), n=8)
    with p.part("Bail", pivot=pivot, kind="hinge", axis="x", limit=65):
        half = [(0.077, 0.42), (0.11, 0.47), (0.09, 0.54), (0.052, 0.58)]
        path = [(-x, 0.0, z) for x, z in half] + [(0.0, 0.0, 0.58)] + [(x, 0.0, z) for x, z in half[::-1]]
        kit.sweep(p, EDGE, path, 0.0105, n=5)
        kit.sweep(p, SHEEN, [(-0.058, 0.0, 0.58), (0.058, 0.0, 0.58)], 0.0175, n=8)
        for side in (-1, 1):
            _thorn(p, [(side * 0.105, 0.0, 0.472), (side * 0.14, 0.0, 0.49), (side * 0.146, 0.0, 0.535)], 0.012)
    kit.lamp(p, "Slit", (0.0, -0.07, 0.27), flicker=True)
    return p


# ---- rest coffin -------------------------------------------------------------------------------------------------------------------

OUTER = [(-0.35, 0.14), (0.24, 0.14), (0.37, 1.02), (0.42, 1.5), (0.3, 1.82), (0.15, 2.02), (0.0, 1.94), (-0.18, 2.07),
         (-0.33, 1.74), (-0.4, 1.46)]
INNER = [(-0.28, 0.22), (0.18, 0.22), (0.29, 1.03), (0.33, 1.47), (0.23, 1.74), (0.11, 1.9), (0.0, 1.83), (-0.14, 1.92),
         (-0.25, 1.68), (-0.31, 1.44)]
LID = [(-0.36, 0.17), (0.23, 0.15), (0.36, 1.02), (0.4, 1.5), (0.27, 1.81), (0.13, 1.99), (0.0, 1.9), (-0.17, 2.03),
       (-0.31, 1.73), (-0.385, 1.46)]
MOUTH, BACK = -0.12, 0.2
HINGE_X = -0.415


def _casing(p):
    """The hollow case: the wall round the mouth, the black back with its ridge, a dark headrest and footboard inside."""
    kit.lib.frame(p, EDGE, OUTER, INNER, MOUTH, BACK, bevel=0.022, plane="y")
    kit.prism(p, BLACK, INNER, BACK - 0.05, BACK - 0.012, plane="y")
    _shard(p, (0.0, BACK - 0.015, 1.1), (1, 0, 0), (0, 0, 1),
           [(0.0, -0.85), (0.2, -0.05), (0.27, 0.42), (0.06, 0.78), (-0.2, 0.62), (-0.26, 0.36), (-0.14, -0.2)], 0.1,
           tones=(DARK, BLACK, SHEEN, BLACK), peak=(0.0, 0.15))
    for side, z in ((-1, 1.62), (1, 1.62), (-1, 0.7), (1, 0.7)):
        _thorn(p, [(side * (0.3 if z > 1 else 0.28), 0.12, z), (side * 0.18, 0.05, z + 0.03), (side * 0.12, -0.01, z + 0.09)], 0.035)
    _shard(p, (0.0, 0.245, 1.2), (-1, 0, 0), (0, 0, 1),
           [(0.0, -0.78), (0.22, -0.1), (0.3, 0.4), (0.05, 0.72), (-0.27, 0.42), (-0.18, -0.15)], 0.075, peak=(0.03, 0.1), shift=1)
    _slit(p, (-0.03, 0.315, 1.3), 0.6, 0.03, 0.02, up=(0.08, 0.0, 1.0), out=(0.0, 1.0, 0.0))


def _coffin_thorns(p):
    """The thorns it stands on and the crown of thorns over its head, all behind the lid's swing."""
    for side in (-1, 1):
        x = side * 0.22
        _thorn(p, [(x * 0.7, 0.0, 0.2), (side * 0.36, -0.1, 0.09), (side * 0.42, -0.23, 0.0)], 0.07)
        _thorn(p, [(x * 0.6, 0.12, 0.26), (side * 0.33, 0.37, 0.17), (side * 0.38, 0.52, 0.0)], 0.075)
        _thorn(p, [(side * 0.25, 0.12, 0.55), (side * 0.43, 0.17, 0.42), (side * 0.47, 0.22, 0.2), (side * 0.45, 0.26, 0.04)], 0.045)
    for points, radius in (
            (((0.13, 0.08, 1.9), (0.21, 0.1, 2.06), (0.17, 0.09, 2.21)), 0.06),
            (((-0.15, 0.08, 1.95), (-0.12, 0.11, 2.14), (-0.21, 0.1, 2.32)), 0.065),
            (((-0.29, 0.07, 1.72), (-0.43, 0.09, 1.86), (-0.42, 0.08, 2.08)), 0.055),
            (((0.3, 0.08, 1.71), (0.43, 0.09, 1.79), (0.47, 0.07, 1.97)), 0.05),
            (((0.01, 0.15, 1.85), (0.03, 0.26, 2.0), (-0.03, 0.29, 2.16)), 0.05),
            (((0.35, 0.1, 1.2), (0.45, 0.12, 1.28), (0.47, 0.11, 1.47)), 0.042)):
        _thorn(p, points, radius)


def _flanks(p):
    """Each side of the case: two broken plates standing off the wall, a slit in the larger one and thorns that reach back."""
    for side in (-1, 1):
        x = side * (0.395 if side < 0 else 0.4)
        big = [(-0.14, -0.55), (0.14, -0.3), (0.07, 0.46), (-0.04, 0.24), (-0.17, 0.3), (-0.09, -0.1)]
        _shard(p, (x, 0.07, 1.27), (0, side, 0), (0, 0, 1), big, 0.05, shift=side + 1)
        _slit(p, (x + side * 0.045, 0.07, 1.22), 0.46, 0.035, 0.022, up=(0, 0.06, 1), out=(side, 0, 0))
        low = -0.35 if side < 0 else 0.3
        _shard(p, (low, 0.07, 0.56), (0, side, 0), (0, 0, 1), [(-0.12, -0.36), (0.14, -0.08), (0.02, 0.36), (-0.14, 0.05)], 0.06,
               shift=side + 3)
        _thorn(p, [(side * 0.3, 0.14, 0.95), (side * 0.43, 0.25, 1.02), (side * 0.45, 0.39, 0.93)], 0.045)
        _thorn(p, [(side * 0.33, 0.14, 1.55), (side * 0.43, 0.24, 1.66), (side * 0.44, 0.36, 1.86)], 0.04)


def _lid(p):
    """The lid: a black board in the outline of the case, seven broken plates over it and the slit down the middle."""
    hinge = (HINGE_X, MOUTH - 0.03, 1.0)
    for z in (0.5, 1.4):
        for offset in (-0.085, 0.085):
            kit.disc(p, SHEEN, (HINGE_X, hinge[1], z + offset), 0.024, 0.06, n=8)
            low, high = z + offset - 0.025, z + offset + 0.025
            kit.chip(p, SHEEN, (HINGE_X - 0.008, hinge[1], low), (HINGE_X + 0.022, MOUTH + 0.02, high), 0.006)
            kit.chip(p, SHEEN, (HINGE_X, MOUTH, low + 0.004), (-0.34 - 0.03 * (z > 1), MOUTH + 0.034, high - 0.004), 0.006)
    with p.part("Lid", pivot=hinge, kind="hinge", axis="z", limit=-105):
        kit.prism(p, DARK, LID, MOUTH - 0.045, MOUTH - kit.SEAT, plane="y")
        for z in (0.5, 1.4):
            kit.disc(p, EDGE, (HINGE_X, hinge[1], z), 0.022, 0.11 + 2 * kit.SEAT, n=8)
            kit.chip(p, EDGE, (HINGE_X, hinge[1] - 0.016, z - 0.035), (-0.31, hinge[1] + 0.006, z + 0.035), 0.006)
        front = MOUTH - 0.052
        plates = (
            ([(-0.3, 0.2), (0.0, 0.19), (-0.08, 0.55), (-0.33, 0.88)], 0.034),
            ([(0.04, 0.18), (0.21, 0.17), (0.3, 0.8), (0.06, 0.62)], 0.028),
            ([(-0.32, 0.98), (-0.07, 0.66), (-0.05, 1.2), (-0.36, 1.45)], 0.04),
            ([(0.06, 0.73), (0.32, 0.92), (0.37, 1.42), (0.07, 1.14)], 0.036),
            ([(-0.34, 1.53), (-0.05, 1.3), (-0.06, 1.82), (-0.18, 1.98), (-0.29, 1.72)], 0.042),
            ([(0.06, 1.23), (0.36, 1.52), (0.25, 1.78), (0.08, 1.66)], 0.032),
            ([(0.06, 1.74), (0.23, 1.84), (0.13, 1.95), (0.01, 1.87)], 0.024),
        )
        for i, (outline, depth) in enumerate(plates):
            peak = (sum(x for x, _ in outline) / len(outline), sum(z for _, z in outline) / len(outline))
            _shard(p, (0.0, front, 0.0), (1, 0, 0), (0, 0, 1), outline, depth, peak=peak, shift=i)
        _slit(p, (0.005, front - 0.005, 1.14), 1.34, 0.05, 0.022, up=(0.02, 0.0, 1.0))


@piece("Coffin01")
def coffin():
    """Rest coffin, 0.90 x 0.80 x 2.30. Jagged case 0.82 wide from z 0.14 to 2.07, mouth at y -0.12, back at 0.2 with a ridged plate and a
    slit; six foot thorns; crown of thorns to z 2.3; inside black with a ridge and four restraining thorns; the lid of broken plates on two
    hinges at its left edge, with the slit of light."""
    p = kit.Prop("AD_ShadowCoffin_01")
    _casing(p)
    _coffin_thorns(p)
    _flanks(p)
    _lid(p)
    kit.lamp(p, "Slit", (0.0, -0.22, 1.2))
    return p


# ---- broken-mirror console ---------------------------------------------------------------------------------------------------------

def _console_legs(p):
    """Four thorn legs, knees out, and the hooks that run up off them."""
    for side in (-1, 1):
        for y, knee_y in ((-0.14, -0.29), (0.14, 0.29)):
            foot = (side * 0.5, knee_y * 1.05, 0.0)
            _thorn(p, [(side * 0.17, y, 0.84), (side * 0.42, knee_y, 0.62), (side * 0.3, knee_y * 0.8, 0.3), foot], 0.075)
            _thorn(p, [(side * 0.41, knee_y, 0.62), (side * 0.53, knee_y * 1.1, 0.7), (side * 0.55, knee_y * 1.05, 0.86)], 0.035)
    _thorn(p, [(0.02, 0.06, 0.84), (-0.05, 0.12, 0.5), (0.04, 0.1, 0.24), (-0.02, 0.2, 0.0)], 0.06)


def _desk(p):
    """The wedge of a desk, its black glass with the slit a hand is laid beside, and two small slits."""
    top = [(-0.47, -0.2), (-0.2, -0.33), (0.12, -0.27), (0.45, -0.31), (0.5, 0.06), (0.24, 0.24), (-0.3, 0.22), (-0.52, 0.08)]
    kit.prism(p, EDGE, top, 0.82, 0.92, bevel=0.028)
    _shard(p, (0.0, 0.0, 0.82), (1, 0, 0), (0, 1, 0), [(x * 0.86, y * 0.86) for x, y in top], 0.13, tones=(BLACK, DARK))
    pad = [(-0.3, -0.21), (0.02, -0.19), (0.24, -0.24), (0.3, 0.0), (0.08, 0.09), (-0.25, 0.06)]
    kit.slab(p, SHEEN, (0.0, 0.0, 0.928), (1, 0, 0), (0, 1, 0), pad,
             [(BLACK, [(x * 0.82, y * 0.8 - 0.012) for x, y in pad])], depth=0.014)
    _slit(p, (0.0, -0.08, 0.93), 0.25, 0.032, 0.014, up=(0.25, 1.0, 0.0), out=(0.0, 0.0, 1.0))
    for x, y, turn in ((-0.38, -0.08, 0.7), (0.39, -0.12, -0.5)):
        _slit(p, (x, y, 0.92), 0.12, 0.02, 0.012, up=(turn, 1.0, 0.0), out=(0.0, 0.0, 1.0))


def _mirrors(p):
    """Seven broken plates fanned behind the desk, each at its own tilt, held by a thorn; three of them hold a slit."""
    plates = (
        ((-0.39, 0.12, 1.11), 0.3, -0.12, [(-0.1, -0.22), (0.09, -0.16), (0.07, 0.11), (-0.13, 0.27)], False),
        ((-0.23, 0.2, 1.2), 0.12, 0.1, [(-0.08, -0.3), (0.11, -0.24), (0.12, 0.16), (-0.03, 0.29), (-0.1, 0.05)], True),
        ((-0.05, 0.14, 1.12), -0.08, -0.2, [(-0.09, -0.21), (0.11, -0.2), (0.04, 0.17)], False),
        ((0.05, 0.23, 1.23), 0.0, 0.04, [(-0.11, -0.27), (0.1, -0.3), (0.13, 0.11), (0.02, 0.27), (-0.12, 0.17)], True),
        ((0.22, 0.14, 1.12), -0.15, 0.16, [(-0.11, -0.2), (0.08, -0.22), (0.11, 0.21), (-0.02, 0.1)], False),
        ((0.38, 0.17, 1.16), -0.34, -0.05, [(-0.08, -0.26), (0.11, -0.18), (0.12, 0.2), (-0.09, 0.28), (-0.11, 0.0)], True),
        ((0.47, 0.07, 1.02), -0.55, 0.22, [(-0.07, -0.13), (0.07, -0.11), (0.04, 0.18)], False),
    )
    for i, (centre, yaw, roll, outline, lit) in enumerate(plates):
        u = Vector((cos(yaw), sin(yaw), 0.0))
        up = Vector((0.0, 0.14 + 0.05 * (i % 3), 1.0)).normalized()
        along = u * cos(roll) + up * sin(roll)
        rise = up * cos(roll) - u * sin(roll)
        _shard(p, centre, along, rise, outline, 0.028, shift=i)
        middle = Vector(centre)
        _thorn(p, [(centre[0] * 0.6, 0.1, 0.89), (centre[0] * 0.9, centre[1] + 0.01, 0.96), middle + Vector((0, 0.006, 0.02))], 0.033)
        if lit:
            _slit(p, middle + along.cross(rise) * 0.006, 0.3, 0.032, 0.03, up=rise, out=along.cross(rise))
    for base, tip in (((-0.45, 0.1), (-0.54, 0.17, 1.42)), ((0.16, 0.19), (0.2, 0.3, 1.5)), ((0.45, 0.08), (0.56, 0.12, 1.3))):
        root = Vector((base[0], base[1], 0.89))
        _thorn(p, [root, root.lerp(Vector(tip), 0.55) + Vector((0.04, 0.02, 0.0)), Vector(tip)], 0.038)


@piece("Console01")
def console():
    """Broken-mirror console, 1.10 x 0.70 x 1.50. Five thorn legs; wedge desk at z 0.92 with a black ridged belly, a glass pad and slits;
    seven mirror plates at different tilts behind it on thorns, three with slits; three tall thorns."""
    p = kit.Prop("AD_ShadowConsole_01")
    _console_legs(p)
    _desk(p)
    _mirrors(p)
    kit.lamp(p, "Slits", (0.013, -0.082, 0.959))
    return p


# ---- thorn gateway -----------------------------------------------------------------------------------------------------------------

# one side of the gate: thorns as (x, y, z) from root to tip, x measured out from the middle; negative x has crossed over
BUNDLE = (
    (0.13, ((0.82, 0.0, 0.0), (0.72, 0.03, 0.7), (0.8, -0.02, 1.45), (0.66, 0.01, 2.2), (0.3, -0.04, 2.8), (-0.3, -0.06, 3.3))),
    (0.1, ((1.03, -0.2, 0.0), (0.88, -0.1, 0.55), (0.69, -0.14, 1.25), (0.74, -0.09, 2.0), (0.52, -0.12, 2.6), (0.12, -0.14, 2.98))),
    (0.1, ((1.0, 0.24, 0.0), (0.91, 0.14, 0.8), (0.7, 0.13, 1.6), (0.73, 0.1, 2.3), (0.38, 0.12, 2.66), (-0.14, 0.14, 2.78))),
    (0.07, ((1.2, 0.04, 0.0), (0.98, 0.05, 0.45), (1.02, 0.02, 1.3), (0.88, 0.03, 1.9), (1.04, 0.0, 2.48))),
    (0.06, ((0.66, -0.3, 0.0), (0.76, -0.22, 0.5), (0.66, -0.18, 0.95), (0.84, -0.2, 1.35))),
    (0.06, ((0.68, 0.32, 0.0), (0.82, 0.25, 0.45), (0.7, 0.2, 1.0), (0.93, 0.21, 1.62))),
)
SPURS = (
    ((0.77, 0.0, 1.1), (1.02, -0.04, 1.3), (1.08, -0.03, 1.66)),
    ((0.75, -0.05, 1.8), (0.99, -0.1, 2.02), (1.27, -0.08, 2.1)),
    ((0.7, 0.01, 2.15), (0.95, 0.06, 2.45), (0.96, 0.05, 2.9)),
    ((0.46, -0.04, 2.65), (0.55, -0.02, 2.98), (0.44, -0.03, 3.24)),
    ((0.9, 0.1, 0.8), (1.16, 0.15, 0.93), (1.3, 0.13, 1.25)),
)


# the gateway's sheet as (x, z); it drops by its own height, to lie wholly under the sill
SHEET = [(-0.55, 0.0), (0.55, 0.0), (0.55, 2.24), (0.16, 2.4), (0.0, 2.56), (-0.2, 2.38), (-0.55, 2.24)]
SHEET_DROP = max(z for _, z in SHEET)


def _gate_side(p, side):
    """One side of the gate: its bundle of thorns, the spurs and a broken plate with a slit on each face of the foot."""
    lift = 0.0 if side < 0 else -0.045
    for i, (radius, path) in enumerate(BUNDLE):
        points = [(side * x, side * y, z + (lift if z > 2.4 else 0.0)) for x, y, z in path]
        _thorn(p, points, radius, turn=0.3 * i)
    for i, path in enumerate(SPURS):
        _thorn(p, [(side * x, side * y, z + (lift if z > 2.4 else 0.0)) for x, y, z in path], 0.052 - 0.003 * i)
    for face in (-1, 1):
        foot = [(-0.14, -0.3), (0.13, -0.24), (0.07, 0.2), (-0.04, 0.42), (-0.12, 0.05)]
        _shard(p, (side * 0.9, face * 0.17, 0.33), (-face, 0, 0), (0, 0, 1), foot, 0.09, shift=2 if face > 0 else 0)
        _slit(p, (side * 0.9, face * 0.255, 0.36), 0.36, 0.035, 0.02, up=(side * -0.12, 0.0, 1.0), out=(0.0, face, 0.0))


@piece("Gate01")
def gate():
    """Thorn gateway, 2.60 x 0.70 x 3.30, opening 1.20 x 2.40. Two bundles of six uneven thorns from x +-0.66..1.2, spread 0.62 deep, that
    cross over the top; five spurs a side; a broken mirror plate at each foot and one at the crossing with a slit; a slotted sill parted in
    the middle; a pale
    sheet with one white slit that drops into the slot."""
    p = kit.Prop("AD_ShadowGate_01")
    for side in (-1, 1):
        _gate_side(p, side)
    crown = [(-0.22, 0.0), (-0.05, -0.2), (0.07, -0.09), (0.24, 0.05), (0.04, 0.4), (-0.07, 0.14)]
    _shard(p, (0.0, 0.0, 2.8), (1, 0, 0), (0, 0, 1), crown, 0.15)
    for face in (-1, 1):
        _slit(p, (0.0, face * 0.135, 2.82), 0.46, 0.055, 0.04, out=(0.0, face, 0.0))
    for low, high in ((-0.13, -0.005 + kit.SEAT), (0.005 - kit.SEAT, 0.13)):
        for x0, x1, lean in ((-0.78, -0.04, 0.06), (0.04, 0.74, 0.04)):       # parted where the thicker slit drops through
            outline = [(x0, low), (x1, low), (x1 + (lean if x1 > 0 else 0.0), high), (x0 + (lean if x0 < 0 else 0.0), high)]
            kit.prism(p, EDGE, outline, 0.001, 0.045, bevel=0.012)
    with p.part("Field", pivot=(0.0, 0.0, 1.2), kind="slide", axis="z", limit=-SHEET_DROP):
        kit.light_sheet(p, SHEET, 0.0, colour="clear_white")
        _slit(p, (0.0, 0.0, 1.27), 2.0, 0.055, 0.012)
    kit.lamp(p, "Field", (0.0, -0.035, 1.3))
    p.emit("sound", "Hum", pos=(0.0, 0.0, 1.2), event="gate_hum", loop=True, loudness=0.3, when="on")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
