"""A traffic drum, a wide barricade, a water-filled barrier, a delineator, a crowd barrier and a guard rail
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_barriers".

The guard rail repeats along X at a pitch of 3.8 m (posts at half spacing inside it); the plastic barrier repeats at 1.766 m,
its knuckles interlocking.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, lathe, prism, skin, sweep
from mathutils import Vector

ORANGE, WHITE, BLACK, RUBBER = "basket_orange", "paint_white", "black", "rubber"
GALV, IRON, SAND, TIMBER = "metal_galv", "metal_dark", "tan", "wood_grey"

PIECES, piece = lib.registry()


# ===== Traffic drum =============================================================================================
# (bottom, top, radius at bottom, radius at top, colour) of each moulded step
_TIERS = ((0.055, 0.30, 0.245, 0.235, ORANGE), (0.312, 0.44, 0.224, 0.217, WHITE), (0.452, 0.58, 0.207, 0.2, ORANGE),
          (0.592, 0.72, 0.19, 0.183, WHITE), (0.732, 0.865, 0.173, 0.166, ORANGE))


@piece("TrafficDrum")
def traffic_drum():
    """An orange stepped barrel with two white bands, a moulded loop handle and a rubber ring foot wider than the barrel."""
    p = Prop("GR_TrafficDrum_01")
    inlay.turned(p, RUBBER, [(0.0, 0.275), (0.015, 0.29), (0.055, 0.29), (0.072, 0.262)], 20)
    rings, colours = [], []
    for z0, z1, r0, r1, colour in _TIERS:
        rings += [inlay.ring(20, r0, z0), inlay.ring(20, r1, z1)]
        colours += [colour, colour]
    rings += [inlay.ring(20, 0.14, 0.89), inlay.ring(20, 0.11, 0.897)]
    colours += [ORANGE, ORANGE]
    inlay.shell(p, rings, lambda band, side: colours[band], caps=(ORANGE, ORANGE))
    sweep(p, ORANGE, [(-0.075, 0, 0.885), (-0.062, 0, 0.928), (-0.035, 0, 0.94), (0.035, 0, 0.94), (0.062, 0, 0.928),
                      (0.075, 0, 0.885)], 0.013, n=8)
    return p


# ===== Wide barricade ===========================================================================================
def _plank(p, x0, x1, z0, z1, y0, y1):
    """A rail with 45 degree stripes on both faces, sloping the same way seen from either side."""
    loop = {}
    for y, turn in ((y0, 1), (y1, -1)):
        lo, hi = (min(turn * x0, turn * x1), z0), (max(turn * x0, turn * x1), z1)
        marks = [(WHITE, poly) for poly in inlay.stripes(lo, hi, 0.14)]
        points, tris = inlay.triangulate(inlay.rect(*lo, *hi), marks)
        for i, j, k, mid in tris:
            inlay.face(p, inlay.paint_at(mid, ORANGE, marks), [(turn * points[n][0], y, points[n][1]) for n in (i, j, k)])
        loop[y] = [(turn * u, v) for u, v in points]
    for k, value in ((1, z0), (1, z1), (0, x0), (0, x1)):
        front = sorted({q for q in loop[y0] if abs(q[k] - value) < 1e-5}, key=lambda q, along=1 - k: q[along])
        back = sorted({q for q in loop[y1] if abs(q[k] - value) < 1e-5}, key=lambda q, along=1 - k: q[along], reverse=True)
        out = Vector((0.0, 0.0, 0.0))
        out[2 if k else 0] = 1 if value in (z1, x1) else -1
        inlay.face_towards(p, ORANGE, [(u, y0, v) for u, v in front] + [(u, y1, v) for u, v in back], out)


def _sandbag(p, x, y, foot_top):
    """A filled bag lying across a foot: its middle rests on the foot, its ends sag to the floor."""
    stations = ((-0.21, 0.035, 0.016, 0.016), (-0.17, 0.075, 0.042, 0.042), (-0.09, 0.09, 0.048, 0.052),
                (-0.035, 0.085, 0.04, foot_top + 0.038), (0.035, 0.085, 0.04, foot_top + 0.038), (0.09, 0.09, 0.048, 0.052),
                (0.17, 0.075, 0.042, 0.042), (0.21, 0.035, 0.016, 0.016))
    lib.tube(p, SAND, "x", [(x + dx, hu, hv, y, cz) for dx, hu, hv, cz in stations], n=10, phase=radians(18))


@piece("Barricade_Wide")
def wide_barricade():
    """Three striped rails on two uprights, long feet with braces and a sandbag across each."""
    p = Prop("GR_Barricade_Wide_01")
    top = 1.55
    for z0 in (0.55, 0.93, 1.31):
        _plank(p, -0.915, 0.915, z0, z0 + 0.2, -0.045, -0.021)
    for x in (-0.7, 0.7):
        block(p, GALV, (x - 0.035, -0.375, 0.0), (x + 0.035, 0.375, 0.045), cut=0.008)
        block(p, GALV, (x - 0.023, -0.023, 0.04), (x + 0.023, 0.023, top))
        for side in (-1, 1):
            inlay.bar(p, GALV, [(x, side * 0.16, 0.038), (x, side * 0.012, 0.4)], 0.014)
        for z in (0.65, 1.03, 1.41):
            lathe(p, IRON, [(-0.055, 0.014), (-0.043, 0.014)], centre=(x, z), axis="y", n=6)
        _sandbag(p, x, 0.265, 0.045)
    return p


# ===== Water-filled barrier =====================================================================================
_HALF = 0.848                      # half the length of the body
_GAP = 0.07                        # between two bodies placed end to end; the knuckles meet in the middle of it
_SIDE = ((0.285, 0.095), (0.19, 0.3), (0.135, 0.74), (0.1, 0.79))     # (y, z) up the back face of the body
_FOOT = ((-0.305, 0.0), (0.305, 0.0), (0.305, 0.085), (0.29, 0.1), (-0.29, 0.1), (-0.305, 0.085))


def _side_y(z):
    for (y0, z0), (y1, z1) in zip(_SIDE, _SIDE[1:]):
        if z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return _SIDE[-1][0]


def _ribs(p):
    """Raised ribs running up both sloping faces, their sides and ends sloped so that they catch the light."""
    # (height, how far the rib's crest stands out of the face there)
    levels = ((0.12, -0.002), (0.15, 0.03), (0.3, 0.03), (0.69, 0.03), (0.73, -0.002))
    for x in (-0.6, -0.2, 0.2, 0.6):
        for side in (-1, 1):
            rings = []
            for z, out in levels:
                foot, crest = side * (_side_y(z) - 0.006), side * (_side_y(z) + out)
                rings.append([(x - 0.055, foot, z), (x - 0.025, crest, z), (x + 0.025, crest, z), (x + 0.055, foot, z)])
            skin(p, ORANGE, rings)


def _knuckle(p, end, z0):
    """A hinge lug standing out of one end: an eye with a hole for the pin and the web that carries it."""
    pin = end * (_HALF + _GAP / 2)
    lathe(p, ORANGE, [(z0, 0.014), (z0, 0.032), (z0 + 0.1, 0.032), (z0 + 0.1, 0.014)], centre=(pin, 0.0), n=10, wrap=True)
    x0, x1 = sorted((end * (_HALF - 0.012), pin - end * 0.022))
    block(p, ORANGE, (x0, -0.026, z0 + 0.012), (x1, 0.026, z0 + 0.088))


@piece("Barrier_Plastic")
def plastic_barrier():
    """A water-filled barrier: a flared foot with two fork slots right through, ribs, a filler cap and interlocking ends."""
    p = Prop("GR_Barrier_Plastic_01")
    for x0, x1 in ((-_HALF, -0.56), (-0.32, 0.32), (0.56, _HALF)):
        prism(p, ORANGE, list(_FOOT), x0, x1, plane="x")
    end = _HALF - 0.002
    outline = [(y, z) for y, z in _SIDE] + [(-y, z) for y, z in _SIDE[::-1]]
    prism(p, ORANGE, outline, -end, end, plane="x", bevel=0.012)
    _ribs(p)
    lathe(p, BLACK, [(0.787, 0.062), (0.8, 0.062), (0.8, 0.05), (0.81, 0.044)], centre=(0.42, 0.0), n=10)
    for side, heights in ((1, (0.22, 0.45)), (-1, (0.33, 0.56))):
        for z0 in heights:
            _knuckle(p, side, z0)
    return p


# ===== Delineator ===============================================================================================
@piece("Delineator")
def delineator():
    """A slim post on a heavy rubber base, two white bands painted into it and a see-through loop on top."""
    p = Prop("GR_Delineator_01")
    inlay.turned(p, RUBBER, [(0.0, 0.142), (0.012, 0.15), (0.03, 0.15), (0.07, 0.105)], 16)
    inlay.turned(p, ORANGE, [(0.065, 0.062), (0.11, 0.052)], 12)
    heights = (0.1, 0.68, 0.76, 0.82, 0.9, 0.965)
    inlay.shell(p, [inlay.ring(12, 0.038, z) for z in heights], lambda band, side: WHITE if band in (1, 3) else ORANGE,
                caps=(ORANGE, ORANGE))
    loop = [(0.043 * cos(2 * pi * k / 14), 0.0, 1.015 + 0.043 * sin(2 * pi * k / 14)) for k in range(14)]
    sweep(p, ORANGE, loop, 0.014, n=8, closed=True)
    return p


# ===== Crowd barrier ============================================================================================
def _rounded_frame(half, low, high, radius):
    """A closed path: a rectangle in the XZ plane with rounded corners."""
    pts = []
    for cx, cz, start in ((half - radius, low + radius, -90), (half - radius, high - radius, 0),
                          (radius - half, high - radius, 90), (radius - half, low + radius, 180)):
        pts += [(cx + radius * cos(radians(start + 22.5 * k)), 0.0, cz + radius * sin(radians(start + 22.5 * k)))
                for k in range(5)]
    return pts


@piece("CrowdBarrier")
def crowd_barrier():
    """A bent tube frame with thin uprights, flat feet across, a hook on one end and an eye on the other (pitch 2.26 m)."""
    p = Prop("GR_CrowdBarrier_01")
    half, low, high = 1.08, 0.22, 1.081
    sweep(p, GALV, _rounded_frame(half, low, high, 0.11), 0.019, n=8, closed=True)
    for k in range(1, 15):
        x = -half + 2 * half * k / 15
        sweep(p, GALV, [(x, 0.0, low), (x, 0.0, high)], 0.0095, n=6)
    for x in (-0.86, 0.86):
        block(p, GALV, (x - 0.035, -0.3, 0.0), (x + 0.035, 0.3, 0.016), cut=0.006)
        sweep(p, GALV, [(x, 0.0, 0.012), (x, 0.0, low)], 0.019, n=8)
    sweep(p, GALV, [(-half - 0.012, 0.0, 0.8), (-half - 0.055, 0.0, 0.8), (-half - 0.055, 0.0, 0.73)], 0.008, n=6)
    eye = half + 0.037
    ring = [(eye + 0.022 * cos(2 * pi * k / 10), 0.022 * sin(2 * pi * k / 10), 0.77) for k in range(10)]
    sweep(p, GALV, ring, 0.0065, n=6, closed=True)
    return p


# ===== Guard rail ===============================================================================================
_PITCH = 3.8
_VALLEY = -0.09                    # y of the front face of the beam's back flats
# (distance in front of the back flats, height above the beam's foot): two waves
_WAVE = ((0.0, 0.0), (0.0, 0.015), (0.075, 0.055), (0.075, 0.09), (0.0, 0.135), (0.0, 0.175), (0.075, 0.22), (0.075, 0.255),
         (0.0, 0.295), (0.0, 0.31))


def _guard_post(p, x):
    """A steel I post, the timber block on it and the bolt through the beam's middle."""
    front, back = _VALLEY + 0.16, _VALLEY + 0.26
    web, half = 0.008, 0.05
    outline = [(x - half, front), (x + half, front), (x + half, front + 0.012), (x + web, front + 0.012),
               (x + web, back - 0.012), (x + half, back - 0.012), (x + half, back), (x - half, back), (x - half, back - 0.012),
               (x - web, back - 0.012), (x - web, front + 0.012), (x - half, front + 0.012)]
    prism(p, GALV, outline, 0.0, 0.738)
    block(p, TIMBER, (x - 0.07, _VALLEY + 0.004, 0.452), (x + 0.07, front + 0.002, 0.728), cut=0.008)
    lathe(p, IRON, [(_VALLEY - 0.012, 0.022), (_VALLEY + 0.002, 0.022)], centre=(x, 0.595), axis="y", n=8)


@piece("GuardRail")
def guard_rail():
    """A two-wave steel beam bolted through blocks to two posts; panels placed 3.8 m apart join into one rail."""
    p = Prop("GR_GuardRail_01")
    outer = [(_VALLEY - d, 0.44 + h) for d, h in _WAVE]
    inner = [(y + 0.006, z) for y, z in outer]
    inlay.ribbon(p, GALV, outer, inner, -_PITCH / 2, _PITCH / 2, lambda y, z, x: Vector((x, y, z)))
    for x in (-_PITCH / 4, _PITCH / 4):
        _guard_post(p, x)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
