"""Ice chests, propane cages and the soda chest of the roadside theme. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (B).

The other shopfront pieces are in road_vend.py (machines) and road_outside.py (telephones).
Parts of every model are listed in its function's docstring.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK, WHITE = "metal_galv", "metal_dark", "black", "enamel_white"
BLUE, FROST, ICE, LABEL = "label_blue", "egg_blue", "glow_white", "label_white"


def icicles(u0, u1, top, short, long, count):
    """A frost band's lower edge: an outline from the top line down into `count` hanging points of two lengths."""
    wide = (u1 - u0) / count
    points = [(u0, top), (u1, top)]
    for i in range(count):
        right = u1 - wide * i
        depth = long if i % 2 else short
        points += [(right - 0.001, top - short * 0.45), (right - wide * 0.5, top - depth), (right - wide + 0.001, top - short * 0.45)]
    return points


def _bag(p, x, y, z, w, d, h):
    """A clear bag of ice standing on z: a soft sack with cubes on its floor, a blue label on its face and a tied neck."""
    rings = []
    for at, by in ((0.0, 0.025), (0.035, 0.0), (h - 0.06, 0.006), (h, w * 0.3)):
        rings.append(kit.ring("z", z + at, kit.rrect(x - w / 2 + by, x + w / 2 - by, y - d / 2 + by, y + d / 2 - by, 0.04, seg=1)))
    kit.skin(p, rings, "clear_white")
    for dx, dz, turn in ((-0.1, 0.0, 12), (0.02, 0.0, -20), (0.11, 0.0, 35), (-0.04, 0.085, 40)):
        p.box(ICE, (x + dx * w / 0.4, y - d / 2 + 0.07, z + dz + 0.046), (0.09, 0.09, 0.092), rot=(0, 0, turn))
    p.box(BLUE, (x, y - d / 2 + 0.003, z + h * 0.52), (w * 0.55, 0.008, h * 0.2))


def _latch(p, x, y, z, side):
    """A lever latch on a door's face at y, its grip reaching away from the meeting edge (side is +1 or -1)."""
    kit.block(p, CHROME, (x - 0.035, y - 0.012, z - 0.07), (x + 0.035, y + 0.004, z + 0.07), r=0.012, bev=0.004)
    road.pill(p, CHROME, (x, y - 0.03, z + 0.01), (x + side * 0.14, y - 0.03, z + 0.01), 0.018)
    p.box(CHROME, (x, y - 0.018, z + 0.01), (0.03, 0.026, 0.03))


def _cooler_door(p, role, hinge_x, other_x):
    """A thick insulated door from its hinge edge to its meeting edge, with a frost panel and a lever latch."""
    side = "left" if hinge_x < other_x else "right"
    y_mid = -0.349
    pivot = (hinge_x, y_mid, 0.88)
    kit.knuckles(p, CHROME, "z", pivot, (0.2056, 1.5544), 0.035, (0, 1, 0), 0.045, length=0.07)
    toward = 1 if side == "left" else -1
    lo, hi = sorted((hinge_x, other_x))
    with kit.side_door(p, role, side, hinge_x, y_mid, 0.88):
        kit.barrel(p, CHROME, "z", pivot, 0.205, 1.555, 0.035)
        kit.block(p, WHITE, (lo, -0.384, 0.205), (hi, -0.314, 1.555), r=0.02, bev=0.014)
        u0, u1 = lo + 0.07, hi - 0.07
        road.card(p, FROST, road.rect(u0, 0.29, u1, 1.47), [(LABEL, icicles(u0 + 0.02, u1 - 0.02, 1.45, 0.11, 0.2, 7))],
                  road.face_front(-0.387), road.FRONT, (0, 0.008, 0))
        _latch(p, other_x - toward * 0.12, -0.388, 0.9, -toward)


def ice_chest():
    """A two-door outdoor ice merchandiser.

    Parts: four feet; white case 1.85 x 0.71 x 1.87 open to the front on them; header card with the icicle band on the case's top rail; blue
    kick band on the bottom rail; two insulated doors on knuckles at the case's sides, each with panel and lever latch; sixteen bags of ice
    stacked four by four on the case's floor.

    Paint sections (swatch -> name):
    enamel_white -> Case and doors
    label_blue -> Icicle band
    label_white -> Icicles
    egg_blue -> Frost panels
    glow_white -> Ice cubes
    clear_white -> Ice bags
    metal_galv -> Latches and hinges
    metal_dark -> Feet
    """
    p = kit.prop("RS_IceChest_01")
    kit.legs(p, DARK, (-0.82, 0.82), (-0.24, 0.32), 0.09, 0.035)
    kit.shell(p, WHITE, WHITE, kit.rrect(-0.925, 0.925, 0.08, 1.95, 0.05, seg=2), kit.rrect(-0.85, 0.85, 0.2, 1.56, 0.02, seg=2),
              -0.31, 0.4, 0.33, bev=0.02)
    road.card(p, BLUE, road.rect(-0.89, 1.6, 0.89, 1.91), [(FROST, icicles(-0.87, 0.87, 1.89, 0.14, 0.26, 13)),
              (LABEL, icicles(-0.86, 0.86, 1.89, 0.08, 0.16, 19))], road.face_front(-0.319), road.FRONT, (0, 0.013, 0))
    p.box(BLUE, (0, -0.31, 0.142), (1.76, 0.014, 0.075))
    for col in range(4):
        for row in range(4):
            _bag(p, -0.63 + 0.42 * col, 0.06, 0.2 + 0.339 * row, 0.405, 0.52, 0.34)
    _cooler_door(p, "DoorLeft", -0.85, -0.004)
    _cooler_door(p, "DoorRight", 0.85, 0.004)
    return p


# the slanted front of the single-door chest: from the sill up and back to the header, in (y, z)
SILL, HEAD = Vector((-0.42, 0.75)), Vector((-0.14, 1.5))
ALONG = (HEAD - SILL).normalized()
OUT = Vector((-ALONG.y, ALONG.x))


def _slant(lift):
    """A placement on the slanted front: (u, v) is (x, distance up the slope), `lift` out from the case."""
    def place(u, v):
        at = SILL + ALONG * v + OUT * lift
        return (u, at.x, at.y)
    return place


def ice_chest_slant():
    """A one-door ice chest with a sloped front.

    Parts: four feet; two side walls with the sloped profile; lower front panel with the icicle band; header; back, floor and top between the
    walls; sloped door hinged along its top edge under the header, with frost panel and bar handle; bags of ice in three stepped rows.

    Paint sections (swatch -> name):
    enamel_white -> Case
    label_white -> Icicles
    label_blue -> Icicle band
    egg_blue -> Frost panel
    paint_white -> Door
    glow_white -> Ice cubes
    clear_white -> Ice bags
    metal_galv -> Handle and hinge
    metal_dark -> Feet
    """
    p = kit.prop("RS_IceChest_02")
    kit.legs(p, DARK, (-0.4, 0.4), (-0.34, 0.34), 0.09, 0.035)
    wall = [(-0.42, 0.08), (0.425, 0.08), (0.425, 1.8), (-0.14, 1.8), (-0.14, 1.5), (-0.42, 0.75)]
    for side in (-1, 1):
        lib.prism(p, WHITE, wall, side * 0.425, side * 0.475, bevel=0.012, plane="x")
    for lo, hi in (((-0.43, -0.42, 0.08), (0.43, -0.37, 0.75)), ((-0.43, 0.37, 0.08), (0.43, 0.423, 1.79)),
                   ((-0.43, -0.39, 0.08), (0.43, 0.4, 0.16)), ((-0.43, -0.14, 1.73), (0.43, 0.4, 1.798)),
                   ((-0.43, -0.138, 1.5), (0.43, -0.09, 1.75))):
        kit.block(p, WHITE, lo, hi, r=0.008, bev=0.004)
    road.card(p, BLUE, road.rect(-0.41, 0.2, 0.41, 0.66), [(FROST, icicles(-0.39, 0.39, 0.64, 0.14, 0.26, 7)),
              (LABEL, icicles(-0.385, 0.385, 0.64, 0.08, 0.16, 11))], road.face_front(-0.429), road.FRONT, (0, 0.012, 0))
    road.card(p, BLUE, road.rect(-0.4, 1.53, 0.4, 1.77), [(LABEL, icicles(-0.38, 0.38, 1.75, 0.07, 0.13, 9))],
              road.face_front(-0.147), road.FRONT, (0, 0.012, 0))
    for row, (front, count) in enumerate(((-0.35, 2), (-0.25, 2), (-0.14, 2))):
        for col in range(count):
            _bag(p, -0.205 + 0.41 * col, (front + 0.37) / 2, 0.16 + 0.33 * row, 0.4, 0.37 - front, 0.33)
    top = (HEAD - SILL).length
    mid = SILL + ALONG * (top - 0.012) + OUT * 0.03
    pivot = (0, mid.x, mid.y)
    kit.knuckles(p, CHROME, "x", pivot, (-0.4214, 0.4214), 0.027, (0, 1, 0), 0.04, length=0.04)
    with p.part("Door", pivot=pivot, axis="x", limit=-85):
        kit.barrel(p, CHROME, "x", pivot, -0.422, 0.422, 0.027)
        quad = [SILL + OUT * 0.004, SILL + OUT * 0.056, SILL + ALONG * (top - 0.012) + OUT * 0.056,
                SILL + ALONG * (top - 0.012) + OUT * 0.004]
        lib.prism(p, "paint_white", [(q.x, q.y) for q in quad], -0.422, 0.422, bevel=0.01, plane="x")
        road.card(p, FROST, road.rect(-0.35, 0.08, 0.35, 0.69), [(LABEL, icicles(-0.33, 0.33, 0.67, 0.08, 0.15, 7))],
                  _slant(0.06), (0, OUT.x, OUT.y), (0, -OUT.x * 0.008, -OUT.y * 0.008))
        a, b = _slant(0.095)(-0.2, 0.13), _slant(0.095)(0.2, 0.13)
        road.pill(p, CHROME, a, b, 0.018)
        for x in (-0.17, 0.17):
            lib.rod(p, CHROME, _slant(0.05)(x, 0.13), _slant(0.095)(x, 0.13), 0.013)
    return p


def _bottle(p, x, y, z):
    """A small propane cylinder standing on z: foot ring, body, collar and valve."""
    lib.lathe(p, "office_grey", [(z, 0.1), (z + 0.045, 0.1)], centre=(x, y), n=6)
    lib.lathe(p, WHITE, [(z + 0.03, 0.09), (z + 0.08, 0.137), (z + 0.31, 0.137), (z + 0.38, 0.095), (z + 0.395, 0.04)], centre=(x, y), n=8)
    for side in (-1, 1):
        p.box("office_grey", (x + side * 0.062, y, z + 0.405), (0.014, 0.085, 0.07))
    p.box("office_grey", (x, y, z + 0.444), (0.14, 0.085, 0.014))
    p.box("gold", (x, y, z + 0.395), (0.036, 0.036, 0.045))


def _bars(p, a, b, step, z0, z1, half=0.008):
    """Upright square bars spaced about `step` apart from (x, y) a to b (ends left out: posts stand there)."""
    a, b = Vector(a), Vector(b)
    step *= 1.12
    count = max(int(round((b - a).length / step)), 1)
    for i in range(1, count):
        at = a.lerp(b, i / count)
        p.box(DARK, (at.x, at.y, (z0 + z1) / 2), (2 * half, 2 * half, z1 - z0))


def _cage_shelves(p, half, shelves):
    """The slatted shelves, each on its own frame of four rails."""
    for z in shelves:
        for y in (-0.378, 0.378):
            p.box(CHROME, (0, y, z - 0.02), (2 * half - 0.04, 0.03, 0.04))
        for x in (-half + 0.02, half - 0.02):
            p.box(CHROME, (x, 0, z - 0.02), (0.03, 0.73, 0.04))
        for i in range(5):
            p.box(DARK, (0, -0.3 + 0.15 * i, z - 0.01), (2 * half - 0.05, 0.05, 0.02))


def _cage(p, half, posts_x, shelves):
    """The fixed cage: posts, rails, bars behind and at the sides, two slatted shelves, roof and sign."""
    for x in posts_x:
        for y in ((-0.378, 0.378) if abs(x) > 0.1 else (-0.378,)):
            p.box(CHROME, (x, y, 0.83), (0.035, 0.035, 1.66))
    for x in (-half + 0.02, half - 0.02):
        for y in (-0.378, 0.378):
            p.box(BLACK, (x, y, 0.015), (0.06, 0.06, 0.03))
    _cage_shelves(p, half, shelves)
    for z in (1.0, 1.62):
        p.box(CHROME, (0, 0.378, z), (2 * half - 0.04, 0.025, 0.035))
        for x in (-half + 0.02, half - 0.02):
            p.box(CHROME, (x, 0, z), (0.025, 0.73, 0.035))
    _bars(p, (-half + 0.02, 0.378), (half - 0.02, 0.378), 0.12, 0.09, 1.64)
    for x in (-half + 0.02, half - 0.02):
        _bars(p, (x, -0.378), (x, 0.378), 0.125, 0.09, 1.64)
    road.rounded_slab(p, "office_grey", kit.rrect(-half, half, -0.4, 0.4, 0.02, seg=1), "z", 1.64, 1.8, 0.012, steps=1)
    flame = [(0.0, 1.66), (0.04, 1.675), (0.048, 1.705), (0.02, 1.735), (0.012, 1.775), (-0.012, 1.745), (-0.045, 1.71), (-0.04, 1.675)]
    road.card(p, "label_red", road.rect(-half + 0.05, 1.655, half - 0.05, 1.785), [(LABEL, flame)], road.face_front(-0.408),
              road.FRONT, (0, 0.012, 0))


def _gate(p, role, hinge_x, free_x, hasp):
    """One barred door of a cage from its hinge edge to its free edge; `hasp` adds the hasp and padlock at the free edge."""
    side = "left" if hinge_x < free_x else "right"
    pivot = (hinge_x, -0.41, 0.85)
    lo, hi = sorted((hinge_x, free_x))
    kit.knuckles(p, CHROME, "z", pivot, (0.35, 1.35), 0.012, (0, 1, 0), 0.035, length=0.05)
    with kit.side_door(p, role, side, hinge_x, -0.41, 0.85):
        kit.barrel(p, CHROME, "z", pivot, 0.35, 1.35, 0.012)
        for x in (lo + 0.0125, hi - 0.0125):
            p.box(CHROME, (x, -0.41, 0.855), (0.025, 0.024, 1.53))
        for z in (0.105, 0.87, 1.607):
            p.box(CHROME, ((lo + hi) / 2, -0.41, z), (hi - lo - 0.02, 0.022, 0.03))
        _bars(p, (lo, -0.41), (hi, -0.41), 0.12, 0.1, 1.61, half=0.007)
        if hasp:
            out = -1 if side == "right" else 1
            tip = free_x + out * 0.04
            kit.block(p, "rust_dark", (min(tip, free_x - out * 0.05), -0.434, 0.96), (max(tip, free_x - out * 0.05), -0.42, 1.01),
                      r=0.008, bev=0.003)
            lib.sweep(p, CHROME, [(free_x, -0.443, 0.935), (free_x, -0.443, 0.978), (free_x + 0.028, -0.443, 0.978),
                                  (free_x + 0.028, -0.443, 0.935)], 0.006, n=4)
            p.box(CHROME, (free_x, -0.436, 0.97), (0.014, 0.012, 0.014))
            kit.block(p, "gold", (free_x - 0.014, -0.456, 0.88), (free_x + 0.046, -0.43, 0.94), r=0.01, bev=0.004)


def propane_cage():
    """A two-door bottle exchange cage.

    Parts: feet; six posts; rails; bars at the back and sides; two slatted shelves; roof with a flame sign; two barred doors on the corner
    posts closing against the middle post, the right one with hasp and padlock; fourteen bottles standing two deep on the shelves.

    Paint sections (swatch -> name):
    metal_galv -> Frame and doors
    metal_dark -> Bars and shelves
    office_grey -> Roof and collars
    enamel_white -> Bottles
    label_red -> Sign
    label_white -> Flame symbol
    black -> Feet
    rust_dark -> Hasp
    gold -> Padlock and valves
    """
    p = kit.prop("RS_PropaneCage_01")
    _cage(p, 0.75, (-0.725, 0.0, 0.725), (0.13, 0.9))
    for z in (0.13, 0.9):
        for y in (-0.17, 0.17):
            for x in (-0.52, -0.18, 0.18, 0.52):
                if (x, z) != (0.52, 0.9):                                  # two sold from the top shelf
                    _bottle(p, x, y, z)
    _gate(p, "DoorLeft", -0.712, -0.02, False)
    _gate(p, "DoorRight", 0.712, 0.02, True)
    return p


def propane_cage_small():
    """A one-door cage with some bottles gone.

    Parts: feet; four posts; rails; bars; two slatted shelves; roof with a flame sign; one barred door with hasp and padlock; five bottles.

    Paint sections (swatch -> name):
    metal_galv -> Frame and door
    metal_dark -> Bars and shelves
    office_grey -> Roof and collars
    enamel_white -> Bottles
    label_red -> Sign
    label_white -> Flame symbol
    black -> Feet
    rust_dark -> Hasp
    gold -> Padlock and valves
    """
    p = kit.prop("RS_PropaneCage_02")
    _cage(p, 0.4, (-0.375, 0.375), (0.13, 0.9))
    for x, y, z in ((-0.17, -0.17, 0.13), (0.17, -0.17, 0.13), (-0.17, 0.17, 0.13), (0.17, 0.17, 0.9), (-0.17, -0.17, 0.9)):
        _bottle(p, x, y, z)
    _gate(p, "Door", 0.362, -0.355, True)
    return p


def _soda_bottle(p, x, y, z, cap):
    lib.lathe(p, "glass_green", [(z, 0.034), (z + 0.17, 0.034), (z + 0.225, 0.013), (z + 0.285, 0.013)], centre=(x, y), n=6)
    lib.lathe(p, cap, [(z + 0.28, 0.019), (z + 0.305, 0.017)], centre=(x, y), n=6)


def _chest_lid(p, role, sign):
    """Half of the chest's top, hinged along its outer edge (sign -1 left, +1 right)."""
    pivot = (sign * 0.455, 0.0, 0.975)
    kit.knuckles(p, CHROME, "y", pivot, (-0.1794, 0.1794), 0.022, (0, 0, -1), 0.03, length=0.035)
    with p.part(role, pivot=pivot, axis="y", limit=sign * 100):
        kit.barrel(p, CHROME, "y", pivot, -0.18, 0.18, 0.022)
        edge, deep = sign * 0.455, sign * 0.418
        outline = [(sign * 0.002, -0.264), (edge, -0.264)]
        for y0, y1 in ((-0.22, -0.179), (0.179, 0.22)):
            outline += [(edge, y0), (deep, y0), (deep, y1), (edge, y1)]
        outline += [(edge, 0.264), (sign * 0.002, 0.264)]
        lib.prism(p, "cloth_red", outline, 0.9505, 0.9995, bevel=0.008)
        x = sign * 0.07
        road.pill(p, CHROME, (x, -0.11, 1.03), (x, 0.11, 1.03), 0.014)
        for y in (-0.09, 0.09):
            p.box(CHROME, (x, y, 1.008), (0.024, 0.024, 0.035))


def soda_chest():
    """A lidded soda cooler on legs, bottles standing in ice water.

    Parts: four legs and a low shelf; rounded hollow tub on the legs with a chrome rim band; water and floating ice; eighteen bottles on the
    tub's floor; two half lids on knuckles at the tub's ends; bottle opener and cap catcher on the front; painted emblem.

    Paint sections (swatch -> name):
    cloth_red -> Tub and lids
    enamel_cream -> Lining
    metal_galv -> Legs and fittings
    clear_water -> Ice water
    glow_white -> Ice cubes
    glass_green -> Bottles
    paint_yellow -> Gold caps
    label_white -> Emblem and caps
    label_blue -> Third caps
    metal_dark -> Catcher inside
    """
    p = kit.prop("RS_SodaChest_01")
    for x in (-0.37, 0.37):
        for y in (-0.2, 0.2):
            lib.rod(p, CHROME, (x * 1.08, y * 1.15, 0.004), (x, y, 0.4), 0.022)
    road.rounded_slab(p, CHROME, kit.rrect(-0.4, 0.4, -0.22, 0.22, 0.03, seg=1), "z", 0.14, 0.165, 0.006, steps=1)

    def around(z, by):
        return kit.ring("z", z, kit.rrect(-0.465 + by, 0.465 - by, -0.29 + by, 0.29 - by, 0.1 - by, seg=3))

    kit.skin(p, [around(0.37, 0.03), around(0.4, 0.0), around(0.925, 0.0), around(0.95, 0.012), around(0.95, 0.035),
                 around(0.61, 0.04)], ["cloth_red"] * 4 + ["enamel_cream", "cloth_red", "enamel_cream"])
    for z in (0.46, 0.88):
        kit.frame(p, CHROME, kit.rrect(-0.47, 0.47, -0.295, 0.295, 0.105, seg=3), kit.rrect(-0.46, 0.46, -0.285, 0.285, 0.095, seg=3),
                  "z", z, z + 0.025, bev=0.003)
    kit.slab(p, "clear_water", kit.rrect(-0.424, 0.424, -0.249, 0.249, 0.06, seg=2), "z", 0.611, 0.79, bev=0.002)
    caps = ("cloth_red", "paint_yellow", "label_white", "label_blue")
    for i in range(6):
        for j in range(3):
            _soda_bottle(p, -0.33 + 0.132 * i, -0.15 + 0.15 * j, 0.61, caps[(i + 2 * j) % 4])
    for x, y, turn in ((-0.26, -0.075, 20), (0.0, 0.075, -30), (0.27, -0.08, 45), (0.13, 0.076, 10), (-0.13, 0.072, -15)):
        p.box(ICE, (x, y, 0.787), (0.06, 0.06, 0.04), rot=(0, 0, turn))
    road.card(p, LABEL, road.circle(-0.1, 0.67, 0.15, 14), [("cloth_red", [(-0.135, 0.54), (-0.065, 0.54), (-0.065, 0.67),
              (-0.087, 0.71), (-0.087, 0.77), (-0.113, 0.77), (-0.113, 0.71), (-0.135, 0.67)])], road.face_front(-0.296), road.FRONT,
              (0, 0.012, 0))
    kit.block(p, CHROME, (0.2, -0.31, 0.76), (0.29, -0.288, 0.84), r=0.008, bev=0.003)
    p.box(DARK, (0.245, -0.313, 0.79), (0.045, 0.008, 0.025))
    kit.shell(p, CHROME, DARK, kit.rrect(0.19, 0.3, 0.55, 0.69, 0.012, seg=1), kit.rrect(0.205, 0.285, 0.6, 0.675, 0.008, seg=1),
              -0.34, -0.287, -0.3, bev=0.006)
    _chest_lid(p, "LidLeft", -1)
    _chest_lid(p, "LidRight", 1)
    return p


MODELS = {"RS_IceChest_01": ice_chest, "RS_IceChest_02": ice_chest_slant, "RS_PropaneCage_01": propane_cage,
          "RS_PropaneCage_02": propane_cage_small, "RS_SodaChest_01": soda_chest}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
