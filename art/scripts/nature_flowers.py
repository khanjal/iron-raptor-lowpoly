"""Wildflowers: the 28 models of group 7 (docs/assets/briefs/nature-ground.md).

Run:  blender --python art/scripts/nature_flowers.py
Every part is one closed solid. Petals, leaflets and lobed leaves are `plate`s: a rim, one point under it and (when cupped) one
point in its hollow. Stems, blades and plain leaves come from scatter_lib. Stems and blades go to z = -0.05 (patches -0.08, 2 m
-0.12). Singles and clumps are then stretched in z to the height in the brief, patches in x and y to their footprint.
Flower heads are up to 1.8 times real size.

Parts of each kind (part, size in m, what it attaches to):
  Daisy      stem 0.26-0.3 (ground); 11-12 white rays, head 0.075 across (stem tip); domed yellow centre 0.027 (on the rays);
             spoon leaves 0.07-0.1 (stem foot and stem); bud 0.02 on a side stalk (02)
  Poppy      curved stems 0.3-0.45 (ground); 4 bowl petals, head 0.13 (stem tip); black centre 0.03 (in the bowl); hanging hairy
             bud 0.035 (hooked stalk); seed capsule 0.025 with a flat lid (stem tip, 02 and 03); cut leaves 0.11 (stem foot)
  Clover     stems 0.1, 5 mm thick (ground); globe 0.027 with a short nub of a floret on each face (stem tip); three leaflets 0.028 with a pale
             chevron (petiole tip); petioles 0.05-0.08 (ground)
  Cornflower thin stems 0.5 (ground); egg bulb 0.026 x 0.035 of two greens (stem tip); 8 fringed rays and 5 short ones, head
             0.075 (bulb top); narrow grey-green blades and leaves (ground, stem)
  Buttercup  forked stems 0.3-0.35 (ground); 5 cupped petals, head 0.05 (stem tip); centre 0.016 (in the cup); leaves of five
             lobes 0.07 (petiole tip)
  Lupin      stem 0.5 (ground); spire core 0.3 (stem top); whorls of florets 0.05 round the core; wheels of 7 fingers 0.09
             (petiole tip); petioles 0.1-0.2 (ground)
  Goldenrod  stems 0.6-0.9 (ground); plume about 0.25 x 0.2: 6-10 lumpy sprays 0.06-0.15 long, 0.035 thick, shortest at the
             top, arching out and drooping (stem); 02 bends over above the middle and forks into three smaller plumes; 8-18 narrow leaves 0.07-0.15, longest in the middle (stem)
  Yarrow     stem 0.45 (ground); forked stalks (stem top); 5-6 domed clusters 0.05 in one flat plate 0.14 (stalk tips);
             feathery leaves of a midrib and small points (ground, stem)
  Patches    drifts of one kind on their own stems, clumps of grass blades between them; daisy: 8 separate white petals and a
             small yellow pyramid (38-54 triangles); cornflower: 7 widening petals in a shallow bowl, violet middle (34); 02-04:
             overlapping drifts of 3-5 heads, a poppy or buttercup one solid of 16-20 triangles (a goldenrod plume three
             small sprays), grass in single spikes (02 and 03: uneven clumps of 2-7; 04: threes)
"""

from math import atan2, cos, pi, radians, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import scatter_lib as sc
from fresh_lib import Prop
from mathutils import Vector

GRASS, DEEP, STEM = "grass", "leaf_dark", "corn_green"
WHITE, YELLOW, RED, BLUE = "label_white", "paint_yellow", "label_red", "wing_blue"
BLACK, PINK, GOLD, CREAM = "black", "pink", "golden", "cream"
VIOLET, PLUM = "alien_violet", "grape_purple"
GREY_GREEN, PALE_GREEN = "fabric_green", "siding_green"
LIME = "corn_leaf"
DEPTH = 0.05
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


# ---- shared helpers ----------------------------------------------------------------------------------------------------------------

def out(angle, reach, z=0.0):
    return sc.bearing(angle) * reach + Vector((0, 0, z))


def frame(axis, turn=0.0):
    """Two directions across `axis`, the first turned by `turn` round it, and the axis itself."""
    axis = Vector(axis).normalized()
    side = axis.cross(Vector((0, 1, 0)))
    side.normalize()
    over = axis.cross(side)
    return side * cos(turn) + over * sin(turn), over * cos(turn) - side * sin(turn), axis


def tipped(azimuth, degrees):
    """The axis of a head tilted `degrees` off the vertical towards `azimuth`."""
    return out(azimuth, sin(radians(degrees)), cos(radians(degrees)))


def plate(rim, colour, thick, mid=None, up=UP):
    """A thin closed solid: the loop `rim`, a point `thick` below its middle and, when it is cupped, the point `mid` over that one.
    Without `mid` the rim is flat and the top is a fan from its first point."""
    shell = sc.ThinShell()
    ids = [shell.vert(pt) for pt in rim]
    n = len(ids)
    under = shell.vert((mid if mid is not None else sum(rim, Vector()) / n) - up * thick)
    if mid is None:
        for k in range(1, n - 1):
            shell.face((ids[0], ids[k], ids[k + 1]), colour)
    else:
        top = shell.vert(mid)
        for k in range(n):
            shell.face((top, ids[k], ids[(k + 1) % n]), colour)
    for k in range(n):
        shell.face((under, ids[(k + 1) % n], ids[k]), colour)
    return shell


def petal(centre, axes, angle, radius, shape, colour, lift=0.0, mid=None, thick=0.06, roll=0.0):
    """A petal of `shape`, points (out, across, up) in head radii, turned by `angle` round the head's axis. `roll` raises one side."""
    side, over, axis = axes
    way = side * cos(angle) + over * sin(angle)
    across = axis.cross(way)
    base = centre + axis * lift

    def spot(u, v, h):
        return base + (way * u + across * v + axis * (h + roll * v)) * radius
    return plate([spot(*pt) for pt in shape], colour, thick * radius, mid=spot(*mid) if mid else None, up=axis)


def dome(centre, axes, radius, colour, rise, sides=6, rings=True, under=0.5, scallop=1.0):
    """A raised flower centre: a rim, a shoulder ring, the top and a point underneath."""
    side, over, axis = axes
    shell = nat.Shell()

    def ring(r, h):
        return [shell.vert(centre + (side * cos(2 * pi * k / sides) + over * sin(2 * pi * k / sides)) * r *
                           (scallop if k % 2 else 1.0) + axis * h) for k in range(sides)]
    rows = [ring(radius, 0.0)] + ([ring(radius * 0.7, rise * 0.75)] if rings else [])
    top, low = shell.vert(centre + axis * rise), shell.vert(centre - axis * radius * under)
    for k in range(sides):
        j = (k + 1) % sides
        shell.face((low, rows[0][j], rows[0][k]), colour)
        shell.face((top, rows[-1][k], rows[-1][j]), colour)
        for a, b in zip(rows, rows[1:]):
            shell.face((a[k], a[j], b[j], b[k]), colour)
    return shell


def tet(points, colour):
    """A solid of four corners."""
    shell = sc.ThinShell()
    v = [shell.vert(pt) for pt in points]
    for a, b, c in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)):
        shell.face((v[a], v[b], v[c]), colour)
    return shell


def stem_line(at, angle, lean, height, rng, bend=12):
    """The points of a stem from the root at `at`: a gentle curve leaning towards `angle`."""
    ground = Vector((at.x, at.y, 0.0))
    middle = ground + out(angle, height * 0.55 * sin(radians(lean)), height * 0.55)
    end = middle + out(angle + rng.uniform(-0.3, 0.3), height * 0.45 * sin(radians(lean + bend)), height * 0.45)
    return [ground - UP * DEPTH, ground, middle, end]


def stalk(points, radius=0.0045, colour=STEM, taper=0.75):
    return sc.stalk(points, radius, colour, taper=taper)


def on(points, z):
    """The point of a stem at height `z`."""
    for a, b in zip(points, points[1:]):
        if b.z >= z > a.z:
            return a.lerp(b, (z - a.z) / (b.z - a.z))
    return points[-1].copy()


def arch(start, angle, length, up, down, floor=0.006):
    """The midrib of a leaf from `start`: out towards `angle`, rising `up` degrees, then falling to `down` degrees at its end."""
    first, second = radians(up), radians(down)
    middle = start + out(angle, length * 0.55 * cos(first), length * 0.55 * sin(first))
    end = middle + out(angle, length * 0.45 * cos(second), length * 0.45 * sin(second))
    end.z = max(end.z, floor)
    return [start, middle, end]


def leaf(start, angle, long, width, outline, rng, up=(15, 45), down=(-30, 0), greens=(GRASS, DEEP)):
    path = arch(start, angle, long, rng.uniform(*up), rng.uniform(*down))
    return sc.leaf(path, outline, width, (greens[0], greens[1], greens[1], greens[0]), fold=0.34)


def crown(at, radius=0.012):
    """The root knot the leaves start in."""
    return sc.spindle(Vector((at.x, at.y, -DEPTH)), Vector((at.x, at.y, 0.016)), radius, STEM, sides=4, waists=(0.82,))


def scatter_feet(count, radius, rng):
    """`count` root places of a clump, unevenly round its middle."""
    spots = [Vector((0, 0, 0))]
    turn = rng.uniform(0, 2 * pi)
    for k in range(1, count):
        spots.append(out(turn + k * 2.3 + rng.uniform(-0.3, 0.3), radius * rng.uniform(0.6, 1.0)))
    return spots


def away(spot, rng):
    """The direction a plant of a clump leans: outwards from the middle."""
    if spot.length < 1e-4:
        return rng.uniform(0, 2 * pi)
    return atan2(spot.y, spot.x)


# ---- daisy -------------------------------------------------------------------------------------------------------------------------

SPOON = ((0.45, 0.34), (0.78, 1.0))


def daisy_head(tip, axis, radius, rays, rng, cup=0.1, simple=False):
    """Narrow white rays with rounded ends round a raised yellow dome."""
    axes = frame(axis, rng.uniform(0, 2 * pi))
    centre = tip + axes[2] * 0.001
    shells = []
    for k in range(rays):
        long = rng.uniform(0.88, 1.06)
        h = cup * rng.uniform(0.6, 1.5)
        wide = 0.21 if simple else 0.17
        if simple:
            shape = ((0.15, 0, 0), (0.86 * long, wide, h), (1.02 * long, -wide * 0.35, h * 1.15), (0.72 * long, -wide, h * 0.8))
        else:
            shape = ((0.15, 0, 0), (0.74 * long, wide, h * 0.7), (0.99 * long, wide * 0.55, h), (1.02 * long, -wide * 0.55, h),
                     (0.74 * long, -wide, h * 0.7))
        angle = k * 2 * pi / rays + rng.uniform(-0.07, 0.07)
        shells.append(petal(centre, axes, angle, radius, shape, WHITE, lift=0.05 * radius * (k % 2), thick=0.09))
    middle = centre + axes[2] * radius * 0.07
    shells.append(dome(middle, axes, radius * 0.36, YELLOW, radius * 0.34, rings=not simple, under=0.9))
    return shells


def daisy_leaves(at, count, long, rng, turn):
    return [leaf(Vector((at.x, at.y, 0.008)), turn + k * sc.GOLDEN + rng.uniform(-0.3, 0.3), long * rng.uniform(0.7, 1.1),
                 long * 0.34, SPOON, rng, greens=((GRASS, DEEP), (DEEP, GRASS))[k % 2]) for k in range(count)]


def daisy_01(rng):
    main = stem_line(Vector((0, 0, 0)), 0.3, 7, 0.27, rng, bend=8)
    shells = [stalk(main, 0.0052)] + daisy_head(main[-1], tipped(4.9, 28), 0.044, 12, rng)
    shells += daisy_leaves(Vector((0, 0, 0)), 4, 0.13, rng, 0.4)
    for angle, z in ((2.6, 0.07), (5.6, 0.13)):
        shells.append(leaf(on(main, z), angle, 0.06, 0.018, SPOON, rng, up=(35, 55), down=(5, 25)))
    return shells


def daisy_02(rng):
    """A younger plant: the rays still cupped, a bud on a side stalk."""
    main = stem_line(Vector((0, 0, 0)), 3.4, 5, 0.24, rng, bend=6)
    shells = [stalk(main, 0.0052)] + daisy_head(main[-1], tipped(5.3, 20), 0.038, 11, rng, cup=0.42)
    start = on(main, 0.09)
    end = start + Vector((0.055, -0.015, 0.085))
    shells.append(stalk([start, start + Vector((0.04, -0.01, 0.035)), end], 0.004))
    shells.append(sc.spindle(end - UP * 0.008, end + UP * 0.016, 0.012, STEM, sides=4))
    shells.append(sc.spindle(end + UP * 0.006, end + UP * 0.028, 0.007, WHITE))
    return shells + daisy_leaves(Vector((0, 0, 0)), 5, 0.12, rng, 1.4)


def daisy_03(rng):
    shells = []
    highs = (0.29, 0.25, 0.21, 0.26, 0.17)
    for n, (spot, high) in enumerate(zip(scatter_feet(5, 0.085, rng), highs)):
        lean = away(spot, rng)
        main = stem_line(spot, lean, 9, high, rng, bend=6)
        shells.append(stalk(main))
        shells += daisy_head(main[-1], tipped(lean if n else 4.6, 24), 0.036, 9, rng, cup=0.12 + 0.2 * (n == 4), simple=True)
        shells += daisy_leaves(spot, 2 + (n < 2), 0.11, rng, n * 1.7)
    return shells


# ---- poppy -------------------------------------------------------------------------------------------------------------------------

CUT = ((0.3, 0.95), (0.42, 0.3), (0.66, 0.8))


def poppy_petal(rng, cup, fine):
    """One broad bowl petal, its edge a little crumpled; (rim, hollow)."""
    def j():
        return rng.uniform(-0.07, 0.07)
    if fine:
        rim = ((0.06, 0, 0), (0.46, 0.56, 0.3 * cup), (0.84, 0.74, 0.68 * cup + j()), (1.0, 0.3, 0.78 * cup + j()),
               (0.9, 0, 0.68 * cup), (1.02, -0.3, 0.8 * cup + j()), (0.84, -0.74, 0.66 * cup + j()), (0.46, -0.56, 0.3 * cup))
    else:
        rim = ((0.06, 0, 0), (0.62, 0.7, 0.45 * cup), (1.0, 0.34, 0.75 * cup + j()), (0.94, -0.06, 0.66 * cup),
               (1.0, -0.4, 0.75 * cup + j()), (0.62, -0.7, 0.45 * cup))
    return rim, (0.52, 0, 0.17 * cup)


def poppy_head(tip, axis, radius, rng, cup=1.1, fine=True):
    axes = frame(axis, rng.uniform(0, 2 * pi))
    centre = tip + axes[2] * 0.004
    shells = []
    for k in range(4):
        rim, hollow = poppy_petal(rng, cup * (1.0 if k % 2 else 0.8), fine)
        shells.append(petal(centre, axes, k * pi / 2 + rng.uniform(-0.1, 0.1), radius * (0.92 if k % 2 else 1.02), rim, RED,
                            lift=radius * 0.07 * (k % 2), mid=hollow, thick=0.05))
    shells.append(dome(centre + axes[2] * radius * 0.17, axes, radius * 0.27, BLACK, radius * 0.27, rings=fine, under=1.05))
    return shells


def poppy_bud(start, angle, rise, rng, hairs=3):
    """A hooked stalk with a hairy bud hanging from it."""
    top = start + out(angle, 0.03, rise)
    neck = top + out(angle, 0.035, 0.008)
    end = neck + out(angle, 0.012, -0.02)
    shells = [stalk([start, top, neck, end], 0.0042, taper=0.9)]
    tail = end + out(angle, 0.008, -0.044)
    shells.append(sc.spindle(end + UP * 0.003, tail, 0.0135, STEM, sides=4, waists=(0.35, 0.75)))
    middle = end.lerp(tail, 0.5)
    for k in range(hairs):
        way = out(angle + (k - 1) * 1.7 + rng.uniform(-0.3, 0.3), 1.0, 0.3).normalized()
        shells.append(sc.needle(middle + way * 0.006, middle + way * 0.022, 0.006, GRASS))
    return shells


def capsule(tip):
    """The seed head: a ribbed barrel under a flat lid."""
    axes = frame((0.08, -0.05, 1))
    base = tip - UP * 0.004
    return [sc.spindle(base, base + UP * 0.038, 0.015, STEM, sides=4, waists=(0.35, 0.8)),
            dome(base + UP * 0.033, axes, 0.015, GRASS, 0.008, sides=4, rings=False, under=0.3)]


def poppy_leaves(at, count, long, rng, turn):
    return [leaf(Vector((at.x, at.y, 0.008)), turn + k * sc.GOLDEN + rng.uniform(-0.3, 0.3), long * rng.uniform(0.75, 1.15),
                 long * 0.5, CUT, rng, up=(30, 60), down=(-20, 15), greens=((GRASS, DEEP), (STEM, GRASS))[k % 2])
            for k in range(count)]


def poppy_01(rng):
    main = stem_line(Vector((0, 0, 0)), 0.5, 6, 0.4, rng, bend=8)
    shells = [stalk(main, 0.005)] + poppy_head(main[-1], tipped(4.8, 30), 0.068, rng)
    shells += poppy_bud(on(main, 0.14), 3.4, 0.14, rng)
    return shells + poppy_leaves(Vector((0, 0, 0)), 4, 0.18, rng, 1.0)


def poppy_02(rng):
    """A shorter plant: a flower just opened to a deep cup, a bud and a seed capsule."""
    main = stem_line(Vector((0, 0, 0)), 2.9, 8, 0.33, rng, bend=4)
    shells = [stalk(main, 0.005)] + poppy_head(main[-1], tipped(5.5, 18), 0.052, rng, cup=1.35)
    other = stem_line(Vector((0.008, 0, 0)), 0.2, 18, 0.34, rng, bend=2)
    shells.append(stalk(other, 0.0045))
    shells += capsule(other[-1])
    shells += poppy_bud(on(main, 0.08), 4.4, 0.09, rng, hairs=0)
    return shells + poppy_leaves(Vector((0, 0, 0)), 2, 0.19, rng, 2.2)


def poppy_03(rng):
    shells, stems = [], []
    feet = scatter_feet(4, 0.09, rng)
    for n, (spot, high) in enumerate(zip(feet, (0.41, 0.33, 0.27, 0.35))):
        lean = away(spot, rng)
        main = stem_line(spot, lean, 10, high, rng, bend=6)
        stems.append(main)
        shells.append(stalk(main))
        shells += poppy_head(main[-1], tipped(lean if n else 4.7, 26), 0.06 - 0.005 * (n == 2), rng, cup=1.05 + 0.35 * (n == 2),
                             fine=False)
        shells += poppy_leaves(spot, 3, 0.15, rng, n * 1.9)
    shells += poppy_bud(on(stems[0], 0.1), 2.2, 0.14, rng, hairs=1)
    other = stem_line(feet[1] + Vector((0.008, 0.006, 0)), 1.2, 16, 0.3, rng, bend=2)
    shells.append(stalk(other, 0.0042))
    return shells + capsule(other[-1])


# ---- clover ------------------------------------------------------------------------------------------------------------------------

def clover_head(tip, radius, rng, sides=5, studded=3):
    """A round globe of small florets, white below and pink above: a ball whose faces in `studded` bands each rise to a short nub
    that points up and out."""
    centre = tip + UP * radius * 0.85
    turn = rng.uniform(0, 2 * pi)
    shell = sc.ThinShell()
    rows = []
    for n, (z, r) in enumerate(((-0.55, 0.8), (0.12, 0.98), (0.72, 0.68))):
        rows.append([shell.vert(centre + out(turn + (k + 0.5 * n) * 2 * pi / sides, r * radius, z * radius)) for k in range(sides)])
    low, top = shell.vert(centre - UP * radius * 0.9), shell.vert(centre + UP * radius)
    faces = [face for k, j in ((k, (k + 1) % sides) for k in range(sides))
             for face in ((0, (low, rows[0][j], rows[0][k]), WHITE),
                          (1, (rows[0][k], rows[0][j], rows[1][j], rows[1][k]), WHITE),
                          (2, (rows[1][k], rows[1][j], rows[2][j], rows[2][k]), PINK),
                          (3, (rows[2][k], rows[2][j], top), PINK))]
    for band, corners, colour in faces:
        if band < 4 - studded:
            shell.face(corners, colour)
            continue
        middle = sum((shell.verts[i] for i in corners), Vector()) / len(corners)
        lift = ((middle - centre).normalized() + UP * 0.7).normalized()
        nub = shell.vert(middle + lift * radius * 0.36)
        for a, b in zip(corners, corners[1:] + corners[:1]):
            shell.face((a, b, nub), colour)
    return [shell]


def leaflet(base, way, normal, long, fine):
    """One clover leaflet, notched at its end, with a pale chevron in its surface."""
    across = normal.cross(way).normalized()

    def spot(u, v, h=0.0):
        return base + way * u * long + across * v * long + normal * h * long
    shell = sc.ThinShell()
    foot = shell.vert(spot(0, 0))
    low, high = shell.vert(spot(0.54, 0, 0.05)), shell.vert(spot(0.69, 0, 0.06))
    tip = shell.vert(spot(0.9 if fine else 1.0, 0, 0.1))
    rims = []
    for sign in (1, -1):
        if fine:
            rims.append([shell.vert(spot(0.5, sign * 0.53, 0.12)), shell.vert(spot(0.95, sign * 0.42, 0.14))])
        else:
            rims.append([shell.vert(spot(0.66, sign * 0.55, 0.13))])
    under = shell.vert(spot(0.55, 0, -0.07))
    for rim in rims:
        near, far = rim[0], rim[-1]
        shell.face((foot, near, low), GRASS)
        shell.face((near, high, low), LIME)
        if fine:
            shell.face((near, far, high), GRASS)
        shell.face((far, tip, high), DEEP if fine else GRASS)
    loop = [foot] + rims[0] + [tip] + rims[1][::-1]
    for a, b in zip(loop, loop[1:] + loop[:1]):
        shell.face((under, b, a), DEEP)
    return shell


def trefoil(at, angle, high, reach, long, rng, fine):
    """A petiole from the ground and its three leaflets."""
    ground = Vector((at.x, at.y, 0))
    end = ground + out(angle, reach, high)
    shells = [sc.needle(ground - UP * (DEPTH - 0.002), end + out(angle, 0.004, 0.003), 0.0058, LIME)]
    normal = tipped(angle, rng.uniform(5, 25))
    turn = angle + rng.uniform(-0.5, 0.5)
    for k in range(3):
        way = out(turn + k * 2 * pi / 3, 1.0)
        way = (way - normal * way.dot(normal)).normalized()
        shells.append(leaflet(end - way * 0.002, way, normal, long * rng.uniform(0.9, 1.08), fine))
    return shells


def clover_stem(at, angle, high, rng, radius=0.0031):
    points = stem_line(at, angle, 10, high, rng, bend=14)
    return points, stalk(points, radius, LIME, taper=0.9)


def short_of(points):
    """A clover stem of two pieces, without the root's own ring."""
    return stalk([points[0], points[2], points[3]], 0.0031, LIME, taper=0.9)


def clover_01(rng):
    points, stem = clover_stem(Vector((0, 0, 0)), 5.4, 0.082, rng)
    shells = [stem] + clover_head(points[-1] - UP * 0.003, 0.0135, rng)
    for angle, high, reach in ((0.4, 0.07, 0.05), (2.5, 0.046, 0.058), (4.0, 0.058, 0.043)):
        shells += trefoil(Vector((0, 0, 0)), angle, high, reach, 0.036, rng, True)
    return shells


def clover_02(rng):
    """One full head and one young one, fewer leaves."""
    points, _ = clover_stem(Vector((0, 0, 0)), 1.0, 0.085, rng)
    shells = [short_of(points)] + clover_head(points[-1] - UP * 0.003, 0.013, rng)
    other, _ = clover_stem(Vector((0.004, 0, 0)), 3.6, 0.052, rng)
    shells += [short_of(other)] + clover_head(other[-1] - UP * 0.003, 0.01, rng, sides=4, studded=2)
    for angle, high, reach in ((5.2, 0.05, 0.055), (2.2, 0.064, 0.048)):
        shells += trefoil(Vector((0, 0, 0)), angle, high, reach, 0.036, rng, True)
    return shells


def clover_03(rng):
    shells = []
    for n, (spot, high) in enumerate(zip(scatter_feet(4, 0.075, rng), (0.088, 0.072, 0.06, 0.078))):
        lean = away(spot, rng)
        points, stem = clover_stem(spot, lean, high, rng)
        shells += [stem] + clover_head(points[-1] - UP * 0.003, 0.0128, rng, sides=4)
        for k in range(2 + (n < 1)):
            shells += trefoil(spot, lean + 1.3 + k * 2.4 + rng.uniform(-0.4, 0.4), rng.uniform(0.03, 0.065),
                              rng.uniform(0.035, 0.065), 0.034, rng, False)
    return shells


# ---- cornflower --------------------------------------------------------------------------------------------------------------------

def bulb(base, axis, radius, high, sides=5):
    """The scaly egg under the flower: faces in two greens."""
    side, over, axis = frame(axis)

    def ring(r, h):
        return [base + (side * cos(2 * pi * k / sides) + over * sin(2 * pi * k / sides)) * r + axis * h for k in range(sides)]
    rings = [ring(radius * 0.4, 0.0), ring(radius, high * 0.42), ring(radius * 0.6, high)]
    return nat.Shell().loft(rings, lambda segment, k: STEM if (segment + k) % 2 else PALE_GREEN, caps=(STEM, STEM))


def blue_ray(centre, axes, angle, radius, rng, fine):
    """A ray that widens from a narrow foot to a fringed end."""
    rise = rng.uniform(0.25, 0.5)
    if fine:
        flat = ((0.08, 0), (0.7, 0.23), (1.04, 0.3), (0.82, 0.06), (1.08, -0.1), (0.72, -0.23))
    else:
        flat = ((0.08, 0), (1.0, 0.3), (0.74, 0.0), (1.04, -0.28))
    return petal(centre, axes, angle, radius, [(u, v, rise * u) for u, v in flat], BLUE, thick=0.11)


def cornflower_head(tip, axis, radius, rays, rng, fine=True):
    axes = frame(axis, rng.uniform(0, 2 * pi))
    shells = [bulb(tip - axes[2] * 0.004, axes[2], radius * 0.36, radius * 0.95, sides=5 if fine else 4)]
    centre = tip + axes[2] * radius * 0.82
    for k in range(rays):
        shells.append(blue_ray(centre, axes, k * 2 * pi / rays + rng.uniform(-0.15, 0.15), radius * rng.uniform(0.9, 1.08), rng,
                               fine))
    if fine:
        for k in range(5):
            angle = k * 2 * pi / 5 + 0.3
            shape = ((0.0, 0.0, 0.0), (0.55, 0.14, 0.5), (0.5, -0.14, 0.56))
            shells.append(petal(centre, axes, angle, radius, shape, VIOLET, thick=0.14))
    else:
        shells.append(dome(centre + axes[2] * radius * 0.06, axes, radius * 0.3, VIOLET, radius * 0.3, sides=4, rings=False))
    return shells


def thin_blade(at, angle, lean, high, width, rng):
    """A narrow arching leaf from the ground."""
    bend = radians(lean)
    points = sc.path_points(Vector((at.x, at.y, 0)) + out(angle, 0.002), angle, [bend, bend + radians(rng.uniform(25, 40))],
                            [0.55, 0.45], high)
    return sc.blade(points, width, DEPTH, GREY_GREEN)


def thin_leaves(points, places, long, rng):
    return [leaf(on(points, z), angle, long * rng.uniform(0.8, 1.15), 0.022, ((0.45, 1.0),), rng, up=(45, 65), down=(15, 40),
                 greens=(GREY_GREEN, GREY_GREEN)) for angle, z in places]


def cornflower_01(rng):
    main = stem_line(Vector((0, 0, 0)), 0.4, 5, 0.49, rng, bend=6)
    shells = [stalk(main, 0.0046, PALE_GREEN)] + cornflower_head(main[-1], tipped(4.7, 30), 0.05, 8, rng)
    shells += thin_leaves(main, ((2.2, 0.12), (5.2, 0.2), (0.8, 0.29)), 0.14, rng)
    for angle, lean, high in ((1.2, 28, 0.17), (3.3, 36, 0.14), (5.6, 22, 0.2)):
        shells.append(thin_blade(Vector((0, 0, 0)), angle, lean, high * 1.2, 0.025, rng))
    return shells


def cornflower_02(rng):
    """A branched plant: one flower and a bud still closed."""
    main = stem_line(Vector((0, 0, 0)), 3.1, 4, 0.46, rng, bend=6)
    shells = [stalk(main, 0.0046, PALE_GREEN)] + cornflower_head(main[-1], tipped(5.4, 24), 0.045, 7, rng)
    start = on(main, 0.2)
    end = start + Vector((0.09, -0.02, 0.2))
    shells.append(stalk([start, start + Vector((0.065, -0.014, 0.07)), end], 0.004, PALE_GREEN))
    shells.append(bulb(end - UP * 0.004, (0.1, -0.05, 1), 0.015, 0.038))
    shells.append(sc.spindle(end + UP * 0.028, end + UP * 0.052, 0.008, BLUE))
    shells += thin_leaves(main, ((0.6, 0.08), (2.4, 0.15), (4.3, 0.24), (1.6, 0.32)), 0.14, rng)
    return shells


def cornflower_03(rng):
    shells = []
    for n, (spot, high) in enumerate(zip(scatter_feet(5, 0.085, rng), (0.5, 0.42, 0.36, 0.45, 0.31))):
        lean = away(spot, rng)
        main = stem_line(spot, lean, 9, high, rng, bend=4)
        shells.append(stalk(main, 0.0042, PALE_GREEN))
        shells += cornflower_head(main[-1], tipped(lean if n else 4.7, 26), 0.043, 8, rng, fine=False)
        shells += thin_leaves(main, ((lean + 1.8, high * 0.2), (lean - 1.8, high * 0.42)), 0.13, rng)
        if n < 3:
            shells.append(thin_blade(spot, lean + 0.7, 30, high * 0.45, 0.023, rng))
    return shells


# ---- buttercup ---------------------------------------------------------------------------------------------------------------------

def buttercup_head(tip, axis, radius, rng, cup=0.6, fine=True):
    """Five broad rounded petals round a small golden boss: open, a shallow cup."""
    axes = frame(axis, rng.uniform(0, 2 * pi))
    centre = tip - axes[2] * 0.001
    shells = []
    for k in range(5):
        h = cup * rng.uniform(0.85, 1.15)
        if fine:
            rim = ((0.06, 0, 0), (0.7, 0.52, 0.5 * h), (1.02, 0.24, 0.72 * h), (1.02, -0.24, 0.72 * h), (0.7, -0.52, 0.5 * h))
        else:
            rim = ((0.06, 0, 0), (0.86, 0.56, 0.62 * h), (1.04, 0.0, 0.76 * h), (0.86, -0.56, 0.62 * h))
        shells.append(petal(centre, axes, k * 2 * pi / 5 + rng.uniform(-0.08, 0.08), radius, rim, YELLOW,
                            lift=radius * 0.04 * (k % 2), mid=(0.56, 0, 0.16 * h), thick=0.07))
    shells.append(dome(centre + axes[2] * radius * 0.2, axes, radius * 0.28, GOLD, radius * 0.24, sides=5 if fine else 4,
                       rings=False, under=1.1))
    return shells


def lobed_leaf(at, angle, high, reach, long, rng, greens=GRASS):
    """A petiole and a leaf split into five pointed lobes."""
    ground = Vector((at.x, at.y, 0))
    end = ground + out(angle, reach, high)
    shells = [stalk([ground - UP * (DEPTH - 0.002), end], 0.0038)]
    normal = tipped(angle, rng.uniform(8, 30))
    way = out(angle, 1.0)
    way = (way - normal * way.dot(normal)).normalized()
    across = normal.cross(way)
    start = end - way * 0.004

    def spot(turn, reach_share, h):
        return start + (way * cos(radians(turn)) + across * sin(radians(turn))) * long * reach_share + normal * long * h
    rim = [start]
    for turn, share in ((-95, 0.6), (-72, 0.28), (-50, 0.92), (-24, 0.34), (0, 1.0), (24, 0.34), (50, 0.92), (72, 0.28),
                        (95, 0.6)):
        rim.append(spot(turn, share * rng.uniform(0.9, 1.08), 0.1 * share))
    shells.append(plate(rim, greens, long * 0.07, mid=spot(0, 0.3, 0.03), up=normal))
    return shells


def buttercup_stem(at, lean, high, rng):
    points = stem_line(at, lean, 8, high, rng, bend=8)
    return points, stalk(points, 0.0045)


def side_shoot(main, z, angle, reach, rise):
    """A forked branch of a stem; its end."""
    start = on(main, z)
    end = start + out(angle, reach, rise)
    return end, stalk([start, start + out(angle, reach * 0.75, rise * 0.45), end], 0.0038)


def bud(end, colour):
    return [sc.spindle(end - UP * 0.006, end + UP * 0.012, 0.01, STEM, sides=4),
            sc.spindle(end + UP * 0.003, end + UP * 0.02, 0.007, colour)]


def buttercup_01(rng):
    main, stem = buttercup_stem(Vector((0, 0, 0)), 0.3, 0.33, rng)
    shells = [stem] + buttercup_head(main[-1], tipped(4.9, 24), 0.037, rng)
    end, shoot = side_shoot(main, 0.14, 3.3, 0.07, 0.13)
    shells += [shoot] + buttercup_head(end, tipped(3.8, 32), 0.032, rng)
    shells += lobed_leaf(Vector((0, 0, 0)), 1.6, 0.1, 0.07, 0.085, rng)
    return shells + lobed_leaf(Vector((0, 0, 0)), 5.2, 0.07, 0.065, 0.078, rng, DEEP)


def buttercup_02(rng):
    """A young plant: one flower still a deep cup, two buds, more leaf."""
    main, stem = buttercup_stem(Vector((0, 0, 0)), 3.0, 0.3, rng)
    shells = [stem] + buttercup_head(main[-1], tipped(5.2, 18), 0.033, rng, cup=1.15)
    for z, angle, reach, rise in ((0.12, 0.3, 0.075, 0.12), (0.19, 4.2, 0.05, 0.08)):
        end, shoot = side_shoot(main, z, angle, reach, rise)
        shells += [shoot] + bud(end, YELLOW)
    for n, (angle, high) in enumerate(((0.9, 0.1), (2.9, 0.065), (5.0, 0.13))):
        shells += lobed_leaf(Vector((0, 0, 0)), angle, high, 0.07, 0.082, rng, (GRASS, DEEP)[n % 2])
    return shells


def buttercup_03(rng):
    shells, stems = [], []
    for n, (spot, high) in enumerate(zip(scatter_feet(5, 0.08, rng), (0.34, 0.27, 0.22, 0.3, 0.18))):
        lean = away(spot, rng)
        main, stem = buttercup_stem(spot, lean, high, rng)
        stems.append(main)
        shells += [stem] + buttercup_head(main[-1], tipped(lean if n else 4.7, 24), 0.033, rng, fine=False)
        shells += lobed_leaf(spot, lean + 0.9, rng.uniform(0.06, 0.11), 0.055, 0.072, rng, (GRASS, DEEP)[n % 2])
        if n < 3:
            shells += lobed_leaf(spot, lean - 1.6, rng.uniform(0.04, 0.07), 0.055, 0.065, rng, (DEEP, GRASS)[n % 2])
    end, shoot = side_shoot(stems[0], 0.12, 2.0, 0.07, 0.12)
    return shells + [shoot] + bud(end, YELLOW)


# ---- lupin -------------------------------------------------------------------------------------------------------------------------

def spire(base, high, radius, counts, rng, buds=1):
    """A core that tapers to a point and whorls of hooded florets close round it, from `base` up `high`."""
    side, over, _ = frame(UP)

    def ring(r, z):
        return [base + (side * cos(2 * pi * k / 5) + over * sin(2 * pi * k / 5)) * r + UP * z for k in range(5)]
    shells = [nat.Shell().loft([ring(radius * 0.42, -0.008), ring(radius * 0.3, high * 0.55), ring(radius * 0.07, high)], PLUM)]
    step = high * 0.9 / len(counts)
    turn = rng.uniform(0, 2 * pi)
    for n, count in enumerate(counts):
        share = n / len(counts)
        reach = radius * (1.0 - 0.72 * share)
        z = base.z + step * (n + 0.35)
        colour = PLUM if n >= len(counts) - buds else VIOLET
        for k in range(count):
            angle = turn + n * 0.62 + k * 2 * pi / count + rng.uniform(-0.15, 0.15)
            way = out(angle, 1.0)
            across = out(angle + pi / 2, 1.0)
            inner = Vector((base.x, base.y, z - step * 0.15)) + way * reach * 0.12
            lip = inner + way * reach * rng.uniform(0.82, 0.95)
            wide = across * min(reach * 0.58, step * 0.8)
            shade = PLUM if colour == VIOLET and (n + k) % 4 == 0 else colour
            shells.append(tet((inner - UP * step * 0.25, lip + wide, lip - wide, lip + UP * step * 1.15 - way * reach * 0.2),
                              shade))
    shells.append(sc.spindle(base + UP * (high * 0.9), base + UP * (high * 1.04), radius * 0.16, PLUM))
    return shells


def wheel(at, angle, high, reach, long, rng, greens=GRASS):
    """A petiole and a wheel of seven fingers."""
    ground = Vector((at.x, at.y, 0))
    end = ground + out(angle, reach, high)
    shells = [stalk([ground - UP * (DEPTH - 0.003), end], 0.0045)]
    side, over, normal = frame(tipped(angle, rng.uniform(8, 28)))
    turn = rng.uniform(0, 2 * pi)
    for k in range(7):
        a = turn + k * 2 * pi / 7 + rng.uniform(-0.1, 0.1)
        way = side * cos(a) + over * sin(a)
        across = normal.cross(way)
        size = long * rng.uniform(0.82, 1.1)
        middle = end + way * size * 0.62 + normal * size * 0.2
        shells.append(tet((end - way * 0.004 - normal * 0.001, middle + across * size * 0.21, end + way * size + normal * size * 0.12,
                           middle - across * size * 0.21), greens if k % 2 else DEEP))
    return shells


def lupin_01(rng):
    main = stem_line(Vector((0, 0, 0)), 0.4, 4, 0.5, rng, bend=2)
    shells = [stalk(main, 0.008, taper=0.8)] + spire(main[-1], 0.3, 0.062, (5, 4, 4, 4, 3, 2, 2), rng)
    shells += wheel(Vector((0, 0, 0)), 4.4, 0.24, 0.11, 0.13, rng)
    return shells + wheel(Vector((0, 0, 0)), 1.5, 0.14, 0.12, 0.12, rng)


def lupin_02(rng):
    """A younger plant: a short spire still in bud at the top over more leaves."""
    main = stem_line(Vector((0, 0, 0)), 3.0, 5, 0.5, rng, bend=2)
    shells = [stalk(main, 0.008, taper=0.8)] + spire(main[-1], 0.24, 0.054, (4, 4, 3, 2, 2), rng, buds=2)
    for angle, high, reach in ((0.3, 0.26, 0.12), (2.3, 0.17, 0.13), (4.7, 0.3, 0.1)):
        shells += wheel(Vector((0, 0, 0)), angle, high, reach, 0.12, rng)
    return shells


def lupin_03(rng):
    shells = []
    for n, (spot, high) in enumerate(zip(scatter_feet(4, 0.12, rng), (0.52, 0.42, 0.33, 0.46))):
        lean = away(spot, rng)
        main = stem_line(spot, lean, 7, high, rng, bend=2)
        shells.append(stalk(main, 0.007, taper=0.8))
        shells += spire(main[-1], 0.28 - 0.03 * (n == 2), 0.056, (4, 4, 3, 2, 2), rng, buds=1 + (n == 2))
        shells += wheel(spot, lean + 0.6, rng.uniform(0.14, 0.24), 0.11, 0.12, rng, (GRASS, STEM)[n % 2])
    return shells


# ---- goldenrod ---------------------------------------------------------------------------------------------------------------------

def spray(arc, radius, colours):
    """A thick caterpillar of small lumps along `arc`: a spindle from its first point to its last, whose rings between swell and
    narrow in turn, the upper side the most. 6 triangles for each ring."""
    way = arc[-1] - arc[0]
    side = way.cross(UP).normalized()
    shell = sc.ThinShell()
    rows = []
    for k, at in enumerate(arc[1:-1]):
        r = radius * (1.0 if k % 2 == 0 else 0.66) * (1.0 - 0.1 * k)
        rows.append([shell.vert(at - side * r), shell.vert(at + side * r), shell.vert(at + UP * r * 1.25 - side * r * 0.1)])
    start, end = shell.vert(arc[0]), shell.vert(arc[-1])
    for i in range(3):
        j = (i + 1) % 3
        shell.face((start, rows[0][j], rows[0][i]), colours[0])
        shell.face((end, rows[-1][i], rows[-1][j]), colours[0])
        for n, (a, b) in enumerate(zip(rows, rows[1:])):
            shell.face((a[i], a[j], b[j], b[i]), colours[(n + i) % 2])
    return shell


def spray_arc(start, angle, long, rings):
    """Out and up from the stem, then drooping at the tip."""
    points = [start]
    for k in range(1, rings + 2):
        share = k / (rings + 1)
        points.append(start + out(angle, long * share, long * (1.25 * share - 1.05 * share * share)))
    return points


def rod_leaves(points, high, count, rng, turn):
    """Narrow leaves close together up the stem, longest in the middle: each a folded blade of four corners."""
    shells = []
    for k in range(count):
        share = (k + 0.5) / count
        node = on(points, high * (0.08 + 0.62 * share))
        angle = turn + k * sc.GOLDEN + rng.uniform(-0.3, 0.3)
        long = (0.07 + 0.08 * sin(pi * share)) * rng.uniform(0.9, 1.1)
        middle = node + out(angle, long * 0.45, long * 0.3)
        wide = out(angle + pi / 2, 0.011)
        shells.append(tet((node - out(angle, 0.003), middle + wide, node + out(angle, long, long * 0.26), middle - wide),
                          GRASS if k % 3 else DEEP))
    return shells


def goldenrod_stem(at, lean, high, sprays, rng, size=1.0, rings=4):
    """A stem and its plume: a pyramid of side sprays swept to one side, shortest at the top and longest at the bottom."""
    main = stem_line(at, lean, 4, high, rng, bend=4)
    shells = [stalk(main, 0.007, taper=0.6)]
    for k in range(sprays):
        share = k / (sprays - 1)
        start = on(main, main[-1].z - 0.19 * size * share) - UP * 0.006
        angle = lean + (1 if k % 2 else -1) * (0.45 + 1.25 * share * rng.uniform(0.75, 1.15)) * (k > 0)
        long = size * (0.065 + 0.085 * share) * rng.uniform(0.92, 1.08)
        shells.append(spray(spray_arc(start, angle, long, rings), 0.0235 * size * (0.85 + 0.3 * share),
                            (YELLOW, GOLD) if k % 3 else (GOLD, YELLOW)))
    return main, shells


def goldenrod_01(rng):
    main, shells = goldenrod_stem(Vector((0, 0, 0)), 0.5, 0.84, 10, rng)
    return shells + rod_leaves(main, 0.84, 17, rng, 0.7)


def nodding_plume(points, lean, sprays, size, rng):
    """Sprays along the bent-over end of the stalk `points`, from its tip backwards, all swept towards `lean`."""
    path = sc.Line(points)
    shells = []
    for k in range(sprays):
        share = k / (sprays - 1)
        start = path.at(1.0 - 0.34 * share) - UP * -0.0015
        angle = lean + (1 if k % 2 else -1) * (0.35 + 0.7 * share) * (k > 0) + rng.uniform(-0.15, 0.15)
        long = size * (0.075 + 0.07 * share) * rng.uniform(0.92, 1.08)
        shells.append(spray(spray_arc(start, angle, long, 3 if sprays > 3 else 2), 0.025 * size * (0.85 + 0.3 * share),
                            (YELLOW, GOLD) if k % 3 else (GOLD, YELLOW)))
    return shells


def goldenrod_02(rng):
    """A lower, leaning plant: the stem bends over above the middle and forks into three plumes of different size that all nod to
    one side."""
    lean = 0.2

    def spot(far, high, turn=0.0):
        return out(lean + turn, far, high)
    main = [spot(0.0, -DEPTH), spot(0.0, 0.0), spot(0.05, 0.3), spot(0.12, 0.53), spot(0.22, 0.7), spot(0.3, 0.74),
            spot(0.37, 0.7)]
    shells = [stalk(main, 0.0072, taper=0.5)] + nodding_plume(main[3:], lean, 6, 1.0, rng)
    for z, turn, far, high, sprays, size in ((0.36, 0.75, 0.2, 0.58, 4, 0.8), (0.5, -0.9, 0.17, 0.67, 3, 0.62)):
        foot = on(main[:5], z)
        branch = [foot, foot.lerp(spot(far * 0.6, high, turn), 0.75), spot(far, high, turn), spot(far * 1.35, high - 0.04, turn)]
        shells.append(stalk(branch, 0.0048, taper=0.65))
        shells += nodding_plume(branch[1:], lean + turn * 0.5, sprays, size, rng)
    return shells + rod_leaves(main[:4], 0.62, 13, rng, 2.1)


def goldenrod_03(rng):
    shells = []
    for n, (spot, high) in enumerate(zip(scatter_feet(4, 0.11, rng), (0.84, 0.7, 0.59, 0.75))):
        lean = away(spot, rng)
        main, made = goldenrod_stem(spot, lean, high, 6, rng, size=0.95)
        shells += made + rod_leaves(main, high, 8, rng, n * 1.3)
    return shells


# ---- yarrow ------------------------------------------------------------------------------------------------------------------------

def cluster(centre, axis, radius, rng, colour=WHITE, sides=8):
    """A low dome of tiny flowers with a scalloped edge."""
    axes = frame(axis, rng.uniform(0, 2 * pi))
    return dome(centre, axes, radius, colour, radius * 0.34, sides=sides, rings=False, under=0.3, scallop=0.86)


def plate_head(top, axis, radius, count, rng, sides=8):
    """The flat head: `count` clusters in a slightly domed plate, each on its own stalk from one fork."""
    side, over, normal = frame(axis, rng.uniform(0, 2 * pi))
    fork = top
    shells = []
    for k in range(count):
        a = (k - 1) * 2 * pi / max(1, count - 1) + rng.uniform(-0.2, 0.2)
        far = radius * 0.64 * rng.uniform(0.92, 1.08) if k else 0.0
        at = fork + (side * cos(a) + over * sin(a)) * far + normal * radius * (0.8 - 0.24 * (far / radius) ** 2 + 0.03 * (k % 2))
        shells.append(sc.needle(fork - UP * 0.006, at + normal * 0.002, 0.009, STEM))
        lean = (normal + (at - fork - normal * radius * 0.6) * 3).normalized()
        shells.append(cluster(at, lean, radius * 0.5, rng, CREAM if k % 3 == 2 else WHITE, sides))
    return shells


def feather(start, angle, long, rng, points_a_side=3):
    """A feathery leaf: a thin midrib and small points standing out of both sides of it."""
    path = arch(start, angle, long, rng.uniform(30, 55), rng.uniform(-15, 15), floor=0.02)
    line = sc.Line(path)
    shells = [sc.stalk(path, 0.0048, GREY_GREEN, taper=0.4)]
    for k in range(points_a_side * 2):
        share = 0.2 + 0.75 * (k // 2 + 0.5 * (k % 2) + 0.3) / points_a_side
        at = line.at(min(0.96, share))
        sign = 1 if k % 2 else -1
        size = long * 0.38 * (1.1 - share * 0.6)
        tip = at + out(angle + sign * 1.05, size, size * rng.uniform(0.1, 0.5))
        along = out(angle, size * 0.4)
        shells.append(tet((at - along, at + along, tip, at + UP * size * 0.24), DEEP if k % 3 else GREY_GREEN))
    return shells


def yarrow_01(rng):
    main = stem_line(Vector((0, 0, 0)), 0.3, 4, 0.45, rng, bend=4)
    shells = [stalk(main, 0.0062, taper=0.8)] + plate_head(main[-1], tipped(4.8, 18), 0.072, 6, rng)
    shells += feather(Vector((0, 0, 0.01)), 1.2, 0.21, rng)
    return shells + feather(on(main, 0.15), 4.5, 0.14, rng)


def yarrow_02(rng):
    """A branched stem with two smaller plates at different heights."""
    main = stem_line(Vector((0, 0, 0)), 3.3, 5, 0.43, rng, bend=4)
    shells = [stalk(main, 0.0062, taper=0.8)] + plate_head(main[-1], tipped(4.4, 22), 0.056, 4, rng)
    start = on(main, 0.17)
    end = start + Vector((0.08, -0.025, 0.15))
    shells.append(stalk([start, start + Vector((0.06, -0.018, 0.06)), end], 0.0046))
    shells += plate_head(end, tipped(5.8, 24), 0.042, 2, rng)
    return shells + feather(Vector((0, 0, 0.01)), 2.0, 0.21, rng, 2) + feather(on(main, 0.12), 5.0, 0.14, rng, 2)


def yarrow_03(rng):
    shells = []
    for n, (spot, high) in enumerate(zip(scatter_feet(4, 0.11, rng), (0.47, 0.39, 0.31, 0.42))):
        lean = away(spot, rng)
        main = stem_line(spot, lean, 8, high, rng, bend=4)
        shells.append(stalk(main, 0.0052, taper=0.8))
        shells += plate_head(main[-1], tipped(lean if n else 4.7, 18), 0.058, 4, rng)
        shells += feather(Vector((spot.x, spot.y, 0.008)), lean + 1.2, 0.19, rng)
    return shells


# ---- patches -----------------------------------------------------------------------------------------------------------------------

def patch_stem(at, lean, high, rng, radius=0.005):
    """A stem of two pieces from the root; its points."""
    points = stem_line(at, rng.uniform(0, 6.3), lean, high, rng)
    short = [points[0], points[2], points[3]]
    return short, stalk(short, radius)


def patch_head_axes(rng, lean):
    return frame(tipped(rng.uniform(3.6, 5.8), lean), rng.uniform(0, 6.3))


def boss(centre, axes, radius, colour):
    """A small raised middle: a four-sided pyramid, 6 triangles. A stem that ends at `centre` ends inside it."""
    side, over, axis = axes
    shell = sc.ThinShell()
    base = [shell.vert(centre + way * radius - axis * radius * 0.25) for way in (side, over, -side, -over)]
    top = shell.vert(centre + axis * radius * 0.7)
    shell.face(base, colour)
    for k in range(4):
        shell.face((base[k], base[(k + 1) % 4], top), colour)
    return shell


def daisy_bloom(tip, axes, rng, rounded):
    """Eight separate white petals, blunt (4 triangles each) or rounded (6), and a yellow middle under a third as wide."""
    if rounded:
        shape = ((0.06, 0.0), (0.86, 0.23), (1.05, 0.0), (0.86, -0.23))
    else:
        shape = ((0.06, 0.0), (1.0, 0.24), (1.0, -0.24))
    shells = [boss(tip, axes, 0.019, YELLOW)]
    for k in range(8):
        angle = k * pi / 4 + rng.uniform(-0.07, 0.07)
        rise = rng.uniform(0.12, 0.22)
        shells.append(petal(tip, axes, angle, 0.048 * rng.uniform(0.94, 1.04), [(u, v, rise * u) for u, v in shape], WHITE,
                            thick=0.1))
    return shells


def cornflower_bloom(tip, axes, rng):
    """Seven narrow petals that widen to a slanted end, raised like a shallow bowl round a small violet middle."""
    shape = ((0.06, 0.0), (1.1, 0.28), (0.8, -0.28))
    shells = [boss(tip + axes[2] * 0.002, axes, 0.012, VIOLET)]
    for k in range(7):
        angle = k * 2 * pi / 7 + rng.uniform(-0.07, 0.07)
        rise = rng.uniform(0.4, 0.52)
        shells.append(petal(tip, axes, angle, 0.052 * rng.uniform(0.94, 1.06), [(u, v, rise * u) for u, v in shape], BLUE,
                            thick=0.1))
    return shells


def patch_daisy(at, high, rng):
    points, stem = patch_stem(at, 8, high, rng)
    return [stem] + daisy_bloom(points[-1], patch_head_axes(rng, 24), rng, True)


def patch_cup(at, high, rng, petals, radius, colour, heart):
    """A poppy or a buttercup: a few broad cupped petals round a boss."""
    points, stem = patch_stem(at, 9, high, rng)
    axes = patch_head_axes(rng, 26)
    shells = [stem]
    for k in range(petals):
        rim = ((0.06, 0, 0), (0.95, 0.72, 0.55), (0.95, -0.72, 0.55))
        shells.append(petal(points[-1], axes, k * 2 * pi / petals, radius * (1.0 - 0.06 * (k % 2)), rim, colour,
                            lift=0.003 * (k % 2), mid=(0.8, 0, 0.26)))
    shells.append(dome(points[-1] + axes[2] * radius * 0.18, axes, radius * 0.28, heart, radius * 0.26, sides=4, rings=False,
                       under=1.05))
    return shells


def patch_poppy(at, high, rng):
    return patch_cup(at, high, rng, 4, 0.062, RED, BLACK)


def patch_cornflower(at, high, rng):
    points, stem = patch_stem(at, 7, high, rng, 0.0045)
    axes = patch_head_axes(rng, 24)
    bulb_end = points[-1] + axes[2] * 0.004
    return [stem, sc.spindle(points[-1] - axes[2] * 0.03, bulb_end, 0.012, STEM)] + cornflower_bloom(points[-1], axes, rng)


def grass_clump(at, blades, high, depth, rng):
    """A tuft of spikes, one in four a bent blade."""
    shells = []
    for k in range(blades):
        angle = k * sc.GOLDEN + rng.uniform(-0.4, 0.4)
        foot = Vector((at.x, at.y, 0)) + out(angle, rng.uniform(0.008, 0.03))
        lean = radians(rng.uniform(8, 40))
        bent = k % 4 == 0
        thetas, shares = ([lean, lean + radians(35)], [0.55, 0.45]) if bent else ([lean], [1.0])
        points = sc.path_points(foot, angle, thetas, shares, high * rng.uniform(0.55, 1.0))
        shells.append(sc.blade(points, 0.017 * rng.uniform(0.85, 1.25), depth, (GRASS, DEEP, STEM)[k % 3]))
    return shells


def spent(shells):
    return sum(len(face) - 2 for shell in shells for face, _ in shell.faces)


def deepen(shells, depth):
    """Carry the roots of stems and blades down to `depth`."""
    for shell in shells:
        for v in shell.verts:
            if v.z < -0.02:
                v.z = -depth
    return shells


def drift(make, spot, size, high, count, rng):
    """`count` flowers of one kind close together."""
    shells = []
    turn = rng.uniform(0, 2 * pi)
    for k in range(count):
        at = Vector((spot.x, spot.y, 0)) + out(turn + k * 2 * pi / count, min(0.09, size * 0.1) * rng.uniform(0.8, 1.3))
        shells += make(at, high * rng.uniform(0.8, 1.0) * (1 - 0.22 * spot.t ** 2), rng)
    return shells


def patch(size, drifts, budget, depth, grass_high, seed):
    """`drifts` of (builder, height, flowers), spread over the patch; grass in clumps in what is left of the `budget`."""
    rng = Random(seed)
    spots = sc.patch_spots(len(drifts), size * 0.36, seed)
    rng.shuffle(spots)
    shells = []
    for spot, (make, high, count) in zip(spots, drifts):
        shells += drift(make, spot, size, high, count, rng)
    total = (budget - spent(shells)) * 2 // 11              # a tuft's blade is 5.5 triangles on average
    clumps = max(6, total // 6)
    blades = max(2, total // clumps)
    for spot in sc.patch_spots(clumps, size * 0.47, seed + 7):
        shells += grass_clump(Vector((spot.x, spot.y, 0)), blades, grass_high * (1.1 - 0.5 * spot.t ** 2), depth, rng)
    return deepen(shells, depth)


def patch_01():
    drifts = ((patch_daisy, 0.3, 3), (patch_poppy, 0.43, 2), (patch_cornflower, 0.52, 2))
    return patch(0.5, drifts, 768, 0.08, 0.21, 2101)


# ---- the large patches: one solid to a head -------------------------------------------------------------------------------------

def head_ring(shell, centre, axes, radii, rise, turn):
    """Vertices round a head's axis, one for each of `radii`, `rise` above `centre`."""
    side, over, axis = axes
    step = 2 * pi / len(radii)
    return [shell.vert(centre + (side * cos(turn + k * step) + over * sin(turn + k * step)) * r + axis * rise)
            for k, r in enumerate(radii)]


def bowl_bloom(centre, axes, radius, colour, heart, corners):
    """A cupped bloom with a wavy rim round a sunk heart: a poppy (3 heart corners, 16 triangles) or a buttercup (5, 20 faces)."""
    shell = sc.ThinShell()
    inner = head_ring(shell, centre, axes, [radius * 0.32] * corners, radius * 0.14, 0.0)
    wavy = corners == 3
    count = 2 * corners if wavy else corners
    rim = head_ring(shell, centre, axes, [radius * (0.86 if wavy and k % 2 else 1.0) for k in range(count)], radius * 0.55,
                    0.0 if wavy else pi / corners)
    under = shell.vert(centre - axes[2] * radius * 0.16)
    for k in range(count):
        shell.face((under, rim[(k + 1) % count], rim[k]), colour)
    step = count // corners
    for k in range(corners):
        j = (k + 1) % corners
        edge = [rim[(k * step + n) % count] for n in range(step + 1)]
        shell.face((inner[k], edge[0], edge[1]), colour)
        if wavy:
            shell.face((inner[k], edge[1], inner[j]), colour)
            shell.face((inner[j], edge[1], edge[2]), colour)
        else:
            shell.face((inner[k], edge[1], inner[j]), colour)
    top = shell.vert(centre + axes[2] * radius * 0.3)
    for k in range(corners):
        shell.face((inner[k], inner[(k + 1) % corners], top), heart)
    return shell


def short_stem(at, high, rng, radius=0.0045):
    """A straight leaning stem of 8 triangles; its tip."""
    tip = Vector((at.x, at.y, 0)) + out(rng.uniform(0, 2 * pi), high * rng.uniform(0.04, 0.2), high)
    foot = Vector((at.x, at.y, -DEPTH))
    return tip, stalk([foot, tip], radius)


def spike_stem(at, high, rng):
    """A leaning stem of 4 triangles that thins to a point inside the head's middle; its tip."""
    tip = Vector((at.x, at.y, 0)) + out(rng.uniform(0, 2 * pi), high * rng.uniform(0.04, 0.2), high)
    return tip, sc.needle(Vector((at.x, at.y, -DEPTH)), tip, 0.012, STEM)


def bloom_daisy(at, high, rng):
    tip, stem = spike_stem(at, high, rng)
    return [stem] + daisy_bloom(tip, patch_head_axes(rng, 24), rng, False)


def bloom_cornflower(at, high, rng):
    tip, stem = spike_stem(at, high, rng)
    return [stem] + cornflower_bloom(tip, patch_head_axes(rng, 24), rng)


def bloom_poppy(at, high, rng):
    tip, stem = spike_stem(at, high, rng)
    return [stem, bowl_bloom(tip, patch_head_axes(rng, 28), 0.058, RED, BLACK, 3)]


def bloom_buttercup(at, high, rng):
    tip, stem = short_stem(at, high, rng)
    return [stem, bowl_bloom(tip, patch_head_axes(rng, 22), 0.036, YELLOW, GOLD, 5)]


def bloom_yarrow(at, high, rng):
    tip, stem = short_stem(at, high, rng, 0.0055)
    axes = patch_head_axes(rng, 18)
    return [stem, dome(tip + axes[2] * 0.004, axes, 0.062, WHITE, 0.022, sides=8, rings=False, under=0.28, scallop=0.8)]


def bloom_goldenrod(at, high, rng):
    """Three arching sprays swept one way."""
    tip, stem = short_stem(at, high * 0.9, rng, 0.006)
    lean = rng.uniform(0, 2 * pi)
    shells = [stem]
    for k, (turn, long) in enumerate(((0.0, 0.12), (1.3, 0.15), (-1.4, 0.16))):
        start = Vector((at.x, at.y, 0)).lerp(tip, 0.99 - 0.035 * k)
        shells.append(spray(spray_arc(start, lean + turn, long, 1), 0.026, (YELLOW, GOLD) if k else (GOLD, YELLOW)))
    return shells


def spike_clump(at, blades, high, depth, rng):
    """Single spikes from one spot."""
    shells = []
    for k in range(blades):
        angle = k * sc.GOLDEN + rng.uniform(-0.4, 0.4)
        foot = Vector((at.x, at.y, 0)) + out(angle, rng.uniform(0.01, 0.035))
        points = sc.path_points(foot, angle, [radians(rng.uniform(8, 42))], [1.0], high * rng.uniform(0.55, 1.0))
        shells.append(sc.blade(points, 0.019 * rng.uniform(0.85, 1.3), depth, (GRASS, DEEP, STEM)[k % 3]))
    return shells


def flower_drifts(size, drifts, rng, seed):
    """Overlapping drifts of (builder, height, flowers) over the whole patch."""
    spots = sc.patch_spots(len(drifts), size * 0.38, seed)
    rng.shuffle(spots)
    shells = []
    for spot, (make, high, count) in zip(spots, drifts):
        turn = rng.uniform(0, 2 * pi)
        for k in range(count):
            far = size * 0.13 * rng.uniform(0.25, 1.0)
            at = Vector((spot.x, spot.y, 0)) + out(turn + k * 2 * pi / count + rng.uniform(-0.4, 0.4), far)
            shells += make(at, high * rng.uniform(0.68, 1.0) * (1 - 0.2 * spot.t ** 2), rng)
    return shells


def meadow(size, drifts, budget, depth, grass_high, seed):
    """Flower drifts, and clumps of three spikes in the rest of `budget`."""
    rng = Random(seed)
    shells = flower_drifts(size, drifts, rng, seed)
    clumps = max(1, (budget - spent(shells)) // 12)
    for spot in sc.patch_spots(clumps, size * 0.47, seed + 7):
        shells += spike_clump(Vector((spot.x, spot.y, 0)), 3, grass_high * (1.1 - 0.45 * spot.t ** 2), depth, rng)
    return deepen(shells, depth)


def lush_meadow(size, drifts, budget, depth, grass_high, seed):
    """Flower drifts in grass: all the rest of `budget` in single spikes, in clumps of 2 to 7 whose places spread raggedly."""
    rng = Random(seed)
    shells = flower_drifts(size, drifts, rng, seed)
    left = (budget - spent(shells)) // 4
    spots = sc.patch_spots(max(1, left // 4), size * 0.47, seed + 7)
    counts = [2] * len(spots)
    for _ in range(left - sum(counts)):
        counts[rng.choice([k for k, n in enumerate(counts) if n < 7])] += 1
    for spot, count in zip(spots, counts):
        at = Vector((spot.x, spot.y, 0)) * rng.uniform(0.94, 1.06)
        shells += spike_clump(at, count, grass_high * (1.15 - 0.45 * spot.t ** 2) * rng.uniform(0.85, 1.1), depth, rng)
    return deepen(shells, depth)


def patch_02():
    drifts = ((bloom_daisy, 0.3, 3), (bloom_poppy, 0.45, 4), (bloom_cornflower, 0.54, 4), (bloom_daisy, 0.26, 3),
              (bloom_poppy, 0.38, 3), (bloom_cornflower, 0.46, 3))
    return lush_meadow(1.0, drifts, 996, 0.08, 0.25, 2203)


def patch_03():
    drifts = ((bloom_daisy, 0.3, 4), (bloom_poppy, 0.46, 4), (bloom_cornflower, 0.55, 4), (bloom_daisy, 0.27, 3),
              (bloom_poppy, 0.4, 4), (bloom_cornflower, 0.48, 3), (bloom_daisy, 0.24, 4), (bloom_poppy, 0.34, 4),
              (bloom_daisy, 0.32, 3))
    return lush_meadow(2.0, drifts, 1596, 0.12, 0.3, 2307)


def patch_04():
    drifts = ((bloom_goldenrod, 0.9, 3), (bloom_yarrow, 0.5, 4), (bloom_buttercup, 0.36, 5), (bloom_goldenrod, 0.76, 3),
              (bloom_buttercup, 0.3, 5), (bloom_yarrow, 0.4, 3))
    return meadow(1.0, drifts, 995, 0.08, 0.26, 2411)


# ---- the models --------------------------------------------------------------------------------------------------------------------

def to_height(shells, height):
    """Stretch what is above the ground to `height`."""
    up = height / max(v.z for shell in shells for v in shell.verts)
    for shell in shells:
        for v in shell.verts:
            v.z = v.z * up if v.z > 0 else v.z
    return shells


def to_footprint(shells, size):
    """Centre a patch and stretch it so that what is below 5 cm is `size` across."""
    low_points = [v for shell in shells for v in shell.verts if v.z < 0.05]
    low = [min(v[k] for v in low_points) for k in range(2)]
    high = [max(v[k] for v in low_points) for k in range(2)]
    scale = [size / (high[k] - low[k]) for k in range(2)]
    for shell in shells:
        for v in shell.verts:
            for k in range(2):
                v[k] = (v[k] - (low[k] + high[k]) / 2) * scale[k]
    return shells


def built(name, shells):
    p = Prop(name)
    for shell in shells:
        shell.commit(p)
    return p


def single(name, make, seed, height):
    return lambda: built(name, to_height(make(Random(seed)), height))


def mixed(name, make, size):
    return lambda: built(name, to_footprint(make(), size))


# kind: (height of 01, 02 and 03 in the brief's size, the three builders, first seed)
KINDS = (
    ("Daisy", (0.3, 0.275, 0.3), (daisy_01, daisy_02, daisy_03), 3100),
    ("Poppy", (0.46, 0.42, 0.46), (poppy_01, poppy_02, poppy_03), 3200),
    ("Clover", (0.12, 0.125, 0.12), (clover_01, clover_02, clover_03), 3300),
    ("Cornflower", (0.55, 0.53, 0.55), (cornflower_01, cornflower_02, cornflower_03), 3400),
    ("Buttercup", (0.36, 0.33, 0.36), (buttercup_01, buttercup_02, buttercup_03), 3500),
    ("Lupin", (0.82, 0.74, 0.82), (lupin_01, lupin_02, lupin_03), 3600),
    ("Goldenrod", (0.92, 0.815, 0.92), (goldenrod_01, goldenrod_02, goldenrod_03), 3700),
    ("Yarrow", (0.52, 0.5, 0.52), (yarrow_01, yarrow_02, yarrow_03), 3800),
)
PATCHES = ((patch_01, 0.5), (patch_02, 1.0), (patch_03, 2.0), (patch_04, 1.0))

for _name, _heights, _makes, _seed in KINDS:
    for _n, (_height, _make) in enumerate(zip(_heights, _makes), 1):
        piece(f"{_name}{_n:02d}")(single(f"NT_{_name}_{_n:02d}", _make, _seed + _n, _height))
for _n, (_make, _size) in enumerate(PATCHES, 1):
    piece(f"FlowerPatch{_n:02d}")(mixed(f"NT_FlowerPatch_{_n:02d}", _make, _size))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
