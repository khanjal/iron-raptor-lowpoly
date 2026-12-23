"""Shapes shared by the sci-fi gadgets (gadget_*.py).

Everything is a closed solid added to a props_lib.Prop. Turned, path, ring and flat-faced shapes come from fresh_lib and appliance_kit;
what is added here is a colour per band of a turned solid, a turned solid about any axis, and the parts such devices repeat:
a flat painted face at any angle, crystals, sparks, glass with fluid in it, grips, fins, cables, bolts and coils.

Parts that touch overlap: a solid has to cross its neighbour to hold on to it. A part that slides or turns against a face sits SEAT
into it, which holds it there without cutting it as it moves.
"""

import sys
from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
# fresh_lib imports bpy before mathutils, and reloads common and props_lib
import fresh_lib as lib                       # the builders reach registry, run, rod and frame as kit.lib
import appliance_kit
import nature_lib as nat
from fresh_lib import Prop, block, chamfered, circle, counter_clockwise, oval, prism, sweep  # noqa: F401
from mathutils import Vector

SEAT = 0.0003                   # m: how far a moving part sits into the face it slides or turns on
FLUID_GAP = 0.0025              # m: between a glass wall and what is in it


# ---- turned solids -----------------------------------------------------------------------------------------------------------------

def axes(axis):
    """(u, v, w): w along `axis`, u and v across it, u x v = w. An upright axis gives u = +X and v = +Y."""
    w = Vector(axis).normalized()
    ref = Vector((0, 1, 0)) if abs(w.y) < 0.9 else Vector((0, 0, 1))
    u = ref.cross(w).normalized()
    return u, w.cross(u), w


def ring_at(origin, axis, radius, n, phase=0.0, squash=1.0):
    """n points of a circle of `radius` round `origin`, across `axis`; `squash` flattens it along v."""
    u, v, _ = axes(axis)
    turns = [2 * pi * k / n + phase for k in range(n)]
    return [Vector(origin) + u * (radius * cos(a)) + v * (radius * squash * sin(a)) for a in turns]


def loft(p, rings, colours, caps=None):
    """A closed solid through rings of equal length, with a colour per band (one name for all of them)."""
    nat.Shell().loft(rings, colours, caps=caps).commit(p)


def turned(p, profile, colours, origin=(0.0, 0.0, 0.0), axis=(0, 0, 1), n=16, phase=0.0, squash=1.0, flute=1.0, caps=None):
    """A solid of revolution from (distance along `axis` from `origin`, radius) pairs, with a colour per band and `caps` for the two
    ends. With `flute` under 1 every other corner is drawn in, as pleats are."""
    u, v, w = axes(axis)
    rings = []
    for t, r in profile:
        turns = [(2 * pi * k / n + phase, r * (flute if k % 2 else 1.0)) for k in range(n)]
        mid = Vector(origin) + w * t
        rings.append([mid + u * (size * cos(a)) + v * (size * squash * sin(a)) for a, size in turns])
    loft(p, rings, colours, caps)


def disc(p, colour, centre, radius, depth, axis=(0, 0, 1), n=12, bevel=0.0):
    """A round slab centred on `centre`, `depth` thick along `axis`, with its rims bevelled."""
    half = depth / 2
    profile = [(-half, radius), (half, radius)]
    if bevel:
        profile = [(-half, radius - bevel), (-half + bevel, radius), (half - bevel, radius), (half, radius - bevel)]
    turned(p, profile, colour, origin=centre, axis=axis, n=n)


def ball(p, colour, centre, radius, n=8, squash=1.0, axis=(0, 0, 1)):
    """A faceted ball; `squash` shortens it along `axis`."""
    heights = (-1.0, -0.71, 0.0, 0.71, 1.0)
    profile = [(h * radius * squash, max(sqrt(1.0 - h * h), 0.3) * radius) for h in heights]
    turned(p, profile, colour, origin=centre, axis=axis, n=n)


def ring_solid(p, colours, origin, axis, loop, n=20, phase=0.0):
    """A closed section turned all the way round: `loop` is (along the axis, radius) pairs, the last joined to the first. A colour per
    side of the section."""
    u, v, w = axes(axis)
    turns = [2 * pi * k / n + phase for k in range(n)]
    rows = [[Vector(origin) + w * t + (u * cos(a) + v * sin(a)) * r for a in turns] for t, r in loop]
    shell = nat.Shell()
    made = [[shell.vert(pt) for pt in row] for row in rows]
    for i, (a, b) in enumerate(zip(made, made[1:] + made[:1])):
        colour = colours if isinstance(colours, str) else colours[i % len(colours)]
        for k in range(n):
            shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), colour)
    shell.commit(p)


def torus(p, colour, centre, big, small, axis=(0, 0, 1), n=20, m=8, phase=0.0):
    """A ring of round section about `axis`."""
    loop = [(small * sin(2 * pi * j / m), big + small * cos(2 * pi * j / m)) for j in range(m)]
    ring_solid(p, colour, centre, axis, loop, n=n, phase=phase)


def smooth_path(points, steps=4):
    """A smooth path through `points` (Catmull-Rom), `steps` segments between each pair."""
    pts = [Vector(q) for q in points]
    ends = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for i in range(steps):
            t = i / steps
            out.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t * t * t) * 0.5)
    out.append(pts[-1])
    return out


# ---- cases and painted faces ---------------------------------------------------------------------------------------------------------

def chip(p, colour, lo, hi, cut, plane="z"):
    """A block with only its edges along `plane` chamfered: under half the triangles of `block`, for small parts."""
    i = "xyz".index(plane)
    u, v = [k for k in range(3) if k != i]
    outline = chamfered((lo[u] + hi[u]) / 2, (lo[v] + hi[v]) / 2, (hi[u] - lo[u]) / 2, (hi[v] - lo[v]) / 2, cut)
    prism(p, colour, outline, lo[i], hi[i], plane=plane)


def case(p, colour, lo, hi, cut, bumper=None, proud=0.005):
    """A box with cut corners; with `bumper`, a rubber block of that colour stands `proud` of each of its upright corners."""
    block(p, colour, lo, hi, cut=cut)
    if not bumper:
        return
    size = cut * 2.2
    for x, out_x in ((lo[0], -1), (hi[0], 1)):
        for y, out_y in ((lo[1], -1), (hi[1], 1)):
            xs = sorted((x + out_x * proud, x - out_x * (size - proud)))
            ys = sorted((y + out_y * proud, y - out_y * (size - proud)))
            chip(p, bumper, (xs[0], ys[0], lo[2] + 0.001), (xs[1], ys[1], hi[2] - 0.001), cut * 0.8)


def slab(p, colour, origin, u, v, outline, marks=(), depth=0.004):
    """A flat plate with its markings in its face (appliance_kit.painted), at any angle: `outline` and `marks` are 2D, measured from
    `origin` along `u` and `v`; the face looks along u x v and the plate goes `depth` back from it."""
    origin, u, v = Vector(origin), Vector(u).normalized(), Vector(v).normalized()
    facing = u.cross(v)
    appliance_kit.painted(p, colour, outline, list(marks), lambda a, b: origin + u * a + v * b, facing, depth=-facing * depth)


def oblong(colour, cu, cv, width, height, cut=0.0):
    """A mark: a rectangle, with its corners cut off when `cut` is given."""
    hu, hv = width / 2, height / 2
    if cut:
        return colour, chamfered(cu, cv, hu, hv, cut)
    return colour, [(cu - hu, cv - hv), (cu + hu, cv - hv), (cu + hu, cv + hv), (cu - hu, cv + hv)]


def dot_mark(colour, cu, cv, radius, n=10):
    """A mark: a disc."""
    return colour, circle(n, radius, cu, cv)


def ring_marks(colour, ground, cu, cv, radius, width, n=16):
    """Two marks: a ring of `colour` with `ground` showing inside it."""
    return [dot_mark(colour, cu, cv, radius, n), dot_mark(ground, cu, cv, radius - width, n)]


def bar_marks(colour, cu, cv, width, height, count, share=0.5, upright=False):
    """`count` bars filling a width x height area, stacked (or, `upright`, side by side); `share` of each pitch is bar."""
    pitch = (width if upright else height) / count
    out = []
    for i in range(count):
        off = (i + 0.5) * pitch
        if upright:
            out.append(oblong(colour, cu - width / 2 + off, cv, pitch * share, height))
        else:
            out.append(oblong(colour, cu, cv - height / 2 + off, width, pitch * share))
    return out


def key_marks(colour, cu, cv, width, height, columns, rows, share=0.7):
    """A grid of keys."""
    across, up = width / columns, height / rows
    return [oblong(colour, cu - width / 2 + (i + 0.5) * across, cv - height / 2 + (j + 0.5) * up, across * share, up * share)
            for i in range(columns) for j in range(rows)]


def wave_mark(colour, cu, cv, width, height, thick):
    """A mark: a heart-beat trace, as one band `thick` wide."""
    steps = (0.0, 0.0, 0.35, -0.5, 0.5, -0.2, 0.0, 0.0)
    line = [(cu - width / 2 + width * i / (len(steps) - 1), cv + height * s) for i, s in enumerate(steps)]
    return colour, [(a, b - thick / 2) for a, b in line] + [(a, b + thick / 2) for a, b in line[::-1]]


def triangle_mark(colour, cu, cv, width, height):
    """A mark: a warning triangle, blank."""
    return colour, [(cu - width / 2, cv - height / 2), (cu + width / 2, cv - height / 2), (cu, cv + height / 2)]


# ---- crystals, sparks and light ---------------------------------------------------------------------------------------------------

def crystal(p, colour, origin, axis, radius, length, n=6, waist=0.4, tip=0.08):
    """A double-pointed prism from `origin` along `axis`, widest from `waist` of its length."""
    profile = [(0.0, radius * tip), (length * waist * 0.8, radius), (length * (waist + 0.25), radius * 0.92), (length, radius * tip)]
    turned(p, profile, colour, origin=origin, axis=axis, n=n)


def spark(p, a, b, seed, colour="glow_violet", radius=0.006, kinks=6, jitter=None):
    """A zigzag of light from a to b, thicker in the middle. Both ends are exactly a and b: sink them into what they jump between."""
    a, b = Vector(a), Vector(b)
    u, v, _ = axes(b - a)
    jitter = jitter if jitter is not None else (b - a).length * 0.09
    # seeded modelling variation, not security
    rng = Random(seed)                                    # NOSONAR
    points = [a]
    for i in range(1, kinks):
        side = jitter * (1 if i % 2 else -1)
        # seeded modelling variation, not security
        off = u * (side * rng.uniform(0.5, 1.0)) + v * (jitter * rng.uniform(-0.6, 0.6))  # NOSONAR
        points.append(a.lerp(b, i / kinks) + off)
    points.append(b)
    radii = [radius * (0.5 + 0.5 * sin(pi * (i + 0.5) / (kinks + 1))) for i in range(len(points))]
    sweep(p, colour, points, radii, n=3)


def light_sheet(p, outline, y, colour="clear_cyan", thick=0.01):
    """The sheet of light in a gateway: the (x, z) outline, `thick` along Y about y."""
    prism(p, colour, outline, y - thick / 2, y + thick / 2, plane="y")


def leaf_outline(length, width, steps=4):
    """A petal or leaf from (0, 0) to (length, 0): pointed at both ends, widest a third of the way along."""
    shares = [(i + 1) / (steps + 1) for i in range(steps)]
    half = [(length * s, width / 2 * sin(pi * s ** 0.7)) for s in shares]
    return counter_clockwise([(0.0, 0.0)] + [(x, -y) for x, y in half] + [(length, 0.0)] + half[::-1])


def flame(p, base, height, radius, lean=(0.0, 0.0), twist=100.0, colours=("glow_amber", "food_orange", "glow_red"), n=5):
    """One tongue of flame from `base`: a twisted drop that leans `lean` (x, y) by its tip, in three colours from the foot up."""
    base = Vector(base)
    shape = ((0.0, 0.4), (0.18, 1.0), (0.42, 0.82), (0.66, 0.5), (0.86, 0.24), (1.0, 0.04))
    rings = []
    for share, wide in shape:
        mid = base + Vector((lean[0] * share * share, lean[1] * share * share, height * share))
        turns = [2 * pi * k / n + twist * share * pi / 180 for k in range(n)]
        rings.append([mid + Vector((cos(a), sin(a), 0.0)) * (radius * wide) for a in turns])
    low, middle, tip = colours
    loft(p, rings, [low, low, middle, middle, tip], caps=(low, tip))


# ---- lamps --------------------------------------------------------------------------------------------------------------------------

LAMP_RANGE = 0.6                # a lamp reaches this share of the model's largest dimension
LAMP = 0.25                     # viewer intensity of a gadget's lamp
SMALL_LAMP = 0.2                # the same for a model under SMALL
SMALL = 0.3                     # m


def _span(p):
    """The largest dimension of everything built so far, moving parts included."""
    meshes = [*p.parts.values(), *(bm for group in p.groups.values() for bm in group["parts"].values())]
    points = [vert.co for bm in meshes for vert in bm.verts]
    return max(max(c[k] for c in points) - min(c[k] for c in points) for k in range(3))


def lamp(p, name, pos, colour="cool", flicker=False):
    """A light that glows round its own spot: range and strength follow the model's size. Call it after the last part is built."""
    span = _span(p)
    p.emit("light", name, pos=pos, colour=colour, range=round(LAMP_RANGE * span, 3), intensity=SMALL_LAMP if span < SMALL else LAMP,
           flicker=flicker, when="on", shape="point")


# ---- glass and what is in it --------------------------------------------------------------------------------------------------------

# `open` shadows the builtin: it is the kit's wording
def glass(p, outer, wall=0.004, origin=(0.0, 0.0, 0.0), n=16, colour="clear_glass", open=False):  # NOSONAR
    """Glass of the outline `outer`, (height, radius) from the foot up. As it stands it is one closed solid, two see-through layers to
    look through; with `open`, a vessel of `wall` thickness with a floor and an open mouth at the last height."""
    profile = list(outer)
    if open:
        floor = outer[0][0] + wall
        inner = [(floor, outer[0][1] - wall)] + [(t, r - wall) for t, r in outer[1:] if t > floor]
        profile += inner[::-1]
    turned(p, profile, colour, origin=origin, n=n, caps=(colour, colour))


def fill(p, colour, outer, wall, bottom, level, origin=(0.0, 0.0, 0.0), n=16):
    """What stands in a glass of the outline `outer`, from `bottom` up to a flat top at `level`, FLUID_GAP clear of its wall."""
    def radius_at(height):
        for (t0, r0), (t1, r1) in zip(outer, outer[1:]):
            if t0 <= height <= t1:
                return r0 + (r1 - r0) * (height - t0) / max(t1 - t0, 1e-9)
        return outer[0][1] if height < outer[0][0] else outer[-1][1]

    heights = [bottom] + [t for t, _ in outer if bottom + 0.004 < t < level - 0.004] + [level]
    turned(p, [(t, radius_at(t) - wall - FLUID_GAP) for t in heights], colour, origin=origin, n=n)


def bubbles(p, colour, spots, radius):
    """Small balls at `spots`; set each half out of a surface."""
    for i, spot in enumerate(spots):
        ball(p, colour, spot, radius * (1.0 - 0.25 * (i % 3)), n=6)


# ---- handles, fins, cables, bolts, coils ------------------------------------------------------------------------------------------

def grip(p, colour, top, bottom, width, depth, ridges=4, swell=0.003):
    """A pistol grip from `top` down to `bottom` (their centres), `width` across X and `depth` along Y, with finger ridges in front."""
    top, bottom = Vector(top), Vector(bottom)
    rings = []
    for i in range(2 * ridges + 2):
        share = i / (2 * ridges + 1)
        mid = bottom.lerp(top, share)
        front = depth / 2 + (swell if i % 2 else 0.0)
        cut = width * 0.28
        outline = [(width / 2, depth / 2 - cut), (width / 2 - cut, depth / 2), (cut - width / 2, depth / 2), (-width / 2, depth / 2 - cut),
                   (-width / 2, cut - front), (cut - width / 2, -front), (width / 2 - cut, -front), (width / 2, cut - front)]
        rings.append([mid + Vector((x, y, 0.0)) for x, y in outline])
    loft(p, rings, colour)


def trigger_guard(p, colour, front, back, cut=0.012, radius=0.0048):
    """A guard under a trigger: down from `front`, where it leaves the body, and back to `back`, where it runs into the grip; the
    corner is cut by `cut`. Sink both ends into what carries it."""
    front, back = Vector(front), Vector(back)
    way = Vector((back.x - front.x, back.y - front.y, 0.0)).normalized() * cut
    corner = Vector((front.x, front.y, back.z))
    sweep(p, colour, [front, corner + Vector((0.0, 0.0, cut)), corner + way, back], radius, n=4)


def fins(p, colour, start, step, count, size):
    """`count` equal plates of `size`, the first centred on `start`, each `step` on from the one before."""
    for i in range(count):
        mid = Vector(start) + Vector(step) * i
        half = Vector(size) / 2
        block(p, colour, tuple(mid - half), tuple(mid + half))


def cable(p, colour, path, radius, plug=None, plug_radius=None, n=6):
    """A hose or lead along `path`; with `plug`, a collar of that colour on both ends."""
    sweep(p, colour, path, radius, n=n)
    if not plug:
        return
    wide = plug_radius or radius * 1.7
    for end, before in ((path[0], path[1]), (path[-1], path[-2])):
        way = Vector(end) - Vector(before)
        disc(p, plug, Vector(end) - way.normalized() * wide * 0.4, wide, wide * 1.1, axis=way, n=8, bevel=wide * 0.15)


def bolts(p, colour, spots, radius, height, axis=(0, 0, 1)):
    """Six-sided bolt heads centred on `spots`: put each on a face, half sunk."""
    for spot in spots:
        disc(p, colour, spot, radius, height, axis=axis, n=6)


def coil(p, colour, centre, radii, heights, turns, wire, per_turn=14, n=4):
    """A winding about the upright axis through `centre` (x, y): a helix, a flat spiral (equal heights) or both. `radii` and `heights`
    are (at the start, at the end)."""
    steps = int(turns * per_turn)
    points = []
    for i in range(steps + 1):
        share = i / steps
        angle = 2 * pi * turns * share
        radius = radii[0] + (radii[1] - radii[0]) * share
        height = heights[0] + (heights[1] - heights[0]) * share
        points.append((centre[0] + radius * cos(angle), centre[1] + radius * sin(angle), height))
    sweep(p, colour, points, wire, n=n)
