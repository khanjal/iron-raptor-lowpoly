"""More corals (metres), still: table, tube, mushroom, cabbage, elkhorn, an antler thicket of staghorn and a feather-shaped sea fan.
Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

import random
from math import cos, pi, sin

import sea_forms as F
import sea_shapes as S
import sea_shells

V, TAU = S.V, 2 * pi
TAN, DEEP, PALE, DARK, BASE = "tan", "tan_uniform", "horn_cream", "dark_brown", "fabric_brown"
MUSTARD, OLIVE, RED = "straw", "mould", "fabric_red"


def _foot(sea, rng, radius, height, colour=BASE):
    """A lumpy foot the coral grows from."""
    n = 12
    rows = []
    for share, z in ((1.0, 0.0), (.95, .35), (.68, .75), (.30, 1.0)):
        rows.append(F.around(n, lambda j, a, share=share: radius * share * rng.uniform(.8, 1.2), z * height))
    sea.add(F.closed(S.BODY, V((0, 0, 0)), rows, V((0, 0, height * 1.1)), lambda i, j: colour))


def _nub(sea, name, at, up, length, radius):
    """A short upright finger of a table or antler, darker below and pale at the tip."""
    a, b = F.frame_of(up)
    low = [at - up * (length * .2) + (a * cos(TAU * j / 4) + b * sin(TAU * j / 4)) * radius for j in range(4)]
    mid = [at + up * (length * .6) + (a * cos(TAU * j / 4) + b * sin(TAU * j / 4)) * (radius * .65) for j in range(4)]
    tip = at + up * length
    faces = [(TAN, low)] + [(TAN, S._handed([low[j], low[(j + 1) % 4], mid[(j + 1) % 4], mid[j]])) for j in range(4)]
    faces += [(PALE, [mid[j], mid[(j + 1) % 4], tip]) for j in range(4)]
    sea.add(S.make_shell(name, faces, S.FIN, S.BODY))


# ----------------------------------------------------------------------------------------------------------------------
# Table coral: a flat plate on a short thick stalk, a lawn of fingers on top
# ----------------------------------------------------------------------------------------------------------------------
TABLE_STALK = ((.115, .0), (.085, .030), (.062, .120), (.085, .180))
TABLE_N = 24


def table_coral(ident):
    sea = S.Sea(ident, .80)
    sea.centred = True
    rng = random.Random(3)
    edge = [.385 * rng.uniform(.86, 1.06) for _ in range(TABLE_N)]
    under = [F.around(TABLE_N, lambda j, a, s=s: edge[j] * s, z) for s, z in ((.22, .185), (.62, .212), (.97, .240), (1.0, .258))]
    top = [F.around(TABLE_N, lambda j, a, s=s: edge[j] * s, z) for s, z in ((.92, .268), (.55, .272), (.20, .270))]
    rows = [F.around(TABLE_N, r, z) for r, z in TABLE_STALK] + under + top

    def colour(band, _j):
        if band < 4:
            return BASE
        return DEEP if band < 7 else TAN

    sea.add(F.closed(S.BODY, V((0, 0, 0)), rows, V((0, 0, .270)), colour))
    for ring, (share, count) in enumerate(((.12, 6), (.29, 13), (.46, 19), (.63, 25), (.79, 31), (.93, 36))):
        for i in range(count):
            a = TAU * (i + .37 * ring) / count + rng.uniform(-.06, .06)
            radius = edge[int(round(a / TAU * TABLE_N)) % TABLE_N] * share * rng.uniform(.95, 1.02)
            at = F.heading(a) * radius + V((0, 0, .268))
            up = (S.Z + F.heading(a) * (radius * 1.1) + V((rng.uniform(-.2, .2), rng.uniform(-.2, .2), 0))).normalized()
            _nub(sea, f"nub{ring}_{i}", at, up, rng.uniform(.034, .056), .017)
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Tube coral: a cluster of open pipes
# ----------------------------------------------------------------------------------------------------------------------
# (x, y, height, radius, lean x, lean y)
TUBES = ((.000, .010, .340, .042, .00, .00), (.075, -.015, .250, .036, .18, -.04), (-.070, -.005, .285, .038, -.16, .02),
         (.030, -.075, .175, .032, .10, -.24), (-.040, -.070, .125, .028, -.14, -.26), (.050, .070, .215, .034, .14, .22),
         (-.055, .065, .160, .030, -.20, .20), (.110, .045, .120, .026, .34, .10), (-.112, -.045, .095, .025, -.36, -.12))
TUBE, TUBE_LIP, TUBE_HOLE = MUSTARD, PALE, DARK
TUBE_FOOT = .012                                # the height the pipes start at, low enough that each is sunk in the foot


def _pipe(name, foot, height, radius, lean):
    """One pipe: swelling upwards to a thick round lip, hollow from above."""
    up = V((lean[0], lean[1], 1)).normalized()
    a, b = F.frame_of(up)
    rows = [[foot + up * (height * s) + (a * cos(TAU * j / 8) + b * sin(TAU * j / 8)) * (radius * r) for j in range(8)]
            for s, r in ((0, .80), (.35, .88), (.80, 1.0), (.95, 1.22), (1.0, 1.02), (.985, .66), (.72, .52))]
    colours = (TUBE, TUBE, TUBE, TUBE, TUBE_LIP, TUBE_LIP, TUBE_HOLE, TUBE_HOLE)
    return S.make_shell(name, F.skin_faces(foot - up * .004, rows, foot + up * (height * .68), lambda i, j: colours[i]), S.BODY, S.BODY)


def tube_coral(ident):
    sea = S.Sea(ident, .35)
    sea.centred = True
    _foot(sea, random.Random(7), .150, .035)
    for i, (x, y, height, radius, lx, ly) in enumerate(TUBES):
        sea.add(_pipe(f"tube{i}", V((x, y, TUBE_FOOT)), height + .022 - TUBE_FOOT, radius, (lx, ly)))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Mushroom coral: a single loose disc with thin raised ribs running from a slit mouth
# ----------------------------------------------------------------------------------------------------------------------
RIBS = 72                                     # corners round the disc: every other one a rib's crest
# (radius, height, how far the crests stand above the grooves)
MUSHROOM = ((.052, .000, 0.0), (.074, .004, 0.0), (.080, .010, .001), (.072, .016, .006), (.054, .024, .009), (.034, .030, .009),
            (.017, .032, .006))
SLIT = {5: (.55, 1.0), 6: (.28, 1.25)}        # the rows drawn in to the mouth, a slit from front to back: shares across and along


def _mushroom_row(k):
    r, z, crest = MUSHROOM[k]
    row = F.around(RIBS, lambda j, a: r * (1.0 if j % 2 else .97), lambda j, a: z + (crest if j % 2 else 0.0))
    across, along = SLIT.get(k, (1.0, 1.0))
    return [V((p.x * across, p.y * along, p.z)) for p in row]


def _mushroom_colour(band, j):
    if band < 3:
        return BASE
    if band >= 7:
        return DARK
    return TAN if ((j + 1) // 2) % 2 else DEEP


def mushroom_coral(ident):
    sea = S.Sea(ident, .16)
    sea.centred = True
    rows = [_mushroom_row(k) for k in range(len(MUSHROOM))]
    sea.add(F.closed(S.BODY, V((0, 0, .0)), rows, V((0, 0, .027)), _mushroom_colour))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Cabbage coral: curved upright leaves round one another
# ----------------------------------------------------------------------------------------------------------------------
# (middle of the leaf in degrees, half its arc, radius at the foot, at the rim, height)
LEAVES = ((0, 62, .030, .105, .265), (128, 66, .030, .115, .230), (246, 60, .030, .095, .300),
          (55, 46, .080, .245, .150), (135, 42, .085, .265, .110), (197, 48, .080, .235, .175), (290, 44, .085, .260, .125),
          (345, 36, .090, .225, .185))
ACROSS, LEAF_THICK = 8, .012
LEVELS = (0, .26, .52, .76, .91, 1.0)
UP = len(LEVELS) - 1


def _leaf_point(leaf, u, v, side):
    """u across the leaf (-1 to 1), v up it (0 to 1); side +1 the outer face, -1 the inner."""
    middle, half, foot, rim, height = leaf
    a = (middle + half * 1.15 * u * (.50 + .50 * v ** .5)) * pi / 180
    radius = foot + (rim - foot) * v ** 1.4 + side * LEAF_THICK / 2 + .016 * v * sin(u * 7.0)
    z = .015 + height * v * (1 - .38 * u ** 4) + .014 * v * cos(u * 9.0)
    return F.heading(a) * radius + V((0, 0, z))


def _leaf_colour(side, row):
    if row == UP - 1:
        return PALE
    return OLIVE if side > 0 else "fabric_green"


def _leaf(name, leaf):
    grids = {s: [[_leaf_point(leaf, 2 * i / ACROSS - 1, v, s) for i in range(ACROSS + 1)] for v in LEVELS] for s in (1, -1)}
    faces = []
    for side, grid in grids.items():
        for k in range(UP):
            faces += [(_leaf_colour(side, k), [grid[k][i], grid[k][i + 1], grid[k + 1][i + 1], grid[k + 1][i]]) for i in range(ACROSS)]
    out, within = grids[1], grids[-1]
    for k in (0, UP):
        faces += [(PALE if k else OLIVE, [out[k][i], out[k][i + 1], within[k][i + 1], within[k][i]]) for i in range(ACROSS)]
    for i in (0, ACROSS):
        faces += [(_leaf_colour(1, k), [out[k][i], out[k + 1][i], within[k + 1][i], within[k][i]]) for k in range(UP)]
    return S.make_shell(name, faces, S.BODY, S.BODY)


def cabbage_coral(ident):
    sea = S.Sea(ident, .50)
    sea.centred = True
    _foot(sea, random.Random(9), .125, .050)
    for i, leaf in enumerate(LEAVES):
        sea.add(_leaf(f"leaf{i}", leaf))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Elkhorn: broad flat antlers
# ----------------------------------------------------------------------------------------------------------------------
def _blade(name, path, widths, thick, on, tip_from):
    """A flat branch along the path: level across, thin from top to bottom, its last stretches pale."""
    rings = []
    for i, (p, w, h) in enumerate(zip(path, widths, thick)):
        ahead = path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]
        side = V((-ahead.y, ahead.x, 0)).normalized()
        up = ahead.cross(side).normalized()
        up = up if up.z > 0 else -up
        rings.append([p + side * w, p + side * (w * .55) + up * h, p - side * (w * .55) + up * h, p - side * w,
                      p - side * (w * .55) - up * h, p + side * (w * .55) - up * h])

    def colour(i, j):
        if i >= tip_from:
            return PALE
        return DEEP if j >= 3 else TAN

    return S.loft(name, rings, colour, on=on)


def _antler(sea, rng, k, heading, reach, rise):
    """One broad branch from the trunk with lobes off both edges."""
    out = F.heading(heading)
    side = out.cross(S.Z)
    path = [V((0, 0, .10)) + out * (reach * u) + side * (.04 * sin(u * 4 + k)) + V((0, 0, rise * u ** .8)) for u in (0, .28, .55, .80, 1.0)]
    widths = (.040, .060, .092, .070, .030)
    name = f"antler{k}"
    sea.add(_blade(name, path, widths, (.036, .024, .018, .015, .009), S.BODY, 3))
    for n, (at, turn) in enumerate(((2, .95), (2, -.95), (3, .55), (3, -.55))):
        away = (out * cos(turn) + side * sin(turn)).normalized()
        start = path[at] + away * (widths[at] * .35)
        length = rng.uniform(.10, .17)
        lobe = [start, start + away * (length * .55) + V((0, 0, .03)), start + away * length + V((0, 0, .075 + rng.uniform(-.01, .02)))]
        sea.add(_blade(f"lobe{k}_{n}", lobe, (.036, .032, .011), (.012, .011, .007), name, 1))


def elkhorn_coral(ident):
    sea = S.Sea(ident, .90)
    sea.centred = True
    rng = random.Random(12)
    rows = [F.around(10, r, z) for r, z in ((.130, .0), (.085, .030), (.062, .085), (.052, .135))]
    sea.add(F.closed(S.BODY, V((0, 0, 0)), rows, V((0, 0, .150)), lambda i, j: BASE))
    for k, (degrees, reach, rise) in enumerate(((10, .33, .30), (82, .42, .19), (148, .30, .38), (214, .40, .24), (292, .36, .33))):
        _antler(sea, rng, k, degrees * pi / 180, reach, rise)
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Antler staghorn: a wide open thicket of long arching branches with side tines
# ----------------------------------------------------------------------------------------------------------------------
def _cane(sea, name, path, radius, tip_radius, on, sides):
    radii = [radius + (tip_radius - radius) * i / (len(path) - 1) for i in range(len(path))]
    colours = [TAN] * (len(path) - 2) + [PALE]
    sea.add(sea_shells.tube(name, path, radii, colours, sides, on))


def _tines(sea, rng, name, path):
    for n, at in enumerate((1, 2, 3, 3)):
        ahead = (path[at + 1] - path[at - 1]).normalized()
        side = ahead.cross(S.Z).normalized() * (1 if n % 2 else -1)
        heading = (side * rng.uniform(.5, .9) + ahead * .5 + S.Z * rng.uniform(.4, .9)).normalized()
        length = rng.uniform(.09, .16)
        root = path[at] if n < 3 else path[at].lerp(path[at + 1], .55)
        bend = root + heading * (length * .55)
        _cane(sea, f"{name}_{n}", [root, bend, bend + (heading + S.Z * .7).normalized() * (length * .45)], .0145, .007, name, 5)


def antler_coral(ident):
    sea = S.Sea(ident, .90)
    sea.centred = True
    rng = random.Random(21)
    _foot(sea, rng, .11, .055)
    for k in range(7):
        a = TAU * k / 7 + rng.uniform(-.25, .25)
        out, side = F.heading(a), F.heading(a + pi / 2)
        reach, rise = rng.uniform(.26, .46), rng.uniform(.22, .52)
        sway = rng.uniform(-.07, .07)
        path = [V((0, 0, .030)) + out * (reach * u ** .9) + side * (sway * sin(pi * u)) + V((0, 0, rise * u ** 1.6))
                for u in (0, .25, .5, .72, .88, 1.0)]
        _cane(sea, f"arm{k}", path, .026, .009, S.BODY, 5)
        _tines(sea, rng, f"arm{k}", path)
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Feather sea fan: tall stems with rows of twigs on both sides, all in one plane
# ----------------------------------------------------------------------------------------------------------------------
# per stem: (its points as (x, z) from the foot to the tip)
STEMS = (((0, .03), (.01, .22), (-.01, .42), (.01, .62), (-.02, .80), (.00, .94)),
         ((0, .03), (-.09, .17), (-.20, .31), (-.27, .48), (-.30, .66), (-.28, .78)),
         ((0, .03), (.10, .15), (.21, .27), (.30, .42), (.34, .57), (.35, .70)))
FAN = RED
BOW = (.075, -.060, .045)                      # how far each stem leans out of the plane, so the fan does not vanish edge-on


def _along(points, share):
    """The point and heading a share of the way along the polyline, by count of its stretches."""
    k = min(len(points) - 2, int(share * (len(points) - 1)))
    f = share * (len(points) - 1) - k
    return points[k].lerp(points[k + 1], f), (points[k + 1] - points[k]).normalized()


def _stem(sea, rng, s, points):
    path = [V((x, BOW[s] * sin(pi * i / (len(points) - 1) * 1.3), z)) for i, (x, z) in enumerate(points)]
    name = f"stem{s}"
    sea.add(sea_shells.tube(name, path, (.026, .020, .017, .014, .011, .008), (FAN,), 5, S.BODY))
    count = 10 if s == 0 else 8
    for n in range(count):
        for side in (1, -1):
            at, ahead = _along(path, .12 + .86 * (n + (.5 if side < 0 else 0)) / count)
            across = V((ahead.z, 0, -ahead.x)) * side
            length = rng.uniform(.10, .15) * (1 - .55 * n / count)
            heading = (across * .8 + ahead * .55 + V((0, .35 * (1 if n % 2 else -1), 0))).normalized()
            bend = at + heading * (length * .55)
            end = bend + (heading * .5 + ahead * .7).normalized() * (length * .45)
            sea.add(sea_shells.tube(f"twig{s}_{n}_{side}", (at, bend, end), (.0095, .0078, .0060), (FAN,), 3, name))


def feather_fan(ident):
    sea = S.Sea(ident, .95)
    sea.centred = True
    rng = random.Random(31)
    hold = [V((0, 0, z)) for z in (0.0, .020, .045)]
    sea.add(sea_shells.tube(S.BODY, hold, (.085, .055, .020), (FAN,), 8, ""))
    for s, points in enumerate(STEMS):
        _stem(sea, rng, s, points)
    return sea
