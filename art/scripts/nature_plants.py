"""Small wild plants: two ferns, two reed tufts, two cattail clumps and two sets of lily pads.

Run:  blender --python art/scripts/nature_plants.py
Sizes and parts are in docs/assets/briefs/nature.md. Front is -Y, the foot is on z = 0. Every frond, blade, stem, plume lobe, spike and
pad is a closed solid; midribs, pad veins and undersides are colours of faces in the surface. Stems and blades start inside a low
crown or clump on the floor (lily pads lie apart).
"""

from math import atan2, cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import nature_wood as wood
import nature_fungi as fungi
from fresh_lib import Prop
from mathutils import Matrix, Vector

GREEN, DEEP, LIGHT, STRAW, TAN = "plant_green", "leaf_dark", "corn_leaf", "straw", "tan"
COAT, FLOOR, DRY, SOIL, RED = "brown_coat", "fabric_brown", "wood_light", "dirt", "terracotta"
PALE = "cream"
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


# ---- shared shapes -----------------------------------------------------------------------------------------------------------------

def bearing(angle):
    return Vector((cos(angle), sin(angle), 0.0))


class Path3:
    """A polyline measured by length: the point and the direction at a share of the way along it."""

    def __init__(self, points):
        self.points = [Vector(pt) for pt in points]
        self.lengths = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.lengths.append(self.lengths[-1] + (b - a).length)

    def at(self, share):
        want = share * self.lengths[-1]
        for i, (a, b) in enumerate(zip(self.points, self.points[1:])):
            if want <= self.lengths[i + 1] or i == len(self.points) - 2:
                span = self.lengths[i + 1] - self.lengths[i]
                return a.lerp(b, max(0.0, min(1.0, (want - self.lengths[i]) / span)))
        return self.points[-1]

    def way(self, share):
        return (self.at(min(1.0, share + 0.04)) - self.at(max(0.0, share - 0.04))).normalized()


def fold_sign(way, side):
    """Which side of a blade is its upper one, settled once at the foot so that it does not flip where the blade arches over."""
    return 1.0 if side.cross(way).z >= 0 else -1.0


def blade(path, widths, side, thick, top, under, fold=0.55):
    """A folded blade through `path` with half widths `widths`: a shallow V in section, closed, blunt at the end."""
    path = [Vector(pt) for pt in path]
    rings = []
    sign = fold_sign(path[1] - path[0], side)
    for i, (pt, half) in enumerate(zip(path, widths)):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        across = (side - way * side.dot(way)).normalized()
        lift = across.cross(way).normalized() * sign
        edge = lift * half * fold
        deep = thick * (0.35 + 0.65 * min(1.0, half / max(widths)))
        rings.append([pt - across * half + edge, pt + lift * deep / 2, pt + across * half + edge, pt - lift * deep / 2])
    rows = [rings[0]] + rings[1:]
    return nat.Shell().loft(rows, lambda _s, k: top if k < 2 else under, caps=(under, top))


def tube(path, radii, sides, seed, colour):
    return nat.Shell().loft(wood.wood_rings(path, radii, sides, seed, rough=0.03), colour)


def crown(radius, height, seed, colours, sides=9, at=(0.0, 0.0)):
    """A low ragged mound on the floor that the stems and blades start in."""
    rings = nat.cone_rings(((0.0, radius), (height * 0.55, radius * 0.78), (height, radius * 0.36)), sides, seed, rough=0.2, centre=at)
    return nat.Shell().loft(rings, list(colours), caps=(colours[0], colours[-1]))


def floored(shells):
    for shell in shells:
        for v in shell.verts:
            v.z = max(v.z, 0.0)
    return shells


# ---- ferns -------------------------------------------------------------------------------------------------------------------------

# half width of a frond (share of the greatest) along its length: narrow at the foot, widest at two thirds, pointed
FEATHER = ((0.0, 0.09), (0.14, 0.2), (0.4, 0.68), (0.64, 1.0), (0.82, 0.77), (0.94, 0.4), (1.0, 0.09))
# the ostrich fern's: a bare stalk, narrow up to 40 %, widest at 65 %
OSTRICH = ((0.0, 0.085), (0.15, 0.085), (0.28, 0.24), (0.4, 0.44), (0.65, 1.0), (0.82, 0.8), (0.94, 0.42), (1.0, 0.1))


def feather(share, profile):
    for (s0, w0), (s1, w1) in zip(profile, profile[1:]):
        if share <= s1:
            return w0 + (w1 - w0) * (share - s0) / (s1 - s0)
    return profile[-1][1]


def teeth(count, first=0.12, last=0.93, notch=0.52):
    """(share along, share of the width) of a toothed edge: each tooth runs forward and out, then cuts back to the next notch."""
    step = (last - first) / count
    out = [(0.0, 1.0)]
    for j in range(count):
        start = first + step * j
        out += [(start, notch), (start + step * 0.93, 1.06)]
    return out + [(last, 0.6), (1.0, 1.0)]


def zip_chains(shell, a, b, shares_a, shares_b, colour):
    """Triangles between two chains of vertex indices, stepping along whichever is behind."""
    i = j = 0
    while i < len(a) - 1 or j < len(b) - 1:
        if j >= len(b) - 1 or (i < len(a) - 1 and shares_a[i + 1] <= shares_b[j + 1]):
            shell.face((a[i], a[i + 1], b[j]), colour)
            i += 1
        else:
            shell.face((b[j + 1], b[j], a[i]), colour)
            j += 1


class Frond:
    """A toothed feather along a rib: a pale midrib ridge, the two halves folded up from it, meeting at the edges."""

    def __init__(self, path, side, half, outline, colours=(GREEN, LIGHT, LIGHT), thick=0.008, fold=0.45, profile=FEATHER, ribs=None):
        self.path, self.half, self.fold, self.profile = Path3(path), half, fold, profile
        self.side = side.normalized()
        self.sign = fold_sign(self.path.way(0.0), self.side)
        self.shell = nat.Shell()
        upper, lower, rib = colours
        ribs = ribs or [length / self.path.lengths[-1] for length in self.path.lengths]
        shares = [s for s, _ in outline]
        edges = [[self.shell.vert(self.edge(s, k, sign)) for s, k in outline] for sign in (-1, 1)]
        rows = [[[self.shell.vert(self.rib(s, sign, deep, thick)) for s in ribs] for sign in (-1, 1)] for deep in (1, -1)]
        for deep, colour in ((0, upper), (1, lower)):
            for sign in (0, 1):
                zip_chains(self.shell, edges[sign], rows[deep][sign], shares, ribs, colour)
            left, right = rows[deep]
            for i in range(len(ribs) - 1):
                self.shell.face((left[i], right[i], right[i + 1], left[i + 1]), rib)
        for end in (0, -1):
            self.shell.face((edges[0][end], rows[0][0][end], rows[0][1][end], edges[1][end], rows[1][1][end], rows[1][0][end]), rib)

    def frame(self, share):
        way = self.path.way(share)
        across = (self.side - way * self.side.dot(way)).normalized()
        return self.path.at(share), across, across.cross(way).normalized() * self.sign

    def edge(self, share, k, sign):
        point, across, lift = self.frame(share)
        width = self.half * feather(share, self.profile) * k
        return point + across * sign * width + lift * width * self.fold

    def rib(self, share, sign, deep, thick):
        point, across, lift = self.frame(share)
        slim = 0.45 + 0.55 * (1 - share)
        return point + across * sign * thick * 0.55 * slim + lift * deep * thick * 0.5 * slim


def rising(angle, profile, reach, height, start=0.014):
    """A rib path from the crown: `profile` is (share of the reach, share of the height) points."""
    out = bearing(angle)
    return [out * (start + r * reach) + UP * (0.02 + z * height) for r, z in profile]


# steep from the crown, turning a little more at each of five segments, arching outward in the top third
SHUTTLE = ((0.0, 0.0), (0.09, 0.25), (0.2, 0.49), (0.37, 0.71), (0.64, 0.87), (1.0, 0.86))
SPREAD = ((0.0, 0.0), (0.16, 0.34), (0.38, 0.68), (0.62, 0.9), (0.82, 0.93), (1.0, 0.76))


@piece("Fern01")
def ostrich_fern():
    """An ostrich fern: eleven fronds in a shuttlecock round one crown."""
    p = Prop("NT_Fern_01")
    rng = Random(401)
    shells = [crown(0.055, 0.075, 402, (COAT, COAT), sides=7)]
    lengths = (1.0, 0.84, 0.95, 0.76, 1.03, 0.88, 0.98, 0.8, 0.93, 0.72, 0.9)
    outline = teeth(9, first=0.2, notch=0.34)
    outline.insert(1, (0.15, 1.0))
    for k, long in enumerate(lengths):
        angle = 2 * pi * k / len(lengths) + rng.uniform(-0.08, 0.08) + radians(8)
        out = long * rng.uniform(0.94, 1.08)
        path = rising(angle, SHUTTLE, 0.54 * out, 0.86 * (0.35 + 0.65 * long))
        turn = bearing(angle + pi / 2) + bearing(angle) * rng.uniform(-0.15, 0.15)
        shells.append(Frond(path, turn, 0.066 * (0.4 + 0.6 * long), outline, profile=OSTRICH).shell)
    return wood.place(p, floored(shells), (1.1, 1.1, 0.9))


def fiddlehead(angle, stand, height, radius, seed):
    """A young frond still coiled: a stalk that rises from the crown and rolls a turn and a half inward, thinning as it goes."""
    out = bearing(angle)
    top = out * stand + UP * height
    points = [out * 0.012 + UP * 0.02, out * (stand * 0.62) + UP * (height * 0.36), out * (stand * 0.97) + UP * (height * 0.7), top]
    radii = [0.014, 0.0125, 0.0112, 0.01]
    middle = top - out * radius
    steps = 14
    for i in range(1, steps + 1):
        share = i / steps
        turn = 3 * pi * share
        r = radius * (1 - 0.8 * share)
        points.append(middle + (out * cos(turn) + UP * sin(turn)) * r)
        radii.append(0.0098 - 0.0052 * share)
    return tube(points, radii, 4, seed, lambda s, k: LIGHT if k == 0 or s > 11 else GREEN)


YOUNG_RIBS = (0.0, 0.2, 0.42, 0.64, 0.82, 1.0)


@piece("Fern02")
def young_fern():
    """A young fern: five open fronds and three fiddleheads."""
    p = Prop("NT_Fern_02")
    rng = Random(411)
    shells = [crown(0.04, 0.045, 412, (COAT, FLOOR), sides=8)]
    for k, long in enumerate((1.0, 0.82, 0.94, 0.76, 0.88)):
        angle = radians(200) + 2 * pi * k / 5 + rng.uniform(-0.12, 0.12)
        path = rising(angle, SPREAD, 0.27 * long, 0.24 * (0.45 + 0.55 * long), start=0.008)
        shells.append(Frond(path, bearing(angle + pi / 2), 0.052 * long, teeth(8), thick=0.005, ribs=YOUNG_RIBS).shell)
    for k, (angle, height) in enumerate(((150, 0.37), (335, 0.3), (48, 0.24))):
        shells.append(fiddlehead(radians(angle), 0.085 - 0.008 * k, height, 0.046 - 0.004 * k, 415 + k))
    return wood.place(p, floored(shells), (0.5, 0.5, 0.4))


# ---- reeds -------------------------------------------------------------------------------------------------------------------------

def leaf(start, angle, length, half, colours, droop=1.0, rise=0.8):
    """A long blade leaving `start` toward `angle`, rising and then arching over in three even bends."""
    out = bearing(angle)
    shape = ((0.0, 0.0), (0.19, rise * 0.34), (0.49, rise * 0.49 - 0.03 * droop), (0.8, rise * 0.42 - 0.14 * droop))
    path = [start + out * (r * length) + UP * (z * length) for r, z in shape]
    widths = (half * 0.45, half, half * 0.8, half * 0.25)
    return blade(path, widths, bearing(angle + pi / 2), 0.004, colours[0], colours[1])


def bow(top, angle, long):
    """The last stretch of a flowering stem, curving over to one side."""
    out = bearing(angle)
    return [top + out * r * long + UP * z * long for r, z in ((0.23, 0.33), (0.55, 0.4), (0.82, 0.14))]


def plume(axis, angle, lobes, long, fat, seed, colours):
    """A drooping feather: slim tapering lobes leaving the bowed stem (`axis`) alternately, all trailing the same way."""
    rng = Random(seed)
    path, side = Path3(axis), bearing(angle + pi / 2)
    shells = []
    for k in range(lobes):
        share = 0.72 * k / max(1, lobes - 1)
        start, way = path.at(share), path.way(share + 0.12)
        aside = side * (k % 2 * 2 - 1) * fat * 0.9
        length = long * rng.uniform(0.9, 1.1) * (1.0 - 0.3 * share)
        middle = start + way * length * 0.42 + aside - UP * length * 0.04
        end = start + way * length + aside * 0.7 - UP * length * 0.24
        thick = fat * (1.0 - 0.3 * abs(share - 0.3))
        rings = wood.wood_rings([start, middle, end], [0.0045, thick, 0.003], 3, seed + k, rough=0.1, phase=k * 0.9)
        shells.append(nat.Shell().loft(rings, colours[k % len(colours)]))
    return shells


WIND = radians(-20)


def reed(foot, lean, height, angle, seed, colours, leaves):
    """A thin stem from the floor with blades to alternate sides, bowed over at the top. `leaves` is (height share, length) pairs.
    Returns (shells, the bowed axis, its bearing)."""
    stem, blades = colours
    top = foot + lean + UP * height
    path = Path3([foot, foot + lean * 0.3 + UP * height * 0.5, top])
    wind = WIND + 0.25 * sin(seed * 1.7)
    axis = [top] + bow(top, wind, 0.3)
    shells = [tube(path.points + axis[1:], [0.0085, 0.0068, 0.0048, 0.004, 0.0034, 0.0026], 3, seed, stem)]
    for i, (share, length) in enumerate(leaves):
        turn = angle + pi * (i % 2) + 0.35 * sin(seed + i * 2.1)
        shells.append(leaf(path.at(share), turn, length, 0.024, blades, droop=1.0 + 0.3 * sin(seed + i), rise=0.95 - 0.1 * (i % 2)))
    return shells, axis, wind


def tuft_points(count, radius, rng):
    """Feet spread unevenly inside a tuft."""
    out = [Vector((0, 0, 0.012))]
    for k in range(count - 1):
        r = radius * (0.42 if k < 3 else 0.85) * rng.uniform(0.85, 1.1)
        a = 2 * pi * k / (3 if k < 3 else count - 4) + rng.uniform(-0.3, 0.3) + (0.0 if k < 3 else 0.5)
        out.append(bearing(a) * r + UP * 0.012)
    return out


@piece("Reeds01")
def common_reed():
    """A tuft of common reed: nine stems, long blades to alternate sides and drooping purple-brown plumes."""
    p = Prop("NT_Reeds_01")
    rng = Random(421)
    shells = [crown(0.175, 0.045, 422, (FLOOR, STRAW), sides=11)]
    heights = (2.16, 1.82, 2.02, 1.66, 1.93, 1.52, 2.08, 1.74, 1.9)
    for k, (foot, height) in enumerate(zip(tuft_points(9, 0.15, rng), heights)):
        lean = Vector((foot.x * 1.7 + rng.uniform(-0.09, 0.09), foot.y * 1.7 + rng.uniform(-0.09, 0.09), 0))
        marks = [(s + rng.uniform(-0.04, 0.04), rng.uniform(0.4, 0.55)) for s in (0.26, 0.47, 0.67)]
        stem, axis, wind = reed(foot, lean, height - 0.1, rng.uniform(0, 2 * pi), 430 + k, (LIGHT if k % 3 else STRAW, (GREEN, LIGHT)),
                                marks)
        shells += stem + plume(axis, wind, 5 if k % 3 else 4, 0.17, 0.025, 450 + k * 5, (FLOOR, FLOOR, COAT))
    return wood.place(p, floored(shells), (None, None, 2.3))


def snapped(foot, angle, height, seed):
    """A stem broken with a clean kink: its top hangs down almost to the floor."""
    out = bearing(angle)
    kink = foot + out * 0.05 + UP * height
    end = foot + out * (0.08 + height * 0.62) + UP * 0.1
    tail = [end, end + out * 0.07 - UP * 0.035, end + out * 0.15 - UP * 0.062]
    shells = [tube([foot, foot.lerp(kink, 0.5), kink], [0.0085, 0.0072, 0.0064], 3, seed, STRAW),
              tube([kink - UP * 0.004, kink.lerp(end, 0.5) + out * 0.04] + tail, [0.0064, 0.0052, 0.004, 0.0033, 0.0026], 3,
                   seed + 1, TAN)]
    shells.append(leaf(foot.lerp(kink, 0.55), angle + 2.2, 0.36, 0.013, (STRAW, TAN), droop=1.6))
    return shells + plume(tail, angle, 3, 0.1, 0.009, seed + 2, (DRY, TAN))


@piece("Reeds02")
def winter_reeds():
    """Winter reeds: straw coloured, thin plumes, two stems snapped over."""
    p = Prop("NT_Reeds_02")
    rng = Random(461)
    shells = [crown(0.16, 0.04, 462, (FLOOR, TAN), sides=11)]
    feet = tuft_points(9, 0.13, rng)
    heights = (1.42, 0.0, 1.3, 1.05, 0.0, 1.22, 1.36, 0.92, 1.15)
    for k, (foot, height) in enumerate(zip(feet, heights)):
        if not height:
            shells += snapped(foot, radians(195 if k == 1 else 335), 0.66 if k == 1 else 0.82, 465 + k)
            continue
        lean = Vector((foot.x * 1.3 + rng.uniform(-0.09, 0.09), foot.y * 1.3 + rng.uniform(-0.09, 0.09), 0))
        marks = [(s + rng.uniform(-0.05, 0.05), rng.uniform(0.26, 0.4)) for s in ((0.3, 0.55) if k % 2 else (0.22, 0.45, 0.68))]
        stem, axis, wind = reed(foot, lean, height - 0.1, rng.uniform(0, 2 * pi), 470 + k, (STRAW if k % 3 else TAN, (STRAW, TAN)), marks)
        shells += stem + plume(axis, wind, 4, 0.15, 0.015, 480 + k * 4, (DRY, TAN, DRY))
    return wood.place(p, floored(shells), (None, None, 1.5))


# ---- cattails ----------------------------------------------------------------------------------------------------------------------

def strap(foot, angle, height, lean, bent, half, colours):
    """A strap leaf from the floor: upright, and if `bent` folded over near the top."""
    out = bearing(angle)
    path = [foot, foot + out * lean * 0.25 + UP * height * 0.34, foot + out * lean * 0.6 + UP * height * 0.67]
    if bent:
        path += [foot + out * (lean + 0.03) + UP * height * 0.9, foot + out * (lean + bent) + UP * (height * 0.9 - bent * 0.75)]
    else:
        path += [foot + out * lean * 0.86 + UP * height * 0.86, foot + out * lean * 1.12 + UP * height]
    widths = (half * 0.8, half, half, half * 0.9, half * 0.45)
    return blade(path, widths, bearing(angle + pi / 2 + 0.5), 0.005, colours[0], colours[1], fold=0.6)


def spike(stem_top, way, seed):
    """The brown female spike round the stem's end, a smooth rounded cylinder, and the thin male spike straight on top of it."""
    low = stem_top
    high = low + way * 0.17
    shape = ((0.0, 0.008), (0.012, 0.015), (0.158, 0.015), (0.17, 0.008))
    brown = nat.Shell().loft(wood.wood_rings([low + way * s for s, _ in shape], [r * 1.3 for _, r in shape], 8, seed, rough=0.01), COAT)
    male = tube([high - way * 0.008, high + way * 0.06, high + way * 0.125], [0.0065, 0.0075, 0.0035], 5, seed + 1, TAN)
    return [brown, male]


def foot_of(stem):
    return Vector((*stem[0], 0.015))


def cattail_stem(foot, lean, height, seed):
    """A stiff stem ending in its spikes; `height` is the height of the female spike's foot."""
    low = foot + lean + UP * height
    way = (lean * 0.35 + UP * height).normalized()
    stem = tube([foot, foot + lean * 0.42 + UP * height * 0.5, low + way * 0.012], [0.0095, 0.0082, 0.007], 3, seed, LIGHT)
    return [stem] + spike(low, way, seed + 1), low, way


def straps(count, radius, height, seed, shortest, bent_every):
    rng = Random(seed)
    shells = []
    for k in range(count):
        angle = 2 * pi * k / count + rng.uniform(-0.25, 0.25)
        foot = bearing(angle) * radius * rng.uniform(0.25, 0.9) + UP * (0.011 + 0.0023 * (k % 4))
        tall = height * rng.uniform(shortest, 1.0)
        bent = rng.uniform(0.2, 0.34) if k % bent_every == 1 else 0.0
        colours = (GREEN, LIGHT) if k % 3 else (DEEP, GREEN)
        shells.append(strap(foot, angle, tall, rng.uniform(0.07, 0.24), bent, 0.028, colours))
    return shells


@piece("Cattail01")
def broadleaf_cattail():
    """Broadleaf cattail: five brown spikes on stiff stems among tall strap leaves."""
    p = Prop("NT_Cattail_01")
    shells = [crown(0.14, 0.05, 501, (SOIL, FLOOR), sides=10)]
    stems = (((0.0, 0.0), (0.02, -0.03), 1.705), ((0.07, 0.03), (0.13, 0.05), 1.55), ((-0.065, 0.035), (-0.14, 0.02), 1.62),
             ((0.02, -0.07), (0.05, -0.12), 1.38), ((-0.03, 0.07), (-0.03, 0.12), 1.47))
    for k, (foot, lean, height) in enumerate(stems):
        shells += cattail_stem(Vector((*foot, 0.015)), Vector((*lean, 0)), height, 502 + k * 3)[0]
    shells += straps(14, 0.12, 1.85, 520, 0.66, 5)
    return wood.place(p, floored(shells), (None, None, 2.0))


def fluff(low, way, side, down_stem, seed):
    """The burst side of a spike: a soft rounded lump of cream down swelling out of the brown cylinder, small tufts caught below."""
    rng = Random(seed)
    over = way.cross(side).normalized()
    rings = []
    top = low + way * 0.012                                          # where the stem ends, inside the spike
    for z, r in ((0.012, 0.01), (0.035, 0.034), (0.07, 0.047), (0.11, 0.043), (0.14, 0.031), (0.168, 0.009)):
        middle = low + way * z + side * (0.008 + r * 0.65)
        rings.append([middle + (side * cos(a) + over * sin(a)) * r * rng.uniform(0.9, 1.12)
                      for a in (2 * pi * k / 8 for k in range(8))])
    shells = [nat.Shell().loft(rings, PALE)]
    for down, turn, size in ((0.035, 0.5, 0.012), (0.078, -0.7, 0.009), (0.12, 0.2, 0.007)):
        out = Matrix.Rotation(turn, 3, way) @ side
        centre = top + down_stem * down + out * (0.0055 + size * 0.45)
        levels = [[centre + way * size * h + (out * cos(a) + over * sin(a)) * size * w for a in (0.0, 1.6, 3.1, 4.7)]
                  for h, w in ((-1.3, 0.2), (0.0, 1.0), (1.3, 0.2))]
        shells.append(nat.Shell().loft(levels, PALE))
    return shells


@piece("Cattail02")
def seeding_cattail():
    """A small cattail going to seed: three spikes, one burst into pale fluff."""
    p = Prop("NT_Cattail_02")
    shells = [crown(0.11, 0.045, 541, (SOIL, FLOOR), sides=10)]
    stems = (((0.0, 0.0), (-0.05, -0.02), 1.1), ((0.055, 0.02), (0.15, 0.02), 0.97), ((-0.05, 0.04), (-0.14, 0.06), 0.82))
    for k, (foot, lean, height) in enumerate(stems):
        made, low, way = cattail_stem(Vector((*foot, 0.015)), Vector((*lean, 0)), height, 542 + k * 3)
        shells += made
        if k == 1:
            side = Vector((0.8, -0.6, 0)).normalized()
            shells += fluff(low, way, side, (foot_of(stems[1]) + Vector((*stems[1][1], 0)) * 0.42 + UP * stems[1][2] * 0.5
                                           - low - way * 0.012).normalized(), 560)
    shells += straps(10, 0.095, 1.28, 561, 0.55, 3)
    return wood.place(p, floored(shells), (None, None, 1.4))


# ---- lily pads ---------------------------------------------------------------------------------------------------------------------

def polar(centre, radius, angle, z):
    return Vector((centre[0] + radius * cos(angle), centre[1] + radius * sin(angle), z))


class Pad:
    """A round leaf with a narrow notch to its middle: pale veins radiating from where the notch ends, red-brown edge and underside.
    `lift(angle)` turns the rim up."""

    THICK = 0.006

    def __init__(self, centre, radius, turn, sides=15, veins=7, lift=None, seed=0):
        rng = Random(seed)
        self.centre, self.radius, self.turn = centre, radius, turn
        self.lift = lift or (lambda _a: 0.0)
        self.reach = 0.69 if lift else 0.75                       # how far the veins run from the notch
        self.shell = nat.Shell()
        notch = radians(9)
        angles = [turn + notch + (2 * pi - 2 * notch) * k / (sides - 1) for k in range(sides)]
        wobble = [1 + rng.uniform(-0.035, 0.035) for _ in angles]
        apex = polar(centre, radius * 0.06, turn, self.THICK)
        self.apex = self.shell.vert(apex)
        rim = [self.shell.vert(self.on_rim(a, w, self.THICK)) for a, w in zip(angles, wobble)]
        low = [self.shell.vert(self.on_rim(a, w * 0.985, 0.0)) for a, w in zip(angles, wobble)]
        low_apex = self.shell.vert((apex.x, apex.y, 0.0))
        inner, under = rim, low
        if lift:
            inner = [self.shell.vert(self.flat(a, w, self.THICK)) for a, w in zip(angles, wobble)]
            under = [self.shell.vert(self.flat(a, w, 0.0)) for a, w in zip(angles, wobble)]
        self.top(apex, veins, angles, inner)
        for k in range(sides - 1):
            self.shell.face((rim[k], low[k], low[k + 1], rim[k + 1]), RED)
            if lift:
                self.shell.face((inner[k], rim[k], rim[k + 1], inner[k + 1]), GREEN)
                self.shell.face((under[k], under[k + 1], low[k + 1], low[k]), COAT)
        self.shell.face([low_apex] + under[::-1], COAT)
        for k, sign in ((0, 1), (-1, -1)):
            loop = [self.apex, inner[k]] + ([rim[k], low[k], under[k]] if lift else [under[k]]) + [low_apex]
            self.shell.face(loop[::sign], RED)

    def flat(self, angle, wobble, z):
        """The edge of the flat middle of the pad."""
        return polar(self.centre, self.radius * 0.8 * wobble, angle, z)

    def on_rim(self, angle, wobble, z):
        up = self.lift(angle)
        return polar(self.centre, self.radius * wobble * (1 - up * 4.0), angle, z + up)

    def top(self, apex, veins, angles, inner):
        """The flat middle: a vein is a long thin triangle from a little polygon at the notch's end; the green fills between."""
        shell, z = self.shell, self.THICK
        hub = self.radius * 0.13
        spread = [self.turn + radians(36) + (2 * pi - radians(72)) * j / (veins - 1) for j in range(veins)]
        pairs, tips = [], []
        for a in spread:
            pairs.append([shell.vert(polar((apex.x, apex.y), hub, a + s * radians(15), z)) for s in (-1, 1)])
            tips.append(shell.vert(polar((apex.x, apex.y), self.radius * self.reach, a, z)))
        for (first, second), tip in zip(pairs, tips):
            shell.face((first, tip, second), LIGHT)
        heart = [self.apex] + [i for pair in pairs for i in pair]
        shell.face(heart, LIGHT)
        cuts = [min(range(len(angles)), key=lambda k, at=at: abs(angles[k] - at)) for at in spread]
        shell.face([self.apex] + inner[:cuts[0] + 1] + [tips[0], pairs[0][0]], GREEN)
        for j in range(veins - 1):
            loop = [pairs[j][1], tips[j]] + inner[cuts[j]:cuts[j + 1] + 1] + [tips[j + 1], pairs[j + 1][0]]
            shell.face(loop, GREEN)
        shell.face([self.apex, pairs[-1][1], tips[-1]] + inner[cuts[-1]:], GREEN)


@piece("LilyPad01")
def three_pads():
    """Three lily pads lying apart, turned different ways."""
    p = Prop("NT_LilyPad_01")
    pads = (((-0.075, 0.035), 0.125, radians(215), 16, 8), ((0.148, 0.078), 0.08, radians(20), 14, 7),
            ((0.085, -0.128), 0.098, radians(300), 15, 7))
    shells = [Pad(at, r, turn, sides, veins, seed=601 + k).shell for k, (at, r, turn, sides, veins) in enumerate(pads)]
    return wood.place(p, shells)


@piece("LilyPad02")
def curled_pad():
    """One big pad with its rim curled up on one side, and a rolled young leaf rising beside it."""
    p = Prop("NT_LilyPad_02")

    def lift(angle):
        off = atan2(sin(angle - radians(100)), cos(angle - radians(100)))
        return 0.022 * max(0.0, 1 - (off / radians(100)) ** 2)
    pad = Pad((0.0, 0.0), 0.15, radians(285), 16, 9, lift=lift, seed=611)
    out = polar((0.0, 0.0), 1.0, radians(285), 0.0)              # the way the notch opens: the young leaf rises in it
    stalk = [out * (0.105 + x) + Vector((0, 0, z)) for x, z in ((-0.03, 0.0), (-0.016, 0.022), (0.0, 0.052), (0.008, 0.085), (0.018, 0.122))]
    spear = tube(stalk, [0.0065, 0.0095, 0.016, 0.0115, 0.0025], 7, 612, lambda _s, k: {0: LIGHT, 3: DEEP}.get(k, GREEN))
    runner = tube([out * -0.02 + Vector((0, 0, 0.003)), stalk[0] + Vector((0, 0, 0.004))], [0.0027, 0.0045], 4, 613, COAT)
    return wood.place(p, floored([pad.shell, spear, runner]))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
