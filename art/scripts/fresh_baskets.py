"""A canvas laundry cart, a slatted hamper, a firewood cradle full of split logs, terracotta flower pots and a bag of charcoal
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_baskets".
"""

from math import atan2, cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import furniture_shapes as shapes
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, sweep
from mathutils import Matrix, Vector

CANVAS, STEEL, TYRE, LINEN = "linen", "metal_galv", "black", "paper"
WOOD, IRON, BRASS = "wood_light", "metal_dark", "golden"
BARK, SPLIT = "bark", "wood_light"
CLAY, PAPER, FLAME = "terracotta", "teddy", "label_red"
HINGE = "hinge"

PIECES, piece = lib.registry()


def _cart_ring(hx, hy, z, sag=0.0, inward=0.0):
    """Sixteen points round the canvas, four to a side; between the corners it falls by `sag` and draws in by `inward`."""
    corners = ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
    ring = []
    for k in range(4):
        a, b = Vector(corners[k]), Vector(corners[(k + 1) % 4])
        normal = Vector((b.y - a.y, a.x - b.x)).normalized()
        for i, dip in enumerate((0.0, 0.7, 1.0, 0.7)):
            q = a.lerp(b, i / 4) - normal * (inward * dip)
            ring.append((q.x, q.y, z - sag * dip))
    return ring


def _castor(p, x, y):
    """A wheel on the floor in a fork, on a stem up into the post."""
    lathe(p, TYRE, [(x - 0.016, 0.042), (x - 0.01, 0.05), (x + 0.01, 0.05), (x + 0.016, 0.042)], centre=(y, 0.05), axis="x", n=12)
    lathe(p, STEEL, [(x - 0.024, 0.008), (x + 0.024, 0.008)], centre=(y, 0.05), axis="x", n=6)
    for side in (-1, 1):
        block(p, STEEL, (x + side * 0.02 - 0.003, y - 0.014, 0.045), (x + side * 0.02 + 0.003, y + 0.014, 0.115))
    block(p, STEEL, (x - 0.023, y - 0.018, 0.108), (x + 0.023, y + 0.018, 0.122))


@piece("LaundryCart")
def laundry_cart():
    """A canvas tub hung in a steel tube frame on four castors, its hem rolled round the top tube."""
    p = Prop("GC_LaundryCart_01")
    hx, hy, top = 0.362, 0.232, 0.778
    outer = [_cart_ring(0.31, 0.185, 0.25, 0.035, 0.012), _cart_ring(0.335, 0.21, 0.5, 0.012, 0.03), _cart_ring(hx, hy, top)]
    inner = [_cart_ring(hx - 0.008, hy - 0.008, top), _cart_ring(0.327, 0.202, 0.5, 0.012, 0.03), _cart_ring(0.302, 0.177, 0.258, 0.035, 0.012)]
    inlay.shell(p, outer + inner, lambda i, k: CANVAS, caps=(CANVAS, CANVAS))
    for x in (-hx, hx):
        for y in (-hy, hy):
            block(p, STEEL, (x - 0.011, y - 0.011, 0.118), (x + 0.011, y + 0.011, top + 0.006))
            _castor(p, x, y)
        sweep(p, STEEL, [(x, -hy, 0.15), (x, hy, 0.15)], 0.01, n=6)
        sweep(p, STEEL, [(x, -hy, top), (x, hy, top)], 0.011, n=6)
        sweep(p, CANVAS, [(x, -hy + 0.055, top), (x, hy - 0.055, top)], 0.021, n=8)
    for y in (-hy, hy):
        sweep(p, STEEL, [(-hx, y, 0.15), (hx, y, 0.15)], 0.01, n=6)
        sweep(p, STEEL, [(-hx, y, top), (hx, y, top)], 0.011, n=6)
        sweep(p, CANVAS, [(-hx + 0.055, y, top), (hx - 0.055, y, top)], 0.021, n=8)
    return p


def _hamper_slats(p):
    """The upright slats of the four sides, set between the rails."""
    for x in (-0.138, -0.069, 0.0, 0.069, 0.138):
        for side in (-1, 1):
            block(p, WOOD, (x - 0.022, side * 0.162 - 0.006, 0.075), (x + 0.022, side * 0.162 + 0.006, 0.54))
    for y in (-0.092, -0.031, 0.031, 0.092):
        for side in (-1, 1):
            block(p, WOOD, (side * 0.212 - 0.006, y - 0.021, 0.075), (side * 0.212 + 0.006, y + 0.021, 0.54))


@piece("Hamper")
def hamper():
    """A slatted hamper with a cloth liner folded over its rim and a lid on two hinges; empty."""
    p = Prop("GC_Hamper_01")
    for x in (-0.205, 0.205):
        for y in (-0.155, 0.155):
            block(p, WOOD, (x - 0.015, y - 0.015, 0.0), (x + 0.015, y + 0.015, 0.57))
    for z in (0.05, 0.53):
        frame(p, WOOD, chamfered(0, 0, 0.225, 0.175, 0.008), chamfered(0, 0, 0.19, 0.14, 0.004), z, z + 0.04, bevel=0.002)
    block(p, WOOD, (-0.195, -0.145, 0.05), (0.195, 0.145, 0.064))
    _hamper_slats(p)
    profile = ((0.186, 0.136, 0.066), (0.186, 0.136, 0.5705), (0.2265, 0.1765, 0.5705), (0.2265, 0.1765, 0.505),
               (0.233, 0.183, 0.505), (0.233, 0.183, 0.578), (0.18, 0.13, 0.578), (0.18, 0.13, 0.072))
    inlay.shell(p, [[(x, y, z) for x, y in chamfered(0, 0, hx, hy, 0.006)] for hx, hy, z in profile], lambda i, k: LINEN,
                caps=(LINEN, LINEN))
    pivot_y, pivot_z = 0.19, 0.583
    for x in (-0.12, 0.12):
        block(p, BRASS, (x - 0.03, 0.182, 0.535), (x + 0.03, 0.19, 0.581))
        for a, b in ((x - 0.03, x - 0.01), (x + 0.01, x + 0.03)):
            lathe(p, BRASS, [(a, 0.006), (b, 0.006)], centre=(pivot_y, pivot_z), axis="x", n=8)
    with p.part("Lid", pivot=(0.0, pivot_y, pivot_z), kind=HINGE, axis="x", limit=-105):
        prism(p, WOOD, chamfered(0, 0, 0.232, 0.182, 0.01), 0.579, 0.6, bevel=0.004)
        prism(p, WOOD, chamfered(0, 0, 0.18, 0.13, 0.008), 0.598, 0.608, bevel=0.002)
        block(p, IRON, (-0.04, -0.152, 0.598), (0.04, -0.132, 0.62), cut=0.004)
        for x in (-0.12, 0.12):
            lathe(p, BRASS, [(x - 0.01, 0.006), (x + 0.01, 0.006)], centre=(pivot_y, pivot_z), axis="x", n=8)
            block(p, BRASS, (x - 0.01, 0.172, 0.583), (x + 0.01, 0.19, 0.59))
    return p


# ===== Firewood =================================================================================================
_CENTRE_Z, _INNER = 0.29, 0.231


def _section(kind, radius, turn):
    """The cut end of a log about its own centre, in (x, z), and which of its edges carry bark: a whole round, a half or a quarter split."""
    angles = {"round": range(0, 360, 45), "half": range(0, 181, 36), "quarter": range(0, 91, 30)}[kind]
    pts = [(radius * cos(radians(a + turn)), radius * sin(radians(a + turn))) for a in angles]
    bark = tuple(range(len(pts) if kind == "round" else len(pts) - 1))
    if kind == "quarter":
        pts.append((0.0, 0.0))
    cx, cz = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
    return [(x - cx, z - cz) for x, z in pts], bark


def _apart(a, b):
    """Whether two convex outlines have a line between them."""
    for poly in (a, b):
        for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
            nx, nz = z1 - z0, x0 - x1
            first, second = [nx * x + nz * z for x, z in a], [nx * x + nz * z for x, z in b]
            if max(first) <= min(second) or max(second) <= min(first):
                return True
    return False


def _in_cradle(pts):
    return all((x * x + (z - _CENTRE_Z) ** 2 <= _INNER ** 2) if z < _CENTRE_Z else abs(x) <= _INNER for x, z in pts)


def _free(shape, x, z, laid):
    pts = [(x + u, z + v) for u, v in shape]
    return _in_cradle(pts) and all(_apart(pts, other) for other in laid)


def _rest_height(shape, x, laid):
    """How low a log let down at x comes to rest, or None where it cannot be lowered in."""
    z = 0.52
    if not _free(shape, x, z, laid):
        return None
    while _free(shape, x, z - 0.004, laid):
        z -= 0.004
    low = z - 0.004
    for _ in range(9):
        mid = (low + z) / 2
        low, z = (low, mid) if _free(shape, x, mid, laid) else (mid, z)
    return z


# the logs in the order they are laid, bottom first: (kind, radius, turn, leftmost x, rightmost x)
_LOGS = (("round", 0.066, 4, -0.04, 0.02), ("half", 0.078, 186, -0.2, -0.07), ("round", 0.055, 20, 0.07, 0.21),
         ("quarter", 0.092, 176, -0.22, -0.08), ("half", 0.07, -8, 0.07, 0.22), ("round", 0.06, 12, -0.11, 0.07),
         ("quarter", 0.095, 40, -0.06, 0.16), ("half", 0.064, 172, -0.21, 0.0), ("round", 0.047, 0, -0.1, 0.12),
         ("quarter", 0.088, 48, -0.09, 0.08))


def _held(shape, x, z, laid):
    """Whether a log resting there touches the cradle or two logs: nothing balances on one."""
    under, hoop = set(), False
    for dx, dz in ((0.0, -0.002), (-0.0015, -0.0015), (0.0015, -0.0015), (-0.002, 0.0), (0.002, 0.0)):
        pts = [(x + dx + u, z + dz + v) for u, v in shape]
        hoop = hoop or not _in_cradle(pts)
        under.update(n for n, other in enumerate(laid) if not _apart(pts, other))
    return hoop or len(under) > 1


def stacked_logs():
    """Every log let down into the cradle in turn to the lowest place it fits: (outline in (x, z), bark edges, centre)."""
    laid, logs = [], []
    for kind, radius, turn, left, right in _LOGS:
        shape, bark = _section(kind, radius, turn)
        best = None
        for step in range(int((right - left) / 0.002) + 1):
            x = left + 0.002 * step
            z = _rest_height(shape, x, laid)
            if z is not None and (best is None or z < best[1]) and _held(shape, x, z, laid):
                best = (x, z)
        outline = [(best[0] + u, best[1] + v) for u, v in shape]
        laid.append(outline)
        logs.append((kind, outline, bark, best))
    return logs


def _log_end(p, outline, bark, centre, kind, y, sign):
    """A sawn end: bark round the rim where the log has it, pale wood, and on a whole round one darker growth ring."""
    mid = Vector(centre)

    def shrunk(scale):
        return [tuple(mid.lerp(Vector(q), scale)) for q in outline]

    if kind == "round":
        marks = [("tan", shrunk(0.84)), ("teddy", shrunk(0.56)), ("tan", shrunk(0.4))]
        base = BARK
    else:
        marks = []
        inner = shrunk(0.8)
        for k in bark:
            n = (k + 1) % len(outline)
            marks.append((BARK, [outline[k], outline[n], inner[n], inner[k]]))
        base = SPLIT
    points, tris = inlay.triangulate(outline, marks)
    for i, j, k, at in tris:
        inlay.face_towards(p, inlay.paint_at(at, base, marks), [(points[m][0], y, points[m][1]) for m in (i, j, k)], (0.0, sign, 0.0))


def _log(p, log, y0, y1):
    """One log lying along y: bark on its round side, pale split faces."""
    kind, outline, bark, centre = log
    mid = Vector(centre)
    for k, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
        out = (Vector(a) + Vector(b)) / 2 - mid
        inlay.face_towards(p, BARK if k in bark else SPLIT, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
                           (out.x, 0.0, out.y))
    _log_end(p, outline, bark, centre, kind, y0, -1)
    _log_end(p, outline, bark, centre, kind, y1, 1)


@piece("FirewoodBasket")
def firewood_basket():
    """Two iron hoops on feet, joined by rods, cradling a load of split logs."""
    p = Prop("GC_FirewoodBasket_01")
    ring = _INNER + 0.009
    for y in (-0.135, 0.135):
        hoop = [(ring * cos(radians(a)), y, _CENTRE_Z + ring * sin(radians(a))) for a in range(180, 361, 15)]
        hoop = [(-ring, y, 0.44)] + hoop + [(ring, y, 0.44)]
        sweep(p, IRON, hoop, 0.009, n=6)
        for x in (-ring, ring):
            lathe(p, BRASS, [(0.428, 0.008), (0.438, 0.016), (0.452, 0.01)], centre=(x, y), n=8)
    for side in (-1, 1):
        foot = side * 0.255
        for y in (-0.135, 0.135):
            sweep(p, IRON, [(side * ring * cos(radians(45)), y, _CENTRE_Z - ring * sin(radians(45))), (foot, y, 0.012)], 0.009, n=6)
        block(p, IRON, (foot - 0.016, -0.165, 0.0), (foot + 0.016, 0.165, 0.016), cut=0.004)
        sweep(p, IRON, [(side * ring, -0.135, _CENTRE_Z), (side * ring, 0.135, _CENTRE_Z)], 0.007, n=6)
    for n, log in enumerate(stacked_logs()):
        _log(p, log, -0.2 + 0.0045 * (n * 3 % 7), 0.172 + 0.0047 * (n * 5 % 7))
    return p


# ===== Flower pots ==============================================================================================
def _pot(p, size):
    """A terracotta pot standing at the origin: a thick rolled rim, hollow, a drain hole through its floor."""
    profile = ((0.0, 0.016), (0.0, 0.072), (0.006, 0.076), (0.17, 0.104), (0.172, 0.118), (0.182, 0.123), (0.2, 0.123),
               (0.21, 0.115), (0.21, 0.1), (0.2, 0.095), (0.022, 0.066), (0.022, 0.016))
    lathe(p, CLAY, [(z * size, r * size) for z, r in profile], n=14, wrap=True)


def _lying_pair(p, size, x, y, heading):
    """Two pots nested and tipped on their side, resting on the outer one's foot and rim, its mouth towards `heading` degrees."""
    before = shapes.snapshot(p)
    _pot(p, size)
    second = shapes.snapshot(p)
    _pot(p, size)
    shapes.move_since(p, second, Matrix.Translation(Vector((0.0, 0.0, 0.089 * size))))
    tilt = atan2((0.123 - 0.076) * size, (0.182 - 0.006) * size)
    turn = Matrix.Rotation(radians(heading), 4, "Z") @ Matrix.Rotation(pi / 2 - tilt, 4, "Y")
    lift = -min((turn @ Vector((r * size, 0.0, z * size))).z for z, r in ((0.0, 0.072), (0.006, 0.076), (0.182, 0.123)))
    shapes.move_since(p, before, Matrix.Translation(Vector((x, y, lift))) @ turn)


@piece("FlowerPots")
def flower_pots():
    """Three terracotta pots: one upright in its saucer, and a nested pair lying on their side."""
    p = Prop("GC_FlowerPots_01")
    saucer = ((0.0, 0.0005), (0.0, 0.112), (0.034, 0.128), (0.034, 0.116), (0.014, 0.104), (0.014, 0.0005))
    lathe(p, CLAY, saucer, centre=(-0.17, 0.0), n=14)
    before = shapes.snapshot(p)
    _pot(p, 1.18)
    shapes.move_since(p, before, Matrix.Translation(Vector((-0.17, 0.0, 0.0142))))
    _lying_pair(p, 0.95, 0.09, 0.09, -62)
    return p


# ===== Charcoal =================================================================================================
_BAG = ((0.0, 0.155, 0.06), (0.03, 0.18, 0.08), (0.2, 0.18, 0.083), (0.36, 0.168, 0.062), (0.48, 0.168, 0.026), (0.53, 0.17, 0.012))
_CUT = 0.028


def _cut(depth):
    """How much the bag's upright corners are softened at a depth."""
    return min(_CUT, depth * 0.9)


def _bag_front(v):
    """Half the width of the bag's flat front and how far forward it is, at height v."""
    for (z0, w0, d0), (z1, w1, d1) in zip(_BAG, _BAG[1:]):
        if v <= z1:
            t = (v - z0) / (z1 - z0)
            low, high = w0 - _cut(d0), w1 - _cut(d1)
            return low + (high - low) * t, d0 + (d1 - d0) * t
    return _BAG[-1][1] - _cut(_BAG[-1][2]), _BAG[-1][2]


@piece("CharcoalBag")
def charcoal_bag():
    """A paper sack of charcoal with soft corners, a fuller belly, its top folded over and a flame printed on the front."""
    p = Prop("GC_CharcoalBag_01")
    rings = [[(x, y, z) for x, y in chamfered(0, 0, w, d, _cut(d))] for z, w, d in _BAG]
    front = 6                                                  # the side of the chamfered ring that faces -y
    for a, b in zip(rings, rings[1:]):
        for k in range(8):
            if k != front:
                inlay.face(p, PAPER, [a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]])
    inlay.face_towards(p, PAPER, rings[0], (0, 0, -1))
    inlay.face_towards(p, PAPER, rings[-1], (0, 0, 1))
    flame = [(FLAME, [(0.0, 0.085), (0.32, 0.1), (0.52, 0.15), (0.5, 0.21), (0.34, 0.245), (0.36, 0.2), (0.22, 0.21), (0.2, 0.27),
                      (0.0, 0.33), (0.02, 0.27), (-0.22, 0.23), (-0.28, 0.265), (-0.5, 0.2), (-0.52, 0.15), (-0.34, 0.1)])]
    cells = [(PAPER, inlay.rect(-1.0, z0, 1.0, z1)) for (z0, _, _), (z1, _, _) in zip(_BAG, _BAG[1:])]
    points, tris = inlay.triangulate(inlay.rect(-1.0, 0.0, 1.0, _BAG[-1][0]), cells + flame)
    for i, j, k, mid in tris:
        corners = []
        for u, v in (points[i], points[j], points[k]):
            half, depth = _bag_front(v)
            corners.append((u * half, -depth, v))
        inlay.face_towards(p, inlay.paint_at(mid, PAPER, flame), corners, (0, -1, 0))
    fold = [(0.012, 0.524), (0.012, 0.55), (-0.022, 0.55), (-0.037, 0.481), (-0.041, 0.465), (-0.027, 0.465), (-0.022, 0.481), (-0.007, 0.531)]
    prism(p, PAPER, fold, -0.166, 0.166, plane="x")
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
