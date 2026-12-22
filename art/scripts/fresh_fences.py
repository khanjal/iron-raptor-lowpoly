"""A picket fence and gate, a chain link fence and gate, and a board privacy fence (docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_fences".

Fence panels repeat along X with no gap: picket and privacy at a pitch of 2.4 m, chain link at 3.0 m. Each panel has two posts
half a pitch apart, so a row of panels has evenly spaced posts and none doubled. A gate is half a pitch wide over its posts (1.2 m, 1.5 m)
and stands between two panel ends, whose rails run up to its posts.
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, lathe, prism, sweep
from mathutils import Vector

WHITE, IRON, GALV, BOARD, RAIL, DARK = "paint_white", "metal_dark", "metal_galv", "wood_light", "wood_dark", "shadow"
HINGE = "hinge"
GATE, GATE_SWING = "Gate", -90

PIECES, piece = lib.registry()


def _square_post(p, colour, x, top, front=-0.021):
    """A square post with an overhanging pyramid cap; `top` is the top of the cap."""
    y = front + 0.045
    block(p, colour, (x - 0.045, front, 0.0), (x + 0.045, front + 0.09, top - 0.045), cut=0.006)
    cap = [(x - 0.055, y - 0.055), (x + 0.055, y - 0.055), (x + 0.055, y + 0.055), (x - 0.055, y + 0.055)]
    rings = [[(u, v, z) for u, v in cap] for z in (top - 0.05, top - 0.028)]
    rings.append([(x + (u - x) * 0.04, y + (v - y) * 0.04, top) for u, v in cap])
    lib.skin(p, colour, rings)


def _picket(p, x, y0, y1):
    outline = [(x - 0.035, 0.05), (x + 0.035, 0.05), (x + 0.035, 0.9), (x, 0.95), (x - 0.035, 0.9)]
    prism(p, WHITE, outline, y0, y1, plane="y")


@piece("Fence_Picket")
def picket_fence():
    """Pointed pickets in front of two rails let into two capped posts (pitch 2.4 m)."""
    p = Prop("GR_Fence_Picket_01")
    posts = (-0.6, 0.6)
    gap = (1.2 - 0.09 - 8 * 0.07) / 9                   # eight pickets between two posts, the same gap between any two uprights
    for k in range(8):
        x = 0.6 + 0.045 + gap + 0.035 + (0.07 + gap) * k                # the bay across the joint: half of it at either end
        _picket(p, x if x < 1.2 else x - 2.4, -0.038, -0.02)
        _picket(p, x - 1.2, -0.038, -0.02)
    for z in (0.25, 0.7):
        block(p, WHITE, (-1.2, -0.022, z - 0.045), (1.2, 0.022, z + 0.045))
    for x in posts:
        _square_post(p, WHITE, x, 1.0)
    return p


_PIVOT = (-0.495, -0.058)
_GATE_POST = 0.6 - 0.045             # each gate post from the middle: its outer face is where a panel ends


def _picket_hinge(p, z):
    """A strap hinge: the pintle on the post, the knuckle and long strap on the gate."""
    px, py = _PIVOT
    lathe(p, IRON, [(z - 0.03, 0.009), (z, 0.009)], centre=(px, py), n=8)
    block(p, IRON, (px - 0.03, py + 0.002, z - 0.03), (px - 0.004, -0.043, z - 0.006))
    with p.part(GATE, pivot=(px, py, 0.475), kind=HINGE, axis="z", limit=GATE_SWING):
        lathe(p, IRON, [(z - 0.001, 0.009), (z + 0.04, 0.009)], centre=(px, py), n=8)
        block(p, IRON, (px, -0.054, z), (-0.19, -0.047, z + 0.038), cut=0.002)


def _picket_leaf(p):
    for k in range(8):
        _picket(p, -0.455 + 0.13 * k, -0.048, -0.028)
    for z in (0.25, 0.7):
        block(p, WHITE, (-0.488, -0.03, z - 0.045), (0.488, 0.012, z + 0.045))
    brace = [(-0.46, 0.294), (-0.36, 0.294), (0.46, 0.656), (0.36, 0.656)]
    prism(p, WHITE, brace, -0.029, 0.01, plane="y")


@piece("Picket_Gate")
def picket_gate():
    """A braced picket gate on two strap hinges between its own posts. Its latch bar turns on a plate on the gate and drops behind the
    keeper's upstand, so it has to be lifted (the part `Latch`, riding on the gate) before the gate can swing."""
    p = Prop("GR_Fence_Picket_Gate_01")
    for x in (-_GATE_POST, _GATE_POST):
        _square_post(p, WHITE, x, 1.0, front=-0.045)
    px, py = _PIVOT
    with p.part(GATE, pivot=(px, py, 0.475), kind=HINGE, axis="z", limit=GATE_SWING, under=("Latch",)):
        _picket_leaf(p)
        block(p, IRON, (0.39, -0.052, 0.73), (0.44, -0.047, 0.785), cut=0.002)
    with p.part("Latch", pivot=(0.415, -0.056, 0.7575), kind=HINGE, axis="y", limit=-35, on=GATE):
        block(p, IRON, (0.35, -0.06, 0.746), (0.535, -0.052, 0.769), cut=0.002)
        lib.tube(p, IRON, "y", [(-0.064, 0.009, 0.009, 0.415, 0.7575), (-0.0515, 0.009, 0.009, 0.415, 0.7575)], n=8)
    for z in (0.22, 0.68):
        _picket_hinge(p, z)
    block(p, IRON, (0.51, -0.07, 0.72), (0.54, -0.043, 0.745), cut=0.002)
    block(p, IRON, (0.51, -0.07, 0.74), (0.54, -0.062, 0.785), cut=0.002)
    return p


# ===== Chain link ===============================================================================================
def _clip_line(start, along, outline):
    """The stretch (t0, t1) of the line start + t*along inside a convex counter-clockwise outline, or None."""
    lo, hi = -10.0, 10.0
    for a, b in zip(outline, outline[1:] + outline[:1]):
        nx, ny = a[1] - b[1], b[0] - a[0]
        side = nx * (start[0] - a[0]) + ny * (start[1] - a[1])
        rate = nx * along[0] + ny * along[1]
        if rate > 1e-9:
            lo = max(lo, -side / rate)
        elif rate < -1e-9:
            hi = min(hi, -side / rate)
        elif side < 0:
            return None
    return (lo, hi) if hi - lo > 0.012 else None


def _cord(p, a, b, joint):
    """A three-sided wire from a to b; an end at x = +-joint is cut off upright, to meet the next panel's wire."""
    along = (Vector(b) - Vector(a)).normalized()
    side = along.cross(Vector((0, 1, 0)))
    offsets = [(side * cos(2 * pi * k / 3) + Vector((0, 1, 0)) * sin(2 * pi * k / 3)) * 0.0036 for k in range(3)]
    rings = []
    for end in (Vector(a), Vector(b)):
        cut = abs(abs(end.x) - joint) < 1e-6
        rings.append([end + o - along * (o.x / along.x if cut else 0.0) for o in offsets])
    lib.skin(p, GALV, rings)


def _mesh(p, outline, step, joint=-1.0):
    """Diamond wire at 45 degrees clipped to a convex outline in XZ; the two directions lie a wire apart, as woven."""
    for slant, depth in ((1, -0.0028), (-1, 0.0028)):
        for k in range(-32, 32):
            start = (k * step + step / 2, 0.0)
            along = (slant * 2 ** -0.5, 2 ** -0.5)
            span = _clip_line(start, along, outline)
            if span:
                ends = [(start[0] + along[0] * t, depth, along[1] * t) for t in span]
                _cord(p, *ends, joint)


def _pipe_post(p, x, y, top, radius):
    lathe(p, GALV, [(0.0, radius), (top - 0.045, radius)], centre=(x, y), n=10)
    cap = radius + 0.006
    lathe(p, GALV, [(top - 0.052, cap), (top - 0.028, cap), (top - 0.01, cap * 0.7), (top, cap * 0.2)], centre=(x, y), n=10)


@piece("Fence_ChainLink")
def chain_link_fence():
    """Diamond wire in a pipe frame on two posts with domed caps; the mesh runs on into the next panel (pitch 3.0 m, 25 diamonds)."""
    p = Prop("GR_Fence_ChainLink_01")
    low, high = 0.08, 1.74
    for z in (low, high):
        lib.tube(p, GALV, "x", [(-1.5, 0.022, 0.022, 0.0, z), (1.5, 0.022, 0.022, 0.0, z)], n=8)
    _mesh(p, inlay.rect(-1.5, low, 1.5, high), 0.12, joint=1.5)
    for x in (-0.75, 0.75):
        _pipe_post(p, x, 0.035, 1.8, 0.03)
    return p


_CHAIN_POST = 0.725                 # each gate post from the middle: a panel, ending at 0.75, runs 1 cm into it
_CHAIN_PIVOT = (-_CHAIN_POST + 0.045, -0.04)
_LEAF = _CHAIN_POST - 0.095          # half the width of the gate frame between its pipes' middles


def _chain_hinge(p, z):
    """A collar on the post carrying the pin, and the gate's arm turning on it."""
    px, py = _CHAIN_PIVOT
    lathe(p, IRON, [(z - 0.04, 0.042), (z, 0.042)], centre=(-_CHAIN_POST, 0.0), n=10)
    inlay.bar(p, IRON, [(-_CHAIN_POST + 0.018, -0.016, z - 0.02), (px, py, z - 0.02)], 0.011)
    lathe(p, IRON, [(z - 0.03, 0.01), (z, 0.01)], centre=(px, py), n=8)
    with p.part(GATE, pivot=(px, py, 0.92), kind=HINGE, axis="z", limit=GATE_SWING):
        lathe(p, IRON, [(z - 0.001, 0.012), (z + 0.04, 0.012)], centre=(px, py), n=8)
        lathe(p, IRON, [(z + 0.038, 0.0045), (z + 0.11, 0.0045)], centre=(px, py), n=8)      # the top of the hinge pin
        inlay.bar(p, IRON, [(px, py, z + 0.02), (-_LEAF, 0.0, z + 0.02)], 0.011)


def _fork_latch(p, z):
    """A fork on the gate, one prong above and one below a catch tab on the latch post."""
    for z0 in (z - 0.02, z + 0.006):
        block(p, IRON, (_LEAF + 0.005, -0.012, z0), (_LEAF + 0.051, 0.012, z0 + 0.014))
    block(p, IRON, (_LEAF - 0.02, -0.028, z - 0.03), (_LEAF + 0.01, 0.028, z + 0.03), cut=0.004)


@piece("ChainLink_Gate")
def chain_link_gate():
    """A wire gate in its own pipe frame, hinged on one post, its fork closing on a catch on the other."""
    p = Prop("GR_Fence_ChainLink_Gate_01")
    for x in (-_CHAIN_POST, _CHAIN_POST):
        _pipe_post(p, x, 0.0, 1.8, 0.035)
    x0, x1, z0, z1, cut = -_LEAF, _LEAF, 0.1, 1.74, 0.07
    outline = [(x0 + cut, z0), (x1 - cut, z0), (x1, z0 + cut), (x1, z1 - cut), (x1 - cut, z1), (x0 + cut, z1),
               (x0, z1 - cut), (x0, z0 + cut)]
    px, py = _CHAIN_PIVOT
    with p.part(GATE, pivot=(px, py, 0.92), kind=HINGE, axis="z", limit=GATE_SWING):
        sweep(p, GALV, [(u, 0.0, v) for u, v in outline], 0.02, n=8, closed=True)
        _mesh(p, outline, 0.11)
        _fork_latch(p, 1.0)
    block(p, IRON, (_LEAF + 0.041, -0.01, 0.994), (_LEAF + 0.07, 0.01, 1.006))
    lathe(p, IRON, [(0.975, 0.041), (1.025, 0.041)], centre=(_CHAIN_POST, 0.0), n=10)
    for z in (0.38, 1.5):
        _chain_hinge(p, z)
    return p


# ===== Privacy fence ============================================================================================
# how much lower than the tallest each board's top is
_DIP = (0.004, 0.012, 0.0, 0.008, 0.015, 0.003, 0.01, 0.001, 0.013, 0.006, 0.0, 0.011, 0.005, 0.014, 0.002, 0.009)


@piece("Fence_Privacy")
def privacy_fence():
    """Upright boards with thin dark joints, tops a little uneven, three rails behind them and two capped posts (pitch 2.4 m)."""
    p = Prop("GR_Fence_Privacy_01")
    for k, dip in enumerate(_DIP):
        x0 = -1.2 + 0.15 * k + 0.004
        x1, top = x0 + 0.142, 1.77 - dip
        outline = [(x0, 0.03), (x1, 0.03), (x1, top - 0.025), (x1 - 0.025, top), (x0 + 0.025, top), (x0, top - 0.025)]
        prism(p, BOARD, outline, -0.04, -0.02, plane="y")
    for k in range(17):
        x = -1.2 + 0.15 * k
        block(p, DARK, (max(x - 0.006, -1.199), -0.028, 0.04), (min(x + 0.006, 1.199), -0.022, 1.72))
    for z in (0.25, 0.95, 1.6):
        block(p, RAIL, (-1.2, -0.023, z - 0.045), (1.2, 0.022, z + 0.045))
    for x in (-0.6, 0.6):
        _square_post(p, RAIL, x, 1.8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
