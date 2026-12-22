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
  flashlight     a ribbed barrel; reflector and warm bulb behind a clear lens
  ironing board  a pointed top on crossed legs
  laundry basket a slatted basket heaped with clothes, a sleeve hanging out
  mop bucket     a bucket with a wringer and a string mop standing in it
  thermos        a banded bottle with a cup cap and a side handle
  trash can      a ribbed tapered can with a domed lid and knob
  umbrella stand two furled umbrellas with hooked handles in a tube
"""

from math import cos, pi, radians, sin

from mathutils import Vector

from decor_shapes import (BLACK, BLUE, CLUTTER, COPPER, CREAM, GALV, GRASS, GREEN, GREY, LEAF, METAL, MUSTARD, PLANTS, RED, RUBBER, TRIM, WHITE,
                          WOOD_DARK, WOOD_LIGHT, YELLOW, blob, block, flat, hoop, oval, piece, post, prism, rrect, shell, side_prism, slab, star,
                          tube, turned, paint, recolour, fan)
from props_lib import Prop, lathe

SKIN = "skin"
LINING = "tan"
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


def _blade(p, root, bearing, lean, tall, half, twist):
    """One sword leaf of a snake plant: a thick green blade with a yellow margin, twisting as it rises out of the soil."""
    a = radians(bearing)
    away = Vector((cos(a), sin(a), 0))
    rows = []
    for t, w in ((0.0, 0.55), (0.22, 0.95), (0.52, 1.0), (0.80, 0.70), (1.0, 0.04)):
        turn = a + pi / 2 + radians(twist) * t
        u, n = Vector((cos(turn), sin(turn), 0)), Vector((-sin(turn), cos(turn), 0))
        c = Vector(root) + away * lean * t * t + Vector((0, 0, tall * t))
        wide, edge, thick = half * w, 0.008 * min(w * 2, 1.0), 0.0035 * min(w * 2, 1.0)
        cross = (-u * (wide + edge), -u * wide - n * thick, -n * thick * 1.8, u * wide - n * thick,
                 u * (wide + edge), u * wide + n * thick, n * thick * 1.8, -u * wide + n * thick)
        rows.append([c + q for q in cross])
    faces = ((0, -1, -1), (1, 0, -1), (2, 0, -1), (3, 1, -1), (4, 1, 1), (5, 0, 1), (6, 0, 1), (7, -1, 1))
    turn = a + pi / 2 + radians(twist) * 0.5
    u, n = Vector((cos(turn), sin(turn), 0)), Vector((-sin(turn), cos(turn), 0))
    green = LEAF if bearing % 2 else "pine"
    for k, su, sn in faces:
        colour = YELLOW if k in (0, 3, 4, 7) else green
        p.quads(colour, [[row[k], row[(k + 1) % 8]] for row in rows], facing=tuple(u * su * 0.5 + n * sn))


@piece(PLANTS, "PottedPlant")
def potted_plant():
    """A snake plant: stiff upright blades of different heights, yellow at the edges, in a terracotta pot."""
    p = Prop("GD_PottedPlant_01")
    lathe(p, TERRACOTTA, [(0.0, 0.115), (0.215, 0.158), (0.215, 0.174), (0.262, 0.176)], n=10)
    lathe(p, "dirt", [(0.256, 0.150), (0.272, 0.120)], n=10)
    blades = ((0.015, 20, 0.020, 0.390, 0.043, 40), (0.055, 75, 0.055, 0.250, 0.039, -35), (0.050, 143, 0.040, 0.320, 0.041, 30),
              (0.060, 200, 0.070, 0.215, 0.037, -25), (0.045, 253, 0.030, 0.350, 0.040, -40), (0.065, 310, 0.065, 0.270, 0.037, 35),
              (0.030, 111, 0.015, 0.180, 0.034, 45), (0.085, 30, 0.050, 0.150, 0.031, -30), (0.080, 171, 0.045, 0.140, 0.030, 25))
    for out, bearing, lean, tall, half, twist in blades:
        a = radians(bearing)
        _blade(p, (out * cos(a), out * sin(a), 0.262), bearing, lean, tall, half, twist)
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
        blob(p, "dark_brown", (s * 0.024, -0.008, 0.014), (0.017, 0.027, 0.014), n=8, rings=1)
        tube(p, SKIN, [(s * 0.022, 0, 0.018), (s * 0.022, 0, 0.085)], 0.012, n=6)
        tube(p, PINK, [(s * 0.028, 0, 0.175), (s * 0.052, 0, 0.158)], [0.020, 0.015], n=6)
        tube(p, SKIN, [(s * 0.050, 0, 0.160), (s * 0.074, -0.004, 0.112)], 0.010, n=6)
        blob(p, SKIN, (s * 0.076, -0.004, 0.106), (0.013, 0.012, 0.015), n=6, rings=1)
    lathe(p, PINK, [(0.062, 0.074), (0.085, 0.064), (0.160, 0.030), (0.192, 0.030)], n=10)
    lathe(p, WHITE, [(0.064, 0.0738), (0.080, 0.0668)], n=10, cap=False)
    blob(p, SKIN, (0, 0, 0.250), (0.062, 0.056, 0.064), n=10, rings=3)
    blob(p, "hair_blond", (0, 0.012, 0.278), (0.070, 0.062, 0.050), n=10, rings=3)
    for k in range(-2, 3):                                                     # a fringe of locks lying on the forehead
        tube(p, "hair_blond", [(k * 0.019, -0.032, 0.306), (k * 0.022, -0.050 + 0.002 * abs(k), 0.291), (k * 0.023, -0.055 + 0.003 * abs(k), 0.274)],
             [0.012, 0.010, 0.004], n=5)
    for s in (-1, 1):
        tube(p, "hair_blond", [(s * 0.055, 0.008, 0.268), (s * 0.078, 0.004, 0.232), (s * 0.076, 0.000, 0.196)], [0.020, 0.018, 0.008], n=6)
        blob(p, RED, (s * 0.075, 0.004, 0.232), (0.022, 0.022, 0.008), n=6, rings=1)
    face = [(BLACK, oval(s * 0.022, 0.254, 0.0075, 0.009)) for s in (-1, 1)]
    face += [("pink", oval(s * 0.036, 0.233, 0.010, 0.007)) for s in (-1, 1)]
    face += [(RED, [(s * 0.012, 0.2300), (0.0, 0.2240), (0.0, 0.2195), (s * 0.012, 0.2255)]) for s in (-1, 1)]
    paint(p, SKIN, face, where=lambda c: c.y < -0.02 and abs(c.x) < 0.06 and c.z > 0.20)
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
    origin = Vector(centre)
    across, out = origin.dot(Vector((cos(a), sin(a), 0))), origin.dot(front) + size / 2
    paint(p, colour, [(mark, [(across + x, cz + z) for x, z in part]) for part in shape], view=front,
          where=lambda c: abs(c.dot(front) - out) < 0.001)


@piece("toys", "ToyBlocks")
def toy_blocks():
    p = Prop("GD_ToyBlocks_01")
    _toy_block(p, RED, WHITE, (-0.066, 0.006, 0.030), 0, fan(0, 0, star(0, 0, 0.021, 0.009, 5, pi / 2)))
    _toy_block(p, BLUE, WHITE, (0.000, -0.004, 0.030), 0, [oval(0, 0, 0.018, 0.018, 8)])
    _toy_block(p, YELLOW, WHITE, (0.066, 0.008, 0.030), 0, [[(-0.019, -0.015), (0.019, -0.015), (0.0, 0.020)]])
    _toy_block(p, GREEN, WHITE, (-0.030, 0.000, 0.090), 22, [turned(0, 0, 0.028, 0.028)])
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
    """A lace-up work boot, hollow to the ankle: one shape from toe to heel on its sole, a padded cuff and a lining inside."""
    a = radians(turn)

    def at(dx, dy, z):
        return Vector((x + dx * cos(a) - dy * sin(a), y + dx * sin(a) + dy * cos(a), z))

    def ring(z, half, front, back):
        mid = (front + back) / 2
        pts = ((-0.55, back), (-1.0, back - 0.030), (-1.0, mid), (-0.94, front + 0.035), (-0.55, front), (0.55, front), (0.94, front + 0.035),
               (1.0, mid), (1.0, back - 0.030), (0.55, back))
        return [at(half * u, dy, z) for u, dy in pts]

    p.loft_rings(RUBBER, [ring(0.0, 0.058, -0.150, 0.074), ring(0.008, 0.062, -0.155, 0.078), ring(0.026, 0.060, -0.152, 0.077)])
    outer = [ring(0.022, 0.057, -0.148, 0.073), ring(0.058, 0.057, -0.146, 0.074), ring(0.082, 0.055, -0.112, 0.074),
             ring(0.104, 0.054, -0.060, 0.074), ring(0.135, 0.054, -0.042, 0.074), ring(0.262, 0.060, -0.048, 0.080)]
    p.loft_rings(WOOD_DARK, outer, cap=False)
    cuff = [outer[-1], ring(0.262, 0.065, -0.053, 0.085), ring(0.296, 0.065, -0.053, 0.085), ring(0.296, 0.051, -0.039, 0.071)]
    p.loft_rings(BROWN, cuff, cap=False)
    inner = [cuff[-1], ring(0.135, 0.045, -0.033, 0.065), ring(0.075, 0.042, -0.070, 0.062)]
    p.quads(LINING, inner, wrap=True, toward=at(0, 0.015, 0.180))
    p.poly(LINING, inner[-1], facing=(0, 0, 1))
    for k in range(4):
        z = 0.122 + 0.036 * k
        front = -0.043 - 0.005 * k / 3
        tube(p, CANVAS, [at(-0.030, front + 0.001, z), at(0.0, front - 0.004, z + 0.007), at(0.030, front + 0.001, z + 0.014)], 0.0055, n=4)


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
    """A coat hung by the loop in its collar: sloping shoulders, two sleeves and a front seam with buttons."""
    top = -0.060
    hoop(p, colour, (x, -0.055, -0.027), 0.016, 0.034, 0.005, n=10)          # over the hook's arm, its foot sewn into the collar
    body = [(x - 0.035, top), (x + 0.035, top), (x + wide * 0.42, top - 0.105), (x + wide * 0.50, top - long), (x - wide * 0.50, top - long), (x - wide * 0.42, top - 0.105)]
    prism(p, colour, body, depth - 0.028, depth + 0.028)
    for s in (-1, 1):
        tube(p, colour, [(x + s * wide * 0.34, depth - 0.010, top - 0.095), (x + s * wide * 0.50, depth - 0.016, top - 0.330),
                         (x + s * wide * 0.50, depth - 0.022, top - long * 0.72)], [0.042, 0.038, 0.030], n=6)
        prism(p, colour, [(x + s * 0.008, top + 0.012), (x + s * 0.070, top - 0.014), (x + s * 0.040, top - 0.095), (x + s * 0.004, top - 0.070)],
              depth - 0.040 - 0.002 * s, depth - 0.022)
    for k in range(3):
        p.cyl(METAL, (x, depth - 0.031, top - 0.17 - 0.13 * k), 0.014, 0.010, n=8, axis="y")


def _hat(p, x, z):
    """A brimmed hat hung on a hook: hollow, mouth to the wall, the hook's end up inside the crown."""
    def band(colour, profile, closed=True):
        rings = [[Vector((x + r * cos(2 * pi * k / 12), y, z + r * sin(2 * pi * k / 12))) for k in range(12)] for y, r in profile]
        p.loft_rings(colour, rings + rings[:1] if closed else rings, cap=False)

    band(CANVAS, [(-0.040, 0.118), (-0.048, 0.118), (-0.050, 0.068), (-0.105, 0.060), (-0.119, 0.030), (-0.120, 0.002), (-0.111, 0.002),
                  (-0.108, 0.028), (-0.098, 0.052), (-0.040, 0.060)])
    band(RED, [(-0.052, 0.0672), (-0.052, 0.0705), (-0.072, 0.0680), (-0.072, 0.0645)])


@piece(CLUTTER, "CoatHooks")
def coat_hooks():
    """Against a wall (at y = 0.015), origin at the centre of the rail: two coats hung by their loops, a scarf over one hook and a hat on the last."""
    p = Prop("GD_CoatHooks_01")
    slab(p, WOOD_DARK, (0, 0), (1.040, 0.100), 0.020, -0.015, 0.015, 0.005, steps=1)
    hooks = (-0.330, 0.020, 0.245, 0.440)
    for x in hooks:
        tube(p, METAL, [(x, -0.010, 0.000), (x, -0.075, -0.012), (x, -0.095, 0.022)], 0.010, n=6)
        blob(p, METAL, (x, -0.095, 0.024), (0.015, 0.015, 0.015), n=6, rings=1)
    _coat(p, BROWN, hooks[0], 0.840, 0.330, -0.070)
    _coat(p, DENIM, hooks[1], 0.720, 0.300, -0.068)
    x = hooks[2]
    tube(p, MUSTARD, [(x - 0.050, -0.072, -0.560), (x - 0.028, -0.062, -0.045), (x - 0.014, -0.058, 0.015), (x + 0.014, -0.058, 0.015),
                      (x + 0.028, -0.062, -0.045), (x + 0.048, -0.072, -0.470)], 0.018, n=6)
    _hat(p, hooks[3], -0.012)
    return p


@piece(CLUTTER, "Doormat")
def doormat():
    p = Prop("GD_Doormat_01")
    block(p, BROWN, (0, 0), (0.700, 0.450), 0.030, 0.0, 0.020, 0.005, steps=1)
    top = lambda c: c.z > 0.019
    for base, colour, inset in ((BROWN, MUSTARD, 0.050), (MUSTARD, BROWN, 0.072)):
        paint(p, base, [(colour, rrect(0, 0, 0.700 - 2 * inset, 0.450 - 2 * inset, 0.020, 1))], view=(0, 0, 1), where=top)
    peaks = [(-0.240 + 0.080 * k, 0.045 if k % 2 else -0.045) for k in range(7)]
    zigzag = [[(x0, y0 + 0.028), (x0, y0 - 0.028), (x1, y1 - 0.028), (x1, y1 + 0.028)] for (x0, y0), (x1, y1) in zip(peaks, peaks[1:])]
    paint(p, BROWN, [(MUSTARD, part) for part in zigzag], view=(0, 0, 1), where=top)
    return p


@piece(CLUTTER, "FireExtinguisher")
def fire_extinguisher():
    p = Prop("GD_FireExtinguisher_01")
    lathe(p, RED, [(0.0, 0.060), (0.018, 0.070), (0.140, 0.070), (0.200, 0.070), (0.230, 0.070), (0.265, 0.070), (0.350, 0.070), (0.392, 0.055), (0.415, 0.026)], n=12)
    shell(p, BLACK, [(0.0, 0.0597), (0.0, 0.063), (0.018, 0.0725), (0.018, 0.0697)], n=12)
    recolour(p, RED, CREAM, lambda c, n: 0.140 < c.z < 0.265 and abs(n.z) < 0.1)          # the label is painted on the cylinder
    recolour(p, CREAM, RED, lambda c, n: 0.200 < c.z < 0.230 and c.y < -0.05)
    post(p, GALV, (0, 0, 0.410), (0, 0, 0.455), 0.028, 0.024, n=8)
    p.box(BLACK, (0.038, 0, 0.471), (0.118, 0.026, 0.016), rot=(0, -10, 0))
    p.box(BLACK, (0.032, 0, 0.454), (0.096, 0.024, 0.014))
    p.cyl(WHITE, (0, -0.030, 0.438), 0.018, 0.016, n=10, axis="y")
    tube(p, BLACK, [(-0.020, 0, 0.440), (-0.085, 0, 0.428), (-0.105, 0, 0.330), (-0.088, -0.020, 0.210)], 0.011, n=6)
    tube(p, BLACK, [(-0.089, -0.019, 0.220), (-0.084, -0.030, 0.160)], [0.013, 0.021], n=8)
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
    def rings(colour, stations):
        p.loft_rings(colour, [[Vector((r * cos(2 * pi * k / 12), y, axis + r * sin(2 * pi * k / 12))) for k in range(12)] for y, r in stations],
                     cap=False)

    rings(METAL, [(-0.046, 0.0208), (-0.070, 0.033), (-0.108, 0.033)])
    rings(GALV, [(-0.108, 0.033), (-0.110, 0.035), (-0.122, 0.035), (-0.122, 0.029), (-0.100, 0.009), (-0.096, 0.0002)])
    blob(p, "glow_amber", (0, -0.102, axis), (0.0065, 0.0065, 0.0065), n=6, rings=2)
    p.poly("clear_glass", [(0.0292 * cos(2 * pi * k / 12), -0.1215, axis + 0.0292 * sin(2 * pi * k / 12)) for k in range(12)], facing=(0, -1, 0))
    p.box(RED, (0, -0.014, 0.055), (0.016, 0.028, 0.008))
    return p


@piece(CLUTTER, "IroningBoard")
def ironing_board():
    p = Prop("GD_IroningBoard_01")
    outline = [(0.600, 0.130), (0.200, 0.160), (-0.260, 0.135), (-0.520, 0.060), (-0.600, 0.000), (-0.520, -0.060), (-0.260, -0.135), (0.200, -0.160), (0.600, -0.130)]
    flat(p, GREY, outline, 0.820, 0.840)
    flat(p, GREY, [(x * 1.004, y * 1.03) for x, y in outline], 0.838, 0.866)
    stripes = [(DENIM, turned(-0.280 + 0.220 * k, 0.0, 0.050, 0.240)) for k in range(4)]
    paint(p, GREY, stripes, view=(0, 0, 1), where=lambda c: abs(c.z - 0.866) < 0.0002)          # printed on the cover
    for x0, x1, y in ((-0.320, 0.360, 0.085), (0.320, -0.360, 0.060)):
        for s in (-1, 1):
            tube(p, GALV, [(x0, s * y, 0.012), (x1, s * y, 0.825)], 0.014, n=6)
        tube(p, METAL, [(x0, -y - 0.060, 0.016), (x0, y + 0.060, 0.016)], 0.016, n=6)
    tube(p, METAL, [(0.0197, -0.098, 0.4185), (0.0197, 0.098, 0.4185)], 0.012, n=6)
    return p


@piece(CLUTTER, "LaundryBasket")
def laundry_basket():
    """A slatted hamper, hollow, with the washing piled inside and one jeans leg hanging over the rim."""
    p = Prop("GD_LaundryBasket_01")

    def ring(w, d, z):
        return [Vector((x, y, z)) for x, y in rrect(0, 0, w, d, 0.070, 2)]

    p.loft_rings(WOOD_LIGHT, [ring(0.420, 0.290, 0.0), ring(0.520, 0.370, 0.480), ring(0.490, 0.340, 0.480), ring(0.400, 0.270, 0.022)])
    for z, w, d in ((0.020, 0.432, 0.302), (0.250, 0.480, 0.340), (0.470, 0.534, 0.384)):
        band = [ring(w - 0.014, d - 0.014, z - 0.016), ring(w, d, z - 0.016), ring(w + 0.008, d + 0.008, z + 0.016),
                ring(w - 0.006, d - 0.006, z + 0.016)]
        p.loft_rings(WOOD_DARK, band + band[:1], cap=False)         # an open hoop: capped, it would be a lid across the whole basket
    for x in (-0.130, -0.045, 0.045, 0.130):
        for s in (-1, 1):
            tube(p, WOOD_DARK, [(x * 0.90, s * 0.147, 0.040), (x, s * 0.180, 0.450)], 0.011, n=4)
    blob(p, LINEN, (0.000, 0.000, 0.340), (0.220, 0.150, 0.095), n=10, rings=2)          # the bottom of the pile, wall to wall
    blob(p, LINEN, (-0.095, 0.010, 0.430), (0.135, 0.130, 0.070), n=8, rings=2, rot=(0, 8, 15))
    blob(p, DENIM, (0.095, 0.020, 0.445), (0.130, 0.120, 0.075), n=7, rings=2, rot=(6, -10, -20))
    blob(p, RED, (0.010, -0.070, 0.460), (0.095, 0.080, 0.048), n=7, rings=2, rot=(-8, 6, 40))
    tube(p, DENIM, [(0.100, -0.030, 0.480), (0.125, -0.125, 0.510), (0.135, -0.190, 0.505), (0.140, -0.212, 0.440), (0.140, -0.200, 0.300)],
         [0.050, 0.040, 0.036, 0.032, 0.027], n=6)
    return p


@piece(CLUTTER, "MopBucket")
def mop_bucket():
    p = Prop("GD_MopBucket_01")
    shell(p, BLUE, [(0.0, 0.140), (0.300, 0.188), (0.318, 0.200), (0.334, 0.188), (0.300, 0.172), (0.030, 0.128)], n=12)
    lathe(p, BLUE, [(0.004, 0.135), (0.030, 0.140)], n=12)
    lathe(p, "water_blue", [(0.070, 0.130), (0.085, 0.142)], n=12)
    for s in (-1, 1):
        p.box(GALV, (0, s * 0.196, 0.308), (0.026, 0.014, 0.030))                  # the ears the bail turns in
    bail = [(-0.210 * sin(radians(a)), 0.203 * cos(radians(a)), 0.308 - 0.050 * sin(radians(a))) for a in range(0, 181, 15)]
    tube(p, GALV, bail, 0.006, n=6)                                                # let down on the far side from the mop
    foot, tip = Vector((-0.030, -0.010, 0.200)), Vector((0.090, 0.055, 1.340))
    tube(p, WOOD_LIGHT, [foot, tip], 0.015, n=8)
    post(p, RED, (-0.032, -0.011, 0.180), (-0.022, -0.006, 0.275), 0.046, 0.022, n=8)
    for k in range(9):
        a = radians(40 * k)
        d = Vector((cos(a), sin(a), 0))
        tube(p, CREAM, [foot, Vector((-0.030, -0.010, 0.150)) + d * 0.065, Vector((-0.030, -0.010, 0.078)) + d * 0.095], 0.017, n=5)
    return p


@piece(CLUTTER, "Thermos")
def thermos():
    p = Prop("GD_Thermos_01")
    lathe(p, GREEN, [(0.0, 0.040), (0.014, 0.046), (0.200, 0.046), (0.232, 0.034), (0.246, 0.034)], n=12)
    for z in (0.026, 0.182):
        shell(p, GALV, [(z - 0.009, 0.0458), (z - 0.009, 0.0475), (z + 0.009, 0.0475), (z + 0.009, 0.0458)], n=12)
    lathe(p, GALV, [(0.240, 0.038), (0.292, 0.035), (0.308, 0.027)], n=12)
    tube(p, BLACK, [(0.043, 0, 0.175), (0.076, 0, 0.162), (0.076, 0, 0.078), (0.043, 0, 0.062)], 0.008, n=6)
    return p


@piece(CLUTTER, "TrashCan_Indoor")
def trash_can():
    p = Prop("GD_TrashCan_01")
    lathe(p, GALV, [(0.0, 0.155), (0.022, 0.165), (0.320, 0.190)], n=12)
    for z in (0.035, 0.295):
        wall = [(z - 0.011, 0.1647), (z - 0.011, 0.1665), (z + 0.011, 0.1665), (z + 0.011, 0.1647)]
        shell(p, METAL, [(h, r + (h - 0.022) * 0.0839) for h, r in wall], n=12)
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
        shell(p, COPPER, [(z - 0.012, 0.1117), (z - 0.012, 0.1135), (z + 0.012, 0.1135), (z + 0.012, 0.1117)], n=10)
    for colour, foot, head in ((BLUE, (0.030, -0.010, 0.030), (0.088, -0.020, 0.800)), (RED, (-0.030, 0.020, 0.030), (-0.082, 0.050, 0.770))):
        a, b = Vector(foot), Vector(head)
        d = b - a
        tube(p, METAL, [a, b], 0.006, n=6)
        tube(p, colour, [a + d * 0.12, a + d * 0.30, a + d * 0.80, a + d * 0.86], [0.008, 0.026, 0.040, 0.008], n=7)
        out = Vector((d.x, d.y, 0)).normalized()
        hook = [b, b + Vector((0, 0, 0.075)), b + out * 0.025 + Vector((0, 0, 0.105)), b + out * 0.058 + Vector((0, 0, 0.088)), b + out * 0.062 + Vector((0, 0, 0.050))]
        tube(p, WOOD_DARK, hook, 0.011, n=6)
    return p
