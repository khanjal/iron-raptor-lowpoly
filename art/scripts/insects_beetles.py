"""The beetles: ladybug, green beetle, firefly, scarab, stag beetle and weevil (shapes: insect_shapes.py; the brief: docs/assets/briefs/insects.md)."""

from insect_shapes import (BLACK, DARK, GLASS, LEAF_DARK, RED, RUST, V, WHITE, antenna, ball, body, critter, dome, dot, eye, legs, part,
                           plate, tube)

GROUP = "beetles"
WALK = "walk"                                              # the motion insect_anim keys
NAVY, SHELL, GLOW = "navy", "beetle_green", "glow_amber"


def facet_spot(p, rings, i, j, inner, r):
    """A spot in the middle of a dome's facet (between stations i, i+1 and angles j, j+1)."""
    q = [rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]]
    c = sum(q, V()) / 4
    nv = (q[2] - q[0]).cross(q[3] - q[1])
    if nv.dot(c - V(inner)) < 0:
        nv = -nv
    dot(p, BLACK, c, nv, r, n=6, rise=0.16)


def walker_legs(p, hips, feet, radii, colour=BLACK, knee_z=1.0):
    """Three legs a side: hips and feet as (x, y, z) and (x, y); each knee is out beyond its hip and above it, the tip a toe further out."""
    table = []
    for (hx, hy, hz), (fx, fy) in zip(hips, feet):
        hind = len(table) == 2
        knee = (hx + (fx - hx) * (0.75 if hind else 0.6), (hy + fy) / 2, hz + knee_z * (0.5 if hind else 1.0))
        toe = (fx * 1.1, fy + (fy - hy) * 0.18, radii[3])
        table.append(((hx, hy, hz), knee, (fx, fy, radii[2]), toe))
    legs(p, table, list(radii), colour)


@critter(GROUP, "Ladybug", "GN_Ladybug_01", "ladybug", 12.2, -1.11)
def ladybug(p):
    """A glossy high dome with fat round spots, a black front with two big white cheeks, six little splayed feet."""
    stations = [(-2.5, 2.7, 2.3), (-1.2, 3.8, 3.3), (0.7, 4.15, 3.7), (2.6, 3.5, 3.1), (3.9, 2.2, 1.9), (4.75, 0, 0)]
    for s in (-1, 1):
        with part(p, "Elytron", s, (s * 0.3, -2.4, 4.0)):
            rings = dome(p, RED, s, stations, 1.4)
            for i, j, r in ((1, 1, 1.25), (3, 0, 0.95), (3, 1, 0.9)):
                facet_spot(p, rings, i, j, (0, 0.7, 1.4), r)
    body(p, BLACK, [(-2.7, 1.45, 2.0, 1.0, 0.85), (-0.5, 1.45, 2.8, 0.95, 0.95), (2.2, 1.45, 2.4, 0.85, 0.85), (4.1, 1.45, 0, 0)])
    ball(p, BLACK, (0, -2.0, 3.75), (1.0, 1.05, 0.7), rings=1)                                  # the seventh spot, on the suture
    body(p, BLACK, [(-4.3, 2.0, 1.6, 1.3, 0.7), (-3.3, 2.2, 2.7, 2.1, 0.85), (-2.1, 2.15, 2.7, 2.0, 0.8)], n=6)
    body(p, BLACK, [(-5.9, 1.95, 0.9, 0.6), (-5.0, 2.15, 1.7, 1.15), (-4.0, 1.95, 1.4, 0.9)], n=6)
    for s in (-1, 1):
        dot(p, WHITE, (s * 1.75, -3.8, 3.3), (s * 0.55, -0.55, 0.62), 0.9, rise=0.1)
        eye(p, s, (1.3, -5.3, 2.6), (0.6, 0.65, 0.65))
        dot(p, WHITE, (s * 1.5, -5.85, 2.85), (s * 0.3, -1, 0.3), 0.2, n=4, rise=0.06)
        with part(p, "WingH", s, (s * 0.7, -1.4, 2.5)):
            plate(p, [(s * x, y, 2.45) for x, y in ((0.4, -1.0), (2.0, -0.5), (2.5, 1.6), (1.4, 3.3), (0.4, 3.1))], GLASS, thick=0.1)
        antenna(p, s, [(0.6, -5.0, 2.4), (1.25, -5.9, 2.85), (1.65, -6.35, 2.9)], 0.15, club=0.36)
    walker_legs(p, ((1.8, -2.5, 1.0), (1.9, -0.6, 1.0), (1.8, 1.5, 1.0)), ((4.4, -4.4), (5.2, -0.5), (4.6, 3.6)), (0.42, 0.32, 0.22, 0.14), knee_z=0.45)


@critter(GROUP, "Beetle", "GN_Beetle_01", WALK, 30.2, -2.09)
def green_beetle(p):
    """A metallic green chafer: a big domed back split by a black seam, a wide collar, a small black head with fanned clubs on its feelers."""
    stations = [(-2.4, 6.4, 5.0), (0.5, 8.6, 7.0), (5.0, 9.0, 7.6), (9.5, 7.4, 6.2), (13.0, 4.6, 3.2), (15.0, 0, 0)]
    for s in (-1, 1):
        rings = dome(p, lambda i, j, side=s: LEAF_DARK if j == 0 else SHELL, s, stations, 4.6, suture=0.25)
    tube(p, BLACK, [(0, q[3].y, q[3].z + 0.05) for q in rings[:-1]], [0.5] * (len(rings) - 1))                 # the seam
    body(p, BLACK, [(-6.0, 4.8, 4.0, 1.6, 2.0), (0.0, 4.8, 6.0, 1.0, 2.4), (8.0, 4.8, 5.0, 1.0, 2.0), (13.5, 4.8, 0, 0)])
    body(p, lambda i, j: LEAF_DARK if j in (2, 5) else SHELL,
         [(-8.6, 6.4, 3.4, 2.6, 2.0), (-6.0, 7.0, 6.0, 3.9, 2.6), (-3.0, 7.0, 6.6, 3.8, 2.6), (-2.2, 6.8, 5.6, 3.0, 2.4)], n=8)
    dot(p, LEAF_DARK, (0, -0.5, 10.0), (0, -0.4, 1), 2.0, n=3, rise=0.25)                      # the scutellum
    body(p, BLACK, [(-13.0, 5.4, 1.8, 1.0), (-11.4, 6.0, 3.0, 2.2), (-8.4, 6.2, 3.0, 2.2), (-7.6, 6.2, 2.0, 1.6)], n=6)
    for s in (-1, 1):
        eye(p, s, (2.9, -11.0, 6.8), (1.2, 1.3, 1.2), glint=0.4)
        antenna(p, s, [(1.4, -12.6, 6.6), (3.6, -15.0, 8.4), (5.2, -15.8, 8.0)], 0.35, club=0.95)
    walker_legs(p, ((3.6, -6.0, 4.0), (4.6, -1.5, 3.6), (4.4, 4.0, 3.6)), ((11.0, -11.0), (13.0, 0.0), (11.5, 12.0)), (1.25, 0.95, 0.55, 0.3), knee_z=2.6)


@critter(GROUP, "Firefly", "GN_Firefly_01", WALK, 13.4, -0.89)
def firefly(p):
    """A long soft brown back edged in black, a red hood with a black spot, big eyes, long feelers and a fat glowing tail."""
    stations = [(-1.9, 1.7, 1.2), (0.2, 2.2, 1.6), (2.6, 2.0, 1.4), (4.2, 1.1, 0.8), (4.8, 0, 0)]
    for s in (-1, 1):
        dome(p, lambda i, j: BLACK if j == 0 else DARK, s, stations, 2.3)
    body(p, lambda i, j: GLOW if i >= 2 else BLACK,
         [(-1.8, 2.0, 1.2, 0.6, 0.7), (1.0, 2.0, 1.6, 0.6, 0.9), (3.4, 1.9, 1.7, 0.6, 1.1), (5.2, 1.9, 1.5, 1.0, 1.0), (6.6, 1.9, 0, 0)])
    body(p, RED, [(-4.6, 2.8, 1.2, 0.5, 0.5), (-3.8, 3.0, 2.1, 1.1, 0.7), (-1.8, 3.1, 1.9, 1.2, 0.8)])
    dot(p, BLACK, (0, -3.1, 4.05), (0, -0.2, 1), 0.7, rise=0.1)
    body(p, BLACK, [(-5.7, 2.2, 0.5, 0.4), (-5.0, 2.4, 1.0, 0.8), (-4.0, 2.4, 0.8, 0.7)], n=6)
    for s in (-1, 1):
        eye(p, s, (0.95, -5.1, 2.6), (0.62, 0.7, 0.7), glint=0.2)
        antenna(p, s, [(0.45, -5.5, 2.9), (1.6, -6.8, 4.0), (2.9, -7.4, 3.8)], 0.17)
    walker_legs(p, ((0.9, -3.4, 2.4), (1.1, -1.6, 1.8), (1.1, 0.2, 1.8)), ((3.2, -4.8), (3.8, -1.2), (3.4, 2.6)), (0.34, 0.26, 0.18, 0.11), DARK, knee_z=0.7)


@critter(GROUP, "Scarab", "GN_Scarab_01", WALK, 27.3, -1.66)
def scarab(p):
    """A dung beetle: a round blue-black back, a very wide collar, a flat toothed shovel of a head and broad digging forelegs."""
    stations = [(-0.6, 7.6, 4.0), (2.5, 8.8, 5.8), (6.5, 8.4, 5.6), (9.8, 6.0, 3.8), (11.6, 0, 0)]
    for s in (-1, 1):
        dome(p, NAVY, s, stations, 3.8, suture=0.3)
    body(p, BLACK, [(-1.0, 4.0, 6.0, 1.8, 2.0), (5.0, 4.0, 7.0, 1.8, 2.0), (10.6, 4.0, 0, 0)])
    body(p, NAVY, [(-7.6, 5.0, 5.0, 2.4, 1.6), (-5.0, 5.6, 8.6, 4.2, 2.4), (-2.0, 5.8, 8.8, 4.4, 2.6), (-0.4, 5.6, 7.4, 3.6, 2.4)])
    body(p, BLACK, [(-11.6, 3.8, 4.8, 0.5, 0.5), (-9.4, 4.4, 4.4, 1.6, 1.0), (-6.6, 4.8, 3.2, 2.2, 1.6)], n=6)
    for s in (-1, 1):
        for x in (1.0, 3.3):
            tube(p, BLACK, [(s * x, -11.2, 3.8), (s * x * 1.15, -13.6, 4.2)], [0.75, 0])          # the teeth of the shovel
        eye(p, s, (4.0, -8.4, 5.2), (1.0, 1.0, 0.9), BLACK, glint=0.35)
        antenna(p, s, [(3.4, -10.2, 4.0), (6.0, -12.0, 4.8), (7.4, -12.4, 4.6)], 0.34, club=0.85)
    walker_legs(p, ((4.6, -5.6, 3.6), (5.4, 0.0, 3.0), (5.0, 4.0, 3.0)), ((11.5, -10.5), (13.0, 1.5), (11.0, 11.5)), (1.7, 1.45, 0.8, 0.4), knee_z=1.8)


@critter(GROUP, "StagBeetle", "GN_StagBeetle_01", WALK, 42.7, -3.33)
def stag_beetle(p):
    """Two huge branched jaws like antlers, a broad black head behind them, a chestnut back."""
    stations = [(2.0, 6.0, 3.6), (5.0, 7.4, 4.8), (10.0, 7.2, 4.6), (14.5, 5.0, 3.2), (17.0, 0, 0)]
    for s in (-1, 1):
        dome(p, RUST, s, stations, 3.8, suture=0.3)
    body(p, BLACK, [(1.0, 4.0, 4.8, 1.6, 1.8), (8.0, 4.0, 5.6, 1.6, 1.8), (15.6, 4.0, 0, 0)])
    body(p, BLACK, [(-4.6, 5.4, 4.6, 2.4, 1.6), (-2.0, 5.8, 6.8, 3.4, 2.4), (1.4, 5.8, 6.6, 3.4, 2.4), (2.4, 5.6, 5.4, 2.6, 2.0)])
    body(p, BLACK, [(-11.0, 5.4, 3.6, 1.6, 1.4), (-9.0, 5.8, 6.0, 2.4, 2.0), (-4.4, 5.6, 4.6, 2.2, 1.8)], n=6)
    for s in (-1, 1):
        tube(p, RUST, [(s * 3.4, -10.2, 5.6), (s * 7.0, -15.5, 7.0), (s * 6.8, -21.5, 7.4), (s * 2.6, -25.6, 7.0), (s * 0.8, -25.0, 6.9)],
             [1.7, 1.55, 1.25, 0.7, 0], n=4)
        tube(p, RUST, [(s * 6.6, -18.5, 7.2), (s * 2.6, -19.0, 7.2)], [0.95, 0], n=4)              # the tine on the inner side
        tube(p, RUST, [(s * 6.6, -22.0, 7.4), (s * 8.4, -24.6, 7.6)], [0.8, 0], n=3)
        eye(p, s, (5.4, -8.6, 6.4), (1.1, 1.3, 1.1), glint=0.4)
        antenna(p, s, [(4.4, -10.4, 5.0), (9.4, -12.0, 8.0), (11.4, -16.0, 6.6)], 0.36, club=0.9)
    walker_legs(p, ((3.8, -2.6, 3.8), (4.6, 2.0, 3.4), (4.4, 7.0, 3.4)), ((12.0, -8.0), (14.0, 3.5), (12.0, 16.0)), (1.2, 0.95, 0.55, 0.3), knee_z=3.0)


@critter(GROUP, "Weevil", "GN_Weevil_01", WALK, 11.1, -1.66)
def weevil(p):
    """A fat ridged pear of a back and a snout as long as its thorax, curved down, with elbowed feelers half way along it."""
    body(p, lambda i, j: RUST if j in (1, 6) else DARK,
         [(-0.4, 2.6, 1.0, 1.0, 0.8), (0.8, 3.0, 2.1, 2.0, 1.4), (2.6, 3.1, 2.5, 2.3, 1.6), (4.2, 2.8, 1.9, 1.7, 1.2), (5.2, 2.3, 0, 0)])
    body(p, DARK, [(-2.4, 2.5, 0.9, 0.9, 0.7), (-1.4, 2.8, 1.5, 1.4, 1.1), (0.0, 2.7, 1.2, 1.1, 0.9)], n=6)
    ball(p, RUST, (0, -2.7, 2.7), (1.05, 1.0, 1.05), rings=2)
    tube(p, BLACK, [(0, -3.2, 2.8), (0, -5.0, 3.0), (0, -6.6, 2.2), (0, -7.3, 0.9)], [0.62, 0.5, 0.45, 0.42], n=5)
    for s in (-1, 1):
        eye(p, s, (0.82, -3.05, 3.15), (0.45, 0.5, 0.5), glint=0.16)
        antenna(p, s, [(0.3, -5.0, 3.0), (2.2, -5.4, 4.4), (2.8, -7.2, 3.6)], 0.16, club=0.45)
    walker_legs(p, ((0.8, -1.4, 1.9), (0.9, 0.2, 1.9), (1.4, 1.8, 1.7)), ((2.9, -2.8), (3.5, 0.4), (3.2, 4.0)), (0.46, 0.34, 0.22, 0.13), knee_z=0.8)
