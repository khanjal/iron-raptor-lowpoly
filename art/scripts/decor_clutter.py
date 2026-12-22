"""Plants, toys and household clutter, drawn so each reads on a 256 px thumbnail by:

  potted plant   broad pointed leaves arching out of a rimmed terracotta pot
  cactus         a ribbed saguaro with two upturned arms and a pink flower
  hanging plant  three cords from a hook to a pot with trailing vines
  doll           a big head with yellow yarn plaits and a flared dress
  toy blocks     bright cubes with a shape on each face, one set askew on top
  backpack       a rounded pack with a front pocket, top flap, loop and straps
  boots          a tall shaft, a round toe on a thick sole, laces
  broom          a long handle and a flared straw head bound in red
  coat hooks     coats with collars and sleeves, a scarf and a hat on a rail
  doormat        a bordered coir mat with a zigzag
  extinguisher   a domed red bottle with a valve, lever, hose and label
  first aid kit  a white case with a raised red cross, handle and catches
  flashlight     a ribbed barrel with a flared head and a warm lens
  ironing board  a pointed top on crossed legs
  laundry basket a slatted basket heaped with clothes, a sleeve hanging out
  lunchbox       a tin with a domed lid, handle and catches
  mop bucket     a bucket with a wringer and a string mop standing in it
  picnic basket  banded wicker with a high arched handle and a checked cloth
  thermos        a banded bottle with a cup cap and a side handle
  trash can      a ribbed tapered can with a domed lid and knob
  umbrella stand two furled umbrellas with hooked handles in a tube
"""

from math import cos, pi, radians, sin

from mathutils import Vector

from decor_shapes import (BLACK, BLUE, CLUTTER, COPPER, CREAM, GALV, GRASS, GREEN, GREY, LEAF, METAL, MUSTARD, PLANTS, RED, RUBBER, TRIM, WHITE,
                          WOOD_DARK, WOOD_LIGHT, YELLOW, blob, block, flat, hoop, oval, piece, post, prism, rrect, shell, side_prism, slab, star,
                          tube, turned)
from props_lib import Prop, lathe

SKIN = "skin"
PINK = "fabric_pink"
TERRACOTTA = "terracotta"
STRAW = "straw"
LINEN = "linen"
CANVAS = "tan"
DENIM = "fabric_blue"
BROWN = "fabric_brown"


def _leaf(p, root, bearing, out, rise, wide, colour=LEAF):
    """A pointed leaf that climbs from `root` and arches over towards its tip."""
    a = radians(bearing)
    away, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
    base = Vector(root)
    spine = [base, base + away * out * 0.35 + Vector((0, 0, rise * 0.8)), base + away * out * 0.72 + Vector((0, 0, rise)),
             base + away * out + Vector((0, 0, rise * 0.62))]
    widths = [0.008, wide, wide * 0.8, 0.002]
    loops = []
    for pt, w in zip(spine, widths):
        lift = Vector((0, 0, min(w, 0.012) * 0.5))
        loops.append([pt - side * w, pt - lift, pt + side * w, pt + lift])
    p.loft_rings(colour, loops)


@piece(PLANTS, "PottedPlant")
def potted_plant():
    p = Prop("GD_PottedPlant_01")
    lathe(p, TERRACOTTA, [(0.0, 0.115), (0.215, 0.158), (0.215, 0.174), (0.262, 0.176)], n=10)
    lathe(p, "dirt", [(0.256, 0.150), (0.272, 0.120)], n=10)
    for k in range(7):
        _leaf(p, (0, 0, 0.265), 51.4 * k, 0.170, 0.190 + 0.035 * (k % 2), 0.050)
    for k in range(5):
        _leaf(p, (0, 0, 0.268), 72 * k + 25, 0.100, 0.340 + 0.040 * (k % 2), 0.046, "plant_green" if k % 2 else GRASS)
    _leaf(p, (0, 0, 0.270), 200, 0.030, 0.490, 0.036, GRASS)
    return p


def _ribbed(p, path, radius, n=8):
    tube(p, LEAF, path, radius, n=n)
    blob(p, LEAF, tuple(path[-1]), (radius, radius, radius * 0.9), n=n, rings=2)
    for k in range(n):
        a = 2 * pi * k / n
        off = Vector((cos(a), sin(a), 0)) * radius * 1.04
        foot, head = (Vector(v) + off for v in path[-2:])
        inset = (head - foot).normalized() * 0.007
        tube(p, "pine", [foot + inset, head - inset], 0.0055, n=3)


@piece(PLANTS, "Cactus")
def cactus():
    p = Prop("GD_Cactus_01")
    lathe(p, TERRACOTTA, [(0.0, 0.056), (0.095, 0.074), (0.095, 0.086), (0.125, 0.086)], n=10)
    lathe(p, "dirt", [(0.120, 0.072), (0.132, 0.056)], n=10)
    _ribbed(p, [(0, 0, 0.125), (0, 0, 0.375)], 0.043)
    _ribbed(p, [(0.030, 0, 0.225), (0.082, 0, 0.232), (0.084, 0, 0.318)], 0.024)
    _ribbed(p, [(-0.030, 0, 0.190), (-0.076, 0, 0.196), (-0.078, 0, 0.262)], 0.021)
    prism(p, "pink", star(0.0, 0.415, 0.030, 0.014, 6), -0.008, 0.008)
    blob(p, YELLOW, (0, -0.008, 0.415), (0.009, 0.006, 0.009), n=6, rings=1)
    return p


@piece(PLANTS, "HangingPlant")
def hanging_plant():
    p = Prop("GD_HangingPlant_01")
    hoop(p, METAL, (0, 0, -0.022), 0.018, 0.022, 0.0045, n=8)
    lathe(p, TERRACOTTA, [(-0.640, 0.070), (-0.530, 0.118), (-0.505, 0.126), (-0.480, 0.126)], n=10)
    lathe(p, "dirt", [(-0.485, 0.110), (-0.470, 0.085)], n=10)
    for k in range(3):
        a = radians(120 * k + 30)
        tube(p, CANVAS, [(0, 0, -0.040), (0.120 * cos(a), 0.120 * sin(a), -0.485)], 0.0045, n=4)
    for k in range(6):
        _leaf(p, (0, 0, -0.475), 60 * k, 0.110, 0.075 + 0.020 * (k % 2), 0.032)
    for k, drop in enumerate((0.33, 0.22, 0.28, 0.18, 0.31)):
        a = radians(72 * k + 10)
        d = Vector((cos(a), sin(a), 0))
        vine = [d * 0.105 + Vector((0, 0, -0.482)), d * 0.142 + Vector((0, 0, -0.505)), d * 0.146 + Vector((0, 0, -0.505 - drop * 0.5)),
                d * 0.130 + Vector((0, 0, -0.505 - drop))]
        tube(p, LEAF, vine, 0.0045, n=4)
        for i, pt in enumerate(vine[1:]):
            blob(p, GRASS if i % 2 else LEAF, tuple(pt + d * 0.008), (0.026, 0.026, 0.017), n=6, rings=1, rot=(20, 15 * i, 72 * k))
    return p


@piece("toys", "Doll")
def doll():
    p = Prop("GD_Doll_01")
    for s in (-1, 1):
        blob(p, BLACK, (s * 0.024, -0.008, 0.014), (0.017, 0.027, 0.014), n=8, rings=1)
        tube(p, SKIN, [(s * 0.022, 0, 0.018), (s * 0.022, 0, 0.085)], 0.012, n=6)
        tube(p, PINK, [(s * 0.028, 0, 0.175), (s * 0.052, 0, 0.158)], [0.020, 0.015], n=6)
        tube(p, SKIN, [(s * 0.050, 0, 0.160), (s * 0.074, -0.004, 0.112)], 0.010, n=6)
        blob(p, SKIN, (s * 0.076, -0.004, 0.106), (0.013, 0.012, 0.015), n=6, rings=1)
    lathe(p, PINK, [(0.062, 0.074), (0.085, 0.064), (0.160, 0.030), (0.192, 0.030)], n=10)
    lathe(p, WHITE, [(0.064, 0.0738), (0.080, 0.0668)], n=10, cap=False)
    blob(p, SKIN, (0, 0, 0.250), (0.062, 0.056, 0.064), n=10, rings=3)
    blob(p, YELLOW, (0, 0.012, 0.278), (0.070, 0.062, 0.050), n=10, rings=3)
    flat(p, YELLOW, oval(0, -0.040, 0.046, 0.016, 8), 0.292, 0.308)
    for s in (-1, 1):
        tube(p, YELLOW, [(s * 0.055, 0.008, 0.268), (s * 0.078, 0.004, 0.232), (s * 0.076, 0.000, 0.196)], [0.020, 0.018, 0.008], n=6)
        blob(p, RED, (s * 0.075, 0.004, 0.232), (0.022, 0.022, 0.008), n=6, rings=1)
        blob(p, BLACK, (s * 0.022, -0.054, 0.254), (0.0075, 0.005, 0.009), n=6, rings=1)
        blob(p, "pink", (s * 0.036, -0.043, 0.233), (0.010, 0.005, 0.007), n=6, rings=1)
    tube(p, RED, [(-0.012, -0.050, 0.228), (0, -0.051, 0.222), (0.012, -0.050, 0.228)], 0.0028, n=4)
    return p


def _toy_block(p, colour, mark, centre, turn, shape):
    cx, cy, cz = centre
    size = 0.060
    if turn == 0:
        block(p, colour, (cx, cy), (size, size), 0.007, cz - size / 2, cz + size / 2, 0.005, steps=1)
    else:
        p.box(colour, centre, (size, size, size), rot=(0, 0, turn))
    a = radians(turn)
    front = Vector((sin(a), -cos(a), 0))
    right = Vector((cos(a), sin(a), 0))
    origin = Vector(centre) + front * (size / 2)
    pts = [origin + right * x + Vector((0, 0, z)) for x, z in shape]
    p.loft_rings(mark, [[v - front * 0.001 for v in pts], [v + front * 0.003 for v in pts]])
    flat(p, mark, oval(cx, cy, 0.017, 0.017, 4, a), cz + size / 2 - 0.001, cz + size / 2 + 0.002)


@piece("toys", "ToyBlocks")
def toy_blocks():
    p = Prop("GD_ToyBlocks_01")
    _toy_block(p, RED, YELLOW, (-0.066, 0.006, 0.030), 0, star(0, 0, 0.021, 0.009, 5, pi / 2))
    _toy_block(p, BLUE, WHITE, (0.000, -0.004, 0.030), 0, oval(0, 0, 0.018, 0.018, 8))
    _toy_block(p, YELLOW, RED, (0.066, 0.008, 0.030), 0, [(-0.019, -0.015), (0.019, -0.015), (0.0, 0.020)])
    _toy_block(p, GREEN, WHITE, (-0.030, 0.000, 0.090), 22, turned(0, 0, 0.028, 0.028))
    return p


@piece(CLUTTER, "Backpack")
def backpack():
    p = Prop("GD_Backpack_01")
    slab(p, GREEN, (0, 0.190), (0.300, 0.380), 0.110, -0.070, 0.070, 0.022, steps=3)
    slab(p, GREEN, (0, 0.105), (0.230, 0.170), 0.050, -0.112, -0.060, 0.016)
    tube(p, BLACK, [(-0.090, -0.111, 0.160), (0.090, -0.111, 0.160)], 0.005, n=4)
    side_prism(p, "pine", [(-0.092, 0.270), (-0.076, 0.360), (-0.030, 0.388), (0.040, 0.388), (0.040, 0.374), (-0.028, 0.372), (-0.064, 0.346), (-0.072, 0.266)], 0.116, 0.006)
    p.box(BLACK, (0, -0.090, 0.305), (0.028, 0.012, 0.080), rot=(-10, 0, 0))
    p.box(GALV, (0, -0.094, 0.272), (0.042, 0.014, 0.022))
    hoop(p, BLACK, (0, 0.010, 0.385), 0.045, 0.028, 0.008, n=8)
    for s in (-1, 1):
        tube(p, BLACK, [(s * 0.070, 0.050, 0.360), (s * 0.085, 0.102, 0.320), (s * 0.095, 0.108, 0.160), (s * 0.085, 0.060, 0.045)], 0.014, n=6)
    return p


def _boot(p, x, turn, y):
    a = radians(turn)

    def at(dx, dy, z):
        return (x + dx * cos(a) - dy * sin(a), y + dx * sin(a) + dy * cos(a), z)

    def foot(colour, half, length, front, z0, z1):
        pts = [(at(dx, dy, 0)[0], at(dx, dy, 0)[1]) for dx, dy in ((-half, length), (-half, front + 0.04), (-half * 0.6, front), (half * 0.6, front), (half, front + 0.04), (half, length))]
        flat(p, colour, pts, z0, z1)

    foot(RUBBER, 0.060, 0.072, -0.150, 0.0, 0.030)
    foot(WOOD_DARK, 0.054, 0.066, -0.142, 0.028, 0.070)
    blob(p, WOOD_DARK, at(0, -0.090, 0.066), (0.050, 0.055, 0.032), n=8, rings=2, rot=(0, 0, turn))
    for z0, z1, r in ((0.050, 0.150, 0.056), (0.148, 0.270, 0.060)):
        post(p, WOOD_DARK, at(0, 0.014, z0), at(0, 0.014, z1), r - 0.006, r, n=10)
    post(p, BROWN, at(0, 0.014, 0.262), at(0, 0.014, 0.296), 0.065, 0.065, n=10)
    for k in range(4):
        z = 0.100 + 0.042 * k
        tube(p, CANVAS, [at(-0.026, -0.040 - 0.002 * k, z), at(0.026, -0.040 - 0.002 * k, z + 0.014)], 0.0055, n=4)


@piece(CLUTTER, "BootsPair")
def boots_pair():
    p = Prop("GD_BootsPair_01")
    _boot(p, -0.078, 0.0, 0.020)
    _boot(p, 0.084, 16.0, 0.000)
    return p


@piece(CLUTTER, "Broom")
def broom():
    p = Prop("GD_Broom_01")
    tube(p, WOOD_LIGHT, [(0, 0, 0.270), (0, 0, 1.340)], 0.015, n=8)
    blob(p, RED, (0, 0, 1.338), (0.019, 0.019, 0.022), n=8, rings=1)
    post(p, WOOD_DARK, (0, 0, 0.255), (0, 0, 0.320), 0.040, 0.022, n=8)
    head = [(0.262, 0.055, 0.028), (0.200, 0.075, 0.032), (0.110, 0.125, 0.030), (0.040, 0.150, 0.026)]
    p.loft_rings(STRAW, [[Vector((x, y, z)) for x, y in rrect(0, 0, 2 * w, 2 * d, d * 0.8, 1)] for z, w, d in head])
    for k in range(9):
        x = -0.132 + 0.033 * k
        post(p, STRAW, (x * 1.12, 0, 0.001 + 0.006 * (k % 2)), (x, 0, 0.052), 0.008, 0.019, n=5)
    for z, w, d in ((0.225, 0.074, 0.035), (0.170, 0.094, 0.036)):
        flat(p, RED, rrect(0, 0, 2 * w, 2 * d, 0.024, 1), z - 0.008, z + 0.008)
    return p


def _coat(p, colour, x, long, wide, depth):
    """A hanging coat: a collar, sloping shoulders, two sleeves and a front seam with buttons."""
    top = -0.060
    body = [(x - 0.035, top), (x + 0.035, top), (x + wide * 0.42, top - 0.105), (x + wide * 0.50, top - long), (x - wide * 0.50, top - long), (x - wide * 0.42, top - 0.105)]
    prism(p, colour, body, depth - 0.028, depth + 0.028)
    for s in (-1, 1):
        tube(p, colour, [(x + s * wide * 0.34, depth - 0.010, top - 0.095), (x + s * wide * 0.50, depth - 0.016, top - 0.330),
                         (x + s * wide * 0.50, depth - 0.022, top - long * 0.72)], [0.042, 0.038, 0.030], n=6)
        prism(p, colour, [(x + s * 0.008, top + 0.012), (x + s * 0.070, top - 0.014), (x + s * 0.040, top - 0.095), (x + s * 0.004, top - 0.070)],
              depth - 0.040 - 0.002 * s, depth - 0.022)
    for k in range(3):
        p.cyl(METAL, (x, depth - 0.031, top - 0.17 - 0.13 * k), 0.014, 0.010, n=8, axis="y")


@piece(CLUTTER, "CoatHooks")
def coat_hooks():
    """Against a wall, origin at the centre of the rail."""
    p = Prop("GD_CoatHooks_01")
    slab(p, WOOD_DARK, (0, 0), (1.040, 0.100), 0.020, -0.015, 0.015, 0.005, steps=1)
    for x in (-0.420, -0.180, 0.120, 0.420):
        tube(p, METAL, [(x, -0.010, 0.000), (x, -0.075, -0.012), (x, -0.095, 0.022)], 0.010, n=6)
        blob(p, METAL, (x, -0.095, 0.024), (0.015, 0.015, 0.015), n=6, rings=1)
    _coat(p, BROWN, -0.320, 0.840, 0.330, -0.070)
    _coat(p, DENIM, 0.045, 0.720, 0.300, -0.068)
    for s, drop in ((-1, 0.560), (1, 0.470)):
        tube(p, MUSTARD, [(0.120, -0.070, 0.000), (0.120 + s * 0.035, -0.102, -0.060), (0.120 + s * 0.045, -0.110, -drop)], 0.022, n=6)
    lathe(p, CANVAS, [(0.000, 0.125), (0.014, 0.128), (0.022, 0.070), (0.095, 0.058), (0.108, 0.030)], n=12, cx=0.400, cy=-0.085, z0=-0.075)
    lathe(p, RED, [(0.022, 0.0715), (0.042, 0.0685)], n=12, cx=0.400, cy=-0.085, z0=-0.075, cap=False)
    return p


@piece(CLUTTER, "Doormat")
def doormat():
    p = Prop("GD_Doormat_01")
    block(p, BROWN, (0, 0), (0.700, 0.450), 0.030, 0.0, 0.020, 0.005, steps=1)
    for inset, colour in ((0.050, MUSTARD), (0.072, BROWN)):
        flat(p, colour, rrect(0, 0, 0.700 - 2 * inset, 0.450 - 2 * inset, 0.020, 1), 0.018 + inset * 0.02, 0.020 + inset * 0.04)
    peaks = [(-0.240 + 0.080 * k, 0.045 if k % 2 else -0.045) for k in range(7)]
    flat(p, MUSTARD, [(x, y + 0.028) for x, y in peaks] + [(x, y - 0.028) for x, y in reversed(peaks)], 0.0222, 0.0255)
    return p


@piece(CLUTTER, "FireExtinguisher")
def fire_extinguisher():
    p = Prop("GD_FireExtinguisher_01")
    lathe(p, RED, [(0.0, 0.060), (0.018, 0.070), (0.350, 0.070), (0.392, 0.055), (0.415, 0.026)], n=12)
    lathe(p, BLACK, [(0.0, 0.0615), (0.016, 0.0715)], n=12, cap=False)
    lathe(p, CREAM, [(0.140, 0.0712), (0.265, 0.0712)], n=12, cap=False)
    prism(p, RED, turned(0, 0.215, 0.050, 0.030), -0.073, -0.068)
    post(p, GALV, (0, 0, 0.410), (0, 0, 0.455), 0.028, 0.024, n=8)
    p.box(BLACK, (0.038, 0, 0.471), (0.118, 0.026, 0.016), rot=(0, -10, 0))
    p.box(BLACK, (0.032, 0, 0.454), (0.096, 0.024, 0.014))
    p.cyl(WHITE, (0, -0.030, 0.438), 0.018, 0.016, n=10, axis="y")
    tube(p, BLACK, [(-0.020, 0, 0.440), (-0.085, 0, 0.428), (-0.105, 0, 0.330), (-0.088, -0.020, 0.210)], 0.011, n=6)
    tube(p, BLACK, [(-0.089, -0.019, 0.220), (-0.084, -0.030, 0.160)], [0.013, 0.021], n=8)
    return p


@piece(CLUTTER, "FirstAidKit")
def first_aid():
    p = Prop("GD_FirstAidKit_01")
    slab(p, WHITE, (0, -0.012), (0.260, 0.176), 0.024, -0.045, 0.045, 0.008)
    slab(p, GREY, (0, -0.012), (0.264, 0.180), 0.026, -0.004, 0.004, 0.002, steps=2)
    cross = [(-0.022, 0.050), (0.022, 0.050), (0.022, 0.022), (0.050, 0.022), (0.050, -0.022), (0.022, -0.022), (0.022, -0.050), (-0.022, -0.050),
             (-0.022, -0.022), (-0.050, -0.022), (-0.050, 0.022), (-0.022, 0.022)]
    prism(p, RED, [(x, z - 0.012) for x, z in cross], -0.051, -0.043)
    tube(p, METAL, [(-0.046, 0, 0.070), (-0.038, 0, 0.098), (0.038, 0, 0.098), (0.046, 0, 0.070)], 0.010, n=6)
    for x in (-0.085, 0.085):
        p.box(GALV, (x, -0.047, 0.056), (0.026, 0.010, 0.034))
    return p


@piece(CLUTTER, "Flashlight")
def flashlight():
    """Lying on the floor, the lens towards the front."""
    p = Prop("GD_Flashlight_01")
    axis = 0.033

    def along(colour, stations, n=12):
        tube(p, colour, [(0, y, axis) for y, _ in stations], [r for _, r in stations], n=n)

    along(BLACK, [(0.112, 0.021), (-0.050, 0.021)])
    for k in range(5):
        along(METAL, [(0.078 - 0.022 * k, 0.0235), (0.066 - 0.022 * k, 0.0235)])
    along(METAL, [(0.126, 0.024), (0.108, 0.024)])
    along(METAL, [(-0.046, 0.022), (-0.070, 0.033), (-0.112, 0.033)])
    along(GALV, [(-0.108, 0.0335), (-0.120, 0.0335)])
    along("glow_amber", [(-0.118, 0.027), (-0.124, 0.024)])
    p.box(RED, (0, -0.014, 0.055), (0.016, 0.028, 0.008))
    return p


@piece(CLUTTER, "IroningBoard")
def ironing_board():
    p = Prop("GD_IroningBoard_01")
    outline = [(0.600, 0.130), (0.200, 0.160), (-0.260, 0.135), (-0.520, 0.060), (-0.600, 0.000), (-0.520, -0.060), (-0.260, -0.135), (0.200, -0.160), (0.600, -0.130)]
    flat(p, GALV, outline, 0.820, 0.840)
    flat(p, GREY, [(x * 1.004, y * 1.03) for x, y in outline], 0.838, 0.866)
    for k in range(4):
        flat(p, DENIM, turned(-0.280 + 0.220 * k, 0.0, 0.050, 0.240), 0.865, 0.8675)
    for x0, x1, y in ((-0.320, 0.360, 0.085), (0.320, -0.360, 0.060)):
        for s in (-1, 1):
            tube(p, GALV, [(x0, s * y, 0.012), (x1, s * y, 0.825)], 0.014, n=6)
        tube(p, METAL, [(x0, -y - 0.060, 0.016), (x0, y + 0.060, 0.016)], 0.016, n=6)
    tube(p, METAL, [(0.0197, -0.098, 0.4185), (0.0197, 0.098, 0.4185)], 0.012, n=6)
    return p


@piece(CLUTTER, "LaundryBasket")
def laundry_basket():
    p = Prop("GD_LaundryBasket_01")

    def ring(w, d, z):
        return [Vector((x, y, z)) for x, y in rrect(0, 0, w, d, 0.070, 2)]

    p.loft_rings(WOOD_LIGHT, [ring(0.420, 0.290, 0.0), ring(0.520, 0.370, 0.480)])
    for z, w, d in ((0.020, 0.432, 0.302), (0.250, 0.480, 0.340), (0.470, 0.534, 0.384)):
        p.loft_rings(WOOD_DARK, [ring(w, d, z - 0.018), ring(w + 0.008, d + 0.008, z + 0.018)])
    for x in (-0.130, -0.045, 0.045, 0.130):
        for s in (-1, 1):
            tube(p, WOOD_DARK, [(x * 0.90, s * 0.147, 0.040), (x, s * 0.180, 0.450)], 0.011, n=4)
    blob(p, LINEN, (-0.090, 0.000, 0.490), (0.150, 0.140, 0.075), n=8, rings=2, rot=(0, 8, 15))
    blob(p, DENIM, (0.100, 0.030, 0.505), (0.140, 0.125, 0.085), n=7, rings=2, rot=(10, -12, -20))
    blob(p, RED, (0.030, -0.075, 0.525), (0.095, 0.085, 0.050), n=7, rings=2, rot=(-8, 6, 40))
    tube(p, DENIM, [(0.120, -0.120, 0.520), (0.135, -0.205, 0.500), (0.140, -0.212, 0.300)], [0.040, 0.036, 0.027], n=6)
    return p


@piece(CLUTTER, "Lunchbox")
def lunchbox():
    p = Prop("GD_Lunchbox_01")
    slab(p, GALV, (0, 0.072), (0.250, 0.144), 0.018, -0.050, 0.050, 0.008, steps=1)
    lid = [(-0.125, 0.140), (0.125, 0.140), (0.122, 0.168), (0.095, 0.198), (0.050, 0.212), (-0.050, 0.212), (-0.095, 0.198), (-0.122, 0.168)]
    prism(p, RED, lid, -0.052, 0.052)
    tube(p, METAL, [(-0.052, 0, 0.206), (-0.044, 0, 0.234), (0.044, 0, 0.234), (0.052, 0, 0.206)], 0.010, n=6)
    for x in (-0.070, 0.070):
        p.box(METAL, (x, -0.055, 0.142), (0.024, 0.010, 0.038))
    prism(p, CREAM, turned(0, 0.066, 0.090, 0.050), -0.054, -0.047)
    return p


@piece(CLUTTER, "MopBucket")
def mop_bucket():
    p = Prop("GD_MopBucket_01")
    shell(p, BLUE, [(0.0, 0.140), (0.300, 0.188), (0.318, 0.200), (0.334, 0.188), (0.300, 0.172), (0.030, 0.128)], n=12)
    lathe(p, BLUE, [(0.004, 0.135), (0.030, 0.140)], n=12)
    lathe(p, "water_blue", [(0.070, 0.130), (0.085, 0.142)], n=12)
    hoop(p, GALV, (0, 0, 0.318), 0.200, 0.105, 0.006, turn=90, n=12)
    foot, tip = Vector((-0.030, -0.010, 0.200)), Vector((0.090, 0.055, 1.340))
    tube(p, WOOD_LIGHT, [foot, tip], 0.015, n=8)
    post(p, RED, (-0.032, -0.011, 0.180), (-0.022, -0.006, 0.275), 0.046, 0.022, n=8)
    for k in range(9):
        a = radians(40 * k)
        d = Vector((cos(a), sin(a), 0))
        tube(p, CREAM, [foot, Vector((-0.030, -0.010, 0.150)) + d * 0.065, Vector((-0.030, -0.010, 0.078)) + d * 0.095], 0.017, n=5)
    return p


@piece(CLUTTER, "PicnicBasket")
def picnic_basket():
    p = Prop("GD_PicnicBasket_01")

    def ring(w, d, z):
        return [Vector((x, y, z)) for x, y in rrect(0, 0, w, d, 0.060, 2)]

    p.loft_rings(WOOD_LIGHT, [ring(0.420, 0.270, 0.0), ring(0.480, 0.320, 0.215)])
    for z, w, d in ((0.045, 0.438, 0.284), (0.110, 0.456, 0.299), (0.175, 0.475, 0.314)):
        p.loft_rings("straw", [ring(w, d, z - 0.014), ring(w + 0.004, d + 0.003, z + 0.014)])
    for s in (-1, 1):
        block(p, WOOD_DARK, (s * 0.124, 0), (0.236, 0.328), 0.040, 0.212, 0.244, 0.007, steps=1)
    tube(p, WOOD_DARK, [(0, -0.150, 0.130), (0, -0.160, 0.270), (0, -0.080, 0.365), (0, 0.080, 0.365), (0, 0.160, 0.270), (0, 0.150, 0.130)], 0.015, n=6)
    cloth = [(0.040, 0.228), (0.200, 0.228), (0.120, 0.090)]
    prism(p, "fabric_red", cloth, -0.174, -0.160)
    for k, (x, z) in enumerate(((0.080, 0.205), (0.130, 0.205), (0.105, 0.170), (0.155, 0.205), (0.120, 0.135))):
        prism(p, WHITE, turned(x, z, 0.022, 0.022), -0.1765 - 0.0002 * k, -0.170)
    return p


@piece(CLUTTER, "Thermos")
def thermos():
    p = Prop("GD_Thermos_01")
    lathe(p, GREEN, [(0.0, 0.040), (0.014, 0.046), (0.200, 0.046), (0.232, 0.034), (0.246, 0.034)], n=12)
    for z in (0.026, 0.182):
        lathe(p, GALV, [(z - 0.009, 0.0475), (z + 0.009, 0.0475)], n=12, cap=False)
    lathe(p, GALV, [(0.240, 0.038), (0.292, 0.035), (0.308, 0.027)], n=12)
    tube(p, BLACK, [(0.043, 0, 0.175), (0.076, 0, 0.162), (0.076, 0, 0.078), (0.043, 0, 0.062)], 0.008, n=6)
    return p


@piece(CLUTTER, "TrashCan_Indoor")
def trash_can():
    p = Prop("GD_TrashCan_01")
    lathe(p, GALV, [(0.0, 0.155), (0.022, 0.165), (0.320, 0.190)], n=12)
    for z in (0.035, 0.295):
        lathe(p, METAL, [(h, 0.1660 + (h - 0.022) * 0.0839) for h in (z - 0.011, z + 0.011)], n=12, cap=False)
    for k in range(12):
        a = radians(30 * k + 15)
        tube(p, METAL, [(r * cos(a), r * sin(a), z) for r, z in ((0.163, 0.050), (0.180, 0.275))], 0.005, n=4)
    lathe(p, GALV, [(0.318, 0.202), (0.340, 0.202), (0.385, 0.140), (0.402, 0.060)], n=12)
    post(p, BLACK, (0, 0, 0.398), (0, 0, 0.420), 0.022, 0.030, n=8)
    return p


@piece(CLUTTER, "UmbrellaStand")
def umbrella_stand():
    p = Prop("GD_UmbrellaStand_01")
    shell(p, METAL, [(0.0, 0.112), (0.470, 0.112), (0.482, 0.126), (0.500, 0.112), (0.480, 0.096), (0.030, 0.096)], n=10)
    lathe(p, METAL, [(0.004, 0.105), (0.030, 0.108)], n=10)
    for z in (0.060, 0.420):
        lathe(p, COPPER, [(z - 0.012, 0.1135), (z + 0.012, 0.1135)], n=10, cap=False)
    for colour, foot, head in ((BLUE, (0.030, -0.010, 0.030), (0.088, -0.020, 0.800)), (RED, (-0.030, 0.020, 0.030), (-0.082, 0.050, 0.770))):
        a, b = Vector(foot), Vector(head)
        d = b - a
        tube(p, METAL, [a, b], 0.006, n=6)
        tube(p, colour, [a + d * 0.12, a + d * 0.30, a + d * 0.80, a + d * 0.86], [0.008, 0.026, 0.040, 0.008], n=7)
        out = Vector((d.x, d.y, 0)).normalized()
        hook = [b, b + Vector((0, 0, 0.075)), b + out * 0.025 + Vector((0, 0, 0.105)), b + out * 0.058 + Vector((0, 0, 0.088)), b + out * 0.062 + Vector((0, 0, 0.050))]
        tube(p, WOOD_DARK, hook, 0.011, n=6)
    return p
