"""The six forest conifers, near versions.

Firs and spruce are jagged "skirts" round the trunk: closed solids wound to face outwards. The white pine (tufts of needle blades on open
tiers) and the cedar (drooping blunt-lobed skirts) are single faces, which need the double-sided palette material.

A face is (colour name, [three points]), metres, z up, the ground at z = 0 and the trunk going ROOT below it.
"""

from dataclasses import dataclass, replace
from math import cos, pi, sin, tan, radians
import random

import bpy

import common

ROOT = 0.5
GOLDEN = pi * (3 - 5 ** 0.5)
LOG = []                        # what the last build put where, for the far versions
TWO_SIDED = ("NT_Conifer_04",)


@dataclass(frozen=True)
class Tree:
    height: float
    base: float                 # the lowest ring's rim
    spread: float               # the longest bough
    trunk: float                # trunk radius above the flare
    greens: tuple               # (dark underneath, mid, light tips)
    bark: tuple


def polar(angle, out, z, centre=(0.0, 0.0), across=0.0):
    return (centre[0] + out * cos(angle) - across * sin(angle), centre[1] + out * sin(angle) + across * cos(angle), z)


def straight(_):
    return (0.0, 0.0)


def volume(faces):
    total = 0.0
    for _, (a, b, c) in faces:
        total += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return total


def outward(faces):
    """A closed solid whose faces are wound alike, turned right side out."""
    return faces if volume(faces) > 0 else [(c, [p[0], p[2], p[1]]) for c, p in faces]


# ---- wood --------------------------------------------------------------------------------------------------------------------------

def tube(rings, tone):
    """A closed tube over rings of equal size; tone(side, level) gives each patch its colour."""
    sides = len(rings[0])
    out = []
    for j, (low, high) in enumerate(zip(rings, rings[1:])):
        for k in range(sides):
            m = (k + 1) % sides
            out += [(tone(k, j), [low[k], low[m], high[m]]), (tone(k, j), [low[k], high[m], high[k]])]
    first, last = rings[0], rings[-1]
    out += [(tone(k, 0), [first[0], first[k + 1], first[k]]) for k in range(1, sides - 1)]
    out += [(tone(k, 0), [last[0], last[k], last[k + 1]]) for k in range(1, sides - 1)]
    return outward(out)


def bark_tones(bark, rng, stripes=False, patch=0.3):
    """Bark colour by patch: furrows run up the trunk (stripes), or patches are scattered."""
    cache = {}

    def tone(side, level):
        key = (side, 0 if stripes else level)
        if key not in cache:
            if stripes:
                cache[key] = bark[side % len(bark)]
            else:
                cache[key] = bark[0] if rng.random() > patch else bark[1 + rng.randrange(len(bark) - 1)]
        return cache[key]

    return tone


def trunk(tree, levels, tone, axis=straight, sides=7):
    """levels are (height, share of the trunk's radius), bottom first; a root flare comes from the first two."""
    rings = [[polar(2 * pi * k / sides, tree.trunk * share, z, axis(z)) for k in range(sides)] for z, share in levels]
    return tube(rings, tone)


def limb(colour, start, end, thick):
    """A three-sided branch from `start`, pointed at `end`."""
    way = (end[0] - start[0], end[1] - start[1])
    size = (way[0] ** 2 + way[1] ** 2) ** 0.5 or 1.0
    sx, sy = -way[1] / size * thick, way[0] / size * thick
    x, y, z = start
    ring = [(x + sx, y + sy, z), (x - sx, y - sy, z), (x, y, z + thick * 1.6)]
    faces = [(colour, [ring[k], ring[(k + 1) % 3], end]) for k in range(3)]
    return outward(faces + [(colour, [ring[0], ring[2], ring[1]])])


def spike(colours, foot, tip, radius, turn=0.0):
    """A closed three-sided point, for the very top."""
    ring = [polar(turn + 2 * pi * k / 3, radius, foot[2], foot[:2]) for k in range(3)]
    faces = [(colours[1 + (k == 0)], [ring[k], ring[(k + 1) % 3], tip]) for k in range(3)]
    return outward(faces + [(colours[0], [ring[0], ring[2], ring[1]])])


# ---- skirts ------------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Ring:
    z: float                    # about where the points end
    reach: float
    drop: float                 # how far the middle stands above the points
    points: int
    turn: float
    tilt: float = 0.0           # radians
    towards: float = 0.0        # the low side
    arc: float = 2 * pi         # less than a full turn leaves a gap
    uneven: tuple = (0.72, 1.06)
    centre: tuple = (0.0, 0.0)
    panel: str = ""             # a second dark tone, in alternate panels underneath


def lean(ring, angle, out):
    return -out * cos(angle - ring.towards) * tan(ring.tilt)


def skirt_points(ring, rng):
    """The notch, shoulder and point of each sector: one notch more than there are points."""
    step = ring.arc / ring.points
    notches, shoulders, tips = [], [], []
    for i in range(ring.points + 1):
        a = ring.turn + i * step
        out = ring.reach * rng.uniform(0.5, 0.62)
        notches.append(polar(a, out, ring.z + ring.drop * 0.2 + lean(ring, a, out), ring.centre))
    for i in range(ring.points):
        a = ring.turn + (i + 0.5) * step + rng.uniform(-0.12, 0.12) * step
        long = rng.uniform(*ring.uneven) if i % 2 else rng.uniform((ring.uneven[0] + ring.uneven[1]) / 2, ring.uneven[1] + 0.06)
        out = ring.reach * long
        low = ring.z + rng.uniform(-0.09, 0.09) * ring.drop
        tips.append(polar(a, out, low + lean(ring, a, out), ring.centre))
        shoulders.append(polar(a, out * 0.64, low + ring.drop * 0.34 + lean(ring, a, out * 0.64), ring.centre))
    if ring.arc > 1.99 * pi:
        notches[-1] = notches[0]
    return notches, shoulders, tips


def skirt(greens, ring, rng):
    """A closed jagged skirt: mid green on top with light points, dark and folded underneath."""
    dark, mid, light = greens
    notches, shoulders, tips = skirt_points(ring, rng)
    LOG.append((ring, notches, tips))
    apex = (*ring.centre, ring.z + ring.drop)
    under = (*ring.centre, ring.z + ring.drop * 0.52)
    faces = []
    for i, (s, t) in enumerate(zip(shoulders, tips)):
        n0, n1 = notches[i], notches[i + 1]
        below = ring.panel if ring.panel and (i // 2) % 2 else dark
        faces += [(mid, [apex, n0, s]), (mid, [apex, s, n1]), (light, [n0, t, s]), (light, [s, t, n1]),
                  (below, [under, t, n0]), (below, [under, n1, t])]
    if ring.arc <= 1.99 * pi:
        faces += [(dark, [apex, under, notches[0]]), (dark, [apex, notches[-1], under])]
    return outward(faces), under, tips


def boughs_under(colour, under, tips, count, thick):
    """Real branches below a skirt, from the trunk out to some of its points."""
    faces = []
    step = max(1, len(tips) // count)
    for tip in tips[::step][:count]:
        start = (under[0], under[1], under[2] - thick * 2.2)
        end = tuple(under[k] + (tip[k] - under[k]) * 0.88 for k in range(3))
        faces += limb(colour, start, (end[0], end[1], end[2] - 0.05), thick)
    return faces


def spaced(low, high, count, rng, ease=0.18):
    """`count` heights from low to high, closer towards the top, each gap a fifth more or less."""
    gaps = [(1 + ease - 2 * ease * i / max(1, count - 2)) * rng.uniform(0.8, 1.2) for i in range(count - 1)]
    out = [low]
    for gap in gaps:
        out.append(out[-1] + gap * (high - low) / sum(gaps))
    return out


def rings_of(tree, rng, count, reach, drop, points, gaps=(), axis=straight, uneven=(0.72, 1.06), top=0.9):
    """The rings of a fir or spruce. reach and drop are functions of the share of the way up; gaps names the split rings."""
    out = []
    turn = rng.uniform(0, 2 * pi)
    for i, z in enumerate(spaced(tree.base, tree.height - top, count, rng)):
        share = i / (count - 1)
        turn += GOLDEN
        r = reach(share) * rng.uniform(0.9, 1.08)
        arc = 2 * pi - radians(rng.uniform(45, 70)) if i in gaps else 2 * pi
        out.append(Ring(z, r, drop(share) * r, points(share), turn, radians(rng.uniform(2, 6)), rng.uniform(0, 2 * pi), arc,
                        uneven, axis(z)))
    return out


def clothe(tree, rings, rng, branches=0):
    """The skirts of the rings, with branches under the lowest three."""
    faces = []
    for i, ring in enumerate(rings):
        solid, under, tips = skirt(tree.greens, ring, rng)
        faces += solid
        if i < 3 and branches:
            faces += boughs_under(tree.bark[0], under, tips, branches, tree.trunk * 0.2)
    return faces


def top_of(tree, rings, rng, radius):
    """The leader: from inside the top skirt to the full height."""
    last = rings[-1]
    foot = (*last.centre, last.z + last.drop * 0.5)
    return spike(tree.greens, foot, (*last.centre, tree.height), radius, rng.uniform(0, 2))


# ---- the trees ----------------------------------------------------------------------------------------------------------------------

BALSAM = Tree(3.2, 0.14, 0.86, 0.065, ("pine", "book_green", "fabric_green"), ("dead_wood", "wood_grey"))
DOUGLAS = Tree(21.0, 6.6, 3.2, 0.42, ("pine", "glass_green", "plant_green"), ("bark", "dark_brown", "wood_dark"))
PINE = Tree(15.1, 4.9, 3.75, 0.27, ("pine", "book_green", "fabric_green"), ("dark_brown", "bark", "wood_dark"))
CEDAR = Tree(12.2, 0.55, 1.45, 0.36, ("roof_green", "leaf_dark", "grass"), ("fabric_brown", "bark", "wood_grey"))
SPRUCE = Tree(8.0, 1.1, 0.92, 0.13, ("pine", "roof_green", "glass_green"), ("dark_brown", "bark"))
BARE_CEDAR = Tree(10.0, 2.75, 1.45, 0.29, ("roof_green", "leaf_dark", "grass"), ("fabric_brown", "bark", "wood_grey"))


def balsam(rng, t=BALSAM, count=12, shoot=0.42):
    faces = trunk(t, [(-ROOT, 1.7), (0.08, 1.15), (t.height * 0.5, 0.7), (t.height - shoot * 0.6, 0.12)], bark_tones(t.bark, rng, patch=0.15))
    rings = rings_of(t, rng, count, lambda s: t.spread * (1 - s) ** 0.9 * 0.86 + 0.13, lambda s: 0.62 + 0.45 * s, lambda s: 9 if s < 0.6 else 7,
                     gaps=(4,), top=shoot)
    return faces + clothe(t, rings, rng) + top_of(t, rings, rng, 0.09)


def stubs(tree, rng, heights, long):
    """Dead branch stubs on the bare trunk."""
    faces = []
    angle = rng.uniform(0, 6)
    for z in heights:
        angle += GOLDEN
        start = polar(angle, tree.trunk * 0.25, z)
        faces += limb("dead_wood", start, polar(angle, long * rng.uniform(0.7, 1.0), z - rng.uniform(0.05, 0.3)), 0.08)
    return faces


def douglas(rng, t=DOUGLAS, count=13, shoot=0.9):
    faces = trunk(t, [(-ROOT, 1.5), (0.5, 1.08), (t.base * 0.5, 0.95), (t.base, 0.86), (t.height * 0.62, 0.56), (t.height - shoot * 0.5, 0.06)],
                  bark_tones(t.bark, rng, patch=0.45), sides=8)
    rings = rings_of(t, rng, count, lambda s: t.spread * ((1 - s) ** 0.85 * 0.8 + 0.2) * (0.84 if s == 0 else 1.0),
                     lambda s: 0.5 + 0.65 * s ** 1.3, lambda s: 10 if s < 0.35 else (8 if s < 0.75 else 7), gaps=(2, 6), top=shoot)
    rings[:3] = [replace(r, panel="roof_green") for r in rings[:3]]
    rings[0] = replace(rings[0], arc=2 * pi - radians(55))
    faces += stubs(t, rng, (3.4, 4.3, 5.1, 5.9), 1.15)
    return faces + clothe(t, rings, rng, 5) + top_of(t, rings, rng, 0.24)


def crooked(z):
    return (0.11 * sin(z * 0.75), 0.08 * sin(z * 1.2 + 1.0) - 0.067)


def spruce_reach(s):
    """Thin, never much thinner than its foot, with a club near the top."""
    if s >= 0.78:
        return SPRUCE.spread * (1.08 if s < 0.86 else (0.86 if s < 0.95 else 0.56))
    return SPRUCE.spread * (1.0 - 0.3 * s)


def spruce(rng, t=SPRUCE, count=16, shoot=0.5):
    faces = trunk(t, [(-ROOT, 1.55), (0.25, 1.1), (1.8, 0.9), (3.6, 0.72), (5.4, 0.5), (t.height - 0.12, 0.035)],
                  bark_tones(t.bark, rng), crooked, sides=6)
    rings = rings_of(t, rng, count, spruce_reach, lambda s: rng.uniform(0.62, 0.95) if s < 0.75 else rng.uniform(0.55, 0.8), lambda s: 7, gaps=(8,),
                     axis=crooked, uneven=(0.66, 1.1), top=shoot)
    tuft = [Ring(z, reach, reach * drop, points, turn, radians(5), turn, uneven=(0.55, 1.15), centre=crooked(z))
            for z, reach, drop, points, turn in ((t.height - 0.86, 0.66, 0.7, 6, 1.1), (t.height - 0.52, 0.44, 0.75, 5, 2.9),
                                                 (t.height - 0.27, 0.26, 0.8, 5, 4.6))]
    faces += clothe(t, rings, rng, 4) + clothe(t, tuft, rng)
    return faces + top_of(t, tuft, rng, 0.09)


def narrow_flame(radius):
    """Widest a quarter of the way up, closing to a soft round top."""
    return lambda s: radius * (0.74 + 1.04 * s if s < 0.25 else max(0.2, 1.0 - 0.8 * ((s - 0.25) / 0.75) ** 1.5))


def lobed(greens, ring, rng, low):
    """One drooping cedar skirt: broad blunt lobes whose ends curl in under them. Closed, like the firs'."""
    dark, main, light = greens
    step = 2 * pi / ring.points
    notches, shoulders, tips = [], [], []
    for i in range(ring.points):
        a = ring.turn + i * step
        out = ring.reach * rng.uniform(0.7, 0.8)
        notches.append(polar(a, out, ring.z + ring.drop * 0.2 + lean(ring, a, out), ring.centre))
        a += step / 2 + rng.uniform(-0.12, 0.12) * step
        out = ring.reach * rng.uniform(0.82, 1.18)
        z = ring.z + lean(ring, a, out)
        shoulders.append(polar(a, out, z + ring.drop * 0.2, ring.centre))
        tips.append(polar(a, out * 0.84, z - ring.drop * 0.04, ring.centre))
    apex = (*ring.centre, ring.z + ring.drop)
    under = (*ring.centre, ring.z + ring.drop * 0.34)
    faces = []
    bright = rng.randrange(ring.points)
    for i, (s, t) in enumerate(zip(shoulders, tips)):
        n0, n1 = notches[i], notches[(i + 1) % ring.points]
        top = main
        end = light if i == bright and not low else top
        faces += [(top, [apex, n0, s]), (top, [apex, s, n1]), (end, [n0, t, s]), (end, [s, t, n1]),
                  (dark, [under, t, n0]), (dark, [under, n1, t])]
    LOG.append((ring, notches, tips))
    return outward(faces)


def stack(tree, rng, count, lobes, low, high, radius, axis=straight):
    """`count` cedar skirts up one stem from `low` to `high`, each about twice as high as the step to the next."""
    outline = narrow_flame(radius)
    step = (high - low) / (count + 0.6)
    turn = rng.uniform(0, 2 * pi)
    faces = []
    for i in range(count):
        z = low + i * step
        tall = step * rng.uniform(1.85, 2.15) if i < count - 1 else high - z
        turn += GOLDEN
        ring = Ring(z, outline(i / (count - 1)) * rng.uniform(0.95, 1.05), tall, lobes, turn, radians(rng.uniform(2, 6)),
                    rng.uniform(0, 2 * pi), centre=axis(z + tall * 0.3))
        faces += lobed(tree.greens, ring, rng, i < 2)
    return faces


def cedar(rng, t=CEDAR):
    """Arborvitae as the firs are built: close, steep, drooping skirts in a narrow flame."""
    faces = trunk(t, [(-ROOT, 1.75), (0.5, 1.12), (3.0, 0.55), (7.0, 0.3), (t.height - 1.2, 0.06)],
                  bark_tones(t.bark, rng, stripes=True), sides=7)
    return faces + stack(t, rng, 15, 9, t.base, t.height, t.height * 0.15)


def leaning(z):
    return (0.05 * max(0.0, z), 0.0)


FORK = 1.4                      # where the clear-trunked cedar's second stem leaves the first


def second_stem(z):
    return (0.05 * z - 0.3 * (z - FORK), 0.08 * (z - FORK))


def bare_cedar(rng, t=BARE_CEDAR):
    tone = bark_tones(t.bark, rng, stripes=True)
    faces = trunk(t, [(-ROOT, 1.75), (0.45, 1.14), (3.2, 0.82), (6.0, 0.45), (8.8, 0.08)], tone, leaning, sides=6)
    rings = [[polar(2 * pi * k / 5, t.trunk * share, z, second_stem(z)) for k in range(5)] for z, share in ((FORK, 0.7), (4.4, 0.5), (7.4, 0.08))]
    faces += tube(rings, tone)
    faces += stubs(t, rng, (2.45,), 0.55)
    faces += stack(t, rng, 8, 9, 3.6, t.height, 1.3, leaning)
    return faces + stack(t, rng, 8, 7, 4.2, 8.7, 0.8, second_stem)


# ---- the white pine: the chosen sample's needle tufts ------------------------------------------------------------------------------

def unit(v):
    size = sum(c * c for c in v) ** 0.5 or 1.0
    return tuple(c / size for c in v)


def blade(at, way, length, width, colour):
    """A needle blade, one triangle, widest a little way out."""
    way = unit(way)
    side = unit((-way[1], way[0], 0.0))
    base = tuple(at[i] - side[i] * width * 0.25 for i in range(3))
    tip = tuple(at[i] + way[i] * length for i in range(3))
    out = tuple(at[i] + way[i] * length * 0.45 + side[i] * width * 0.75 for i in range(3))
    return [(colour, [base, out, tip])]


def tuft(at, angle, rise, length, colours, rng, blades=5, step=0.5):
    """A small fan of blades spread about the direction (angle, rise)."""
    faces = []
    for j in range(blades):
        spread = (j - (blades - 1) / 2) * step + rng.uniform(-0.1, 0.1)
        a = angle + spread
        way = (cos(a), sin(a), rise + rng.uniform(-0.16, 0.16) - 0.1 * abs(spread) * (step < 1))
        long = length * (1.0 - 0.16 * abs(spread) * (step < 1)) * rng.uniform(0.88, 1.12)
        faces += blade(at, way, long, length * 0.84, colours[j % 2])
    return faces


def tiers(t, rng):
    """(tier, height, angle, reach) of each bough: seven flat tiers with sky between, longer on one side."""
    out = []
    turn = rng.uniform(0, 2 * pi)
    heights = (5.5, 7.1, 8.6, 10.0, 11.3, 12.4, 13.35)
    for i, z in enumerate(heights):
        share = i / (len(heights) - 1)
        reach = t.spread * (1.0 - 0.68 * share ** 1.25) * (0.9 if i == 0 else 1.0)
        number = 5 if i < 5 else 4
        turn += GOLDEN
        for k in range(number):
            a = turn + 2 * pi * k / number + rng.uniform(-0.18, 0.18)
            wind = 1.0 + 0.10 * cos(a - 0.5)
            out.append((i, z + rng.uniform(-0.22, 0.22), a, reach * wind * rng.uniform(0.86, 1.14)))
    return out


def pine_bough(t, rng, tier, z, a, reach):
    dark, mid, light = t.greens
    share = tier / 6
    root = z - 0.2 + 0.3 * share

    def point(s, across=0.0, dz=0.0):
        return polar(a, reach * s, root + reach * ((-0.02 + 0.3 * share) * s + 0.14 * s ** 3) + dz, across=across)

    LOG.append((tier, root, reach, a))
    faces = limb(t.bark[0], (0.0, 0.0, root - 0.25), point(0.85, dz=-0.05), 0.1)
    length = (0.7 + reach * 0.31) * 0.78
    for s, across, turn in ((0.48, 0.14, 0.75), (0.48, -0.14, -0.75), (0.66, 0.0, 0.0)):
        faces += tuft(point(s, across * reach * 0.6, 0.05), a + turn, 0.42, length, (mid, dark if s < 0.6 else light), rng)
    return faces + tuft(point(0.78, dz=0.14), a, 0.65, length, (light, mid), rng, 6 if tier < 5 else 5)


def pine(rng, t=PINE):
    faces = trunk(t, [(-ROOT, 1.6), (0.45, 1.08), (5.8, 0.8), (10.1, 0.42), (t.height - 0.9, 0.08)],
                  bark_tones(t.bark, rng, patch=0.4), sides=6)
    for tier, z, a, reach in tiers(t, rng):
        faces += pine_bough(t, rng, tier, z, a, reach)
    # the rounded top: whorls of blades all round, each steeper than the one below
    for k, (z, rise, length) in enumerate(((13.55, 0.25, 1.05), (14.0, 0.6, 0.85), (14.35, 1.2, 0.6))):
        faces += tuft((0.0, 0.0, z), k * 0.7, rise, length, (t.greens[1], t.greens[2]), rng, 5, 2 * pi / 5)
    return faces


# ---- building -----------------------------------------------------------------------------------------------------------------------

TREES = {"NT_Conifer_02": (balsam, 5), "NT_Conifer_03": (douglas, 11), "NT_Conifer_04": (pine, 4),
         "NT_Conifer_05": (cedar, 8), "NT_Conifer_06": (spruce, 3), "NT_Conifer_07": (bare_cedar, 21)}


def faces_of(aid):
    make, seed = TREES[aid]
    return make(random.Random(seed))


def mesh_of(name, faces, two_sided=False):
    """One mesh of the faces with the palette material, each face on its own corners, coloured by its UVs."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([p for _, pts in faces for p in pts], [], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(faces))])
    uv = me.uv_layers.new(name="UVMap").data
    for i, (colour, _) in enumerate(faces):
        idx = common.swatch_index(colour)
        at = ((idx % common.GRID + 0.5) / common.GRID, 1.0 - (idx // common.GRID + 0.5) / common.GRID)
        for k in range(3):
            uv[i * 3 + k].uv = at
    me.materials.append(common.leaf_material() if two_sided else common.palette_material())
    return me
