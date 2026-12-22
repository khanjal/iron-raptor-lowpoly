"""The decor that opens: hollow bodies, lids and doors that turn on a hinge line with knuckles on it.

Most pieces are drawn in a hinge frame and mapped into the world by a `place` function: the hinge runs along local x through the origin,
the body lies below z = 0 and the lid above it, both reaching from the back edge y = 0 forward to y = -depth. A lid's lower back edge
is on the axis, so it stays against the body at every angle, and each knuckle is a slice of a barrel that the other half never sweeps.

  first aid kit  a white wall case with a raised red cross, its door hinged on the left
  suitcase       a strapped case standing on its edge, the front half hinged on the left
  lunchbox       a tin with a domed red lid hinged along the back
  picnic basket  banded wicker with two flaps hinged on a middle bar, the handle outside them
"""

from math import cos, pi, radians, sin

from mathutils import Vector

from decor_shapes import (BLACK, CLUTTER, CREAM, GALV, GREY, METAL, RED, SHADE, STRAP, WHITE, WOOD_DARK, WOOD_LIGHT, fan, paint, piece, prism, rrect,
                          star, tube, turned)
from props_lib import Prop

KNUCKLE = 0.008


def _outline(width, depth, r, inset=0.0):
    """Square at the back (the hinge), rounded at the front."""
    hw, back, front, r = width / 2 - inset, -inset, -depth + inset, max(r - inset, 0.001)
    pts = [(hw, back), (-hw, back)]
    for sx, start in ((-1, 180), (1, 270)):
        pts += [(sx * (hw - r) + r * cos(radians(start + 45 * k)), front + r + r * sin(radians(start + 45 * k))) for k in range(3)]
    return pts


def _hollow(p, colour, place, levels):
    """A wall with thickness from (z, width, depth, radius, inset) levels, capped at both ends."""
    p.loft_rings(colour, [[place(x, y, z) for x, y in _outline(w, d, r, inset)] for z, w, d, r, inset in levels])


def _knuckles(p, place, centres, sector, side, length=0.060, radius=KNUCKLE):
    """Slices of a barrel on the hinge line: side 0 is the body's pair, 1 the lid's middle third."""
    lo, hi = sector
    third = length / 3
    spans = ((-1.5, -0.5), (0.5, 1.5)) if side == 0 else ((-0.5, 0.5),)
    angles = [radians(lo + (hi - lo) * k / 4) for k in range(5)]
    arc = [(0.0, 0.0)] + [(radius * cos(a), radius * sin(a)) for a in angles]
    for c in centres:
        for a, b in spans:
            p.loft_rings(GALV, [[place(c + t * third, y, z) for y, z in arc] for t in (a, b)])


def _sectors(limit):
    """The body's and the lid's slice of the barrel, in degrees from straight back, for a lid that opens `limit` degrees."""
    return (-90, min(0, 90 - limit)), (max(0, limit - 90), 90)


def _side_hinged(x0, y_split, z_mid):
    """The frame of a door on a standing case: the hinge upright on the left side, the body behind it."""
    return lambda x, y, z: Vector((x0 - y, y_split - z, z_mid + x))


@piece(CLUTTER, "FirstAidKit")
def first_aid():
    p = Prop("GD_FirstAidKit_01")
    split, wide, high, zc = -0.012, 0.260, 0.176, -0.012
    place = _side_hinged(-wide / 2, split, zc)
    body, door = _sectors(105)
    _hollow(p, WHITE, place, [(-0.057, high - 0.012, wide - 0.006, 0.020, 0.0), (-0.050, high, wide, 0.024, 0.0), (0.0, high, wide, 0.024, 0.0),
                              (0.0, high, wide, 0.024, 0.008), (-0.049, high, wide, 0.024, 0.008)])
    prism(p, GREY, turned(0, zc, wide - 0.030, high - 0.030), 0.0365, 0.040)
    tube(p, METAL, [(-0.046, 0.015, zc + high / 2 - 0.004), (-0.038, 0.015, 0.098), (0.038, 0.015, 0.098), (0.046, 0.015, zc + high / 2 - 0.004)],
         0.010, n=6)
    _knuckles(p, place, (-0.050, 0.050), body, 0)
    with p.part("Lid", pivot=(-wide / 2, split, zc), kind="hinge", axis="z", limit=-105):
        _hollow(p, WHITE, place, [(0.027, high, wide, 0.024, 0.008), (0.0, high, wide, 0.024, 0.008), (0.0, high, wide, 0.024, 0.0),
                                  (0.026, high, wide, 0.024, 0.0), (0.033, high - 0.012, wide - 0.006, 0.020, 0.0)])
        cross = ((0.0, 0.0, 0.044, 0.100), (-0.036, 0.0, 0.028, 0.044), (0.036, 0.0, 0.028, 0.044))
        paint(p, WHITE, [(RED, turned(x, z + zc, w, h)) for x, z, w, h in cross], where=lambda c: c.y < -0.044)
        for z in (zc - 0.045, zc + 0.045):
            p.box(GALV, (0.108, -0.048, z), (0.026, 0.008, 0.030))
        _knuckles(p, place, (-0.050, 0.050), door, 1)
    p.slot("Inside", (0.0, 0.012, zc - high / 2 + 0.008), (0.22, 0.045, 0.13))
    return p


def _suitcase_half(p, front):
    """The straps and corner guards of one half: front = -1 for the swinging front, 1 for the back."""
    z0, z1, wide = 0.006, 0.500, 0.592
    zc, r = (z0 + z1) / 2, 0.060
    near = front * 0.002                                  # everything stops short of the split, or it would lie in the same plane as the rim
    ys = sorted((near, front * 0.108))
    for sx in (-1, 1):
        p.box(STRAP, (sx * 0.150, front * 0.1105, zc), (0.048, 0.007, z1 - z0 + 0.012))
        for z in (z0 - 0.002, z1 + 0.002):
            p.box(STRAP, (sx * 0.150, front * 0.055, z), (0.048, 0.106, 0.008))
    y0, y1 = sorted((near, front * 0.112))
    for sz, z in ((-1, z0), (1, z1)):
        prism(p, STRAP, turned(-wide / 2 + 0.028, z - sz * 0.016, 0.052, 0.040), y0, y1)
        ox, oz = wide / 2 - r, zc + sz * ((z1 - z0) / 2 - r)
        arc = [(ox + (r + 0.004) * cos(radians(a)), oz + sz * (r + 0.004) * sin(radians(a))) for a in (0, 30, 60, 90)]
        prism(p, STRAP, arc + [(ox, oz + sz * r * 0.35), (ox + r * 0.35, oz)], ys[0] - 0.004 * (front < 0), ys[1] + 0.004 * (front > 0))


@piece(CLUTTER, "Suitcase")
def suitcase():
    p = Prop("GD_Suitcase_01")
    case, wide, high, zc, deep, wall = "fabric_brown", 0.592, 0.494, 0.253, 0.108, 0.014
    place = _side_hinged(-wide / 2, 0.0, zc)
    body, door = _sectors(100)
    _hollow(p, case, place, [(-deep, high - 0.030, wide - 0.015, 0.050, 0.0), (-deep + 0.016, high, wide, 0.060, 0.0), (0.0, high, wide, 0.060, 0.0),
                             (0.0, high, wide, 0.060, wall), (-deep + wall, high, wide, 0.060, wall)])
    _suitcase_half(p, 1)
    for sx in (-1, 1):
        p.box(GALV, (sx * 0.072, 0.030, 0.508), (0.030, 0.044, 0.018))
    handle = [(-0.070, 0.030, 0.510), (-0.058, 0.030, 0.545), (-0.034, 0.030, 0.555), (0.034, 0.030, 0.555), (0.058, 0.030, 0.545), (0.070, 0.030, 0.510)]
    tube(p, BLACK, handle, 0.011, n=6)
    _knuckles(p, place, (-0.140, 0.140), body, 0, length=0.090)
    with p.part("Lid", pivot=(-wide / 2, 0.0, zc), kind="hinge", axis="z", limit=-100):
        _hollow(p, case, place, [(deep - wall, high, wide, 0.060, wall), (0.0, high, wide, 0.060, wall), (0.0, high, wide, 0.060, 0.0),
                                 (deep - 0.016, high, wide, 0.060, 0.0), (deep, high - 0.030, wide - 0.015, 0.050, 0.0)])
        _suitcase_half(p, -1)
        for sx in (-1, 1):
            p.box(GALV, (sx * 0.150, -0.1170, 0.385), (0.060, 0.008, 0.040))
            p.box(STRAP, (sx * 0.150, -0.1215, 0.385), (0.026, 0.004, 0.018))
        for base, colour, outline in ((case, "label_red", star(0.040, 0.175, 0.052, 0.048, 8)),
                                      ("label_red", SHADE, star(0.040, 0.175, 0.028, 0.014, 5, pi / 2))):        # a printed sticker
            paint(p, base, [(colour, part) for part in fan(0.040, 0.175, outline)], where=lambda c: c.y < -0.1)
        _knuckles(p, place, (-0.140, 0.140), door, 1, length=0.090)
    p.slot("Inside", (0.0, 0.050, 0.020), (0.52, 0.08, 0.40))
    return p


@piece(CLUTTER, "Lunchbox")
def lunchbox():
    p = Prop("GD_Lunchbox_01")
    back, deep, wide, high = 0.050, 0.100, 0.250, 0.144

    def place(x, y, z):
        return Vector((x, back + y, high + z))

    body, lid = _sectors(105)
    _hollow(p, GALV, place, [(-high, wide - 0.012, deep - 0.006, 0.014, 0.0), (-high + 0.008, wide, deep, 0.018, 0.0), (0.0, wide, deep, 0.018, 0.0),
                             (0.0, wide, deep, 0.018, 0.006), (-high + 0.008, wide, deep, 0.018, 0.006)])
    paint(p, GALV, [(CREAM, turned(0, 0.066, 0.090, 0.050))], where=lambda c: c.y < 0.001)
    _knuckles(p, place, (-0.072, 0.072), body, 0, length=0.048)
    with p.part("Lid", pivot=(0.0, back, high), kind="hinge", axis="x", limit=-105):
        _hollow(p, RED, place, [(0.060, 0.090, deep, 0.008, 0.007), (0.046, 0.176, deep, 0.008, 0.007), (0.0, 0.236, deep, 0.012, 0.007),
                                (0.0, wide, deep, 0.018, 0.0), (0.024, 0.244, deep, 0.014, 0.0), (0.054, 0.192, deep, 0.010, 0.0),
                                (0.068, 0.104, deep, 0.008, 0.0)])
        tube(p, METAL, [(-0.052, 0, 0.210), (-0.044, 0, 0.234), (0.044, 0, 0.234), (0.052, 0, 0.210)], 0.010, n=6)
        for x in (-0.070, 0.070):
            p.box(METAL, (x, -0.0550, high - 0.002), (0.024, 0.010, 0.038))
        _knuckles(p, place, (-0.072, 0.072), lid, 1, length=0.048)
    p.slot("Inside", (0.0, 0.0, 0.008), (0.22, 0.08, 0.12))
    return p


def _wicker_ring(width, depth, z):
    return [Vector((x, y, z)) for x, y in rrect(0, 0, width, depth, 0.060, 2)]


def _gingham(p, rim):
    """A folded cloth hanging over the front rim from under the flap, to a point: one thin sheet, its checks faces of the sheet."""
    across, down = 6, 4
    xs = [0.040 + 0.140 * i / across for i in range(across + 1)]
    hem = (0.150, 0.135, 0.118, 0.100, 0.118, 0.135, 0.150)

    def at(i, j, back=0.0):
        t = j / down
        fold = 0.0035 * (i % 2) * min(1.0, 2 * t)
        return Vector((xs[i], -0.1606 - 0.0022 * min(1.0, 3 * t) - fold + back, rim + (hem[i] - rim) * t))

    for i in range(across):
        for j in range(down):
            corners = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
            p.poly(WHITE if (i + j) % 2 else "fabric_red", [at(a, b) for a, b in corners], facing=(0, -1, 0))
            p.poly("fabric_red", [at(a, b, 0.0008) for a, b in corners], facing=(0, 1, 0))


@piece(CLUTTER, "PicnicBasket")
def picnic_basket():
    p = Prop("GD_PicnicBasket_01")
    rim, bar = 0.215, 0.020
    p.loft_rings(WOOD_LIGHT, [_wicker_ring(0.420, 0.270, 0.0), _wicker_ring(0.480, 0.320, rim), _wicker_ring(0.452, 0.292, rim),
                              _wicker_ring(0.396, 0.246, 0.014)])
    for z, w, d in ((0.045, 0.434, 0.281), (0.110, 0.452, 0.296), (0.175, 0.471, 0.311)):
        band = [_wicker_ring(w - 0.012, d - 0.012, z - 0.014), _wicker_ring(w + 0.002, d + 0.002, z - 0.014),
                _wicker_ring(w + 0.012, d + 0.010, z + 0.014), _wicker_ring(w - 0.002, d - 0.002, z + 0.014)]
        p.loft_rings("straw", band + band[:1], cap=False)
    p.box(WOOD_DARK, (0, 0, rim - 0.0086), (2 * bar - 0.0012, 0.328, 0.016))     # 0.6 mm inside the rim and the knuckles
    handle = [(0, -0.146, 0.100), (0, -0.181, 0.200), (0, -0.181, 0.285), (0, -0.095, 0.365), (0, 0.095, 0.365), (0, 0.181, 0.285),
              (0, 0.181, 0.200), (0, 0.146, 0.100)]
    tube(p, WOOD_DARK, handle, 0.014, n=6)
    _gingham(p, rim)
    body, flap = _sectors(65)[0], (65, 90)                   # the bar lies behind each hinge: a flap's slice must not turn down into it
    for s, role in ((1, "LidRight"), (-1, "LidLeft")):
        def place(x, y, z, s=s):
            return Vector((s * (bar - y), s * x, rim + z))

        _knuckles(p, place, (-0.080, 0.080), body, 0, length=0.048, radius=0.012)
        with p.part(role, pivot=(s * bar, 0.0, rim), kind="hinge", axis="y", limit=-s * 65):
            _hollow(p, WOOD_DARK, place, [(0.0, 0.328, 0.222, 0.050, 0.0), (0.020, 0.328, 0.222, 0.050, 0.0),
                                          (0.028, 0.328, 0.222, 0.050, 0.008)])
            _knuckles(p, place, (-0.080, 0.080), flap, 1, length=0.048, radius=0.012)
    p.slot("Inside", (0.0, 0.0, 0.014), (0.36, 0.22, 0.16))
    return p
