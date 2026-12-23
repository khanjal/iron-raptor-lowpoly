"""The campground's lake gear: a recreational canoe, the same canoe turned over on two logs, and a boat ramp with its dock. Sizes and parts:
docs/assets/briefs/campground-lake.md. The canoe lies along x with its bow at +x; the ramp runs down toward -y."""
import math

import bpy
from mathutils import Vector

import big_building
import big_parts as bp
import camp_build as cb
import common
import props_lib

CANOE, STORED, RAMP = "CP_Canoe_01", "CP_CanoeStored_01", "CP_BoatRamp_01"

# ----- the canoe's lines ------------------------------------------------------------------------------------------------
HALF, BEAM = 2.45, 0.45              # half its length and half its beam
DEPTH, END_DEPTH = 0.35, 0.53
ROCKER, STEM = 0.045, 2.1            # how much the keel lifts, and where the stem begins to curve up
SKIN = 0.022
SECTION = ((0.0, 0.0), (0.45, 0.04), (0.75, 0.13), (0.93, 0.34), (1.0, 0.66), (0.95, 1.0))     # (of the beam, of the depth)
AHEAD = (0.0, 0.8, 1.45, STEM, 2.28, 2.39, HALF)
STATIONS = (*[-x for x in AHEAD[:0:-1]], *AHEAD)
SEATS = (-1.65, 1.15)                # stern, bow
YOKE = -0.15
RIBS = (-1.1, -0.6, -0.1, 0.4, 0.9)
RIB_HALF, RIB_PROUD = 0.022, 0.007
SEAT_WIDTHS = (0.40, 0.55)           # of the sitters' slots: between the gunwales the stern is narrow
PADDLE_X = -0.25
# CP_Paddle_01 seen from above, for how it rests: (the height of its underside, ((x, half its width), ...))
PADDLE = ((0.0, ((-0.742, 0.055), (-0.708, 0.055))),                                  # the grip
          (0.0, ((-0.72, 0.016), (0.17, 0.016))),                                     # the shaft
          (0.006, ((0.12, 0.016), (0.26, 0.05), (0.38, 0.092), (0.62, 0.095))),       # the blade
          (0.0055, ((0.61, 0.096), (0.69, 0.075), (0.725, 0.03))))                    # its tip

C = {"out": "roof_green", "in": "tan_uniform", "deck": "teddy", "wood": "teddy", "trim": "wood_dark", "cane": "hair_blond",
     "cane2": "khaki_dark", "iron": "metal_dark", "log": "wood_light", "sawn": "hair_blond", "stake": "dead_wood",
     "concrete": "office_grey", "groove": "fur_grey", "stone": "rock", "stone2": "fur_grey", "plank": "teddy", "plank2": "wood_grey",
     "pile": "wood_dark"}

# ----- the ramp ----------------------------------------------------------------------------------------------------------
HEAD, END, DROP = -2.0, -12.0, 1.3
WIDE = 2.25
THICK = 0.25
GROOVE, PITCH = 0.06, 0.36
DOCK_X, DOCK_Y, DECK_Z = (2.75, 4.25), (-10.0, HEAD), -0.25
PLANK = 0.22


def depth(x):
    """The height of the gunwale over the keel amidships."""
    return DEPTH + (END_DEPTH - DEPTH) * (abs(x) / HALF) ** 3.5


def half_beam(x):
    return max(BEAM * max(0.0, 1.0 - (abs(x) / HALF) ** 2.6) ** 0.85, 0.012)


def keel(x):
    """The height of the keel: a little rocker, then each stem curving up like a quarter circle."""
    if abs(x) <= STEM:
        return ROCKER * (abs(x) / HALF) ** 3
    low = keel(STEM)
    u = min(1.0, (abs(x) - STEM) / (HALF - STEM))
    return low + (depth(HALF) - 0.07 - low) * (1.0 - math.sqrt(1.0 - u * u))


def section(x, skin=0.0):
    """The hull's cross-section at x, from one gunwale round the keel to the other; skin: that far inward, for the inside."""
    b, low, top = half_beam(x) - skin, keel(x) + skin, depth(x)
    half = [(w * b, low + v * (top - low)) for w, v in SECTION]
    return [(x, -y, z) for y, z in half[:0:-1]] + [(x, y, z) for y, z in half]


def on_hull(x, skin=0.0):
    """The built hull's cross-section at x: straight between the two stations beside it, as its faces are."""
    a, b = next((a, b) for a, b in zip(STATIONS, STATIONS[1:]) if x <= b)
    t = (x - a) / (b - a)
    return [tuple(p + (q - p) * t for p, q in zip(one, two)) for one, two in zip(section(a, skin), section(b, skin))]


def rim(x):
    """Half the built hull's width at the gunwales."""
    return on_hull(x)[-1][1]


def inside_width(x, z):
    """Half the width of the inside at height z."""
    ring = on_hull(x, SKIN)[len(SECTION) - 1:]
    for (_, y0, z0), (_, y1, z1) in zip(ring, ring[1:]):
        if z0 <= z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return ring[-1][1]


def facing(soup, indices, way, colour):
    """A face wound so that it looks along `way`."""
    normal = Vector((0.0, 0.0, 0.0))
    points = [Vector(soup.verts[i]) for i in indices]
    for a, b in zip(points, points[1:] + points[:1]):
        normal += a.cross(b)
    soup._face(indices if normal.dot(Vector(way)) > 0 else indices[::-1], colour)


def strips(soup, one, two, colour, flip=False):
    """Quads between two rows of vertices."""
    for i in range(len(one) - 1):
        quad = (one[i], one[i + 1], two[i + 1], two[i])
        soup._face(quad[::-1] if flip else quad, colour)


def hull(soup):
    """One closed skin: the outside stem to stem, the inside between the decks, the rims, the decks and the two bulkheads."""
    outer = [soup._verts(section(x)) for x in STATIONS]
    count = 2 * len(SECTION) - 1
    rows = [list(range(first, first + count)) for first in outer]
    for one, two in zip(rows, rows[1:]):
        strips(soup, one, two, C["out"])
    ends = [i for i, x in enumerate(STATIONS) if abs(abs(x) - STEM) < 1e-6]
    inner = {i: list(range(first, first + count)) for i, first in
             ((i, soup._verts(section(STATIONS[i], SKIN))) for i in range(ends[0], ends[-1] + 1))}
    for i in range(ends[0], ends[-1]):
        strips(soup, inner[i], inner[i + 1], C["in"], flip=True)
        soup._face((rows[i][-1], inner[i][-1], inner[i + 1][-1], rows[i + 1][-1]), C["trim"])
        soup._face((rows[i][0], rows[i + 1][0], inner[i + 1][0], inner[i][0]), C["trim"])
    for i, (one, two) in enumerate(zip(rows, rows[1:])):
        if i < ends[0]:
            tail = (inner[i + 1][0], inner[i + 1][-1]) if i + 1 == ends[0] else ()
            facing(soup, [one[0], two[0], *tail, two[-1], one[-1]], (0, 0, 1), C["deck"])
        elif i >= ends[-1]:
            tail = (inner[i][-1], inner[i][0]) if i == ends[-1] else ()
            facing(soup, [one[0], two[0], two[-1], one[-1], *tail], (0, 0, 1), C["deck"])
    facing(soup, rows[0], (-1, 0, 0), C["out"])                   # the narrow faces at the two stems
    facing(soup, rows[-1], (1, 0, 0), C["out"])
    facing(soup, inner[ends[0]], (1, 0, 0), C["in"])
    facing(soup, inner[ends[-1]], (-1, 0, 0), C["in"])


def gunwales(soup):
    for side in (-1, 1):
        rings = []
        for x in STATIONS:             # to the tips, where the two meet
            y, z = SECTION[-1][0] * half_beam(x), depth(x)
            end = math.copysign(0.002, x) if abs(x) >= HALF else 0.0         # just past the hull's stem face
            rings.append([(x + end, side * max(y + out, 0.001), z + up) for out, up in ((0.012, -0.014), (0.012, 0.016), (-0.03, 0.016), (-0.03, -0.014))])
        soup.closed_loft(rings, C["trim"])
    for way in (-1, 1):
        x = way * (STEM - 0.07)
        wide = inside_width(x, depth(x) - 0.05) + 0.008
        soup.box((x - 0.015, x + 0.015), (-wide, wide), (depth(x) - 0.062, depth(x) - 0.038), C["trim"])


def seat(soup, x):
    """A caned seat hung under the gunwales on four hangers."""
    top = depth(x) - 0.1
    ends = [x - 0.11, x + 0.11]
    wide = min(inside_width(a, top - 0.03) for a in ends) + 0.006
    for a in ends:
        reach = max(inside_width(a, top - 0.03), rim(a) - 0.012) + 0.006          # into its straps
        soup.box((a - 0.025, a + 0.025), (-reach, reach), (top - 0.03, top), C["wood"])
        for side in (-1, 1):
            y = side * (rim(a) - 0.012)
            soup.box((a - 0.012, a + 0.012), (y - 0.01, y + 0.01), (top - 0.012, depth(a) - 0.004), C["trim"])
    for side in (-1, 1):
        soup.box((x - 0.09, x + 0.09), tuple(sorted((side * (wide - 0.075), side * (wide - 0.035)))), (top - 0.029, top - 0.001), C["wood"])
    weave = [x - 0.085 + 0.034 * i for i in range(1, 5)]

    def cane(_normal, centre):
        return C["cane2" if int((centre[0] - x + 0.085) / 0.034) % 2 else "cane"]
    soup.box((x - 0.086, x + 0.086), (-wide + 0.072, wide - 0.072), (top - 0.02, top - 0.007), cane, cuts=(weave, (), ()))


def yoke(soup):
    """The carrying yoke, hollowed out where it goes over the neck."""
    y = rim(YOKE) - 0.008
    outline = [(-0.03, -y), (0.03, -y), (0.055, -0.17), (0.012, -0.06), (0.012, 0.06), (0.055, 0.17), (0.03, y), (-0.03, y),
               (-0.055, 0.17), (-0.055, -0.17)]
    top = depth(YOKE)
    soup.closed_loft([[(YOKE + u, v, z) for u, v in outline] for z in (top - 0.01, top + 0.01)], C["wood"])


def ribs(soup):
    low = len(SECTION) - 3                 # the floor: the three points each side of the keel
    for x in RIBS:
        rings = [[(a[0], a[1], a[2] - 0.004), (b[0], b[1], b[2] - 0.004), (b[0], b[1], b[2] + RIB_PROUD), (a[0], a[1], a[2] + RIB_PROUD)]
                 for a, b in zip(on_hull(x - RIB_HALF, SKIN)[low:-low], on_hull(x + RIB_HALF, SKIN)[low:-low])]
        soup.closed_loft(rings, C["wood"])


def canoe_parts():
    soup = bp.Solids()
    for part in (hull, gunwales, yoke, ribs):
        part(soup)
    for x in SEATS:
        seat(soup, x)
    return soup


def keel_strip(soup):
    rings = [[(x, y, keel(x) + z) for y, z in ((-0.015, -0.014), (0.015, -0.014), (0.015, 0.004), (-0.015, 0.004))]
             for x in STATIONS if abs(x) <= STEM]
    soup.closed_loft(rings, C["trim"])


def stored_parts():
    """The canoe turned over (half a turn about its length), its gunwales on two logs that stakes hold."""
    log_top, at = 0.198, 1.3                     # high enough for the boat's tips to hang clear
    flat = math.cos(math.pi / 8)                 # how far an eight-sided log's faces are from its middle, of its radius
    radius = log_top / 2 / flat
    reach, stake = radius * flat + 0.025, log_top - 0.03
    boat = canoe_parts()
    keel_strip(boat)
    lift = log_top + depth(at) + 0.016 - 0.004
    soup = bp.Solids()
    soup.verts = [(x, -y, lift - z) for x, y, z in boat.verts]
    soup.faces, soup.colours = boat.faces, boat.colours
    for x in (-at, at):
        cb.pole(soup, ((x, -0.65, log_top / 2), (x, 0.65, log_top / 2)), radius, C["log"], C["sawn"])
        for a, y in ((x - reach, -0.52), (x + reach, -0.52), (x - reach, 0.52), (x + reach, 0.52)):
            soup.box((a - 0.025, a + 0.025), (y - 0.025, y + 0.025), (0.0, stake), C["stake"])
    return soup


# ----- the boat ramp and dock ----------------------------------------------------------------------------------------------
def surface(y):
    """The height of the ramp's top at y."""
    return 0.0 if y >= HEAD else -DROP * (HEAD - y) / (HEAD - END)


def slab(soup):
    """The launch: a flat head, then the slope with its grooves across, one closed slab."""
    stations = [0.0, HEAD]
    y = HEAD - PITCH
    while y > END + GROOVE:
        stations += [y, y - GROOVE]
        y -= PITCH
    stations.append(END)
    first = len(soup.faces)
    soup.closed_loft([[(-WIDE, v, surface(v)), (WIDE, v, surface(v)), (WIDE, v, surface(v) - THICK), (-WIDE, v, surface(v) - THICK)]
                      for v in stations], C["concrete"])
    lows = {round(v, 4) for v in stations[2:-1:2]}
    for n in range(first, len(soup.faces)):
        points = [soup.verts[i] for i in soup.faces[n]]
        if all(abs(p[2] - surface(p[1])) < 1e-6 for p in points) and round(max(p[1] for p in points), 4) in lows:
            soup.colours[n] = C["groove"]
    soup.box((WIDE - 0.01, DOCK_X[1]), (HEAD, -0.003), (0.003 - THICK, -0.002), C["concrete"])


ROUND = ((1.0, -0.35), (0.93, 0.3), (0.55, 0.85))        # a stone's rings: (of its half size, of its half height)
UNDER_DOCK = DOCK_X[0] - 0.07                            # how far out the dock's side lets a stone reach


def boulder(soup, side, at, size, turn, colour):
    """A rounded stone beside the ramp: at = (how far out from the ramp's edge, y along it, how far it is lifted), size = (across, along,
    high). Turned by `turn`; a small one has two rings. It never reaches onto the ramp, onto the head or past the dock's side."""
    out, y, lift = at
    rings = []
    for k, (wide, up) in enumerate(ROUND if size[1] >= 0.34 else ROUND[::2]):
        ring = []
        for i in range(5):
            angle = math.tau * i / 5 + 0.3 * k
            reach = wide * (1.0 + 0.15 * math.sin(3 * angle + turn))
            u, v = math.cos(angle) * size[0] / 2 * reach, math.sin(angle) * size[1] / 2 * reach
            ring.append((u * math.cos(turn) - v * math.sin(turn), u * math.sin(turn) + v * math.cos(turn), up * size[2] / 2))
        rings.append(ring)
    points = [p for ring in rings for p in ring]
    inner = WIDE + 0.004 + out
    shift = inner - min(p[0] for p in points)
    far = max(p[0] for p in points) + shift
    squeeze = min(1.0, (UNDER_DOCK - inner) / (far - inner)) if side > 0 else 1.0
    z = surface(y) + lift

    def place(p):
        v = y + p[1]
        return side * (inner + (p[0] + shift - inner) * squeeze), min(v, HEAD - 0.005) if side > 0 else v, z + p[2]
    soup.closed_loft([[place(p) for p in ring] for ring in rings], colour)


def row(soup, side, start, out, share, keep):
    """Loose stones down one side from `start`, `out` from the ramp's edge: each `share` of the size that suits its depth (bigger toward
    the water), touching or lapping its neighbor; `keep` of the places hold one, the others are gaps."""
    n, y = 0, start
    while y > END + 0.15:
        key = (n + 1, side + 3, int(out * 100) + 1)
        a, b, c = cb._noise(*key), cb._noise(*key[::-1]), cb._noise(key[1], key[2], key[0])
        size = min(0.6, max(0.15, (0.22 + 0.34 * y / END + 0.2 * (a - 0.5)) * share))
        if b < keep:
            across = size * (0.75 + 0.4 * c)
            at = (out + 0.09 * c, y - 0.06 * (a - 0.5), size * (0.06 - 0.2 * b))       # some sit half sunk
            boulder(soup, side, at, (across, size, size * (0.5 + 0.3 * a)), math.tau * c,
                    C["stone2" if a > 0.62 else "stone"])
        y -= size * (0.82 + 0.16 * c)
        n += 1


def stones(soup):
    """Riprap: a row along each edge and a looser, smaller one behind it (on the right only what fits beside the dock)."""
    row(soup, -1, -0.2, 0.0, 1.05, 0.93)
    row(soup, -1, -0.5, 0.3, 0.85, 0.55)
    row(soup, 1, HEAD - 0.35, 0.0, 1.0, 0.93)
    row(soup, 1, HEAD - 0.6, 0.18, 0.55, 0.35)


def dock(soup):
    x0, x1 = DOCK_X
    low, high = DOCK_Y
    y, n = high - 0.46, 0
    while y - PLANK > low - 0.01:
        soup.box((x0, x1), (y - PLANK + 0.015, y), (DECK_Z - 0.045, DECK_Z), C["plank2" if n % 3 == 2 else "plank"])
        y, n = y - PLANK, n + 1
    soup.box((x0, x1), (high - 0.45, high - 0.005), (DECK_Z + 0.08, DECK_Z + 0.125), C["plank"])
    for x in (x0 + 0.15, x1 - 0.15):
        soup.box((x - 0.05, x + 0.05), (low + 0.03, high - 0.02), (DECK_Z - 0.17, DECK_Z - 0.04), C["pile"])
        soup.box((x - 0.04, x + 0.04), (high - 0.42, high - 0.04), (DECK_Z - 0.05, DECK_Z + 0.09), C["pile"])
        for at in (high - 0.25, high - 2.1, high - 4.0, high - 5.9, low + 0.25):
            cb.pole(soup, ((x, at, surface(at) - THICK - 0.15), (x, at, DECK_Z - 0.1)), 0.09, C["pile"], C["sawn"])
    for x in ((x0 - 0.05, x0 + 0.01), (x1 - 0.01, x1 + 0.05)):
        soup.box(x, (low, high - 0.475), (DECK_Z - 0.15, DECK_Z - 0.012), C["trim"])
    soup.box((x0 - 0.02, x1 + 0.02), (low - 0.04, low + 0.02), (DECK_Z - 0.16, DECK_Z - 0.008), C["trim"])
    for x, at in ((x1 - 0.11, high - 3.0), (x1 - 0.11, high - 6.6), (x0 + 0.11, high - 1.4), (x0 + 0.11, high - 4.8)):
        soup.box((x - 0.03, x + 0.03), (at - 0.05, at + 0.05), (DECK_Z - 0.004, DECK_Z + 0.06), C["iron"])
        soup.box((x - 0.02, x + 0.02), (at - 0.11, at + 0.11), (DECK_Z + 0.05, DECK_Z + 0.085), C["iron"])


def ramp_parts():
    soup = bp.Solids()
    for part in (slab, stones, dock):
        part(soup)
    return soup


# ----- the models -----------------------------------------------------------------------------------------------------------
def floor_at(x, y):
    """The height of the inside's floor at (x, y)."""
    ring = on_hull(x, SKIN)[len(SECTION) - 1:]
    for (_, y0, z0), (_, y1, z1) in zip(ring, ring[1:]):
        if y0 <= abs(y) <= y1:
            return z0 + (z1 - z0) * (abs(y) - y0) / (y1 - y0)
    return ring[-1][2]


def rest_height(y):
    """The z at which the paddle, lying along the boat at y, rests a millimetre over the floor or a rib."""
    highest = []
    for bottom, outline in PADDLE:
        for (x0, w0), (x1, w1) in zip(outline, outline[1:]):
            steps = math.ceil((x1 - x0) / 0.002)
            for n in range(steps + 1):
                x, wide = PADDLE_X + x0 + (x1 - x0) * n / steps, w0 + (w1 - w0) * n / steps
                rib = RIB_PROUD if any(abs(x - r) <= RIB_HALF for r in RIBS) else 0.0
                highest.append(floor_at(x, abs(y) + wide) + rib - bottom)
    return max(highest) + 0.001


def canoe_slots():
    """{name: (position, size, facing)}: the sitters look to the bow (90 degrees about Z from -Y); the paddles lie along the boat on its
    ribs. A slot's position is the middle of its bottom, its size is along the model's axes; a seat's bottom is the seat's top."""
    out = {f"Seat{n}": ((x, 0.0, depth(x) - 0.1), (0.35, wide, 0.9), 90) for n, (x, wide) in enumerate(zip(SEATS, SEAT_WIDTHS), 1)}
    for n, y in enumerate((-0.11, 0.11), 1):
        out[f"Paddle{n}"] = ((PADDLE_X, y, rest_height(y)), (1.47, 0.19, 0.04), 0)
    return out


MODELS = {CANOE: (canoe_parts, canoe_slots), STORED: (stored_parts, dict), RAMP: (ramp_parts, dict)}


class Gear:
    """One model: a single mesh and its slots."""

    def __init__(self, name):
        self.name = name

    def finish(self):
        parts, slots = MODELS[self.name]
        coll = common.fresh_collection(self.name)
        common.setup_scene()
        pre = common.name_prefix()
        soup = parts()
        root = bpy.data.objects.new(pre + self.name, big_building.Building._mesh(pre + self.name, soup.verts, soup))
        coll.objects.link(root)
        places = {}
        for name, (at, size, turn) in slots().items():
            empty = bpy.data.objects.new(f"{pre}Slot_{name}", None)
            empty.empty_display_size = 0.05
            coll.objects.link(empty)
            empty.parent, empty.location = root, at
            places[name] = {"position": [round(v, 4) for v in at], "size": list(size), "facing": turn}
        if places:
            props_lib.INTERACTIONS[self.name] = {"parts": {}, "slots": places}
        return root, coll


def build(name=CANOE):
    return Gear(name)


if __name__ == "__main__":
    for model in MODELS:
        if common.wanted(model):
            _, built = build(model).finish()
            common.export_fbx(built, f"Assets/Art/Global/Camp/{model}.fbx")
    props_lib.write_interactions()
    print("camp lake done")
