"""The alien races that walk on many or bent legs: Insectoid and Crawler."""

from math import cos, radians, sin

from mathutils import Vector

from alien_shapes import ball, path, spike, stack
import props_lib


def _limb(p, colour, joint, points, radii, n=6):
    """A limb: tapered bones between the points with a knuckle at each inner joint."""
    for i in range(len(points) - 1):
        path(p, colour, points[i:i + 2], radii[i:i + 2], n=n)
    for i in range(1, len(points) - 1):
        ball(p, joint, points[i], radii[i] * 1.25, n=6, rings=3)


def _blade(p, a, b, teeth, reach, colour="horn_cream"):
    a, b = Vector(a), Vector(b)
    for k in range(teeth):
        t = (k + 0.7) / (teeth + 0.4)
        base = a.lerp(b, t)
        spike(p, colour, base, base + Vector(reach), 0.022)


def _insect_legs(p, hip_z, spread, shell, joint, thick=1.0):
    for s in (-1, 1):
        pts = ((s * 0.14, 0.12, hip_z), (s * spread, -0.22, hip_z * 0.62), (s * (spread - 0.02), 0.24, 0.27), (s * spread, 0.02, 0.05))
        _limb(p, shell, joint, pts, (0.09 * thick, 0.06 * thick, 0.042 * thick, 0.035 * thick))
        for dx in (-0.07, 0.07):
            spike(p, "horn_cream", pts[3], (s * spread + dx, -0.2, 0.012), 0.032)


def _insect_head(p, c, width, shell, horns=0, antennae=1.0):
    x, y, z = c
    stack(p, shell, [(z - 0.17, 0, y - 0.05, 0.03, 0.03), (z - 0.04, 0, y, width * 0.34, 0.09), (z + 0.08, 0, y, width * 0.62, 0.1), (z + 0.15, 0, y + 0.02, width * 0.3, 0.07)], n=6)
    for s in (-1, 1):
        ball(p, "paint_yellow", (s * width * 0.56, y - 0.04, z + 0.07), 0.078, n=8, squash=1.2)
        ball(p, "black", (s * width * 0.62, y - 0.1, z + 0.075), 0.028, n=6, rings=3)
        path(p, "horn_cream", ((s * 0.05, y - 0.08, z - 0.08), (s * 0.085, y - 0.17, z - 0.17), (s * 0.015, y - 0.19, z - 0.23)), (0.028, 0.02, 0.004), n=4)
        path(p, "rust", ((s * 0.04, y - 0.05, z + 0.14), (s * 0.13, y - 0.12, z + 0.14 + 0.2 * antennae), (s * 0.3, y - 0.02, z + 0.14 + 0.3 * antennae)), (0.018, 0.012, 0.004), n=4)
        if horns:
            spike(p, "horn_cream", (s * 0.08, y + 0.02, z + 0.1), (s * 0.3, y + 0.14, z + 0.38), 0.05)


def insect_1():
    """Mantis: an upright pronotum, a triangular head, folded spiked forearms, the abdomen carried out behind."""
    p = props_lib.Prop("GA_Insectoid_01")
    shell, joint = "tractor_green", "rust"
    ball(p, shell, (0, 0.1, 0.92), 0.16, n=8, squash=0.8)
    path(p, shell, ((0, 0.08, 0.95), (0, 0.0, 1.15), (0, -0.08, 1.45), (0, -0.14, 1.8), (0, -0.16, 1.9)), ((0.12, 0.11), (0.2, 0.15), (0.17, 0.13), (0.08, 0.07), (0.06, 0.05)), n=6)
    path(p, joint, ((0, 0.18, 0.93), (0, 0.42, 0.9), (0, 0.72, 0.78), (0, 1.02, 0.66)), ((0.11, 0.1), (0.24, 0.17), (0.18, 0.13), 0.01), n=8)
    _insect_head(p, (0, -0.2, 2.02), 0.3, shell)
    for s in (-1, 1):
        sh, el, wr = (s * 0.17, -0.1, 1.55), (s * 0.34, -0.42, 1.12), (s * 0.27, -0.5, 1.72)
        _limb(p, shell, joint, (sh, el, wr), (0.075, 0.085, 0.045))
        _blade(p, el, wr, 4, (-s * 0.02, -0.14, -0.01))
        spike(p, "horn_cream", wr, (s * 0.2, -0.66, 1.4), 0.045)
        _limb(p, joint, joint, ((s * 0.14, -0.08, 1.2), (s * 0.38, -0.16, 1.02), (s * 0.3, -0.36, 1.0)), (0.035, 0.03, 0.012), n=4)
    _insect_legs(p, 0.9, 0.3, shell, joint)
    return p


def insect_2():
    """Warrior: a broad pointed shield behind the head, head horns, long scythe blades held out."""
    p = props_lib.Prop("GA_Insectoid_02")
    shell, joint = "rust_dark", "black"
    ball(p, shell, (0, 0.1, 0.95), 0.19, n=8, squash=0.8)
    path(p, shell, ((0, 0.08, 0.98), (0, 0.0, 1.25), (0, -0.08, 1.62), (0, -0.14, 1.82)), ((0.15, 0.13), (0.24, 0.18), (0.3, 0.17), (0.1, 0.08)), n=6)
    for s in (-1, 1):
        for dz, out in ((1.66, 0.78), (1.46, 0.55)):
            spike(p, shell, (s * 0.2, 0.02, dz), (s * out, 0.12, dz + 0.28), 0.12)
    path(p, joint, ((0, 0.2, 0.95), (0, 0.45, 1.02), (0, 0.66, 1.24)), ((0.12, 0.11), (0.2, 0.15), 0.01), n=8)
    _insect_head(p, (0, -0.24, 1.94), 0.27, shell, horns=1, antennae=0.5)
    for s in (-1, 1):
        sh, el, wr = (s * 0.27, -0.08, 1.6), (s * 0.62, -0.2, 1.28), (s * 0.66, -0.55, 1.5)
        _limb(p, shell, joint, (sh, el, wr), (0.1, 0.1, 0.075))
        path(p, "horn_cream", (wr, (s * 0.74, -0.82, 1.2), (s * 0.68, -0.86, 0.62)), ((0.05, 0.09), (0.035, 0.09), 0.004), n=4)
        _blade(p, el, wr, 3, (s * 0.04, -0.03, 0.14))
    _insect_legs(p, 0.95, 0.38, shell, joint, thick=1.3)
    return p


def insect_3():
    """Burrower: hunched under a domed wing shell, broad shovel forearms with claws, short feelers."""
    p = props_lib.Prop("GA_Insectoid_03")
    shell, joint = "crust", "dark_brown"
    path(p, joint, ((0, 0.5, 0.75), (0, 0.15, 0.82), (0, -0.25, 0.98), (0, -0.45, 1.06)), ((0.12, 0.1), (0.22, 0.2), (0.2, 0.18), (0.08, 0.07)), n=8)
    path(p, shell, ((0, 0.92, 0.5), (0, 0.68, 0.88), (0, 0.3, 1.17), (0, -0.08, 1.25), (0, -0.3, 1.14)), (0.015, (0.28, 0.2), (0.4, 0.26), (0.33, 0.2), (0.14, 0.08)), n=8)
    _insect_head(p, (0, -0.6, 1.08), 0.24, shell, antennae=0.25)
    for s in (-1, 1):
        sh, el, wr = (s * 0.2, -0.25, 1.0), (s * 0.52, -0.35, 0.66), (s * 0.45, -0.66, 0.3)
        _limb(p, shell, joint, (sh, el, wr), (0.09, 0.11, 0.09))
        path(p, shell, (wr, (s * 0.46, -0.85, 0.15)), ((0.13, 0.06), (0.19, 0.04)), n=6)
        for dx in (-0.13, 0.0, 0.13):
            spike(p, "horn_cream", (s * 0.46 + dx, -0.84, 0.15), (s * 0.46 + dx * 1.5, -1.08, 0.012), 0.04)
    _insect_legs(p, 0.75, 0.34, shell, joint, thick=1.2)
    return p


def _hand(p, at, s, forward, colour, size=1.0):
    """A splayed hand, flat on the floor, its long fingers reaching."""
    x, y, z = at
    path(p, colour, (at, (x + s * 0.02, y - 0.1 * forward * size, 0.055)), (0.06 * size, (0.095 * size, 0.05)), n=6)
    for dx, dy in ((-0.14, -0.3), (0.02, -0.38), (0.17, -0.27), (0.22, -0.02)):
        tip = (x + s * dx * size, y + dy * size * forward, 0.014)
        knuckle = ((x + tip[0]) / 2 + s * 0.02, (y + tip[1]) / 2, 0.14 * size)
        path(p, colour, ((x + s * 0.02, y - 0.1 * forward * size, 0.07), knuckle, tip), (0.045 * size, 0.035 * size, 0.008), n=4)


def _crawl_limb(p, s, root, elbow, hand, skin, forward=1.0, thick=1.0):
    a, b, c = ((s * root[0], root[1], root[2]), (s * elbow[0], elbow[1], elbow[2]), (s * hand[0], hand[1], hand[2]))
    path(p, skin, (a, Vector(a).lerp(Vector(b), 0.45), b), (0.1 * thick, 0.14 * thick, 0.065 * thick), n=7)
    ball(p, skin, b, 0.085 * thick, n=6, rings=3)
    path(p, skin, (b, Vector(b).lerp(Vector(c), 0.35), c), (0.065 * thick, 0.09 * thick, 0.045 * thick), n=7)
    _hand(p, c, s, forward, skin, thick)


def _spines(p, points, high):
    for x, y, z in points:
        spike(p, "horn_cream", (x, y, z), (x, y + high * 0.9, z + high), high * 0.3)


def crawler_1():
    """Four muscled limbs with the elbows cocked over a flat back, a wide blind hammer of a head held just off the floor."""
    p = props_lib.Prop("GA_Crawler_01")
    skin = "grey_suit"
    path(p, skin, ((0, -0.55, 0.34), (0, -0.28, 0.42), (0, 0.15, 0.32), (0, 0.55, 0.37), (0, 0.85, 0.32)), ((0.17, 0.13), (0.36, 0.23), (0.19, 0.14), (0.3, 0.19), (0.12, 0.1)), n=8)
    path(p, skin, ((0, -0.5, 0.34), (0, -0.85, 0.27)), (0.14, 0.11), n=6)
    path(p, skin, ((0, -0.74, 0.27), (0, -0.98, 0.27), (0, -1.2, 0.2)), ((0.15, 0.12), (0.46, 0.11), (0.38, 0.035)), n=6)
    path(p, "black", ((-0.32, -1.185, 0.215), (0, -1.245, 0.2), (0.32, -1.185, 0.215)), (0.014, 0.034, 0.014), n=4)
    for s in (-1, 1):
        for k in range(3):
            ball(p, "glow_red", (s * (0.14 + k * 0.1), -1.05 + k * 0.012, 0.36), 0.028, n=6, rings=3)
        _crawl_limb(p, s, (0.24, -0.3, 0.44), (0.66, 0.02, 0.82), (0.7, -0.62, 0.14), skin, thick=1.15)
        _crawl_limb(p, s, (0.2, 0.55, 0.38), (0.56, 0.95, 0.74), (0.62, 0.55, 0.13), skin)
        path(p, skin, ((s * 0.05, 0.8, 0.32), (s * 0.2, 1.2, 0.24), (s * 0.5, 1.6, 0.1)), (0.1, 0.055, 0.004), n=5)
    _spines(p, [(0, -0.45, 0.55), (0, -0.25, 0.62), (0, -0.05, 0.55), (0, 0.45, 0.52), (0, 0.66, 0.5)], 0.18)
    return p


def crawler_2():
    """The long adult: six limbs, a heaving segmented back, a head that splits into three jaws."""
    p = props_lib.Prop("GA_Crawler_02")
    skin = "dead_wood"
    path(p, skin, ((0, -0.7, 0.36), (0, -0.45, 0.45), (0, -0.2, 0.36), (0, 0.05, 0.46), (0, 0.32, 0.34), (0, 0.6, 0.44), (0, 0.85, 0.32), (0, 1.1, 0.4), (0, 1.45, 0.28)),
         ((0.14, 0.11), (0.34, 0.21), (0.2, 0.14), (0.36, 0.22), (0.2, 0.13), (0.32, 0.2), (0.18, 0.12), (0.25, 0.17), (0.08, 0.07)), n=8)
    path(p, skin, ((0, -0.64, 0.36), (0, -0.98, 0.42)), (0.15, 0.19), n=7)
    for tip, mid in (((0, -1.45, 0.84), (0, -1.26, 0.72)), ((0.46, -1.45, 0.16), (0.32, -1.24, 0.22)), ((-0.46, -1.45, 0.16), (-0.32, -1.24, 0.22))):
        path(p, skin, ((0, -0.95, 0.43), mid, tip), (0.14, 0.1, 0.004), n=4)
        spike(p, "horn_cream", mid, (tip[0] * 0.45, -1.48, 0.42 + (tip[2] - 0.42) * 0.4), 0.035)
    ball(p, "glow_red", (0, -1.04, 0.43), 0.1, n=8, rings=4)
    for s in (-1, 1):
        _crawl_limb(p, s, (0.22, -0.45, 0.42), (0.62, -0.4, 0.68), (0.66, -0.82, 0.12), skin)
        _crawl_limb(p, s, (0.24, 0.1, 0.42), (0.78, 0.22, 0.64), (0.86, -0.06, 0.12), skin)
        _crawl_limb(p, s, (0.2, 0.72, 0.4), (0.6, 1.08, 0.64), (0.64, 0.9, 0.11), skin, forward=-0.6)
    path(p, skin, ((0, 1.38, 0.28), (0, 1.8, 0.2), (0, 2.15, 0.34)), (0.1, 0.055, 0.004), n=5)
    _spines(p, [(0, -0.45, 0.63), (0, 0.05, 0.65), (0, 0.6, 0.61), (0, 1.1, 0.54)], 0.16)
    return p


def crawler_3():
    """The dragger: two huge arms haul a heavy front and a tapering body; no hind legs."""
    p = props_lib.Prop("GA_Crawler_03")
    skin = "fur_grey"
    path(p, skin, ((0, -0.48, 0.44), (0, -0.18, 0.55), (0, 0.25, 0.32), (0, 0.7, 0.18), (0, 1.15, 0.11), (0, 1.55, 0.09)),
         ((0.2, 0.15), (0.45, 0.28), (0.28, 0.19), (0.17, 0.13), (0.1, 0.08), 0.006), n=8)
    ball(p, skin, (0, -0.66, 0.4), 0.26, n=8, squash=0.75, deep=1.2)
    path(p, "black", ((0, -0.93, 0.27), (0, -0.99, 0.4), (0, -0.93, 0.54)), (0.014, 0.05, 0.014), n=4)
    for k in range(-2, 3):
        for s in (-1, 1):
            spike(p, "horn_cream", (s * 0.05, -0.955, 0.4 + k * 0.05), (s * 0.002, -1.03, 0.4 + k * 0.05), 0.016)
    for s in (-1, 1):
        ball(p, "glow_red", (s * 0.18, -0.87, 0.52), 0.035, n=6, rings=3)
        _crawl_limb(p, s, (0.34, -0.22, 0.58), (0.92, 0.12, 0.98), (0.9, -0.72, 0.18), skin, thick=1.6)
        for y in (0.45, 0.85):
            spike(p, skin, (s * 0.1, y, 0.15), (s * 0.5, y + 0.24, 0.012), 0.07)
    _spines(p, [(0, -0.3, 0.78), (0, -0.05, 0.77), (0, 0.2, 0.55), (0, 0.45, 0.38)], 0.22)
    return p


WALKERS = {"insect_1": insect_1, "insect_2": insect_2, "insect_3": insect_3, "crawler_1": crawler_1, "crawler_2": crawler_2, "crawler_3": crawler_3}
