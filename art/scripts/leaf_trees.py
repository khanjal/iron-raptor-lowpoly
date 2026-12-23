"""Leafy trees of single leaves (leaf_lib.py), each with a low distant version. So far the style sample: a paper birch.

Run:  blender --python art/scripts/leaf_trees.py
Parts (metres, z up):
  trunk     one stem, 0.28 thick at the foot, root flare, forks at 4.4 into the leader (to 9.9) and a second stem (to 8.5)
  marks     eight level dashes and a dark chevron under each of the lower three branches, cut into the bark's faces
  branches  seven, from the stems, rising 45-55 degrees into the middle of a leaf mass
  lobes     seven lobes in four masses, 2.8 to 11 high, 5 wide: folded leaves shingled over a closed dark core
"""

import sys
from math import atan2, cos, pi, radians, sin, tan
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import leaf_lib as leaf

PIECES, piece = lib.registry()

WHITE, MARK, FOOT, TWIG = "paint_white", "black", "dark_brown", "bark"
CORE = "corn_green"                         # the second darkest leaf tone: a glimpse of a core reads as one more leaf
DARK = "leaf_dark"
TONES = ("corn_green", "corn_leaf", "grape_green")      # three close light greens; the last only on top
LEAVES = leaf.Foliage(length=0.64, width=0.46, leaves=4, tones=TONES, base=2.62, stems=None)
TUFTS = 114                                 # of four one-triangle leaves, as on the bushes (farm_bushes.sprig)
SIDES = 6
CORE_SIDES = 5

# where the two stems and the seven branches end, hidden in the lobes
ENDS = (
    (0.22, 0.05, 9.95), (-1.05, 0.30, 8.45), (1.25, -0.45, 8.05), (-0.15, -1.10, 6.95), (-1.50, -0.25, 5.95),
    (1.45, 0.45, 6.15), (0.00, 1.25, 5.00), (-0.90, -0.65, 3.62), (1.15, -0.45, 3.78),
)
# (x, y, z, rx, ry, rz) of a lobe with its leaves; neighbours overlap, and they stand in four masses
LOBES = (
    (0.05, 0.00, 9.55, 1.45, 1.40, 1.40),
    (-0.80, 0.10, 8.40, 1.50, 1.40, 1.10),
    (1.10, -0.30, 7.95, 1.45, 1.40, 1.10),
    (0.95, -0.20, 6.30, 1.60, 1.65, 1.20),
    (-1.00, 0.35, 5.55, 1.55, 1.70, 1.20),
    (-1.05, -0.60, 3.80, 1.30, 1.25, 0.95),
    (1.10, -0.45, 4.15, 1.30, 1.25, 1.00),
)
RISE = (48, 45, 55, 50, 50, 46, 52)         # degrees each branch climbs at, in the order of ENDS[2:]
CORE_SHARE = 0.45                           # a lobe's core against the lobe
CORE_UP = 0.14                              # raised by this share of the lobe's height
LOWEST = (5, 6)                             # the lobes seen closest: shorter leaves, and more tufts
SHORT = 0.45                                # m: their longest leaf
UNDER = 0.42                               # of a lobe's tufts hang on its lower side
DEEP = 6                                    # every so many tufts is in the core's dark green, to hide where it ends
TUFT_SHARES = (0.50, 0.85)                  # the tufts hang at all depths between these, so that no lobe is a ball

# stems: (z, x, y, radius), bottom first
TRUNK = ((0.0, 0.0, 0.0, 0.200), (0.2, 0.0, 0.0, 0.143), (0.45, 0.02, 0.0, 0.137), (1.7, 0.09, 0.02, 0.122),
         (3.5, 0.08, 0.02, 0.106), (4.4, 0.02, 0.0, 0.100))
LEADER = (TRUNK[-1], (6.3, 0.14, -0.04, 0.074), (8.1, 0.27, 0.0, 0.050), (9.9, 0.22, 0.05, 0.0))
SECOND = ((4.15, 0.0, 0.01, 0.075), (6.2, -0.55, 0.16, 0.060), (8.45, -1.05, 0.30, 0.0))
SECOND_SIDES = 4

# the dashes: {(band, face): height}; the trunk's bands 0 and 1 are the dark foot
TRUNK_DASHES = {(2, 0): 0.68, (2, 4): 0.98, (2, 2): 1.30, (2, 5): 1.55, (3, 0): 2.10, (3, 2): 2.65, (3, 4): 3.05,
                (4, 1): 3.68, (4, 3): 3.95, (4, 5): 4.20}
LEADER_DASHES = {(0, 1): 4.75, (0, 3): 5.35, (0, 5): 5.95}
# a four-cornered mark in a face: the triangles round it (0-3 the face's corners, 4-7 the mark's) and the mark's own
DASH_CUT = (((0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)), ((4, 5, 6), (4, 6, 7)))
CHEVRON_CUT = (((0, 1, 5), (0, 5, 4), (1, 6, 5), (1, 2, 6), (2, 7, 6), (2, 3, 7), (3, 4, 7), (3, 0, 4)), ((4, 5, 7), (5, 6, 7)))


def spine(path, z):
    """(x, y, radius) of a stem at height z."""
    for (z0, x0, y0, r0), (z1, x1, y1, r1) in zip(path, path[1:]):
        if z <= z1:
            k = max(0.0, (z - z0) / (z1 - z0))
            return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, r0 + (r1 - r0) * k
    return path[-1][1:]


def between(a, b, k):
    return leaf.plus(a, leaf.plus(b, a, -1.0), k)


def heading(start, end):
    return atan2(end[1] - start[1], end[0] - start[0])


def inlay(quad, skin, mark, spot, cut):
    """The quad (lower left, lower right, upper right, upper left) with a mark of four corners cut into it, ten triangles.
    `spot` gives the mark's corners as shares (across, up) of the quad; `cut` is how they are joined."""
    a, b, c, d = quad
    corners = list(quad) + [between(between(a, b, u), between(d, c, u), v) for u, v in spot]
    return [(colour, [corners[k] for k in tri]) for colour, part in zip((skin, mark), cut) for tri in part]


def dash(rng, at, low, high, across):
    """A short level dash at height `at` in a face from `low` to `high`, `across` metres wide."""
    half = min(0.49, rng.uniform(0.11, 0.18) / across / 2)
    v0 = (at - low) / (high - low)
    v1 = v0 + rng.uniform(0.028, 0.04) / (high - low)
    u = rng.uniform(min(half + 0.005, 0.5), max(0.995 - half, 0.5))
    return ((u - half, v0), (u + half, v0), (u + half * 0.9, v1), (u - half * 0.9, v1))


def scar(z, low, high):
    """A broad upside-down V under the branch at height z, in the band from low to high."""
    top = min(high - 0.02, max(low + 0.16, z - 0.03))
    foot, notch = (top - 0.15 - low) / (high - low), (top - 0.085 - low) / (high - low)
    return ((0.02, foot), (0.5, notch), (0.98, foot), (0.5, (top - low) / (high - low)))


def ring(at, z, sides, turn=0.0, jitter=None):
    x, y, radius = at
    out = []
    for k in range(sides):
        a = turn + 2 * pi * k / sides
        share, lift = jitter[k] if jitter else (1.0, 0.0)
        out.append((x + radius * share * cos(a), y + radius * share * sin(a), z + lift))
    return out


def trunk_rings():
    flare = ((1.22, 0.0), (0.86, 0.0)) * 3
    ragged = tuple((1.0, lift) for lift in (0.07, -0.06, 0.03, -0.08, 0.09, -0.02))
    shapes = {0: flare, 2: ragged}
    return [ring((x, y, r), z, SIDES, jitter=shapes.get(j)) for j, (z, x, y, r) in enumerate(TRUNK)]


def banded(rings, levels, marks, rng, dark_foot=0):
    """The faces between a stem's rings; `marks` is {(band, face): height of a dash, or (spot,) of a chevron}; the bands under
    `dark_foot` are dark."""
    out = []
    sides = len(rings[0])
    for j, (low, high) in enumerate(zip(rings, rings[1:])):
        for k in range(sides):
            m = (k + 1) % sides
            quad = (low[k], low[m], high[m], high[k])
            skin = WHITE if j >= dark_foot else (FOOT, MARK)[(k + j) % 2]
            mark = marks.get((j, k))
            if mark is None:
                out += [(skin, [quad[0], quad[1], quad[2]]), (skin, [quad[0], quad[2], quad[3]])]
            elif isinstance(mark, tuple):
                out += inlay(quad, skin, MARK, mark[0], CHEVRON_CUT)
            else:
                across = sum((quad[1][n] - quad[0][n]) ** 2 for n in range(3)) ** 0.5
                out += inlay(quad, skin, MARK, dash(rng, mark, levels[j], levels[j + 1], across), DASH_CUT)
    return out


def tip(rim, point, colour):
    return [(colour, [rim[k], rim[(k + 1) % len(rim)], point]) for k in range(len(rim))]


def limbs():
    """Each branch: (stem it grows from, start height, lobe)."""
    out = []
    for lobe, rise in zip(ENDS[2:], RISE):
        upper = LEADER if lobe[0] > -0.5 else SECOND
        z = lobe[2] - 1.0
        for _ in range(12):                         # the stems curve: settle on the height that gives the climb
            x, y, _ = spine(upper if z > 4.4 else TRUNK, z)
            flat = ((lobe[0] - x) ** 2 + (lobe[1] - y) ** 2) ** 0.5
            z = (z + lobe[2] - flat * tan(radians(rise))) / 2
        out.append((upper if z > 4.4 else TRUNK, z, lobe))
    return out


def branch(path, z, lobe):
    """A three-sided branch from inside its stem into the middle of a lobe, sagging a little on the way."""
    x, y, r = spine(path, z)
    start, end = (x, y, z), lobe[:3]
    middle = leaf.plus(between(start, end, 0.55), (0.0, 0.0, -1.0), 0.10)
    thick = min(r * 0.8, 0.062)
    turn = heading(start, end)
    rings = [ring((x, y, thick), z, 3, turn), ring((middle[0], middle[1], thick * 0.58), middle[2], 3, turn)]
    faces = [(TWIG, [rings[0][0], rings[0][2], rings[0][1]])]
    for k in range(3):
        m = (k + 1) % 3
        faces += [(TWIG, [rings[0][k], rings[0][m], rings[1][m]]), (TWIG, [rings[0][k], rings[1][m], rings[1][k]])]
    return faces + tip(rings[1], end, TWIG)


def scars(path, sides):
    """{(band, face): (spot,)} under the lowest three branches, for those that leave this stem."""
    levels = [step[0] for step in path]
    out = {}
    for source, z, end in sorted(limbs(), key=lambda limb: limb[1])[:3]:
        if source is not path:
            continue
        band = next(j for j in range(len(levels) - 1) if z - 0.10 <= levels[j + 1])
        angle = heading(spine(path, z), end) % (2 * pi)
        out[band, int(angle / (2 * pi) * sides) % sides] = (scar(z, levels[band], levels[band + 1]),)
    return out


def stem(path, rings, sides, dashes, rng, dark_foot=0):
    marks = {**dashes, **scars(path, sides)}
    return banded(rings, [step[0] for step in path], marks, rng, dark_foot)


def wood(rng):
    rings = trunk_rings()
    faces = stem(TRUNK, rings, SIDES, TRUNK_DASHES, rng, dark_foot=2)

    upper = [rings[-1]] + [ring((x, y, r), z, SIDES) for z, x, y, r in LEADER[1:-1]]
    faces += stem(LEADER, upper, SIDES, LEADER_DASHES, rng)
    faces += tip(upper[-1], (LEADER[-1][1], LEADER[-1][2], LEADER[-1][0]), TWIG)

    other = [ring((x, y, r), z, SECOND_SIDES) for z, x, y, r in SECOND[:-1]]
    faces += stem(SECOND, other, SECOND_SIDES, {}, rng)
    faces += tip(other[-1], (SECOND[-1][1], SECOND[-1][2], SECOND[-1][0]), TWIG)

    for path, z, end in limbs():
        faces += branch(path, z, end)
    return faces


def core(lobe, rng):
    """The closed dark heart of a lobe, unseen but for its shade: two uneven rings of five and a point above and below."""
    cx, cy, cz, rx, ry, rz = lobe
    cz += rz * CORE_UP
    turn = rng.uniform(0, pi)
    rings = []
    for j, up in enumerate((-0.42, 0.40)):
        points = []
        for k in range(CORE_SIDES):
            a = turn + 2 * pi * (k + 0.5 * j) / CORE_SIDES
            r = CORE_SHARE * rng.uniform(0.9, 1.1) * (1.15 if (k + j) % 2 else 0.8)    # uneven: no outline of its own
            points.append(leaf.kept((cx + rx * r * cos(a), cy + ry * r * sin(a),
                                     cz + rz * CORE_SHARE * (up + rng.uniform(-0.18, 0.18))), LEAVES))
        rings.append(points)
    low, high = rings
    faces = tip(high, (cx + rng.uniform(-0.2, 0.2), cy + rng.uniform(-0.2, 0.2), cz + rz * CORE_SHARE), CORE)
    under = leaf.kept((cx, cy, cz - rz * CORE_SHARE * 0.8), LEAVES)
    for k in range(CORE_SIDES):
        m = (k + 1) % CORE_SIDES
        faces += [(CORE, [low[m], low[k], under]), (CORE, [low[k], low[m], high[k]]), (CORE, [low[m], high[m], high[k]])]
    return faces


def tone_at(z, up, rng):
    """The leaves' green: darker low and underneath, the brightest only on top."""
    share = 0.5 * (z - 3.0) / 8.0 + 0.45 * up + rng.uniform(0.0, 0.3)
    if share > 0.66 and up > 0.35:
        return 2
    return int(share > 0.22)


def hung(spot, rng, deep=False):
    """A tuft as on the bushes: four broad one-triangle leaves round a twig's end, lying over the lobe and hanging a little."""
    at, out, lobe = spot
    first = leaf.unit(leaf.cross(out, (0.0, 0.0, 1.0)))
    second = leaf.cross(out, first)
    if out[2] < -0.2:                               # the lower side: the darker greens
        colour = DARK if deep else CORE
    else:
        colour = DARK if deep else TONES[tone_at(at[2], out[2], rng)]
    phase = rng.uniform(0, 2 * pi)
    droop = 1.0 - abs(out[2])
    longest = SHORT if lobe in LOWEST else LEAVES.length
    faces = []
    for j in range(LEAVES.leaves):
        angle = phase + 2 * pi * j / LEAVES.leaves + rng.uniform(-0.3, 0.3)
        flat = leaf.plus(leaf.plus((0.0, 0.0, 0.0), first, cos(angle)), second, sin(angle))
        way = leaf.unit(leaf.plus(leaf.plus(flat, out, rng.uniform(-0.1, 0.5)), (0.0, 0.0, -1.0), droop * rng.uniform(0.2, 0.7)))
        side = leaf.unit(leaf.cross(out, way))
        long = longest * rng.uniform(0.85, 1.0)
        wide = long * LEAVES.width / LEAVES.length * rng.uniform(0.9, 1.1)
        start = leaf.plus(leaf.plus(at, out, 0.012 * j - 0.03 + rng.uniform(-0.1, 0.1)), way, -0.1)    # roots crossing, none flush
        stalk = leaf.plus(start, way, long * 0.14)
        corners = (leaf.plus(start, way, long), leaf.plus(stalk, side, wide * 0.55), leaf.plus(stalk, side, -wide * 0.55))
        faces.append((colour, [leaf.kept(q, LEAVES) for q in corners]))
    return faces


def tufts_of():
    """How many tufts each lobe gets: by its size, the two lowest more for their shorter leaves."""
    weights = [(lobe[3] * lobe[4] * lobe[5]) ** (2 / 3) * (1.5 if i in LOWEST else 1.0) for i, lobe in enumerate(LOBES)]
    shares = [TUFTS * w / sum(weights) for w in weights]
    out = [int(v) for v in shares]
    for i in sorted(range(len(out)), key=lambda i: out[i] - shares[i])[:TUFTS - sum(out)]:
        out[i] += 1
    return out


def spread(index, number, low, high, rng):
    """`number` places on a lobe between the heights `low` and `high` of its ball (-1 to 1), none inside another lobe's core."""
    lobe = LOBES[index]
    hearts = [other[:3] + tuple(r * CORE_SHARE for r in other[3:]) for i, other in enumerate(LOBES) if i != index]
    found, count = [], number
    while len(found) < number:
        found = []
        for k in range(count):
            z = low + (high - low) * (k + 0.5) / count
            a, flat = k * leaf.GOLDEN + index, (1 - z * z) ** 0.5
            way = (cos(a) * flat, sin(a) * flat, z)
            deep = TUFT_SHARES[0] + (TUFT_SHARES[1] - TUFT_SHARES[0]) * ((k * 0.618 + 0.3) % 1.0)
            point = tuple(lobe[n] + way[n] * lobe[n + 3] * deep for n in range(3))
            if not any(leaf.inside(point, heart) for heart in hearts):
                found.append((leaf.kept(point, LEAVES), leaf.unit(tuple(way[n] / lobe[n + 3] for n in range(3))), index))
        count += 1
    for _ in range(len(found) - number):
        found.pop(rng.randrange(len(found)))
    return found


def places():
    """`TUFTS` places round the lobes at uneven depths, a third of each lobe's on its lower side."""
    rng = Random(11)
    out = []
    for index, number in enumerate(tufts_of()):
        under = round(number * UNDER)
        out += spread(index, under, -1.0, -0.25, rng) + spread(index, number - under, -0.25, 0.96, rng)
    return out


def near_faces(seed=7):
    rng = Random(seed)
    faces = wood(rng)
    for lobe in LOBES:
        faces += core(lobe, rng)
    for n, spot in enumerate(places()):
        faces += hung(spot, rng, n % DEEP == 0)
    return faces


# ---- the distant version -------------------------------------------------------------------------------------------------------------

FAR_SIZE = 1.2                              # how far a distant body reaches against most of its lobe's leaves
FAR_DROP = 0.34                             # how far past the middle each cone's ring sits, against the lobe's height
FAR_LIGHT = 1.18                             # how far up the four greens its faces are taken
FAR_SIDES = (5, 5, 5, 5, 5, 4, 4)           # of each lobe's two cones
# each distant body against its lobe, fitted to the near tree's outline: (raised by, wider by, taller by)
FAR_FIT = ((-0.20, 1.00, 1.16), (-0.20, 1.10, 1.36), (0.12, 1.20, 1.36), (-0.12, 0.94, 1.16), (-0.20, 1.16, 1.06), (0.00, 1.16, 0.86),
           (0.12, 0.90, 1.04))
# leaf tents standing out of the outline, for the richer version: (lobe, degrees round it, share of its height)
TENTS = ((0, 20, 0.7), (1, 190, 0.3), (2, 340, 0.4), (3, 10, -0.3), (4, 160, -0.5))


def far_trunk():
    """A dark foot, one white point to the top, and the second stem: 12 triangles."""
    foot = ring((0.0, 0.0, 0.17), 0.0, 3, pi / 2)
    edge = ring((0.02, 0.0, 0.14), 0.45, 3, pi / 2)
    faces = []
    for k in range(3):
        m = (k + 1) % 3
        faces += [(FOOT, [foot[k], foot[m], edge[m]]), (FOOT, [foot[k], edge[m], edge[k]])]
    faces += tip(edge, (LEADER[2][1], LEADER[2][2], 9.3), WHITE)
    x, y, _ = spine(TRUNK, 4.2)
    return faces + tip(ring((x, y, 0.085), 4.2, 3, pi), (SECOND[-1][1], SECOND[-1][2], SECOND[-1][0]), WHITE)


def reach_of(values, share):
    """The value that `share` of them stay within."""
    ranked = sorted(values)
    return ranked[min(len(ranked) - 1, int(share * len(ranked)))]


def out_to(lobe, cloud, angle):
    """How far the near leaves of a lobe reach from its middle towards `angle`: (most of them, the furthest)."""
    cx, cy = lobe[:2]
    ahead = [((q[0] - cx) * cos(angle) + (q[1] - cy) * sin(angle), (q[0] - cx) ** 2 + (q[1] - cy) ** 2) for q in cloud]
    far = [along for along, flat in ahead if along > 0.8 * flat ** 0.5]
    return reach_of(far, 0.9), max(far)


def tone(value):
    return ((DARK,) + TONES)[max(0, min(3, int(value + 0.5)))]


def cone(lobe, cloud, sides, turn, side, fit, rng):
    """Half a body: a shallow cone up (side 1) or down (-1) from a ring of its own that reaches a little past the middle."""
    up, wide, tall = fit
    cx, cy, cz = lobe[0], lobe[1], lobe[2] + up
    heights = [q[2] for q in cloud]
    end = reach_of(heights, 0.97 if side > 0 else 0.03)
    end = max(min(cz + (end - cz) * tall * rng.uniform(0.93, 1.0), max(heights)), min(heights))
    rim = []
    for k in range(sides):
        a = turn + 2 * pi * k / sides
        most, furthest = out_to(lobe, cloud, a)
        far = min(most * FAR_SIZE * wide * rng.uniform(0.9, 1.1), furthest)
        level = cz - side * lobe[5] * FAR_DROP * rng.uniform(0.85, 1.15)
        rim.append(leaf.kept((cx + far * cos(a), cy + far * sin(a), level), LEAVES))
    point = leaf.kept((cx, cy, end), LEAVES)
    faces = []
    for k in range(sides):
        pair = [rim[k], rim[(k + 1) % sides]][::side]
        step = (0, 1, -1, 0, 1)[k % 5]                  # no two neighbours alike
        value = FAR_LIGHT + 0.55 * side + 0.75 * step + 0.3 * (lobe[2] - 7.0) / 4.0
        faces.append((tone(value), pair + [point]))
    return faces


def body(lobe, cloud, sides, fit, rng):
    """A lobe from afar: two cones whose rings are turned against each other, so that the edge is round and not one plane."""
    turn = rng.uniform(0, 2 * pi)
    return cone(lobe, cloud, sides, turn, 1, fit, rng) + cone(lobe, cloud, sides, turn + pi / sides, -1, fit, rng)


def tent(lobe, cloud, degrees, high):
    """Three leaves' worth of triangles on the edge of a body, their point standing out to where the near leaves end."""
    a = radians(degrees)
    most, furthest = out_to(lobe, cloud, a)
    centre = lobe[:3]
    z = lobe[2] + high * lobe[5] * 0.7
    point = (centre[0] + furthest * cos(a), centre[1] + furthest * sin(a), z + 0.15)
    base = [(centre[0] + most * 0.55 * cos(a + turn), centre[1] + most * 0.55 * sin(a + turn), z + rise)
            for turn, rise in ((-0.55, -0.2), (0.55, -0.2), (0.0, 0.42))]
    greens = (tone(1.0), tone(2.0), tone(2.6 if high > 0 else 0.4))
    return [(greens[k], [leaf.kept(q, LEAVES) for q in (base[k], base[(k + 1) % 3], point)]) for k in range(3)]


def clouds():
    """The near leaves' corners, lobe by lobe."""
    out = [[] for _ in LOBES]
    rng = Random(7)
    for spot in places():
        for _, corners in hung(spot, rng):
            out[spot[2]] += corners
    return out


def far_faces(seed=13, tents=False):
    faces = far_trunk()
    leaves = clouds()
    for n, (lobe, cloud, sides, fit) in enumerate(zip(LOBES, leaves, FAR_SIDES, FAR_FIT)):
        faces += body(lobe, cloud, sides, fit, Random(seed + n))
    if tents:
        for index, degrees, high in TENTS:
            faces += tent(LOBES[index], leaves[index], degrees, high)
    return faces


def made(name, faces):
    p = lib.Prop(name)
    leaf.add(p, faces)
    leaf.double_sided(p)
    return p


@piece("Birch_01")
def birch():
    return made("NT_Birch_01", near_faces())


@piece("BirchFar_01")
def birch_far():
    return made("NT_BirchFar_01", far_faces())


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
