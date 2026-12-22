"""Cardboard boxes, an attached-lid tote and a milk crate (docs/assets/briefs/containers-street.md), and the entry point for the rest of the
group: fresh_pallets.py and fresh_cases.py.

Run through tools/build_site_assets.py, group "street_boxes".
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_cases
import fresh_inlay as inlay
import fresh_lib as lib
import fresh_pallets
from fresh_lib import Prop, block, chamfered, frame, prism, sweep

CARD = "tan"
CARD_IN = "wallpaper"
TAPE = "crust"
SEAM = "wood_dark"
INK = "black"
WHITE = "label_white"
GALV = "metal_galv"
TOTE = "office_grey"
LIDS = "truck_blue"
CRATE = "cloth_red"
FLAP = 0.004
HINGE = "hinge"

PIECES, piece = lib.registry()

SMALL = (0.41, 0.31, 0.31)
MEDIUM = (0.46, 0.46, 0.41)
LARGE = (0.46, 0.46, 0.61)


def _arrows(cu, cv, size):
    """Two 'this way up' arrows side by side over a line."""
    out = []
    for x in (cu - size * 0.6, cu + size * 0.6):
        out.append((INK, [(x - size * 0.18, cv - size * 0.7), (x + size * 0.18, cv - size * 0.7), (x + size * 0.18, cv), (x + size * 0.5, cv),
                          (x, cv + size * 0.7), (x - size * 0.5, cv), (x - size * 0.18, cv)]))
    return out + [(INK, inlay.rect(cu - size * 1.1, cv - size * 0.95, cu + size * 1.1, cv - size * 0.82))]


def _closed_box(name, size, front_marks, end_marks=()):
    """A taped box as its own prop."""
    p = Prop(name)
    _box_into(p, size, front_marks, end_marks)
    return p


def _box_into(p, size, front_marks, end_marks=()):
    """A taped box standing on the floor at the origin: six card faces, the seam where the flaps meet, and tape over it and down both ends."""
    w, d, h = size
    hw, hd = w / 2, d / 2
    inlay.inlay(p, CARD, inlay.rect(-hw, 0, hw, h), inlay.plane((0, -hd, 0), (1, 0, 0), (0, 0, 1)), front_marks)
    inlay.inlay(p, CARD, inlay.rect(-hw, 0, hw, h), inlay.plane((0, hd, 0), (-1, 0, 0), (0, 0, 1)))
    inlay.inlay(p, CARD, inlay.rect(-hd, 0, hd, h), inlay.plane((hw, 0, 0), (0, 1, 0), (0, 0, 1)), end_marks)
    inlay.inlay(p, CARD, inlay.rect(-hd, 0, hd, h), inlay.plane((-hw, 0, 0), (0, -1, 0), (0, 0, 1)), end_marks)
    inlay.inlay(p, CARD, inlay.rect(-hw, -hd, hw, hd), inlay.plane((0, 0, h), (1, 0, 0), (0, 1, 0)),
                [(SEAM, inlay.rect(-hw, -0.0015, hw, 0.0015))])
    inlay.inlay(p, CARD, inlay.rect(-hd, -hw, hd, hw), inlay.plane((0, 0, 0), (0, 1, 0), (1, 0, 0)),
                [(SEAM, inlay.rect(-0.0015, -hw, 0.0015, hw))])
    t = 0.001
    tape = [(-hw - t, h - 0.06), (-hw - t, h + t), (hw + t, h + t), (hw + t, h - 0.06),
            (hw - t, h - 0.06), (hw - t, h - t), (-hw + t, h - t), (-hw + t, h - 0.06)]
    prism(p, TAPE, tape, -0.025, 0.025, plane="y")


def _flap(p, profile, place, inward, span):
    """A card flap: its (distance in from the wall, height) outline pulled across `span`; the underside is the box's inside colour.
    place(s, z, t) puts a point in space; inward is the direction s grows in."""
    ends = [(t, [place(s, z, t) for s, z in profile]) for t in span]
    mid = sum(s for s, _ in profile) / len(profile)
    for t, points in ends:
        out = [a - b for a, b in zip(place(mid, profile[0][1], t), place(mid, profile[0][1], sum(span) / 2))]
        inlay.face_towards(p, CARD, points, out)
    for k, (s0, z0) in enumerate(profile):
        s1, z1 = profile[(k + 1) % len(profile)]
        ns, nz = z1 - z0, s0 - s1                       # the edge's outward normal (the outline runs counter-clockwise)
        normal = [inward[0] * ns, inward[1] * ns, nz]
        under = nz < -abs(ns)
        inlay.face_towards(p, CARD_IN if under else CARD, [ends[0][1][k], ends[0][1][(k + 1) % len(profile)],
                                                           ends[1][1][(k + 1) % len(profile)], ends[1][1][k]], normal)


def _open_box(name, size):
    """A hollow box with its four flaps: the short ones shut first, the long ones over them."""
    w, d, h = size
    p = Prop(name)
    hw, hd, top = w / 2, d / 2, h - 2 * FLAP
    wall = 0.005
    outer = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    inner = [(-hw + wall, -hd + wall), (hw - wall, -hd + wall), (hw - wall, hd - wall), (-hw + wall, hd - wall)]
    rings = [[(x, y, z) for x, y in pts] for pts, z in ((outer, 0.0), (outer, top), (inner, top), (inner, 0.006))]
    inlay.shell(p, rings, lambda i, k: CARD_IN if i == 2 else CARD, caps=(CARD, CARD_IN))
    reach = min(hw, hd)
    long_profile = [(0.0, top), (0.006, top), (0.006, top + FLAP), (hd - 0.0003, top + FLAP), (hd - 0.0003, top + 2 * FLAP),
                    (2 * FLAP, top + 2 * FLAP)]
    short_profile = [(0.0, top), (reach - 0.0003, top), (reach - 0.0003, top + FLAP), (0.0, top + FLAP)]
    for role, side, rest in (("FlapFront", -1, 230), ("FlapBack", 1, 140)):
        with p.part(role, pivot=(0, side * hd, top), kind=HINGE, axis="x", limit=-side * 240, rest=-side * rest):
            _flap(p, long_profile, lambda s, z, t, e=side: (t, e * (hd - s), z), (0, -side), (-hw, hw))
    for role, side, rest in (("FlapLeft", -1, 200), ("FlapRight", 1, 115)):
        with p.part(role, pivot=(side * hw, 0, top), kind=HINGE, axis="y", limit=side * 240, rest=side * rest, under=("FlapFront", "FlapBack")):
            _flap(p, short_profile, lambda s, z, t, e=side: (e * (hw - s), t, z), (-side, 0), (-hd + 0.006, hd - 0.006))
    return p


@piece("BoxSmall")
def box_small():
    """A small taped moving box with a blank white label."""
    return _closed_box("GC_Box_Small_01", SMALL, [(WHITE, inlay.rect(-0.07, 0.09, 0.07, 0.18))])


@piece("BoxMedium")
def box_medium():
    """A medium taped box with a pair of up arrows."""
    return _closed_box("GC_Box_Medium_01", MEDIUM, _arrows(0.08, 0.15, 0.09))


@piece("BoxLarge")
def box_large():
    """A large taped box with a hand hole slot in each end."""
    return _closed_box("GC_Box_Large_01", LARGE, [], [(INK, chamfered(0, LARGE[2] - 0.13, 0.055, 0.019, 0.015))])


@piece("BoxSmallOpen")
def box_small_open():
    """An open small box."""
    return _open_box("GC_Box_Small_Open_01", SMALL)


@piece("BoxMediumOpen")
def box_medium_open():
    """An open medium box."""
    return _open_box("GC_Box_Medium_Open_01", MEDIUM)


@piece("BoxLargeOpen")
def box_large_open():
    """An open large box."""
    return _open_box("GC_Box_Large_Open_01", LARGE)


def _teeth():
    """The interlocking edge both lid leaves share, running along x."""
    n, x0, step = 10, -0.272, 0.0544
    points = []
    for k in range(n):
        y = 0.012 if k % 2 == 0 else -0.012
        points += [(x0 + k * step, y), (x0 + (k + 1) * step, y)]
    return points


def _rib(p, x, side):
    """A moulded rib up a long side of the tote, following its taper, 4 mm proud."""
    rings = []
    for z in (0.02, 0.285):
        wall = 0.17 + 0.02 * z / 0.298
        inner, outer = side * (wall - 0.002), side * (wall + 0.004)
        ring = [(x - 0.009, inner, z), (x + 0.009, inner, z), (x + 0.005, outer, z), (x - 0.005, outer, z)]
        rings.append(ring if side > 0 else [ring[1], ring[0], ring[3], ring[2]])
    inlay.shell(p, rings, lambda i, k: TOTE, caps=(TOTE, TOTE))


def _grip(p, side):
    """The moulded hand ledge at one end: a top, a front lip and two closed sides, open underneath."""
    def box(x0, x1, y0, y1, z0, z1):
        block(p, TOTE, (min(side * x0, side * x1), y0, z0), (max(side * x0, side * x1), y1, z1))

    box(0.253, 0.278, -0.06, 0.06, 0.263, 0.272)
    box(0.27, 0.278, -0.052, 0.052, 0.246, 0.263)
    for y0, y1 in ((-0.06, -0.052), (0.052, 0.06)):
        box(0.253, 0.278, y0, y1, 0.246, 0.263)


@piece("Tote")
def tote():
    """An attached-lid tote: a tapered tub with a rim and ribs, two toothed lid leaves hinged on rods along the long sides."""
    p = Prop("GC_Tote_01")

    def ring(hx, hy, z):
        return [(x, y, z) for x, y in chamfered(0, 0, hx, hy, 0.02)]

    rings = [ring(0.24, 0.17, 0.0), ring(0.262, 0.19, 0.298), ring(0.254, 0.182, 0.298), ring(0.233, 0.163, 0.008)]
    inlay.shell(p, rings, lambda i, k: TOTE, caps=(TOTE, TOTE))
    frame(p, TOTE, chamfered(0, 0, 0.274, 0.2, 0.022), chamfered(0, 0, 0.254, 0.182, 0.02), 0.284, 0.306, bevel=0.003)
    for x in (-0.1, 0.1):
        for side in (-1, 1):
            _rib(p, x, side)
    for side in (-1, 1):
        _grip(p, side)
    teeth = _teeth()
    for role, side in (("LidFront", -1), ("LidBack", 1)):
        pivot_y = side * 0.214
        outline = [(-0.272, pivot_y)] + teeth + [(0.272, pivot_y)]
        sweep(p, GALV, [(-0.265, pivot_y, 0.306), (0.265, pivot_y, 0.306)], 0.0045, n=6)
        for x in (-0.2, 0.0, 0.2):
            block(p, TOTE, (x - 0.015, min(side * 0.198, side * 0.219), 0.296), (x + 0.015, max(side * 0.198, side * 0.219), 0.3058))
        with p.part(role, pivot=(0, pivot_y, 0.306), kind=HINGE, axis="x", limit=-side * 265):
            prism(p, LIDS, outline, 0.306, 0.318, bevel=0.0025)
            for x in (-0.13, 0.13):
                lib.lathe(p, LIDS, [(x - 0.03, 0.0075), (x + 0.03, 0.0075)], centre=(pivot_y, 0.3075), axis="x", n=8)
    return p


_WALL_COLUMNS = ((-0.135, -0.0765), (-0.0645, -0.006), (0.006, 0.0645), (0.0765, 0.135))
_FLOOR_COLUMNS = ((-0.135, -0.053), (-0.041, 0.041), (0.053, 0.135))


@piece("MilkCrate")
def milk_crate():
    """A milk crate: a see-through grid of bars on four walls and the floor, corner posts, a rim with a hand hole on each side."""
    p = Prop("GC_MilkCrate_01")
    half, thick = 0.165, 0.012
    holes = [inlay.rect(u0, v0, u1, v1) for u0, u1 in _WALL_COLUMNS for v0, v1 in ((0.035, 0.09), (0.102, 0.147), (0.159, 0.19))]
    holes.append(inlay.rect(-0.079, 0.213, 0.079, 0.251))
    for side in (-1, 1):
        inlay.slab(p, CRATE, inlay.rect(-half, 0.0, half, 0.28), inlay.plane((0, side * half, 0), (-side, 0, 0), (0, 0, 1)), thick,
                   holes=holes)
        inlay.slab(p, CRATE, inlay.rect(thick - half, 0.0, half - thick, 0.28), inlay.plane((side * half, 0, 0), (0, side, 0), (0, 0, 1)),
                   thick, holes=holes)
    inner = half - thick
    floor = [inlay.rect(x0, y0, x1, y1) for x0, x1 in _FLOOR_COLUMNS for y0, y1 in _FLOOR_COLUMNS]
    inlay.slab(p, CRATE, inlay.rect(-inner, -inner, inner, inner), inlay.plane((0, 0, 0.014), (1, 0, 0), (0, 1, 0)), 0.012, holes=floor)
    return p


PIECES.update(fresh_pallets.PIECES)
PIECES.update(fresh_cases.PIECES)

if __name__ == "__main__":
    lib.run(PIECES, "Props")
