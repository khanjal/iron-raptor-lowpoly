"""Dead wood: fallen and hollow logs, stumps, branches, two woodpiles and driftwood.

Run:  blender --python art/scripts/nature_wood.py
Sizes and parts are in docs/assets/briefs/nature.md. Front is -Y, the foot is on z = 0. Every trunk, limb and root is a closed solid
lofted along its own crooked axis; rings, moss and bark strips are colours of faces in the surface.
"""

from math import atan2, cos, pi, radians, sin, sqrt
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop
from mathutils import Matrix, Quaternion, Vector

BARK, RIDGE, CUT, RING, HEART, MOSS = "bark", "log", "wood_light", "teddy", "dark_brown", "grass"
SILVER, SHADE = "wood_grey", "dead_wood"
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


# ---- shared shapes -----------------------------------------------------------------------------------------------------------------

def wood_rings(path, radii, n, seed, rough=0.07, phase=0.0):
    """Uneven rings of n corners round a crooked path; corner 0 is to the side and a quarter turn on is up. The same corner is in or
    out the whole way, so the faces run as long planes."""
    rng = Random(seed)
    flute = [1 + rng.uniform(-rough, rough) for _ in range(n)]
    path = [Vector(pt) for pt in path]
    rings, side = [], None
    for i, (pt, radius) in enumerate(zip(path, radii)):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = UP.cross(way) if abs(way.z) < 0.95 else Vector((0, 1, 0))
        side = (side - way * side.dot(way)).normalized()
        over = way.cross(side)
        ring = []
        for k in range(n):
            a = 2 * pi * k / n + phase
            r = radius * flute[k] * (1 + rng.uniform(-rough, rough) * 0.4)
            ring.append(pt + side * cos(a) * r + over * sin(a) * r)
        rings.append(ring)
    return rings


def grounded(rings):
    """Flatten what would go below the floor, so the wood rests along its length."""
    for ring in rings:
        for pt in ring:
            pt.z = max(pt.z, 0.0)
    return rings


def strips(n, segments, seed, base=BARK, other=RIDGE, every=3):
    """Every third strip in the second colour, each starting and stopping at its own place."""
    rng = Random(seed)
    spans = {}
    for k in range(0, n, every):
        first = rng.randrange(0, max(1, segments - 1))
        spans[k] = (first, rng.randrange(first + max(1, segments // 2), segments + 2))

    def colour(segment, k):
        first, last = spans.get(k, (0, 0))
        return other if first <= segment < last else base
    return colour


def _along(corners, t):
    """The point `t` (0..1) of the way round a polygon, counted in corners."""
    n = len(corners)
    s = t * n
    i = int(s) % n
    return corners[i].lerp(corners[(i + 1) % n], s - int(s))


def _band(shell, outer, inner, colour):
    """Triangles filling the flat band between two loops that run the same way round."""
    a, b = max(1, len(outer)), max(1, len(inner))
    i = j = 0
    while i < a or j < b:
        if i < a and (j >= b or (i + 1) / a <= (j + 1) / b):
            shell.face((outer[i], outer[(i + 1) % a], inner[j % b]), colour)
            i += 1
        else:
            shell.face((inner[(j + 1) % b], inner[j % b], outer[i % a]), colour)
            j += 1


def growth_rings(shell, index, bands, heart, shift=(0.0, 0.0, 0.0)):
    """Split the flat face `index` into bands (colour, share of its size, corners) round a heart set off the middle by `shift`."""
    loop = list(shell.faces[index][0])
    corners = [shell.verts[i].copy() for i in loop]
    middle = sum(corners, Vector()) / len(corners)
    now = loop
    for colour, share, count in bands:
        centre = middle + Vector(shift) * (1 - share)
        inner = [shell.vert(centre.lerp(_along(corners, k / count) + centre - middle, share)) for k in range(count)]
        _band(shell, now, inner, colour)
        now = inner
    shell.faces[index] = [now, heart]


def end_bands(n, mid=6, core=5):
    """Bark edge, pale wood, a tan ring, pale wood: what lies between the outline and the heart of a sawn end."""
    return ((BARK, 0.86, n), (CUT, 0.66, mid), (RING, 0.44, mid), (CUT, 0.22, core))


def limb(path, radii, n, seed, colour, tips=None, rough=0.08, floor=True):
    """A branch, root or arm: one closed shell along `path`, its last end coloured `tips` (the joint end is buried)."""
    rings = wood_rings(path, radii, n, seed, rough=rough)
    if floor:
        grounded(rings)
    first = colour(0, 0) if callable(colour) else colour
    return nat.Shell().loft(rings, colour, caps=(first, tips or first))


def stub(at, way, reach, radius, seed, n=6):
    """A broken branch stub growing out of the trunk from its axis at `at`: a thick collar, a pale end."""
    at, way = Vector(at), Vector(way).normalized()
    path = [at, at + way * reach[0], at + way * reach[1]]
    shell = limb(path, (radius * 1.65, radius * 1.45, radius), n, seed, BARK, tips=BARK, floor=False)
    growth_rings(shell, len(shell.faces) - 1, ((BARK, 0.8, n),), CUT)
    return shell


def splinters(shell, n, way, lengths, pull, core, colours):
    """Turn the last end of a loft into torn wood: each corner of the last ring runs on by its length along `way` (long ones are
    splinters), and the torn face falls from them to a point `core` along it. `colours` are (outer faces by corner, torn faces)."""
    base = list(range(len(shell.verts) - n, len(shell.verts)))
    shell.faces.pop()
    way = Vector(way)
    middle = sum((shell.verts[i] for i in base), Vector()) / n
    tips = [shell.vert(middle + (shell.verts[i] - middle) * shrink + way * length)
            for i, length, shrink in zip(base, lengths, pull)]
    heart = shell.vert(middle + way * core)
    outer, torn = colours
    for k in range(n):
        j = (k + 1) % n
        shell.face((base[k], base[j], tips[j]), outer[k % len(outer)])
        shell.face((base[k], tips[j], tips[k]), outer[k % len(outer)])
        shell.face((tips[k], tips[j], heart), torn[k % len(torn)])
    return shell


def torn_end(shell, n, way, lengths, seed):
    """Turn the last end of a loft into a broken one: a blunt splinter over every side of the last ring, `lengths` long along `way`,
    and inside them a broken face, roughly flat and uneven."""
    rng = Random(seed)
    base = list(range(len(shell.verts) - n, len(shell.verts)))
    shell.faces.pop()
    way = Vector(way)
    middle = sum((shell.verts[i] for i in base), Vector()) / n
    tips, inner = [], []
    for k in range(n):
        edge = (shell.verts[base[k]] + shell.verts[base[(k + 1) % n]]) / 2
        tips.append(shell.vert(middle + (edge - middle) * rng.uniform(0.92, 0.99) + way * lengths[k]))
        inner.append(shell.vert(middle.lerp(shell.verts[base[k]], rng.uniform(0.55, 0.68)) + way * rng.uniform(0.0, 0.035)))
    heart = shell.vert(middle + way * 0.015)
    for k in range(n):
        j = (k + 1) % n
        shell.face((base[k], base[j], tips[k]), (CUT, BARK, CUT)[k % 3])
        shell.face((base[k], tips[k], inner[k]), CUT)
        shell.face((tips[k], inner[j], inner[k]), (RING, CUT)[k % 2])
        shell.face((tips[k], base[j], inner[j]), CUT)
        shell.face((inner[k], inner[j], heart), CUT)
    return shell


def place(p, shells, size=(None, None, None), mirror=False):
    """Centre the model's footprint, stretch the axes the brief gives a size for, and add it to the prop. `mirror` swaps left and
    right, to turn the telling end toward the thumbnail's camera."""
    points = [pt for shell in shells for pt in shell.verts]
    for pt in points:
        pt.x = -pt.x if mirror else pt.x
    lo = [min(pt[i] for pt in points) for i in range(3)]
    hi = [max(pt[i] for pt in points) for i in range(3)]
    target = [size[i] or hi[i] - lo[i] for i in range(3)]
    nat.fit(points, target)
    for shell in shells:
        shell.commit(p)
    return p


# ---- logs --------------------------------------------------------------------------------------------------------------------------

@piece("Log01")
def log_sawn():
    """A fallen trunk, sawn at both ends, a little crooked, with two branch stubs."""
    p = Prop("NT_Log_01")
    path = ((-1.2, 0.0, 0.17), (-0.55, -0.035, 0.168), (0.05, 0.015, 0.165), (0.62, 0.05, 0.16), (1.2, 0.01, 0.155))
    rings = wood_rings(path, (0.2, 0.18, 0.183, 0.165, 0.163), 10, 201, phase=pi / 10)
    for ring, pt in ((rings[0], path[0]), (rings[-1], path[-1])):
        for corner in ring:
            corner.x = pt[0]
    trunk = nat.Shell().loft(grounded(rings), strips(10, 4, 3), caps=(BARK, BARK))
    end = len(trunk.faces) - 2
    growth_rings(trunk, end, end_bands(10), HEART, (0, 0.025, -0.02))
    growth_rings(trunk, end + 1, end_bands(10), HEART, (0, -0.02, 0.018))
    shells = [trunk, stub((-0.5, -0.03, 0.165), (0.65, -0.714, 0.26), (0.2, 0.39), 0.07, 202),
              stub((0.42, 0.04, 0.16), (0.6, 0.27, 0.75), (0.19, 0.29), 0.042, 203)]
    return place(p, shells, (2.4, None, None))


def mossy(n, seed):
    """Bark strips with moss lying along the top in patches of uneven length."""
    bark = strips(n, 6, seed)
    # corners count round from the front (-Y is n / 2); the faces from corner 1 to 3 look up
    patches = {1: range(1, 4), 2: range(0, 6), 3: range(2, 5)}

    def colour(segment, k):
        return MOSS if segment in patches.get(k, ()) else bark(segment, k)
    return colour


@piece("Log02")
def log_rotting():
    """A rotting trunk, bent in the middle, torn into splinters at one end, moss along its top."""
    p = Prop("NT_Log_02")
    path = ((0.85, -0.07, 0.19), (0.5, 0.0, 0.19), (0.14, 0.1, 0.195), (-0.2, 0.075, 0.19), (-0.45, 0.0, 0.19), (-0.62, -0.035, 0.19))
    rings = wood_rings(path, (0.215, 0.195, 0.225, 0.2, 0.212, 0.205), 10, 211, rough=0.09)
    for corner in rings[0]:
        corner.x = path[0][0]
    trunk = nat.Shell().loft(grounded(rings), mossy(10, 4), caps=(BARK, BARK))
    sawn = len(trunk.faces) - 2
    # the splinters over the ten sides, longest below (sides 5 to 8)
    torn_end(trunk, 10, (-1, 0, 0), (0.07, 0.12, 0.03, 0.1, 0.05, 0.13, 0.16, 0.12, 0.15, 0.09), 213)
    growth_rings(trunk, sawn, end_bands(10), HEART, (0, 0.02, -0.02))
    for pt in trunk.verts:
        pt.z = max(pt.z, 0.0)
    broken = stub((0.3, 0.05, 0.19), (-0.3, -0.62, 0.72), (0.23, 0.34), 0.065, 212)
    return place(p, [trunk, broken], (1.7, None, None), mirror=True)


# ---- hollow logs ---------------------------------------------------------------------------------------------------------------------

def tube_shell(rows, colours):
    """One closed shell between an outside and an inside: `rows` is (outer rings, inner rings), joined at both ends by a broken
    rim."""
    shell = nat.Shell()
    outer, inner = [[[shell.vert(pt) for pt in ring] for ring in rings] for rings in rows]
    n = len(outer[0])
    skin, lining, rim = colours
    for k in range(n):
        j = (k + 1) % n
        for s in range(len(outer) - 1):
            shell.face((outer[s][k], outer[s][j], outer[s + 1][j], outer[s + 1][k]), skin(s, k))
            shell.face((inner[s][k], inner[s][j], inner[s + 1][j], inner[s + 1][k]), lining)
        for end in (0, -1):
            _rim(shell, (outer[end][k], outer[end][j]), (inner[end][k], inner[end][j]), rim)
    return shell


def _rim(shell, outer, inner, colours):
    """The broken edge of a wall from the outside's edge to the inside's: a line of bark, then pale wood."""
    bark_edge, wood = colours
    mid = []
    for a, b in zip(outer, inner):
        point = shell.verts[a].lerp(shell.verts[b], 0.22)
        near = next((i for i, v in enumerate(shell.verts) if (v - point).length < 1e-6), None)
        mid.append(shell.vert(point) if near is None else near)
    shell.face((outer[0], outer[1], mid[1], mid[0]), bark_edge)
    shell.face((mid[0], mid[1], inner[1], inner[0]), wood)


def hollow_rings(xs, path_z, radii, n, seed, jag):
    """Outside and inside rings along X; `jag` gives, for a station, how far each corner sits along the axis from it."""
    path = [(x, 0.012 * sin(i * 2.1), path_z) for i, x in enumerate(xs)]
    out = []
    for radius_list, rough in zip(radii, (0.06, 0.05)):
        rings = wood_rings(path, radius_list, n, seed, rough=rough, phase=pi / n)
        for i, ring in enumerate(rings):
            for k, pt in enumerate(ring):
                pt.x = xs[i] + jag.get(i, (0,) * n)[k]
        out.append(grounded(rings))
    return out


@piece("HollowLog01")
def hollow_open():
    """A hollow trunk open right through, with thin uneven rims and a dark inside."""
    p = Prop("NT_HollowLog_01")
    n, xs = 12, (-0.8, -0.38, 0.05, 0.45, 0.8)
    rng = Random(221)
    jag = {i: tuple(rng.uniform(-0.06, 0.03) for _ in range(n)) for i in (0, 4)}
    jag[4] = tuple(-x for x in jag[4])
    radii = ((0.29, 0.272, 0.275, 0.262, 0.27), (0.215, 0.19, 0.195, 0.19, 0.198))
    rows = hollow_rings(xs, 0.255, radii, n, 222, jag)
    shell = tube_shell(rows, (strips(n, 4, 5), HEART, (BARK, CUT)))
    return place(p, [shell], (1.6, None, None))


# how far from the middle toward the left end each side of HollowLog_02 still reaches, by its corner (corner 2 is just behind
# the top, 3 just in front of it): the tear falls from the top to half height over the last third, in blunt teeth
TEAR = {2: 0.3, 3: 0.19, 1: 0.27, 4: 0.46, 0: 0.54, 5: 0.34, 11: 0.5, 6: 0.63}


@piece("HollowLog02")
def hollow_broken():
    """A hollow trunk whose top has torn away along a slope over one end, leaving a trough with a ragged edge."""
    p = Prop("NT_HollowLog_02")
    n, xs = 12, (-0.65, -0.22, 0.21, 0.65)
    rng = Random(231)
    jag = {0: [], 1: [], 3: [rng.uniform(-0.04, 0.03) for _ in range(n)]}
    for k in range(n):
        start = -TEAR.get(k, 0.65 - rng.uniform(0.0, 0.035))
        jag[0].append(start - xs[0])
        jag[1].append(start + (xs[-1] - start) / 3 - xs[1])
    jag[2] = [(-TEAR.get(k, 0.65) + 2 * (xs[-1] + TEAR.get(k, 0.65)) / 3) - xs[2] for k in range(n)]
    radii = ((0.29, 0.272, 0.28, 0.268), (0.215, 0.195, 0.2, 0.192))
    rows = hollow_rings(xs, 0.255, radii, n, 232, jag)
    shell = tube_shell(rows, (strips(n, 3, 7), HEART, (BARK, CUT)))
    return place(p, [shell], (1.3, None, None), mirror=True)


# ---- stumps ------------------------------------------------------------------------------------------------------------------------

# the corners between one root and the next: (degrees from the root's line, how far of the root's length it reaches at each level)
ROOT_CORNERS = ((-36, (0.0, 0.0, 0.0, 0.0)), (-13, (0.5, 0.38, 0.14, 0.02)), (0, (1.0, 0.8, 0.3, 0.05)), (13, (0.55, 0.42, 0.16, 0.02)))
# height of each level at a valley, a flank and the root's own ridge
LEVELS = ((0.0, 0.0, 0.0), (0.06, 0.04, 0.05), (0.13, 0.115, 0.135), (0.24, 0.24, 0.25))
FLARE = (1.05, 1.02, 1.0, 0.96)


def root_rings(radius, roots, seed):
    """The rings of a stump's foot, five roots as lobes of its outline running out and down to the floor. `roots` is (degrees, length)."""
    rng = Random(seed)
    corners = []
    for angle, length in roots:
        for slot, (turn, reach) in enumerate(ROOT_CORNERS):
            corners.append((radians(angle + turn + rng.uniform(-3, 3)), length, reach, (0, 1, 2, 1)[slot],
                            1 + rng.uniform(-0.07, 0.07)))
    rings = []
    for level, heights in enumerate(LEVELS):
        ring = []
        for a, length, reach, kind, shake in corners:
            r = radius * FLARE[level] * shake + length * reach[level]
            ring.append(Vector((r * cos(a), r * sin(a), heights[kind])))
        rings.append(ring)
    return rings


def crown_ring(rings, radius, z, lean=(0.0, 0.0)):
    """A plain ring above the roots, its corners at the same bearings as the ring below."""
    ring = []
    mean = sum(Vector((c.x, c.y)).length for c in rings[-1]) / len(rings[-1])
    for pt in rings[-1]:
        a = atan2(pt.y, pt.x)
        r = radius * Vector((pt.x, pt.y)).length / mean
        ring.append(Vector((r * cos(a) + lean[0], r * sin(a) + lean[1], z)))
    return ring


# a root's rings from the floor up: (share of its reach, height along its ridge, height at its foot's corners)
ROOT_LEVELS = ((1.0, 0.0, 0.0), (0.98, 0.027, 0.022), (0.45, 0.095, 0.07), (0.07, 0.2, 0.175))


def root_outline(radius, root, level):
    """The corners of one root at one level, counter-clockwise: the wide foot where it runs into the trunk, its narrow end and the
    wide foot again. `root` is (degrees, length, half width of the end, forked)."""
    angle, length, half, forked = root
    share, ridge, foot = ROOT_LEVELS[level]
    way = Vector((cos(radians(angle)), sin(radians(angle))))
    across = Vector((-way.y, way.x))
    end = way * (radius + length * share)
    if forked:
        notch = way * (radius + length * share * 0.45)
        tips = [end - across * 0.1, end - across * 0.05, notch, end * 0.9 + across * 0.05, end * 0.9 + across * 0.1]
    else:
        tips = [end - across * half, end + across * half]
    base = way * (radius * 0.97 + length * share * 0.1)
    wide = across * half * 2.5 * (1 - 0.07 * level)
    heights = [foot] + [ridge] * len(tips) + [foot]
    return [Vector((pt.x, pt.y, z)) for pt, z in zip([base - wide] + tips + [base + wide], heights)]


def webbed_roots(radius, roots):
    """The rings of a sawn stump's foot: each root widens into the trunk, with a hollow web to the next."""
    return [[pt for root in roots for pt in root_outline(radius, root, level)] for level in range(len(ROOT_LEVELS))]


def felling_step(shell, face, line, step):
    """Raise the narrow strip of the sawn face `face` that lies beyond y = `line` by `step`; returns the face in front of it."""
    loop = list(shell.faces[face][0])
    n = len(loop)
    back = {i for i, index in enumerate(loop) if shell.verts[index].y > line}
    first = next(i for i in back if (i - 1) % n not in back)
    a, b = (first - 1) % n, (first + len(back)) % n
    for i, inner in ((a, first), (b, (b - 1) % n)):          # slid along the outline, not out of it, to where it crosses the line
        here, there = shell.verts[loop[i]], shell.verts[loop[inner]]
        shell.verts[loop[i]] = here.lerp(there, (line - here.y) / (there.y - here.y))
    strip = [loop[(a + k) % n] for k in range(len(back) + 2)]
    front = [loop[(b + k) % n] for k in range(n - len(back))]
    high = [shell.vert(shell.verts[i] + Vector((0, 0, step))) for i in strip]
    for k in range(len(strip)):
        j = (k + 1) % len(strip)
        shell.face((strip[k], strip[j], high[j], high[k]), RING)
    shell.face(high, CUT)
    shell.faces[face] = [front, CUT]
    return face


@piece("Stump01")
def stump_felled():
    """A felled stump: a sawn top with rings and a low felling step at the back, five blunt roots, one of them forked."""
    p = Prop("NT_Stump_01")
    radius, height = 0.3, 0.39
    rings = webbed_roots(radius, ((8, 0.22, 0.038, False), (78, 0.15, 0.033, False), (141, 0.28, 0.028, False),
                                  (228, 0.21, 0.042, False), (305, 0.27, 0.036, True)))
    rings.append(crown_ring(rings, radius * 0.99, height))
    n = len(rings[0])
    shell = nat.Shell().loft(rings, strips(n, 3, 8), caps=(BARK, BARK))
    top = len(shell.faces) - 1
    growth_rings(shell, top, ((BARK, 0.87, 12),), CUT)
    felling_step(shell, top, 0.15, 0.03)
    growth_rings(shell, top, ((CUT, 0.7, 8), (RING, 0.46, 6), (CUT, 0.2, 4)), HEART, (0.02, -0.05, 0))
    return place(p, [shell], (None, None, None))


@piece("Stump02")
def stump_snapped():
    """A storm-snapped trunk: tall splinters standing on one side, torn pale wood falling from them, roots."""
    p = Prop("NT_Stump_02")
    radius = 0.24
    rings = root_rings(radius, ((30, 0.2), (100, 0.15), (175, 0.22), (245, 0.17), (318, 0.19)), 251)
    rings.append(crown_ring(rings, radius * 0.95, 0.46, lean=(0.01, 0.01)))
    n = len(rings[0])
    shell = nat.Shell().loft(rings, strips(n, 5, 9), caps=(BARK, BARK))
    lengths, pull = [], []
    tall = (0.03, 0.07, 0.02, 0.3, 0.26, 0.08, 0.54, 0.49, 0.2, 0.41, 0.37, 0.09, 0.19, 0.16, 0.02, 0.1, 0.07, 0.0, 0.06, 0.01)
    # the corners nearest the back left carry the tall ones
    bearings = [atan2(pt.y, pt.x) for pt in rings[-1]]
    start = min(range(n), key=lambda k: abs(bearings[k] - radians(115)))
    for k in range(n):
        lengths.append(tall[(k - start + 6) % n])
        pull.append(0.95 - 0.16 * min(1.0, lengths[-1] / 0.4))
    splinters(shell, n, (0, 0, 1), lengths, pull, -0.05, ((BARK, BARK, BARK, RIDGE), (CUT, CUT, RING, CUT, CUT)))
    return place(p, [shell], (None, None, 1.0))


# ---- branches ------------------------------------------------------------------------------------------------------------------------

def broken_butt(shell, n, way, seed):
    """A limb's butt end torn off: short pale splinters of uneven length."""
    rng = Random(seed)
    lengths = [rng.uniform(0.05, 0.1) if k % 2 else rng.uniform(0.0, 0.02) for k in range(n)]
    return splinters(shell, n, way, lengths, [0.75] * n, -0.012, ((CUT, RING), (CUT,)))


def twig(path, radius, seed, colour=BARK):
    """A thin side shoot from a point on its parent's axis to a blunt tip."""
    return limb(path, [radius * (1 - 0.55 * i / (len(path) - 1)) for i in range(len(path))], 4, seed, colour)


@piece("Branch01")
def branch_limb():
    """A fallen limb, crooked, that forks twice and rests on its butt and two tips."""
    p = Prop("NT_Branch_01")
    main = ((0.75, 0.0, 0.016), (0.45, 0.07, 0.09), (0.14, -0.02, 0.13), (-0.2, 0.05, 0.11), (-0.48, -0.03, 0.075),
            (-0.75, 0.0, 0.05))
    trunk = limb(main, (0.017, 0.027, 0.034, 0.042, 0.049, 0.058), 7, 261, strips(7, 5, 11))
    broken_butt(trunk, 7, (-1, 0, 0), 262)
    for pt in trunk.verts:
        pt.z = max(pt.z, 0.0)
    back = (main[3], (0.0, 0.25, 0.14), (0.2, 0.3, 0.075), (0.4, 0.46, 0.014))
    front = (main[2], (0.3, -0.19, 0.17), (0.38, -0.33, 0.2), (0.56, -0.37, 0.25))
    shells = [trunk, limb(back, (0.033, 0.028, 0.021, 0.014), 6, 263, BARK, tips=CUT),
              limb(front, (0.027, 0.022, 0.017, 0.011), 6, 264, BARK, tips=CUT),
              twig((back[2], (0.34, 0.21, 0.15), (0.5, 0.2, 0.19)), 0.017, 265),
              twig((front[1], (0.36, -0.14, 0.27), (0.48, -0.13, 0.36)), 0.017, 266)]
    return place(p, shells, (1.5, None, None))


@piece("Branch02")
def branch_fork():
    """A Y-forked limb with five twigs and a broken pale butt."""
    p = Prop("NT_Branch_02")
    stem = ((0.02, 0.0, 0.06), (-0.24, 0.025, 0.052), (-0.45, 0.0, 0.043))
    butt = limb(stem, (0.036, 0.041, 0.046), 7, 271, BARK)
    broken_butt(butt, 7, (-1, 0, 0), 272)
    for pt in butt.verts:
        pt.z = max(pt.z, 0.0)
    left = (stem[0], (0.2, 0.13, 0.065), (0.34, 0.16, 0.042), (0.53, 0.28, 0.012))
    right = (stem[0], (0.18, -0.1, 0.09), (0.36, -0.2, 0.082), (0.54, -0.19, 0.045))
    shells = [butt, limb(left, (0.033, 0.027, 0.02, 0.012), 6, 273, strips(6, 3, 12)),
              limb(right, (0.031, 0.025, 0.019, 0.012), 6, 274, strips(6, 3, 13)),
              twig((left[1], (0.22, 0.27, 0.11), (0.31, 0.35, 0.13)), 0.018, 275),
              twig((left[2], (0.48, 0.12, 0.09), (0.57, 0.1, 0.13)), 0.015, 276),
              twig((right[1], (0.2, -0.24, 0.14), (0.27, -0.33, 0.18)), 0.018, 277),
              twig((right[2], (0.47, -0.31, 0.09), (0.5, -0.4, 0.07)), 0.014, 278),
              twig((stem[1], (-0.14, -0.1, 0.11), (-0.11, -0.18, 0.17)), 0.019, 279)]
    return place(p, shells, (1.0, None, None))


# ---- woodpiles -----------------------------------------------------------------------------------------------------------------------

def depth_of(a, b):
    """How deep two convex outlines in the (x, z) plane overlap; not above 0 when they are apart."""
    deepest = None
    for poly in (a, b):
        for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
            length = sqrt((bx - ax) ** 2 + (bz - az) ** 2)
            nx, nz = (bz - az) / length, (ax - bx) / length
            pa, pb = [x * nx + z * nz for x, z in a], [x * nx + z * nz for x, z in b]
            over = min(max(pa), max(pb)) - max(min(pa), min(pb))
            deepest = over if deepest is None else min(deepest, over)
    return deepest


def moved(outline, x, z):
    return [(u + x, v + z) for u, v in outline]


def nearest(outline, others, start, way, sink=0.002):
    """Slide `outline` from `start` along `way` until it is `sink` into one of `others`; returns where it stops."""
    near, far = 0.0, 1.5
    for _ in range(30):
        mid = (near + far) / 2
        spot = moved(outline, start[0] + way[0] * mid, start[1] + way[1] * mid)
        if any(depth_of(spot, other) > sink for other in others):
            far = mid
        else:
            near = mid
    return start[0] + way[0] * near, start[1] + way[1] * near


def round_outline(radius, seed, n=8):
    """The end of a round of firewood seen from the front, as (x, z) about its middle; it sits on a flat side."""
    rng = Random(seed)
    turn = -pi / 2 - pi / n + rng.uniform(-0.08, 0.08)
    out = []
    for k in range(n):
        r = radius * 1.03 * rng.uniform(0.97, 1.03)
        out.append((r * cos(2 * pi * k / n + turn), r * sin(2 * pi * k / n + turn)))
    return out


def cradled(shape, left, right):
    """Where `shape` comes to rest in the hollow between two rounds: the x at which lowering it meets both at the same height."""
    low, high = left[1], right[1]
    for _ in range(24):
        x = (low + high) / 2
        on_left, on_right = (nearest(shape, [other[0]], (x, 1.2), (0, -1))[1] for other in (left, right))
        low, high = (x, high) if on_left > on_right else (low, x)
    return x, max(on_left, on_right)


def stacked(radii):
    """Where each round of a 4-3-2 pile sits: the bottom row side by side on the floor, each one above rolled into its hollow."""
    placed = []
    for row, sizes in enumerate(radii):
        for i, radius in enumerate(sizes):
            shape = round_outline(radius, 300 + 10 * row + i)
            floor = -min(z for _x, z in shape)
            if row == 0:
                x, z = (0.0, floor) if not placed else nearest(shape, [placed[-1][0]], (1.5, floor), (-1, 0))
            else:
                below = [pl for pl in placed if pl[3] == row - 1][i:i + 2]
                x, z = cradled(shape, *below)
            placed.append((moved(shape, x, z), x, z, row))
    return placed


@piece("LogPile01")
def pile_rounds():
    """Nine firewood rounds in a pyramid, seen end on from the front, each a different thickness."""
    p = Prop("NT_LogPile_01")
    rng = Random(281)
    radii = ((0.168, 0.152, 0.175, 0.148), (0.144, 0.132, 0.142), (0.136, 0.124))
    shells = []
    for i, (outline, x, z, _row) in enumerate(stacked(radii)):
        front, back = -0.205 + rng.uniform(-0.012, 0.012), 0.205 + rng.uniform(-0.012, 0.012)
        rings = [[Vector((u, y, max(v, 0.0))) for u, v in outline] for y in (front, back)]
        shell = nat.Shell().loft(rings, lambda _s, k, i=i: RIDGE if (k + i) % 3 == 0 else BARK, caps=(BARK, BARK))
        end = len(shell.faces) - 2
        for face in (end, end + 1):                             # rings on the front and the back
            shift = (rng.uniform(-0.025, 0.025), 0, rng.uniform(-0.025, 0.025))
            growth_rings(shell, face, ((BARK, 0.85, 8), (CUT, 0.56, 4), (RING, 0.2, 4)), HEART, shift)
        shells.append(shell)
    return place(p, shells, (1.3, None, 0.75))


# firewood split from rounds: quarters, sixths and a few halves, each (kind, radius, length, centre, turn as a quaternion). The heap
# was settled once with Blender's rigid bodies between temporary stops, let go and settled again, and the piece lying across dropped on top; these are where the pieces
# came to rest, sunk a millimetre or so into each other. Nothing is simulated here.
HEAP = (
    ("h", 0.11, 0.359, (-0.1952, 0.0350, 0.0946), (0.9596, 0.0000, 0.2814, 0.0000)),
    ("s", 0.12, 0.37, (-0.0606, 0.0149, 0.0372), (0.8659, -0.0014, 0.5003, 0.0025)),
    ("q", 0.12, 0.382, (0.1576, 0.0152, 0.0473), (0.1927, 0.0029, -0.9813, 0.0006)),
    ("s", 0.12, 0.379, (-0.1869, 0.0111, 0.2033), (0.1271, -0.0373, -0.9911, 0.0150)),
    ("q", 0.115, 0.394, (0.0274, -0.0226, 0.0637), (0.3394, 0.0027, -0.9406, 0.0010)),
    ("s", 0.12, 0.377, (0.2587, -0.0089, 0.0720), (0.9934, 0.0000, -0.1146, 0.0000)),
    ("q", 0.12, 0.429, (-0.1002, -0.0014, 0.2080), (0.5042, 0.0337, 0.8627, 0.0180)),
    ("s", 0.12, 0.359, (-0.0331, -0.0287, 0.1427), (0.8836, 0.0008, 0.4682, -0.0009)),
    ("h", 0.105, 0.42, (0.2311, -0.0088, 0.1631), (0.2404, -0.0027, 0.9707, -0.0007)),
    ("s", 0.115, 0.414, (0.0042, 0.0010, 0.2472), (0.5768, 0.0021, -0.8166, -0.0204)),
    ("q", 0.11, 0.372, (0.0547, -0.0174, 0.1836), (0.7338, -0.0020, 0.6794, 0.0039)),
    ("s", 0.12, 0.357, (0.1390, 0.0006, 0.2023), (0.9607, -0.0034, 0.2774, 0.0035)),
    ("q", 0.11, 0.389, (-0.3375, 0.0008, 0.0433), (0.1923, -0.0425, -0.9804, -0.0083)),
    ("s", 0.12, 0.369, (0.1600, -0.0362, 0.3079), (0.5437, 0.0024, -0.8393, 0.0043)),
    ("s", 0.115, 0.406, (0.2176, 0.0104, 0.2636), (0.0518, 0.0042, -0.9986, 0.0025)),
    ("s", 0.11, 0.37, (0.0762, 0.0144, 0.3798), (0.2099, -0.7283, 0.6509, -0.0422)),
)
# three fallen off, lying on a split face round the foot: (kind, radius, length, (x, y), degrees turned on the floor)
FALLEN = (("s", 0.11, 0.39, (0.5, -0.14), 24), ("q", 0.105, 0.37, (-0.555, -0.32), -68), ("s", 0.115, 0.36, (0.13, -0.42), 79))
# the angle a piece was split at, and into how many flats its bark is cut
SPLIT = {"q": (90, 2), "s": (60, 2), "h": (180, 3)}


def section(kind, r):
    """The end of a split piece in (x, z), round its middle: the corners of the bark curve, then the heart of the round (a half has
    none: its split face runs straight across)."""
    degrees, flats = SPLIT[kind]
    half = radians(degrees) / 2
    outline = [Vector((r * sin(-half + 2 * half * i / flats), r * cos(-half + 2 * half * i / flats))) for i in range(flats + 1)]
    if kind != "h":
        outline.append(Vector((0, 0)))
    pairs = list(zip(outline, outline[1:] + outline[:1]))
    area = sum(a.x * b.y - b.x * a.y for a, b in pairs)
    middle = sum(((a + b) * (a.x * b.y - b.x * a.y) for a, b in pairs), Vector((0, 0))) / (3 * min(area, -1e-9))
    return [pt - middle for pt in outline]


def end_rings(shell, end, flats, heart):
    """A split end: a rim of bark along the round side and growth rings in arcs beside it, round `heart` (a vertex index)."""
    apex = shell.verts[heart]
    arcs = [end[:flats + 1]]
    for share in (0.9, 0.64, 0.52):
        points = [apex.lerp(shell.verts[i], share) for i in arcs[0]]
        inward = points[len(points) // 2]
        points[0], points[-1] = points[0].lerp(inward, 0.07), points[-1].lerp(inward, 0.07)
        arcs.append([shell.vert(pt) for pt in points])
    for (outer, inner), colour in zip(zip(arcs, arcs[1:]), (BARK, CUT, RING)):
        for i in range(flats):
            shell.face((outer[i], outer[i + 1], inner[i + 1], inner[i]), colour)
    for i in range(flats):
        shell.face((heart, arcs[-1][i], arcs[-1][i + 1]), CUT)
    first, last = [arc[0] for arc in arcs], [arc[-1] for arc in arcs]
    for near, far in zip(first[1:], first[2:] + [heart]):
        shell.face((first[0], near, far), CUT)
    for near, far in zip(last[1:], last[2:] + [heart]):
        shell.face((last[0], far, near), CUT)


def split_piece(kind, r, length, centre, turn):
    """One piece of split firewood: bark on the round side, pale split faces, rings on both ends."""
    outline, flats = section(kind, r), SPLIT[kind][1]
    shell = nat.Shell()
    ends = [[shell.vert(turn @ Vector((pt.x, y, pt.y)) + Vector(centre)) for pt in outline] for y in (-length / 2, length / 2)]
    front, back = ends
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        shell.face((front[i], front[j], back[j], back[i]), BARK if i < flats else CUT)
    for end in ends:
        if kind == "h":                                     # the heart lies just inside the straight face
            middle = (shell.verts[end[0]] + shell.verts[end[-1]]) / 2
            heart = shell.vert(middle.lerp(shell.verts[end[flats // 2]], 0.12))
            shell.face((end[-1], end[0], heart), CUT)
        else:
            heart = end[-1]
        end_rings(shell, end, flats, heart)
    for pt in shell.verts:
        if pt.z < 0.002:
            pt.z = 0.0
    return shell


@piece("LogPile02")
def pile_split():
    """A loose heap of split firewood, mostly end on, with three pieces fallen off it."""
    p = Prop("NT_LogPile_02")
    shells = [split_piece(kind, r, length, centre, Quaternion(turn).normalized()) for kind, r, length, centre, turn in HEAP]
    for kind, r, length, (x, y), yaw in FALLEN:
        flat = Matrix.Rotation(radians(90 - SPLIT[kind][0] / 2), 3, "Y")             # a split face down
        low = min((flat @ Vector((pt.x, 0, pt.y))).z for pt in section(kind, r))
        turn = (Matrix.Rotation(radians(yaw), 3, "Z") @ flat).to_quaternion()
        shells.append(split_piece(kind, r, length, (x, y, -low), turn))
    return place(p, shells)


# ---- driftwood ---------------------------------------------------------------------------------------------------------------------

def silvered(n, seed):
    """Silver wood with long darker streaks where the grain has opened."""
    return strips(n, 9, seed, base=SILVER, other=SHADE, every=4)




@piece("Driftwood01")
def driftwood_branch():
    """A bleached branch worn smooth: one long S, rising at one end, both points worn blunt."""
    p = Prop("NT_Driftwood_01")
    path = ((-0.65, 0.1, 0.028), (-0.54, -0.02, 0.035), (-0.38, -0.12, 0.062), (-0.2, -0.115, 0.075), (-0.02, -0.02, 0.078),
            (0.16, 0.09, 0.08), (0.33, 0.12, 0.11), (0.48, 0.08, 0.17), (0.58, -0.01, 0.25), (0.65, -0.08, 0.31))
    radii = (0.032, 0.05, 0.062, 0.052, 0.07, 0.056, 0.052, 0.046, 0.043, 0.041)
    main = limb(path, radii, 7, 311, silvered(7, 14), tips=SHADE, rough=0.11)
    knot = limb((path[4], (0.06, -0.14, 0.12), (0.2, -0.2, 0.15)), (0.052, 0.036, 0.022), 6, 312, SILVER, tips=SHADE)
    spur = limb((path[6], (0.34, 0.2, 0.2), (0.4, 0.23, 0.28)), (0.04, 0.026, 0.012), 6, 313, SILVER)
    return place(p, [main, knot, spur], (1.3, None, None))


# a root: (degrees round the root plate from the back, reach, reach along the trunk, curl round the plate, thickness)
ROOTS = ((4, 0.33, 0.14, 0.1, 0.075), (40, 0.26, 0.3, -0.08, 0.062), (77, 0.37, 0.03, 0.12, 0.078), (112, 0.23, 0.33, 0.07, 0.058),
         (147, 0.33, 0.12, -0.1, 0.07), (183, 0.29, 0.26, 0.1, 0.066), (219, 0.39, 0.16, -0.09, 0.068), (254, 0.3, 0.36, 0.08, 0.06),
         (290, 0.35, 0.07, 0.11, 0.074), (325, 0.27, 0.3, -0.1, 0.06))


def root_path(heart, root, steps=4):
    """A root's smooth curve from the middle of the root plate out to its tip."""
    angle, reach, along, curl, _thick = root
    out = Vector((0, cos(radians(angle)), sin(radians(angle))))
    round_ = Vector((0, -out.z, out.y))
    bend = heart + out * reach * 0.55 + Vector((0.11, 0, 0)) - round_ * curl * 0.4
    tip = heart + out * reach + Vector((along, 0, 0)) + round_ * curl
    points = []
    for i in range(steps + 1):
        t = i / steps
        pt = heart * (1 - t) ** 2 + bend * 2 * t * (1 - t) + tip * t ** 2
        pt.z = max(pt.z, 0.016)
        points.append(pt)
    return points


@piece("Driftwood02")
def driftwood_root():
    """A root end: a short worn trunk and ten roots curving out every way from its root plate, two of them forked."""
    p = Prop("NT_Driftwood_02")
    heart = Vector((-0.02, 0.0, 0.3))
    trunk = limb(((-0.3, 0.0, 0.085), (-0.16, 0.0, 0.18), (0.01, 0.0, 0.31)), (0.072, 0.078, 0.11), 8, 321,
                 silvered(8, 15), tips=SHADE, rough=0.1)
    growth_rings(trunk, len(trunk.faces) - 2, ((SILVER, 0.7, 8),), SHADE)
    shells = [trunk]
    for i, root in enumerate(ROOTS):
        thick, path = root[4], root_path(heart, root)
        radii = [thick * k for k in (1.2, 0.92, 0.68, 0.48, 0.3)]
        colour = SHADE if i % 3 == 2 else SILVER
        shells.append(limb(path, radii, 3, 330 + i, colour, rough=0.08))
        if i in (2, 6):
            fork = path[2]
            way = path[4] - path[2]
            side = Vector((0.1, -way.z, way.y)) * 0.55
            shells.append(limb((fork, fork + way * 0.55 + side * 0.6, fork + way * 0.8 + side), [thick * k for k in (0.5, 0.38, 0.26)],
                               3, 350 + i, colour, rough=0.08))
    return place(p, shells, (0.9, 0.7, 0.65))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
