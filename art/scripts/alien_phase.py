"""Phase Entity: a body cut into slices that sit out of line, solid along one side and fading along the other."""

from math import cos, pi, radians, sin

from mathutils import Vector

from alien_rig import Body, hovering, smooth, wave
from alien_shapes import ball, eye, path, ring, skin, spike

SOLID, MID, VEIL, LIGHT, PUPIL = "alien_violet", "clear_violet", "clear_white", "glow_white", "black"
EDGE, N = "glow_violet", 24


def _side(x, colours, edge=False):
    """The swatch for a face `x` of the way across a slice (+1 the solid side, -1 the faded one)."""
    if x > -0.1:
        return EDGE if edge else colours[0]
    return colours[1] if x > -0.66 else colours[2]


def _level(p, row, off, colours):
    """One level slice of an upright body: an oval chip with bevelled rims and a line of light round its solid side.
    row: (z low, z high, half width low, half width high, half depth)."""
    z0, z1, w0, w1, d = row
    rows = [((off, 0, z0 + (z1 - z0) * at), (0, 0, 1), (w0 + (w1 - w0) * at) * k, d * k)
            for at, k in ((0.0, 0.84), (0.2, 1.0), (0.42, 1.0), (0.56, 1.0), (0.8, 1.0), (1.0, 0.84))]
    skin(p, rows, lambda i, j, way: _side(way.x, colours, i == 2), n=N, cap=False)
    for end, facing in ((rows[0], (0, 0, -1)), (rows[-1], (0, 0, 1))):
        edge = ring(end[0], end[1], end[2], end[3], N)
        for j in range(N):
            x = cos(2 * pi * (j + 0.5) / N)
            p.poly(_side(x, colours), (Vector(end[0]), edge[j], edge[(j + 1) % N]), facing=facing)


def _chip(p, points, y, thick, colour, edge, cuts=(0.1, 0.5, 0.9)):
    """An upright chip: `points` is its outline as (x, z), corners trimmed, faces bevelled, with `edge` colouring the middle of its rim."""
    outline = []
    for i, a in enumerate(points):
        a, b = Vector((a[0], 0, a[1])), Vector((points[(i + 1) % len(points)][0], 0, points[(i + 1) % len(points)][1]))
        outline += [a.lerp(b, k) for k in cuts]
    mid = sum(outline, Vector()) / len(outline)
    rings = [[mid + (q - mid) * k + Vector((0, y + thick * at, 0)) for q in outline] for at, k in ((0.0, 0.86), (0.3, 1.0), (0.7, 1.0), (1.0, 0.86))]
    for i in range(3):
        for j in range(len(outline)):
            n = (j + 1) % len(outline)
            p.poly(edge if i == 1 else colour, (rings[i][j], rings[i][n], rings[i + 1][n], rings[i + 1][j]), away_from=mid + Vector((0, y + thick / 2, 0)))
    for end, facing in ((rings[0], (0, -1, 0)), (rings[-1], (0, 1, 0))):
        centre = sum(end, Vector()) / len(end)
        for j, q in enumerate(end):          # a fan from the middle: the points along one edge would else make triangles with no area
            p.poly(colour, (centre, q, end[(j + 1) % len(end)]), facing=facing)


def _plate(p, y, at, size, colours):
    """One upright slice of a long body: a winged outline, split into a solid, a middle and a faded run."""
    cx, cz = at
    w, h, lift = size
    for colour, edge, points in ((colours[0], EDGE, ((-0.12, 1.0), (0.4, 0.85), (1.0, 0.0), (0.3, -0.75), (-0.12, -0.8))),
                                 (colours[1], colours[1], ((-0.62, 0.62), (-0.16, 0.97), (-0.16, -0.78), (-0.55, -0.55))),
                                 (colours[2], colours[2], ((-1.0, 0.0), (-0.72, 0.42), (-0.66, -0.4)))):
        _chip(p, [(cx + u * w, cz + v * h + lift * abs(u) ** 2) for u, v in points], y, 0.045, colour, edge)


def _drift(u):
    """0 to 1 and back: the slice eases away for most of a cycle, then snaps home."""
    u %= 1.0
    return smooth(u / 0.82) if u < 0.82 else 1.0 - smooth((u - 0.82) / 0.18)


def _mover(slices, lean, bob, stray, spread, times):
    """`slices` is [(bone, the way it slides aside, the way it pulls apart)]: each slides to one side or the other and pulls away from
    its neighbours, a little after the one before, then snaps back."""
    def move(pose, t):
        pose.shift("Core", (0.02 * wave(t, 2, 0.2), 0, bob * wave(t, times)))
        pose.turn("Core", x=lean + 2.0 * wave(t, 1, 0.3), z=5.0 * wave(t, 1))
        for k, (name, aside, apart) in enumerate(slices):
            far = _drift(times * t - 0.05 * k)
            pose.shift(name, Vector(aside) * (stray * far * (1 if k % 2 else -1) * (0.7 + 0.1 * (k % 4))) + Vector(apart) * (spread * far))
    return move


def _clips(slices, lean=14.0, spread=1.0):
    return hovering((_mover(slices, 0.0, 0.03, 0.09, 0.45 * spread, 1), 72), (_mover(slices, lean * 0.4, 0.05, 0.17, spread, 1), 48),
                    (_mover(slices, lean, 0.02, 0.24, 1.7 * spread, 1), 24))


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

def phase_1():
    """Upright: a pointed head, wide shoulders, one long arm, tapering to nothing."""
    b = Body("GA_PhaseEntity_01", "Core", (0, 0, 1.45))
    rows = ((0.4, 0.62, 0.012, 0.09, 0.05), (0.68, 0.86, 0.1, 0.15, 0.08), (0.92, 1.08, 0.17, 0.16, 0.11), (1.14, 1.34, 0.17, 0.3, 0.13),
            (1.4, 1.56, 0.42, 0.38, 0.14), (1.63, 1.72, 0.08, 0.1, 0.09), (1.77, 1.95, 0.17, 0.14, 0.13), (2.0, 2.3, 0.11, 0.008, 0.08))
    drift = (-0.04, 0.05, -0.07, 0.07, 0.0, -0.05, 0.03, 0.09)
    slices = []
    for i, (row, off) in enumerate(zip(rows, drift)):
        name = "Core" if i == 4 else f"Slice{i + 1}"
        with b.bone(name, "Core", (0, 0, row[0])) as p:
            _level(p, row, off, (SOLID, MID, VEIL))
        if i != 4:
            slices.append((name, (1.0, 0.0, 0.0), (0.0, 0.0, (i - 4) * 0.035)))
    with b.bone("Slice7", "", (0, 0, 0)) as p:
        for side in (-1, 1):
            x = 0.03 + side * 0.075
            _chip(p, [(x - side * 0.05, 1.842), (x + side * 0.05, 1.868), (x + side * 0.052, 1.91), (x - side * 0.046, 1.872)], -0.126, 0.03, LIGHT, LIGHT)
    with b.bone("Core", "", (0, 0, 0)) as p:
        path(p, SOLID, ((0.34, 0, 1.49), (0.66, -0.03, 1.19), (0.62, -0.2, 0.82)), (0.08, 0.055, 0.03), n=5)
        spike(p, SOLID, (0.62, -0.2, 0.86), (0.72, -0.34, 0.35), 0.05)
        path(p, MID, ((-0.34, 0, 1.49), (-0.62, 0.0, 1.3), (-0.74, -0.04, 1.12)), (0.055, 0.038, 0.026), n=5)
        path(p, VEIL, ((-0.77, -0.06, 1.05), (-0.86, -0.1, 0.9)), (0.026, 0.004), n=5)
    return b, _clips(slices)


def phase_2():
    """Long and low: a winged face with one eye, and behind it the same shape again and again, thinning away."""
    b = Body("GA_PhaseEntity_02", "Core", (0, -0.62, 1.35))
    rows = (((0.62, 0.32, 0.3), (0.0, 1.35)), ((0.86, 0.25, 0.4), (0.09, 1.4)), ((0.7, 0.21, 0.34), (-0.08, 1.33)), ((0.54, 0.17, 0.26), (0.12, 1.39)),
            ((0.38, 0.14, 0.18), (-0.11, 1.34)), ((0.24, 0.11, 0.1), (0.12, 1.38)))
    slices = []
    for i, (size, at) in enumerate(rows):
        y = -0.62 + 0.23 * i
        name = "Core" if i == 0 else f"Slice{i + 1}"
        colours = (SOLID, MID, VEIL) if i < 3 else (MID, VEIL, VEIL)
        with b.bone(name, "Core", (0, y, at[1])) as p:
            _plate(p, y, at, size, colours)
            path(p, LIGHT, ((at[0] - 0.05, y + 0.02, at[1]), (at[0] + 0.05, y + 0.02, at[1])), (0.02, 0.02), n=5)
        if i:
            slices.append((name, (1.7, 0.0, 0.7), (0.0, i * 0.07, 0.0)))
    with b.bone("Iris", "Core", (0, -0.66, 1.37)) as p:
        eye(p, (0, -0.65, 1.37), 0.17, ball_colour=LIGHT, patch=PUPIL, size=0.87, n=14, rings=10, deep=0.55)
    with b.bone("Slice6", "", (0, 0, 0)) as p:
        for k in range(3):
            y = 0.73 + 0.17 * k
            ball(p, MID if k == 0 else VEIL, ((-0.04, 0.09, -0.02)[k], y, 1.36 - 0.05 * k), 0.06 - 0.013 * k, n=6, rings=2, squash=0.8)
    return b, _clips(slices, 8.0)


def phase_3():
    """A hooked crescent in slices, the head on one horn, the other fading away."""
    b = Body("GA_PhaseEntity_03", "Core", (0, 0, 1.3))
    slices = []
    for i in range(10):
        a = radians(70 + i * 27)
        out, along = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a)))
        c = Vector((0, (i % 3) * 0.05, 1.3)) + out * (0.55 + (0.05 if i % 2 else -0.05))
        n, t = out * (0.19 - abs(i - 3) * 0.018), along * 0.09
        pts = [c - n - t, c + n - t, c + n * 0.8 + t, c - n * 0.8 + t]
        name = "Core" if i == 0 else f"Slice{i + 1}"
        shade = (SOLID, SOLID, SOLID, SOLID, SOLID, MID, MID, MID, VEIL, VEIL)[i]
        with b.bone(name, "Core", c) as p:
            _chip(p, [(q.x, q.z) for q in pts], c.y, 0.14 - i * 0.01, shade, EDGE if shade == SOLID else shade, cuts=(0.07, 0.28, 0.5, 0.72, 0.93))
        if i:
            slices.append((name, (0.0, 1.0, 0.0), out * 0.26))
    hx, hz = cos(radians(58)) * 0.55, 1.3 + sin(radians(58)) * 0.55
    with b.bone("Head", "Core", (hx, 0.06, hz)) as p:
        spike(p, SOLID, (hx - 0.02, 0.06, hz), (hx + 0.42, -0.12, hz - 0.24), 0.17, n=6)
        eye(p, (hx + 0.09, -0.09, hz + 0.01), 0.075, ball_colour=LIGHT, patch=PUPIL, size=0.87, n=10, rings=6)
    with b.bone("Core", "", (0, 0, 0)) as p:
        for k in (-1, 0, 1):
            ball(p, SOLID, (0.58, 0.05, 1.06 + k * 0.12), 0.042, n=6, rings=2)
            spike(p, SOLID, (0.58, 0.05, 1.06 + k * 0.12), (0.9, -0.05, 0.93 + k * 0.25), 0.04)
    return b, _clips(slices, 10.0)


MODELS = {"phase_1": phase_1, "phase_2": phase_2, "phase_3": phase_3}
