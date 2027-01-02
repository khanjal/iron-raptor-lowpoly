"""Costume pieces and jokes to wear: a pirate hat, a horned helmet, a frog hat, a unicorn horn, devil horns, a halo, star boppers, a toadstool, a birthday
cake, a jester's cap, a big bow, paper 3D glasses, a disguise, block shades, a diving mask, bee wings, a turtle shell, dragon wings and a parrot
(docs/assets/briefs/worn.md, "Costumes and jokes").

Run:  python art/scripts/worn_playful.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_body as body
import worn_forms as forms
import worn_head as head
import worn_lib as worn
from decor_shapes import blob
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
WHITE, BLACK, RED, GOLD, PINK, GREEN, YELLOW, RUBBER = "paint_white", "black", "cloth_red", "gold", "pink", "apple_green", "paint_yellow", "rubber"
STEEL, BONE, CREAM, VIOLET, BLUE, CLEAR, BERRY, LEAF = "metal_galv", "horn_cream", "cream", "alien_violet", "label_blue", "clear_glass", "berry_red", "plant_green"
GOLDEN, MAROON, HAIR, MOSS = "golden", "book_red", "dark_brown", "pine"


def crown(p, rows, paint, lining, top):
    """A hat's crown from (scale, height) rows."""
    worn.shell(p, [worn.ring(scale, z) for scale, z in rows], paint, lining, top=top)


# ---- hats ----------------------------------------------------------------------------------------------------------------------------

def skull(p):
    """The badge on the pirate's hat: a skull over two crossed bones, a padded piece sewn on."""
    y = -.172 - .18 * .062 - .004
    for a, b in (((-.036, .034), (.036, .078)), ((.036, .034), (-.036, .078))):
        lib.rod(p, WHITE, (a[0], y + .004, a[1]), (b[0], y - .003, b[1]), .0055, n=6)
        for x, z in (a, b):
            for off in (-.006, .006):
                hol.ball(p, WHITE, (x + off * .7, y + (.003 if z < .05 else -.003), z + off * (-1 if x * (z - .05) > 0 else 1)), .0072, n=6)
    lib.prism(p, WHITE, [(-.018, .052), (.018, .052), (.026, .066), (.024, .086), (.012, .096), (-.012, .096), (-.024, .086), (-.026, .066)], y - .012, y + .004, plane="y")
    lib.prism(p, WHITE, [(-.012, .042), (.012, .042), (.013, .054), (-.013, .054)], y - .010, y + .004, plane="y")
    for side in (1, -1):
        worn.mark(p, BLACK, [(side * .0105 + u, .072 + v) for u, v in lib.oval(6, .0068, .0072)], worn.front(y - .012))
    worn.mark(p, BLACK, [(-.004, .057), (.004, .057), (0, .064)], worn.front(y - .012))


@piece("PirateHat")
def pirate_hat():
    """A captain's hat: the brim turned up at the front and the back, edged in gold, with a skull and bones in front."""
    p = Prop("GW_PirateHat_01")
    crown(p, ((1.05, -.004), (1.05, .050), (.98, .100), (.70, .130)), BLACK, RUBBER, (0, 0, .140))
    half = [(0.0, .148), (.060, .138), (.120, .100), (.180, .052), (.222, .012), (.170, -.004), (.090, -.008), (0.0, -.008)]
    outline = half + [(-x, z) for x, z in half[-2:0:-1]]
    for side in (-1, 1):
        def place(x, z, y, side=side):
            """The turned-up brim stands off the head's widest place, leans out at the top and meets the other one at the corners."""
            bend = (abs(x) / .222) ** 2
            return Vector((-side * x, side * (.172 + .18 * max(z, 0) * (1 - bend) - .165 * bend - y), z))
        worn.bordered(p, outline, worn.shrunk(outline, .90), GOLD, BLACK, place, thick=.008)
    skull(p)
    return p


@piece("HornedHelmet")
def horned_helmet():
    """An opera viking's helmet: a riveted steel cap with two curved horns."""
    p = Prop("GW_HornedHelmet_01")
    crown(p, ((1.06, -.010), (1.07, .022), (1.05, .060), (.94, .105), (.66, .142), (.28, .164)), lambda i, j: GOLD if i == 0 or j in (0, 15, 7, 8) else STEEL, "leather_brown", (0, 0, .172))
    for q in worn.ring(1.075, .006):
        lib.block(p, STEEL, (q.x - .005, q.y - .005, q.z - .005), (q.x + .005, q.y + .005, q.z + .005))
    for side in (1, -1):
        lib.sweep(p, GOLD, [(side * .144, 0, .054), (side * .160, 0, .058)], [.035, .033], n=10)
        lib.sweep(p, BONE, [(side * .146, 0, .055), (side * .186, 0, .070), (side * .222, -.004, .112), (side * .234, -.010, .168), (side * .222, -.016, .216), (side * .212, -.018, .234)],
                  [.029, .028, .024, .017, .008, .001], n=8)
    return p


def spot(p, colour, corners, size):
    """A round raised spot of cloth on a four-sided place, its foot sunk in."""
    a, b, c, d = corners
    middle, side, along = (a + b + c + d) / 4, (b - a).normalized(), ((c + d) - (a + b)).normalized()
    out = side.cross(along).normalized()
    lib.skin(p, colour, [[middle + (side * cos(pi * k / 4) + along * sin(pi * k / 4)) * size * share + out * lift for k in range(8)] for share, lift in ((1.0, -.006), (1.0, .0025), (.6, .0060))])


@piece("FrogHat")
def frog_hat():
    """A soft frog: a round green cap with two big eyes on top, a wide smile and pink cheeks."""
    p = Prop("GW_FrogHat_01")
    crown(p, ((1.05, -.022), (1.07, .010), (1.07, .050), (.98, .095), (.74, .130), (.36, .150)), lambda i, _j: "grape_green" if i == 0 else GREEN, LEAF, (0, 0, .156))
    for side in (1, -1):
        blob(p, GREEN, (side * .070, -.060, .140), (.042, .038, .042), n=10, rings=3)
        lib.lathe(p, WHITE, [(-.092, .030), (-.1005, .027)], centre=(side * .070, .146), axis="y", n=12)
        lib.lathe(p, BLACK, [(-.100, .0155), (-.1030, .0135)], centre=(side * .068, .146), axis="y", n=10)
        low, high = ([Vector(q) for q in worn.ring(1.07, z)] for z in (.010, .050))
        k = 1 if side > 0 else 14                          # the places of the ring that hold the cheeks
        spot(p, PINK, (low[k], low[k + 1], high[k + 1], high[k]), .015)
    lib.sweep(p, LEAF, [(.058 * u, -.1700 + .010 * abs(u) ** 2.5, .046 - .020 * cos(pi * u / 2)) for u in (-1, -.66, -.33, 0, .33, .66, 1)], .0042, n=5)
    return p


@piece("Toadstool")
def toadstool():
    """A red toadstool cap with white spots and a pale underside."""
    p = Prop("GW_Toadstool_01")
    rows = [[Vector((q.x * s, q.y * s * .95, z)) for q in worn.ring(1.0, 0)] for s, z in ((1.60, -.013), (1.50, .044), (1.24, .100), (.84, .142), (.40, .164))]
    hol.surface(p, [worn.ring(1.05, .004), *rows], lambda i, _j: RED if i else CREAM)
    hol.fan(p, RED, rows[-1], Vector((0, 0, .170)))
    worn.line_with(p, [worn.ring(1.05, z) for z in (.004, .050, .100)], CREAM)
    for j, low, size in ((0, 1, .024), (3, 1, .020), (5, 0, .022), (8, 1, .024), (11, 0, .019), (13, 1, .022), (1, 2, .016), (6, 2, .020), (10, 2, .017), (14, 2, .019)):
        k = (j + 1) % 16
        spot(p, WHITE, (rows[low][j], rows[low][k], rows[low + 1][k], rows[low + 1][j]), size)
    return p


@piece("CakeHat")
def cake_hat():
    """A birthday cake with icing running down, sprinkles and three lit candles."""
    p = Prop("GW_CakeHat_01")
    crown(p, ((1.05, -.008), (1.09, .000), (1.09, .046), (1.09, .060), (1.09, .116)), lambda i, _j: WHITE if i == 2 else "dough", "crust", (0, 0, .116))
    ring = [Vector(q) for q in forms.outline(1.12, 0, 32)]
    drop = (.030, .0, .018, .0)
    drip = [Vector((q.x, q.y, .100 - drop[k % 4])) for k, q in enumerate(ring)]
    lid, inner = ([Vector((q.x * share, q.y * share, z)) for q in ring] for share, z in ((1.0, .122), (.93, .1275)))
    hol.surface(p, [[Vector((q.x * .96, q.y * .96, q.z)) for q in drip], drip, lid, inner], lambda _i, _j: PINK)
    hol.fan(p, PINK, inner, Vector((0, 0, .1275)))
    tones = (BLUE, YELLOW, WHITE, GREEN)
    for k in range(10):
        turn, far = 2.4 * k, .034 + .0090 * k
        at, way = Vector((far * cos(turn), far * sin(turn) * 1.1, .1285)), Vector((cos(k * 1.3), sin(k * 1.3), 0)) * .0055
        lib.sweep(p, tones[k % 4], [at - way, at + way], .0022, n=3)
    for x, y, tone in ((-.050, .010, BLUE), (0, -.030, YELLOW), (.050, .010, BLUE)):
        for k in range(4):
            lib.lathe(p, tone if k % 2 else WHITE, [(.126 + .012 * k, .0062), (.138 + .012 * k, .0062)], centre=(x, y), n=6)
        lib.rod(p, BLACK, (x, y, .173), (x, y, .181), .0010, n=4)
        lib.lathe(p, "glow_amber", [(.178, .0020), (.185, .0060), (.193, .0045), (.204, .0006)], centre=(x, y), n=6)
    return p


@piece("JesterCap")
def jester_cap():
    """A fool's cap in two colours: three horns that bend over, a bell on each."""
    p = Prop("GW_JesterCap_01")
    crown(p, ((1.05, -.012), (1.07, .022), (1.06, .050), (.90, .095), (.62, .120)), lambda i, j: (VIOLET, GREEN)[j // 8] if i else GOLD, MAROON, (0, 0, .128))
    left = [(.130, 0, .070), (.154, 0, .086), (.184, -.003, .126), (.222, -.006, .122), (.238, -.008, .050)]
    for path, tone in ((left, VIOLET), (worn.mirror(left), GREEN), ([(0, .010, .110), (0, .020, .170), (0, .086, .214), (0, .150, .186), (0, .164, .146)], BERRY)):
        lib.sweep(p, tone, path, [.044, .046, .034, .022, .006], n=8)
        x, y, z = path[-1]
        hol.ball(p, GOLD, (x, y, z - .010), .0165, n=8)
        lib.block(p, BLACK, (x - .0120, y - .0020, z - .0275), (x + .0120, y + .0020, z - .0225))
    return p


# ---- on a hair band ------------------------------------------------------------------------------------------------------------------

@piece("UnicornHorn")
def unicorn_horn():
    """A spiral horn between two small ears, with flowers at its foot."""
    p = Prop("GW_UnicornHorn_01")
    head.hair_band(p, "fabric_pink")
    low, high = Vector((0, -.006, .206)), Vector((0, -.060, .352))
    way, side = (high - low).normalized(), Vector((1, 0, 0))
    up = way.cross(side)
    rings = []
    for k in range(11):
        r = (.0215 * (1 - k / 10) + .0012) * (1.10 if k % 2 == 0 else .92)
        rings.append([low.lerp(high, k / 10) + (side * cos(2 * pi * s / 8 + k * .4) + up * sin(2 * pi * s / 8 + k * .4)) * r for s in range(8)])
    for k in range(10):
        lib.skin(p, GOLD if k % 2 else CREAM, rings[k:k + 2])
    for s in (1, -1):
        head.ear(p, s, CREAM, PINK, ((.112, .164), (.072, .194)), (.108, .250), .014)
    for x, tone in ((-.050, VIOLET), (.050, VIOLET), (-.028, "lemon"), (.028, "lemon")):
        worn.blossom(p, Vector((x, -.008, .214 - .35 * abs(x) ** 1.2)), Vector((0, -1, .45)).normalized(), .017, tone, WHITE)
    return p


@piece("DevilHorns")
def devil_horns():
    """Two small red horns on a hair band."""
    p = Prop("GW_DevilHorns_01")
    head.hair_band(p, BLACK)
    for side in (1, -1):
        lib.sweep(p, BERRY, [(side * .072, 0, .190), (side * .088, -.004, .222), (side * .092, -.010, .252), (side * .080, -.018, .280), (side * .066, -.022, .292)], [.020, .017, .0125, .006, .0008], n=8)
    return p


@piece("Halo")
def halo():
    """A ring of light held over the head by a thin wire."""
    p = Prop("GW_Halo_01")
    head.hair_band(p, WHITE)
    lib.sweep(p, "glow_warm", [(.088 * cos(2 * pi * k / 20), .088 * sin(2 * pi * k / 20), .292) for k in range(20)], .0085, n=6, closed=True)
    lib.sweep(p, STEEL, [(0, .002, .208), (0, .040, .236), (0, .086, .286)], .0022, n=5)
    return p


@piece("StarBoppers")
def star_boppers():
    """Two stars that wobble on springs."""
    p = Prop("GW_StarBoppers_01")
    head.hair_band(p, VIOLET)
    for side in (1, -1):
        low, high = Vector((side * .050, 0, .204)), Vector((side * .096, -.006, .300))
        across = Vector((0, 1, 0))
        out = (high - low).normalized().cross(across)
        coil = [low.lerp(high, k / 24) + (across * cos(2 * pi * k / 5) + out * sin(2 * pi * k / 5)) * (0 if k in (0, 24) else .0062) for k in range(25)]
        lib.sweep(p, STEEL, coil, .0016, n=3)
        at = high + Vector((side * .006, 0, .014))
        rim = [at + Vector((x, 0, z)) for x, z in worn.star(5, .036, .016)]
        for k, a in enumerate(rim):                            # a star that is thick in the middle, to both sides
            b = rim[(k + 1) % 10]
            hol.facet(p, YELLOW if k % 2 else GOLDEN, (b, a, at - across * .014))
            hol.facet(p, YELLOW if k % 2 else GOLDEN, (a, b, at + across * .014))
    return p


@piece("BigBow")
def big_bow():
    """A very big satin bow on top of the head."""
    p = Prop("GW_BigBow_01")
    head.hair_band(p, MAROON)
    for side in (1, -1):
        rings = [[(side * x, y - d, z - h), (side * x, y - d, z + h), (side * x, y + d, z + h), (side * x, y + d, z - h)]
                 for x, y, z, h, d in ((.008, 0, .232, .012, .012), (.046, 0, .248, .034, .024), (.096, 0, .262, .050, .020), (.118, 0, .264, .046, .008))]
        lib.skin(p, BERRY, rings)
        tail = [[(side * x - w, y, z), (side * x - w, y - .005, z), (side * x + w, y - .005, z), (side * x + w, y, z)] for x, y, z, w in ((.006, -.012, .228, .010), (.034, -.030, .212, .018), (.060, -.050, .200, .022))]
        lib.skin(p, MAROON, tail)
    lib.block(p, MAROON, (-.016, -.020, .206), (.016, .018, .250), cut=.006)
    return p


# ---- face ----------------------------------------------------------------------------------------------------------------------------

@piece("Glasses3D")
def glasses_3d():
    """Cinema glasses of white card with one red and one blue lens."""
    p = Prop("GW_Glasses3D_01")
    y = head.LENS_Y
    for side, lens in ((1, RED), (-1, "tile_blue")):
        middle = side * (head.EYE_X - .003)
        lib.frame(p, WHITE, lib.chamfered(middle, 0, .0495, .032, .006), lib.chamfered(middle, -.001, .034, .020, .004), y - .003, y, plane="y")
        worn.flat(p, lens, lib.chamfered(middle, -.001, .035, .021, .004), y - .0008, .0014)
        arm = [(side * (head.HINGE_X + .003), y - .001), (side * .125, .055), (side * .132, .150)]
        lib.skin(p, WHITE, [[(x, q, -.011 * s), (x + .0022, q, -.011 * s), (x + .0022, q, .013 * s), (x, q, .013 * s)] for (x, q), s in zip(arm, (1, .9, .7))])
    return p


@piece("Disguise")
def disguise():
    """The old disguise: thick black glasses, a big nose, heavy brows and a moustache."""
    p = head.eyeglasses("GW_Disguise_01", BLACK, CLEAR, lib.oval(12, .034, .030), thick=.0056, bridge=.008)
    y = head.LENS_Y
    for side in (1, -1):
        lib.sweep(p, HAIR, [(side * .018, y - .006, .034), (side * .050, y - .010, .042), (side * .088, y - .002, .034)], [.0080, .0100, .0040], n=6)
        lib.sweep(p, HAIR, [(0, y - .026, -.056), (side * .024, y - .024, -.064), (side * .050, y - .010, -.070), (side * .064, y + .002, -.062)], [.0110, .0125, .0080, .0020], n=6)
    lib.skin(p, PINK, [[(x * w, y - out * (1 if abs(x) < .6 else .30), z) for x in (-1, -.45, .45, 1)] + [(w * .6, y + .012, z), (-w * .6, y + .012, z)]
                       for z, w, out in ((-.056, .010, .018), (-.050, .020, .036), (-.034, .023, .042), (-.012, .014, .022), (.014, .008, .004))])
    return p


PIXELS = ("#################", ".######...######.", "..####.....####..")


def runs(line):
    """The stretches of # in a line: (first, after last)."""
    out, start = [], None
    for i, cell in enumerate(line + "."):
        if cell == "#" and start is None:
            start = i
        elif cell != "#" and start is not None:
            out.append((start, i))
            start = None
    return out


@piece("BlockShades")
def block_shades():
    """Dark glasses drawn in big square steps, like an old computer picture, with a glint on each lens."""
    p = Prop("GW_BlockShades_01")
    y, unit = head.LENS_Y - .004, .0108
    for k, line in enumerate(PIXELS):
        for first, after in runs(line):
            lib.block(p, BLACK, ((first - 8.5) * unit, y - .005, .012 - unit * (k + 1)), ((after - 8.5) * unit, y + .003, .0121 - unit * k))
    for column, row in ((3, 0), (4, 1), (5, 2), (11, 0), (12, 1), (13, 2)):
        x = (column - 8.5) * unit
        worn.mark(p, WHITE, [(x, .012 - unit * (row + 1)), (x + unit, .012 - unit * (row + 1)), (x + unit, .012 - unit * row), (x, .012 - unit * row)], worn.front(y - .005))
    for side in (1, -1):
        lib.sweep(p, BLACK, [(side * .090, y, .007), (side * .100, y + .020, .007), (side * .125, .055, .006), (side * .132, .150, .003)], .0048, n=4)
    return p


@piece("DiveMask")
def dive_mask():
    """A diving mask with one wide window, a soft skirt, a pocket for the nose, a strap and a snorkel on the left that bends round to the mouth."""
    p = Prop("GW_DiveMask_01")
    y = head.LENS_Y
    half = [(.018, -.014), (.030, -.026), (.070, -.026), (.088, -.004), (.086, .030), (.060, .042)]
    outline = half + [(-x, z) for x, z in half[::-1]]
    lib.frame(p, YELLOW, outline, worn.shrunk(outline, .84), y - .024, y - .008, plane="y")
    worn.flat(p, CLEAR, worn.shrunk(outline, .86), y - .014, .002)
    lib.frame(p, RUBBER, worn.shrunk(outline, 1.04), worn.shrunk(outline, .90), y - .010, y + .018, plane="y")
    for side in (1, -1):
        lib.sweep(p, RUBBER, [(side * .086, y + .004, .008), (side * .118, .040, .008), (side * .133, .130, .008), (side * .100, .245, .012), (0, .272, .014)], .0060, n=4)
    lib.sweep(p, YELLOW, [(.134, .030, -.055), (.146, .034, .000), (.152, .048, .090), (.152, .062, .200), (.146, .070, .250)], .0110, n=8)
    lib.sweep(p, BERRY, [(.1522, .0625, .204), (.1460, .0702, .252)], .0125, n=8)
    lib.sweep(p, RUBBER, [(.134, .030, -.053), (.114, -.018, -.086), (.066, -.050, -.096), (.006, -.056, -.092)], [.0110, .0095, .0090, .0110], n=7)
    lib.rod(p, RUBBER, (.112, .040, .008), (.147, .040, .012), .0070, n=6)
    lib.skin(p, RUBBER, [[(x * w, y - out * (1 if abs(x) < .6 else .35), z) for x in (-1, -.45, .45, 1)] + [(w * .6, y + .010, z), (-w * .6, y + .010, z)]
                         for z, w, out in ((-.062, .014, .022), (-.054, .025, .044), (-.034, .028, .050), (-.014, .022, .034), (-.004, .018, .024))])
    return p


# ---- back ----------------------------------------------------------------------------------------------------------------------------

@piece("BeeWings")
def bee_wings():
    """Two pairs of clear wings and a small striped body with a sting."""
    p = Prop("GW_BeeWings_01")
    body.thin_straps(p, RUBBER)
    upper = [(.014, -.110), (.060, -.040), (.120, .020), (.180, .034), (.216, .006), (.206, -.050), (.150, -.100), (.070, -.128)]
    lower = [(.014, -.150), (.070, -.146), (.130, -.154), (.158, -.190), (.140, -.226), (.090, -.226), (.040, -.190)]
    for side in (1, -1):
        for outline in (upper, lower):
            body.sided(p, outline, worn.shrunk(outline, .88), BLACK, CLEAR, body.wing_place(side), side)
    stops = (-.330, -.305, -.262, -.215, -.168, -.121, -.080)
    sizes = (.004, .026, .040, .046, .044, .034, .016)
    for k in range(6):
        lib.lathe(p, YELLOW if k % 2 else BLACK, [(stops[k], sizes[k]), (stops[k + 1], sizes[k + 1])], centre=(0, .040), n=10)
    return p


@piece("TurtleShell")
def turtle_shell():
    """A turtle's shell worn like a pack: a dome of plates with a pale rim."""
    p = Prop("GW_TurtleShell_01")
    body.straps(p, "leaf_dark", width=.036)
    n = 12

    def ring(share, y):
        return [Vector((.190 * share * cos(2 * pi * (k + .5) / n), y, -.220 + .215 * share * sin(2 * pi * (k + .5) / n))) for k in range(n)]
    rings = [ring(*row) for row in ((.92, .006), (1.0, .020), (.97, .040), (.88, .052), (.60, .094), (.30, .112))]
    for a, (low, high) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            after = (k + 1) % n
            plate = MOSS if (min((k - 2) % n, (2 - k) % n) + a) % 2 else LEAF
            hol.facet(p, plate if a > 2 else CREAM, (low[k], high[k], high[after], low[after]))
    hol.facet(p, MOSS, rings[-1][::-1])
    hol.facet(p, CREAM, rings[0])
    return p


@piece("DragonWings")
def dragon_wings():
    """Two bat-like dragon wings: a bony arm with a claw, three fingers and skin between them."""
    p = Prop("GW_DragonWings_01")
    body.thin_straps(p, MAROON)
    arm = [(.012, -.150), (.070, -.030), (.120, .060)]
    tips = [(.222, .030), (.214, -.120), (.150, -.230), (.040, -.260)]
    sail = [*arm, tips[0], (.196, -.046), tips[1], (.158, -.150), tips[2], (.090, -.200), tips[3]]
    for side in (1, -1):
        place = body.wing_place(side)
        worn.sheet(p, BERRY, [(side * x, z) for x, z in sail], lambda x, z, y, side=side, place=place: place(side * x, z, y), .005)
        lib.sweep(p, MAROON, [place(x, z, 0) for x, z in arm], [.013, .010, .009], n=6)
        for x, z in tips[:3]:
            lib.sweep(p, MAROON, [place(*arm[2], 0), place((arm[2][0] + x) / 2 + .010, (arm[2][1] + z) / 2 + .006, 0), place(x, z, 0)], [.0080, .0060, .0015], n=5)
        lib.sweep(p, BONE, [place(.118, .056, 0), place(.120, .084, 0), place(.108, .104, 0)], [.0085, .0060, .0006], n=6)
    lib.lathe(p, MAROON, [(-.290, .004), (-.250, .016), (-.130, .018), (-.080, .006)], centre=(0, .014), n=6)
    return p


@piece("Parrot")
def parrot():
    """A parrot sitting on the left shoulder: red, with blue and yellow wings, a white cheek and a hooked beak."""
    p = Prop("GW_Parrot_01")
    x, y, low = .242, -.085, .012
    trunk = ((.010, .016, .016, .024), (.030, .030, .032, .016), (.070, .034, .036, .006), (.108, .026, .028, -.004), (.122, .024, .025, -.010), (.146, .027, .030, -.014), (.168, .020, .022, -.012),
             (.176, .008, .009, -.010))
    lib.skin(p, RED, [[(x + w * cos(2 * pi * k / 8), y + off + d * sin(2 * pi * k / 8), low + z) for k in range(8)] for z, w, d, off in trunk])
    for side in (1, -1):
        for k, (tone, drop) in enumerate(((BLUE, 0), (YELLOW, .030))):
            wing = [(y - .016 + drop * .5, low + .100 - drop), (y + .028, low + .098 - drop), (y + .060 + drop * .2, low + .010 - drop * .2), (y + .040, low + .014)]
            a, b = sorted((x + side * (.024 + .003 * k), x + side * (.037 + .003 * k)))
            lib.prism(p, tone, wing, a, b, plane="x")
        lib.lathe(p, WHITE, [(x + side * .018, .0125), (x + side * .0275, .0100)], centre=(y - .024, low + .148), axis="x", n=8)
        lib.lathe(p, BLACK, [(x + side * .026, .0042), (x + side * .0292, .0034)], centre=(y - .025, low + .150), axis="x", n=6)
        lib.sweep(p, GOLDEN, [(x + side * .013, y + .010, low + .018), (x + side * .014, y + .002, low - .020), (x + side * .014, y - .022, low - .024)], .0042, n=5)
    lib.sweep(p, BONE, [(x, y - .034, low + .152), (x, y - .058, low + .144), (x, y - .060, low + .124)], [.0140, .0095, .0010], n=6)
    for dx, tone, long in ((-.010, BLUE, .120), (.010, BLUE, .120), (0, RED, .150)):
        rings = []
        for s, w in ((0, .009), (.8, .009), (1, .003)):
            at, z = y + .030 + s * .050, low + .022 - s * long
            rings.append([(x + dx - w, at, z), (x + dx + w, at, z), (x + dx + w, at + .007, z + .002), (x + dx - w, at + .007, z + .002)])
        lib.skin(p, tone, rings)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
