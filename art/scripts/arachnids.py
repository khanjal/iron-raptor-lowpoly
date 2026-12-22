"""The arachnids: house spider, wolf spider, orb-weaver, jumping spider and scorpion (shapes: insect_shapes.py; the brief: docs/assets/briefs/insects.md)."""

from insect_shapes import (BLACK, BROWN, DARK, RUST, TAN, V, WHITE, ball, body, critter, disc, eye, glint_mark, legs, loft, moving, ring, side,
                           side_tag, tube)

GROUP = "arachnids"
SPIDER = "spider"                                              # the motion insect_anim keys
PALE = "skin"                                                  # the pale orange of an orb-weaver's cross


@critter(GROUP, "Spider", "GN_Spider_01", SPIDER, 26.7, -0.9, span=True)
def house_spider(p):
    """The cellar spider: a small pale-marked body slung low between eight needle legs whose knees stand far above it."""
    body(p, lambda i, j: TAN if side(8, j) == 0 and i == 1 else DARK,
         [(0.5, 5.8, 0.7, 0.7), (2.0, 6.3, 2.4, 2.4, 2.1), (4.4, 6.8, 3.2, 3.2, 2.7), (7.0, 6.8, 2.7, 2.7, 2.3), (8.8, 6.5, 0, 0)])
    body(p, DARK, [(-3.9, 5.4, 0.9, 0.9), (-2.7, 5.9, 2.4, 1.9, 1.5), (-0.3, 5.8, 2.3, 1.7, 1.4), (1.1, 5.7, 0.7, 0.7)],
         marks=[disc(TAN, (0, -1.5, 7.65), (0, 0, 1), 0.65, n=6, long=1.3)])
    for s in (-1, 1):
        at, radii = (1.0, -3.4, 6.7), (0.85, 0.85, 0.85)
        ball(p, BLACK, (s * at[0], at[1], at[2]), radii, rings=1, marks=[glint_mark(s, at, radii, 0.3)])
        tube(p, BLACK, [(s * 0.55, -3.2, 5.0), (s * 0.7, -4.2, 3.6), (s * 0.2, -4.3, 2.6)], [0.45, 0.35, 0])
        tube(p, DARK, [(s * 1.2, -2.8, 5.0), (s * 2.6, -5.4, 5.8), (s * 2.4, -6.6, 3.4)], [0.3, 0.27, 0.22])
    table = []
    for y0, kx, ky, fx, fy in ((-2.0, 6.6, -5.6, 10.6, -8.4), (-1.2, 9.0, -2.8, 14.0, -3.4), (-0.4, 8.8, 2.0, 13.6, 3.0), (0.3, 6.6, 5.0, 10.4, 8.6)):
        table.append(((1.1, y0, 5.2), (kx, ky, 11.4), (kx + (fx - kx) * 0.55, ky + (fy - ky) * 0.55, 5.2), (fx, fy, 0.3)))
    legs(p, table, [0.66, 0.54, 0.34, 0.22], [DARK, BLACK, BLACK])


def banded_legs(p, table, hip_x, hip_z, knee_z, radii, colours):
    """Eight thick legs from rows (hip y, knee x, knee y, foot x, foot y): hip, knee, a raised shin, ankle, foot, banded in two colours."""
    pale, dark = colours
    for s in (-1, 1):
        for i, (y0, kx, ky, fx, fy) in enumerate(table):
            hip = V((s * hip_x, y0, hip_z))
            knee = V((s * kx, ky, knee_z))
            foot = V((s * fx, fy, 0.45))
            shin = knee.lerp(foot, 0.55) + V((0, 0, 1.3))
            with moving(p, f"Leg_{side_tag(s)}{i}", hip):
                tube(p, [pale, dark, pale, dark], [hip, knee, shin, foot.lerp(shin, 0.18), foot], radii, n=4)


@critter(GROUP, "WolfSpider", "GN_WolfSpider_01", SPIDER, 44.3, -0.84, span=True)
def wolf_spider(p):
    """Low, heavy and hairy: a pale stripe down the head and a pale pattern down a fat abdomen, two big forward eyes over a row of small ones, dark fangs."""
    loft(p, lambda i, j: TAN if side(8, j) == 0 else DARK,
         [ring(-7.8, 6.2, 2.3, 2.4, 1.8), ring(-6.0, 6.4, 3.7, 3.2, 2.2), ring(-2.0, 6.3, 4.6, 3.0, 2.3), ring(2.0, 5.9, 3.9, 2.3, 2.0), ring(4.0, 5.6, 1.5, 1.2)])
    def pattern(i, j):                                                                  # a pale line down the middle, dark flanks beside it
        if side(8, j) == 0 and i != 2:
            return TAN
        return DARK if side(8, j) == 1 and i in (1, 2, 3) else BROWN

    stations = [(3.4, 6.0, 1.4, 1.4), (5.4, 6.9, 5.0, 3.8), (9.0, 7.6, 6.7, 4.9), (12.8, 7.4, 6.2, 4.5), (15.9, 6.5, 3.9, 3.0)]
    loft(p, pattern, [ring(*s) for s in stations] + [ring(18.0, 5.8, 0, 0)])
    for s in (-1, 1):
        tube(p, DARK, [(s * 0.9, 16.8, 5.6), (s * 1.3, 19.0, 4.9)], [0.5, 0])
        eye(p, s, (1.45, -7.6, 7.8), (1.45, 1.2, 1.45), BLACK, glint=0.45)
        for x, y, z in ((0.7, -8.0, 5.9), (2.2, -7.6, 6.0)):
            ball(p, BLACK, (s * x, y, z), (0.45, 0.45, 0.45), n=5, rings=1)
        tube(p, [TAN, BLACK], [(s * 1.1, -7.2, 5.4), (s * 1.25, -9.0, 3.8), (s * 0.45, -9.4, 2.2)], [1.15, 0.85, 0], n=5)
        tube(p, [BROWN, DARK], [(s * 2.7, -6.6, 5.0), (s * 4.3, -10.0, 5.6), (s * 4.0, -12.2, 2.6)], [0.75, 0.65, 0.5], n=4)
    table = ((-4.8, 7.4, -8.6, 13.5, -13.6), (-2.4, 9.4, -4.2, 19.0, -5.6), (0.0, 10.2, 2.4, 19.5, 5.4), (2.2, 10.0, 8.0, 17.0, 16.4))
    banded_legs(p, table, 3.2, 5.2, 10.2, [1.45, 1.35, 1.0, 0.72, 0.42], (DARK, DARK))


@critter(GROUP, "OrbWeaver", "GN_OrbWeaver_01", SPIDER, 39.7, -3.04, span=True)
def orb_weaver(p):
    """A great round abdomen carried high with a pale cross on it, a small head, thin legs banded brown and held in pairs fore and aft."""
    spots = [(0.0, 2.3, 0.7), (0.0, 3.95, 0.7), (0.0, 6.15, 1.1), (0.0, 7.9, 0.4), (0.0, 9.5, 0.65)]           # the cross: down the middle
    spots += [(s * x, 6.15, r) for s in (-1, 1) for x, r in ((1.95, 0.65), (4.3, 0.95))]                         # and across the widest part
    cross = [disc(PALE, (x, y, 14.0), (0, 0, 1), r, n=6, long=1.15, reach=4.0) for x, y, r in spots]
    body(p, lambda i, j: RUST if side(8, j) >= 3 or i == 3 else BROWN,
         [(-0.6, 7.6, 1.6, 1.8), (1.4, 8.8, 5.6, 4.8, 3.6), (4.8, 9.6, 7.4, 6.4, 4.8), (8.4, 9.4, 6.6, 5.6, 4.4), (11.0, 8.4, 3.8, 3.4, 3.0),
          (12.6, 7.8, 0, 0)], marks=cross)
    body(p, RUST, [(-7.4, 6.6, 1.3, 1.3), (-5.8, 6.9, 2.8, 2.2, 1.8), (-2.6, 6.9, 3.1, 2.2, 1.9), (-0.2, 7.0, 1.4, 1.4)])
    for s in (-1, 1):
        eye(p, s, (1.0, -7.2, 7.8), (0.85, 0.8, 0.85), BLACK, glint=0.3)
        tube(p, [BROWN, BLACK], [(s * 0.9, -7.0, 5.8), (s * 1.0, -8.3, 4.4), (s * 0.3, -8.4, 3.2)], [0.8, 0.6, 0], n=4)
        tube(p, BROWN, [(s * 2.0, -6.4, 5.8), (s * 3.6, -9.4, 6.6), (s * 3.2, -10.8, 3.8)], [0.5, 0.42, 0.35])
    table = ((-5.0, 8.6, -8.4, 14.4, -12.6), (-3.8, 10.2, -5.6, 17.2, -8.4), (-2.6, 9.0, 0.6, 15.4, 1.6), (-1.4, 9.8, 4.0, 15.6, 8.2))
    banded_legs(p, table, 2.4, 6.0, 11.6, [0.95, 0.85, 0.7, 0.5, 0.3], (RUST, RUST))


@critter(GROUP, "JumpingSpider", "GN_JumpingSpider_01", SPIDER, 11.4, -0.23, span=True)
def jumping_spider(p):
    """A square furry head that is nearly all face: two enormous eyes, two small ones beside them, white moustache palps and short stout legs."""
    loft(p, BLACK, [ring(-2.9, 3.0, 1.9, 1.5, 1.2), ring(-2.2, 3.2, 2.35, 2.0, 1.3), ring(-0.4, 3.1, 2.2, 1.8, 1.3), ring(0.8, 2.8, 1.2, 1.0)])
    stations = [(0.6, 2.6, 0.7, 0.7), (1.4, 2.9, 1.7, 1.5, 1.2), (2.9, 3.0, 2.0, 1.75, 1.35), (4.3, 2.7, 1.3, 1.2, 0.9), (5.0, 2.5, 0, 0)]
    loft(p, lambda i, j: WHITE if side(8, j) == 0 and i == 1 else BROWN, [ring(*s) for s in stations])
    for s in (-1, 1):
        eye(p, s, (0.85, -2.85, 3.55), (0.9, 0.65, 0.9), BLACK, glint=0.5)
        eye(p, s, (1.95, -2.35, 4.15), (0.45, 0.42, 0.45), BLACK, glint=0.2)
        tube(p, WHITE, [(s * 1.1, -2.7, 2.3), (s * 1.45, -3.9, 2.0), (s * 1.1, -4.0, 0.9)], [0.3, 0.34, 0.2], n=4)
        tube(p, BLACK, [(s * 0.5, -2.8, 2.0), (s * 0.55, -3.3, 1.1), (s * 0.2, -3.35, 0.6)], [0.4, 0.3, 0])
    table = []
    for y0, kx, ky, fx, fy in ((-1.9, 3.3, -3.3, 4.2, -4.9), (-0.9, 4.2, -1.2, 5.6, -1.7), (0.1, 4.4, 1.3, 5.6, 2.0), (0.9, 3.4, 2.9, 4.4, 4.6)):
        table.append(((1.4, y0, 2.3), (kx, ky, 3.6), (fx, fy, 0.25)))
    legs(p, table, [0.7, 0.55, 0.28], DARK)


@critter(GROUP, "Scorpion", "GN_Scorpion_01", SPIDER, 54.6, -1.94)
def scorpion(p):
    """Two big open lobster claws held forward, a flat plated back, eight angled legs and a knuckled tail hooped high over it, ending in a black needle."""
    plates = [(-9.0, 3.6, 1.1), (-7.0, 5.6, 2.1), (-2.0, 5.6, 2.3), (1.5, 6.6, 2.6), (6.0, 6.4, 2.5), (10.0, 3.8, 1.8), (12.0, 1.7, 1.3)]
    loft(p, TAN, [ring(y, 6.2, w, h, h * 0.7, n=6) for y, w, h in plates])
    for s in (-1, 1):
        ball(p, BLACK, (s * 1.2, -6.4, 8.1), (0.75, 0.75, 0.55), n=5, rings=1)
        tube(p, DARK, [(s * 1.3, -8.4, 5.8), (s * 1.1, -10.8, 5.0), (s * 0.3, -11.6, 4.6)], [0.95, 0.7, 0], n=4)
        claw(p, s)
    table = []
    for y0, fx, fy in ((-5.0, 13.0, -10.5), (-1.5, 15.5, -3.5), (2.0, 16.0, 5.0), (5.5, 14.5, 13.0)):
        knee = (4.2 + (fx - 4.2) * 0.55, y0 + (fy - y0) * 0.45, 9.0)
        table.append(((4.2, y0, 5.2), knee, (fx - 1.4, y0 + (fy - y0) * 0.86, 2.8), (fx, fy, 0.35)))
    legs(p, table, [1.15, 1.0, 0.65, 0.25], [TAN, TAN, DARK])
    scorpion_tail(p)


def claw(p, s):
    tube(p, TAN, [(s * 3.4, -7.2, 5.6), (s * 9.0, -10.0, 6.6), (s * 9.6, -15.5, 6.0)], [1.2, 1.25, 1.1], n=4)
    tube(p, DARK, [(s * 9.5, -14.4, 6.0), (s * 11.0, -18.5, 6.0), (s * 11.0, -22.5, 6.0), (s * 9.8, -24.6, 6.0)], [1.3, 4.3, 3.7, 1.3], n=6)
    tube(p, DARK, [(s * 12.2, -23.0, 6.0), (s * 13.4, -27.6, 6.0), (s * 11.0, -31.0, 6.0)], [2.0, 1.4, 0], n=4)
    tube(p, DARK, [(s * 8.4, -23.0, 6.0), (s * 6.8, -27.2, 6.0), (s * 9.0, -30.4, 6.0)], [1.6, 1.1, 0], n=4)


def scorpion_tail(p):
    """Five fat knuckles with narrow joints, up and over, then the bulb and its black needle."""
    path = [(11.2, 6.2), (16.5, 7.4), (19.8, 11.8), (19.0, 17.4), (14.4, 20.8), (8.6, 20.6)]
    for i, r in enumerate((1.9, 1.8, 1.7, 1.6, 1.55)):
        a, b = V((0, *path[i])), V((0, *path[i + 1]))
        d = b - a
        tube(p, TAN, [a - d * 0.04, a + d * 0.3, a + d * 0.68, b + d * 0.04], [r * 0.6, r * 1.15, r, r * 0.6], n=5)
    tube(p, DARK, [(0, 9.3, 20.7), (0, 6.4, 20.0), (0, 3.6, 18.2), (0, 2.8, 15.6), (0, 3.2, 13.4)], [0.9, 2.0, 1.25, 0.6, 0], n=6)
