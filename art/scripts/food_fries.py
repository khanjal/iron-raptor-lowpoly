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


def _fry(f, rng, at, turn, lift):
    """One fry: a square stick lying at a slant."""
    x, y, z = at
    half = rng.uniform(0.022, 0.031)
    dx, dy = half * math.cos(turn), half * math.sin(turn)
    f.tube(FRY, [(x - dx, y - dy, z), (x + dx, y + dy, z + lift)], [0.0048, 0.0048], n=4)


def _heap(f, floor):
    """A low heap of fries standing on `floor`: a bed of them flat, two looser layers crossing above."""
    rng = Random(61)
    for layer, (count, rx, ry) in enumerate(((13, 0.040, 0.027), (10, 0.030, 0.019), (6, 0.018, 0.012))):
        for i in range(count):
            a = TAU * i / count + layer
            reach = 0.35 + 0.65 * ((i * 5) % count) / count
            at = (rx * reach * math.cos(a), ry * reach * math.sin(a), floor + 0.0042 + 0.0062 * layer)
            _fry(f, rng, at, rng.uniform(-0.55, 0.55) + (1.4 if (i + layer) % 4 == 0 else 0.0), rng.uniform(-0.001, 0.004))


def _top_fries(f, floor):
    """The last few on top: the choice called Plain, and part of every loaded one."""
    rng = Random(67)
    for x, y, turn in ((-0.012, 0.004, 0.5), (0.014, -0.006, 2.2), (0.002, 0.008, -0.3)):
        _fry(f, rng, (x, y, floor + 0.0232), turn, 0.003)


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


def _sauce(f, colour, floor):
    rim, tree = _drape(f, colour, (0.0, 0.0), (0.036, 0.022), 0.0075, floor)
    _drips(f, colour, rim, tree, floor, (1, 5, 10, 12, 14))


def _chili_cheese(f, floor):
    _sauce(f, SAUCE_CHEESE, floor)
    _drape(f, CHILI, (0.002, 0.000), (0.024, 0.015), 0.0095, floor)
    tree = f.tree()
    for i, (x, y) in enumerate(((-0.012, -0.006), (0.002, 0.005), (0.014, -0.004), (-0.002, -0.009), (0.010, 0.008), (-0.010, 0.006))):
        f.ico(BEAN, (x, y, _surface(tree, x, y, floor) + 0.001), 0.0044, scale=(1.5, 1, 0.8), turn=i * 1.4)


def _served(f, floor):
    """The heap as the Fresh and Rotten choices, and what may be poured on it."""
    f.condition(lambda q: _heap(q, floor), sag=0.0, mould=4, bruise=1, spore=WHITE_MOULD, seed=531)

    def loaded(pour):
        def build(q):
            under = Food()
            _heap(under, floor)
            q.under = under
            _top_fries(q, floor)
            pour(q, floor)
        return build

    f.option(TOPPING, "Plain", lambda q: _top_fries(q, floor), default=True)
    f.option(TOPPING, "Ketchup", loaded(lambda q, z: _sauce(q, KETCHUP, z)))
    f.option(TOPPING, "Cheese sauce", loaded(lambda q, z: _sauce(q, SAUCE_CHEESE, z)))
    f.option(TOPPING, "Chili cheese", loaded(_chili_cheese))


def _tray_ring(hx, hy, z):
    return [V((x, y, z)) for x, y in ((-hx, -hy), (hx, -hy), (hx * 1.04, 0), (hx, hy), (-hx, hy), (-hx * 1.04, 0))]


def fries_tray(f):
    """Reads by: a heap of fries in a shallow paper boat with sloping sides and a red band."""
    rings = [_tray_ring(0.056, 0.038, 0.000), _tray_ring(0.078, 0.056, 0.026), _tray_ring(0.075, 0.053, 0.026), _tray_ring(0.054, 0.036, 0.003)]
    f.loft(lambda i, _k: RED_CHECK if i == 1 else KRAFT, rings, bottom=True, top=True)
    _served(f, 0.0028)


def fries_plate(f):
    """Reads by: a heap of fries in the middle of a round white plate."""
    f.lathe(CHINA, [(0.000, 0.066), (0.004, 0.070), (0.012, 0.108), (0.015, 0.108), (0.008, 0.074), (0.007, 0.066)], n=24)
    _served(f, 0.0068)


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


def fries_clamshell(f):
    """Reads by: a heap of fries in a clear takeaway box, its hinged lid standing open behind."""
    top = BOX_Z - 0.0016
    f.loft(CLEAR, [_ring(0.000, 0.90), _ring(top, 1.0), _ring(top, 1.0, 0.0012), _ring(0.0012, 0.90, 0.0012)])
    _frame(f, BOX_Z - 0.0004, 0.0024)
    f.box(TRIM, (0, BOX_Y + 0.0031, BOX_Z + 0.0005), (1.6 * BOX_X, 0.0028, 0.0022))      # the hinge the lid turns on
    _served(f, 0.0013)
    f.part("Lid", (0, BOX_Y + 0.0045, BOX_Z + 0.0016), "x", -112.0, -112.0, _lid)
