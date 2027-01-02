"""What the farm, dock and boat-ramp vehicles of three times share (work_fifties.py, work_today.py, work_neon.py; docs/assets/briefs/work-vehicles.md):
field tires, mudguards, harvester heads, containers, and boats on trailers.

The front faces -Y, the ground is at 0. Nothing of a model moves by itself; wheels are single closed shapes, so that a game can find and turn them.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_inlay as inlay
import fresh_lib as lib
from curb_kit import ram, steering_wheel
from fresh_lib import block, rod, sweep
from traffic_kit import AMBER, BLACK, CHROME, LAMP, REAR, SIDES, STEEL, TYRE, WHITE, picture, picture_back, picture_front, strip

GRAIN = "hay"


# ===== Wheels =======================================================================================================
def wheel(p, at, radius, width, hub=CHROME, n=14):
    """A road wheel on both sides the same: tread, side wall, dished hub."""
    x, y, z = at
    half = [(0.0, 1.0, TYRE), (0.5, 0.94, TYRE), (0.5, 0.64, TYRE), (0.34, 0.52, hub), (0.40, 0.20, hub)]
    rows = [(x + d * width, r * radius, c) for d, r, c in half[:0:-1]] + [(x + 0.38 * width, radius, TYRE), (x - 0.38 * width, radius, TYRE)]
    rows += [(x - d * width, r * radius, c) for d, r, c in half[1:]]
    turned(p, rows, (y, z), n)


def turned(p, rows, centre, n):
    """A closed shape of revolution about X from (x, radius, color) rows, from +X to -X. A band has the color of whichever of its rows is nearer the hub."""
    rings = [era.circle(x, *centre, r, n) for x, r, _ in rows]
    hues = [min(a, b, key=lambda row: row[1])[2] for a, b in zip(rows, rows[1:])]
    inlay.shell(p, rings[::-1], lambda band, k: hues[-1 - band], (rows[-1][2], rows[0][2]))


def field_wheel(p, at, radius, width, hub, lugs=12):
    """A tractor's tire: lugs that meet in a V along the middle of the tread, on a dished rim seen from both sides."""
    (x, y, z), n = at, lugs * 2
    def ring(d, tall, skew=0.0, cut=1.0):
        turn = [2 * pi * (k + skew) / n for k in range(n)]
        return [(x + d * width, y + radius * tall * (cut if k % 2 else 1.0) * sin(a), z + radius * tall * (cut if k % 2 else 1.0) * cos(a)) for k, a in enumerate(turn)]
    side = [(0.30, 0.18, hub), (0.24, 0.50, hub), (0.46, 0.62, TYRE), (0.50, 0.86, TYRE)]
    rings = [ring(d, r) for d, r, _ in side] + [ring(0.44, 1.0, 0.0, 0.90), ring(0.0, 1.0, -0.9, 0.90), ring(-0.44, 1.0, 0.0, 0.90)]
    rings += [ring(-d, r) for d, r, _ in side[::-1]]
    hues = [hub, hub, TYRE, TYRE, TYRE, TYRE, TYRE, TYRE, hub, hub]
    inlay.shell(p, [r[::-1] for r in rings][::-1], lambda band, k: hues[band], (hub, hub))


def axle(p, y, z, half, radius=0.06):
    rod(p, STEEL, (-half, y, z), (half, y, z), radius, n=6)


def mudguard(p, colour, xs, at, radius, turn, thick=0.03, n=7, ahead=0.0):
    """A curved plate over a wheel, from one angle to another: 0 is straight back, 0.5 is on top, 1 is straight ahead (in half turns).
    ahead = how far before it a second wheel stands that the same plate covers, flat between the two."""
    (y, z), (a0, a1) = at, turn
    angles = [(pi * (a0 + (a1 - a0) * k / n), y) for k in range(n + 1)]
    if ahead:
        angles = [(a, y) for a, _ in angles if a <= pi / 2 + 1e-6] + [(a, y - ahead) for a, _ in angles if a >= pi / 2 - 1e-6]
    lib.skin(p, colour, [[(x, mid + r * cos(a), z + r * sin(a)) for x, r in ((xs[0], radius), (xs[1], radius), (xs[1], radius + thick), (xs[0], radius + thick))] for a, mid in angles])


# ===== On board =====================================================================================================
def helm(p, at, foot, radius=0.20, lean=0.5):
    """A steering wheel on its column."""
    steering_wheel(p, False, at, radius, lean)
    rod(p, STEEL, at, foot, 0.022, n=5)


def seat(p, at, colour=BLACK):
    """A pan seat with a low back, its underside at z."""
    (x, y, z), wide = at, 0.24
    block(p, colour, (x - wide, y - 0.20, z), (x + wide, y + 0.22, z + 0.08), cut=0.03)
    block(p, colour, (x - wide, y + 0.17, z + 0.06), (x + wide, y + 0.25, z + 0.36), cut=0.02)


def rail(p, points, tall, colour):
    """A handrail along points on a platform, with a bar halfway and a post at each."""
    for share in (1.0, 0.52):
        sweep(p, colour, [(x, y, z + tall * share) for x, y, z in points], 0.018, n=4)
    for x, y, z in points:
        rod(p, colour, (x, y, z - 0.03), (x, y, z + tall), 0.020, n=4)


def steps(p, x0, x1, y, zs, count, along="x"):
    """An upright ladder: flat steps between rails at x0 and x1, from zs[0] up to zs[1]. along="y": climbed from the side, x0 and x1 are then
    places along the vehicle and y is how far out it stands."""
    def at(u, v, z):
        return (u, v, z) if along == "x" else (v, u, z)
    for x in (x0, x1):
        rod(p, STEEL, at(x, y, zs[0]), at(x, y, zs[1]), 0.022, n=4)
    for k in range(count):
        z = zs[0] + 0.05 + (zs[1] - zs[0] - 0.25) * k / (count - 1)
        block(p, STEEL, at(x0, y - 0.09, z), at(x1, y + 0.09, z + 0.035))


def glass_cab(p, half, ys, zs, colour, roof, lean=0.10):
    """A cab of glass between posts: a floor, panes as one closed shape, a roof. The front leans out toward its top."""
    (y0, y1), (z0, z1) = ys, zs
    block(p, colour, (-half, y0, z0), (half, y1, z0 + 0.30))
    low, high = z0 + 0.28, z1 - 0.02
    lib.skin(p, "glass", [[(-half + 0.03, y, z), (half - 0.03, y, z), (half - 0.03, y1 - 0.03, z), (-half + 0.03, y1 - 0.03, z)] for y, z in ((y0 + 0.03, low), (y0 + 0.03 - lean, high))])
    for s in SIDES:
        for a, b in (((y0 + 0.03, low), (y0 + 0.03 - lean, high)), ((y1 - 0.05, low), (y1 - 0.05, high)), (((y0 + y1) / 2 + 0.12, low), ((y0 + y1) / 2 + 0.12, high))):
            rod(p, BLACK, (s * (half - 0.035), *a), (s * (half - 0.035), *b), 0.045, n=4)
    block(p, roof, (-half - 0.06, y0 - lean - 0.10, z1 - 0.04), (half + 0.06, y1 + 0.06, z1 + 0.12), cut=0.05)


def container(p, colour, middle, half, tall, ribs=9, along="y"):
    """A steel box with ribbed sides: a frame of corner posts and rails, the walls a little behind it, doors at one end. middle = (x, y, its floor)."""
    x, y, z = middle
    def at(u, v, w):
        return (x + v, y + u, z + w) if along == "y" else (x + u, y + v, z + w)

    def piece(hue, lo, hi):
        a, b = at(*lo), at(*hi)
        block(p, hue, tuple(min(q) for q in zip(a, b)), tuple(max(q) for q in zip(a, b)))
    long, wide = half
    piece(colour, (-long + 0.04, -wide + 0.05, 0.03), (long - 0.04, wide - 0.05, tall - 0.03))
    for u in SIDES:
        for v in SIDES:
            piece(colour, (u * long, v * wide, 0.0), (u * (long - 0.14), v * (wide - 0.14), tall))
    for v in SIDES:
        for w in (0.0, tall - 0.14):
            piece(colour, (-long + 0.10, v * wide, w + 0.01), (long - 0.10, v * (wide - 0.10), w + 0.13))
        for k in range(ribs):
            u = -long + 0.14 + (2 * long - 0.28) * (k + 0.5) / ribs
            piece(colour, (u - 0.10, v * (wide - 0.01), 0.12), (u + 0.10, v * (wide - 0.08), tall - 0.12))
    for v in (-0.62, -0.28, 0.28, 0.62):                                       # the bars that lock the doors
        piece(CHROME, (-long - 0.015, v * wide - 0.02, 0.08), (-long + 0.05, v * wide + 0.02, tall - 0.08))
    piece(BLACK, (-long + 0.02, -0.012, 0.06), (-long + 0.06, 0.012, tall - 0.06))


# ===== Harvester heads ==============================================================================================
def header(p, colour, half, back, floor=0.16, deep=1.05, tall=1.02):
    """The trough in front of a harvester: back wall, floor, a wall at each end that runs into a point, the knife along its edge, the auger in it."""
    front = back - deep
    lib.prism(p, colour, [(back, floor + 0.10), (front, floor), (front + 0.02, floor + 0.06), (back - 0.14, floor + 0.20), (back - 0.14, tall), (back, tall)], -half, half, plane="x")
    for s in SIDES:
        lib.prism(p, colour, [(back + 0.02, floor + 0.04), (front - 0.10, floor - 0.04), (front - 0.62, floor + 0.06), (front - 0.10, floor + 0.44), (back + 0.02, tall + 0.04)], *sorted((s * half, s * (half + 0.10))), plane="x")
    block(p, CHROME, (-half, front - 0.07, floor + 0.01), (half, front + 0.01, floor + 0.04))
    lib.lathe(p, STEEL, [(-half, 0.17), (half, 0.17)], centre=(back - 0.46, floor + 0.44), axis="x", n=8)
    count = round(half * 2.6)
    for k in range(count):                                                      # turns of the auger, left and right handed toward the middle
        x = half * (0.14 + 0.82 * k / (count - 1))
        for s in SIDES:
            lib.lathe(p, STEEL, [(s * x - 0.018, 0.25), (s * x + 0.018, 0.25)], centre=(back - 0.46, floor + 0.44), axis="x", n=8)


def reel(p, half, at, radius, colour, bat, back, bats=6):
    """The turning frame over a header that bends the grain in: bats on spokes, on two arms from the header's back wall. back = (y, z) of their feet."""
    y, z = at
    turns = [2 * pi * (k + 0.25) / bats for k in range(bats)]
    rod(p, STEEL, (-half - 0.05, y, z), (half + 0.05, y, z), 0.045, n=6)
    for a in turns:
        cy, cz = y + radius * cos(a), z + radius * sin(a)
        p.box(bat, (0, cy, cz), (2 * half, 0.030, 0.13), rot=(0, 0, 0))
        for k in range(4):
            rod(p, colour, (half * (-0.96 + 0.64 * k), y, z), (half * (-0.96 + 0.64 * k), cy, cz), 0.018, n=3)
    for s in SIDES:
        sweep(p, colour, [(s * (half + 0.05), *back), (s * (half + 0.05), (back[0] + y) / 2, max(back[1], z) + 0.16), (s * (half + 0.05), y, z)], 0.045, n=4)


def tank(p, colour, half, ys, zs, flare, heap=0.16):
    """An open bin with grain in it. flare = how much wider its rim is than its foot."""
    (y0, y1), (z0, z1) = ys, zs
    def ring(out, z):
        return [(-half - out, y0 - out, z), (half + out, y0 - out, z), (half + out, y1 + out, z), (-half - out, y1 + out, z)]
    lib.skin(p, colour, [ring(0.0, z0), ring(flare, z1), ring(flare - 0.05, z1), ring(flare * 0.6 - 0.05, z0 + (z1 - z0) * 0.6)])
    y = (y0 + y1) / 2
    lib.skin(p, GRAIN, [ring(flare * 0.6 - 0.07, z0 + (z1 - z0) * 0.55), ring(flare * 0.75 - 0.07, z0 + (z1 - z0) * 0.74), [(a * 0.35, y + (b - y) * 0.35, z1 + heap - 0.10) for a, b, _ in ring(0.0, z0)]])


# ===== Boats on trailers ============================================================================================
def boat(p, hues, rows, floor, wall=0.09):
    """An open boat with a keel, bow at -Y. rows = (y, half-width, height of the edge, height where side and bottom meet, height of the keel);
    hues = (bottom, sides, inside)."""
    bottom, side, inner = hues
    def half(y, x, edge, turn, keel):
        return [(0.0, y, keel), (x * 0.86, y, turn), (x, y, edge), (max(x - wall, 0.015), y, edge), (max(x - wall, 0.015) * 0.9, y, max(floor, turn + 0.04))]
    rings = []
    for k, row in enumerate(rows):
        push = {0: wall, len(rows) - 1: -wall}.get(k, 0.0)
        right = [(x, y + (push if i > 2 else 0.0), z) for i, (x, y, z) in enumerate(half(*row))]
        rings.append(right + [(-x, y, z) for x, y, z in right[:0:-1]])
    hue = (bottom, side, side, inner, inner, inner, side, side, bottom)
    inlay.shell(p, rings[::-1], lambda band, k: hue[k])
    for ring, turn in ((rings[0], -1), (rings[-1], 1)):                         # bow and stern: outside, edge and inside
        for a, b, c, d, colour in ((0, 1, 8, 0, bottom), (1, 2, 7, 8, side), (2, 3, 6, 7, side), (3, 4, 5, 6, inner)):
            corners = [ring[i] for i in dict.fromkeys((a, b, c, d))]
            inlay.face(p, colour, corners[::-turn])


def foredeck(p, colour, rows, share=0.97):
    """The closed deck before the cockpit. rows as in `boat`."""
    lib.skin(p, colour, [[(x * share * 0.97, y, z - 0.04), (-x * share * 0.97, y, z - 0.04), (-x * share, y, z + 0.015), (0.0, y, z + 0.05), (x * share, y, z + 0.015)] for y, x, z, *_ in rows])


def outboard(p, at, colour, size=1.0, tilt=0.45):
    """An outboard motor, tilted up as on the road: bracket, cowling, leg, propeller. at = the top of the stern."""
    x, y, z = at
    def spot(back, up):                                                         # in the motor's own frame, turned by tilt about the bracket
        return (x, y + size * (back * cos(tilt) - up * sin(tilt)), z + size * (back * sin(tilt) + up * cos(tilt)))
    block(p, STEEL, (x - 0.13 * size, y - 0.06, z - 0.24 * size), (x + 0.13 * size, y + 0.10 * size, z + 0.05))
    rod(p, STEEL, (x, y + 0.05, z), spot(0.30, 0.20), 0.07 * size, n=5)

    def slab(hue, pts, half):
        lib.prism(p, hue, [spot(a, b)[1:] for a, b in pts], x - half * size, x + half * size, bevel=0.02 * size, plane="x")
    slab(colour, [(0.06, 0.10), (0.02, 0.42), (0.14, 0.56), (0.50, 0.52), (0.56, 0.14)], 0.17)
    slab(STEEL, [(0.14, 0.14), (0.20, -0.62), (0.16, -0.84), (0.34, -0.80), (0.44, -0.56), (0.44, 0.14)], 0.055)
    rod(p, STEEL, spot(0.12, -0.58), spot(0.52, -0.58), 0.055 * size, n=6)
    a, b = spot(0.49, -0.58), spot(0.52, -0.58)
    for s in (0.0, 2 * pi / 3, 4 * pi / 3):
        q = spot(0.50, -0.58 + 0.17 * cos(s))
        sweep(p, CHROME, [(a[0], (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), (x + 0.17 * size * sin(s), q[1], q[2])], [0.030 * size, 0.045 * size], n=3)


def trailer(p, colour, long, axles, wheels, guards, tail, beds, bow):
    """A boat trailer: two rails that meet at the coupler, cross bars, padded beds under the hull, a winch post at the bow, wheels under guards, lamps.
    long = (y of the coupler, where the rails are apart, rear end); wheels = (x, radius, width); guards = their color; tail = half the width of the lamp board; beds = the height of the pads' middle;
    bow = (y, z) of the roller that the bow leans on."""
    (front, split, back), (x, radius, width) = long, wheels
    for s in SIDES:
        sweep(p, colour, [(s * 0.05, front + 0.12, 0.46), (s * 0.58, split, 0.46), (s * 0.58, back, 0.46)], 0.050, n=4)
        rod(p, "fabric_grey", (s * 0.40, split + 0.35, beds), (s * 0.40, back - 0.06, beds), 0.060, n=4)
        for y in (split + 0.5, back - 0.35):
            rod(p, colour, (s * 0.40, y, 0.47), (s * 0.40, y, beds), 0.030, n=4)
        mudguard(p, guards, sorted((s * (x - width * 0.62), s * (x + width * 0.62))), (axles[-1], radius), radius + 0.07, (0.04, 0.96), n=6, ahead=axles[-1] - axles[0])
        for y in axles:
            wheel(p, (s * x, y, radius), radius, width, CHROME, n=12)
        for y in axles:
            rod(p, colour, (s * 0.55, y, 0.46), (s * x, y, radius * 2 + 0.085), 0.025, n=4)
        p.box(REAR, (s * (tail - 0.12), back + 0.055, 0.50), (0.22, 0.05, 0.11))
    for y in (split, back - 0.35, split + 0.5):
        rod(p, colour, (-0.58, y, 0.46), (0.58, y, 0.46), 0.040, n=4)
    for y in axles:
        axle(p, y, radius, x, 0.035)
        for s in SIDES:
            block(p, STEEL, (s * 0.58 - 0.03, y - 0.07, radius - 0.03), (s * 0.58 + 0.03, y + 0.07, 0.45))
    block(p, colour, (-tail, back - 0.02, 0.43), (tail, back + 0.04, 0.57))
    block(p, CHROME, (-0.06, front, 0.42), (0.06, front + 0.26, 0.54), cut=0.02)
    rod(p, colour, (0.0, front + 0.70, 0.46), (0.0, *bow), 0.040, n=4)
    rod(p, colour, (-0.28, front + 0.70, 0.46), (0.28, front + 0.70, 0.46), 0.035, n=4)
    rod(p, STEEL, (-0.10, *bow), (0.10, *bow), 0.050, n=6)
    rod(p, STEEL, (0.12, front + 0.42, 0.44), (0.12, front + 0.42, 0.10), 0.030, n=5)                # the jockey wheel's leg
    rod(p, STEEL, (0.0, front + 0.42, 0.46), (0.14, front + 0.42, 0.42), 0.030, n=4)
    wheel(p, (0.12, front + 0.42, 0.10), 0.10, 0.07, STEEL, n=8)


__all__ = ["AMBER", "BLACK", "CHROME", "GRAIN", "LAMP", "REAR", "SIDES", "STEEL", "TYRE", "WHITE", "axle", "block", "boat", "container", "era", "field_wheel", "foredeck",
           "glass_cab", "header", "helm", "inlay", "lib", "mudguard", "outboard", "picture", "picture_back", "picture_front", "rail", "ram", "reel", "rod", "seat", "steps",
           "strip", "sweep", "tank", "trailer", "turned", "wheel"]
