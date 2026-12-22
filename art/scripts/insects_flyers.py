"""The fliers: honeybee, wasp, butterflies, moth, dragonfly, housefly and mosquito (shapes: insect_shapes.py; the brief: docs/assets/briefs/insects.md)."""

from insect_shapes import (BLACK, DARK, GLASS, GOLD, GREY, RED, V, WHITE, YELLOW, antenna, ball, body, critter, disc, eye, legs, loft,
                           moving, part, patch, plate, ring, side, side_tag, tube)

GROUP = "flyers"
WING = "Wing"
WINGH = "WingH"
WINGF = "WingF"
TEAL, BLUE_EYE, STRIPE, FUR = "trailer_teal", "tile_blue", "tile_green", "dead_wood"
LINEN, ASH, ORANGE, BLUE = "linen", "fabric_grey", "food_orange", "wing_blue"


def wing(p, role, s, pivot, pts, z, rise, fill=GLASS, rim=None, thick=0.18, inset=0.82):
    """One wing of side s: an outline (|x|, y), rising `rise` per unit of x from height z, a bone at its root."""
    with part(p, role, s, (s * pivot[0], pivot[1], pivot[2])):
        plate(p, [(s * x, y, z + x * rise) for x, y in pts], fill, rim, thick=thick, inset=inset)


@critter(GROUP, "Honeybee", "GN_Honeybee_01", "bee", 16.4, -0.41)
def honeybee(p):
    """Bold yellow and black rings on a fat abdomen with a sting, a dark ragged furry thorax with a gold collar, long glassy wings, big dark eyes."""
    loft(p, lambda i, j: GOLD if i == 0 else DARK,
         [ring(y, 6.2, w, h, low, fuzz=fz) for y, w, h, low, fz in ((-3.0, 1.5, 1.5, 1.3, 0.0), (-2.2, 2.6, 2.5, 2.0, 0.1), (-1.0, 2.8, 2.7, 2.1, 0.1),
                                                                    (0.3, 2.7, 2.6, 2.0, 0.1), (1.2, 2.0, 1.9, 1.5, 0.1), (1.9, 1.0, 1.0, 0.9, 0.0))])
    stations = [(1.9, 5.6, 0.9, 0.9), (2.5, 5.5, 3.3, 2.9), (3.6, 5.3, 4.3, 3.6), (4.8, 5.15, 4.5, 3.7), (6.0, 4.95, 4.1, 3.4), (7.2, 4.7, 3.3, 2.8),
                (8.4, 4.4, 2.1, 1.8), (9.4, 4.05, 0, 0)]
    bands = [GOLD, GOLD, BLACK, GOLD, BLACK, GOLD, BLACK]
    body(p, lambda i, j: bands[i], stations)
    tube(p, BLACK, [(0, 9.1, 4.2), (0, 10.2, 3.8)], [0.32, 0], n=4)
    loft(p, lambda i, j: GOLD if i < 2 and side(6, j) <= 1 else BLACK,
         [ring(-5.7, 4.9, 0.8, 0.9, 0.9, n=6), ring(-4.8, 5.5, 2.3, 2.1, 2.3, n=6), ring(-3.3, 5.8, 2.1, 1.9, 1.6, n=6), ring(-2.6, 5.9, 0.8, 0.8, n=6)])
    for s in (-1, 1):
        eye(p, s, (2.1, -4.65, 5.7), (1.15, 1.3, 2.05), glint=0.45)
        antenna(p, s, [(0.55, -4.85, 6.6), (1.2, -6.0, 8.5), (2.0, -7.8, 8.1)], 0.2)
        wing(p, WINGF, s, (0.8, -0.9, 8.4), [(0.45, -1.3), (4.6, -2.4), (10.2, -2.0), (12.4, 0.2), (11.0, 2.0), (6.0, 1.6), (0.6, 0.1)],
             8.45, 0.1, rim=[BLACK] * 3 + [GLASS] * 4)
        wing(p, WINGH, s, (1.0, 0.5, 8.2), [(0.7, 0.3), (5.0, 1.7), (8.4, 3.0), (7.6, 4.6), (4.2, 4.0), (0.9, 1.4)], 8.2, 0.08, thick=0.14)
    table = []
    for y0, fx, fy in ((-2.0, 3.8, -4.4), (-0.4, 5.0, -0.2), (1.0, 4.6, 4.2)):
        table.append(((1.4, y0, 4.8), (fx * 0.72, y0 + (fy - y0) * 0.35, 3.9), (fx * 0.85, y0 + (fy - y0) * 0.75, 1.6), (fx, fy, 0.25)))
    legs(p, table, [0.55, 0.42, 0.34, 0.2], moves=False)


@critter(GROUP, "Wasp", "GN_Wasp_01", "wasp", 21.3, -0.45)
def wasp(p):
    """Sharp and lean: a yellow face, a black thorax with yellow shoulders, a thread of a waist, a pointed abdomen ringed hard, a long sting, yellow legs."""
    shoulders = [patch(YELLOW, [(s * x, y, z) for x, y, z in ((1.4, -3.5, 8.55), (2.0, -3.5, 7.5), (2.05, -1.9, 7.45), (1.45, -1.9, 8.4))],
                       (s * 0.87, 0, 0.49), reach=1.0) for s in (-1, 1)]
    body(p, BLACK, [(-5.2, 6.4, 1.2, 1.2), (-3.8, 6.7, 2.4, 2.4, 1.9), (-1.6, 6.6, 2.5, 2.3, 1.9), (0.2, 6.2, 1.3, 1.3)], n=6, marks=shoulders)
    tube(p, BLACK, [(0, 0.0, 6.1), (0, 1.2, 5.7), (0, 2.4, 5.5)], [0.55, 0.4, 0.55], n=4)
    stations = [(2.2, 5.5, 0.6, 0.6), (3.2, 5.45, 2.2, 2.2), (4.4, 5.3, 2.9, 2.7), (5.2, 5.2, 3.0, 2.75), (6.6, 4.95, 2.8, 2.55), (7.4, 4.8, 2.5, 2.3),
                (9.0, 4.3, 1.7, 1.55), (10.8, 3.6, 0, 0)]
    bands = [BLACK, YELLOW, BLACK, YELLOW, BLACK, YELLOW, BLACK]
    body(p, lambda i, j: bands[i], stations)
    tube(p, BLACK, [(0, 10.3, 3.8), (0, 12.2, 2.9)], [0.28, 0], n=4)
    loft(p, lambda i, j: YELLOW if i < 2 else BLACK,
         [ring(-8.3, 5.6, 0.7, 0.8, 1.2, n=6), ring(-7.5, 6.2, 2.2, 2.0, 2.3, n=6), ring(-6.0, 6.7, 2.2, 2.0, 1.7, n=6), ring(-5.0, 6.6, 0.8, 0.8, n=6)])
    for s in (-1, 1):
        eye(p, s, (1.9, -7.1, 6.9), (0.85, 1.05, 1.6), glint=0.35)
        antenna(p, s, [(0.6, -7.8, 7.6), (1.5, -9.4, 9.8), (3.0, -11.0, 8.8)], 0.25)
        wing(p, WINGF, s, (1.0, -2.6, 8.55), [(0.7, -3.0), (5.0, -3.2), (10.8, -0.6), (12.6, 2.2), (10.8, 3.2), (5.4, 1.0), (0.9, -1.6)],
             8.6, 0.1, rim=[BLACK] * 3 + [GLASS] * 4)
        wing(p, WINGH, s, (1.0, -1.2, 8.1), [(0.7, -1.4), (5.0, 0.6), (8.6, 2.6), (7.6, 4.2), (4.4, 3.2), (0.9, -0.2)], 8.1, 0.08, thick=0.14)
    table = []
    for y0, fx, fy in ((-3.8, 4.4, -7.4), (-2.2, 6.0, -1.6), (-0.6, 5.6, 5.8)):
        table.append(((1.5, y0, 5.0), (fx * 0.7, y0 + (fy - y0) * 0.35, 4.6), (fx * 0.85, y0 + (fy - y0) * 0.75, 1.6), (fx, fy, 0.25)))
    legs(p, table, [0.5, 0.4, 0.28, 0.18], colour=[BLACK, YELLOW, YELLOW], moves=False)


def butterfly(p, fill):
    """Two big wings a side with a thick black margin dotted white and veins running in; a big-headed, big-eyed furry body and long clubbed feelers."""
    bands = [BLACK, GREY, BLACK, GREY, BLACK]
    body(p, lambda i, j: bands[i], [(1.0, 3.6, 1.9, 1.9), (4.0, 3.4, 2.5, 2.3), (7.0, 3.3, 2.3, 2.1), (10.0, 3.2, 1.7, 1.6), (13.0, 3.2, 0.9, 0.9),
                                    (15.0, 3.2, 0, 0)], n=6)
    loft(p, lambda i, j: GREY if side(6, j) == 0 else BLACK,
         [ring(-7.6, 4.4, 1.8, 2.0, n=6), ring(-5.6, 5.0, 4.2, 4.8, 3.2, n=6), ring(-2.0, 4.9, 4.5, 4.9, 3.2, n=6), ring(1.4, 3.8, 1.8, 1.9, n=6)])
    loft(p, lambda i, j: GREY if i == 0 else BLACK,
         [ring(-12.8, 5.0, 1.8, 1.9, n=6), ring(-10.8, 6.6, 4.4, 4.4, n=6), ring(-8.6, 6.1, 3.5, 3.6, n=6), ring(-7.2, 5.0, 1.0, 1.0, n=6)])
    for s in (-1, 1):
        glint = disc(WHITE, (s * 4.67, -12.8, 9.15), (s * 0.5, -0.7, 0.5), 1.3, n=3)          # a triangle: the cheapest glint
        eye(p, s, (3.5, -11.2, 7.8), (2.6, 2.5, 3.0), marks=[glint])
        antenna(p, s, [(1.4, -11.2, 10.0), (5.6, -19.0, 14.0), (7.6, -22.6, 15.0)], 0.45, club=1.15)
        butterfly_wings(p, s, fill)
    table = []
    for y0, fy in ((-6.0, -9.5), (-3.5, -3.0), (-1.0, 3.5)):
        table.append(((2.0, y0, 2.8), (4.6, (y0 + fy) / 2, 2.6), (5.8, fy, 0.3)))
    legs(p, table, [0.75, 0.55, 0.35], moves=False)


def butterfly_wings(p, s, fill):
    lift = 0.44
    def at(x, y, lo=0.0):
        return V((s * x, y, 3.8 + lo + lift * (x - 1.5)))                       # one flat plane, its root a hair inside the thorax

    fore = [(1.4, -7.0), (13, -20.0), (37, -27.0), (43.5, -23.0), (38, -7.0), (20, -2.2), (1.4, -2.6)]
    hind = [(1.4, -2.0), (22, -0.5), (33.5, 9.0), (28, 19.5), (18, 23.0), (1.4, 4.0)]
    def dots(outline, inset, at_edge, lo, both):                          # white dots in the black margin
        mid = [sum(q[k] for q in outline) / len(outline) for k in (0, 1)]
        out = []
        for edge, t in at_edge:
            (ax, ay), (bx, by) = outline[edge], outline[edge + 1]
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            deep = (1.0 - inset) / 2                                      # half way across the margin
            x, y = x + (mid[0] - x) * deep, y + (mid[1] - y) * deep
            out.append(disc(WHITE, at(x, y, lo), (0, 0, 1), 1.45, n=4, both=both, reach=0.6))
        return out

    def vein(root, tip, lo):                                              # a black wedge from the root out into the colour
        a, b = at(*root, lo), at(*tip, lo)
        across = V((-(b.y - a.y), b.x - a.x, 0)).normalized()
        return patch(BLACK, [a + across * 0.8, a - across * 0.8, b], reach=1.0)

    with part(p, WING, s, (s * 1.5, -4.0, 3.8)):
        plate(p, [at(x, y) for x, y in fore], fill, BLACK, thick=0.7, inset=0.73,
              marks=dots(fore, 0.73, ((2, 0.5), (3, 0.3), (3, 0.75)), 0.0, True) + [vein((12, -10.0), (28.0, -17.5), 0.0)])
        plate(p, [at(x, y, -0.45) for x, y in hind], fill, BLACK, thick=0.7, inset=0.72,
              marks=dots(hind, 0.72, ((2, 0.5), (3, 0.5)), -0.45, False) + [vein((10, 4.0), (20.5, 10.0), -0.45)])


@critter(GROUP, "Butterfly_Monarch", "GN_Butterfly_Monarch_01", "butterfly", 81.2, -0.5, span=True)
def butterfly_monarch(p):
    butterfly(p, ORANGE)


@critter(GROUP, "Butterfly_Blue", "GN_Butterfly_Blue_01", "butterfly", 81.2, -0.5, span=True)
def butterfly_blue(p):
    butterfly(p, BLUE)


@critter(GROUP, "Moth", "GN_Moth_01", "moth", 47.7, -0.1, span=True)
def moth(p):
    """A furry delta: broad swept fore wings with a pale zigzag band, grey hind wings peeping out, a fat fuzzy body and two feathery combs."""
    loft(p, lambda i, j: LINEN if i % 2 else FUR,
         [ring(y, 3.0, w, w * 0.9, fuzz=0.1) for y, w in ((-0.5, 2.4), (2.0, 2.9), (4.5, 2.6), (7.0, 2.1), (9.5, 1.3))] + [ring(11.0, 3.0, 0, 0)])
    loft(p, FUR, [ring(-6.6, 3.4, 1.8, 1.8, fuzz=0.1), ring(-4.4, 3.8, 3.4, 3.1, fuzz=0.14), ring(-1.6, 3.6, 3.2, 3.0, fuzz=0.14), ring(0.4, 3.2, 1.6, 1.6)])
    loft(p, LINEN, [ring(-7.4, 3.5, 2.0, 2.0, fuzz=0.14), ring(-6.2, 3.7, 2.9, 2.7, fuzz=0.18), ring(-5.0, 3.7, 2.2, 2.2)])
    body(p, FUR, [(-9.6, 3.2, 1.0, 1.0), (-8.2, 3.4, 2.0, 1.8), (-6.8, 3.4, 1.4, 1.4)], n=6)
    for s in (-1, 1):
        eye(p, s, (1.7, -8.4, 3.7), (1.2, 1.3, 1.3), glint=0.45)
        with part(p, "Antenna", s, (s * 0.9, -8.8, 4.6)):
            tube(p, FUR, [(s * 0.9, -8.6, 4.4), (s * 4.0, -12.6, 6.2), (s * 7.0, -15.0, 6.4)], [0.35, 0.3, 0.15])
            plate(p, [(s * x, y, z) for x, y, z in ((1.4, -9.4, 4.8), (3.6, -13.8, 6.2), (7.0, -15.2, 6.4), (6.0, -12.6, 5.8), (3.4, -10.6, 5.2))],
                  LINEN, thick=0.3)
        with part(p, WING, s, (s * 1.8, -2.5, 3.4)):
            fore = [(1.6, -5.4), (10, -8.4), (23.6, -6.0), (21, 2.0), (13, 5.6), (1.6, 1.0)]
            band = [(6.0, -5.6), (9.5, -2.4), (7.6, 0.6), (11.5, 3.0), (14.2, 2.4), (11.0, 0.2), (12.8, -2.6), (9.0, -6.4)]
            marks = [patch(LINEN, [(s * x, y, 4.0 + 0.1 * x) for x, y in band], reach=1.0),                  # the pale zigzag
                     disc(DARK, (s * 16.8, -3.4, 5.68), (-s * 0.1, 0, 1), 2.0, n=8)]                          # the eyespot
            plate(p, [(s * x, y, 4.0 + 0.1 * x) for x, y in fore], FUR, GREY, thick=0.6, inset=0.86, marks=marks)
            plate(p, [(s * x, y, 3.4 + 0.08 * x) for x, y in ((1.6, 0.0), (13, 1.5), (18.5, 8.0), (13, 13.0), (5, 11.0), (3.2, 4.8))], GREY, LINEN,
                  thick=0.4, inset=0.72)
    table = [((1.6, y0, 2.4), (3.8, (y0 + fy) / 2, 2.6), (5.0, fy, 0.3)) for y0, fy in ((-4.5, -7.5), (-1.5, 1.5), (0.6, 5.0))]
    legs(p, table, [0.6, 0.45, 0.25], colour=FUR, moves=False)


@critter(GROUP, "Dragonfly", "GN_Dragonfly_01", "dragonfly", 61.2, 16.39)
def dragonfly(p):
    """Goggle eyes that meet on top, a humped thorax with dark side stripes, a long needle of a banded tail, four long flat wings."""
    stripes = [patch(BLACK, [(s * 3.0, y0 - 0.4, 6.75), (s * 3.0, y0 + 0.4, 6.75), (s * 3.0, y1 + 0.4, 5.6), (s * 3.0, y1 - 0.4, 5.6)],
                     (s, 0, -0.45), reach=2.0) for s in (-1, 1) for y0, y1 in ((-6.8, -5.4), (-2.6, -1.2))]
    loft(p, STRIPE, [ring(y, z, w, h, low, n=6) for y, z, w, h, low in ((-9.8, 6.4, 1.6, 1.5, 1.5), (-7.8, 6.8, 3.0, 2.9, 2.5), (-3.6, 7.0, 3.3, 3.3, 2.6),
                                                                      (0.2, 6.6, 2.5, 2.4, 2.0), (2.4, 6.3, 1.2, 1.2, 1.2))], marks=stripes)
    cols = [TEAL, BLACK] * 3
    stations = ((2.0, 1.5), (9.0, 1.2), (11.6, 1.15), (20.0, 1.1), (22.6, 1.2), (30.5, 1.85), (34.0, 0.7))
    loft(p, lambda i, j: cols[i], [ring(y, 6.3 - 0.02 * y, w, w, n=4) for y, w in stations])
    for s in (-1, 1):
        tube(p, BLACK, [(s * 0.4, 33.6, 5.6), (s * 1.3, 36.6, 5.6)], [0.35, 0])
    loft(p, BLACK, [ring(-13.8, 6.2, 1.2, 1.0), ring(-12.2, 6.4, 2.0, 1.8), ring(-9.4, 6.5, 1.6, 1.5)])
    loft(p, TEAL, [ring(-14.2, 5.7, 0.7, 0.45), ring(-13.3, 5.6, 1.4, 0.7), ring(-12.3, 5.5, 0.9, 0.55)])
    for s in (-1, 1):
        ball(p, BLUE_EYE, (s * 2.35, -11.3, 7.7), (2.8, 3.0, 2.8), marks=[disc(BLACK, (s * 3.45, -13.4, 8.7), (s * 0.45, -0.75, 0.45), 1.0, n=6)])
        dragonfly_side(p, s)


def dragonfly_side(p, s):
    for i, y in enumerate((-8.0, -6.2, -4.4)):
        tube(p, BLACK, [(s * 1.4, y, 5.1), (s * (4.2 + i * 0.3), y - 1.8 + i * 1.2, 3.4), (s * (3.6 + i * 0.4), y - 3.2 + i * 2.4, 0.25)], [0.45, 0.3, 0.2])
    fore = ((1.4, -6.8), (12, -10.4), (25.5, -10.0), (29.0, -7.2), (24, -4.2), (9, -3.4), (1.4, -4.4))
    hind = ((1.4, -2.0), (10, -2.7), (24, -2.0), (27.0, 1.0), (22, 4.6), (8, 5.8), (1.4, 0.6))
    for role, y0, z0, pts in ((WINGF, -5.6, 10.1, fore), (WINGH, -0.9, 9.4, hind)):
        with part(p, role, s, (s * 1.5, y0, z0 - 0.3)):
            plate(p, [(s * x, y, z0 + x * 0.05) for x, y in pts], GLASS, [BLACK] * 3 + [GLASS] * 4, thick=0.3, inset=0.83)
            _, y = pts[2]
            tube(p, BLACK, [(s * 1.0, y0, z0 - 1.0), (s * 2.2, y0, z0 - 0.05)], [0.6, 0.4], n=4)


@critter(GROUP, "Housefly", "GN_Housefly_01", "fold", 7.2, 0.4)
def housefly(p):
    """Two huge red eyes, a humped grey thorax with black stripes, a plump grey abdomen and two clear wings."""
    body(p, lambda i, j: BLACK if side(8, j) == 1 and i == 1 else ASH, [(-1.7, 2.6, 0.9, 0.9), (-0.8, 2.9, 1.55, 1.5, 1.1), (0.6, 2.9, 1.6, 1.5, 1.1), (1.5, 2.6, 0.8, 0.8)])
    body(p, ASH, [(1.2, 2.4, 0.8, 0.8), (2.0, 2.4, 1.55, 1.35), (3.0, 2.3, 1.6, 1.35), (3.8, 2.2, 1.2, 1.0),
                                                    (4.6, 2.0, 0, 0)])
    body(p, ASH, [(-3.1, 2.3, 0.5, 0.5), (-2.4, 2.6, 0.9, 1.0), (-1.5, 2.7, 0.7, 0.8)], n=6)
    tube(p, BLACK, [(0, -2.9, 2.0), (0, -3.3, 1.0)], [0.3, 0.42], n=4)
    for s in (-1, 1):
        eye(p, s, (0.95, -2.5, 2.9), (0.95, 0.95, 1.2), RED, glint=0.3)
        wing(p, WING, s, (0.8, -0.3, 4.2), [(0.7, -0.6), (3.0, -0.4), (5.0, 1.4), (5.3, 2.9), (3.8, 3.1), (0.9, 0.7)],
             4.15, 0.06, rim=[BLACK] * 2 + [GLASS] * 4, thick=0.1)
    table = []
    for y0, fx, fy in ((-1.2, 2.3, -3.0), (-0.1, 3.2, 0.0), (0.9, 2.8, 3.2)):
        table.append(((0.8, y0, 2.0), (fx * 0.75, (y0 + fy) / 2, 2.1), (fx, fy, 0.2), (fx + 0.35, fy + (fy - y0) * 0.2, 0.1)))
    legs(p, table, [0.27, 0.2, 0.13, 0.09], moves=False)


@critter(GROUP, "Mosquito", "GN_Mosquito_01", "mosquito", 8.4, 0.1)
def mosquito(p):
    """All thin lines: a long needle beak, a hunched thorax, a slim striped abdomen tipped up, two narrow wings and six very long bent legs."""
    body(p, GREY, [(-1.5, 3.0, 0.4, 0.4), (-0.9, 3.4, 0.75, 0.95, 0.6), (0.1, 3.45, 0.75, 0.95, 0.6), (0.8, 3.0, 0.4, 0.4)], n=6)
    bands = [GREY, BLACK, GREY, BLACK, GREY]
    loft(p, lambda i, j: bands[i], [ring(y, z, w, w, n=5) for y, z, w in ((0.7, 2.95, 0.36), (1.5, 3.0, 0.55), (2.2, 3.1, 0.55), (2.9, 3.25, 0.48),
                                                                         (3.6, 3.45, 0.34))] + [ring(4.4, 3.75, 0, 0)])
    ball(p, BLACK, (0, -1.95, 3.0), (0.6, 0.6, 0.55))
    tube(p, BLACK, [(0, -2.4, 2.85), (0, -4.6, 1.5)], [0.14, 0.07])
    for s in (-1, 1):
        eye(p, s, (0.42, -2.05, 3.12), (0.34, 0.36, 0.38), glint=0.12)
        antenna(p, s, [(0.2, -2.4, 3.4), (0.85, -3.6, 3.9), (1.5, -4.2, 3.6)], 0.08)
        wing(p, WING, s, (0.45, -0.3, 4.12), [(0.4, -0.5), (2.4, -0.5), (4.4, 1.0), (4.8, 2.2), (3.6, 2.2), (0.5, 0.4)],
             4.12, 0.05, rim=[BLACK] * 2 + [GLASS] * 4, thick=0.08, inset=0.78)
        for i, (y0, kx, ky, fx, fy) in enumerate(((-1.0, 1.9, -2.4, 3.0, -3.8), (-0.3, 2.6, -0.2, 4.0, 0.2), (0.4, 2.3, 2.6, 3.4, 5.0))):
            hip, knee = (s * 0.4, y0, 3.05), (s * kx, ky, 3.9)
            foot = (s * fx, fy, 0.1)
            with moving(p, f"Leg_{side_tag(s)}{i}", hip):
                tube(p, BLACK, [hip, knee], [0.17, 0.13])
                with moving(p, f"Shin_{side_tag(s)}{i}", knee):
                    tube(p, BLACK, [knee, (s * (kx + fx) / 2, (ky + fy) / 2, 1.3), foot], [0.13, 0.1, 0.08])
