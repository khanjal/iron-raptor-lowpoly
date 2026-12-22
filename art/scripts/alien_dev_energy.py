"""Energy Being devices (AD_Energy*): long faceted crystals that are light held, thin pale ribs that hug the light without closing on
it, a dark stripe down every rib, and forked tips that lick away like flame.

Run:  blender --python art/scripts/alien_dev_energy.py
Sizes and parts are in docs/assets/briefs/alien-devices.md. Front is -Y, floor pieces stand on z = 0.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

RIB, ACCENT = "metal_galv", "truck_blue"
LIGHT, CORE, FACET = "glow_cyan", "glow_white", "water_blue"

PIECES, piece = kit.lib.registry()


# ---- shapes the family shares ------------------------------------------------------------------------------------------------------

def _facet(segment, k):
    """The colour of one face of a crystal: light and deeper faces by turns, with white ones at the far point."""
    if k % 2:
        return FACET
    return CORE if segment == 3 else LIGHT


def gem(p, origin, axis, radius, length, n=6):
    """A long double-pointed crystal from `origin` along `axis`."""
    profile = [(0.0, radius * 0.08), (length * 0.2, radius * 0.86), (length * 0.42, radius), (length * 0.7, radius * 0.82),
               (length, radius * 0.05)]
    kit.turned(p, profile, _facet, origin=origin, axis=axis, n=n, caps=(FACET, CORE))


def gem_between(p, a, b, radius, n=6):
    a, b = Vector(a), Vector(b)
    gem(p, a, b - a, radius, (b - a).length, n=n)


def rib(p, points, widths, axis_at=(0.0, 0.0)):
    """A flame-like rib along `points`: pale, with a dark stripe down the side that looks away from the upright axis at `axis_at` and
    down the side that looks at it. `widths` is the half width at each point; it is two thirds as deep."""
    pts = [Vector(q) for q in points]
    rings, side = [], None
    for i, here in enumerate(pts):
        way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = Vector((here.x - axis_at[0], here.y - axis_at[1], 0.0))
        if out.length > 1e-4:
            turned = way.cross(out.normalized())
            if turned.length > 0.2:
                side = turned.normalized() if side is None or turned.dot(side) >= 0 else -turned.normalized()
        side = side or way.cross(Vector((0.0, -1.0, 0.0))).normalized()
        side = (side - way * side.dot(way)).normalized()
        deep = side.cross(way)
        wide, thick = widths[i] * 1.25, widths[i] * 0.85
        section = ((0.38, 1.0), (-0.38, 1.0), (-1.0, 0.0), (-0.38, -1.0), (0.38, -1.0), (1.0, 0.0))
        rings.append([here + side * (a * wide) + deep * (b * thick) for a, b in section])
    kit.loft(p, rings, lambda _, k: ACCENT if k in (0, 3) else RIB, caps=(RIB, ACCENT))


def _spoke(angle, out, z):
    """A point `out` from the upright axis toward `angle` degrees, at height z."""
    a = radians(angle)
    return Vector((cos(a) * out, sin(a) * out, z))


def _curve(angle, path):
    """(out, z) pairs in the upright plane at `angle` as points."""
    return [_spoke(angle, out, z) for out, z in path]


# ---- light cradle ------------------------------------------------------------------------------------------------------------------

def _lamp_foot(p):
    """A low eight-sided foot with a ring of light let into it, and the prong that carries the crystal."""
    profile = [(0.0, 0.215), (0.03, 0.235), (0.05, 0.19), (0.065, 0.17), (0.085, 0.15), (0.12, 0.07)]
    kit.turned(p, profile, [ACCENT, ACCENT, LIGHT, RIB, RIB], n=8, phase=pi / 8, caps=(ACCENT, ACCENT))
    kit.turned(p, [(0.11, 0.055), (0.2, 0.026), (0.36, 0.022), (0.44, 0.045)], [ACCENT, RIB, ACCENT], n=8, caps=(ACCENT, CORE))
    for angle in (90, 210, 330):
        rib(p, _curve(angle, [(0.02, 0.42), (0.07, 0.48), (0.062, 0.54), (0.045, 0.6)]), (0.018, 0.017, 0.012, 0.003))


def _lamp_rib(p, angle):
    """One rib: out from the foot, round the crystal and in again, its tip forked."""
    path = [(0.14, 0.075), (0.27, 0.27), (0.355, 0.56), (0.35, 0.83), (0.26, 1.08), (0.15, 1.24), (0.14, 1.33), (0.19, 1.4)]
    rib(p, _curve(angle, path), (0.028, 0.034, 0.04, 0.036, 0.029, 0.022, 0.015, 0.003))
    rib(p, _curve(angle, [(0.26, 1.08), (0.245, 1.2), (0.285, 1.29)]), (0.018, 0.012, 0.003))


@piece("Lamp01")
def lamp():
    """Light cradle, 0.60 x 0.60 x 1.40. Eight-sided foot r 0.235; prong to z 0.44 with three claws; crystal r 0.12 from z 0.46 to 1.26
    standing in them; four ribs from the foot round it (r 0.355) to forked tips; four small crystals in the foot between the ribs."""
    p = kit.Prop("AD_EnergyLamp_01")
    _lamp_foot(p)
    gem(p, (0, 0, 0.46), (0, 0, 1), 0.12, 0.8)
    for angle in (45, 135, 225, 315):
        _lamp_rib(p, angle)
    for angle in (0, 90, 180, 270):
        gem_between(p, _spoke(angle, 0.1, 0.07), _spoke(angle, 0.2, 0.3), 0.034, n=5)
    kit.lamp(p, "Crystal", (0.0, -0.125, 0.86))
    return p


# ---- traveling vessel --------------------------------------------------------------------------------------------------------------

FLASK = [(0.06, 0.075), (0.11, 0.122), (0.22, 0.14), (0.34, 0.115), (0.45, 0.062), (0.545, 0.05)]
CAP_HINGE = Vector((0.0, 0.066, 0.566))


def _vessel_body(p):
    """The foot, the flask with the twisting flame in it, and the neck with the ears the cap turns on."""
    kit.turned(p, [(0.0, 0.15), (0.025, 0.168), (0.05, 0.135), (0.075, 0.095)], [ACCENT, RIB, ACCENT], n=10, caps=(ACCENT, ACCENT))
    kit.glass(p, FLASK, n=14, colour="clear_white")
    kit.flame(p, (0.0, 0.0, 0.07), 0.41, 0.082, lean=(0.012, -0.008), twist=230.0, colours=(CORE, LIGHT, FACET), n=5)
    for angle, high in ((20, 0.2), (200, 0.15)):
        kit.flame(p, _spoke(angle, 0.055, 0.068), high, 0.034, lean=(-0.02 * cos(radians(angle)), 0.0), twist=-150.0,
                  colours=(LIGHT, LIGHT, FACET), n=4)
    kit.turned(p, [(0.53, 0.056), (0.548, 0.068), (0.564, 0.06)], [ACCENT, RIB], n=12, caps=(ACCENT, ACCENT))
    for x in (-0.028, 0.028):
        kit.chip(p, ACCENT, (x - 0.007, 0.04, 0.545), (x + 0.007, 0.075, 0.5625), 0.003)


def _vessel_ribs(p):
    """Two side ribs that hug the flask and go on up to meet as the carrying loop; a short flame rib front and back."""
    for angle in (0, 180):
        path = [(0.08, 0.035), (0.156, 0.14), (0.163, 0.27), (0.128, 0.39), (0.105, 0.52), (0.125, 0.66), (0.105, 0.77), (0.05, 0.825)]
        rib(p, _curve(angle, path), (0.018, 0.022, 0.024, 0.021, 0.018, 0.018, 0.018, 0.017))
        rib(p, _curve(angle, [(0.11, 0.56), (0.17, 0.62), (0.205, 0.71)]), (0.015, 0.011, 0.003))
    grip = [_spoke(180, 0.068, 0.822), _spoke(180, 0.035, 0.834), _spoke(0, 0.035, 0.834), _spoke(0, 0.068, 0.822)]
    kit.sweep(p, ACCENT, grip, 0.019, n=8)
    for angle in (90, 270):
        path = [(0.08, 0.035), (0.175, 0.13), (0.185, 0.25), (0.135, 0.37), (0.14, 0.44), (0.21, 0.52)]
        rib(p, _curve(angle, path), (0.016, 0.02, 0.021, 0.015, 0.01, 0.003))


@piece("Vessel01")
def vessel():
    """Traveling vessel, 0.44 x 0.44 x 0.85. Foot r 0.168; see-through flask r 0.14 (z 0.06-0.545) with a twisting flame; neck with two
    ears; two side ribs that become the carrying loop (grip 0.038 thick at z 0.83); two short ribs; a cap that tips back."""
    p = kit.Prop("AD_EnergyVessel_01")
    _vessel_body(p)
    _vessel_ribs(p)
    with p.part("Cap", pivot=tuple(CAP_HINGE), kind="hinge", axis="x", limit=-100):
        kit.disc(p, ACCENT, CAP_HINGE, 0.009, 0.048, axis=(1, 0, 0), n=8)
        kit.chip(p, RIB, (-0.014, 0.035, 0.564), (0.014, 0.07, 0.576), 0.003)
        kit.turned(p, [(0.5643, 0.058), (0.585, 0.064), (0.605, 0.04)], [RIB, ACCENT], n=12, caps=(ACCENT, ACCENT))
        gem(p, (0.0, 0.0, 0.598), (0, 0, 1), 0.03, 0.1)
    kit.lamp(p, "Flame", (0.0, -0.16, 0.25))
    return p


# ---- light harp --------------------------------------------------------------------------------------------------------------------

def _harp_foot(p):
    """A flat eight-sided foot, longer under the tall side, and the cluster of crystals that feeds the harp, leaning that way."""
    profile = [(0.0, 0.28), (0.035, 0.3), (0.06, 0.25), (0.085, 0.15)]
    kit.turned(p, profile, [ACCENT, RIB, ACCENT], origin=(0.07, 0.0, 0.0), n=8, squash=0.98, phase=pi / 8, caps=(ACCENT, ACCENT))
    gem_between(p, (0.22, 0.0, 0.04), (0.33, 0.0, 0.5), 0.085)
    for a, b, radius in (((0.12, -0.08, 0.05), (0.17, -0.29, 0.29), 0.052), ((0.13, 0.09, 0.05), (0.19, 0.3, 0.37), 0.058),
                         ((-0.05, -0.05, 0.05), (-0.17, -0.22, 0.2), 0.042), ((0.26, 0.03, 0.05), (0.46, 0.14, 0.26), 0.045)):
        gem_between(p, a, b, radius, n=5)


def _flat(path):
    """(x, z) pairs as points in the plane of the harp."""
    return [Vector((x, 0.0, z)) for x, z in path]


def _tall_horn(p):
    """The great horn: it sweeps out from the foot, up past the neck and ends in a fork."""
    axis = (0.15, 0.02)
    main = [(0.17, 0.06), (0.36, 0.19), (0.46, 0.43), (0.46, 0.7), (0.41, 0.93), (0.39, 1.09), (0.43, 1.21), (0.52, 1.3)]
    rib(p, _flat(main), (0.052, 0.058, 0.056, 0.05, 0.043, 0.034, 0.022, 0.003), axis_at=axis)
    rib(p, _flat([(0.4, 0.99), (0.31, 1.09), (0.285, 1.18), (0.3, 1.27)]), (0.028, 0.022, 0.014, 0.003), axis_at=axis)
    rib(p, _flat([(0.46, 0.55), (0.55, 0.67), (0.565, 0.82)]), (0.025, 0.017, 0.003), axis_at=axis)


def _short_horn(p):
    """The small horn, half as high, with one tine."""
    main = [(0.02, 0.06), (-0.22, 0.12), (-0.4, 0.23), (-0.475, 0.39), (-0.465, 0.53), (-0.495, 0.63), (-0.55, 0.69)]
    rib(p, _flat(main), (0.042, 0.04, 0.038, 0.034, 0.028, 0.018, 0.003))
    rib(p, _flat([(-0.465, 0.52), (-0.405, 0.63), (-0.41, 0.72)]), (0.018, 0.012, 0.003))


# the lower bar and the neck, from the short horn to the tall one, as (x, z)
LOWER = [(-0.45, 0.28), (-0.22, 0.29), (0.0, 0.33), (0.22, 0.4), (0.45, 0.51)]
NECK = [(-0.475, 0.51), (-0.3, 0.63), (-0.12, 0.74), (0.06, 0.88), (0.24, 1.02), (0.41, 1.08)]
# the six rods of light, from x on the lower bar to x on the neck; every other one in the front row
RODS = ((-0.39, -0.29), (-0.29, -0.17), (-0.19, -0.05), (-0.09, 0.08), (0.02, 0.2), (0.13, 0.32))
ROW_LOW, ROW_HIGH = 0.085, 0.022


def _height(line, x):
    """The z of an (x, z) line at x."""
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return line[-1][1]


def _rods(p):
    """The lower bar and the neck, and six rods of light slanting up between them in two rows at different depths."""
    kit.sweep(p, ACCENT, _flat(LOWER), 0.03, n=8)
    rib(p, _flat(NECK), (0.033, 0.036, 0.038, 0.039, 0.038, 0.034), axis_at=(0.3, 0.0))
    for i, (low, high) in enumerate(RODS):
        side = -1 if i % 2 else 1
        start = Vector((low, side * ROW_LOW, _height(LOWER, low)))
        end = Vector((high, side * ROW_HIGH, _height(NECK, high)))
        kit.sweep(p, ACCENT, [(low, 0.0, start.z), tuple(start)], 0.016, n=6)
        kit.ball(p, RIB, start, 0.025, n=8)
        kit.sweep(p, CORE if i % 2 else LIGHT, [start, end], 0.0125, n=6)
        gem(p, end + Vector((0.0, side * 0.012, -0.035)), end - start, 0.022, 0.075, n=5)


@piece("Console01")
def harp():
    """Light harp, 1.10 x 0.60 x 1.30, lopsided. Eight-sided foot with a leaning crystal cluster; a tall forked horn (z 1.3) on +X and
    a short one (z 0.7) on -X; a lower bar between them and a rising neck above it; six slanting rods of light from bar to neck, in
    two rows either side of the plane of the horns."""
    p = kit.Prop("AD_EnergyConsole_01")
    _harp_foot(p)
    _tall_horn(p)
    _short_horn(p)
    _rods(p)
    kit.lamp(p, "Rods", (-0.005, -0.066, 0.69))
    p.emit("sound", "Chime", pos=(0.0, 0.0, 0.7), event="harp_chime", loop=False, loudness=0.4, when="trigger")
    return p


# ---- hand shard --------------------------------------------------------------------------------------------------------------------

def _shard_rib(p, angle):
    """One rib: its end is a foot, it runs up the grip and opens round the crystal without reaching it."""
    path = [(0.064, 0.0045), (0.044, 0.022), (0.022, 0.05), (0.018, 0.09), (0.018, 0.14), (0.027, 0.17), (0.047, 0.21),
            (0.048, 0.245), (0.036, 0.28)]
    rib(p, _curve(angle, path), (0.006, 0.0085, 0.0085, 0.008, 0.008, 0.0085, 0.008, 0.006, 0.0012))
    rib(p, _curve(angle, [(0.047, 0.212), (0.058, 0.228), (0.064, 0.252)]), (0.005, 0.0035, 0.001))


@piece("Shard01")
def hand_shard():
    """Hand shard, 0.12 x 0.10 x 0.32. A grip 0.038 thick (z 0.055-0.165) with two bands, a collar, a crystal from z 0.158 to 0.32 and
    three ribs that are its feet, run up the grip and open round the crystal."""
    p = kit.Prop("AD_EnergyShard_01")
    kit.turned(p, [(0.045, 0.008), (0.06, 0.019), (0.15, 0.019), (0.166, 0.027)], [ACCENT, ACCENT, RIB], n=8, caps=(ACCENT, ACCENT))
    for z in (0.072, 0.142):
        kit.torus(p, LIGHT, (0, 0, z), 0.019, 0.0042, n=12, m=6)
    gem(p, (0.0, 0.0, 0.157), (0, 0, 1), 0.033, 0.163)
    for angle in (90, 210, 330):
        _shard_rib(p, angle)
    kit.lamp(p, "Shard", (0.0, -0.05, 0.23))
    return p


# ---- flame gateway -----------------------------------------------------------------------------------------------------------------

SHEET_HALF = 0.555
SHEET_DROP = 2.86


def _flame_side(p, side):
    """One rising flame: a chain of great crystals from the floor to the meeting point, smaller tongues before and behind, and ribs that
    lick round them. `side` also sets the two flames a hair apart in y, so their faces never share a plane where they cross."""
    off = 0.004 * side

    def at(x, z, y=0.0):
        return Vector((side * x, y + off, z))

    for a, b, radius in (((0.92, 0.0), (0.79, 1.2), 0.17), ((0.8, 0.95), (0.89, 2.18), 0.155), ((0.9, 1.95), (0.55, 2.8), 0.135),
                         ((0.66, 2.55), (-0.02, 3.08), 0.11), ((0.07, 2.92), (-0.17, 3.3), 0.06), ((0.2, 2.9), (0.13, 3.25), 0.045)):
        gem_between(p, at(*a), at(*b), radius)
    for y in (-1, 1):
        gem_between(p, at(0.93, 0.0, y * 0.1), at(0.83, 1.0, y * 0.3), 0.095, n=5)
        gem_between(p, at(0.85, 0.72, y * 0.22), at(0.98, 1.65, y * 0.29), 0.065, n=5)
        lick = [at(1.02, 0.03, y * 0.2), at(0.9, 0.55, y * 0.31), at(0.72, 1.15, y * 0.26), at(0.71, 1.75, y * 0.16),
                at(0.86, 2.3, y * 0.17), at(0.82, 2.62, y * 0.24)]
        rib(p, lick, (0.05, 0.052, 0.042, 0.036, 0.028, 0.004), axis_at=(side * 0.85, off))
    outer = [at(1.05, 0.03), at(1.15, 0.6), at(1.02, 1.2), at(1.06, 1.8), at(1.17, 2.1), at(1.17, 2.42)]
    rib(p, outer, (0.06, 0.058, 0.046, 0.038, 0.025, 0.004), axis_at=(side * 0.8, off))
    crest = [at(0.95, 1.7), at(0.98, 2.4), at(0.72, 2.85), at(0.42, 3.02), at(0.34, 3.27)]
    rib(p, crest, (0.04, 0.046, 0.038, 0.024, 0.003), axis_at=(side * 0.55, off))
    kit.turned(p, [(0.0, 0.25), (0.05, 0.27), (0.1, 0.17)], [ACCENT, RIB], origin=(side * 0.93, off, 0.0), n=8, squash=1.3,
               caps=(ACCENT, ACCENT))


def _sill(p):
    """The threshold: two strips with the slot between them that the sheet drops into."""
    for low, high in ((-0.075, -0.005 + kit.SEAT), (0.005 - kit.SEAT, 0.075)):
        kit.chip(p, ACCENT, (-0.72, low, 0.001), (0.72, high, 0.035), 0.012, plane="x")


@piece("Gate01")
def gate():
    """Flame gateway, 2.40 x 0.70 x 3.30, opening 1.11 x 2.0 and more. Two flames of crystal r up to 0.17 with tongues at y +-0.3 and
    ribs, crossing at z 3.05 into forked tips; a slotted sill; the sheet of light drops into the slot."""
    p = kit.Prop("AD_EnergyGate_01")
    for side in (-1, 1):
        _flame_side(p, side)
    _sill(p)
    with p.part("Field", pivot=(0.0, 0.0, 1.2), kind="slide", axis="z", limit=-SHEET_DROP):
        half = [(SHEET_HALF, 2.05), (0.47, 2.4), (0.27, 2.68)]
        outline = [(-SHEET_HALF, 0.004), (SHEET_HALF, 0.004)] + half + [(0.0, 2.85)] + [(-x, z) for x, z in half[::-1]]
        kit.light_sheet(p, outline, 0.0, colour="clear_cyan")
    kit.lamp(p, "Field", (0.0, -0.025, 1.4))
    p.emit("sound", "Hum", pos=(0.0, 0.0, 1.2), event="gate_hum", loop=True, loudness=0.3, when="on")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
