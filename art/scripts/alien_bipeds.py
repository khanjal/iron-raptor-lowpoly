"""The upright alien races: Synthetic Biologic and Watcher."""

from math import cos, radians, sin

from mathutils import Vector

from alien_shapes import ball, path, slab, spike, stack, torus
import props_lib

FLESH, SHELL, FRAME, TUBE = "meat_red", "horn_cream", "metal_dark", "rubber"


def _synth_legs(p, thick=1.0, spread=0.3):
    for s in (-1, 1):
        hip, knee, ankle, toe = (s * 0.2, 0.12, 1.02), (s * spread, -0.24, 0.68), (s * spread, 0.26, 0.32), (s * spread, -0.02, 0.07)
        path(p, FLESH, (hip, knee), (0.15 * thick, 0.09 * thick), n=7)
        path(p, FRAME, (knee, ankle), (0.065 * thick, 0.055 * thick), n=5)
        path(p, FLESH, (ankle, toe), (0.07 * thick, 0.09 * thick), n=6)
        ball(p, FRAME, knee, 0.1 * thick, n=6, rings=3)
        ball(p, FRAME, ankle, 0.075 * thick, n=6, rings=3)
        slab(p, SHELL, ((s * spread - 0.08, -0.33, 0.62), (s * spread + 0.08, -0.33, 0.62), (s * spread + 0.06, -0.24, 0.86), (s * spread - 0.06, -0.24, 0.86)), (0, 0.07, 0))
        for dx in (-0.09, 0.09):
            path(p, SHELL, ((s * spread + dx * 0.4, 0.0, 0.08), (s * spread + dx, -0.26, 0.025)), (0.06, 0.03), n=5)


def _synth_body(p, hump=1.0):
    ball(p, FRAME, (0, 0.12, 1.04), 0.2, n=8, squash=0.75)
    path(p, TUBE, ((0, 0.12, 1.05), (0, 0.08, 1.3)), (0.13, 0.13), n=8)
    stack(p, FLESH, [(1.2, 0, 0.06, 0.2, 0.17), (1.45, 0, 0.0, 0.4, 0.27), (1.68, 0, 0.06, 0.45, 0.3), (1.86 * hump, 0, 0.14, 0.24, 0.18)], n=8)
    for s in (-1, 1):
        path(p, SHELL, ((s * 0.05, -0.27, 1.62), (s * 0.3, -0.2, 1.5)), ((0.1, 0.05), (0.06, 0.035)), n=5)
        path(p, TUBE, ((s * 0.12, 0.24, 1.2), (s * 0.24, 0.5, 1.5), (s * 0.3, 0.3, 1.8)), (0.045, 0.045, 0.045), n=6)


def _synth_head(p, z=1.76):
    path(p, SHELL, ((0, -0.18, z), (0, -0.34, z - 0.02), (0, -0.46, z - 0.09)), ((0.12, 0.11), (0.14, 0.1), (0.07, 0.04)), n=6)
    path(p, "glow_green", ((-0.1, -0.425, z - 0.015), (0, -0.465, z - 0.02), (0.1, -0.425, z - 0.015)), (0.014, 0.022, 0.014), n=4)


def _arm(p, pts, radii, colours):
    for i in range(len(pts) - 1):
        path(p, colours[i], pts[i:i + 2], radii[i:i + 2], n=7)
    for q, r in zip(pts[1:-1], radii[1:-1]):
        ball(p, FRAME, q, r * 1.05, n=7, rings=3)


def synth_1():
    """Brute: a huge piston fist on the right, a thin frame arm with three grips on the left."""
    p = props_lib.Prop("GA_SyntheticBiologic_01")
    _synth_legs(p)
    _synth_body(p)
    _synth_head(p)
    ball(p, SHELL, (-0.55, 0.02, 1.72), 0.3, n=8, squash=0.85)
    _arm(p, ((-0.55, 0.0, 1.68), (-0.86, 0.02, 1.2), (-0.84, -0.22, 0.66)), (0.15, 0.12, 0.15), (FLESH, FLESH))
    path(p, SHELL, ((-0.85, -0.1, 0.98), (-0.84, -0.24, 0.58)), (0.19, 0.24), n=7)
    stack(p, FRAME, [(0.2, -0.84, -0.3, 0.15, 0.14), (0.38, -0.84, -0.3, 0.24, 0.21), (0.6, -0.84, -0.24, 0.17, 0.15)], n=6)
    ball(p, FRAME, (0.44, 0.04, 1.66), 0.13, n=7)
    _arm(p, ((0.45, 0.02, 1.64), (0.66, 0.06, 1.3), (0.62, -0.26, 1.02)), (0.055, 0.045, 0.04), (FRAME, FRAME))
    for dx, dz in ((-0.09, 0.0), (0.09, 0.0), (0.0, -0.11)):
        path(p, SHELL, ((0.62, -0.26, 1.02), (0.62 + dx, -0.38, 1.0 + dz), (0.62 + dx * 0.5, -0.5, 0.94 + dz * 0.4)), (0.035, 0.028, 0.004), n=4)
    return p


def synth_2():
    """Lancer: the left arm grown into a long ram spike, a small grip on the right, a tall back fin."""
    p = props_lib.Prop("GA_SyntheticBiologic_02")
    _synth_legs(p, thick=1.15, spread=0.36)
    _synth_body(p, hump=1.02)
    _synth_head(p, 1.72)
    for k in range(3):
        slab(p, SHELL, ((-0.03, 0.2 + k * 0.1, 1.85 - k * 0.12), (-0.03, 0.34 + k * 0.1, 1.72 - k * 0.12), (-0.03, 0.62 + k * 0.1, 2.25 - k * 0.24)), (0.06, 0, 0))
    ball(p, SHELL, (0.54, 0.02, 1.72), 0.24, n=8, squash=0.85)
    _arm(p, ((0.54, 0.0, 1.68), (0.76, 0.2, 1.38), (0.68, -0.2, 1.18)), (0.14, 0.11, 0.16), (FLESH, FLESH))
    path(p, FRAME, ((0.68, -0.16, 1.2), (0.68, -0.62, 1.04)), (0.18, 0.15), n=8)
    path(p, SHELL, ((0.68, -0.6, 1.05), (0.68, -1.55, 0.72)), (0.11, 0.004), n=6)
    path(p, TUBE, ((0.3, 0.34, 1.75), (0.82, 0.28, 1.62), (0.74, -0.26, 1.28)), (0.045, 0.045, 0.045), n=6)
    _arm(p, ((-0.45, 0.02, 1.62), (-0.66, -0.02, 1.34), (-0.5, -0.3, 1.2)), (0.075, 0.06, 0.05), (FLESH, FRAME))
    for dz in (-0.07, 0.07):
        spike(p, SHELL, (-0.5, -0.3, 1.2), (-0.46, -0.52, 1.2 + dz), 0.035)
    return p


def synth_3():
    """Bulwark: a tall shield plate grown on the right arm, tanks on the back, a crested head."""
    p = props_lib.Prop("GA_SyntheticBiologic_03")
    _synth_legs(p, thick=1.2, spread=0.34)
    _synth_body(p)
    _synth_head(p, 1.78)
    for s in (-1, 1):
        spike(p, SHELL, (s * 0.09, -0.24, 1.84), (s * 0.24, -0.1, 2.18), 0.055)
        path(p, FRAME, ((s * 0.2, 0.34, 1.35), (s * 0.2, 0.4, 2.05)), (0.14, 0.14), n=8)
        ball(p, "glow_green", (s * 0.2, 0.4, 2.08), 0.1, n=8, squash=0.6)
    _arm(p, ((-0.45, 0.0, 1.66), (-0.72, 0.0, 1.32), (-0.72, -0.34, 1.12)), (0.14, 0.11, 0.1), (FLESH, FLESH))
    slab(p, SHELL, ((-1.12, -0.46, 0.34), (-0.82, -0.52, 0.14), (-0.46, -0.46, 0.34), (-0.4, -0.46, 1.62), (-0.76, -0.52, 1.9), (-1.18, -0.46, 1.62)), (0, 0.09, 0))
    slab(p, FRAME, ((-0.86, -0.545, 0.5), (-0.72, -0.545, 0.5), (-0.72, -0.545, 1.5), (-0.86, -0.545, 1.5)), (0, 0.03, 0))
    _arm(p, ((0.45, 0.02, 1.64), (0.68, 0.0, 1.22), (0.62, -0.24, 0.84)), (0.12, 0.09, 0.11), (FLESH, FLESH))
    ball(p, FRAME, (0.62, -0.25, 0.76), 0.13, n=7)
    return p


ROBE, TRIM, BONE_C = "navy", "alien_gold", "linen"


def _robe(p, rows, colour=ROBE):
    stack(p, colour, rows, n=12, wave=0.11)


def _long_arm(p, s, shoulder, elbow, hand, fingers=0.36, sleeve=ROBE):
    a, b, c = ((s * shoulder[0], shoulder[1], shoulder[2]), (s * elbow[0], elbow[1], elbow[2]), (s * hand[0], hand[1], hand[2]))
    path(p, sleeve, (a, b), (0.085, 0.06), n=6)
    path(p, sleeve, (b, Vector(b).lerp(Vector(c), 0.45)), (0.065, 0.09), n=6)
    path(p, BONE_C, (b, c), (0.032, 0.028), n=5)
    ball(p, BONE_C, c, 0.042, n=6, rings=3)
    for dx in (-0.045, 0.0, 0.045):
        path(p, BONE_C, (c, (c[0] + dx, c[1] - 0.03, c[2] - fingers * 0.55), (c[0] + dx * 1.5, c[1] - 0.06, c[2] - fingers)), (0.018, 0.012, 0.003), n=4)


def _great_eye(p, c, r, colour="glow_amber"):
    x, y, z = c
    ball(p, colour, (x, y - 0.035, z), r, n=10, rings=6, deep=0.55)
    ball(p, "black", (x, y - 0.035 - r * 0.55, z), r * 0.36, n=8, rings=4, deep=0.3, squash=1.5)


def watcher_1():
    """One great eye: a round face over a tall collar, long still arms."""
    p = props_lib.Prop("GA_Watcher_01")
    _robe(p, [(0.0, 0, 0, 0.44, 0.34), (0.3, 0, 0, 0.3, 0.24), (1.3, 0, 0, 0.16, 0.13), (1.95, 0, 0, 0.3, 0.17), (2.2, 0, 0, 0.26, 0.15), (2.32, 0, 0, 0.1, 0.08)])
    stack(p, TRIM, [(2.14, 0, 0.04, 0.2, 0.14), (2.62, 0, 0.14, 0.34, 0.06)], n=8)
    path(p, BONE_C, ((0, -0.01, 2.28), (0, -0.04, 2.55)), (0.06, 0.05), n=6)
    ball(p, BONE_C, (0, -0.03, 2.73), 0.27, n=10, rings=6, deep=0.62)
    _great_eye(p, (0, -0.16, 2.73), 0.19)
    for s in (-1, 1):
        _long_arm(p, s, (0.26, 0, 2.12), (0.55, 0.02, 1.52), (0.52, -0.08, 0.92), fingers=0.4)
    return p


def watcher_2():
    """Many eyes: a tall pointed head with eyes up its front, the arms folded low and wide."""
    p = props_lib.Prop("GA_Watcher_02")
    _robe(p, [(0.0, 0, 0, 0.4, 0.34), (0.9, 0, 0, 0.2, 0.17), (1.6, 0, 0, 0.19, 0.14), (2.05, 0, 0, 0.36, 0.17), (2.25, 0, 0, 0.12, 0.09)], "shadow")
    stack(p, BONE_C, [(2.2, 0, -0.02, 0.07, 0.07), (2.45, 0, -0.04, 0.19, 0.14), (2.85, 0, -0.01, 0.13, 0.1), (3.3, 0, 0.08, 0.008, 0.008)], n=8)
    for x, y, z, r in ((0.0, -0.17, 2.48, 0.07), (-0.085, -0.155, 2.62, 0.045), (0.085, -0.155, 2.62, 0.045), (0.0, -0.14, 2.76, 0.055), (0.0, -0.11, 2.92, 0.032)):
        _great_eye(p, (x, y, z), r)
    for s in (-1, 1):
        _long_arm(p, s, (0.32, 0, 2.02), (0.72, 0.02, 1.45), (0.78, -0.1, 1.0), fingers=0.55, sleeve="shadow")
    return p


def watcher_3():
    """The old one: bent forward under a wide crescent crest, the eye hung low beneath a hood."""
    p = props_lib.Prop("GA_Watcher_03")
    _robe(p, [(0.0, 0, 0.1, 0.48, 0.42), (0.6, 0, 0.14, 0.28, 0.25), (1.35, 0, 0.18, 0.22, 0.2), (1.85, 0, 0.1, 0.32, 0.24), (2.1, 0, -0.08, 0.2, 0.18)], "dead_wood")
    path(p, "dead_wood", ((0, 0.02, 2.02), (0, -0.26, 2.14), (0, -0.46, 2.02)), ((0.22, 0.18), (0.2, 0.19), (0.15, 0.13)), n=8)
    _great_eye(p, (0, -0.52, 1.99), 0.11)
    for i in range(9):
        a = radians(10 + i * 20)
        b = radians(10 + (i + 1) * 20)
        if i < 8:
            path(p, TRIM, ((cos(a) * 0.6, -0.14, 2.12 + sin(a) * 0.55), (cos(b) * 0.6, -0.14, 2.12 + sin(b) * 0.55)), (0.028 + 0.008 * min(i, 7 - i),) * 2, n=4)
    for s in (-1, 1):
        path(p, TRIM, ((s * 0.1, -0.2, 2.26), (s * 0.3, -0.14, 2.52)), (0.025, 0.025), n=4)
        _long_arm(p, s, (0.24, 0.02, 1.9), (0.5, -0.18, 1.3), (0.44, -0.46, 0.76), fingers=0.5, sleeve="dead_wood")
    return p


BIPEDS = {"synth_1": synth_1, "synth_2": synth_2, "synth_3": synth_3, "watcher_1": watcher_1, "watcher_2": watcher_2, "watcher_3": watcher_3}
