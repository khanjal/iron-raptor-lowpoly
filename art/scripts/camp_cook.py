"""Camp cooking gear: stoves, gas, kettle, pots, pans, mess kit, mugs, plate and water jug.

Run:  blender --python art/scripts/camp_cook.py
Sizes and parts are in docs/assets/briefs/camping.md. Front is -Y, everything stands on z = 0. Vessels are hollow, with a wall that
shows at the rim; rims, feet, bands, dials and dirt are colours of faces in the surface. The shared turned, bent and ringed shapes here
are also used by camp_fire.py (the hanging pot, the chain).
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop, block, chamfered, prism
from mathutils import Vector

BLUE, GREEN, RED, WHITE = "truck_blue", "tractor_green", "label_red", "enamel_white"
RIM, FOOT = "navy", "rubber"
IRON, STEEL, DARK = "metal_dark", "metal_galv", "black"
WOOD, LOG, LABEL = "wood_light", "log", "label_white"
HINGE = "hinge"
UP = Vector((0, 0, 1))
# a mug's ear: (how far out from the wall, share of the mug's height) from the upper end to the lower
EAR = ((-0.002, 0.8), (0.018, 0.84), (0.03, 0.68), (0.03, 0.46), (0.016, 0.26), (-0.002, 0.22))
MUG_RADIUS, MUG_HEIGHT = 0.043, 0.085

PIECES, piece = lib.registry()


# ---- shared shapes -----------------------------------------------------------------------------------------------------------------

def circle(n, radius, z, centre=(0.0, 0.0), phase=0.0, squash=1.0):
    return [Vector((centre[0] + radius * cos(2 * pi * k / max(1, n) + phase), centre[1] + radius * squash * sin(2 * pi * k / max(1, n) + phase), z))
            for k in range(n)]


def turned(p, profile, colours, n=14, centre=(0.0, 0.0), squash=1.0, caps=None, lips=None):
    """A solid of revolution from (z, radius) pairs with a colour per segment. A profile that goes up the outside and back down the
    inside is a hollow vessel. `lips` is (rows of the profile, share) to draw those rows out into two pour lips at the sides."""
    rings = [circle(n, r, z, centre, 0.0, squash) for z, r in profile]
    if lips:
        for row in lips[0]:
            for k in (0, n // 2):
                pt = rings[row][k]
                pt.x = centre[0] + (pt.x - centre[0]) * lips[1]
    nat.Shell().loft(rings, colours, caps=caps).commit(p)


def frames(path):
    """A side and an up vector at every point of a path, carried along it without twisting."""
    path = [Vector(pt) for pt in path]
    side, out = None, []
    for i, pt in enumerate(path):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = way.cross(UP if abs(way.z) < 0.9 else Vector((0, 1, 0)))
        side = (side - way * side.dot(way)).normalized()
        out.append((pt, side, way.cross(side)))
    return out


def rings_along(path, radii, n, flat=1.0):
    """Rings of n corners round a path; `radii` is one number or one per point, `flat` squashes the ring's up axis."""
    radii = radii if isinstance(radii, (list, tuple)) else [radii] * len(path)
    return [[pt + side * cos(2 * pi * k / max(1, n)) * r + over * sin(2 * pi * k / max(1, n)) * r * flat for k in range(n)]
            for (pt, side, over), r in zip(frames(path), radii)]


def tube(p, colour, path, radii, n=6, flat=1.0, caps=None):
    """A closed bar along a path."""
    nat.Shell().loft(rings_along(path, radii, n, flat), colour, caps=caps).commit(p)


def looped(p, colour, rings):
    """A solid with a hole through it: the last ring joins the first."""
    shell = nat.Shell()
    rows = [[shell.vert(pt) for pt in ring] for ring in rings]
    n = len(rows[0])
    for a, b in zip(rows, rows[1:] + rows[:1]):
        for k in range(n):
            shell.face((a[k], a[(k + 1) % max(1, n)], b[(k + 1) % max(1, n)], b[k]), colour)
    shell.commit(p)


def torus(p, colour, centre, big, small, n=12, m=6, across=(1, 0, 0), along=(0, 1, 0), stretch=1.0):
    """A ring in the plane of `across` and `along`; `stretch` draws it out along `across`, as a chain link is."""
    u, v = Vector(across).normalized(), Vector(along).normalized()
    w = u.cross(v)
    def section(a):
        spoke = (u * cos(a) + v * sin(a)).normalized()
        mid = Vector(centre) + u * cos(a) * big * stretch + v * sin(a) * big
        return [mid + (spoke * cos(2 * pi * k / max(1, m)) + w * sin(2 * pi * k / max(1, m))) * small for k in range(m)]

    looped(p, colour, [section(2 * pi * i / max(1, n)) for i in range(n)])


def pipe(p, colour, path, outer, inner, n=8):
    """A spout or collar: a bar along a path with a bore right through it, open at both ends."""
    outside = rings_along(path, outer, n)
    inside = rings_along(path, inner, n)
    looped(p, colour, outside + inside[::-1])


def arc(centre, half, height, steps=8, plane="x"):
    """The points of a half ellipse standing on `centre`, from one side over the top to the other."""
    cx, cy, cz = centre
    turns = [pi * (1 - i / max(1, steps)) for i in range(steps + 1)]
    spots = [(half * cos(a), height * sin(a)) for a in turns]
    return [Vector((cx + u, cy, cz + v)) if plane == "x" else Vector((cx, cy + u, cz + v)) for u, v in spots]


def ears(p, colour, radius, z, centre=(0.0, 0.0)):
    """The two tabs on a vessel's sides that a bail hooks into, sunk into the wall at `radius`."""
    cx, cy = centre
    for side in (-1, 1):
        xs = sorted((cx + side * (radius - 0.003), cx + side * (radius + 0.011)))
        block(p, colour, (xs[0], cy - 0.011, z - 0.013), (xs[1], cy + 0.011, z + 0.011), cut=0.003)


def bail(p, radius, z, height, centre=(0.0, 0.0), grip=None, steps=10):
    """A wire bail standing over a vessel: its two ends turn in through the ears, and a wooden grip may sit at the top."""
    cx, cy = centre
    path = [Vector((cx - radius + 0.002, cy, z))] + arc((cx, cy, z), radius + 0.008, height, steps) + [Vector((cx + radius - 0.002, cy, z))]
    tube(p, IRON, path, 0.004)
    if grip:
        top = z + height
        tube(p, grip, [(cx - 0.045, cy, top - 0.002), (cx - 0.03, cy, top), (cx + 0.03, cy, top), (cx + 0.045, cy, top - 0.002)],
             (0.008, 0.012, 0.012, 0.008), n=8)


def lid(p, radius, z, colour, centre=(0.0, 0.0), n=14):
    """A domed lid resting over a rim at height z, with a knob."""
    turned(p, [(z - 0.004, radius * 0.9), (z - 0.002, radius), (z + 0.008, radius), (z + 0.02, radius * 0.62), (z + 0.027, radius * 0.2)],
           [RIM, RIM, colour, colour], n=n, centre=centre, caps=(RIM, colour))
    turned(p, [(z + 0.024, 0.008), (z + 0.033, 0.007), (z + 0.037, 0.016), (z + 0.047, 0.015), (z + 0.052, 0.006)], DARK, n=8,
           centre=centre)


def pot_shell(p, radius, height, colour, z=0.0, foot=FOOT, n=14):
    """An open enamel pot: blackened foot, a rolled dark rim, the wall showing its thickness, a pale inside."""
    r, top = radius, z + height
    profile = [(z, r * 0.84), (z + 0.008, r * 0.95), (z + height * 0.24, r), (top - 0.014, r), (top - 0.006, r + 0.004),
               (top, r + 0.002), (top, r - 0.006), (z + 0.01, r - 0.01)]
    turned(p, profile, [foot, foot, colour, RIM, RIM, RIM, WHITE], n=n, caps=(foot, WHITE))


# ---- stoves and gas ----------------------------------------------------------------------------------------------------------------

def squat_canister(p):
    """A screw-top gas canister: domed foot, rolled seams, a label band and a threaded collar. Its collar ends at z = 0.096."""
    profile = [(0.0, 0.045), (0.006, 0.053), (0.012, 0.055), (0.022, 0.055), (0.056, 0.055), (0.062, 0.055), (0.07, 0.049),
               (0.082, 0.03), (0.084, 0.018)]
    turned(p, profile, [STEEL, IRON, BLUE, LABEL, BLUE, BLUE, STEEL, IRON], n=16, caps=(IRON, IRON))
    turned(p, [(0.081, 0.016), (0.092, 0.016), (0.096, 0.012)], STEEL, n=10)


def _gas_ring(p, name, flame, valve):
    """A burner's flame light and the valve that turns it up and off (its own entry: a camp stove is no kitchen cooker)."""
    p.emit("light", f"Flame{name}", pos=flame, colour="flame", range=1.0, intensity=1.0, flicker=True, when="on", shape="point")
    p.emit("switch", f"Valve{name}", pos=valve, controls=[f"Flame{name}"], action="toggle", by=["human", "alien"])


@piece("Stove01")
def stove_canister():
    """A one-burner stove screwed onto its canister: valve with a wire key, burner head and three folding pot supports."""
    p = Prop("CP_Stove_01")
    squat_canister(p)
    turned(p, [(0.094, 0.015), (0.104, 0.017), (0.12, 0.017), (0.126, 0.01)], [IRON, IRON, STEEL], n=10)
    turned(p, [(0.123, 0.009), (0.142, 0.009)], STEEL, n=8)
    turned(p, [(0.14, 0.016), (0.146, 0.033), (0.158, 0.035), (0.162, 0.028), (0.162, 0.02), (0.157, 0.012)],
           [STEEL, STEEL, IRON, DARK, DARK], n=14, caps=(STEEL, DARK))
    tube(p, STEEL, [(0.012, 0.0, 0.112), (0.036, 0.0, 0.112), (0.058, 0.0, 0.108)], 0.0035)
    torus(p, IRON, (0.0695, 0.0, 0.106), 0.012, 0.0042, n=10, across=(1, 0, -0.18), along=(0, 1, 0))
    for k in range(3):
        a = radians(90 + 120 * k)
        way = Vector((cos(a), sin(a), 0))
        path = [way * 0.013 + UP * 0.118, way * 0.048 + UP * 0.132, way * 0.062 + UP * 0.163, way * 0.075 + UP * 0.182]
        tube(p, STEEL, path, (0.0055, 0.005, 0.005, 0.0045), n=4)
        tube(p, STEEL, [way * 0.064 + UP * 0.173, way * 0.03 + UP * 0.183], (0.0045, 0.0035), n=4)
    _gas_ring(p, "", (0.0, 0.0, 0.172), (0.0695, 0.0, 0.106))
    return p


def _burner(p, x, z):
    """A burner on the deck: drip ring, head with a dark flame ring, cap."""
    turned(p, [(z - 0.004, 0.072), (z + 0.004, 0.068), (z + 0.004, 0.056), (z - 0.002, 0.05)], IRON, n=9, centre=(x, 0.0),
           caps=(IRON, DARK))
    turned(p, [(z - 0.004, 0.03), (z + 0.012, 0.036), (z + 0.02, 0.034), (z + 0.022, 0.022), (z + 0.026, 0.018)],
           [IRON, DARK, IRON, STEEL], n=9, centre=(x, 0.0), caps=(IRON, STEEL))


def _case_ring(hx, hy, cut, z):
    return [Vector((u, v, z)) for u, v in chamfered(0.0, 0.0, hx, hy, cut)]


def _tray(p, colour, lining, hx, hy, z0, z1, floor):
    """A hollow case with cut corners and a 14 mm wall, open upwards."""
    wall = 0.014
    rings = [_case_ring(hx - 0.008, hy - 0.008, 0.016, z0), _case_ring(hx, hy, 0.02, z0 + 0.008), _case_ring(hx, hy, 0.02, z1),
             _case_ring(hx - wall, hy - wall, 0.012, z1), _case_ring(hx - wall, hy - wall, 0.012, floor)]
    nat.Shell().loft(rings, [colour, colour, colour, lining], caps=(colour, lining)).commit(p)


@piece("Stove02")
def stove_case():
    """A two-burner camp stove in a steel case: two burners under a wire grate, knobs and a latch on the front, the lid swung up."""
    p = Prop("CP_Stove_02")
    hx, hy, top, floor, foot = 0.28, 0.17, 0.1, 0.04, 0.012
    for x in (-0.23, 0.23):
        for y in (-0.12, 0.12):
            turned(p, [(0.0, 0.016), (foot + 0.004, 0.02)], FOOT, n=6, centre=(x, y))
    _tray(p, GREEN, IRON, hx, hy, foot, top, floor)
    for x in (-0.13, 0.13):
        _burner(p, x, floor + 0.003)
    grate = top - 0.006
    for y in (-0.125, 0.125):
        tube(p, STEEL, [(-hx + 0.01, y, grate), (hx - 0.01, y, grate)], 0.005, n=4)
    for x in (-0.2, -0.13, -0.06, 0.06, 0.13, 0.2):
        tube(p, STEEL, [(x, -0.128, grate + 0.006), (x, 0.128, grate + 0.006)], 0.0048, n=4)
    for x in (-0.13, 0.13):
        tube(p, DARK, [(x, -hy + 0.004, 0.055), (x, -hy - 0.012, 0.055)], 0.022, n=8)
        block(p, LABEL, (x - 0.003, -hy - 0.017, 0.056), (x + 0.003, -hy - 0.01, 0.074))
    block(p, IRON, (-0.02, -hy - 0.006, top - 0.028), (0.02, -hy + 0.004, top - 0.006))
    for name, x in (("Left", -0.13), ("Right", 0.13)):
        _gas_ring(p, name, (x, 0.0, floor + 0.037), (x, -hy - 0.012, 0.055))
    pivot_y = hy + 0.006
    for x in (-0.2, 0.2):
        tube(p, IRON, [(x - 0.03, pivot_y, top), (x + 0.03, pivot_y, top)], 0.008, n=4)
    with p.part("Lid", pivot=(0, pivot_y, top), kind=HINGE, axis="x", limit=-105, rest=-105):
        z0 = top + 0.001
        rings = [_case_ring(hx - 0.012, hy - 0.012, 0.012, z0 + 0.024), _case_ring(hx - 0.012, hy - 0.012, 0.012, z0),
                 _case_ring(hx, hy, 0.02, z0), _case_ring(hx, hy, 0.02, z0 + 0.03), _case_ring(hx - 0.01, hy - 0.01, 0.016, z0 + 0.04)]
        shell = nat.Shell().loft(rings, GREEN, caps=(STEEL, GREEN))
        shell.split_face(len(shell.faces) - 1, 0.45, LABEL)
        shell.commit(p)
        for x in (-0.14, 0.14):
            tube(p, IRON, [(x - 0.03, pivot_y, top), (x + 0.03, pivot_y, top)], 0.0085, n=4)
            block(p, IRON, (x - 0.02, hy - 0.006, z0 + 0.002), (x + 0.02, pivot_y + 0.002, z0 + 0.012))
        block(p, IRON, (-0.012, -hy - 0.006, z0 + 0.002), (0.012, -hy + 0.004, z0 + 0.022))
    return p


@piece("GasCanister01")
def canister_squat():
    """A squat screw-top canister of stove gas."""
    p = Prop("CP_GasCanister_01")
    squat_canister(p)
    turned(p, [(0.093, 0.009), (0.104, 0.009), (0.107, 0.006)], IRON, n=8)
    return p


@piece("GasCanister02")
def canister_bottle():
    """A tall green bottle of propane: foot ring, two label bands, a domed shoulder, a collar and a brass valve."""
    p = Prop("CP_GasCanister_02")
    turned(p, [(0.0, 0.033), (0.022, 0.033), (0.022, 0.028), (0.008, 0.026)], IRON, n=16)
    profile = [(0.012, 0.03), (0.022, 0.0372), (0.05, 0.0375), (0.072, 0.0375), (0.082, 0.0375), (0.158, 0.0375), (0.168, 0.0375),
               (0.19, 0.0375), (0.212, 0.033), (0.228, 0.022), (0.233, 0.015)]
    turned(p, profile, [GREEN, GREEN, GREEN, LABEL, GREEN, LABEL, GREEN, GREEN, GREEN, GREEN], n=16)
    turned(p, [(0.229, 0.019), (0.243, 0.019), (0.243, 0.013), (0.235, 0.011)], STEEL, n=12)
    turned(p, [(0.231, 0.009), (0.256, 0.009), (0.262, 0.006)], "gold", n=8)
    return p


# ---- kettle and pots ---------------------------------------------------------------------------------------------------------------

@piece("CampKettle01")
def kettle():
    """An enamel camp kettle: flared foot blackened by the fire, an open spout, a lid with a knob and a bail with a wooden grip."""
    p = Prop("CP_CampKettle_01")
    profile = [(0.0, 0.088), (0.01, 0.1), (0.04, 0.106), (0.095, 0.094), (0.13, 0.072), (0.138, 0.064), (0.144, 0.062)]
    turned(p, profile, [FOOT, FOOT, BLUE, BLUE, BLUE, RIM], n=14, caps=(FOOT, RIM))
    lid(p, 0.06, 0.145, BLUE, n=14)
    pipe(p, BLUE, [(0.094, 0.0, 0.045), (0.14, 0.0, 0.075), (0.17, 0.0, 0.125), (0.196, 0.0, 0.152)], (0.022, 0.018, 0.012, 0.01),
         (0.014, 0.012, 0.007, 0.007))
    for side in (-1, 1):
        block(p, RIM, (-0.014, side * 0.077 - 0.01, 0.11), (0.014, side * 0.077 + 0.01, 0.14), cut=0.003)
    z, top = 0.128, 0.262
    path = [Vector((0, -0.074, z))] + arc((0, 0, z), 0.083, top - z, 10, plane="y") + [Vector((0, 0.074, z))]
    tube(p, IRON, path, 0.004)
    tube(p, WOOD, [(0, -0.045, top - 0.004), (0, -0.03, top - 0.001), (0, 0.03, top - 0.001), (0, 0.045, top - 0.004)],
         (0.008, 0.012, 0.012, 0.008), n=8)
    return p


@piece("CampPot01")
def pot():
    """A lidded enamel pot with its bail standing."""
    p = Prop("CP_CampPot_01")
    radius, height = 0.11, 0.14
    pot_shell(p, radius, height, GREEN)
    lid(p, radius + 0.003, height + 0.002, GREEN)
    ears(p, RIM, radius, height - 0.028)
    bail(p, radius, height - 0.028, 0.14, grip=WOOD)
    return p


@piece("CampPot02")
def pot_set():
    """A nested set of three pots, one inside the next, with the big one's lid lying beside it."""
    p = Prop("CP_CampPot_02")
    for i, (radius, height, colour) in enumerate(((0.115, 0.105, RED), (0.09, 0.108, BLUE), (0.066, 0.112, GREEN))):
        pot_shell(p, radius, height, colour, z=0.0095 * i, foot=colour if i else FOOT, n=12)
    ears(p, RIM, 0.115, 0.08)
    lid(p, 0.118, 0.004, RED, centre=(0.255, -0.02), n=12)
    return p


# ---- pans and mess kit -------------------------------------------------------------------------------------------------------------

@piece("FryingPan01")
def pan_cast():
    """A cast iron frying pan: thick flaring wall, two pour lips, a flat handle with a hanging mark and a helper tab."""
    p = Prop("CP_FryingPan_01")
    profile = [(0.0, 0.11), (0.006, 0.118), (0.052, 0.14), (0.052, 0.131), (0.012, 0.112)]
    turned(p, profile, [IRON, IRON, STEEL, DARK], n=20, caps=(IRON, DARK), lips=((2, 3), 1.085))
    # the handle runs toward the front, rising a little, from inside the wall
    outline = [(-0.022, -0.128), (-0.015, -0.19), (-0.024, -0.25), (-0.016, -0.285), (0.0, -0.292), (0.016, -0.285),
               (0.024, -0.25), (0.015, -0.19), (0.022, -0.128)]
    rings = [[Vector((x, y, z + 0.012 * (-y - 0.128) / 0.16)) for x, y in outline] for z in (0.033, 0.047)]
    shell = nat.Shell().loft(rings, IRON)
    shell.split_face(len(shell.faces) - 1, 0.35, DARK)
    shell.commit(p)
    prism(p, IRON, [(-0.038, 0.126), (0.038, 0.126), (0.024, 0.163), (-0.024, 0.163)], 0.034, 0.048, bevel=0.003)
    return p


@piece("FryingPan02")
def pan_folding():
    """A thin steel camp pan whose wire handle folds in over it on a hinge at the rim."""
    p = Prop("CP_FryingPan_02")
    profile = [(0.0, 0.092), (0.004, 0.098), (0.038, 0.115), (0.041, 0.117), (0.041, 0.111), (0.007, 0.095)]
    turned(p, profile, [IRON, STEEL, STEEL, IRON, IRON], n=20, caps=(IRON, IRON))
    px, pz = -0.123, 0.046
    for side in (-1, 1):
        block(p, IRON, (-0.129, side * 0.019 - 0.005, 0.022), (-0.11, side * 0.019 + 0.005, 0.051), cut=0.002)
    with p.part("Handle", pivot=(px, 0.0, pz), kind=HINGE, axis="y", limit=176):
        tube(p, STEEL, [(px, -0.026, pz), (px, 0.026, pz)], 0.0045, n=8)
        for side in (-1, 1):
            tube(p, STEEL, [(px, side * 0.011, pz), (-0.17, side * 0.02, 0.049), (-0.23, side * 0.014, 0.052)], 0.0045)
        tube(p, FOOT, [(-0.21, 0.0, 0.052), (-0.23, 0.0, 0.052), (-0.285, 0.0, 0.052), (-0.3, 0.0, 0.052)], (0.016, 0.024, 0.024, 0.014),
             n=8, flat=0.42)
    return p


def _spoon(p, x, y0, y1):
    """A spoon lying flat along y, bowl at the far end."""
    tube(p, STEEL, [(x, y0, 0.0035), (x, y0 + 0.05, 0.0035), (x, y1 - 0.045, 0.0035)], (0.0065, 0.0045, 0.0035), n=8, flat=0.55)
    bowl = [(x + 0.019 * cos(pi * k / 4), y1 - 0.025 + 0.028 * sin(pi * k / 4)) for k in range(8)]
    prism(p, STEEL, bowl, 0.0, 0.006, bevel=0.0025)


def _fork(p, x, y0, y1):
    """A fork lying flat along y, four tines at the far end."""
    neck = y1 - 0.06
    tube(p, STEEL, [(x, y0, 0.0035), (x, y0 + 0.05, 0.0035), (x, neck, 0.0035)], (0.0065, 0.0045, 0.0035), n=8, flat=0.55)
    outline = [(x - 0.004, neck - 0.006), (x + 0.004, neck - 0.006), (x + 0.014, neck + 0.022), (x + 0.014, y1),
               (x + 0.01, y1), (x + 0.0085, neck + 0.03), (x + 0.006, y1), (x + 0.002, y1), (x, neck + 0.03),
               (x - 0.002, y1), (x - 0.006, y1), (x - 0.0085, neck + 0.03), (x - 0.01, y1), (x - 0.014, y1),
               (x - 0.014, neck + 0.022)]
    prism(p, STEEL, outline, 0.0012, 0.0055)


def _knife(p, x, y0, y1):
    tube(p, DARK, [(x, y0, 0.0045), (x, y0 + 0.075, 0.0045)], 0.008, n=8, flat=0.55)
    blade = [(x - 0.006, y0 + 0.07), (x + 0.006, y0 + 0.07), (x + 0.01, y0 + 0.095), (x + 0.009, y1 - 0.025), (x + 0.001, y1),
             (x - 0.006, y1 - 0.02)]
    prism(p, STEEL, blade, 0.0025, 0.0055)


def _oval_pan(p, centre, height):
    rx, ry = 0.095, 0.072
    profile = [(0.0, rx * 0.88), (0.008, rx), (height, rx + 0.003), (height, rx - 0.005), (0.007, rx - 0.008)]
    turned(p, profile, [IRON, STEEL, IRON, IRON], n=12, centre=centre, squash=ry / rx, caps=(IRON, IRON))


@piece("MessKit01")
def mess_kit():
    """A mess kit laid open: the deep oval pan with its bail down, the shallow lid with its folded-out handle, a cup, fork and spoon."""
    p = Prop("CP_MessKit_01")
    _oval_pan(p, (-0.11, 0.02), 0.062)
    for side in (-1, 1):
        x = -0.11 + side * 0.097
        block(p, IRON, (x - 0.006, 0.009, 0.042), (x + 0.006, 0.031, 0.06), cut=0.002)
    path = [Vector((-0.11 - 0.1 * cos(pi * i / 10), 0.02 - 0.086 * sin(pi * i / 10), 0.05 - 0.046 * sin(pi * i / 10)))
            for i in range(11)]
    tube(p, STEEL, path, 0.0032, n=4)
    _oval_pan(p, (0.105, 0.03), 0.028)
    for side in (-1, 1):
        block(p, IRON, (0.105 + side * 0.014 - 0.004, -0.048, 0.013), (0.105 + side * 0.014 + 0.004, -0.036, 0.027))
    path = [(0.091, -0.042, 0.022), (0.092, -0.075, 0.006), (0.1, -0.15, 0.0045), (0.105, -0.157, 0.0045), (0.11, -0.15, 0.0045),
            (0.118, -0.075, 0.006), (0.119, -0.042, 0.022)]
    tube(p, STEEL, path, 0.0045, n=4)
    _mug(p, (-0.02, -0.115), 0.036, 0.062, (STEEL, IRON, IRON, STEEL), (-1.0, -0.2), n=10)
    _fork(p, 0.225, -0.11, 0.075)
    _spoon(p, 0.262, -0.11, 0.075)
    return p


# ---- mugs, plate, jug --------------------------------------------------------------------------------------------------------------

def _mug_profile(radius, height):
    return [(0.0, radius * 0.9), (0.006, radius), (height - 0.006, radius), (height, radius + 0.0015), (height, radius - 0.005),
            (0.008, radius - 0.006)]


def _mug(p, centre, radius, height, colours, handle, n=14):
    """A mug standing at `centre`: hollow, rimmed, with an ear toward `handle`. `colours` is (body, inside, rim, foot)."""
    body, inside, rim, foot = colours
    turned(p, _mug_profile(radius, height), [foot, body, rim, rim, inside], n=n, centre=centre, caps=(foot, inside))
    way = Vector((handle[0], handle[1], 0)).normalized()
    base = Vector((centre[0], centre[1], 0))
    tube(p, body, [base + way * (radius + out) + UP * height * up for out, up in EAR], 0.006)


@piece("EnamelMug01")
def mug():
    """A white enamel mug with a dark rim and a blackened foot."""
    p = Prop("CP_EnamelMug_01")
    _mug(p, (0.0, 0.0), MUG_RADIUS, MUG_HEIGHT, (WHITE, WHITE, RIM, FOOT), (1.0, 0.0))
    return p


def _hung_mug(p, at, colour):
    """A mug hanging mouth-forward from a peg along x at `at`: its ear stands up and its loop goes over the peg."""
    radius, height = MUG_RADIUS, MUG_HEIGHT
    x, y, z = at
    # the ear's crown (0.03 out, 0.006 thick) rests on top of an 8 mm peg
    axis_z = z + 0.008 + 0.006 - 0.0015 - (radius + 0.03)
    start = y + height / 2
    rings = [[Vector((x + rad * cos(2 * pi * k / 14), start - up, axis_z + rad * sin(2 * pi * k / 14))) for k in range(14)]
             for up, rad in _mug_profile(radius, height)]
    nat.Shell().loft(rings, [colour, colour, RIM, RIM, WHITE], caps=(colour, WHITE)).commit(p)
    tube(p, colour, [Vector((x, start - height * up, axis_z + radius + out)) for out, up in EAR], 0.006)


@piece("EnamelMug02")
def mugs_hanging():
    """A pair of enamel mugs hung by their handles on the pegs of a peeled post."""
    p = Prop("CP_EnamelMug_02")
    turned(p, [(0.0, 0.1), (0.02, 0.098), (0.032, 0.082)], LOG, n=10, caps=(LOG, WOOD))
    turned(p, [(0.028, 0.024), (0.3, 0.021), (0.385, 0.018), (0.4, 0.012)], [LOG, LOG, WOOD], n=8, caps=(LOG, WOOD))
    for side, colour, high in ((-1, BLUE, 0.34), (1, RED, 0.29)):
        tube(p, LOG, [(side * 0.012, 0.0, high - 0.03), (side * 0.05, 0.0, high), (side * 0.12, 0.0, high)], (0.012, 0.008, 0.008),
             n=8, caps=(LOG, WOOD))
        _hung_mug(p, (side * 0.082, 0.0, high), colour)
    return p


@piece("EnamelPlate01")
def plate():
    """An enamel plate with a dark rim, a fork to its left and a knife and spoon to its right."""
    p = Prop("CP_EnamelPlate_01")
    profile = [(0.0, 0.082), (0.008, 0.092), (0.022, 0.126), (0.027, 0.13), (0.027, 0.122), (0.012, 0.09)]
    turned(p, profile, [RIM, WHITE, RIM, RIM, WHITE], n=24, caps=(RIM, WHITE))
    _fork(p, -0.165, -0.095, 0.09)
    _knife(p, 0.16, -0.1, 0.1)
    _spoon(p, 0.198, -0.095, 0.09)
    return p


@piece("WaterJug01")
def jug():
    """A square camp water jug: a moulded waist band, a carry handle, a screw cap and a tap low on the front."""
    p = Prop("CP_WaterJug_01")
    half = 0.15

    def ring(h, z):
        return [Vector((u, v, z)) for u, v in chamfered(0.0, 0.0, h, h, h * 0.24)]

    stations = ((0.135, 0.0), (half, 0.018), (half, 0.1), (half - 0.006, 0.11), (half - 0.006, 0.16), (half, 0.17), (half, 0.29),
                (0.128, 0.325), (0.09, 0.336))
    nat.Shell().loft([ring(h, z) for h, z in stations], [BLUE, BLUE, BLUE, "label_blue", BLUE, BLUE, BLUE, BLUE]).commit(p)
    for x in (-0.07, 0.07):
        block(p, BLUE, (x - 0.018, -0.02, 0.33), (x + 0.018, 0.02, 0.385), cut=0.006)
    tube(p, BLUE, [(-0.084, 0.0, 0.376), (-0.05, 0.0, 0.392), (0.05, 0.0, 0.392), (0.084, 0.0, 0.376)], 0.016, n=8)
    turned(p, [(0.33, 0.026), (0.352, 0.026), (0.352, 0.03), (0.37, 0.03), (0.374, 0.022)], [BLUE, BLUE, LABEL, LABEL], n=12,
           centre=(0.0, 0.085), caps=(BLUE, LABEL))
    tube(p, LABEL, [(0.0, -half + 0.008, 0.05), (0.0, -half - 0.03, 0.05)], 0.018, n=10)
    tube(p, LABEL, [(0.0, -half - 0.022, 0.058), (0.0, -half - 0.036, 0.042), (0.0, -half - 0.04, 0.022)], (0.015, 0.012, 0.009), n=8)
    block(p, RED, (-0.026, -half - 0.032, 0.064), (0.026, -half - 0.016, 0.08), cut=0.003)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
