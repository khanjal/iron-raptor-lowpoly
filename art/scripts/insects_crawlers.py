"""The walkers and hoppers: ant, aphid, caterpillar, cockroach, cricket, grasshopper, mantis, earwig and stink bug (shapes: insect_shapes.py)."""

from contextlib import nullcontext

from insect_shapes import (BLACK, BROWN, DARK, GREEN, GREY, LEAF, LEAF_DARK, RED, RUST, TAN, V, WHITE, YELLOW, antenna, ball, body, cover,
                           critter, disc, eye, facet, glint_mark, legs, loft, moving, part, patch, ring, side, tube)

GROUP = "hoppers"
WALK = "walk"                                              # the motion insect_anim keys


@critter(GROUP, "Ant", "GN_Ant_01", WALK, 14.2, -0.59)
def ant(p):
    """Three hard beads on a thread: a big square head with pincers and elbowed feelers, a humped thorax, a pointed gaster, long stilted legs."""
    loft(p, lambda i, j: RUST if i == 1 else BLACK, [ring(2.2, 3.4, 0, 0), ring(2.9, 3.55, 1.25, 1.2), ring(3.7, 3.7, 1.95, 1.85), ring(5.4, 3.65, 2.1, 1.95),
                                                   ring(7.0, 3.3, 1.35, 1.3), ring(8.1, 3.0, 0, 0)])
    body(p, RUST, [(1.3, 3.0, 0.3, 0.3), (2.0, 3.55, 0.6, 0.85, 0.5), (2.55, 3.3, 0.4, 0.4)], n=6)
    body(p, RUST, [(-2.8, 3.3, 0.6, 0.6), (-2.0, 3.55, 1.15, 1.15), (-0.6, 3.4, 0.85, 0.85), (0.5, 3.35, 1.0, 1.1), (1.6, 3.0, 0.45, 0.45)])
    loft(p, BLACK, [ring(-6.0, 3.3, 0.9, 0.55), ring(-5.2, 3.6, 1.65, 1.2, 1.0), ring(-3.6, 3.85, 1.9, 1.45, 1.15), ring(-2.8, 3.7, 1.35, 1.1, 0.9),
                    ring(-2.4, 3.5, 0, 0)])
    for s in (-1, 1):
        eye(p, s, (1.55, -4.55, 4.2), (0.65, 0.85, 0.75), marks=[disc(GREY, (s * 1.95, -5.05, 4.5), (s, -0.6, 0.45), 0.24, n=4)])
        tube(p, RUST, [(s * 0.75, -5.7, 3.0), (s * 1.3, -7.0, 2.85), (s * 0.25, -7.65, 2.85)], [0.38, 0.28, 0], n=4)
        antenna(p, s, [(0.6, -5.2, 4.2), (2.6, -5.9, 6.2), (3.2, -8.5, 4.9)], 0.24, RUST)
    table = []
    for y0, kx, ky, fx, fy in ((-1.9, 3.6, -3.2, 4.4, -5.8), (-0.6, 3.9, -0.4, 5.3, -0.5), (0.7, 4.0, 3.2, 5.0, 6.8)):
        table.append(((0.55, y0, 2.9), (kx, ky, 4.3), ((kx + fx) / 2, (ky + fy) / 2, 1.7), (fx, fy, 0.22), (fx + 0.6, fy + (fy - y0) * 0.14, 0.17)))
    legs(p, table, [0.42, 0.4, 0.27, 0.21, 0.13], BLACK)


@critter(GROUP, "Aphid", "GN_Aphid_01", WALK, 4.7, -0.2)
def aphid(p):
    """A plump green pear, fattest at the back, two black pipes sticking up from its rear and long feelers swept back over it."""
    body(p, GREEN, [(-1.3, 1.25, 0.55, 0.5, 0.45), (-0.5, 1.4, 0.85, 0.8, 0.6), (0.5, 1.65, 1.35, 1.25, 0.95), (1.4, 1.65, 1.35, 1.2, 0.95),
                    (2.1, 1.45, 0.7, 0.65, 0.55), (2.45, 1.35, 0, 0)])
    body(p, GREEN, [(-2.1, 1.2, 0.35, 0.3), (-1.6, 1.35, 0.7, 0.6), (-1.0, 1.3, 0.55, 0.5)], n=6)
    tube(p, LEAF_DARK, [(0, -1.9, 1.0), (0, -1.5, 0.45)], [0.18, 0.1])
    for s in (-1, 1):
        eye(p, s, (0.6, -1.75, 1.45), (0.28, 0.3, 0.3), BLACK, glint=0.11)
        tube(p, BLACK, [(s * 0.65, 1.5, 2.5), (s * 1.0, 2.1, 3.35)], [0.22, 0.17], n=5)
        antenna(p, s, [(0.3, -1.95, 1.7), (1.0, -2.2, 2.9), (1.7, -0.9, 3.3), (1.9, 0.6, 2.9)], 0.09, LEAF_DARK)
    table = []
    for y0, fx, fy in ((-1.0, 1.7, -1.9), (-0.3, 2.1, -0.1), (0.5, 2.0, 1.9)):
        table.append(((0.5, y0, 1.0), (fx * 0.9, (y0 + fy) / 2, 0.9), (fx, fy, 0.1)))
    legs(p, table, [0.2, 0.14, 0.08], LEAF_DARK)


SEGMENTS = 11                   # a caterpillar: the head, three thoracic segments with true legs, eight abdominal ones with four pairs of prolegs and claspers
FOOTED = (5, 6, 7, 8, 10)       # the segments (from 0 behind the head) with prolegs


@critter(GROUP, "Caterpillar", "GN_Caterpillar_01", "caterpillar", 35.5, 3.55)
def caterpillar(p):
    """A humped row of fat green beads with a yellow spot on each side and a pale stripe along the back, a big red head with two knobbed horns."""
    for i in range(SEGMENTS):
        y = -9.0 + 2.55 * i
        with segment(p, i, y):
            caterpillar_segment(p, i, y)
    with moving(p, "Head", (0, -10.6, 2.6)):
        caterpillar_head(p)


def segment(p, i, y):
    """The first segment is the body the others move against; every other is a bone."""
    return moving(p, f"Seg{i}", (0, y, 1.6)) if i else nullcontext()


def caterpillar_segment(p, i, y):
    w = 2.0 + 0.55 * min(i, 3, SEGMENTS - i) / 1.5
    z = 3.2 + 0.3 * (i % 2)
    rings = [ring(y - 1.7, z, w * 0.62, w * 0.6, w * 0.55, n=6), ring(y, z, w, w * 1.05, w * 0.8, n=6), ring(y + 1.7, z, w * 0.62, w * 0.6, w * 0.55, n=6)]
    spots = [facet(YELLOW, rings, 0, j, 0.84, cut=0.0) for j in (0, 4)] if i % 2 else None             # the faces either side of the back
    loft(p, lambda k, j: LEAF if side(6, j) == 0 else GREEN, rings, marks=spots)
    for s in (-1, 1):
        caterpillar_foot(p, i, y, s, w)


def caterpillar_foot(p, i, y, s, w):
    if i < 3:
        tube(p, DARK, [(s * w * 0.5, y, 1.9), (s * w * 0.8, y - 0.7, 0.05)], [0.34, 0.12])
    elif i in FOOTED:
        tube(p, GREEN, [(s * w * 0.45, y, 2.0), (s * w * 0.8, y + 0.1, 0.1)], [0.85, 0.75])


def caterpillar_head(p):
    body(p, RED, [(-13.9, 3.3, 0.9, 0.9), (-13.1, 3.5, 2.2, 2.1), (-11.6, 3.6, 2.5, 2.4), (-10.3, 3.4, 1.6, 1.6)], n=6)
    for s in (-1, 1):
        eye_at, radii = (1.15, -13.3, 4.1), (0.75, 0.7, 0.85)
        ball(p, BLACK, (s * eye_at[0], eye_at[1], eye_at[2]), radii, n=6, rings=1, marks=[glint_mark(s, eye_at, radii, 0.3)])
        tube(p, DARK, [(s * 0.85, -12.3, 5.3), (s * 1.7, -13.3, 7.0), (s * 1.9, -13.5, 7.5)], [0.3, 0.45, 0])


@critter(GROUP, "Cockroach", "GN_Cockroach_01", WALK, 54.9, -10.65)
def cockroach(p):
    """A flat glossy oval: a wide shield over the head, two overlapping reddish wings, very long whip feelers and bristly splayed legs."""
    body(p, DARK, [(-8.5, 4.4, 5.0, 1.2, 1.2), (-3.0, 4.4, 8.0, 1.4, 1.8), (6.0, 4.3, 8.0, 1.3, 1.8), (14.0, 4.0, 5.0, 0.9, 1.2), (18.0, 3.9, 0, 0)])
    for s in (-1, 1):                                                  # before the shield, so their fronts tuck under it
        edge = 0.3 - 0.6 * (s > 0)                                     # the left cover lies over the right, as in life
        cover(p, RUST, s, [(-6.4, edge, 5.4), (-3.0, edge, 7.4), (6.0, edge, 8.2), (14.0, edge, 6.2), (18.0, edge, 4.0), (20.0, edge, 1.2)],
              lift=0.2 + 0.15 * (s > 0), vein=DARK, tail=0.05)
    loft(p, lambda i, j: RUST if i == 0 else DARK, [ring(-13.0, 4.8, 3.8, 0.8, 0.9), ring(-11.8, 5.0, 6.0, 1.9, 1.2), ring(-7.5, 5.4, 7.4, 2.4, 1.2),
                                                    ring(-5.4, 5.3, 6.6, 2.0, 1.2)])
    body(p, DARK, [(-15.6, 3.6, 1.2, 0.8), (-14.6, 3.9, 2.8, 1.6), (-12.6, 4.2, 2.4, 1.6)], n=6)
    for s in (-1, 1):
        eye(p, s, (2.4, -13.7, 4.4), (0.9, 1.0, 1.0), BLACK, glint=0.35)
        antenna(p, s, [(1.0, -15.0, 4.6), (6.0, -23.0, 8.0), (12.0, -27.0, 7.0), (17.0, -24.0, 4.0)], 0.3, DARK)
        tube(p, DARK, [(s * 2.8, 14.8, 3.8), (s * 6.4, 19.2, 3.2)], [0.65, 0])         # two short cerci at the sides of its rounded end
    table = []
    for y0, kx, ky, fx, fy in ((-7.5, 10.0, -10.0, 11.5, -16.0), (-2.5, 13.0, -0.5, 16.0, 3.5), (2.5, 11.5, 9.5, 14.0, 21.0)):
        table.append(((3.5, y0, 3.4), (kx, ky, 5.2), ((kx + fx) / 2, (ky + fy) / 2, 1.9), (fx, fy, 0.4), (fx + 0.8, fy + (fy - y0) * 0.16, 0.3)))
    legs(p, table, [1.0, 0.85, 0.55, 0.4, 0.2], DARK)


@critter(GROUP, "Cricket", "GN_Cricket_01", "hop", 38.1, -7.04)
def cricket(p):
    """A big round glossy head, a black collar, flat brown wing covers, two spiked tail feelers and folded jumping legs."""
    body(p, DARK, [(-3.0, 6.4, 3.8, 3.0, 3.0), (3.0, 6.2, 3.9, 2.8, 3.0), (8.0, 5.8, 3.2, 2.3, 2.5), (11.5, 5.4, 1.8, 1.4, 1.5), (13.0, 5.3, 0, 0)])
    for s in (-1, 1):                                                  # before the collar; a cricket's right cover lies over its left
        nudge = -0.1 if s < 0 else 0.0                              # no two end faces in one plane
        cover(p, BROWN, s, [(-2.8 + nudge, -0.08, 3.4), (3.0, -0.08, 4.6), (8.0, -0.08, 3.7), (12.0 + nudge, -0.08, 0.8)], lift=0.2 + 0.2 * (s < 0))
    body(p, BLACK, [(-7.6, 7.4, 3.8, 3.2, 2.8), (-5.2, 7.7, 4.5, 3.8, 3.0), (-2.4, 7.4, 4.2, 3.3, 3.0)], n=8)
    loft(p, DARK, [ring(-13.4, 6.4, 2.2, 2.4, 2.8), ring(-12.0, 7.4, 3.9, 3.8, 3.6), ring(-9.0, 8.0, 4.1, 4.0, 3.6), ring(-6.8, 7.6, 3.0, 2.8, 2.6)])
    for s in (-1, 1):
        eye(p, s, (3.1, -11.6, 9.2), (1.3, 1.7, 1.9), BLACK, glint=0.6)
        antenna(p, s, [(1.2, -13.0, 10.0), (4.0, -18.0, 16.0), (9.0, -16.0, 18.0), (13.0, -10.0, 16.5)], 0.28)
        tube(p, BROWN, [(s * 1.4, 11.0, 5.6), (s * 3.6, 18.0, 6.4)], [0.55, 0])
        for y0, kx, ky, fx, fy in ((-6.5, 6.5, -8.5, 7.5, -12.0), (-3.0, 7.5, -2.0, 9.0, -2.5)):
            tube(p, [DARK, BROWN, BROWN], [(s * 2.4, y0, 4.6), (s * kx, ky, 5.0), (s * fx, fy, 0.5), (s * (fx + 0.5), fy - 1.8, 0.35)],
                 [1.0, 0.8, 0.5, 0.35], n=4)
        hind_leg(p, s, V((s * 3.6, 0.5, 5.6)), V((s * 7.4, 8.0, 13.0)), V((s * 7.8, 13.0, 1.2)), (DARK, BROWN, DARK), 0.8)


def hind_leg(p, s, hip, knee, ankle, colours, size):
    """A jumping leg: a fat drumstick up to a high knee, a thin shin back down, a foot flat on the ground."""
    thigh, shin, tip = colours
    d = knee - hip
    with part(p, "Hind", s, hip):
        tube(p, [thigh, thigh, thigh, tip], [hip, hip + d * 0.22, hip + d * 0.5, hip + d * 0.82, knee + d * 0.04], [r * size for r in (0.9, 2.5, 2.0, 0.9, 0.8)], n=5)
        tube(p, shin, [knee, ankle], [0.75 * size, 0.6 * size], n=4)
        tube(p, shin, [ankle, ankle + V((s * 0.6, 4.2, 0.45 - ankle.z))], [0.6 * size, 0.35 * size], n=4)


@critter(GROUP, "Grasshopper", "GN_Grasshopper_01", "hop", 52.1, -4.07)
def grasshopper(p):
    """A blunt upright face, a saddle-shaped collar, long folded wing blades and enormous Z-folded hind legs whose knees stand above its back."""
    loft(p, lambda i, j: LEAF_DARK if i % 2 else LEAF, [ring(y, z, w, up, low, n=6) for y, z, w, up, low in (
        (-2.0, 7.6, 3.4, 3.0, 3.2), (3.0, 7.4, 3.5, 2.8, 3.1), (7.0, 7.1, 3.2, 2.5, 2.8), (11.0, 6.8, 2.6, 2.1, 2.3), (15.0, 6.6, 1.7, 1.5, 1.5))]
         + [ring(19.0, 6.6, 0, 0)])
    for s in (-1, 1):                                                  # before the saddle, so their fronts tuck under it
        nudge = -0.1 if s > 0 else 0.0                              # no two end faces in one plane
        cover(p, LEAF, s, [(-0.8 + nudge, -0.08, 1.8), (6.0, -0.08, 3.1), (17.0, -0.08, 2.6), (25.5 + nudge, -0.08, 0.6)],
              lift=0.25 + 0.2 * (s > 0), vein=BROWN, tail=0.08)
    loft(p, lambda i, j: LEAF_DARK if side(8, j) == 0 else LEAF, [ring(-10.5, 8.4, 3.4, 3.5, 2.8), ring(-7.5, 8.8, 3.6, 3.8, 3.2), ring(-2.0, 9.0, 4.3, 3.9, 3.6),
                                                             ring(0.4, 8.8, 4.0, 3.5, 3.0)])
    loft(p, LEAF, [ring(-16.0, 6.0, 1.5, 1.6, 1.8), ring(-15.0, 7.0, 2.8, 3.2, 3.2), ring(-13.0, 8.2, 3.3, 3.7, 3.4), ring(-9.8, 8.4, 3.0, 3.0, 3.0)])
    loft(p, BROWN, [ring(-16.5, 3.9, 0.6, 0.5), ring(-15.4, 3.9, 1.7, 0.95), ring(-13.6, 4.6, 1.2, 0.8)])
    for s in (-1, 1):
        eye(p, s, (2.8, -13.2, 10.2), (1.55, 2.1, 2.35), BROWN, marks=[disc(BLACK, (s * 4.15, -13.9, 10.6), (s, -0.45, 0.2), 0.95, n=4)])
        antenna(p, s, [(1.0, -14.0, 11.2), (3.2, -18.5, 15.5), (6.6, -20.5, 16.8), (9.6, -20.0, 16.0)], 0.45)
        for y0, kx, ky, fx, fy in ((-9.0, 6.0, -11.5, 6.6, -15.0), (-4.5, 6.8, -4.0, 7.8, -5.5)):
            tube(p, [LEAF, LEAF_DARK, LEAF_DARK], [(s * 2.2, y0, 6.2), (s * kx, ky, 6.3), (s * fx, fy, 0.5), (s * (fx + 0.5), fy - 2.2, 0.35)],
                 [0.85, 0.65, 0.42, 0.3], n=4)
        hind_leg(p, s, V((s * 3.7, -0.5, 7.0)), V((s * 6.8, 10.5, 17.0)), V((s * 7.2, 17.0, 1.2)), (LEAF, BROWN, BLACK), 0.9)


@critter(GROUP, "Mantis", "GN_Mantis_01", WALK, 62.1, -1.06)
def mantis(p):
    """A small triangle head with huge eyes high on a long raised neck, two saw-toothed arms folded before its face, a leaf-like body behind."""
    body(p, GREEN, [(1.0, 9.4, 1.8, 1.8), (7.0, 9.8, 3.6, 2.2, 2.6), (16.0, 9.6, 4.4, 2.2, 3.0), (24.0, 9.0, 3.2, 1.6, 2.2), (30.0, 8.6, 0, 0)])
    loft(p, LEAF, [ring(y, z, w, h, n=6) for y, z, w, h in ((-13.0, 20.6, 1.3, 1.3), (-10.5, 18.6, 2.3, 1.5), (-5.0, 14.6, 1.5, 1.4), (2.0, 9.8, 2.1, 1.9))])
    loft(p, GREEN, [ring(-18.2, 19.0, 0.8, 0.8, n=6), ring(-16.4, 21.6, 4.6, 2.2, 1.8, n=6), ring(-13.8, 22.4, 4.8, 2.2, 1.7, n=6),
                    ring(-12.4, 21.6, 1.6, 1.4, n=6)])
    for s in (-1, 1):
        nudge = -0.1 if s > 0 else 0.0                              # no two end faces in one plane
        cover(p, LEAF_DARK, s, [(2.0 + nudge, -0.08, 1.4), (7.0, -0.08, 4.0), (16.0, -0.08, 4.9), (24.0, -0.08, 3.3), (31.5 + nudge, -0.08, 0.8)], lift=0.2 + 0.2 * (s > 0), tail=0.03)
    for s in (-1, 1):
        eye(p, s, (4.4, -15.6, 22.8), (1.9, 2.0, 2.3), LEAF, marks=[disc(BLACK, (s * 5.25, -17.2, 23.0), (s * 0.45, -0.85, 0.2), 0.75, n=6)])
        antenna(p, s, [(1.4, -16.6, 23.6), (4.0, -21.0, 29.0), (7.0, -19.0, 31.0)], 0.25, LEAF_DARK)
        arm = [(s * 1.6, -8.0, 16.0), (s * 4.8, -16.0, 8.6), (s * 4.0, -22.0, 17.0), (s * 2.6, -20.5, 13.0)]
        tube(p, LEAF, arm[:2], [1.0, 1.1], n=4)
        tube(p, GREEN, [arm[1], (s * 4.7, -18.0, 11.2), arm[2]], [1.3, 2.0, 0.9], n=4)
        tube(p, LEAF_DARK, arm[2:], [0.8, 0], n=4)
        for t in (0.3, 0.55, 0.8):
            a, b = V(arm[1]), V(arm[2])
            q = a.lerp(b, t)
            tube(p, LEAF_DARK, [q, q + V((0, 2.6, 0.8))], [0.55, 0])
    table = []
    for y0, kx, ky, fx, fy in ((2.0, 11.0, -1.5, 13.0, -9.0), (6.0, 11.0, 14.0, 13.5, 24.0)):
        table.append(((1.7, y0, 8.5), (kx, ky, 13.0), (fx, fy, 0.5), (fx + 1.2, fy + (fy - y0) * 0.12, 0.35)))
    legs(p, table, [1.0, 0.75, 0.45, 0.25], GREEN)


@critter(GROUP, "Earwig", "GN_Earwig_01", WALK, 22.1, 1.0)
def earwig(p):
    """A flat narrow body in rings ending in two big curved black pincers, short square wing covers, long beaded feelers."""
    cols = [DARK, DARK, RUST, DARK, DARK, DARK]
    stations = [(-0.5, 2.6, 1.9, 1.0), (1.8, 2.6, 2.2, 1.2), (3.2, 2.6, 2.3, 1.2), (4.8, 2.6, 2.3, 1.2), (6.0, 2.5, 2.1, 1.1), (7.6, 2.4, 1.5, 0.9)]
    loft(p, lambda i, j: cols[i], [ring(*s) for s in stations])
    body(p, DARK, [(-5.8, 2.6, 1.2, 0.7), (-4.2, 2.8, 2.1, 1.0), (-2.4, 2.8, 2.0, 1.0), (0.3, 2.6, 1.6, 0.9)])
    body(p, RUST, [(-7.8, 2.5, 0.7, 0.6), (-6.9, 2.8, 1.6, 1.1), (-5.2, 2.7, 1.2, 0.9)], n=6)
    for s in (-1, 1):
        cover(p, DARK, s, [(-2.2, 0.1, 2.0), (0.3, 0.1, 2.3), (2.5, 0.1, 1.9)], lift=0.18)
    for s in (-1, 1):
        eye(p, s, (1.35, -6.9, 3.2), (0.55, 0.65, 0.6), BLACK, glint=0.22)
        antenna(p, s, [(0.5, -7.6, 3.2), (2.6, -9.6, 4.6), (4.8, -9.2, 4.2), (6.2, -7.8, 3.4)], 0.24, RUST)
        tube(p, BLACK, [(s * 0.9, 6.8, 2.4), (s * 2.9, 9.6, 2.5), (s * 2.7, 12.6, 2.5), (s * 0.4, 14.2, 2.5)], [0.75, 0.65, 0.45, 0], n=4)
    table = []
    for y0, fx, fy in ((-3.4, 4.0, -6.2), (-1.2, 4.8, -0.8), (0.6, 4.4, 4.0)):
        table.append(((1.2, y0, 2.2), (fx * 0.7, (y0 + fy) / 2, 3.0), (fx, fy, 0.25), (fx + 0.5, fy + (fy - y0) * 0.18, 0.18)))
    legs(p, table, [0.55, 0.45, 0.28, 0.15], RUST)


@critter(GROUP, "StinkBug", "GN_StinkBug_01", WALK, 20.1, -2.07)
def stink_bug(p):
    """A flat heraldic shield: pointed shoulders, a big triangle in the middle of its back, a chequered rim and a little pointed head."""
    corners = [V((-3.2, -1.2, 5.3)), V((3.2, -1.2, 5.3)), V((0.0, 5.8, 5.0))]
    middle = sum(corners, V()) / 3
    scutellum = [patch(TAN, corners), patch(DARK, [middle + (q - middle) * 0.62 for q in corners])]          # colour in its back, flush with it
    body(p, lambda i, j: TAN if i % 2 and side(8, j) == 2 else BROWN,
         [(-1.6, 3.2, 5.8, 1.6, 1.4), (0.6, 3.2, 6.2, 1.8, 1.5), (2.6, 3.2, 5.9, 1.8, 1.5), (4.6, 3.1, 4.8, 1.6, 1.3), (6.6, 3.0, 3.2, 1.2, 1.0),
          (8.6, 2.9, 0, 0)], marks=scutellum)
    loft(p, TAN, [ring(-5.2, 3.6, 2.8, 1.2, 1.2, n=6), ring(-3.6, 3.9, 5.0, 1.8, 1.4, n=6), ring(-2.2, 3.9, 8.0, 1.6, 1.0, n=6),
                  ring(-0.8, 3.9, 5.2, 1.6, 1.4, n=6)], marks=scutellum)
    body(p, DARK, [(-8.4, 3.2, 0.6, 0.5), (-7.2, 3.5, 1.7, 1.0), (-4.8, 3.5, 1.9, 1.2)], n=6)
    for s in (-1, 1):
        eye(p, s, (1.8, -6.6, 3.9), (0.75, 0.8, 0.75), BLACK, glint=0.3)
        antenna(p, s, [(0.8, -7.8, 3.8), (3.4, -10.4, 5.6), (6.4, -10.0, 4.6)], 0.28, DARK)
    table = []
    for y0, fx, fy in ((-3.6, 6.4, -7.4), (-0.6, 8.2, -0.4), (2.0, 7.2, 6.4)):
        table.append(((2.4, y0, 2.4), (fx * 0.82, (y0 + fy) / 2, 1.9), (fx, fy, 0.35), (fx + 0.7, fy + (fy - y0) * 0.16, 0.25)))
    legs(p, table, [0.62, 0.5, 0.32, 0.2], DARK)
