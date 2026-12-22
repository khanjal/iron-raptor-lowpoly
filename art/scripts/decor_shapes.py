"""Shapes and colour names shared by the decor pieces (decor*.py, and the decor in household.py, home_styles.py and office.py),
and the registry decor.py builds from. Coordinates are Blender's: the front faces -Y."""

from math import atan2, cos, pi, radians, sin

from mathutils import Euler, Vector

import common
from props_lib import lathe

PIECES = {}

# the groups DECOR_LIST picks from
CLUTTER = "clutter"
PLANTS = "plants"
ELECTRONICS = "electronics"
LAMPS = "lamps"
WALL = "walldecor"
PAPERWORK = "paper"

TILE = "tile_blue"
GRASS = "grass"
GLOW_GREEN = "glow_green"
WALLPAPER = "wallpaper"
TEDDY = "teddy"

WOOD_DARK = "wood_dark"
WOOD_LIGHT = "wood_light"
WOOD_GREY = "wood_grey"
BLACK = "black"
WHITE = "paint_white"
PAPER = "paper"
YELLOW = "paint_yellow"
RED = "cloth_red"
COPPER = "copper"
RUBBER = "rubber"
GALV = "metal_galv"
METAL = "metal_dark"
SHADE = "lamp_shade"
TRIM = "rust_dark"
STRAP = "dark_brown"
LEAF = "plant_green"
CREAM = "horn_cream"
GREY = "fabric_grey"
MUSTARD = "fabric_mustard"
BLUE = "truck_blue"
SCREEN = "screen"
GREEN = "tractor_green"
FLAME = "glow_amber"
FLAME_TIP = "food_orange"


def piece(group, name):
    """Register a builder under its piece name and group (what DECOR_LIST picks from)."""
    def deco(fn):
        PIECES[name] = (fn, group)
        return fn
    return deco


def blob(p, colour, centre, radii, n=8, rings=3, rot=(0, 0, 0)):
    """A faceted ellipsoid with small flat poles; radii are half sizes (x, y, z)."""
    lim = 1.25
    turn = Euler([radians(a) for a in rot], "XYZ").to_matrix()
    c = Vector(centre)
    out = []
    for k in range(rings + 2):
        phi = -lim + 2 * lim * k / (rings + 1)
        z = radii[2] * sin(phi) / sin(lim)
        loop = common.ring_z(z, 0, 0, radii[0] * cos(phi), radii[1] * cos(phi), n=n)
        out.append([c + turn @ v for v in loop])
    p.loft_rings(colour, out)


def tube(p, colour, path, radii, n=5, cap=True):
    """A round bar along a path of points; radii is one number or one per point. The cross-section is carried along the path, so it never flips;
    a path that ends where it began is closed, its twist shared out so the two ends meet."""
    pts = [Vector(v) for v in path]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    closed = len(pts) > 2 and (pts[0] - pts[-1]).length < 1e-6
    ways = []
    for i in range(len(pts)):
        before = pts[i - 1 if i else (-2 if closed else 0)]
        after = pts[i + 1] if i + 1 < len(pts) else pts[1 if closed else -1]
        ways.append((after - before).normalized())
    u = ways[0].orthogonal() if abs(ways[0].y) > 0.99 else ways[0].cross(Vector((0, 1, 0)))
    across = []
    for d in ways:
        u = u - d * u.dot(d)
        u = (u if u.length > 1e-6 else d.orthogonal()).normalized()
        across.append(u)
    twist = atan2(across[-1].cross(across[0]).dot(ways[0]), across[-1].dot(across[0])) if closed else 0.0
    loops = []
    for i, (pt, d, u) in enumerate(zip(pts, ways, across)):
        v = d.cross(u)
        turn = twist * i / (len(pts) - 1)
        loops.append([pt + (u * cos(turn + 2 * pi * k / n) + v * sin(turn + 2 * pi * k / n)) * radii[i] for k in range(n)])
    p.loft_rings(colour, loops, cap=cap)


def hoop(p, colour, centre, rx, rz, thick, turn=0.0, n=6):
    """A closed ring of bar in an upright plane, turned `turn` degrees about Z."""
    c = Vector(centre)
    spin = Euler((0, 0, radians(turn))).to_matrix()
    loops = []
    for i in range(n + 1):
        a = 2 * pi * (i % n) / n
        radial = spin @ Vector((cos(a), 0, sin(a)))
        normal = spin @ Vector((0, 1, 0))
        mid = c + spin @ Vector((rx * cos(a), 0, rz * sin(a)))
        loops.append([mid + radial * thick, mid + normal * thick, mid - radial * thick, mid - normal * thick])
    p.loft_rings(colour, loops, cap=False)


def rrect(cx, cz, w, h, r, steps=2):
    """The corner points of a rounded rectangle."""
    pts = []
    for sx, sz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for k in range(steps + 1):
            a = radians(start + 90 * k / steps)
            pts.append((ox + r * cos(a), oz + r * sin(a)))
    return pts


def slab(p, colour, centre_xz, size_wh, r, y0, y1, bevel=0.008, steps=2):
    """A round-cornered box running along Y (y0 the front) with bevelled front and back edges."""
    cx, cz = centre_xz
    w, h = size_wh
    bevel = min(bevel, (y1 - y0) * 0.45)          # wider than half the thickness, the rings cross and the slab is inside out
    loops = []
    for y, inset in ((y0, bevel), (y0 + bevel, 0.0), (y1 - bevel, 0.0), (y1, bevel)):
        pts = rrect(cx, cz, w - 2 * inset, h - 2 * inset, max(r - inset, 0.001), steps)
        loops.append([Vector((x, y, z)) for x, z in pts])
    p.loft_rings(colour, loops)


def block(p, colour, centre_xy, size_wd, r, z0, z1, bevel=0.006, steps=2):
    """A round-cornered box standing up (seen from above), with bevelled bottom and top edges."""
    cx, cy = centre_xy
    w, d = size_wd
    bevel = min(bevel, (z1 - z0) * 0.45)
    loops = []
    for z, inset in ((z0, bevel), (z0 + bevel, 0.0), (z1 - bevel, 0.0), (z1, bevel)):
        pts = rrect(cx, cy, w - 2 * inset, d - 2 * inset, max(r - inset, 0.001), steps)
        loops.append([Vector((x, y, z)) for x, y in pts])
    p.loft_rings(colour, loops)


def prism(p, colour, xz, y0, y1):
    """A flat shape drawn in the XZ plane (upright), given thickness along Y."""
    p.loft_rings(colour, [[Vector((x, y, z)) for x, z in xz] for y in (y0, y1)])


def flat(p, colour, xy, z0, z1):
    """A flat shape drawn on the floor plane (XY), given thickness upwards."""
    p.loft_rings(colour, [[Vector((x, y, z)) for x, y in xy] for z in (z0, z1)])


def side_prism(p, colour, yz, half, bevel, cx=0.0):
    """A side profile drawn in the YZ plane, `half` wide each way, its side edges bevelled."""
    cy = sum(v[0] for v in yz) / len(yz)
    cz = sum(v[1] for v in yz) / len(yz)

    def loop(x, k):
        return [Vector((cx + x, cy + (y - cy) * k, cz + (z - cz) * k)) for y, z in yz]

    p.loft_rings(colour, [loop(-half, 0.92), loop(-half + bevel, 1.0), loop(half - bevel, 1.0), loop(half, 0.92)])


def rect_loop(x0, x1, y0, y1, z):
    return [Vector((x0, y0, z)), Vector((x1, y0, z)), Vector((x1, y1, z)), Vector((x0, y1, z))]


def post(p, colour, bottom, top, r0, r1, n=6):
    """A leg or stem between two points with level end faces."""
    loops = [common.ring_z(pt[2], pt[0], pt[1], r, r, n=n) for pt, r in ((bottom, r0), (top, r1))]
    p.loft_rings(colour, loops)


def shell(p, colour, profile, n=10, cx=0.0, cy=0.0):
    """A hollow turned wall: (z, radius) pairs up the outside and back down the inside, closed on itself."""
    rings = [common.ring_z(z, cx, cy, r, r, n=n) for z, r in profile]
    p.loft_rings(colour, rings + rings[:1], cap=False)


def star(cx, cz, outer, inner, n, phase=0.0):
    pts = []
    for k in range(2 * n):
        r = inner if k % 2 else outer
        a = phase + pi * k / n
        pts.append((cx + r * cos(a), cz + r * sin(a)))
    return pts


def oval(cx, cz, rx, rz, n=8, phase=0.0):
    return [(cx + rx * cos(phase + 2 * pi * k / n), cz + rz * sin(phase + 2 * pi * k / n)) for k in range(n)]


def turned(cx, cz, w, h, deg=0.0):
    """The corners of a w x h rectangle about (cx, cz), turned `deg` degrees."""
    a = radians(deg)
    pts = ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))
    return [(cx + x * cos(a) - z * sin(a), cz + x * sin(a) + z * cos(a)) for x, z in pts]


def flame(p, base, radius, height, n=6):
    """A teardrop of fire: an amber body with an orange tongue."""
    x, y, z = base
    lathe(p, FLAME, [(0, radius * 0.45), (height * 0.28, radius), (height * 0.62, radius * 0.6)], n=n, cx=x, cy=y, z0=z)
    lathe(p, FLAME_TIP, [(height * 0.55, radius * 0.68), (height * 0.75, radius * 0.36), (height, 0.0005)], n=n, cx=x, cy=y, z0=z)
