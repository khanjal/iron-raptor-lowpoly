"""Two-shelled molluscs (metres), still: razor clam, blue mussel, oyster with its pearl, giant clam and a closed scallop.
Sizes and recognisable details are in docs/assets/briefs/sea-life.md. A valve is one closed shell: domed outside, hollow inside, the two meeting at the rim."""

import random
from math import cos, pi, radians, sin

from mathutils import Matrix

import sea_forms as F
import sea_shapes as S

V, TAU = S.V, 2 * pi
CONCRETE = "concrete"
PORCELAIN = "porcelain"
CREAM = "cream"
HORN = "horn_cream"
NAVY = "navy"
SHADOW = "shadow"
LEVELS = (.38, .66, .86, 1.0)                      # shares of the way from the hinge's boss to the rim
LID = "lid"


def _valve_rows(outline, boss, height, thick, rim_z, levels):
    """(outer rows, inner rows) of a valve, dome up: points between the boss and the rim; rim_z(i) lifts the edge, so that two valves interlock."""
    outer, inner = [], []
    for q in levels:
        out_row, in_row = [], []
        for i, rim in enumerate(outline):
            x, y = boss[0] + (rim[0] - boss[0]) * q, boss[1] + (rim[1] - boss[1]) * q
            z = height * max(0.0, 1 - q * q) ** .6 + rim_z(i) * q ** 3
            out_row.append(V((x, y, z)))
            in_row.append(V((x, y, z - thick * (1 - q ** 4))))
        outer.append(out_row)
        inner.append(in_row)
    return outer, inner


def _valve(outline, boss, height, thick, outside, inside, rim_z=lambda i: 0.0, levels=LEVELS):
    """The faces of a valve, dome up. outside and inside are functions (level, i) -> colour, level 0 round the boss."""
    outer, inner = _valve_rows(outline, boss, height, thick, rim_z, levels)
    n = len(outline)
    inner[-1] = outer[-1]
    faces = []
    for rows, colour, top in ((outer, outside, height), (inner, inside, height - thick)):
        peak = V((boss[0], boss[1], top))
        faces += [(colour(0, i), [peak, rows[0][i], rows[0][(i + 1) % n]]) for i in range(n)]
        for k, (a, b) in enumerate(zip(rows, rows[1:])):
            faces += [(colour(k + 1, i), S._handed([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]])) for i in range(n)]
    return faces


def _lying(faces):
    """A dome-up valve turned to lie on its dome, hollow up."""
    return [(c, [V((p.x, p.y, -p.z)) for p in pts]) for c, pts in faces]


def _shell(sea, name, faces, on=S.BODY):
    sea.add(S.make_shell(name, faces, S.BODY, "" if name == S.BODY else on))


# ----------------------------------------------------------------------------------------------------------------------
# Razor clam: long, narrow and straight, gaping a little
# ----------------------------------------------------------------------------------------------------------------------
RAZOR_HALF = ((.080, .004), (.078, -.009), (.070, -.0125), (.045, -.0135), (.015, -.0138))
RAZOR_OPEN = 40                                     # degrees the upper valve gapes from the lower, on the hinge along the back


def _razor_outline():
    lower = list(RAZOR_HALF) + [(-x, y) for x, y in RAZOR_HALF[::-1]]
    upper = [(-.077, .0105), (-.066, .0128), (-.030, .0132), (.030, .0132), (.066, .0128), (.077, .0105)]
    return lower + upper


def razor_clam(ident):
    sea = S.Sea(ident, .16)
    sea.centred = True
    outline = _razor_outline()

    def outside(level, _i):
        return (HORN, "brown_coat", "tan", "brown_coat")[level]

    def inside(level, _i):
        return PORCELAIN if level < 3 else CREAM

    low = _lying(_valve(outline, (0, .004), .0065, .0018, outside, inside))
    _shell(sea, S.BODY, low)
    hinge = Matrix.Translation(V((0, .0131, 0)))
    opened = hinge @ Matrix.Rotation(radians(-RAZOR_OPEN), 4, "X") @ hinge.inverted()
    upper = _valve(outline, (0, .004), .0065, .0018, outside, inside)
    _shell(sea, LID, [(c, [opened @ p for p in pts]) for c, pts in upper])
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Blue mussel: an open pair joined along the hinge, each valve leaning out, pearly inside
# ----------------------------------------------------------------------------------------------------------------------
# the right-hand valve's outline on the left of the hinge line: straight for a short way from the pointed end, then curving off it
MUSSEL = ((0, .036), (.008, .029), (.018, .016), (.027, .000), (.030, -.016), (.0255, -.029), (.0145, -.0355), (.0065, -.033),
          (.0042, -.022), (.0034, -.006), (.0022, .008), (0, .020))
MUSSEL_TILT = 25                                    # each valve rises this far from the sand: a book opened flat but for 50 degrees
MUSSEL_LEVELS = (.30, .48, .63, .76, .88, 1.0)


def _mussel_outside(level, i):
    if level == len(MUSSEL_LEVELS) - 1 and i == len(MUSSEL) - 1:
        return SHADOW                               # the hinge, a dark strip in the shell's own edge
    return NAVY if level % 2 else SHADOW            # growth lines


def _mussel_inside(level, i):
    if level == len(MUSSEL_LEVELS) - 1:
        return SHADOW if i == len(MUSSEL) - 1 else "siding_blue"
    return PORCELAIN


def mussel(ident):
    sea = S.Sea(ident, .072)
    sea.centred = True
    faces = _lying(_valve(list(MUSSEL), (.008, .020), .011, .0016, _mussel_outside, _mussel_inside, levels=MUSSEL_LEVELS))
    lean = Matrix.Rotation(radians(-MUSSEL_TILT), 3, "Y")
    left = S.make_shell("valve_L", F.placed(faces, Matrix.Translation(V((-.0002, 0, 0))) @ lean.to_4x4()))
    left.name, left.on = S.BODY, ""
    sea.add(left)
    right = S.mirrored(left, "valve_R")
    right.on = S.BODY
    sea.add(right)
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Oyster: a rough deep lower valve with the pearl in it, the flatter lid standing open behind
# ----------------------------------------------------------------------------------------------------------------------
OYSTER_N = 18
OYSTER_LEVELS = (.34, .58, .60, .80, .82, 1.0)     # the pairs close together make the steps of the layers
OYSTER_LID = 50                                     # degrees the lid is swung up from shut


def _oyster_outline():
    rng = random.Random(8)
    out = []
    for i in range(OYSTER_N):
        a = TAU * i / OYSTER_N
        r = rng.uniform(.86, 1.14)
        narrow = 1 - .35 * max(0.0, cos(a)) ** 2
        out.append((.040 * sin(a) * r * narrow, .051 * cos(a) * r))
    return out


def _rough(seed):
    """Rough outside in layers: a dark and a light tone turn about from step to step, broken up at random."""
    rng = random.Random(seed)
    layers = (("fur_grey", "wood_grey"), (CONCRETE, "dead_wood"))
    picks = [[rng.choice(layers[level % 2]) for _ in range(OYSTER_N)] for level in range(len(OYSTER_LEVELS))]
    return lambda level, i: picks[level][i]


def _nacre(level, _i):
    if level == len(OYSTER_LEVELS) - 1:
        return "dead_wood"
    return PORCELAIN if level else "egg_white"


def _scar(sea_faces, centre):
    """The small rounded scar where the muscle held: a patch cut into the one inner face nearest `centre`."""
    index = min((i for i, f in enumerate(sea_faces.faces) if sea_faces.colours[i] == PORCELAIN and len(f) == 4),
                key=lambda i: (sum((sea_faces.verts[v] for v in sea_faces.faces[i]), V()) / 4 - centre).length)
    S.spot(sea_faces, index, "alien_violet", (.46, .46), (S.X, S.Y))


def oyster(ident):
    sea = S.Sea(ident, .10)
    sea.centred = True
    outline = _oyster_outline()
    rng = random.Random(2)
    frill = [rng.uniform(-.0035, .0035) if 1 < i < OYSTER_N - 1 else 0.0 for i in range(OYSTER_N)]
    back = outline[0][1]
    boss = (0, .020)
    cup = S.make_shell(S.BODY, _lying(_valve(outline, boss, .021, .0042, _rough(4), _nacre, lambda i: frill[i], OYSTER_LEVELS)), S.BODY, "")
    _scar(cup, V((.006, .006, -.016)))
    sea.add(cup)
    hinge = Matrix.Translation(V((0, back - .0004, 0)))
    swung = hinge @ Matrix.Rotation(radians(-OYSTER_LID), 4, "X") @ hinge.inverted()
    faces = _valve(outline, boss, .010, .0032, _rough(6), _nacre, lambda i: -frill[i], OYSTER_LEVELS)
    lid = S.make_shell(LID, faces, S.BODY, S.BODY)
    _scar(lid, V((.006, .006, .007)))
    lid.verts = [swung @ v for v in lid.verts]
    sea.add(lid)
    sea.add(F.ball("pearl", V((-.006, -.008, -.0140)), .004, "porcelain", S.BODY))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Closed scallop: a domed lower valve and a flatter lid whose ribbed edges lock together
# ----------------------------------------------------------------------------------------------------------------------
SCALLOP_RIBS = 11
SCALLOP_SPAN = radians(64)
SCALLOP_R, SCALLOP_HINGE = .058, .026


def _scallop_outline():
    """The fan's rim, three points to a rib, then across the hinge."""
    count = 3 * SCALLOP_RIBS + 1
    out = []
    for i in range(count):
        a = -SCALLOP_SPAN + 2 * SCALLOP_SPAN * i / (count - 1)
        reach = SCALLOP_R * (1 - .08 * (a / SCALLOP_SPAN) ** 2) * (1.0 if i % 3 else .95)
        out.append((reach * sin(a), SCALLOP_HINGE - reach * cos(a)))
    # each ear is the fan's own skin, meeting it all along the shoulder (no cut between them), then the straight hinge line
    ear = [(.040, .011), (.033, .019), (.031, .027)]
    return out + ear + [(0, .027)] + [(-x, y) for x, y in ear[::-1]]


def _rib(i):
    if i > 3 * SCALLOP_RIBS:
        return 0.0
    return .0022 if i % 3 else -.0012


def _ribbed(dark, light):
    def colour(level, i):
        if i >= 3 * SCALLOP_RIBS:
            return dark
        return light if level in (2,) or i % 3 == 1 else dark

    return colour


def scallop_pair(ident):
    sea = S.Sea(ident, .11)
    sea.centred = True
    outline, boss = _scallop_outline(), (0, SCALLOP_HINGE - .006)

    def within(_level, _i):
        return CREAM

    levels = (.25, .48, .68, .86, 1.0)
    low = _lying(_valve(outline, boss, .019, .0022, _ribbed(CREAM, HORN), within, lambda i: -_rib(i), levels))
    _shell(sea, S.BODY, low)
    lid = _valve(outline, boss, .009, .0022, _ribbed("terracotta", HORN), within, _rib, levels)
    _shell(sea, LID, F.placed(lid, Matrix.Translation(V((0, 0, -.0003)))))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Giant clam: two deep fluted valves standing on the hinge, their wavy lips apart round the blue-green mantle
# ----------------------------------------------------------------------------------------------------------------------
ALONG, UPWARD = 16, 6                               # cells along a valve and up it


def _fold(u):
    return cos(4 * pi * u)


def _clam_point(u, v, side, inner):
    """u along the clam (-1 to 1), v from the hinge to the lip (0 to 1); side +1 the back valve, -1 the front one."""
    x = .30 * u * (.34 + .66 * v ** .55)
    lip = (.345 + .048 * _fold(u)) * (1 - .34 * u * u)
    z = .012 + lip * v ** .9 + .020 * u * u * (1 - v)
    depth = .016 + (.170 * sin(pi * v * .80) + .030 * _fold(u) * v) * max(0.0, 1 - u * u) ** .6
    if inner:
        depth -= .030 * (1 - .65 * v ** 2)
        z += .006 * (1 - v)
    return V((x, side * depth, z))


def _clam_colour(k, i, inner):
    if inner:
        return PORCELAIN
    if k == UPWARD - 1:
        return HORN
    return "linen" if min(i, ALONG - 1 - i) % 4 in (1, 2) else CONCRETE


def _clam_valve(side):
    grids = [[[_clam_point(2 * i / ALONG - 1, k / UPWARD, side, inner) for i in range(ALONG + 1)] for k in range(UPWARD + 1)]
             for inner in (False, True)]
    faces = []
    for inner, grid in enumerate(grids):
        for k in range(UPWARD):
            faces += [(_clam_colour(k, i, inner), S._handed([grid[k][i], grid[k][i + 1], grid[k + 1][i + 1], grid[k + 1][i]]))
                      for i in range(ALONG)]
    out, within = grids
    for k in (0, UPWARD):
        faces += [(HORN, S._handed([out[k][i], out[k][i + 1], within[k][i + 1], within[k][i]])) for i in range(ALONG)]
    for i in (0, ALONG):
        faces += [(CONCRETE, [out[k][i], out[k + 1][i], within[k + 1][i], within[k][i]]) for k in range(UPWARD)]
    return faces


def _mantle(sea):
    """The soft lips filling the gape: two swollen ridges and a dark slot between them, spotted."""
    rings = []
    for i in range(ALONG + 1):
        u = (2 * i / ALONG - 1) * .86
        back = _clam_point(u, 1.0, 1, True)
        half, z, x = back.y + .006, back.z, back.x
        section = ((-half, -.022), (-half * .72, .016), (-half * .30, .010), (0, -.014), (half * .30, .010), (half * .72, .016), (half, -.022),
                   (0, -.075))
        rings.append([V((x, y, z + h)) for y, h in section])

    mantle = S.loft("mantle", rings, lambda _i, j: NAVY if j in (2, 3) else "trailer_teal", on=S.BODY)
    n = len(rings[0])
    for i in range(ALONG):
        for j in (0, 1, 4, 5):
            if (min(i, ALONG - 1 - i) + j) % 3 == 0:                # round spots, cut into the faces (the caps are the first two)
                S.spot(mantle, 2 + i * n + j, "tile_blue", (.36, .36), (S.X, S.Y))
    sea.add(mantle)


def giant_clam(ident):
    sea = S.Sea(ident, .60)
    sea.centred = True
    _shell(sea, S.BODY, _clam_valve(1))
    _shell(sea, "front", _clam_valve(-1))
    _mantle(sea)
    return sea
