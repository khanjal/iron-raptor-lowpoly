"""The hovering alien races: Energy Being, Signal Intelligence, Phase Entity."""

from math import cos, radians, sin

from alien_shapes import ball, path, ring, shard, slab, spike, stack, torus
import props_lib

GLOW, VEIL, DARK = "glow_cyan", "clear_water", "black"


def _energy_head(p, z, r, y=-0.02):
    ball(p, GLOW, (0, y, z), r, n=8, rings=4, squash=1.15)
    for s in (-1, 1):                                                    # the two dark slanted eyes
        front = y - r * 0.99
        slab(p, DARK, ((s * r * 0.12, front, z - r * 0.18), (s * r * 0.5, front + r * 0.08, z - r * 0.08),
                       (s * r * 0.78, front + r * 0.3, z + r * 0.34), (s * r * 0.35, front + r * 0.06, z + r * 0.16)), (0, -r * 0.12, 0))


def _flame(p, colour, pts, radii, n=5):
    path(p, colour, pts, radii, n=n)


def _tail(p, top, low, fat, sway=0.12):
    """One twisting tail of light in place of legs, fading to a point."""
    h = top - low
    pts = [(0, 0, top), (sway, 0.02, top - h * 0.3), (-sway * 0.9, 0.08, top - h * 0.58), (sway * 0.6, 0.18, top - h * 0.82), (-sway * 0.3, 0.34, low)]
    path(p, GLOW, pts[:2], (fat, fat * 0.7), n=6)
    path(p, VEIL, pts[1:], (fat * 0.7, fat * 0.45, fat * 0.25, 0.004), n=6)


def _ribbon(p, s, pts, radii):
    """An arm that is a lick of light: glowing at the shoulder, see-through at its tip."""
    full = [(s * x, y, z) for x, y, z in pts]
    path(p, GLOW, full[:3], radii[:3], n=5)
    path(p, VEIL, full[2:], radii[2:], n=5)


def _orbit(p, z, count, rx, ry, length, lift, start=20):
    for i in range(count):
        a = radians(i * 360 / count + start)
        shard(p, GLOW, (cos(a) * rx, sin(a) * ry, z + lift * sin(a + 0.6)), length, length * 0.42, rot=(0, 16, i * 360 / count))


def energy_1():
    p = props_lib.Prop("GA_EnergyBeing_01")
    stack(p, GLOW, [(0.98, 0, 0, 0.02, 0.02), (1.14, 0, 0, 0.15, 0.13), (1.30, 0, 0, 0.19, 0.16), (1.50, 0, 0, 0.03, 0.03)])
    stack(p, VEIL, [(0.9, 0, 0, 0.11, 0.09), (1.12, 0, 0, 0.27, 0.22), (1.4, 0, 0, 0.34, 0.23), (1.58, 0, 0, 0.12, 0.1)], n=8)
    _energy_head(p, 1.76, 0.17)
    path(p, VEIL, ((0, 0.03, 1.82), (0, 0.14, 2.02), (0.05, 0.26, 2.14), (0, 0.46, 2.18)), (0.18, 0.11, 0.05, 0.004), n=6)
    path(p, GLOW, ((0, 0, 1.5), (0, 0, 1.66)), (0.06, 0.06), n=5)
    for s in (-1, 1):
        _ribbon(p, s, ((0.2, 0, 1.46), (0.46, 0, 1.52), (0.64, -0.03, 1.38), (0.68, -0.08, 1.12), (0.56, -0.12, 0.9), (0.62, -0.14, 0.72)),
                (0.085, 0.085, 0.07, 0.055, 0.03, 0.004))
    _tail(p, 0.98, 0.18, 0.13)
    _orbit(p, 1.35, 6, 0.92, 0.7, 0.34, 0.3)
    return p


def energy_2():
    """The elder: a tall forked crown of flame, a long trailing train, three great shards."""
    p = props_lib.Prop("GA_EnergyBeing_02")
    stack(p, GLOW, [(1.05, 0, 0, 0.02, 0.02), (1.3, 0, 0, 0.14, 0.12), (1.62, 0, 0, 0.12, 0.1), (1.78, 0, 0, 0.03, 0.03)])
    stack(p, VEIL, [(0.9, 0, 0, 0.08, 0.07), (1.3, 0, 0, 0.21, 0.18), (1.68, 0, 0, 0.3, 0.18), (1.84, 0, 0, 0.08, 0.08)], n=8)
    _energy_head(p, 2.0, 0.16)
    path(p, GLOW, ((0, 0, 1.74), (0, 0, 1.9)), (0.06, 0.06), n=5)
    for s in (-1, 1):
        path(p, GLOW, ((s * 0.08, 0.02, 2.08), (s * 0.3, 0.05, 2.22), (s * 0.44, 0.08, 2.46), (s * 0.36, 0.1, 2.72)), (0.085, 0.07, 0.045, 0.004), n=5)
        path(p, VEIL, ((s * 0.3, 0.06, 2.22), (s * 0.54, 0.1, 2.28), (s * 0.66, 0.14, 2.44)), (0.05, 0.03, 0.004), n=4)
        _ribbon(p, s, ((0.2, 0, 1.68), (0.5, 0.02, 1.86), (0.82, 0.02, 1.96), (1.04, 0.0, 1.86), (1.12, -0.02, 1.64), (1.3, -0.04, 1.56)),
                (0.08, 0.09, 0.07, 0.05, 0.028, 0.004))
        path(p, VEIL, ((s * 0.1, 0.1, 1.5), (s * 0.4, 0.22, 1.0), (s * 0.34, 0.34, 0.55), (s * 0.52, 0.42, 0.25)), (0.09, 0.07, 0.04, 0.004), n=4)
    _tail(p, 1.04, 0.1, 0.11, sway=0.08)
    for i, (x, y, z) in enumerate(((-0.9, 0.2, 0.95), (0.95, 0.15, 1.05), (0.0, 0.62, 2.3))):
        shard(p, GLOW, (x, y, z), 0.66, 0.22, rot=(0, (-28, 28, 0)[i], i * 40))
    return p


def energy_3():
    """The young one: a drop of light that is nearly all face, many motes, a short curl of a tail."""
    p = props_lib.Prop("GA_EnergyBeing_03")
    ball(p, GLOW, (0, 0.02, 1.0), 0.19, n=8)
    stack(p, VEIL, [(0.68, 0, 0, 0.14, 0.14), (0.86, 0, 0, 0.32, 0.3), (1.1, 0, 0, 0.36, 0.34), (1.32, 0, 0, 0.25, 0.24), (1.5, 0, 0.03, 0.11, 0.11)], n=10)
    _energy_head(p, 1.1, 0.23, y=-0.16)
    path(p, GLOW, ((0, 0.02, 1.46), (0.02, 0.06, 1.68), (0.16, 0.1, 1.78), (0.28, 0.1, 1.7)), (0.11, 0.06, 0.035, 0.004), n=5)
    _tail(p, 0.72, 0.2, 0.14, sway=0.1)
    _orbit(p, 1.05, 10, 0.64, 0.5, 0.17, 0.34, start=0)
    return p


def _eye(p, centre, r, colour="glow_amber"):
    """An eye of light in a dark housing, facing -Y."""
    x, y, z = centre
    ball(p, "metal_dark", (x, y + r * 0.35, z), r * 1.35, n=8, deep=0.8)
    torus(p, "metal_galv", (x, y - r * 0.65, z), r * 1.02, r * 0.18, rot=(90, 0, 0), n=10)
    ball(p, colour, (x, y - r * 0.45, z), r, n=10, rings=6, deep=0.75)
    ball(p, DARK, (x, y - r * 1.15, z), r * 0.28, n=6, rings=3, deep=0.4)


def _plate(p, a, reach, z, w, h, colour="metal_galv"):
    ux, uz = cos(a), sin(a)
    c = (ux * reach, 0.05, z + uz * reach)
    pts = [(c[0] + ux * h, c[1] + 0.1, c[2] + uz * h), (c[0] - uz * w, c[1], c[2] + ux * w),
           (c[0] - ux * h * 0.6, c[1] - 0.06, c[2] - uz * h * 0.6), (c[0] + uz * w, c[1], c[2] - ux * w)]
    slab(p, colour, pts, (0, 0.035, 0))


def signal_1():
    """The array: two tilted rings, a long mast below, plates on a cross."""
    p = props_lib.Prop("GA_SignalIntelligence_01")
    z = 1.55
    _eye(p, (0, 0, z), 0.17)
    torus(p, "metal_dark", (0, 0, z), 0.48, 0.028, rot=(70, 20, 0))
    torus(p, "metal_galv", (0, 0, z), 0.66, 0.022, rot=(76, -34, 0))
    for i in range(4):
        _plate(p, radians(45 + 90 * i), 0.5, z, 0.12, 0.2)
    path(p, "metal_dark", ((0, 0.06, z - 0.2), (0, 0.06, 0.55)), (0.035, 0.012), n=5)
    for k, half in enumerate((0.2, 0.14, 0.09)):
        path(p, "metal_galv", ((-half, 0.06, 0.95 - k * 0.14), (half, 0.06, 0.95 - k * 0.14)), (0.012, 0.012), n=4)
    for s in (-1, 1):
        spike(p, "metal_dark", (s * 0.1, 0.05, z + 0.18), (s * 0.34, 0.05, z + 0.85), 0.022)
        ball(p, "glow_amber", (s * 0.34, 0.05, z + 0.85), 0.03, n=6, rings=3)
    return p


def signal_2():
    """The fan: long blades spread over the eye like a dish, two trailing leads."""
    p = props_lib.Prop("GA_SignalIntelligence_02")
    z = 1.35
    _eye(p, (0, 0, z), 0.19)
    for i in range(7):
        a = radians(i * 36 - 18)
        ux, uz = cos(a), sin(a)
        _plate(p, a, 0.66, z, 0.1, 0.34 if i % 2 else 0.24, "metal_galv" if i % 2 else "metal_dark")
        path(p, "metal_dark", ((ux * 0.2, 0.08, z + uz * 0.2), (ux * 0.55, 0.08, z + uz * 0.55)), (0.016, 0.012), n=4)
    torus(p, "metal_dark", (0, 0.08, z), 0.34, 0.025, rot=(90, 0, 0))
    for s in (-1, 1):
        path(p, "metal_dark", ((s * 0.1, 0.1, z - 0.2), (s * 0.3, 0.14, z - 0.55), (s * 0.22, 0.2, z - 0.95)), (0.025, 0.018, 0.004), n=4)
    return p


def signal_3():
    """The stack: level rings one over another round the eye, long whiskers to the sides."""
    p = props_lib.Prop("GA_SignalIntelligence_03")
    z = 1.45
    _eye(p, (0, 0, z), 0.16)
    for dz, r in ((0.72, 0.14), (0.48, 0.3), (0.25, 0.42), (-0.25, 0.42), (-0.48, 0.28), (-0.72, 0.12)):
        torus(p, "metal_galv" if abs(dz) > 0.3 else "metal_dark", (0, 0, z + dz), r, 0.035, n=12)
    path(p, "metal_dark", ((0, 0.1, z - 0.9), (0, 0.1, z + 1.0)), (0.02, 0.02), n=4)
    for s in (-1, 1):
        for dz, reach, lift in ((0.06, 0.95, 0.12), (-0.08, 0.75, -0.14)):
            spike(p, "metal_dark", (s * 0.18, 0, z + dz), (s * reach, 0.05, z + dz + lift), 0.022)
    return p


def _slices(p, rows, drift, solid="alien_violet"):
    """Level slices of a body, each shoved sideways, solid towards +X and fading towards -X.
    rows: (z low, z high, half width low, half width high, half depth)."""
    for i, (z0, z1, w0, w1, d) in enumerate(rows):
        off = drift[i % len(drift)]
        for a, b, colour, dk in ((-0.1, 1.0, solid, 1.0), (-0.62, -0.1, VEIL, 0.75), (-1.18, -0.78, VEIL, 0.4)):
            low = [(off + a * w0, -d * dk, z0), (off + b * w0, -d * dk, z0), (off + b * w0, d * dk, z0), (off + a * w0, d * dk, z0)]
            high = [(off + a * w1, -d * dk, z1), (off + b * w1, -d * dk, z1), (off + b * w1, d * dk, z1), (off + a * w1, d * dk, z1)]
            p.loft_rings(colour, [low, high])


def phase_1():
    """Upright: a pointed head, wide shoulders, one long arm, tapering to nothing."""
    p = props_lib.Prop("GA_PhaseEntity_01")
    _slices(p, [(0.4, 0.62, 0.01, 0.09, 0.05), (0.68, 0.86, 0.1, 0.15, 0.08), (0.92, 1.08, 0.17, 0.16, 0.11),
                (1.14, 1.34, 0.17, 0.3, 0.13), (1.4, 1.56, 0.42, 0.38, 0.14), (1.63, 1.72, 0.08, 0.1, 0.09),
                (1.77, 1.95, 0.17, 0.14, 0.13), (2.0, 2.3, 0.11, 0.008, 0.08)], (0.0, 0.1, -0.07, 0.05, -0.04))
    for dz in (1.83, 1.9):
        slab(p, "glow_cyan", ((0.05, -0.135, dz), (0.17, -0.135, dz + 0.015), (0.17, -0.135, dz + 0.035), (0.05, -0.135, dz + 0.02)), (0, 0.02, 0))
    path(p, "alien_violet", ((0.42, 0, 1.5), (0.68, -0.05, 1.18), (0.62, -0.2, 0.8)), (0.08, 0.055, 0.03), n=4)
    spike(p, "alien_violet", (0.62, -0.2, 0.8), (0.72, -0.34, 0.35), 0.05)
    path(p, VEIL, ((-0.5, 0, 1.46), (-0.78, 0.0, 1.2), (-0.86, -0.1, 0.92)), (0.05, 0.03, 0.003), n=4)
    return p


def phase_2():
    """Wide: a swept glider of upright blades that step out of line, fading to one side, with a whip of a tail."""
    p = props_lib.Prop("GA_PhaseEntity_02")
    for i in range(-6, 7):
        a = abs(i) / 6.0
        x = i * 0.19
        z = 1.3 + 0.55 * a * a + (0.06 if i % 2 else -0.05)
        high = 0.34 * (1.0 - a) ** 1.4 + 0.035
        y = 0.55 * a ** 1.3 + (0.07 if i % 2 else 0.0)
        colour = "alien_violet" if i > -2 else VEIL
        pts = [(x, y - 0.42 * (1.0 - a) - 0.08, z), (x, y + 0.04, z + high), (x, y + 0.34 * (1.0 - a) + 0.1, z - high * 0.1), (x, y, z - high * 0.7)]
        slab(p, colour, pts, (0.12 if i > -4 else 0.05, 0, 0))
    spike(p, "alien_violet", (0.04, -0.4, 1.3), (0.06, -0.78, 1.16), 0.09, n=4)
    for s in (-1, 1):
        ball(p, "glow_cyan", (s * 0.08 + 0.05, -0.47, 1.34), 0.035, n=6, rings=3)
    for k, (y, z) in enumerate(((0.55, 1.16), (0.82, 0.98), (1.02, 0.74), (1.12, 0.46))):
        spike(p, "alien_violet" if k < 2 else VEIL, ((0.1, -0.06, 0.08, -0.04)[k], y - 0.1, z + 0.09), ((0.1, -0.06, 0.08, -0.04)[k], y + 0.06, z - 0.09), 0.07 - k * 0.012)
    return p


def phase_3():
    """A hooked crescent in slices, the head on one horn, the other fading away."""
    p = props_lib.Prop("GA_PhaseEntity_03")
    for i in range(10):
        a = radians(70 + i * 27)
        r = 0.55
        w = 0.19 - abs(i - 3) * 0.018
        c = (cos(a) * r + (0.05 if i % 2 else -0.05), (i % 3) * 0.05, 1.3 + sin(a) * r)
        t = (-sin(a) * 0.1, 0.0, cos(a) * 0.1)
        n = (cos(a) * w, 0.0, sin(a) * w)
        pts = [(c[0] + sx * n[0] - t[0], c[1], c[2] + sx * n[2] - t[2]) for sx in (-1, 1)] + [(c[0] + sx * n[0] * 0.8 + t[0], c[1], c[2] + sx * n[2] * 0.8 + t[2]) for sx in (1, -1)]
        slab(p, "alien_violet" if i < 6 else VEIL, pts, (0, 0.14 - i * 0.01, 0))
    hx, hz = cos(radians(58)) * 0.55, 1.3 + sin(radians(58)) * 0.55
    spike(p, "alien_violet", (hx - 0.06, 0.06, hz), (hx + 0.4, -0.12, hz - 0.24), 0.17, n=5)
    ball(p, "glow_cyan", (hx + 0.08, -0.09, hz + 0.02), 0.045, n=6, rings=3)
    for k in (-1, 0, 1):
        spike(p, "alien_violet", (0.5, 0.05, 1.05 + k * 0.1), (0.85, -0.05, 0.9 + k * 0.24), 0.045)
    return p


FLOATERS = {"energy_1": energy_1, "energy_2": energy_2, "energy_3": energy_3, "signal_1": signal_1, "signal_2": signal_2,
            "signal_3": signal_3, "phase_1": phase_1, "phase_2": phase_2, "phase_3": phase_3}
