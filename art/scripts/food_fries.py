"""Loaded fries: one low heap of fries and its sauces, served in a paper tray, on a plate or in a clear takeaway box with a hinged lid."""
import math
from random import Random

from food_kit import BEAN, CHILI, KETCHUP, SAUCE_CHEESE, TAU, TOPPING, V, WHITE_MOULD, Food

FRY = "corn_cob"
KRAFT = "tan"
CHINA = "porcelain"
CLEAR = "clear_glass"
TRIM = "office_grey"
RED_CHECK = "label_red"

# the clamshell: half width, half depth, the height of the base, and of the lid's inside above it
BOX_X, BOX_Y, BOX_Z, LID_Z = 0.092, 0.066, 0.030, 0.040
HINGE_Y, HINGE_Z, HINGE_R = BOX_Y + 0.0045, BOX_Z + 0.0014, 0.0036


FRY_R = 0.0056

# how much floor a serving covers: half width, half depth, fries in each layer from the bottom up
TRAY_PILE = (0.059, 0.039, (17, 14, 10, 5))
BOX_PILE = (0.081, 0.056, (34, 26, 17, 9))
PLATE_PILE = (0.047, 0.041, (16, 13, 9, 5))


def _lay(f, rng, at, turn, floor, cap):
    """One fry, a square stick, laid on whatever is under it but never above `cap`, so a heap settles instead of towering."""
    x, y = at
    half = rng.uniform(0.020, 0.028)
    dx, dy = half * math.cos(turn), half * math.sin(turn)
    tree = f.tree() if f.faces or getattr(f, "under", None) else None
    ends = []
    for side in (-1, 1):
        ex, ey = x + side * dx, y + side * dy
        under = floor if tree is None else max(_surface(tree, ex * k + x * (1 - k), ey * k + y * (1 - k), floor) for k in (0.2, 0.7, 1.0))
        ends.append(V((ex, ey, min(under, cap) + FRY_R * 0.62 + rng.uniform(0.0, 0.0012))))      # no two tops in one plane
    f.tube(FRY, ends, [FRY_R, FRY_R], n=4)


def _scatter(f, rng, pile, count, layer, floor):
    """`count` fries spread over the pile's floor, shrunk towards the middle for the upper layers, none reaching past its edge."""
    hx, hy, _ = pile
    shrink, cap = 1.0 - 0.17 * layer, floor + 1.45 * FRY_R * layer
    for i in range(count):
        a = i * 2.39996 + rng.uniform(-0.2, 0.2)
        reach = math.sqrt((i + 0.5) / count) * shrink
        turn = rng.uniform(-0.5, 0.5) + (math.pi / 2 if i % 3 == 2 else 0.0)
        x = max(-1.0, min(1.0, 1.25 * reach * math.cos(a))) * max(hx - 0.026 * abs(math.cos(turn)) - 0.004, 0.0)
        y = max(-1.0, min(1.0, 1.25 * reach * math.sin(a))) * max(hy - 0.026 * abs(math.sin(turn)) - 0.004, 0.0)
        _lay(f, rng, (x, y), turn, floor, cap)


def _heap(f, pile, floor):
    """A heap of fries standing on `floor`, each layer narrower than the one below."""
    rng = Random(61)
    for layer, count in enumerate(pile[2]):
        _scatter(f, rng, pile, count, layer, floor)


def _top_fries(f, pile, floor):
    """The last few on top: the choice called Plain, and part of every loaded one. They lie on `f.under`."""
    rng = Random(67)
    for x, y, turn in ((-0.22, 0.12, 0.5), (0.24, -0.14, 2.2), (0.03, 0.18, -0.3)):
        _lay(f, rng, (x * pile[0], y * pile[1]), turn, floor, floor + 1.45 * FRY_R * len(pile[2]))


def _surface(tree, x, y, floor):
    hit = tree.ray_cast(V((x, y, 1.0)), V((0, 0, -1)))[0]
    return max(hit.z, floor) if hit is not None else floor


def _drape(f, colour, at, size, thick, floor):
    """One wavy-edged pool lying over whatever is under it, every point of its underside sunk into that."""
    cx, cy = at
    rx, ry = size
    tree = f.tree()
    spokes, shares = 16, (0.34, 0.68, 1.0)

    def point(k, share):
        a = TAU * k / spokes
        wave = share * (1.0 + share * (0.14 * math.sin(3 * a + 1) + 0.08 * math.sin(5 * a)))
        return cx + rx * wave * math.cos(a), cy + ry * wave * math.sin(a)

    def skin(x, y, rise):
        near = max(_surface(tree, x + dx, y + dy, floor) for dx, dy in ((0, 0), (0.004, 0), (-0.004, 0), (0, 0.004), (0, -0.004)))
        return V((x, y, near + rise))

    under = [[skin(*point(k, s), -0.003) for k in range(spokes)] for s in shares]
    over = [[skin(*point(k, s), thick * (1.0 - 0.55 * s * s)) for k in range(spokes)] for s in shares]
    low, high = skin(cx, cy, -0.003), skin(cx, cy, thick * 1.15)
    for k in range(spokes):
        j = (k + 1) % spokes
        f.face(colour, [high, over[0][k], over[0][j]])
        f.face(colour, [low, under[0][j], under[0][k]])
        for i in range(2):
            f.face(colour, [over[i][k], over[i + 1][k], over[i + 1][j], over[i][j]])
            f.face(colour, [under[i][j], under[i + 1][j], under[i + 1][k], under[i][k]])
        f.face(colour, [over[2][k], under[2][k], under[2][j], over[2][j]])
    return [over[2][k] for k in range(spokes)], tree


def _drips(f, colour, rim, tree, floor, spokes):
    """Thick runs from the pool's edge down to what lies below."""
    for k in spokes:
        top = rim[k]
        out = V((top.x, top.y * 1.6, 0)).normalized() * 0.008
        end = top + out
        foot = _surface(tree, end.x, end.y, floor)
        f.tube(colour, [top - out * 0.6, top + out * 0.6, V((end.x, end.y, max(foot - 0.001, (top.z + foot) / 2))), V((end.x, end.y, foot - 0.0012))],
               [0.0045, 0.0052, 0.0042, 0.0058], n=5)


def _sauce(f, colour, pile, floor):
    rim, tree = _drape(f, colour, (0.0, 0.0), (pile[0] * 0.64, pile[1] * 0.64), 0.0085, floor)
    _drips(f, colour, rim, tree, floor, (1, 5, 10, 12, 14))


def _chili_cheese(f, pile, floor):
    hx, hy, _ = pile
    _sauce(f, SAUCE_CHEESE, pile, floor)
    _drape(f, CHILI, (0.002, 0.000), (hx * 0.44, hy * 0.44), 0.0100, floor)
    tree = f.tree()
    spots = ((-0.22, -0.18), (0.04, 0.16), (0.26, -0.12), (-0.04, -0.28), (0.18, 0.24), (-0.18, 0.20), (0.30, 0.08), (-0.30, 0.02))
    for i, (u, v) in enumerate(spots):
        x, y = u * hx, v * hy
        f.ico(BEAN, (x, y, _surface(tree, x, y, floor) + 0.001), 0.0048, scale=(1.5, 1, 0.8), turn=i * 1.4)


def _served(f, pile, floor):
    """The heap as the Fresh and Rotten choices, and what may be poured on it."""
    f.condition(lambda q: _heap(q, pile, floor), sag=0.0, mould=4, bruise=1, spore=WHITE_MOULD, seed=531)

    def topped(pour=None):
        def build(q):
            under = Food()
            _heap(under, pile, floor)
            q.under = under
            _top_fries(q, pile, floor)
            if pour:
                pour(q, pile, floor)
        return build

    f.option(TOPPING, "Plain", topped(), default=True)
    f.option(TOPPING, "Ketchup", topped(lambda q, p, z: _sauce(q, KETCHUP, p, z)))
    f.option(TOPPING, "Cheese sauce", topped(lambda q, p, z: _sauce(q, SAUCE_CHEESE, p, z)))
    f.option(TOPPING, "Chili cheese", topped(_chili_cheese))


def _tray_ring(hx, hy, z):
    return [V((x, y, z)) for x, y in ((-hx, -hy), (hx, -hy), (hx * 1.04, 0), (hx, hy), (-hx, hy), (-hx * 1.04, 0))]


def fries_tray(f):
    """Reads by: a heap of fries in a shallow paper boat with sloping sides and a red band."""
    rings = [_tray_ring(0.056, 0.038, 0.000), _tray_ring(0.078, 0.056, 0.026), _tray_ring(0.075, 0.053, 0.026), _tray_ring(0.054, 0.036, 0.003)]
    f.loft(lambda i, _k: RED_CHECK if i == 1 else KRAFT, rings, bottom=True, top=True)
    _served(f, TRAY_PILE, 0.0028)


def fries_plate(f):
    """Reads by: a heap of fries in the middle of a round white plate."""
    f.lathe(CHINA, [(0.000, 0.066), (0.004, 0.070), (0.012, 0.108), (0.015, 0.108), (0.008, 0.074), (0.007, 0.066)], n=24)
    _served(f, PLATE_PILE, 0.0068)


def _frame(f, z, thick):
    """The box's thin rim: four bars round the mouth."""
    for y in (-BOX_Y, BOX_Y):
        f.box(TRIM, (0, y, z), (2 * BOX_X + 0.004, 0.004, thick))
    for x in (-BOX_X, BOX_X):
        f.box(TRIM, (x, 0, z), (0.004, 2 * BOX_Y - 0.004, thick))


def _ring(z, flare, inset=0.0):
    hx, hy = BOX_X * flare - inset, BOX_Y * flare - inset
    return [V((x, y, z)) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]


def _lid(f):
    low, high = BOX_Z + 0.002, BOX_Z + LID_Z
    f.loft(CLEAR, [_ring(high - 0.0012, 0.94, 0.0012), _ring(low, 1.0, 0.0012), _ring(low, 1.0), _ring(high, 0.94)])
    _frame(f, BOX_Z + 0.0028, 0.0024)
    f.box(TRIM, (0, -BOX_Y - 0.0032, BOX_Z - 0.0015), (0.030, 0.0024, 0.011))
    f.box(TRIM, (0, (BOX_Y + HINGE_Y) / 2 + 0.0006, HINGE_Z + 0.0010), (2 * BOX_X + 0.004, HINGE_Y - BOX_Y - 0.0012, 0.0020))      # into the fold


def fries_clamshell(f):
    """Reads by: a heap of fries in a clear takeaway box, its hinged lid standing open behind."""
    top = BOX_Z - 0.0016
    f.loft(CLEAR, [_ring(0.000, 0.90), _ring(top, 1.0), _ring(top, 1.0, 0.0012), _ring(0.0012, 0.90, 0.0012)])
    _frame(f, BOX_Z - 0.0004, 0.0024)
    f.tube(TRIM, [(-BOX_X - 0.002, HINGE_Y, HINGE_Z), (BOX_X + 0.002, HINGE_Y, HINGE_Z)], [HINGE_R, HINGE_R], n=10)      # the fold the lid turns on
    f.box(TRIM, (0, BOX_Y + 0.0024, BOX_Z - 0.0004), (2 * BOX_X + 0.004, 0.0030, 0.0024))
    _served(f, BOX_PILE, 0.0013)
    f.part("Lid", (0, HINGE_Y, HINGE_Z), "x", -112.0, -112.0, _lid)
