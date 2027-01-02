"""Small animals in a tank on a desk: fish, a betta, a water turtle, a box turtle, a leopard gecko, a young bearded dragon, a corn snake and a
tarantula (docs/assets/briefs/desk-tanks.md, with sizes and parts).

Every tank is the common 5.5 gallon one (16 x 8 x 10 inches), except the betta's cube. What moves is a part of its own, so a game can let the fish swim,
the head turn or the legs lift: the animals are not rigged. Run through tools/build_site_assets.py, group "desk_tanks".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as shapes
import fresh_inlay as inlay
import fresh_lib as lib
from desk_lib import Vector
from fresh_lib import Prop

WIDE, DEEP, TALL = 0.406, 0.206, 0.262                       # the 5.5 gallon tank, in metres
CUBE = (0.216, 0.206, 0.222)                                 # the betta's
RIM, LIP, GLASS = 0.014, 0.004, "clear_glass"                # the plastic rims: how high, and how far they stand proud of the glass
SHEET = 0.0015                                               # how far the bed and the printed sheet stay inside the glass
BLACK, LEAF, PINE, ROCK = "black", "plant_green", "pine", "rock"
FRAME = "black_b"                                            # a black of its own, so that another color for the frame leaves the eyes alone
BODY, HEAD, TAIL = "Body", "Head", "Tail"

PIECES, piece = lib.registry()


# ===== shapes =======================================================================================================
def hide(p, path, wide, high, paint, n=8, flat=1.0):
    """A skin round a path: wide and high are half sizes at each point, paint(band, side) a colour, side 0 the first one right of the top. `flat` below 1
    lifts the belly. Both ends are closed."""
    pts = [Vector(q) for q in path]
    rings = []
    for i, here in enumerate(pts):
        ahead = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = ahead.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
        up = side.cross(ahead).normalized()
        ring = []
        for k in range(n):
            a = 2 * pi * k / n
            tall = high[i] * (flat if cos(a) < -0.1 else 1.0)
            ring.append(here + side * (wide[i] * sin(a)) + up * (tall * cos(a)))
        rings.append(ring)
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        middle = (pts[i] + pts[i + 1]) / 2
        for k in range(n):
            m = (k + 1) % n
            _patch(p, paint(i, k), (a[k], a[m], b[m], b[k]), middle)
    first = lambda colour: colour if isinstance(colour, str) else colour[0]  # noqa: E731
    for ring, here, toward, i in ((rings[0], pts[0], pts[1], 0), (rings[-1], pts[-1], pts[-2], len(pts) - 2)):
        for k in range(n):
            _outward(p, first(paint(i, k)), (here, ring[k], ring[(k + 1) % n]), toward)


def mirrored(paint, side, n=8):
    """The same paint for a limb on the other side: `hide` counts its sides the other way round there."""
    return paint if side > 0 else lambda band, k: paint(band, n - 1 - k)


def _patch(p, colour, corners, middle):
    """Four corners in one colour, or in (coat, spot): an eight-sided spot in the surface, clear of the edges, so that it does not follow the mesh."""
    if isinstance(colour, str):
        for three in (corners[:3], (corners[0], corners[2], corners[3])):
            _outward(p, colour, three, middle)
        return
    coat, spot = colour
    mid = sum(corners, Vector()) / 4
    edge, ring = [], []
    for here, after in zip(corners, corners[1:] + corners[:1]):
        edge += [here, (here + after) / 2]
        ring += [mid.lerp(here, 0.62), mid.lerp((here + after) / 2, 0.84)]
    for k in range(8):
        m = (k + 1) % 8
        _outward(p, coat, (edge[k], edge[m], ring[m]), middle)
        _outward(p, coat, (edge[k], ring[m], ring[k]), middle)
        _outward(p, spot, (ring[k], ring[m], mid), middle)


def _outward(p, colour, corners, middle):
    a, b, c = (Vector(q) for q in corners)
    normal = (b - a).cross(c - a)
    if normal.length < 1e-12:
        return
    if normal.dot((a + b + c) / 3 - middle) < 0:
        b, c = c, b
    inlay.face(p, colour, [a, b, c])


def smooth(points, steps=4):
    """A rounded path through points."""
    pts = [Vector(q) for q in points]
    pts = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    out = []
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [*out, pts[-2]]


def along(values, count):
    """The values spread evenly over `count` points."""
    out = []
    for i in range(count):
        at = i / (count - 1) * (len(values) - 1)
        k = min(int(at), len(values) - 2)
        out.append(values[k] + (values[k + 1] - values[k]) * (at - k))
    return out


def fin(p, colour, outline, thick=0.0012):
    """A thin plate in the X-Z plane through outline points (x, y, z), `thick` along Y."""
    lib.prism(p, colour, [(x, z) for x, _y, z in outline], outline[0][1] - thick / 2, outline[0][1] + thick / 2, plane="y")


def eyes(p, at, r, colour=BLACK, spread=None):
    """Two eyes at (x, +-spread, z)."""
    for side in (-1, 1):
        shapes.blob(p, colour, (at[0], at[1] + side * spread, at[2]), (r, r, r), n=6, rings=1)


def leg(p, colour, points, thick, foot=None):
    """A leg along points, and a small foot with three toes pointing `foot` (a bearing in degrees)."""
    lib.sweep(p, colour, points, thick, n=5)
    if foot is None:
        return
    end = Vector(points[-1])
    for turn in (-32, 0, 32):
        a = radians(foot + turn)
        lib.sweep(p, colour, [end, end + Vector((cos(a), sin(a), 0)) * 0.009], [0.0022, 0.0009], n=3)


# ===== the tank =====================================================================================================
def tank(p, size, bed, floor, back, water=None, mesh=False):
    """Glass on a black foot with a black rim, a bed of sand or soil `floor` high, and a printed sheet behind the glass (`back`: the sheet's colour, and marks
    on it). water: the height of its surface. mesh: a lid of wire, as on a tank for something that climbs."""
    w, d, h = size
    lib.prism(p, FRAME, lib.chamfered(0, 0, w / 2, d / 2, 0.004), 0.0, RIM)
    lib.frame(p, FRAME, lib.chamfered(0, 0, w / 2, d / 2, 0.004), lib.chamfered(0, 0, w / 2 - 0.009, d / 2 - 0.009, 0.003), h - RIM, h)
    gx, gy, top = w / 2 - LIP, d / 2 - LIP, h - RIM + 0.002
    corners = [(-gx, -gy), (gx, -gy), (gx, gy), (-gx, gy)]
    for k in (0, 1, 3):                                        # three panes; the fourth has the sheet behind it
        _pane(p, corners[k], corners[(k + 1) % 4], top)
    colour, marks = back
    half = gx - SHEET
    lib.block(p, FRAME, (-half, gy - 0.001, RIM - 0.002), (half, gy + 0.001, top))
    inlay.inlay(p, colour, [(-half, RIM), (half, RIM), (half, top), (-half, top)], lambda u, v: Vector((u, gy - 0.0018, v)), marks)
    lib.block(p, bed, (-half, -gy + 0.0015, RIM - 0.002), (half, gy - 0.003, floor))
    if water:
        _water(p, gx, gy, water)
    if mesh:
        _wire(p, w, d, h - 0.006)


def _pane(p, a, b, top):
    """The glass from corner a to corner b. A whole pane would lay a gray film over the animal, so it shows at its edges and as two bands of light."""
    a, b = Vector((*a, RIM)), Vector((*b, RIM))
    long, up = (b - a).length, Vector((0, 0, top - RIM))
    way = (b - a) / long

    def strip(colour, low, high, lean, v0, v1):
        foot, head = a + up * v0, a + up * v1
        inlay.face(p, colour, [foot + way * low, foot + way * high, head + way * (high + lean), head + way * (low + lean)])
    strip(GLASS, 0.0, 0.005, 0.0, 0.0, 1.0)
    strip(GLASS, long - 0.005, long, 0.0, 0.0, 1.0)
    strip("clear_white", 0.030, 0.052, 0.050, 0.50, 0.97)
    strip("clear_white", 0.062, 0.070, 0.050, 0.50, 0.97)


def _water(p, gx, gy, level):
    """The water's edge only: a full surface would tint everything under it."""
    rows = []
    for inset, z in ((0.002, level - 0.005), (0.002, level), (0.012, level)):
        x, y = gx - inset, gy - inset
        rows.append([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
    for low, high in zip(rows, rows[1:]):
        for k in range(4):
            m = (k + 1) % 4
            inlay.face(p, "clear_water", [low[k], low[m], high[m], high[k]])


def _wire(p, w, d, z):
    """A wire lid in the rim."""
    for k in range(1, 12):
        x = -w / 2 + w * k / 12
        lib.block(p, "metal_dark", (x - 0.0008, -d / 2 + 0.006, z - 0.0008), (x + 0.0008, d / 2 - 0.006, z + 0.0008))
    for k in range(1, 6):
        y = -d / 2 + d * k / 6
        lib.block(p, "metal_dark", (-w / 2 + 0.006, y - 0.0008, z - 0.0022), (w / 2 - 0.006, y + 0.0008, z - 0.0006))


def hills(size, colours, base=RIM):
    """Marks for a printed sheet: rows of soft hills, the far ones first."""
    half, out = size[0] / 2 - LIP - SHEET, []
    for row, (colour, height, bumps, phase) in enumerate(colours):
        top = [(half - 2 * half * k / 14, height + 0.010 * sin(bumps * 2 * pi * k / 14 + phase)) for k in range(15)]
        out.append((colour, [(-half, base), (half, base), *top]))
    return out


def deep_blue(size):
    return ("water_blue", hills(size, (("tile_blue", size[2] * 0.62, 1.5, 0), ("label_blue", size[2] * 0.42, 1.0, 2), ("truck_blue", size[2] * 0.24, 2.0, 1))))


def desert(size):
    return ("siding_yellow", hills(size, (("crust", size[2] * 0.52, 1.5, 0.5), ("terracotta", size[2] * 0.34, 1.0, 2))))


def forest(size):
    return ("siding_green", hills(size, (("fabric_green", size[2] * 0.68, 2.5, 0.5), ("leaf_dark", size[2] * 0.48, 2.0, 2), (PINE, size[2] * 0.28, 3.0, 1))))


def weed(p, x, y, z, tall, blades=5, colour=LEAF, lean=0.018):
    """Water plants: blades from one root."""
    for k in range(blades):
        a = 2 * pi * k / blades + x * 40
        out = lean * (0.6 + 0.4 * (k % 2))
        h = tall * (1.0 - 0.16 * (k % 3))
        lib.sweep(p, colour, [(x, y, z - 0.004), (x + out * 0.5 * cos(a), y + out * 0.35 * sin(a), z + h * 0.55), (x + out * cos(a), y + out * 0.6 * sin(a), z + h)],
                  [0.0028, 0.0042, 0.0006], n=4)


def stones(p, spots, z):
    for x, y, r, colour in spots:
        shapes.blob(p, colour, (x, y, z + r * 0.3), (r, r * 0.85, r * 0.7), n=7, rings=2)


def lead(p, x, y, z, back=DEEP / 2):
    """A cord from (x, y, z) over the back rim and down to the desk."""
    edge, over = back + 0.0018, TALL + 0.0015
    path = smooth([(x, y, z), (x + 0.004, (y + back) / 2, max(z, over) + 0.006), (x + 0.010, back - 0.004, over), (x + 0.012, edge, over - 0.012)], 2)
    lib.sweep(p, "rubber", [*path, (x + 0.014, edge, 0.0015)], 0.0015, n=4)


def lamp(p, x, size=(WIDE, DEEP, TALL)):
    """A heat lamp: a small dome that stands on the lid, and its cord."""
    z = size[2]
    lib.lathe(p, FRAME, [(z - 0.004, 0.034), (z + 0.008, 0.034), (z + 0.030, 0.020), (z + 0.044, 0.012)], centre=(x, 0.01), n=10)
    lead(p, x, 0.01, z + 0.042)
    lib.lathe(p, "glow_warm", [(z - 0.0055, 0.026), (z - 0.0035, 0.026)], centre=(x, 0.01), n=10)


def log(p, a, b, r, colour="log", end="wood_light"):
    a, b = Vector(a), Vector(b)
    lib.sweep(p, colour, [a, a.lerp(b, 0.35) + Vector((0, 0, r * 0.12)), a.lerp(b, 0.7) - Vector((0, 0, r * 0.1)), b], [r, r * 1.08, r * 0.96, r * 0.9], n=7)
    way = (b - a).normalized()
    for at, d, k in ((a, -way, r), (b, way, r * 0.9)):
        lib.sweep(p, end, [at, at + d * 0.0012], k * 0.72, n=7)


# ===== fish =========================================================================================================
def fish(p, role, at, long, paint, tail, tall=0.26, thick=0.13, n=6, tail_size=0.3):
    """A small fish that looks to +X, with its middle at `at`; the part turns about that middle."""
    x, y, z = at
    with p.part(role, pivot=at, kind="hinge", axis="z", limit=20):
        stations = [(0.50, 0.02, 0.03), (0.40, 0.45, 0.48), (0.18, 0.92, 0.95), (-0.05, 1.0, 1.0), (-0.28, 0.55, 0.60), (-0.42, 0.26, 0.34)]
        hide(p, [(x + long * s, y, z) for s, _w, _h in stations], [long * thick * w for _s, w, _h in stations], [long * tall * h for _s, _w, h in stations], paint, n=n)
        root, tip = x - long * 0.39, x - long * (0.42 + tail_size)
        half = long * tall * 0.95
        fin(p, tail, [(root, y, z + long * 0.05), (tip, y, z + half), (tip + long * 0.10, y, z), (tip, y, z - half), (root, y, z - long * 0.05)])
        back = z + long * tall * 0.9
        fin(p, tail, [(x + long * 0.12, y, back), (x - long * 0.10, y, back + long * 0.15), (x - long * 0.16, y, back - long * 0.06)])
        eyes(p, (x + long * 0.34, y, z + long * 0.05), long * 0.035, spread=long * thick * 0.62)


def neon(band, side):
    """A neon tetra: a blue stripe from the eye to the tail, red under it at the back, pale below."""
    if side in (0, 5):
        return "navy"
    if side in (1, 4):
        return "glow_cyan" if band else "wing_blue"
    return "cloth_red" if band >= 3 else "paint_white"


@piece("Aquarium")
def aquarium():
    """Three neon tetras and two platies over white gravel, with plants, driftwood and a small filter in the back corner."""
    p = Prop("GD_Aquarium_01")
    size = (WIDE, DEEP, TALL)
    tank(p, size, "enamel_cream", 0.038, deep_blue(size), water=0.232)
    bed = 0.038
    for x, y, tall, colour in ((-0.165, 0.055, 0.15, LEAF), (-0.130, 0.072, 0.11, "corn_green"), (0.150, 0.060, 0.165, LEAF), (0.172, 0.030, 0.10, "book_red"),
                               (0.060, 0.078, 0.07, "corn_green")):
        weed(p, x, y, bed, tall, colour=colour)
    log(p, (-0.085, 0.060, bed + 0.008), (0.035, 0.030, bed + 0.030), 0.011, "fabric_brown")
    lib.sweep(p, "fabric_brown", [(-0.02, 0.048, bed + 0.022), (0.0, 0.055, bed + 0.055), (-0.015, 0.06, bed + 0.085)], [0.006, 0.0045, 0.002], n=5)
    stones(p, ((-0.150, -0.055, 0.014, ROCK), (-0.126, -0.066, 0.009, "concrete"), (0.110, -0.050, 0.017, ROCK), (0.136, -0.064, 0.010, "fabric_grey"), (0.020, -0.070, 0.008, ROCK)), bed)
    lib.block(p, "rubber", (0.120, 0.070, 0.120), (0.158, 0.096, 0.224), cut=0.004)                          # the filter: its grille, and the spout at the water line
    for k in range(4):
        lib.block(p, "metal_dark", (0.124, 0.0688, 0.130 + 0.012 * k), (0.154, 0.0712, 0.135 + 0.012 * k))
    lib.sweep(p, "rubber", [(0.139, 0.072, 0.216), (0.139, 0.056, 0.212)], [0.006, 0.005], n=6)
    lead(p, 0.139, 0.084, 0.222)
    for k, at in enumerate(((-0.07, -0.030, 0.165), (-0.01, -0.012, 0.185), (0.02, -0.040, 0.148))):
        fish(p, f"Fish{k + 1}", at, 0.036, neon, "paint_white", tall=0.20, thick=0.12)
    platy = lambda band, side: "food_orange" if band < 4 else "orange_cat"  # noqa: E731
    fish(p, "Fish4", (0.085, 0.0, 0.118), 0.046, platy, "basket_orange", tall=0.25, thick=0.15)
    fish(p, "Fish5", (-0.115, 0.004, 0.105), 0.042, lambda band, side: "black" if band >= 3 else "paint_yellow", BLACK, tall=0.25, thick=0.15)
    return p


def betta_coat(band, side):
    """A dark head and a blue body, lighter along the back."""
    if band == 0:
        return "navy"
    return "truck_blue" if side in (0, 5) else "wing_blue"


@piece("BettaTank")
def betta_tank():
    """One betta with its long fins, in a cube of its own: broad leaves to rest on, three stones and blue gravel."""
    p = Prop("GD_BettaTank_01")
    tank(p, CUBE, "book_blue", 0.034, ("tile_green", hills(CUBE, (("tile_blue", 0.14, 1.5, 1), ("trailer_teal", 0.085, 1.0, 0)))), water=0.196)
    bed = 0.034
    weed(p, -0.076, 0.060, bed, 0.13, 6)
    weed(p, 0.078, 0.066, bed, 0.10, 5, "corn_green")
    for x, z, turn in ((0.066, 0.092, 1), (0.040, 0.066, -1)):                  # broad leaves on stalks
        lib.sweep(p, LEAF, [(0.060, 0.040, bed - 0.003), (x, 0.036, z)], 0.0016, n=4)
        lib.sweep(p, "leaf_dark", [(x, 0.036, z), (x - 0.016, 0.030, z + 0.004), (x - 0.038, 0.022, z - 0.002)], [0.002, 0.009, 0.001], n=4)
    stones(p, ((-0.060, -0.052, 0.016, ROCK), (-0.036, -0.064, 0.010, "concrete"), (0.064, -0.058, 0.012, ROCK)), bed)
    x, y, z = 0.0, -0.018, 0.120
    long = 0.050
    with p.part(BODY, pivot=(x, y, z), kind="hinge", axis="z", limit=20):
        stations = [(0.52, 0.02, 0.03), (0.42, 0.5, 0.5), (0.20, 0.95, 0.95), (-0.05, 1.0, 1.0), (-0.30, 0.65, 0.75), (-0.48, 0.3, 0.5)]
        hide(p, [(x + long * s, y, z) for s, _w, _h in stations], [long * 0.12 * w for _s, w, _h in stations], [long * 0.17 * h for _s, _w, h in stations], betta_coat, n=6)
        eyes(p, (x + 0.019, y, z + 0.002), 0.0019, spread=0.0036)
        fin(p, "cloth_red", [(x + 0.004, y, z + 0.007), (x - 0.006, y, z + 0.026), (x - 0.024, y, z + 0.022), (x - 0.020, y, z + 0.005)])                 # back fin
        fin(p, "cloth_red", [(x + 0.008, y, z - 0.007), (x - 0.018, y, z - 0.004), (x - 0.030, y, z - 0.026), (x - 0.008, y, z - 0.022)])                # belly fin
        fin(p, "cloth_red", [(x + 0.012, y, z - 0.006), (x + 0.008, y, z - 0.006), (x + 0.002, y, z - 0.026)])
    with p.part(TAIL, pivot=(x - 0.022, y, z), kind="hinge", axis="z", limit=35, on=BODY):
        root = Vector((x - 0.022, y, z))
        rays = [(root + Vector((-cos(a), 0, sin(a))) * (0.0385 if k % 2 == 0 else 0.0325)) for k, a in enumerate(radians(-78 + 156 * k / 12) for k in range(13))]
        fin(p, "cloth_red", [root + Vector((0, 0, -0.004)), *rays, root + Vector((0, 0, 0.004))], 0.0014)
        for k in range(1, 12, 2):                                                          # the darker rays, in the fin from side to side
            lib.sweep(p, "book_red", [root.lerp(rays[k], 0.15), root.lerp(rays[k], 0.9)], [0.0010, 0.0013], n=4)
    return p


# ===== turtles ======================================================================================================
def dome(p, at, half, up, rings, n=12):
    """A turtle's upper shell, head to +X: rings of (height share, size share, paint(side)) from the rim up. Sides count from the
    head back on both halves, so the pattern mirrors."""
    x, y, z = at
    loops = []
    for share, grow, _paint in rings:
        loops.append([Vector((x + half[0] * grow * cos(2 * pi * k / n), y + half[1] * grow * sin(2 * pi * k / n), z + up * share)) for k in range(n)])
    middle = Vector((x, y, z))
    for i, (a, b) in enumerate(zip(loops, loops[1:])):
        for k in range(n):
            m = (k + 1) % n
            colour = rings[i][2](min(k, n - 1 - k))
            _outward(p, colour, (a[k], a[m], b[m]), middle)
            _outward(p, colour, (a[k], b[m], b[k]), middle)
    top, peak = loops[-1], Vector((x, y, z + up))
    for k in range(n):
        _outward(p, rings[-1][2](min(k, n - 1 - k)), (top[k], top[(k + 1) % n], peak), middle)
    return loops[0]


def belly(p, rim, z, colour, edge):
    """The flat lower shell, joined to the rim."""
    middle = sum(rim, Vector()) / len(rim)
    low = [Vector((middle.x + (q.x - middle.x) * 0.86, middle.y + (q.y - middle.y) * 0.80, z)) for q in rim]
    inside = middle + Vector((0, 0, 0.002))
    n = len(rim)
    for k in range(n):
        m = (k + 1) % n
        _outward(p, edge, (rim[k], rim[m], low[m]), inside)
        _outward(p, edge, (rim[k], low[m], low[k]), inside)
        _outward(p, colour, (low[k], low[m], Vector((middle.x, middle.y, z))), inside)


def turtle_head(p, neck, nose, r, paint, eye, n=8):
    """From inside the shell to the nose."""
    a, b = Vector(neck), Vector(nose)
    path = [a, a.lerp(b, 0.40), a.lerp(b, 0.62), a.lerp(b, 0.84), b]
    hide(p, path, [r * 0.68, r * 0.70, r * 1.0, r * 0.85, r * 0.35], [r * 0.66, r * 0.68, r * 0.90, r * 0.72, r * 0.32], paint, n=n)
    spot = a.lerp(b, 0.80)
    eyes(p, (spot.x, spot.y, spot.z + r * 0.30), r * 0.17, eye, spread=r * 0.80)


SLIDER_SKIN, SLIDER_LINE = "book_green", "paint_yellow"


def slider_face(band, side):
    """Green with a yellow chin, and the red ear a red-eared slider is named after."""
    if side in (1, 6) and band in (1, 2):
        return "label_red"
    return SLIDER_LINE if side in (3, 4) else SLIDER_SKIN


def slider_legs(p, x, y, z):
    """Four paddles about (x, y, z), each a part that swings about where it leaves the shell."""
    for side, left in ((1, "L"), (-1, "R")):
        for name, sx, back in (("Front", 0.024, -0.010), ("Hind", -0.026, -0.014)):
            root = (x + sx, y + side * 0.024, z - 0.004)
            with p.part(f"Leg{name}_{left}", pivot=root, kind="hinge", axis="z", limit=side * 30, on=BODY):
                hide(p, [root, (x + sx + 0.004, y + side * 0.036, z - 0.007), (x + sx + back, y + side * 0.050, z - 0.010)], [0.005, 0.0062, 0.0055], [0.0045, 0.0035, 0.0012],
                     lambda band, k: SLIDER_LINE if k in (0, 7) and band else SLIDER_SKIN)


@piece("TurtleTank")
def turtle_tank():
    """A young red-eared slider swimming under its basking dock, with a heat lamp over the dock."""
    p = Prop("GD_TurtleTank_01")
    size = (WIDE, DEEP, TALL)
    tank(p, size, "stucco", 0.036, deep_blue(size), water=0.176)
    lamp(p, 0.120)
    for x in (0.098, 0.142):                                                             # two rails across the rim carry the lamp
        lib.block(p, "metal_dark", (x - 0.004, -DEEP / 2 + 0.006, TALL - 0.008), (x + 0.004, DEEP / 2 - 0.006, TALL - 0.003))
    bed = 0.036
    # the dock: a slab of cork on a stone pile in the right back corner, and a ramp down into the water
    for x, y, z, r in ((0.150, 0.056, 0.052, 0.034), (0.118, 0.066, 0.050, 0.026), (0.150, 0.058, 0.094, 0.031), (0.128, 0.064, 0.128, 0.027)):
        shapes.blob(p, ROCK if r > 0.03 else "concrete", (x, y, z), (r, r * 0.8, r * 0.85), n=7, rings=2)
    lib.prism(p, "log", [(0.070, 0.006), (0.190, 0.000), (0.194, 0.090), (0.084, 0.092), (0.066, 0.050)], 0.146, 0.182, bevel=0.005)
    lib.sweep(p, "log", [(0.082, 0.046, 0.166), (0.030, 0.050, 0.110)], [0.016, 0.011], n=6)
    weed(p, -0.172, 0.066, bed, 0.13, 6)
    weed(p, -0.120, 0.074, bed, 0.09, 5, "corn_green")
    stones(p, ((-0.155, -0.058, 0.015, ROCK), (0.070, -0.060, 0.018, "fabric_grey"), (0.098, -0.066, 0.011, ROCK), (-0.040, 0.060, 0.012, "concrete")), bed)
    x, y, z = -0.050, -0.022, 0.104
    skin, line = SLIDER_SKIN, SLIDER_LINE
    with p.part(BODY, pivot=(x, y, z), kind="hinge", axis="z", limit=20):
        plate = lambda k: "tractor_green" if k % 2 else "leaf_dark"  # noqa: E731
        rim = dome(p, (x, y, z), (0.042, 0.035), 0.021, ((0.0, 1.0, lambda k: line if k % 2 else "tractor_green"), (0.30, 0.90, plate), (0.34, 0.88, lambda k: line),
                                                       (0.40, 0.84, plate), (0.82, 0.50, plate), (0.97, 0.18, lambda k: "leaf_dark")))
        belly(p, rim, z - 0.009, line, "tractor_green")
        lib.sweep(p, skin, [(x - 0.036, y, z - 0.003), (x - 0.056, y, z - 0.005)], [0.004, 0.0008], n=5)
    with p.part(HEAD, pivot=(x + 0.030, y, z - 0.001), kind="hinge", axis="z", limit=35, on=BODY):
        turtle_head(p, (x + 0.030, y, z - 0.001), (x + 0.067, y, z + 0.006), 0.0098, slider_face, BLACK)
    slider_legs(p, x, y, z)
    return p


@piece("BoxTurtleTank")
def box_turtle_tank():
    """An eastern box turtle on bark and moss, with a half log to hide in, a water dish and a mushroom."""
    p = Prop("GD_BoxTurtleTank_01")
    size = (WIDE, DEEP, TALL)
    tank(p, size, "dirt", 0.044, forest(size), mesh=True)
    lamp(p, -0.110)
    bed = 0.044
    for x, y, rx, ry in ((-0.150, 0.050, 0.040, 0.034), (0.165, 0.060, 0.030, 0.030), (0.040, 0.078, 0.050, 0.016)):                     # moss
        shapes.blob(p, "grass", (x, y, bed), (rx, ry, 0.011), n=8, rings=1)
    # the half log: an arch with the bark outside
    arch = [(cos(pi * k / 8), sin(pi * k / 8)) for k in range(9)]
    outer = [(0.128 + 0.046 * u, bed - 0.004 + 0.056 * v) for u, v in arch]
    inner = [(0.128 + 0.037 * u, bed - 0.004 + 0.046 * v) for u, v in reversed(arch)]
    lib.prism(p, "log", outer + inner, 0.006, 0.086, plane="y")
    lib.lathe(p, "terracotta", [(bed - 0.004, 0.026), (bed + 0.008, 0.030), (bed + 0.008, 0.025), (bed + 0.003, 0.022)], centre=(0.150, -0.058), n=10)
    lib.lathe(p, "water_blue", [(bed + 0.002, 0.0225), (bed + 0.0055, 0.0235)], centre=(0.150, -0.058), n=10)
    for x, y, tall, r in ((-0.168, 0.030, 0.030, 0.012), (-0.150, 0.040, 0.020, 0.009)):
        lib.lathe(p, "horn_cream", [(bed, 0.0035), (bed + tall, 0.003)], centre=(x, y), n=6)
        lib.lathe(p, "label_red", [(bed + tall - 0.002, r), (bed + tall + 0.004, r * 0.85), (bed + tall + 0.009, r * 0.4)], centre=(x, y), n=8)
    weed(p, -0.090, 0.078, bed, 0.13, 7, lean=0.045)
    weed(p, 0.080, 0.080, bed, 0.10, 6, "corn_green", lean=0.030)
    stones(p, ((-0.165, -0.060, 0.014, ROCK), (0.085, -0.070, 0.010, "concrete")), bed)
    x, y, z = -0.040, -0.022, bed + 0.018
    skin, mark, dark = "dark_brown", "golden", "bark"
    with p.part(BODY, pivot=(x, y, bed), kind="slide", axis="x", limit=0.02):
        ray = lambda k: mark if k % 3 == 1 else dark  # noqa: E731
        rim = dome(p, (x, y, z), (0.055, 0.043), 0.044, ((0.0, 1.0, lambda k: mark if k % 4 == 1 else dark), (0.16, 0.97, lambda k: dark), (0.20, 0.95, ray), (0.60, 0.76, lambda k: dark),
                                                       (0.66, 0.72, ray), (0.93, 0.36, lambda k: mark if k % 4 == 0 else dark)), n=12)
        belly(p, rim, z - 0.011, "tan", dark)
        for side in (1, -1):
            for sx, forward in ((0.032, 1), (-0.034, -1)):
                hide(p, [(x + sx, y + side * 0.026, z - 0.002), (x + sx + forward * 0.008, y + side * 0.039, z - 0.008), (x + sx + forward * 0.013, y + side * 0.042, bed + 0.0005)],
                     [0.0085, 0.0085, 0.0075], [0.008, 0.0075, 0.007], mirrored(lambda band, k: mark if k in (0, 3, 6) and band == 1 else skin, side))
        lib.sweep(p, skin, [(x - 0.050, y, z - 0.003), (x - 0.066, y, z - 0.010)], [0.004, 0.0008], n=5)
    with p.part(HEAD, pivot=(x + 0.040, y, z + 0.004), kind="hinge", axis="z", limit=30, on=BODY):
        face = lambda band, side: mark if (side in (2, 5) and band >= 1) or side in (3, 4) else skin  # noqa: E731
        turtle_head(p, (x + 0.040, y, z + 0.002), (x + 0.083, y, z + 0.016), 0.0125, face, "cloth_red")
    return p


# ===== lizards ======================================================================================================
def lizard_legs(p, colour, spots, ground):
    """(x, y, side, forward) of each shoulder or hip, and its height: elbow out, foot on the ground."""
    for x, y, z, side, forward in spots:
        knee = (x - forward * 0.004, y + side * 0.019, z + 0.003)
        foot = (x + forward * 0.009, y + side * 0.023, ground + 0.0022)
        leg(p, colour, [(x, y, z), knee, foot], [0.0062, 0.0048, 0.0032], foot=side * 62 if forward > 0 else side * 100)


@piece("GeckoTank")
def gecko_tank():
    """A leopard gecko, yellow with dark spots and a fat ringed tail, on a flat stone by its cave."""
    p = Prop("GD_GeckoTank_01")
    size = (WIDE, DEEP, TALL)
    tank(p, size, "dough", 0.036, desert(size), mesh=True)
    bed, top = 0.036, 0.052
    lib.prism(p, "terracotta", [(-0.130, -0.062), (0.040, -0.072), (0.076, -0.030), (0.064, 0.030), (-0.060, 0.040), (-0.142, 0.010)], bed - 0.004, top, bevel=0.004)
    # the cave: stacked slabs with a dark mouth
    for lo, hi in (((0.090, 0.006, bed - 0.003), (0.118, 0.088, 0.078)), ((0.164, 0.010, bed - 0.003), (0.190, 0.088, 0.078)), ((0.116, 0.070, bed - 0.003), (0.166, 0.088, 0.078))):
        lib.block(p, "brick", lo, hi, cut=0.005)
    lib.block(p, "terracotta", (0.080, -0.004, 0.077), (0.195, 0.092, 0.096), cut=0.007)
    lib.block(p, "crust", (0.100, 0.012, 0.095), (0.180, 0.088, 0.112), cut=0.006)
    lib.block(p, "shadow", (0.117, 0.030, bed - 0.002), (0.165, 0.071, 0.0775))
    weed(p, -0.158, 0.064, bed, 0.085, 7, "tile_green", 0.030)
    stones(p, ((0.135, -0.062, 0.014, "crust"), (0.160, -0.050, 0.010, "stucco"), (-0.172, -0.058, 0.012, "crust")), bed)
    z = top + 0.0115
    coat, spot, pale = "banana_yellow", BLACK, "enamel_white"

    def skin(band, side):
        if side in (3, 4):
            return pale
        return (coat, spot) if (band * 2 + side * 3) % 5 in (1, 3) else coat
    spine = smooth([(-0.062, 0.004, z - 0.001), (-0.030, -0.014, z), (0.004, -0.016, z + 0.001), (0.034, -0.008, z + 0.003)], 4)
    with p.part(BODY, pivot=(0.0, -0.014, top), kind="slide", axis="x", limit=0.01):
        hide(p, spine, along([0.0075, 0.0115, 0.0145, 0.0140, 0.0110, 0.0080], len(spine)), along([0.0070, 0.0095, 0.0112, 0.0108, 0.0090, 0.0072], len(spine)), skin, flat=0.95)
        lizard_legs(p, coat, ((0.026, -0.003, z - 0.002, 1, 1), (0.024, -0.016, z - 0.002, -1, 1), (-0.046, 0.002, z - 0.003, 1, -1), (-0.050, -0.010, z - 0.003, -1, -1)), top)
    ring = lambda band: spot if band % 3 == 1 else "paint_white"  # noqa: E731
    tail = smooth([(-0.054, 0.0, z - 0.001), (-0.080, 0.016, z - 0.003), (-0.100, 0.020, z - 0.005), (-0.122, 0.006, z - 0.0078)], 3)
    with p.part(TAIL, pivot=(-0.056, 0.001, z - 0.001), kind="hinge", axis="z", limit=15, on=BODY):
        hide(p, tail, along([0.006, 0.0105, 0.0115, 0.0085, 0.0045, 0.0012], len(tail)), along([0.006, 0.0095, 0.0100, 0.0075, 0.004, 0.0012], len(tail)),
             lambda band, side: pale if side in (3, 4) else ring(band))
    with p.part(HEAD, pivot=(0.032, -0.0085, z + 0.003), kind="hinge", axis="z", limit=35, on=BODY):
        path = [(0.030, -0.009, z + 0.002), (0.042, -0.005, z + 0.0045), (0.054, -0.001, z + 0.006), (0.064, 0.003, z + 0.005), (0.072, 0.006, z + 0.003)]
        hide(p, path, [0.0072, 0.0098, 0.0125, 0.0095, 0.0040], [0.0064, 0.0078, 0.0088, 0.0070, 0.0032], skin)
        for side in (-1, 1):
            shapes.blob(p, pale, (0.058 - side * 0.0032, 0.001 + side * 0.0088, z + 0.0095), (0.0034, 0.0030, 0.0034), n=6, rings=1)
            shapes.blob(p, spot, (0.0585 - side * 0.0042, 0.001 + side * 0.0108, z + 0.0097), (0.0019, 0.0016, 0.0027), n=6, rings=1)
    return p


DRAGON_COAT, DRAGON_PALE = "orange_cat", "cream"


def dragon_spines(p, spine, sizes, across, way):
    """The spines along its sides, pointing a little back."""
    for i in range(1, 5):                                                                            # the spines along its sides
        for side in (-1, 1):
            root = spine[i] + across * side * sizes[i] * 0.86
            lib.sweep(p, DRAGON_PALE, [root, root + across * side * 0.0065 - way * 0.003], [0.0022, 0.0004], n=3)


def dragon_legs(p, top, across, way):
    """Two pairs of legs that hold on to the branch, with three toes each. top(t, lift): a place on the branch."""
    for t, forward in ((0.76, 1), (0.50, -1)):
        for side in (-1, 1):
            hip = top(t, 0.006) + across * side * 0.008
            knee = hip + across * side * 0.015 + way * forward * 0.006 + Vector((0, 0, 0.001))
            foot = top(t, -0.008) + across * side * 0.0175 + way * forward * 0.020
            lib.sweep(p, DRAGON_COAT, [hip, knee, foot], [0.0055, 0.0042, 0.0028], n=5)
            for turn in (-0.5, 0.0, 0.5):
                lib.sweep(p, DRAGON_COAT, [foot, foot + (way * forward + across * side * turn).normalized() * 0.008 - Vector((0, 0, 0.002))], [0.0020, 0.0007], n=3)


@piece("DragonTank")
def dragon_tank():
    """A young bearded dragon basking on a branch under its lamp: a wide head, a spiny beard and sides, and a long tail."""
    p = Prop("GD_DragonTank_01")
    size = (WIDE, DEEP, TALL)
    sky = ("siding_blue", hills(size, (("dough", size[2] * 0.44, 1.5, 0.5), ("siding_yellow", size[2] * 0.28, 1.0, 2))))
    tank(p, size, "hay", 0.036, sky, mesh=True)
    lamp(p, 0.070)
    bed = 0.036
    log(p, (-0.178, 0.030, bed + 0.014), (0.110, -0.010, 0.100), 0.019, "wood_grey", "tan")
    lib.sweep(p, "wood_grey", [(0.060, -0.004, 0.084), (0.110, 0.050, 0.120), (0.158, 0.066, 0.172)], [0.014, 0.010, 0.006], n=6)
    lib.prism(p, "stucco", [(0.060, -0.060), (0.170, -0.070), (0.190, 0.000), (0.150, 0.060), (0.070, 0.046)], bed - 0.004, 0.084, bevel=0.008)
    lib.lathe(p, "brick", [(bed - 0.003, 0.026), (bed + 0.010, 0.030), (bed + 0.010, 0.025), (bed + 0.004, 0.022)], centre=(-0.070, -0.064), n=10)
    for k, (x, y, c) in enumerate(((-0.078, -0.060, LEAF), (-0.062, -0.070, "corn_leaf"), (-0.066, -0.056, "food_orange"))):
        shapes.blob(p, c, (x, y, bed + 0.010), (0.011, 0.009, 0.006), n=6, rings=1)
    weed(p, -0.150, 0.072, bed, 0.090, 6, "tile_green", 0.030)
    stones(p, ((-0.160, -0.060, 0.016, "crust"), (-0.130, -0.070, 0.010, "stucco")), bed)
    coat, dark, pale = DRAGON_COAT, "rust", DRAGON_PALE
    a, b = Vector((-0.178, 0.030, bed + 0.014)), Vector((0.110, -0.010, 0.100))
    way = (b - a).normalized()
    top = lambda t, lift: a.lerp(b, t) + Vector((0, 0, 0.0185 + lift))  # noqa: E731  on the branch

    def skin(band, side):
        if side in (3, 4):
            return pale
        return dark if band % 3 == 1 and side in (0, 7) else coat
    spine = [top(t, h) for t, h in ((0.46, 0.0055), (0.53, 0.0075), (0.61, 0.0085), (0.69, 0.0095), (0.76, 0.0125), (0.81, 0.0165))]
    sizes = [0.0085, 0.0150, 0.0190, 0.0175, 0.0120, 0.0095]
    across = Vector((0, 0, 1)).cross(way).normalized()
    with p.part(BODY, pivot=tuple(top(0.61, 0)), kind="slide", axis="z", limit=0.004):
        hide(p, spine, sizes, [0.0075, 0.0095, 0.0105, 0.0105, 0.0095, 0.0085], skin)
        dragon_spines(p, spine, sizes, across, way)
        dragon_legs(p, top, across, way)
    tail = smooth([top(0.48, 0.0055), top(0.34, 0.003), top(0.20, 0.0005), top(0.07, -0.002)], 3)
    with p.part(TAIL, pivot=tuple(top(0.48, 0.0055)), kind="hinge", axis="z", limit=8, on=BODY):
        hide(p, tail, along([0.0080, 0.0065, 0.0045, 0.0028, 0.0010], len(tail)), along([0.0070, 0.0058, 0.0042, 0.0028, 0.0010], len(tail)),
             lambda band, side: dark if band % 3 == 2 else coat, n=6)
    neck = top(0.80, 0.0160)
    with p.part(HEAD, pivot=tuple(neck), kind="hinge", axis="y", limit=-18, on=BODY):
        out = (way + Vector((0, 0, 0.18))).normalized()
        path = [neck - out * 0.003, neck + out * 0.010, neck + out * 0.019, neck + out * 0.030, neck + out * 0.040]
        hide(p, path, [0.0090, 0.0150, 0.0155, 0.0100, 0.0042], [0.0080, 0.0100, 0.0100, 0.0070, 0.0034], lambda band, side: pale if side in (3, 4) else coat)
        for k in range(7):                                                                               # the beard: a fringe from cheek to cheek, under the jaw
            turn = radians(-90 + 30 * k)
            root = neck + out * 0.011 + across * 0.0135 * sin(turn) - Vector((0, 0, 1)) * (0.0080 * cos(turn) + 0.0005)
            lib.sweep(p, dark, [root, root + (across * sin(turn) * 1.1 - Vector((0, 0, 0.9 * cos(turn) + 0.15)) - out * 0.3).normalized() * 0.0075], [0.0026, 0.0005], n=3)
        for side in (-1, 1):
            at = neck + out * 0.024 + across * side * 0.0118 + Vector((0, 0, 0.0035))
            shapes.blob(p, "golden", tuple(at), (0.0030, 0.0026, 0.0028), n=6, rings=1)
            shapes.blob(p, BLACK, tuple(at + across * side * 0.0014), (0.0018, 0.0018, 0.0019), n=6, rings=1)
    return p


# ===== a snake ======================================================================================================
def saddles(band, side):
    """Orange, with red saddles over the back that have a black edge, and a pale belly."""
    step = band % 6
    if side in (3, 4):
        return "cream"
    if side in (0, 7) and step in (1, 2, 3) or side in (1, 6) and step == 2:
        return "label_red"
    return BLACK if side in (1, 6) and step in (1, 3) else "orange_cat"


def snake_face(band, side):
    """The same orange with one red patch on top of the head."""
    if side in (3, 4):
        return "cream"
    return "label_red" if band == 2 and side in (0, 7) else "orange_cat"


@piece("SnakeTank")
def snake_tank():
    """A corn snake, orange with red saddles edged in black, in a loop on the bark under a branch, its head lifted."""
    p = Prop("GD_SnakeTank_01")
    size = (WIDE, DEEP, TALL)
    tank(p, size, "fabric_brown", 0.040, forest(size), mesh=True)
    bed = 0.040
    log(p, (-0.172, 0.052, bed + 0.010), (0.150, 0.040, 0.150), 0.014, "log")
    lib.sweep(p, "log", [(0.060, 0.044, 0.112), (0.100, 0.060, 0.160), (0.092, 0.068, 0.205)], [0.010, 0.007, 0.004], n=6)
    lib.block(p, "log", (0.136, 0.026, bed - 0.003), (0.162, 0.056, 0.150), cut=0.006)                      # what the branch leans on
    lib.lathe(p, ROCK, [(bed - 0.003, 0.032), (bed + 0.016, 0.029), (bed + 0.016, 0.023), (bed + 0.007, 0.021)], centre=(0.148, -0.050), n=10)
    lib.lathe(p, "water_blue", [(bed + 0.006, 0.0212), (bed + 0.0125, 0.0222)], centre=(0.148, -0.050), n=10)
    weed(p, -0.110, 0.080, bed, 0.12, 7, lean=0.040)
    weed(p, 0.030, 0.084, bed, 0.09, 6, "corn_green", 0.030)
    stones(p, ((-0.168, -0.062, 0.015, ROCK), (-0.150, -0.076, 0.009, "concrete")), bed)
    r = 0.0085
    low = bed + r * 0.9
    turns = [(radians(150 + 40 * k), 0.024 + 0.0045 * k) for k in range(13)]              # it ends at the front, heading right
    points = [(-0.060 + far * cos(a), -0.012 + far * 0.72 * sin(a), low) for a, far in turns]
    points += [(0.0, -0.072, low), (0.050, -0.066, low), (0.090, -0.042, low + 0.006), (0.108, -0.014, low + 0.026), (0.102, 0.002, low + 0.050),
               (0.084, 0.004, low + 0.066)]
    spine = smooth(points, 3)
    count = len(spine)
    girth = [0.0012, 0.0045, 0.0070, r, r, r, r, r, r * 0.9, r * 0.72, r * 0.62]
    hide(p, spine, along(girth, count), along(girth, count), saddles, n=8)
    neck = Vector(spine[-1])
    with p.part(HEAD, pivot=tuple(neck), kind="hinge", axis="z", limit=30):
        path = [neck + Vector(q) for q in ((0.0040, 0, -0.0034), (-0.003, 0, 0.0012), (-0.013, 0, 0.0030), (-0.023, 0, 0.0020), (-0.032, 0, 0.0002))]
        hide(p, path, [0.0052, 0.0062, 0.0088, 0.0066, 0.0030], [0.0052, 0.0056, 0.0062, 0.0050, 0.0026],
             snake_face)
        for side in (-1, 1):
            shapes.blob(p, BLACK, tuple(neck + Vector((-0.019, side * 0.0066, 0.0045))), (0.0018, 0.0018, 0.0018), n=6, rings=1)
        tip = neck + Vector((-0.030, 0, -0.0006))
        with p.part("Tongue", pivot=tuple(tip), kind="slide", axis="x", limit=0.014, on=HEAD):
            lib.sweep(p, "book_red", [tip, tip + Vector((-0.011, 0, 0))], 0.0005, n=3)
            for side in (-1, 1):
                lib.sweep(p, "book_red", [tip + Vector((-0.0105, 0, 0)), tip + Vector((-0.016, side * 0.0025, 0))], [0.0005, 0.0002], n=3)
    return p


# ===== a tarantula ==================================================================================================
@piece("TarantulaTank")
def tarantula_tank():
    """A red-knee tarantula on soil in front of its burrow: a round abdomen, a flat front body and eight jointed legs with orange knees."""
    p = Prop("GD_TarantulaTank_01")
    size = (WIDE, DEEP, TALL)
    tank(p, size, "bark", 0.046, ("wallpaper", hills(size, (("tan", 0.140, 1.5, 1), ("dirt", 0.085, 2.0, 0)))), mesh=True)
    bed = 0.046
    arch = [(cos(pi * k / 8), sin(pi * k / 8)) for k in range(9)]
    outer = [(-0.120 + 0.052 * u, bed - 0.004 + 0.056 * v) for u, v in arch]
    inner = [(-0.120 + 0.042 * u, bed - 0.004 + 0.045 * v) for u, v in reversed(arch)]
    lib.prism(p, "log", outer + inner, 0.016, 0.090, plane="y")
    lib.prism(p, "shadow", [(-0.120 + 0.043 * u, bed - 0.004 + 0.046 * v) for u, v in arch], 0.060, 0.088, plane="y")
    lib.lathe(p, "terracotta", [(bed - 0.003, 0.022), (bed + 0.008, 0.025), (bed + 0.008, 0.021), (bed + 0.003, 0.018)], centre=(0.160, -0.062), n=10)
    lib.lathe(p, "water_blue", [(bed + 0.002, 0.0185), (bed + 0.0055, 0.0195)], centre=(0.160, -0.062), n=10)
    weed(p, 0.150, 0.066, bed, 0.11, 7, "fabric_green", 0.040)
    stones(p, ((0.108, 0.064, 0.020, ROCK), (0.078, 0.078, 0.012, "concrete"), (-0.172, -0.064, 0.014, ROCK)), bed)
    x, y, z = 0.030, -0.014, bed + 0.019
    hair, knee = "hair_black", "basket_orange"

    def legs(which):
        for bearing, reach in which:
            for side in (-1, 1):
                a = radians(bearing * side)
                d = Vector((cos(a), sin(a), 0))
                start = Vector((x + 0.008, y, z + 0.001)) + d * 0.008
                points = [start, start + d * reach * 0.34 + Vector((0, 0, 0.016)), start + d * reach * 0.52 + Vector((0, 0, 0.014)), start + d * reach * 0.78 - Vector((0, 0, 0.006)),
                          Vector((start.x, start.y, bed + 0.0012)) + d * reach]
                for i, (colour, thick) in enumerate(((hair, (0.0038, 0.0042)), (knee, (0.0045, 0.0040)), (hair, (0.0036, 0.0030)), (hair, (0.0030, 0.0016)))):
                    lib.sweep(p, colour, points[i:i + 2], list(thick), n=5)
                lib.sweep(p, "dough", [points[3] * 1.0, points[3].lerp(points[4], 0.18)], 0.0034, n=5)
    with p.part(BODY, pivot=(x, y, bed), kind="slide", axis="z", limit=0.003):
        shapes.blob(p, hair, (x - 0.026, y, z + 0.004), (0.021, 0.017, 0.0155), n=10, rings=3)                     # the abdomen
        shapes.blob(p, "dark_brown", (x + 0.008, y, z + 0.001), (0.0165, 0.0135, 0.0080), n=10, rings=2)         # the front body
        shapes.blob(p, "crust", (x + 0.006, y, z + 0.0060), (0.0115, 0.0092, 0.0046), n=10, rings=1)
        for side in (-1, 1):
            shapes.blob(p, hair, (x + 0.025, y + side * 0.0048, z - 0.002), (0.0070, 0.0044, 0.0058), n=6, rings=2)  # the jaws
            shapes.blob(p, BLACK, (x + 0.0200, y + side * 0.0022, z + 0.0072), (0.0016, 0.0016, 0.0016), n=5, rings=1)
        legs(((72, 0.050), (112, 0.050), (150, 0.060)))
        for side in (-1, 1):                                                                                         # the feelers, held in front of the jaws
            lib.sweep(p, hair, [(x + 0.018, y + side * 0.008, z), (x + 0.032, y + side * 0.012, z + 0.006), (x + 0.041, y + side * 0.010, bed + 0.003)], [0.0030, 0.0028, 0.0022], n=5)
    with p.part("FrontLegs", pivot=(x + 0.012, y, z + 0.001), kind="hinge", axis="y", limit=-30, on=BODY):
        legs(((28, 0.056),))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
