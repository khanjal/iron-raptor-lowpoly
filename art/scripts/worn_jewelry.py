"""Jewelry and watches: pearls, a locket, a gem on a chain, a moon and star, an old key; a cameo, a butterfly, a bee and a leaf to pin on; a tiara and a velvet hair band; a diver's,
a chronograph, a digital, a calculator and a nurse's watch, a pocket watch on its chain; a cuff, bangles, a pearl and a friendship bracelet (docs/assets/briefs/worn.md, "Jewelry").

Run:  python art/scripts/worn_jewelry.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_body as body
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
WHITE, BLACK, RED, GOLD, STEEL, DARK, CREAM, NAVY, PEARL = "paint_white", "black", "berry_red", "gold", "metal_galv", "metal_dark", "cream", "navy", "porcelain"
YELLOW, BLUE, TEAL, LEAF, PALE_GOLD, VIOLET, SKY, PINK, RUBBER = "paint_yellow", "label_blue", "trailer_teal", "pine", "golden", "alien_violet", "tile_blue", "pink", "rubber"


def polar(a, r, at=(0.0, 0.0)):
    """A point on a dial: a in degrees clockwise from twelve, as (across, up)."""
    return at[0] + r * sin(radians(a)), at[1] + r * cos(radians(a))


def spoke(a, r0, r1, wide, at=(0.0, 0.0)):
    """A mark on a dial from r0 to r1, `wide` across."""
    c, s = cos(radians(a)) * wide / 2, sin(radians(a)) * wide / 2
    (x0, y0), (x1, y1) = polar(a, r0, at), polar(a, r1, at)
    return [(x0 - c, y0 + s), (x0 + c, y0 - s), (x1 + c, y1 - s), (x1 - c, y1 + s)]


def bead(p, colour, centre, radius):
    """A bead that is round from every side (twenty equal faces), for strings where each one is seen."""
    bm = p._bm(colour)
    at, low, out = Vector(centre), radius * .4472, radius * .8944
    top, foot = (bm.verts.new(at + Vector((0, 0, z))) for z in (radius, -radius))
    upper, lower = ([bm.verts.new(at + Vector((out * cos(2 * pi * (k + turn) / 5), out * sin(2 * pi * (k + turn) / 5), z))) for k in range(5)] for z, turn in ((low, 0), (-low, .5)))
    for k in range(5):
        n = (k + 1) % 5
        for three in ((top, upper[k], upper[n]), (upper[k], lower[k], upper[n]), (lower[k], lower[n], upper[n]), (foot, lower[n], lower[k])):
            bm.faces.new(three)


# ---- round the neck --------------------------------------------------------------------------------------------------------------------

def along_loop(loop, count):
    """`count` stops at even distances along a closed line, one of them in the middle of the front."""
    long = [(b - a).length for a, b in zip(loop, loop[1:] + loop[:1])]
    return [body.point_on(loop, long, sum(long) * ((k - .5) % count) / count) for k in range(count)]


def fine_chain(p, colour, count=46):
    """A thin chain round the neck; returns the point where a pendant hangs."""
    loop = body.necklace_loop()
    stops = along_loop(loop, count)
    for k, here in enumerate(stops):
        body.link(p, colour, here, stops[(k + 1) % count], on_edge=k % 2, wide=.0031, thin=.0015)
    return loop[len(loop) // 2]


def bail(p, colour, at, radius=.0060):
    """The loop a pendant hangs from. Returns where the pendant's top is."""
    x, y, z = at
    lib.sweep(p, colour, [(x, y - .0035 + radius * .7 * sin(pi * k / 3), z - .0035 + radius * cos(pi * k / 3)) for k in range(6)], .0016, n=3, closed=True)
    return z - .0035 - radius


@piece("PearlNecklace")
def pearl_necklace():
    """One string of even pearls with a gold clasp at the nape."""
    p = Prop("GW_PearlNecklace_01")
    loop = body.necklace_loop()
    lib.sweep(p, CREAM, loop, .0018, n=3, closed=True)
    size = .0104
    count = round(sum((b - a).length for a, b in zip(loop, loop[1:] + loop[:1])) / (size * 1.96))
    for here in along_loop(loop, count):                   # as many as touch each other
        out = Vector((here.x * .6, here.y + .02, .02)).normalized()
        if here.y < .05 or abs(here.x) > .012:
            bead(p, PEARL, here + out * .0055, size)
    back = max(loop, key=lambda q: q.y)
    lib.block(p, GOLD, (-.019, back.y - .002, back.z - .004), (.019, back.y + .006, back.z + .006), cut=.002)
    return p


@piece("Locket")
def locket():
    """A gold heart that opens, on a fine chain, a little flower engraved on it."""
    p = Prop("GW_Locket_01")
    at = fine_chain(p, GOLD)
    top = bail(p, GOLD, at)
    x, y = at.x, at.y
    heart = [(x + u, top - .0084 + v) for u, v in worn.heart(.046)]
    for depth, back, colour, share in ((.0030, y + .0005, GOLD, 1), (.0020, y - .0021, GOLD, .93), (.0034, y - .0037, GOLD, 1)):
        worn.flat(p, colour, worn.shrunk(heart, share), back, depth, bevel=.0008 if share == 1 else 0)
    face = y - .0071
    for k in range(5):
        u, v = polar(72 * k, .0062, (x, top - .0078))
        worn.mark(p, WHITE, lib.circle(6, .0034, u, v), worn.front(face))
    worn.mark(p, GOLD, lib.circle(6, .0026, x, top - .0078), worn.front(face - .0006))
    return p


@piece("GemPendant")
def gem_pendant():
    """A cut blue drop in a silver setting, a small clear stone over it."""
    p = Prop("GW_GemPendant_01")
    at = fine_chain(p, STEEL)
    top = bail(p, STEEL, at)
    x, y = at.x, at.y
    small = top - .0045
    lib.lathe(p, STEEL, [(y + .0005, .0050), (y - .0035, .0058)], centre=(x, small), axis="y", n=8)
    lib.lathe(p, "enamel_white", [(y - .0030, .0044), (y - .0050, .0040), (y - .0062, .0020)], centre=(x, small), axis="y", n=6)
    mid = top - .0315
    drop = [(0, .0235), (.0090, .0085), (.0142, -.0038), (.0118, -.0143), (0, -.0198), (-.0118, -.0143), (-.0142, -.0038), (-.0090, .0085)]

    def ring_at(share, depth):
        return [(x + u * share, y - depth, mid + v * share) for u, v in drop]
    lib.skin(p, STEEL, [ring_at(1.16, -.0005), ring_at(1.20, .0035), ring_at(1.02, .0042)])
    for k in range(8):                                    # eight facets round a flat top, light and dark in turn
        a, b = ring_at(1.06, .0036), ring_at(.56, .0095)
        n = (k + 1) % 8
        hol.facet(p, BLUE if k % 2 else SKY, (a[k], b[k], b[n], a[n]))
    hol.facet(p, BLUE, ring_at(.56, .0095)[::-1])
    return p


@piece("MoonPendant")
def moon_pendant():
    """A silver crescent with a gold star in its arms."""
    p = Prop("GW_MoonPendant_01")
    at = fine_chain(p, STEEL)
    top = bail(p, STEEL, at)
    x, y = at.x, at.y
    mid = top - .0195
    outer, inner = .0215, .0207
    steps = [radians(200 - 290 * k / 14) for k in range(15)]
    for a, b in zip(steps, steps[1:]):
        quad = []
        for t, r, off in ((a, outer, 0), (b, outer, 0), (b, inner, 1), (a, inner, 1)):
            share = sin(pi * (steps[0] - t) / (steps[0] - steps[-1]))
            quad.append((x - (r - off * .0118 * share) * cos(t), mid - (r - off * .0118 * share) * sin(t)))
        worn.flat(p, STEEL, quad, y + .0005, .0045)
    worn.flat(p, GOLD, worn.star(5, .0085, .0038, at=(x + .0015, mid + .0015)), y - .0005, .0042)
    lib.sweep(p, STEEL, [(x + .0015, y - .0020, mid + .0090), (x, y - .0020, top + .0008)], .0011, n=4)
    return p


@piece("KeyNecklace")
def key_necklace():
    """An old brass key on a dark cord."""
    p = Prop("GW_KeyNecklace_01")
    x, y, z = body.strands(p, BLACK, width=.0055, thick=.0026)
    lib.sweep(p, STEEL, [(x + .0075 * sin(pi * k / 3), y - .0035, z - .004 + .0075 * cos(pi * k / 3)) for k in range(6)], .0017, n=4, closed=True)
    at = z - .0235
    for k in range(3):                                    # a bow of three rings
        u, v = polar(120 * k, .0088, (x, at))
        lib.sweep(p, GOLD, [(u + .0068 * sin(pi * q / 4), y - .0035, v + .0068 * cos(pi * q / 4)) for q in range(8)], .0021, n=4, closed=True)
    lib.lathe(p, GOLD, [(at - .0120, .0046), (at - .0170, .0046)], centre=(x, y - .0035), n=8)
    lib.lathe(p, GOLD, [(at - .0100, .0030), (at - .0680, .0030)][::-1], centre=(x, y - .0035), n=6)
    lib.lathe(p, GOLD, [(at - .0485, .0042), (at - .0455, .0042)], centre=(x, y - .0035), n=8)
    for low, high, long in ((-.0660, -.0610, .0150), (-.0590, -.0545, .0110)):
        lib.block(p, GOLD, (x, y - .0050, at + low), (x + long, y - .0020, at + high))
    return p


# ---- to pin on -------------------------------------------------------------------------------------------------------------------------

@piece("Cameo")
def cameo():
    """A pale face in profile on a dark oval, in a gold frame with small balls round it."""
    p = Prop("GW_Cameo_01")
    oval = lib.oval(18, .0235, .0300)
    worn.flat(p, GOLD, oval, .0005, .0045, bevel=.0010)
    worn.flat(p, TEAL, worn.shrunk(oval, .82), -.0030, .0024)
    for k in range(14):
        a = 2 * pi * k / 14
        bead(p, GOLD, (.0235 * cos(a), -.0015, .0300 * sin(a)), .0030)
    profile = [(-.0062, .0128), (-.0078, .0082), (-.0070, .0062), (-.0108, .0030), (-.0078, .0020), (-.0088, .0002), (-.0074, -.0012), (-.0080, -.0042), (-.0044, -.0060), (-.0034, -.0108), (-.0110, -.0166),
               (.0118, -.0166), (.0066, -.0108), (.0060, -.0030), (.0128, .0016), (.0136, .0080), (.0090, .0112), (.0058, .0168), (-.0020, .0178)]
    worn.mark(p, CREAM, lib.counter_clockwise(profile), worn.front(-.0055))
    return p


def wing(p, side, colour, edge, points, out):
    """A wing that stands off the clothes at its tip: an enamelled field in a metal rim."""
    shape = [(side * u, v) for u, v in points]

    def place(u, v, off):
        return Vector((u, -.0020 - out * abs(u) + off, v))
    worn.bordered(p, shape, worn.shrunk(shape, .74), edge, colour, place, thick=.0024)


@piece("ButterflyBrooch")
def butterfly_brooch():
    """A butterfly with four enamelled wings in gold rims."""
    p = Prop("GW_ButterflyBrooch_01")
    for side in (1, -1):
        wing(p, side, VIOLET, GOLD, [(.002, .002), (.008, .016), (.022, .026), (.032, .022), (.030, .008), (.016, -.001)], .30)
        wing(p, side, PINK, GOLD, [(.002, -.001), (.016, -.003), (.024, -.010), (.019, -.022), (.009, -.020)], .24)
        lib.sweep(p, GOLD, [(side * .001, -.0045, .012), (side * .004, -.0060, .021), (side * .009, -.0060, .027)], [.0010, .0008, .0014], n=4)
    lib.sweep(p, GOLD, [(0, -.0030, -.016), (0, -.0042, -.006), (0, -.0046, .006), (0, -.0042, .0125)], [.0018, .0030, .0034, .0026], n=6)
    return p


@piece("BeeBrooch")
def bee_brooch():
    """A fat striped bee with pale blue wings."""
    p = Prop("GW_BeeBrooch_01")
    stations = [(-.0210, .0015), (-.0170, .0062), (-.0110, .0094), (-.0050, .0104), (.0010, .0100), (.0060, .0084), (.0085, .0070)]
    for k, (a, b) in enumerate(zip(stations, stations[1:])):
        rings = [[(r * cos(2 * pi * q / 10), -.0055 + r * .62 * sin(2 * pi * q / 10), z) for q in range(10)] for z, r in (a, b)]
        lib.skin(p, BLACK if k % 2 else YELLOW, rings)
    hol.ball(p, BLACK, (0, -.0060, .0130), .0066, n=8)
    for side in (1, -1):
        for points in ([(.004, .006), (.014, .016), (.027, .018), (.030, .011), (.018, .003)], [(.005, .001), (.018, .001), (.024, -.006), (.014, -.008)]):
            wing(p, side, "glass", GOLD, points, .18)
        lib.sweep(p, BLACK, [(side * .002, -.0085, .018), (side * .006, -.0100, .0245)], [.0009, .0013], n=4)
        hol.ball(p, WHITE, (side * .0036, -.0115, .0145), .0014, n=4)
    return p


@piece("LeafBrooch")
def leaf_brooch():
    """A curved sprig of six gold leaves with three pearls."""
    p = Prop("GW_LeafBrooch_01")
    stem = [(-.016, -.0025, -.034), (-.007, -.0035, -.017), (-.001, -.0040, .002), (.004, -.0040, .019), (.012, -.0035, .032)]
    lib.sweep(p, GOLD, stem, [.0026, .0022, .0019, .0016, .0012], n=5)
    for (x, y, z), turn, long in ((stem[1], 66, .031), (stem[1], -66, .027), (stem[2], 54, .032), (stem[2], -56, .029), (stem[3], -34, .026), (stem[4], 24, .024)):
        leaf(p, Vector((x, y, z)), turn, long)
    for (x, _y, z), u in ((stem[1], .005), (stem[2], -.005), (stem[3], .006)):
        bead(p, PEARL, (x + u, -.0080, z - .004), .0052)
    return p


def leaf(p, foot, turn, long):
    """A pointed leaf folded along its middle, one half lighter than the other, flat behind."""
    a = radians(turn)
    way, side = Vector((sin(a), -.16, cos(a))), Vector((cos(a), 0, -sin(a)))
    tip, mid, back = foot + way * long, foot + way * long * .42, Vector((0, .0022, 0))
    ridge = mid - back
    left, right = (mid + side * (s * long * .30) for s in (-1, 1))
    for colour, three in ((PALE_GOLD, (foot, ridge, left)), (PALE_GOLD, (left, ridge, tip)), (GOLD, (foot, right, ridge)), (GOLD, (ridge, right, tip))):
        hol.facet(p, colour, three)
    for edge, after in ((foot, left), (left, tip), (tip, right), (right, foot)):
        hol.facet(p, GOLD, (edge, after, after + back, edge + back))
    hol.facet(p, GOLD, [q + back for q in (foot, left, tip, right)])


# ---- on the head -----------------------------------------------------------------------------------------------------------------------

@piece("Tiara")
def tiara():
    """A silver tiara: a band over the hair with nine points, a stone in each and the tallest in front."""
    p = Prop("GW_Tiara_01")
    path = [Vector((x, 0, z * .99)) for x, _y, z in forms.arch(low=.12)]
    lib.sweep(p, STEEL, path, .0050, n=4)
    n = len(path)
    spots = [n // 2 + k for k in range(-4, 5)]
    for k, i in enumerate(spots):
        here = path[i]
        out = Vector((here.x * .35, -.05, here.z)).normalized()
        tall = .052 - .0075 * abs(k - 4)
        run = (path[i + 1] - path[i - 1]).normalized() * .0125
        for s in (1, -1):
            lib.sweep(p, STEEL, [here + run * s, here + run * s * .8 + out * tall * .45, here + out * tall], [.0026, .0026, .0022], n=4)
        worn.pearl(p, PEARL, here + out * (tall + .0030), .0056)
        stone(p, here + out * tall * .46 + Vector((0, -.0005, 0)), .0118 if k % 2 == 0 else .0088, SKY if k % 2 == 0 else PINK)
    return p


def stone(p, at, half, colour):
    """A cut stone: two six-sided points, back and front."""
    rim = [at + Vector((half * .78 * sin(pi * k / 3), 0, half * cos(pi * k / 3))) for k in range(6)]
    for k in range(6):
        a, b = rim[k], rim[(k + 1) % 6]
        hol.facet(p, colour, (b, a, at + Vector((0, -half * .55, 0))))
        hol.facet(p, colour, (a, b, at + Vector((0, half * .55, 0))))


@piece("VelvetBand")
def velvet_band():
    """A padded velvet band with pearls sewn on."""
    p = Prop("GW_VelvetBand_01")
    path = [Vector((x, 0, z * .99)) for x, _y, z in forms.arch(low=.06)]
    half, rows, tops = .019, [], []
    for k, here in enumerate(path):
        run = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        out = Vector((-run.z, 0, run.x))
        out = -out if out.dot(here) < 0 else out
        puff = .006 + .013 * sin(pi * k / (len(path) - 1))
        rows.append([here + Vector((0, y * half, 0)) + out * o * puff for y, o in ((-1, 0), (-.85, .6), (-.35, 1), (.35, 1), (.85, .6), (1, 0))])
        tops.append((here, out, puff))
    lib.skin(p, NAVY, rows)
    for k in range(2, len(path) - 2):
        here, out, puff = tops[k]
        for y in ((-.0125,) if k % 2 else (-.0030, .0125)):
            worn.pearl(p, PEARL, here + Vector((0, y, 0)) + out * puff * (.92 if abs(y) > .006 else 1.02), .0044)
    return p


# ---- watches -------------------------------------------------------------------------------------------------------------------------

TOP = forms.WRIST + .002


def dial(z):
    """Where a mark on a dial lies, for worn.mark: twelve is away from the wearer (+Y), three towards the hand (+X)."""
    return lambda u, v: Vector((u, v, z))


def hands(p, colour, z, turns, at=(0.0, 0.0)):
    """Watch hands: (degrees from twelve, length, half width)."""
    for k, (a, long, wide) in enumerate(turns):
        lib.prism(p, colour, lib.counter_clockwise(spoke(a, -.003, long, wide, at)), z + .0006 * k, z + .0006 * k + .0010)


def crown(p, colour, r, z, a=90, size=.0030):
    """The knob at the side of a case."""
    way = Vector((sin(radians(a)), cos(radians(a)), 0))
    lib.rod(p, colour, way * (r - .002) + Vector((0, 0, z)), way * (r + .0042) + Vector((0, 0, z)), size, n=8)


@piece("DiverWatch")
def diver_watch():
    """A diver's watch: rubber strap, a toothed ring round a dark dial, glowing marks."""
    p = Prop("GW_DiverWatch_01")
    body.wristband(p, RUBBER, width=.022, thick=.0045)
    lib.lathe(p, STEEL, [(TOP, .0205), (TOP + .003, .0235), (TOP + .009, .0235)], n=16)
    teeth = [[((r if k % 2 else r - .0010) * cos(pi * k / 16), (r if k % 2 else r - .0010) * sin(pi * k / 16), z) for k in range(32)] for r, z in ((.0240, TOP + .0085), (.0240, TOP + .0125), (.0185, TOP + .0140), (.0180, TOP + .0110))]
    lib.skin(p, BLUE, teeth, cap=False)
    lib.lathe(p, NAVY, [(TOP + .0080, .0190), (TOP + .0112, .0190)], n=16)
    z = TOP + .0112
    for k in range(12):
        worn.mark(p, "glow_green", lib.counter_clockwise(spoke(30 * k, .0118, .0160, .0036 if k % 3 == 0 else .0020)), dial(z))
    hands(p, "glow_white", z + .0002, ((-52, .0085, .0034), (54, .0135, .0024)))
    crown(p, STEEL, .0235, TOP + .006, size=.0036)
    return p


@piece("ChronoWatch")
def chrono_watch():
    """A chronograph: steel links, a pale dial with three small ones in it, two buttons beside the crown."""
    p = Prop("GW_ChronoWatch_01")
    r, count = forms.WRIST + .0024, 14
    for k in range(count):                                 # links all the way round, every second one polished
        a, b = 2 * pi * (k + .06) / count, 2 * pi * (k + .94) / count
        quad = [(r * sin(t), r * cos(t)) for t in (a, b)] + [((r + .0042) * sin(t), (r + .0042) * cos(t)) for t in (b, a)]
        for x0, x1, colour in ((-.0105, -.0042, STEEL), (-.0042, .0042, "fabric_grey"), (.0042, .0105, STEEL)):
            lib.skin(p, colour, [[(x, y, z) for y, z in quad] for x in (x0, x1)])
    lib.lathe(p, DARK, [(-.0060, r - .0002), (-.0060, r + .0026), (.0060, r + .0026), (.0060, r - .0002)], axis="x", n=count, wrap=True, phase=pi / count)    # what the links sit on
    lib.lathe(p, STEEL, [(TOP, .0200), (TOP + .003, .0230), (TOP + .010, .0230), (TOP + .0120, .0200), (TOP + .0090, .0185)], n=16)
    lib.lathe(p, WHITE, [(TOP + .006, .0190), (TOP + .0107, .0190)], n=16)
    z = TOP + .0107
    for k in range(12):
        if k % 3:
            worn.mark(p, NAVY, lib.counter_clockwise(spoke(30 * k, .0145, .0178, .0014)), dial(z))
    for a in (90, 180, 270):
        at = polar(a, .0092)
        worn.mark(p, NAVY, lib.circle(8, .0049, *at), dial(z))
        worn.mark(p, WHITE, lib.counter_clockwise(spoke(a * 1.3, -.001, .0040, .0011, at)), dial(z + .0008))
    worn.mark(p, NAVY, lib.counter_clockwise(spoke(0, .0130, .0178, .0030)), dial(z))
    hands(p, BLACK, z + .0012, ((-58, .0090, .0022), (60, .0140, .0016)))
    crown(p, STEEL, .0230, TOP + .006)
    for a in (55, 125):
        crown(p, STEEL, .0230, TOP + .006, a=a, size=.0021)
    return p


@piece("DigitalWatch")
def digital_watch():
    """A square plastic watch with the time in dark figures and four buttons."""
    p = Prop("GW_DigitalWatch_01")
    body.wristband(p, DARK, width=.020, thick=.0045)
    lib.prism(p, DARK, lib.chamfered(0, 0, .0185, .0215, .0055), TOP - .001, TOP + .0095, bevel=.0015)
    lib.prism(p, YELLOW, lib.chamfered(0, 0, .0152, .0178, .0040), TOP + .0090, TOP + .0103)
    lib.prism(p, "alien_grey", lib.chamfered(0, .0005, .0128, .0105, .0015), TOP + .0100, TOP + .0110)
    z = TOP + .0110
    for x, figure in ((-.0092, "1"), (-.0042, "0"), (.0030, "4"), (.0084, "2")):
        for bar in segments(figure, (x, -.0005), .0038, .0098):
            worn.mark(p, BLACK, bar, dial(z))
    for v in (-.0022, .0022):
        worn.mark(p, BLACK, [(-.0011, v - .0008), (.0005, v - .0008), (.0005, v + .0008), (-.0011, v + .0008)], dial(z))
    for side in (1, -1):
        for v in (-.0105, .0105):
            lib.block(p, STEEL, (min(side * .0175, side * .0205), v - .0025, TOP + .003), (max(side * .0175, side * .0205), v + .0025, TOP + .007))
    return p


LIT = {"0": "abcdef", "1": "bc", "2": "abged", "4": "fgbc"}


def segments(figure, at, wide, tall):
    """The bars of a seven-bar figure around `at`."""
    x, y = at
    w, h, t = wide / 2, tall / 2, .0010
    bars = {"a": (-w, h - t, w, h), "g": (-w, -t / 2, w, t / 2), "d": (-w, -h, w, -h + t), "b": (w - t, t * .8, w, h - t * 1.3), "c": (w - t, -h + t * 1.3, w, -t * .8),
            "f": (-w, t * .8, -w + t, h - t * 1.3), "e": (-w, -h + t * 1.3, -w + t, -t * .8)}
    return [[(x + a, y + b), (x + c, y + b), (x + c, y + d), (x + a, y + d)] for a, b, c, d in (bars[k] for k in LIT[figure])]


@piece("CalculatorWatch")
def calculator_watch():
    """A wide watch with a small screen over sixteen keys."""
    p = Prop("GW_CalculatorWatch_01")
    body.wristband(p, BLACK, width=.022, thick=.0045)
    lib.prism(p, BLACK, lib.chamfered(0, 0, .0205, .0250, .0040), TOP - .001, TOP + .0080, bevel=.0012)
    lib.prism(p, STEEL, lib.chamfered(0, 0, .0185, .0230, .0030), TOP + .0075, TOP + .0088)
    lib.prism(p, "alien_grey", [(-.0160, .0085), (.0160, .0085), (.0160, .0200), (-.0160, .0200)], TOP + .0085, TOP + .0096)
    z = TOP + .0096
    for x, figure in ((.0000, "1"), (.0055, "2"), (.0115, "0")):
        for bar in segments(figure, (x, .0142), .0038, .0078):
            worn.mark(p, RUBBER, bar, dial(z))
    for row in range(4):
        for col in range(4):
            x, y = -.0126 + .0084 * col, -.0188 + .0070 * row
            lib.block(p, "food_orange" if col == 3 else DARK, (x - .0030, y - .0023, TOP + .0085), (x + .0030, y + .0023, TOP + .0102))
    return p


def hour_marks(k):
    """The marks of one hour as (degrees beside it, inner end, width): a double one at twelve, broad ones at three, six and nine."""
    if k == 0:
        return [(-8, .0115, .0016), (8, .0115, .0016)]
    return [(0, .0130, .0013)] if k % 3 else [(0, .0115, .0024)]


@piece("NurseWatch")
def nurse_watch():
    """A watch that hangs from a pin, its dial upside down for others and the right way up for the one who looks down at it."""
    p = Prop("GW_NurseWatch_01")
    lib.prism(p, SKY, lib.chamfered(0, .0240, .0150, .0055, .0030), -.0045, .0005, bevel=.0008, plane="y")
    for side in (1, -1):
        lib.sweep(p, STEEL, [(side * .0070, -.0025, .0200), (side * .0062, -.0032, .0080), (side * .0030, -.0035, .0000)], .0013, n=4)
    at = -.0190
    lib.lathe(p, SKY, [(.0005, .0185), (-.0015, .0205), (-.0065, .0205), (-.0080, .0180), (-.0058, .0165)], centre=(0, at), axis="y", n=18)
    lib.lathe(p, WHITE, [(-.0020, .0172), (-.0068, .0172)][::-1], centre=(0, at), axis="y", n=18)
    lib.lathe(p, STEEL, [(at + .0195, .0030), (at + .0240, .0030)], centre=(0, -.0035), n=6)
    face = -.0068
    for k in range(12):
        for turn, inner, wide in hour_marks(k):
            worn.mark(p, NAVY, spoke(180 + 30 * k + turn, inner, .0155, wide, (0, at)), worn.front(face))
    for k, (a, long, wide) in enumerate(((180 - 52, .0085, .0028), (180 + 60, .0125, .0020), (180 + 150, .0150, .0009))):    # the red one counts a pulse
        worn.flat(p, RED if k == 2 else BLACK, spoke(a, -.002, long, wide, (0, at)), face - .0003 - .0006 * k, .0009)
    return p


@piece("PocketWatch")
def pocket_watch():
    """An open pocket watch hanging on a chain that loops up to a bar."""
    p = Prop("GW_PocketWatch_01")
    bar = Vector((.030, -.0035, .034))
    lib.rod(p, GOLD, bar + Vector((-.010, 0, -.002)), bar + Vector((.010, 0, .002)), .0020, n=6)
    a, b = bar, Vector((-.012, -.0035, .010))
    count = 16
    stops = [a.lerp(b, k / count) + Vector((0, 0, -.022 * sin(pi * k / count))) for k in range(count + 1)]
    for k in range(count):
        body.link(p, GOLD, stops[k], stops[k + 1], on_edge=k % 2, wide=.0030, thin=.0015)
    at = (-.012, -.0220)
    lib.sweep(p, GOLD, [(at[0] + .0056 * sin(pi * k / 4), -.0035, .0062 + .0056 * cos(pi * k / 4)) for k in range(8)], .0014, n=4, closed=True)
    lib.lathe(p, GOLD, [(at[1] + .0225, .0032), (at[1] + .0275, .0032)], centre=(at[0], -.0035), n=8)
    lib.lathe(p, GOLD, [(.0005, .0210), (-.0015, .0235), (-.0065, .0235), (-.0082, .0208), (-.0060, .0188)], centre=at, axis="y", n=20)
    lib.lathe(p, CREAM, [(-.0070, .0196), (-.0020, .0196)], centre=at, axis="y", n=20)
    face = -.0070
    for k in range(12):
        worn.mark(p, NAVY, spoke(30 * k, .0135, .0175, .0028 if k % 3 == 0 else .0014, at), worn.front(face))
    for k, (turn, long, wide) in enumerate(((-58, .0090, .0026), (60, .0135, .0018))):
        worn.flat(p, BLACK, spoke(turn, -.002, long, wide, at), face - .0003 - .0006 * k, .0009)
    return p


# ---- round the wrist -----------------------------------------------------------------------------------------------------------------

@piece("GoldCuff")
def gold_cuff():
    """A broad open cuff with turned-out edges and a wave along it."""
    p = Prop("GW_GoldCuff_01")
    r, n = forms.WRIST + .0030, 20
    gap = radians(28)
    rows = []
    for k in range(n + 1):
        a = pi + gap + (2 * pi - 2 * gap) * k / n
        rows.append([(x, q * sin(a), q * cos(a)) for x, q in ((-.0190, r + .0005), (-.0190, r + .0042), (-.0150, r + .0026), (.0150, r + .0026), (.0190, r + .0042), (.0190, r + .0005))])
    lib.skin(p, GOLD, rows)
    wave = [(.0070 * sin(1.5 * pi * k / 2), pi + gap + .10 + (2 * pi - 2 * gap - .20) * k / 20) for k in range(21)]
    lib.sweep(p, PALE_GOLD, [(x, (r + .0032) * sin(a), (r + .0032) * cos(a)) for x, a in wave], .0017, n=4)
    return p


@piece("Bangles")
def bangles():
    """Seven thin bangles in red, green and gold, a broad one in the middle."""
    p = Prop("GW_Bangles_01")
    r = forms.WRIST + .0048
    for k, (colour, thick) in enumerate(((GOLD, .0020), (RED, .0024), (LEAF, .0024), (GOLD, .0040), (RED, .0024), (LEAF, .0024), (GOLD, .0020))):
        x = -.0165 + .0055 * k
        lean = .0018 * sin(2.1 * k)
        lib.sweep(p, colour, [(x + lean * cos(pi * q / 7), (r + thick * .4) * cos(pi * q / 7), (r + thick * .4) * sin(pi * q / 7)) for q in range(14)], thick, n=4, closed=True)
    for q in range(7):
        a = 2 * pi * (q + .5) / 7
        worn.pearl(p, RED, (0, (r + .0054) * cos(a), (r + .0054) * sin(a)), .0026)
    return p


@piece("PearlBracelet")
def pearl_bracelet():
    """A string of pearls with a gold bead at every fourth and a small heart."""
    p = Prop("GW_PearlBracelet_01")
    r, count = forms.WRIST + .0060, 20
    lib.sweep(p, CREAM, [(0, r * cos(2 * pi * k / 16), r * sin(2 * pi * k / 16)) for k in range(16)], .0016, n=3, closed=True)
    for k in range(count):
        a = 2 * pi * (k + .5) / count
        size = .0052 if k % 4 == 0 else .0066
        bead(p, GOLD if k % 4 == 0 else PEARL, (0, (r + .0012) * cos(a), (r + .0012) * sin(a)), size)
    hang = -r - .003
    heart = worn.heart(.013)
    lib.sweep(p, GOLD, [(0, hang - .002, .004), (0, hang - .004, -.004)], .0012, n=4)
    lib.skin(p, GOLD, [[(u, hang - .0040 - d, -.0095 + v) for u, v in heart] for d in (0, .0022)])
    return p


def stitch(p, colour, corners, r, side):
    """One slanting piece of thread, outside and inside; `side` names the two corners on the edge of the band, if any."""
    low, high = ([(x, q * sin(t), q * cos(t)) for x, t in corners] for q in (r, r + .0026))
    hol.facet(p, colour, high[::-1])
    hol.facet(p, colour, low)
    if side:
        a, b = side
        hol.facet(p, colour, [low[b], low[a], high[a], high[b]])


@piece("FriendshipBracelet")
def friendship_bracelet():
    """A flat woven band with a zigzag of four colors, its ends tied in a knot."""
    p = Prop("GW_FriendshipBracelet_01")
    r, n = forms.WRIST + .0044, 24
    colours = (TEAL, YELLOW, RED, WHITE)
    edges = [-.0090, -.0045, 0, .0045, .0090]
    for k in range(n):
        for lane in range(4):
            shift = lane if lane < 2 else 3 - lane          # the colors run to a point in the middle
            steps = ((k, edges[lane]), (k + 1, edges[lane]), (k + 1, edges[lane + 1]), (k, edges[lane + 1]))
            stitch(p, colours[(k + shift) % 4], [(x, 2 * pi * (a + .55 * (1 - abs(x) / .0090)) / n) for a, x in steps], r, {0: (0, 1), 3: (2, 3)}.get(lane))
    lib.lathe(p, RED, [(-r + .002 - .0060, .0030), (-r - .0060, .0055), (-r - .0090, .0035)][::-1], n=7)
    for x in (.005, -.004):
        lib.sweep(p, TEAL if x > 0 else YELLOW, [(x * .3, 0, -r - .007), (x, -.004, -r - .016), (x * 1.8, -.003, -r - .024)], [.0016, .0016, .0024], n=4)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
