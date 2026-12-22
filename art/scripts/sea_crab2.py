"""The edible crab and the fiddler crab (metres), on the shore crab's claws and legs. Sizes are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_crab
import sea_lobster
import sea_rig
import sea_shapes as S

V, TAU = S.V, 2 * pi
# the edible crab
E_SHELL, E_EDGE, E_UNDER, E_LEG, E_TIP = "rust", "rust_dark", "horn_cream", "brown_coat", "shadow"
# the fiddler
F_SHELL, F_MARK, F_LEG, F_CLAW, F_CREAM = "fabric_brown", "tile_blue", "dirt", "horn_cream", "cream"
# (share of the half width, share of the half depth) from the middle of the front round to the middle of the back, left side
EDIBLE = ((0, -.90), (.13, -1.0), (.24, -.90), (.36, -.97), (.47, -.86), (.60, -.91), (.69, -.78), (.82, -.78), (.85, -.63), (.95, -.57), (.93, -.43),
          (1.0, -.33), (.95, -.17), (.99, -.04), (.90, .14), (.74, .45), (.50, .76), (.25, .93), (0, .98))
FIDDLER = ((0, -.92), (.22, -.88), (.34, -1.0), (.62, -.94), (.98, -1.0), (1.0, -.60), (.90, -.10), (.80, .45), (.66, .90), (.34, 1.0), (0, 1.0))
ROWS = (.82, .60, .34)


def _around(half, wide, deep):
    left = [(x * wide, y * deep) for x, y in half]
    return left + [(-x, y) for x, y in left[-2:0:-1]]


def _shell(half, wide, deep, levels, colours):
    """A domed shell with the outline `half` mirrored: levels = (underside, edge, rim, crown) heights, colours = (top, edge, under)."""
    outline = _around(half, wide, deep)
    n = len(outline)
    under, edge, rim, crown = levels
    top_colour, edge_colour, under_colour = colours

    def row(scale, z):
        return [V((x * scale, y * scale, z)) for x, y in outline]

    rows = [row(s, rim + (crown - rim) * (1 - s * s) ** .5) for s in ROWS[::-1]] + [row(1.0, rim), row(.97, edge), row(.62, under)]
    peak, keel = V((0, 0, crown)), V((0, 0, under - (edge - under) * .2))
    faces = [(top_colour, [peak, rows[0][j], rows[0][(j + 1) % n]]) for j in range(n)]
    faces += [(under_colour, [keel, rows[-1][(j + 1) % n], rows[-1][j]]) for j in range(n)]
    paints = [top_colour] * len(ROWS) + [edge_colour, under_colour]
    for colour, a, b in zip(paints, rows, rows[1:]):
        for j in range(n):
            faces.append((colour, S._handed([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])))
    return S.make_shell(S.BODY, faces)


def _legs(sea, spots, z, radii, colour):
    """Four legs a side. spots: (hip x, hip y, reach, foot y); z: (hip, knee, shin) heights."""
    legs = []
    for side, tag in ((1, "L"), (-1, "R")):
        for i, (hip_x, hip_y, reach, foot_y) in enumerate(spots):
            step = foot_y - hip_y
            spec = sea_crab.LegSpec((hip_x, hip_y, z[0]), (reach * .80, hip_y + step * .45, z[1]), (reach * .92, hip_y + step * .80, z[2]),
                                    (reach, foot_y, 0.0), radii, colour, (.5, .65))
            leg = sea_crab.Leg(sea, tag, side, i, spec)
            leg.build(sea)
            legs.append(leg)
    return legs


def _feelers(sea, root, tip, radius, colour):
    for side, tag in ((1, "L"), (-1, "R")):
        a, b = (V((side * p[0], p[1], p[2])) for p in (root, tip))
        sea.add(sea_crab.prism(f"feeler_{tag}", a, b, radius, radius * .4, colour, S.BODY, 4), sea_rig.rigid(sea_rig.BODY_BONE))


def _walk(legs, reach, lift):
    def pose(p, t):
        for leg in legs:
            leg.pose(p, sea_lobster.stride(leg, t, V((reach, 0, 0)), lift))
        for side, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Claw{tag}a", (0, 0, 1), side * 3 * sin(TAU * t))
            p.turn(f"Claw{tag}a", (1, 0, 0), -3 - 2 * sin(2 * TAU * t))

    return pose


def _planted(p, legs, t, bob):
    body = V((0, 0, -bob * (1 - cos(2 * TAU * t)) / 2))
    p.move(sea_rig.BODY_BONE, body)
    for leg in legs:
        leg.pose(p, leg.foot, body)


def _edible_idle(legs):
    def pose(p, t):
        w = TAU * t
        _planted(p, legs, t, .003)
        for side, tag in ((1, "L"), (-1, "R")):
            lag = 0 if side > 0 else 1.9
            p.turn(f"Claw{tag}f", (1, 0, 0), -12 * (1 - cos(2 * w - lag)) / 2)
            p.turn(f"Claw{tag}a", (1, 0, 0), -7 * (1 - cos(w - lag)) / 2)
            p.turn(f"Eye{tag}", (0, 1, 0), 12 * sin(w - lag) ** 9)

    return pose


def _wave_idle(legs):
    """The male's beckoning: the great claw swung up and out, twice a loop, while the small one picks at the mud."""
    def pose(p, t):
        w = TAU * t
        _planted(p, legs, t, .0006)
        up = sin(w) ** 2
        p.turn("ClawLa", (1, 0, 0), -28 * up)
        p.turn("ClawLa", (0, 0, 1), 24 * up)
        p.turn("ClawRa", (1, 0, 0), -10 * (1 - cos(3 * w)) / 2)
        p.turn("ClawRf", (1, 0, 0), -10 * (1 - cos(3 * w)) / 2)
        for side, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Eye{tag}", (0, 1, 0), side * 7 * sin(w) ** 3)

    return pose


def edible_crab(ident):
    sea = S.Sea(ident, .36)
    sea.centred = True
    body = _shell(EDIBLE, .120, .082, (.049, .070, .078, .112), (E_SHELL, E_EDGE, E_UNDER))
    sea.add(body, sea_rig.rigid(sea_rig.BODY_BONE))
    legs = _legs(sea, ((.062, -.012, .160, -.040), (.068, .012, .174, .012), (.062, .034, .166, .066), (.050, .052, .134, .108)),
                 (.054, .057, .034), (.0130, .0105, .0095, .0072), E_LEG)
    spec = sea_crab.ClawSpec(shoulder=(.050, -.052, .058), elbow=(.110, -.078, .052), wrist=(.106, -.110, .048), end=(.070, -.134, .044),
                             tips=(.020, -.140, .042), arm=(.0130, .0190, .0170), scale=2.6, shell=E_SHELL, under=E_EDGE, joint=E_LEG, tip=E_TIP)
    sea_crab.claw(sea, "L", 1, 1.0, spec)
    sea_crab.claw(sea, "R", -1, 1.0, spec)
    sea_lobster.stalked_eyes(sea, (.022, -.064, .082), (.027, -.087, .090), E_LEG, .0046)
    _feelers(sea, (.008, -.070, .076), (.018, -.108, .082), .0018, E_LEG)
    sea.clips = [("Walk", _walk(legs, .014, .016), 30, sea_rig.FPS), ("Idle", _edible_idle(legs), 72, sea_rig.FPS)]
    return sea


def fiddler_crab(ident):
    sea = S.Sea(ident, .07)
    sea.centred = True
    body = _shell(FIDDLER, .0160, .0115, (.0070, .0100, .0122, .0185), (F_SHELL, F_SHELL, F_CREAM))
    for j in range(len(FIDDLER) * 2 - 2):
        if j in (0, 1, 2, 17, 18, 19):
            S.inset(body, j, .8, F_MARK)
    sea.add(body, sea_rig.rigid(sea_rig.BODY_BONE))
    legs = _legs(sea, ((.0100, -.0025, .0300, -.0055), (.0105, .0010, .0340, .0040), (.0095, .0050, .0325, .0150), (.0080, .0085, .0260, .0230)),
                 (.0092, .0150, .0085), (.0022, .0017, .0015, .0011), F_LEG)
    great = sea_crab.ClawSpec(shoulder=(.0100, -.0095, .0100), elbow=(.0215, -.0160, .0100), wrist=(.0210, -.0240, .0105), end=(.0065, -.0300, .0112),
                              tips=(-.0120, -.0315, .0108), arm=(.0022, .0034, .0032), scale=.86, shell=F_CLAW, under=F_CREAM, joint=F_CLAW,
                              tip=S.PORCELAIN)
    sea_crab.claw(sea, "L", 1, 1.0, great)
    small = sea_crab.ClawSpec(shoulder=(.0090, -.0095, .0095), elbow=(.0130, -.0145, .0080), wrist=(.0115, -.0178, .0065),
                              end=(.0080, -.0192, .0050), tips=(.0045, -.0197, .0038), arm=(.0013, .0017, .0015), scale=.28, shell=F_LEG,
                              under=F_LEG, joint=F_LEG, tip=F_CREAM)
    sea_crab.claw(sea, "R", -1, 1.0, small)
    sea_lobster.stalked_eyes(sea, (.0024, -.0098, .0150), (.0031, -.0112, .0244), F_LEG, .00105, .00009)
    sea.clips = [("Walk", _walk(legs, .0030, .0032), 20, sea_rig.FPS), ("Idle", _wave_idle(legs), 72, sea_rig.FPS)]
    return sea
