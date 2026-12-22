"""Single shells and the sand dollar (metres), still: moon snail, top shell, auger, nautilus, cowrie, limpet and sand dollar.
Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import atan, cos, degrees, pi, radians, sin

from mathutils import Matrix

import sea_forms as F
import sea_shapes as S
import sea_whorl

V, TAU = S.V, 2 * pi

BROWN = "brown_coat"
HORN = "horn_cream"
PORCELAIN = "porcelain"
DARK = "dark_brown"
CREAM = "cream"
SHELL_TAN, GOLDEN = "tan", "golden"
# the opening's outline of each coiled shell, (distance from the axis, depth below the apex), from the inner side over the top and round
MOON = sea_whorl.Whorl(curve=((.03, .52), (.22, .39), (.41, .33), (.62, .36), (.85, .52), (1.0, .80), (1.03, 1.09), (.93, 1.36), (.72, 1.53),
                              (.45, 1.60), (.20, 1.53), (.03, 1.32)),
                       grow=2.3, turns=3.5, steps=18, settle=.12, roll=.05, thick=(0, 1, 2, 10, 11),
                       # a smooth D: the straight side runs close past the body, where the lip is broadest, the rest is a thin rounded edge
                       inner=((.50, .52), (.52, .47), (.57, .43), (.68, .45), (.82, .58), (.93, .81), (.96, 1.08), (.87, 1.31), (.69, 1.46),
                              (.46, 1.52), (.25, 1.42), (.375, .97)))
TOP = sea_whorl.Whorl(curve=((.02, .66), (.42, .72), (.535, .787), (.575, .812), (.638, .902), (.702, .992), (.64, 1.022), (.35, 1.035),
                             (.02, 1.0)),
                      grow=1.28, turns=8.0, steps=14, back=.3, floor=1.035 / 1.28 * 1.05, mouth=(.62, .42, .74))
AUGER = sea_whorl.Whorl(curve=((.012, .80), (.065, .835), (.078, .856), (.084, .87), (.090, .935), (.0935, .972), (.0895, 1.0), (.072, 1.022),
                               (.012, 1.01)),             # rounded off below, so the last whorl does not end in a square plate
                        grow=1.17, turns=12.0, steps=10, back=.25, roll=.01, thick=tuple(range(9)),
                        # a teardrop, pointed towards the axis, close inside the whorl's own outline
                        inner=((.022, .862), (.050, .874), (.066, .886), (.073, .900), (.080, .937), (.083, .968), (.078, .989), (.062, 1.005),
                               (.022, .980)))
# the nautilus's section is full from the axis out (half width .28 at a tenth of the radius, .38 at a third), so the last whorl covers the earlier ones
NAUTILUS = sea_whorl.Whorl(curve=((.004, 0.0), (.02, -.18), (.10, -.28), (.33, -.38), (.60, -.36), (.82, -.27), (.95, -.15), (1.0, 0.0),
                                  (.95, .15), (.82, .27), (.60, .36), (.33, .38), (.10, .28), (.02, .18)),
                           grow=3.1, turns=2.5, steps=24, back=.45, mouth=(.80, .93, 0.0), sweep=.42)


def _turned(*steps):
    """The rotations (degrees, axis) done one after the other."""
    out = Matrix.Identity(3)
    for angle, axis in steps:
        out = Matrix.Rotation(radians(angle), 3, axis) @ out
    return out


def _axis_sideways(tangent_up):
    """The apex to +X, the opening below, facing front and tipped `tangent_up` degrees up."""
    c, s = cos(radians(tangent_up)), sin(radians(tangent_up))
    ex, ey, ez = V((0, -s, -c)), V((0, c, -s)), V((1, 0, 0))
    return Matrix((ex, ey, ez)).transposed()


def moon_snail(ident):
    def paint(_i, k):
        return "fabric_brown" if k == 3 else SHELL_TAN

    return sea_whorl.shell(ident, .065, MOON, .037, _turned((38, "Z")) @ _axis_sideways(-8), (paint, lambda k: PORCELAIN, BROWN))


TOP_SIZE = .034
PEARL = "egg_blue"
# a flame's middle (sections on from its start) and width at each point of the curve, from where it starts to where it ends
TOP_FLAME = {1: (-.8, 0), 2: (-.2, .8), 3: (.6, 1.15), 4: (1.7, 1.25), 5: (2.8, 1.0), 6: (3.3, .7), 7: (3.5, 0)}
AUGER_FLAME = {2: (0, 0), 3: (.3, .65), 4: (.95, .8), 5: (1.5, .6), 6: (1.8, 0)}


def _flames(shape, starts):
    """Bands for sea_whorl: one flame of `shape` from each start."""
    return [{v: (u + middle - wide / 2, u + middle + wide / 2) for v, (middle, wide) in shape.items()} for u in starts]


def top_shell(ident):
    """Stands on its flat base: its whorls line up to a point, a low opening at the rim. Slanting flames, five to a turn, run on as wavy streaks."""
    def paint(_i, _k):
        return HORN

    def lip(k):
        return PORCELAIN if 1 <= k <= 6 else HORN

    lie = _turned((-25, "Z"))
    flames = ("fabric_red", HORN, _flames(TOP_FLAME, [1.6 + TOP.steps / 5 * n for n in range(27)]))
    sea = sea_whorl.shell(ident, .046, TOP, TOP_SIZE, lie, (paint, lip, PEARL, flames))
    sea.add(_tip(lie))
    return sea


def _tip(lie):
    """The point of the cone: a small true cone over the first whorls, which are too small to draw."""
    deep, wide = .22 * TOP_SIZE, .22 * .665 * TOP_SIZE
    foot = [lie @ V((wide * cos(TAU * k / 14), wide * sin(TAU * k / 14), -deep)) for k in range(14)]
    return F.closed("tip", lie @ V((0, 0, -deep)), [foot], V((0, 0, 0)), lambda _band, _k: HORN)


def auger(ident):
    """A row of slanting, slightly wavy flames on each whorl, between the sutures."""
    def paint(_i, _k):
        return HORN

    lie = _turned((6, "Y")) @ _axis_sideways(30)
    flames = (BROWN, HORN, _flames(AUGER_FLAME, [1.1 + AUGER.steps / 5 * n for n in range(32)]))
    return sea_whorl.shell(ident, .11, AUGER, .105, lie, (paint, lambda k: CREAM, DARK, flames))


NAUTILUS_RIM = 7                                    # the curve's point on the rim of the disc


def _nautilus_flame(start, reach):
    """A flame from the rim, where it is widest, towards the coil on both sides, tapering to a point and bending back as it goes."""
    band = {}
    for m in range(reach + 1):
        middle, wide = start + .1 * m * m, 1.35 * (1 - (m / reach) ** 1.4)
        band[NAUTILUS_RIM - m] = band[NAUTILUS_RIM + m] = (middle - wide / 2, middle + wide / 2)
    return band


def nautilus(ident):
    """Flames radiate from the coil over the back of the last whorl; the earlier coil shows dark where the hood lay, just inside the opening."""
    steps = NAUTILUS.steps

    def paint(i, k):
        hood = steps - 3 <= i <= steps and abs(k - 6.5) < 2
        return "shadow" if hood else HORN

    lie = _turned((-50, "X"), (25, "Y"), (-62, "Z")) @ Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0)))

    def lip(k):
        return "rust" if 3 <= k <= 10 else HORN

    flames = (BROWN, HORN, [_nautilus_flame(6.6 + 2.1 * n, 4 + (n + 1) % 2) for n in range(10)])
    return sea_whorl.shell(ident, .18, NAUTILUS, .115, lie, (paint, lip, PORCELAIN, flames))


# ----------------------------------------------------------------------------------------------------------------------
# Cowrie: a glossy egg, flat underneath where the narrow toothed slit runs; one rests on its slit, one lies on its back
# ----------------------------------------------------------------------------------------------------------------------
STATIONS = 20
COWRIE_LONG, COWRIE_WIDE, COWRIE_HIGH = .045, .030, .038
# half a section, (share of the half width, share of the height): from the roof of the slit, along the flat base, round the margin to the crown
SECTION = ((0.0, .13), (.045, 0.0), (.40, -.015), (.74, .01), (.94, .10), (1.0, .24), (.97, .44), (.84, .68), (.58, .88), (.27, .98), (0.0, 1.0))
PALE_EDGE = 5                                     # bands below this are the pale base and margin
SLIT_DEEP = .04                                   # the half width a tooth reaches in to, a gap under 8 % of the width between two
SPACING, SPOT = .0092, .0016                      # between spots along a row, and a spot's radius


def _cowrie_ring(i):
    """Station i from the front (-Y) end to the back: an egg, highest a little behind the middle; every other station has a tooth at the slit."""
    u = -cos(pi * i / (STATIONS - 1))
    swell = max(0.0, 1 - u * u * .975) ** .5
    crown = swell * (1 + .10 * u * (1 - u * u))
    reach = SLIT_DEEP if i % 2 else .085
    half = [V((COWRIE_WIDE * swell * (reach if k == 1 else x), COWRIE_LONG * u, COWRIE_HIGH * (crown if z > .2 else swell) * z))
            for k, (x, z) in enumerate(SECTION)]
    return half + [V((-p.x, p.y, p.z)) for p in half[-2:0:-1]]


def _cowrie_colour(band):
    if band == 0:
        return DARK                               # the slit
    if band == 1:
        return PORCELAIN                          # the toothed lips
    if band < PALE_EDGE:
        return CREAM
    return SHELL_TAN if band == PALE_EDGE else GOLDEN


def _cowrie_shell():
    n = 2 * (len(SECTION) - 1)
    rings = [_cowrie_ring(i) for i in range(STATIONS)]
    body = S.loft(S.BODY, rings, lambda i, j: _cowrie_colour(min(j, n - 1 - j)) if 0 <= i < STATIONS - 1 else GOLDEN, on="")
    _spots(body, rings)
    return body


def _rows(rings):
    """For each band that is spotted, and each side: the columns of the faces from front to back."""
    n = 2 * (len(SECTION) - 1)
    for row, band in enumerate(range(PALE_EDGE, len(SECTION) - 1)):
        for column in (band, n - 1 - band):
            mids = [(rings[i][column] + rings[i][column + 1] + rings[i + 1][column] + rings[i + 1][column + 1]) / 4 for i in range(STATIONS - 1)]
            yield row, column, mids


def _faces_by_corners(body):
    return {frozenset(tuple(round(c, 5) for c in body.verts[v]) for v in face): i for i, face in enumerate(body.faces)}


def _spots(body, rings):
    """Round spots of one size, about SPACING apart along each row, every other row half a step on; the two sides mirror."""
    where = _faces_by_corners(body)
    for row, column, mids in _rows(rings):
        along = [0.0]
        for a, b in zip(mids, mids[1:]):
            along.append(along[-1] + (b - a).length)
        offset = .5 * (row % 2)
        for step in range(-8, 9):
            _spot(body, where, rings, column, along, along[-1] / 2 + (step + offset) * SPACING)


def _spot(body, where, rings, column, along, at):
    """One spot at the arc length `at` of the row in this column, if a face there is big enough to hold it."""
    for i in range(STATIONS - 1):
        corners = [rings[i][column], rings[i][column + 1], rings[i + 1][column + 1], rings[i + 1][column]]
        long = (((corners[3] - corners[0]) + (corners[2] - corners[1])) / 2).length
        wide = (((corners[1] - corners[0]) + (corners[2] - corners[3])) / 2).length
        low = (along[i - 1] + along[i]) / 2 if i else along[0] - long / 2
        high = (along[i] + along[i + 1]) / 2 if i + 1 < len(along) else along[i] + long / 2
        if low <= at < high and min(long, wide) >= 2.3 * SPOT:
            share = (SPOT / long, SPOT / wide)
            u = min(max((at - low) / (high - low), share[0] + .04), .96 - share[0])
            across = S.X if abs(corners[1].x - corners[0].x) > abs(corners[1].z - corners[0].z) else S.Z
            S.spot(body, where[frozenset(tuple(round(c, 5) for c in p) for p in corners)], BROWN, share, (S.Y, across), (u, .5))
            return


def cowrie(ident):
    """Resting as it does alive: slit down."""
    sea = S.Sea(ident, .09)
    sea.centred = True
    sea.add(_cowrie_shell())
    return sea


def cowrie_back(ident):
    """Washed up on its back: the slit and its teeth uppermost."""
    sea = S.Sea(ident, .09)
    sea.centred = True
    body = _cowrie_shell()
    over = Matrix.Rotation(pi, 3, "Y")
    body.verts = [over @ v for v in body.verts]
    sea.add(body)
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Limpet: a ribbed cone on its oval foot, hollow underneath
# ----------------------------------------------------------------------------------------------------------------------
LIMPET_N = 28
LIMPET_APEX = V((0, .005, .020))


def _limpet_foot(j, a):
    crest = 1.0 if j % 2 else .945
    return F.heading(a) * (.022 * crest) + V((0, .006 * -cos(a) * crest, 0))


def limpet(ident):
    sea = S.Sea(ident, .05)
    sea.centred = True
    foot = [_limpet_foot(j, TAU * j / LIMPET_N) for j in range(LIMPET_N)]
    rows = [[p.lerp(V((LIMPET_APEX.x, LIMPET_APEX.y, z)), q) for p in foot] for q, z in ((.0, 0.0), (.30, .0100), (.60, .0160), (.85, .0192))]
    within = [p * .90 + V((0, 0, .0006)) for p in foot]
    hollow = [[p.lerp(V((0, .004, .013)), q) for p in within] for q in (.55, .0)]

    def colour(band, j):
        if band <= 2:
            return HORN
        if band == 3:
            return "dead_wood"
        if band == 5:
            return "wood_grey"
        return "concrete" if ((j + 1) // 2) % 2 else "fur_grey"

    sea.add(F.closed(S.BODY, V((0, .004, .013)), hollow + rows, LIMPET_APEX, colour))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Sand dollar: a flat disc with a five-petalled flower as colour in its top
# ----------------------------------------------------------------------------------------------------------------------
DOLLAR_R, DOLLAR_HIGH = .042, .009
DOLLAR_ROWS = (.08, .16, .26, .37, .48, .58, .66, .74, .87, .97, 1.0)
PETAL_FROM, PETAL_TO, PETAL_WIDE = .08, .74, .135       # shares of the radius
PETAL_EDGE, PETAL_IN, BELOW = "fabric_brown", HORN, "tan_uniform"


def _petal_half(q):
    """The half width of a petal at q of the radius."""
    if not PETAL_FROM < q < PETAL_TO - .001:
        return 0.0
    return PETAL_WIDE * sin(pi * ((q - PETAL_FROM) / (PETAL_TO - PETAL_FROM)) ** 1.15) ** .7


def _dollar_ring(q, z):
    """Six points to each fifth: its edges, the petal's edges and the line inside them."""
    wide = degrees(atan(_petal_half(q) / q))
    narrow = wide * .55
    offsets = (-36, -24, -12, 0, 12, 24) if q > PETAL_TO else (-36, -wide, -narrow, 0, narrow, wide)
    out = []
    for k in range(5):
        for offset in offsets:
            a = radians(72 * k + offset)
            out.append(F.heading(a) * (DOLLAR_R * q) + V((0, 0, z)))
    return out


def _dollar_colour(band, j):
    """Band 0 is the underside's fan, the last one the fan at the top."""
    if band <= 2:
        return BELOW
    stretch = band - 3                                   # the stretch after row `stretch` of the top, counted from the rim
    q = DOLLAR_ROWS[len(DOLLAR_ROWS) - 2 - stretch] if stretch < len(DOLLAR_ROWS) - 1 else DOLLAR_ROWS[0]
    part = j % 6
    if not PETAL_FROM <= q < PETAL_TO - .001 or part in (0, 5):
        return SHELL_TAN
    return PETAL_EDGE if part in (1, 4) else PETAL_IN


def sand_dollar(ident):
    sea = S.Sea(ident, .084)
    sea.centred = True
    rim = [_dollar_ring(.90, 0.0), _dollar_ring(1.0, .0022)]
    top = [_dollar_ring(q, .0025 + (DOLLAR_HIGH - .0025) * (1 - q ** 3)) for q in DOLLAR_ROWS[::-1]]
    sea.add(F.closed(S.BODY, V((0, 0, .0004)), rim + top, V((0, 0, DOLLAR_HIGH)), _dollar_colour))
    return sea
