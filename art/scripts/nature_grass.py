"""Grass: nine kinds, each as three single tufts and patches 0.5, 1 and 2 m across, and six strips (docs/assets/briefs/nature-ground.md).

Run:  blender --python art/scripts/nature_grass.py
One row of `KINDS` describes a kind; the builders make every model from it: pointed single blades (straight spikes and bent ones,
widest at the foot) in uneven clumps of 3 to 14, and seed heads on stems. Blades and stems go below z = 0 (tufts to 5 cm, patches of 0.5 and 1 m to 8 cm, of 2 m
and strips to 12 cm); heads are on the tips of their stems. A dense patch stands in one low mat of short grass.
"""

from collections import namedtuple
from math import atan2, cos, pi, radians, sin, sqrt
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import scatter_lib as sc
from fresh_lib import Prop
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

GREEN, DEEP, LIGHT = "grass", "leaf_dark", "corn_leaf"
STRAW, HAY, TAN, BROWN = "straw", "hay", "tan", "fabric_brown"
WIND = 0.0                                  # azimuth the wind blows to: +x
TUFT_DEPTH = 0.05
FOOT_SIDES, FOOT_STUBS = 7, 6               # of the dead mound under a tussock
FOOT_DARK, FOOT_DULL, FOOT_STRAW = "dark_brown", "wood_dark", "tan_uniform"
LAWN, MEDIUM, MEADOW, DRY, WIND_BENT = "Lawn", "Medium", "Meadow", "Dry", "Wind"
TUSSOCK, SEED, WHEAT, MARSH = "Tussock", "Seed", "Wheat", "Marsh"
SPIKE, PANICLE, EAR, BEADS = "spike", "panicle", "ear", "beads"              # seed heads

PIECES, piece = lib.registry()

# lo, hi: height; width: of a blade's foot, in a tuft and in a 2 m patch; lean: of a clump's middle and rim blades (degrees); bend:
# how far a bent blade's tip part turns from its lower part (at most 40); head: seed head; under: how high the blades stand
# against the stems
Kind = namedtuple("Kind", "name lo hi width lean bend colours head under")

SOFT = (GREEN, LIGHT, DEEP)
GOLD = (HAY, STRAW, TAN)
KINDS = (
    Kind(LAWN, 0.06, 0.09, (0.015, 0.018), (5, 20), (10, 25), (GREEN, LIGHT, DEEP), None, 1.0),
    Kind(MEDIUM, 0.18, 0.28, (0.023, 0.028), (6, 36), (25, 40), SOFT, None, 1.0),
    Kind(MEADOW, 0.45, 0.7, (0.021, 0.026), (4, 22), (20, 40), SOFT, SPIKE, 0.82),
    Kind(DRY, 0.25, 0.4, (0.016, 0.02), (8, 38), (30, 40), GOLD, None, 1.0),
    Kind(WIND_BENT, 0.3, 0.45, (0.021, 0.026), (24, 40), (30, 40), (GREEN, LIGHT, DEEP), None, 1.0),
    Kind(TUSSOCK, 0.35, 0.5, (0.02, 0.024), (4, 20), (35, 40), (GREEN, DEEP, LIGHT), None, 1.0),
    Kind(SEED, 0.5, 0.8, (0.018, 0.022), (6, 34), (25, 40), SOFT, PANICLE, 0.45),
    Kind(WHEAT, 0.6, 0.8, (0.016, 0.02), (4, 20), (20, 40), GOLD, EAR, 0.65),
    Kind(MARSH, 0.6, 0.9, (0.022, 0.026), (3, 18), (20, 40), (DEEP, GREEN, DEEP), BEADS, 0.95),
)
BY_NAME = {kind.name: kind for kind in KINDS}
SPIKE_TRIS, BENT_TRIS, CLUMP = 4, 10, 6
MOWN, MOWN_LEAN = 0.075, radians(50)        # a lawn's cutting height; flatter than this a blade could not reach it
MARSH_BROAD = 2.3                           # a sedge's blade against the tall grass's
WIND_PATCH_BENT, WIND_CLUMP = 0.3, 5.5      # wind-bent patches: smaller clumps, so twice as many of them
PATCH_BENT = 0.1                            # share of a patch's blades that are bent; the rest are spikes

# a tuft: triangles, spread of the fan, height, radius of a clump's foot, clumps, extra lean to +x, seed stems
Tuft = namedtuple("Tuft", "tris spread height root clumps extra stems")
TUFTS = (Tuft(150, 0.7, 1.0, 0.03, 2, 0, 2),        # narrow and upright
         Tuft(150, 1.5, 0.85, 0.048, 3, 0, 2),      # wide, spreading
         Tuft(96, 1.0, 0.76, 0.028, 1, 16, 1))      # young, leaning


# ---- blades and clumps -------------------------------------------------------------------------------------------------------------

def tris(shells):
    return sum(len(loop) - 2 for shell in shells for loop, _ in shell.faces)


def budgeted(shells):
    """The triangles that count towards a model's number of blades: what a mown or folded shape or a tussock's foot costs on top
    of plain spikes and bent blades is not paid for with fewer blades."""
    return tris(shells) - sum(getattr(shell, "over", 0) for shell in shells)


def bent_share(kind, share):
    """A mown lawn has no bent blades."""
    return 0.0 if kind.name == LAWN else share


def rooted(points, depth):
    """For a blade through `points`: its direction at the foot, the side across it, the face's normal, the point at -`depth`
    under the foot, and how much of the foot-to-tip length is below ground."""
    way = (points[1] - points[0]).normalized()
    across = way.cross(sc.UP)
    across = across.normalized() if across.length > 1e-6 else Vector((1, 0, 0))
    drop = (depth + points[0].z) / way.z
    reach = sum((b - a).length for a, b in zip(points, points[1:]))
    return way, across, across.cross(way), points[0] - way * drop, drop / max(reach, 1e-6)


def cut_blade(foot, azimuth, lean, width, depth, colour, rng):
    """A mown blade: a straight strip that ends in a slanted cut half as wide as its foot, every end near one height. Four
    triangles, like a spike."""
    top = MOWN * rng.uniform(0.91, 1.09)
    points = sc.path_points(foot, azimuth, [min(lean, MOWN_LEAN)], [1.0], top)
    _, across, out, root, below = rooted(points, depth)
    wide, tip, thick = width * (1 + 0.5 * below), points[-1], width * 0.3
    shell = nat.Shell()
    slant = sc.UP * rng.uniform(-0.04, 0.04) * MOWN
    for point in (root - across * wide / 2, root + across * wide / 2 + out * thick * 1.4,
                  tip - across * width / 4 + out * thick + slant, tip + across * width / 4 - out * thick * 0.3 - slant):
        shell.vert(point)
    for loop in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)):
        shell.face(loop, colour)
    for index in (0, 1):
        shell.verts[index].z = -depth
    return shell


def folded_blade(points, width, depth, colour):
    """A blade folded along its middle, a V in section: a spike of 6 triangles, or bent with 14."""
    way, across, _, root, below = rooted(points, depth)

    def ring(centre, along, size):
        side = (across - along * across.dot(along)).normalized()
        out = side.cross(along)
        section = (side * -0.5 + out * 0.3, out * -0.24, side * 0.5 + out * 0.3, out * -0.04)
        return [shell.vert(centre + offset * size) for offset in section]
    shell = nat.Shell()
    rows = [ring(root, way, width * (1 + below))]
    for i in rows[0]:
        shell.verts[i].z = -depth
    for i in range(1, len(points) - 1):
        through = ((points[i + 1] - points[i]).normalized() + (points[i] - points[i - 1]).normalized()).normalized()
        rows.append(ring(points[i], through, width * 0.85))
    tip = shell.vert(points[-1])
    shell.face(rows[0], colour)
    for low, high in zip(rows, rows[1:]):
        for k in range(4):
            shell.face((low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]), colour)
    for k in range(4):
        shell.face((rows[-1][k], rows[-1][(k + 1) % 4], tip), colour)
    shell.over = 4 * len(points) - 6
    return shell


def one_blade(kind, foot, azimuth, lean, height, width, bent, depth, colour, rng):
    """A spike, or a blade whose tip part turns gently outward; mown on a lawn, broad and folded in a marsh."""
    if kind.name == LAWN:
        return cut_blade(foot, azimuth, lean, width * rng.uniform(0.9, 1.1), depth, colour, rng)
    if bent:
        thetas, shares = [lean, lean + radians(rng.uniform(*kind.bend))], [0.52, 0.48]
    else:
        thetas, shares = [lean], [1.0]
    points = sc.path_points(foot, azimuth, thetas, shares, max(height, foot.z + 0.03))
    wide = width * rng.uniform(0.9, 1.1)
    if kind.name == MARSH:
        return folded_blade(points, wide * MARSH_BROAD, depth, colour)
    return sc.blade(points, wide, depth, colour)


def clump(kind, centre, flags, radius, height, width, depth, rng, spread=1.0, extra=0.0, aim=None):
    """An irregular tuft: feet scattered over a circle of `radius`, each blade leaning away from the middle, taller there; one for
    each of `flags` (True: bent). The clump leans to one green."""
    out = []
    turn = rng.uniform(0, 2 * pi)
    main = rng.choice(kind.colours)
    for k, bent in enumerate(flags):
        share = min(1.0, sqrt((k + 0.5) / len(flags)) * rng.uniform(0.6, 1.3))
        angle = turn + k * sc.GOLDEN + rng.uniform(-0.7, 0.7)
        step = sc.bearing(angle) * radius * share
        if kind.name == WIND_BENT:          # feet drawn out along the wind
            step = Vector((step.x * 1.8, step.y * 0.7, 0))
        foot = Vector(centre) + step
        low, high = kind.lean
        lean = radians(low + (high - low) * share * rng.uniform(0.6, 1.4)) * spread
        lean = min(lean, sc.MAX_LEAN)
        if kind.name == WIND_BENT:
            azimuth = WIND + radians(rng.uniform(-12, 12))
        else:
            away = angle + rng.uniform(-0.5, 0.5)
            azimuth, lean = sc.tilt(((aim(away) if aim else away, lean), (WIND, radians(extra) + radians(4))))
        tall = height * (1.0 if k == 0 else (1 - 0.35 * share) * rng.uniform(0.72, 1.12))
        colour = main if rng.random() < 0.7 else rng.choice(kind.colours)
        out.append(one_blade(kind, foot, azimuth, lean, min(tall, height), width, bent, depth, colour, rng))
    return out


def mixed(total, share, rng):
    """True and False for bent blades and spikes, `share` of them bent, shuffled, filling `total` triangles."""
    cost = BENT_TRIS * share + SPIKE_TRIS * (1 - share)
    count = max(0, int(total / cost))
    bent = min(count, int(round(count * share)))
    while bent * BENT_TRIS + (count - bent) * SPIKE_TRIS > total:
        count -= 1
        bent = min(bent, count)
    flags = [True] * bent + [False] * (count - bent)
    rng.shuffle(flags)
    return flags


def shared_out(flags, weights, least=3, most=14):
    """The blades shared among clumps in proportion to `weights`, each between `least` and `most`."""
    whole = sum(weights)
    sizes = [max(least, min(most, int(round(len(flags) * w / whole)))) for w in weights]
    order = sorted(range(len(sizes)), key=lambda i: weights[i])
    k = 0
    while sum(sizes) != len(flags) and k < 40 * len(sizes):
        i = order[k % len(order)]
        if sum(sizes) > len(flags):
            sizes[i] -= sizes[i] > least
        else:
            sizes[i] += sizes[i] < most
        k += 1
    out, at = [], 0
    for size in sizes:
        out.append(flags[at:at + size])
        at += size
    return out


def shift(shells, axis, move):
    for shell in shells:
        for v in shell.verts:
            v[axis] += move


def spread_out(groups, wanted):
    """Move whole clumps outwards (or in) from the middle until their footprint at the ground is `wanted` (x, y; None: as it is).
    `groups` is [(centre, shells)]."""
    centres = [Vector((c.x, c.y, 0)) for c, _ in groups]
    for _ in range(3):
        for axis, size in enumerate(wanted):
            low = [v[axis] for _, shells in groups for shell in shells for v in shell.verts if v.z < 0.05]
            span = max(c[axis] for c in centres) - min(c[axis] for c in centres)
            if size is None or span < 1e-3:
                continue
            grow = max(0.3, 1 + (size - (max(low) - min(low))) / span)
            middle = (max(low) + min(low)) / 2
            for centre, (_, shells) in zip(centres, groups):
                move = (centre[axis] - middle) * (grow - 1) - middle
                centre[axis] += move
                shift(shells, axis, move)
    return [shell for _, shells in groups for shell in shells]


# ---- seed heads --------------------------------------------------------------------------------------------------------------------

def stem(kind, foot, azimuth, thetas, shares, height, width, depth):
    """A seed stem: the solid and the line its head sits on."""
    colour = {EAR: STRAW, PANICLE: LIGHT}.get(kind.head, GREEN)
    points = sc.path_points(foot, azimuth, thetas, shares, height)
    way = (points[1] - points[0]).normalized()
    across = way.cross(sc.UP)
    across = across.normalized() if across.length > 1e-6 else Vector((1, 0, 0))
    out = across.cross(way)
    # the middle of the stem's section (not its flat face, where the points lie), so that a head on it touches it
    middle = [pt + out * width * 0.29 * (1 - 0.12 * i) for i, pt in enumerate(points[:-1])] + [points[-1]]
    return sc.blade(points, width, depth, colour, keel=0.87, taper=0.12), sc.Line(middle)


def spike(line, size, rng):
    """A slim head on the tip of a meadow stem."""
    low, tip = line.at(0.88), line.at(1.0)
    way = (tip - low).normalized()
    return [sc.spindle(low, tip + way * 0.07 * size, 0.0085 * size, rng.choice((HAY, TAN)), sides=4)]


def panicle(line, size, rng):
    """A loose head on the top third of a stem: drops to the left, the right and the front in turn, at differing heights."""
    out = []
    colour = rng.choice((HAY, BROWN, HAY))     # two seed colours: with the blades that is five paint parts
    turn = rng.uniform(0, 2 * pi)
    for k in range(6):
        at = line.at(0.68 + 0.052 * k + rng.uniform(-0.012, 0.012))
        side = sc.bearing(turn + (0.0, pi, pi / 2)[k % 3] + rng.uniform(-0.3, 0.3))
        drop = (side * rng.uniform(0.7, 1.0) - sc.UP * rng.uniform(0.35, 0.8)).normalized()
        out.append(sc.spindle(at, at + drop * 0.06 * size * rng.uniform(0.8, 1.2), 0.0095 * size, colour, waists=(0.68,)))
    return out


def ear(line, size, rng):
    """An upright ear of wild wheat with three bristles."""
    low, tip = line.at(0.86), line.at(1.0)
    way = (tip - low).normalized()
    top = low + way * 0.11 * size
    colour = rng.choice((HAY, STRAW))
    out = [sc.spindle(low, top, 0.0125 * size, colour, sides=4, waists=(0.25, 0.68))]
    side = way.cross(Vector((0, 1, 0))).normalized()
    for k in (-1, 0, 1):
        base = low.lerp(top, 0.68 + 0.06 * (k == 0))
        lean = (way + side * k * 0.34 + Vector((0, 0.12 * (k == 0), 0))).normalized()
        out.append(sc.needle(base, base + lean * (0.085 - 0.01 * abs(k)) * size, 0.007 * size, TAN if colour == HAY else HAY))
    return out


def beads(line, size, rng):
    """A tight cluster of brown beads on the stem of a sedge."""
    out = []
    turn = rng.uniform(0, 2 * pi)
    for k in range(3):
        at = line.at(0.8 + 0.035 * k)
        way = (sc.bearing(turn + k * 2.1) * 0.55 - sc.UP * (0.35 - 0.3 * k)).normalized()
        out.append(sc.spindle(at - way * 0.006, at + way * 0.036 * size, 0.015 * size, BROWN, waists=(0.55,)))
    return out


HEADS = {SPIKE: spike, PANICLE: panicle, EAR: ear, BEADS: beads}


def head_stem(kind, foot, out, height, size, depth, rng):
    """One stem, at least 5 mm thick, with its seed head, the whole reaching about `height`."""
    azimuth, lean = out, radians(rng.uniform(4, 18))
    if kind.name == WIND_BENT:
        azimuth = WIND
    width = 0.0065 * max(1.0, size)
    shares = [0.4, 0.34, 0.26]
    if kind.head == PANICLE:
        thetas, top = [lean, lean + radians(14), lean + radians(rng.uniform(40, 55))], height
    else:
        droop = radians(10 if kind.head == SPIKE else 2)
        thetas = [lean * 0.7, lean * 0.7 + droop / 2, lean * 0.7 + droop]
        top = height * {EAR: 0.89, SPIKE: 0.93}.get(kind.head, 0.92)
    solid, line = stem(kind, foot, azimuth, thetas, shares, top, width, depth)
    return [solid] + HEADS[kind.head](line, size, rng)


# ---- tussocks ----------------------------------------------------------------------------------------------------------------------

def dead_foot(centre, radius, rng):
    """The raised foot of a tussock: a low ragged mound of dead leaf bases, 4 to 8 cm high, with short dead stubs sticking up and
    out of it all round."""
    mound = nat.Shell()
    height = min(0.075, max(0.06, radius * 1.5))
    reach = radius * 1.7
    turn = rng.uniform(0, 2 * pi)
    rim = []
    for k in range(FOOT_SIDES):
        angle = turn + 2 * pi * (k + rng.uniform(-0.25, 0.25)) / FOOT_SIDES
        out = reach * (rng.uniform(0.9, 1.15) if k % 2 else rng.uniform(0.6, 0.8))
        up = height * rng.uniform(0.35, 0.75) if k % 2 else -0.02
        rim.append(mound.vert(centre + sc.bearing(angle) * out + Vector((0, 0, up))))
    crown = mound.vert(centre + Vector((0, 0, height)))
    mound.face(rim, FOOT_DARK)
    for k in range(FOOT_SIDES):
        mound.face((rim[k], rim[(k + 1) % FOOT_SIDES], crown), FOOT_DULL if k % 2 else FOOT_DARK)
    stubs = []
    for k in range(FOOT_STUBS):
        way = sc.bearing(turn + 2 * pi * (k + rng.uniform(-0.3, 0.3)) / FOOT_STUBS)
        base = centre + way * reach * 0.3 + Vector((0, 0, height * 0.25))
        tip = centre + way * reach * rng.uniform(1.15, 1.6) + Vector((0, 0, height * rng.uniform(1.1, 1.9)))
        stubs.append(sc.needle(base, tip, 0.022, FOOT_STRAW))
    for shell in [mound, *stubs]:
        shell.over = tris([shell])
    return [mound, *stubs]


def tussock(kind, centre, height, radius, upright, between, arching, width, depth, rng):
    """A fountain: upright spikes in the middle, half-height spikes leaning a little round them and wide bent blades arching out in
    an uneven ring."""
    out = []
    turn = rng.uniform(0, 2 * pi)
    centre = Vector(centre)
    for k in range(upright):
        angle = turn + k * sc.GOLDEN
        share = sqrt((k + 0.5) / upright)
        foot = centre + sc.bearing(angle) * radius * 0.65 * share
        tall = height * (1.0 if k == 0 else rng.uniform(0.6, 0.98))
        lean = radians(rng.uniform(*kind.lean)) + radians(10) * share
        out.append(one_blade(kind, foot, angle, lean, tall, width, False, depth, rng.choice(kind.colours), rng))
    for k in range(between):
        angle = turn + (k + rng.uniform(-0.3, 0.3)) * 2 * pi / between + 0.4
        foot = centre + sc.bearing(angle) * radius * 0.8
        out.append(one_blade(kind, foot, angle, radians(rng.uniform(15, 35)), height * rng.uniform(0.4, 0.6), width, False, depth,
                             rng.choice(kind.colours), rng))
    for k in range(arching):
        angle = turn + (k + rng.uniform(-0.35, 0.35)) * 2 * pi / arching
        foot = centre + sc.bearing(angle) * radius * rng.uniform(0.6, 1.1)
        lean = radians(rng.uniform(30, 50))
        points = sc.path_points(foot, angle, [lean, radians(rng.uniform(60, 95))], [0.55, 0.45],
                                height * 0.62 * rng.uniform(0.75, 1.25))
        out.append(sc.blade(points, width * 1.1, depth, rng.choice(kind.colours)))
    seed = int(centre.x * 1000) * 7919 + int(centre.y * 1000) * 31 + upright       # its own, so the blades stay as they were
    return out + dead_foot(centre, radius, Random(seed))


# ---- tufts -------------------------------------------------------------------------------------------------------------------------

def tuft_shells(kind, variant, seed):
    tuft = TUFTS[variant]
    rng = Random(seed)
    height = kind.hi * tuft.height * 0.97
    width = kind.width[0]
    if kind.name == TUSSOCK:
        upright, between, arching = (14, 5, 7) if variant < 2 else (9, 3, 5)
        return tussock(kind, (0, 0, 0), height, (0.04, 0.055, 0.035)[variant], upright, between, arching, width, TUFT_DEPTH, rng)
    shells = []
    for k in range(tuft.stems if kind.head else 0):
        angle = seed + k * 2.6 + rng.uniform(-0.4, 0.4)
        tall = height * (1.0 if k == 0 else rng.uniform(0.8, 0.93))
        size = 1.1 if variant < 2 else 0.9
        shells += head_stem(kind, sc.bearing(angle) * tuft.root * 0.6, angle, tall, size, TUFT_DEPTH, rng)
    share = 1.0 if kind.name == WIND_BENT else 0.5
    flags = mixed(tuft.tris - budgeted(shells), bent_share(kind, share), rng)
    count = max(1, min(tuft.clumps, len(flags) // 4))
    for k in range(count):
        part = flags[k * len(flags) // count:(k + 1) * len(flags) // count]
        angle = seed + k * 2 * pi / count
        centre = sc.bearing(angle) * (tuft.root * 0.8 if count > 1 else 0.0)
        tall = height * kind.under * (1.0 if k == 0 else 0.82)
        shells += clump(kind, centre, part, tuft.root, tall, width, TUFT_DEPTH, rng, spread=tuft.spread, extra=tuft.extra)
    return shells


# ---- patches -----------------------------------------------------------------------------------------------------------------------

# root depth, triangles, share of the way from a tuft's blade width to a 2 m patch's, how much taller, seed stems, tussocks
Patch = namedtuple("Patch", "depth tris wider taller stems tussocks")
PATCHES = {0.5: Patch(0.08, 520, 0.0, 1.0, 3, 3), 1.0: Patch(0.08, 700, 0.5, 1.05, 4, 4), 2.0: Patch(0.12, 796, 1.0, 1.12, 5, 5)}


def patch_height(kind, across, seed):
    field = sc.noise(seed + 5, across * 0.45)
    taller = PATCHES[across].taller

    def height_of(spot):
        return kind.hi * 0.97 * taller * max(0.45, 1 - 0.4 * spot.t ** 2 + 0.18 * field(spot.x, spot.y) * (spot.t > 0.3))
    return height_of


def patch_width(kind, across):
    low, high = kind.width
    return low + (high - low) * PATCHES[across].wider


def emptiest(centres, radius):
    """The point of the round patch furthest from every one of `centres`."""
    grid = [Vector((i, j, 0)) * (radius / 8) for i in range(-8, 9) for j in range(-8, 9) if i * i + j * j <= 64]
    return max(grid, key=lambda pt: min((pt - c).length_squared for c in centres))


def tussock_patch(kind, across, seed):
    """Tussocks of differing sizes with small spikes between them."""
    patch = PATCHES[across]
    rng = Random(seed)
    height_of = patch_height(kind, across, seed)
    width = patch_width(kind, across)
    sizes = [1.1, 0.75, 0.95, 0.65, 0.85][:patch.tussocks]
    between = 6 if across < 1 else 12
    unit = (patch.tris - between * SPIKE_TRIS) / sum(sizes)
    groups = []
    for spot, size in zip(sc.patch_spots(patch.tussocks, across * 0.36, seed), sizes):
        each = min(168, int(unit * size))
        arching = max(4, int(each * 0.48 / BENT_TRIS))
        spikes = (each - arching * BENT_TRIS) // SPIKE_TRIS
        height = min(kind.hi * 1.08, height_of(spot) * (0.45 + 0.55 * size))
        centre = Vector((spot.x, spot.y, 0))
        groups.append((centre, tussock(kind, centre, height, 0.05 * size, spikes - spikes // 4, spikes // 4, arching, width, patch.depth, rng)))
    spare = min(between, (patch.tris - sum(budgeted(shells) for _, shells in groups)) // SPIKE_TRIS)
    for _ in range(spare // 3):
        centre = emptiest([c for c, _ in groups], across * 0.4)
        groups.append((centre, clump(kind, centre, [False] * 3, 0.04, kind.lo * 0.5, width * 0.8, patch.depth, rng)))
    return spread_out(groups, (across, across))


def patch_shells(kind, across, seed):
    """Uneven clumps of 3 to 14 blades over the whole patch, denser and thinner by a slow noise, with seed stems among them."""
    if kind.name == TUSSOCK:
        return tussock_patch(kind, across, seed)
    patch = PATCHES[across]
    rng = Random(seed)
    height_of = patch_height(kind, across, seed)
    radius = across * 0.46
    windy = kind.name == WIND_BENT
    share = WIND_PATCH_BENT if windy else PATCH_BENT
    stemmed = []
    stems = patch.stems if kind.head else 0
    for spot in sc.patch_spots(stems, radius * 0.8, seed + 3, tries=5) if stems else []:
        centre = Vector((spot.x, spot.y, 0))
        stemmed.append((centre, head_stem(kind, centre, rng.uniform(0, 2 * pi), height_of(spot) * rng.uniform(0.86, 0.95),
                                          1.0 if across < 2 else 1.25, patch.depth, rng)))
    flags = mixed(patch.tris - sum(budgeted(shells) for _, shells in stemmed), bent_share(kind, share), rng)
    spots = sc.patch_spots(max(4, round(len(flags) / (WIND_CLUMP if windy else CLUMP))), radius, seed)
    density = sc.noise(seed + 9, across * 0.4)
    weights = [max(0.3, 1.0 + 1.3 * density(s.x, s.y) - 0.45 * s.t + rng.uniform(-0.25, 0.25)) for s in spots]
    width = patch_width(kind, across)
    groups = []
    for spot, part in zip(spots, shared_out(flags, weights, *((4, 7) if windy else (3, 14)))):
        tall = height_of(spot) * kind.under * rng.uniform(0.75, 1.0)
        foot = 0.02 + 0.03 * min(1.0, len(part) / 12) * rng.uniform(0.8, 1.2)
        centre = Vector((spot.x, spot.y, 0))
        groups.append((centre, clump(kind, centre, part, min(0.05, foot), tall, width, patch.depth, rng)))
    return spread_out(groups + stemmed, (across, across))


# ---- strips ------------------------------------------------------------------------------------------------------------------------

# kind, length, depth of the strip, straight back (+y), taller along the middle, triangles, seed stems, height
Strip = namedtuple("Strip", "kind length width flat ridge tris stems top")
STRIPS = (
    Strip(LAWN, 1.0, 0.12, True, False, 520, 0, 0.09),
    Strip(LAWN, 2.0, 0.12, True, False, 796, 0, 0.09),
    Strip(MEDIUM, 1.0, 0.2, True, False, 640, 0, 0.27),
    Strip(MEADOW, 2.0, 0.24, True, False, 796, 0, 0.68),
    Strip(DRY, 2.0, 0.3, False, False, 796, 0, 0.39),
    Strip(MEADOW, 2.0, 0.36, False, True, 796, 5, 0.69),
)
STRIP_DEPTH = 0.12


def forward(angle):
    """A bearing turned so that it never points to the back."""
    return atan2(-abs(sin(angle)) - 0.35, cos(angle))


def strip_shells(strip, seed):
    kind = BY_NAME[strip.kind]
    rng = Random(seed)
    field = sc.noise(seed + 5, 0.5)

    def height_of(spot):
        ridge = 1 - 0.4 * (spot.t ** 2) if strip.ridge else 1.0
        return strip.top * ridge * (0.84 + 0.16 * field(spot.x, spot.y * 6))
    stemmed = []
    for k in range(strip.stems):
        x = strip.length * ((k + rng.uniform(0.3, 0.7)) / strip.stems - 0.5)
        centre = Vector((x, 0, 0))
        stemmed.append((centre, head_stem(kind, centre, rng.uniform(0, 2 * pi), strip.top, 1.2, STRIP_DEPTH, rng)))
    flags = mixed(strip.tris - sum(budgeted(shells) for _, shells in stemmed), bent_share(kind, PATCH_BENT), rng)
    clumps = max(4, round(len(flags) / CLUMP))
    rows = 1 if strip.width < 0.2 else 2
    spots = sc.strip_spots(strip.length * 0.94 * rows / clumps, strip.length * 0.94, strip.width * 0.6, seed)
    if rows == 1:
        spots = [sc.Spot(s.x, s.y, 0.3) for s in spots]
    weights = [max(0.4, 1.0 + 1.2 * field(s.x * 1.7, s.y) + rng.uniform(-0.25, 0.25)) for s in spots]
    aim = forward if strip.flat else None
    groups = []
    for spot, part in zip(spots, shared_out(flags, weights)):
        under = 0.8 if strip.stems else 1.0
        centre = Vector((spot.x, spot.y, 0))
        tall = height_of(spot) * under * rng.uniform(0.75, 1.0)
        groups.append((centre, clump(kind, centre, part, rng.uniform(0.025, 0.045), tall, kind.width[1], STRIP_DEPTH, rng,
                                     aim=aim)))
    return spread_out(groups + stemmed, (strip.length, None))


# ---- dense patches: clumps and short blades standing in a low green mat ---------------------------------------------------------------

# root depth, the mat's rim and inner points (its triangles are 2 x inner + 4 x rim - 4), blades along the rim, short single spikes,
# triangles of the whole, seed stems
Dense = namedtuple("Dense", "depth rim inner edge loose tris stems")
DENSE = {0.5: Dense(0.08, 14, 4, 30, 70, 798, 1), 1.0: Dense(0.08, 34, 20, 60, 76, 798, 2), 2.0: Dense(0.12, 60, 36, 100, 110, 1198, 3)}
MAT_TOP, LIP = 0.03, 0.03                      # m: the mat's highest point, and how deep its side goes at the rim


def outline(count, across, rng):
    """The mat's ragged rim as (x, y): six to nine broad tongues of differing width and reach with notches between them, about
    `across` from end to end both ways."""
    tongues = rng.randint(6, min(9, count // 2))
    widths = [rng.uniform(0.6, 1.6) for _ in range(tongues)]
    shares = [2] * tongues                                      # rim points of each tongue: its notch and at least one more
    for _ in range(count - 2 * tongues):
        shares[max(range(tongues), key=lambda i: widths[i] / shares[i])] += 1
    turn = rng.uniform(0, 2 * pi)
    points, reach, start = [], 0.9, 0.0
    for width, share in zip(widths, shares):
        last = reach
        reach = rng.choice([r for r in (0.78, 0.85, 0.93, 1.0) if abs(r - last) > 0.03])
        notch = rng.uniform(0.62, 0.72)
        span = 2 * pi * width / sum(widths)
        for k in range(share):
            swell = sin(pi * k / share) ** 0.45 if k else 0.0
            angle = turn + start + span * (k + (rng.uniform(-0.2, 0.2) if k else 0.0)) / share
            points.append(sc.bearing(angle) * (notch + (reach * rng.uniform(0.96, 1.0) - notch) * swell))
        start += span
    for axis in (0, 1):
        low, high = min(p[axis] for p in points), max(p[axis] for p in points)
        for point in points:
            point[axis] = (point[axis] - (low + high) / 2) * across * 0.98 / (high - low)
    return points


def ragged_outline(count, across, rng):
    """A larger mat's rim: tongues 25 to 45 cm wide with bays 8 to 20 cm deep between them, no two alike, some reaching past the
    patch's size."""
    half = across / 2
    tongues = max(7, min(count // 4, round(pi * across / 0.36)))
    widths = [rng.uniform(0.6, 1.5) for _ in range(tongues)]
    shares = [3] * tongues
    for _ in range(count - 3 * tongues):
        shares[max(range(tongues), key=lambda i: widths[i] / shares[i])] += 1
    deepest = min(0.2, 0.3 * half)
    points, start = [], rng.uniform(0, 2 * pi)
    for width, share in zip(widths, shares):
        reach = half * rng.uniform(0.97, 1.06)
        bay = half * 1.02 - rng.uniform(0.1, deepest + 0.04)
        span = 2 * pi * width / sum(widths)
        for k in range(share):
            swell = sin(pi * k / share) ** 0.6 if k else 0.0
            angle = start + span * (k + (rng.uniform(-0.2, 0.2) if k else 0.0)) / share
            points.append(sc.bearing(angle) * (bay + (reach - bay) * swell + rng.uniform(-0.015, 0.015)))
        start += span
    return points


def within(rim, angle):
    """How far the rim is from the middle towards `angle`."""
    way = sc.bearing(angle)
    for a, b in zip(rim, rim[1:] + rim[:1]):
        side = b - a
        cross = way.x * side.y - way.y * side.x
        if abs(cross) > 1e-9:
            far = (a.x * side.y - a.y * side.x) / cross
            share = (a.x * way.y - a.y * way.x) / cross
            if far > 0 and -1e-6 <= share <= 1 + 1e-6:
                return far
    return min(p.length for p in rim)


def mat_colours(kind):
    """The two blade colours the mat is mottled in."""
    if kind.colours == GOLD:
        return HAY, STRAW
    return DEEP, GREEN


def mat(kind, rim, across, spec, seed):
    """One closed cushion: an uneven top of irregular triangles, highest in the middle, its rim at the ground, its side going `LIP`
    below it and its underside down to the roots' depth in the middle."""
    rng = Random(seed)
    inner = []
    for k in range(spec.inner):
        angle = k * sc.GOLDEN + rng.uniform(-0.3, 0.3)
        inner.append(sc.bearing(angle) * within(rim, angle) * 0.7 * sqrt((k + 0.6) / spec.inner) * rng.uniform(0.9, 1.08))
    flat = [(p.x, p.y) for p in rim + inner]
    verts, _, made, origin, _, _ = delaunay_2d_cdt(flat, [], [list(range(len(rim)))], 1, 1e-6)
    shell = nat.Shell()
    top, edge = [], {}
    for index, point in enumerate(verts):
        source = origin[index][0]
        if source < len(rim):
            edge[source] = index
            height = rng.uniform(-0.008, 0.002)
        else:
            t = min(1.0, point.length / within(rim, atan2(point.y, point.x)))
            height = max(0.009, min(MAT_TOP, 0.012 + 0.013 * (1 - t * t) + rng.uniform(-0.004, 0.004)))
        top.append(shell.vert((point.x, point.y, height)))
    drift = sc.noise(seed + 2, max(0.3, across * 0.45))
    main, second = mat_colours(kind)
    for loop in made:
        middle = sum((verts[i] for i in loop), Vector((0, 0))) / len(loop)
        shell.face([top[i] for i in loop], second if drift(middle.x, middle.y) > 0.15 else main)
    bottom = [shell.vert((p.x * 0.96, p.y * 0.96, -LIP)) for p in rim]        # shallow at the rim, down to the roots' depth inside
    middle = shell.vert((0, 0, 0.001 - spec.depth))
    for k in range(len(rim)):
        j = (k + 1) % len(rim)
        shell.face((top[edge[k]], bottom[k], bottom[j], top[edge[j]]), main)
        shell.face((middle, bottom[j], bottom[k]), main)
    return shell


def lens_mat(kind, rim, across, spec, seed):
    """One closed lens: irregular triangles falling from the middle to a rim that lies below ground, so that no side shows, with
    its underside down to the roots' depth in the middle."""
    rng = Random(seed)
    inner = [point * rng.uniform(0.82, 0.9) for point in rim[1::2]]          # the visible line follows the rim's bays
    ring = len(inner)
    core = spec.inner - ring
    for k in range(core):
        angle = k * sc.GOLDEN + rng.uniform(-0.3, 0.3)
        inner.append(sc.bearing(angle) * within(rim, angle) * 0.55 * sqrt((k + 0.6) / core))
    flat = [(p.x, p.y) for p in rim + inner]
    verts, _, made, origin, _, _ = delaunay_2d_cdt(flat, [], [list(range(len(rim)))], 1, 1e-6)
    shell = nat.Shell()
    top, edge = [], {}
    for index, point in enumerate(verts):
        source = origin[index][0]
        height = rng.uniform(0.018, MAT_TOP)
        if source < len(rim):
            edge[source] = index
            height = rng.uniform(-0.014, -0.004)
        elif source < len(rim) + ring:
            height = rng.uniform(0.009, 0.018)
        top.append(shell.vert((point.x, point.y, height)))
    drift = sc.noise(seed + 2, max(0.3, across * 0.45))
    main, second = mat_colours(kind)
    for loop in made:
        middle = sum((verts[i] for i in loop), Vector((0, 0))) / len(loop)
        shell.face([top[i] for i in loop], second if drift(middle.x, middle.y) > 0.15 else main)
    under = shell.vert((0, 0, 0.001 - spec.depth))
    for k in range(len(rim)):
        shell.face((under, top[edge[(k + 1) % len(rim)]], top[edge[k]]), main)
    return shell


def fringe(rim, across, count, rng):
    """(lean direction, foot) of `count` blades all round the rim, in twos and threes: at its edge and just outside, leaning out
    over it."""
    sizes = []
    while sum(sizes) < count:
        sizes.append(min(rng.randint(2, 3), count - sum(sizes)))
    for i, size in enumerate(sizes):
        angle = 2 * pi * (i + rng.uniform(-0.25, 0.25)) / len(sizes)
        for _ in range(size):
            turned = angle + rng.uniform(-0.5, 0.5) * 2 * pi / len(sizes)
            reach = min(across * 0.52, within(rim, turned) * rng.uniform(0.84, 1.07))
            yield turned + rng.uniform(-0.7, 0.7), sc.bearing(turned) * reach


# how a dense patch's edge is made: the outline, the mat, the blades along the rim, their lean (degrees), and how far from the
# middle (of the patch's size) a blade's foot may be
Edge = namedtuple("Edge", "outline mat blades lean reach")


def short_blade(kind, foot, away, lean, height, width, depth, rng):
    """One blade of the mat's cover, leaning towards `away` (wind-bent grass: with the wind)."""
    if kind.name == WIND_BENT:
        away, lean = WIND + radians(rng.uniform(-12, 12)), radians(rng.uniform(25, 45))
    colours = (STRAW, TAN) if kind.colours == GOLD else (LIGHT, GREEN, LIGHT)     # paler than the mat, to read against it
    if kind.head == BEADS:
        colours = (GREEN, DEEP)                                                    # a sedge has no pale green
    return one_blade(kind, foot, away, lean, height, width, False, depth, rng.choice(colours), rng)


def rim_clumps(rim, across, count, rng):
    """(lean direction, foot) of `count` blades along the rim: clumps of 2 to 5 with gaps between them, on the tongues and
    just inside, leaning every way."""
    sizes = []
    while sum(sizes) < count:
        sizes.append(min(rng.randint(2, 5), count - sum(sizes)))
    for i, size in enumerate(sizes):
        angle = 2 * pi * (i + rng.uniform(-0.4, 0.4)) / len(sizes)
        centre = sc.bearing(angle) * min(across * 0.45, within(rim, angle) * rng.uniform(0.72, 1.02))
        heading = angle + rng.uniform(-1.8, 1.8)
        for _ in range(size):
            foot = centre + sc.bearing(rng.uniform(0, 2 * pi)) * rng.uniform(0.0, 0.035)
            yield heading + rng.uniform(-1.1, 1.1), foot


CUSHION = Edge(outline, mat, rim_clumps, (14, 48), 0.5)         # 0.5 m
LENS = Edge(ragged_outline, lens_mat, fringe, (32, 56), 0.54)    # 1 and 2 m
EDGES = {0.5: CUSHION, 1.0: LENS, 2.0: LENS}


def mat_cover(kind, rim, across, spec, height, width, seed):
    """Blades all along the rim, leaning out over the mat's edge, and short single spikes scattered over the whole of it."""
    rng = Random(seed)
    lawn = kind.name == LAWN
    low = 0.75 if lawn else 0.4
    wide = width * (2.8 if lawn else 1.7)          # broad enough to read from above and to break the mat up
    flatter = 14 if lawn else 0                    # lawn blades lie over, or they are dots from above
    out = []
    edge = EDGES[across]
    for away, foot in edge.blades(rim, across, spec.edge, rng):
        lean, tall = radians(rng.uniform(*edge.lean) + flatter), max(0.045, height * low * rng.uniform(0.6, 1.2))
        out.append(short_blade(kind, foot, away, lean, tall, wide, spec.depth, rng))
    for spot in sc.patch_spots(spec.loose, across * 0.43, seed + 1, tries=40):
        lean, tall = radians(rng.uniform(12, 52) + flatter), max(MAT_TOP + 0.02, height * low * rng.uniform(0.7, 1.15))
        out.append(short_blade(kind, Vector((spot.x, spot.y, 0)), rng.uniform(0, 2 * pi), lean, tall, wide, spec.depth, rng))
    for shell in out:
        keep_inside(shell, across * edge.reach)
    return out


def keep_inside(shell, half):
    """Move a blade inwards until what it has below 5 cm (its foot and root) is within the patch."""
    for axis in (0, 1):
        low = [v[axis] for v in shell.verts if v.z < 0.05]
        over = max(0.0, max(low) - half) - max(0.0, -half - min(low))
        shift([shell], axis, -over)


def standing(kind, across, spec, spare, width, seed):
    """The clumps of a dense patch within `spare` triangles (tussock grass: tussocks)."""
    rng = Random(seed)
    height_of = patch_height(kind, across, seed)
    out = []
    if kind.name == TUSSOCK:
        sizes = [1.1, 0.75, 0.95, 0.65, 0.85][:PATCHES[across].tussocks]
        for spot, size in zip(sc.patch_spots(len(sizes), across * 0.32, seed), sizes):
            each = min(168, int(spare * size / sum(sizes)))
            arching = max(4, int(each * 0.48 / BENT_TRIS))
            spikes = (each - arching * BENT_TRIS) // SPIKE_TRIS
            tall = min(kind.hi * 1.08, height_of(spot) * (0.45 + 0.55 * size))
            out += tussock(kind, (spot.x, spot.y, 0), tall, 0.05 * size, spikes - spikes // 4, spikes // 4, arching, width,
                           spec.depth, rng)
        return out
    share = WIND_PATCH_BENT if kind.name == WIND_BENT else PATCH_BENT
    flags = mixed(spare, share, rng)
    spots = sc.patch_spots(max(4, round(len(flags) / CLUMP)), across * 0.35, seed)
    for spot, part in zip(spots, shared_out(flags, [rng.uniform(0.6, 1.4) for _ in spots])):
        tall = height_of(spot) * kind.under * rng.uniform(0.75, 1.0)
        out += clump(kind, Vector((spot.x, spot.y, 0)), part, 0.04, tall, width, spec.depth, rng)
    return out


def dense_shells(kind, across, seed):
    spec = DENSE[across]
    rng = Random(seed)
    edge = EDGES[across]
    rim = edge.outline(spec.rim, across, rng)
    width = patch_width(kind, across)
    height_of = patch_height(kind, across, seed)
    tall = kind.hi * PATCHES[across].taller
    shells = [edge.mat(kind, rim, across, spec, seed + 11)]
    stems = spec.stems if kind.head else 0
    for k in range(stems):          # spread by the golden angle: a patch may have only one stem
        angle = k * sc.GOLDEN + rng.uniform(0, 1)
        foot = sc.bearing(angle) * across * 0.28 * sqrt((k + 0.5) / stems)
        spot = sc.Spot(foot.x, foot.y, sqrt((k + 0.5) / stems) * 0.6)
        shells += head_stem(kind, foot, rng.uniform(0, 2 * pi), height_of(spot) * rng.uniform(0.86, 0.95),
                            1.0 if across < 2 else 1.25, spec.depth, rng)
    if kind.name != LAWN:          # a quarter of the triangles is kept for the clumps, which stand above the short blades
        room = (spec.tris * 3 // 4 - budgeted(shells)) // SPIKE_TRIS - spec.edge
        spec = spec._replace(loose=max(12, min(spec.loose, room)))
    shells += mat_cover(kind, rim, across, spec, tall, width, seed + 13)
    spare = spec.tris - budgeted(shells)
    if kind.name == LAWN:          # nothing stands above a lawn: the rest of the triangles are more of the same short blades
        more = spec._replace(edge=0, loose=spare // SPIKE_TRIS)
        return shells + mat_cover(kind, rim, across, more, tall, width, seed + 17)
    return shells + standing(kind, across, spec, spare, width, seed + 17)


# ---- the models --------------------------------------------------------------------------------------------------------------------

def built(name, shells):
    p = Prop(name)
    for shell in shells:
        shell.commit(p)
    return p


def add(key, name, make, *args):
    piece(key)(lambda: built(name, make(*args)))


for _i, _kind in enumerate(KINDS):
    for _v in range(3):
        add(f"Grass{_kind.name}{_v + 1:02d}", f"NT_Grass{_kind.name}_{_v + 1:02d}", tuft_shells, _kind, _v, 700 + _i * 31 + _v * 7)
    for _n, _across in enumerate(PATCHES):
        add(f"Grass{_kind.name}Patch{_n + 1:02d}", f"NT_Grass{_kind.name}_Patch_{_n + 1:02d}", patch_shells, _kind, _across,
            1100 + _i * 37 + _n * 11)
for _i, _kind in enumerate(KINDS):
    for _n, _across in enumerate(DENSE):
        add(f"Grass{_kind.name}Dense{_n + 1:02d}", f"NT_Grass{_kind.name}_Dense_{_n + 1:02d}", dense_shells, _kind, _across,
            2100 + _i * 41 + _n * 13)
for _n, _strip in enumerate(STRIPS):
    add(f"GrassStrip{_n + 1:02d}", f"NT_GrassStrip_{_n + 1:02d}", strip_shells, _strip, 1700 + _n * 13)


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
