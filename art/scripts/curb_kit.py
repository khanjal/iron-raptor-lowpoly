"""What the parked and working vehicles share (curb_fifties.py, curb_today.py, curb_neon.py; docs/assets/briefs/curb-vehicles.md): single wheels,
cranks, parasols, rollers, tracks and booms. Trucks come from traffic_kit.py."""

import sys
from math import cos, hypot, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_inlay as inlay
import fresh_lib as lib
import rides
import rides_far
from fresh_lib import rod, sweep
from traffic_kit import BLACK, CHROME, SIDES, STEEL, TYRE

SPOKE = (0.034, 0.030)                # width and height of a bicycle's tire


def few(far, rough, fine):
    """The number for the far version or for the near one: sides of a rod, width of a bevel."""
    return rough if far else fine


def bike_wheel(p, far, role, at, radius, tyre=SPOKE):
    """A wheel with spokes that turns; far off, a hoop to look through."""
    if far:
        rides_far.hoop(p, at, radius, 0.016, 0.045, n=9)
        x, y, z = at
        for dy, dz in ((0.0, radius * 0.95), (radius * 0.95, 0.0)):               # two spokes across, to hang on its axle
            rod(p, STEEL, (x, y - dy, z - dz), (x, y + dy, z + dz), 0.010, n=3)
        return
    with p.part(role, pivot=at, kind="spin", axis="x", limit=360.0):
        rides.spoked_wheel(p, at, radius, tyre, n=14, spokes=8)


def small_wheel(p, far, role, at, radius, width, hub=CHROME, n=12):
    """A solid wheel seen from both sides: tire, dished hub."""
    x, y, z = at
    if far:
        rides_far.disc(p, at, radius, width, n=8, colour=TYRE)
        return
    half = [(width / 2, radius * 0.50, hub), (width / 2, radius * 0.64, TYRE), (width * 0.42, radius * 0.93, TYRE), (width * 0.24, radius, TYRE)]
    profile = [(width / 2 + d, r, c) for d, r, c in half] + [(width / 2 - d, r, c) for (d, r, _), c in zip(reversed(half), (TYRE, TYRE, hub, hub))]
    with p.part(role, pivot=at, kind="spin", axis="x", limit=360.0):
        era.turned_wheel(p, 1, (x + width / 2, y, z), profile, n)


def crank(p, far, at, half=0.075, arm=0.17):
    """Chain wheel, two arms and two pedals of a pedal drive, on a shaft through `at`."""
    x, y, z = at
    rod(p, STEEL, (x - half, y, z), (x + half, y, z), 0.014, n=3 if far else 5)
    lib.lathe(p, STEEL, [(x - half * 0.72, 0.085), (x - half * 0.52, 0.085)], centre=(y, z), axis="x", n=6 if far else 12)
    for s in SIDES:
        tip = (x + s * (half + 0.006), y - s * arm * 0.94, z + s * arm * 0.34)
        rod(p, STEEL, (x + s * half, y, z), tip, 0.011, n=3 if far else 4)
        p.box(BLACK, (tip[0] + s * 0.048, tip[1], tip[2]), (0.092, 0.085, 0.026))


def grips(p, far, ends):
    """Black grips on a handlebar: pairs (end, where the grip begins)."""
    for a, b in ends:
        rod(p, BLACK, a, b, 0.019, n=3 if far else 6)


def saddle(p, far, at, colour="leather_brown"):
    """A bicycle saddle, wide at the back, its nose forward."""
    x, y, z = at
    rows = [(-0.13, 0.022, 0.030), (0.0, 0.045, 0.040), (0.12, 0.088, 0.050)] if far else [(-0.14, 0.018, 0.022), (-0.08, 0.030, 0.034), (0.02, 0.050, 0.040), (0.09, 0.092, 0.052), (0.13, 0.080, 0.050)]
    lib.skin(p, colour, [[(x - w, y + d, z), (x + w, y + d, z), (x + w * 0.8, y + d, z + h), (x - w * 0.8, y + d, z + h)] for d, w, h in rows])


def parasol(p, far, centre, radius, low, top, colours):
    """An umbrella in panels of two colors, closed underneath, with a short edge that hangs down."""
    x, y = centre
    n = 8

    def ring(r, z):
        return [(x + r * cos(2 * pi * (k + 0.5) / n), y + r * sin(2 * pi * (k + 0.5) / n), z) for k in range(n)]
    rings = [ring(0.02, top - 0.05), ring(radius - 0.02, low + 0.10), ring(radius - 0.02, low), ring(radius, low), ring(radius, low + 0.12), ring(radius * 0.55, low + (top - low) * 0.68), ring(0.03, top)]
    if far:
        rings = [rings[0], rings[2], rings[3], rings[4], rings[6]]
    inlay.shell(p, rings, lambda band, k: colours[k % 2], (colours[0], colours[0]))
    lib.lathe(p, colours[0], [(top - 0.01, 0.03), (top + 0.07, 0.012)], centre=centre, n=4 if far else 6)


def roll(p, far, role, at, radius, half, colour, n=20):
    """A steel roll on an axle through `at`, in two halves with a gap between them; it turns."""
    x, y, z = at
    count = 12 if far else n
    rings = [(x - half, radius * 0.72), (x - half + 0.03, radius), (x - 0.015, radius), (x - 0.015, radius - 0.03), (x + 0.015, radius - 0.03), (x + 0.015, radius), (x + half - 0.03, radius), (x + half, radius * 0.72)]
    if far:
        rings = [(x - half, radius), (x + half, radius)]
    reach = 1 / cos(pi / count)
    with p.part(role, pivot=at, kind="spin", axis="x", limit=360.0):
        lib.lathe(p, colour, [(t, r * reach) for t, r in rings], centre=(y, z), axis="x", n=count, phase=pi / count)
        if not far:
            for s in SIDES:           # spokes of the end plates
                for k in range(6):
                    a = 2 * pi * k / 6
                    p.box(STEEL, (x + s * (half + 0.004), y + radius * 0.40 * cos(a), z + radius * 0.40 * sin(a)), (0.02, 0.09, radius * 0.52), rot=(180 / pi * a - 90, 0, 0))


def track(p, far, x0, x1, ys, radius, colour=TYRE):
    """A crawler track as one long loop, from y to y over its ends, with its wheels on both faces."""
    n = 4 if far else 7
    a, b = ys[0] + radius, ys[1] - radius
    half = [pi / 2 + pi * k / n for k in range(n + 1)]
    outline = [(a + radius * cos(t), radius + radius * sin(t)) for t in half] + [(b - radius * cos(t), radius - radius * sin(t)) for t in half]
    lib.prism(p, colour, outline, x0, x1, bevel=0.0 if far else 0.02, plane="x")
    if far:
        return
    for x in (x0, x1):
        for y, r in ((a, radius * 0.66), (b, radius * 0.66), *((a + (b - a) * k / 4, radius * 0.34) for k in (1, 2, 3))):
            z = radius if r > radius * 0.5 else radius * 0.55
            lib.lathe(p, STEEL, [(x - 0.015, r), (x + 0.015, r)], centre=(y, z), axis="x", n=8)


def beam(p, colour, points, half, deep, taper=1.0):
    """A boom of square section along points (y, z) in the middle plane or at x = points[i][2]: half its width, deep its height."""
    rings = []
    for i, (y, z, *x) in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        dy, dz = b[0] - a[0], b[1] - a[1]
        long = hypot(dy, dz)
        ny, nz = -dz / long, dy / long
        k = 1.0 + (taper - 1.0) * i / (len(points) - 1)
        at, w, d = (x[0] if x else 0.0), half * k, deep / 2 * k
        rings.append([(at - w, y - ny * d, z - nz * d), (at + w, y - ny * d, z - nz * d), (at + w, y + ny * d, z + nz * d), (at - w, y + ny * d, z + nz * d)])
    lib.skin(p, colour, rings)


def ram(p, far, a, b, radius=0.045, sleeve=BLACK):
    """A hydraulic ram from a to b: a sleeve and the bright rod that slides out of it."""
    mid = tuple(u + (v - u) * 0.58 for u, v in zip(a, b))
    rod(p, sleeve, a, mid, radius, n=4 if far else 7)
    rod(p, CHROME, tuple(u + (v - u) * 0.5 for u, v in zip(a, b)), b, radius * 0.55, n=3 if far else 6)


def steering_wheel(p, far, at, radius, lean=0.5):
    """A steering wheel facing back and up, on a column that goes forward and down."""
    x, y, z = at
    up = [(x + radius * cos(2 * pi * k / (6 if far else 10)), y + radius * sin(2 * pi * k / (6 if far else 10)) * cos(lean), z + radius * sin(2 * pi * k / (6 if far else 10)) * -sin(lean)) for k in range(6 if far else 10)]
    sweep(p, BLACK, up, 0.014, n=3, closed=True)
    rod(p, BLACK, (x - radius, y, z), (x + radius, y, z), 0.010, n=3)


__all__ = ["beam", "bike_wheel", "crank", "few", "grips", "parasol", "ram", "roll", "saddle", "small_wheel", "steering_wheel", "track"]
