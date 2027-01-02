"""What is worn on the neck, the chest, the back and the wrist (docs/assets/briefs/worn.md).

Run:  python art/scripts/worn_body.py
Origins: the middle of the neck at the collar (bow ties, scarves, and all that hangs from the neck); the surface of the left breast; the surface of the upper
back at the collar's height; the middle of the left wrist, whose arm runs along X.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_inlay as inlay
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()


# ---- neck ----------------------------------------------------------------------------------------------------------------------------

@piece("BowTie")
def bow_tie():
    p = Prop("GW_BowTie_01")
    y, z = -forms.NECK_Y - .008, -.016
    for side in (1, -1):
        rings = [[(side * x, y - d - bulge, z - h), (side * x, y - d - bulge, z + h), (side * x, y + d, z + h), (side * x, y + d, z - h)]
                 for x, h, d, bulge in ((.006, .010, .006, 0), (.022, .017, .008, .004), (.044, .027, .007, .002), (.058, .029, .004, 0))]
        lib.skin(p, "berry_red", rings)
    lib.block(p, "book_red", (-.010, y - .012, z - .013), (.010, y + .008, z + .013), cut=.004)
    return p


# ---- hanging from the neck -----------------------------------------------------------------------------------------------------------

def strands(p, colour, width=.014, thick=.0025):
    """Both strands of a lanyard, from the nape to where they meet; returns that point."""
    ways = forms.away(forms.STRAND, (0.0, -.02, -.12))
    worn.ribbon(p, colour, forms.STRAND, ways, width, thick)
    worn.ribbon(p, colour, worn.mirror(forms.STRAND), worn.mirror(ways), width, thick)
    return Vector(forms.STRAND[-1])


def box(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


@piece("Lanyard")
def lanyard():
    p = Prop("GW_Lanyard_01")
    x, y, z = strands(p, "truck_blue")
    lib.block(p, "metal_galv", (x - .008, y - .006, z - .024), (x + .008, y + .001, z + .008), cut=.003)
    top, front = z - .020, y - .004
    print_ = [(colour, box(x - half, top + low, x + half, top + high)) for colour, low, high, half in (
        ("teddy", -.072, -.030, .020), ("metal_dark", -.082, -.077, .026), ("fabric_grey", -.090, -.086, .020), ("berry_red", -.022, -.006, .033))]
    inlay.slab(p, "label_white", lib.chamfered(x, top - .050, .037, .050, .006), worn.front(front - .002), .004, print_)
    return p


@piece("Medal")
def medal():
    """A winner's medal on a broad striped ribbon."""
    p = Prop("GW_Medal_01")
    x, y, z = strands(p, "truck_blue", width=.026, thick=.0025)
    lib.sweep(p, "metal_galv", [(x + .011 * sin(pi * k / 3), y - .004, z - .004 + .011 * cos(pi * k / 3)) for k in range(6)], .0022, n=4, closed=True)
    at = z - .052
    lib.lathe(p, "gold", [(y + .001, .034), (y - .001, .037), (y - .008, .037), (y - .010, .034), (y - .0085, .029)], centre=(x, at), axis="y", n=16)
    worn.flat(p, "golden", worn.star(5, .021, .009, at=(x, at)), y - .0070, .0035)
    return p


@piece("BeadNecklace")
def bead_necklace():
    """Big round beads, larger towards the middle."""
    p = Prop("GW_BeadNecklace_01")
    loop = necklace_loop()
    lib.sweep(p, "paint_white", loop, .0022, n=3, closed=True)
    long = [(b - a).length for a, b in zip(loop, loop[1:] + loop[:1])]
    half, count = sum(long) / 2, 26
    for k in range(count):
        along = 2 * half * (k + .5) / count
        size = .0085 + .0060 * (1 - abs(along - half) / half)
        pos = point_on(loop, long, along)
        out = Vector((pos.x * .6, pos.y + .02, .02)).normalized()
        worn.pearl(p, "trailer_teal" if k % 2 else "food_orange", pos + out * size * .6, size)
    return p


def necklace_loop():
    """The line of a necklace that ends over the breastbone: a lanyard's strands, closed in a curve."""
    side = [Vector(q) for q in (*forms.STRAND[:8], (.030, -.173, -.188), (0.0, -.178, -.202))]
    return side + [Vector((-q.x, q.y, q.z)) for q in side[-2:0:-1]]


@piece("GoldChain")
def gold_chain():
    """A chain of flat links, every second one turned on its edge, and a small round pendant on a loop."""
    p = Prop("GW_GoldChain_01")
    loop, count = necklace_loop(), 60
    long = [(b - a).length for a, b in zip(loop, loop[1:] + loop[:1])]
    stops = [point_on(loop, long, sum(long) * ((k - .5) % count) / count) for k in range(count)]            # a flat link in the middle, so that both sides are alike
    for k, here in enumerate(stops):
        link(p, "gold", here, stops[(k + 1) % count], on_edge=k % 2)
    x, y, z = loop[len(loop) // 2]
    lib.sweep(p, "gold", [(x, y - .003 + .005 * sin(pi * k / 3), z - .006 + .008 * cos(pi * k / 3)) for k in range(6)], .0016, n=3, closed=True)
    at = z - .027
    lib.lathe(p, "golden", [(y + .0005, .014), (y - .004, .0155), (y - .006, .0125)], centre=(x, at), axis="y", n=12)
    return p


def link(p, colour, start, end, on_edge, wide=.0042, thin=.0016, lap=.12):
    """A long flat bead from one stop to the next and a little past both. It lies on the body (out is the way off it), or stands on its edge."""
    run = (end - start) * lap
    start, end = start - run, end + run
    middle = (start + end) / 2
    out = Vector((middle.x * .6, middle.y + .02, .02))
    out = (out - run * (out.dot(run) / run.dot(run))).normalized()
    side = run.normalized().cross(out)
    across, up = (thin, wide) if on_edge else (wide, thin)
    lift = out * wide
    waist = [middle + lift + way for way in (side * across, out * up, side * -across, out * -up)]
    for here, after in zip(waist, waist[1:] + waist[:1]):
        hol.facet(p, colour, (after, here, end + lift))
        hol.facet(p, colour, (here, after, start + lift))


def point_on(loop, long, along):
    for k, run in enumerate(long):
        if along <= run:
            return loop[k].lerp(loop[(k + 1) % len(loop)], along / run)
        along -= run
    return loop[0]


@piece("FlowerLei")
def flower_lei():
    p = Prop("GW_FlowerLei_01")
    side = [Vector(q) for q in (*forms.STRAND[1:8], (.022, -.176, -.196))]
    loop = side + [Vector((-q.x, q.y, q.z)) for q in reversed(side)]
    lib.sweep(p, "leaf_dark", loop, .006, n=4, closed=True)
    colours = ("fabric_pink", "lemon", "berry_red")
    for k, q in enumerate(loop):
        out = Vector((q.x * .5, q.y + .01, .05 if q.z > -.02 else .01)).normalized()
        worn.blossom(p, q + out * .007, out, .026, colours[min(k, len(loop) - 1 - k) % 3], "gold")
    return p


@piece("Scarf")
def scarf():
    """Wound twice round the neck, one fringed end down the chest."""
    p = Prop("GW_Scarf_01")
    turns = []
    for k in range(25):
        a = 2 * pi * k / 12 - pi / 2 + .5
        up = .004 + .022 * k / 24
        turns.append((.083 * cos(a), .008 + (.082 if sin(a) < 0 else .076) * sin(a), up + .010 * sin(a)))
    lib.sweep(p, "flannel", turns, [.018] + [.025] * 23 + [.018], n=6)
    front = ((-.092, -.002), (-.128, -.060), (-.158, -.110), (-.178, -.160), (-.194, -.215), (-.198, -.268))
    path = [(.036 + .006 * k / 5, y, z) for k, (y, z) in enumerate(front)]
    rings = [[(x - .034, y, z), (x + .034, y, z), (x + .030, y - .013, z), (x - .030, y - .013, z)] for x, y, z in path]
    for k, (low, high) in enumerate(zip(rings, rings[1:])):
        lib.skin(p, "cream" if k in (2, 4) else "flannel", [low, high])
    x, y, z = path[-1]
    for k in range(5):
        lib.sweep(p, "flannel", [(x - .026 + .013 * k, y - .006, z + .002), (x - .027 + .0135 * k, y - .006, z - .030)], .0038, n=4)
    return p


def lying(rows, x, z):
    """The point of paint over (x, z) on a cloth's front, whose rows run from the top down and from right to left across."""
    high, low = next((a, b) for a, b in zip(rows, rows[1:]) if b[0].z <= z)
    share = (high[0].z - z) / (high[0].z - low[0].z)
    row = [a.lerp(b, share) for a, b in zip(high, low)]
    k = next(k for k in range(len(row) - 1) if x <= row[k + 1].x)
    here = row[k].lerp(row[k + 1], (x - row[k].x) / (row[k + 1].x - row[k].x))
    return here - Vector((0, worn.LIFT, 0))


@piece("Bandana")
def bandana():
    """A square folded to a triangle, its point on the chest and its knot at the nape."""
    p = Prop("GW_Bandana_01")
    roll = [(.084 * sin(2 * pi * k / 14), .006 - .082 * cos(2 * pi * k / 14), .004 + .012 * -cos(2 * pi * k / 14)) for k in range(14)]
    lib.sweep(p, "cloth_red", roll, .015, n=5, closed=True)
    rows = []
    for z, y, w in ((-.008, -.088, .074), (-.050, -.124, .066), (-.100, -.152, .040), (-.140, -.170, .010)):
        rows.append([Vector((w * u, y + .22 * (w * u) ** 2 / .07, z)) for u in (-1, -.5, 0, .5, 1)])
    worn.plate(p, rows[::-1], "cloth_red", "fabric_red", (0, -.004, 0))
    for x, z in ((-.034, -.036), (0, -.040), (.034, -.036), (-.017, -.072), (.017, -.072), (0, -.104)):    # spots in the cloth, following its bend
        spot = [lying(rows, u, v) for u, v in lib.circle(6, .0062, x, z)]
        hol.fan(p, "paint_white", spot, lying(rows, x, z))
    lib.sweep(p, "cloth_red", [(-.030, .100, -.020), (0, .092, .012), (.030, .100, -.020)], [.004, .014, .004], n=5)
    return p


# ---- chest ---------------------------------------------------------------------------------------------------------------------------

@piece("NameTag")
def name_tag():
    p = Prop("GW_NameTag_01")
    name = worn.stroke([(-.026, -.008), (-.017, .000), (-.008, -.010), (.002, -.001), (.012, -.009), (.026, -.004)], .0034)
    inlay.slab(p, "cloth_red", lib.chamfered(0, 0, .037, .024, .006), worn.front(-.005), .008,
               [("label_white", box(-.032, -.018, .032, .007)), *[("metal_dark", piece_) for piece_ in name]])
    return p


@piece("SmileyBadge")
def smiley_badge():
    """A round tin badge with a smile."""
    p = Prop("GW_SmileyBadge_01")
    lib.lathe(p, "paint_yellow", [(.003, .026), (-.003, .028), (-.008, .025), (-.0095, .016)], axis="y", n=16)
    for side in (1, -1):
        worn.mark(p, "black", [(side * .0070 + x, .0060 + z) for x, z in lib.oval(6, .0030, .0050)], worn.front(-.0095))
    for stretch in worn.stroke([(.0125 * sin(t), -.0010 - .0115 * cos(t)) for t in [(-1.15 + .46 * k) for k in range(6)]], .0036):
        worn.mark(p, "black", stretch, worn.front(-.0095))
    return p


@piece("Rosette")
def rosette():
    """An award ribbon: a pleated round, a gold middle with a star and two tails."""
    p = Prop("GW_Rosette_01")
    for side in (1, -1):
        worn.flat(p, "book_blue", [(side * .002, -.010), (side * .022, -.014), (side * .032, -.078), (side * .022, -.070), (side * .012, -.080)], .002 - .001 * side, .003)
    for radius, y, colour in ((.036, -.001, "label_blue"), (.027, -.006, "paint_white")):
        rings = [[(r * cos(2 * pi * k / 24), y - depth - (.003 if k % 2 else 0), r * sin(2 * pi * k / 24)) for k in range(24)] for r, depth in ((radius, 0), (radius, .0012), (.010, .004))]
        lib.skin(p, colour, rings)
    lib.lathe(p, "gold", [(-.008, .018), (-.013, .017), (-.0145, .012)], axis="y", n=12)
    worn.mark(p, "book_blue", worn.star(5, .0095, .0042), worn.front(-.0145))
    return p


@piece("StarPin")
def star_pin():
    p = Prop("GW_StarPin_01")
    outline = worn.star(5, .030, .0135)
    rim = [(x, .002, z) for x, z in outline]
    for k in range(10):                                    # a faceted star, its points running up to the middle
        a, b = rim[k], rim[(k + 1) % 10]
        hol.facet(p, "gold" if k % 2 else "golden", (b, a, (0, -.012, 0)))
    hol.facet(p, "gold", rim)
    return p


# ---- back ----------------------------------------------------------------------------------------------------------------------------

def straps(p, colour, width=.042, thick=.008):
    """Both shoulder straps of a pack."""
    ways = forms.away(forms.STRAP, forms.STRAP_MIDDLE)
    worn.ribbon(p, colour, forms.STRAP, ways, width, thick)
    worn.ribbon(p, colour, worn.mirror(forms.STRAP), worn.mirror(ways), width, thick)


@piece("Backpack")
def backpack():
    p = Prop("GW_Backpack_01")
    straps(p, "navy")
    half, low, high = .150, -.410, -.030

    def level(z, wide, near, far, cut=.030):
        return [(x, y, z) for x, y in lib.chamfered(0, (near + far) / 2, wide, (far - near) / 2, cut)]

    lib.skin(p, "food_orange", [level(low, half * .90, .006, .100), level(low + .025, half, .002, .118), level(-.160, half, .002, .118), level(-.085, half * .96, .002, .104),
                                level(-.045, half * .80, .006, .076), level(high, half * .55, .014, .050, .014)])
    lib.skin(p, "basket_orange", [level(low + .030, half * .74, .108, .142, .012), level(low + .045, half * .80, .108, .152, .014), level(-.255, half * .80, .108, .150, .014),
                                  level(-.235, half * .70, .108, .136, .010)])
    worn.flat(p, "navy", lib.chamfered(0, -.262, half * .66, .005, .002), .1535, .004)
    lib.sweep(p, "navy", [(-.034, .030, high - .006), (-.026, .030, high + .022), (.026, .030, high + .022), (.034, .030, high - .006)], .007, n=5)
    for side in (1, -1):
        lib.block(p, "navy", (min(side * half * .62, side * (half * .62 + .018)), .100, -.205), (max(side * half * .62, side * (half * .62 + .018)), .122, -.120))
    return p


# how far round the body a cape goes to each side, by how far down it is: below the shoulders it stays behind the arms
CAPE_TURN = ((.004, 1.95), (.046, 1.40), (.180, 1.05))


@piece("Cape")
def cape():
    """A hero's cape: a stand-up collar, over the shoulders and down the back in folds, held by a chain across the front."""
    p = Prop("GW_Cape_01")
    columns = 13
    rows = []
    lining = []
    for z, wide, deep, middle, fold in ((.036, .088, .088, -.160, 0), (.016, .086, .084, -.160, 0), (.002, .162, .160, -.158, 0), (-.046, .221, .208, -.166, 0),
                                        (-.180, .216, .210, -.166, .007), (-.350, .222, .226, -.160, .011), (-.505, .228, .242, -.150, .014)):
        round_ = forms.table(CAPE_TURN, -z)
        row = []
        for k in range(columns):
            a = (k / (columns - 1) * 2 - 1) * round_
            out = 1 + fold * (6 if k % 2 else -2)
            row.append(Vector((wide * sin(a) * out, middle + deep * max(cos(a), -.45) * out, z)))
        rows.append(row)
        lining.append([Vector((q.x * .96, middle + (q.y - middle) * .96, z)) for q in row])
    worn.plate(p, rows, "berry_red", "book_red", lining)
    for side in (1, -1):
        worn.pearl(p, "gold", (side * .082, -.196, .012), .013, n=7)
    lib.sweep(p, "gold", [(-.082, -.202, .010), (-.050, -.248, -.018), (0, -.272, -.034), (.050, -.248, -.018), (.082, -.202, .010)], .0045, n=5)
    return p


def wing_place(side, lean=.32, start=.016):
    """Puts a wing's (x, z, depth) on the back, swept away from the body towards its tip."""
    return lambda x, z, y: Vector((side * x, start + lean * x + y, z))


def thin_straps(p, colour):
    """The straps of something light, joined low down between the shoulder blades."""
    path = (*forms.STRAP[:-2], (.120, .004, -.330), (.006, .012, -.270))
    ways = forms.away(path, forms.STRAP_MIDDLE)
    worn.ribbon(p, colour, path, ways, .018, .005)
    worn.ribbon(p, colour, worn.mirror(path), worn.mirror(ways), .018, .005)


@piece("ButterflyWings")
def butterfly_wings():
    p = Prop("GW_ButterflyWings_01")
    thin_straps(p, "black")
    upper = [(.012, -.120), (.060, -.040), (.125, .035), (.190, .060), (.220, .030), (.216, -.050), (.186, -.120), (.120, -.160), (.050, -.158)]
    lower = [(.012, -.150), (.060, -.166), (.125, -.172), (.174, -.200), (.182, -.262), (.154, -.322), (.110, -.345), (.070, -.300), (.035, -.220)]
    for side in (1, -1):
        for outline, colour in ((upper, "wing_blue"), (lower, "glow_cyan")):
            place = wing_place(side)
            points = [(x, z) for x, z in outline]
            sided(p, points, worn.shrunk(points, .72), "black", colour, place, side)
        for x, z, r in ((.203, -.004, .007), (.197, -.056, .006), (.161, -.286, .007)):
            cut_out(p, "paint_white", [(x + a, z + b) for a, b in lib.oval(5, r, r)], side, .0075)
    lib.tube(p, "black", "z", [(-.300, .006, .006, 0, .014), (-.240, .013, .013, 0, .014), (-.120, .014, .014, 0, .014), (-.070, .008, .008, 0, .014)], n=6)
    return p


def sided(p, outline, inner, edge, fill, place, side, thick=.006):
    """A bordered sheet on either side of the back: the left one's outline is turned round, so both look outwards."""
    if side > 0:
        return worn.bordered(p, outline, inner, edge, fill, place, thick)
    flip = [(-x, z) for x, z in outline], [(-x, z) for x, z in inner]
    return worn.bordered(p, *flip, edge, fill, lambda x, z, y: place(-x, z, y), thick)


def cut_out(p, colour, outline, side, thick, back=0.0):
    """One colour's flat shape on the left wing (side 1) or its mirror on the right one."""
    place = wing_place(side)
    worn.sheet(p, colour, [(side * x, z) for x, z in outline], lambda x, z, y: place(side * x, z, y + back), thick)


@piece("AngelWings")
def angel_wings():
    """Two wings held half open: three rows of broad feathers hanging from a bent arm, each row shorter and lying over the one before."""
    p = Prop("GW_AngelWings_01")
    thin_straps(p, "gold")
    arm = ((0.0, .012, -.150), (.30, .070, -.040), (.62, .140, .022), (.85, .188, .016), (1.0, .208, -.030))
    across, up = ([(row[0], row[i]) for row in arm] for i in (1, 2))
    drop = ((0.0, .11), (.30, .25), (.62, .40), (.85, .41), (1.0, .30))
    for side in (1, -1):
        for layer, (share, colour, count) in enumerate(((1.0, "enamel_white", 6), (.66, "linen", 5), (.36, "enamel_white", 4))):
            outline = [(x, z) for _at, x, z in arm]
            for k in reversed(range(count)):
                left, mid, right = k / count, (k + .5) / count, (k + 1) / count
                for at, long in ((right, .84), (mid + .32 / count, .96), (mid, 1.0), (mid - .32 / count, .94)):
                    outline.append((forms.table(across, at) + .012 * at * share, forms.table(up, at) - forms.table(drop, at) * share * long))
                if k == 0:
                    outline.append((forms.table(across, left), forms.table(up, left) - forms.table(drop, left) * share * .84))
            cut_out(p, colour, outline, side, .007, .006 * layer)
        lib.sweep(p, "enamel_white", [(side * x, .016 + .32 * x + .006, z) for _at, x, z in arm], [.013, .017, .018, .015, .010], n=6)
    return p


@piece("Jetpack")
def jetpack():
    """A toy rocket pack: two tanks with fins and nozzles, lit at the bottom."""
    p = Prop("GW_Jetpack_01")
    straps(p, "metal_dark", width=.034)
    lib.block(p, "metal_dark", (-.060, .004, -.330), (.060, .050, -.060), cut=.010)
    lib.block(p, "metal_dark", (-.150, .006, -.375), (.150, .022, -.320))
    for side in (1, -1):
        centre = (side * .078, .082)
        lib.lathe(p, "metal_galv", [(-.340, .046), (-.325, .058), (-.120, .058), (-.095, .052)], centre=centre, n=8)
        lib.lathe(p, "cloth_red", [(-.100, .054), (-.060, .046), (-.022, .026), (-.004, .006)], centre=centre, n=8)
        lib.lathe(p, "cloth_red", [(-.215, .060), (-.185, .060)], centre=centre, n=8)
        lib.lathe(p, "metal_dark", [(-.338, .026), (-.352, .030), (-.382, .044)], centre=centre, n=8)
        lib.lathe(p, "glow_amber", [(-.380, .036), (-.410, .030), (-.455, .004)], centre=centre, n=6)
        worn.sheet(p, "cloth_red", [(side * x, z) for x, z in ((.126, -.215), (.180, -.315), (.180, -.360), (.126, -.318))], lambda x, z, y: Vector((x, .082 + y, z)), .008)
    worn.flat(p, "paint_yellow", lib.circle(10, .018, 0, -.170), .058, .010)
    return p


# ---- wrist ---------------------------------------------------------------------------------------------------------------------------

def wristband(p, colour, width=.022, thick=.005):
    """A strap round the wrist, whose arm runs along X."""
    r = forms.WRIST
    lib.lathe(p, colour, [(-width / 2, r), (-width / 2, r + thick), (width / 2, r + thick), (width / 2, r)], axis="x", n=14, wrap=True, phase=pi / 14)


@piece("Smartwatch")
def smartwatch():
    p = Prop("GW_Smartwatch_01")
    wristband(p, "fabric_pink")
    top = forms.WRIST + .004
    lib.prism(p, "metal_dark", lib.chamfered(0, 0, .021, .024, .006), top, top + .011, bevel=.003)
    lib.prism(p, "screen", lib.chamfered(0, 0, .0165, .0195, .004), top + .009, top + .0118)
    for k, colour in enumerate(("glow_red", "glow_green", "glow_cyan")):
        lib.prism(p, colour, [(-.011, -.012 + k * .009), (.011 - k * .005, -.012 + k * .009), (.011 - k * .005, -.007 + k * .009), (-.011, -.007 + k * .009)], top + .0110, top + .0126)
    return p


@piece("DressWatch")
def dress_watch():
    """A round dial on a leather strap, at ten past ten."""
    p = Prop("GW_DressWatch_01")
    wristband(p, "leather_brown", width=.018, thick=.004)
    top = forms.WRIST + .002
    lib.lathe(p, "gold", [(top, .020), (top + .003, .0225), (top + .009, .0225), (top + .0115, .0195), (top + .0100, .0180)], n=14)
    lib.lathe(p, "paper", [(top + .006, .0185), (top + .0102, .0185)], n=14)
    for turn, long in ((145, .010), (30, .014)):         # the hands: twelve is away from the wearer, three towards the hand
        lib.sweep(p, "black", [(0, 0, top + .0108), (long * cos(radians(turn)), long * sin(radians(turn)), top + .0108)], .0011, n=4)
    lib.lathe(p, "gold", [(.0215, .003), (.0265, .0035)], centre=(0, top + .006), axis="x", n=6)
    return p


@piece("BeadBracelet")
def bead_bracelet():
    p = Prop("GW_BeadBracelet_01")
    r = forms.WRIST + .004
    lib.sweep(p, "black", [(0, r * cos(2 * pi * k / 16), r * sin(2 * pi * k / 16)) for k in range(16)], .002, n=3, closed=True)
    for k, bead in enumerate(["gold", "alien_violet", *["tile_blue", "alien_violet"] * 8]):
        a = 2 * pi * k / 18 + pi / 2
        worn.pearl(p, bead, (0, (r + .001) * cos(a), (r + .001) * sin(a)), .0076)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
