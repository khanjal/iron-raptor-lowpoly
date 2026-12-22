"""Shapes shared by the forest trees (forest_conifers.py): a trunk, a limb, a whorl or skirt of boughs and a flat fan of needles.

Each is one closed `nature_lib.Shell`, added to a props_lib.Prop by its `commit`. Sizes are in meters, +z up, and every tree stands on the
origin with its trunk reaching ROOT below it.
"""

import sys
from dataclasses import dataclass
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nature_lib as nat
from mathutils import Vector

ROOT_DEPTH = 0.5
UP = Vector((0, 0, 1))


def around(angle, radius, z, centre=(0.0, 0.0)):
    return Vector((centre[0] + radius * cos(angle), centre[1] + radius * sin(angle), z))


def _cap(shell, row, color, reverse=False):
    shell.face(row[::-1] if reverse else row, color)


def trunk(p, stations, sides, color, plate=None, flute=0.0, rng=None):
    """A trunk through (z, radius, (x, y)) stations. `flute` swells every other side at the two lowest stations; `plate` is a second
    color given to broken vertical strips of bark (needs `rng`)."""
    shell = nat.Shell()
    rows = []
    for i, (z, radius, centre) in enumerate(stations):
        swell = flute if i < 2 else 0.0
        rows.append([shell.vert(around(2 * pi * k / sides, radius * (1 + swell * (1 if k % 2 else -1)), z, centre)) for k in range(sides)])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(sides):
            marked = plate is not None and (k + i) % 2 == 0 and rng.random() < 0.7
            shell.face((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]), plate if marked else color)
    _cap(shell, rows[0], color, True)
    _cap(shell, rows[-1], color)
    shell.commit(p)


def limb(p, path, radii, color, sides=3, end=None):
    """A tapered limb through `path`. A last radius of 0 ends it in a point; `end` colors a blunt end (a break)."""
    shell = nat.Shell()
    way = [Vector(pt) for pt in path]
    rows = []
    for i, (pt, radius) in enumerate(zip(way, radii)):
        along = (way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized()
        side = along.cross(UP if abs(along.z) < 0.9 else Vector((1, 0, 0))).normalized()
        other = along.cross(side)
        if radius == 0:
            rows.append([shell.vert(pt)])
        else:
            rows.append([shell.vert(pt + (side * cos(2 * pi * k / sides) + other * sin(2 * pi * k / sides)) * radius) for k in range(sides)])
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            top = (b[0],) if len(b) == 1 else (b[(k + 1) % sides], b[k])
            shell.face((a[k], a[(k + 1) % sides]) + top, color)
    _cap(shell, rows[0], color, True)
    if len(rows[-1]) > 1:
        _cap(shell, rows[-1], end or color)
    shell.commit(p)


@dataclass
class Whorl:
    """One ring of boughs: the height of their roots, the radius of the longest, how far the tips hang, how far the apex stands above."""
    z: float
    radius: float
    droop: float
    rise: float
    boughs: int = 5
    turn: float = 0.0
    centre: tuple = (0.0, 0.0)


@dataclass
class Look:
    """How the whorls of one tree are drawn: its colors, the depth of the notches and how unequal the boughs are. `full` gives a bough
    a tented tip of three points instead of one point."""
    needles: str
    tips: str
    notch: float = 0.5
    ragged: float = 0.1
    full: bool = True


def _bough(spec, look, angle, step, rng):
    """The rim points of one bough, from the notch before it to its far shoulder."""
    long = spec.radius * rng.uniform(1 - look.ragged * 1.4, 1 + look.ragged * 0.6)
    low = spec.droop * rng.uniform(0.8, 1.2)
    notch = long * look.notch * rng.uniform(0.9, 1.15)
    out = [around(angle - 0.5 * step, min(notch, spec.radius * look.notch * 1.15), spec.z - low * 0.3, spec.centre)]
    if not look.full:
        return out + [around(angle + rng.uniform(-0.1, 0.1) * step, long, spec.z - low, spec.centre)]
    return out + [around(angle - 0.25 * step, long * 0.80, spec.z - low * 0.92, spec.centre),
                  around(angle, long, spec.z - low * 0.82, spec.centre),
                  around(angle + 0.24 * step, long * 0.76, spec.z - low, spec.centre)]


def whorl(p, spec, look, rng):
    """A closed star of boughs with notches between them, an apex above and a shallow underside."""
    shell = nat.Shell()
    step = 2 * pi / spec.boughs
    ring = []
    for k in range(spec.boughs):
        ring += _bough(spec, look, spec.turn + step * k + rng.uniform(-0.15, 0.15) * step, step, rng)
    top = shell.vert((spec.centre[0], spec.centre[1], spec.z + spec.rise))
    under = shell.vert((spec.centre[0], spec.centre[1], spec.z - spec.droop * 0.15))
    rows = [shell.vert(pt) for pt in ring]
    per = len(ring) // spec.boughs
    for i, here in enumerate(rows):
        after = rows[(i + 1) % len(rows)]
        lit = i % per in ((1, 2) if look.full else (0,))
        shell.face((top, here, after), look.tips if lit else look.needles)
        shell.face((under, after, here), look.needles)
    shell.commit(p)


@dataclass
class Fan:
    """A flat bough spreading from the trunk: the height of its root, its heading, reach, thickness and how far its tips turn up."""
    z: float
    heading: float
    long: float
    thick: float
    sweep: float


# the outline of a fan from its root: (share of the reach along, share of the reach across, share of the sweep)
FAN_OUTLINE = ((0.0, 0.0, 0.0), (0.24, -0.40, 0.25), (0.86, -0.52, 0.75), (0.76, -0.22, 0.55), (0.98, 0.02, 1.0),
               (0.74, 0.23, 0.55), (0.82, 0.50, 0.7), (0.22, 0.39, 0.25))


def fan(p, spec, colors, rng):
    """A thin closed bough with three fingers on its front edge. `colors` is (top, underside)."""
    shell = nat.Shell()
    ahead = Vector((cos(spec.heading), sin(spec.heading), 0))
    across = Vector((-ahead.y, ahead.x, 0))

    def spot(u, v, z):
        return ahead * (u * spec.long) + across * (v * spec.long) + UP * (spec.z + z)

    rim = []
    for i, (u, v, lift) in enumerate(FAN_OUTLINE):
        jitter = 0.0 if i == 0 else 0.07
        rim.append(shell.vert(spot(u + rng.uniform(-jitter, jitter), v * rng.uniform(0.85, 1.15), lift * spec.sweep)))
    high = shell.vert(spot(0.22, rng.uniform(-0.08, 0.08), spec.thick * 1.3 + spec.sweep * 0.25))
    low = shell.vert(spot(0.2, 0, -spec.thick * 0.85))
    for i, here in enumerate(rim):
        after = rim[(i + 1) % len(rim)]
        shell.face((high, here, after), colors[0])
        shell.face((low, after, here), colors[1])
    shell.commit(p)


def skirt(p, spec, look, rng):
    """A rounded tier of drooping sprays: apex, a full shoulder, a hem of hanging tips and a hollow underside."""
    shell = nat.Shell()
    step = 2 * pi / spec.boughs
    top = shell.vert((spec.centre[0], spec.centre[1], spec.z + spec.rise))
    under = shell.vert((spec.centre[0], spec.centre[1], spec.z))
    shoulder, hem = [], []
    for k in range(spec.boughs):
        angle = spec.turn + step * k
        wide = spec.radius * rng.uniform(1 - look.ragged, 1 + look.ragged)
        shoulder.append(shell.vert(around(angle, wide * 0.78, spec.z + spec.rise * 0.28, spec.centre)))
        hem.append(shell.vert(around(angle, wide, spec.z - spec.droop * rng.uniform(0.75, 1.2), spec.centre)))
        hem.append(shell.vert(around(angle + 0.5 * step, wide * look.notch, spec.z - spec.droop * rng.uniform(0.0, 0.25), spec.centre)))
    for k in range(spec.boughs):
        j = (k + 1) % spec.boughs
        tip, gap, after = hem[2 * k], hem[2 * k + 1], hem[2 * j]
        shell.face((top, shoulder[k], shoulder[j]), look.tips)
        shell.face((shoulder[k], tip, gap), look.needles)
        shell.face((shoulder[k], gap, shoulder[j]), look.tips if k % 2 else look.needles)
        shell.face((shoulder[j], gap, after), look.needles)
        shell.face((under, gap, tip), look.needles)
        shell.face((under, after, gap), look.needles)
    shell.commit(p)
