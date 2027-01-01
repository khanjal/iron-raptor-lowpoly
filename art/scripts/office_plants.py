"""Plants for a desk and for the floor beside it: succulents, a barrel cactus, aloe, a bonsai, lucky bamboo, an orchid, a spider plant, a
trailing pothos, a glass terrarium, a monstera and a fiddle-leaf fig (docs/assets/briefs/desk-decor.md, with each one's parts and sizes).

Run through tools/build_site_assets.py, group "office_plants".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desk_lib as desk
import fresh_inlay as inlay
import fresh_lib as lib
import nature_lib as nature
from desk_lib import arch, leaf, polar, pot, rosette, sheet, thorn
from fresh_lib import Prop, chamfered, lathe, prism, sweep

GREEN, DEEP, PALE, LIME, JADE = "plant_green", "pine", "corn_leaf", "apple_green", "tile_green"
WHITE, CREAM, BLUSH, YELLOW = "porcelain", "cream", "fabric_pink", "paint_yellow"
CLAY, BLUE, TEAL, GREY, BARK = "terracotta", "book_blue", "trailer_teal", "office_grey", "bark"
GLASS, WATER, BRASS, SAND, STONE = "clear_glass", "clear_water", "gold", "horn_cream", "rock"
OAK, STEEL = "wood_light", "metal_dark"

PIECES, piece = lib.registry()


def pebble(p, centre, size, seed, colour=STONE):
    """One small rounded stone, its foot at `centre`."""
    nature.cut_rock(p, centre, size, seed, 7, colour=colour, top=None)


# ===== Small ones for the desk ======================================================================================
@piece("Succulent")
def succulent():
    """An echeveria: one tight rosette of plump blue-green leaves with pink tips, wider than its white pot."""
    p = Prop("GD_Succulent_01")
    top = pot(p, WHITE, 0.036, 0.046, 0.075)
    tiers = ((7, 0.066, 0.019, 14.0, 0.0), (7, 0.056, 0.017, 34.0, 0.006), (5, 0.042, 0.014, 54.0, 0.011), (3, 0.027, 0.010, 72.0, 0.014))
    lathe(p, JADE, [(top - 0.004, 0.012), (top + 0.016, 0.008)], n=6)
    rosette(p, (JADE, None, BLUSH), (0.0, 0.0, top + 0.004), tiers, 0.0045)
    return p


@piece("SucculentTray")
def succulent_tray():
    """Four small succulents in a row in a clay trough: a pink echeveria, a striped haworthia, a ball cactus and a green rosette."""
    p = Prop("GD_SucculentTray_01")
    outer, inner = chamfered(0.0, 0.0, 0.15, 0.045, 0.012), chamfered(0.0, 0.0, 0.142, 0.037, 0.008)
    lib.frame(p, CLAY, outer, inner, 0.006, 0.062)
    prism(p, CLAY, chamfered(0.0, 0.0, 0.1485, 0.0435, 0.0115), 0.0, 0.016)
    prism(p, SAND, chamfered(0.0, 0.0, 0.143, 0.038, 0.0085), 0.012, 0.052)
    top = 0.052
    rosette(p, (BLUSH, None, "berry_red"), (-0.103, -0.002, top - 0.0015), ((6, 0.036, 0.0125, 16.0, 0.0), (4, 0.026, 0.0105, 50.0, 0.006)), 0.0035,
            fine=False)
    for k in range(7):
        ring = 1 if k < 5 else 0
        bearing, rise = 72.0 * k + 200.0 * (1 - ring), 42.0 if ring else 74.0
        spine = arch(polar(bearing, 0.003, top - 0.002, (-0.036, 0.002)), bearing, 0.05, rise, -12.0, 2)
        leaf(p, (DEEP, WHITE, None), spine, [0.0065, 0.0055, 0.0006], 0.0025, fold=0.1, stripe=0.3)
    _ball(p, (0.034, 0.0, top), 0.027, 12, GREEN)
    for bearing, rise in ((20, 15), (80, 30), (140, 15), (200, 20), (250, 25), (290, 15), (330, 40), (110, 55), (230, 60), (350, 75)):
        way = polar(bearing, cos(radians(rise)), sin(radians(rise)))
        thorn(p, WHITE, (0.034 + way.x * 0.025, way.y * 0.025, top + 0.024 + way.z * 0.024), way, 0.009, 0.0018)
    rosette(p, (PALE, None, None), (0.1, 0.002, top + 0.001), ((5, 0.034, 0.012, 20.0, 0.0), (3, 0.025, 0.010, 52.0, 0.005)), 0.0035, turn=15.0,
            fine=False)
    for x, y, seed in ((-0.068, -0.024, 3), (0.066, -0.022, 5)):
        pebble(p, (x, y, top - 0.003), (0.016, 0.013, 0.010), seed)
    return p


def _ball(p, foot, radius, n, colour, flute=0.86):
    """A ribbed cactus ball standing on `foot`: every other point of its outline is pulled in."""
    x, y, z = foot
    share = ((-0.004, 0.55), (0.35, 0.93), (0.9, 1.0), (1.45, 0.78), (1.8, 0.3))
    lib.tube(p, colour, "z", [(z + radius * h, radius * r, radius * r, x, y) for h, r in share], n=n, flute=flute)


@piece("BarrelCactus")
def barrel_cactus():
    """A golden barrel cactus: a ribbed ball with a row of yellow spines on every rib and a woolly crown, in a blue pot."""
    p = Prop("GD_BarrelCactus_01")
    top = pot(p, BLUE, 0.04, 0.05, 0.07)
    radius, ribs = 0.055, 12
    _ball(p, (0.0, 0.0, top - 0.004), radius, 2 * ribs, GREEN)
    lathe(p, CREAM, [(top + radius * 1.72, 0.019), (top + radius * 1.83, 0.014)], n=8)
    rows = ((0.35, 0.93, -35.0), (0.68, 0.97, -12.0), (1.05, 0.95, 12.0), (1.38, 0.80, 38.0), (1.62, 0.55, 58.0))
    for k in range(ribs):
        for height, share, rise in rows:
            bearing = 360.0 * k / ribs
            way = polar(bearing, cos(radians(rise)), sin(radians(rise)))
            thorn(p, YELLOW, polar(bearing, radius * share, top - 0.004 + radius * height), way, 0.017, 0.0026)
    return p


@piece("Aloe")
def aloe():
    """An aloe vera: thick grey-green swords rising from one point, with pale teeth down both edges."""
    p = Prop("GD_Aloe_01")
    top = pot(p, CLAY, 0.05, 0.064, 0.105)
    lathe(p, JADE, [(top - 0.006, 0.02), (top + 0.022, 0.011)], n=6)
    plan = [(6, 0.20, 44.0, 0.0), (4, 0.235, 64.0, 30.0), (2, 0.26, 80.0, 75.0)]
    for count, length, rise, turn in plan:
        for k in range(count):
            bearing = turn + 360.0 * k / count
            spine = arch(polar(bearing, 0.007, top), bearing, length, rise, -16.0, 4)
            widths = [0.017, 0.0165, 0.013, 0.008, 0.0008]
            leaf(p, ("fabric_green", None, None), spine, widths, 0.006, fold=0.35)
            _teeth(p, spine, widths, bearing)
    return p


def _teeth(p, spine, widths, bearing):
    """Three pale teeth on each edge of an aloe leaf."""
    across = polar(bearing + 90.0, 1.0)
    for k in (1, 2, 3):
        way = (spine[k + 1] - spine[k]).normalized()
        up = way.cross(across)
        for side in (-1, 1):
            root = spine[k] + across * side * widths[k] * 0.84 + up * 0.3 * widths[k]
            thorn(p, CREAM, root, across * side + way * 0.7, 0.006, 0.0016)


# ===== Bonsai =======================================================================================================
def _pad(p, centre, radii, seed, leaves=26):
    """A bonsai's cloud of needles: a dark low form set thickly with short green points, lighter on top."""
    # the scatter of a fixed seed, nothing secret
    rng = random.Random(seed)  # NOSONAR
    x, y, z = centre
    rx, ry, rz = radii
    levels = ((-0.35, 0.5), (0.05, 0.84), (0.7, 0.45))
    lib.tube(p, DEEP, "z", [(z + rz * h, rx * r, ry * r, x, y) for h, r in levels], n=8)
    for k in range(leaves):
        share = 1.0 - 1.15 * (k + 0.5) / leaves
        flat = max(0.0, 1.0 - share * share) ** 0.5
        # the scatter of a fixed seed, nothing secret
        bearing = 137.5 * k + rng.uniform(-12.0, 12.0)  # NOSONAR
        way = polar(bearing, flat, share)
        root = (x + way.x * rx * 0.78, y + way.y * ry * 0.78, z + way.z * rz * 0.66)
        lift = desk.Vector((way.x, way.y, way.z + 0.45))
        thorn(p, PALE if share > 0.55 else GREEN, root, lift, 0.021, 0.0095)


@piece("Bonsai")
def bonsai():
    """A small juniper bonsai in the informal upright style: an S-shaped trunk, four pads of needles, a glazed tray with moss and a stone."""
    p = Prop("GD_Bonsai_01")
    hx, hy = 0.095, 0.065
    outer, inner = chamfered(0.0, 0.0, hx, hy, 0.02), chamfered(0.0, 0.0, hx - 0.008, hy - 0.008, 0.016)
    lib.frame(p, BLUE, outer, inner, 0.008, 0.042)
    prism(p, BLUE, chamfered(0.0, 0.0, hx - 0.0015, hy - 0.0015, 0.0195), 0.007, 0.016)
    for x in (-0.06, 0.06):
        for y in (-0.038, 0.038):
            lib.block(p, BLUE, (x - 0.014, y - 0.01, 0.0), (x + 0.014, y + 0.01, 0.009))
    prism(p, "grass", chamfered(0.0, 0.0, hx - 0.007, hy - 0.007, 0.0165), 0.012, 0.037)
    foot = 0.037
    trunk = [(-0.022, 0.006, foot - 0.006), (-0.018, 0.006, foot + 0.012), (0.012, 0.0, foot + 0.05), (0.016, -0.004, foot + 0.082),
             (-0.008, 0.0, foot + 0.12), (-0.006, 0.004, foot + 0.152), (0.008, 0.004, foot + 0.185)]
    sweep(p, BARK, trunk, [0.019, 0.0135, 0.0105, 0.009, 0.0075, 0.006, 0.004], n=6)
    limbs = ((trunk[2], (0.055, -0.008, foot + 0.066), (0.068, 0.046, 0.024), 11), (trunk[3], (-0.055, 0.0, foot + 0.103), (0.056, 0.042, 0.022), 23),
             (trunk[4], (0.046, 0.01, foot + 0.138), (0.046, 0.038, 0.02), 37))
    for start, end, size, seed in limbs:
        sweep(p, BARK, [start, ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2, start[2] + 0.006), end], [0.006, 0.005, 0.003], n=4)
        _pad(p, (end[0] * 1.1, end[1], end[2] + 0.005), size, seed)
    _pad(p, (0.006, 0.003, foot + 0.19), (0.05, 0.042, 0.028), 41, leaves=30)
    pebble(p, (-0.062, -0.026, foot - 0.003), (0.03, 0.024, 0.018), 4)
    return p


# ===== Leafy ones ===================================================================================================
def _stalk(p, x, y, foot, top, colour=LIME):
    """A bamboo stalk from `foot` to `top` with a ring at every joint."""
    joints = max(2, round((top - foot) / 0.11))
    profile = [(foot, 0.006)]
    for k in range(1, joints):
        z = foot + (top - foot) * k / joints
        profile += [(z - 0.003, 0.0058), (z, 0.0074), (z + 0.003, 0.0058)]
    lathe(p, colour, profile + [(top, 0.0056)], centre=(x, y), n=5)


@piece("LuckyBamboo")
def lucky_bamboo():
    """Five stalks of lucky bamboo of stepped heights in a glass of water and pebbles, a tuft of leaves near the top of each."""
    p = Prop("GD_LuckyBamboo_01")
    lathe(p, GLASS, [(0.0, 0.034), (0.11, 0.04), (0.11, 0.037), (0.008, 0.031)], n=10)
    lathe(p, WATER, [(0.0095, 0.0305), (0.078, 0.0345)], n=10)
    for k, (bearing, out) in enumerate(((0, 0.019), (75, 0.02), (150, 0.019), (215, 0.02), (40, 0.004))):
        x, y, _ = polar(bearing, out)
        pebble(p, (x, y, 0.0085 + 0.0006 * (k == 4)), (0.019, 0.017, 0.013), k + 2, colour=(STONE, WHITE)[k % 2])
    stalks = ((0.0, 0.005, 0.34, 10), (-0.015, 0.0, 0.29, 170), (0.015, 0.001, 0.26, 350), (-0.007, -0.014, 0.225, 235), (0.009, -0.013, 0.195, 300))
    for x, y, top, turn in stalks:
        _stalk(p, x, y, 0.012, top)
        for k, (bearing, rise, length) in enumerate(((turn, 42.0, 0.085), (turn + 130, 55.0, 0.075), (turn + 235, 68.0, 0.07))):
            root = (x, y, top - 0.006 - 0.006 * k)
            leaf(p, (GREEN, None, None), arch(root, bearing, length, rise, 60.0, 2), [0.004, 0.0115, 0.0008], 0.0014, fold=0.25)
    return p


def _bloom(p, centre, size, tilt):
    """A moth orchid flower facing -Y: three sepals behind two broad petals, a dark lip and a yellow column. tilt nods it forward."""
    c = desk.Vector(centre)
    face = desk.Vector((0.0, -cos(radians(tilt)), -sin(radians(tilt))))
    right = desk.Vector((1.0, 0.0, 0.0))
    up = right.cross(face)
    up = up if up.z > 0 else -up
    for angle, long, wide, back in ((90, 1.0, 0.30, 0.0), (215, 0.95, 0.28, 0.0), (325, 0.95, 0.28, 0.0), (18, 1.0, 0.5, 0.06), (162, 1.0, 0.5, 0.06)):
        way = right * cos(radians(angle)) + up * sin(radians(angle))
        flat = right * -sin(radians(angle)) + up * cos(radians(angle))
        foot = c + face * size * back
        spine = [foot + way * size * 0.03, foot + way * size * 0.55 + face * size * 0.06, foot + way * size * long - face * size * 0.02]
        leaf(p, (WHITE, None, None), spine, [size * wide * 0.3, size * wide, size * wide * 0.4], size * 0.035, side=flat)
    lip = [c + face * size * 0.05, c + face * size * 0.28 - up * size * 0.2, c + face * size * 0.3 - up * size * 0.46]
    leaf(p, ("berry_red", None, None), lip, [size * 0.1, size * 0.17, size * 0.05], size * 0.05, side=right)
    thorn(p, YELLOW, c + face * size * 0.12 + up * size * 0.03, face, size * 0.24, size * 0.09)


@piece("Orchid")
def orchid():
    """A moth orchid: broad strap leaves low over a white pot and one arching spray of white flowers on a stake, buds at its end."""
    p = Prop("GD_Orchid_01")
    top = pot(p, GREY, 0.044, 0.056, 0.105, n=10, soil=BARK)
    for bearing, length, rise in ((200, 0.14, 24.0), (340, 0.15, 26.0), (262, 0.11, 32.0), (80, 0.11, 30.0)):
        spine = arch(polar(bearing, 0.004, top - 0.003), bearing, length, rise, 58.0, 3)
        leaf(p, (GREEN, None, None), spine, [0.014, 0.029, 0.027, 0.004], 0.003, fold=0.22)
    stem = [(-0.008, 0.012, top - 0.006), (-0.022, 0.014, top + 0.12), (-0.03, 0.012, top + 0.24), (-0.012, 0.004, top + 0.325), (0.03, -0.008, top + 0.345),
            (0.072, -0.018, top + 0.315), (0.1, -0.024, top + 0.262)]
    sweep(p, GREEN, stem, [0.0032, 0.003, 0.0028, 0.0024, 0.002, 0.0018, 0.001], n=4)
    sweep(p, OAK, [(-0.008, 0.019, top - 0.006), (-0.0285, 0.0172, top + 0.235)], 0.002, n=4)
    for z, x, y in ((0.12, -0.0215, 0.0158), (0.215, -0.0282, 0.0148)):
        lathe(p, STEEL, [(top + z, 0.0058), (top + z + 0.006, 0.0058)], centre=(x, y), n=6)
    for (x, y, z), size, tilt in (((-0.02, -0.006, top + 0.285), 0.04, 5.0), ((0.018, -0.02, top + 0.325), 0.039, 8.0), ((0.053, -0.03, top + 0.3), 0.037, 12.0)):
        _bloom(p, (x, y, z), size, tilt)
    for start, end in (((-0.0205, 0.0075, top + 0.283), (-0.02, -0.007, top + 0.285)), ((0.016, -0.0055, top + 0.338), (0.018, -0.021, top + 0.325)),
                       ((0.053, -0.0135, top + 0.328), (0.053, -0.031, top + 0.3))):
        sweep(p, LIME, [start, end], 0.0013, n=3)
    for x, y, z, r in ((0.083, -0.021, top + 0.288, 0.009), (0.1, -0.024, top + 0.258, 0.007)):
        lathe(p, LIME, [(z - r * 1.3, r * 0.3), (z, r), (z + r * 1.2, r * 0.3)], centre=(x, y), n=5)
    return p


@piece("SpiderPlant")
def spider_plant():
    """A spider plant: a fountain of narrow arching leaves with a cream stripe, and two young plants out on long runners."""
    p = Prop("GD_SpiderPlant_01")
    top = pot(p, TEAL, 0.046, 0.06, 0.1, n=10)
    for k in range(14):
        inner = k >= 9
        bearing = 40.0 * k + 11.0 if not inner else 72.0 * k + 31.0
        length, rise = (0.15 + 0.014 * (k % 3), 60.0 + 4.0 * (k % 2)) if not inner else (0.15, 80.0)
        spine = arch(polar(bearing, 0.008, top - 0.004), bearing, length, rise, 122.0 if not inner else 70.0, 3)
        leaf(p, (GREEN, CREAM, None), spine, [0.005, 0.0085, 0.0074, 0.0006], 0.0014, fold=0.3, stripe=0.42)
    for bearing in (200, 322):
        run = arch(polar(bearing, 0.006, top), bearing, 0.195, 62.0, 138.0, 4)
        sweep(p, PALE, run, 0.0015, n=3)
        x, y, z = run[-1]
        for k in range(4):
            leaf(p, (GREEN, None, None), arch((x, y, z + 0.003), 90.0 * k + bearing, 0.036, 30.0, 80.0, 2), [0.003, 0.0045, 0.0005], 0.0012, fold=0.3)
    return p


_HEART = [(0.0, 0.0), (0.30, -0.13), (0.50, 0.12), (0.40, 0.58), (0.0, 1.0)]


def _heart_leaf(p, colour, root, bearing, rise, size, bend=45.0):
    """A pothos leaf: a plain heart, folded a little along its midrib."""
    outline = desk.mirrored([(u * size * 0.95, v * size) for u, v in _HEART])
    sheet(p, colour, outline, desk.drooping(root, bearing, rise, bend, size, fold=0.18), 0.0016)


@piece("Pothos")
def pothos():
    """A pothos in a pot raised on a wooden stand, so that its vines can trail down past the rim nearly to the desk."""
    p = Prop("GD_Pothos_01")
    lift = 0.115
    for bearing in (45, 135, 225, 315):
        x, y, _ = polar(bearing, 0.063)
        lib.block(p, OAK, (x - 0.007, y - 0.007, 0.0), (x + 0.007, y + 0.007, lift + 0.03))
    for turn, down in ((45, 0.008), (135, 0.009)):                  # one rail a shade lower, so their tops do not share a plane
        a, b = polar(turn, 0.063, lift - down), polar(turn + 180, 0.063, lift - down)
        sweep(p, OAK, [a, b], 0.008, n=4)
    low = Prop("pot")
    top = lift + pot(low, WHITE, 0.046, 0.055, 0.09, n=10)
    _raise(p, low, lift - 0.003)
    top -= 0.003
    # the scatter of a fixed seed, nothing secret
    rng = random.Random(5)  # NOSONAR
    for bearing, reach, drop in ((250, 0.088, 0.155), (305, 0.09, 0.115), (165, 0.088, 0.135), (20, 0.09, 0.15)):
        _vine(p, top, bearing, reach, drop, rng)
    for k in range(6):
        bearing = 60.0 * k + 12.0
        root = polar(bearing, 0.012, top - 0.004)
        out = polar(bearing, 0.035, top + 0.045)
        sweep(p, LIME, [root, out], 0.0016, n=3)
        _heart_leaf(p, (GREEN, PALE)[k % 3 == 0], out, bearing, 20.0, 0.056)
    return p


def _raise(p, other, z):
    """Move what was drawn in another prop up by z and into this one."""
    for colour, bm in other.parts.items():
        for face in bm.faces:
            inlay.face(p, colour, [v.co + desk.UP * z for v in face.verts])


def _vine(p, top, bearing, reach, drop, rng):
    """One trailing vine over the rim with leaves to both sides."""
    path = [polar(bearing, 0.02, top - 0.002), polar(bearing, 0.058, top + 0.034), polar(bearing, reach, top + 0.004),
            polar(bearing + 3, reach + 0.006, top - drop * 0.5), polar(bearing - 2, reach + 0.002, top - drop)]
    sweep(p, LIME, path, [0.0022, 0.0022, 0.002, 0.0018, 0.0012], n=3)
    for k, here in enumerate((path[2], path[3], path[4])):
        side = 42.0 if k % 2 else -42.0
        last = k == 2
        size = (0.054, 0.049, 0.038)[k]
        # the scatter of a fixed seed, nothing secret
        tint = PALE if rng.random() < 0.35 else GREEN  # NOSONAR
        _heart_leaf(p, tint, here, bearing + (0.0 if last else side), -35.0, size, bend=35.0)


@piece("Terrarium")
def terrarium():
    """A six-sided brass and glass terrarium with a pointed roof: gravel, charcoal and soil in layers, moss, a fern, a succulent and stones."""
    p = Prop("GD_Terrarium_01")
    radius, wall, peak = 0.085, 0.15, 0.235
    base = [polar(60.0 * k + 30.0, radius, 0.0028) for k in range(6)]
    eave = [polar(60.0 * k + 30.0, radius, wall) for k in range(6)]
    tip = desk.Vector((0.0, 0.0, peak))
    for k in range(6):
        j = (k + 1) % 6
        inlay.face(p, GLASS, [base[k], base[j], eave[j], eave[k]])
        inlay.face(p, GLASS, [eave[k], eave[j], tip])
        for a, b in ((base[k], base[j]), (base[k], eave[k]), (eave[k], eave[j]), (eave[k], tip)):
            sweep(p, BRASS, [a, b], 0.003, n=3)
    lathe(p, BRASS, [(peak - 0.006, 0.006), (peak + 0.004, 0.007), (peak + 0.012, 0.003)], n=6)
    inside, turn = radius - 0.002, pi / 6
    for colour, z0, z1 in ((STONE, 0.002, 0.018), ("black", 0.0178, 0.026), (desk.SOIL, 0.0258, 0.048)):
        shrink = 0.0 if colour == STONE else 0.0004
        lathe(p, colour, [(z0, inside - shrink), (z1, inside - shrink)], n=6, phase=turn)
    ground = 0.048
    lathe(p, "grass", [(ground - 0.002, 0.05), (ground + 0.006, 0.044), (ground + 0.012, 0.022)], centre=(-0.022, 0.012), n=8)
    for k in range(7):
        bearing = 51.4 * k
        leaf(p, (GREEN, None, None), arch((-0.024, 0.014, ground + 0.008), bearing, 0.066, 70.0, 75.0, 3), [0.003, 0.0095, 0.007, 0.0008], 0.0014, fold=0.2)
    rosette(p, (JADE, None, None), (0.034, -0.022, ground + 0.001), ((6, 0.026, 0.0085, 18.0, 0.0), (4, 0.019, 0.007, 52.0, 0.004)), 0.003)
    pebble(p, (0.03, 0.034, ground - 0.003), (0.034, 0.026, 0.026), 6)
    pebble(p, (-0.012, -0.046, ground - 0.003), (0.022, 0.018, 0.014), 9, colour=WHITE)
    return p


# ===== Floor plants =================================================================================================
# half of a monstera leaf, stalk to tip, one unit long: deep splits run in from the edge towards the midrib
_SPLIT = [(0.0, 0.0), (0.22, -0.16), (0.44, -0.06), (0.50, 0.12), (0.17, 0.22), (0.50, 0.24), (0.47, 0.42), (0.15, 0.43), (0.42, 0.52), (0.35, 0.68),
          (0.12, 0.62), (0.25, 0.78), (0.0, 1.0)]


@piece("Monstera")
def monstera():
    """A monstera: big heart-shaped leaves split from the edge nearly to the midrib, on long stalks from one foot, in a white planter."""
    p = Prop("GD_Monstera_01")
    top = pot(p, WHITE, 0.105, 0.14, 0.26, n=12, lip=0.008, wall=0.012)
    plan = ((272, 0.22, 0.64, 0.30, -34), (322, 0.24, 0.80, 0.30, -24), (212, 0.24, 0.77, 0.30, -24), (28, 0.23, 0.68, 0.28, -10),
            (150, 0.23, 0.72, 0.28, -10), (90, 0.18, 0.86, 0.27, -5), (290, 0.11, 0.985, 0.30, -20), (240, 0.24, 0.45, 0.24, -24),
            (340, 0.24, 0.47, 0.24, -24))
    for k, (bearing, out, height, size, rise) in enumerate(plan):
        foot, end = polar(bearing, 0.03, top - 0.01), polar(bearing, out * 0.8, height)
        sweep(p, LIME, [foot, polar(bearing, out * 0.32, top + (height - top) * 0.6), end], [0.0085, 0.007, 0.005], n=4)
        outline = desk.mirrored([(u * size, v * size) for u, v in _SPLIT])
        sheet(p, (GREEN, DEEP)[k % 3 == 1], outline, desk.drooping(end, bearing, rise, 48.0, size, fold=0.16), 0.004)
    return p


@piece("FiddleLeafFig")
def fiddle_leaf_fig():
    """A fiddle-leaf fig as a small tree: a bare slim trunk, big violin-shaped leaves with a pale midrib, a grey planter on wooden legs."""
    p = Prop("GD_FiddleLeafFig_01")
    lift = 0.1
    planter = Prop("planter")
    top = lift + pot(planter, GREY, 0.13, 0.145, 0.25, n=12, lip=0.002, wall=0.014)
    _raise(p, planter, lift)
    for bearing in (45, 135, 225, 315):
        x, y, _ = polar(bearing, 0.15)
        lib.block(p, OAK, (x - 0.013, y - 0.013, 0.0), (x + 0.013, y + 0.013, lift + 0.12))
    for turn, down in ((45, 0.012), (135, 0.0135)):
        sweep(p, OAK, [polar(turn, 0.15, lift - down), polar(turn + 180, 0.15, lift - down)], 0.016, n=4)
    trunk = [(0.0, 0.0, top - 0.02), (0.012, 0.004, top + 0.3), (-0.01, 0.0, top + 0.62), (0.006, 0.0, top + 0.9), (0.0, 0.0, top + 1.0)]
    sweep(p, BARK, trunk, [0.016, 0.0135, 0.0115, 0.008, 0.006], n=6)
    count = 21
    for k in range(count):
        share = k / (count - 1)
        height = top + 0.42 + 0.58 * share
        length = 0.34 - 0.13 * share
        bearing = 137.5 * k + 20.0
        low, high = next((a, b) for a, b in zip(trunk[1:], trunk[2:]) if height <= b[2] + 0.001)
        along = (height - low[2]) / (high[2] - low[2])
        stem = polar(bearing, 0.003, height, [u + (v - u) * along for u, v in zip(low[:2], high[:2])])
        rise = 18.0 + 52.0 * share
        spine = arch(stem, bearing, length, rise, 62.0 - 20.0 * share, 4)
        widths = [0.006, length * 0.19, length * 0.22, length * 0.33, length * 0.04]
        leaf(p, ((GREEN, DEEP)[k % 2], PALE, None), spine, widths, 0.004, fold=0.2, stripe=0.07)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
