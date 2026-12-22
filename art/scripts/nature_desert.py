"""Desert plants: two saguaros, two prickly pears and two tumbleweeds.

Run:  blender --python art/scripts/nature_desert.py
Sizes and parts are in docs/assets/briefs/nature.md. Front is -Y, the foot is on z = 0. Ribs are relief of the saguaro's own surface,
spine dots are small faces in the skin, every pad, fruit, arm and twig is a closed solid.
"""

from math import acos, cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import nature_wood as wood
import nature_plants as plants
from fresh_lib import Prop
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

SKIN, GROOVE, SPINE, FRUIT = "fabric_green", "leaf_dark", "straw", "berry_red"
TAN, OLD, BREAK, WOODY = "tan", "wood_grey", "wood_light", "brown_coat"
OLDPAD = "fabric_brown"
UP = Vector((0, 0, 1))
GOLDEN = 2.399963

PIECES, piece = lib.registry()


def even_fill(shell, every, rings, origin_point, along, over):
    """Delaunay triangles of the face round its holes, which keep to the outline and the hole edges."""
    flat = [Vector(((shell.verts[i] - origin_point).dot(along), (shell.verts[i] - origin_point).dot(over))) for i in every]
    edges, first = [], 0
    for ring in rings:
        edges += [(first + k, first + (k + 1) % len(ring)) for k in range(len(ring))]
        first += len(ring)
    _co, _edges, faces, origin, _e, _f = delaunay_2d_cdt(flat, edges, [list(range(len(rings[0])))], 1, 1e-7)
    made = [[every[origin[k][0]] for k in face] for face in faces]
    return [tri for tri in made if not any(set(tri) <= set(hole) for hole in rings[1:])]


def dotted(shell, index, spots, size, colour=SPINE, even=False):
    """Small triangles of `colour` in the face `index`, at `spots` (points in its plane): the rest of the face is cut round them.
    `even` cuts it into the most even triangles, for a wide face with few dots."""
    loop, base = shell.faces[index]
    pts = [shell.verts[i] for i in loop]
    along = (pts[1] - pts[0]).normalized()
    normal = (pts[1] - pts[0]).cross(pts[-1] - pts[0]).normalized()
    over = normal.cross(along)
    holes = []
    for spot in spots:
        corners = [spot + over * size, spot - over * size * 0.5 + along * size * 0.8, spot - over * size * 0.5 - along * size * 0.8]
        holes.append([shell.vert(c) for c in corners])
    every = list(loop) + [i for hole in holes for i in hole]
    if even:
        made = even_fill(shell, every, [loop] + holes, pts[0], along, over)
    else:
        rings = [[shell.verts[i] for i in ring] for ring in [loop] + holes]
        made = [[every[k] for k in tri] for tri in tessellate_polygon(rings)]
    shell.faces[index] = [made[0], base]
    for tri in made[1:]:
        shell.face(tri, base)
    for hole in holes:
        shell.face(hole, colour)


# ---- saguaros ----------------------------------------------------------------------------------------------------------------------

def ribbed_ring(centre, radius, ribs, side, over):
    """One ring of a fluted column: each rib a narrow crest at the full radius, then a groove."""
    ring = []
    for k in range(ribs):
        for share, reach in ((-0.27, 1.0), (0.27, 1.0), (0.5, 0.8)):
            a = 2 * pi * (k + share) / ribs
            ring.append(centre + (side * cos(a) + over * sin(a)) * radius * reach)
    return ring


def column(path, radii, ribs, side):
    """A fluted tube along `path` (in the plane across `side`) with a domed end. Returns (shell, crest faces per segment)."""
    shell = nat.Shell()
    rows = []
    for i, (pt, radius) in enumerate(zip(path, radii)):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        rows.append([shell.vert(v) for v in ribbed_ring(pt, radius, ribs, side, way.cross(side).normalized())])
    crests = []
    n = ribs * 3
    for a, b in zip(rows, rows[1:]):
        made = [shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), SKIN if k % 3 == 0 else GROOVE) for k in range(n)]
        crests.append(made[::3])
    end = shell.vert(path[-1] + (path[-1] - path[-2]).normalized() * radii[-1] * 0.45)
    for k in range(n):
        shell.face((rows[-1][k], rows[-1][(k + 1) % n], end), SKIN if k % 3 == 0 else GROOVE)
    shell.face(rows[0][::-1], GROOVE)
    return shell, crests


def spines(shell, crests, heights, size):
    """Spine clusters evenly up every second rib top, at the given heights (those clear of a ring)."""
    for faces in crests:
        for index in faces[::2]:
            a, b, c, d = (shell.verts[i] for i in shell.faces[index][0])
            low, high = (a + b) / 2, (c + d) / 2
            span = high.z - low.z
            spots = [low.lerp(high, (z - low.z) / span) for z in heights if span > 0 and low.z + size * 1.3 < z < high.z - size * 1.3]
            if spots:
                dotted(shell, index, spots, size)


def arm(angle, shoulder, out, top, radius):
    """An arm from the trunk's axis: level out, a smooth elbow, then up beside the trunk."""
    way = plants.bearing(angle)
    bend = 0.3
    path = [UP * shoulder, way * (out - bend) + UP * shoulder]
    for turn in (30, 60, 90):
        a = radians(turn)
        path.append(way * (out - bend + sin(a) * bend) + UP * (shoulder + bend - cos(a) * bend))
    low = shoulder + bend
    path += [way * out + UP * (low + (top - low) * 0.75), way * out + UP * (top - 0.14), way * out + UP * (top - 0.06)]
    radii = [radius * k for k in (0.82, 0.8, 0.84, 0.91, 0.97, 1.02, 0.85, 0.52)]
    return column(path, radii, 8, way.cross(UP).normalized())


@piece("CactusSaguaro01")
def saguaro_grown():
    """A grown saguaro: twelve ribs and two arms that leave sideways and turn up at different heights."""
    p = Prop("NT_Cactus_Saguaro_01")
    levels = ((0.0, 0.205), (0.45, 0.215), (1.7, 0.23), (2.9, 0.228), (3.85, 0.215), (4.22, 0.175), (4.4, 0.1))
    trunk, crests = column([UP * z for z, _ in levels], [r for _, r in levels], 12, Vector((1, 0, 0)))
    spines(trunk, crests, [0.2 + 0.48 * j for j in range(9)], 0.028)
    shells = [trunk]
    for angle, shoulder, out, top in ((radians(-8), 2.05, 0.68, 3.75), (radians(232), 2.75, 0.62, 3.65)):
        limb, ridges = arm(angle, shoulder, out, top, 0.15)
        spines(limb, ridges, [shoulder + 0.47 + 0.24 * j for j in range(6)], 0.024)
        shells.append(limb)
    return wood.place(p, shells, (None, None, 4.5))


@piece("CactusSaguaro02")
def saguaro_young():
    """A young saguaro: one ribbed club, widest above the middle."""
    p = Prop("NT_Cactus_Saguaro_02")
    levels = ((0.0, 0.165), (0.4, 0.178), (1.05, 0.23), (1.36, 0.208), (1.51, 0.13))
    trunk, crests = column([UP * z for z, _ in levels], [r for _, r in levels], 12, Vector((1, 0, 0)))
    spines(trunk, crests, [0.13 + 0.2 * j for j in range(7)], 0.017)
    return wood.place(p, [trunk], (None, None, 1.6))


# ---- prickly pears -----------------------------------------------------------------------------------------------------------------

class Pad:
    """A thick oval pad with a bevelled rim, narrow at its foot, with spine dots in a loose diamond on both faces. Faces whose
    middle is under `woody` are old brown wood."""

    def __init__(self, foot, up, normal, size, seed, woody=0.0):
        self.up = up.normalized()
        self.normal = (normal - self.up * normal.dot(self.up)).normalized()
        self.side = self.up.cross(self.normal)
        self.wide, self.tall, self.thick = 0.19 * size, 0.25 * size, 0.042 * size
        self.centre = foot + self.up * self.tall / 2
        rng = Random(seed)
        shape = []
        for k in range(10):
            t = -pi / 2 + 2 * pi * k / 10
            shape.append((cos(t) * (1 + 0.14 * sin(t)) * rng.uniform(0.95, 1.05), sin(t) * rng.uniform(0.97, 1.03)))
        rings = [[self.at(u * scale, v * scale, deep) for u, v in shape] for scale, deep in ((0.74, -0.5), (1.0, 0.0), (0.74, 0.5))]
        self.shell = nat.Shell().loft(rings, lambda s, k: GROOVE if s == 0 and k < 5 else SKIN, caps=(SKIN, SKIN))
        for index, deep in ((len(self.shell.faces) - 2, -0.5), (len(self.shell.faces) - 1, 0.5)):
            spots = [self.at(u + rng.uniform(-0.05, 0.05), v + rng.uniform(-0.05, 0.05), deep)
                     for u, v in ((0.02, 0.3), (-0.24, 0.0), (0.22, -0.1))]
            dotted(self.shell, index, spots, 0.014 * size, even=True)
        for face in self.shell.faces:
            if face[1] != SPINE and sum(self.shell.verts[i].z for i in face[0]) / len(face[0]) < woody:
                face[1] = OLDPAD

    def at(self, u, v, deep):
        """A point of the pad: u across and v along (-1..1 at the rim), deep through (-0.5..0.5)."""
        return self.centre + self.side * u * self.wide / 2 + self.up * v * self.tall / 2 + self.normal * deep * self.thick

    def rim(self, degrees):
        """The point on the rim at `degrees` (90 is the top) and the way out of the pad there."""
        t = radians(degrees)
        point = self.at(cos(t) * (1 + 0.14 * sin(t)), sin(t), 0)
        return point, (self.side * cos(t) + self.up * sin(t)).normalized()


def clear(pad, pads, parent):
    """Whether `pad` crosses no pad but the one it grows from."""
    return not any(other is not parent and nat.overlaps(pad.shell.verts, other.shell.verts) for other in pads)


def upright_child(pads, parent, degrees, size, turn, rng, seed):
    """A pad from a parent's rim near `degrees`, facing front or back turned about `turn`, clear of every other pad and in the dome."""
    for _ in range(300):
        point, out = parent.rim(degrees + rng.uniform(-22, 22))
        up = (out + UP * rng.uniform(0.2, 1.3) + Vector((0, rng.uniform(-0.9, 0.9), 0))).normalized()
        face = plants.bearing(radians(270 + turn + rng.uniform(-10, 10)))
        pad = Pad(point - up * 0.03, up, face, size, seed)
        top = pad.centre + up * pad.tall / 2
        inside = (top.x / 0.57) ** 2 + (top.y / 0.42) ** 2 + (top.z / 0.9) ** 2 < 1.0
        if inside and pad.centre.z > parent.centre.z - 0.02 and clear(pad, pads, parent):
            return pad
    raise ValueError(f"no room for pad {len(pads)}")


def fruit(pad, degrees, seed):
    """A red egg-shaped fruit standing on a pad's rim."""
    point, out = pad.rim(degrees)
    way = (out + UP * 0.35).normalized()
    base = point - way * 0.012
    rings = wood.wood_rings([base + way * s for s in (0.0, 0.034, 0.068)], [0.013, 0.027, 0.016], 5, seed, rough=0.02)
    return nat.Shell().loft(rings, FRUIT, caps=(FRUIT, WOODY))


def pear_base(x, y, lean, turn, size, seed, woody=0.05):
    """A first pad, standing in the ground: its narrow end below the floor, to be cut flat."""
    up = Vector(lean).normalized()
    return Pad(Vector((x, y, 0.0)) - up * 0.035, up, plants.bearing(radians(turn)), size, seed, woody=woody)


@piece("CactusPricklyPear01")
def pricklypear_upright():
    """An upright prickly pear: three big pads in the ground, nine growing from their rims into a dome, rows of red fruit."""
    p = Prop("NT_Cactus_PricklyPear_01")
    rng = Random(710)
    pads = [pear_base(0.0, -0.02, (0.05, -0.38, 0.92), 292, 1.12, 711, woody=0.11),
            pear_base(-0.06, 0.01, (-0.52, 0.34, 0.8), 248, 1.12, 712),
            pear_base(0.06, 0.015, (0.55, 0.28, 0.8), 278, 1.12, 713)]
    #        parent, rim angle, size, turn
    plan = ((0, 62, 1.04, -35), (0, 122, 1.0, 30), (1, 135, 1.04, 45), (1, 70, 0.96, -28), (2, 45, 1.04, -45), (2, 112, 0.98, 25),
            (3, 90, 0.96, 40), (5, 65, 0.94, -30), (7, 100, 0.94, 35))
    for k, (parent, degrees, size, turn) in enumerate(plan):
        pads.append(upright_child(pads, pads[parent], degrees, size, turn, rng, 714 + k))
    shells = [pad.shell for pad in pads]
    crowned = sorted(range(3, len(pads)), key=lambda i: -pads[i].centre.z)
    free = [i for i in crowned if i not in [parent for parent, *_ in plan]]
    for k, (i, row) in enumerate(zip(free, ((56, 90, 124), (73, 108), (60, 94, 128), (78, 112)))):
        shells += [fruit(pads[i], degrees, 730 + 5 * k + j) for j, degrees in enumerate(row)]
    return wood.place(p, plants.floored(shells), (1.1, None, 0.9))


def creeping_child(pads, parent, size, rng, seed):
    """A pad leaning 20 to 50 degrees from the ground, growing from a parent's rim, clear of the others."""
    for attempt in range(600):
        point, out = parent.rim(rng.uniform(-30, 210))
        flat = Vector((out.x, out.y, 0)).normalized()
        lean = radians(rng.uniform(20, 48))
        up = flat * cos(lean) + UP * sin(lean)
        face = Matrix.Rotation(radians(rng.uniform(-35, 35)), 3, up) @ (UP - up * up.z)
        pad = Pad(point - up * 0.03, up, face, size, seed)
        low, top = min(v.z for v in pad.shell.verts), max(v.z for v in pad.shell.verts)
        if -0.05 < low and (low < 0.015 or attempt > 400) and top < 0.34 and Vector((pad.centre.x, pad.centre.y * 1.4)).length < 0.42 and clear(pad, pads, parent):
            return pad
    return None


@piece("CactusPricklyPear02")
def pricklypear_low():
    """A low creeping prickly pear: a mat of nine pads leaning along the ground, no fruit."""
    p = Prop("NT_Cactus_PricklyPear_02")
    rng = Random(740)
    pads = [pear_base(-0.02, 0.0, (-0.75, -0.3, 0.6), 290, 1.1, 741), pear_base(0.02, 0.005, (0.78, 0.25, 0.55), 215, 1.1, 742)]
    tries = 0
    while len(pads) < 9 and tries < 40:
        parent = pads[tries % len(pads)]
        pad = creeping_child(pads, parent, rng.uniform(0.92, 1.08), rng, 743 + tries)
        pads += [pad] if pad else []
        tries += 1
    return wood.place(p, plants.floored([pad.shell for pad in pads]), (0.8, None, 0.35))


# ---- tumbleweeds -------------------------------------------------------------------------------------------------------------------

class Weed:
    """Twigs filling a globe of radius 1 centred on the origin, the root at the bottom: paths, to be shaped and then made into tubes.
    Stems curve from the root and fork early; short twigs from the nearest wood fill the outer third, a few reach across inside."""

    def __init__(self, stems, twigs, seed):
        self.rng = Random(seed)
        self.twigs = []                                          # (points, radii, colour, anchor)
        self.wood = []                                           # (point, anchor): anchor is (twig, segment, share)
        self.ends = []                                           # where the main stems stop
        for k in range(stems):
            height = 0.95 - 1.55 * (k + 0.5) / stems
            self.main(k * GOLDEN + self.rng.uniform(-0.2, 0.2), pi - acos(height), k)
        self.cap()
        self.fill(twigs, (0.76, 1.02), (0.13, 0.27), 0.011)
        self.fill(twigs // 12, (0.3, 0.6), (0.2, 0.34), 0.012)

    def point(self, angle, down, reach):
        """A point `reach` from the middle, `down` radians round from the bottom."""
        return Vector((sin(down) * cos(angle), sin(down) * sin(angle), -cos(down))) * reach

    def stem(self, points, radii, colour, anchor=None):
        """Add a twig; twigs to come can start along it. Returns its number."""
        number = len(self.twigs)
        self.twigs.append((points, radii, colour, anchor))
        for i, (a, b) in enumerate(zip(points, points[1:])):
            self.wood += [(a.lerp(b, t), (number, i, t)) for t in (0.25, 0.5, 0.75, 1.0)]
        return number

    def main(self, angle, down, k):
        """A stem curving out from the root and round toward the surface, forking at its first joint."""
        swirl = (k % 2 * 2 - 1) * self.rng.uniform(0.3, 0.7)
        points = [self.point(angle + swirl * t, down * t, 0.84 - 0.24 * sin(pi * t) - 0.02 * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        points[0] += plants.bearing(angle) * 0.022 + UP * 0.004 * (k % 3)         # the stems leave the root side by side
        number = self.stem(points, [0.03, 0.024, 0.019, 0.015, 0.011], OLD if k % 3 == 0 else TAN)
        turn = angle - swirl * 1.4
        self.ends.append((points[4], (number, 3, 1.0), angle + swirl))
        branch = [points[1]] + [self.point(turn - swirl * t, down * (0.25 + 0.6 * t), 0.66 + 0.18 * t) for t in (0.2, 0.55, 0.95)]
        self.stem(branch, [0.018, 0.015, 0.013, 0.01], TAN, (number, 0, 1.0))

    def cap(self):
        """The highest stems carry on over the top, so the globe is closed above."""
        for i, (start, anchor, angle) in enumerate(sorted(self.ends, key=lambda e: -e[0].z)[:5]):
            far = self.point(angle + 2.2 + 0.5 * i, pi - self.rng.uniform(0.3, 0.7), 0.86)
            over = start.lerp(far, 0.5)
            self.stem([start, over.normalized() * 0.93, far], [0.011, 0.0095, 0.008], TAN, anchor)

    def fill(self, count, shell, lengths, radius):
        """Short twigs toward `count` places spread over the globe, each from the nearest wood."""
        rng = self.rng
        for k in range(count):
            z = -0.93 + 1.93 * (k + 0.5) / count                  # bottom up, so the wood climbs with the twigs
            angle = k * GOLDEN + rng.uniform(-0.3, 0.3)
            target = self.point(angle, pi - acos(z), rng.uniform(*shell))
            start, anchor = rng.choice(sorted(self.wood, key=lambda w, to=target: abs((w[0] - to).length - 0.19))[:4])
            way = (target - start).normalized()
            end = start + way * rng.uniform(*lengths)
            end *= min(1.0, 1.04 / end.length)
            number = len(self.twigs)
            self.twigs.append(([start, end], [radius, radius * 0.8], SPINE if k % 4 else TAN, anchor))
            if k % 2 == 0:
                self.wood.append((start.lerp(end, 0.6), (number, 0, 0.6)))

    def shells(self, shape, floor):
        """Tubes through the shaped paths; nothing goes below `floor`, so the lowest twigs all rest on it."""
        out, paths = [], []
        for i, (points, radii, colour, anchor) in enumerate(self.twigs):
            path = [shape(pt) for pt in points]
            for pt, radius in zip(path, radii):
                pt.z = max(pt.z, floor + radius)
            if anchor:
                parent, segment, share = anchor
                path[0] = paths[parent][segment].lerp(paths[parent][segment + 1], share)
            paths.append(path)
            thick = 1 + 0.05 * (i % 4)                             # no two twigs from a fork share a face
            out.append(plants.tube(path, [r * thick for r in radii], 3, i, colour))
        return out


def spread(count, lowest):
    """`count` directions spread evenly (a Fibonacci sphere) from the top down to the height `lowest` of a globe of radius 1."""
    out = []
    for k in range(count):
        z = 1 - (1 - lowest) * (k + 0.5) / count
        out.append(Vector((cos(k * GOLDEN) * (1 - z * z) ** 0.5, sin(k * GOLDEN) * (1 - z * z) ** 0.5, z)))
    return out


class Radial(Weed):
    """A round weed: stems run from the root through the inside to places all over the globe, fork twice into twigs that end on the
    surface, and short shoots lie along it between the tips."""

    def __init__(self, stems, twigs, sprigs, seed):
        self.rng = Random(seed)
        self.twigs, self.wood = [], []
        self.ROOT = Vector((0, 0, -0.82))
        forks = []                                               # [point, anchor, twigs still to grow]
        for k, way in enumerate(spread(stems, -0.55)):
            forks += self.ray(way * self.rng.uniform(0.9, 0.98), k)
        made = [self.twig(forks, way, k) for k, way in enumerate(spread(twigs, -0.86))]
        for k, way in enumerate(spread(sprigs, -0.8)):
            self.sprig(made, way, k)

    def ray(self, end, k):
        """One stem, nearly straight with a slight curve; returns its two forks."""
        bow = end.orthogonal().normalized()
        bow.rotate(Matrix.Rotation(k * GOLDEN, 3, (end - self.ROOT).normalized()))
        start = self.ROOT + Vector((end.x, end.y, 0)).normalized() * 0.025 + UP * 0.004 * (k % 3)
        points = [start] + [start.lerp(end, t) + bow * 0.09 * sin(pi * t) for t in (0.45, 0.7)] + [end]
        number = self.stem(points, [0.028, 0.019, 0.015, 0.01], OLD if k % 3 == 0 else TAN)
        return [[points[i], (number, i - 1, 1.0), 4] for i in (1, 2)]

    def twig(self, forks, way, k):
        """A crooked twig to the surface toward `way`, from the nearest fork that has one left."""
        end = way * self.rng.uniform(0.92, 1.02)
        fork = min((f for f in forks if f[2]), key=lambda f: (f[0] - end).length)
        fork[2] -= 1
        middle = fork[0].lerp(end, 0.55) + Vector([self.rng.uniform(-0.09, 0.09) for _ in range(3)])
        number = self.stem([fork[0], middle, end], [0.014, 0.012, 0.0095], SPINE if k % 4 else TAN, fork[1])
        return middle, end, number

    def sprig(self, made, way, k):
        """A short shoot lying along the surface from a twig's end, so the tips knit into a round outside."""
        _, end, number = min(made, key=lambda m: (m[1] - way * 0.97).length)
        along = way * 0.97 - end
        along -= end.normalized() * along.dot(end.normalized())
        if along.length < 0.02:
            along = end.orthogonal()
        along.rotate(Matrix.Rotation(self.rng.uniform(-0.9, 0.9), 3, end.normalized()))
        tip = (end + along.normalized() * self.rng.uniform(0.17, 0.25)).normalized() * end.length
        self.twigs.append(([end, tip], [0.0105, 0.009], SPINE if k % 3 else TAN, (number, 1, 1.0)))


def root(start, way, length, thick, seed):
    """The short root, snapped off: a stub with a pale torn end."""
    end = start + way.normalized() * length
    rings = wood.wood_rings([start - way.normalized() * 0.04, start.lerp(end, 0.5), end], [thick * 0.8, thick, thick * 0.85], 5,
                            seed, rough=0.18)
    return nat.Shell().loft(rings, OLD, caps=(OLD, BREAK))


@piece("Tumbleweed01")
def tumbleweed_round():
    """A round tumbleweed: an airy globe of forking dry stems, resting on its lowest twigs."""
    p = Prop("NT_Tumbleweed_01")
    weed = Radial(14, 80, 68, 759)
    shells = weed.shells(lambda pt: pt.copy(), -0.93)
    shells.append(root(Vector((0, 0, -0.82)), Vector((-0.5, -0.4, -0.25)), 0.17, 0.04, 752))
    low = min(v.z for shell in shells for v in shell.verts)
    for shell in shells:
        for v in shell.verts:
            v.z -= low
    return wood.place(p, shells, (0.7, 0.7, 0.7))


@piece("Tumbleweed02")
def tumbleweed_flattened():
    """A wind-flattened tumbleweed: a ball of forking stems pressed in on one side, the snapped root showing."""
    p = Prop("NT_Tumbleweed_02")
    weed = Radial(13, 76, 58, 766)
    turn = Matrix.Rotation(radians(105), 3, "Y")                  # tumbled over: the snapped root is out to one side

    def shape(pt):
        out = turn @ pt
        if out.z < -0.45:                                        # the side it has lain on is pressed flat
            out.z = -0.45 + (out.z + 0.45) * 0.3
        return out
    shells = weed.shells(shape, -0.6)
    start = shape(Vector((0, 0, -0.82)))
    way = start.normalized()
    shells.append(root(start - way * 0.01, way + Vector((0, -0.2, -0.1)), 0.2, 0.05, 763))
    low = min(v.z for shell in shells for v in shell.verts)
    for shell in shells:
        for v in shell.verts:
            v.z -= low
    return wood.place(p, shells, (0.82, 0.76, 0.62))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
