"""Leaf foliage for bushes, hedges and tree crowns: tufts of single-face leaves on a heap of soft lobes, each over a dark closed core,
on closed stems; blossom spikes; and the closed low outline for the distant version.

A lobe is (cx, cy, cz, rx, ry, rz), an ellipsoid, z up, metres. A face is (colour name, [points]). Only `add` touches the Prop, so the
shapes can be made and checked without Blender.

A leaf is two triangles with no back. A model with leaves therefore gets the double-sided palette material (common.LEAF_MATERIAL_NAME):
`heap` and `blossoms` mark the Prop for it.

    import leaf_lib as leaf
    spots = leaf.heap(p, lobes, rng, leaf.Foliage(count=60, length=0.36, width=0.23))
    leaf.blossoms(p, spots, rng, 9, ("alien_violet", "fabric_pink"))
    leaf.far_form(far_prop, lobes, leaf.mean_tone(leaf.TONES), leaf.Foliage())

A tree's crown starts above the ground: give both calls a Foliage(base=6.0, stems=None).
"""

from dataclasses import dataclass
from math import cos, pi, sin, sqrt

TONES = ("pine", "plant_green", "leaf_dark", "corn_green", "corn_leaf")     # dark to light
GOLDEN = pi * (3 - sqrt(5))


@dataclass(frozen=True)
class Foliage:
    """How a heap is leafed. `length` and `width` are the largest a leaf gets."""

    count: int = 60             # places for tufts over all the lobes (those hidden inside another lobe are left out)
    length: float = 0.36
    width: float = 0.23
    leaves: int = 4             # in a tuft (some have one more)
    tones: tuple = TONES        # colours from dark (low) to light (high); the first is the core's
    floor: float = 0.015        # no leaf goes lower
    base: float = 0.0           # where a crown starts: nothing of it goes lower, and its colours are counted from here
    top: float | None = None    # a flat top, for hedges: nothing goes higher
    half: float | None = None   # nothing passes |x| = half, so that pieces join end to end
    stems: str | None = "bark"  # the colour of the stems, or none (a tree's crown)
    stem_count: int = 6
    core_sides: int = 5


# ---- vectors -----------------------------------------------------------------------------------------------------------------------

def plus(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length_of(a):
    return sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def unit(a, other=(1.0, 0.0, 0.0)):
    size = length_of(a)
    return (a[0] / size, a[1] / size, a[2] / size) if size > 0.05 else other


def mix(a, b, k):
    return plus((a[0] * k, a[1] * k, a[2] * k), b, 1.0)


def lowest(style):
    return max(style.floor, style.base)


def kept(point, style):
    """The point brought inside the floor or crown start, the flat top and the joining ends."""
    x, y, z = point
    if style.half is not None:
        x = max(-style.half, min(style.half, x))
    z = max(lowest(style), z)
    if style.top is not None:
        z = min(style.top, z)
    return (x, y, z)


# ---- the Prop ----------------------------------------------------------------------------------------------------------------------

def add(p, faces):
    """Put the faces on the Prop, each on its own corners."""
    for colour, points in faces:
        bm = p._bm(colour)
        bm.faces.new([bm.verts.new(q) for q in points])


def double_sided(p):
    """Have the finished model wear the double-sided palette material."""
    before = p.post
    if getattr(before, "two_sided", False):
        return

    def post(obj):
        if before is not None:
            before(obj)
        obj["two_sided"] = True

    post.two_sided = True
    p.post = post


# ---- closed solids -----------------------------------------------------------------------------------------------------------------

def loft(rings, colour, apex=None):
    """A closed solid over rings of points (each counter-clockwise seen from above, bottom ring first), capped flat or to `apex`."""
    out = []
    sides = len(rings[0])
    for low, high in zip(rings, rings[1:]):
        for k in range(sides):
            m = (k + 1) % sides
            out += [(colour, [low[k], low[m], high[m]]), (colour, [low[k], high[m], high[k]])]
    first, last = rings[0], rings[-1]
    out += [(colour, [first[0], first[k + 1], first[k]]) for k in range(1, sides - 1)]
    if apex is None:
        out += [(colour, [last[0], last[k], last[k + 1]]) for k in range(1, sides - 1)]
    else:
        out += [(colour, [last[k], last[(k + 1) % sides], apex]) for k in range(sides)]
    return out


def around(centre, rx, ry, z, sides, turn=0.0):
    return [(centre[0] + rx * cos(turn + 2 * pi * k / sides), centre[1] + ry * sin(turn + 2 * pi * k / sides), z) for k in range(sides)]


def core(lobe, style):
    """The dark heart of a lobe, which stops the eye between the leaves."""
    cx, cy, cz, rx, ry, rz = lobe
    rings = []
    for j, (high, share) in enumerate(((-0.62, 0.70), (0.1, 0.99), (0.70, 0.68))):
        ring = around((cx, cy), rx * share * 0.66, ry * share * 0.66, cz + high * rz * 0.70, style.core_sides, pi * (j % 2) / style.core_sides)
        rings.append([kept((x, y, max(z, lowest(style) + 0.05)), style) for x, y, z in ring])
    return loft(rings, style.tones[0])


def stems(lobes, style):
    """Three-sided stems from the ground near the middle into the lobes."""
    out = []
    for i in range(style.stem_count):
        cx, cy, cz = lobes[i % len(lobes)][:3]
        angle = i * 2.4
        foot = (cx * 0.55 + cos(angle) * 0.07, cy * 0.55 + sin(angle) * 0.07)
        head = (cx + cos(angle) * 0.08, cy + sin(angle) * 0.08)
        out += loft([around(foot, 0.022, 0.022, 0.0, 3), around(head, 0.013, 0.013, cz, 3)], style.stems)
    return out


# ---- leaves ------------------------------------------------------------------------------------------------------------------------

def leaf(base, way, out, size, colours, style):
    """A leaf from `base` towards `way`, folded on its midrib, facing `out`: two triangles. `size` is (length, width)."""
    length, width = size
    way = unit(way)
    side = unit(cross(way, out), unit(cross(way, (1.0, 0.0, 0.0)), (0.0, 1.0, 0.0)))
    normal = unit(cross(side, way))
    tip = plus(base, unit(plus(way, normal, -0.12)), length)
    middle = plus(plus(base, way, length * 0.42), normal, width * 0.2)
    right, left = plus(middle, side, width / 2), plus(middle, side, -width / 2)
    base, tip, right, left = (kept(q, style) for q in (base, tip, right, left))
    return [(colours[0], [base, tip, right]), (colours[1], [base, left, tip])]


def tuft(spot, style, high, rng):
    """A rosette of leaves at a place on a lobe: (point, way out)."""
    at, out = spot
    share = 0.10 + 0.62 * (at[2] - style.base) / (high - style.base) + 0.25 * max(0.0, out[2]) + rng.uniform(-0.12, 0.12)
    tone = max(1, min(len(style.tones) - 1, int(share * (len(style.tones) - 0.5))))
    first = unit(cross(out, (0.0, 0.0, 1.0)))
    second = cross(out, first)
    phase = rng.uniform(0, 2 * pi)
    number = style.leaves + (rng.random() < 0.3)
    faces = []
    for j in range(number):
        angle = phase + 2 * pi * j / number + rng.uniform(-0.3, 0.3)
        flat = mix(first, (second[0] * sin(angle), second[1] * sin(angle), second[2] * sin(angle)), cos(angle))
        way = unit(plus(plus((flat[0] * 0.9, flat[1] * 0.9, flat[2] * 0.9), out, rng.uniform(0.05, 0.55)), (0.0, 0.0, 0.18)))
        size = (style.length * rng.uniform(0.64, 1.0), style.width * rng.uniform(0.78, 1.0))
        faces += leaf(kept(plus(at, out, -0.05), style), way, out, size, (style.tones[tone], style.tones[tone - 1]), style)
    return faces


def inside(point, lobe, share=0.9):
    return sum(((point[k] - lobe[k]) / lobe[k + 3]) ** 2 for k in range(3)) < share * share


def height(lobes, style):
    return style.top if style.top is not None else max(lobe[2] + lobe[5] for lobe in lobes)


def places(lobes, style, rng):
    """Where the tufts go: spread over each lobe by its area, none where another lobe covers it. A list of (point, way out)."""
    areas = [(lobe[3] * lobe[4] * lobe[5]) ** (2 / 3) for lobe in lobes]
    out = []
    for i, lobe in enumerate(lobes):
        number = max(3, round(style.count * areas[i] / sum(areas)))
        for k in range(number):
            z = 1 - 2 * (k + 0.5) / number
            angle, flat = k * GOLDEN + i, sqrt(1 - z * z)
            way = (cos(angle) * flat, sin(angle) * flat, z)
            reach = rng.uniform(0.88, 1.04)
            point = tuple(lobe[n] + way[n] * lobe[n + 3] * reach for n in range(3))
            if point[2] < lowest(style) + 0.035 or any(inside(point, other) for j, other in enumerate(lobes) if j != i):
                continue
            out.append((kept(point, style), unit(tuple(way[n] / lobe[n + 3] for n in range(3)))))
    return out


def heap(p, lobes, rng, style):
    """A bush, hedge or crown: cores, stems and leaf tufts. Returns the tuft places, for `blossoms`."""
    spots = places(lobes, style, rng)
    high = height(lobes, style)
    faces = [face for lobe in lobes for face in core(lobe, style)]
    if style.stems:
        faces += stems(lobes, style)
    for spot in spots:
        faces += tuft(spot, style, high, rng)
    add(p, faces)
    double_sided(p)
    return spots


# ---- blossom -----------------------------------------------------------------------------------------------------------------------

def spike(at, up, size, colours, turn=0.0):
    """A blossom spike (lilac): a closed twenty-face bud from `at` along `up`, `size` long."""
    first = unit(cross(up, (0.0, 1.0, 0.01)))
    second = cross(up, first)

    def ring(share, radius, phase):
        centre = plus(at, up, size * share)
        return [plus(plus(centre, first, cos(turn + phase + 2 * pi * k / 5) * radius), second, sin(turn + phase + 2 * pi * k / 5) * radius)
                for k in range(5)]

    low, high = ring(0.22, size * 0.28, 0.0), ring(0.62, size * 0.18, pi / 5)
    under, top = plus(at, up, -0.02), plus(at, up, size)
    light, dark = colours
    faces = []
    for m in range(5):
        k = (m + 1) % 5
        faces += [(dark, [low[k], low[m], under]), (light, [low[m], low[k], high[m]]),
                  (dark, [low[k], high[k], high[m]]), (light, [high[m], high[k], top])]
    return faces


def blossoms(p, spots, rng, count, colours, size=0.29):
    """Up to `count` spikes on the highest tuft places, apart from one another. `colours` is (light, dark)."""
    ranked = sorted((spot for spot in spots if spot[1][2] > -0.1), key=lambda spot: -spot[0][2] - 0.25 * rng.random())
    used = []
    faces = []
    for at, out in ranked:
        if len(used) >= count:
            break
        if any(length_of(plus(at, other, -1.0)) < size for other in used):
            continue
        used.append(at)
        up = unit(plus((out[0] * 0.7, out[1] * 0.7, out[2] * 0.7), (0.0, 0.0, 0.9)))
        faces += spike(plus(at, out, 0.04), up, size * rng.uniform(0.83, 1.0), colours)
    add(p, faces)
    double_sided(p)


# ---- the distant version -----------------------------------------------------------------------------------------------------------

def mean_tone(tones):
    return tones[len(tones) // 2]


def reach(lobes, way, z):
    """The point of the lobes' cross-sections at height z that lies furthest towards `way` (a unit (x, y))."""
    best = None
    for cx, cy, cz, rx, ry, rz in lobes:
        if cz + rz <= z:
            continue
        level = (z - cz) / rz
        share = max(sqrt(max(0.0, 1 - level * level)), 0.6 if z < cz else 0.3)
        size = sqrt((rx * way[0]) ** 2 + (ry * way[1]) ** 2)
        point = (cx + rx * rx * way[0] / size * share, cy + ry * ry * way[1] / size * share)
        score = point[0] * way[0] + point[1] * way[1]
        if best is None or score > best[0]:
            best = (score, point)
    return best[1]


def outline(lobes, colour, style, sides=8):
    """One closed shell round the whole heap: 62 triangles with eight sides."""
    high = height(lobes, style)
    rings = []
    levels = [style.base + (high - style.base) * share for share in (0.32, 0.66, 0.9)]
    for z in (lowest(style), *levels):
        ring = []
        for k in range(sides):
            angle = 2 * pi * (k + 0.5) / sides
            x, y = reach(lobes, (cos(angle), sin(angle)), z)
            ring.append(kept((x, y, z), style))
        rings.append(ring)
    tallest = max(lobes, key=lambda lobe: lobe[2] + lobe[5])
    return loft(rings, colour, apex=kept((tallest[0], tallest[1], high), style))


def far_form(p, lobes, colour, style, sides=8):
    add(p, outline(lobes, colour, style, sides))
