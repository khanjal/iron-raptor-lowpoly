"""Scratch: style samples for a fresh take on the conifers. Not in the catalogue; the owner picks a style from pictures.

Two species (Douglas fir, eastern white pine) in three styles:
  A "skirts": jagged whorls (fir) or flat broken pads (pine)
  B "boughs": single serrated boughs on thin branches
  C "tufts":  fans of long narrow folded blades on the outer half of the boughs, over a dark core

The shapes are lists of faces (colour name, [three points]), metres, z up; `build` makes one mesh of them with the palette material.
"""

from dataclasses import dataclass
from math import cos, pi, sin
import random

import bpy

import common

GOLDEN = pi * (3 - 5 ** 0.5)


@dataclass(frozen=True)
class Species:
    name: str
    height: float
    base: float             # where the crown starts
    spread: float           # the longest bough
    trunk: float            # trunk radius above the flare
    dark: str               # inside and underneath
    mid: str
    light: str              # tips
    bark: tuple


FIR = Species("fir", 18.0, 5.0, 3.15, 0.30, "pine", "glass_green", "plant_green", ("bark", "dark_brown"))
PINE = Species("pine", 15.0, 5.0, 4.0, 0.27, "pine", "book_green", "fabric_green", ("dark_brown", "bark"))


# ---- points and faces -------------------------------------------------------------------------------------------------------------

def polar(angle, out, z, across=0.0):
    """A point `out` along the direction `angle` from the trunk, `across` to its left, at height z."""
    return (out * cos(angle) - across * sin(angle), out * sin(angle) + across * cos(angle), z)


def normal_z(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def tri(colour, a, b, c, up=True):
    """A face wound to look up (or down)."""
    if (normal_z(a, b, c) >= 0) != up:
        b, c = c, b
    return (colour, [a, b, c])


def jitter(rng, value, share=0.12):
    return value * rng.uniform(1 - share, 1 + share)


# ---- trunk ------------------------------------------------------------------------------------------------------------------------

def trunk(sp, rng, sides=6):
    """A tapering, flared trunk in two bark tones, up into the leader."""
    top = sp.height - 0.45
    levels = [(0.0, 1.55), (0.45, 1.08), (sp.base + 0.8, 0.8),
              (sp.base + (top - sp.base) * 0.55, 0.42), (top, 0.08)]
    rings = [[polar(2 * pi * k / sides, sp.trunk * share, z) for k in range(sides)] for z, share in levels]
    faces = []
    for j, (low, high) in enumerate(zip(rings, rings[1:])):
        for k in range(sides):
            m = (k + 1) % sides
            tone = sp.bark[1] if (k * 3 + j * 2 + rng.randrange(2)) % 4 == 0 else sp.bark[0]
            faces += [(tone, [low[k], low[m], high[m]]), (tone, [low[k], high[m], high[k]])]
    return faces


def limb(colour, start, end, thick):
    """A three-sided branch, pointed at its far end."""
    x, y, z = start
    size = max((x * x + y * y) ** 0.5, 0.01)
    side = (-end[1], end[0])
    length = max((side[0] ** 2 + side[1] ** 2) ** 0.5, 0.01)
    sx, sy = side[0] / length * thick, side[1] / length * thick
    ring = [(x + sx, y + sy, z), (x, y, z + thick * 1.3), (x - sx, y - sy, z)] if size else []
    return [(colour, [ring[k], ring[(k + 1) % 3], end]) for k in range(3)]


def leader(sp, rng, length=1.5, radius=0.34, points=4):
    """The thin top: two narrow jagged cones over the trunk's end."""
    faces = []
    for low, high, r in ((sp.height - length, sp.height - length * 0.25, radius), (sp.height - length * 0.55, sp.height, radius * 0.62)):
        apex, under = (0.0, 0.0, high), (0.0, 0.0, low + (high - low) * 0.3)
        ring = [polar(pi * k / points + low, jitter(rng, r if k % 2 == 0 else r * 0.5), low + (0 if k % 2 == 0 else 0.18))
                for k in range(points * 2)]
        for k in range(points * 2):
            m = (k + 1) % (points * 2)
            faces += [tri(sp.mid, apex, ring[k], ring[m]), tri(sp.dark, under, ring[k], ring[m], False)]
    return faces


# ---- whorls ----------------------------------------------------------------------------------------------------------------------

def whorls(sp, count, rng, low=0.3, top=1.7):
    """(height, bough length, share of the way up) of each whorl of a fir: closer together and shorter towards the top."""
    first, last = sp.base + low, sp.height - top
    out = []
    for i in range(count):
        share = i / (count - 1)
        z = first + (last - first) * (1.18 * share - 0.18 * share * share)
        reach = sp.spread * ((1 - share) ** 0.95 * 0.82 + 0.18)
        if i == 0:
            reach *= 0.88                                  # the crown is rounded in at its foot
        out.append((z + rng.uniform(-0.15, 0.15), reach, share))
    return out


def core(sp, rows, rng, share=0.4, points=7):
    """A dark jagged cone at each whorl round the trunk, so that no sky shows through a fir."""
    faces = []
    for i, (z, reach, _) in enumerate(rows):
        r = reach * share
        step = rows[min(i + 1, len(rows) - 1)][0] - z if i + 1 < len(rows) else 0.9
        apex, under = (0.0, 0.0, z + step + 0.45), (0.0, 0.0, z + 0.25)
        ring = [polar(pi * k / points + i * 0.9, jitter(rng, r if k % 2 == 0 else r * 0.35, 0.2), z - (0.45 if k % 2 == 0 else -0.1))
                for k in range(points * 2)]
        for k in range(points * 2):
            m = (k + 1) % (points * 2)
            faces += [tri(sp.dark, apex, ring[k], ring[m]), tri(sp.dark, under, ring[k], ring[m], False)]
    return faces


# ---- style A: skirts and pads ----------------------------------------------------------------------------------------------------

def skirt(sp, z, reach, share, turn, rng, points):
    """One whorl as a many-pointed skirt: long and short points alternating, tips lifted."""
    drop = reach * (0.62 + 0.55 * share ** 1.5)             # the upper ones stand steeper
    apex = (0.0, 0.0, z + drop * 0.72 + 0.35)
    under = (0.0, 0.0, z + drop * 0.25)
    step = 2 * pi / points
    lean, to = rng.uniform(0.0, 0.11), rng.uniform(0, 2 * pi)
    notch, shoulder, tips = [], [], []
    for i in range(points):
        a = turn + i * step + rng.uniform(-0.09, 0.09)
        long = i % 2 == 0
        r = jitter(rng, reach if long else reach * 0.8, 0.09)
        sag = lean * reach * cos(a - to)
        low = z - drop * 0.28 + rng.uniform(-0.14, 0.14) + sag
        notch.append(polar(a - step / 2, reach * jitter(rng, 0.57), z - drop * 0.14 + sag * 0.6))
        shoulder.append(polar(a, r * 0.66, z - drop * 0.08 + 0.12 + sag * 0.66))
        tips.append(polar(a, r, low + (0.10 if long else 0.02)))
    faces = []
    for i in range(points):
        j = (i + 1) % points
        n0, n1, s, t = notch[i], notch[j], shoulder[i], tips[i]
        faces += [tri(sp.mid, apex, n0, s), tri(sp.mid, apex, s, n1),
                  tri(sp.light, n0, t, s), tri(sp.light, s, t, n1),
                  tri(sp.dark, under, n0, t, False), tri(sp.dark, under, t, n1, False)]
    return faces


def fir_a(sp, rng):
    faces = trunk(sp, rng)
    for i, (z, reach, share) in enumerate(whorls(sp, 11, rng)):
        points = 10 if share < 0.5 else 8
        faces += skirt(sp, z, jitter(rng, reach, 0.12), share, i * GOLDEN, rng, points)
    return faces + leader(sp, rng, 2.0, 0.5)


def pad(sp, angle, z, reach, width, rng):
    """A flat jagged lens out on a branch: the white pine's plate of needles."""
    inner, outer = reach * 0.2, reach
    mid = (inner + outer) / 2
    half = (outer - inner) / 2
    # outline: angle round the pad, long and short points
    outline = []
    for k in range(10):
        b = 2 * pi * k / 10
        size = jitter(rng, 1.0 if k % 2 == 0 else 0.66, 0.1)
        along = mid + cos(b) * half * size
        across = sin(b) * width * size * (0.75 + 0.35 * max(0.0, cos(b)))
        lift = 0.22 * max(0.0, cos(b)) ** 2 * reach / 3 + (0.06 if k % 2 == 0 else 0.0)
        outline.append(polar(angle, along, z + lift, across))
    top = polar(angle, mid, z + 0.34 + 0.03 * reach)
    bottom = polar(angle, mid, z - 0.34)
    faces = []
    for k in range(0, 10, 2):
        a, t, b = outline[k - 1], outline[k], outline[(k + 1) % 10]
        faces += [tri(sp.mid, top, a, b), tri(sp.light, a, t, b),
                  tri(sp.dark, bottom, a, t, False), tri(sp.dark, bottom, t, b, False)]
    faces += limb(sp.bark[0], (0.0, 0.0, z - 0.3), polar(angle, mid, z - 0.02), 0.09)
    return faces


def tiers(sp, rng):
    """(height, angle, reach, share) of each bough of a white pine: flat tiers with sky between, longer on one side."""
    heights = (5.5, 7.1, 8.6, 10.0, 11.3, 12.4, 13.35)
    out = []
    turn = rng.uniform(0, 2 * pi)
    for i, z in enumerate(heights):
        share = i / (len(heights) - 1)
        reach = sp.spread * (1.0 - 0.68 * share ** 1.25) * (0.9 if i == 0 else 1.0)
        number = 5 if i < 5 else 4
        turn += GOLDEN
        for k in range(number):
            a = turn + 2 * pi * k / number + rng.uniform(-0.18, 0.18)
            wind = 1.0 + 0.10 * cos(a - 0.5)
            out.append((z + rng.uniform(-0.22, 0.22), a, jitter(rng, reach * wind, 0.14), share))
    return out


def pine_a(sp, rng):
    faces = trunk(sp, rng)
    for z, a, reach, _ in tiers(sp, rng):
        faces += pad(sp, a, z, reach, reach * 0.44, rng)
    return faces + leader(sp, rng, 1.7, 0.6)


# ---- style B: single boughs ------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Bough:
    angle: float
    z: float                # where it leaves the trunk
    length: float
    pitch: float            # rise over run at the root (negative hangs)
    lift: float             # how much the tip turns up, as a share of the length
    width: float            # half width, as a share of the length

    def height(self, s):
        return self.z + self.length * (self.pitch * s + self.lift * s ** 3)

    def point(self, s, across=0.0, dz=0.0):
        return polar(self.angle, self.length * s, self.height(s) + dz, across)


def bough(sp, b, fingers, rng, hang=0.12, start=0.06):
    """One drooping bough fan, like a feather: an arched spine with long pointed side fingers that hang from it,
    a mid green top and a dark underside that meet in the fingers' points."""
    stations = [start + (0.84 - start) * k / fingers for k in range(fingers + 1)]
    top = [b.point(s, dz=0.08 if 0 < k < fingers else 0.0) for k, s in enumerate(stations)]
    low = [b.point(s, dz=-0.10 if 0 < k < fingers else 0.0) for k, s in enumerate(stations)]
    faces = []
    for side in (1, -1):
        for k in range(fingers):
            w = b.length * b.width * (1.0 - 0.5 * (k / fingers) ** 1.4)
            out = side * jitter(rng, w, 0.14)
            tip = b.point(stations[k + 1] + 0.11, out, -hang * w + rng.uniform(-0.04, 0.04) * b.length)
            faces += [tri(sp.light if k % 2 else sp.mid, top[k], tip, top[k + 1]), tri(sp.dark, low[k], tip, low[k + 1], False)]
    end = b.point(1.05)
    flank = [b.point(stations[-1] - 0.02, side * b.length * b.width * 0.22, -0.05) for side in (1, -1)]
    faces += [tri(sp.light, top[-1], flank[0], end), tri(sp.light, top[-1], end, flank[1]),
              tri(sp.dark, low[-1], flank[0], end, False), tri(sp.dark, low[-1], end, flank[1], False)]
    return faces


def fir_boughs(sp, rng, rows, numbers):
    """The fir's boughs: hanging low, level in the middle, pointing up at the top."""
    out = []
    for i, (z, reach, share) in enumerate(rows):
        turn = i * GOLDEN
        number = numbers[i]
        gap = rows[min(i + 1, len(rows) - 1)][0] - rows[max(i - 1, 0)][0]
        step = gap / (1 if i in (0, len(rows) - 1) else 2)
        for k in range(number):
            a = turn + 2 * pi * k / number + rng.uniform(-0.14, 0.14)
            pitch = -0.72 + 1.35 * share ** 1.3 + rng.uniform(-0.07, 0.07)
            out.append(Bough(a, z + 0.55 + (k / number - 0.4) * step, jitter(rng, reach * 0.98 + 0.28, 0.11), pitch, 0.3, 0.34 + 0.12 * share))
    return out


def fir_b(sp, rng):
    rows = whorls(sp, 7, rng, low=0.45, top=2.1)
    faces = trunk(sp, rng) + core(sp, rows, rng, 0.36, 4)
    for b in fir_boughs(sp, rng, rows, (6, 6, 6, 5, 5, 5, 5)):
        faces += bough(sp, b, 4 if b.length > 2.3 else 3, rng, 0.45)
        if b.z < sp.base + 1.8:
            faces += limb(sp.bark[0], (0.0, 0.0, b.z - 0.5), b.point(0.5, dz=-0.3), 0.09)
    return faces + leader(sp, rng, 2.4, 0.55)


def pine_b(sp, rng):
    faces = trunk(sp, rng)
    for z, a, reach, share in tiers(sp, rng):
        b = Bough(a, z - 0.05 + 0.2 * share, reach, -0.08 + 0.3 * share, 0.17, 0.55)
        faces += bough(sp, b, 4 if reach > 1.7 else 3, rng, -0.05, 0.22)
        faces += limb(sp.bark[0], (0.0, 0.0, b.z - 0.25), b.point(0.62, dz=-0.1), 0.09)
    return faces + leader(sp, rng, 1.7, 0.6)


# ---- style C: needle tufts -------------------------------------------------------------------------------------------------------

def unit(v):
    size = sum(c * c for c in v) ** 0.5 or 1.0
    return tuple(c / size for c in v)


def blade(at, way, length, width, colour):
    """A long narrow needle blade, one triangle, widest a little way out (the material is double-sided)."""
    way = unit(way)
    side = unit((-way[1], way[0], 0.0))
    base = tuple(at[i] - side[i] * width * 0.25 for i in range(3))
    tip = tuple(at[i] + way[i] * length for i in range(3))
    out = tuple(at[i] + way[i] * length * 0.45 + side[i] * width * 0.75 for i in range(3))
    return [tri(colour, base, out, tip)]


def tuft(at, angle, rise, length, colours, rng, blades=5):
    """A small fan of blades spread about the direction (angle, rise)."""
    faces = []
    for j in range(blades):
        spread = (j - (blades - 1) / 2) * 0.5 + rng.uniform(-0.1, 0.1)
        a = angle + spread
        way = (cos(a), sin(a), rise + rng.uniform(-0.16, 0.16) - 0.1 * abs(spread))
        faces += blade(at, way, jitter(rng, length * (1.0 - 0.16 * abs(spread))), length * 0.46, colours[j % 2])
    return faces


def fir_c(sp, rng):
    rows = whorls(sp, 8, rng, low=0.45, top=2.0)
    faces = trunk(sp, rng) + core(sp, rows, rng, 0.33, 3)
    for b in fir_boughs(sp, rng, rows, (6, 6, 6, 6, 5, 5, 5, 4)):
        length = 0.7 + b.length * 0.45
        rise = b.pitch * 0.6
        faces += limb(sp.bark[0], (0.0, 0.0, b.z - 0.15), b.point(0.75, dz=-0.05), 0.08)
        faces += tuft(b.point(0.34, dz=0.06), b.angle, rise, length, (sp.mid, sp.dark), rng, 4)
        faces += tuft(b.point(0.6, dz=0.08), b.angle, rise, length, (sp.mid, sp.mid), rng, 4)
        faces += tuft(b.point(max(0.62, 1.0 - length * 0.7 / b.length)), b.angle, rise + 0.14, length * 0.85, (sp.light, sp.mid), rng, 5)
    return faces + leader(sp, rng, 2.2, 0.5)


def pine_c(sp, rng):
    faces = trunk(sp, rng)
    for z, a, reach, share in tiers(sp, rng):
        b = Bough(a, z - 0.2 + 0.3 * share, reach, -0.02 + 0.3 * share, 0.14, 0.4)
        length = 0.7 + reach * 0.31
        faces += limb(sp.bark[0], (0.0, 0.0, b.z - 0.25), b.point(0.85, dz=-0.05), 0.1)
        for s, across, turn in ((0.45, 0.14, 0.75), (0.45, -0.14, -0.75), (0.62, 0.0, 0.0)):
            faces += tuft(b.point(s, across * reach * 0.6, 0.05), a + turn, 0.42, length, (sp.mid, sp.dark if s < 0.5 else sp.light), rng, 5)
        faces += tuft(b.point(0.7, dz=0.14), a, 0.65, length, (sp.light, sp.mid), rng, 5)
    return faces + leader(sp, rng, 1.7, 0.55)


# ---- building ---------------------------------------------------------------------------------------------------------------------

SAMPLES = {"A_fir": (FIR, fir_a), "A_pine": (PINE, pine_a),
           "B_fir": (FIR, fir_b), "B_pine": (PINE, pine_b),
           "C_fir": (FIR, fir_c), "C_pine": (PINE, pine_c)}


def mesh_of(name, faces):
    """One mesh of the faces, each on its own corners, coloured by its UVs."""
    points = [p for _, pts in faces for p in pts]
    me = bpy.data.meshes.new(name)
    me.from_pydata(points, [], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(faces))])
    uv = me.uv_layers.new(name="UVMap").data
    for i, (colour, _) in enumerate(faces):
        idx = common.swatch_index(colour)
        at = ((idx % common.GRID + 0.5) / common.GRID, 1.0 - (idx // common.GRID + 0.5) / common.GRID)
        for k in range(3):
            uv[i * 3 + k].uv = at
    me.materials.append(common.palette_material())          # one mesh, one material: the game draws hundreds of copies
    return me


def build(name, seed=7):
    """(mesh, triangles) of one sample."""
    sp, make = SAMPLES[name]
    faces = make(sp, random.Random(seed))
    return mesh_of(name, faces), len(faces)
